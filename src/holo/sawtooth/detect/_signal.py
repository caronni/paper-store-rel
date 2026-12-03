"""The 1-D pieces of the step detector: the gradient, the projections, the demodulation, the steps.

Ported from `measure/e049_blind_steps/blind.py` (section "1-D pieces") with the arithmetic kept
operation for operation, so that the port reproduces blind.py's floats; the constants are named in
`_params` with their provenance.  `plain_spectrum` is `blind_f0` split in two so that the net
sign reader can read the same spectrum at the mirror of its line (`mirror_amplitude_ratio`).
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

from . import _params as P

TAU = 2 * np.pi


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
    if sigma > 0:
        img = gaussian_filter1d(img, sigma, axis=1, mode='nearest')
    g = np.zeros(img.shape, np.float32)
    g[:, 1:-1] = np.abs(img[:, 2:] - img[:, :-2]) * 0.5
    return g


def plain_spectrum(g, pmin=P.F0_PITCH_MIN_PX, pmax=P.F0_PITCH_MAX_PX, tilt_coef=None):
    """the projected gradient's windowed amplitude spectrum, zero outside the pitch range
    [pmin, pmax] px: (F, f), f in cycles per px (blind.py `blind_f0`'s first half).  The
    projection is straight (blind.py's) unless `tilt_coef` is given: then it is `project`'s
    sheared one at 1 px bins over the band's own length (the pass-1 shear, `_params`)."""
    if tilt_coef is None:
        Pr = g.sum(0).astype(np.float64)
    else:
        Pr = project(g, np.asarray(tilt_coef, np.float64), 1.0)[:g.shape[1]]
    Pr = Pr - boxsum(Pr, P.F0_HIGHPASS_PX) / P.F0_HIGHPASS_PX
    n = Pr.size
    w = np.hanning(n)
    F = np.abs(np.fft.rfft(Pr * w, n=P.F0_PAD * n))
    f = np.fft.rfftfreq(P.F0_PAD * n)
    band = (f > 1 / pmax) & (f < 1 / pmin)
    F[~band] = 0
    return F, f


def spectral_peak(F, n_pad):
    """the strongest line of F with its parabolic sub-bin position, in cycles per px."""
    i = int(np.argmax(F))
    a, b, c = F[i - 1], F[i], F[i + 1]
    d = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
    return float((i + d) / n_pad)


def blind_f0(g, pmin=P.F0_PITCH_MIN_PX, pmax=P.F0_PITCH_MAX_PX, tilt_coef=None):
    """the strongest line of the projected gradient's spectrum, pitch in [pmin, pmax] px; the
    projection sheared by `tilt_coef` where given (`plain_spectrum`)."""
    F, _f = plain_spectrum(g, pmin, pmax, tilt_coef)
    return spectral_peak(F, _n_pad(g))


def tilt_free_f0(g, sub_px=P.PASS1_SUB_BAND_PX):
    """the plain line without a tilt: the amplitude spectra of the band's sub-bands of `sub_px`
    rows (each projected straight, `plain_spectrum`) summed, so that a lattice drifting across the
    band adds its line from every sub-band whatever the drift (the pass-1 shear's start, `_params`);
    0 where no sub-band fits or no bin is in range.  In cycles per px."""
    n_sub = g.shape[0] // max(1, int(sub_px))
    if n_sub < 1:
        return 0.0
    F = sum(plain_spectrum(g[i * sub_px:(i + 1) * sub_px])[0] for i in range(n_sub))
    if not np.any(F > 0):
        return 0.0
    return spectral_peak(F, _n_pad(g))


def drift_cells(tilt_coef, W, H, pitch):
    """how far the lattice moves across a band of H px at its mean tilt over its W px along (the
    polynomial at W / 2, which is its mean for degree 1), in cells of `pitch` px."""
    t = float(np.polyval(np.asarray(tilt_coef, np.float64), 0.5 * W / P.TILT_X_SCALE_PX))
    return abs(t) * H / pitch


def _n_pad(g):
    """the padded FFT length of `plain_spectrum` (blind.py: 4 * n, n the projection's length)."""
    return P.F0_PAD * g.shape[1]


def plain_contrast(g, tilt_coef=None):
    """the plain spectrum's strongest line over the median of its in-range bins (the bins the pitch
    range keeps, `plain_spectrum`): how far a lattice line stands above the band's spectrum, the
    1-D form of the survey's contrast (`plugins/survey._estimate_lattice`).  0 with no bin.  The
    projection sheared by `tilt_coef` where given."""
    F, _f = plain_spectrum(g, tilt_coef=tilt_coef)
    kept = F[F > 0]
    return float(F.max() / np.median(kept)) if kept.size else 0.0


def mirror_amplitude_ratio(g, f_line, f_dev, tilt_coef=None):
    """the plain spectrum's amplitude at the mirror of its line about the device frequency, over
    its amplitude at the line: the largest bin within the main lobe (NET_LOBE_PAD_BINS) of each.
    1 for a line pair symmetric about f_dev (k = 2), near 0 where the mirror holds no line.  The
    projection sheared by `tilt_coef` where given."""
    F, _f = plain_spectrum(g, tilt_coef=tilt_coef)
    n_pad = _n_pad(g)
    lobe = int(round(P.NET_LOBE_PAD_BINS))

    def amp(fq):
        i = int(round(fq * n_pad))
        a, e = max(0, i - lobe), min(F.size, i + lobe + 1)
        return float(F[a:e].max()) if e > a else 0.0
    a_line = amp(f_line)
    return amp(2 * f_dev - f_line) / a_line if a_line > 0 else float('nan')


def _tilt_dem(v, f0, pitch0):
    """a slab's projection demodulated at f0, high-passed over a cell and boxed over two
    (`estimate_tilt`'s)."""
    x = np.arange(v.size) + 0.5
    n = max(1, int(round(pitch0)))
    vh = v - boxsum(v, n) / n
    return boxsum(vh * np.exp(-1j * TAU * f0 * x), 2 * pitch0)


def estimate_tilt(g, f0, pitch0, chunk_cells=P.TILT_CHUNK_CELLS, deg=P.TILT_DEG):
    """slope d(along)/d(across) of the lattice lines as a polynomial in x/1e4: the phase of
    (bottom half) x conj(top half) at f0 in chunks along, a weighted fit."""
    H, W = g.shape
    h2 = H // 2
    if h2 < P.TILT_MIN_HALF_CELLS * pitch0:
        return np.zeros(1), 0
    Zt = _tilt_dem(g[:h2].sum(0).astype(np.float64), f0, pitch0)
    Zb = _tilt_dem(g[h2:2 * h2].sum(0).astype(np.float64), f0, pitch0)
    C = Zb * np.conj(Zt)
    cl = max(P.TILT_MIN_CHUNK_PX, int(round(chunk_cells * pitch0)))
    xs, ts, ws = [], [], []
    for a in range(0, W - cl + 1, cl // 2):
        c = C[a:a + cl].sum()
        amp = np.sqrt((np.abs(Zt[a:a + cl]) ** 2).sum() * (np.abs(Zb[a:a + cl]) ** 2).sum())
        if amp <= 0:
            continue
        xs.append(a + cl / 2); ts.append(-np.angle(c) / (TAU * f0) / h2); ws.append(abs(c) / amp)
    return _tilt_fit(np.array(xs), np.array(ts), np.array(ws), deg)


def estimate_tilt_slabs(g, f0, pitch0, slab_px=P.PASS1_SUB_BAND_PX, chunk_cells=P.TILT_CHUNK_CELLS,
                        deg=P.TILT_DEG):
    """`estimate_tilt` from every pair of neighbouring slabs of `slab_px` rows instead of the two
    halves: the phase of sum (slab i + 1) x conj(slab i) at f0 per chunk along, over the slabs'
    spacing.  The phase wraps where the lattice moves half a cell between two slabs, so the halves
    of a 256 px band alias beyond p / 256 rad (15.6 mrad at 4 px a cell), slabs of 32 px beyond
    p / 64 (62 mrad); the pass-1 shear's tilt (`_band.tilt_free_tilt`).  (coef, chunks kept)."""
    H, W = g.shape
    n = H // max(1, int(slab_px))
    if n < 2 or slab_px < P.TILT_MIN_HALF_CELLS * pitch0:
        return np.zeros(1), 0
    Z = [_tilt_dem(g[i * slab_px:(i + 1) * slab_px].sum(0).astype(np.float64), f0, pitch0) for i in range(n)]
    C = sum(Z[i + 1] * np.conj(Z[i]) for i in range(n - 1))
    E0 = sum(np.abs(Z[i]) ** 2 for i in range(n - 1)); E1 = sum(np.abs(Z[i + 1]) ** 2 for i in range(n - 1))
    cl = max(P.TILT_MIN_CHUNK_PX, int(round(chunk_cells * pitch0)))
    xs, ts, ws = [], [], []
    for a in range(0, W - cl + 1, cl // 2):
        c = C[a:a + cl].sum()
        amp = np.sqrt(E0[a:a + cl].sum() * E1[a:a + cl].sum())
        if amp <= 0:
            continue
        xs.append(a + cl / 2); ts.append(-np.angle(c) / (TAU * f0) / slab_px); ws.append(abs(c) / amp)
    return _tilt_fit(np.array(xs), np.array(ts), np.array(ws), deg)


def _tilt_fit(xs, ts, ws, deg):
    """`estimate_tilt`'s weighted fit of the chunks' tilts: the chunks above half the median weight,
    a polynomial of degree deg in x / 1e4, outliers beyond 4 MAD dropped and the fit repeated."""
    if xs.size == 0:
        return np.zeros(1), 0
    good = ws > P.TILT_KEEP_FRACTION * np.median(ws)
    if good.sum() < deg + 2:
        deg = 0
    if good.sum() == 0:
        return np.zeros(1), 0
    coef = np.polyfit(xs[good] / P.TILT_X_SCALE_PX, ts[good], deg, w=ws[good])
    res = ts - np.polyval(coef, xs / P.TILT_X_SCALE_PX)
    mad = 1.4826 * np.median(np.abs(res[good])) + 1e-9
    good &= np.abs(res) < P.TILT_REJECT_MAD * mad
    if good.sum() >= deg + 2:
        coef = np.polyfit(xs[good] / P.TILT_X_SCALE_PX, ts[good], deg, w=ws[good])
    return coef, int(good.sum())


def project(g, tilt_coef, b):
    """sheared projection of g onto the along axis: x' = x - t(x) (y - yc), t = polyval(tilt, x/1e4);
    bins of b px, bin j centred at (j + 0.5) b, linear splat."""
    H, W = g.shape
    x = np.arange(W) + 0.5
    t = np.polyval(tilt_coef, x / P.TILT_X_SCALE_PX) if tilt_coef is not None else np.zeros(W)
    yc = H / 2.0
    nb = int(np.ceil((W + P.PROJECT_PAD_PX) / b)) + 2
    Pr = np.zeros(nb)
    step = P.PROJECT_CHUNK_ROWS
    for r0 in range(0, H, step):
        r1 = min(H, r0 + step)
        y = np.arange(r0, r1) + 0.5
        xp = x[None, :] - t[None, :] * (y[:, None] - yc)
        q = xp / b - 0.5
        i0 = np.floor(q).astype(np.int64); fr = q - i0
        gg = g[r0:r1]
        ok = (i0 >= 0) & (i0 < nb - 1)
        Pr += np.bincount(i0[ok], weights=(gg * (1 - fr))[ok], minlength=nb)[:nb]
        Pr += np.bincount(i0[ok] + 1, weights=(gg * fr)[ok], minlength=nb)[:nb]
    return Pr


def flatten_ends(Pr, b, W, pitch, guard_cells=P.FLATTEN_GUARD_CELLS):
    """the projection ends where the image ends; replace the bins within guard_cells of either end
    by the median of the next 10 cells inside, so that no artificial step is made there."""
    x = (np.arange(Pr.size) + 0.5) * b
    g = guard_cells * pitch
    left = x < g; right = x > W - g
    m = P.FLATTEN_MEDIAN_CELLS
    inl = (x >= g) & (x < g + m * pitch); inr = (x <= W - g) & (x > W - g - m * pitch)
    Pr = Pr.copy()
    if inl.any():
        Pr[left] = np.median(Pr[inl])
    if inr.any():
        Pr[right] = np.median(Pr[inr])
    return Pr


def demod(Pr, f, b):
    """complex amplitude at f of the projection high-passed (minus its running mean over one cell)."""
    x = (np.arange(Pr.size) + 0.5) * b
    n = max(1, int(round(1.0 / (f * b))))
    Ph = Pr - boxsum(Pr, n) / n
    return Ph * np.exp(-1j * TAU * f * x), x


def field_mask(z, b, pitch, frac=P.FIELD_FRACTION, close_cells=P.FIELD_CLOSE_CELLS):
    """where the lattice is: the bins whose two-cell amplitude exceeds frac of the field's median,
    restricted to the longest run after gaps of up to close_cells are closed (the paper's edge and
    the backing beyond it carry edges, not a lattice, and lie apart from the field)."""
    a = np.abs(boxsum(z, P.FIELD_BOX_CELLS * pitch / b))
    big = a[a > P.FIELD_BIG_FRACTION * a.max()] if np.any(a > 0) else np.array([0.0])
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


def powk(zw, k):
    """zw raised to the k-th power with its amplitude kept linear: a phase step of 2 pi d / k
    (d whole dots) vanishes.  For k = 2 this is blind.py's zw * zw / |zw| to the bit."""
    return zw ** k / np.maximum(np.abs(zw), 1e-12) ** (k - 1)


def refine_f_powk(Pr, f, b, k, lags=P.POWK_LAGS_CELLS, pos=None, guard_cells=P.POWK_GUARD_CELLS):
    """device frequency from z boxed over one cell and raised to the k-th power (a dropped dot,
    2 pi / k, vanishes); lag products at growing lags; windows near known steps left out."""
    for lag_cells in lags:
        z, x = demod(Pr, f, b)
        pitch = 1.0 / f
        zw = boxsum(z, pitch / b)
        m, a, med = field_mask(z, b, pitch)
        if pos is not None and len(pos):
            g = int(round(guard_cells * pitch / b))
            for p in pos:
                m[max(0, p - g):p + g + 1] = False
        zk = np.where(m, powk(zw, k), 0)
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
    f = P.HALF_WINDOW_AMP_FRACTION
    ok = mask & (sA > f * ref) & (sB > f * ref)
    Qm = np.where(ok, Q, 0)
    r = max(1, int(P.PEAK_RADIUS_FRACTION * L))
    return peaks_of(Qm, r, thr), Qm


def relocate(z, idx, b, pitch, lo, hi, guard_cells=P.RELOCATE_GUARD_CELLS, n_iter=P.RELOCATE_ITER,
             maxwin_cells=P.RELOCATE_MAX_CELLS):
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
            if e - a < P.RELOCATE_MIN_BINS:
                continue
            s = np.arange(a + 1, e)
            val = np.abs(c[s] - c[a]) + np.abs(c[e] - c[s])
            new[j] = s[int(np.argmax(val))]
        pos = np.array(sorted(new), np.int64)
    return pos


def split_segments(z, pos, b, pitch, lo, hi, thr, min_cells=P.SPLIT_MIN_CELLS,
                   guard_cells=P.SPLIT_GUARD_CELLS, rounds=P.SPLIT_ROUNDS):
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


def zk_masked(z, pos, b, pitch, k, lo, hi, guard_cells=P.ZK_GUARD_CELLS):
    zw = boxsum(z, pitch / b)
    zk = powk(zw, k)
    w = np.zeros(zk.size, bool); w[lo:hi] = True
    g = int(round(guard_cells * pitch / b))
    for p in pos:
        w[max(0, p - g):p + g + 1] = False
    return np.where(w, zk, 0)


def detect_ksteps(z, pos, b, pitch, k, lo, hi, L_cells=P.ZK_WINDOW_CELLS, thr=P.THR_ZK):
    """steps that are NOT whole dots: in z^k a dropped dot (2 pi / k) vanishes, a joint stays."""
    zk = zk_masked(z, pos, b, pitch, k, lo, hi)
    L = int(min(L_cells, max(P.ZK_MIN_WINDOW_CELLS, (hi - lo) * b / pitch * P.ZK_FIELD_FRACTION))
            * pitch / b)
    Q, sA, sB = coherence_Q(zk, L)
    inside = np.zeros(zk.size, bool); inside[lo:hi] = True
    ref = np.median(sA[inside & (sA > 0)]) if np.any(inside & (sA > 0)) else 1.0
    f = P.HALF_WINDOW_AMP_FRACTION
    ok = inside & (sA > f * ref) & (sB > f * ref)
    Qm = np.where(ok, Q, 0)
    r = max(1, int(P.PEAK_RADIUS_FRACTION * L))
    idx = peaks_of(Qm, r, thr)
    if idx.size:
        idx = relocate(zk, idx, b, pitch, lo, hi, guard_cells=P.ZK_RELOCATE_GUARD_CELLS,
                       maxwin_cells=L_cells)
    c = np.concatenate([[0], np.cumsum(zk)])
    out = []
    for j, p in enumerate(idx):
        a = idx[j - 1] if j > 0 else lo; e = idx[j + 1] if j + 1 < idx.size else hi
        a = max(a, p - P.ZK_PHASE_WINDOWS * L); e = min(e, p + P.ZK_PHASE_WINDOWS * L)
        A = c[p] - c[a]; B = c[e] - c[p]
        out.append((int(p), float(np.angle(B * np.conj(A))), float(Qm[p])))
    return out


def flat_refine_powk(Pr, f, b, k, pos, cuts, lo, hi, guard_cells=P.ZK_GUARD_CELLS, span=P.FLAT_SPAN):
    """f that makes the segments of z^k between the non-dot steps flat."""
    pitch = 1.0 / f
    z, x = demod(Pr, f, b)
    zk = zk_masked(z, pos, b, pitch, k, lo, hi, guard_cells)
    g = int(round(guard_cells * pitch / b))
    cuts = [lo] + sorted(int(p) for p in cuts) + [hi]
    segs = [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1) if cuts[i + 1] - cuts[i] > 4 * g]
    q = max(1, int(round(P.FLAT_BOX_CELLS * pitch / b)))
    n_q = zk.size // q
    zq = zk[:n_q * q].reshape(n_q, q).sum(1); xq = x[:n_q * q].reshape(n_q, q).mean(1)
    seg_id = np.full(n_q, -1, np.int64)
    for i, (a, e) in enumerate(segs):
        seg_id[a // q:e // q] = i
    ok = seg_id >= 0
    zq, xq, seg_id = zq[ok], xq[ok], seg_id[ok]
    nseg = len(segs)
    if nseg == 0 or zq.size < P.FLAT_MIN_BOXES:
        return f, 0
    for it in range(P.FLAT_ROUNDS):
        ds = np.linspace(-span, span, P.FLAT_TRIALS) * f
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
        span = span / P.FLAT_SPAN_SHRINK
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
