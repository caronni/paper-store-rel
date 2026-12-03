"""Cell-centre gaps (px) around a column index range, per tile, before / v1 / v2 (own lock, covariance
centres).  usage: vgap.py DPI PAGE TRUTH QLO QHI "tv,tu;..." label=PATH=LINES ...
Gap g[c] = centre(c+1) - centre(c); a full cell gives 2w (8.02 px at 2400 dpi)."""
import sys, json, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vv
from vv import vlib, edges, T
dpi, page, truth, qlo, qhi, tl = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
s = dpi / 2400
TR = json.loads(pathlib.Path(truth).read_text()); Ap = np.array(TR['page_affine_cells_to_px'])
G = vlib.gt(page - 1); scan = vlib.tifffile.memmap(str(vv.scan_path(dpi, page)), mode='r')
imgs = []
for spec in sys.argv[7:]:
    lab, path, lp = spec.split('=')[:3]
    W_ = vv.Warp(lp); m, oy, ox = vv.open_img(path)
    imgs.append((lab, vv.Shifted(m, oy, ox, *W_.out_shape()), W_))
def cen(m, A0, tv, tu):
    A, brms, pk = vlib.tile_affine(m, G, A0, tv, tu, coarse=max(12, int(48 * s)))
    py, px, _ = vlib.pitch_rot(A)
    y0, x0, h, w = vlib.box(A, tv, tv + T, tu, tu + T, 8)
    D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    Tm = vlib.template(G, A, y0, x0, h, w, tv, tv + T, tu, tu + T)
    po = [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0] for k in range(3)]
    R, _, _ = edges.rectified(m, A, po, tv, tv + T, tu, tu + T)
    res = np.nanmedian([edges.column_centres(R[k], G[k], tv, tv + T, tu, tu + T, 'x')[1] * px for k in range(3)], 0)
    return A, res, px, pk
for t in tl.split(';'):
    tv, tu = (int(v) for v in t.split(','))
    As, rb, pxb, pk = cen(scan, Ap, tv, tu)
    c = np.arange(tu, tu + T); sel = (c >= qlo) & (c < qhi)
    yj = As[0, :2] @ [tv + 32, tu + 32] + As[0, 2]
    jcell = [(j['k'], round(float((j['x_px'] - As[1, 0] * (tv + 32) - As[1, 2]) / As[1, 1]), 2)) for j in TR['joints']['lines']]
    jcell = [x for x in jcell if qlo - 3 <= x[1] <= qhi + 3]
    print(f'tile {tv},{tu} (scan y ~{yj:.0f}); joint cells (u at tile middle): {jcell}')
    print('  cell        ' + ' '.join(f'{v:6d}' for v in c[sel][:-1]))
    print('  before gap  ' + ' '.join(f'{v:6.2f}' for v in (np.diff(rb) + pxb)[sel[:-1]][:sel.sum() - 1]))
    p = As[:, :2] @ [tv + 32, tu + 32] + As[:, 2]
    for lab, img, W_ in imgs:
        y2, x2 = W_.forward(p[0], p[1])
        Lin = As[:, :2] * np.array([2 * W_.wy / np.hypot(*As[:, 0]), 2 * W_.wx / np.hypot(*As[:, 1])])[None, :]
        Ao = np.c_[Lin, np.array([float(y2), float(x2)]) - Lin @ [tv + 32, tu + 32]]
        A, r, px_, pk = cen(img, Ao, tv, tu)
        print(f'  {lab:6s} gap  ' + ' '.join(f'{v:6.2f}' for v in (np.diff(r) + px_)[sel[:-1]][:sel.sum() - 1]) + f'   (pitch {px_:.3f}, lock {pk:.2f})')
