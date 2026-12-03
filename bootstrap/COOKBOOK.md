# The round, from a to z: a cookbook (begun 2026-11-09)

How to regenerate every artefact of the bootstrap chain, stages 1 to 5, at
its smallest size and print them, starting from a checkout and nothing
else. Written while the round was run cold on the main checkout on
2026-11-09 (the owner: "run the actual full hog process through a to z, and
see there is a cookbook afterwards"); every command of sections 2 to 4 was
run as written, in this order, and the numbers there are that run's,
except where a passage names a later date (the full search's command in
section 3 and the picture in section 4).
Section 7 is the round of 2026-12-01, run in another order, with what ran
on 2026-12-02; its commands and numbers are its own.
Section 8 is for a checkout of the public repository at its release tag,
which regenerates the chain from the tracked texts without the searches.
The design is
docs/BOOTSTRAP-DESIGN.md; the tools' own words are their --help and the
stage READMEs; the state of the chain is `status.py`.

## 0. What you need before the first command

- The repository at a clean HEAD, and the venv `env/` built per the header
  of requirements.txt (Python 3.15 free-threaded here; the searches scale
  on their threads only on a free-threaded build). `env/bin/python -c
  "import segno, zxingcpp, numpy, PIL"` must pass (the QR codes).
- Ghostscript on PATH (10.08.0 here), a C compiler (the cm2 scorers compile
  on first import), the two macOS typefaces Menlo.ttc and Andale Mono.ttf (their
  shas are pinned in make_sheets_v2; a mismatch warns).
- The release: the commit that an annotated tag release-N-export of the
  public repository paper-store-rel names. bootstrap/release.py reads it
  from git when a tool first needs it, and bootstrap/release.json keeps the
  repository's name alone (e723c6ef, 2026-12-02); from 2026-11-08 to
  2026-12-02 release.json spelled the ids and stage5/git/ held the tag's
  raw objects. The release is the newest such tag that HEAD reaches in the
  checkout that holds bootstrap/, and when that
  checkout has no such tag at all, the newest one that the HEAD of
  `~/src/paper-store-rel` reaches (a checkout with such tags of which HEAD
  reaches none stops, section 7). A checkout
  of the public repository at its release tag is therefore its own release
  and needs no clone (section 8). The private repository's tags are
  release-N, never release-N-export, so a private checkout reads the
  public clone, says so in one line on stderr, and needs the clone, made
  once by
  `git clone --branch release-2-export https://github.com/caronni/paper-store-rel ~/src/paper-store-rel`
  (a shallow clone at the tag serves; release 1's tag is release-1-export,
  commit 9c906f86). Stage 4 cuts its tree from
  the release commit (make_d_ata) and stage 5 exports the release tag
  (export_tag). On every resolution release.py checks git's raw objects
  against each other: the commit and the tag object hash to their ids, the
  tag names the commit, and its tagger's day is the release's date. No
  hand step sets the ids (section 7).
- 10 cores and 64 GB were enough on 2026-11-08; the searches and the stage-5
  pack run eight workers; a print set is 1.8 GB, the stage-5 round-trip
  folder about 0.5 GB, a stage-5 simulation keeps 3.8 GB of renders a row
  (release 1's figures, 2026-11-10; the print set of 2026-12-01: 2.1 GiB,
  du).
- Time: a stage 1-2 convergence lap 6.5 minutes on eight workers when
  nothing lands (a landing adds its gates, about 2 minutes; 2026-11-10);
  stage 3's full search 5.6 hours from nine starts, two at a time on four
  workers each, with the second state's search (two starts of two workers)
  beside it, and 12 minutes from the tree start on eight (2026-12-01);
  stage 4 15 minutes (2026-12-01; 19 on 2026-11-09); the stage-5 pack 74
  minutes and its round trip 70 minutes (2026-12-01); the print set about
  4 minutes a run, its simulations 977.6 to 4,446.2 cpu seconds a row
  (2026-11-10; 2026-12-01: 46 minutes for the two runs and the three simulations
  together, the minutes of one run not logged; the simulations 1,420.9,
  3,342.2 and 3,793.3 cpu seconds).
  One heavy pool at a time: SIGSTOP a second one, never kill.
- Every holo.receiver decode carries `--diag 8023`; the pane is at
  localhost:8023 while it runs.

`PYTHONPATH=src:.` in front of every command; `PY=env/bin/python`.
`$PY bootstrap/status.py` at any point says what is fresh, stale or absent.

## 1. The order of the round, and why

Stages 4 and 5 depend on the release (section 0) and on each other; of the texts
of stages 1 to 3 they depend only on the decoder in a.py's template, since
stage 4's d.py block is coded by a.py's d() (section 6, What re-opens what).
While the decoder stays, they can start first and run beside the decisions
about c.py. On 2026-12-01 the decoder changed to the counting rule 2497 (a
weight's prior is 2, the count of the bit seen goes up by 4, the other
count is cut to the smaller of itself and a ninth of itself plus 7; until
2026-12-01 the rule 1142: prior 1, up by 1, a quarter plus 2), and d.py's
block went from 3,905 B (section 2) to 3,917 B at the same orders, so
stage 4 ran after stages 1 to 3 (section 7). Stage 3's last checks,
unit_c.py and e2e_c.py, read a stage-4 build; on a tree without one they
run after stage 4. Stages 1 to 3 hang together one way only: c.py's
search prices under b.py as the primer, so stages 1 and 2 converge first
and stage 3 follows; the other way there is nothing, since b.py does not
carry c.py's bytes (the R2 close is by the count rule, not by a length or a
CRC; section 3 has the measurement: the chain build after the new c.py left
a.py and b.py unchanged). The all-out run of 2026-11-08 converged stages 1
and 2 first, searched c.py under the converged b.py, then rebuilt the chain
and saw the typed totals unchanged. The print set is last and reads
everything.

## 2. Stages 4 and 5 (started 2026-11-09 evening; filled in as the run reports)

In every command block `$PY` is section 0's python and `D` is the round's
date, YYYY-MM-DD (2026-11-09 for this round, the evening it began): the
stage-4 and print headers carry it, every command of the round passes the
same one, and a byte comparison with an earlier set needs that set's date
(section 4).

    $PY bootstrap/stage4/e2e_d.py all --fresh --date D --workers 8
    $PY bootstrap/stage5/export_tag.py
    $PY bootstrap/stage5/pack_e.py --out bootstrap/build/stage5/cm2 --jobs 8
    $PY bootstrap/stage5/finish_e.py bootstrap/build/stage5/cm2
    $PY bootstrap/stage5/roundtrip_e.py bootstrap/build/stage5/cm2-final/payload.bin bootstrap/build/stage5/rt-cm2-final --jobs 8

Stage 4 on 2026-11-09, cold (`e2e_d.py all --fresh --date 2026-11-09
--workers 8`, 21:53 to 22:12, verdict OK): the tree from the release clone
at 9c906f86 (134 files, 4.3 s), d.py 13,004 B sha d54c9fe4de4262f5 (the
record's), the order scan 24.5 s, the pack 913 s, the two pages and their
holo3 reads 195 s (byte-exact on both variants, peak RSS 2.6 and 3.0 GB).
The order objective's tie went to (0,1,2,3,5,8,12,16): cm2 3,905 B plus 8 B
of header equals the 9-order tuple's 3,904 plus 9, and with no orders.json
present the rule takes the fewer orders. So the payload is 201,817 B as on
2026-11-08, with the same d.ata (e57bb0dea54a133c) but another sha,
c1dc92c811f6b1c2 against acc3edcb584310e5, and the stage-4 pages differ from
the earlier set's. A warm build with the earlier orders.json in place keeps
the incumbent on a tie.

Notes from the cold run: pack_e's default --out is build/stage5/, not the
folder finish_e and rebuild expect; pass --out as above (paths.STAGE5_PACK
names it since 2026-11-09). roundtrip_e's RUNDIR must not exist. The
stage-5 tag export needs nothing but the clone (seconds); the pack checks
the export's tree id and the stage-4 tree against its manifest before it
starts.

## 3. Stages 1 to 3

Step 0 of a cold tree, before anything that reads the chain build (the
tests, the searches, make_c's primer, the print):

    $PY bootstrap/stage1/chain_v2.py build --out bootstrap/build/sheets/stage1

It makes both cases from the tracked texts (template, frozen spellings,
reader, c.py as the bundle), the R2 pages and the QR codes into the build
(a minute). On 2026-11-09 it reproduced the record of 2026-11-08 byte for
byte: a.py bd8dbaf2fa32bee2 (764 B), b.py 351d686f134efe23, typed totals
2,692 upper and 2,693 lower, the codes equal to the tracked stage1/qr/.

Stages 1 and 2, the convergence:

    $PY bootstrap/stage1/converge.py --laps 3 --workers 8

One lap is the hand cycle of 2026-11-08 as code, in a staging copy of
stage1/ and r2reader/ under build/converge/lap-N/ with its own chain
build: the reader's search under the chain's upper primer and its landing
by the step log, a chain build, the a.py searches for both cases, a chain
build, the joint landing for the print's case, a chain build, the lanes
(the reader lanes, test_identity, test_joint) and the e2e in both cases.
The key is the owner's (the print's typed total, then the smaller a.py);
a lap that lowers it is copied back into the tree and gated there (the
chain build, the lanes, the e2e, the tracked QR codes regenerated); a lap
whose state is the state before stops the run with exit 3, "nothing to
land", which is the expected end on a converged tree and not a failure
(a chain that drives the driver must accept 0 and 3). Exit 1 is a failed
step or a refused gate, and the tree's files are restored. The driver lands
the earliest lap with the best key; on 2026-12-01 its gate refused that lap
for two of the three counting rules compared, because the joint search
still had a move there worth no typed character (sections 6 and 7). The
six moved texts and stage3/c.py form the state; the frozen files count by
their spelling, so a re-freeze that only adds record keys is no move.

On 2026-11-10 at 00:16, cold on main, lap 1 took 6.5 minutes and moved
nothing: the chain build 45 s, the reader's search 18 s (no move, the
landing skipped), a.py's searches 104 and 96 s, the chain build 46 s, the
joint search 5 s (nothing to land), the lanes 11 s, the e2e 69 s; key
(2692, 743) before and after; converge.json and converge.prov.json under
build/converge/. Nothing in the tree changed, so nothing was committed.
A lap that lands something writes the frozen files, the reader template
and its two generated readers, a_readable_upper.py, new seeds and
stage1/qr/ (the codes, qr.json and qr.prov.json): that is one commit.

Stage 3:

    $PY bootstrap/stage3/make_c.py --starts tree --workers 8

make_c prices every candidate c.py under the chain's upper b.py and keeps
the smallest; it writes stage3/c.py and remembers the text as a seed only
when the output codes smaller than the tree's c.py under that primer (or
when c_readable.py's source changed since the record, whatever the size).
The full search is every start, the tree's c.py, every other text in
stage3/seeds/ and a fresh pipeline:

    $PY bootstrap/stage3/make_c.py --starts fresh,tree,seeds --sweeps 12 --passes 64 --start-jobs 2 --workers 4

It is needed when b.py (the primer) or c_readable.py changed: seven starts
and 30,706 s on 2026-11-08, nine starts and 20,051 s on 2026-12-01 (section
7); stage3/seeds/ holds nine texts since then, so from this tree it is
ten starts. --passes 64 lifts make_c's cap of passes, whose default is 3:
on 2026-12-01 the kept start needed 7, and every start ended on a pass that
changed nothing. --start-jobs 2 runs two starts at a time, each in a process
of its own with --workers threads. When neither input changed, the tree
start alone is the cheap look; it does not continue the kept descent, since
it carries the text's names onto a fresh pipeline (99.2 % of the 644
bindings on 2026-12-01, 7be2248d), and its output is kept only when it
codes smaller.

On 2026-11-10 at 00:25, cold on main (no make_c.json, the primer built by
make_c itself from the chain into build/stage3/stage1_chain/), the tree
start ran three passes in 1,371 s and found 3.2 bits: the tree's c.py
(721b184e2a8ec223, 15,257 B, 43,732.1 bits under the primer) became
15,249 B, sha256 d0a6f4af83a28762, 43,728.9 bits; the R2 payload stays
5,467 B and 211 blocks of the 1,230, so the pages and the typed totals do
not move. The output was written and remembered as
stage3/seeds/d0a6f4af83a28762.py (one commit: c.py, the seed, the seeds
README). The descent of 2026-11-08 was not at its own fixed point by
these 3 bits; a tree start after any landing is cheap and worth it.
Then, minutes each: `chain_v2.py build` (the chain now carries the new
bundle; a.py and b.py unchanged, typed 2,692 and 2,693), `chain_v2.py e2e
upper` and `lower` (ALL PASS), `unit_c.py` (ALL OK), `e2e_c.py run free
--case upper` and `--case lower` (c.py closes on the stage-4 pages of
record with the payload's bytes and d.py restores the 134-file tree; about
8 minutes each). After make_c, make_c's own primer build
(build/stage3/stage1_chain) bundles the c.py the run started from, not the
one it wrote: status.py read it as stale during this round and, since
2026-11-10, notes it instead (the one moved input is c.py, from make_c.json's
tree sha to its output sha); make_c's next run rebuilds it, nothing reads it
in between.

The measurement behind section 1's dependency statement: b.py does not
carry c.py's bytes in this format (the R2 close is by the count rule, not
by a length), so a new c.py changes the R2 pages and nothing of stages 1
and 2 (a.py bd8dbaf2fa32bee2 and b.py 351d686f134efe23 before and after
the new c.py); the stage 1-2 lap need not be repeated after make_c.

## 4. The print set, its simulations and the records

    $PY bootstrap/typed/orders_pool.py
    $PY bootstrap/typed/orders_search.py c --procs 8
    $PY bootstrap/typed/orders_search.py c --report bootstrap/build/typed/orders/search-c.json --r2
    $PY bootstrap/rebuild_v2.py --date D --stage5 bootstrap/build/stage5/cm2-final/payload.bin --simulate --simulate-workers 8 --twice
    $PY bootstrap/status.py --print bootstrap/build/print/current
    $PY bootstrap/run_sections.py --print bootstrap/build/print/current --write

The c.py order scan is the owner's rule for stage 3's tuple: c.py codes at
a.py's default (0,1,2,3,4,6) unless a scan gains more than one or two R2
blocks. It needs build/typed/orders/pool.json (`typed/orders_pool.py`
writes it, seconds). On 2026-11-10 the scan took 46 s on 8 processes: the
optimum (0,1,2,3,4,6,17,23) codes c.py to 5,463 B against the default's
5,467 B, a gain of 4 B exact (26 bits in the report's ideal count, 0.125
of a 208-bit block), 211 blocks either way: no change, as the report says.

rebuild_v2 checks every input before its first step (the stage-4 volume
and its manifest, the --stage5 payload's passing round trip, the two
typefaces' shas, status's c.py and stage-4 lines) and refuses with exit 1
naming each problem; --commit defaults to the release read from git
(section 0; release.json's from 2026-11-08 to 2026-12-02) and --vol to
stage4.json, --date is required, --simulate needs --stage5. It builds into
OUT.partial and lands by rename; the default OUT is
build/print/<date>-<HEAD8>[-dirty]/ with build/print/current pointing at
it, PRINT-SET.txt saying what is printed in which order, MANIFEST.txt's
opening generated from the records it consumed (copied into prov/),
SHA256SUMS over every file of the set. With --twice the whole build runs
twice and the two must be byte-identical. --simulate runs
stage5/simulate.py for each row after its sheets: the pages rendered at
1200 dpi, the receiver with one --dpi-force per scan, --workers 8 and
--diag 8023, the payload compared byte for byte, the record keyed by the
pages' listing under build/stage5/simulate/<key16>/ (a passing record
makes the next call a no-op; the renders are deleted after a pass, kept on
any other verdict). A row not VERIFIED is refused and the set is not
landed.

On 2026-11-10, 01:10 to 02:28 (the set landed; status and run_sections to
02:32) at `--date 2026-11-09`: the build itself
takes about 4 minutes a run; the simulations took cpu 977.6 s (cmy, K
23,094 certified of 23,058), 1,748.6 s (cmy8, K 25,732 of 23,058) and
4,446.2 s (K, 22,956 of 22,921), all VERIFIED; the second run found its
records by key and was byte-identical to the first in MANIFEST.txt and
SHA256SUMS. The set of record is build/print/2026-11-09-360db5eb/,
build/print/current pointing at it, status as
below, run_sections 9 sections current. Its files:
print-2026-11-09.pdf 3,877,730 B sha256
30c2afe3cbf15d41, print-2026-11-09-vector.pdf 971,660 B f6cec0fac2ee3891,
chain-2026-11-09.pdf da2292b85e7c3a0b, the stage-4 pages 55e01c396333256a
and 1437a80d2fc70caa, the stage-5 jobs' print.pdf 14e93b191ebdb5b9 (cmy),
5b1e9687a9d5d636 (cmy8) and d7207813d034155d (K); the stage-5 jobs equal
the worktree's sheets-run8 jobs byte for byte (the same payload, header
and date). status.py on the set: 18 fresh, 1 stale (make_c's own primer
build, see section 3), 0 absent at the time; 19 fresh, 0 stale since the
status change of 2026-11-10. run_sections.py --write regenerated the
run sections of bootstrap/README.md and the stage 1, 3, 4 and 5 READMEs
from the set and the records.

The comparison with the previous run: `rebuild_v2.py --date 2026-11-08
--out bootstrap/build/sheets-cmp-run10 --stage5 ... --against
<the bootstrap-next worktree>/bootstrap/build/sheets-run10` (no
--simulate; 4 minutes). The --against target is the previous set of
record at its own date: on 2026-11-10 that was the bootstrap-next
worktree's build/sheets-run10, the last set of the all-out run of
2026-11-08, and it goes with the worktree; from this round on the previous
set is the last build/print/<date>-<sha>/ folder on the machine, and a cold
checkout with none skips the comparison and checks the shas of section 4
and of the stage READMEs instead. The 40 stage-5 files are equal, 40 of 40. The
three PDFs and the two stage-4 pages differ, both for the reasons known
before the run: the R2 pages carry the new c.py (section 3) and the
stage-4 pages the 8-order tuple of the cold scan (section 2); the
previews of pages 3 to 6 and the R2 grid texts differ with them, 18 other
files are the same, and --against lists the manifest's changed lines
without asserting them. A cold recreation of the tree of 2026-11-09 thus
reproduces stages 1, 2 and 5 byte for byte and re-derives stages 3 and 4
to equal or smaller size. A round that changes the counting rule changes
every stream d() codes (47e8b04d), and a round that changes the release
changes the header of every stage-4 and stage-5 page, which names the
release's commit (print/current/MANIFEST.txt): for such a round neither
the comparison nor those shas can match, and its own records are the
reference (section 7).

Optional, on request, once a print set has landed: the picture of the
chain on the public front page, docs/images/bootstrap-stages.png (pages
1, 2 and 3 and the first archive page of the bitmap print side by side, a
label under each), is made from the set by

    $PY bootstrap/stage1/stages_picture.py --out docs/images/bootstrap-stages.png --release-text '<release 2 id>'

--print defaults to build/print/current, --dpi to 200 and --out to
build/picture/bootstrap-stages.png, a build output; the tree's picture
changes only when --out names it. --release-text is for the picture that
ships inside a release: the release's commit is not known while the
picture is committed into it, so the archive page's margin header carries
the text in the place of the commit's 8 hex (the owner, 2026-12-02:
"using literal <release 2 id> with the brackets"). For it the tool heads
the first page of the stage-4 volume the set was built from (the volume
its prov/ names, build/stage4/sheets/vol) again with make_sheets_v2's own
functions; without the flag the pane is the print's page as it is. Each
page is rasterized by Ghostscript at the dpi and pasted at its rendered
size, never resampled, in the layout of the hand-made picture of
2026-10-28 scaled by dpi/120, and the PNG has at most 32 greys, black and
white exact. Its checks: the file read back holds each pane equal to its
render, pixel for pixel; when the volume is at hand, the volume's first
page headed with the set's own commit renders equal to the PDF's archive
page, so the heading is the print's, and at a multiple of 200 dpi the
tool counts the field's cells the archive pane holds, all of them for a
pane from the print. At 200 dpi a stage-4 cell, 3 dots at 600 dpi, is
one pixel, so the archive pane in the picture can be read back by the
receiver. On the
print set of 2026-12-01 the run takes 7 to 8 seconds and gives 6,947 x
2,524 px, the archive pane holding 3,440,640 of 3,440,640 cells. The tool
prints the line for docs/images/README.md's row of the picture (its
source and its transform), and the row is set to that line in the commit
that carries the picture.

## 5. What a round changes in the tree, and the commits

Stages 1 and 2: nothing this time; a landing writes the frozen spellings,
the reader template and its two generated readers, a_readable_upper.py,
new seeds and stage1/qr/ (one commit). Stage 3: stage3/c.py and its seed
in stage3/seeds/ with the seeds README (one commit; 0a25e463 this round).
Stages 4 and 5 and the print set: nothing in the tree; the records are
build outputs, and run_sections --write brings the READMEs' run sections to
them (one commit with the cookbook, 360db5eb this round; the close
25870aed carried the set of record from the clean HEAD and status's note).
The build folder holds everything
else and can be deleted and rebuilt by this document; the cold run took
about seven hours of wall time in all, most of it the stage-5 pack and
round trip, the simulations and make_c.

## 6. What a cold operator would otherwise not know

Found by the audit of 2026-11-09 and by this run;
each item says what the round does about it.

- **The build state is not in git.** Until this run every record and print
  set of the chain lived in one worktree's gitignored build (35 GB, the
  bootstrap-next worktree). A cold checkout has nothing: `status.py` reports
  the chain build, c.py's record, stage 4, stage 5 and the print set absent.
  The round regenerates all of it; the records in the tree (the stage
  READMEs, STAGE1-REVAMP, the all-out run's shas) are what a cold rebuild is
  compared with. Step 0 of a cold tree is `chain_v2.py build`; without it the
  bootstrap test lane was red on 2026-11-09 (five tests read the chain
  build), and on 2026-12-01 it skips the tests that read it (192 passed, 23
  skipped on 37ed6645; with a chain build 207 passed, 8 skipped, 47e8b04d).
- **Outside git but needed:** in a private checkout, the release clone
  `~/src/paper-store-rel` with its HEAD at or past the release tag (section
  0 has the rule and the clone command; a checkout of the public repository
  at its release tag needs no clone, section 8); the
  OCR-B typeface, read by pages/render_pdf.py for the leaves from $OCRB_FONT or
  scratch/fonts/fonts-ocr-b-0.3.1/OCRB.otf (Debian's fonts-ocr-b 0.3.1,
  public domain; scratch/ is gitignored, so a cold checkout fetches the
  package itself, and the path is spelled absolute for this machine, so
  elsewhere $OCRB_FONT names it; bootstrap/README's Stages 1 and 2 section
  names the sources and the second typeface). Without the typeface render_pdf falls
  back to Menlo with a warning and the leaves come out in the wrong typeface:
  rebuild_v2's prechecks check the two macOS typefaces by sha, not this one, so
  check the warning-free log yourself. The two macOS typefaces by sha; a C
  compiler for the scorers; `/usr/bin/time -l`.
- **Writes into the tree.** A round rewrites the frozen spellings, the
  reader template and its two generated readers, a_readable_upper.py, the
  QR codes with their provenance record, c.py and its seed, and nothing
  else while the counting rule and the release stay (the landing's gate
  also writes the codes' table in stage1/qr/README.md). A change of the
  counting rule rewrites the decoder in every copy of it (47e8b04d:
  stage1/template.py, the reader template and its two generated readers,
  stage1/gen_readable.py's prose, typed/cm2_enc.py, cm2_dec.py, cm2x.c,
  stage3/lab/cm2h.c, the harness mirror
  compressor-exploration/harness/cm2lab.py, typed/kat_v2.json and the one
  test line pinned to the decoder's text, test_status.py); a new release
  changes the tag word on line 5 of stage4/stage-4-readme.md (0e167372);
  from 2026-11-08 to 2026-12-02 it also rewrote release.json's ids and
  added stage5/git/<tag>.commit and .tag, which git gives since e723c6ef
  (section 0). Every
  other output is under build/. Each of those is a commit at a stage
  boundary.
- **What re-opens what** (status.py's invalidation map): a change to the
  template's Dec voids stages 4 and 5; a change to a.py voids the QR codes,
  the pages and the print; a change to c.py voids the R2 pages and the
  print, not a.py or b.py (section 3); a
  change to the stage-5 payload voids its round trip, the jobs and the
  print. A change to c_readable.py (a reader fix) re-opens stage 3's search
  and so stages 1 and 2; such a fix lands before the round's stage 3, not
  after. A change of the counting rule in Dec re-codes every stream d()
  codes, the data sheet, the bullseye pages and stage 4's d.py block, and a
  print made under the earlier rule cannot be opened by the new a.py
  (47e8b04d).
- **Ties and defaults that decide bytes.** With no orders.json present (a
  cold stage 4) the order objective's tie goes to the tuple with fewer
  orders; the stage-4 pages then differ from the previous record's at equal
  size. The stage-4 and print dates are the run's, and they sit in the
  headers, so a byte comparison with an earlier set needs that set's date.
- **Heavy things, one at a time.** make_c's full search (with its cap of
  passes lifted above the default of 3, section 3), the stage-5 pack and
  its round trip, a convergence lap, a stage-5 simulation: section 0 has
  their times. Two pools only slow each other: SIGSTOP the second and
  SIGCONT it after.
- **The convergence driver's gate can refuse the driver's own pick
  (open).** converge.py lands the earliest lap with the best key, since an
  equal key never replaces the incumbent; its gate runs
  stage1/test_joint.py, three of whose tests take "converged" to mean that
  the joint search (the re-lettering of the listing) moves nothing. When
  the earliest best lap still has a joint move worth bits and no typed
  character, which joint --land declines as an equal total, the gate fails,
  the tree is restored and the driver ends 1. On 2026-12-01 this stopped
  the runs of two of the three counting rules compared, 2497 among them; a
  later lap reached the same key with no joint move; its state was put
  into the tree and passed the gate's steps (section 7). It is not
  resolved in the tools (47e8b04d).

## 7. The round of 2026-12-01: the counting rule 2497 and release 2

The owner's orders: on 2026-11-30, "do a full extreme run on stage 1/2/3
for minimal typing and optimal results. discuss your plan with me, ask
questions, then execute."; on which counting rules compete, "all three.
probably no others, if the search (in the branch?) drove through them
all."; on commits at the stage boundaries, "yes. run only fast lanes and
only on commits."; on 2026-12-01, "once 1-3 is done, run 4-5, with the
analyzer light (which should now be easy) for stage 4." (commit 0e167372).
The round took 11 hours 25 minutes of wall time on 2026-11-30 and
2026-12-01 (the logs' times), and the runs of 2026-12-02 another 40
minutes. The searches of stages 1 to 3 ran in throwaway git clones of the
repository under bootstrap/build/extreme/ (gitignored); the landings,
stages 4 and 5 and the print set in the tree. The round's order: stages 1
and 2 under three counting rules, stage 3, the release ids, stage 4, stage
3's checks, stage 5, the print set, the c.py order scan; on 2026-12-02 the
release read from git and the stage-5 rows of release 2 (e723c6ef), a
trial in a release checkout (section 8) and stage 4 made again;
section 1 says why stage 4 came after stage 3. Python 3.15.2 (the logs'
first lines, stage4.json). The logs named below are in
bootstrap/build/extreme/logs/, the measurements in
bootstrap/build/extreme/measurements/. Nothing was printed.

The figures of stages 4 and 5 and the print files below are those of the
run of 2026-12-01, which read an export of that day under the tag
release-2-export; release 2 carries these documents themselves, so its
tree is not that export's, and a generation on the release prints the
release's own commit in the stage-4 and stage-5 headers and gives stage-5
sizes of its own. Stages 1 to 3 come from the tracked texts, and stage 4's
payload depends on the commit only through the files it cuts from the
commit's tree, not through its id: from an export of e723c6ef, the trial
in a release checkout cut the same 142 files (manifest 689332120de7) and
gave the payload of 2026-12-01, cd3f4290c796, and so did the remake of
stage 4 at the clean HEAD e723c6ef, both on 2026-12-02 (below and section
8). Stage 5's pages are generated on the rows of release 2, which the
owner set on 2026-12-02, the day after that run (below).

The three rules. Each had a git clone of the repository at dd4ab35d with
the same tools: the November study's
bootstrap/astra-ultra-extreme-cm2/search-support.patch applied (seven
files; among them five more spellings of the order tuple for a.py's search
and make_c's --start-jobs), and in the 5557 and 2497 clones the fix to the
listing's proof step below. The 1142 clone kept the rule of record; the
5557 clone took the study's 5557-model.patch (the study:
bootstrap/astra-ultra-extreme-cm2-search.md); the 2497 clone's model was
made for this round by mapping each digit of that patch by its meaning in
ten files, and its cold build gave the study's table to the byte (2,686 /
2,688 typed, c.py's R2 payload 5,473 / 5,472 B, 212 blocks) before any search ran
(47e8b04d). In a clone with both of the study's patches applied,
typed/test_cm2x.py, the scorers' cross-check, passed under 1142, 5557 and
2497, and its cold chain build under 1142 reproduced the record: a.py
bd8dbaf2, typed 2,692, R2 payload 5,467 B on 211 blocks (37ed6645).
Each arm ran bootstrap/build/extreme/stage12.sh ARM 4, which does in its
clone:

    $PY bootstrap/stage1/converge.py --laps 8 --workers 4
    $PY bootstrap/stage1/chain_v2.py build
    $PY bootstrap/astra-ultra-extreme-cm2/orders/search.py --tree CLONE/bootstrap --out M/orders --start 0,1,2,3,4,6 --width 17
    $PY bootstrap/astra-ultra-extreme-cm2/orders/current_permutations.py --tree CLONE/bootstrap --out M/permutations --start 0,1,2,3,4,6
    $PY bootstrap/astra-ultra-extreme-cm2/orders/order_spelling.py --tree CLONE/bootstrap --out M/spellings --start 0,1,2,3,4,6 --improvements-only

(the order checks are the study's tools in
bootstrap/astra-ultra-extreme-cm2/orders/, CLONE the clone, M the arm's
folder under measurements/; they run only when converge ends 0 or 3, and
the script stops with 20 otherwise). The 1142 and 5557 arms started
together and the 2497 arm when 1142's converge ended, each converge on
four workers beside another arm. The typed totals, upper, by the
converge logs:

- 1142: 2,692 to 2,691 in lap 1; lap 2 an equal key on a new state, lap 3
  no move; the driver landed lap 1 in its clone, its gate passed, exit 0
  after 36.5 minutes. Its order checks, 11.6 minutes, kept (0,1,2,3,4,6),
  its order and its spelling (*range(5),6).
- 5557: 2,689 to 2,686 in lap 1; lap 2 no move; the gate refused, exit 1,
  30.4 minutes after its second start.
- 2497: 2,686 to 2,684 in lap 1 (13.6 minutes); lap 2 an equal key on a
  new state, lap 3 no move; the gate refused, exit 1 after 36.6 minutes.

The listing is 743 characters under all three; the first two repeat the
study's results (47e8b04d). By the owner's key, the typed total and then
the smaller a.py, 2497 won; asked whether a winning new rule lands, the
owner had answered "yes" (2026-11-30). A lap of 13.6 minutes on four
workers beside another arm does not replace section 0's 6.5 minutes.

The proof step. The 5557 arm's first start stopped ten minutes in: the
listing's proof step (stage1/make_typed.py, prove_program) packs a
known-answer text of its own making, padded with six comment lines, with
the a.py just built, and under one lower-case spelling the search chose
that text had no fixed point of its line count; pack raised NoFixedPoint,
nothing caught it, and the chain build failed. The fix tries 6, 7, up to
13 padding lines and takes the first text that packs; a build whose
six-line text packs writes the same bytes as before. It is in
stage1/make_typed.py since 37ed6645.

The landing of stages 1 and 2. The driver's pick was lap 1 in each clone
(section 6). On 2497's lap-1 state the joint search still had one move, f
and g exchanged, worth one exact bit (9,084 to 9,083) and no typed
character, which joint --land declines as an equal total; three tests of
the gate's stage1/test_joint.py (test_converged_state_reproduced, upper
and lower, and test_land_converged_lands_nothing) failed, the driver
restored the clone's files and ended 1 (2497-converge.log; the gate took
4.4 minutes). Lap 2 reached the same total on a state where the joint
search has no move, and lap 3 moved nothing.
That state's files were put into the tree from the clone, and the gate's
steps (converge.py, gate_steps) ran on them, tools and tests unchanged:

    $PY bootstrap/stage1/chain_v2.py build --out bootstrap/build/sheets/stage1
    $PY -m pytest bootstrap/r2reader/test_reader_identity.py bootstrap/stage1/test_identity.py bootstrap/stage1/test_joint.py bootstrap/stage1/test_stage4_header.py bootstrap/stage1/test_print_vector.py -q -p no:cacheprovider
    $PY bootstrap/stage1/chain_v2.py e2e lower --out bootstrap/build/sheets/stage1
    $PY bootstrap/stage1/chain_v2.py e2e upper --out bootstrap/build/sheets/stage1
    $PY bootstrap/stage1/qr/make_qr.py --s1 bootstrap/build/sheets/stage1 --out bootstrap/stage1/qr
    $PY bootstrap/run_sections.py --write --section qr --root bootstrap

The gate's five test files gave 28 passed, both e2e ALL PASS, both QR codes
read back equal (wt-chain-build-1.log, wt-gate-*.log; 47e8b04d). a.py and
b.py came out byte-equal to the search's own build of lap 2. The reader
landed twice inside the run (six rewrites and one exchange of names, then
one rewrite); reader_template.py's history says so (47e8b04d). The state: a.py 21 lines, 743 characters,
sha256 6372c4953e030372 (lower 2c22fc4530fc997f), 764 B, the order tuple
(0,1,2,3,4,6) spelled
(*range(5),6), the reader code 3WXW; the data sheet 31 lines, 1,817
glyphs, x of 9,083 bits; typed 2,684 upper and 2,686 lower; b.py 3,512 B,
sha256 950eaf9998243517, the same bytes in both cases. The c.py of record,
d0a6f4af83a28762, codes to 5,474 B on 212 blocks under this b.py. The
order checks on the landed state (2497-landed-*.log, 11 minutes) kept
the tuple, its order and its spelling.

The two states. Lap 1's state (b.py 9be2c392fd5ed66b), the driver's pick,
and lap 2's, landed (b.py 950eaf9998243517, one bit less in the data
sheet's number), have the same typed total and the same a.py size. The
owner, 2026-12-01: "simply find out which of the two is shorter in the
end." Both got the full c.py search, each in a clone of its own (2497-s3
with lap 2's state, 2497-s3A with lap 1's), each after a chain build:

    $PY bootstrap/stage1/chain_v2.py build
    $PY bootstrap/stage3/make_c.py --starts fresh,tree,seeds --sweeps 12 --passes 64 --start-jobs 2 --workers 4

In 2497-s3, 20,051.1 s, two starts at a time with four workers each
(2497-s3-stage3.log; make_c.json). Its nine starts,
with passes and seconds: the tree's c.py d0a6f4af83a28762 (2, 1,418.7),
the seeds 721b184e2a8ec223 (3, 1,852.3), 3a89c7115d438440 (5, 2,699.3),
7173700249b61b66 (6, 6,329.7), 2730f9824cc45aef (5, 4,229.6),
fe019f32f7951661 (7, 7,062.9), 6a3920200066bc1b (5, 5,375.0),
ba2410628294b73c (5, 5,383.5), and a fresh pipeline (5, 4,709.1). Every
start ended on a pass that changed nothing. The kept start is the seed
fe019f32f7951661, 45,376.0 to 43,703.6 ideal bits; the tree's c.py prices
at 43,784.8 bits under this b.py, and the output is 81.2 bits (10.2 B)
under it: c.py 15,262 B, 368 lines, sha256 8a35bc6a09cf3744, its R2
payload 5,464 B (43,708 bits), 211 blocks of the 1,230, two pages. In
2497-s3A, the same command with --workers 2, two starts at a time with two
workers each, 21,722.0 s: the same kept start
and the same text, byte for byte, at 43,703.2 ideal bits and the same
payload of 5,464 B. So the two states are equal in the end, in the typed
total, in a.py, in c.py's text and in its 211 blocks; neither is shorter,
and the committed state stays (7be2248d).

The orders on the final state, in 2497-s3 in 10.9 minutes (the
three order checks above; 2497-s3-final-*.log): the shared tuple
(0,1,2,3,4,6), its order and its spelling (*range(5),6) win again at 2,684
typed. Orders of c.py's own are priced and not taken: the cheapest
separate tuple costs 14 typed characters for 6 B ([0,1,2,3,5,7,18] spelled
as a list, 2,698 typed, 5,458 B), and the saving of 7 B costs 15
((0,1,2,3,5,7,18), 2,699 typed, 5,457 B); 211 blocks either way
(2497-s3-final/orders/search.json, "separate"). The owner, 2026-11-30:
"we'll also check the correct / optimal orders for b and c. they are
likely to be the same again, withhin acceptable boundarys of 1-2 bullseye
cells." Section 4's c.py order scan, its three commands as they stand, also
ran, after the print set (r2-orders_pool.log,
r2-orders_search-c.log): on 8 processes in 48.7 s the optimum
(0,1,2,3,5,7,18,24) codes c.py to 5,458 B against the default's 5,464 B, a
gain of 6 B exact (45 bits, 0.216 of a 208-bit block), 211 blocks either
way: no change (build/typed/orders/search-c.json).

Stage 3 in the tree: c.py, its seed stage3/seeds/8a35bc6a09cf3744.py and
its line in stage3/seeds/README.md went in as make_c wrote them in the
clone, and the chain build and both e2e ran on them (R2 payload 5,464 B,
2 pages, 211 blocks; ALL PASS; wt-chain-build-2.log, wt-gate2-e2e-*.log),
with a.py and b.py unchanged by the new c.py, as on 2026-11-10 (section 3;
7be2248d). Then the tree start from the landed text:

    $PY bootstrap/stage3/make_c.py --starts tree --sweeps 12 --passes 64 --workers 8

716.1 s, two passes: it began at 43,771.8 bits, ended
at 43,759.8 bits, 15,247 B, R2 payload 5,471 B, 56.3 bits (7.0 B) worse,
and the tree's c.py stays (wt-make_c-tree.log); its record is kept as
measurements/wt-tree-confirm/. The full search's record, make_c.json,
make_c.prov.json and the run log make_c-20261201-004227.log, is in
bootstrap/build/stage3/, and status.py reads c.py and make_c's chain as
fresh (wt-make_c-chain-rebuild.log, wt-status-after-c.log).

The release ids, before stage 4 on 2026-12-01. Every tool of stages 4 and
5 then took the release from bootstrap/release.json, and release.py
checked it at import against the raw objects in stage5/git/; the analyzer
light refuses release 1's commit, which has no analyzer/commands/
(0e167372). For this run release.json and stage5/git/ named the export of
2026-12-01 under the tag release-2-export (0e167372), and on line 5 of
stage4/stage-4-readme.md the one word release-1-export became
release-2-export, since the file goes into d.ata as it is. Since e723c6ef
(2026-12-02) release.json keeps the repository's name alone, stage5/git/
holds release 1's pair only, and release.py reads the release from git
when a tool needs it (section 0); the owner's question that led to it
opens section 8. On 2026-12-02 the release still resolved through
~/src/paper-store-rel to the export of 2026-12-01, and the remake of
stage 4 below read it.

Stage 4, with the analyzer light:

    $PY bootstrap/stage4/e2e_d.py all --fresh --date 2026-12-01 --workers 8
    $PY bootstrap/stage4/unit_d.py

15 min 07 s (r2-stage4.log), verdict OK. The tree from the
export's commit: 142 files, 1,788,147 B written (5.3 s); stage 4's tree
rule d.ata-2026-11-30 keeps five of the analyzer's commands, ladder,
export-facts, union-base, close and merge-facts (d.ata.json; the cut came
with commit 6998615a), with no flag. d.py 13,004 B,
sha256 d54c9fe4de4262f5, as before; its block coded by the new d() is
3,917 B at (0,1,2,3,5,8,12,16). The order search took 23.7 s: four tuples
tied at the objective's 3,925 B, (0,1,2,3,5,8,12,16), the same with 35 or
with 36 added, and (0,1,2,3,5,8,12,21), and with no orders.json present the
fewer orders and then the lower ideal count won, 3,915.8 B against
3,916.5 B for (0,1,2,3,5,8,12,21) (orders.json, choice; section 6, Ties
and defaults). d.ata 197,393 B from a
stream of 1,740,930 B in 136 files; the pack 795.0 s (its encode 416.6 s,
its check's decode 375.5 s); the payload 201,321 B, sha256
cd3f4290c7963dc0, 15,664 B under the two-page line of 216,985 B; the
sheets 82.1 s, 2 pages headed "BOOTSTRAP RELEASE" and the first 8 hex
of the export's commit, holo3
byte-exact on both variants (arch 18.8 s and 2,525.5 MB peak, arch40 34.8 s
and 2,957.1 MB). unit_d.py: ALL OK in 81.2 s. status.py then read c.py and
all of stage 4 as fresh (r2-status-after-stage4.log).

Stage 3's checks, which read a stage-4 build and so came after it (17.5
minutes, r2-stage3-gates.log, beside stage 5's pack):

    $PY bootstrap/stage3/unit_c.py
    $PY bootstrap/stage3/e2e_c.py run free --case upper
    $PY bootstrap/stage3/e2e_c.py run free --case lower

unit_c ALL OK in 11 s; e2e_c 8.5 and 8.8 minutes: c.py reads the pages,
closes on the payload's 201,321 B and sha, and d.py restores the 142-file
tree with no difference (c.py 45.0 and 58.0 s at 111.5 and 114.0 MB peak,
d.py 462.0 and 471.1 s; build/stage3/e2e/result_c_free_{upper,lower}.json).

Stage 5, section 2's commands as they stand:

    $PY bootstrap/stage5/export_tag.py
    $PY bootstrap/stage5/pack_e.py --out bootstrap/build/stage5/cm2 --jobs 8
    $PY bootstrap/stage5/finish_e.py bootstrap/build/stage5/cm2
    $PY bootstrap/stage5/roundtrip_e.py bootstrap/build/stage5/cm2-final/payload.bin bootstrap/build/stage5/rt-cm2-final --jobs 8

The export (tag.json): the export's tree, the one release.json then named,
2,879 files, 64,038,146 B, 38 with the exec bit, 24 empty, no links. The pack,
4,431.5 s on eight jobs: e.ata 11,327,887 B. The finish: e.py 53,263 B
assembled, 40,615 B stripped with its three head lines, payload.bin
11,371,008 B, sha256 ec6771b294396b9d, the ustar of e.py and e.ata
(release 1's was 9,703,936 B, GENESIS.md). The round trip, 70 min 11 s:
e.py ran 4,209.8 s and restored 2,879 files, 64,038,146 B, 0
differences, the export's tree, the git checks ok (rt.json). status.py
after stage 5: 13 fresh, 0 stale, 0 absent,
3 not named, the three print lines, since no set was named yet
(r2-status-after-stage5.log).

The print set and its simulations:

    $PY bootstrap/rebuild_v2.py --date 2026-12-01 --stage5 bootstrap/build/stage5/cm2-final/payload.bin --simulate --simulate-workers 8 --twice
    $PY bootstrap/status.py --print bootstrap/build/print/current
    $PY bootstrap/run_sections.py --print bootstrap/build/print/current --write

rebuild_v2 ran at HEAD 0e167372 with no changed path (r2-print-set.log)
and built into build/print/2026-12-01-0e167372/. Stage 5's rows were the
three rows of record of that day: c2-cmy-r0850, c2-cmy8-r0775x0850x0700
and c2-k-r0850, all @52x36 at q 0.7 on A4 with 6 mm margins; the rows of
release 2 were set on 2026-12-02 (below). The rows' pages: 11 (cmy), 8
(cmy8) and 21 (K) (sheets.json). The simulations: cmy VERIFIED, K 27,094 of 27,018,
1,420.9 cpu s, 15,111.0 MB peak; cmy8 VERIFIED, K 30,060 of 27,018,
3,342.2 cpu s, 15,475.0 MB peak; K VERIFIED, K 26,862 of 26,859,
3,793.3 cpu s, 14,595.7 MB peak (simulate.json, eight workers each). The
build: the two runs and the three simulations, 45 min 47 s; the second
run's MANIFEST.txt and SHA256SUMS byte-identical to the first's
(r2-print-set-rebuild_v2.out); it landed, rebuild_v2's exit 0
(r2-print-set.log). Its files: print-2026-12-01.pdf 3,879,509 B, sha256
ebcabc82840abe0b, print-2026-12-01-vector.pdf 971,646 B, sha256
decd4a48f414c233, chain-2026-12-01.pdf fb89f3499025f652, the stage-4 pages
stage4-ps/page000.ps b9ca8966f86c1023 and page001.ps 4c4effb0e436180e,
the stage-5 jobs' print.pdf 383fb90685b024f3 (cmy), fc7c5d6528480d08
(cmy8) and 23f7b7f5ebbe82a6 (K) (SHA256SUMS). status.py on the set:
"status: 19 fresh, 0 stale, 0 absent"; run_sections.py --write: the
sections stage1, stage3, stage4 and stage5 in the four stage READMEs and
readme-stage1, readme-stage3, readme-stage4 and readme-stage5 in
README.md. No earlier set was in that checkout's build, so no comparison
ran (section 4). It is the print set of the run of
2026-12-01, and the generated sections of the READMEs show it.

The rows of release 2. The owner asked on 2026-12-02, "given our
experience with cmy8 decoding in stage-5 experiment e049, what would be
the right rungs? M one down Y one up? different thoughts?", and decided:
"CMY8: r0775 / r0775 / r0700, M down only", "CMY: take the weaker stream
done 1.", "K: leave as is." So the stage-5 rows of release 2 are
c2-cmy-r0850x0775@52x36 and c2-k-r0850@52x36 for the HP M281 and
c2-cmy8-r0775x0775x0700@52x36 for the Xerox AltaLink C8245, all at q 0.7
on A4-6mm (rebuild_v2.py, STAGE5_ROWS, since e723c6ef). In the cmy8 row
the three rates are C, M and Y: cyan and magenta at r0775, yellow at
r0700; M went from r0850 to r0775, the plane that failed in experiment 049
at a cell error equal to C's. In the cmy row the two rates are its two
streams, hi and lo: hi at r0850, and lo, the stream that reads worse on
that printer, at r0775, down from r0850. The K row stays. For the payload
of 11,371,008 B the planner gives 11 (cmy), 8 (cmy8) and 21 (K) pages,
the same counts as for the rows of 2026-12-01 (e723c6ef). The print set
above was made with the rows of 2026-12-01.

Stage 4 again, 2026-12-02. From the clean HEAD e723c6ef, with the
release resolving to the export of 2026-12-01 as above, stage 4 was made
again with section 2's command and the round's date:

    $PY bootstrap/stage4/e2e_d.py all --fresh --date 2026-12-01 --workers 8

14 min 47 s (refresh.log, r3-stage4.out), exit 0: the tree 142
files, d.ata 197,393 B, sha256 39d66691e57d1578, the payload 201,321 B,
sha256 cd3f4290c7963dc0, the bytes of 2026-12-01, 2 pages, holo3
byte-exact on both variants; build/stage4/stage4.json is written
2026-12-02T23:14:46, the time the generated section of stage4/README.md
shows. Stage 5's export record was written again for the existing export
(`export_tag.py --check --record`, r3-export-record.log). Stage 5 kept the
pack of 2026-12-01; no finish, round trip or print
set ran that day (refresh.log). Records made before a tool changes read
as stale in status.py until they are made again.

What the round changed in the tree, in its commits:

- 37ed6645: the study's search-support patch, seven files, and the
  proof-step fix in stage1/make_typed.py; the bootstrap fast lane 192
  passed, 23 skipped, the skipped ones needing a chain build.
- 47e8b04d: the counting rule 2497 in every copy of the decoder
  (section 6, Writes into the tree) and stages 1 and 2 at 2,684 typed: the
  frozen spellings, the reader template and its two generated readers,
  a_readable_upper.py, two new seeds of a.py's search, stage1/qr/ with its
  records; 23 files; 207 passed, 8 skipped.
- 7be2248d: stage3/c.py, its seed and its seeds README line; 210
  passed, 5 skipped.
- 0e167372: the release ids; 210 passed, 5 skipped, and the
  default fast lane 2,065 passed, 89 skipped.
- 7b61a0dd: the records of the round as of the print set, the
  generated sections regenerated from it; no code but four lines of a
  docstring.
- 674c15f2: the one deeper exploration's result, no state under
  2,684 typed characters, into the decision record, and one line into the
  TODO; no code, no stage and no number of the chain changes.
- e723c6ef (2026-12-02): the release read from git and the
  stage-5 rows of release 2, release.json down to the repository's name
  and the two raw objects written on 2026-12-01 removed; the bootstrap
  fast lane 222 passed, 1 skipped, the default fast lane 2,065 passed, 89
  skipped.

What a cold operator would otherwise not know from this round:

- **No hand step for the release ids.** Every tool reads the release from
  git when it needs it (section 0). The tag word on line 5 of
  stage4/stage-4-readme.md is still spelled in the file and reads
  release-2-export.
- **Where the release is read from:** section 0. A checkout past its tag
  carries the tagged release, not its HEAD, and says on stderr how many
  commits HEAD is past the tag (release.py).
- **When no release resolves.** Importing a module of bootstrap/ runs no
  git and needs no release. A tool that needs an id and finds no release
  stops with one message and no traceback, beginning "release.py: the
  release cannot be resolved.", then what each of the two places held and
  what to do: check out the tag or a branch that contains it, `git fetch
  --tags` in a clone without tags, `git clone --branch release-N-export`
  where there is no .git at all. A checkout that has release-N-export tags
  of which HEAD reaches none stops without trying the clone; a lightweight
  tag does not count; a tag whose objects do not agree with each other
  stops the run (release.py). status.py then lists its comparisons with the
  release as not checked, with release.py's message, and the two header
  tests skip their release part (e723c6ef).
- **Open:** the convergence driver's gate against its own pick (section
  6); make_c's default of 3 passes, below the 7 the kept start needed
  (section 3); the rows of release 2 have
  no page and no simulated decode in this section's records (above);
  stage 5's pack, finish and round trip and the print set were not run in
  the trial in a release checkout (section 8).

## 8. From a release checkout, without the searches (2026-12-02)

The owner, 2026-12-02: "will release-2-export be able to regenerate
stage-1 - stage-5 in its main if the commit id are read out at runtime?
they don't need to optimize, they can use what we worked out now." This
section is for a person who has cloned the public repository at its
release tag,

    git clone --branch release-2-export https://github.com/caronni/paper-store-rel

and works in that checkout. It holds for a release whose commit carries
release.py as e723c6ef wrote it, which reads the release from git (section
0); release 2 does.

What the chain needs there, of section 0's list: the venv `env/` built per
the header of requirements.txt, with the import check; Ghostscript, a C
compiler, the two macOS typefaces and the OCR-B typeface ($OCRB_FONT,
section 6); the cores, memory and time of section 0; `--diag 8023` on
every holo.receiver decode. And git with the release tag: HEAD at or past
an annotated tag release-N-export (a shallow clone at the tag serves; a
clone without tags needs `git fetch --tags`; an unpacked archive without
.git does not resolve from itself, release.py). It does not need the clone
`~/src/paper-store-rel`, the searches' throwaway clones under
build/extreme/, or any earlier build.

The commands, in order, with `PYTHONPATH=src:.` and `$PY` as in section 0
and `D` the date the pages carry (2026-12-01 in the run of section 7):

    $PY bootstrap/stage1/chain_v2.py build --out bootstrap/build/sheets/stage1
    $PY bootstrap/stage4/e2e_d.py all --fresh --date D --workers 8
    $PY bootstrap/stage5/export_tag.py
    $PY bootstrap/stage5/pack_e.py --out bootstrap/build/stage5/cm2 --jobs 8
    $PY bootstrap/stage5/finish_e.py bootstrap/build/stage5/cm2
    $PY bootstrap/stage5/roundtrip_e.py bootstrap/build/stage5/cm2-final/payload.bin bootstrap/build/stage5/rt-cm2-final --jobs 8
    $PY bootstrap/rebuild_v2.py --date D --stage5 bootstrap/build/stage5/cm2-final/payload.bin --simulate --simulate-workers 8 --twice
    $PY bootstrap/status.py --print bootstrap/build/print/current

Stage 3's checks, which read a stage-4 build, and unit_d.py run after
stage 4, as in section 7.

What reproduces section 7's bytes. Stages 1 to 3: the chain build makes
a.py, b.py, the data sheet, the R2 pages and the QR codes from the tracked
texts, and no search runs; converge.py, make_c.py and the order checks
are not needed, since their results are the tracked texts (sections 3 and
7). So a.py (743 characters; typed 2,684 upper and 2,686 lower), b.py
(sha256 950eaf9998243517) and c.py's R2 payload (5,464 B on 211 blocks)
are section 7's (the trial below). The pages of stages 1 to 3 of a print
set built there are made from the same texts and the same --date; the
trial below built no print set, so it compared no pages.
What carries the checkout's own
commit. Stages 4 and 5: stage 4 cuts d.ata from the release commit, here
the commit of the checkout's own tag, and its pages' header names that
commit's first 8 hex; stage 5 exports the checkout's own tag, e.py restores
it, and finish_e.py puts git's raw commit and tag objects into e.py
(e723c6ef). Stage 4's payload came out section 7's bytes in the trial
below, whose cut held the same files; its pages did not, since their
header names another commit; stage
5's payload, pages and sizes are the checkout's own. In the print set the
stage-4 header, which print-D.pdf holds too (make_sheets_v2.py,
--commit), names the checkout's commit, and the folder is
build/print/D-<HEAD8>/ of the checkout. rebuild_v2's precheck passes
c.py's status line without make_c.json, as fresh and not checked
(rebuild_v2.py), and the stage-5 rows are those of release 2 (section 7).

What cannot be regenerated there. The generated sections of the READMEs:
run_sections.py reads build/stage3/make_c.json, the record of the c.py
search (run_sections.py), a build output that only make_c.py writes, so
the tracked READMEs keep the sections this round wrote. The comparison
with an earlier set (section 4): a fresh checkout holds none, and its own
records are the reference. The searches themselves are not needed to
regenerate the chain.

What was tried, 2026-12-02, in 18 minutes (the logs named here are in
bootstrap/build/extreme/logs/, refresh.log holding a line for each step):
a release checkout made from an export of the private repository at
e723c6ef, 2,882 files without bootstrap/test_release.py, put into
bootstrap/build/extreme/export-try/paper-store-rel, a throwaway git
repository with one commit and an annotated tag release-2-export
(refresh.log). There, with this machine's interpreter, Python 3.15.2, and
its typefaces: `release.resolve()` gave that repository itself, its own
commit and the tag release-2-export, dated 2026-12-02 (try-resolve.log);
`chain_v2.py build` gave a.py 743 characters, sha256 6372c4953e030372,
typed 2,684 upper and 2,686 lower, b.py 950eaf9998243517, the R2 payload
5,464 B on 2 pages, 211 blocks, section 7's values (try-chain-build.log);
`stage4/e2e_d.py all --fresh --date 2026-12-01 --workers 8` ended 0 with
the tree 142 files, d.ata 197,393 B, sha256 39d66691e57d, the payload
201,321 B, sha256 cd3f4290c796, section 7's bytes, 2 pages, holo3
byte-exact on both simulated variants, and the pages' PDF c03626c6c1b8,
another file than the remake's of 2026-12-02, since its header names the
throwaway repository's commit (try-stage4.out, the lines "stage4:");
`stage5/export_tag.py` ended 0, the repository's own tag exported and
checked against its tree, 2,882 files, 64,229,264 B (try-export_tag.log).
Not run there: stage 5's pack, finish and round trip, the print set and
its simulations, stage 3's checks and unit_d.py; nor a clone of the public
repository from GitHub. The trial's tag is a throwaway, not a release. A
checkout past its tag, a shallow clone and an unpacked archive were tried
only in throwaway repositories (e723c6ef).
