# e049_colour_head_window: M4, the plane field (2026-11-22)

The lane head on all 354 lane-1 windows, M3's four certificate variants, with run A's standing plane fields fed to `region_job(..., plane_fields=...)`: `build_region_inputs` samples the base arm (at the pose) and the corrected arm (through the fields, `color_region.row_offsets` -> `field_offsets`), and `select_registration_arm`'s three-way gate (`improves`) picks. Made by:

```
cd $SC && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee $PY -P $M/export_fields.py $SC/fields_A.pkl
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M $PY -P $M/run_fields.py m4 4
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M $PY -P $M/tables_fields.py
```
with S = the placement-sawtooth-ea6003 worktree, M = this folder, SC = the session scratchpad's `window2/`, PY = the repo env's python (RUN.md).

The fields (run A's facts.npz holds three PlaneField facts, one a plane, all at the ordinal shown, the final solve of run A's record: the M4 variants with certificates before 453 and 798 pair those labels with a field that did not stand then (run A's lane-1 refit at 798 placements came before its first field solve, COLOUR-HEAD-2026-11-21); `export_fields.py`). |delta| over the tile grid in printed dots, page axes:

| page | plane | ordinal | tiles | n_observations | n_captures | |delta| median | p90 | max | mean dx | mean dy |
|---|---|---|---|---|---|---|---|---|---|---|
| 6 | C | 5298 | 52x36 | 1846 | 1 | 0.436 | 0.731 | 0.905 | 0.363 | -0.258 |
| 6 | M | 5298 | 52x36 | 1856 | 1 | 0.436 | 0.731 | 0.905 | -0.363 | 0.258 |
| 6 | Y | 5298 | 52x36 | 1807 | 1 | 0.273 | 0.556 | 0.972 | -0.193 | -0.017 |

The gate, per variant: the two arms' held-out legs (QDA 8-state NLL on the held-out half, nats a cell; total over every held-out known cell, word over the BCH word sites, dust over the dust cells), as the observer on `color_region_head.fit_detector` recorded them (base first, corrected second, the order `select_registration_arm` calls them), and `improves(corrected, base)` recomputed from them:

| variant | fit_detector calls | corrected arm built | head adopted | head field_revision | base total | base word | base dust | corrected total | corrected word | corrected dust | improves(corrected, base) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| i_none | 2 | 1 | corrected | 5298 | 0.9911 | 1.0055 | 0.9164 | 0.7521 | 0.7577 | 0.7226 | adopt (fails: -) |
| ii_lt453 | 2 | 1 | corrected | 5298 | 0.9244 | 0.9814 | 0.9528 | 0.7116 | 0.7426 | 0.7433 | adopt (fails: -) |
| iii_lt798 | 2 | 1 | corrected | 5298 | 0.6999 | 0.9848 | 1.0578 | 0.5955 | 0.7455 | 0.7873 | adopt (fails: -) |
| iv_all | 2 | 1 | corrected | 5298 | 0.7273 | 1.0402 | 0.9917 | 0.5999 | 0.7802 | 0.7597 | adopt (fails: -) |

Per variant, M3 beside M4: the head's legs, the cell error over the emitted payload cells and over the common cells (outside the 570 tiles all of run A's certificates fully certify, the same cells as M3):

| variant | read | arm | certificates | fully certified tiles in cover | held-out total | word | dust | context curves | fit cpu s | emitted cells | C | M | Y | common cells | C | M | Y |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| i_none | M3 (no fields) | base | 0 | 0 | 0.9911 | 1.0055 | 0.9164 | 24 | 38.1 | 11323593 | 0.0940 | 0.0970 | 0.1140 | 8066695 | 0.1107 | 0.1151 | 0.1341 |
| i_none | M4 (fields) | corrected | 0 | 0 | 0.7521 | 0.7577 | 0.7226 | 24 | 44.9 | 11323593 | 0.0578 | 0.0578 | 0.0763 | 8066695 | 0.0662 | 0.0649 | 0.0876 |
| ii_lt453 | M3 (no fields) | base | 918 | 7 | 0.9244 | 0.9814 | 0.9528 | 24 | 44.8 | 11285512 | 0.0947 | 0.0959 | 0.1145 | 8066695 | 0.1121 | 0.1137 | 0.1354 |
| ii_lt453 | M4 (fields) | corrected | 918 | 7 | 0.7116 | 0.7426 | 0.7433 | 24 | 47.6 | 11285512 | 0.0580 | 0.0575 | 0.0760 | 8066695 | 0.0670 | 0.0650 | 0.0879 |
| iii_lt798 | M3 (no fields) | base | 1591 | 121 | 0.6999 | 0.9848 | 1.0578 | 24 | 66.9 | 10661453 | 0.1051 | 0.1090 | 0.1332 | 8066695 | 0.1208 | 0.1248 | 0.1531 |
| iii_lt798 | M4 (fields) | corrected | 1591 | 121 | 0.5955 | 0.7455 | 0.7873 | 24 | 69.3 | 10661453 | 0.0646 | 0.0665 | 0.0900 | 8066695 | 0.0733 | 0.0738 | 0.1021 |
| iv_all | M3 (no fields) | base | 3398 | 570 | 0.7273 | 1.0402 | 0.9917 | 24 | 136.0 | 8066695 | 0.1078 | 0.1301 | 0.1382 | 8066695 | 0.1078 | 0.1301 | 0.1382 |
| iv_all | M4 (fields) | corrected | 3398 | 570 | 0.5999 | 0.7802 | 0.7597 | 24 | 140.0 | 8066695 | 0.0659 | 0.0745 | 0.0930 | 8066695 | 0.0659 | 0.0745 | 0.0930 |

The block decode (tile rows 0-4, all 36 columns, 180 tile-streams a stream): certified / attempted_failed / below_attempt_floor / certified and not among the certificates given / tile-streams of the block among the certificates given:

| variant | read | C | M | Y | evidence rows |
|---|---|---|---|---|---|
| i_none | M3 | 71 / 107 / 2 / 71 / 0 | 9 / 166 / 5 / 9 / 0 | 102 / 76 / 2 / 102 / 0 | 33 |
| i_none | M4 | 126 / 52 / 2 / 126 / 0 | 15 / 160 / 5 / 15 / 0 | 120 / 58 / 2 / 120 / 0 | 33 |
| ii_lt453 | M3 | 71 / 105 / 2 / 27 / 44 | 9 / 164 / 5 / 9 / 0 | 100 / 76 / 2 / 17 / 83 | 33 |
| ii_lt453 | M4 | 124 / 52 / 2 / 80 / 44 | 14 / 159 / 5 / 14 / 0 | 116 / 60 / 2 / 33 / 83 | 33 |
| iii_lt798 | M3 | 56 / 104 / 2 / 7 / 50 | 2 / 155 / 5 / 0 / 3 | 85 / 75 / 2 / 0 / 91 | 33 |
| iii_lt798 | M4 | 104 / 56 / 2 / 54 / 50 | 3 / 154 / 5 / 1 / 3 | 92 / 68 / 2 / 4 / 91 | 33 |
| iv_all | M3 | 35 / 78 / 2 / 0 / 74 | 0 / 110 / 5 / 0 / 0 | 47 / 66 / 2 / 0 / 80 | 31 |
| iv_all | M4 | 69 / 44 / 2 / 0 / 74 | 0 / 110 / 5 / 0 / 0 | 69 / 44 / 2 / 0 / 80 | 31 |

On the block's tile-streams NOT among the certificates given to the variant: count of such tile-streams: certified under M4 (fields) / under M3 (same certificates, no fields) / under M3 (i) (no certificates, no fields); in brackets the tile-streams M4 certifies and M3 of the same variant does not, and the reverse:

| variant | C | M | Y |
|---|---|---|---|
| i_none | 180: 126 / 71 / 71 (+57 -2) | 180: 15 / 9 / 9 (+7 -1) | 180: 120 / 102 / 102 (+19 -1) |
| ii_lt453 | 134: 80 / 27 / 26 (+53 -0) | 178: 14 / 9 / 7 (+8 -3) | 95: 33 / 17 / 19 (+16 -0) |
| iii_lt798 | 112: 54 / 7 / 11 (+48 -1) | 159: 1 / 0 / 0 (+1 -0) | 71: 4 / 0 / 5 (+4 -0) |
| iv_all | 41: 0 / 0 / 0 (+0 -0) | 115: 0 / 0 / 0 (+0 -0) | 35: 0 / 0 / 1 (+0 -0) |

The fields' own effect, (i): the gate adopted the corrected arm, so the base arm under the same inputs (the corrected arm forced off) is M3 (i), `lane.pkl`, not re-run, and M4 (i) against M3 (i) in the rows above is the fields' own effect (per-window scores of M4 (i) identical to M3 (i): False). The base arm's legs under M4 equal M3's head legs (to 1e-12) in the variants: i_none, ii_lt453, iii_lt798, iv_all.

The fields' effect on (i) per window (emitted payload cells of each window's row; the cyan band is the windows with their centre in tile columns 10-13): pooled error M3 (i) -> M4 (i), windows better / worse under M4, median per-window change:

| windows | count | C | M | Y | better / worse C | M | Y | median d C | M | Y |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 354 | 0.0940 -> 0.0578 | 0.0970 -> 0.0578 | 0.1140 -> 0.0763 | 353 / 1 | 331 / 23 | 312 / 42 | -0.0312 | -0.0323 | -0.0205 |
| cyan band | 34 | 0.1830 -> 0.1143 | 0.1478 -> 0.0665 | 0.0839 -> 0.0914 | 34 / 0 | 32 / 2 | 6 / 28 | -0.0716 | -0.0743 | 0.0064 |
| outside the band | 320 | 0.0881 -> 0.0541 | 0.0937 -> 0.0572 | 0.1160 -> 0.0753 | 319 / 1 | 299 / 21 | 306 / 14 | -0.0281 | -0.0259 | -0.0251 |

M4 stage: 4 processes, wall 160.6 s, sum of job cpu 385.5 s.
