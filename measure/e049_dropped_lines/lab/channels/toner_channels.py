"""Toner-dot articulation in the C, M, Y channels of the 2400-dpi scans
of the stage-5 cmy8 sheets (read-only on scans, ground truth and tree).

Run from the project root:
    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/channels/toner_channels.py [--step 3]

Writes results.json, tiles.csv and PNG figures next to this file.

Conventions
- Density: D = -log10((v + 0.5) / 255.5) per scan channel (v uint8).
  Channel R stands for cyan, G for magenta, B for yellow.
- Affine A (2 x 3): scan pixel (y, x) = A[:, :2] @ (cell_y, cell_x) + A[:, 2],
  with cell coordinates at cell EDGES (cell (i, j) spans [i, i+1) x [j, j+1)),
  scan pixel coordinates at pixel CENTRES (integer index = pixel centre).
  The 2400 scans carry the field rotated by 180 degrees relative to the
  ground truth's row order, so A's linear part is close to -7.84 I.
- Cell sample: the mean of the 3 x 3 scan pixels nearest the cell centre
  (centre pixel = round(A @ (i + 0.5, j + 0.5))), 3 px of the ~7.84 px cell,
  taken as the mean of the per-pixel densities (and separately the mean of
  the raw RGB values for the eight-state table).
"""
import argparse, json, pathlib, time
import numpy as np
import tifffile
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path('<repo>')
SCANS = ROOT / 'scratch/typed-11-11'
GTDIR = ROOT / 'bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol'
OUT = pathlib.Path(__file__).resolve().parent
FILES = [(1, 0), (4, 3), (7, 6)]          # (scan file pN, ground-truth page)
NY, NX, T = 3328, 2304, 64                # field cells, tile cells
PITCH0 = 7.844                            # px a cell, nominal start (1.95 % small)
PL = 'CMY'; CH = 'RGB'
R = 12                                    # profile half-width, scan px
CLASSES = ['iso4', 'iso8', 'solid', 'empty', 'hole8', 'hole4']


# ---------------------------------------------------------------- basics
def gt_cells(page):
    p = np.load(GTDIR / f'page{page:03d}_gt.npy')
    d = np.unpackbits(p, axis=2, bitorder='big')          # [3, 6656, 4608] dots
    c = d[:, ::2, ::2]
    assert (d[:, 1::2, ::2] == c).all() and (d[:, ::2, 1::2] == c).all() \
        and (d[:, 1::2, 1::2] == c).all(), 'cells are not 2 x 2 dots'
    return np.ascontiguousarray(c)                        # [3, 3328, 2304]


def classes_of(gt):
    """Per plane, boolean maps of the neighbourhood classes (page-wide)."""
    out = {}
    for k in range(3):
        g = gt[k].astype(np.int16)
        gp = np.pad(g, 1, constant_values=-99)            # out of field: no class
        n4 = gp[:-2, 1:-1] + gp[2:, 1:-1] + gp[1:-1, :-2] + gp[1:-1, 2:]
        n8 = n4 + gp[:-2, :-2] + gp[:-2, 2:] + gp[2:, :-2] + gp[2:, 2:]
        out[k] = {'iso4': (g == 1) & (n4 == 0), 'iso8': (g == 1) & (n8 == 0),
                  'solid': (g == 1) & (n8 == 8), 'empty': (g == 0) & (n8 == 0),
                  'hole8': (g == 0) & (n8 == 8), 'hole4': (g == 0) & (n4 == 4)}
    return out


def dens(v):
    return -np.log10((v.astype(np.float32) + 0.5) / 255.5)


def render(gt, A, y0, x0, h, w, ylim=None, xlim=None):
    """Ground truth [3, h, w] on the scan pixel grid (nearest cell), NaN off-field
    (and outside the row range ylim / column range xlim when given)."""
    ys = np.arange(y0, y0 + h, dtype=np.float64)[:, None]
    xs = np.arange(x0, x0 + w, dtype=np.float64)[None, :]
    Li = np.linalg.inv(A[:, :2]); o = A[:, 2]
    cy = Li[0, 0] * (ys - o[0]) + Li[0, 1] * (xs - o[1])
    cx = Li[1, 0] * (ys - o[0]) + Li[1, 1] * (xs - o[1])
    iy = np.floor(cy).astype(np.int64); ix = np.floor(cx).astype(np.int64)
    ok = (iy >= 0) & (iy < gt.shape[1]) & (ix >= 0) & (ix < gt.shape[2])
    if ylim is not None:
        ok &= (iy >= ylim[0]) & (iy < ylim[1])
    if xlim is not None:
        ok &= (ix >= xlim[0]) & (ix < xlim[1])
    out = np.full((gt.shape[0], h, w), np.nan, np.float32)
    out[:, ok] = gt[:, iy[ok], ix[ok]]
    return out


def xcorr(S, M):
    F = np.fft.rfft2(S) * np.conj(np.fft.rfft2(M))
    return np.fft.irfft2(F, s=S.shape)


def peak_sub(c, lim):
    """Argmax of a circular correlation within +-lim, parabolic sub-pixel."""
    h, w = c.shape
    cc = np.roll(np.roll(c, lim, 0), lim, 1)[:2 * lim + 1, :2 * lim + 1]
    i, j = np.unravel_index(np.argmax(cc), cc.shape)
    def par(a, b, d):
        den = a - 2 * b + d
        return 0.0 if den >= 0 else 0.5 * (a - d) / den
    dy = par(cc[i - 1, j], cc[i, j], cc[i + 1, j]) if 0 < i < 2 * lim else 0.0
    dx = par(cc[i, j - 1], cc[i, j], cc[i, j + 1]) if 0 < j < 2 * lim else 0.0
    return np.array([i - lim + dy, j - lim + dx]), float(cc[i, j])


def ncc_stack(S, M, win=None):
    """Sum over channels of normalised circular cross-correlations."""
    tot = 0
    for k in range(3):
        s = S[k] - S[k].mean()
        mm = M[k] - np.nanmean(M[k]); mm = np.nan_to_num(mm)
        if win is not None:
            s = s * win; mm = mm * win
        den = np.sqrt((s ** 2).sum() * (mm ** 2).sum()) + 1e-12
        tot = tot + xcorr(s, mm) / den
    return tot / 3


def bbox(A, r0, r1, c0, c1, mg):
    pts = np.array([[r0, c0], [r0, c1], [r1, c0], [r1, c1]], float)
    p = pts @ A[:, :2].T + A[:, 2]
    y0 = int(np.floor(p[:, 0].min())) - mg; y1 = int(np.ceil(p[:, 0].max())) + mg
    x0 = int(np.floor(p[:, 1].min())) - mg; x1 = int(np.ceil(p[:, 1].max())) + mg
    return y0, x0, y1 - y0, x1 - x0


def read_crop(m, y0, x0, h, w):
    H, W = m.shape[:2]
    out = np.full((h, w, 3), 255, np.uint8)
    ya, xa = max(y0, 0), max(x0, 0); yb, xb = min(y0 + h, H), min(x0 + w, W)
    if yb > ya and xb > xa:
        out[ya - y0:yb - y0, xa - x0:xb - x0] = m[ya:yb, xa:xb]
    return out


def fit_affine(cells, pix):
    X = np.c_[cells, np.ones(len(cells))]
    M, *_ = np.linalg.lstsq(X, pix, rcond=None)
    return M.T, pix - X @ M


def lin_terms(A):
    L = A[:, :2]
    py = float(np.hypot(L[0, 0], L[1, 0])); px = float(np.hypot(L[0, 1], L[1, 1]))
    Mm = L * np.sign(L[0, 0])                           # the field may be turned 180 deg
    rot = float(np.arctan2(Mm[1, 0] - Mm[0, 1], Mm[0, 0] + Mm[1, 1]))
    ay = np.arctan2(Mm[1, 0], Mm[0, 0]); ax = np.arctan2(-Mm[0, 1], Mm[1, 1])
    return py, px, rot * 1e3, float(ax - ay) * 1e3       # pitch y, x px; rot, shear mrad


# ---------------------------------------------------------------- page lock
def page_lock(m, gts, page):
    """Brute-force lock at the scan centre: a 96 x 96-cell template from the
    page centre, in the 8 orientations, against a 2048 px crop; then the chosen
    orientation against every GT page (z = peak over the correlation's sd)."""
    H = 2048; n = 96
    cy, cx = NY // 2, NX // 2
    y0, x0 = m.shape[0] // 2 - H // 2, m.shape[1] // 2 - H // 2
    S = dens(read_crop(m, y0, x0, H, H)).transpose(2, 0, 1)
    sz = int(n * PITCH0); uu = (np.arange(sz) / PITCH0).astype(int); a = H // 2 - sz // 2
    def corr(gt, o):
        t = np.rot90(gt[:, cy - n // 2:cy + n // 2, cx - n // 2:cx + n // 2], o % 4, axes=(1, 2))
        if o >= 4: t = t[:, :, ::-1]
        Mc = np.full((3, H, H), np.nan, np.float32); Mc[:, a:a + sz, a:a + sz] = t[:, uu][:, :, uu]
        c = ncc_stack(S, Mc)
        i = np.unravel_index(np.argmax(c), c.shape)
        return float((c.max() - c.mean()) / c.std()), [(i[0] + H // 2) % H - H // 2, (i[1] + H // 2) % H - H // 2]
    zo = [corr(gts[page], o) for o in range(8)]
    o = int(np.argmax([z for z, _ in zo]))
    assert o in (0, 2), f'orientation {o} (rotations of 90 deg or mirrors) not supported'
    sh = zo[o][1]
    if o == 2:          # turned 180 deg: template top-left is cell edge (cy + n/2, cx + n/2)
        A = np.array([[-PITCH0, 0, y0 + a + sh[0] + (cy + n // 2) * PITCH0],
                      [0, -PITCH0, x0 + a + sh[1] + (cx + n // 2) * PITCH0]])
    else:
        A = np.array([[PITCH0, 0, y0 + a + sh[0] - (cy - n // 2) * PITCH0],
                      [0, PITCH0, x0 + a + sh[1] - (cx - n // 2) * PITCH0]])
    z = {pg: round(corr(gt, o)[0], 1) for pg, gt in gts.items()}
    return A, {'orientation_deg': 90 * o, 'z_by_orientation_for_this_page': [round(v, 1) for v, _ in zo],
               'z_by_gt_page': z}


def region_shift(m, gt, A, r0, c0, n, mg):
    y0, x0, h, w = bbox(A, r0, r0 + n, c0, c0 + n, mg)
    S = dens(read_crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    M = render(gt, A, y0, x0, h, w)
    c = ncc_stack(S, M)
    return peak_sub(c, mg - 2)


def page_affine(m, gt, A):
    """Grow the centre lock outwards: 96-cell regions on a 7 x 7 grid, nearest
    the centre first, each predicted by the affine fitted so far, searched
    +-100 px then +-16 px; regions whose correlation peak is under 0.1 (no
    print) are skipped."""
    n = 96
    ys = np.linspace(8, NY - n - 8, 7).astype(int); xs = np.linspace(8, NX - n - 8, 7).astype(int)
    regs = sorted([(r, c) for r in ys for c in xs],
                  key=lambda rc: np.hypot((rc[0] + n / 2 - NY / 2) / NY, (rc[1] + n / 2 - NX / 2) / NX))
    cells, pix = [], []
    for r0, c0 in regs:
        sh, pk = region_shift(m, gt, A, r0, c0, n, 100)
        if pk < 0.1:
            continue
        A2 = A.copy(); A2[:, 2] += sh
        sh2, pk = region_shift(m, gt, A2, r0, c0, n, 16)
        cc = np.array([r0 + n / 2, c0 + n / 2])
        cells.append(cc); pix.append(A2[:, :2] @ cc + A2[:, 2] + sh2)
        C_, P_ = np.array(cells), np.array(pix)
        if len(cells) >= 4 and np.ptp(C_[:, 0]) > 0 and np.ptp(C_[:, 1]) > 0:
            A, _ = fit_affine(C_, P_)
        elif len(cells) >= 2:                                # similarity until both axes are spanned
            M_ = np.zeros((2 * len(C_), 4)); M_[0::2] = np.c_[C_[:, 0], -C_[:, 1], np.ones(len(C_)), np.zeros(len(C_))]
            M_[1::2] = np.c_[C_[:, 1], C_[:, 0], np.zeros(len(C_)), np.ones(len(C_))]
            q, *_ = np.linalg.lstsq(M_, P_.ravel(), rcond=None)
            A = np.array([[q[0], -q[1], q[2]], [q[1], q[0], q[3]]])
    A, res = fit_affine(np.array(cells), np.array(pix))
    return A


# ---------------------------------------------------------------- geometry
class Geo:
    """A printed geometry: bitmap E [3, ny, nx] and the cell boundaries in
    E's units (By[i] .. By[i+1] is cell row i).  The 'cell' geometry is the
    ground truth itself (one unit a cell); the 'engine' geometry is the
    ground truth resampled by nearest neighbour onto a uniform 600-dpi
    engine grid, one unit an engine dot, B(i) = ceil(2 f i + psi)."""
    def __init__(self, gt, By, Bx):
        self.By, self.Bx = np.asarray(By), np.asarray(Bx)
        ry = np.repeat(np.arange(len(By) - 1), np.diff(By))
        rx = np.repeat(np.arange(len(Bx) - 1), np.diff(Bx))
        self.E = gt if (len(ry) == gt.shape[1] and len(rx) == gt.shape[2]
                        and (np.diff(By) == 1).all() and (np.diff(Bx) == 1).all()) \
            else np.ascontiguousarray(gt[:, ry][:, :, rx])
        self.hy, self.wx = np.diff(By), np.diff(Bx)       # cell size in E units
        self.cy = 0.5 * (self.By[:-1] + self.By[1:]); self.cx = 0.5 * (self.Bx[:-1] + self.Bx[1:])


def boundaries(f, psi, n):
    B = np.ceil(2 * f * np.arange(n + 1) + psi).astype(np.int64)
    return B - B[0]


def fit_engine(d, idx):
    """Fit f, psi of B(i) = ceil(2 f i + psi) to strip offsets d (px, per clump of
    64 consecutive cells, each relative to its own tile affine) at cell indices idx.
    Model per clump: d = Q c(i) + a + b i, c(i) the cell centre in engine dots."""
    nc = d.shape[0]
    X = np.c_[np.ones(T), np.arange(T)]
    P = np.eye(T) - X @ np.linalg.pinv(X)                 # removes a + b i per clump
    dd = d @ P.T                                          # [nc, 64]
    ii = idx.astype(np.float64)                           # [nc, 64] cell indices
    def score(f, psis):
        out = []
        for ps in psis:
            c = 0.5 * (np.ceil(2 * f * ii + ps) + np.ceil(2 * f * (ii + 1) + ps))
            cc = c @ P.T
            num = (cc * dd).sum(); den = (cc * cc).sum()
            out.append((num * num / den if den > 0 else 0, num / den if den > 0 else 0))
        return out
    best = (-1, None)
    for f in np.arange(0.9700, 0.9900, 2e-5):
        for ps, (s, q) in zip(np.arange(0, 1, 0.05), score(f, np.arange(0, 1, 0.05))):
            if s > best[0]: best = (s, (f, ps, q))
    f0, p0, _ = best[1]
    for f in np.arange(f0 - 6e-5, f0 + 6e-5, 1e-6):
        for ps, (s, q) in zip(np.arange(0, 1, 0.01), score(f, np.arange(0, 1, 0.01))):
            if s > best[0]: best = (s, (f, ps, q))
    f, ps, q = best[1]
    c = 0.5 * (np.ceil(2 * f * ii + ps) + np.ceil(2 * f * (ii + 1) + ps))
    resid = dd - q * (c @ P.T)
    return dict(f=float(f), psi=float(ps), Q_px_per_dot=float(q),
                var_explained=float(1 - (resid ** 2).sum() / (dd ** 2).sum()),
                rms_before_px=float(np.sqrt((dd ** 2).mean())), rms_after_px=float(np.sqrt((resid ** 2).mean())))


_COMBOS = {}


def _combos(n, sp=10):
    """All sets of n positions in 0..63 at least sp apart, as an [k, n] array."""
    import itertools
    if (n, sp) not in _COMBOS:
        base = np.array(list(itertools.combinations(range(T - (n - 1) * (sp - 1)), n)), np.int64).reshape(-1, n)
        _COMBOS[(n, sp)] = base + np.arange(n) * (sp - 1)
    return _COMBOS[(n, sp)]


def fit_drops(d, Q=-4.0, lam=2.0, nmax=5):
    """Cells printed one dot high (wide) in a band of 64 cells, from the band's
    per-row strip offsets d (px, median over the band's tiles): the set of
    1-dot cells minimising SSE + lam * count of d - Q c(i) after a + b i,
    c(i) the cell centre in engine dots. Returns heights (64,), SSE, n."""
    X = np.c_[np.ones(T), np.arange(T)]
    P = np.eye(T) - X @ np.linalg.pinv(X)
    best = (np.inf, None)
    for n in range(nmax + 1):
        if n == 0:
            H = np.full((1, T), 2.0)
        else:
            cb = _combos(n)
            H = np.full((len(cb), T), 2.0)
            np.put_along_axis(H, cb, 1.0, axis=1)
        C = np.cumsum(H, 1) - H / 2
        Rr = (d[None, :] - Q * C) @ P.T
        sse = (Rr ** 2).sum(1) + lam * n
        i = int(np.argmin(sse))
        if sse[i] < best[0]:
            best = (float(sse[i]), H[i].astype(np.int64))
    return best[1], best[0]


# ---------------------------------------------------------------- one tile
def hann2(h, w):
    return np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)


def process_tile(m, geo, cls, A0, tr, tc, full=True):
    """Lock one tile: coarse shift, then a 4 x 4 block affine (E units -> px).
    With full=False return only the affine and the per-row / per-column strip
    offsets; else also scores, plane offsets, cell samples and profiles."""
    r0, c0 = tr * T, tc * T
    By, Bx, E = geo.By, geo.Bx, geo.E
    MG = 40
    y0, x0, h, w = bbox(A0, By[max(r0 - 2, 0)], By[min(r0 + T + 2, NY)], Bx[max(c0 - 2, 0)], Bx[min(c0 + T + 2, NX)], MG)
    raw = read_crop(m, y0, x0, h, w)
    D = dens(raw).transpose(2, 0, 1)                    # [3, h, w]
    A = A0.copy()
    Mo = render(E, A, y0, x0, h, w)
    sh, _ = peak_sub(ncc_stack(D, Mo), MG - 4)
    A[:, 2] += sh
    nb = 4; bs = T // nb
    res_rms = res_max = np.nan; used = 0
    for it in range(6):
        Mo = render(E, A, y0, x0, h, w)
        cells, pix, pks = [], [], []
        for bi in range(nb):
            for bj in range(nb):
                rb, cb = r0 + bi * bs, c0 + bj * bs
                by, bx, bh, bw = bbox(A, By[rb], By[rb + bs], Bx[cb], Bx[cb + bs], 8)
                sy, sx = by - y0, bx - x0
                S = D[:, sy:sy + bh, sx:sx + bw]; Mm = Mo[:, sy:sy + bh, sx:sx + bw]
                if min(sy, sx) < 0 or S.shape[1:] != (bh, bw) or np.isnan(Mm).mean() > 0.5:
                    continue
                t, pk = peak_sub(ncc_stack(S, Mm, hann2(bh, bw)), 5)
                cc = np.array([0.5 * (By[rb] + By[rb + bs]), 0.5 * (Bx[cb] + Bx[cb + bs])])
                cells.append(cc); pix.append(A[:, :2] @ cc + A[:, 2] + t); pks.append(pk)
        cells, pix, pks = np.array(cells), np.array(pix), np.array(pks)
        if len(pks) < 6:
            break
        keep = pks > 0.3 * np.median(pks)
        if keep.sum() < 6:
            break
        Anew, r = fit_affine(cells[keep], pix[keep])
        rr = np.hypot(r[:, 0], r[:, 1])
        used = int(keep.sum())
        if rr.max() > 1.5 and (rr < 1.5).sum() >= 6:
            k2 = np.where(keep)[0][rr < 1.5]
            Anew, r = fit_affine(cells[k2], pix[k2]); rr = np.hypot(r[:, 0], r[:, 1]); used = len(k2)
        if np.abs(Anew[:, :2] - A0[:, :2]).max() > 0.05 * np.abs(A0[:, :2]).max():
            break                                          # degenerate fit: keep the last good affine
        step = np.abs(Anew - A).max()
        A = Anew
        res_rms, res_max = float(np.sqrt((rr ** 2).mean())), float(rr.max())
        if step < 0.01:
            break
    Mo = render(E, A, y0, x0, h, w)
    # strips: the template of one cell row (column) alone, across the tile,
    # matched against the scan around it; offset along its normal
    sdy, sdx = np.zeros(T), np.zeros(T)
    for ax in (0, 1):
        for q in range(T):
            if ax == 0:
                rr_ = (By[r0 + q], By[r0 + q + 1], Bx[c0], Bx[c0 + T])
            else:
                rr_ = (By[r0], By[r0 + T], Bx[c0 + q], Bx[c0 + q + 1])
            by, bx, bh, bw = bbox(A, *rr_, 10)
            sy, sx = by - y0, bx - x0
            S = D[:, sy:sy + bh, sx:sx + bw]
            if min(sy, sx) < 0 or S.shape[1:] != (bh, bw):
                (sdy if ax == 0 else sdx)[q] = np.nan
                continue
            Mm = render(E, A, by, bx, bh, bw, ylim=rr_[:2], xlim=rr_[2:])
            for k in range(3):                                   # template mean 0 on its support
                Mm[k] -= np.nanmean(Mm[k])
            Sz = S - S.mean(axis=(1, 2), keepdims=True)
            c = sum(xcorr(Sz[k], np.nan_to_num(Mm[k])) for k in range(3))
            t, _ = peak_sub(c, 7)
            (sdy if ax == 0 else sdx)[q] = t[ax]
    py_, px_, rot, shear = lin_terms(A)
    out = dict(tr=tr, tc=tc, A=A.tolist(), pitch_y=py_, pitch_x=px_, rot_mrad=rot, shear_mrad=shear,
               res_rms=res_rms, res_max=res_max, blocks=used, strip_dy=sdy, strip_dx=sdx)
    if not full:
        return out
    ty, tx, th, tw = bbox(A, By[r0], By[r0 + T], Bx[c0], Bx[c0 + T], -2)
    sy, sx = ty - y0, tx - x0
    S = D[:, sy:sy + th, sx:sx + tw]; Mm = Mo[:, sy:sy + th, sx:sx + tw]
    score = []; poff = []
    win = hann2(th, tw)
    for k in range(3):
        a = S[k].ravel(); b = Mm[k].ravel(); ok = ~np.isnan(b)
        score.append(float(np.corrcoef(a[ok], b[ok])[0, 1]))
        s = (S[k] - S[k].mean()) * win; mm = np.nan_to_num(Mm[k] - np.nanmean(Mm[k])) * win
        t, _ = peak_sub(xcorr(s, mm), 4)
        poff.append(t.tolist())
    # cell samples at the cell centres of the geometry
    cyy, cxx = np.meshgrid(geo.cy[r0:r0 + T], geo.cx[c0:c0 + T], indexing='ij')
    cen = np.stack([cyy, cxx], -1) @ A[:, :2].T + A[:, 2]           # [T, T, 2]
    # Dc[..., k, ch]: channel ch sampled at plane k's own centre (cell centre plus
    # the tile's measured offset of plane k); Rc: raw RGB at the joint centre
    Dc = np.zeros((T, T, 3, 3), np.float32); Rc = np.zeros((T, T, 3), np.float32)
    rawf = raw.astype(np.float32)
    py = np.rint(cen[..., 0]).astype(int) - y0; px = np.rint(cen[..., 1]).astype(int) - x0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            Rc += rawf[py + dy, px + dx]
    for k in range(3):
        py = np.rint(cen[..., 0] + poff[k][0]).astype(int) - y0; px = np.rint(cen[..., 1] + poff[k][1]).astype(int) - x0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Dc[:, :, k, :] += D[:, py + dy, px + dx].transpose(1, 2, 0)
    Dc /= 9; Rc /= 9
    full22 = (geo.hy[r0:r0 + T][:, None] == 2) & (geo.wx[c0:c0 + T][None, :] == 2)
    off = np.arange(-R, R + 1, dtype=np.float64)
    prof = np.zeros((3, len(CLASSES), 3, 2 * R + 1, 2 * R + 1), np.float64)
    cnt = np.zeros((3, len(CLASSES)), np.int64)
    for k in range(3):
        for ci, cn in enumerate(CLASSES):
            mask = cls[k][cn][r0:r0 + T, c0:c0 + T] & full22      # profiles: 2 x 2-dot cells only
            if not mask.any():
                continue
            pc = cen[mask] - [y0, x0] + poff[k]               # centred on plane k
            gy = pc[:, 0, None, None] + off[None, :, None]
            gx = pc[:, 1, None, None] + off[None, None, :]
            gy, gx = np.broadcast_arrays(gy, gx)
            for ch in range(3):
                v = ndimage.map_coordinates(D[ch], [gy.ravel(), gx.ravel()], order=1)
                prof[k, ci, ch] += v.reshape(gy.shape).sum(0)
            cnt[k, ci] += mask.sum()
    out.update(score=score, score_mean=float(np.mean(score)), plane_off=poff, Dc=Dc, Rc=Rc, prof=prof, cnt=cnt)
    return out


# ---------------------------------------------------------------- statistics
def best_thr(v, b):
    """Best single threshold (toner = above) and its error, exact by sorting."""
    o = np.argsort(v, kind='stable'); vs = v[o]; bs = b[o].astype(np.int64)
    n = len(v); n1 = bs.sum()
    # threshold after position i: below = first i cells called 0
    ones_below = np.r_[0, np.cumsum(bs)]
    zeros_above = (n - n1) - (np.arange(n + 1) - ones_below)
    err = ones_below + zeros_above
    i = int(np.argmin(err))
    thr = vs[0] - 1 if i == 0 else (vs[-1] + 1 if i == n else 0.5 * (vs[i - 1] + vs[i]))
    return float(thr), float(err[i] / n)


def dprime(v, b):
    a = v[b == 0]; c = v[b == 1]
    return float((c.mean() - a.mean()) / np.sqrt((a.var() + c.var()) / 2))


def page_stats(tiles, gt):
    nt = len(tiles)
    D9 = np.stack([t['Dc'].reshape(-1, 3, 3) for t in tiles])    # [nt, 4096, plane pos, ch]
    Dc = np.ascontiguousarray(np.stack([D9[:, :, k, k] for k in range(3)], -1))   # raw: ch k at plane k
    Rc = np.stack([t['Rc'].reshape(-1, 3) for t in tiles])
    G = np.stack([gt[:, t['tr'] * T:(t['tr'] + 1) * T, t['tc'] * T:(t['tc'] + 1) * T]
                  .reshape(3, -1).T for t in tiles]).astype(np.float64)  # [nt, 4096, 3]
    U = np.zeros_like(G); Wpage = np.zeros((4, 3))
    for k in range(3):                                            # target k from 3 channels at plane k
        X = np.concatenate([D9[:, :, k, :], np.ones(D9.shape[:2] + (1,), np.float32)], -1).astype(np.float64)
        XtX = np.einsum('tni,tnj->tij', X, X); XtY = np.einsum('tni,tn->ti', X, G[..., k])
        SXX, SXY = XtX.sum(0), XtY.sum(0)
        for i in range(nt):                                       # leave one tile out
            U[i, :, k] = X[i] @ np.linalg.solve(SXX - XtX[i], SXY - XtY[i])
        Wpage[:, k] = np.linalg.solve(SXX, SXY)
    # crosstalk: D_channel = K @ bits + d0
    Gb = np.concatenate([G.reshape(-1, 3), np.ones((G.shape[0] * G.shape[1], 1))], 1)
    K, *_ = np.linalg.lstsq(Gb, Dc.reshape(-1, 3).astype(np.float64), rcond=None)
    return dict(Dc=Dc, Rc=Rc, G=G, U=U, Wpage=Wpage, K=K)


def subset_stats(ps, sel):
    """Separation and error stats over the tiles selected by boolean `sel`."""
    Dc, U, G, Rc = ps['Dc'][sel], ps['U'][sel], ps['G'][sel], ps['Rc'][sel]
    out = {'tiles': int(sel.sum()), 'cells': int(sel.sum() * T * T)}
    for name, V in (('raw', Dc), ('unmixed', U)):
        o = {}
        for k in range(3):
            v = V[..., k].ravel().astype(np.float64); b = G[..., k].ravel()
            thr, e = best_thr(v, b)
            o[PL[k]] = {'m0': float(v[b == 0].mean()), 's0': float(v[b == 0].std()),
                        'm1': float(v[b == 1].mean()), 's1': float(v[b == 1].std()),
                        'dprime': dprime(v, b), 'thr': thr, 'ber': e}
        out[name] = o
    # eight states, nearest centroid in raw RGB
    st = (4 * G[..., 0] + 2 * G[..., 1] + G[..., 2]).astype(int).ravel()
    rgb = Rc.reshape(-1, 3).astype(np.float64)
    cent = np.array([rgb[st == s].mean(0) for s in range(8)])
    sd = np.array([rgb[st == s].std(0) for s in range(8)])
    d2 = ((rgb[:, None, :] - cent[None]) ** 2).sum(-1)
    pred = d2.argmin(1)
    conf = np.zeros((8, 8), np.int64)
    np.add.at(conf, (st, pred), 1)
    out['states'] = {'names': [''.join(PL[k] if (s >> (2 - k)) & 1 else '-' for k in range(3))
                               for s in range(8)],
                     'mean_rgb': cent.round(2).tolist(), 'sd_rgb': sd.round(2).tolist(),
                     'error': float((pred != st).mean()), 'confusion': conf.tolist()}
    return out


def articulation(ps, tiles, sel, cls, geo, units_per_cell):
    """Isolated dots and holes per toner, raw and unmixed channels.
    Levels and fractions over cells printed 2 x 2 dots; isolated dots in cells
    the resampling printed 1 dot high or wide (or both) reported apart."""
    Dc, U = ps['Dc'][sel], ps['U'][sel]
    tl = [t for t, s in zip(tiles, sel) if s]
    out = {}
    W = ps['Wpage'][:3]                                          # density -> unmixed
    prof = sum(t['prof'] for t in tl); cnt = sum(t['cnt'] for t in tl)
    unit_px = np.mean([0.5 * (t['pitch_y'] + t['pitch_x']) for t in tl])
    dot_px = unit_px * units_per_cell / 2
    size = np.stack([(geo.hy[t['tr'] * T:(t['tr'] + 1) * T][:, None] * geo.wx[t['tc'] * T:(t['tc'] + 1) * T][None, :]
                      * (4 // units_per_cell ** 2)).ravel() for t in tl])          # dots in the cell: 4, 2, 1
    for k in range(3):
        masks = {cn: np.stack([cls[k][cn][t['tr'] * T:(t['tr'] + 1) * T,
                                          t['tc'] * T:(t['tc'] + 1) * T].ravel() for t in tl])
                 for cn in CLASSES}
        o = {}
        for name, V in (('raw', Dc[..., k]), ('unmixed', U[..., k])):
            lv = {cn: V[masks[cn] & (size == 4)] for cn in CLASSES}
            E, F = float(lv['empty'].mean()), float(lv['solid'].mean())
            mid = 0.5 * (E + F)
            r = {'empty': E, 'solid': F, 'n': {cn: int(len(lv[cn])) for cn in CLASSES}}
            e95, f05 = float(np.percentile(lv['empty'], 95)), float(np.percentile(lv['solid'], 5))
            r['empty_p95'] = e95; r['solid_p5'] = f05
            for cn in ('iso4', 'iso8'):
                r[cn + '_peak_frac'] = float((lv[cn].mean() - E) / (F - E))
                r[cn + '_missing'] = float((lv[cn] < mid).mean())
                r[cn + '_absent'] = float((lv[cn] < e95).mean())     # inside the empty cells' 95 % range
            for cn in ('hole8', 'hole4'):
                r[cn + '_fill_frac'] = float((lv[cn].mean() - E) / (F - E))
                r[cn + '_filled'] = float((lv[cn] > mid).mean())
                r[cn + '_closed'] = float((lv[cn] > f05).mean())     # inside the solid cells' 95 % range
            for nd in (2, 1):
                v = V[masks['iso4'] & (size == nd)]
                if len(v):
                    r[f'iso4_{nd}dot_cells'] = {'n': int(len(v)), 'peak_frac': float((v.mean() - E) / (F - E)),
                                                'missing': float((v < mid).mean())}
                v = V[masks['hole8'] & (size == nd)]
                if len(v):
                    r[f'hole8_{nd}dot_cells'] = {'n': int(len(v)), 'fill_frac': float((v.mean() - E) / (F - E)),
                                                 'filled': float((v > mid).mean())}
            o[name] = r
        # profiles (mean patches); raw = channel k; unmixed = W applied
        P = prof[k] / np.maximum(cnt[k], 1)[:, None, None, None]   # [class, ch, py, px]
        def chan(Pc, name):
            return Pc[k] if name == 'raw' else np.tensordot(W[:, k], Pc, axes=(0, 0))
        pr = {}
        for name in ('raw', 'unmixed'):
            emp = chan(P[CLASSES.index('empty')], name); sol = chan(P[CLASSES.index('solid')], name)
            ref = sol[R, R] - emp[R, R]
            res = {}
            for cn in ('iso4', 'iso8'):
                net = (chan(P[CLASSES.index(cn)], name) - emp) / ref
                res[cn] = dict(profile=net.round(4).tolist(), **fwhm(net, dot_px))
            for cn in ('hole8', 'hole4'):
                net = (sol - chan(P[CLASSES.index(cn)], name)) / ref    # missing toner
                res[cn] = dict(profile=net.round(4).tolist(), **fwhm(net, dot_px))
            res['solid_minus_empty_centre'] = float(ref)
            pr[name] = res
        o['profiles'] = pr
        out[PL[k]] = o
    out['dot_px'] = float(dot_px)
    out['cells_by_dots'] = {str(nd): int((size == nd).sum()) for nd in (4, 2, 1)}
    return out


def fwhm(net, dot_px):
    """Peak, its offset from the cell centre, FWHM along y and x, equivalent diameter."""
    c = R
    up = 8
    z = ndimage.zoom(net, up, order=3)
    pk = float(net.max()); i, j = np.unravel_index(np.argmax(net), net.shape)
    half = 0.5 * pk
    def width(line):
        m = int(np.argmax(line)); h = 0.5 * line[m]
        a = m
        while a > 0 and line[a] > h: a -= 1
        b = m
        while b < len(line) - 1 and line[b] > h: b += 1
        if line[a] > h or line[b] > h: return float('nan')
        la = a + (h - line[a]) / (line[a + 1] - line[a])
        lb = b - 1 + (line[b - 1] - h) / (line[b - 1] - line[b])
        return float(lb - la)
    wy = width(net[:, j]); wx = width(net[i, :])
    area = float((z > half).sum()) / up ** 2
    deq = 2 * np.sqrt(area / np.pi)
    # the nominal 2 x 2-dot square (side 2 dots) blurred by a Gaussian of sd sigma,
    # amplitude a, offset b; the side is fixed (side and sigma trade off when free)
    from scipy.optimize import least_squares
    from scipy.special import erf
    u = np.arange(-R, R + 1, dtype=np.float64); sd = 2 * dot_px
    def model(q):
        a_, sg, b_ = q
        g = 0.5 * (erf((u + sd / 2) / (sg * np.sqrt(2))) - erf((u - sd / 2) / (sg * np.sqrt(2))))
        return a_ * np.outer(g, g) + b_
    try:
        q = least_squares(lambda q: (model(q) - net).ravel(), [1.0, 2.5, 0.0], bounds=([0, 0.3, -1], [5, 15, 1])).x
        g0 = 0.5 * (erf((sd / 2) / (q[1] * np.sqrt(2))) - erf((-sd / 2) / (q[1] * np.sqrt(2))))
        fit = {'blur_fit_sigma_px': float(q[1]), 'blur_fit_amp': float(q[0]), 'blur_fit_offset': float(q[2]),
               'blur_fit_centre_gain': float(g0 * g0), 'blur_fit_side_px_fixed': float(sd),
               'blur_fit_rms': float(np.sqrt(((model(q) - net) ** 2).mean()))}
    except Exception:
        fit = {}
    return {**fit, 'peak': pk, 'centre_value': float(net[c, c]),
            'peak_offset_px': [int(i - c), int(j - c)],
            'fwhm_y_px': wy, 'fwhm_x_px': wx, 'eq_diam_px': float(deq),
            'fwhm_y_dots': wy / dot_px, 'fwhm_x_dots': wx / dot_px,
            'eq_diam_dots': float(deq / dot_px)}


# ---------------------------------------------------------------- figures
def font(sz):
    for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Helvetica.ttc'):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def gray(a, lo, hi):
    return (255 * (1 - np.clip((a - lo) / (hi - lo), 0, 1))).astype(np.uint8)


def fig_tiles(m, geo, picks, path):
    """For each pick: 24 x 24 cells, scan RGB + density channels beside GT planes."""
    n = 24; Z = 3; f = font(22)
    panels = []
    for label, t in picks:
        A = np.array(t['A']); r0 = t['tr'] * T + 20; c0 = t['tc'] * T + 20
        y0, x0, h, w = bbox(A, geo.By[r0], geo.By[r0 + n], geo.Bx[c0], geo.Bx[c0 + n], 0)
        raw = read_crop(m, y0, x0, h, w); D = dens(raw).transpose(2, 0, 1)
        G = render(geo.E, A, y0, x0, h, w)
        comp = np.stack([255 * (1 - np.nan_to_num(G[0])), 255 * (1 - np.nan_to_num(G[1])),
                         255 * (1 - np.nan_to_num(G[2]))], -1).astype(np.uint8)
        rows = [(Image.fromarray(raw), Image.fromarray(comp), 'scan RGB', 'GT as printed (engine model) C M Y')]
        for k in range(3):
            rows.append((Image.fromarray(gray(D[k], 0.0, 1.0)),
                         Image.fromarray(gray(np.nan_to_num(G[k]), 0, 1)),
                         f'density {CH[k]} (0 to 1.0)', f'GT {PL[k]} (black = toner)'))
        W_ = w * Z; H_ = h * Z
        col = Image.new('RGB', (2 * W_ + 30, 50 + len(rows) * (H_ + 34)), 'white')
        d = ImageDraw.Draw(col)
        d.text((5, 8), label, fill='black', font=f)
        for ri, (a, b, la, lb) in enumerate(rows):
            yy = 50 + ri * (H_ + 34)
            d.text((5, yy), la, fill='black', font=font(18)); d.text((W_ + 25, yy), lb, fill='black', font=font(18))
            col.paste(a.resize((W_, H_), Image.NEAREST), (0, yy + 26))
            col.paste(b.resize((W_, H_), Image.NEAREST), (W_ + 20, yy + 26))
        panels.append(col)
    out = Image.new('RGB', (sum(p.width for p in panels) + 40 * (len(panels) - 1),
                            max(p.height for p in panels)), 'white')
    x = 0
    for p in panels:
        out.paste(p, (x, 0)); x += p.width + 40
    out.save(path)


def fig_profiles(art, path, title):
    Z = 12; f = font(20); fs = font(16)
    S = (2 * R + 1) * Z
    rows = [('raw', 'iso4'), ('raw', 'iso8'), ('unmixed', 'iso8'), ('raw', 'hole8')]
    img = Image.new('RGB', (3 * (S + 30) + 140, 60 + len(rows) * (S + 40) + 260), 'white')
    d = ImageDraw.Draw(img)
    d.text((10, 10), title, fill='black', font=f)
    for ri, (nm, cn) in enumerate(rows):
        yy = 60 + ri * (S + 40)
        d.text((10, yy + S // 2), f'{nm}\n{cn}', fill='black', font=fs)
        for k in range(3):
            pr = art[PL[k]]['profiles'][nm][cn]
            a = np.array(pr['profile'])
            g = (255 * (1 - np.clip(a, 0, 1))).astype(np.uint8)
            xx = 140 + k * (S + 30)
            img.paste(Image.fromarray(g).resize((S, S), Image.NEAREST), (xx, yy + 20))
            d.text((xx, yy), f"{PL[k]}  peak {pr['peak']:.2f}  FWHM {pr['fwhm_y_px']:.1f}x{pr['fwhm_x_px']:.1f} px",
                   fill='black', font=fs)
            # grid ticks every 600-dpi dot (nominal 4 px)
    # 1D cuts through the centre (raw iso4), y and x averaged
    yy = 60 + len(rows) * (S + 40); hh = 220; ww = 3 * (S + 30) - 30
    x0 = 140
    d.rectangle([x0, yy, x0 + ww, yy + hh], outline='black')
    cols = [(0, 160, 200), (200, 0, 120), (200, 170, 0)]
    for k in range(3):
        a = np.array(art[PL[k]]['profiles']['raw']['iso4']['profile'])
        cut = 0.5 * (a[R, :] + a[:, R])
        pts = [(x0 + i * ww / (2 * R), yy + hh - 20 - (hh - 40) * float(v)) for i, v in enumerate(cut)]
        d.line(pts, fill=cols[k], width=3)
        d.text((x0 + 10, yy + 8 + 20 * k), f'{PL[k]} raw isolated dot, centre cut (y,x mean)', fill=cols[k], font=fs)
    for lvl in (0, 0.5, 1.0):
        ly = yy + hh - 20 - (hh - 40) * lvl
        d.line([(x0, ly), (x0 + 8, ly)], fill='black'); d.text((x0 - 40, ly - 8), f'{lvl:.1f}', fill='black', font=fs)
    d.text((x0, yy + hh + 5), f'-{R} px .. +{R} px; 1.0 = solid minus empty', fill='black', font=fs)
    img.save(path)


def fig_hist(pss, path, sel_name):
    f = font(18)
    W_, H_ = 600, 300
    img = Image.new('RGB', (3 * (W_ + 30) + 20, 2 * (H_ + 60) + 40), 'white')
    d = ImageDraw.Draw(img)
    d.text((10, 5), f'cell density histograms, toner (dark) vs no toner (light), {sel_name}', fill='black', font=f)
    for ri, name in enumerate(('raw', 'unmixed')):
        for k in range(3):
            if name == 'raw':
                v = np.concatenate([ps['Dc'][ps['sel']][..., k].ravel() for ps in pss])
                lo, hi = -0.05, 1.3
            else:
                v = np.concatenate([ps['U'][ps['sel']][..., k].ravel() for ps in pss])
                lo, hi = -0.6, 1.6
            b = np.concatenate([ps['G'][ps['sel']][..., k].ravel() for ps in pss])
            bins = np.linspace(lo, hi, 136)
            h0, _ = np.histogram(v[b == 0], bins); h1, _ = np.histogram(v[b == 1], bins)
            mx = max(h0.max(), h1.max())
            x0 = 20 + k * (W_ + 30); y0 = 40 + ri * (H_ + 60)
            d.rectangle([x0, y0, x0 + W_, y0 + H_], outline='black')
            bw = W_ / (len(bins) - 1)
            for hh, colr in ((h0, (150, 190, 240)), (h1, (20, 40, 120))):
                pts = [(x0 + (i + 0.5) * bw, y0 + H_ - H_ * c / mx) for i, c in enumerate(hh)]
                d.line(pts, fill=colr, width=2)
            d.text((x0 + 5, y0 + 5), f'{name} {PL[k]} ({"density " + CH[k] if name == "raw" else "unmixed"})',
                   fill='black', font=f)
            d.text((x0, y0 + H_ + 5), f'{lo}', fill='black', font=font(14))
            d.text((x0 + W_ - 30, y0 + H_ + 5), f'{hi}', fill='black', font=font(14))
    img.save(path)


def fig_map(tiles_by_page, path, orient):
    """Per page, the sampled tiles coloured by the sum of the unmixed bit errors."""
    Z = 12; f = font(18)
    pages = list(tiles_by_page)
    img = Image.new('RGB', (len(pages) * (NX // T * Z + 40) + 20, NY // T * Z + 90), 'white')
    d = ImageDraw.Draw(img)
    for pi, pg in enumerate(pages):
        x0 = 20 + pi * (NX // T * Z + 40); y0 = 40
        d.text((x0, 10), f'page {pg}, as on the scan (field turned {orient[pg]} deg)', fill='black', font=f)
        d.rectangle([x0, y0, x0 + NX // T * Z, y0 + NY // T * Z], outline='gray')
        for t in tiles_by_page[pg]:
            c = {'best10': (0, 170, 0), 'worst10': (200, 0, 0), 'typical': (90, 120, 230), 'damaged': (0, 0, 0)}.get(t['cls'], (190, 190, 190))
            # the scan shows the field turned 180 degrees: tile (0,0) at the bottom right
            if orient[pg] == 180:
                sx = x0 + (NX // T - 1 - t['tc']) * Z; sy = y0 + (NY // T - 1 - t['tr']) * Z
            else:
                sx = x0 + t['tc'] * Z; sy = y0 + t['tr'] * Z
            d.rectangle([sx + 1, sy + 1, sx + Z - 1, sy + Z - 1], fill=c)
    d.text((20, NY // T * Z + 50), 'green: best decile; blue: typical (40-60 %); red: worst decile; grey: other; black: no print (punch hole); '
           'drawn as on the scan', fill='black', font=font(15))
    img.save(path)


# ---------------------------------------------------------------- main
def tile_errors(tiles, ps, base):
    for i, t in enumerate(tiles):
        t['ber_raw'] = [float(((ps['Dc'][i][:, k] > base['raw'][PL[k]]['thr']) != ps['G'][i][:, k]).mean())
                        for k in range(3)]
        t['ber_unmixed'] = [float(((ps['U'][i][:, k] > base['unmixed'][PL[k]]['thr']) != ps['G'][i][:, k]).mean())
                            for k in range(3)]


def reg_summary(tiles):
    py_ = np.array([t['pitch_y'] for t in tiles]); px_ = np.array([t['pitch_x'] for t in tiles])
    trr = np.array([t['tr'] for t in tiles], float); tcc = np.array([t['tc'] for t in tiles], float)
    Xd = np.c_[np.ones_like(trr), trr, tcc]
    fy, *_ = np.linalg.lstsq(Xd, py_, rcond=None); fx, *_ = np.linalg.lstsq(Xd, px_, rcond=None)
    sdy = np.stack([t['strip_dy'] for t in tiles]); sdx = np.stack([t['strip_dx'] for t in tiles])
    out = {
        'pitch_y': {'mean': float(py_.mean()), 'sd': float(py_.std()), 'min': float(py_.min()), 'max': float(py_.max()),
                    'trend_per_tile_row': float(fy[1]), 'trend_per_tile_col': float(fy[2])},
        'pitch_x': {'mean': float(px_.mean()), 'sd': float(px_.std()), 'min': float(px_.min()), 'max': float(px_.max()),
                    'trend_per_tile_row': float(fx[1]), 'trend_per_tile_col': float(fx[2])},
        'rot_mrad': {'mean': float(np.mean([t['rot_mrad'] for t in tiles])), 'sd': float(np.std([t['rot_mrad'] for t in tiles]))},
        'shear_mrad': {'mean': float(np.mean([t['shear_mrad'] for t in tiles])), 'sd': float(np.std([t['shear_mrad'] for t in tiles]))},
        'block_res_rms_px': {'median': float(np.median([t['res_rms'] for t in tiles])), 'max': float(np.max([t['res_rms'] for t in tiles]))},
        'strip_offset_rms_px': {'rows_y': float(np.sqrt((sdy ** 2).mean())), 'cols_x': float(np.sqrt((sdx ** 2).mean())),
                                'rows_y_max': float(np.abs(sdy).max()), 'cols_x_max': float(np.abs(sdx).max())},
    }
    if 'score' in tiles[0]:
        out['score_mean'] = {'mean': float(np.mean([t['score_mean'] for t in tiles])),
                             'min': float(np.min([t['score_mean'] for t in tiles])),
                             'max': float(np.max([t['score_mean'] for t in tiles]))}
        out['score_per_channel_mean'] = {CH[k]: float(np.mean([t['score'][k] for t in tiles])) for k in range(3)}
        out['plane_offset_px_yx_mean'] = {PL[k]: np.mean([t['plane_off'][k] for t in tiles], 0).round(3).tolist() for k in range(3)}
        out['plane_offset_px_yx_sd'] = {PL[k]: np.std([t['plane_off'][k] for t in tiles], 0).round(3).tolist() for k in range(3)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--step', type=int, default=3, help='tile grid step')
    ap.add_argument('--files', default='1,4,7', help='scan file numbers pN')
    a = ap.parse_args()
    want = [int(x) for x in a.files.split(',')]
    t0 = time.time()
    rows = list(range(0, NY // T, a.step)); cols = list(range(0, NX // T, a.step))
    if rows[-1] != NY // T - 1: rows.append(NY // T - 1)
    if cols[-1] != NX // T - 1: cols.append(NX // T - 1)
    gts = {pg: gt_cells(pg) for pg in range(7)}
    results = {'conventions': {
        'density': '-log10((v + 0.5) / 255.5) per scan channel, v uint8',
        'channels': 'C from R, M from G, Y from B',
        'cell_sample': 'mean of per-pixel density over the 3 x 3 scan pixels nearest the cell centre',
        'geometry_cell': 'uniform cell lattice, one local affine per tile (4 x 4 blocks of 16 x 16 cells)',
        'geometry_engine': 'ground truth resampled by nearest neighbour onto a uniform 600-dpi engine grid, '
                           'cell row i on engine dots [B(i), B(i+1)), B(i) = ceil(2 f i + psi), f and psi '
                           'fitted per page and axis to 1-cell strip offsets; then one local affine per tile '
                           '(engine dots -> px)',
        'unmixing': '3 inputs (D_R, D_G, D_B) + offset -> 3 outputs (C, M, Y bits), least squares, '
                    'fitted per page on all other sampled tiles (leave-one-tile-out)',
        'threshold': 'one threshold per channel per page and tile subset, chosen to minimise the pooled error',
        'tile_grid': f'tile rows {rows}, tile cols {cols}',
        'profile': f'bilinear at 1 px steps, +-{R} px about the cell centre, cells printed 2 x 2 dots only; '
                   'net = class mean minus empty-neighbourhood mean, divided by (solid - empty) at the centre',
        'tile_classes': 'by the sum of the three unmixed bit errors under the engine geometry: best10 = best '
                        'decile (stand-in for full recognition), typical = 40th..60th percentile, worst10 = worst decile',
    }, 'pages': {}}
    allps = {}; tiles_by_page = {}; failed = []; orient = {}
    csv = ['file,page,tile_row,tile_col,class,score_mean,score_R,score_G,score_B,'
           'px_per_dot_y,px_per_dot_x,rot_mrad,res_rms_px,'
           'ber_raw_C,ber_raw_M,ber_raw_Y,ber_unmix_C,ber_unmix_M,ber_unmix_Y,ber_unmix_sum_cellgeometry']
    for fileno, page in [fp for fp in FILES if fp[0] in want]:
        m = tifffile.memmap(SCANS / f'stage5-cmy8-2400-p{fileno}.tiff')
        gt = gts[page]
        A0, z = page_lock(m, gts, page)
        A = page_affine(m, gt, A0)
        print(f'p{fileno}: lock {z}', flush=True)
        cls = classes_of(gt); orient[page] = z['orientation_deg']
        # pass A: uniform cell lattice
        gc = Geo(gt, np.arange(NY + 1), np.arange(NX + 1))
        tA = []
        for tr in rows:
            for tc in cols:
                try:
                    tA.append(process_tile(m, gc, cls, A, tr, tc))
                except Exception as ex_:                      # a tile the lock lost: listed, not used
                    failed.append([fileno, tr, tc, repr(ex_)[:120]])
        print(f'p{fileno}: pass A {len(tA)} tiles, {time.time() - t0:.0f} s', flush=True)
        idy = np.stack([t['tr'] * T + np.arange(T) for t in tA]); idx = np.stack([t['tc'] * T + np.arange(T) for t in tA])
        ey = fit_engine(np.nan_to_num(np.stack([t['strip_dy'] for t in tA])), idy)
        ex = fit_engine(np.nan_to_num(np.stack([t['strip_dx'] for t in tA])), idx)
        print(f'p{fileno}: engine fit y {ey}\n            x {ex}', flush=True)
        # the geometry used: per sampled band, the 1-dot rows (columns) fitted to the
        # band's median strip offsets; elsewhere 2 dots (only tile margins touch those)
        hy = np.full(NY, 2, np.int64); hx = np.full(NX, 2, np.int64)
        trs = np.array([t['tr'] for t in tA]); tcs = np.array([t['tc'] for t in tA])
        band_fit = {'rows': [], 'cols': []}
        for ax, key, hh, ids in ((0, 'strip_dy', hy, trs), (1, 'strip_dx', hx, tcs)):
            for b in sorted(set(ids.tolist())):
                d = np.nan_to_num(np.nanmedian(np.stack([t[key] for t, i in zip(tA, ids) if i == b]), 0))
                h_, sse = fit_drops(d, Q=4.0 * np.sign(A[ax, ax]))      # 4 px a dot, sign by orientation
                hh[b * T:(b + 1) * T] = h_
                band_fit['rows' if ax == 0 else 'cols'].append(
                    {'band': b, 'one_dot': (np.where(h_ == 1)[0] + b * T).tolist(), 'rms_px': float(np.sqrt(sse / T))})
        By = np.r_[0, np.cumsum(hy)]; Bx = np.r_[0, np.cumsum(hx)]
        ge = Geo(gt, By, Bx)
        print(f'p{fileno}: one-dot rows {sum(len(b["one_dot"]) for b in band_fit["rows"])} in '
              f'{len(band_fit["rows"])} bands, cols {sum(len(b["one_dot"]) for b in band_fit["cols"])} in {len(band_fit["cols"])}', flush=True)
        # pass B: engine geometry, started from pass A's tile affines
        tB = []
        for t in tA:
            Ac = np.array(t['A']); L = Ac[:, :2]
            r0, c0 = t['tr'] * T, t['tc'] * T                      # match the tile's first cell corner
            Le = L / 2.0
            Ae = np.c_[Le, Ac[:, 2] + L @ np.array([r0, c0]) - Le @ np.array([By[r0], Bx[c0]])]
            try:
                tB.append(process_tile(m, ge, cls, Ae, t['tr'], t['tc']))
            except Exception as ex_:
                failed.append([fileno, t['tr'], t['tc'], 'pass B ' + repr(ex_)[:120]])
                tB.append(None)
        keep_ = [i for i, t in enumerate(tB) if t is not None]
        tA = [tA[i] for i in keep_]; tB = [tB[i] for i in keep_]
        print(f'p{fileno}: pass B, {time.time() - t0:.0f} s', flush=True)
        # tiles where the sheet carries no print (punch holes): registration score < 0.3
        dmg = [t['score_mean'] < 0.3 for t in tB]
        tA_all, tB_all = tA, tB
        for ta, tb, dd in zip(tA_all, tB_all, dmg):
            if dd:
                tb['cls'] = 'damaged'
                for t in (ta, tb):
                    t['ber_raw'] = t['ber_unmixed'] = None
        tA = [t for t, dd in zip(tA_all, dmg) if not dd]; tB = [t for t, dd in zip(tB_all, dmg) if not dd]
        psA = page_stats(tA, gt); baseA = subset_stats(psA, np.ones(len(tA), bool)); tile_errors(tA, psA, baseA)
        ps = page_stats(tB, gt); allsel = np.ones(len(tB), bool); base = subset_stats(ps, allsel); tile_errors(tB, ps, base)
        tot = np.array([sum(t['ber_unmixed']) for t in tB])
        full = np.array([max(t['ber_unmixed']) <= 2 / (T * T) for t in tB])
        order = np.argsort(tot); med = order[len(order) // 2]; worst = order[-1]
        best10 = tot <= np.quantile(tot, 0.1); worst10 = tot >= np.quantile(tot, 0.9)
        typical = (tot >= np.quantile(tot, 0.4)) & (tot <= np.quantile(tot, 0.6))
        for i, t in enumerate(tB):
            t['cls'] = 'best10' if best10[i] else ('worst10' if worst10[i] else ('typical' if typical[i] else 'other'))
        sets = {'best10': best10, 'typical': typical, 'worst10': worst10, 'all': allsel}
        if full.any():
            sets['full'] = full
        pr = {'file': f'stage5-cmy8-2400-p{fileno}.tiff', 'page': page,
              'lock_vs_gt_pages': z, 'page_affine_cells_to_px': A.tolist(),
              'global_periodic_fit_y': ey, 'global_periodic_fit_x': ex,
              'band_drop_fit': band_fit,
              'one_dot_fraction_in_sampled_bands': {
                  'rows': float(np.mean([len(b['one_dot']) for b in band_fit['rows']]) / T),
                  'cols': float(np.mean([len(b['one_dot']) for b in band_fit['cols']]) / T)},
              'one_dot_spacing_cells': {
                  'rows_within_bands': [int(x) for b in band_fit['rows'] for x in np.diff(b['one_dot'])],
                  'cols_within_bands': [int(x) for b in band_fit['cols'] for x in np.diff(b['one_dot'])]},
              'tiles_sampled': len(tB), 'tiles_full_le2cells_each_plane': int(full.sum()),
              'crosstalk_K': {'rows': 'scan density channel R, G, B', 'cols': 'toner C, M, Y, then paper offset',
                              'K': ps['K'].T.round(4).tolist()},
              'unmix_W_page': {'rows': 'D_R, D_G, D_B, 1', 'cols': 'C, M, Y', 'W': ps['Wpage'].round(4).tolist()},
              'registration_cell_geometry': reg_summary(tA),
              'registration_engine_geometry': reg_summary(tB),
              'all_tiles_cell_geometry': {n: {k: {'dprime': v['dprime'], 'ber': v['ber']} for k, v in baseA[n].items()}
                                          for n in ('raw', 'unmixed')},
              }
        pr['all_tiles_cell_geometry']['states_error'] = baseA['states']['error']
        pr['subsets'] = {}
        for sn, sel in sets.items():
            st = subset_stats(ps, sel)
            st['articulation'] = articulation(ps, tB, sel, cls, ge, 2)
            pr['subsets'][sn] = st
        artA = articulation(psA, tA, np.ones(len(tA), bool), cls, gc, 1)
        pr['all_tiles_cell_geometry']['articulation_levels'] = {
            PL[k]: {n: {q: artA[PL[k]][n][q] for q in ('iso4_peak_frac', 'iso4_missing', 'hole8_fill_frac', 'hole8_filled')}
                    for n in ('raw', 'unmixed')} for k in range(3)}
        pr['picks'] = {'best': [int(tB[order[0]]['tr']), int(tB[order[0]]['tc'])],
                       'median': [int(tB[med]['tr']), int(tB[med]['tc'])],
                       'worst': [int(tB[worst]['tr']), int(tB[worst]['tc'])]}
        pr['damaged_tiles'] = [[t['tr'], t['tc'], round(t['score_mean'], 3)] for t, dd in zip(tB_all, dmg) if dd]
        pr['tiles'] = []
        fmt = lambda v, n: '' if v is None else round(v, n)
        for t, ta in zip(tB_all, tA_all):
            d = {k: t[k] for k in ('tr', 'tc', 'cls', 'score', 'score_mean', 'pitch_y', 'pitch_x', 'rot_mrad',
                                   'shear_mrad', 'res_rms', 'res_max', 'blocks', 'plane_off', 'ber_raw', 'ber_unmixed')}
            d['ber_unmixed_cell_geometry'] = ta['ber_unmixed']; d['ber_raw_cell_geometry'] = ta['ber_raw']
            pr['tiles'].append(d)
            csv.append(','.join(str(x) for x in [fileno, page, t['tr'], t['tc'], t['cls'], round(t['score_mean'], 4)]
                                + [round(s, 4) for s in t['score']]
                                + [round(t['pitch_y'], 4), round(t['pitch_x'], 4), round(t['rot_mrad'], 3), round(t['res_rms'], 3)]
                                + ([round(e, 5) for e in t['ber_raw'] + t['ber_unmixed']] + [round(sum(ta['ber_unmixed']), 5)]
                                   if t['ber_raw'] is not None else [''] * 7)))
        results['pages'][f'p{fileno}'] = pr
        tiles_by_page[page] = tB_all
        ps['sel'] = best10
        allps[fileno] = ps
        if fileno == 1:
            fig_tiles(m, ge, [(f'p1 best tile r{tB[order[0]]["tr"]} c{tB[order[0]]["tc"]} '
                               f'(unmixed errors {sum(tB[order[0]]["ber_unmixed"]) * 4096:.0f} of 12288 bits)', tB[order[0]]),
                              (f'p1 worst tile r{tB[worst]["tr"]} c{tB[worst]["tc"]} '
                               f'(unmixed errors {sum(tB[worst]["ber_unmixed"]) * 4096:.0f} of 12288 bits)', tB[worst])],
                      OUT / 'fig_tiles_p1_best_worst.png')
        fig_profiles(pr['subsets']['best10']['articulation'], OUT / f'fig_profiles_p{fileno}.png',
                     f'p{fileno}: mean net profiles, best-decile tiles, 2 x 2-dot cells; 1 = solid minus empty; 1 px = 1/2400 in')
        del ps['Rc'], psA
        for t in tA + tB:
            for k in ('Dc', 'Rc', 'prof'):
                t.pop(k, None)
        np.savez_compressed(pathlib.Path('<tmp>/machine-4-run/work') / f'strips_p{fileno}.npz',
                            dyA=np.stack([t['strip_dy'] for t in tA]), dxA=np.stack([t['strip_dx'] for t in tA]),
                            dyB=np.stack([t['strip_dy'] for t in tB]), dxB=np.stack([t['strip_dx'] for t in tB]),
                            tr=[t['tr'] for t in tA], tc=[t['tc'] for t in tA])
    fig_hist(list(allps.values()), OUT / 'fig_histograms.png', 'best-decile tiles of the pages run')
    fig_map(tiles_by_page, OUT / 'fig_tile_map.png', orient)
    results['failed_tiles'] = failed
    (OUT / 'tiles.csv').write_text('\n'.join(csv) + '\n')
    results['runtime_s'] = time.time() - t0
    (OUT / 'results.json').write_text(json.dumps(results, indent=1))
    print(f'done in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
