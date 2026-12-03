# Stage 1 revamp, 2026-11-06: the working document

The discovery phase of the stage-1 round: what can and should be done to
reduce the typed characters of the a.py listing and the data sheet, and to
rework sheets 1 and 2. Every
number is MEASURED on the build of record as it stood that afternoon
(commit 9747a156 and its sheets: typed total 2,794 = a.py 786 + 1,880 data
glyphs on 32 lines + 128 check glyphs; reader 3,143 B; b.py 3,688 B; S2
3,237) unless it says ESTIMATE or names another base. Rulings are named by
what was decided and when.

## Where stage 1 stands

- a.py has been 786 characters since the zero-state decoder of 2026-11-03;
  every gain since then came through b.py, which is the data: 3,258 on
  11-03, 2,845 after the stage-2 round's first fold on 11-06 morning, 2,794
  after its short-form round 3 the same afternoon.
- d() is 413 bytes, 400 typed characters: half of a.py. The data glyphs are
  two thirds of the total.
- a.py's letters and spellings (stage1/frozen_lower.json and
  frozen_upper.json) were last searched on 2026-10-23 (commit 39da92bc) and
  never re-searched against the zero-state d() or today's b.py. The joint
  search of a.py's length-neutral renames as context for b.py's coding, and
  the name search's pairs and restarts, were never run.
- The typed total today is 32 x 60 + 7 glyphs: the 33rd line of this
  morning's build carried 7 glyphs for 4 check glyphs, and round 3's text
  fell under the boundary. Any change landing under a multiple of 60 saves 4
  more.

## What this round is for, in the owner's words

- 2026-11-05: "after that, tomorrow, I will review the new minified b.py by
  eye, and cycle over to a.py and the overall sheet shapes." and "any
  changes to the instructions and headers on the plate should also be
  called out explicitly."
- 2026-11-06, the stage-2 round's short form: "before we go crazy: a.py
  will also change. which means everything again. so, for the optimisation
  step this time, pick a known-reasonable solution (ie exercise everything
  that we just decided, but preempt the full search) and then i'll move on
  to a pass on stage 1."; "in the future we'll again be doing full passes,
  just not this one."
- 2026-11-06, this discovery: "Note that the masks take substantial typing
  / compressed glyphs, so they clearly need to pay themselves in a.py+b.py
  typed text before they are usable."; "the a.py sheet lost its margin on
  the left side of the sheet. we can bring back a bit of that (like on
  stage 2 / stage 3 sheets) by making the long line 13 almost touch the
  checksums, and sliding the lines over a bit in that direction."; "we'll
  also rework the user instructions on pages 1-2."; "we may want to
  consider moving d() to the top, so the write operation gets shorter by 2
  chars?"; "60+4 stays. this is a typing ergonomy/error check thing for
  humans. we might even make the lines a bit shorter, but not for now.";
  "yes, we want the whole-file checksum, printed right under the last line,
  left-aligned."; "an acknowledgement and a quick note on provenance for
  crinkler in the bootstrap / stage 1 docs would be appropriate."
- 2026-11-06 evening, the rulings on the discovery: the whole-file check
  as `print(f(0,c))`: "yes."; d() at the top: "take."; "Straight shots
  help": "yes, we will want that back in. there should be enough space. We
  can say 'Provide grey images (carefully aligned photo or scan) ...'";
  the hazards on paper: "no. checksums will take care."; the counter
  update: "does not sound useful"; the acknowledgement: "inspired by",
  "We'd like to acknowledge the inspiration (be it directly or through
  LLM's training) and thank the authors for this nifty piece of tech!"

## The levers, measured on the 2,794 text

| lever | typed | status |
|---|---:|---|
| Astra's bit-level history, nested loop | -27 (2,767) | not built; the same predictions; nothing changes for c.py or stage 4 |
| Astra's bit-level history, flat loop | -25 (2,769) | as above; stage 4's packer checks for `while State:`, which this form drops |
| the Crinkler masks in d()'s signature | -18 / -16 on the 3,084 text of 11-06 morning | fitted to b.py's text, a 20 s re-search per b.py change; unmeasured on the 2,794 text; excludes Astra's form |
| the mask comprehension in the signature, `o=[256**s-1 for s in(...)]` | -3 | moot under Astra's form |
| Astra's counter update (+2, `//8+4`) | -3 (2,791) | a model change (typed/cm2_enc.py, cm2_dec.py, cm2x.c, evx.py, kat_v2.json, stage 4's orders record); ruled out 2026-11-06 |
| d() first in a.py, the slice from the start | -2 (2,792) | ruled 2026-11-06, "take."; b.py loses the alphabet line and f, 131 B it never loads; S2 shrinks; the R2 pages re-encode |
| the whole-file check, `print(f(0,c))` after the self-dump | +13 (2,807) | ruled 2026-11-06, "yes."; the cheapest of the constructions below |
| the spelling and name searches re-run on the new text | unknown; the first run on the 826-character a.py gave -29 and -30 | stale since 10-23; 6 min a case |
| the joint letter search with b.py; pairs and restarts | unknown; b.py's own rename search moved 25 glyphs on 11-06 | never run |
| the order tuple | 0 on the final text: round 3's exhaustive search kept (0,1,2,3,4,6) | under Astra's form the tuple stays a parameter; under masks it is moot |
| the data sheet's line, 60 + 4 | ruled: stays | 65 glyphs a line would save 12 check glyphs, 70 20, 80 32; a 3-glyph check 32; neither is for now |

Expected landing of the round, ESTIMATE: Astra's form, the searches re-run,
d() first and the check print, about 2,780 to 2,790.

### The decoder: two changes that compete

Astra's bit-level history keeps the whole bit stream in one integer s, the
partial byte folded in, and keys a context as the last 8·order+x bits of s
together with the bit position x: `(s&(1<<8*q+x)-1,x)`. The accumulator k
and the masks line go; `s+=s+h` after every bit replaces `k+=k+h` and the
per-byte `s=s<<8|k%256`. It is a bijective relabeling of today's keys:
after the byte A (65) and the bits 0,1,0, today's order-1 key (65, 0b1010)
becomes (65·8+2, 3); every old key maps to one new key and back, and the
sharing of counters across orders through zero bytes is kept. Checked:
identical prediction traces on 24 cases including the a.py and reader pair
of record, and the three blocks of record (the reader under a.py, the R2
payload under b.py, the stage-4 d.py block cold at the header's orders
passed as bytes the way c.py passes them) decode byte-exact through it
(stage1/revamp-2026-11-06/check_astra.py and its logs). Astra's own text
cannot be taken as written: it counts the bytes instead of stopping at the
zero state, and it inlines the orders, which c.py passes from the stage-4
header. The nested form keeps `while y:` and the orders parameter; the
flat form (`while y|i%8:`, x=i%8) saves 7 more characters of a.py but
primes the reader worse (9 glyphs) and would need stage 4's packer check
changed. Decoding is a little slower (one big-integer add per bit): the R2
payload in about 2.6 s instead of 1.8. The four texts side by side, with per-line
counts: stage1/revamp-2026-11-06/dcompare.html.

The masks: six searched byte masks as integers in d()'s signature,
`def d(y,r,o=(0,4278255360,255,65535,2**24-1,1099511562495)):`, the masks
line gone, everything else as today (a.py +9). On the text they were
searched for (the 3,084 text, before the stage-2 round's hand passes) the
data lost 27 / 25 glyphs, net -18 / -16, the R2 payload -60 B; the six
contexts are order 0, bytes 2 and 4 back, byte 1, bytes 1-2, bytes 1-3, and
bytes 1,3,4,5; orders 4 and 6 are gone. Free per-mask weights gained about
6 bits more and do not pay for their spelling. They are fitted to b.py's
exact text, so the 20 s greedy search runs after every b.py change
(build/stage2-revamp/landD/masks/RESULTS.md; STAGE2-REVAMP-2026-11-05.md,
round 1). On the stage-3 side c.py would build the masks from the header's
orders, `[256**s-1 for s in ...]`, 20 more characters of c.py against
2,197 / 2,198 B spare on the v2 pages, until a mask search for d.py's block exists;
then the header carries masks and stage4/pack_d.py, unit_d.py and
orders_d.py follow.

The two exclude each other: both earn their saving by deleting the masks
line. Masks on top of Astra's form cost the literals in full, 33 characters
more than the order tuple in the signature plus 3 in the key
(`(s&(M<<x|(1<<x)-1),x)`), against about 25 glyphs: roughly +11 on top of
Astra's form (ESTIMATE from the 3,084 measurement). Unless a cheaper
spelling of a sparse mask under the bit-level key is found, Astra's form
wins on the numbers in hand and needs no re-search when b.py moves. The
choice is the owner's.

### The whole-file check, measured (stage1/revamp-2026-11-06/wfc.py)

| construction | a.py | typed total |
|---|---:|---:|
| `print(f(0,c))` on its own line after the self-dump | +13 | 2,807 |
| the same numbered like the lines, `print(n,f(0,c))` | +15 | 2,809 |
| each code over the text so far: `j+=len(t)+1;print(n,f(n,c[:j]))` | +20 | 2,815 |
| each code seeded by the previous line's final state, through a global in f | +17 | 2,814 |
| the owner's sketch, `g+=f(n,t+g.encode());print(n,g[-4:])` | +26 | 2,821 |
| d() first and the plain print together | +11 | 2,805 |

The plain print is the cheapest. A chain cannot beat it: f returns a
string, so the running state must live in a second variable, and that
costs more than printing one more code. The owner's sketch needs
`t+g.encode()`, the lines being bytes and the codes a string. With the
plain print a.py prints 29 codes; the sheet prints the 29th under the last
line, left-aligned, from the build.

### d() first

The listing starts with `def d(`; the alphabet line and f follow it; the
slice is `c[:414]`, 2 characters fewer. b.py becomes d plus the reader,
3,557 B instead of 3,688: the reader loads nothing from a.py's slice but
d (checked by name on the reader's syntax tree). The stage-3 prefix S2
shrinks with it; the R2 pages re-encode, as they do at every convergence.
The template's rule "k above d" and make_typed's slice rule change with it.

### The sheets

Sheet 1's listing position is fixed, not derived from the longest line:
every line is padded to 72 columns (pages/compose_leaves.py, WIDTH), drawn
at 10 mm, and the type is sized so that 81 columns fill the field to 200 mm
(pages/render_pdf.py, text_page). Line 13, 68 characters, ends about 176.5
mm; the check column starts at 190.6 mm; the 6 columns between are 4 of
padding and the 2 fixed spaces. Keeping the type and the check column: pad
to the longest line plus one and the block moves right 3 columns, about 7
mm; let line 13 almost touch the codes, one column of air, and it moves 5
columns, about 12 mm, the left margin sheet 2 has on its right (22.6 mm)
and near the R2 grid's 18 mm. WIDTH and render_pdf are shared with the
print of record's leaf builder, so the shift is a parameter, not a changed
default; the header and the code block are placed from the left margin on
their own; the QR and the instruction column follow the check column.
Under Astra's form line 13 stays the longest; the mask-literal signature
would be 60 characters.

The instructions of sheets 1 and 2 (stage1/print_sheets.py): both sheets
print the same four paragraphs, only the first sentence differs ("above"
on sheet 1, "the 28 lines of sheet 1" on sheet 2). Paragraphs 1, 2 and 4
are the owner's words of 2026-10-23, unchanged. Paragraph 3, the b.py
paragraph, was changed twice on 2026-11-06. In the
morning "The line 9@ 150/214 means: bullseyes found on current image,
total blocks held of needed" became "The line 9@ 150 means: bullseyes
found on current image, total blocks held.", the sentences "Any 217 of the
1,230 blocks write c.py: either page suffices, half a page usually. Use one
print only, label the sheets." were added, and a draft sentence "Straight
shots help" was dropped to make the text fit the page, although the owner
had said on 11-05 that telling people to take straight pictures is fine. In
the afternoon, on the owner's ruling (commit c26300b6), "Use one print
only, label the sheets." was dropped again and sheets 3-4's header went
back to MONOLITH with the block count. The numbers inside the text now come
from the build ("Any 216 of the 1,230 blocks", "After line 60", the QR
caption's line count); the PIN dict in print_sheets.py (28 lines, 32 data
lines, last line 60, alphabet line 2, 216 blocks) only refuses a build that
is not the one checked. Since the round of 2026-11-06 evening the build
gives "Any 219 of the 1,230 blocks" and "After line 54", and the PIN is 21
lines, 32 data lines, last line 54, alphabet line 14, 219 blocks (the
round's section below). Since c.py of 2026-11-07 morning the build gives
"Any 211 of the 1,230 blocks" and the PIN's blocks_needed is 211 (the
section "c.py from the seeded search" below). Ruled 2026-11-06 evening: "Straight shots help"
comes back as "Provide grey images (carefully aligned photo or scan) of
entire or partial stage 3 pages until c.py is written." (applied in
print_sheets.py, no pages emitted). Things the work found that the sheets
do not say: the interactive prompt auto-indents since Python 3.13 and
editors that auto-indent do the same (the first sentence already says
"into a.py", a file); a byte-order mark at the start of the file changes
line 1's code; Windows line endings are fine. Ruled 2026-11-06: none of it
goes on paper, "checksums will take care."; his rule of 2026-10-23 stands:
"say, the alphabet is in line x of a.py -- and you have said everything."

### Crinkler: lineage and acknowledgement

d() is an independent implementation in the PAQ1 lineage, by the record:
cm2 was written on 2026-10-18 from cited PAQ1 and lpaq1 sources, the
big-integer rANS is the project's own, and Crinkler entered the tree two
days later, read only, transliterated into priorart/crinkler/ with the zlib
licence kept and the altered files marked; no file of the chain imports
anything from it. Three design features coincide with Crinkler and not
PAQ1, and the record says independence cannot be shown because the
builders were language models. Searched sparse masks take Crinkler's idea,
which is not licensed; no licence travels with a.py, b.py or c.py. The
acknowledgement is in stage1/README.md ("Where d() comes from"), the
history in GENESIS.md (the decoder), the lineage sentence in
TYPED-STREAM.md.

## Decisions that are the owner's

- The decoder's form: Astra's nested form, or the masks, measured on the
  final text (the masks' 20 s search).
- The wording of sheets 1 and 2 beyond paragraph 3's first sentence.
- Whether the stage-1 changes ride in the regeneration before the next
  print (the stage-2 document's default: a later print).

## The order of work

1. Decide the decoder's form; it decides the c.py and header question.
2. The d() edit in stage1/template.py with its candidates, the readable
   form's comments and the codec docstrings; d() first and the check print
   with it (both ruled 2026-11-06).
3. The spelling and name searches on the new text (6 min a case), the joint
   search with b.py and pairs and restarts added.
4. The order tuple on the final text (62 s, exhaustive); the data sheet's
   line stays 60 + 4.
5. make_c under the new primer, the convergence and the print, where the
   full passes deferred on 2026-11-06 return; the listing's shift and the
   instructions ride that regeneration.
6. Masks last, if at all, re-measured on the final text.

Not pending: the alphabet, the Horner line check, the 3.11 floor, the
self-dump; and, measured and lost, the counter update, persistence of
typed lines, the look-alike map, the two-stage chain.

## Measured 2026-11-06 evening: the combinations, the masks on today's b.py, the orders (stage1/revamp-2026-11-06/, lab2 to lab5)

- The masks searched on today's b.py (the stage-2 lab's greedy, 20 s): seven, not six: byte 2 alone; order 0; bytes 2 and 4; byte 1; bytes 1-2; bytes 1-3; bytes 1,3,4,5. On today's form they type 2,779 (-15).
- Combining the styles: a mask stored as mask+1 makes the bit-level key `(s&(q<<x)-1,x)`, 14 characters, since `((M+1)<<x)-1` is the shifted mask with the partial bits filled in, for any mask. `%` for `&` is valid for orders only (powers of two): for a sparse mask it is a different, worse model (+50); and it slows the decode nine times (16.6 s against 1.9 s on the R2 payload).
- On equal terms, both with `~` indexing and no parameter: orders 2,761 (nested or flat walrus), the seven masks 2,760. One apart; the masks need the re-search at every change of b.py and 31 characters of literals. The orders are taken.
- Further spellings: `c[~h]`, `c[~y]` for the partner count, -4 characters, net -3 (the audit bans only capitals, backslash, double quote and tab); no parameter with the tuple inline, -5, net -4 (c.py passes nothing; the stage-4 header loses its orders field; d.py's block at the chain's tuple 3,946 B against 3,908); the weight stored in the counter pair (`[0,0,q]`, no enumerate) -8 characters but +5 glyphs, equal to `~`, a model change at aliased keys, and exclusive with `~`: dropped.
- a.py with everything applied (Astra's nested form, `~`, no parameter, d() first with the slice `c[:372]`, `print(f(0,c))` after the self-dump): 757 characters, 27 lines, the longest 67; the data 1,885 glyphs on 32 lines; typed 2,770; the round trip passes (a_all.py; the reader's code G6RZ in this build).
- The orders, scanned exhaustively with typed/orders_search.py on the new texts: the reader under the new a.py, pool 0..24, optimum in bytes (0,1,2,3,4,6,11,18,22,23) at 1,177 B against 1,178 at the chain's tuple, so by the typed total the chain's tuple stays (2,770; every added order costs 3 characters for at most a glyph); c.py under the new b.py, pool 0..24, optimum (0,1,2,3,4,6,19,24) at 5,592 B against 5,594 (exact through the harness 5,591 against 5,594); the stage-4 header's tuple on c.py 5,605. Cross: b's optimum is the chain's; c's optimum on the data sheet 2,774 (+4). Dropping one of 0..3 at the optimum costs, for c.py: 0 +215 B, 1 +569, 2 +279, 3 +77; for the reader: +54, +151, +64, +22. One tuple for all three texts, no parameter: the custom orders are worth 1 to 3 bytes on b.py and c.py and 42 B on d.py's block, no page anywhere.
- The R2 payload and the stage-4 block under today's seven masks: 5,510 B (against 5,587) and 3,983 B (against 3,946 at the chain's tuple, 3,908 at the header's). The stage-2 lab's exact encoder (fam.encode_int) is not usable on the 15 KB c.py: 32 minutes and 41 GB without finishing its first encode; the harness's trace encoder does each in about a second and reproduces the records.
- Ruled 2026-11-06 evening, the parameter: "take o back up as a parameter. i understand it is -4, but I'd like to retain the flexibility, and it's just a personal preference." So d() keeps `o=(0,1,2,3,4,6)` in its signature, c.py keeps passing the stage-4 header's orders, and a.py with everything applied is `def d(y,r,o=(0,1,2,3,4,6)):` with `for q in o`: 762 characters, 27 lines, the longest 67, the data 1,885 glyphs on 32 lines, typed 2,775, the slice `c[:377]`, the round trip passing (stage1/revamp-2026-11-06/a_all_param.py, lab4p.log). The whole-file print and the searches to come stand as before.
- Measured 2026-11-06 night, the line joins (stage1/revamp-2026-11-06/lab6*): the whole-file code as the last self-dump entry, `for t in c.splitlines()+[c]:`, seeded by the counter's end value and printed as entry 24, the prompts continuing from 25: -9 characters and a line, in place of the separate print; the input loop folded through a boolean, `t=s[-4:]==f(n,s[:-4].encode());n+=t` and `for j in s[:-4]*t:`, two lines fewer at no cost; the walrus in the assert, `f(0,y:=d(i,c))`, a line for 2; the flat walrus d() two more lines at the same total. A catch from the real run: `~` on the rANS bit, a bool, is deprecated in Python 3.12 and removed in 3.16 (a warning on stderr today, a traceback then), so the partner count is `c[h-1]`; `c[~y]` in the weights is safe (y an int). Making h an int costs the three characters `~` saves and two glyphs more. d() returning its history as b.py with its own text as primer: -29 characters but +76 glyphs, loses 53. Every form typed for real: wrong lines refused, b.py exact, silent.
- Ruled 2026-11-06 night: "okay, then let's try the flat d." The text of the round's start is stage1/revamp-2026-11-06/a_ruled.py: the flat walrus d() (`while(x:=i%8)|y:`) with `c[h-1]` and `c[~y]`, o as the parameter with (0,1,2,3,4,6), d() first with the slice from the start, the whole-file code as the last self-dump entry, the input loop folded, the walrus assert: 744 characters, 21 lines, the longest 66, the data 1,897 glyphs on 32 lines (23 of headroom before a 33rd), typed 2,769 against 2,794; the round trip and the real typing pass. Stage 4's packer check on `while State:` reads the walrus line instead. The masks are set aside (one character apart on today's text, a re-search at every change of b.py).

## The landing plan, 2026-11-06 night: the full convergence on the entire chain, print-ready PDFs as the output

The owner's go of 2026-11-06 night: "do the full convergence on the entire chain, with final print-ready PDFs as the output. i'll review, and print if they are good." Rulings of the evening folded in: the flat walrus d() with `c[h-1]` and `c[~y]`, o as the parameter with the chain's tuple (not pinned: the name search re-letters everything but d, which b.py and c.py call), d() first with the slice from the start, the whole-file code as the last self-dump entry ("yes, this solution is good"), the input loop folded through a boolean, the walrus in the assert, 60 + 4, no hazards on paper, the masks set aside ("they are not worth the additional typing on a.py"). The starting text is stage1/revamp-2026-11-06/a_ruled.py (744 characters, 21 lines, 2,769 typed).

The cards, each landing with its tests; the chain's tools run from the worktree root with env/bin/python:

1. **The template and the typed build** (stage1/template.py, make_typed.py, gen_readable.py, test_identity.py): TEMPLATE in roles for the ruled text (the roles Masks, Mask, Part gone; Hist the bit history; Bit the position, bound by the walrus; Ok the line's truth; Out bound by the walrus in the assert; the slice `Prog[:@E@]`); the candidates re-cut to the spellings that still have an equivalent (the partner count, the walrus condition's order, the history's doubling, the perms, the comparisons' order, the paren and list forms); bake() slicing from the start to the end of Dec; first_data_line the listing's lines plus two; the audit's binding check (Dec first, Check and the alphabet after it); gen_readable's comments for the new statements; the frozen spellings of 10-23 set aside when they do not apply, with a warning. Done when make_typed builds both cases to the ruled text under the base letters, its proofs pass (the units, the known answers, the program run as typed and as the long form, the second byte-compared build) and test_identity's mechanical, program and function checks pass. *Done in 6031ed5e, with dde6bf76's review fixes.*
2. **The reader template and the stage-4 packer** (r2reader/reader_template.py's shared block = the new d() verbatim; gen_reader_lite and gen_reader_long regenerate reader_lite_v1.py and reader_long_v1.py; test_reader_identity; stage4/pack_d.py's chain_dec reads the walrus loop instead of `while State:`; unit_d). Done when the generators run, the identity test passes, and unit_d's 12 tests pass against the new template. *Done in 6031ed5e.*
3. **The search's new moves** (stage1/search.py): pair moves in the name search (two roles' letters moved together, and swaps) and deterministic restarts (from a fixed set of starting maps), the objective and the exact pricing unchanged; the rewrite stage over the re-cut candidates. Done when a run on the new template freezes both cases and the frozen spellings rebuild byte-identically. *Done in a85e4ff0; the first run on the new template in a670ea6c.*
4. **The sheets** (stage1/print_sheets.py, pages/compose_leaves.py, pages/render_pdf.py, stage1/leaves.py): the whole-file code, the last entry of codes.txt, printed under the last listing line, left-aligned, in the listing's face; the listing block padded to its longest line plus one column of air instead of 72, the type size and the check column at the right margin unchanged, so the block moves right by the slack (a parameter of the leaf builder and the renderer; the print of record's builders render unchanged); the header and the code block stay at the left margin; the PIN set to the final build at the end. Done when a render of the current build shows the shift and the code line, and the renderers' tests pass. *Done in 6031ed5e; the PIN set to the final build (21, 32, 54, 14, 219).*
5. **The runs, in order, each in the background with a log**: make_typed both cases; search.py --freeze both cases; make_typed again; chain_v2 make and pages; b.py's rename and rewrite search under the new a.py (run_search_cv.py) to convergence, its winner landed in reader_template and regenerated; a.py's search again on the new reader, until neither moves; make_c under the new b.py to its fixed point; chain_v2 make, pages, e2e both cases; the tuple confirmed by the exhaustive scan on the final texts; the stage-4 pages unchanged, their header tests passing. *Done: a670ea6c to 7ff6b74d; the alternation converged on a.py's side in d4848ba0, make_c's fixed point in 7ff6b74d, the scans on the final texts kept the chain's tuple.*
6. **The print**: make_qr on the final a.py and data.txt; rebuild_v2 --twice for print-2026-11-0X.pdf and the per-stage PDFs, byte-identical twice, the previews, MANIFEST.txt; nothing printed. *Done: the QR codes remade in d4848ba0; the print built into build/sheets-stage1-round/, print-2026-11-06.pdf, not printed.*
7. **The record**: stage1/README, TYPED-STREAM (the decoder's key described anew), the working document's numbers, GENESIS appended, docs/TODO, the design doc's bullet, the committed long form a_readable_upper.py regenerated. *Done 2026-11-06 evening: the long form in d4848ba0, the documents after 7ff6b74d.*

## The round, 2026-11-06 afternoon and evening: measured

The landing plan above was carried out on 2026-11-06 between 17:32 and 19:52 CET, in the commits 6031ed5e to 7ff6b74d on bootstrap-next (the discovery's commits before them, 14:58 to 16:54, say "evening" and "night" for the afternoon). The typed totals are upper / lower, measured by make_typed and chain_v2 unless a search's own count is named.

### The steps, in order

- 6031ed5e, cards 1, 2 and 4: the typed program rebuilt on the ruled text (the flat decoder first, the whole-file code as the last self-dump entry, the folded input loop, the walrus assert); make_typed's audit follows; pack_d reads the flat Dec; the listing shifted and the whole-file code under its last line. Typed 2,770 / 2,769, a.py 21 lines, 744 characters, 1,898 / 1,897 glyphs, S2 3,060, the R2 payload 5,595 B, 216 blocks.
- 672809d2: e2e.py follows the new make_typed, both cases ALL PASS. Typed 2,770 / 2,769.
- dde6bf76: make_typed's audit checks the builtins against an allowlist. Typed 2,770 / 2,769.
- a85e4ff0, card 3: search.py's pair moves and five fixed restarts, no randomness; on the old template 2,770 / 2,777 exact against the old search's 2,776 / 2,779. The build's typed total unchanged, 2,770 / 2,769.
- cb5bfb9f, card 5a: r2reader/changeset/land_reader.py, the tool that lands a b.py search winner in the reader's source of record. Typed unchanged.
- a670ea6c: the first search of a.py's spellings and letters on the new template, frozen in both cases. a.py 22 lines, 744 characters, 1,870 glyphs; typed 2,742 / 2,742; the R2 payload 5,602 B, 217 blocks.
- 58336e69: the candidate line-inc-last dropped, a line more for 0.3 of a glyph smooth and nothing exact; the owner: "i like 21". a.py 21 lines, 744 characters, 1,871 glyphs; typed 2,743 / 2,743.
- cbf5d96f: b.py's first search under the new a.py landed (two flips, a commutation, eight roles re-lettered), exact 9,354 to 9,333 bits, glyphs 1,871 to 1,867; S2 3,059. Typed 2,740 / 2,742 (the count of the next step's record).
- a8b412f5: a.py's second search on the landed reader; pos-times taken in both cases. Typed 2,736 / 2,736; S2 3,058; the R2 payload 5,600 / 5,599 B, 216 blocks.
- 790e7135: b.py's second search landed (two commutations, def Combs after def Walk, one letter), exact 9,324 to 9,319 bits, glyphs 1,865 to 1,864; S2 3,058. Typed measured at the next step.
- d4848ba0: a.py's third search; the alternation converged on a.py's side (upper unchanged, lower into a basin of equal worth). Typed 2,736 / 2,738; the R2 payload with the inherited c.py 5,601 / 5,600 B, 217 / 216 blocks; the long form a_readable_upper.py regenerated; the QR codes remade.
- 7ff6b74d: c.py regenerated by make_c under the converged b.py, to its fixed point. The first run took 1,460 s on 8 workers and wrote c.py 14,930 B (sha256 `6a3920200066bc1b…`). The second run took 731 s and gave it back byte for byte. Typed 2,736 / 2,738.

### Where it landed (build/sheets/stage1/<case>/build.json, sizes.txt, pages.json, e2e.txt)

- Upper, the case of the print: a.py 21 lines, 743 characters (newlines not counted), longest line 66.
- The data sheet: 32 lines numbered 23..54, 1,993 characters including the 4-glyph checks, G 1,865 glyphs, x of 9,323 bits.
- The typed total 2,736, from 2,794 at the round's start (-58).
- The reader N 3,141 B, S2 3,058, its code RTTS, the slice a[0:367], the loop bound 55; b.py 3,508 B; the orders (0,1,2,3,4,6).
- c.py 14,930 B, 369 lines, sha256 `6a3920200066bc1b…`, CRC-32 1522083417, make_c's fixed point.
- The R2 payload 5,656 B (45,247 bits) on 2 pages, capacity 7,784 B, headroom 2,128 B; 219 blocks needed of the 1,230 (615 a page); verify_grid PASS.
- The chain e2e ALL PASS on the final c.py in both cases. b.py fed both pages closes with 609 blocks held of 219 needed, and page 1 alone with 610. c.py equals b.py[:3058] + the bundle. In the pty typing run the self-dump equals codes.txt with the whole file's code last, and b.py equals the build's.
- Lower: a.py 21 lines, 744 characters; G 1,866 glyphs, 1,994 data characters; typed 2,738 (-56); S2 3,059; b.py 3,509 B; the R2 payload 5,659 B, 219 blocks, headroom 2,125 B.
- The searched edits of record, upper (stage1/frozen_upper.json): byte-shift, key-order, head-KAP, enum-paren, out-is-num, slot-cmp, init-perm-0132, pos-times.
- Lower (stage1/frozen_lower.json): byte-shift, key-order, head-KAP, out-is-num, enum-paren, slot-cmp, yc-tuple, init-perm-1203, alpha-perm-021.
- The masks stayed out; the 21 lines stand; the data sheet's line stays 60 + 4.

### The orders on the final chain (typed/orders_search.py, upper)

- c.py under the final b.py: the exact optimum (0,1,2,3,4,6,12,21) codes to 5,653 B, 3 B (29 bits) under the chain's tuple (5,656 B). The stage-4 header's tuple (0,1,2,3,5,8,13,16) codes to 5,664 B.
- The reader under the final a.py: the exact optimum (0,1,2,3,4,6,18,21,22) codes to 1,165 B (9,318 bits), 1 B under the chain's tuple (1,166 B). The header's tuple codes to 1,174 B.
- The chain's tuple stays. The owner, 2026-11-06 evening: there is no reason to pin the orders, and the gain does not pay for the typing.

### A finding, not acted on: the inherited c.py codes smaller

- Under the round's final b.py, the inherited c.py (`7173700249b61b66…`, 15,262 B, the stage-2 revamp's build) codes to 5,601 B, 217 blocks.
- make_c's fresh output (`6a3920200066bc1b…`, 14,930 B) codes to 5,656 B, 219 blocks: 55 B more for a text 332 B shorter.
- make_c's pipeline (M1 inlines 19 aliases, M2's greedy renames start from the minified source, then M3 and M4) lands in a worse basin than the inherited text under the same primer. The fixed point is make_c's own, not the smaller text.
- Measured 2026-11-06 evening with make_typed.r2_payload.
- The choice is the owner's: keep the fixed point, let make_c start from the tree's c.py, or keep the smaller of the two. Nothing was changed.
- Resolved 2026-11-07 morning: make_c now starts from the tree's c.py, from remembered past texts and fresh, and keeps the smallest; the inherited text's descent ended at 5,471.1 B ideal, and ba241062's, kept, at 5,468.9 (the section "c.py from the seeded search" below).

### The print

- Built by bootstrap/rebuild_v2.py --twice (both cases made and paged, the sheets by make_sheets_v2 and print_sheets) into bootstrap/build/sheets-stage1-round/: print-2026-11-06.pdf, chain-2026-11-06.pdf, the stage PDFs, the previews, MANIFEST.txt and SHA256SUMS. Dated 2026-11-06, not printed.
- The stage-2 revamp's build/sheets/print-2026-11-06.pdf of 13:20 the same day is superseded by it. It was never printed.
- Its MANIFEST.txt: print-2026-11-06.pdf sha256 `d856c9fe1533eb03…`, 6 pages, 8,328,105 B; chain-2026-11-06.pdf
  `4a08a0208214aac0…`, 6 pages, 6,455,606 B; stages1-2-listing-data-upper.pdf `1147e9856f82f954…`;
  stage3-r2-pages.pdf `0fe2334970e96b4f…`; stage4-archive-pages.pdf `808c0a9226b62dd7…`, byte-equal to the
  stage-2 revamp's (the same release pages). Its stage-1 files: a.py `25a2c443854b5f14…` (764 B), data.txt
  `4c7d07bcb7e40188…` (2,025 B), b.py `bc34931676c1d099…` (3,508 B), r2/payload.bin `f84432c04dc88292…`
  (5,656 B), byte-equal to build/sheets/stage1/upper/, the build the chain's e2e passed on; c.py CRC-32
  1522083417. Two runs byte-identical (MANIFEST.txt and SHA256SUMS). The QR codes qr-a (v19-L, 93 modules)
  and qr-d (v34-L, 153 modules) read back equal to their inputs with zxingcpp; every 1-bit page round-tripped
  through ghostscript at 600 dpi pixel-equal.
- The first run stopped in print_sheets.paragraphs(): its check that the first prompt is a.py's line count
  plus one assumed the old self-dump. Since the whole file's code is the self-dump's last entry the prompts
  start at n_a + 2; the check now takes either, and build() ties codes.txt's entry count to the first prompt
  (entries + 1 == first_data_line). The second launch built both runs through.
- print_sheets.py's PIN: apy_lines 21, C 32, last_data_line 54, alphabet_line 14, blocks_needed 219. The sheets' words take their numbers from the build.
- The listing shows the whole-file code under the last line, without a line number, half a line lower (the owner's ruling of 2026-11-06).
- The sheet text carries the owner's rulings of 2026-11-06: "Provide grey images (carefully aligned photo or scan) ..." restored in paragraph 3, the headers, and "Use one print only, label the sheets." dropped.

### Typed on paper, 2026-11-07 00:04 to 00:49: typed-11-06

The owner printed the round's candidate print (print-2026-11-06.pdf of 20:10, sha256 `d856c9fe1533eb03…`, the layout before the sheet review) and ran the chain by hand (scratch/typed-11-06/; docs/EXPERIMENT-LOG.md).

- a.py: the 21 lines typed in 15 minutes without a mistake; the self-dump's 22 codes matched the sheet.
- The data sheet: the first 8 lines typed in 10 to 15 minutes. Line 24 was refused once, a lowercase y where the sheet has Y, and taken on the retype; the check column did its job. The other 24 lines were pasted from the data QR at the prompts.
- b.py (3,508 B, as the build's): four 12-Mpixel pictures of the bullseye sheets, taken with a phone camera and turned into P5 by the owner's b.sh. Any one of them closed c.py: 284, 320 and 612 blocks held from a single picture, against 219 needed. c.py came out at 17,988 B, b.py's first 3,058 bytes in front of the 14,930 B bundle.
- c.py: two 50-Mpixel pictures with flash, one of each stage-4 sheet. Page 0 alone placed 832 of 840 tiles and certified 740 of the 766 symbols; page 1 completed the volume: 201,522 B, sha256 `3f96e5811d9d2dcd…`, the record's.
- d.py unpacked the release: 134 files.

The first full typed round trip of the 21-line a.py, the folded prompts and the whole-file code. The text typed is the text of record of this round; the next end-to-end run changes it by about twenty characters, the mechanics stay.

## c.py from the seeded search, 2026-11-07 morning

The owner's order of 2026-11-06 evening: "once a and b are converged ... we want c.py to go to minimal coded size ... go for it! also remember a bunch of past configurations as possible starting points" (commit 07615123). It answers the finding above: make_c's fresh output coded 55 B worse than the inherited text under the same b.py.

### make_c rebuilt (07615123, 2026-11-06 22:41)

- The starts: fresh (M1's text), tree (stage3/c.py carried onto an M1 form forced to the tree's own alias inlines), and every stage3/seeds/*.py (a past c.py, carried onto an M1 form forced to the seed's own inlines).
- The transfer (stage3/lab/seeds.py) aligns scopes by a rename-invariant structural fingerprint, and bindings and attributes by first-occurrence order. It applies the seed's letters through temporaries and is proved by rename_equivalent; a seed's inline set is proved by m1_equivalent.
- The sweeps run to convergence (--sweeps, cap 12), and an outer loop of passes runs M2, M3 and M4 again (--passes, cap 3). The starts run best-first.
- Swap moves in lab/search2.py: when a better letter is refused as unsound, the holders in the binding's scope chain are offered the exchange. Each exchange is screened in the window, proved by names2.rename's bijection check and confirmed by a full evaluation. With swaps=False the searcher is byte-identical to the old one (tested).
- The write rule: the output is written when its full-evaluation bits under the primer are below the tree's c.py's; otherwise the tree's c.py stays. The two-cycle partner run is gone, since b.py has not depended on c.py since 2026-11-05.
- --dry writes everything under build/stage3/dry/ and nothing to stage3/. A written c.py is copied to stage3/seeds/<sha16>.py and listed in stage3/seeds/README.md, the memory of configurations.
- The dry smoke, the tree start with one sweep: 45,245.3 to 44,596.7 bits, the R2 payload 5,656 to 5,575 B (32 swaps in M2, 9 in M4).

### The run (c442f916)

The run took 25,903 s on 8 workers, from 2026-11-06 22:42 to 2026-11-07 05:53. The primer was the round's upper b.py (3,508 B, `bc34931676c1d099…`, S2 3,058). Each start ran M2 to convergence, M3 and M4, in three passes. The record is build/stage3/make_c.json (starts_table) and the run's log. Ideal bytes are the full-evaluation bits over 8.

| start | ideal B at start | ideal B at end | bits at end | c.py bytes at end |
|---|---|---|---|---|
| seed `7173700249b61b66…` (the inherited c.py) | 5,600.8 | 5,471.1 | 43,769.0 | 15,261 |
| seed `2730f9824cc45aef…` | 5,632.3 | 5,479.3 | 43,834.3 | 15,249 |
| seed `fe019f32f7951661…` | 5,642.5 | 5,481.7 | 43,853.4 | 15,253 |
| tree `6a3920200066bc1b…` | 5,655.7 | 5,502.4 | 44,019.2 | 14,928 |
| seed `ba2410628294b73c…` (kept) | 5,956.0 | 5,468.9 | 43,751.5 | 15,279 |
| fresh | 6,097.1 | 5,502.3 | 44,018.4 | 14,935 |

- Kept: ba241062's descent. It is the oldest seed (commit 3d632706, 2026-11-05 13:10), the worst start of the six and the best end.
- c.py 15,279 B, 367 lines, sha256 `3a89c7115d438440…`, CRC-32 262886750, 43,751.5 bits under the primer.
- It beats the tree's c.py (45,245.3 bits) by 1,493.8 bits (186.7 B), so the rule wrote it.
- It is remembered as stage3/seeds/3a89c7115d438440.py; the folder now holds six texts.
- The fresh start and the tree start end within 1 bit of each other, 5,502 B, 33 B above the kept text.

### The chain on it

The reader of record unchanged (code RTTS); upper / lower.

- a.py, b.py and the typed totals unchanged: 2,736 / 2,738.
- The R2 payload 5,470 / 5,472 B, from 5,656 / 5,659.
- 211 / 212 blocks needed of the 1,230, from 219.
- Headroom 2,314 / 2,312 B of 7,784.
- The chain's e2e ALL PASS in both cases. b.py fed the two nominal pages holds 610 and 607 blocks upper, 611 and 611 lower. c.py equals b.py[:3058] + the bundle. The pty typing run passes.
- print_sheets.py's PIN: blocks_needed 211; apy_lines 21, C 32, last_data_line 54, alphabet_line 14 unchanged.

### The print

- Built twice byte-identical into bootstrap/build/sheets-c2/ (MANIFEST.txt, SHA256SUMS).
- print-2026-11-07.pdf, sha256 `04c8c1da487e6e9d7e79cca7fe8ccf4ba3a618b501e49278d463ef68949db51e`, 6 pages, 8,288,113 B.
- The sheet review's layout (bootstrap/SHEETS-REVIEW-2026-11-06.md, items 1 to 8, merged in 5c640fb4 and 058d1a80), dated 2026-11-07.
- The stage-3 headers read "C.PY - STAGE 3 MONOLITH (211 BLOCKS)".
- Its stage-1 files are the round's: a.py `25a2c443854b5f14…` (764 B), data.txt `4c7d07bcb7e40188…`, b.py `bc34931676c1d099…` (3,508 B); r2/payload.bin `b05a3aacd1fb3e14…` (5,470 B) upper, `00ab6ff8be080351…` (5,472 B) lower.
- Not printed.

### Open

- Closed 2026-11-07 (84182f7c, 23:41): stage3/unit_c.py's check_prefix expected b() in b.py's slice, which c.py has carried itself since 2026-11-05. It now requires that the slice defines d and no function b, and own_crc32() checks c_readable.py's crc32() against zlib. The commit reports unit_c.py ALL OK.

## The generators prepared for the next run, 2026-11-07 night

The owner's words of the night: "everything else sounds exciting! don't gate by achieving line break only. every char can count. prep everything for a next end-to-end run, but let the current convergence conclude." The % key was left out by him.

### The study

- Refuted, not to be tried again: the binary read of a.py; a dedicated cross-scope exchange move; the walrus counter update; finishing single moves after an empty pair round.

### What was built, a.py's side (dc8de54e)

- stage1/search.py prices the reader as the build builds it: S2 baked per program, the check code computed on the baked text, C from make_typed's pack. The frozen start now prices at the build's 2,736, where it priced 2,735 before.
- It decides by the exact typed total, every character counted (chars + ceil(bits/5) + 4 per line of 60), in place of the smooth total. exact_choice() works over the cached maps under a floor from ideal bits with a measured margin of 3 bits (the worst measured 1.81, checked on every run).
- It scores with the C mirror (rw/ev.py's Handle, one per worker and tuple) in place of the Python model: equal to the bit, 27 to 34 times faster per evaluation. --python-model switches back.
- Its starts: the frozen map, the other case's letters, and every map in stage1/seeds/ (the six frozen maps of the round's three searches). Each start goes through the rewrite pass and the best after it is kept. A frozen run's winner is added to the folder.
- The four cold restarts are replaced by 12 kicks (4 with --fast), each re-lettering 2 to 4 roles of the highest-regret cells. --dry DIR writes search.json and the reader copy under DIR, and nothing to stage1/.
- Three new candidates in stage1/template.py: zero-pair (`[0]*2` for `[0,0]`), byte-primer and byte-out (the byte index `//8` as `>>3` one occurrence at a time). key-swap is widened to apply after zero-pair. The TEMPLATE text and the frozen files are unchanged, and the chain's build is unchanged (a.py `25a2c443…`).
- stage1/joint.py, new: the joint letter transposition over a.py and the reader at once. A pair of letters is exchanged in a.py's frozen map and in every reader binding spelled with either letter, proved by names2.rename, and priced as make_typed builds it. Its proposals are stage1/frozen_<case>.joint.json and a candidate reader for land_reader.
- joint.py on the frozen texts: upper six swaps, 9,323 to 9,288 exact bits, typed 2,736 to 2,725; lower five swaps, typed 2,738 to 2,727. a.py stays at 743 characters.
- A fast dry run of search.py upper on 2 workers: 2,735 (-1) from the frozen start with zero-pair, 62 s.

### What was built, b.py's side (2067a7ed, 5b928d14, d567cbf0; merged in 036cc48e)

- The swap moves reach the reader's rename search: r2reader/changeset/rw/reader_searcher.py loads stage3/lab/search2.py's Searcher, with a guard that keeps the reserved d out of any module-level swap. With --swaps 0 the run is byte-identical to rw/search2.py's.
- Four order rewrite families in r2reader/changeset/rw/rewrites.py: assoc (reassociation of `*`, `&`, `|`, `^`), sub (the order of +/- terms), minmax (the order of min/max arguments), iter (the tuple order inside max/min/sum over a generator).
- Their soundness rests on r2reader/changeset/rw/intkinds.py's type inference: no float anywhere in the text, then a fixed point of int kinds over the bindings.
- The soundness: the whole generator must be pure; any reference to a float-producing builtin is refused, not only a call; chained assignments give no container kind (aliasing); bool is a kind apart from int; no reorder where an inner clause can use up a stateful iterator.
- The tail's z: in r2reader/reader_template.py the primer at the reader's close takes the frame's letter z, in place of sharing c with Posed. reader_lite_v1.py was regenerated (two lines); the long form is unchanged.
- Only the tail's z is in the committed reader. The search winners are proposals, to land by replay or land_reader.

Measured on the reader of record under the record's a.py (RTTS), run_search_cv.py to convergence (--phases 6 --sweeps 6 --rounds 60 --workers 2), exact cm2_enc bits, glyphs ceil(bits/5):

| configuration | exact bits | glyphs |
|---|---|---|
| the record, old search (control) | 9,323 | 1,865 |
| swaps alone | 9,299 | 1,860 |
| order families alone | 9,262 | 1,853 |
| swaps + order families | 9,216 | 1,844 |
| tail z alone, no search | 9,303 | 1,861 |
| tail z, old search (control) | 9,303 | 1,861 |
| full stack (tail z + swaps + order families) | 9,192 | 1,839 |

- The data sheet holds 1,860 glyphs on 31 lines; 1,865 needs 32.
- The order candidates on the reader of record: 806 (sub 699, iter 59, minmax 48).

### The tree against the print

- The tree after the merge (build/sheets/stage1/<case>/sizes.txt, rebuilt for the new reader): upper a.py 743 characters, G 1,862 glyphs, x 9,306 bits, 32 data lines, 1,990 characters, typed 2,733, the reader's code 8ZTA.
- Upper: the R2 payload 5,471 B, 212 blocks, under the c.py tuned to the old primer.
- Lower: G 1,868 glyphs, x 9,339 bits, typed 2,740, the R2 payload 5,473 B, 212 blocks.
- The reader's code and b.py's text changed with the tail's z; b.py's length did not (3,508 / 3,509 B).
- The committed print of the morning (2,736, RTTS, 211 blocks) is therefore the print-of-record candidate. The tree's reader of record has moved on for the next run.

### The next end-to-end run

- In order: b.py's search with swaps and the order families; a.py's search; the joint stage; make_c under the new b.py; the chain's e2e; the print.
- It starts on the owner's go.
- Expected from the measurements: the data sheet at about 1,840 glyphs on 31 lines, before the searches re-balance.
- Under today's a.py (743 characters) that is 743 + 1,840 + 124 = 2,707 typed, 29 under 2,736.

The committed long form stage1/a_readable_upper.py follows the tree's chain build (the tail's z, 8ZTA, since 2026-11-07 morning), one step ahead of the print of 2026-11-07 (RTTS); test_identity passes. The other fast lanes pass (66 tests on 2026-11-07 morning: stage1's search and joint tests, stage3's seeds and swap tests, the reader's identity, rewrite and searcher tests, stage4's unit_d).

## The all-out run, 2026-11-08

The owner's order: "rebase the branch, and then run the 5 stage all-out reconstruction with optimal results, stage 5 for both the existing cmy with r0850 q=0.7 and cmy8 with r0775x0850x0700 q=0.7 ... do full searches, optimisation, convergence on the stages". The run's logs go from 2026-11-08 00:21 CET (the reader's first search) to 10:51 (the chain's e2e on the new c.py). Stages 1 and 2 are the seven commits d9144b4f to aae8c3ad. Stages 3 to 5 and the print are in the gitignored build/. The typed totals are upper / lower, measured by make_typed and chain_v2 unless a search's own count is named.

### Stages 1 and 2: the alternation

The start was the tree of the night: typed 2,733 upper and 2,740 lower with the reader's tail z, against 2,736 / 2,738 in the print of 2026-11-07. Each cycle ran the reader's search (run_search_cv.py with the swap moves and the order families, 8 workers), its landing by hand on reader_template.py's TEMPLATE and by changeset/land_reader.py --write, a.py's search (search.py --freeze with the C mirror, the seeds and the kicks, 8 workers), and the joint stage (stage1/joint.py). The logs are b-search-{1..4}.log, search-upper-{1,3,4}.log, search-lower-{1..4}.log and joint-{1,2,3}-{upper,lower}.log. There is no search-upper-2.log: cycle2.log records cycle 2's searches only as rc=0. search-lower-2.log is lower's search under the transposed reader (2,746 to 2,697).

| cycle | the reader's search (exact bits, glyphs) and its moves | a.py's search, typed | the joint stage | typed after the cycle |
|---|---|---|---|---|
| 1 (d9144b4f, ac66727e, 0b20f17f) | 7 minutes; 9,306 to 9,195 bits (-111), 1,862 to 1,839 glyphs; five letter moves and 23 rewrites; typed 2,706 / 2,719 after the landing, the data sheet on 31 lines | 2,706 to 2,705 upper, 2,719 to 2,705 lower | upper seven swaps km jn tv fn hi ac gi, 9,181 to 9,148 bits, 2,705 to 2,698; lower six swaps tv kn im ik jn fn, 2,705 to 2,698; the upper proposal landed on both sides (49 of the reader's 140 roles re-lettered, lane D re-keyed); lower's own search under the transposed reader 2,746 to 2,697 | 2,698 / 2,697 |
| 2 (7f686b11, 81683b8e) | 6 minutes; 9,148 to 9,138 bits (-10), 1,830 to 1,828 glyphs; ten rewrites and one letter exchange in def Bulls (Span x to j, Hits j to x); typed 2,697 / 2,698 after the landing | 2,697 to 2,695 upper, 2,698 to 2,696 lower | upper no move; lower one pair ag, worth 1 bit and no glyph, not landed | 2,695 / 2,696 |
| 3 (c4aed699, aae8c3ad) | 4 minutes; 9,140 to 9,127 bits (-13), 1,828 to 1,826 glyphs; five rewrites, two of them undoing cycle 2's at the same sites, and three letter moves over five roles (Fit en to n, Read n to en, Cells h to v, Timing v to h, Walk_Cell p to bs); typed 2,693 / 2,694 after the landing | 2,693 to 2,692 upper, 2,694 to 2,693 lower | no move on either case | 2,692 / 2,693 |
| 4 (aae8c3ad) | 38 s; 9,125 bits, 9,123.1 ideal, nothing moved (text moved False) | not run | not run | 2,692 / 2,693 |

- The reader moved 111, 10 and 13 exact bits in its three landings.
- a.py's searches moved 1, 2 and 1 upper and 14, 2 and 1 lower, besides lower's search of 49 under the transposed reader.
- The joint stage moved once, in cycle 1: 7 glyphs upper.
- In cycle 2 the upper case landed one glyph short of the search's count. a.py's 4-glyph reader code (97AB to PTYN at byte 708) is part of the primer the reader is coded under, and the search prices against the primer as it stood.
- In cycle 3 two of the five rewrites moved back sites that cycle 2 had moved. They oscillate with the primer's reader code.
- One slip in cycle 1: a.py and b.py were remade once without the pages; lane C caught it and the pages were remade.

### Where it converged (build/sheets/stage1/<case>/sizes.txt, pages.json; make-final-*.log, pages-final-*.log)

- Upper, the case of the print: a.py 21 lines, 743 characters (newlines not counted; 764 B), longest 66.
- The data sheet: 31 lines numbered 23..53, 1,949 characters including the 4-glyph checks, G 1,825 glyphs, x of 9,125 bits.
- The typed total 2,692, from 2,733 at the run's start (-41) and from 2,736 at the print of 2026-11-07 (-44).
- The reader N 3,145 B, S2 3,062, its code 8CCP, the slice a[0:367]; b.py 3,512 B, sha256 `351d686f134efe23…`; the orders (0,1,2,3,4,6).
- Lower: a.py 21 lines, 743 characters; G 1,826 glyphs of 9,129 bits, 1,950 data characters; typed 2,693; S2 3,062; code 8ccp; b.py 3,512 B, sha256 `d3f290e3cbd69bb9…`.
- The long form stage1/a_readable_upper.py was regenerated from this build. test_identity and the five reader lanes pass.
- The reader's order scan under the final a.py (typed/orders_search.py, pool 0..24): the exact optimum (0,1,2,3,4,6,11,18,22) codes to 1,092 B, 1 B under the chain's tuple (1,093 B). The chain's tuple stays.

### Stage 3: c.py from the seeded search under the final b.py (make_c-full.log; build/stage3/make_c.json)

make_c ran from 02:16 to 10:48, 30,706 s on 8 workers, under the final upper b.py (3,512 B, `351d686f134efe23…`, S2 3,062). It had seven starts: fresh, the tree's c.py (`3a89c7115d438440…`, itself one of the six texts in stage3/seeds/) and the five other seeds. Each ran three passes of M2, M3 and M4. Ideal bytes are the full-evaluation bits over 8.

| start | ideal B at start | ideal B at end | bits at end | c.py bytes at end |
|---|---|---|---|---|
| tree `3a89c7115d438440…` | 5,495.9 | 5,471.6 | 43,773.0 | 15,279 |
| seed `7173700249b61b66…` | 5,619.2 | 5,477.9 | 43,823.5 | 15,262 |
| seed `2730f9824cc45aef…` | 5,644.9 | 5,486.0 | 43,888.1 | 15,259 |
| seed `fe019f32f7951661…` (kept) | 5,657.2 | 5,466.5 | 43,732.1 | 15,257 |
| seed `6a3920200066bc1b…` | 5,682.8 | 5,478.7 | 43,829.8 | 14,932 |
| seed `ba2410628294b73c…` | 5,958.2 | 5,474.1 | 43,792.8 | 15,285 |
| fresh | 6,095.0 | 5,495.9 | 43,966.9 | 14,919 |

- Kept: fe019f32's descent, the fourth-best start.
- c.py 15,257 B, 368 lines, sha256 `721b184e2a8ec223…`, CRC-32 3154591661, 43,732.1 bits under the primer.
- It beats the tree's c.py `3a89c7115d438440…` (43,933.9 bits under this primer, the R2 payload 5,492 B) by 201.8 bits (25.2 B), so the rule wrote it.
- It is remembered as stage3/seeds/721b184e2a8ec223.py; the folder now holds seven texts.
- The seven ends lie within 29.4 B ideal of each other, 5,466.5 to 5,495.9 B. The six ends from past texts, the tree's and the five seeds, lie within 19.5 B.
- The chain on it: the R2 payload 5,467 / 5,466 B, 211 / 211 blocks needed of the 1,230, headroom 2,317 / 2,318 B of 7,784; verify_grid PASS.
- The chain's e2e ALL PASS in both cases (e2e-upper-final.log, e2e-lower-final.log). b.py fed the two nominal pages closes with 612 blocks held of 211 needed upper, and page 1 alone with 612. c.py equals b.py[:3062] + the 15,257 B bundle.
- The c.py order scan under the final b.py (pool 0..24): the exact optimum (0,1,2,3,4,6,17,23) codes to 5,464 B, 3 B (26 bits) under the chain's tuple (5,467 B). The tuple stays.
- Stage 3's own lanes on this c.py, run on 2026-11-08 evening (stage3-lanes-2026-11-08.log): `unit_c.py` ALL OK (16:54; both forms, both cases, the synthetic payload and the stage-4 payload of 201,817 B, d.py and d.ata byte-exact). `e2e_c.py run free --case upper` and `--case lower` (result_c_free_upper.json 17:03, result_c_free_lower.json 17:12): c.py on the five free pages of the stage-4 sheets of record closed in 48.1 / 55.4 s with the payload's 201,817 B and sha256 `acc3edcb584310e5…`, wrote d.py and d.ata byte-exact and nothing else, and `d.py tree` restored the 134 files (1,800,765 B) in 511.0 / 467.7 s with none missing, extra or different. The e2e material of 2026-11-04 (the old payload's pages) was set aside as build/stage3/e2e/material-2026-11-04 and rebuilt from today's stage4-release-pages.pdf.

### Stage 4: the payload re-packed (stage4-e2e.log; build/stage4/stage4.json)

- e2e_d.py all --fresh, with the finder's readme in its words of 2026-11-07: the stage-5 step, 1200 or 2400 dpi, --dpi-force.
- The tree from paper-store-rel 9c906f86: 134 files, 1,800,765 B, manifest `3a9e5c01ca28…`.
- d.py 13,004 B, 295 lines, sha256 `d54c9fe4de42…`, unchanged.
- The orders search took 67.4 s and found (0,1,2,3,5,8,12,16,35); d.py cold codes to 3,904 B at it.
- d.ata 197,901 B (from 197,603), CRC-32 0cc18271, the stream 1,753,139 B in 128 files.
- The payload 201,817 B (from 201,522) = 12 (n, the nine orders, the 2-byte length) + 3,904 + 197,901, sha256 `acc3edcb5843…`.
- 2 pages by the planner, 15,168 B under the 2-page line of 216,985 B.
- The sheets dated 2026-11-08: 2 pages, holo3 byte-exact on the arch and arch40 variants.
- The order scan on d.py cold (pool 0..38; every subset of 4..20, 131,072 tuples, then the forward pass over 21..38) confirms (0,1,2,3,5,8,12,16,35) at 3,904 B as the optimum. The old header's (0,1,2,3,5,8,13,16) codes to 3,908 B, the chain's (0,1,2,3,4,6) to 3,946 B.

### Stage 5: two rows from one payload (build/stage5/cm2/pack.json, cm2-final/, rt-cm2-final/rt.json, print/*-sheets/sheets.json)

- The tag export remade from paper-store-rel release-1-export: 1,861 files, tree 27235d0d.
- pack_e.py --jobs 8 into build/stage5/cm2 took 7,500 s wall, with pauses for the stage 1-2 searches: e.ata 9,660,447 B, e.py 52,540 B before the strip (stage5-pack.log).
- finish_e.py: e.py 40,701 B with the three head lines naming paper-store-rel; payload.bin 9,703,936 B as ustar, sha256 `a54ffb5e418d0489…` (stage5-finish.log).
- roundtrip_e.py on 2 jobs, beside make_c: e.py ran 11,783.5 s; 1,861 of 1,861 files, 51,037,462 B, 0 differences; tree id OK; the git checks OK (commit 9c906f86, tag release-1-export).
- The pages for both rows: A4-6mm, q 0.7, headed by sheets_e.py with the stage-4 header rule, dated 2026-11-08 (stage5-pages.log).
- c2-cmy-r0850@52x36 for the HP M281 (the rgb route), under build/stage5/print/cmy-r0850-q07-sheets/: 9 pages; print.pdf 63,613,745 B, sha256 `e2b831c304e39c51…`; print-duplex.ps 130,241,856 B, sha256 `45c4b6cbb815d862…`.
- c2-cmy8-r0775x0850x0700@52x36 for the Xerox AltaLink C8245, under build/stage5/print/cmy8-3w-q07-sheets/: 7 pages; print.pdf 30,293,890 B, sha256 `a9debe68991ea862…`; print-duplex.ps 217,035,192 B, sha256 `385cf3838ead4cac…`.
- The cmy8 row goes to the AltaLink because the M281 refuses CMY8: its rgb route prints single-toner cells only, and CMY8 has overlap states. The AltaLink's composite cmyk1 route takes the K header mask as the M281's pages do.
- The simulated round trips, the chain's rule before a print: the headed pages rendered by ghostscript at 1200 dpi RGB (-dUseFastColor), then holo3 (`confetti3.py decode --format … --dpi-force 1200` per scan, --workers 2, --diag 8023).
- cmy: VERIFIED, 9,703,936 B byte for byte; K 23,076 of 23,058; 6,784 tiles unknown; cpu 979.6 s (holo3-cmy.log).
- cmy8: VERIFIED, byte for byte; K 25,739 of 23,058; 2,160 tiles unknown; cpu 1,601.5 s (holo3-cmy8.log).
- The evening's build (0058b0f4, build/sheets-run4/stage5/) added the owner's third row, c2-k-r0850@52x36 for the M281: 18 pages, print.pdf `c607d49766dc1cd0…` 49,603,355 B, print-duplex.ps `79f75cec90584d19…` 140,797,166 B. Its simulated round trip ran on 2026-11-08 evening, the 18 headed pages rendered at 1200 dpi grey, holo3 with `--dpi-force 1200` per scan and `--workers 8 --diag 8023`: VERIFIED, byte for byte; K 22,973 of 22,921; 95,099 jobs, cpu 4,753.9 s, 16:48 to 17:27 beside the stage-3 lanes and the size lab (holo3-k.log). A first launch had stopped at the receiver's argument check (the 18 dpi declarations folded into one word by the shell).
- Nothing printed.

### The print of stages 1 to 4

- The QR codes remade for the new a.py and data sheet by make_qr.py: qr-a v19-L, 93 modules, 764 B; qr-d v33-L, 149 modules, 2,042 B; both read back equal with zxingcpp.
- print_sheets.py's PIN: apy_lines 21, C 31, last_data_line 53, alphabet_line 14, blocks_needed 211.
- Built by rebuild_v2.py --twice into bootstrap/build/sheets-run2/: print-2026-11-08.pdf, chain-2026-11-08.pdf, the stage PDFs, the previews, MANIFEST.txt and SHA256SUMS.
- Its MANIFEST.txt (the build of the evening, bootstrap/build/sheets-run4/, after the build grew stage 5, the reading copy, the
  vector print and the 1-bit text sheets): print-2026-11-08.pdf sha256 `bfc0924d88140ca4…`, 6 pages, 3,878,775 B (the first build of the day,
  with sheets 1 and 2 as grey JPEG, was `5eae363fd50c574e…`, 8,236,140 B); print-2026-11-08-vector.pdf `524727ac6b6c35f4…`, 6 pages, 971,654 B;
  chain-2026-11-08.pdf, the reading copy, `9b49ce6586097c35…`, 6 pages, 3,152,706 B; two runs byte-identical (MANIFEST.txt and SHA256SUMS); the QR codes
  remade with make_qr.py from segno 1.6.6 and zxing-cpp 3.1.1: qr-a version 19-L, 93 modules,
  a.py 764 B sha256 `bd8dbaf2fa32bee2…`; qr-d version 33-L (from 34), data.txt sha256 `6afcc89fc3127b0f…`, both read
  back equal; the headers' date 2026-11-08, "C.PY - STAGE 3 MONOLITH (211 BLOCKS)"; the stage-1 files byte-equal to
  bootstrap/build/sheets/stage1/upper/, the build the e2e passed on; not printed.
- The manifest's two stage labels (2026-11-08 evening): make_sheets_v2.build() wrote "stage 2 sheets" for the R2 pages (the C.PY monolith, sheets 3 and 4) and "stage 3 sheets" for the 1i200-k pages (the stage-4 payload). Corrected in the code to "stage 3 sheets" and "stage 4 sheets"; rebuild_v2.py --twice into bootstrap/build/sheets-run5/ (17:29 to 17:41) gave two byte-identical runs and SHA256SUMS equal to sheets-run4's for every file but MANIFEST.txt, whose only difference is those two lines (rebuild-run5.log). sheets-run4's MANIFEST.txt was given the two corrected lines in place and its SHA256SUMS line updated (76 of 76 files check); sheets-run4 stays the build of record.
- On paper, the compact vector print (the owner, 2026-11-08 evening, docs/EXPERIMENT-LOG.md): printed from sheets-run5's print-2026-11-08-vector.pdf, pages 1 to 4 at 69 % two to a side, pages 5 and 6 at 90 %, the stage-4 page again at 100 %. Sheets 1 to 3 read from 12 MP phone photos of the 69 % print: a.py typed (764 B, the build's sha), the data rows typed and the QR codes read, b.py and c.py equal to the records byte for byte. Stage 4 at 90 % did not resolve (the cell is 2.7 dots there); at 100 %, scanned at 600 dpi, it solved completely (lattice 3.009 px a cell), and a 50 MP phone photo of it recovered the tiles moderately; d.py and d.ata equal build/stage4's byte for byte. The tree d.py restored (134 files) was then used as the finder would: its driver built an env (Python 3.15.2, free-threaded) and its receiver read the 90 % print's 600-dpi scan, declared at 540 dpi for the scale, back to the stage-4 payload byte for byte (770 symbols certified of 767 needed; the scan c.py had not resolved). The chain of 2026-11-08 has closed on paper from stage 1 to the restored receiver tree (docs/EXPERIMENT-LOG.md, 2026-11-08 21:58). The bitmap print of record is not printed.
