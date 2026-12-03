# MAIN-THREAD-2026-11-27: less work on the receiver's engine thread

This document is the brief the builders work from and the record of what was decided. "The engine
thread" is the thread that runs `_Engine.run` (`engine.py`): it pops, prepares, merges and folds,
and it is the store's one writer. Jobs run on a thread pool beside it.

## 1. The owner's orders (2026-11-27, verbatim)

"how can we take more work out of the main thread of the receiver?"

"now that the receiver in git main has again stabilized, what workplan would you suggest to reduce
the load on its main thread?"

On the plan of section 3: "this looks good, with one wrinkle: i'd rather have you do the
non-contested work first (there are a few obvious things to be done, which will pay off
regardless), and only then we do the measurements. [...]"

## 2. What is known, and from where

Read from the code and the record on 2026-11-27 by nine readers, each finding checked by a second
reader, the main ones read again by the lead. No decode was run for it.

**What the engine thread does.** At a pop (`engine._fill`): the row's retire, eligible, stage, its
price twice, then `prepare`, then the submit. At a wake (`_touch`, `_push_worker`): retire, stage
and price of every subscriber. At a merge (`_merge`, `_ingest`): each fact folded into the store,
new rows born, subscribers woken. After a merge that added certificates: the close count.

**The last measurement** is sheet H on 2026-09-21 (`LIFECYCLE-MEASURED-2026-09-21.md`): 12 workers
on machine 1, stopped by a signal at 480 s. Engine thread busy 199.4 s, waiting 275.6 s; jobs 4,397.9
cpu-s. Three things about it:
- machine 1 has 10 cores, 8 fast and 2 slow. Twelve workers and the engine thread filled it (9.1
  cores of job cpu), so its engine-thread seconds include waiting for a core.
- The 79.95 s spent in the scan and retry `prepare` (36,825 calls) include the tracer hashing
  every cut twice.
- The done check cost 56.75 s (25,028 calls); it sat in the place row's retire then and sits in
  its stage since 2026-10-03, with the same caches.
Nothing on the engine thread has been measured since.

**The done map** (`store.done_cells`). An unplaced window asks, at each wake and each pop, whether
every supported cell of its extent already lies on a certified tile. The answer is read off a map
of the whole region. The map's stamp counts every certificate of the run and every pose of the
region, so any certificate anywhere discards it, and the next ask rebuilds it by projecting every
placed window of the region, at every level, cell by cell (`tiles.project_done`). The per-page grid
of done tiles (`store.done_grid`) is rebuilt the same way, by walking every certificate. On the
withdrawn phase-2 tree one rebuild cost 2.8 to 3.2 s at 824 to 1,095 placements;
`STEP-TERMS-REVIEW-2026-11-25.md` picked "the done gate, exact and per pose" first and it was not
built (its section 9; `docs/TODO.md`, the done-map line).

**Tile cuts.** `prepare` of tiles.scan, tiles.union, tiles.retry and tiles.cond builds the tile's
decode input on the engine thread (`tiles.assemble_tile`, `assemble_union`): every covering
record's whole cell list is masked to the tile and contested cells are settled. These four are the
only engine-thread cut builders; tiles.local, tiles.planek and tiles.uplift already build theirs in
the job. A lane yields a cut exactly when the tile's cover holds a record from it: the cover and
the candidates use the same payload or cargo mask, and the owner settle drops no cell.

**Window mapping.** `color_region.region_window` maps a window's cells onto the page and into scan
pixels (up to 200 x 200 cells). It runs in `prepare`, on the engine thread, for the colour row
(every window of the lane-page before a fit, the owed ones before an assembly), refine.color,
tiles.local's colour arm, tiles.planek, tiles.swim, the field collection and tiles.uplift.

**Smaller.** `store.certificates()` copies the whole table on every call, and six prepares call
it. The intake hashes each scan twice (`ingest_captures`, then `ingest_capture`).

**The instruments.** The tracer times the engine thread by the wall clock only; its own hashing
sits inside the `prepare` seconds and its fold recorder inside the fold seconds; nothing counts the
done map's rebuilds; fold time is one number. The engine writes the scheduler state the pane shows
after a merge and before the refill, so the pane's "in flight" can never show every worker busy,
and a lone long job submitted after a merge is not shown at all. The trace's timeline samples at
the same low point.

## 3. The plan the owner took

1. The tracer made honest: a count and a clock on done-map rebuilds, fold seconds by kind of fact,
   the tracer's own work kept out of the numbers it reports, a CPU reading of the engine thread.
   *What became of it: built 2026-11-27, `96367a6d` (section 4.1).*
2. A baseline on two sheets (the healthy twin of page 7 and the stepped page 7), traced and
   bounded, fewer workers than fast cores.
   *What became of it: not made. No run was made from `96367a6d`; the two bounded decodes of
   2026-11-27 ran main's code only (`measure/main_thread/README.md`), and the before-and-after was
   not ordered (section 10).*
3. The done check, exact and per window.
   *What became of it: built 2026-11-27, `a424cbbb` (section 4.3).*
4. Tile cuts built in the job.
   *What became of it: built 2026-11-27, `f2964567` and `ec3f4544` (section 4.4).*
5. Window mapping out of the colour-side prepares, one certificate table per new certificate.
   *What became of it: built 2026-11-27, `40be4573` (section 4.5).*
6. The place row's anchor list kept by the placement fold.
   *What became of it: not built; nothing was ordered to build it (section 10).*
7. Folds: the colour row's cover made by its job, cells and reach recomputed only when their
   inputs changed, the pitch median kept.
   *What became of it: not built; nothing was ordered to build it (section 10).*
8. Start and end: the intake in parallel, the periodic snapshot packed off the engine thread.
   *What became of it: not built; nothing was ordered to build it (section 10). Each scan
   is hashed once since `b7363365` (section 4.2), a smaller item that was not this step.*

**Amended by the owner the same day:** the non-contested work is built first and the measurements
come after. Nothing is lost by that order: step 1 is the first commit, so a before-run can be made
later from that commit, with the meters on the old code.

## 4. The batch built now

Every item keeps the decode
what it was: the same facts, verdicts, events and, at one worker, the same schedule.

### 4.1 The instruments

Measurement code only, and the pane's count. A traced run's events, report, panes, snapshot and
payload stay byte-identical to an untraced one.
- **Fold seconds by kind of fact**: calls and seconds for each fact type folded, inclusive, as the
  callback table is.
- **A work meter** the store can charge by name (calls and seconds), with a null form when the
  trace is off; charged from the two rebuild branches of `store.done_cells` and `store.done_grid`
  (two guarded hooks). At the join of 4.3 (2026-11-27)
  those branches are gone, and the meter is charged by the per-window check instead: `done_hold`,
  `done_probe`, `done_judge` and `done_grid_next` (`measure/sched_trace/RUN.md` says what each
  counts).
- **The tracer's own work in a bucket of its own**: the input digests and the fold recorder's
  comparisons leave the `prepare` and fold figures; a busy figure without them stands beside the
  one there is.
- **The engine thread's CPU** beside its elapsed time, in the timeline and the summary.
- **In flight read after the refill**: the engine writes the pane's scheduler state once a loop
  turn after the fill, also while a stop drains; the trace's timeline samples there too.
- The reducer (`measure/sched_trace/report.py`) prints the new tables and still reads an older
  summary; `measure/sched_trace/RUN.md` says what each new figure is.

### 4.2 Each scan hashed once

`ingest_captures` hashes a scan to spot a duplicate and `ingest_capture` hashes it again. The
second read goes: the first hash is handed on. Other callers of `ingest_capture` keep working.

### 4.3 The done check, per window

The law stays to the bit: `window_extent_done(W)` is true exactly when `W` has a supported cell
and every supported cell of its extent is marked by at least one placed window of the region (any
level, its latest pose) whose extent holds the cell and whose pose maps the cell's centre onto a
done tile. What changes is how the answer is found.
- **Per placed window**, the tiles its extent's cells land on are probed once per pose and kept
  until that pose changes. A certificate re-probes nothing.
- **Per asking window**, only the placed windows whose extents overlap it are consulted, and an
  answer is kept until one of those poses changes or a tile it depends on becomes done.
- **The per-page grid of done tiles** is updated by the certificate that completes a tile, not
  rebuilt from all certificates; a grid once handed out is never written again.
- **Re-opening** (`reopened_done_windows`) emits the same keys as today for the same folds.
- No region-wide map is built on the engine thread in a decode. `measure/donegeo_realstate.py`
  and `donegeo_saturation.py` keep running.
Tests: a parity test against a frozen copy of today's projection, over planted poses at several
levels, pose revisions and certificates arriving one by one, comparing every window's verdict and
every re-opened key at every step; and tests that count the probes, so that a certificate probes
nothing and a pose change probes one window. The store's cell and write-map tables in the tests
gain the new cells. `docs/TODO.md`'s done-map line and `SCHEDULE.md`'s text on the gate's caches
are brought to the code.

### 4.4 Tile cuts built in the job

`prepare` of tiles.scan, tiles.union, tiles.retry and tiles.cond hands the job the covering
records (references to frozen facts, the lane's identity, the constants); the job masks them to
the tile, settles contested cells and decodes. The cut is still fixed at fire time: the job reads
the records captured at the pop.
- Every decision `prepare` makes today it still makes, on the engine thread, from the cover: no
  cut where the cover is empty, the union armed by two captures, the component signature of the
  baseline's key. A pop that fired before fires, one that returned nothing still returns nothing.
- The job's `cpu_s` covers its whole body: the build, and for tiles.cond the sibling's bits, which
  are outside the clock today.
- With the trace armed the cut's two digests are taken in the job, outside its cpu clock, travel
  back with the result and reach the trace at the merge, where the repeat test is made. The digest
  of a given cut is the bytes it was before. No job touches the trace.
- `tiles.cover_keys` dedupes tiles by one number a tile, as `refine.reach_tiles` does, in the same
  order as before.
Kept as they are: the signatures of `tiles.k_candidates`, `color_candidates`, `assemble_cut` and
`freeze_page_owners`, which jobs of other rows call.
Tests: the job's cut equals the cut `prepare` built before, on planted K and colour covers; a lane
yields a cut exactly when the cover holds a record from it; `prepare` does no array work (the
candidate functions are not called before the job runs); the digest that reaches the trace is the
old digest; `cover_keys` against its old form on cells off the page too.

### 4.5 Window mapping in the job

Each `prepare` that calls `color_region.region_window` hands the job what the mapping reads (the
placement as it stands at the pop, the level's scale, the page's cell shape) and the job maps. The
job's `cpu_s` covers the mapping. Gates that decide at `prepare` whether a job fires stay where
they are, on what they read today.
- Rows: the colour row (fit, growth, assembly), refine.color, tiles.local's colour arm,
  tiles.planek, tiles.swim, the field collection, tiles.uplift.
- `store.certificates()` hands out one read-only table until the next certificate lands; a job
  that tried to write it fails loudly.
- The two yes/no tests on a lane-page's windows (the colour row's and tiles.uplift's eligible)
  read the kept count.
Tests: a job's mapped windows equal `region_window` of the same store; `prepare` maps nothing
(the pixel projection is not called before the job runs); the certificate table is one object
between two certificates and a new one after, and refuses a write.

## 5. What holds at every step

- **Contract.** Jobs are pure functions over frozen records: no job reads the store or the trace.
  No locks. Every ordering is on values. No price changes.
- **Tests.** Each new test pins the mechanism, not a timing, and fails when the change is taken
  out. Targeted files while a builder iterates; the whole fast lane
  (`env/bin/python -m pytest src/holo -q`) once when the piece is complete and once after fixes.
- **The slow switch** is the lead's, at the join, one run at a time: the simulation decodes that
  pin payload, certificates and job counts, for the commits on the decode path (4.3 to 4.5), and
  the traced-against-untraced decode for 4.1.
- **Documents.** A sentence of API.md, SCHEDULE.md, DIAG-DESIGN.md or docs/TODO.md that a change
  makes false is brought to the code in the same commit, dated.

## 6. What waits for the measurement

The place row's anchor list; the remaining fold items (the colour row's cover made by its job, the
narrower recompute of cells and reach, the pitch median); the colour row's walk over the lane-page
at every wake; refine.color's cell test at `prepare`; the intake's shrinks in parallel; the
periodic snapshot off the engine thread; the context correction on K sheets, which needs a K sheet
of its own.

## 7. The steps

"Fast" is the receiver lane
(`env/bin/python -m pytest src/holo -q`); a piece's "own tree" is this brief's commit plus that
piece alone.

| step | what | stands |
|---|---|---|
| 0 | this brief | written 2026-11-27, `f86cea1c` |
| 4.1 | the instruments | built 2026-11-27, `96367a6d`: fast 3,080 passed with 4.2 in the tree; with the slow switch the tracer's file (the traced decode against the untraced one), the engine contract, the simulations and the diag and intake files 241 passed |
| 4.2 | each scan hashed once | built 2026-11-27, `b7363365`; laned with 4.1 |
| 4.4 | tile cuts built in the job | built 2026-11-27, `f2964567`, and `ec3f4544` for the tracer's notes: fast 3,098 passed on the joined tree; on its own tree, with the slow switch, the files that pin this path 110 passed |
| 4.5 | window mapping in the job | built 2026-11-27, `40be4573`: fast 3,111 passed on the joined tree; on its own tree, with the slow switch, the files that pin this path 107 passed, 28 skipped |
| 4.3 | the done check, per window | built 2026-11-27, `a424cbbb`, with the tracer's meters put on the new check at the join: on the joined tree fast 3,125 passed, the repository's default lane 2,029 passed, and the receiver lane once with the slow switch 3,499 passed, 38 skipped, 4 xfailed (expected failures that stood on main); on its own tree, with the slow switch, the files that pin this path 140 passed |

**The before-run.** Commit `96367a6d` has the meters on the old code. A traced run made from an
exported copy of it counts rebuilds of whole done maps and grids (`done_cells`, `done_grid`); a
run of the tip counts the per-window check's work under other names (`done_hold`, `done_judge`,
`done_probe`, `done_grid_next`). The two are different things: `measure/sched_trace/RUN.md` says
what compares.

## 8. Not done here

- No measurement: the baseline of section 3, step 2, and the runs after it are on the owner's go.
  No run was made from `96367a6d`, so the before-and-after is still not made, and what the batch
  buys is not known until then.
- Real decodes: two ran on main's code, each bounded in time, one of each page of section 3 (the
  stepped page 7 resumed from a stored snapshot, its healthy twin from nothing). They are smoke
  runs, not the measurement.
- The uplift and planek existence files, which need the oracle switch, ran and passed.
- The two tests the readers of the whole change named are built, in `52bf21da` (tests only). One
  compares the done check of a replayed snapshot with the live run's, one walks what each job can
  reach.
- Left to their own steps: section 6.

## 9. After the merge (2026-11-27)

After the merge the receiver lane, fast and with the slow switch, and the repository's default lane,
fast, passed on `01c94d29`. The default lane with the slow switch failed there, on a stopped decode
the test fixture cache had kept. It passed on `a7fd9110` (main after the truth-lines merge, which
changes nothing under the receiver but one document) once that record was removed. The two
oracle-switch files passed on `a7fd9110`. The done check was compared with the old one on two
stored snapshots of page 7 and gave the same answer for every window. Two real decodes ran on
main's code, bounded at 15 and 25 minutes, traced. The record, with its numbers, its sources and what the runs do not show, is
`measure/main_thread/README.md`.

## 10. What was decided on 2026-11-27, and why

Source of the figures in the list below:
`scratch/main-thread-2026-11-27/evidence/LEAD-NOTE-2.txt`.
Every other number is from `measure/main_thread/README.md`,
section "What is still on the engine thread", printed by its `tables.py engine` and `tables.py run`
from the two bounded decodes' run folders, or quoted there from a named file of them.

The answer, read from the two decodes' traces (7 workers on machine 1; the stepped page 7
resumed, then its healthy twin from nothing):
- The worker slots were held 95.7 % and 98.3 % (the sum of the jobs' times from submit to merge,
  over the wall after the intake times the workers). So everything still on the engine thread
  together can win back only the few percent when a slot stood empty.
- The engine thread's busy seconds over the jobs: 69.2 s over 11,273 jobs, 6.14 ms a job, and
  106.9 s over 43,434, 2.46 ms a job; with the mean job cpu of 0.496 s and 0.212 s, "1.24 % and
  1.16 % of one worker's job cpu".
- What is left on it, by seconds: the place row (its stage, its prepare and its outcome fold)
  24.1 + 16.8 + 4.7 and 28.1 + 4.4 + 2.8, the stage's figure holding part of the done check's; the
  births category 2.3 and 23.0; the snapshot at the stop 10.3 and 10.4; the intake 13.0 and 14.2,
  outside the busy totals; the folds other than the place outcome about 2 and 8; refine.color's
  prepare 1.2 and 4.7; the done check's meters 1.064 and 9.111.
- On machine 5 at 18 workers the engine thread would be busy about a fifth of the time: 22 % and 21 %.
  That is an ESTIMATE, not a measurement. It assumes the same mix of jobs. It assumes the engine
  thread and the workers speed up alike on machine 5.

The record prints the same figures from the files (`measure/main_thread/README.md`, the same
section): the place row together 45.551 s and 35.168 s; the other folds 2.374 s and 8.310 s; the
births category 2.311 s and 22.969 s; the snapshot 10.256 s and 10.402 s; the intake 13.023 s and
14.160 s. The 1.24 % and 1.16 % are the engine thread's busy seconds over the sum of all the
jobs' cpu: 12.4 ms and 11.6 ms for every second of job cpu, whichever worker ran it.

**What the files add to that answer** (the record, the same section).
- Much of the empty slot time is engine-thread work with no job out. On the stepped, resumed
  decode no job ran for the first 20.1 s after the intake: the engine thread folded the snapshot
  back in and queued its work, 20.216 s busy. That is 140.9 of the run's 273.9 empty slot seconds.
  On both runs the snapshot at the stop, about 10 s, ran with no job out: about 72 slot seconds
  each.
- A slot counts as held until its job's merge ends, so engine-thread work also sits inside the held
  time. How much, the trace does not say.
- The estimate spreads one-off costs over the jobs. Without the start and the snapshot it is
  12.5 % on the stepped page and 18.9 % on the twin, under the same two assumptions.
- On the stepped, resumed decode the start also holds part of the place row's stage, by an amount
  the trace does not give. The stage is asked at each wake of an unplaced window that does not
  retire (`engine._push_worker`), and 74,445 of the run's 99,533 wakes came before the first
  timeline row at 33.239 s, in the resume's start (`timeline.jsonl`, its first and last rows). The
  trace sums the stage's 24.113 s over the whole run and does not split it by time, so how much of
  it, and of the place row's 45.551 s, is that one-off start is not known.

**The owner's reading**, verbatim: "it doesn't sound like that's a lot of substance / gain for the
work involved?"

On this evidence the remaining steps of the plan (the place row's anchor
list, the folds, the intake and the snapshot) are not worth building for machine 1. The place row is
the one item that could be worth it on machine 5, and a decode there with the tracer armed would say.

**The decision.** Steps 6, 7 and 8 of section 3 are not built.

**After the additions**. Two sentences of the answer do not stand as given. "Only the
few percent when a slot stood empty" is not a bound: engine-thread work also sits inside the held
time, and the trace does not say how much. "About a fifth" at 18 workers is the estimate with the
one-off start and stop spread over the jobs: without them it is 12.5 % and 18.9 %. The stretch
between the first job and the last merge: there the slots stood empty 61.3
and 109.7 slot seconds, of 6,322.0 and 10,506.6 in the whole run after the intake; on the twin
that stretch holds the 11.655 s the survey ran alone. The engine thread was busy 7.66 % and 7.12 %
of the wall after the intake. The resume's start, 20 s with no job out, is in no step of the plan;
it has its line in `docs/TODO.md`, and nothing was ordered on it.

**What would say whether to reopen it**: a decode on machine 5 with the tracer
armed, for the place row, the one item possibly worth it there. No threshold was
named. No such decode was ordered.

**Outside this line of work.** The same runs show where the workers' time went: on the twin the
retry row took 0.379 of the job cpu for 87 of 2,702 certificates, and the scan row 0.161 for 2,404
(`measure/main_thread/README.md`, "Where the workers' time went"; `docs/TODO.md`, the line on the
residue rows' order).

**Still open.** The before-and-after measurement of step 2 (a run from `96367a6d` and one from the
tip, traced, on the two pages) is not made. It was not ordered.
