# measure/e049_placement_control: today's receiver on the untouched page 7 of experiment 049, against its blind-repaired twin

A measurement on the material of experiment 049 (`experiments/049-stage5-cmy8-dropped-lines.md`),
on the owner's go of 2026-11-20 ("measure it out"). Its section 049.13 names a control that was
never run: the receiver on the untouched 2400 dpi scan of page 7, fresh. The seven unrepaired
scans had placed 998 windows in 156,985 place jobs on the tree of 2026-11-09, the blind-repaired
twins about 80 % of their windows at four jobs each on the tree of 2026-11-19 (the tables below),
and nothing of today's tree had ever read an unrepaired scan. This control decodes the untouched
page 7 and its blind twin on one tree, one after the other, with the same arguments, and reads the
placement outcomes off the records: how many windows place, by which route, at which level, how
many address words lock, how many place jobs each placement costs, and what the settled windows
say. Everything it produces goes to `scratch/e049-placement/` of the tree it runs in, never
committed. No file of the record is edited.

## Files

| file | what |
|---|---|
| `run.sh` | the two decodes, each fresh and capped (default 90 min, SIGINT then SIGKILL after a 180 s drain), one after the other; waits while another receiver decode or analyzer pass is running; logs under `scratch/e049-placement/logs/` |
| `tables.py` | the placement outcomes of any run folders from their `events.jsonl`, `report.json`, `argv` and `tree`: one table per run, one row per capture, and one comparison over all captures, the address-word contradictions among the columns; no number typed |
| `inject.py` | writes a run's `facts.npz` with a capture's `CaptureSteps` added from a version-2 line list (the port's, blind.py's, or the lab's v1 or v2 list), for `--resume`; the port's and blind.py's edge coordinates become native px by centre once, here or in the fold's shared function (STEP-TERMS-PLAN F1, 2026-11-21) |

Run, from the tree's root:

    measure/e049_placement_control/run.sh > scratch/e049-placement/logs/run.log 2>&1 &
    PYTHONPATH=src:. env/bin/python -m measure.e049_placement_control.tables scratch/e049-placement/run-p7-unrepaired-2400.* scratch/e049-placement/run-p7-blind-2400.* --out scratch/e049-placement/tables/tables.md --json scratch/e049-placement/tables/tables.json

(the receiver appends its pid to the run folder's name). `WAIT=0` in front of `run.sh` skips
the wait for another heavy pass, on the owner's word only.
`RESUME=<facts.npz>` in front of `run.sh` passes `--resume` with that snapshot and runs only the untouched page 7 under the name `p7-unrepaired-2400-$RESUME_TAG` (default `resumed`); `WAIT` is kept (STEP-TERMS-PLAN F1, 2026-11-21).
2026-11-26: `inject.py` is a pointer and needs the tree before 2026-11-26 (commit `b838511a`); a
snapshot it wrote is a phase-1 snapshot, which this tree's `snapshot.read` refuses by name, so
`RESUME` with one no longer runs here. Today a line list reaches a decode as a sawtooth file:
`./confetti.py sawtooth SCAN --dpi N --format REF --list LIST`, then `decode --sawtooth FILE`
(`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` section 6).

The decode each run makes is the record's own form (`run-p7-reinserted.2258/argv` of 2026-11-12),
with today's tree and the capture of this control:

    PYTHONPATH=src:. env/bin/python -P -m holo.receiver decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 8 --diag 8023 --max-pages 7 --dpi-force 2400 --run-dir scratch/e049-placement/run-NAME --out scratch/e049-placement/out-NAME.tar CAPTURE

The captures (read only): the untouched scan `scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`
(sha256 `4c0d2a128a15bc38…`, the record's) and the blind twin
`scratch/e049-blind/stage5-cmy8-2400-p7.blind.tiff` (sha256 `65adf4be4f0d0764…`, the twin the
receiver read on 2026-11-19), both in the main checkout's scratch. The cap exists because the
question is placement, which the twin finishes in minutes and the untouched scan in well under an
hour of the record's cpu; a run stopped at the cap is marked so in `logs/control.log`, and its
certificates are then a lower bound, not a result.

## What it decides

- Whether today's tree places the untouched page as the tree of 2026-11-09 did (3 to 8 % of the
  planned windows, one to three word locks per page, the rest by chain), or better: the exact
  level scale, the mapping's fixes and the aperture's centre came in after that tree.
- The placement cost of the sawtooth on one tree, one machine, one page: the same instrument on
  both runs, so the page count, the resolution, the machine and the tree are no longer confounded
  (049.4's caveat).
- What the settled states of the untouched page say about where placement fails today: the pose
  gate, the word decode, the chain consults, the audit.

## How to read the numbers

- planned counts every place subject the scheduler seated, the four children of a quartered
  window included, so a page whose windows all fail plans about three times as many subjects as
  one whose windows place; the share is placed over that, per level, and is read beside the
  absolute count of placed windows.
- A settled state is one event per rung refusal, so a window that walked the whole ladder counts
  once under each rung it refused.
- mismatch is the accepted commit's evidence-weighted address mismatch (lower is better).
- contradictions counts the `Contradiction` events of the capture: the alarm of 2026-09-04
  (`plugins/contradiction.py`, ruling D1) that fires when an adopted WORD-routed placement
  disagrees with a standing neighbour placement by a whole cell or names another page over the
  same paper cells, one event per such neighbour; a diagnostic that gates nothing. Chain
  placements never raise it, so it watches the word locks only. The run's total is cross-checked
  against report.json's `contradictions`. A record with neither that key nor any such event
  says "not in this record", never 0 (STEP-TERMS-PLAN F1, the counter for F2's measurement).

## Results

### 2026-11-20, the untouched page 7 at 2400 dpi on today's tree, stopped at 19 min 40 s

Tree `2015d3b9` (`release-1-176`; the `tree` file says dirty because the runner's own WAIT
switch was not yet committed, `7b1791fc`; no file under `src/` differs from main `15cc5558`),
8 workers beside the owner's analyzer pass on the blind twins (8 workers, 32 GB resident),
started 13:40:37 CET on the owner's "start now", stopped by one SIGINT at 14:00:17 CET on his
word after "isn't this just a waste of cycles?" (the orderly stop: 7 in-flight jobs drained into
the snapshot). The blind twin was not decoded: no receiver source changed between the twins'
run (`31c68e2f`) and this tree, so run-all-blind.36865's page 7 stands as the twin's result on
this tree. The numbers are `scratch/e049-placement/tables/tables.md` (this control) and
`tables/record.md` (the record's runs), both printed by `tables.py`.

| capture, run | tree | wall | planned (2 ppc / 4 ppc / native) | placed | share | word locks | routes | place jobs, cpu | jobs per placed | place jobs queued at the stop | mismatch median / p90 | contradictions |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| untouched p7, this control | 2015d3b9 | 0:19:40, stopped | 2,226 (1,582 / 322 / 322) | 58 (0 / 27 / 31) | 2.6 % (0 / 8.4 / 9.6) | 2 | chain 56, word 2 | 13,279, 6,593 s | 229 | 1,636 | 0.124 / 0.159 | 0 |
| untouched p7, run-2.6182 (the record, 14 captures, ladder spent) | 408693af | 5:54:57 | 4,514 (1,582 / 1,474 / 1,458) | 334 (0 / 150 / 184) | 7.4 % (0 / 10.2 / 12.6) | 2 | chain 332, word 2 | 33,044, 17,932 s | 99 | 0 | 0.107 / 0.177 | not counted (2026-11-21) |
| blind twin p7, run-all-blind.36865 (14 captures) | 31c68e2f | 25:20:31 | 1,156 (460 / 356 / 340) | 1,038 (384 / 331 / 323) | 89.8 % (83.5 / 93.0 / 95.0) | 2 | chain 1,036, word 2 | 2,462, 661 s | 2.4 | 0 | 0.089 / 0.170 | not counted (2026-11-21) |
| lab twin p7, run-p7-reinserted.2258 (stopped by the owner) | 8b26bd3d | 1:58:40 | 1,179 (455 / 358 / 366) | 1,043 (377 / 331 / 335) | 88.5 % (82.9 / 92.5 / 91.5) | 8 | chain 1,035, word 8 | 2,824, 916 s | 2.7 | 11,198 | 0.083 / 0.168 | 0 |

The contradictions column was added on 2026-11-21 (STEP-TERMS-PLAN F1) and read off the two
records it names with `tables.py`: 0 events on each, and report.json's `contradictions` 0 on
each, so the count is measured, not missing (both trees carry the alarm and its report key).
Neither page's word locks (2 and 8) disagreed with a standing neighbour. The two rows marked
"not counted" were not re-read in that pass.

Settled states (events, one per rung refusal), this control at the stop: consult refused
4,315, no word candidate at the centre slot 2,168 and at the rest 2,157, wide refused 2,147,
cold live refused 1,576, cold rest refused 521, pose refused 12, nothing to try 10, straddle
audit refused 0. The record's untouched page 7 after the full ladder (run-2.6182): consult
refused 10,957, no word candidate 4,179 and 4,169, cold 4,169 and 4,169, wide 4,159, pose
refused 11, nothing to try 10. The blind twin: consult refused 883, no word candidate 122 and
114, wide 113, cold 113, straddle audit 24, pose refused 3. At the stop the control had
certified 97 tiles (C 49, M 1, Y 47); that number is a lower bound of nothing and is not
compared.

What it shows:

- Today's tree places the untouched page as the tree of 9 November did: two word locks, both
  inside the first twenty minutes, then the chain, 58 windows at the stop against 334 after the
  full ladder on the old tree, at 229 and 99 place jobs each. The fixes between the trees (the
  exact level scale, the mapping, the aperture's centre) move nothing here.
- The word route is not where the sawtooth costs placement. It locks 2 windows on the untouched
  page and 2 on its blind twin (8 on the lab twin); from the same two locks the chain places
  1,036 windows on the twin and 332 on the untouched page, with the consults refused 4,315 times
  in twenty minutes here. A consult samples the window's bits through the window's own blind
  lattice fit and predicts only the origin from the anchor, and the study of 12 November
  measured that fit on the mirror line on 29 to 33 of 42 windows of this page
  (`scratch/typed-11-11/dots-2400/panel-state/DIGEST.md`); the pose gate refused 12 windows,
  so the wrong lattice passes it.
- Nothing placed at the 2 ppc level on the untouched page on either tree, where 83.5 % of that
  level's windows placed on the twin; there a half-cell step is one pixel.
- The cost is the ladder walked for nothing: 229 place jobs per placed window at the stop, 99
  after the full ladder on the old tree, 2.4 on the twin.

### 2026-11-21, the untouched page 7 at 2400 dpi with the receiver's own step profile (STEP-TERMS-PLAN F2, F3 and F5; tree fd7bf5dd)

The first decode through the terms (the owner, 2026-11-21: "go launch it right now"): `run.sh` with
`SRC=` the exported tree `fd7bf5dd` (wave 3: the lattice from the profile, the terms in placement, the
`steps` row; not wave 4), `TAG=steps-1ad387ee`, `ONLY_UNREPAIRED=1`, `WAIT=0`, 8 workers, `--diag 8023`,
`CAP_MIN=240`; started 17:33:24Z; the survey done in a minute, the `steps` job 255 cpu-s serial (every
window waits for it), placement from minute six; stopped by one SIGINT at 2 h 14 min on the owner's
word, the ladder's tail (tiles.local 3,391, planek 5,019 and swim 2,884 jobs) still queued at low
yield. The record: `scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/` (facts.npz,
events.jsonl, report.json), read with `tables.py` into `scratch/e049-placement/tables/steps-run.md`
beside the lab twin's and the control's records; the certificates from the reports' `plane_certs`.

| run | tree | planned (2 / 4 / 8 ppc) | placed | share (by level) | word locks | routes | place jobs | jobs per placed | mismatch median | contradictions | certificates (C / M / Y) | wall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| untouched p7, the receiver's own profile, this run | fd7bf5dd | 1,517 (729 / 390 / 398) | 1,200 (495 / 354 / 351) | 79.1 % (67.9 / 90.8 / 88.2) | 6 | chain 1,194, word 6 | 5,399 | 4.5 | 0.106 | 0 | 3,398 (1,411 / 597 / 1,390) | 2:16:20, stopped |
| lab twin p7, run-p7-reinserted.2258 | 8b26bd3d | 1,179 (455 / 358 / 366) | 1,043 (377 / 331 / 335) | 88.5 % (82.9 / 92.5 / 91.5) | 8 | chain 1,035, word 8 | 2,824 | 2.7 | 0.083 | 0 | 3,725 (1,484 / 699 / 1,542) | 1:58:40, stopped |
| blind twin p7, in run-all-blind.36865 | 31c68e2f | 1,156 (460 / 356 / 340) | 1,038 (384 / 331 / 323) | 89.8 % (83.5 / 93.0 / 95.0) | 2 | chain 1,036, word 2 | 2,462 | 2.4 | 0.089 | 0 | not separated in that run's report | 25:20:31 for 14 scans |
| untouched p7, the control of 2026-11-20 | 2015d3b9 | 2,226 (1,582 / 322 / 322) | 58 (0 / 27 / 31) | 2.6 % (0 / 8.4 / 9.6) | 2 | chain 56, word 2 | 13,279 | 229 | 0.124 | 0 | 97 (49 / 1 / 47) | 0:19:40, stopped |

Read: the untouched scan, decoded through the profile its own detector measured, places 79 % of its
windows at 4.5 place jobs each where the control placed 2.6 % at 229, and certifies 3,398 tile-planes
against the lab-repaired twin's 3,725 in a comparable wall time, 91 % of it, from the control's 97. The
4 and 8 px levels place like the twins' (90.8 and 88.2 % against 92.5 and 91.5); the 2 px level does
not (67.9 against 82.9 and 83.5), which is the level's alias under the mean lattice that M0 and the
F2 arm measured on the forty stored windows (0.45 to 0.60 placed at 1.96 and 2.00 px) and the
ladder's own item in the plan (F10), not the terms'. More windows are planned than on the twins
(1,517 against 1,179) because a failed window subdivides. Magenta lags on both trees (597 against
699), the read's limit, not the geometry's. The residue on lines of this record is F7's measurement,
`measure/e049_steps_residue/`.

### 2026-11-21, evening: the second 2400 dpi decode (tree 6858f6b9, waves 4 and 5 rebased onto main) and its bisect

Launched on the owner's go ("launch the 2400 dpi decode as soon as the lane is green") from the exported
tree `6858f6b9`, 8 workers, `--diag 8023`, `CAP_MIN=40`, stopped by one SIGINT at 12 min once the diag
showed cyan and magenta certifying nothing. Read at equal placement counts with the lead's timeline
script (placements, tile scans by level, certificates and below-floor outcomes by plane):

| run, tree | at 453 windows placed: scans at 2 / 4 px | certified C / M / Y | below floor C / M / Y |
|---|---|---|---|
| run A, `1ad387ee` (wave 3), the morning's decode | 2,371 / 2,633 | 311 / 8 / 599 | 1,420 / 1,567 / 1,272 |
| run B, `6858f6b9` (waves 4 and 5 on main), stopped at 12 min | 2,447 / 2,721 | 2 / 0 / 51 | 3,185 / 1,642 / 1,334 |
| bisect, `bac72d0a` (wave 4 on main), 13 min cap | 2,483 / 2,617 | 4 / 0 / 231 | 1,479 / 1,624 / 1,327 |
| bisect, `57097605` (wave 3 on main), stopped at 260 windows | - | 93 / 3 / 186 at 260 windows | - |

Run B placed as run A did (453 windows in 12 min, origins equal in 418 of 436 common windows, pitches
within 0.03 % median), its slices were as right against the lab's lines, the profiles differed in one
joint, and the sample points of both read doors were identical for the same placements through both
trees. The cause is the colour lane's head, not the terms: each run fits the lane-1 head once, on
whatever lane-1 windows the first fire caught, and run B's caught one window, the page corner, where run
A's caught about seven (`measure/e049_colour_head/README.md`, the library read of both trees on the
same windows: the read is bit-identical across trees, and the one-window head alone reproduces the
yield). The bisect by trees agrees: wave 3 on main is healthy, so main's merge is clean; wave 4's seeds
moved the chain's start and with it the first fire's timing. The fix belongs to the colour lane (a refit
while the lane grows) and needs the owner's ruling; it is in docs/TODO.md.

## The records read with the same instrument (2026-11-20)

The seven receiver runs of the record (`scratch/e049/runs/`, `scratch/typed-11-11/`,
`scratch/e049-blind/`) read with `tables.py` into `scratch/e049-placement/tables/record.md`
(run-all-reinserted.66563 has no events file and is left out); the fresh captures only here (a
resumed run replays its placements as facts, not as events). Unrepaired on `release-1-101-g408693af`, the lab twins on
`release-1-110-g8b26bd3d` (page 7) and `408693af` (the rest), the blind twins on
`release-1-172-g31c68e2f`:

| scans | windows planned | placed | share (range per capture) | place jobs per placed window | word locks per capture |
|---|---|---|---|---|---|
| unrepaired, 1200 dpi, 7 scans (run.4939) | 21,342 | 998 | 4.7 % (3 to 6) | 157 | 1 to 3 |
| unrepaired, 2400 dpi, 7 scans (run-2.6182, its new captures) | 31,404 | 2,012 | 6.4 % (4 to 8) | 114 | 1 to 2 |
| lab twins, 2400 dpi, 7 (run-p7-reinserted.2258, run-all-reinserted-machine-4.20473) | 9,581 | 7,816 | 81.6 % (68 to 93) | 3.6 | 3 to 9 |
| blind twins, 2400 dpi, 7 (run-all-blind.36865) | 10,163 | 8,138 | 80.1 % (68 to 92) | 4.0 | 1 to 5 |
| blind twins, 1200 dpi, 7 (run-all-blind.36865) | 7,351 | 5,729 | 77.9 % (64 to 90) | 4.3 | 2 to 7 |

On the unrepaired scans no window placed at the 2 ppc level; the settled states are, per
capture, consult refused (6,700 to 11,600 events), then no word candidate at the centre slot and
at the rest, and the two cold refusals (each about one per window), and the pose gate refused 75
of 151,769 outcomes in run.4939. Pages 2 and 3 place at 63 to 71 % on both repairs.

Two dated records of 2026-11-24 stand beside this README: RECORD-2026-11-24-control-plan.md (the 966-window control plan the retired test asserted) and RECORD-2026-11-24-page-7-lists.md (the page-7 lists' counts), both read from scratch material that is not committed.
