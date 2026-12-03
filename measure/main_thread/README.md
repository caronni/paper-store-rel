# measure/main_thread — what was run on the receiver after the engine-thread batch was merged (2026-11-27)

## What was asked, and what this is

The owner's orders of 2026-11-27, verbatim. The first stands in the messages of `01c94d29` and
`52bf21da`:

"merge to main now, run no tests before. after the merge do a full fast and slow test run, and then
do the missing things."

The second, on the real decodes, is as the lead quoted it in the order for this record. No file of
the record or of the evidence holds it:

"note that if you try to do real decodes on p7, it will take forever -- so you better set yourself
a time window for those."

The batch is the one of `src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md` (less work on the
receiver's engine thread). It was merged into main as `01c94d29` at 18:06:05 on 2026-11-27, with no
test run before (`git log -1 01c94d29`). "The missing things" were six, as the lead had listed them
to the owner. That list is the lead's account, given in the order for this record; `LEAD-NOTE.txt`
does not hold it. Each is answered here or in a commit:

| the missing thing | where it is answered |
|---|---|
| no real decode had run on the merged code | "The two decodes": two, each bounded in time |
| the done check had not been compared with the old one on a real snapshot | "The done check on two real snapshots" |
| one test file had been edited and never executed (the uplift existence file, with the planek one, behind the oracle switch) | "The two oracle-switch files" |
| the default lane's slow-gated tests had not been run | "The four lanes after the merge" |
| main had moved by one commit and the merged tree had not been through a lane | "The four lanes after the merge" |
| two tests the readers had named were not built | commit `52bf21da` on branch `main-thread` (tests only; its message says what they hold and that the receiver lane read 3,171 passed, 448 skipped, 1 xfailed on main `a7fd9110` with them) |

The merge's own message names one thing more under WHAT IS NOT DONE: "what it buys the engine
thread is not measured (a before-run can be made from 96367a6d, which has the meters on the old
code)". It is not among the six. It was not made (below, "What is open").

This is a measurement on existing material: no print, no scan. It is two single smoke decodes on
today's code, one comparison of the done check's answers on two stored snapshots, and the test
lanes. It is NOT the before-and-after measurement of the brief's section 3: no run was made from
`96367a6d`, the commit that has the meters on the old code. Nothing here says what the batch saves.

Every number below is printed by `tables.py` in this folder from the files named, or is quoted
from a named file. Where a fact stands in no file, the source is the lead's account,
`scratch/main-thread-2026-11-27/evidence/LEAD-NOTE.txt` (and, for the section on what is still on
the engine thread, `LEAD-NOTE-2.txt` beside it), and it is cited as that. Paths are under
the repository root `<repo>/` unless they start with a `/`. The commands are run
from that root and name this folder `measure/main_thread/`.

## The material

| what | path | what it is |
|---|---|---|
| the stepped scan | `scratch/typed-11-11/stage5-cmy8-2400-p7.tiff` | experiment 049's page 7, the stage-5 cmy8 page with dropped lines, at 2400 dpi, untouched; capture `4c0d2a128a15` |
| the twin scan | `scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff` | the same page with the lab's lines reinserted, the healthy twin; capture `9033edaa9156` |
| the stored stepped run | `scratch/e049-sawtooth/machine-5-run-p7-2400-truth.50088/` | the owner's run on machine 5: tree `19fd75c4` (release-1-289), 18 workers, a sawtooth file and a resume from a refined snapshot; its end snapshot `facts.npz` holds 4,127 certificates and 1,227 placements; it ended with an empty frontier (its status block: "frontier queued 0") |
| the stored twin run | `scratch/typed-11-11/run-p7-reinserted.2258/` | the run of 2026-11-12: tree `8b26bd3d` (release-1-110), 8 workers, untraced, from nothing; 3,725 certificates, 1,043 poses committed, 45,731.4 s of job cpu, status open |
| the tree before the merge | `a9e50905`, exported to the lead's session folder `.../scratchpad/tree-old` | main before `01c94d29`: the done check answered off a map of the whole region |
| main's tree | `a7fd9110`, exported to `.../scratchpad/tree-new` | main after `01c94d29` and the truth-lines merge of 18:14:27, which changes nothing under `src/holo/receiver` but one document (`git diff --stat 01c94d29 a7fd9110 -- src/holo/receiver`) |
| the machine | machine 1 | 10 cores (8 performance, 2 efficiency), 64 GB (the lead's account) |

The two exported trees are in the lead's session scratch folder,
`<tmp>`,
which a reboot may clear. While they stood, `tables.py tree` found every file under their `src` and
`measure` equal to the commit's: 1,534 files for `tree-new` against `a7fd9110` and 1,511 for
`tree-old` against `a9e50905`, none differing, none missing on either side. A decode's run folder
does not name the commit when it runs from an exported tree: its `tree` file holds only the line
`HOLO3_COLOR_ROW_ADOPT=last`, because the receiver asks git for the commit and an export is no
checkout (`src/holo/receiver/engine.py`, the run's `tree` record). So the two decodes' commit is
the lead's account and the check above.

The truth file and the refined snapshot the stored stepped run started from are not on machine 1
(the lead's account; `scratch/e049-sawtooth/truth/` does not exist).

## Method

### The lanes

The lead ran the four lanes one at a time, from 18:07:17, on `01c94d29`; the log
`scratch/main-thread-2026-11-27/evidence/lanes-main.log` names each lane, its switch and its
command, and the four outputs are `lane-receiver-fast.out`, `lane-default-fast.out`,
`lane-receiver-slow.out` and `lane-default-slow.out` beside it (the log gives each as `pytest ...`;
the interpreter is the project's):

    env/bin/python -m pytest src/holo -q                                   # the receiver lane
    env/bin/python -m pytest -q                                            # the default lane
    HOLO3_RUN_SLOW_TESTS=1 env/bin/python -m pytest src/holo -q           # the receiver lane, slow switch
    HOLO_RUN_SLOW_TESTS=1 env/bin/python -m pytest -q                     # the default lane, slow switch

After the failure of the last one (below), by the lead's account: the module
`analyzer/tests/test_analyzer_cli.py` alone and serial on the same cache; the same with
`HOLO3_FIXTURE_CACHE` pointed at an empty folder; `analyzer/tests` with `HOLO_RUN_SLOW_TESTS=1`,
parallel, on an empty cache folder (`analyzer-par-cold.out`); the default lane with the slow switch
again at 18:19:01, on `a7fd9110` (`lane-default-slow-2.out`). The lead's first launch, at 18:06,
ran no lane (below).

### The two oracle-switch files

    HOLO3_RUN_SLOW_TESTS=1 HOLO3_RUN_ORACLE_SWEEPS=1 env/bin/python -m pytest \
        src/holo/receiver/tests/test_h3_uplift_existence.py \
        src/holo/receiver/tests/test_h3_planek_existence.py -q

at 18:21:54 on `a7fd9110`, as the lead's account gives it; output `oracle-two.out`.

### The done check on two real snapshots

`done_parity.py` (its header says what it does) folds a stored run's captures and snapshot into a
fresh engine of one tree, asks that engine's done check about every window, and writes every
window's verdict and marks and every page's grid of done tiles. It was run on each of the two
stored snapshots with each of the two trees, from the repository root:

    env/bin/python measure/main_thread/done_parity.py \
        TREE scratch/typed-11-11/run-p7-reinserted.2258/facts.npz \
        scratch/typed-11-11/run-p7-reinserted.2258/events.jsonl \
        1i300-cmy8-r0775x0850x0700-p120-v1@52x36 7 OUT/parity-twin-T.json
    env/bin/python measure/main_thread/done_parity.py \
        TREE scratch/e049-sawtooth/machine-5-run-p7-2400-truth.50088/facts.npz \
        scratch/e049-sawtooth/machine-5-run-p7-2400-truth.50088/events.jsonl \
        1i300-cmy8-r0775x0850x0700-p120-v1@52x36 7 OUT/parity-machine-5-T.json

with TREE the export of `a9e50905` (T = old) or of `a7fd9110` (T = new). The lead's outputs are
`scratch/main-thread-2026-11-27/evidence/parity-{twin,machine-5}-{old,new}.json` (the lead's account puts
the step at 18:23; the four files in the lead's session folder were written from 18:25:47 to
18:26:58); their printed
summary lines were not kept. The record's writer ran the same four commands again on 2026-11-27,
with the script as it stands here, into a scratch folder: all four outputs are byte-identical to
the lead's (`cmp`), so the header added since changed nothing it computes. The script also prints
the seconds of its fold and of its asking; they are one run each beside other work and are not
quoted here.

### The two decodes

Each a traced real decode from the export of `a7fd9110`, bounded in time by `bounded_decode.sh`
(its header says what it starts and how it stops it: one SIGINT at the bound, the receiver's
orderly stop, which lets the jobs in flight finish and writes the snapshot, the report and the
trace; a second only 8 minutes later). The scheduler trace was armed with a dump every 120 s. The
script then had the repository root and the output folder written into it; in today's form, with
the output folder an argument, the two runs are:

    measure/main_thread/bounded_decode.sh run-p7-stepped-resume 900 TREE \
        scratch/main-thread-2026-11-27 \
        scratch/typed-11-11/stage5-cmy8-2400-p7.tiff --dpi-force 2400 \
        --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --max-pages 7 --workers 7 \
        --diag 8023 --snapshot-every 0 \
        --resume scratch/e049-sawtooth/machine-5-run-p7-2400-truth.50088/facts.npz
    measure/main_thread/bounded_decode.sh run-p7-twin 1500 TREE \
        scratch/main-thread-2026-11-27 \
        scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff --dpi-force 2400 \
        --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --max-pages 7 --workers 7 \
        --diag 8023 --snapshot-every 0

with TREE the export of `a7fd9110`. The script reads every relative path from the repository
root. The arguments are those of each run's `argv` file and log. The first started at 18:27:42 with a
bound of 900 s, the second at 18:44:02 with 1,500 s (each log's first line). Beside them only
small test runs of one builder ran, single files, serial (the lead's account). Their records are
the logs `scratch/main-thread-2026-11-27/run-p7-stepped-resume.log` and `run-p7-twin.log` and the
run folders `run-p7-stepped-resume.87665/` and `run-p7-twin.89845/` beside them (`argv`, `tree`,
`report.json`, `events.jsonl`, `facts.npz`, the panes, `sched-trace/`).

### The tables

    env/bin/python measure/main_thread/tables.py lanes \
        scratch/main-thread-2026-11-27/evidence/{lanes-main.log,lane-default-slow.out,lane-default-slow-2.out,analyzer-par-cold.out,oracle-two.out}
    env/bin/python measure/main_thread/tables.py parity \
        scratch/main-thread-2026-11-27/evidence/parity-twin-old.json \
        scratch/main-thread-2026-11-27/evidence/parity-twin-new.json
    env/bin/python measure/main_thread/tables.py parity \
        scratch/main-thread-2026-11-27/evidence/parity-machine-5-old.json \
        scratch/main-thread-2026-11-27/evidence/parity-machine-5-new.json
    env/bin/python measure/main_thread/tables.py run \
        scratch/main-thread-2026-11-27/run-p7-stepped-resume.87665 \
        --log scratch/main-thread-2026-11-27/run-p7-stepped-resume.log
    env/bin/python measure/main_thread/tables.py run \
        scratch/main-thread-2026-11-27/run-p7-twin.89845 \
        --log scratch/main-thread-2026-11-27/run-p7-twin.log
    env/bin/python measure/main_thread/tables.py run \
        scratch/e049-sawtooth/machine-5-run-p7-2400-truth.50088
    env/bin/python measure/main_thread/tables.py run \
        scratch/typed-11-11/run-p7-reinserted.2258
    env/bin/python measure/main_thread/tables.py engine \
        scratch/main-thread-2026-11-27/run-p7-stepped-resume.87665 --at-workers 18
    env/bin/python measure/main_thread/tables.py engine \
        scratch/main-thread-2026-11-27/run-p7-twin.89845 --at-workers 18
    env/bin/python measure/main_thread/tables.py marks \
        scratch/main-thread-2026-11-27/run-p7-twin.89845/events.jsonl \
        scratch/typed-11-11/run-p7-reinserted.2258/events.jsonl
    env/bin/python measure/main_thread/tables.py tree TREE_DIR COMMIT

What each figure of a trace summary is: `measure/sched_trace/RUN.md`, section "Schema 2".

## Results

### The four lanes after the merge

| lane | tree | started | result (`tables.py lanes`) |
|---|---|---|---|
| receiver, fast | `01c94d29` | 18:07:17 | 3142 passed, 413 skipped, 1 xfailed in 26.76s |
| default, fast | `01c94d29` | 18:07:44 | 2029 passed, 89 skipped in 26.71s |
| receiver, slow switch | `01c94d29` | 18:08:11 | 3516 passed, 38 skipped, 2 xfailed in 106.26s |
| default, slow switch | `01c94d29` | 18:09:57 | 25 failed, 2049 passed, 44 skipped in 66.40s |
| analyzer/tests, slow switch, empty cache | `a7fd9110` | 18:14:57 | 937 passed in 115.62s |
| default, slow switch, again | `a7fd9110` | 18:19:01 | 2074 passed, 44 skipped in 139.19s |

The times are those of `lanes-main.log` and, for the last two, the lead's account; the trees are
the lead's account. The lanes' output files name no commit.

**The 25 failures were the test fixture cache serving a decode that had been stopped.** All 25 are
analyzer tests (`lane-default-slow.out`'s summary). `tables.py lanes` sorts them by their first
error: 6 failed because "the color-shifted sim decode did not verify", and the decode's text they
quote says it was stopped by a signal ("operator: signal 2, stopping at the next consistent
point", "NOT RECOVERED — status open, 28 certificates"), with the run folder
`.../analyzer-tier-f-bku7d3ld/decodes/color-shifted/run.83922`; 19 failed because the same decode
label `color-shifted` was claimed a second time in a session ("duplicate decode label").

How that decode came to be stopped, by the lead's account. The lead's first launch of the four
lanes, at 18:06, ran none of them: its script used a shell variable named `path`, which in zsh
replaces the command search path, so `tail` and `date` were not found and every lane returned at
once (exit 127). The pytest sessions it had started were killed as their output pipes closed. One
of them, the default lane with the slow switch, was in the middle of the analyzer fixture's decode
of the simulated page `color-shifted`. The decode took the signal as an operator's stop, finished
its jobs in flight, and wrote its products. The fixture cache then published that record (status
not-verified, exit 2, 28 certificates) at 18:07:02 under
`$TMPDIR/holo3-fixture-cache/340061b6ed24395a/decodes/47ca80a4a56707154f16bf5fb5e26084`, and the
second launch was served it. The log of the first launch was overwritten by the second. The
decode's own text, quoted above, names signal 2, which is SIGINT. How that signal reached the
session the files do not show.

What that shows about the cache, from its code. `cached_decode`
(`src/holo/receiver/tests/_h3_fixture_build.py`) publishes whatever record the decode returned,
under the decode's key. The record's status is "verified" when the decode exited 0 and
"not-verified" otherwise. A decode stopped by a signal exits 2, as one that ran out of work
without recovering does. The record's stderr says the decode was stopped, but nothing in
`_publish_decode` or `_load_decode` reads it, so neither tells the two apart.
So a stopped decode is served to every later session that asks for that key, as if it were the
decode's result.

What the lead did, by the lead's account. At 18:13:41 the module `test_analyzer_cli.py` alone,
serial, failed in 1.35 s on the same record (the same run folder in its error). At 18:14:00 the
same module with `HOLO3_FIXTURE_CACHE` pointed at an empty folder: 61 passed in 44.83 s, so a fresh
decode of that page verifies. At 18:17 the lead read all 201 decode records under
`340061b6ed24395a/decodes` with pickle and found exactly one stopped by a signal, the one above,
and removed that one record's folder. The default lane with the slow switch then passed on
`a7fd9110` (the table's last row).

### The two oracle-switch files

`test_h3_uplift_existence.py` and `test_h3_planek_existence.py`, with the slow and the oracle
switch, on `a7fd9110`: 19 passed, 1 xfailed in 78.76s (`oracle-two.out`, `tables.py lanes`). The
uplift file carries one expected failure (`src/holo/receiver/tests/test_h3_uplift_existence.py`,
its `@pytest.mark.xfail` at line 528). The uplift file is the one `40be4573` (the brief's 4.5) had
edited.

### The done check on two real snapshots

Each snapshot folded by the tree before the merge (the region's whole map) and by main's (the check
asked per window); `tables.py parity` on the lead's outputs:

| | twin, 2026-11-12, old | twin, new | stepped, machine 5, old | stepped, new |
|---|---:|---:|---:|---:|
| windows | 1190 | 1190 | 1702 | 1702 |
| placed | 1043 | 1043 | 1227 | 1227 |
| unplaced | 147 | 147 | 475 | 475 |
| unplaced judged done | 11 | 11 | 83 | 83 |
| placed judged done | 59 | 59 | 60 | 60 |
| unplaced windows with marks | 138 | 138 | 454 | 454 |
| their supported cells | 3125166 | 3125166 | 9986780 | 9986780 |
| their marked cells | 431785 | 431785 | 3991683 | 3991683 |
| certificates | 3725 | 3725 | 4127 | 4127 |
| done tiles, page 7 (index 6) | 666 | 666 | 886 | 886 |
| done tiles, pages 1 to 6 | 0 | 0 | 0 | 0 |

Each pair is byte-identical (`tables.py parity`: "byte-identical: True; equal as data: True";
sha256 `c702a1f8e6ec66bd` for the twin pair and `d076a1c354585343` for the stepped pair). So on
these two snapshots the new check gives every window the verdict the old one gave, marks the same
cells of every unplaced window, and builds the same grid of done tiles on every page. This is one
fold of each snapshot in the snapshot's order and one asking of every window at its end; it is not
the old and the new check followed through a live run.

### The two decodes

Both from the export of `a7fd9110`, 7 workers, `--dpi-force 2400`, `--max-pages 7`, traced. All
figures by `tables.py run` on the run folder and its log.

#### Decode 1: the stepped page, resumed from the machine 5 run's end snapshot (bound 900 s)

**What ran.** The stepped scan, resumed from `scratch/e049-sawtooth/machine-5-run-p7-2400-truth.50088/facts.npz`,
with no sawtooth file (that run had one; its file is not on machine 1). The resume was accepted: it
replayed 4,127 certificates and the facts CaptureSteps 1, CaptureSurvey 1, Certificate 4127,
EvidenceRevision 1, LatticeSeed 21, Placement 1227, PlaneField 3, Window 1702 (`report.json`).

**How it ended.** The bound was reached at 18:42:44 and one SIGINT sent; the receiver drained 6 jobs
in flight and exited 2 at 18:43:04, "NOT RECOVERED — status open, 4127 certificates" (the log). All
4,127 are the replayed ones: this run's 11,273 jobs, 5,591.5 s of job cpu, certified nothing and
committed no pose (`events.jsonl`). The snapshot it resumed from was the end of a run whose frontier
was empty; at this run's stop 7,577 subjects stood queued (its status block: place 380,
tiles.local 744, tiles.planek 3812, tiles.swim 2641).

| row | jobs | job cpu s | certificates |
|---|---:|---:|---:|
| color | 3 | 608.7 | 0 |
| fields | 1 | 67.8 | 0 |
| fields.collect | 1 | 249.2 | 0 |
| place | 1522 | 208.8 | 0 |
| refine.color | 1102 | 418.1 | 0 |
| tiles.local | 1886 | 3311.7 | 0 |
| tiles.retry | 3812 | 514.2 | 0 |
| tiles.scan | 2946 | 213.0 | 0 |

**The status block** says "regions unavailable before survey · support unavailable before
survey", and `report.json`'s capture facts list no region and no placement, although the run holds
the replayed survey and 1,227 placed windows. The pane's model counts regions from the survey's
event, SurveyDone (`src/holo/receiver/diag/readout.py`, the capture row, and `diag/report.py`), and
placements from the pose's event, PoseCommitted (`diag/model.py`, `_apply_pose`). A replayed fact
emits neither: this run's `events.jsonl` holds no SurveyDone and no PoseCommitted. The machine 5 run, also
a resume, shows the same capture line, and lists the 1,227 windows it placed itself (its
`report.json`: placements by region `{'0': 1227}`; 1,227 PoseCommitted events, no SurveyDone).

**The engine thread.** Wall 916.2 s; job cpu 5,591.5 s; occupancy (job cpu over wall times workers)
0.872. Busy 69.2 s, without the tracer's bucket 68.7 s. Its CPU 80.7 s. The busy figure is every
category below but the waiting and the intake. The CPU figure is the thread's own CPU clock since
the trace was armed: it counts the intake's work, and next to nothing while the thread waits
(`measure/sched_trace/RUN.md`, `engine_thread_cpu_s`).

| exclusive category | s | share of wall |
|---|---:|---:|
| wait | 833.93 | 0.910 |
| fill | 24.71 | 0.027 |
| push | 22.27 | 0.024 |
| intake | 13.02 | 0.014 |
| snapshot | 10.26 | 0.011 |
| fold | 7.03 | 0.008 |
| births | 2.31 | 0.003 |
| merge | 0.89 | 0.001 |
| other | 0.59 | 0.001 |
| tracer | 0.54 | 0.001 |
| stat, touch, close, operator | 0.26, 0.20, 0.17, 0.00 | under 0.001 each |

**The callbacks that weigh** (inclusive seconds; the first five of the table):

| callback | calls | s | ms a call |
|---|---:|---:|---:|
| place/stage | 21230 | 24.113 | 1.136 |
| place/prepare | 1522 | 16.780 | 11.025 |
| color/stage | 13623 | 2.766 | 0.203 |
| refine.color/prepare | 1102 | 1.186 | 1.077 |
| refine.color/retire | 40240 | 0.416 | 0.010 |

The place row's stage is the largest callback of the table. The exclusive categories above are
another cut of the same time, and one of them, fill at 24.71 s, is larger. The stage is where an
unplaced window asks whether it is done (`place_sched.worker_stage`). The done check's meters
(below, 1.064 s) say how much work the check charged, not where it ran. A judging runs in the stage
or in the Placement fold, which re-judges the suppressed windows a pose change reaches
(`store.reopened_done_windows`; `measure/sched_trace/RUN.md`). A grid step runs in the Certificate
fold (`store_folds.py`, the done grid). So the stage's 24.113 s less the meters' 1.064 s is not the
stage's time outside the check, and the trace does not split the stage. By the code, the stage also
builds, at each ask of a window that is not placed, not retired, not asleep and not done, the list
of the region's placed windows as anchors, walking every placement in the store
(`place_sched.anchors_of`, called through `ladder_rung` and `untried_consult`). That list is the
first item of the brief's section 6, "the place row's anchor list". How much of the stage it takes
is not measured.

The place row's prepare took 11.025 ms a call here and 2.185 ms on the twin (decode 2). Two things
the prepare reads differ between the runs. This run holds a capture's steps profile (the replayed
CaptureSteps fact), which the prepare reads for every pass (`place_sched.steps_payload`); the
twin's has none. This run holds 1,227 placed windows from its first pop, which the prepare's ring
and wide passes walk for their anchors (`place_sched.untried_consult`, `anchors_of`); the twin
built up to 885. The trace does not say what makes the difference.

**The done check's meters:**

| work meter | calls | s | ms a call |
|---|---:|---:|---:|
| done_hold (an ask that found a kept answer) | 2652 | 0.019 | 0.007 |
| done_judge (an asking window judged, its probes included) | 475 | 1.044 | 2.198 |
| done_probe (one placed window probed) | 1170 | 0.738 | 0.631 |
| done_grid_next (a page's next grid of done tiles) | 886 | 0.002 | 0.002 |

Hold, judge and grid steps together: 1.064 s, charged wherever the work ran. The 886 grid steps
are the replayed certificates that completed a tile, made at the intake of the replay (RUN.md: on
a resumed run the trace is armed before the snapshot is replayed); 886 is the number of done tiles
the parity table gives for this snapshot. They ran in the Certificate fold, not in the place row's stage.

**The tile rows' prepare:** tiles.scan 2,946 calls, 0.063 s (0.021 ms a call); tiles.retry 3,812
calls, 0.084 s (0.022 ms a call); tiles.union and tiles.cond were not called.

**Folds by type of fact** (inclusive, the first four): PlaceOutcome 1,522 calls, 4.657 s;
Placement 1,227, 1.478 s; ColorEvidenceRow 1,167, 0.486 s; CaptureSurvey 1, 0.182 s. Certificate
4,127 calls, 0.016 s.

**Memory.** 15,261,840 KB resident at the bound (`ps`, the log); peak resident 16,158.4 MB (the
trace's summary).

#### Decode 2: the twin, from nothing (bound 1,500 s)

**What ran.** The twin scan, no resume. The survey voted no printed pitch, as `--dpi-force` makes it,
and went on with the declared pitch 1/300 in (the log's warning). One contradiction was raised:
two overlapping windows asserted the tile "page 6 tile 2,24" (page index 6, the owner's page 7)
"apart by -0.08,-1.00 cells", and "quarantine is not built; the payload is unaffected" (the log's
CONTRADICTION line; `report.json`: contradictions 1).

**How it ended.** The bound was reached at 19:09:06 and one SIGINT sent; 6 jobs in flight were
drained and the receiver exited 2 at 19:09:26, "NOT RECOVERED — status open, 2702 certificates".
43,434 jobs, 9,188.7 s of job cpu; 2,702 certificates (C 964, M 434, Y 1,304); 885 poses committed.

| row | jobs | job cpu s | certificates |
|---|---:|---:|---:|
| color | 50 | 580.6 | 0 |
| fields | 2 | 19.0 | 0 |
| fields.collect | 2 | 278.1 | 0 |
| place | 1993 | 248.7 | 0 |
| refine.color | 4185 | 970.4 | 0 |
| survey | 1 | 11.4 | 0 |
| tiles.local | 1546 | 2117.4 | 211 |
| tiles.retry | 22818 | 3481.6 | 87 |
| tiles.scan | 12837 | 1481.6 | 2404 |

**The engine thread.** Wall 1,515.1 s; job cpu 9,188.7 s; occupancy 0.866. Busy 106.9 s, without the
tracer's bucket 102.1 s; its CPU 112.4 s.

| exclusive category | s | share of wall |
|---|---:|---:|
| wait | 1394.05 | 0.920 |
| push | 29.95 | 0.020 |
| births | 22.97 | 0.015 |
| fill | 17.46 | 0.012 |
| intake | 14.16 | 0.009 |
| fold | 11.07 | 0.007 |
| snapshot | 10.40 | 0.007 |
| merge | 5.07 | 0.003 |
| tracer | 4.84 | 0.003 |
| touch | 2.36 | 0.002 |
| stat, close, other, operator | 1.04, 0.94, 0.79, 0.00 | 0.001 or under each |

**The callbacks that weigh** (the first six of the table):

| callback | calls | s | ms a call |
|---|---:|---:|---:|
| place/stage | 20094 | 28.052 | 1.396 |
| refine.color/prepare | 4185 | 4.686 | 1.120 |
| place/prepare | 1993 | 4.355 | 2.185 |
| tiles.local/reads | 64103 | 4.212 | 0.066 |
| tiles.planek/reads | 82120 | 2.959 | 0.036 |
| tiles.swim/reads | 66877 | 2.726 | 0.041 |

**The done check's meters:**

| work meter | calls | s | ms a call |
|---|---:|---:|---:|
| done_hold | 15415 | 0.132 | 0.009 |
| done_judge | 11852 | 8.975 | 0.757 |
| done_probe | 1445 | 1.657 | 1.147 |
| done_grid_next | 371 | 0.004 | 0.009 |

Hold, judge and grid steps together: 9.111 s. They are charged wherever the work ran: in the
place row's stage (28.052 s), in the Placement fold (885 calls, 1.919 s), which re-judges the
suppressed windows a pose change reaches, and, for the grid steps, in the Certificate fold. The
trace does not split them, so the 9.111 s is not a part of the stage's 28.052 s that can be taken
away from it. The stage is the largest callback of the table; among the exclusive categories, push
at 29.95 s is larger.

**The tile rows' prepare:** tiles.scan 12,837 calls, 0.366 s (0.029 ms a call); tiles.retry 22,818
calls, 0.716 s (0.031 ms a call); tiles.union and tiles.cond were not called.

**Folds by type of fact** (inclusive, the first five): PlaceOutcome 1,993 calls, 2.760 s;
RefineOutcome 4,185, 2.630 s; ColorEvidenceRow 2,151, 1.995 s; Placement 885, 1.919 s (2.168 ms a
call); AttemptFact 54,649, 1.192 s. Certificate 2,702 calls, 0.049 s.

**Memory.** 11,191,776 KB resident at the bound (`ps`, the log); peak resident 13,483.2 MB (the
trace's summary).

**Against the stored run of 2026-11-12, at equal job cpu** (`tables.py marks`; A is this decode,
B the stored run `scratch/typed-11-11/run-p7-reinserted.2258`; each read at the first job whose
completion takes the cumulative job cpu to the mark or past it; certificates are certified tile
outcomes, total and C / M / Y):

| job cpu s | A jobs | A certificates | A poses | B jobs | B certificates | B poses |
|---:|---:|---|---:|---:|---|---:|
| 1000 | 6542 | 1219 (419 / 123 / 677) | 336 | 7071 | 53 (5 / 0 / 48) | 188 |
| 2000 | 13121 | 1611 (533 / 176 / 902) | 790 | 14445 | 798 (217 / 13 / 568) | 422 |
| 3000 | 19854 | 2344 (759 / 350 / 1235) | 790 | 22360 | 1601 (481 / 125 / 995) | 688 |
| 4000 | 25125 | 2408 (785 / 372 / 1251) | 885 | 28917 | 1750 (519 / 204 / 1027) | 886 |
| 5000 | 29613 | 2436 (793 / 390 / 1253) | 885 | 35631 | 1898 (610 / 250 / 1038) | 886 |
| 6000 | 36904 | 2489 (813 / 416 / 1260) | 885 | 42157 | 1995 (664 / 279 / 1052) | 886 |
| 7000 | 40321 | 2523 (837 / 419 / 1267) | 885 | 46201 | 2053 (707 / 283 / 1063) | 886 |
| 8000 | 42036 | 2582 (890 / 419 / 1273) | 885 | 47564 | 2119 (769 / 283 / 1067) | 886 |
| 9000 | 43178 | 2677 (946 / 428 / 1303) | 885 | 48826 | 2228 (841 / 292 / 1095) | 886 |
| end | 43434 at 9188.7 | 2702 (964 / 434 / 1304) | 885 | 95719 at 45731.4 | 3725 (1484 / 699 / 1542) | 1043 |

The two runs differ in more than the batch. B ran tree `8b26bd3d` of 2026-11-12 (release-1-110),
A `a7fd9110`, and everything main took between them is in the difference. B ran 8 workers, A 7.
B was untraced. A was stopped at 9,188.7 s of job cpu, so it says nothing about what B did after
that.

### What is still on the engine thread, and what the traces show about it (2026-11-27)

This section prints the engine thread's
figures from the files with `tables.py engine` (the stepped, resumed decode first, then the twin;
both 7 workers on machine 1). Where it quotes the owner or the lead, the source is the lead's account,
`scratch/main-thread-2026-11-27/evidence/LEAD-NOTE-2.txt`. What was decided is in the brief,
`src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md`, its last section.

#### How full the workers were

| | stepped, resumed | twin |
|---|---:|---:|
| timeline samples later than the intake plus 5 s | 401 | 721 |
| of them, all 7 jobs in flight after the refill | 99.0 % (397) | 99.7 % (719) |
| 6 in flight (one fewer) | 0.2 % (1) | 0.1 % (1) |
| fewer than 6 | 0.7 % (3) | 0.1 % (1) |
| mean in flight | 6.953 | 6.989 |
| slot seconds, (wall - intake) x 7 | 6,322.0 | 10,506.6 |
| worker slots held (sum of every fire's `wall_s`) | 6,048.1 s, 95.7 % | 10,323.4 s, 98.3 % |
| job cpu (sum of every fire's `cpu_s`) | 5,591.5 s, 88.4 % | 9,188.7 s, 87.5 % |
| held but not on a core (held less job cpu) | 456.6 s, 7.5 % of the held time | 1,134.7 s, 11.0 % of the held time |

What the figures are, by `measure/sched_trace/RUN.md` and the code. The engine asks for a timeline
row once every loop turn, after the fill, whether or not the fill submitted a job (`engine.run`).
A row is written at most every 2 s, and also at the first turn after each dump (every 120 s in
these runs) and once at the finish, after the snapshot at the stop (`sched_trace.sample`,
`TIMELINE_EVERY_S`, `_dump`; RUN.md, the files table: "at most every 2 s and one at each dump").
So rows can stand less than 2 s apart: 7 such gaps on the stepped, resumed decode and 13 on the
twin, the shortest 0.499 s and 0.151 s (`timeline.jsonl`). The loop turns only when a job
completes: its wait has no timeout unless the run is draining (`engine.run`), and while it drains
there is no fill. So a row is taken just after a refill, except while the run drains and at the
finish, and "in flight" is how many jobs were out at such a moment. It is a count at those
moments, not a share of time. A stretch in which few jobs complete gives few rows or none. The
finish's row has nothing in flight: it is the 0 among "fewer than 6" on both runs (916.168 s and
1,515.102 s); the other two of the stepped decode's three, with 2 and 1 in flight at 903.633 s
and 905.881 s, fall in the 2.3 s before its last merge at 905.911 s (`timeline.jsonl`). The cut at the intake
plus 5 s is the one the lead used by hand; it is kept so the figures are his. On the twin it drops
the one row (14.263 s, 1 in flight) taken while the survey ran alone.

A fire's `wall_s` runs from the moment the engine thread submits the job to the end of that job's
merge: the trace stamps the start before the submit and the end after the job's facts are folded
(`engine._fill`, `engine._merge`, `sched_trace.fire` and `fire_done`). So a slot counts as held for
that whole span. A fire's `cpu_s` is the job's own thread clock (`time.thread_time`).

The same spans, laid on the time axis from the intake's end to the run's end (`tables.py engine`,
the time-weighted lines):

| | stepped, resumed | twin |
|---|---:|---:|
| share of the time with all 7 slots held | 92.7 % | 96.5 % |
| empty slot seconds in all (slot seconds less held) | 273.9 | 183.2 |
| of them, before the first job was submitted | 140.9 (intake end 13.023 s, first submit 33.149 s) | 0.7 |
| of them, after the last job's merge | 71.8 (905.911 s to 916.168 s) | 72.8 (1,504.700 s to 1,515.103 s) |
| of them, between | 61.3 | 109.7 |
| seconds with exactly one slot held | 0.5 | 11.7 |

On the stepped, resumed decode no job ran for the first 20.1 s after the intake. At the first
timeline row (33.239 s, just after the first fill) the engine thread had been busy 20.216 s, 17.576 s
of it in the push category, where each woken bookmark is asked whether it retires, its next stage
(the place row's stage callback among them) and its price, and is seated on the frontier
(`engine._push_worker`). That is the resume's start: the snapshot's facts are folded back in
(`engine._replay`) and the work they wake is queued. It is about half of that
run's empty slot seconds. On the twin the first job was the survey, and it ran alone for 11.655 s
before the second job was submitted. On both runs the stretch after the last merge, about 10 s, is
the snapshot at the stop (below), with no job out.

The held time not on a core can hold, and the trace does not split it:
- a wait for a core: the thread is ready but not running;
- a wait for a page of a scan's plane from disk: the planes are memory-mapped
  (`data.PlaneRaster.open`), and a page not yet in memory is read on first touch, off the thread's
  clock;
- the wait after the job finished until the engine thread merged it, and that merge itself: jobs
  that finish together are merged one after the other (RUN.md, "Is the main thread the
  constraint?");
- work in a job outside its own clock: with the trace armed the tile rows take their cut's digests
  in the job after the clock is read (RUN.md, `main_thread_s.tracer`).

#### What the engine thread cost a job

| | stepped, resumed | twin |
|---|---:|---:|
| engine thread busy (every category but wait and intake) | 69.2 s | 106.9 s |
| jobs | 11,273 | 43,434 |
| busy a job | 6.14 ms | 2.46 ms |
| mean job cpu | 0.496 s | 0.212 s |
| busy seconds per second of job cpu (busy / the sum of the jobs' cpu; the lead wrote "of one worker's job cpu") | 1.24 % | 1.16 % |
| measured: busy as a share of the wall after the intake | 7.66 % (69.2 of 903.1 s) | 7.12 % (106.9 of 1,500.9 s) |
| the ratio times this run's 7 workers, for comparison with the line above | 8.67 % | 8.14 % |
| the ratio times 18 workers: an ESTIMATE | 22 % | 21 % |
| one-off costs inside the busy figure: the start, busy at the first timeline row | 20.216 s | 0.103 s |
| one-off costs: the snapshot at the stop | 10.256 s | 10.402 s |
| the tracer's own bucket, inside the busy figure | 0.536 s | 4.839 s |
| the same ESTIMATE without the start and the snapshot | 12.5 % | 18.9 % |
| the same, without the tracer's bucket as well | 12.3 % | 17.9 % |

The 18-worker rows are an estimate, not a measurement. The arithmetic multiplies the engine
thread's busy seconds per second of job cpu by 18. It assumes two things. The mix of jobs is the
same as in these runs. The engine thread and the workers speed up alike on the other machine.
Neither was measured: no decode ran on machine 5 for this. The arithmetic also takes each of the 18
workers to run job cpu every second; here the jobs' cpu was 88.4 % and 87.5 % of the slot time, so
at 7 workers the same arithmetic gives 8.67 % and 8.14 % where the measured share was 7.66 % and
7.12 %. And it spreads the one-off costs over the jobs. On the stepped, resumed decode the start
before the first job (20.216 s, above) and the snapshot at the stop (10.256 s, written once the
last job has merged, `engine._finish`) are 30.5 of its 69.2 busy seconds; without them its figure
is 12.5 %. On the twin, without the snapshot it is 18.9 %. The busy figure also holds the tracer's
own bucket.

#### What is left on the engine thread, by seconds

From `tables.py engine`. The rows are the lead's list (LEAD-NOTE-2), not the whole busy figure.
Callback, fold and work figures are inclusive and overlap the exclusive categories, so the rows do
not add up to the busy figure. The whole is the exclusive categories, which do add up to it
(`tables.py engine`, the categories line): on the stepped, resumed decode fill 24.712, push 22.270,
snapshot 10.256, fold 7.031, births 2.311, merge 0.887, other 0.592, tracer 0.536, stat 0.258,
touch 0.196, close 0.169 s; on the twin push 29.946, births 22.969, fill 17.460, fold 11.071,
snapshot 10.402, merge 5.069, tracer 4.839, touch 2.362, stat 1.044, close 0.945, other 0.789 s.
The place row's stage runs inside push and fill (at a wake and at a pop), its prepare inside fill.
The table below leaves out merge, tracer, touch, stat, close and other, and the part of push and
fill that is not the callbacks it names. The rows stand in the order of the lead's list, not by
size. "The plan" is section 3 of the brief.

| what | stepped, resumed | twin | what the code does there | the plan |
|---|---:|---:|---|---|
| the place row's stage (callback) | 24.113 s, 21,230 calls | 28.052 s, 20,094 calls | at every wake and every pop of an unplaced window it asks the done check, then works out the window's next rung, which builds the list of the region's placed windows as anchors by walking every placement (`place_sched.worker_stage`, `ladder_stage`, `anchors_of`) | step 6, the anchor list kept by the placement fold: not built; the done check in it: step 3, built (`a424cbbb`) |
| the place row's prepare (callback) | 16.780 s, 1,522 calls | 4.355 s, 1,993 calls | at a pop it picks the seeds from the placed windows the window has not tried yet, or the pages for a cold pass, and builds the pass's job (`place_sched.prepare_place`, `untried_consult`) | step 6: not built |
| the place row's outcome fold (PlaceOutcome) | 4.657 s, 1,522 calls | 2.760 s, 1,993 calls | moves the window's ladder state after a place job: the rungs tried and spent, a subdivision, a sleep (`store_folds._fold_place_outcome`); in every outcome but an accepted pose, a refused fit that put the window to sleep, and a fresh subdivision with children, it then asks for the window's next rung (`_settle_ladder`, `place_sched.ladder_rung`), which builds the same list of the region's placed windows as anchors by walking every placement (`untried_consult`, `anchors_of`) | step 6, the anchor list kept by the placement fold: not built; by the code it reaches this fold's anchor walk as well as the stage's and the prepare's, and how much of the fold's seconds the walk takes is not measured; the rest of the fold, moving the ladder state, is in no step (step 7's fold items are the colour row's); the lead's list counts this fold with the place row |
| births (exclusive category) | 2.311 s | 22.969 s | when a folded fact creates work, lists each row's new subjects, has each declare the keys it reads, and subscribes those keys in the wake index; a standing row whose creating fact arrives again declares its keys again, unless it has retired (`engine._births`) | not in the plan |
| the snapshot at the stop (exclusive category) | 10.256 s | 10.402 s | writes the run's facts to `facts.npz` after the last job has merged (`operator.snapshot_traced`); these runs had `--snapshot-every 0`, so it is the only snapshot | step 8, the periodic snapshot packed off the engine thread: not built |
| the intake (exclusive category, outside the busy total) | 13.023 s | 14.160 s | reads each scan, hashes it once and writes its colour planes and their reduced levels to the run folder, before the first job (`plugins/intake.py`, `ingest_captures`) | step 8, the intake in parallel: not built; the single hash: 4.2, built (`b7363365`) |
| the folds other than the place outcome (exclusive fold category less the PlaceOutcome fold) | 2.374 s | 8.310 s | folds every other fact of a merged job into the store: placements, colour evidence rows, refine outcomes, attempts, certificates (`store_folds.py`) | step 7 names three fold items (the colour row's cover made by its job, cells and reach recomputed only when their inputs changed, the pitch median kept): not built; how much of these seconds they are the trace does not say. On the stepped decode the figure holds the replay of the snapshot's facts (its 1,227 Placement folds are the replayed placements: it committed no pose) |
| refine.color's prepare (callback) | 1.186 s, 1,102 calls | 4.686 s, 4,185 calls | at a pop it checks the window's certified reach and its cells (whether any cargo cell is emitted) and takes the median pitch of the lane-page's windows (`color_refine.prepare_color_refine`) | its window mapping went to the job in step 5 (`40be4573`); the pitch median is step 7 and the cell test is in section 6: not built |
| the done check (work meter: hold + judge + grid step) | 1.064 s | 9.111 s | the done check's own work, wherever it ran: in the place row's stage, in the Placement fold, in the Certificate fold | step 3, built (`a424cbbb`) |

The trace does not split the place row's stage. The done check's seconds are partly inside it and
partly in the folds, so the stage's time less the meter's is not the stage's time outside the check
(decode 1, above). Nor does it split the stage by time. On the stepped, resumed decode the stage is
asked at each wake of an unplaced window that does not retire (`engine._push_worker`), and 74,445 of
the run's 99,533 wakes came before the first timeline row at 33.239 s, in the resume's start, while
no job was out (`timeline.jsonl`, its first and last rows). How much of the stage's 24.113 s, and of
the place row's 45.551 s, is that one-off start is not known.

**The births category on the twin.** Three read callbacks sit inside it. By the code each is called
at a bookmark's birth and at each re-birth of a bookmark not retired (`engine._births`); here the
trace's census of births and re-births adds up to the calls exactly:

| callback | calls | s | ms a call | births | re-births |
|---|---:|---:|---:|---:|---:|
| tiles.local/reads | 64,103 | 4.212 | 0.066 | 4,717 | 59,386 |
| tiles.planek/reads | 82,120 | 2.959 | 0.036 | 10,172 | 71,948 |
| tiles.swim/reads | 66,877 | 2.726 | 0.041 | 4,717 | 62,160 |

Every row's read callbacks together took 10.311 s and every row's subject callbacks 1.985 s; the
other 10.673 s of the category the trace does not split. A read callback lists the keys a tile's
row wakes on: the page's plane fields, the covering windows' poses, the failed attempts that arm
it, the neighbouring tiles' certificates (`local_ctx._local_reads`, `plane_k._planek_reads`,
`swim._swim_reads`). On the stepped, resumed decode the category took 2.311 s, with the same three
callbacks at 0.332 s, 0.171 s and 0.317 s.

#### Where the workers' time went, in the same runs

From `tables.py run`, `events.jsonl`. On the twin, 9,188.7 s of job cpu in all:

| row | jobs | job cpu s | share of job cpu | certificates |
|---|---:|---:|---:|---:|
| color | 50 | 580.6 | 0.063 | 0 |
| fields | 2 | 19.0 | 0.002 | 0 |
| fields.collect | 2 | 278.1 | 0.030 | 0 |
| place | 1993 | 248.7 | 0.027 | 0 |
| refine.color | 4185 | 970.4 | 0.106 | 0 |
| survey | 1 | 11.4 | 0.001 | 0 |
| tiles.local | 1546 | 2117.4 | 0.230 | 211 |
| tiles.retry | 22818 | 3481.6 | 0.379 | 87 |
| tiles.scan | 12837 | 1481.6 | 0.161 | 2404 |

The stepped, resumed decode spent 5,591.5 s of job cpu and certified nothing; tiles.local took
0.592 of it (decode 1's table above, with `tables.py run` for the shares).

## What the runs show, and what they do not

They show:
- The merged code ran two real decodes to their bound. Both stopped in order on one signal,
  drained their jobs in flight and wrote their products; neither recorded a fold error
  (`report.json`: fold errors 0). Decode 2 certified 2,702 tiles; decode 1 certified none.
- On the two stored snapshots the done check asked per window gives the same answers as the old
  region map, to the bit, for every window and every page.
- On both decodes the engine thread waited for jobs 0.910 and 0.920 of the wall, and the jobs kept
  the 7 workers 0.872 and 0.866 occupied (job cpu over the whole wall times 7, the intake
  included).
- On both, the largest callback of the trace is the place row's stage (24.113 s and 28.052 s).
  The done check charged 1.064 s and 9.111 s, part of it outside the stage (in the Placement and
  Certificate folds); the trace does not split it.
- How full the 7 workers were, from the intake's end to the run's end: the worker slots were held
  95.7 % and 98.3 % of the slot time, and all 7 were held 92.7 % and 96.5 % of the time. The
  timeline's rows, taken just after refills, had all 7 jobs in flight in 99.0 % and 99.7 % of
  them. The jobs' own cpu was 88.4 % and 87.5 % of the slot time. The slot time is the wall after
  the intake times 7, so these are the 0.872 and 0.866 of the bullet above with the intake left
  out; a slot counts as held from the job's submit to the end of its merge, so it is held longer
  than its job's cpu runs.
- Where the slots stood empty (273.9 and 183.2 slot seconds). On the stepped, resumed decode 140.9
  of them lie before its first job, while the engine thread worked alone for 20.216 s at the
  resume's start. On both runs about 72 lie after the last job's merge, while the engine thread
  wrote the snapshot at the stop. On the twin the survey ran alone for 11.655 s at the start.
- On both, the engine thread was busy 12.4 ms and 11.6 ms for every second of job cpu (1.24 % and
  1.16 %; 6.14 ms and 2.46 ms a job), and 7.66 % and 7.12 % of the wall after the intake. Its
  waiting (0.910 and 0.920, above) is a share of the whole wall, the intake's 13 to 14 s included,
  so the two do not add to one.
- What is left on the engine thread, by seconds, in the lead's list: the place row first on both
  (its stage, prepare and outcome fold 45.551 s and 35.168 s together, the stage's share of the
  done check included, and on the stepped decode an unknown part of the resume's start); on the
  twin the births category is the second-largest exclusive category
  (22.969 s), after push (29.946 s); on both the snapshot at the stop took about 10 s and the
  intake 13 to 14 s.
- The receiver lane, fast and with the slow switch, and the default lane, fast, passed on
  `01c94d29`. The default lane with the slow switch failed there and passed on `a7fd9110` once the
  stopped record was gone. The two oracle-switch files passed on `a7fd9110`. Every lane the brief
  had left unrun has run.

They do not show:
- What the batch saves. No run was made from `96367a6d` with the meters on the old code, and the
  old done check's cost is in none of these runs. Nothing here is a before-and-after.
- Anything beyond one decode of each page, on one machine, at 7 workers, for 15 and 25 minutes.
  Neither decode recovered the payload, and neither was meant to in its time.
- The engine thread on a resume that yields: decode 1 resumed a run that had ended with nothing
  left to do, and its 11,273 jobs certified nothing.
- What the batch did to the yield. The equal-cpu table compares two trees, of 2026-11-12 and of
  2026-11-27, and two worker counts.
- Which tree a decode ran from, from its own run folder: an export leaves no commit in the run's
  `tree` file.
- The engine thread at 18 workers or on machine 5. The 22 % and 21 % are an estimate from machine 1 at
  7 workers, which assumes the same mix of jobs and that the engine thread and the workers speed up
  alike; no decode was run on machine 5 for it.
- What moving any of the remaining items off the engine thread would buy. Nothing was moved and
  nothing was run to compare.
- What the held time not on a core is made of (a wait for a core, a page read from disk, the wait
  for the merge and the merge itself, work outside a job's clock): the trace does not split it.
- How much engine-thread work sits inside the held time. A slot is held until its job's merge has
  ended, so the wait for the engine thread and the merge are inside the 95.7 % and 98.3 %; how much
  of the held time not on a core they are, the trace does not say.

## What is open

- The before-and-after measurement of the brief's section 3 (a run from `96367a6d` and one from
  the tip, traced, on the two pages), on the owner's go.
- Three threads this work found, each a line in `docs/TODO.md`: the fixture cache publishes the
  record of a decode stopped by a signal; on a resumed run the status block and the report's
  capture facts say there are no regions; on the stepped page the place row's stage is the largest
  callback of the trace, and the trace does not split it.
- Three more from the section on what is still on the engine thread, each a line in `docs/TODO.md`:
  on a resume no job was out for the first 20 s after the intake while the engine thread folded the
  snapshot back in and seated the work it woke (140.9 of the stepped decode's 273.9 empty slot
  seconds); the births category on a page decoded from nothing (22.969 s on the twin, with the
  three read callbacks); and the retry row's share of the job cpu on the twin (0.379 for 87 certificates),
  added to the line on the residue rows' order, which carries the retry's yield.
- A traced decode on machine 5, which is what would replace the estimate by a measurement.

## Files

| file | what |
|---|---|
| `tables.py` | prints every number of this record from the files: `run`, `engine`, `marks`, `parity`, `lanes`, `tree`; reads only |
| `done_parity.py` | the done check's verdicts and marks on a stored snapshot, per window, through one tree; reads only; writes its one output and an empty run folder beside it |
| `bounded_decode.sh` | one time-boxed, traced real decode from an exported tree, stopped by one SIGINT at the bound |
| `scratch/main-thread-2026-11-27/evidence/` | the lane outputs, the parity outputs and the lead's account (not tracked) |
| `scratch/main-thread-2026-11-27/run-p7-*.log`, `run-p7-*.<pid>/` | the two decodes' logs and run folders (not tracked) |
