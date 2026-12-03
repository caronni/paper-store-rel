"""Own boundary measurement (independent of both workers): averaged edge profiles.

For the boundary at cell index c along an axis (between cells c-1 and c), take
the lines (rows for x, columns for y) whose plane-k bits are a a | b b with
a != b ("long edges": no thin feature on either side).  The scan density of
channel k is resampled on the cell lattice of the affine (S samples a cell,
bilinear), averaged over the middle half of the line's cell, and the rising
and the falling profiles are averaged separately over lines.  Each mean profile's
half-level crossing (between its own plateaus 1.6-2 cells out) is found by linear
interpolation; the boundary is the mean of the rising and falling crossing
(dot gain cancels to first order), the dot gain half their difference.
Positions are returned as residuals from the affine's uniform lattice, in px.
"""
import numpy as np
from scipy import ndimage
import vlib

S = 16


def rectified(m, A, poff, v0, v1, u0, u1, pad=3, blur=0.0):
    """Channel k sampled at plane k's position on the cell lattice: R[k, (v), (u)],
    S samples a cell over cells [v0-pad, v1+pad) x [u0-pad, u1+pad).
    blur: Gaussian sigma (scan px) applied to the crop first."""
    y0, x0, h, w = vlib.box(A, v0 - pad, v1 + pad, u0 - pad, u1 + pad, 8)
    D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    if blur > 0:
        D = np.stack([ndimage.gaussian_filter(D[k], blur) for k in range(3)])
    vv = v0 - pad + (np.arange((v1 - v0 + 2 * pad) * S) + 0.5) / S
    uu = u0 - pad + (np.arange((u1 - u0 + 2 * pad) * S) + 0.5) / S
    V, U = np.meshgrid(vv, uu, indexing='ij')
    out = np.zeros((3,) + V.shape, np.float32)
    for k in range(3):
        py = A[0, 0] * V + A[0, 1] * U + A[0, 2] + poff[k][0] - y0
        px = A[1, 0] * V + A[1, 1] * U + A[1, 2] + poff[k][1] - x0
        out[k] = ndimage.map_coordinates(D[k], [py, px], order=1, mode='nearest')
    return out, vv, uu


def boundaries(Rk, G, v0, v1, u0, u1, axis, pad=3, nmin=3, long=True, levels=None):
    """Rk: one plane's rectified density [(v), (u)] from rectified(); G the plane's bits
    [NY, NX].  Boundaries at c = u0+1 .. u1-1 (axis 'x') or v0+1 .. v1-1 ('y').
    Returns c, boundary residual (cells), gain (cells), n_rise, n_fall."""
    if axis == 'y':
        Rk = Rk.T; G = G.T; v0, v1, u0, u1 = u0, u1, v0, v1
    cs = np.arange(u0 + 1, u1)
    res = np.full(len(cs), np.nan); gain = np.full(len(cs), np.nan)
    nr = np.zeros(len(cs), int); nf = np.zeros(len(cs), int)
    # line means over the middle half of each line's cell
    lines = np.arange(v0, v1)
    L = np.stack([Rk[(r - v0 + pad) * S + S // 4:(r - v0 + pad) * S + 3 * S // 4].mean(0) for r in lines])
    W = 2 * S                                   # +-2 cells around the boundary
    for i, c in enumerate(cs):
        if c - 2 < 0 or c + 2 > G.shape[1]:
            continue
        b = G[v0:v1, c - 2:c + 2].astype(int)
        if long:
            rise = (b[:, 0] == 0) & (b[:, 1] == 0) & (b[:, 2] == 1) & (b[:, 3] == 1)
            fall = (b[:, 0] == 1) & (b[:, 1] == 1) & (b[:, 2] == 0) & (b[:, 3] == 0)
        else:
            rise = (b[:, 1] == 0) & (b[:, 2] == 1); fall = (b[:, 1] == 1) & (b[:, 2] == 0)
        nr[i], nf[i] = rise.sum(), fall.sum()
        if nr[i] < nmin or nf[i] < nmin:
            continue
        k0 = (c - u0 + pad) * S - W              # sample index of u = c - 2 (sample centres at +0.5/S)
        seg = L[:, k0:k0 + 2 * W]
        u = c - 2 + (np.arange(2 * W) + 0.5) / S
        xs = []
        for msk, up in ((rise, True), (fall, False)):
            p = seg[msk].mean(0)
            if levels is None:
                lo, hi = p[S // 2 - 4:S // 2 + 4].mean(), p[-S // 2 - 4:-S // 2 + 4].mean()   # centres of cells c-2, c+1
                if not up:
                    lo, hi = hi, lo
            else:
                lo, hi = levels                            # global 0-cell / 1-cell centre levels of the plane
            q = (p - lo) / (hi - lo + 1e-9)               # 0 on the empty side, 1 on the toner side
            if not up:
                q = 1 - q                                  # now rising for both: 0 left, 1 right
            mid = slice(S, 3 * S)                          # crossings only within +-1 cell
            qq, uq = q[mid], u[mid]
            j = np.nonzero((qq[:-1] < 0.5) & (qq[1:] >= 0.5))[0]
            if len(j) == 0:
                xs.append(np.nan); continue
            j = j[np.argmin(np.abs(uq[j] - c))]
            xs.append(uq[j] + (0.5 - qq[j]) / (qq[j + 1] - qq[j]) / S)
        xr, xf = xs
        res[i] = 0.5 * (xr + xf) - c
        gain[i] = 0.5 * (xf - xr)
    return cs, res, gain, nr, nf


def step_fit(cs, res_px, narrow_cells, exclude_own=True):
    """res_px[c] = a + b c - J N(c), N(c) = number of narrow cells q with q + 1 <= c
    (boundary c lies after narrow cell q when c >= q + 1).  With exclude_own the narrow
    cells' own two boundaries (q, q + 1) are left out.  Returns J (px), a, b, rms, n."""
    N = np.array([sum(1 for q in narrow_cells if q + 1 <= c) for c in cs], float)
    ok = np.isfinite(res_px)
    if exclude_own:
        own = set()
        for q in narrow_cells:
            own |= {q, q + 1}
        ok &= np.array([c not in own for c in cs])
    X = np.c_[np.ones(ok.sum()), cs[ok], -N[ok]]
    k, *_ = np.linalg.lstsq(X, res_px[ok], rcond=None)
    r = res_px[ok] - X @ k
    # standard error of J
    s2 = (r ** 2).sum() / max(ok.sum() - 3, 1)
    cov = s2 * np.linalg.pinv(X.T @ X)
    return dict(J_px=float(k[2]), J_se_px=float(np.sqrt(cov[2, 2])), a=float(k[0]), b=float(k[1]),
                rms_px=float(np.sqrt((r ** 2).mean())), n=int(ok.sum()))


def boundaries_integral(Rk, G, v0, v1, u0, u1, axis, pad=3, nmin=3):
    """As boundaries(long=True) but the edge position of each mean profile is the
    centroid of its derivative over +-1.5 cells (u_right - integral of the
    normalised profile), linear in the data: no crossing search."""
    if axis == 'y':
        Rk = Rk.T; G = G.T; v0, v1, u0, u1 = u0, u1, v0, v1
    cs = np.arange(u0 + 1, u1)
    res = np.full(len(cs), np.nan); gain = np.full(len(cs), np.nan)
    lines = np.arange(v0, v1)
    L = np.stack([Rk[(r - v0 + pad) * S + S // 4:(r - v0 + pad) * S + 3 * S // 4].mean(0) for r in lines])
    W = 2 * S
    for i, c in enumerate(cs):
        if c - 2 < 0 or c + 2 > G.shape[1]:
            continue
        b = G[v0:v1, c - 2:c + 2].astype(int)
        rise = (b[:, 0] == 0) & (b[:, 1] == 0) & (b[:, 2] == 1) & (b[:, 3] == 1)
        fall = (b[:, 0] == 1) & (b[:, 1] == 1) & (b[:, 2] == 0) & (b[:, 3] == 0)
        if rise.sum() < nmin or fall.sum() < nmin:
            continue
        k0 = (c - u0 + pad) * S - W
        seg = L[:, k0:k0 + 2 * W]
        xs = []
        for msk, up in ((rise, True), (fall, False)):
            p = seg[msk].mean(0)
            lo, hi = p[:S // 2].mean(), p[-S // 2:].mean()      # plateaus 1.5-2 cells out
            q = (p - lo) / (hi - lo + 1e-12)                   # 0 left, 1 right, for both signs
            q = q[S // 2:-S // 2]                            # u in [c-1.5, c+1.5)
            xs.append(c + 1.5 - q.sum() / S)
        res[i] = 0.5 * (xs[0] + xs[1]) - c
        gain[i] = 0.5 * (xs[1] - xs[0])
    return cs, res, gain


def column_centres(Rk, G, v0, v1, u0, u1, axis, pad=3):
    """Per cell column c (axis 'x'; per row for 'y'): the covariance over the
    strip's lines between the resampled density at each sample along the axis and
    the bit of column c, cov_c(u).  Neighbouring cells' bits are independent of
    column c's, so cov_c is column c's own footprint (its printed width blurred).
    Returns c, centre residual (cells; peak of cov_c box-filtered over one cell,
    parabolic), area of cov_c over +-1.5 cells (cells x density), and the area-
    weighted width proxy."""
    if axis == 'y':
        Rk = Rk.T; G = G.T; v0, v1, u0, u1 = u0, u1, v0, v1
    nl = v1 - v0
    L = Rk[pad * S:(pad + nl) * S].reshape(nl, S, -1).mean(1)       # full line means [lines, samples]
    L = L - L.mean(0, keepdims=True)
    cs = np.arange(u0, u1)
    res = np.full(len(cs), np.nan); area = np.full(len(cs), np.nan)
    box = np.ones(S) / S
    for i, c in enumerate(cs):
        g = G[v0:v1, c].astype(float); g -= g.mean()
        if g.std() == 0:
            continue
        cov = (L * g[:, None]).mean(0) / g.var()                      # density per unit bit, per sample
        k0 = (c - u0 + pad) * S                                       # sample index of u = c
        lo, hi = k0 - S - S // 2, k0 + 2 * S + S // 2                 # u in [c-1.5, c+2.5)
        if lo < 0 or hi > L.shape[1]:
            continue
        seg = cov[lo:hi]
        cum = np.r_[0, np.cumsum(seg)]
        sm = (cum[S:] - cum[:-S]) / S                                 # sm[j] = mean of seg[j:j+S], centre sample j+(S-1)/2
        # box centres within u in [c-0.5, c+1.5): j + S/2 in [S, 3S)
        jj = np.arange(S // 2, 5 * S // 2)
        j = int(jj[np.argmax(sm[jj])])
        a, b, d = sm[j - 1], sm[j], sm[j + 1]
        den = a - 2 * b + d
        fr = 0.5 * (a - d) / den if den < 0 else 0.0
        ucen = c - 1.5 + (j + fr + S / 2) / S
        res[i] = ucen - (c + 0.5)
        area[i] = seg[S // 2: -S // 2].sum() / S                     # over u in [c-1, c+2)
    return cs, res, area
