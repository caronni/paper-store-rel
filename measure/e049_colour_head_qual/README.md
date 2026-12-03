# measure/e049_colour_head_qual — the growth rule qualified on page 7 of experiment 049 (2026-11-22)

The owner's go of 2026-11-22 ("go for your plan, with all measurements and runs") for the
build of the colour head's growth rule (`src/holo/receiver/docs/COLOUR-HEAD-2026-11-21.md`
§5.1, §9; the change in `plugins/color_region.py`, `color_region_head.py`,
`store_folds_color.py`). The bar, set by the study from the record of 2026-11-21: run A's
decode of the untouched 2400 dpi scan of page 7 (tree `1ad387ee`, the receiver's own step
profile) certified C 311 / M 8 / Y 599 at 453 placements and 3,398 tile-planes
(C 1,411 / M 597 / Y 1,390) at 1,200 placements in 2 h 16 min; the change must reach that or
better on the same scan, and not regress on the lab-repaired twin
(`scratch/typed-11-11/run-p7-reinserted.2258/`, 3,725 certificates in 1 h 58 min on the
tree of 2026-11-12).

Run A's bar was set with the step terms of the sister branch (`claude/placement-sawtooth-ea6003`),
which this tree lacks: on today's main the untouched page places 2.6 % of its windows
(the control of 2026-11-20). So the untouched-page decodes run from exported copies of the
sister's own trees with the change patched in (`patches/growth-plugins.patch`,
`patches/growth-fold.patch`; the three files are otherwise identical to this tree's), and the twin
from an export of this tree's commit. Every decode: 8 workers, `--diag 8023`, `--dpi-force 2400`,
capped at 40 min by `run.sh` (SIGINT, a 180 s drain, the records written as they stand), read
with `compare.py` at equal placement counts against the record. One decode at a time.

| decode | tree | capture | against |
|---|---|---|---|
| Q1 | `src-1ad387ee` (run A's: wave 3) + the change | the untouched page 7 | run A (first fit on seven windows) |
| Q2 | `src-62840678` (wave 4 on main, whose first fit caught one window) + the change | the untouched page 7 | the bisect of 2026-11-21 (C 4 / M 0 / Y 231 at 453) |
| Q3 | this tree's commit | the lab-repaired twin | run-p7-reinserted.2258 |
| Q4 | `src-1ad387ee` + the growth rule + the two-pass context fit | the untouched page 7 | Q1, run A |
| Q5 | this tree (dd907e6c) with both | the lab-repaired twin | Q3, the record |

| file | what |
|---|---|
| `run.sh` | one capped decode from an exported tree (the control's runner of the sister branch, one run a call) |
| `compare.py` | the colour fires per lane with their reason (a growth fit's reason ends in `_growth`), cost, cpu and the lane's windows; the certificates by plane at 100 to 1,200 placements; the cumulative cpu |
| `runs/<run>/` | the small products of Q1 to Q5: `argv`, `tree`, `report.json` and `decode.log` (the receiver's own log, the cap's SIGINT included); `runs/logs/` the runner's control log, the chain logs and the slow lane's logs on the base and head trees |
| `patches/` | the growth rule and the two-pass fit as patched onto the sister branch's exported trees for Q1, Q2 and Q4 (`growth-plugins`, `growth-fold`, `growth`, `ctxfit`) |
| `PROVENANCE.tsv` | the size and sha256 of each run's `events.jsonl` and `facts.npz`, which stayed in the worktree's scratch and went with it on 2026-11-23 |

## Results

### Q1: run A's tree with the growth rule, the untouched page 7, 40 min

`run-p7-unrepaired-2400-growth-1ad387ee.12312`, started 01:06:19Z, capped at 40 min with 797
windows placed (the chain stalls at 797 to 798 windows on both runs; run A's placement 799
came only after its ladder's work, at 26,815 cpu-s). Certificates by plane at equal placements
(`compare.py`), run A beside it:

| placements | this run C / M / Y | run A C / M / Y |
|---|---|---|
| 100 | 32 / 1 / 51 | 0 / 0 / 16 |
| 300 | 286 / 39 / 488 | 139 / 3 / 264 |
| 453 | 439 / 75 / 749 | 311 / 8 / 599 |
| 600 | 532 / 138 / 889 | 425 / 67 / 787 |
| the stall, before the settled refits | 602 / 216 / 955 (797, 5,016 cpu-s) | 499 / 164 / 928 (798, 3,790 cpu-s) |
| the cap, 40 min | 837 / 232 / 990 (10,655 cpu-s) | 900 / 251 / 1,007 at the same cpu; 1,356 / 541 / 1,308 at 26,815; 1,411 / 597 / 1,390 at the end, 2 h 16 min |

At 453 placements the bar is met with margin: C 439 against 311, M 75 against 8, Y 749 against
599. At equal cpu (`at_cpu.py`) this run leads until about 3,000 cpu-s (at 1,000: 180 / 28 /
297 against 0 / 0 / 19; at 2,000: 311 / 46 / 537 against 208 / 3 / 444), is level through the
stall's first half, and at the cap's 10,655 cpu-s sits 5 % under run A (2,059 against 2,158
tile-planes) because it enters the stall later in cpu, not because run A's ladder found
easier tiles there: this run reaches the stall at placement 797 at 5,016 cpu-s, run A at 798
at 3,790, 1,226 cpu-s later, since the growth fits' re-scans run at 20 + 2 x level ahead of
the place rungs at 40 and more, so placement reaches the stall later in cpu. At equal cpu
SINCE the stall this run is ahead: 2,059 against run A's 2,038 at 5,639 cpu-s after it
(C 837 / M 232 / Y 990 against 817 / 239 / 982). The end-of-run number against run A's 3,398 needs
a full-length decode (2 h 16 min), which the 40-minute cap of this measurement does not give;
it is not run here.

The colour fires (`compare.py`; "lane windows" is the lane's placed count at the fire's end):

| lane | first fit: lane windows, cpu | growth fits: at lane windows (cpu s) | settled refit | colour cpu |
|---|---|---|---|---|
| 0 | 7, 0.23 s | 22 (1.1), 27 (3.2), 197 (6.3), 204 (24.7) | at 797 placements, 160, 47.5 s | 85 s |
| 1 | 8, 0.18 s (one window, as run B's) | 15 (1.5), 30 (2.9), 52 (5.9), 108 (12.4), 202 (23.6) | at 797, 162, 69.4 s | 143 s |
| 2 | 8, 0.59 s | 14 (2.7), 28 (6.2), 70 (12.7), 127 (24.1), 255 (44.7) | at 797, 164, 79.1 s | 205 s |

Lane 1's first fire caught one window (0.18 cpu-s, run B's shape), and the rule refit it on
15 windows six placements later; five growth fits in all, 46 cpu-s, the last on 202 windows.
The three lanes' colour cpu, 434 s of the run's 10,655 (4 %), against run A's 1,152 of 50,266.
The settled refits ran in the stall at 160 to 164, as on run A.

### Q2: wave 4's tree with the growth rule, the untouched page 7, 40 min

`run-p7-unrepaired-2400-growth-62840678.13505`, started 01:46:49Z, capped at 40 min with 812
windows placed. The bisect of 2026-11-21 on this tree without the rule caught one window at
its lane-1 first fire and certified C 4 / M 0 / Y 231 at 453 placements, 49 / 0 / 492 at its
13-minute cap (718 placements, 3,894 cpu-s).

| placements | this run C / M / Y | the bisect C / M / Y | run A C / M / Y |
|---|---|---|---|
| 100 | 42 / 0 / 79 | 0 / 0 / 20 | 0 / 0 / 16 |
| 300 | 296 / 41 / 532 | 1 / 0 / 157 | 139 / 3 / 264 |
| 453 | 441 / 79 / 747 | 4 / 0 / 231 | 311 / 8 / 599 |
| 600 | 546 / 153 / 879 | 44 / 0 / 420 | 425 / 67 / 787 |
| 798 | 634 / 243 / 961 | | 499 / 164 / 928 |
| the cap, 40 min (812) | 729 / 281 / 980 (9,977 cpu-s) | 49 / 0 / 492 at 718, its cap | |

At the bisect's 3,894 cpu-s this run had 542 / 149 / 872 against its 49 / 0 / 492. The
colour fires: lane 0's first fit on 6 windows, then growth at 27, 33, 168 and 173 lane
windows (1.0 to 20 cpu-s) and the settled refit at 160 in the stall; lane 1's first fit on 14
windows (1.11 cpu-s, about seven), growth at 14, 43, 92, 170 and 297 (2.3 to 49 cpu-s), the
settled refit at 162 (77 s); lane 2's first on 7 windows, growth at 13, 20, 48, 99, 186 and 296
(1.5 to 83 cpu-s), the settled refit at 164 (93 s). Colour cpu 569 s of 9,977 (6 %), the late
growth fits of the native lane the costly ones (0.28 s a window with certified cells as
labels). The timing of a first fire differs run to run (seven windows here where the bisect
caught one), and the rule's result does not depend on it: this run and Q1 reach the same
certificates at 453 placements (441 / 79 / 747 and 439 / 75 / 749).

### Q3: this tree with the growth rule, the lab-repaired twin, 40 min

`run-p7-reinserted-2400-growth-8369e379.14685`, started 02:27:21Z from the export of commit
8369e379, capped at 40 min with 886 windows placed (the twin's chain stalls at 886 on both
runs). The record, `run-p7-reinserted.2258` of 2026-11-12 on tree 8b26bd3d, is older than
this tree by the mapping and aperture work since, so the tree is not the only difference.

| placements | this run C / M / Y | the record C / M / Y |
|---|---|---|
| 100 | 198 / 40 / 261 | 4 / 0 / 35 |
| 300 | 396 / 102 / 615 | 22 / 0 / 114 |
| 453 | 497 / 127 / 803 | 236 / 13 / 619 |
| 600 | 587 / 162 / 915 | 441 / 62 / 979 |
| 798 | 668 / 241 / 1,034 | 497 / 143 / 1,002 |
| the cap, 40 min (886) | 1,138 / 342 / 1,199 (12,629 cpu-s) | 1,178 / 343 / 1,237 at the same cpu; 1,484 / 699 / 1,542 at the end, 1 h 58 min |

At equal cpu this run leads until about 3,000 cpu-s (at 1,000: 303 / 61 / 472 against
5 / 0 / 48; at 2,000: 460 / 119 / 755 against 217 / 13 / 568), and at the cap sits 3 % under
it (2,679 against 2,758 tile-planes) by the mechanism Q1 showed on the untouched page: it
reaches the stall at placement 886 at 4,624 cpu-s, the record at 3,805, 819 cpu-s later, the
growth fits' re-scans running ahead of placement. At equal cpu SINCE the stall the two are
level: 2,679 against the record's 2,683 at 8,005 cpu-s after it. The colour fires: lane 0 first on 5 windows, growth at 32, 68, 72 and 219,
the settled refit at 160; lane 1 first on 15 (2.29 cpu-s, about fourteen), growth at 27, 31,
88, 169 and 305, settled at 162; lane 2 first on 6, growth at 12, 21, 39, 85, 148 and 303,
settled at 164. Colour cpu 589 s of 12,629 (5 %).

### Q4: run A's tree with the growth rule and the two-pass context fit, the untouched page 7, 40 min

`run-p7-unrepaired-2400-ctxfit-1ad387ee.45887`, started 16:38:55Z from the same exported tree as
Q1 with the two-pass fit patched in beside the growth rule (`patches/ctxfit.patch`),
capped at 40 min with 797 windows placed; the slow lane shared the machine for its first five
minutes, so its cap came at 9,606 cpu-s against Q1's 10,655.

| placements | Q4 C / M / Y | Q1 (the growth rule alone) | run A |
|---|---|---|---|
| 300 | 322 / 59 / 558 | 286 / 39 / 488 | 139 / 3 / 264 |
| 453 | 459 / 86 / 824 | 439 / 75 / 749 | 311 / 8 / 599 |
| 600 | 584 / 185 / 990 | 532 / 138 / 889 | 425 / 67 / 787 |
| the cap (797) | 772 / 308 / 1,100 (9,606 cpu-s) | 837 / 232 / 990 (10,655 cpu-s) | |

| axis, at Q4's cap of 9,606 cpu-s | run A | Q1 | Q4 |
|---|---|---|---|
| equal summed cpu | 2,049 (826 / 240 / 983) | 1,935 (725 / 232 / 978) | 2,180 (772 / 308 / 1,100) |
| equal cpu since the stall (4,814 s after it) | 1,946 (730 / 239 / 977) | 1,972 (756 / 232 / 984) | 2,180 |

The two-pass fit adds to the growth rule on every axis in totals, most on magenta (308 against 232
and 240) and yellow (1,100 against 984 and 983, the larger of each run's two values); by plane,
cyan at equal summed cpu sits under run A's 826 at 772. The fits: lanes 0 and 2 caught seven windows at their first fire, lane 1 one (0.22 cpu-s, with a growth
fit on the seven that followed at once); four to six growth fits a lane, the settled refits at 160 to
164 in the stall; the fit's second
neighbour count costs 7 to 17 % on a settled refit (lane 1: 74.5 against Q1's 69.4 cpu-s on 299
windows; lane 2: 92.9 against 79.1 on 294, with more certified cells as labels), and the three
lanes' colour cpu is 541 s against Q1's 434, 5.6 % of the run.

### Q5: this tree with the growth rule and the two-pass context fit, the lab-repaired twin, 40 min

`run-p7-reinserted-2400-ctxfit-head.47499`, started 17:19:26Z from an export of this tree's source
as committed in dd907e6c, capped at 40 min with 886 windows placed, the chain's stall on this
capture.

| placements | Q5 C / M / Y | Q3 (the growth rule alone) | the record |
|---|---|---|---|
| 300 | 437 / 140 / 688 | 396 / 102 / 615 | 22 / 0 / 114 |
| 453 | 563 / 194 / 964 | 497 / 127 / 803 | 236 / 13 / 619 |
| 600 | 730 / 304 / 1,183 | 587 / 162 / 915 | 441 / 62 / 979 |
| 798 | 765 / 351 / 1,228 | 668 / 241 / 1,034 | 497 / 143 / 1,002 |
| the cap (886) | 1,272 / 494 / 1,425 (12,645 cpu-s) | 1,138 / 342 / 1,199 (12,629 cpu-s) | 1,484 / 699 / 1,542 at the end, 1 h 58 min |

| axis, at Q5's cap of 12,645 cpu-s | the record | Q3 | Q5 |
|---|---|---|---|
| equal summed cpu | 2,759 (1,179 / 343 / 1,237) | 2,679 (1,138 / 342 / 1,199) | 3,191 (1,272 / 494 / 1,425) |
| equal cpu since the stall (8,357 s after it) | 2,721 (1,161 / 340 / 1,220) | 2,679 | 3,191 |

The two-pass fit lifts the twin by a sixth against the record on both axes and by a fifth against
the growth rule alone (2,679, its end value: Q3 ran out 352 cpu-s before the since-stall mark),
magenta by 44 % (494 against 342 and 343), and the 40-minute run stands at 86 % of the record's end-of-run total of 3,725 at
1 h 58 min. The fits: three to five growth fits a lane, the settled refits at 160 to 164 in the
stall (86 to 104 cpu-s on 278 to 305 windows), colour cpu 598 s of 12,645 (4.7 %).

## What it decides

- **The bar at 453 placements is met with margin on every tree and both captures.** On run
  A's own tree C 439 / M 75 / Y 749 against run A's 311 / 8 / 599; on wave 4's tree, which
  had collapsed to 4 / 0 / 231, 441 / 79 / 747; on the lab twin 497 / 127 / 803 against the
  record's 236 / 13 / 619. Magenta, the plane whose six rare states a one-window head knows
  from a couple of dozen cells, gains most.
- **The first fire's catch no longer decides the run.** Q1's lane 1 caught one window (run
  B's shape) and Q2's about seven, and the two runs reach the same certificates at 453
  placements; the growth fits come at the doublings as designed, three to six a lane, the
  first within a few placements of the first fire.
- **The cost is as valued:** 434 to 598 cpu-s of colour work a run, 4 to 6 % of the cpu, the
  late growth fits of the native lane the costly ones (50 to 90 s each with certified cells as
  labels); the settled refits still run at 160 to 164 in the stall.
- **With the two-pass context fit on top, the runs lead on every axis in totals.** The growth rule alone
  entered the stall 820 to 1,230 cpu-s later than the records (the re-scans after each growth fit
  run ahead of placement) and sat 3 to 5 % under them at equal summed cpu while ahead or level at
  equal cpu since the stall; with the fit's bins put right the deficit is gone:

  | axis, at the cap | run A | Q1 | Q4 | the twin's record | Q3 | Q5 |
  |---|---|---|---|---|---|---|
  | equal summed cpu | 2,049 | 1,935 | 2,180 | 2,759 | 2,679 | 3,191 |
  | equal cpu since the stall | 1,946 | 1,972 | 2,180 | 2,721 | 2,679 | 3,191 |

  (Q1 and Q4 at 9,606 cpu-s, Q3 and Q5 at 12,645; Q3's two values are its end at 12,629, a lower
  bound on both axes; the records' stalls at placements 798 and 886 at 3,790 and 3,805 cpu-s; Q1's
  and Q3's own axes at their own caps are in their sections.) The
  robust result is the collapse repaired, an earlier harvest with far more magenta, and the
  certified-label harm gone at the settled refits. Whether the totals meet at the end of a run
  (run A's 3,398 at 2 h 16 min, the twin's 3,725 at 1 h 58 min) is not measured at a 40-minute
  cap; Q5's 3,191 at 40 minutes is 86 % of the twin's end.
- Not shown: the end-of-run bar; run B's own tree; the twin's gain without the tree confound (its
  record is on the tree of 2026-11-12); the two-pass fit on the uplift arms. The cmy sheets were
  read on 2026-11-22, later (`measure/e044_colour_head_cmy/`): sheets A and B of e044 on the
  owner's machine 5 from main 8efe4c74 decode to the October payloads (3,141 against 3,135 tile-streams
  on A, the left band unmoved; 1,680 of 1,680 on B) with the growth rule's first fits on cmy
  (eleven on A, twenty-one on B); cpu and wall carry six weeks of tree, another machine and, on B,
  the operator's switches on the diag pane, and the control that isolates the two changes (sheet A
  on machine 5 from an export of fbcc2870's src) is not run.
- The certificates-as-labels failure mode of the study's §10 is fixed by the two-pass context fit
  (dd907e6c) and qualified in Q4 and Q5: every fit, growth or settled, fits its context curves on
  provisional bins and reads with exact bits where known.
