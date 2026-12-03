"""Item 4 on the grid worker's OWN method (functions imported from its dots_grid.py,
unchanged): strip x@600,256 of p2 at its own strip affine (results.json), run
(a) as is, (b) on a Gaussian-blurred copy of the scan (sigma 1.5 px), (c) with a
random sub-pixel jitter per profile line along the line (uniform +-0.5 px, not
corrected).  For each: its narrow detections, cell widths, step, sawtooth, and
the Rayleigh R of its boundary means (its own list construction) against the
modulus 2.5-6.5 px, so that integer moduli (3, 5, 6 px) can be compared with
4 px; plus the share of candidate edges for which its crossing search finds a
crossing, at the boundaries before / after each narrow column (censoring)."""
import json, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/grid')
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import dots_grid as dg
import vlib

g = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/grid/results.json'))
pr = g['pages']['p2']
KEY = 'x@600,256'
M = np.array([d for d in pr['strips'] if d['key'] == KEY][0]['affine'])
MODS = np.round(np.arange(2.5, 6.5001, 0.0025), 4)
NARROW = [275, 298, 322, 345, 368, 392, 415, 439, 462, 486, 509, 533, 556, 580, 603, 627, 650, 674, 697, 721, 744]

orig_crop = dg.Scan.crop
orig_profiles = dg.strip_profiles


def blurred_crop(self, y0, y1, x0, x1):
    org, D = orig_crop(self, y0 - 8, y1 + 8, x0 - 8, x1 + 8)
    D = np.stack([ndimage.gaussian_filter(D[..., c], 1.5) for c in range(3)], -1)
    oy, ox = max(0, int(y0)) - org[0], max(0, int(x0)) - org[1]
    hh, ww = min(self.shape[0], int(y1)) - max(0, int(y0)), min(self.shape[1], int(x1)) - max(0, int(x0))
    return (max(0, int(y0)), max(0, int(x0))), D[oy:oy + hh, ox:ox + ww]


RNG = np.random.default_rng(12345)


def jitter_profiles(scan, bits, M_, y0, x0, H, W, axis):
    """A copy of dg.strip_profiles with a random offset per line along the line."""
    pad = 2
    corners = [dg.apply(M_, y0 + a, x0 + b) for a in (-pad, H + pad) for b in (-pad, W + pad)]
    ys = [c[0] for c in corners]; xs = [c[1] for c in corners]
    org, img = scan.crop(min(ys) - 8, max(ys) + 8, min(xs) - 8, max(xs) + 8)
    img = np.moveaxis(img, 2, 0)
    L = W if axis == 'x' else H
    n = H if axis == 'x' else W
    u = (np.arange((L + 2) * dg.SPC) + 0.5) / dg.SPC - 1.0
    dv = np.array([-0.25, -0.125, 0.0, 0.125, 0.25])
    prof = np.zeros((3, n, u.size), np.float32)
    px_per_cell = np.hypot(M_[0, 1], M_[1, 1]) if axis == 'x' else np.hypot(M_[0, 0], M_[1, 0])
    for k in range(n):
        acc = np.zeros((3, u.size))
        jit = RNG.uniform(-0.5, 0.5) / px_per_cell          # cells
        for d in dv:
            if axis == 'x':
                cy = y0 + k + 0.5 + d + 0 * u; cx = x0 + u + jit
            else:
                cy = y0 + u + jit; cx = x0 + k + 0.5 + d + 0 * u
            py, px = dg.apply(M_, cy, cx)
            co = np.vstack([py - org[0], px - org[1]])
            for c in range(3):
                acc[c] += ndimage.map_coordinates(img[c], co, order=1, mode='nearest')
        prof[:, k] = acc / dv.size
    return u, prof, org, img


def run(variant):
    dg.Scan.crop = blurred_crop if variant == 'blur1.5' else orig_crop
    dg.strip_profiles = jitter_profiles if variant == 'jitter' else orig_profiles
    scan = dg.Scan(dg.SCANS / 'stage5-cmy8-2400-p2.tiff')
    bits = dg.gt_cells(dg.GTDIR / 'page001_gt.npy')
    m = dg.measure_strip(scan, bits, M, 600, 256, 128, 512, 'x')
    m['key'] = KEY
    b = dg.boundary_strip(m)
    s = m['px_per_cell']
    out = {}
    for pl in 'CMY':
        q = b['planes'][pl]
        cb = np.arange(b['L'] - 1)
        ok = (cb >= dg.TRIM) & (cb < b['L'] - 1 - dg.TRIM) & ~np.isnan(q['bdet'])
        lst = [((cb + 1) * s + q['bdet'])[ok]]
        R, N = vlib.rayleigh(lst, MODS)
        j4 = (MODS > 3.8) & (MODS < 4.2)
        # free step on its boundary residuals with the common comb
        gidx = np.arange(len(q['bres'])) + 257
        Nn = np.array([sum(1 for n in NARROW if n + 1 <= c) for c in gidx], float)
        excl = np.isin(gidx, [x for n in NARROW for x in (n, n + 1)])
        okk = np.isfinite(q['bres']) & ~excl
        X = np.c_[np.ones(okk.sum()), gidx[okk], -Nn[okk]]
        kk, *_ = np.linalg.lstsq(X, q['bres'][okk], rcond=None)
        # censoring: share of candidate edges with a crossing, by boundary position relative to the comb
        bl = m['planes'][pl]['bits']; dif = bl[:, 1:] - bl[:, :-1]
        found = {}
        for sign, e in zip((1, -1), m['planes'][pl]['edges']):
            li, ci = np.nonzero(dif == sign)
            for nm, sel in (('mid_ramp', [n + 12 for n in NARROW]), ('before_narrow', [n - 1 for n in NARROW]),
                            ('left_of_narrow', NARROW), ('right_of_narrow', [n + 1 for n in NARROW])):
                cand = np.isin(256 + ci + 1, sel).sum(); f = np.isin(256 + e['col'] + 1, sel).sum()
                found.setdefault(nm, []).append(f / max(cand, 1))
        out[pl] = dict(n_detected=q['n_detected'], narrow_detected_share_in_common_comb=float(np.mean(np.isin(np.array(q['narrow_global']), NARROW))),
                       colw_narrow_median_px=q['colw_narrow_median_px'], colw_normal_median_px=q['colw_normal_median_px'],
                       colw_at_common_comb_median_px=float(np.nanmedian(q['colw'][np.array(NARROW) - 256])),
                       step_unbiased_median_px=q['step_unbiased_median_px'], saw_p2p_px=q['saw_boundary']['p2p_px'],
                       J_free_px=float(kk[2]), between_step_cell_px=float(s + kk[1]),
                       R_at={f'{x:.3f}': float(np.interp(x, MODS, R)) for x in (3.0, 3.5, 4.0, 4.5, 5.0, 6.0, s / 2)},
                       best_near4=float(MODS[j4][np.argmax(R[j4])]), R_null=float(1 / np.sqrt(N)), N=N,
                       crossing_found_share={k: [round(x, 3) for x in v] for k, v in found.items()})
    return out


def main():
    res = {}
    for v in ('as_is', 'blur1.5', 'jitter'):
        res[v] = run(v)
        for pl in 'CMY':
            q = res[v][pl]
            print(v, pl, 'narrow w', round(q['colw_narrow_median_px'], 2), 'at comb', round(q['colw_at_common_comb_median_px'], 2),
                  'J', round(q['J_free_px'], 2), 'between', round(q['between_step_cell_px'], 3), 'step', round(q['step_unbiased_median_px'], 2),
                  'R', {a: round(b, 3) for a, b in q['R_at'].items()}, 'null', round(q['R_null'], 3), 'best4', q['best_near4'],
                  'found', q['crossing_found_share'], flush=True)
    vlib.save('v4b_grid_method.json', res)


if __name__ == '__main__':
    main()
