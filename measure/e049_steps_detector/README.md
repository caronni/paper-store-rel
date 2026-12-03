# measure/e049_steps_detector — the receiver's step detector on the 14 e049 scans, their healthy twins and the ab lane's captures, without a decode (2026-11-22)

A measurement on existing material for STEP-TERMS-PLAN section 10 (`src/holo/receiver/docs/STEP-TERMS-PLAN.md`):
the remainder of F5 ("its line lists equal the blind measurement's on the 14 scans under
`compare.py`, by class ..., against the mean-of-three reference rerun on the 14") and F6's
decision 4 ("the cost on healthy captures"). The detector is `src/holo/receiver/lib/step_terms`
(the port of `measure/e049_blind_steps/blind.py`, section 1 "The port") on the tree of
1044d9f0, whose `lib/step_terms` is that of 30973bca (the frame from the END slope and the
pass-1 shear; `git diff 30973bca HEAD -- src/holo/receiver/lib/step_terms` is empty). Lists,
logs and scores go to `scratch/e049-steps-detector/` (never committed). The scans, the lab's
lists, the twins and every other scratch folder are read only. No decode was run.

Since 2026-11-26 the detector lives in `src/holo/sawtooth/detect` and its per-region measurement
with the declared-pitch check in `src/holo/sawtooth/measure.py` (SAWTOOTH-SPLIT-2026-11-26); the
names `lib/step_terms` and `plugins/steps.py` here and in the scripts' comments are its homes of
the measured tree.

## Material

- The 14 untouched scans `scratch/typed-11-11/stage5-cmy8-{2400,1200}-p{1..7}.tiff` (k = 2, the
  format `1i300-cmy8-r0775x0850x0700-p120-v1@52x36` of the e049 decodes).
- Their 14 lab-repaired twins `...-p{n}-reinserted.tiff`: the dropped lines reinserted and the
  joints' loss restored with each page's ground truth, so every line or joint the detector finds
  there is false.
- The lab's lists, chosen as `measure/e049_blind_steps/run_all.sh` chooses them: the v2 lists
  `scratch/e049/runs/machine-1/SCAN-reinserted.lines.json`, but for 2400-p7 the v1 list
  `scratch/typed-11-11/dots-2400/reinsert/lines-p7.json`, since the machine 1 list of that page carries
  no `joints` block and the v1 list carries the 11 joints as its `wandering` column lines; the
  joints reference of each scan is, per joint, the median x over the lab's v2 lists of the other
  pages at the same dpi (the same scanner), because a v1 list places a joint at a wandering cell
  index (`captures.lab_list`, `captures.joints_ref`; both in `scores/runs.json`).
- The red reference: the T2 batch of `measure/e049_blind_steps/README.md`,
  `scratch/e049-blind/SCAN.blind.lines.json` and `SCAN.compare.json`, written 2026-11-18 19:34 to
  20:14 by blind.py at 32eccf7f (the combined lattice referenced to the red channel's phase),
  `run_all.sh`'s invocation (`--dump`, 8 workers).
- The mean-of-three reference: blind.py since d405514a (2026-11-18 22:31, "the combined lattice
  referenced to the mean of the three channels' phases", one line in `combine_channels`; blind.py
  unchanged since), the lists `scratch/e049-blind/mean3/stage5-cmy8-2400-p{1,7}.blind.lines.json`
  (that README's "The channel reference, tested on page 7"), here reproduced on 2400-p7 and run on
  the other twelve scans (`scratch/e049-steps-detector/mean3/`).
- The ab lane's healthy captures (`measure/mapping_ab/README.md`, "Cases"; k from the format by
  `color_sites.cell_dots_of`): the stage-4 K page `scratch/typed-11-08/stage3p1-600dpi-vec.pgm`
  (90 % print, declared 540 dpi) and `stage3p1-600dpi.pgm` (600 dpi), format `c3-k-r0547@35x24`,
  k = 3; e048's K strips `scratch/e048/captures/fine-k-cuts-2400-{1,2}.tiff`,
  `c2-k-r0547-p300@20x20`, k = 2; e048's colour sheet `fine-cmy-cuts-600-whole.tiff` and
  `fine-cmy-cuts-2400-1.tiff`, `c2-cmy-r0547-p200@20x20`, k = 2. No file names their scanner.
- The decode record `scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/events.jsonl`
  (page 7 at 2400 dpi through the receiver with the steps row, 8 workers).

## Method, in one paragraph

`run_port.py` runs `measure_profile(planes, k)` on each whole capture in its own process
(OMP_NUM_THREADS=1, serial), four at once, each capped at 15 minutes: the pattern of
`scratch/e049-steps-port/run_p7.py` (the raster by memory map, read only; r, g, b of a colour
capture, the one plane of a grey one; the resolution tag; the sha256 outside the timed span;
`to_v2_lines`), adding the cpu time, the peak RSS of the child, the verdict block (the profile's
and each axis's `measured` and `reason`, the net sign and its `net_reason`, the notes, lines and
joints by kind) and the row's declared-pitch check applied after the fact
(`plugins/steps.held_to_declared` at the format's cell pitch at the declared dpi, which the row
runs and the library does not). Its page-7 list is checked against `scratch/e049-steps-port/`'s
lists of the same page. `run_mean3.sh` runs blind.py at `--workers 4` (run_all.sh's detector step
without `--dump`); its 2400-p7 list is checked against the stored mean-of-three list leaf by leaf.
`score.py` scores, per untouched scan, the port's, the mean-of-three and the red lists against
the lab with compare.py's part 1 (lines only; `--lab-joints-ref` as run_all.sh), the red run
checked equal to the T2 batch's `lines` block, and with `score_steps.py` at both thresholds (half
the lab's printer spacing, compare.py's; half the truth's cell), the spacing runs checked field by
field against compare.py's output of the same two lists (`--against-compare`); the port against
the mean-of-three list both by score_steps (the mean-of-three list as the truth) and value by
value on the blind list's keys (`check_lists.py agree`, scratch/e049-steps-port/compare_lists.py's
rule). On a healthy capture every line and joint is false, and score_steps cannot take an empty
truth (it reads the truth's cell from its pitch block), so the port's lists there are counted
directly. `twin_sites.py` (added 2026-11-22, after the refutation) takes every finding on a twin
back to the untouched scan's px through the lab's own source map of the warp that made the twin
and sets it against that list's lines and joints (R5c). `tables.py` prints every table below from
the json files; besides them it reads the mean-of-three and red lists' `unclassified` blocks, the port's
notes (R3, R4, R4b, R4c), STEP-TERMS-PLAN.md and 30973bca's commit message (D's cost against the
plan).

## Files

| file | what |
|---|---|
| `captures.py` | the material: every capture's path, k, format, declared dpi; the lab's list per scan and the joints reference (run_all.sh's choices) |
| `run_port.py` | the port per capture, one process each, N at once, the 15-minute cap: `lists/NAME.port.lines.json`, `logs/port-NAME.log`, `runs-LABEL.json` |
| `run_mean3.sh` | blind.py (mean-of-three, `--workers 4`) on the untouched scans: `mean3-repro/` (2400-p7), `mean3/` (the twelve) |
| `check_lists.py` | `p7`: the port's page-7 list against scratch/e049-steps-port/'s; `mean3`: the reproduced mean-of-three list against the stored one; `agree`: the port against the mean-of-three lists value by value (`checks/*.json`) |
| `score.py` | compare.py (lines) and score_steps.py on every pair, the red rerun against T2, the healthy captures' counts (`scores/`) |
| `twin_sites.py` | the port's findings on the 14 twins in the untouched scans' px, against the lab's insertion sites (`checks/twin-sites.json`; R5c) |
| `tables.py` | the tables below from the json (`tables.md`, `tables.json`; `--readme` pastes tables.md here verbatim) |
| `RUN.md` | the commands as run and their wall times |

## Results

Every number below is printed by `tables.py` from the files each table names (paths under
`scratch/e049-steps-detector/` unless absolute); pasted verbatim from `tables.md`.

<!-- tables.py: begin -->

### C1. The two reproductions

From `checks/p7.json` and `checks/mean3-repro-p7.json` (check_lists.py; leaves compared exactly, list indices dropped from the key paths; the new lists name their scan by its absolute path). The two port checks leave out, on both sides, the two top-level blocks this measurement's driver adds and the reference lists do not carry, `port_verdict` and `capture` (check_lists.py `leaves(..., skip_top=('port_verdict', 'capture'))`); they are not compared.

| check | reference | equal leaves | key paths that differ (leaves) | only in the new list | only in the reference | verdict |
|---|---|---|---|---|---|---|
| port, 2400-p7 | `scratch/e049-steps-port/stage5-cmy8-2400-p7.det-final2.lines.json` | 179794 | runtime_s 1, scan 1, timing.peak_rss_bytes 1, timing.wall_s 1 | timing.band_stage_s 1, timing.cpu_s 1, timing.omp_num_threads 1 | - | equal but timing and path |
| port, 2400-p7 | `scratch/e049-steps-port/stage5-cmy8-2400-p7.port.lines.json` | 172175 | cols.lines.sign 78, cols.lines.sign_reader 78, joints.lines.sign 8, joints.lines.sign_reader 8, rows.lines.sign 141, rows.lines.sign_reader 141, runtime_s 1, scan 1, timing.band_stage_s.cols pass 1 (12 bands) 1, timing.band_stage_s.cols pass 2 (218 bands) 1, timing.band_stage_s.rows pass 1 (12 bands) 1, timing.band_stage_s.rows pass 2 (158 bands) 1, timing.peak_rss_bytes 1, timing.wall_s 1 | cols.lines.sign_confidence 101, cols.lines.sign_content 101, joints.lines.sign_confidence 8, joints.lines.sign_content 8, rows.lines.sign_confidence 141, rows.lines.sign_content 141, steps_profile.sign_readers 1, timing.cpu_s 1, timing.omp_num_threads 1 | - | equal but the sign fields, timing and path |
| mean of three, 2400-p7 (blind.py --workers 4) | `scratch/e049-blind/mean3/stage5-cmy8-2400-p7.blind.lines.json` | 171071 | params.workers 1, runtime_s 1, scan 1 | - | - | equal but workers, runtime and path |

### C2. The instruments against each other

From `scores/runs.json` (compare.py rerun, lines only, on the red-reference lists, its `lines` block against the T2 batch's `scratch/e049-blind/SCAN.compare.json`) and the `against_compare` block of `scores/SCAN.PAIR.spacing.score.json` (score_steps.py at the spacing threshold against compare.py's output of the same two lists, field by field).

| scan | red: compare.py lines equal to T2's | port vs lab: score_steps = compare.py | mean3 vs lab | red vs lab |
|---|---|---|---|---|
| stage5-cmy8-2400-p1 | yes | 52 of 54 (differ: rows measured_lines, rows false) | 54 of 54 | 54 of 54 |
| stage5-cmy8-2400-p2 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-2400-p3 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-2400-p4 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-2400-p5 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-2400-p6 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-2400-p7 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p1 | yes | 49 of 54 (differ: rows measured_lines, rows found, rows missed, rows false, rows confusion_measuredcls_x_truthfamily) | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p2 | yes | 54 of 54 | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p3 | yes | 49 of 54 (differ: rows measured_lines, rows found, rows missed, rows false, rows confusion_measuredcls_x_truthfamily) | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p4 | yes | 52 of 54 (differ: rows measured_lines, rows false) | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p5 | yes | 52 of 54 (differ: rows measured_lines, rows false) | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p6 | yes | 52 of 54 (differ: rows measured_lines, rows false) | 54 of 54 | 54 of 54 |
| stage5-cmy8-1200-p7 | yes | 54 of 54 | 54 of 54 | 54 of 54 |

### R1. Lines against the lab, under compare.py, per scan and axis

From `scores/SCAN.{port,mean3,red}.compare-lines.json` (compare.py part 1: pairs within half the lab's printer spacing; found at place: drop|printer pairs within a quarter cell of the axis constant; constant: the median of the drop|printer pairs' median errors, px; MAD: of those per-line medians). Each cell: found / missed / false / at place, constant (MAD). port: the receiver's lib/step_terms; mean3: blind.py with the mean-of-three reference; red: the T2 batch (blind.py with the red reference, `scratch/e049-blind/`).

| scan | axis | lab | port | mean3 | red (T2) | confusion, port | confusion, mean3 if not the port's |
|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | 141 | 141 / 0 / 1 / 141, +0.367 (0.268) | 141 / 0 / 1 / 141, +0.367 (0.268) | 141 / 0 / 1 / 141, +1.289 (0.240) | drop\|printer 141 | same |
| stage5-cmy8-2400-p1 | cols | 109 | 109 / 0 / 2 / 98, +0.632 (0.145) | 109 / 0 / 2 / 98, +0.632 (0.145) | 109 / 0 / 2 / 98, -0.535 (0.161) | drop\|printer 98, joint\|joint 11 | drop\|joint 1, drop\|printer 98, joint\|joint 10 |
| stage5-cmy8-2400-p2 | rows | 141 | 141 / 0 / 0 / 141, +0.375 (0.160) | 141 / 0 / 0 / 141, +0.375 (0.160) | 141 / 0 / 0 / 141, +1.487 (0.161) | drop\|printer 141 | same |
| stage5-cmy8-2400-p2 | cols | 109 | 108 / 1 / 0 / 85, +0.939 (0.170) | 108 / 1 / 0 / 85, +0.939 (0.170) | 107 / 2 / 0 / 88, -1.145 (0.137) | drop\|joint 1, drop\|printer 97, joint\|joint 10 | same |
| stage5-cmy8-2400-p3 | rows | 141 | 141 / 0 / 0 / 140, +0.684 (0.127) | 141 / 0 / 0 / 140, +0.684 (0.127) | 141 / 0 / 0 / 141, -0.253 (0.142) | drop\|printer 141 | same |
| stage5-cmy8-2400-p3 | cols | 109 | 107 / 2 / 0 / 87, +0.253 (0.233) | 107 / 2 / 0 / 87, +0.253 (0.233) | 107 / 2 / 0 / 84, +0.726 (0.270) | drop\|printer 97, joint\|joint 10 | same |
| stage5-cmy8-2400-p4 | rows | 141 | 141 / 0 / 0 / 141, +0.524 (0.107) | 141 / 0 / 0 / 141, +0.524 (0.107) | 141 / 0 / 0 / 141, +0.245 (0.093) | drop\|printer 141 | same |
| stage5-cmy8-2400-p4 | cols | 109 | 109 / 0 / 1 / 81, +0.214 (0.175) | 108 / 1 / 1 / 80, +0.216 (0.174) | 109 / 0 / 1 / 69, +1.321 (0.301) | drop\|printer 98, joint\|joint 11 | drop\|printer 97, joint\|joint 11 |
| stage5-cmy8-2400-p5 | rows | 141 | 141 / 0 / 0 / 141, +0.581 (0.232) | 141 / 0 / 0 / 141, +0.581 (0.232) | 140 / 1 / 0 / 140, +0.038 (0.192) | drop\|printer 141 | same |
| stage5-cmy8-2400-p5 | cols | 109 | 109 / 0 / 1 / 96, +0.125 (0.137) | 109 / 0 / 1 / 96, +0.125 (0.137) | 109 / 0 / 1 / 89, +1.537 (0.195) | drop\|printer 98, joint\|joint 11 | same |
| stage5-cmy8-2400-p6 | rows | 141 | 141 / 0 / 0 / 141, +0.578 (0.259) | 141 / 0 / 0 / 141, +0.578 (0.259) | 139 / 2 / 0 / 139, -0.061 (0.268) | drop\|printer 141 | same |
| stage5-cmy8-2400-p6 | cols | 109 | 108 / 1 / 0 / 97, +0.120 (0.170) | 108 / 1 / 0 / 97, +0.120 (0.170) | 109 / 0 / 0 / 81, +1.761 (0.255) | drop\|printer 98, joint\|joint 10 | drop\|joint 1, drop\|printer 98, joint\|joint 9 |
| stage5-cmy8-2400-p7 | rows | 141 | 141 / 0 / 0 / 141, +0.650 (0.246) | 141 / 0 / 0 / 141, +0.650 (0.246) | 141 / 0 / 0 / 141, -0.364 (0.272) | drop\|printer 141 | same |
| stage5-cmy8-2400-p7 | cols | 109 | 109 / 0 / 0 / 95, +0.201 (0.133) | 109 / 0 / 0 / 95, +0.201 (0.133) | 109 / 0 / 0 / 90, +1.450 (0.141) | drop\|joint 3, drop\|printer 98, joint\|joint 8 | same |
| stage5-cmy8-1200-p1 | rows | 141 | 140 / 1 / 1 / 135, +0.517 (0.153) | 141 / 0 / 1 / 136, +0.517 (0.152) | 141 / 0 / 1 / 140, +0.488 (0.153) | drop\|printer 140 | drop\|printer 141 |
| stage5-cmy8-1200-p1 | cols | 109 | 109 / 0 / 9 / 96, +0.376 (0.084) | 109 / 0 / 9 / 97, +0.377 (0.087) | 109 / 0 / 2 / 91, +0.818 (0.116) | drop\|joint 4, drop\|printer 97, joint\|joint 7, joint\|printer 1 | drop\|joint 4, drop\|printer 98, joint\|joint 7 |
| stage5-cmy8-1200-p2 | rows | 141 | 141 / 0 / 1 / 141, +0.497 (0.090) | 141 / 0 / 1 / 141, +0.497 (0.090) | 141 / 0 / 1 / 141, +0.446 (0.101) | drop\|printer 141 | same |
| stage5-cmy8-1200-p2 | cols | 109 | 107 / 2 / 0 / 88, +0.219 (0.085) | 107 / 2 / 0 / 88, +0.219 (0.085) | 108 / 1 / 1 / 71, +1.179 (0.110) | drop\|printer 96, joint\|joint 11 | same |
| stage5-cmy8-1200-p3 | rows | 141 | 140 / 1 / 1 / 136, +0.540 (0.147) | 140 / 1 / 1 / 136, +0.540 (0.147) | 140 / 1 / 1 / 140, +0.311 (0.142) | drop\|printer 140 | same |
| stage5-cmy8-1200-p3 | cols | 109 | 108 / 1 / 37 / 95, +0.362 (0.117) | 108 / 1 / 37 / 95, +0.362 (0.117) | 108 / 1 / 34 / 95, +0.585 (0.108) | drop\|joint 4, drop\|printer 96, joint\|joint 6, joint\|printer 2 | drop\|joint 5, drop\|printer 96, joint\|joint 5, joint\|printer 2 |
| stage5-cmy8-1200-p4 | rows | 141 | 141 / 0 / 0 / 131, +0.484 (0.139) | 137 / 4 / 0 / 127, +0.478 (0.141) | 137 / 4 / 0 / 133, +0.486 (0.140) | drop\|printer 141 | drop\|printer 137 |
| stage5-cmy8-1200-p4 | cols | 109 | 107 / 2 / 4 / 95, +0.370 (0.082) | 107 / 2 / 4 / 96, +0.371 (0.081) | 107 / 2 / 3 / 80, +0.858 (0.147) | drop\|joint 4, drop\|printer 96, joint\|joint 6, joint\|printer 1 | drop\|joint 4, drop\|printer 97, joint\|joint 6 |
| stage5-cmy8-1200-p5 | rows | 141 | 141 / 0 / 1 / 141, +0.518 (0.100) | 141 / 0 / 1 / 141, +0.518 (0.100) | 141 / 0 / 1 / 141, +0.480 (0.090) | drop\|printer 141 | same |
| stage5-cmy8-1200-p5 | cols | 109 | 109 / 0 / 7 / 95, +0.309 (0.091) | 109 / 0 / 7 / 95, +0.309 (0.091) | 109 / 0 / 7 / 83, +0.987 (0.136) | drop\|printer 98, joint\|joint 11 | same |
| stage5-cmy8-1200-p6 | rows | 141 | 141 / 0 / 0 / 135, +0.509 (0.116) | 138 / 3 / 0 / 132, +0.508 (0.115) | 140 / 1 / 0 / 139, +0.381 (0.134) | drop\|printer 141 | drop\|printer 138 |
| stage5-cmy8-1200-p6 | cols | 109 | 109 / 0 / 2 / 97, +0.323 (0.115) | 109 / 0 / 2 / 97, +0.323 (0.115) | 109 / 0 / 2 / 56, +0.788 (0.577) | drop\|joint 5, drop\|printer 98, joint\|joint 6 | drop\|joint 6, drop\|printer 98, joint\|joint 5 |
| stage5-cmy8-1200-p7 | rows | 141 | 141 / 0 / 0 / 134, +0.557 (0.146) | 139 / 2 / 0 / 133, +0.564 (0.139) | 141 / 0 / 0 / 141, +0.266 (0.143) | drop\|printer 141 | drop\|printer 139 |
| stage5-cmy8-1200-p7 | cols | 109 | 109 / 0 / 7 / 93, +0.357 (0.086) | 109 / 0 / 7 / 93, +0.357 (0.086) | 109 / 0 / 7 / 87, +0.926 (0.126) | drop\|joint 3, drop\|printer 98, joint\|joint 8 | same |

Totals over the 14 scans (found / missed / false / at place of lab):

| axis | port | mean3 | red (T2) |
|---|---|---|---|
| rows | 1972 / 2 / 5 / 1939 of 1974 | 1964 / 10 / 5 / 1932 of 1974 | 1965 / 9 / 5 / 1959 of 1974 |
| cols | 1517 / 9 / 70 / 1298 of 1526 | 1516 / 10 / 70 / 1299 of 1526 | 1518 / 8 / 60 / 1162 of 1526 |

The rows misses of these totals, by what the list holds at the lab's line: for the port, a row joint (`joints_rows`, which compare.py does not read) that score_steps.py at the same threshold (`scores/SCAN.port_lab.spacing.score.json`, `misclassified`) pairs with the lab's printer line, a class confusion compare.py counts as a missed line; for the blind lists, an entry of the list's own `unclassified.rows` within compare.py's pairing threshold of the lab's line (its `why` and the distance px):

| list | rows missed | of them a class confusion (row joint) | of them in the list's unclassified.rows | other | where (scan: lab px -> what) |
|---|---|---|---|---|---|
| port | 2 | 2 | 0 | 0 | 1200-p1: 9144.2 -> row joint at 9143.7; 1200-p3: 13120.4 -> row joint at 13120.6 |
| mean3 | 10 | 0 | 10 | 0 | 1200-p3: 13120.4 -> fixed-position at 13120.6 (0.2); 1200-p4: 3215.3 -> fixed-position at 3214.9 (0.4); 1200-p4: 4804.9 -> fixed-position at 4804.7 (0.2); 1200-p4: 6534.3 -> fixed-position at 6533.9 (0.3); 1200-p4: 11065.0 -> fixed-position at 11064.6 (0.4); 1200-p6: 3772.8 -> fixed-position at 3772.7 (0.2); 1200-p6: 5177.6 -> fixed-position at 5177.7 (0.0); 1200-p6: 11245.4 -> fixed-position at 11245.6 (0.2); 1200-p7: 6928.7 -> fixed-position at 6930.4 (1.7); 1200-p7: 9125.8 -> fixed-position at 9124.7 (1.1) |
| red | 9 | 0 | 9 | 0 | 2400-p5: 1922.7 -> fixed-position at 1940.6 (17.9); 2400-p6: 19102.2 -> fixed-position at 19100.7 (1.5); 2400-p6: 22666.7 -> fixed-position at 22665.6 (1.1); 1200-p3: 13120.4 -> fixed-position at 13120.6 (0.2); 1200-p4: 7016.5 -> fixed-position at 7016.3 (0.2); 1200-p4: 7386.5 -> fixed-position at 7384.8 (1.7); 1200-p4: 7845.5 -> fixed-position at 7843.9 (1.6); 1200-p4: 8748.0 -> fixed-position at 8747.7 (0.3); 1200-p6: 3219.3 -> fixed-position at 3219.3 (0.0) |

The class confusion (measured cls | lab family) summed over the 14 scans; drop\|joint is a joint written as a dropped line (a false 4 px D step at 2400 dpi), joint\|printer a printer line written as a joint:

| axis | port | mean3 | red (T2) |
|---|---|---|---|
| rows | drop\|printer 1972 | drop\|printer 1964 | drop\|printer 1965 |
| cols | drop\|joint 24, drop\|printer 1363, joint\|joint 126, joint\|printer 4 | drop\|joint 28, drop\|printer 1364, joint\|joint 122, joint\|printer 2 | drop\|joint 32, drop\|printer 1365, joint\|joint 119, joint\|printer 2 |

### R2. The joints (scan columns) under compare.py

From the same files, `lines.joints` and `lines.joints_vs_ref` (the reference: per joint the median x over the lab's v2 lists of the other pages at the same dpi, run_all.sh's rule). The lab's joints and the list's (its `joints` block and its cols lines of class joint not deduped) are paired by compare.py's `pair_joints`: greedily nearest first by |dx|, within the column axis's pairing threshold, half the lab's printer spacing (`lines.joints.pair_threshold_px`, its range in the table below). Each cell: found / missed / false / at place (|dx| <= half a lab cell), then the median dx px; "vs ref" the same four counts against the reference.

| scan | lab | port | port vs ref | mean3 | mean3 vs ref | red (T2) | red vs ref |
|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | 11 | 11 / 0 / 0 / 10, +1.220 | 11 / 0 / 0 / 9 | 10 / 1 / 0 / 9, +1.054 | 10 / 1 / 0 / 8 | 10 / 1 / 0 / 9, +1.054 | 10 / 1 / 0 / 8 |
| stage5-cmy8-2400-p2 | 11 | 10 / 1 / 0 / 10, +0.843 | 10 / 1 / 0 / 10 | 10 / 1 / 0 / 10, +0.843 | 10 / 1 / 0 / 10 | 10 / 1 / 0 / 10, +0.830 | 10 / 1 / 0 / 10 |
| stage5-cmy8-2400-p3 | 11 | 10 / 1 / 0 / 10, +0.576 | 10 / 1 / 0 / 10 | 10 / 1 / 0 / 10, +0.576 | 10 / 1 / 0 / 10 | 10 / 1 / 0 / 10, +0.576 | 10 / 1 / 0 / 10 |
| stage5-cmy8-2400-p4 | 11 | 11 / 0 / 0 / 11, +1.088 | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11, +1.088 | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11, +1.088 | 11 / 0 / 0 / 11 |
| stage5-cmy8-2400-p5 | 11 | 11 / 0 / 0 / 11, +0.198 | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11, +0.198 | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11, +0.415 | 11 / 0 / 0 / 11 |
| stage5-cmy8-2400-p6 | 11 | 10 / 1 / 0 / 7, +0.134 | 10 / 1 / 0 / 7 | 9 / 2 / 0 / 6, +0.137 | 9 / 2 / 0 / 6 | 10 / 1 / 0 / 6, +1.173 | 10 / 1 / 0 / 6 |
| stage5-cmy8-2400-p7 | 11 | 8 / 3 / 0 / 5, -1.833 | 8 / 3 / 0 / 6 | 8 / 3 / 0 / 5, -1.833 | 8 / 3 / 0 / 6 | 8 / 3 / 0 / 6, -1.833 | 8 / 3 / 0 / 6 |
| stage5-cmy8-1200-p1 | 11 | 8 / 3 / 4 / 5, +1.056 | 8 / 3 / 4 / 5 | 8 / 3 / 3 / 5, +1.056 | 8 / 3 / 3 / 5 | 5 / 6 / 0 / 3, +0.513 | 5 / 6 / 0 / 3 |
| stage5-cmy8-1200-p2 | 11 | 11 / 0 / 0 / 11, +0.877 | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11, +0.877 | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11, +0.789 | 11 / 0 / 0 / 11 |
| stage5-cmy8-1200-p3 | 11 | 8 / 3 / 18 / 5, +1.070 | 8 / 3 / 18 / 5 | 7 / 4 / 18 / 4, +1.391 | 7 / 4 / 18 / 4 | 7 / 4 / 17 / 3, +2.025 | 7 / 4 / 17 / 3 |
| stage5-cmy8-1200-p4 | 11 | 6 / 5 / 3 / 6, +0.159 | 6 / 5 / 3 / 6 | 6 / 5 / 2 / 6, +0.254 | 6 / 5 / 2 / 6 | 8 / 3 / 1 / 7, +0.552 | 8 / 3 / 1 / 7 |
| stage5-cmy8-1200-p5 | 11 | 11 / 0 / 1 / 10, +0.507 | 11 / 0 / 1 / 10 | 11 / 0 / 1 / 10, +0.469 | 11 / 0 / 1 / 10 | 11 / 0 / 1 / 10, +0.469 | 11 / 0 / 1 / 10 |
| stage5-cmy8-1200-p6 | 11 | 6 / 5 / 1 / 6, +0.256 | 6 / 5 / 1 / 6 | 5 / 6 / 1 / 5, +0.424 | 5 / 6 / 1 / 5 | 4 / 7 / 1 / 4, +0.519 | 4 / 7 / 1 / 4 |
| stage5-cmy8-1200-p7 | 11 | 8 / 3 / 3 / 5, +0.719 | 8 / 3 / 3 / 5 | 8 / 3 / 3 / 5, +0.719 | 8 / 3 / 3 / 5 | 6 / 5 / 2 / 4, +0.659 | 6 / 5 / 2 / 4 |

Totals over the 14 scans: found / missed / false / at place of lab, measured count:

| port | mean3 | red (T2) |
|---|---|---|
| 129 / 25 / 30 / 112 of 154, 159 | 125 / 29 / 28 / 108 of 154, 153 | 122 / 32 / 22 / 105 of 154, 144 |

R1's column confusions in these counts (from the same files: a joint\|printer pair whose joint is unpaired among the joints, a drop\|joint pair whose lab joint is unpaired among the joints); joints pairing threshold px over the 14 scans, min .. max:

| list | joint\|printer pairs (R1) | of them false joints here | drop\|joint pairs (R1) | of them missed joints here | threshold px |
|---|---|---|---|---|---|
| port | 4 | 4 of 30 | 24 | 21 of 25 | 45.2 .. 91.0 |
| mean3 | 2 | 2 of 28 | 28 | 25 of 29 | 45.2 .. 91.0 |
| red | 2 | 2 of 22 | 32 | 29 of 32 | 45.2 .. 91.0 |

### R3. The same lists under score_steps.py's half-cell threshold, both joint axes

From `scores/SCAN.{port_lab,mean3_lab}.cell.score.json` (pairs within half the truth's cell, k = 2; joints apart at place within a quarter cell; the lab's lists carry no row joints). Lines: found / missed / false / at place; joints: found / missed / false / at place of the lab's, measured count.

Unclassified in blind.py: the port writes blind.py's row-axis fixed-position lines (the blind list's `unclassified.rows`) as row joints by construction, and score_steps.py reads a row joint both as a row-axis line and as a row joint, so one detection counted twice against the port. Here every false row-axis line and every unpaired row joint of the port's list that lies within the axis's pairing threshold of an entry of the mean-of-three list's `unclassified.rows` is set apart in its own column and taken out of the port's false counts: the column gives the row-axis lines so set apart (of them row joints) / the row joints so set apart.

| scan | axis | lab lines | port lines | mean3 lines | port joints | mean3 joints | port, unclassified in blind.py: lines (of them row joints) / joints |
|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | 141 | 141 / 0 / 1 / 141 | 141 / 0 / 1 / 141 | 0 / 0 / 0 / 0 of 0, 1 | 0 / 0 / 0 / 0 of 0, 0 | 1 (1) / 1 |
| stage5-cmy8-2400-p1 | cols | 109 | 108 / 1 / 3 / 98 | 107 / 2 / 4 / 98 | 10 / 1 / 1 / 6 of 11, 11 | 9 / 2 / 1 / 5 of 11, 10 | - |
| stage5-cmy8-2400-p2 | rows | 141 | 141 / 0 / 0 / 141 | 141 / 0 / 0 / 141 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-2400-p2 | cols | 109 | 94 / 15 / 14 / 84 | 94 / 15 / 14 / 84 | 10 / 1 / 0 / 9 of 11, 10 | 10 / 1 / 0 / 9 of 11, 10 | - |
| stage5-cmy8-2400-p3 | rows | 141 | 140 / 1 / 1 / 140 | 140 / 1 / 1 / 140 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-2400-p3 | cols | 109 | 97 / 12 / 10 / 87 | 97 / 12 / 10 / 87 | 10 / 1 / 0 / 9 of 11, 10 | 10 / 1 / 0 / 9 of 11, 10 | - |
| stage5-cmy8-2400-p4 | rows | 141 | 141 / 0 / 0 / 141 | 141 / 0 / 0 / 141 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-2400-p4 | cols | 109 | 92 / 17 / 18 / 81 | 91 / 18 / 18 / 80 | 11 / 0 / 0 / 10 of 11, 11 | 11 / 0 / 0 / 10 of 11, 11 | - |
| stage5-cmy8-2400-p5 | rows | 141 | 141 / 0 / 0 / 141 | 141 / 0 / 0 / 141 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-2400-p5 | cols | 109 | 107 / 2 / 3 / 96 | 107 / 2 / 3 / 96 | 11 / 0 / 0 / 9 of 11, 11 | 11 / 0 / 0 / 9 of 11, 11 | - |
| stage5-cmy8-2400-p6 | rows | 141 | 141 / 0 / 0 / 141 | 141 / 0 / 0 / 141 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-2400-p6 | cols | 109 | 104 / 5 / 4 / 97 | 104 / 5 / 4 / 97 | 7 / 4 / 3 / 6 of 11, 10 | 6 / 5 / 3 / 5 of 11, 9 | - |
| stage5-cmy8-2400-p7 | rows | 141 | 141 / 0 / 0 / 141 | 141 / 0 / 0 / 141 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-2400-p7 | cols | 109 | 102 / 7 / 7 / 95 | 102 / 7 / 7 / 95 | 5 / 6 / 3 / 3 of 11, 8 | 5 / 6 / 3 / 3 of 11, 8 | - |
| stage5-cmy8-1200-p1 | rows | 141 | 136 / 5 / 6 / 135 | 136 / 5 / 6 / 136 | 0 / 0 / 1 / 0 of 0, 2 | 0 / 0 / 0 / 0 of 0, 0 | 1 (1) / 1 |
| stage5-cmy8-1200-p1 | cols | 109 | 101 / 8 / 17 / 94 | 102 / 7 / 16 / 95 | 5 / 6 / 7 / 3 of 11, 12 | 5 / 6 / 6 / 3 of 11, 11 | - |
| stage5-cmy8-1200-p2 | rows | 141 | 141 / 0 / 1 / 141 | 141 / 0 / 1 / 141 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-1200-p2 | cols | 109 | 99 / 10 / 8 / 88 | 99 / 10 / 8 / 88 | 11 / 0 / 0 / 8 of 11, 11 | 11 / 0 / 0 / 8 of 11, 11 | - |
| stage5-cmy8-1200-p3 | rows | 141 | 137 / 4 / 5 / 136 | 136 / 5 / 5 / 136 | 0 / 0 / 0 / 0 of 0, 3 | 0 / 0 / 0 / 0 of 0, 0 | 2 (2) / 3 |
| stage5-cmy8-1200-p3 | cols | 109 | 101 / 8 / 44 / 95 | 101 / 8 / 44 / 95 | 5 / 6 / 21 / 4 of 11, 26 | 4 / 7 / 21 / 3 of 11, 25 | - |
| stage5-cmy8-1200-p4 | rows | 141 | 131 / 10 / 10 / 131 | 127 / 14 / 10 / 127 | 0 / 0 / 0 / 0 of 0, 1 | 0 / 0 / 0 / 0 of 0, 0 | 1 (1) / 1 |
| stage5-cmy8-1200-p4 | cols | 109 | 103 / 6 / 8 / 95 | 103 / 6 / 8 / 96 | 6 / 5 / 3 / 4 of 11, 9 | 6 / 5 / 2 / 4 of 11, 8 | - |
| stage5-cmy8-1200-p5 | rows | 141 | 141 / 0 / 1 / 141 | 141 / 0 / 1 / 141 | 0 / 0 / 0 / 0 of 0, 1 | 0 / 0 / 0 / 0 of 0, 0 | 1 (1) / 1 |
| stage5-cmy8-1200-p5 | cols | 109 | 105 / 4 / 11 / 95 | 105 / 4 / 11 / 95 | 10 / 1 / 2 / 6 of 11, 12 | 10 / 1 / 2 / 6 of 11, 12 | - |
| stage5-cmy8-1200-p6 | rows | 141 | 135 / 6 / 6 / 135 | 132 / 9 / 6 / 132 | 0 / 0 / 0 / 0 of 0, 1 | 0 / 0 / 0 / 0 of 0, 0 | 1 (1) / 1 |
| stage5-cmy8-1200-p6 | cols | 109 | 105 / 4 / 6 / 97 | 104 / 5 / 7 / 97 | 6 / 5 / 1 / 6 of 11, 7 | 5 / 6 / 1 / 5 of 11, 6 | - |
| stage5-cmy8-1200-p7 | rows | 141 | 134 / 7 / 7 / 134 | 133 / 8 / 6 / 133 | 0 / 0 / 0 / 0 of 0, 0 | 0 / 0 / 0 / 0 of 0, 0 | 0 (0) / 0 |
| stage5-cmy8-1200-p7 | cols | 109 | 99 / 10 / 17 / 93 | 99 / 10 / 17 / 93 | 5 / 6 / 6 / 5 of 11, 11 | 5 / 6 / 6 / 5 of 11, 11 | - |

Rows over the 14 scans: found / missed / false 1941 / 33 / 38 (port, the unclassified set apart), 1932 / 42 / 37 (mean3); false row joints 1 / 0; set apart as unclassified in blind.py: 7 row-axis lines (7 of them row joints) and 8 row joints.

### R4. The port against the mean-of-three lists

From `checks/agree.json` (check_lists.py agree: the port's list on the blind list's keys, exact; the keys the port adds and those that differ by construction set apart) and `scores/SCAN.port_mean3.{cell,spacing}.score.json` (score_steps.py with the mean-of-three list, blind.py's, as the truth and the port's as the measured list; per axis found / missed / false, column joints found / false; "cell": pairs within half the mean-of-three list's cell on the axis, "spacing": pairs within half the median spacing of its printer lines on the axis).

The last column counts, from the port's notes (`port_verdict.axes.AX.notes`), the two places where the port departs from blind.py by design (section 1 of STEP-TERMS-PLAN): pooled lines merged with a neighbour closer than the pool window, and lattice-frame candidates written in the scan frame by their END slope (30973bca); rows / cols.

Row joints: the port writes blind.py's row-axis fixed-position lines (`unclassified.rows`, "a fixed-position line on the row axis is reported, not inserted") as `joints_rows`, by construction; check_lists.py takes them out before its comparison and their counts must agree (otherwise a difference). score_steps.py reads them, so in the rows columns every false row-axis line of the port within the axis's pairing threshold of an entry of the mean-of-three list's `unclassified.rows` is set apart as unclassified in blind.py and taken out of the false count; the column "rows unclassified in blind.py" gives them, cell / spacing (of them row joints).

| scan | identical on the blind keys | differing leaves | differing lists and lines by class (the other leaves: pitches, counts, the joint lattice, the page affine; `checks/agree.json`) | rows, cell | cols, cell | col joints, cell | rows, spacing | cols, spacing | rows unclassified in blind.py, cell / spacing | lines port / mean3 (rows, cols, joints) | merged; END-slope frame |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | no | 18 | cols list 1, joints list 1; 16 other leaves | 142 / 0 / 0 | 111 / 0 / 0 | 10 / 1 | 142 / 0 / 0 | 111 / 0 / 0 | 1 (1) / 1 (1) | 142, 100, 11 / 142, 101, 10 | 0 / 0; 0 / 1 |
| stage5-cmy8-2400-p2 | yes | 0 | - | 141 / 0 / 0 | 108 / 0 / 0 | 10 / 0 | 141 / 0 / 0 | 108 / 0 / 0 | 0 (0) / 0 (0) | 141, 98, 10 / 141, 98, 10 | 0 / 0; 0 / 0 |
| stage5-cmy8-2400-p3 | yes | 0 | - | 141 / 0 / 0 | 107 / 0 / 0 | 10 / 0 | 141 / 0 / 0 | 107 / 0 / 0 | 0 (0) / 0 (0) | 141, 97, 10 / 141, 97, 10 | 0 / 0; 0 / 0 |
| stage5-cmy8-2400-p4 | no | 11 | cols list 1; 10 other leaves | 141 / 0 / 0 | 109 / 0 / 1 | 11 / 0 | 141 / 0 / 0 | 109 / 0 / 1 | 0 (0) / 0 (0) | 141, 99, 11 / 141, 98, 11 | 0 / 1; 0 / 0 |
| stage5-cmy8-2400-p5 | yes | 0 | - | 141 / 0 / 0 | 110 / 0 / 0 | 11 / 0 | 141 / 0 / 0 | 110 / 0 / 0 | 0 (0) / 0 (0) | 141, 99, 11 / 141, 99, 11 | 0 / 0; 0 / 0 |
| stage5-cmy8-2400-p6 | no | 17 | cols list 1, joints list 1; 15 other leaves | 141 / 0 / 0 | 108 / 0 / 0 | 9 / 1 | 141 / 0 / 0 | 108 / 0 / 0 | 0 (0) / 0 (0) | 141, 98, 10 / 141, 99, 9 | 0 / 0; 0 / 1 |
| stage5-cmy8-2400-p7 | yes | 0 | - | 141 / 0 / 0 | 109 / 0 / 0 | 8 / 0 | 141 / 0 / 0 | 109 / 0 / 0 | 0 (0) / 0 (0) | 141, 101, 8 / 141, 101, 8 | 0 / 0; 0 / 0 |
| stage5-cmy8-1200-p1 | no | 23 | cols list 1, joints list 1, rows list 1; 19 other leaves | 142 / 0 / 0 | 118 / 0 / 0 | 11 / 1 | 142 / 0 / 0 | 118 / 0 / 0 | 1 (1) / 1 (1) | 141, 106, 12 / 142, 107, 11 | 0 / 0; 1 / 1 |
| stage5-cmy8-1200-p2 | yes | 0 | - | 142 / 0 / 0 | 107 / 0 / 0 | 11 / 0 | 142 / 0 / 0 | 107 / 0 / 0 | 0 (0) / 0 (0) | 142, 96, 11 / 142, 96, 11 | 0 / 0; 0 / 0 |
| stage5-cmy8-1200-p3 | no | 12 | cols list 1, joints list 1; 10 other leaves | 141 / 0 / 0 | 145 / 0 / 0 | 25 / 1 | 141 / 0 / 0 | 145 / 0 / 0 | 3 (3) / 3 (3) | 141, 119, 26 / 141, 120, 25 | 0 / 0; 0 / 1 |
| stage5-cmy8-1200-p4 | no | 31 | cols list 1, joints list 1, rows list 1; 27 other leaves | 137 / 0 / 0 | 111 / 0 / 0 | 8 / 1 | 137 / 0 / 0 | 111 / 0 / 0 | 5 (1) / 5 (1) | 141, 102, 9 / 137, 103, 8 | 4 / 0; 0 / 2 |
| stage5-cmy8-1200-p5 | no | 12 | joints joint 1; 5 other leaves | 142 / 0 / 0 | 116 / 0 / 0 | 12 / 0 | 142 / 0 / 0 | 116 / 0 / 0 | 1 (1) / 1 (1) | 142, 104, 12 / 142, 104, 12 | 0 / 0; 0 / 1 |
| stage5-cmy8-1200-p6 | no | 31 | cols list 1, joints list 1, rows list 1; 27 other leaves | 138 / 0 / 0 | 110 / 1 / 1 | 6 / 1 | 138 / 0 / 0 | 111 / 0 / 0 | 4 (1) / 4 (1) | 141, 104, 7 / 138, 105, 6 | 3 / 0; 0 / 1 |
| stage5-cmy8-1200-p7 | no | 10 | rows list 1; 8 other leaves | 139 / 0 / 1 | 116 / 0 / 0 | 11 / 0 | 139 / 0 / 0 | 116 / 0 / 0 | 1 (0) / 2 (0) | 141, 105, 11 / 139, 105, 11 | 2 / 0; 0 / 0 |

### R4b. Where the port and the mean-of-three lists differ, line by line

From `scores/SCAN.port_mean3.cell.score.json` (the mean-of-three list as the truth, pairs within half its cell): per axis the mean-of-three lines the port does not have (the line's cls at its median position px, score_steps.py's), the port's lines the mean-of-three list does not have, the pairs whose class differs (the mean-of-three line's own cls -> the port's, at the mean-of-three line's median position px; the scorer's family and the line's id in brackets), and the column / row joints unpaired on either side. A port row-axis line or row joint within the pairing threshold of an entry of the mean-of-three list's `unclassified.rows` is marked [unclassified in blind.py: its why]. Scans with identical lists are left out.

| scan | axis | only in mean3 | only in the port | class changed (mean3 -> port) | joints only in mean3 / only in the port px |
|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | - | joint at 25154.9 [unclassified in blind.py: fixed-position] | - | - / 25154.9 [unclassified in blind.py: fixed-position] |
| stage5-cmy8-2400-p1 | cols | - | - | drop -> joint at 1563.0 px [printer 4] | - / 1560.8 |
| stage5-cmy8-2400-p4 | cols | - | drop at 1986.5 | - | - / - |
| stage5-cmy8-2400-p6 | cols | - | - | drop -> joint at 1562.0 px [printer 3] | - / 1558.7 |
| stage5-cmy8-1200-p1 | rows | - | joint at 12575.6 [unclassified in blind.py: fixed-position] | drop -> joint at 9145.4 px [printer 93] | - / 9143.7, 12575.6 [unclassified in blind.py: fixed-position] |
| stage5-cmy8-1200-p1 | cols | - | - | drop -> joint at 3059.5 px [printer 31] | - / 3058.1 |
| stage5-cmy8-1200-p3 | rows | - | joint at 466.5 [unclassified in blind.py: fixed-position]; joint at 12575.1 [unclassified in blind.py: fixed-position]; joint at 13120.6 [unclassified in blind.py: fixed-position] | - | - / 466.5 [unclassified in blind.py: fixed-position], 12575.1 [unclassified in blind.py: fixed-position], 13120.6 [unclassified in blind.py: fixed-position] |
| stage5-cmy8-1200-p3 | cols | - | - | drop -> joint at 1645.6 px [printer 14] | - / 1644.6 |
| stage5-cmy8-1200-p4 | rows | - | drop at 3215.8 [unclassified in blind.py: fixed-position]; drop at 4805.4 [unclassified in blind.py: fixed-position]; drop at 6534.6 [unclassified in blind.py: fixed-position]; drop at 11065.5 [unclassified in blind.py: fixed-position]; joint at 13492.8 [unclassified in blind.py: fixed-position] | - | - / 13492.8 [unclassified in blind.py: fixed-position] |
| stage5-cmy8-1200-p4 | cols | - | - | drop -> joint at 9352.7 px [printer 100] | - / 9353.6 |
| stage5-cmy8-1200-p5 | rows | - | joint at 12583.5 [unclassified in blind.py: fixed-position] | - | - / 12583.5 [unclassified in blind.py: fixed-position] |
| stage5-cmy8-1200-p6 | rows | - | drop at 3773.0 [unclassified in blind.py: fixed-position]; drop at 5178.3 [unclassified in blind.py: fixed-position]; drop at 11246.2 [unclassified in blind.py: fixed-position]; joint at 13496.8 [unclassified in blind.py: fixed-position] | - | - / 13496.8 [unclassified in blind.py: fixed-position] |
| stage5-cmy8-1200-p6 | cols | drop at 779.6 | joint at 779.8 | - | - / 779.8 |
| stage5-cmy8-1200-p7 | rows | - | drop at 6925.7; drop at 9126.0 [unclassified in blind.py: fixed-position] | - | - / - |

### R4c. The differences against the port's notes, by position

For each scan R4b leaves in: every position R4b prints, and the x px of every port joint that check_lists.py finds differing in value only (`checks/agree.json`, `joints.lines.N.*`), grouped per axis into sites (positions within the axis's pairing threshold of R4b, half the mean-of-three list's cell, of each other are one site: a port joint paired with a mean-of-three line is printed twice, as a class change and as a joint only in the port). A site is matched to the END-slope frame when one of its positions lies within that threshold of a px the port's note gives for a lattice-frame candidate it wrote in the scan frame by its END slope; else to an entry of the mean-of-three list's `unclassified.rows` or `unclassified.cols` on the axis within the threshold (its entries counted in their own column); else it is unmatched. The merge's note carries a count and no px, so the merge can be tied to a site by count only (merged: the note's count on the axis). The other leaves of `checks/agree.json` (pitches, counts, the joint lattice, the page affine) are assigned to an axis by their key (pitch.AX, AX.*, joints.* to cols, joints_rows to rows, page_affine_cells_to_px and page_pitch_px by their index) and attributed to the END-slope frame where that axis has a matched site, else to the merge where that axis has a merge count, else to nothing.

| scan | axis | END-slope note px | sites | at an END-slope px | entries of the mean-of-three list's unclassified.AX | at one of them (the port's kinds) | unmatched (px) | sites that are a port drop line only | merged | other differing keys of the axis (R4's other leaves; joints_rows where its count differs) | attributed to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | - | 1 | 0 | 25 | 1 (row joint 1) | 0 | 0 | 0 | 0 | - |
| stage5-cmy8-2400-p1 | cols | 1562.0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 16 | the END-slope frame |
| stage5-cmy8-2400-p4 | cols | - | 1 | 0 | 0 | 0 | 1 (1986.5) | 1 | 1 | 10 | the merge (by count) |
| stage5-cmy8-2400-p6 | cols | 1559.0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 15 | the END-slope frame |
| stage5-cmy8-1200-p1 | rows | 9144.3 | 2 | 1 | 29 | 1 (row joint 1) | 0 | 0 | 0 | 10 | the END-slope frame |
| stage5-cmy8-1200-p1 | cols | 3058.6 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 10 | the END-slope frame |
| stage5-cmy8-1200-p3 | rows | - | 3 | 0 | 31 | 3 (row joint 3) | 0 | 0 | 0 | 0 | - |
| stage5-cmy8-1200-p3 | cols | 1644.9 | 1 | 1 | 7 | 0 | 0 | 0 | 0 | 10 | the END-slope frame |
| stage5-cmy8-1200-p4 | rows | - | 5 | 0 | 31 | 5 (line 4, row joint 1) | 0 | 4 | 4 | 11 | the merge (by count) |
| stage5-cmy8-1200-p4 | cols | 8555.5, 9353.6 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 17 | the END-slope frame |
| stage5-cmy8-1200-p5 | rows | - | 1 | 0 | 22 | 1 (row joint 1) | 0 | 0 | 0 | 0 | - |
| stage5-cmy8-1200-p5 | cols | 8555.8 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 5 | the END-slope frame |
| stage5-cmy8-1200-p6 | rows | - | 4 | 0 | 35 | 4 (line 3, row joint 1) | 0 | 3 | 3 | 11 | the merge (by count) |
| stage5-cmy8-1200-p6 | cols | 778.8 | 1 | 1 | 5 | 0 | 0 | 0 | 0 | 17 | the END-slope frame |
| stage5-cmy8-1200-p7 | rows | - | 2 | 0 | 37 | 1 (line 1) | 1 (6925.7) | 2 | 2 | 9 | the merge (by count) |

### R5. The port on healthy captures

From `scores/healthy.json` (the port's lists `lists/NAME.port.lines.json`, counted: every line and joint on a healthy capture is false). Lines rows / cols; joints on the column axis / row axis; measured: the profile's `measured` and each axis's; declared: the row's declared-pitch check applied after the fact (plugins/steps.py `held_to_declared`, 15 %); net: the axis's net sign. Reasons in R6.

| capture | group | dpi | k | planes | lines rows / cols | joints cols / rows | lines and joints by kind | measured: profile, rows, cols | declared check | net rows / cols |
|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1-reinserted | twin | 2400 | 2 | 3 | 0 / 2 | 1 / 1 | cols drop/line 1, drop/line_with_joint 1; joints ?/joint 1; row joints ?/joint 1 | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-2400-p2-reinserted | twin | 2400 | 2 | 3 | 0 / 0 | 0 / 0 | none | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-2400-p3-reinserted | twin | 2400 | 2 | 3 | 0 / 2 | 0 / 0 | cols drop/line 2 | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-2400-p4-reinserted | twin | 2400 | 2 | 3 | 0 / 1 | 0 / 0 | cols drop/line 1 | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-2400-p5-reinserted | twin | 2400 | 2 | 3 | 0 / 2 | 1 / 0 | cols drop/line 2; joints ?/joint 1 | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-2400-p6-reinserted | twin | 2400 | 2 | 3 | 0 / 0 | 0 / 1 | row joints ?/joint 1 | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-2400-p7-reinserted | twin | 2400 | 2 | 3 | 0 / 4 | 0 / 0 | cols drop/line 4 | True, True, True | True (declared cell 8.000 px) | 0 / 0 |
| stage5-cmy8-1200-p1-reinserted | twin | 1200 | 2 | 3 | 0 / 12 | 7 / 1 | cols drop/line 7, drop/line_with_joint 5; joints ?/joint 7; row joints ?/joint 1 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| stage5-cmy8-1200-p2-reinserted | twin | 1200 | 2 | 3 | 0 / 1 | 0 / 0 | cols drop/line 1 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| stage5-cmy8-1200-p3-reinserted | twin | 1200 | 2 | 3 | 1 / 28 | 4 / 2 | rows drop/line_with_joint 1; cols drop/line 28; joints ?/joint 4; row joints ?/joint 2 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| stage5-cmy8-1200-p4-reinserted | twin | 1200 | 2 | 3 | 2 / 6 | 3 / 1 | rows drop/line 1, drop/line_with_joint 1; cols drop/line 4, drop/line_with_joint 2; joints ?/joint 3; row joints ?/joint 1 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| stage5-cmy8-1200-p5-reinserted | twin | 1200 | 2 | 3 | 0 / 4 | 4 / 1 | cols drop/line 1, drop/line_with_joint 3; joints ?/joint 4; row joints ?/joint 1 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| stage5-cmy8-1200-p6-reinserted | twin | 1200 | 2 | 3 | 1 / 9 | 6 / 0 | rows drop/line 1; cols drop/line 3, drop/line_with_joint 6; joints ?/joint 6 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| stage5-cmy8-1200-p7-reinserted | twin | 1200 | 2 | 3 | 1 / 12 | 5 / 1 | rows drop/line 1; cols drop/line 8, drop/line_with_joint 4; joints ?/joint 5; row joints ?/joint 1 | True, True, True | True (declared cell 4.000 px) | 0 / 0 |
| k-stage4-90pct-540 | ab | 540 | 3 | 1 | 0 / 0 | 0 / 0 | none | False, False, False | False (declared cell 2.700 px) | 0 / 0 |
| k-stage4-100pct-600 | ab | 600 | 3 | 1 | 2 / 11 | 4 / 2 | rows drop/line 1, drop/line_with_joint 1; cols drop/line 9, drop/line_with_joint 2; joints ?/joint 4; row joints ?/joint 2 | True, True, True | True (declared cell 3.000 px) | 0 / 1 |
| k-e048-a-strips-2400-1 | ab | 2400 | 2 | 1 | 0 / 0 | 0 / 0 | none | False, False, False | False (declared cell 8.000 px) | 0 / 0 |
| k-e048-a-strips-2400-2 | ab | 2400 | 2 | 1 | 0 / 0 | 0 / 0 | none | False, True, False | False (declared cell 8.000 px) | 0 / 0 |
| cmy-e048-d-600-whole | ab | 600 | 2 | 3 | 0 / 0 | 0 / 0 | none | False, False, False | False (declared cell 2.000 px) | 0 / 0 |
| cmy-e048-d-2400-1 | ab | 2400 | 2 | 3 | 0 / 0 | 0 / 0 | none | False, False, True | False (declared cell 8.000 px) | 0 / 0 |

Over the 20 healthy captures with a list: 101 lines and 45 joints, all false.

By group (captures; measured True on both axes; lines rows / cols; joints cols / rows):

| group | dpi | captures | both axes measured | lines rows / cols | joints cols / rows |
|---|---|---|---|---|---|
| twin | 2400 | 7 | 7 | 0 / 11 | 2 / 2 |
| twin | 1200 | 7 | 7 | 5 / 72 | 29 / 6 |
| ab | 2400 | 3 | 0 | 0 / 0 | 0 / 0 |
| ab | 600 | 2 | 1 | 2 / 11 | 4 / 2 |
| ab | 540 | 1 | 0 | 0 / 0 | 0 / 0 |

### R5b. Where the port puts joints on healthy captures

From the same lists: the column joints' x px and the row joints' y px (`joints.lines[].x_px`, `joints_rows.lines[].x_px`, which carries the row position), sorted; the twins' px are the twin's, after the lab's insertions (in the untouched scan's px: R5c).

| capture | column joints x px | row joints y px |
|---|---|---|
| stage5-cmy8-2400-p1-reinserted | 5107.8 | 10743.0 |
| stage5-cmy8-2400-p5-reinserted | 5116.0 | - |
| stage5-cmy8-2400-p6-reinserted | - | 10739.9 |
| stage5-cmy8-1200-p1-reinserted | 3446.4, 4330.1, 5207.8, 5484.5, 6101.5, 8751.3, 9669.6 | 10244.5 |
| stage5-cmy8-1200-p3-reinserted | 2551.8, 4303.4, 5205.8, 6090.7 | 463.8, 8670.8 |
| stage5-cmy8-1200-p4-reinserted | 7862.8, 9629.9, 9636.1 | 11477.5 |
| stage5-cmy8-1200-p5-reinserted | 428.3, 4548.6, 5863.8, 6969.8 | 7954.8 |
| stage5-cmy8-1200-p6-reinserted | 487.3, 3442.8, 5208.9, 6093.7, 6983.0, 7867.5 | - |
| stage5-cmy8-1200-p7-reinserted | 3442.4, 4319.8, 6101.0, 7966.8, 9637.8 | 9851.7 |
| k-stage4-100pct-600 | 130.7, 4278.5, 4710.4, 4743.7 | 100.4, 6481.1 |

### R5c. The twins' false findings mapped back to the scan's px

From `checks/twin-sites.json` (twin_sites.py): every line and joint of the port's list of a twin (all false), each of its points taken from the twin's px to the untouched scan's by the lab's own source map (the warp that made the twin, as its sidecar `scratch/typed-11-11/SCAN-reinserted.tiff.json` names the list: rows first, the n-th row line inserting round(n w) - round((n - 1) w) px, then the columns, a printer line the same with its axis's w, a joint its `width_px`, round(loss_px); w = the list's `w_px_per_dot`, half the device pitch; reinsert_lines_v2.py through repair.py, the twin of 2400-p7 by the v1 warp of reinsert_lines.py from a list whose 11 wandering column lines are its joints), so the px the lab inserted before each point are subtracted; then set against that list's lines and joints on the finding's axis, the median distance over the finding's points: at a reinserted line (the nearest printer line within half a cell, w), at a joint (else the nearest joint within half a cell), or neither. Lines: the port's rows and cols lines; joints: its column and row joints (a line with a joint on it and its joint are both counted). The check: 300 random scan px forward through the lab's `Lines.forward` and back through the twin's source map, on themselves.

| twin | warp | lines: at a reinserted line / at a joint / neither | joints: at a reinserted line / at a joint / neither | the scan px of the findings at a site (kind, nearest lab item, distance px) | check: back on themselves |
|---|---|---|---|---|---|
| stage5-cmy8-2400-p1-reinserted | v2 | 1 / 0 / 1 | 1 / 0 / 1 | cols 5011.0 (cols[21], 1.0); joints 5011.0 (cols[21], 1.0) | 300 of 300 |
| stage5-cmy8-2400-p2-reinserted | v2 | 0 / 0 / 0 | 0 / 0 / 0 | - | 300 of 300 |
| stage5-cmy8-2400-p3-reinserted | v2 | 0 / 0 / 2 | 0 / 0 / 0 | - | 300 of 300 |
| stage5-cmy8-2400-p4-reinserted | v2 | 0 / 0 / 1 | 0 / 0 / 0 | - | 300 of 300 |
| stage5-cmy8-2400-p5-reinserted | v2 | 0 / 0 / 2 | 0 / 1 / 0 | joints 5018.6 (joints[2], 2.8) | 300 of 300 |
| stage5-cmy8-2400-p6-reinserted | v2 | 0 / 0 / 0 | 1 / 0 / 0 | joints_rows 10532.4 (rows[51], 1.0) | 300 of 300 |
| stage5-cmy8-2400-p7-reinserted | v1 | 1 / 0 / 3 | 0 / 0 / 0 | cols 9136.6 (cols[49], 3.1) | 300 of 300 |
| stage5-cmy8-1200-p1-reinserted | v2 | 1 / 1 / 10 | 2 / 1 / 5 | cols 5364.3 (cols[53], 0.6); cols 5961.5 (joints[6], 2.0); joints 5364.2 (cols[53], 0.5); joints 5962.5 (joints[6], 1.0); joints_rows 10038.5 (rows[103], 0.7) | 300 of 300 |
| stage5-cmy8-1200-p2-reinserted | v2 | 0 / 0 / 1 | 0 / 0 / 0 | - | 300 of 300 |
| stage5-cmy8-1200-p3-reinserted | v2 | 2 / 1 / 26 | 1 / 1 / 4 | rows 8496.6 (rows[86], 0.8); cols 4559.8 (cols[44], 1.2); cols 5963.3 (joints[6], 1.9); joints 2505.6 (joints[2], 1.9); joints_rows 8496.6 (rows[86], 0.9) | 300 of 300 |
| stage5-cmy8-1200-p4-reinserted | v2 | 1 / 2 / 5 | 1 / 1 / 2 | rows 11242.5 (rows[116], 0.8); cols 5961.7 (joints[6], 1.5); cols 7690.0 (joints[8], 1.6); joints 7689.9 (joints[8], 1.7); joints_rows 11242.5 (rows[116], 0.8) | 300 of 300 |
| stage5-cmy8-1200-p5-reinserted | v2 | 0 / 0 / 4 | 0 / 0 / 5 | - | 300 of 300 |
| stage5-cmy8-1200-p6-reinserted | v2 | 0 / 4 / 6 | 0 / 4 / 2 | cols 3372.0 (joints[3], 1.8); cols 5099.4 (joints[5], 1.8); cols 5962.9 (joints[6], 1.6); cols 6828.5 (joints[7], 1.6); joints 3372.0 (joints[3], 1.8); joints 5099.4 (joints[5], 1.8); joints 5962.9 (joints[6], 1.6); joints 6828.7 (joints[7], 1.7) | 300 of 300 |
| stage5-cmy8-1200-p7-reinserted | v2 | 1 / 3 / 9 | 2 / 3 / 1 | cols 4233.7 (joints[4], 1.4); cols 5961.6 (joints[6], 1.6); cols 7789.4 (cols[79], 0.5); cols 9421.0 (joints[10], 1.6); joints 3370.2 (joints[3], 1.5); joints 4233.7 (joints[4], 1.4); joints 7789.4 (cols[79], 0.5); joints 9421.0 (joints[10], 1.6); joints_rows 9652.3 (rows[99], 0.7) | 300 of 300 |
| total | | 7 / 11 / 70 | 8 / 11 / 20 | | |

The same findings by the distance to the nearest lab item of either kind, in lab cells (half a cell is the rule above):

| findings | <= 0.5 | 0.5 .. 1.0 | 1.0 .. 1.5 | 1.5 .. 2.0 | > 2.0 |
|---|---|---|---|---|---|
| lines | 18 | 15 | 19 | 3 | 33 |
| joints | 19 | 8 | 6 | 0 | 6 |

### R6. The verdicts' reasons on healthy captures

From `scores/healthy.json`: per capture and axis the axis's `reason` (empty when measured), its `net_reason`, the device pitch px, and the declared check's reason where it refused.

| capture | axis | device pitch px | reason | net reason | declared check |
|---|---|---|---|---|---|
| stage5-cmy8-2400-p1-reinserted | rows | 8.0226 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p1-reinserted | cols | 8.0489 | - | no net shift: the plain line lies within the main lobe (7.72e-04) of the device line | - |
| stage5-cmy8-2400-p2-reinserted | rows | 8.0111 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p2-reinserted | cols | 8.0215 | - | no net shift: the plain line lies within the main lobe (7.70e-04) of the device line | - |
| stage5-cmy8-2400-p3-reinserted | rows | 8.0147 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p3-reinserted | cols | 8.0482 | - | no net shift: the plain line lies within the main lobe (7.72e-04) of the device line | - |
| stage5-cmy8-2400-p4-reinserted | rows | 8.0123 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p4-reinserted | cols | 8.0171 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.83); the sign is the content's to read | - |
| stage5-cmy8-2400-p5-reinserted | rows | 8.0171 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p5-reinserted | cols | 8.0547 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.72); the sign is the content's to read | - |
| stage5-cmy8-2400-p6-reinserted | rows | 8.0091 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p6-reinserted | cols | 8.0131 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p7-reinserted | rows | 8.0080 | - | no line on the axis carries a sign | - |
| stage5-cmy8-2400-p7-reinserted | cols | 8.0234 | - | no net shift: the plain line lies within the main lobe (7.70e-04) of the device line | - |
| stage5-cmy8-1200-p1-reinserted | rows | 4.0067 | - | no line on the axis carries a sign | - |
| stage5-cmy8-1200-p1-reinserted | cols | 4.0181 | - | no net shift: the plain line lies within the main lobe (7.71e-04) of the device line | - |
| stage5-cmy8-1200-p2-reinserted | rows | 4.0034 | - | no line on the axis carries a sign | - |
| stage5-cmy8-1200-p2-reinserted | cols | 4.0090 | - | no net shift: the plain line lies within the main lobe (7.69e-04) of the device line | - |
| stage5-cmy8-1200-p3-reinserted | rows | 4.0081 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.69); the sign is the content's to read | - |
| stage5-cmy8-1200-p3-reinserted | cols | 4.0204 | - | no net shift: the plain line lies within the main lobe (7.71e-04) of the device line | - |
| stage5-cmy8-1200-p4-reinserted | rows | 4.0048 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.48); the sign is the content's to read | - |
| stage5-cmy8-1200-p4-reinserted | cols | 4.0046 | - | no net shift: the plain line lies within the main lobe (7.68e-04) of the device line | - |
| stage5-cmy8-1200-p5-reinserted | rows | 4.0083 | - | no line on the axis carries a sign | - |
| stage5-cmy8-1200-p5-reinserted | cols | 4.0228 | - | no net shift: the plain line lies within the main lobe (7.72e-04) of the device line | - |
| stage5-cmy8-1200-p6-reinserted | rows | 4.0043 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.68); the sign is the content's to read | - |
| stage5-cmy8-1200-p6-reinserted | cols | 4.0100 | - | no net shift: the plain line lies within the main lobe (7.69e-04) of the device line | - |
| stage5-cmy8-1200-p7-reinserted | rows | 4.0055 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.60); the sign is the content's to read | - |
| stage5-cmy8-1200-p7-reinserted | cols | 4.0088 | - | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.60); the sign is the content's to read | - |
| k-stage4-90pct-540 | rows | nan | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (2.716 px) by 11.2% in the median pass-1 band (to 3.000 px), more than 10% | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (2.716 px) by 11.2% in the median pass-1 band (to 3.000 px), more than 10% | - |
| k-stage4-90pct-540 | cols | nan | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (2.709 px) by 11.4% in the median pass-1 band (to 3.018 px), more than 10% | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (2.709 px) by 11.4% in the median pass-1 band (to 3.018 px), more than 10% | - |
| k-stage4-100pct-600 | rows | 3.0072 | - | no net shift: the plain line lies within the main lobe (8.57e-04) of the device line | - |
| k-stage4-100pct-600 | cols | 3.0110 | - | the mean lattice is finer than the device lattice | - |
| k-e048-a-strips-2400-1 | rows | nan | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (19.060 px) by 10.6% in the median pass-1 band (to 17.986 px), more than 10% | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (19.060 px) by 10.6% in the median pass-1 band (to 17.986 px), more than 10% | - |
| k-e048-a-strips-2400-1 | cols | nan | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (18.424 px) by 13.2% in the median pass-1 band (to 15.398 px), more than 10% | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (18.424 px) by 13.2% in the median pass-1 band (to 15.398 px), more than 10% | - |
| k-e048-a-strips-2400-2 | rows | 8.2746 | - | no line on the axis carries a sign | - |
| k-e048-a-strips-2400-2 | cols | nan | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (16.796 px) by 11.3% in the median pass-1 band (to 14.209 px), more than 10% | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (16.796 px) by 11.3% in the median pass-1 band (to 14.209 px), more than 10% | - |
| cmy-e048-d-600-whole | rows | nan | no lattice line: the plain line stands 5.6 times over its spectrum's median in the median pass-1 band, under 10 | no lattice line: the plain line stands 5.6 times over its spectrum's median in the median pass-1 band, under 10 | - |
| cmy-e048-d-600-whole | cols | nan | no lattice line: the plain line stands 6.0 times over its spectrum's median in the median pass-1 band, under 10 | no lattice line: the plain line stands 6.0 times over its spectrum's median in the median pass-1 band, under 10 | - |
| cmy-e048-d-2400-1 | rows | nan | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (19.868 px) by 10.7% in the median pass-1 band (to 16.989 px), more than 10% | the k-th power profile does not hold the lattice's phase: its refinement left the plain line (19.868 px) by 10.7% in the median pass-1 band (to 16.989 px), more than 10% | - |
| cmy-e048-d-2400-1 | cols | 8.7928 | - | no line on the axis carries a sign | - |

### R6b. The net-shift verdict on the untouched scans beside the twins

From the port's lists of the 14 untouched scans (`lists/SCAN.port.lines.json`, `port_verdict.axes.AX`) and of their twins (`scores/healthy.json`, as R6): per axis the axis's `measured`, its `net_sign` and its `net_reason`; the stepped scan first, its twin beside it.

| scan | axis | untouched: measured, net sign | untouched: net reason | twin: measured, net sign | twin: net reason |
|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.65); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p1 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.67); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.72e-04) of the device line |
| stage5-cmy8-2400-p2 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.52); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p2 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.58); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.70e-04) of the device line |
| stage5-cmy8-2400-p3 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.62); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p3 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.51); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.72e-04) of the device line |
| stage5-cmy8-2400-p4 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.52); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p4 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.53); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.83); the sign is the content's to read |
| stage5-cmy8-2400-p5 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.44); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p5 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.64); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.72); the sign is the content's to read |
| stage5-cmy8-2400-p6 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.55); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p6 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.53); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p7 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.58); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-2400-p7 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.48); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.70e-04) of the device line |
| stage5-cmy8-1200-p1 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.65); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-1200-p1 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.52); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.71e-04) of the device line |
| stage5-cmy8-1200-p2 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.44); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-1200-p2 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.58); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.69e-04) of the device line |
| stage5-cmy8-1200-p3 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.67); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.69); the sign is the content's to read |
| stage5-cmy8-1200-p3 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.52); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.71e-04) of the device line |
| stage5-cmy8-1200-p4 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.54); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.48); the sign is the content's to read |
| stage5-cmy8-1200-p4 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.48); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.68e-04) of the device line |
| stage5-cmy8-1200-p5 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.63); the sign is the content's to read | True, 0 | no line on the axis carries a sign |
| stage5-cmy8-1200-p5 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.52); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.72e-04) of the device line |
| stage5-cmy8-1200-p6 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.60); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.68); the sign is the content's to read |
| stage5-cmy8-1200-p6 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.52); the sign is the content's to read | True, 0 | no net shift: the plain line lies within the main lobe (7.69e-04) of the device line |
| stage5-cmy8-1200-p7 | rows | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.65); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.60); the sign is the content's to read |
| stage5-cmy8-1200-p7 | cols | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.49); the sign is the content's to read | True, 0 | every line steps half a cell (k = 2): a dropped and a repeated schedule give the plain spectrum one line pair (mirror ratio 0.60); the sign is the content's to read |

Axes with a net sign (non-zero): 0 of 28 untouched, 0 of 28 twins. The net reasons by their opening words: untouched every line steps half a cell 28; twins every line steps half a cell 7, no line on the axis carries a sign 11, no net shift 10.

### R7. The port's cost per capture, by dpi and planes

From the `timing` block of every `lists/NAME.port.lines.json`: measure_profile alone, serial (OMP_NUM_THREADS=1), wall and cpu (user + system) of the child process, peak RSS of the child; the sha256 and the list's writing are outside. Up to four captures ran at once (RUN.md), so the wall carries their contention; the cpu less so. median (min .. max).

Band stages: the time inside `_axis.run_bands` (both passes, both axes); the rest: the wall minus it (the pools, the tracks, the per-line measurement and the sign's reader, serial).

The ab rows are split by planes and by the profile's and each axis's measured flag (profile; rows, cols): an axis refused at pass 1 runs no pass 2, so a refused run's cost is not that of a measured profile; the pass-2 column: the band stages of `timing.band_stage_s` named pass 2 in the group's runs.

| dpi | planes | group | measured: profile; rows, cols | captures | px (h x w, median) | wall s | cpu s | band stages s | the rest s | peak RSS GiB | pass-2 stages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2400 | 1 | ab | False; False, False | 1 | 28064 x 20416 | 12 (12 .. 12) | 11 (11 .. 11) | 12 (12 .. 12) | 0 (0 .. 0) | 1.00 (1.00 .. 1.00) | none |
| 2400 | 1 | ab | False; True, False | 1 | 28064 x 20416 | 48 (48 .. 48) | 46 (46 .. 46) | 46 (46 .. 46) | 1 (1 .. 1) | 1.10 (1.10 .. 1.10) | rows pass 2 |
| 2400 | 3 | ab | False; False, True | 1 | 28064 x 20416 | 93 (93 .. 93) | 93 (93 .. 93) | 90 (90 .. 90) | 3 (3 .. 3) | 2.28 (2.28 .. 2.28) | cols pass 2 |
| 2400 | 3 | twin | True; True, True | 7 | 28629 x 20847 | 242 (234 .. 259) | 232 (225 .. 249) | 228 (222 .. 231) | 14 (12 .. 29) | 2.40 (2.38 .. 2.40) | cols pass 2, rows pass 2 |
| 2400 | 3 | untouched | True; True, True | 7 | 28064 x 20416 | 354 (322 .. 373) | 353 (320 .. 371) | 209 (179 .. 220) | 150 (133 .. 165) | 2.35 (2.35 .. 2.37) | cols pass 2, rows pass 2 |
| 1200 | 3 | twin | True; True, True | 7 | 14315 x 10426 | 120 (98 .. 171) | 119 (97 .. 170) | 72 (70 .. 73) | 48 (27 .. 99) | 0.88 (0.86 .. 0.89) | cols pass 2, rows pass 2 |
| 1200 | 3 | untouched | True; True, True | 7 | 14032 x 10208 | 264 (220 .. 316) | 263 (220 .. 315) | 73 (70 .. 75) | 194 (149 .. 243) | 0.88 (0.85 .. 0.89) | cols pass 2, rows pass 2 |
| 600 | 1 | ab | True; True, True | 1 | 7016 x 5104 | 26 (26 .. 26) | 26 (26 .. 26) | 15 (15 .. 15) | 11 (11 .. 11) | 0.27 (0.27 .. 0.27) | cols pass 2, rows pass 2 |
| 600 | 3 | ab | False; False, False | 1 | 7016 x 5104 | 6 (6 .. 6) | 6 (6 .. 6) | 6 (6 .. 6) | 0 (0 .. 0) | 0.38 (0.38 .. 0.38) | none |
| 540 | 1 | ab | False; False, False | 1 | 7016 x 5104 | 7 (7 .. 7) | 6 (6 .. 6) | 7 (7 .. 7) | 0 (0 .. 0) | 0.29 (0.29 .. 0.29) | none |

### R8. The steps row inside the one decode record

From `scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/events.jsonl` (the stepped decode of page 7 at 2400 dpi, tree 1ad387ee, 8 workers): every JobDone of plugin `steps`, its cpu_s (the thread-time meter); beside it the port's page-7 run of this measurement (alone on the machine but for the mean-of-three reproduction, RUN.md).

| source | jobs | cpu s | wall s |
|---|---|---|---|
| decode record, subject 4c0d2a128a15 | 1 | 254.6 | - |
| this measurement, stage5-cmy8-2400-p7 | 1 | 331.3 | 338.5 |

### R9. The runs

From `runs-*.json` (run_port.py: each child's rc, its wall with the read and the sha256, the 15-minute cap).

| set | procs | captures | rc != 0 | timed out | set wall s |
|---|---|---|---|---|---|
| main | 4 | 33 | 1 | 0 | 1744 |
| p7 | 1 | 1 | 0 | 0 | 341 |
| rerun-shear | 1 | 1 | 0 | 0 | 95 |

### D. The two bars, in numbers

Sentences printed by tables.py from the tables above.

- Equal lists: the port's list is identical to the mean-of-three list on the blind list's keys on 5 of 14 scans (stage5-cmy8-2400-p2, stage5-cmy8-2400-p3, stage5-cmy8-2400-p5, stage5-cmy8-2400-p7, stage5-cmy8-1200-p2). Each of the other 9 carries at least one of the port's two designed departures in its notes: 9 of 9; the identical ones carry none: 5 of 5 (R4).
- By position (R4c): of the 26 sites where the lists differ, 8 lie at a px of the port's END-slope note; 16 at an entry of the mean-of-three list's unclassified lists (16 on the rows, 0 on the columns; 8 of them row joints, which the port writes there by construction, the other 8 port drop lines); 2 unmatched (2400-p4 cols 1986.5, its axis's unclassified list holding 0 entries; 1200-p7 rows 6925.7, its axis's unclassified list holding 37 entries). The merge's note gives counts only: on the 4 axes with a merge count, count / sites that are a port drop line only: 2400-p4 cols 1 / 1; 1200-p4 rows 4 / 4; 1200-p6 rows 3 / 3; 1200-p7 rows 2 / 2. The other differing keys by attribution: the END-slope frame 100, the merge (by count) 41.
- Rows against the lab under compare.py, over the 14 scans: found 1972 (port), 1964 (mean3), 1965 (red) of 1974; false 5 / 5 / 5; at place 1939 / 1932 / 1959 (R1). Of the port's 2 misses, 2 are class confusions compare.py cannot see, a lab printer line the port wrote as a row joint (1200-p1 at 9143.7 px; 1200-p3 at 13120.6 px); of the mean-of-three list's 10 and the red list's 9, 10 and 9 lie at an entry of the list's own unclassified.rows (R1).
- Columns: found 1517 / 1516 / 1518 of 1526, false 70 / 70 / 60; by class, joints written as dropped lines (drop|joint) 24 / 28 / 32, printer lines written as joints (joint|printer) 4 / 2 / 2, joints as joints 126 / 122 / 119 (R1).
- Column joints apart: found 129 / 125 / 122 of 154, false 30 / 28 / 22 (R2).
- The class confusions move counts between R1's and R2's buckets: each row joint above is a missed row line in R1 (2 of the port's 2); the joint|printer pairs are false joints in R2 (4 / 2 / 2 of the 30 / 28 / 22); the drop|joint pairs are missed joints in R2 (21 / 25 / 29 of the 25 / 29 / 32) (R1, R2).
- Under score_steps.py's half-cell threshold the port's row-axis findings at an entry of the mean-of-three list's unclassified.rows, set apart: 7 row-axis lines (7 of them row joints) and 8 row joints; rows false then 38 (port) and 37 (mean3) (R3).
- Healthy twins: twin 2400 dpi, 7 captures, 7 measured on both axes, lines rows / cols 0 / 11, joints cols / rows 2 / 2; twin 1200 dpi, 7 captures, 7 measured on both axes, lines rows / cols 5 / 72, joints cols / rows 29 / 6; the declared-pitch check passes on 14 of 14 (R5).
- The twins' findings in the scan's px: lines at a reinserted line / at a joint / neither 7 / 11 / 70, joints 8 / 11 / 20 (R5c).
- The net-shift verdict: a net sign on 0 of the 28 untouched axes and on 0 of the 28 twin axes; the net reason "every line steps half a cell" on 28 untouched and 7 twin axes (R6b).
- The ab lane's 6 captures: the profile measured on 1 (k-stage4-100pct-600), with 13 lines and 6 joints; the others refused by a pass-1 bound on at least one axis, with 0 lines (R5, R6).
- Cost, median serial wall / cpu / peak RSS per capture: 2400 twin: 242 s / 232 s / 2.40 GiB (7); 2400 untouched: 354 s / 353 s / 2.35 GiB (7); 1200 twin: 120 s / 119 s / 0.88 GiB (7); 1200 untouched: 264 s / 263 s / 0.88 GiB (7) (R7).
- Against the plan: STEP-TERMS-PLAN records 266 s serial and 2.3 GiB per 2400 dpi capture (section 1; the F5 row of section 10: 266 s); 30973bca's message records page 7's run at 321 to 339 s (against a stored 352). Here the 2400 dpi untouched scans take a median 354 s wall (322 .. 373), 353 s cpu, 2.35 GiB, 1.33 times the plan's 266 s; page 7 alone 338.5 s wall, 331.3 s cpu (R7, R8).
- Inside the decode record the steps row's job took 254.6 cpu s; this measurement's page-7 run 331.3 cpu s (R8).


<!-- tables.py: end -->

## What it decides

The numbers are table D's and the tables it cites; this section carries none of its own.

**F5's bar, "its line lists equal the blind measurement's on the 14 scans under `compare.py`, by
class".** As worded, it holds on the five scans where the port's list is identical to the
mean-of-three list on every key blind.py writes, and not on the other nine. Every one of the nine
carries, in the port's own notes, at least one of the two places where the port departs from
blind.py by design (STEP-TERMS-PLAN section 1): pooled lines closer than the pooling window
merged, and a lattice-frame candidate written in the scan frame by its END slope (30973bca); none
of the five identical scans carries either. That co-occurrence is at scan level; R4c takes it to
positions. On every axis whose notes name a candidate the END slope wrote in the scan frame, a
difference of R4b lies at the note's px, and the axis's other differences are row joints at
blind.py's fixed-position lines; so those differences are the END-slope frame's, and the
pitches, counts, joint lattice and page affine of the same axis are attributed to it. The merge's note carries a
count and no px, so the merge can be tied to its differences by count only: on each axis with a
merge count, the port's drop lines that the mean-of-three list lacks are as many as the merged
lines; on the rows all but one of them lie within the threshold of blind.py's own fixed-position
lines (`unclassified.rows`), the other outside it, and the one merged column, on a 2400 dpi page,
has no entry in blind.py's list at all. The remaining row-axis
differences are row joints the port writes at blind.py's fixed-position lines by construction.
What the matching supports is that every line-level difference sits at a designed departure's
px or at a merge-counted or by-construction site; it does not prove that the merge alone made the
merge-counted lines, since no px ties them, and the axis-level leaves are attributed by axis, not
traced.

By class against the lab (R1, R2, R4b): on the rows the merge classifies as dropped lines lines
that blind.py left unclassified as fixed-position row lines; it does not find lines blind.py
misses: every row line the mean-of-three and the red lists miss under compare.py lies within
compare.py's threshold of an entry of the list's own `unclassified.rows` (R1, with the
distances). The one merged column is a lab column the mean-of-three list lacks altogether (R1 and
R4b, 2400-p4). The END-slope frame turns joints that blind.py wrote as dropped lines
into joints (the drop|joint class, a false 4 px D step at 2400 dpi, falls), and on 1200 dpi scans
it also writes printer lines as joints (joint|printer rises, and a row line becomes a row joint).
Three bucket moves follow from compare.py's rules and are counted in R1 and R2: compare.py does
not read `joints_rows`, so a lab printer row the port writes as a row joint counts as a missed row
line (both of the port's rows misses are this class confusion; R1); a printer column written as a
joint (joint|printer) is also a false joint in R2; a joint written as a dropped line (drop|joint)
is, as a rule, also a missed joint in R2 (not every one, since R2's wide joints threshold may pair
the lab joint with another listed joint). Under score_steps.py the port's row joints at blind.py's
fixed-position lines counted twice, as a false line and a false joint; R3 and R4 now set them
apart as unclassified in blind.py. The red reference's numbers (T2 of `measure/e049_blind_steps`)
are reproduced exactly by compare.py from the T2 batch's lists (C2), so the three columns of R1
and R2 are one instrument on three lists; score_steps.py at the spacing threshold agrees with
compare.py field by field on every pair but the port's rows on the scans where the port writes
row joints, which score_steps reads and compare.py does not (C2).
Whether "equal" is to be read as identity or as "the designed departures only, each counted by
class" is the owner's reading of the bar; the counts for both readings are above.

**F6's decision 4, "the cost on healthy captures".** What this measures without a decode is what
the detector writes on captures with nothing to find, and what it costs. On the 2400 dpi twins it
writes few lines and joints; on the 1200 dpi twins many more, almost all on the column axis, both
lines and joints (R5, R5b). Every twin is measured on both axes and passes the declared-pitch
check, so on a whole-raster region the row would keep every one of those false lines and joints.
Mapped back to the untouched scan's px (R5c), a minority of the twins' false lines and about half
of their false joints lie within half a cell of a line the lab reinserted or a joint whose loss
it restored: those are residues of the lab's repair (the inserted px meet the scan's own px
there), not evidence about a clean print. The rest, most of the false lines, lie away from every
insertion site and are the detector's own findings; R5c's distance table puts about half of
those lines between half a cell and one and a half cells from a site, so the half-cell rule draws
its line through a cluster, and the split between residue and the detector's own is sharp only at
that rule. On the
ab lane's captures the pass-1 bounds refuse every whole raster but one, the stage-4 K page at
600 dpi (k = 3), where the profile is measured and carries false lines and joints (R5, R6); R7
prices the refused runs apart, a refused axis running no pass 2. The cost of the detector itself
is the serial wall and peak RSS per capture of R7. Against the plan's recorded serial cost per
2400 dpi capture (STEP-TERMS-PLAN section 1 and the F5 row of section 10), the untouched 2400 dpi
scans take about a third longer at the same peak RSS (D): the cost has grown since that figure,
and 30973bca's own message already records page 7's run above it (D gives both). At 1200 dpi it
is lower on the twins and not much lower on the untouched scans (R7's split: the band stages fall
with the px, the serial stages after them do not).
The net-shift verdict (R6b), as an observation: no axis of the untouched scans or of the twins
carries a net sign; every axis of the untouched scans gives the reason that every line steps half
a cell at k = 2, and so do a quarter of the twins' axes, the others giving no sign on the axis or
no net shift.
What those false lines cost the read (decision 4's question proper: whether healthy captures may
move once S applies) is a decode and is not measured here. Note that the twins are healthy in
both senses (no dropped line, no joint loss: the lab restored both), while decision 4's healthy
captures of that scanner are clean prints whose joints are still there; the twins measure the
detector's false findings, not its joints on a clean print.

## What is NOT measured

- No decode: what the lists cost or give the read (certificates, placements) is not measured
  here; F6's 14-scan A/B and the twins' run are decodes on a go.
- The twins' repair is the lab's, with each page's ground truth; that the twins are healthy (no
  dropped line, no joint loss) is the lab's claim, taken as the truth here.
- The detector runs on the whole raster as one region. The row runs it per survey region on the
  region's crop and merges the joints across regions; on captures with several fragments (e048's
  strips and sheet) the row's regions are not what is measured here. The declared-pitch check is
  applied after the fact, as the row would.
- The cost is a whole capture's serial wall under up to four concurrent captures and blind.py
  at four workers beside them (RUN.md); the cpu column is the steadier figure. The decode record's
  cpu (R8) is the thread-time meter of tree 1ad387ee inside an 8-worker decode, not this tree's.
- R5c classifies by one rule, half a cell from the nearest lab site; its distance table shows the
  findings' spread around that rule, and no finding was looked at in the pixels. Its map is the
  lab's warp, checked by a round trip of random px, not at the findings themselves; inside an
  inserted run the map returns the px the run repeats, so a finding there lands up to the run's
  width before the lab's line.
- The merge's positions are not in the port's notes (its note carries a count), so R4c ties the
  merge to its differences by count, not by px.
- Page 7 at 2400 dpi is in-sample for blind.py's thresholds and for the END-slope frame's ratio
  and neighbour count (STEP-TERMS-PLAN section 1); the other thirteen scans are not.
