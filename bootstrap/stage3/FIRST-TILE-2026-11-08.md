# FIRST-TILE-2026-11-08: why c.py did not read the 90 % print, and what would (2026-11-08 night to 09)

The record of one evening's question. The owner printed the compact vector
print of 2026-11-08 at 90 % as well as at 100 % and scanned the first
stage-4 page (the first of the two pages c.py reads, c3-k-r0547@35x24) of
both at 600 dpi on a SANE flatbed (docs/EXPERIMENT-LOG.md, 2026-11-08):

| scan (scratch/typed-11-08/, not in git) | print | cell pitch | c.py | holo3 |
|---|---|---|---|---|
| stage3p1-600dpi.pgm, 35,809,701 B, sha256 `ad4b736be95dfe86…` | 100 % | 3.003 px | read: lattice 3.009 px, 840 placed, 767 of 767 after 768 decoded, volume complete, d.py and d.ata byte-exact | not run |
| stage3p1-600dpi-vec.pgm, 35,809,701 B, sha256 `af4f6cd90016de6e…` | 90 % | 2.709 px | not read: estimate 27.01 px, all 29 rungs "no tile placed", "no tile address found" | read at `--dpi 540`: 770 of 840 tiles certified against 767 needed, payload 201,817 B sha256 `acc3edcb584310e5…`, byte-equal to the typed chain's d.py + d.ata; refused at `--dpi 600` (the survey's pitch against the declared row) |

Neither reader found the pitch blind: holo3 was handed it (540 dpi declares
2.7 px) and only checks the declaration against its survey; c.py has to
find it with its ladder and failed. The question of the evening was where
c.py fails, what the minimal fix is, what it costs in code and time, and
whether true BCH decoding is prohibitive. Every number below is measured
on the two scans by the scripts under `lab/first_tile/` (their logs
beside them); nothing in c_readable.py, c.py or the chain was changed,
nothing printed, nothing scanned. The payload's size and hash above are
the owner's stage-4 run (bootstrap/stage4/README.md; EXPERIMENT-LOG
21:58 to 22:01).

## 1. Where c.py fails: Scan.first_tile, and only it

The probe (`lab/first_tile/probe.py`) runs c_readable.py step by step at
one trial pitch and prints what the minified c.py hides.

**The ladder is not the cause.** c.py given a single rung at the true
pitch, 2.709 px, fails exactly as the ladder did: a lattice, no tile
placed, no address (the copy differs from c.py in that one line, run
2026-11-08 22:18). The nearest rungs, 2.80 (+3.3 %) and 2.59 (−4.4 %),
were inside the record's capture range anyway.

**The lock works.** Scan.track finds the true lattice at 4 of the 9 seeds
(pitch 2.69 to 2.72 px, angle −0.01 to −0.14 degrees, holo3's numbers:
survey 2.709, poses 2.71 to 2.73, 180-degree turn, no mirror). The coarse
sweep's contrast ratio is marginal on this print, 1.15 to 1.26 against the
gate of 1.2, so 5 seeds are refused (plain print: 8 of 9 seeds, 1.13 to
1.35); the ring walk keeps 47 of 53 points within 0.3 cell (plain: 60 of
66).

**first_tile fails at every block.** At each of place_page's nine block
offsets the 192 x 192 cells are read hard (one threshold at the mean of
the 10th and 90th percentiles, the page lattice, no sub-cell residual) and
a tile is accepted only if its 5 pads and 18 counter bits read exact and
at most 13 of its 100 sites are wrong; the BCH word's distance is used to
confirm, never to correct. An oracle over all positions, rotations and the
1,680 tile words of pages 0 and 1 (numpy) shows what was there:

| | plain print | 90 % print |
|---|---|---|
| true tile in each block, sites wrong of 100 | 3 to 16 | 7 to 22 (22 is the oracle's noise floor over 110 million candidates; two blocks had no readable tile, see section 2) |
| of the 23 bits first_tile needs exact, wrong | 0 to 5 | 2 to 6 |
| blocks where first_tile accepts a tile | 1 of 9 (block (−96,−96): 3 wrong, 0 of 23) | 0 of 9 |

**Everything after it works on this scan.** Given the oracle's tile:
place() finds it with 6 of 100 sites wrong at residual (+0.06, 0) (gate
20; plain: 4 wrong), place_page's walk places 840 of 840 tiles in 3 s,
decode_tile certifies the first 16 of 16 in 1 s. The diagnosis of the
evening (bootstrap/EXPERIMENT-LOG 21:58 entry's "did not resolve") is
therefore: one function, first_tile, whose exactness requirement is a
one-in-ten to one-in-twenty-five event per tile at this print's hard-read
error rate (0.87^23 = 4 %, 0.84^23 = 1.8 %; four same-phase tiles a
block, nine blocks), and which the plain print passed on one block of nine
by the same arithmetic (0.9^23 = 9 % a tile).

The print's side: its cell edges sit less tightly on one lattice phase
than the plain print's (the resultant of the edge phases along rows 0.175
against 0.280, ideal about 0.8; the smaller pitch alone would give about
0.21), as a 600 dpi engine laying 2.709 dots a cell instead of 3 would do;
the edge estimate's 27.01 px is the ten-cell beat of that resampling
(experiments/047, the appendix of 2026-11-08). Inside the data area both
scans are equally dark (46 against 49 % of pixels dark).

## 2. The second cause: the page lattice drifts across a block

`lab/first_tile/probe2.py` reads each block as first_tile does and also
as a 256-cell block, and scores the 3 x 3 complete tiles of one phase
against their known words. On the 90 % print at the page lattice the nine
squares of the block centred on the lattice origin read 10, 28, 38 / 17,
17, 45 / 45, 39, 48 sites wrong: good at the origin, random two tiles
away. Two of the nine blocks read at random at every square. The page
lattice from this seed is 2.7072 by 2.6942 px against holo3's 2.715 (−0.3
and −0.8 %); on the plain print the nine seeds' lattices spread from
3.0058 to 3.0337 px, 1 %. A quarter of a page from the origin, 0.5 % of
pitch is more than half a cell. Today's first_tile survives this because
its 128 x 128 position scan absorbs whole cells; the fractional remainder
is what spreads the true tile's error from 7 to 22 % block by block, and
it is why the block nearest the origin always reads best. The lock's
precision is a property of the ring walk's few points at large radius and
of Scan.phase's gate (the same 1.2) on this print; it was not pursued
further here.

Refinements of the lattice before the hard read, all with functions c.py
already has (Scan.phase, fit_lattice), measured as the mean number of
wrong sites over the true squares of all nine blocks:

| read | 90 %: mean wrong | 90 %: blocks the BCH scheme Et yields | plain: mean wrong | plain: Et | cost |
|---|---|---|---|---|---|
| page lattice, as c.py reads | 32.0 | 6 | 15.3 | 7 | |
| origin moved by Scan.phase at the block centre (shift) | 23.7 | 6 | 12.1 | 9 | +50 coded B, 0.02 s a block |
| refit over three rings of Scan.phase (32, 64, 96 cells), track's gates (block) | 19.1 | 9 | 13.3 | 8 | +217 coded B as prototyped with its gate options (+172 without them), 0.6 s a block |
| the same with contrast 1.1 and misses to 0.45 cell (block2) | 12.0 | 9 | 13.5 | 9 | the same |
| block2 with track's final outlier drop (block3) | 12.2 | 8 | 13.8 | 9 | the same |

The origin shift is safe and nearly free. The refit is the big lever on
the 90 % print and not yet sound: with track's gates it keeps 4 to 14 of
25 points there and its pitch swings by up to 0.75 %; with the loose gate
it keeps 17 to 25 points and is consistent on the 90 % print, but on the
plain print it misassigned a ring by one cell on 3 of 9 blocks (pitch
−0.68 %, 23 of 25 points kept, the squares at 38 to 50 wrong) and the
final outlier drop did not cure that. Its unwrapping (which cell a measured
phase belongs to, at radius 96 with a 0.5 % pitch error) has to be
designed before it is a candidate.

## 3. The candidate fixes, measured

Blocks of 9 that yield a first tile at the page lattice, c.py's read as it
stands ("truth": a tile the scheme would accept exists; the pure-Python
prototypes in probe2.py found the same ones, except D and E whose
phase-vote floor missed some). Coded bytes are the cm2 price of the whole
minified c_readable.py with the scheme's functions appended, against the
same with today's loop appended (`sizes.py`, python-minifier with globals
renamed, the typed chain's b.py of 2026-11-08 as primer, orders
0,1,2,3,4,6; base 15,690 B minified, 6,275 B coded; the committed
sizes.log prices the lab copies, whose refit and BCH-scan functions carry
the options of the last runs; the scratchpad run of the same night priced
the plain forms at +172 and +327). Seconds a block are
this machine's (Python 3.15.2 free-threaded; today's search 0.05 s, the
192-cell read 0.05 s, the 256-cell read 0.08 s).

| scheme | 90 % | plain | coded B | s a block |
|---|---|---|---|---|
| A today: 5 pads and 18 counter bits exact, <= 13 wrong | 0 | 1 | 0 | 0.05 |
| B the low 11 counter bits only (the volume has 1,680 tiles; caps c.py at 2,048) | 2 | 2 | +3 | 0.05 |
| C Chase: the 5 or 6 least confident of the 23 info bits tried both ways | 3 / 3 | 6 / 6 | +76 | 1.0 / 2.7 |
| D nine readings of one phase in a 256-cell block, pads as a 45-bit vote, each reading a hypothesis verified over 900 sites | 2 | 6 | +175 | 0.1 |
| E true BCH at the nine squares after the pad vote | 6 | 9 | +493 | 0.1 |
| Es BCH inside today's scan, pads exact, candidates ordered by the 7 high counter bits | 5 | 3 | +352 (+327 before the one-pad option was added to the same function) | 0.2 |
| Et as Es with one wrong pad allowed, the pad misses leading the order | 6 | 7 | +352, the same code | 0.4 to 1.1 |
| E4 the ceiling of a 192-cell block: any complete tile with <= 13 wrong | 6 | 7 | | |

What the columns say:

- **Tolerance on the known bits alone does not reach it.** The pads are 5
  of the 23; the other 18 generate the word, so for them there is no
  tolerance, only alternatives. B's seven known-zero bits buy two blocks
  for three bytes and cap the volume.
- **The easier sites help partly.** Chase works where the wrong info bits
  are the marginal reads; the rank of the worst wrong info bit by
  confidence (`cover` in the logs) was mostly 10 to 20 of 23 on both
  prints, so 5 or 6 loose bits catch a third to two thirds of the blocks
  at ten times BCH's time.
- **The 45-bit pad vote is not a phase finder on this print.** The true
  phase's vote was 29 to 39 of 45 against a best wrong of 32 to 35, so D
  and E as prototyped (floor 33) found fewer blocks than their truth
  columns; the drift of section 2 is why the far squares' pads vote
  wrong. Ordering the candidates and letting the decoder arbitrate (Es,
  Et) avoids a vote altogether.
- **Et reaches the ceiling of the 192-cell block on both prints**, and it
  passes the first block tried on both (the block at the lattice
  origin), which is all first_tile needs. Its decode count: the true tile
  is usually among the first 3 to 40 candidates decoded of about 8,000
  to 8,800 that pass the one-wrong-pad filter; the worst seen was 1,262.
  With the origin shift it yields every block on the plain print.
- **True BCH is not prohibitive.** The decoder (the GF(2^7) tables for
  x^7 + x^3 + 1, 26 syndromes, Berlekamp-Massey, Chien over the 100
  positions) is 0.21 ms a word with 10 errors, 0.24 ms a random word;
  with the pads required zero after correction it accepted 0 of 100
  random words; it corrected 200 of 200 words with 12 and with 13 errors
  and refused or miscorrected 200 of 200 with 14 (self-test in
  probe2.py). Its code is about 25 readable lines; with the ordered scan
  +352 coded bytes (+327 without the one-pad option), 5 to 6 % of c.py's
  coded size, where the edge estimate (card 5.8) cost +544. c_readable.py's section 5 says the receiver
  "never has to decode" a word; that sentence would go.

**The pick, as stated to the owner on 2026-11-09:** Et with the origin
shift: about 400 coded bytes, under a second a block, every block on the
plain print and the first block on the 90 % one. Not landed; the fix is
designed at the step that owns it. Open beside it, in order of value: the
refit's unwrapping (section 2); first_tile's block offsets, which could
hug the origin, where the read is always best; Scan.track's and
Scan.phase's contrast gate of 1.2, which refused 5 of 9 seeds here and
starves any refit of points; WORD_T's role once the decoder corrects (the
13-error gate at the true tile failed 3 of 9 blocks on the 90 % print at
the page lattice).

## 4. The code

From `lab/first_tile/probe2.py`, in c_readable.py's names (ROT, SITES,
WORD_SCRAMBLE, printed_word). `sites_of(k)` is first_tile's `off` for
rotation k. The decoder works on the 100 descrambled bits, bit i the
coefficient of x^i, as printed_word builds them.

```python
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


def search_bch_sorted(g, maxmiss=0):
    """first_tile's scan and its pad filter kept (maxmiss wrong pads
    allowed); the candidates are ordered by pad misses, then by how many
    of the word's seven high counter bits (zero below 2,048 tiles) read
    as one, and BCH-decoded in that order; the first word that decodes
    with zero pads gives the tile.  maxmiss 0 is Es, 1 is Et."""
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
```

In c_readable.py this would replace first_tile's inner loop (the exact
pads, the raw counter, `err <= WORD_T`) by the collection, the sort and
the decode loop above, with g from the same hard read, `sc.first_tile`
returning `(err, k, ci + R, cj + C, counter)` as now so place_page is
untouched; shift_lattice is two lines at the top of first_tile with the
lattice it is given. The probe's other prototypes (search_low11,
search_chase, search_nine, search_bch with the pad vote, block_lattice)
are in probe2.py as measured, not proposed.

## 5. Files, reproduction, what is not done

- `lab/first_tile/probe.py SCAN PITCH LABEL`: section 1's probe (the lock
  verbose at the nine seeds, the oracle and first_tile at the nine
  blocks, place() and the walk from the oracle's tile). Logs:
  `probe-vec.log`, `probe-plain.log`.
- `lab/first_tile/probe2.py SCAN PITCH LABEL`: sections 2 and 3 (every
  scheme's truth and prototype at every block under the five reads, the
  BCH self-test and timing, the refits' points and pitches). Logs:
  `probe2-vec.log`, `probe2-plain.log`.
- `lab/first_tile/sizes.py PRIMER_B_PY`: the size table; `sizes.log` under
  scratch/typed-11-08/b.py (3,512 B, sha256 `351d686f134efe23…`, the
  chain's b.py of the all-out run).
- The inputs are the two scans named at the top, in scratch/ (gitignored);
  the labels used were `vec` (90 %) at 2.709 and `plain` (100 %) at 3.003.
  The scripts load c_readable.py as it is in the tree (sha256
  `b17c7f1a72ebfa42…` on 2026-11-09) with its trailing main() left out.
- Not done: no change to c_readable.py, c.py or the chain; no run of
  make_c; the refit's unwrapping; the 2,048-tile cap of B is not taken;
  the one-wrong-pad filter's false-acceptance on real pages is bounded
  only by the self-test's 0 of 100 random words and place_page's rule
  that a first tile must lead to three placed.
