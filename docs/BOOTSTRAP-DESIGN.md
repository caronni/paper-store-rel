# BOOTSTRAP-DESIGN — the deep-time preface (recovery without us)

**v0.1, 2026-07-10. Speculative design, zero print, NO format changes.**
Companion to DESIGN.md (R3 anonymity / R5 registry doctrine, §10.2 trilemma),
PILOTS-DESIGN (window code), FEC-DESIGN, FOUNTAIN-DESIGN. Provenance: a
4-agent design workflow run 2026-07-10 — format-kernel audit of
src/paperholo + docs (verified spot-checks below), hostile red-team
(23 failure modes, 9 circularity findings), independent rung arithmetic,
and a web-verified deep-time-precedent survey. MEASURED/ESTIMATE labels as
usual; everything here is design unless labeled MEASURED.

> **Status 2026-12-01.** THE BOOTSTRAP OF RELEASE 2: THE EXTREME RUN ON
> STAGES 1 TO 3 AND STAGES 4 AND 5, in simulation (the run of 2026-12-01;
> bootstrap/stage1/README.md, The numbers, 2026-12-01; bootstrap/stage3/,
> stage4/ and stage5/README.md, State, 2026-12-01). The owner, 2026-11-30:
> "do a full extreme run on stage 1/2/3 for minimal typing and optimal
> results. discuss your plan with me, ask questions, then execute." a.py's
> decoder d() counts by the counting rule 2497 (a weight's prior is 2, the
> count of the bit seen goes up by 4, the other count is cut to the
> smaller of itself and a ninth of itself plus 7; until 2026-12-01 the
> rule 1142: prior 1, up by 1, a quarter plus 2), taken over 1142 and the
> November study's 5557 by the typed total in three throwaway clones
> (section "Stages 1 and 2" below). Stages 1 and 2: a.py 21 lines, 743
> characters, its order tuple (0,1,2,3,4,6) spelled (*range(5),6); the
> data sheet 31 lines, 1,817 / 1,819 glyphs; typed 2,684 / 2,686 (from
> 2,692 / 2,693); b.py 3,512 B, the same bytes in both cases. The alternation (the
> reader's search, a.py's search and the joint re-lettering, repeated in
> laps) hands on the earliest lap with the best typed total, lap 1's
> state; the landing gate refused that state, because there the joint
> re-lettering still had one move, worth one exact bit and no typed
> character, and the gate takes a state as converged only when that step
> moves nothing. Lap 2's state, equal in the typed total and with no such
> move, was landed by hand; the copy-back's pick and the gate's test
> still disagree in the tools.
> Stage 3: make_c's full search (it
> rewrites c.py's text from the tree's c.py, the kept seeds and a fresh
> start, toward the fewest bits through cm2) under that b.py, nine starts
> in 20,051 s, two at a time with four workers each, the seed fe019f32's
> descent kept: c.py 15,262 B (8a35bc6a09cf3744…), through cm2 5,464 B = 211
> blocks of 1,230, 2,320 B spare, in both cases. The c.py of 2026-11-10,
> d0a6f4af83a28762…, needs 5,474 B and 212 blocks under the rule 2497. Lap 1's
> state led the same search (two starts at a time with two workers each,
> 21,722 s) to the same c.py byte for byte, so the landed state stays.
> A separate order tuple for c.py is not taken: it is written into b.py's
> reader and so typed on the data sheet; the cheapest saves 6 B for 14 more
> typed characters, the best saves 7 B for 15, 211 blocks either way.
> Stages 4 and 5 of that run were built on an export made on 2026-12-01
> under the tag release-2-export; the owner, 2026-12-01: "once 1-3 is
> done, run 4-5, with the analyzer light (which should now be easy) for
> stage 4." Stage 4: the 142-file tree, its
> analyzer cut to the five commands ladder, export-facts, union-base,
> close and merge-facts; d.py packed at the orders 0, 1, 2, 3, 5, 8, 12,
> 16 (d.py coded alone, with no primer, 3,917 B); the payload 201,321 B on 2 pages, 15,664 B under the
> 2-page line, holo3 byte-exact on both simulated variants; c.py closed
> the volume and d.py restored the 142 files, 1,788,147 B, in both cases.
> Stage 5: that export's 2,879 files, 64,038,146 B, as an ustar payload of
> 11,371,008 B, e.py 40,615 B; e.py's round trip on 8 jobs restored 2,879
> of 2,879 files, tree id and git checks OK. Its pages were made with the
> rows of that day, at A4-6mm, q 0.7: c2-cmy-r0850@52x36 for the HP M281,
> 11 pages; c2-cmy8-r0775x0850x0700@52x36 for the Xerox AltaLink C8245,
> 8 pages; c2-k-r0850@52x36 for the M281, K only,
> 21 pages; their simulated round trips through holo3:
> VERIFIED, K 27,094 of 27,018, cpu 1,420.9 s; VERIFIED, K 30,060 of
> 27,018, cpu 3,342.2 s; VERIFIED, K 26,862 of 26,859, cpu 3,793.3 s.
> The stage-1
> end-to-end check (a.py fed the data sheet with typing errors injected,
> through LF, CRLF and a terminal; b.py and the R2 pages checked) passes
> in both cases. The print set of that run is
> bootstrap/build/print/2026-12-01-0e167372/
> (print-2026-12-01.pdf ebcabc82840abe0b…, 3,879,509 B).
> Nothing printed.
> The figures of stages 4 and 5 and of the print set are those of the run
> of 2026-12-01. Release 2 carries these documents themselves, so its tree
> is not the tree of that run: a generation on release-2-export prints the
> first 8 hex of the release's own commit, read from git when the pages
> are built, in the stage-4 and stage-5 headers and gives stage-5 sizes of
> its own, while stages 1 to 3 and stage 4's payload are the same bytes
> (stage 4's payload does not depend on the commit: on 2026-12-02 the
> trial in a release checkout below, its tree cut from another commit
> than the run's, gave the payload cd3f4290c796, the run's; stage 4 made
> again the same day with the tools of commit e723c6ef, from the run's
> export, gave it too). Stage 5's pages are generated on the
> rows of release 2, set the day after that run.
> The stage-5 rows of release 2, at A4-6mm, q 0.7:
> c2-cmy-r0850x0775@52x36 for the HP M281, the two streams of the cmy
> family, hi at r0850 and lo, the stream that reads worse on that
> printer, at r0775; c2-cmy8-r0775x0775x0700@52x36 for the Xerox AltaLink
> C8245, its planes C and M at r0775 and Y at r0700; c2-k-r0850@52x36 for
> the M281, K only. For a payload of 11,371,008 B the planner gives 11, 8
> and 21 pages, as for the rows of 2026-12-01. The owner set them on
> 2026-12-02 in his review of the rungs (bootstrap/rebuild_v2.py, commit
> e723c6ef): "CMY8: r0775 / r0775 / r0700, M down only" (M from r0850 to
> r0775: in experiment 049 M was the weak plane on every reading chain,
> and on one block of page 7 it certified one-eighth as many tiles as C
> at r0775 at an equal or lower cell error), "CMY: take the weaker stream done 1." (lo from r0850 to r0775),
> "K: leave as is.".
> The release is read from git when a tool first needs one of its ids
> (bootstrap/release.py): the release repository is the checkout that
> holds bootstrap/ when its HEAD reaches an annotated tag named
> release-N-export (N digits), else the clone of the public repository
> under ~/src/ (by the name in release.json's field repo) when that is a git
> repository whose HEAD reaches such a tag; otherwise the release cannot
> be resolved, and a tool that needs it stops with one message. A tag is
> reached when its commit is HEAD or an ancestor of HEAD; a lightweight
> tag does not count. The release is the reached tag with the highest N:
> the commit it names, the tag object, the commit's tree, the tagger's day
> in the tagger's time zone, and the raw commit and tag objects as git
> prints them. The checks of 2026-11-08 are made on what git gives (the
> raw objects hash to the commit and the tag object, the tree line, the
> tag's object, type and tag lines and its date agree), and a tag that
> fails them stops the run. So a checkout of release-2-export carries
> itself; a checkout that has moved past the tag carries the tagged
> release and says on stderr how many commits HEAD is past it; a shallow
> clone of the tag works; a checkout that has release-N-export tags of
> which HEAD reaches none stops, and that clone is not tried.
> The private repository carries tags release-N, never release-N-export,
> so a checkout of it reads the release from that clone and
> says so in one line on stderr. Importing a module of bootstrap/ needs no
> release. The owner, 2026-12-02: "will
> release-2-export be able to regenerate stage-1 - stage-5 in its main if
> the commit id are read out at runtime? they don't need to optimize, they
> can use what we worked out now." From 2026-11-08 to 2026-12-02
> bootstrap/release.json spelled the release's ids, and two raw git
> objects of the release kept under bootstrap/stage5/git/ had to hash to
> them; on 2026-12-01 they were written by hand for the run of that day
> (commit 0e167372).
> On 2026-12-02 the chain was tried in a release checkout: the export of
> the private tree at commit e723c6ef, without bootstrap/test_release.py,
> made into a throwaway git repository under an annotated tag
> release-2-export. There the release reader (bootstrap/release.py) found
> that repository itself and its tag; the build of stages 1 to 3
> (stage1/chain_v2.py build) gave the run's values (typed 2,684, a.py
> 6372c4953e030372 upper, b.py 950eaf9998243517, the R2 payload 5,464 B,
> 211 blocks on 2 pages); the build of stage 4 (stage4/e2e_d.py all) gave
> the 142-file tree, d.ata 197,393 B and the
> payload 201,321 B, sha256 cd3f4290c796, on 2 pages, holo3 byte-exact on
> both simulated variants, its pages' PDF another file, since its header
> names the throwaway repository's commit; stage 5's export of the tag
> (stage5/export_tag.py) exported and checked the repository's own tag. Stage 5's pack, finish and round
> trip and the print set were not run there.
> Open threads: docs/TODO.md, section Bootstrap.

> **Status 2026-11-08** (superseded by the status of 2026-12-01 above as
> the tree's state; the close on paper it records stands). THE ALL-OUT RUN, in simulation
> (bootstrap/STAGE1-REVAMP-2026-11-06.md, "The all-out run, 2026-11-08"):
> stages 1 and 2 converged in four cycles of the reader's search, a.py's
> search and the joint stage, typed 2,692 / 2,693 on 31 data lines (from
> 2,736 / 2,738 in the print of 2026-11-07); make_c's seeded search under
> the converged b.py wrote c.py 15,257 B, 5,467 B through cm2, 211 blocks
> of 1,230; stage 4 re-packed at the searched orders, 201,817 B on 2
> pages; stage 5 made for three rows from one ustar payload of 9,703,936 B,
> c2-cmy-r0850 on 9 pages for the HP M281 and c2-cmy8-r0775x0850x0700 on
> 7 pages for the Xerox AltaLink C8245, both VERIFIED by holo3 on
> simulated 1200 dpi renders, and c2-k-r0850 on 18 pages for the M281, K
> only, VERIFIED the same way on 2026-11-08 evening (K 22,973 of 22,921,
> cpu 4,753.9 s). The
> chain's e2e passes in both cases. The print of stages 1 to 4 is built in
> bootstrap/build/sheets-run4/ (print-2026-11-08.pdf bfc0924d88140ca4…,
> six 1-bit pages, 3,878,775 B; the vector print print-2026-11-08-vector.pdf
> 524727ac… and the reading copy chain-2026-11-08.pdf beside it). Nothing
> printed (as of the afternoon; superseded the same evening: the owner
> printed the vector print, pages 1 to 4 at 69 %, pages 5 and 6 at 90 %
> and the stage-4 page once more at 100 %; a.py, b.py, c.py, d.py and d.ata were read back equal to
> the build, and the restored tree's receiver read the 90 % scan back to
> the stage-4 payload, so the chain of 2026-11-08 closed on paper;
> typed-11-08, docs/EXPERIMENT-LOG.md. c.py did not resolve the 90 % scan,
> bootstrap/stage3/FIRST-TILE-2026-11-08.md). Open threads: docs/TODO.md,
> section Bootstrap.

> **Status 2026-11-07** (superseded by the status of 2026-11-08 above as
> the tree's state; the close on paper it records stands). THE LOOP CLOSED TO THE RELEASE REPOSITORY: on
> 2026-11-07 the owner typed the stage-1 round's print (print-2026-11-06.pdf
> d856c9fe…, HP M281, typed-11-06), b.py and c.py read phone pictures of
> the bullseye and stage-4 sheets, and d.py unpacked the stage-4 tree; then
> stage 5 (bootstrap/stage5/, merged into main at 21d71f79), the release
> tag on 9 colour pages at c2-cmy-r0850@52x36, A4-6mm, q 0.7, printed on
> the HP M281 and scanned at 1200 dpi, closed by holo3 VERIFIED, and e.py
> restored paper-store-rel at tag release-1-export, checked against GitHub
> (experiments/047's appendix; docs/EXPERIMENT-LOG.md). The stage-4 sheets
> had closed from phone pictures before, on 2026-11-05. One typist;
> nothing promoted. Open threads: docs/TODO.md, section Bootstrap.

> **Status 2026-10-26** (superseded by the status of 2026-11-07 above). THE WHOLE CHAIN CLOSED ON PAPER: the owner printed
> the candidate print of record v3 (bootstrap/build/sheets/print-2026-10-23.pdf
> 4989446c…, 19 pages, the HP M281), typed the listing and the data sheet,
> and a.py, b.py and c.py came out sha-equal to the chain; c.py read 600 dpi
> flatbed scans of the archive pages, closed the volume on eight of fifteen
> and unpacked the release's 321 files (bootstrap/PAPER-2026-10-26.md). The
> release as unpacked does not run: its tree selection carries no data
> file and no requirements file (the open item under "R3 payload manifest"
> below). One print, one typist; nothing promoted. Open threads:
> docs/TODO.md, section Bootstrap.

> **Status 2026-10-23.** The rungs carry the stage names of ruling 34
> (bootstrap/RECORD-2026-10-20.md:908), each stage named by the program it
> yields: stage 0 the Plate; stage 1 the typed program a.py, from its
> listing; stage 2 the data sheet typed at a.py's prompt, which yields b.py;
> stage 3 the R2 (bullseye) pages, read from phone photos by b.py, which
> yield c.py; stage 4 the release, which c.py reads from scans of the holo
> archive pages. The R0 to R2 names and "Archive" are their former names.
> The Mid rung (R3 below) was retired by ruling 34 itself. The measured
> standing is the next section; the chain's index is bootstrap/README.md,
> its rulings bootstrap/RECORD.md.

> **Status 2026-10-18.** The typed rungs (R0–R2) were built in simulation on
> branch `ccr-200d7187-roznny` under `bootstrap/` (specs `bootstrap/R2-FORMAT.md`,
> `bootstrap/TYPED-STREAM.md`; measured record `bootstrap/RECORD.md`, since
> 2026-10-23 `bootstrap/RECORD-2026-10-18.md`, RECORD.md being the index; reviews
> `bootstrap/REVIEW-2026-10-18.md`). Amendments ruled that day and not yet folded
> into this text: a hand-typed stage-0 decompressor (cm2, 25 lines) is the one
> decoder at every rung, so R2 shrinks to one leaf and R3 to ~6; the hand-
> computed per-line sum of R1 is replaced by a typed 12-line checker with
> immediate feedback (MLX done by machine); CRC-32 is printed as its one-line
> definition only (no table); the Plate assumes Python-class computing and
> drops the from-zero primer and ASCII strips ("a different book"); the R2
> page is bullseyes + an alternating timing lattice every 17th row/column +
> 16×16 blocks of 2+26+4 bytes, 12-dot modules, 3 copies. **2026-10-19:** the
> typed rung is one 37-line program typed into a file (base-32 data lines with
> a 4-glyph check, 3,189 characters in all) plus a diet reader; see
> bootstrap/README.md and bootstrap/RECORD-2026-10-19.md. **2026-10-20:**
> R2-FORMAT v1 — the finder photographs the page in pieces: fifteen
> circular-ring bullseyes in the body carry the 68-bit header, every block its
> global chunk index under CRC-32, a designed placement guarantees three copies
> no straight strip under 46 mm can take; the loader is 29 lines with a
> big-integer rANS decoder (the typed data IS the coder state) and writes r.py
> = its definitions + the typed reader, which pools frames and pages and
> decodes the page's content to one file; 3,895 typed characters in all; the
> R2 payload is still a stand-in for the R3 reader (this section's "Payload"
> paragraph), three pages. The same afternoon the R3 rung got a candidate:
> a pure-Python, import-free monolith receiver for the archive's black-only
> c3-r0550 p100 row at source fraction 0.5 with a linear CM decoder and a
> tar unpacker, 2 R2 pages, restoring the 9.3 MB src/holo + docs tree from
> 15 archive pages in simulation (bootstrap/r3/). See
> bootstrap/RECORD-2026-10-20.md. The same evening the typed rung CLOSED
> ON PAPER: the owner typed a.py from the printed listing, entered the data
> lines by phone OCR, photographed the three R2 leaves with a phone (two
> turned, one in halves) and b.py came out byte-identical
> (bootstrap/PAPER-2026-10-20.md, experiments/047). One set; nothing
> promoted; the R3 pages are not printed (as of 2026-10-20; superseded:
> printed 2026-10-23 and closed on paper 2026-10-26, print-2026-10-23.pdf
> 4989446c…, bootstrap/PAPER-2026-10-26.md).

## State 2026-10-26 (measured; added 2026-10-26)

*2026-11-09: overtaken by the all-out run of 2026-11-08, the close on paper
of 2026-11-08 evening and the cards of 2026-11-08/09; kept as written. The
current state lives in the stage READMEs (bootstrap/stage1/README.md, The
numbers 2026-11-08; bootstrap/stage3/, stage4/ and stage5/README.md, State
2026-11-08) and in bootstrap/PIPELINE-REVIEW-2026-11-08.md, sections 8 to
12.*

- **On paper, 2026-10-26** (bootstrap/PAPER-2026-10-26.md,
  docs/EXPERIMENT-LOG.md): stages 1 to 4 in one run. a.py 28 lines, 798
  characters (826 B), 39 data lines, 3,289 typed (the build's count);
  b.py 4,487 B; c.py 24,176 B (`b4f7de22…`), all three sha-equal to the
  chain; b.py read the R2 pages from 300 dpi grey scans; c.py closed the
  1,648,660 B volume from eight 600 dpi scans (6,264 symbols of 6,260),
  SHA-256 `78d9a4b4…`, and unpacked 321 files. Ruling 37's 600 dpi holds;
  300 dpi cannot read the c3 row (1.5 px per cell).
- **On paper, 2026-10-23**: the v2 print; stages 1-3 closed byte-exact,
  archive page 03 did not decode, which led to c.py's repair (floor 2.0
  calibrated on the simulator; bootstrap/FINDINGS.md §15).
- **Stage 3 now**: c.py through cm2 10,130 / 10,133 B = 2 R2 pages, 478 /
  475 B spare (bootstrap/CONVERGENCE-2026-10-23b.md; ruling 67).
  *Amended 2026-11-03 (simulation; bootstrap/STAGE3-REVAMP-2026-11-03.md
  cards 5.2 to 5.6, converged once, 5.9; bootstrap/stage3/README.md):*
  c.py reads the two stage-4 pages, takes the payload apart into d.py and
  d.ata, prints the size and SHA-256 line and the instruction line, and
  stops; one volume expected; no archive layer, no payload.bin. b.py
  writes its slice b.py[:S2] in front of c.py (S2 3,944), which gives c.py
  the zero-state cm2 decoder d (no count; 413 characters, a.py's call
  `y=d(i,c)`) and the CRC-32 b; b.py's B2 check and N2 length gone. c.py
  20,992 B (`ffbeb888…`), through cm2 8,693 / 8,692 B = 2 R2 pages, 1,915
  / 1,916 B spare (upper / lower); a.py 786 characters, typed 3,258 /
  3,259, b.py 4,463 B. Not printed; the free-form resolution (card 5.8)
  open. *Amended 2026-11-04 (card 5.8, simulation and the real scans of
  the stand-in prints):* c.py asks for the scan file alone and finds the
  cell pitch in the image by a ladder of trial pitches, no dpi and no
  retry, walked outward from the page's edge estimate (the day's second
  build; the first ranked the rungs by the lock's coarse sweep, 20,802 B,
  8,653 / 8,650 B, 1,955 / 1,958 B spare), printing the estimate, the
  rungs that placed nothing, the lattice found and a map of the tiles
  held; c.py 22,265 B, through cm2 9,197 / 9,193 B, 1,411 / 1,415 B
  spare; not printed. *Amended 2026-11-05 (card 5.11 landed and
  converged, simulation and the real flatbed scans of the stand-in
  prints; bootstrap/stage3/LANDING-2026-11-04.md):* the reading was one
  lattice per page, each tile predicted from it; now the lattice is
  local: each tile is predicted from the lattice fitted over its placed
  neighbours within two tiles (the page's lattice where no such fit
  exists), so a keystone or a warp is followed tile by tile, and a tile
  that fails to decode is placed once more from the other lattice and
  decoded again, once. What c.py carries for the row changed: no LDPC
  table, the parity checks replayed from the construction draw (a key and
  35 skip counts, identical to holo's 14,611 entries); the AES keys, the
  BCH generator and the row's constants written as values, each asserted
  against its derivation by the generator; the second-volume machinery
  gone. c.py 15,462 B, through cm2 5,685 / 5,685 B, 4,923 / 4,923 B
  spare; a.py, b.py and the typed totals unchanged; not printed (the
  stage-1 QR codes are stale). *Amended 2026-11-05, evening (the owner's
  order; bootstrap/stage3/LANDING-2026-11-04.md):* c.py takes d alone from
  b.py's slice; its CRC-32 is its own copy of b.py's b() (zlib's, bit by
  bit), since b.py is to need no CRC code after the stage-2 revamp. c.py
  15,253 B, through cm2 5,583 / 5,582 B, 5,025 / 5,026 B spare; generated,
  the chain not re-converged.
  *Amended 2026-11-06 (the stage-2 revamp, simulation; bootstrap/STAGE2-REVAMP-2026-11-05.md,
  the landing):* c.py with its own CRC-32 runs under make_c with the residue
  b.py as primer, the pin on b gone; b.py writes c.py as b.py[:S2] + the
  decoded payload; the chain re-built on the v2 pages (step C). make_c ran
  once a round (round 1: 14,976 B, 5,648 B through cm2 = 218 blocks; round
  2: 15,260 B, 5,593 B = 216 blocks), its fixed-point run deferred to the
  stage-1 round; round 3's numbers are the working document's; not printed.
  *Amended 2026-11-07 morning (simulation; bootstrap/STAGE1-REVAMP-2026-11-06.md,
  "c.py from the seeded search"; bootstrap/stage3/README.md):* make_c
  starts fresh, from the tree's c.py and from past c.py texts kept in
  bootstrap/stage3/seeds/, sweeps each to convergence with swap moves, and
  writes the smallest when it beats the tree's; six starts in 25,903 s on 8
  workers, the oldest seed's descent kept. c.py 15,279 B, through cm2 5,470
  B = 211 blocks of 1,230, 2,314 B spare (from 14,930 B, 5,656 B, 219
  blocks at the stage-1 round's fixed point); the print built into
  bootstrap/build/sheets-c2/ (print-2026-11-07.pdf), not printed.
  *Amended 2026-11-08 (the all-out run, simulation; bootstrap/stage3/README.md,
  State 2026-11-08):* make_c's seeded search under the run's converged
  b.py (S2 3,062), seven starts in 30,706 s on 8 workers, the seed
  fe019f32's descent kept. c.py 15,257 B, through cm2 5,467 / 5,466 B =
  211 / 211 blocks of 1,230, 2,317 / 2,318 B spare; the chain's tuple
  kept over the exact optimum (3 B); the print built into
  bootstrap/build/sheets-run2/ and rebuilt the same day into
  bootstrap/build/sheets-run4/ (print-2026-11-08.pdf bfc0924d88140ca4…,
  the vector print 524727ac… beside it), not printed.
- **Stages 1 and 2 now** (2026-11-08, the all-out run, simulation;
  bootstrap/stage1/README.md, bootstrap/STAGE1-REVAMP-2026-11-06.md, "The
  all-out run, 2026-11-08"): the reader's search landed three times
  (-111, -10, -13 exact bits; the fourth moved nothing), a.py's search
  moved after each, the joint stage once (seven letter swaps, landed on
  both sides). a.py 21 lines, 743 characters; the data sheet 31 lines
  (23..53), 1,825 / 1,826 glyphs; typed 2,692 / 2,693 (from 2,733 / 2,740
  at the run's start); b.py 3,512 B, S2 3,062, code 8CCP; the orders
  (0,1,2,3,4,6) kept over the exact optimum (1 B); 211 blocks with the
  new c.py; the chain's e2e ALL PASS in both cases; the print in
  bootstrap/build/sheets-run4/ (print-2026-11-08.pdf bfc0924d88140ca4…,
  the vector print 524727ac… beside it), not printed.
- **Stages 1 and 2, 2026-11-07** (superseded by the bullet above;
  simulation; bootstrap/stage1/README.md,
  bootstrap/STAGE1-REVAMP-2026-11-06.md, its sections of 2026-11-07): the
  stage-1 round's a.py, data sheet and b.py of the print of 2026-11-07,
  typed 2,736 / 2,738, 211 blocks. The generators are prepared for the
  next end-to-end run: a.py's search decides by the exact typed total,
  every character counted, with the C mirror and remembered starts; a
  joint letter transposition across a.py and the reader (2,736 to 2,725
  upper, a proposal); the reader's search with swap moves and four order
  rewrite families (9,323 to 9,192 bits with the tail's z, 1,839 glyphs,
  measured, not landed). The tree's reader carries the tail's z (typed
  2,733 upper); the next run starts on the owner's go. The round's print
  of 2026-11-06 was typed on paper 2026-11-07 (typed-11-06).
- **Stages 1 and 2, 2026-11-06 evening** (the stage-1 round, simulation;
  bootstrap/stage1/README.md, bootstrap/STAGE1-REVAMP-2026-11-06.md, the
  round's section): a.py 21 lines, 743 characters, d() first with the
  bit-level history in one flat loop, the whole-file code as the last
  self-dump entry; the data sheet 32 lines, 1,865 glyphs; typed 2,736 /
  2,738 (from 2,794); b.py 3,508 B, d alone plus the reader; the orders
  (0,1,2,3,4,6) kept; c.py 14,930 B at make_c's fixed point, through cm2
  5,656 B = 219 blocks of 1,230, 2,128 B spare; the print built into
  bootstrap/build/sheets-stage1-round/; printed on 2026-11-06 evening and typed and photographed on 2026-11-07, typed-11-06 (experiments/047). The masks stayed out.
- **Stages 1 and 2, 2026-11-06 afternoon** (before the stage-1 round,
  simulation; bootstrap/stage1/README.md):
  a.py 28 lines, 786 characters, unchanged since the zero-state decoder of
  2026-11-03; the data sheet 32 lines, 1,880 glyphs; typed 2,794; b.py
  3,688 B; not printed. The stage-1 round's discovery, the levers measured
  on that text, the two competing decoder changes (Astra's bit-level
  history, -27; the Crinkler masks, -18 on the earlier text) and the
  sheets: bootstrap/STAGE1-REVAMP-2026-11-06.md. The chain's history by
  design space, the decoder's lineage and the Crinkler acknowledgement:
  bootstrap/GENESIS.md.
- **Stage 4, 2026-10-26** (superseded by the bullet below): c3-k-r0547-p100 at q 0.5, 15 pages for the 9.28 MB tree
  of commit 2115a595 (15 pages hold at most 1,655,012 B, the capacity
  planner). The release as unpacked lacks the LDPC tables and a
  requirements file and has flat names (bootstrap/FINDINGS.md §16).
- **Stage 4, 2026-11-02 (simulation):** the payload rebuilt as d.py +
  d.ata of paper-store-rel 9c906f86, 2 pages of the same row; the LDPC
  tables and requirements.txt in, paths restored; the tree rule the
  owner's of 2026-10-30 and 2026-11-01; not printed, c.py's side not built
  (bootstrap/stage4/README.md). Since 2026-11-03 the payload's header
  carries the cm2 orders d.py is packed at (1 byte n, the n orders, then
  the 2-byte length), so c.py carries nothing of stage 4; the build
  carries the backward elimination's winner on d.py, 0, 1, 2, 3, 5, 8,
  13, 16, and the payload is 201,522 B; stage4/orders_d.py now runs the
  exhaustive search (bootstrap/typed/orders_search.py), which finds 0, 1,
  2, 3, 5, 8, 12, 16, 35 at 3,904 B (-4 B), taken at the next re-pack.
  On paper since: the two pages closed from phone pictures on 2026-11-05
  (eight phone-camera DNGs, c_new.py) and on 2026-11-07 (two 50-Mpixel pictures,
  c.py, typed-11-06), the 201,522 B volume `3f96e581…` both times
  (docs/EXPERIMENT-LOG.md; experiments/047's appendix).
  *Amended 2026-11-08 (the all-out run, simulation; bootstrap/stage4/README.md,
  State 2026-11-08):* re-packed with the finder's readme in its words of
  2026-11-07, at the search's orders 0, 1, 2, 3, 5, 8, 12, 16, 35 (d.py
  cold 3,904 B, confirmed by the exhaustive scan): d.ata 197,901 B, the
  payload 201,817 B, 2 pages, 15,168 B under the 2-page line, holo3
  byte-exact on both simulated variants; not printed.
- **Stage 5, 2026-11-08 (simulation):** (bootstrap/stage5/README.md,
  State 2026-11-08) the tag export and the pack made anew (cm2), the ustar
  payload 9,703,936 B, e.py 40,701 B; e.py's round trip on 2 jobs
  restored 1,861 files, tree id and git checks OK. The headed pages of
  three rows at A4-6mm, q 0.7: c2-cmy-r0850@52x36 for the HP M281, 9 pages;
  c2-cmy8-r0775x0850x0700@52x36 for the Xerox AltaLink C8245, 7 pages,
  since the M281's colour route prints single-toner cells only. Both
  VERIFIED byte for byte by holo3 on ghostscript renders at 1200 dpi.
  The owner's third row, c2-k-r0850@52x36 for the M281, K only, 18 pages
  (print.pdf c607d49766dc1cd0…, 49,603,355 B; build/sheets-run4/MANIFEST.txt):
  its simulated round trip through holo3 VERIFIED on 2026-11-08 evening
  (byte for byte; K 22,973 of 22,921; cpu 4,753.9 s; stage5/README.md).
  Not printed; the row is the owner's call.
- **Not done:** the Plate (deferred by ruling 38); a second typist,
  printer or scanner; the promotion of v3 to the print of record. The
  release tree's selection law, listed here until 2026-11-07, is answered
  for d.ata since 2026-11-02 (docs/TODO.md, Stage 4).

## State 2026-10-23 (measured; added 2026-10-23)

*Superseded by the state of 2026-10-26 above; kept as written.*

*2026-11-09: the current state lives in the stage READMEs
(bootstrap/stage1/README.md, The numbers 2026-11-08; bootstrap/stage3/,
stage4/ and stage5/README.md, State 2026-11-08) and in
bootstrap/PIPELINE-REVIEW-2026-11-08.md, sections 8 to 12.*

Simulation on machine 1 unless it says paper; one set of leaves, one typist who
designed the chain; NO promotion.

- **On paper, 2026-10-20** (bootstrap/PAPER-2026-10-20.md, experiments/047):
  the owner typed the 29-line a.py of that print (826 characters) from the
  listing and its 48 data lines by phone OCR, 3,895 typed characters in
  about 40 minutes of keyboard time, every slip caught by the line checks;
  four phone camera photos of the three R2 leaves (two turned 90°, one in
  halves) gave stage 3's output byte-identical to the bundle. The R2
  content was then a stand-in.
- **Stages 1 and 2 now** (a.py and the data sheet): a.py 28 lines, 807
  characters (bootstrap/stage1/RESULTS.md), 805 with c.py as the content;
  with today's reader (the grey padding of ruling 59 applied,
  bootstrap/r2reader/changeset/RESULTS-2026-10-22.md §20) 3,326 / 3,325
  typed lowercase / uppercase on 40 data lines with the stand-in content
  and 3,319 / 3,318 on 40 data lines with c.py as the content (§20, part
  2); before it 3,335 / 3,335 with the stand-in and the reader of §19, and
  3,465 / 3,463 on 42 lines with c.py and the reader of ruling 52, from an
  export of a9826d37 (bootstrap/stage3/RESULTS-2026-10-22.md §6). Data
  glyphs uppercase in Andale Mono, the listing in Menlo (ruling 51).
- **Stage 3 now** (b.py reading the R2 pages): b.py's typed text 138
  lines, 3,781 characters (§20); its reads identical call for call to the
  ruled text on 129 captures through §19, and with the grey padding on 127
  of 129, the finder's threshold byte-identical and no chunk lost; every
  acceptance set passing, both photo pools of 2026-10-20 closing
  (changeset/RESULTS §17 to §20). The page: R2-FORMAT v1 as amended, 204
  chunks = 5,304 B per page, three copies on different pages.
  *Amended 2026-11-06 (simulation; bootstrap/STAGE2-REVAMP-2026-11-05.md, the landing):*
  the page is R2-FORMAT v2, 615 residue blocks a page, 1,230 distinct
  offsets, no header, no copies, no CRC in b.py; any N blocks close (217
  at step A), either page or each half alone. b.py is rendered from
  r2reader/reader_template.TEMPLATE; after round 1 of minification 113
  lines, 3,069 characters, typed 2,845 / 2,846 (from 3,258 / 3,259), after
  round 2 2,839 / 2,840; round 3 in the working document; not printed.
- **Stage 4 now** (c.py reading the archive pages): c.py 23,793 B, pure
  Python, no import, the receiver of the holo row c3-k-r0547-p100 at source
  fraction 0.5 with a strong2 decoder and a ustar unpacker, kept as built
  (ruling 61); 9,966 / 9,971 B through cm2 under today's b.py = 2 R2 pages,
  642 / 637 B spare (changeset/RESULTS §20, part 2; 9,951 / 9,956 under the
  b.py of a9826d37, stage3 §6); 321 of 321 files of the record's 9.28 MB
  tree byte-exact from 1,200-dpi simulated scans of its 15 archive pages,
  holo's own receiver verifying the same volume
  (bootstrap/stage3/RESULTS-2026-10-22.md §3, §6).
- **Python floor 3.11** (ruling 53).
- **Not done, as of 2026-10-23** (superseded except the Plate and the
  second typist: the convergence was reached (rulings 60, 67), the rebuild
  of record made print-2026-10-23.pdf 4989446c…, and that print closed on
  paper with 600 dpi scans of its archive pages on 2026-10-26,
  bootstrap/PAPER-2026-10-26.md): the full convergence of the three
  searches before the sheets, whose result is the candidate print of
  record v2 pending the c.py review (ruling 60; an interim sheet set of the
  chain after ruling 59 is under bootstrap/build/sheets/, changeset/RESULTS
  §20, part 2); the rebuild of record and the next print (the sheets of
  record and the paper-test set still carry the old reader); the Plate
  (deferred by ruling 38); any print or scan of an archive page at the
  r0547 row; the 600-dpi scan question of ruling 37; a second typist.

## The question

Assume the year ~3026. Finders hold a few bound volumes of our printed
output; the paper survived (or was recopied). They can recreate our
general technology — granted for this exercise: Python-class computing —
but paper-store itself must be rebuilt from the pages alone. What must the
first ~30 leaves of every bound volume contain so that the dense, anonymous
archive pages open?

The answer is a **four-rung ladder** bound into every volume, governed by
one law and carrying one non-speculative repo finding.

## The finding that is NOT speculative: the keystream liability

Every covert bit on a printed archive sheet flows through ONE function,
`modulation.rng` (src/paperholo/modulation.py:19-26):

    BLAKE2b(seed + label, digest_size=16) -> little-endian int
      -> numpy Philox key (no SeedSequence, counter 0)
      -> Generator.integers(...)

— pilot site offsets, pilot value scramblers, the payload keystream, the
LDPC H-construction, the fountain repair rows: all of it. And the
**normative spec of that stream lives outside the source tree**: it is
numpy's internal bounded-draw consumption pattern, where the `dtype`
kwarg forks the stream (the payload keystream is the one
`dtype=np.uint8` draw, modulation.py:36; everything else is default
int64). We already lived the failure once — the 012.3 phantom-payload
incident (`integers()` without `dtype=np.uint8`, pilots.py comment) *was*
the drifted-reimplementation rehearsal: clean-looking sheet, permanent
noise, no gradient to debug against. A finder holding the complete
printed source plus a semantics-drifted numpy regenerates the wrong
streams; because the PILOTS derive from the same function, acquisition
itself fails (the BCH gate rejects every hypothesis — there is no unkeyed
fallback, by design).

Fixes, in two halves:

1. **Non-breaking (spawned as a task 2026-07-10, separate session):**
   a pure-Python, numpy-free bit-exact reference of the whole chain
   (BLAKE2b keying, Philox-4x64-10, the exact bounded-draw rule per
   draw-form used in the codec) + pytest vs numpy byte-for-byte for every
   (seed, label, draw-form) actually used + checked-in golden vectors
   for the e016 volume seed. After this, the repo specifies its own
   scrambling.
2. **Format-axis (OPEN for the v1 src/paperholo stack only, user
   decision, layout_version bump; the holo v2 format that c.py reads
   already keys with AES-128, src/holo/core/keystream_spec.py):** the
   existing TODO at modulation.py:9 — swap BLAKE2b/Philox for per-cell-
   address AES-CTR, a construction whose complete spec fits on one
   printed page and is independently re-implementable from public
   standards. The bootstrap argument upgrades this TODO's priority from
   "standard crypto is nicer" to "the archive's readability by anyone
   who is not us depends on a printable keystream spec."

*Amended 2026-11-02, where half 1 stands:* the whole-chain reference was
delivered the day it was spawned (src/paperholo/keystream_ref.py,
2026-07-10, with tests/test_keystream_ref.py and the e016 golden vectors
in tests/golden_keystream_vectors.json); it restates Philox and the
codec's draw forms (the freeform-RLL sampler excepted, by its own
docstring) but still takes BLAKE2b from hashlib. For the LDPC
H-construction a re-derivation now lives in the tree, on public
standards and its own text: src/paperholo/ldpc_pure.py regenerates the
six frozen e-IRA mother codes on a construction path that imports
nothing — its own RFC 7693 BLAKE2b, Random123 Philox-4x64-10 in numpy's
framing, numpy's Lemire bounded draw for 0 <= low < high <= 2^32, the
frozen constants restated in its own text. Copied alone into an empty
folder and run under a bare `python3 -I -S` with no numpy, `--write DIR`
rewrote the six JSON tables byte-identically (measured 2026-11-02);
check() and tests/test_ldpc_pure.py (paperholo lane) pin it to
ldpc.build_code, the H_SHA goldens and both committed copies. ldpc.py
stays normative and the production construction; no codec path calls
ldpc_pure; not a format change. The pilots, the payload keystream and
the fountain rows are specified as far as keystream_ref.py goes, with
hashlib's BLAKE2b; half 2 stays OPEN.

**Corollary — R3 inverts under deep time.** The seed's absence from the
pages (anonymity, R3/R5) is a feature today and a single point of TOTAL
loss over centuries: an archive designed so pages read as noise without
the seed *is nothing but noise* if the seed dies. The volume descriptor
(seed, rate_id, compose spec, data_len — fountain.py VolumeSpec) must
exist as a designed, replicated, overt PRINTED object — the preface —
not as a registry row in a git repo. The preface is deliberately
non-anonymous; that is R3's bill coming due.

## The ladder (one-page core)

**The monotone law: nothing crosses the channel before its own
specification has crossed.** No seed, no PRNG, no compression, and no
external library (numpy is contraband until rung 3 delivers it) until its
source or spec is already in the finder's hands. Each rung is decodable
using only what lower rungs delivered, plus a stated minimum of
technology; each rung opens with a known-answer block whose expected
output is printed beside it (the "Voyager circle": a decoder that has not
reproduced the golden block does not proceed).

**Amended 2026-10-23** (ruling 34 of 2026-10-21: the stages are named by
the program each one yields, the former R-names in brackets; the Mid rung
retired, "we seem to be doing fine without it"). As built and measured:

| Stage (former name) | Leaves | Carrier | Measured content | Decoder | Gear |
|---|---|---|---|---|---|
| 0 Plate (R0) | 3 in the 10-18 draft, one ruled; deferred | typography | promise, CRC-32, key, conventions | eyes | none |
| 1 the a.py listing (R1 Listing One) | 1 listing | printed text, Menlo | a.py, 21 lines, 743 characters (the extreme run of 2026-12-01, the counting rule 2497; the same size in the all-out run of 2026-11-08; a 21-line a.py typed on paper 2026-11-07; v3: 28 lines, 798 characters, typed on paper 2026-10-26) | the finder, typing it into a file | any computer; Python 3.11 or later |
| 2 the data sheet (R1 Listing One) | 1 data sheet | printed text, Andale Mono uppercase | b.py, 3,512 B; typed in all, with a.py, 2,684 / 2,686 on 31 data lines (the extreme run of 2026-12-01; the all-out run of 2026-11-08: 2,692 / 2,693; the print of 2026-11-07: 2,736 / 2,738 on 32; v3: b.py 4,487 B, 3,289 on 39 data lines, CONVERGENCE-2026-10-23b.md) | a.py, typed at stage 1 | a keyboard |
| 3 the R2 pages (R2 Coarse) | 2 (for c.py) | 0.508 mm modules (12 dots) | R2-FORMAT v2 since 2026-11-06, 615 residue blocks a page: c.py 15,262 B through cm2 5,464 / 5,464 B = 211 / 211 of the 1,230 blocks, 2,320 / 2,320 B spare of 7,784 (the extreme run of 2026-12-01; the all-out run of 2026-11-08: c.py 15,257 B, 5,467 / 5,466 B, 2,317 / 2,318 B spare; the print of 2026-11-07: c.py 15,279 B, 5,470 / 5,472 B, 211 / 212 blocks); until then 5,304 B/page (v1), c.py 5,685 B through cm2, 4,923 B spare (2026-11-05, card 5.11; 9,197 / 1,411 on 2026-11-04 with the estimate, 8,653 / 1,955 that morning; 8,693 / 1,915 on 2026-11-03; 10,133 / 475 before) | b.py, from stage 2 | a phone camera (phone camera, 2026-10-20; 12-Mpixel phone JPEGs, 2026-11-07, typed-11-06) or a 300 dpi grey scan (2026-10-23, 10-26) |
| R3 Mid | RETIRED | | | | |
| 4 the archive pages (Archive) | 2 since 2026-11-02 (15 for the record's tree until then) | c3-k-r0547-p100, q 0.5 | ~110 KB/page; d.py + d.ata, 201,321 B since 2026-12-01 (201,817 B from 2026-11-08, 201,522 B until the readme's stage-5 step), which d.py unpacks to the 142-file stage-4 tree, its analyzer cut to five commands (the run of 2026-12-01, Status 2026-12-01 above; the 134-file tree of release 1 until then; until 2026-11-02 the release, the 9.28 MB tree as 1,648,648 B) | c.py, from stage 3 | flatbed, 600 dpi grey or more (closed on paper from 8 pages at 600 dpi, 2026-10-26; 300 dpi cannot read c3); since 2026-11-04 c.py takes no dpi (card 5.8), and of two real 300 dpi scans print c's reads, 762 tiles certified, print b's does not; since 2026-11-05 (the local lattice and its retry) print c's 300 dpi scan certifies 801 of its placed tiles; phone pictures closed the 2 pages on 2026-11-05 and 2026-11-07; 2026-11-08: the 90 % print's 600 dpi scan (2.709 px a cell) not read by c.py and read by holo3 declared at 540 dpi, the cause Scan.first_tile's exact 23 bits plus the page lattice's drift across a block, the fixes measured, BCH decoding inside first_tile the pick, not landed (stage3/FIRST-TILE-2026-11-08.md) |
| what stage 4 yields | (the payload) | | the paper-store tree | Python with its imports (ruling 40) | |
| 5 the release tag (an experiment, 2026-11-06, bootstrap/stage5/; no row ruled) | the rows of release 2, set 2026-12-02: for the payload of the run of 2026-12-01, 11,371,008 B, the planner gives 11 on cmy, 8 on cmy8 and 21 on K; the run of 2026-12-01, with the rows of that day, cmy at r0850 on 11 and cmy8 on 8, with K on 21, all three VERIFIED by holo3 on simulated renders (bootstrap/build/print/2026-12-01-0e167372); release 1: 9 on cmy, 7 on the three-width cmy8, 18 on K (2026-11-08, all three headed; all three read back byte for byte from renders, K on 2026-11-08 evening) | holo pages, c2-cmy-r0850x0775@52x36 for the M281 (its streams hi at r0850 and lo, the one that reads worse on that printer, at r0775), c2-cmy8-r0775x0775x0700@52x36 for the AltaLink (C and M at r0775, Y at r0700) and c2-k-r0850@52x36 (K only) for the M281, A4-6mm, q 0.7 (the rows of release 2, set by the owner on 2026-12-02, Status 2026-12-01 above; in the run of 2026-12-01 and for release 1 c2-cmy-r0850@52x36, both streams at r0850, and c2-cmy8-r0775x0850x0700@52x36, C r0775, M r0850, Y r0700) | paper-store-rel at tag release-2-export, the release read from git when a tool runs (bootstrap/release.py, since 2026-12-02); in the run of 2026-12-01 the export of that day, 2,879 files, as an ustar payload of 11,371,008 B (release 1: tag release-1-export, 1,861 files, 9,703,936 B since 2026-11-07; its printed sheets: 9,700,684 B) | holo3 from the stage-4 tree, then e.py | a colour flatbed, 1200 dpi (release 1 closed on paper 2026-11-07, holo3 VERIFIED, e.py restored the tag's tree) |

Pointers: bootstrap/README.md (per stage), TYPED-STREAM.md v3, R2-FORMAT.md
v2 (v1 until 2026-11-06), bootstrap/stage3/RESULTS-2026-10-22.md,
bootstrap/stage5/README.md; ~110 KB/page is ruling 25's
figure, the tree's size ruling 28's. The v0.1 table (then; historical, its
R3 Mid row retired by ruling 34):

| Rung | Leaves | Carrier | Net yield | Decoder | Minimum gear |
|---|---|---|---|---|---|
| R0 Plate | 2 (x2 copies) | typography | ~9 KB prose/tables | eyes | none |
| R1 Listing One | 3 | printed source text | ~8 KB, hand-typed | a keyboard, 4-6 h | any computer |
| R2 Coarse | 5 | 0.508 mm modules (12 dots) | ~7.0 KiB/page | the typed R1 program | any >=0.75 MP camera; or loupe + ~60 h |
| R3 Mid | 16-20 | 0.254 mm cells (c6) | ~37.7 KiB/page (duplicated) | R2's payload | ~300 dpi flatbed-class / 3 MP |
| Archive | the volume | c2/c3, anonymous | ~340 KB/page (MEASURED, e016) | R3's payload | 2400-4800 dpi precision scanner |

~30 leaves total; K-only carbon toner throughout (outlives dyes, carries
no MIC tracking dots — MEASURED 007.7/007.8: AltaLink K-only pages are
clean — and stays legible in IR on browned paper); blank versos (toner
blocking cannot ghost data onto facing pages); >=20 mm gutter and >=10 mm
trim margins (rebinding guillotines eat 5-10 mm/century); every leaf
carries an overt header (volume / rung / leaf n-of-m) because bindings
fail and leaves shuffle. On a 500-leaf bound volume: ~6% overhead.

*Amended 2026-10-23, the leaf count measured:* the Plate (three draft
leaves, one ruled), one listing leaf, one data sheet and two R2 pages, then
the archive pages, 15 for the record's 9.28 MB tree (ruling 44 of
RECORD-2026-10-20.md for the listing and the data sheet, which it calls
stage 1's leaves; stage3/RESULTS-2026-10-22.md for the rest). The bootstrap
itself is thus the Plate plus four leaves; the archive pages carry the
release.

Hash chain (Merkle, forward): the Plate prints the CRC-32 of Listing
One's text; Listing One's payload ends with the CRC of the coarse
payload; the coarse payload contains the hash of the mid payload; the mid
payload contains the hash of every archive volume. **Hash domains are
declared on the Plate: hashes cover payload bytes only** (a page cannot
contain the hash of itself — the red-team's fixed-point catch). The Plate
is certified by nothing but its worked examples and cross-copy
comparison, and says so. SHA-256 enters only at the retired Mid rung (as printed reference
code + FIPS vectors); below that, CRC-32 only — corruption down there is
accident, not adversary.

*Amended 2026-10-23, as built:* a.py asserts the 4-glyph Horner code of the
b.py it decodes; b.py asserts a baked CRC-32 (B2) of the c.py it decodes
(ruling 22); c.py checks the release volume's SHA-256 and the archive's
CRC-32. *Amended 2026-11-03:* b.py's B2 check and c.py's archive layer are gone
(bootstrap/STAGE3-REVAMP-2026-11-03.md cards 5.2, 5.3); the sheets' CRCs carry
the integrity, and a c.py that fails to compile means b.py and the sheets are
from different prints. The release's hash is to be printed in stage 0 (ruling 39, a
decision; the Plate is deferred and no leaf carries it yet; the stage-4
pages print `RELEASE <commit>` in their margin, not the hash, 0dfb3fed) and
baked into nothing below it, so the bootstrap stays fixed while the release
moves.
*Amended 2026-11-06:* the R2 page carries no CRC-32; each block is checked
by the prime 4294965721 and bound to nothing, c.py checks itself with its own
CRC-32, and a full set of another print decodes under the wrong primer
(bootstrap/R2-FORMAT.md v2; bootstrap/README.md).

## Stage 0: THE PLATE (formerly R0; 2 leaves, duplicated front + back matter)

*Amended 2026-10-23:* the Plate assumes Python-class computing and is ruled
cut to one leaf, the cut not yet made (rulings of 2026-10-18,
bootstrap/RECORD-2026-10-18.md, "OWED (cut not yet made"); CRC-32 is its
one-line shift register, no table. It is DEFERRED until stages 1 to 3
are fixed (ruling 38); the 10-18 draft is bootstrap/plate/. The from-zero
material below (the counting primer, the dot rows, the binary strips beside
each ASCII glyph, hex as sixteen rows) was ruled out on 2026-10-18 ("a
different book"); the one-leaf target is the promise, the premise, the 8x8
proof, how to type, CRC-32 with its vectors, the R2 paragraph, the key and
care.

Pure typography, ~72 chars x 63 lines/leaf (~4.5 KB text-equivalent
each). Ordered: promise, then proof, then conventions — the red-team's
bluntest finding is that the SOCIAL failure is fatal: a finder who cannot
see within minutes what is inside and that the method works shelves the
book as decoration.

1. **Promise:** what the archive contains and how many bytes; the effort
   ladder stated plainly ("one hour: 64 marks by pencil; one day: a
   200-line program; one week: everything; fragments the size of a
   fingernail carry their own address").
2. **Proof:** an 8x8 golden block at 1 mm modules, decoded step by step
   beside it (marks -> binary -> numbers -> letters). Hand-reproducible
   in minutes; doubles as the imaging self-test ("if this block fails,
   fix the light, not the code" — specular toner gloss under flash reads
   as white).
3. **Grounding, in dependency order:** the 100 mm scale bar defines
   length (print 2362 dots at 600 dpi and STATE the true 99.992 mm —
   the bar is the unit's definition; ratios over absolutes, paper
   breathes +-0.5%). A counting primer grounds numerals — rows of dots
   beside each digit glyph, positional notation by worked grouping, hex
   as sixteen rows — because the bar grounds length and *nothing else
   grounds "7"*. Then the 128-entry ASCII table: glyph, decimal, and an
   8-mark binary strip per row (triple self-stating; slashed zeros,
   distinct case forms), closed by a printed digits-bearing pangram
   whose CRC is given, so glyph->byte is testable end-to-end.
4. **Conventions:** ink=1 (pictogram), raster arrows drawn ALONG the
   golden block's read path, MSB-first bytes — plus the 16-hypothesis
   trial table (8 dihedral orientations x 2 polarities) as pictograms:
   bit-sense and mirror ambiguity resolved by mechanical trial, no
   language needed.
5. **CRC-32, fully specified:** poly 0x04C11DB7 (reflected form
   0xEDB88320), init 0xFFFFFFFF, final xor 0xFFFFFFFF; a complete
   bit-level trace of a 2-byte example (every shift shown), the 256-entry
   table in hex, three vectors including crc32("123456789") = 0xCBF43926.
   Table AND trace: a wrong implementation gets a gradient, not a red
   light.
6. **THE KEY:** the volume seed in hex (e016: 24 bytes,
   `paper-store/exp016-arch3`), on both Plate copies and nowhere else,
   with the sentence explaining that the dense pages are noise without
   it — deliberately — and that this line is the price.
7. **Custodial directive:** dry, dark, cool; no adhesive repairs; COPY
   this bound volume and verify the copy against the golden block. The book
   crosses ten centuries as ~5 generations of copies, not as one miracle
   of paper. Damage advisory (3 lines): mirror ghosts are facing-page
   transfer — decode the sharp-edged original; browned paper: carbon
   marks reappear under raking/transmitted/IR light; corner targets are
   redundant, any 2 of 4 suffice.

## Stages 1 and 2: the a.py listing and the data sheet (formerly R1, LISTING ONE; 3 leaves in v0.1, now one listing and one data sheet; the program you type)

*Amended 2026-10-23, as built:* one 28-line program a.py, 807 characters,
typed into a file, printed in Menlo with every space a middle dot; it checks
itself by printing a 4-glyph Horner code per line for comparison with the
listing's margin, then takes a data sheet of base-32 lines (60 glyphs + 4
check glyphs, uppercase, Andale Mono) and decodes them with a big-integer
rANS decoder into b.py. No indent digits, no mod-997 sum: the listing's
codes are computed by the program and compared by eye with the margin, and
each data line is checked by the program as it is typed. Spec: bootstrap/TYPED-STREAM.md
v3; numbers: bootstrap/stage1/RESULTS.md and changeset/RESULTS §19.

*Amended 2026-11-06 (the stage-1 round; bootstrap/STAGE1-REVAMP-2026-11-06.md,
bootstrap/stage1/README.md):* a.py is 21 lines, 743 / 744 characters
(upper / lower): the decompressor d() first, with the bit-level history in
one flat loop, the line check after it, the whole file's code as the
self-dump's last entry; the data sheet 32 lines (prompts 23 to 54); typed
2,736 / 2,738 in the print of 2026-11-07. The 21-line a.py was typed on
paper on 2026-11-07 (typed-11-06, docs/EXPERIMENT-LOG.md). The paragraph
of 2026-10-23 above is kept as written.

*Amended 2026-11-08 (the all-out run, simulation;
bootstrap/STAGE1-REVAMP-2026-11-06.md, "The all-out run, 2026-11-08"):*
a.py is 21 lines, 743 characters in both cases; the data sheet 31 lines
(prompts 23 to 53), 1,825 / 1,826 glyphs; typed 2,692 / 2,693; b.py
3,512 B. The paragraph of 2026-11-06 above is kept as written.

*Amended 2026-12-01 (the extreme run, simulation; bootstrap/stage1/README.md,
The numbers, 2026-12-01; commits 47e8b04d and 7be2248d):* a.py is 21 lines,
743 characters in both cases; its order tuple (0,1,2,3,4,6) is spelled
(*range(5),6). Its decoder d() counts by the counting rule 2497 since
2026-12-01, the rule 1142 until then. For each order of the tuple d()
keeps a pair of counts, one per bit value, for the context it sees. The
weight of a bit value is the prior plus, over the orders, that value's
count shifted left by the order's place in the tuple, one place more when
the other count of the pair is 0. When the bit is known, the count of the
bit seen goes up by a step, and the other count is cut to the smaller of
itself and a fraction of itself plus a constant. Under 2497 the prior is
2, the step 4, the cut min(c, c//9+7); under 1142 the prior was 1, the
step 1, the cut min(c, c//4+2). In a.py, upper and lower alike, the two
lines read `m=[2+sum(b[y]<<g+(b[~y]<1)for g,b in enumerate(b))for
y in[0,1]]` and `for s in b:s[x]+=4;s[x-1]=min(s[x-1]//9+7,s[x-1])`. Every
stream d() decodes was coded under the same rule: the data sheet's
number, the bullseye pages' payload and stage 4's d.py block. Under
another rule the weights differ, so the same number decodes to other
bytes: a print made under the rule 1142 cannot be read by an a.py of the
rule 2497 (commit 47e8b04d), and for the same reason a print made under
2497 cannot be read by an a.py of 1142. The rule was chosen by the typed total, the owner's key, in
three throwaway clones with the same tools, the alternation of the
reader's search, a.py's search and the joint re-lettering: 1142 went from
2,692 to 2,691 typed (upper case), the November study's 5557 (prior 5, step 5, cut
min(c, c//5+7); bootstrap/astra-ultra-extreme-cm2-search.md) from 2,689
to 2,686, 2497 from 2,686 to 2,684; the upper-case a.py was 743
characters under all three (the lower-case one 744 under 5557). The data sheet is 31 lines (prompts 23 to 53), 1,817 / 1,819
glyphs; typed 2,684 / 2,686; b.py 3,512 B, the same bytes in both cases.
The paragraph of 2026-11-08 above is kept as written.

~200 lines (~8 KB) in OCR-B, one statement per line, in a deliberately
tiny Python subset: NO imports at all, no floats, no negative modulo,
explicit while loops — written so it degrades into executable pseudocode
if Python-the-language is lost (a printed 12-rule semantics annex covers
indent-as-block, integer division, case sensitivity, evaluation order).

The proven channel is COMPUTE!'s MLX (1983-88): humans move kilobytes
through their fingers reliably IFF errors are caught per line. Margin
per line: line number + **hand-computable position-weighted checksum**
(sum of i x codepoint mod 997 — position-weighted because MLX's first,
position-insensitive checksum passed transpositions and had to be
revised), with one line hand-worked on the Plate. This breaks the
circularity the red-team caught: if margin checksums were CRC-32, the
finder would verify their typed CRC implementation with checksums only
that implementation can check. CRC-32 certifies the whole file only
after the CRC routine itself passes the Plate's printed trace. Python's
invisible-whitespace hazard: the **indent depth is printed as a leading
digit on every line** — whitespace transcribed as data. Honest typing
estimate, printed: 4-6 hours.

What it does (~170 lines, budget-audited): read a CONSTRAINED PGM P5
(maxval 255, no comments, single separators; complete 4x4 example
printed as hex beside its picture — constrain, don't describe); find
2-of-4 corner bullseyes; affine from 3 corners (full homography blows
the budget — the coarse pages instead print the requirement "press flat
under glass"); re-center every row between the two vertical perimeter
clock tracks (~20 lines — this is what actually absorbs warp and lens
distortion); global threshold from the bullseyes' own ink/paper
samples; nearest-neighbor sampling; majority-of-3; CRC per block; emit
bytes.

## Stage 3: the R2 pages, read by b.py (formerly R2, COARSE pages; 5 leaves in v0.1, now 2)

*Amended 2026-10-23, as built:* bootstrap/R2-FORMAT.md v1. The module stays
12 dots; the grid is 358 × 511 modules in 21 × 30 blocks; fifteen
circular-ring bullseyes in the body replace the four corner bullseyes and
carry the header; each block has a global chunk index and a CRC-32 bound to
the header; three copies per chunk on a designed placement and on different
pages; 204 chunks = 5,304 B per page. b.py reads phone photos, whole pages
or parts. The payload is c.py, 2 pages, not the ~30 KB mid decoder below.
*Amended 2026-11-06 (bootstrap/R2-FORMAT.md v2; bootstrap/STAGE2-REVAMP-2026-11-05.md):* the
module, grid, timing lattice and bullseye rings stay; the bullseyes carry no
header, their 79 edge modules white; each of a page's 615 data slots holds a
residue block (a 2-byte offset c, the payload modulo 2^208 - c in 26 bytes, 4
check bytes making the block divisible by the prime 4294965721), bound to
nothing; no chunk index, no copies; the 1,230 offsets pairwise coprime; any
N = ceil((bits + 128) / 208) distinct blocks write c.py under the 128-bit
guard, from either page or half a page; the progress line is `9@ 150`.

Module = 12x12 engine dots = 0.508 mm — sized against OUR measured
morphology (the luxury no other deep-time project had): 12x above
isolated-dot death, 4x above the <3-dot white-closure floor, edge gain
at 3% of module width (MEASURED floors, exp 001). Grid 360x520; furniture
= 4 bullseyes (13x13) + perimeter clock track + 1 header row = 2,792
modules; 3x repetition with the three copies in different page thirds
(damage is spatially coherent across neighboring leaves AND page
positions — duplicates get position TRANSPOSITION and maximal leaf
separation); 64-byte blocks + CRC-32. **Net 7,168 B/page ~= 7.0 KiB**
(honest accounting; the first sketch's ~8 was 15% optimistic). At 12-dot
modules the error regime is damage-dominated, not channel-dominated, so
majority+CRC genuinely suffices — no correcting code needed at this rung.

Capture: 2 samples/module = 100 samples/inch = a 0.75-megapixel
photograph of the page — any camera that will ever exist again; a
50-spi-class device shoots 2x2 overlapping quarters. **Advertised
zero-camera floor** (one printed sentence): 0.508 mm sits ~7x above
naked-eye acuity; ruled overlay + ~1.5 bit/s sustained = ~12 h/page,
~55-60 h for the rung (ESTIMATE) — brutal, finite, and its entire job is
to exist. Cross-copy visual comparison stands in for CRC until any
computer exists.

Payload (~30 KB over 5 leaves): `mid_decoder.py` (~25 KB, **pure Python
— numpy has not crossed yet**; the red-team killed "numpy allowed" here
as a monotone-law violation), the mid-format one-page spec, the ASCII
table repeated as bytes (printed self-check), the hash of the retired Mid rung's payload.

## R3: MID pages (16-20 leaves), RETIRED by ruling 34 (2026-10-21)

*Amended 2026-10-23:* retired by ruling 34 of 2026-10-21 (the owner: "we
seem to be doing fine without it"). c.py, the program of stage 3, rides on
the two R2 pages and reads the archive pages of stage 4 directly: the
archive's own black-only row c3-k-r0547-p100 at source fraction 0.5, with
holo's LDPC, BCH addressing and fountain in place of this section's
RS(255,223) and duplication. The text below is kept as the design of
2026-07-10.

Cell = 6x6 dots = 0.254 mm (c6 — 2x the proven c3 cell; design-point raw
BER 0.2-0.5% ESTIMATE, bracketed by MEASURED c4 0.4-1.4% and c6 ~0-0.35%,
exps 007.6/007.1). Grid 720x1040, 8-cell frame -> 704x1024 data cells =
90,112 raw B/page. Overt border + bullseyes + tick marks every 32 cells:
+-0.5% hygroexpansion is 3.6 cells cumulative across 720 — per-tick-span
resampling is MANDATORY, a global affine cannot hold this pitch
(MEASURED distortion class, exp 001/002.0b).

**The forced correction (the one real trap in the first sketch):
CRC-only + duplication is dead on arrival at this pitch.** At 0.2% raw
BER a 128-byte CRC block survives with p = 0.998^1024 ~= 13% -> 87%
per-copy block failure. A correcting code is REQUIRED: interleaved
RS(255,223) t=16 over GF(256), depth-8 byte interleave (foxing bursts),
4-byte CRC inside each codeword (219 user + 4 CRC + 32 parity). At the
design BER: lambda ~= 4.05 byte-errors/codeword, P(>16) ~= 1.3e-6 —
clean. An RS decoder (GF tables + Berlekamp-Massey + Chien + Forney) is
~200 lines inside mid_decoder's 25 KB budget, and stays monotone: it
arrives as printed source, decoded by a rung that needed only majority
votes. 353 codewords/page -> 77,307 user B single-copy; every block on 2
well-separated leaves -> **net 38,653 B/page ~= 37.7 KiB**. Payload
~600-650 KB -> 16-20 leaves (duplicate only the decoder-critical core if
20 offends: ~14 leaves). Each R3 leaf carries a resolution/moire
self-test wedge with a printed pass rule — a photographed (not scanned)
page can sit at a silent alias floor, exactly our pn1200 24-31%
experience (MEASURED, 007.1/007.6).

**R3 payload manifest** (what must cross; sizes MEASURED 2026-07-10):
- the complete src/paperholo tree + DESIGN/PILOTS/FEC/FOUNTAIN/LAYERS
  docs = 535,386 bytes (19 source files + 5 docs, `wc -c`);
- the pure-Python keystream reference + PRINTED golden vectors (first
  256 keystream bits for (volume seed, plane K, page 0); the BLAKE2b
  digest of the seed; one pilot tile's codeword before/after scramble;
  one decoded LDPC tile) — so a rebuilt stack is testable stage by
  stage against ink;
- vendored pure-Python fallbacks for the scipy calls in
  acquire/place/ldpc (fftconvolve, ndimage labeling, sparse matvec —
  ~50 lines each) + an environment dossier (exact versions, IEEE-754
  binary64 stated);
- the format registry WITH seeds (formats.py rows — the seeds' first
  legal machine-readable appearance: the full source has now crossed);
- the measured-channel dossier: what 21st-century laser engines did to
  dots (isolated-dot death, white closure, edge gain, scanner comb,
  hygroexpansion). The finder decodes through OUR channel; our channel
  facts are part of the format.

*Amended 2026-10-26, an OPEN design item: the release tree's selection
law.* (Answered for the new payload 2026-11-02: bootstrap/stage4/README.md,
Rulings.) What crosses at stage 4 is the tree T1 (bootstrap/r3/arch/trees.py:
`src/holo/**/*.py` + `docs/**/*.md` without docs/archive/ + CLAUDE.md, at
commit 2115a595; 321 files, 9.28 MB, 1,648,648 B by strong2, 15 pages).
On paper (2026-10-26) the release restored byte-exact and DID NOT RUN.
NEW on paper: the selection takes no non-.py file under src/holo, so the
twelve LDPC code tables (JSON, six under src/holo/core/ldpc/data and the
same six under src/holo/receiver/lib/ldpc_data, 161,840 B) are missing
and holo3 dies at import; and c.py writes flat names. KNOWN (ruling 40:
holo3's imports are not in the tree; the release "magically has all
imports") and met in practice on 10-26: nothing names the packages and
versions to install (no requirements file). This manifest's own premise,
an environment dossier with exact versions, was not carried into T1. The
law owed is the owner's ruling; ruling 41 in full
(bootstrap/RECORD-2026-10-20.md:978-982): "The tree is "the paper-store /
holo release", to be ruled eventually; for now think paper/src, "but it
will be more" (the readable sources of stages 1–3 do not travel in T1
today: bootstrap/ is not in it). Speculation recorded as such: a stage 4
in cmy8-r0850x0775x0700 to carry a lot more data." Three choices: every
tracked file under src/holo (+164 files, 9,746,575 B; ESTIMATE ~26
pages), src/holo with its data directories only (+12 files; ESTIMATE 16
pages), or all of src/ (438 files, 15,080,318 B at 2115a595; not sized);
plus requirements.txt
with the venv recipe of its header, and whether the receiver's docs,
bootstrap/'s readable sources and analyzer/ travel. Any choice is a new
container and new stage-4 pages; c.py, being content-independent (ruling
39), and stages 1-3 do not move (bootstrap/FINDINGS.md §16; docs/TODO.md,
Bootstrap).

After R3 the finder runs acquire-v2 blind, the pilots hand them absolute
addresses, the fountain absorbs every leaf the centuries ate, and the
chain closes byte-exact — the same 361,833-byte certification of run
016.2, executed a millennium late.

## The irreducible format kernel (what R3 must convey; audited + spot-verified)

(For holo format v1, `src/holo`, the generator-side statement of this
kernel is `docs/PRINTED-FORMAT.md`, 2026-09-13: its §0 sorts every claim
into convention, math, algorithm, generated-then-pinned or opaque pin, and
its §14 lists what a second generator must not invent. The list below is
paperholo's.)

Facts a from-scratch decoder cannot re-derive (format axis; everything
decoder-axis — orientation search, warp tracking, detection, LLRs — is
re-derivable and needs nothing printed; the BCH gate arbitrates
hypotheses exactly as designed):

- **Master PRNG** (modulation.py:19-26): BLAKE2b-128(seed+label) ->
  LE int -> Philox key -> Generator; PLUS numpy's per-dtype bounded-draw
  consumption (uint8 draws buffered per 64-bit word; int64 not). The
  payload keystream is the one dtype=np.uint8 draw; label =
  bytes([plane]) + page_le32, plane index = 'CMYK'.index -> K=3.
- **Pilot sites p60b6** (pilots.py): label b"pilot-sites-v2" (SHARED by
  v3 — no v3 site label, contract), off = integers(0,6,(10,10,2)) at
  default dtype; site raster s = by*10+bx; period 60, block 6, 100
  sites/tile, density 1/36.
- **Pilot values**: BCH codeword XOR ks_P, label b"pilot-values-v{2,3}"
  + b"/" + plane letter; the v3 label IS the format identity (no
  version/plane fields printed — R5 implicit signaling; wrong hypothesis
  = coin flips, MEASURED 0/200k FA).
- **BCH v3**: GF(2^7) prim poly 0x89, n=127 k=50 t=13, roots
  alpha^1..26, shorten 27 -> (100,23), d>=27, systematic (parity
  x^0..x^76, message x^77..x^99), bit i = coeff of x^i; g(x) DERIVED,
  not stored. v2 = (127,64,t=10) -> (100,37), e011 only (never printed).
- **v3 message**: 23 bits MSB-first = [18-bit flat counter][5 zero pads,
  reject gate]; c = page*tiles_per_page + ty*tiles_x + tx; tile geometry
  (tiles_x, tiles_per_page) is a format-descriptor constant, NOT
  recoverable from a fragment.
- **Composition** (compose.py): cell = cell_dots^2 solid dots (kron),
  ink=1; field top-left (230,178) dots on the A4 600-dpi grid (not
  load-bearing for decode — pilots give absolute addresses); payload bit
  i <-> i-th non-pilot cell in C-order raster, XOR keystream at ABSOLUTE
  cell coords. Formats: kcell-c3 (2220,1500), kcell-c2 (3300,2220).
- **LDPC** (ldpc.py, normative docstring): e-IRA QC, n=4096, Z=64,
  derived deterministically from seed b"ldpc-v1/<rate_id>" + label
  b"eira-H/restart<R>" — volume-seed-INDEPENDENT public constants;
  Fisher-Yates row perm + greedy per-column draw (2 draws/attempt, every
  rejected attempt still consumed its draws), tap-gap/4-cycle/row-load
  rules, heavy columns first (0.30, deg 10/8/6), dual-diagonal
  accumulator, I(s)[a,b]=1 iff b=(a+s)%Z. Ladder k = {2240, 2560, 2880,
  3200, 3520}; as code whose construction path imports nothing:
  src/paperholo/ldpc_pure.py (2026-11-02, see the finding). Tile
  framing: 64x64 cells incl. partial edge tiles;
  shortened slot = off-page or pilot site; shorten-map position rule
  (descending {k-1..} for shortened, ascending complement for
  transmitted); CRC-32 = zlib.crc32 over MSB-first packed payload,
  emitted 32 bits MSB-first.
- **Fountain** (fountain.py): symbol = interior tile's first S user
  bits (S = min interior cap); geometric ESI t = page*n_interior +
  local, block = t mod n_blocks, i = t // n_blocks; source rows = unit
  vectors, repair row = integers(0,2,K_b) at default dtype, label
  b"fountain-v1/row/" + block_le32 + i_le32 from the VOLUME seed;
  bytes<->bits via MSB-first unpackbits.
- **Endianness rules**: integers inside PRNG labels LE; bit-packing
  MSB-first; BCH polynomial domain LSB-first (bit i = x^i); LDPC restart
  counter decimal ASCII. A wrong endianness anywhere forks a BLAKE2b
  digest and fails silently and totally.
- **Volume descriptor**: (n_pages, data_len_bytes, seed, ldpc_rate_id,
  compose_spec). Never on the data pages. THE PREFACE IS ITS HOME.

## Deep-time precedents (what each contributes; web-verified 2026-07-10)

- **Long Now Rosetta Disk**: the magnification gradient IS the
  instruction manual — each readability rung physically points at the
  next. Our ladder is its digital descendant.
- **GitHub Arctic Code Vault**: spec + retrieval-software source ride
  every reel in human-readable frames — right idea; thin bridge (no
  graded rung between readable spec and dense frames). Our stages 1 to 3 are
  that bridge.
- **Westinghouse 1939 Book of Record**: replicate the KEY wider than
  the payload (3,000+ library copies); treat natural language as a
  decaying channel. Our Plate duplication + custodial recopy directive.
- **Crypt of Civilization**: shipped physical readers (and a language
  teaching machine) — machines seize; ship the machine as information.
  Our stages 1 and 2 are the reader, as text.
- **Voyager record cover**: units from physical invariants + the
  first-decode-is-a-circle known-answer test. Our scale bar + golden
  blocks at every rung.
- **Sandia/WIPP markers (SAND92-1382)**: graded message levels I-IV,
  each complete at its own complexity — the rhetoric inverted (they
  repel, we invite).
- **Memory of Mankind**: separate the pointer from the payload;
  replicate the pointer cheaply (ceramic tokens). Our Plate = the token.
- **Cauzin Softstrip**: a dead 1980s paper barcode was decoded in 2021
  from flatbed scans BECAUSE the printed format documentation survived —
  the direct existence proof for this whole document.
- **COMPUTE!'s MLX**: kilobytes through human fingers work IFF per-line
  checksums with immediate feedback; first-version checksum passed
  transpositions (fixed) — hence our position-weighted sum.
- **KEO** (never launched): minimize the technology cliff at every rung;
  and deep-time projects die of not shipping far more often than of
  media decay. v0.1 frozen now beats v1.0 never.

## Substrate honesty

The code survives 1000 years; office paper survives ~100-200 (acid
hydrolysis). Our e016 sheet would not make the trip. A real deep-time
bound volume is ISO 11108 cotton-rag permanent paper (verify toner fusing on
rag stock before trusting it — one-variable hardware probe if ever
needed), and the ACTUAL 1000-year mechanism is the Plate's recopy
directive: ~5 custodial generations of verified copies, not one miracle
of paper. Fused carbon toner outlives the sheet it sits on; the bootstrap
rungs, K-only and coarse, are the most archival objects in the bound volume.

## Repo residue (action items, all zero-print)

1. **Keystream printable-spec** — reference + tests + golden vectors:
   task spawned 2026-07-10 (running in a separate session); *amended
   2026-11-02:* delivered that day as src/paperholo/keystream_ref.py
   (BLAKE2b from hashlib), and the LDPC H-construction without numpy or
   hashlib, src/paperholo/ldpc_pure.py (see the finding). AES-CTR swap
   = format-axis decision, OPEN (modulation.py:9 TODO) for the v1
   src/paperholo stack; the holo v2 format already keys with AES-128
   (src/holo/core/keystream_spec.py).
2. **Volume-descriptor doctrine**: any real archival deployment needs
   the descriptor (seed included) as a designed overt key sheet — a
   DESIGN.md §5/§9 amendment candidate, alongside the R3 deep-time
   inversion note.
3. **scipy imports in acquire/place/ldpc** are quiet bootstrap debt;
   same instinct that kept torch out of the sim. Low priority; note only.
4. **This document is the printable-record skeleton**: if a PREFACE-1
   sheet is ever built, its gen_/analyze_ pair starts from the R0-R3
   specs above (R2/R3 geometries are printable today on the M281 —
   12-dot and 6-dot features are deep inside the measured envelope).

## Appendix A — red-team failure modes (condensed; severity, countermeasure)

| # | Scenario | Sev | Countermeasure |
|---|---|---|---|
| 1 | Acid paper dies in 100-200 y | FATAL | ISO 11108 rag stock + printed recopy directive (LOCKSS by custodians) |
| 2 | Finder shelves the book (no visible promise/proof) | FATAL | Plate p.1 = inventory + 10-minute golden-block demo + effort ladder |
| 3 | Keystream unreproducible on drifted numpy | FATAL | pure-Python reference in R3 payload + printed golden vectors (see finding) |
| 4 | numpy/scipy semantics drift ("they know Python" is approximate) | major | mid_decoder pure-Python (v0.1; the Mid rung is retired, ruling 34, and c.py is pure Python with no import); vendored scipy fallbacks; env dossier; printed intermediate vectors |
| 5 | Language death (1000 y ~= Old English gap) | major | 4-6 parallel languages + pictorial primer carries the load-bearing claims language-free |
| 6 | Nothing grounds numerals (bar grounds length, not "7") | major | counting-dots primer before first numeral use; hex as base-16 extension |
| 7 | CRC-32 variant hell (~16 plausible knob settings) | major | bit-level trace + 256-entry table + 3 vectors incl. 0xCBF43926 + stored-byte-order shown in place |
| 8 | Python semantics unspecified below R3 | major | 12-rule semantics annex at R1; listing avoids every subtle construct; imports BANNED |
| 9 | Per-line CRC = circular; 200 unchecked lines = 4-10 bad | major | hand-computable weighted sum mod 997; indent depth printed as a digit; honest 4-6 h estimate |
| 10 | ASCII table self-confusables (O/0, l/1, case) | major | slashed-zero OCR face; binary strip per glyph; pangram-with-digits + printed CRC |
| 11 | Gutter/rebinding eats margins | major | >=20 mm gutter, >=10 mm trim, nothing load-bearing in outer 10 mm |
| 12 | Water/foxing damage coherent across leaves AND positions | major | duplicate with position transposition + front/back-matter separation |
| 13 | Binding fails, leaves shuffle across volumes | major | overt per-leaf header (volume/rung/n-of-m); block index inside CRC-protected payload |
| 14 | Plate has no FEC | major | print twice per volume + every-volume replication; cross-copy majority |
| 15 | Self-hash fixed point ("rung prints its own hash") | major | hash domains = payload bytes only; Plate certified by worked examples, stated |
| 16 | SHA-256 needed before it can be implemented | major | CRC-32 only through R2; SHA-256 enters at R3 as printed reference + FIPS vectors |
| 17 | Toner blocking/transfer ghosts onto facing pages | major | blank versos; "mirror ghost" advisory line |
| 18 | Photograph (not scan) -> demosaic/JPEG moire alias floor at R3 | major | moire wedge + pass rule on every R3 leaf (our pn1200 24-31% floor is the template) |
| 19 | Bit-sense inversion / mirror scan / RTL reading order | minor | 16-pictogram trial table (8 dihedral x 2 polarity); raster arrows on the golden block |
| 20 | IR-readability overclaim (charring kills carbon contrast) | minor | demote to advisory; raking + transmitted light listed first; no rung BUDGETS on IR |
| 21 | Specular toner gloss under flash reads white | minor | imaging pictogram (diffuse light, no flash); golden block = imaging self-test |
| 22 | PGM P5 edge cases (maxval>255, comments, whitespace) | minor | constrained dialect mandated + 4x4 hex example; listing rejects deviations |
| 23 | Library stamps/tape land on corners and margins | minor | any-2-of-4 bullseye rule; no-marking pictogram; one corner is sacrificial |

## Appendix B — circularity audit (all resolved in v0.1)

1. Self-hash fixed point -> hash domains declared (A15).
2. Numeral grounding -> counting primer inside R0, before first use (A6).
3. Per-line CRC bootstrap -> hand-computable weighted sum; CRC validated
   against the Plate trace first (A9).
4. Python semantics at R1 -> annex + subset discipline + imports banned (A8).
5. numpy at R2 -> mid_decoder pure-Python (v0.1, historical: the Mid rung
   is retired by ruling 34; c.py is pure Python with no import); the
   monotone law extended to "no external library before its spec/source
   has crossed" (A4).
6. scipy at R3 -> vendored pure-Python fallbacks in the payload (A4).
7. Keystream spec outside the tree -> the headline finding; reference +
   printed vectors (A3).
8. IEEE-754/FFT conventions -> stated in the env dossier + printed
   intermediate vectors (soft circularity; threshold-tolerant pipeline).
9. Image acquisition presumed -> the R2 loupe fallback stated in print
   converts a technology dependency into a labor cost.

Monotone law otherwise verified end to end: first seed use is decoding
the archive proper, after the registry crosses; compression is absent
below R3; the forward hash chain is authorable (freeze all payloads
before printing anything).

## Appendix C — rung arithmetic (honest numbers)

Usable area 182x277 mm (A4, 10 mm margins, 18 mm gutter). R2: 360x520 =
187,200 modules - 2,792 furniture = 184,408; /3 = 61,469 bits; blocks
64+4 CRC -> 112 x 64 B = 7,168 B/page. 30 KB payload -> 5 leaves. R3:
704x1024 = 720,896 bits = 90,112 B raw; 353 x RS(255,223) -> 77,307 user
B single-copy; x2 duplication -> 38,653 B/page. 535 KB measured kernel +
~100 KB additions -> 16-20 leaves (14 with core-only duplication).
Capture: R2 = 0.75 MP/page (2 samples/module); R3 = 3.0 MP/page (2
px/cell). Loupe floor: 61,469 bits at 1.5 bit/s ~= 11.4 h/page. Archive
endpoint for contrast: e016 MEASURED 361,833 B certified = 55.1 b/mm2.
All ESTIMATE except where labeled MEASURED.

*Amended 2026-10-23: then and now.* Each line: the v0.1 figure above, then
the measured or specified one with its pointer.

- R2 grid: then 360x520 modules, 7,168 B/page; now 358 x 511 modules, 21 x
  30 blocks, 204 chunks of 26 B = 5,304 B/page (bootstrap/R2-FORMAT.md v1).
  *Amended 2026-11-06:* 615 residue blocks of 32 B a page (26 B of residue
  each), 1,230 on two pages, no copies; the printer's gate allows at most
  300 blocks needed, a payload of at most 7,784 B (bootstrap/R2-FORMAT.md v2).
- R2 payload: then ~30 KB over 5 leaves; now (2026-11-05, card 5.11) c.py, 5,685 B
  through cm2 under the chain's b.py, 2 pages with 4,923 B spare (2026-11-04, the estimate: 9,197 B, 1,411 spare; that morning: 8,653 B, 1,955 spare; 2026-11-03: 8,693 B, 1,915 spare; 2026-10-26: 10,133 B, 475 spare)
  (bootstrap/CONVERGENCE-2026-10-23b.md; 9,966 B on 2026-10-23 before the
  repair, bootstrap/r2reader/changeset/RESULTS-2026-10-22.md §20).
  *Amended 2026-11-06:* c.py under the residue b.py, 5,613 B at step A (217
  blocks needed), 5,593 B after round 2 (216 blocks), no spare to count:
  every block slot is filled (bootstrap/STAGE2-REVAMP-2026-11-05.md, the landing).
  *Amended 2026-12-01 (the extreme run, simulation; bootstrap/stage3/README.md,
  State, 2026-12-01):* c.py 15,262 B under the b.py of the counting rule
  2497, through cm2 5,464 B = 211 blocks of the 1,230, 2,320 B spare of the
  7,784, upper and lower alike; the values of 2026-11-07 and 2026-11-08 are
  in the ladder's row 3.
- R3: then 38,653 B/page over 16-20 leaves; now retired (ruling 34).
- Archive: then e016's c2 page, ~340 KB; now the c3-k-r0547-p100 row at
  q 0.5, ~110 KB of payload per page (ruling 25), the 9.28 MB tree in 15
  pages (ruling 28; stage3 §3), closed on paper from 8 of them at 600 dpi
  (bootstrap/PAPER-2026-10-26.md).
  *Amended 2026-12-01 (simulation; bootstrap/stage4/README.md, State,
  2026-12-01):* the archive pages carry d.py and d.ata since 2026-11-02, 2
  pages of the same row; since 2026-12-01 201,321 B, which d.py unpacks to
  the 142-file stage-4 tree, its analyzer cut to five commands (the run of
  2026-12-01, Status 2026-12-01 above). The text of 2026-10-23 above is
  kept as written.
- Typing: then ~8 KB in 4-6 h (ESTIMATE); now 3,289 typed characters (v3,
  bootstrap/CONVERGENCE-2026-10-23b.md), typed on paper 2026-10-26 (time
  not recorded); 3,895 on paper in about 40 minutes on 2026-10-20
  (bootstrap/PAPER-2026-10-20.md).
  *Amended 2026-12-01:* now 2,684 / 2,686 typed characters upper / lower
  under the counting rule 2497 (bootstrap/stage1/README.md, The numbers,
  2026-12-01), not typed on paper.
- Capture: then 0.75 MP/page at 2 samples/module; now phone photos of
  3072 x 4080 at 7.1-11.1 px per module on paper (PAPER-2026-10-20.md;
  RECORD-2026-10-20.md, the axes section); the 10-20 diet reader's floor 2
  samples/module at blur 0.45 module or 1.5 at 0.4 (ruling 15's note).
- Loupe floor: then ~11.4 h/page (ESTIMATE); not measured since.
