"""Write spec E4: each run's lane-0 first fit on prefixes 1, 2, 3, 5 of
its lane-0 commit order (no certificates: none stood), to match the
fit's cpu (0.16 s in both runs) against the prefix length."""
import json, sys, pickle
exp = pickle.load(open(sys.argv[1], 'rb'))
jobs = []
for run in 'AB':
    fires = [c for c in exp['color'][run] if c[1] == 0]
    _r, _l, ncommit, ncert = fires[0]
    lane = [w for w in exp['commits'][run][:ncommit] if w[1] == 0]
    for n in (1, 2, 3, 5):
        if n <= len(lane):
            jobs.append(dict(name=f'E4_l0_fit{run}_n{n}', fit_wids=[repr(w) for w in lane[:n]],
                             fit_geom=run, test_wids=[], test_geom=run, cert_run=run,
                             cert_before=ncert, level=0))
json.dump(dict(jobs=jobs), open(sys.argv[2], 'w'), indent=1)
print([j['name'] for j in jobs])
