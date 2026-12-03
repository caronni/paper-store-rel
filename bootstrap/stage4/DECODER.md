# bootstrap/stage4/DECODER.md: what d.py is, and how its decoder works (2026-11-02)

This page explains stage 4's d.py: what it takes, what it writes, and the compressor inside it. The model is
strong2 (`bootstrap/r3/arch/dec_strong2.py`) with the arms of the 2026-11-02 sweep, self-primed:
`bootstrap/stage4/arms/dec_r3-union-7p.py` ("union-7p"). The page reads the code; the sweep's numbers are in
`bootstrap/stage4/arms/RESULTS.md` and `bootstrap/stage4/arms/results.jsonl`.

Labels: MEASURED = a row of `arms/results.jsonl` (named by row number and arm) or a line a run printed;
RECORDED = a repo file, named with its path; ESTIMATE = derived, with the derivation. A constant quoted from
the code is RECORDED in the file the section names; a number computed from such constants is marked ESTIMATE
(arithmetic). Row numbers are line numbers of `arms/results.jsonl`.

The measured d.py of row 109 is `arms/tmpl_r2-bare.py` with the DECODER block of `arms/dec_r3-union-7p.py`
put in by the lab's assembler of that time, which also dropped the block's comment lines and the HEAD's 'big'.
The promotion (2026-11-02; the clean-up plan's step 3, README's step 2) promoted the pair as `stage4/d_template.py` + `stage4/d_decoder.py`: the decoder file is
written without 'big', and `make_d.py` now removes only the four seam lines (the markers and `# CODER`,
`# /CODER`) and refuses a decoder that carries 'big'. The d.py it assembles differs from row 109's in the
progress prints (section 1); since d.py is its own primer, that text has its own row, `r3-gen`.

## 1. What d.py takes and does

**The two files.** c.py writes two files from the stage-4 payload: `d.py`, the program as text, and
`d.ata`, the packed tree (RECORDED, `stage4/README.md`, the format section; c.py's side built 2026-11-03 in
`stage3/c.py`, checked byte-exact by `stage3/e2e_c.py`, on 2026-12-01 in both cases,
`build/stage3/e2e/result_c_free_{upper,lower}.json`).
d.py travels through the chain's cm2, cold, at the orders the payload's header names (since 2026-11-03;
the build of record carries the exhaustive search's winner, 0, 1, 2, 3, 5, 8, 12, 16, since 2026-11-09,
at 3,917 B since 2026-12-01 (3,905 B on 2026-11-09), RECORDED, `build/stage4/orders.json`; from the re-pack
of 2026-11-08 the search's 0, 1, 2, 3, 5, 8, 12, 16, 35 at 3,904 B; before it the backward elimination's
winner, 0, 1, 2, 3, 5, 8, 13, 16, `stage4/README.md`). The cm2 block is read by a.py's d(), which c.py
inherits, so its size follows the chain's counting rule; since 2026-12-01 that is the counting rule 2497 (a
weight's prior is 2, the count of the bit seen goes up by 4, the other count is cut to the smaller of itself
and a ninth of itself plus 7; until 2026-12-01 the rule 1142: prior 1, up by 1, a quarter plus 2). d.ata does
not depend on it: d.py's own decoder, below, codes it.
d.py never sees the header; d.ata is the payload's tail as it was.
The finder runs `python3 d.py [folder]` in the folder that holds both.

**d.ata's layout** (RECORDED, `arms/tmpl_r2-bare.py`, `main()`; `r3/arch/derive.py`, `make_encoder()`):

| bytes | field |
|---|---|
| 0-3 | CRC-32 over the decoded stream followed by the six regenerated LDPC tables, big-endian |
| 4-7 | n, the decoded stream's length, big-endian |
| 8- | the coder's bytes, up to 4 trailing zero bytes trimmed (the decoder pads 8 zero bytes) |

Bytes 4 onward are exactly what the derived encoder returns; `unz()` gets `z[4:]`.

**What `main()` does, in order** (RECORDED, `arms/tmpl_r2-bare.py:100-113`):

1. Reads `d.ata` by its bare name, from the current directory.
2. Takes the target folder from `sys.argv[1]`, or asks `folder to unpack into [release]:`, default `release`.
   It refuses a folder that exists and is not empty.
3. Prints `d.py: decoding <len(d.ata)> bytes into <n>, a few minutes per megabyte`.
4. `unz(z[4:])`: decodes the stream (sections 2 and 3).
5. `ldpc()`: regenerates the six LDPC tables.
6. Checks one CRC-32 over the stream followed by the six tables' bytes in rung order. On a mismatch it exits
   with `the CRC-32 does not match; nothing written`.
7. `unpack()` writes every file of the stream, then `put()` writes the six tables.
8. Prints `d.py: <files> files under <folder>; read stage-4-readme.md there`.

**The decoded stream** (RECORDED, `stage4/pack_d.py` ordered() and stream(), `arms/stream_r2-kiss.py`). A table, two lines
per file: the path, then its size in decimal. An empty line ends the table. Then every file's bytes, in table
order. No modes, no times, no directories, no magic word. pack_d's order is every `.py` by path, then `.json`,
then the rest by path; the kiss stream drops the six `ldpc_data/*.json`. `unpack()` refuses bytes left over
after the last file. `put()` refuses a path that starts with `/`, has a `..` component or an empty component,
and makes the parent folders. On the sweep's fixture the stream is 1,749,858 B (MEASURED, row 109).

**The six LDPC tables** (RECORDED, `arms/tmpl_r2-bare.py:44-97`). The rungs r0547, r0550, r0625, r0700,
r0775, r0850 each carry a literal 128-bit seed key, `kb` (info block columns: 35, 35, 40, 45, 50, 55), the
heavy column degree `hd` and the heavy column count `nh`. Per rung:

- `m = 4096 - 64 * kb` parity bits, `mb = m // 64` block rows.
- `words()` is a Philox-style counter generator: a 4 x 64-bit counter `[c, 0, 0, 0]` from c = 1, the key split
  into two 64-bit halves, ten rounds with the multipliers 0xD2E7470EE14C6C93 and 0xCA5A826395121157 and the
  Weyl steps 0x9E3779B97F4A7C15 and 0xBB67AE8584CAA73B; each 64-bit output word yields its low, then its high
  32 bits.
- `draw(n)` is Lemire's draw: `v = word * n`, rejected while the low 32 bits are below `2**32 % n`; it returns
  `v >> 32`.
- `pi` is a Fisher-Yates shuffle of `range(m)` with `draw(i + 1)` from the top.
- The columns: `nh` columns of degree `hd`, then degree 3. For each, `d` block rows and `d` shifts (0-63) are
  drawn until the rows are distinct, no drawn row already carries more than `cap` columns (the ceiling of the
  degree sum over `mb`; the check is before the column is added, so a row can end at `cap + 1`), no
  (row, row, shift difference) pair repeats an earlier column's, and, for each of the 64 lifted columns, the
  `d` sorted permuted positions have every gap between them above 1 and, with `m` appended, the gaps at even
  indices 0, 2, ... below `d` sum above 23 (the gap to `m` counts only when `d` is odd).
- The file `src/holo/receiver/lib/ldpc_data/<rung>.json` gets one line with the eight keys the receiver's
  loader reads: `n_bits` 4096, `z` 64, `k_bits`, `pi`, `heavy_rows`, `heavy_shifts`, `light_rows`,
  `light_shifts`. The lists are `str()` of int lists, which is json's list form; there is no `import json`.

The six tables are 52,144 B (MEASURED, row 109, `crc_bytes`). They sit under the one CRC in d.ata's head and
are not in the stream.

**The CRC** (RECORDED, `arms/tmpl_r2-bare.py:7-13`): CRC-32 of zlib and PNG, reflected polynomial 3988292384
(0xEDB88320), initial value and final xor 0xFFFFFFFF, bitwise.

**Progress prints.** The measured d.py prints the two lines of steps 3 and 8 and nothing in between. The
promoted pair adds two (RECORDED, `stage4/d_decoder.py`, `stage4/d_template.py`, as they stand at this
writing): a percentage every 65,536 positions of `b` (primer included), all on one line, and
`d.py: checking` before the CRC.

**Requirements.** Python 3.11 or newer: `int.from_bytes` without a byte order defaults to big-endian from
3.11, and d.py omits it (RECORDED, `stage4/README.md`, d.py's shape; `r3/arch/derive.py`, `HEADS`). The only
imports are `os` and `sys`; `sys` serves argv only.

**Time and memory.** d.py's whole run on the fixture (decode, tables, CRC, unpack): 389.9 s (MEASURED, row 109, `dec_s`, under load
averages of 90 to 145), about 6.5 minutes for 1,749,858 B. Encode 421.5 s (same row). Memory: no RSS was
measured for any arm (RECORDED, `arms/RESULTS.md`, "What was NOT done"). By allocation the byte tables are
1,366,139,904 B: `T` 537,134,080, `Y` 268,435,456, `mt` 268,435,456, `mt2` 67,108,864, `W` 225,026,048
(ESTIMATE, arithmetic on the sizes in `arms/dec_r3-union-7p.py`). The Python lists `AP`, `AQ`, `A2`
(2,162,688 slots each), `AM`, `I` and `J` come on top, so about 1.4 GB or somewhat more (ESTIMATE). strong2
alone measured 1.36 GB peak on T1 (RECORDED, `r3/arch/README.md`, "How the codec was chosen").

## 2. How the base decoder (strong2) works

Source: `bootstrap/r3/arch/dec_strong2.py`, lines 15-102 (between the markers). Its lineage, from its
docstring and `r3/arch/dec_strong.py`'s: cm1 (cmmix's model with bounded checked tables), plus a word-bigram
context, two APM stages and a halved mixer rate (`dec_strong.py`), plus three changes (`dec_strong2.py`): the
first weight set keyed by min(match length, 3), the third by a 12-bit order-2 hash, table bits k = 28.

### The arithmetic coder

`unz(z)` reads `n` from `z[:4]` and keeps `s = z[4:] + bytes(8)`, the coder's bytes padded with zeros. The
coder codes one bit `y` at a time with a 12-bit probability `p` (1 to 4,095 out of 4,096) that `y = 1`.

- `x1`, `x2`: the low and high bound of the current interval, 32 bits each (`F` = 2^32 - 1). Both start at 0.
- `x`: the 32-bit window of code bytes; `kk`: the next byte of `s` to read.
- Normalisation (lines 78-80): while `x1` and `x2` share their top byte, all three shift left by a byte;
  `x2` takes 255 at the bottom and `x` takes `s[kk]`. At the start this loads `s[0..3]` into `x`.
- The split (lines 81-82): `xm = x1 + (x2 - x1 >> 12) * p`. If `x <= xm` the bit is 1 and the interval
  becomes `[x1, xm]`, else 0 and `[xm + 1, x2]`.

**The encoder** is not written by hand. `r3/arch/derive.py` takes the decoder's text and swaps four parts:
the HEAD becomes `def unz(data): out, n, s = bytearray(), len(data), b''`; the BUF line becomes
`b = bytearray(8) + bytearray(data)`, so `b[i]` is known; the `# CODER` block becomes one that reads
`y = b[i] >> 7 - j & 1`, emits `x2 >> 24` on every shift and narrows the interval the same way; the RET line
returns `out, x1, x2`. `enc()` then appends the shortest tail of 0 to 4 bytes that lands inside `[x1, x2]`,
drops the 4 zero bytes the first shifts emitted (asserted), trims up to 4 trailing zero bytes and prefixes
`n`. The model code is shared text, so encoder and decoder cannot drift.

### The model, per byte

`b = bytearray(8 + n)` holds 8 zero bytes and then the output; `i` runs from 8. Before each byte:

- `c = b[i - 1]`, the previous byte; `c0 = 1`, the partial byte (a leading 1, then the bits so far).
- `h`: the last 7 bytes (56 bits). `h & 65535` is order 2, `h & 16777215` order 3, `h & F` order 4.
- `K`: a bit mask of word bytes (0-9, A-Z, `_`, a-z; ESTIMATE, decoded from the constant). `wh` hashes the
  current word (`(wh + c + 1) * 773`); when a word ends, `wp` keeps it and `wh` is 0.
- `ls`, `pl`: where the current and the previous line start. `r = byte above << 8 | min(column, 40)`; the byte
  above is `b[min(pl + i - ls, ls - 1)]`, clamped to the previous line's newline.
- `H`: the context values. `H[0]`, `H[1]` are unused (orders 0 and 1 are direct). `H[2..4]` orders 2-4,
  `H[5]` the word, `H[6]` the column `r`, `H[7]` order 7, `H[8] = wh + wp * 31337 + 1` the word bigram.
- **Match model.** `mt` (D / 4 = 2^26 uint32) maps a hash of `h` to the last position that followed it.
  `ml` is the match length (0 to 15), `mp` the predicted position. A running match extends (`ml + 1`, capped
  at 15, `mp + 1`); with none, `mp = mt[o]` and `ml = 1` if a position is stored. `mt[o] = i` every byte.
  The hash `h * G >> 22 & (2^26 - 1)` depends on `h mod 2^48` only, so the "order-7" match key is order 6
  (RECORDED, `compressor-exploration/LEVERS-2026-10-21.md:183`; `r3/arch/README.md` still says order 7).

### The tables `T` and their slots

`T` is one array of 16-bit entries: `D = 2^28` hashed entries (k = 28), then 512 for order 0 and 256 x 512
for order 1, addressed directly as `B[0] = D + c0 * 16` and `B[1] = D + 512 + c * 512 + c0 * 16`. An entry is
a 12-bit probability `pt` in the high bits and a 4-bit hit count `nt` in the low bits; all start at 0x8080
(`pt` 2,056, `nt` 0).

At each nibble start (`j == 0` and `j == 4`), for q = 2..8:

- `z = ((H[q] * 16 + q) * 32 + c0) * E & Q`, a 64-bit multiplicative hash (`E` = 0x9E3779B97F4A7C15,
  `Q` = 2^64 - 1) of the context, its number and the partial byte. Only `H[q] mod 2^55` reaches `z`
  (RECORDED, the strong2-contexts lab's RESULTS.md (`bootstrap/compressor-exploration/strong2-contexts/RESULTS.md`, in this tree since 2026-11-09 from branch strong2-contexts at 1ad00a0a, dropped that day), refuters' corrections).
- `t = z >> A << 4` (`A = 68 - k = 40`) picks a bucket of 16 entries; `cz`, the next 16 bits of `z`, is its
  check. Entry 0 of the bucket holds the check; entries 1-15 are the nibble's binary tree.
- The 2-way probe: if `T[t]` is not `cz`, the neighbour `t ^ 16` is tried. If neither matches, the one whose
  entry 1 has the lower count is replaced: check written, entries 1-15 reset to 0x8080 from `Z`.
- `B[q] = t`. Then `cn = 1`, the node index inside the nibble; per bit `X = [t + cn for t in B]`.

### The model, per bit

- **Inputs.** `S` holds 10 stretched probabilities: `st[T[t] >> 6]` for the nine slots in `X`, and
  `st[U[mi] >> 6]` for the match model. `sq` (4,096 entries) is squash: a logistic grown by integer steps
  from `q = 1460000` (20-bit fixed point), mapping a stretch value plus 2,048 to a 12-bit probability.
  `st` (1,024 entries) is its inverse, indexed by a 10-bit probability, giving -2,048 to 2,047.
- **Match input.** `e = b[mp] >> 7 - j & 1` is the bit the match predicts; `mi = ml * 2 + e` indexes the
  StateMap `U` (32 entries, 16-bit probabilities from 32,768), with hit counts `V` capped at 30.
- **Mixer.** `W` holds 32-bit weights in rows of 10. Three rows are summed: `w` selected by `c0` and
  `min(ml, 3)` (1,024 rows), `u` by `c` and `c0` (65,536 rows), `v` by a 12-bit hash of order 2 and `c0`
  (1,048,576 rows). `d = sum((W[w+q] + W[u+q] + 2 W[v+q] + 65536) * S[q]) >> 18`: `v` counts twice, and the
  offset 65,536 starts every weight at 0.25 (ESTIMATE, 65,536 / 2^18). `dd` is `d` clamped to +-2,047 plus
  2,048; `pm = sq[dd]` is the mixer's probability.
- **APMs.** Two maps refine `pm`. Each context has 33 buckets over the stretch domain (`dd >> 7`); `wa =
  dd & 127` interpolates between bucket and bucket + 1. `AP` is keyed by order 1 (`c * 256 + c0`), `AQ` by a
  16-bit hash of order 3 without `c0` (the code; `dec_strong.py`'s docstring says "+ partial byte"). Both
  start as the identity (bucket b at squash of b x 128, in 16 bits).
- **Final blend.** `p = (2 pm + 3 AP + 3 AQ) >> 3`, clamped to 1-4,095. The coder then decides `y`.
- **Updates.** The nearer APM bucket (`a + (wa >> 6)`) moves 1/64 of the way to `y`. Each slot in `X`:
  `pt += (4096 y - pt) * R[nt] >> 16`, `nt` up to 15, with `R[j] = 655360 // (10 j + 12)`: a rate of about
  0.83 on the first hit and 0.06 at 15 (ESTIMATE, R[0] = 54,613 and R[15] = 4,045 over 65,536). `U[mi]`
  likewise with `R[V[mi]]`. The mixer: `g = 4096 y - pm` (the error of the mixer's own output, not of `p`),
  and `S[q] * g >> 11` is added to the weight of each of the three rows (the halved rate of `dec_strong.py`).
- `c0` and `cn` take the bit; a mismatch zeroes `ml`. After 8 bits `b[i] = c0 & 255`.

## 3. What union-7p adds to strong2

Source: `bootstrap/stage4/arms/dec_r3-union-7p.py` (docstring lines 1-20, block lines 22-199). Each arm's price
is what removing it alone cost, from round 3 (RECORDED, `arms/RESULTS.md`, "The price list" and "Union-7 and
its re-tests"). Most prices are on union-6 (row 78, 201,758 B), which is union-7 without the second match
model; the rest are on union-7 (row 107) or union-5 (row 77), as named. A positive price means the arm pays.

**Token context** (`kw`, `tk`, `tw`; H[16]). `kw` maps the word hash of 37 Python keywords to ids 4-40
(ESTIMATE, counted from the list). When a word ends, `tk` takes its id, or `tw` (1 name, 2 number by its first
byte); every other non-word byte above space (as `128 | c`) and newline (as 3) is pushed as an event; `tk` keeps 24 bits, three events.
`H[16] = tk * 31337 + wh`. Price with H[21]: +3,255 B (row 81).

**Indirect contexts** (`I`, `J`; H[13], H[14]). paq8's indirect model: `I[order 2]` holds the two bytes that
last followed that context, `J[20-bit hash of order 3]` likewise. `H[13] = I << 8 | c`, `H[14] = J << 16 | I`.
Price +776 B (row 83).

**Bit histories** (`Y`, `M`, `N`). `Y` is a byte per hashed `T` entry (`D` bytes), reset with its bucket. For the order-3 slot
`X[3]` and the word slot `X[5]` it keeps `n0`, `n1` (counts of 0s and 1s, 0-7; the opposite count above 2 is
roughly halved, `(n + 2) >> 1`) and the last two bits. `Y << 4 | nt` indexes two StateMaps in `M` (2 x 4,096)
with counts `N`: two mixer inputs. Price +4,622 B (row 79).

**Bracket stack** (`kb`; H[11]). Unclosed `( [ {`, at most 15; the matching closer pops. `H[11]` packs the two
innermost, the depth and `c`. Price +4,890 B, with H[21] and sy falling back to `pn` (row 82).

**Fourth mixer weight set** (`sy`, `vy`). A 12-bit syntax state, `min(nd, 15) << 8 | min(len(kb), 15) << 4 |
cl << 3 | f << 2 | string class` (0 code, 1 string, 2 comment), selects a fourth row with `c0`, added once to
the sum. Price +2,484 B (row 80).

**Indent** (`nd`, `pn`, `cl`, `f`; H[9]). Leading spaces of this line and of the last non-blank one, whether
that line ended in `:`, still-in-indent; `H[9]` packs them with `c`. Price +2,376 B (row 84).

**Line start** (`fw`, `fz`; H[10]). The hash of the line's first word, frozen after it, with order 2:
`fw << 16 | h & 65535`. Price +996 B (row 85).

**Shape** (`sh`; H[12]). The last 10 byte classes (letter as 97, digit as 48, other bytes as themselves),
folded mod `P = 2^61 - 1`. Price +1,117 B (row 86).

**Column contexts** (H[6], H[15], H[20]). The base's `r` stays (+248 B on union-6, row 101; +256 B on union-7,
row 106). `y3` adds left byte, byte above and byte above-right (+412 B, row 92). H[20] is
`min(column, 63) << 8 | c`, column x order 1; reverting it with the shape window of 7 costs +695 B (row 98).

**String and comment state** (`sf`, `ke`, `qd`). `sf`: 0 code, 1 `'`, 2 `"`, 3 triple quote, 4 `#` comment;
backslash escapes; a single-line string (`'` or `"`) ends at newline. It is folded into orders 2-4 as `fs = sf << 40`. The whole
state, fold and sy bits, is worth +931 B (row 94). Why the fold: the lab's fold variant was the best single
arm on Python and the worst on Markdown, prose apostrophes opening "strings" (RECORDED, the strong2-contexts lab's RESULTS.md (`bootstrap/compressor-exploration/strong2-contexts/RESULTS.md`, in this tree since 2026-11-09 from branch strong2-contexts at 1ad00a0a, dropped that day));
this stream is Python. The fold beat strflag-4's own context: -140 B on union-1 (round 2, r2-strflag-fold) and
-99 B on union-5 (row 90).

**Hashed long orders** (`hh`; H[17..19]). `hh` keeps 24 bytes; orders 12, 16 and 24 are folded mod `P`.
Price +3,227 B (row 91).

**The APM stage** (`AM`, `A2`, `AQ` with `c0`). `AQ` gains `c0` in its order-3 key; `A2` is order 2 with
`c0`; `AM` is keyed by the match state `mi` and `c0`. The blend is `(4 pm + 3 AP + 3 AQ + 3 AM + 3 A2) >> 4`.
Price +133 B on union-6 (row 93), +142 B on union-7 (row 105).

**Second match model** (`mt2`, `mq`, `mr`; `U[32..63]`). Keyed by `H[18]`, the hashed order 16, into 2^24
slots; a candidate counts only if the 16 bytes before it equal the 16 before `i`. Its input is
`U[32 + mr * 2 + e2]`. Price +361 B on union-5 (row 89); adding it to union-6 gives union-7, -338 B (ESTIMATE,
rows 78 and 107). `RESULTS.md`'s round 3 said "the hashed order 12"; the code keys order 16 (corrected there 2026-11-02).

**Order-2 key of the first match model.** `mt` is keyed by `(h & 65535) * E >> 38`, order 2. Back to the long
key it costs +307 B on union-7 (row 108). Inside union-6, without mt2, the long key gained 122 B (row 100):
the pair is worth more than either.

**Probe, counts and histories** (nexcap4). Three changes, priced together at +1,392 B (row 95): the 4-way
probe (`t`, `t ^ 16`, `t ^ 32`, `t ^ 48`, replacing the lowest entry-1 count), StateMap counts to 60, and
the `n0`/`n1` histories in place of plain 8-bit ones. Why 4 ways: at k = 25 the 256 KiB screens were 1-way
37,122, 2-way 36,697, 4-way 36,638 and 8-way 36,622 B (MEASURED, round 2 screens); 8-way was named, not
screened at k = 28.

**The rate.** `R = 655360 // (15 j + 12)` for j in range(61), slower than the base's `10 j + 12`, shared by
`T`, `U` and `M`. Reverted together with sy's bracket depth (back to `pn`): +999 B (row 97). Alone it
screened -8 B at 256 KiB (round 2, r2-mix-r-fast).

**Token x bracket** (H[21]). `(tk << 4 | len(kb)) * 31337 + wh`. Price +430 B (row 96).

The base's own contexts were priced the same way on union-6: word hash H[5] +8,319 B (row 99, its bit history on
`X[5]` removed with it), match model +2,133 B (row 103, with `AM`, `w` keyed by `c0` alone and the blend's `AM`
share moved to `pm`, `p = 7 * pm`), order 7 +945 B (row 102), word bigram +800 B (row 104). Within what was measured, no
removal gains on union-7 (RECORDED, `arms/RESULTS.md`, "Union-7 and its re-tests").

**The mixer.** 22 slots (`B[0..21]`: orders 0 and 1 direct, 20 hashed) + `U[mi]` + `U[m2]` + the two
bit-history StateMaps = 26 inputs. Four rows summed (`w`, `u`, `v` twice, `vy`), offset 655360 // 26 =
25,206. W has 2,163,712 rows x 26 x 4 B = 225,026,048 B (RECORDED, docstring).

### Self-priming

Union-7p is union-7 with four changes to the text (RECORDED, docstring; `arms/RESULTS.md`, round 3 Method):

1. `L = open(__file__, 'rb').read()` after the HEAD: the file's own text.
2. BUF `b = bytearray(8) + L + bytearray(n)`: the primer sits before the output.
3. In the bit loop, `y = b[i] >> 7 - j & 1` while `i < 8 + len(L)`, else the CODER block.
4. RET `return bytes(b[8 + len(L):])`.

During the primer the model runs and learns with known bits and nothing is coded; `x1` and `x2` stay 0.
`b[i] = c0 & 255` rewrites each primer byte with itself, and both match models index `b`, primer included.
The primer is `L`, not `t`, because `t` is the slot and the keyword hash, rebound before and inside the
byte loop. `derive.py` knows the two primed forms (`BUFS`, `RETS`) and runs the derived encoder with
`__file__` set to the decoder's path, so it primes on the same text. In d.py, `__file__` is d.py: the primer
is the whole assembled d.py: 12,876 B for row 109's, 13,004 B for the generator's (MEASURED, rows 109 and 110, `d_py_bytes`).

The gain is -463 B against union-7 (d.ata -498, cm2 +35; rows 107 and 109); about 3 s of time (ESTIMATE,
`arms/RESULTS.md`). The price is a dependency: d.py decodes only the d.ata encoded against its exact text.
An edited d.py decodes garbage, caught by the CRC or by an IndexError (RECORDED, `arms/RESULTS.md`). So the
promoted `d_decoder.py` is the one text pack_d encodes with.

### Totals

| decoder | row | stream B | d.ata B | cm2(d.py) B | total B |
|---|---|---|---|---|---|
| strong2 (`r3/arch/dec_strong2.py`) | 1, base | 1,831,071 | 249,589 | 2,439 | 252,028 |
| union-7 | 107 | 1,749,858 | 197,545 | 3,875 | 201,420 |
| union-7p | 109 | 1,749,858 | 197,047 | 3,910 | 200,957 |
| the generator's d.py (`stage4/d_decoder.py` + `d_template.py`, the prints added) | 110, r3-gen | 1,749,858 | 197,045 | 3,946 | 200,991 |
| the release (`build/stage4/stage4.json`, 2026-11-02) | - | 1,752,141 | 197,603 | 3,946 | 201,549 |
| the release at the elimination's orders (`build/stage4/stage4.json`, 2026-11-03) | - | 1,752,141 | 197,603 | 3,908 | 201,511 |
| release 2 at the search's orders (the run of 2026-12-01, `build/stage4/stage4.json`) | - | 1,740,930 | 197,393 | 3,917 | 201,310 |

All MEASURED. Row 1 runs on the full stream with the tables inside and `d_template.py` of 2026-11-01; rows 107
and 109 run on the kiss stream with the tables regenerated by d.py. So -51,071 B (-20.26 %, ESTIMATE,
arithmetic) is the model and the regeneration together. d.ata is 11.26 % of the stream for union-7p and
13.63 % for strong2 (ESTIMATE, arithmetic). cm2(d.py) is at the chain's orders 0, 1, 2, 3, 4, 6 in every row
but the last two: the release of 2026-11-03 uses the backward elimination's orders (0, 1, 2, 3, 5, 8, 13, 16),
and that of 2026-12-01 the search's (0, 1, 2, 3, 5, 8, 12, 16). Every cm2(d.py) but the last is under the
chain's counting rule 1142; the last is under 2497, under which the elimination's orders give 3,920 B and the
chain's 3,964 B (RECORDED, `build/stage4/orders.json`, the search's baselines). The re-packs of 2026-11-08 and
2026-11-09 have no row. The payload is total + the
header: 2 B until 2026-11-02, 3 + n B since 2026-11-03 (11 B at the eight orders); 2 pages hold 216,985 B (RECORDED,
`stage4/README.md`). Rows 107 to 110 ran on the sweep's fixture (1,749,858 B); the release rows of 2026-11-02 and
2026-11-03 ran on the tree of paper-store-rel 9c906f86, after the readme and the driver were edited, and the row
of 2026-12-01 on the tree of the run of 2026-12-01 for release 2 (142 files, the analyzer cut to five commands;
`stage4/README.md`, State, 2026-12-01), all with the same d.py as row 110. That row is the run of 2026-12-01;
release 2 carries these documents themselves, so its tree is not that run's tree, and a generation on
release-2-export gives the same stage-4 payload, which does not depend on the release's commit (shown on
2026-12-02 by a trial in a release checkout, its tree cut from another commit than the run's, with the payload
cd3f4290c796; stage 4 made again from commit e723c6ef on the run's tree gave it too; `stage4/README.md`).

## 4. Where the numbers and the files are

- `bootstrap/stage4/arms/RESULTS.md`: round 1 (every arm against strong2, the union path to union-1), round 2
  (the knobs, the LDPC regeneration, the greedy drop, union-2 to union-5, d.py's bare shape), round 3 (the
  price list, union-7, self-priming).
- `bootstrap/stage4/arms/results.jsonl`: one row per measure, 110 rows; `run.py table` renders them.
- `bootstrap/stage4/arms/dec_*.py`: every arm's decoder, with its docstring; `tmpl_*.py`, `stream_*.py`: the
  templates and streams.
- `bootstrap/compressor-exploration/strong2-contexts/RESULTS.md` (in this tree since 2026-11-09, landed from branch
  strong2-contexts at 1ad00a0a before that branch was dropped; its lab/ copy under arms/ was cleaned out 2026-11-02): the strong2-contexts lab of 2026-10-31, where indent, line start,
  bracket, strflag, shape, indirect, bithist, mixsel and column2 were first measured.
- `bootstrap/r3/arch/`: strong2's origin. `dec_strong2.py`, `dec_strong.py`, `dec_cm1k24.py`, `derive.py`;
  `README.md` ("The container", "How the codec was chosen").
- `bootstrap/compressor-exploration/LEVERS-2026-10-21.md`: strong2 examined from outside (§2), the match key
  finding, the APM-with-c0 lever.
- `bootstrap/stage4/README.md`: the stage, d.py's shape, the format.
