"""E1 as it would stand in c.py: pitch.edge_pitch(merge=True) with pitch.peak(v=3), in one
plain function, no variants.  Its size is the size estimate; estimates.py checks that it
returns what E1 returns on every image."""
from operator import mul


def pitch(buf, off, W, H, z=1):
    r = [0.0] * 51
    for s, t, n, m in ((z, W * z, W, H), (W * z, z, H, W)):
        a, b = min(1500, n - 2), min(1500, m - 2)
        for k in range(16):
            q = off + (n - a) // 2 * s + ((m - b) // 2 + (2 * k + 1) * b // 32) * t
            v = buf[q:q + a * s:s]
            d = [abs(x - y) for x, y in zip(v, v[1:])]
            u = sum(d) / len(d)
            d = [x - u for x in d]
            for L in range(51):
                r[L] += sum(map(mul, d, d[L:]))
    if r[0] <= 0:
        return None
    r = [x / r[0] for x in r]
    s = [x + max(0, r[L - 1] if L > 2 else 0, r[L + 1]) for L, x in enumerate(r[:50])]
    o = [L for L in range(2, 49) if r[L - 1] <= r[L] >= r[L + 1]]
    if not o:
        return None
    h = .4 * max(s[L] for L in o)
    for L in o:
        if s[L] >= h and all(max(s[int(k * L * .94):int(k * L * 1.06) + 2]) >= h
                             for k in (2, 3) if k * L * 1.06 + 1 <= 48):
            break
    else:
        return None
    h = .2 * max(r[j] for j in o)
    p, a, b = L, 0, 0
    for k in range(1, 48 // L + 1):
        c = round(k * p)
        if c > 48:
            break
        c = max((c - 1, c, c + 1), key=lambda j: r[j] if j <= 48 else -9)
        if c > 48 or c < 2:
            break
        y, x, w = r[c - 1:c + 2]
        e = y - 2 * x + w
        if e >= 0 or x < h:
            break
        a += k * k
        b += k * (c + .5 * (y - w) / e)
        p = b / a
    return p
