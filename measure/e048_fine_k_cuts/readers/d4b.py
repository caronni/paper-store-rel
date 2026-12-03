import json,collections,sys,csv,statistics as st
run=sys.argv[1]; tsvs=sys.argv[2:]
p=run+'/events.jsonl'
caps={}; ordcap={}
cls={}  # (ord, region)->cls
for o,t in enumerate(tsvs):
    for r in csv.DictReader(open(t),delimiter='\t'): cls[(o,int(r['region']))]=r['cls']
routes=collections.Counter(); wordposes=[]; words=[]
poses=[]; last_pose=None
covers=[]  # (ord, region, route, {tile:bits})
settle=collections.defaultdict(set); nwc=collections.Counter()
seen=set(); cert_tiles=collections.defaultdict(set); idx=0; dist_at={}
firstsrc={}
mm=collections.defaultdict(list)
for i,line in enumerate(open(p)):
    e=json.loads(line); t=e['type']
    if t=='CaptureOpen': caps[e['capture']]=e['ordinal']
    elif t=='PoseCommitted':
        o=caps[e['capture']]; routes[e['route']]+=1; last_pose=(o,e['region_index'],e['route'],e['mismatch'],i)
        mm[e['route']].append(e['mismatch'])
        if e['route']=='word': wordposes.append((o,e['region_index'],round(e['mismatch'],3)))
    elif t=='AddressCoverage':
        d={(a,b):bin(int(h,16)).count('1') for a,b,h in e['tiles']}
        covers.append(last_pose+(d,)); last_pose=None
    elif t=='WordOutcome': words.append((e['ty'],e['tx'],e['errors'],e['sites']))
    elif t=='WindowSettled':
        o=caps[e['capture']]; settle[(o,e['region_index'])].add(e['state'])
        if e['state'].startswith('no_word_candidate') and cls.get((o,e['region_index']))=='P-4': nwc[o]+=1
    elif t=='TileOutcome' and e['result']=='certified':
        k=(e['ty'],e['tx'],e['stream_id'])
        if k not in seen:
            seen.add(k); cert_tiles[(e['ty'],e['tx'])].add(e['stream_id']); firstsrc[k]=(e['source'],i)
    if t=='JobDone' and i in (48262,):
        pass
    if i==48262: dist_at[48262]=len(seen)
print('routes',routes)
print('word poses',wordposes)
print('words',words)
print('mismatch median/max by route',{r:(round(st.median(v),3),round(max(v),3)) for r,v in mm.items()})
cold=mm['correlation']; print('n cold',len(cold))
print('streams certified by idx 48262 (inclusive)',dist_at)
# placed per (ord,region)
placed=collections.defaultdict(list)
for c in covers: placed[(c[0],c[1])].append(c)
# first route per placed region
fr=collections.Counter(); fr_cls=collections.Counter()
for k,v in placed.items():
    fr[v[0][2]]+=1; fr_cls[(cls.get(k),v[0][2])]+=1
print('first route per placed region',fr, fr_cls)
# max sites per pose by class
mx=collections.defaultdict(int)
for o,r,route,m,i,d in covers:
    c=cls.get((o,r))
    if d: mx[(o,c)]=max(mx[(o,c)],max(d.values()))
print('max sites per pose by (capture,class)',dict(mx))
# per region max for P-2 in 2400-1
for r in range(8):
    vals=[max(d.values()) for o,rr,route,m,i,d in covers if o==1 and rr==r and d]
    print(' 2400-1 strip region',r,'max sites',max(vals) if vals else None)
# block tiles at 100 sites
for o in (0,2):
    t100=set()
    for oo,r,route,m,i,d in covers:
        if oo==o and cls.get((oo,r))=='none':
            t100|={k for k,v in d.items() if v>=100}
    print(' block capture',o,'tiles at 100 sites',len(t100))
# addressed tiles
addr=set(); strip_t=set(); chip_t=set()
for o,r,route,m,i,d in covers:
    ks={k for k,v in d.items() if v>0}
    addr|=ks
    c=cls.get((o,r))
    if c in ('P-2','none'): strip_t|=ks
    else: chip_t|=ks
print('addressed tiles',len(addr),'never',400-len(addr))
print('certified tiles',len(cert_tiles),'both',sum(1 for v in cert_tiles.values() if len(v)==2),'streams',sum(len(v) for v in cert_tiles.values()))
print('strip tiles',len(strip_t),'rows',min(k[0] for k in strip_t),max(k[0] for k in strip_t),'outside rows 12-19',sorted(k for k in strip_t if k[0]<12))
s_cert=[k for k in strip_t if len(cert_tiles.get(k,()))==2]; print('strip tiles certified both',len(s_cert),'strip streams',sum(len(cert_tiles.get(k,())) for k in strip_t))
co=chip_t-strip_t; mixed=chip_t&strip_t; so=strip_t-chip_t
print('chip-only',len(co),'mixed',len(mixed),'strip-only',len(so))
coc=[k for k in co if cert_tiles.get(k)]; print('chip-only certified tiles',len(coc),'both',sum(1 for k in coc if len(cert_tiles[k])==2),'streams',sum(len(cert_tiles[k]) for k in coc))
src=collections.Counter(firstsrc[(k[0],k[1],s)][0] for k in coc for s in cert_tiles[k]); print('chip-only first sources',src)
rows=collections.Counter()
for k,v in cert_tiles.items(): rows['0-11' if k[0]<12 else '12-19']+=len(v)
print('certs by rows',rows, 'row14',sum(len(v) for k,v in cert_tiles.items() if k[0]==14))
# unplaced 2400-1 regions settle states
un=[r for (o,r),c in cls.items() if o==1 and (o,r) not in placed]
pat=collections.Counter(frozenset(settle[(1,r)]) for r in un)
print('unplaced 2400-1',len(un)); [print('  ',sorted(k),v) for k,v in pat.items()]
print('no_word_candidate on P-4 windows per capture',dict(nwc))
# false pose: strip region 6 coverage of rows<12
for o,r,route,m,i,d in covers:
    if any(k[0]<12 for k,v in d.items() if v>0) and cls.get((o,r)) in ('P-2','none'):
        print(' strip/block pose addressing row<12:',o,r,route,round(m,3),sorted(k for k,v in d.items() if v>0 and k[0]<12))
json.dump({'addr':sorted(addr),'cert':{f'{k[0]},{k[1]}':sorted(v) for k,v in cert_tiles.items()}},open('<tmp>','w'))
