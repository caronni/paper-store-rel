"""jpeg_recode.py -- lossless JPEG recoder for stage 5 (DESIGN.md, group jpg).

encode(jpeg_bytes) -> blob, decode(blob) -> jpeg_bytes, byte-exact.
Baseline / extended sequential Huffman JPEG (SOF0, SOF1), 8-bit, one
interleaved scan holding every component.  Everything up to and including
the SOS segment, and everything after the scan (EOI, trailing bytes), is
kept verbatim; the scan is Huffman-decoded into quantised coefficients,
which are coded component by component in raster order of blocks by the
32-bit binary arithmetic coder of stage 4 (12-bit probabilities).  Per
block (lepton's order): the count of nonzeros in the 7x7 interior, the
interior in zigzag order (zero flag, Exp-Golomb exponent and mantissa,
sign), the top row and the left column, each with its count and a
prediction from the neighbour across the edge (continuity of the pixel
rows at the block boundary), then DC as the residual of five predictions
blended by their errors on the neighbouring blocks.  Every binary decision
mixes two to five adaptive contexts (dual-rate states) by a small integer
logistic mixer and an APM; all arithmetic is integer, so the tables are
the same on every machine.  decode() re-runs the standard Huffman encoder with
the file's own tables, restart markers, byte stuffing and the recorded
padding.  encode() checks decode(encode(x)) == x and raises NotReproducible
otherwise.  Pure Python, stdlib only (zlib), Python 3.11+.

The decoder side (what e.py carries) is between the seams
'# BEGIN DECODE SIDE' and '# END DECODE SIDE'; the encoder side follows.
"""
import zlib


class NotReproducible(Exception):
    pass


# BEGIN DECODE SIDE
F32 = 0xFFFFFFFF
ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28,
      35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]
QM = [min(11, x.bit_length() + (x > 2) + (x > 5)) for x in range(4096)]   # neighbour magnitude buckets
QN = [n if n < 8 else 8 + (n - 8) // 4 for n in range(64)]               # nonzero-count buckets
BAND = [k if k < 16 else 16 + (k - 16) // 4 for k in range(64)]
RATE = [65536 // (j + 2) for j in range(1024)]
LIM = 90


def rv(b, p):
    """varint at b[p] -> (value, next p)."""
    v = s = 0
    while True:
        c = b[p]
        p += 1
        v |= (c & 127) << s
        s += 7
        if c < 128:
            return v, p


def parse_head(h):
    """Tables of the segments up to and including SOS: (comps, mcux, mcuy, dri, huff)."""
    p, huff, dri, sof, sos, qt = 2, {}, 0, None, None, {}
    while p < len(h):
        while h[p] == 0xFF and h[p + 1] == 0xFF:
            p += 1
        m = h[p + 1]
        if 0xD0 <= m <= 0xD7 or m == 1:
            p += 2
            continue
        n = h[p + 2] << 8 | h[p + 3]
        s = h[p + 4:p + 2 + n]
        p += 2 + n
        if m in (0xC0, 0xC1):
            if s[0] != 8:
                raise NotReproducible('precision')
            sof = (s[1] << 8 | s[2], s[3] << 8 | s[4], [(s[6 + 3 * i], s[7 + 3 * i] >> 4, s[7 + 3 * i] & 15, s[8 + 3 * i]) for i in range(s[5])])
        elif 0xC2 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            raise NotReproducible('not baseline/sequential Huffman')
        elif m == 0xC4:
            q = 0
            while q < len(s):
                tc = s[q]
                cnt = s[q + 1:q + 17]
                sy = s[q + 17:q + 17 + sum(cnt)]
                q += 17 + sum(cnt)
                code, k, codes = 0, 0, {}
                for ln in range(1, 17):
                    for _ in range(cnt[ln - 1]):
                        codes[sy[k]] = (code, ln)
                        code, k = code + 1, k + 1
                    code <<= 1
                huff[(tc >> 4, tc & 15)] = codes
        elif m == 0xDB:
            q = 0
            while q < len(s):
                w = 1 + (s[q] >> 4)
                qt[s[q] & 15] = [s[q + 1 + 2 * i] << 8 | s[q + 2 + 2 * i] for i in range(64)] if w == 2 else list(s[q + 1:q + 65])
                q += 1 + 64 * w
        elif m == 0xDD:
            dri = s[0] << 8 | s[1]
        elif m == 0xDA:
            sos = [(s[1 + 2 * i], s[2 + 2 * i] >> 4, s[2 + 2 * i] & 15) for i in range(s[0])]
            if s[1 + 2 * s[0]:4 + 2 * s[0]] != bytes((0, 63, 0)):
                raise NotReproducible('spectral selection')
    if sof is None or sos is None:
        raise NotReproducible('no SOF0/SOF1 or SOS')
    W, H, fc = sof
    if len(sos) != len(fc) or [c[0] for c in sos] != [c[0] for c in fc]:
        raise NotReproducible('scan is not one interleaved scan of all components')
    hm, vm = max(c[1] for c in fc), max(c[2] for c in fc)
    mcux, mcuy = -(-W // (8 * hm)), -(-H // (8 * vm))
    if any(c[3] not in qt for c in fc):
        raise NotReproducible("missing quantisation table")
    comps = [(c[1], c[2], mcux * c[1], mcuy * c[2], d[1], d[2], qt[c[3]]) for c, d in zip(fc, sos)]
    return comps, mcux, mcuy, dri, huff


def model(comps, blocks, bit):
    """Code (encoder) or rebuild (decoder) every block's coefficients through bit(contexts, mixer, y) -> y.

    blocks[c] is a list of 64-lists in zigzag order, raster order of the component's block grid.
    Per block: the 7x7 interior (count, then zigzag), the top row predicted from the block above,
    the left column predicted from the block on the left, then DC.  A context is an int
    (family << 40 | class << 36 | fields), a mixer an int of the same kind."""
    NA = []
    for c, (h, v, bw, bh, td, ta, q) in enumerate(comps):
        g = (0 if c == 0 else 1) << 36
        S = edge_specs(q)
        bl = blocks[c]
        nb = bw * bh
        N7, RC, CC, ER, LI = [0] * nb, [0] * nb, [0] * nb, [None] * nb, [0] * nb
        NA.append(N7)
        if c == 0:
            X, xr, yr = None, 0, 0
        else:
            X, xr, yr = NA[c - 1], comps[0][2] // bw, comps[0][3] // bh
        for i in range(nb):
            b = bl[i]
            y, x = divmod(i, bw)
            A = bl[i - bw] if y else None
            L = bl[i - 1] if x else None
            AL = bl[i - bw - 1] if y and x else None
            LL = bl[i - 2] if x > 1 else None
            AA = bl[i - 2 * bw] if y > 1 else None
            cA = N7[i - bw] if y else 63
            cL = N7[i - 1] if x else 63
            if A is not None and L is not None:
                cn = QN[cA + cL + 1 >> 1]
            elif A is not None or L is not None:
                cn = QN[cA if A is not None else cL]
            else:
                cn = 22
            if X is None:
                cx = N7[i - bw + 1] if y and x + 1 < bw else 63
            elif c == 1:
                cx = X[y * yr * comps[0][2] + x * xr]
            else:
                cx = X[i]
            # the interior: count of nonzeros (6-bit tree), then zigzag order until the count is spent
            n = 0
            for k in INT:
                n += b[k] != 0
            t = 1
            for j in range(5, -1, -1):
                t = t * 2 + bit((g | 1 << 40 | cn << 8 | t, g | 2 << 40 | QN[cA] << 16 | QN[cL] << 8 | t,
                                 g | 3 << 40 | QN[cx] << 8 | t), g | 1 << 40, n >> j & 1)
            n = t - 64
            N7[i] = rem = n
            lk, la, ll = 0, LI[i - bw] if y else 64, LI[i - 1] if x else 64
            idx = 0
            for k in INT:
                if not rem:
                    break
                nn = ZZ[k]
                if A is not None:
                    a = A[k]
                    qa, sa = QS[abs(a) if abs(a) < 64 else 63], (a > 0) - (a < 0) + 1
                else:
                    qa, sa = 8, 3
                if L is not None:
                    l = L[k]
                    ql, sl = QS[abs(l) if abs(l) < 64 else 63], (l > 0) - (l < 0) + 1
                else:
                    ql, sl = 8, 3
                if AL is not None:
                    pm = abs(A[k]) + abs(L[k])
                elif A is not None:
                    pm = abs(A[k]) * 2
                elif L is not None:
                    pm = abs(L[k]) * 2
                else:
                    pm = 0
                qm = QM[pm if pm < 4096 else 4095]
                if nn & 7 > 1:
                    f = b[IZ[nn - 1]]
                    q1, s1 = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                else:
                    q1, s1 = 8, 3
                if nn >> 3 > 1:
                    f = b[IZ[nn - 8]]
                    q2, s2 = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                else:
                    q2, s2 = 8, 3
                if LL is not None:
                    f = LL[k]
                    f1, t1 = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                else:
                    f1, t1 = 8, 3
                if AA is not None:
                    f = AA[k]
                    f2, t2 = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                else:
                    f2, t2 = 8, 3
                val = b[k]
                if rem < 49 - idx:
                    nzf = bit((g | 4 << 40 | k << 16 | QN[rem] << 8 | qm, g | 5 << 40 | k << 16 | qa << 8 | ql,
                               g | 6 << 40 | k << 24 | q1 << 16 | q2 << 8 | QN[rem] >> 1, g | 36 << 40 | k << 16 | f1 << 8 | f2,
                               g | 43 << 40 | k << 24 | (13 if la > 63 else max(-4, min(8, la - k)) + 4) << 16 | (13 if ll > 63 else max(-4, min(8, ll - k)) + 4) << 8 | min(rem, 3)), g | 4 << 40 | k, val != 0)
                else:
                    nzf = 1
                idx += 1
                if nzf:
                    m = abs(val)
                    e = m.bit_length()
                    j = 1
                    while j < 11 and bit((g | 7 << 40 | BAND[k] << 16 | qm << 8 | j, g | 8 << 40 | k << 24 | qa << 16 | ql << 8 | j,
                                          g | 9 << 40 | k << 24 | q1 << 16 | q2 << 8 | j, g | 37 << 40 | k << 24 | f1 << 16 | f2 << 8 | j), g | 7 << 40 | k, e > j):
                        j += 1
                    e = j
                    r = 1
                    for j in range(e - 2, -1, -1):
                        r = r * 2 + bit((g | 10 << 40 | e << 16 | (k < 6) << 8 | j, g | 11 << 40 | e << 16 | qm << 8 | j), g | 10 << 40 | e, m >> j & 1)
                    b[k] = -r if bit((g | 12 << 40 | k << 16 | sa << 8 | sl, g | 13 << 40 | k << 16 | s1 << 8 | s2,
                                      g | 41 << 40 | k << 16 | t1 << 8 | t2), g | 12 << 40 | k, val < 0) else r
                    rem, lk = rem - 1, k
            LI[i] = lk
            # the top row (t = 0, from the block above) and the left column (t = 1, from the left)
            for t, E, NB, CT in ((0, ROW, A, RC), (1, COL, L, CC)):
                n = 0
                for k in E:
                    n += b[k] != 0
                nc = CT[i - (bw if t == 0 else 1)] if NB is not None else 8
                ni = 0
                for k in (INT1 if t == 0 else INTC):
                    ni += b[k] != 0
                u = 1
                for j in range(2, -1, -1):
                    u = u * 2 + bit((g | 14 << 40 | t << 24 | QN[N7[i]] << 16 | nc << 8 | u, g | 15 << 40 | t << 16 | ni << 8 | u), g | 14 << 40 | t, n >> j & 1)
                CT[i] = rem = u - 8
                for j, k in enumerate(E):
                    if not rem:
                        break
                    if NB is not None:
                        ka, wa, kb, wb, dv = S[t * 7 + j]
                        s = 0
                        for kk, w in zip(ka, wa):
                            s += w * NB[kk]
                        for kk, w in zip(kb, wb):
                            s -= w * b[kk]
                        p4 = s * 4 // dv
                        pq = QM[abs(p4) if abs(p4) < 4096 else 4095]
                        ps = (p4 > 0) - (p4 < 0) + 1
                    else:
                        pq, ps = 12, 3
                    if A is not None:
                        a = A[k]
                        qa, sa = QS[abs(a) if abs(a) < 64 else 63], (a > 0) - (a < 0) + 1
                    else:
                        qa, sa = 8, 3
                    if L is not None:
                        l = L[k]
                        ql, sl = QS[abs(l) if abs(l) < 64 else 63], (l > 0) - (l < 0) + 1
                    else:
                        ql, sl = 8, 3
                    f = b[ADJ[k]]
                    qi, si = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                    if LL is not None:
                        f = LL[k]
                        f1, t1 = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                    else:
                        f1, t1 = 8, 3
                    if AA is not None:
                        f = AA[k]
                        f2, t2 = QS[abs(f) if abs(f) < 64 else 63], (f > 0) - (f < 0) + 1
                    else:
                        f2, t2 = 8, 3
                    val = b[k]
                    tj = t * 8 + j
                    if rem < 7 - j:
                        nzf = bit((g | 16 << 40 | tj << 16 | rem << 8 | pq, g | 17 << 40 | tj << 16 | qa << 8 | ql,
                                   g | 18 << 40 | tj << 16 | qi << 8 | rem, g | 38 << 40 | tj << 16 | f1 << 8 | f2), g | 16 << 40 | tj, val != 0)
                    else:
                        nzf = 1
                    if nzf:
                        m = abs(val)
                        e = m.bit_length()
                        jj = 1
                        while jj < 11 and bit((g | 19 << 40 | tj << 16 | pq << 8 | jj, g | 20 << 40 | tj << 24 | qa << 16 | ql << 8 | jj,
                                               g | 21 << 40 | tj << 16 | qi << 8 | jj, g | 39 << 40 | tj << 24 | f1 << 16 | f2 << 8 | jj), g | 19 << 40 | tj, e > jj):
                            jj += 1
                        e = jj
                        r = 1
                        for jj in range(e - 2, -1, -1):
                            r = r * 2 + bit((g | 22 << 40 | t << 16 | e << 8 | jj, g | 23 << 40 | tj << 24 | e << 16 | pq << 8 | jj), g | 22 << 40 | e, m >> jj & 1)
                        b[k] = -r if bit((g | 24 << 40 | tj << 16 | ps << 8 | pq, g | 25 << 40 | tj << 16 | sa << 8 | sl,
                                          g | 26 << 40 | tj << 16 | si << 8 | ps, g | 42 << 40 | tj << 16 | t1 << 8 | t2), g | 24 << 40 | tj, val < 0) else r
                        rem -= 1
            # DC: five predictions (the boundary from the left and from above, the median, the left and the
            # upper DC), blended with weights 1 / (1 + their error on the neighbouring blocks)^2
            pp = [0, 0]
            for t, NB in ((14, A), (15, L)):
                if NB is not None:
                    ka, wa, kb, wb, dv = S[t]
                    s = 0
                    for kk, w in zip(ka, wa):
                        s += w * NB[kk]
                    for kk, w in zip(kb, wb):
                        s -= w * b[kk]
                    pp[t - 14] = (2 * s + dv) // (2 * dv)
            if AL is not None:
                a, l, al = A[0], L[0], AL[0]
                P5 = (pp[1], pp[0], max(min(a, l), min(max(a, l), a + l - al)), l, a)
            elif L is not None:
                P5 = (pp[1], pp[1], L[0], L[0], L[0])
            elif A is not None:
                P5 = (pp[0], pp[0], A[0], A[0], A[0])
            else:
                P5 = (0, 0, 0, 0, 0)
            e0 = e1 = e2 = e3 = e4 = 0
            for t in ((i - 1,) if x else ()) + ((i - bw,) if y else ()) + ((i - bw - 1,) if x and y else ()) + ((i - bw + 1,) if y and x + 1 < bw else ()):
                f0, f1, f2, f3, f4 = ER[t]
                e0, e1, e2, e3, e4 = e0 + f0, e1 + f1, e2 + f2, e3 + f3, e4 + f4
            sw = sp = 0
            for ek, pk in zip((e0, e1, e2, e3, e4), P5):
                w = 1099511627776 // (1 + ek) ** 2
                sw, sp = sw + w, sp + w * pk
            pr = max(-1024, min(1024, (sp + sw // 2) // sw))
            ce = QM[min(e0, e1, e2, e3, e4, 4095)]
            sp = QM[min(max(P5) - min(P5), 4095)]
            md, dl = P5[2] - pr, P5[0] - pr
            qd, sd = QS[abs(md) if abs(md) < 64 else 63], (md > 0) - (md < 0) + 1
            ql, sl = QS[abs(dl) if abs(dl) < 64 else 63], (dl > 0) - (dl < 0) + 1
            qn = QN[N7[i]]
            r = b[0] - pr
            j = 0
            if bit((g | 27 << 40 | ce << 16 | sp << 8, g | 28 << 40 | qd << 16 | sd << 8, g | 29 << 40 | ql << 16 | sl << 8,
                    g | 34 << 40 | qn << 8), g | 27 << 40, r != 0):
                m = abs(r)
                e = m.bit_length()
                j = 1
                while j < 12 and bit((g | 27 << 40 | ce << 16 | sp << 8 | j, g | 28 << 40 | qd << 16 | sd << 8 | j,
                                      g | 29 << 40 | ql << 16 | sl << 8 | j, g | 34 << 40 | qn << 8 | j), g | 28 << 40, e > j):
                    j += 1
                e = j
                r = 1
                for j in range(e - 2, -1, -1):
                    r = r * 2 + bit((g | 30 << 40 | e << 8 | j, g | 31 << 40 | ce << 16 | e << 8 | j), g | 30 << 40, m >> j & 1)
                if bit((g | 32 << 40 | ce << 16 | sd << 8 | sl, g | 33 << 40 | qd << 8 | sd, g | 35 << 40 | ql << 8 | sl), g | 32 << 40, b[0] - pr < 0):
                    r = -r
            else:
                r = 0
            b[0] = d0 = pr + r
            ER[i] = (abs(d0 - P5[0]), abs(d0 - P5[1]), abs(d0 - P5[2]), abs(d0 - P5[3]), abs(d0 - P5[4]))


def edge_specs(q):
    """Per predicted coefficient: the neighbour's (zigzag index, weight)s, the block's own, the divisor.

    Continuity of the cosine series at the shared boundary: for the top row (u = 1..7) the block above,
    for the left column (v = 1..7) the block on the left, then DC from above and from the left."""
    S = []
    for t in range(2):
        for j in range(1, 8):
            S.append(_spec([IZ[i * 8 + j] if t == 0 else IZ[j * 8 + i] for i in range(8)], q))
    for t in range(2):
        S.append(_spec([IZ[i * 8] if t == 0 else IZ[i] for i in range(8)], q))
    return S


def _spec(ks, q):
    return (ks, [W8[i] * (-1) ** i * q[ks[i]] for i in range(8)], ks[1:], [W8[i] * q[ks[i]] for i in range(1, 8)], W8[0] * q[ks[0]])


def mixer(code):
    """bit(contexts, m, y) -> y: each context's adaptive probability, stretched, mixed by the weights of
    mixer m (plus a bias), squashed, coded by code(p12, y) -> y; then every part learns."""
    D, WT, AP = {}, {}, {}

    def bit(cx, m, y):
        w = WT.get(m)
        if w is None:
            w = WT[m] = [W0 * 2 // 3] * (2 * len(cx)) + [0]
        vs = [D.get(c, 2199056809984) for c in cx]
        st = [ST[v >> 30] for v in vs] + [ST[v >> 14 & 4095] for v in vs]
        st.append(256)
        d = 0
        for wi, si in zip(w, st):
            d += wi * si
        d >>= 16
        d = -2047 if d < -2047 else 2047 if d > 2047 else d
        p = SQ[d + 2047]
        lo, wt = d + 2048 >> 7, d + 2048 & 127
        ka = m * 33 + lo
        a0, a1 = AP.get(ka) or AI[lo], AP.get(ka + 1) or AI[lo + 1]
        pf = p + 3 * ((a0 * (128 - wt) + a1 * wt) >> 11) >> 2
        y = code(pf if 0 < pf < 4096 else 1 if pf < 1 else 4095, y)
        AP[ka] = a0 + (((y << 16) - a0) * (128 - wt) >> AR)
        AP[ka + 1] = a1 + (((y << 16) - a1) * wt >> AR)
        err = ((y << 12) - p) * LR
        for j in range(len(st)):
            w[j] += st[j] * err >> MS
        for c, v in zip(cx, vs):
            pp, pq, nn = v >> 26, v >> 10 & 65535, v & 1023
            pp, pq = pp + (((y << 16) - pp) * RATE[nn] >> 16), pq + ((y << 16) - pq >> FR)
            D[c] = pp << 26 | pq << 10 | nn + (nn < LIM)
        return y
    return bit


def _squash(d):
    if d > 2047:
        return 4095
    if d < -2047:
        return 1
    w = d & 127
    d = (d >> 7) + 16
    return (SQT[d] * (128 - w) + SQT[d + 1] * w + 64) >> 7


SQT = [1, 2, 3, 6, 10, 16, 27, 45, 73, 120, 194, 310, 488, 747, 1101, 1546, 2047, 2549, 2994, 3348, 3607, 3785, 3901,
       3975, 4024, 4050, 4068, 4079, 4085, 4089, 4092, 4093, 4094]
SQ = [min(4095, max(1, _squash(d))) for d in range(-2047, 2048)]
ST = [2047] * 4096
_pi = 0
for _x in range(-2047, 2048):
    for _i in range(_pi, _squash(_x) + 1):
        ST[_i] = _x
    _pi = max(_pi, _squash(_x) + 1)
IZ = [ZZ.index(n) for n in range(64)]
INT = [k for k in range(64) if ZZ[k] >> 3 and ZZ[k] & 7]
INT1 = [IZ[8 + u] for u in range(1, 8)]
INTC = [IZ[v * 8 + 1] for v in range(1, 8)]
ROW = [IZ[u] for u in range(1, 8)]
COL = [IZ[v * 8] for v in range(1, 8)]
ADJ = [IZ[ZZ[k] + 8] if ZZ[k] < 8 else IZ[ZZ[k] + 1] if ZZ[k] & 7 == 0 else 0 for k in range(64)]
QS = [min(7, x.bit_length() + (x > 2)) for x in range(64)]
W8 = [2896, 4017, 3784, 3406, 2896, 2276, 1567, 799]   # 4096 C(v) cos(v pi / 16): pixel rows 7 and 0
W0, LR, MS, AR, FR = 22000, 48, 16, 14, 4
AI = [_squash(i * 128 - 2048) * 16 for i in range(33)]


def decode(blob):
    """blob -> the JPEG's bytes."""
    o, p = rv(blob, 0)
    ml, p = rv(blob, p)
    meta = zlib.decompress(blob[p:p + ml]) if o & 1 else blob[p:p + ml]
    s = blob[p + ml:] + bytes(8)
    total = o >> 1
    q, head, tail, exc = 0, None, None, {}
    hl, q = rv(meta, q)
    head, q = meta[q:q + hl], q + hl
    tl, q = rv(meta, q)
    tail, q = meta[q:q + tl], q + tl
    ne, q = rv(meta, q)
    for _ in range(ne):
        iv, q = rv(meta, q)
        nb, q = rv(meta, q)
        pv, q = rv(meta, q)
        el, q = rv(meta, q)
        exc[iv] = (nb, pv, meta[q:q + el])
        q += el
    comps, mcux, mcuy, dri, huff = parse_head(head)
    blocks = [[[0] * 64 for _ in range(c[2] * c[3])] for c in comps]
    st = [0, F32, int.from_bytes(s[:4]), 4]

    def code(p, y):
        x1, x2, x, kk = st
        xm = x1 + (x2 - x1 >> 12) * p
        if x <= xm:
            x2, y = xm, 1
        else:
            x1, y = xm + 1, 0
        while (x1 ^ x2) >> 24 == 0:
            x1, x2 = x1 << 8 & F32, x2 << 8 & F32 | 255
            x, kk = x << 8 & F32 | s[kk], kk + 1
        st[0], st[1], st[2], st[3] = x1, x2, x, kk
        return y

    model(comps, blocks, mixer(code))
    out = bytearray(head)
    nm = mcux * mcuy
    iv = dri or nm
    for r0 in range(0, nm, iv):
        out += huff_interval(comps, blocks, huff, mcux, r0, min(nm, r0 + iv), exc.get(r0 // iv))
        if r0 + iv < nm:
            out += bytes((0xFF, 0xD0 + (r0 // iv & 7)))
    out += tail
    if len(out) != total:
        raise NotReproducible('length %d != %d' % (len(out), total))
    return bytes(out)


def huff_interval(comps, blocks, huff, mcux, m0, m1, ex):
    """The stuffed entropy-coded bytes of MCUs m0..m1-1 (one restart interval)."""
    out, acc, n = bytearray(), 0, 0
    pred = [0] * len(comps)
    for mi in range(m0, m1):
        my, mx = divmod(mi, mcux)
        for c, (h, v, bw, bh, td, ta, q) in enumerate(comps):
            dc, ac = huff[(0, td)], huff[(1, ta)]
            bl = blocks[c]
            for yy in range(v):
                row = (my * v + yy) * bw + mx * h
                for xx in range(h):
                    b = bl[row + xx]
                    d = b[0] - pred[c]
                    pred[c] = b[0]
                    sz = abs(d).bit_length()
                    cd, ln = dc[sz]
                    acc, n = (acc << ln | cd) << sz | (d if d >= 0 else d - 1) & (1 << sz) - 1, n + ln + sz
                    r = 0
                    for k in range(1, 64):
                        val = b[k]
                        if val == 0:
                            r += 1
                            continue
                        while r > 15:
                            cd, ln = ac[0xF0]
                            acc, n, r = acc << ln | cd, n + ln, r - 16
                        sz = abs(val).bit_length()
                        cd, ln = ac[r << 4 | sz]
                        acc, n, r = (acc << ln | cd) << sz | (val if val >= 0 else val - 1) & (1 << sz) - 1, n + ln + sz, 0
                    if r:
                        cd, ln = ac[0]
                        acc, n = acc << ln | cd, n + ln
                    if n >= 32:
                        k = n & 7
                        out += (acc >> k).to_bytes(n >> 3, 'big')
                        acc, n = acc & (1 << k) - 1, k
    if ex is None:
        nb = -n & 7
        ex = (nb, (1 << nb) - 1, b'')
    nb, pv, extra = ex
    acc, n = acc << nb | pv, n + nb
    out += acc.to_bytes(n >> 3, 'big') + extra
    return out.replace(b'\xff', b'\xff\x00')
# END DECODE SIDE


def wv(v):
    o = bytearray()
    while v > 127:
        o.append(v & 127 | 128)
        v >>= 7
    o.append(v)
    return bytes(o)


def huff_lut(codes):
    """16-bit prefix -> (length << 8 | symbol), 0 for an invalid prefix."""
    t = [0] * 65536
    for sym, (cd, ln) in codes.items():
        a = cd << (16 - ln)
        for j in range(a, a + (1 << (16 - ln))):
            t[j] = ln << 8 | sym
    return t


def split_scan(j, p0):
    """From the first scan byte: ([(start, end)] of the intervals, the offset of the scan's end)."""
    iv, s, p = [], p0, p0
    while True:
        p = j.find(b'\xff', p)
        if p < 0 or p + 1 >= len(j):
            iv.append((s, len(j)))
            return iv, len(j)
        m = j[p + 1]
        if m == 0:
            p += 2
        elif 0xD0 <= m <= 0xD7:
            if m != 0xD0 + (len(iv) & 7):
                raise NotReproducible('restart marker out of sequence')
            iv.append((s, p))
            s = p = p + 2
        else:
            iv.append((s, p))
            return iv, p


def huff_decode(j):
    """j -> (head, tail, comps, blocks, exceptions)."""
    if j[:2] != b'\xff\xd8':
        raise NotReproducible('no SOI')
    p = 2
    while True:
        if p + 4 > len(j):
            raise NotReproducible('no SOS')
        while j[p] == 0xFF and j[p + 1] == 0xFF:
            p += 1
        if j[p] != 0xFF:
            raise NotReproducible('marker expected at %d' % p)
        m = j[p + 1]
        if 0xD0 <= m <= 0xD7 or m == 1:
            p += 2
            continue
        p += 2 + (j[p + 2] << 8 | j[p + 3])
        if m == 0xDA:
            break
    head = j[:p]
    comps, mcux, mcuy, dri, huff = parse_head(head)
    ivs, end = split_scan(j, p)
    tail = j[end:]
    nm = mcux * mcuy
    per = dri or nm
    if len(ivs) != -(-nm // per):
        raise NotReproducible('%d intervals, %d expected' % (len(ivs), -(-nm // per)))
    blocks = [[[0] * 64 for _ in range(c[2] * c[3])] for c in comps]
    luts = {k: huff_lut(v) for k, v in huff.items()}
    exc = {}
    for ii, (a, e) in enumerate(ivs):
        seg = j[a:e].replace(b'\xff\x00', b'\xff')
        bits = len(seg) * 8
        buf = seg + bytes(8)
        pos = 0
        pred = [0] * len(comps)
        for mi in range(ii * per, min(nm, ii * per + per)):
            my, mx = divmod(mi, mcux)
            for c, (h, v, bw, bh, td, ta, q) in enumerate(comps):
                dl, al = luts.get((0, td)), luts.get((1, ta))
                if dl is None or al is None:
                    raise NotReproducible('missing Huffman table')
                bl = blocks[c]
                for yy in range(v):
                    row = (my * v + yy) * bw + mx * h
                    for xx in range(h):
                        b = bl[row + xx]
                        w = int.from_bytes(buf[pos >> 3:(pos >> 3) + 5], 'big') >> (8 - (pos & 7)) & F32
                        t = dl[w >> 16]
                        if not t:
                            raise NotReproducible('bad DC code')
                        ln, sz = t >> 8, t & 255
                        d = w >> (32 - ln - sz) & (1 << sz) - 1 if sz else 0
                        if sz and d < 1 << (sz - 1):
                            d -= (1 << sz) - 1
                        pos += ln + sz
                        pred[c] += d
                        b[0] = pred[c]
                        k = 1
                        while k < 64:
                            w = int.from_bytes(buf[pos >> 3:(pos >> 3) + 5], 'big') >> (8 - (pos & 7)) & F32
                            t = al[w >> 16]
                            if not t:
                                raise NotReproducible('bad AC code')
                            ln, rs = t >> 8, t & 255
                            r, sz = rs >> 4, rs & 15
                            if sz == 0:
                                pos += ln
                                if r == 15:
                                    k += 16
                                    if k > 64:
                                        raise NotReproducible('run past the block')
                                    continue
                                if r:
                                    raise NotReproducible('EOB run in a sequential scan')
                                break
                            k += r
                            if k > 63:
                                raise NotReproducible('run past the block')
                            d = w >> (32 - ln - sz) & (1 << sz) - 1
                            if d < 1 << (sz - 1):
                                d -= (1 << sz) - 1
                            b[k] = d
                            pos += ln + sz
                            k += 1
                        if pos > bits:
                            raise NotReproducible('scan truncated')
        nb = -pos & 7
        pv = (seg[pos >> 3] & (1 << nb) - 1) if nb else 0
        extra = seg[(pos + nb) >> 3:]
        if nb and pv != (1 << nb) - 1 or extra:
            exc[ii] = (nb, pv, bytes(extra))
    return head, tail, comps, blocks, exc


def encode(j, check=True):
    """JPEG bytes -> blob; raises NotReproducible unless decode(blob) == j."""
    j = bytes(j)
    try:
        head, tail, comps, blocks, exc = huff_decode(j)
    except NotReproducible:
        raise
    except Exception as e:
        raise NotReproducible('parse: %r' % e)
    out = bytearray()
    st = [0, F32]

    def code(p, y):
        x1, x2 = st
        xm = x1 + (x2 - x1 >> 12) * p
        if y:
            x2 = xm
        else:
            x1 = xm + 1
        while (x1 ^ x2) >> 24 == 0:
            out.append(x2 >> 24)
            x1, x2 = x1 << 8 & F32, x2 << 8 & F32 | 255
        st[0], st[1] = x1, x2
        return 1 if y else 0

    try:
        model(comps, blocks, mixer(code))
    except NotReproducible:
        raise
    except Exception as e:
        raise NotReproducible('model: %r' % e)
    x1 = st[0]
    out.append((x1 >> 24) + (1 if x1 & 0xFFFFFF else 0))
    meta = wv(len(head)) + head + wv(len(tail)) + tail + wv(len(exc))
    for ii, (nb, pv, ex) in sorted(exc.items()):
        meta += wv(ii) + wv(nb) + wv(pv) + wv(len(ex)) + ex
    z = zlib.compress(meta, 9)
    flag = 1 if len(z) < len(meta) else 0
    if flag:
        meta = z
    blob = wv(len(j) << 1 | flag) + wv(len(meta)) + meta + bytes(out)
    if check:
        try:
            back = decode(blob)
        except Exception as e:
            raise NotReproducible('decode: %r' % e)
        if back != j:
            raise NotReproducible('round trip differs')
    return blob


def stats(j):
    """(scan bytes) of a JPEG, for the test table."""
    head, tail, comps, blocks, exc = huff_decode(j)
    return len(j) - len(head) - len(tail), exc
