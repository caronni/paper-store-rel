"""comb_fine.py SCAN.tiff PAGE_gt.npy -- the same check with blocks 4 cells wide and 160 long, one cell apart,
so a dropped dot line shows as an abrupt step. Run after reading comb_check's functions."""
import os, sys, runpy
import numpy as np
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    g = runpy.run_path(__file__.replace('comb_fine.py', 'comb_check.py'))
lock, view, rc, cc, y0, x0, py, px, rot, S = g['lock'], g['view'], g['rc'], g['cc'], g['y0'], g['x0'], g['py'], g['px'], g['rot_x'], g['S']
print(f"centre lock z {g['z0']:.1f}, orientation {g['name']}")
print(f'pitch x {px:.4f} y {py:.4f} px a cell')
for axis in ('x', 'y'):
    rows = []
    L = int(os.environ.get('COMB_LEN', '160')); K = int(os.environ.get('COMB_K', '1'))   # K blocks of L cells, stacked along the line
    for i in range(150):
        offs, zs = [], []
        for k in range(K):
            a0 = -(K * L) // 2 + k * L
            if axis == 'x':
                r, c, nr, nc = rc + 32 + a0, cc - 75 + i, L, 4
            else:
                r, c, nr, nc = rc - 75 + i, cc + 32 + a0, 4, L
            yp = y0 + (r - rc) * py + (c - cc) * px * rot; xp = x0 + (c - cc) * px - (r - rc) * py * rot
            y, x, z = lock(view, r, c, nr, nc, py, px, yp, xp, max(4, int(10 * S)))
            offs.append((x - xp) if axis == 'x' else (y - yp)); zs.append(z)
        rows.append(((c if axis == 'x' else r), float(np.median(offs)), float(np.median(zs))))
    s = np.array(rows); off = s[:, 1] - np.median(s[:, 1])
    # a step: the mean of the 3 blocks after minus the mean of the 3 before, 4 cells apart (the block is 4 cells wide)
    st = np.array([off[i + 4:i + 7].mean() - off[i - 3:i].mean() for i in range(3, len(off) - 7)])
    idx = [i + 3 for i in range(1, len(st) - 1) if abs(st[i]) > 2.0 * S and abs(st[i]) >= abs(st[i - 1]) and abs(st[i]) >= abs(st[i + 1])]
    cellsat = [int(s[i, 0]) for i in idx]
    slope = np.median(np.diff(off)[np.abs(np.diff(off)) < 1.0 * S])
    print(f'axis {axis}: steps of more than {2.0 * S:.1f} px at cells {cellsat}; sizes {[round(float(st[i - 3]), 1) for i in idx]} px; gaps {np.diff(cellsat).tolist()} cells; drift between steps {slope:+.3f} px a cell; median z {np.median(s[:,2]):.1f}')
    print(f'    offsets over {len(off)} cells: rms {off.std():.2f} px, peak to peak {off.max() - off.min():.2f} px')
