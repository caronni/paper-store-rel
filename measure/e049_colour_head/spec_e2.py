"""Write spec E2: each run's lane-1 FIRST FIT reproduced on prefixes of
that run's lane-1 commit order (the windows standing when the fire was
prepared are a prefix of the commits before its JobDone), with that
run's certificates minted before the fire, read through that run's
birth placements; the head then applied (assembly_job) to the ten test
windows of E1.  Cross arms: the same fit windows read on the other
run's placements."""
import json, sys, pickle
exp = pickle.load(open(sys.argv[1], 'rb'))
test10 = json.load(open(sys.argv[2]))['test10']
jobs = []
for run in 'AB':
    fires = [c for c in exp['color'][run] if c[1] == 1]
    _r, _l, ncommit, ncert = fires[0]
    lane = [w for w in exp['commits'][run][:ncommit] if w[1] == 1]
    for n in sorted({1, 2, 3, 5, 7, 10, 15, 20, len(lane)}):
        if n > len(lane):
            continue
        for geom in ('AB' if n in (1, 3, 7, len(lane)) else run):
            if any(w not in exp['placements'][geom] for w in lane[:n]):
                continue
            jobs.append(dict(name=f'E2_fit{run}_n{n}_geom{geom}',
                             fit_wids=[repr(w) for w in lane[:n]], fit_geom=geom,
                             test_wids=test10, test_geom=geom,
                             cert_run=run, cert_before=ncert, level=1))
json.dump(dict(jobs=jobs), open(sys.argv[3], 'w'), indent=1)
print(len(jobs), 'jobs', [j['name'] for j in jobs])
