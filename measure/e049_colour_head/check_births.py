"""Check the birth placements (births.pkl) against each run's
PoseCommitted events (the affine at commit), level 1."""
import sys, json, pickle
import numpy as np
R = 'scratch/e049-placement/'
RUNS = {'A': R + 'run-p7-unrepaired-2400-steps-1ad387ee.76787',
        'B': R + 'run-p7-unrepaired-2400-steps-3b62faf9.94812'}
births = pickle.load(open(sys.argv[1], 'rb'))
ev = {}
for k, run in RUNS.items():
    d = {}
    n = 0
    for line in open(run + '/events.jsonl'):
        if '"PoseCommitted"' not in line:
            continue
        e = json.loads(line); n += 1
        key = (e['capture'], e['level_index'], e['region_index'], tuple(e['extent_cells']))
        d.setdefault(key, []).append((n, e))
    ev[k] = d
bad = {'A': 0, 'B': 0}; multi = {'A': 0, 'B': 0}; late = {'A': 0, 'B': 0}
for w, rec in births.items():
    for k in 'AB':
        lst = ev[k].get(w)
        if not lst:
            bad[k] += 1; continue
        if len(lst) > 1:
            multi[k] += 1
        n, e = lst[0]
        if n > 453:
            late[k] += 1
        d = np.max(np.abs(np.asarray(e['native_affine']) - np.asarray(rec[k].native_affine)))
        if k == "A" and d > 1e-9: print(w[3], "max|d affine|", d)
        if d > 1e-6 or tuple(e['page_origin_yx']) != tuple(rec[k].page_origin_yx):
            bad[k] += 1
print('mismatch vs first commit', bad, 'multiple commits', multi, 'committed after #453', late)
