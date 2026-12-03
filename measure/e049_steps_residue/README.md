# measure/e049_steps_residue: the residue on lines of a receiver run with its own step profile (STEP-TERMS-PLAN F7, 2026-11-21)

A measurement on stored material, the plan's row F7 (`src/holo/receiver/docs/STEP-TERMS-PLAN.md`
section 10) and the evidence for its decision 3 (phase 2's go). It reads one receiver run record
and the lab's line list of the page, and answers: how the capture's step profile (`CaptureSteps`)
stands against the lab; how each placed window's slice of stepped cells (`Placement.print_steps`,
`scan_joints`) stands against the lab's thinned cells; and whether the windows that did not place
and the tile-planes that did not certify lie on lines the profile missed, invented or placed off
the constant, or elsewhere. Nothing is decoded, no pixel is read, nothing in the receiver is
touched; outputs go to `scratch/e049-steps-residue/`, never committed.

2026-11-26: `profile.py` is a pointer, and `residue.py` (which calls it and `inject.lab_steps`) and
`slices.py` need the tree before 2026-11-26 (commit `b838511a`); this tree's `snapshot.read` also
refuses the phase-1 record they read. Today a capture's lines reach a decode as a sawtooth file
(`./confetti.py sawtooth`, a list by `--list`), and the second run (`--facts`) judges each line of a
file against the certified tiles (`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` sections 6
and 7).

## Files

| file | what |
|---|---|
| `residue.py` | the command: reads a run folder and the lab's list, writes `residue.json` (every number) and `residue.md` (the tables) |
| `record.py` | the record: facts through the receiver's `snapshot.read`, the journal streamed as `measure/e049_placement_control/tables.py` streams it, the lab's v1 list |
| `profile.py` | part 1: the fact as a version-2 list, scored by `measure/e049_blind_steps/score_steps.py`; the profile's error inventory |
| `slices.py` | part 2: each placement's slices in page cells against the lab, per window |
| `residue_lines.py` | part 3's windows and part 4 (the 2 px level) |
| `residue_tiles.py` | part 3's tiles |
| `report.py` | the markdown, every number read from the result |

## Run

From the worktree root, with the run's own exported tree first on the path, so that the facts
are read in the layout the run wrote (here `1e62b4fa`'s data.py, identical in the exported
`src-1ad387ee`):

    PYTHONPATH=scratch/e049-placement/trees/src-1ad387ee:. env/bin/python -m measure.e049_steps_residue.residue \
        scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787 \
        --lab scratch/typed-11-11/dots-2400/reinsert/lines-p7.json \
        --out scratch/e049-steps-residue/p7-steps-1ad387ee

It takes 2.6 s and one process. Run once more with the worktree's own `src` on the path
(`PYTHONPATH=src:.`) at 21:10 the same evening, the result was identical, field for field, except for
the path it was read from and the time it took.

## Method

**The record.** The run folder's `facts.npz` (6,167 facts: 1 `CaptureSteps`, 1 `CaptureSurvey`, 1,542
`Window`, 1,200 `Placement`, 3,398 `Certificate`, ...) and `events.jsonl` (planned = the distinct
place subjects of `WorkerSeated`, quartered children included; placed = an accepted
`PoseCommitted`; settled = `WindowSettled`, one per rung refusal). Planned 1,517 = 729 / 390 / 398
at 2 / 4 / 8 px a cell, placed 1,200 = 495 / 354 / 351, as `scratch/e049-placement/tables/steps-run.md`
gives. 21 of the planned windows (7 per level) are the survey's small margin regions 1 to 7, none
placed; the rates below are over region 0 (722 / 383 / 391). A planned window's native box is its
region cells through the region frame (`page_map.region_to_native`), and its page box that box
through the lab's mean-lattice affine (`to_page_cells`); on the 1,200 placed windows that page box
starts -4.6 to +2.3 cells (median -0.5 on both axes) from the placement's own page origin, so the box
tests of parts 3 and 4 are good to a few cells.

**Conventions.** The fact stores native px by centre (the detector's px edge E becomes E - 1/2 at the
fact's birth, `store_folds_steps.capture_steps_from_profile`); the lab's list is by centre
(`conventions.px`, "integer = pixel centre"). So the fact as stored is in the lab's convention. The
port's standalone list, which the record scored on 2026-11-21 (`scratch/e049-score/p7.port.*.json`),
is in edges; to set the fact beside it, the fact is also spelled back as edges (+1/2 px), which moves
the axis constant by exactly 1/2 px and nothing else. A slice's stepped cell is the changed cell, the
one before the line's END (`page_terms.assign_steps`), and the lab's `index` is the thinned cell
(`conventions.index`), so a right slice entry equals the lab's index.

**Part 1, the profile.** The fact written as a version-2 list (rows `[x, y]`, cols `[y, x]`, column
joints `x_px`), scored by `score_steps.score` against the lab's v1 list (k = 2, the lab's) under both
pairing rules: `spacing` (compare.py's, half the lab's printer spacing, the record's rule; a misplaced
line shows as off the constant) and `cell` (half the lab's cell). The fact carries no device pitch
(the plan, section 1: "reported in its event and not stored"; this tree's steps row writes no such
event), so the list carries the lab's cell as its own, marked borrowed; in `score_steps` it enters
only the de-duplication of joint-class lines, which the fact has none of. The error inventory is the
spacing rule's in the lab's convention: missed and invented lines, drop|printer pairs off the axis
constant by more than a quarter cell, lab joints written as lines (`drop|joint`), missed and invented
joints; a lab joint lying on a lab printer line that the fact holds as a `line_with_joint` line plus
a joint is found, the scorer's crossed pairing of the two undone (`profile.resolve_joint_on_line`),
and its line judged like any other pair. Self-check: the lab's own list made into the fact
(`inject.lab_steps`) and scored the same way gives 141 of 141 rows and 98 of 98 printer columns at
place, 11 of 11 joints, the constant -7e-06 and 4e-06 px (float32 storage), no error.

**Part 2, the slices.** Each placement's `print_steps` (per local axis the stepped cells, dots and
signs, then k) mapped to page cells through `CellFrame.window_cells(rot_k, shape, page_origin)`
of the run's tree, against the lab's thinned cells inside the window's page extent, paired one to one
within 3 cells (under the smallest gap between two lab lines on an axis, 16 rows): exact, one off,
2 to 3 off, missed, invented; each wrong entry attributed to a profile error on that lab line, to a lab
joint the profile wrote as a line, to the field edge, or to none. `scan_joints` against the profile's
column joints inside the window's native x span and against the lab's joints there.

**Part 3, the residue.** A profile error crosses a window when it lies inside the window's native box
at the box's centre on the other axis. Tiles: a tile-plane is (tile row, tile col, plane) of the page's
52 x 36 tiles (every one carries a symbol: the print manifest's n_symbols_total 39,312 = 7 x 3 x 1,872),
certified where a `Certificate` names it; per tile its coverage by the union of the placed windows'
page extents, whether every lab line through it is held exact by at least one overlapping placement,
and its distance in page cells to the nearest profile error of each class.

**Part 4, the 2 px level.** The unplaced level-0 windows with their settled states, set against the
lab's joints crossing them, the joints the profile wrote as lines, the profile's off-constant column
lines, the line density inside them, the row axis's eleven irregular gaps, the field edge and the
page-row band.

## Results

Every number below is from `scratch/e049-steps-residue/p7-steps-1ad387ee/residue.md` and
`residue.json`, written by the command above on 2026-11-21 from the record of the first decode of
the untouched 2400 dpi page 7 with the receiver's own profile (tree `release-1-197-g1ad387ee-dirty`,
the exported `src-1ad387ee`; facts sha256 `2113f606…`, events `682eaec0…`; the lab's list
`8a9da94a…`).

### 1. The profile against the lab

| list, spelling, rule | axis | lab | fact | found | at place | missed | false | axis constant px | per-line MAD px | confusion | joints found / at place / missed / false of 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fact, centre, spacing | rows | 141 | 143 | 141 | 141 | 0 | 2 | +0.154 | 0.269 | drop\|printer 141 | - |
| fact, edge, spacing | rows | 141 | 143 | 141 | 141 | 0 | 2 | +0.654 | 0.269 | drop\|printer 141 | - |
| port standalone, edge, spacing | rows | 141 | 141 | 141 | 141 | 0 | 0 | +0.650 | 0.246 | drop\|printer 141 | - |
| fact, centre, spacing | cols | 109 | 109 | 109 | 93 | 0 | 0 | -0.309 | 0.151 | drop\|printer 97, drop\|joint 4, joint\|joint 7, joint\|printer 1 | 8 / 4 / 3 / 0 |
| fact, edge, spacing | cols | 109 | 109 | 109 | 93 | 0 | 0 | +0.191 | 0.151 | the same | 8 / 5 / 3 / 0 |
| port standalone, edge, spacing | cols | 109 | 109 | 109 | 95 | 0 | 0 | +0.201 | 0.133 | drop\|printer 98, drop\|joint 3, joint\|joint 8 | 8 / 5 / 3 / 0 |
| fact, centre, cell | cols | 109 | 109 | 99 | 93 | 10 | 10 | -0.297 | 0.125 | drop\|printer 93, drop\|joint 2, joint\|joint 4 | 4 / 2 / 7 / 4 |
| port standalone, edge, cell | cols | 109 | 109 | 102 | 95 | 7 | 7 | +0.204 | 0.126 | drop\|printer 95, drop\|joint 2, joint\|joint 5 | 5 / 3 / 6 / 3 |

The fact holds 143 row lines (141 of sign +1, 2 unread), 101 column lines (79 +1, 22 unread; 100
lines, 1 line with a joint on it) and 8 column joints (5015.5, 6741.0, 10198.5, 11932.0, 13656.0,
15379.5, 17112.0, 18838.4 px), no row joint. It does not reproduce the port's standalone list, and
says where: two more row lines, both invented, at the field's top and bottom edge (native y 912.1 and
27012.0); on the columns 93 at place against 95; the joints 8 of 11 found as the port's, but another
set (the fact misses the joint at 1561.8 px, which the port found, and finds the one at 17113.9,
which the port wrote as a line). The physical errors, one per item: rows 2 invented lines; columns 5
lines placed a cell off the constant (lab 674, 697, 768 at -1.03 to -1.18 cells, 1049 at +1.02, and
the line with the joint on it, 744, at -1.12, its joint found), and 3 lab joints written as lines
(1561.8, 3289.1, 8473.4 px); no line missed. The edge spelling reproduces the port's constants
(+0.654 / +0.191 against +0.650 / +0.201 px); the 1/2 px is the convention, so in the lab's own
convention the fact sits +0.15 px on rows and -0.31 px on columns from the lab's END.

### 2. The slices against the lab, per window

| level, axis | windows | lab lines in extents | exact | one off | 2 to 3 off | missed (inside / boundary) | invented |
|---|---|---|---|---|---|---|---|
| L0 (2 ppc) cols | 495 | 3015 | 2488 (82.5 %) | 467 (15.5 %) | 49 | 15 (4 / 11) | 115 |
| L0 rows | 495 | 2924 | 2630 (89.9 %) | 288 (9.8 %) | 4 | 6 (0 / 6) | 33 |
| L1 (4 ppc) cols | 354 | 2819 | 2450 (86.9 %) | 336 (11.9 %) | 33 | 1 (1 / 0) | 107 |
| L1 rows | 354 | 2725 | 2638 (96.8 %) | 87 (3.2 %) | 4 | 0 | 24 |
| L2 (8 ppc) cols | 351 | 2802 | 2430 (86.7 %) | 335 (12.0 %) | 39 | 0 | 105 |
| L2 rows | 351 | 2703 | 2618 (96.9 %) | 83 (3.1 %) | 4 | 0 | 24 |

- The invented entries are the profile's: on the columns 107, 102, 101 of 115, 107, 105 lie at a lab
  joint the profile wrote as a line, the rest (8, 5, 4) at none; on the rows all 33, 24, 24 at the
  field edge (the two invented row lines).
- The one-off entries are mostly not the profile's: of the column one-offs 78 / 89 / 86 lie on a
  profile error (the five lines a cell off) and 389 / 247 / 249 on a line the profile has at its
  place; of the row one-offs none lies on a profile error (288, 87, 83). Offsets: L0 cols -1: 321,
  +1: 146; L0 rows -1: 134, +1: 154; L1 and L2 cols -1: 241 and 239, +1: 95 and 96. On L0's rows
  the sign turns along the window (fifth 1: 62 minus, 28 plus; fifth 5: 22 minus, 55 plus), the
  pattern of a scale error of the pose; the tree of this run, fd7bf5dd, predates the pose's pitch
  from the lines (98830ddf). The one-off share does not follow the joints: L1 columns 17.9 % with no
  lab joint in the window, 11.0 % with every lab joint carried, 12.8 % with one not carried.
- Per lab line, the placements holding it carry it exact at a median share of 0.958 (rows) and
  0.920 (cols). Five lines are held exact by under half of them, all five the profile's lines a cell
  off: 674 (11 of 74), 697 (10 of 74), 744 (11 of 58), 768 (9 of 58), 1049 (23 of 65).
- Signs and dots: every slice entry carries sign +1 and one dot, k = 2 on every placement; no
  placement holds a gain hypothesis.
- The joints are written in this tree's layout (`scan_joints` present): on x 236, 218, 213 slice
  joints, on y none; on every placed window the slice count equals the profile's joints inside its
  native x span (495, 354, 351 of 495, 354, 351); 354, 326, 320 windows have a lab joint in span,
  118, 108, 107 of them no slice joint, the windows over the three joints the profile wrote as lines.

### 3. The residue on lines

Windows, the share crossed by a profile error (region 0):

| level | planned | placed | unplaced | off the constant: placed / unplaced | joint written as a line: placed / unplaced | invented line: placed / unplaced | any: placed / unplaced |
|---|---|---|---|---|---|---|---|
| L0 (2 ppc) | 722 | 495 | 227 | 11.7 % / 24.7 % | 23.8 % / 28.6 % | 8.7 % / 11.0 % | 37.0 % / 52.9 % |
| L1 (4 ppc) | 383 | 354 | 29 | 15.3 % / 55.2 % | 30.5 % / 10.3 % | 9.0 % / 6.9 % | 45.5 % / 72.4 % |
| L2 (8 ppc) | 391 | 351 | 40 | 15.1 % / 72.5 % | 30.5 % / 5.0 % | 8.8 % / 2.5 % | 45.0 % / 80.0 % |

Tiles: 1,872 tiles, 5,616 tile-planes, certified C 1,411, M 597, Y 1,390 (2,218 uncertified); the
placed windows' extents cover 99.8 % of the page's cells, 1,848 tiles fully.

| tile state | tiles | C certified | M certified | Y certified |
|---|---|---|---|---|
| not fully covered | 24 | 4 (16.7 %) | 0 | 5 (20.8 %) |
| fully covered, a lab line held only wrong by the overlapping placements | 267 | 110 (41.2 %) | 11 (4.1 %) | 129 (48.3 %) |
| fully covered, every lab line held exact by one of them | 1,581 | 1,297 (82.0 %) | 586 (37.1 %) | 1,256 (79.4 %) |

| nearest error of the class | plane | tiles it runs through | certified there | uncertified there / of the plane | certified share 65 cells or more away | excess uncertified |
|---|---|---|---|---|---|---|
| a column line off the constant | C | 208 | 53 | 155 / 461 | 0.838 | 121 |
| | M | 208 | 0 | 208 / 1,275 | 0.400 | 83 |
| | Y | 208 | 75 | 133 / 482 | 0.795 | 90 |
| a joint written as a line | C | 156 | 147 | 9 / 461 | 0.737 | -32 |
| | M | 156 | 55 | 101 / 1,275 | 0.328 | -4 |
| | Y | 156 | 115 | 41 / 482 | 0.760 | 4 |
| an invented row line | C | 32 | 18 | 14 / 461 | 0.761 | 6 |
| | M | 32 | 6 | 26 / 1,275 | 0.320 | 4 |
| | Y | 32 | 19 | 13 / 482 | 0.744 | 5 |

The tile map in `residue.md` shows it as a picture: tile columns 10 to 12 (page cols 640 to 831,
the lines 674, 697, 744, 768) are a strip of covered tiles with a line held only wrong and 0 or 1
planes certified from the top of the page to the bottom, and tile column 16 (line 1049) a weaker one;
the joints the profile wrote as lines leave no such strip. The invented row lines' 32 tiles lie in the
page's first tile row (the bottom one maps past the field by the lab's affine and counts at 1..32).

### 4. The 2 px level

Unplaced at level 0, region 0: 227 of 722. Of them 105 are whole 200-cell windows a quarter of which
placed, 116 are quarters, 6 whole windows with no quarter placed; 1,359 tiles are fully covered at
this level alone (1,782 and 1,764 at 4 and 8 px a cell). Their settled events: consult refused 1,991
(one to twenty times per window), no word candidate at the centre 227 and at the rest 227, wide
refused 226, cold refused 224 (rest) and 223 (live), straddle audit refused 4. Every one of the 227
was refused at the chain's consult at least once, 223 walked the whole ladder (consult, word at the
centre and the rest, wide, both cold rungs), 3 ended before the cold rungs and 1 at the straddle
audit.

| level-0 feature | placed | unplaced | unplaced share |
|---|---|---|---|
| a column line off the constant crosses | 58 | 56 | 49.1 % |
| none crosses | 437 | 171 | 28.1 % |
| a lab joint crosses | 354 | 163 | 31.5 % |
| no lab joint crosses | 141 | 64 | 31.2 % |
| a joint the profile wrote as a line crosses | 118 | 65 | 35.5 % |
| an irregular row gap inside | 272 | 140 | 34.0 % |
| no irregular row gap | 223 | 87 | 28.1 % |
| page-row band 0 to 799 / 800 to 1,599 / 1,600 to 2,399 / 2,400 to 3,199 / 3,200 on | | | 38.0 / 17.6 / 30.2 / 31.7 / 38.4 % |

Lab lines per 100 cells inside the windows: placed rows 4.209, cols 4.244; unplaced rows 4.124,
cols 4.278. So the 2 px level's failures do not follow the joints (31.5 % against 31.2 %) or the line
density; they follow the off-constant column lines (49.1 % against 28.1 %: 56 of the 227) and,
weakly, the irregular row gaps and the page's top and bottom bands. The rest, about three quarters
of the unplaced windows, refuse at the consult with no line error of the profile on them.

### 5. The pilots' estimator

Not run. `b_pilots.py` (`scratch/typed-11-11/dots-2400/panel-state/real/steps-real/`) needs, besides
the placements' native affines and cells (which the record holds), the scan's pixels: its `observe`
reads, per window, plane and pilot site, the density of the 2400 dpi scan
(`scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`, by `tifffile.memmap`) at the affine centre (5 px box)
and a quarter cell before and after it along both axes (3 px boxes), and its held-out check reads the
same at the centres moved by the candidate schedule; and the page's ground truth
(`page006_gt.npy`) for the pilots' printed values. The record holds no pilot sample, and reading the
scan was outside this order. So the one-cell-off schedules were not scored either.

## The answer to decision 3

The residue on lines is there, and it is the profile's: lines it placed a cell off, not lines it
missed or invented. On this run the profile missed no line. It invented two row lines, both at the
field's edge, which cost about 15 tile-planes. It wrote three lab joints as lines, which cost no
certificates measurably (the excess is -32, -4 and +4 tile-planes). It
placed five column lines a cell off the constant: 674, 697, 744 (the line with a joint on it), 768
and 1049. Those five are the only lab lines the placements hold exact less than half the time. They
cross 55 and 72 % of the unplaced windows at 4 and 8 px a cell against 15 % of the placed ones. The
208 tiles they run through certify C 25 %, M 0 %, Y 36 %, against 84, 40 and 80 % on the tiles 65
cells or more away from them: about 294 tile-planes, 13 % of the page's 2,218 uncertified (C 26 %,
M 7 %, Y 19 % of each plane's). So phase 2's refiner has real work on this page: it would move five
indices by one cell. A re-indexing of the profile's lines against the pilots and the certified
cells is exactly that.

Most of the residue lies elsewhere. Magenta certifies 37 % of the tiles even where every line is
held exact, against 82 % for cyan. That is the read, which the critic's note in section 2 names as
the lever on M. At the 2 px level about three quarters of the unplaced windows carry no line error
and refuse at the chain's consult: that is the level's own problem. Inside the placed windows,
3 % of the row entries and 12 % of the column entries are assigned a cell off on lines the profile
has right. That is the pose's assignment, which a page-cell `PrintSteps` would make exact by
construction; overlapping windows cover for most of it, since 1,581 of 1,848 fully covered tiles
have every line held exact by some placement.

## What it could not do, and deviations

- Part 5 is not run (above).
- The plan's F7 row also names the placements' slices as a version-2 list per capture and the S/D
  split of the 1200 dpi errors that `compare.py` gives; this order asked neither, and neither was
  built (this record is 2400 dpi).
- The fact carries no device pitch; part 1's measured cell is the lab's, borrowed (Method).
- The windows' and tiles' page positions for the profile's invented items and the joints go through
  the lab's mean-lattice affine (rms 9 px), good to about a cell; the bottom invented row line
  maps just past the field and is counted in the 1..32 bin.
- The causes named for the scattered one-off entries (the pose's scale) and for the 2 px level's
  refusals (the level) are readings of the pattern, not measured here.
