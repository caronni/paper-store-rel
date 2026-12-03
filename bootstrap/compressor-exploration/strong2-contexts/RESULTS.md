# strong2-contexts: source-code contexts in strong2 (2026-10-31, worktree strong2-contexts at b3077a34)

Labels: MEASURED = run in this lab on the named sample; RECORDED = a repo file, named with path and line;
ESTIMATE = derived, with the derivation given. Machine: machine 1, 10 cores, 64 GB; Python 3.14
free-threading at `env/bin/python`. Every size below is a row of `results.jsonl`
(`arms.py table` renders it); every row names its decoder by `dec_sha` (sha256[:12] of the file).
Nothing here is adopted, promoted or printed; nothing outside this directory was changed except one row
in `../README.md`'s "What is where" table and the gitignored samples under
`bootstrap/build/compressor-exploration/strong2-contexts/samples/`.

## The question

Do source-code contexts pay in strong2, the archive decoder (`bootstrap/r3/arch/dec_strong2.py`), and by how
much? These are the owed A/Bs of `docs/TODO.md:280-287` ("source-code contexts in strong2 (ruling 31(c)), the
strong2 A/Bs (bit-history counter, indent / line-start / identifier contexts, identifier dictionary)") and of
RECORD ruling 31(c) (`bootstrap/RECORD-2026-10-20.md:803-806`: "a source-code-aware strong2 (indent, column, line
start and identifier contexts; each 1 % ≈ 0.15 archive page; candidate to measure, no promise)").

Answer, in one line: on Python they pay, -6.36 % on py1M and -8.30 % on py4M for the union of nine arms
(MEASURED); on Markdown about -1 % (MEASURED); the price is +2,260 characters of decoder and about 2.1x the
time (MEASURED ratio, not controlled; see the combo's 'Time' bullet).

## Method

- **The mould.** An arm is a copy of `dec_strong2.py` with the model changed. `bootstrap/r3/arch/derive.py` derives
  the encoder mechanically from the text between `# BEGIN DECODER` and `# END DECODER`, replacing the HEAD line
  (`n, s = int.from_bytes(z[:4], ...`), the BUF line (`b = bytearray(8 + n)`), the RET line
  (`return bytes(b[8:])`) and the `# CODER` .. `# /CODER` block. So an arm's encoder cannot drift from its decoder;
  those four parts must stay byte-identical, and a refuter diffed each kept file against the base to check it.
- **Round trips.** `arms.py quick` encodes the first 64 KiB of py1M and of md1M with the derived encoder and
  decodes with the arm's own `unz`; a decoder that reads `b[i]` or later passes the encoder and fails here. Every
  variant passed quick on both slices before it was measured (builders' returns). A refuter then ran
  `arms.py verify` (full 1 MiB encode + decode + byte compare) on the best file of every arm; all OK, all outputs
  equal to the rows (table below, column "verified").
- **Cost.** `arms.py` counts the characters and lines of the DECODER block (`chars`, `lines`; base 3,952 / 89);
  `dchars` / `dlines` are the change against the base. The docstring is outside the block and costs nothing there.
- **Samples** (`samples.py`, built at b3077a34, `bootstrap/build/compressor-exploration/strong2-contexts/samples/samples.json`):
  ustar of the commit's tracked members of one extension, path order, each member capped at 128 KiB, truncated.

  | sample | bytes | members | sha256[:12] | base strong2 out (MEASURED) | base enc s |
  |---|---|---|---|---|---|
  | py1M | 1,048,576 | 40 | 10e6746451e0 | 183,077 | 82.0 |
  | md1M | 1,048,576 | 27 | 147623d46cda | 233,713 | 83.5 |
  | json1M | 1,048,576 | 42 | cb29023a41e7 | 130,541 | 79.9 |
  | py4M | 4,194,304 | 266 | 1639ff21a7dd | 653,865 | 332.1 |
  | T1_1MB | 1,048,576 | 16 (all `.md`, the last cut) | a87750d66cd4 | 255,244 | 84.0 |

  The base rows are `results.jsonl` rows 1-5 (`dec_sha` a56f3c2ce3b5, the file at b3077a34). T1_1MB is the first
  MiB of the T1 tar at 2115a595; its 16 members are all Markdown (MEASURED by listing the tar here), so it is a
  prose sample, not a mixed one. It is NOT byte-identical to archive-14-pages' T1_1MB (sha 13a01975..., RECORDED
  `../README.md:97`, strong2 255,569 B there); `samples.py`'s docstring said so at first and was corrected after
  this writing; see the paq8l section.
- **Phase rule.** Single arms were measured on py1M and md1M only (ten builders ran at once; about 1.4 GB per
  encode). Only the combo was measured on all five samples.

## Every arm and variant against the base (py1M 183,077 B; md1M 233,713 B)

All sizes MEASURED (`results.jsonl`). "enc s" is the wall time of the 1 MiB encode inside `arms.py measure`
(py1M / md1M); these ran at load averages of about 135 to 195 (builders' returns) and are NOT comparable with the base's 82-84 s or
with each other (bracket and bracket-4, near-identical code, took 216 s and 123 s). "verified" = the refuter's
full `arms.py verify` on py1M: encode / decode seconds, round trip OK, output equal to the row.

| arm (file stem) | py1M B | Δ py1M | md1M B | Δ md1M | Δ sum B | dchars / dlines | enc s | file | verified |
|---|---|---|---|---|---|---|---|---|---|
| dec_indent | 181,549 | -1,528 (-0.83 %) | 233,783 | +70 (+0.03 %) | -1,458 | +293 / +9 | 225 / 229 | kept | |
| dec_indent-2 | 181,468 | -1,609 (-0.88 %) | 233,903 | +190 (+0.08 %) | -1,419 | +306 / +9 | 295 / 300 | deleted | |
| dec_indent-3 | 182,258 | -819 (-0.45 %) | 233,841 | +128 (+0.05 %) | -691 | +274 / +9 | 284 / 287 | deleted | |
| **dec_indent-4** | 181,121 | -1,956 (-1.07 %) | 233,777 | +64 (+0.03 %) | -1,892 | +304 / +9 | 291 / 298 | kept | 129.7 / 118.3 |
| dec_linestart | 182,347 | -730 (-0.40 %) | 233,400 | -313 (-0.13 %) | -1,043 | +123 / +1 | 258 / 264 | deleted | |
| dec_linestart-2 | 181,824 | -1,253 (-0.68 %) | 233,476 | -237 (-0.10 %) | -1,490 | +118 / +1 | 244 / 246 | kept | |
| dec_linestart-3 | 182,429 | -648 (-0.35 %) | 233,877 | +164 (+0.07 %) | -484 | +132 / +1 | 214 / 216 | deleted | |
| **dec_linestart-4** | 181,561 | -1,516 (-0.83 %) | 233,224 | -489 (-0.21 %) | -2,005 | +127 / +1 | 127 / 130 | kept | 94.7 / 90.7 |
| dec_bracket | 180,609 | -2,468 (-1.35 %) | 232,721 | -992 (-0.42 %) | -3,460 | +203 / +5 | 216 / 218 | kept | |
| dec_bracket-2 | 182,160 | -917 (-0.50 %) | 233,463 | -250 (-0.11 %) | -1,167 | +206 / +5 | 293 / 299 | deleted | |
| dec_bracket-3 | 180,944 | -2,133 (-1.17 %) | 233,179 | -534 (-0.23 %) | -2,667 | +212 / +5 | 213 / 215 | deleted | |
| **dec_bracket-4** | 180,531 | -2,546 (-1.39 %) | 232,686 | -1,027 (-0.44 %) | -3,573 | +227 / +5 | 123 / 126 | kept | 98.1 / 90.7 |
| dec_strflag | 179,514 | -3,563 (-1.95 %) | 235,190 | +1,477 (+0.63 %) | -2,086 | +484 / +15 | 213 / 217 | kept | |
| dec_strflag-2 | 182,708 | -369 (-0.20 %) | 238,280 | +4,567 (+1.95 %) | +4,198 | +488 / +15 | 198 / 202 | deleted | |
| dec_strflag-3 | 180,295 | -2,782 (-1.52 %) | 233,674 | -39 (-0.02 %) | -2,821 | +466 / +14 | 226 / 229 | deleted | |
| **dec_strflag-4** | 179,899 | -3,178 (-1.74 %) | 233,813 | +100 (+0.04 %) | -3,078 | +476 / +14 | 209 / 211 | kept | 115.5 / 92.6 |
| dec_shape | 181,282 | -1,795 (-0.98 %) | 231,124 | -2,589 (-1.11 %) | -4,384 | +111 / +1 | 182 / 185 | kept | |
| dec_shape-2 | 182,106 | -971 (-0.53 %) | 231,603 | -2,110 (-0.90 %) | -3,081 | +107 / +1 | 183 / 186 | deleted | |
| **dec_shape-3** | 181,020 | -2,057 (-1.12 %) | 231,122 | -2,591 (-1.11 %) | -4,648 | +115 / +1 | 268 / 271 | kept | 138.3 / 142.7 |
| dec_shape-4 | 181,546 | -1,531 (-0.84 %) | 231,818 | -1,895 (-0.81 %) | -3,426 | +120 / +1 | 267 / 271 | deleted | |
| dec_indirect | 181,785 | -1,292 (-0.71 %) | 232,998 | -715 (-0.31 %) | -2,007 | +116 / +2 | 182 / 187 | kept | |
| **dec_indirect-2** | 181,062 | -2,015 (-1.10 %) | 232,576 | -1,137 (-0.49 %) | -3,152 | +290 / +4 | 314 / 317 | kept | 154.4 / 109.0 |
| dec_indirect-3 | 182,098 | -979 (-0.53 %) | 233,121 | -592 (-0.25 %) | -1,571 | +119 / +2 | 296 / 300 | deleted | |
| dec_indirect-4 | 182,233 | -844 (-0.46 %) | 233,226 | -487 (-0.21 %) | -1,331 | +125 / +2 | 204 / 207 | deleted | |
| dec_bithist | 182,499 | -578 (-0.32 %) | 233,631 | -82 (-0.04 %) | -660 | +390 / +7 | 280 / 288 | kept | |
| **dec_bithist-2** | 181,780 | -1,297 (-0.71 %) | 233,498 | -215 (-0.09 %) | -1,512 | +390 / +7 | 313 / 315 | kept | 119.4 / 100.1 |
| dec_bithist-3 | 183,708 | +631 (+0.34 %) | 234,190 | +477 (+0.20 %) | +1,108 | +390 / +7 | 261 / 264 | deleted | |
| dec_bithist-4 | 182,382 | -695 (-0.38 %) | 233,899 | +186 (+0.08 %) | -509 | +424 / +7 | 237 / 242 | deleted | |
| dec_mixsel | 182,177 | -900 (-0.49 %) | 235,802 | +2,089 (+0.89 %) | +1,189 | +687 / +22 | 185 / 189 | deleted | |
| dec_mixsel-2 | 180,497 | -2,580 (-1.41 %) | 233,639 | -74 (-0.03 %) | -2,654 | +807 / +24 | 201 / 203 | kept | |
| **dec_mixsel-3** | 179,747 | -3,330 (-1.82 %) | 233,532 | -181 (-0.08 %) | -3,511 | +856 / +24 | 150 / 152 | kept | 95.1 / 94.0 |
| dec_mixsel-4 | 180,598 | -2,479 (-1.35 %) | 234,055 | +342 (+0.15 %) | -2,137 | +811 / +24 | 151 / 153 | deleted | |
| dec_column2 | 183,340 | +263 (+0.14 %) | 234,380 | +667 (+0.29 %) | +930 | +41 / +0 | 187 / 188 | deleted | |
| dec_column2-2 | 183,460 | +383 (+0.21 %) | 234,594 | +881 (+0.38 %) | +1,264 | +56 / +0 | 116 / 118 | deleted | |
| dec_column2-3 | 182,945 | -132 (-0.07 %) | 233,720 | +7 (+0.00 %) | -125 | +127 / +1 | 128 / 129 | kept | |
| **dec_column2-4** | 182,867 | -210 (-0.11 %) | 233,755 | +42 (+0.02 %) | -168 | +97 / +1 | 92 / 94 | kept | 90.2 / 88.1 |
| dict (n = 127) | 183,403 | +326 (+0.18 %) | 233,723 | +10 (+0.00 %) | +336 | +229 / +7 * | 170 / 170 | dict_arm.py | run(): 183,403, OK |
| **dict-32** | 182,910 | -167 (-0.09 %) | 233,555 | -158 (-0.07 %) | -325 | +229 / +7 * | 184 / 186 | dict_arm.py | run(): 182,910, OK |
| dict-64 | 183,061 | -16 (-0.01 %) | 233,459 | -254 (-0.11 %) | -270 | +229 / +7 * | 202 / 203 | dict_arm.py | |
| dict-kw | 182,787 | -290 (-0.16 %) | 233,777 | +64 (+0.03 %) | -226 | +229 / +7 * | 205 / 208 | dict_arm.py | run(): 182,787, OK |

Bold = the variant the combo took (best Δ sum per arm); for dict, which the combo did not take, bold marks the best
Δ sum (dict-32, -325 B; dict-64 also gains on both, -16 / -254 B). * dict leaves
the decoder unchanged; its cost is the 7-line inverse `inv()` (229 chars) in `dict_arm.py`. The verify times ran
under load averages of roughly 13 to 160 (refuters' returns) and are not comparable with each other either. Rows of
deleted files keep their `dec_sha` but can no longer be re-hashed; every kept file's sha256[:12] equals its rows
(re-checked by this writer).

### What each arm is (best variant; the exact diffs are in the files' docstrings and the builders' returns)

In indent-4, linestart-4, bracket-4, strflag-4, shape-3 and column2-4 the new table context is H[9], hashed into T
like H[2..8] (`z = ((H[q]*16 + q)*32 + c0)*E & Q`), which makes an 11th mixer input: W grows from 44,605,440 to
49,065,984 B, strides `* 10` become `* 11`, both mixer loops become `range(11)`; indirect-2, bithist-2 and mixsel-3
differ as stated below. New state reads only bytes before b[i]: c = b[i-1], also b[i-2] and b[i-3] in strflag and
mixsel, the previous line at b[min(pl + i - ls + d, ls - 1)] in column2, and b[i-1] in indirect's I/J updates.

- **indent-4**: leading spaces of the current line (`nd`), of the previous non-blank line (`pn`), whether that line
  ended in `:` (`cl`), still-in-indent (`f`), and the last byte: `(min(nd,63)<<8 | min(pn,63)<<2 | cl<<1 | f) << 8 | c`.
- **linestart-4**: the word hash of the line's first word (`fw`, frozen after that word) with order 2:
  `fw << 16 | h & 65535`.
- **bracket-4**: a stack of unclosed `( [ {` (at most 15): the two innermost, the depth and the last byte.
- **strflag-4**: a code / `'…'` / `"…"` / triple-quote / `#`-comment state `sf` (backslash escapes; `'` and `"` end
  at newline) with order 2: `(h & 65535) << 3 | sf`. The fold variant `dec_strflag` puts `sf << 40` into orders 2-4
  instead: best on py1M of all single arms (-1.95 %) and worst on md1M (+0.63 %), because prose apostrophes open a
  "string" (9.5 % of md1M's bytes sit in `sf = 1`, builder's count).
- **shape-3**: the classes of the last bytes (letter → 97, digit → 48, every other byte itself), 8 bits each;
  written with a 64-bit mask, but only the last 7 classes reach the hash (see the corrections).
- **indirect-2**: paq8's indirect model: `I[order-2]` holds the two bytes that last followed that context, `J[20-bit
  hash of order 3]` likewise; H[9] = `I << 8 | c`, H[10] = `J << 16 | I` (12 inputs).
- **bithist-2**: an 8-bit history of the last bits coded in each T slot (`Y`, a parallel 256 MiB bytearray) for the
  order-3 and word contexts, with the slot's count, read through a StateMap of 2 x 4,096 entries: two more inputs
  (12). Not lpaq1's `nex` state table.
- **mixsel-3**: no new input: a fourth mixer weight set selected by a 12-bit syntax state (indent, previous indent,
  `:` line end, still-in-indent, code / string / comment), counted once beside strong2's three sets; W 86,548,480 B.
  Variant A, which replaced strong2's order-2-hash weight set with the syntax set, lost +0.89 % on md1M.
- **column2-4**: (left byte, byte above, byte above-right) as a new H[9]. Enriching the existing column context H[6]
  instead (column2, column2-2) lost on both samples.
- **dict-32**: an encoder-side transform: the 32 identifiers of length >= 3 with the largest count x (len - 1) become
  one-byte codes 0x80+k, bytes >= 0x7F are escaped, the word list is coded at the stream's head; decoded by the
  unchanged base plus `inv()`.

### Corrections (these change descriptions, not sizes)

- **shape-3 is a 7-class window, not 8.** `z` depends on `H[q]` only modulo 2^55 (H is multiplied by 512 and cut to
  64 bits), so the oldest class byte of the 64-bit mask never reaches the hash; a 56-bit mask gives the same `z`
  (tested on 100,000 random inputs). "8 classes beat 6" reads "7 beat 6"; the 7th class also loses its top bit,
  which only bytes >= 128 set. The same truncation drops the top bit of the base's own order-7 context `h`
  (56 bits); that is the base's, not changed here.
- **strflag-4's gain is not attributed.** H[9] is order 2 joined with `sf`, so part of the -1.74 % may be a second
  order-2 table plus an 11th input; no control arm (`(h & 65535) << 3` without `sf`) was run. strflag-3
  (`sf << 8 | c`, -1.52 %) suggests `sf` carries most of it.
- **The best single arm on py1M is `dec_strflag` (179,514 B)**, not mixsel-3 (179,747 B); the
  combo beats both.
- bracket-4's docstring states the packing loosely; the code is `((second << 8 | innermost) << 4 | depth) << 8 | c`.
- W given as "11,151,360 x 11 x 4" overcounts by 10x. The files allocate the right size,
  (largest v slot + 1) x stride x 4 = 1,115,136 x 11 x 4 = 49,065,984 B. The docstrings of dec_shape.py,
  dec_shape-3.py, dec_column2-3.py, dec_column2-4.py and dec_strflag-4.py repeat "W 11,151,360 x 11 ints";
  their code allocates bytearray(49065984), and the docstrings stay as measured so the shas hold.
- The kept bracket files' shas equal their rows (12-13, 72-73), so the files on disk are the ones measured.

## The combo (`dec_combo.py`): the nine best variants together

Selection rule (combiner): gain >= 0.05 % on py1M and lose less on md1M than gained on py1M; every model arm passed;
the best variant by Δ sum was taken. dict was not stacked (`dict_arm.py` hard-codes the base decoder). The new
contexts are H[9..16] (indent, linestart, bracket, strflag, shape, indirect I, indirect J, column2), plus bithist's two
StateMap inputs, plus the match model: 20 mixer inputs; mixsel's fourth weight set rides on stride 20; W 173,096,960 B.
Shared trackers (indent, string state) are written once. Generated mechanically by `mk_combo.py` (session scratchpad,
not in the tree) with exact-once replacements; the refuter found every source arm's added lines verbatim in dec_combo.py.

| sample | base B | combo B | Δ B | Δ % | base enc s | combo enc s | ratio |
|---|---|---|---|---|---|---|---|
| py1M | 183,077 | 171,429 | -11,648 | -6.36 | 82.0 | 176.9 | 2.16 |
| md1M | 233,713 | 230,894 | -2,819 | -1.21 | 83.5 | 180.6 | 2.16 |
| json1M | 130,541 | 123,455 | -7,086 | -5.43 | 79.9 | 171.4 | 2.15 |
| T1_1MB | 255,244 | 252,963 | -2,281 | -0.89 | 84.0 | 181.0 | 2.15 |
| py4M | 653,865 | 599,565 | -54,300 | -8.30 | 332.1 | 689.1 | 2.07 |

All MEASURED (`results.jsonl` rows 1-5 and 88-92; rows 86-87 are an earlier identical py1M / md1M pair, so the model
is deterministic). Round trips: quick OK (64 KiB: py 14,620 B against base 14,648, md 19,296 against 19,009, so on
Markdown the 20-input mixer has not paid yet at 64 KiB; combiner's return, session only: quick writes no row); refuter's verify py1M 171,429 B, encode 175.3 s, decode
174.5 s, OK; py4M 599,565 B, encode 689.8 s, decode 675.5 s, OK (MEASURED, `refute_combo/v1.log`, `v4.log` in the
session scratchpad).

- **Union against the parts.** The nine variants' single gains sum to -18,105 B on py1M and -5,434 B on md1M; the
  combo keeps 64 % and 52 % of them (MEASURED sums). It beats the best single arm on both: py1M by 8,085 B
  (`dec_strflag`), md1M by 228 B (`dec_shape-3`).
- **The gain grows with n on Python:** -6.36 % at 1 MiB, -8.30 % at 4 MiB (MEASURED).
- **Cost.** DECODER block 3,952 → 6,212 characters, 89 → 139 lines (+2,260 / +50, MEASURED, `dec_sha` 57b4eb03e8e9).
  Memory: W +128.5 MB, `Y` +256 MiB, `J` 1 M list slots, `I` 64 K slots on top of the base's "about 0.9 GB" of
  allocations (RECORDED `bootstrap/r3/arch/dec_strong2.py:11-12`), whose measured peak RSS is 1,038 MB on T1_1MB and
  1.36 GB on T1 (RECORDED `archive-14-pages/RESULTS.md:9`): about 1.3 GB by allocation and about 1.4-1.8 GB by RSS
  (ESTIMATE: +0.4 GB on the RECORDED RSS; no RSS measured here).
- **Time.** 2.07x (py4M) to 2.16x (1 MiB) the base's encode wall, and decode ≈ encode (175.3 / 174.5 s; 689.8 / 675.5
  s). Both the base rows and the combo's five-sample run (00:20-00:31) ran five encodes at once, the combo at load
  average about 2-4 (combiner's return). The base's 1 MiB rows finished at 23:36, before the first builder's measure
  began (about 23:40, ESTIMATE: its row time minus its enc_s); the base py4M (finished 23:40:50) overlapped the
  builders' start, and no load was logged. So the ratio is MEASURED but not controlled; a back-to-back base / combo
  timing on a quiet machine is owed.
- Not tried: a cheaper subset (the combiner's suggestion: drop bithist, 256 MiB and two inputs, and column2, -0.11 %),
  greedy drop, or dict on top of the combo.

## T1_1MB against paq8l -8

RECORDED (`archive-14-pages/RESULTS.md:9,12`): on that lab's T1_1MB, strong2 255,569 B, paq8l -8 239,944 B (-6.1 %):
`| strong2 | 255,569 (enc 148 / dec 140 us/B, 1,038 MB) | 492,414 | 1,648,648 RECORDED, 15 pages, 13.1 min, 1.36 GB |`
(line 9) and `| paq8l -8 | 239,944 (-6.1 %, 93 s) | - | **1,502,611 (-8.86 %, 867 s, 1.64 GB) = 14 pages** |` (line 12).
This lab's T1_1MB is a different 1 MiB (sha a87750d6 against 13a01975; base strong2 255,244 B here), and paq8l was
not re-run (no binary here). Two readings, both ESTIMATE because the fixtures differ:

- Direct: base 255,244 - paq8l 239,944 = 15,300 B gap; the combo's -2,281 B closes **14.9 %** of it and stays
  13,019 B (+5.43 %) above paq8l.
- paq8l's ratio carried over: 255,244 x 239,944 / 255,569 = 239,639 B, a 15,605 B gap; the combo closes **14.6 %**.

So on T1's first MiB, which is all Markdown, the combo closes about one seventh of the gap to paq8l -8. Its large
gains are on Python and JSON, which this prefix does not contain. paq8l's lead over strong2 grew from -6.1 % at
1 MB to -8.9 % on the whole T1 (RECORDED, archive-14-pages/RESULTS.md:14); how the combo's T1 gain grows was not
measured.

## At the release's scale

IF Python is about 42 % of the compressed release (an untraced figure from the lab brief; no repo source), then
with the combo's MEASURED ratios Python alone would shrink the whole by 0.42 x 6.36-8.30 % = 2.7-3.5 % (ESTIMATE); if the other 58 % behaved like the Markdown
samples (-0.89 to -1.21 %) it would add 0.5-0.7 %, about 3.2-4.2 % in all (ESTIMATE; JSON's -5.43 % would raise it,
and the true mix was not measured here). In ruling 31(c)'s terms (each 1 % ≈ 0.15 archive page, RECORDED
`bootstrap/RECORD-2026-10-20.md:805`) that is about half a page; it does not reach the -6.3 % that 14 pages needs for
T1 (RECORDED, `bootstrap/RECORD-2026-10-20.md:786` and archive-14-pages/RESULTS.md:13), and T1's own Python share was not measured. The
price is a decoder about 2.1x slower (T1's 13.1 min decode, RECORDED `bootstrap/r3/arch/README.md:212-214`, `archive-14-pages/RESULTS.md:9`, would become
about 27-28 min, ESTIMATE), +2,260 decoder characters, and about 0.4 GB more memory (ESTIMATE).

## What was NOT done

- The full T1 (9.5 MB) with the combo or any arm; only T1_1MB, which is all Markdown.
- The single arms on json1M, T1_1MB and py4M (phase rule); only the combo saw them.
- The cm2 cost of the larger decoder under c.py's R2 pages (moot under the v4 preamble design), and its cost when
  shipped inside the archive (RECORDED rate for that route: 0.06 % of T1 per extra KB of minified source,
  `strong2-integer-tricks/RESULTS.md:62`; the combo's minified size was not measured).
- The paq8l -8 rerun on this lab's T1_1MB (no binary here).
- Timings on a quiet machine: every enc_s and verify time ran under shared load (load average up to about 195); the
  paired single-arm figures (64 KiB quick runs at the same moment, builders' returns) are: shape-3 against base,
  encode 21.0 / 21.3 s against 19.4 / 19.7 s (+8 %) and decode 21.1 / 18.8 s against 19.9 / 18.4 s (+6 % / +2 %), in
  scratchpad t_base.log and t_dec_shape-3.py.log; bithist-2 against base, encode 9.0 / 7.6 s against 7.5 / 7.1 s;
  strflag against base, 14.9 s against 13.8 s. A full-size decode was timed only in the refuters' verifies, under load.
- RSS of any arm or the combo.
- A control arm for strflag-4, lpaq1's `nex` bit-history states, the K-bitmask extension for dict's codes, a cheaper
  combo subset, and the dict transform on top of the combo.
- linestart (fw, order 3); indirect's H[10] without H[9]; shape windows longer than 7 classes (need a pre-hash or a
  fold).
- The docstring fixes the refuters asked for (dec_shape-3.py still says 'the last 8 bytes exactly', dec_bracket-4.py's
  packing, dec_strflag-4.py's 'W 11,151,360 x 11 ints'), left as measured so the shas hold.
- Full-size round trips of the combo on md1M, json1M and T1_1MB (measure encodes only; verify ran on py1M and py4M).
- The dict refuter's re-run of md1M, dict-64 and the 64 KiB claim.
- A full verify of the non-best kept files.
- The release's per-type share of compressed text (the 42 % above) was neither measured nor traced to a source.
- Any change to the record, the build, the printed pages or `dec_strong2.py`; no promotion.

## Files

| path | what |
|---|---|
| `arms.py` | the runner: quick / measure / verify / table; derives each encoder from the decoder's text |
| `samples.py` | builds the five samples into `bootstrap/build/compressor-exploration/strong2-contexts/samples/` (gitignored) with `samples.json` |
| `results.jsonl` | every measured row, appended only by `arms.py measure` (and `dict_arm.py measure`); 92 rows |
| `dec_indent.py`, `dec_indent-4.py` | indent arm, base and best |
| `dec_linestart-2.py`, `dec_linestart-4.py` | line-start arm |
| `dec_bracket.py`, `dec_bracket-4.py` | bracket-stack arm |
| `dec_strflag.py`, `dec_strflag-4.py` | string / comment state, folded and as its own input |
| `dec_shape.py`, `dec_shape-3.py` | byte-class shape, 6 and 7 classes |
| `dec_indirect.py`, `dec_indirect-2.py` | indirect model, order 2 and orders 2 + 3 |
| `dec_bithist.py`, `dec_bithist-2.py` | per-slot bit history with a StateMap |
| `dec_mixsel-2.py`, `dec_mixsel-3.py` | fourth mixer weight set by syntax state |
| `dec_column2-3.py`, `dec_column2-4.py` | neighbours in the line above |
| `dict_arm.py` | the identifier-dictionary transform, its `inv()`, and its own measure driver (all four dict variants) |
| `dec_combo.py` | the union of the nine best variants |
| `RESULTS.md` | this file |

Generators and logs (`mk_*.py`, `combiner/mk_combo.py`, `verify_*.log`, `refute_combo/*.log`) stayed in the
session scratchpad `<tmp>
and are not part of the tree; the files above and `results.jsonl` carry everything needed to re-run the kept arms; the deleted variants exist only
as rows and as the scratchpad generators.
