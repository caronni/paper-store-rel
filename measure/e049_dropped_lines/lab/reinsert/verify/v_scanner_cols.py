"""Are the 11 'wandering' column lines fixed in SCAN x (a scanner artefact) rather than in the
print's cell lattice?  Own measurement on the untouched scan: tiles of 64 x 64 cells along the
height of the page, straddling a wandering line and its neighbouring fixed line; per tile, the
covariance column centres (edges.column_centres, median of the planes) as residuals from the
tile's own uniform lattice (vlib.tile_affine); the step positions found as the boundaries where
the residual drops by > 2 px (mean of 4 cells after minus 4 before), with the size of the drop and
the scan x of that boundary.  Start affine only: LINES.json's page affine.
"""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import vlib, edges

L = json.loads(pathlib.Path(sys.argv[1]).read_text())
Ap = np.array(L['page_affine_cells_to_px'])
G = vlib.gt(6); m = vlib.scan(7)
T = 64
out = {}
for u0, label in ((52, '80/87'), (712, '743/744'), (1384, '1405/1402'), (2240, '2288/2294')):
    rows = []
    for v0 in range(32, 3328 - T, 192):
        A, brms, pk = vlib.tile_affine(m, G, Ap, v0, u0)
        if pk < 0.2:
            continue
        py, px, _ = vlib.pitch_rot(A)
        y0, x0, h, w = vlib.box(A, v0, v0 + T, u0, u0 + T, 8)
        D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
        Tm = vlib.template(G, A, y0, x0, h, w, v0, v0 + T, u0, u0 + T)
        poff = [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0] for k in range(3)]
        R, _, _ = edges.rectified(m, A, poff, v0, v0 + T, u0, u0 + T)
        res = np.nanmedian([edges.column_centres(R[k], G[k], v0, v0 + T, u0, u0 + T, 'x')[1] * px for k in range(3)], 0)
        c = np.arange(u0, u0 + T)
        steps = []
        for i in range(4, T - 4):
            d = np.nanmean(res[i + 1:i + 5]) - np.nanmean(res[i - 3:i + 1])
            steps.append(d)
        steps = np.array(steps)
        found = []
        i = 0
        while i < len(steps):
            if steps[i] < -2:
                j = i
                while j + 1 < len(steps) and steps[j + 1] < -2:
                    j += 1
                k = i + int(np.argmin(steps[i:j + 1]))
                cb = c[k + 4] + 1                               # boundary between cell c[k+4] and the next
                vy = v0 + T / 2
                xb = float(A[1, 0] * vy + A[1, 1] * cb + A[1, 2] + res[k + 4])  # scan x of that boundary
                found.append([int(cb), round(float(steps[k]), 2), round(xb, 1)])
                i = j + 1
            else:
                i += 1
        rows.append([v0, round(float(A[0, 0] * (v0 + 32) + A[0, 2]), 0), found])
        print(label, v0, found, flush=True)
    out[label] = rows
pathlib.Path('scratch/typed-11-11/dots-2400/reinsert/verify/scanner_cols.json').write_text(json.dumps(out, indent=1))
