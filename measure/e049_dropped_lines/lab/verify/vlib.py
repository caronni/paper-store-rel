"""Minimal, independent helpers for the adversarial check (no code from the
channels or grid scripts).

Conventions
- Density D = -log10((v + 0.5) / 255.5) per scan channel (v uint8); R for C, G for M, B for Y.
- Affine A (2 x 3): scan px (y, x) = A[:, :2] @ (v, u) + A[:, 2], (v, u) cell
  coordinates with cell (i, j) spanning [i, i+1) x [j, j+1); scan px integer = pixel centre.
"""
import json, pathlib
import numpy as np
import tifffile
from scipy import ndimage

ROOT = pathlib.Path('<repo>')
SCANS = ROOT / 'scratch/typed-11-11'
GTDIR = ROOT / 'bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol'
OUT = ROOT / 'scratch/typed-11-11/dots-2400/verify'
NY, NX = 3328, 2304


def scan(fileno):
    return tifffile.memmap(SCANS / f'stage5-cmy8-2400-p{fileno}.tiff', mode='r')


def gt(page):
    p = np.load(GTDIR / f'page{page:03d}_gt.npy')
    d = np.unpackbits(p, axis=2, bitorder='big')
    c = d[:, ::2, ::2]
    assert (d[:, 1::2, 1::2] == c).all()
    return np.ascontiguousarray(c)


def dens(v):
    return -np.log10((np.asarray(v, np.float32) + 0.5) / 255.5)


def crop(m, y0, x0, h, w):
    H, W = m.shape[:2]
    out = np.full((h, w, 3), 255, np.uint8)
    ya, xa, yb, xb = max(y0, 0), max(x0, 0), min(y0 + h, H), min(x0 + w, W)
    if yb > ya and xb > xa:
        out[ya - y0:yb - y0, xa - x0:xb - x0] = m[ya:yb, xa:xb]
    return out


def box(A, v0, v1, u0, u1, mg):
    P = np.array([[v0, u0], [v0, u1], [v1, u0], [v1, u1]], float) @ A[:, :2].T + A[:, 2]
    y0 = int(np.floor(P[:, 0].min())) - mg; x0 = int(np.floor(P[:, 1].min())) - mg
    return y0, x0, int(np.ceil(P[:, 0].max())) + mg - y0, int(np.ceil(P[:, 1].max())) + mg - x0


def to_cells(A, y, x):
    Li = np.linalg.inv(A[:, :2])
    dy, dx = y - A[0, 2], x - A[1, 2]
    return Li[0, 0] * dy + Li[0, 1] * dx, Li[1, 0] * dy + Li[1, 1] * dx


def template(G, A, y0, x0, h, w, v0, v1, u0, u1):
    """G [3, NY, NX] bits rendered on crop pixels (nearest cell); NaN outside cells [v0,v1) x [u0,u1)."""
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float64)
    v, u = to_cells(A, yy, xx)
    iv, iu = np.floor(v).astype(int), np.floor(u).astype(int)
    ok = (iv >= v0) & (iv < v1) & (iu >= u0) & (iu < u1)
    out = np.full((3, h, w), np.nan, np.float32)
    out[:, ok] = G[:, iv[ok], iu[ok]]
    return out


def quad_peak(c, i, j):
    """Sub-pixel peak by a least-squares paraboloid over the 3 x 3 neighbourhood."""
    h, w = c.shape
    ys, xs = np.mgrid[-1:2, -1:2]
    z = np.array([[c[(i + a) % h, (j + b) % w] for b in (-1, 0, 1)] for a in (-1, 0, 1)])
    X = np.c_[np.ones(9), ys.ravel(), xs.ravel(), ys.ravel() ** 2, xs.ravel() ** 2, (ys * xs).ravel()]
    k = np.linalg.lstsq(X, z.ravel(), rcond=None)[0]
    H = np.array([[2 * k[3], k[5]], [k[5], 2 * k[4]]])
    try:
        d = -np.linalg.solve(H, k[1:3])
    except np.linalg.LinAlgError:
        d = np.zeros(2)
    if np.abs(d).max() > 1:
        d = np.zeros(2)
    return d


def ncc_shift(D, T, lim, planes=(0, 1, 2)):
    """Shift s (px) with scan(p + s) ~ template(p), mean over the given plane / channel
    pairs of the normalised cross-correlation; |s| <= lim.  Returns s, peak NCC."""
    h, w = D.shape[1:]
    acc = np.zeros((h, w))
    for k in planes:
        ok = ~np.isnan(T[k])
        t = np.where(ok, T[k] - np.nanmean(T[k]), 0.0)
        a = np.where(ok, D[k] - D[k][ok].mean(), 0.0)          # scan zero-mean on the template support
        a_full = D[k] - D[k][ok].mean()
        c = np.fft.irfft2(np.fft.rfft2(a_full) * np.conj(np.fft.rfft2(t)), s=(h, w))
        acc += c / (np.sqrt((t ** 2).sum() * (a ** 2).sum()) + 1e-12)
    acc /= len(planes)
    idx = np.r_[0:lim + 1, -lim:0]
    sub = acc[np.ix_(idx % h, idx % w)]
    i, j = np.unravel_index(np.argmax(sub), sub.shape)
    s = np.array([idx[i], idx[j]], float) + quad_peak(acc, idx[i] % h, idx[j] % w)
    return s, float(sub[i, j])


def lsq_affine(cells, px):
    X = np.c_[cells, np.ones(len(cells))]
    M = np.linalg.lstsq(X, px, rcond=None)[0]
    return M.T, px - X @ M


def tile_affine(m, G, A, v0, u0, n=64, nb=4, coarse=48, iters=4):
    """Own lock of an n x n cell region: one coarse shift (+-coarse px), then an
    affine from nb x nb block shifts, iterated.  Returns A, block rms residual, NCC."""
    y0, x0, h, w = box(A, v0, v0 + n, u0, u0 + n, coarse + 8)
    D = dens(crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    T = template(G, A, y0, x0, h, w, v0, v0 + n, u0, u0 + n)
    s, pk0 = ncc_shift(D, T, coarse)
    A = A.copy(); A[:, 2] += s
    bs = n // nb; rms = np.nan
    for _ in range(iters):
        cells, pix = [], []
        for a in range(nb):
            for b in range(nb):
                bv, bu = v0 + a * bs, u0 + b * bs
                by, bx, bh, bw = box(A, bv, bv + bs, bu, bu + bs, 8)
                if by < y0 or bx < x0 or by + bh > y0 + h or bx + bw > x0 + w:
                    continue
                Db = D[:, by - y0:by - y0 + bh, bx - x0:bx - x0 + bw]
                Tb = template(G, A, by, bx, bh, bw, bv, bv + bs, bu, bu + bs)
                sb, _ = ncc_shift(Db, Tb, 6)
                cc = np.array([bv + bs / 2, bu + bs / 2])
                cells.append(cc); pix.append(A[:, :2] @ cc + A[:, 2] + sb)
        if len(cells) < 6:
            break
        A2, r = lsq_affine(np.array(cells), np.array(pix))
        if np.abs(A2[:, :2] - A[:, :2]).max() > 0.05 * np.abs(A[:, :2]).max():
            break                                    # degenerate (no lock): keep the last affine
        step = np.abs(A2 - A).max(); A = A2
        rms = float(np.sqrt((r ** 2).sum(1).mean()))
        if step < 0.005:
            break
    T = template(G, A, y0, x0, h, w, v0, v0 + n, u0, u0 + n)
    _, pk = ncc_shift(D, T, 3)
    return A, rms, pk


def pitch_rot(A):
    L = A[:, :2]
    py, px = np.hypot(L[0, 0], L[1, 0]), np.hypot(L[0, 1], L[1, 1])
    Mm = L * np.sign(L[0, 0])
    rot = np.arctan2(Mm[1, 0] - Mm[0, 1], Mm[0, 0] + Mm[1, 1])
    return float(py), float(px), float(rot * 1e3)


def best_threshold(v, b):
    o = np.argsort(v, kind='stable'); bs = b[o].astype(np.int64); n = len(v)
    ones_below = np.r_[0, np.cumsum(bs)]
    err = ones_below + ((n - bs.sum()) - (np.arange(n + 1) - ones_below))
    i = int(np.argmin(err)); vs = v[o]
    thr = vs[0] - 1 if i == 0 else (vs[-1] + 1 if i == n else 0.5 * (vs[i - 1] + vs[i]))
    return float(thr), float(err[i] / n)


def dprime(v, b):
    a, c = v[b == 0], v[b == 1]
    return float((c.mean() - a.mean()) / np.sqrt(0.5 * (a.var() + c.var())))


def rayleigh(lists, mods):
    """Per modulus: pooled R over lists, each list with its own phase (Z summed)."""
    Z = np.zeros(len(mods)); N = 0
    for p in lists:
        p = np.asarray(p, float); p = p[np.isfinite(p)]
        if p.size == 0:
            continue
        ph = 2 * np.pi * p[None, :] / np.asarray(mods)[:, None]
        Z += (np.cos(ph).sum(1) ** 2 + np.sin(ph).sum(1) ** 2) / p.size
        N += p.size
    return np.sqrt(Z / max(N, 1)), N


def save(name, obj):
    def cl(o):
        if isinstance(o, dict):
            return {str(k): cl(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [cl(v) for v in o]
        if isinstance(o, np.ndarray):
            return cl(o.tolist())
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else round(float(o), 5)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    (OUT / name).write_text(json.dumps(cl(obj), indent=1))
