"""Source-aware CM2 order search, followed by actual primer fixed points.

This driver reads the selected optimizer worktree, including its model and
current frozen names. It writes only --out unless --install-frontier is passed.
The selected worktree's evx/C mirror must already match its Python encoder.
"""
import argparse,ast,hashlib,heapq,itertools,json,math,subprocess,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent

def literal(o):return str(tuple(o)).replace(' ','')

def order_formatter(template,spec):
    """Price the frozen edit's actual order expression, including older templates.

    Applying the edits selects the marker once. Rendering that marker with
    T.fill then uses precisely the same formatter as T.typed_text/builders.
    """
    text=template.apply_edits(spec['edits'])
    markers=getattr(template,'ORDER_MARKERS',{'tuple':'@O@'})
    selected=[(style,marker) for style,marker in markers.items() if marker in text]
    assert len(selected)==1, 'edited template must select exactly one order spelling'
    style,marker=selected[0]
    assert text.count(marker)==1, 'edited template must contain one order placeholder'
    return style,lambda orders:template.fill(marker,spec['case'],orders)

def choose(priced,incumbent,objective):
    """Bits rank search candidates; only the owner's print key replaces an incumbent."""
    good=[r for r in priced if r.get('gate')]
    if not good:raise ValueError('No exactly priced tuple passes the R2 gate.')
    proxy=min(good,key=lambda r:(r['typed_total'],r['apy_chars'],r['exact_bits'],tuple(r['orders'])))
    keep=incumbent.get('gate') and not objective.better(proxy,incumbent)
    winner=incumbent if keep else proxy
    decision=dict(rule=objective.RULE,incumbent_retained=bool(keep),
                  strict_improvement=objective.better(winner,incumbent),
                  reason='incumbent stays on an equal or better print key' if keep
                         else 'candidate improves print key' if objective.better(winner,incumbent)
                         else 'incumbent fails the R2 gate; report the best feasible candidate')
    return winner,proxy,decision

def git_value(tree,*args):
    p=subprocess.run(['git','-C',str(tree),*args],capture_output=True,text=True)
    return p.stdout.strip() if p.returncode==0 else None

def order_argument(expression,orders):
    """Evaluate only integer sequences and range forms used by the catalog."""
    expected=tuple(orders)
    try:node=ast.parse(expression,mode='eval').body
    except SyntaxError as error:raise ValueError('invalid order expression') from error
    def integer(n):
        if not isinstance(n,ast.Constant) or type(n.value) is not int:
            raise ValueError('order expressions require integer constants')
        return n.value
    def sequence(n):
        if isinstance(n,ast.Call):
            if not (isinstance(n.func,ast.Name) and n.func.id=='range'
                    and not n.keywords and 1<=len(n.args)<=3):
                raise ValueError('only range() calls are allowed in order expressions')
            value=range(*(integer(v) for v in n.args))
        elif isinstance(n,(ast.Tuple,ast.List)):
            items=[]
            for item in n.elts:
                items.extend(sequence(item.value)) if isinstance(item,ast.Starred) else items.append(integer(item))
                if len(items)>len(expected):raise ValueError('order expression has too many entries')
            value=tuple(items) if isinstance(n,ast.Tuple) else items
        else:raise ValueError('order expression must be a tuple, list, or range')
        if len(value)>len(expected):raise ValueError('order expression has too many entries')
        return value
    value=sequence(node)
    if tuple(value)!=expected:raise ValueError('order expression changes the numerical order sequence')
    return value

def argument_spellings(template,orders):
    """Unique equivalent expressions, retaining every catalog style's label."""
    unique={}
    styles=getattr(template,'ORDER_MARKERS',{'tuple':'@O@'})
    for style in styles:
        expression=template.order_spelling(orders,style) if hasattr(template,'order_spelling') else literal(orders)
        order_argument(expression,orders)
        unique.setdefault(expression,[]).append(style)
    return [dict(expression=expression,styles=styles) for expression,styles in unique.items()]

def override(reader,orders,expression=None):
    """Add/replace the tuple argument of the reader's single call to d()."""
    expression=literal(orders) if expression is None else expression
    order_argument(expression,orders)
    nodes=[n for n in ast.walk(ast.parse(reader)) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=='d']
    assert len(nodes)==1 and len(nodes[0].args) in (2,3)
    n=nodes[0];lines=reader.splitlines(keepends=True)
    offset=lambda row,col:sum(map(len,lines[:row-1]))+col
    if len(n.args)==2:
        at=offset(n.end_lineno,n.end_col_offset)-1
        result=reader[:at]+','+expression+reader[at:]
    else:
        n=n.args[2];a=offset(n.lineno,n.col_offset);b=offset(n.end_lineno,n.end_col_offset)
        result=reader[:a]+expression+reader[b:]
    calls=[n for n in ast.walk(ast.parse(result)) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=='d']
    if len(calls)!=1 or len(calls[0].args)!=3 or calls[0].keywords:
        raise ValueError('order expression must occupy exactly one positional d() argument')
    if ast.dump(calls[0].args[2])!=ast.dump(ast.parse(expression,mode='eval').body):
        raise ValueError('inserted order argument differs from the requested expression')
    return result

def install_frontier(tree,winner):
    p=tree/'stage1/template.py';src=p.read_text();nodes=ast.parse(src).body
    frontier=next(n for n in nodes if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FRONTIER' for t in n.targets))
    # Preserve the target's separate compatibility/KAT tuple (LONG_TUPLE).
    src=src.replace(ast.get_source_segment(p.read_text(),frontier),'FRONTIER = ('+literal(winner)+',)',1)
    before=hashlib.sha256(p.read_bytes()).hexdigest()
    compile(src,str(p),'exec');p.write_text(src)
    return dict(path=str(p),before_sha256=before,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tree',type=Path,required=True,help='target bootstrap/ directory')
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--case',choices=['upper','lower'],default='upper')
    ap.add_argument('--start',help='incumbent tuple; default is the target template FRONTIER[0]')
    ap.add_argument('--frozen',type=Path);ap.add_argument('--reader',type=Path);ap.add_argument('--bundle',type=Path)
    ap.add_argument('--width',type=int,default=17,help='exhaustive low-order width above fixed0..3')
    ap.add_argument('--shortlist',type=int,default=64);ap.add_argument('--exact',type=int,default=20)
    ap.add_argument('--max-local-rounds',type=int,default=8)
    ap.add_argument('--estimate',action='store_true');ap.add_argument('--install-frontier',action='store_true')
    a=ap.parse_args()
    if a.install_frontier and a.case!='upper':ap.error('--install-frontier uses the upper-case print objective')
    if a.width<0 or a.shortlist<1 or a.exact<1 or a.max_local_rounds<0:ap.error('search bounds must be nonnegative; shortlist and exact must be positive')
    tree=a.tree.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    sys.path[:0]=[str(tree/'stage1'),str(tree/'typed'),str(tree)]
    import make_typed as M
    import evx,orders_pool,gen,objective
    spec=M.load_spec(a.case,str(a.frozen or tree/f'stage1/frozen_{a.case}.json'))
    order_style,order_text=order_formatter(M.T,spec)
    reader=M.reader_text(str(a.reader or tree/'r2reader/reader_lite_v1.py'))
    calls=[n for n in ast.walk(ast.parse(reader)) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=='d']
    assert len(calls)==1 and len(calls[0].args)==2, 'shared path requires exactly one d() call with two arguments in the reader'
    bundle=(a.bundle or tree/'stage3/c.py').read_bytes();alpha=M.T.ALPHABETS[a.case]
    start=tuple(map(int,a.start.split(','))) if a.start else tuple(M.T.FRONTIER[0]);t0=time.time()

    def bake(o,r=reader):
        b=M.builder(spec,o);s0,s1=b(1,1,'xxxx')[2];rr,s2=M.with_slice(r,s1-s0)
        return b,rr,s2

    def exact(o,o3=None,expression=None):
        expression=(literal(o3) if expression is None else expression) if o3 is not None else None
        argument=order_argument(expression,o3) if o3 is not None else None
        b,rr,s2=bake(o,reader if o3 is None else override(reader,o3,expression))
        try:p=M.pack(rr,b,alpha,o)
        except M.NoFixedPoint:return dict(orders=o,r2_orders=o3 if o3 is not None else o,
                                         r2_expression=expression,no_fixed_point=True)
        pr=M.primer_of(p['prog']);bp=(p['prog'][p['slice'][0]:p['slice'][1]]+rr).encode()
        dec=M.defs(p['prog'])['d'];assert dec(p['x'],pr)==rr.encode()
        z=M.cm2_enc.encode(bundle,bp,o3 if o3 is not None else o)
        restored=dec(int.from_bytes(z),bp,argument) if o3 is not None else dec(int.from_bytes(z),bp)
        assert restored==bundle
        if argument is not None:assert tuple(argument)==tuple(o3), 'decoder mutated the explicit order argument'
        row=dict(orders=o,r2_orders=o3 if o3 is not None else o,r2_expression=expression,
                 r2_argument_type=type(argument).__name__ if argument is not None else 'default',
                 typed_total=M.cost(p),apy_chars=M.chars(p['prog']),
                 exact_bits=p['x'].bit_length(),glyphs=len(M.b32(p['x'],alpha)),lines=p['C'],
                 reader_bytes=len(rr.encode()),s2=s2,r2_bytes=len(z),r2_bits=int.from_bytes(z).bit_length(),
                 r2_pages=gen.n_pages(len(z)),roundtrip=True,
                 apy_sha256=hashlib.sha256(pr).hexdigest(),reader_sha256=hashlib.sha256(rr.encode()).hexdigest(),
                 bpy_sha256=hashlib.sha256(bp).hexdigest(),r2_sha256=hashlib.sha256(z).hexdigest())
        try:_,row['r2_blocks']=gen.gate_payload(z);row['gate']=row['r2_pages']<=M.R2_PAGES_BOUND
        except gen.PayloadRefused as e:row.update(gate=False,gate_reason=str(e))
        return row,p,rr,bp

    inputs=[tree/'stage1/template.py',tree/'typed/cm2_enc.py',tree/'typed/cm2x.c',
            a.frozen or tree/f'stage1/frozen_{a.case}.json',a.reader or tree/'r2reader/reader_lite_v1.py',
            a.bundle or tree/'stage3/c.py',Path(M.__file__),Path(evx.__file__),Path(orders_pool.__file__),
            Path(gen.__file__),Path(objective.__file__)]
    source_paths={(str(p.resolve().relative_to(tree)) if p.resolve().is_relative_to(tree) else str(p.resolve())):p.resolve() for p in inputs}
    source_hashes={name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in source_paths.items()}
    initial=exact(start)
    if not isinstance(initial,tuple):
        raise SystemExit(f'Incumbent orders {start} have no exact line fixed point; pass a viable --start tuple.')
    initrow,initp,initrr,initbp=initial
    fixtures=[('stage2',initrr.encode(),M.primer_of(initp['prog'])),('stage3',bundle,initbp)]
    record=dict(tree=str(tree),case=a.case,start=start,initial=initrow,
        runtime=dict(command=[sys.executable,*sys.argv],python=sys.version,git_head=git_value(tree,'rev-parse','HEAD'),
                     git_tracked_status=git_value(tree,'status','--porcelain','--untracked-files=no'),
                     driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),
        parameters=dict(width=a.width,shortlist=a.shortlist,exact=a.exact,max_local_rounds=a.max_local_rounds),scope={
        'low_search':'0..3 fixed, all subsets of lowest --width orders above3',
        'high_search':'forward insertion from top16 low tuples, actual frozen order-expression length penalty for stage2',
        'actual_search':'shared tuple candidates rebuilt with actual tuple text, readerS2/check, approximate line fixedpoint; add/drop/swap local search can change0..3',
        'exact':'actual M.pack fixedpoint and adaptive d roundtrips; R2 exact gate',
        'objective':f'{a.case} typed total then a.py chars, subject to R2 gate; incumbent stays on ties',
        'search_proxy':'exact bits rank candidates inside an equal print key; they do not authorize installation',
        'separate':'stage2 default retained; eight numeric stage3 shortlist tuples, unique expressions across five catalog styles exactly added in compressed reader call; no R2 header or per-candidate name optimization'},
        order_spelling=dict(style=order_style,incumbent_expression=order_text(start),
                            screening_penalty='len(T.fill(selected_order_marker, case, orders))'),
        sources=source_hashes)
    screens={};pools={}
    for name,data,primer in fixtures:
        table=orders_pool.table(data,primer);k=max([3]+[k for k,_,f in table if f>=orders_pool.RULE])
        pool=tuple(range(k+1));pools[name]=pool;low=tuple(range(4,min(k+1,4+a.width)));high=tuple(range(4+len(low),k+1))
        model=evx.Text(data,primer,max(k,max(start)));allsc={}
        def score(o):
            if o not in allsc:
                bits=model.bits(o);allsc[o]=(bits/5*(1+4/60)+len(order_text(o))) if name=='stage2' else bits
            return allsc[o]
        # Check the exact model against the target tree's Python implementation.
        trip=M.cm2_enc.model(data,primer,start)
        want=sum(-math.log2((p1 if y else p0)/(p0+p1)) for y,p0,p1 in trip)
        assert abs(model.bits(start)-want)<1e-7,(name,model.bits(start),want)
        tt=time.time()
        for _ in range(100):model.bits(start)
        per=(time.time()-tt)/100
        info=dict(pool=pool,low=low,high=high,subsets=2**len(low),milliseconds_per_tuple=per*1000,estimated_serial_seconds=per*2**len(low))
        print(name,'estimate',info,flush=True)
        if a.estimate:
            record[name]=info;continue
        for bits in range(1<<len(low)):
            o=(0,1,2,3)+tuple(v for j,v in enumerate(low) if bits>>j&1)
            score(o)
            if bits and bits%32768==0:print(name,'subsets',bits,'/',1<<len(low),flush=True)
        seeds=heapq.nsmallest(16,allsc,key=allsc.get)
        for cur in seeds:
            while True:
                choices=[tuple(sorted((*cur,k))) for k in high if k not in cur]
                if not choices:break
                nxt=min(choices,key=score)
                if score(nxt)>=score(cur):break
                cur=nxt
        score(start)
        best=heapq.nsmallest(a.shortlist,allsc,key=allsc.get)
        if start not in best:best.append(start)
        screens[name]=best;info.update(tuples_scored=len(allsc),top=[dict(orders=o,score=allsc[o]) for o in best])
        record[name]=info
        print(name,'screened',len(allsc),'best',best[:3],flush=True)
    if a.estimate:
        (out/'estimate.json').write_text(json.dumps(record,indent=2)+'\n');return

    actual={}
    def actual_cost(o):
        if o in actual:return actual[o]['smooth']
        b,rr,s2=bake(o);raw=rr.encode();r=M.check(0,rr,alpha);lines=initp['C']
        seen=[]
        for _ in range(4):
            prog,_,_=b(len(raw),lines,r);pr=M.primer_of(prog)
            bits=evx.Text(raw,pr,max(o)).bits(o);seen.append((lines,bits,M.chars(prog)))
            nextlines=max(1,math.ceil((bits+2)/300))
            if nextlines==lines:break
            if any(c==nextlines for c,_,_ in seen):break
            lines=nextlines
        lines,bits,chars=min(seen,key=lambda q:q[1]/5*(1+4/60)+q[2])
        actual[o]=dict(orders=o,smooth=chars+bits/5*(1+4/60),ideal_bits=bits,apy_chars=chars,lines=lines,s2=s2)
        return actual[o]['smooth']
    for o in screens['stage2']:actual_cost(o)
    cur=min(actual,key=lambda o:(actual_cost(o),o));path=[];pool=pools['stage2']
    for _ in range(a.max_local_rounds):
        path.append(cur);neighbors={cur}
        for old in cur:
            if len(cur)>1:neighbors.add(tuple(k for k in cur if k!=old))
        for new in pool:
            if new not in cur:
                neighbors.add(tuple(sorted((*cur,new))))
                for old in cur:neighbors.add(tuple(sorted((*[k for k in cur if k!=old],new))))
        nxt=min(neighbors,key=lambda o:(actual_cost(o),o))
        if actual_cost(nxt)>=actual_cost(cur):break
        cur=nxt
    candidates=heapq.nsmallest(a.exact,actual,key=lambda o:(actual_cost(o),o))
    if start not in candidates:candidates.append(start)
    priced=[];objects={}
    for o in candidates:
        result=exact(o)
        if isinstance(result,tuple):row,*_=result;objects[o]=result
        else:row=result
        priced.append(row);print('exact shared',row,flush=True)
    winner,proxy,choice=choose(priced,initrow,objective)
    chosen=tuple(winner['orders']);bestrow,p,rr,bp=objects[chosen]
    separate=[]
    for o3 in screens['stage3'][:8]:
        for spelling in argument_spellings(M.T,o3):
            result=exact(chosen,o3,spelling['expression']);row=result[0] if isinstance(result,tuple) else result
            row['r2_expression_styles']=spelling['styles']
            separate.append(row);print('exact separate',row,flush=True)
    separate_winner,separate_proxy,separate_choice=choose([winner,*separate],winner,objective)
    final_hashes={name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in source_paths.items()}
    changed={name:dict(before=record['sources'][name],after=after)
             for name,after in final_hashes.items() if after!=record['sources'][name]}
    record.update(actual_candidates=list(actual.values()),local_path=path,repriced=priced,winner=winner,
                  proxy_winner=proxy,choice=choice,separate=separate,
                  separate_owner_winner=separate_winner,separate_proxy_winner=separate_proxy,
                  separate_choice={**separate_choice,'installed':False},
                  input_changes=changed,seconds=time.time()-t0)
    if changed and a.install_frontier:
        record['frontier_install']=dict(installed=False,reason='inputs changed while searching')
    (out/'search.json').write_text(json.dumps(record,indent=2)+'\n')
    if changed:
        raise SystemExit('Inputs changed during search; result invalid, rerun after stabilization. See search.json.')
    (out/'a.py').write_text(p['prog']+'\n');(out/'b.py').write_bytes(bp);(out/'data.txt').write_text('\n'.join(p['dl'])+'\n')
    if a.install_frontier:
        if choice['strict_improvement']:
            record['frontier_install']=dict(installed=True,**install_frontier(tree,chosen))
        else:
            record['frontier_install']=dict(installed=False,reason='no strict improvement in the print objective')
        (out/'search.json').write_text(json.dumps(record,indent=2)+'\n')
    print('WINNER',winner,'seconds',round(time.time()-t0,2),flush=True)

if __name__=='__main__':main()
