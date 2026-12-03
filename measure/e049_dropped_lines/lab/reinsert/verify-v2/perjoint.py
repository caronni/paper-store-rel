"""Per-joint residual step (signed, px; pair = with the printer line within 2 cells) and joint-cell width,
median over all tiles of the given vmeas files.  usage: perjoint.py M.json ..."""
import json, sys
import numpy as np
R = [json.load(open(p)) for p in sys.argv[1:]]
labs = ['before'] + R[0]['imgs']
by = {}
for r in R:
    for t in r['per_tile']:
        for l in labs:
            m = t.get(l)
            if isinstance(m, dict) and m['cols']:
                for d in m['cols']['joint']:
                    by.setdefault((d['joint'], l), []).append(d)
ks = sorted({k for k, _ in by})
print('joint  ' + '  '.join(f'{l:>34s}' for l in labs))
for k in ks:
    row = f'j{k:<5d}'
    for l in labs:
        v = by.get((k, l), [])
        J = [d['J'] for d in v if d['J'] is not None]; Jp = [d['J'] for d in v if d['pair'] and d['J'] is not None]
        Wd = [d['width'] for d in v if d['width'] is not None]
        row += f'  n{len(J):3d} J {np.median(J) if J else np.nan:+5.2f} [{min(J) if J else np.nan:+5.2f},{max(J) if J else np.nan:+5.2f}] w {np.median(Wd) if Wd else np.nan:4.1f}'
    print(row)
