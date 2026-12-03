"""Round 2 arm r2-apm-nb24u2 on dec_union-1.py: 24 APM buckets instead of 33: ix = dd * 23, bucket ix >> 12, weight wa = ix & 4095 (interpolated, >> 16), both neighbouring buckets updated, each by its interpolation weight (rate 1/64 split as (4096 - wa)/4096 and wa/4096); tables 24 x 65536 (AM 24 x 8192), bucket j initialised to sq[j * 4096 // 23] * 16.
Everything else is union-1, whose docstring follows.

Greedy union step 1 on strong2: dec_combo-token.py (indent-4, linestart-4,
bracket-4, strflag-4, shape-3, indirect-2, bithist-2, mixsel-3, column2-4,
token) plus arm ol-c1 (dec_c1.py): hashed orders 12, 16, 24 over a 192-bit
history hh as H[18..20]; sparse contexts H[21..23] (bytes 2-3 back, 3-4 back,
1 and 3 back); a second match model mt2 (2^24 x 4 B) keyed by the order-16
hash H[19], verified on 16 bytes, its own input U[32 + mr * 2 + e2] (U, V 64
entries); APMs AM (match state x c0) and A2 (order-2 hash x c0), AQ keyed with
the partial byte; p = (4 pm + 3 AP + 3 AQ + 3 AM + 3 A2) >> 4.  28 mixer
inputs (24 tables, two match inputs, two bit-history StateMaps), strides * 28,
W 2,163,712 x 28 x 4 = 242335744 B; mixer weight offset 655360 // 28 = 23405
(initial weight sum 2.5, as dec_c1.py; with 65536 the first 64 KiB went to
11,368 B against 10,254 B).
HEAD, BUF, RET and the CODER block are those of the base."""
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
    mt, Y, mt2 = memoryview(bytearray(D)).cast("I"), bytearray(D), memoryview(bytearray(1 << 26)).cast("I")
    W = memoryview(bytearray(242335744)).cast("i")
    U, V, B, kb, I, J = [32768] * 64, [0] * 64, [0] * 24, [], [0] * 65536, [0] * 1048576
    M, N, kw = [32768] * 8192, [0] * 8192, {}
    for j, y in enumerate(b"False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield match case".split(), 4):
        t = 0
        for c in y:
            t = (t + c + 1) * 773 & F
        kw[t] = j
    R = [655360 // (j * 10 + 12) for j in range(31)]
    AP = [sq[min(4095, j % 24 * 4096 // 23)] * 16 for j in range(24 * 65536)]
    AQ, AM, A2 = AP[:], AP[:8192 * 24], AP[:]
    b = bytearray(8 + n)
    x1, x2, x, kk, h, hh, P = 0, 0, 0, 0, 0, 0, Q >> 3
    wh, wp, mp, ml, pl, ls, fw, fz, sh = 0, 0, 0, 0, 8, 8, 0, 0, 0
    nd, pn, cl, f, lc = 0, 0, 0, 1, 0
    sf, ke, qd, tk, tw, mq, mr = 0, 0, 0, 0, 0, 0, 0
    for i in range(8, len(b)):
        I[h & 65535] = (I[h & 65535] << 8 | b[i - 1]) & 65535
        o3 = (h & 16777215) * G >> 24 & 1048575
        J[o3] = (J[o3] << 8 | b[i - 1]) & 65535
        c, c0, h = b[i - 1], 1, (h << 8 | b[i - 1]) & 0xFFFFFFFFFFFFFF
        hh = (hh << 8 | c) % (1 << 192)
        if K >> c & 1:
            tw = tw if wh else 1 + (47 < c < 58)
            wh = (wh + c + 1) * 773 & F
        else:
            if wh:
                tk, wp, wh = tk << 8 | kw.get(wh, tw), wh, 0
            if c > 32 or c == 10:
                tk = tk << 8 | (3 if c == 10 else 128 | c)
            tk &= 16777215
        pl, ls = (ls, i) if c == 10 else (pl, ls)
        if c == 10:
            pn, cl = (nd, lc == 58) if lc else (pn, cl)
            nd, f, lc = 0, 1, 0
        elif c != 32:
            f, lc = 0, c
        else:
            nd += f
        if sf == 4:
            sf = 0 if c == 10 else 4
        elif sf:
            if ke:
                ke = 0
            elif c == 92:
                ke = 1
            elif sf < 3 and c == 10 or c == qd and (sf < 3 or b[i - 2] == b[i - 3] == c):
                sf = 0
        elif c == 35:
            sf = 4
        elif c == 34 or c == 39:
            sf, qd = 3 if b[i - 2] == b[i - 3] == c else 1 + (c == 34), c
        sy = min(nd, 15) << 8 | min(pn, 15) << 4 | cl << 3 | f << 2 | (sf > 0) + (sf > 3)
        fw, fz = (0, 0) if c == 10 else (wh, 0) if wh and not fz else (fw, fz or fw > 0)
        if c in b'([{':
            kb = kb[-14:] + [c]
        elif kb and c == kb[-1] + 1 + (kb[-1] > 40):
            kb.pop()
        sh = (sh << 8 | (97 if 96 < c | 32 < 123 else 48 if 47 < c < 58 else c)) & 0xffffffffffffff
        y3 = (c << 8 | b[min(pl + i - ls, ls - 1)]) << 8 | b[min(pl + i - ls + 1, ls - 1)]
        r = b[min(pl + i - ls, ls - 1)] << 8 | min(i - ls, 40)
        H = [0, 0, h & 65535, h & 16777215, h & F, wh, r, h, wh + wp * 31337 + 1,
             (min(nd, 63) << 8 | min(pn, 63) << 2 | cl << 1 | f) << 8 | c,
             fw << 16 | h & 65535,
             ((([0, 0] + kb)[-2] << 8 | kb[-1]) << 4 | len(kb) if kb else 0) << 8 | c,
             (h & 65535) << 3 | sf,
             sh,
             I[h & 65535] << 8 | c,
             J[(h & 16777215) * G >> 24 & 1048575] << 16 | I[h & 65535],
             y3,
             tk * 31337 + wh,
             hh % (1 << 96) % P, hh % (1 << 128) % P, hh % P,
             h >> 8 & 65535, h >> 16 & 65535, h & 255 | h >> 8 & 65280]
        ml, mp = (ml + (ml < 15)) * (ml > 0), mp + 1
        o = h * G >> 50 - k & (D >> 2) - 1
        mp = mp if ml else mt[o]
        ml, mt[o] = ml or int(mp > 0), i
        mr, mq = (mr + (mr < 15)) * (mr > 0), mq + 1
        o = H[19] * E >> 40 & 16777215
        if not mr:
            mq = mt2[o]
            mr = int(mq > 16 and b[mq - 16:mq] == b[i - 16:i])
        mt2[o] = i
        for j in range(8):
            if j == 0 or j == 4:
                B[0], B[1] = D + c0 * 16, D + 512 + c * 512 + c0 * 16
                for q in range(2, 24):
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
            e2 = b[mq] >> 7 - j & 1
            m2 = 32 + mr * 2 + e2
            S = [st[T[t] >> 6] for t in X] + [st[U[mi] >> 6], st[U[m2] >> 6]] + [st[M[t] >> 6] for t in m]
            w, u = (c0 + 256 * min(ml, 3)) * 28, (1024 + c * 256 + c0) * 28
            v = (66560 + ((h & 65535) * G >> 20 & 4095) * 256 + c0) * 28
            vy = (1115136 + sy * 256 + c0) * 28
            d = sum([(W[w + q] + W[u + q] + W[v + q] * 2 + W[vy + q] + 23405) * S[q]
                     for q in range(28)]) >> 18
            dd = max(-2047, min(2047, d)) + 2048
            pm, ix = sq[dd], dd * 23
            wa = ix & 4095
            a = (c * 256 + c0) * 24 + (ix >> 12)
            a2 = (((h & 16777215) << 8 | c0) * G >> 16 & 65535) * 24 + (ix >> 12)
            a3 = (mi * 256 + c0) * 24 + (ix >> 12)
            a4 = (((h & 65535) << 8 | c0) * G >> 16 & 65535) * 24 + (ix >> 12)
            p = 4 * pm
            p += 3 * (AP[a] * (4096 - wa) + AP[a + 1] * wa >> 16)
            p += 3 * (AQ[a2] * (4096 - wa) + AQ[a2 + 1] * wa >> 16)
            p += 3 * (AM[a3] * (4096 - wa) + AM[a3 + 1] * wa >> 16)
            p = max(1, min(4095, p + 3 * (A2[a4] * (4096 - wa) + A2[a4 + 1] * wa >> 16) >> 4))
            # CODER
            while (x1 ^ x2) >> 24 == 0:
                x1, x2 = x1 << 8 & F, x2 << 8 & F | 255
                x, kk = x << 8 & F | s[kk], kk + 1
            xm = x1 + (x2 - x1 >> 12) * p
            x1, x2, y = (x1, xm, 1) if x <= xm else (xm + 1, x2, 0)
            # /CODER
            AP[a] += ((y << 16) - AP[a]) * (4096 - wa) >> 18
            AP[a + 1] += ((y << 16) - AP[a + 1]) * wa >> 18
            AQ[a2] += ((y << 16) - AQ[a2]) * (4096 - wa) >> 18
            AQ[a2 + 1] += ((y << 16) - AQ[a2 + 1]) * wa >> 18
            AM[a3] += ((y << 16) - AM[a3]) * (4096 - wa) >> 18
            AM[a3 + 1] += ((y << 16) - AM[a3 + 1]) * wa >> 18
            A2[a4] += ((y << 16) - A2[a4]) * (4096 - wa) >> 18
            A2[a4 + 1] += ((y << 16) - A2[a4 + 1]) * wa >> 18
            for t in X:
                pt, nt = T[t] >> 4, T[t] & 15
                pt += ((y << 12) - pt) * R[nt] >> 16
                T[t] = pt << 4 | nt + (nt < 15)
            for t in mi, m2:
                U[t] += ((y << 16) - U[t]) * R[V[t]] >> 16
                V[t] += V[t] < 30
            for t in m:
                M[t] += ((y << 16) - M[t]) * R[N[t]] >> 16
                N[t] += N[t] < 30
            for q in (3, 5):
                Y[X[q]] = Y[X[q]] * 2 + y & 255
            g = (y << 12) - pm
            for q in range(28):
                dq = S[q] * g >> 11
                W[w + q] += dq
                W[u + q] += dq
                W[v + q] += dq
                W[vy + q] += dq
            c0, cn = c0 + c0 + y, cn + cn + y
            ml, mr = ml * (e == y), mr * (e2 == y)
        b[i] = c0 & 255
    return bytes(b[8:])
# END DECODER
