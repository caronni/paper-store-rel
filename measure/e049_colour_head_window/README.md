# measure/e049_colour_head_window — a head per window, the growth curve, and the certificates as labels, on run A's record of page 7 (2026-11-22)

The owner's go of 2026-11-22 ("measure out the per window thing") and his question of the
same message about the doubling rule of `src/holo/receiver/docs/COLOUR-HEAD-2026-11-21.md`
§5.1 ("after 50 %, it will never run again? and not running during half the gains seems
like a lot?"). The receiver's own colour read run as a library (no receiver decode, no run)
on the record of run A, the morning's stepped decode of the untouched 2400 dpi scan of
page 7 (`scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/` under the
worktree of branch `claude/placement-sawtooth-ea6003`, read only), lane 1 (4 px a cell),
its 354 windows, through run A's own tree `1ad387ee` (its placements carry the step terms
this tree's `region_window` would drop), the placements as they stand in `facts.npz`.
Scored against the page's truth (`bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy`):
the per-plane share of a window's payload cells whose sign of LLR disagrees with the
printed bit. An Opus worker built and ran it in ten minutes of wall on six processes;
`RUN.md` has the commands, the choices and the cost, `tables.md` every table with the
command that made it, `per_window.csv` the per-window table. A second Opus reader
reproduced the headline numbers with its own scoring code (its result is in §5).

Three measurements. M1: for every window, the head fitted on the window alone (a), on the
window and its ring (b: every lane-1 window whose extent intersects the window's extent
dilated by 160 cells a side, 9 to 38 windows, median 25), and the lane head on all 354
(c), each scored on the window; each window head (a) also applied to its ring's other
windows. M2: heads on the first n windows of the lane in run A's commit order, n = 1 to
354 by doublings, each scored on all 354 windows, seven of them through the receiver's
own tile cut and scan attempt on the block of tile rows 0 to 4 (180 tiles a stream). M3:
the lane head with run A's certificates as labels, none, those minted before 453
placements, before 798 (its first refit), and all 3,398, scored on the cells common to
the four variants and on the block. Pilots only in M1 and M2.

## 1. A head per window reads worse than the lane head on every window

| head | fit population | median cell error C / M / Y | worse than the lane head on (of 353 or 354 windows) C / M / Y |
|---|---|---|---|
| (a) the window alone | 1,163 to 1,174 pilot cells (16 of each rare state on the fit side) | 0.128 / 0.133 / 0.144 | 353 / 353 / 347 |
| (b) the window and its ring, median 25 windows | about 25 windows' pilots (250 of each rare state) | 0.089 / 0.098 / 0.098 | 326 / 347 / 327 |
| (c) the lane, 354 windows | 414k pilot cells (3,400 of each rare state) | 0.084 / 0.088 / 0.091 | |

(`tables.md` M1.1, M1.2.) The window head's margin over the lane head is 0.038 to 0.040 of
error at the median; the ring head's 0.004 to 0.006. A window's own head reads the other
windows of its ring no worse than it reads its own (median 0.134 against 0.128 on C,
0.143 against 0.133 on M, 0.144 against 0.144 on Y; M1.3), so what the window head lacks
is labels, not locality. 92 of the 353 window heads leave a plane unsupported
(`qda_collapsed`, C 31, M 37, Y 68) and emit zeros there; no ring head and not the lane
head does. The context matrix is adopted by 171 window heads with a median of 0 curves
applied, by every ring head with 23 and by the lane head with 24 (M1.4). The window
heads' calibration maps are capped at 5.23 nats at a raw LLR of 8, the ring heads' at
7.92, the lane head's at 10.52 (M1.8): the map's bound is the logarithm of its
calibration population plus one, about 200 dust cells for a window.

## 2. What varies across the page, and what it is worth

The window heads' state means scatter across the page by 1.05 to 1.41 times their sampling
spread for the six rare states and 1.85 to 2.50 times for W and CM; the ring heads', with
smaller sampling spread, by 1.0 to 2.5 and 4.1 to 6.6 (M1.5). So there is a variation
beyond sampling, in the two states every window measures well: its size is an RMS of 0.005
to 0.009 against the lane mean (features R, G, B over 255), with a gradient down the page
(the W mean's G against the window's row, Spearman 0.41; CMY's B against row -0.32; M1.6).
What it is worth is bounded by the ring head's margin: a head with 25 windows' labels, as
local as a field could reasonably be, reads 0.004 to 0.006 worse than the lane head, so a
colour field across the page has less than that to win and the measured gradient to carry.

The cyan band (34 windows with their centre in tile columns 10 to 13): the lane head reads
C 0.178 and M 0.141 there against 0.079 and 0.084 outside, and the window and ring heads
read it worse still (M1.7); the band's cyan-bearing states read redder there (the C state's
R mean 0.451 against 0.424). A local head does not fix the band.

## 3. The growth curve: flat from 64 windows

Heads on the first n windows in commit order, scored on all 354 (`tables.md` M2):

| n | cell error C / M / Y, all windows | block certificates C / M / Y (of 180 a stream) |
|---|---|---|
| 1 | 0.132 / 0.126 / 0.134 | 0 / 0 / 43 |
| 2 | 0.107 / 0.114 / 0.135 | |
| 4 | 0.105 / 0.122 / 0.126 | |
| 7 | 0.100 / 0.110 / 0.122 | 56 / 2 / 80 |
| 16 | 0.098 / 0.104 / 0.117 | |
| 29 | 0.099 / 0.101 / 0.115 | 59 / 2 / 98 |
| 64 | 0.095 / 0.098 / 0.114 | 69 / 7 / 101 |
| 128 | 0.095 / 0.103 / 0.114 | 71 / 9 / 101 |
| 177 | 0.094 / 0.100 / 0.113 | |
| 256 | 0.094 / 0.098 / 0.113 | 70 / 9 / 102 |
| 354 | 0.094 / 0.097 / 0.114 | 71 / 9 / 102 |

From one window to seven is the collapse (C 0 to 56 certificates on the block); from seven
to 64, 18 % of the lane, the rest (C 56 to 69, M 2 to 7, Y 80 to 101); beyond 64 the curve
moves C and Y by about 0.001 and M by up to 0.006 (0.098 at 64, 0.103 at 128, 0.097 at 354), and
the block by two certificates. From its 64 windows on, a head reads its own
fit windows as well as the lane head does (M2's inside columns). On this page the doubling
rule's tail, the fits at 128 and 256 and the lane's growth past them, is worth nothing
measurable; the rule's value is all in its first six fits.

## 4. The certificates as labels make the head read the remainder worse

The lane head on all 354 windows with run A's certificates as labels (`tables.md` M3),
scored on the 8,066,695 cells outside every tile run A fully certified, the same cells in
every variant:

| labels | fully certified tiles | certified cells as labels | class labels of a rare state on the fit side | held-out loss | cell error C / M / Y on the common cells | block tile-streams not given: certified, against the no-certificate head |
|---|---|---|---|---|---|---|
| pilots only | 0 | 0 | 3,400 | 0.991 | 0.111 / 0.115 / 0.134 | |
| plus the 918 certificates before 453 placements | 7 | 27,832 | 5,100 | 0.924 | 0.112 / 0.114 / 0.135 | C 27 against 26, M 9 against 7, Y 17 against 19 |
| plus the 1,591 before 798 | 121 | 480,779 | 33,300 | 0.700 | 0.121 / 0.125 / 0.153 | C 7 against 11, M 0 against 0, Y 0 against 5 |
| plus all 3,398 | 570 | 1,994,312 | 127,800 | 0.727 | 0.108 / 0.130 / 0.138 | C 0 against 0, M 0 against 0, Y 0 against 1 |

Every certified bit the fit was given agrees with the truth (20,374,914 bits from five
minting rows, 0 wrong; `check_labels.py`), so the loss is not label error. The held-out
loss falls as the certificates come in, because the held-out half fills with the certified
tiles' cells, while the error on the cells that remain to be read rises: at 121 tiles on
every plane, at 570 on M and Y. The certified tiles are the tiles that read cleanly, lying in a few column bands and
never in the cyan band, and their payload cells, five times the pilots at the end and 37
to one for the rare states, move the class model and the calibration maps toward that
population (§5); inferred: away from the cells the head still has to read, which the
pilots, laid at the same sites in every tile, represent.

## 4b. The plane field (M4), and the held-out legs (M5)

Run A's record holds one solved field per plane (the final solve, ordinal 5298; C and M
offset by about 0.44 dots at the median, Y by 0.27). Fed to the read, the gate adopts the
corrected arm in every certificate variant and the head improves on all three legs
(`tables_fields.md`):

| labels | read | cell error C / M / Y, common cells | block certified C / M / Y (of 180) |
|---|---|---|---|
| pilots only | at the pose (M3) | 0.111 / 0.115 / 0.134 | 71 / 9 / 102 |
| pilots only | through the fields (M4) | 0.066 / 0.065 / 0.088 | 126 / 15 / 120 |
| plus the certificates before 798 (121 tiles) | through the fields | 0.073 / 0.074 / 0.102 | |
| plus all 3,398 (570 tiles) | through the fields | 0.066 / 0.075 / 0.093 | |

The field is the largest lever measured here: about 40 % of the cell error on every plane,
55 cyan tile-streams of 180 on the block, and in the cyan band C 0.183 to 0.114 and M 0.148
to 0.067 (Y 0.084 to 0.091, worse on 28 of its 34 windows). With the field in, the
certificates as labels still read the remainder worse (at 121 tiles on every plane; at 570 on
M and Y), by a smaller margin. The caveat: the field is run A's final solve; in the run it
first stood after placement 798, so the lane's head read two thirds of the page's placement
at the pose, and the refit at 798 that the certificates degraded was a base-arm fit.

The legs (`tables_legs.md`): along the doubling sequence of M2 the receiver's three-way
verdict head against head refuses 8 of 9 steps, because each head's legs are measured on
its own windows' pilots and the populations differ, while the cell error falls over the same
steps; so a leg gate is not a usable test for growth fits. Among M3's variants, which share
the pilots, the verdict refuses every certificate variant against the pilots-only head
(dust leg +0.036 at 7 tiles, +0.141 at 121, word +0.035 and dust +0.075 at 570).

## 5. Verification

A second Opus reader re-aggregated the stage pickles with its own code (the pickles hold
each window row's counts, not its cells, so a re-score from the truth would need the
evidence rows, which were not kept): M1's medians and paired counts, M2's errors and
block certificates at n = 1, 7, 64 and 354, and M3's three rows on the common cells all
reproduce to the printed digit. For M3 it checked that the common cells are the same
cells in every variant (the cells outside the 570 fully certified tiles; under the last
variant the emitted set is exactly that set), that every variant fits the same 354
windows on the same planes and placements with the same frame (pitch 3.9212, divisor
255, base arm, every plane supported, 24 of 24 context curves), that no certificate bit
reaches a scored value (a partly certified tile's cells are the head's read), and that
the labels are right. What it added: the 570 fully certified tiles are not spread over
the page (none in tile columns 0, 10 to 13, 16 to 17 and 28; 20 to 47 a column in
columns 3 to 8 and 18 to 26; sparse in tile rows 15 to 25); their cells are cleaner
(the pooled within-class spread 8 to 16 % tighter); the receiver's own held-out legs on
the pilots, which sit in every tile, worsen as the certificates come in (word 1.005 to
1.040, dust 0.916 to 0.992 from none to all), while the total falls; on the 141 windows
wholly outside the certified tiles the all-certificate head is 18 to 27 % more confident
(mean |LLR| 2.96 / 2.60 / 2.64 against 2.38 / 2.20 / 2.07) at equal or higher error,
worse on M in 336 of 340 windows, and the harm grows with a window's distance from the
certified tiles (Spearman 0.32 / 0.57 / 0.46 against its uncertified share). Whether the
cause is where the certified tiles lie or a difference between pilot and payload cells'
features is not separated; a control with the certificates thinned to a page-uniform
sample of equal size would separate them, and was not run.

## 6. What it decides

- The head per window, and the colour field after it, are closed on this page by
  measurement: a local head is worse everywhere, including the band, because its labels
  are too few, not because the page varies; the page's variation is real, small and
  bounded in worth by 0.006 of cell error.
- The doubling rule of the study's §5.1 loses nothing in its tail here: the head is
  saturated by 64 windows, and the lane's second half, placed and read by the 256-window
  head, reads as the 354-window head would.
- The design's refit with certified cells as labels (CMY-DESIGN §2.7's population, "plus
  certified cells read from the store at fire time"; `color_region.build_window_rows`)
  reads the uncertified remainder of this page worse than the pilots alone. E9 on K
  (`docs/TOOLBOX-INVENTORY.md:1286-1330`) measured the opposite on a K page. This is a
  finding for the owner, not a change: the growth refit of the study fits on pilots and
  such certificates as stand, like today's settled refit, and whether the certificates
  should enter the colour head at all is a question of its own, on more than one page.

## Files

| file | what |
|---|---|
| `export_final.py` | the sister measurement's `export.py` for run A alone, placements as stored |
| `read_lane.py` | the sister's library read, with an absolute planes path, an observer that keeps what a `region_job` built, and `head_stats`; the read itself unchanged |
| `run.py` | the driver: the stages `lane`, `m1`, `m2`, `m3`, `tables`, with the specs in `SPECS` |
| `tables.py` | `tables.md` and `per_window.csv` from the stage pickles |
| `check_labels.py` | every certified label M3 feeds the fit, against the truth |
| `RUN.md`, `tables.md`, `per_window.csv` | the commands and cost, the tables, the per-window table |
