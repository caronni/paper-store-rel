"""probe2.py SCAN PITCH LABEL: first-tile schemes measured on the hard-read
blocks of one scan (2026-11-08/09; the lab copy, paths relative to the
worktree).  Run: `env/bin/python bootstrap/stage3/lab/first_tile/probe2.py
SCAN.pgm 2.709 vec`.  Loads bootstrap/stage3/c_readable.py as probe.py does,
locks at the first seed that gives a lattice, and at each of place_page's
nine block offsets reads the 192 x 192 block as first_tile does.  Then,
with the true tiles known from a numpy oracle, scores every scheme on the
same read, and times a pure-Python prototype of each as c.py would run it:

  A  today: 5 pads and 18 counter bits read exact, <= 13 of 100 wrong;
  B  the low 11 counter bits only (the volume has 1,680 tiles);
  C  Chase: the m least confident of the 23 info bits enumerated;
  D  nine readings: the 3 x 3 same-phase tiles of the block, pads as a vote
     over 45 bits, each tile's counter reading un-offset as a hypothesis,
     verified over the nine tiles' sites;
  E  true BCH decoding (t = 13) at the nine tiles after the same pad vote;
  Es true BCH decoding inside today's scan: the exact-pad filter kept, the
     candidates ordered by their seven high counter bits (zero below 2,048
     tiles), decoded in that order, the first word with zero pads taken;
  Et the same with one wrong pad allowed, the pad misses leading the order;
  E4 the ceiling of a 192-cell block: any of its four complete same-phase
     tiles with 13 or fewer sites wrong (not a scheme, the truth only).
Each block is read four or five times: at the page lattice as c.py reads
it (page), with the origin moved by Scan.phase at the block's centre
(shift), and refitted over three rings of Scan.phase around the centre
(block: track's gates, block2: contrast 1.1 and misses to 0.45 cell,
block3: block2 with track's final outlier drop).  A scheme's 'ok' is the
truth (a tile the scheme would accept exists in the read); 'prototypes'
is what the pure-Python prototype found, timed.
"""
import random
import sys
import time
import types
from pathlib import Path

import numpy as np

ROOT = str(Path(__file__).resolve().parents[4])          # the worktree root
C_READABLE = ROOT + '/bootstrap/stage3/c_readable.py'
BLOCKS = ((-96, -96), (-300, -96), (108, -96), (-96, -300), (-96, 108),
          (-500, -96), (308, -96), (-96, -500), (-96, 308))
SEEDS = ((0.5, 0.5), (0.35, 0.5), (0.65, 0.5), (0.5, 0.3), (0.5, 0.7),
         (0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3))


def load_ns():
    """c_readable.py's namespace: the module run without its trailing main()
    (the interactive loop, the one place the inherited d() is used)."""
    src = open(C_READABLE, 'rb').read()
    src = src[:src.rindex(b'\nmain()')] + b'\n'
    m = types.ModuleType('c_probe')
    m.__file__ = C_READABLE
    exec(compile(src, C_READABLE, 'exec'), m.__dict__)
    return m


# The names the prototypes use, bound from c_readable's namespace in main().
ROT = SITES = WORD_SCRAMBLE = printed_word = WORD_T = TILES_X = TILES_Y = TILES_PER_PAGE = None


# ------------------------------------------------------------ the shared read
def hard_read(sc, lat, ci, cj, N=192):
    """first_tile's first half: the block's box sums, the threshold and the
    hard bits (2 = off the image)."""
    vals = [[sc.at(lat, ci + i, cj + j) for j in range(N)] for i in range(N)]
    seen = sorted(v for row in vals for v in row if v is not None)
    if len(seen) < N * N // 2:
        return None
    thr = (seen[len(seen) // 10] + seen[len(seen) * 9 // 10]) / 2
    g = [[2 if v is None else v < thr for v in row] for row in vals]
    return vals, thr, g


def sites_of(k):
    (m00, m01), (m10, m11), (t0, t1) = ROT[k]
    return [(t0 + m00 * u + m01 * v, t1 + m10 * u + m11 * v) for u, v in SITES]


# ------------------------------------------------------- A  today's search
def search_today(g):
    best = None
    for k in range(4):
        off = sites_of(k)
        pads = [(off[i], WORD_SCRAMBLE[i]) for i in range(95, 100)]
        for R in range(128):
            for C in range(128):
                if any(g[R + y][C + x] != s for (y, x), s in pads):
                    continue
                counter = 0
                for i in range(77, 95):
                    y, x = off[i]
                    counter = counter << 1 | (g[R + y][C + x] ^ WORD_SCRAMBLE[i]) & 1
                word = printed_word(counter)
                err = sum(g[R + y][C + x] != w for (y, x), w in zip(off, word))
                if err <= WORD_T and (best is None or err < best[0]):
                    best = (err, k, R, C, counter)
    return best


# ------------------------------------------------ B  the low 11 counter bits
def search_low11(g):
    best = None
    for k in range(4):
        off = sites_of(k)
        pads = [(off[i], WORD_SCRAMBLE[i]) for i in range(95, 100)]
        for R in range(128):
            for C in range(128):
                if any(g[R + y][C + x] != s for (y, x), s in pads):
                    continue
                counter = 0
                for i in range(84, 95):                       # bits 77..83 are zero below 2,048 tiles
                    y, x = off[i]
                    counter = counter << 1 | (g[R + y][C + x] ^ WORD_SCRAMBLE[i]) & 1
                word = printed_word(counter)
                err = sum(g[R + y][C + x] != w for (y, x), w in zip(off, word))
                if err <= WORD_T and (best is None or err < best[0]):
                    best = (err, k, R, C, counter)
    return best


# ----------------------------------------------------------- C  Chase on m
def search_chase(g, vals, thr, m):
    """The m least confident of the 23 info bits are tried both ways; a
    confident pad that reads wrong still refuses the position."""
    best = None
    for k in range(4):
        off = sites_of(k)
        info = off[77:]
        for R in range(128):
            for C in range(128):
                s = [vals[R + y][C + x] for y, x in info]
                if None in s:
                    continue
                bits = [(v < thr) ^ WORD_SCRAMBLE[77 + i] for i, v in enumerate(s)]
                loose = sorted(range(23), key=lambda i: abs(s[i] - thr))[:m]
                if any(bits[i] for i in range(18, 23) if i not in loose):
                    continue
                for var in range(1 << m):
                    b = bits[:]
                    for t, i in enumerate(loose):
                        b[i] = var >> t & 1
                    if any(b[18:]):
                        continue
                    counter = sum(b[i] << 17 - i for i in range(18))
                    word = printed_word(counter)
                    err = sum(g[R + y][C + x] != w for (y, x), w in zip(off, word))
                    if err <= WORD_T and (best is None or err < best[0]):
                        best = (err, k, R, C, counter)
    return best


# ------------------------------------------------------- D  nine readings
def square_delta(k, a, b):
    """The counter of the tile one block square (a, b) over from a tile,
    minus that tile's: 24 a page row, 1 a column, through the rotation."""
    (m00, m01), (m10, m11), _ = ROT[k]
    return 24 * (m00 * a + m10 * b) + (m01 * a + m11 * b)


def on_page(c, k, a, b):
    """Whether the tile one square (a, b) over from tile c is on c's page."""
    (m00, m01), (m10, m11), _ = ROT[k]
    row, col = divmod(c % TILES_PER_PAGE, TILES_X)
    return 0 <= row + m00 * a + m10 * b < TILES_Y and 0 <= col + m01 * a + m11 * b < TILES_X


def search_nine(g, pad_floor=33, gate=0.25):
    best = None
    for k in range(4):
        off = sites_of(k)
        sq = [(a, b) for a in range(3) for b in range(3)]
        dl = {ab: square_delta(k, *ab) for ab in sq}
        for R in range(64):
            for C in range(64):
                pads = sum(g[R + 64 * a + y][C + 64 * b + x] == WORD_SCRAMBLE[i]
                           for a, b in sq for i in range(95, 100) for y, x in [off[i]])
                if pads < pad_floor:
                    continue
                hyps = set()
                for a, b in sq:
                    c = 0
                    for i in range(77, 95):
                        y, x = off[i]
                        c = c << 1 | (g[R + 64 * a + y][C + 64 * b + x] ^ WORD_SCRAMBLE[i]) & 1
                    hyps.add(c - dl[a, b])
                for c in hyps:
                    if c < 0:
                        continue
                    err = n = 0
                    for a, b in sq:
                        if not on_page(c, k, a, b):
                            continue
                        word = printed_word(c + dl[a, b])
                        err += sum(g[R + 64 * a + y][C + 64 * b + x] != w for (y, x), w in zip(off, word))
                        n += 100
                    if n >= 200 and err <= gate * n and (best is None or err / n < best[0]):
                        best = (err / n, k, R, C, c, pads)
    return best


# ------------------------------------------------- E  BCH(127,50,t=13) decode
GF_EXP = [1]
for _ in range(126):
    _v = GF_EXP[-1] << 1
    GF_EXP.append(_v ^ 0x89 if _v & 128 else _v)            # x^7 = x^3 + 1
GF_LOG = {v: i for i, v in enumerate(GF_EXP)}


def bch_decode(bits):
    """The 100 descrambled bits (bit i the coefficient of x^i) corrected,
    or None where more than 13 are wrong (as far as the code can tell)."""
    ones = [i for i in range(100) if bits[i]]
    S = [0] + [0] * 26
    for j in range(1, 27):
        s = 0
        for i in ones:
            s ^= GF_EXP[i * j % 127]
        S[j] = s
    if not any(S):
        return bits
    C, B, L, m, b = [1] + [0] * 26, [1] + [0] * 26, 0, 1, 1
    for n in range(26):                                     # Berlekamp-Massey
        d = S[n + 1]
        for i in range(1, L + 1):
            if C[i] and S[n + 1 - i]:
                d ^= GF_EXP[(GF_LOG[C[i]] + GF_LOG[S[n + 1 - i]]) % 127]
        if d == 0:
            m += 1
            continue
        T = C[:]
        q = (GF_LOG[d] - GF_LOG[b]) % 127
        for i in range(m, 27):
            if B[i - m]:
                C[i] ^= GF_EXP[(q + GF_LOG[B[i - m]]) % 127]
        if 2 * L <= n:
            L, B, b, m = n + 1 - L, T, d, 1
        else:
            m += 1
    if L > 13:
        return None
    errs = []
    for i in range(100):                                    # Chien search
        v = 0
        for p in range(L + 1):
            if C[p]:
                v ^= GF_EXP[(GF_LOG[C[p]] - i * p) % 127]
        if v == 0:
            errs.append(i)
    if len(errs) != L:
        return None
    out = bits[:]
    for i in errs:
        out[i] ^= 1
    return out


def word_counter(bits):
    """The counter of a corrected word, or None if its pads are not zero."""
    if any(bits[95:]):
        return None
    return sum(bits[77 + j] << 17 - j for j in range(18))


def search_bch(g, pad_floor=33, gate=0.25):
    best = None
    for k in range(4):
        off = sites_of(k)
        sq = [(a, b) for a in range(3) for b in range(3)]
        dl = {ab: square_delta(k, *ab) for ab in sq}
        for R in range(64):
            for C in range(64):
                pads = sum(g[R + 64 * a + y][C + 64 * b + x] == WORD_SCRAMBLE[i]
                           for a, b in sq for i in range(95, 100) for y, x in [off[i]])
                if pads < pad_floor:
                    continue
                hyps = set()
                for a, b in sq:
                    bits = [(g[R + 64 * a + y][C + 64 * b + x] ^ WORD_SCRAMBLE[i]) & 1 for i, (y, x) in enumerate(off)]
                    fixed = bch_decode(bits)
                    c = fixed and word_counter(fixed)
                    if c is not None:
                        hyps.add(c - dl[a, b])
                for c in hyps:
                    if c < 0:
                        continue
                    err = n = 0
                    for a, b in sq:
                        if not on_page(c, k, a, b):
                            continue
                        word = printed_word(c + dl[a, b])
                        err += sum(g[R + 64 * a + y][C + 64 * b + x] != w for (y, x), w in zip(off, word))
                        n += 100
                    if n >= 200 and err <= gate * n and (best is None or err / n < best[0]):
                        best = (err / n, k, R, C, c, pads)
    return best


# ------------------------------- E'  today's scan, BCH as the arbiter
def search_bch_sorted(g, maxmiss=0):
    """first_tile's scan and its exact-pad filter kept; the candidates are
    ordered by how many of the word's seven high counter bits (zero below
    2,048 tiles) read as one, and BCH-decoded in that order; the first
    word that decodes with zero pads gives the tile."""
    cands = []
    for k in range(4):
        off = sites_of(k)
        pads = [(off[i], WORD_SCRAMBLE[i]) for i in range(95, 100)]
        for R in range(128):
            for C in range(128):
                miss = sum(g[R + y][C + x] != s for (y, x), s in pads)
                if miss > maxmiss:
                    continue
                ones = sum((g[R + y][C + x] ^ WORD_SCRAMBLE[i]) & 1 for i in range(77, 84) for y, x in [off[i]])
                cands.append((miss * 8 + ones, k, R, C))
    cands.sort()
    for n, (ones, k, R, C) in enumerate(cands):
        off = sites_of(k)
        bits = [(g[R + y][C + x] ^ WORD_SCRAMBLE[i]) & 1 for i, (y, x) in enumerate(off)]
        fixed = bch_decode(bits)
        c = fixed and word_counter(fixed)
        if c is not None:
            return (sum(a != b for a, b in zip(bits, fixed)), k, R, C, c, n + 1, len(cands))
    return None


def shift_lattice(ns, sc, lat, ci, cj, N):
    """The page lattice with its origin moved by Scan.phase at the block's
    centre: the pitch kept, the drift at the centre taken out."""
    o, si, sj = lat
    r = sc.phase(lat, ci + N // 2, cj + N // 2)
    if not r:
        return None
    return (o + r[1] * si + r[2] * sj, si, sj)


# ------------------------------------------------------------- the oracle
def oracle(g):
    """The best (err, k, R, C, counter) over all positions and the 1,680 tile
    words of pages 0 and 1, by numpy."""
    garr = np.array(g, dtype=np.int8)
    words = np.array([printed_word(c) for c in range(2 * TILES_PER_PAGE)], dtype=np.float32)
    best = None
    for k in range(4):
        off = sites_of(k)
        G = np.stack([garr[y:y + 128, x:x + 128] for y, x in off], axis=-1).reshape(-1, 100)
        A = (G == 1).astype(np.float32)
        B = (G == 0).astype(np.float32)
        none = (G == 2).sum(1).astype(np.float32)
        E = A @ (1 - words).T + B @ words.T + none[:, None]
        flat = int(E.argmin())
        pos, counter = divmod(flat, E.shape[1])
        err = int(E[pos, counter])
        if best is None or err < best[0]:
            best = (err, k, pos // 128, pos % 128, counter)
    return best


def pad_votes(g, k):
    """The 45-bit pad vote of every phase (R, C) in 0..63 at rotation k."""
    garr = np.array(g, dtype=np.int8)
    off = sites_of(k)
    v = np.zeros((64, 64), dtype=np.int32)
    for a in range(3):
        for b in range(3):
            for i in range(95, 100):
                y, x = off[i]
                v += garr[64 * a + y:64 * a + y + 64, 64 * b + x:64 * b + x + 64] == WORD_SCRAMBLE[i]
    return v


def self_test():
    rng = random.Random(7)
    ok13 = ok12 = fail14 = 0
    for _ in range(200):
        c = rng.randrange(2 * TILES_PER_PAGE)
        w = [b ^ s for b, s in zip(printed_word(c), WORD_SCRAMBLE)]
        for t, tally in ((12, 'ok12'), (13, 'ok13'), (14, 'fail14')):
            r = w[:]
            for i in rng.sample(range(100), t):
                r[i] ^= 1
            f = bch_decode(r)
            good = f == w and word_counter(f) == c
            if tally == 'fail14':
                fail14 += (f is None or word_counter(f) != c)
            elif tally == 'ok13':
                ok13 += good
            else:
                ok12 += good
    print(f'BCH self-test: 12 errors corrected {ok12}/200, 13 errors corrected {ok13}/200, 14 errors refused or miscorrected {fail14}/200')
    ws = []
    for _ in range(100):
        w = [b ^ s for b, s in zip(printed_word(rng.randrange(1680)), WORD_SCRAMBLE)]
        for i in rng.sample(range(100), 10):
            w[i] ^= 1
        ws.append(w)
    t = time.time()
    for w in ws:
        bch_decode(w)
    t1 = time.time() - t
    rs = [[rng.randrange(2) for _ in range(100)] for _ in range(100)]
    t = time.time()
    miscorrected = sum(1 for w in rs if (f := bch_decode(w)) is not None and word_counter(f) is not None)
    t2 = time.time() - t
    print(f'BCH decode: {t1 / 100 * 1000:.2f} ms a word with 10 errors; {t2 / 100 * 1000:.2f} ms a random word, {miscorrected}/100 random words accepted')


def block_lattice(ns, sc, lat, ci, cj, N, ratio=1.2, miss=0.35, final=False):
    """A lattice for one block: Scan.phase at the block's centre, then on
    rings of 32, 64 and 96 cells around it, refitted after each ring, as
    track walks the page.  The block's own affine, not the page's."""
    o, si, sj = lat
    c = (ci + N // 2, cj + N // 2)
    r = sc.phase(lat, *c)
    if not r:
        return None
    o = o + r[1] * si + r[2] * sj
    lat = (o, si, sj)
    pts = [(c[0], c[1], o + c[0] * si + c[1] * sj)]
    n_meas = 1
    for D in (32, 64, 96):
        for ui, uj in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            i, j = c[0] + D * ui, c[1] + D * uj
            r = sc.phase(lat, i, j)
            n_meas += 1
            if r and r[3] > ratio and abs(r[1]) < miss and abs(r[2]) < miss:
                pts.append((i, j, o + (i + r[1]) * si + (j + r[2]) * sj))
        o, si, sj = lat = ns.fit_lattice(pts, lat)
    if final:                                   # track's last step: points off the fit by 0.3 cell dropped
        p = (abs(si) + abs(sj)) / 2
        pts = [q for q in pts for e in [o + q[0] * si + q[1] * sj - q[2]] if e.real ** 2 + e.imag ** 2 < (0.3 * p) ** 2]
        lat = ns.fit_lattice(pts, lat)
    return lat, len(pts), n_meas


def evaluate(ns, label, tag, sc, lat, ci, cj, tt, hits, nblock, meanerr):
    t = time.time(); rd = hard_read(sc, lat, ci, cj); tt[tag, 'read'].append(time.time() - t)
    t = time.time(); rd2 = hard_read(sc, lat, ci, cj, 256); tt[tag, 'read256'].append(time.time() - t)
    if rd is None or rd2 is None:
        print(f'[{label}] {tag} block ({ci},{cj}): off the image'); return
    vals, thr, g = rd                      # the 192 block, as first_tile reads it: A, B, C and the oracle
    vals2, thr2, g2 = rd2                  # the 256 block: 3 x 3 complete squares of any phase, for D and E
    err0, k, R, C, counter = oracle(g)
    a0, b0 = R // 64, C // 64
    base = counter - square_delta(k, a0, b0)
    R0, C0 = R % 64, C % 64
    off = sites_of(k)
    sqinfo = []
    for a in range(3):
        for b in range(3):
            c = base + square_delta(k, a, b)
            valid = c >= 0 and on_page(base, k, a, b)
            reads = [g2[R0 + 64 * a + y][C0 + 64 * b + x] for y, x in off]
            soft = [vals2[R0 + 64 * a + y][C0 + 64 * b + x] for y, x in off]
            if not valid or None in soft:
                sqinfo.append(None); continue
            word = printed_word(c)
            wrong = [i for i in range(100) if reads[i] != word[i]]
            conf = sorted(range(77, 100), key=lambda i: abs(soft[i] - thr2))
            bits = [(r ^ s) & 1 for r, s in zip(reads, WORD_SCRAMBLE)]
            fixed = bch_decode(bits)
            sqinfo.append(dict(c=c, err=len(wrong), exact23=not any(i >= 77 for i in wrong), pads5=not any(i >= 95 for i in wrong), padmiss=sum(i >= 95 for i in wrong),
                               exact16=not any(i >= 84 for i in wrong), counter18=not any(77 <= i < 95 for i in wrong),
                               cover=max([conf.index(i) + 1 for i in wrong if i >= 77], default=0),
                               bch=fixed is not None and word_counter(fixed) == c, inner=(a < 2 and b < 2)))
    inner = [s for s in sqinfo if s and s['inner']]
    allsq = [s for s in sqinfo if s]
    meanerr[tag].append(sum(s['err'] for s in allsq) / len(allsq))
    ok = {'A': any(s['exact23'] and s['err'] <= 13 for s in inner),
          'B': any(s['exact16'] and s['err'] <= 13 for s in inner)}
    for m in (3, 4, 5, 6):
        ok[f'C{m}'] = any(s['cover'] <= m and s['err'] <= 13 for s in inner)
    ok['D'] = any(s['counter18'] for s in allsq)
    ok['E'] = any(s['bch'] for s in allsq)
    ok['Es'] = any(s['pads5'] and s['err'] <= 13 for s in inner)
    ok['Et'] = any(s['padmiss'] <= 1 and s['err'] <= 13 for s in inner)
    ok['E4'] = any(s['err'] <= 13 for s in inner)
    votes = pad_votes(g2, k)
    true_vote = int(votes[R0, C0])
    v2 = votes.copy(); v2[R0, C0] = 0
    best_wrong = max(int(v2.max()), *[int(pad_votes(g2, kk).max()) for kk in range(4) if kk != k])
    res = {}
    t = time.time(); res['A'] = search_today(g); tt[tag, 'A'].append(time.time() - t)
    t = time.time(); res['B'] = search_low11(g); tt[tag, 'B'].append(time.time() - t)
    t = time.time(); res['C4'] = search_chase(g, vals, thr, 4); tt[tag, 'C4'].append(time.time() - t)
    if nblock < 3:
        t = time.time(); res['C6'] = search_chase(g, vals, thr, 6); tt[tag, 'C6'].append(time.time() - t)
    else:
        res['C6'] = res['C4']
    t = time.time(); res['D'] = search_nine(g2); tt[tag, 'D'].append(time.time() - t)
    t = time.time(); res['E'] = search_bch(g2); tt[tag, 'E'].append(time.time() - t)
    t = time.time(); res['Es'] = search_bch_sorted(g); tt[tag, 'Es'].append(time.time() - t)
    t = time.time(); res['Et'] = search_bch_sorted(g, 1); tt[tag, 'Et'].append(time.time() - t)

    def right(r, nine=False):
        if not r:
            return '-'
        if nine:
            return 'ok' if r[4] == base and r[1] == k else 'WRONG'
        return 'ok' if any(s and s['c'] == r[4] for s in sqinfo) else 'WRONG'
    for s in ok:
        hits[tag, s] += bool(ok[s])
    errs = ' '.join(f"{s['err']:2d}" if s else ' -' for s in sqinfo)
    ex = ''.join(('E' if s['exact23'] else 'e' if s['exact16'] else 'c' if s['counter18'] else '.') if s else '-' for s in sqinfo)
    cov = ' '.join(f"{s['cover']}" if s else '-' for s in sqinfo)
    bch = ''.join(('B' if s['bch'] else '.') if s else '-' for s in sqinfo)
    print(f'[{label}] {tag:5s} ({ci:+d},{cj:+d}) rot {k} base {divmod(base % TILES_PER_PAGE, TILES_X)}: 9 squares err [{errs}] '
          f'exact [{ex}] cover [{cov}] bch [{bch}] pads {true_vote}/45 (best wrong {best_wrong})')
    print('        ' + '  '.join(f'{s} {"ok" if ok[s] else "--"}' for s in ('A', 'B', 'C3', 'C4', 'C5', 'C6', 'D', 'E', 'E4', 'Es', 'Et'))
          + '   prototypes: ' + '  '.join(f'{s} {right(res[s], s in ("D", "E"))}' for s in ('A', 'B', 'C4', 'C6', 'D', 'E', 'Es', 'Et'))
          + (f'  D err {res["D"][0]:.3f}' if res['D'] else '') + (f'  E err {res["E"][0]:.3f}' if res['E'] else '')
          + (f'  Es: {res["Es"][0]} wrong, decode {res["Es"][5]} of {res["Es"][6]}' if res['Es'] else '')
          + (f'  Et: {res["Et"][0]} wrong, decode {res["Et"][5]} of {res["Et"][6]}' if res['Et'] else ''), flush=True)


def main():
    global ROT, SITES, WORD_SCRAMBLE, printed_word, WORD_T, TILES_X, TILES_Y, TILES_PER_PAGE
    from collections import defaultdict
    path, pitch, label = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    ns = load_ns()
    ROT, SITES, WORD_SCRAMBLE, printed_word, WORD_T = ns.ROT, ns.SITES, ns.WORD_SCRAMBLE, ns.printed_word, ns.WORD_T
    TILES_X, TILES_Y, TILES_PER_PAGE = ns.TILES_X, ns.TILES_Y, ns.TILES_PER_PAGE
    self_test()
    t0 = time.time()
    sc = ns.Scan(path)
    lat = None
    for fy, fx in SEEDS:
        lat = sc.track(sc.H * fy + 1j * sc.W * fx, pitch)
        if lat:
            print(f'[{label}] page lattice at seed ({fy},{fx}): |si| {abs(lat[1]):.4f} |sj| {abs(lat[2]):.4f}, {time.time() - t0:.0f} s')
            break
    if not lat:
        print(f'[{label}] no lattice'); return
    tt, hits, meanerr = defaultdict(list), defaultdict(int), defaultdict(list)
    for n, (ci, cj) in enumerate(BLOCKS):
        evaluate(ns, label, 'page', sc, lat, ci, cj, tt, hits, n, meanerr)
        t = time.time(); ls = shift_lattice(ns, sc, lat, ci, cj, 256); tt['shift'].append(time.time() - t)
        if ls:
            evaluate(ns, label, 'shift', sc, ls, ci, cj, tt, hits, n, meanerr)
        for tag, ratio, miss, final in (('block', 1.2, 0.35, False), ('block2', 1.1, 0.45, False), ('block3', 1.1, 0.45, True)):
            t = time.time(); bl = block_lattice(ns, sc, lat, ci, cj, 256, ratio, miss, final); tt['refine'].append(time.time() - t)
            if bl is None:
                print(f'[{label}] block ({ci},{cj}): no phase at the centre'); continue
            lat2, npts, nmeas = bl
            print(f'[{label}] {tag} lattice: |si| {abs(lat2[1]):.4f} |sj| {abs(lat2[2]):.4f} '
                  f'({abs(lat2[1]) / abs(lat[1]) - 1:+.2%}, {abs(lat2[2]) / abs(lat[2]) - 1:+.2%} vs page), '
                  f'{npts} of {nmeas} points, {tt["refine"][-1]:.1f} s', flush=True)
            evaluate(ns, label, tag, sc, lat2, ci, cj, tt, hits, n, meanerr)
    for tag in ('page', 'shift', 'block', 'block2', 'block3'):
        n = len(tt[tag, 'read'])
        print(f'[{label}] {tag} lattice: blocks passed of {n}: ' + '  '.join(f'{s} {hits[tag, s]}' for s in ('A', 'B', 'C3', 'C4', 'C5', 'C6', 'D', 'E', 'E4', 'Es', 'Et'))
              + f'   mean wrong sites of the true squares {np.mean(meanerr[tag]):.1f}')
        print(f'[{label}] {tag} lattice: seconds a block, mean: read192 {np.mean(tt[tag, "read"]):.2f} read256 {np.mean(tt[tag, "read256"]):.2f}  '
              + '  '.join(f'{s} {np.mean(tt[tag, s]):.2f}' for s in ('A', 'B', 'C4', 'C6', 'D', 'E', 'Es', 'Et')))
    print(f'[{label}] refine: {np.mean(tt["refine"]):.1f} s a block, shift {np.mean(tt["shift"]):.2f} s; done, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
