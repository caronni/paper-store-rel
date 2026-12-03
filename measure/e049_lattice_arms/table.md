# M0 lattice arms: 40 windows of 200 x 200 cells, untouched 2400 dpi page 7

Share of the windows placed (word lock + straddle audit); "rec" is the study's record with the truth's number in the arm (rungs/windows, recomputed), "now" this run with the blind list's.  Wrong = placed at a wrong address.

| level | px a cell | base rec | base now | mirror rec (truth dev) | mirror now (blind dev) | 3 % gate rec (truth mean) | 3 % gate now (blind mean) | annulus (blind lines) | wrong (all arms) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 7.84 | 0.07 | 0.07 | 0.60 | 0.55 | 0.82 | 0.82 | 0.75 | 0 |
| 2 | 3.92 | 0.05 | 0.05 | 0.68 | 0.70 | 0.80 | 0.80 | 0.75 | 0 |
| 3 | 2.61 | 0.03 | 0.03 | 0.62 | 0.60 | 0.75 | 0.72 | 0.65 | 0 |
| 4 | 1.96 | 0.00 | 0.00 | 0.33 | 0.25 | 0.47 | 0.42 | 0.38 | 0 |
| 98/25 | 2.0 | 0.17 | 0.17 | 0.42 | 0.28 | 0.65 | 0.60 | 0.28 | 0 |
| 98/25 at the format's prior 2.0408 | | | 0.07 | | 0.28 | | | 0.50 | 0 |

Share correct equals share placed in every cell where wrong = 0.

## The line each fit took (truth names; y | x; all windows)

| level | base (today) | annulus: spectral peak | annulus: fit used | annulus route | annulus blind gate | 3 % gate: fit used |
|---|---|---|---|---|---|---|
| 1 | mirror 33, mean 7 / mirror 22, other 9, mean 9 | mean 40 / mean 39, other 1 | mean 40 / mean 39, other 1 | blind 40 | pass 40 | mean 40 / mean 40 |
| 2 | mirror 34, mean 6 / mirror 23, other 9, mean 8 | mean 40 / mean 39, other 1 | mean 40 / mean 39, other 1 | blind 40 | pass 40 | mean 40 / mean 40 |
| 3 | mirror 32, mean 7, dev 1 / mirror 23, other 9, mean 8 | mean 40 / mean 37, other 3 | mean 40 / mean 37, other 3 | blind 40 | pass 40 | mean 40 / mean 40 |
| 4 | mirror 18, alias_mean 6, dev 5, other 5, nyquist 3, alias_dev 3 / mirror 14, alias_mean 11, other 6, dev 6, nyquist 3 | other 16, dev 6, alias_mean 5, alias_dev 4, mean 4, nyquist 3, mirror 2 / other 18, dev 6, mirror 5, alias_mean 5, mean 4, alias_dev 1, nyquist 1 | mean 28, other 12 / mean 30, other 10 | retry_centre 39, blind 1 | shear 37, pass 1, pitch_x 1, pitch_y 1 | mean 28, other 12 / mean 32, other 8 |
| 98/25 | nyquist 16, mirror 16, alias_mean 4, mean 3, other 1 / mirror 15, nyquist 15, mean 5, alias_mean 3, other 2 | nyquist 14, other 12, mean 6, dev 4, alias_mean 2, mirror 2 / nyquist 15, other 11, mean 6, dev 4, alias_mean 3, mirror 1 | other 21, nyquist 14, mean 5 / other 19, nyquist 15, mean 3, alias_mean 3 | blind 23, retry_centre 17 | pass 23, shear 15, pitch_x 2 | nyquist 24, mean 9, alias_mean 4, other 3 / nyquist 23, mean 9, alias_mean 7, other 1 |
| 98/25 at 2.0408 | mirror 15, nyquist 8, other 6, dev 6, mean 4, alias_mean 1 / mirror 14, other 11, nyquist 10, dev 2, alias_mean 2, mean 1 | nyquist 16, mean 9, other 7, alias_mean 4, dev 2, mirror 2 / nyquist 21, mean 6, other 5, alias_mean 5, dev 3 | nyquist 22, mean 9, alias_mean 5, other 4 / nyquist 22, mean 11, alias_mean 6, other 1 | blind 31, retry_centre 9 | pass 31, shear 9 | - |

## The annulus against the 3 % gate, window by window (blind lines both)

| level | both | annulus only | 3 % gate only | neither | any of mirror, gate, annulus |
|---|---|---|---|---|---|
| 1 | 28 | 2 | 5 | 5 | 0.88 |
| 2 | 30 | 0 | 2 | 8 | 0.82 |
| 3 | 26 | 0 | 3 | 11 | 0.72 |
| 4 | 15 | 0 | 2 | 23 | 0.45 |
| 98/25 | 10 | 1 | 14 | 15 | 0.65 |

## Reproduction of the record and the identity

- LAB geometry (R and U pitch of the window) equal to the record's: 40 of 40 windows.
- 1: window corner equal 40/40, base line names equal 40/40, base placed equal 40/40; annulus with no lines == pose's fit asserted on 40/40 crops.
- 2: window corner equal 40/40, base line names equal 40/40, base placed equal 40/40; annulus with no lines == pose's fit asserted on 40/40 crops.
- 3: window corner equal 40/40, base line names equal 40/40, base placed equal 40/40; annulus with no lines == pose's fit asserted on 40/40 crops.
- 4: window corner equal 40/40, base line names equal 40/40, base placed equal 40/40; annulus with no lines == pose's fit asserted on 40/40 crops.
- 98/25: window corner equal 40/40, base line names equal 40/40, base placed equal 40/40; annulus with no lines == pose's fit asserted on 40/40 crops (+40 at the format's prior).

## Annulus terms (blind list lines inside the spectral crop)

- 1: lines y 9 33, 8 7; x 9 32, 8 8; share y [0.02, 0.0225], x [0.02, 0.0225]; axes with no line 0
- 2: lines y 9 33, 8 7; x 9 32, 8 8; share y [0.02, 0.0225], x [0.02, 0.0225]; axes with no line 0
- 3: lines y 9 33, 8 7; x 9 32, 8 8; share y [0.02, 0.0225], x [0.02, 0.0225]; axes with no line 0
- 4: lines y 9 33, 8 7; x 9 32, 8 8; share y [0.02, 0.0225], x [0.02, 0.0225]; axes with no line 0
- 98/25: lines y 9 25, 8 15; x 9 32, 8 8; share y [0.02, 0.0225], x [0.02, 0.0225]; axes with no line 0

## Diagnostic: the annulus centre by zoom alone (diag_zoom.py; no argmax, 6 % gate, declared prior)

| level | prior | zoom placed | annulus placed | 3 % gate placed | zoom line y / x | zoom and gate both | gate only | zoom only |
|---|---|---|---|---|---|---|---|---|
| 1 | 8.0000 | 0.75 | 0.75 | 0.82 | mean 40 / mean 40 | 29 | 4 | 1 |
| 2 | 4.0000 | 0.78 | 0.75 | 0.80 | mean 40 / mean 40 | 31 | 1 | 0 |
| 3 | 2.6667 | 0.72 | 0.65 | 0.72 | mean 40 / mean 40 | 28 | 1 | 1 |
| 4 | 2.0000 | 0.38 | 0.38 | 0.42 | mean 29, other 11 / mean 31, other 9 | 15 | 2 | 0 |
| 98/25 | 2.0000 | 0.00 | 0.28 | 0.60 | other 40 / other 40 | 0 | 24 | 0 |
| 98/25 | 2.0408 | 0.40 | 0.50 | 0.60 | nyquist 22, other 9, alias_mean 6, mean 3 / nyquist 22, mean 13, other 3, alias_mean 2 | 12 | 12 | 4 |

Cost: 1217.0 cpu s over 40 windows (geometry 301.2 s of it); median wall 31.5 s a window at one process.
