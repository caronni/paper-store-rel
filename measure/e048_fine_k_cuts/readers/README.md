# e048 sheet D: the readers' scripts, as run

Scripts written by the Opus readers of 2026-10-30/31 in the session's
scratchpad and copied here on 2026-10-31 exactly as run: absolute paths
into the worktree's `build/` and the scratchpad, no arguments, no tests.
They are the provenance of the record's (r) statements
(experiments/048-fine-k-cuts-p300.md §048.10) and of its unmarked event
tallies, not instruments; the measurer is `../measure_cmy_pieces.py`. Their
outputs are under `scratch/e048/analysis/D4-readers/` (`ana/`:
`loc2-*.log`, `loc*-cap*.pkl`, `locm-cap*.pkl`, `chiprows.pkl`,
`cert.pkl`, `cov.pkl`, `Pu.npy`, `Gu.npy`, pngs; `ref/`: `pos02.json`,
`off.npy`, pngs; `d4tiles.json`). An Opus reader re-ran `d4.py`,
`d4b.py`–`d4e.py` and `runs.py` on 2026-10-31 and reproduced the record's
tallies; the three `locate*.py` were read, not re-run.

| file | computed | record |
|---|---|---|
| `ana/locate.py`, `locate2.py`, `locate3.py` | (r1) page-position identity: each chip's masked 600-dpi crop from a capture's l00 planes, rotated by its min-rect angle ± 1.5° and by quarter turns, FFT-correlated over three channels against the uncut sheet's l00 planes (D0's run dir); page frame (cy − 2196) / 2, (cx − 1186) / 2. `locate.py` searches every angle and writes `loc-cap<o>.pkl`; `locate2.py` stops at the first angle with z > 25 and writes the same name; `locate3.py` the same with the packed masks, `locm-cap<o>.pkl` | §048.10 origin; §048.11 view tally, correctness; §048.12 coverage bins |
| `ana/load.py`, `ref/load.py` | loaders: `report.json` regions, events (poses, coverage, scan jobs), the measurer's TSVs | — |
| `d4.py` | the close point and per-capture scan credit: certificates per plugin and capture, first and last scan-certificate events, the 384th certificate, CloseCheck counts | §048.9 |
| `d4b.py` | (r2) tile classes strip / chip-only / mixed from every pose's AddressCoverage, certificates per row and row 14; routes, word poses, mismatch medians and maxima, per-pose max sites by class, the unplaced 2400-1 regions' settle states, the false pose; writes `d4tiles.json` | §048.9, §048.11, §048.12 |
| `d4c.py`, `d4d.py` | no_word_candidate states on P-4 windows per capture, best and union sites per tile and per strip or block region, the P-4 union maximum, the word poses' tiles at 100 sites | §048.11 (unmarked) |
| `d4e.py` | (r2) chip-only certified tiles, first sources with scan attribution by capture, the stitch histogram, pair and pose medians, P-4-only and P-3 counts | §048.12 |
| `runs.py` | per run: certified streams and tiles, row 14, scan credit per capture, union count, CloseCheck tallies | §048.9, §048.12 |

The `ref/` outputs in scratch (`pos02.json`, `off.npy`) are (r5), the
1200-to-4800 pairing and frame offset; the code that wrote them ran inline.

Run inline and lost: the cross-scan matching within 15 cells, the
0 / 1 / 2 / 3 view tally and its independence expectations, the origin
classes, the footprint painting (`Pu.npy`, `Gu.npy` are its outputs), the
1.6-tile correctness check, the per-view placement rates by area and width
band, the Mann-Whitney AUC and logistic fit (r3; about 20 lines from the
measurer's TSVs, reproduced on 2026-10-31), the single-view strip rates and
the head-to-head definition (r4), the A-against-D matched-area count, the
offset vote (r5).

Weaknesses found by the Opus audit of 2026-10-31: the page frame is a
hand-set origin without the 0.007 skew and the 0.2 % y scale of D0's
committed poses (4–5 cells each across the field); `locate2`/`locate3`
stop at the first angle with z above 25, and `locate.py` and `locate2.py`
write the same output name, so the pickles do not say which produced them;
one chip each in the 1200 and 4800 scans located only at noise level (z
5.9, 6.1); the 1.6-tile correctness tolerance cannot catch a one-tile
misplacement; the pooled logistic ignores that each chip appears up to
three times; (r4) is order-biased in the three-scan run and its
definitions were not recorded; (r5) pairs by nearest neighbour, so its
displacements are lower bounds. A redo takes its frame from each
PoseCommitted's `native_affine` and D0's, with the 186 placed chip
instances as ground truth (TODO).
