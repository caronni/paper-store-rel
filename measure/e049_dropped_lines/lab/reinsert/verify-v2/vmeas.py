"""Own before/after measurement of v2 (and v1) outputs on chosen 64 x 64-cell tiles.

usage: vmeas.py OUT.json --dpi D --page N --truth LINES_v2.json --tiles "tv,tu;tv,tu;..."
                [--img label=PATH=LINES.json[=nojoints] ...]
The untouched scan is always measured ('before').  Each --img is an output (a v2 crop with
its sidecar, or a whole v1 file) with the LINES.json it was made from (its own warp gives the
start affine; vlib.tile_affine locks it).  Indices of printer lines and joint x are taken from
--truth (v2's), and checked by a jump detector over every cell boundary.

Per tile and axis: covariance cell centres (edges.column_centres, median of the 3 planes) as
residuals from the tile's own uniform lattice, px.  Per printer line in the tile: step J (fit
a + b c - J[c > q], +-12 cells, cell q out, other lines bound the window; a second line within
2 cells: the step over the pair, cells between out), width of cell q (gap q-1 -> q+1 minus the
median full gap), centre deviation.  Per joint: its cells from the scan tile's affine at the
tile's top and bottom; the same fits.  Jumps: mean of 6 detrended residuals after minus 6
before at every boundary; |jump| > 2 px x s flagged with what is near.  Raw cell error per
toner (best single threshold; 3 x 3 bilinear samples at +-s px about the plane's cell centre),
on all cells, former printer-thinned cells, joint cells.
"""
import argparse, json, pathlib, sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vv
from vv import vlib, edges, T

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--dpi', type=int, required=True); ap.add_argument('--page', type=int, required=True)
ap.add_argument('--truth', required=True); ap.add_argument('--tiles', required=True)
ap.add_argument('--img', action='append', default=[])
a = ap.parse_args()
s = a.dpi / 2400.0
TR = json.loads(pathlib.Path(a.truth).read_text())
Ap = np.array(TR['page_affine_cells_to_px'])
G = vlib.gt(a.page - 1)
scan = vlib.tifffile.memmap(str(vv.scan_path(a.dpi, a.page)), mode='r')
PR = sorted(l['index'] for l in TR['rows']['lines'])
PC = sorted(l['index'] for l in TR['cols']['lines'])
JX = [j['x_px'] for j in TR.get('joints', {}).get('lines', [])]
tiles = [tuple(int(v) for v in t.split(',')) for t in a.tiles.split(';') if t]
imgs = []
for spec in a.img:
    parts = spec.split('=')
    lab, path, lp = parts[:3]
    nj = len(parts) > 3 and parts[3] == 'nojoints'
    W_ = vv.Warp(lp, no_joints=nj)
    m, oy, ox = vv.open_img(path)
    Ho, Wo = W_.out_shape()
    imgs.append((lab, vv.Shifted(m, oy, ox, Ho, Wo), W_, m, oy, ox))


def lock(m, A0, tv, tu):
    A, brms, pk = vlib.tile_affine(m, G, A0, tv, tu, coarse=max(12, int(round(48 * s))))
    return A, brms, pk


def poffs(m, A, tv, tu):
    y0, x0, hh, ww = vlib.box(A, tv, tv + T, tu, tu + T, 8)
    D = vlib.dens(vlib.crop(m, y0, x0, hh, ww)).transpose(2, 0, 1)
    Tm = vlib.template(G, A, y0, x0, hh, ww, tv, tv + T, tu, tu + T)
    return [vlib.ncc_shift(D, Tm, max(2, int(round(4 * s))), planes=(k,))[0] for k in range(3)]


def sample(m, A, poff, tv, tu):
    vc, uc = np.meshgrid(np.arange(tv, tv + T) + 0.5, np.arange(tu, tu + T) + 0.5, indexing='ij')
    y0, x0, hh, ww = vlib.box(A, tv - 1, tv + T + 1, tu - 1, tu + T + 1, 12)
    D = vlib.dens(vlib.crop(m, y0, x0, hh, ww)).transpose(2, 0, 1)
    V = np.zeros((3, T, T))
    for k in range(3):
        py = A[0, 0] * vc + A[0, 1] * uc + A[0, 2] + poff[k][0] - y0
        px = A[1, 0] * vc + A[1, 1] * uc + A[1, 2] + poff[k][1] - x0
        V[k] = sum(ndimage.map_coordinates(D[k], [py + dy * s, px + dx * s], order=1)
                   for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return V


def step_fit(c, res, lo, hi, others):
    """Step over cells lo..hi (left out), others: line cells bounding the window."""
    q = lo
    sel = np.isfinite(res) & (np.abs(c - q) <= 12 + (hi - lo)) & ((c < lo) | (c > hi))
    for x in others:
        if x < lo:
            sel &= c > x
        elif x > hi:
            sel &= c < x
    b_, a_ = sel & (c < lo), sel & (c > hi)
    if b_.sum() < 4 or a_.sum() < 4:
        return None
    X = np.c_[np.ones(sel.sum()), c[sel] - q, -(c[sel] > hi).astype(float)]
    k = np.linalg.lstsq(X, res[sel], rcond=None)[0]
    return float(k[2])


def axis(res, base, plines, jcells, pitch):
    c = np.arange(base, base + T); ok = np.isfinite(res)
    if ok.sum() < 20:
        return None
    cf = np.polyfit(c[ok], res[ok], 1)
    det = res - np.polyval(cf, c)
    rms = float(np.sqrt(np.nanmean(det[ok] ** 2)))
    gaps = np.diff(res) + pitch
    special = set()
    for q in plines:
        special |= {q - 1, q, q + 1}
    for js in jcells:
        for q in js:
            special |= {q - 1, q, q + 1}
    full = np.array([ci not in special and ci + 1 not in special for ci in c[:-1]]) & np.isfinite(gaps)
    fp = float(np.median(gaps[full])) if full.sum() > 5 else pitch
    allc = sorted(set(plines) | {q for js in jcells for q in js})
    out = dict(rms=rms, fp=fp, printer=[], joint=[])
    def one(lo, hi, kind, q0):
        near = [x for x in allc if (x < lo - 2 or x > hi + 2)]
        adj = [x for x in allc if lo - 2 <= x <= hi + 2 and not (lo <= x <= hi)]
        lo2, hi2 = min([lo] + adj), max([hi] + adj)
        if lo2 - base < 2 or base + T - 1 - hi2 < 2:
            return None
        J = step_fit(c, res, lo2, hi2, near)
        i = lo - base
        wid = cen = None
        if lo == hi and 1 <= i < T - 1 and np.isfinite(res[i - 1:i + 2]).all() and not adj:
            wid = float(res[i + 1] - res[i - 1] + 2 * pitch - fp)
            cen = float(res[i] - 0.5 * (res[i - 1] + res[i + 1]))
        return dict(q=int(q0), J=J, pair=bool(adj), width=wid, centre=cen)
    for q in plines:
        if base <= q < base + T:
            r = one(q, q, 'p', q)
            if r: out['printer'].append(r)
    for k, js in enumerate(jcells):
        if js and base <= min(js) and max(js) < base + T:
            r = one(min(js), max(js), 'j', min(js))
            if r:
                r['joint'] = k; out['joint'].append(r)
    jumps = []
    for i in range(6, T - 6):
        aa = det[i - 5:i + 1]; bb = det[i + 1:i + 7]
        if np.isfinite(aa).sum() >= 4 and np.isfinite(bb).sum() >= 4:
            j = float(np.nanmean(bb) - np.nanmean(aa))
            if abs(j) > 2 * s:
                cb = int(c[i])                           # boundary between c and c+1
                what = [f'p{q}' for q in plines if abs(q - cb) <= 1 or abs(q - (cb + 1)) <= 1] + \
                       [f'j{k}' for k, js in enumerate(jcells) if js and any(abs(q - cb) <= 1 or abs(q - cb - 1) <= 1 for q in js)]
                jumps.append([cb, round(j, 2), what])
    out['jumps'] = jumps
    out['det'] = [None if not np.isfinite(v) else round(float(v), 2) for v in det]
    return out


def measure_tile(m, A0, tv, tu, jcells_x):
    A, brms, pk = lock(m, A0, tv, tu)
    if not np.isfinite(brms) or pk < 0.2:
        return None, None
    py, px, rot = vlib.pitch_rot(A)
    poff = poffs(m, A, tv, tu)
    resx, resy = [], []
    for k in range(3):
        R, _, _ = edges.rectified(m, A, poff, tv, tv + T, tu, tu + T)
        _, rx, _ = edges.column_centres(R[k], G[k], tv, tv + T, tu, tu + T, 'x')
        _, ry, _ = edges.column_centres(R[k], G[k], tv, tv + T, tu, tu + T, 'y')
        resx.append(rx * px); resy.append(ry * py)
    rx = np.nanmedian(np.array(resx), 0); ry = np.nanmedian(np.array(resy), 0)
    rr = axis(ry, tv, PR, [], py)
    rc = axis(rx, tu, PC, jcells_x, px)
    V = sample(m, A, poff, tv, tu)
    return dict(A=A.tolist(), pitch=[py, px], rot=rot, pk=pk, rows=rr, cols=rc), V


def joint_cells(As, tv, tu):
    out = []
    for jx in JX:
        us = []
        for vy in (tv, tv + T):
            # the scan y on the joint at this cell row: solve the affine for (v = vy, x = jx)
            # x = A10 v + A11 u + A12  ->  u
            u = (jx - As[1, 0] * vy - As[1, 2]) / As[1, 1]
            us.append(u)
        q0, q1 = int(np.floor(min(us))), int(np.floor(max(us)))
        out.append(list(range(q0, q1 + 1)))
    return out


groups = []
for i in imgs:
    g = i[0].split('.')[0]
    if g not in groups:
        groups.append(g)
res = dict(dpi=a.dpi, page=a.page, truth=a.truth, tiles=tiles, imgs=groups, per_tile=[])
V_acc = {lab: [] for lab in ['before'] + groups}
G_acc, M_acc = [], []
t0 = time.time()
for tv, tu in tiles:
    rec = dict(tile=[tv, tu])
    As, brms, pk = lock(scan, Ap, tv, tu)
    if not np.isfinite(brms) or pk < 0.2:
        rec['skip'] = 'no lock on scan'; res['per_tile'].append(rec); continue
    jc = joint_cells(As, tv, tu)
    rec['joint_cells'] = jc
    mb, Vb = measure_tile(scan, As, tv, tu, jc)
    if mb is None:
        rec['skip'] = 'no lock on scan (2)'; res['per_tile'].append(rec); continue
    rec['before'] = mb
    cur = {'before': Vb}
    okall = True
    c = np.array([tv + 32, tu + 32], float)
    p = As[:, :2] @ c + As[:, 2]
    for lab in groups:
        sel = None
        for lab_, img, W_, m, oy, ox in imgs:
            if lab_.split('.')[0] != lab:
                continue
            y2, x2 = W_.forward(p[0], p[1])
            Lin = As[:, :2] * np.array([2 * W_.wy / np.hypot(*As[:, 0]), 2 * W_.wx / np.hypot(*As[:, 1])])[None, :]
            Ao = np.c_[Lin, np.array([float(y2), float(x2)]) - Lin @ c]
            if vv.crop_inside(m, oy, ox, Ao, tv, tu, int(60 * s) + 8):
                sel = (img, Ao); break
        if sel is None:
            okall = False; rec[lab] = 'tile not wholly inside the crop'; continue
        img, Ao = sel
        mo, Vo = measure_tile(img, Ao, tv, tu, jc)
        if mo is None:
            okall = False; rec[lab] = 'no lock'; continue
        rec[lab] = mo; cur[lab] = Vo
    if okall:
        for k, v in cur.items():
            V_acc[k].append(v.reshape(3, -1))
        G_acc.append(G[:, tv:tv + T, tu:tu + T].reshape(3, -1))
        pm = np.isin(np.arange(tv, tv + T), PR)[:, None] | np.isin(np.arange(tu, tu + T), PC)[None, :]
        jm = np.zeros((T, T), bool)
        for js in jc:
            for q in js:
                if tu <= q < tu + T:
                    jm[:, q - tu] = True
        M_acc.append(np.stack([pm.ravel(), jm.ravel()]))
    res['per_tile'].append(rec)
    print(f'tile {tv},{tu} done {time.time() - t0:.0f} s', flush=True)

if G_acc:
    Gg = np.concatenate(G_acc, 1); M = np.concatenate(M_acc, 1)
    err = {}
    for lab, vs in V_acc.items():
        if len(vs) != len(G_acc):
            continue
        V = np.concatenate(vs, 1); e = {}
        for k, pl in enumerate('CMY'):
            thr, ea = vlib.best_threshold(V[k], Gg[k])
            wrong = (V[k] > thr) != Gg[k]
            e[pl] = dict(all=round(ea, 4), printer_thin=round(float(wrong[M[0]].mean()), 4),
                         joint=round(float(wrong[M[1]].mean()), 4) if M[1].any() else None,
                         elsewhere=round(float(wrong[~M[0] & ~M[1]].mean()), 4))
        err[lab] = e
    res['raw_error'] = err
    res['error_tiles'] = len(G_acc)
res['runtime_s'] = time.time() - t0
vlib.OUT = pathlib.Path(a.out).parent
vlib.save(pathlib.Path(a.out).name, res)
print('wrote', a.out, flush=True)
