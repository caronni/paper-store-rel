"""R3 receiver: the archive's black-only pages, read from flatbed scans.

This is c.py, stage 3 of the bootstrap (b.py, the stage-2 reader, writes
it from the R2 pages): one Python file, no imports, run with
`python3 c.py` on a bare interpreter.  b.py writes c.py with a slice of
its own text in front, everything before its top-level code: a.py's cm2
decoder d() and the reader's definitions.  This text uses d, the name
that prefix provides, as a free name and never binds it; it carries its
own CRC-32 (section 6).  Run on its own, without the prefix, it fails
once the volume is complete and the payload is taken apart (section 10,
where d decodes it).  It reads printed pages of the holo
archive format (src/holo; docs/HOLO-DESIGN.md, docs/PRINTED-FORMAT.md) for
ONE row only, the most robust black-only row:

    K family (black toner only), cells of 3 x 3 printer dots at 600 dpi
    (c3), 35 x 24 tiles a page, LDPC rung r0547, 100 address sites per
    tile (p100), A4 paper with 6 mm margins.  The fountain's source
    fraction (0.5 for the "resilient" profile) is not printed and not
    needed: the volume says its own size on every tile.

Use: it asks for scans, one file per line: a greyscale PGM (P5, 8 or 16
bit) of a part or the whole of a page laid on a flatbed, any quarter
turn, tilted by up to about 10 degrees, at any resolution the ladder
below spans; a print scaled by a few percent, to fit the paper, is read
too.  An empty line ends.  Pages may come in any order, any number of
them, the same page twice is harmless.  While a scan is read, a few lines
say how it goes: the pitch its edges suggest, each trial pitch that
placed no tile, the cell lattice that placed (its pitch, angle and
turn), and a dot for every 20 tiles decoded.  After each scan it prints
a map of the tiles of every page the
volume holds tiles of, and of this page, then one line: the page it
found, tiles placed, decoded and certified, the volume's symbols held /
needed, and `done` or `more`.  ONE volume is expected: volumes of this
row share the seed and all count their tiles from 0, so the first
metadata word seen fixes the volume and a tile whose metadata bit
disagrees with it is dropped.  When the volume is complete and its SHA-256
checks, one line gives its size and SHA-256, the payload is taken apart
into d.py and d.ata (section 10), both are written into the current
folder, one line says to run `python3 d.py FOLDER`, and the program stops.

The resolution is not asked: the cell pitch is found in the image.  The
reader tries a ladder of trial pitches, LADDER_P0 x 1.08^k pixels a cell for
k below LADDER_K (1.4 to 12.07 pixels, about 280 to 2,400 dpi for c3; the
floor under the 1.5 at which a 300 dpi scan reads), 8 % apart, since the
lock captures about 5 % either side of its trial pitch.  The rungs are tried
nearest first to an estimate of the pitch from the page's edges (Scan.estimate,
a fraction of a second), so the walk goes outward from it, one side and
then the other; a page with no estimate (blank) is walked outward from 3.0
pixels, the 600 dpi pitch.  The estimate only orders the ladder: a wrong one
costs time, not the page.  The first rung on which a lattice places tiles
ends the ladder.  A failing page is given up quickly:
a rung ends once two of its lattices have placed nothing, and a page's
decoding ends once 16 tiles have been tried and none certified.

The stages, in the order a scan meets them:
  1. the row's constants and the codes' tables (sections 1-6);
  2. the scan: the cell lattice (its pitch from the edge estimate and the
     ladder walked outward from it, then measured,
     with its angle, phase and the scanner's scale), the first tile found by
     its address word, every other tile predicted from a local lattice
     fitted to its placed neighbours (so a keystone or a warp of the page
     is followed tile by tile) and checked against the address word it
     must carry (sections 7 and 9);
  3. per tile: cell brightness -> soft bits calibrated on the tile's own
     address sites, descrambled, put in code order, LDPC-decoded and
     certified by CRC-32, a tile that fails placed once more from the
     other lattice and decoded again (sections 7 and 9);
  4. the volume: K from the metadata bit every tile carries, the fountain's
     equations reduced over GF(2) as each tile arrives, solved the moment
     their rank reaches K, the envelope checked by SHA-256 (section 8);
  the reader (section 9) drives them scan by scan;
  5. the payload taken apart (section 10): its first byte n, n bytes the
     cm2 orders of d.py, two bytes big-endian L, L bytes d.py compressed
     cold (no primer) at those orders, the rest d.ata; the L bytes, one
     big-endian number, decoded by the inherited d(), which stops when its
     state is zero, d.py being exactly the text.  c.py carries nothing of
     the release: no length, no bound, no hash, no magic.
It runs a c3 page in about 40 s on machine 1 (CPython 3.14), three
quarters of it the payload scramble (one AES block per cell).
"""

# ============================================================== 1. the row
LADDER_P0 = 1.4               # the lowest trial pitch, pixels a cell (300 dpi reads c3 at 1.5)
LADDER_K = 29                 # the rungs LADDER_P0 * 1.08^k, k < 29: up to 12.07 px, 2,400 dpi at c3
TILE = 64                     # a tile is 64 x 64 cells
# The tile grid of c3 (3 x 3 dots of 600 dpi a cell, 192 dots a tile) on A4
# (7016 x 4960 dots) inside 6 mm margins: 35 x 24 tiles.
TILES_Y, TILES_X = 35, 24
TILES_PER_PAGE = TILES_Y * TILES_X
N_SITES = 100                 # address-word cells per tile
N_CODE, K_INFO = 4096, 2240   # LDPC r0547: n, k (Z = 64)
N_CHECKS = N_CODE - K_INFO    # 1856 parity checks
SYMBOL_BITS = K_INFO - N_SITES - 33  # 2107 fountain symbol bits per tile (+ metadata bit + CRC-32)
SHORT = (K_INFO - N_SITES, K_INFO)   # info bits 2140..2239: shortened, zero
SLOTS = N_CODE - N_SITES           # 3996 printed code bits per tile
LDPC_ITERS, LDPC_ALPHA = 50, 0.8   # layered normalised min-sum
WORD_T = 13                   # BCH(100,23) corrects 13 errors
GATE_MISMATCH = 20            # a placed tile shows its word with <= 20 of 100 wrong


# ============================================================ 2. SHA-256
PRIMES = [n for n in range(2, 312) if all(n % dd for dd in range(2, n))]
# FIPS 180-4 4.2.2: the first 32 bits of the fraction of p**(1/2) and p**(1/3).
# The float root's floor is the exact integer root on all 72 inputs (the
# nearest root lies 2,904 ulps from an integer), so no rounding enters.
SHA_H0 = [int((p << 64) ** 0.5) & 0xFFFFFFFF for p in PRIMES[:8]]
SHA_K = [int((p << 96) ** (1 / 3)) & 0xFFFFFFFF for p in PRIMES]


# Every def's parameters are positional-only (', /'): no call passes one by
# keyword, and so the minifier renames them in place instead of keeping the
# name a caller could pass and binding a short alias at the function's head.
def sha256(data, /):
    M = 0xFFFFFFFF

    def ror(x, n, /):
        return (x >> n | x << 32 - n) & M
    h = SHA_H0                  # only rebound, never written
    n = len(data)
    # int.to_bytes and int.from_bytes are big-endian by default from Python 3.11,
    # the chain's floor (ruling 53), so no byte order is written anywhere
    data += b'\x80' + bytes((55 - n) % 64) + (8 * n).to_bytes(8)
    for at in range(0, len(data), 64):
        w = [int.from_bytes(data[i:i + 4]) for i in range(at, at + 64, 4)]
        for i in range(16, 64):
            x, y = w[i - 15], w[i - 2]
            w += [(w[i - 16] + w[i - 7] + (ror(x, 7) ^ ror(x, 18) ^ x >> 3)
                   + (ror(y, 17) ^ ror(y, 19) ^ y >> 10)) & M]
        a, bb, c, dd, e, f, g, hh = h
        for i in range(64):
            t1 = hh + (ror(e, 6) ^ ror(e, 11) ^ ror(e, 25)) + (e & f ^ ~e & g) + SHA_K[i] + w[i]
            t2 = (ror(a, 2) ^ ror(a, 13) ^ ror(a, 22)) + (a & bb ^ a & c ^ bb & c)
            hh, g, f, e, dd, c, bb, a = g, f, e, (dd + t1) & M, c, bb, a, (t1 + t2) & M
        h = [(x + y) & M for x, y in zip(h, (a, bb, c, dd, e, f, g, hh))]
    return b''.join(x.to_bytes(4) for x in h)


# ==================================================== 3. AES-128 keystream
# FIPS-197 with 32-bit T-tables; the S-box is derived (inverse in GF(2^8)
# then the affine map), not transcribed.
def _xtime(a, /):
    return a << 1 ^ (0x11B if a & 0x80 else 0)     # a < 256: 0x11B clears the bit 8 that a << 1 sets


def _sbox():
    exp, log, x = [0] * 255, [0] * 256, 1
    for i in range(255):
        exp[i], log[x] = x, i
        x ^= _xtime(x)                       # times the generator 3
    # t: the inverse b twice over (b * 257), so t >> 8 - k is b rotated left by k
    return [(t >> 4 ^ t >> 5 ^ t >> 6 ^ t >> 7 ^ t >> 8) & 255 ^ 0x63   # b ^ rotl(b,1..4) ^ 0x63
            for a in range(256) for t in [(exp[-log[a] % 255] if a else 0) * 257]]


SBOX = _sbox()
TE0 = [_xtime(s) << 24 | s << 16 | s << 8 | _xtime(s) ^ s for s in SBOX]
TE1 = [(t >> 8 | t << 24) & 0xFFFFFFFF for t in TE0]
TE2 = [(t >> 16 | t << 16) & 0xFFFFFFFF for t in TE0]
TE3 = [(t >> 24 | t << 8) & 0xFFFFFFFF for t in TE0]


def aes_key(key, /):
    """AES-128 key schedule: 44 big-endian words."""
    w = [int.from_bytes(key[i:i + 4]) for i in range(0, 16, 4)]
    rcon = 1
    for i in range(4, 44):
        t = w[i - 1]
        if i % 4 == 0:
            t = (SBOX[t >> 16 & 255] << 24 | SBOX[t >> 8 & 255] << 16
                 | SBOX[t & 255] << 8 | SBOX[t >> 24]) ^ rcon << 24
            rcon = _xtime(rcon)
        w += [w[i - 4] ^ t]
    return w


def keystream(k, domain, aux, u, v, /):
    """One keystream block: AES of the counter
    [domain:1][aux:1][major:3][u:4][v:4][0:3] (all big-endian), major 0
    (only the payload scramble has another, and it builds its own)."""
    s0, s1, s2, s3 = (domain << 24 ^ aux << 16 ^ k[0], u >> 8 ^ k[1],
                      (u & 255) << 24 ^ k[2], v << 24 ^ k[3])   # v < 256 at every call
    for i in range(4, 40, 4):
        s0, s1, s2, s3 = (
            TE0[s0 >> 24] ^ TE1[s1 >> 16 & 255] ^ TE2[s2 >> 8 & 255] ^ TE3[s3 & 255] ^ k[i],
            TE0[s1 >> 24] ^ TE1[s2 >> 16 & 255] ^ TE2[s3 >> 8 & 255] ^ TE3[s0 & 255] ^ k[i + 1],
            TE0[s2 >> 24] ^ TE1[s3 >> 16 & 255] ^ TE2[s0 >> 8 & 255] ^ TE3[s1 & 255] ^ k[i + 2],
            TE0[s3 >> 24] ^ TE1[s0 >> 16 & 255] ^ TE2[s1 >> 8 & 255] ^ TE3[s2 & 255] ^ k[i + 3])
    return b''.join(x.to_bytes(4) for x in [(SBOX[a >> 24] << 24 | SBOX[bb >> 16 & 255] << 16 | SBOX[c >> 8 & 255] << 8 | SBOX[dd & 255]) ^ k[40 + i]
            for i, (a, bb, c, dd) in enumerate(((s0, s1, s2, s3), (s1, s2, s3, s0),
                                              (s2, s3, s0, s1), (s3, s0, s1, s2)))])


# The keys are sha256(b'holo/v1|' + id)[:16] of the row's format id
# 'holo/v2/1i200-k-r0547-p100-v1@35x24' (the keystream's seed: a wrong key
# reads every page as noise) and of the site pattern's 'holo/v1/sites/p100'.
ROW_KEY = aes_key(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
SITES_KEY = aes_key(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))


def payload_scramble(page, Y0, X0, /):
    """The payload scramble of one tile: for each of its 64 x 64 cells
    (page cells Y0.., X0.., row-major) the top bit of AES(domain 1, aux 3,
    major page, u Y, v X).  The receiver's hot loop, one AES block per cell,
    so it is cut to what varies: in the counter only Y and X do, and X only
    reaches round 1 through two bytes, so round 1 is per row except one
    term per column (B), round 2 per row except one lookup per word; rounds
    3-8 in full; round 9 only the word that holds byte 0; round 10 only
    byte 0."""
    k, T0, T1, T2, T3, S = ROW_KEY, TE0, TE1, TE2, TE3, SBOX
    k40 = k[40] >> 24
    s0 = (1 << 24 | 3 << 16 | page >> 8) ^ k[0]
    s3 = k[3]                                 # the counter's word 3 is X's low byte, then 0
    B = [T0[(X & 255) ^ s3 >> 24] ^ T3[(X >> 8) ^ k[2] & 255] for X in range(X0, X0 + TILE)]
    bits = []
    for Y in range(Y0, Y0 + TILE):
        s1 = ((page & 255) << 24 | Y >> 8) ^ k[1]
        s2 = (Y & 255) << 24 ^ k[2]           # word 2 without X >> 8 (its low byte, in B)
        t0 = T0[s0 >> 24] ^ T1[s1 >> 16 & 255] ^ T2[s2 >> 8 & 255] ^ T3[s3 & 255] ^ k[4]
        t1 = T0[s1 >> 24] ^ T1[s2 >> 16 & 255] ^ T2[s3 >> 8 & 255] ^ T3[s0 & 255] ^ k[5]
        t2 = T0[s2 >> 24] ^ T1[s3 >> 16 & 255] ^ T2[s0 >> 8 & 255] ^ T3[s1 & 255] ^ k[6]
        a3 = T1[s0 >> 16 & 255] ^ T2[s1 >> 8 & 255] ^ k[7]
        p0 = T0[t0 >> 24] ^ T1[t1 >> 16 & 255] ^ T2[t2 >> 8 & 255] ^ k[8]
        p1 = T0[t1 >> 24] ^ T1[t2 >> 16 & 255] ^ T3[t0 & 255] ^ k[9]
        p2 = T0[t2 >> 24] ^ T2[t0 >> 8 & 255] ^ T3[t1 & 255] ^ k[10]
        p3 = T1[t0 >> 16 & 255] ^ T2[t1 >> 8 & 255] ^ T3[t2 & 255] ^ k[11]
        for bb in B:
            t3 = a3 ^ bb                          # round 1's word 3
            u0, u1, u2, u3 = (p0 ^ T3[t3 & 255], p1 ^ T2[t3 >> 8 & 255],
                              p2 ^ T1[t3 >> 16 & 255], p3 ^ T0[t3 >> 24])
            for i in range(12, 36, 4):
                u0, u1, u2, u3 = (
                    T0[u0 >> 24] ^ T1[u1 >> 16 & 255] ^ T2[u2 >> 8 & 255] ^ T3[u3 & 255] ^ k[i],
                    T0[u1 >> 24] ^ T1[u2 >> 16 & 255] ^ T2[u3 >> 8 & 255] ^ T3[u0 & 255] ^ k[i + 1],
                    T0[u2 >> 24] ^ T1[u3 >> 16 & 255] ^ T2[u0 >> 8 & 255] ^ T3[u1 & 255] ^ k[i + 2],
                    T0[u3 >> 24] ^ T1[u0 >> 16 & 255] ^ T2[u1 >> 8 & 255] ^ T3[u2 & 255] ^ k[i + 3])
            t = T0[u0 >> 24] ^ T1[u1 >> 16 & 255] ^ T2[u2 >> 8 & 255] ^ T3[u3 & 255] ^ k[36]
            bits += [(S[t >> 24] ^ k40) >> 7]
    return bits


def slot_params(counter, /):
    """The tile's slot permutation j -> (a j + b) mod 3996 (domain 6):
    16-bit draws below the largest multiple of 3996; a = the first one
    coprime to 3996 (no prime divisor of 3996 = 2^2 3^3 37 divides it),
    b = the next one."""
    limit = 16 * SLOTS                        # 65536 - 65536 % 3996
    ab, v = [], 0
    while len(ab) < 2:
        blk = keystream(ROW_KEY, 6, 0, counter, v)
        for i in range(0, 16, 2):
            w = blk[i] << 8 | blk[i + 1]
            if w < limit and (ab or all(w % p for p in (2, 3, 37))):
                ab += [w % SLOTS]
        v += 1
    return ab[:2]


# ================================================ 4. the tile's cell layout
def _bounded(u, e, /):
    """A coordinate in band e of the tile's 10-way split, e TILE // 10 up
    to (e + 1) TILE // 10: domain 4 under the sites seed, the first byte
    below the largest multiple of the band's width, modulo the width."""
    lo = e * TILE // 10
    bound = (e + 1) * TILE // 10 - lo
    v = 0
    while True:
        for bb in keystream(SITES_KEY, 4, 0, u, v):
            if bb < 256 - 256 % bound:
                return lo + bb % bound
        v += 1


# Site q sits in quota cell (q // 10, q % 10) of a 10 x 10 split of the tile.
SITES = [(_bounded(2 * q, q // 10), _bounded(2 * q + 1, q % 10)) for q in range(N_SITES)]
NONSITE = [c for c in range(TILE * TILE) if divmod(c, TILE) not in SITES]   # the 3996 code cells
# The word's printed values are XORed with a scramble that is the same in every tile.
WORD_SCRAMBLE = [keystream(ROW_KEY, 2, 3, i, 0)[0] >> 7 for i in range(N_SITES)]


# =========================================== 5. the address word (BCH)
# BCH(127,50,t=13) over GF(2^7) (x^7+x^3+1), shortened to (100,23): bits
# 0..76 parity, 77..94 the tile counter MSB-first, 95..99 zero.  Only the
# encoder is needed: the receiver checks words, it never has to decode one.
# The generator polynomial, bit i the coefficient of x^i (degree 77): the
# product of (x + alpha^r) over the cyclotomic cosets of r = 1..26
# (2 WORD_T), alpha a root of x^7+x^3+1.
BCH_G = 0x2c9352aa6cc054468311


def printed_word(counter, /):
    """The 100 values printed at a tile's sites, bit i = site i."""
    m = sum((counter >> 17 - j & 1) << j for j in range(18))
    r = m << 77
    for dd in range(99, 76, -1):
        if r >> dd & 1:
            r ^= BCH_G << dd - 77
    word = r | m << 77
    return [(word >> i & 1) ^ WORD_SCRAMBLE[i] for i in range(N_SITES)]


# ================================================= 6. LDPC r0547 and CRC
# The e-IRA quasi-cyclic mother code (src/holo/core/ldpc/data/r0547.json),
# drawn again from its seed as src/paperholo/ldpc.py drew it (restart 0;
# src/paperholo/keystream_ref.py defines the stream): Philox-4x64-10 under
# the 128-bit key BLAKE2b-128(b'ldpc-v1/r0547' b'eira-H/restart0'), read
# little-endian, its counter 1, 2, ..., each block's four 64-bit words
# given as 32-bit halves, low half first; draw(n) is numpy's
# integers(0, n), Lemire's multiply-and-reject on those halves.  The
# interleaver pi (1856 entries) is a Fisher-Yates shuffle; then per info
# column block (10 heavy of degree 10, then 25 light of degree 3) its block
# rows (draw(29) each) and circulant shifts (draw(64) each) are drawn
# skip + 1 times, the construction having rejected the first skip of them
# (the 35 counts written below, measured by the replay): the last draw is
# the block's.
def _ldpc_checks():
    M64 = 2**64 - 1
    KEY = 0xa00ddf6c379149cb7fe9d6919bea814f

    def halves():
        for x0 in range(1, M64):                # the counter 1, 2, ...
            x1 = x2 = x3 = 0
            k0, k1 = KEY & M64, KEY >> 64
            for r in range(10):                # Philox-4x64-10, the key bumped after each round
                p0 = 0xD2E7470EE14C6C93 * x0
                p1 = 0xCA5A826395121157 * x2
                x0, x1, x2, x3 = p1 >> 64 ^ x1 ^ k0, p1 & M64, p0 >> 64 ^ x3 ^ k1, p0 & M64
                k0 = k0 + 0x9E3779B97F4A7C15 & M64
                k1 = k1 + 0xBB67AE8584CAA73B & M64
            for w in (x0, x1, x2, x3):
                yield w & 0xFFFFFFFF
                yield w >> 32
    stream = halves()

    def draw(n, /):
        m = next(stream) * n
        while m & 0xFFFFFFFF < 2**32 % n:
            m = next(stream) * n
        return m >> 32
    pi = list(range(N_CHECKS))
    for i in range(N_CHECKS - 1, 0, -1):      # Fisher-Yates
        k = draw(i + 1)
        pi[i], pi[k] = pi[k], pi[i]
    checks = [[] for _ in range(N_CHECKS)]
    for j, skip in enumerate([6, 73, 20, 212, 167, 270, 49, 194, 131, 1075,
                              1, 0, 2, 3, 3, 2, 1, 1, 0, 1, 0, 0, 1, 0, 2,
                              3, 1, 0, 0, 4, 0, 0, 7, 2, 0]):
        deg = 10 if j < 10 else 3
        for _ in range(skip + 1):
            rows = [draw(29) for _ in range(deg)]
            shifts = [draw(64) for _ in range(deg)]
        for r, s in zip(rows, shifts):       # circulant I(s): a -> (a + s) mod 64
            for a in range(64):
                checks[pi[r * 64 + a]] += [j * 64 + (a + s) % 64]
    for q in range(N_CHECKS):                # the accumulator: parity q in checks q, q+1
        checks[q] += [K_INFO + q, K_INFO + q - 1]   # q = 0's K_INFO - 1 is shortened: dropped below
    # the shortened info bits are known zeros: they never change a parity
    return [[v for v in c if not SHORT[0] <= v < SHORT[1]] for c in checks]


CHECKS = _ldpc_checks()


def ldpc_decode(L, /):
    """Layered normalised min-sum.  L: 4096 code-bit LLRs, positive = bit 0.
    Returns the updated LLRs when every check holds, else None."""
    R = [[0.0] * len(c) for c in CHECKS]    # L is updated in place (the caller's list is fresh)
    for _ in range(LDPC_ITERS + 1):          # every check holds: before each iteration, after the last
        if all(sum(L[v] < 0 for v in c) % 2 == 0 for c in CHECKS):
            return L
        for vs, Rc in zip(CHECKS, R):
            q = [L[v] - r for v, r in zip(vs, Rc)]
            m1 = m2 = 1e30
            at = neg = 0
            for i, x in enumerate(q):
                if x < 0:
                    neg ^= 1
                    x = -x
                if x < m1:
                    m1, m2, at = x, m1, i
                elif x < m2:
                    m2 = x
            m1, m2 = m1 * LDPC_ALPHA, m2 * LDPC_ALPHA
            for i, v in enumerate(vs):
                x = q[i]
                r = m2 if i == at else m1
                if neg ^ (x < 0):
                    r = -r
                Rc[i] = r
                L[v] = x + r
    return None


def crc32(data, /):
    """zlib's CRC-32 of a byte string: the reflected polynomial 0xEDB88320
    (3988292384), bit by bit, without a table.  b.py's own spelling,
    copied on 2026-11-05 so that c.py needs only d from b.py's slice."""
    s = 2**32 - 1
    for i in data:
        s = i ^ s
        for _ in range(8):
            s = s >> 1 ^ 3988292384 * (s & 1)
    return s ^ 2**32 - 1


def certify(L, /):
    """Hard bits of a decoded word -> (metadata bit, symbol) when the
    CRC-32 over the 2108 user bits (MSB-first, zero-padded to 264 bytes)
    equals bits 2108..2139; the CRC-32 is crc32() above, zlib's.  A
    syndrome alone is never enough (r0550, r0547's twin, has low-weight
    codewords)."""
    bits = int(''.join('01'[L[i] < 0] for i in range(SHORT[0])), 2)
    user, crc = divmod(bits, 2**32)
    if crc32((user << 4).to_bytes(264)) != crc:
        return None
    return divmod(user, 1 << SYMBOL_BITS)


# ============================================================ 7. the scan
# The quarter turns: page cell (u, v) of a tile sits at lattice cell
# t + m (u, v) inside the tile's 64 x 64 lattice block, ROT[k] = (m, t).
ROT = [((1, 0), (0, 1), (0, 0)), ((0, 1), (-1, 0), (0, 63)),
       ((-1, 0), (0, -1), (63, 63)), ((0, -1), (1, 0), (63, 0))]


class Scan:
    """One greyscale capture.  A pixel is a complex number, y the real part
    and x the imaginary; the cell lattice is three of them (o, si, sj), the
    origin and the steps along i and along j: lattice cell (i, j) has its
    centre at pixel o + i si + j sj."""

    def __init__(self, name, /):
        raw = open(name, 'rb').read()
        fields, at = [], 2
        if raw[:2] != b'P5':
            raise Exception('not a binary PGM (P5)')   # every refusal a bare Exception: main prints its message only
        while len(fields) < 3:                  # width, height, maxval; '#' comments
            while raw[at] in b' \t\r\n':
                at += 1
            if raw[at] == 35:
                while raw[at] not in b'\r\n':
                    at += 1
                continue
            start = at
            while raw[at] not in b' \t\r\n':
                at += 1
            fields += [int(raw[start:at])]
        self.W, self.H, maxval = fields
        self.bpp = 1 + (maxval > 255)           # 16 bit (2): the high (first) byte is read
        self.buf, self.off, self.row = raw, at + 1, self.W * self.bpp

    def aperture(self, p, /):
        """The box for a cell pitch of p pixels."""
        self.ap = max(2, round(0.7 * p))                    # box aperture, pixels
        self.step = max(1, self.ap // 4)                    # read at most 4 x 4 of it

    def at(self, lat, i, j, /):
        """Sum of the aperture box centred on lattice cell (i, j); None off
        the image."""
        o, si, sj = lat
        z = o + i * si + j * sj
        a = self.ap
        y0, x0 = int(z.real - a / 2 + 0.5), int(z.imag - a / 2 + 0.5)
        if y0 < 0 or x0 < 0 or y0 + a > self.H or x0 + a > self.W:
            return None
        bpp = self.bpp
        p = self.off + y0 * self.row + x0 * bpp
        return sum(sum(self.buf[q:q + a * bpp:self.step * bpp])
                   for q in range(p, p + a * self.row, self.step * self.row))

    # ---- the pitch the page's edges suggest
    def estimate(self):
        """The cell pitch in pixels that the page's edges suggest, or None.
        Along 16 rows and 16 columns through the middle of the page (at most
        1,500 pixels of each) the absolute difference of neighbouring pixels
        is large where a line crosses a cell edge; its autocorrelation,
        summed over the 32 lines, peaks at the pitch and at its multiples.
        The estimate is the smallest strong peak (0.4 of the strongest local
        maximum, a peak that falls between two lags counted with its larger
        neighbour, never lag 1, the edge's own width) whose double and
        triple are strong too, refined by a parabola at each of its
        multiples up to lag 48 and a least-squares line through them.
        What it cannot do: under about 2.5 pixels a cell the edges run into
        each other and it names a multiple of the pitch; blur sinks the
        peaks, and it names a multiple or nothing; and it has no way to say
        it is unsure.  So it only orders the ladder, and a wrong estimate
        costs rungs, not the page.  None where the lines show no edges (a
        blank page)."""
        r = [0.0] * 51                            # the autocorrelation at lags 0 .. 50
        for along, across, n, m in ((self.bpp, self.row, self.W, self.H),
                                    (self.row, self.bpp, self.H, self.W)):   # rows, then columns
            span, width = min(1500, n - 2), min(1500, m - 2)
            for k in range(16):
                at = (self.off + (n - span) // 2 * along
                      + ((m - width) // 2 + (2 * k + 1) * width // 32) * across)
                line = self.buf[at:at + span * along:along]
                edge = [abs(x - y) for x, y in zip(line, line[1:])]
                mean = sum(edge) / (len(edge) or 1)   # a line cut short by a truncated file: nothing
                edge = [x - mean for x in edge]
                for L in range(51):
                    r[L] += sum(x * y for x, y in zip(edge, edge[L:]))
        if not r[0]:                              # a sum of squares: zero only with no edges
            return None
        r = [x / r[0] for x in r]
        s = [x + max(0, r[L - 1] * (L > 2), r[L + 1]) for L, x in enumerate(r[:50])]
        peaks = [L for L in range(2, 49) if r[L - 1] <= r[L] >= r[L + 1]]
        if not peaks:
            return None
        high = 0.4 * max(s[L] for L in peaks)
        for L in peaks:                           # the smallest strong peak whose multiples are strong
            if s[L] >= high and all(max(s[int(k * L * 0.94):int(k * L * 1.06) + 2]) >= high
                                    for k in (2, 3) if k * L * 1.06 + 1 <= 48):
                break
        else:
            return None
        high = 0.2 * max(r[j] for j in peaks)
        p, kk, kc = L, 0, 0
        for k in range(1, 48 // L + 1):           # refined over its multiples
            c = round(k * p)
            if c > 48:
                break
            c = max((c - 1, c, c + 1), key=lambda j: r[j] - 9 * (j > 48))   # |r[j]| <= r[0] = 1
            if c < 2:
                break
            lo, mid, hi = r[c - 1:c + 2]
            den = lo - 2 * mid + hi
            if den >= 0 or mid < high:
                break
            kk += k * k
            kc += k * (c + 0.5 * (lo - hi) / den)
            p = kc / kk
        return p

    # ---- the lattice: angle, phase, scale
    def phase(self, lat, ci, cj, /):
        """The sub-cell offset (di, dj) of the lattice near cell (ci, cj) that
        makes the 17 x 17 sampled cells around it most spread (a box inside
        a cell reads ink or paper, a box across cells reads grey).  Returns
        (variance, di, dj, best/worst variance) or None where too little was
        on the image."""
        V = [[0.0] * 8 for _ in range(8)]
        for a in range(8):
            for bb in range(8):
                vals = [self.at(lat, ci + i + a / 8 - 0.5, cj + j + bb / 8 - 0.5)
                        for i in range(-8, 9) for j in range(-8, 9)]
                vals = [v for v in vals if v is not None]
                if len(vals) < 20:
                    return None
                mean = sum(vals) / len(vals)
                V[a][bb] = sum((v - mean) ** 2 for v in vals) / len(vals)
        v, a, bb = max((V[a][bb], a, bb) for a in range(8) for bb in range(8))

        def vertex(lo, mid, hi, /):      # parabola through three samples, 1/8 apart
            den = lo - 2 * mid + hi
            return 0.0 if den >= 0 else max(-0.5, min(0.5, 0.5 * (lo - hi) / den)) / 8
        di = a / 8 - 0.5 + vertex(V[a - 1][bb], V[a][bb], V[a - 7][bb])
        dj = bb / 8 - 0.5 + vertex(V[a][bb - 1], V[a][bb], V[a][bb - 7])
        worst = min(min(r) for r in V)
        return v, di, dj, v / max(worst, 1e-9)

    def track(self, z, p, /):
        """The lattice found from pixel z (y + x 1j) at trial pitch p, or None:
        the coarse sweep, then the walk; the box is set to the pitch found.
        A measured point is (i, j, pixel).  The coarse sweep, the lock's
        first step: the box set for p, the phase at cell (0, 0) of the
        lattice through pixel z at every angle; best is (phase,
        lattice) at the angle whose cells are most spread, or () if none."""
        self.aperture(p)
        best = ()
        for t in range(-20, 21):                  # -10 .. 10 degrees, 0.5 apart
            si = p * 1j ** (-t / 180)             # turned by t/2 degrees: 1j ** x turns by 90 x
            lat = (z, si, 1j * si)
            r = self.phase(lat, 0, 0)
            if r and (not best or r[0] > best[0][0]):
                best = (r, lat)
        if best and best[0][3] > 1.2:
            (_, di, dj, _), (o, si, sj) = best
            o = o + di * si + dj * sj
            pts = [(0, 0, o)]
            lat = (o, si, sj)
            D, misses = 4, 0
            while D < 4000 and misses < 2:            # two empty rings end the walk
                n = len(pts)
                for ui, uj in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    for side in (0, 0.25, -0.25, 0.5, -0.5):
                        i, j = round(D * (ui - uj * side)), round(D * (uj + ui * side))
                        r = self.phase(lat, i, j)
                        if r and r[3] > 1.2 and abs(r[1]) < 0.35 and abs(r[2]) < 0.35:
                            pts += [(i, j, o + (i + r[1]) * si + (j + r[2]) * sj)]
                            break
                misses = misses + 1 if len(pts) == n else 0
                o, si, sj = lat = fit_lattice(pts, lat)   # (o, si, sj) is lat throughout
                D *= 2
            pts = [q for q in pts for e in [o + q[0] * si + q[1] * sj - q[2]]   # e: the point's miss
                   if e.real ** 2 + e.imag ** 2 < (0.3 * p) ** 2]
            o, si, sj = lat = fit_lattice(pts, lat)
            la, lb = abs(si), abs(sj)
            if (len(pts) >= 12 and abs(la / p - 1) < 0.06 and abs(lb / p - 1) < 0.06
                    and abs((si * sj.conjugate()).real) < 0.035 * la * lb):
                self.aperture((la + lb) / 2)
                return lat
        return None

    # ---- the first tile: every quarter turn and every cell phase
    def first_tile(self, lat, ci, cj, /):
        """Hard-read a 192 x 192 block of cells around lattice cell (ci, cj)
        and look in it for a tile whose 100 sites read as a valid address
        word (zero pads, <= 13 errors)."""
        N = 192
        vals = [[self.at(lat, ci + i, cj + j) for j in range(N)] for i in range(N)]
        seen = sorted(v for row in vals for v in row if v is not None)
        if len(seen) < N * N // 2:
            return None
        thr = (seen[len(seen) // 10] + seen[len(seen) * 9 // 10]) / 2
        g = [[2 if v is None else v < thr for v in row] for row in vals]   # 1 (True) = ink
        best = None
        for k in range(4):
            (m00, m01), (m10, m11), (t0, t1) = ROT[k]
            off = [(t0 + m00 * u + m01 * v, t1 + m10 * u + m11 * v) for u, v in SITES]
            pads = [(off[i], WORD_SCRAMBLE[i]) for i in range(95, 100)]
            for R in range(128):                   # N - TILE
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
                        best = (err, k, ci + R, cj + C, counter)
        return best

    # ---- every other tile
    def frame(self, lat, tile, dd, /):
        """The tile's own lattice, for a tile with lattice residual
        d = (di, dj): its page cell (u, v) is the frame's cell (u, v)."""
        o, si, sj = lat
        (m00, m01), (m10, m11), (t0, t1) = ROT[self.rot]
        dy, dx = TILE * (tile[0] - self.t0[0]), TILE * (tile[1] - self.t0[1])
        i = self.anchor[0] + m00 * dy + m01 * dx + t0 + dd[0]
        j = self.anchor[1] + m10 * dy + m11 * dx + t1 + dd[1]
        return o + i * si + j * sj, m00 * si + m10 * sj, m01 * si + m11 * sj

    def score(self, lat, tile, word, residuals, best=None, /):
        """The residual whose sites read most like the word (paper minus ink
        over the sites, as the word says they should read), as (score,
        residual, its site reads): the best of the residuals that read wholly
        on the image, or best if none of them beats it."""
        for dd in residuals:
            F = self.frame(lat, tile, dd)
            reads = [self.at(F, u, v) for u, v in SITES]
            if None not in reads:
                s = sum(m - 2 * m * w for m, w in zip(reads, word))   # -m where w, else m
                if best is None or s > best[0]:
                    best = (s, dd, reads)
        return best

    def place(self, lat, tile, d0, word, /):
        """Search the tile's residual around d0 (a 0.25-cell grid, a wider
        0.5-cell net if that fails, then rings of half and a quarter step)
        and accept it if its sites show its word."""
        for span, stp in ((2, 0.25), (5, 0.5)):       # second: a wider net
            best = self.score(lat, tile, word, [(d0[0] + a * stp, d0[1] + bb * stp)
                                                for a in range(-span, span + 1)
                                                for bb in range(-span, span + 1)])
            if best is None:
                return None
            for h in (stp / 2, stp / 4):
                c = best[1]
                best = self.score(lat, tile, word, ((c[0] - h, c[1]), (c[0] + h, c[1]),
                                                    (c[0], c[1] - h), (c[0], c[1] + h)), best)
            dd, reads = best[1:]
            ink = [m for m, w in zip(reads, word) if w]
            paper = [m for m, w in zip(reads, word) if not w]
            thr = (sum(ink) / len(ink) + sum(paper) / len(paper)) / 2
            if sum((m < thr) != w for m, w in zip(reads, word)) <= GATE_MISMATCH:
                return dd
        return None

    def tile_llrs(self, lat, tile, dd, word, /):
        """Every cell's soft bit (positive = paper = 0), calibrated on the
        tile's own 100 sites: the Gaussian log-likelihood ratio between the
        paper and ink means with their pooled variance, clipped at 20."""
        F = self.frame(lat, tile, dd)
        reads = [self.at(F, u, v) for u in range(TILE) for v in range(TILE)]
        sites = [(reads[u * TILE + v], w) for (u, v), w in zip(SITES, word)]
        ink = [m for m, w in sites if w]
        paper = [m for m, w in sites if not w]
        mi, mp = sum(ink) / len(ink), sum(paper) / len(paper)
        var = (sum((m - mi) ** 2 for m in ink) + sum((m - mp) ** 2 for m in paper)) / len(sites)
        gain, mid = (mp - mi) / max(var, 1e-9), (mp + mi) / 2
        return [0.0 if m is None else max(-20.0, min(20.0, (m - mid) * gain)) for m in reads]


def fit_lattice(pts, lat, /):
    """Least squares (o, si, sj) over the measured lattice points (i, j, z):
    the normal equations of (1, i, j), the pixels z as one complex right-hand
    side (y and x at once), solved by Cramer's rule; the old lattice if they
    cannot fix it."""
    A = [[0.0] * 4 for _ in range(3)]          # columns 0..2 the matrix, 3 the right-hand side
    for q in pts:
        f = (1.0,) + q
        for r in range(3):
            for c in range(4):
                A[r][c] += f[r] * f[c]

    def det(k, /):           # the determinant with column k replaced by the right-hand side (k = 3: none)
        M = [[A[r][3 if c == k else c] for c in range(3)] for r in range(3)]
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    D = det(3)
    if abs(D) < 1e-6 * (A[1][1] * A[2][2] + 1):
        return lat
    return tuple(det(k) / D for k in range(3))


# ========================================================== 8. the volume
# Every tile c carries one metadata bit, parity(M & x^c mod (x^24+x^4+x^3+x+1)),
# M the 24-bit word [version 0][K, 18 bits MSB-first][5 zero bits] (bit i of
# M = word position i).  M gives K, and it tells volumes apart: every volume
# of this row shares the seed and counts its tiles from 0, so a page's
# metadata bits are the one thing on it that says which volume it is from.
def lfsr(c, /):
    """x^c mod the polynomial, by c steps (x^24 = x^4 + x^3 + x + 1)."""
    s = 1
    for _ in range(c):
        s = s << 1 ^ 0x100001B * (s >> 23)
    return s


def solve_metadata(meta, /):
    """M from {tile counter: metadata bit}: None below 48 tiles or rank 24
    (Volume gates it)."""
    basis = {}                                   # lowest bit -> (row, rhs)
    for c, bb in meta.items():
        row = lfsr(c)
        while row:
            low = row & -row                         # the lowest bit, as a power of two
            if low not in basis:
                basis[low] = (row, bb)
                break
            row ^= basis[low][0]
            bb ^= basis[low][1]
        if bb > row:                             # row reduced to 0 with the bit 1
            raise Exception('bad metadata')
    if len(basis) < 24 or len(meta) < 48:
        return None
    M = 0
    for low in sorted(basis, reverse=True):      # back-substitution
        row, bb = basis[low]
        M |= (bb ^ (row & M).bit_count() & 1) * low
    return M


class Volume:
    """One volume: its certified symbols and the fountain's equations, kept
    in echelon form as they arrive (tile c < K is source symbol c itself,
    tile c >= K a repair row), so the volume closes on the tile that brings
    the rank to K, never later, and a tile that contradicts the others
    stops its scan the moment it comes."""

    def __init__(self, M, /):
        K = sum((M >> 1 + j & 1) << 17 - j for j in range(18))   # bits 1..18 of M, MSB-first
        if M & 1 | M >> 19 or not 0 < K < 16385:   # version 0, zero bits, one block (<= 4.3 MB)
            raise Exception('unsupported volume')
        self.M, self.K = M, K
        self.symbols = {}         # tile counter -> 2107-bit symbol
        self.rows = {}            # pivot (a power of two) -> (mask, value); mask bit K-1-k = source k
        self.payload = None

    def add(self, counter, symbol, /):
        old = self.symbols.get(counter)
        if old is not None:
            if old != symbol:
                raise Exception('tile %d contradicts the tiles read before' % counter)
            return
        self.symbols[counter] = symbol
        if self.payload is not None:
            return
        # the tile's row, bit K-1-k for source k: source symbol c alone, or
        # repair row c, in which source k enters iff bit k (MSB-first) of the
        # AES blocks (domain 7, aux 0, u c, v 0, 1, ...) is 1
        if counter < self.K:
            mask = 1 << self.K - 1 - counter
        else:
            W = self.K + 127 >> 7
            mask = int.from_bytes(b''.join(keystream(ROW_KEY, 7, 0, counter, v)
                                           for v in range(W))) >> 128 * W - self.K
        val = symbol
        while mask:                                  # reduce, lowest pivot first
            low = mask & -mask
            row = self.rows.get(low)
            if row is None:
                self.rows[low] = (mask, val)
                if len(self.rows) == self.K:
                    self.close()
                return
            mask ^= row[0]
            val ^= row[1]
        if val:
            raise Exception('tile %d contradicts the tiles read before' % counter)

    def close(self):
        """Rank K: back-substitute; the envelope is the SHA-256 of the
        payload (32 bytes), its length n (4 bytes) and the n bytes, and the
        SHA-256 is the one gate."""
        K, S = self.K, SYMBOL_BITS
        src = {}
        stream = 0
        for low in sorted(self.rows, reverse=True):   # sources 0, 1, ..., K-1 in this order
            rest, val = self.rows[low]
            rest ^= low
            while rest:
                bit = rest & -rest
                val ^= src[bit]
                rest ^= bit
            src[low] = val
            stream = stream << S | val
        pad = -K * S % 8
        data = (stream << pad).to_bytes(K * S + pad >> 3)
        n = int.from_bytes(data[32:36])
        if sha256(data[36:36 + n]) != data[:32]:
            raise Exception('the volume solves, but its SHA-256 is wrong')
        self.payload = data[36:36 + n]

    def state(self):
        return '%d / %d symbols, %s' % (len(self.symbols), self.K, 'done' if self.payload is not None else 'more')


# =============================================== 9. the reader: scan by scan
class Receiver:
    def __init__(self):
        self.vol = None           # the one volume, fixed by the first metadata word seen
        self.loose = []           # certified tiles read before that word is known

    def read_scan(self, name, /):
        """Place and decode one scan; returns its progress line.  The rungs
        of the ladder are tried nearest first to the page's edge estimate
        (Scan.estimate; none: 3.0 pixels, the 600 dpi pitch), near in
        pixels, so the walk goes outward, one side and then the other; on
        each, the candidate lattices until one places a tile, a rung ending
        once two have placed nothing; the first rung that places ends the
        ladder.  The decoding ends once 16 tiles are tried and none
        certified.  On the way it prints the estimate, each rung that placed
        nothing, and the lattice that placed: its pitch (the mean of its two
        steps), its angle and the page's turn.  At the end, the tile map:
        every page the volume holds tiles of, and this one, two pages side
        by side, in the page's own frame, '#' a tile the volume holds, 'o'
        one placed on this scan and not held, '.' neither.  The map
        says where tiles are missing, not what is owed: the fountain closes
        on any K tiles, and the progress line's symbols held / needed is
        that measure.  A tile whose metadata bit is not the volume's is
        dropped."""
        sc = Scan(name)
        lat = placed = None
        est = sc.estimate()
        print('%s: pitch estimate %.2f px' % (name, est) if est else '%s: no pitch estimate' % name)
        est = est or 3.0
        # A rung's candidate lattices, one at a time (a generator): the reader
        # tries each until one places a tile, so the address word, not a
        # contrast floor, says which lattice is the page's.  At a start point
        # of the page and the rung's trial pitch, the coarse angle by search
        # over a small window (17 x 17 cells: it still locks with the pitch
        # about 5 % off; the rungs are 8 % apart), then the lattice tracked
        # outward on rings of doubling radius from 4 cells (8 directions,
        # each with sideways fallbacks where a tile is blank), refitted at
        # every ring: each ring measures how far the cell phase has drifted
        # from the lattice's prediction, so the refit corrects the pitch and
        # the angle before the next ring doubles the lever.  A measurement
        # that lands near half a cell from its prediction could be the
        # neighbouring cell and is not used; points off the fit by more than
        # 0.3 cell are dropped at the end.  A candidate must rest on at least
        # 12 points and be square: both steps within 6 % of the trial pitch,
        # 2 degrees of a right angle (Scan.track).
        for pitch in sorted((LADDER_P0 * 1.08 ** k for k in range(LADDER_K)),
                            key=lambda p: abs(p - est)):
            for n, lat in enumerate(lat for fy, fx in ((0.5, 0.5), (0.35, 0.5), (0.65, 0.5), (0.5, 0.3),
                                                       (0.5, 0.7), (0.3, 0.3), (0.7, 0.7), (0.3, 0.7),
                                                       (0.7, 0.3))
                                    for lat in [sc.track(sc.H * fy + 1j * sc.W * fx, pitch)] if lat):
                placed = self.place_page(sc, lat)
                if placed or n:
                    break
            if placed:
                break
            print('%s: trial pitch %.2f px: no tile placed' % (name, pitch))
        if lat is None:
            return '%s: no cell lattice found' % name
        if placed is None:
            return '%s: no tile address found (another row, or a mirror image?)' % name
        _, si, sj = lat
        lb = abs(sj)                                # the angle by its sine, in degrees
        print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding' % (
            name, (lb + abs(si)) / 2, sj.real / lb * 57.3, 90 * sc.rot, len(placed)))
        page, vol = self.page, self.vol
        tried = certified = 0
        for tile, dd in placed.items():
            if (tried, certified) == (16, 0):        # the quick refusal: none of 16 certified
                break
            counter = page * TILES_PER_PAGE + tile[0] * TILES_X + tile[1]
            if vol is not None:
                if vol.payload is not None:          # complete: nothing more to read
                    break
                if counter in vol.symbols:           # this page was read before
                    continue
            tried += 1
            r = self.decode_tile(sc, tile, dd, counter, placed, lat)
            if tried % 20 == 0:                      # a dot every 20 tiles: the decode is slow
                print('.', end='', flush=True)
            if not r:
                continue
            certified += 1
            todo = [(counter,) + r]
            if vol is None:                          # the first word seen fixes the volume
                self.loose += todo
                M = solve_metadata({c: bb for c, bb, _ in self.loose})
                if M is None:
                    continue
                vol = self.vol = Volume(M)
                todo = self.loose                    # loose is not read again once vol is set
            for c, bit, symbol in todo:              # a tile of another volume is dropped
                if (vol.M & lfsr(c)).bit_count() & 1 == bit:
                    vol.add(c, symbol)
        held = vol.symbols if vol else {}           # the tile map, two pages a block
        pages = sorted({c // TILES_PER_PAGE for c in held} | {page})
        for k in range(0, len(pages), 2):
            print('\n' + '   '.join('page %-19d' % p for p in pages[k:k + 2]))
            for y in range(TILES_Y):
                print('   '.join(''.join('#' if p * TILES_PER_PAGE + y * TILES_X + x in held
                                         else 'o' if p == page and (y, x) in placed else '.'
                                         for x in range(TILES_X)) for p in pages[k:k + 2]))
        return '%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s' % (
            name, page, len(placed), TILES_PER_PAGE, tried, certified, vol.state() if vol else 'more')

    def place_page(self, sc, lat, /):
        """First tile by exhaustive search, then breadth-first over the
        page's tile grid, each tile predicted from its placed neighbours
        (place_tile: the local lattice, or lat where too few are placed)."""
        for ci, cj in ((-96, -96), (-300, -96), (108, -96), (-96, -300), (-96, 108),
                       (-500, -96), (308, -96), (-96, -500), (-96, 308)):
            hit = sc.first_tile(lat, ci, cj)
            if not hit:
                continue
            _, sc.rot, *sc.anchor, counter = hit     # anchor: the first tile's lattice cell [i, j]
            self.page, local = divmod(counter, TILES_PER_PAGE)
            sc.t0 = divmod(local, TILES_X)
            # the walk goes on through tiles that fail (blank, torn, smudged):
            # a tile is predicted from the nearest placed ones, not only from
            # its direct neighbours
            placed, failed, queue = {}, [], [sc.t0]
            for tile in queue:              # the queue grows as it is walked; it is also the set seen
                if not self.place_tile(sc, lat, tile, placed):
                    failed += [tile]
                for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    t = (tile[0] + dy, tile[1] + dx)
                    if 0 <= t[0] < TILES_Y and 0 <= t[1] < TILES_X and t not in queue:
                        queue += [t]                # in place: the walk above sees it
            for tile in failed:                    # once more, with every neighbour placed
                self.place_tile(sc, lat, tile, placed)
            if len(placed) >= 3:
                return placed
        return None

    def place_tile(self, sc, lat, tile, placed, way=None, /):
        """Place one tile; its residual if it is placed, else None.  It is predicted from the
        local lattice: the lattice fitted over the centres of the placed
        tiles within two tiles of it, at residual (0, 0), so the lattice is
        affine piece by piece and follows a keystone or a warp of the page.
        Where fewer than three are placed there, or all on one line, the
        fit gives None and the page's lattice lat is used, at the mean
        residual of the closest ring of placed tiles.  way, for
        decode_tile's retry, takes one prediction only: 0 (False) lat, at the mean
        residual against lat of that ring; 1 (True) the local lattice, and the tile
        is not placed where there is no local fit.  A placed tile is kept as
        (di, dj, the lattice that placed it, its centre as a point of the
        fit: the centre's cell (i, j) in lat's numbering and its pixel, then
        the centre's residual against lat, di and dj, which the retry's lat
        prediction averages; the ordinary fallback averages the residuals
        as placed, each in the frame of the lattice that placed it)."""
        loc = fit_lattice([v[3] for t, v in placed.items()
                           if max(abs(t[0] - tile[0]), abs(t[1] - tile[1])) < 3], None)
        for r in (1, 2, 3, 4):                  # the closest ring that holds placed tiles
            near = [placed[(tile[0] + dy, tile[1] + dx)] for dy in range(-r, r + 1)
                    for dx in range(-r, r + 1) if (tile[0] + dy, tile[1] + dx) in placed]
            if near:
                break
        k = 4 if way == 0 else 0                # the ring's residuals as placed, or against lat
        d0 = (sum(v[k] for v in near) / len(near), sum(v[k + 1] for v in near) / len(near)) if near else (0, 0)
        if way == 1 and not loc:
            return
        L, d0 = (loc, (0, 0)) if loc and way != 0 else (lat, d0)
        dd = sc.place(L, tile, d0, printed_word(self.page * TILES_PER_PAGE + tile[0] * TILES_X + tile[1]))
        if dd:
            # the frame through the lattice (0, 1, 1j) gives the cell numbers, i + j 1j
            c, z = [F[0] + 31.5 * (F[1] + F[2]) for F in (sc.frame((0, 1, 1j), tile, (0, 0)),
                                                          sc.frame(L, tile, dd))]
            o, si, sj = lat                     # z - o - i si - j sj = di si + dj sj, solved
            w, D = z - o - c.real * si - c.imag * sj, (si.conjugate() * sj).imag
            placed[tile] = dd + (L, (c.real, c.imag, z), (w.conjugate() * sj).imag / D,
                                 (si.conjugate() * w).imag / D)
        return dd

    def decode_tile(self, sc, tile, dd, counter, placed=None, page_lat=None, /):
        """The tile's (metadata bit, symbol), or None; dd is the tile as
        placed, and it is read with the lattice that placed it.  A tile that
        fails is decoded again at its residual moved 1/8 cell either way
        along each axis (four tries at most, each gated by the CRC), the
        first that certifies taken: the scan is not affine within a tile,
        and the residual that fits its address sites best can sit at the
        edge of the window that decodes.  Given placed and the page's
        lattice page_lat (read_scan gives both), a tile that fails all five
        is placed once more from the other lattice, with itself left out of
        placed (place_tile: the local lattice if page_lat placed it,
        page_lat if the local one did), and if it places, decoded again the
        same way, once."""
        lat, word = dd[2], printed_word(counter)
        scr = payload_scramble(self.page, TILE * tile[0], TILE * tile[1])
        a, bb = slot_params(counter)
        cells = [NONSITE[(a * j + bb) % SLOTS] for j in range(SLOTS)]   # printed bit j's cell
        for e in ((0, 0), (0.125, 0), (-0.125, 0), (0, 0.125), (0, -0.125)):
            llr = sc.tile_llrs(lat, tile, (dd[0] + e[0], dd[1] + e[1]), word)
            L = [-llr[c] if scr[c] else llr[c] for c in cells]   # printed bit j -> code position j,
            L[SHORT[0]:SHORT[0]] = [0.0] * (SHORT[1] - SHORT[0])   # j + 100 from 2140: the shortened zeros
            L = ldpc_decode(L)
            r = L and certify(L)
            if r:
                return r
        if placed:
            p = {t: v for t, v in placed.items() if t != tile}
            if self.place_tile(sc, page_lat, tile, p, lat is page_lat):
                return self.decode_tile(sc, tile, p[tile], counter)
        return None

# ======================================================== 10. the main loop
def main():
    rx = Receiver()
    while True:
        try:
            line = input('scan (PGM file; empty line ends): ').split()
        except EOFError:
            break
        if not line:
            break
        try:
            print(rx.read_scan(line[0]))
        except Exception as e:
            print('%s: %s' % (line[0], e))
        v = rx.vol
        if v and v.payload is not None:              # complete: take it apart, stop
            p = v.payload
            print('volume complete: %d bytes, SHA-256 %s' % (len(p), sha256(p).hex()))
            n = p[0] + 3                             # the block's first byte, after the count of
            k = n + int.from_bytes(p[n - 2:n])   # d.py's orders, the orders, the block's length; d.ata's
            open('d.py', 'wb').write(d(int.from_bytes(p[n:k]), b'', p[1:n - 2]))   # first byte
            open('d.ata', 'wb').write(p[k:])
            print('d.py and d.ata written; next: python3 d.py FOLDER')
            return
    print('volume not complete: ' + rx.vol.state() if rx.vol else 'no volume found')


main()
