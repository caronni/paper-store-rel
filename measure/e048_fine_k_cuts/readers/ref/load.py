import json,collections,csv
B="build/"
A=B+"fine-cmy-cuts-analysis/all3/"
RUNS={"all3":"fine-cmy-cuts-all3/rundir.41151","1200":"fine-cmy-cuts-1200-1/rundir.40293","2400":"fine-cmy-cuts-2400-1/rundir.41048","pair":"fine-cmy-cuts-1200-4800/rundir.40522"}
DPI2O={1200.0:0,2400.0:1,4800.0:2}
O2F={0:"pieces-cap0-1200dpi.tsv",1:"pieces-cap1-2400dpi.tsv",2:"pieces-cap2-4800dpi.tsv"}
PIECE={}
for o,f in O2F.items():
    for r in csv.DictReader(open(A+f),delimiter="\t"): PIECE[(o,int(r["region"]))]=r
def pclass(o,reg):
    r=PIECE.get((o,reg))
    if r is None: return "nomeas"
    a=float(r["area"])
    return "strip" if a>300 else "chip"
def load(name):
    d=B+RUNS[name]
    rep=json.load(open(d+"/report.json")); ev=[json.loads(l) for l in open(d+"/events.jsonl")]
    sha2o={c["capture"]:DPI2O[c["dpi"]] for c in rep["capture_facts"]}
    poses=[]
    for i,e in enumerate(ev):
        if e["type"]=="PoseCommitted" and e.get("accepted",True):
            cov=[]
            for j in range(i+1,min(i+6,len(ev))):
                if ev[j]["type"]=="AddressCoverage": cov=ev[j]["tiles"];break
            poses.append(dict(i=i,o=sha2o[e["capture"]],reg=e["region_index"],route=e["route"],mm=e["mismatch"],
                cov={(t[0],t[1]):int(t[2],16) for t in cov},pr=e.get("page_origin_yx"),rot=e.get("rot_k"),ext=e.get("extent_cells")))
    cert=collections.defaultdict(list)
    for i,e in enumerate(ev):
        if e["type"]=="TileOutcome" and e["result"]=="certified": cert[(e["ty"],e["tx"],e["stream_id"])].append((i,e["source"]))
    scan=collections.defaultdict(list)   # (ty,tx) -> [(event, o, ncert)]
    for i,e in enumerate(ev):
        if e["type"]=="JobDone" and e["plugin"]=="tiles.scan":
            s=e["subject"]; scan[(s[1],s[2])].append((i,sha2o[s[3]],e["n_certificates"],s[4]))
    return rep,ev,sha2o,poses,cert,scan
pc=lambda v: bin(v).count("1")
