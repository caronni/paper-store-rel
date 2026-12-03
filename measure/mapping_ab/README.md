# mapping_ab: the same captures decoded by two trees

A measurement, not an experiment. Branch composite-pose moves the
receiver's cell-to-pixel mapping into one module
(src/holo/receiver/docs/MAPPING-PLAN.md); its next steps move the last
bits of sample points and native affines, and the fixes after them change
results on purpose. This harness decodes the same real captures with the
tree before and the tree after a step and says what changed; the slow
lane's tests/_h3_decode_diff.py covers simulated fixtures only.

## Files

- `cases.json`: the cases, each with its captures (path, bytes, sha256,
  dpi), the decode's arguments as the record has them, the expected
  payload sha256, what the record says, and where each fact comes from.
- `run.py`: `export COMMIT` puts `git archive COMMIT src confetti3.py`
  into `scratch/mapping/ab/trees/<8 hex>/` with the full id in `AB-COMMIT`;
  `decode` runs the cases with one such tree, one decode at a time.
- `compare.py`: two labels, case by case; a plain table and a JSON.
- `_common.py`: paths and the case list.
- `src/holo/receiver/tests/test_h3_mapping_ab.py`: the comparison on
  two tiny hand-made run folders (fast lane, no decode).

## How to run

From the worktree, with the project's interpreter:

    cd <repo>
    PY=env/bin/python
    PYTHONPATH=src:. $PY -m measure.mapping_ab.run export 29017a2f
    mkdir -p scratch/mapping/ab/logs
    PYTHONPATH=src:. $PY -m measure.mapping_ab.run decode \
        --tree scratch/mapping/ab/trees/29017a2f --label base-29017a2f \
        > scratch/mapping/ab/logs/base-29017a2f.log 2>&1
    PYTHONPATH=src:. $PY -m measure.mapping_ab.compare base-29017a2f after-XXXXXXXX

`--case NAME` (repeatable) picks cases for `decode` and `compare`. A
label is a plain folder name, `[A-Za-z0-9][A-Za-z0-9._-]*`, and never
`trees`, `compare` or `logs`.

`decode --workers 1` (since 2026-11-14) gives the receiver's
deterministic run (API.md section 7: one worker is the reference for
every gate). Two trees compared at one worker differ by what the trees
do and by nothing else, so there is no noise floor to read against. It
costs more: the stage-4 capture at 540 dpi took 372 s at one worker
against 34 s at eight, so pass `--timeout-min` for the 2400 dpi cases.
A one-worker run and an eight-worker run of one case read SETUP DIFFERS
when compared, as they should.

What `decode` does per case: it checks each capture's size and sha256
against `cases.json`; it runs `python -P -m holo.receiver decode` with
the case's captures and arguments plus `--workers 8 --diag 8023
--run-dir <case>/run --out <case>/payload.bin`, the working folder
`scratch/mapping/ab/<label>/<case>/`, `PYTHONPATH` the tree's `src/` only,
every `HOLO3_*` variable removed (the run folder's `tree` file then reads
`HOLO3_COLOR_ROW_ADOPT=last`, as in the record), and
`GIT_CEILING_DIRECTORIES` set so that file does not name the worktree's
commit in place of the exported one. Output goes to `decode.log`; wall
time, process cpu (user + system of the child), exit code, the tree's
commit, the captures' paths, sizes and sha256 (since 2026-11-14) and the
payload's sha256 go to `ab-run.json`.

It holds an exclusive lock on `scratch/mapping/ab/.lock` for its whole
loop over cases; a second `decode` finds it held and exits 3. It skips a
case whose `ab-run.json` exists and refuses a case folder that exists
without one. Immediately before each decode, after the captures are
hashed, it reads the process list; if a receiver decode (by module, by
`holo/receiver/__main__.py` or by `confetti3.py`) or an analyzer pass it
did not start is running, it starts nothing, prints the lines and exits
3. A decode longer than 20 minutes (`--timeout-min`) gets SIGINT, then
SIGKILL after 180 s, and the record says so.

## Cases

| case | captures | arguments | record | source |
|---|---|---|---|---|
| k-stage4-90pct-540 | scratch/typed-11-08/stage3p1-600dpi-vec.pgm | `--dpi 540 --format c3-k-r0547@35x24 --max-pages 2` | VERIFIED 201,817 B at 770, 77.9 cpu-s | run.16973/argv; docs/EXPERIMENT-LOG.md:29 |
| k-stage4-100pct-600 | scratch/typed-11-08/stage3p1-600dpi.pgm | `--dpi 600 --format c3-k-r0547@35x24 --max-pages 2` | no holo3 decode; c.py read it whole | docs/EXPERIMENT-LOG.md:28; bootstrap/stage3/FIRST-TILE-2026-11-08.md:10 |
| k-e048-a-strips-2400 | scratch/e048/captures/fine-k-cuts-2400-{1,2}.tiff | `--dpi 2400 --dpi 2400 --format c2-k-r0547-p300@20x20 --max-pages 1 --complete` | M4: VERIFIED 43,825 B at 219, 847.0 cpu-s, 2.5 min | experiments/048-fine-k-cuts-p300.md:103 |
| cmy-e048-d-600-whole | scratch/e048/captures/fine-cmy-cuts-600-whole.tiff | `--dpi 600 --format c2-cmy-r0547-p200@20x20 --max-pages 1 --complete` | D0: VERIFIED 96,300 B at 796, 1,104.2 cpu-s, 3.6 min | experiments/048-fine-k-cuts-p300.md:360 |
| cmy-e048-d-2400-1 | scratch/e048/captures/fine-cmy-cuts-2400-1.tiff | `--dpi 2400 --format c2-cmy-r0547-p200@20x20 --max-pages 1 --complete` | D3: open at 352, 1,303.7 cpu-s, 3.9 min | experiments/048-fine-k-cuts-p300.md:364 |

Capture paths are under . Choices made here:
sheet A is run M4 (`--complete`), not M3, because a run that stops at the
close stops at a moment the workers' timing picks, while `--complete` runs
the frontier dry; sheet D at 2400 is D3 (the first 2400 capture). The
stage-4 runs leave out the driver's `--snapshot-every 5`, which changes
only when facts.npz is written. The 100 % print's arguments are
run.16973's with the capture's own dpi.

## Reading the comparison

One line per case. The line is this measurement's own outcome, not the
analyzer's verdict. SETUP DIFFERS: the two decodes were not run the same
way, and the line names what differs, from the two `ab-run.json` files:
the decode's arguments (argv[0] dropped, the case folder written
`<case>`), the captures' sha256 (a record written before 2026-11-14
keeps none; the decode's own CaptureOpen events stand in), the Python
version, or the `HOLO3_*` variables removed. Otherwise SAME DECODE:
status, payload sha256, the certificate keys and bits, and every
placement's address (page, turn, page origin) agree; or DIFFERENT, which
names what differs. Beside it, the largest native-affine shift: for each
placement on both sides at the same address, the term-wise difference of
the two native affines applied at the centres of the window's four
corner cells, in native pixels, and how many of those affines are
bit-identical; when placements' routes or cells differ, their counts;
and the page fields: for each (page, plane) whose PlaneField both sides
hold, the largest term-wise difference of its delta in printed dots and
whether it is bit-identical, and a field on one side only. The page
fields are information, not part of SAME DECODE. The block per case adds
the certificate and placement counts, certificates whose source differs,
the shared placements, bit-identical affines and largest shift per route
(a placement whose route differs is counted under `A->B`), up to 20
window ids per kind (only on one side, at another address, route
differs, cells differ; all of them in compare.json), each field, the
jobs per plugin, and cpu and wall. `compare` exits 0 either way.

The geometric column measures native affines, so a change in how
placement writes them is seen directly, while a change in how a reader
makes its sample points is seen only through outcomes (certificates,
placements, refinements); the last-bit size of such a change is proven by
its own before-and-after elsewhere, not here.

Read every comparison against the noise floor of two runs of one tree:
with 8 workers the order of jobs is not fixed, so two runs need not agree
(API.md section 9: the workers-8 certificate set is race-dependent), and
a run that stops at the close (the two stage-4 cases have no
`--complete`) stops when the workers' timing says. Measured 2026-11-14,
`base-29017a2f` against `base-29017a2f-again` (both at 29017a2f, all
five cases):

| case | outcome | shared | bit-identical | per route: shared / bit-identical / largest shift | only A / only B | certificates A / B, only A / only B | page fields |
|---|---|---|---|---|---|---|---|
| k-stage4-90pct-540 | DIFFERENT (certificates) | 132 | 132 | chain 126/126/0; word 5/5/0; word->chain 1/1/0 | 0 / 1 | 770 / 770, 2 / 2 | none |
| k-stage4-100pct-600 | DIFFERENT (certificates) | 134 | 134 | chain 127/127/0; word 7/7/0 | 0 / 0 | 769 / 768, 4 / 3 | none |
| k-e048-a-strips-2400 | DIFFERENT (placements) | 741 | 723 | chain 393/393/0; correlation 147/147/0; word 26/26/0; chain->correlation 14/14/0; correlation->chain 9/9/0; refine 140/134/1.75 px; chain->refine 2/0/0.501 px; refine->chain 4/0/1.79 px; refine->correlation 6/0/2.27 px | 9 / 4 | 219 / 219, 0 / 0 | none |
| cmy-e048-d-600-whole | SAME DECODE | 73 | 71 | chain 8/8/0; refine 64/63/0.126 px; refine->chain 1/0/0.353 px | 0 / 0 | 796 / 796, 0 / 0 | 3 on both, 1 bit-identical, largest 0.0801 dots |
| cmy-e048-d-2400-1 | DIFFERENT (certificates, placements) | 431 | 67 | chain 44/44/0; correlation 21/21/0; refine 321/2/8.31 px; chain->refine 26/0/4.00 px; correlation->refine 11/0/3.14 px; refine->chain 6/0/3.14 px; refine->correlation 2/0/2.08 px | 15 / 32 | 352 / 353, 0 / 1 | 3 on both, 1 bit-identical, largest 0.0378 dots |

No placement was at another address and no placement's cells differed;
every payload was the expected one (sheet D at 2400 dpi stays open on
both sides) and no shared certificate's bits differed. What this says:
between two runs of one tree, a placement on the chain, word or
correlation route that keeps its route has a bit-identical native affine
(all 904 of them over the five cases, and the 24 that changed among
these three routes as well); a refined placement need not (6 of 140
differ, by up to 1.75 px, on sheet A at 2400 dpi; 1 of 64, by 0.126 px,
on sheet D at 600 dpi; 319 of 321, by up to 8.31 px, on sheet D at
2400 dpi), nor need one whose route changed (up to 2.27 px on sheet A,
4.00 px on sheet D at 2400 dpi); and the page fields of sheet D move by
up to 0.080 dots. In a later comparison, a nonzero shift on a placement
that is chain, word or correlation on both sides is the tree's doing; a
shift on a refined placement, or a change of route, is read against
these numbers.

Sheet D at 2400 dpi has two ways through the schedule at eight workers,
on one tree. Four runs, two of each tree (the trees differ by last bits
only, section Results):

| label | tree | colour jobs: fits / assemblies | refine.color jobs / adopting | tiles.scan jobs | field solves | process cpu | certificates |
|---|---|---|---|---|---|---|---|
| base-29017a2f | 29017a2f | 18 / 387 | 1,213 / 585 | 2,332 | 7 | 1,244 s | 352 |
| base-29017a2f-again | 29017a2f | 21 / 425 | 1,825 / 836 | 2,714 | 7 | 1,716 s | 353 |
| after-4f8927dc | 4f8927dc | 20 / 10 | 639 / 253 | 1,333 | 5 | 910 s | 355 |
| after-4f8927dc-again | 4f8927dc | 18 / 399 | 1,218 / 588 | 2,381 | 7 | 1,202 s | 352 |

In three runs the colour lane assembles each new placement as it comes
(about 400 assembly jobs), with refinements and scans between them. In
the third run of the table the second field solve came late (669 events
after the first, and its event counts 14 observations for the first
plane; in the other three it came 91 to 114 events after the first, on 2
to 6), no assembly job ran after it, placement ran alone for about 6,000
events, the colour lane then re-fitted once per level, and the decode
ended with a quarter less cpu and three more certificates. The code
agrees with that reading: a head that owes a refit to a newer field
revision does not assemble (`color_region._color_stage`: "a refit debt
outranks an assembly debt"), and a refit is priced by the count of fits
so far, behind placement. What makes the second solve late in one run
of four was not traced. The
same tree took either way (`after-4f8927dc` against
`after-4f8927dc-again`: 153 placements with another route, 113 of them
chain on one side and refined on the other, shifts up to 7.13 px, and
every placement that is chain or correlation on both sides
bit-identical). So on this case a comparison of two trees is read only
between runs that went the same way; the count of assembly jobs tells
which.

## Cost

One decode at a time. Measured at 29017a2f on this machine (10 cores):
34 s, 34 s, 142 s, 203 s and 224 s wall for the five cases in the table's
order, 10.6 minutes in all, 3,391 cpu-s. Disk under
`scratch/mapping/ab/<label>/`: 65 MB, 61 MB, 1.4 GB, 109 MB and 2.1 GB
(the run folders hold the decimation pyramids); an exported tree is 15 MB.

## Results

One entry per comparison, newest last.

### 2026-11-14, the baseline at 29017a2f

Branch composite-pose after its steps 0 to 5, which moved no bit of any
result, so this is also what main gives. Label `base-29017a2f`.

| case | outcome | certificates | wall | the record |
|---|---|---|---|---|
| k-stage4-90pct-540 | verified | 770 | 34 s | verified at 770 |
| k-stage4-100pct-600 | verified | 769 | 34 s | none: the first holo3 decode of this capture |
| k-e048-a-strips-2400 | verified | 219 | 142 s | verified at 219 |
| cmy-e048-d-600-whole | verified | 796 | 203 s | verified at 796 |
| cmy-e048-d-2400-1 | open | 352 | 224 s | open at 352 |

Every payload is the expected one. In both stage-4 cases every placement
sits at the native level (134 and 132 of them) and none at the coarsest
level, whose scale is not a whole number (3/2 at 600 dpi, 27/20 at 540):
`place.region_frame` takes `int(level.scale)`. That is the truncated
scale of MAPPING-PLAN's item 4, seen on real captures.

The second runs (`base-29017a2f-again`) give the noise floor in the
section above.

### 2026-11-14, steps 6 and 7: 29017a2f against 4f8927dc, eight workers

Step 6 (K's sample points read through the pose) and step 7 (placement
writes its native affine through `page_map.to_native`) move last bits
and nothing else by their own proofs. Labels `base-29017a2f` and
`after-4f8927dc`; for sheet D at 2400 dpi also `after-4f8927dc-again`,
the run that went the same way through the schedule as the base run
(the section above).

| case | outcome | shared | bit-identical | per route: shared / bit-identical / largest shift | only A / only B | certificates A / B, only A / only B | page fields |
|---|---|---|---|---|---|---|---|
| k-stage4-90pct-540 | SAME DECODE | 132 | 50 | chain 126/48/1.8e-12 px; word 6/2/1.3e-12 px | 0 / 0 | 770 / 770, 0 / 0 | none |
| k-stage4-100pct-600 | DIFFERENT (certificates) | 134 | 51 | chain 127/49/1.3e-12 px; word 7/2/1.3e-12 px | 0 / 0 | 769 / 769, 4 / 4 | none |
| k-e048-a-strips-2400 | DIFFERENT (placements) | 744 | 263 | chain 399/126/7.5e-12 px; correlation 150/53/5.1e-12 px; word 26/6/4.1e-12 px; refine 142/72/1.14 px; chain->correlation 12/3/4.1e-12 px; correlation->chain 5/3/1.8e-12 px; chain->refine 2/0/0.501 px; correlation->refine 1/0/0.923 px; refine->chain 2/0/1.37 px; refine->correlation 5/0/1.38 px | 6 / 7 | 219 / 219, 0 / 0 | none |
| cmy-e048-d-600-whole | SAME DECODE | 73 | 39 | chain 8/5/8.2e-13 px; refine 59/34/0.568 px; refine->chain 6/0/0.625 px | 0 / 0 | 796 / 796, 0 / 0 | 3 on both, 1 bit-identical, largest 0.0774 dots |
| cmy-e048-d-2400-1, same way (`after-4f8927dc-again`) | DIFFERENT (placements) | 433 | 207 | chain 67/26/8.1e-12 px; correlation 32/9/3.6e-12 px; refine 327/172/3.57 px; chain->correlation 1/0/9.1e-13 px; chain->refine 3/0/2.50 px; refine->chain 2/0/2.06 px; refine->correlation 1/0/2.09 px | 13 / 24 | 352 / 352, 0 / 0 | 3 on both, 1 bit-identical, largest 0.0123 dots |
| cmy-e048-d-2400-1, other way (`after-4f8927dc`) | DIFFERENT (certificates, placements) | 431 | 41 | chain 66/29/8.1e-12 px; correlation 31/8/3.6e-12 px; refine 187/4/6.44 px; chain->refine 3/0/1.48 px; correlation->refine 1/0/1.15 px; refine->chain 110/0/7.56 px; refine->correlation 33/0/6.42 px | 15 / 25 | 352 / 355, 0 / 3 | 3 on both, 1 bit-identical, largest 0.0801 dots |

Read against the noise floor:

- Every status and payload is equal, no certificate both sides hold has
  different bits, no placement sits at another address and no
  placement's cells differ, in all five cases.
- A placement that is chain, word or correlation on both sides moved by
  at most 8.1e-12 native px (948 of them over the five cases, sheet D
  at 2400 dpi counted from the run that went the same way; 326 are
  bit-identical). Between two runs of one tree these are bit-identical,
  so this is the trees' doing, and it is step 7 as measured on its own:
  the offset terms' last bits, bounded there at 1.2e-10 px.
- Refined placements, changes of route and which certificates exist near
  the close differ as they do between two runs of one tree: on sheet A
  up to 1.14 px on a refined placement and 1.38 px across a change of
  route (floor 1.75 and 2.27 px); on sheet D at 2400 dpi, between runs
  that went the same way, up to 3.57 px with 172 of 327 refined affines
  bit-identical (floor 8.31 px, 2 of 321); the stage-4 certificate sets
  by 4 tiles each way (floor 2 to 4).
- One reading is above its floor: on sheet D at 600 dpi two refined
  placements differ by 0.213 and 0.568 px and six went from refined to
  chain, by 0.176 to 0.625 px, where the one same-tree pair has one of
  each (0.126 and 0.353 px). One pair is a thin floor; the one-worker
  run of both trees below decides it: it was the order of jobs.

### 2026-11-14, steps 6 and 7 at one worker: nothing but last bits

Labels `base-29017a2f-w1`, `base-29017a2f-w1-again` (the same tree
again) and `after-4f8927dc-w1`; the two stage-4 cases and the colour
sheet at 600 dpi.

| case | pair | outcome | placements | bit-identical affines | largest shift | certificates, only A / only B | jobs per plugin |
|---|---|---|---|---|---|---|---|
| k-stage4-90pct-540 | one tree twice | SAME DECODE | 127 / 127 | 127 | 0 | 770 / 770, 0 / 0 | equal |
| k-stage4-90pct-540 | 29017a2f against 4f8927dc | SAME DECODE | 127 / 127 | 50 | 1.8e-12 px | 770 / 770, 0 / 0 | equal |
| k-stage4-100pct-600 | one tree twice | SAME DECODE | 131 / 131 | 131 | 0 | 769 / 769, 0 / 0 | equal |
| k-stage4-100pct-600 | 29017a2f against 4f8927dc | SAME DECODE | 131 / 131 | 48 | 1.3e-12 px | 769 / 769, 0 / 0 | equal |
| cmy-e048-d-600-whole | 29017a2f against 4f8927dc | SAME DECODE | 73 / 73 | 43 | 1.0e-12 px | 796 / 796, 0 / 0 | equal |
| k-e048-a-strips-2400 | 29017a2f against 4f8927dc | SAME DECODE | 752 / 752 | 272 | 7.5e-12 px | 219 / 219, 0 / 0 | equal |

One worker is deterministic on these captures: two runs of one tree
agree in every certificate, every placement's route and cells, every
native affine to the bit, and every plugin's job count (at 540 dpi:
calibrate 127, ctx 127, place 1,344, tiles.retry 177, tiles.scan 1,461;
at 600 dpi: 131, 131, 853, 246, 1,587). Between the two trees the same
holds except the native affines' last bits. So on these two captures
steps 6 and 7 changed the offset terms of placements by at most 1.8e-12
native px and nothing else, the schedule included. A one-worker decode
takes 364 to 461 s here against 32 to 36 s at eight workers, and it is
not the eight-worker decode slowed down: it places 127 and 131 windows
where eight workers place 132 and 134, and runs more jobs before the
close.

The colour sheet at 600 dpi settles the reading left open above. At one
worker the two trees give the same decode there too: 796 certificates
with the same keys, 73 placements with the same routes, every plugin's
job count equal (colour 65, refine.color 310, tiles.scan 1,496, fields
4), and the largest shift of a native affine is 1.0e-12 px, the 64
refined placements included (39 of them bit-identical); the page fields
differ by at most 8.4e-14 dots. So the refined placements that differed
by up to 0.57 px at eight workers differed by the order of jobs, not by
the trees. This case takes 679 to 694 s at one worker (680 to 690 s of
cpu, less than the 886 to 1,080 s the eight workers spend on it).

The K strips at 2400 dpi are the case where step 6 could have shown:
it moved the last bits of K's sample points, and K's refinement is a
search with a strict gate. It did not: 752 placements with the same
routes, 1,194 refinement jobs on both sides, and the 163 refined
placements moved by at most 7.5e-12 px like the rest. That case takes
734 to 745 s at one worker. The colour sheet at 2400 dpi was not run at
one worker.

### 2026-11-14, the exact scale in placement: 4f8927dc against f9c87511

The first fix that changes results on purpose (MAPPING-PLAN section 4,
the end): placement keeps a level's exact scale, so the coarsest level
of a capture whose native ppc is not an even multiple of 2 is no longer
dead. Of the five cases only the two stage-4 captures have such a level
(scale 27/20 at 540 dpi, 3/2 at 600 dpi). Labels `after-4f8927dc` and
`scale-fix-f9c87511` at eight workers, the same with `-w1` at one.

| case | workers | tree | status | certificates | placements: coarse level / native level | windows refused at the coarse level | place / calibrate / tiles.retry / tiles.scan jobs | wall | process cpu |
|---|---|---|---|---|---|---|---|---|---|
| k-stage4-90pct-540 | 8 | 4f8927dc | verified | 770 | 0 / 132 | 588 | 764 / 132 / 91 / 1,170 | 32.7 s | 104 s |
| k-stage4-90pct-540 | 8 | f9c87511 | verified | 769 | 125 / 52 | 46 | 224 / 160 / 192 / 1,238 | 40.8 s | 130 s |
| k-stage4-90pct-540 | 1 | 4f8927dc | verified | 770 | 0 / 127 | 1,172 | 1,344 / 127 / 177 / 1,461 | 364.0 s | 363 s |
| k-stage4-90pct-540 | 1 | f9c87511 | verified | 767 | 125 / 41 | 48 | 215 / 149 / 270 / 1,465 | (563.9 s) | 416 s |
| k-stage4-100pct-600 | 8 | 4f8927dc | verified | 769 | 0 / 134 | 361 | 506 / 134 / 96 / 1,123 | 31.7 s | 105 s |
| k-stage4-100pct-600 | 8 | f9c87511 | verified | 768 | 124 / 53 | 55 | 232 / 172 / 331 / 1,583 | 48.3 s | 169 s |
| k-stage4-100pct-600 | 1 | 4f8927dc | verified | 769 | 0 / 131 | 712 | 853 / 131 / 246 / 1,587 | 460.8 s | 460 s |
| k-stage4-100pct-600 | 1 | f9c87511 | verified | 769 | 124 / 47 | 62 | 233 / 166 / 641 / 2,071 | 501.2 s | 498 s |

The wall in brackets is not comparable: the slow lane ran beside that
decode. The eight-worker runs of f9c87511 had two workers' test runs
beside them, so read their cpu before their wall.

What the fix did, read at one worker, where two runs of one tree are
identical and the whole difference is the tree's:

- The coarse level is alive. About 125 windows place there on each
  capture, where none did, and the window passes that were refused at
  that level fall from 1,172 and 712 to 48 and 62 (`pose_refused`, the
  truncated pitch's own refusal, from 910 on the 540 dpi page to none).
- The result is the same: verified, the expected payload, 767 to 770
  certificates. No placement sits at another address, and the 41 to 52
  native-level placements both sides share have bit-identical native
  affines. Fewer windows place at the native level (41 to 53 where 127
  to 134 did), because the coarse level goes first and the done gate
  then suppresses native windows over certified tiles.
- It costs more. Process cpu rises by 14 % and 8 % at one worker and by
  25 % and 62 % at eight; at eight workers the 600 dpi page takes 48 s
  where it took 32 s. The work moved from failed window passes, which
  were cheap, to tile attempts at the coarse level: `tiles.retry` goes
  from 96 to 331 jobs on the 600 dpi page at eight workers and
  `tiles.scan` from 1,123 to 1,583. Evidence at 2 ppc, made from a
  capture of 3 or 2.7 ppc, certifies less per attempt than the native
  level does, and the native level then finishes the page.

So on these two captures the bug had a side effect that was in their
favour: a dead coarse level cost little, and a live one that is barely
coarser than the native level costs more than it saves. That is a
question about the ladder (does a level of scale 1.35 or 1.5 belong on
it?), not about the mapping, and it is the owner's.

The slow lane on f9c87511 with a fresh cache: 2,818 passed, 1 failed
(the instrument-import check); the five modules that hold the remaining
decodes, 75 passed; `tests/_h3_decode_diff` against the cache of
4f8927dc: 46 records, 0 differ. One simulated pair has such a level
(the mixed pair's capture B, 600 dpi, scale 3/2): at one worker its
coarse level now places 2 windows by the chain where it placed none
(`insufficient_support` and `pose_refused` gone there), certificates
and attempts are unchanged, and the pin a reviewer expected to move
(`test_h3_multires`, no union subject at 2 ppc) holds, because those
windows arrive over tiles that are already certified.

### 2026-11-14, the field at the cell's centre and float64 samples: 4f8927dc against a704f257

Two small fixes of the colour lane (MAPPING-PLAN section 4, the end),
measured together because each is far under the colour cases' noise
floor at eight workers. The colour sheet at 600 dpi at one worker,
labels `after-4f8927dc-w1` and `dc-a704f257-w1`. The scale fix lies
between the two trees and moves nothing at a whole scale, which is all
this case has.

| outcome | certificates, only A / only B | placements, routes | bit-identical affines | largest shift | page fields | jobs that differ |
|---|---|---|---|---|---|---|
| SAME DECODE, verified, the expected payload | 796 / 796, 0 / 0 | 73 / 73, none differs | 72 of 73 | 0.125 px, one refined placement | 3 on both, largest difference 0.0024 dots | refine.color 310 / 307, tiles.cond 58 / 57 |

The fields move by what the half cell predicts (at most
(step_y + step_x)/128 dots; 0.0024 here), one colour refinement lands an
eighth of a pixel elsewhere, three refinement jobs fewer run, and
nothing else differs: every certificate, every route and every other
job count is equal. The slow lane on a704f257: 2,831 passed; the decode
records against the scale fix's cache: 46 records, 0 differ.

### 2026-11-14, the aperture's centre: the tree before against acce84d0, one worker

The fix makes a pose the true map and has every reader look a
box-filtered raster up half a pixel later at an even width
(MAPPING-PLAN section 4, the end). Its prediction for a decode: at a
level whose pose aperture width is even, every native affine moves by
half a level pixel on both axes; at an odd width nothing moves; every
value read stays what it was. Label `centre-acce84d0-w1`; the before
sides are the newest one-worker runs of trees that differ from the
fix's parent in nothing these cases reach (`scale-fix-f9c87511-w1` for
the two stage-4 pages, `dc-a704f257-w1` for the colour sheet,
`after-4f8927dc-w1` for the K strips).

| case | aperture widths by level | outcome | certificates, only A / only B | placements | affines bit-identical | affines moved | jobs per plugin |
|---|---|---|---|---|---|---|---|
| k-stage4-90pct-540 | 1 (coarse), 2 (native) | verified, DIFFERENT by one placement | 767 / 767, 0 / 0 | 166 / 165 | 125, all at the coarse level | 40 at the native level, each by 0.707 px | equal, but place 215 / 214 |
| k-stage4-100pct-600 | 1, 2 | SAME DECODE | 769 / 769, 0 / 0 | 171 / 171 | 124 | 47 at the native level, each by 0.707 px | equal |
| cmy-e048-d-600-whole | 1 | SAME DECODE | 796 / 796, 0 / 0 | 73 / 73 | 73 | none; the 3 page fields are bit-identical too | equal |
| k-e048-a-strips-2400 | 1, 3, 6 (native) | SAME DECODE | 219 / 219, 0 / 0 | 752 / 752 | 512 | 240 at the native level, each by 0.707 px | equal |

0.707 px is half a pixel on each axis. So the prediction holds on every
case: the colour sheet, read at an odd width throughout, is the same to
the bit; on the K captures every certificate and every evidence job is
the same, K's 1,194 refinements on the strips included, and exactly the
placements at the even-width level have moved, by exactly half a pixel
each way. One window of the 540 dpi page is no longer placed: the done
gate reads a native point through the affine and was right at that
level only because its own half pixel cancelled the pose's; the probes'
fix, which follows, takes that half pixel out.

The slow lane on acce84d0: 2,882 passed; one measured pin moved and is
re-pinned (a read of the simulated offset page at the render's own,
true pose is now centred: wrong states with no field fall from 43,502
to 25,257 and the information per cell rises from 0.740 and 0.929 to
0.752 and 0.964); `tests/_h3_decode_diff` against the tree before: 46
records, 0 differ.

### 2026-11-14, the three probes: acce84d0 against eacc9e7b, one worker

The fix takes half a native pixel out of the points the regional seed,
the done gate and the contradiction alarm read through a native affine
(MAPPING-PLAN section 4, the end). Its prediction: no native affine, no
evidence and no certificate changes; what can change is which unplaced
windows the done gate leaves unplaced. Labels `centre-acce84d0-w1` and
`probes-eacc9e7b-w1`.

| case | outcome | certificates, only A / only B | affines bit-identical | placements only A / only B | place jobs | other jobs |
|---|---|---|---|---|---|---|
| k-stage4-90pct-540 | verified, one window each way | 767 / 767, 0 / 0 | 164 of 164 shared | 1 / 1 | 214 / 212 | equal |
| k-stage4-100pct-600 | verified, one window less | 769 / 769, 0 / 0 | 170 of 170 shared | 1 / 0 | 233 / 232 | equal |
| cmy-e048-d-600-whole | SAME DECODE | 796 / 796, 0 / 0 | 73 of 73, and the 3 page fields | 0 / 0 | 124 / 124 | equal |
| k-e048-a-strips-2400 | SAME DECODE | 219 / 219, 0 / 0 | 752 of 752 | 0 / 0 | 3,802 / 3,802 | equal |

So the prediction holds. On the 540 dpi page the window at the native
level that the aperture's centre alone had lost, region cells (0, 160)
to (200, 360), is placed again, and one other native window, (960, 160)
to (1160, 360), is left unplaced; on the 600 dpi page one native
window at the region's far edge, (0, 1374) to (200, 1574), is left
unplaced. Neither had led to a calibration or a certificate before:
every evidence job count and every certificate is the same, so these
were placements over tiles that were done already, and the gate now
sees it. Against the tree before both fixes (`scale-fix-f9c87511-w1`),
the two together leave the certificates and the evidence jobs of all
four cases as they were, move the native affines at even-width levels
by half a pixel on each axis, and place one window less on each stage-4
page.

The slow lane on eacc9e7b: 2,980 passed; `tests/_h3_decode_diff`
against the aperture-centre tree: 46 records, 0 differ.

### 2026-11-14, a pose's pitch by one function: eacc9e7b against a2feccbd, one worker

The fix writes a placement's stored pitch from its native affine at
every revision, where a refinement left the birth pitch standing; the
difference is a last bit or two. Labels `probes-eacc9e7b-w1` and
`pitch-a2feccbd-w1`, the two cases with refinements.

| case | refinement jobs | outcome | certificates | affines bit-identical | page fields | jobs per plugin |
|---|---|---|---|---|---|---|
| k-e048-a-strips-2400 | 1,194 (K) | SAME DECODE | 219 / 219 | 752 of 752 | none | equal |
| cmy-e048-d-600-whole | 307 (colour) | SAME DECODE | 796 / 796 | 73 of 73 | 3 of 3 bit-identical | equal |

Nothing the comparison reads differs. The slow lane on a2feccbd: 3,010
passed; `tests/_h3_decode_diff` against the probes' tree: 46 records, 0
differ.

