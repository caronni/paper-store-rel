"""Arm bithist (bithist-2): strong2 (r3/arch/dec_strong2.py) plus a bit-history
component on two contexts, order 3 (H[3]) and the word (H[5]).
Each T slot of the table is widened by a parallel byte Y[t] (Y = bytearray(D),
256 MB at k = 28): the last 8 bits seen in that slot, Y[t] = Y[t] * 2 + y & 255,
zeroed with the slot when its bucket is replaced.  For each of the two contexts
a StateMap M (2 x 4096 16-bit probabilities, init 1/2) indexed by
Y[t] << 4 | count(t) (the slot's 4-bit count, so short histories are told
apart) gives one more stretched input: 12 mixer inputs, strides 12, W 53.5 MB.
StateMap update: M[t] += ((y << 16) - M[t]) * R[N[t]] >> 16 with N[t] counting to 30 (the U/V rule).
The base's direct predictions are unchanged.  Not lpaq1's nex state table."""
# BEGIN DECODER
def unz(z):
    n, s = int.from_bytes(z[:4], 'big'), z[4:] + bytes(8)
    F, Q, q, k = 4294967295, 18446744073709551615, 1460000, 28
    sq, st, K = [0] * 4096, [0] * 1024, 0x7fffffe87fffffe03ff000000000000
    for x in range(4096):
        sq[x] = q >> 20
        q += q * ((4096 << 20) - q) >> 40
        st[sq[x] >> 2] = x - 2048
    D, A, G, E = 1 << k, 68 - k, 0x9E3779B1, 0x9E3779B97F4A7C15
    T = memoryview(bytearray(b"\x80" * (2 * D + 263168))).cast("H")
    Z = memoryview(bytearray(b"\x80" * 30)).cast("H")
    mt, Y = memoryview(bytearray(D)).cast("I"), bytearray(D)
    W = memoryview(bytearray(53526528)).cast("i")
    U, V, B = [32768] * 32, [0] * 32, [0] * 9
    M, N = [32768] * 8192, [0] * 8192
    R = [655360 // (j * 10 + 12) for j in range(31)]
    AP = [sq[min(4095, j % 33 * 128)] * 16 for j in range(33 * 65536)]
    AQ = AP[:]
    b = bytearray(8 + n)
    x1, x2, x, kk, h = 0, 0, 0, 0, 0
    wh, wp, mp, ml, pl, ls = 0, 0, 0, 0, 8, 8
    for i in range(8, len(b)):
        c, c0, h = b[i - 1], 1, (h << 8 | b[i - 1]) & 0xFFFFFFFFFFFFFF
        if K >> c & 1:
            wh = (wh + c + 1) * 773 & F
        elif wh:
            wp, wh = wh, 0
        pl, ls = (ls, i) if c == 10 else (pl, ls)
        r = b[min(pl + i - ls, ls - 1)] << 8 | min(i - ls, 40)
        H = [0, 0, h & 65535, h & 16777215, h & F, wh, r, h, wh + wp * 31337 + 1]
        ml, mp = (ml + (ml < 15)) * (ml > 0), mp + 1
        o = h * G >> 50 - k & (D >> 2) - 1
        mp = mp if ml else mt[o]
        ml, mt[o] = ml or int(mp > 0), i
        for j in range(8):
            if j == 0 or j == 4:
                B[0], B[1] = D + c0 * 16, D + 512 + c * 512 + c0 * 16
                for q in range(2, 9):
                    z = ((H[q] * 16 + q) * 32 + c0) * E & Q
                    t, cz = z >> A << 4, z >> A - 16 & 65535
                    if T[t] != cz:
                        if T[t ^ 16] == cz:
                            t = t ^ 16
                        else:
                            if T[t + 1] & 15 > T[t ^ 17] & 15:
                                t = t ^ 16
                            T[t], T[t + 1:t + 16], Y[t + 1:t + 16] = cz, Z, bytes(15)
                    B[q] = t
                cn = 1
            X = [t + cn for t in B]
            m = [Y[X[3]] << 4 | T[X[3]] & 15, 4096 + (Y[X[5]] << 4 | T[X[5]] & 15)]
            e = b[mp] >> 7 - j & 1
            mi = ml * 2 + e
            S = [st[T[t] >> 6] for t in X] + [st[U[mi] >> 6]] + [st[M[t] >> 6] for t in m]
            w, u = (c0 + 256 * min(ml, 3)) * 12, (1024 + c * 256 + c0) * 12
            v = (66560 + ((h & 65535) * G >> 20 & 4095) * 256 + c0) * 12
            d = sum([(W[w + q] + W[u + q] + W[v + q] * 2 + 65536) * S[q]
                     for q in range(12)]) >> 18
            dd = max(-2047, min(2047, d)) + 2048
            pm, wa = sq[dd], dd & 127
            a = (c * 256 + c0) * 33 + (dd >> 7)
            a2 = ((h & 16777215) * G >> 16 & 65535) * 33 + (dd >> 7)
            p = 2 * pm + 3 * (AP[a] * (128 - wa) + AP[a + 1] * wa >> 11)
            p = max(1, min(4095, p + 3 * (AQ[a2] * (128 - wa) + AQ[a2 + 1] * wa >> 11) >> 3))
            # CODER
            while (x1 ^ x2) >> 24 == 0:
                x1, x2 = x1 << 8 & F, x2 << 8 & F | 255
                x, kk = x << 8 & F | s[kk], kk + 1
            xm = x1 + (x2 - x1 >> 12) * p
            x1, x2, y = (x1, xm, 1) if x <= xm else (xm + 1, x2, 0)
            # /CODER
            a, a2 = a + (wa >> 6), a2 + (wa >> 6)
            AP[a] += (y << 16) - AP[a] >> 6
            AQ[a2] += (y << 16) - AQ[a2] >> 6
            for t in X:
                pt, nt = T[t] >> 4, T[t] & 15
                pt += ((y << 12) - pt) * R[nt] >> 16
                T[t] = pt << 4 | nt + (nt < 15)
            U[mi] += ((y << 16) - U[mi]) * R[V[mi]] >> 16
            V[mi] += V[mi] < 30
            for t in m:
                M[t] += ((y << 16) - M[t]) * R[N[t]] >> 16
                N[t] += N[t] < 30
            for q in (3, 5):
                Y[X[q]] = Y[X[q]] * 2 + y & 255
            g = (y << 12) - pm
            for q in range(12):
                dq = S[q] * g >> 11
                W[w + q] += dq
                W[u + q] += dq
                W[v + q] += dq
            c0, cn = c0 + c0 + y, cn + cn + y
            ml = ml * (e == y)
        b[i] = c0 & 255
    return bytes(b[8:])
# END DECODER
