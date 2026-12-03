"""Compare CM2 counter models on fixed chain texts and actual primers.

This separates model effects from rewriting the self-primer. The sibling chain
experiment does the latter. No production file is modified. Run with the repo
venv Python; --source names a checkout with a built stage-1 chain and d.py.
All generated results and the compiled scorer go under required --out.
"""
from pathlib import Path
import argparse, ctypes, hashlib, itertools, json, math, subprocess, sys, time

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
BASE = (1, 1, 4, 2, 1, 0, 0, 0)  # prior, increment, divisor, add, boost, shift, cap, mode
USER = (2, 4, 9, 7, 1, 0, 0, 0)

def write_rows(path, rows):
    """Keep large numeric screens reviewable: one complete result per line."""
    path.write_text('[\n' + ',\n'.join(json.dumps(row) for row in rows) + '\n]\n')

def contexts(data, primer, orders, tagged=False):
    import numpy as np
    table, h, ids, ys = {}, 0, [], []
    masks = [(1 << (8*k))-1 for k in orders]
    history_mask = max(masks)
    for byte in primer+data:
        hs=[h&m for m in masks]
        u=1
        for j in range(8):
            row=[]
            for w, v in enumerate(hs):
                key=(v,u,w) if tagged else (v,u)
                if key not in table: table[key]=len(table)
                row.append(table[key])
            y=byte>>(7-j)&1
            ids.append(row);ys.append(y);u=u*2+y
        h=(h*256+byte)&history_mask
    return np.array(ids,dtype=np.uint32),np.array(ys,dtype=np.uint8),len(table)

def setup(source, out, stage1=None, d_orders=(0,1,2,3,5,8,12,16)):
    source=Path(source).resolve()
    stage1=Path(stage1).resolve() if stage1 else source/'bootstrap/build/sheets/stage1/upper'
    rec=json.loads((stage1/'build.json').read_text())
    a=(stage1/'a.py').read_bytes().strip();b=(stage1/'b.py').read_bytes()
    d=source/'bootstrap/build/stage4/d.py'
    texts=[('stage2',b[rec['slice'][1]-rec['slice'][0]:],a,rec['orders']),
           ('stage3',(source/'bootstrap/stage3/c.py').read_bytes(),b,rec['orders']),
           ('stage4',d.read_bytes(),b'',d_orders)]
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    library=out/'score.so'
    subprocess.run(['cc','-O3','-shared','-fPIC',str(HERE/'score.c'),'-o',str(library),'-lm'],check=True)
    lib=ctypes.CDLL(str(library))
    fn=lib.score
    fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_long,ctypes.c_int,
                 ctypes.c_long,ctypes.c_long]+[ctypes.c_int]*7+[
                 ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
    fn.restype=None
    fixtures=[]
    for name,data,primer,orders in texts:
        ids,ys,nctx=contexts(data,primer,orders)
        fixtures.append(dict(name=name,data=data,primer=primer,orders=orders,ids=ids,ys=ys,nctx=nctx))
    return fn,fixtures

def score(fn,f,params,priors=None,trip=False):
    import numpy as np
    prior,inc,div,add,boost,shift,cap,mode=params
    ps=np.array(priors or [prior],dtype=np.int32)
    out=np.empty(len(ps),dtype=np.float64)
    tr=np.empty((8*len(f['data']),2),dtype=np.uint64) if trip else None
    fn(f['ids'].ctypes.data,f['ys'].ctypes.data,len(f['ys']),len(f['orders']),f['nctx'],
       8*len(f['primer']),inc,div,add,boost,shift,cap,mode,ps.ctypes.data,len(ps),
       out.ctypes.data,None if tr is None else tr.ctypes.data)
    return (out/8).tolist(),tr

def reference(f,params):
    prior,inc,div,add,boost,shiftmode,cap,mode=params
    table,h,out={},0,[]
    masks=[(1<<(8*k))-1 for k in f['orders']]
    history_mask=max(masks)
    for i,byte in enumerate(f['primer']+f['data']):
        hs=[h&m for m in masks];u=1
        for j in range(8):
            pairs=[table.setdefault((v,u),[0,0]) for v in hs]
            sh=lambda w:[w,w-w//4,w+w//4,w*3//4,0][shiftmode]
            p=[prior+sum(c[y]<<(sh(w)+boost*(c[1-y]==0)) for w,c in enumerate(pairs)) for y in (0,1)]
            y=byte>>(7-j)&1
            if i>=len(f['primer']):out.append((y,*p))
            for c in pairs:
                old=c[1-y]
                v=[old//div+add,old*(div-1)//div,max(old-add,0),(old+add)//div][mode]
                c[y]+=inc
                if cap:c[y]=min(cap,c[y])
                c[1-y]=min(old,v)
            u=u*2+y
        h=(h*256+byte)&history_mask
    return out

def exact(fn,f,params,verify=True):
    vals,tr=score(fn,f,params,trip=True)
    ys=f['ys'][8*len(f['primer']):]
    rows=[(int(y),int(p[0]),int(p[1])) for y,p in zip(ys,tr)]
    if verify:
        assert rows==reference(f,params), (f['name'],params,'C/Python model mismatch')
    x=0
    for y,p0,p1 in reversed(rows):
        py=p1 if y else p0
        x=x//py*(p0+p1)+(p0 if y else 0)+x%py
    bits=x.bit_length()
    # An independent flat bit-history decoder generates its probabilities from
    # decoded bits; it does not consume the encoder's recorded probability trace.
    prior,inc,div,add,boost,shiftmode,cap,mode=params
    state=x;history=pos=0;table={};primer=f['primer']
    while (bit_in_byte:=pos%8)|state:
        pairs=[table.setdefault((history&((1<<(8*k+bit_in_byte))-1),bit_in_byte),[0,0]) for k in f['orders']]
        sh=lambda w:[w,w-w//4,w+w//4,w*3//4,0][shiftmode]
        p=[prior+sum(c[y]<<(sh(w)+boost*(c[1-y]==0)) for w,c in enumerate(pairs)) for y in (0,1)]
        if pos<8*len(primer):y=primer[pos//8]>>(7-bit_in_byte)&1
        else:
            s=sum(p);slot=state%s;y=int(slot>=p[0]);state=state//s*p[y]+slot-p[0]*y
        for c in pairs:
            old=c[1-y];v=[old//div+add,old*(div-1)//div,max(old-add,0),(old+add)//div][mode]
            c[y]+=inc
            if cap:c[y]=min(cap,c[y])
            c[1-y]=min(old,v)
        history=history*2+y;pos+=1
    assert history.to_bytes(pos//8,'big')[len(primer):]==f['data']
    return dict(ideal_bytes=vals[0],exact_bits=bits,exact_bytes=(bits+7)//8,
                glyphs=(bits+4)//5,roundtrip=True,independent_decoder=True,c_python_identical=verify)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,required=True,help='source repository root')
    ap.add_argument('--stage1',type=Path,help='upper chain build; default: SOURCE/bootstrap/build/sheets/stage1/upper')
    ap.add_argument('--out',type=Path,required=True,help='directory for result JSON and compiled scorer')
    ap.add_argument('--d-orders',default='0,1,2,3,5,8,12,16',help='comma-separated stage-4 context orders')
    ap.add_argument('--phase',choices=['grid','extras','exact','all'],default='all')
    args=ap.parse_args()
    try:
        d_orders=tuple(map(int,args.d_orders.split(',')))
        if not d_orders or min(d_orders)<0:raise ValueError
    except ValueError:ap.error('--d-orders must be nonnegative comma-separated integers')
    out=args.out.resolve()
    needed=['grid.json'] if args.phase=='extras' else ['grid.json','extras.json'] if args.phase=='exact' else []
    for name in needed:
        if not (out/name).is_file():ap.error(f'{args.phase} requires {out/name}; run the earlier phases first')
    fn,fixtures=setup(args.source,out,args.stage1,d_orders);t=time.time()
    manifest=[]
    for f in fixtures:
        manifest.append(dict(name=f['name'],data_bytes=len(f['data']),primer_bytes=len(f['primer']),
            data_sha256=hashlib.sha256(f['data']).hexdigest(),primer_sha256=hashlib.sha256(f['primer']).hexdigest(),orders=f['orders']))
    (out/'fixtures.json').write_text(json.dumps(manifest,indent=2)+'\n')
    if args.phase in ('grid','all'):
        for f in fixtures:
            for p in [BASE,USER]:print('verify',f['name'],p,exact(fn,f,p),flush=True)
        rows={}
        for n,(inc,div,add) in enumerate(itertools.product(range(1,10),range(2,10),range(1,10)),1):
            costs=[score(fn,f,(1,inc,div,add,1,0,0,0),list(range(1,10)))[0] for f in fixtures]
            for j,prior in enumerate(range(1,10)):
                params=(prior,inc,div,add,1,0,0,0)
                rows[params]=[v[j] for v in costs]
            if n%50==0:print('grid',n,'/648',round(time.time()-t,1),'s',flush=True)
        packed=[dict(params=p,costs=c) for p,c in rows.items()]
        write_rows(out/'grid.json', packed)
    if args.phase=='grid':
        print('completed',args.phase,round(time.time()-t,2),'s',flush=True)
        return
    rows=json.loads((out/'grid.json').read_text())
    if args.phase in ('extras','all'):
        seeds=[BASE,USER]
        for j in range(3): seeds.extend(tuple(r['params']) for r in sorted(rows,key=lambda r:r['costs'][j])[:3])
        params=set(seeds)
        for p in seeds:
            for index,values in [(4,[0,2]),(5,[1,2,3,4]),(6,[16,32,64,128,256]),(7,[1,2,3])]:
                for v in values:
                    q=list(p);q[index]=v;params.add(tuple(q))
        extra=[]
        for p in sorted(params):extra.append(dict(params=p,costs=[score(fn,f,p)[0][0] for f in fixtures]))
        write_rows(out/'extras.json', extra)
        print('extras',len(extra),flush=True)
    if args.phase in ('exact','all'):
        rows+=json.loads((out/'extras.json').read_text())
        finalists={BASE,USER,(1,2,8,4,1,0,0,0)}
        for j in range(3):finalists.update(tuple(r['params']) for r in sorted(rows,key=lambda r:r['costs'][j])[:3])
        finals=[]
        for p in sorted(finalists):
            results={f['name']:exact(fn,f,p) for f in fixtures}
            finals.append(dict(params=p,results=results));print('exact',p,results,flush=True)
        (out/'exact.json').write_text(json.dumps(finals,indent=2)+'\n')
    print('completed',args.phase,round(time.time()-t,2),'s',flush=True)

if __name__=='__main__':main()
