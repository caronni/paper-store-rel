"""blind.py -- the dropped dot lines of a scan and the scanner's joints, from the pixels alone.

Input: the scan (RGB uint8 TIFF, read by memory map), nothing else.  No ground truth, no line
list, no declared dpi: the TIFF's resolution tag is copied into the output as a report and never
read by the method.  Output: SCAN.blind.lines.json, a line list in the form of the lab's version-2
lists (experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines_v2.py reads it as it is).

The method (the study of 2026-11-12/13 in scratch/typed-11-11/dots-2400/panel-state/experiments/
phase/detect.py, synthetic only, made two-dimensional and run on real pixels):

  1. Bands.  For the column lines the scan is cut into horizontal bands of `band_cells` cells,
     stepping by half a band; for the row lines into vertical bands (the band transposed, so the
     axis of the lines is always the second axis, "along").  One channel (red, which sees cyan)
     or the three channels, whose lattices are aligned and referenced to the mean of their phases.
  2. Per band, the gradient magnitude |d/d(along)| of the band smoothed along by a quarter cell;
     the local tilt of the lattice from the phase of (bottom half x conj top half) at the cell
     frequency; the sheared projection of the gradient onto the along axis in bins of one
     sixteenth of a cell.  The gradient of the cells peaks at the cell boundaries, so the
     projection's component at the cell frequency carries the lattice phase.
  3. The cell pitch.  The start value is the strongest line of the projection's spectrum between
     2.5 and 24 px (on these prints the mirror line, 8.19 px at 2400 dpi).  The device pitch p (the
     cell pitch between steps) is the frequency that makes z^2 flat, z the projection demodulated
     at f and boxed over one cell: a dropped dot steps the phase of z by pi and vanishes in z^2.
     One p per axis for the whole scan: the median over the bands.
  4. Steps.  In z, the coherence loss Q = 1 - |A + B| / (|A| + |B|) of the half windows left and
     right of each bin (L cells each) peaks at a phase step; peaks above a threshold are
     candidates, each re-located by the split that maximises |sum left| + |sum right| between its
     neighbours.  In z^2 the same with long windows finds the steps that are not whole dots
     (joints), including a joint that falls on a dropped line, where z shows almost nothing.
  5. The lattice at each step.  The segment before a step and the segment after it are each
     fitted with their own lattice (offset and pitch, from the cell-boxed phases).  END is the
     boundary of the lattice after the step nearest to the located split plus an eighth of a
     cell (the lab's line position, the end of the thinned cell); START is the boundary of the
     lattice before the step nearest to END - p / 2.  The step is J = p - (END - START), measured
     modulo one cell and read as a loss: one dot (p / 2) for a dropped line, the paper the
     flatbed loses at a joint (about 0.41 p here) for a joint, a dot plus that for a joint on a
     dropped line.  Over a line's bands J's median is taken on the circle.
  6. Tracks and pools.  The steps of consecutive bands are linked by nearness into tracks; the
     strong tracks give the lattice's displacement over the scan.  The candidates of all bands
     are pooled in the lattice frame (a dropped line is straight there) and, what is left, in
     the scan frame (a joint is straight there); every pooled line is measured again in every
     band at its expected position.  A lattice-frame line is a dropped line when its step is a
     dot within the tolerance; it is a joint when its positions scatter less in the scan frame
     than in the lattice frame by a factor 0.6 and its step is not more than a dot; with a step
     of more than a dot by a quarter cell it is a dropped line with a joint on it, and inserts
     both.  A scan-frame line measured in enough bands, with its step visible in the profile
     itself and not only in its square, is a joint whatever its step.  Joints are summarised by
     the lattice they lie on (fitted, not assumed), and are taken on the column axis only (the
     flatbed's sensor runs along scan x); fixed-position lines on the row axis are reported.
  7. Each dropped line's END positions over the bands are smoothed into its polyline; a joint is
     one vertical line at the median of its positions.  Widths: a dropped line n (in scan order)
     inserts round(n w) - round((n - 1) w) px, w = p / 2, as the lab's apply does; a joint
     round(J) px.

Conventions of the output are the lab's: positions in scan px, integer = pixel centre; rows'
points [x, y], cols' points [y, x]; the position is the END of the thinned cell, the first px
whose centre is at or past it belongs after the step.  `page_affine_cells_to_px` is a placeholder
diagonal (the pitches), present because the lab's Lines class reads its signs.
"""
import argparse, hashlib, json, os, pathlib, sys, time
import multiprocessing as mp
import numpy as np

TAU = 2 * np.pi
VERSION = 'e049-blind-1'
K_DOTS = 2          # dots per cell along an axis: the format's (cmy8), known before any page is read

# ----------------------------------------------------------------------------- scan access
def scan_info(path):
    import tifffile
    with tifffile.TiffFile(path) as tf:
        pg = tf.pages[0]
        tag = None
        if 'XResolution' in pg.tags and 'YResolution' in pg.tags:
            xr = pg.tags['XResolution'].value; yr = pg.tags['YResolution'].value
            tag = [xr[0] / xr[1], yr[0] / yr[1]]
        return dict(shape=list(pg.shape), dtype=str(pg.dtype), resolution_tag_dpi=tag,
                    memmappable=bool(pg.is_memmappable))


def open_scan(path):
    import tifffile
    return tifffile.memmap(path, mode='r')


def sha256_file(path, bufsize=1 << 24):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------- 1-D pieces
def boxsum(z, n):
    """centred running sum over n samples, same length."""
    n = max(1, int(round(n)))
    c = np.concatenate([[0], np.cumsum(z)])
    i = np.arange(z.size)
    a = np.clip(i - n // 2, 0, z.size); b = np.clip(i - n // 2 + n, 0, z.size)
    return c[b] - c[a]


def grad_along(img, sigma):
    """|d/d(along)| of the band smoothed along by a Gaussian of sigma px (a band-pass near half the
    cell frequency, where the products that make the cell line come from)."""
    from scipy.ndimage import gaussian_filter1d
    if sigma > 0:
        img = gaussian_filter1d(img, sigma, axis=1, mode='nearest')
    g = np.zeros(img.shape, np.float32)
    g[:, 1:-1] = np.abs(img[:, 2:] - img[:, :-2]) * 0.5
    return g


def blind_f0(g, pmin=2.5, pmax=24.0):
    """the strongest line of the projected gradient's spectrum, pitch in [pmin, pmax] px."""
    P = g.sum(0).astype(np.float64)
    P = P - boxsum(P, 64) / 64.0
    n = P.size
    w = np.hanning(n)
    F = np.abs(np.fft.rfft(P * w, n=4 * n))
    f = np.fft.rfftfreq(4 * n)
    band = (f > 1 / pmax) & (f < 1 / pmin)
    F[~band] = 0
    i = int(np.argmax(F))
    a, b, c = F[i - 1], F[i], F[i + 1]
    d = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
    return float((i + d) / (4 * n))


def estimate_tilt(g, f0, pitch0, chunk_cells=64, deg=1):
    """slope d(along)/d(across) of the lattice lines as a polynomial in x/1e4: the phase of
    (bottom half) x conj(top half) at f0 in chunks along, a weighted fit."""
    H, W = g.shape
    h2 = H // 2
    if h2 < 2 * pitch0:
        return np.zeros(1), 0
    def dem(v):
        x = np.arange(v.size) + 0.5
        n = max(1, int(round(pitch0)))
        vh = v - boxsum(v, n) / n
        return boxsum(vh * np.exp(-1j * TAU * f0 * x), 2 * pitch0)
    Zt = dem(g[:h2].sum(0).astype(np.float64))
    Zb = dem(g[h2:2 * h2].sum(0).astype(np.float64))
    C = Zb * np.conj(Zt)
    cl = max(8, int(round(chunk_cells * pitch0)))
    xs, ts, ws = [], [], []
    for a in range(0, W - cl + 1, cl // 2):
        c = C[a:a + cl].sum()
        amp = np.sqrt((np.abs(Zt[a:a + cl]) ** 2).sum() * (np.abs(Zb[a:a + cl]) ** 2).sum())
        if amp <= 0:
            continue
        xs.append(a + cl / 2); ts.append(-np.angle(c) / (TAU * f0) / h2); ws.append(abs(c) / amp)
    xs, ts, ws = np.array(xs), np.array(ts), np.array(ws)
    if xs.size == 0:
        return np.zeros(1), 0
    good = ws > 0.5 * np.median(ws)
    if good.sum() < deg + 2:
        deg = 0
    if good.sum() == 0:
        return np.zeros(1), 0
    coef = np.polyfit(xs[good] / 1e4, ts[good], deg, w=ws[good])
    res = ts - np.polyval(coef, xs / 1e4)
    mad = 1.4826 * np.median(np.abs(res[good])) + 1e-9
    good &= np.abs(res) < 4 * mad
    if good.sum() >= deg + 2:
        coef = np.polyfit(xs[good] / 1e4, ts[good], deg, w=ws[good])
    return coef, int(good.sum())


def project(g, tilt_coef, b):
    """sheared projection of g onto the along axis: x' = x - t(x) (y - yc), t = polyval(tilt, x/1e4);
    bins of b px, bin j centred at (j + 0.5) b, linear splat."""
    H, W = g.shape
    x = np.arange(W) + 0.5
    t = np.polyval(tilt_coef, x / 1e4) if tilt_coef is not None else np.zeros(W)
    yc = H / 2.0
    nb = int(np.ceil((W + 64) / b)) + 2
    P = np.zeros(nb)
    step = 128
    for r0 in range(0, H, step):
        r1 = min(H, r0 + step)
        y = np.arange(r0, r1) + 0.5
        xp = x[None, :] - t[None, :] * (y[:, None] - yc)
        q = xp / b - 0.5
        i0 = np.floor(q).astype(np.int64); fr = q - i0
        gg = g[r0:r1]
        ok = (i0 >= 0) & (i0 < nb - 1)
        P += np.bincount(i0[ok], weights=(gg * (1 - fr))[ok], minlength=nb)[:nb]
        P += np.bincount(i0[ok] + 1, weights=(gg * fr)[ok], minlength=nb)[:nb]
    return P


def flatten_ends(P, b, W, pitch, guard_cells=3.0):
    """the projection ends where the image ends; replace the bins within guard_cells of either end
    by the median of the next 10 cells inside, so that no artificial step is made there."""
    x = (np.arange(P.size) + 0.5) * b
    g = guard_cells * pitch
    left = x < g; right = x > W - g
    inl = (x >= g) & (x < g + 10 * pitch); inr = (x <= W - g) & (x > W - g - 10 * pitch)
    P = P.copy()
    if inl.any():
        P[left] = np.median(P[inl])
    if inr.any():
        P[right] = np.median(P[inr])
    return P


def demod(P, f, b):
    """complex amplitude at f of P high-passed (minus its running mean over one cell)."""
    x = (np.arange(P.size) + 0.5) * b
    n = max(1, int(round(1.0 / (f * b))))
    Ph = P - boxsum(P, n) / n
    return Ph * np.exp(-1j * TAU * f * x), x


def field_mask(z, b, pitch, frac=0.35, close_cells=16):
    """where the lattice is: the bins whose two-cell amplitude exceeds frac of the field's median,
    restricted to the longest run after gaps of up to close_cells are closed (the paper's edge and
    the backing beyond it carry edges, not a lattice, and lie apart from the field)."""
    a = np.abs(boxsum(z, 2 * pitch / b))
    big = a[a > 0.2 * a.max()] if np.any(a > 0) else np.array([0.0])
    med = np.median(big)
    on = a > frac * med
    if not on.any():
        return on, a, med
    idx = np.flatnonzero(on)
    gap = int(round(close_cells * pitch / b))
    breaks = np.flatnonzero(np.diff(idx) > gap)
    starts = np.r_[idx[0], idx[breaks + 1]]; ends = np.r_[idx[breaks], idx[-1]]
    k = int(np.argmax(ends - starts))
    keep = np.zeros_like(on); keep[starts[k]:ends[k] + 1] = True
    return on & keep, a, med


def refine_f_powk(P, f, b, k=2, lags=(1, 3, 10, 30, 100), pos=None, guard_cells=0.75):
    """device frequency from z boxed over one cell and raised to the k-th power (a dropped dot,
    2 pi / k, vanishes); lag products at growing lags; windows near known steps left out."""
    for lag_cells in lags:
        z, x = demod(P, f, b)
        pitch = 1.0 / f
        zw = boxsum(z, pitch / b)
        m, a, med = field_mask(z, b, pitch)
        if pos is not None and len(pos):
            g = int(round(guard_cells * pitch / b))
            for p in pos:
                m[max(0, p - g):p + g + 1] = False
        zk = np.where(m, zw ** k / np.maximum(np.abs(zw), 1e-12) ** (k - 1), 0)
        lag = int(round(lag_cells * pitch / b))
        if lag >= zk.size // 2:
            break
        c = (zk[lag:] * np.conj(zk[:-lag])).sum()
        df = np.angle(c) / (TAU * k * lag * b)
        f = f + df
    return f


def coherence_Q(z, L):
    c = np.concatenate([[0], np.cumsum(z)])
    i = np.arange(z.size)
    A = c[i] - c[np.clip(i - L, 0, z.size)]
    B = c[np.clip(i + L, 0, z.size)] - c[i]
    sA, sB = np.abs(A), np.abs(B)
    Q = 1 - np.abs(A + B) / np.maximum(sA + sB, 1e-12)
    return Q, sA, sB


def peaks_of(Qm, r, thr):
    from scipy.ndimage import maximum_filter1d
    mx = maximum_filter1d(Qm, 2 * r + 1)
    cand = np.flatnonzero((Qm >= mx) & (Qm > thr))
    out = []
    for i in cand:
        if out and i - out[-1] <= r:
            continue
        out.append(int(i))
    return np.array(out, np.int64)


def detect_steps(z, b, pitch, L_cells, thr, mask):
    L = max(2, int(round(L_cells * pitch / b)))
    Q, sA, sB = coherence_Q(z, L)
    ref = np.median(sA[mask]) if mask.any() else 1.0
    ok = mask & (sA > 0.4 * ref) & (sB > 0.4 * ref)
    Qm = np.where(ok, Q, 0)
    r = max(1, int(0.8 * L))
    return peaks_of(Qm, r, thr), Qm


def relocate(z, idx, b, pitch, lo, hi, guard_cells=1.0, n_iter=2, maxwin_cells=12.0):
    """re-locate each step by the split maximising |sum left| + |sum right| between its neighbours."""
    c = np.concatenate([[0], np.cumsum(z)])
    g = max(1, int(round(guard_cells * pitch / b)))
    pos = np.array(sorted(int(p) for p in idx), np.int64)
    for _ in range(n_iter):
        new = pos.copy()
        for j, p in enumerate(pos):
            mw = int(maxwin_cells * pitch / b)
            a = (pos[j - 1] + g) if j > 0 else lo
            e = (pos[j + 1] - g) if j + 1 < pos.size else hi
            a = max(a, lo, p - mw); e = min(e, hi, p + mw)
            if e - a < 4:
                continue
            s = np.arange(a + 1, e)
            val = np.abs(c[s] - c[a]) + np.abs(c[e] - c[s])
            new[j] = s[int(np.argmax(val))]
        pos = np.array(sorted(new), np.int64)
    return pos


def split_segments(z, pos, b, pitch, lo, hi, thr, min_cells=1.5, guard_cells=0.5, rounds=3):
    """binary segmentation inside each segment between known steps: add the best split when its
    coherence loss exceeds thr (both sides at least min_cells long)."""
    c = np.concatenate([[0], np.cumsum(z)])
    m = max(2, int(round(min_cells * pitch / b))); g = max(1, int(round(guard_cells * pitch / b)))
    pos = sorted(int(p) for p in pos)
    for _ in range(rounds):
        edges = [lo] + pos + [hi]
        added = []
        for i in range(len(edges) - 1):
            a = edges[i] + (g if i > 0 else 0); e = edges[i + 1] - (g if i + 1 < len(edges) - 1 else 0)
            if e - a < 2 * m + 2:
                continue
            s_ = np.arange(a + m, e - m)
            Lh = c[s_] - c[a]; R = c[e] - c[s_]
            val = np.abs(Lh) + np.abs(R)
            j = int(np.argmax(val))
            q = 1 - abs(Lh[j] + R[j]) / max(val[j], 1e-12)
            if q > thr:
                added.append(int(s_[j]))
        if not added:
            break
        pos = sorted(pos + added)
    return np.array(pos, np.int64)


def zk_masked(z, pos, b, pitch, k, lo, hi, guard_cells=1.5):
    zw = boxsum(z, pitch / b)
    zk = zw ** k / np.maximum(np.abs(zw), 1e-12) ** (k - 1)
    w = np.zeros(zk.size, bool); w[lo:hi] = True
    g = int(round(guard_cells * pitch / b))
    for p in pos:
        w[max(0, p - g):p + g + 1] = False
    return np.where(w, zk, 0)


def detect_ksteps(z, pos, b, pitch, k, lo, hi, L_cells=32, thr=0.12):
    """steps that are NOT whole dots: in z^k a dropped dot (2 pi / k) vanishes, a joint stays."""
    zk = zk_masked(z, pos, b, pitch, k, lo, hi)
    L = int(min(L_cells, max(4.0, (hi - lo) * b / pitch / 4)) * pitch / b)
    Q, sA, sB = coherence_Q(zk, L)
    inside = np.zeros(zk.size, bool); inside[lo:hi] = True
    ref = np.median(sA[inside & (sA > 0)]) if np.any(inside & (sA > 0)) else 1.0
    ok = inside & (sA > 0.4 * ref) & (sB > 0.4 * ref)
    Qm = np.where(ok, Q, 0)
    r = max(1, int(0.8 * L))
    idx = peaks_of(Qm, r, thr)
    if idx.size:
        idx = relocate(zk, idx, b, pitch, lo, hi, guard_cells=2.0, maxwin_cells=L_cells)
    c = np.concatenate([[0], np.cumsum(zk)])
    out = []
    for j, p in enumerate(idx):
        a = idx[j - 1] if j > 0 else lo; e = idx[j + 1] if j + 1 < idx.size else hi
        a = max(a, p - 4 * L); e = min(e, p + 4 * L)
        A = c[p] - c[a]; B = c[e] - c[p]
        out.append((int(p), float(np.angle(B * np.conj(A))), float(Qm[p])))
    return out


def flat_refine_powk(P, f, b, k, pos, cuts, lo, hi, guard_cells=1.5, span=2e-3):
    """f that makes the segments of z^k between the non-dot steps flat."""
    pitch = 1.0 / f
    z, x = demod(P, f, b)
    zk = zk_masked(z, pos, b, pitch, k, lo, hi, guard_cells)
    g = int(round(guard_cells * pitch / b))
    cuts = [lo] + sorted(int(p) for p in cuts) + [hi]
    segs = [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1) if cuts[i + 1] - cuts[i] > 4 * g]
    q = max(1, int(round(0.25 * pitch / b)))
    n_q = zk.size // q
    zq = zk[:n_q * q].reshape(n_q, q).sum(1); xq = x[:n_q * q].reshape(n_q, q).mean(1)
    seg_id = np.full(n_q, -1, np.int64)
    for i, (a, e) in enumerate(segs):
        seg_id[a // q:e // q] = i
    ok = seg_id >= 0
    zq, xq, seg_id = zq[ok], xq[ok], seg_id[ok]
    nseg = len(segs)
    if nseg == 0 or zq.size < 8:
        return f, 0
    for it in range(4):
        ds = np.linspace(-span, span, 41) * f
        E = np.exp(-1j * TAU * k * np.outer(ds, xq - xq.mean()))
        vals = np.zeros(ds.size)
        for i in range(nseg):
            m = seg_id == i
            if m.any():
                vals += np.abs(E[:, m] @ zq[m]) ** 2
        j = int(np.argmax(vals)); sub = 0.0
        if 0 < j < ds.size - 1:
            A, B, C = vals[j - 1], vals[j], vals[j + 1]
            den = A - 2 * B + C
            sub = 0.5 * (A - C) / den if den != 0 else 0.0
        d = ds[j] + sub * (ds[1] - ds[0])
        zq = zq * np.exp(-1j * TAU * k * d * (xq - xq.mean())); f = f + d
        span = span / 8
    return f, nseg


def segment_lattice(z, b, f, a, e, x_eval, pitch):
    """the lattice of the segment of bins [a, e) evaluated at x_eval (px): the boundary offset of
    each cell-boxed sample about the segment's mean phase, fitted linearly against position (the
    segment's own pitch), so that a local scale differing from the global one does not bend the
    extrapolation to the step.  Returns (a boundary position near x_eval, the local pitch, the
    mean amplitude per bin, the number of bins), or None."""
    if e <= a + 2:
        return None
    zs = z[a:e]
    ref = zs.sum()
    if abs(ref) <= 0:
        return None
    n1 = max(1, int(round(pitch / b)))
    zw = boxsum(zs, n1)
    idx = np.arange(n1 // 2, zs.size - n1 // 2, n1)
    if idx.size < 2:
        xb = -np.angle(ref) / TAU / f
        return float(nearest_boundary(xb, pitch, x_eval)), float(pitch), float(abs(ref) / (e - a)), int(e - a)
    zc = zw[idx]
    w = np.abs(zc)
    d = -np.angle(zc * np.conj(ref)) / TAU / f           # boundary offset of each cell about the mean
    x = (a + idx + 0.5) * b
    X = x - x_eval
    W = w.sum()
    if W <= 0:
        return None
    mx = (w * X).sum() / W; md = (w * d).sum() / W
    var = (w * (X - mx) ** 2).sum()
    slope = (w * (X - mx) * (d - md)).sum() / var if var > 0 else 0.0
    d0 = md - slope * mx                                  # the offset at x_eval
    xb = -np.angle(ref) / TAU / f + d0
    p_local = pitch * (1 + slope)
    return float(nearest_boundary(xb, pitch, x_eval)), float(p_local), float(abs(ref) / (e - a)), int(e - a)


def nearest_boundary(xb, pitch, x):
    return xb + np.round((x - xb) / pitch) * pitch


# ----------------------------------------------------------------------------- one band
def band_analysis(imgs, p_global=None, k=2, thr=0.4, thr_k=0.12, tilt=True, L_k=32):
    """One band [across, along] per channel (float32, red first).  Returns the band's steps and
    lattice.  With p_global the device pitch is fixed (pass 2); without it the band estimates its
    own from the first channel."""
    imgs = [im.astype(np.float32) for im in imgs]
    img = imgs[0]
    out = {}
    if p_global is None:
        f0 = blind_f0(grad_along(img, 1.0))
        out['f0_blind_pitch'] = 1 / f0
    else:
        f0 = 1.0 / p_global
    p0 = 1.0 / f0
    gs = [grad_along(im, 0.25 * p0) for im in imgs]
    g = gs[0]
    b = p0 / 16.0
    coef = np.zeros(1); ntilt = 0
    if tilt and g.shape[0] >= 8 * p0:
        coef, ntilt = estimate_tilt(g, f0, p0)
    Ps = [flatten_ends(project(gc, coef, b), b, gc.shape[1], p0) for gc in gs]
    P = Ps[0]
    if p_global is None:
        f = refine_f_powk(P, f0, b, k)
        if tilt and g.shape[0] >= 8 * p0:
            coef, ntilt = estimate_tilt(g, f, 1 / f)
            Ps = [flatten_ends(project(gc, coef, b), b, gc.shape[1], 1 / f) for gc in gs]
            P = Ps[0]
    else:
        f = f0
    out['tilt_coef'] = coef.tolist(); out['tilt_n'] = ntilt
    n_it = 6 if p_global is None else 3
    pos = np.array([], np.int64); kst = []; phases = [0.0]
    for it in range(n_it):
        pitch = 1 / f
        zs = [demod(Pc, f, b)[0] for Pc in Ps]
        z, phases = combine_channels(zs, b, pitch)
        x = (np.arange(z.size) + 0.5) * b
        mask, amp, med = field_mask(z, b, pitch)
        on = np.flatnonzero(mask)
        if on.size < 8:
            return dict(empty=True, reason='no field in band')
        lo, hi = int(on[0]), int(on[-1])
        idx, _ = detect_steps(z, b, pitch, 2.0, 1.25 * thr, mask)
        if idx.size > 3:
            sp = np.median(np.diff(idx)) * b / pitch
            Lc = float(np.clip(0.25 * sp, 1.5, 3.0))
        else:
            Lc = 3.0
        idx, Q = detect_steps(z, b, pitch, Lc, thr, mask)
        pos = relocate(z, idx, b, pitch, lo, hi) if idx.size else idx
        pos = split_segments(z, pos, b, pitch, lo, hi, thr)
        pos = relocate(z, pos, b, pitch, lo, hi) if pos.size else pos
        if p_global is None and it < 3:
            f = refine_f_powk(P, f, b, k, pos=pos)
            continue
        kst = detect_ksteps(z, pos, b, pitch, k, lo, hi, L_cells=L_k, thr=thr_k)
        if p_global is None and it < n_it - 1:
            sp = np.median(np.diff(pos)) * b / pitch if pos.size > 3 else 99.0
            f, nseg = flat_refine_powk(P, f, b, k, pos, [q[0] for q in kst], lo, hi,
                                       guard_cells=float(np.clip(0.25 * sp, 0.5, 1.5)))
    pitch = 1 / f
    # the lattice before and after each step from the segments' own fits; START, END, J
    g1 = max(1, int(round(0.75 * pitch / b)))          # bins left out beside a step
    edges = [lo] + [int(p) for p in pos] + [hi]
    steps = []
    for j, p in enumerate(pos):
        a0 = edges[j] + (g1 if j > 0 else 0); a1 = p - g1
        e0 = p + g1; e1 = edges[j + 2] - (g1 if j + 2 < len(edges) - 1 else 0)
        xs = (p + 0.5) * b
        sb = segment_lattice(z, b, f, a0, a1, xs, pitch); sa = segment_lattice(z, b, f, e0, e1, xs, pitch)
        rec = dict(pos=xs, Q=float(Q[p]) if p < Q.size else 0.0)
        if sb is None or sa is None:
            rec.update(start=None, end=None, J=None, ampA=None, ampB=None, lenA=None, lenB=None, pA=None, pB=None)
        else:
            end = float(nearest_boundary(sa[0], pitch, xs + pitch / 8))
            start = float(nearest_boundary(sb[0], pitch, end - pitch / 2))
            rec.update(start=start, end=end, J=float(pitch - (end - start)),
                       ampA=sb[2], ampB=sa[2], lenA=sb[3] * b / pitch, lenB=sa[3] * b / pitch, pA=sb[1], pB=sa[1])
        steps.append(rec)
    out.update(pitch=float(pitch), f=float(f), b=float(b), L_cells=Lc, field_bins=(lo, hi),
               field_px=((lo + 0.5) * b, (hi + 0.5) * b), plateau=float(med), channel_phases=phases,
               steps=steps,
               ksteps=[dict(pos=float((q[0] + 0.5) * b), dphik=q[1], Q=q[2]) for q in kst],
               z=z.astype(np.complex64))
    return out


# ----------------------------------------------------------------------------- bands of a scan
def band_extent(H, pitch, band_cells, step_cells):
    """the bands' [start, stop) along the across axis."""
    size = int(round(band_cells * pitch)); step = int(round(step_cells * pitch))
    starts = list(range(0, max(1, H - size + 1), step))
    if starts and starts[-1] + size < H - step // 2:
        starts.append(H - size)
    return [(s, min(H, s + size)) for s in starts]


def read_band(m, axis, s, e, channel):
    """axis 'cols' (column lines, along = x): rows s:e; axis 'rows' (row lines, along = y):
    columns s:e, transposed.  channel 'r' | 'g' | 'b' | 'rgb'.  Returns a list of [across, along]
    float32 images, one per channel used (red first: it sees cyan and is the reference)."""
    ch = {'r': [0], 'g': [1], 'b': [2], 'rgb': [0, 1, 2]}[channel]
    if axis == 'cols':
        blk = np.asarray(m[s:e, :, :])
    else:
        blk = np.asarray(m[:, s:e, :]).transpose(1, 0, 2)
    return [np.ascontiguousarray(blk[:, :, c]).astype(np.float32) for c in ch]


def combine_channels(zs, b, pitch):
    """the demodulated profiles of the channels summed after each is turned by the constant phase
    that aligns its lattice with the first channel's (the planes' registration offsets), then the
    sum turned to the circular mean of the three channels' phases: its boundaries are the mean of
    the planes' boundaries (the raster's cell edge as a template over all planes sees it), not the
    first channel's, and it carries the signal of all three."""
    z0 = zs[0]
    if len(zs) == 1:
        return z0, [0.0]
    out = z0.copy(); phases = [0.0]
    n1 = max(1, int(round(pitch / b)))
    w0 = boxsum(z0, n1)
    for zc in zs[1:]:
        wc = boxsum(zc, n1)
        c = (wc * np.conj(w0)).sum()
        d = float(np.angle(c)) if abs(c) > 0 else 0.0
        out += zc * np.exp(-1j * d); phases.append(d)
    d_mean = float(np.angle(np.exp(1j * np.array(phases)).sum()))
    return out * np.exp(1j * d_mean), phases


_G = {}


def _init(path):
    _G['m'] = open_scan(path)


def _band_job(args):
    axis, s, e, channel, p_global, k, thr, thr_k = args
    imgs = read_band(_G['m'], axis, s, e, channel)
    r = band_analysis(imgs, p_global=p_global, k=k, thr=thr, thr_k=thr_k)
    r['band'] = [s, e]; r['centre'] = 0.5 * (s + e - 1)
    return r


def run_bands(path, axis, bands, channel, p_global, workers, k=2, thr=0.4, thr_k=0.12):
    jobs = [(axis, s, e, channel, p_global, k, thr, thr_k) for s, e in bands]
    if workers <= 1:
        _init(path)
        return [_band_job(j) for j in jobs]
    ctx = mp.get_context('spawn')
    with ctx.Pool(workers, initializer=_init, initargs=(path,)) as pool:
        return list(pool.imap(_band_job, jobs, chunksize=1))


# ----------------------------------------------------------------------------- tracks
def lpos(s):
    """a candidate's linking position: the raw split position (the lattice-snapped END is tighter
    for a dropped line but jumps by a cell in some bands and sawtooths at a joint)."""
    return s['pos']


def _predict(items, bres, at_band, n_fit=12, max_slope_px_per_band=2.0):
    """the position a track predicts at band at_band: the median of its last 5 positions moved by
    a robust slope (the median of the pairwise slopes over its last n_fit points, clamped to
    max_slope_px_per_band) from their median band; without 4 points, the median alone."""
    pts = items[-n_fit:]
    v5 = np.array([lpos(s) for _, s in items[-5:]]); b5 = np.array([b for b, _ in items[-5:]], float)
    med_v = float(np.median(v5)); med_b = float(np.median(b5))
    if len(pts) >= 4:
        bi = np.array([b for b, _ in pts], float); v = np.array([lpos(s) for _, s in pts])
        sl = [(v[j] - v[i]) / (bi[j] - bi[i]) for i in range(len(pts)) for j in range(i + 1, len(pts)) if bi[j] > bi[i]]
        slope = float(np.clip(np.median(sl), -max_slope_px_per_band, max_slope_px_per_band)) if sl else 0.0
        return med_v + slope * (at_band - med_b)
    return med_v


def band_candidates(r, pitch, with_k=True):
    """the step candidates of one band, one per cell: the z-steps, and (with_k) the z^2-only steps
    that lie no closer than two cells to a z-step; of two within a cell the z-step is kept, then
    the larger Q."""
    cand = [dict(s, k=False) for s in r['steps']]
    if with_k:
        for q in r['ksteps']:
            if not any(abs(q['pos'] - s['pos']) < 2.0 * pitch for s in r['steps']):
                cand.append(dict(pos=q['pos'], Q=q['Q'], start=None, end=None, J=None, ampA=None, ampB=None,
                                 lenA=None, lenB=None, pA=None, pB=None, dphik=q['dphik'], k=True))
    cand.sort(key=lambda s: s['pos'])
    dd = []
    for s in cand:
        if dd and s['pos'] - dd[-1]['pos'] < 1.0 * pitch:
            a = dd[-1]
            if (a['k'] and not s['k']) or (a['k'] == s['k'] and s['Q'] > a['Q']):
                dd[-1] = s
        else:
            dd.append(s)
    return dd


def link_tracks(bres, pitch, tol_cells=0.75, max_gap=3, merge_gap=60, with_k=False, exclude=None):
    """steps of consecutive bands linked by nearness of their raw split positions into fragments
    (a gap of up to max_gap bands bridged; an established track of 10 or more points is served
    before a younger one), then fragments merged when one's extrapolation meets the other's start
    within tol_cells over a gap of up to merge_gap bands, and tracks that overlap in bands and agree
    in position joined.  `exclude`: per band, positions (px) within a cell of which no candidate is
    used.  Each track: a sorted list of (band index, step record)."""
    tol = tol_cells * pitch
    done = []; open_tracks = []
    for bi, r in enumerate(bres):
        if r.get('empty'):
            continue
        cand = band_candidates(r, pitch, with_k)
        if exclude is not None and len(exclude[bi]):
            ex = np.asarray(exclude[bi])
            cand = [s for s in cand if np.min(np.abs(ex - s['pos'])) > 1.0 * pitch]
        pairs = []
        for ti, t in enumerate(open_tracks):
            pred = _predict(t['items'], bres, bi)
            for ci, s in enumerate(cand):
                d = abs(lpos(s) - pred)
                if d < tol:
                    pairs.append((-min(len(t['items']), 10), d, ti, ci))
        pairs.sort()
        taken_t = set(); used = set()
        for _, d, ti, ci in pairs:
            if ti in taken_t or ci in used:
                continue
            open_tracks[ti]['items'].append((bi, cand[ci])); open_tracks[ti]['last_band'] = bi
            taken_t.add(ti); used.add(ci)
        for ci, s in enumerate(cand):
            if ci not in used:
                open_tracks.append(dict(items=[(bi, s)], last_band=bi))
        still = []
        for t in open_tracks:
            (done if bi - t['last_band'] > max_gap else still).append(t)
        open_tracks = still
    frags = [t for t in done + open_tracks if len(t['items']) >= 3]
    for t in frags:
        t['items'].sort(key=lambda it: it[0])
    # merge fragments end to start by extrapolation
    changed = True
    while changed:
        changed = False
        frags.sort(key=lambda t: t['items'][0][0])
        firsts = np.array([t['items'][0][0] for t in frags])
        alive = [True] * len(frags)
        for i, t in enumerate(frags):
            if not alive[i]:
                continue
            last = t['items'][-1][0]
            j0 = int(np.searchsorted(firsts, last + 1)); j1 = int(np.searchsorted(firsts, last + merge_gap, side='right'))
            best = None
            for j in range(j0, j1):
                if not alive[j] or j == i:
                    continue
                u = frags[j]
                gap = u['items'][0][0] - last
                d = abs(_predict(t['items'], bres, u['items'][0][0], n_fit=20) - lpos(u['items'][0][1]))
                if d < tol and (best is None or (gap, d) < best[:2]):
                    best = (gap, d, j)
            if best is not None:
                j = best[2]
                t['items'] = t['items'] + frags[j]['items']; alive[j] = False; changed = True
                last = t['items'][-1][0]
        frags = [t for t, a in zip(frags, alive) if a]
    # tracks that overlap in bands and agree in position are one (the shorter folded into the longer)
    frags.sort(key=lambda t: -len(t['items']))
    kept = []
    for t in frags:
        bt = np.array([b for b, _ in t['items']]); pt = np.array([lpos(s) for _, s in t['items']])
        dup = None
        for u in kept:
            bu = np.array([b for b, _ in u['items']]); pu = np.array([lpos(s) for _, s in u['items']])
            if bt[0] > bu[-1] or bt[-1] < bu[0]:
                continue
            inside = (bt >= bu[0]) & (bt <= bu[-1])
            if inside.sum() < 3:
                continue
            d = np.median(np.abs(pt[inside] - np.interp(bt[inside], bu, pu)))
            if d < tol:
                dup = u; break
        if dup is None:
            kept.append(t)
        else:
            pos_u = {b: s for b, s in dup['items']}
            for b, s in t['items']:
                if b not in pos_u or (pos_u[b]['k'] and not s['k']) or (pos_u[b]['k'] == s['k'] and s['Q'] > pos_u[b]['Q']):
                    pos_u[b] = s
            dup['items'] = sorted(pos_u.items())
    return kept


def robust_smooth(bc, v, half=4, deg=2, reject=2.5):
    """a local polynomial of degree deg over +-half points about each point, with outliers
    (residual beyond reject MAD) rejected once; returns the smoothed values and the residual rms."""
    bc = np.asarray(bc, float); v = np.asarray(v, float)
    n = v.size
    if n <= deg + 1:
        return v.copy(), 0.0
    out = np.empty(n)
    keep = np.ones(n, bool)
    for pas in range(2):
        for i in range(n):
            a = max(0, i - half); e = min(n, i + half + 1)
            idx = np.arange(a, e)[keep[a:e]]
            if idx.size <= deg + 1:
                idx = np.arange(a, e)
            d = min(deg, idx.size - 1)
            c = np.polyfit(bc[idx] - bc[i], v[idx], d)
            out[i] = c[-1]
        res = v - out
        mad = 1.4826 * np.median(np.abs(res[keep])) + 1e-9
        keep = np.abs(res) < reject * mad
    rms = float(np.sqrt(np.mean((v - out)[keep] ** 2))) if keep.any() else 0.0
    return out, rms


def track_arrays(t, bres):
    bands = np.array([b for b, _ in t['items']])
    pos = np.array([s['pos'] for _, s in t['items']])
    ends = np.array([s['end'] if s['end'] is not None else np.nan for _, s in t['items']])
    J = np.array([s['J'] if s['J'] is not None else np.nan for _, s in t['items']])
    bc = np.array([bres[b]['centre'] for b in bands])
    return bands, pos, ends, J, bc


def strong_tracks(tracks, bres, n_field, min_support=0.6):
    """the tracks with support in at least min_support of the bands with field, with their arrays."""
    out = []
    for t in tracks:
        bands, pos, ends, J, bc = track_arrays(t, bres)
        if bands.size < min_support * n_field or np.isfinite(ends).sum() < 10:
            continue
        ok = np.isfinite(ends)
        sm, rms = robust_smooth(bc[ok], ends[ok])
        out.append(dict(bands=bands, pos=pos, ends=ends, J=J, bc=bc, ok=ok, smooth=sm, rms=rms,
                        J_med=float(np.nanmedian(J)), x_med=float(np.median(sm))))
    return out


class TrackDisplacement:
    """D(x, band): how far the lattice's lines lie from straight lines at that band, interpolated
    across the axis between the strong dropped lines (each one's smoothed END about its median),
    constant beyond the first and the last of them, zero with none."""
    def __init__(self, strong, n_bands):
        self.n = n_bands
        self.xs = np.array(sorted(s['x_med'] for s in strong))
        order = np.argsort([s['x_med'] for s in strong])
        self.d = np.full((n_bands, len(strong)), np.nan)
        for j, i in enumerate(order):
            s = strong[i]
            self.d[s['bands'][s['ok']], j] = s['smooth'] - s['x_med']
        # fill the bands a line misses from its neighbours along the band axis
        for j in range(len(strong)):
            col = self.d[:, j]; ok = np.isfinite(col)
            if ok.sum() >= 2:
                self.d[~ok, j] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), col[ok])
            else:
                self.d[:, j] = 0.0

    def __call__(self, x, band):
        if self.xs.size == 0:
            return 0.0 if np.isscalar(x) else np.zeros(np.shape(x))
        row = self.d[band]
        return np.interp(x, self.xs, row)


class TiltDisplacement:
    """D(x, band): how far the lattice's lines at along-position x lie, at that band, from where
    they lie on average over the bands.  Built from the bands' own tilt estimates (the slope of
    the lattice lines within each band, a polynomial in x), integrated along the across axis from
    band to band and centred; no tracking is needed, so a rotated page is as good as a straight
    one.  The strong tracks, when there are enough, are compared against it and reported."""
    def __init__(self, bres, pitch):
        self.n = len(bres)
        self.centres = np.array([r.get('centre', np.nan) for r in bres], float)
        self.coefs = [np.array(r['tilt_coef']) if not r.get('empty') and r.get('tilt_coef') is not None else None for r in bres]
        ok = [c is not None for c in self.coefs]
        # fill missing bands' tilts from their neighbours
        last = None
        for i in range(self.n):
            if self.coefs[i] is None and last is not None:
                self.coefs[i] = last
            elif self.coefs[i] is not None:
                last = self.coefs[i]
        for i in range(self.n - 1, -1, -1):
            if self.coefs[i] is None and last is not None:
                self.coefs[i] = last
        self.ok = ok
        self.xs = np.linspace(0, 1e5, 2)      # not used by this field; kept for the record
        self._cache = {}

    def _profile(self, x):
        """D over the bands at along-position x (a float)."""
        key = round(float(x), 1)
        if key in self._cache:
            return self._cache[key]
        t = np.array([float(np.polyval(c, x / 1e4)) if c is not None else 0.0 for c in self.coefs])
        y = self.centres
        d = np.zeros(self.n)
        for i in range(1, self.n):
            dy = y[i] - y[i - 1] if np.isfinite(y[i]) and np.isfinite(y[i - 1]) else 0.0
            d[i] = d[i - 1] + 0.5 * (t[i] + t[i - 1]) * dy
        d -= np.mean(d[self.ok]) if any(self.ok) else 0.0
        if len(self._cache) > 4096:
            self._cache.clear()
        self._cache[key] = d
        return d

    def refine(self, strong, min_lines=10):
        """a per-band correction from the strong tracks: the median over them, per band, of their
        smoothed position less their median position less this field, smoothed over the bands;
        the integrated tilt drifts (a random walk of the bands' tilt errors), the tracks pin it."""
        if len(strong) < min_lines:
            self.corr = np.zeros(self.n); self.n_refine = 0
            return
        R = np.full((self.n, len(strong)), np.nan)
        for j, st in enumerate(strong):
            bb = st['bands'][st['ok']]
            R[bb, j] = st['smooth'] - st['x_med'] - np.array([self(st['x_med'], b) for b in bb])
        c = np.nanmedian(R, axis=1)
        ok = np.isfinite(c)
        if ok.sum() >= 3:
            c[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), c[ok])
            sm, _ = robust_smooth(np.arange(self.n), c, half=3, deg=1)
            self.corr = sm - np.mean(sm)
        else:
            self.corr = np.zeros(self.n)
        self.n_refine = len(strong)
        self._cache.clear()

    def __call__(self, x, band):
        corr = getattr(self, 'corr', None)
        c = corr[band] if corr is not None else 0.0
        if np.isscalar(x):
            return float(self._profile(x)[band]) + c
        x = np.asarray(x, float)
        return np.array([self._profile(float(v))[band] for v in x]) + c


def pooled_lines(bres, pitch, frame, n_field, min_support, with_k, bin_px=1.0, win_cells=0.75, exclude=None):
    """lines by pooling every band's candidates in one frame: 'lattice' (u = pos - D) or 'scan'
    (u = pos).  A histogram of u (Q-weighted) smoothed over +-win is searched for peaks; a peak is a
    line when candidates within +-win_cells of it come from at least min_support of the bands with
    field.  Returns the lines with their per-band candidates.  `frame` is callable: frame(pos, band)
    -> u.  `exclude`: per band, positions near which no candidate is pooled."""
    W = max(r.get('field_px', (0, 0))[1] for r in bres if not r.get('empty')) + 4 * pitch
    nb = int(W / bin_px) + 2
    H = np.zeros(nb)
    items = []          # (band, u, candidate)
    for bi, r in enumerate(bres):
        if r.get('empty'):
            continue
        cand = band_candidates(r, pitch, with_k)
        if exclude is not None and len(exclude[bi]):
            ex = np.asarray(exclude[bi])
            cand = [s for s in cand if np.min(np.abs(ex - s['pos'])) > 1.0 * pitch]
        for s in cand:
            u = float(frame(s['pos'], bi))
            j = int(u / bin_px)
            if 0 <= j < nb:
                H[j] += max(0.05, s['Q']) if not s['k'] else 0.5 * max(0.05, s['Q'])
                items.append((bi, u, s))
    win = int(round(win_cells * pitch / bin_px))
    Hs = boxsum(H, 2 * win + 1)
    from scipy.ndimage import maximum_filter1d
    mx = maximum_filter1d(Hs, 2 * win + 1)
    peaks = np.flatnonzero((Hs >= mx) & (Hs > 0))
    us = np.array([it[1] for it in items]); bs = np.array([it[0] for it in items])
    lines = []
    taken = np.zeros(len(items), bool)
    for pk in sorted(peaks, key=lambda j: -Hs[j]):
        u0 = (pk + 0.5) * bin_px
        sel = np.flatnonzero((np.abs(us - u0) < win_cells * pitch) & ~taken)
        if sel.size == 0:
            continue
        # one candidate per band: the nearest to the peak
        best = {}
        for i in sel:
            b = bs[i]
            if b not in best or abs(us[i] - u0) < abs(us[best[b]] - u0):
                best[b] = i
        support = len(best) / max(1, n_field)
        if support < min_support:
            continue
        idx = np.array(sorted(best.values()))
        taken[idx] = True
        u_med = float(np.median(us[idx]))
        lines.append(dict(u=u_med, support=support, items=[(int(bs[i]), items[i][2]) for i in idx]))
    lines.sort(key=lambda l: l['u'])
    return lines


def line_record(l, bres, pitch, frame=None):
    """a pooled line's arrays and statistics."""
    bands = np.array([b for b, _ in l['items']])
    pos = np.array([s['pos'] for _, s in l['items']])
    ends = np.array([s['end'] if s['end'] is not None else np.nan for _, s in l['items']])
    J = np.array([s['J'] if s['J'] is not None else np.nan for _, s in l['items']])
    isk = np.array([bool(s['k']) for _, s in l['items']])
    bc = np.array([bres[b]['centre'] for b in bands])
    rec = dict(bands=bands, pos=pos, ends=ends, J=J, isk=isk, bc=bc, support=l['support'], u=l['u'],
               n_found=int(bands.size), n_z=int((~isk).sum()),
               J_med=float(np.nanmedian(J)) if np.isfinite(J).any() else float('nan'),
               J_mad=float(1.4826 * np.nanmedian(np.abs(J - np.nanmedian(J)))) if np.isfinite(J).any() else float('nan'),
               pos_med=float(np.median(pos)), pos_mad=float(1.4826 * np.median(np.abs(pos - np.median(pos)))))
    ok = np.isfinite(ends)
    if ok.sum() >= 3:
        sm, rms = robust_smooth(bc[ok], ends[ok])
        rec.update(end_bands=bands[ok], end_bc=bc[ok], end_smooth=sm, end_rms=rms, end_raw=ends[ok])
    else:
        rec.update(end_bands=bands[ok], end_bc=bc[ok], end_smooth=ends[ok], end_rms=float('nan'), end_raw=ends[ok])
    return rec


def measure_at(r, x_e, others, pitch, L_cells=6.0, search_cells=1.0, guard_cells=0.75, seg_cells=12.0):
    """the step of one band at an expected position x_e (px): the split within +-search_cells of
    x_e that maximises |sum left| + |sum right| over L_cells on each side (bounded by the nearest
    other line and the field), its coherence loss Q, and the lattice before and after it from the
    segments' own fits: START, END, J.  `others`: the other lines' positions in this band (px)."""
    z = r['z']; b = r['b']; f = r['f']; lo, hi = r['field_bins']
    s0 = int(round(x_e / b - 0.5))
    others = np.asarray(others, float)
    left = others[others < x_e]; right = others[others > x_e]
    g = int(round(guard_cells * pitch / b))
    lo_b = max(lo, int((left.max() / b)) + g) if left.size else lo
    hi_b = min(hi, int((right.min() / b)) - g) if right.size else hi
    if hi_b - lo_b < 4 * g or s0 <= lo_b or s0 >= hi_b:
        return None
    c = np.concatenate([[0], np.cumsum(z)])
    L = int(round(L_cells * pitch / b)); w = int(round(search_cells * pitch / b))
    ss = np.arange(max(lo_b + 2, s0 - w), min(hi_b - 2, s0 + w) + 1)
    if ss.size == 0:
        return None
    A = c[ss] - c[np.maximum(ss - L, lo_b)]; B = c[np.minimum(ss + L, hi_b)] - c[ss]
    val = np.abs(A) + np.abs(B)
    # the same split statistic on z^2 (boxed over a cell, amplitude kept linear): a dropped dot
    # vanishes there, a joint stays, and a joint lying on a dropped line shows only there
    n1 = max(1, int(round(pitch / b)))
    zw = boxsum(z, n1)
    z2 = zw * zw / np.maximum(np.abs(zw), 1e-12)
    c2 = np.concatenate([[0], np.cumsum(z2)])
    L2 = int(round(2 * L_cells * pitch / b))
    A2 = c2[ss] - c2[np.maximum(ss - L2, lo_b)]; B2 = c2[np.minimum(ss + L2, hi_b)] - c2[ss]
    val2 = np.abs(A2) + np.abs(B2)
    Qs = 1 - np.abs(A + B) / np.maximum(val, 1e-12)
    Q2s = 1 - np.abs(A2 + B2) / np.maximum(val2, 1e-12)
    # the split: the largest coherent sum in z; where z shows no step (a joint on a dropped line)
    # the largest in z^2
    j = int(np.argmax(val))
    if Qs[j] < 0.25 and np.max(Q2s) >= 0.15:
        j = int(np.argmax(val2))
    sb = int(ss[j])
    Q = float(Qs[j]); Q2 = float(Q2s[j])
    xs = (sb + 0.5) * b
    seg = int(round(seg_cells * pitch / b))
    a0 = max(lo_b, sb - g - seg); a1 = sb - g; e0 = sb + g; e1 = min(hi_b, sb + g + seg)
    SB = segment_lattice(z, b, f, a0, a1, xs, pitch); SA = segment_lattice(z, b, f, e0, e1, xs, pitch)
    amp_ref = r['plateau'] / max(1.0, 2 * pitch / b)          # the field's amplitude per bin
    rec = dict(pos=xs, Q=Q, Q2=Q2, ampA=float(abs(A[j])) / max(1, min(L, sb - lo_b)), ampB=float(abs(B[j])) / max(1, min(L, hi_b - sb)),
               amp_ref=float(amp_ref))
    if SB is None or SA is None:
        rec.update(start=None, end=None, J=None)
        return rec
    end = float(nearest_boundary(SA[0], pitch, xs + pitch / 8))
    start = float(nearest_boundary(SB[0], pitch, end - pitch / 2))
    rec.update(start=start, end=end, J=float(pitch - (end - start)), pA=SB[1], pB=SA[1])
    return rec


def measure_line(bres, pitch, expected, others_fn, q_min=0.25):
    """one line measured in every band at its expected position; expected(band) -> px or None,
    others_fn(band) -> the other lines' px there.  Returns the line's per-band arrays and stats."""
    bands = []; recs = []
    for bi, r in enumerate(bres):
        if r.get('empty'):
            continue
        x_e = expected(bi)
        if x_e is None:
            continue
        m = measure_at(r, x_e, others_fn(bi), pitch)
        if m is None or m['end'] is None:
            continue
        if m['Q'] < q_min and m['Q2'] < 0.15:
            continue
        if min(m['ampA'], m['ampB']) < 0.25 * m['amp_ref']:
            continue
        bands.append(bi); recs.append(m)
    bands = np.array(bands, np.int64)
    if bands.size == 0:
        return dict(bands=bands, n_meas=0)
    pos = np.array([m['pos'] for m in recs]); ends = np.array([m['end'] for m in recs]); J = np.array([m['J'] for m in recs])
    # END is snapped to a lattice boundary near the split; where the split's noise exceeds half a cell
    # the snap lands a whole cell off.  Each band's END is moved by whole cells to within half a cell
    # of the line's expected position plus the line's own offset from it (a circular median), so that
    # the smoothing sees the line and not the slips.
    ref = np.array([expected(b) for b in bands], float)
    dref = ends - ref
    off = (float(np.angle(np.exp(1j * TAU * dref / pitch).sum())) * pitch / TAU)
    ends = ends + pitch * np.round((ref + off - ends) / pitch)
    # J is measured modulo one cell (START is the boundary nearest END - p/2, so END - START lies in
    # [0, p]); a step near a whole cell (a joint on a dropped line, w + loss) wraps in some bands.
    # Each band's J is unwrapped to within half a cell of the line's circular mean before the median.
    ang = TAU * J / pitch
    mean_J = (float(np.angle(np.exp(1j * ang).sum())) * pitch / TAU) % pitch      # in [0, p)
    J = J + pitch * np.round((mean_J - J) / pitch)
    Qs = np.array([m['Q'] for m in recs]); Q2s = np.array([m['Q2'] for m in recs]); bc = np.array([bres[b]['centre'] for b in bands])
    pA = np.array([m['pA'] for m in recs]); pB = np.array([m['pB'] for m in recs])
    sm, rms = robust_smooth(bc, ends) if bands.size >= 3 else (ends.copy(), float('nan'))
    return dict(bands=bands, bc=bc, pos=pos, ends=ends, end_smooth=sm, end_rms=rms, J=J, Q=Qs, pA=pA, pB=pB,
                n_meas=int(bands.size), J_med=float(np.median(J)), J_mad=float(1.4826 * np.median(np.abs(J - np.median(J)))),
                pos_med=float(np.median(pos)), pos_mad=float(1.4826 * np.median(np.abs(pos - np.median(pos)))),
                Q_med=float(np.median(Qs)), Q2_med=float(np.median(Q2s)), n_z_only=int((Qs < q_min).sum()),
                p_seg=float(np.median(np.r_[pA, pB])))


def analyse_axis(path, axis, channel, band_cells, step_cells, workers, k, thr, thr_k, p_fixed=None, log=print,
                 min_support_drop=0.15, min_support_joint=0.25, min_measured=0.3, q_min=0.25):
    """pass 1: bands of 256 px estimate the pitch; pass 2 at the median pitch; strong tracks give
    the lattice's displacement field; pooled candidate lines in the lattice frame (dropped lines)
    and, of what is left, in the scan frame (joints); every candidate line measured again in
    every band at its expected position, and kept by that measurement."""
    t0 = time.time()
    with_m = open_scan(path)
    H = with_m.shape[0] if axis == 'cols' else with_m.shape[1]
    del with_m
    sub = [(int(s), int(s) + 256) for s in np.linspace(0, H - 256, 12)]
    if p_fixed is None:
        r1 = run_bands(path, axis, sub, channel, None, workers, k, thr, thr_k)
        pitches = np.array([r['pitch'] for r in r1 if not r.get('empty')])
        f0s = np.array([r['f0_blind_pitch'] for r in r1 if not r.get('empty')])
        p_glob = float(np.median(pitches))
        log(f'{axis}: pass 1 on {len(sub)} bands: blind f0 pitch median {np.median(f0s):.4f}, '
            f'device pitch median {p_glob:.4f} (MAD {1.4826 * np.median(np.abs(pitches - p_glob)):.4f}), {time.time() - t0:.0f} s')
    else:
        p_glob = float(p_fixed); pitches = np.array([p_glob]); f0s = np.array([np.nan])
    bands = band_extent(H, p_glob, band_cells, step_cells)
    bres = run_bands(path, axis, bands, channel, p_glob, workers, k, thr, thr_k)
    n_field = sum(1 for r in bres if not r.get('empty'))
    log(f'{axis}: pass 2 on {len(bands)} bands ({n_field} with field) at pitch {p_glob:.4f}, {time.time() - t0:.0f} s')
    tracks = link_tracks(bres, p_glob)
    strong = strong_tracks(tracks, bres, n_field)
    Js = np.array([s['J_med'] for s in strong])
    J_drop = float(np.median(Js)) if Js.size else p_glob / 2
    J_spread = float(1.4826 * np.median(np.abs(Js - J_drop))) if Js.size else 0.1
    if Js.size < 10:
        J_drop, J_spread = p_glob / 2, max(J_spread, 0.05 * p_glob)
    strong_drops = [s for s in strong if abs(s['J_med'] - J_drop) < max(0.3, 3 * J_spread)]
    # the lattice's displacement field: from the strong tracks when there are enough of them (each
    # line's own bow, interpolated across the axis), else from the bands' tilts integrated down the
    # page (no tracking, but a drift of a few px)
    Dt = TiltDisplacement(bres, p_glob)
    def agreement(F):
        a = []
        for st in strong_drops:
            bb = st['bands'][st['ok']]
            a.append(float(1.4826 * np.median(np.abs(st['smooth'] - st['x_med'] - np.array([F(st['x_med'], b) for b in bb])))))
        return float(np.median(a)) if a else float('nan')
    tilt_agree = agreement(Dt)
    if len(strong_drops) >= 20:
        D = TrackDisplacement(strong_drops, len(bres)); D_source = f'{len(strong_drops)} strong tracks'
    else:
        D = Dt; D_source = 'the bands\' tilts integrated (too few strong tracks)'
    log(f'{axis}: {len(tracks)} tracks, {len(strong)} strong, {len(strong_drops)} strong dropped lines '
        f'(J {J_drop:.3f} +- {J_spread:.3f}); displacement field from {D_source}; the tilt-integrated field\'s '
        f'residual against the strong tracks median {tilt_agree:.2f} px, {time.time() - t0:.0f} s')
    # candidate dropped lines: pooled in the lattice frame
    lat = pooled_lines(bres, p_glob, lambda x, b: x - D(x, b), n_field, min_support_drop, with_k=False, win_cells=1.0)
    us = np.array([l['u'] for l in lat])
    def exp_drop(i):
        return lambda bi: float(us[i] + D(us[i], bi))
    flo = float(np.median([r['field_px'][0] for r in bres if not r.get('empty')]))
    fhi = float(np.median([r['field_px'][1] for r in bres if not r.get('empty')]))
    measured = []
    for i, l in enumerate(lat):
        oth = lambda bi, i=i: np.array([us[j] + D(us[j], bi) for j in range(len(us)) if j != i])
        m = measure_line(bres, p_glob, exp_drop(i), oth, q_min=q_min)
        m.update(u=l['u'], support_pooled=l['support'], n_pooled=len(l['items']))
        m['support'] = m['n_meas'] / max(1, n_field)
        measured.append(m)
    # the dot step: from the strong tracks when there were enough, else from the measured lines
    # themselves (the majority are dropped lines), then the classes
    for rnd in range(2):
        tolJ = max(p_glob / 16, min(4 * J_spread, p_glob / 5))
        drops = []; other = []; merged = []; lat_joints = []
        for m in measured:
            if m['n_meas'] < min_measured * n_field:
                m['why'] = 'too few bands measured'; other.append(m); continue
            if m['pos_med'] < flo + 2 * p_glob or m['pos_med'] > fhi - 2 * p_glob:
                m['why'] = 'at the field edge'; other.append(m); continue
            if not np.isfinite(m['end_rms']) or m['end_rms'] > 0.2 * p_glob:
                m['why'] = 'not a straight line (END residual over a fifth of a cell)'; other.append(m); continue
            # the frame: a dropped line follows the lattice (its positions about u + D scatter like
            # noise), a joint stays at one scan position (its positions about their median do)
            res_lat = m['pos'] - (m['u'] + np.array([D(m['u'], bi) for bi in m['bands']]))
            res_scan = m['pos'] - np.median(m['pos'])
            m['mad_lattice'] = float(1.4826 * np.median(np.abs(res_lat - np.median(res_lat))))
            m['mad_scan'] = float(1.4826 * np.median(np.abs(res_scan)))
            m['frame'] = ('lattice' if m['mad_lattice'] < 0.6 * m['mad_scan'] else
                          'scan' if m['mad_scan'] < 0.6 * m['mad_lattice'] else 'undecided')
            dJ = m['J_med'] - J_drop
            m['step_class'] = ('more than a dot' if dJ > max(tolJ, 0.25 * p_glob) else
                               'less than a dot' if dJ < -tolJ else 'dot')
            if m['frame'] == 'scan' and m['step_class'] != 'more than a dot':
                m['why'] = 'fixed in the scan frame'; lat_joints.append(m)
            elif m['step_class'] == 'dot':
                m.pop('why', None); drops.append(m)
            elif m['step_class'] == 'more than a dot' and m['frame'] != 'scan':
                m['why'] = 'a dropped line with a joint on it'; merged.append(m); drops.append(m)
            else:
                m['why'] = 'step unlike a dropped dot'; other.append(m)
        if rnd == 0 and Js.size < 10 and len(drops) + len(other) >= 10:
            cand = np.array([m['J_med'] for m in drops + other if np.isfinite(m.get('J_med', np.nan)) and 'why' not in m or m.get('why') == 'step unlike a dropped dot'])
            if cand.size >= 10:
                J_drop = float(np.median(cand)); J_spread = float(1.4826 * np.median(np.abs(cand - J_drop)))
                log(f'{axis}: the dot step re-derived from {cand.size} measured lines: J {J_drop:.3f} +- {J_spread:.3f}')
                continue
        break
    # what the dropped lines occupy per band is left out of the scan-frame pool
    excl = [[] for _ in bres]
    for d in drops:
        for b, pos in zip(d['bands'], d['pos']):
            excl[b].append(pos)
    scan = pooled_lines(bres, p_glob, lambda x, b: x, n_field, min_support_joint, with_k=True, win_cells=1.25, exclude=excl)
    cand_x = [(l['u'], ('scan', l)) for l in scan] + [(m['pos_med'], ('lattice', m)) for m in lat_joints]
    cand_x.sort(key=lambda t: t[0])
    dd = []
    for xv, src in cand_x:
        if dd and xv - dd[-1][0] < 1.0 * p_glob:
            continue
        dd.append((xv, src))
    xs = np.array([t[0] for t in dd]); srcs = [t[1] for t in dd]
    joints = []; unj = []
    for i in range(len(xs)):
        oth = lambda bi, i=i: np.array([d['u'] + D(d['u'], bi) for d in drops] + [xs[j] for j in range(len(xs)) if j != i])
        m = measure_line(bres, p_glob, lambda bi, i=i: float(xs[i]), oth, q_min=q_min)
        kind, src = srcs[i]
        if kind == 'scan':
            l = src
            m.update(u=l['u'], support_pooled=l['support'], n_pooled=len(l['items']), n_z=sum(1 for _, s in l['items'] if not s['k']), origin='scan frame')
        else:
            lj = src
            m.update(u=lj['u'], support_pooled=lj['support_pooled'], n_pooled=lj['n_pooled'], n_z=lj['n_meas'], origin='lattice frame, fixed in the scan frame')
        m['support'] = m['n_meas'] / max(1, n_field)
        n_z_meas = m['n_meas'] - m.get('n_z_only', 0)
        if m['n_meas'] and (m['pos_med'] < flo + 2 * p_glob or m['pos_med'] > fhi - 2 * p_glob):
            m['why'] = 'at the field edge'; unj.append(m); continue
        if m['n_meas'] >= min_measured * n_field and n_z_meas >= min_measured * n_field:
            res_scan = m['pos'] - np.median(m['pos'])
            m['mad_scan'] = float(1.4826 * np.median(np.abs(res_scan)))
            joints.append(m)
        else:
            m['why'] = 'too few bands measured' if m['n_meas'] < min_measured * n_field else 'a step only in the squared profile (a phase drift, not a joint)'
            unj.append(m)
    # a dropped line with a joint on it also inserts the joint's share at its median position
    for m in merged:
        joints.append(dict(m, origin='a joint on a dropped line', J_med=m['J_med'] - J_drop, J_mad=m['J_mad'],
                           n_z=m['n_meas'], support_pooled=m['support_pooled'], n_pooled=m['n_pooled']))
    rms_all = [m['end_rms'] for m in drops + other if np.isfinite(m.get('end_rms', np.nan))]
    log(f'{axis}: field {flo:.0f}..{fhi:.0f} px; J tolerance {tolJ:.2f} px; END residual p50/p90 '
        f'{np.percentile(rms_all, 50) if rms_all else float("nan"):.2f}/{np.percentile(rms_all, 90) if rms_all else float("nan"):.2f} px; '
        f'{len(drops)} dropped lines (of {len(lat)} lattice-frame candidates, {len(merged)} with a joint on them), '
        f'{len(other)} other; {len(joints)} joints ({len(scan)} scan-frame candidates, {len(lat_joints)} lattice-frame '
        f'candidates fixed in the scan frame), {len(unj)} weak, {time.time() - t0:.0f} s')
    for r in bres:
        r.pop('z', None)
    return dict(axis=axis, pitch=p_glob, pitch_bands=pitches.tolist(), f0_bands=f0s.tolist(), bands=bands,
                n_field=n_field, field_px=[flo, fhi], tolJ=tolJ, D_source=D_source, tilt_field_residual_px=tilt_agree, band_results=bres, strong=[dict(x_med=s['x_med'], J_med=s['J_med'], bands=s['bands'][s['ok']].tolist(),
                                                                 smooth=s['smooth'].tolist(), rms=s['rms']) for s in strong],
                strong_n=len(strong), J_drop=J_drop, J_spread=J_spread,
                drops=drops, other=other, joints=joints, joints_weak=unj, D=D, time_s=time.time() - t0)


def pitch_from_lines(drops, p0, max_iter=5):
    """the pitch from the gaps between consecutive dropped lines: END_{i+1} - END_i = n p + p/2 with n
    whole cells; p from all gaps over all bands, n rounded at the current p."""
    p = p0
    drops = sorted(drops, key=lambda d: d['u'])
    for _ in range(max_iter):
        num = 0.0; den = 0.0
        for a, b_ in zip(drops[:-1], drops[1:]):
            common = np.intersect1d(a['bands'], b_['bands'])
            if common.size == 0:
                continue
            ea = np.interp(common, a['bands'], a['end_smooth']); eb = np.interp(common, b_['bands'], b_['end_smooth'])
            gap = eb - ea
            n = np.round((gap - p / 2) / p)
            ok = n >= 1
            num += (gap[ok] * (n[ok] + 0.5)).sum(); den += ((n[ok] + 0.5) ** 2).sum()
        if den == 0:
            return p0
        p = num / den
    return float(p)


def lines_json(scan_path, info, scan_sha, A, channel, params, time_total):
    """the line list in the lab's version-2 form (see the module docstring)."""
    H, W = info['shape'][0], info['shape'][1]
    out = dict(version=VERSION, scan=str(scan_path), scan_sha256=scan_sha, scan_shape_hw=[H, W],
               resolution_tag_dpi=info['resolution_tag_dpi'], channel=channel, params=params,
               page_lock=dict(orientation_deg=None, note='blind: no page lock'),
               conventions=dict(px='scan px (y, x), integer = pixel centre',
                                **{'rows.points': '[x, y]: the row line at scan column x lies at scan row y',
                                   'cols.points': '[y, x]: the column line at scan row y lies at scan column x',
                                   'position': 'the END of the thinned cell along the axis in scan order (the lattice boundary after the step, from the pixels); a px whose centre is at or past it belongs after the step',
                                   'step_px': 'the measured step J = p - (END - START): the lattice after the line sits J px earlier than the lattice before it continued',
                                   'joints.lines.x_px': 'scan column of the joint (the median of its split positions over the bands); vertical',
                                   'joints.lines.width_px': 'px inserted at the joint by apply: round(loss_px)'}))
    pitch = {}
    axes = [ax for ax in ('rows', 'cols') if ax in A]
    for ax in axes:
        R = A[ax]
        segs = np.array([d['p_seg'] for d in R['drops']]) if R['drops'] else np.array([R['pitch']])
        p_seg = float(np.median(segs))
        p_lines = pitch_from_lines(R['drops'], p_seg) if len(R['drops']) >= 2 else p_seg
        pitch[ax] = dict(device_pitch_segments_px=p_seg, device_pitch_z2_px=R['pitch'], device_pitch_lines_px=p_lines,
                         w_px_per_dot=p_seg / 2, implied_dpi_for_600dpi_dots=600 * p_seg / 2,
                         pass1_pitches=R['pitch_bands'], pass1_blind_f0=R['f0_bands'],
                         J_drop_px=R['J_drop'], J_spread_px=R['J_spread'], J_tolerance_px=R['tolJ'], field_px=R['field_px'],
                         displacement_field=R['D_source'], tilt_field_residual_px=R['tilt_field_residual_px'])
    out['pitch'] = pitch
    pr = pitch.get('rows', pitch.get('cols'))['device_pitch_segments_px']; pc = pitch.get('cols', pitch.get('rows'))['device_pitch_segments_px']
    out['page_affine_cells_to_px'] = [[pr, 0.0, 0.0], [0.0, pc, 0.0]]
    out['page_pitch_px'] = [pr, pc]
    def line_rec(i, d, cls, n_field):
        return dict(id=i, cls=cls, index=None, wandering=False,
                    points=[[float(c), float(e)] for c, e in zip(d['bc'], d['end_smooth'])],
                    points_raw=[[float(c), float(e)] for c, e in zip(d['bc'], d['ends'])],
                    step_px=d['J_med'], step_sd_px=d['J_mad'], pitch_px=d['p_seg'], Q_median=d['Q_med'], Q2_median=d.get('Q2_med'),
                    bands_found=d['n_meas'], bands_total=n_field, confidence=d['support'],
                    support_pooled=d['support_pooled'], fit_rms_px=d['end_rms'], u_px=d['u'],
                    pos_median_px=d['pos_med'], pos_mad_px=d['pos_mad'],
                    frame=d.get('frame'), mad_lattice_px=d.get('mad_lattice'), mad_scan_px=d.get('mad_scan'),
                    step_class=d.get('step_class'), joint_on_it=bool(d.get('why') == 'a dropped line with a joint on it'))
    for ax in axes:
        R = A[ax]; w = pitch[ax]['w_px_per_dot']
        lines = [line_rec(i, d, 'drop', R['n_field']) for i, d in enumerate(sorted(R['drops'], key=lambda d: d['u']))]
        out[ax] = dict(family='printer', count=len(lines), bands=R['n_field'], band_cells=params['band_cells'],
                       w_px_per_dot=w, w_from_z2=R['pitch'] / 2, w_from_line_gaps=pitch[ax]['device_pitch_lines_px'] / 2,
                       strong_tracks=R['strong_n'], lines=lines,
                       other_lattice_frame_lines=[dict(u_px=o['u'], support_pooled=o['support_pooled'], bands_measured=o['n_meas'],
                                                       step_px=o.get('J_med'), frame=o.get('frame'), step_class=o.get('step_class'), why=o.get('why'),
                                                       end_rms_px=o.get('end_rms'), points_raw=[[float(c), float(e)] for c, e in zip(o.get('bc', []), o.get('ends', []))])
                                                  for o in R['other']])
    # joints: the scan-frame lines kept by the measurement; on cols they are inserted, on rows reported
    def joint_rec(i, m, R):
        loss = m['J_med']
        return dict(k=i, x_px=m['pos_med'], x_mad_px=m['pos_mad'], loss_px=loss, loss_sd_px=m['J_mad'],
                    width_px=int(round(loss)), bands=m['n_meas'], bands_total=R['n_field'], support=m['support'],
                    support_pooled=m['support_pooled'], bands_pooled_z=m['n_z'], Q_median=m['Q_med'], Q2_median=m.get('Q2_med'),
                    origin=m.get('origin'), mad_scan_px=m.get('mad_scan'),
                    step_like_dropped_dot=bool(abs(loss - R['J_drop']) <= max(0.3, 3 * R['J_spread'])),
                    points=[[float(c), float(e)] for c, e in zip(m['bc'], m['ends'])])
    for ax in ('rows', 'cols'):
        A.setdefault(ax, dict(joints=[], joints_weak=[], n_field=0, J_drop=0.0, J_spread=0.0))
    jc = [joint_rec(i, m, A['cols']) for i, m in enumerate(sorted(A['cols']['joints'], key=lambda m: m['pos_med']))]
    jl = [j for j in jc if j['width_px'] >= 1]
    lat = {}
    if len(jl) >= 2:
        xs = np.array(sorted(r['x_px'] for r in jl))
        s0 = float(np.median(np.diff(xs)))                   # the base spacing (joints may be missing between)
        kk = np.round((xs - xs[0]) / s0)
        sp = np.polyfit(kk, xs, 1)
        lat = dict(spacing_px=float(sp[0]), offset_px=float(sp[1]), rms_px=float(np.sqrt(np.mean((xs - np.polyval(sp, kk)) ** 2))),
                   k=kk.astype(int).tolist(), base_spacing_px=s0)
    out['joints'] = dict(family='scanner', axis='cols', count=len(jl), lattice=lat, lines=jl,
                         loss_px_median=float(np.median([r['loss_px'] for r in jl])) if jl else None,
                         width_px_median=float(np.median([r['width_px'] for r in jl])) if jl else None)
    out['unclassified'] = dict(
        cols=[dict(j, why='loss under half a px') for j in jc if j['width_px'] < 1] +
             [dict(pos_px=m.get('pos_med', m.get('u')), loss_px=m.get('J_med'), bands=m['n_meas'], bands_step_in_z=m['n_meas'] - m.get('n_z_only', 0), support_pooled=m.get('support_pooled'), why=m.get('why', 'too few bands measured')) for m in A['cols']['joints_weak']],
        rows=[dict(joint_rec(i, m, A['rows']), why='a fixed-position line on the row axis is reported, not inserted') for i, m in enumerate(A['rows']['joints'])] +
             [dict(pos_px=m.get('pos_med', m.get('u')), loss_px=m.get('J_med'), bands=m['n_meas'], bands_step_in_z=m['n_meas'] - m.get('n_z_only', 0), support_pooled=m.get('support_pooled'), why=m.get('why', 'too few bands measured')) for m in A['rows']['joints_weak']])
    out['runtime_s'] = time_total
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scan', required=True)
    ap.add_argument('--out', help='the line list (default: OUTDIR/<scan basename>.blind.lines.json)')
    ap.add_argument('--outdir', default='scratch/e049-blind')
    ap.add_argument('--channel', default='rgb', choices=['r', 'g', 'b', 'rgb'])
    ap.add_argument('--band-cells', type=int, default=32)
    ap.add_argument('--step-cells', type=int, default=16)
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--thr', type=float, default=0.4)
    ap.add_argument('--thr-k', type=float, default=0.12)
    ap.add_argument('--min-support', type=float, default=0.15, help='pooled support a lattice-frame candidate needs')
    ap.add_argument('--min-measured', type=float, default=0.3, help='share of the bands a line must be measured in')
    ap.add_argument('--axes', default='rows,cols')
    ap.add_argument('--dump', action='store_true', help='also write the per-band records and tracks (pickle, large)')
    a = ap.parse_args()
    t0 = time.time()
    scan = pathlib.Path(a.scan)
    outdir = pathlib.Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    out = pathlib.Path(a.out) if a.out else outdir / (scan.stem + '.blind.lines.json')
    info = scan_info(scan)
    print(f'{scan}: {info["shape"]} {info["dtype"]}, resolution tag {info["resolution_tag_dpi"]} (reported, not used)', flush=True)
    scan_sha = sha256_file(scan)
    print(f'sha256 {scan_sha}, {time.time() - t0:.0f} s', flush=True)
    params = dict(channel=a.channel, band_cells=a.band_cells, step_cells=a.step_cells, k=K_DOTS, thr=a.thr, thr_k=a.thr_k,
                  min_support=a.min_support, min_measured=a.min_measured, workers=a.workers)
    A = {}
    for ax in a.axes.split(','):
        A[ax] = analyse_axis(str(scan), ax, a.channel, a.band_cells, a.step_cells, a.workers, K_DOTS, a.thr, a.thr_k,
                             min_support_drop=a.min_support, min_measured=a.min_measured)
    L = lines_json(scan, info, scan_sha, A, a.channel, params, time.time() - t0)
    out.write_text(json.dumps(L, indent=1))
    cnt = {ax: (L[ax]['count'] if ax in L else None) for ax in ('rows', 'cols')}
    pit = {ax: (L['pitch'][ax]['device_pitch_segments_px'] if ax in L['pitch'] else float('nan')) for ax in ('rows', 'cols')}
    print(f'{out}: rows {cnt["rows"]} dropped lines, cols {cnt["cols"]}, joints {L["joints"]["count"]} '
          f'(unclassified cols {len(L["unclassified"]["cols"])}, rows {len(L["unclassified"]["rows"])}); '
          f'pitch (segments, the repair\'s) rows {pit["rows"]:.4f} cols {pit["cols"]:.4f}; '
          f'{time.time() - t0:.0f} s', flush=True)
    if a.dump:
        import pickle
        dump = {ax: {k: v for k, v in R.items() if k not in ('D', 'band_results')} for ax, R in A.items()}
        for ax, R in A.items():
            dump[ax]['band_summary'] = [dict(band=r.get('band'), centre=r.get('centre'), empty=bool(r.get('empty')), tilt=r.get('tilt_coef'),
                                             field_px=r.get('field_px'), plateau=r.get('plateau'), channel_phases=r.get('channel_phases'),
                                             n_steps=len(r.get('steps', [])), n_ksteps=len(r.get('ksteps', []))) for r in R['band_results']]
        with open(str(out).replace('.lines.json', '.bands.pkl'), 'wb') as f:
            pickle.dump(dump, f)


if __name__ == '__main__':
    main()
