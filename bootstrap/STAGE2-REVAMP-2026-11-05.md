# Stage 2 revamp, 2026-11-05: the working document

Superseded 2026-11-06: the plan of this opening (copies into the pages'
spare, cuts paid by copies, eight steps) is the round's starting frame,
kept as the record; what landed is the residue code with no header (the
sections from "The landing plan, 2026-11-06" on), and the round's record
for the tree is bootstrap/r2/LANDING-2026-11-06.md. Until the commit of
2026-11-06 nothing below was committed.

The stage-2 round spends the pages' 46 % spare on copies first, so that one
sheet alone carries every chunk twice or three times, and then lets those
copies pay for cuts in b.py; the cm2 orders are searched again on b.py's
final text, as the owner asked on 2026-11-05, a compliant PGM reader is to
be priced well under the 165 glyphs refused on 2026-11-04, and the work runs
in eight steps with the print last. The stage-3 round landed on
2026-11-05.

## Where stage 2 stands today

Stage 2 costs the finder 2,316 typed data glyphs on 39 lines, inside a chain
total of 3,258 glyphs (upper case) or 3,259 (lower). b.py, the program those
glyphs decode into, reads two R2 pages that are 46 % empty.

**The chain.** Sheet 1 is a.py, 28 lines and 786 characters, typed by hand.
Sheet 2 is the data sheet, 39 lines typed at a.py's prompt; a.py's cm2
decoder d turns it into b.py. Sheets 3 and 4 are the R2 bullseye pages; b.py
reads them from 8-bit grey PGM scans or phone photos and writes c.py as its
own definitions plus the decoded block, so c.py inherits every function of
b.py (the decoder d, the CRC-32 b, the PGM reader cb and the rest). c.py
then reads the stage-4 pages.

**The typed total.** 786 (a.py) + 2,316 (data glyphs) + 39 lines × 4 check
glyphs = 3,258. The data glyphs are the base-32 spelling of b.py's cm2-coded
text, so b.py's price moves with its compressed size, not with its character
count. The chain's order tuple is (0, 1, 2, 3, 4, 6); b.py's text is coded
with a.py's own text as primer.

**b.py as it stands** (bootstrap/r2reader/reader_lite_v1.py, the typed
region without the shared d): 138 typed lines, 3,778 characters, 3,564
without indentation (count_reader.py), 21 top-level statements. The walk v,
the seed finder dd, the main loop, the finder be and the timing scanner sp
are three fifths of it.

| Statement | Lines | Characters | What it does |
| --- | --- | --- | --- |
| v | 24 | 527 | the walk from seed to neighbour blocks, pose per block |
| dd | 16 | 505 | the seed finder over timing runs |
| main loop | 18 | 383 | prompt, read a frame, pool chunks, print the progress line |
| be | 12 | 363 | threshold, seeds, rotation vote, the header from any bullseye |
| sp | 11 | 362 | the timing-run scanner |
| a | 8 | 258 | bits from samples, CRC check with one-bit repair |
| fr | 7 | 181 | pose refinement by offsets |
| ax | 6 | 147 | the axes for pitch and rotation |
| f, rb, cb | 12 | 362 | the block sampler, the bilinear read, the PGM reader |
| the rest | 24 | 690 | b, p, the tables y i ou u, w, ft, the write of c.py |

**The R2 pages.** Format v1: modules of 12 printer dots at 600 dpi (0.51
mm), every 26-byte chunk printed 3 times, 204 chunks per page, 5,304 B per
page and 10,608 B on two. Ruling 29 puts copy 1 of every chunk on the other
page, so each page already carries every chunk once or twice. c.py codes to
5,685 B at the landing commit, 219 chunks, which leaves 4,923 B spare; the
uncommitted round 2 of 2026-11-05 in the worktree has 5,548 B, 214 chunks
and 5,060 B spare, 244 B more than one page holds. The second page's own
group is 10 to 15 chunks, so most of its 615 slots are white. The typed
reader closed one page of a two-page payload alone only from a flatbed scan;
from a phone frame it fell 2 to 6 chunks short on 2026-10-20, and that was
never re-measured after the tie-break fix.

**Files of record.** reader_lite_v1.py and R2-FORMAT.md (b.py and the page),
count_reader.py (the typed subset), stage1/make_typed.py and chain_v2.py
(the build: make, e2e, identity, pages; about 20 s a make),
stage3/LANDING-2026-11-04.md and STAGE3-REVAMP-2026-11-03.md (what the last
round changed), docs/TODO.md's stage 2 section (the owed list), and the
stage-3 discovery's verified ledger in scratch/stage3-discovery-2026-11-03
(6,284 quotes by topic).

## What this round is for, in the owner's words

The brief of 2026-11-05 sets four aims and two constraints. Everything
below is quoted; nothing is paraphrased.

**The aims.**

- "figure out what kind of changes can be done and should be done to reduce the amount of typed characters of the stage 2 data sheet, if the bulls-eye payload sheet should be redesigned, to make it more robust or simplify b.py, and to make sure c.py gets decompressed and created correctly."
- "deeply examining b.py for how to make it shorter semantically and syntactically, and by improving compressability are good goals."
- "we want to print 2 sheets, but any one sheet should be enough in terms of payload to decode completely -- so we can't just <expletive> away the 'empty' space. we can also consider going from 12/3 to 14/3 or 12/4 if appropriate. room to explore." (12/3 is the page's geometry as ruled on 2026-10-18: modules of 12 printer dots, 3 copies of every chunk.)
- "we should also optimize orders given to the decompressor for c.py iff the result is not too much more typing." And: "note that d() now works differently -- if the best orders for c.py are also good orders for b.py we could even consider changing the orders default in a.py -- saving the typing in b.py (and vice versa)." And on 2026-11-05 at 14:51: "the interesting question will be what the optimal tuple is for b(), and then see if that works for c.py (or can be amended to the optimum). we'll leave that to stage 2 work."

**The constraints.**

- "the pgm reader: we default to the current stage 2 reader, unless creating a better one is easily done."
- "astra has some ideas on how to make stage-1 shorter, which will change end to end numbers, we'll get there later."

And on the record itself, 2026-11-05: "you talk about previous rulings:
please know those are not set in stone. we are re-doing b.py, honoring what
we learned and decided in the past, but open to all changes that improve the
result."

**The stage-3 landing's framing of this round**
(bootstrap/stage3/LANDING-2026-11-04.md): "The spare on the pages is the
lever this round did not have before: capacity can be traded for a simpler
or sturdier page and reader." Its questions to answer first, with numbers:
"how many typed glyphs the cheapest compliant cb would cost; what the 46 %
spare on the pages buys in reader simplicity and in reading from phone
pictures (bigger blocks, bigger modules, fewer blocks, more copies); whether
the declined winners of the reader search and the port fixes pay now that
the chain's build takes 20 s; and what the finder's text on the sheets must
say when it is done."

**Earlier words that still steer the work.**

- Ruling 15 (2026-10-20): "Simplify the reader. We need good enough recovery, not perfect."
- Ruling 13 of 2026-10-19, left open: "Maybe we could discuss patterns that require less code to localize or decode" (bootstrap/RECORD-2026-10-19.md:89-95; STAGE3-REVAMP-2026-11-03.md:2894).
- 2026-11-03, on the pages (STAGE3-REVAMP-2026-11-03.md:2930): "less data means more redundancy. more blocks the encoder can replicate so the page is not empty..."
- 2026-11-03, on orders (STAGE3-REVAMP-2026-11-03.md, appendix): "we can and will optimize orders throughout all stages. for c it will be smallest size, for b it will be least typed."
- 2026-11-04 (STAGE3-REVAMP-2026-11-03.md:2250-2255): "having looked at the netpbm 'standard', i guess we need to be standard-compliant. maxval and comment lines included." and "for now we finish and aim for optimal c.py. b.py and the bullseye format come when we have settled."

**On what counts as worth taking**, the owner on 2026-10-20 to 10-22: "Go
for these optimisations if they are safe and net typing positive."; "-1
glyph may be noise ... but why not? it costs NOTHING?"; "also if we have
several little things where we say 'oh saving 'small x' is not worthwhile'
-- we'll never reap the combined benefit!"; "the option of 120 glyphs saved
is no small thing."; "note the wall time, at these absolute numbers, is
totally irrelevant."; and, on a 40-character guard for a.py, "nope. also,
users do have copy-paste if they need it. partial storage and recovery would
be nice, but we don't have the space for that in a.py. it should be SMALLER,
not bigger."

## The earlier rulings, as the record we build on

These are what was learned and decided, each with its reason; the owner on
2026-11-05: "please know those are not set in stone. we are re-doing b.py,
honoring what we learned and decided in the past, but open to all changes
that improve the result." A ruling below is a starting point, not a fence; a
refusal by measurement is re-measured under the new conditions before it
counts. Numbered rulings are bootstrap/RECORD-2026-10-20.md's unless another
file is named; the quote is the owner's, the pointer is where it stands.

**On the page.**

- 2026-10-18 (RECORD-2026-10-18.md:297-299): "Leaf 5 geometry: 12 dots / 3 copies preferred"; "12/2 is rejected (both copies of a chunk die to centre-symmetric damage)". Then "grid size 12/3 baked, yeah."
- Ruling 1 (:94): "Bullseyes in the body; the reader poses on whatever bullseyes a frame holds; frames may be partial."
- Ruling 2 (:108): "Empty slots stay white" ("you can leave modules completely empty"; "pick a robust method, I'm good with it").
- Ruling 3 (:112): "No magic word, 2-byte length, the header in every bullseye block."
- Ruling 19 (:290, :314): "feel free to hand craft block placing to maximize resilience, if the algorithmic approach is weak." The half-page trade-off under it: "OPEN, the owner's ruling; the 46 mm design stands meanwhile."
- Ruling 20 (:315): "The block CRC is bound to the payload's header".
- Ruling 29 (:620, :649): "The copies of a chunk go to different pages; the slots stay as designed"; "implement your variant."
- Ruling 63 (:1993): "not its business. assume good labelling of sheets"; and "say, the alphabet is in line x of a.py -- and you have said everything".
- Ruling 65 (:2047): "blocks are chunks with redundancy, yes? use blocks for terminology. chunks is confusing."

**On the reader.**

- Ruling 15 (:225): "Simplify the reader. We need good enough recovery, not perfect." Acceptance is "closes the payload from a reasonable SET of frames", never one frame alone.
- Ruling 23 (:339): "The first header read in a session is the payload's".
- Ruling 45 (:1270-1281): "all useful improvements from the ideation session are ok with me, including the CRC thing." The refused stay refused: `len(c)==n`, the nearest sampler, the 1-D equaliser, the finder without the column comb, fix #2 as specified.
- Ruling 52 (:1440-1447): "okay. ruled text it is."; "S2's deferred second walk and the finder's threshold are owed lines, not part of this text."
- Ruling 53 (:1451): "3.11+ it is."
- Ruling 56 as amended (:1546): "no need for the filename. the previous line holds the input." The line is `9@ 500/557`.
- Ruling 58 (:1738): "yes, b.py may include the literal @".
- Ruling 59 (:1792), the grey padding: "sounds completely beneficial. show me the diff -u here, and then apply the change with all consequences."
- The typed subset (bootstrap/r2reader/count_reader.py): lines of at most 72 characters; no ';', no '~', no '@' outside a string literal; no imports, floats, complex literals or true division; builtins limited to input, open, print, len, range, sum, min, max, abs, enumerate, sorted, int, ord, chr, bytes, bytearray, str; d, q and k never bound at module level.
- 2026-11-04 (STAGE3-REVAMP-2026-11-03.md:2302), a b.py re-saved by an editor: "not our problem to solve."

**On the chain and its build.**

- Ruling 33 (:879, :902-903): "as of now, do no decoupling etc. we want ideal sizes first."
- Ruling 60 (:1812): "we have the time, do the full convergence before generating the pdf of stage 1-3."
- Ruling 62 (:1956-1991): "let's use these payloads as is for now -- there might be one more regenration round in a few days." The reader search's declined winners fold into the next regeneration; V4 is "a candidate V4 for the format round's second pass, after the port fixes".
- Ruling 67 (:2106), the fixed point rule d': "i think this is exactly the right choice".
- Ruling 68 (:2271), the whole-file check for a.py: "let's keep this in mind for the future. not doing that right now."
- 2026-11-03 (STAGE3-REVAMP-2026-11-03.md:487-492, the record's wording of the rulings): "b.py's CRC is c.py's; the prefix is one slice, spelled for the fewest typed characters." and "the check of c.py's CRC in b.py goes with its baked number; the sheets' own CRCs carry the integrity of the bytes, and the Plate is owed one sentence: a c.py that fails to compile means b.py and the sheets are from different prints."
- 2026-11-03 (STAGE3-REVAMP-2026-11-03.md:801): "the orders are optimised at every stage, c.py's for size, the data sheet's for typing."
- 2026-11-03 (STAGE3-REVAMP-2026-11-03.md:238-240): "the bullseye format and b.py do not change in this revamp. The candidates above, the second round, the two cuts and the half-page placement, are revisited later, once the c.py that fulfils the wishlist exists and its size on the pages is known." That later is now.

**On the PGM reader.**

- 2026-11-04 (STAGE3-REVAMP-2026-11-03.md:2243-2256): 16-bit PGM, "valid netpbm formats."; "i think we support only p5, right?"; "that's a valid constraint. let's stay with 8 bit p5. comments, we may have to allow after all."; "having looked at the netpbm 'standard', i guess we need to be standard-compliant. maxval and comment lines included."; for c.py's parse, "follow netpbm. if it reads 16 bits, that's fine."
- 2026-11-04 (:2285, :2290-2292): "as long as djpeg and pngtopam|ppmtopgm keep working..."; "put it into a todo for b.py? the question is, what would we accrete in additional typing in stage 2, and should we then also re-use the pgm parser in c.py."
- 2026-11-04 (:2343-2345): the compliant cb at +165 typed glyphs, "unacceptable"; c.py calling b.py's reader, "nope."

## Questions to answer first, with their numbers

Two of the brief's questions the record already answers; the other eight
need one measurement each, none of them a print.

**Answered by the record.**

- *Do the cm2 orders pay?* Not on today's texts. The data sheet's exhaustive optimum, (0, 1, 2, 3, 4, 6, 17, 22), codes 1 B under the chain's tuple and types the same number of glyphs; c.py's best tuple saves 2 to 3 B of the 5,060 B spare; a tuple spelled in b.py's call costs about 11 to 14 typed glyphs (estimated from 20 raw characters at 0.59 glyphs per character), and a.py's default changed to c.py's best was built and typed 3,265 against 3,258. One tuple serves both decodes today, and it is the right one. (STAGE3-REVAMP-2026-11-03.md:759-795, :2589-2604; stage3/LANDING-2026-11-04.md:551-600; stage4/README.md:115-122.) The owner's 2026-11-04 reading of "d() now works differently" matches the record: d lost its count on 2026-11-03 and stops at state zero, its orders parameter dates from ruling 43, and the tuple lives only in a.py's text. What stays open is the owner's line of 2026-11-05 at 14:51: "the interesting question will be what the optimal tuple is for b(), and then see if that works for c.py (or can be amended to the optimum). we'll leave that to stage 2 work. finding 13,21 is cool." So the tuple is searched again on b.py's final text, and c.py is checked under it or b.py's call amended, at the typed price of the amendment.
- *Is one sheet enough?* By the format, yes: ruling 29 puts copy 1 of every chunk on the other page, so each page carries every chunk, and "either sheet can be lost whole; only the loss of both sheets is fatal" (STAGE3-REVAMP-2026-11-03.md:310-311). The owner on 2026-11-04: "you understand we have triple replication in play, so if we print 2 pages, one page retrieval is actually enough?" What is thin is the margin: on the sheet that is not a chunk's home, that chunk stands once (:284-287), and 381 of the second page's 615 slots are white. By the reader, not yet: one page of a two-page payload closed alone only from a flatbed scan; a phone frame fell 2 to 6 chunks short on 2026-10-20 (RECORD-2026-10-20.md:2142-2147), before the tie-break fix, and nobody re-measured it.

**To be measured, in this order.**

1. *Does today's b.py close one page alone from phone frames?* The number: chunks closed per single-sheet pool. The phone photos on disk are of the three-page print of 2026-10-20, from before ruling 29, and the two-page prints of 10-23 and 10-26 were only flatbed-scanned, so this runs on the camera simulator's frames of the current pages (1.5 to 2 samples per module, blur 0.30 to 0.45) and on the 57-capture set that never ran on the rewritten reader (RECORD-2026-10-20.md:832-833); phone pictures of the printed sheets need a go. The one datum after the tie-break fix: the e2e of 10-23 read 15@ 390/390 from the first page's nominal render in the upper case, and 15@ 389/390 then 15@ 390/390 in the lower (CONVERGENCE-2026-10-23b.md:112).
2. *How full is each page, slot by slot?* Copies per chunk on each page and the white slots. No count exists for the printed pages (STAGE3-REVAMP-2026-11-03.md:3006); the generator and bootstrap/r2/draw_copies.py give it in minutes. Today's estimate, by two readings that disagree by 15: the first page full, with fourth copies of its own chunks; the second page is the home of chunks 204 to 213 and has 381 of its 630 blocks white by the 11-05 session's count, holding the first page's 204 chunks once each.
3. *What does each page option give?* Chunks per page and copies per chunk per sheet for: 12/3 as printed; 12/3 with the white slots filled with the other group's chunks (a generator rule, no reader change); 12/4, four copies in four bands (the band tables PI1, PI2, SKIP and OVERFLOW are three-band, so a new placement); 14/3, which no longer fits the 21 × 30 grid on A4 (REVIEW-2026-10-20.md:22) and so means a new grid of about 145 to 157 chunks a page; the one-page case by content, c.py at or under 5,304 B, 244 B below round 2; and the one-page case by geometry, 12/3 at 32 block rows, which the spec's own area rule allows (r2/NOTES.md:46-47): 21 × 32 blocks less 15 bullseyes is 657 slots, three copies of up to 219 chunks on one sheet, at the price of a 276.9 mm grid that displaces the header box and a new three-band placement. The reader is scale-free and knows no bands, so every one of these is a generator change at zero typed cost; what differs is the strip guarantee, which the three-band MILP placement certifies at 46.30 mm and a new placement must certify again.
4. *What does a bigger module buy on phone pictures?* The floors are 2 samples per module at blur 0.45 module, or 1.5 at 0.40 (R2-FORMAT.md:297-302). The 2026-10-20 phone frames had 7.1 to 11.1 pixels per module (RECORD-2026-10-20.md:1252). Blur in module units, not sampling, is the limit on whole-page frames; a 14-dot module lowers blur by a sixth. In paper terms a 14-dot module raises the tolerated blur from 0.229 mm to 0.267 mm and costs a third of the capacity and a new grid (arithmetic, not a measurement). The number to get: the blur of a phone frame of the current print in module units, against the floor.
5. *What is the cheapest compliant cb?* Today 4 lines, 116 characters. The measured compliant form V8 costs 165 typed glyphs (12 lines, 290 characters), V16 with 16-bit reading 186 (STAGE3-REVAMP-2026-11-03.md:2307-2350); the spend: about 30 characters refusing junk before a number, 13 on the magic, 11 to 13 on a short raster, the rest the token loop. The survey of 214 build PGMs found 24 with a comment, every one before the dimensions and none after the maxval (build/stage3-revamp/shape/pgm/survey.json). Candidates to price: comment lines skipped before the dimensions only, the maxval read and capped at 255, the raster taken from the byte after the maxval's delimiter, the magic checked or not. The budget is the owner's.
6. *What does each reader cut save and cost?* The record's prices, on the 2026-10-22 text and names: the walk 424 glyphs, the main loop 394, the finder 291, the comb 224, the finder's binarise, rotation, seeds and header step 197, "four parts carry 46 % of the text" (r2reader/ideation/IDEAS-2026-10-22.md:73-96). Candidate cuts priced there: per-block pose if a carrier is found, 60 to 90 glyphs; timing-crossing seeds, 40 to 70, high risk; the ring check, about 110; a wider quiet ring, 120, a format change; the header as a data block, 30. Never priced: the one-bit CRC repair in `a` (257 CRC trials a failed block, 41 to 48 % of the time), the four refinement levels of `fr`, the rotation vote in `be`. The measurement: the cm2 cost of each function and of each cut on today's text through the chain's encoder (20 s a build), then the acceptance sets A to I and the 129 captures per cut, with single-sheet pools once question 1 is settled.
7. *Do the declined winners and the port fixes pay now?* The declined winners are worth 2.9 and 3.5 bits (CONVERGENCE-2026-10-23.md:66; -23b.md:35): nothing on their own, free inside the next regeneration. The port's three fixes (page-wide pitch consensus, a seed-quality rule, the dedupe) are what the format round's 114 to 155 glyphs were lost to, and their cost is unmeasured (RECORD-2026-10-20.md:1615-1619). They are worth pricing only after the cuts of question 6, on the same text.
8. *Is c.py created correctly in every case the chain covers?* The e2e lane proves LF, CRLF and pty typing and b.py's read giving c.py byte for byte. Open: the round trip under Python 3.11 (ruling 53's floor) was never run; the CRLF negative now hangs, since the zero-state d has no end on a wrong primer; the owner on 2026-11-04 at 18:26, "not our problem to solve", so the e2e negative is rewritten when next touched; a sheet from another print is refused block by block because the block CRC is bound to the header (ruling 20), and the Plate owes the sentence about a c.py that fails to compile.
9. *What must the sheets say?* The header still reads "C.PY - STAGE 3 MONOLITH" (stage1/print_sheets.py:85) while the c.py sentence is already current in the uncommitted print_sheets.py (it writes d.py and d.ata); the b.py paragraph names "8-bit grey PGM (P5) files, e.g. djpeg -grayscale" and nothing about comments (print_sheets.py:233-247). Ruling 63: "assume good labelling of sheets".
10. *How much of a.py moves with stage 1?* The brief defers it, but any a.py change re-rolls the data sheet and S2, so its place in the sequence is before the print, not after.

## Work items

The spare on the pages is spent on redundancy first, and the redundancy then
pays for reader cuts. Three of the eleven items cost typed glyphs; the rest
are generator, build or text work.

| Item | What it gains | Typed cost | Risk | Source of the price |
| --- | --- | --- | --- | --- |
| A. Copies into the white slots (generator rule, 12/3 kept) | every chunk at least twice on each sheet; today once on the sheet that is not its home | 0 | the 46.30 mm strip certificate holds for the three designed copies; the extras only add; walk time grows with ink | STAGE3-REVAMP:284-311; R2-FORMAT.md:131-178 |
| A'. Four copies in four bands (12/4) | the same, by design, with a certified strip | 0 | a new MILP placement; 153 chunks a page | R2-FORMAT.md:241-247 |
| B'. One page twice by 32 block rows (12/3 kept) | 657 slots a sheet, three copies of up to 219 chunks; each sheet alone has the full designed resilience | 0 | a new three-band placement for 32 rows; the header box moved; margins near 10 mm | r2/NOTES.md:46-47; R2-FORMAT.md:49 |
| B. One page twice by content (c.py at or under 5,304 B) | the same page as B' | 0 | 244 B of c.py to find; stage 3's work, not stage 2's | LANDING:466-477 |
| C. Reader cuts paid by the copies | the big functions carry 46 % of the text; the record prices some cuts at 30 to 120 glyphs each | negative (saves) | chunks lost on the acceptance sets; the gate is ruling 15 with single-sheet pools | IDEAS-2026-10-22.md:73-96, :344-395 |
| D. A compliant cb | netpbm's reading of 8-bit P5: comments, maxval, the raster from its delimiter | +165 for the full form; a cheaper form unmeasured | none to the chain; the e2e lane | STAGE3-REVAMP:2307-2350 |
| E. The text pass (rename and rewrite searches, convergence) | tens of bits a round; the declined winners for free; Crinkler masks last | negative | none; build time | CONVERGENCE-2026-10-23.md:59-67; RECORD:771-775 |
| F. Orders | the optimal tuple for b.py's final text, then c.py checked under it or b.py's call amended (the owner, 2026-11-05) | 0, or about 14 if the call is amended | none | LANDING:551-600 |
| G. c.py created correctly | the e2e lane after every change; 3.11; the CRLF negative rewritten; a mixed-print negative; the Plate's sentence | 0 | none; the hang on a re-saved b.py is ruled "not our problem to solve" | STAGE3-REVAMP:2294-2306 |
| H. The finder's text on sheets 3 and 4 | the header and paragraph brought current; one sheet enough said in words once it is true | 0 | none | print_sheets.py:85, :233-247 |
| I. 14-dot modules (14/3), closed 2026-11-05: 12 dots stay | a sixth less blur in module units on phone frames | 0 | a new grid, bullseye positions and placement; every floor re-measured; 145 to 157 chunks a page | REVIEW-2026-10-20.md:22; R2-FORMAT.md:297-302 |
| J. The second format round (V1 to V4 with the port fixed) | up to 114 to 155 typed, minus the fixes' cost | negative, net unmeasured | the port fixes are robustness fixes too (false seeds at 1.05 to 2.06 × pitch) | RECORD:1577-1619; format-round/RESULTS-2026-10-22.md |

**What done looks like, item by item.**

- **A, A', B.** bootstrap/r2/gen.py places the copies; draw_copies.py renders the two sheets with "chunk copy/max_copy" labels for the owner; verify_grid passes; the acceptance sets close from single-sheet pools; the single-sheet phone close is measured on the existing photos. B needs c.py 244 B smaller than round 2, which is stage 3's lever; B' reaches the same page from the generator alone, with a placement for 32 rows and the header box moved; so B is handed to stage 3 or dropped once A, A' or B' is in.
- **C.** Candidates, with the record's prices where it has them: the one-bit CRC repair in `a` (257 trials a failed block, 41 to 48 % of the time; unpriced), `fr`'s four refinement levels (unpriced), `be`'s rotation vote (unpriced), the ring check (about 110), per-block pose with a carrier (60 to 90), timing-crossing seeds (40 to 70, high risk). Refused once by measurement and open to re-measurement under the new copies: `len(c)==n`, the nearest sampler, the 1-D equaliser, the finder without the column comb, fix #2 as specified (ruling 45). Done means a table of glyphs saved against chunks lost per set, the owner's picks landed in reader_lite_v1.py with count_reader.py clean, and c.py still inheriting d and b by name.
- **D.** Three forms priced through the chain (build/stage3-revamp/shape/pgm/variants holds V8 and V16 and the 33 header cases): comment lines skipped before the dimensions only; comments anywhere before the raster; with and without the magic check. Done means the 33 cases read as pnmtopnm reads them, the chosen form in b.py, and the sheets' PGM sentence matched to it.
- **E.** The searches re-run under the chain's own primer at the fixed point (CONVERGENCE-2026-10-23.md's rule), the declined winners folded, two search variants never run (one under the upper-case primer, unconstrained, from the names of record, changeset/RESULTS-2026-10-22.md:2783; a.py's length-neutral renames searched jointly with b.py, :490), and the Crinkler masks searched once on the final text and taken only if they pay.
- **G.** The e2e lane (LF, CRLF, pty; b.py's read gives c.py byte for byte) after every change; a 3.11 interpreter found for the owed round trip; the CRLF negative rewritten for the hang, ruled "not our problem to solve"; a mixed-print negative added to e2e; the Plate's sentence written.
- **H.** The header line and the b.py paragraph ruled by the owner and rebuilt in the PDF; R2-FORMAT.md's stale numbers (10,133 B, 475 B spare) and its step 7 (the retired B2 assert) corrected.
- **I, J.** Not started unless question 4 (blur on phone frames) or the settled text of C says so.

**Parked earlier, with the ruling that parked it, and open again if a number
says so.** The two-stage chain with larger modules and primer decoupling,
ruling 33 ("we want ideal sizes first"); syndrome decoding, a speed idea
only; a QR page in R2's place, closed on 2026-10-22; the whole-file check
for a.py, ruling 68, stage 1's.

## The sequence

Eight steps, one deliverable each, the owner's answer between them;
measurements before designs; nothing in the tree without a go; the print
last. Steps 1 and 2 need the tree only to read.

1. **The numbers.** Questions 1 to 5 of section 4, on captures and builds that exist: today's b.py on single-sheet pools of the 2026-10-20 and 2026-10-26 photos and the 57-capture set; the slot census of the printed pages; the capacity table of the page options; the cb forms through the chain; the orders re-confirmed on round 2. One table per question, into this plan.
2. **The frame.** The page target chosen among A, A', B' and B, and the single-sheet gate written down: which acceptance sets must close from one sheet, pooled across frames as ruling 15 says.
3. **b.py's cost map and the cuts.** The cm2 cost of each function and of each candidate cut on today's text; the acceptance sets per cut under the chosen placement; the table of glyphs saved against chunks lost; the owner's picks.
4. **The reader lands.** The cuts, cb and the declined winners in reader_lite_v1.py; count_reader.py clean; the chain rebuilt (make, e2e, identity, pages); c.py re-coded under the new b.py to its fixed point (ruling 67); the typed total and the spare recorded.
5. **The generator lands.** The placement of step 2 in gen.py; verify_grid; the renders; the acceptance sets with single-sheet pools; the two labelled PNGs.
6. **The second format round**, only if the owner wants it on the settled text: V1 to V4 with the port fixed, priced net.
7. **The words.** The sheets' header and paragraph, the Plate's sentence, the TODO lines closed, R2-FORMAT.md and the workplan's measured record.
8. **Stage 1, then the print.** Astra's stage-1 ideas re-roll the data sheet and S2, so they go in before the print, not after; then one generation and one convergence (make_typed, make_c under the new b.py, the pages, the QR codes remade with segno and zxing-cpp from a scratch directory, the chunk pin), the print of record on a go, the scans and phone reads, the EXPERIMENT-LOG line.

What each step unblocks: 1 unblocks the choice in 2; 2 fixes the gate that 3
and 5 are measured against; 3 and 4 move b.py's text, which moves the data
sheet, S2 and c.py's coded size, so 5's pages are built only after 4; 6 and
7 touch neither the text nor the placement; 8 is the only physical step.

## Decisions that are the owner's (answered 2026-11-06, each in its place below)

- The page target: copies into the white slots at 12/3 (A), four bands (A'), one page twice by 32 block rows (B'), or one page twice by 244 B out of c.py (B), or none of these if the residue code is taken. Ruled 2026-11-05 on the module size: "i think we can stay with 12, as resolution is good enough even for casual pictures, as long as they accumulate." So 14/3 (item I) is closed and question 4 needs no number. Answered: none of them; the residue code ("if the residue is the more robust check, use that"; the frame of 2026-11-06, "agree"), every slot a block, any 217-or-so of 1,230.
- The single-sheet gate: which sets must close from one sheet alone, pooled across frames. Answered by the format: either page alone closes, each half alone closes (measured, step A); a quarter does not.
- Whether reader cuts may lose chunks on the sets when the copies cover the loss, and how many. Answered: no copies exist; the cuts kept are those the measurements showed load-bearing (the white test out, the rest kept; "Where step 1 closes").
- The glyph budget that makes a compliant cb "easily done". Not reopened: the PGM reader thread stays deferred (docs/TODO.md).
- The half-page trade-off, open under ruling 19 since 2026-10-20: the 46.30 mm strip, or straddling at 8.74 mm. Closed by v2: no header, no copies, the halves close alone.
- The words on sheets 3 and 4 (the header still says MONOLITH) and the Plate's sentence about different prints. Answered in step E ("BULLSEYE PAGE"; the owed Plate sentence rewritten in bootstrap/README.md).
- Whether stage 1's changes ride in the same regeneration before the next print. Answered 2026-11-06: no; "a.py will also change ... so, for the optimisation step this time, pick a known-reasonable solution", the a.py pass follows this round.
- Whether the stage-3 discovery's ledger method is run again for the typed-rung topics it left out. Not raised again; open in docs/TODO.md.

## The linear code: research, three designs, verified, 2026-11-05

The owner's question of 2026-11-05: "each chunk is a factor in a linear
equation with 219 factors or whatnot, so we solve an overdetermined linear
equation system (cheaply, in b.py) to decode the integer that the decoder
will decompress? ... xor combos sound fairly cheap if encoded correctly, or
maybe there is a way to have a solver that weeds out coefficients that are
off... some internet research, some research, some discussion is
warranted." Three designs were written in the typed subset and counted,
each checked by two verifiers with different lenses, with a judge and a
fact-check; the drafts, tests and the judge's full text are in
build/stage2-revamp/lincode/ (gitignored).

**The answer.** Every slot on both sheets can carry a block that works
together with any other 213, from anywhere on either sheet, to give back
the payload, and the cheapest way is not XOR. Each block holds the payload
integer's remainder after division by its own 208-bit number, and b.py
rebuilds the integer by the Chinese remainder theorem. That adds 66 typed
characters, measured at 94 glyphs through the chain's encoder, and needs
exactly 214 of the 1,230 blocks, never more; with one more line (86
characters, 106 glyphs) it also recovers from a wrong block once a later
photo alone holds 214 good ones. The XOR code over every slot costs about
the same (75 characters, 95 glyphs) but cannot promise "any 214" and needs
2 to 10 more. Keeping today's copies and filling only the leftover slots
with XOR parities costs one and a half times as much (152 glyphs) and
survives less. Today, for reference: one copy of every chunk is needed; at
80 % random slot loss nothing decodes.

| Design | Blocks needed of 1,230 | Half a sheet alone | Characters, counted | Glyphs, measured (with checks) | Decode per photo | A wrong block |
| --- | --- | --- | --- | --- | --- | --- |
| XOR over every slot | 214 plus 1.6 on average; 224 gives 99.9 % from any random set; a run of consecutive slots needed up to 10 extra | yes, 133 of 133 strips of 300 | +75, 4 lines | +95 (+103) | 20 to 45 ms | none: one that enters the basis stalls the session until restart |
| Copies kept, XOR parities in the 588 leftover slots, leave-one-out weeding | one parity per chunk with no surviving copy, plus 1.6; 80 % random loss decodes 70 % | not measured at half; page 1 gone and 40 % of page 0 lost: 100 %, at 60 % lost: 48 % | +221, 7 lines | +152 (+164) | 0.05 s clean; 2 to 8 s to weed one wrong block; 13 to 20 s every photo with two | one: yes; two: no |
| Remainder code, plain | exactly 214, any 214; 213 can never decode | yes | +66, 4 lines | +94 (+102) | 24 ms at 214 blocks, 335 ms at 1,230 | repaired only by a later good read of the same slot; otherwise a stall |
| Remainder code with the reset line | exactly 214 | yes | +86, 5 lines | +106 (+114) | the same | recovers once one later photo alone holds 214 good blocks (the judge's own 8-seed test, not adversarially checked) |
| Remainder code, leave-one-out over the first 222 stored | 215 to weed one wrong block | yes | +139, 6 lines | +140 (+152) | up to 5.3 s with one wrong block; 5.5 s every photo with two | one: yes; two: no |

The measured glyph cost of the new text is 1.3 to 1.4 glyphs per
character, not the 0.6 of b.py's average: arithmetic the primer has never
seen compresses badly. Every glyph figure swaps the new tail into the built
b.py with S2 held at 3,944; a chain build was not run.

**The cheapest viable decoder**, the plain remainder code, replacing
b.py's tail from `e,n,s,t=` to the end. count_reader: 142 lines, 3,844
characters (+66, +4 lines), longest line 69, no violation.

```
e,n,s,t=b'',0,{},'?'
while n<1:
 r=0
 try:
  r=input('file: ').strip()
  h,j,z=cb(r)
  c,e=be()
  m=len(c[1])
  for x in v(*c)if e else[]:s[2**208-int.from_bytes(x[:2])]=x[2:]
  if e:
   sz=int.from_bytes(e[:2])
   t=(sz+25)//26
   g,j=0,1
   for o in s:
    h,z,l,x=1,0,j%o,o
    while x:h,z,l,x=z,h-l//x*z,x,l%x
    g+=j*((int.from_bytes(s[o])-g)*h%o)
    j*=o
   n=g<256**sz<j and b(g.to_bytes(sz))==int.from_bytes(e[2:])
  print('%d@ %d/%s'%(m,len(s),t))
 except:
  if not r:break
  print('cannot read')
if n:
 c=open('b.py','rb').read()
 o=d(g,c)
 open('c.py','wb').write(c[:S2]+o)
```

The judge recommends one more line right after the `n=` line,
`if j>256**sz:s={}`, which throws the store away when enough blocks are
held but the check fails, so that a later photo holding 214 good blocks
decodes (143 lines, 3,864 characters, +106 glyphs). The payload integer
goes to d() directly; its bytes are formed only for the CRC.

**The printer's side.** Each block is the 2-byte offset c, then the
payload integer's remainder after division by 2^208 - c as 26 bytes, then
the CRC-32 as today. The offsets are the first 1,230 values of c below
65,536 for which 2^208 - c has no prime factor below 65,536, so that the
moduli are pairwise coprime; there are 3,334 such offsets, the 1,230th is
24,575, and the sieve takes 5.6 s in gen.py. The header stays. The three
copies and the designed placement go: every slot carries a distinct block,
and "any 214 of 1,230" replaces the 46 mm strip guarantee. When the
payload length is a multiple of 26, 215 blocks are needed; the generator's
check carries that.

**What the verifiers corrected.** XOR code: "300 of 300 at 80 % loss" is
too strong, 98.7 % expected and 295 of 300 rerun; no weeding exists; a
2^-32 chance per photo of a false finish without a full-rank guard; the
row rule had to start at index 512 (8 of 133 strips never reached full
rank from index 0). Copies plus parities: Python does not walk small
indices in ascending order at 300 stored keys, so weeding times depend on
read order; above 13,702 B it fails silently; the progress line counts
parities. Remainder code: safer than claimed (a false write about 2^-160,
not 2^-64) and less live than claimed (a wrong block under an offset that
does not exist is never overwritten and stalls the session, 4 of 4, which
the reset line answers); the leave-one-out variant reuses c as a loop
variable; reusing h, j and z as working variables is safe today by
symtable.
count_reader rejects pow(), so the drafts use `**` and `%`.

**What stays uncertain, and the measurement for each.**

- How often a wrong block passes its CRC on real reads: about 6e-8 per
  damaged read by estimate, since a() tries 257 candidates. Count the
  repaired blocks when today's reader runs over the existing R2 scans.
- Whether the gain holds on real damage: every survival figure is from
  random or disc-shaped losses. Mask real scans of today's pages in the
  shapes of tears and folds and count readable blocks per region; a
  physical run needs a go.
- The glyph cost on the real chain: one build with the new tail.
- Decode time on the finder's machine: 335 ms per photo with all 1,230
  blocks here; the image work was not timed beside it.
- The reset line: the judge's own test only; it does not help when the
  same wrong block comes back in every photo.
- Capacity: the remainder code tops out at 3,334 blocks, about 5 pages;
  the XOR code at 558 chunks. To be written into R2-FORMAT.

**Prior art.** Printed systems add redundancy across blocks in small fixed
groups or by repetition: PaperBack one XOR recovery block per group of 2
to 10; Micr'Olonys 3 parity emblems per 17, its bootstrap pages without
error correction; Optar Golay codewords across strips; QR structured
append one XOR parity byte. Rateless XOR codes appear only in
screen-to-camera streaming. No source prints random XOR combinations
across blocks on paper. The remainder idea is the redundant residue number
system of the coding literature; the research did not search its history.
Sources the fact-check could not support: RFC 6330's failure rates (page
read in part), MacKay chapter 50 (403), arXiv 1408.2660's 1 % target (for
k = 10,000, not 1,000), PaperBack's column rotation (overstated),
Micr'Olonys's line count (two figures); a dozen others were not checked.

**What it changes in this plan.** Items A, A', B' and B (copies and
placement) become moot if the code is taken: every slot holds a distinct
block, half a sheet decodes, and the page geometry questions reduce to
phone margin against block count (at 14 dots and about 450 slots a page a
half sheet holds 225 against the 214 needed). The price, 94 to 106 typed
glyphs, is what the reader cuts of item C must give back.

**The owner's replies of 2026-11-05, on the report above.** On the reset
line: "sounds liek a good property to have." On the module size: "i think
we can stay with 12, as resolution is good enough even for casual pictures,
as long as they accumulate." On the unmeasured items: "i guess we'll have
to find out, then :-) so far this sounds like a good solution." And two
questions, answered here.

- "its bytes are formed only for the CRC: could we compute the CRC
  differently, to save on this transform?" The transform, `.to_bytes(sz)`,
  is 13 characters; a check computed on the integer instead, the header
  carrying the payload integer modulo the prime 2^32 - 5 and b.py testing
  `g%4294967291==int.from_bytes(e[2:])`, saves 5 characters and keeps a
  32-bit end check. The larger saving is to drop the payload check
  altogether: the range guard `g<256**sz<j` already rejects a wrong
  reconstruction with probability 1 - 2^-128 at 214 blocks (the product of
  the moduli is 44,512 bits against a 44,384-bit payload range), and more
  strongly with more blocks, while every block is still bound to this
  payload by its own CRC-32 (ruling 20). That removes
  ` and b(g.to_bytes(sz))==int.from_bytes(e[2:])`, 45 characters, roughly
  50 glyphs, to be measured; b() stays defined, since c.py inherits it.
  The header's 32-bit field can stay as it is or hold the modular residue;
  the 20-bit header check and the orientation proof are untouched.
- "once a later photo alone holds 214 good ones: don't they get combined /
  accumulated across photos?" They do: the store pools blocks across every
  photo, as today, and with this code the pool is the whole game, any 214
  distinct blocks from any photos. The reset line only forgets what was
  pooled up to a failing check (enough blocks held, the check false, so a
  wrong block is inside), and pooling resumes with the next photo; "a
  later photo alone" was the worst case, not the rule. The one case it
  does not cover is a misread that repeats in every photo of the same spot;
  re-feeding the other photos, which are files, or shooting the other sheet
  gets past it, and the leave-one-out variant at +140 glyphs would find the
  bad block instead.

**Ruled 2026-11-05, evening, on the report and the replies above.** The
payload check goes: "if the residue is the more robust check, use that. no
need to have conceptually to redundant checks." Leave-one-out replaces the
reset line: "once we have enough blocks, leave one out becomes a simple
loop. which will normally terminate at the first candidate set?" (a loop
around the reconstruction, about 40 characters by estimate, to be
measured). The ring pitch is the measurement's to pick: "you pick the right
number. this was just an idea." The bullseye matrix runs in parallel and
includes the resized rings and more white around the rings. The PGM
reader: "not sure we should even change it, or depend on the user to do
things right." One tolerance, comment lines before the dimensions, is
priced; nothing else. Open from the owner's question "do you think there
is a path to moving crc from b.py into c.py?": the modular block check
(the 34-byte word of header and block divisible by the prime 2^32 - 5, one
expression in b.py, b() gone from b.py and a CRC-32 back in c.py's text),
to be priced and its minimum distance enumerated before it is taken.

## Step 1, 2026-11-05 evening

The owner: "go with all the things we can do in parallel, 1-3, and pieces
of 4 when they are ready". Six work packages, each under
build/stage2-revamp/<name>/ with a RESULTS.md:

- residue/: the residue tail priced in every variant (plain; without the
  payload check; with leave-one-out; with the modular block check and b()
  gone; with the comment-tolerant cb), by count_reader, by the chain's
  encoder and by a real chain build into its own output folder; decode
  tests per variant, including a wrong block in every position and the
  time of the leave-one-out.
- gen/: a residue-block generator beside gen.py, the offset sieve, the two
  pages rendered and read back by the residue reader, one page alone, a
  half page, pooled frames; c.py byte for byte.
- wrongrate/: today's reader instrumented to count blocks that passed
  only after a one-bit repair, over the existing scans, the 10-20 phone
  frames and the renders; the expected number of CRC-passing wrong blocks
  per session.
- check/: the modular check's undetected error patterns up to 4 bits over
  272 bits, the order of 2 modulo the prime, the orientation property of a
  48-bit header, against CRC-32.
- sot/: whether the long form is a pure rename of the short form, an
  inverse renderer proved on today's text, and what the build would change
  to make the role form the source.
- bullseye/: the matrix: the acceptance sets and the 129
  captures driven by one script, the baseline reproduced, then the reader
  with the ring check gone and a frame-score threshold on today's pages and
  on pages with rings at 10, 10.5, 13 and 13.5 dots and with the header
  moved off the centre row and column; false seeds, chunks per set, time,
  and the reader variant's glyph cost.

### Step 1 results, as they land

**gen/, 2026-11-05 evening: the residue pages render and read back.** A
generator beside gen.py (gen_residue.py, importing gen.py unchanged)
writes residue blocks into all 1,230 slots in raster order, page 1 the
offsets 33 to 12,267, page 2 12,365 to 24,575, no slot white; the sieve
takes 0.007 s, the pages 0.55 s, a re-run is byte-identical. The payload
under the residue b.py as primer is 5,551 B (+3 B, still 214 units of 26),
since b.py's own text is c.py's primer and the tail changed. Checks: every
block's CRC and residue right, the moduli pairwise coprime over 755,835
pairs, 20 of 20 random sets of 214 decode and 20 of 20 sets of 213 cannot.
Reads with the residue reader, run as the finder would: flatbed 300 dpi
each page alone 615 of 615 blocks; the top half of a page 288, the left
half 266, both close alone; the camera renders at 2 samples per module
with blur 0.30 give 612 and 608, at blur 0.45 575 and 572, at 1.5 samples
with blur 0.30 597 and 600, every one closing alone in 3 to 5 s; a
top-left quarter of each page holds 123 and does not close alone, the two
quarters pooled close. The written c.py equals b.py's first 3,944 bytes
followed by stage3/c.py byte for byte in every closing run. What the new
layout breaks, to be carried when it lands: gen.py's geometry() and
n_pages() assume three copies and 204 chunks a page; the sidecar's copy
fields go and offset fields come; genie.py and draw_copies.py do not apply
(draw_offsets.py replaces the latter); e2e.py and build.py expect the
progress line to end in "done"; R2-FORMAT.md's sections on copies,
placement, guarantees and white slots no longer fit, and the index field
is the offset. Files: build/stage2-revamp/gen/ (gen_residue.py,
make_payload.py, verify_residue.py, run_reads.py, draw_offsets.py, the
renders, sheet1-offsets.png, sheet2-offsets.png, RESULTS.md).

**wrongrate/, 2026-11-05 evening: a wrong block that passes its CRC is a
one-in-fifty-thousand event per session.** Today's reader, instrumented to
log every block read as plain, repaired by one flip, or failed, ran over
the real captures that exist (the 10-26 and 10-23 flatbed scans in
scratch/typed3 and typed2, two frames each to close; the four 10-20 phone
frames in scratch/typed, three to close; 36 other scans and the six
pictures of 11-04 found no bullseye) and over 20 renders of each page at
blur 0.30 and 0.45. Repairs per session: 106 on the 10-26 scans, 86 on
10-23, 29 on the phone frames, 11.5 at blur 0.30, 135 at 0.45; failed
reads per session 236 to 261, 27 on the phone frames. The chance of a
wrong block passing per session, counting every candidate actually tried
(257 per failed read, the flips before a repair's passing bit): 1.7e-5 to
2.0e-5 on the scans and at blur 0.45, 2.4e-6 on the phone frames, 8e-6 at
blur 0.30. The failed reads carry that risk, not the repairs: CRC-32 over
these 256 bits catches every error of up to 5 bits (computed, hd.py), so
a block fixed by one flip is essentially never a wrong pass. Repairs sit
at the block edge on the scans (64 to 67 % in the outer module ring, 2.7
to 2.9 times its share by area) and spread across the block at blur 0.45.
Two of the twenty blur-0.45 sessions did not close: one lost all seven
header reads on a page, one ended at 213 of 214; the header is the weak
point, as the record said. Files: build/stage2-revamp/wrongrate/
(make_instr.py, wr_reader.py, hd.py, the logs, RESULTS.md).

**sot/, 2026-11-05 evening: the source of truth.** The long form is not
made from reader_lite_v1.py: gen_reader_long.py renders it from
reader_template.TEMPLATE, which is the typed text with 175 role names in
place of the letters, in the typed layout; the long form re-lays the text
out with the ast (79 columns, 52 comment blocks, one literal respelled),
so it throws the typed layout away. An inverse renderer from the long form
(render_short.py) reproduces the typed region byte for byte only with ten
layout notes added back, 13 break points and one pair of brackets; without
them a fixed line-breaking rule costs 64 bits, 13 glyphs. So the exact
counterpart of a.py's template.py is TEMPLATE, not the long form, and
making TEMPLATE the source needs no notes at all: the map (175 roles, 34
letters, five letters carrying two roles in one scope) goes to a JSON the
rename search writes, the typed file stays at its path as a generated
file so the 25 readers of it need no change, the shared block stays
verbatim, S2 passes through, count_reader becomes a hard gate, and the
names b and d get an explicit pin since c.py takes exactly those. The
rename search renders from the map and writes only the map back; the
rewrite search edits TEMPLATE. The search harness is stale either way
(rw/common.py still expects the N2 and B2 tokens). About ten files and
700 to 900 lines, mostly deletions. One warning: under Python 3.15.2
gen_reader_long.py --check fails today ("the tidying changed an
expression") and passes under 3.14, so test_reader_identity may already
fail on 3.15. Decision taken from this: TEMPLATE is the source, the a.py
way. Files: build/stage2-revamp/sot/ (render_short.py, role_map.json,
probes, measure_layout, RESULTS.md).

**check/, 2026-11-05 evening: the prime 2^32 - 5 fails; 2^32 - 1575
does as well as CRC-32.** A bit flip changes the word by plus or minus
2^i, not only plus, so the signed model is the right one. Under it the
modular check with p = 2^32 - 5 misses 240 three-bit patterns, all of the
shape {k, k+2, k+32} since p = 2^32 - 2^2 - 1, each for a quarter of all
data, and 4,447 four-bit patterns (all 223 million enumerated in 0.32 s of
C): with the one-bit repair a block with two real errors is wrongly
accepted about once in 200 (Monte Carlo of the real loop: 978 of 200,000),
with three once in 1,300. b()'s CRC-32 over the block's 256 bits has no
undetected pattern of up to 5 bits and 167 of 6, distance 6 (Koopman's
tables give distance 6 up to 268 data bits; ours are 240); in module order
its shortest missed burst is 30 bits. Of the 69 primes below 2^32 - 5,
fourteen reach distance 6; 4294965721 = 2^32 - 1575 has the fewest
six-bit misses, about 71 expected per block against CRC-32's 97, the
order of 2 is 1,073,741,430, every burst of 31 bits or less is detected,
no false accept with 2 or 3 errors, and no prime reaches distance 7. The
48-bit modular header: the bit-permutation model reproduces the record's
orientation result exactly (an identical read impossible in all 6 wrong
cases, a wrong-turn pass for 1 header in 2^20 under the CRC-20); under
the modular check 0 of 393,210 wrong-turn reads pass; an all-white header
reads as length 0 and passes, so the reader must refuse length 0. So the
CRC can leave b.py, with 4294965721 as the modulus, the same ten digits
as the failed prime. Files: build/stage2-revamp/check/ (the C and Python
enumerations, the Monte Carlo, RESULTS.md).

**residue/, 2026-11-05 evening: the residue tails priced through the real
chain.** Five variants, each a full reader with the tail replaced, each
count_reader-clean (longest line 69), each chain-built into its own folder
(a.py 28 lines and 786 characters in every build), each tested on stub
frames and through the real cm2 decode (b.py's first 3,944 bytes followed
by c.py byte for byte in all five):

| variant | lines | characters | glyphs (with checks) | chain-built typed total |
| --- | --- | --- | --- | --- |
| today | 138 | 3,778 | 2,389 (2,549) | 3,258 |
| V1 plain residue tail | 142 | 3,844 | 2,483 (2,651) | 3,359 (+101) |
| V2 without the payload check | 142 | 3,799 | 2,464 (2,632) | 3,337 (+79) |
| V3 V2 with leave-one-out | 145 | 3,855 | 2,492 (2,660) | 3,369 (+111) |
| V4 V3 with the modular block check, b() gone | 138 | 3,738 | 2,438 (2,602) | 3,310 (+52) |
| V5 V4 with the comment-tolerant cb | 139 | 3,790 | 2,472 (2,640) | 3,345 (+87) |

Leave-one-out needs no second reconstruction: once g is built modulo the
product j of every stored modulus, the result without block o is g modulo
j//o, so the loop is `for o in[1,*s]: x=j//o; if g%x<256**sz:break` and
the guard becomes `g%x<256**sz<x`, 56 characters over V2; the literal loop
is 4 characters shorter, 2 glyphs dearer and a thousand times slower.
Times per photo, tail only: 23 ms at 214 blocks, 104 at 600, 320 at 1,230
(V4 with its block checks 57, 197, 514); the leave-one-out worst case 98 ms
at 300 and 1.1 s at 1,230. Tests: exactly 214 decode and 213 do not, 12 of
12 each; pooling over four photos with duplicates; one wrong block, a
flipped residue or a bogus offset, in every read position among 215 and
among 300: V3 to V5 decode every time, V1 and V2 never; two wrong blocks:
nothing written, V3 to V5 decode once one of them is re-read right, two
bogus offsets never clear. V5's cb reads every comment-before-dimensions
case today's refuses (Ghostscript, GIMP, sips, longer than 64 bytes, two
comments, a bare number) for 12 characters and 34 glyphs over V4.

Three weaknesses of V4 as measured, with their fixes: (1) its prime
2^32 - 5 repairs 0.5 % of two-bit errors into wrong data, the same flaw
check/ found; the fix is the prime 2^32 - 1575, the same ten digits. (2)
Every valid header is divisible by the prime, so the header drops out of
the block check and 100 of 100 blocks from another print pass; the fix is
to make the header's check value 1 instead of 0 (`%p==1`), which binds
every block to its print again and (3) refuses the all-white header that
otherwise reads as valid and stalls the session; the orientation count is
to be redone for the value 1. (4) Without the payload check the range
guard's margin is the padding of the last block, 8 x (26 x ceil(sz/26) -
sz) bits: 128 at 5,548 B, 88 at V4's 5,553, and only 8 when the length is
one short of a multiple of 26; the fix is a fixed margin in the guard,
`g<256**sz<j>>64`, four characters, at the price of one block more when the
natural margin is thin. With the CRC gone from b.py, c.py needs its own
CRC-32 back: +31 B on the pages, 5,553 to 5,584 B, 215 blocks. S2 moves to
3,820 under V4 (3,873 under V5); make_typed's check_slice asserts that b
exists and needs the one-line change in patches/. Files:
build/stage2-revamp/residue/ (variants/, chain/<v>/, patches/, mk.py,
glyphs.py, harness.py, tests.py, drive.py, cbtest.py, margin.py, RESULTS.md).

**bullseye/, 2026-11-05 evening: the matrix.** A driver (run_variant.py)
runs the acceptance sets A to I, the 172 set-I slots, the 9 margin cases,
the 16 damage frames and the 125 single captures on regenerated pages and
captures (the record's frozen frames are gone from every checkout; the
baseline reproduces the record within one slot: 9 of 9 sets, set I 171 of
172, margin 8 of 9, damage 16 of 16, false seeds 0). The frame-score rule
chosen for the reader without the ring check: keep a seed when twice its
timing-frame score beats the best score of that frame's seeds at the voted
pose, no constant; measured on 677 true and 15,085 false seeds, it drops
33 true and keeps 511 false, and no rule separates them completely (a
fixed floor drops 448 true seeds). Glyphs are measured as before, with the
line checks, against 2,549.

| combination | sets | set I slots | margin | damage | wrong seeds kept | glyphs | time per frame |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B0 today's reader, today's page | 9/9 | 171/172 | 8/9 | 16/16 | 0 | 0 | 2.6 s |
| R1-P0 ring check replaced by the frame-score rule | 9/9 | 171/172 | 8/9 | 16/16 | 511 | -53 | 3.6 s |
| R1c-P0 R1 plus a page-wide pitch agreement | 9/9 | 171/172 | 8/9 | 16/16 | 328 | -11 | |
| R1-P5 R1, the header off the centre row and column (48 bits) | 9/9 | 170/172 | 7/9 | 16/16 | 388 | -56 | 3.4 s |
| R1-P3 rings at 13 dots | 5/9 | 168/172 | 4/9 | 16/16 | 424 | -54 | |
| R1-P4 rings at 13.5 dots | 2/9 | 118/172 | 6/9 | 15/16 | 498 | -48 | |
| R1-P1 rings at 10 dots | 2/9 | 0/172 | 3/9 | 0/16 | 1,137 | -53 | |
| R1-P2 rings at 10.5 dots | 1/9 | 61/172 | 4/9 | 2/16 | 1,372 | -46 | |

On the 125 single captures: B0 finds 743 of 1,045 true bullseyes, reads
the header on 88 captures, holds 23,976 chunks, closes 40; R1-P0 644, 70,
14,145, 36; R1-P5 690, 85, 19,718, 38. The ring check alone removed, with
no rule at all, is -97 glyphs, so the rule costs 44. What was learned: the
ring check's removal passes every set on today's rings but holds 62 % fewer
chunks on the 39 edge-of-page and 32 one-bullseye captures, where the
relative rule has nothing to compare against; 66 of its 99 lost bullseyes
go before the rule, when a comb hit up to two modules off centre
suppresses the centred hit next to it; the header off the centre row and
column (P5) cures most of that, 15 of 15 bullseyes on the nominal frame
against 13, and is the one page change that clearly helps; finer rings
(10 and 10.5 dots) blur together in the nominal camera although the sharp
frame reads them 15 of 15; coarser rings (13 and 13.5) squeeze the white
ring to 0.46 and 0.19 module on the six bullseyes whose neighbouring
timing module is ink and fail sets, so a coarser ring would need fewer
rings, unmeasured; the page-wide pitch agreement costs 42 glyphs for fewer
wrong seeds and no chunks. Open, each with its measurement: the four
phone photos not run; today's reader on the P5 page (does the header move
help with the ring check kept); a dedupe that keeps the better of two
nearby hits; a relative rule with a low floor for one-bullseye captures;
13-dot rings with six rings instead of seven; the per-frame times of the
other readers on a quiet machine. Files: build/stage2-revamp/bullseye/
(PREP.md, run_variant.py, readers/, pages/, results/<id>/, judge/,
RESULTS.md, the workflow's journal).

### Where step 1 stands, 2026-11-05 night

The residue code works end to end on rendered pages and costs, in the
form that drops the CRC from b.py, 52 typed glyphs more than today before
its three fixes (the prime 2^32 - 1575, the header check value 1, the
64-bit guard margin), about 57 after them; it buys any 214 of 1,230
blocks from anywhere, half a sheet alone, one wrong block tolerated, no
CRC function in b.py and a one-bit repair a hundred times faster, at 31 B
of the pages for c.py's own CRC-32. A wrong block passing its CRC is a
one-in-fifty-thousand event per session on real scans. The ring check's
removal with the frame-score rule is worth 53 to 56 glyphs and passes
every set, but costs chunks on edge and one-bullseye captures until the
dedupe and the one-bullseye rule are settled; the header off the centre
row and column is the page change to keep; the ring pitch stays at one
module. TEMPLATE becomes b.py's source. Taken together the typed total
lands at about today's 3,258 with the code and the bullseye cut both in,
before the text pass and the remaining cuts.

**residue/v6, 2026-11-05 night: the three fixes priced; one of them does
not bind.** V6 is V4 with the prime 2^32 - 1575, the header check value 1
and the 64-bit guard margin, four lines changed; V7 is V6 with the
comment-tolerant cb.

| variant | lines | characters | glyphs (with checks) | chain-built typed total | S2 |
| --- | --- | --- | --- | --- | --- |
| V4 | 138 | 3,738 | 2,438 (2,602) | 3,310 | 3,820 |
| V6 | 138 | 3,746 | 2,449 (2,613) | 3,322 | 3,824 |
| V7 | 139 | 3,798 | 2,484 (2,652) | 3,359 | 3,877 |

Tests on V6 and V7, no false write anywhere: exactly N decode and N-1 do
not, 12 of 12; pooling; one wrong block in every position among 215 and
300; two wrong blocks 12 of 12; two-bit damage never repaired into wrong
data (0 of 200,000 by Monte Carlo and 0 of 130,560 exhaustively, against
1,047 and 654 under the old prime); the all-white header refused; the
margin at least 72 bits for every length, with 20,160 of the 65,535
lengths (those with sz mod 26 at or above 18) needing one block more, and
the progress line's total spelled (sz+34)//26 instead of (sz+25)//26 at
the same character count to stay exact; orientation 0 of 393,210
wrong-turn or wrong-parity reads pass; times 54, 191 and 503 ms clean at
214, 600 and 1,230 blocks. The fix that fails: a header congruent to 1
binds nothing, because any fixed residue of the header is the same
constant for every print and drops out of the block check, as 0 did; a
header that carries only the length and a check is a function of the
length alone, so no check of that shape can bind a block to its payload.
Measured side form V6L, the block check over the length bytes only, +4
characters and 0 glyphs: refuses 100 of 100 blocks of a print with a
different length, 0 of 100 of a print with the same length. Full binding
needs a per-print field in the header, as today's payload CRC-32 is: a
68-bit header of length, a 32-bit tag the generator fills (the payload's
CRC-32, never computed by b.py) and a 20-bit check congruent to 0 modulo a
20-bit prime, fitting the 79 header modules and the off-centre layout; its
price in b.py is a second, seven-digit literal, about 12 glyphs by
estimate, unmeasured. The choice, the owner's: the length-only binding at
no cost, under ruling 63's "assume good labelling of sheets" and the fact
that every re-print so far has had its own length (5,548, 5,551, 5,549,
5,546 B across today's builds alone), or the tagged header for about 12
glyphs. Files: build/stage2-revamp/residue/v6/ (variants/, chain/, the
test logs, RESULTS.md).

**bullseye/RESULTS-2, 2026-11-05 night: the header move is a win on its
own; the ring check's loss is the rotation vote.** Today's reader with
only the 48-bit header moved off the centre row and column (B0-P5): 9 of
9 sets, set I 169 of 172, margin 8 of 9, damage 16 of 16, 0 wrong seeds,
3 glyphs fewer, 2.48 s a frame; over the 125 single captures it reads the
header on 108 (today 88) and holds 28,867 chunks (today 23,976), a fifth
more. So the page change pays with the ring check kept, and the cut's
loss on partial captures is not the dedupe: a dedupe that keeps the
stronger of two nearby hits (R1d, 46 glyphs over R1) raises the bullseyes
found from 644 to 717 on today's page and 690 to 725 on the moved-header
page but moves the chunks held by +571 and -5, because the rotation vote
runs over every comb hit before the rule and, with the ring check gone,
the wrong hits swamp it: the quarter turn comes out wrong in 7 of 38 edge
and 17 of 24 one-bullseye captures, the header is not read and nothing is
held. A fixed floor on the score is no better (contrast/16 cuts the wrong
seeds kept from 511 to 56 but drops 117 true seeds instead of 33); rings
at 13 dots with six rings fail worse than with seven (3 of 9 sets). The
four phone photos of 10-20: today's reader reproduces the record (15, 15,
9 and 6 bullseyes, 204, 204, 149 and 149 chunks, both pools closing); the
moved-header reader cannot read that print's 68-bit header, as expected,
and with the header handed in holds the same chunks and closes both
pools. What is open for the cut: a rotation vote that wrong hits cannot
swamp (named, not measured). Files: build/stage2-revamp/bullseye/
(RESULTS-2.md, readers/make_readers2.py, results/, judge2/).

**bullseye/RESULTS-3, 2026-11-05 night: no vote brings the cut within
reach; the ring check stays.** Seven votes on the dedupe reader without
the ring check, all passing 9 of 9 sets: the single strongest candidate
(max), the top three, the squares, two rounds, the fourth powers, and two
forms that read the header per quarter turn. The best cheap one, the
fourth powers, holds 25,510 chunks over the 125 captures against 28,867
for today's reader with the header moved (88 %), keeps 72 wrong seeds, and
prices at -5 glyphs against that reader's -3; the header-check vote
reaches 26,077 at +49. The max fixes the one-bullseye captures, the
squares the edge captures, nothing fixes both; every vote runs at 3.4 s a
frame against 2.46. Settled by measurement: on this format the ring
check's removal is worth 2 glyphs net once the vote and the dedupe it
needs are paid for, and costs yield and wrong seeds; the ring check stays.
Candidate A of the record ("a bullseye the lattice cannot imitate") is
closed for the one-module ring with seven rings; what the matrix found
instead is that the header off the centre row and column pays on its own.
Files: build/stage2-revamp/bullseye/ (RESULTS-3.md, readers/make_readers3.py,
results/V*-P5/, judge3/).

### Step 2, the frame, proposed 2026-11-05 night

From step 1's numbers, for the owner's answer:

1. The residue code in the V6 form: the prime 2^32 - 1575, the modular
   block check, b() gone from b.py, leave-one-out, the 64-bit guard
   margin, no payload check; 3,322 typed against 3,258, the pages at
   5,549 B and 214 blocks, c.py carrying its own CRC-32 again (+31 B of
   page). The binding of blocks to their print: the length alone, at no
   cost, or the tagged 68-bit header for about 12 glyphs.
2. The header off the centre row and column on every bullseye block
   (48 bits with the length-only binding, 68 with the tag), the rings as
   today: 3 glyphs fewer and a fifth more chunks on partial captures.
3. The ring check stays; the cut is closed.
4. The PGM reader stays as it is; the comment tolerance measured at 37
   glyphs is not "easily done"; the sheet's sentence carries it.
5. TEMPLATE becomes b.py's source; the typed file is generated from it.
6. The first cut to price in step 3 under the new frame: the one-bit
   repair in a(), whose 257 trials the residue code makes unnecessary
   (any 214 of 1,230 blocks suffice, and the real captures lose 53 to 75
   blocks a frame to damage against 500 to 560 that pass plain), about 50
   glyphs by estimate; then fr's refinement levels and the rest of item C,
   each against the sets with the residue pages and single-sheet and
   half-sheet pools.
7. Then the text pass on the new text, the order search, the words on the
   sheets, stage 1, the print.

**2026-11-05, late: the header goes entirely.** The owner, on the
analysis that the residue code needs no length (the guard g<j>>64 tests
the top 64 bits of the reconstruction empty against the product), no
payload check, and no header check (the turn comes from the timing
frame's asymmetry; a block read in a wrong turn fails its own check), at
the price of binding blocks to nothing and of a progress line without a
total: "i guess we should implement and measure out." Launched as
build/stage2-revamp/headerless/: V8 (V6 without the header), its chain
build, a headerless page with every bullseye edge module white, the round
trip and the sets.

### Ideas, 2026-11-05, for yield and typing

1. The residue code changes the acceptance criterion from every chunk to
   any 214 blocks of 615 a page, so every reader cut refused on 10-22 for
   losing a few chunks is measurable again under the new criterion: the
   nearest-neighbour sampler in place of the bilinear one (59 glyphs), the
   one-dimensional equaliser, fr's four refinement levels, the one-bit
   repair (about 50), ft's white test, which has no white slot left to
   find (about 25). Potential 150 to 250 glyphs; the sets with the residue
   pages decide.
2. A pose-jitter retry in place of the bit-flip repair: the repairs on
   real scans sit at the block edge (64 to 67 % in the outer module ring,
   2.7 times its share), which is a pose symptom, not noise; when a block
   fails, re-sample it at the eight quarter-module shifts and retry the
   check, 8 reads instead of 257 trials, about the same characters, and it
   recovers multi-bit edge misreads the single flip cannot. Yield, to
   measure on the b045 renders and the scans.
3. Walls that let the walk through: a failed block stops the walk today;
   the time reason is gone with the cheap check, and the pose reason is
   answered by the block's timing-frame score, so a failed block whose
   frame still scores passes the walk on. About 20 characters; yield on
   the damage and scratch sets, blocks held behind a blot.
4. The quarter turn per block instead of the global turn vote: with the
   check at a microsecond, read each block in its four turns and keep the
   one that checks; the vote in be loses its turn dimension and ax its
   quarter-turn fold, about 30 to 40 glyphs; the sampling time per frame
   rises up to fourfold.
5. Widen the rotation vote's range: it searches plus or minus 9 degrees
   (range(-640,641,64) in 1/4096 units); the rings are rotation-invariant
   and the walk re-measures its axes locally, so the range is the only
   reason a 20-degree tilt reads nothing (SC t87 in the record); one
   literal, time doubled, to measure on tilted renders.
6. An asymmetric sheet pair: sheet 1 at 12 dots (615 blocks), sheet 2 at
   16 or 18 dots (about 315 or 265 blocks), both carrying residues of the
   same payload at different offsets; the reader is scale-free, so the
   coarse sheet costs no typing, and alone it closes from a photo a third
   worse in blur per module; the finder's text names it as the sheet to
   shoot with a poor camera. The trade: the coarse sheet's half does not
   close alone. Measure on the camera sets at blur 0.45 and 0.6.
7. The two-stage chain, parked by ruling 33 until the sizes are ideal,
   which they nearly are: a typed b.py that reads one coarse sheet from a
   flatbed scan or a careful photo, carrying in its blocks the full reader
   for the other sheets with the walk, the refinement and the photo path;
   the record's estimate 20 to 25 % of the typing, 600 to 800 glyphs, for
   one more printed sheet and the condition that the first sheet is read
   well; combined with idea 6, that sheet is the coarse one.

**The owner on the seven, 2026-11-05 late.** Idea 1, the refused cuts
under the new criterion: "makes sense to try/measure these out"; they run
on the headerless page as soon as it lands. Idea 2, the pose-jitter
retry: "feels almost like introducing a pose / local correction like we
did in c.py :-) what would be the cost of this timing wise and glyph
wise?"; the answer, by count: about 90 characters in ft with the pitch
passed in, against the flip loop's 40, so 50 characters more than no
repair at all and 10 more than the flip loop, roughly 50 glyphs over no
repair; 8 block samplings per failed block, about 15 ms, some 3 s a
session on the real scans' 250 failed reads; measured as a third arm
beside no repair and the flip loop. Idea 3, walls the walk can pass:
"maybe prio 2 -- since it has cost, and the number of glyphs needs to go
down, not up?"; parked at priority 2. Idea 4, the quarter turn per block:
"exciting. cost?"; the honest recount: the per-block orientation needs an
index table of four maps the vote never needed, so it is neutral to 15
glyphs dearer, not 30 to 40 cheaper, the time stays (the samples are
taken once, only the check runs four times), and with the ring check kept
the global turn is already right on every capture; withdrawn. Idea 5,
the wider rotation vote: "telling people on the sheet to take straight
pictures is okay."; dropped, the sheet's text carries it. Idea 6, the
asymmetric sheet pair: "interesting, but prio2. sheet resolution is
coarse enough, i think."; priority 2. Idea 7, the two-stage chain: "still
not confident the additional process step saves enough"; dropped. The
standing rule from the exchange: the glyph count must go down, not up;
the residue code's 64 are to be paid back by the header's removal and the
cuts.

**headerless/, 2026-11-05 late: the header gone, 3,110 typed, 148 below
today, and the best yield measured.** V8 is V6 without the header (the ou
table, the header read, the header mode of a, the e, sz and t plumbing;
a() folded into ft, which returns the 224-bit integer; the guard g<j>>64;
the progress line `print('%d@'%m,len(s))`, the same bytes as before and 5
glyphs cheaper than the obvious spelling); V9 adds the comment-tolerant cb.

| variant | lines | characters | glyphs (with checks) | chain-built typed total | S2 |
| --- | --- | --- | --- | --- | --- |
| V6 | 138 | 3,746 | 2,449 (2,613) | 3,322 | 3,824 |
| V8 | 130 | 3,422 | 2,249 (2,401) | 3,110 | 3,633 |
| V9 | 131 | 3,474 | 2,284 (2,440) | 3,142 | 3,686 |

The payload under V8's b.py as primer is 5,562 B, 44,493 bits, and the
count it needs is 215 blocks, one more than V6. Stub tests, no false
write anywhere: exactly 215 decode and 214 do not on eight payloads;
pooling; one wrong block in every position among 216 and 300; two wrong
blocks; 10,000 random short sets and 2,000 with a wrong block, 0 writes; 0
of 200,000 two-bit errors into wrong data, no nonzero 256-bit multiple of
the prime of weight 5 or less. The round trip on gen_headerless.py's
pages (every bullseye edge module white, the block check over the 32
bytes alone): each page alone, each half, every pooled pair and the two
quarters pooled write b.py[:3633] followed by c.py byte for byte; a
quarter alone holds 123 of 215. The sets, with the criterion "the pooled
frames close" and blocks held per frame:

| reader and page | sets | set I | margin | damage | blocks over the 125 captures | closed alone | per frame |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V8, headerless page | 9/9 | 170/172 | 9/9 | 16/16 | 46,007 (31,823 capped at 215) | 57 | 1.79 s |
| V6, its 48-bit header in P5's layout | 9/9 | 170/172 | 9/9 | 16/16 | 41,470 | 52 | 1.80 s |
| B0-P5, today's reader, chunks | 9/9 | 169/172 | 8/9 | 16/16 | 28,867 | 40 | 2.48 s |

No wrong close, no false seed. The white edges against P5: 10 more
bullseyes found (759), 14 captures that read no header now yield 4,413
blocks, captures holding nothing fall from 24 to 10; sets C, G and I no
longer exercise pooling, since every frame closes alone.

The one finding that needs a ruling: without the length, the guard
g<j>>64 can pass with one block too few on a structured payload and write
a wrong c.py. Every modulus is close to 2^208, so with N-1 blocks the
reconstruction differs from the payload by about the payload's top part
times the sum of the offsets, shifted; when the payload has 64 or more
zero bits just below bit 208(N-1) and at most about 122 bits above it,
that error stays under the guard and N-1 blocks pass every time. It
happened on 22 of 120 payloads constructed for it; the real payload's
longest zero run at that position is 6 bits, and for a compressed payload
the chance is 2^-64. Two answers, both cheap: the guard takes 128 bits
(`j>>128`, one character more, no extra block for today's length since
215 are needed either way), and the generator refuses or re-pads a payload
whose bits at that position are zero. Still open: blocks of another print
stall the session (labelling); stage3/c.py calls b(), so it needs its own
CRC-32 back before it runs; R2-FORMAT.md and gen.py are not updated; no
round trip of V9. Files: build/stage2-revamp/headerless/ (variants/,
gen_headerless.py, run_hl.py, tests8.py, results/, logs/, RESULTS.md).

**2026-11-05, late: the owner started c.py's own CRC-32** (stage 3):
"i've started the change of c.py (limited to stage
3) to bring its own crc32." From then on only d is inherited from b.py;
the pins on b in make_c's M0 and in make_typed's check_slice (the patch in
build/stage2-revamp/residue/patches/) go with it.

**cuts/, 2026-11-06 early: the refused cuts re-measured under the new
criterion; one is free, the rest stay refused.** Ten arms from V8 on the
headerless page, each a full reader, the sets, the 125 captures, glyphs
and the chain-built typed total; no wrong close anywhere.

| arm | characters | glyphs (checks) | typed total | sets | set I | margin | damage | blocks capped (raw) | closed alone | per frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 V8 as is | 3,422 | 2,249 (2,401) | 3,110 | 9 | 170 | 9/9 | 16/16 | 31,823 (46,007) | 57 | 1.82 s |
| C1 no flip repair | 3,387 | 2,230 (2,382) | 3,085 | 9 | 167 | 9/9 | 16/16 | 24,705 (37,819) | 48 | 1.79 s |
| C2 pose-jitter retry instead | 3,479 | 2,275 (2,427) | 3,135 | 9 | 169 | 9/9 | 16/16 | 26,816 (40,331) | 56 | 2.10 s |
| C3 nearest-pixel sampler | 3,348 | 2,202 (2,350) | 3,057 | 7 | 105 | 7/9 | 16/16 | 16,445 (26,101) | 40 | 1.37 s |
| C4 no Laplacian | 3,368 | 2,218 (2,366) | 3,073 | 6 | 13 | 5/9 | 16/16 | 16,364 (28,552) | 43 | 1.74 s |
| C5 fr at two scales | 3,412 | 2,244 (2,396) | 3,104 | 9 | 165 | 9/9 | 16/16 | 28,832 (42,639) | 52 | 1.30 s |
| C6 fr removed | 3,231 | 2,138 (2,282) | 2,990 | 2 | 2 | 1/9 | 0/16 | 1,236 (2,218) | 4 | 0.47 s |
| C7 no white test | 3,385 | 2,229 (2,381) | 3,085 | 9 | 170 | 9/9 | 16/16 | 31,700 (45,880) | 57 | 1.71 s |
| C8 = C1 + C5 + C7 | 3,340 | 2,205 (2,353) | 3,062 | 9 | 138 | 9/9 | 16/16 | 22,368 (34,618) | 44 | 1.20 s |
| C9 = C1 + C3 + C4 + C5 + C7 | 3,212 | 2,126 (2,270) | 2,978 | 3 | 1 | 2/9 | 10/16 | 9,519 (10,701) | 18 | 0.65 s |

What it says: the white test goes (C7), 25 typed for 0.4 % of the blocks,
the only free cut; the flip repair stays, since without it a fifth of the
blocks go and nine captures stop closing alone, and the pose-jitter retry
in its place costs 25 typed more and wins back a third of what the flips
do (2,111 against 7,118 blocks); the nearest-pixel sampler and the plain
threshold each halve the blocks and fail sets; the refinement at two
scales saves 5 typed and half a second a frame for a tenth of the blocks;
the refinement removed reads nothing. The acceptance criterion's change
did not rescue the 10-22 refusals: the finder and the walk are
load-bearing. Files: build/stage2-revamp/cuts/ (readers/, results/<arm>/,
chain/, RESULTS.md).

### Where step 1 closes, 2026-11-06 early, and the frame as it stands

The typed ledger, every figure a chain build:

| state | typed total |
| --- | --- |
| today, the print of 2026-11-05 | 3,258 |
| the residue code with the CRC gone from b.py (V6) | 3,322 |
| the same with the header gone (V8) | 3,110 |
| the same with the white test gone (C7) | 3,085 |

So the page with any 215 blocks of 1,230 decoding from anywhere, half a
sheet alone, one wrong block tolerated, no CRC and no header in b.py and a
hundredfold faster repair types 173 glyphs less than today, before the
text pass and the order search on the new text. The frame, from the
owner's answers and the numbers: the residue code in the V8 form with the
white test out; no header, all bullseye edge modules white, the rings and
the ring check as today; the guard at 128 bits with the generator
refusing or re-padding a payload with zeros at the sensitive position
(the owner's ruling owed on this one); blocks bound to nothing, the
sheets labelled; the PGM reader as it is (V9's tolerance is 32 typed);
TEMPLATE as b.py's source; c.py with its own CRC-32, the owner's edit in
progress. Steps 3 and 4 land this in the tree: gen.py, verify_grid, the
sidecar, draw_offsets, e2e's close check and R2-FORMAT.md for the page;
TEMPLATE, the V8 text with C7, make_typed's check_slice, the chain, the
identity test, c.py re-coded, the text pass and the order search for b.py.

### A finding to keep, 2026-11-06: the quarter turn as one multiplication

The owner asked whether the integer read from a 16 x 16 block could be
turned into the integer of the block rotated by 90 degrees through a fixed
multiplication. It can, once the modules are read in the right order,
which is ours to choose. A quarter turn of the block permutes its 256
modules in 64 disjoint cycles of length 4 (no module is fixed, 16 being
even). A cyclic shift of a 256-bit string by k positions falls into
256/gcd(k,256) cycles, so the shift by 64 is also 64 cycles of length 4.
Read the modules so that the four members of every orbit sit 64 bits
apart (position j for a module in one quadrant, j+64, j+128 and j+192 for
its images under one, two and three turns):

    i=[(x,y)for x in range(8)for y in range(8)]
    for k in range(3):i+=[(-1-y,x)for x,y in i[-64:]]

Then turning the block by 90 degrees is rotating the bit string by 64,
which is multiplication by 2^64 modulo 2^256 - 1, since 2^256 is 1 there:

    s=s*2**64%(2**256-1)

The 64 bits that spill past the original most significant bit are the
ones that wrap to the low end, and the modulus is the wrap. Applied twice
it is the half turn, four times the identity. In raster order no such
formula exists: the rotation is then a transpose and a row reversal,
eight masked delta-swaps with 256-bit mask literals. The block check
keeps telling the four turns apart, because the prime 4294965721 does not
divide 2^64 - 1, so the four rotations of a block have four residues and
only the true one is divisible; testing them is the plain check in a loop
of four with the multiply between, about 40 characters. The one corner
case, a block of all ink, maps to zero under the modulus and fails the
check anyway. This is a matrix rotation, not a check; using a product's
high half as the check itself would be a multiplicative hash whose
distance would need the enumeration the prime already passed.

What it would buy today: the turn dimension of the rotation vote in be
and the quarter-turn fold in ax, about 60 characters, against the order's
26 and the loop's 40, roughly neutral in typing; and the pose refinement
places the timing frame at offsets that depend on the turn (9 modules
above and left of the ring centre, 8 below and right), so dropping the
global turn would also need the ring centred between modules, a format
change with its own measurement. With the ring check kept, the vote got
the turn right on every capture measured. The general rule is the thing
to keep: any symmetry of the block that is a single cycle type becomes a
modular multiplication when the modules are read along its orbits.

### The landing plan, 2026-11-06: from the measured pieces to a cycled,
minified b.py and a full chain

The frame of 2026-11-06 ("agree"): the residue code with the 128-bit
guard, no header, white bullseye edges, rings and ring check as today,
the white test out, blocks bound to nothing, the PGM reader as it is,
TEMPLATE as b.py's source, c.py with its own CRC-32. Six steps; A and B
are independent and run first; each step lands in tracked files and is
proved by its own check.

**A. The page.** bootstrap/r2/gen.py takes the residue layout from
build/stage2-revamp/headerless/gen_headerless.py: every slot a block of
offset, residue modulo 2^208 - c and the check bytes that make the block
divisible by 4294965721; the offsets the first 1,230 values with no prime
factor below 65,536; no header; the bullseye edge modules white; two
pages fixed; the printer's gates: the count ceil((bits + 128)/208) at or
under 300, and the refusal of a payload with 128 zero bits at the
position below bit 208(N - 1). verify_grid.py takes verify_residue.py's
checks; the sidecar's copy fields become offset fields; draw_copies.py
becomes the offset map; genie.py and xpage_e2e.py follow or retire;
test_gen_v1.py is rewritten for the new layout; R2-FORMAT.md becomes the
v2 authority. Proof: pages from the current c.py, verified, rendered, and
read back by the measured V8 reader from build/, each page and each half
alone, pooled quarters, c.py byte for byte.

**B. The reader source.** reader_template.TEMPLATE receives the new text
(V8 with the white test out and the 128-bit guard) in role names, the map
in sot/role_map.json extended for the new names; gen_reader_long.py and
sot/render_short.py render the long form and the typed short form;
reader_lite_v1.py stays at its path as a generated, committed file;
test_reader_identity.py proves the three equal; count_reader.py is a hard
gate; the shared block (a.py's d) stays verbatim; the S2 token passes
through; make_typed.check_slice loses its assertion that b exists (the
patch in residue/patches/); the search harness (changeset/rw/common.py)
loses the N2 and B2 tokens. Proof: the rendered short text equal to the
measured reader_C7.py plus the one digit, the chain's make giving 3,085
or 3,086 typed.

**C. The chain with the owner's c.py.** c.py with its own CRC-32 (the
owner's stage-3 edit) under make_c, re-coded with the new b.py as primer,
the pin on b in M0 gone; the pages of A from it; make_typed make for
upper and lower; e2e.py's close check reads the new progress line and
the written c.py; identity; pages; the fixed point in one round, since
b.py no longer depends on c.py. Proof: the four lanes green in both
cases, the typed total and the block count recorded here.

**D. Minification.** The rename search on the map and the rewrite search
on TEMPLATE, rounds under the chain's own primer until a round moves
nothing (a step is taken when the upper total falls, the lower allowed
to rise by one); the declined winners folded; the exhaustive order
search on the final text (0..3 fixed, every ascending subset of 4..24,
79 s); the Crinkler masks measured once and taken only if they pay. The
new arithmetic lines are the richest target, having been coded at 1.3
glyphs a character. Proof: the converged text and tuple, the chain
rebuilt, the typed total below 3,085 by the measured amount.

**E. The words and the records.** stage1/print_sheets.py: the sheet
header without MONOLITH, the b.py paragraph (8-bit P5 and how to make
one; what the progress line means; that either sheet alone suffices and
a half sheet usually does; straight pictures; one print per session,
label the sheets); the Plate's sentence about a c.py that fails to
compile; bootstrap/README.md's stage lines; docs/TODO.md's stage-2
section rewritten; this document's measured record closed with the final
numbers; the 3.11 round trip run where an interpreter exists; the CRLF
negative in e2e rewritten per "not our problem to solve".

**F. The full chain and the print.** chain_v2 make, e2e, identity and
pages for both cases; the QR codes remade with segno and zxing-cpp from a
scratch directory and the chunk pin replaced by the block count; the print
PDF of sheets 1 to 4 with the stage-4 pages unchanged; the physical print
on a go, one go per run; the scans and the phone pictures; the
EXPERIMENT-LOG line; the paper close. Stage 1's changes, when they come,
re-roll the data sheet and S2 and so precede a later print, not this one,
unless the owner orders otherwise.

The order:
A and B at once, C after both and after the owner's c.py lands, D after
C, E beside D, F last; TEMPLATE's readable form goes to the owner for
review before C.

### The landing, 2026-11-06

**A landed.** R2-FORMAT.md is the v2 authority; gen.py writes the residue
pages with the gates as functions, verify_grid.py checks them with the
standard library alone, draw_copies.py draws the offset map, genie.py
reads every block at the true pose and closes by the residue rule,
xpage_e2e.py is retired with a dated note, test_gen_v1.py is rewritten
(107 checks, 11 pytest cases). The payload under the new b.py as primer
is 5,613 B, 44,900 bits, 217 blocks needed. Proof: both pages from the
current c.py verify (3,334 offsets, the 1,230th 24,575, pairwise coprime;
615 of 615 blocks a page; 20 of 20 random sets of 217 close and 20 of 20
sets of 216 write nothing; each half closes alone); the measured reader
closes every render kind on each page and each half, pooled quarters at
246 and 263 blocks, a quarter alone (123) writes nothing; c.py equals
b.py[:3595] + stage3/c.py byte for byte every time. One addition to the
frame, found by measurement: the structured gate refuses two shapes, the
128 bits just below bit 208(N-1) all zero and the 104 bits below it all
one, since the second makes the reconstruction wrap once past the product
and N-1 blocks pass the guard with a wrong value (6 of 6 probes); taken,
it costs b.py nothing. Left for the chain step: e2e.py's sidecar field
and progress regex, make_typed's frontier gate (n_pages is always 2;
gen.gate_payload replaces it), build.py's v1 fields, placement_stats.py.


**B landed.** reader_template.TEMPLATE is the source of b.py: the typed
text with role names in place of the one-letter names, ROLE_TABLE the
map (160 roles), gen_reader_lite.py renders reader_lite_v1.py from it and
gen_reader_long.py the readable long form; both carry --check, which
re-renders and compares. The rendered b.py is 129 lines, 3,386 chars
(from 138 and 3,778): the residue tail of reader_C7 with the guard at
128 (n=g%x<x>>128), the CRC-32, the header and its 20-bit check, the
white test and the hand-rolled c.py gone; c.py is written as
b.py[:S2] + the decoded block. Proof: test_reader_identity.py lanes A
(render equals the file, count_reader clean), B (long form equals the
template's structure), S (the S2 slice), C (the chain's build reads
the pages to c.py) and D (the search scripts' inputs) pass; chain make
for the upper case lands at 3,084 typed, S2 3,595, R2 payload 5,613 B,
2 pages, and 3,083 typed, 5,612 B for the lower case (from 3,258 and
3,259). count_reader.py's rules unchanged; make_typed.check_slice no
longer asserts b bound (d is the only name c.py inherits). The search
scripts (common.py, run_search.py, run_search_cv.py) take the one-arg
reader text with N2 and B2 gone; the searches themselves run in step D.
Lane C ran against the generator as it stood before A's edits: the
chain is rebuilt in step C, which is the first proof of A and B together.

**C landed.** The chain runs on the v2 pages and the residue reader in
both cases. e2e.py parses the new progress line (the old wordings still
parse), takes the sidecar's blocks_needed, blocks_needed_formula,
blocks_on_page, offsets_on_page and format (the chunk fields gone), and
closes on "c.py written, the last line's blocks held at or above the
formula's count"; one read of each later page alone was added, since the
reader stops at the frame that closes it and page 0 closes alone, so page
1 had been rendered but never read; the CRLF negative, out of the code
since 2026-11-04, stays retired with the owner's ruling quoted ("not our
problem to solve": Python runs a CRLF b.py, which decodes against the
wrong primer, and nothing about it can be asserted). make_typed.frontier
gates each tuple with gen.gate_payload in order of typed total, a refusal
recorded per tuple with its reason; build.json carries r2_blocks_needed.
build.py and r2/placement_stats.py are retired with dated notes (v1
fields, chunks, copies, placement; the functions stay importable for the
format round's gen_variant.py). Measured (build/sheets/stage1/, before
minification): typed total 3,084 / 3,083; a.py 28 lines, 786 chars; the
data sheet 36 lines (from 39), 2,298 / 2,297 chars, 2,154 / 2,153 glyphs;
S2 3,595; b.py 4,062 B; the R2 payload 5,613 / 5,612 B, 217 blocks needed
by the exact count and by the formula, 2,171 / 2,172 B spare; e2e all
pass in 32 / 31 s (gen 0.63 s, verify_grid 3.85 s, a render 0.32 s, a
read of both pages 3.2 to 3.6 s closing at 610 to 612 blocks held, page
1 alone closing too); test_reader_identity's five lanes pass on the
default directory; pytest 22 of 23, the one failure stage1/test_identity
upper, whose committed long form a_readable_upper.py differs from the
build's readable in two constants ('< 68' to '< 65' with the shorter
sheet, 'XYMT' to '3QYW'), regenerated at the end of step D with the
final text. Left for D and E: make_c under the final primer;
print_sheets.py's chunk pin and its line pins (the data sheet's last
line is 64 now, not 67); make_sheets_v2's chunks line; rebuild_v2's
docstring; the stage-1 README's e2e bullet and tuple paragraph.

**E landed** (the render is step F's proof). The sheets' words, every
change old to new: sheets 3-4's header "C.PY - STAGE 3 MONOLITH 1/2"
becomes "C.PY - STAGE 3 BULLSEYE PAGE 1/2" (and 2/2), the date column
moving from character 42 to 47 on all four headers, the longest header
57 of 72; paragraph 3's progress sentence "The line 9@ 150/214 means:
bullseyes found on current image, total blocks held of needed." becomes
"The line 9@ 150 means: bullseyes found on current image, total blocks
held. Any 217 of the 1,230 blocks write c.py: either page suffices, half
a page usually. Use one print only, label the sheets." (of the owner's
words only "/214" and " of needed" dropped, two sentences added; the P5
and djpeg lines and the grid.txt sentence as he wrote them); "After line
67 a.py writes b.py." becomes "After line 64" (36 data lines); sheet 1's
QR caption "the data sheet's 39 lines" becomes "36 lines", both captions
now taking their numbers from the build. The pins (apy_lines 28, C 36,
last data line 64, alphabet line 2, blocks needed 217) sit in one dated
PIN dict used only by the asserts, which also tie blocks_needed, the
formula's count and build.json's r2_blocks_needed together and the 1,230
blocks on the pages; KEEP's non-breaking phrases follow. The wrapped
paragraphs: 24 / 19 lines (from 21 / 17; a first draft at 25 / 20 would
have pushed sheet 2's code block 9 mm past the bottom margin, so
"straight shots help" went and "prints do not mix" folded into "use one
print only"); sheet 2 fits by the estimate because the data sheet is
three lines shorter, about 7.8 mm of air at the bottom (2.2 before).
make_sheets_v2's manifest line prints the blocks needed, the count rule
and the blocks a page; rebuild_v2's docstring is v2; bootstrap/README.md
has the v2 index line, stage 3's lines, a measured bullet, and the owed
Plate sentence rewritten: a mixed set stalls b.py, a full set of another
print decodes under the wrong primer and may never end or write a c.py
that fails to compile or run (the ruling of 2026-11-03 kept as history);
docs/TODO.md's stage-2 section rewritten (the tuple answered, the CRC
and the half-page trade-off closed by v2, the guard decided, the binding,
the structured gate, verify_grid's docstring, check_splits and lane S
open; the PGM reader, S2, the format round kept), its Stage 0 line and
the README's build.py paragraph brought along here.

**D, round 1 landed.** The hand
passes, each measured change by change through the chain's make with
--reader into scratch: the residue tail (3,060 / 3,060 alone: the Euclid
carrying the CRT digit, v storing the residues itself, the write of c.py
in one expression, names reused), the image side (2,943 / 2,942 alone:
ft's bits by a running sum, the Laplacian test exact as 2*t+N-6*z>1, cb
inlined into the frame loop, dd's edge test as one min, the cell dedupe
on the lattice dict, the run state read off the row, f and p folded into
their callers, the ring bar as n>132 of 177 points, the pose list as one
comprehension, the neighbour loop over (2,3), the turn applied to the
angle), the shape (2,975 / 2,974 alone: idioms made byte-identical, the
y table from the i table, one-line tests). Refused by measurement, among
others: pow(j,-1,o) and divmod (not in count_reader's builtins), the
guard as the while condition (+12), walrus forms (+1 to +5), the
threshold unhalved (-5 but 20 of 4,003 blocks lost on edge captures).
The fold took 26 hand changes in descending gain, then the search tools'
payload-held parts (a rename -25/-26, line breaks -13/-11, definition
order -4/-5), then three search rounds (-6/-7, -2/-3, -6/-4, -1/-1,
-9/-8), a fourth moving nothing: 3,084 / 3,083 to 2,845 / 2,846, b.py
113 lines, 3,069 chars (from 129 and 3,386), S2 3,242, the data sheet 33
lines. The exhaustive order search (2,097,152 tuples, 62 s) and the
frontier keep (0,1,2,3,4,6); the next four tuples sit at 2,848 to 2,849.
The fold declined every whole winner of the rename and rewrite
searches (worth -20 to -3 each) because each pushed the payload from 217
to 218 blocks, a pin the format never set (the gate is 300 a page pair,
half a page about 307): lifted in round 2. make_c under the final b.py
(1,303 s) rewrote c.py to 14,976 B (sha 9db8f454), which codes to 5,648
B = 218 blocks (the owner's c.py fe019f32 codes to 5,626 B = exactly
217 under the same b.py; the boundary is 5,626 B); make_c's output is
the cycle's, so 218 stands and the sheet's number follows the build.
The harness: common.PRIMER defaults to the chain build's a.py, both
searches score the S2 digits baked at the build's orders, check_splits
refuses generator functions and returned generator expressions (lane D
shows both refused), lane S ties the build's S2 to the current reader
(a stale build fails), verify_grid's docstring says the exact count and
its check compares the sidecar's blocks_needed with it (a wrong sidecar
fails). The masks: a mask-capable pair exists (priorart/crinkler/fam.py,
exact to the chain's numbers at the orders tuple); on the pre-fold text
the best six masks give 3,066 / 3,067 against 3,084 / 3,083 (-18 / -16:
a.py +9 characters for the mask tuple in d()'s signature and the
256**s-1 line gone, the data -27 / -25 glyphs; the R2 payload 5,553 B
from 5,613), decoded back by the new d(); fitted to one text, so a
re-search (20 s) per reader change. They pay, and they change a.py, a
stage-1 change: deferred to the a.py round by the landing plan's rule
(stage 1's changes precede a later print), recorded here as its first
item. Open after round 1: gen_reader_long's comment keys and lane D's
mutation anchors (keyed to statements the fold rewrote; re-keyed once
the text is final), common.IMPURE_ROLES naming the inlined Load,
test_gen_v1 flaky under parallel pytest (passes alone).

*test_gen_v1 fixed* (2026-11-06): one output directory shared by every
pytest worker, each regenerating the pages into it with "w" opens, so a
worker reading during another's rewrite saw a short grid or a half
sidecar (the IndexErrors; a concurrent chain build was shown not to be
the trigger, the same rate with and without it). Each test writes to its
own tmp_path, the shared pages are built once per worker in a
tmp_path_factory directory and only read; script mode takes R2_TEST_OUT
or a fresh run directory. No check, seed or input changed; five runs at
-n 4 and two at -n 8 green, 107 of 107 checks in script mode. gen.py and
verify_grid.py untouched.

**D, round 2** (the block pin lifted): the searches under the rule
alone (upper falls, lower rises at most one, gen.gate_payload passes)
kept three steps, the fold's declined rename residual (-3 / -3), its
declined rewrite winner (-2 / -2) and a rewrite (-1 / -1): 2,839 / 2,840,
219 blocks; two rename winners refused by the rule, two residuals by the
split check; a full-default search then moved nothing. The exhaustive
order search on this text finds (0,1,2,3,4,6,17) at 2,837 / 2,837 (the
data 32 lines, 1,920 glyphs), a tuple outside template.FRONTIER's list:
taken up in round 3's order step on the final text. make_c under this
b.py (1,220 s) gave c.py a32c0585 (15,260 B), 5,593 B coded = 216
blocks. The round was stopped before its fixed-point run and the chain
rebuild when the owner lifted five rules of b.py's audit (below), since
the text moves again.

**The ruling of 2026-11-06 morning, on b.py's audit.** Asked which of
b.py's rules make no sense: the 72-column line (the listing's width),
the ban on ';' (one statement per line for the typist), the bans on '~'
and '@' outside a literal (the typist markup, '~' a line end and '@' an
indent; ruling 58 had freed '@' in literals), the builtin allow-list
(a.py's annex set: it refused pow(j,-1,o) for the Euclid loop, divmod,
zip, any, all, next; c.py uses zip, all, any, next, round, list, tuple on
the same finder's Python) and q and k reserved beside d (the print of
record's loader names; only d is inherited now). The owner: "yes, these
all need to go away." What stays, the owner's "yes": no import, no float
or complex, no true division, no exec or eval; d never bound at module
level and the definitions before the top-level code (the S2 slice); the
3.11 floor. c.py and d.py were never under the five: make_c asserts no
import and no inherited name bound; e2e_d asserts d.py's imports are
exactly os and sys.

**D, round 3, the short form (the owner, 2026-11-06 morning).** "a.py will
also change, which means everything again. So, for the optimisation
step this time, pick a known-reasonable solution (exercise everything
that we just decided, but preempt the full search)", and: "in the future
we'll again be doing full passes, just not this one." So this round
applies the lifted rules directly (pow for the Euclid, the lines joined,
the freed builtins where they shorten, ';' and '~' only where the scorer
shows a gain), one rename and one rewrite search round, the frontier's
tuple, make_c once (its fixed-point run deferred), the chain, the
long-form re-key, the print PDF; the full passes (the three angles, the
searches to convergence, make_c to its fixed point, the exhaustive
orders or masks search) return at the close of the stage-1 round.

**D, round 3 landed, and the print (2026-11-06 afternoon).** The lifted
rules applied: the CRT as one sum, r=sum(a*b[y]//y*pow(a//y,-1,y)for y
in b), the extended-Euclid loop gone (-30 / -30; the incremental
pow(j,-1,o) forms gain -19 to -22 against it); four lines joined back
that the 72-column rule had broken (-3 / -5); the duplicate-bullseye
test by any() (-4 / -3); the line breaks re-placed with no column bound
(-1 / -1); one rename round (k to module level, -5 / -4); one rewrite
round of four steps (-2 / -3): 2,839 / 2,840 to **2,794 / 2,794**.
Measured and not taken: ';' at all 29 sites (+0.4 to +17 bits each,
none a glyph), '~' (no -x-1 in the text; three spellings worse), zip in
the comb finder (+16), the starred max (+2), map for the header (0),
divmod, next, all and min(default=) not shorter. The orders: the chain's
(0,1,2,3,4,6) kept; the exhaustive search's top three (…,11,21,22,23),
(…,11,21,22,24), (…,11,18,21,22) each 1 B under on the pages and worse
by typed total. make_c once (1,342 s): c.py a32c0585 (15,260 B) to
7173700249b61b66 (15,262 B, 367 lines, CRC-32 534424287), 5,587 / 5,586 B
coded, 216 blocks; its fixed-point run deferred to the stage-1 round's
close. The long form re-keyed (12 comment keys moved, the Euclid comment
dropped with its statement, lane D re-anchored, every mutation refused);
all five lanes green, the four pytest files 23 passed. The chain: a.py
28 lines, 786 chars; the data sheet 32 lines (29..60), 2,008 chars,
1,880 glyphs; S2 3,237; b.py 112 lines, 3,029 chars as text, 3,688 B as
built (sha upper 4f4bfe59, lower 9830db10); 2,197 / 2,198 B spare. The
print: the PIN set (28, 32, 60, 2, 216), the sheets reading "the data
sheet's 32 lines", "After line 60", "Any 216 of the 1,230 blocks"; the
QR codes remade twice byte-identical (qr-a a.py 814 B, 20-L mask 5;
qr-d the 32 data lines 2,104 B, 34-L mask 1, down from version 38),
both decoding byte-equal from the rendered sheets at 600 and 150 dpi;
rebuild_v2 --twice byte-identical: build/sheets/print-2026-11-06.pdf,
8,422,177 B, 6 pages, sha256 73c39a6d1cd602cf0a1fba70da10393ffa602da9
a15499278c5ebad0a05f3f1f; the instruction boxes 21 x 53 and 19 x 66,
the air below the code blocks 22.6 mm (sheet 1) and 26.4 mm (sheet 2;
7.8 mm estimated at 36 lines). No physical print. The round's record for
the tree: bootstrap/r2/LANDING-2026-11-06.md; this document closes here.

**The round in one line.** 3,258 / 3,259 typed on 39 data lines, a
header, chunks, copies and a CRC-32 in b.py, became 2,794 / 2,794 on 32
lines: a residue code with no header, any 216 of 1,230 blocks from
either page or half a page, b.py 112 lines from a role-named template,
c.py with its own CRC-32, make_c once under the new primer; -464 typed
glyphs, -14.2 %, the masks (-18 / -16 measured) and the full passes left
for the stage-1 round.

**After the commit, 2026-11-06 afternoon, the sheet words.** The owner on
the header: "why did you change away from monolith? for the future, not
now, go back to monolith and append (216 BLOCKS) right behind it before
the 1/2 or 2/2 -- remove the word 'page'. modify the generator
accordingly. don't emit new pages." And on the paragraph: "'Use one print
only, label the sheets.' <expletive>? loose this. the sheets are labelled, and
they can use as many prints or photos as they like. you meant 'print
version' but you don't need to tell them, there _is_ only one."
print_sheets.headers() now takes the block count from the build and
renders "C.PY - STAGE 3 MONOLITH (216 BLOCKS) 1/2" (65 of 72 columns, one
date column), the sentence is gone from paragraph 3; no pages emitted,
the print of 2026-11-06 carries the words as built.
