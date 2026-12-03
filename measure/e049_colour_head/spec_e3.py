"""Write spec E3: the lane-1 head of each run's first fit (B: its first
window alone, which its 0.14 cpu-s fire matches; A: its first seven,
which its 1.22 cpu-s fire matches; plus the neighbours 1 and 29 / 7)
applied to every level-1 window of the top two window rows placed in
both runs, then the receiver's own tile cut and scan attempt on tile
rows 0-4, all 36 columns, all three streams."""
import json, sys, pickle
exp = pickle.load(open(sys.argv[1], 'rb'))
pa, pb = exp['placements']['A'], exp['placements']['B']
block = sorted(w for w in set(pa) & set(pb) if w[1] == 1 and w[3][0] in (0, 160))
lanes = {}
for run in 'AB':
    fires = [c for c in exp['color'][run] if c[1] == 1]
    _r, _l, ncommit, ncert = fires[0]
    lanes[run] = ([w for w in exp['commits'][run][:ncommit] if w[1] == 1], ncert)
jobs = []
for run, n, geoms in (('A', 7, 'AB'), ('A', 1, 'A'), ('A', 29, 'A'),
                      ('B', 1, 'BA'), ('B', 7, 'B')):
    lane, ncert = lanes[run]
    for g in geoms:
        if any(w not in exp['placements'][g] for w in lane[:n]):
            print('skip', run, n, g); continue
        jobs.append(dict(name=f'E3_fit{run}_n{n}_geom{g}', fit_wids=[repr(w) for w in lane[:n]],
                         fit_geom=g, test_wids=[repr(w) for w in block], test_geom=g,
                         cert_run=run, cert_before=ncert, level=1, decode=[0, 5, 0, 36]))
json.dump(dict(jobs=jobs), open(sys.argv[2], 'w'), indent=1)
print(len(block), 'block windows;', [j['name'] for j in jobs])
