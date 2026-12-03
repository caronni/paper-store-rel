import json,collections,sys,csv,statistics as st
run=sys.argv[1]; tsvs=sys.argv[2:]
caps={}; cls={}
for o,t in enumerate(tsvs):
    for r in csv.DictReader(open(t),delimiter='\t'): cls[(o,int(r['region']))]=r['cls']
last=None; covers=[]; seen={}; scanjob=collections.defaultdict(list); pending_to=[]
for i,line in enumerate(open(run+'/events.jsonl')):
    e=json.loads(line); t=e['type']
    if t=='CaptureOpen': caps[e['capture']]=e['ordinal']
    elif t=='PoseCommitted': last=(caps[e['capture']],e['region_index'])
    elif t=='AddressCoverage': covers.append((last[0],last[1],{(a,b):bin(int(h,16)).count('1') for a,b,h in e['tiles']}))
    elif t=='TileOutcome':
        pending_to.append(e)
        if e['result']=='certified':
            k=(e['ty'],e['tx'],e['stream_id'])
            if k not in seen: seen[k]=[e['source'],None,i]
    elif t=='JobDone':
        if e['plugin']=='tiles.scan':
            pg,ty,tx,cap,lvl=e['subject']
            for to in pending_to:
                if to['source']=='tiles/scan' and to['result']=='certified' and (to['ty'],to['tx'])==(ty,tx):
                    k=(ty,tx,to['stream_id'])
                    if seen.get(k) and seen[k][0]=='tiles/scan' and seen[k][1] is None: seen[k][1]=caps[cap]
        pending_to=[]
strip=set(); chip=set(); p4=set(); p3=set()
bytile=collections.defaultdict(list)
for o,r,d in covers:
    c=cls.get((o,r))
    ks={k for k,v in d.items() if v>0}
    if c in ('P-2','none'): strip|=ks
    else:
        chip|=ks
        for k in ks: bytile[k].append((o,r,d[k]))
    if c=='P-4': p4|=ks
    if c=='P-3': p3|=ks
co=chip-strip
cert=collections.defaultdict(set)
for (ty,tx,s),v in seen.items(): cert[(ty,tx)].add(s)
coc=[k for k in co if cert.get(k)]
src=collections.Counter(); scancap=collections.Counter(); unk=0
for k in coc:
    for s in cert[k]:
        v=seen[(k[0],k[1],s)]; src[v[0]]+=1
        if v[0]=='tiles/scan': scancap[v[1]]+=1
print('chip-only certified',len(coc),'sources',src,'scan by capture ordinal',scancap)
# addressed in all three captures
print('chip-only certified addressed in all 3 caps',sum(1 for k in coc if len({o for o,r,s in bytile[k]})==3))
# distinct (view,chip) pairs, poses, best single-pose
def stats(tiles):
    pairs=[len({(o,r) for o,r,s in bytile[k]}) for k in tiles]; poses=[len(bytile[k]) for k in tiles]; best=[max(s for o,r,s in bytile[k]) for k in tiles]
    return st.median(pairs),min(pairs),max(pairs),st.median(poses),st.median(best)
print('certified chip-only: pairs median/min/max, poses median, best median',stats(coc))
unc=[k for k in co if not cert.get(k)]; print('uncertified chip-only',len(unc),stats(unc))
# P-4-only tiles
p4only=p4-strip-p3; p4c=[k for k in p4only if cert.get(k)]
print('P-4-only tiles',len(p4only),'certified',len(p4c),'streams',sum(len(cert[k]) for k in p4c))
print('chip-only certified touching P-3',sum(1 for k in coc if k in p3))
# scan-pass stitched: number of distinct regions of that capture covering tile
hist=collections.Counter()
for k in coc:
    for s in cert[k]:
        v=seen[(k[0],k[1],s)]
        if v[0]=='tiles/scan':
            hist[len({r for o,r,ss in bytile[k] if o==v[1]})]+=1
print('scan-pass chip-only by #regions of that capture on tile',sorted(hist.items()))
