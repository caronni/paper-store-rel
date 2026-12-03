"""Arm c1: dec_strong2.py (r3/arch) plus the record's C1 set (LEVERS-2026-10-21
"What makes strong2 better", archive-14-pages "Combination C1"), rebuilt from
the record's one-line definitions (the record's arm texts are not in the tree):
  OL   hashed orders 12, 16, 24 as table contexts H[9..11] (as dec_ol.py);
  SP   sparse table contexts H[12..14]: bytes 2-3 back (h >> 8 & 65535), bytes
       3-4 back (h >> 16 & 65535), bytes 1 and 3 back (h & 255 | h >> 8 & 65280);
  M2   a second match model on an order-16 hash: mt2 (2^24 x 4 B = 64 MiB) keyed
       by H[10] * E >> 40, a candidate taken only if its 16 bytes equal the
       current 16, its own length mr (cap 15) and pointer mq, its own adaptive
       input U[32 + mr * 2 + e2] (U, V 64 entries);
  APMM an APM AM by base match state (ml * 2 + e) x c0, 8,192 x 33 slots;
  APM2 an APM A2 by a 16-bit hash of order 2 x c0, 65,536 x 33 slots;
  AQC  the order-3 APM keyed with the partial byte:
       a2 = (((h & 16777215) << 8 | c0) * G >> 16 & 65535) * 33 + (dd >> 7).
Final p = (4 pm + 3 AP + 3 AQ + 3 AM + 3 A2) >> 4 (the record does not state
its weights).  17 mixer inputs (15 table slots + two match inputs): strides
10 -> 17, W 1,115,136 x 17 x 4 = 75,829,248 B.  The mixer's weight offset
65536 (1/4 per input at 10 inputs) becomes 655360 // 17 = 38550, so the
initial weight sum stays 2.5: with 65536 the set lost +0.87 % against OL alone
on the first 256 KiB.  CRH (counter cap) is not part of C1 and is left out."""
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
    mt, mt2 = memoryview(bytearray(D)).cast("I"), memoryview(bytearray(1 << 26)).cast("I")
    W = memoryview(bytearray(75829248)).cast("i")
    U, V, B = [32768] * 64, [0] * 64, [0] * 15
    R = [655360 // (j * 10 + 12) for j in range(31)]
    AP = [sq[min(4095, j % 33 * 128)] * 16 for j in range(33 * 65536)]
    AQ, AM, A2 = AP[:], AP[:8192 * 33], AP[:]
    b = bytearray(8 + n)
    x1, x2, x, kk, h, hh, P = 0, 0, 0, 0, 0, 0, Q >> 3
    wh, wp, mp, ml, pl, ls, mq, mr = 0, 0, 0, 0, 8, 8, 0, 0
    for i in range(8, len(b)):
        c, c0, h = b[i - 1], 1, (h << 8 | b[i - 1]) & 0xFFFFFFFFFFFFFF
        hh = (hh << 8 | c) % (1 << 192)
        if K >> c & 1:
            wh = (wh + c + 1) * 773 & F
        elif wh:
            wp, wh = wh, 0
        pl, ls = (ls, i) if c == 10 else (pl, ls)
        r = b[min(pl + i - ls, ls - 1)] << 8 | min(i - ls, 40)
        H = [0, 0, h & 65535, h & 16777215, h & F, wh, r, h, wh + wp * 31337 + 1,
             hh % (1 << 96) % P, hh % (1 << 128) % P, hh % P,
             h >> 8 & 65535, h >> 16 & 65535, h & 255 | h >> 8 & 65280]
        ml, mp = (ml + (ml < 15)) * (ml > 0), mp + 1
        o = h * G >> 50 - k & (D >> 2) - 1
        mp = mp if ml else mt[o]
        ml, mt[o] = ml or int(mp > 0), i
        mr, mq = (mr + (mr < 15)) * (mr > 0), mq + 1
        o = H[10] * E >> 40 & 16777215
        if not mr:
            mq = mt2[o]
            mr = int(mq > 16 and b[mq - 16:mq] == b[i - 16:i])
        mt2[o] = i
        for j in range(8):
            if j == 0 or j == 4:
                B[0], B[1] = D + c0 * 16, D + 512 + c * 512 + c0 * 16
                for q in range(2, 15):
                    z = ((H[q] * 16 + q) * 32 + c0) * E & Q
                    t, cz = z >> A << 4, z >> A - 16 & 65535
                    if T[t] != cz:
                        if T[t ^ 16] == cz:
                            t = t ^ 16
                        else:
                            if T[t + 1] & 15 > T[t ^ 17] & 15:
                                t = t ^ 16
                            T[t], T[t + 1:t + 16] = cz, Z
                    B[q] = t
                cn = 1
            X = [t + cn for t in B]
            e = b[mp] >> 7 - j & 1
            mi = ml * 2 + e
            e2 = b[mq] >> 7 - j & 1
            m2 = 32 + mr * 2 + e2
            S = [st[T[t] >> 6] for t in X] + [st[U[mi] >> 6], st[U[m2] >> 6]]
            w, u = (c0 + 256 * min(ml, 3)) * 17, (1024 + c * 256 + c0) * 17
            v = (66560 + ((h & 65535) * G >> 20 & 4095) * 256 + c0) * 17
            d = sum([(W[w + q] + W[u + q] + W[v + q] * 2 + 38550) * S[q]
                     for q in range(17)]) >> 18
            dd = max(-2047, min(2047, d)) + 2048
            pm, wa = sq[dd], dd & 127
            a = (c * 256 + c0) * 33 + (dd >> 7)
            a2 = (((h & 16777215) << 8 | c0) * G >> 16 & 65535) * 33 + (dd >> 7)
            a3 = (mi * 256 + c0) * 33 + (dd >> 7)
            a4 = (((h & 65535) << 8 | c0) * G >> 16 & 65535) * 33 + (dd >> 7)
            p = 4 * pm
            p += 3 * (AP[a] * (128 - wa) + AP[a + 1] * wa >> 11)
            p += 3 * (AQ[a2] * (128 - wa) + AQ[a2 + 1] * wa >> 11)
            p += 3 * (AM[a3] * (128 - wa) + AM[a3 + 1] * wa >> 11)
            p = max(1, min(4095, p + 3 * (A2[a4] * (128 - wa) + A2[a4 + 1] * wa >> 11) >> 4))
            # CODER
            while (x1 ^ x2) >> 24 == 0:
                x1, x2 = x1 << 8 & F, x2 << 8 & F | 255
                x, kk = x << 8 & F | s[kk], kk + 1
            xm = x1 + (x2 - x1 >> 12) * p
            x1, x2, y = (x1, xm, 1) if x <= xm else (xm + 1, x2, 0)
            # /CODER
            a, a2, a3, a4 = a + (wa >> 6), a2 + (wa >> 6), a3 + (wa >> 6), a4 + (wa >> 6)
            AP[a] += (y << 16) - AP[a] >> 6
            AQ[a2] += (y << 16) - AQ[a2] >> 6
            AM[a3] += (y << 16) - AM[a3] >> 6
            A2[a4] += (y << 16) - A2[a4] >> 6
            for t in X:
                pt, nt = T[t] >> 4, T[t] & 15
                pt += ((y << 12) - pt) * R[nt] >> 16
                T[t] = pt << 4 | nt + (nt < 15)
            for m in mi, m2:
                U[m] += ((y << 16) - U[m]) * R[V[m]] >> 16
                V[m] += V[m] < 30
            g = (y << 12) - pm
            for q in range(17):
                dq = S[q] * g >> 11
                W[w + q] += dq
                W[u + q] += dq
                W[v + q] += dq
            c0, cn = c0 + c0 + y, cn + cn + y
            ml, mr = ml * (e == y), mr * (e2 == y)
        b[i] = c0 & 255
    return bytes(b[8:])
# END DECODER
