"""Cell displacement near a printer line + joint pair, down the page (from vmeas 'det' arrays).
usage: near.py M.json Q   -> per tile: joint cells, det (px, detrended centre residual) of cells Q-2..Q+3
for every image, and a summary: per image the share of tiles with a cell displaced > 1 / > 2 px."""
import json, sys
import numpy as np
R = json.load(open(sys.argv[1])); Q = int(sys.argv[2])
labs = ['before'] + R['imgs']
cnt = {l: [0, 0, 0, []] for l in labs}
print('tile   jcells   ' + '   '.join(f'{l:>34s}' for l in labs))
for t in R['per_tile']:
    if 'before' not in t:
        continue
    tv, tu = t['tile']
    row = f'{tv:5d} {str(t["joint_cells"] and [c for c in t["joint_cells"] if c and abs(c[0] - Q) < 6]):10s}'
    for l in labs:
        m = t.get(l)
        if not isinstance(m, dict) or not m['cols']:
            row += ' ' * 37; continue
        d = m['cols']['det']; i0 = Q - 2 - tu
        v = [d[i] if 0 <= i < len(d) else None for i in range(i0, i0 + 6)]
        row += '  ' + ' '.join('  -  ' if x is None else f'{x:+5.1f}' for x in v)
        a = np.array([abs(x) for x in v if x is not None])
        if len(a):
            cnt[l][0] += 1; cnt[l][1] += a.max() > 1; cnt[l][2] += a.max() > 2; cnt[l][3].append(a.max())
    print(row)
print(f'cells {Q - 2}..{Q + 3}: tiles, tiles with a cell displaced > 1 px, > 2 px, median / max of the largest |det|')
for l in labs:
    n, a, b, mx = cnt[l]
    if n:
        print(f'  {l:8s} {n:3d} {a:3d} {b:3d}  {np.median(mx):.2f} / {max(mx):.2f}')
