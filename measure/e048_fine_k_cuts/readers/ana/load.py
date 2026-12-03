import json, collections, csv
W='build/'
def load(run):
    rep=json.load(open(W+run+'/report.json'))
    ev=[json.loads(l) for l in open(W+run+'/events.jsonl')]
    sha2ord={c['capture']:c['ordinal'] for c in rep['capture_facts']}
    return rep,ev,sha2ord
def poses(ev,sha2ord):
    out=[]
    for i,e in enumerate(ev):
        if e['type']=='PoseCommitted':
            cov=None; word=None
            for j in range(i+1,min(i+8,len(ev))):
                if ev[j]['type']=='AddressCoverage' and cov is None: cov=ev[j]['tiles']
                if ev[j]['type']=='WordOutcome' and word is None: word=ev[j]
                if ev[j]['type']=='PoseCommitted': break
            out.append(dict(i=i,cap=sha2ord[e['capture']],reg=e['region_index'],route=e['route'],acc=e.get('accepted',True),mm=e['mismatch'],ext=e['extent_cells'],orig=e.get('page_origin_yx'),rot=e.get('rot_k'),cov=cov or [],word=word,level=e.get('level_index')))
    return out
def first_certs(ev,sha2ord):
    cert={}
    for i,e in enumerate(ev):
        if e['type']=='TileOutcome' and e['result']=='certified':
            k=(e['ty'],e['tx'],e['stream_id'])
            if k in cert: continue
            # find the JobDone that follows
            cap=None; plug=None
            for j in range(i+1,min(i+6,len(ev))):
                if ev[j]['type']=='JobDone':
                    s=ev[j]['subject']; plug=ev[j]['plugin']
                    for x in (s if isinstance(s,list) else [s]):
                        if isinstance(x,str) and x in sha2ord: cap=sha2ord[x]
                    break
            cert[k]=dict(src=e['source'],cap=cap,plug=plug,i=i)
    return cert
def tsv(path):
    return list(csv.DictReader(open(path),delimiter='\t'))
