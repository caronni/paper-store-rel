"""Item 2: independent recomputation on two tiles of p7 (= page 6) with own code:
cell pitch, raw d' and bit error per toner channel, isolated-dot peak / solid.

Run: PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/verify/v2_tiles.py
Prior: only the START position comes from the channels worker's p7 page affine; the
lock (+-48 px coarse search, 4 x 4 block affine) and everything after is own code."""
import json, sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import vlib, edges

FILE, PAGE = 7, 6
TILES = [(42, 24), (24, 9)]
T = 64
LONG = '--long' in sys.argv          # default: all edges (4x the lines of long edges in a 64-row tile)
ch = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/channels/results.json'))
A_page = np.array(ch['pages'][f'p{FILE}']['page_affine_cells_to_px'])


def classes(Gk):
    g = Gk.astype(np.int16); gp = np.pad(g, 1, constant_values=-99)
    n4 = gp[:-2, 1:-1] + gp[2:, 1:-1] + gp[1:-1, :-2] + gp[1:-1, 2:]
    n8 = n4 + gp[:-2, :-2] + gp[:-2, 2:] + gp[2:, :-2] + gp[2:, 2:]
    return {'iso8': (g == 1) & (n8 == 0), 'iso4': (g == 1) & (n4 == 0), 'solid': (g == 1) & (n8 == 8),
            'empty': (g == 0) & (n8 == 0)}


def sample(m, A, poff, vc, uc):
    """3 x 3 px mean (bilinear at 1 px steps) of channel k at plane k's cell centres."""
    y0, x0, h, w = vlib.box(A, vc.min() - 1, vc.max() + 1, uc.min() - 1, uc.max() + 1, 12)
    D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    out = np.zeros((3,) + vc.shape)
    for k in range(3):
        py = A[0, 0] * vc + A[0, 1] * uc + A[0, 2] + poff[k][0] - y0
        px = A[1, 0] * vc + A[1, 1] * uc + A[1, 2] + poff[k][1] - x0
        acc = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                acc = acc + ndimage.map_coordinates(D[k], [py + dy, px + dx], order=1)
        out[k] = acc / 9
    return out


def measures(V, G, cls, sel=None):
    out = {}
    for k, pl in enumerate('CMY'):
        v = V[k].ravel(); b = G[k].ravel()
        s = np.ones_like(b, bool) if sel is None else sel.ravel()
        thr, e = vlib.best_threshold(v[s], b[s])
        r = {'dprime': vlib.dprime(v[s], b[s]), 'ber': e, 'thr': thr, 'n': int(s.sum())}
        E = v[cls[k]['empty'].ravel() & s].mean(); F = v[cls[k]['solid'].ravel() & s].mean()
        r['empty'], r['solid'] = float(E), float(F)
        for cn in ('iso8', 'iso4'):
            x = v[cls[k][cn].ravel() & s]
            r[cn] = {'n': int(len(x)), 'peak_frac': float((x.mean() - E) / (F - E)) if len(x) else None,
                     'peak_frac_se': float(x.std() / np.sqrt(max(len(x), 1)) / (F - E)) if len(x) > 1 else None,
                     'missing': float((x < 0.5 * (E + F)).mean()) if len(x) else None}
        out[pl] = r
    return out


def main():
    t0 = time.time()
    m = vlib.scan(FILE)
    global POOL
    POOL = {}
    pooled_V = {}
    Gs = {p: vlib.gt(p) for p in range(7)}
    G = Gs[PAGE]
    res = {'file': f'p{FILE}', 'page': PAGE, 'tiles': {}}
    for tr, tc in TILES:
        v0, u0 = tr * T, tc * T
        A, rms, pk = vlib.tile_affine(m, G, A_page, v0, u0)
        py, px, rot = vlib.pitch_rot(A)
        # wrong-page control with the same code: other pages' GT, own lock from the same prior
        wrong = {}
        for p in (0, 3, 5):
            Aw, rw, pw = vlib.tile_affine(m, Gs[p], A_page, v0, u0)
            wrong[p] = {'ncc': pw, 'block_rms_px': rw}
        # plane offsets (px), each plane against its own channel
        y0, x0, h, w = vlib.box(A, v0, v0 + T, u0, u0 + T, 12)
        D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
        Tm = vlib.template(G, A, y0, x0, h, w, v0, v0 + T, u0, u0 + T)
        poff = [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0].tolist() for k in range(3)]
        # boundaries per plane, pooled over planes (each plane relative to its own offset)
        Rr, vv, uu = edges.rectified(m, A, poff, v0, v0 + T, u0, u0 + T)
        geo = {}
        for ax, pitch, n0 in (('x', px, u0), ('y', py, v0)):
            cen, ar = [], []
            for k in range(3):
                cs, r, a = edges.column_centres(Rr[k], G[k], v0, v0 + T, u0, u0 + T, ax)
                cen.append(r - np.nanmedian(r)); ar.append(a / np.nanmedian(a))
            cen = np.nanmean(np.array(cen), 0); area = np.nanmean(np.array(ar), 0)
            narrow = [int(q) for q in cs[area < 0.8]]
            N = np.array([sum(1 for q in narrow if q < c) for c in cs], float)
            use = np.isfinite(cen) & ~np.isin(cs, narrow)
            X = np.c_[np.ones(use.sum()), cs[use], -N[use]]
            kk, *_ = np.linalg.lstsq(X, cen[use] * pitch, rcond=None)
            rr = cen[use] * pitch - X @ kk
            se = float(np.sqrt((rr ** 2).sum() / max(use.sum() - 3, 1) * np.linalg.pinv(X.T @ X)[2, 2]))
            # stepped lattice centres (cells): model boundaries, narrow cells J px narrower
            cb = np.arange(n0, n0 + T + 1)
            Nb = np.array([sum(1 for q in narrow if q + 1 <= c) for c in cb], float)
            B = cb + (kk[0] + kk[1] * (cb - 0.5) - kk[2] * Nb) / pitch     # centre model a + b c refers to c + 0.5
            geo[ax] = {'narrow_cells': narrow, 'area_narrow_over_median': [round(float(x), 3) for x in area[np.isin(cs, narrow)]],
                       'J_px': float(kk[2]), 'J_se_px': se, 'between_step_cell_px': float(pitch + kk[1]),
                       'centre_fit_rms_px': float(np.sqrt((rr ** 2).mean())), 'centres_cells': 0.5 * (B[:-1] + B[1:])}
        lat = {'uniform': (np.arange(v0, v0 + T) + 0.5, np.arange(u0, u0 + T) + 0.5),
               'stepped': (geo['y']['centres_cells'], geo['x']['centres_cells'])}
        Gt = G[:, v0:v0 + T, u0:u0 + T]
        cls = []
        for k in range(3):
            c = classes(G[k]); cls.append({n: a[v0:v0 + T, u0:u0 + T] for n, a in c.items()})
        nar_r = np.isin(np.arange(v0, v0 + T), geo['y']['narrow_cells'])
        nar_c = np.isin(np.arange(u0, u0 + T), geo['x']['narrow_cells'])
        full22 = ~nar_r[:, None] & ~nar_c[None, :]
        mm = {}
        for nm, (vc1, uc1) in lat.items():
            vc, uc = np.meshgrid(vc1, uc1, indexing='ij')
            V = sample(m, A, poff, vc, uc)
            POOL.setdefault(nm, []).append((V, Gt, cls, full22))
            mm[nm] = {'all_cells': measures(V, Gt, cls), 'cells_not_in_narrow_rows_or_cols': measures(V, Gt, cls, full22)}
        for ax in geo:
            geo[ax]['centres_cells'] = np.round(geo[ax]['centres_cells'], 4)
        pooled_V.setdefault('uniform', []).append(None)
        res['tiles'][f'{tr},{tc}'] = {
            'affine': A, 'pitch_px_per_cell_y': py, 'pitch_px_per_cell_x': px, 'rot_mrad': rot,
            'block_rms_px': rms, 'ncc': pk, 'wrong_page_ncc': wrong, 'plane_offsets_px_yx': poff,
            'geometry': geo, 'measures': mm}
        print(tr, tc, 'pitch', round(py, 4), round(px, 4), 'rot', round(rot, 2), 'ncc', round(pk, 3), 'wrong', wrong,
              'poff', np.round(poff, 2).tolist(), f'{time.time() - t0:.0f}s', flush=True)
        for ax in ('x', 'y'):
            g = geo[ax]
            print(' ', ax, 'narrow', g['narrow_cells'], 'area', g['area_narrow_over_median'], 'J', round(g['J_px'], 2), '+-', round(g['J_se_px'], 2),
                  'between', round(g['between_step_cell_px'], 3), 'rms', round(g['centre_fit_rms_px'], 3), flush=True)
        for nm in mm:
            for sub in mm[nm]:
                q = mm[nm][sub]
                print('  ', nm, sub, ' '.join(f"{pl}: d'{q[pl]['dprime']:.2f} ber{q[pl]['ber']*100:.2f}% iso8 {q[pl]['iso8']['peak_frac']:.2f}(n{q[pl]['iso8']['n']}) iso4 {q[pl]['iso4']['peak_frac']:.2f}(n{q[pl]['iso4']['n']})" for pl in 'CMY'))
    res['pooled_two_tiles'] = {}
    for nm, lst in POOL.items():
        V = np.concatenate([x[0] for x in lst], axis=2); Gt = np.concatenate([x[1] for x in lst], axis=2)
        cl = [{n: np.concatenate([x[2][k][n] for x in lst], axis=1) for n in lst[0][2][k]} for k in range(3)]
        f22 = np.concatenate([x[3] for x in lst], axis=1)
        res['pooled_two_tiles'][nm] = {'all_cells': measures(V, Gt, cl), 'cells_not_in_narrow_rows_or_cols': measures(V, Gt, cl, f22)}
        for sub in res['pooled_two_tiles'][nm]:
            q = res['pooled_two_tiles'][nm][sub]
            print('POOLED', nm, sub, ' '.join(f"{pl}: d'{q[pl]['dprime']:.2f} ber{q[pl]['ber']*100:.2f}% iso8 {q[pl]['iso8']['peak_frac']:.2f}+-{q[pl]['iso8']['peak_frac_se']:.2f}(n{q[pl]['iso8']['n']}) iso4 {q[pl]['iso4']['peak_frac']:.2f}+-{q[pl]['iso4']['peak_frac_se']:.2f}(n{q[pl]['iso4']['n']}) miss8 {q[pl]['iso8']['missing']:.2f}" for pl in 'CMY'))
    res['edges'] = 'column-centre covariance (edges.column_centres)'
    vlib.save('v2_tiles_long.json' if LONG else 'v2_tiles.json', res)


if __name__ == '__main__':
    main()
