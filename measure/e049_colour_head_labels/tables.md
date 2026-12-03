# e049_colour_head_labels: tables (2026-11-22)

With T = tree 1ad387ee (`scratch/e049-placement/trees/src-1ad387ee`), M = this folder, SC = the session scratchpad's `labels/`, PY = the repo env's python. Error = the share of payload cells whose sign of LLR disagrees with the printed bit (page006_gt.npy), pooled over window rows. Every number from the job pickles (scratch) or the record pickles of measure/e049_colour_head_window.

## 0. The hook against the real certificates

Made by `cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache PYTHONPATH=$T:$M $PY -P $M/check_hook.py` (no fit) and by the run (`cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py run 6`), read by `cd $SC && $PY -P $M/tables_labels.py`.

Projection, tile by tile: the hooked `certified_projection` (truth bits on every fully certified tile) against the receiver's own on run A's certificates (`check_hook.log`):

```
gt cells (3, 3328, 2304) tiles_yx (52, 36) payload 3976 word 100 dust 20
lane-1 cover tiles 1870 of 1872
before 453 certificates 918 fully certified tiles 7 in cover 7 check {'tiles': 7, 'codes_equal': True, 'known_cells_x_planes': 86016, 'known_mask_differs': 0, 'known_bits_differ': 0}
before 600 certificates 1279 fully certified tiles 51 in cover 51 check {'tiles': 51, 'codes_equal': True, 'known_cells_x_planes': 626688, 'known_mask_differs': 0, 'known_bits_differ': 0}
before 798 certificates 1591 fully certified tiles 121 in cover 121 check {'tiles': 121, 'codes_equal': True, 'known_cells_x_planes': 1486848, 'known_mask_differs': 0, 'known_bits_differ': 0}
before 1000 certificates 3205 fully certified tiles 522 in cover 522 check {'tiles': 522, 'codes_equal': True, 'known_cells_x_planes': 6414336, 'known_mask_differs': 0, 'known_bits_differ': 0}
before 1000000000 certificates 3398 fully certified tiles 570 in cover 570 check {'tiles': 570, 'codes_equal': True, 'known_cells_x_planes': 7004160, 'known_mask_differs': 0, 'known_bits_differ': 0}
```

Fits: the hook with the 121 tiles run A had fully certified before 798 placements, at the pose, against M3 (iii) (the real 1,591 certificates); `bx_pose` adds the real certificates back through the hook's pass-through for every other tile (the partly certified tiles, which label no cell but enter the context bins per plane); `a_pose` / `a_field` are the pilots-only re-runs against M3 (i) / M4 (i).

| job | against | fit-side labels per state W C M CM Y CY MY CMY | equal | certified known | common cells | common error C / M / Y | record | per-window errors equal (354) | block raw equal |
|---|---|---|---|---|---|---|---|---|---|
| b_pose | M3 (iii) | 78938 33398 33349 78834 33314 33189 33180 33733 | True | 480779 vs 480779 | 8066695 vs 8066695 | 0.1215 / 0.1253 / 0.1597 | 0.1208 / 0.1248 / 0.1531 | False | False |
| bx_pose | M3 (iii) | 78938 33398 33349 78834 33314 33189 33180 33733 | True | 480779 vs 480779 | 8066695 vs 8066695 | 0.1208 / 0.1248 / 0.1531 | 0.1208 / 0.1248 / 0.1531 | True | True |
| a_pose | M3 (i) | 48973 3392 3382 48751 3393 3341 3391 3401 | True | 0 vs 0 | 8066695 vs 8066695 | 0.1107 / 0.1151 / 0.1341 | 0.1107 / 0.1151 / 0.1341 | True | True |
| a_field | M4 (i) | 48973 3392 3382 48751 3393 3341 3391 3401 | True | 0 vs 0 | 8066695 vs 8066695 | 0.0662 / 0.0649 / 0.0876 | 0.0662 / 0.0649 / 0.0876 | True | True |

Every job's known labels against the truth (word, dust, certified cells; `kind_stats`): all equal over 35 fits.

## S1. Selection against kind against mass

Made by `cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py run 6` and `cd $SC && $PY -P $M/tables_labels.py`; rows marked `record` are M3 / M4 of measure/e049_colour_head_window, read from its pickles, not re-run. The lane head on all 354 lane-1 windows; labels = the pilots plus the variant's certified cells; "cells scored" = the emitted payload cells outside the 570 tiles all of run A's certificates fully certify AND outside the variant's own label tiles (for (b), (e), (f) these are the 8,066,695 common cells; for (c), (d) the common cells less the drawn tiles), pooled over window rows; "(a) same cells" = the pilots-only head of the same read on those cells. Block: tile rows 0-4, all 36 columns, `tiles.STAGE_SCAN`; certified on the block's tile-streams NOT among the labels given, "variant vs pilots-only head of the same read of N".

| | variant | read | arm | label tiles | certified labels | fit-side labels W C M CM Y CY MY CMY | held-out total / word / dust | cells scored | error C / M / Y | (a) same cells C / M / Y | difference C / M / Y | block, not given: certified |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) | pilots only (M4 (i) / M3 (i)) | pose | base | 0 | 0 | 48973 3392 3382 48751 3393 3341 3391 3401 | 0.9911 / 1.0055 / 0.9164 | 8066695 | 0.1107 / 0.1151 / 0.1341 | 0.1107 / 0.1151 / 0.1341 | +0.0000 / +0.0000 / +0.0000 |  |
| (b) | real certificates before 798 (M3 / M4 (iii)) | pose | base | 121 | 480779 | 78938 33398 33349 78834 33314 33189 33180 33733 | 0.6999 / 0.9848 / 1.0578 | 8066695 | 0.1208 / 0.1248 / 0.1531 | 0.1107 / 0.1151 / 0.1341 | +0.0100 / +0.0098 / +0.0190 | C 7 vs 11 of 112, M 0 vs 0 of 159, Y 0 vs 5 of 71 |
| (b') | hook: the 121 tiles, truth bits | pose | base | 121 | 480779 | 78938 33398 33349 78834 33314 33189 33180 33733 | 0.6999 / 0.9848 / 1.0578 | 8066695 | 0.1215 / 0.1253 / 0.1597 | 0.1107 / 0.1151 / 0.1341 | +0.0108 / +0.0103 / +0.0256 | C 46 vs 55 of 162, M 1 vs 1 of 162, Y 56 vs 84 of 162 |
| (c) | uniform draw, seed 1 | pose | base | 121 | 474168 | 78672 32750 32983 78296 33210 32958 32783 32988 | 0.9466 / 1.0152 / 0.9156 | 7562617 | 0.1207 / 0.1334 / 0.1649 | 0.1109 / 0.1156 / 0.1338 | +0.0098 / +0.0178 / +0.0312 | C 55 vs 66 of 170, M 2 vs 9 of 170, Y 55 vs 97 of 170 |
| (c) | uniform draw, seed 2 | pose | base | 121 | 475517 | 78660 33024 33055 78295 33162 33015 32962 33118 | 0.9829 / 1.0173 / 0.9103 | 7516635 | 0.1203 / 0.1380 / 0.1657 | 0.1100 / 0.1144 / 0.1343 | +0.0102 / +0.0236 / +0.0314 | C 53 vs 69 of 174, M 1 vs 9 of 174, Y 56 vs 100 of 174 |
| (c) | uniform draw, seed 3 | pose | base | 121 | 477522 | 78738 33325 33023 78405 33123 33150 33320 33225 | 0.9411 / 1.0089 / 0.9219 | 7562412 | 0.1201 / 0.1360 / 0.1597 | 0.1111 / 0.1152 / 0.1338 | +0.0090 / +0.0208 / +0.0259 | C 53 vs 67 of 170, M 2 vs 9 of 170, Y 51 vs 93 of 170 |
| (d) | uniform outside the 570, seed 1 | pose | base | 121 | 475683 | 78969 32715 32816 78502 32938 32888 33508 33065 | 1.0384 / 1.0155 / 0.9029 | 7324259 | 0.1213 / 0.1358 / 0.1637 | 0.1110 / 0.1145 / 0.1331 | +0.0103 / +0.0213 / +0.0306 | C 53 vs 69 of 169, M 1 vs 9 of 169, Y 54 vs 97 of 169 |
| (d) | uniform outside the 570, seed 2 | pose | base | 121 | 464260 | 78011 32092 32269 77567 32265 32356 32513 32601 | 1.0124 / 1.0201 / 0.9070 | 7346242 | 0.1189 / 0.1364 / 0.1655 | 0.1096 / 0.1151 / 0.1359 | +0.0092 / +0.0213 / +0.0297 | C 53 vs 70 of 174, M 1 vs 9 of 174, Y 61 vs 99 of 174 |
| (d) | uniform outside the 570, seed 3 | pose | base | 121 | 470238 | 78058 32520 32815 78105 32819 32601 32819 32944 | 1.0081 / 1.0170 / 0.9066 | 7284857 | 0.1198 / 0.1340 / 0.1643 | 0.1113 / 0.1158 / 0.1340 | +0.0085 / +0.0182 / +0.0304 | C 54 vs 69 of 170, M 1 vs 9 of 170, Y 57 vs 96 of 170 |
| (e) | the 121 tiles, payload 1 in 2.172 | pose | base | 121 | 221404 | 62205 16841 16505 62118 16619 16495 16653 16756 | 0.7667 / 0.9678 / 1.0329 | 8066695 | 0.1123 / 0.1148 / 0.1399 | 0.1107 / 0.1151 / 0.1341 | +0.0015 / -0.0003 / +0.0058 | C 57 vs 55 of 162, M 2 vs 1 of 162, Y 80 vs 84 of 162 |
| (f) | real, before 453 | pose | base | 7 | 27832 | 50695 5104 5126 50453 5075 5063 5147 5249 | 0.9244 / 0.9814 / 0.9528 | 8066695 | 0.1121 / 0.1137 / 0.1354 | 0.1107 / 0.1151 / 0.1341 | +0.0014 / -0.0013 / +0.0013 | C 27 vs 26 of 134, M 9 vs 7 of 178, Y 17 vs 19 of 95 |
| (f) | real, before 600 | pose | base | 51 | 202589 | 61684 15939 16101 61379 15909 15951 16069 16088 | 0.7697 / 0.9765 / 1.0364 | 8066695 | 0.1187 / 0.1260 / 0.1481 | 0.1107 / 0.1151 / 0.1341 | +0.0080 / +0.0110 / +0.0140 | C 7 vs 11 of 112, M 0 vs 0 of 159, Y 2 vs 5 of 71 |
| (f) | real, before 798 | pose | base | 121 | 480779 | 78938 33398 33349 78834 33314 33189 33180 33733 | 0.6999 / 0.9848 / 1.0578 | 8066695 | 0.1208 / 0.1248 / 0.1531 | 0.1107 / 0.1151 / 0.1341 | +0.0100 / +0.0098 / +0.0190 | C 7 vs 11 of 112, M 0 vs 0 of 159, Y 0 vs 5 of 71 |
| (f) | real, before 1000 | pose | base | 522 | 1850060 | 164477 118709 118615 164284 118838 118809 118491 118975 | 0.7143 / 1.0384 / 1.0010 | 8066695 | 0.1093 / 0.1296 / 0.1405 | 0.1107 / 0.1151 / 0.1341 | -0.0014 / +0.0145 / +0.0064 | C 0 vs 1 of 46, M 0 vs 0 of 118, Y 0 vs 2 of 45 |
| (f) | real, before all | pose | base | 570 | 1994312 | 173463 127765 127455 173189 128118 127905 127428 127884 | 0.7273 / 1.0402 / 0.9917 | 8066695 | 0.1078 / 0.1301 / 0.1382 | 0.1107 / 0.1151 / 0.1341 | -0.0030 / +0.0150 / +0.0041 | C 0 vs 0 of 41, M 0 vs 0 of 115, Y 0 vs 1 of 35 |
| (a) | pilots only (M4 (i) / M3 (i)) | field | corrected | 0 | 0 | 48973 3392 3382 48751 3393 3341 3391 3401 | 0.7521 / 0.7577 / 0.7226 | 8066695 | 0.0662 / 0.0649 / 0.0876 | 0.0662 / 0.0649 / 0.0876 | +0.0000 / +0.0000 / +0.0000 |  |
| (b) | real certificates before 798 (M3 / M4 (iii)) | field | corrected | 121 | 480779 | 78938 33398 33349 78834 33314 33189 33180 33733 | 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.0733 / 0.0738 / 0.1021 | 0.0662 / 0.0649 / 0.0876 | +0.0071 / +0.0089 / +0.0145 | C 54 vs 60 of 112, M 1 vs 4 of 159, Y 4 vs 15 of 71 |
| (b') | hook: the 121 tiles, truth bits | field | corrected | 121 | 480779 | 78938 33398 33349 78834 33314 33189 33180 33733 | 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.0740 / 0.0742 / 0.1073 | 0.0662 / 0.0649 / 0.0876 | +0.0078 / +0.0094 / +0.0197 | C 101 vs 108 of 162, M 2 vs 6 of 162, Y 84 vs 102 of 162 |
| (c) | uniform draw, seed 1 | field | corrected | 121 | 474168 | 78672 32750 32983 78296 33210 32958 32783 32988 | 0.7316 / 0.7663 / 0.7208 | 7562617 | 0.0709 / 0.0742 / 0.1111 | 0.0664 / 0.0651 / 0.0875 | +0.0045 / +0.0091 / +0.0236 | C 113 vs 119 of 170, M 4 vs 14 of 170, Y 88 vs 115 of 170 |
| (c) | uniform draw, seed 2 | field | corrected | 121 | 475517 | 78660 33024 33055 78295 33162 33015 32962 33118 | 0.7403 / 0.7577 / 0.7231 | 7516635 | 0.0723 / 0.0708 / 0.1103 | 0.0659 / 0.0648 / 0.0877 | +0.0064 / +0.0060 / +0.0226 | C 114 vs 120 of 174, M 7 vs 15 of 174, Y 87 vs 117 of 174 |
| (c) | uniform draw, seed 3 | field | corrected | 121 | 477522 | 78738 33325 33023 78405 33123 33150 33320 33225 | 0.7251 / 0.7583 / 0.7282 | 7562412 | 0.0728 / 0.0726 / 0.1080 | 0.0665 / 0.0648 / 0.0876 | +0.0063 / +0.0078 / +0.0204 | C 110 vs 118 of 170, M 6 vs 14 of 170, Y 87 vs 111 of 170 |
| (d) | uniform outside the 570, seed 1 | field | corrected | 121 | 475683 | 78969 32715 32816 78502 32938 32888 33508 33065 | 0.7870 / 0.7606 / 0.7151 | 7324259 | 0.0714 / 0.0744 / 0.1106 | 0.0659 / 0.0647 / 0.0873 | +0.0055 / +0.0096 / +0.0232 | C 115 vs 121 of 169, M 4 vs 15 of 169, Y 85 vs 115 of 169 |
| (d) | uniform outside the 570, seed 2 | field | corrected | 121 | 464260 | 78011 32092 32269 77567 32265 32356 32513 32601 | 0.7616 / 0.7576 / 0.7197 | 7346242 | 0.0710 / 0.0731 / 0.1114 | 0.0660 / 0.0649 / 0.0882 | +0.0050 / +0.0083 / +0.0232 | C 111 vs 121 of 174, M 5 vs 15 of 174, Y 87 vs 116 of 174 |
| (d) | uniform outside the 570, seed 3 | field | corrected | 121 | 470238 | 78058 32520 32815 78105 32819 32601 32819 32944 | 0.7638 / 0.7625 / 0.7180 | 7284857 | 0.0707 / 0.0717 / 0.1122 | 0.0665 / 0.0651 / 0.0875 | +0.0042 / +0.0066 / +0.0247 | C 112 vs 121 of 170, M 5 vs 15 of 170, Y 83 vs 114 of 170 |
| (e) | the 121 tiles, payload 1 in 2.172 | field | corrected | 121 | 221404 | 62205 16841 16505 62118 16619 16495 16653 16756 | 0.6320 / 0.7364 / 0.7778 | 8066695 | 0.0682 / 0.0660 / 0.0916 | 0.0662 / 0.0649 / 0.0876 | +0.0020 / +0.0012 / +0.0040 | C 106 vs 108 of 162, M 7 vs 6 of 162, Y 102 vs 102 of 162 |
| (f) | real, before 453 | field | corrected | 7 | 27832 | 50695 5104 5126 50453 5075 5063 5147 5249 | 0.7116 / 0.7426 / 0.7433 | 8066695 | 0.0670 / 0.0650 / 0.0879 | 0.0662 / 0.0649 / 0.0876 | +0.0007 / +0.0001 / +0.0003 | C 80 vs 80 of 134, M 14 vs 13 of 178, Y 33 vs 35 of 95 |
| (f) | real, before 600 | field | corrected | 51 | 202589 | 61684 15939 16101 61379 15909 15951 16069 16088 | 0.6244 / 0.7421 / 0.7786 | 8066695 | 0.0709 / 0.0707 / 0.0966 | 0.0662 / 0.0649 / 0.0876 | +0.0046 / +0.0059 / +0.0090 | C 58 vs 60 of 112, M 3 vs 4 of 159, Y 7 vs 15 of 71 |
| (f) | real, before 798 | field | corrected | 121 | 480779 | 78938 33398 33349 78834 33314 33189 33180 33733 | 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.0733 / 0.0738 / 0.1021 | 0.0662 / 0.0649 / 0.0876 | +0.0071 / +0.0089 / +0.0145 | C 54 vs 60 of 112, M 1 vs 4 of 159, Y 4 vs 15 of 71 |
| (f) | real, before 1000 | field | corrected | 522 | 1850060 | 164477 118709 118615 164284 118838 118809 118491 118975 | 0.5933 / 0.7782 / 0.7643 | 8066695 | 0.0673 / 0.0747 / 0.0954 | 0.0662 / 0.0649 / 0.0876 | +0.0011 / +0.0098 / +0.0078 | C 1 vs 3 of 46, M 0 vs 0 of 118, Y 0 vs 1 of 45 |
| (f) | real, before all | field | corrected | 570 | 1994312 | 173463 127765 127455 173189 128118 127905 127428 127884 | 0.5999 / 0.7802 / 0.7597 | 8066695 | 0.0659 / 0.0745 / 0.0930 | 0.0662 / 0.0649 / 0.0876 | -0.0003 / +0.0096 / +0.0054 | C 0 vs 0 of 41, M 0 vs 0 of 115, Y 0 vs 1 of 35 |

(c) and (d), mean over the three draws and the spread (min .. max) of the difference against (a) on the same cells:

| | read | difference C (mean, min .. max) | M | Y | held-out total mean | word | dust |
|---|---|---|---|---|---|---|---|
| (c) n=3 | pose | +0.0097 (+0.0090 .. +0.0102) | +0.0207 (+0.0178 .. +0.0236) | +0.0295 (+0.0259 .. +0.0314) | 0.9569 | 1.0138 | 0.9159 |
| (c) n=3 | field | +0.0057 (+0.0045 .. +0.0064) | +0.0076 (+0.0060 .. +0.0091) | +0.0222 (+0.0204 .. +0.0236) | 0.7323 | 0.7608 | 0.7240 |
| (d) n=3 | pose | +0.0093 (+0.0085 .. +0.0103) | +0.0203 (+0.0182 .. +0.0213) | +0.0302 (+0.0297 .. +0.0306) | 1.0196 | 1.0176 | 0.9055 |
| (d) n=3 | field | +0.0049 (+0.0042 .. +0.0055) | +0.0082 (+0.0066 .. +0.0096) | +0.0237 (+0.0232 .. +0.0247) | 0.7708 | 0.7602 | 0.7176 |

(f) the selectivity curve: harm (difference against the pilots-only head, common cells) against the share of the page's 1,872 tiles fully certified:

| certificates before | fully certified tiles | share of the page | certified labels | pose: difference C / M / Y | field: difference C / M / Y |
|---|---|---|---|---|---|
| 453 | 7 | 0.004 | 27832 | +0.0014 / -0.0013 / +0.0013 | +0.0007 / +0.0001 / +0.0003 |
| 600 | 51 | 0.027 | 202589 | +0.0080 / +0.0110 / +0.0140 | +0.0046 / +0.0059 / +0.0090 |
| 798 | 121 | 0.065 | 480779 | +0.0100 / +0.0098 / +0.0190 | +0.0071 / +0.0089 / +0.0145 |
| 1000 | 522 | 0.279 | 1850060 | -0.0014 / +0.0145 / +0.0064 | +0.0011 / +0.0098 / +0.0078 |
| all | 570 | 0.304 | 1994312 | -0.0030 / +0.0150 / +0.0041 | -0.0003 / +0.0096 / +0.0054 |

## S2. Inside the head, with the field

Made by `cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py run 6` (`kind_stats` in each fit job) and `cd $SC && $PY -P $M/tables_labels.py`. (b') is the hook's 121 tiles (the real tiles before 798, truth bits); (c) is draw 1 of S1 (c). Features are the head's three (R, G, B through the aperture over the region's divisor) of the arm the gate adopted.

### S2.1 Per-state feature mean and std on the fit side, by kind

word = BCH word sites, dust = dust cells, cert = certified payload cells (the label tiles), remainder = the emitted payload cells outside the 570 tiles, by their TRUE state (the cells the head must read; not a fit population; under (a)'s read). Counts on the fit half (remainder: all).

| state | kind | variant | count | mean R / G / B | std R / G / B |
|---|---|---|---|---|---|
| W | word | (a) | 48973 | 0.6400 / 0.5419 / 0.5079 | 0.0903 / 0.1030 / 0.0976 |
| W | cert | (b') | 29965 | 0.6352 / 0.5509 / 0.5236 | 0.0898 / 0.1006 / 0.0933 |
| W | cert | (c) seed 1 | 29699 | 0.6414 / 0.5449 / 0.5117 | 0.0906 / 0.1024 / 0.0971 |
| W | remainder | (a) | 1007022 | 0.6402 / 0.5389 / 0.5043 | 0.0915 / 0.1043 / 0.0993 |
| C | dust | (a) | 3392 | 0.4199 / 0.5063 / 0.4740 | 0.0665 / 0.0895 / 0.0923 |
| C | cert | (b') | 30006 | 0.4049 / 0.5038 / 0.4892 | 0.0648 / 0.0824 / 0.0870 |
| C | cert | (c) seed 1 | 29358 | 0.4194 / 0.5072 / 0.4814 | 0.0674 / 0.0881 / 0.0911 |
| C | remainder | (a) | 1006534 | 0.4211 / 0.5055 / 0.4750 | 0.0680 / 0.0911 / 0.0931 |
| M | dust | (a) | 3382 | 0.6259 / 0.3297 / 0.3770 | 0.0889 / 0.0651 / 0.0728 |
| M | cert | (b') | 29967 | 0.6279 / 0.3258 / 0.3793 | 0.0815 / 0.0603 / 0.0664 |
| M | cert | (c) seed 1 | 29601 | 0.6282 / 0.3316 / 0.3812 | 0.0872 / 0.0642 / 0.0710 |
| M | remainder | (a) | 1008263 | 0.6261 / 0.3314 / 0.3794 | 0.0893 / 0.0652 / 0.0727 |
| CM | word | (a) | 48751 | 0.4117 / 0.3186 / 0.3920 | 0.0664 / 0.0604 / 0.0690 |
| CM | cert | (b') | 30083 | 0.4026 / 0.3136 / 0.3969 | 0.0616 / 0.0572 / 0.0636 |
| CM | cert | (c) seed 1 | 29545 | 0.4119 / 0.3201 / 0.3967 | 0.0664 / 0.0611 / 0.0696 |
| CM | remainder | (a) | 1009537 | 0.4137 / 0.3204 / 0.3937 | 0.0676 / 0.0618 / 0.0708 |
| Y | dust | (a) | 3393 | 0.6413 / 0.5443 / 0.3244 | 0.0880 / 0.0969 / 0.0580 |
| Y | cert | (b') | 29921 | 0.6453 / 0.5581 / 0.3224 | 0.0841 / 0.0925 / 0.0540 |
| Y | cert | (c) seed 1 | 29817 | 0.6429 / 0.5475 / 0.3266 | 0.0883 / 0.0962 / 0.0592 |
| Y | remainder | (a) | 1008806 | 0.6387 / 0.5406 / 0.3256 | 0.0907 / 0.0987 / 0.0601 |
| CY | dust | (a) | 3341 | 0.4099 / 0.5057 / 0.3214 | 0.0666 / 0.0860 / 0.0579 |
| CY | cert | (b') | 29848 | 0.3988 / 0.5049 / 0.3160 | 0.0619 / 0.0768 / 0.0534 |
| CY | cert | (c) seed 1 | 29617 | 0.4102 / 0.5081 / 0.3222 | 0.0667 / 0.0840 / 0.0585 |
| CY | remainder | (a) | 1007536 | 0.4110 / 0.5051 / 0.3212 | 0.0677 / 0.0874 / 0.0589 |
| MY | dust | (a) | 3391 | 0.6295 / 0.3552 / 0.2709 | 0.0855 / 0.0598 / 0.0481 |
| MY | cert | (b') | 29789 | 0.6389 / 0.3528 / 0.2650 | 0.0764 / 0.0578 / 0.0448 |
| MY | cert | (c) seed 1 | 29392 | 0.6327 / 0.3559 / 0.2720 | 0.0841 / 0.0616 / 0.0494 |
| MY | remainder | (a) | 1009697 | 0.6286 / 0.3557 / 0.2728 | 0.0871 / 0.0626 / 0.0496 |
| CMY | dust | (a) | 3401 | 0.4298 / 0.2771 / 0.2556 | 0.0739 / 0.0551 / 0.0513 |
| CMY | cert | (b') | 30332 | 0.4113 / 0.2647 / 0.2446 | 0.0640 / 0.0507 / 0.0465 |
| CMY | cert | (c) seed 1 | 29587 | 0.4291 / 0.2768 / 0.2562 | 0.0741 / 0.0552 / 0.0518 |
| CMY | remainder | (a) | 1009300 | 0.4363 / 0.2798 / 0.2594 | 0.0764 / 0.0562 / 0.0528 |

The word and dust rows of (b') and (c) equal (a)'s to 1e-8: True (same cells, same arm, same split).

### S2.2 Distance of each label kind from the remainder, per state

Per state and feature, (mean of the kind - mean of the remainder) / std of the remainder, and the kind's std over the remainder's; pilots = word for W and CM, dust for the six others.

| state | pilots: offset R / G / B | pilots: std ratio | cert (b'): offset | cert (b'): std ratio | cert (c): offset | cert (c): std ratio |
|---|---|---|---|---|---|---|
| W | -0.003 / +0.029 / +0.036 | 0.986 / 0.988 / 0.982 | -0.055 / +0.115 / +0.194 | 0.981 / 0.965 / 0.939 | +0.013 / +0.057 / +0.074 | 0.990 / 0.982 / 0.977 |
| C | -0.018 / +0.009 / -0.010 | 0.978 / 0.982 / 0.991 | -0.238 / -0.018 / +0.152 | 0.953 / 0.905 / 0.934 | -0.026 / +0.019 / +0.069 | 0.991 / 0.967 / 0.978 |
| M | -0.002 / -0.026 / -0.033 | 0.995 / 0.999 / 1.001 | +0.021 / -0.085 / -0.001 | 0.913 / 0.925 / 0.913 | +0.024 / +0.004 / +0.024 | 0.976 / 0.985 / 0.976 |
| CM | -0.031 / -0.029 / -0.024 | 0.983 / 0.977 / 0.975 | -0.164 / -0.110 / +0.044 | 0.912 / 0.926 / 0.898 | -0.027 / -0.005 / +0.042 | 0.982 / 0.989 / 0.982 |
| Y | +0.029 / +0.037 / -0.020 | 0.970 / 0.982 / 0.965 | +0.073 / +0.178 / -0.053 | 0.927 / 0.938 / 0.899 | +0.046 / +0.071 / +0.016 | 0.974 / 0.975 / 0.986 |
| CY | -0.016 / +0.006 / +0.004 | 0.984 / 0.984 / 0.983 | -0.181 / -0.003 / -0.087 | 0.914 / 0.879 / 0.907 | -0.012 / +0.034 / +0.017 | 0.986 / 0.961 / 0.994 |
| MY | +0.010 / -0.007 / -0.039 | 0.982 / 0.955 / 0.970 | +0.118 / -0.046 / -0.157 | 0.878 / 0.922 / 0.903 | +0.047 / +0.004 / -0.017 | 0.965 / 0.983 / 0.996 |
| CMY | -0.085 / -0.048 / -0.071 | 0.968 / 0.980 / 0.971 | -0.328 / -0.269 / -0.280 | 0.838 / 0.901 / 0.881 | -0.094 / -0.054 / -0.060 | 0.971 / 0.981 / 0.981 |

### S2.3 The QDA state means against the remainder's, per state

(head mean - remainder mean) / remainder std, R / G / B, the model the head reads with:

| state | (a) | (b') | (c) seed 1 |
|---|---|---|---|
| W | -0.003 / +0.029 / +0.036 | -0.022 / +0.062 / +0.096 | +0.003 / +0.040 / +0.051 |
| C | -0.018 / +0.009 / -0.010 | -0.216 / -0.015 / +0.136 | -0.025 / +0.018 / +0.060 |
| M | -0.002 / -0.026 / -0.033 | +0.018 / -0.079 / -0.004 | +0.021 / +0.001 / +0.018 |
| CM | -0.031 / -0.029 / -0.024 | -0.082 / -0.060 / +0.002 | -0.029 / -0.020 / +0.001 |
| Y | +0.029 / +0.037 / -0.020 | +0.068 / +0.164 / -0.050 | +0.044 / +0.067 / +0.012 |
| CY | -0.016 / +0.006 / +0.004 | -0.164 / -0.002 / -0.078 | -0.012 / +0.031 / +0.016 |
| MY | +0.010 / -0.007 / -0.039 | +0.107 / -0.042 / -0.145 | +0.043 / +0.003 / -0.019 |
| CMY | -0.085 / -0.048 / -0.071 | -0.304 / -0.246 / -0.259 | -0.093 / -0.053 / -0.061 |

### S2.4 The PAVA calibration population and maps

Population (both halves; word sites stay out by design), per state W C M CM Y CY MY CMY:

| variant | dust | certified | total |
|---|---|---|---|
| (a) | 0 6163 6145 0 6160 6148 6151 6155 | 0 0 0 0 0 0 0 0 | 36922 |
| (b') | 0 6163 6145 0 6160 6148 6151 6155 | 60341 60153 60123 60464 59693 60196 59533 60276 | 517701 |
| (c) seed 1 | 0 6163 6145 0 6160 6148 6151 6155 | 59516 58943 59405 59378 59709 59366 58782 59069 | 511090 |

The maps: calibrated LLR at raw LLR -8 .. 8, per plane:

| variant | plane | -8 | -7 | -6 | -5 | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) | C | -5.79 | -5.10 | -4.37 | -3.77 | -3.12 | -2.47 | -1.74 | -1.06 | -0.09 | 0.76 | 1.57 | 2.36 | 3.40 | 4.48 | 5.87 | 7.19 | 10.52 |
| (a) | M | -4.74 | -4.50 | -4.15 | -3.62 | -3.05 | -2.35 | -1.61 | -1.01 | 0.07 | 0.68 | 1.64 | 2.66 | 3.90 | 4.50 | 7.84 | 10.52 | 10.52 |
| (a) | Y | -4.56 | -4.51 | -3.93 | -3.42 | -3.06 | -2.39 | -1.92 | -1.11 | -0.16 | 0.60 | 1.73 | 3.02 | 3.93 | 4.85 | 6.23 | 9.54 | 10.52 |
| (b') | C | -5.32 | -4.64 | -4.21 | -3.64 | -3.13 | -2.52 | -1.87 | -0.95 | -0.19 | 0.77 | 1.58 | 2.57 | 3.42 | 4.36 | 5.25 | 6.05 | 7.68 |
| (b') | M | -4.99 | -4.62 | -4.26 | -3.61 | -2.94 | -2.33 | -1.71 | -0.90 | -0.09 | 0.75 | 1.70 | 2.71 | 3.99 | 4.59 | 4.73 | 5.92 | 13.16 |
| (b') | Y | -4.83 | -4.29 | -4.06 | -3.67 | -3.00 | -2.33 | -1.74 | -0.98 | -0.11 | 0.85 | 1.92 | 2.94 | 3.97 | 4.74 | 5.25 | 5.63 | 7.36 |
| (c) seed 1 | C | -5.37 | -5.04 | -4.36 | -3.68 | -3.17 | -2.43 | -1.72 | -0.91 | 0.00 | 0.86 | 1.74 | 2.55 | 3.38 | 4.51 | 5.43 | 5.83 | 7.03 |
| (c) seed 1 | M | -5.05 | -4.44 | -4.06 | -3.40 | -2.89 | -2.23 | -1.68 | -0.81 | -0.03 | 0.78 | 1.72 | 2.70 | 3.88 | 4.39 | 5.48 | 13.14 | 13.14 |
| (c) seed 1 | Y | -4.88 | -4.36 | -3.98 | -3.43 | -2.97 | -2.38 | -1.79 | -1.00 | -0.16 | 0.77 | 1.81 | 2.88 | 3.90 | 4.37 | 5.06 | 5.77 | 6.92 |

### S2.5 Reliability on the common cells (less draw 1's tiles), per plane

Error rate and share of cells by |LLR| bin; cells = emitted payload cells outside the 570 tiles and outside (c) draw 1's 121 tiles, the same cells for the three heads.

| plane | head | cells | error | mean abs LLR | share 0-1 | share 1-2 | share 2-4 | share 4-8 | share 8+ | error 0-1 | error 1-2 | error 2-4 | error 4-8 | error 8+ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C | (a) | 7562617 | 0.0664 | 3.121 | 0.108 | 0.184 | 0.395 | 0.311 | 0.003 | 0.3357 | 0.1083 | 0.0235 | 0.0034 | 0.0015 |
| C | (b') | 7562617 | 0.0742 | 3.548 | 0.111 | 0.142 | 0.358 | 0.372 | 0.018 | 0.3517 | 0.1360 | 0.0386 | 0.0058 | 0.0007 |
| C | (c) seed 1 | 7562617 | 0.0709 | 3.055 | 0.130 | 0.178 | 0.389 | 0.302 | 0.001 | 0.3111 | 0.1079 | 0.0258 | 0.0040 | 0.0055 |
| M | (a) | 7562617 | 0.0651 | 3.079 | 0.130 | 0.205 | 0.363 | 0.278 | 0.023 | 0.2963 | 0.0847 | 0.0224 | 0.0035 | 0.0008 |
| M | (b') | 7562617 | 0.0745 | 3.445 | 0.157 | 0.178 | 0.290 | 0.327 | 0.048 | 0.2985 | 0.0929 | 0.0312 | 0.0060 | 0.0008 |
| M | (c) seed 1 | 7562617 | 0.0742 | 2.975 | 0.182 | 0.218 | 0.303 | 0.289 | 0.008 | 0.2780 | 0.0731 | 0.0221 | 0.0035 | 0.0040 |
| Y | (a) | 7562617 | 0.0875 | 2.693 | 0.157 | 0.250 | 0.373 | 0.215 | 0.005 | 0.3157 | 0.1048 | 0.0284 | 0.0048 | 0.0007 |
| Y | (b') | 7562617 | 0.1071 | 3.250 | 0.169 | 0.162 | 0.311 | 0.340 | 0.018 | 0.3637 | 0.1646 | 0.0505 | 0.0096 | 0.0010 |
| Y | (c) seed 1 | 7562617 | 0.1111 | 2.597 | 0.207 | 0.204 | 0.373 | 0.215 | 0.000 | 0.3549 | 0.1231 | 0.0303 | 0.0051 | 0.0055 |

From the float16 per-cell files (`llr_<job>.npz` in the scratch dir; error needs the truth and is taken from the exact per-tile counts above): (a): 7562617 cells, mean abs LLR 3.105 / 3.063 / 2.697; (b'): 7562617 cells, mean abs LLR 3.551 / 3.427 / 3.239; (c) seed 1: 7562617 cells, mean abs LLR 3.044 / 2.977 / 2.582.

### S2.6 The context matrix as each head recorded it (`head_stats`), every fit job

| job | read | context adopted | curves applied | curves total | verdict | held-out total / word / dust |
|---|---|---|---|---|---|---|
| a_field | field | True | 24 | 24 | adopted | 0.7521 / 0.7577 / 0.7226 |
| a_pose | pose | True | 24 | 24 | adopted | 0.9911 / 1.0055 / 0.9164 |
| b_field | field | True | 24 | 24 | adopted | 0.5955 / 0.7455 / 0.7873 |
| b_pose | pose | True | 24 | 24 | adopted | 0.6999 / 0.9848 / 1.0578 |
| bx_pose | pose | True | 24 | 24 | adopted | 0.6999 / 0.9848 / 1.0578 |
| c1_field | field | True | 24 | 24 | adopted | 0.7316 / 0.7663 / 0.7208 |
| c1_pose | pose | True | 24 | 24 | adopted | 0.9466 / 1.0152 / 0.9156 |
| c2_field | field | True | 24 | 24 | adopted | 0.7403 / 0.7577 / 0.7231 |
| c2_pose | pose | True | 24 | 24 | adopted | 0.9829 / 1.0173 / 0.9103 |
| c3_field | field | True | 24 | 24 | adopted | 0.7251 / 0.7583 / 0.7282 |
| c3_pose | pose | True | 24 | 24 | adopted | 0.9411 / 1.0089 / 0.9219 |
| d1_field | field | True | 24 | 24 | adopted | 0.7870 / 0.7606 / 0.7151 |
| d1_pose | pose | True | 24 | 24 | adopted | 1.0384 / 1.0155 / 0.9029 |
| d2_field | field | True | 24 | 24 | adopted | 0.7616 / 0.7576 / 0.7197 |
| d2_pose | pose | True | 24 | 24 | adopted | 1.0124 / 1.0201 / 0.9070 |
| d3_field | field | True | 24 | 24 | adopted | 0.7638 / 0.7625 / 0.7180 |
| d3_pose | pose | True | 24 | 24 | adopted | 1.0081 / 1.0170 / 0.9066 |
| e_field | field | True | 24 | 24 | adopted | 0.6320 / 0.7364 / 0.7778 |
| e_pose | pose | True | 24 | 24 | adopted | 0.7667 / 0.9678 / 1.0329 |
| f1000_field | field | True | 24 | 24 | adopted | 0.5933 / 0.7782 / 0.7643 |
| f1000_pose | pose | True | 24 | 24 | adopted | 0.7143 / 1.0384 / 1.0010 |
| f600_field | field | True | 24 | 24 | adopted | 0.6244 / 0.7421 / 0.7786 |
| f600_pose | pose | True | 24 | 24 | adopted | 0.7697 / 0.9765 / 1.0364 |
| g_field | field | True | 24 | 24 | adopted | 0.5695 / 0.7338 / 0.8056 |
| h_pose | pose | True | 24 | 24 | adopted | 0.7369 / 0.9587 / 1.0560 |
| k1_a_field | field | False | 0 | None | None | 0.7521 / 0.7577 / 0.7226 |
| k1_a_pose | pose | False | 0 | None | None | 0.9911 / 1.0055 / 0.9164 |
| k1_b_field | field | False | 0 | None | None | 0.5955 / 0.7455 / 0.7873 |
| k1_b_pose | pose | False | 0 | None | None | 0.6999 / 0.9848 / 1.0578 |
| k1_c1_field | field | False | 0 | None | None | 0.7316 / 0.7663 / 0.7208 |
| k2_a_field | field | True | 24 | 24 | adopted | 0.7521 / 0.7577 / 0.7226 |
| k2_b_field | field | True | 24 | 24 | adopted | 0.5955 / 0.7455 / 0.7873 |
| k2_c1_field | field | True | 24 | 24 | adopted | 0.7316 / 0.7663 / 0.7208 |
| k3_b_field | field | True | 24 | 24 | adopted | 0.7521 / 0.7577 / 0.7226 |
| k3_c1_field | field | True | 24 | 24 | adopted | 0.7521 / 0.7577 / 0.7226 |

## S3. Where the harm lands: (b') against (a), with the field, per window

Made by `cd $SC && $PY -P $M/tables_labels.py` from jobs `a_field` and `b_field`. Per window: (b') error - (a) error on the window's emitted payload cells outside the 570 tiles (the same cells under both heads), 340 windows with such cells. Distance: window centre to the nearest centre of the 121 tiles, in tiles. Thinned share: the share of the window's placed cells (`local_cells_yx`) on a local row or column the placement's `print_steps` marks as dropped (sign +1), run A's CaptureSteps terms as each placement carries them (export lane1.pkl). Cyan band: centre in cell columns 640..895 (tile columns 10-13). Row, column: the window centre, in tiles.

Per-window difference, median C / M / Y: +0.0075 / +0.0092 / +0.0192; windows worse under (b'): 340 / 337 / 340; better: 0 / 3 / 0.

| covariate | Spearman rho with the difference C / M / Y | p C / M / Y | range of the covariate |
|---|---|---|---|
| (i) distance to the nearest of the 121 tiles | +0.271 / +0.177 / +0.302 | 3.7e-07 / 1.0e-03 / 1.3e-08 | 0.088 .. 17.103 |
| (ii) thinned share | -0.073 / -0.012 / -0.095 | 1.8e-01 / 8.3e-01 / 8.2e-02 | 0.074 .. 0.096 |
| (iii) in the cyan band | +0.314 / +0.070 / +0.304 | 3.3e-09 / 2.0e-01 / 1.1e-08 | 0.000 .. 1.000 |
| (iv) page row | +0.086 / +0.236 / -0.166 | 1.1e-01 / 1.1e-05 / 2.1e-03 | 0.781 .. 50.312 |
| (iv) page column | -0.060 / -0.139 / -0.034 | 2.7e-01 / 1.0e-02 / 5.3e-01 | 0.781 .. 34.625 |
| (a)'s own error on the window (per plane) | +0.497 / +0.418 / +0.530 | 1.2e-22 / 8.4e-16 / 4.8e-26 |  |

Pooled difference by group (cells summed over the group's windows):

| group | windows | cells | (a) error C / M / Y | difference C / M / Y |
|---|---|---|---|---|
| distance 0 to 1 tile | 26 | 236650 | 0.0450 / 0.0496 / 0.0589 | +0.0060 / +0.0085 / +0.0169 |
| distance 1 to 2 | 33 | 550902 | 0.0729 / 0.0729 / 0.0794 | +0.0065 / +0.0094 / +0.0181 |
| distance 2 to 4 | 83 | 1810493 | 0.0676 / 0.0672 / 0.0817 | +0.0067 / +0.0085 / +0.0185 |
| distance 4 and more | 198 | 5468650 | 0.0660 / 0.0640 / 0.0916 | +0.0083 / +0.0097 / +0.0204 |
| cyan band | 34 | 685337 | 0.1146 / 0.0666 / 0.0913 | +0.0100 / +0.0095 / +0.0224 |
| outside the band | 306 | 7381358 | 0.0617 / 0.0647 / 0.0872 | +0.0076 / +0.0094 / +0.0194 |
| thinned share above the median | 133 | 3106650 | 0.0732 / 0.0699 / 0.0886 | +0.0079 / +0.0096 / +0.0196 |
| thinned share at or below the median | 207 | 4960045 | 0.0619 / 0.0617 / 0.0870 | +0.0077 / +0.0092 / +0.0197 |

## S4. The field's selection route

Made by `cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py run 6` (jobs `dec_a_pose_*`, `dec_a_field_*`: `read_lane.decode_tiles` per tile row over the rows of the windows reaching it, all 52 x 36 tiles x 3 streams, `tiles.STAGE_SCAN`, on the evidence of the pilots-only head at the pose (`a_pose`, = M3 (i)) and through the fields (`a_field`, = M4 (i)); then `h_pose` and `g_field`, the hook with each decode's fully certified tiles as truth labels) and `cd $SC && $PY -P $M/tables_labels.py`.

| set | attempted tile-streams | certified C / M / Y | fully certified tiles | tiles with any stream | fully certified in the cyan band (cols 10-13) | fully certified among run A's 570 |
|---|---|---|---|---|---|---|
| S_pose | 5610 | 593 / 86 / 811 | 62 | 1024 | 0 | 62 |
| S_field | 5610 | 1198 / 148 / 1132 | 139 | 1395 | 0 | 139 |
| run A's record | | | 570 | | 0 | 570 |

Spatial spread of the fully certified tiles, count per tile column 0..35 and per tile row 0..51:

```
S_pose     cols:  0  1  0  8  3 10  9  3  4  0  0  0  0  0  0  0  0  0  0  7  0  0  6  9  1  1  0  0  0  0  0  0  0  0  0  0
           rows:  0  4  2  1  2  0  1  3  0  1  0  1  0  1  1  0  2  0  0  0  0  0  0  0  0  0  0  1  0  0  0  0  2  0  0  0  0  1  0  1  3  1  6  4  2  7  4  8  0  0  3  0
S_field    cols:  0  5  0 10  8 14 14  7 10  1  0  0  0  0  0  0  0  0  9 21  6  0  2 11 11  2  5  0  0  0  0  1  1  1  0  0
           rows:  0  6  4  2  3  1  4  2  1  3  1  2  0  2  3  0  0  0  0  0  0  0  0  0  0  0  1  3  0  0  0  0  1  0  3  1  0  2  1  1  4  5 11 10 10 10 10 15  3  7  7  0
run A 570  cols:  0 17  9 25 34 42 44 33 33 10  0  0  0  0  3  4  0  0 26 45 24 21 22 45 47 23 28  2  0  1  3  6  8 11  1  3
           rows: 10 16 13 12 14 15 15 16 14 15 12 14 10 11 16  2 11 12  5  2  6  5  2  2  3  5 10  9  3  3  6 10 10  5  8  7  5  9 10 16 14 15 16 17 18 23 21 23 19 13 14  8
```

Columns empty of fully certified tiles: S_pose [0, 2, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35]; S_field [0, 2, 10, 11, 12, 13, 14, 15, 16, 17, 21, 27, 28, 29, 30, 34, 35]; run A 570 [0, 10, 11, 12, 13, 16, 17, 28].

(g) and (h): the refit with the decode's fully certified tiles as labels (truth bits), against the pilots-only head of the same read, on the same cells: the remainder outside the set's fully certified tiles, and the cells outside every tile with any certified stream in the set:

| | labels | read | arm | label tiles | certified labels | held-out total / word / dust | cells | error C / M / Y | (a) same cells | difference C / M / Y |
|---|---|---|---|---|---|---|---|---|---|---|
| (h) | S_pose, outside the fully certified tiles | pose | base | 62 | 246512 | 0.7369 / 0.9587 / 1.0560 | 10998231 | 0.1041 / 0.1035 / 0.1300 | 0.0956 / 0.0990 / 0.1161 | +0.0085 / +0.0044 / +0.0138 |
| (h) | S_pose, outside any certified tile | pose | base | 62 | 246512 | 0.7369 / 0.9587 / 1.0560 | 5232356 | 0.1239 / 0.1268 / 0.1742 | 0.1135 / 0.1211 / 0.1572 | +0.0103 / +0.0056 / +0.0170 |
| (g) | S_field, outside the fully certified tiles | field | corrected | 139 | 552664 | 0.5695 / 0.7338 / 0.8056 | 10563668 | 0.0674 / 0.0663 / 0.0995 | 0.0598 / 0.0598 / 0.0790 | +0.0076 / +0.0065 / +0.0204 |
| (g) | S_field, outside any certified tile | field | corrected | 139 | 552664 | 0.5695 / 0.7338 / 0.8056 | 2829920 | 0.1079 / 0.0903 / 0.1400 | 0.0973 / 0.0810 / 0.1150 | +0.0106 / +0.0093 / +0.0250 |

## K. The three controls: which piece carries the harm (with the field; K1 also at the pose)

Made by `cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py runk 6` and `cd $SC && $PY -P $M/tables_labels.py`. The lane head on all 354 lane-1 windows. K1: `StackConfig(context=ContextConfig(variant=CONTEXT_VARIANT_OFF))`. K2: `color_region_ctx.region_context_bins` handed every row with its known mask all False (pilots included), context on; region_job emits with the same bins, so the fit and the read are both provisional. K3: `color_region.build_window_rows` keeps the certified cells' known bits and mask (their neighbours' bins are exact) but resets `states` to -1 on payload cells, so they enter neither the class model, the held-out half nor the calibration population; its control is the pilots-only head itself (K3 does not change it). Cells scored: the emitted payload cells outside the 570 tiles and outside the variant's own label tiles; the control on the same cells. Mean abs LLR on the same cells, variant / control.

| control | read | labels | job | control job | label tiles | certified labels | context (curves) | held-out total / word / dust | cells | error C / M / Y | control error C / M / Y | difference C / M / Y | mean abs LLR C / M / Y: variant / control |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| default (S1) | field | pilots only | a_field | a_field | 0 | 0 | True (24) | 0.7521 / 0.7577 / 0.7226 | 8066695 | 0.0662 / 0.0649 / 0.0876 | 0.0662 / 0.0649 / 0.0876 | +0.0000 / +0.0000 / +0.0000 | 3.123 / 3.082 / 2.694 ; 3.123 / 3.082 / 2.694 |
| default (S1) | field | (b') the 121 real tiles | b_field | a_field | 121 | 480779 | True (24) | 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.0740 / 0.0742 / 0.1073 | 0.0662 / 0.0649 / 0.0876 | +0.0078 / +0.0094 / +0.0197 | 3.550 / 3.449 / 3.251 ; 3.123 / 3.082 / 2.694 |
| default (S1) | field | (c) draw 1 | c1_field | a_field | 121 | 474168 | True (24) | 0.7316 / 0.7663 / 0.7208 | 7562617 | 0.0709 / 0.0742 / 0.1111 | 0.0664 / 0.0651 / 0.0875 | +0.0045 / +0.0091 / +0.0236 | 3.055 / 2.975 / 2.597 ; 3.121 / 3.079 / 2.693 |
| K1 context off | field | pilots only | k1_a_field | k1_a_field | 0 | 0 | False (0) | 0.7521 / 0.7577 / 0.7226 | 8066695 | 0.0993 / 0.1025 / 0.1175 | 0.0993 / 0.1025 / 0.1175 | +0.0000 / +0.0000 / +0.0000 | 3.444 / 3.468 / 2.998 ; 3.444 / 3.468 / 2.998 |
| K1 context off | field | (b') the 121 real tiles | k1_b_field | k1_a_field | 121 | 480779 | False (0) | 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.1012 / 0.1028 / 0.1181 | 0.0993 / 0.1025 / 0.1175 | +0.0018 / +0.0003 / +0.0006 | 4.052 / 3.997 / 3.717 ; 3.444 / 3.468 / 2.998 |
| K1 context off | field | (c) draw 1 | k1_c1_field | k1_a_field | 121 | 474168 | False (0) | 0.7316 / 0.7663 / 0.7208 | 7562617 | 0.0992 / 0.1025 / 0.1173 | 0.0994 / 0.1027 / 0.1174 | -0.0002 / -0.0002 / -0.0000 | 3.396 / 3.402 / 2.972 ; 3.443 / 3.466 / 2.997 |
| K2 bins provisional everywhere | field | pilots only | k2_a_field | k2_a_field | 0 | 0 | True (24) | 0.7521 / 0.7577 / 0.7226 | 8066695 | 0.0665 / 0.0651 / 0.0880 | 0.0665 / 0.0651 / 0.0880 | +0.0000 / +0.0000 / +0.0000 | 3.118 / 3.075 / 2.688 ; 3.118 / 3.075 / 2.688 |
| K2 bins provisional everywhere | field | (b') the 121 real tiles | k2_b_field | k2_a_field | 121 | 480779 | True (24) | 0.5955 / 0.7455 / 0.7873 | 8066695 | 0.0680 / 0.0656 / 0.0906 | 0.0665 / 0.0651 / 0.0880 | +0.0016 / +0.0004 / +0.0026 | 3.614 / 3.525 / 3.314 ; 3.118 / 3.075 / 2.688 |
| K2 bins provisional everywhere | field | (c) draw 1 | k2_c1_field | k2_a_field | 121 | 474168 | True (24) | 0.7316 / 0.7663 / 0.7208 | 7562617 | 0.0655 / 0.0641 / 0.0867 | 0.0666 / 0.0654 / 0.0879 | -0.0012 / -0.0013 / -0.0012 | 3.113 / 3.044 / 2.669 ; 3.117 / 3.072 / 2.687 |
| K3 known bits kept, payload labels withheld | field | (b') the 121 real tiles | k3_b_field | a_field | 121 | 0 | True (24) | 0.7521 / 0.7577 / 0.7226 | 8066695 | 0.0663 / 0.0647 / 0.0878 | 0.0662 / 0.0649 / 0.0876 | +0.0000 / -0.0002 / +0.0002 | 3.120 / 3.077 / 2.692 ; 3.123 / 3.082 / 2.694 |
| K3 known bits kept, payload labels withheld | field | (c) draw 1 | k3_c1_field | a_field | 121 | 0 | True (24) | 0.7521 / 0.7577 / 0.7226 | 7562617 | 0.0664 / 0.0650 / 0.0876 | 0.0664 / 0.0651 / 0.0875 | +0.0000 / -0.0001 / +0.0002 | 3.117 / 3.076 / 2.696 ; 3.121 / 3.079 / 2.693 |
| default (S1) | pose | pilots only | a_pose | a_pose | 0 | 0 | True (24) | 0.9911 / 1.0055 / 0.9164 | 8066695 | 0.1107 / 0.1151 / 0.1341 | 0.1107 / 0.1151 / 0.1341 | +0.0000 / +0.0000 / +0.0000 | 2.433 / 2.274 / 2.111 ; 2.433 / 2.274 / 2.111 |
| default (S1) | pose | (b') the 121 real tiles | b_pose | a_pose | 121 | 480779 | True (24) | 0.6999 / 0.9848 / 1.0578 | 8066695 | 0.1215 / 0.1253 / 0.1597 | 0.1107 / 0.1151 / 0.1341 | +0.0108 / +0.0103 / +0.0256 | 3.012 / 2.917 / 2.843 ; 2.433 / 2.274 / 2.111 |
| default (S1) | pose | (c) draw 1 | c1_pose | a_pose | 121 | 474168 | True (24) | 0.9466 / 1.0152 / 0.9156 | 7562617 | 0.1207 / 0.1334 / 0.1649 | 0.1109 / 0.1156 / 0.1338 | +0.0098 / +0.0178 / +0.0312 | 2.320 / 2.182 / 1.993 ; 2.431 / 2.271 / 2.111 |
| K1 context off | pose | pilots only | k1_a_pose | k1_a_pose | 0 | 0 | False (0) | 0.9911 / 1.0055 / 0.9164 | 8066695 | 0.1421 / 0.1496 / 0.1573 | 0.1421 / 0.1496 / 0.1573 | +0.0000 / +0.0000 / +0.0000 | 2.876 / 2.823 / 2.461 ; 2.876 / 2.823 / 2.461 |
| K1 context off | pose | (b') the 121 real tiles | k1_b_pose | k1_a_pose | 121 | 480779 | False (0) | 0.6999 / 0.9848 / 1.0578 | 8066695 | 0.1438 / 0.1497 / 0.1576 | 0.1421 / 0.1496 / 0.1573 | +0.0016 / +0.0001 / +0.0002 | 3.584 / 3.608 / 3.379 ; 2.876 / 2.823 / 2.461 |

The harm (difference against the matching pilots-only control), side by side:

| control | read | (b') C / M / Y | (c) draw 1 C / M / Y |
|---|---|---|---|
| default (S1) | field | +0.0078 / +0.0094 / +0.0197 | +0.0045 / +0.0091 / +0.0236 |
| K1 context off | field | +0.0018 / +0.0003 / +0.0006 | -0.0002 / -0.0002 / -0.0000 |
| K2 bins provisional everywhere | field | +0.0016 / +0.0004 / +0.0026 | -0.0012 / -0.0013 / -0.0012 |
| K3 known bits kept, payload labels withheld | field | +0.0000 / -0.0002 / +0.0002 | +0.0000 / -0.0001 / +0.0002 |
| default (S1) | pose | +0.0108 / +0.0103 / +0.0256 | +0.0098 / +0.0178 / +0.0312 |
| K1 context off | pose | +0.0016 / +0.0001 / +0.0002 |  |

The pilots-only controls against each other (the same labels; what the control alone does to the read), on the 8,066,695 common cells:

| pilots-only head | read | error C / M / Y | against the default pilots-only head |
|---|---|---|---|
| a_field | field | 0.0662 / 0.0649 / 0.0876 | +0.0000 / +0.0000 / +0.0000 |
| k1_a_field | field | 0.0993 / 0.1025 / 0.1175 | +0.0331 / +0.0377 / +0.0300 |
| k2_a_field | field | 0.0665 / 0.0651 / 0.0880 | +0.0002 / +0.0003 / +0.0004 |
| a_pose | pose | 0.1107 / 0.1151 / 0.1341 | +0.0000 / +0.0000 / +0.0000 |
| k1_a_pose | pose | 0.1421 / 0.1496 / 0.1573 | +0.0314 / +0.0345 / +0.0232 |

## Cost per job

| job | kind | cpu s | wall s | fit cpu s (region_job) |
|---|---|---|---|---|
| a_field | fit | 70.3 | 71.3 | 46.2 |
| a_pose | fit | 68.4 | 69.4 | 40.1 |
| b_field | fit | 94.4 | 95.3 | 69.4 |
| b_pose | fit | 91.6 | 92.6 | 62.3 |
| bx_pose | fit | 90.8 | 91.4 | 63.8 |
| c1_field | fit | 95.2 | 96.2 | 69.7 |
| c1_pose | fit | 92.4 | 92.7 | 61.2 |
| c2_field | fit | 96.1 | 96.4 | 69.6 |
| c2_pose | fit | 93.6 | 94.0 | 62.4 |
| c3_field | fit | 95.6 | 95.9 | 69.9 |
| c3_pose | fit | 93.1 | 93.5 | 62.0 |
| d1_field | fit | 95.0 | 95.4 | 69.8 |
| d1_pose | fit | 92.5 | 92.9 | 62.1 |
| d2_field | fit | 95.8 | 96.1 | 69.6 |
| d2_pose | fit | 92.7 | 93.0 | 61.1 |
| d3_field | fit | 94.9 | 95.3 | 69.1 |
| d3_pose | fit | 92.4 | 92.7 | 61.3 |
| dec_a_field_0 | decode | 65.9 | 66.2 | nan |
| dec_a_field_17 | decode | 79.2 | 79.5 | nan |
| dec_a_field_35 | decode | 70.2 | 70.5 | nan |
| dec_a_pose_0 | decode | 83.5 | 84.0 | nan |
| dec_a_pose_17 | decode | 99.9 | 100.4 | nan |
| dec_a_pose_35 | decode | 86.2 | 86.5 | nan |
| e_field | fit | 78.8 | 79.0 | 56.1 |
| e_pose | fit | 76.4 | 76.8 | 49.3 |
| f1000_field | fit | 148.4 | 148.6 | 128.0 |
| f1000_pose | fit | 149.5 | 150.1 | 124.9 |
| f600_field | fit | 77.3 | 77.4 | 54.7 |
| f600_pose | fit | 77.8 | 78.1 | 51.0 |
| g_field | fit | 75.6 | 75.9 | 71.8 |
| h_pose | fit | 55.2 | 55.4 | 51.9 |
| k1_a_field | fit | 26.6 | 26.7 | 23.8 |
| k1_a_pose | fit | 20.3 | 20.3 | 17.5 |
| k1_b_field | fit | 32.3 | 32.4 | 28.5 |
| k1_b_pose | fit | 24.0 | 24.2 | 20.3 |
| k1_c1_field | fit | 32.2 | 32.4 | 28.5 |
| k2_a_field | fit | 48.3 | 48.5 | 45.5 |
| k2_b_field | fit | 71.3 | 71.5 | 67.8 |
| k2_c1_field | fit | 71.5 | 71.6 | 68.0 |
| k3_b_field | fit | 47.4 | 47.5 | 44.7 |
| k3_c1_field | fit | 47.2 | 47.3 | 44.6 |
| total | | 3189.9 | | |

