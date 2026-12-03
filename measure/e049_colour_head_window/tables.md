# e049_colour_head_window: tables
Every table below was made by `PYTHONPATH=<tree 1ad387ee>:measure/e049_colour_head_window <env>/bin/python -P measure/e049_colour_head_window/run.py tables` from the stage pickles (`run.py lane`, `run.py m1`, `run.py m2`, `run.py m3`; RUN.md). Errors: the per-plane share of payload (cargo) cells whose sign(LLR) disagrees with the truth (LLR > 0 read as bit 1, an exact zero as bit 0). Placements: run A's as stored in facts.npz (final, refined), not the birth affine. Lane 1, 354 windows. Record: run A's first lane-1 colour fire came at 233 commits, with 29 lane-1 windows committed before it.

## M1: the head per window
(a) the head fitted on the window alone; (b) on the window and its ring (every lane-1 window whose extent intersects the window's extent dilated by 160 cells a side, the window included); (c) the lane head fitted once on all 354 windows. Pilots only. Each window scored on its own row from its own fit (c: from the lane fit). Ring sizes (b): min 9, median 25, max 38.

CalibrateAdopted reasons: (a) {'accepted': 353, 'heldout_split_missing_state': 1}; (b) {'accepted': 354}; (c) accepted.

### M1.1 Per-plane cell error over the windows

| head | plane | windows scored | median | p10 | p90 | pooled | median mean abs LLR | median zero share | p90 zero share |
|---|---|---|---|---|---|---|---|---|---|
| a | C | 353 | 0.1279 | 0.0784 | 0.2358 | 0.1373 | 2.675 | 0.00000 | 0.04250 |
| a | M | 353 | 0.1332 | 0.0813 | 0.4908 | 0.1486 | 2.599 | 0.00000 | 1.00000 |
| a | Y | 353 | 0.1438 | 0.0804 | 0.5006 | 0.1856 | 2.449 | 0.00000 | 1.00000 |
| b | C | 354 | 0.0893 | 0.0450 | 0.1858 | 0.0982 | 2.554 | 0.00000 | 0.00000 |
| b | M | 354 | 0.0977 | 0.0490 | 0.1733 | 0.1036 | 2.321 | 0.00000 | 0.00000 |
| b | Y | 354 | 0.0980 | 0.0508 | 0.2192 | 0.1207 | 2.438 | 0.00000 | 0.00000 |
| c | C | 354 | 0.0840 | 0.0428 | 0.1823 | 0.0940 | 2.485 | 0.00000 | 0.00000 |
| c | M | 354 | 0.0884 | 0.0435 | 0.1640 | 0.0970 | 2.344 | 0.00000 | 0.00000 |
| c | Y | 354 | 0.0908 | 0.0452 | 0.2125 | 0.1140 | 2.158 | 0.00000 | 0.00000 |

### M1.2 Paired difference per window against the lane head (c), all windows

| difference | plane | windows | median | p10 | p90 | count below 0 (window head better) | count above 0 (lane head better) | ties |
|---|---|---|---|---|---|---|---|---|
| (a)-(c) | C | 353 | 0.0380 | 0.0230 | 0.0609 | 0 | 353 | 0 |
| (a)-(c) | M | 353 | 0.0400 | 0.0278 | 0.2714 | 0 | 353 | 0 |
| (a)-(c) | Y | 353 | 0.0381 | 0.0215 | 0.3321 | 6 | 347 | 0 |
| (b)-(c) | C | 354 | 0.0036 | 0.0004 | 0.0090 | 28 | 326 | 0 |
| (b)-(c) | M | 354 | 0.0053 | 0.0014 | 0.0149 | 6 | 347 | 1 |
| (b)-(c) | Y | 354 | 0.0057 | 0.0007 | 0.0148 | 26 | 327 | 1 |

### M1.3 Transfer: each window's own head (a) applied by assembly_job to the other windows of its ring, against the lane head (c) on the same windows

Per window head: the error pooled over the cells of its ring's other windows. The assembly batch is the ring's other windows (context bins over that batch; the one-window heads with a context matrix apply it there).

| plane | window heads | median (a) on own window | median (a) on ring others | median (c) on the same | median diff | p10 diff | p90 diff | count transfer better | count lane better | pooled transfer | pooled (c) same cells |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C | 353 | 0.1279 | 0.1338 | 0.0933 | 0.0382 | 0.0280 | 0.0677 | 0 | 353 | 0.1564 | 0.0954 |
| M | 353 | 0.1332 | 0.1433 | 0.1015 | 0.0410 | 0.0291 | 0.3561 | 0 | 353 | 0.1690 | 0.1002 |
| Y | 353 | 0.1438 | 0.1441 | 0.0980 | 0.0365 | 0.0256 | 0.3676 | 0 | 353 | 0.1988 | 0.1109 |

### M1.4 The heads: context, held-out loss, labels on the fit side

| head | context matrix adopted (count) | curves applied median | p10 | p90 | heldout_loss median | p10 | p90 | context verdict reasons |
|---|---|---|---|---|---|---|---|---|
| a | 171 | 0 | 0 | 8 | 1.0312 | 0.7283 | 1.2639 | {'adopted': 171, 'region_gate_failed': 168, 'no_curve_adopted': 14, None: 1} |
| b | 354 | 23 | 21 | 24 | 0.9864 | 0.8475 | 1.1324 | {'adopted': 354} |
| c (lane) | 1 | 24 |  |  | 0.9911 |  |  | adopted |

Labels on the fit side per state:

| head | W | C | M | CM | Y | CY | MY | CMY |
|---|---|---|---|---|---|---|---|---|
| a median | 242 | 16 | 16 | 240 | 16 | 16 | 16 | 16 |
| a min | 40 | 1 | 1 | 31 | 1 | 1 | 1 | 1 |
| a max | 285 | 27 | 26 | 284 | 25 | 25 | 28 | 25 |
| b median | 3712 | 256 | 252 | 3647 | 250 | 249 | 253 | 258 |
| b min | 1375 | 95 | 95 | 1449 | 93 | 89 | 94 | 103 |
| b max | 4959 | 352 | 344 | 4832 | 353 | 341 | 350 | 351 |
| c (lane) | 48973 | 3392 | 3382 | 48751 | 3393 | 3341 | 3391 | 3401 |

Planes the head left unsupported (they emit exactly 0.0, an erasure):

| head | heads | C unsupported | M unsupported | Y unsupported | any plane | of them 100-cell windows | of them 200-cell windows | reasons |
|---|---|---|---|---|---|---|---|---|
| a | 353 | 31 | 37 | 68 | 92 | 50 | 42 | qda_collapsed:C, qda_collapsed:M, qda_collapsed:Y |
| b | 354 | 0 | 0 | 0 | 0 | 0 | 0 |  |
| c (lane) | 1 | 0 | 0 | 0 | 0 |  |  |  |

(56 of the 354 lane-1 windows are 100 x 100 cells, 298 are 200 x 200.)

### M1.5 QDA state means across windows: spread against the lane head and against sampling

Per state and feature (R, G, B over the divisor 255): the lane head's mean; the std across windows of the window heads' means; the RMS of (window mean - lane mean); the expected sampling spread, the RMS over windows of the window's own fit-side per-state std over sqrt(n); the ratio std / expected. Heads that refused are left out.

Window heads (a), 353 windows:

| state | feature | lane mean | std across windows | RMS vs lane | expected sampling (RMS SE) | ratio std/expected |
|---|---|---|---|---|---|---|
| W | R | 0.6314 | 0.0145 | 0.0144 | 0.0078 | 1.85 |
| W | G | 0.5369 | 0.0176 | 0.0175 | 0.0086 | 2.04 |
| W | B | 0.4992 | 0.0165 | 0.0164 | 0.0078 | 2.10 |
| C | R | 0.4283 | 0.0297 | 0.0296 | 0.0236 | 1.26 |
| C | G | 0.4951 | 0.0308 | 0.0308 | 0.0281 | 1.10 |
| C | B | 0.4690 | 0.0342 | 0.0342 | 0.0281 | 1.22 |
| M | R | 0.6170 | 0.0309 | 0.0309 | 0.0285 | 1.08 |
| M | G | 0.3453 | 0.0274 | 0.0274 | 0.0253 | 1.08 |
| M | B | 0.3757 | 0.0253 | 0.0253 | 0.0228 | 1.11 |
| CM | R | 0.4253 | 0.0153 | 0.0154 | 0.0062 | 2.50 |
| CM | G | 0.3303 | 0.0116 | 0.0116 | 0.0053 | 2.19 |
| CM | B | 0.3902 | 0.0108 | 0.0108 | 0.0056 | 1.94 |
| Y | R | 0.6349 | 0.0312 | 0.0312 | 0.0290 | 1.07 |
| Y | G | 0.5363 | 0.0373 | 0.0373 | 0.0298 | 1.25 |
| Y | B | 0.3312 | 0.0240 | 0.0240 | 0.0191 | 1.25 |
| CY | R | 0.4252 | 0.0327 | 0.0327 | 0.0248 | 1.32 |
| CY | G | 0.4911 | 0.0281 | 0.0281 | 0.0268 | 1.05 |
| CY | B | 0.3288 | 0.0241 | 0.0241 | 0.0195 | 1.24 |
| MY | R | 0.6228 | 0.0322 | 0.0324 | 0.0283 | 1.14 |
| MY | G | 0.3644 | 0.0232 | 0.0232 | 0.0200 | 1.16 |
| MY | B | 0.2769 | 0.0182 | 0.0182 | 0.0155 | 1.18 |
| CMY | R | 0.4220 | 0.0288 | 0.0288 | 0.0205 | 1.41 |
| CMY | G | 0.2715 | 0.0224 | 0.0224 | 0.0169 | 1.33 |
| CMY | B | 0.2503 | 0.0200 | 0.0200 | 0.0145 | 1.38 |

Window heads (b), 354 windows:

| state | feature | lane mean | std across windows | RMS vs lane | expected sampling (RMS SE) | ratio std/expected |
|---|---|---|---|---|---|---|
| W | R | 0.6314 | 0.0074 | 0.0074 | 0.0017 | 4.40 |
| W | G | 0.5369 | 0.0090 | 0.0090 | 0.0019 | 4.75 |
| W | B | 0.4992 | 0.0080 | 0.0080 | 0.0017 | 4.59 |
| C | R | 0.4283 | 0.0118 | 0.0118 | 0.0050 | 2.35 |
| C | G | 0.4951 | 0.0083 | 0.0083 | 0.0060 | 1.37 |
| C | B | 0.4690 | 0.0087 | 0.0087 | 0.0063 | 1.39 |
| M | R | 0.6170 | 0.0070 | 0.0070 | 0.0063 | 1.11 |
| M | G | 0.3453 | 0.0098 | 0.0098 | 0.0051 | 1.93 |
| M | B | 0.3757 | 0.0067 | 0.0067 | 0.0050 | 1.35 |
| CM | R | 0.4253 | 0.0081 | 0.0081 | 0.0013 | 6.10 |
| CM | G | 0.3303 | 0.0078 | 0.0078 | 0.0012 | 6.58 |
| CM | B | 0.3902 | 0.0050 | 0.0050 | 0.0012 | 4.06 |
| Y | R | 0.6349 | 0.0065 | 0.0065 | 0.0062 | 1.04 |
| Y | G | 0.5363 | 0.0093 | 0.0093 | 0.0068 | 1.37 |
| Y | B | 0.3312 | 0.0076 | 0.0076 | 0.0042 | 1.78 |
| CY | R | 0.4252 | 0.0117 | 0.0117 | 0.0052 | 2.24 |
| CY | G | 0.4911 | 0.0075 | 0.0075 | 0.0058 | 1.30 |
| CY | B | 0.3288 | 0.0081 | 0.0081 | 0.0042 | 1.90 |
| MY | R | 0.6228 | 0.0063 | 0.0063 | 0.0059 | 1.06 |
| MY | G | 0.3644 | 0.0063 | 0.0063 | 0.0045 | 1.38 |
| MY | B | 0.2769 | 0.0074 | 0.0074 | 0.0035 | 2.09 |
| CMY | R | 0.4220 | 0.0099 | 0.0099 | 0.0047 | 2.11 |
| CMY | G | 0.2715 | 0.0066 | 0.0066 | 0.0037 | 1.77 |
| CMY | B | 0.2503 | 0.0080 | 0.0080 | 0.0033 | 2.45 |


### M1.6 Spearman correlation with the window's page column (centre x) and row (centre y)

Head (a) state means, 353 windows:

| state | feature | rho vs column | p | rho vs row | p |
|---|---|---|---|---|---|
| W | R | 0.234 | 8.5e-06 | 0.300 | 9e-09 |
| W | G | 0.030 | 0.57 | 0.408 | 1.3e-15 |
| W | B | -0.246 | 2.9e-06 | 0.020 | 0.71 |
| C | R | 0.027 | 0.61 | 0.125 | 0.018 |
| C | G | 0.066 | 0.21 | 0.150 | 0.0048 |
| C | B | -0.034 | 0.53 | -0.092 | 0.086 |
| M | R | 0.021 | 0.7 | -0.004 | 0.95 |
| M | G | 0.157 | 0.0031 | 0.010 | 0.85 |
| M | B | -0.113 | 0.034 | -0.152 | 0.0043 |
| CM | R | 0.093 | 0.08 | 0.007 | 0.9 |
| CM | G | 0.221 | 2.7e-05 | 0.290 | 2.8e-08 |
| CM | B | -0.228 | 1.5e-05 | -0.119 | 0.025 |
| Y | R | 0.108 | 0.043 | 0.009 | 0.87 |
| Y | G | -0.103 | 0.053 | 0.224 | 2.1e-05 |
| Y | B | 0.165 | 0.0018 | 0.062 | 0.24 |
| CY | R | 0.038 | 0.48 | 0.044 | 0.41 |
| CY | G | 0.037 | 0.48 | 0.216 | 4.4e-05 |
| CY | B | 0.167 | 0.0016 | -0.031 | 0.57 |
| MY | R | -0.004 | 0.95 | -0.132 | 0.013 |
| MY | G | 0.011 | 0.84 | -0.039 | 0.46 |
| MY | B | 0.116 | 0.029 | -0.095 | 0.075 |
| CMY | R | 0.043 | 0.42 | -0.242 | 4.1e-06 |
| CMY | G | 0.007 | 0.9 | -0.133 | 0.013 |
| CMY | B | -0.066 | 0.21 | -0.318 | 1e-09 |

The per-window error (the (c) row asked for; (a) and (b) beside it):

| error under | plane | windows | rho vs column | p | rho vs row | p |
|---|---|---|---|---|---|---|
| (c) | C | 354 | -0.074 | 0.16 | 0.009 | 0.86 |
| (c) | M | 354 | 0.075 | 0.16 | -0.039 | 0.46 |
| (c) | Y | 354 | 0.236 | 7.2e-06 | 0.034 | 0.52 |
| (a) | C | 353 | -0.012 | 0.82 | -0.024 | 0.66 |
| (a) | M | 353 | 0.115 | 0.03 | -0.105 | 0.049 |
| (a) | Y | 353 | 0.264 | 4.7e-07 | 0.033 | 0.54 |
| (b) | C | 354 | -0.073 | 0.17 | 0.033 | 0.54 |
| (b) | M | 354 | 0.064 | 0.23 | -0.091 | 0.087 |
| (b) | Y | 354 | 0.259 | 7.7e-07 | 0.074 | 0.16 |

### M1.7 The cyan band (centre column in 640..895, tile columns 10 to 13) and outside

| windows | count | plane | median (a) | median (b) | median (c) | pooled (c) | median (a)-(c) | (a) better / worse | median (b)-(c) | (b) better / worse |
|---|---|---|---|---|---|---|---|---|---|---|
| in band | 34 | C | 0.2570 | 0.1833 | 0.1776 | 0.1830 | 0.0487 | 0/34 | 0.0054 | 5/29 |
| in band | 34 | M | 0.2418 | 0.1513 | 0.1409 | 0.1478 | 0.0702 | 0/34 | 0.0119 | 1/33 |
| in band | 34 | Y | 0.1482 | 0.0909 | 0.0816 | 0.0839 | 0.0479 | 0/34 | 0.0065 | 1/33 |
| outside | 320 | C | 0.1221 | 0.0838 | 0.0793 | 0.0881 | 0.0380 | 0/319 | 0.0036 | 23/297 |
| outside | 320 | M | 0.1275 | 0.0915 | 0.0842 | 0.0937 | 0.0391 | 0/319 | 0.0051 | 5/314 |
| outside | 320 | Y | 0.1438 | 0.1038 | 0.0963 | 0.1160 | 0.0376 | 6/313 | 0.0056 | 25/294 |

Median head (a) state means, the cyan-bearing states:

| windows | heads | C R | C G | C B | CM R | CM G | CM B | CY R | CY G | CY B | CMY R | CMY G | CMY B |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| in band | 34 | 0.451 | 0.486 | 0.466 | 0.446 | 0.335 | 0.393 | 0.468 | 0.491 | 0.322 | 0.426 | 0.277 | 0.254 |
| outside | 319 | 0.424 | 0.498 | 0.468 | 0.424 | 0.330 | 0.390 | 0.419 | 0.490 | 0.328 | 0.420 | 0.269 | 0.249 |

### M1.8 The PAVA maps at fixed raw LLRs

| plane | raw LLR | lane (c) | (a) median | (a) p10 | (a) p90 | (b) median | (b) p10 | (b) p90 |
|---|---|---|---|---|---|---|---|---|
| C | -8 | -5.906 | -5.215 | -5.268 | -3.932 | -6.256 | -8.023 | -5.144 |
| C | -4 | -3.158 | -2.828 | -3.891 | -1.971 | -3.270 | -3.608 | -2.942 |
| C | -2 | -1.731 | -1.673 | -2.358 | -1.025 | -1.764 | -2.076 | -1.503 |
| C | +0 | -0.148 | 0.000 | -0.617 | 0.171 | -0.149 | -0.366 | 0.000 |
| C | +2 | 1.508 | 1.507 | 1.014 | 2.081 | 1.532 | 1.287 | 1.765 |
| C | +4 | 4.027 | 3.528 | 2.507 | 5.231 | 3.845 | 3.371 | 4.545 |
| C | +8 | 10.517 | 5.231 | 5.025 | 5.278 | 7.921 | 7.551 | 8.170 |
| M | -8 | -5.098 | -5.198 | -5.263 | -3.701 | -5.335 | -7.140 | -4.643 |
| M | -4 | -2.867 | -2.713 | -3.485 | -1.868 | -2.883 | -3.333 | -2.588 |
| M | -2 | -1.624 | -1.697 | -2.329 | -1.136 | -1.701 | -1.968 | -1.337 |
| M | +0 | -0.243 | 0.000 | -0.666 | 0.000 | -0.229 | -0.384 | 0.000 |
| M | +2 | 1.607 | 1.675 | 1.020 | 2.324 | 1.677 | 1.427 | 1.970 |
| M | +4 | 4.094 | 4.119 | 2.876 | 5.247 | 4.276 | 3.706 | 5.260 |
| M | +8 | 10.517 | 5.231 | 5.056 | 5.278 | 7.921 | 7.551 | 8.170 |
| Y | -8 | -4.797 | -5.215 | -5.268 | -3.920 | -5.193 | -7.257 | -4.442 |
| Y | -4 | -3.029 | -3.275 | -4.162 | -2.265 | -3.073 | -3.396 | -2.751 |
| Y | -2 | -1.750 | -1.988 | -2.682 | -1.360 | -1.784 | -2.083 | -1.552 |
| Y | +0 | -0.380 | 0.000 | -0.803 | 0.000 | -0.272 | -0.473 | 0.000 |
| Y | +2 | 1.768 | 1.827 | 1.162 | 2.477 | 1.834 | 1.581 | 2.040 |
| Y | +4 | 4.292 | 4.721 | 2.942 | 5.252 | 4.441 | 3.543 | 7.682 |
| Y | +8 | 10.517 | 5.231 | 5.013 | 5.278 | 7.921 | 7.551 | 8.170 |

## M2: the growth curve, heads on the first n lane-1 windows in PoseCommitted order

Pilots only. Each head scored on all 354 windows: its fit windows through its own rows, the rest through one assembly_job batch of all of them. n = 354 is the lane head (c). n = 29 is fitted for the decode list; its curve row is kept.

| n | reason | context | curves | heldout_loss | fit cpu s | all C | all M | all Y | inside C | inside M | inside Y | (c) on inside C | (c) on inside M | (c) on inside Y | outside C | outside M | outside Y |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | accepted | 1 | 7 | 0.7430 | 0.22 | 0.1320 | 0.1255 | 0.1337 | 0.0723 | 0.0587 | 0.0611 | 0.0406 | 0.0291 | 0.0407 | 0.1322 | 0.1257 | 0.1340 |
| 2 | accepted | 1 | 22 | 0.8206 | 0.48 | 0.1065 | 0.1136 | 0.1345 | 0.0469 | 0.0545 | 0.0658 | 0.0396 | 0.0390 | 0.0506 | 0.1069 | 0.1140 | 0.1349 |
| 4 | accepted | 1 | 24 | 0.7638 | 0.73 | 0.1054 | 0.1221 | 0.1258 | 0.0463 | 0.0566 | 0.0574 | 0.0411 | 0.0375 | 0.0491 | 0.1062 | 0.1230 | 0.1267 |
| 7 | accepted | 1 | 23 | 0.8115 | 1.13 | 0.1004 | 0.1104 | 0.1217 | 0.0595 | 0.0588 | 0.0637 | 0.0550 | 0.0473 | 0.0576 | 0.1014 | 0.1115 | 0.1230 |
| 8 | accepted | 1 | 23 | 0.8133 | 1.26 | 0.1000 | 0.1181 | 0.1210 | 0.0565 | 0.0611 | 0.0629 | 0.0526 | 0.0461 | 0.0574 | 0.1012 | 0.1196 | 0.1225 |
| 16 | accepted | 1 | 22 | 0.9501 | 2.32 | 0.0981 | 0.1039 | 0.1171 | 0.0831 | 0.0867 | 0.0818 | 0.0799 | 0.0789 | 0.0793 | 0.0989 | 0.1048 | 0.1190 |
| 29 | accepted | 1 | 23 | 0.9528 | 3.94 | 0.0992 | 0.1006 | 0.1149 | 0.0836 | 0.0909 | 0.0848 | 0.0809 | 0.0860 | 0.0840 | 0.1007 | 0.1016 | 0.1180 |
| 32 | accepted | 1 | 22 | 0.9330 | 4.28 | 0.0960 | 0.1019 | 0.1149 | 0.0788 | 0.0869 | 0.0835 | 0.0780 | 0.0828 | 0.0826 | 0.0979 | 0.1036 | 0.1185 |
| 64 | accepted | 1 | 24 | 0.9626 | 8.52 | 0.0950 | 0.0981 | 0.1137 | 0.0818 | 0.0928 | 0.0902 | 0.0818 | 0.0916 | 0.0906 | 0.0985 | 0.0994 | 0.1198 |
| 128 | accepted | 1 | 24 | 0.9805 | 17.06 | 0.0946 | 0.1033 | 0.1141 | 0.0862 | 0.1003 | 0.1015 | 0.0859 | 0.0953 | 0.1019 | 0.1005 | 0.1054 | 0.1229 |
| 177 | accepted | 1 | 24 | 0.9961 | 23.74 | 0.0937 | 0.0995 | 0.1129 | 0.0895 | 0.1010 | 0.1078 | 0.0900 | 0.0988 | 0.1097 | 0.0991 | 0.0977 | 0.1197 |
| 256 | accepted | 1 | 24 | 0.9919 | 34.43 | 0.0944 | 0.0976 | 0.1132 | 0.0920 | 0.0968 | 0.1145 | 0.0916 | 0.0963 | 0.1155 | 0.1055 | 0.1013 | 0.1074 |
| 354 | accepted | 1 | 24 | 0.9911 | 38.08 | 0.0940 | 0.0970 | 0.1140 | 0.0940 | 0.0970 | 0.1140 | 0.0940 | 0.0970 | 0.1140 | nan | nan | nan |

"(c) on inside": the lane head's error on the same fit windows, for comparison.

The block decode (tile rows 0-4, all 36 columns, 180 tiles a stream; the receiver's tile cut and scan attempt over the rows of the windows reaching into rows 0-4): certified / attempted_failed / below_attempt_floor per stream.

| n | C | M | Y | evidence rows | decode cpu s |
|---|---|---|---|---|---|
| 1 | 0 / 178 / 2 | 0 / 175 / 5 | 43 / 135 / 2 | 33 | 31.8 |
| 7 | 56 / 122 / 2 | 2 / 173 / 5 | 80 / 98 / 2 | 33 | 27.2 |
| 29 | 59 / 119 / 2 | 2 / 173 / 5 | 98 / 80 / 2 | 33 | 26.9 |
| 64 | 69 / 109 / 2 | 7 / 168 / 5 | 101 / 77 / 2 | 33 | 26.1 |
| 128 | 71 / 107 / 2 | 9 / 166 / 5 | 101 / 77 / 2 | 33 | 26.1 |
| 256 | 70 / 108 / 2 | 9 / 166 / 5 | 102 / 76 / 2 | 33 | 26.1 |
| 354 | 71 / 107 / 2 | 9 / 166 / 5 | 102 / 76 / 2 | 33 | 24.4 |

## M3: the certificates as labels, the lane head on all 354 windows

Certificates: run A's, selected by `minted` (the number of PoseCommitted events before the TileOutcome that minted it). The error over emitted cells changes its cell set as fully certified tiles stop emitting; the common set is the cells outside the tiles that all of run A's certificates fully certify (the same cells in every variant).

| variant | certificates | fully certified tiles in cover | certified known cells (both halves) | context | curves | heldout_loss | fit cpu s | emitted cells | C | M | Y | common cells | C | M | Y |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| i_none | 0 | 0 | 0 | 1 | 24 | 0.9911 | 38.1 | 11323593 | 0.0940 | 0.0970 | 0.1140 | 8066695 | 0.1107 | 0.1151 | 0.1341 |
| ii_lt453 | 918 | 7 | 27832 | 1 | 24 | 0.9244 | 44.8 | 11285512 | 0.0947 | 0.0959 | 0.1145 | 8066695 | 0.1121 | 0.1137 | 0.1354 |
| iii_lt798 | 1591 | 121 | 480779 | 1 | 24 | 0.6999 | 66.9 | 10661453 | 0.1051 | 0.1090 | 0.1332 | 8066695 | 0.1208 | 0.1248 | 0.1531 |
| iv_all | 3398 | 570 | 1994312 | 1 | 24 | 0.7273 | 136.0 | 8066695 | 0.1078 | 0.1301 | 0.1382 | 8066695 | 0.1078 | 0.1301 | 0.1382 |

Class labels the fit saw, per state:

| variant | side | W | C | M | CM | Y | CY | MY | CMY |
|---|---|---|---|---|---|---|---|---|---|
| i_none | fit | 48973 | 3392 | 3382 | 48751 | 3393 | 3341 | 3391 | 3401 |
| i_none | held-out | 41620 | 2771 | 2763 | 45089 | 2767 | 2807 | 2760 | 2754 |
| ii_lt453 | fit | 50695 | 5104 | 5126 | 50453 | 5075 | 5063 | 5147 | 5249 |
| ii_lt453 | held-out | 43416 | 4527 | 4531 | 46791 | 4466 | 4563 | 4461 | 4520 |
| iii_lt798 | fit | 78938 | 33398 | 33349 | 78834 | 33314 | 33189 | 33180 | 33733 |
| iii_lt798 | held-out | 71996 | 32918 | 32919 | 75470 | 32539 | 33155 | 32504 | 32698 |
| iv_all | fit | 173463 | 127765 | 127455 | 173189 | 128118 | 127905 | 127428 | 127884 |
| iv_all | held-out | 166443 | 127698 | 127661 | 170453 | 127061 | 128401 | 127096 | 127647 |

The block decode: certified / attempted_failed / below_attempt_floor / certified and not among the certificates given / tile-streams of the block among the certificates given. A tile all of whose three streams are given emits no evidence and is not attempted.

| variant | C | M | Y | evidence rows |
|---|---|---|---|---|
| i_none | 71 / 107 / 2 / 71 / 0 | 9 / 166 / 5 / 9 / 0 | 102 / 76 / 2 / 102 / 0 | 33 |
| ii_lt453 | 71 / 105 / 2 / 27 / 44 | 9 / 164 / 5 / 9 / 0 | 100 / 76 / 2 / 17 / 83 | 33 |
| iii_lt798 | 56 / 104 / 2 / 7 / 50 | 2 / 155 / 5 / 0 / 3 | 85 / 75 / 2 / 0 / 91 | 33 |
| iv_all | 35 / 78 / 2 / 0 / 74 | 0 / 110 / 5 / 0 / 0 | 47 / 66 / 2 / 0 / 80 | 31 |

On the block's tile-streams NOT among the certificates given to the variant: count of such tile-streams: certified under the variant / certified under (i) without certificates.

| variant | C | M | Y |
|---|---|---|---|
| ii_lt453 | 134: 27 / 26 | 178: 9 / 7 | 95: 17 / 19 |
| iii_lt798 | 112: 7 / 11 | 159: 0 / 0 | 71: 0 / 5 |
| iv_all | 41: 0 / 0 | 115: 0 / 0 | 35: 0 / 1 |

The labels M3 feeds the fit, checked against the truth (`check_labels.py`, every certificate of run A projected by `build_window_rows` over every lane-1 window; its printed output):

```
known payload bits from certificates (counted once per window row): [8683000, 3468718, 8223196] disagreeing with the truth: [0, 0, 0]
  source tiles/local150     known bits   4117502 disagreeing       0 (0.00000)
  source tiles/planek150    known bits   4371358 disagreeing       0 (0.00000)
  source tiles/retry150     known bits    352959 disagreeing       0 (0.00000)
  source tiles/scan         known bits  10252992 disagreeing       0 (0.00000)
  source tiles/swim150      known bits   1280103 disagreeing       0 (0.00000)
```

## Stage cost

| stage | worker processes | wall s | sum of job cpu s |
|---|---|---|---|
| lane | 1 | 67.3 | 63.7 |
| m1 | 6 | 283.9 | 1625.1 |
| m2 | 3 | 223.2 | 560.0 |
| m3 | 3 | 162.3 | 321.7 |
