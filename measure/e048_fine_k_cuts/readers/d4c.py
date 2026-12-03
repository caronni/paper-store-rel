import json,collections,sys,csv
run=sys.argv[1]; tsvs=sys.argv[2:]
caps={}; cls={}
for o,t in enumerate(tsvs):
    for r in csv.DictReader(open(t),delimiter='\t'): cls[(o,int(r['region']))]=r['cls']
nwc=collections.Counter(); win=collections.defaultdict(set); last=None; covers=[]
for line in open(run+'/events.jsonl'):
    e=json.loads(line); t=e['type']
    if t=='CaptureOpen': caps[e['capture']]=e['ordinal']
    elif t=='WindowSettled':
        o=caps[e['capture']]; c=cls.get((o,e['region_index']))
        if c=='P-4':
            nwc[(o,e['state'])]+=1
            if e['state'].startswith('no_word'): win[o].add((e['region_index'],e['level_index'],tuple(e['extent_cells'])))
    elif t=='PoseCommitted': last=(caps[e['capture']],e['region_index'],e['route'])
    elif t=='AddressCoverage':
        covers.append(last+({(a,b):bin(int(h,16)).count('1') for a,b,h in e['tiles']},))
print({k:v for k,v in nwc.items() if k[1].startswith('no_word')})
print('distinct P-4 windows with no_word',{o:len(s) for o,s in win.items()})
for o in sorted(set(c[0] for c in covers)):
    for c in ('none','P-2'):
        best=collections.defaultdict(int); tiles=set()
        for oo,r,route,d in covers:
            if oo==o and cls.get((oo,r))==c:
                for k,v in d.items():
                    best[k]=max(best[k],v)
        if best: print('cap',o,c,'tiles',len(best),'>=100:',sum(v>=100 for v in best.values()),'>=90:',sum(v>=90 for v in best.values()),'>0:',sum(v>0 for v in best.values()))
    # regions per class max
    for r in range(10):
        if cls.get((o,r))=='P-2':
            v=[max(d.values()) for oo,rr,route,d in covers if oo==o and rr==r and d]
            print('  cap',o,'P-2 region',r,'max',max(v) if v else None)
