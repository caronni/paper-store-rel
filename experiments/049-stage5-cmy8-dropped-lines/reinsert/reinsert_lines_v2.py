"""Re-insert the 600-dpi dot lines the printer dropped, on a flatbed scan of a
stage-5 sheet, by whole-pixel copies (no interpolation).  Version 2.

Source: scratch/typed-11-11/dots-2400/reinsert/reinsert_lines.py (v1), copied and changed;
v1 itself is untouched.  What v2 changes against v1 (README-v2.txt has the why):
  - two line families on the column axis: PRINTER lines (one fixed cell index over the
    whole page) and SCANNER joints (straight vertical lines at fixed scan x, on a regular
    lattice, each with its own measured loss); the row axis is checked for anything at
    a fixed scan y (reported, never inserted);
  - the warp orders the lines by their position in each output row (column) before the
    cumulative insertion is assigned, so crossing lines get the right offsets; every
    line has its own integer width (printer lines: round(n w) after n of them; joints:
    their own width);
  - every px threshold and the start pitch scale with the scan's resolution (TIFF tags,
    --dpi overrides): 2400 and 1200 dpi;
  - check reports the residual step at the joints apart from the printer lines, the
    width and centre of the former thinned cells, and the cell error on joint cells.

Run from the project root:
    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines_v2.py \
        --scan SCAN.tiff --gt PAGE_gt.npy --out OUT.tiff [--lines LINES.json] [--workers N]
        [--crop y0,x0,h,w] [--shift-lines-cells K] [--step detect|apply|check]
        [--tiles-cache TILES.npz] [--dpi D] [--joint-width W] [--no-joints]

Without --step the three steps run in order: detect, apply, check.

detect  registers the ground truth on the scan (page lock, page affine, then one
        local affine per 64 x 64-cell tile) and measures, per tile, the scan
        position of every cell row and column (a one-row / one-column template
        matched against the scan); --tiles-cache keeps these (v1's caches load).
        Rows: v1's decoder unchanged (each band of tiles by a two-state Viterbi over
        the centre gaps, thinned cells linked into lines).  Columns, in two passes:
        pass 1 is v1's per-band decoder; the thinned cells it finds at one index in
        at least half the bands are printer candidates, the rest are clustered by
        scan x; clusters on a regular lattice are scanner joints.  Each joint gets
        its loss per band (a step fit with the printer lines of the band in the
        model) and its x from the shape every cell centre near it must have (a cell
        whose span holds the joint shows only its surviving ink).  Pass 2 takes the
        joints out of the cell centres and runs v1's decoder again: what it finds
        are the printer lines, located in every band and carried back to scan px.
        Writes LINES.json (rows, cols = printer lines; joints; the checks).
apply   a separable warp: rows first, then columns on that result.  At every line
        the px just before it are repeated (its width in px); in each output row
        (column) the lines are taken in the order of their position there.  Output
        larger than the scan by the inserted px.  Uncompressed RGB uint8 TIFF with the
        source's resolution tags, chunked pread / pwrite.  --crop writes only that
        output rectangle; --no-joints inserts nothing at the joints; --joint-width
        overrides every joint's width.  A sidecar OUT.tiff.json records the crop
        origin, the shift and the sizes.  A v1 LINES.json is accepted (every line a
        printer line, no joints).
check   on OUT (or its crop) and on the untouched scan over the same cells, with
        the ground truth on a UNIFORM lattice of 2 x 2 dots a cell: the cell pitch
        per axis, the residual of row and column positions against one local
        affine per tile, the step left at the printer lines and, apart, at the
        joints, the width and centre of the former thinned cells, and the raw
        single-threshold cell error per toner.

Coordinates: scan px (y, x), integer = pixel centre.  An affine A (2 x 3) maps
cell coordinates (row, col) at cell EDGES (cell (i, j) spans [i, i+1) x [j, j+1))
to scan px: (y, x) = A[:, :2] @ (i, j) + A[:, 2].  Density D = -log10((v + .5) /
255.5) per channel; R stands for cyan, G for magenta, B for yellow.

Functions copied (some trimmed) from the earlier lab scripts are marked with
their source: channels = scratch/typed-11-11/dots-2400/channels/toner_channels.py,
verify = scratch/typed-11-11/dots-2400/verify/vlib.py and edges.py.  Nothing is
imported from them (nor from v1).
"""
import argparse, json, os, pathlib, sys, time, warnings
import multiprocessing as mp
import numpy as np
import tifffile

T = 64                    # tile size, cells
PITCH0_2400 = 7.844       # px a cell on a 97.9 % print scanned at 2400 dpi (start value)
STRIP_NCC_MIN = 0.12      # a strip whose normalised peak is below this is not used
TILE_SCORE_MIN = 0.30     # a tile whose mean correlation is below this is poor (no print, punch hole)
KWIN = 12                 # cells on each side of a line used to locate it
JOINT_SPACING_2400 = 1728.6   # the scanner's sensor-segment spacing at 2400 dpi: a SEARCH PRIOR only (+-5 %)

# The printer's dropped lines on page 7 (v1, lines-p7.json): the same cell indices on every page.
EXPECTED_ROWS = [23, 46, 70, 93, 117, 140, 164, 187, 211, 242, 266, 289, 313, 336, 360, 383, 407, 430, 454,
                 477, 500, 524, 547, 571, 594, 618, 641, 665, 682, 705, 729, 752, 776, 799, 823, 846, 870, 893,
                 923, 947, 970, 994, 1017, 1041, 1064, 1088, 1111, 1135, 1158, 1181, 1205, 1228, 1252, 1275,
                 1299, 1322, 1346, 1364, 1388, 1411, 1435, 1458, 1482, 1505, 1529, 1552, 1576, 1604, 1628,
                 1651, 1675, 1698, 1722, 1745, 1769, 1792, 1816, 1839, 1862, 1886, 1909, 1933, 1956, 1980,
                 2003, 2027, 2047, 2070, 2094, 2117, 2141, 2164, 2188, 2211, 2235, 2258, 2274, 2298, 2321,
                 2345, 2368, 2392, 2415, 2439, 2462, 2486, 2520, 2544, 2567, 2590, 2614, 2637, 2661, 2684,
                 2708, 2729, 2753, 2776, 2800, 2823, 2847, 2870, 2894, 2917, 2941, 2957, 2980, 3004, 3027,
                 3051, 3074, 3098, 3121, 3145, 3168, 3201, 3225, 3248, 3271, 3295, 3318]
EXPECTED_COLS = [16, 40, 63, 87, 110, 134, 157, 181, 204, 228, 251, 275, 298, 322, 345, 368, 392, 415, 439,
                 462, 486, 509, 533, 556, 580, 603, 627, 650, 674, 697, 721, 744, 768, 791, 815, 838, 862, 885,
                 909, 932, 956, 979, 1003, 1026, 1049, 1073, 1096, 1120, 1143, 1167, 1190, 1214, 1237, 1261,
                 1284, 1308, 1331, 1355, 1378, 1402, 1425, 1449, 1472, 1496, 1519, 1543, 1566, 1590, 1613,
                 1637, 1660, 1684, 1707, 1731, 1754, 1777, 1801, 1824, 1848, 1871, 1895, 1918, 1942, 1965,
                 1989, 2012, 2036, 2059, 2083, 2106, 2130, 2153, 2177, 2200, 2224, 2247, 2271, 2294]

# ------------------------------------------------------------------ resolution
_S = {'s': 1.0}           # the scan's px per px at 2400 dpi (dpi / 2400); set in every process


def set_dpi(dpi):
    _S['s'] = float(dpi) / 2400.0


def fpx(v):
    """A px quantity given at 2400 dpi, at the scan's resolution."""
    return v * _S['s']


def ipx(v, lo=1):
    """An integer px quantity given at 2400 dpi, at the scan's resolution (at least lo)."""
    return max(lo, int(round(v * _S['s'])))


def pitch0():
    return PITCH0_2400 * _S['s']


def scan_dpi(path, override=None):
    if override:
        return float(override)
    with tifffile.TiffFile(path) as tf:
        pg = tf.pages[0]
        if 'XResolution' not in pg.tags:
            raise SystemExit(f'{path}: no resolution tag; give --dpi')
        xr = pg.tags['XResolution'].value; yr = pg.tags['YResolution'].value
        ru = pg.tags['ResolutionUnit'].value if 'ResolutionUnit' in pg.tags else 2
    d = xr[0] / xr[1]
    if abs(d - yr[0] / yr[1]) > 1e-6:
        raise SystemExit(f'{path}: x and y resolution differ ({d}, {yr[0] / yr[1]}); give --dpi')
    if int(ru) == 3:
        d *= 2.54
    return float(d)


# ------------------------------------------------------------------ basics
def gt_cells(path):
    """channels: gt_cells.  Packed bits [3, 2 NY, NX/4] -> cells [3, NY, NX], 1 = toner."""
    p = np.load(path)
    d = np.unpackbits(p, axis=2, bitorder='big')
    c = d[:, ::2, ::2]
    assert (d[:, 1::2, ::2] == c).all() and (d[:, ::2, 1::2] == c).all() \
        and (d[:, 1::2, 1::2] == c).all(), 'cells are not 2 x 2 dots'
    return np.ascontiguousarray(c)


def dens(v):
    """channels: dens."""
    return -np.log10((v.astype(np.float32) + 0.5) / 255.5)


def read_crop(m, y0, x0, h, w):
    """channels: read_crop.  White outside the image."""
    H, W = m.shape[:2]
    out = np.full((h, w, 3), 255, np.uint8)
    ya, xa = max(y0, 0), max(x0, 0); yb, xb = min(y0 + h, H), min(x0 + w, W)
    if yb > ya and xb > xa:
        out[ya - y0:yb - y0, xa - x0:xb - x0] = m[ya:yb, xa:xb]
    return out


class Img:
    """An uncompressed contiguous RGB uint8 TIFF read (and written) by explicit file reads
    (pread / pwrite) at its data offset, so that no process maps the whole image: a process
    holds only the rows it asked for.  m[ya:yb, xa:xb] returns those px; m.write_rows(y, rows)
    writes."""
    def __init__(self, path, write=False):
        with tifffile.TiffFile(path) as tf:
            pg = tf.pages[0]
            if pg.compression != 1 or pg.dtype != np.uint8 or pg.samplesperpixel != 3 or not pg.is_contiguous \
                    or pg.planarconfig != 1:
                raise SystemExit(f'{path}: not an uncompressed contiguous RGB uint8 TIFF')
            self.shape = tuple(pg.shape)
            self.off = int(pg.dataoffsets[0])
        self.path = str(path)
        self.fd = os.open(self.path, os.O_RDWR if write else os.O_RDONLY)
        self.row = self.shape[1] * 3

    def __getitem__(self, key):
        ys, xs = key
        ya, yb, _ = ys.indices(self.shape[0]); xa, xb, _ = xs.indices(self.shape[1])
        h, w = max(yb - ya, 0), max(xb - xa, 0)
        if w == self.shape[1]:
            buf = os.pread(self.fd, h * self.row, self.off + ya * self.row)
            return np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        out = np.empty((h, w, 3), np.uint8)
        for i in range(h):
            buf = os.pread(self.fd, w * 3, self.off + (ya + i) * self.row + xa * 3)
            out[i] = np.frombuffer(buf, np.uint8).reshape(w, 3)
        return out

    def write_rows(self, y, rows):
        rows = np.ascontiguousarray(rows, np.uint8)
        assert rows.shape[1:] == (self.shape[1], 3)
        os.pwrite(self.fd, rows.tobytes(), self.off + y * self.row)


def render(gt, A, y0, x0, h, w, ylim=None, xlim=None):
    """channels: render.  Ground truth [3, h, w] on the px grid (nearest cell), NaN off
    the field and outside the row range ylim / column range xlim."""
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
    """channels: xcorr.  c[d] = sum_p S[p + d] M[p] (circular)."""
    F = np.fft.rfft2(S) * np.conj(np.fft.rfft2(M))
    return np.fft.irfft2(F, s=S.shape)


def peak_sub(c, lim):
    """channels: peak_sub.  Argmax within +-lim, parabolic sub-pixel."""
    cc = np.roll(np.roll(c, lim, 0), lim, 1)[:2 * lim + 1, :2 * lim + 1]
    i, j = np.unravel_index(np.argmax(cc), cc.shape)
    def par(a, b, d):
        den = a - 2 * b + d
        return 0.0 if den >= 0 else 0.5 * (a - d) / den
    dy = par(cc[i - 1, j], cc[i, j], cc[i + 1, j]) if 0 < i < 2 * lim else 0.0
    dx = par(cc[i, j - 1], cc[i, j], cc[i, j + 1]) if 0 < j < 2 * lim else 0.0
    return np.array([i - lim + dy, j - lim + dx]), float(cc[i, j])


def ncc_stack(S, M, win=None):
    """channels: ncc_stack.  Mean over channels of normalised circular correlations."""
    tot = 0
    for k in range(3):
        s = S[k] - S[k].mean()
        mm = M[k] - np.nanmean(M[k]); mm = np.nan_to_num(mm)
        if win is not None:
            s = s * win; mm = mm * win
        den = np.sqrt((s ** 2).sum() * (mm ** 2).sum()) + 1e-12
        tot = tot + xcorr(s, mm) / den
    return tot / 3


def hann2(h, w):
    """channels: hann2."""
    return np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)


def bbox(A, r0, r1, c0, c1, mg):
    """channels: bbox.  Integer px box (y0, x0, h, w) of cells [r0, r1) x [c0, c1) plus mg."""
    pts = np.array([[r0, c0], [r0, c1], [r1, c0], [r1, c1]], float)
    p = pts @ A[:, :2].T + A[:, 2]
    y0 = int(np.floor(p[:, 0].min())) - mg; y1 = int(np.ceil(p[:, 0].max())) + mg
    x0 = int(np.floor(p[:, 1].min())) - mg; x1 = int(np.ceil(p[:, 1].max())) + mg
    return y0, x0, y1 - y0, x1 - x0


def fit_affine(cells, pix):
    """channels: fit_affine."""
    X = np.c_[cells, np.ones(len(cells))]
    M, *_ = np.linalg.lstsq(X, pix, rcond=None)
    return M.T, pix - X @ M


def lin_terms(A):
    """channels: lin_terms.  Pitch y, x (px a cell), rotation and shear (mrad)."""
    L = A[:, :2]
    py = float(np.hypot(L[0, 0], L[1, 0])); px = float(np.hypot(L[0, 1], L[1, 1]))
    Mm = L * np.sign(L[0, 0])
    rot = float(np.arctan2(Mm[1, 0] - Mm[0, 1], Mm[0, 0] + Mm[1, 1]))
    ay = np.arctan2(Mm[1, 0], Mm[0, 0]); ax = np.arctan2(-Mm[0, 1], Mm[1, 1])
    return py, px, rot * 1e3, float(ax - ay) * 1e3


def best_thr(v, b):
    """channels: best_thr.  Best single threshold (toner = above) and its error rate."""
    o = np.argsort(v, kind='stable'); vs = v[o]; bs = b[o].astype(np.int64)
    n = len(v); n1 = bs.sum()
    ones_below = np.r_[0, np.cumsum(bs)]
    zeros_above = (n - n1) - (np.arange(n + 1) - ones_below)
    err = ones_below + zeros_above
    i = int(np.argmin(err))
    thr = vs[0] - 1 if i == 0 else (vs[-1] + 1 if i == n else 0.5 * (vs[i - 1] + vs[i]))
    return float(thr), float(err[i] / n)


def rnd(x):
    """Round half up (deterministic, the same in every step)."""
    return np.floor(np.asarray(x, np.float64) + 0.5).astype(np.int64)


# ------------------------------------------------------------------ page lock
def page_lock(m, gt):
    """channels: page_lock, for one ground-truth page.  A 96 x 96-cell template from the
    field centre in the 8 orientations against a 2048 px crop at the scan centre; z = peak
    over the correlation's sd.  Orientations 0 and 180 deg are supported."""
    NY, NX = gt.shape[1:]
    H = 2048; n = 96
    P0 = pitch0()
    cy, cx = NY // 2, NX // 2
    y0, x0 = m.shape[0] // 2 - H // 2, m.shape[1] // 2 - H // 2
    S = dens(read_crop(m, y0, x0, H, H)).transpose(2, 0, 1)
    sz = int(n * P0); uu = (np.arange(sz) / P0).astype(int); a = H // 2 - sz // 2
    def corr(o):
        t = np.rot90(gt[:, cy - n // 2:cy + n // 2, cx - n // 2:cx + n // 2], o % 4, axes=(1, 2))
        if o >= 4:
            t = t[:, :, ::-1]
        Mc = np.full((3, H, H), np.nan, np.float32); Mc[:, a:a + sz, a:a + sz] = t[:, uu][:, :, uu]
        c = ncc_stack(S, Mc)
        i = np.unravel_index(np.argmax(c), c.shape)
        return float((c.max() - c.mean()) / c.std()), [(i[0] + H // 2) % H - H // 2, (i[1] + H // 2) % H - H // 2]
    zo = [corr(o) for o in range(8)]
    o = int(np.argmax([z for z, _ in zo]))
    if o not in (0, 2):
        raise SystemExit(f'page lock: orientation {o} (a 90 deg turn or a mirror) is not supported')
    sh = zo[o][1]
    if o == 2:
        A = np.array([[-P0, 0, y0 + a + sh[0] + (cy + n // 2) * P0],
                      [0, -P0, x0 + a + sh[1] + (cx + n // 2) * P0]])
    else:
        A = np.array([[P0, 0, y0 + a + sh[0] - (cy - n // 2) * P0],
                      [0, P0, x0 + a + sh[1] - (cx - n // 2) * P0]])
    return A, {'orientation_deg': 90 * o, 'z_by_orientation': [round(v, 1) for v, _ in zo]}


def region_shift(m, gt, A, r0, c0, n, mg):
    """channels: region_shift."""
    y0, x0, h, w = bbox(A, r0, r0 + n, c0, c0 + n, mg)
    S = dens(read_crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    M = render(gt, A, y0, x0, h, w)
    return peak_sub(ncc_stack(S, M), mg - 2)


def page_affine(m, gt, A):
    """channels: page_affine.  The centre lock grown outwards over 96-cell regions on a
    7 x 7 grid, nearest the centre first; regions with peak < 0.1 skipped."""
    NY, NX = gt.shape[1:]
    n = 96
    ys = np.linspace(8, NY - n - 8, 7).astype(int); xs = np.linspace(8, NX - n - 8, 7).astype(int)
    regs = sorted([(r, c) for r in ys for c in xs],
                  key=lambda rc: np.hypot((rc[0] + n / 2 - NY / 2) / NY, (rc[1] + n / 2 - NX / 2) / NX))
    cells, pix = [], []
    for r0, c0 in regs:
        sh, pk = region_shift(m, gt, A, r0, c0, n, ipx(100, 24))
        if pk < 0.1:
            continue
        A2 = A.copy(); A2[:, 2] += sh
        sh2, pk = region_shift(m, gt, A2, r0, c0, n, ipx(16, 8))
        cc = np.array([r0 + n / 2, c0 + n / 2])
        cells.append(cc); pix.append(A2[:, :2] @ cc + A2[:, 2] + sh2)
        C_, P_ = np.array(cells), np.array(pix)
        if len(cells) >= 4 and np.ptp(C_[:, 0]) > 0 and np.ptp(C_[:, 1]) > 0:
            A, _ = fit_affine(C_, P_)
        elif len(cells) >= 2:
            M_ = np.zeros((2 * len(C_), 4)); M_[0::2] = np.c_[C_[:, 0], -C_[:, 1], np.ones(len(C_)), np.zeros(len(C_))]
            M_[1::2] = np.c_[C_[:, 1], C_[:, 0], np.zeros(len(C_)), np.ones(len(C_))]
            q, *_ = np.linalg.lstsq(M_, P_.ravel(), rcond=None)
            A = np.array([[q[0], -q[1], q[2]], [q[1], q[0], q[3]]])
    A, res = fit_affine(np.array(cells), np.array(pix))
    return A, float(np.sqrt((res ** 2).sum(1).mean())), len(cells)


# ------------------------------------------------------------------ one tile
def sample_win():
    """Side of the square of px averaged for a cell sample: 3 at 2400 dpi (v1), 2 at 1200."""
    return max(1, int(round(3 * _S['s'] + 1e-9))) if _S['s'] >= 0.75 else 2


def lock_tile(m, oy, ox, gt, A0, r0, c0, nr=T, nc=T, samples=False):
    """Lock cells [r0, r0+nr) x [c0, c0+nc) of image m (whose px (0, 0) is at global
    px (oy, ox)); after channels: process_tile (cell geometry, full=False), with the
    strip peaks normalised.  Returns the tile affine (global px), its block residual,
    its score, and per cell row (column) the strip offset along y (x) from the affine,
    in px, with the strip's normalised peak.  With samples: the per-plane offsets and
    the cell samples (n x n px mean of channel k at plane k's centre, n = sample_win())."""
    NY, NX = gt.shape[1:]
    A0 = np.asarray(A0, float)
    MG = ipx(40, 16)
    y0, x0, h, w = bbox(A0, max(r0 - 2, 0), min(r0 + nr + 2, NY), max(c0 - 2, 0), min(c0 + nc + 2, NX), MG)
    raw = read_crop(m, y0 - oy, x0 - ox, h, w)
    D = dens(raw).transpose(2, 0, 1)
    A = A0.copy()
    Mo = render(gt, A, y0, x0, h, w)
    sh, _ = peak_sub(ncc_stack(D, Mo), MG - 4)
    A[:, 2] += sh
    nb = 4; bsr, bsc = nr // nb, nc // nb
    res_rms = np.nan
    for it in range(6):
        Mo = render(gt, A, y0, x0, h, w)
        cells, pix, pks = [], [], []
        for bi in range(nb):
            for bj in range(nb):
                rb, cb = r0 + bi * bsr, c0 + bj * bsc
                by, bx, bh, bw = bbox(A, rb, rb + bsr, cb, cb + bsc, ipx(8, 4))
                sy, sx = by - y0, bx - x0
                S = D[:, sy:sy + bh, sx:sx + bw]; Mm = Mo[:, sy:sy + bh, sx:sx + bw]
                if min(sy, sx) < 0 or S.shape[1:] != (bh, bw) or np.isnan(Mm).mean() > 0.5:
                    continue
                t, pk = peak_sub(ncc_stack(S, Mm, hann2(bh, bw)), ipx(5, 3))
                cc = np.array([rb + bsr / 2, cb + bsc / 2])
                cells.append(cc); pix.append(A[:, :2] @ cc + A[:, 2] + t); pks.append(pk)
        cells, pix, pks = np.array(cells), np.array(pix), np.array(pks)
        if len(pks) < 6:
            break
        keep = pks > 0.3 * np.median(pks)
        if keep.sum() < 6:
            break
        Anew, r = fit_affine(cells[keep], pix[keep])
        rr = np.hypot(r[:, 0], r[:, 1])
        lim = fpx(1.5)
        if rr.max() > lim and (rr < lim).sum() >= 6:
            k2 = np.where(keep)[0][rr < lim]
            Anew, r = fit_affine(cells[k2], pix[k2]); rr = np.hypot(r[:, 0], r[:, 1])
        if np.abs(Anew[:, :2] - A0[:, :2]).max() > 0.05 * np.abs(A0[:, :2]).max():
            break
        step = np.abs(Anew - A).max()
        A = Anew
        res_rms = float(np.sqrt((rr ** 2).mean()))
        if step < 0.01:
            break
    Mo = render(gt, A, y0, x0, h, w)
    ty, tx, th, tw = bbox(A, r0, r0 + nr, c0, c0 + nc, -2)
    sy, sx = ty - y0, tx - x0
    S = D[:, sy:sy + th, sx:sx + tw]; Mm = Mo[:, sy:sy + th, sx:sx + tw]
    score = []
    for k in range(3):
        a = S[k].ravel(); b = Mm[k].ravel(); ok = ~np.isnan(b)
        score.append(float(np.corrcoef(a[ok], b[ok])[0, 1]) if ok.sum() > 10 and b[ok].std() > 0 else 0.0)
    # strips (channels: process_tile): the template of one cell row (column) alone,
    # across the tile, matched against the scan around it
    off = [np.full(nr, np.nan), np.full(nc, np.nan)]
    ncc = [np.zeros(nr), np.zeros(nc)]
    for ax, n in ((0, nr), (1, nc)):
        for q in range(n):
            rr_ = (r0 + q, r0 + q + 1, c0, c0 + nc) if ax == 0 else (r0, r0 + nr, c0 + q, c0 + q + 1)
            by, bx, bh, bw = bbox(A, *rr_, ipx(10, 5))
            sy, sx = by - y0, bx - x0
            Sx = D[:, sy:sy + bh, sx:sx + bw]
            if min(sy, sx) < 0 or Sx.shape[1:] != (bh, bw):
                continue
            Ms = render(gt, A, by, bx, bh, bw, ylim=rr_[:2], xlim=rr_[2:])
            sup = ~np.isnan(Ms[0])
            Sz = Sx - Sx.mean(axis=(1, 2), keepdims=True)
            c = 0
            for k in range(3):
                mk = Ms[k] - np.nanmean(Ms[k]); mk = np.nan_to_num(mk)
                den = np.sqrt((mk ** 2).sum() * (Sz[k][sup] ** 2).sum()) + 1e-12
                c = c + xcorr(Sz[k], mk) / den
            t, pk = peak_sub(c / 3, ipx(7, 3))
            off[ax][q] = t[ax]; ncc[ax][q] = pk
    out = dict(r0=r0, c0=c0, nr=nr, nc=nc, A=A, res_rms=res_rms, score=float(np.mean(score)),
               row_off=off[0], row_ncc=ncc[0], col_off=off[1], col_ncc=ncc[1])
    if samples:
        win = hann2(th, tw); poff = []
        for k in range(3):
            s = (S[k] - S[k].mean()) * win; mm = np.nan_to_num(Mm[k] - np.nanmean(Mm[k])) * win
            t, _ = peak_sub(xcorr(s, mm), ipx(4, 2))
            poff.append(t)
        cyy, cxx = np.meshgrid(np.arange(r0, r0 + nr) + 0.5, np.arange(c0, c0 + nc) + 0.5, indexing='ij')
        cen = np.stack([cyy, cxx], -1) @ A[:, :2].T + A[:, 2]
        Dc = np.zeros((3, nr, nc), np.float32)
        nw = sample_win(); half = (nw - 1) / 2
        for k in range(3):
            py = np.rint(cen[..., 0] + poff[k][0] - half).astype(int) - y0
            px = np.rint(cen[..., 1] + poff[k][1] - half).astype(int) - x0
            for dy in range(nw):
                for dx in range(nw):
                    Dc[k] += D[k, py + dy, px + dx]
        out['Dc'] = Dc / (nw * nw)
        out['poff'] = np.array(poff)
    return out


# ------------------------------------------------------------------ workers
_W = {}


def _init(img_path, gt_path, oy, ox, dpi):
    set_dpi(dpi)
    _W['m'] = Img(img_path)
    _W['gt'] = gt_cells(gt_path)
    _W['o'] = (oy, ox)


def _tile_job(args):
    A0, r0, c0, nr, nc, samples = args
    try:
        return lock_tile(_W['m'], _W['o'][0], _W['o'][1], _W['gt'], A0, r0, c0, nr, nc, samples)
    except Exception as ex:
        return dict(r0=r0, c0=c0, nr=nr, nc=nc, error=repr(ex)[:200])


def run_tiles(img_path, gt_path, oy, ox, jobs, workers, label, dpi):
    t0 = time.time(); out = []
    ctx = mp.get_context('spawn')
    with ctx.Pool(workers, initializer=_init, initargs=(str(img_path), str(gt_path), oy, ox, dpi)) as pool:
        for i, r in enumerate(pool.imap(_tile_job, jobs, chunksize=2)):
            out.append(r)
            if (i + 1) % 200 == 0 or i + 1 == len(jobs):
                print(f'  {label}: {i + 1}/{len(jobs)} tiles, {time.time() - t0:.0f} s', flush=True)
    return out


# ------------------------------------------------------------------ line model (v1)
def fit_step(idx, pos, q, q_prev, q_next, kwin=KWIN, min_side=4):
    """Positions pos (px) of the full cells idx around a thinned cell q, its neighbours
    q_prev < q < q_next: before (q_prev < i < q) pos = a + p (i - q); after (q < i < q_next)
    pos = a + p (i - q) - J.  Returns (r, p, J, rms, n): r = a + p/2 - J is the start of
    the full-size lattice after the step (the end of the thinned cell); p the cell pitch;
    J the step.  None when either side has fewer than min_side cells."""
    ok = np.isfinite(pos)
    b = ok & (idx > max(q_prev, q - kwin - 1)) & (idx < q)
    a = ok & (idx > q) & (idx < min(q_next, q + kwin + 1))
    if b.sum() < min_side or a.sum() < min_side:
        return None
    s = b | a
    X = np.c_[np.ones(s.sum()), idx[s] - q, -(a[s].astype(float))]
    k, *_ = np.linalg.lstsq(X, pos[s], rcond=None)
    r_ = pos[s] - X @ k
    return float(k[0] + k[1] / 2 - k[2]), float(k[1]), float(k[2]), float(np.sqrt((r_ ** 2).mean())), int(s.sum())


def fit_joint(idx, pos, thins, q, kwin=KWIN):
    """(v1; 'joint' here means the joint fit of several thinned cells, not a scanner joint.)
    The fixed-step model around thinned cell q with every thinned cell of the band
    known: full cells i in [q - kwin, q + kwin] have their centre at a + p (i - N(i)/2 + 1/2),
    N(i) the thinned cells before i in the window; thinned cells left out.  Returns
    (r, p, rms, n), r = a + p (q + 1 - N(q + 1)/2), or None with fewer than 6 cells."""
    th = np.array(sorted(t for t in thins if q - kwin - 1 <= t <= q + kwin))
    sel = np.isfinite(pos) & (idx >= q - kwin) & (idx <= q + kwin) & ~np.isin(idx, th)
    if sel.sum() < 6:
        return None
    i = idx[sel]
    Nn = (th[None, :] < i[:, None]).sum(1)
    X = np.c_[np.ones(len(i)), i - Nn / 2 + 0.5]
    k, *_ = np.linalg.lstsq(X, pos[sel], rcond=None)
    r_ = pos[sel] - X @ k
    Nq = int((th < q + 1).sum())
    return float(k[0] + k[1] * (q + 1 - Nq / 2)), float(k[1]), float(np.sqrt((r_ ** 2).mean())), int(sel.sum())


def running_median(v, half):
    pad = np.r_[np.full(half, np.nan), v, np.full(half, np.nan)]
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * half + 1)
    with np.errstate(all='ignore'):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            return np.nanmedian(win, 1)


def viterbi_thin(g, w2, sig, prior=1 / 23.5):
    """The thinned cells of one band from its centre gaps g[i] = P[i+1] - P[i]: a cell
    one dot wide (t = 1) instead of two moves its own centre back by w/2 and every later
    cell by w, so g[i] = 2w - (w/2)(t[i] + t[i+1]) + noise.  The most likely t (two-state
    Viterbi, Gaussian noise sig, prior share of thinned cells); NaN gaps carry no cost."""
    N = len(g) + 1
    lam = np.log((1 - prior) / prior)
    c = np.array([0.0, lam]); back = np.zeros((N, 2), np.int8)
    tt = np.array([[0.0, 1.0], [1.0, 2.0]])
    inv = 1 / (2 * sig * sig)
    for i in range(N - 1):
        if np.isfinite(g[i]) and np.isfinite(w2[i]):
            e = (g[i] - w2[i] + 0.25 * w2[i] * tt) ** 2 * inv
            tot = c[:, None] + e
        else:
            tot = c[:, None] + np.zeros((2, 2))
        arg = np.argmin(tot, 0)
        c = tot[arg, [0, 1]] + [0.0, lam]
        back[i + 1] = arg
    t = np.zeros(N, np.int8); t[-1] = int(np.argmin(c))
    for i in range(N - 1, 0, -1):
        t[i - 1] = back[i, t[i]]
    return t


def band_thins(P):
    """v1's per-band decoding alone (the first lines of detect_axis): the thinned cells of
    every band, the baseline 2w per gap, the gap noise and the number of bands with data."""
    nb, N = P.shape
    g = P[:, 1:] - P[:, :-1]
    w2 = np.stack([running_median(g[b], 40) for b in range(nb)])
    w2 = np.stack([running_median(np.where(np.abs(g[b] - w2[b]) < fpx(1.0), g[b], np.nan), 40) for b in range(nb)])
    res = g - w2
    sig = float(1.4826 * np.nanmedian(np.abs(res - np.nanmedian(res))))
    thins = [np.where(viterbi_thin(g[b], w2[b], sig))[0].tolist() for b in range(nb)]
    nbands_data = int((np.isfinite(g).sum(1) > 0.5 * (N - 1)).sum())
    return thins, w2, sig, nbands_data


def detect_axis(P, Q, ok, band_cells):
    """v1 (thresholds in px scaled to the resolution; the per-band thinned cells it used are
    returned as 'band_thins').
    P [nb, N]: absolute centre of each cell row (column) in band b along the axis (px);
    Q [nb, N]: the position across (px); ok [nb, N] usable; band_cells [nb] the band's
    cell range across.  Cell index order is scan order here (the caller flips).
    Each band is decoded on its own (viterbi_thin); thinned cells are linked across
    bands into lines whose index may change from band to band; each line is located in
    every band where it is found."""
    nb, N = P.shape
    P = np.where(ok, P, np.nan)
    g = P[:, 1:] - P[:, :-1]
    w2 = np.stack([running_median(g[b], 40) for b in range(nb)])
    # the baseline 2w from the full-cell gaps only (the 1.5w gaps beside thinned cells pull a plain median down)
    w2 = np.stack([running_median(np.where(np.abs(g[b] - w2[b]) < fpx(1.0), g[b], np.nan), 40) for b in range(nb)])
    res = g - w2
    sig = float(1.4826 * np.nanmedian(np.abs(res - np.nanmedian(res))))
    thins = [np.where(viterbi_thin(g[b], w2[b], sig))[0].tolist() for b in range(nb)]
    w_est = float(np.nanmedian(w2) / 2)
    nbands_data = int((np.isfinite(g).sum(1) > 0.5 * (N - 1)).sum())
    # pass 1: lines at one index, found by at least half the bands with data
    cnt = np.zeros(N, int)
    for b in range(nb):
        cnt[thins[b]] += 1
    fixed_q = [q for q in range(N) if cnt[q] >= 0.5 * nbands_data]
    tracks = [{b: q for b in range(nb) if q in thins[b]} for q in fixed_q]
    claimed = [set(fixed_q) & set(thins[b]) for b in range(nb)]
    # pass 2: the rest linked from band to band (|index change| <= 2, gaps of up to 3 bands)
    wtr = []
    for b in range(nb):
        rest = [q for q in thins[b] if q not in claimed[b]]
        pairs = []
        for ti, tr in enumerate(wtr):
            lb = max(tr)
            if 1 <= b - lb <= 3:
                for q in rest:
                    dq = abs(q - tr[lb])
                    if dq <= 2:
                        pairs.append((dq, b - lb, ti, q))
        pairs.sort()
        used_t, used_q = set(), set()
        for dq, gap, ti, q in pairs:
            if ti in used_t or q in used_q:
                continue
            wtr[ti][b] = q; used_t.add(ti); used_q.add(q)
        for q in rest:
            if q not in used_q:
                wtr.append({b: q})
    # merge pieces of one line: band sets disjoint, the end of one within 3 cells of the start of the
    # next (nearest in bands first); two lines at one index each are never merged
    allt = [dict(t, _fixed=True) for t in tracks] + [dict(t, _fixed=False) for t in wtr]
    def bands(t):
        return sorted(k for k in t if k != '_fixed')
    while True:
        best = None
        for i, A_ in enumerate(allt):
            ba = bands(A_)
            for j, B_ in enumerate(allt):
                if i == j or (A_['_fixed'] and B_['_fixed']):
                    continue
                bb = bands(B_)
                if not ba or not bb or ba[-1] >= bb[0]:
                    continue
                gap = bb[0] - ba[-1]; dq = abs(A_[ba[-1]] - B_[bb[0]])
                if dq <= 3:
                    key = (gap, dq, -len(ba) - len(bb))
                    if best is None or key < best[0]:
                        best = (key, i, j)
        if best is None:
            break
        _, i, j = best
        A_, B_ = allt[i], allt[j]
        C_ = {k: v for k, v in A_.items() if k != '_fixed'}; C_.update({k: v for k, v in B_.items() if k != '_fixed'})
        C_['_fixed'] = A_['_fixed'] or B_['_fixed']
        allt = [t for k, t in enumerate(allt) if k not in (i, j)] + [C_]
    # a short piece (found in < 12 bands) wholly within one cell of a line at one index: that
    # line's own detections off by one cell (noise), not a line of its own
    fixed_t = [t for t in allt if t['_fixed']]
    absorbed = []
    rest = []
    for t in allt:
        bt = bands(t)
        if not t['_fixed'] and len(bt) < 12:
            host = [f for f in fixed_t if all(abs(t[b] - f[bands(f)[len(bands(f)) // 2]]) <= 1 for b in bt)]
            if host:
                absorbed += [[b, t[b]] for b in bt]
                continue
        rest.append(t)
    allt = rest
    keep_min = 8
    extras = [[b, t[b]] for t in allt if len(bands(t)) < keep_min for b in bands(t)]
    tracks = [{b: t[b] for b in bands(t)} for t in allt if len(bands(t)) >= keep_min]
    # one band off by one cell from its two neighbours, which agree (or, at an end, from the next
    # two): noise, set to theirs
    corrected = []
    for tr in tracks:
        bs = sorted(tr)
        for k in range(len(bs)):
            if 0 < k < len(bs) - 1:
                a_, c_ = tr[bs[k - 1]], tr[bs[k + 1]]
            elif k == 0 and len(bs) > 2:
                a_, c_ = tr[bs[1]], tr[bs[2]]
            elif k == len(bs) - 1 and len(bs) > 2:
                a_, c_ = tr[bs[-2]], tr[bs[-3]]
            else:
                continue
            if a_ == c_ and abs(tr[bs[k]] - a_) == 1:
                corrected.append([bs[k], tr[bs[k]], a_]); tr[bs[k]] = a_
    # fill a band where the line was not found but its neighbours on both sides agree
    for tr in tracks:
        bs = sorted(tr)
        for b in range(bs[0], bs[-1] + 1):
            if b in tr:
                continue
            lo = max(x for x in bs if x < b); hi = min(x for x in bs if x > b)
            if tr[lo] == tr[hi]:
                tr[b] = -1 - tr[lo]                  # filled: stored as -1 - q
    # (v2) printer lines keep one index: a track found in at least half the bands with data whose index
    # differs from its most common one by at most 2 cells in a minority of its bands is that index in
    # every band (the minority are band detections pushed aside, by noise or by a joint next to it)
    snapped = []
    for tr in tracks:
        qs_ = [(-1 - v) if v < 0 else v for v in tr.values()]
        vals, cnts = np.unique(qs_, return_counts=True)
        qm_ = int(vals[np.argmax(cnts)])
        found_ = sum(1 for v in tr.values() if v >= 0)
        if len(vals) > 1 and found_ >= 0.5 * nbands_data and cnts.max() >= 0.5 * len(qs_) \
                and max(abs(int(v) - qm_) for v in vals) <= 2:
            snapped.append([qm_, [[int(b), int((-1 - v) if v < 0 else v)] for b, v in sorted(tr.items())
                                  if ((-1 - v) if v < 0 else v) != qm_]])
            for b in tr:
                tr[b] = qm_ if tr[b] >= 0 else -1 - qm_
    band_thins_ = [sorted({(-1 - tr[b]) if tr[b] < 0 else tr[b] for tr in tracks if b in tr}) for b in range(nb)]
    idx = np.arange(N, dtype=float)
    lines = []
    for tr in tracks:
        raw = []
        for b in sorted(tr):
            q = tr[b]; filled = q < 0; q = -1 - q if filled else q
            bt = band_thins_[b]
            qp = max([x for x in bt if x < q], default=-10 ** 6); qn = min([x for x in bt if x > q], default=10 ** 6)
            f = fit_step(idx, P[b], q, qp, qn)
            if f is not None:
                r, p, J, rms, n = f
            else:
                f = fit_joint(idx, P[b], bt, q)
                if f is None:
                    continue
                r, p, rms, n = f; J = np.nan
            qq = Q[b, min(q + 1, N - 1)]
            if not np.isfinite(qq):
                qq = np.nanmean(Q[b, max(q - 4, 0):q + 5])
            if not np.isfinite(qq):
                continue
            raw.append([float(qq), r, p, J, rms, n, b, q, int(filled)])
        if len(raw) < 2:
            continue
        raw = np.array(raw); raw = raw[np.argsort(raw[:, 0])]
        qs = raw[:, 7].astype(int)
        vals, cnts = np.unique(qs, return_counts=True); qm = int(vals[np.argmax(cnts)])
        pm = float(np.median(raw[:, 2]))
        rn = raw[:, 1] - pm * (qs - qm)                    # as if the line kept index qm
        med = running_median(rn, 2)
        keep = (np.abs(rn - med) < fpx(1.5)) & (raw[:, 4] < fpx(1.5))
        good = raw[keep]; rng_ = rn[keep]
        if len(good) < 2:
            continue
        cf = np.polyfit(good[:, 0], rng_, 1)
        bow = rng_ - np.polyval(cf, good[:, 0])
        pts = []
        for i in range(len(good)):
            if i > 0 and good[i, 7] != good[i - 1, 7]:     # the index changes: a step at the middle
                u0, u1 = good[i - 1, 0], good[i, 0]; mid = 0.5 * (u0 + u1)
                s = (rng_[i] - rng_[i - 1]) / (u1 - u0)
                pts.append([mid - 0.5, good[i - 1, 1] + s * (mid - 0.5 - u0)])
                pts.append([mid + 0.5, good[i, 1] - s * (u1 - mid - 0.5)])
            pts.append([good[i, 0], good[i, 1]])
        det = sum(1 for b, q in tr.items() if q >= 0)
        Js = good[np.isfinite(good[:, 3]), 3]
        lines.append(dict(
            index=qm, wandering=bool(len(set(good[:, 7].astype(int).tolist())) > 1),
            index_range=[int(good[:, 7].min()), int(good[:, 7].max())],
            index_by_band=[[int(b), int(band_cells[b][0]), int(band_cells[b][1]), int(-1 - q if q < 0 else q), bool(q >= 0)]
                           for b, q in sorted(tr.items())],
            bands_found=det, bands_filled=len(tr) - det, bands_located=int(len(good)),
            points=[[round(float(u), 2), round(float(v), 3)] for u, v in pts],
            points_rejected=[[round(float(u), 2), round(float(v), 3), int(bb)] for u, v, bb in raw[~keep][:, [0, 1, 6]]],
            step_px=round(float(np.median(Js)), 3) if len(Js) else None,
            step_sd_px=round(float(np.std(Js)), 3) if len(Js) else None,
            pitch_px=round(pm, 4), fit_rms_px=round(float(np.median(good[:, 4])), 3),
            bow_px=[round(float(bow.min()), 2), round(float(bow.max()), 2)],
            confidence=round(float(det / max(nbands_data, 1)), 3)))
    lines.sort(key=lambda L: float(np.median([p[1] for p in L['points']])))
    # each band's span against the model: centre of the last cell minus the first, against
    # 2w per cell less w per thinned cell found in the band (a missed drop shows as about +w)
    w_line = float(np.median([L['pitch_px'] for L in lines]) / 2)
    span = []
    for b in range(nb):
        f_ = np.where(np.isfinite(P[b]))[0]
        if len(f_) < N // 2:
            continue
        i0, i1 = f_[0], f_[-1]
        while i0 in band_thins_[b] or i0 - 1 in band_thins_[b]: i0 += 1
        while i1 in band_thins_[b] or i1 - 1 in band_thins_[b]: i1 -= 1
        nth = sum(1 for t in band_thins_[b] if i0 <= t < i1)
        span.append([b, int(nth), round(float(P[b, i1] - P[b, i0] - (2 * (i1 - i0) - nth) * w_line), 2)])
    return dict(lines=lines, w_est=w_est, sigma_gap_px=sig, extras=extras, corrected=corrected, absorbed=absorbed,
                thins_per_band=[len(t) for t in band_thins_], span_check=span, band_thins=band_thins_, snapped=snapped,
                nbands_data=nbands_data)


# ------------------------------------------------------------------ scanner joints (v2)
def joint_shape(t, p, L):
    """The residual r (px) of a cell's measured centre against the lattice without the
    joint, as a function of t = measured centre - joint x: a joint at x loses L px of the
    paper; a cell whose span holds it shows only its surviving ink, as one narrower block.
    r = 0 for t <= -p/2, -L for t >= p/2, -L/2 on the plateau |t| <= (p - L)/2, linear
    between (r + L/2 is odd in t)."""
    t = np.asarray(t, np.float64)
    h = np.clip((np.abs(t) - (p - L) / 2) / max(L / 2, 1e-6), 0, 1)
    return -L / 2 - (L / 2) * np.sign(t) * h


def joint_band_fit(Pb, xk, th_b, p, L0, margin, kwin=KWIN):
    """One band (centres Pb in scan order), one joint near scan position xk.  The cells of
    the window (kwin cells on each side of the cell nearest xk), the band's printer thinned
    cells th_b left out and modelled (each moves later cells by p/2): centre = a + p (i -
    N(i)/2 + 1/2) - L [cell after the joint].  Cells within the transition (closer to xk
    than p/2 + L0/2 + margin before or p/2 + margin after) are not used for the fit but
    returned with their residual against the lattice without the joint (a printer thinned
    cell itself never: its centre is its own).  None when either side has fewer than 4
    cells."""
    N = len(Pb); idx = np.arange(N)
    ok = np.isfinite(Pb)
    if ok.sum() < 12:
        return None
    d = np.where(ok, np.abs(Pb - xk), np.inf)
    j0 = int(np.argmin(d))
    if d[j0] > p:
        return None
    th = np.array(sorted(t for t in th_b if j0 - kwin - 2 <= t <= j0 + kwin + 2), int)
    win = ok & (np.abs(idx - j0) <= kwin) & ~np.isin(idx, th)
    bef = win & (Pb <= xk - p / 2 - L0 / 2 - margin)
    aft = win & (Pb >= xk + p / 2 + margin)
    if bef.sum() < 4 or aft.sum() < 4:
        return None
    s = bef | aft
    i = idx[s]
    Nn = (th[None, :] < i[:, None]).sum(1) if len(th) else np.zeros(len(i))
    X = np.c_[np.ones(len(i)), i - Nn / 2 + 0.5, -aft[s].astype(float)]
    k, *_ = np.linalg.lstsq(X, Pb[s], rcond=None)
    rr = Pb[s] - X @ k
    near = ok & (np.abs(idx - j0) <= 3) & ~np.isin(idx, th)
    ii = idx[near]
    Nn2 = (th[None, :] < ii[:, None]).sum(1) if len(th) else np.zeros(len(ii))
    r = Pb[near] - (k[0] + k[1] * (ii - Nn2 / 2 + 0.5))
    return dict(L=float(k[2]), p=float(k[1]), rms=float(np.sqrt((rr ** 2).mean())), n=int(s.sum()),
                c=Pb[near].astype(float), r=r.astype(float))


def joint_measure(P, xk, thins, p, L0, nbands_data, iters=3):
    """A joint's loss (median over the bands) and its x: the x minimising the misfit of every
    near cell's residual to joint_shape, over all bands (a cell's own band loss used)."""
    margin = p / 2
    out = None
    for it in range(iters):
        fits = []
        for b in range(P.shape[0]):
            f = joint_band_fit(P[b], xk, thins[b], p, L0, margin)
            if f is not None and f['rms'] < fpx(1.5):
                fits.append((b, f))
        if len(fits) < max(3, 0.1 * nbands_data):
            return dict(x=float(xk), loss=None, bands=len(fits), ok=False)
        Ls = np.array([f['L'] for _, f in fits]); Lm = float(np.median(Ls))
        pp = float(np.median([f['p'] for _, f in fits]))
        c = np.concatenate([f['c'] for _, f in fits]); r = np.concatenate([f['r'] for _, f in fits])
        if Lm <= fpx(0.3):                       # no step here
            return dict(x=float(xk), loss=Lm, bands=len(fits), ok=False,
                        loss_sd=float(1.4826 * np.median(np.abs(Ls - Lm))))
        grid = xk + np.arange(-pp, pp + 1e-9, 0.02 * _S['s'])
        cost = np.array([np.sum(np.minimum((r - joint_shape(c - g, pp, Lm)) ** 2, (Lm / 2) ** 2)) for g in grid])
        best = float(grid[int(np.argmin(cost))])
        # the flat bottom of the cost: its centre
        lo = cost.min(); flat = grid[cost <= lo + 1e-6 + 0.002 * lo]
        xk_new = float(0.5 * (flat.min() + flat.max())) if len(flat) else best
        out = dict(x=xk_new, loss=Lm, loss_sd=float(1.4826 * np.median(np.abs(Ls - Lm))),
                   loss_p10_p90=[float(np.percentile(Ls, 10)), float(np.percentile(Ls, 90))],
                   pitch=pp, bands=len(fits), bands_list=[int(b) for b, _ in fits],
                   x_flat_px=[float(flat.min()), float(flat.max())] if len(flat) else None,
                   cells_used=int(len(c)), ok=True)
        moved = abs(xk_new - xk)
        xk = xk_new; margin = fpx(0.6)
        if moved < 0.05 and it > 0:
            break
    return out


def cluster_positions(cand, tol, min_bands):
    """1-D clusters of candidate positions (u, band, index): sorted, split where two
    neighbours are more than tol apart; kept with at least min_bands distinct bands."""
    if not cand:
        return []
    cand = sorted(cand)
    groups = [[cand[0]]]
    for c in cand[1:]:
        if c[0] - groups[-1][-1][0] > tol:
            groups.append([c])
        else:
            groups[-1].append(c)
    out = []
    for g in groups:
        bands = {c[1] for c in g}
        if len(bands) >= min_bands:
            u = np.array([c[0] for c in g])
            out.append(dict(u=float(np.median(u)), spread=float(np.ptp(u)), bands=len(bands), n=len(g),
                            index_range=[int(min(c[2] for c in g)), int(max(c[2] for c in g))]))
    return out


def fit_lattice(us, S0, tol):
    """A regular lattice x = x0 + S k through cluster positions us: S searched within
    +-5 % of the prior S0, the phase from the clusters themselves; the most inliers (within
    tol), then the least squares fit on them.  Returns (S, x0, k per cluster or None)."""
    us = np.asarray(us, float)
    if len(us) < 2:
        return None
    best = None
    for S in np.arange(0.95 * S0, 1.05 * S0, 0.02 * _S['s']):
        for ph in us:
            d = (us - ph) / S
            e = np.abs(d - np.round(d)) * S
            nin = int((e < tol).sum())
            key = (nin, -float(e[e < tol].sum()))
            if best is None or key > best[0]:
                best = (key, S, ph)
    _, S, ph = best
    k = np.round((us - ph) / S)
    inl = np.abs((us - ph) - k * S) < tol
    if inl.sum() >= 3 and np.ptp(k[inl]) > 0:
        X = np.c_[np.ones(inl.sum()), k[inl]]
        (x0, S), *_ = np.linalg.lstsq(X, us[inl], rcond=None)
        k = np.round((us - x0) / S)
        inl = np.abs(us - x0 - k * S) < tol
    else:
        x0 = ph
    # renumber so that k = 0 is the first lattice node at or after x = 0
    k0 = np.ceil(-x0 / S)
    x0 = x0 + k0 * S; k = k - k0
    return float(S), float(x0), [int(v) if b else None for v, b in zip(k, inl)]


def paper_to_scan(u, joints):
    """A position u in the joint-free coordinates of pass 2 back to scan px: inverse of
    x -> x - sum_k joint_shape(x - x_k) (strictly increasing).  Far from every joint this
    is u minus the losses of the joints before it, exactly."""
    u = np.asarray(u, np.float64)
    x = u.copy()
    before = 0.0                                         # the losses of the joints left of this one
    for j in sorted(joints, key=lambda j: j['x']):
        xk, L, p = j['x'], jloss(j), j['pitch']
        a_, b_ = xk - p / 2 + before, xk + p / 2 + L + before    # the joint's span in paper coordinates
        x[u >= b_] -= L
        mid = (u > a_) & (u < b_)
        if mid.any():
            g = np.arange(xk - p, xk + p + 0.005, 0.005)
            F = g - joint_shape(g - xk, p, L) + before
            x[mid] = np.interp(u[mid], F, g)
        before += L
    return x


def jloss(j):
    """A joint's loss as the correction uses it: rounded to 0.001 px, so that a position far
    from every joint comes back to the scan exactly as it was measured (the points carry 3
    decimals)."""
    return round(float(j['loss']), 3)


def correct_for_joints(P, joints):
    """Cell centres (scan order) with the joints taken out: x -> x - sum_k joint_shape(x - x_k)."""
    Pc = P.copy()
    for j in joints:
        Pc = Pc - np.where(np.isfinite(P), joint_shape(P - j['x'], j['pitch'], jloss(j)), 0.0)
    return Pc


def fixed_position_scan(P, Q, thins, fixed_q, nbands_data, p, w):
    """Detections not explained by the lines at one index (nor within one cell of them),
    clustered by their scan position along the axis: (u, band, index) and the clusters
    found in at least max(5, 20 %) of the bands with data."""
    nb, N = P.shape
    near_fixed = {q + d for q in fixed_q for d in (-1, 0, 1)}
    cand = []
    for b in range(nb):
        for q in thins[b]:
            if q in near_fixed or not (1 <= q < N - 1):
                continue
            if not (np.isfinite(P[b, q - 1]) and np.isfinite(P[b, q + 1])):
                continue
            cand.append((0.5 * (P[b, q - 1] + P[b, q + 1]), b, q))
    cl = cluster_positions(cand, 1.5 * p, max(5, int(np.ceil(0.2 * nbands_data))))
    return cand, cl


def detect_joints(P, Q, ok, band_cells, scan_extent):
    """Columns, scan order.  Pass 1 (v1's per-band decoder), the scanner joints from what the
    lines at one index leave over, then the joints measured (loss per band, x)."""
    P = np.where(ok, P, np.nan)
    thins, w2, sig, nbd = band_thins(P)
    nb, N = P.shape
    cnt = np.zeros(N, int)
    for b in range(nb):
        cnt[thins[b]] += 1
    fixed_q = [q for q in range(N) if cnt[q] >= 0.5 * nbd]
    w = float(np.nanmedian(w2) / 2); p = 2 * w
    # the printer candidates sit at their index in EVERY band (a band's own detection may be
    # pushed one cell aside by a joint next to it): the joint fits model them all
    th_print = [list(fixed_q) for b in range(nb)]
    cand, clusters = fixed_position_scan(P, Q, thins, fixed_q, nbd, p, w)
    S0 = JOINT_SPACING_2400 * _S['s']
    info = dict(pass1_lines_at_one_index=len(fixed_q), pass1_candidates=len(cand),
                clusters=[dict(c, u=round(c['u'], 2), spread=round(c['spread'], 2)) for c in clusters],
                spacing_prior_px=S0, w_px=w, gap_noise_sd_px=sig)
    joints = []
    if len(clusters) < 2:
        info['lattice'] = None
        return joints, info, fixed_q
    lat = fit_lattice([c['u'] for c in clusters], S0, tol=1.5 * p)
    S, x0, ks = lat
    info['lattice_first_fit'] = dict(spacing_px=S, offset_px=x0, k=ks)
    lo, hi = scan_extent
    nodes = list(range(int(np.ceil((lo + p - x0) / S)), int(np.floor((hi - p - x0) / S)) + 1))
    # a candidate at one index that a joint sits on in most bands (a nearly unrotated scan keeps
    # a joint in one cell for many bands): a printer line only if it shows its step where the
    # joint has moved two or more cells away; with no such band, a printer line only when no
    # other candidate is within 12 cells (printer lines are 16 or more apart)
    idx = np.arange(N, dtype=float)
    coinc = []
    fset = list(fixed_q)
    for q in list(fixed_q):
        col = P[:, q]
        okb = np.isfinite(col)
        if okb.sum() < 4:
            continue
        xn = x0 + S * np.round((col[okb] - x0) / S)
        d = col[okb] - xn
        frac = float(np.mean(np.abs(d) < 1.5 * p))
        if frac <= 0.5:
            continue
        far = np.where(okb)[0][np.abs(d) >= 2.5 * p]
        others = [x for x in fset if x != q]
        Js = []
        for b in far:
            qp = max([x for x in others if x < q], default=-10 ** 6); qn = min([x for x in others if x > q], default=10 ** 6)
            f = fit_step(idx, P[b], q, qp, qn)
            if f is not None:
                Js.append(f[2])
        near_other = min([abs(x - q) for x in others], default=10 ** 6)
        if len(Js) >= 4:
            verdict = 'printer' if np.median(Js) > w / 2 else 'joint'
            why = f'median step {np.median(Js):.2f} px in {len(Js)} bands where the joint is >= 2 cells away'
        else:
            verdict = 'joint' if near_other < 12 else 'printer (ambiguous)'
            why = f'no band with the joint >= 2 cells away; nearest other candidate {near_other} cells'
        coinc.append(dict(index_scan_order=int(q), share_of_bands_on_a_joint=round(frac, 3), verdict=verdict, why=why))
        if verdict == 'joint':
            fset.remove(q)
    info['pass1_candidates_on_a_joint'] = coinc
    fixed_q = fset
    th_print = [list(fixed_q) for b in range(nb)]
    # every lattice node inside the field: measured; a node is a joint with a cluster on it, or
    # without one when its measured step is clear (>= half the median loss of the clustered joints)
    by_node = {}
    for c, k in zip(clusters, ks):
        if k is not None:
            by_node.setdefault(k, []).append(c)
    meas = {}
    for k in nodes:
        start = by_node[k][0]['u'] if k in by_node else x0 + k * S
        meas[k] = joint_measure(P, start, th_print, p, fpx(3.3), nbd)
    Lc = [meas[k]['loss'] for k in nodes if k in by_node and meas[k].get('ok')]
    Lref = float(np.median(Lc)) if Lc else None
    for k in nodes:
        m = meas[k]
        has_cl = k in by_node
        accept = bool(m.get('ok')) and (has_cl or (Lref is not None and m['loss'] >= 0.5 * Lref
                                                   and m['bands'] >= max(5, 0.25 * nbd)))
        rec = dict(k=int(k), x_lattice_px=round(x0 + k * S, 2), cluster=by_node.get(k, [None])[0],
                   accepted=accept, found_by=('cluster' if has_cl else 'lattice node, measured step') if accept else None,
                   **{kk: v for kk, v in m.items() if kk != 'bands_list'})
        rec['bands_list'] = m.get('bands_list')
        joints.append(rec)
    # refit the lattice on the measured x of the accepted joints
    acc = [j for j in joints if j['accepted']]
    if len(acc) >= 3:
        X = np.c_[np.ones(len(acc)), [j['k'] for j in acc]]
        (x0b, Sb), *_ = np.linalg.lstsq(X, [j['x'] for j in acc], rcond=None)
        res_ = np.array([j['x'] for j in acc]) - (x0b + Sb * np.array([j['k'] for j in acc]))
        info['lattice'] = dict(spacing_px=float(Sb), offset_px=float(x0b), rms_px=float(np.sqrt(np.mean(res_ ** 2))),
                               max_abs_px=float(np.abs(res_).max()), nodes_in_field=nodes)
        for j in joints:
            j['x_lattice_px'] = round(float(x0b + Sb * j['k']), 2)
    else:
        info['lattice'] = dict(spacing_px=S, offset_px=x0, rms_px=None, nodes_in_field=nodes)
    info['off_lattice_clusters'] = [c for c, k in zip(clusters, ks) if k is None]
    return joints, info, fixed_q


def crossings(lines, joints, H):
    """Where each joint (x = const) crosses a printer column polyline (x = c(y)), over the
    scan height; and printer column lines that cross each other."""
    ys = np.arange(0, H, 8, dtype=np.float64)
    ev = [Lines.evaluate(np.array(l['points'], float), ys) for l in lines]
    out = []
    for j in joints:
        for l, x in zip(lines, ev):
            d = x - j['x']
            s = np.where(np.sign(d[:-1]) != np.sign(d[1:]))[0]
            for i in s:
                y = ys[i] + 8 * d[i] / (d[i] - d[i + 1])
                out.append([int(j['k']), int(l['index']), round(float(y), 1)])
            close = np.abs(d) < 8 * _S['s']
            if close.any() and not len(s):
                out.append([int(j['k']), int(l['index']), None, 'within 1 cell, no crossing',
                            round(float(np.abs(d).min()), 2)])
    pc = []
    for a in range(len(lines)):
        for b in range(a + 1, len(lines)):
            d = ev[a] - ev[b]
            if (np.sign(d) != np.sign(d[0])).any():
                pc.append([int(lines[a]['index']), int(lines[b]['index']), int((np.sign(d) != np.sign(d[0])).sum() * 8)])
    return out, pc


def expected_check(found, expected, N):
    f, e = set(found), set(expected)
    miss = sorted(e - f); extra = sorted(f - e)
    return dict(found=len(found), expected=len(expected), matched=len(f & e), missing=miss, extra=extra,
                note='expected = page 7 (v1); a line at a field edge may be missing or extra' if (miss or extra) else 'same set')


# ------------------------------------------------------------------ detect
def detect(a):
    t0 = time.time()
    dpi = scan_dpi(a.scan, a.dpi); set_dpi(dpi)
    m = Img(a.scan)
    gt = gt_cells(a.gt)
    NY, NX = gt.shape[1:]
    H, W = m.shape[:2]
    rows = [(i * T, min(T, NY - i * T)) for i in range((NY + T - 1) // T)]
    cols = [(j * T, min(T, NX - j * T)) for j in range((NX + T - 1) // T)]
    nbx, nby = len(cols), len(rows)
    cache = pathlib.Path(a.tiles_cache) if a.tiles_cache else None
    if cache is not None and cache.exists():
        z = np.load(cache, allow_pickle=False)
        Py, Qy, oky, Px, Qx, okx, A = (z[k] for k in ('Py', 'Qy', 'oky', 'Px', 'Qx', 'okx', 'A'))
        meta = json.loads(str(z['meta'])); lockinfo, ares, nreg = meta['lock'], meta['ares'], meta['nreg']
        tile_tab, poor, failed = meta['tile_tab'], meta['poor'], meta['failed']
        if 'dpi' in meta and abs(meta['dpi'] - dpi) > 1e-6:
            raise SystemExit(f'tiles cache {cache} is for {meta["dpi"]} dpi, the scan is {dpi}')
        py, px, rot, shear = lin_terms(A)
        print(f'detect: tile measurements from {cache}', flush=True)
    else:
        A0, lockinfo = page_lock(m, gt)
        A, ares, nreg = page_affine(m, gt, A0)
        py, px, rot, shear = lin_terms(A)
        print(f'detect: {dpi:.0f} dpi, lock {lockinfo}, page affine pitch {py:.4f} x {px:.4f} px, rot {rot:.2f} mrad, '
              f'{nreg} regions, rms {ares:.2f} px ({time.time() - t0:.0f} s)', flush=True)
        jobs = [(A, r0, c0, nr, nc, False) for r0, nr in rows for c0, nc in cols]
        tiles = run_tiles(a.scan, a.gt, 0, 0, jobs, a.workers, 'detect', dpi)
        # rows: one band per tile column; columns: one band per tile row
        Py = np.full((nbx, NY), np.nan); Qy = np.full((nbx, NY), np.nan); oky = np.zeros((nbx, NY), bool)
        Px = np.full((nby, NX), np.nan); Qx = np.full((nby, NX), np.nan); okx = np.zeros((nby, NX), bool)
        poor, failed = [], []
        tile_tab = []
        for t in tiles:
            bi, bj = t['r0'] // T, t['c0'] // T
            if 'error' in t:
                failed.append([bi, bj, t['error']]); continue
            At = t['A']; r0, c0, nr, nc = t['r0'], t['c0'], t['nr'], t['nc']
            good_tile = t['score'] >= TILE_SCORE_MIN
            if not good_tile:
                poor.append([bi, bj, round(t['score'], 3)])
            tpy, tpx, trot, _ = lin_terms(At)
            tile_tab.append([bi, bj, round(t['score'], 3), round(t['res_rms'], 3) if np.isfinite(t['res_rms']) else None,
                             round(tpy, 4), round(tpx, 4), round(trot, 2),
                             round(float(np.mean(t['row_ncc'])), 3), round(float(np.mean(t['col_ncc'])), 3)])
            q = np.arange(nr)
            cen = np.c_[r0 + q + 0.5, np.full(nr, c0 + nc / 2)] @ At[:, :2].T + At[:, 2]
            Py[bj, r0:r0 + nr] = cen[:, 0] + t['row_off']; Qy[bj, r0:r0 + nr] = cen[:, 1]
            oky[bj, r0:r0 + nr] = good_tile & (t['row_ncc'] >= STRIP_NCC_MIN) & np.isfinite(t['row_off'])
            q = np.arange(nc)
            cen = np.c_[np.full(nc, r0 + nr / 2), c0 + q + 0.5] @ At[:, :2].T + At[:, 2]
            Px[bi, c0:c0 + nc] = cen[:, 1] + t['col_off']; Qx[bi, c0:c0 + nc] = cen[:, 0]
            okx[bi, c0:c0 + nc] = good_tile & (t['col_ncc'] >= STRIP_NCC_MIN) & np.isfinite(t['col_off'])
        if cache is not None:
            np.savez_compressed(cache, Py=Py, Qy=Qy, oky=oky, Px=Px, Qx=Qx, okx=okx, A=A,
                                meta=json.dumps({'lock': lockinfo, 'ares': ares, 'nreg': nreg, 'tile_tab': tile_tab,
                                                 'poor': poor, 'failed': failed, 'dpi': dpi}))
    print(f'detect: tiles done ({time.time() - t0:.0f} s); {dpi:.0f} dpi, page pitch {py:.4f} x {px:.4f} px, '
          f'rot {rot:.2f} mrad, lock {lockinfo["orientation_deg"]} deg; poor {len(poor)}, failed {len(failed)}', flush=True)
    out = {'version': 2, 'source': 'reinsert_lines.py (v1), changed', 'scan': str(a.scan), 'gt': str(a.gt),
           'dpi': dpi, 'scan_shape_hw': [H, W], 'field_cells_yx': [NY, NX],
           'page_lock': lockinfo, 'page_affine_cells_to_px': A.tolist(), 'page_affine_rms_px': ares,
           'page_pitch_px': [py, px], 'page_rot_mrad': rot,
           'conventions': {
               'px': 'scan px (y, x), integer = pixel centre',
               'affine': '(y, x) = A[:, :2] @ (cell_row, cell_col) + A[:, 2], cell coordinates at cell edges',
               'rows.points': '[x, y]: the row line at scan column x lies at scan row y (y = r_j(x))',
               'cols.points': '[y, x]: the column line at scan row y lies at scan column x (x = c_k(y))',
               'position': 'the END of the thinned cell along the axis in scan order, the start of the full-size '
                           'lattice after the step; a px whose centre is at or past it belongs after the step',
               'index': 'the thinned cell row (column) of the ground truth',
               'step_px': 'the measured step J: cells after the line sit J px earlier than the lattice before it continued',
               'pitch_px': 'the full cell pitch between lines (2 w)',
               'index_by_band': '[band, first cell, end cell, thinned index there, found by the band itself (else filled from its neighbours)]',
               'wandering': 'the thinned index differs between bands (v1); in v2 printer lines are not expected to wander',
               'bow_px': 'range of the line about a straight line, px (index changes taken out)',
               'confidence': 'share of the bands with data in which the band itself found the line',
               'band_span_check': '[band, thinned cells, px]: centre span of the band against 2w a cell less w per thinned cell; '
                                  'a drop the band missed shows as about +w',
               'joints.lines.x_px': 'scan column at which the scanner loses paper (a joint between sensor segments): '
                                    'a px whose centre is at or past it lies after the joint; vertical, the same at every scan row',
               'joints.lines.loss_px': 'median over the bands of the measured step at the joint (px of paper lost)',
               'joints.lines.width_px': 'px inserted at the joint by apply: round(loss_px), unless --joint-width',
               'joints.crossings': '[joint k, printer column index, scan y where the printer line crosses the joint]'},
           'tiles_columns': ['tile_row', 'tile_col', 'score', 'block_rms_px', 'pitch_y', 'pitch_x', 'rot_mrad',
                             'row_strip_ncc_mean', 'col_strip_ncc_mean'],
           'tiles': tile_tab, 'poor_tiles': poor, 'failed_tiles': failed}
    flip = {'rows': A[0, 0] < 0, 'cols': A[1, 1] < 0}
    bc = {'rows': [[c0, c0 + nc] for c0, nc in cols], 'cols': [[r0, r0 + nr] for r0, nr in rows]}
    joints_acc = []
    for name, P, Qa, ok, nband in (('rows', Py, Qy, oky, nbx), ('cols', Px, Qx, okx, nby)):
        f = flip[name]
        Ps = P[:, ::-1] if f else P; Qs = Qa[:, ::-1] if f else Qa; oks = ok[:, ::-1] if f else ok
        bcs = bc[name]
        N = P.shape[1]
        jinfo = None
        if name == 'cols':
            # the scanner joints, then pass 2 on the centres with the joints taken out
            Pm = np.where(oks, Ps, np.nan)
            lo = float(np.nanpercentile(np.nanmin(Pm, 1), 50)); hi = float(np.nanpercentile(np.nanmax(Pm, 1), 50))
            joints, jinfo, fixed1 = detect_joints(Ps, Qs, oks, bcs, (lo, hi))
            joints_acc = [j for j in joints if j['accepted']]
            Pc = correct_for_joints(np.where(oks, Ps, np.nan), joints_acc)
            R = detect_axis(Pc, Qs, oks & np.isfinite(Pc), bcs)
            for L in R['lines']:                       # back to scan px
                pts = np.array(L['points'], float)
                if len(pts):
                    pts[:, 1] = paper_to_scan(pts[:, 1], joints_acc)
                    L['points'] = [[round(float(u), 2), round(float(v), 3)] for u, v in pts]
                pr = np.array([q[:2] for q in L['points_rejected']], float)
                if len(pr):
                    pr[:, 1] = paper_to_scan(pr[:, 1], joints_acc)
                    L['points_rejected'] = [[round(float(u), 2), round(float(v), 3), q[2]]
                                            for (u, v), q in zip(pr, L['points_rejected'])]
            # the joints measured once more with the printer lines of pass 2 known
            pq = sorted(L['index'] for L in R['lines'] if not L['wandering'])
            bt = [pq for b in range(Ps.shape[0])]
            for j in joints_acc:
                mj = joint_measure(np.where(oks, Ps, np.nan), j['x'], bt, j['pitch'], j['loss'], R['nbands_data'])
                if mj.get('ok'):
                    j.update({kk: v for kk, v in mj.items()})
            joints_acc = [j for j in joints_acc if j.get('ok')]
            # with the refined joints, pass 2 again (the lines' positions carried back with them)
            Pc = correct_for_joints(np.where(oks, Ps, np.nan), joints_acc)
            R = detect_axis(Pc, Qs, oks & np.isfinite(Pc), bcs)
            for L in R['lines']:
                pts = np.array(L['points'], float)
                if len(pts):
                    pts[:, 1] = paper_to_scan(pts[:, 1], joints_acc)
                    L['points'] = [[round(float(u), 2), round(float(v), 3)] for u, v in pts]
                pr = np.array([q[:2] for q in L['points_rejected']], float)
                if len(pr):
                    pr[:, 1] = paper_to_scan(pr[:, 1], joints_acc)
                    L['points_rejected'] = [[round(float(u), 2), round(float(v), 3), q[2]]
                                            for (u, v), q in zip(pr, L['points_rejected'])]
        else:
            R = detect_axis(Ps, Qs, oks, bcs)
        lines = R['lines']
        if f:                                  # back to ground-truth indices; position stays in scan order
            for L in lines:
                L['index'] = N - 1 - L['index']; L['index_range'] = sorted(N - 1 - v for v in L['index_range'])
                for e_ in L['index_by_band']:
                    e_[3] = N - 1 - e_[3]
        # printer lines: one index over the page; anything wandering is reported and not inserted
        wand = [L for L in lines if L['wandering']]
        lines = [L for L in lines if not L['wandering']]
        idxs = sorted(L['index'] for L in lines)
        gaps = np.diff(idxs)
        uq, cn = np.unique(gaps, return_counts=True)
        pitch = np.array([L['pitch_px'] for L in lines])
        step = np.array([L['step_px'] for L in lines if L['step_px'] is not None])
        wdot = float(np.median(pitch) / 2)
        tpb = np.array(R['thins_per_band'])
        # anything at a fixed scan position along this axis (the rows: reported only)
        Pm = np.where(oks, Ps, np.nan)
        th1, _, _, nbd1 = band_thins(Pm)
        cnt = np.zeros(N, int)
        for b in range(Pm.shape[0]):
            cnt[th1[b]] += 1
        fixed_scanorder = [q for q in range(N) if cnt[q] >= 0.5 * nbd1]
        _, fixed_pos_clusters = fixed_position_scan(Pm, Qs, th1, fixed_scanorder, nbd1, 2 * wdot, wdot)
        exp = EXPECTED_ROWS if name == 'rows' else EXPECTED_COLS
        out[name] = {
            'family': 'printer', 'count': len(lines),
            'expected_check': expected_check(idxs, exp, N),
            'bands': nband, 'band_cells': bc[name], 'w_px_per_dot': wdot, 'w_from_gaps': R['w_est'],
            'gap_noise_sd_px': R['sigma_gap_px'],
            'step_px_median': float(np.median(step)), 'step_px_p5_p95': [float(np.percentile(step, 5)), float(np.percentile(step, 95))],
            'spacing_table': {str(int(u)): int(c) for u, c in zip(uq, cn)},
            'irregular_gaps': [[int(idxs[i]), int(idxs[i + 1]), int(gaps[i])] for i in range(len(gaps)) if gaps[i] not in (23, 24)],
            'wandering_not_inserted': [[L['index'], L['index_range'], L['bands_found'], L['points'][:3]] for L in wand],
            'lines_not_found_in_every_band': [[L['index'], L['bands_found'], L['bands_filled'], L['bands_located']]
                                              for L in lines if L['bands_found'] < nband],
            'thinned_cells_per_band': {str(int(u)): int(c) for u, c in zip(*np.unique(tpb, return_counts=True))},
            'band_span_check': R['span_check'],
            'unlinked_band_detections': R['extras'],
            'single_band_corrections': R['corrected'],
            'snapped_to_one_index': [[N - 1 - q, [[b, N - 1 - v] for b, v in bl]] for q, bl in R['snapped']] if f
                                    else R['snapped'],
            'absorbed_as_noise_of_a_fixed_line': R['absorbed'],
            'fixed_scan_position_clusters': [dict(c, u=round(c['u'], 2), spread=round(c['spread'], 2))
                                             for c in fixed_pos_clusters],
            'first_index': idxs[0] if idxs else None, 'last_index': idxs[-1] if idxs else None,
            'lines': lines}
        print(f'detect: {name}: {len(lines)} printer lines (expected {len(exp)}: missing '
              f'{out[name]["expected_check"]["missing"]}, extra {out[name]["expected_check"]["extra"]}), '
              f'{len(wand)} wandering (not inserted), w {wdot:.4f} px/dot, step median {np.median(step):.2f} px, '
              f'gap noise {R["sigma_gap_px"]:.2f} px, per band {out[name]["thinned_cells_per_band"]}, '
              f'unlinked {len(R["extras"])}, clusters at a fixed scan position {len(fixed_pos_clusters)}', flush=True)
        if name == 'cols':
            wj = [int(rnd(j['loss'])) for j in joints_acc]
            for j, wv in zip(joints_acc, wj):
                j['width_px'] = wv
            cr, pc = crossings(lines, joints_acc, H)
            out['joints'] = {
                'family': 'scanner', 'axis': 'cols', 'count': len(joints_acc),
                'lattice': jinfo.get('lattice'), 'lattice_first_fit': jinfo.get('lattice_first_fit'),
                'loss_px_median': float(np.median([j['loss'] for j in joints_acc])) if joints_acc else None,
                'width_px_median': int(rnd(np.median([j['loss'] for j in joints_acc]))) if joints_acc else None,
                'pass1': {k: jinfo[k] for k in ('pass1_lines_at_one_index', 'pass1_candidates', 'spacing_prior_px',
                                               'w_px', 'gap_noise_sd_px')},
                'clusters': jinfo['clusters'], 'off_lattice_clusters': jinfo.get('off_lattice_clusters', []),
                'lattice_nodes': [{k: v for k, v in j.items() if k != 'bands_list'} for j in joints],
                'lines': [dict(k=j['k'], x_px=round(j['x'], 3), x_lattice_px=j['x_lattice_px'],
                               x_flat_px=j.get('x_flat_px'), loss_px=round(j['loss'], 3),
                               loss_sd_px=round(j['loss_sd'], 3), loss_p10_p90=j.get('loss_p10_p90'),
                               width_px=j['width_px'], bands=j['bands'], cells_used=j.get('cells_used'),
                               pitch_px=round(j['pitch'], 4), found_by=j['found_by'], cluster=j['cluster'])
                          for j in joints_acc],
                'crossings': cr, 'printer_lines_crossing_each_other': pc}
            print(f'detect: joints: {len(joints_acc)} on a lattice of '
                  f'{(jinfo.get("lattice") or {}).get("spacing_px", float("nan")):.2f} px, x '
                  f'{[round(j["x"], 1) for j in joints_acc]}, loss '
                  f'{[round(j["loss"], 2) for j in joints_acc]} px, widths {wj}; '
                  f'{len(cr)} crossings with printer lines; printer lines crossing each other {len(pc)}', flush=True)
        else:
            print(f'detect: rows: clusters at a fixed scan y (not inserted): '
                  f'{[(c["u"], c["bands"]) for c in out[name]["fixed_scan_position_clusters"]]}', flush=True)
    out['runtime_s'] = time.time() - t0
    pathlib.Path(a.lines).write_text(json.dumps(out, indent=1))
    print(f'detect: wrote {a.lines} ({time.time() - t0:.0f} s)', flush=True)
    return out


# ------------------------------------------------------------------ apply
class Lines:
    """The line set of LINES.json as the warp uses it.  Printer lines (shifted by K cells when
    asked) and scanner joints (vertical, constant x; none with no_joints; joint_width overrides
    their widths).  A v1 LINES.json: every line a printer line, no joints."""
    def __init__(self, L, shift_cells=0, no_joints=False, joint_width=None, shift_px=0.0):
        self.L = L; self.shift = shift_cells
        self.H, self.W = L['scan_shape_hw']
        self.wy, self.wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
        sgy = 1 if L['page_affine_cells_to_px'][0][0] > 0 else -1
        sgx = 1 if L['page_affine_cells_to_px'][1][1] > 0 else -1
        sy = shift_cells * 2 * self.wy * sgy + shift_px * sgy
        sx = shift_cells * 2 * self.wx * sgx + shift_px * sgx
        self.rows = [(np.array(l['points'], float) + [0, sy]) for l in L['rows']['lines'] if len(l['points'])]
        self.cols = [(np.array(l['points'], float) + [0, sx]) for l in L['cols']['lines'] if len(l['points'])]
        J = L.get('joints', {}).get('lines', []) if not no_joints else []
        self.jx = np.array([j['x_px'] for j in J], np.float64)
        self.jw = np.array([int(joint_width) if joint_width is not None else int(j['width_px']) for j in J], np.int64)
        o = np.argsort(self.jx, kind='stable'); self.jx = self.jx[o]; self.jw = self.jw[o]
        self.Ry = rnd(np.arange(len(self.rows) + 1) * self.wy)     # round(n w_y) after n printer row lines
        self.Rx = rnd(np.arange(len(self.cols) + 1) * self.wx)     # round(n w_x) after n printer column lines
        self.Jcum = np.r_[0, np.cumsum(self.jw)]

    @staticmethod
    def evaluate(pts, u):
        """A polyline [[u, v], ...] at u: linear between its points, straight beyond them
        with the slope of the line fitted to all its points."""
        u = np.asarray(u, np.float64)
        o = np.argsort(pts[:, 0]); p = pts[o]
        if len(p) == 1:
            return np.full(u.shape, p[0, 1])
        s = np.polyfit(p[:, 0], p[:, 1], 1)[0]
        v = np.interp(u, p[:, 0], p[:, 1])
        lo, hi = u < p[0, 0], u > p[-1, 0]
        v[lo] = p[0, 1] + s * (u[lo] - p[0, 0]); v[hi] = p[-1, 1] + s * (u[hi] - p[-1, 0])
        return v

    def out_shape(self):
        return self.H + int(self.Ry[-1]), self.W + int(self.Rx[-1]) + int(self.Jcum[-1])

    def row_thresholds(self):
        """Ty[m, X] = (m-th smallest r_j(X)) + round(m w_y) for every scan column X (pass 1,
        output rows): the row lines ordered by their position in that column."""
        X = np.arange(self.W)
        if not self.rows:
            return np.zeros((0, self.W))
        R = np.sort(np.stack([self.evaluate(p, X) for p in self.rows]), axis=0)
        return R + self.Ry[:-1, None]

    def n_rows_forward(self, y, x):
        """Number of row lines at or before scan px (y, x): the forward shift index."""
        n = np.zeros(np.shape(y), np.int64)
        for p in self.rows:
            n += (self.evaluate(p, x) <= y)
        return n

    def col_lines_pass1(self):
        """Each column polyline [[y, x], ...] carried into the first pass's coordinates."""
        out = []
        for p in self.cols:
            n = self.n_rows_forward(p[:, 0], p[:, 1])
            out.append(np.c_[p[:, 0] + self.Ry[n], p[:, 1]])
        return out

    def col_thresholds(self, C1, Y):
        """For pass-1 rows Y: every column line's position (printer lines evaluated there,
        joints constant), ordered per row, with the insertion before each one added: the
        output column at which each line's insertion starts, [len(Y), Nc + Nj], and the total
        inserted after the first m lines in that row's order, [len(Y), Nc + Nj + 1]."""
        Y = np.asarray(Y, np.float64)
        nc, nj = len(C1), len(self.jx)
        if nc + nj == 0:
            return np.zeros((len(Y), 0)), np.zeros((len(Y), 1), np.int64)
        pos = np.empty((len(Y), nc + nj))
        for k, p in enumerate(C1):
            pos[:, k] = self.evaluate(p, Y)
        pos[:, nc:] = self.jx[None, :]
        isj = np.r_[np.zeros(nc, bool), np.ones(nj, bool)]
        wj = np.r_[np.zeros(nc, np.int64), self.jw]
        o = np.argsort(pos, axis=1, kind='stable')
        ps = np.take_along_axis(pos, o, 1)
        npr = np.cumsum(~isj[o], axis=1)                      # printer lines among the first m + 1
        jc = np.cumsum(wj[o], axis=1)                         # joint px among the first m + 1
        cum = np.c_[np.zeros(len(Y), np.int64), self.Rx[npr] + jc]
        return ps + cum[:, :-1], cum

    def forward(self, y, x):
        """Scan px (y, x) (arrays) -> output px: the line at or before a px counts (<=)."""
        y = np.asarray(y, np.float64); x = np.asarray(x, np.float64)
        n = self.n_rows_forward(y, x)
        y1 = y + self.Ry[n]
        C1 = getattr(self, '_C1', None)
        if C1 is None:
            C1 = self._C1 = self.col_lines_pass1()
        m = np.zeros(np.shape(y1), np.int64)
        for p in C1:
            m += (self.evaluate(p, y1) <= x)
        jn = np.searchsorted(self.jx, x, side='right')
        return y1, x + self.Rx[m] + self.Jcum[jn]


def apply_maps(LN, Ty, C1, Y, X0, X1):
    """For output rows Y (1-D int) and output columns [X0, X1): the source rows and
    columns (2-D int arrays), the composition of the two passes."""
    Xo = np.arange(X0, X1)
    # pass 2 (columns): per output row, the lines in the order of their position in that row
    th, cum = LN.col_thresholds(C1, Y)
    if th.shape[1]:
        m = np.stack([np.searchsorted(th[i], Xo, side='right') for i in range(len(Y))])
        Xs = np.clip(Xo[None, :] - np.take_along_axis(cum, m, 1), 0, LN.W - 1)
    else:
        Xs = np.broadcast_to(np.clip(Xo, 0, LN.W - 1)[None, :], (len(Y), len(Xo))).copy()
    # pass 1 (rows) at that column: source row = Y - round(n w_y), n = #m: Ty[m, X] <= Y
    if len(Ty):
        lo, hi = Y.min(), Y.max()
        before = Ty.max(1) < lo                      # at or before every px of the chunk
        cand = np.where(~before & (Ty.min(1) <= hi))[0]
        n = np.full(Xs.shape, int(before.sum()), np.int64)
        for j in cand:
            n += (Ty[j][Xs] <= Y[:, None])
    else:
        n = np.zeros(Xs.shape, np.int64)
    Ys = np.clip(Y[:, None] - LN.Ry[n], 0, LN.H - 1)
    return Ys, Xs


def _lines_of(args_):
    lines_path, shift, no_joints, joint_width, shift_px = args_
    return Lines(json.loads(pathlib.Path(lines_path).read_text()), shift, no_joints, joint_width, shift_px)


def _apply_chunk(args):
    largs, scan, out, oy, ox, h, w, Y0, Y1 = args
    LN = _lines_of(largs)
    Ty = _W.get('Ty')
    if Ty is None:
        Ty = _W['Ty'] = LN.row_thresholds(); _W['C1'] = LN.col_lines_pass1()
    C1 = _W['C1']
    src = Img(scan); dst = Img(out, write=True)
    for ya in range(Y0, Y1, 128):
        yb = min(ya + 128, Y1)
        Y = np.arange(oy + ya, oy + yb)
        Ys, Xs = apply_maps(LN, Ty, C1, Y, ox, ox + w)
        a0, a1 = int(Ys.min()), int(Ys.max()) + 1
        b0, b1 = int(Xs.min()), int(Xs.max()) + 1
        blk = src[a0:a1, b0:b1]
        dst.write_rows(ya, blk[Ys - a0, Xs - b0])
    os.close(src.fd); os.fsync(dst.fd); os.close(dst.fd)
    return Y1 - Y0


def apply(a):
    t0 = time.time()
    L = json.loads(pathlib.Path(a.lines).read_text())
    largs = (str(a.lines), a.shift_lines_cells, a.no_joints, a.joint_width, a.shift_lines_px)
    LN = _lines_of(largs)
    Ho, Wo = LN.out_shape()
    if a.crop:
        oy, ox, h, w = a.crop
        h = min(h, Ho - oy); w = min(w, Wo - ox)
    else:
        oy, ox, h, w = 0, 0, Ho, Wo
    with tifffile.TiffFile(a.scan) as tf:
        pg = tf.pages[0]
        xr = pg.tags['XResolution'].value; yr = pg.tags['YResolution'].value
        ru = pg.tags['ResolutionUnit'].value if 'ResolutionUnit' in pg.tags else 2
    res = (xr[0] / xr[1], yr[0] / yr[1])
    print(f'apply: scan {LN.H} x {LN.W}, output {Ho} x {Wo} (+{LN.Ry[-1]} rows, +{LN.Rx[-1]} + {LN.Jcum[-1]} columns, '
          f'{len(LN.rows)} row and {len(LN.cols)} column printer lines, w {LN.wy:.4f} / {LN.wx:.4f}; '
          f'{len(LN.jx)} joints, widths {LN.jw.tolist()}); writing [{oy}:{oy + h}, {ox}:{ox + w}] = '
          f'{h * w * 3 / 1e9:.2f} GB, shift {a.shift_lines_cells} cells', flush=True)
    desc = json.dumps({'reinsert_lines_v2': True, 'crop_origin_yx': [oy, ox], 'full_output_hw': [Ho, Wo],
                       'shift_lines_cells': a.shift_lines_cells, 'lines': str(a.lines), 'scan': str(a.scan),
                       'no_joints': bool(a.no_joints), 'joint_width': a.joint_width})
    # the file with its tags, its data area allocated but not written here
    with tifffile.TiffWriter(a.out, bigtiff=h * w * 3 > 2 ** 32 - 2 ** 25) as tw:
        tw.write(shape=(h, w, 3), dtype=np.uint8, photometric='rgb', resolution=res, resolutionunit=ru,
                 description=desc, contiguous=True)
    nch = max(1, min(a.workers * 4, (h + 511) // 512))
    edges_ = np.linspace(0, h, nch + 1).astype(int)
    jobs = [(largs, a.scan, a.out, oy, ox, h, w, int(edges_[i]), int(edges_[i + 1]))
            for i in range(nch) if edges_[i + 1] > edges_[i]]
    done = 0
    ctx = mp.get_context('spawn')
    with ctx.Pool(min(a.workers, len(jobs))) as pool:
        for r in pool.imap_unordered(_apply_chunk, jobs):
            done += r
            print(f'  apply: {done}/{h} rows, {time.time() - t0:.0f} s', flush=True)
    side = {'crop_origin_yx': [oy, ox], 'crop_hw': [h, w], 'full_output_hw': [Ho, Wo],
            'shift_lines_cells': a.shift_lines_cells, 'shift_lines_px': a.shift_lines_px,
            'no_joints': bool(a.no_joints), 'joint_width': a.joint_width,
            'lines': str(a.lines), 'scan': str(a.scan),
            'inserted_rows_px': int(LN.Ry[-1]), 'inserted_cols_px_printer': int(LN.Rx[-1]),
            'inserted_cols_px_joints': int(LN.Jcum[-1]), 'joint_x_px': LN.jx.tolist(), 'joint_width_px': LN.jw.tolist(),
            'resolution': list(res), 'resolution_unit': int(ru), 'runtime_s': time.time() - t0}
    pathlib.Path(str(a.out) + '.json').write_text(json.dumps(side, indent=1))
    print(f'apply: wrote {a.out} ({time.time() - t0:.0f} s)', flush=True)


# ------------------------------------------------------------------ check
def output_affine(LN):
    """The uniform lattice in output coordinates, from the line crossings: the corner of
    cell (q_j + 1, q_k + 1) (q_j, q_k at a flipped axis) lies at the forward image of the
    crossing of row line j and column line k (the lines themselves counted).  With a shift
    of K cells the indices move by K."""
    L = LN.L
    rl = [l for l in L['rows']['lines'] if len(l['points'])]
    cl = [l for l in L['cols']['lines'] if len(l['points'])]
    sy = 1 if L['page_affine_cells_to_px'][0][0] > 0 else -1
    sx = 1 if L['page_affine_cells_to_px'][1][1] > 0 else -1
    fy = 1 if sy > 0 else 0
    fx = 1 if sx > 0 else 0
    cells, pts = [], []
    for j, (lr, pr) in enumerate(zip(rl, LN.rows)):
        for k, (lc, pc) in enumerate(zip(cl, LN.cols)):
            if (j % 4) or (k % 4) or lr.get('wandering') or lc.get('wandering'):
                continue
            y = float(np.median(pr[:, 1])); x = float(np.median(pc[:, 1]))
            for _ in range(3):
                x = float(LN.evaluate(pc, [y])[0]); y = float(LN.evaluate(pr, [x])[0])
            cells.append([lr['index'] + fy + sy * LN.shift, lc['index'] + fx + sx * LN.shift])
            pts.append([y, x])
    pts = np.array(pts)
    oy_, ox_ = LN.forward(pts[:, 0], pts[:, 1])
    A, r = fit_affine(np.array(cells, float), np.c_[oy_, ox_])
    return A


def tile_measures(t, lines_r, lines_c, joints_c, sgn):
    """Residual rms of the row (column) offsets about a straight line per tile; the step at
    each former printer line and, apart, at each joint inside the tile (fit_step on the
    offsets, every other line bounding the window); the width and centre deviation of the
    former thinned cells: sgn (off[q+1] - off[q-1]) (-w unrepaired, 0 when the cell is full
    size) and off[q] - (off[q-1] + off[q+1]) / 2, px."""
    out = {}
    for ax, key, nk, lines, joints in ((0, 'row', 'nr', lines_r, []), (1, 'col', 'nc', lines_c, joints_c)):
        n = t[nk]; base = t['r0'] if ax == 0 else t['c0']
        off = np.where(t[key + '_ncc'] >= STRIP_NCC_MIN, t[key + '_off'], np.nan)
        i = np.arange(n, dtype=float); ok = np.isfinite(off)
        if ok.sum() < 8:
            out[key] = None; continue
        cf = np.polyfit(i[ok], off[ok], 1)
        rms = float(np.sqrt(((off[ok] - np.polyval(cf, i[ok])) ** 2).mean()))
        allq = sorted({q - base for q in lines} | {q - base for q in joints})
        def steps_at(qs):
            """The step at each q; a line within 2 cells of q is taken into the step (the cells
            between them left out): the step over the pair, which is 0 when both are repaired."""
            st = []
            for q in qs:
                if not (0 <= q < n):
                    continue
                adj = [x for x in allq if x != q and abs(x - q) <= 2]
                lo, hi = min([q] + adj), max([q] + adj)
                qp = max([x for x in allq if x < lo], default=-10 ** 6); qn = min([x for x in allq if x > hi], default=10 ** 6)
                if not adj:
                    f = fit_step(i, off, q, qp, qn)
                    if f is not None:
                        st.append(f[2])
                    continue
                okk = np.isfinite(off)
                b_ = okk & (i > max(qp, lo - KWIN - 1)) & (i < lo)
                a_ = okk & (i > hi) & (i < min(qn, hi + KWIN + 1))
                if b_.sum() < 4 or a_.sum() < 4:
                    continue
                s_ = b_ | a_
                X = np.c_[np.ones(s_.sum()), i[s_] - q, -(a_[s_].astype(float))]
                k_, *_ = np.linalg.lstsq(X, off[s_], rcond=None)
                st.append(float(k_[2]))
            return st
        steps = steps_at([q - base for q in lines])
        jsteps = steps_at([q - base for q in joints])
        wid, cen = [], []
        jl = {q - base for q in joints}
        for q in [q - base for q in lines]:
            if 1 <= q < n - 1 and np.isfinite(off[q - 1:q + 2]).all() and not (jl & {q - 1, q, q + 1}):
                wid.append(sgn[ax] * (off[q + 1] - off[q - 1])); cen.append(off[q] - 0.5 * (off[q - 1] + off[q + 1]))
        out[key] = dict(rms=rms, steps=steps, jsteps=jsteps, width=wid, centre=cen)
    return out


def check(a):
    t0 = time.time()
    L = json.loads(pathlib.Path(a.lines).read_text())
    dpi = scan_dpi(a.scan, a.dpi); set_dpi(dpi)
    sidep = pathlib.Path(str(a.out) + '.json')
    side = json.loads(sidep.read_text()) if sidep.exists() else {}
    shift = side.get('shift_lines_cells', a.shift_lines_cells)
    no_joints = side.get('no_joints', a.no_joints); jw = side.get('joint_width', a.joint_width)
    shift_px = side.get('shift_lines_px', a.shift_lines_px)
    oy, ox = side.get('crop_origin_yx', a.crop[:2] if a.crop else [0, 0])
    h, w = Img(a.out).shape[:2]
    gt = gt_cells(a.gt)
    NY, NX = gt.shape[1:]
    LN = Lines(L, shift, no_joints, jw, shift_px)
    LN0 = Lines(L, 0, False, None, 0.0)                    # the true lines (for the cells and the joints)
    Aout = output_affine(LN)
    Asrc = np.array(L['page_affine_cells_to_px'])
    sgn = (1 if Asrc[0, 0] > 0 else -1, 1 if Asrc[1, 1] > 0 else -1)
    # cells wholly inside the output rectangle (16 px margin), on the field
    Li = np.linalg.inv(Aout[:, :2])
    mg = ipx(16, 8)
    cor = np.array([[oy + mg, ox + mg], [oy + mg, ox + w - mg - 1], [oy + h - mg - 1, ox + mg], [oy + h - mg - 1, ox + w - mg - 1]], float)
    cc = (cor - Aout[:, 2]) @ Li.T
    ra, rb = int(np.ceil(cc[:, 0].min())) + 1, int(np.floor(cc[:, 0].max())) - 1
    ca, cb = int(np.ceil(cc[:, 1].min())) + 1, int(np.floor(cc[:, 1].max())) - 1
    ra, ca = max(ra, 0), max(ca, 0); rb, cb = min(rb, NY), min(cb, NX)
    def inside(r0, c0):
        """The tile's four corners (through the output lattice) inside the output rectangle, margin mg
        (on a rotated scan a narrow crop's bounding cell box is not inside it)."""
        q = np.array([[r0, c0], [r0, c0 + T], [r0 + T, c0], [r0 + T, c0 + T]], float) @ Aout[:, :2].T + Aout[:, 2]
        return bool((q[:, 0] >= oy + mg).all() and (q[:, 0] < oy + h - mg).all()
                    and (q[:, 1] >= ox + mg).all() and (q[:, 1] < ox + w - mg).all())
    rr = list(range(ra, rb - T + 1, T)); cc_ = list(range(ca, cb - T + 1, T))
    if len(rr) * len(cc_) > 120:                         # a whole page: a sample of the tiles
        rr = rr[::max(1, len(rr) // 8)]; cc_ = cc_[::max(1, len(cc_) // 6)]
    tl = [(r0, c0) for r0 in rr for c0 in cc_ if inside(r0, c0)]
    # tiles centred on the joints (on the same tile rows), for the step at the joints alone: a joint
    # near a tile's edge has too few cells on one side in the regular tiles
    jtl = []
    for r0 in rr:
        rm = r0 + T / 2
        for xk in Lines(L, 0, False, None, 0.0).jx:
            c = (xk - Asrc[1, 0] * rm - Asrc[1, 2]) / Asrc[1, 1]
            c0 = min(max(int(np.floor(c)) - T // 2, 0), NX - T)
            if c0 + 8 <= c < c0 + T - 8 and inside(r0, c0):
                jtl.append((r0, c0))
    if not tl and not jtl:
        raise SystemExit('check: no whole 64 x 64-cell tile inside the output rectangle')
    print(f'check: {dpi:.0f} dpi, cells [{ra}:{rb}, {ca}:{cb}], {len(tl)} tiles of {T} x {T} and {len(jtl)} on the joints; '
          f'shift {shift} cells, no_joints {no_joints}', flush=True)
    true_r = [l['index'] for l in L['rows']['lines']]
    true_c = [l['index'] for l in L['cols']['lines']]
    def joint_cells(t, name):
        """The cell column holding each joint at the tile's middle row (scan: the joint x;
        output: the middle of its inserted band, or the joint x when nothing was inserted)."""
        if not len(LN0.jx):
            return []
        A = t['A']; rm = t['r0'] + t['nr'] / 2
        out_ = []
        for k, xk in enumerate(LN0.jx):
            if name == 'before':
                X = xk
            else:
                # output x of the joint in the output's (pass-1) row through the tile middle
                ym = A[0, 0] * rm + A[0, 1] * (t['c0'] + t['nc'] / 2) + A[0, 2]
                # the printer lines at or before xk in that (pass-1) row, and the joints before it
                npr = int(sum(LN.evaluate(p, np.array([ym]))[0] <= xk for p in LN._C1))
                jb = int(np.searchsorted(LN.jx, xk, side='left'))
                wk = int(LN.jw[k]) if len(LN.jw) == len(LN0.jx) else 0
                X = xk + LN.Rx[npr] + LN.Jcum[jb] + wk / 2
            # cell column at (row rm, x = X): solve the tile affine
            Mi = np.linalg.inv(A[:, :2])
            # y at that row: A row-equation; iterate once
            y = A[0, 0] * rm + A[0, 1] * (t['c0'] + t['nc'] / 2) + A[0, 2]
            c = Mi @ (np.array([y, X]) - A[:, 2])
            q = int(np.floor(c[1]))
            if t['c0'] <= q < t['c0'] + t['nc']:
                out_.append(q)
        return out_
    if getattr(LN, '_C1', None) is None:
        LN._C1 = LN.col_lines_pass1()
    res = {}
    for name, path, o, A0 in (('after', a.out, (oy, ox), Aout), ('before', a.scan, (0, 0), Asrc)):
        jobs = [(A0, r0, c0, T, T, True) for r0, c0 in tl + jtl]
        tiles = run_tiles(path, a.gt, o[0], o[1], jobs, a.workers, f'check {name}', dpi)
        jtiles = [t for t in tiles[len(tl):] if 'error' not in t and t['score'] >= TILE_SCORE_MIN]
        tiles = [t for t in tiles[:len(tl)] if 'error' not in t and t['score'] >= TILE_SCORE_MIN]
        pys, pxs, rms_r, rms_c, st_r, st_c, st_j = [], [], [], [], [], [], []
        wid_r, wid_c, cen_r, cen_c = [], [], [], []
        Vs, Gs, thin_mask, joint_mask = [], [], [], []
        for t in tiles:
            py, px, rot, sh = lin_terms(t['A']); pys.append(py); pxs.append(px)
            jc = joint_cells(t, name)
            mmz = tile_measures(t, true_r, true_c, jc, sgn)
            if mmz['row']:
                rms_r.append(mmz['row']['rms']); st_r += mmz['row']['steps']
                wid_r += mmz['row']['width']; cen_r += mmz['row']['centre']
            if mmz['col']:
                rms_c.append(mmz['col']['rms']); st_c += mmz['col']['steps']
                wid_c += mmz['col']['width']; cen_c += mmz['col']['centre']
            r0, c0 = t['r0'], t['c0']
            Vs.append(t['Dc'].reshape(3, -1)); Gs.append(gt[:, r0:r0 + T, c0:c0 + T].reshape(3, -1))
            tm = np.isin(np.arange(r0, r0 + T), true_r)[:, None] | np.isin(np.arange(c0, c0 + T), true_c)[None, :]
            thin_mask.append(tm.ravel())
            jm = np.zeros((T, T), bool) | np.isin(np.arange(c0, c0 + T), jc)[None, :]
            joint_mask.append(jm.ravel())
        for t in jtiles:
            mmz = tile_measures(t, true_r, true_c, joint_cells(t, name), sgn)
            if mmz['col']:
                st_j += mmz['col']['jsteps']
        ber = {}
        if Vs:
            V = np.concatenate(Vs, 1); G = np.concatenate(Gs, 1); TM = np.concatenate(thin_mask); JM = np.concatenate(joint_mask)
            for k, pl in enumerate('CMY'):
                thr, e = best_thr(V[k].astype(np.float64), G[k])
                et = float(((V[k][TM] > thr) != G[k][TM]).mean()) if TM.any() else None
                ej = float(((V[k][JM] > thr) != G[k][JM]).mean()) if JM.any() else None
                eo = float(((V[k][~TM & ~JM] > thr) != G[k][~TM & ~JM]).mean())
                ber[pl] = dict(all=e, on_former_thin_cells=et, on_joint_cells=ej, elsewhere=eo)
        else:                                            # only tiles on the joints (a narrow crop)
            V = np.zeros((3, 0)); TM = JM = np.zeros(0, bool)
            ber = {pl: dict(all=None, on_former_thin_cells=None, on_joint_cells=None, elsewhere=None) for pl in 'CMY'}
            pys = pxs = [np.nan]
        sr, sc, sj = np.abs(np.array(st_r)), np.abs(np.array(st_c)), np.abs(np.array(st_j))
        def sts(v, raw):
            return {'n': len(v), 'median_abs': float(np.median(v)) if len(v) else None,
                    'p90_abs': float(np.percentile(v, 90)) if len(v) else None,
                    'max_abs': float(v.max()) if len(v) else None,
                    'median_signed': float(np.median(raw)) if len(v) else None}
        def med(v):
            return {'n': len(v), 'median': float(np.median(v)) if len(v) else None,
                    'median_abs': float(np.median(np.abs(v))) if len(v) else None,
                    'p10_p90': [float(np.percentile(v, 10)), float(np.percentile(v, 90))] if len(v) else None}
        res[name] = dict(
            tiles=len(tiles), pitch_y_px=float(np.mean(pys)), pitch_x_px=float(np.mean(pxs)),
            pitch_y_sd=float(np.std(pys)), pitch_x_sd=float(np.std(pxs)),
            row_resid_rms_px=float(np.sqrt(np.mean(np.square(rms_r)))) if rms_r else None,
            col_resid_rms_px=float(np.sqrt(np.mean(np.square(rms_c)))) if rms_c else None,
            row_step_at_lines_px=sts(sr, st_r), col_step_at_lines_px=sts(sc, st_c),
            col_step_at_joints_px=sts(sj, st_j),
            thin_cell_width_dev_px={'rows': med(wid_r), 'cols': med(wid_c)},
            thin_cell_centre_dev_px={'rows': med(cen_r), 'cols': med(cen_c)},
            raw_cell_error=ber, cells=int(V.shape[1]), former_thin_cells=int(TM.sum()), joint_cells=int(JM.sum()))
    print('check: measure                       before (scan)      after (output)')
    def f(v, n=3):
        return '-' if v is None else f'{v:.{n}f}'
    b, af = res['before'], res['after']
    rows_ = [('tiles', str(b['tiles']), str(af['tiles'])),
             ('cell pitch y px', f(b['pitch_y_px'], 4), f(af['pitch_y_px'], 4)),
             ('cell pitch x px', f(b['pitch_x_px'], 4), f(af['pitch_x_px'], 4)),
             ('cell pitch sd y / x px', f(b['pitch_y_sd'], 4) + '/' + f(b['pitch_x_sd'], 4),
              f(af['pitch_y_sd'], 4) + '/' + f(af['pitch_x_sd'], 4)),
             ('row residual rms px', f(b['row_resid_rms_px']), f(af['row_resid_rms_px'])),
             ('col residual rms px', f(b['col_resid_rms_px']), f(af['col_resid_rms_px']))]
    for lab, key in (('row step at lines', 'row_step_at_lines_px'), ('col step at lines', 'col_step_at_lines_px'),
                     ('col step at JOINTS', 'col_step_at_joints_px')):
        rows_.append((f'{lab}, n', str(b[key]['n']), str(af[key]['n'])))
        rows_.append((f'{lab}, median |J| px', f(b[key]['median_abs']), f(af[key]['median_abs'])))
        rows_.append((f'{lab}, p90 |J| px', f(b[key]['p90_abs']), f(af[key]['p90_abs'])))
        rows_.append((f'{lab}, max |J| px', f(b[key]['max_abs']), f(af[key]['max_abs'])))
    for ax in ('rows', 'cols'):
        rows_.append((f'thin cell width dev {ax} med px', f(b['thin_cell_width_dev_px'][ax]['median']),
                      f(af['thin_cell_width_dev_px'][ax]['median'])))
        rows_.append((f'thin cell centre dev {ax} med px', f(b['thin_cell_centre_dev_px'][ax]['median']),
                      f(af['thin_cell_centre_dev_px'][ax]['median'])))
    for pl in 'CMY':
        rows_.append((f'raw cell error {pl}', f(b['raw_cell_error'][pl]['all'], 5), f(af['raw_cell_error'][pl]['all'], 5)))
        rows_.append((f'  {pl} on former thinned cells', f(b['raw_cell_error'][pl]['on_former_thin_cells'], 5),
                      f(af['raw_cell_error'][pl]['on_former_thin_cells'], 5)))
        rows_.append((f'  {pl} on joint cells', f(b['raw_cell_error'][pl]['on_joint_cells'], 5),
                      f(af['raw_cell_error'][pl]['on_joint_cells'], 5)))
    for r_ in rows_:
        print(f'  {r_[0]:<36}{r_[1]:>16}{r_[2]:>18}')
    res['region_cells'] = [ra, rb, ca, cb]; res['output_rect'] = [oy, ox, h, w]; res['shift_lines_cells'] = shift
    res['no_joints'] = bool(no_joints); res['dpi'] = dpi; res['px_per_dot'] = [LN.wy, LN.wx]
    res['runtime_s'] = time.time() - t0
    pathlib.Path(str(a.out) + '.check.json').write_text(json.dumps(res, indent=1))
    print(f'check: wrote {a.out}.check.json ({time.time() - t0:.0f} s)', flush=True)
    return res


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--scan', required=True, type=pathlib.Path)
    ap.add_argument('--gt', required=True, type=pathlib.Path)
    ap.add_argument('--out', required=True, type=pathlib.Path)
    ap.add_argument('--lines', type=pathlib.Path, default=None, help='default: OUT with .lines.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--crop', default=None, help='y0,x0,h,w of the output to write (apply) or check')
    ap.add_argument('--shift-lines-cells', type=int, default=0, help='move every printer line by K cells (a control)')
    ap.add_argument('--shift-lines-px', type=float, default=0.0,
                    help='move every printer line by this many px along the cell index (a test of the convention)')
    ap.add_argument('--step', choices=['detect', 'apply', 'check'], default=None)
    ap.add_argument('--tiles-cache', default=None, help='detect: an .npz of the tile measurements; read when it '
                    'exists (the tile pass is skipped), else written (v1 caches load)')
    ap.add_argument('--dpi', type=float, default=None, help='the scan resolution (default: its TIFF tags)')
    ap.add_argument('--joint-width', type=int, default=None, help='apply: px inserted at every joint (default: each '
                    "joint's round(measured loss))")
    ap.add_argument('--no-joints', action='store_true', help='apply: insert nothing at the scanner joints')
    a = ap.parse_args()
    a.crop = [int(v) for v in a.crop.split(',')] if a.crop else None
    if a.lines is None:
        a.lines = a.out.with_suffix('.lines.json')
    a.workers = max(1, min(a.workers, os.cpu_count() or 1))
    set_dpi(scan_dpi(a.scan, a.dpi))
    steps = [a.step] if a.step else ['detect', 'apply', 'check']
    for s in steps:
        {'detect': detect, 'apply': apply, 'check': check}[s](a)


if __name__ == '__main__':
    main()
