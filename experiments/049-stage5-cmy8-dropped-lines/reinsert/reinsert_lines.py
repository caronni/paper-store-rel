"""Re-insert the 600-dpi dot lines the printer dropped, on a flatbed scan of a
stage-5 sheet, by whole-pixel copies (no interpolation).

Run from the project root:
    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines.py \
        --scan SCAN.tiff --gt PAGE_gt.npy --out OUT.tiff [--lines LINES.json] [--workers N]
        [--crop y0,x0,h,w] [--shift-lines-cells K] [--step detect|apply|check]

Without --step the three steps run in order: detect, apply, check.

detect  registers the ground truth on the scan (page lock, page affine, then one
        local affine per 64 x 64-cell tile) and measures, per tile, the scan
        position of every cell row and column (a one-row / one-column template
        matched against the scan).  A thinned cell (one dot instead of two) moves
        its own centre back by w/2 and every later cell by w; each band (a column
        of tiles for the rows, a row of tiles for the columns) is decoded on its
        own by a two-state Viterbi over the centre gaps.  The thinned cells are
        linked across bands into lines; a line may change its index from band to
        band (on p7 eleven column lines do).  Each line is located in every band:
        the END of the thinned cell along the axis (the start of the full-size
        lattice after the step), from the cell centres on both sides.  The
        located points form a polyline across the page.  Writes LINES.json.
apply   a separable warp: rows first (each row line inserts round(w_y) px that
        repeat the px just before it), then columns on that result; the output
        is larger than the scan by about w px per line and axis.  Uncompressed
        RGB uint8 TIFF with the source's resolution tags, written in row chunks
        through memory maps.  --crop writes only that output rectangle.  A
        sidecar OUT.tiff.json records the crop origin, the shift and the sizes.
check   on OUT (or its crop) and on the untouched scan over the same cells, with
        the ground truth on a UNIFORM lattice of 2 x 2 dots a cell: the cell pitch
        per axis, the residual of row and column positions against one local
        affine per tile (rms, and the step left at the former dropped lines), and
        the raw single-threshold cell error per toner.

Coordinates: scan px (y, x), integer = pixel centre.  An affine A (2 x 3) maps
cell coordinates (row, col) at cell EDGES (cell (i, j) spans [i, i+1) x [j, j+1))
to scan px: (y, x) = A[:, :2] @ (i, j) + A[:, 2].  Density D = -log10((v + .5) /
255.5) per channel; R stands for cyan, G for magenta, B for yellow.

Functions copied (some trimmed) from the earlier lab scripts are marked with
their source: channels = scratch/typed-11-11/dots-2400/channels/toner_channels.py,
verify = scratch/typed-11-11/dots-2400/verify/vlib.py and edges.py.  Nothing is
imported from them.
"""
import argparse, json, os, pathlib, sys, time
import multiprocessing as mp
import numpy as np
import tifffile

T = 64                    # tile size, cells
PITCH0 = 7.844            # px a cell on a 97.9 % print scanned at 2400 dpi (start value)
MG = 40                   # tile search margin, px
STRIP_NCC_MIN = 0.12      # a strip whose normalised peak is below this is not used
TILE_SCORE_MIN = 0.30     # a tile whose mean correlation is below this is poor (no print, punch hole)
KWIN = 12                 # cells on each side of a line used to locate it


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
    at its data offset, so that no process maps the whole image: a process holds only
    the rows it asked for.  m[ya:yb, xa:xb] returns those px; m.write_rows(y, rows) writes."""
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
    cy, cx = NY // 2, NX // 2
    y0, x0 = m.shape[0] // 2 - H // 2, m.shape[1] // 2 - H // 2
    S = dens(read_crop(m, y0, x0, H, H)).transpose(2, 0, 1)
    sz = int(n * PITCH0); uu = (np.arange(sz) / PITCH0).astype(int); a = H // 2 - sz // 2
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
        A = np.array([[-PITCH0, 0, y0 + a + sh[0] + (cy + n // 2) * PITCH0],
                      [0, -PITCH0, x0 + a + sh[1] + (cx + n // 2) * PITCH0]])
    else:
        A = np.array([[PITCH0, 0, y0 + a + sh[0] - (cy - n // 2) * PITCH0],
                      [0, PITCH0, x0 + a + sh[1] - (cx - n // 2) * PITCH0]])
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
        elif len(cells) >= 2:
            M_ = np.zeros((2 * len(C_), 4)); M_[0::2] = np.c_[C_[:, 0], -C_[:, 1], np.ones(len(C_)), np.zeros(len(C_))]
            M_[1::2] = np.c_[C_[:, 1], C_[:, 0], np.zeros(len(C_)), np.ones(len(C_))]
            q, *_ = np.linalg.lstsq(M_, P_.ravel(), rcond=None)
            A = np.array([[q[0], -q[1], q[2]], [q[1], q[0], q[3]]])
    A, res = fit_affine(np.array(cells), np.array(pix))
    return A, float(np.sqrt((res ** 2).sum(1).mean())), len(cells)


# ------------------------------------------------------------------ one tile
def lock_tile(m, oy, ox, gt, A0, r0, c0, nr=T, nc=T, samples=False):
    """Lock cells [r0, r0+nr) x [c0, c0+nc) of image m (whose px (0, 0) is at global
    px (oy, ox)); after channels: process_tile (cell geometry, full=False), with the
    strip peaks normalised.  Returns the tile affine (global px), its block residual,
    its score, and per cell row (column) the strip offset along y (x) from the affine,
    in px, with the strip's normalised peak.  With samples: the per-plane offsets and
    the cell samples (3 x 3 px mean of channel k at plane k's centre)."""
    NY, NX = gt.shape[1:]
    A0 = np.asarray(A0, float)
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
                by, bx, bh, bw = bbox(A, rb, rb + bsr, cb, cb + bsc, 8)
                sy, sx = by - y0, bx - x0
                S = D[:, sy:sy + bh, sx:sx + bw]; Mm = Mo[:, sy:sy + bh, sx:sx + bw]
                if min(sy, sx) < 0 or S.shape[1:] != (bh, bw) or np.isnan(Mm).mean() > 0.5:
                    continue
                t, pk = peak_sub(ncc_stack(S, Mm, hann2(bh, bw)), 5)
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
        if rr.max() > 1.5 and (rr < 1.5).sum() >= 6:
            k2 = np.where(keep)[0][rr < 1.5]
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
            by, bx, bh, bw = bbox(A, *rr_, 10)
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
            t, pk = peak_sub(c / 3, 7)
            off[ax][q] = t[ax]; ncc[ax][q] = pk
    out = dict(r0=r0, c0=c0, nr=nr, nc=nc, A=A, res_rms=res_rms, score=float(np.mean(score)),
               row_off=off[0], row_ncc=ncc[0], col_off=off[1], col_ncc=ncc[1])
    if samples:
        win = hann2(th, tw); poff = []
        for k in range(3):
            s = (S[k] - S[k].mean()) * win; mm = np.nan_to_num(Mm[k] - np.nanmean(Mm[k])) * win
            t, _ = peak_sub(xcorr(s, mm), 4)
            poff.append(t)
        cyy, cxx = np.meshgrid(np.arange(r0, r0 + nr) + 0.5, np.arange(c0, c0 + nc) + 0.5, indexing='ij')
        cen = np.stack([cyy, cxx], -1) @ A[:, :2].T + A[:, 2]
        Dc = np.zeros((3, nr, nc), np.float32)
        for k in range(3):
            py = np.rint(cen[..., 0] + poff[k][0]).astype(int) - y0
            px = np.rint(cen[..., 1] + poff[k][1]).astype(int) - x0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    Dc[k] += D[k, py + dy, px + dx]
        out['Dc'] = Dc / 9
        out['poff'] = np.array(poff)
    return out


# ------------------------------------------------------------------ workers
_W = {}


def _init(img_path, gt_path, oy, ox):
    _W['m'] = Img(img_path)
    _W['gt'] = gt_cells(gt_path)
    _W['o'] = (oy, ox)


def _tile_job(args):
    A0, r0, c0, nr, nc, samples = args
    try:
        return lock_tile(_W['m'], _W['o'][0], _W['o'][1], _W['gt'], A0, r0, c0, nr, nc, samples)
    except Exception as ex:
        return dict(r0=r0, c0=c0, nr=nr, nc=nc, error=repr(ex)[:200])


def run_tiles(img_path, gt_path, oy, ox, jobs, workers, label):
    t0 = time.time(); out = []
    ctx = mp.get_context('spawn')
    with ctx.Pool(workers, initializer=_init, initargs=(str(img_path), str(gt_path), oy, ox)) as pool:
        for i, r in enumerate(pool.imap(_tile_job, jobs, chunksize=2)):
            out.append(r)
            if (i + 1) % 200 == 0 or i + 1 == len(jobs):
                print(f'  {label}: {i + 1}/{len(jobs)} tiles, {time.time() - t0:.0f} s', flush=True)
    return out


# ------------------------------------------------------------------ line model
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
    """The fixed-step model around thinned cell q with every thinned cell of the band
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
        import warnings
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


def detect_axis(P, Q, ok, band_cells):
    """P [nb, N]: absolute centre of each cell row (column) in band b along the axis (px);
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
    w2 = np.stack([running_median(np.where(np.abs(g[b] - w2[b]) < 1.0, g[b], np.nan), 40) for b in range(nb)])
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
    band_thins = [sorted({(-1 - tr[b]) if tr[b] < 0 else tr[b] for tr in tracks if b in tr}) for b in range(nb)]
    idx = np.arange(N, dtype=float)
    lines = []
    for tr in tracks:
        raw = []
        for b in sorted(tr):
            q = tr[b]; filled = q < 0; q = -1 - q if filled else q
            bt = band_thins[b]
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
        keep = (np.abs(rn - med) < 1.5) & (raw[:, 4] < 1.5)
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
        while i0 in band_thins[b] or i0 - 1 in band_thins[b]: i0 += 1
        while i1 in band_thins[b] or i1 - 1 in band_thins[b]: i1 -= 1
        nth = sum(1 for t in band_thins[b] if i0 <= t < i1)
        span.append([b, int(nth), round(float(P[b, i1] - P[b, i0] - (2 * (i1 - i0) - nth) * w_line), 2)])
    return dict(lines=lines, w_est=w_est, sigma_gap_px=sig, extras=extras, corrected=corrected, absorbed=absorbed,
                thins_per_band=[len(t) for t in band_thins], span_check=span)


# ------------------------------------------------------------------ detect
def detect(a):
    t0 = time.time()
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
        py, px, rot, shear = lin_terms(A)
        print(f'detect: tile measurements from {cache}', flush=True)
    else:
        A0, lockinfo = page_lock(m, gt)
        A, ares, nreg = page_affine(m, gt, A0)
        py, px, rot, shear = lin_terms(A)
        print(f'detect: lock {lockinfo}, page affine pitch {py:.4f} x {px:.4f} px, rot {rot:.2f} mrad, '
              f'{nreg} regions, rms {ares:.2f} px ({time.time() - t0:.0f} s)', flush=True)
        jobs = [(A, r0, c0, nr, nc, False) for r0, nr in rows for c0, nc in cols]
        tiles = run_tiles(a.scan, a.gt, 0, 0, jobs, a.workers, 'detect')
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
                                                 'poor': poor, 'failed': failed}))
    print(f'detect: tiles done ({time.time() - t0:.0f} s); poor {len(poor)}, failed {len(failed)}', flush=True)
    out = {'scan': str(a.scan), 'gt': str(a.gt), 'scan_shape_hw': [H, W], 'field_cells_yx': [NY, NX],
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
               'wandering': 'the thinned index differs between bands; the polyline steps by one cell pitch midway between band centres',
               'bow_px': 'range of the line about a straight line, px (index changes taken out)',
               'confidence': 'share of the bands with data in which the band itself found the line',
               'band_span_check': '[band, thinned cells, px]: centre span of the band against 2w a cell less w per thinned cell; '
                                  'a drop the band missed shows as about +w'},
           'tiles_columns': ['tile_row', 'tile_col', 'score', 'block_rms_px', 'pitch_y', 'pitch_x', 'rot_mrad',
                             'row_strip_ncc_mean', 'col_strip_ncc_mean'],
           'tiles': tile_tab, 'poor_tiles': poor, 'failed_tiles': failed}
    flip = {'rows': A[0, 0] < 0, 'cols': A[1, 1] < 0}
    bc = {'rows': [[c0, c0 + nc] for c0, nc in cols], 'cols': [[r0, r0 + nr] for r0, nr in rows]}
    for name, P, Qa, ok, nband in (('rows', Py, Qy, oky, nbx), ('cols', Px, Qx, okx, nby)):
        f = flip[name]
        R = detect_axis(P[:, ::-1] if f else P, Qa[:, ::-1] if f else Qa, ok[:, ::-1] if f else ok, bc[name])
        N = P.shape[1]
        lines = R['lines']
        if f:                                  # back to ground-truth indices; position stays in scan order
            for L in lines:
                L['index'] = N - 1 - L['index']; L['index_range'] = sorted(N - 1 - v for v in L['index_range'])
                for e_ in L['index_by_band']:
                    e_[3] = N - 1 - e_[3]
        idxs = sorted(L['index'] for L in lines)
        gaps = np.diff(idxs)
        uq, cn = np.unique(gaps, return_counts=True)
        fixed = sorted(L['index'] for L in lines if not L['wandering'])
        gf = np.diff(fixed); uf, cf_ = np.unique(gf, return_counts=True)
        pitch = np.array([L['pitch_px'] for L in lines])
        step = np.array([L['step_px'] for L in lines if L['step_px'] is not None])
        wdot = float(np.median(pitch) / 2)
        tpb = np.array(R['thins_per_band'])
        out[name] = {
            'count': len(lines), 'count_fixed_index': len(fixed), 'count_wandering': len(lines) - len(fixed),
            'bands': nband, 'band_cells': bc[name], 'w_px_per_dot': wdot, 'w_from_gaps': R['w_est'],
            'gap_noise_sd_px': R['sigma_gap_px'],
            'step_px_median': float(np.median(step)), 'step_px_p5_p95': [float(np.percentile(step, 5)), float(np.percentile(step, 95))],
            'spacing_table_all_lines': {str(int(u)): int(c) for u, c in zip(uq, cn)},
            'spacing_table_fixed_lines': {str(int(u)): int(c) for u, c in zip(uf, cf_)},
            'irregular_gaps_fixed_lines': [[int(fixed[i]), int(fixed[i + 1]), int(gf[i])] for i in range(len(gf)) if gf[i] not in (23, 24)],
            'wandering_lines': [[L['index'], L['index_range']] for L in lines if L['wandering']],
            'lines_not_found_in_every_band': [[L['index'], L['bands_found'], L['bands_filled'], L['bands_located']]
                                              for L in lines if L['bands_found'] < nband],
            'thinned_cells_per_band': {str(int(u)): int(c) for u, c in zip(*np.unique(tpb, return_counts=True))},
            'band_span_check': R['span_check'],
            'unlinked_band_detections': R['extras'],
            'single_band_corrections': R['corrected'],
            'absorbed_as_noise_of_a_fixed_line': R['absorbed'],
            'first_index': idxs[0] if idxs else None, 'last_index': idxs[-1] if idxs else None,
            'lines': lines}
        print(f'detect: {name}: {len(lines)} lines ({len(fixed)} at one index, {len(lines) - len(fixed)} wandering), '
              f'w {wdot:.4f} px/dot, step median {np.median(step):.2f} px, gap noise {R["sigma_gap_px"]:.2f} px, '
              f'per band {out[name]["thinned_cells_per_band"]}, unlinked {len(R["extras"])}', flush=True)
    out['runtime_s'] = time.time() - t0
    pathlib.Path(a.lines).write_text(json.dumps(out, indent=1))
    print(f'detect: wrote {a.lines} ({time.time() - t0:.0f} s)', flush=True)
    return out


# ------------------------------------------------------------------ apply
class Lines:
    """The line set of LINES.json as the warp uses it (shifted by K cells when asked)."""
    def __init__(self, L, shift_cells=0):
        self.L = L; self.shift = shift_cells
        self.H, self.W = L['scan_shape_hw']
        self.wy, self.wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
        sy = shift_cells * 2 * self.wy * (1 if L['page_affine_cells_to_px'][0][0] > 0 else -1)
        sx = shift_cells * 2 * self.wx * (1 if L['page_affine_cells_to_px'][1][1] > 0 else -1)
        self.rows = [(np.array(l['points'], float) + [0, sy]) for l in L['rows']['lines'] if len(l['points'])]
        self.cols = [(np.array(l['points'], float) + [0, sx]) for l in L['cols']['lines'] if len(l['points'])]
        self.Ry = rnd(np.arange(len(self.rows) + 1) * self.wy)     # round(n w_y)
        self.Rx = rnd(np.arange(len(self.cols) + 1) * self.wx)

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
        return self.H + int(self.Ry[-1]), self.W + int(self.Rx[-1])

    def row_thresholds(self):
        """Ty[j, X] = r_j(X) + round(j w_y) for every scan column X (pass 1, output rows)."""
        X = np.arange(self.W)
        return np.stack([self.evaluate(p, X) + self.Ry[j] for j, p in enumerate(self.rows)]) if self.rows \
            else np.zeros((0, self.W))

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


def apply_maps(LN, Ty, C1, Y, X0, X1):
    """For output rows Y (1-D int) and output columns [X0, X1): the source rows and
    columns (2-D int arrays), the composition of the two passes."""
    Xo = np.arange(X0, X1)
    # pass 2 (columns): pass-1 column = X' - round(m w_x), m = #k: c'_k(Y) + round(k w_x) <= X'
    if C1:
        th = np.stack([LN.evaluate(p, Y.astype(np.float64)) + LN.Rx[k] for k, p in enumerate(C1)], 1)   # [len(Y), Nc]
        th = np.sort(th, axis=1)
        m = np.stack([np.searchsorted(th[i], Xo, side='right') for i in range(len(Y))])
    else:
        m = np.zeros((len(Y), len(Xo)), np.int64)
    Xs = np.clip(Xo[None, :] - LN.Rx[m], 0, LN.W - 1)
    # pass 1 (rows) at that column: source row = Y - round(n w_y), n = #j: Ty[j, X] <= Y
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


def _apply_chunk(args):
    lines_path, shift, scan, out, oy, ox, h, w, Y0, Y1 = args
    LN = Lines(json.loads(pathlib.Path(lines_path).read_text()), shift)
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
    LN = Lines(L, a.shift_lines_cells)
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
    print(f'apply: scan {LN.H} x {LN.W}, output {Ho} x {Wo} (+{LN.Ry[-1]} rows, +{LN.Rx[-1]} columns, '
          f'{len(LN.rows)} row and {len(LN.cols)} column lines, w {LN.wy:.4f} / {LN.wx:.4f}); writing '
          f'[{oy}:{oy + h}, {ox}:{ox + w}] = {h * w * 3 / 1e9:.2f} GB, shift {a.shift_lines_cells} cells', flush=True)
    desc = json.dumps({'reinsert_lines': True, 'crop_origin_yx': [oy, ox], 'full_output_hw': [Ho, Wo],
                       'shift_lines_cells': a.shift_lines_cells, 'lines': str(a.lines), 'scan': str(a.scan)})
    # the file with its tags, its data area allocated but not written here
    with tifffile.TiffWriter(a.out, bigtiff=h * w * 3 > 2 ** 32 - 2 ** 25) as tw:
        tw.write(shape=(h, w, 3), dtype=np.uint8, photometric='rgb', resolution=res, resolutionunit=ru,
                 description=desc, contiguous=True)
    nch = max(1, min(a.workers * 4, (h + 511) // 512))
    edges_ = np.linspace(0, h, nch + 1).astype(int)
    jobs = [(a.lines, a.shift_lines_cells, a.scan, a.out, oy, ox, h, w, int(edges_[i]), int(edges_[i + 1]))
            for i in range(nch) if edges_[i + 1] > edges_[i]]
    done = 0
    ctx = mp.get_context('spawn')
    with ctx.Pool(min(a.workers, len(jobs))) as pool:
        for r in pool.imap_unordered(_apply_chunk, jobs):
            done += r
            print(f'  apply: {done}/{h} rows, {time.time() - t0:.0f} s', flush=True)
    side = {'crop_origin_yx': [oy, ox], 'crop_hw': [h, w], 'full_output_hw': [Ho, Wo],
            'shift_lines_cells': a.shift_lines_cells, 'lines': str(a.lines), 'scan': str(a.scan),
            'inserted_rows_px': int(LN.Ry[-1]), 'inserted_cols_px': int(LN.Rx[-1]),
            'resolution': list(res), 'resolution_unit': int(ru), 'runtime_s': time.time() - t0}
    pathlib.Path(str(a.out) + '.json').write_text(json.dumps(side, indent=1))
    print(f'apply: wrote {a.out} ({time.time() - t0:.0f} s)', flush=True)


# ------------------------------------------------------------------ check
def output_affine(LN):
    """The uniform lattice in output coordinates, from the line crossings: the corner of
    cell (q_j + 1, q_k + 1) lies at the output px (r_j + round((j+1) w_y), c_k + round((k+1) w_x)).
    Lines at one index only; with a shift of K cells the indices move by K."""
    L = LN.L
    rl = [l for l in L['rows']['lines'] if len(l['points'])]
    cl = [l for l in L['cols']['lines'] if len(l['points'])]
    sy = 1 if L['page_affine_cells_to_px'][0][0] > 0 else -1
    sx = 1 if L['page_affine_cells_to_px'][1][1] > 0 else -1
    fy = 1 if sy > 0 else 0
    fx = 1 if sx > 0 else 0
    cells, pix = [], []
    for j, (lr, pr) in enumerate(zip(rl, LN.rows)):
        for k, (lc, pc) in enumerate(zip(cl, LN.cols)):
            if (j % 4) or (k % 4) or lr['wandering'] or lc['wandering']:
                continue
            y = float(np.median(pr[:, 1])); x = float(np.median(pc[:, 1]))
            for _ in range(3):
                x = float(LN.evaluate(pc, [y])[0]); y = float(LN.evaluate(pr, [x])[0])
            cells.append([lr['index'] + fy + sy * LN.shift, lc['index'] + fx + sx * LN.shift])
            pix.append([y + LN.Ry[j + 1], x + LN.Rx[k + 1]])
    A, r = fit_affine(np.array(cells, float), np.array(pix))
    return A


def tile_measures(t, lines_r, lines_c):
    """Residual rms of the row (column) offsets about a straight line per tile, and the
    step at each former line inside the tile (fit_step on the offsets)."""
    out = {}
    for ax, key, nk, lines in ((0, 'row', 'nr', lines_r), (1, 'col', 'nc', lines_c)):
        n = t[nk]; base = t['r0'] if ax == 0 else t['c0']
        off = np.where(t[key + '_ncc'] >= STRIP_NCC_MIN, t[key + '_off'], np.nan)
        i = np.arange(n, dtype=float); ok = np.isfinite(off)
        if ok.sum() < 8:
            out[key] = None; continue
        cf = np.polyfit(i[ok], off[ok], 1)
        rms = float(np.sqrt(((off[ok] - np.polyval(cf, i[ok])) ** 2).mean()))
        steps = []
        inside = [q - base for q in lines if base <= q < base + n]
        allq = [q - base for q in lines]
        for q in inside:
            qp = max([x for x in allq if x < q], default=-10 ** 6); qn = min([x for x in allq if x > q], default=10 ** 6)
            f = fit_step(i, off, q, qp, qn)
            if f is not None:
                steps.append(f[2])
        out[key] = dict(rms=rms, steps=steps)
    return out


def check(a):
    t0 = time.time()
    L = json.loads(pathlib.Path(a.lines).read_text())
    sidep = pathlib.Path(str(a.out) + '.json')
    side = json.loads(sidep.read_text()) if sidep.exists() else {}
    shift = side.get('shift_lines_cells', a.shift_lines_cells)
    oy, ox = side.get('crop_origin_yx', a.crop[:2] if a.crop else [0, 0])
    h, w = Img(a.out).shape[:2]
    gt = gt_cells(a.gt)
    NY, NX = gt.shape[1:]
    LN = Lines(L, shift)
    Aout = output_affine(LN)
    Asrc = np.array(L['page_affine_cells_to_px'])
    # cells wholly inside the output rectangle (16 px margin), on the field
    Li = np.linalg.inv(Aout[:, :2])
    cor = np.array([[oy + 16, ox + 16], [oy + 16, ox + w - 17], [oy + h - 17, ox + 16], [oy + h - 17, ox + w - 17]], float)
    cc = (cor - Aout[:, 2]) @ Li.T
    ra, rb = int(np.ceil(cc[:, 0].min())) + 1, int(np.floor(cc[:, 0].max())) - 1
    ca, cb = int(np.ceil(cc[:, 1].min())) + 1, int(np.floor(cc[:, 1].max())) - 1
    ra, ca = max(ra, 0), max(ca, 0); rb, cb = min(rb, NY), min(cb, NX)
    rr = list(range(ra, rb - T + 1, T)); cc_ = list(range(ca, cb - T + 1, T))
    if h * w > 4e8:                                     # a whole page: a sample of the tiles
        rr = rr[::max(1, len(rr) // 8)]; cc_ = cc_[::max(1, len(cc_) // 6)]
    tl = [(r0, c0) for r0 in rr for c0 in cc_]
    if not tl:
        raise SystemExit('check: no whole 64 x 64-cell tile inside the output rectangle')
    print(f'check: cells [{ra}:{rb}, {ca}:{cb}], {len(tl)} tiles of {T} x {T}; shift {shift} cells', flush=True)
    def at(lines, cell):
        """Each line's thinned index at the given cell across (its band there; a wandering
        line's index changes from band to band)."""
        out = []
        for l in lines:
            q = l['index']
            for b, lo, hi, qb, found in l['index_by_band']:
                if lo <= cell < hi:
                    q = qb; break
            out.append(q)
        return out
    res = {}
    for name, path, o, A0 in (('after', a.out, (oy, ox), Aout), ('before', a.scan, (0, 0), Asrc)):
        jobs = [(A0, r0, c0, T, T, True) for r0, c0 in tl]
        tiles = run_tiles(path, a.gt, o[0], o[1], jobs, a.workers, f'check {name}')
        tiles = [t for t in tiles if 'error' not in t and t['score'] >= TILE_SCORE_MIN]
        pys, pxs, rms_r, rms_c, st_r, st_c = [], [], [], [], [], []
        Vs, Gs, thin_mask = [], [], []
        for t in tiles:
            py, px, rot, sh = lin_terms(t['A']); pys.append(py); pxs.append(px)
            true_r = at(L['rows']['lines'], t['c0'] + T // 2); true_c = at(L['cols']['lines'], t['r0'] + T // 2)
            mmz = tile_measures(t, true_r, true_c)
            if mmz['row']:
                rms_r.append(mmz['row']['rms']); st_r += mmz['row']['steps']
            if mmz['col']:
                rms_c.append(mmz['col']['rms']); st_c += mmz['col']['steps']
            r0, c0 = t['r0'], t['c0']
            Vs.append(t['Dc'].reshape(3, -1)); Gs.append(gt[:, r0:r0 + T, c0:c0 + T].reshape(3, -1))
            tm = np.isin(np.arange(r0, r0 + T), true_r)[:, None] | np.isin(np.arange(c0, c0 + T), true_c)[None, :]
            thin_mask.append(tm.ravel())
        V = np.concatenate(Vs, 1); G = np.concatenate(Gs, 1); TM = np.concatenate(thin_mask)
        ber = {}
        for k, pl in enumerate('CMY'):
            thr, e = best_thr(V[k].astype(np.float64), G[k])
            et = float(((V[k][TM] > thr) != G[k][TM]).mean()) if TM.any() else None
            eo = float(((V[k][~TM] > thr) != G[k][~TM]).mean())
            ber[pl] = dict(all=e, on_former_thin_cells=et, elsewhere=eo)
        sr, sc = np.abs(np.array(st_r)), np.abs(np.array(st_c))
        res[name] = dict(
            tiles=len(tiles), pitch_y_px=float(np.mean(pys)), pitch_x_px=float(np.mean(pxs)),
            pitch_y_sd=float(np.std(pys)), pitch_x_sd=float(np.std(pxs)),
            row_resid_rms_px=float(np.sqrt(np.mean(np.square(rms_r)))) if rms_r else None,
            col_resid_rms_px=float(np.sqrt(np.mean(np.square(rms_c)))) if rms_c else None,
            row_step_at_lines_px={'n': len(sr), 'median_abs': float(np.median(sr)) if len(sr) else None,
                                  'max_abs': float(sr.max()) if len(sr) else None,
                                  'median_signed': float(np.median(st_r)) if len(sr) else None},
            col_step_at_lines_px={'n': len(sc), 'median_abs': float(np.median(sc)) if len(sc) else None,
                                  'max_abs': float(sc.max()) if len(sc) else None,
                                  'median_signed': float(np.median(st_c)) if len(sc) else None},
            raw_cell_error=ber, cells=int(V.shape[1]), former_thin_cells=int(TM.sum()))
    print('check: measure                       before (scan)      after (output)')
    def f(v, n=3):
        return '-' if v is None else f'{v:.{n}f}'
    b, af = res['before'], res['after']
    rows_ = [('tiles', str(b['tiles']), str(af['tiles'])),
             ('cell pitch y px', f(b['pitch_y_px'], 4), f(af['pitch_y_px'], 4)),
             ('cell pitch x px', f(b['pitch_x_px'], 4), f(af['pitch_x_px'], 4)),
             ('row residual rms px', f(b['row_resid_rms_px']), f(af['row_resid_rms_px'])),
             ('col residual rms px', f(b['col_resid_rms_px']), f(af['col_resid_rms_px'])),
             ('row step at lines, median |J| px', f(b['row_step_at_lines_px']['median_abs']), f(af['row_step_at_lines_px']['median_abs'])),
             ('row step at lines, max |J| px', f(b['row_step_at_lines_px']['max_abs']), f(af['row_step_at_lines_px']['max_abs'])),
             ('col step at lines, median |J| px', f(b['col_step_at_lines_px']['median_abs']), f(af['col_step_at_lines_px']['median_abs'])),
             ('col step at lines, max |J| px', f(b['col_step_at_lines_px']['max_abs']), f(af['col_step_at_lines_px']['max_abs']))]
    for pl in 'CMY':
        rows_.append((f'raw cell error {pl}', f(b['raw_cell_error'][pl]['all'], 5), f(af['raw_cell_error'][pl]['all'], 5)))
        rows_.append((f'  {pl} on former thinned cells', f(b['raw_cell_error'][pl]['on_former_thin_cells'], 5),
                      f(af['raw_cell_error'][pl]['on_former_thin_cells'], 5)))
    for r_ in rows_:
        print(f'  {r_[0]:<36}{r_[1]:>14}{r_[2]:>18}')
    res['region_cells'] = [ra, rb, ca, cb]; res['output_rect'] = [oy, ox, h, w]; res['shift_lines_cells'] = shift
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
    ap.add_argument('--shift-lines-cells', type=int, default=0, help='move every line by K cells (a control)')
    ap.add_argument('--step', choices=['detect', 'apply', 'check'], default=None)
    ap.add_argument('--tiles-cache', default=None, help='detect: an .npz of the tile measurements; read when it '
                    'exists (the tile pass is skipped), else written')
    a = ap.parse_args()
    a.crop = [int(v) for v in a.crop.split(',')] if a.crop else None
    if a.lines is None:
        a.lines = a.out.with_suffix('.lines.json')
    a.workers = max(1, min(a.workers, os.cpu_count() or 1))
    steps = [a.step] if a.step else ['detect', 'apply', 'check']
    for s in steps:
        {'detect': detect, 'apply': apply, 'check': check}[s](a)


if __name__ == '__main__':
    main()
