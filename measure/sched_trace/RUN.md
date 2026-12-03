# The one instrumented sheet-H run

Written 2026-09-17 on branch `sched-instrumentation`.  Real decodes cost
hours, so this run happens ONCE and must carry everything the five
static-analysis lenses asked for.  The instrument is
`src/holo/receiver/sched_trace.py`, DEFAULT OFF, armed by
`HOLO3_SCHED_TRACE=1`; the reducer is `measure/sched_trace/report.py`.

The trace is MEASUREMENT ONLY.  No scheduling decision reads it back —
the redundancy digest is recorded and never acted on, the job runs
either way — and it appends nothing to the event list, so the run's
`events.jsonl`, `report.json`, panes, snapshot and payload are what an
untraced run would have written.  Verified: colour sim at workers=1,
traced vs untraced, identical payload sha, identical certificate
signature, identical event sequence once `cpu_s` / `consult_cpu_s` (both
thread-time meters, which never repeat between any two runs) are
normalised away — `test_h3_sched_trace.py`, slow lane.

## The command

Run it from the WORKTREE, with the main tree's interpreter (there is no
venv inside the worktree), and tee stderr — the trace prints one arming
line and the engine prints its own progress there.

```sh
cd <repo>

HOLO3_SCHED_TRACE=1 \
HOLO3_SCHED_TRACE_EVERY_S=300 \
PYTHONPATH=src \
env/bin/python -m holo.receiver decode \
  scratch/xerox-canon-18.8-H-c2-cmy8-r850-q90-p120-4mm-2400dpi-a.tiff \
  --dpi 2400 \
  --format L:c2-cmy8-r0850-p120-x1@3392x2368 \
  --max-pages 1 \
  --workers 12 \
  --snapshot-every 20 \
  --run-dir scratch/sched-trace-H-20260917 \
  --out scratch/sched-trace-H-20260917.bin \
  2>&1 | tee scratch/sched-trace-H-20260917.log
```

Notes on the arguments, none of them free to change without changing
what the run measures:

* the CLI appends `.<pid>` to `--run-dir`, so the products land in
  `scratch/sched-trace-H-20260917.<pid>/` and the trace in
  `scratch/sched-trace-H-20260917.<pid>/sched-trace/`.  The log names
  the directory in its first line (`sched-trace: armed, writing …`).
* `--out` must not already exist; the CLI refuses to overwrite it.
* ONE capture, from scratch, no `--resume`.  That is deliberate: it is
  the e037-shaped regime (no place worker ever retires, the ladder
  climbs from zero) and it is the one the lenses' numbers are about.
  The OPPOSITE regime — a resume, where windows are born before the
  placements fold and so DO get popped and retired — is a different
  shape for FM-3 and for the index size, and no single run covers both.
  See "What this cannot tell us" below.
* `HOLO3_SCHED_TRACE_EVERY_S=300` dumps every five minutes.  Lower it
  only if the run may be killed hard; each dump costs one pass over the
  bookmark ledger (order 50k rows), which is seconds, not minutes.

## While it runs

* `SIGUSR1` — dumps the fact snapshot AND the trace, and prints the
  status rows.  Free to send as often as you like.
* `ctrl-T` (SIGINFO) — status rows only, no dump.
* ONE `ctrl-C` (SIGINT or SIGTERM) — orderly stop, and it DRAINS
  (since `80194fac`, 2026-10-03): the loop stops scheduling at the next
  consistent point, merges every job already in flight into the store,
  runs the deciding close consult, and `_finish` writes every product
  the run would have written at exhaustion; the trace takes its final
  dump.  The drain waits for the longest in-flight job.  A SECOND
  signal ABANDONS the drain: the loop leaves at once, the in-flight
  jobs' facts stay out of the snapshot, the process exits when they
  return.  The second ctrl-C also restores the default handler, so a
  THIRD kills the process and you lose everything since the last dump.
  Do not press it twice unless the drain is wedged.  A stopped run
  counts the in-flight jobs' certificates, so "one SIGINT at N s"
  records after `80194fac` do not compare one-to-one with earlier ones.
* The trace dumps on the orderly stop as well, so a stopped run is
  fully reducible.
* All three doors, and the trace's own cadence, are served at the TOP OF
  THE ENGINE LOOP, where the store is consistent.  So a signal is acted
  on at the next merge, not instantly: on a page whose workers are all
  inside one long job, expect a wait.  Measured on the colour sim
  (2 workers, 15 s `place` jobs): a SIGUSR1 sent at 10 s was still
  pending when the SIGINT arrived at 15 s, and both were served
  together at the first merge.  This is the shipped engine's behaviour,
  not the trace's.

## What you get

Under `<run_dir>/sched-trace/`:

| file | what | written |
|---|---|---|
| `summary.json` | every counter: the wake fan-out matrix (key kind × plugin), the push and pop funnels per plugin, exclusive main-thread seconds by category, per-plugin per-callback time and call counts, the bookmark census, the index census, the heap and RSS peaks, the digest's own cost; since schema 2 also the busy figure without the tracer, the engine thread's CPU, fold seconds by fact type and the store's named work (section "Schema 2" below) | atomic at each dump |
| `subscribers.json` | per key kind: keys, subscriptions, max, mean, p99 | atomic at each dump |
| `fires.jsonl` | one row per fire: seq, plugin, subject, stage, cost, attempts, version_at_fire, tried_version_before, wakes_since_last_fire, wake_kinds_since_last_fire, cpu_s, wall_started_s, wall_ended_s, n_certificates/poses/words, n_facts, n_facts_refused, redundant_input, input_digest, input_digest_bare, reason | appended, flushed at each dump |
| `timeline.jsonl` | a sample at most every 2 s and one at each dump, taken after the loop's fill (the finish's is the end state): inflight, frontier_len, queued per plugin, wakes, fires, certificates, cumulative main-thread seconds by category, busy with and (schema 2) without the tracer, the engine thread's CPU (schema 2), peak RSS | appended, flushed at each dump |
| `place-ladder.jsonl` | per window, one row per seat / fire / retire, with stage, cost and wall — the "36 WindowScheduled for one window" story, reconstructible | appended, flushed at each dump |

A killed run therefore loses at most one dump interval, and never half a
file: the JSON files are written tmp-then-`os.replace`, and the JSONL
files are block-buffered and flushed at every dump (the reducer also
tolerates one torn last line).

Since 2026-11-21 `frontier_len` and `max_frontier_len` count the heap
only: seats of a row the operator switched off on the diag pane are
parked beside it, counted in `queued`, and filed by the push funnel as
`first_seat`/`reseat_price`; the switch's changes are in `events.jsonl`
(`PluginSwitched`), not in the trace.

Reading caveats from the 2026-09-17 review, so nobody discovers them
after the run: (a) the tracer's own hot-path cost sits INSIDE the
categories it reports — about 0.3 µs per wake and ~1.1 µs per traced
push, so of the order of 6–9 s charged to `touch`/`push` over a 5.9 M-wake
run (since schema 2 its two big costs, the input digests and the fold
records, are in the `tracer` bucket instead; the per-wake and per-push
bookkeeping is not, it cannot be timed without costing more than it
is); (b) `max_index_keys` and `max_subscriptions` in the headline are
per-dump maxima (every five minutes), while `max_frontier_len` is exact
(updated at every seat — save an un-park, 2026-11-21: switching a row
back on moves its parked seats into the heap without a seat event and
the same turn's fill pops them, so that peak goes unseen); (c)
`place-ladder.jsonl` is unbounded — one
line per seat, fire and retire — and the reducer loads it whole, so
reduce a very long run on a machine with memory to spare.

## Reducing it

```sh
cd <repo>
PYTHONPATH=src \
env/bin/python measure/sched_trace/report.py \
  scratch/sched-trace-H-20260917.<pid> \
  --out scratch/sched-trace-H-20260917.md
```

It takes either the run dir or the `sched-trace/` dir inside it, is
read-only and stdlib-only, and works on a partial trace.  `--top N`
widens the "most-fired subjects", "fan-out cells" and "transitions"
tables (default 20).

## Reading it: the specific questions this run was built to settle

* **Is the main thread the constraint?**  "Main thread busy share of
  wall" against "worker utilisation" in the headline, then the exclusive
  category table.  e037's 26 % utilisation is consistent with a
  serialised main thread, with GIL contention and with I/O stalls, and
  the archived events cannot separate them.  Here they can: `wait` is
  time the main thread was blocked with work outstanding.  The per-fire
  `wall/cpu` ratio in the cadence table is an UPPER BOUND on a job's own
  stalls, not a measure of them: `wall_ended_s` is stamped at the merge,
  and futures completing in one `wait()` batch are folded serially in
  seat order, so the last of twelve pays for the eleven merges ahead of
  it — the ratio also rises when the main thread is slow, which is the
  hypothesis under test (review 2026-09-17, B-4).  `intake` and
  `snapshot` are their own categories, so `other` is the loop's own
  residue and nothing else.
* **What the 5.9 M wakes cost.**  The `push` category is the whole wake
  path's main-thread bill; the fan-out matrix says who generated it.
* **Where the expensive adjudication is.**  `place/stage`,
  `place/retire` and `tiles.scan/prepare` in the callback table are
  FM-2, FM-4 and FM-5/TILE-7 respectively, per call and in total.
  Since 2026-11-27 (MAIN-THREAD 4.4) the cut's masking and owner settle
  are in the job's `cpu_s`, not in `tiles.scan/prepare`, and the same
  holds for union, retry and cond: a `prepare` figure of theirs taken
  before that date holds the build, one taken after does not.
* **The two funnels.**  `stale_seq` and `version_floor` are separated
  here; in the shipped engine they share `_stale_skips` and mean
  opposite things.  `seat_stands` is the user's "keep only the last
  seat" already working, counted.
* **Redundant decoding.**  `redundant_input` is per (plugin, subject):
  this subject decoded this exact input before.  `input_digest_bare` is
  the assembled cut WITHOUT the stage, so the reducer's "Evidence
  decoded more than once" section joins a `tiles.retry` at 150
  iterations to the `tiles.scan` at 60 that armed it — TILE-5's claim,
  measured rather than argued.
* **What jobs actually said.**  "What the jobs' own facts said" carries
  the attempt outcomes and the refinement rows' adopt/refuse reason,
  which the folds swallow and no event carries (HR-3's open question).
* **Work the folds threw away.**  `n_facts_refused` per fire.
* **Which interpreter.**  `summary["runtime"]` carries
  `sys._is_gil_enabled()`.  A low worker utilisation has two very
  different explanations — a serialised main thread, or GIL contention
  among the workers (holo2 measured a 1.01× thread ceiling with BCH at
  ~72 % of CPU) — and no archived run in this project records which
  interpreter it ran on.  On `env/` this reads `gil_enabled: false`,
  which retires the second explanation outright.

## What this instrumentation CANNOT tell us

Stated plainly, so nobody reads a number it does not contain.

1. **The resumed regime.**  This is a from-scratch run.  e036's idle
   resume retires 18,256 place workers; a from-scratch run retires none,
   because a placed window's `stage` returns None, so it is never pushed
   and never popped and `retire` is never asked.  FM-3, P1, P2, P4 and
   the index-size questions have OPPOSITE answers in the two regimes.
   A second run — `--resume` over the same capture from this run's own
   `facts.npz` — is the only way to get them, and it is cheap compared
   to this one because most of the work is already certified.
2. **The 13-capture scaling.**  One capture.  Every term the lenses
   flagged as O(captures) — `union_rung_ordinal` (0.87 µs at 1 capture,
   8.6 µs at 13), `cover_lanes`, `neighbourhood_tiles`, the
   `lane_poses` hub, `fields.collect`'s whole-capture prepare — is
   measured here at its SMALLEST.  Multiply nothing; re-run with the
   captures if the scaling is the question.
3. **Attribution inside a job.**  `cpu_s` and `wall_s` are per fire.
   Nothing here splits `run_window_pass` into crop / fit / sample /
   seed-search / word / cold (P5 asked for that), and nothing profiles
   the BCH inner loop.  That needs timers inside the plugins, which is
   a separate change.
4. **Why a wake was redundant.**  When a fire's input digest repeats,
   the trace says THAT it repeated, not which of the three causes
   (ownership lost every contested cell, only a fit-diagnostic field
   moved, the colour row's loss moved without its values) produced it.
   TILE-4's per-field fold counters were not built; they would need
   hooks in `store_folds.py` and were judged out of scope for a run
   whose first job is to size the main thread.
5. **Rows with no digest hook.**  `place`, `survey`, `calibrate`, `ctx`,
   `tiles.planek`, `tiles.uplift`, `fields`,
   `fields.collect` and `color.pooled_ctx` record
   `input_digest: null` and `redundant_input: null` — NOT `false`.
   Their repetition must be inferred offline from `wakes_since_last_fire`
   and `version_at_fire`.  `tiles.local`, `tiles.swim` (since
   2026-10-03, kind `swim_inputs`: the covering windows and their poses,
   the field revision and the neighbourhood's certified tile-streams;
   the bare digest drops the stage and the armed streams) and `color`
   carry a documented PROXY (donor set, window poses, lane shape)
   rather than the real decode input,
   because digesting the real one would move the plugin's own work onto
   the engine thread and corrupt the main-thread measurement this run
   exists to make.
6. **The timeline's resolution.**  The sample is taken once a loop turn,
   after the fill (since 2026-11-27; at the top of the loop before), so
   `inflight` counts the jobs the fill just submitted; a dump, which
   runs from the operator's doors before the fill, owes the timeline a
   row and that turn's sample after the fill takes it.  Its cadence is
   bounded by how often that loop turns.
   On a real sheet with twelve workers and thousands of short jobs that
   is many times a second; on a page whose workers are all inside one
   long job it can be minutes (measured on the colour sim: four 15 s
   `place` jobs saturating four workers produced two samples in 18 s).
   A sparse stretch in `timeline.jsonl` means the workers were busy, not
   that the instrument stopped.
7. **Any counterfactual.**  Nothing here measures what a FIX would buy.
   Every mitigation the lenses proposed still needs its own A/B, and
   several of them (the colour-refit gate, the field-magnitude gate, the
   done-gate relaxation) are yield questions that a sim cannot answer
   and a single sheet cannot promote.

## Schema 2 (2026-11-27, MAIN-THREAD 4.1)

The summary's `schema` is 2; `report.py` reads 1 and 2 and prints what a
schema-1 run did not record as such.  What each new figure is:

* **`main_thread_s.tracer`** — the instrument's own work, as an
  exclusive category beside the others (they still sum to the traced
  wall): every input digest (`note_input`), every fold record
  (`FoldRecorder.note`, and a `flush` that writes), every timeline row
  (`sample`) and every dump (`_dump`).  It leaves the categories it ran
  inside (`fill` for a digest, `fold` for a record, the caller's,
  `merge` in a merge, for the flush after a fold, `other` for a
  timeline row, `operator` for a dump, which keeps only the door's own
  bracket) and every inclusive figure below.  What a caller builds to
  hand the tracer stays where it is built: a `prepare`'s digest parts
  (swim's covering windows and certified neighbourhood, local's donor
  list, the colour row's lane counters; since 2026-11-27 no tile row's
  component signature, which the job digests) and a
  fold record's arguments (`store_folds._note_fold`).
  `digest.cpu_s` is the digests' share of it (a wall reading, despite
  the name kept from schema 1).  Since 2026-11-27 (MAIN-THREAD 4.4) the
  tile rows (`tiles.scan`, `union`, `retry`, `cond`) take their cut's
  digests in the job, after its meter is read: they count in
  `digest.calls` and `by_kind`, at the merge (a fire abandoned at a stop
  is not counted), and their hashing is timed in no figure, so
  `digest.cpu_s` is the engine thread's digests only.
* **`main_thread_busy_without_tracer_s`** — `main_thread_busy_s` (every
  category but `wait` and `intake`, unchanged) less `tracer`: what the
  engine thread would have been busy untraced, but for what is still
  in other figures: the per-wake and per-push bookkeeping of caveat (a),
  what callers build for the tracer (above), and the store's work
  meter's own two clock reads a charge.
* **`engine_thread_cpu_s`** — `time.thread_time()` of the engine thread
  since the trace was armed in `_start`, read on that thread, in the
  summary and in every timeline row.  Against the wall and the busy
  figure it says how much of the thread's elapsed time it really had a
  core: on a machine with more runnable threads than cores the busy
  seconds include waiting for one (sheet H's 12 workers on machine 1).
* **`callbacks`** — unchanged in shape; a `prepare`'s seconds no longer
  include its digest.
* **`folds_by_type`** — calls and wall seconds of `_fold` by fact type
  (`Certificate`, `Placement`, `WindowEvidence`, …), INCLUSIVE like the
  callback table (a fold that drives nested folds carries them), without
  the tracer's work.  Their sum is not the exclusive `fold` category: a
  fold that drives nested ingests (a `Survey` planning windows) carries
  those folds and their `births` and `touch` seconds too.
* **`work`** — calls and wall seconds the store charges by name,
  INCLUSIVE, without the tracer's work.  Since 2026-11-27 (MAIN-THREAD
  4.3, the done check asked per window) the names are `done_hold` (one
  ask that found a kept answer, checking whether it still holds: the
  generations of the poses it consulted and, for a false answer, the
  placements since and the tiles it waits on; charged whether it holds
  or not), `done_probe` (one placed window's probe made: the tiles its
  extent's cells land on under its standing pose), `done_judge` (one
  asking window judged, including the probes that judging made) and
  `done_grid_next` (the certificate fold making a page's next grid of
  done tiles, once per tile completed).  A probe served as kept is not
  charged; whether a certificate completes its tile is in the
  `Certificate` fold only.  A run made from commit 96367a6d (the meters
  on the old code) has `done_cells` (a rebuild of a region's whole
  done map, including the `done_grid` rebuilds it caused) and
  `done_grid` (a rebuild of one page's grid from every certificate)
  instead, and no `done_hold`.
  **Before against after (2026-11-27):** a before-run counts rebuilds
  of whole maps and grids, an after-run counts single holds, probes,
  judgings and single-tile grid steps, so the calls are different
  things and are not compared one for one.  After, `done_hold` plus
  `done_judge` plus `done_grid_next` is the engine thread's time in the
  pose-free done check of an unplaced window (`window_extent_done`; in
  a decode every probe is made inside a judging), less a few
  dictionary reads before the first mark.  Before, only the
  rebuilds were charged: an ask served by the standing map (its stamp
  compared, the window's slice of the map read) is in no figure; and
  the `done_grid` rebuilds made inside `done_cells` are in both
  figures.  So the before figures are not the whole done check, and a
  difference of the two sums is not what the change saved.  What holds
  the whole check on both sides, among other work, is the place row's
  `stage` in the callback table (an unplaced window's ask) and the
  `Placement` fold (the re-judging of suppressed windows).
  On a resumed run the trace is armed before the snapshot is replayed,
  so every replayed certificate that completes a tile is one
  `done_grid_next` at the intake; a before-run rebuilt the grid at its
  first ask instead.

The pane's scheduler state (`StatBoard`) is written at the same point as
the timeline sample, after the fill, so "in flight" there can show every
worker busy; it was written after the merge before.

## The enumerated table this branch amended

By ADDING this module with its reason, not by weakening the law behind
it.

* `test_h3_hygiene.py`'s `WALL_LICENSED` carries the instrument's wall
  clocks: `"sched_trace.py": 2` (the trace's start and `wall_s`) and,
  since 2026-11-27, `"sched_trace_clock.py": 6` (the category clock,
  split off at the 1000-line seam, and the inclusive meters' reading);
  `METER_SITES` carries `"sched_trace_clock.py": 2` (the engine thread's
  CPU).  It was `"sched_trace.py": 10` before.  The meter-vs-clock ruling
  bans wall clocks in production save enumerated sites; these modules
  are nothing but clocks, because they ARE the measurement.

The one table it amends is that one. (An earlier text of this page
named a second, a clock-reader list in `test_h3_drift_declared.py`
gaining this module under a renamed test; no such change was ever made,
and that module's clock check is a declared v1 divergence that does
not enumerate modules. Corrected 2026-10-18, SCHED-LIFECYCLE-REVIEW-2026-10-17 §4.)

The ruling's substance is untouched: no scheduling decision reads the
trace back, and with the environment variable unset the module is a
null object holding no clock at all.
