# measure/steps_sheets — the steps row and today's tree on all manner of sheets (2026-11-23)

The owner's go of 2026-11-23: "then go, and measure our current state out on all manner of
sheets." A measurement, not an experiment: no print, no scan; every decode reads existing
captures. The tree is this branch's 5bab6779 (main 8efe4c74 with the sawtooth branch: the steps
row, the step detector, the transform, placement under the steps, and pane A's overlay of the
profile); HEAD was e8064ac3 at the launch, which differs from 5bab6779 only in docs/TODO.md, so
the exported src is HEAD's src. What it is for: the state of the steps row (what it writes on
stepped pages, on healthy pages, on confetti cuts and on other printers' and scanners' sheets,
the false lines among it) and what the tree certifies against each sheet's record, before the fix
of the false lines is built. That fix, the schedule gate (42f04866), was then measured on the same
21 captures by the same dry run and on three of the sheets by a decode (Method, "With the gate").

2026-11-26: the `steps` row left the receiver. `dryrun.py one` is a pointer and `dry.sh` runs it, so
the dry run needs the tree before 2026-11-26 (commit `b838511a`), as do `dryrun.py check` and
`read.py --facts`, which read the fact's and the event's line kinds and joint signs; this tree's
`snapshot.read` refuses the phase-1 snapshots of the run dirs. Today a capture is measured, with no
decode, by `./confetti.py sawtooth SCAN --dpi N --format REF` into its sawtooth file, and pane A draws
that file in a decode given `--sawtooth FILE`
(`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` section 6).

## The material

Every capture was checked by size and sha256 against its record before the chain
(`scratch/steps-sheets/logs/precheck-sha256.txt`; all 21 match where a record carries a hash,
the four 1200 dpi pages carry none and are hashed there), and `run.sh` checks again at each start.
Every control's `argv`, `tree` and `report.json` were read; the arguments below are the records'.

| sheet (captures.py) | kind | captures | format, flags | control(s): record, tree, workers, machine |
|---|---|---|---|---|
| ab-k-stage4-540 | K page, bootstrap stage 4, 90 % print, 600 dpi scan declared at 540 | scratch/typed-11-08/stage3p1-600dpi-vec.pgm | c3-k-r0547@35x24, --dpi 540, --max-pages 2 | scratch/typed-11-08/release/release/run.16973 (VERIFIED at 770), release-1-69-g0ebccb4c, 8, machine 1 |
| ab-k-stage4-600 | K page, bootstrap stage 4, 100 % print, 600 dpi | scratch/typed-11-08/stage3p1-600dpi.pgm | c3-k-r0547@35x24, --dpi 600, --max-pages 2 | composite-pose's scratch/mapping/ab/scale-fix-f9c87511/k-stage4-100pct-600/run.8712 (VERIFIED at 768), f9c87511, 8, machine 1 |
| ab-k-e048-strips-2400 | confetti cuts, K strips, two Canon 2400 captures | scratch/e048/captures/fine-k-cuts-2400-{1,2}.tiff | c2-k-r0547-p300@20x20, --dpi 2400 twice, --max-pages 1 --complete | scratch/e048/runs/M4/rundir.34839 (VERIFIED at 219), b3077a34, 8, machine 1 |
| ab-cmy-e048-cuts-600 | confetti cuts, cmy, 600 dpi | scratch/e048/captures/fine-cmy-cuts-600-whole.tiff | c2-cmy-r0547-p200@20x20, --dpi 600, --max-pages 1 --complete | scratch/e048/runs/D0/rundir.38437 (VERIFIED at 796), df9e3f60, 8, machine 1 |
| ab-cmy-e048-cuts-2400 | confetti cuts, cmy, Canon 2400 | scratch/e048/captures/fine-cmy-cuts-2400-1.tiff | c2-cmy-r0547-p200@20x20, --dpi 2400, --max-pages 1 --complete | scratch/e048/runs/D3/rundir.41048 (open at 352), df9e3f60, 8, machine 1 |
| e049-1200-p3-twin | healthy twin, the lab's reinserted lines, e049 page 3 at 1200 | scratch/typed-11-11/stage5-cmy8-1200-p3-reinserted.tiff | 1i300-cmy8-r0775x0850x0700-p120-v1@52x36, --dpi-force 1200, --max-pages 7 | none per capture (the twins' run of 2026-11-18 is one 14-capture union) |
| e049-1200-p7-twin | healthy twin, page 7 at 1200 | scratch/typed-11-11/stage5-cmy8-1200-p7-reinserted.tiff | the same | none per capture |
| e049-1200-p3 | stepped, page 3 untouched at 1200 | scratch/typed-11-11/stage5-cmy8-1200-p3.tiff | the same | its twin e049-1200-p3-twin of this chain, at equal placements |
| e049-1200-p7 | stepped, page 7 untouched at 1200 | scratch/typed-11-11/stage5-cmy8-1200-p7.tiff | the same | its twin e049-1200-p7-twin of this chain |
| e049-2400-p7-twin | healthy twin, page 7 at 2400 | scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff | the same with --dpi-force 2400 | Q5 run-p7-reinserted-2400-ctxfit-head.47499 (dd907e6c, both colour-head changes, no steps row) and Q3 run-p7-reinserted-2400-growth-8369e379.14685, colour-head's scratch/e049-qual/, 8, machine 1, 40-min caps |
| e049-2400-p7 | stepped, page 7 untouched at 2400 | scratch/typed-11-11/stage5-cmy8-2400-p7.tiff | the same with --dpi-force 2400 | Q4 run-p7-unrepaired-2400-ctxfit-1ad387ee.45887 (src-1ad387ee with both colour-head changes, 40-min cap) and run A run-p7-unrepaired-2400-steps-1ad387ee.76787 (this branch's scratch/e049-placement/, 2 h 16 min), 8, machine 1 |
| e042-sheet-i | AltaLink cmy8 of October, four Canon 2400 captures | scratch/e042-canon-i-6.10-2400-{a,b,c,d}.tiff | c2-cmy8-r0850@53x37, --dpi 2400 four times, --max-pages 1 | measure/e042_sheet_i_steered/ (VERIFIED at 4,690 in 33 min), release-1-177-g0cb35093, 18, the owner's machine 5, nine operator switches |
| e046-three-width | AltaLink cmy8 three widths, two Canon 2400 captures turned 180° | scratch/e046/e046-c2-cmy8-r0775x0850x0700-scan-2.tiff, -scan.tiff (M1's order) | c2-cmy8-r0775x0850x0700@53x37, --dpi 2400 twice, --max-pages 1 --complete | scratch/e046/runs/M1/rundir.40735 (VERIFIED at 5,165, stopped by hand after about 3 h), 2fa8fd5c, 14, machine 4 |
| e044-sheet-a | HP M281 cmy, one Canon 2400 capture | scratch/e044/captures/E044-A-c2-cmy-r0775x0700-hp-scan.tiff | c2-cmy-r0775x0700@53x37, --dpi 2400, --max-pages 1 | colour-head's scratch/e044-cmy/ctxfit-A (VERIFIED at 3,141), 8efe4c74, 18, machine 5 |
| e044-sheet-b | HP M281 cmy c3, two Canon 2400 captures | scratch/e044/captures/E044-B-c3-cmy-r0850-hp-scan{,-2}.tiff | c3-cmy-r0850@35x24, --dpi 2400 twice, --max-pages 1 --complete | colour-head's scratch/e044-cmy/ctxfit-B (VERIFIED at 1,680), 8efe4c74, 18, machine 5, nine operator switches |

Capture paths are under <repo>/; the worktrees under its <worktree>
No entry was dropped: every capture and every control named for (a) to (e) is on disk. Notes:

- e042's record keeps no `events.jsonl` (it stayed on the owner's machine, hashed in its
  PROVENANCE.tsv), so its equal-cpu reading is at its ten flips only (`flips.tsv`: cumulative cpu
  and certificates before each operator switch and at the RunDone), totals without planes.
- The e044 and e042 controls ran at 18 workers on machine 5, e046's at 14 on machine 4; this chain runs
  8 workers on machine 1 (10 cores, 64 GB). Their cpu and wall carry the machine and the workers, and
  e042's and e044-B's the operator's switches as well.
- The 2400-p7 controls ran at 40-minute caps like this chain, except run A (to its end).
- The 1200 dpi pages have no per-capture record; the stepped page is read against its own twin of
  this chain, decoded by the same tree just before it.
- Every control was read off its disk once, into `scratch/steps-sheets/read/ctl-*.json`, on
  2026-11-23 between 00:26:25Z and 00:26:29Z, before the chain; the five records in the
  colour-head-d6cc3e worktree among them (T0's second table). The tables read those json files
  only; `tables.py read` reads a control only when its json is missing and skips, with a printed
  note, a control no longer on disk, so the record stands if that worktree is removed. Those five
  controls belong to e049-2400-p7, its twin and e044, which were not decoded, so no table compares
  against them.

Decoded and dry-run only. The chain decoded the first six entries in its order, then the
orchestrator stopped it on the owner's correction of 2026-11-23 (chain.log's stop line at
11:20:03Z, T0): "why does this experiment even need to go beyond the steps workers? why the full
decodes? why even run the receiver at all?" The steps row's findings are a function of the
capture, its survey regions, k and the declared pitch alone (`plugins/steps.py`, the job's doc), so
they need the row's own path and no decode. The six decodes' end lines (rc, wall, status) and the
one operator signal, in the page 3 twin's decode log, are T0's, from
`scratch/steps-sheets/logs/control.log` and the run logs; the page 3 twin, running at the stop,
ended at 11:21:58Z (T0). The other nine entries (e049-1200-p7-twin, e049-1200-p3, e049-1200-p7,
e049-2400-p7-twin, e049-2400-p7, e042-sheet-i, e046-three-width, e044-sheet-a, e044-sheet-b) were
dry-run only. All fifteen entries, the six decoded ones included, were dry-run (Method, "Dry run");
the six decoded ones are the identity check of the dry run against the row inside a decode.

The overwritten before entry. On 2026-11-23, before the dry run's root was a parameter, the
orchestrator re-ran the strips' second capture (ab-k-e048-strips-2400, c1fd98a63edd) through the
gated row as a check, so `scratch/steps-sheets/dry/ab-k-e048-strips-2400/c1fd98a63edd/` holds the
gated row's output (its event.json, findings.json, journal.json, survey.json and pane-A.png; the
time is in the Dry run section's note). Its before stands in the before decode,
`scratch/steps-sheets/runs/ab-k-e048-strips-2400-5bab6779.69899/events.jsonl` (its StepsMeasured
event, equal to the dry run's as D0 shows), in its dry log `scratch/steps-sheets/dry/logs/ab-k-e048-strips-2400-1.log`,
and in the tables as committed at 15746db3. `tables_dry.py` reads that capture from the decode's
events, for its dry process's wall and peak RSS from that run's end line in
`scratch/steps-sheets/dry/logs/dry.log`, and for the cells neither carries (D1's areas, D2's
readings by region, D4's cpu) from `tables.md` at 15746db3, marked with a dagger, so D0 to D4 keep
their numbers; G1 reads its before from the decode. `pass1_table.py` still reads that folder's
findings.json for the region extents and device pitches, which are upstream of the gate: the Dry
run section's note checks the folder's survey regions and device pitches equal to the decode's. The
450 px panes `panes/dry-*.png` were rewritten by the gated dry run and are the gated row's now; the
before's full-size panes stay in each capture's folder under `dry/`, that capture's excepted.

## Method

One chain (`chain.sh`), one decode at a time from the export of 5bab6779's src
(`scratch/steps-sheets/trees/src-5bab6779/`), cheapest first, each through `run.sh`: 8 workers,
`--diag 8023`, the record's format and flags, capped at 40 minutes (SIGINT, a 180 s drain, the
records written as they stand), waiting while another receiver decode or analyzer pass runs. Each
run's record is its run dir (`argv`, `events.jsonl`, `facts.npz`, `report.json`, `pane-*.png`,
`src-tree`) and its decode log. `read.py` reads a run dir: the StepsMeasured event per capture
(the row's verdict, the regions' device pitches, the lines by kind and sign, the joints) beside
the CaptureSteps fact of facts.npz, the steps job's cpu, the certificates by stream at placement
marks and at the end, cpu by plugin, and the status; `tables.py` reads every run and control through
it into json files and writes `tables.md` from those only; `panes.py` copies each pane A at
450 px wide into `panes/`. Certificates are counted as the precedent counts them (every certified
TileOutcome, `measure/e049_colour_head_qual/compare.py`); first certifications beside them. Every
line and joint on a healthy page (the twins, the confetti cuts, e042, e044 and the stage-4 page) is
false by construction of the material; on the stepped pages the row's list against the lab's truth
is `measure/e049_steps_detector/`'s, not repeated here.

### Dry run

`dryrun.py one ENTRY INDEX` runs, per capture and in one process, the receiver's path up to and
including the steps row, as libraries, from the same export of 5bab6779's src: the ingest as
`plugins/intake.ingest_capture` does it (the capture id the file's sha256, the native planes
copied to u8 memmaps, the platen backing and the ladder), without decimating the sub-native levels,
which neither the survey nor the steps row reads; the survey (`survey.survey_capture`, the survey
job's call), giving the regions and the real SurveyDone with its preview; the steps job
(`steps.steps_job`) with k = `color_sites.cell_dots_of(row)` and the declared pitch
`steps.declared_pitch_px(capture, row.pitch_in)`, exactly as `prepare_steps` builds it. The
detector's per-region profiles are observed through a pass-through recorder around
`step_terms.measure_profile`, not recomputed, so the per-region findings (each line's stats, the
regions behind each merged joint, by `capture_joints`'s own grouping) come from the very profiles
the job turned into its fact and event; the script asserts that those profiles rebuild the job's
event exactly. Pane A is rendered by `diag.panes.render_pane` from a model folded over RunOpen,
the CaptureOpen, the survey's events and the StepsMeasured event. Per capture it writes
`scratch/steps-sheets/dry/<entry>/<capture12>/` (`event.json` with the arrays, `journal.json` as
events.jsonl records it, `survey.json`, `findings.json` with the cost, `pane-A.png`) and
`panes/dry-<entry>-<capture12>.png` at 450 px wide. Wall, cpu (process) and peak RSS
(`ru_maxrss`) are the dry process's own; the captures ran three at a time, smallest first
(`dry.sh`, `scratch/steps-sheets/dry/logs/dry.log`), so a wall carries its neighbours.

The identity check (`dryrun.py check ENTRY RUN_DIR`), done first on ab-k-e048-strips-2400 and then
on the other five decoded entries: the dry event in its journal form equal key for key to the
StepsMeasured event the decode's `events.jsonl` recorded (measured, reasons, k, the regions'
pitches, every line's kind, sign, region and polyline shape, every joint's position, size, sign
and kind), and the dry fact's polylines and joints equal value for value to the decode's
CaptureSteps in `facts.npz`. All seven captures of the six entries are equal (table D0).
`tables_dry.py` writes the 'Dry run' section of `tables.md` from the json only.

### The pass-1 probe

The orchestrator's probe, run on every dry-run capture after the dry run
(`scratch/steps-sheets/pass1/pass1_regions.py` through `pass1_all.sh`, from the worktree's src, whose
src is 5bab6779's): per survey region of `dry/<entry>/<capture>/survey.json` and per axis, pass 1
alone as `step_terms._axis.run_bands` computes it before pass 2, over pass 1's own bands: the
plain line's median pitch f0, the median device pitch, their ratio, the median contrast and
departure, and a verdict against pass 1's bounds (`_params`). It cuts each region as shape_cells x
step_px, which equals the job's region 0 extent on 13 of the 19 probed captures (P1's region-0
line); it differs on six: three whole pages (e042's d8df, e046's da9d, e044-B's 5dd6), where the
device pitch at region 0 moves by at most 0.0026 px against the job's, and the three cut captures
(the strips' capture 1, rows +2.96 and cols -0.13 px; the cmy cuts at 2400, +0.43 and +8.61 px;
the cmy cuts at 600, where the job has no device pitch); per region on the scraps, P1's crop
column. It reads TIFF only, so the two stage-4 PGM captures were not probed. Its outputs were copied from the session's scratchpad into
`scratch/steps-sheets/pass1/probe/` (hashes in `SHA256SUMS`; the first probe on the strips'
capture 2, equal byte for byte, beside them); `pass1_table.py` writes the 'Pass-1 probe' section of
`tables.md` from them, the dry runs' findings.json, and yesterday's port lists of
`measure/e049_steps_detector/` (`scratch/e049-steps-detector/lists/`, P1c).

### With the gate

The schedule gate (commit 42f04866; `src/holo/receiver/docs/STEP-TERMS-PLAN.md` section 1, "The
schedule gate") runs pass 1 of the step detector per region and axis
(`step_terms._axis.suspect_axis`) and reads a verdict from its twelve bands' ratios of the plain
line to the device pitch: 'schedule' where their shift from one is at least 0.010 and their spread
at most 0.010 (folded about one at k = 2), 'no schedule' otherwise; pass 1's own refusals come
before the verdict. The event's per-region verdict reads 'refused' wherever the region's axis ends
unmeasured: by pass 1's refusal, or by the declared-pitch check that runs after the verdict
(`plugins/steps.py`'s `_region_schedule`); G2 splits the two by the axis's reason.
The steps row runs pass 2, which writes the lines and joints, only on an axis with a schedule, then
writes an axis with fewer than three strong dropped tracks with no line ('unconfirmed') and, where
several regions stand, keeps a joint only where two of them read it within one device cell. The
verdicts ride the StepsMeasured event (StepsAxisMark.schedule: per region the ratio median, the
shift, the spread and the verdict) and pane A's text line.

Measured the same way on the same captures from the export of 42f04866
(`scratch/steps-sheets/trees/src-42f04866/`): the dry run of all 21 captures into
`scratch/steps-sheets/dry-42f04866/` (`dry.sh` with `DRY_ROOT`, three at a time, its log
`dry-42f04866/logs/dry.log`), then three decodes through `chain.sh` with that order, 8 workers,
`--diag 8023`, capped at 12 minutes: the strips, the cmy cuts at 2400 dpi and the page 3 twin at
1200 dpi: the two cut sheets whose certificates fell against their records (T2a) and the one
healthy whole page decoded before (`gate_measure.sh`, RUN.md). `tables_gate.py` writes the 'With the gate' section of `tables.md` (G1 to G4) from the
before and after events, the findings.json costs, the run dirs, the records' read json and
`logs/control.log` only.

## Files

| file | what |
|---|---|
| `captures.py` | the sheet list as data (captures with size and sha256, format, dpi flags, --max-pages, extra flags, controls with tree, workers, machine, kind); `names`, `shell NAME`, `check`, `json` |
| `run.sh` | one capped decode of one entry from an exported tree; writes `scratch/steps-sheets/runs/<name>-<tag>.<pid>/`, `logs/run-<name>-<tag>.log`, `logs/control.log` |
| `chain.sh` | every entry in order through `run.sh`; `logs/chain.log` with a start and end line per run and `chain-done` |
| `read.py` | one run dir read off its record into json; `at_cpu` and `at_cpu_flips` for equal-cpu readings |
| `tables.py` | `read TAG` (runs and controls to `scratch/steps-sheets/read/*.json`; a control already read or no longer on disk is skipped), `tables TAG` (`tables.md` from those) |
| `panes.py` | each run's pane A into `panes/<name>-<capture>.png` at 450 px wide |
| `panes/` | not tracked: the repository ignores PNGs (`.gitignore`), so the 450 px overlays are rebuilt by `panes.py` and `dryrun.py` from the run dirs and the dry-run folders under `scratch/steps-sheets/`; the full-size panes stay there |
| `panes/` | the overlays at small size |
| `tables.md` | T0 the chain's decodes from `control.log` and when each control was read; T1 the row's findings per sheet and axis; T2 certificates against each control at equal placements and equal cpu; T2a each run's end against its controls; T3 cpu by plugin and the steps job's share; the Dry run D0 to D4; the Pass-1 probe P1 to P1c; With the gate G1 to G4 |
| `dryrun.py` | the dry run: `one ENTRY INDEX` (ingest, survey, the steps job, pane A of one capture), `jobs` (the captures, largest last), `check ENTRY RUN_DIR` (the identity check against a decode's record) |
| `dry.sh` | `dryrun.py one` over the captures of the entries given, three at a time, smallest first; `scratch/steps-sheets/dry/logs/` |
| `tables_dry.py` | the 'Dry run' section of `tables.md` (D0 to D4) from `scratch/steps-sheets/dry/**/findings.json` and `check.json` (`DRY_ROOT` for another root); the overwritten capture from the before decode's events and the committed table |
| `tables_gate.py` | the 'With the gate' section of `tables.md` (G1 to G4) from `dry/` and `dry-42f04866/`, the six run dirs of the three gated entries, the records' read json and `logs/control.log` |
| `gate_measure.sh` | a copy of `scratch/steps-sheets/gate-measure.sh`: the gated dry run, then the three gated decodes |
| `pass1_table.py` | the 'Pass-1 probe' section of `tables.md` (P1 to P1c) from `scratch/steps-sheets/pass1/probe/*.json`, the dry runs' findings.json and yesterday's port lists |
| `scratch/steps-sheets/pass1/` | the orchestrator's probe: `pass1_regions.py`, `pass1_all.sh`, `probe/` (per capture json and log), `SHA256SUMS`; not committed |
| `panes/dry-*.png` | the dry runs' pane A at 450 px wide, with the survey's regions; since the gated dry run its panes (The material) |
| `RUN.md` | the commands |

## Results

Pasted from `tables.md` (`tables.py tables 5bab6779`, then `tables_dry.py`, then `pass1_table.py`,
then `tables_gate.py`; RUN.md). T0 has the chain's six decodes and the controls' reads; T1 to T3 and
T2a cover the six decoded entries; the Dry run covers all 21 captures; the Pass-1 probe the 19 TIFF
captures; With the gate the gated dry run of all 21 captures (G1 to G3) and the three gated decodes
(G4).

### T0. The chain's decodes (logs/control.log) and the controls' reads

Each `end` line of `scratch/steps-sheets/logs/control.log`; operator signals are the lines `operator: signal N` in the run's decode log `logs/run-<entry>-<tag>.log`.

| entry | end (UTC) | rc | wall s | status line | operator signals in its log |
|---|---|---|---|---|---|
| ab-k-stage4-540 | 2026-11-23T10:51:23Z | 0 | 60 | VERIFIED 201817 bytes sha256 acc3edcb584310e5b56a1f67142e1670c1d63b75bb3a6179b7e9a334c7d1e341 | none |
| ab-k-stage4-600 | 2026-11-23T10:54:04Z | 0 | 160 | VERIFIED 201817 bytes sha256 acc3edcb584310e5b56a1f67142e1670c1d63b75bb3a6179b7e9a334c7d1e341 | none |
| ab-k-e048-strips-2400 | 2026-11-23T11:00:18Z | 2 | 370 | NOT RECOVERED — status open, 105 certificates | none |
| ab-cmy-e048-cuts-600 | 2026-11-23T11:03:29Z | 0 | 190 | VERIFIED 96300 bytes sha256 2fa329b24e1c71be137d4f373e2c1b486ea1d08c4e3001393e2bd68f318409a7 | none |
| ab-cmy-e048-cuts-2400 | 2026-11-23T11:12:15Z | 2 | 520 | NOT RECOVERED — status open, 62 certificates | none |
| e049-1200-p3-twin | 2026-11-23T11:21:58Z | 2 | 581 | NOT RECOVERED — status open, 1475 certificates | operator: signal 2 |

chain.log's last line: `2026-11-23T11:20:03Z chain stopped by the orchestrator after e049-1200-p3-twin (the owner, 2026-11-23: the findings need no decode); the remaining sheets go to the dry run`

| control (read json) | its record's worktree | read json written (UTC) |
|---|---|---|
| ctl-release-run.16973.json | the main checkout | 2026-11-23T00:26:25Z |
| ctl-k-stage4-100pct-600-run.8712.json | composite-pose | 2026-11-23T00:26:25Z |
| ctl-M4-rundir.34839.json | the main checkout | 2026-11-23T00:26:25Z |
| ctl-D0-rundir.38437.json | the main checkout | 2026-11-23T00:26:25Z |
| ctl-D3-rundir.41048.json | the main checkout | 2026-11-23T00:26:25Z |
| ctl-e049-qual-run-p7-reinserted-2400-ctxfit-head.47499.json | colour-head-d6cc3e | 2026-11-23T00:26:25Z |
| ctl-e049-qual-run-p7-reinserted-2400-growth-8369e379.14685.json | colour-head-d6cc3e | 2026-11-23T00:26:25Z |
| ctl-e049-qual-run-p7-unrepaired-2400-ctxfit-1ad387ee.45887.json | colour-head-d6cc3e | 2026-11-23T00:26:27Z |
| ctl-e049-placement-run-p7-unrepaired-2400-steps-1ad387ee.76787.json | placement-sawtooth-ea6003 | 2026-11-23T00:26:28Z |
| ctl-measure-e042_sheet_i_steered.json | placement-sawtooth-ea6003 | 2026-11-23T00:26:28Z |
| ctl-M1-rundir.40735.json | the main checkout | 2026-11-23T00:26:29Z |
| ctl-e044-cmy-ctxfit-A.json | colour-head-d6cc3e | 2026-11-23T00:26:29Z |
| ctl-e044-cmy-ctxfit-B.json | colour-head-d6cc3e | 2026-11-23T00:26:29Z |

### T1. The steps row's findings per sheet and axis (StepsMeasured; the fact's counts beside it)

| sheet | capture | axis | measured | reason | device pitch px by region | lines | lines by kind/sign | joints | joints by kind/sign | fact agrees | steps job cpu s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 (#0) | rows | False | region 0: the k-th power profile does not hold the lattice's phase: its refinement left... | - | 0 | none | 0 | none | yes | 7.13 |
| ab-k-stage4-540 | af4f6cd90016 (#0) | cols | False | region 0: the k-th power profile does not hold the lattice's phase: its refinement left... | - | 0 | none | 0 | none | yes |  |
| ab-k-stage4-600 | ad4b736be95d (#0) | rows | True | region 1: the capture (56 x 272 px across x along) is smaller than a pass-1 band (256 p... | 0: 3.005 | 0 | none | 1 | joint/+0 1 | yes | 17.41 |
| ab-k-stage4-600 | ad4b736be95d (#0) | cols | True | region 1: the capture (272 x 56 px across x along) is smaller than a pass-1 band (256 p... | 0: 3.011 | 12 | line/+0 1, line/+1 10, line_with_joint/+0 1 | 2 | joint/+1 2 | yes |  |
| ab-k-e048-strips-2400 | 1e5423893788 (#0) | rows | True | region 0: the measured device pitch (16.045 px) departs from the declared cell pitch (8... | 0: 16.045, 1: 16.872, 3: 17.578, 4: 15.134, 5: 15.319, 6: 15.378, 7: 15.467, 8: 18.370, 9: 15.975, 10: 16.200, 11: 15.891, 12: 15.616, 13: 16.074, 14: 8.024, 15: 18.581, 17: 17.116, 18: 17.147, 21: 17.970, 22: 16.933, 23: 17.730, 24: 8.046, 25: 17.862, 26: 14.985, 28: 16.028, 29: 15.873, 32: 8.032, 33: 16.172, 34: 16.449, 35: 16.758, 36: 15.599, 37: 14.094, 38: 16.773, 39: 16.890, 41: 14.605, 42: 13.812, 43: 15.268, 44: 15.234, 46: 13.472, 47: 17.784, 48: 15.922, 49: 15.352, 50: 19.313, 52: 16.744, 54: 16.418, 55: 7.971, 56: 15.641, 57: 15.230, 58: 13.706, 59: 17.003, 60: 16.264, 61: 18.553, 62: 16.002, 64: 8.123, 65: 17.747, 66: 18.271, 68: 18.927, 69: 14.089, 70: 18.438, 71: 17.461, 72: 13.974, 73: 8.020, 74: 15.495, 75: 17.015, 76: 8.066, 77: 18.723, 79: 15.870, 80: 18.241 | 36 | line/+0 22, line_with_joint/+0 14 | 122 | joint/+0 102, joint/+1 20 | yes | 81.23 |
| ab-k-e048-strips-2400 | 1e5423893788 (#0) | cols | True | region 0: the measured device pitch (17.149 px) departs from the declared cell pitch (8... | 0: 17.149, 1: 17.163, 2: 16.297, 3: 15.310, 4: 18.059, 5: 15.763, 6: 19.595, 7: 17.851, 8: 17.048, 9: 15.481, 10: 17.403, 11: 18.542, 12: 15.927, 14: 15.846, 15: 18.944, 16: 17.629, 17: 18.231, 18: 17.579, 19: 16.285, 20: 18.741, 21: 15.697, 22: 16.917, 23: 14.207, 24: 8.048, 25: 17.557, 26: 15.702, 27: 18.166, 28: 17.005, 29: 17.722, 30: 19.766, 31: 14.065, 32: 8.031, 33: 18.577, 34: 17.535, 35: 18.102, 36: 16.976, 37: 20.090, 38: 16.606, 41: 16.768, 42: 18.341, 44: 16.168, 45: 17.681, 46: 18.115, 47: 15.968, 48: 18.922, 49: 18.941, 50: 16.401, 53: 17.577, 54: 18.139, 55: 8.033, 56: 15.957, 57: 16.285, 58: 17.493, 60: 17.127, 61: 18.429, 62: 19.372, 63: 17.040, 65: 17.345, 66: 15.288, 67: 19.854, 68: 17.007, 69: 14.233, 70: 12.674, 71: 14.000, 72: 17.205, 73: 17.523, 74: 16.256, 75: 14.744, 76: 8.335, 77: 17.846, 78: 14.104, 79: 19.243 | 36 | line/+0 28, line_with_joint/+0 8 | 53 | joint/+0 53 | yes |  |
| ab-k-e048-strips-2400 | c1fd98a63edd (#1) | rows | True | region 1: the measured device pitch (18.271 px) departs from the declared cell pitch (8... | 0: 7.958, 1: 18.271, 3: 17.082, 4: 7.974, 5: 8.107, 6: 8.004, 7: 8.016, 8: 15.421, 9: 15.702, 10: 15.632, 11: 7.967, 12: 8.045, 13: 8.057, 14: 8.091, 15: 8.043, 16: 8.023, 17: 8.019, 18: 15.427, 19: 8.026, 20: 14.168, 21: 8.115, 23: 8.026, 24: 8.001, 25: 8.034, 26: 15.366, 27: 8.060, 28: 8.048, 29: 8.055, 31: 15.254, 33: 8.025, 34: 19.555, 35: 8.034, 36: 13.540, 37: 8.009, 39: 16.033, 40: 14.510, 41: 8.092, 43: 17.871, 44: 7.989, 46: 16.767, 47: 17.003, 48: 12.768, 49: 8.020, 50: 8.039, 51: 15.990, 52: 15.110, 53: 8.113, 54: 8.170, 55: 17.220, 56: 8.024, 57: 15.098, 58: 8.053, 59: 14.139, 60: 7.981, 61: 8.030, 63: 15.201, 64: 16.151, 65: 16.096, 67: 8.080, 68: 7.974, 69: 15.350, 70: 15.566, 72: 8.039, 73: 18.906, 75: 15.508, 78: 14.442, 79: 8.000, 80: 18.696, 82: 8.036, 83: 20.105 | 139 | line/+0 97, line_with_joint/+0 42 | 187 | joint/+0 64, joint/+1 123 | yes | 101.42 |
| ab-k-e048-strips-2400 | c1fd98a63edd (#1) | cols | True | region 1: the measured device pitch (18.500 px) departs from the declared cell pitch (8... | 0: 8.027, 1: 18.500, 2: 15.258, 3: 17.151, 4: 8.034, 5: 8.067, 6: 8.024, 7: 8.027, 8: 18.722, 9: 16.458, 10: 16.711, 11: 8.032, 12: 8.036, 13: 8.029, 14: 8.073, 15: 8.043, 16: 8.047, 17: 8.031, 18: 17.458, 19: 8.088, 20: 8.028, 21: 8.096, 22: 15.614, 23: 8.035, 24: 8.038, 25: 8.040, 26: 8.039, 27: 8.082, 28: 8.032, 29: 8.001, 30: 8.041, 31: 18.366, 32: 8.025, 33: 8.037, 34: 8.060, 35: 8.074, 36: 8.039, 37: 8.058, 38: 8.035, 39: 8.032, 40: 15.158, 41: 8.058, 42: 15.136, 43: 8.039, 44: 8.033, 45: 8.047, 46: 8.038, 47: 8.050, 48: 15.525, 49: 8.028, 50: 8.034, 52: 8.048, 53: 8.068, 54: 8.033, 55: 8.035, 56: 8.029, 57: 15.965, 58: 8.027, 59: 17.252, 60: 8.029, 61: 15.380, 62: 8.025, 63: 8.076, 64: 8.040, 66: 8.088, 67: 8.029, 68: 8.032, 69: 8.077, 70: 8.035, 72: 8.069, 73: 17.615, 75: 8.030, 76: 8.034, 78: 15.133, 79: 8.035, 80: 22.136, 81: 19.187, 82: 8.017, 83: 14.483 | 481 | line/+0 351, line_with_joint/+0 130 | 728 | joint/+0 708, joint/+1 20 | yes |  |
| ab-cmy-e048-cuts-600 | ec43bc939aac (#0) | rows | False | region 0: no lattice line: the plain line stands 4.8 times over its spectrum's median i... | - | 0 | none | 0 | none | yes | 2.23 |
| ab-cmy-e048-cuts-600 | ec43bc939aac (#0) | cols | False | region 0: no lattice line: the plain line stands 4.7 times over its spectrum's median i... | - | 0 | none | 0 | none | yes |  |
| ab-cmy-e048-cuts-2400 | b70d3227f58f (#0) | rows | True | region 8: the measured device pitch (12.719 px) departs from the declared cell pitch (8... | 0: 8.034, 1: 8.007, 2: 8.043, 3: 8.028, 4: 8.034, 5: 8.027, 6: 8.032, 7: 8.030, 8: 12.719, 9: 14.084, 10: 13.895, 11: 17.050, 12: 18.472, 13: 18.900, 14: 18.777, 15: 8.048, 16: 15.885, 17: 15.849, 18: 8.062, 19: 8.085, 21: 16.781, 22: 7.998, 23: 17.148, 24: 8.099, 25: 18.619, 26: 13.478, 27: 13.439, 30: 8.077, 31: 15.995, 32: 18.363, 33: 16.079, 34: 8.052, 35: 16.311, 36: 15.190, 38: 15.969, 40: 8.020, 43: 18.688, 44: 14.883, 46: 15.372, 47: 15.559, 49: 12.551, 50: 11.731, 51: 7.989, 52: 8.027, 55: 15.794, 56: 14.176, 57: 15.538, 58: 20.587, 59: 17.763, 61: 8.085, 63: 14.699, 64: 14.593, 65: 18.570, 68: 13.634, 69: 12.644, 70: 19.295, 71: 8.083, 73: 15.862, 74: 16.871, 75: 14.616, 77: 17.310, 79: 14.282, 80: 17.731, 81: 8.004, 83: 8.106, 84: 7.995, 85: 16.555, 87: 12.694, 88: 14.079, 89: 13.387, 90: 13.172, 93: 13.732, 96: 17.243, 97: 17.978, 99: 15.383, 100: 16.572, 101: 20.196, 102: 12.581, 103: 14.591, 104: 10.242, 105: 15.293, 106: 15.583, 107: 12.447, 108: 18.052, 109: 15.686, 110: 11.037, 111: 16.438, 112: 12.362, 115: 17.205, 116: 12.134, 117: 13.329, 118: 11.765, 119: 16.967, 120: 14.653, 121: 18.380, 122: 13.610, 123: 10.772, 124: 15.336, 126: 15.514, 127: 14.243, 129: 19.415, 130: 10.780, 131: 18.727 | 424 | line/+0 266, line_with_joint/+0 158 | 446 | joint/+0 422, joint/+1 24 | yes | 189.4 |
| ab-cmy-e048-cuts-2400 | b70d3227f58f (#0) | cols | True | region 8: the measured device pitch (13.338 px) departs from the declared cell pitch (8... | 0: 7.998, 1: 8.006, 2: 8.036, 3: 8.011, 4: 7.999, 5: 8.010, 6: 7.993, 7: 7.996, 8: 13.338, 9: 17.297, 12: 16.779, 13: 15.018, 14: 16.822, 15: 8.070, 18: 16.803, 19: 16.018, 20: 17.093, 21: 14.555, 22: 8.051, 23: 14.017, 24: 16.307, 25: 19.099, 32: 8.039, 33: 15.686, 34: 14.977, 35: 17.556, 36: 15.598, 37: 14.765, 38: 15.375, 39: 16.317, 40: 8.037, 42: 13.336, 43: 17.136, 44: 18.019, 45: 8.081, 46: 13.131, 48: 14.151, 49: 16.562, 50: 15.637, 51: 8.048, 52: 8.051, 53: 13.816, 56: 15.900, 57: 15.648, 58: 16.989, 59: 18.654, 60: 17.199, 61: 16.176, 62: 13.101, 63: 13.383, 64: 13.532, 65: 12.840, 66: 18.558, 67: 14.591, 68: 14.036, 69: 13.589, 72: 11.554, 74: 12.286, 75: 20.611, 77: 16.670, 78: 21.058, 79: 8.046, 80: 18.167, 82: 15.151, 83: 8.032, 84: 12.977, 85: 13.447, 86: 15.477, 87: 8.033, 88: 15.915, 90: 11.551, 91: 18.917, 92: 10.543, 94: 13.904, 96: 15.916, 97: 14.206, 98: 14.510, 99: 12.124, 100: 14.655, 101: 13.879, 102: 12.304, 103: 15.666, 104: 13.564, 107: 14.406, 108: 17.853, 109: 15.770, 110: 17.990, 111: 12.333, 114: 15.187, 117: 12.899, 118: 11.310, 119: 8.802, 120: 13.373, 122: 18.207, 123: 13.958, 124: 20.089, 128: 19.252, 129: 14.603, 131: 16.529 | 64 | line/+0 52, line_with_joint/+0 12 | 90 | joint/+0 64, joint/+1 26 | yes |  |
| e049-1200-p3-twin | cf5a5fa465eb (#0) | rows | True | region 1: the capture (112 x 352 px across x along) is smaller than a pass-1 band (256 ... | 0: 4.007 | 2 | line/+0 1, line_with_joint/+0 1 | 2 | joint/+0 1, joint/+1 1 | yes | 77.97 |
| e049-1200-p3-twin | cf5a5fa465eb (#0) | cols | True | region 1: the capture (352 x 112 px across x along) is smaller than a pass-1 band (256 ... | 0: 4.020 | 22 | line/+0 19, line_with_joint/+0 3 | 7 | joint/+0 2, joint/+1 4, joint/-1 1 | yes |  |
| e049-1200-p7-twin | not decoded (dry run only, D1) | | | | | | | | | | |
| e049-1200-p3 | not decoded (dry run only, D1) | | | | | | | | | | |
| e049-1200-p7 | not decoded (dry run only, D1) | | | | | | | | | | |
| e049-2400-p7-twin | not decoded (dry run only, D1) | | | | | | | | | | |
| e049-2400-p7 | not decoded (dry run only, D1) | | | | | | | | | | |
| e042-sheet-i | not decoded (dry run only, D1) | | | | | | | | | | |
| e046-three-width | not decoded (dry run only, D1) | | | | | | | | | | |
| e044-sheet-a | not decoded (dry run only, D1) | | | | | | | | | | |
| e044-sheet-b | not decoded (dry run only, D1) | | | | | | | | | | |

### T2. Certificates against each control, at equal placements and at equal cpu

Certificates by stream (C / M / Y, hi / lo, or the one K stream), every certified TileOutcome as the precedent counts them; cpu is the cumulative JobDone cpu in event order. At equal cpu each control is read at this run's end cpu.

#### ab-k-stage4-540

This run: VERIFIED 201817 bytes sha256 acc3edcb584310e5b56a1f67142e1670c1d63b75bb3a6179b7e9a334c7d1e341; 171 placements; cpu 103.9 s; workers 8; unique certificates 769, repeats 0.

| placements | this run | VERIFIED at 770, 77.9 cpu-s (the stage-4 driver's run; --snapshot-every 5) (release-1-69-g0ebccb4c, 8 w, machine 1) |
|---|---|---|
| 100 | 556, 67 s | 585, 67 s |
| the end (placements) | 769, 104 s (171) | 770, 78 s (133) |
| at this run's end cpu, 104 s | 769 | 770 (its end, 78) |

#### ab-k-stage4-600

This run: VERIFIED 201817 bytes sha256 acc3edcb584310e5b56a1f67142e1670c1d63b75bb3a6179b7e9a334c7d1e341; 177 placements; cpu 174.7 s; workers 8; unique certificates 770, repeats 0.

| placements | this run | VERIFIED at 768, 129.6 cpu-s (the ab lane's scale fix, exact level scale) (f9c87511, 8 w, machine 1) |
|---|---|---|
| 100 | 527, 110 s | 550, 91 s |
| the end (placements) | 770, 175 s (177) | 768, 130 s (177) |
| at this run's end cpu, 175 s | 770 | 768 (its end, 130) |

#### ab-k-e048-strips-2400

This run: NOT RECOVERED — status open, 105 certificates; 766 placements; cpu 1,830.0 s; workers 8; unique certificates 105, repeats 4.

| placements | this run | M4 (b3077a34 (tree file 'release-1'), 8 w, machine 1) |
|---|---|---|
| 100 | 30, 599 s | 53, 113 s |
| 200 | 57, 703 s | 75, 291 s |
| 300 | 75, 801 s | 115, 486 s |
| 453 | 95, 1,059 s | 159, 585 s |
| 600 | 103, 1,322 s | 197, 719 s |
| the end (placements) | 109, 1,830 s (766) | 242, 847 s (748) |
| at this run's end cpu, 1,830 s | 109 | 242 (its end, 847) |

#### ab-cmy-e048-cuts-600

This run: VERIFIED 96300 bytes sha256 2fa329b24e1c71be137d4f373e2c1b486ea1d08c4e3001393e2bd68f318409a7; 73 placements; cpu 898.4 s; workers 8; unique certificates 796, repeats 1.

| placements | this run | D0 (release-1-2-gdf9e3f60, 8 w, machine 1) |
|---|---|---|
| the end (placements) | 399 / 398 (797), 898 s (73) | 399 / 402 (801), 1,104 s (73) |
| at this run's end cpu, 898 s | 399 / 398 (797) | 398 / 402 (800) at 73 placed |

#### ab-cmy-e048-cuts-2400

This run: NOT RECOVERED — status open, 62 certificates; 407 placements; cpu 2,140.8 s; workers 8; unique certificates 62, repeats 4.

| placements | this run | D3 (release-1-2-gdf9e3f60, 8 w, machine 1) |
|---|---|---|
| 100 | 10 / 7 (17), 556 s | 29 / 26 (55), 251 s |
| 200 | 15 / 11 (26), 745 s | 65 / 60 (125), 409 s |
| 300 | 25 / 23 (48), 1,069 s | 99 / 86 (185), 529 s |
| the end (placements) | 34 / 32 (66), 2,141 s (407) | 232 / 220 (452), 1,304 s (451) |
| at this run's end cpu, 2,141 s | 34 / 32 (66) | 232 / 220 (452) (its end, 1,304) |

#### e049-1200-p3-twin

This run: NOT RECOVERED — status open, 1475 certificates; 405 placements; cpu 2,098.5 s; workers 8; unique certificates 1475, repeats 0.

| placements | this run |
|---|---|
| 100 | 16 / 0 / 15 (31), 141 s |
| 200 | 16 / 0 / 15 (31), 153 s |
| 300 | 633 / 92 / 499 (1,224), 1,216 s |
| the end (placements) | 736 / 115 / 624 (1,475), 2,098 s (405) |
| at this run's end cpu, 2,098 s | 736 / 115 / 624 (1,475) |

### T2a. The end of each decoded run against its controls

Unique certificates are the distinct certified (page, tile, stream) keys, equal to RunDone's `certified` on 18 of the 18 records here with events; certified outcomes count every certified TileOutcome, repeats included (T2's count). The ratios are this run over the control.

| sheet | control | status: this run / control | unique certificates: this run / control (ratio) | certified outcomes: this run / control (ratio) | placements: this run / control | cpu s: this run / control |
|---|---|---|---|---|---|---|
| ab-k-stage4-540 | release/run.16973 | verified / verified | 769 / 770 (1.00) | 769 / 770 (1.00) | 171 / 133 | 104 / 78 |
| ab-k-stage4-600 | k-stage4-100pct-600/run.8712 | verified / verified | 770 / 768 (1.00) | 770 / 768 (1.00) | 177 / 177 | 175 / 130 |
| ab-k-e048-strips-2400 | M4/rundir.34839 | open / verified | 105 / 219 (0.48) | 109 / 242 (0.45) | 766 / 748 | 1,830 / 847 |
| ab-cmy-e048-cuts-600 | D0/rundir.38437 | verified / verified | 796 / 796 (1.00) | 797 / 801 (1.00) | 73 / 73 | 898 / 1,104 |
| ab-cmy-e048-cuts-2400 | D3/rundir.41048 | open / open | 62 / 352 (0.18) | 66 / 452 (0.15) | 407 / 451 | 2,141 / 1,304 |
| e049-1200-p3-twin | none | open | 1475 | 1475 | 405 | 2,098 |

### T3. Cpu by plugin and the steps job's share

| sheet | cpu s | steps cpu s (share) | steps jobs | place | refine / refine.color | colour | tiles.* | other |
|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | 104 | 7.1 (6.8 %) | 1 | 14 (13.8 %) | 0 (0.0 %) | 0 (0.0 %) | 46 (44.0 %) | 37 (35.3 %) |
| ab-k-stage4-600 | 175 | 17.4 (10.0 %) | 1 | 22 (12.5 %) | 0 (0.0 %) | 0 (0.0 %) | 70 (39.8 %) | 66 (37.8 %) |
| ab-k-e048-strips-2400 | 1,830 | 182.6 (10.0 %) | 2 | 1,028 (56.2 %) | 124 (6.8 %) | 0 (0.0 %) | 418 (22.9 %) | 77 (4.2 %) |
| ab-cmy-e048-cuts-600 | 898 | 2.2 (0.2 %) | 1 | 14 (1.5 %) | 106 (11.8 %) | 50 (5.5 %) | 634 (70.6 %) | 94 (10.4 %) |
| ab-cmy-e048-cuts-2400 | 2,141 | 189.4 (8.8 %) | 1 | 673 (31.5 %) | 81 (3.8 %) | 67 (3.1 %) | 1,078 (50.3 %) | 52 (2.4 %) |
| e049-1200-p3-twin | 2,098 | 78.0 (3.7 %) | 1 | 90 (4.3 %) | 0 (0.0 %) | 102 (4.9 %) | 1,823 (86.9 %) | 5 (0.2 %) |
| e049-1200-p7-twin | not decoded (dry run only, D4) | | | | | | | |
| e049-1200-p3 | not decoded (dry run only, D4) | | | | | | | |
| e049-1200-p7 | not decoded (dry run only, D4) | | | | | | | |
| e049-2400-p7-twin | not decoded (dry run only, D4) | | | | | | | |
| e049-2400-p7 | not decoded (dry run only, D4) | | | | | | | |
| e042-sheet-i | not decoded (dry run only, D4) | | | | | | | |
| e046-three-width | not decoded (dry run only, D4) | | | | | | | |
| e044-sheet-a | not decoded (dry run only, D4) | | | | | | | |
| e044-sheet-b | not decoded (dry run only, D4) | | | | | | | |

### Dry run

From `dryrun.py` over `scratch/steps-sheets/dry/` (`tables_dry.py`); no decode.

Capture c1fd98a63edd of ab-k-e048-strips-2400: its folder here holds the gated row's output (event.json carries the gate's schedule verdicts; written 2026-11-23T13:14:24Z), so its rows below are read from the before decode's events (`scratch/steps-sheets/runs/ab-k-e048-strips-2400-5bab6779.69899/events.jsonl`: StepsMeasured, SurveyDone, CaptureOpen), and the cells marked † from this table as committed at 15746db3 (`git show 15746db3:measure/steps_sheets/tables.md`); its dry process's wall and peak RSS (D1, D4) from the before dry run's end line in `scratch/steps-sheets/dry/logs/dry.log` (2026-11-23T11:29:27Z). Upstream of the gate the folder agrees with the decode: the survey's regions equal, the regions' device pitches equal on both axes.

#### D0 the dry event against the decode's (same tree, same captures)

| entry | capture | journal form | fact polylines, joints | rows lines / joints (dry = decode) | cols lines / joints |
|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | equal | equal | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| ab-k-stage4-600 | ad4b736be95d | equal | equal | 0 / 1 (0 / 1) | 12 / 2 (12 / 2) |
| ab-k-e048-strips-2400 | 1e5423893788 | equal | equal | 36 / 122 (36 / 122) | 36 / 53 (36 / 53) |
| ab-k-e048-strips-2400 | c1fd98a63edd | equal | equal | 139 / 187 (139 / 187) | 481 / 728 (481 / 728) |
| ab-cmy-e048-cuts-600 | ec43bc939aac | equal | equal | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | equal | equal | 424 / 446 (424 / 446) | 64 / 90 (64 / 90) |
| e049-1200-p3-twin | cf5a5fa465eb | equal | equal | 2 / 2 (2 / 2) | 22 / 7 (22 / 7) |

#### D1 per capture

Lines: total (line / line_with_joint), then signed (loss + gain) / unsigned. Joints: the capture's merged list. Pitch: the detector's device pitch over the regions that read one, px; held: regions whose measured axis the declared-pitch check refused (of regions). Measured: regions measured after the check / regions.

| entry | capture | dpi | k | declared px | regions | area mm² (max / median / min) | axis | measured | lines (l / lj) | signed (+ / −) / unsigned | joints | pitch range px | held | refusals by reason | wall s | RSS GiB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | 540 | 3 | 2.700 | 4 | 55970 / 16 / 10.5 | rows | no 0/4 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | – | 0 | smaller than a pass-1 band 3; k-th power phase not held 1 | 10 | 0.58 |
| | | | | | | | cols | no 0/4 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | – | 0 | smaller than a pass-1 band 3; k-th power phase not held 1 | | |
| ab-k-stage4-600 | ad4b736be95d | 600 | 3 | 3.000 | 3 | 55752 / 19 / 18.9 | rows | yes 1/3 | 0 (0 / 0) | 0 (0 / 0) / 0 | 1 | 3.005–3.005 | 0 | smaller than a pass-1 band 2 | 21 | 0.57 |
| | | | | | | | cols | yes 1/3 | 12 (11 / 1) | 10 (10 / 0) / 2 | 2 | 3.011–3.011 | 0 | smaller than a pass-1 band 2 | | |
| ab-k-e048-strips-2400 | 1e5423893788 | 2400 | 2 | 8.000 | 82 | 209 / 78 / 15.1 | rows | yes 7/82 | 36 (22 / 14) | 0 (0 / 0) / 36 | 122 | 7.971–19.313 | 60 | off the declared pitch 60; k-th power phase not held 15 | 126 | 1.24 |
| | | | | | | | cols | yes 4/82 | 36 (28 / 8) | 0 (0 / 0) / 36 | 53 | 8.031–20.090 | 68 | off the declared pitch 68; k-th power phase not held 9; no lattice line 1 | | |
| ab-k-e048-strips-2400 | c1fd98a63edd | 2400 | 2 | 8.000† | 84 | 223 / 78 / 15.4† | rows | yes 38/84 | 139 (97 / 42) | 0 (0 / 0) / 139 | 187 | 7.958–20.105 | 32 | off the declared pitch 32; k-th power phase not held 12; smaller than a pass-1 band 2 | 126 | 1.24 |
| | | | | | | | cols | yes 59/84 | 481 (351 / 130) | 0 (0 / 0) / 481 | 728 | 8.001–22.136 | 20 | off the declared pitch 20; k-th power phase not held 3; smaller than a pass-1 band 2 | | |
| ab-cmy-e048-cuts-600 | ec43bc939aac | 600 | 2 | 2.000 | 1 | 11809 / 11809 / 11808.8 | rows | no 0/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | – | 0 | no lattice line 1 | 5 | 0.53 |
| | | | | | | | cols | no 0/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | – | 0 | no lattice line 1 | | |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | 2400 | 2 | 8.000 | 132 | 743 / 29 / 10.7 | rows | yes 23/132 | 424 (266 / 158) | 0 (0 / 0) / 424 | 446 | 7.989–20.587 | 80 | off the declared pitch 80; k-th power phase not held 29 | 261 | 2.55 |
| | | | | | | | cols | yes 19/132 | 64 (52 / 12) | 0 (0 / 0) / 64 | 90 | 7.993–21.058 | 80 | off the declared pitch 80; k-th power phase not held 32; no lattice line 1 | | |
| e049-1200-p3-twin | cf5a5fa465eb | 1200 | 2 | 4.000 | 3 | 55547 / 13 / 13.3 | rows | yes 1/3 | 2 (1 / 1) | 0 (0 / 0) / 2 | 2 | 4.007–4.007 | 0 | smaller than a pass-1 band 2 | 93 | 1.13 |
| | | | | | | | cols | yes 1/3 | 22 (19 / 3) | 0 (0 / 0) / 22 | 7 | 4.020–4.020 | 0 | smaller than a pass-1 band 2 | | |
| e049-1200-p7-twin | 254b40f3b510 | 1200 | 2 | 4.000 | 4 | 55382 / 13 / 12.0 | rows | yes 1/4 | 1 (1 / 0) | 0 (0 / 0) / 1 | 1 | 4.005–4.005 | 0 | smaller than a pass-1 band 3 | 84 | 1.12 |
| | | | | | | | cols | yes 1/4 | 13 (7 / 6) | 0 (0 / 0) / 13 | 7 | 4.008–4.008 | 0 | smaller than a pass-1 band 3 | | |
| e049-1200-p3 | e21fa9530f57 | 1200 | 2 | 4.000 | 3 | 53106 / 20 / 13.9 | rows | yes 1/3 | 141 (140 / 1) | 141 (141 / 0) / 0 | 2 | 4.007–4.007 | 0 | smaller than a pass-1 band 2 | 215 | 1.02 |
| | | | | | | | cols | yes 1/3 | 112 (105 / 7) | 112 (112 / 0) / 0 | 21 | 4.022–4.022 | 0 | smaller than a pass-1 band 2 | | |
| e049-1200-p7 | b902c3bb2b27 | 1200 | 2 | 4.000 | 7 | 52877 / 13 / 9.6 | rows | yes 1/7 | 140 (140 / 0) | 140 (140 / 0) / 0 | 1 | 4.005–4.005 | 0 | smaller than a pass-1 band 6 | 196 | 1.01 |
| | | | | | | | cols | yes 1/7 | 103 (101 / 2) | 103 (103 / 0) / 0 | 12 | 4.012–4.012 | 0 | smaller than a pass-1 band 6 | | |
| e049-2400-p7-twin | 9033edaa9156 | 2400 | 2 | 8.000 | 4 | 55368 / 13 / 12.2 | rows | yes 1/4 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 8.009–8.009 | 0 | smaller than a pass-1 band 3 | 184 | 2.42 |
| | | | | | | | cols | yes 1/4 | 3 (3 / 0) | 0 (0 / 0) / 3 | 0 | 8.022–8.022 | 0 | smaller than a pass-1 band 3 | | |
| e049-2400-p7 | 4c0d2a128a15 | 2400 | 2 | 8.000 | 8 | 52868 / 14 / 9.7 | rows | yes 1/8 | 143 (143 / 0) | 143 (143 / 0) / 0 | 0 | 8.008–8.008 | 0 | smaller than a pass-1 band 7 | 296 | 2.31 |
| | | | | | | | cols | yes 1/8 | 100 (99 / 1) | 100 (100 / 0) / 0 | 9 | 8.021–8.021 | 0 | smaller than a pass-1 band 7 | | |
| e042-sheet-i | 1c09caf9b3b4 | 2400 | 2 | 8.000 | 1 | 57639 / 57639 / 57639.0 | rows | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 8.011–8.011 | 0 | – | 197 | 2.31 |
| | | | | | | | cols | yes 1/1 | 15 (15 / 0) | 15 (15 / 0) / 0 | 7 | 8.022–8.022 | 0 | – | | |
| e042-sheet-i | cebf7b50ed93 | 2400 | 2 | 8.000 | 1 | 57651 / 57651 / 57650.6 | rows | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 8.010–8.010 | 0 | – | 197 | 2.42 |
| | | | | | | | cols | yes 1/1 | 12 (12 / 0) | 2 (2 / 0) / 10 | 11 | 8.024–8.024 | 0 | – | | |
| e042-sheet-i | 41e1515ec46e | 2400 | 2 | 8.000 | 1 | 57659 / 57659 / 57658.7 | rows | yes 1/1 | 1 (1 / 0) | 0 (0 / 0) / 1 | 0 | 8.008–8.008 | 0 | – | 196 | 2.33 |
| | | | | | | | cols | yes 1/1 | 5 (5 / 0) | 0 (0 / 0) / 5 | 11 | 8.020–8.020 | 0 | – | | |
| e042-sheet-i | d8df72ba7b75 | 2400 | 2 | 8.000 | 1 | 57275 / 57275 / 57275.4 | rows | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 8.004–8.004 | 0 | – | 220 | 2.44 |
| | | | | | | | cols | yes 1/1 | 1 (1 / 0) | 0 (0 / 0) / 1 | 11 | 8.026–8.026 | 0 | – | | |
| e046-three-width | 62d7dd052cbe | 2400 | 2 | 8.000 | 1 | 57708 / 57708 / 57707.9 | rows | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 8.014–8.014 | 0 | – | 195 | 2.31 |
| | | | | | | | cols | yes 1/1 | 6 (6 / 0) | 0 (0 / 0) / 6 | 6 | 8.028–8.028 | 0 | – | | |
| e046-three-width | da9d42c24f33 | 2400 | 2 | 8.000 | 1 | 57799 / 57799 / 57798.5 | rows | yes 1/1 | 1 (1 / 0) | 0 (0 / 0) / 1 | 0 | 8.015–8.015 | 0 | – | 190 | 2.38 |
| | | | | | | | cols | yes 1/1 | 9 (9 / 0) | 9 (9 / 0) / 0 | 3 | 8.043–8.043 | 0 | – | | |
| e044-sheet-a | 2fd8430b3798 | 2400 | 2 | 8.000 | 1 | 57694 / 57694 / 57693.5 | rows | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 8.030–8.030 | 0 | – | 198 | 2.43 |
| | | | | | | | cols | yes 1/1 | 11 (11 / 0) | 0 (0 / 0) / 11 | 0 | 8.026–8.026 | 0 | – | | |
| e044-sheet-b | aeeca25cfab0 | 2400 | 3 | 12.000 | 1 | 55626 / 55626 / 55625.8 | rows | yes 1/1 | 1 (0 / 1) | 1 (0 / 1) / 0 | 1 | 12.023–12.023 | 0 | – | 175 | 2.55 |
| | | | | | | | cols | yes 1/1 | 7 (7 / 0) | 7 (7 / 0) / 0 | 2 | 12.039–12.039 | 0 | – | | |
| e044-sheet-b | 5dd6ff30b2bf | 2400 | 3 | 12.000 | 1 | 55635 / 55635 / 55635.0 | rows | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 0 | 12.011–12.011 | 0 | – | 176 | 2.56 |
| | | | | | | | cols | yes 1/1 | 0 (0 / 0) | 0 (0 / 0) / 0 | 11 | 12.037–12.037 | 0 | – | | |

#### D2 the joints across regions (captures with more than one region)

A merged joint is the readings within one device cell of each other (the row's own merge); columns: how many distinct regions read it. Regions measured: on that axis after the check.

| entry | capture | regions | axis | regions measured | joints | read by 1 region | by 2 | by 3 or more | most regions on one joint |
|---|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | 4 | rows | 0 | 0 | 0 | 0 | 0 | – |
| | | | cols | 0 | 0 | 0 | 0 | 0 | – |
| ab-k-stage4-600 | ad4b736be95d | 3 | rows | 1 | 1 | 1 | 0 | 0 | 1 |
| | | | cols | 1 | 2 | 2 | 0 | 0 | 1 |
| ab-k-e048-strips-2400 | 1e5423893788 | 82 | rows | 7 | 122 | 118 | 4 | 0 | 2 |
| | | | cols | 4 | 53 | 52 | 1 | 0 | 2 |
| ab-k-e048-strips-2400 | c1fd98a63edd | 84 | rows | 38 | 187 | 181† | 6† | 0† | 2† |
| | | | cols | 59 | 728 | 440† | 189† | 99† | 7† |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | 132 | rows | 23 | 446 | 352 | 84 | 10 | 3 |
| | | | cols | 19 | 90 | 90 | 0 | 0 | 1 |
| e049-1200-p3-twin | cf5a5fa465eb | 3 | rows | 1 | 2 | 2 | 0 | 0 | 1 |
| | | | cols | 1 | 7 | 7 | 0 | 0 | 1 |
| e049-1200-p7-twin | 254b40f3b510 | 4 | rows | 1 | 1 | 1 | 0 | 0 | 1 |
| | | | cols | 1 | 7 | 7 | 0 | 0 | 1 |
| e049-1200-p3 | e21fa9530f57 | 3 | rows | 1 | 2 | 2 | 0 | 0 | 1 |
| | | | cols | 1 | 21 | 21 | 0 | 0 | 1 |
| e049-1200-p7 | b902c3bb2b27 | 7 | rows | 1 | 1 | 1 | 0 | 0 | 1 |
| | | | cols | 1 | 12 | 12 | 0 | 0 | 1 |
| e049-2400-p7-twin | 9033edaa9156 | 4 | rows | 1 | 0 | 0 | 0 | 0 | – |
| | | | cols | 1 | 0 | 0 | 0 | 0 | – |
| e049-2400-p7 | 4c0d2a128a15 | 8 | rows | 1 | 0 | 0 | 0 | 0 | – |
| | | | cols | 1 | 9 | 9 | 0 | 0 | 1 |

#### D3 the e049 pages: the healthy twin against the stepped page

Per axis: lines, signed (loss / gain) and unsigned, joints. Every line and joint on a twin is false by construction of the material.

| page | axis | twin lines | twin signed (+ / −) / unsigned | twin joints | stepped lines | stepped signed (+ / −) / unsigned | stepped joints |
|---|---|---|---|---|---|---|---|
| e049-1200-p3 | rows | 2 | 0 (0 / 0) / 2 | 2 | 141 | 141 (141 / 0) / 0 | 2 |
|  | cols | 22 | 0 (0 / 0) / 22 | 7 | 112 | 112 (112 / 0) / 0 | 21 |
| e049-1200-p7 | rows | 1 | 0 (0 / 0) / 1 | 1 | 140 | 140 (140 / 0) / 0 | 1 |
|  | cols | 13 | 0 (0 / 0) / 13 | 7 | 103 | 103 (103 / 0) / 0 | 12 |
| e049-2400-p7 | rows | 0 | 0 (0 / 0) / 0 | 0 | 143 | 143 (143 / 0) / 0 | 0 |
|  | cols | 3 | 0 (0 / 0) / 3 | 0 | 100 | 100 (100 / 0) / 0 | 9 |

#### D4 the cost per capture (the dry process, three captures at a time)

Cpu is the process's own per stage (`findings.json` cost); wall and peak RSS the process's. The steps job's cpu is the row's whole cost inside a decode (T3 has it beside the decode's total).

| entry | capture | dpi | native Mpx | regions | ingest cpu s | survey cpu s | steps job cpu s | wall s | cpu s | peak RSS GiB |
|---|---|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | 540 | 36 | 4 | 0.1 | 2.1 | 7.3 | 10 | 10 | 0.58 |
| ab-k-stage4-600 | ad4b736be95d | 600 | 36 | 3 | 0.1 | 2.3 | 18.4 | 21 | 21 | 0.57 |
| ab-k-e048-strips-2400 | 1e5423893788 | 2400 | 573 | 82 | 0.5 | 42.1 | 82.0 | 126 | 125 | 1.24 |
| ab-k-e048-strips-2400 | c1fd98a63edd | 2400 | 573 | 84 | 0.5† | 22.3† | 102.0† | 126 | 125† | 1.24 |
| ab-cmy-e048-cuts-600 | ec43bc939aac | 600 | 36 | 1 | 0.1 | 2.1 | 2.5 | 5 | 5 | 0.53 |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | 2400 | 573 | 132 | 2.1 | 40.6 | 214.6 | 261 | 258 | 2.55 |
| e049-1200-p3-twin | cf5a5fa465eb | 1200 | 149 | 3 | 0.6 | 5.4 | 84.3 | 93 | 90 | 1.13 |
| e049-1200-p7-twin | 254b40f3b510 | 1200 | 149 | 4 | 0.6 | 5.4 | 76.8 | 84 | 83 | 1.12 |
| e049-1200-p3 | e21fa9530f57 | 1200 | 143 | 3 | 0.5 | 5.2 | 207.0 | 215 | 213 | 1.02 |
| e049-1200-p7 | b902c3bb2b27 | 1200 | 143 | 7 | 0.5 | 5.5 | 188.5 | 196 | 195 | 1.01 |
| e049-2400-p7-twin | 9033edaa9156 | 2400 | 597 | 4 | 2.7 | 11.8 | 166.1 | 184 | 181 | 2.42 |
| e049-2400-p7 | 4c0d2a128a15 | 2400 | 573 | 8 | 2.6 | 12.0 | 277.9 | 296 | 293 | 2.31 |
| e042-sheet-i | 1c09caf9b3b4 | 2400 | 573 | 1 | 2.4 | 12.3 | 179.2 | 197 | 194 | 2.31 |
| e042-sheet-i | cebf7b50ed93 | 2400 | 573 | 1 | 2.5 | 12.9 | 178.7 | 197 | 194 | 2.42 |
| e042-sheet-i | 41e1515ec46e | 2400 | 573 | 1 | 2.3 | 12.1 | 178.1 | 196 | 193 | 2.33 |
| e042-sheet-i | d8df72ba7b75 | 2400 | 573 | 1 | 2.3 | 12.8 | 201.9 | 220 | 217 | 2.44 |
| e046-three-width | 62d7dd052cbe | 2400 | 573 | 1 | 2.5 | 12.3 | 178.1 | 195 | 193 | 2.31 |
| e046-three-width | da9d42c24f33 | 2400 | 573 | 1 | 2.5 | 12.9 | 172.4 | 190 | 188 | 2.38 |
| e044-sheet-a | 2fd8430b3798 | 2400 | 573 | 1 | 2.5 | 13.1 | 178.8 | 198 | 194 | 2.43 |
| e044-sheet-b | aeeca25cfab0 | 2400 | 573 | 1 | 2.6 | 12.0 | 157.8 | 175 | 173 | 2.55 |
| e044-sheet-b | 5dd6ff30b2bf | 2400 | 573 | 1 | 2.5 | 11.8 | 159.0 | 176 | 173 | 2.56 |

| dpi | captures | steps job cpu s: median (min – max) |
|---|---|---|
| 540 | 1 | 7 (7 – 7) |
| 600 | 2 | 10 (2 – 18) |
| 1200 | 4 | 136 (77 – 207) |
| 2400 | 14 | 178 (82 – 278) |

### Pass-1 probe

The orchestrator's probe of pass 1 alone per survey region (`scratch/steps-sheets/pass1/`, `pass1_table.py`); no decode, no detector run. Ratio = the plain line's pitch f0 over the device pitch, both pass 1's medians over its bands. Near: measured by the probe with the device pitch within 1/8 of the declared pitch. Crops equal: the probe cuts each region as shape_cells x step_px, the job as its extent; where they differ the probe's crop is not the job's region (the small regions, step_px 32, at four times the job's extent). Region 0 is the survey's first region, the whole page on the whole sheets.

#### P1 per capture

| entry | capture | dpi | declared px | region-axes | probe verdicts | crops equal (of regions) | near | ratio near (min / median / max) | region 0 rows: ratio, device px probe (job) | region 0 cols |
|---|---|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | 540 | 2.700 | not probed (the probe reads TIFF only; this capture is a PGM) | | | | | | |
| ab-k-stage4-600 | ad4b736be95d | 600 | 3.000 | not probed (the probe reads TIFF only; this capture is a PGM) | | | | | | |
| ab-k-e048-strips-2400 | 1e5423893788 | 2400 | 8.000 | 164 | contrast refused 1, departure refused 30, measured 133 | 27 of 82 | 3 | 0.9276 / 0.9997 / 0.9998 | 0.9437 (measured), 19.002 (16.045) | 1.0596 (departure refused), 17.019 (17.149) |
| ab-k-e048-strips-2400 | c1fd98a63edd | 2400 | 8.000 | 168 | departure refused 23, measured 141, smaller than a band 4 | 82 of 84 | 46 | 0.9892 / 0.9999 / 1.0029 | 1.0007 (measured), 7.958 (7.958) | 0.9971 (measured), 8.027 (8.027) |
| ab-cmy-e048-cuts-600 | ec43bc939aac | 600 | 2.000 | 2 | contrast refused 2 | 0 of 1 | 0 | – | 1.2625 (contrast refused), 14.337 (–) | 1.4056 (contrast refused), 11.390 (–) |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | 2400 | 8.000 | 264 | contrast refused 2, departure refused 70, measured 192 | 124 of 132 | 19 | 0.9472 / 0.9994 / 1.0007 | 0.9472 (measured), 8.462 (8.034) | 1.0552 (measured), 16.604 (7.998) |
| e049-1200-p3-twin | cf5a5fa465eb | 1200 | 4.000 | 6 | contrast refused 3, measured 3 | 1 of 3 | 3 | 0.9986 / 1.0000 / 1.0003 | 0.9986 (measured), 4.007 (4.007) | 1.0003 (measured), 4.020 (4.020) |
| e049-1200-p7-twin | 254b40f3b510 | 1200 | 4.000 | 8 | contrast refused 2, departure refused 1, measured 5 | 1 of 4 | 4 | 0.9981 / 1.0004 / 1.0009 | 0.9981 (measured), 4.005 (4.005) | 1.0009 (measured), 4.008 (4.008) |
| e049-1200-p3 | e21fa9530f57 | 1200 | 4.000 | 6 | contrast refused 3, measured 3 | 1 of 3 | 3 | 1.0197 / 1.0205 / 1.0332 | 1.0205 (measured), 4.007 (4.007) | 1.0197 (measured), 4.022 (4.022) |
| e049-1200-p7 | b902c3bb2b27 | 1200 | 4.000 | 14 | contrast refused 7, departure refused 1, measured 5, pitch out of range 1 | 1 of 7 | 3 | 1.0202 / 1.0204 / 1.0210 | 1.0202 (measured), 4.005 (4.005) | 1.0204 (measured), 4.012 (4.012) |
| e049-2400-p7-twin | 9033edaa9156 | 2400 | 8.000 | 8 | contrast refused 2, departure refused 1, measured 5 | 1 of 4 | 4 | 0.9985 / 1.0005 / 1.0013 | 0.9985 (measured), 8.009 (8.009) | 1.0005 (measured), 8.022 (8.022) |
| e049-2400-p7 | 4c0d2a128a15 | 2400 | 8.000 | 16 | contrast refused 7, departure refused 1, measured 8 | 1 of 8 | 4 | 1.0205 / 1.0206 / 1.0228 | 1.0205 (measured), 8.008 (8.008) | 1.0206 (measured), 8.021 (8.021) |
| e042-sheet-i | 1c09caf9b3b4 | 2400 | 8.000 | 2 | measured 2 | 1 of 1 | 2 | 0.9981 / 0.9982 / 0.9983 | 0.9981 (measured), 8.011 (8.011) | 0.9983 (measured), 8.022 (8.022) |
| e042-sheet-i | 41e1515ec46e | 2400 | 8.000 | 2 | measured 2 | 1 of 1 | 2 | 0.9984 / 0.9985 / 0.9985 | 0.9985 (measured), 8.008 (8.008) | 0.9984 (measured), 8.020 (8.020) |
| e042-sheet-i | cebf7b50ed93 | 2400 | 8.000 | 2 | measured 2 | 1 of 1 | 2 | 0.9970 / 0.9976 / 0.9983 | 0.9983 (measured), 8.010 (8.010) | 0.9970 (measured), 8.024 (8.024) |
| e042-sheet-i | d8df72ba7b75 | 2400 | 8.000 | 2 | measured 2 | 0 of 1 | 2 | 0.9975 / 0.9982 / 0.9989 | 0.9989 (measured), 8.006 (8.004) | 0.9975 (measured), 8.023 (8.026) |
| e046-three-width | 62d7dd052cbe | 2400 | 8.000 | 2 | measured 2 | 1 of 1 | 2 | 0.9979 / 0.9990 / 1.0000 | 0.9979 (measured), 8.014 (8.014) | 1.0000 (measured), 8.028 (8.028) |
| e046-three-width | da9d42c24f33 | 2400 | 8.000 | 2 | measured 2 | 0 of 1 | 2 | 0.9976 / 0.9978 / 0.9979 | 0.9976 (measured), 8.018 (8.015) | 0.9979 (measured), 8.043 (8.043) |
| e044-sheet-a | 2fd8430b3798 | 2400 | 8.000 | 2 | measured 2 | 1 of 1 | 2 | 0.9976 / 0.9983 / 0.9990 | 0.9990 (measured), 8.030 (8.030) | 0.9976 (measured), 8.027 (8.026) |
| e044-sheet-b | 5dd6ff30b2bf | 2400 | 12.000 | 2 | measured 2 | 0 of 1 | 2 | 0.9979 / 1.0004 / 1.0029 | 1.0029 (measured), 12.010 (12.011) | 0.9979 (measured), 12.037 (12.037) |
| e044-sheet-b | aeeca25cfab0 | 2400 | 12.000 | 2 | measured 2 | 1 of 1 | 2 | 0.9970 / 0.9973 / 0.9976 | 0.9970 (measured), 12.023 (12.023) | 0.9976 (measured), 12.039 (12.039) |

Region 0: the probe's crop equals the job's region 0 extent on 13 of the 19 probed captures; it differs on 6: ab-k-e048-strips-2400 1e5423893788 (probe 2384 x 4208, job 2376 x 4200; device pitch probe minus job: rows +2.9574 px, cols -0.1302 px); ab-cmy-e048-cuts-600 ec43bc939aac (probe 2574 x 2572, job 2580 x 2578; device pitch probe minus job: rows – (the job has no device pitch), cols – (the job has no device pitch)); ab-cmy-e048-cuts-2400 b70d3227f58f (probe 10096 x 1184, job 10064 x 1184; device pitch probe minus job: rows +0.4287 px, cols +8.6061 px); e042-sheet-i d8df72ba7b75 (probe 27048 x 19424, job 27152 x 19496; device pitch probe minus job: rows +0.0025 px, cols -0.0025 px); e046-three-width da9d42c24f33 (probe 27032 x 18896, job 27248 x 19048; device pitch probe minus job: rows +0.0026 px, cols -0.0002 px); e044-sheet-b 5dd6ff30b2bf (probe 27264 x 18744, job 27204 x 18708; device pitch probe minus job: rows -0.0013 px, cols -0.0001 px).

#### P1b pooled by the kind of sheet

| kind | near region-axes | ratio near (min / median / max) | region 0 axes measured | ratio at region 0 (min / median / max) |
|---|---|---|---|---|
| e049 stepped, untouched | 10 | 1.0197 / 1.0206 / 1.0332 | 6 | 1.0197 / 1.0204 / 1.0206 |
| e049 healthy twins | 11 | 0.9981 / 1.0004 / 1.0013 | 6 | 0.9981 / 0.9994 / 1.0009 |
| other healthy whole pages | 18 | 0.9970 / 0.9980 / 1.0029 | 18 | 0.9970 / 0.9980 / 1.0029 |
| confetti cuts | 68 | 0.9276 / 0.9998 / 1.0029 | 5 | 0.9437 / 0.9971 / 1.0552 |

#### P1c yesterday's e049 scans, whole captures (measure/e049_steps_detector's port lists)

`port_verdict.axes.AX`: line_pitch_px (pass 1's median plain line) over device_pitch_px (the final device pitch).

| scans | axes | ratio (min / median / max) |
|---|---|---|
| untouched 2400 | 14 | 1.0189 / 1.0202 / 1.0232 |
| untouched 1200 | 14 | 1.0199 / 1.0204 / 1.0210 |
| twins (reinserted) 2400 | 14 | 0.9976 / 0.9988 / 1.0011 |
| twins (reinserted) 1200 | 14 | 0.9981 / 0.9989 / 1.0008 |

### With the gate

The schedule gate (42f04866) on the same captures (`tables_gate.py`): the gated dry run under `scratch/steps-sheets/dry-42f04866/`, three gated decodes under `scratch/steps-sheets/runs/*-42f04866.*`.

#### G1 lines and joints per capture, before (5bab6779) and after (42f04866)

Before: the ungated dry run's event (`dry/`), or where that folder was overwritten by the gated row the before decode's StepsMeasured event (source column); after: the gated dry run's (`dry-42f04866/`). Equal: on the stepped pages the after event against the before, field by field (measured, pitch_px, lines_yx, line_kind, line_sign, line_region, joints) on both axes.

| entry | capture | before source | rows lines: before → after | rows joints | cols lines | cols joints | equal |
|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | dry | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | – |
| ab-k-stage4-600 | ad4b736be95d | dry | 0 → 0 | 1 → 0 | 12 → 0 | 2 → 0 | – |
| ab-k-e048-strips-2400 | 1e5423893788 | dry | 36 → 0 | 122 → 0 | 36 → 0 | 53 → 0 | – |
| ab-k-e048-strips-2400 | c1fd98a63edd | decode ab-k-e048-strips-2400-5bab6779.69899 | 139 → 0 | 187 → 0 | 481 → 0 | 728 → 0 | – |
| ab-cmy-e048-cuts-600 | ec43bc939aac | dry | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | – |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | dry | 424 → 0 | 446 → 0 | 64 → 0 | 90 → 0 | – |
| e049-1200-p3-twin | cf5a5fa465eb | dry | 2 → 0 | 2 → 0 | 22 → 0 | 7 → 0 | – |
| e049-1200-p7-twin | 254b40f3b510 | dry | 1 → 0 | 1 → 0 | 13 → 0 | 7 → 0 | – |
| e049-1200-p3 | e21fa9530f57 | dry | 141 → 141 | 2 → 2 | 112 → 112 | 21 → 21 | equal |
| e049-1200-p7 | b902c3bb2b27 | dry | 140 → 140 | 1 → 1 | 103 → 103 | 12 → 12 | equal |
| e049-2400-p7-twin | 9033edaa9156 | dry | 0 → 0 | 0 → 0 | 3 → 0 | 0 → 0 | – |
| e049-2400-p7 | 4c0d2a128a15 | dry | 143 → 143 | 0 → 0 | 100 → 100 | 9 → 9 | equal |
| e042-sheet-i | 1c09caf9b3b4 | dry | 0 → 0 | 0 → 0 | 15 → 0 | 7 → 0 | – |
| e042-sheet-i | cebf7b50ed93 | dry | 0 → 0 | 0 → 0 | 12 → 0 | 11 → 0 | – |
| e042-sheet-i | 41e1515ec46e | dry | 1 → 0 | 0 → 0 | 5 → 0 | 11 → 0 | – |
| e042-sheet-i | d8df72ba7b75 | dry | 0 → 0 | 0 → 0 | 1 → 0 | 11 → 0 | – |
| e046-three-width | 62d7dd052cbe | dry | 0 → 0 | 0 → 0 | 6 → 0 | 6 → 0 | – |
| e046-three-width | da9d42c24f33 | dry | 1 → 0 | 0 → 0 | 9 → 0 | 3 → 0 | – |
| e044-sheet-a | 2fd8430b3798 | dry | 0 → 0 | 0 → 0 | 11 → 0 | 0 → 0 | – |
| e044-sheet-b | aeeca25cfab0 | dry | 1 → 0 | 1 → 0 | 7 → 0 | 2 → 0 | – |
| e044-sheet-b | 5dd6ff30b2bf | dry | 0 → 0 | 0 → 0 | 0 → 0 | 11 → 0 | – |

Healthy captures (every entry but the three stepped pages) with 0 lines and 0 joints on both axes after the gate: 18 of 18. Stepped pages equal before and after on every field: 3 of 3.

#### G2 the gate's verdicts per capture, axis and region (StepsAxisMark.schedule, after)

Per region: the ratio median of the bands' plain line over the device pitch, its shift from one and its spread (1.4826 x MAD), and the verdict: 'schedule' (shift at least 0.010 and spread at most 0.010), 'no schedule', 'unconfirmed' (past the gate, under the barrier of three strong dropped tracks, written with no line) or 'refused': the region's axis unmeasured after the gate, by pass 1's own refusal or by the declared-pitch check that runs after the verdict (the row's `_region_schedule`; the split by the axis's reason below). The ratio is the bands' median as it stands; at k = 2 the shift and the spread are read on the bands folded about one (STEP-TERMS-PLAN section 1), so a ratio near one can carry a large shift. Whole pages (at most eight regions) per region, k from findings.json:

| entry | capture | k | axis | region | ratio | shift | spread | verdict |
|---|---|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | 3 | rows | 0 | 0.9336 | 0.0664 | 0.0769 | refused (pass 1) |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | rows | 3 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 0.8979 | 0.1021 | 0.0002 | refused (pass 1) |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 3 | – | – | – | refused (pass 1) |
| ab-k-stage4-600 | ad4b736be95d | 3 | rows | 0 | 1.0005 | 0.0005 | 0.0016 | no schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 0.9975 | 0.0025 | 0.0004 | no schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
| ab-cmy-e048-cuts-600 | ec43bc939aac | 2 | rows | 0 | 1.2144 | 0.2144 | 0.1343 | refused (pass 1) |
|  |  |  | cols | 0 | 1.2592 | 0.2592 | 0.1344 | refused (pass 1) |
| e049-1200-p3-twin | cf5a5fa465eb | 2 | rows | 0 | 0.9990 | 0.0014 | 0.0008 | no schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 1.0003 | 0.0004 | 0.0003 | no schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
| e049-1200-p7-twin | 254b40f3b510 | 2 | rows | 0 | 0.9991 | 0.0016 | 0.0016 | no schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | rows | 3 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 1.0010 | 0.0011 | 0.0005 | no schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 3 | – | – | – | refused (pass 1) |
| e049-1200-p3 | e21fa9530f57 | 2 | rows | 0 | 1.0210 | 0.0222 | 0.0020 | schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 1.0195 | 0.0195 | 0.0008 | schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
| e049-1200-p7 | b902c3bb2b27 | 2 | rows | 0 | 1.0213 | 0.0223 | 0.0028 | schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | rows | 3 | – | – | – | refused (pass 1) |
|  |  |  | rows | 4 | – | – | – | refused (pass 1) |
|  |  |  | rows | 5 | – | – | – | refused (pass 1) |
|  |  |  | rows | 6 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 1.0204 | 0.0204 | 0.0005 | schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 3 | – | – | – | refused (pass 1) |
|  |  |  | cols | 4 | – | – | – | refused (pass 1) |
|  |  |  | cols | 5 | – | – | – | refused (pass 1) |
|  |  |  | cols | 6 | – | – | – | refused (pass 1) |
| e049-2400-p7-twin | 9033edaa9156 | 2 | rows | 0 | 0.9984 | 0.0016 | 0.0018 | no schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | rows | 3 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 1.0003 | 0.0008 | 0.0008 | no schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 3 | – | – | – | refused (pass 1) |
| e049-2400-p7 | 4c0d2a128a15 | 2 | rows | 0 | 0.9991 | 0.0240 | 0.0037 | schedule |
|  |  |  | rows | 1 | – | – | – | refused (pass 1) |
|  |  |  | rows | 2 | – | – | – | refused (pass 1) |
|  |  |  | rows | 3 | – | – | – | refused (pass 1) |
|  |  |  | rows | 4 | – | – | – | refused (pass 1) |
|  |  |  | rows | 5 | – | – | – | refused (pass 1) |
|  |  |  | rows | 6 | – | – | – | refused (pass 1) |
|  |  |  | rows | 7 | – | – | – | refused (pass 1) |
|  |  |  | cols | 0 | 1.0204 | 0.0207 | 0.0015 | schedule |
|  |  |  | cols | 1 | – | – | – | refused (pass 1) |
|  |  |  | cols | 2 | – | – | – | refused (pass 1) |
|  |  |  | cols | 3 | – | – | – | refused (pass 1) |
|  |  |  | cols | 4 | – | – | – | refused (pass 1) |
|  |  |  | cols | 5 | – | – | – | refused (pass 1) |
|  |  |  | cols | 6 | – | – | – | refused (pass 1) |
|  |  |  | cols | 7 | – | – | – | refused (pass 1) |
| e042-sheet-i | 1c09caf9b3b4 | 2 | rows | 0 | 0.9982 | 0.0018 | 0.0006 | no schedule |
|  |  |  | cols | 0 | 0.9981 | 0.0019 | 0.0010 | no schedule |
| e042-sheet-i | cebf7b50ed93 | 2 | rows | 0 | 0.9983 | 0.0017 | 0.0006 | no schedule |
|  |  |  | cols | 0 | 0.9979 | 0.0026 | 0.0012 | no schedule |
| e042-sheet-i | 41e1515ec46e | 2 | rows | 0 | 0.9986 | 0.0015 | 0.0006 | no schedule |
|  |  |  | cols | 0 | 0.9988 | 0.0030 | 0.0018 | no schedule |
| e042-sheet-i | d8df72ba7b75 | 2 | rows | 0 | 0.9992 | 0.0010 | 0.0007 | no schedule |
|  |  |  | cols | 0 | 0.9981 | 0.0019 | 0.0020 | no schedule |
| e046-three-width | 62d7dd052cbe | 2 | rows | 0 | 0.9979 | 0.0021 | 0.0016 | no schedule |
|  |  |  | cols | 0 | 1.0002 | 0.0014 | 0.0010 | no schedule |
| e046-three-width | da9d42c24f33 | 2 | rows | 0 | 0.9975 | 0.0025 | 0.0007 | no schedule |
|  |  |  | cols | 0 | 0.9974 | 0.0026 | 0.0006 | no schedule |
| e044-sheet-a | 2fd8430b3798 | 2 | rows | 0 | 1.0000 | 0.0006 | 0.0005 | no schedule |
|  |  |  | cols | 0 | 0.9976 | 0.0024 | 0.0001 | no schedule |
| e044-sheet-b | aeeca25cfab0 | 3 | rows | 0 | 0.9989 | 0.0011 | 0.0040 | no schedule |
|  |  |  | cols | 0 | 0.9976 | 0.0024 | 0.0000 | no schedule |
| e044-sheet-b | 5dd6ff30b2bf | 3 | rows | 0 | 1.0026 | 0.0026 | 0.0030 | no schedule |
|  |  |  | cols | 0 | 0.9978 | 0.0022 | 0.0003 | no schedule |

The cut sheets per axis. Refused: by the declared-pitch check / by pass 1. Past the gate: every region pass 1 read (its own refusals come before the verdict) whose numbers pass the schedule test (shift at least 0.010, spread at most 0.010), listed as region (its recorded verdict, and for 'refused' by what): ratio, shift, spread:

| entry | capture | axis | regions | schedule | no schedule | unconfirmed | refused (declared check / pass 1) | no schedule: largest shift / spread | past the gate |
|---|---|---|---|---|---|---|---|---|---|
| ab-k-e048-strips-2400 | 1e5423893788 | rows | 82 | 0 | 7 | 0 | 75 (60 / 15) | 0.0026 / 0.0027 | 80 (refused, declared check): 1.0584, 0.0584, 0.0032 |
|  |  | cols | 82 | 0 | 4 | 0 | 78 (68 / 10) | 0.0239 / 0.0351 | none |
| ab-k-e048-strips-2400 | c1fd98a63edd | rows | 84 | 0 | 38 | 0 | 46 (32 / 14) | 0.0211 / 0.0172 | none |
|  |  | cols | 84 | 0 | 59 | 0 | 25 (20 / 5) | 0.0100 / 0.0008 | 73 (refused, declared check): 1.0632, 0.0632, 0.0005; 80 (refused, declared check): 1.0576, 0.0576, 0.0075 |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | rows | 132 | 0 | 23 | 0 | 109 (80 / 29) | 0.0057 / 0.0073 | 109 (refused, declared check): 1.0117, 0.0132, 0.0100 |
|  |  | cols | 132 | 0 | 18 | 1 | 113 (80 / 33) | 0.0753 / 0.0635 | 6 (unconfirmed): 0.9911, 0.0114, 0.0047; 102 (refused, declared check): 0.9735, 0.0285, 0.0077 |

Over all 21 captures, region-axes by verdict: refused 506, no schedule 175, schedule 6, unconfirmed 1; the refused by the declared-pitch check 340, by pass 1 166. On the cut sheets, region-axes past the gate (pass 1 read them and their numbers pass the schedule test): 6 (held by the declared-pitch check 5, held by the barrier (unconfirmed) 1).

By kind of sheet (captures.py's kind: the stepped pages, the confetti cuts, the other healthy pages), over the region-axes not refused:

| sheets | region-axes | verdicts | shift min – max | spread min – max |
|---|---|---|---|---|
| stepped pages | 6 | schedule 6 | 0.0195 – 0.0240 | 0.0005 – 0.0037 |
| healthy whole pages | 26 | no schedule 26 | 0.0004 – 0.0030 | 0.0000 – 0.0040 |
| cut sheets | 150 | no schedule 149, unconfirmed 1 | 0.0000 – 0.0753 | 0.0000 – 0.0635 |

#### G3 the row's cost per capture, before and after

The steps job's cpu and wall and the dry process's wall, from each run's findings.json cost (the dry run, three captures at a time, so a wall carries its neighbours). † the committed D4 row (tables_dry.py's fallback for the overwritten folder; D4 carries no steps-job wall); that capture's before process wall from the before dry run's end line in `dry/logs/dry.log`.

| entry | capture | dpi | steps job cpu s: before → after | change | steps job wall s: before → after | dry process wall s: before → after |
|---|---|---|---|---|---|---|
| ab-k-stage4-540 | af4f6cd90016 | 540 | 7.3 → 7.4 | +0.3 % | 7.4 → 7.5 | 10 → 10 |
| ab-k-stage4-600 | ad4b736be95d | 600 | 18.4 → 4.7 | -74.7 % | 18.6 → 4.8 | 21 → 7 |
| ab-k-e048-strips-2400 | 1e5423893788 | 2400 | 82.0 → 65.3 | -20.3 % | 82.7 → 66.0 | 126 → 109 |
| ab-k-e048-strips-2400 | c1fd98a63edd | 2400 | 102.0† → 87.0 | -14.7 % | – → 88.1 | 126 → 112 |
| ab-cmy-e048-cuts-600 | ec43bc939aac | 600 | 2.5 → 2.4 | -0.8 % | 2.5 → 2.5 | 5 → 5 |
| ab-cmy-e048-cuts-2400 | b70d3227f58f | 2400 | 214.6 → 167.4 | -22.0 % | 216.6 → 169.6 | 261 → 213 |
| e049-1200-p3-twin | cf5a5fa465eb | 1200 | 84.3 → 12.1 | -85.6 % | 85.0 → 12.2 | 93 → 20 |
| e049-1200-p7-twin | 254b40f3b510 | 1200 | 76.8 → 12.0 | -84.4 % | 77.4 → 12.2 | 84 → 19 |
| e049-1200-p3 | e21fa9530f57 | 1200 | 207.0 → 206.9 | -0.1 % | 208.8 → 209.2 | 215 → 216 |
| e049-1200-p7 | b902c3bb2b27 | 1200 | 188.5 → 187.8 | -0.4 % | 190.1 → 189.9 | 196 → 197 |
| e049-2400-p7-twin | 9033edaa9156 | 2400 | 166.1 → 19.1 | -88.5 % | 168.2 → 19.3 | 184 → 35 |
| e049-2400-p7 | 4c0d2a128a15 | 2400 | 277.9 → 258.3 | -7.1 % | 280.7 → 259.9 | 296 → 276 |
| e042-sheet-i | 1c09caf9b3b4 | 2400 | 179.2 → 20.3 | -88.7 % | 180.7 → 20.6 | 197 → 36 |
| e042-sheet-i | cebf7b50ed93 | 2400 | 178.7 → 21.2 | -88.2 % | 180.2 → 21.4 | 197 → 38 |
| e042-sheet-i | 41e1515ec46e | 2400 | 178.1 → 21.0 | -88.2 % | 179.9 → 21.1 | 196 → 37 |
| e042-sheet-i | d8df72ba7b75 | 2400 | 201.9 → 46.4 | -77.0 % | 204.0 → 47.0 | 220 → 63 |
| e046-three-width | 62d7dd052cbe | 2400 | 178.1 → 20.1 | -88.7 % | 179.5 → 20.6 | 195 → 37 |
| e046-three-width | da9d42c24f33 | 2400 | 172.4 → 20.3 | -88.2 % | 174.0 → 20.8 | 190 → 38 |
| e044-sheet-a | 2fd8430b3798 | 2400 | 178.8 → 21.3 | -88.1 % | 181.0 → 21.7 | 198 → 38 |
| e044-sheet-b | aeeca25cfab0 | 2400 | 157.8 → 18.3 | -88.4 % | 159.8 → 18.5 | 175 → 34 |
| e044-sheet-b | 5dd6ff30b2bf | 2400 | 159.0 → 19.5 | -87.7 % | 160.4 → 19.8 | 176 → 35 |

Medians (min – max) by dpi, all captures and the healthy ones (every entry but the stepped pages):

| dpi | captures | steps job cpu s: before | after | steps job wall s: before (captures) | after | dry process wall s: before | after |
|---|---|---|---|---|---|---|---|
| 540 (all) | 1 | 7 (7 – 7) | 7 (7 – 7) | 7 (7 – 7) (1) | 8 (8 – 8) | 10 (10 – 10) | 10 (10 – 10) |
| 540 (healthy) | 1 | 7 (7 – 7) | 7 (7 – 7) | 7 (7 – 7) (1) | 8 (8 – 8) | 10 (10 – 10) | 10 (10 – 10) |
| 600 (all) | 2 | 10 (2 – 18) | 4 (2 – 5) | 11 (2 – 19) (2) | 4 (2 – 5) | 13 (5 – 21) | 6 (5 – 7) |
| 600 (healthy) | 2 | 10 (2 – 18) | 4 (2 – 5) | 11 (2 – 19) (2) | 4 (2 – 5) | 13 (5 – 21) | 6 (5 – 7) |
| 1200 (all) | 4 | 136 (77 – 207) | 100 (12 – 207) | 138 (77 – 209) (4) | 101 (12 – 209) | 145 (84 – 215) | 108 (19 – 216) |
| 1200 (healthy) | 2 | 81 (77 – 84) | 12 (12 – 12) | 81 (77 – 85) (2) | 12 (12 – 12) | 88 (84 – 93) | 19 (19 – 20) |
| 2400 (all) | 14 | 178 (82 – 278) | 21 (18 – 258) | 180 (83 – 281) (13) | 21 (18 – 260) | 195 (126 – 296) | 38 (34 – 276) |
| 2400 (healthy) | 13 | 178 (82 – 215) | 21 (18 – 167) | 180 (83 – 217) (12) | 21 (18 – 170) | 195 (126 – 261) | 38 (34 – 213) |

#### G4 the gated decodes against the before runs and the records

Each decode from its run dir's events.jsonl (8 workers, `--diag 8023`; the before at a 40-minute cap, the after at 12 minutes), the record from its read json (`scratch/steps-sheets/read/ctl-*.json`). Certificates as T2 counts them, every certified TileOutcome, by stream with the total in brackets where there are several; unique: the distinct certified (page, tile, stream) keys. At a placement mark: the counts and the cumulative JobDone cpu at the mark-th PoseCommitted. The marks: read.py's that both decodes reached, and the before run's last placement. At the after run's end cpu: the before and the record read at that cumulative cpu (tables.py's `at_cpu_from`, T2's equal-cpu reading).

##### ab-k-e048-strips-2400

Before: `scratch/steps-sheets/runs/ab-k-e048-strips-2400-5bab6779.69899`; after: `scratch/steps-sheets/runs/ab-k-e048-strips-2400-42f04866.83133`.

| placements | before | after | record M4/rundir.34839 (b3077a34 (tree file 'release-1'), 8 w) |
|---|---|---|---|
| 100 | 30; 30 unique; 599 s | 39; 37 unique; 330 s | 53; 113 s |
| 200 | 57; 56 unique; 703 s | 62; 59 unique; 525 s | 75; 291 s |
| 300 | 75; 73 unique; 801 s | 107; 99 unique; 585 s | 115; 486 s |
| 453 | 95; 92 unique; 1,059 s | 178; 160 unique; 752 s | 159; 585 s |
| 600 | 103; 99 unique; 1,322 s | 210; 186 unique; 868 s | 197; 719 s |
| 766 | 106; 102 unique; 1,683 s | – | – |
| the end | 109; 105 unique; 1,830 s; 766 placed | 251; 219 unique; 1,010 s; 758 placed | 242; 219 unique; 847 s; 748 placed |
| at the after run's end cpu, 1,010 s | 93 at 427 placed | at its end cpu | 242 (its end, 847) |
| status (control.log's end line; the record's RunDone) | NOT RECOVERED — status open, 105 certificates; rc 2, wall 370 s | VERIFIED 43825 bytes sha256 217b081f375104e2b91a740311f336ca593f35b1450ab61f5bfb831db2001e4a; rc 0, wall 251 s | verified (RunDone) |

##### ab-cmy-e048-cuts-2400

Before: `scratch/steps-sheets/runs/ab-cmy-e048-cuts-2400-5bab6779.70330`; after: `scratch/steps-sheets/runs/ab-cmy-e048-cuts-2400-42f04866.83465`.

| placements | before | after | record D3/rundir.41048 (release-1-2-gdf9e3f60, 8 w) |
|---|---|---|---|
| 100 | 10 / 7 (17); 16 unique; 555 s | 7 / 6 (13); 4 unique; 356 s | 29 / 26 (55); 251 s |
| 200 | 15 / 11 (26); 24 unique; 745 s | 7 / 6 (13); 4 unique; 422 s | 65 / 60 (125); 409 s |
| 300 | 25 / 23 (48); 46 unique; 1,069 s | 7 / 6 (13); 4 unique; 480 s | 99 / 86 (185); 529 s |
| 407 | 28 / 27 (55); 52 unique; 1,418 s | 7 / 6 (13); 4 unique; 516 s | – |
| the end | 34 / 32 (66); 62 unique; 2,141 s; 407 placed | 183 / 181 (364); 355 unique; 1,046 s; 454 placed | 232 / 220 (452); 352 unique; 1,304 s; 451 placed |
| at the after run's end cpu, 1,046 s | 24 / 22 (46) at 281 placed | at its end cpu | 232 / 219 (451) at 451 placed |
| status (control.log's end line; the record's RunDone) | NOT RECOVERED — status open, 62 certificates; rc 2, wall 520 s | NOT RECOVERED — status open, 355 certificates; rc 2, wall 351 s | open (RunDone) |

##### e049-1200-p3-twin

Before: `scratch/steps-sheets/runs/e049-1200-p3-twin-5bab6779.71011`; after: `scratch/steps-sheets/runs/e049-1200-p3-twin-42f04866.83682`.

| placements | before | after |
|---|---|---|
| 100 | 16 / 0 / 15 (31); 31 unique; 141 s | 0 / 0 / 0 (0); 0 unique; 41 s |
| 200 | 16 / 0 / 15 (31); 31 unique; 153 s | 46 / 0 / 45 (91); 91 unique; 104 s |
| 300 | 633 / 92 / 499 (1,224); 1,224 unique; 1,216 s | 46 / 0 / 45 (91); 91 unique; 117 s |
| 405 | 736 / 115 / 624 (1,475); 1,475 unique; 2,098 s | 803 / 139 / 818 (1,760); 1,760 unique; 1,212 s |
| the end | 736 / 115 / 624 (1,475); 1,475 unique; 2,098 s; 405 placed | 1,020 / 334 / 1,083 (2,437); 2,437 unique; 3,845 s; 587 placed |
| at the after run's end cpu, 3,845 s | 736 / 115 / 624 (1,475) (its end, 2,098) | at its end cpu |
| status (control.log's end line; the record's RunDone) | NOT RECOVERED — status open, 1475 certificates; rc 2, wall 581 s | NOT RECOVERED — status open, 2437 certificates; rc 2, wall 734 s, SIGINT after 12 min |

## What it decides

Every number below is a table's (T1 to T3 and T2a from `tables.py`, D0 to D4 from `tables_dry.py`,
P1 to P1c from `pass1_table.py`, G1 to G4 from `tables_gate.py`); this section carries none of its
own. The first six bullets are the ungated tree's (5bab6779), the last four the gate's (42f04866).

- **The row on healthy whole pages.** It writes false lines on every healthy e049 twin, all of them
  unsigned: at 2400 dpi 0 row and 3 column lines and no joint (page 7's twin); at 1200 dpi 2 row and
  22 column lines with 2 and 7 joints (page 3's twin), 1 and 13 lines with 1 and 7 joints (page 7's
  twin) (D1, D3). On the other healthy 2400 dpi whole pages (e042, e046, e044) it writes 0 or 1 row
  line and 0 to 15 column lines a capture, with 0 to 11 joints (D1); on the stage-4 K page at 600
  dpi 12 column lines and 3 joints (D1). Where a healthy page was decoded against a control it
  certifies at its record: 769 against 770 (the stage-4 page declared at 540) and 770 against 768
  (at 600) (T2a). The 1200 dpi page 3 twin, stopped by one SIGINT (its log: "operator: signal 2")
  and ended at 581 s wall (T0), stood at 1,475 certificates and 405 placements; it has no per-capture
  control (T2, T2a).
- **The row on confetti.** On the two 2400 dpi cut sheets the declared-pitch check refuses the
  regions that lock the device pitch far off the declared 8 px (up to 22.1 px, T1): most regions
  on the strips' capture 1 (60 and 68 of 82, rows and columns) and on the cmy cuts (80 of 132 on
  each axis), a minority on the strips' capture 2 (32 and 20 of 84) (D1). The regions that pass write a flood of lines and joints,
  every line unsigned: the strips 36 + 36 lines and 122 + 53 joints on capture 1, 139 + 481 lines
  and 187 + 728 joints on capture 2; the cmy cuts 424 + 64 lines and 446 + 90 joints (T1, D1); 99 of
  the strips' 728 column joints on capture 2 are read by three or more regions, one by 7 (D2). The
  certificates fall against the records: the strips 105 unique against 219 (0.48; 109 against 242
  certified outcomes), the cmy cuts 62 against 352 (0.18; 66 against 452) (T2a); at 300 placements
  75 against 115 and 48 against 185 (T2); with more cpu than the controls, 1,830 against 847 s and
  2,141 against 1,304 s, place taking 56.2 % and 31.5 % of it (T2a, T3). The 600 dpi cmy cuts are
  refused on both axes (no lattice line) and certify 796 against 796 (D1, T2a).
- **Signed false lines on other healthy sheets.** The stage-4 K page at 600 dpi carries 10 of its
  12 column lines signed as a loss; e042's capture 1c09 15 of 15 column lines, cebf 2 of 12; e046's
  da9d 9 of 9; e044-B's aeec 7 of 7 column lines and one row line signed as a gain (D1). The captures
  of one sheet disagree: e042's four carry 15, 2, 0 and 0 signed column lines, e046's two 0 and 9,
  e044-B's two 7 and 0 (D1). On the one of these decoded, the stage-4 page at 600 dpi, the signed
  lines cost no certificate, 770 against 768 (T2a). Whether the others are false or the print's own
  dropped lines is open: e042 and e046 are AltaLink prints like e049 (The material).
- **The stepped pages' lines are all signed.** On the three untouched e049 pages every line the row
  writes is signed as a loss and none is unsigned: 141 row and 112 column lines (1200 dpi page 3),
  140 and 103 (1200 dpi page 7), 143 and 100 (2400 dpi page 7) (D3).
- **The pass-1 ratio separates stepped axes from clean ones.** Two ratios, with different
  denominators: the probe's (P1, P1b) is pass 1's median plain-line pitch over pass 1's own median
  device pitch at region 0; P1c's is the same plain line over the final device pitch of
  yesterday's port lists (`port_verdict.axes`). The probe's ratio is 1.0197 to 1.0206 on the three
  stepped pages (6 axes, P1b), P1c's 1.0189 to 1.0232 on yesterday's 14 untouched scans (28 axes);
  on the clean whole pages the probe's is 0.9981 to 1.0009 on today's three twins (6 axes) and
  0.9970 to 1.0029 on e042, e046 and e044 (18 axes), P1c's 0.9976 to 1.0011 on yesterday's 14
  twins (28 axes) (P1b, P1c). On the confetti the region-axes the
  probe measures near the declared pitch give 0.9276 to 1.0029 (68 region-axes over the three 2400
  dpi captures), the strips' capture 2 alone 0.9892 to 1.0029 over 46 (P1, P1b). No clean
  whole-page axis and no near-pitch scrap reaches the lowest stepped ratio.
- **The cost and the chain's stop.** The row's job costs a median 178 cpu-s per 2400 dpi capture
  (82 to 278, the most on the stepped page 7) and 136 per 1200 dpi capture (77 to 207), at a peak
  RSS of up to 2.56 GiB for the whole dry process (D4); inside the six decodes it took 0.2 % to
  10.0 % of the cpu (T3). Six of the fifteen entries were decoded (walls 60 to 581 s,
  T0), then the orchestrator stopped the chain on the owner's correction: "why does this
  experiment even need to go beyond the steps workers? why the full decodes? why even run the
  receiver at all?" The row's findings on all 21 captures come from the dry run, whose event and
  fact equal the decode's on all seven decoded captures (D0).
- **The gate on the healthy captures.** With the gate the row writes no line and no joint on any
  healthy capture, 18 of 18, against, before, 139 + 481 lines and 187 + 728 joints on the strips'
  capture 2, 424 + 64 lines and 446 + 90 joints on the cmy cuts at 2400 dpi, and 2 + 22 lines and
  2 + 7 joints on the page 3 twin at 1200 dpi (G1). The healthy whole pages' 26 region-axes read
  'no schedule', shift 0.0004 to 0.0030 and spread up to 0.0040. On the cut sheets 149 region-axes
  read 'no schedule', and 6 scrap region-axes pass the gate: one is held by the barrier
  ('unconfirmed', the cmy cuts' column region 6, shift 0.0114 and spread 0.0047) and five by the
  declared-pitch check after the verdict (shift 0.0132 to 0.0632), so none writes a line. Over the
  21 captures 506 region-axes read 'refused', 340 of them by the declared-pitch check and 166 by
  pass 1's own refusals (G2).
- **The stepped pages unchanged.** The three untouched e049 pages read 'schedule' on both axes of
  region 0 (shift 0.0195 to 0.0240, spread 0.0005 to 0.0037), and their lines and joints equal the
  ungated row's field by field: 141 + 112 lines and 2 + 21 joints (1200 dpi page 3), 140 + 103 and
  1 + 12 (1200 dpi page 7), 143 + 100 and 0 + 9 (2400 dpi page 7) (G1, G2).
- **The certificates come back.** The strips VERIFIED (43825 bytes) at 219 unique certificates, the
  record's 219, against 105 before, at 1,010 cpu-s against the record's 847 and the before's 1,830
  (G4). The cmy cuts at 2400 dpi end open at 355 unique against the record's 352 and the before's
  62, at 1,046 cpu-s against 1,304 and 2,141 (G4). The page 3 twin at 1200 dpi holds 1,760
  certificates at its 405th placement and 1,212 cpu-s, against the before's 1,475 at the same
  placement and 2,098 cpu-s, and 2,437 at its 12-minute cap with 587 placements (G4). The gated runs
  place ahead of their certificates, so the early marks favour the before: the cuts hold 13
  certified outcomes from placement 100 to 407 against the before's 17 to 55, the twin 91 at 300
  against 1,224; read at the after run's end cpu instead, the before held 93 (the strips) and 46
  (the cuts), and the twin's before ended at 1,475 with less cpu than the after's (G4).
- **The row's cost on healthy captures.** The steps job's cpu falls on the healthy 2400 dpi
  captures from a median 178 to 21 s (13 captures) and on the two healthy 1200 dpi twins from 81 to
  12 s; on the stepped pages it is flat at 1200 dpi (207.0 to 206.9 and 188.5 to 187.8 s, -0.1 %
  and -0.4 %) and 7.1 % lower on the 2400 dpi page 7 (277.9 to 258.3 s), a single reading each;
  on the cut sheets it falls less (82.0 to 65.3, 102.0 to 87.0, 214.6 to 167.4 s), where pass 1 runs per
  region over 82 to 132 regions (G3, D1).

## What is NOT measured

- The nine dry-run-only entries were not decoded, so what the false lines cost their certificates
  is not measured; it is inferred only from F7 (STEP-TERMS-PLAN section 10: tiles on columns placed
  a cell off certify far less) and from the two cut sheets here. The stepped 1200 dpi pages were
  not decoded against their twins at equal placements, before or after the gate.
- The gate was decoded on three sheets only (the strips, the cmy cuts at 2400 dpi, the page 3 twin
  at 1200 dpi); on the other twelve entries its effect on the certificates is not measured, the
  row's findings there coming from the gated dry run alone (G1 to G3). The page 3 twin was capped
  at 12 minutes, so its end against a full run is not measured.
- One run each: every dry run and every decode, before and after the gate, ran once; the decodes'
  run-to-run spread is not measured, so the cuts' 355 against 352 and the twin's lead at its 405th
  placement are single readings. Equal placements are not an equal clock across the gate (the gated
  runs place ahead of their certificates, G4).
- The overwritten before entry (The material): the strips' capture 2's D1 areas, D2's readings by
  region and D4's cpu come from the table as committed at 15746db3, not from a json on disk (its
  dry process's wall and peak RSS from the before dry run's end line in
  `scratch/steps-sheets/dry/logs/dry.log`), and its before in G3 has no steps-job wall.
- The twins' repair is the lab's: a false line on a twin may be a residue of the repair rather than
  the row's (yesterday's R5c maps a minority of the lines and about half the joints to it); not
  re-measured here.
- e042's record keeps no `events.jsonl`, so its equal-cpu reading is at its flips only; e042 was
  not decoded here in any case.
- One scan session per sheet: the captures are the records' own, no rescan. Repeatability across
  captures is seen only where a record carries several (e042 four, e046, e044-B and the strips two),
  and whether the signed lines of e042, e046 and e044-B lie at the same print positions across
  those captures is not measured, nor whether the joints that three or more scraps read are
  scanner columns.
- The pass-1 probe's thresholds (near: within 1/8 of the declared pitch; any ratio bound between
  clean and stepped) are not yet a rule. The probe is the orchestrator's re-statement of pass 1, not
  the job's: its crop equals the job's region 0 on 13 of the 19 probed captures and differs on six
  (three whole pages, at most 0.0026 px of device pitch at region 0; the three cut captures)
  (P1's region-0 line), and per region on the scraps as P1's crop column gives; the stage-4 K pages
  (PGM) were not probed.

## Cost

Measured: the six decodes' walls in T0 (`control.log`), the dry run's per capture in D4, the steps job's share inside the decodes in T3. The plan before the chain:

Expected wall about 7 h (the five ab cases about 25 min in all; the four 1200 dpi pages, the two
2400 dpi pages of e049 and e042 and e046 at their 40-minute caps plus the drain, about 43 min each;
e044's sheets about 20 and 30 min); at most about 7.6 h if every sheet runs to its cap. Disk under
`scratch/steps-sheets/runs/`: about 2.2 GB a 2400 dpi capture, 0.6 GB a 1200 dpi one (the run dirs
hold the decimation pyramids), about 30 GB in all.
