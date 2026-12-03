# e049_colour_head_labels: K4, fit provisional and read exact (2026-11-22)

The owner's go of 2026-11-22 ("ok, measure out the fix"): the first design test the README's §5 named. With T = tree 1ad387ee (`scratch/e049-placement/trees/src-1ad387ee`), M = this folder, W = the worktree root, FX = the session scratchpad's `fix/` (the recorded jobs in its sibling `labels/`), PY = the repo env's python. Error = the share of payload cells whose sign of LLR disagrees with the printed bit (page006_gt.npy), pooled over window rows. Every number from the job pickles (scratch) or the record pickles of measure/e049_colour_head_window.

## F0. The wrapper's checks

Made by `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M:$W $PY -P $M/run_fix.py runk4 6` and `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache $PY -P $M/tables_fix.py`. Three pilots-only fits with the field, no block decode, against the recorded jobs of `run_labels.py` (labels/, read): the wrapper installed and off; the wrapper on with the fit and the read both exact (the default, through the capture and the `dataclasses.replace` path); the wrapper on with both provisional (= K2). Per window: the per-tile cells, errors and |LLR| bin counts of every emitted payload cell (`agg_row`), compared exactly; the per-tile sums of |LLR| by their largest difference.

| check job | against | windows compared | per-window counts equal | max abs diff of the |LLR| sums | held-out legs equal | context (curves) | wrapper log: bins calls in the fit, bins replaced, changed of total |
|---|---|---|---|---|---|---|---|
| chk_off_a_field | a_field | 354 | True | 0 | True | True (24) | off |
| chk_ee_a_field | a_field | 354 | True | 0 | True | True (24) | 1, True, 0 of 34995876 |
| chk_pp_a_field | k2_a_field | 354 | True | 0 | True | True (24) | 1, True, 0 of 34995876 |

The K4 fits' wrapper log (one entry a fit: the bins function called once in the fit; the emitted bins replaced when the context head stood; how many of the (cell, plane) bins of every row the exact read changes against the provisional fit bins):

| job | bins calls in the fit | context bins present | bins changed of total | share |
|---|---|---|---|---|
| k4_a_field | 1 | True | 869417 of 34995876 | 0.0248 |
| k4_a_pose | 1 | True | 1218801 of 34995876 | 0.0348 |
| k4_b_field | 1 | True | 1637734 of 34995876 | 0.0468 |
| k4_b_pose | 1 | True | 2029751 of 34995876 | 0.0580 |
| k4_c1_field | 1 | True | 1909967 of 34995876 | 0.0546 |
| k4_c1_pose | 1 | True | 2419598 of 34995876 | 0.0691 |
| k4_f600_field | 1 | True | 3946235 of 34995876 | 0.1128 |
| k4_f600_pose | 1 | True | 4527738 of 34995876 | 0.1294 |
| k4_fall_field | 1 | True | 9168034 of 33431301 | 0.2742 |
| k4_fall_pose | 1 | True | 10769585 of 33431301 | 0.3221 |

The default fit with all of run A's certificates (`f_all_<read>`, re-run in this instrument because the record keeps neither the per-tile scores nor the evidence rows the whole-page decode needs) against the record (M4 (iv) with the field, M3 (iv) at the pose):

| job | against | fit-side labels equal | certified known | common cells | common error C / M / Y | record | per-window errors equal (354) | block raw equal |
|---|---|---|---|---|---|---|---|---|
| f_all_field | M4 (iv) | True | 1994312 vs 1994312 | 8066695 vs 8066695 | 0.0659 / 0.0745 / 0.0930 | 0.0659 / 0.0745 / 0.0930 | True | True |
| f_all_pose | M3 (iv) | True | 1994312 vs 1994312 | 8066695 vs 8066695 | 0.1078 / 0.1301 / 0.1382 | 0.1078 / 0.1301 / 0.1382 | True | True |

## F1. K4 against the default fit, per variant and read

Made by `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M:$W $PY -P $M/run_fix.py runk4 6` (the `k4_*` jobs, `f_all_*`) and `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache $PY -P $M/tables_fix.py`; the default rows are the recorded jobs of run_labels.py (`a_*`, `b_*`, `c1_*`, `f600_*` in labels/, read, not re-run) and the `f_all_*` re-run (F0). The lane head on all 354 lane-1 windows. K4: the context curves (and their gate) fitted on bins with every neighbour provisional, the rows emitted with today's bins (exact bits where a neighbour is known). Cells scored: the emitted payload cells outside the 570 tiles all of run A's certificates fully certify and outside the variant's own label tiles (the 8,066,695 common cells; for (c) the common cells less draw 1's tiles); both heads on the same cells. Block: tile rows 0-4, all 36 columns, `tiles.STAGE_SCAN`, certified on the block's tile-streams NOT among the labels given (for (f51) and (f) every tile-stream of the real certificates handed in).

| | variant | read | label tiles | certified labels | context (curves) default / K4 | held-out total / word / dust: default; K4 | cells | default error C / M / Y | K4 error C / M / Y | K4 - default C / M / Y | mean abs LLR C / M / Y: default ; K4 | block, not given: certified C / M / Y, default ; K4 (of N) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) | pilots only | field | 0 | 0 | True (24) / True (24) | 0.7521 / 0.7577 / 0.7226; 0.7521 / 0.7577 / 0.7226 | 8066695 | 0.0662 / 0.0649 / 0.0876 | 0.0663 / 0.0650 / 0.0874 | +0.0000 / +0.0001 / -0.0002 | 3.123 / 3.082 / 2.694 ; 3.124 / 3.085 / 2.698 | 126 / 15 / 120 ; 126 / 15 / 120 (of 180) |
| (b') | run A's 121 tiles before 798, truth bits | field | 121 | 480779 | True (24) / True (24) | 0.5955 / 0.7455 / 0.7873; 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.0740 / 0.0742 / 0.1073 | 0.0678 / 0.0653 / 0.0899 | -0.0062 / -0.0089 / -0.0174 | 3.550 / 3.449 / 3.251 ; 3.623 / 3.536 / 3.324 | 101 / 2 / 84 ; 107 / 7 / 104 (of 162) |
| (c) | uniform draw, seed 1 | field | 121 | 474168 | True (24) / True (24) | 0.7316 / 0.7663 / 0.7208; 0.7316 / 0.7663 / 0.7208 | 7562617 | 0.0709 / 0.0742 / 0.1111 | 0.0652 / 0.0639 / 0.0862 | -0.0057 / -0.0103 / -0.0249 | 3.055 / 2.975 / 2.597 ; 3.120 / 3.054 / 2.678 | 113 / 4 / 88 ; 119 / 15 / 119 (of 170) |
| (f51) | real certificates before 600 (51 tiles) | field | 51 | 202589 | True (24) / True (24) | 0.6244 / 0.7421 / 0.7786; 0.6244 / 0.7421 / 0.7786 | 8066695 | 0.0709 / 0.0707 / 0.0966 | 0.0674 / 0.0654 / 0.0868 | -0.0035 / -0.0053 / -0.0098 | 3.604 / 3.569 / 3.284 ; 3.657 / 3.640 / 3.350 | 58 / 3 / 7 ; 60 / 5 / 20 (of 71) |
| (f) | all real certificates (570 tiles) | field | 570 | 1994312 | True (24) / True (24) | 0.5999 / 0.7802 / 0.7597; 0.5999 / 0.7802 / 0.7597 | 8066695 | 0.0659 / 0.0745 / 0.0930 | 0.0635 / 0.0645 / 0.0834 | -0.0025 / -0.0100 / -0.0096 | 3.624 / 3.361 / 3.219 ; 3.674 / 3.456 / 3.295 | 0 / 0 / 0 ; 0 / 0 / 1 (of 35) |
| (a) | pilots only | pose | 0 | 0 | True (24) / True (24) | 0.9911 / 1.0055 / 0.9164; 0.9911 / 1.0055 / 0.9164 | 8066695 | 0.1107 / 0.1151 / 0.1341 | 0.1107 / 0.1150 / 0.1338 | -0.0000 / -0.0000 / -0.0003 | 2.433 / 2.274 / 2.111 ; 2.433 / 2.275 / 2.114 | 71 / 9 / 102 ; 72 / 9 / 102 (of 180) |
| (b') | run A's 121 tiles before 798, truth bits | pose | 121 | 480779 | True (24) / True (24) | 0.6999 / 0.9848 / 1.0578; 0.6999 / 0.9848 / 1.0578 | 8066695 | 0.1215 / 0.1253 / 0.1597 | 0.1131 / 0.1143 / 0.1373 | -0.0084 / -0.0110 / -0.0224 | 3.012 / 2.917 / 2.843 ; 3.093 / 3.014 / 2.915 | 46 / 1 / 56 ; 59 / 2 / 82 (of 162) |
| (c) | uniform draw, seed 1 | pose | 121 | 474168 | True (24) / True (24) | 0.9466 / 1.0152 / 0.9156; 0.9466 / 1.0152 / 0.9156 | 7562617 | 0.1207 / 0.1334 / 0.1649 | 0.1108 / 0.1140 / 0.1319 | -0.0098 / -0.0194 / -0.0331 | 2.320 / 2.182 / 1.993 ; 2.414 / 2.278 / 2.082 | 55 / 2 / 55 ; 69 / 11 / 100 (of 170) |
| (f51) | real certificates before 600 (51 tiles) | pose | 51 | 202589 | True (24) / True (24) | 0.7697 / 0.9765 / 1.0364; 0.7697 / 0.9765 / 1.0364 | 8066695 | 0.1187 / 0.1260 / 0.1481 | 0.1135 / 0.1175 / 0.1347 | -0.0052 / -0.0085 / -0.0135 | 2.981 / 2.921 / 2.820 ; 3.041 / 2.994 / 2.879 | 7 / 0 / 2 ; 14 / 1 / 5 (of 71) |
| (f) | all real certificates (570 tiles) | pose | 570 | 1994312 | True (24) / True (24) | 0.7273 / 1.0402 / 0.9917; 0.7273 / 1.0402 / 0.9917 | 8066695 | 0.1078 / 0.1301 / 0.1382 | 0.1051 / 0.1132 / 0.1266 | -0.0027 / -0.0168 / -0.0115 | 3.058 / 2.701 / 2.727 ; 3.133 / 2.803 / 2.808 | 0 / 0 / 0 ; 0 / 0 / 1 (of 35) |

## F2. The harm: each variant against its own pilots-only head

Made by `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M:$W $PY -P $M/run_fix.py runk4 6` and `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache $PY -P $M/tables_fix.py`. Difference = the variant's error minus its pilots-only head's on the same cells (F1's); default against `a_<read>`, K4 against `k4_a_<read>` (the fix's own control), K2 against `k2_a_field` (labels/, with the field only). Windows worse = windows whose error on those cells exceeds the control's, per plane, of the windows with such cells. Block: certified on the tile-streams not given, variant ; its pilots-only head.

| | variant | read | default: difference C / M / Y | K4: difference C / M / Y | K2: difference C / M / Y | default: windows worse C / M / Y | K4: windows worse C / M / Y | block default: variant ; (a) | block K4: variant ; K4 (a) |
|---|---|---|---|---|---|---|---|---|---|
| (b') | run A's 121 tiles before 798, truth bits | field | +0.0078 / +0.0094 / +0.0197 | +0.0015 / +0.0003 / +0.0024 | +0.0016 / +0.0004 / +0.0026 | 340 / 337 / 340 of 340 | 265 / 185 / 303 of 340 | 101 / 2 / 84 ; 108 / 6 / 102 | 107 / 7 / 104 ; 108 / 6 / 102 (of 162) |
| (c) | uniform draw, seed 1 | field | +0.0045 / +0.0091 / +0.0236 | -0.0012 / -0.0013 / -0.0011 | -0.0012 / -0.0013 / -0.0012 | 334 / 338 / 340 of 340 | 47 / 38 / 29 of 340 | 113 / 4 / 88 ; 119 / 14 / 115 | 119 / 15 / 119 ; 119 / 14 / 115 (of 170) |
| (f51) | real certificates before 600 (51 tiles) | field | +0.0046 / +0.0059 / +0.0090 | +0.0011 / +0.0004 / -0.0006 |  | 305 / 310 / 305 of 340 | 226 / 193 / 137 of 340 | 58 / 3 / 7 ; 60 / 4 / 15 | 60 / 5 / 20 ; 60 / 4 / 15 (of 71) |
| (f) | all real certificates (570 tiles) | field | -0.0003 / +0.0096 / +0.0054 | -0.0028 / -0.0005 / -0.0040 |  | 132 / 330 / 191 of 340 | 56 / 130 / 37 of 340 | 0 / 0 / 0 ; 0 / 0 / 1 | 0 / 0 / 1 ; 0 / 0 / 1 (of 35) |
| (b') | run A's 121 tiles before 798, truth bits | pose | +0.0108 / +0.0103 / +0.0256 | +0.0024 / -0.0007 / +0.0035 |  | 340 / 339 / 340 of 340 | 272 / 100 / 326 of 340 | 46 / 1 / 56 ; 55 / 1 / 84 | 59 / 2 / 82 ; 56 / 1 / 84 (of 162) |
| (c) | uniform draw, seed 1 | pose | +0.0098 / +0.0178 / +0.0312 | -0.0001 / -0.0015 / -0.0016 |  | 337 / 340 / 340 of 340 | 149 / 45 / 31 of 340 | 55 / 2 / 55 ; 66 / 9 / 97 | 69 / 11 / 100 ; 67 / 9 / 97 (of 170) |
| (f51) | real certificates before 600 (51 tiles) | pose | +0.0080 / +0.0110 / +0.0140 | +0.0028 / +0.0025 / +0.0008 |  | 321 / 338 / 316 of 340 | 264 / 315 / 207 of 340 | 7 / 0 / 2 ; 11 / 0 / 5 | 14 / 1 / 5 ; 11 / 0 / 5 (of 71) |
| (f) | all real certificates (570 tiles) | pose | -0.0030 / +0.0150 / +0.0041 | -0.0056 / -0.0018 / -0.0072 |  | 123 / 336 / 167 of 340 | 55 / 36 / 17 of 340 | 0 / 0 / 0 ; 0 / 0 / 1 | 0 / 0 / 1 ; 0 / 0 / 1 (of 35) |

K4 beside K2 (the recorded `k2_*_field`, bins provisional in the fit and the read), with the field, on the same cells:

| | variant | K2 error C / M / Y | K4 error C / M / Y | K4 - K2 C / M / Y | mean abs LLR C / M / Y: K2 ; K4 |
|---|---|---|---|---|---|
| (a) | pilots only | 0.0665 / 0.0651 / 0.0880 | 0.0663 / 0.0650 / 0.0874 | -0.0002 / -0.0001 / -0.0005 | 3.118 / 3.075 / 2.688 ; 3.124 / 3.085 / 2.698 |
| (b') | run A's 121 tiles before 798, truth bits | 0.0680 / 0.0656 / 0.0906 | 0.0678 / 0.0653 / 0.0899 | -0.0003 / -0.0002 / -0.0007 | 3.614 / 3.525 / 3.314 ; 3.623 / 3.536 / 3.324 |
| (c) | uniform draw, seed 1 | 0.0655 / 0.0641 / 0.0867 | 0.0652 / 0.0639 / 0.0862 | -0.0002 / -0.0002 / -0.0005 | 3.113 / 3.044 / 2.669 ; 3.120 / 3.054 / 2.678 |

The pilots-only heads against each other on the 8,066,695 common cells (what the switch alone does to a head whose labels are the pilots):

| head | read | error C / M / Y | against the default pilots-only head | mean abs LLR C / M / Y |
|---|---|---|---|---|
| a_field | field | 0.0662 / 0.0649 / 0.0876 | +0.0000 / +0.0000 / +0.0000 | 3.123 / 3.082 / 2.694 |
| k4_a_field | field | 0.0663 / 0.0650 / 0.0874 | +0.0000 / +0.0001 / -0.0002 | 3.124 / 3.085 / 2.698 |
| k2_a_field | field | 0.0665 / 0.0651 / 0.0880 | +0.0002 / +0.0003 / +0.0004 | 3.118 / 3.075 / 2.688 |
| a_pose | pose | 0.1107 / 0.1151 / 0.1341 | +0.0000 / +0.0000 / +0.0000 | 2.433 / 2.274 / 2.111 |
| k4_a_pose | pose | 0.1107 / 0.1150 / 0.1338 | -0.0000 / -0.0000 / -0.0003 | 2.433 / 2.275 / 2.114 |

## F3. The whole-page decode, with the field

Made by `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M:$W $PY -P $M/run_fix.py runk4 6` (jobs `dec_k4_a_field_*`, `dec_f_all_field_*`, `dec_k4_fall_field_*`) and `cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache $PY -P $M/tables_fix.py`; the pilots-only default is S4's `dec_a_field_*` (labels/, read, not re-run). `read_lane.decode_tiles` per tile row over the evidence rows of the windows reaching it, all 52 x 36 tiles x 3 streams, `tiles.STAGE_SCAN`, on the evidence rows of each head (`rows_<job>.pkl`). The all-570 heads emit no cell of the 570 tiles (suppressed), so their attempts cover the rest of the page. "Not among the 570" = certified tile-streams outside the 570 tiles x 3 streams (1,710); "not among run A's certificates" = outside every tile-stream run A ever certified.

run A's certificates: 3398 tile-streams, of them 1710 in the 570 tiles.

| head | attempted tile-streams | certified C / M / Y | fully certified tiles | tiles with any stream | certified not among the 570: C / M / Y (total) | certified not among run A's certificates: C / M / Y (total) |
|---|---|---|---|---|---|---|
| pilots only, default | 5610 | 1198 / 148 / 1132 | 139 | 1395 | 655 / 7 / 590 (1252) | 7 / 3 / 13 (23) |
| pilots only, K4 | 5610 | 1199 / 146 / 1137 | 137 | 1398 | 657 / 7 / 594 (1258) | 7 / 3 / 15 (25) |
| all 570, default | 3900 | 729 / 11 / 694 | 0 | 927 | 729 / 11 / 694 (1434) | 0 / 0 / 1 (1) |
| all 570, K4 | 3900 | 723 / 11 / 729 | 0 | 945 | 723 / 11 / 729 (1463) | 4 / 3 / 19 (26) |

K4 against the default, tile-stream by tile-stream (certified under one head and not the other):

| pair | certified under both | K4 only C / M / Y | default only C / M / Y | net |
|---|---|---|---|---|
| pilots only | 2465 | 5 / 3 / 9 | 4 / 5 / 4 | +4 |
| all 570, not among the 570 | 1414 | 8 / 3 / 38 | 14 / 3 / 3 | +29 |

## Cost per job

| job | kind | cpu s | wall s | fit cpu s (region_job) | block decode cpu s |
|---|---|---|---|---|---|
| chk_ee_a_field | fit | 67.1 | 98.0 | 64.2 | nan |
| chk_off_a_field | fit | 53.6 | 78.3 | 50.3 | nan |
| chk_pp_a_field | fit | 67.3 | 98.3 | 64.4 | nan |
| dec_f_all_field_0 | decode | 48.8 | 50.1 | nan | nan |
| dec_f_all_field_17 | decode | 69.5 | 70.8 | nan | nan |
| dec_f_all_field_35 | decode | 50.8 | 51.8 | nan | nan |
| dec_k4_a_field_0 | decode | 70.5 | 71.6 | nan | nan |
| dec_k4_a_field_17 | decode | 81.5 | 83.4 | nan | nan |
| dec_k4_a_field_35 | decode | 72.6 | 74.5 | nan | nan |
| dec_k4_fall_field_0 | decode | 48.1 | 49.0 | nan | nan |
| dec_k4_fall_field_17 | decode | 69.5 | 70.8 | nan | nan |
| dec_k4_fall_field_35 | decode | 51.7 | 52.7 | nan | nan |
| f_all_field | fit | 174.3 | 206.5 | 152.5 | 15.1 |
| f_all_pose | fit | 154.9 | 156.4 | 131.5 | 17.0 |
| k4_a_field | fit | 89.2 | 120.5 | 64.3 | 21.9 |
| k4_a_pose | fit | 80.5 | 82.4 | 52.6 | 25.1 |
| k4_b_field | fit | 109.7 | 117.1 | 86.2 | 19.8 |
| k4_b_pose | fit | 103.6 | 105.7 | 75.2 | 24.5 |
| k4_c1_field | fit | 108.8 | 110.8 | 85.3 | 19.7 |
| k4_c1_pose | fit | 103.9 | 106.1 | 76.1 | 24.1 |
| k4_f600_field | fit | 95.8 | 97.3 | 73.3 | 19.3 |
| k4_f600_pose | fit | 90.8 | 92.6 | 63.6 | 23.9 |
| k4_fall_field | fit | 187.7 | 220.8 | 165.7 | 15.2 |
| k4_fall_pose | fit | 170.3 | 172.3 | 146.6 | 17.3 |
| total | | 2220.6 | | | |

