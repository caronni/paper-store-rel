import json,collections,sys,csv
run=sys.argv[1]; tsvs=sys.argv[2:]
caps={}; cls={}
for o,t in enumerate(tsvs):
    for r in csv.DictReader(open(t),delimiter='\t'): cls[(o,int(r['region']))]=r['cls']
last=None; U=collections.defaultdict(lambda: collections.defaultdict(int)); per=[]
for line in open(run+'/events.jsonl'):
    e=json.loads(line); t=e['type']
    if t=='CaptureOpen': caps[e['capture']]=e['ordinal']
    elif t=='PoseCommitted': last=(caps[e['capture']],e['region_index'],e['route'])
    elif t=='AddressCoverage':
        for a,b,h in e['tiles']:
            U[(last[0],last[1])][(a,b)] |= int(h,16)
        per.append((last,e['tiles']))
for (o,r),d in sorted(U.items()):
    c=cls.get((o,r))
    if c in ('P-2','none','P-3'):
        vals=[bin(v).count('1') for v in d.values()]
        print(o,r,c,'union max',max(vals),'tiles',len(vals),'>=100',sum(x>=100 for x in vals),'>=90',sum(x>=90 for x in vals))
cm=collections.defaultdict(int)
for (o,r),d in U.items():
    if cls.get((o,r))=='P-4': cm[o]=max(cm[o],max(bin(v).count('1') for v in d.values()))
print('P-4 union-per-region max',dict(cm))
# word poses coverage at 100
for (last,tiles) in per:
    if last[2]=='word':
        print('word pose',last,'tiles',len(tiles),'at100',sum(bin(int(h,16)).count('1')>=100 for a,b,h in tiles))
