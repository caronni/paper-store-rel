"""Card 5.8, round 2: the signed-gradient trough, readable, in c_readable.py's
style (pure Python, no imports, the reader's buf/off/W/H/bpp).  This file is
the text priced as the readable form (trough_price.py takes everything from
'def trough_pitch' on); trough.py runs it on the 123 images.

Not run directly: imported by trough.py and trough_price.py.
"""


def trough_pitch(buf, off, W, H, bpp, top=56):
    """The cell pitch in pixels and a confidence, from the signs of the
    edges, or None.  Along 16 rows and 16 columns through the middle of the
    image (1,500 pixels each at most), the signed difference of neighbouring
    pixels is summed into one autocorrelation over the lags 0 to top.
    Adjacent cells are independent, so the two edges of one cell have
    opposite signs as often as not, the same sign never more: the
    autocorrelation dips at one cell.  The first trough at least half as
    deep as the deepest is the pitch, placed by a parabola through its three
    samples, and refined over the troughs near 2, 3 and 4 cells where they
    are local minima a quarter as deep or more.  The confidence is the
    trough's depth below the autocorrelation's mean over the lags 1 to top,
    in standard deviations of it."""
    row = W * bpp
    acc = [0] * (top + 2)
    for s, t, n, m in ((bpp, row, W, H), (row, bpp, H, W)):     # rows, then columns
        a, b = min(1500, n - 2), min(1500, m - 2)
        for k in range(16):
            q = off + (n - a) // 2 * s + ((m - b) // 2 + (2 * k + 1) * b // 32) * t
            v = buf[q:q + a * s:s]
            d = [x - y for x, y in zip(v[1:], v)]
            for L in range(top + 2):
                acc[L] += sum(map(int.__mul__, d, d[L:]))
    if acc[0] <= 0:
        return None
    r = [x / acc[0] for x in acc]
    low = min(r[1:top + 1])
    for L in range(1, top + 1):
        if r[L - 1] >= r[L] <= r[L + 1] and r[L] <= low / 2:
            break
    else:
        return None

    def vertex(c):                      # parabola through three samples
        den = r[c - 1] - 2 * r[c] + r[c + 1]
        return c + (max(-0.5, min(0.5, 0.5 * (r[c - 1] - r[c + 1]) / den)) if den > 0 else 0)
    p = vertex(L)
    sk, sp = 1, p                       # least squares over the troughs at k cells
    for k in (2, 3, 4):
        c = round(k * p)
        if c >= top:
            break
        c = min((c - 1, c, c + 1), key=lambda j: r[j])
        if r[c - 1] >= r[c] <= r[c + 1] and r[c] <= r[L] / 4:
            sk += k * k
            sp += k * vertex(c)
    mean = sum(r[1:top + 1]) / top
    sd = (sum((x - mean) ** 2 for x in r[1:top + 1]) / top) ** 0.5
    return sp / sk, (mean - r[L]) / max(sd, 1e-9)
