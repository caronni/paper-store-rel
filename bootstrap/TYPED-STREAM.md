# TYPED-STREAM v3: what the finder types, and what the programs answer (2026-10-23; the stage-2 counts brought to the round of 2026-12-01 on 2026-12-01)

The typed part of the chain as it stands on 2026-10-23 (numbers brought to
CONVERGENCE-2026-10-23b.md, the candidate print of record v3): stage 1, the
program a.py typed from its listing; stage 2, the data sheet typed at a.py's
prompt, which yields b.py; and the screen b.py shows at stage 3, when it
reads the R2 pages and writes c.py. Stage names are ruling 34's (named by
the program each one yields, RECORD-2026-10-20.md:908). Companions:
stage1/README.md (the program, its subset audit and its search),
R2-FORMAT.md (the pages b.py reads), RECORD.md (the index of rulings). Every
count below is MEASURED and carries its pointer. This version was printed
and typed on 2026-10-23 (the print v2) and 2026-10-26 (the print v3); on
10-26 the typed a.py and the b.py it wrote are sha-equal to the chain's
(bootstrap/PAPER-2026-10-26.md). The stage-1 round's 21-line a.py and
its data sheet were printed on 2026-11-06 evening and typed on 2026-11-07, 00:04 to 00:49
(print-2026-11-06.pdf d856c9fe…, typed-11-06): a.py typed without a
mistake, the chain closed through d.py (docs/EXPERIMENT-LOG.md;
STAGE1-REVAMP-2026-11-06.md, "Typed on paper"). The print of record of 2026-10-20
(loader/, pages/leaf3.txt and leaf4.txt) carries this spec's v2 stream;
the promotion of the print v3 is the owner's ruling.

## Stage 1: the program, typed into a file

- The finder types the listing into a plain-text file named a.py with any
  editor and runs `python3 a.py` in the folder that holds it; the program
  reads the file by that name (`open('a.py').read().strip()`, ruling 6 of
  RECORD-2026-10-19.md; line 1 until the round of 2026-11-06, line 15 since,
  after the decoder and the line check). `.strip()` and text mode make a final newline,
  trailing blank lines and CRLF line ends irrelevant (MEASURED 2026-10-19;
  the CRLF-typed a.py is a leg of every stage1/e2e.py run, stage1/RESULTS.md
  "End to end"). A BOM or an editor's auto-indent are not absorbed.
- Size: 21 lines, 743 characters in both cases in the build of the round
  of 2026-12-01 (build/sheets/stage1/<case>/sizes.txt; stage1/README.md,
  "The numbers, 2026-12-01"), as in the tree before that round
  (build/extreme/logs/baseline-converge.log, "upper typed 2692 (a.py 743),
  lower typed 2693 (a.py 743)"): another text, sha256 upper `6372c4953e030372…`,
  its decoder under the counting rule 2497 (a weight's prior is 2, the
  count of the bit seen goes up by 4, the other count is cut to the smaller
  of itself and a ninth of itself plus 7; until 2026-12-01 the rule 1142:
  prior 1, up by 1, a quarter plus 2; commit 47e8b04d) and the order tuple
  spelled `(*range(5),6)`. 21 lines, 743 characters (upper; 744 lower)
  in the stage-1 round of 2026-11-06 evening (STAGE1-REVAMP-2026-11-06.md, the round's
  section; printed 2026-11-06 evening, typed 2026-11-07, typed-11-06, see above). Its decoder keys a context by the bit-level
  history, `(q&(1<<p+8*y)-1,p)` in the upper spelling: the last 8·order+p bits of one integer
  holding the whole bit stream, with the bit position p. It decodes in
  one flat loop, `while(p:=c%8)|a:`, in place of the nested byte and bit
  loops. 28 lines, 786 characters from 2026-11-03 to that round; 28 lines,
  798 characters in the candidate print of record v3
  (CONVERGENCE-2026-10-23b.md; ruling 53's `,'big'` gone); before: 807 characters in the build of the stand-in bundle
  (stage1/RESULTS.md "The typed totals"; the default order tuple
  (0,1,2,3,4,6,8)); 805 characters when the R2 content is c.py and the
  shorter tuple (0,1,2,3,4,6) is chosen (stage3/RESULTS-2026-10-22.md §6,
  "The stage-1 chain"). The print of record's a.py was 29 lines, 826
  characters (PAPER-2026-10-20.md).
- The listing: Python's symbols, lowercase names, digits; capitals appear
  only inside the alphabet literal and in the reader's 4-glyph code of the
  uppercase build. Every space, leading and inside a line, is printed as a
  middle dot (ruling 30, RECORD-2026-10-20.md:727; 74 dots, stage1/RESULTS.md
  "The leaves"), one space per indent level, lines at most 72 characters.
  Each listing line carries its number and its 4-glyph code in the right
  margin. The listing leaf is set in Menlo (ruling 51,
  RECORD-2026-10-20.md:1324). The listing and the data sheet are bare: an
  identity line with the print date, no plate text (ruling 44,
  RECORD-2026-10-20.md:1172, which calls both "stage 1's leaves").
- Layout of the program, since the round of 2026-11-06: the decompressor
  `d` first (lines 1 to 10, the order tuple as a defaulted parameter), so
  that b.py's copy of it is a slice from the start of the text; the line
  check `f` (11 to 13); the alphabet and the counters (14); the read of
  its own text (15); the self-dump with the whole file's code as its last
  entry (16); the data-entry loop (17 to 19); the decode and the assert in
  one line (20); the write of b.py (21). Until that round: line 1 read its
  own text, the definitions followed (the alphabet, the line check, `d`;
  ruling 43, items 3 and 7), then the self-dump, the data-entry loop, the
  decode, the assert, the write.

## What the finder sees from a.py

- **The self-dump.** For every line of its own text the program prints the
  line's number and its 4-glyph code (`1 MQVH` style, the number counted
  from 1). Each code must equal the code in the margin of the listing. A
  differing code names the line to fix; a dropped or extra line shifts every
  code after it. Python stopping before any code is printed names its own
  line.
- **The prompt.** The program then shows `[n]`, the number of the data line
  it expects (`input([n])`, ruling 1 of RECORD-2026-10-19.md). The data
  prompts continue the listing's numbering, and since the round of
  2026-11-06 the whole file's code is the self-dump's last entry: with the
  21-line a.py the self-dump prints 22 codes and the prompts start at `[23]`
  (with the 28-line a.py before, at `[29]`; the self-dump shares the
  counter; stage1/RESULTS.md "The a.py").
  A refused line brings the same `[n]` back.
- **The end.** After the last data line a.py decodes the data into the
  reader's text, asserts the reader's 4-glyph code and writes `b.py`. It
  prints nothing more. Silence is success; a traceback means a slip got
  through, and the remedy is to run a.py again and type the data again
  (nothing is kept between runs).

## Stage 2: the data sheet, typed at a.py's prompt

- Each data line is printed with its prompt number, then 60 glyphs in 12
  groups of 5, then the 4 check glyphs (ruling 4 of RECORD-2026-10-19.md;
  stage1/leaves.py). Spaces may be typed or left out: a.py strips them
  (ruling 2 of RECORD-2026-10-19.md). The last line is shorter.
- **Lines and glyphs.** Since the round of 2026-12-01, in the
  chain build (build/sheets/stage1/<case>/sizes.txt; stage1/README.md,
  "The numbers, 2026-12-01"; its print set
  build/print/2026-12-01-0e167372/, not printed): 31 data lines (prompts 23
  to 53), 1,941 / 1,943 characters upper / lower (G 1,817 / 1,819 glyphs),
  a typed total of 2,684 / 2,686. From the all-out run of 2026-11-08 until
  then, in the build of record (build/sheets-run4/; stage1/README.md, "The
  numbers, 2026-11-08"; STAGE1-REVAMP-2026-11-06.md, "The all-out run,
  2026-11-08"): 31 data lines (prompts 23 to 53), 1,949 / 1,950 characters
  upper / lower (G 1,825 / 1,826 glyphs), a typed total of 2,692 / 2,693. From
  the stage-1 round of 2026-11-06 until that run, in the print of
  2026-11-07 (build/sheets-c2/MANIFEST.txt; stage1/README.md, "The
  numbers, 2026-11-07 morning"): 32 data lines (prompts 23 to 54),
  1,993 / 1,994 characters upper / lower (G 1,865 / 1,866 glyphs), a
  typed total of 2,736 / 2,738. Until that round, in the candidate print
  of record v3 (CONVERGENCE-2026-10-23b.md, c.py 24,176 B as the R2 content): 39 data
  lines (prompts 29 to 67), 2,335 glyphs in both cases, a typed total of
  3,289 / 3,289 lowercase / uppercase (3,286 / 3,287 at the first
  convergence, CONVERGENCE-2026-10-23.md, on the c.py before the repair).
  Earlier: under the reader as it stands (the grey padding
  of ruling 59 applied, changeset/RESULTS-2026-10-22.md §20): 40 data
  lines, 2,359 / 2,358 glyphs lowercase / uppercase, a typed total of
  3,326 / 3,325 with the stand-in bundle; 40 data lines (prompts 29 to 68),
  2,354 / 2,353 glyphs and 3,319 / 3,318 typed when the R2 content is c.py
  (§20, part 2). Before the padding: 2,368 glyphs and 3,335 / 3,335 under
  the reader of §19 (the literal `@`, ruling 58; §19 (A); 3,337 / 3,336 in
  §18); 42 lines and 3,465 / 3,463 with c.py and the reader of ruling 52
  (stage3/RESULTS-2026-10-22.md §6). The data sheet is one sheet (ruling
  44's 48 lines fitted one).
- **The alphabet** is base-32 Crockford, now UPPERCASE:
  `0123456789ABCDEFGHJKMNPQRSTVWXYZ` (no I, L, O, U), set in Andale Mono
  (ruling 51). Why uppercase: the OCR test of 2026-10-21 (ruling 42,
  RECORD-2026-10-20.md:986; pages/OCR-2026-10-21.md) found that uppercase
  removes q read as g, the phone camera's largest slip class on paper (7 of 19
  single-glyph slips, PAPER-2026-10-20.md), and that OCR does not pick the
  face; the owner picked Andale Mono uppercase on the paper-test set
  (ruling 51). Base 32 keeps one valid glyph per look-alike class; base 36
  was ruled out on that structural point (ruling 42). Glyphs typed in the
  other case fail the line check and are retyped (stage1/e2e.py injects
  them). A junk glyph on a line that passes its check becomes a silent −1
  digit and the run ends at the reader-code assert (stage1/RESULTS.md, the
  refuter's notes).
- **The line check (Horner).** For data line n with payload t (spaces
  removed, the 4 check glyphs excluded): start from c = n, then for each
  byte x of t, c = (x + c) · 1000003; the check glyphs are the alphabet's
  glyphs at c>>15&31, c>>10&31, c>>5&31, c&31, the low 20 bits of c
  (ruling 5 of RECORD-2026-10-19.md, multiply after add; ruling 6 of
  RECORD-2026-10-20.md keeps Horner at the keyboard and CRC-32 on the page).
  The self-dump uses the same function on each listing line with its line
  number; the reader's code is the same function over the whole decoded
  reader with n = 0.
- **What the check catches.** Single substitutions, transpositions at any
  distance and an unchanged line at the wrong prompt never pass (proved,
  ruling 5 of RECORD-2026-10-19.md; the stage1/ build's census, 0 of 343,227
  single errors, wrong numbers and transpositions pass, stage1/RESULTS.md
  "The identity test"). A random wrong line passes with 1 in 1,048,576.
  Stated and accepted (ruling 17, RECORD-2026-10-20.md:264): a line typed at
  the wrong prompt passes when its first glyph is also off by exactly the
  difference of the line numbers, 1 in 2,414 of such double slips; line n
  retyped at prompt n+1 with its first glyph one code point lower always
  passes.
- **Self-zeroing, known and out.** The check can be made self-zeroing (the
  encoder solves the four check glyphs so that the line's whole Horner value
  is 0 mod 2^20, and a.py tests `k(n,line)==0`): −37 characters in a.py, but
  37 % of lines at full strength have no 4-glyph solution and need a moved
  line break (RECORD-2026-10-20.md, "The a.py change list"). Item 5 of that
  list, ruled OUT by ruling 43 (RECORD-2026-10-20.md:1078) for the varying
  line length; the error probabilities would not have changed.
- **The data is one number.** The glyphs of all data lines, payload only, in
  order, are the base-32 digits of one integer x, the state of a
  big-integer rANS decoder (ruling 18, RECORD-2026-10-20.md:275). a.py's `d`
  decodes them into b.py with a.py's own text as the context primer; the
  model is cm2's count mixing, since 2026-12-01 under the counting rule
  2497 (Stage 1 above; commit 47e8b04d), so a print made under 1142 cannot
  be read by an a.py under 2497; no window, no renormalisation, no length field.
  cm2's lineage: PAQ1's count mixing and lpaq1's coder conventions, with
  three features Crinkler also has (power-of-two weights, the zero-count
  boost, contexts as masks over the byte history); the acknowledgement is
  in stage1/README.md, the history in GENESIS.md (added 2026-11-06).

## Stage 3 as the finder meets it: b.py reads the R2 pages

- The finder runs `python3 b.py` in the same folder and gives it photos of
  the R2 pages as P5 PGM files, one file name per line at the prompt
  `file: ` (ruling 46, RECORD-2026-10-20.md:1282). Frames may be whole pages
  or parts, in any orientation, pages in any order, several per page; b.py
  pools the chunks over the session (R2-FORMAT.md, Decoding). A typed 0/1
  grid of a page reaches b.py through the Plate's one-liner,
  r2reader/grid_to_pgm.py (ruling 49, RECORD-2026-10-20.md:1299).
- **The progress line** (ruling 56 as amended 2026-11-06, RECORD.md;
  ruling 58, RECORD-2026-10-20.md:1738; R2-FORMAT.md, Decoding): one line
  per file, `N@ H`: N the bullseyes found on the current image (zero means
  shoot again; many with no new blocks means move the camera), `@` the
  target mark, H the distinct blocks held over the session (e.g. `15@
  613`; r2reader/reader_lite_v1.py, `print('%d@'%k,len(b))`); no total,
  since nothing on the page states how many are needed; `cannot read`
  alone for a file that fails to load. The sheet: "The line 9@ 150 means:
  bullseyes found on current image, total blocks held." No file name, no
  done flag: b.py exits after writing c.py. Until 2026-11-06 (R2-FORMAT
  v1) the line was `N@ H/T`, H the chunks held and T the header's chunk
  count or `?` before a header was read; examples from the four phone
  photos of 2026-10-20: `15@ 204/557`, `15@ 408/557`, `9@ 557/557`
  (changeset/RESULTS-2026-10-22.md §18).
- **The end.** Every block read is verified by the check prime
  4294965721 (its 32 bytes divisible by it); after every frame b.py
  rebuilds the payload from the blocks held, and when enough are held
  (any 211 of the 1,230 for the chain's c.py of 2026-12-01, `8a35bc6a…`,
  in both cases; for the c.py of 2026-11-07 211 upper and 212 lower)
  the reconstruction passes the 128-bit guard. b.py then decodes it
  with a.py's decompressor primed by its own bytes and writes c.py,
  b.py[:S2] followed by the decoded text (r2reader/reader_lite_v1.py, the
  last three lines; R2-FORMAT.md, Decoding, step 7). There is no header,
  no CRC-32 on the page and no baked constant of c.py. A changed b.py (an
  editor's re-save, an extra newline) decodes against the wrong primer and
  writes a c.py that does not compile (stage1/README.md); one block of
  another payload is healed by the leave-one-out, two or more stall the
  session with no write (R2-FORMAT.md, What v2 gives up). Never open or
  re-save b.py. Until 2026-11-06 (R2-FORMAT v1) b.py waited for every
  chunk and the data's CRC-32 equal to the header's; until 2026-11-03 it
  also asserted the result's CRC-32 against a baked constant B2 (ruling 22,
  RECORD-2026-10-20.md:331) and ended in AssertionError and no file on a
  changed b.py.
- **Size of b.py's typed text.** In the chain build of 2026-12-01: the
  typed region 114 lines, 3,029 characters (count_reader.py's count: the
  lines that are neither blank nor a comment, the shared block left out;
  build/extreme/logs/2497-converge.log, "lines=114 chars=3029"; the same
  count on the tree before that round,
  build/extreme/logs/baseline-converge.log; the counting rule of
  2026-12-01 sits in the shared block and moves neither); b.py
  3,512 B, the same bytes in both cases (`950eaf9998243517…`;
  build/sheets/stage1/<case>/sizes.txt), no N2 and no B2. In the stage-1
  round of 2026-11-06 (790e7135; R2-FORMAT.md, Decoding): the typed
  region 112 lines, 3,027
  characters; b.py 3,508 / 3,509 B upper / lower in the print of
  2026-11-07 (build/sheets-c2/MANIFEST.txt). Until then:
  138 counted lines, 3,786 characters, longest 69, at both convergences (CONVERGENCE-2026-10-23.md §3; the
  re-run of CONVERGENCE-2026-10-23b.md left it unchanged); b.py itself
  4,487 B with N2 24176 / B2 3810813523. Before them 138 lines, 3,781 characters,
  longest 69 (count_reader.py, changeset/RESULTS-2026-10-22.md §20,
  2026-10-23: the grey padding of ruling 59 applied, the sampler's clamps
  gone and one image of mid-grey appended at load). Before it, 140 lines
  and 3,812 characters at §19 (A), where the progress line first spelled
  `@` as a literal, −2 / −1 typed against §18's `%c` of 64.

## The typed subset and its audits

- **a.py** (stage1/make_typed.py `audit`, run on every build; stage1/README.md
  "The typed subset"): no imports; no float or complex literal and no
  numeric literal but plain digits; no `/` or `/=` (`//` is fine, ruling 11
  of RECORD-2026-10-19.md); no `exec`/`eval`/`compile`; capitals only
  inside the alphabet literal and the reader's code; no identifier `l` and
  no lone `l`; no backslash, double quote or tab; exactly one print, the
  self-dump; the program ends with the assert and the write of b.py; the
  definitions bind exactly the alphabet, the line counter, the data
  number, the line check and `d`, `d` first and the check after it
  (since the round of 2026-11-06; until then the check above `d`); the b.py slice
  matches the definitions' offsets; lines at most 72, no trailing space.
  The builtins a.py calls are checked against an allowlist since
  2026-11-06, every loaded name bound in a.py or allowed, every attribute
  one of the methods the template uses (stage1/README.md, "The typed
  subset (what a.py may contain)"); until then they were not audited.
- **b.py** (r2reader/count_reader.py, the typed region between the READER
  markers minus the shared block), as audited since 2026-11-06: flagged are
  an import, a float or complex literal, true division (`/`, `/=`), a call
  to `exec`, `eval`, `compile` or `__import__`, and a module-level binding
  of `d` (a.py's decoder, the one name c.py inherits); the line count, the
  characters, the longest line, the S2 tokens and the write of c.py are
  reported, not flagged. Also staying, not checked by count_reader:
  definitions before the top-level code (the S2 slice, checked by
  stage1/make_typed.py's check_slice) and the 3.11 floor. The owner's
  ruling of 2026-11-06 lifted five rules that "all need to go away",
  because they came from a.py's hand-typed listing or the print of
  record's loader and serve nothing in b.py, which is never typed:
  - lines at most 72 characters: the width of the typed listing;
  - no `;`: one statement per line, for the typist;
  - no `~` and no `@` outside a string literal: the typist markup, where
    `~` marked a line end and `@` an indent (ruling 58 of 2026-10-23 had
    already freed `@` inside literals);
  - the builtin allow-list (`input`, `open`, `print`, `len`, `range`,
    `sum`, `min`, `max`, `abs`, `enumerate`, `sorted`, `int`, `ord`, `chr`,
    `bytes`, `bytearray`, `str`): a.py's annex set; every builtin of
    Python 3.11 may now be called (`pow`, `divmod`, `zip`, ...);
  - `q` and `k` reserved beside `d` at module level: the print of record's
    loader names (the new a.py binds other letters, stage1/RESULTS.md
    "The a.py").
- **Python floor 3.11** (ruling 53, RECORD-2026-10-20.md:1451):
  `int.from_bytes` and `to_bytes` default to big-endian from 3.11, so b.py
  drops its `'big'` arguments and a.py dropped its one in the first
  convergence (6 typed characters, 39da92bc). Nothing enforces the floor
  at run time: under an older interpreter b.py reports every frame `cannot
  read` (same section); a probe in a.py was refused (ruling 63, "probe
  means growth"), and sheet 1 says "Run a.py with Python >= 3.11" (ruling
  65).

## Print-time constants

a.py carries as literals the reader's 4-glyph code, the loop bound of the
data prompts and the one bound of the slice it copies into b.py (`[:E]`,
a[0:367] in both cases in the build of 2026-12-01, a[0:367] / a[0:368] in
the print of 2026-11-07); b.py carries S2, the length of its own text it writes
in front of c.py. They are specific to one print and set by the encoder's
fixed point (stage1/make_typed.py). b.py bakes nothing of c.py, so the
typed data lines do not change with c.py; the R2 pages change with every
b.py, because their payload decodes only against b.py's exact bytes
(ruling 33, RECORD-2026-10-20.md:879). Until 2026-11-03 a.py also carried
the reader's byte count and b.py the decompressed length N2 of c.py and
its CRC-32 B2, so the typed data lines changed with every c.py; until the
round of 2026-11-06 the slice had two offsets.

## Changes

- **v3, 2026-10-23.** Stage names of ruling 34 (a.py writes b.py from the
  data sheet of stage 2, b.py writes c.py from the R2 pages of stage 3);
  the a.py of bootstrap/stage1/ (rulings 43, 44); uppercase data glyphs in
  Andale Mono, the listing in Menlo (rulings 42, 51); the
  data prompts continue the listing's numbering; b.py's prompt `file: `,
  progress line `N@ H/T` and P5-only input with the grid one-liner
  (rulings 46, 49, 56, 58); b.py's grey padding of the image buffer
  (ruling 59); the Python 3.11 floor (ruling 53); the subset audits of
  both programs.
- **v2, 2026-10-20** (git d84a9637). The 29-line rANS loader writing r.py =
  its definitions + the reader; lowercase base-32; 3,895 typed in the print
  of record; the reader read PGM or 0/1 text and wrote b.py.
- **v1, 2026-10-19** (git 33736db8). One program typed into a file, the
  Horner check at four glyphs, base-32 lowercase, `[n]` prompt; the reader
  wrote r2.bin.
- **v0, 2026-10-18** (git 1628c23b). A 12-line checker typed unchecked,
  then checked lines with a 3-glyph position-weighted sum, `~` and `@` as
  newline and indent marks, `###` between code and data, `RUN` at the end.

The full texts of v0 to v2 are in git history at the commits named.
