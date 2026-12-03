"""Tile lists and v2 output crops for the verifier.

usage: plan.py LINES_v2.json strip TV            -> tiles of one 64-cell strip (all tu + joint-centred)
       plan.py LINES_v2.json box TV0 TV1 TU0 TU1 -> tiles of a box of cells (64 steps)
prints:  TILES=<tv,tu;...>  CROP=<y0,x0,h,w> (output crop covering them for this LINES.json, margin)
"""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vv

L = json.loads(pathlib.Path(sys.argv[1]).read_text())
A = np.array(L['page_affine_cells_to_px'])
s = L.get('dpi', 2400) / 2400
NY, NX = L['field_cells_yx']
mode = sys.argv[2]
if mode == 'strip':
    tv = int(sys.argv[3])
    tiles = [(tv, tu) for tu in range(0, NX - 63, 64)]
    for j in L['joints']['lines']:
        u = (j['x_px'] - A[1, 0] * (tv + 32) - A[1, 2]) / A[1, 1]
        tu = int(np.clip(round(u) - 32, 0, NX - 64))
        tiles.append((tv, tu))
else:
    tv0, tv1, tu0, tu1 = (int(v) for v in sys.argv[3:7])
    tiles = [(tv, tu) for tv in range(tv0, tv1 - 63, 64) for tu in range(tu0, tu1 - 63, 64)]
tiles = sorted(set(tiles))
W = vv.Warp(sys.argv[1])
pts = []
for tv, tu in tiles:
    for v in (tv, tv + 64):
        for u in (tu, tu + 64):
            pts.append(A[:, :2] @ [v, u] + A[:, 2])
pts = np.array(pts)
yo, xo = W.forward(pts[:, 0], pts[:, 1])
mg = int(140 * s)
Ho, Wo = W.out_shape()
y0 = max(0, int(yo.min()) - mg); x0 = max(0, int(xo.min()) - mg)
y1 = min(Ho, int(yo.max()) + mg); x1 = min(Wo, int(xo.max()) + mg)
print('TILES=' + ';'.join(f'{a},{b}' for a, b in tiles))
print(f'CROP={y0},{x0},{y1 - y0},{x1 - x0}')
print(f'# {len(tiles)} tiles, crop {(y1 - y0) * (x1 - x0) * 3 / 1e6:.0f} MB', file=sys.stderr)
