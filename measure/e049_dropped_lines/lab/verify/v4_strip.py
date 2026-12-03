"""Item 4, own code: the narrow-cell comb on the grid worker's own strips of p2
(page 1): x@600,256 (cell rows 600-727, cols 256-767) and y@500,300 (rows
500-1011, cols 300-427).  Only the START position comes from the grid worker's
p2 page affine; own strip affine from 32 x 32-cell block shifts.

Boundaries: long-edge averaged profiles (edges.py), two estimators (half-level
crossing; derivative centroid).  Per strip and plane: widths, narrow (< 0.8
cell) detections, their spacings, a DFT of the boundary residual, the step at
each narrow cell fitted free (J), the between-step cell size, and pixel-locking
tests of the boundary positions (Rayleigh R against modulus 2.5-6.5 px, so that
integer moduli 3, 5, 6 px can be compared with 4 px)."""
import json, sys, time
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import vlib, edges

FILE, PAGE = 2, 1
grid = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/grid/results.json'))
A_page = np.array(grid['pages'][f'p{FILE}']['page_affine'])
STRIPS = [('x', 600, 728, 256, 768), ('y', 500, 1012, 300, 428)]
MODS = np.round(np.arange(2.5, 6.5001, 0.0025), 4)


def strip_affine(m, G, A, v0, v1, u0, u1, bs=32, iters=3):
    # coarse lock on the strip centre 64 x 64 first (own code, +-48 px)
    vc, uc = (v0 + v1) // 2 - 32, (u0 + u1) // 2 - 32
    A, _, _ = vlib.tile_affine(m, G, A, vc, uc, iters=2)
    for _ in range(iters):
        cells, pix = [], []
        for bv in range(v0, v1, bs):
            for bu in range(u0, u1, bs):
                by, bx, bh, bw = vlib.box(A, bv, bv + bs, bu, bu + bs, 10)
                D = vlib.dens(vlib.crop(m, by, bx, bh, bw)).transpose(2, 0, 1)
                Tb = vlib.template(G, A, by, bx, bh, bw, bv, bv + bs, bu, bu + bs)
                s, _ = vlib.ncc_shift(D, Tb, 8)
                cc = np.array([bv + bs / 2, bu + bs / 2]); cells.append(cc); pix.append(A[:, :2] @ cc + A[:, 2] + s)
        A, r = vlib.lsq_affine(np.array(cells), np.array(pix))
    return A, float(np.sqrt((r ** 2).sum(1).mean()))


def _unused_comb_stats(cs, res_cells, pitch):
    wid = (1 + np.diff(res_cells)) * pitch                    # cell cs[i] (between boundaries i, i+1)
    cells = cs[:-1]
    narrow = cells[np.isfinite(wid) & (wid < 0.8 * pitch)]
    sp = np.diff(narrow)
    # DFT of the boundary residual (px), periods 6-60 cells
    y = res_cells * pitch; ok = np.isfinite(y)
    yy = np.where(ok, y - np.nanmean(y), 0)
    P = np.arange(6, 60, 0.01)
    pw = np.array([abs((yy * np.exp(-2j * np.pi * cs / p)).sum()) ** 2 for p in P])
    pw /= ok.sum() * np.nanvar(y)
    j = int(np.argmax(pw))
    fit = edges.step_fit(cs, y, list(narrow))
    fit_all = edges.step_fit(cs, y, list(narrow), exclude_own=False)
    other = np.isfinite(wid) & ~np.isin(cells, narrow)
    return dict(narrow=narrow.tolist(), spacings=sp.tolist(),
                share_23_24=float(np.isin(sp, (23, 24)).mean()) if len(sp) else None,
                mean_23_24=float(sp[np.isin(sp, (23, 24))].mean()) if np.isin(sp, (23, 24)).any() else None,
                narrow_width_px_median=float(np.median(wid[np.isin(cells, narrow)])) if len(narrow) else None,
                narrow_width_px=wid[np.isin(cells, narrow)].round(2).tolist(),
                other_width_px_median=float(np.median(wid[other])), other_width_px_mean=float(np.mean(wid[other])),
                dft_best_period_cells=float(P[j]), dft_power_best=float(pw[j]), dft_power_median=float(np.median(pw)),
                dft_power_at_half=float(np.interp(P[j] / 2, P, pw)) if P[j] / 2 >= 6 else None,
                step_free_excl_own=fit, step_free_all=fit_all,
                between_step_cell_px=pitch + fit['b'],
                sawtooth_p2p_px=float(np.nanpercentile(y - (fit['a'] + fit['b'] * cs), 95) - np.nanpercentile(y - (fit['a'] + fit['b'] * cs), 5)))


def centre_stats(cs, res_cells, pitch, narrow):
    """Column-centre residuals (px): DFT period, step J fitted free on the
    non-narrow columns, r_c = a + b c - J N(c), N(c) = narrow columns before c."""
    y = res_cells * pitch; ok = np.isfinite(y)
    yy = np.where(ok, y - np.nanmean(y), 0)
    P = np.arange(6, 60, 0.01)
    pw = np.array([abs((yy * np.exp(-2j * np.pi * cs / p)).sum()) ** 2 for p in P]); pw /= ok.sum() * np.nanvar(y)
    j = int(np.argmax(pw))
    N = np.array([sum(1 for q in narrow if q < c) for c in cs], float)
    use = ok & ~np.isin(cs, narrow)
    X = np.c_[np.ones(use.sum()), cs[use], -N[use]]
    k, *_ = np.linalg.lstsq(X, y[use], rcond=None)
    r = y[use] - X @ k; s2 = (r ** 2).sum() / max(use.sum() - 3, 1)
    se = np.sqrt(s2 * np.linalg.pinv(X.T @ X)[2, 2])
    lin = np.polyfit(cs[ok], y[ok], 1)
    detr = y - np.polyval(lin, cs)                           # sawtooth about the strip's own straight line
    # step at each narrow column: straight lines fitted to the centres between it and
    # its neighbouring narrow columns (excluding the narrow columns and their direct
    # neighbours), both evaluated at the narrow column; slopes give the between-step size
    steps, slopes = [], []
    nn = sorted(narrow)
    for i in range(1, len(nn) - 1):
        q = nn[i]
        L_ = (cs > nn[i - 1] + 1) & (cs < q - 1) & ok
        R_ = (cs > q + 1) & (cs < nn[i + 1] - 1) & ok
        if L_.sum() >= 6 and R_.sum() >= 6:
            fl, fr = np.polyfit(cs[L_], y[L_], 1), np.polyfit(cs[R_], y[R_], 1)
            steps.append(float(np.polyval(fl, q) - np.polyval(fr, q))); slopes += [fl[0], fr[0]]
    sp = np.diff(narrow)
    return dict(dft_best_period_cells=float(P[j]), dft_power_over_median=float(pw[j] / np.median(pw)),
                J_px=float(k[2]), J_se_px=float(se), between_step_cell_px_global_fit=float(pitch + k[1]),
                between_step_cell_px_segments=float(pitch + np.median(slopes)) if slopes else None, fit_rms_px=float(np.sqrt((r ** 2).mean())),
                step_each_px=np.round(steps, 2).tolist(), step_median_px=float(np.median(steps)) if steps else None,
                sawtooth_p2p_px_5_95=float(np.nanpercentile(detr, 95) - np.nanpercentile(detr, 5)),
                narrow=list(map(int, narrow)), spacings=sp.tolist(),
                share_23_24=float(np.isin(sp, (23, 24)).mean()) if len(sp) else None)


def main():
    t0 = time.time()
    m = vlib.scan(FILE); G = vlib.gt(PAGE)
    gstr = {s['key']: s for s in grid['pages'][f'p{FILE}']['strip_detail']}
    out = {'file': f'p{FILE}', 'page': PAGE, 'strips': {}}
    for ax, v0, v1, u0, u1 in STRIPS:
        A, rms = strip_affine(m, G, A_page, v0, v1, u0, u1)
        py, px, rot = vlib.pitch_rot(A)
        pitch = px if ax == 'x' else py
        y0, x0, h, w = vlib.box(A, v0, v1, u0, u1, 12)
        D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
        Tm = vlib.template(G, A, y0, x0, h, w, v0, v1, u0, u1)
        poff = [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0].tolist() for k in range(3)]
        del D, Tm
        key = f'{ax}@{v0},{u0}'
        o = {'affine': A, 'block_rms_px': rms, 'pitch_y': py, 'pitch_x': px, 'rot_mrad': rot, 'plane_offsets_px': poff,
             'grid_px_per_cell': gstr[key]['px_per_cell'], 'variants': {}}
        for blur in (0.0, 1.5):
            Rr, vv, uu = edges.rectified(m, A, poff, v0, v1, u0, u1, blur=blur)
            v = {}
            # 1. column (row) centres by covariance; narrow by the pooled footprint area
            cen, ar = [], []
            for k in range(3):
                cs, r, a = edges.column_centres(Rr[k], G[k], v0, v1, u0, u1, ax)
                cen.append(r); ar.append(a / np.nanmedian(a))
            cen, ar = np.array(cen), np.array(ar)
            area = np.nanmean(ar, 0)
            narrow = cs[area < 0.8]
            v['area_narrow_over_median'] = float(np.nanmedian(area[np.isin(cs, narrow)])) if len(narrow) else None
            v['area_other_over_median'] = float(np.nanmedian(area[~np.isin(cs, narrow)]))
            v['area_hist_0.4_1.2_by_0.05'] = np.histogram(area[np.isfinite(area)], np.arange(0.4, 1.2001, 0.05))[0].tolist()
            for k, pl in enumerate('CMY'):
                v[pl] = centre_stats(cs, cen[k], pitch, narrow)
                v[pl]['area_narrow_over_median'] = float(np.nanmedian(ar[k][np.isin(cs, narrow)])) if len(narrow) else None
            pooled = np.nanmean(cen - np.nanmedian(cen, 1, keepdims=True), 0)
            v['pooled'] = centre_stats(cs, pooled, pitch, narrow)
            v['grid_narrow_M'] = gstr[key]['planes']['M']['narrow_global']
            v['narrow_agree_with_grid_M'] = dict(own=len(narrow), grid=len(gstr[key]['planes']['M']['narrow_global']),
                                                 common=len(set(narrow.tolist()) & set(gstr[key]['planes']['M']['narrow_global'])))
            # 2. edge widths (long edges, global levels) at the area-detected narrow cells
            lv = []
            for k in range(3):
                g = G[k, v0:v1, u0:u1]
                cv = np.arange(v0, v1) + 0.5; cu = np.arange(u0, u1) + 0.5
                vi = ((cv - (v0 - 3)) * edges.S).astype(int); ui = ((cu - (u0 - 3)) * edges.S).astype(int)
                cvals = Rr[k][np.ix_(vi, ui)]
                lv.append((float(np.median(cvals[g == 0])), float(np.median(cvals[g == 1]))))
            per = []
            for k in range(3):
                csb, r, g_, nr, nf = edges.boundaries(Rr[k], G[k], v0, v1, u0, u1, ax, long=True, levels=lv[k])
                per.append(r)
            per = np.array(per)
            wid = (1 + np.diff(per, axis=1)) * pitch                 # cell csb[i] .. csb[i+1]: cells csb[:-1]
            cells = csb[:-1]
            isn = np.isin(cells, narrow)
            v['edge_width'] = {pl: dict(narrow_median_px=float(np.nanmedian(wid[k][isn])), other_median_px=float(np.nanmedian(wid[k][~isn])),
                                        narrow_n=int(np.isfinite(wid[k][isn]).sum()), boundary_resid_sd_px=float(np.nanstd(per[k]) * pitch))
                               for k, pl in enumerate('CMY')}
            gn = np.array(gstr[key]['planes']['M']['narrow_global'])
            isg = np.isin(cells, gn)
            v['edge_width_at_grid_M_narrow'] = {pl: dict(narrow_median_px=float(np.nanmedian(wid[k][isg])), n=int(np.isfinite(wid[k][isg]).sum()))
                                                for k, pl in enumerate('CMY')}
            v['area_at_grid_M_narrow'] = float(np.nanmedian(area[np.isin(cs, gn)]))
            pw_ = np.nanmean(wid, 0)
            v['edge_width']['pooled'] = dict(narrow_median_px=float(np.nanmedian(pw_[isn])), other_median_px=float(np.nanmedian(pw_[~isn])),
                                             neighbours_median_px=float(np.nanmedian(pw_[np.isin(cells, np.r_[narrow - 1, narrow + 1])])))
            # 3. pixel-locking test on own edge boundary positions (px from strip start), per plane own phase
            inner = (csb >= csb[0] + 24) & (csb <= csb[-1] - 24)
            lists = [(((csb - csb[0]) + per[k]) * pitch)[inner & np.isfinite(per[k])] for k in range(3)]
            R, N = vlib.rayleigh(lists, MODS)
            j4 = (MODS > 3.8) & (MODS < 4.2)
            v['rayleigh_edges'] = dict(N=N, R_at={f'{mm:.3f}': float(np.interp(mm, MODS, R)) for mm in (3.0, 3.5, 4.0, 4.5, 5.0, 6.0, pitch / 2)},
                                       best_near4=float(MODS[j4][np.argmax(R[j4])]), R_best_near4=float(R[j4].max()),
                                       R_null=float(1 / np.sqrt(N / 3)))
            # same on the centres (non-narrow), which are the boundaries' midpoints
            lists = [(((cs - cs[0]) + 0.5 + cen[k]) * pitch)[(cs >= cs[0] + 24) & (cs <= cs[-1] - 24) & np.isfinite(cen[k]) & ~np.isin(cs, narrow)]
                     for k in range(3)]
            R, N = vlib.rayleigh(lists, MODS)
            v['rayleigh_centres'] = dict(N=N, R_at={f'{mm:.3f}': float(np.interp(mm, MODS, R)) for mm in (3.0, 3.5, 4.0, 4.5, 5.0, 6.0, pitch / 2)},
                                         best_near4=float(MODS[j4][np.argmax(R[j4])]), R_best_near4=float(R[j4].max()), R_null=float(1 / np.sqrt(N / 3)))
            o['variants'][f'blur{blur}'] = v
            print(key, f'blur{blur}', 'pitch', round(pitch, 4), 'poff', np.round(poff, 2).tolist(), f'{time.time() - t0:.0f}s', flush=True)
            print('  narrow (area<0.8)', narrow.tolist(), 'agree', v['narrow_agree_with_grid_M'],
                  'area narrow/other', round(v['area_narrow_over_median'] or -1, 3), round(v['area_other_over_median'], 3))
            for pl in ('C', 'M', 'Y', 'pooled'):
                q = v[pl]
                print(f'  {pl}: P {q["dft_best_period_cells"]:.2f} ({q["dft_power_over_median"]:.0f}x) step med {q["step_median_px"]:.2f} (n {len(q["step_each_px"])}, iqr {np.percentile(q["step_each_px"],25):.2f}-{np.percentile(q["step_each_px"],75):.2f})'
                      f' between {q["between_step_cell_px_segments"]:.3f} p2p(5-95) {q["sawtooth_p2p_px_5_95"]:.2f}', flush=True)
            print('  area hist 0.40..1.20 by 0.05', v['area_hist_0.4_1.2_by_0.05'], 'area at grid narrow', round(v['area_at_grid_M_narrow'], 3))
            print('  edge width at grid narrow', v['edge_width_at_grid_M_narrow'])
            print('  edge widths', {k: {a: round(b, 2) for a, b in d.items()} for k, d in v['edge_width'].items()})
            print('  rayleigh edges', {a: round(b, 3) for a, b in v['rayleigh_edges']['R_at'].items()}, 'null', round(v['rayleigh_edges']['R_null'], 3),
                  'best4', v['rayleigh_edges']['best_near4'])
            print('  rayleigh centres', {a: round(b, 3) for a, b in v['rayleigh_centres']['R_at'].items()}, 'null', round(v['rayleigh_centres']['R_null'], 3),
                  'best4', v['rayleigh_centres']['best_near4'], flush=True)
        out['strips'][key] = o
    vlib.save('v4_strip_own.json', out)


if __name__ == '__main__':
    main()
