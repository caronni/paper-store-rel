"""dec_e.py -- stage 5's context-mixing decoder, the block e.py carries as text.

The DECODER block of bootstrap/stage4/d_decoder.py (union-7p) generalised to
unz(z, L, cfg): L is the primer (bytes, b'' for a cold chunk; the py chunks
prime on the stage-4 tree's .py files), cfg an int selecting the variant:

  cfg 0  python: union-7p as stage 4 measured it (the string-flag fold
         fs = sf << 40 on orders 2-4, keyword/token contexts, bracket stack).
         Codes byte for byte as stage 4's decoder (cm/check0.py).
  cfg 1  prose (md, other text): the fold off; '`' opens a string in place
         of "'" (so ``` fences are triple strings, an apostrophe is not a
         string; the state still selects the mixer's syntax row); H[21]
         (token x bracket) is the sparse context bytes i-2..i-4.
  cfg 2  JSON/JSONL: the fold kept; brackets counted outside strings only;
         a key is the last string before ':' at its depth; a region starts
         after each ':', ',', '[' or '{' outside a string; kh hashes (key,
         opener, depth), vp is the position inside the region and pb the
         byte at vp of the last region under the same kh (Vk: kh & 65535 ->
         its start). H[16] = (kh, vp), H[21] = (kh, vp, pb), H[11] (bracket)
         = (kh, pb, the byte after pb, c), H[20] (column) = (kh, c, b[i-2]).

The four seam lines (the markers, '# CODER', '# /CODER') are the block's
only comment lines; bootstrap/stage5/cm/derive5.py derives the encoder from
the block's text (HEAD, BUF, RET, CODER). The arms that led here and their
numbers: cm/RESULTS.md (the lab copies dec_e_v1..v4 under
bootstrap/build/stage5/cm/ carried the arms as cfg bits).
"""
# BEGIN DECODER
def unz(z, L, cfg):
    n, s = int.from_bytes(z[:4]), z[4:] + bytes(8)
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
    W = memoryview(bytearray(225026048)).cast("i")
    U, V, B, kb, I, J = [32768] * 64, [0] * 64, [0] * 22, [], [0] * 65536, [0] * 1048576
    M, N, kw, kd, Vk = [32768] * 8192, [0] * 8192, {}, [0] * 16, [0] * 65536
    for j, y in enumerate(b"False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield match case".split(), 4):
        t = 0
        for c in y:
            t = (t + c + 1) * 773 & F
        kw[t] = j
    R = [655360 // (j * 15 + 12) for j in range(61)]
    AP = [sq[min(4095, j % 33 * 128)] * 16 for j in range(33 * 65536)]
    AQ, AM, A2 = AP[:], AP[:8192 * 33], AP[:]
    b = bytearray(8) + L + bytearray(n)
    x1, x2, x, kk, h, hh, P = 0, 0, 0, 0, 0, 0, Q >> 3
    wh, wp, mp, ml, pl, ls, fw, fz, sh = 0, 0, 0, 0, 8, 8, 0, 0, 0
    nd, pn, cl, f, lc, sk, kh, vs, ps = 0, 0, 0, 1, 0, 0, 0, 8, 0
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
        elif c == 34 or c == (96 if cfg == 1 else 39):
            sf, qd = 3 if b[i - 2] == b[i - 3] == c else 1 + (c == 34), c
        sy = min(nd, 15) << 8 | min(len(kb), 15) << 4 | cl << 3 | f << 2 | (sf > 0) + (sf > 3)
        fw, fz = (0, 0) if c == 10 else (wh, 0) if wh and not fz else (fw, fz or fw > 0)
        if cfg == 2 and sf:
            sk = (sk + c + 1) * 773 & F if c != 34 else 0
        elif c in b'([{':
            kb = kb[-14:] + [c]
        elif kb and c == kb[-1] + 1 + (kb[-1] > 40):
            kb.pop()
        if cfg == 2 and not sf and c in b':,[{':
            if c == 58:
                kd[len(kb)] = sk
            elif c != 44:
                kd[len(kb)] = kd[len(kb) - 1]
            kh = (kd[len(kb)] * 773 + c * 31 + len(kb)) * G & F
            vs, ps, Vk[kh & 65535] = i, Vk[kh & 65535], i
        sh = (sh << 8 | (97 if 96 < c | 32 < 123 else 48 if 47 < c < 58 else c)) % (1 << 80)
        y3 = (c << 8 | b[min(pl + i - ls, ls - 1)]) << 8 | b[min(pl + i - ls + 1, ls - 1)]
        r = b[min(pl + i - ls, ls - 1)] << 8 | min(i - ls, 40)
        fs = sf << 40 if cfg != 1 else 0
        H = [0, 0, h & 65535 | fs, h & 16777215 | fs, h & F | fs, wh, r, h, wh + wp * 31337 + 1,
             (min(nd, 63) << 8 | min(pn, 63) << 2 | cl << 1 | f) << 8 | c,
             fw << 16 | h & 65535,
             ((([0, 0] + kb)[-2] << 8 | kb[-1]) << 4 | len(kb) if kb else 0) << 8 | c,
             sh % P,
             I[h & 65535] << 8 | c,
             J[(h & 16777215) * G >> 24 & 1048575] << 16 | I[h & 65535],
             y3,
             tk * 31337 + wh,
             hh % (1 << 96) % P, hh % (1 << 128) % P, hh % P,
             min(i - ls, 63) << 8 | c, (tk << 4 | len(kb)) * 31337 + wh]
        if cfg == 1:
            H[21] = h >> 8 & 16777215
        elif cfg == 2:
            vp, pb = min(i - vs, 255), b[min(ps + i - vs, vs - 1)]
            H[11] = ((kh << 8 | pb) << 8 | b[min(ps + i - vs + 1, vs - 1)]) << 8 | c
            H[16], H[20], H[21] = kh << 8 | vp, (kh << 8 | c) << 8 | b[i - 2], (kh << 8 | vp) << 8 | pb
        ml, mp = (ml + (ml < 15)) * (ml > 0), mp + 1
        o = (h & 65535) * E >> 38 & (D >> 2) - 1
        mp = mp if ml else mt[o]
        ml, mt[o] = ml or int(mp > 0), i
        mr, mq = (mr + (mr < 15)) * (mr > 0), mq + 1
        o = H[18] * E >> 40 & 16777215
        if not mr:
            mq = mt2[o]
            mr = int(mq > 16 and b[mq - 16:mq] == b[i - 16:i])
        mt2[o] = i
        for j in range(8):
            if j == 0 or j == 4:
                B[0], B[1] = D + c0 * 16, D + 512 + c * 512 + c0 * 16
                for q in range(2, 22):
                    z = ((H[q] * 16 + q) * 32 + c0) * E & Q
                    t, cz = z >> A << 4, z >> A - 16 & 65535
                    if T[t] != cz:
                        for g in (t ^ 16, t ^ 32, t ^ 48):
                            if T[g] == cz:
                                t = g
                                break
                        else:
                            t = min((t, t ^ 16, t ^ 32, t ^ 48), key=lambda g: T[g + 1] & 15)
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
            w, u = (c0 + 256 * min(ml, 3)) * 26, (1024 + c * 256 + c0) * 26
            v = (66560 + ((h & 65535) * G >> 20 & 4095) * 256 + c0) * 26
            vy = (1115136 + sy * 256 + c0) * 26
            d = sum([(W[w + q] + W[u + q] + W[v + q] * 2 + W[vy + q] + 25206) * S[q]
                     for q in range(26)]) >> 18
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
            if i < 8 + len(L):
                y = b[i] >> 7 - j & 1
            else:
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
            for t in mi, m2:
                U[t] += ((y << 16) - U[t]) * R[V[t]] >> 16
                V[t] += V[t] < 60
            for t in m:
                M[t] += ((y << 16) - M[t]) * R[N[t]] >> 16
                N[t] += N[t] < 60
            for q in (3, 5):
                n0, n1 = Y[X[q]] >> 5, Y[X[q]] >> 2 & 7
                if y:
                    n0, n1 = n0 if n0 < 3 else n0 + 2 >> 1, n1 + (n1 < 7)
                else:
                    n0, n1 = n0 + (n0 < 7), n1 if n1 < 3 else n1 + 2 >> 1
                Y[X[q]] = n0 << 5 | n1 << 2 | Y[X[q]] * 2 + y & 3
            g = (y << 12) - pm
            for q in range(26):
                dq = S[q] * g >> 11
                W[w + q] += dq
                W[u + q] += dq
                W[v + q] += dq
                W[vy + q] += dq
            c0, cn = c0 + c0 + y, cn + cn + y
            ml, mr = ml * (e == y), mr * (e2 == y)
        b[i] = c0 & 255
    return bytes(b[8 + len(L):])
# END DECODER
