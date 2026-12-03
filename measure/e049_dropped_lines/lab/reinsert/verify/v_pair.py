"""Column-centre residuals (px, median of planes) around a close pair of column lines, before (scan) and
after (output crop), per 64-row tile: own lock (vlib.tile_affine) on a uniform lattice, covariance
centres (edges.column_centres).  usage: v_pair.py LINES.json CROP.tiff U0 CELL_LO CELL_HI TV0,TV1,...
"""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/reinsert/verify')
import vlib, edges
import tifffile

L = json.loads(pathlib.Path(sys.argv[1]).read_text()); crop = sys.argv[2]
u0, lo, hi = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); tvs = [int(v) for v in sys.argv[6].split(',')]
side = json.loads(pathlib.Path(crop + '.json').read_text()); oy, ox = side['crop_origin_yx']
G = vlib.gt(6); scan = vlib.scan(7); out = tifffile.memmap(crop, mode='r')
Ap = np.array(L['page_affine_cells_to_px']); wy, wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
T = 64


def centres(m, A0, tv):
    A, brms, pk = vlib.tile_affine(m, G, A0, tv, u0)
    py, px, _ = vlib.pitch_rot(A)
    y0, x0, h, w = vlib.box(A, tv, tv + T, u0, u0 + T, 8)
    D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    Tm = vlib.template(G, A, y0, x0, h, w, tv, tv + T, u0, u0 + T)
    poff = [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0] for k in range(3)]
    R, _, _ = edges.rectified(m, A, poff, tv, tv + T, u0, u0 + T)
    res = np.nanmedian([edges.column_centres(R[k], G[k], tv, tv + T, u0, u0 + T, 'x')[1] * px for k in range(3)], 0)
    c = np.arange(u0, u0 + T)
    far = (c < lo - 4) | (c > hi + 4)
    cf = np.polyfit(c[far & np.isfinite(res)][-12:] if False else c[far & np.isfinite(res)], res[far & np.isfinite(res)], 1)
    return A, res, px


for tv in tvs:
    # start affines: scan = page affine; output = from the scan tile's lock, shifted by the lines before it
    As, rs, pxs = centres(scan, Ap, tv)
    cy, cx = As[:, :2] @ np.array([tv + 32, u0 + 32]) + As[:, 2]
    n = sum(1 for l in L['rows']['lines'] if np.interp(cx, *np.array(l['points']).T) <= cy)
    mm = sum(1 for l in L['cols']['lines'] if np.interp(cy, *np.array(l['points']).T) <= cx)
    Lo = As[:, :2] * np.array([2 * wy / np.hypot(*As[:, 0]), 2 * wx / np.hypot(*As[:, 1])])[None, :]
    Ao = np.c_[Lo, np.array([cy + round(n * wy) - oy, cx + round(mm * wx) - ox]) - Lo @ np.array([tv + 32, u0 + 32])]
    Ao_, ra, pxa = centres(out, Ao, tv)
    c = np.arange(u0, u0 + T)
    sel = (c >= lo) & (c <= hi)
    def detr(res, px):
        ok = np.isfinite(res) & ((c < lo - 2) | (c > hi + 2))
        # one straight line through the cells left of the pair, shifted for the right (step free)
        X = np.c_[np.ones(ok.sum()), c[ok], (c[ok] > hi).astype(float)]
        k = np.linalg.lstsq(X, res[ok], rcond=None)[0]
        return res - (k[0] + k[1] * c), k[2]
    db, Jb = detr(rs, pxs); da, Ja = detr(ra, pxa)
    gb = np.diff(rs) + pxs; ga = np.diff(ra) + pxa
    print(f'tile rows {tv}-{tv + T}: total step over the pair before {Jb:.2f} px, after {Ja:.2f} px')
    print('  cell      ' + ' '.join(f'{v:6d}' for v in c[sel]))
    print('  before res' + ' '.join(f'{v:6.2f}' for v in db[sel]))
    print('  after  res' + ' '.join(f'{v:6.2f}' for v in da[sel]))
    print('  before gap' + ' '.join(f'{v:6.2f}' for v in gb[sel[:-1]]))
    print('  after  gap' + ' '.join(f'{v:6.2f}' for v in ga[sel[:-1]]))
