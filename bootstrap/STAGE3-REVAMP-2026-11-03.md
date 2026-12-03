# STAGE3-REVAMP-2026-11-03: the stage-3 payload c.py, revamped (working document)

The stage-3 payload is c.py, the program the two R2 bullseye pages carry and
b.py writes from them. Its job is to read the two stage-4 pages and take their
payload apart into d.py and d.ata, from which d.py restores the condensed
receiver: the holo3 receiver, the analyzer and the driver, prose-stripped, about 200 KB on the pages and about 1.8 MB of Python source on disk, with which the finder then reads the release pages of the next stage (bootstrap/stage4/stage-4-readme.md:1-15). This document works the owner's six-step brief of 2026-11-02, one section per step. A key like `[AC t12 m0]` is session, owner turn, message in an unpublished ledger; `path:line` is the tree at 835730e8.

## 2. The action plan for c.py (as understood on 2026-11-03)

c.py is the program on the two bullseye sheets. After the revamp it reads the
two stage-4 pages from a scan or a careful photo, whole or in part, takes
their payload apart into d.py and d.ata, and tells the finder to run d.py.
Everything below serves that sentence. Each item is a concern, the action
proposed for it, and what the action costs or frees. The sources are in
section 7.

1. The archive layer is dead weight. c.py still carries the container
  parser, the archive decoder and the tar unpacker from the old monolith,
   and stage 4 relies on none of it. Action: remove them, with their dispatch,
   their paragraph in the docstring and their tests; amend the ruling in the
   record that kept them. Consequence: on the order of a thousand bytes of
   the two pages come free. The exact figure on today's text is unmeasured;
   the layer cost about 1,200 bytes when it went in.
2. The new payload needs a parser. The stage-4 pages carry a two-byte
  length, then d.py compressed cold, then d.ata. Action: a few lines that
   split at the length, decode d.py with the chain's decoder, write d.py and
   d.ata beside each other, print the instruction to run d.py, and stop. The
   decoder is asked for more bytes than any d.py and the result is cut at the
   first zero byte, which is the stop sign: past the end it yields only
   zeros, and Python source has none. Consequence: a few dozen bytes on the
   pages; nothing of the release is baked into c.py, no length, no bound, no
   hash; payload.bin is no longer written. Decided. Built 2026-11-03: with
   the decoder of card 5.4, which stops when its state is empty, the text
   comes out exact, so there is neither an over-ask nor a cut; the parser
   reads the count, the orders and the length, decodes, writes the two
   files, prints the close line and the instruction, and stops.
3. The decoder and the CRC come from b.py. c.py cannot carry the chain's
  decoder in its own text without paying for it on the pages. Action: b.py
   writes c.py with its own text in front, everything before its top-level
   code, in one slice; c.py drops its own CRC table and uses b.py's. Nothing
   on the pages changes, because b.py's text is already the primer c.py is
   compressed against. Consequence: about a dozen more typed characters in
   the chain; the generator of c.py must leave the two inherited names
   alone; the inherited CRC is nine times slower, about two percent of a
   decode. Decided. Built 2026-11-03: one slice of 3,944 bytes; the primer
   is bound to the letter c, the letter the reader's own checks accept that
   types fewest; the check of c.py's CRC left b.py with it, as ruled; 35
   bytes of the pages freed and eight typed characters fewer.
4. d.py's compression orders. The orders the decoder needs for d.py must
  not depend on anything in c.py or on the chain's defaults. Action: the
   payload header carries them, one byte for the count and then the orders
   as bytes, in front of the two-byte length; c.py reads them and hands them
   to the decoder. The value is the winner of the backward elimination on
   d.py, a tool of the stage-4 packer, run whenever d.py changes.
   Consequence: a dozen bytes on the stage-4 pages against a margin of
   fifteen kilobytes; a few dozen characters of parsing in c.py, about what
   spelling a tuple out would have cost; c.py carries nothing of stage 4,
   and a re-pack at other orders never touches the chain. Decided
   2026-11-03.
5. The chain's own orders. Ruled: the orders are optimised at every stage,
  c.py's compression for the smallest size, the data sheet's for the least
   typing. Action: a second set of orders, spelled in b.py's call, for c.py.
   The order of work: c.py's orders are found first, by the backward
   elimination on c.py with today's b.py as the primer, and fixed; with them
   as an input, a.py and the data sheet are optimised together for typing,
   the stage-1 builder's selection answering for the typing only, and the
   page gate is checked once on c.py's size at the fixed orders.
   Consequence: a dozen typed characters; the search costs minutes, since a
   candidate is one primed encode of c.py; the coupling back from a.py and
   b.py to c.py's orders is a few bytes, so one round settles it; the
   convergence runs once after, with c.py's size re-checked last.
   Measured 2026-11-03, the proven optima within the pools: nothing for
   the data sheet, twelve bytes for c.py, four for d.py (card 5.7). Not
   executed in the build of 2026-11-03, by the owner's instruction: the
   orders stay as they are until c.py's shape is known.
6. The resolution is free-form. Today c.py needs the dpi and, failing that,
  tries the three scanner settings. Action: c.py measures the cell pitch and
   the affine lattice from the image itself, so that any resolution and a
   part of a page work. Consequence: unknown bytes on the pages; an earlier
   attempt was priced at 250 bytes and misread a clean scan; the method is
   the open design question of this plan, to be chosen with the budget of
   item 7 in hand. Phone frames of parts of a page come after, as an
   experiment of their own. Built 2026-11-04: the ladder of trial pitches
   from 1.4 to 12.08 pixels a cell, 8 % apart, tried in the order of the
   lock's own coarse sweep at the page's centre, with the quick refusal and
   no estimator; c.py asks for the file alone. It frees 40 and 42 bytes,
   the spare now 1,955 and 1,958, and costs about 33 seconds of ranking on
   every page read. Built 2026-11-04, the estimate in front, on the owner's
   order of the day: the edge estimate names the rung and the ladder is
   walked outward from it, the ranking gone, with a map of the tiles after
   each scan and a line for the estimate, for each rung that places nothing
   and for the lattice found; a clean page reads in 35 to 57 seconds instead
   of 67 to 87, the results the same on all 25 test images, a wrong estimate
   costing up to 285 seconds; 544 and 543 bytes spent, the spare now 1,411
   and 1,415.
7. The budget decides the order. Two pages, 475 bytes to spare today. Item 1
  frees, items 2 to 6 spend, and nothing has been measured on today's text.
   Action: build 1, 2 and 3 first and measure; then 4 and 5; then design 6
   against what is left. Consequence: the free-form resolution is the item
   that may not fit, and it is the last to be designed.
   Measured 2026-11-03, built and converged: the spare is 1,915 bytes in the
   upper case and 1,916 in the lower, from 475 and 478. The archive layer
   freed 1,178; the inherited decoder and CRC 35; the empty-state decoder,
   the parser and the one-volume stop another 227, since the pooling of
   several volumes cost more than the parser does. c.py is 20,992 bytes raw
   and 8,693 coded; the typed total fell from 3,289 to 3,258 characters.
   That is the budget of item 6.
8. One convergence at the end. Every change of c.py re-runs stages 1 to 3:
  a.py's constants, the data sheet, b.py, and the stage-3 print of record.
   The stage-4 pages regenerate once, for the header of item 4, and the
   chain never touches them after. Action: converge once, after items 1 to 6
   are in, not after each. Consequence: the print of record of 2026-10-26 is
   replaced; the Plate's owed items wait for it. Measured 2026-11-04, the
   morning's convergence after item 6: the generator gave c.py back byte
   for byte, b.py and the typed totals unchanged, the R2 pages regenerated
   in the chain build at 8,653 and 8,650 bytes; the second convergence of
   the day, after the estimate, the map and the progress lines, at 9,197
   and 9,193 bytes; the print's PDF not rebuilt, and nothing printed.
9. Shown to work. Action: the simulated scans of the stage-4 pages through
  the new c.py, byte for byte, d.py run, the tree restored; the free-form
   resolution as its own run on scans at several resolutions and on parts of
   a page; then a paper run on a go. Consequence: c.py's tests lose the
   archive cases and gain the parser and the resolution cases.
10. After the functionality, the shape. c.py has recurring code with
  diverging names, which compresses badly. Ruled: the pass that reshapes
    it for the smallest pages comes after items 1 to 6, as its own dive.

Yours to decide, now that items 1 to 5 are built: the method of item 6,
against 1,915 bytes. (The loop after the first close and the hash line were
ruled on 2026-11-03: stop, and the line stays.) Ruled 2026-11-04: the
ladder in the order of the reader's own phase sweep, with the quick
refusal; built, and the spare was 1,955 bytes. Ruled 2026-11-04, later in
the day: the edge estimate names the rung and the ladder is walked outward
from it, so the ranking sweep goes; a tile map after each capture; a few
progress lines while a page is read; built, and the spare is 1,411 bytes.

## 3. Do the bullseye sheets change? (2026-11-03)

The question of this section: does the look of the two sheets change in the
revamp, and if so, for what. The history of how they came to look as they do
is in section 8; the numbers below are its numbers.

The default is no change. The format closed on paper three times: from four
phone photos on 2026-10-20, and from flatbed scans of the two prints of
2026-10-23 and 2026-10-26, c.py back byte for byte, once from a print made
at 97 percent size. Any change to the printed format, whatever it is, costs
the same four things: a reprint of the stage-3 sheets, a rewrite of the part
of b.py that finds the bullseyes (typed by hand, every glyph counted), a
re-run of the convergence, and a new round of measurements, because the
sheets are proven only in their present form. So a change has to pay for
that, and the candidates are below with what each would pay and cost.

A. Less typing, by a bullseye the lattice cannot imitate. The finder types
   about 3,300 characters for a.py and the data sheet. Some 110 of them are
   the ring check, the test that tells a bullseye from the hundreds of
   lattice crossings that pass the first scan. A bullseye with a feature the
   timing lines cannot produce would let the check go. That was the format
   round of 2026-10-22: three variants (a wider band, an inverted bullseye,
   a bullseye with its axis bits moved to one flank), none adoptable as
   built. Each held fewer chunks than the format of record, and each let
   through hundreds of false bullseyes; the round also showed that it was
   measuring the reader's adaptation at least as much as the format, so the
   variants are untested until the reader is fixed first, and those fixes
   cost glyphs back. A fourth variant, a cross made of the two middle
   stripes, was proposed afterwards and is unmeasured; thinner rings were
   mentioned once. Benefit: 100 to 150 glyphs, three to four percent of the
   typing. Cost: a second round with the reader fixes first, nobody has
   priced them, then the four things above.

B. The two cuts that waited for the content to be final. A wider quiet ring
   around each bullseye would save about 120 glyphs; the header as an
   ordinary data block instead of 79 modules around every bullseye, about
   30. Both were parked on 2026-10-22 until the content is final. The
   revamp is the moment the content becomes final, so this is when they are
   taken or dropped. Benefit: about 150 glyphs. Cost: the four things above
   and, for the header block, a single point of failure that the bullseye
   header was introduced to remove.

C. Resilience. What the sheets survive by design: the loss of either whole
   page; a straight strip narrower than 46 millimetres, which takes at most
   two of a chunk's three copies; a blot under 160 millimetres across, the
   same; a torn corner, unless its legs run past 210 millimetres. What was
   measured: in simulation, 16 of 16 damaged frames read alone; on paper,
   two halves of a page photographed separately both closed. What the
   sheets do not survive: half of every page lost along the centre line,
   where nine or ten chunks of each group lose all three copies; a bent tear
   through the stack; two independent damages; and the page with one
   bullseye left, which reads in about half of the renders. The one change
   on the table is the half-page placement: a copy on each side of the
   centre line. Benefit: the half-page case. Cost: the strip the sheets
   survive drops from 46 millimetres to under 9, and the four things above.
   The record holds this as open with the 46-millimetre design standing.

D. A stronger first page. A first sheet with larger modules carrying a
   stronger reader, so that the finder types 20 to 25 percent less, for one
   more printed page. Parked; not a change of these sheets but a sheet in
   front of them.

E. Fewer bullseyes. Ten instead of fifteen, with header copies in their
   place, was floated and set aside without a ruling: every bullseye already
   carries the header, and a lone bullseye's weak spot is the header itself.
   Benefit: never priced. Cost: the four things above.

What needs no change of the format. The margins and the header line at the
top of the sheets were ruled on 2026-10-23 as rendering only and are done.
The fill: c.py shrinks with the revamp, and the second page simply carries
more fourth copies and white slots; the generator does that by itself. The
free-form resolution of the plan is a stage-4 matter: these sheets are read
from phone photos already.

Nothing on the table pays for a reprint on its own. The typing
cuts, A and B together, are about 250 glyphs of 3,300, and A needs the
reader fixed first at a cost nobody has measured, while B costs a reprint
for 150 glyphs. The resilience is proven for everything except the
half-page case, and the fix for that case gives up the strip. So the sheets
keep their look, and the revamp changes c.py and the chain, not the pages.

Ruled 2026-11-03: the bullseye format and b.py do not change in this
revamp. The candidates above, the second round, the two cuts and the
half-page placement, are revisited later, once the c.py that fulfils the
wishlist exists and its size on the pages is known.

One wording point for the format's document, not for the pages: it uses
chunk for the data unit and block for the printed slot, and you ruled on
2026-10-22 to say blocks throughout.

## 4. The copies and their placement (2026-11-03)

The question, in your words: "do we have exactly 3 copies of each tile
spread over the two sheets at maximum distances?" Yes to three copies:
every one of the 390 chunks has exactly three placed copies, and 60 of them
get a fourth in slots that would otherwise stay empty. Yes, the copies are
on both sheets, but not evenly: a chunk's home sheet carries two of them
and the other sheet carries one. No to "maximum distances" in the plain
sense. The design maximises something else, described below.

The rule, as the generator places a chunk:

1. The sheet. Chunks are numbered in groups of 204, and each group has a
  home sheet. With two sheets, copies 0 and 2 go on the home sheet and
   copy 1 goes on the other. Only from three sheets up does each copy land
   on a different sheet.
2. The row band. Copy 0 sits in the top third of the block rows, copy 1 in
  the middle third and copy 2 in the bottom third.
3. The column. Copy 0 fills the top band in reading order, by the chunk's
  number within its group. Copies 1 and 2 go to columns chosen by two
   fixed shuffles of the 21 columns, at the same height inside the column.
   Bullseyes make some columns one block shorter than others. Because of
   this, two chunks have their copy 2 moved to the two spare blocks in the
   bottom row. A given number gets the same slot on whichever sheet holds
   it.
4. The leftover slots. Whatever stays free on a sheet takes fourth copies
  of the sheet's home group, in number order. Any slot still free after
   that is printed white. The fourth copies follow no geometric rule and
   carry none of the guarantees. Chunk 206 has its fourth copy only nine
   rows below its copy 0.

What the design optimises: the narrowest straight strip, at any angle, that
touches all three copies of a chunk, measured with the two sheets laid on
top of each other. This guards against damage in the same place on every
sheet, such as a fold, a scratch or a hole through the stack. The design is
the best of its family: the record finds no wider guarantee feasible. It
does not optimise the distance between copies. It does not cover the
half-page case of section 3. It does not cover the loss of one sheet
combined with damage on the other. That gap is real at two sheets: if the
home sheet is lost, copy 1 on the other sheet is the chunk's only copy.

The pictures are bootstrap/build/stage3-revamp/sheet1-copies.png and
sheet2-copies.png, beside placement.json, which holds the same data per
block. The folder is not under version control. The drawing script in the
tree, bootstrap/r2/draw_copies.py, rebuilds all three files on demand. It
takes the placement from the generator and does not compute it again. Each
picture shows the 21 by 30 grid of one sheet. Every block is labelled with
its chunk number and "copy k of n", and shaded by copy. A bullseye is drawn
as a ring marked BE. Heavy lines mark the three row bands. Today's counts:

1. Sheet 1: home of chunks 0 to 203; 594 placed copies; 21 fourth copies
  (chunks 0 to 20); no white slots.
2. Sheet 2: home of chunks 204 to 389; 576 placed copies; 39 fourth copies
  (chunks 204 to 242); no white slots.

Each sheet has 615 data slots and 15 bullseyes. Sheet 1 stays full until
the count falls below 207 chunks, where one sheet would suffice. On sheet 2,
white slots first appear below 341 chunks: at 340 there are 3. These
thresholds come from running the generator at those counts today.

The record gives three figures for a full sheet. The narrowest strip is
46.3 millimetres, with a median of 72. The smallest disc that touches all
three copies has a radius of 79.9 millimetres. Copies 0 and 2 are at least
19 block rows apart. All three figures were computed again today for 390
chunks and match the record exactly. The worst chunk is chunk 20. Either
sheet can be lost whole; only the loss of both sheets is fatal.

## 5. The c.py cards (draft 1, 2026-11-03)

Each card turns one item of the plan in section 2 into a change the owner
approves as it stands. A card says what goes out of c.py and what comes in, by the
sections of the readable source. It then says what changes outside c.py, the
price, the risks, the order and the status. A price that is not in the record
is measured as 5.1 says. The budget is two pages of 10,608 bytes, with 475
bytes spare today. The shape pass of item 10 comes after the last card as its
own dive; 5.9 says how it meets the convergence.

### 5.1 The measuring rule (item 7)

There is no change to c.py. Before 5.2 lands, today's c.py is measured again
with the chain's own coder, primed with the current chain build's b.py at its
orders, in both cases of the alphabet. The record gives 10,133 bytes coded and
475 spare in the upper case, and 10,130 and 478 in the lower.

Measured 2026-11-03: the chain built for both cases, 20 seconds each, b.py
4,487 bytes at the orders 0, 1, 2, 3, 4, 6, as the record; today's c.py,
24,176 bytes raw, codes to 10,133 bytes under the upper b.py and 10,130
under the lower, 475 and 478 spare, the record's numbers exactly, four
seconds an encode. The numbers and the two eliminations of the note below
are in bootstrap/build/stage3-revamp/run-5.1.json, the log beside it, not
under version control.

gc: for my curiosity, also run the order discovery on current c, and see if we get something different/better.

Run on 2026-11-03 for both cases, c.py primed with the chain build's
b.py, the stage-4 discoverer's rule with a primer, nine minutes each on
eight workers. Nothing better. The elimination ends at the orders 0, 1, 2,
3, 4, 5, 15, 31, 32 with 10,133 bytes in the upper case and at 0, 1, 2, 3,
4, 5, 15, 32 with 10,130 in the lower: the same sizes as the chain's six
orders. The full set of 33 costs 360 bytes more; d.py's winner gives 10,130
and 10,126, three to four bytes better than the chain's tuple. Around the
chain's tuple the landscape is flat within a few bytes, and the greedy path
down from 33 orders stops on a plateau no better than the chain's six. For
c.py the orders are worth a handful of bytes at most, which bears on 5.7.

After each card, the generator runs under the same primer, and the sizes
measurement gives the raw bytes, the coded bytes and the spare. The difference
is the card's price, one line in the stage's measured record. A card that
changes b.py (5.3, 5.7) also gets a chain build for the typed total.

The last convergence moved these numbers by 14 bytes. The deciding number
comes from 5.9. The threads estimate 1,500 to 1,660 bytes spare once the
archive layer goes. That is today's 475 plus the layer's 1,183 at its price
of 2026-10-20, with nothing counted for the parser, and none of it was
measured on today's text.

Risks: a primer that is not the chain build's of the moment prices a card
wrongly. The generator rebuilds it on every run.
Order: first.
Status: run 2026-11-03; the rule reproduces the record.

### 5.2 The archive layer goes (item 1)

Out: section 10 up to the main loop, meaning the container's note, the archive
decoder with its progress mark, and the tar unpacker. From the main loop at
the end of the file, the test for the archive's magic and the decode, check
and unpack behind it. From the docstring, the archive paragraph. Section 10's
banner is renamed for the main loop, which is all that stays under it.
Nothing comes in.

Outside c.py:

1. The unit tests lose their two archive cases and the encoder taken from the
  old archive receiver. The plain case and the harness are rewritten in 5.4,
   and until then the end-to-end test checks the payload byte for byte.
2. The record's ruling that kept the layer is amended, and the stage's pages
  follow.
3. The generator's provenance check fails from this card on, and every later
  card adds to the failure: 5.3 touches section 6, and 5.4 and 5.8 touch the
   main loop, the scan and the reader. Today the check holds the readable
   source to the retargeted monolith plus twenty documented changes of
   2026-10-22 and 23, five in the docstring and fifteen in code. There are two
   ways to repair it:
  - Keep the anchor at the retarget and let each card add its documented
  changes, as the repair of 2026-10-23 did. The link to the monolith stays
  direct, but the list of exceptions grows until it covers most of the
  file.
  - Re-anchor at the readable source as committed, with each card's changes
  documented from there. Today's check is kept frozen as the proof of that
  anchor, so the link to the monolith holds in two steps.
   Recommended: the second.

gc: accept that provenance will drift and break, we will re-anchor it when we are done with the edits. i assume we will do our changes on the readable version of [c.py](http://c.py) anyways, and [c.py](http://c.py) will not be fully functional during our changes.

Ruled 2026-11-03: the provenance check is left to break during the edits and
re-anchored once they are done. The edits are made on the readable source;
the generated c.py is not fully functional between cards and is only
measured.

Price: 1,183 bytes when the layer went in, on the monolith of 2026-10-20 and
before the name search. Today it is on the order of a thousand, to be
measured.

gc: the memory really is not a concern.

Risks: none to stage 4.
Ruled 2026-11-02: stage 4 relies on nothing inside c.py; the archive decoder goes from it.
Order: after 5.1.
Status: decided by the rulings; the provenance check waits for the end.
Built 2026-11-03: c.py 21,847 bytes raw, coded 8,955 and 8,952, the spare
1,653 and 1,656: 1,178 bytes of the pages freed, five fewer than the layer
cost when it went in.

### 5.3 The decoder and the CRC from b.py (item 3)

Out: from section 6, the table CRC, meaning the table, its loop and the
function. That is ten lines. In: nothing but the calls. The tile's
certification calls b.py's CRC instead.

b.py writes c.py with its own text in front, everything before its top-level
code, in one slice. That is about 3,950 of its 4,487 bytes, measured on the
readable reader: a.py's decoder and the reader's definitions.

gc: we don't have that version of [b.py](http://b.py) yet, so we'll have to simulate that, right? are are you going to change [b.py](http://b.py) in lockstep? also, all this text is about crc32 only, what about cm2? this should also come in from [b.py](http://b.py) in the same move.

In lockstep, and no simulation: the card edits b.py's readable text (its
last lines) and the chain build then makes the real new b.py, with the slice
bound baked like the length and the CRC it already bakes. The tests prepend
that build's slice to c.py, which is exactly what b.py will do. The decoder
comes in the same move: it is the first 552 bytes of b.py, so it lies inside
the one slice; the card dwelt on the CRC because that is the only thing c.py
has today and loses, while the decoder is new to c.py and is first used by
the parser of 5.4. One thing to put right on the way: the readable reader's
copy of the decoder is stale (nine orders, no orders parameter), so the
readable tests must take the slice from the chain build, not from that copy,
or the copy is refreshed first.

Outside c.py:

1. In b.py, the decode line and the write line change: the text is bound
  once and the slice is written first. That is about 13 typed characters.
2. The slice bound is a constant of the fixed point, like the length that
  b.py bakes in for c.py today. It moves with the chain's default orders,
   which are spelled inside the slice, and b.py differs between the two cases
   of the alphabet. So the chain build computes it for each case and checks
   that it ends where the top-level code begins.
3. The generator treats the two inherited names like built-ins: it never
  binds or renames them. Today c.py binds both letters itself.
4. Proposed: every test and run puts the chain build's slice in front, as
  b.py will.
5. The unit tests state that b.py's CRC is the standard CRC-32 and that c.py
  binds neither name.

Section 3's ruling keeps the bullseye format and b.py's reader as they are.
Items 3, 5 and 8, ruled the same day, change only b.py's last lines and the
constants it bakes in, so this card and 5.7 stay inside that ruling.

Price: nothing on the pages for the prefix, because b.py's text is already
c.py's primer. The ten lines of the table CRC come free, by an amount to be
measured. b.py's CRC is nine times slower: about 1.6 seconds on two pages,
about 2 % of a decode. The record's 14 seconds were for the old 15-page
volume.

Risks: a slice bound off by one byte breaks c.py on its first line. The
chain's end-to-end run catches it.
Ruled 2026-11-03: b.py's CRC is c.py's; the prefix is one slice, spelled for the fewest typed characters.
Superseded 2026-11-05: b.py's b() is no longer c.py's CRC-32. The owner:
"we found a way to change b.py to not need crc code at all. now i know
stage 3 uses crc. there is the current b.py implementation of crc32. bring
a copy into c.py, so c.py depends on d() alone (i think)." c_readable.py
carries crc32(), b.py's b() copied; c.py takes d alone from the slice.
Ruled 2026-11-03: the check of c.py's CRC in b.py goes with its baked
number; the sheets' own CRCs carry the integrity of the bytes, and the Plate
is owed one sentence: a c.py that fails to compile means b.py and the sheets
are from different prints. b.py's tail is then the primer bound once, the
decode, and the write of the slice and the text, three lines.
Order: after 5.2.
Status: decided by the ruling. The testing rule is proposed.
Built 2026-11-03: 35 bytes of the pages freed, eight typed characters fewer.
The slice is 3,944 bytes, baked by the builder as a third token beside the
length (the CRC's token gone, as ruled); the primer is bound to the letter c,
not p, since the reader's soundness check refuses p (it names the pose
function read inside other functions) and of the letters it accepts c types
fewest; the line `if n:` stays above the tail, since without it an empty
line before the close ends b.py in a name error. The generator gained a
first step that respells the minifier's own b and d bindings and keeps both
letters out of its rename pools, about ten bytes of the pages. A wrong
primer no longer stops at an assert but writes a c.py that does not compile,
which the chain's negative test now checks, and which the Plate's owed
sentence covers.

### 5.4 The payload parser (item 2)

Out:

1. From the main loop, the write to payload.bin, the numbered names for
  further volumes, and the "written to" part of the close line.
2. From section 1, the output file's name.
3. From section 8, the volume's record of the file it was written to.
4. From the docstring, the sentences on payload.bin and its numbered
  siblings.

In, where a volume closes, in this order:

1. The first byte, the number of orders.
2. That many bytes, the orders (5.5).
3. Two bytes read as a big-endian number, the length of the compressed d.py.
4. That many bytes read as one big-endian number and handed to the inherited
  decoder, cold, at the header's orders. The decoder is asked for a count
   derived from the length, well beyond any d.py.
5. The result cut at its first zero byte, the stop sign. What comes before it
  is d.py.
6. The payload's bytes after the compressed block, which are d.ata.
7. Both files written in binary, into the folder the finder runs c.py from.
8. A line telling the finder to run python3 d.py with a folder.
9. The stop of 5.6.

Outside c.py: the unit tests close a stand-in volume on a synthetic payload,
made of a small d.py compressed cold by the chain's encoder, a header and a
few bytes of d.ata. Both files are compared byte for byte. Stage 4's
assembler already refuses a d.py with a zero byte. Stage 4's packer checks the
same thing or pins it in a test.

Price: a few dozen bytes, to be measured.

Measured 2026-11-03, the chain's decoder on the stage-4 payload of record
(the block 3,908 bytes, d.py 13,004): asked for d.py plus 64 bytes, 1.2
seconds; at four times the block, 1.3; at eight times, 1.9; at twelve
times, 2.5. The square does not bite at these sizes, and every run gave
d.py followed by zeros only. So the multiple is a free choice; eight times
has room for a d.py twice as compressible.

Also measured, the owner's alternative: the decoder stopped when its state
reaches zero instead of after a count. The state only shrinks and is zero
exactly when every bit still to come is zero, as a.py's own comment says,
so a decoder that ends its byte loop there yields the text up to its last
byte that holds a one bit, and nothing after. Tried with the readable
decoder's loop so changed: d.py's block cold gives d.py exactly in 1.2
seconds, c.py's block under the chain's b.py gives c.py exactly in 4.2
seconds, the same times as with the count. The one limit: a text that ends
in a zero byte loses it, which none of the chain's three texts does, each
ending in a newline. What it would remove: the count from the decoder, the
baked length 3,935 from a.py's call and the baked length of c.py from
b.py's, the over-ask and the cut from c.py. What it would touch: the typed
decoder's text in a.py, and with it the chain's tests and the record's
copies of it. The choice is the owner's; an injectable stop check would cost
typed characters for the same effect.

What the record says, found 2026-11-03 on the owner's question: a stop on
the first zero byte inside the decoder was proposed on 2026-11-01 and set
aside for one reason, that the decoder was then to be copied verbatim into
c.py and a changed copy would lose the primer's discount, priced at about
60 bytes of the pages; the over-decode with a cut was chosen to keep the
copy verbatim, and the owner's words of that day asked only for the 16-bit
length of the compressed block instead of a zero byte between the parts.
Earlier, on 2026-10-19 and 20, the chain baked every decoded length as a
constant, no length field and no terminator, because the owner asked why
carry one. With the decoder now inherited from b.py and not copied, the
verbatim reason is gone: a stop inside the decoder costs typed characters
instead, and there it saves, since the baked counts in a.py's and b.py's
calls go with the count parameter. For Python text the two spellings stop
at the same place: the zero state is reached exactly when the bits still
to come are all zero, and a zero byte is eight of them; the zero-state
spelling is a few typed characters shorter and stops one byte earlier, the
first-zero-byte spelling says what it means.

Proposed 2026-11-03, the zero-state decoder as an actual d(), from the chain
build's a.py of today: the count parameter leaves the signature; the byte
index starts at zero beside the other three locals; the byte loop runs while
the state is not zero, which covers the primer too, since the state is not
touched while the primer is read and stays nonzero until the text's last
one-bit is out, and the loop counts its own bytes; the return takes the
bytes read so far. Four lines change and the function shrinks from 420 to
413 characters (the owner's simplification of the loop test, 2026-11-03);
a.py's call loses its five-digit count, b.py's call its six characters of
length. Ruled 2026-11-03: no line joins in d(); the 413-character form
stands as written. Run on the three blocks
of the chain against today's decoder: the reader under a.py, c.py under
b.py, d.py cold at the header's orders, each byte-exact at the same speed.
The limits: a text ending in zero bytes loses them; a zero byte inside is
kept; an empty text gives an empty output. The text and the log are in
bootstrap/build/stage3-revamp/d-zero-state.log.

Risks:

1. A count too small cuts d.py short without a word. The multiple's margin
  and stage 4's qualification of every build guard against it.
2. Any closed volume is split blindly, which the record accepts.
3. The envelope's SHA-256 has already checked every byte, so c.py carries
  nothing of the release.

Ruled 2026-11-02: d.py's length is not carried; the decoder is asked for more and cut at the first zero byte.
Superseded 2026-11-03 (5.4 and 5.5): the zero-state decoder takes no count
and stops when its state is zero, nothing is cut, and the orders come from
the header. (Noted 2026-11-04 by the rulings audit of card 5.11.)
Ruled 2026-11-03: no payload.bin; c.py writes d.py and d.ata, tells the finder to run d.py and stops.
Order: after 5.3, together with 5.5 and 5.6.
Status: decided by the rulings.
Built 2026-11-03, with 5.5 and 5.6: 227 bytes of the pages freed, the
pooling of several volumes having cost more than the parser; c.py 20,992
bytes raw, coded 8,693 and 8,692, the spare 1,915 and 1,916; the typed total
3,258 and 3,259. The decoder is the 413-character text exactly, in the
template with its readable names, the reference decoder and the known-answer
vectors following (the all-zero vector now ends in a newline, since a text
ending in zero bytes would decode to nothing). a.py's call is `y=d(i,c)` and
b.py's `o=d(int.from_bytes(g),c)`; the a.py slice is now 39 to 584.

### 5.5 The orders from the header (item 4)

In, at the front of the parser: the first byte and the orders after it, which
are handed to the decoder. c.py holds no orders of its own for d.py. The
header lands with the parser because they are the same few lines. The plan's
measuring point after items 1 to 3 therefore becomes the measurements after
5.2 and 5.3. The point before the resolution is designed comes after 5.7.

Outside c.py, stage 4's side: the packer writes the header, runs the backward elimination when
d.py changes, packs at the winner, and is building the payload with a 9-byte
count-and-orders header in front of the 2-byte length. The stage-4 session regenerates the pages end to end. The tie between
stage 4's orders and the generator's, once pinned by a stage-4 test, is gone.

The header ruling replaces the written-out orders recorded in section 7,
together with their one home and the fallback to b.py's default. The carried
card on that one home lapses. The elimination for d.py is the stage-4
packer's tool.

Price: on the stage-4 pages, nine bytes of header and 38 bytes saved on d.py,
a net 29 bytes less. The margin goes from 15,434 to 15,463 bytes under the
two-page line of 216,985. In c.py, a few dozen characters, about what
spelling out the orders would have cost.

Risks:

1. A header that states other orders than the ones d.py was packed at would
  decode to noise, cut at a random zero byte. Stage 4's packer reads its
   payload back through the chain's decoder.
2. An order byte beyond the decoder's range is untested. The packer writes
  only the elimination's winner, from 0 to 32.

Tests: on synthetic payloads and on stage 4's built payload. The sheets'
simulated scans follow once their pages carry the header (5.10).
Ruled 2026-11-03: the payload header carries d.py's orders, one byte for the count and the orders as bytes, before the two-byte length.
Order: with 5.4. Its full test waits for stage 4's regenerated pages.
Status: decided by the ruling.

### 5.6 The volume's close and after (item 2 and the plan's open questions)

Today the reader loop reads on after a volume closes. It writes each closed
volume to its own numbered file, prints a close line with the payload's size
and SHA-256, and lists at the end what did not close. With one pair of output
files, a second close would write d.py and d.ata again. Two choices are left,
and the second volume follows from the first.

1. After the first close, one of three:
  - Stop, so the session ends on the instruction line. This frees the most.

gc: stop and decode the volume into [d.py](http://d.py) and d.ata . our job is to read one volume. anything else was never specified.

Ruled 2026-11-03: after the first volume closes, c.py takes it apart, writes
d.py and d.ata, prints the instruction and stops. One volume is the job.

- Read on, but split only the first volume. This is a guard of a few
bytes.
- Leave the loop as it is. This costs no bytes, and a later close
overwrites the pair.

1. The hash line:
  - Keep it, printed once after the envelope's check, for a finder who holds
   the hash on paper. The Plate is owed the release volume's hash and
   carries none yet.
  - Drop it, which frees its format string.

gc: keep it for now. a micro-optimisation if we need it later.

Ruled 2026-11-03: the hash line stays.

The machinery that tells volumes apart stays. The unit tests close two
volumes in one session.

gc: no, why? expect only one volume from the operator.

Ruled 2026-11-03: one volume is expected; the two-volume test goes; the
first metadata word seen fixes the volume and tiles of another word are
dropped and counted, the pooling of several volumes going with them.
The consequence, accepted by the owner: today c.py pools tiles into as many volumes
as their metadata words name, so that pages of two volumes fed together both
close. With one volume expected, the first metadata word seen can fix the
volume and tiles with another word can be dropped and counted, which frees
the pooling of several volumes. The risk is a wrong page fed first, which
locks the session to the wrong volume until it is restarted.

Price: a few bytes to a few dozen, to be measured.
Risks: a finder who feeds the pages in the wrong session, or a wrong page
first, starts again.
Order: with 5.4.
Status: decided by the rulings.

### 5.7 The chain's orders for c.py (item 5, chain side)

b.py's call of the decoder gains c.py's own orders, spelled out. That is 14
to 20 characters of the data sheet before coding.

The order of work:

1. c.py's orders, by the backward elimination on c.py, with the chain build's
  b.py held fixed as the primer. Each candidate is one primed encode of
   about 4 to 9 seconds, some 500 candidates in all, about 8 minutes on eight
   cores. The record's "hours" counted a fixed-point pack per candidate,
   which the fixed primer leaves out.
2. a.py and the data sheet optimised together for typing, with the chain's
  choice of a.py's orders answering for the typing only.
3. The page gate checked once on c.py at its fixed orders.

The generator splits its one set of orders in two: the chain's, at which the
primer is built and checked, and c.py's own, at which it scores its renames
from now on.

Proposed: one elimination tool for both stages. It lives with stage 4 now,
so the owner says where.

Measured 2026-11-03, on the owner's question whether a better search is
affordable: the encoder lab's C scorer, which mirrors the decoder's model
and reports ideal bits, prices c.py under b.py in 0.05 seconds at six
orders and 0.5 seconds at thirty-two, against 3.8 seconds for the exact
encoder, and lands within one byte of the exact sizes on every tuple tried
(10,132.7 for 10,133; 10,129.1 for 10,130; 3,907.0 for 3,908). So an
exhaustive search over every ascending subset of a pool is affordable: with
orders 0 to 3 fixed and the pool 4 to 20, 131,072 tuples, about forty
minutes on eight cores, the best few re-priced exactly. The greedy walk and
its plateaus can then be retired. The scorer takes at most thirty-two
orders.

Measured 2026-11-03, the searches run. A new scorer was written for it,
exact for keys up to 64 bytes (the lab's fell silent above 16) and fifty to
a hundred and thirty times faster than the lab's, about a millisecond per
tuple on c.py; a checker reproduced its bits against the lab's to one part
in ten trillion below order 16 and against the exact encoder within a byte
above it. The useful pool was read from each text as the orders whose
context repeats at one position in two hundred or more: 0 to 24 for the
data sheet, 0 to 23 for c.py, 0 to 38 for d.py, which is far more
repetitive. The results, orders 0 to 3 fixed, the best twenty re-priced
exactly:

1. The data sheet under a.py: every subset of 4 to 24 scored, 2,097,152
   tuples in 79 seconds. The optimum 0, 1, 2, 3, 4, 6, 17, 22 at 1,459
   bytes, one byte under today's chain tuple and the same 2,335 glyphs:
   the chain's tuple is already optimal in the typed cost.
2. c.py under b.py: every subset of 4 to 23 scored, 1,048,576 tuples in
   265 seconds. The optimum 0, 1, 2, 3, 5, 7, 15, 21, 23 at 10,121 bytes,
   twelve under today's 10,133, three tuples tied; dropping any of the
   orders 0 to 3 there costs 160 to 717 bytes. Spelling it in b.py's call
   would cost 23 raw characters of the data sheet, about 14 glyphs.
3. d.py cold: every subset of 4 to 20, then the orders 21 to 38 added one
   at a time and the low part re-searched with the winner held: the
   optimum 0, 1, 2, 3, 5, 8, 12, 16, 35 at 3,904 bytes, four under the
   header's 3,908; the greedy walk had missed 0, 1, 2, 3, 5, 8, 12, 16 at
   3,905.

The optima for the data sheet and c.py are proven within their pools; for
d.py only the low part is exhaustive. The tools live in the compressor's
folder, bootstrap/typed, beside the exact encoder, moved there from the
encoder lab the same day so that every stage imports them from one place;
the results and logs of this run are under bootstrap/build/stage3-revamp/orders.

Price: the elimination's end point on the pages. The typed characters come
from 5.1's chain build.

Risks:

1. The renames are scored at orders that the renames then move. The plan
  counts this coupling at a few bytes, settled in one round.
2. If 5.8 changes c.py's text a lot, the fixed orders may no longer be the
  best (question 4).

Ruled 2026-11-03: the orders are optimised at every stage, c.py's for size, the data sheet's for typing.
The owner, 2026-11-03: after 5.7 the chain is in a healthy state again, and
the order of space left for 5.8 is known.
Order: after 5.6.
Status: decided by the ruling. The one tool is proposed.

### 5.8 The free-form resolution (item 6)

Out:

1. From the main loop, the prompt's second field, the dpi.
2. From section 7, the scan, the pitch declared from the dpi.
3. From section 9, the reader, the second search at 600, 1,200 and 2,400 dpi
  with its line.
4. The dpi sentences of the docstring.

In: a trial pitch taken from the image by one of the three methods below,
handed to today's lattice lock. The lock already fits the affine lattice,
which is the simple jacobian, refits it ring by ring, and locks from a trial
pitch within about 4 %. The new code only has to land within that. The
lattice is sought from nine start points spread over the image, and the
first tile in nine blocks around each lattice found. So a part of a page may
read already, though this is unmeasured.

The method is open:

1. A ladder of trial pitches from 3 to 12 pixels a cell, which is 600 to
  2,400 dpi for this row, spaced so that today's three trials per pitch
   close the gaps. No estimator and few bytes. On a failing page, each rung
   runs the lattice search at nine points and the full first-tile search for
   every lattice found, so its time there is to be measured. Not in the
   record.
2. A pitch vote in pure Python. The record's estimator cost 250 bytes and
  misread the clean simulated scan. A sturdier form takes the gradient
   first, as holo3 does, because the printed field's spectrum has a null at
   the cell rate.
3. holo3's survey in miniature: gradient, spectrum, peak, then the largest
  pitch that the other peaks divide. holo3 does it with numpy, and in pure
   Python it is the most expensive of the three.

The pose beyond one affine lattice, from the owner's question of
2026-11-03 (not a ruling; whatever makes sense): recalibrate from tile to
tile, incrementally, when the old lock breaks. What exists for it: the
placement already measures each placed tile's residual against the lattice,
and the lattice fit from points exists as a function; today the residual
serves that tile only and the fit is global. The incremental form keeps a
local lattice fitted from the placed neighbours within a few tiles and
predicts a failing tile from it, so the lattice becomes piecewise affine and
follows perspective and paper warp without a homography; where no
neighbours are placed it falls back to the global lattice. The seed of the
first lock stays the question of the three methods above. Experiments on
all of it ordered 2026-11-03, "full hog".

What is taken into the experiments' second round and what is held (2026-11-04):

1. Taken: the price of a method is the change in the chain's compressed
   output, not its source length; the first round estimates by source size,
   the chosen method is priced through the generator when it is built.
2. Taken: four percent is an observed capture range, not a guarantee; the
   repair record has failures near four to five percent, one a lock to the
   wrong pitch on one axis. So acquisition is measured, not estimation
   error alone: the time to the first valid address, to the first
   certified tile, the certified yield, the closure; and the capture range
   is mapped on fractional pitches, fractional translations, ladder
   midpoints and angles at the limits.
3. Taken: a ladder spaced eight percent apart needs about nineteen rungs
   between three and twelve pixels and must replace today's three trials
   a pitch, not sit under them.
4. Taken: today's reader commits to a lattice once three tiles carry valid
   addresses and meets the CRC only while decoding; letting the CRC choose
   the rung is a control-flow change, to be priced.
5. Taken, a fourth seed method: the signed-gradient trough. Adjacent cells
   being independent, the signed differences at the two boundaries of a
   cell are anti-correlated, so the signed gradient's autocorrelation has a
   trough at one cell; no harmonic machinery. Read-only
   check on the four simulated scans: the magnitude autocorrelation with
   six peaks fitted within 0.108 percent of the pitch, the signed trough
   with parabolic refinement within 1.56 percent; numpy, one pitch only,
   not a qualification.
6. Taken: fractional precision matters at three pixels a cell, where four
   percent is an eighth of a pixel, so the peak is fitted across several
   multiples.
7. Taken: the existing phase score as a coarse ranker of pitch hypotheses
   before the ring walk, its compressed cost possibly small since the
   machinery exists; raw scores across apertures are not comparable as they
   stand. A fifth idea, folding edge strength into phase bins per period,
   is held behind the others: a long trace makes its response too narrow
   for an eight-percent ladder and the subharmonics remain.
8. Taken: the refusal cases, a blank page, a page of text, damage, a
   doubled pitch; the record has a scan taking 243 seconds instead of 40
   when tried first at twice its pitch. And a footprint rule for crops: the
   first address search needs half of a window of 192 cells a side on the
   image. 300 dpi stays a control, not a target.
9. Taken, for the local lattice: the corrected step vectors must reach the
   payload sampling as well as the tile's predicted centre, or the
   distortion within the tile stays; a row across rotated cells measures a
   projected spacing, 1.5 percent off at ten degrees, which eats capture
   margin before any estimator runs.
   Done in the first round's prototype: each tile is decoded with the
   lattice that placed it, so the local vectors reach the sampling.
10. Held: that a homography costs far more compressed code than the local
    affine fit is this document's claim, unmeasured; the second round
    prices neither yet.

Measured 2026-11-03 and 04, the first round of the experiments ("full hog").
The harness is the lab's dpi folder, the records the build tree's dpi
folder; the second round runs on the same material.

The material is 123 images of the stage-4 pages. 89 follow the brief:
renders from 300 to 2,400 dpi, scaled, rotated, cropped, blurred, keystone,
warp and the four simulated scans. The other 34 are renders averaged over
each pixel's area instead of ghostscript's replicated pixels, plus sweeps of
blur, crop and angle. Beside these, a further set of stronger keystones (12
to 24 %, and 4 and 8 % on both axes) and warps (one period of 4 to 16 cells,
4 and 8 periods) was made for the incremental lattice and read only by the
two lattice readers. Every read ran c.py's readable source behind b.py's
definitions, seeded with the true pitch or with an estimate, and kept
today's dpi retry unless said otherwise.

The pitch from the edges: the autocorrelation of neighbouring pixels'
absolute differences over 16 rows and 16 columns, taking its smallest strong
peak whose multiples also peak. The rule was revised twice on this material,
then summed over rows and columns instead of the brief's median of the two;
three other rules were tried and dropped. Beside it ran holo3's survey in
miniature, with numpy. Images within 4 % of the truth:

| class                     | images | edge estimate | survey |
|---------------------------|--------|---------------|--------|
| plain                     | 9      | 7             | 5      |
| scaled                    | 12     | 12            | 12     |
| rotated                   | 18     | 14            | 18     |
| cropped                   | 24     | 24            | 24     |
| blurred                   | 6      | 5             | 6      |
| keystone                  | 10     | 10            | 10     |
| warp                      | 6      | 6             | 6      |
| simulated scans           | 4      | 4             | 4      |
| the brief's 89            | 89     | 82            | 85     |
| area-averaged             | 10     | 7             | 6      |
| blur sweep                | 8      | 2             | 8      |
| crop sweep                | 10     | 10            | 10     |
| angle sweep               | 6      | 2             | 6      |
| all 123                   | 123    | 103           | 115    |

Where the edge estimate hits, it is close: crops down to 10 mm within 0.01
%, keystone 8 % at -1.15 %, the simulated scans at +0.07 %. It misses in
four places. At 2.25 pixels a cell or less it reports two or four cells,
once +1,721 %, and it has no way to say it is unsure. On ghostscript's 500
dpi render, cells of 2 and 3 pixels alternate and an exact 5-pixel period
wins. Blur of 0.37 of the pitch at 600 dpi, or 0.47 at 1,200, sinks the
first peak. A row at an angle sees the pitch divided by the cosine: +1.57 %
at 10 degrees, +3.5 % at 15, +6.5 % at 20. The survey fails elsewhere. It
gives two cells on ghostscript's 500 and 900 dpi renders, nothing at plain
300 and 400 dpi or on area-averaged 400, and four cells on area-averaged 450
(+299.9 %). The survey also reads the angle, to 0.01 degree; the edge
estimate reads none. The edge estimate takes 0.068 s in pure Python and the
survey 0.14 s with numpy. Written in c.py's style, the edge estimate is 927
to 941 characters.

The ladder: 22 trial pitches from 2.5 to 12.6 pixels, 8 % apart, each run to
its first lattice and one tile. Some rung certifies a tile on 80 of the
brief's 89 and on 101 of 123, usually two neighbouring rungs, with the
lattice within 0.484 % of the truth. It misses pitches under 2.4 pixels,
rotations from 15 degrees, the strongest blur and the 10 and 15 mm crops. Of
the 2,516 failing rungs, 2,245 found a false lattice at a sub-harmonic or a
multiple, and all 190 address matches on the ladder certified. Rungs below
the ladder, from 2.3 down to 1.35 pixels, reach plain 400 dpi and area-
averaged 450 dpi (a first tile in 15 s and 3 s). They do not reach area-
averaged 300, where the lock lands at 1.531 and 1.463 pixels and finds no
first tile. One address match there, on ghostscript's 300 dpi render at 1.46
pixels, did not certify. The full flow, every lattice through placement, ran
on only eight images. Seconds to the first tile. These runs were not shared
with the prototype's runs, but the low-rung and full-flow runs overlapped
each other:

| page                     | one tile a rung | the reader's own flow, to placement |
|--------------------------|-----------------|-------------------------------------|
| 600 dpi                  | 15 to 97        | 322                                 |
| 1,200 dpi                | 173 to 272      | 978                                 |
| 1,200 dpi simulated scan | 232 to 369      | 503                                 |
| 1,800 dpi                | 400             | not run                             |
| 2,400 dpi                | 315 to 542      | 1,605                               |
| 1,200 dpi, fails         | 546 to 667      | not run                             |
| 300 dpi, fails           | 110 to 119      | 2,727 to 2,738, over 500 lattices   |

The lock from the seed. From the true pitch the reader certifies tiles on 81
of the brief's 89 and on 102 of 123. From the edge estimate it succeeds on
99 of those 102 (80 of 81 in the brief), counting a success as 80 % or more
of the tiles the true seed certifies on the first page. It fails on the
replicated 500 dpi render and on the area-averaged 300 and 450 dpi. Four of
the 99 are blurred pages saved by the dpi retry, which this card removes, so
95 succeed without it. These runs shared the machine with the prototype's
runs and slowed them in turn by about 20 %, so their times are inflated, but
the counts are not.

The reader's own limits, true seed: 15 degrees (12.5 reads); blur of 0.47 of
the pitch; ghostscript's 300 dpi render (765 placed, none certified); the
area-averaged 400 dpi, unexplained; crops of 10 and 15 mm, because the first
tile needs half of its 192-cell block on the image; and crops of 20 mm,
which place 2 tiles where a page needs 3.

The decodes, true seed, payload 201,522 bytes with the record's SHA-256.
Page 1 alone closes on 16 conditions: plain 600, 900 and 1,200 dpi;
rotations of 2, 5 and 10 degrees either way; scale 0.95 and 1.05; blur of 1
pixel at 600 dpi; keystone 2 % at 1,200; a warp of one cell; both simulated
scans. Page 2 alone closes too, and so do area-averaged 300, 450 and 500 dpi
and plain 400 and 500. The 40 % white-out scans close from two pages (504
and 262, with 766 tiles needed). The volume does not close at 15 degrees (no
lattice), at keystone 4 % (419 of 766), at keystone 2 % at 600 dpi (732), or
from half and quarter crops, which certify every tile they hold but hold
only 408 and 204.

The incremental lattice is a copy of the reader that changes only the tile's
prediction. It fits an affine lattice over the placed tiles within three
tiles. It falls back to the global lattice when there are fewer than three
points, or when they lie on a line. Each tile is decoded with the lattice
that placed it. The table gives tiles certified with every placed tile
decoded (the reader stops at the close), at 600 / 1,200 dpi; warps and the
two-axis 4 % at 1,200 only:

| distortion                         | global lattice  | local lattice       |
|------------------------------------|-----------------|---------------------|
| keystone 1 %                       | 838 / 840       | 840 / 840           |
| keystone 2 %                       | 732 / 780       | 840 / 840           |
| keystone 4 %                       | 390 / 419       | 840 / 840           |
| keystone 8 %                       | 142 / 151       | 840 / 840           |
| keystone 12 %, 16 %                | 63, 30 / 61, 31 | 791, 767 / 812, 785 |
| keystone 2 % on both axes          | 640 / 661       | 840 / 840           |
| keystone 4 % on both axes          | 216             | 840                 |
| keystone 8 % on both axes          | 49 / 53         | 757 / 783           |
| warp, 1 period, 4, 8, 16 cells     | 791, 431, 408   | 840 each            |
| warp, 4 periods, 1 cell            | 797             | 840                 |
| warp, 4 periods, 2 cells           | 120             | 799                 |
| warp, 4 periods, 4 cells           | 96              | 96, both failing    |
| warp, 8 periods, 2 cells           | 277             | 151                 |

The local lattice closes from page 1 on every keystone up to 16 %, except 8
% on both axes at 600 dpi. The global lattice fails at the corners first. By
thirds of the page, it keeps the centre (70 to 96 of its 96 tiles) in every
case. At 2 % at 600 dpi it keeps 344 of 376 edge tiles and 292 of 368 corner
tiles; at 4 % it keeps 62 and 81 corner tiles; at 8 % it keeps none. On the
two-axis keystone it loses along a diagonal: 23 of 96 tiles in the top-left
third, and 15 to 26 of 88 in the bottom-right. In these cases the local
lattice certifies every region in full. With page 2 distorted the same way,
two pages save the global lattice at 4 % (419 + 351, 390 + 379) and on the
two-axis 2 % (661 + 106, 640 + 126). They do not save it from 8 % up (151 +
149, 142 + 138 at 8 %; 61 + 62 at 12 %; 53 + 52 at 8 % on both axes). The
local lattice closes all of these from page 1. On plain pages, the scans,
mild warps, rotations and crops, both lattices certify the same tile sets. A
fit within two tiles instead of three costs one character more. It does
better on the strong cases: 839 and 835 at 8 % on both axes, 813 and 822 at
16 %, 834 on 4 periods at 2 cells, and 133 against 96 on 4 periods at 4
cells. It does worse on 8 periods (139). The global counts shift by a few
tiles when the seed is rounded from 1,188.19 to 1,188.2 dpi (419 or 424 at 4
%).

What limits the lock: up to 16 % keystone and on one-period warps it holds
at the centre, and the limit is the walk's prediction. Beyond that, its
gates limit it. The angle search ends at 10 degrees (a copy searching to 20
locks 15 exactly). At 24 % the cells are 1.158 times longer one way than the
other, past the 6 % squareness gate, and 67 lattices place nothing in 1,045
s. On short warps the 2-degree right-angle gate refuses the centre. Past its
limits the lock accepts wrong lattices instead of refusing them. At 15
degrees it accepts lattices 1 to 3 degrees off (at -11.8 to -13.9 degrees),
and in 2,400 dpi trials it accepts two-cell aliases. A failing page then
costs 400 to 1,045 s: 645 s on 27 lattices at 15 degrees, 400 to 1,000 s for
each failure in the dpi retry, 466 to 542 s for each failure seeded by the
edge estimate. Nothing today refuses quickly a lattice that places no tile.

The costs, coded on c.py's 8,693 bytes, against the 1,915-byte spare. The
edge estimate is 427 bytes (22.3 %) at 0.068 s, or 412 bytes (21.5 %) at
0.105 s without the multiply import. The local lattice is 103 bytes (5.4 %).
Both were minified by hand, not through the generator. The minified edge
estimate gave the same answer as the readable one on all 123 images. The
minified local lattice ran and closed 8 % keystone. The ladder and a pure-
Python survey were not built.

What the experiments say. Seeded by the edge estimate and without the dpi
retry, the reader reads 95 of the 102 images it reads from the true pitch,
or 99 with the retry, for 0.07 s and 427 bytes. It misses at 2.5 pixels a
cell or less: ghostscript's 500 dpi render and the area-averaged 300 and 450
dpi. Without the retry it also misses on four blurred pages (blur from 0.37
of the pitch at 600 dpi, 0.47 at 1,200), where it reports two cells or more.
It gives no sign that it missed. The ladder certifies a tile at some rung on
101 of 123 without an estimator and never certifies a false lattice on its
rungs. That count is one certified tile, not a read: it includes the 20 mm
crops, which the reader refuses, and leaves out plain 400 dpi and the area-
averaged 300 and 450, which the reader reads from the true pitch. Its full
flow ran on only eight images, and there a 1,200 dpi page waits 3 to 16
minutes for its first tile. The survey's estimates are within 4 % on the
most images, 115 of 123, measured only in numpy; the reader was not seeded
with it. The reader's own limits bound every method alike. 300 dpi reads
when the render is area-averaged and the true pitch is given, and no seed
tested reaches it. The local lattice costs 103 bytes. It closes every one-
axis keystone up to 16 %, the two-axis keystones except 8 % at 600 dpi, and
every one-period warp. It loses on the 8-period warp and wins on the
4-period warp at 2 cells.

Not measured: phone frames, since no print of the stage-4 pages exists, and
any real print and scan; the signed-gradient trough; the reader seeded by
the survey; the capture range on fractional pitches, fractional
translations, ladder midpoints and angles at the limits; the reader's
existing phase score as a coarse ranker of pitches; the ladder's bytes, and
the CRC choosing the rung; whether a later lattice in the reader's order
certifies on rungs where the first did not; either price through the
generator; why area-averaged 400 dpi fails; choosing the local or global
prediction by the placement score; the fit within two tiles beyond the
strong cases; page 2 for the warps and for the two-axis 8 % at 600 dpi; the
wider angle search inside the reader; the refusal cases; seeded times on an
idle machine.

Measured 2026-11-04, the second round of the experiments.

New material: rotations of 11 to 20 degrees; blank, noisy, text and
photograph-like pages; pages with 70 and 90 % of their tiles whited out; 25
and 35 mm crops and fractional shifts; page 2 for the warps and the two-axis
8 % keystone. The machine was shared, so wall times, inflated by 20 % or
more, do not compare; times here are process times unless said. Even these
rose about 10 % at the heaviest load: smaller differences are costs only
when timed back to back.

The signed trough autocorrelates neighbouring pixels' signed differences
over the edge estimate's 16 rows and columns and takes the pitch at the
first deep minimum, refined by a parabola. Without the multiply import it
costs 341 coded bytes (17.8 % of the spare) and 0.13 s; the edge estimate in
that style 412 (21.5 %) and 0.105 s wall in the first round, with the import
427 and 0.07 s. The 341 include a check on multiples that never fired; a
form without it is not priced. Within 4 % of the truth, where the two
differ:

| class                     | images | edge estimate | signed trough |
|---------------------------|--------|---------------|---------------|
| plain                     | 9      | 7             | 9             |
| scaled                    | 12     | 12            | 11            |
| rotated                   | 18     | 14            | 15            |
| blurred                   | 6      | 5             | 3             |
| area-averaged             | 10     | 7             | 8             |
| blur sweep                | 8      | 2             | 0             |
| angle sweep               | 6      | 2             | 4             |
| the brief's 89            | 89     | 82            | 82            |
| all 123                   | 123    | 103           | 104           |

It reaches the small pitches the edge estimate misses and rotations to 25
degrees, 30 at 600 dpi, but is less precise: a median error of 0.02 %
against 0.002 %, off whole pixels 1.5 to 2.5 %, up to 3.9 % on hits. Blur
pushes it outward, +14 to +51 % from 0.33 of the pitch, so all 11 such pages
miss; the edge estimate survives 0.33.

Telling a miss. No cut on either confidence, the depth of the trough or peak
against the spread of the rest, separates hits from misses. The trough's
best lets 3 misses through, two area-averaged renders and a page scaled by
0.90, and refuses 5 hits; the edge estimate's lets 14 through and refuses 2.
Letting no miss through refuses 55 of the trough's 104 hits, 62 of the edge
estimate's 103.

The phase ranker scores the reader's phase before the ring walk at each of
the 22 rungs, on the 118 images with a rung within 4 %. Raw, the score grows
with the box: the nearest rung is first on 1, the top 0.77 to 4.0 times the
truth. Per sample, it is first on 43, a third or half of the pitch winning.
Phase's own contrast from the first of its 27 sweeps puts it first on 101,
failing on blur from 0.37 of the pitch and rotations from 15 degrees. All 27
sweeps cost 788 s for 22 rungs on one 1,200 dpi page, more than the ladder's
187 s wall there to a certified tile; the first sweep alone, about 29 s for
all 22, is derived as a 27th of that, not timed. In that order the first
round's ladder certifies at the first rung on 94 of 101, 818 s against
15,606 s ascending, both wall, the ranking left out.

The capture range. Seeded off the truth, the lock certifies a first tile, in
2.6 to 5.2 s, within about 5 % either side on seven images: from -3.5 to
+5 % on a page scaled by 1.03 to -6.5 to +8 % on the clean simulated scan.
Outside, it mostly locks a false lattice near the trial pitch, none of the
81 matching an address. On two pages a full read keeps its whole yield from
-6 to +6 %, at -6 % on one through a second lattice. Fractional shifts
change nothing. The ladder's midpoints certify on 80 of the brief's 89, and
on all 70 where both neighbouring rungs do: 8 % leaves no gap.

The refusal cases. On the blank, noisy, text and photograph pages the reader
placed nothing and matched no address. Both estimates give no pitch on blank
pages but confident wrong ones on noise, text and the photograph, one inside
the reader's usual range; blank and text pages were seeded at the old 1,200
dpi default. Giving up takes 33 to 191 s without the dpi retry, 92 to 670 s
with it. A doubled or halved seed fails without the retry in 98 to 184 s;
with it, it closes in 135 to 220 s, against 34 to 38 s from the true seed.
The ladder's only evidence is the plain pages' rungs at twice and half the
pitch, which matched no address. The whited-out pages certify every tile
kept on page 1 and close with page 2.

The footprint. Every crop places the whole tiles on it except at 20 mm,
whose two fall under the three-tile floor; below 17.24 mm the first tile
lacks half its 192-cell block. A floor of one reads the 20 mm crops' two
tiles, too few to tell the volume, in under 4 s, where the first round gave
up after 414 to 449 s wall; it changes nothing on four whole pages and saves
2 coded bytes.

A failing read spends 63 to 68 % in the ring walk of lattices passing the
gate, 8 to 11 % in the first-tile search. The quick refusal ends a dpi pass
once two lattices have placed nothing, and a page's decoding once 16 tiles
are tried and fewer than 16 certified; 15 coded bytes (0.78 %). Re-run in
the readable source, retry kept, the 15-degree rotation fails in 83 s
instead of 368, the 24 % keystone in 74 instead of 639, ghostscript's 300
dpi render, decoding tiles that all fail, in 38 instead of 834. The 21 pages
that fail from the true seed fail the same in 13 to 83 s, against wall times
only; ten passing pages read the same. On the 300 dpi render the rule stops
before the third lattice, which held the only address match, so a later
first match would be lost.

The wider angle search, 20 degrees either way instead of 10, costs no byte.
The reader as it stands fails from 13 degrees after about 470 s; the wider
search closes 11 to 20 degrees in 36 s and fails at 25. Its coarse search,
timed in back-to-back reads, grows from about 1 s to 2 to 2.7 s, about 3 %
of a read, and doubles on failing reads.

The local lattice. Tiles placed by the global lattice are sampled with it,
as the code confirms. The guard predicts each tile from both and keeps the
higher placement score, the global on a tie. Tiles certified, all placed
tiles decoded, 1,200 dpi unless said; the number is the fit's radius in
tiles, c where page 1 closes:

| distortion                  | global | local 3 | local 2 | guard 3 | guard 2 |
|-----------------------------|--------|---------|---------|---------|---------|
| warp, 8 periods, 2 cells    | 277    | 151     | 139     | 358     | 443     |
| warp, 4 periods, 4 cells    | 96     | 96      | 133     | 96      | 293     |
| warp, 4 periods, 2 cells    | 120    | 799 c   | 834 c   | 820 c   | 834 c   |
| keystone 8 % on both, 600   | 49     | 757     | 839 c   | 764     | 831 c   |
| keystone 16 %               | 31     | 785 c   | 822 c   | 777 c   | 818 c   |
| keystone 24 %               | 0      | 0       | 0       | 0       | 0       |

Process times on the first five rows: global 54 to 283 s, local 3 56 to 208,
local 2 47 to 164, guard 3 60 to 307, guard 2 57 to 331; the 24 % keystone,
595 to 657 s for all five, fails in the lock. On a plain page, the clean
simulated scan and a 10-degree rotation all five read the same, the guard's
43 s against 39 at another load. Radius 2 costs radius 3's 103 coded bytes
(5.4 %), the guard 205 (10.7 %). With page 2 the global lattice closes the
one-period warps that the local closes from page 1, the local closes the
two-axis keystone, and the 8-period warp closes for neither.

What the second round says. The edge estimate lands within 4 % on 103 of
123, for 412 bytes (21.5 %) at 0.105 s or 427 at 0.07 s, missing small
pitches and rotations past 15 degrees. The signed trough lands on 104 for
341 bytes (17.8 %) at 0.13 s, reaching those but losing blur and precision.
The survey landed on 115 in the first round and holds to 20 degrees, numpy
only, bytes unbuilt. None tells its misses by a confidence; on the refusal
pages the edge estimate and the survey give confident wrong pitches. The
ladder needs no estimator: a rung certifies on 101 of 123, the midpoints on
80 of the brief's 89, no false lattice certified, no gap; its price is 187 s
wall to a first tile at 1,200 dpi, bytes unbuilt. The phase ranker's
first-sweep contrast, nearest rung first on 101 of 118, would make that one
rung on most pages for about 29 s, derived from one page, bytes unbuilt.
Refusal is the reader's: no refusal page gave an address. The quick refusal,
15 bytes, cut the 21 failing true-seed reads to 13 to 83 s; on the refusal
pages it is unmeasured, and they give up as it stands in 33 to 191 s without
the retry. The wider angle search reads to 20 degrees for no byte and about
3 %; the floor of one reads 20 mm crops for -2. Of the local lattice, radius
2 costs radius 3's 103 bytes, closes three of six distortions from page 1
against two, as many as the guard, often fastest; the guard costs twice as
much and wins only where nothing closes.

Not measured: on the refusal pages, the trough, the ranker, the ladder, the
local lattice, the quick refusal, the wider search and the floor of one; the
seed when no estimate is given; reads seeded by the trough or the survey;
the trough without its dead check; the first-sweep ranker's bytes and time
beyond one derived page; the ladder's bytes; the minified quick refusal and
wider search as programs (priced, parsed, not run); the quick refusal
without the dpi retry, and what it then bounds, a seed or a rung, and with
the ladder, the wider search, edge-estimate seeds or a bad tile among the
first 16; 21 to 24 degrees; a second coarse search with a 1-pixel box, which
alone closes the area-averaged 400 dpi page (31 s); the guard on page 2;
prices through the generator; the failing pages' process time as they stand;
an idle machine; real prints, scans and phone frames.

The scripts are in the lab's dpi/round2 folder, the records in the build
tree's.

Measured 2026-11-04, the real scans of the stand-in prints.

The material is twenty flatbed scans of printed stage-4 pages of the row the
reader reads today, 8-bit grey, each matching its recorded SHA-256. Print a
is the candidate print of 23 October, page 03 scaled to fit at 96.3 %,
scanned at 600 and 1,200 dpi, 2.889 and 5.778 pixels a cell. Print b is the
same page reprinted at 100 % from Preview, scanned at 300, 600 and 1,200
dpi, 1.5, 3 and 6 pixels a cell. Print c is the same page sent raw from its
PostScript at 100 %, scanned at the same three. Print d is the candidate
print of record of 26 October, the twelve pages of that day's volume of
1,648,660 bytes, scanned at 600 dpi. None of them carries today's stage-4
record, so no read here can reach its hash. The harness is the lab's
dpi/real folder, which imports the earlier harness unchanged; the records,
the logs and the full tables are in the build tree's dpi/real folder. Not
every scan met every variant: the seeds, the ranker and three of the four
reads ran on all twenty, the read without a dpi on seventeen, the ladder on
seven, the refusal and angle variants on five, the incremental lattice on
eighteen and the volume on print d's first eight pages. The baselines are
the readers of those days on these very scans. On 23 October the repaired
c.py placed and certified 840 tiles on all six 600 and 1,200 dpi scans of
prints a, b and c at their own dpi, in 38.7 to 47.0 s wall, and took 68.5
and 243.0 s when given the wrong dpi. On 26 October c.py read print d in
order into one volume and certified 832, 840, 806, 774, 802, 829, 840 and
541 tiles, the last cut short by the close. No c.py had been given a 300 dpi
scan of a printed page. Each read below puts one page into a fresh receiver
unless it says otherwise, so no volume closes outside the volume runs. Times are process
times unless said, and process time ran up to 14 % under wall, at 600 dpi as
at 1,200.

The seeds. Within 4 % of the truth:

| scans      | images | edge estimate | signed trough | survey       |
|------------|--------|---------------|---------------|--------------|
| 300 dpi    | 2      | 0, two cells  | 0, +40 %      | 0, no pitch  |
| 600 dpi    | 15     | 15            | 0             | 14           |
| 1,200 dpi  | 3      | 3             | 0             | 3            |
| all 20     | 20     | 18            | 0             | 17           |

The edge estimate lands within 0.25 % on every scan at 600 and 1,200 dpi, in
0.065 to 0.078 s; its compact and hand-minified forms give the same pitch to
the last digit on all twenty. On both 300 dpi scans it reports 2.998 and
2.997 pixels, two cells, as on the renders at 2.25 pixels or less. The
signed trough, its minified form alike, lands on none within 4 %, and within
8 % on one, print b at 1,200 dpi at +6.8 %. It reads 6.8 to 14.5 % high on
every 600 and 1,200 dpi scan, with confidences of 2.35 to 3.96, and 2.10
pixels, +40 %, on the 300 dpi scans, there with its highest confidence, 7.1.
On the renders it had landed on 104 of 123. The survey lands on 17. It
misses print b at 600 dpi at -7.5 %, where it saw two strong peaks, 2.999
pixels at a contrast of 155.3 and 2.776 at 78.5, and took the weaker; the
reader's 1.04 trial factor would put a candidate at 2.887 pixels, -3.8 %,
but no read was seeded by the survey. It gives no pitch at 300 dpi, below
its 2.5-pixel floor. The trough and the survey each take 0.15 to 0.18 s. For
item 6 this leaves the edge estimate and the survey; the trough at 341 bytes
misses every real scan by 4 %.

The ladder ran, as in the first round, 22 trial pitches from 2.5 pixels, 8 %
apart, each to its first lattice and one tile, on seven scans: prints a and
b at 600 and 1,200 dpi, page 1 of print d, and both 300 dpi scans. On each
of the five readable ones exactly one rung certifies, the rung nearest the
truth: 2.916 pixels at 600 dpi and 5.829 at 1,200, the lattice within 0.03
to 0.68 % of the truth, no word error. Its neighbours give no address. Where
they lock near the truth they are 1.5 to 3.4 % off: the rung above on print
b at 600 dpi at +1.5 % and at 1,200 at +1.9 %, the rungs either side on
print d at -3.4 and +2.4 %; on print a they lock 6 to 14 % off. On the
renders two neighbouring rungs usually certified. None of the 119 false
lattices on the seven scans gave an address. On the 300 dpi scans every rung
locks a lattice near its own trial pitch, the third rung at 2.917 and 2.880
pixels, near two cells, and none gives an address; the ladder starts above
1.5 pixels and finds nothing there. Seconds to the first certified tile,
wall, climbing from the bottom: 35.6, 88.1 and 61.6 at 600 dpi on prints a,
b and d; 320.5 and 369.9 at 1,200 dpi on prints a and b. Below the
certifying rung ten of print a's eleven rungs and all eleven of print b's
find no lattice, in 25.6 to 37.8 s each; print a's eleventh, at 5.397
pixels, locks a lattice at -6.2 % in 7.6 s and gives no address. A whole
read at the scan's dpi takes 41 to 58 s wall on the same scans. The whole
ladder took 228.6 to 676.3 s of process time on the readable five, 120.9 and
148.9 s on the 300 dpi scans. For item 6: the ladder at 0 bytes finds every
readable page it ran on and no false lattice passes for a page, but climbing
from the bottom to the rung takes 5.5 and 7.2 times a whole read at 1,200
dpi; on real scans one rung certifies, not two, so the order in which the
rungs are tried decides its time; and from 2.5 pixels it cannot reach a 300
dpi scan, whatever the order.

The phase ranker, the numpy copy of the reader's phase score at each rung,
ran on all twenty in 6.9 to 9.1 s each. Raw, the nearest rung is never first
(rank 10 to 19), the top rung 1.6 to 3.7 times the truth. Per sample, the
nearest rung is first on 13 of the 18 scans with a rung within 4 % and in
the top three on 17; at 1,200 dpi print a puts a rung near half the pitch
first and the true one fourth. The first sweep's contrast puts it first on
11 and in the top three on all 18. Where contrast misses, its first is
always the rung above: 3.149 pixels, +5 %, on five pages of print d, and
6.295 pixels, +4.9 %, on prints b and c at 1,200 dpi: the rung that, where
the ladder ran, locked off the truth and gave no address. On the 300 dpi
scans per sample puts the two-cell rung first. Derived from the ladder's
rung times, not run: in contrast's order the ladder would certify at the
first rung tried on print a at 600 and 1,200 dpi, print b at 600 and print
d's page 1, at 3.3 to 4.9 s of rung, and at the second on print b at 1,200,
5.9 and 4.1 s, against 35.6 to 369.9 s climbing, plus the ranking. The
ranker's time inside c.py is not measured; the second round derived the
reader's own first sweep at about 29 s for 22 rungs on a 1,200 dpi page. For
item 6, the ranker-ordered ladder: on these scans contrast's order holds the
certifying rung within its first two tries wherever the ladder ran, and the
rung it wrongly puts first fails without an address, so a miss costs one
rung, not a false page.

The reads as the reader stands and seeded. Each scan was read by c.py's
readable source four ways: at the scan's dpi with the dpi retry, as on 23
October; seeded by the edge estimate and by the trough, at 200 times the
seed, the retry removed; and with no dpi given, the 1,200 default first, on
the seventeen scans not at 1,200 dpi.

| read                                   | scans | placed a page | 840 placed | 840 certified | tiles certified | process s |
|----------------------------------------|-------|---------------|------------|---------------|-----------------|-----------|
| scan's dpi, with the retry             | 20    | 19            | 15         | 9             | 15,575          | 1,863.6   |
| seeded by the edge estimate, no retry  | 20    | 18            | 17         | 7             | 14,840          | 1,347.6   |
| seeded by the trough, no retry         | 20    | 5             | 5          | 3             | 4,178           | 1,232.7   |
| no dpi, 1,200 first, with the retry    | 17    | 15            | 12         | 6             | 12,335          | 4,543.6   |

At the scan's dpi the reader reproduces both baselines. It places and
certifies 840 on all six 600 and 1,200 dpi scans of prints a, b and c, and
its placing lattices match 23 October's steps to the fourth decimal, print
b's to within one in the fourth: 2.8946 by 2.8884 and 5.7981 by 5.7759
pixels on print a, 3.0057 by 2.9990 and 6.0105 by 5.9977 on print b, 3.0007
by 3.0016 and 6.0011 by 6.0038 on print c. By wall, the clock of 23 October,
the reads take 39.7 to 58.1 s against 38.7 to 47.0: the 600 dpi reads 1.0 to
1.2 s slower, the 1,200 dpi reads 8.4 to 11.1 s slower on the shared
machine, where their process time ran 6.1 to 8.2 s under wall. On print d it
certifies 832, 840, 806, 774, 802 (839 placed), 829 and 840 on pages 1 to 7,
as on 26 October, and 818 of 839 on page 8, which the close had cut at 541;
pages 9 to 12, not needed then, give 840, 833, 771 (838 placed) and 830.
Print a, at 96.3 %, reads through the reader's trial factors: the candidate
at 2.88 pixels, the factor 0.96, places it, and it comes in turn 0; every
other page comes in turn 180.

Seeded by the edge estimate, without the retry, the reader reads all 18
scans at 600 and 1,200 dpi: 840 placed on 17, 14,840 tiles certified against
14,855 at the scan's dpi, in 1,065.6 s against 1,050.0. Per page of print d
the count differs by -22 to +15, the placing lattices differing in the
second or third decimal. It loses the one 300 dpi read: the two-cell seed
sends print c's 300 dpi scan to 599.4 dpi, where 18 lattices place nothing
in 137.5 s, against 720 certified at its own dpi. Print b's 300 dpi scan
fails from its two-cell seed in 144.5 s, against 578.1 s at its own dpi with
the retry.

Seeded by the trough, the reader reads 5 of 20: prints b and c at 1,200 dpi
and pages 2, 8 and 10 of print d, from seeds 6.8 to 9.8 % high, after 1, 6,
4, 3 and 4 lattices, at up to 2.3 times the process time. On every one of
them the lattice that placed came from the reader's trial factor 0.96, a
candidate 2.5 to 5.4 % above the truth: +2.49 and +3.77 % on prints b and c,
+5.04, +5.42 and +5.24 % on pages 2, 8 and 10. Every seed from 9.85 % up
failed, fifteen scans, each after 1 to 17 lattices near the seed placed
nothing, in 33.9 to 92.1 s; the first of them, page 4 at +9.85 %, put its
0.96 candidate at +5.46 %. In the second round the lock certified a first
tile from about 5 % either side of the truth and full reads kept their yield
from -6 to +6 %. The reach to 9.8 % here is that capture of about 5 % plus
the 4 % factor, not a wider capture on real scans, and the edge between 9.8
and 9.85 % falls between different pages.

Given no dpi, the reader tries 1,200 dpi first. On the fifteen scans at 600
dpi that pass finds 17 to 25 lattices and places nothing in 161.3 to 211.2 s
wall; the 600 pass then reads as at the scan's dpi, the same count on every
page, the whole read 2.8 to 6.2 times as long. On print d's page 3, 26
October's case, that is 161.3 and 80.1 s. Print b at 600 dpi took 251.7 s
wall, against 243.0 s on 23 October. On the 300 dpi scans the order 1,200,
600, 2,400 never tries 300: print c loses its 720 tiles and both fail, in
382.7 and 387.4 s.

At 300 dpi only the scan's own dpi reads, and only print c: 837 placed and
720 certified on the second of two lattices, 1.4995 by 1.5010 pixels, in
235.6 s; the first, from the factor 0.96, locked at 1.4506 by 1.4300 pixels
and 4.9 degrees and placed nothing. In the instrumented read 215.1 of its
233.2 s went to decoding. It is the first 300 dpi scan of a printed page
that a c.py reads. Print b's 300 dpi scan does not read: its first lattice,
from the true pitch, locks at 1.5065 by 1.4651 pixels, steps 2.8 % apart,
and gives no address, and its passes at 300, 600, 1,200 and 2,400 dpi find
23, 22, 25 and 26 lattices and no address, 578.1 s in all. Every read that
placed nothing ended in "no tile address found"; none in "no cell lattice
found", and none raised. For item 6: a seed within 0.25 % gives the reader
nothing the scan's dpi does not, a seed 10 % high loses the page, and the
trial factors widen a seed's reach by about 4 %. Given no dpi, the reader as
it stands, trying 1,200, 600 and 2,400 dpi in turn, pays 161 to 211 s on
every 600 dpi scan and never reaches 300 dpi, where only print c reads, and
only from the hand-given dpi.

The refusal and angle variants, read with the instrumented harness at 200
times the true pitch, once each, the dpi retry kept. The quick refusal ends
a dpi pass once two lattices have placed nothing, and a page's decoding once
16 tiles are tried and fewer than 16 certified. That is the rule as coded;
the variant's label in the record says "with none certified" and the
harness's comment "all failed", and the two part as soon as one of the first
16 tiles fails and another certifies. On print b's 300 dpi scan it gives up
in 55.3 s instead of 575.2, over the same four dpi passes, 11 lattice
candidates instead of 108, nothing lost; the saving is the pass rule's. On
print c's 300 dpi scan the coded decoding rule fires: one of the first 16
tiles fails, decoding stops at 16 decoded and 15 certified, and 705 of the
720 tiles are lost, in 21.1 s instead of 233.2. That answers the second
round's open case of a bad tile among the first 16: the rule as coded drops
the page; the rule as labelled would not have fired there, and it was not
run. On print d's page 1 and print b at 600 dpi it changes nothing, 832 and
840, at +2.8 and +0.1 s. The wider angle search, 20 degrees either way,
finds the same single lattice at the same place on print d's page 1 and
print b at 1,200 dpi and changes no count. Its coarse search grows from 0.95
to 2.03 s and from 1.29 to 2.49 s. On print b that is all of the read's 1.2
s growth, the decode moving 0.02 s; on print d's page 1 the read grows 3.6
s, 1.1 of it the coarse search and 2.1 the decode's variation between
identical reads. Every placing lattice on these scans lies within -0.33 to
+0.17 degrees, so the wider search had nothing to find, and these reads say
nothing of its worth. For item 6 and the quick refusal: the pass rule saves
519.9 s on the one failing scan it ran on and costs nothing on the passing
ones; the decoding rule as coded costs the one readable 300 dpi scan its
page.

The incremental lattice, the fit within two tiles and the guard, ran on the
eighteen scans at 600 and 1,200 dpi beside the reader as it stands, at 200
times the true pitch, one page each; every read placed its page from its
first lattice.

| page of print d | 26 October | as it stands | seeded by the edge estimate | local lattice | guard |
|-----------------|------------|--------------|-----------------------------|---------------|-------|
| 1               | 832        | 832          | 830                         | 839           | 840   |
| 2               | 840        | 840          | 840                         | 840           | 840   |
| 3               | 806        | 806          | 813                         | 840           | 840   |
| 4               | 774        | 774          | 752                         | 840           | 840   |
| 5               | 802        | 802          | 797                         | 840           | 840   |
| 6               | 829        | 829          | 831                         | 840           | 840   |
| 7               | 840        | 840          | 839                         | 840           | 840   |
| 8               | 541, close | 818          | 822                         | 840           | 840   |
| 9               |            | 840          | 839                         | 840           | 840   |
| 10              |            | 833          | 818                         | 840           | 840   |
| 11              |            | 771          | 786                         | 837           | 839   |
| 12              |            | 830          | 833                         | 839           | 839   |

On print d the reader as it stands certifies 9,815 of the 10,080 tiles in
786.9 s; the local lattice 10,075 in 493.1 s, 840 on nine pages; the guard
10,078 in 528.5 s, 840 on ten. Fewer failing tiles cut the time: page 4 from
114.6 to 40.5 s, page 11 from 112.1 to 43.9. The reader's losses are spread
over the page: over print d it loses 21 of 1,152 centre tiles, 1.8 %, and
124 of 4,512 edge tiles and 120 of 4,416 corner tiles, 2.7 % each; on page 4
it loses 8 of 96 centre tiles, 38 of 376 edge tiles and 20 of 368 corner
tiles, and the local lattice keeps all of them. The placing lattices of
print d are stretched along one axis: on pages 4, 5, 8 and 11 the two steps
differ by 0.96 to 1.50 %, the longer up to 1.30 % over the truth, against
0.38 % or less on prints a, b and c; four of the five pages that lose most
are among them, page 3 at 0.54 % the fifth. A single global lattice fitted
to such a page is a candidate cause of the losses, one the local fit would
absorb; it was not tested. On prints a, b and c the reader certifies all
5,040; the local lattice loses three edge tiles, one on print b at 1,200 dpi
and two at 600, and the guard none, at 2.7 to 4.1 s more a read. The local
lattice places 837 of every page by its own prediction, the guard 390 to
741. Both place 840 on every page, 15,120 tiles over the eighteen against
the reader's 15,116. Over the eighteen, the reader as it stands, the local
lattice and the guard certify 14,855, 15,112 and 15,118 tiles in 1,043.3,
751.2 and 804.0 s. For the local lattice's card: on real prints the fit
within two tiles recovers 260 tiles of print d and 37 % of its reading time;
the guard adds six tiles over the eighteen scans for 52.8 s. For item 6 it
changes nothing: every read here began from the true pitch.

The volume. Print d's pages went in order through c.py's own main() into one
receiver at 600 dpi, as on 26 October, once with the reader as it stands and
once with the local lattice. As it stands it reproduces 26 October tile for
tile, 832, 840, 806, 774, 802, 829, 840, then 541 of 552 decoded on page 8,
where 6,264 symbols held of 6,260 needed close the volume: 1,648,660 bytes
with 26 October's SHA-256, 78d9a4b4...0168e. The local lattice holds 839,
1,679, 2,519, 3,359, 4,199, 5,039 and 5,879 after pages 1 to 7 and also
closes on page 8, after 382 tiles, holding 6,261: the same eight pages and
the same 1,648,660 bytes with the same SHA-256, the eight reads taking 325.7
s against 532.0.

The payload is the old archive layer's, its first bytes "R3A1". Today's c.py
reads the first byte, 0x52, as a count of 82 orders, takes the next 82 bytes
as the orders, values up to 254 with six zeros, reads a block length of
19,853 bytes and hands 158,824 bits to the inherited decoder. main() opens
d.py before the decoder runs. The decoder did not stop within the harness's
cap of 900 s, 862.6 and 861.3 s of process time, so d.py stands at 0 bytes
and no d.ata is written. For cards 5.4 to 5.6: on a volume of another format
the parser does not refuse, the zero-state stop did not come within the cap,
and the empty d.py is left behind. That the header misread is the cause is
inferred; the decoder's progress was not recorded.

What the real scans say. The edge estimate, 427 bytes, lands within 0.25 %
on all 18 scans at 600 and 1,200 dpi, and the reader seeded by it without
the retry reads all 18 as it does from the scan's dpi, 14,840 tiles against
14,855, in 1,065.6 s against 1,050.0. It reports two cells at 300 dpi and so
loses the one 300 dpi read there is, print c's 720 tiles, saying nothing.
The signed trough, 341 bytes, misses all twenty by 4 %, 6.8 to 14.5 % high
at 600 and 1,200 dpi and 40 % at 300, and the reader seeded by it reads 5,
each through the 0.96 factor. The survey lands on 17, numpy only. The
ladder, 0 bytes, certifies one rung, the nearest, on each of the five
readable scans it ran on, nothing at 300 dpi, and no false lattice gave an
address; climbing from the bottom it takes 35.6 to 88.1 s wall to that rung
at 600 dpi and 320.5 to 369.9 s at 1,200. On real scans its neighbouring
rungs do not certify, so each page has one rung, not two. Ordered by the
first sweep's contrast, which ranks the nearest rung first on 11 of 18 and
in the top three on all 18, the ladder would reach it in one or two rungs,
3.3 to 10.0 s, derived, plus the ranking, unmeasured in c.py. No seed and no
rung reaches 300 dpi; only the scan's dpi given by hand does, and only on
print c. Without a dpi, the 1,200 default costs 161 to 211 s on every 600
dpi scan. The quick refusal's pass rule cuts print b's failing 300 dpi read
from 575.2 to 55.3 s; its decoding rule as coded, fewer than 16 certified,
costs print c 705 of its 720 tiles, where the rule as labelled, none
certified, would not have fired. The wider angle search changes nothing on
the two real scans tried, whose lattices lie within half a degree, for about
a second of coarse search. The local lattice certifies the tiles the reader
loses on real prints, 10,075 against 9,815 on print d, in 493.1 s against
786.9, and closes the 26 October volume in the same eight pages, to the same
SHA-256, in 325.7 s of reading against 532.0. Today's parser, handed that
volume, does not refuse it and leaves an empty d.py.

Not measured: the ladder on print c at 600 and 1,200 dpi and on pages 2 to
12 of print d; rungs below 2.5 pixels on the real 300 dpi scans; the
ranker-ordered ladder as a run, and the ranker inside c.py; the reader
seeded by the survey; the reader seeded by the edge estimate with the retry
kept; the quick refusal without the dpi retry; the quick refusal on pages 2
to 12 of print d, whose bad tiles might fall among the first 16, on print b
at 1,200 dpi and on prints a and c at 600 and 1,200 dpi; a decoding rule
that ends only when none of the 16 certified; the wider angle search beyond
two scans, and on a scan turned past 10 degrees; the local lattice and the
guard seeded by the edge estimate rather than the true pitch, and at 300
dpi; the guard on the volume; whether the stretch of print d's lattices
causes its losses; print b at 1,200 dpi given 600, 23 October's 68.5 s case,
and the default on the 1,200 dpi scans; why print b's 300 dpi scan places
nothing where print c's reads; what the decoder does with the old payload
past 900 s; repeated reads, every cell here is one read; an idle machine;
other rows, other printers and a phone photo.

Built 2026-11-04.

The method as ruled, built first as a harness copy beside the lab, read on
the scans below, then landed in the readable source, generated and
converged. Two constants and six functions changed. The constants give the
rungs, 1.4 times 1.08 to the k pixels a cell for k below 29: 1.4 to 12.08
pixels, about 280 to 2,400 dpi for this row, 8 % apart. The scan takes no
dpi (Scan.__init__). The lattice search tries the one trial pitch the reader
sets, at the nine start points, without the three trial factors
(Scan.find_lattice). The lock's coarse angle sweep is a function of its own
(the new Scan.sweep), which the lock calls (Scan.track) and the ranker
shares. The reader of a scan (Receiver.read_scan) ranks the 29 rungs by the
contrast of that sweep at the page's centre, a rung whose sweep finds
nothing there ranking last, and tries them best first; a rung ends once two
of its lattices have placed nothing, the ladder at the first rung that
places, and the page's decoding once 16 tiles have been tried and none
certified. main asks for the file alone, with the prompt
"scan (PGM file; empty line ends): ". The dpi retry and its line, the
declared pitch and the dpi sentences of the docstring are gone. Both
settings of the ruling are in: the floor under 1.5 pixels, and the refusal
only when none of 16 certifies. The readable source went from 52,725 to
53,775 bytes.

The scan tests read the copy, behind the chain build's slice of b.py as b.py
writes c.py, on 25 images, three at a time, with no dpi given: the nine real
scans of the round above, print a at 600 and 1,200 dpi, print b at 300, 600
and 1,200, print c at 300 and 600, pages 1 and 5 of print d at 600; and 16
renders of the stage-4 pages from the first two rounds, ghostscript's at
300, 400, 600 and 1,200 dpi, area-averaged at 300 and 400, turned 10
degrees, scaled by 0.95 and 1.05, crops of a half, a quarter and 25 mm, two
blurs, and both simulated scans. Each is set beside the reader as it stands
given the true dpi: on the real scans the round above's read at the scan's
dpi, by process time; on the renders the first two rounds' reads from the
true pitch, mostly by wall time. A whole render closes its volume on one
page, so its decoding stops at 766 tiles. The real scans, placed and
certified, process seconds:

| real scan       | rungs tried | ladder    | s     | as it stands | s     |
|-----------------|-------------|-----------|-------|--------------|-------|
| a, 600 dpi      | 4           | 840 / 840 | 111.8 | 840 / 840    | 44.8  |
| a, 1,200 dpi    | 1           | 840 / 840 | 79.2  | 840 / 840    | 49.9  |
| b, 300 dpi      | 29          | 0 / 0     | 439.3 | 0 / 0        | 578.1 |
| b, 600 dpi      | 1           | 840 / 840 | 73.1  | 840 / 840    | 40.5  |
| b, 1,200 dpi    | 1           | 840 / 840 | 76.2  | 840 / 840    | 45.0  |
| c, 300 dpi      | 23          | 838 / 762 | 496.2 | 837 / 720    | 235.6 |
| c, 600 dpi      | 1           | 840 / 840 | 72.6  | 840 / 840    | 39.5  |
| d, page 1, 600  | 1           | 840 / 830 | 87.2  | 840 / 832    | 52.5  |
| d, page 5, 600  | 1           | 839 / 797 | 122.7 | 839 / 802    | 89.1  |

The ladder certifies on exactly the 21 images the reader as it stands
certifies on, and on 18 of them the counts are the same. Print d's pages 1
and 5 certify 830 and 797 against 832 and 802, from lattices of 3.0204 and
3.0215 pixels against 3.0196 and 3.0213; print c's 300 dpi scan certifies
762 against 720. Ghostscript's replicated 300 dpi render, where the reader
as it stands placed 765 tiles and certified none, places nothing. Print b's
300 dpi scan, the area-averaged 400 dpi render and the stronger blur read
for neither. The placing lattice lies within 0.17 % of the truth on every
image but print d's two pages, at +0.68 and +0.72 %, where the reader at the
declared dpi placed from lattices of 3.0196 and 3.0213 pixels, within 0.03 %
of the ladder's, not of the truth (3.0).

The ranker's first rung is the nearest on 17 of the 25, and on all 17 it
places at the first try. Elsewhere the nearest rung ranks second on
ghostscript's 300 dpi render, behind the rung at twice the pitch; fourth on
print a at 600 dpi, which places after three rungs and 35.2 s; seventh and
fourteenth on the two blurs, the lighter placing after six rungs and 79.8 s;
eighteenth on the area-averaged 300 dpi render, placing after 17 rungs and
171.1 s; twenty-first and twenty-third on the real 300 dpi scans, print c's
placing after 22 rungs and 258.0 s; and last on the area-averaged 400 dpi
render. The rungs were tried in the ranker's order on every image. A rung
ended on two lattices that placed nothing 137 times; the page's refusal on
16 tiles never fired.

Below 2.5 pixels the ranker's order is measured here for the first time, on
six images, and it does not hold. On the two real 300 dpi scans the rungs
below 2.5 pixels score 1.13 to 1.24, with no peak, under most of the rungs
above, which reach 1.48 and 1.50. On the replicated render the nearest rung
peaks at 2.20, but the rung at twice the pitch scores 3.91; the nearest
rung's two lattices lock at 1.5002 and 1.4998 pixels, within 0.03 degrees,
and place nothing. On the area-averaged 400 dpi render the nearest rung
scores lowest of all 29, 1.08. On print c's 300 dpi scan the nearest rung's
first lattice is false, 1.5209 pixels at -5.6 degrees, and its second,
1.5025 pixels at 0.23 degrees, places 838.

The time. The ranking costs 31.8 to 33.6 s of process time on every read,
0.92 to 1.86 s a rung, growing with the pitch. A whole page that places at
its first rung takes 67.3 to 79.2 s, renders and real scans at 400 to 1,200
dpi, and 87.2 and 122.7 s on print d's two pages; the seven readable real
scans at 600 and 1,200 dpi take 72.6 to 122.7 s against 39.5 to 89.1 s at
their declared dpi. Where the ranker misses, a read takes 111.8 s on print a
at 600 dpi, 152.8 s on the lighter blur, 239.2 s on the area-averaged 300
dpi render and 496.2 s on print c's 300 dpi scan. The four failing pages try
all 29 rungs and give up in 420.8 to 439.3 s, against 572.5 to 1,294.5 s for
the reader as it stands, mostly wall times there; 344 to 375 s of it goes to
the lock, and placing a false lattice costs about a second.

The price, through the generator. c.py is 20,802 bytes on 404 lines, sha256
0ca38dfd…, CRC-32 2444207536, from 20,992 bytes on 402; coded, 8,653 bytes
under the upper b.py and 8,650 under the lower, against 8,693 and 8,692: 40
and 42 bytes freed, the spare 1,955 and 1,958 from 1,915 and 1,916. What
goes, the dpi retry with its line, the three trial factors and the dpi
field, outweighs what comes, the ladder's line and the split sweep. The hand
price on the upper primer was 8,649 bytes with the constants inlined and
8,658 with them named; the generator lands 4 bytes above the first and 5
below the second.

The lanes. The provenance's revamp step counts 35 hunks, from 21: the scan's
constructor, lattice search and lock and the new sweep join the changed
functions, beside the reader of a scan and main, and the two new constants
are named apart, as the gone module statements are; with the docstrings,
those functions and the module statements dropped, the trees are
ast-identical, the anchor's 34 bindings of b or d respelled. The unit lanes
pass on both forms and both cases in 10.6 s, the stand-in reader taking the
file alone and the prompt asking for it alone. The end-to-end test gains the
free variant: page 1 at 600 dpi whole, page 2 at 1,200 dpi cut into its top
and bottom halves, and a centred quarter of page 1 at 1,200 dpi, rendered by
ghostscript from the stage-4 pages of record and cut row by row, the same to
the byte when cut from the lab's own renders; with them the clean simulated
scan of page 1; all fed in a shuffled order. With the new c.py, its wall
seconds:

| run                 | files read | c.py s | before | d.py s |
|---------------------|------------|--------|--------|--------|
| arch, upper slice   | 1 of 2     | 72.1   | 39.4   | 464.6  |
| arch40, lower slice | 2 of 2     | 140.3  | 76.0   | 458.9  |
| free, upper slice   | 2 of 5     | 104.4  | new    | 456.4  |

In every run d.py and d.ata come out byte-exact, nothing else is written,
nothing goes to stderr, and d.py restores the 134-file, 1,799,767-byte tree
byte for byte. The free run read the quarter first, 204 tiles placed and
certified, then page 1 at 600 dpi, 840 placed and 562 decoded, and closed
there; the halves of page 2 and the simulated scan were never read. On the
clean 1,200 dpi page c.py now finds its lattice at 39.8 s and closes at
70.8 s, against 38.2 s to the close before; the difference is the ranking.

The convergence, once, as card 5.9 ran it. The generator's first run, 622 s
on eight workers, gave a c.py other than the tree's, built that c.py's own
chain and got it back: no two-cycle. Run again, it gave c.py back byte for
byte in 308 s, the fixed point. The chain built for both cases: b.py
unchanged at 4,463 bytes, a.py 28 lines of 786 characters, the typed totals
3,258 and 3,259 unchanged, the R2 payload 8,653 and 8,650 bytes on two pages
of 204 and 129 chunks, 333 from 335, the grid verified; the chain's end to
end and its identity checks pass in both cases. The R2 pages of the chain
build are regenerated; the print's PDF is not rebuilt, and nothing is
printed. The size table across the forms did not run to its end: sizes_c.py
reads three inputs no longer in the build tree, the stand-in's primer, the
old loader and the record's minified form, and wrote no record.

Not measured: phone frames; a ranker that holds below 2.5 pixels, where the
six images above say this one does not; the ladder on print d's other pages,
on the refusal pages of the second round and on rotations past 10 degrees;
repeated reads, every row here being one read.

Open: the ranking's 33 s on every read, which nearly doubles a clean page's
read; the wider angle search, 20 degrees either way, which read 11 to 20
degrees on the renders for no byte and changed nothing on the two real scans
tried, not built; the local lattice, which the real scans favour, 15,112
tiles certified against 14,855 and 751 s against 1,043 over the 18 scans at
600 and 1,200 dpi, for 103 bytes, not built, the owner's call; the size
table; the shape pass, which re-opens the convergence; the print, on a go.

Built 2026-11-04, the estimate in front, the tile map and the progress
lines.

The owner's order of the day, given on the ladder's results: the edge
estimate names the rung and the ladder is walked outward from it, so the
ranking by the sweep goes; a map of the tiles after each capture; and a few
lines while a page is read, after the pitch and the lattice are found,
should a page still take a minute or more. Built as a harness copy in the
lab's estimate folder, checked, priced by hand and read on the ladder's 25
images, then landed in the readable source, generated and converged as card
5.9 ran it.

What changed. One function is new, Scan.estimate, the second round's edge
estimate in the reader's form, without an import: along 16 rows and 16
columns through the middle of the page, at most 1,500 pixels of each, the
absolute differences of neighbouring pixels, their autocorrelation summed
over the 32 lines to lag 50, and the smallest strong peak whose double and
triple are strong too, refined over its multiples to lag 48; None where the
lines show no edges. Its docstring says what it cannot do: under about 2.5
pixels a cell it names a multiple of the pitch, blur sinks it, and it has no
way to say it is unsure, so it only orders the ladder and a wrong estimate
costs rungs, not the page. A line's mean is divided by its length or one, so
a cut or tiny file raises nothing; on the six check pages it returns the
lab's value exactly. The reader of a scan (Receiver.read_scan) sorts the 29
rungs by their distance from the estimate as a ratio, p / e + e / p, nearest
first, so the walk alternates outward by itself; with no estimate it walks
from 3.0 pixels, the 600 dpi pitch, spelled in place. It prints 'NAME: pitch
estimate P px' or 'NAME: no pitch estimate', one 'NAME: trial pitch P px: no
tile placed' for each rung that ends without placing, and the lattice line
gains the lattice's pitch, the mean of its two steps, its angle in degrees,
by its sine and within 0.05 degrees over 10 either way, and the page's turn.
After the decoding, before the progress line is composed, it prints the tile
map: every page the volume holds tiles of and this one, two pages a block
side by side under a 'page N' header, 35 rows of 24 in the page's own frame,
'#' a tile the volume holds, 'o' one placed on this scan and not held, '.'
neither. The docstring says the map shows where tiles are missing and that
symbols held / needed stays the measure of what is owed, since the fountain
closes on any K tiles. Scan.sweep stays a method, only its docstring
changed: folded back into the lock it prices the same by hand, 9,255 bytes
either way, and it was to fold only if cheaper. No constant is added. The
final progress line and the close lines are unchanged, and no new line holds
both 'tiles placed' and ': page ', nor 'volume complete'. The readable
source went from 53,775 to 59,114 bytes, ten hunks, most of it docstring.
The checks on the copy and its hand-minified form passed in 11.6 s: the
estimate raises nothing on the cut and tiny pages where the lab's form
divides by zero, the walk's key orders as the larger ratio does but for
exact ties, the map's text is the sketch's own.

The scan tests read the copy on the ladder's 25 images, three at a time, no
dpi given, each set beside the ladder reader of the morning and the reader
at the declared dpi. Placed and certified are the ladder's on all 25. The
estimate costs 0.14 s of process time, 0.05 s on the 25 mm crop, where the
ranking cost 31.8 to 33.6 s. It lands within 0.2 % of the truth on 17 images
and within 1.5 % on the 10-degree rotation, and on all 18 its rung is the
nearest and places at the first try. The real scans, placed and certified,
process seconds:

| real scan       | estimate px | rungs | placed    | s     | ladder s | as it stands s |
|-----------------|-------------|-------|-----------|-------|----------|----------------|
| a, 600 dpi      | 2.885       | 1     | 840 / 840 | 47.4  | 111.8    | 44.8           |
| a, 1,200 dpi    | 5.770       | 1     | 840 / 840 | 48.8  | 79.2     | 49.9           |
| b, 300 dpi      | 2.998       | 29    | 0 / 0     | 405.3 | 439.3    | 578.1          |
| b, 600 dpi      | 3.000       | 1     | 840 / 840 | 42.1  | 73.1     | 40.5           |
| b, 1,200 dpi    | 6.003       | 1     | 840 / 840 | 45.0  | 76.2     | 45.0           |
| c, 300 dpi      | 2.997       | 18    | 838 / 762 | 467.6 | 496.2    | 235.6          |
| c, 600 dpi      | 3.001       | 1     | 840 / 840 | 41.2  | 72.6     | 39.5           |
| d, page 1, 600  | 3.007       | 1     | 840 / 830 | 56.9  | 87.2     | 52.5           |
| d, page 5, 600  | 3.007       | 1     | 839 / 797 | 98.0  | 122.7    | 89.1           |

A whole page that places at its first rung now takes 35.1 to 56.9 s, and
98.0 s on print d's page 5, against 67.3 to 87.2 and 122.7 s with the
ranking; the seven readable real scans at 600 and 1,200 dpi take 41.2 to
98.0 s against 39.5 to 89.1 s at their declared dpi, from 1.1 s less to 9.0
s more. Over the 25 images the process time falls from 3,908.1 to 3,371.6 s.

Where the estimate was wrong, and what it cost. On the four 300 dpi images,
the two real scans and the two renders, it says 3.00 pixels for 1.5, twice
the pitch, the failure under 2.5 pixels its docstring names; the walk starts
at 3.02 pixels and alternates outward, so the 1.51-pixel rung is the 18th
tried. Print c's scan and the area-averaged render place there, after 17
rungs and 240.3 and 236.4 s; the ranker had taken 22 rungs and 258.0 s on
print c, 17 and 171.1 s on the render. On the area-averaged 400 dpi render
it says 36.43 pixels for 2.0 and the walk runs down from the top rung; on
the lighter blur 21.02 pixels for 3.0, and the 3.02-pixel rung places as the
19th tried, after 18 rungs and 285.2 s against the ranker's 6 and 79.8 s,
the read 326.6 s against 152.8. The stronger blur gives no estimate. Print
b's 300 dpi scan, ghostscript's 300 dpi render, the area-averaged 400 dpi
render and the stronger blur place nothing, as before, and give up after all
29 rungs in 389.1 to 405.3 s, against 420.8 to 439.3 s with the ranking. A
rung ended on two lattices that placed nothing 134 times; the page's refusal
on 16 tiles never fired.

The lines as printed. The estimate's line comes within a fifth of a second,
the lattice line once the first rung places, 5 to 21 s into a stage-4 page.
The longest silence left is the decoding between the lattice line and the
map: 29.6 to 51.0 s on a whole page, 97.6 s on print d's page 5, 218.8 s on
print c's 300 dpi scan. A failing page prints a line a rung, at most 38.2 s
apart. One reader fed print d's page 1 and then its page 5, pages 0 and 4 of
the volume of 26 October (K 6,260), printed after the second this map, then
'page 4, turn 180, tiles placed 839/840, decoded 839, certified 797; symbols
held 1627 / needed 6260; more':

```
page 0                     page 4                  
########################   ########################
########################   ########################
########################   ########################
#.#######.###.##########   ########################
....###...##############   oo#####o######oo########
########################   ooo.oooooooooooooooooo##
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ooooooo##o####oo#ooo###o
########################   ###########o###########o
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
########################   ########################
```

Page 0's ten tiles that did not certify, 'o' after the first read, are '.'
now that another page is read. An 'o' is not always a failed tile: on a
whole render, 766 '#' and 74 'o', the 74 placed tiles were never decoded
because the volume closed at its 766th; and on the 25 mm crop its six
certified tiles show as 'o', since before a metadata word fixes the volume
there is none to hold them.

The price, through the generator. c.py is 22,265 bytes on 433 lines, sha256
0fed152f…, CRC-32 493960047, from 20,802 bytes on 404; coded, 9,197 bytes
under the upper b.py and 9,193 under the lower, against 8,653 and 8,650: 544
and 543 bytes more, the spare 1,411 and 1,415 from 1,955 and 1,958, the two
pages of 204 and 150 chunks, 354 from 333. The hand price was 9,255 and
9,252, 602 bytes more: the estimate and the walk 386, the three lines 110,
the map 106; the generator lands 58 and 59 bytes under it.

The lanes. The provenance's revamp step counts 37 hunks, from 35:
Scan.estimate joins the changed functions and the reader of a scan has 13
from 11; with the docstrings, those functions and the module statements
dropped, the trees are ast-identical. make_c.py names Scan.estimate among
the changed functions, its hunk count 37; the new module constants are
unchanged. The unit lanes pass unchanged on both forms and both cases in
10.4 s, the stand-in reader taking the real one's place. The end to end,
wall seconds:

| run                 | files read | c.py s | ladder | before | d.py s |
|---------------------|------------|--------|--------|--------|--------|
| arch, upper slice   | 1 of 2     | 40.7   | 72.1   | 39.4   | 447.9  |
| arch40, lower slice | 2 of 2     | 75.0   | 140.3  | 76.0   | 443.7  |
| free, upper slice   | 2 of 5     | 42.1   | 104.4  | new    | 437.5  |

In every run d.py and d.ata come out byte-exact, nothing else is written,
nothing goes to stderr, and d.py restores the 134-file, 1,799,767-byte tree
byte for byte. The first rung placed on every stage-4 scan, so no 'no tile
placed' line was printed there. The free run read the quarter first,
estimate 6.00 pixels, 204 tiles placed, done at 13.3 s, then page 1 at 600
dpi, estimate 3.00, 840 placed, closing at 40.3 s.

The convergence, once. The generator's first run, 739 s on eight workers
beside the scan tests, gave a c.py other than the tree's, built that c.py's
own chain and got it back: no two-cycle. Run again, it gave c.py back byte
for byte in 350 s, the fixed point. The chain built for both cases: b.py
unchanged at 4,463 bytes, the typed totals 3,258 and 3,259 unchanged, the R2
payload 9,197 and 9,193 bytes, the grid verified; the identity checks pass
in both cases, the chain's end to end in the upper. The lower end to end is
red on one check: with b.py re-saved with CRLF line ends as the primer,
b.py's decoder, which stops when its state is zero (card 5.4), never reaches
zero on the new block; the state stalls at 12,737 bits from about the
20,000th byte. The two hung children, one per pipe interpreter, were stopped
after 1,240 and 180 s, so the check reads exit -15; every other check
passes. The upper case and the old c.py in both cases end at zero after
21,705 to 23,722 bytes of garbage, as the check expects. The cause is the
zero-state stop on a wrong primer, not the estimate; this block shows it.
The R2 pages of the chain build are regenerated; the print's PDF is not
rebuilt, and nothing is printed.

Not measured: the estimate on print d's other pages, on the refusal pages of
the second round, on rotations past 10 degrees and on phone frames; the walk
with the absolute distance from the estimate, the cheaper spelling; the fold
of the sweep through the generator; repeated reads, every row here being one
read.

Open: a wrong estimate costs up to 18 rungs and 285 s before the page
places, on the 300 dpi images and the lighter blur, where the ranker cost 6
rungs on the blur; the decoding's silence, 30 to 98 s on a whole page and
219 s on print c's 300 dpi scan, with no line inside it; the map's 'o' is
wider than its docstring says, tiles never decoded since the volume closed
and certified tiles before the volume is known; the lower chain's CRLF
check, which hangs; the owner's word on the distance, a ratio here; of the
earlier list, the wider angle search, 20 degrees either way for no byte, the
local lattice, 103 bytes, the owner's call, and the floor of one, which
reads the 20 mm crops' two tiles for 2 bytes less, none built; the size
table; the shape pass next, which re-opens the convergence; the print, on a
go.

Outside c.py: the end-to-end test gains scans at several resolutions and
crops of a half and a quarter page, the clean simulated scan among them.
Built 2026-11-04: the free variant, page 1 at 600 dpi, page 2 at 1,200 dpi
in two halves, a quarter of page 1 at 1,200 dpi and the clean simulated
scan; it closes on two of its five files and the tree comes back.

Price: a few bytes to some hundreds, against the spare after 5.7. The
fallback's lines come free. 300 dpi stays unreadable.
Measured 2026-11-04: ghostscript's replicated 300 dpi render stays
unreadable; a 300 dpi image averaged over each pixel's area reads from
the true pitch, and no seed tested reaches it.
Built 2026-11-04: 40 bytes freed in the upper case and 42 in the lower,
the spare 1,955 and 1,958; the area-averaged 300 dpi render and print c's
real 300 dpi scan read, ghostscript's replicated render still does not.

Risks: today's lock accepts only a near-square lattice, with both steps
within 6 % of the trial pitch and within 2 degrees of a right angle, and only
angles within 10 degrees either way. That fits scans. A careful photo's
perspective may fail it. Relaxing those gates is not in this card.
Ruled 2026-11-02 and 03: no dpi argument; c.py finds pitch and lattice in the image, from a part or the whole of a page; phone frames wait.
Ruled 2026-11-04 ("well, build it?", on the ranking drawn from the two
rounds): the method is the ladder of trial pitches, tried in the order of
the reader's own first phase sweep at the centre of the page, with the
quick refusal; no estimator. Built first as a harness copy beside the
lab, landed in the readable source once the real scans' run has finished
with the reader it loaded, then priced through the generator and
converged. Two settings follow the real scans of the same day: the
ladder's floor reaches 1.5 pixels a cell, since the 300 dpi scan of the
raw-PostScript print reads there; and a page's decoding ends only when
none of the first 16 tiles certifies, since the measured form, fewer than
16, would have dropped that page at 15 of 16.
Order: after 5.7.
Status: built and converged 2026-11-04, twice: in the morning the ladder in
the order of the sweep, then the estimate in front with the tile map and the
progress lines, c.py 9,197 and 9,193 bytes coded, the spare 1,411 and 1,415;
the print of record regenerated, its R2 pages in the chain build, not
printed; the lower chain's CRLF check hangs on the new block.

### 5.9 The convergence (item 8, chain side)

This runs once, after 5.2 to 5.8:

1. The generator, under its two-cycle rule.
2. The chain build, with a.py's constants, the data sheet, b.py's two edits,
  and the length, CRC and slice bound it bakes in.
3. c.py's orders kept as 5.7 fixed them.
4. c.py's size checked last against two pages.

The stage-4 pages are not touched. The print of record of 2026-10-26 is
replaced. The print happens only on a go, and the Plate's owed items wait for
it.

The shape pass changes c.py's bytes, and any change to c.py re-opens the
convergence. So either the convergence waits for the shape pass and runs
once, or it runs now and again after the shape pass (question 4). A second
search of c.py's orders on the final text would take about 8 minutes on
eight cores. It is not part of the plan (question 5).

Price: time only. The last convergence's generator runs took about 8 minutes
each.
Risks: a two-cycle that does not settle. The generator's rule keeps the
tree's form, as it did at the last convergence.
Order: after 5.8.
Status: decided by the plan. Its place against the shape pass is open.
Built 2026-11-03, once, after 5.6: the generator gave c.py back byte for
byte in 279 seconds, no partner pass needed since b.py no longer depends on
c.py; the chain built for both cases, a.py 28 lines of 786 characters, the
reader 3,918 bytes on 39 data lines, b.py 4,463 bytes. The print of record
is not regenerated.

### 5.10 Shown to work (item 9)

Along the way, each card lands with its unit tests. From 5.4 on, the parser
runs on synthetic payloads and on stage 4's built payload. Once the stage-4
session has regenerated the sheets with the header, their two simulated
scans go through c.py with the chain build's prefix in front. The payload
must match byte for byte, d.py must run, and the folder must equal the tree.

After the convergence:

1. The whole chain in simulation, from the bullseye pages to the tree.
2. The scans and crops of 5.8.
3. Python 3.11, the floor, when it is at hand.

On paper, on a go:

1. The stage-3 pages scanned at 300 dpi greyscale, as in the prints of
  record.
2. The stage-4 pages scanned at 600 and 1,200 dpi.
3. A dated line in the experiment log for each run.

Whether two printed pages close at 600 dpi is unmeasured.

Ruled 2026-11-03: the end-to-end truth is the stage-4 sheets of record with
their header; the fifteen-page volume of the old tests was a stand-in and
retires from them.

Price: time only, about 40 seconds a page for c.py and 390 seconds for d.py.
Risks: the stage-4 sheets arrive late, and the parser's full test waits for
them.
Order: along the way, and last.
Status: decided by the plan.
Built 2026-11-03: c.py with the chain build's slice in front on the stage-4
scans of record: the plain scan closed the volume from its first page
alone, in 39 seconds, and the second page was never read; the scan with 40
percent of the tiles whited out needed both pages, 76 seconds; in both runs
the payload's size and hash matched, d.py and d.ata were byte-exact, and
d.py restored the tree of 134 files and 1,799,767 bytes byte for byte in
about 430 seconds. The fast lane has 14 checks, among them that b.py's CRC
is zlib's and that neither form of c.py binds d or b; the builder's proofs,
the chain's end-to-end for both cases, the identity tests and the known
answers all pass. The provenance check is re-anchored: today's check kept
frozen on the committed source, a new link holding the cards' 21 documented
hunks. Left out: the Python 3.11 round trip (not on this machine); the todo
list's re-qualification line still names the retired fifteen-page volume.

Yours to decide:

1. The reader loop after the first close: stop, split only the first volume,
  or leave it as it is (5.6).
2. The printed hash line: kept or dropped (5.6).
3. The method of the free-form resolution, once the spare after 5.7 is known
  (5.8).
4. The convergence and the shape pass: one run after the shape pass, or two
  runs (5.9).
5. A second search of c.py's orders at the convergence, about 8 minutes on
  eight cores (5.9).
6. The proposals on cards 5.1, 5.2, 5.3 and 5.7.

### 5.11 The shape pass (item 10)

What it is. The dive into the generated c.py beyond the automated
minification: reshaping, reuse of pieces, renames and other structural
moves that give bytes back, ruled on 2026-11-03 to come after the new
functionality is in. The owner's order of 2026-11-04: "let's look
carefully at the generated code, and see where we can reshape it / reuse
pieces / rename or take other structural actions that go beyond automated
minification to give us back some space."

Measured 2026-11-04, on a snapshot of the morning's c.py (20,802 bytes,
8,653 coded), nothing applied: a cost map of every unit under make_c's
scorer with the whole b.py as primer, every candidate re-scored alone and in
a stack and the stacked texts run through the e2e material, the full read
identical line for
line. The write-up is CANDIDATES.md under the build folder's shape/, the
records and the stacked texts beside it under judge/. Group 1, behaviour
identical and no ruling needed, 427 bytes together: the lattice as three
complex numbers 151, six single-use units inlined 46, a bundle of small
spellings 44, the AES round as the scramble's text 34, the unit order 33,
coordinated renames 30, a shared GF(2) insert 19, the byte-order default
18, the TE tables through one rotate 16, the masks as 2**32-1 14, Conflict
as ValueError 13, the LFSR and xtime spelled as the CRC step 11. Group 2,
each a ruling, in the stack: the LDPC table regenerated from its seed
2,518; the messages shortened and merged 239; one full AES per cell 237;
the conflict machinery 143; the BCH generator as a literal 81; the row
constants as literals 42; the dropped count 33; the close on the SHA-256
alone 28; the LFSR without its memo 13; 16-bit PGM gone 21; the AES keys as
bytes 11; comments not skipped 16; the MAX_PAGES gate 17; the name guard
15; main catching Exception 9. Group 3, a third inherited name, b.py's cb
as the PGM reader, 90. All of group 2 stacked on group 1 codes to 5,061
bytes. These prices predate the estimate, the map and the progress lines,
which cost 544 bytes the same day.

Checked 2026-11-04, on the owner's replies. One: d.py's own regenerator.
ldpc() in d.py is 54 lines and 2,771 characters for all six rates; run for
r0547 alone it reproduces r0547.json and the snapshot's table field by
field, and CHECKS exactly, in 57 ms. Stripped to r0547 alone it is 45
lines and 1,798 characters; minified in c.py's manner and put in the
table's place it codes to 6,270 bytes, 2,383 saved, against the shape
pass's replay variant at 6,132, 2,521 saved, which replaces the
construction's rejection rules with a 35-number skip table. The stripped
construction writes in only the key, kb, hd and nh, costs 138 bytes more
than the replay, and builds CHECKS in 61 ms against the replay's 38 and
the table's 6; both are deterministic on any Python 3. Two: the rulings
audit. The conflict machinery was ruled out twice, on 2026-10-23 (ruling
63: telling volumes of equal size apart is "not its business. assume good
labelling of sheets") and on 2026-11-03 ("no, why? expect only one volume
from the operator"); card 5.6's Ruled line named only the pooling, so the
refusal of a same-size foreign volume, Conflict, rollback, Volume.begin
and the scans list survived the build, and the candidate list presented
them as needing a ruling. The dropped count is that ruling's own "dropped
and counted". The close's three gates are the settled frame 7.5. No ruling
exists for MAX_PAGES, the name guard, 16-bit PGM, the c4 switch, "derived,
not transcribed" (holo's comment, not the owner's word), the AES keys or
the messages' wording. The docstring's "ONE whole page" and the message
"(one page, whole?)" still contradict the input ruling of 2026-11-02, a
part or the whole of a page. Three: b.py's PGM reader. cb takes width and
height as the second and third whitespace tokens of the first 64 bytes and
the pixels as the last width times height bytes of the file. A comment
before the dimensions, as ghostscript's pgmraw, GIMP, sips and SANE write
it, makes int fail and b.py says "cannot read" with no reason; a comment
later in the header, CRLF, tabs and a one-line header read right; 16-bit,
P2, P6, maxval 15 and trailing bytes read silently wrong, a real R2 page
at 16 bits giving "0@ 0/?". No material ever given to b.py carried a
comment: djpeg, the 17-byte scan headers and camera.py write none. The
design mandates a constrained dialect (risk 22) and promises that the
listing rejects deviations, which cb does not do; the sheets tell the
finder "8-bit grey PGM (P5) files, e.g. djpeg -grayscale" and nothing
about comments. c.py's own parse skips comments and reads 16 bits, and is
silently wrong on CRLF and on a comment after the maxval. The records are
under the build folder's shape/dpy-ldpc/, rulings/ and pgm/.

Ruled 2026-11-04, the owner's replies to the list, his words quoted:
- The lattice as three complex numbers: "seems to be a 'cheap' and solid
  saving?" Taken; the 25-image scan test proves it at landing.
- The LDPC table regenerated from its seed: "i think that's very
  reasonable? use the version in d.py, stripped down to 0547 alone?"
  Taken; d.py's construction stripped to r0547 against the replay's skip
  table, 138 bytes apart, is the owner's pick, put to him with the
  measurement above. Resolved in the second round below: the replay.
- The messages: "compact and understandable sound good." Taken; the
  wording is shown in the landing diff.
- One full AES per cell: "debatable. i lean to no, in the interest of
  time." Refused.
- The conflict machinery: "didn't i already specify single volume only?"
  Yes, twice, as above; it goes as already ruled.
- The BCH generator as a literal: "good for c.py, if we assure
  correctness." Taken, with a make_c assert against the derivation.
- The row constants as literals: "yes". Taken; the c4 switch goes.
- The dropped count: "yes". Taken; this reverses the "and counted" of the
  2026-11-03 ruling, which is named to the owner.
- The close on the SHA-256 alone: "yes. the sha is the authority." Taken;
  this amends frame 7.5's three gates, which is named to the owner.
- 16-bit PGM: "let's keep this." Kept; the candidate is refused.
- Comments not skipped: "no". Refused.
- The MAX_PAGES gate gone: "no". Refused.
- The name guard gone: "no". Refused.
- main catching Exception: "whatever is shorter". Taken, 9 bytes.
- cb as the PGM reader: the owner's concern is b.py's reader itself ("b's
  pgm reader may be too strict / silently wrong?"), measured above; the
  candidate waits on what the chain does about stage 2's reader.

Ruled 2026-11-04, the second round, his words quoted, the day's checks
beside them:
- The LDPC regenerator: "obviously we'll use it, given that it's
  shorter... unless d.py's can be shortened even further, if it provides
  only what we actually need". Checked: each of the construction's four
  rules rejects candidates that no other rule rejects for r0547's seed
  (a row repeated 53, the row cap 11, a pair reused 12, the cycle test
  240, of 2,231 rejected candidates), so none can go, and the stripped
  construction already carries only what the table needs. The replay it
  is: 6,132 bytes, the key and 35 skip counts; the counts re-derived
  today equal ldpc_replay.json's.
- A remembered permutation instead of AES: "we could also just remember
  the permutation pattern, if that's cheaper than a full blown AES?" No
  table can stand in. Of c.py's five keystream uses three vary over the
  volume (the payload scramble, 4,096 bits a tile and page; the slot
  permutation's a and b, a pair a tile; the repair rows, K bits a repair
  tile), and the two fixed ones (the 100 site positions, the 100-bit word
  scramble) would save nothing while AES stays for the others. The one
  permutation inside AES, the S-box, is derived in a dozen lines, which
  is cheaper than its 256 bytes written out. The ruling against one full
  AES per cell stands.
- The dropped count: "yes, as we save space like this." Confirmed.
- The close's length, K and padding gates: "no strong reason to keep
  them, is there?" None for the output: the SHA-256 is over the payload
  bytes alone, and d.py reads the payload, not the envelope. The SHA-only
  close stands.
- MAX_PAGES: "let's leave them in -- i know we are limited to two pages
  in our current sample, but i like the ability to have 3 or 4
  instead..." Kept. The gate is the tile counter's 18-bit ceiling, page
  312, not a page limit; a volume of three or four pages passes with or
  without it.
- The name guard: "a and b don't have it -- do we really need it for c?"
  The chain does not; a.py, b.py and d.py have none. It serves unit_c.py
  alone, which finds main by the guard's line and loads c.py without
  running it; four lines there replace it. Open: his call, 15 bytes.
- 16-bit PGM: "valid netpbm formats." Kept.
- The c4 switch: "not at this time, as we are using literal constans /
  AES permutations instead." Goes with the row literals.
- The messages: "didn't i say 'compact' ?" He did; compact and
  understandable, as recorded above.
- P2 and P6: "i think we support only p5, right?" Yes: c.py refuses both
  by name; cb checks no magic and reads both silently wrong.
- The sheets' "8-bit grey PGM (P5)": "that's a valid constraint. let's
  stay with 8 bit p5. comments, we may have to allow after all." On
  b.py's reader: "having looked at the netpbm 'standard', i guess we
  need to be standard-compliant. maxval and comment lines included."
  Ruled for stage 2, when it is reopened: "for now we finish and aim for
  optimal c.py. b.py and the bullseye format come when we have settled."
- c.py's own parse: "follow netpbm. if it reads 16 bits, that's fine."
  Checked against the specification and libnetpbm's pm_getuint: the
  parse already reads as netpbm reads. The single whitespace byte after
  the maxval delimits the raster, so on a CRLF header the raster begins
  at the LF and a "comment" after that byte is raster, which is what the
  first round called silently wrong; libnetpbm reads both the same, and
  the specification allows a comment only before that byte. 16 bits are
  read as specified, high byte first. The one difference: a '#' glued to
  a digit, which libnetpbm takes as a comment's start and c.py as a bad
  number; no writer produces it. Nothing to change.
- The walk's distance: "i don't understand". Explained in plain words:
  the rungs are 8 % apart; nearest by percentage is built, nearest by
  pixels is a few bytes shorter; the first rung differs only when the
  estimate falls within 0.08 % of a midpoint, and the order from the
  eighth trial on, where the pixel measure reaches the lower rungs a
  step sooner. Cosmetic; open.
- The first round's open paragraph (the map's 'o', the lower chain's CRLF
  negative): "completely non-understandable. we'll discuss in a bit."
  Pending his discussion.

Ruled 2026-11-04, the third round, his words quoted:
- MAX_PAGES, told that the gate is the counter's ceiling and not a page
  limit: "then we should loose it, i guess?" Goes, 16 bytes.
- The name guard: "yes. c.py small. unit_c is not constrained." Goes, 15
  bytes; unit_c.py takes main from the last line instead.
- The walk's distance: "shorter is better". The pixel form, measured at
  landing.
- The map's 'o': "ok". Stays as built; the docstring's "not certified"
  becomes "not held" at landing, one word.
- c.py's parse following netpbm: "as long as djpeg and pngtopam|ppmtopgm
  keep working..." They do, by the writers' record of the first round:
  djpeg -grayscale, pngtopnm, ppmtopgm and pnmtopnm all write a bare P5
  header with no comment, and c.py's parse reads every one right; the
  netpbm tools never write comments.
- b.py's reader: "put it into a todo for b.py? the question is, what would
  we accrete in additional typing in stage 2, and should we then also
  re-use the pgm parser in c.py." The TODO line is in docs/TODO.md; the
  accretion and the reuse are measured below.
- The CRLF negative: "what?" Explained to him: stage 1's end-to-end
  re-saves b.py with CRLF line ends and expects a c.py that does not
  compile; since the zero-state stop the decode on that wrong primer may
  never end, and under the lower b.py it hangs. He asked how a.py typed
  with CRLF is handled: by its first line, open('a.py').read().strip()
  in text mode, so LF, CRLF and no final newline give the same bytes,
  tested on every build; b.py is written in binary from the decoded
  glyphs and carries LF whatever a.py was saved as. On b.py re-saved by
  an editor afterwards: "not our problem to solve." Ruled: neither the
  decoder nor b.py guards against it; the negative leaves stage1/e2e.py's
  gate when the chain's end-to-end is next touched, and the hang is no
  longer an open thread.

Measured 2026-11-04, stage 2's reader made netpbm's within 8-bit P5, and
c.py calling it (the third round's question; scripts
bootstrap/stage3/lab/shape/pgm_variants.py and pgm_reuse.py, the records
under the build folder's shape/pgm/variants/, chain/ and reuse/).
Two cb variants in the typed subset,
count_reader clean: V8 (P5 required, maxval 1 to 255, comments and
whitespace as libnetpbm's pm_getuint takes them, the raster from the
byte after the maxval's delimiter; 12 lines and 290 characters against
today's 4 and 116) and V16 (the same with maxval to 65,535, 2-byte
samples returned as their high byte; 13 lines and 310). Both read all
33 header cases as netpbm's pnmtopnm reads them, refuse P2, P6, maxval 0
and a short raster, and read the real R2 page under every header
variant today's cb reads plus the two comment-before-dimensions cases
and the trailing newline; V8 refuses the 16-bit page, V16 reads it. The
typed cost, by chain_v2.py make with the variant reader, both cases:
today 3,259 lower and 3,258 upper (786 a.py characters, 2,317 or 2,316
data glyphs, 39 lines); V8 3,424 and 3,423, 165 more (153 glyphs, 3
lines), b.py 4,463 to 4,645 B, S2 3,944 to 4,126; V16 3,445 and 3,446,
186 and 188 more, b.py 4,666 B, S2 4,147; the orders stay (0,1,2,3,4,6)
and the R2 payload two pages. c.py calling cb in place of its own parse
(four edits: __init__ becomes C.W,C.H,C.F=cb(n); the box sampler, the
estimate's loop tuple and its offset lose bpp and off; one text for both
variants, since cb hides the sample width): 9,193 to 9,072 B under the
V8 primer and 9,071 under V16, 121 and 122 B saved; c.py unchanged under
the variant primers moves 1 and 2 B. Pixels identical on 33 images (the
estimate's 25 scans, the four chain pages, the four e2e files), the pitch
estimate and 200 box sums equal; the full read of the e2e material under
V16 closes the volume at the record's SHA-256, d.py and d.ata byte-equal,
36 s. One behaviour change: cb refuses by KeyError (not P5) or
AssertionError (the maxval), which today's except tuple in main does not
catch; the ruled "main catches Exception" covers it, and widening the
tuple instead costs 12 B. cb is not a name c.py binds. The approximation:
the variant primers are the record b.py with cb's text swapped; under
the chain-built V8 b.py the price is the same 9,072. The reuse, if
chosen, lands with stage 2's reader, not in c.py's rounds.

Ruled 2026-11-04, on the measurement, his words quoted: the 165 glyphs
of the compliant reader, "unacceptable"; c.py calling b.py's reader for
21 more, "nope." So c.py keeps its own parse, and the reader of stage 2
stays as it is until that stage is reopened; what a cheaper reader may
cost (the measured one spends about 30 characters on refusing junk
before a number, 11 to 13 on a short raster, 13 on the magic and the
rest on the token loop, against today's 116 in all) is unmeasured and
belongs to stage 2's round.

Decided 2026-11-04: the
AES keys as 16-byte literals with a generator assert against the
derivation, the BCH literal's treatment; the LFSR without its memo, under
a second for volumes up to four pages (the 3.7 s were 10,075 tiles,
twelve pages' worth); the wider angle search and the floor of one not
built (the sheets ask for tilt within 10 degrees, which the walk covers;
the floor of one touches only the 20 mm crops); the local lattice first
decided not built on its 1.7 % over the flatbed scans, then reversed the
same day when the owner asked "important for phone pictures?" and said
of phone frames "we still aim for them aspirationally": it is the piece
that reads perspective and warp (every one-axis keystone to 16 % closed
from page 1 where the global lattice keeps 390 of 840 tiles at 4 % and
142 at 8 %), so it is built in the landing, 103 bytes, with the keystone
and warp renders as its test; the wrong estimate's 285 s accepted (300 dpi,
under the sheets' resolution, and the page places); the decoding's
silence closed by the "decoding" line before it. The older stage-3
threads are closed or scheduled in docs/TODO.md's stage-3 section the
same day. Left to the owner: the go for the landing rounds, the physical
print and the 2400 dpi scan, and a Python 3.11 interpreter.

Landed 2026-11-04, the readable source, for the owner's review before
c.py is regenerated ("when you are done editing the readable version,
and have a finalized form of it, please call me in"). Every ruling of
this card is in bootstrap/stage3/c_readable.py (1,078 lines, 52,893
bytes, from 1,211 and 59,114). The change list is the build folder's
landing/merge/CHANGES.md, the diff LANDING.diff beside it. Checks on the
final file: the LDPC equations identical to the committed source's
(1,856 checks, 14,611 entries, built in 37 ms against 5); the complex
lattice bit-equal on the 29 flat images (17,259 tiles' soft bits, max
difference 0.0); the written literals equal to their derivations; unit_c
in its readable-only mode, 7 rows ALL OK; the 600 dpi e2e page closes
the volume at the record's SHA-256 in 37 s, d.py and d.ata byte-equal.
The local lattice (radius 2, the card 5.8 form, 46 lines, no guard)
closes every keystone and warp render from page 1 at 840/840 (before:
723, 392 and 144 certified at 2, 4 and 8 % one-axis; 216 at 4 % both
axes; 448 and 407 on the 8- and 16-cell warps), and on the real flatbed
scans it moves tiles: print b loses 3 and 1 top-edge tiles (840 to 837
and 839), print d gains 9 and 43, the 300 dpi scan of print c nets +2,
no symbol differing on a tile both certify; the lab's real-scan round
had recorded the same for this form, and its guard (205 bytes) kept the
edge tiles. Unmeasured: the fallback in place_tile
averages residuals of neighbours that may have been placed under their
own local lattices; with rollback gone, a tile whose row contradicts the
system stays held after the error. c.py in the tree is stale until the
generator step; make_c.py's table machinery, markers, renamer pools and
the asserts for the literals change there.

Ruled 2026-11-05, on the review's open items, his words quoted. The
fallback's mixed frames: "ok", left and noted. The contradicting tile
that stays held: "ok", accepted. The guard, asked what it is ("is it
special casing, or is that actually something generic?") and told it
places both predictions per tile and keeps the better score, at 205
bytes against 103 and a second placement per tile: "no way to use it
only when the other one fails? the mechanism in principle makes sense,
and we should bring it in, if there is room for saving cycles by only
using it when needed, that would be neat." So the guard comes in, in a
form that makes the second prediction only on failure if one holds:
measured 2026-11-05 on the renders, the flat set and the e2e page, the
full guard and the landed form against page-lattice-first with the
local on a failed placement (L1), the same with a retry at decode (L2),
and local-first with a page-lattice retry at decode (L3); the record
under the build folder's landing/guard/ (JUDGE.md, the per-form result
files, LANDED.diff). Landed 2026-11-05: L3, the local
lattice first as before and, only when a placed tile fails all five
decode tries, one placement from the other lattice and one more decode.
Print b back at 840 and 840 (3 and 1 retries bring back exactly the
tiles the local lattice lost), d-01-600 at 840 (HEAD 832), d-05-600 at
840 (802), 03-c-300 at 801 (720, 11 of HEAD's tiles not among them, in
no form, the full guard included); all 12 renders close at 840 of 840
with no retry, 505 s against the local form's 515; no symbol differs
from HEAD on any common tile; the e2e page unchanged at 39 s. The full
guard G costs three times the placement on the renders (159 against 53
s) and 1.3 times on the flat set for the same results; page-first L2
fires 1,380 retries on the renders (2,018 s); page-first L1 without the
decode retry loses 8 of 12 renders, since the page lattice passes the
site gate where it then fails to decode. His first picture, estimated
at 16 px by the edge estimator: looked at, the whole page from far, 2.3
px a cell, under the estimator's and the lock's floor; "i guess it's
just a dead run?" Yes.

Measured 2026-11-05 by the owner, the first close from phone pictures,
the chain end to end. Eight pictures of the stage-4 sheet (a phone camera, 6144
x 8160, raw through his dng2tiff.py to 8-bit P5, scratch/typed-11-04/),
fed to the landed readable source as c_new.py (b.py's slice in front,
the local lattice in). Five fed, in his order: the far shot, 2.3 px a
cell, estimated at 15.99 and walked down the whole ladder, nothing; then
page 1 at 3.414 px and -1.4 degrees, 798 of 840 placed, 435 certified;
page 0 at 3.443 px after three failing rungs (estimate 4.15), 570 placed,
190 certified, 625 of 766 held; page 1 again at 3.986 px, 477 placed,
130 certified, 755 held; page 0 again at 4.010 px, 436 placed, 11
certified, 766 of 766, the volume complete at the record's SHA-256, d.py
and d.ata written; d.py restored 134 files under stage-4-output and
checked them. The morning's c.py on the same pictures had certified 77
of 361 placed on the best of them. The maps show what the local lattice
does: certified tiles in large connected regions, the page lattice's
drift gone, and the losses at the frame's edges where the picture is
soft. holo3 on the same session's 15 captures (jpg and raw) had
certified 1,572 tiles in 57 CPU minutes. Logged in
docs/EXPERIMENT-LOG.md with the files' digests.

Ruled 2026-11-05, the overnight go, his words: "please attempt c.py to
conclusion with the pending changes, minimize it both programmatically
and yourself to the best of your abilities, test and qualify, and then
run the full convergence! see you tomorrow..." Earlier the same night,
on the decode's silence: a dot every 20 tiles, no carriage return,
taken. The order: the guard's lazy form landed, the dots, the generator
adapted (the replay, the literals' asserts, the anchor re-pinned, the
CRLF negative out of stage 1's gate, the sheet text, ev.py and
sizes_c.py), c.py regenerated and minimized once more by hand where the
Scorer says it pays, unit and end to end, the scan set and the renders,
the qualification lanes, the chain converged with its pages and PDF
regenerated, the docs, a commit message drafted.

Landed and converged 2026-11-05; the night's record
in bootstrap/stage3/LANDING-2026-11-04.md and under the build folder's
landing/. The guard's lazy form L3 landed first, then the dots.
The generator adapted: make_c.py's edge check runs the module with stdin
at /dev/null and compares the replay's checks; a new check_constants
derives every written literal (BCH_G, the two AES keys, the LDPC key,
the tiles, SLOTS and its primes, the LFSR constant) and asserts each by
name; the old revamp link frozen as (g0) on a copy of the morning's
readable, anchor/c_readable-aa1c75f8.py; the provenance's (g) a pin,
anchor/c_readable-pin.py with its sha256 in make_c.py, re-pinned by
--repin-anchor; SWEEPS = 2, the rename search run twice over its own
result. The CRLF negative left stage 1's gate, the sheets' finder text
says d.py and d.ata, ev.py's orders are the chain's and sizes_c.py's
dead inputs are gone. c.py through the night, under the chain's upper
b.py: generated from the readable with the guard, 16,265 bytes and 6,027
coded (from 22,265 and 9,197); the dots, 16,307 and 6,035; two sweeps,
16,298 and 5,982; the hand pass, six edits of 8 bytes or more each
(the SHA constants as floating-point roots on a proof over all 72
inputs, aes_encrypt folded into the keystream, syndrome_ok folded into
the decode loop, the site reads kept by score, the GF(2) rows keyed by
their lowest bit and MSB-first, the placement queue as its own seen
set), 15,977 and 5,824; the small respellings, 44 behaviour-identical
items of the three readers, 15,462 and 5,685. Refused: short_scalar and
aes_int_keys, whose spellings the generator asserts, and add_setdefault,
not identical after a raise. After every group: static, the tables
battery, unit_c on the readable, the full read of the 600 dpi e2e page;
after every pass the 29 flat images and the 12 renders read identically
before and after (certified tiles, symbols, decode order, printed text),
section 8's error paths on 3,000 metadata cases and 300 volumes with no
difference, and make_c twice to the fixed point. The readable is 54,517
bytes, 1,044 lines; c.py 15,462 bytes, 364 lines, sha256 ba241062...,
CRC-32 1816185792.

Qualified 2026-11-05 on that c.py: the end to end with d.py on arch
(upper slice, one page read, close at 38 s), arch40 (lower, two pages,
125 s) and free (upper, one of five files, 63 s), d.py restoring the
134-file tree byte for byte each time, its wall 664 to 705 s on a loaded
machine; the generated form and the readable identical on the 29 flat
images and the 12 renders; of 146 pitch and distortion images 90 close
from page 1, every placed tile of the 38 partial pages certifies, and 18
whole pages do not close (plain 300 dpi, area 400, three heavy blurs,
ten rotations of 15 degrees and more, the 24 % keystone, the two
strongest noisy warps). The order search over c.py (pool 0..23): (0, 1,
2, 3, 4, 6, 17, 23) codes it to 5,683 bytes, 2 under the chain's tuple;
not applied, the tuple being b.py's build's.

make_c gave c.py back byte for
byte in one run of 495 s, the b.py check closed in its first round
(b.py 66a19f9e, make_c's primer); provenance all links OK; the chain made
for both cases, typed 3,258 and 3,259, a.py 786 characters and b.py
4,463 bytes unchanged, S2 3,944, the orders (0,1,2,3,4,6); its e2e, LF,
CRLF and pty, identity and pages pass in both cases; unit_c 12 rows ALL
OK; the e2e page closes at 39 s. The R2 payload is 5,685 bytes under
both cases, two pages of 204 and 15 chunks, 4,923 bytes to spare (from
1,411 and 1,415). The for-print PDF was not made: stage 1's QR codes were
made from v3's a.py and data.txt, both moved since 2026-11-03, and
make_qr.py needs segno and zxing-cpp and rewrites tracked files.

Made 2026-11-05 in the morning: segno 1.6.6 and zxing-cpp 3.1.1,
the two QR codes remade (a.py 814 bytes,
version 20-L; the data lines 2,589 bytes, version 38-L; twice,
byte-identical), print_sheets.py's chunk pin 390 to 219, and the print
of record's PDF built: build/sheets/print-2026-11-05.pdf, 8,695,869
bytes, sha256 2fa32a61…, 6 pages, byte-identical on two builds, both
codes decoding back byte-equal from the rendered sheets at 600 and 150
dpi. His question on the libraries answered: segno encodes and zxing-cpp
decodes back here since 2026-10-23; python-qrcode 8.2 was used once, on
2026-10-28, for the release's front-page comparison picture, and is not
in the venv.

Open after the landing: the physical print of that PDF, the 2,400 dpi
scan and Python 3.11, on the owner's go; the
order search's 2 bytes, his call; the phone pictures re-read with the
final c.py; the review's rough channel and turns 90 and 270, not in the
lanes. Closed: the wider angle search and the floor of one not built
(decided 2026-11-04), the local lattice built with its lazy retry, the
walk by pixel distance, the sheets' finder text, the name guard gone,
the map's 'o' as built, the CRLF negative out of stage 1's gate. Stage
2's reader (8-bit P5, the comments and the maxval read as netpbm reads
them, the raster taken from its delimiter and not from the file's end,
which also mends the trailing-newline case) waits by his ruling until
c.py is settled.

Order: after the estimate build, in rounds as the write-up lays them out,
each round apply, generate, lanes, converge. Status: landed, minimized
and converged 2026-11-05, c.py 15,462 bytes, 5,685 coded, 4,923 to
spare, the print PDF made; round 2 the same day
(the 'big' arguments gone, the appends, Exception, positional-only
parameters, make_c's M4 on the module names; LANDING-2026-11-04.md,
last section) converged in one round: c.py 15,147 bytes, 5,548 coded,
5,060 to spare, 214 chunks, the orders (0,1,2,3,4,6) kept over the
search's (…,13,21) at 5,545, the print PDF rebuilt (2f6cd5ce…);
nothing printed.
On 2026-11-05, evening, card 5.3's CRC ruling superseded: c.py carries
crc32(), b.py's b() copied, and takes d alone; generated (two runs, the
fixed point): c.py 15,253 bytes, 5,583 / 5,582 coded, 5,025 / 5,026 to
spare, 215 chunks; the chain not re-converged, nothing printed.

## 6. The fine comb (to come)

## 7. The record: the frame of c.py as discussed (settled 2026-11-03)

The rulings the discussion produced are the dated
lines below. Every number is the record's unless marked measured today.

**7.1 What c.py is.** The program carried by the two R2 pages and written by
b.py from them: pure Python, no imports; imports begin at stage 4 (ruling 40)
[bootstrap/README.md:260; bootstrap/RECORD.md:73; S4a t30 m1]. Generated by
make_c.py from c_readable.py, never edited [bootstrap/stage3/README.md:74].
Its text travels through cm2 primed with b.py's whole text
[bootstrap/r2reader/reader_lite_v1.py:239]; the two pages hold 10,608 B of
cm2 output; today c.py is 24,176 B raw and 10,133 B coded, 475 B spare in the
upper case (10,130 and 478 in the lower) [bootstrap/CONVERGENCE-2026-10-23b.md:41-46].
b.py decodes it with d()'s default tuple, a.py's `@O@`, which make_typed.frontier
chooses per run among the four nested tuples of template.FRONTIER by the typed
total, the first whose R2 payload keeps the page count taken; it chose
(0,1,2,3,4,6) because c.py then fits two pages [bootstrap/stage1/make_typed.py:15-25,
:480-504; bootstrap/stage1/template.py:33-34, :42; bootstrap/RECORD-2026-10-20.md:1535].
One tuple serves both decodes today, the data sheet into b.py and c.py from
the pages, since d() is one function with one default.

Ruled 2026-11-03: the order tuples are optimised at every stage, the one that
compresses c.py for the smallest size, the one that compresses b.py (the data
sheet) for the least typed; the owner's condition, "as long as a+b typing
length does not suffer". Today's objective is the other way round: the typed
total first (a.py's characters plus the data glyphs plus 4 a line) and the R2
bytes only as a page-count gate, so c.py's coded size is not minimised today,
only kept under two pages; the four candidates run from (0,1,2,3,4,6) to
(0,1,2,3,4,6,8,12,16), and each extra order costs 2 or 3 typed characters in
a.py's default, which the typed total counts [bootstrap/stage1/template.py:33-34,
:302; make_typed.py:480-504, `pack(reader, ..., o)` and `r2_payload(..., o)`
at the same o]. Two objectives are two tuples, and the second must be spelled
somewhere typed: in b.py's call, 14 to 20 raw characters of the data sheet,
coded before typing. Two facts for the step-5 card: the frontier run costs
about 40 s for both cases [bootstrap/CONTROL-REBUILD-2026-10-23.md:274], and a
backward elimination over 0..32 for c.py, each candidate a fixed-point pack
plus one primed encode, is hours, not minutes; c.py is coded primed on b.py's
4,486 B and d.py cold, so the two optima need not coincide. The frontier's
objective and the second tuple are a step-5 card.

**7.2 Input.** Scans of the two stage-4 pages as stage4/sheets_d.py builds
them: the row c3-k-r0547-p100 at q 0.5, printed as `C3-K-R0547@35x24`, the
format id `holo/v2/1i200-k-r0547-p100-v1@35x24` baked into c.py
[bootstrap/stage3/c_readable.py:73], 840 tiles a page, a payload of 201,551 B
under a two-page line of 216,985 B [bootstrap/build/stage4/stage4.json;
S4b t39 m0]. The margin header (`C3-K-R0547@35x24`, the release commit, k/N)
is not read by c.py, which compares no row [S4b t36 m0].

Ruled 2026-11-02/03: the input is "the part or whole of an a4 scan or a
carefully taken photo", the pitch and the jacobian found by c.py from the
image ("we determine the pitch"), so the search of pitches around a declared
dpi goes and there is no dpi argument; phone frames of parts of a page wait
until c.py takes free-form resolutions with a simple jacobian, then as their
own experiment.

Today a scan is a whole page as greyscale PGM; the dpi is an optional
argument, default 1200, and a scan that places no tile is searched again at
600, 1200 and 2400, nearest first, which covers about 8 % around those three
[bootstrap/stage3/c_readable.py:15-22, :989; SD t4 m52]. The dpi gives only the
starting pitch (CELL_DOTS * dpi / 600, :522): the lattice search tries it and
4 % either side at nine start points and 41 angles, then tracks outward on
doubling rings and refits pitch and angle at every ring [:570-640], so once
locked the pitch and the affine lattice (origin and two step vectors, six
numbers) are measured, not declared. The model is one affine fit per lattice;
within a tile the scan is not affine and the decoder retries a tile at four
residuals [:1109-1114]. A photo adds perspective, which an affine fit absorbs
over a part of a page, not a whole one: that is the simple jacobian. 600 dpi
closed on paper with the old 15-page volume [bootstrap/PAPER-2026-10-26.md:83-121];
300 dpi cannot read the row, 1.5 px per cell [bootstrap/PAPER-2026-10-26.md:198].
The record's pure-Python attempts at a pitch from the image: HM t122 m16, an
estimator at +250 B that read two real scans but misread the clean simulated
scan, "needs a sturdier form", superseded by the 10-23 repair, the drift
refit above [HM t136 m24]; SD t4 m52, "a pitch vote replacing the dpi list ...
worth it for scale-free input, photos above all". holo3's survey measures the
pitch with numpy: the gradient magnitude of a crop (taken first, since the
printed field's own spectrum has a null at the cell rate), a Hann window, a
2-D FFT, the peak in a band around a nominal pitch (`_estimate_lattice`),
several nominal pitches probed, the strong peaks kept, the largest pitch that
every other strong peak integer-divides chosen (`_measure_cell_pitch`),
snapped to the catalogue and voted across components (`_pitch_vote`,
`_global_pitch`) [src/holo/receiver/plugins/survey.py:257-352, :373-495];
nothing of it is pure Python. The method for c.py is a step-5 card.

**7.3 Output.** The payload taken apart into d.py (13,004 B) and d.ata
(197,603 B), written in binary into the folder the finder runs from: d.py
opens d.ata by its bare name [bootstrap/stage4/d_template.py:101] and primes
its decoder on its own bytes [bootstrap/build/stage4/d.py:6], so no byte may
move [S4b t15 m7; S4b t21 m0]. The payload's layout, ruled: 2 bytes
big-endian, the coded length L of the cm2 block; L bytes, cm2(d.py) cold at
the tuple of 7.4; the rest, d.ata; no NUL [S4a t39 m0; AC t10 m0;
bootstrap/stage4/pack_d.py:60-116]. d.py's decoded length is not carried: c.py
calls the inherited decoder with a count derived from L, well beyond any d.py,
and cuts the result at the first zero byte; past the end the rANS state sits
at 0 and yields only zeros, and Python source has no NUL [ruled 2026-11-02;
AC t11 m0; AC t12 m8; bootstrap/stage1/a_readable_upper.py:63]. The count is
derived, not a constant, so that c.py bakes no bound on d.py; the decoder's
cost grows with the square of the count and the factor was never timed
[AC t12 m8; S4a t5 m1].

Ruled 2026-11-03: after the two writes c.py tells the finder to run
`python3 d.py [folder]` and stops; it cannot spawn it (7.8 e). No payload.bin:
the two files are the only output. The finder's d.py prompts for the folder
when none is given and refuses a non-empty one [bootstrap/stage4/d_template.py:102-104].

**7.4 The cm2 tuple of d.py.** Ruled 2026-11-03: c.py writes the tuple out
in its call to d(); the tuple is the search's winner, all of 0..32 then one
order removed at a time until every removal costs, re-run at every change of
d.py; its value has one home that make_c and pack_d both read; if c.py's R2
budget comes down to those bytes, c.py falls back to b.py's default.
Superseded 2026-11-03 (5.5): the payload header carries d.py's orders, one
byte for the count and the orders as bytes, and c.py writes no tuple. (Noted
2026-11-04 by the rulings audit of card 5.11.)

The facts behind it. pack_d.py:60 holds `ORDERS = (0, 1, 2, 3, 4, 6)` as a
copy of make_c.py:129, pinned equal by unit_d.py:186, and pack_d.py:114
encodes d.py cold with typed/cm2_enc.encode, the encoder the chain builds
with (it mirrors typed/cm2_dec.py; the chain's KATs pin the pair). The decoder
takes its tuple as a parameter [bootstrap/stage1/template.py:42;
bootstrap/stage1/a_readable_upper.py:71], so c.py can call
`d(x, n, b'', (0,1,2,3,5,8,13,16))` whatever a.py's default is, and the
default may move at a later re-convergence without a re-print of stage 4
[S4b t45 m1]. The digits are c.py's text, on the R2 sheets where 475 B spare
binds, not typed: 14 to 20 raw characters, fewer coded, since b.py's own
default spells the same digits in the primer; the winner costs 6 more than the
chain's tuple. The sweep of 835730e8 [bootstrap/stage4/README.md:98; the
commit touched that line only, the script and the rows are not in the tree]:
every subset of 0..8, backward elimination
from all of 0..32, 230 permutations of the winner; the chain's tuple 3,946 B,
the winner (0,1,2,3,5,8,13,16) 3,908 B (-38 B), flat within 20 B, ascending
best. Its script is in the stage-4 session's transcript (5cdf5633,
`orders/backward.py`): every candidate with one order dropped encoded on a
pool of 8, the order whose removal helps most dropped, stop when every removal
costs, a removal of 2 B or less marked inconsequential, the path as JSON; the
step-5 tool is that script re-homed. Measured today with the tree's encoder
on build/stage4/d.py: 3,946 B in 1.0 s at the chain's tuple, 3,908 B in 1.1 s
at the winner, 4,300 B in 2.9 s at all of 0..32; the elimination is some 500
encodes, a quarter of an hour on one core, a minute or two on eight. The
stage-4 margin is 15,434 B under the 2-page line [bootstrap/build/stage4/pack.json],
so the choice moves no page; it is a 38-B question for stage 4 and a
few-character one for stage 3. The graph is not a cycle: d.py carries nothing
of stage 3 [bootstrap/stage4/README.md:66], the tuple is a function of d.py's
text and the encoder, and c.py's call and pack_d both consume it. The order
of a rebuild: d.py changes, the search runs, c.py is rebuilt with the tuple
written out (the convergence runs anyway, since c.py's bytes moved), pack_d
encodes d.py at the same tuple and composes the payload, the sheets follow.
The encode stays in pack_d: either builder imports the same cm2_enc, and
stage 3 handing a packed d.py to stage 4 would make the stage-4 build depend
on a stage-3 artifact, the reverse of the record's direction, for no gain.
The fallback to b.py's default costs 0 R2 bytes but is a moving value, since
b.py's tuple for c.py moves with c.py's text; a later convergence that moves
it changes the tuple d.py was packed at, and stage 4 re-packs. That is the
coupling the written-out tuple avoids.

**7.5 What c.py keeps.** Sections 1 to 9 of c_readable.py less the table
CRC: the row constants, SHA-256, the AES-128 keystream, the tile's cell
layout, the address word, LDPC r0547, the scan (lattice, placement,
sampling), the volume (the fountain close at rank K behind the envelope's
three gates: the length fits, K and the padding agree, the SHA-256 matches),
the reader loop (scan by scan, pooled, a page fed twice changing nothing), and
the line printed when a volume closes, `volume N complete: B bytes, SHA-256 <hex>, written to <file>`, which carries the payload's SHA-256
[bootstrap/stage3/c_readable.py:62-1130, :906-928, :1289-1290]. That line is
the envelope's hash printed once as information, after the check at :927 has
passed; kept or dropped at step 5, its "written to" part going with
payload.bin. The Plate's draft leaves carry CRC-32 only
[bootstrap/plate/leaf1.txt:36-51]; the release volume's hash is on the Plate's
owed list (ruling 39), on no leaf yet [bootstrap/README.md:57-69].

**7.6 What c.py loses.** Section 10, the R3A1 container, the strong2 decoder,
the ustar unpacker and the flat names, with the archive's dispatch in main()
and its description in the docstring [bootstrap/stage3/c_readable.py:1132-1269,
:1291-1297, :51-59], and with them unit_c's archive cases and e2e_c's T1 truth
[S4b t43 m8]. The owner, 2026-11-02: "don't rely on Unz in c.py, that will go
away ... we should not rely on c.py at all" [S4a t52 m0]; the record words it
"stage 4 relies on nothing inside c.py" [bootstrap/stage4/README.md:66].
Ruling 61, which kept the layer as built, still stands in the record and is to
be amended [bootstrap/RECORD.md:94; bootstrap/README.md:266]. Ruled 2026-11-03:
the table CRC-32 of section 6 goes too, b.py's b() takes its place (7.7);
payload.bin and its second-volume name payload-2.bin go (7.3).

**7.7 What c.py gains.** The parser: the split, one call of d(), two writes,
the instruction line. And the inherited prefix: b.py writes c.py with a slice
of its own text in front, as a.py writes b.py as `program[39:591] + reader`
[bootstrap/stage1/a_readable_upper.py:135; bootstrap/r2reader/reader_lite_v1.py:241;
AC t12 m0].

Ruled 2026-11-03: the prefix is spelled for the fewest typed characters in
a.py and b.py; b.py's b() is c.py's CRC-32. So the slice is one, everything of
b.py before its top-level code: about offset 3,950 of b.py's 4,487 B
(CONVERGENCE-2026-10-23b.md:45-46), the 552 B of d() plus about 3,400 B of
the reader's definitions and its four data lists, measured on the readable
reader, whose text differs from the typed b.py by a few respelled names
[reader_lite_v1.py:104-218; the top-level code starts at :219]; the exact
bound is the fixed point's. No
re-arrangement of b.py is needed, every definition already stands before the
top-level code; the slice bound is a constant of the fixed point, like N2, B2
and a.py's [39:591]. Under one obvious spelling (bind the primer once, write
it sliced before o) the edit is about 13 typed characters; the R2 sheets do
not move, since b.py's text is c.py's primer already. The two-slice form, d()
plus b() at offsets 860 to 964, costs a second slice spelled out and loses.
b() is the reflected CRC-32, polynomial 3988292384 = 0xEDB88320, start and
final xor 2^32-1 [reader_lite_v1.py:115-120], equal to zlib's and to the tile
CRC the format uses, checked today against zlib.crc32 on five samples; a test
that states it is step 5's. c.py's own is the table form [c_readable.py:466-477],
called once per certified tile on 264 B [:486] and once on the archive
[:1294, which goes]; b() is bit-serial, measured at 0.218 ms a tile against
0.025 ms for the table, nine times slower, about 14 s of a 13-minute decode
with fivefold retries [AC t13 m8]: about 2 % of time for eleven readable lines
saved (the R2 bytes unmeasured). With the prefix, 19 module-level names of
b.py are c.py's before its own text begins: d and the reader's cb, fr, b, p,
y, i, ou, u, ax, f, rb, w, dd, v, sp, ft, a, be [reader_lite_v1.py:88-218].
c.py uses d and b and must not rebind them; today it binds both to its own
tables [bootstrap/stage3/c.py:51, :53], so make_c's name search keeps those
two off c.py's bindings. The other 17 may be shadowed freely: nothing of the
prefix runs at import beyond building the four lists. count_reader's
reservation of d, q, k is b.py's side of the same rule
[bootstrap/r2reader/count_reader.py:15-17].

**7.8 What it must respect.**
(a) Independence: nothing of the release is baked into c.py, no length, no
bound, no hash; the envelope's SHA-256 is checked inside c.py, the Plate is
owed the release volume's hash and carries none yet; the row and the
container were c.py's only ties to stage 4 [ruling 39,
bootstrap/RECORD-2026-10-20.md:962; AC t9 m0; bootstrap/README.md:57-69].
(b) The budget: two R2 pages. Measured on the 10-20 monolith, the archive
layer cost 1,183 B of R2 [bootstrap/RECORD-2026-10-20.md:576;
bootstrap/r3/arch/README.md:248] and the exec route freed about 950 B of it,
keeping 214 B of glue [bootstrap/compressor-exploration/LEVERS-2026-10-21.md:235,
:360]. Nothing was measured after the name search of 10-21; the spare after
the swap is estimated in the threads at 1,500 to 1,660 B [AC t9 m4;
HM t207 m39]. The parser and the pitch work fit in that spare or do not go in.
(c) No exec in c.py: the text is import-free and an exec costs the minifier
782 B [AC t9 m4; bootstrap/priorart/REVIEW-2026-10-20.md:376], so c.py cannot
spawn `python3 d.py`; running d.py in-process would need exec with `__file__`
set, since d.py primes on `open(__file__)` [bootstrap/build/stage4/d.py:6].
Hence the instruction line of 7.3.
(d) The convergence: c.py's bytes set b.py's N2 and B2, b.py's text sets the
data sheet and a.py's constants, so a change of c.py re-runs the stage 1-3
convergence, iterative under make_c's two-cycle rule (ruling 67); the prefix
edit in b.py and its slice bound ride the same run [HM t207 m39;
bootstrap/CONVERGENCE-2026-10-23b.md:64-75; docs/TODO.md:310].
(e) Python 3.11 is the floor (ruling 53): the split's `int.from_bytes` without
a byte order needs it, as does d.py, which was qualified on 3.14.8 only
[bootstrap/RECORD.md; bootstrap/stage4/README.md:71, :166].
(f) No magic: c.py splits every closed volume blindly, and a volume that is
not a stage-4 payload is split anyway [AC t9 m4; docs/TODO.md:292]. Today's
loop keeps reading after a volume closes and names a second volume
payload-2.bin [bootstrap/stage3/c_readable.py:1284-1288]; with one output pair
a second close in one session would write d.py and d.ata again. What the loop
does after the first close is a step-5 card.

**7.9 How it is shown to work.** In simulation: the sheets build's scans arch
and arch40, both at 1200 dpi, through the new c.py, the payload byte-exact,
d.py and d.ata written, d.py run, the folder equal to the tree
[bootstrap/build/stage4/stage4.json]. Today only holo3 has read these pages;
c.py never has [S4b t29 m0]. Whether two printed pages close at 600 dpi is
unmeasured [S4b t43 m8]. On paper on a go; the free-form pitch as its own
run; the phone frames after it.

**7.10 Out of the frame.** The ladder-v2 and r0700 retargets (out,
2026-11-02); the archive codec levers (d.py's business); holo3's own driver
with its mandatory dpi (inside d.ata); the bullseye format's second round and
the half-page trade-off (section 3, the owner's call); phone frames of parts
of a page, until c.py takes free-form resolutions with a simple jacobian;
the shape pass on c.py, which comes after the new functionality is in, as its
own dive (ruled 2026-11-03). What make_c does today: M1 aliases (30), M2
renames every binding by compressed size (351 bindings, bijective), M3 the
attributes (45) [bootstrap/CONTROL-REBUILD-2026-10-23.md:281]; it does not
change the code's shape. The record's measurements on the recurring shapes
(Astra, AC t5 m0, AC t1-t3): a 205-byte code shape that recurs with diverging
names (the mapping ACDEMbcds to EHIKCDFGA) saves 11 B by copy-translate,
consistent names across the recurrences 14 B, a shared helper 22 B; judged
moot then at 475 B spare [AC t3 m16]. Which functions recur is in the ledger's
AC entries, not re-measured here.

**7.11 Carried to step 5 as cards.** The frontier's objective and the second
tuple for c.py (7.1); the one home of d.py's tuple and the search tool (7.4);
the pitch-and-jacobian method (7.2); the test that states b() equals zlib's
CRC-32 (7.7); the printed close line (7.5); the reader loop after the first
close (7.8 f). After step 5: the shape pass on c.py (7.10).

## 8. The record: the evolution of the bullseye pages (draft 1, 2026-11-03)

In R2-FORMAT.md every number is a design choice unless it is labelled MEASURED [bootstrap/R2-FORMAT.md:35-37]. Terms: R2-FORMAT.md calls the indexed 26-byte data unit a chunk and the printed 16 x 16-module slot a block, and this section follows it. The owner ruled "blocks are chunks with redundancy, yes? use blocks for terminology. chunks is confusing." [HM t105 m0]. That ruling and R2-FORMAT.md's usage do not agree.

**8.1 The look.** The page is R2-FORMAT v1 of 2026-10-20. It was amended that night so that the copies of a chunk lie on different pages, with the slot geometry unchanged. It was printed 10-23 and 10-26 (the v2 and v3 prints), and both times b.py read it from 300 dpi grey scans [bootstrap/R2-FORMAT.md:3-10]. The amendment of 10-22 changed the reader only; the printed format is unchanged by it [bootstrap/R2-FORMAT.md:10-17].

The grid uses 600 dpi engine dots, and a module is 12 x 12 dots = 0.508 mm [bootstrap/R2-FORMAT.md:47-48]. On A4 the usable area is 182 x 277 mm (10 mm margins and an 18 mm gutter on the bound edge, which is the left edge of every page). In it sit 358 x 511 modules = 21 x 30 blocks, 181.9 x 259.6 mm [bootstrap/R2-FORMAT.md:49-56]. The bitmap carries nothing but the grid. The leaf's header is set in type below the grid and no reader reads it [bootstrap/R2-FORMAT.md:54-59]. Every 17th row and column is a timing line, the reader's local clock and black/white reference [bootstrap/R2-FORMAT.md:61-65]. Of the 630 blocks of 16 x 16 modules, 15 are bullseyes and 615 are data slots [bootstrap/R2-FORMAT.md:67-73]. A data block holds a 2-byte global index, 26 data bytes, and a CRC-32 over the six header bytes and bytes 0-27 [bootstrap/R2-FORMAT.md:117-125]. There is no header chunk, no magic word and no page number, and an empty slot is white [bootstrap/R2-FORMAT.md:126-129].

There are fifteen bullseyes in five staggered rows of three. Each page quarter holds 3 to 5 whole ones, and a 110 x 110 mm frame holds at least one [bootstrap/R2-FORMAT.md:76-82]. Each is made of circular rings of one-module pitch, a white quiet ring, and 79 header modules at the corners and edges [bootstrap/R2-FORMAT.md:83-96]. Every bullseye of every page carries the same 68-bit header: the length, the CRC-32, and a 20-bit check that also fixes the turn [bootstrap/R2-FORMAT.md:97-115].

Ruling 62 (10-23) froze the payloads of the fixed point and, as rendering only, gave the stage 1-3 sheets headers at the top, "BOOTSTRAP C.PY - STAGE 3 MONOLITH 1/2 2026-10-23" ("or similar"), and one for-print PDF with reasonable margins [bootstrap/RECORD-2026-10-20.md:1956, :1971-1977; HM t96 m0]; a later point of the same ruling leaves the second format round the owner's call. R2-FORMAT.md still places the leaf's header below the grid [bootstrap/R2-FORMAT.md:54-59].

How it came to look so. The owner opened the v1 redesign with "could we use in-body bulls-eyes, or even the crosses of alternating dots" [SC t53 m0]. Ruling 1 put the bullseyes in the body and allowed partial frames [bootstrap/RECORD.md:34]. It refused the lattice crossings alone as the finder pattern: a crossing is one module and carries no scale, and bigger marks at every crossing would eat 14 % of capacity [bootstrap/RECORD-2026-10-20.md:94-107]. The owner also suggested making room for the header by moving the outermost ring into the clock line, or by filling the outermost white [SC t54 m0]. That was not taken; the header went to 79 corner and edge modules [bootstrap/R2-FORMAT.md:93-95]. Ruling 9 set the staggered fifteen: "bullseye: your grid sounded good." [SC t56 m0; bootstrap/RECORD-2026-10-20.md:171-177].

12 dots and 3 copies: on v0 the owner wrote "i'd prefer 12/3, but will have to review the actual content of that sheet first." 12/2 was rejected because centre-symmetric damage kills both copies [bootstrap/RECORD-2026-10-18.md:297-299; H0 t40 m5; H0 t41 m0]. Later he wrote "grid size 12/3 baked, yeah." [SC t38 m0].

From square to circle, in the owner's words: "the idea was to bring the dedicated header block (which was a fragile singleton) into the bullseye block". The circle leaves 79 periphery modules, the square 31 [HM t63 m0; bootstrap/RECORD-2026-10-20.md:1495-1499]. MEASURED 10-20: circles are never worse than squares. A whole page was found at sigma 0.45 and 1.5 samples a module in 93 % of cases with circles and 78 % with squares; both reached 100 % at 2 and 3 samples a module [bootstrap/REVIEW-2026-10-20.md:473-474, :481].

Two terms for the format round. The comb is the finder's scan for a bullseye's thirteen alternating runs along a line [bootstrap/RECORD-2026-10-20.md:100]. The ring check is the reader's test of the 177 ring modules, the only thing that tells a bullseye from the 341 timing crossings a page that pass the combs [bootstrap/r2reader/ideation/IDEAS-2026-10-22.md:451-467].

The format round of 10-22. The owner proposed dropping 5 bullseyes and putting header copies in their place, "to be debated" [HM t62 m0]. That was set aside on the argument that every bullseye carries the header and that a lone bullseye's weak spot is the header [HM t62 m3; bootstrap/RECORD-2026-10-20.md:1499-1501]. The record holds no owner ruling on it. He then raised an inverted bullseye or a dropped ring: "not too inclined to change format and b.py, but the option of 120 glyphs saved is no small thing" [HM t63 m0]. Any feature a timing line cannot make would let the ring check go, ESTIMATE 100-120 glyphs [bootstrap/RECORD-2026-10-20.md:1480-1485]. Ruling 55 ordered all three variants measured, each coarse and as true 600 dpi circles: V1 (a 3-wide band), V2 (inverted), and V3 (axis bits moved, one flank, the owner's preference) [HM t64 m0; bootstrap/format-round/README.md:55-124].

The round's pages were frozen record pages of the w4 sets (a 1-page payload, a 2-page payload, and page 2 of a 3-page payload), with their bullseye blocks re-drawn for each variant. They were not c.py's pages, and no photo was used [bootstrap/format-round/RESULTS-2026-10-22.md:39-47, :649-650]. The acceptance sets are the simulated capture sets A to I that a reader text must pass. MEASURED:

- Only the record, coarse, passes every acceptance set [bootstrap/format-round/RESULTS-2026-10-22.md:114-126].
- Margins (of 9): record 8, V3 7, V1 6, V2 4 [bootstrap/format-round/RESULTS-2026-10-22.md:127-129].
- Chunks held over the edge and quarter pools: record 2,248 and 2,618, V3 2,019 and 1,826, V1 997 and 1,142, V2 602 and 0 (all coarse) [bootstrap/format-round/RESULTS-2026-10-22.md:288-295].
- False seeds (candidate bullseyes the finder accepts that are not bullseyes): V3 776, V1 1,346, V2 98, record 0 [bootstrap/format-round/RESULTS-2026-10-22.md:324, :356].
- Typed size: V3 3,356, V1 3,315 and V2 3,341, against 3,470 [bootstrap/format-round/RESULTS-2026-10-22.md:461-466].

The ruling was "no variant adoptable as built", and the dot rendering was refused [bootstrap/RECORD-2026-10-20.md:1577, :1592-1595]. The refuter's reading, which the record keeps: the round measured the reader port (b.py's finder and pose code as adapted to each variant) at least as much as the formats, so the formats are untested until the port is fixed, and a second round is the owner's call [bootstrap/RECORD-2026-10-20.md:1600-1619]. Separately, the judge ruled that the misses up-left of a bullseye were a code bug. The format's lever arm, (8,8) against (7,7), is real but only tilts marginal cases [bootstrap/r2reader/axes/JUDGE-2026-10-22.md:13-16, :66-70].

After the round:

- V4. The owner proposed a cross of the two middle stripes, "because, the diagonals are actually touching!" [HM t96 m0]. Such a cross is a timing crossing's twin, so it needs a white-quadrant check and the port fixes. It went to the second pass and is unmeasured [HM t96 m8; bootstrap/RECORD-2026-10-20.md:1987-1991].
- Thinner ring lines were offered as one reading of "high-resolution rings" [HM t100 m12; bootstrap/RECORD-2026-10-20.md:2018-2020].
- Ruling 64 closed the dot rendering: "yes, you did what i intended, and I'm sorry to hear it didn't work out. well, that's that." [HM t102 m0; bootstrap/RECORD-2026-10-20.md:2023-2027]. The record has no further word on thinner rings.
- Two cuts are recorded that would each need a reprint, "the owner's call, after the content is final": a wider quiet ring (-120 glyphs, "not a free change") and the header as a data block (-30) [bootstrap/r2reader/ideation/IDEAS-2026-10-22.md:369-380].
- A two-stage chain, an easy first page with larger modules carrying a stronger reader: ESTIMATE -20 to -25 % typed for one more printed page. It is recorded only, parked by ruling 33 [bootstrap/r2reader/ideation/IDEAS-2026-10-22.md:381-387; docs/TODO.md:323-327].
- The owner asked "should these simply be 2 QR codes, or type the data instead? are we overdoing it?" [HM t40 m0]. This closed in R2's favour [HM t40 m5; HM t45 m5].
- The second round and V4 stand as "the owner's call (ruling 62)" and were listed again on 11-02 [docs/TODO.md:312-316; S4b t43 m8].

Still open from 10-19: after refusing manual localisation (ruling 13), the owner left this open: "Maybe we could discuss patterns that require less code to localize or decode" [SC t18 m0; bootstrap/RECORD-2026-10-19.md:88-97].

**8.2 How full they are.** A page holds 204 chunks of 26 bytes, 5,304 B, so two pages hold 10,608 B [bootstrap/r2/gen.py:141-143; bootstrap/R2-FORMAT.md:252]. Three copies fill 612 of the 615 slots [bootstrap/r2/gen.py:143-144]. The 2-byte length caps a payload at 65,535 B, 13 pages [bootstrap/r2/gen.py:146; bootstrap/R2-FORMAT.md:213-214]. The chain's gate is R2_PAGES_BOUND = 3 [bootstrap/stage1/make_typed.py:72-73]. It never bound, because c.py needs 2 pages [bootstrap/CONTROL-REBUILD-2026-10-23.md:137-140].

Today c.py is 24,176 B. Under b.py at the tuple (0,1,2,3,4,6) it codes to 10,130 B lower case and 10,133 B upper case. That leaves 478 / 475 B spare, in 390 chunks, 204 + 186 [bootstrap/R2-FORMAT.md:19-26; bootstrap/CONVERGENCE-2026-10-23b.md:41-47]. The source line gives the split without naming the case. By the format's rule (chunk j in group j // 204) and ceil(10,130 / 26) = 390, the lower case splits the same way [bootstrap/R2-FORMAT.md:136-147].

The series, lower / upper case where the record gives both:


| when        | what                                                | R2 B                            | spare     | source                                                                               |
| ----------- | --------------------------------------------------- | ------------------------------- | --------- | ------------------------------------------------------------------------------------ |
| 10-20       | archive receiver, first build                       | 10,670                          | -62       | bootstrap/r3/arch/README.md:147-148                                                  |
| 10-20       | six trims                                           | 10,599                          | 9         | bootstrap/r3/arch/README.md:150-158                                                  |
| 10-21       | M1-M3 name search                                   | 9,876                           | 732       | bootstrap/compressor-exploration/LEVERS-2026-10-21.md:348-353                        |
| 10-21       | exec route: measured, not adopted, never with M1-M3 | 9,655                           | 953       | bootstrap/compressor-exploration/LEVERS-2026-10-21.md:234-236, :360                  |
| 10-22       | c.py r0547 + M1-M3                                  | 9,887 / 9,890 (9,886 under NEW) | 721 / 718 | bootstrap/stage3/RESULTS-2026-10-22.md:85, :358-361                                  |
| 10-22       | progress lines                                      | 9,951 / 9,956                   | 657 / 652 | bootstrap/stage3/RESULTS-2026-10-22.md:358-365                                       |
| 10-23       | grey-padding b.py primer                            | 9,966 / 9,971                   | 642 / 637 | bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:4098; bootstrap/README.md:290-293 |
| 10-23       | first convergence, 383 chunks (204 + 179)           | 9,944 / 9,947                   | 664 / 661 | bootstrap/CONVERGENCE-2026-10-23.md:74-77, :232-233                                  |
| 10-23       | repair, second pass                                 | 10,052 / 10,055                 | 556 / 553 | bootstrap/stage3/RESULTS-2026-10-22.md:687                                           |
| 10-23       | repair, third pass                                  | 10,144 / 10,147                 | 464 / 461 | bootstrap/stage3/RESULTS-2026-10-22.md:788                                           |
| 10-23 night | re-run convergence, 390 chunks                      | 10,130 / 10,133                 | 478 / 475 | bootstrap/CONVERGENCE-2026-10-23b.md:41-51                                           |


What consumed space:

- The archive layer, +1,184 B [bootstrap/r3/arch/README.md:248]; the worker measured 1,183 B the same day [H2 t8 m0].
- The progress lines, +64 / +66 B [bootstrap/stage3/RESULTS-2026-10-22.md:358-365].
- The repair, +186 B [bootstrap/CONVERGENCE-2026-10-23b.md:47-51].

What freed space: the name search took 10,599 to 9,876 B [bootstrap/compressor-exploration/LEVERS-2026-10-21.md:348-353]. Without the name search, and with the progress lines, c.py's minified text alone is 10,681 B, 73 B over two pages [bootstrap/FINDINGS.md:181-184; bootstrap/stage3/RESULTS-2026-10-22.md:358-359].

Other points on the fill:

- The -14 and -22 B refactors were called moot "since stage 3 has 475 B spare" [AC t3 m16].
- One page would need -50 %, out of reach for any known compressor [bootstrap/compressor-exploration/LEVERS-2026-10-21.md:284].
- The owner: "less data means more redundancy. more blocks the encoder can replicate so the page is not empty..." [HM t14 m0].

Unmeasured since. No fill has been measured after the stage-4 swap. c.py's side of the swap is not built, and README describes c.py as it stands [bootstrap/README.md:270-276]. There are two estimates, both on the archive layer's 10-20 price: about 1,660 B spare [HM t207 m39] and about 1,500 B [AC t9 m4]. The exec route's about 950 B was measured on the 10-20 monolith, never with M1-M3. None of these was re-measured on today's c.py [ledger MAP.md:85-87; bootstrap/compressor-exploration/LEVERS-2026-10-21.md:360].

Fill-related proposals and their fate:

- The nine-arm strong2 combination, hard-coded in c.py, was put at about +950 B of R2, which would force a third page [AC t6 m29].
- A worker priced a self-unpacking preamble at 214 B of R2 instead of about 1,183 B. It was ruled for the future as ruling 61's option [HM t176 m0].

Any change to c.py reopens the convergence [bootstrap/CONVERGENCE-2026-10-23.md:17-19].

Beyond c.py's chunks: the header is in 15 bullseyes. Page q's leftover slots carry fourth copies of group q, once each, and the rest are white. A full group leaves 3 empty slots a page [bootstrap/R2-FORMAT.md:170-178]. Fourth copies are exempt from the slot guarantees [bootstrap/r2/gen.py:79-82]. The measured case behind the owner's words: before ruling 29, a short last page of 45 chunks left 435 of 615 slots white. After the cross-page rule, a 3-page payload measured 58 fourth copies and 0 white slots a page [SC t85 m0; bootstrap/REVIEW-2026-10-20.md:1633, :2331]. No count of fourth copies or white slots exists for the v3 pages [ledger MAP.md:90].

**8.3 Redundancy and error resilience.** By design there are three copies, copy k in row band k [bootstrap/R2-FORMAT.md:132-135]. At P = 2 the home page holds copies 0 and 2, at least 19 block rows apart, and the other page holds copy 1 [bootstrap/R2-FORMAT.md:136-147].

The placement is ruling 19's, on the owner's "feel free to hand craft block placing to maximize resilience, if the algorithmic approach is weak." [SC t76 m0; bootstrap/RECORD-2026-10-20.md:290-306]. The designed placement lost 0 chunks on every damage render at clean exposure, against 8 for the shuffle, and 2 against 18 at sigma 0.3 [bootstrap/RECORD-2026-10-20.md:302-305]. Rejected before it: column thirds, where a diagonal scratch took a chunk whole in simulation, and a seeded shuffle that reached a 6 mm strip [bootstrap/R2-FORMAT.md:241-247]. Until the amendment, a lost page lost its 204 chunks [bootstrap/R2-FORMAT.md:247-250].

The amendment came from the owner's question whether the blocks are mixed across the pages or each page holds only its own replicas [H2 t22 m0]. He then asked "randomize across pages and transpose locations of the same chunk differently?" and wanted the exact placement strategy before anything was built [H2 t23 m0]. He took the deterministic variant, "implement your variant." (ruling 29), and random pages were rejected [H2 t24 m0; bootstrap/RECORD-2026-10-20.md:620-651].

MEASURED on the design [bootstrap/R2-FORMAT.md:179-198, :209-211]:

- The narrowest straight strip touching all three copies is 46.30 mm (median 72 mm), or 44.9 mm counting each block's timing frame.
- The smallest disc touching all three has a radius of at least 79.9 mm.
- These figures hold through a stack of up to 13 pages.

So:

- A fold, or a strip under 46.3 mm, takes at most two copies.
- A disc under 159.8 mm across takes at most two copies, and one under 77.9 mm at most one.
- A vertical band under 35.1 mm, or a horizontal band under 69.6 mm, takes at most one copy.
- A torn corner needs legs over about 210 x 211 mm.

Not covered: a bent tear through the stack, two independent damages, and half of every page [bootstrap/R2-FORMAT.md:202-209]. Page loss was measured over every subset of pages. At P = 2 only losing both pages is fatal, because each page alone holds a copy of every chunk [bootstrap/R2-FORMAT.md:212-240, :261-262].

The half-page trade-off. If the left or right half of every page is lost along the vertical centre line, 9 or 10 indices of every group lose all three copies. A design with a copy on each side of the centre line reaches only 8.74 mm of strip [bootstrap/R2-FORMAT.md:202-209]. The record's wording, "a page torn on its vertical centre line", dates from before ruling 29 [bootstrap/RECORD-2026-10-20.md:309-314]. The sources disagree on its status. R2-FORMAT.md:206-208 calls the kept strip design "the owner's ruling". RECORD-2026-10-20.md:314 says "OPEN, the owner's ruling; the 46 mm design stands meanwhile", and docs/TODO.md:320-322 and the list of 11-02 hold it open [S4b t43 m8].

The CRC gates.

- The block CRC was bound to the header the night of 10-20, after a refuter mixed blocks of two payloads [bootstrap/R2-FORMAT.md:123-125].
- A block is accepted on the plain read or on any single-module flip. The minimum distance is 6, so a false accept needs five wrong modules; 0 were seen in 1.69 million trials, and any later read heals one [bootstrap/R2-FORMAT.md:372-380].
- No CRC-closed block decoded a wrong chunk on any instrumented capture [bootstrap/r2reader/axes/RESULTS-2026-10-22.md:323-324; bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:1776-1778].
- Payload identity is 48 bits (length + CRC-32); a wrong result needs a CRC-32 collision on the assembled data [bootstrap/R2-FORMAT.md:258-265].
- A false first header, about 1 in 2^20 per failing read, stalls the session until it is restarted [bootstrap/R2-FORMAT.md:330-347].
- On a near-white page, three of six partial frames gave no header alone (3 or 4 of the 68 bits wrong). They read once another frame had supplied the header [bootstrap/R2-FORMAT.md:341-345].

In-block error correction. No proposal of it for R2 was found. The QR question priced a Reed-Solomon decode (t = 15) at 471 glyphs, against the reader's CRC-plus-one-flip at 157 + 58 [bootstrap/r2reader/ideation/IDEAS-2026-10-22.md:522-528]. Syndrome decoding of the single flips was recorded as a speed idea, not shorter (+55 raw), and only noted [bootstrap/r2reader/ideation/IDEAS-2026-10-22.md:391-395].

On paper, 10-20. There were four phone photos of the 3-page stand-in payload (14,472 B, 557 chunks, not c.py), taken before the amendment. One leaf was shot in two halves: "Both halves close." [bootstrap/PAPER-2026-10-20.md:20-22, :34-45]. The record calls the run "evidence of existence, NO promotion" [bootstrap/PAPER-2026-10-20.md:10-12]. Every photo held every chunk of its page: bullseyes 15/15/9/6, chunks 204/204/149/149, with unread blocks only at page edges [bootstrap/r2reader/axes/DIAG-2026-10-22.md:363-381]. The photos were re-read in the 10-23b gate, and pools 1,2,3 and 1,2,4 still close at 557/557 [bootstrap/CONVERGENCE-2026-10-23b.md:116].

On paper, 10-23 and 10-26. c.py came back byte-exact from 300 dpi scans of the v2 and v3 pages [bootstrap/README.md:231-233]. The v2 print was made at 97 % (measured 96.3 %) and read, and the R2 pages are recorded as scale-free [docs/EXPERIMENT-LOG.md:8, :10]. Which two scans b.py was given is not stated [bootstrap/PAPER-2026-10-26.md:56-58], and PAPER-2026-10-26.md contains no b.py progress line.

In simulation, the v3 pages. In the e2e, b.py closed c.py from page 0 alone. The lower case showed 15@ 389/390 and 15@ 390/390, the upper case 15@ 390/390, and c.py equals the bundle [bootstrap/CONVERGENCE-2026-10-23b.md:112]. The 129-capture claims gate is not on the v3 content: the coverage that depends on c.py is only e2e's 390/390 and the scans [bootstrap/CONVERGENCE-2026-10-23b.md:114].

Everything else ran on stand-in pages, meaning pages of earlier stand-in payloads, not c.py. The walk is the reader's block-by-block traversal of the lattice from a bullseye [bootstrap/R2-FORMAT.md:355-361]. fix0 is the tie-break fix of 10-22 [bootstrap/r2reader/axes/DIAG-2026-10-22.md:7-20]. The results:

- The floor as measured on the 10-20 diet reader (ruling 15): 2 samples a module at sigma 0.45, or 1.5 at 0.4, and tilt within 10 degrees [bootstrap/R2-FORMAT.md:297-302, :312-322]. For the reader after the change set, 1.5 samples a module at sigma 0.40 closes in no text; the best was 602/609 [bootstrap/README.md:219-224; bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:704-734].
- The damage set: 16 of 16 frames alone [bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:2997].
- All 15 bullseyes ringed by blots: 0 blocks, where the reader of record reads 542 blocks / 484 chunks [bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:827-840]. The owner kept the ruled reader text: "okay. ruled text it is." (ruling 52) [bootstrap/RECORD-2026-10-20.md:1440; bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:910-929].
- One bullseye left: 14 of 32 renders give nothing, so the header is a single point of failure [bootstrap/r2reader/changeset/RESULTS-2026-10-22.md:1920-1937].
- One page of a 2-page payload closed alone only from a flatbed capture. One phone frame stayed 2 to 6 chunks short, and this was not re-measured after fix0 [HM t37 m11; ledger MAP.md:91].
- On the near-white page, 43 of 57 captures closed with the typed reader and 54 of 57 with the readable one [H2 t38 m7].

The owner's words. Ruling 15: "Simplify the reader. We need good enough recovery, not perfect." [bootstrap/RECORD-2026-10-20.md:225-229; SC t81 m2]. "envelope: proof will be when we actually take pictures. i think what you have is plenty robust." [SC t56 m0]. On all 15 bullseyes blotted: "like, ... is that even realistic ..." [HM t53 m0].

**8.5 Not in the record.**

- The fill of the revamped c.py.
- The fourth copies and white slots of the v3 pages.
- A phone photo of a c.py page, and one c.py page closing alone from a phone frame after fix0.
- Any damage, envelope or one-bullseye run on the c.py pages.
- Pages out of order, partial or damaged; a second printer or scanner; ageing [bootstrap/PAPER-2026-10-26.md:230-232].
- The variants on today's pages or on today's b.py, so the glyph savings are measured against an older text.
- Any print of a variant.
- The cost of V4's check and of the port fixes.
- A proposal of in-block error correction for R2 (the nearest records are in 8.3).
- The 57-capture set on the rewritten reader [docs/TODO.md:328-329].
- The owner's words on the sheets' look in this revamp, beyond the brief's sentence.
