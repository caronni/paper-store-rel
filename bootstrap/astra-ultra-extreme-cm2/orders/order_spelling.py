"""Read-only exact probe of compact order-default expressions on current texts.

The in-memory fill override is restored immediately after building each
candidate. No target source is edited. A strict printing gain can stop the
probe early so the owner can coordinate implementation before further work.
"""
import argparse, ast, hashlib, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True

from search import argument_spellings, git_value, order_formatter


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def needs_r2_check(row,incumbent,objective,improvements_only):
    return not improvements_only or incumbent is None or objective.better(row,incumbent)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tree',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--start',help='starting order tuple; default is the target template FRONTIER[0]')
    ap.add_argument('--stop-on-gain',action='store_true')
    ap.add_argument('--improvements-only',action='store_true',
                    help='run R2 encode/decode/gate only for incumbent and strict stage-2 print-key improvements')
    ap.add_argument('--max-range',type=int,default=32)
    a=ap.parse_args()
    tree=a.tree.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    sys.path[:0]=[str(tree/'stage1'),str(tree/'typed'),str(tree)]
    import make_typed as M
    import gen,objective
    t0=time.time()
    spec=M.load_spec('upper',str(tree/'stage1/frozen_upper.json'))
    initial_style,order_text=order_formatter(M.T,spec)
    reader=M.reader_text(str(tree/'r2reader/reader_lite_v1.py'))
    calls=[n for n in ast.walk(ast.parse(reader)) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=='d']
    assert len(calls)==1 and len(calls[0].args)==2
    bundle=(tree/'stage3/c.py').read_bytes();alpha=M.T.ALPHABETS['upper']
    start=tuple(map(int,a.start.split(','))) if a.start else tuple(M.T.FRONTIER[0]);oldfill=M.T.fill
    inputs=[tree/'stage1/template.py',tree/'stage1/frozen_upper.json',
            tree/'r2reader/reader_lite_v1.py',tree/'stage3/c.py',
            tree/'typed/cm2_enc.py',Path(M.__file__),Path(gen.__file__),Path(objective.__file__)]
    paths={str(p.resolve()):p.resolve() for p in inputs}
    before={name:digest(p) for name,p in paths.items()}

    def exact(expression,orders,incumbent=None):
        assert tuple(eval(expression,{'__builtins__':{},'range':range}))==tuple(orders)
        def fill(text,case,requested):
            assert tuple(requested)==tuple(orders)
            markers=getattr(M.T,'ORDER_MARKERS',{'tuple':'@O@'})
            selected=[marker for marker in markers.values() if marker in text]
            assert len(selected)==1 and text.count(selected[0])==1
            return text.replace('@A@',M.T.ALPHABETS[case]).replace(selected[0],expression)
        try:
            M.T.fill=fill
            build=M.builder(spec,orders)
        finally:
            M.T.fill=oldfill
        s0,s1=build(1,1,'xxxx')[2];rr,s2=M.with_slice(reader,s1-s0)
        try:p=M.pack(rr,build,alpha,orders)
        except M.NoFixedPoint:return dict(expression=expression,orders=orders,no_fixed_point=True)
        pr=M.primer_of(p['prog']);bp=(p['prog'][p['slice'][0]:p['slice'][1]]+rr).encode()
        dec=M.defs(p['prog'])['d'];default=dec.__defaults__[0]
        assert tuple(default)==tuple(orders)
        assert dec(p['x'],pr)==rr.encode()
        assert tuple(default)==tuple(orders), 'decoder mutated its default iterable'
        row=dict(expression=expression,expression_chars=len(expression),orders=orders,
                 default_type=type(default).__name__,typed_total=M.cost(p),apy_chars=M.chars(p['prog']),
                 exact_bits=p['x'].bit_length(),glyphs=len(M.b32(p['x'],alpha)),lines=p['C'],
                 s2=s2,reader_bytes=len(rr.encode()),reader_roundtrip=True,
                 apy_sha256=hashlib.sha256(pr).hexdigest(),bpy_sha256=hashlib.sha256(bp).hexdigest())
        if needs_r2_check(row,incumbent,objective,a.improvements_only):
            z=M.cm2_enc.encode(bundle,bp,orders)
            assert dec(int.from_bytes(z),bp)==bundle
            assert tuple(default)==tuple(orders), 'decoder mutated its default iterable'
            row.update(r2_checked=True,r2_roundtrip=True,roundtrip=True,r2_bytes=len(z),
                       r2_bits=int.from_bytes(z).bit_length(),r2_pages=gen.n_pages(len(z)))
            try:_,row['r2_blocks']=gen.gate_payload(z);row['gate']=row['r2_pages']<=M.R2_PAGES_BOUND
            except gen.PayloadRefused as e:row.update(gate=False,gate_reason=str(e))
        else:
            row.update(r2_checked=False,r2_roundtrip=None,roundtrip=None,gate=None,
                       r2_bytes=None,r2_bits=None,r2_pages=None,r2_blocks=None,
                       r2_not_run_reason='stage-2 print key does not strictly improve the incumbent')
        return row,p,bp

    initial_expression=order_text(start)
    init=exact(initial_expression,start);assert isinstance(init,tuple)
    incumbent=init[0];rows=[incumbent];objects={incumbent['expression']:init}
    # First test the same mathematical tuple, then nearby contiguous lengths.
    candidates=[(spelling['expression'],start) for spelling in argument_spellings(M.T,start)]
    nearby=[6,7,8,9,5,10,4,11,3,12,2,1]
    ns=[n for n in nearby if n<=a.max_range]+[n for n in range(1,a.max_range+1) if n not in nearby]
    candidates += [(f'range({n})',tuple(range(n))) for n in ns]
    candidates=list(dict.fromkeys((expression,orders) for expression,orders in candidates
                                  if expression!=initial_expression))
    winner=incumbent;stopped=False
    for expression,orders in candidates:
        result=exact(expression,orders,incumbent)
        row=result[0] if isinstance(result,tuple) else result
        rows.append(row)
        if isinstance(result,tuple):objects[expression]=result
        improve=row.get('gate') and objective.better(row,winner)
        if improve:winner=row
        print('STRICT GAIN' if improve else 'exact spelling',row,flush=True)
        if improve and a.stop_on_gain:stopped=True;break
    changed={name:dict(before=before[name],after=digest(p)) for name,p in paths.items() if digest(p)!=before[name]}
    record=dict(tree=str(tree),initial_style=initial_style,initial=incumbent,winner=winner,repriced=rows,
                strict_improvement=objective.better(winner,incumbent),stopped_on_gain=stopped,
                scope=dict(range_max=a.max_range,planned_candidates=len(candidates),completed_candidates=len(rows)-1,
                           actual_fixedpoint=True,actual_default_iterable=True,installed=False,
                           exact_reader_roundtrip=True,
                           r2_policy='incumbent and strict stage-2 print-key improvements' if a.improvements_only else 'all candidates',
                           r2_checked=sum(row.get('r2_checked',False) for row in rows),
                           r2_skipped=sum(row.get('r2_checked') is False for row in rows),
                           objective=objective.RULE),
                sources=before,input_changes=changed,seconds=time.time()-t0,
                runtime=dict(command=[sys.executable,*sys.argv],driver_sha256=digest(Path(__file__)),
                             git_head=git_value(tree,'rev-parse','HEAD'),python=sys.version))
    (out/'result.json').write_text(json.dumps(record,indent=2)+'\n')
    if changed:raise SystemExit('Inputs changed during probe; result invalid.')
    _,p,bp=objects[winner['expression']]
    (out/'a.py').write_text(p['prog']+'\n');(out/'b.py').write_bytes(bp)
    (out/'data.txt').write_text('\n'.join(p['dl'])+'\n')
    assert M.T.fill is oldfill
    print('WINNER',winner,'seconds',round(time.time()-t0,2),flush=True)


if __name__=='__main__':main()
