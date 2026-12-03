"""Own before/after measurement of an output crop of reinsert_lines.py (no code from it).

usage: v_measure.py LINES.json OUT_CROP.tiff SHIFT_CELLS LABEL

Registration: vlib.tile_affine (own lock, +-48 px coarse, 4 x 4 block affine) on a UNIFORM lattice of
64 x 64-cell tiles, on the output crop and on the untouched scan over the same cells.  The scan's start
is the page affine of LINES.json (rms 9 px; the coarse search absorbs it).  The output's start: the
crop centre carried back to the scan by counting the lines before it, then the page affine's cell
there, with a pitch of 2 w.  Per plane: its own offset (single-plane NCC), then covariance column
and row centres (edges.column_centres, the independent verifier's method) as residuals from the tile's
uniform lattice, px.  The median over the three planes is the cell's centre residual.

Per tile and axis: rms of the residuals about a straight line; at each line of LINES.json (its index in
the tile's band): the step J fitted with a +-12-cell window (centre residual = a + b c - J [c > q], cell q
left out), the width of cell q = P(q+1) - P(q-1) - (local full pitch); a jump detector over all cells
(mean of 6 cells after minus 6 before, the cell itself left out), |jump| > 2 px flagged.  Raw cell
error: 3 x 3 px mean of channel k at plane k's cell centre, best single threshold per toner.
"""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import vlib, edges
import tifffile

lines_path, out_path, K, LABEL = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
L = json.loads(pathlib.Path(lines_path).read_text())
side = json.loads(pathlib.Path(out_path + '.json').read_text())
oy, ox = side['crop_origin_yx']
G = vlib.gt(6)
scan = vlib.scan(7)
out = tifffile.memmap(out_path, mode='r')
h, w = out.shape[:2]
Ap = np.array(L['page_affine_cells_to_px'])
wy, wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
T = 64


def rnd(v):
    return int(np.floor(v + 0.5))


def ev(p, u):
    p = np.array(p, float); p = p[np.argsort(p[:, 0])]; s = np.polyfit(p[:, 0], p[:, 1], 1)[0]
    v = np.interp(u, p[:, 0], p[:, 1])
    return p[0, 1] + s * (u - p[0, 0]) if u < p[0, 0] else (p[-1, 1] + s * (u - p[-1, 0]) if u > p[-1, 0] else v)


# crop centre back to the scan (approximate: count lines before it)
Yc, Xc = oy + h / 2, ox + w / 2
ys, xs = Yc, Xc
for _ in range(3):
    n = sum(ev(l['points'], xs) + 2 * K * wy <= ys for l in L['rows']['lines'])
    m = sum(ev(l['points'], ys) + 2 * K * wx <= xs for l in L['cols']['lines'])
    ys, xs = Yc - rnd(n * wy), Xc - rnd(m * wx)
cell = np.linalg.solve(Ap[:, :2], np.array([ys, xs]) - Ap[:, 2])
Lo = Ap[:, :2] * np.array([2 * wy / np.hypot(*Ap[:, 0]), 2 * wx / np.hypot(*Ap[:, 1])])[None, :]
Ao = np.c_[Lo, np.array([Yc - oy, Xc - ox]) - Lo @ cell]           # crop-local px
# tiles wholly inside the crop (3-cell margin)
Li = np.linalg.inv(Ao[:, :2])
cc = (np.array([[0, 0], [0, w], [h, 0], [h, w]], float) - Ao[:, 2]) @ Li.T
v0, v1 = int(np.ceil(cc[:, 0].max() if False else cc[:, 0].min())) + 4, int(np.floor(cc[:, 0].max())) - 4
u0, u1 = int(np.ceil(cc[:, 1].min())) + 4, int(np.floor(cc[:, 1].max())) - 4
v0, u0 = max(v0, 0), max(u0, 0); v1, u1 = min(v1, 3328), min(u1, 2304)
nv, nu = (v1 - v0) // T, (u1 - u0) // T
tiles = [(v0 + a * T + ((v1 - v0) - nv * T) // 2, u0 + b * T + ((u1 - u0) - nu * T) // 2) for a in range(nv) for b in range(nu)]


def line_index(axis, cell_across):
    out_ = []
    for l in L[axis]['lines']:
        q = l['index']
        for b, lo, hi, qb, found in l['index_by_band']:
            if lo <= cell_across < hi:
                q = qb; break
        out_.append((q + K, l['wandering']))
    return out_


def plane_offsets(m, A, tv, tu):
    y0, x0, hh, ww = vlib.box(A, tv, tv + T, tu, tu + T, 8)
    D = vlib.dens(vlib.crop(m, y0, x0, hh, ww)).transpose(2, 0, 1)
    Tm = vlib.template(G, A, y0, x0, hh, ww, tv, tv + T, tu, tu + T)
    return [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0] for k in range(3)]


def sample(m, A, poff, tv, tu):
    from scipy import ndimage
    vc, uc = np.meshgrid(np.arange(tv, tv + T) + 0.5, np.arange(tu, tu + T) + 0.5, indexing='ij')
    y0, x0, hh, ww = vlib.box(A, tv - 1, tv + T + 1, tu - 1, tu + T + 1, 12)
    D = vlib.dens(vlib.crop(m, y0, x0, hh, ww)).transpose(2, 0, 1)
    V = np.zeros((3, T, T))
    for k in range(3):
        py = A[0, 0] * vc + A[0, 1] * uc + A[0, 2] + poff[k][0] - y0
        px = A[1, 0] * vc + A[1, 1] * uc + A[1, 2] + poff[k][1] - x0
        V[k] = sum(ndimage.map_coordinates(D[k], [py + dy, px + dx], order=1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return V


def axis_measures(res, base, lines, pitch):
    """res: centre residual px per cell base..base+T-1."""
    c = np.arange(base, base + T); ok = np.isfinite(res)
    cf = np.polyfit(c[ok], res[ok], 1)
    rms = float(np.sqrt(((res[ok] - np.polyval(cf, c[ok])) ** 2).mean()))
    gaps = np.diff(res) + pitch                         # centre gaps px
    qs = [q for q, _ in lines]
    full = np.array([not any(q - 1 <= ci <= q + 1 for q in qs) for ci in c[:-1]]) & np.isfinite(gaps)
    fp = float(np.median(gaps[full])) if full.sum() > 5 else pitch
    per = []
    for q, wand in lines:
        if not (base + 2 <= q <= base + T - 3):
            continue
        s = ok & (np.abs(c - q) <= 12) & (c != q)
        others = [x for x, _ in lines if x != q and abs(x - q) <= 12]
        for x in others:
            s &= ~(((x < q) & (c <= x)) | ((x > q) & (c >= x)))
        if (s & (c < q)).sum() < 4 or (s & (c > q)).sum() < 4:
            continue
        X = np.c_[np.ones(s.sum()), c[s] - q, -(c[s] > q).astype(float)]
        k_ = np.linalg.lstsq(X, res[s], rcond=None)[0]
        i = q - base
        wid = res[i + 1] - res[i - 1] + 2 * pitch - fp if np.isfinite(res[i + 1]) and np.isfinite(res[i - 1]) else np.nan
        per.append(dict(q=int(q), wandering=bool(wand), J=float(k_[2]), width=float(wid)))
    # jump detector at every boundary c|c+1, cell c and c+1 left out of nothing: means of 6 cells either side
    det = res - np.polyval(cf, c)
    jumps = []
    for i in range(6, T - 6):
        a = det[i - 5:i + 1]; b = det[i + 1:i + 7]
        if np.isfinite(a).sum() >= 4 and np.isfinite(b).sum() >= 4:
            jumps.append((int(c[i]), float(np.nanmean(b) - np.nanmean(a))))
    return rms, per, jumps, fp


def measure(m, A0, label):
    rows_rms, cols_rms, per_r, per_c, pit = [], [], [], [], []
    V_all, G_all, TM_all, jumps_r, jumps_c = [], [], [], [], []
    for tv, tu in tiles:
        A, brms, pk = vlib.tile_affine(m, G, A0, tv, tu)
        if not np.isfinite(brms) or pk < 0.2:
            print(label, 'tile', tv, tu, 'no lock', brms, pk, flush=True); continue
        py, px, rot = vlib.pitch_rot(A); pit.append([py, px])
        poff = plane_offsets(m, A, tv, tu)
        rl = line_index('rows', tu + T // 2); cl = line_index('cols', tv + T // 2)
        resx, resy = [], []
        for k in range(3):
            R, _, _ = edges.rectified(m, A, poff, tv, tv + T, tu, tu + T)
            _, rx, _ = edges.column_centres(R[k], G[k], tv, tv + T, tu, tu + T, 'x')
            _, ry, _ = edges.column_centres(R[k], G[k], tv, tv + T, tu, tu + T, 'y')
            resx.append(rx * px); resy.append(ry * py)
        rx = np.nanmedian(np.array(resx), 0); ry = np.nanmedian(np.array(resy), 0)
        rr, pr, jr, _ = axis_measures(ry, tv, rl, py)
        rc, pc, jc, _ = axis_measures(rx, tu, cl, px)
        rows_rms.append(rr); cols_rms.append(rc)
        per_r += [dict(d, tile=[tv, tu]) for d in pr]; per_c += [dict(d, tile=[tv, tu]) for d in pc]
        qr = {q for q, _ in rl}; qc = {q for q, _ in cl}
        jumps_r += [(cc_, j, any(abs(cc_ + 0.5 - (q + 0.5)) <= 1 for q in qr), tv, tu) for cc_, j in jr]
        jumps_c += [(cc_, j, any(abs(cc_ - q) <= 1 for q in qc), tv, tu) for cc_, j in jc]
        V = sample(m, A, poff, tv, tu)
        V_all.append(V.reshape(3, -1)); G_all.append(G[:, tv:tv + T, tu:tu + T].reshape(3, -1))
        tm = np.isin(np.arange(tv, tv + T), list(qr))[:, None] | np.isin(np.arange(tu, tu + T), list(qc))[None, :]
        TM_all.append(tm.ravel())
    V = np.concatenate(V_all, 1); Gg = np.concatenate(G_all, 1); TM = np.concatenate(TM_all)
    err = {}
    for k, pl in enumerate('CMY'):
        thr, e = vlib.best_threshold(V[k], Gg[k])
        err[pl] = dict(all=e, former_thin=float(((V[k][TM] > thr) != Gg[k][TM]).mean()),
                       elsewhere=float(((V[k][~TM] > thr) != Gg[k][~TM]).mean()))
    def summ(per, wand=None):
        x = [d for d in per if wand is None or d['wandering'] == wand]
        if not x:
            return None
        J = np.abs([d['J'] for d in x]); W_ = np.array([d['width'] for d in x])
        return dict(n=len(x), J_med=float(np.median(J)), J_p90=float(np.percentile(J, 90)), J_max=float(J.max()),
                    J_signed_med=float(np.median([d['J'] for d in x])),
                    width_med=float(np.nanmedian(W_)), width_p10_p90=[float(np.nanpercentile(W_, 10)), float(np.nanpercentile(W_, 90))])
    def jsum(js):
        big = [(c, round(j, 2), near, t1, t2) for c, j, near, t1, t2 in js if abs(j) > 2.0]
        # count distinct boundaries (adjacent c of one event merged)
        ev_ = {}
        for c, j, near, t1, t2 in big:
            ev_.setdefault((t1, t2, c // 3), (c, j, near))
        return dict(boundaries_over_2px=len(big), events=len(ev_),
                    events_near_a_line=sum(1 for v in ev_.values() if v[2]),
                    events_elsewhere=sum(1 for v in ev_.values() if not v[2]),
                    examples_elsewhere=[[k[0], k[1], v[0], v[1]] for k, v in ev_.items() if not v[2]][:12])
    pit = np.array(pit)
    return dict(tiles=len(pit), pitch_y=float(pit[:, 0].mean()), pitch_x=float(pit[:, 1].mean()),
                row_rms=float(np.sqrt(np.mean(np.square(rows_rms)))), col_rms=float(np.sqrt(np.mean(np.square(cols_rms)))),
                row_lines=summ(per_r), col_lines_fixed=summ(per_c, False), col_lines_wandering=summ(per_c, True),
                row_jumps=jsum(jumps_r), col_jumps=jsum(jumps_c), raw_error=err,
                per_col_line=[(d['q'], d['wandering'], round(d['J'], 2), round(d['width'], 2), d['tile']) for d in per_c],
                per_row_line=[(d['q'], round(d['J'], 2), round(d['width'], 2), d['tile']) for d in per_r])


print(LABEL, 'cells', v0, v1, u0, u1, 'tiles', len(tiles), flush=True)
res = dict(label=LABEL, crop=[oy, ox, h, w], shift=K, tiles=tiles,
           after=measure(out, Ao, 'after'), before=measure(scan, Ap, 'before'))
pathlib.Path(f'scratch/typed-11-11/dots-2400/reinsert/verify/m-{LABEL}.json').write_text(json.dumps(res, indent=1))
for k in ('before', 'after'):
    r = res[k]
    print(LABEL, k, 'tiles', r['tiles'], 'pitch %.4f %.4f' % (r['pitch_y'], r['pitch_x']), 'rms row/col %.3f %.3f' % (r['row_rms'], r['col_rms']))
    for s in ('row_lines', 'col_lines_fixed', 'col_lines_wandering'):
        print('   ', s, r[s])
    print('    jumps rows', {a: b for a, b in r['row_jumps'].items()})
    print('    jumps cols', {a: b for a, b in r['col_jumps'].items()})
    print('    raw error', {p: {a: round(b, 4) for a, b in v.items()} for p, v in r['raw_error'].items()})
