import json, sys, collections
R='scratch/e049-placement/'
ex={}
for l in open(R+sys.argv[1]+'/events.jsonl'):
    if '"JobDone"' not in l: continue
    e=json.loads(l); s=e['subject']
    sh=tuple(type(x).__name__ for x in s) if isinstance(s,list) else type(s).__name__
    k=(e['plugin'],sh)
    if k not in ex: ex[k]=[0,str(s)[:120]]
    ex[k][0]+=1
for k,v in sorted(ex.items(),key=str): print(k,v)
