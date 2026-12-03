"""Card 5.8: cell-pitch estimators for a scan of unknown resolution.

E1, edge_pitch(): the pure-Python candidate for c.py.  It reads the PGM bytes
as c.py's Scan holds them (buf, off, W, H, bpp), no numpy.  The edge signal
of a line is the absolute first difference of its pixels: adjacent cells are
independent random bits, so the raw intensity's autocorrelation is a triangle
falling to zero at one cell, while the edges sit on the lattice and their
autocorrelation peaks at the pitch and its multiples.

E2, spectral_pitch(): the numpy reference in the manner of holo3's survey
(src/holo/receiver/plugins/survey.py, _estimate_lattice and
_measure_cell_pitch): gradient magnitude, Hann window, 2-D FFT, one peak per
probe band, the largest pitch the other strong peaks integer-divide.
"""
import math, time
from operator import mul


# ---- E1: the pure-Python candidate ---------------------------------------

def edge_pitch(buf, off, W, H, bpp=1, lines=16, span=1500, top=48, rule=None, merge=True):
    """merge: one autocorrelation summed over rows and columns (E1 as reported); else one
    each, the pitch their mean (the first runs: the median of two is their mean)."""
    t0 = time.time()
    row = W * bpp
    est = []
    acc = [0.0] * (top + 3)
    for horiz in (1, 0):
        n = min(span, (W if horiz else H) - 2)
        m = min(span, (H if horiz else W) - 2)
        a0 = ((W if horiz else H) - n) // 2
        b0 = ((H if horiz else W) - m) // 2
        if not merge:
            acc = [0.0] * (top + 3)
        for k in range(lines):
            b = b0 + (2 * k + 1) * m // (2 * lines)
            if horiz:
                v = buf[off + b * row + a0 * bpp: off + b * row + (a0 + n) * bpp: bpp]
            else:
                v = buf[off + a0 * row + b * bpp: off + (a0 + n) * row + b * bpp: row]
            d = [abs(x - y) for x, y in zip(v, v[1:])]
            mu = sum(d) / len(d)
            d = [x - mu for x in d]
            for L in range(top + 3):
                acc[L] += sum(map(mul, d, d[L:]))
        if not merge:
            est.append((rule or peak)(acc, top))
    if merge:
        p = (rule or peak)(acc, top)
        return dict(pitch=p, rotation=None, seconds=time.time() - t0)
    good = [e for e in est if e]
    p = sum(good) / len(good) if good else None     # the median of two is their mean
    return dict(pitch=p, rows=est[0], cols=est[1], rotation=None, seconds=time.time() - t0)


def peak(acc, top, tol=0.06, high=0.4, v=3):
    """The smallest lag whose score and whose multiples' scores are high, refined over its multiples.
    v=1 (first run): the score is the autocorrelation r; a candidate is a local maximum of r;
        high means 0.4 of r's maximum over lags 2..top.
    v=2: the score s takes in the larger positive neighbour of r, so that a peak falling
        between two integer lags is not halved; candidates and high on s.
    v=3 (E1 as reported): v2's score, but its neighbour is never lag 1 (the edge signal's own width); a
        candidate must be a local maximum of r; high is 0.4 of the strongest local maximum,
        so that the central lobe of a blurred edge does not set the bar.
    v=4 (tried, regressed: the halving fired on sharp and lightly blurred pages): v3, and the half of the lag found wins when 1.5 and 2.5 times it
        are high local maxima too (a blur that sinks the first peak into the central lobe's
        undershoot leaves the second as the smallest); the refinement walks past a multiple
        it cannot place instead of stopping there."""
    if acc[0] <= 0:
        return None
    r = [a / acc[0] for a in acc]
    if v == 1:
        s = r
    else:
        s = [r[L] + max(0, r[L - 1] if L > 2 or v == 2 else 0, r[L + 1]) if L else r[0] for L in range(top + 2)]
    if v == 3:
        loc = [L for L in range(2, top + 1) if r[L] >= r[L - 1] and r[L] >= r[L + 1]]
        if not loc:
            return None
        hi = high * max(s[L] for L in loc)
    else:
        loc = [L for L in range(2, top + 1) if s[L] >= s[L - 1] and s[L] >= s[L + 1]]
        hi = high * max(s[2:top + 1])
    for L in loc:
        if s[L] < hi:
            continue
        if all(max(s[j] for j in range(int(k * L * (1 - tol)), int(k * L * (1 + tol)) + 2)) >= hi
               for k in (2, 3) if k * L * (1 + tol) + 1 <= top):
            break
    else:
        return None
    if v >= 4:
        h = [round(x * L / 2) for x in (3, 5) if x * L / 2 + 2 <= top]
        if h and all(max(s[j - 1:j + 2]) >= hi and {j - 1, j, j + 1} & set(loc) for j in h):
            L = L / 2
    hi = high * (max(r[L] for L in loc) if v >= 3 else max(r[2:top + 1]))
    # refine: walk the multiples, each found within a lag of its prediction, parabola on each
    p, sk, sp = float(L), 0.0, 0.0
    for k in range(1, int(top / L) + 1):
        c = round(k * p)
        if c + 1 > top + 1:
            break
        c = max((c - 1, c, c + 1), key=lambda j: r[j] if j <= top else -9)
        if c > top or c < 2:
            break
        y0, y1, y2 = r[c - 1], r[c], r[c + 1]
        den = y0 - 2 * y1 + y2
        if den >= 0 or y1 < hi / 2:
            if v >= 4:
                continue
            break
        x = c + 0.5 * (y0 - y2) / den
        sk += k * k; sp += k * x
        p = sp / sk
    return p


def comb(acc, top, lo=2.5, step=1.005):
    """E1c: the comb rule.  For every trial pitch P (2.5 px up, 0.5 % apart, while 3P <= top),
    the SUM over its teeth up to top of r(kP) - r((k - 1/2)P), r linearly interpolated, a
    trough below lag 2 left out (v1 of the comb took the mean and dropped the tooth too, and
    an odd multiple of the pitch tied with it: its troughs fall on troughs as well).  The
    pitch's own comb has teeth on every peak; its half puts half its teeth on troughs; a
    multiple has fewer teeth on the same peaks, so it sums less.  The best P is refined by a parabola over its two grid neighbours."""
    if acc[0] <= 0:
        return None
    r = [a / acc[0] for a in acc]
    f = lambda x: r[int(x)] + (x - int(x)) * (r[int(x) + 1] - r[int(x)])
    def sc(P):
        return sum(f(k * P) - (f((k - .5) * P) if (k - .5) * P >= 2 else 0) for k in range(1, int(top / P) + 1))
    best, P = None, lo
    while 3 * P <= top:
        c = sc(P)
        if best is None or c > best[0]:
            best = (c, P)
        P *= step
    c, P = best
    if c <= 0:
        return None
    y0, y2 = sc(P / step), sc(P * step)
    den = y0 - 2 * c + y2
    return P * step ** (0.5 * (y0 - y2) / den) if den < 0 else P


# ---- E1d: E1 over four directions (rows, columns, both diagonals) ---------

def edge_pitch4(buf, off, W, H, bpp=1, lines=16, span=1500, top=48):
    """E1's sums along rows, columns and both diagonals.  A line at angle phi to a lattice
    axis sees the edges at p / cos(phi); the direction nearest an axis (|phi| <= 22.5 deg)
    gives the smallest estimate.  Returns that minimum (pitch), the formula refinement
    (pitch_f: from the nearest direction n and the one 45 degrees off it, f,
    p = 1 / sqrt(1/n^2 + (sqrt2/f - 1/n)^2)), and the rotation hint 0 or 45."""
    t0 = time.time()
    row = W * bpp
    sq = min(W, H)
    n = min(span, sq * 2 // 3)
    sp = max(1, min(span, sq // 3) // lines)
    est = []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        acc = [0.0] * (top + 3)
        for k in range(lines):
            o = (2 * k + 1 - lines) * sp // 2
            y0 = H // 2 + o * dx - n // 2 * dy
            x0 = W // 2 - o * dy - n // 2 * dx
            st = dy * row + dx * bpp
            a = off + y0 * row + x0 * bpp
            v = buf[a: a + n * st: st]
            d = [abs(x - y) for x, y in zip(v, v[1:])]
            mu = sum(d) / len(d)
            d = [x - mu for x in d]
            for L in range(top + 3):
                acc[L] += sum(map(mul, d, d[L:]))
        e = peak(acc, top)
        est.append(e * (2 ** 0.5 if dy and dx else 1) if e else None)
    ax = [e for e in est[:2] if e]
    dg = [e for e in est[2:] if e]
    a = min(ax) if ax else None
    g = min(dg) if dg else None
    if a is None and g is None:
        return dict(pitch=None, pitch_f=None, rotation=None, dirs=est, seconds=time.time() - t0)
    near, far, rot = (a, g, 0) if g is None or (a is not None and a <= g) else (g, a, 45)
    pf = near
    if far and 2 ** 0.5 / far > 1 / near:
        pf = 1 / ((1 / near) ** 2 + (2 ** 0.5 / far - 1 / near) ** 2) ** 0.5
    return dict(pitch=near, pitch_f=pf, rotation=rot, dirs=est, seconds=time.time() - t0)


def e1_file(path):
    raw = open(path, 'rb').read()
    W, H, maxv, off = header(raw)
    return edge_pitch(raw, off, W, H, 2 if maxv > 255 else 1)


def header(raw):
    fields, at = [], 2
    while len(fields) < 3:
        while raw[at] in b' \t\r\n':
            at += 1
        if raw[at] == 35:
            while raw[at] not in b'\r\n':
                at += 1
            continue
        s = at
        while raw[at] not in b' \t\r\n':
            at += 1
        fields.append(int(raw[s:at]))
    return fields[0], fields[1], fields[2], at + 1


# ---- E2: the numpy reference ---------------------------------------------

PROBES = (3.0, 4.5, 6.0, 9.0, 12.0, 18.0, 24.0, 36.0)
BAND = (2.5, 48.0)
WINDOW = 2048
CONTRAST_FLOOR = 30.0
DEDUPE = 0.05            # holo3 has 0.02; 0.05 merges a band-edge side lobe into its peak
RATIO_TOL = 0.08


def spectral_pitch(img, dedupe=None):
    import numpy as np
    t0 = time.time()
    H, W = img.shape
    h, w = min(H, WINDOW), min(W, WINDOW)
    y0, x0 = (H - h) // 2, (W - w) // 2
    f = np.asarray(img[y0:y0 + h, x0:x0 + w], np.float64)
    gy, gx = np.gradient(f)
    g = np.hypot(gy, gx)
    g -= g.mean()
    g *= np.hanning(h)[:, None] * np.hanning(w)[None, :]
    S = np.abs(np.fft.rfft2(g))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    rad = np.hypot(fy, fx)
    strong = []
    for probe in PROBES:
        lo, hi = max(BAND[0], probe / 2), min(BAND[1], probe * 2)
        if min(h, w) < 8 * probe:
            continue
        m = (rad >= 1 / hi) & (rad <= 1 / lo)
        sp = np.where(m, S, 0.0)
        iy, ix = np.unravel_index(int(np.argmax(sp)), sp.shape)
        vals = sp[sp > 0]
        med = float(np.median(vals)) if vals.size else 0.0
        if med <= 0:
            continue
        con = float(sp[iy, ix] / med)
        # sub-bin refinement: a parabola along each axis of the 3 x 3 around the peak
        dy = dx = 0.0
        if True:                       # fy wraps around
            a, b, c = S[(iy - 1) % h, ix], S[iy, ix], S[(iy + 1) % h, ix]
            dn = a - 2 * b + c
            dy = 0.5 * (a - c) / dn if dn < 0 else 0.0
        if 0 < ix < S.shape[1] - 1:
            a, b, c = S[iy, ix - 1], S[iy, ix], S[iy, ix + 1]
            dn = a - 2 * b + c
            dx = 0.5 * (a - c) / dn if dn < 0 else 0.0
        py = (fy[iy, 0] + dy / h)
        px = (fx[0, ix] + dx / w)
        fr = math.hypot(py, px)
        if fr <= 0 or con < CONTRAST_FLOOR:
            continue
        pitch = 1 / fr
        ang = math.degrees(math.atan2(-py, px))
        ang = (ang + 45) % 90 - 45
        for i, (q, cq, aq) in enumerate(strong):
            if abs(pitch / q - 1) < (DEDUPE if dedupe is None else dedupe):
                if con > cq:
                    strong[i] = (pitch, con, ang)
                break
        else:
            strong.append((pitch, con, ang))
    if not strong:
        return dict(pitch=None, rotation=None, strong=[], seconds=time.time() - t0)
    strong.sort(key=lambda s: -s[0])
    pick = None
    for p, c, a in strong:
        if all(abs(p / q - max(1, round(p / q))) <= RATIO_TOL * max(1, round(p / q)) for q, _, _ in strong):
            pick = (p, c, a)
            break
    fallback = pick is None
    if fallback:
        pick = max(strong, key=lambda s: s[1])
    return dict(pitch=pick[0], rotation=pick[2], contrast=pick[1], fallback=fallback,
                strong=[[round(p, 4), round(c, 1), round(a, 2)] for p, c, a in strong], seconds=time.time() - t0)


def e2_file(path):
    import numpy as np
    raw = open(path, 'rb').read()
    W, H, maxv, off = header(raw)
    if maxv > 255:
        img = np.frombuffer(raw, np.uint8, W * H * 2, off)[::2].reshape(H, W)
    else:
        img = np.frombuffer(raw, np.uint8, W * H, off).reshape(H, W)
    return spectral_pitch(img)


if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]:
        a, b = e1_file(p), e2_file(p)
        print(p, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in a.items()},
              {k: (round(v, 4) if isinstance(v, float) else v) for k, v in b.items()})
