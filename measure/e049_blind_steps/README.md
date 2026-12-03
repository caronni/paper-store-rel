# measure/e049_blind_steps — the dropped dot lines of the e049 scans found blind, repaired by interpolated lines, compared with the ground-truth-aware repair (2026-11-18)

A measurement on the material of experiment 049 (`experiments/049-stage5-cmy8-dropped-lines.md`):
the seven stage-5 cmy8 pages printed on the Xerox AltaLink on 2026-11-11, scanned at 2400 and
1200 dpi, whose print dropped every 47th 600-dpi dot row and column (141 rows, 98 columns per
page), and whose flatbed scans carry 11 sensor joints at fixed scan columns. The lab repaired the
scans with each page's ground truth (`experiments/049-stage5-cmy8-dropped-lines/reinsert/`).
Here the same lines are found from the pixels alone, each is mitigated by inserting an
interpolated line, and the result is compared with the lab's. Everything it produces goes to
`scratch/e049-blind/`, never committed. The scans, the lab's line lists and the lab's repaired
twins are read only. No decode is run here.

## Method, in one paragraph

The detector reads the scan by memory map in bands of 32 cells (horizontal bands for the column
lines, vertical ones for the row lines, stepping by half a band), takes in each band the gradient
magnitude along the lines' axis of the three channels, estimates the lattice's tilt within the
band from the phase of the cell frequency between its two halves, projects the gradient onto the
axis with that shear, and demodulates the projection at the cell frequency; the three channels'
demodulated profiles are summed after each is turned by the constant phase that aligns its
lattice with the red channel's. The cell pitch is found blind: the strongest spectral line of the
projection (on these prints the mirror line) is the start, and the frequency that makes the
squared profile flat (a dropped dot steps the phase by pi, which the square removes) is the
device pitch. In every band a step of the lattice phase is a candidate (the coherence loss of the
half windows on both sides of each point, each candidate re-located by the split that maximises
the two coherent sums); the lattice before and after a candidate comes from the segments' own
fits, so START and END of the thinned cell and the step J = p - (END - START) are measured, J one
dot for a dropped line and the paper the flatbed loses at a joint, measured modulo one cell and
taken over a line's bands as a circular median. Candidates are linked across bands into tracks
(the prediction from band to band carries a robust slope, so a page rotated by several mrad
links as a straight one); the strong tracks give the lattice's displacement field over the scan
(its rotation and bow, each line's own, interpolated across the axis), or, with fewer than 20 of
them, the bands' tilts integrated down the page give it; in that field's frame every dropped
line is straight. The candidates of all bands are pooled in that frame, and what is left is
pooled in the scan frame, where a joint is straight. Every pooled line is then measured again
in every band at its expected position (each band's END moved by whole cells to within half a
cell of that position, since the snap to a lattice boundary slips by a cell where the split's
noise exceeds half a cell), and is kept by that measurement: a line is discarded within two
cells of the field's edge or when its END residual about its smoothed polyline exceeds a fifth
of a cell; a dropped line is one whose step is a dot within the tolerance (from the strong
tracks' step cluster, or re-derived from the measured lines); a line is a joint when its
positions scatter less in the scan frame than in the lattice frame by a factor 0.6 and its
step is not more than a dot, and a scan-frame line measured in enough bands with its step
visible in the profile itself is a joint whatever its step; a lattice-frame line stepping by
more than a dot by a quarter cell is a dropped line with a joint on it, and is written as
both. Each dropped line's END positions are smoothed into its polyline; a joint is one
vertical line at the median of its split positions. The repair inserts, rows first then
columns, round(n w) - round((n - 1) w) px at the n-th dropped line (w half the device pitch,
the lab's rule) and round(loss) px at a joint, each inserted px a linear interpolation of the
two scan px on either side; the comparison pairs the blind lines with the lab's by position
and maps every output px of both repairs back to its scan px.

## Files

| file | what |
|---|---|
| `blind.py` | the detector: scan pixels in, a line list out (`SCAN.blind.lines.json`), no ground truth, no line list, no declared dpi |
| `repair.py` | the repair: scan plus a line list in, the corrected TIFF out with its sha256 (`SCAN.blind.tiff`, `.json`, `.sha256`) |
| `compare.py` | the comparison: a blind line list against the lab's, a blind TIFF against the lab's twin (`SCAN.compare.json`) |
| `tables.py` | prints the README's tables from the json files into `scratch/e049-blind/tables.md` and `tables.json`; no number typed; `--check` reconciles the files against each other |
| `run_all.sh` | the batch: for each scan the detector, the repair and the comparison, with a log per step under `scratch/e049-blind/logs/` |

Run, from the repo root (the batch takes about three minutes per scan; the whole set under an
hour; the detector's peak memory 2.3 GB at 2400 dpi with 8 workers):

    measure/e049_blind_steps/run_all.sh 2400-7 1200-7 2400-1 2400-2 2400-3 2400-4 2400-5 2400-6 1200-1 1200-2 1200-3 1200-4 1200-5 1200-6 > scratch/e049-blind/logs/run_all.log 2>&1 &
    PYTHONPATH=src:. env/bin/python -m measure.e049_blind_steps.tables --dir scratch/e049-blind --out scratch/e049-blind/tables.md --json scratch/e049-blind/tables.json --check

## The line list (`SCAN.blind.lines.json`)

The authority on the format is the docstring of `blind.py`. It is the lab's version-2 form, so
the lab's `Lines` class and `apply_maps` read it as they read the lab's own lists:

- `scan`, `scan_sha256`, `scan_shape_hw` (H, W), `resolution_tag_dpi` (the TIFF tag, reported,
  never used), `channel`, `params` (every threshold the run used), `conventions`.
- `pitch`: per axis (`rows`, `cols`) three estimates of the device pitch in scan px (the full
  cell between steps): `device_pitch_segments_px` (the median of the segments' own fits beside
  the dropped lines, the one the repair uses as `2 w_px_per_dot`), `device_pitch_z2_px` (the
  frequency that makes the squared profile flat, the pass-1 estimate) and
  `device_pitch_lines_px` (from the gaps between consecutive dropped lines); the dpi the first
  implies for a 600-dpi dot; the dropped lines' step `J_drop_px` with its spread and the
  tolerance used; the field's extent `field_px`.
- `rows`, `cols`: per axis `w_px_per_dot`, `bands` (with field), `band_cells`, and `lines`, one
  entry per dropped line in scan order, each with `id`, `cls` (`drop`), `points` (the smoothed
  polyline), `points_raw` (the END measured per band), `step_px` and `step_sd_px` (J over the
  bands), `pitch_px` (the segments' pitch at this line), `bands_found` / `bands_total` /
  `confidence` (the share of the bands with field in which the line was measured),
  `support_pooled` (the share of bands whose candidates pooled into it), `fit_rms_px` (the END
  residual about the polyline), `frame` (`lattice`, `scan` or `undecided`) with the two residuals
  behind it, `step_class` and `joint_on_it`. A dropped line's inserted width is not stored: the
  lab's rule gives it, round(n w) - round((n - 1) w) for the n-th line in scan order.
  `other_lattice_frame_lines` lists the pooled candidates that were not kept, with why.
- `points` follows the lab's convention exactly: for rows `[x, y]` (the row line at scan column
  x lies at scan row y), for columns `[y, x]`; the position is the END of the thinned cell along
  the axis in scan order, the first px whose centre is at or past it belongs after the step;
  between points the line is linear, beyond its ends it continues with the slope of a line
  fitted to all its points (the lab's `Lines.evaluate`).
- `joints`: the scanner's joints on the column axis, each with `x_px` (the median of its split
  positions over the bands), `loss_px` (J over the bands), `width_px` (`round(loss_px)`, what
  the repair inserts), `bands`, `support`, `origin` (found in the scan frame; found in the
  lattice frame and fixed in the scan frame; a joint lying on a dropped line) and
  `step_like_dropped_dot`; `lattice` is the spacing they lie on, fitted from the smallest
  spacing between two of them, not assumed.
- `unclassified`: per axis what was found and not inserted, each with why (too few bands
  measured, at the field edge, a step only in the squared profile, or, on the row axis, a
  fixed-position line, which the repair does not take there).
- `page_affine_cells_to_px`: a placeholder diagonal of the two pitches, present because the
  lab's `Lines` class reads its signs; `page_lock` says there is none.

## The repair (`repair.py`)

Rows first, then columns, as the lab's `apply` does, and with the lab's ordering rule: within
one output row (column) the lines are ordered by their position there and the insertions
accumulate. At the n-th dropped line of an axis round(n w) - round((n - 1) w) whole px are
inserted at its position (w = `w_px_per_dot`, the lab's rule), at a joint its `width_px`;
every other output px is one scan px, unchanged. The inserted px are interpolated: px `i` of `n` (i = 1..n)
is `((n + 1 - i) * before + i * after) / (n + 1)`, `before` the last scan px before the line and
`after` the first px at or past it, per channel, rounded to uint8. Output: uncompressed RGB
uint8 TIFF with the scan's resolution tags copied, written in row chunks by workers from memory
maps; `.json` sidecar (sizes, px inserted per axis, the line list used, its sha256), `.sha256`.

## The comparison (`compare.py`)

Lines: the blind list against the lab's (`scratch/e049/runs/machine-1/*-reinserted.lines.json`, v2
with `joints`; for page 7 at 2400 dpi the v1 list, where the 11 joints are the 11 `wandering`
column lines). Each lab line is evaluated at fixed positions along it and matched to the nearest
blind line within half the spacing of the lines; found, missed, false per axis and class; the
position error (blind minus lab) at the matched positions in px and in cells (device pitch);
the class confusion (drop or joint, blind against the lab's family); the joints' lattice.
Pixels: the blind TIFF against the lab's twin: sizes; per line, where the inserted px lie
against the lab's; the fraction of output px that map to the same scan px, shifted by 1, 2 or
more; the mean absolute difference at the inserted lines between the interpolated px and the
lab's copies, and away from them; sampled on every 64th output row (the whole width). `--self`
checks the tool against itself (the lab's list and twin: every count equal, every error zero;
a perturbed copy of the list: the expected found, missed, false and confusion).

## What is blind, what is empirical

The detector reads only the scan; nothing of the lab, of the ground truth or of the TIFF's
resolution tag enters a computation (`resolution_tag_dpi` is copied into the output as a
report). The format's cell, k = 2 dots along each axis, is an input known before any page is
read; a dropped dot therefore steps the lattice by half a cell, and the measured dot step over
the device pitch confirms it (the tables give J_drop / p per scan). Pass 1 estimates the pitch
on 12 bands of 256 px spread over the scan; its pixel constants (a spectral search between 2.5
and 24 px per cell, 1 px of gradient smoothing, a 64 px high-pass) confine the method to cells
of 2.5 to 24 px, about 750 to 7200 dpi for this format; after the pitch is known every window
is in cells, and two floors remain in px (a step tolerance floor of 0.3 px in the strong tracks'
step cluster, a track slope clamp of 2 px per band). The thresholds (the coherence thresholds 0.4 and 0.12, the measurement's
0.25 and 0.15, the amplitude guard 0.25, the frame ratio 0.6, the step tolerance, the pooled
support 0.15 and 0.25, the measured share 0.3, the field fraction 0.35, END at the split plus
an eighth of a cell), the channel (`rgb`) and the band (32 cells, stepping 16) are empirical:
they were set while scoring page 7 at 2400 dpi against the lab's list, with the development
scripts under `scratch/e049-blind/dev/`. Page 7 at 2400 dpi is therefore in-sample; the other
six pages and the seven 1200 dpi scans are the test.

## What the blind method cannot do

- Tell a joint from a dropped line by the step alone when the joint's loss is within about
  half a px of one dot at 2400 dpi (the lab's losses are 2.9 to 3.8 px against a 4.0 px dot;
  at 1200 dpi 1.4 to 2.1 against 2.0), and by the frame unless the page's rotation or bow
  moves the lattice across the bands by clearly more than the scatter of a joint's split
  positions, which is a sawtooth of up to one cell (MAD 3 to 4.5 px at 2400 dpi). Where
  neither decides, the line is written as a dropped line: it is inserted one dot wide at a
  vertical line, which repairs most of the joint, and it shifts the count n of every later
  dropped line by one. The tables say per scan how many of the lab's joints went that way.
- Separate a joint lying on a dropped line. The two steps nearly cancel in the profile (a dot
  and 0.82 of a dot make a step of 1.82 pi, which looks like -0.18 pi); the square finds the
  joint, and the measured step, read modulo one cell and taken on the circle, is a dot plus
  the loss. Only when that exceeds a dot by a quarter cell is the line written as a dropped
  line with a joint on it, inserting both. Page 7 has one such pair (the lab's joint 743 on
  its column 744); the tables say whether it was taken.
- Read a step's sign. Every step is measured modulo one cell and taken as a loss: a dropped
  dot cannot be told from an inserted one, a joint that loses paper from one that overlaps.
  On this material (a print that only shrinks, a flatbed that only loses) that is right.
- Place joints on the row axis. The flatbed's sensor runs along scan x, its joints are
  vertical scan columns; fixed-position lines on the row axis are reported under
  `unclassified.rows` and never inserted. On page 7 those are phase drifts the squared
  profile shows, not steps; the detector names them so.
- Know the lab's END convention. The blind END is the red channel's lattice boundary (the
  cyan plane; the other two channels are turned onto it); it differs from the lab's END by a
  constant per axis and scan (about the planes' registration), which the tables print as the
  axis constant. The repair inserts at the blind END; the constant is not corrected, since
  nothing blind knows it.
- Tell the field edge from a line without a guard: a line within two cells of the field's
  edge is discarded, so a dropped line in the outermost two cells would be lost (the lab's
  first lines lie 16 and 23 cells in).
- Measure on paper the pitch to better than the two estimators agree: the segments' pitch,
  which the repair uses, and the pass-1 pitch differ by 0.1 % on page 7; the gap pitch runs
  low on an axis with joints, since a joint inside a gap shortens it by its loss.
- Work below about 750 dpi or above about 7200 dpi for this format, the range the pass-1
  constants admit, and tell a lattice from a strong periodic texture of a similar period,
  which it never had to on this material.

## How to read the numbers

- A line's position is the END of the thinned cell in both lists. The blind END is the lattice
  boundary after the step as the gradient of the pixels gives it; the lab's END is the start of
  the next full cell as its ground-truth templates give it. The two conventions differ by a
  constant on each axis of each scan, which the per-line median error shows; the spread about
  that constant is the blind method's position noise.
- A joint's position is its scan column: the median over the bands of the split that the phase
  gives. The lab's v2 lists carry a joint's x; in the v1 list of page 7 a joint is a column line
  at a cell index that wanders with the lattice, so its x is taken as the median x of its points.
- The pixel comparison maps every output px of both repairs back to its scan px. The counts
  "same source / off by 1 / 2 / more" are in output coordinates, so a different total of px
  inserted before a point (a joint written 3 px wide against the lab's 4, a line found by one
  side only) moves every later px and counts as "off by more"; it is not a position error. The
  per-line position error in scan px is the lines table's. "Inserted in both" are the output px
  that both repairs inserted at the same place; the mean absolute difference there is the
  interpolated value against the lab's copy of the dot before the line.

## Results

Every number below is read from `scratch/e049-blind/tables.json` by the script that wrote this
section (`scratch/e049-blind/readme_results.py`, a development script); the tables that follow
are `scratch/e049-blind/tables.md` as `tables.py` printed it on 2026-11-18 from the json files of
the batch of that evening, whose reconciliations gave "365 passed, 0 failed, 27 not run.".

**The 2400 dpi scans** (seven pages; the lab's lists give 141 dropped rows, 98 dropped columns and 11 joints on each). Rows: 139 to 141 of 141 found per scan, 3 missed and 1 false over the seven. Dropped columns: 96 to 98 of 98 found per scan as dropped lines; over the seven, 4 of the lab's column lines (dropped lines and joints together) were missed and 4 blind column lines had no lab line within half the spacing. Joints: 8 to 11 of 11 found per scan (70 of 77 in all, 63 of them within half a cell of the lab's column), 7 missed, 0 false; 6 of the lab's joints were written as dropped lines (0 to 3 per scan) and 0 of the lab's dropped lines as joints. Position: the axis constant (blind END minus lab END, the median over the dropped lines) is -0.36 to 1.49 px on rows and -1.15 to 1.76 px on columns (-0.045 to 0.186 and -0.143 to 0.220 cells); the per-line medians scatter about it with a MAD of 0.09 to 0.27 px on rows and 0.14 to 0.30 px on columns; the dropped lines whose median lies more than a quarter cell off the constant number 0 per scan on rows and 0 to 29 on columns. Pitch: the blind device pitch (the segments' median) differs from the lab's by -778 to -203 ppm on rows and -220 to 393 ppm on columns, and implies 2402.6 to 2405.3 dpi on rows and 2404.8 to 2415.5 dpi on columns for a 600-dpi dot against the tag's 2400. The detector took 134 to 193 s per scan.

**The 1200 dpi scans** (seven pages; the lab's lists give 141 dropped rows, 98 dropped columns and 11 joints on each). Rows: 137 to 141 of 141 found per scan, 6 missed and 4 false over the seven. Dropped columns: 96 to 98 of 98 found per scan as dropped lines; over the seven, 4 of the lab's column lines (dropped lines and joints together) were missed and 56 blind column lines had no lab line within half the spacing. Joints: 4 to 11 of 11 found per scan (52 of 77 in all, 42 of them within half a cell of the lab's column), 25 missed, 22 false; 26 of the lab's joints were written as dropped lines (0 to 7 per scan) and 2 of the lab's dropped lines as joints. Position: the axis constant (blind END minus lab END, the median over the dropped lines) is 0.27 to 0.49 px on rows and 0.59 to 1.18 px on columns (0.066 to 0.122 and 0.146 to 0.294 cells); the per-line medians scatter about it with a MAD of 0.09 to 0.15 px on rows and 0.11 to 0.58 px on columns; the dropped lines whose median lies more than a quarter cell off the constant number 0 to 4 per scan on rows and 1 to 42 on columns. Pitch: the blind device pitch (the segments' median) differs from the lab's by -739 to -6 ppm on rows and -580 to 172 ppm on columns, and implies 1201.0 to 1203.0 dpi on rows and 1201.7 to 1206.9 dpi on columns for a 600-dpi dot against the tag's 1200. The detector took 123 to 212 s per scan.

**Page 7's joint on a dropped line** (the lab's joint 743 on its column 744): found and written as both, the joint at x 6747.8 px with a loss of 2.60 px (3 px inserted) beside the dropped line. **Page 3 at 1200 dpi** carries a cluster the method cannot explain: 12 false dropped lines and 13 false joints between x 3800 and 4450 px, around the lab's joint at 4235.8 px; the same page at 2400 dpi, a separate scan, shows none, and the red channel's mean and column-to-column deviation in that region are those of the rest of the field (checked by hand, not in a table). The lines there are inserted; the repair of that scan is wrong by that much.

**The emitted scans** are the blind repairs of all 14 scans, uncompressed RGB TIFF with the scans' resolution tags, their sha256 in T4; each equals, px for px, what the warp and the interpolation rule give from its line list (T5, consistency: 0 px differ). Against the lab's twins (T5, sampled on every 64th output row): over the output px that both repairs inserted at the same place, the interpolated value differs from the lab's copy of the dot before the line by 14.5 to 29.4 grey levels on average; where both inserted and the source px is the same (the comparable case, the smallest class, empty on one of the 1200 dpi scans), by 2.1 to 11.8 over the other 13; the share of output px whose scan source is the same in both repairs is 1.1 to 36.3 %, the rest being shifted by the differing totals of px inserted before them, which the per-line offsets with the cumulative difference taken out show as the line position differences of T2.

## The lab's check on the blind twins (2026-11-18, the owner's go of 21:25)

The lab's own check step (`experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines_v2.py --step check`,
the instrument behind e049's table T3) was run on every blind twin: it lays the page's ground
truth over the scan and over the twin and measures, on the same regular sample of 64-cell tiles
as for the lab's twins, the grid against a uniform lattice and the raw single-threshold cell
error per plane. It needs the page affine and each line's cell index, which the blind list does
not have; `eval_lines.py` writes, for the evaluation only, a copy of the blind list with the lab
list's page affine and, for every blind line paired with a lab printer line in the comparison,
the lab's index (the rest, 0 to 3 lines per scan on all but page 3 at 1200 dpi, take the index
the page affine gives at their position; T7c counts both). `run_check.sh` runs it; `check_tables.py`
prints T7 from the check files into `scratch/e049-blind/check-tables.md` and `.json`; the prose
below was written by `scratch/e049-blind/readme_check.py` from that json. The repair used none
of this.

**2400 dpi** (7 scans). After the blind repair the cell pitch against a uniform lattice is 8.002 to 8.022 / 8.012 to 8.044 px (y / x), against 8.009 to 8.023 / 8.013 to 8.045 on the lab's twins and 7.842 to 7.853 / 7.824 to 7.856 on the scans; the rows and columns scatter about one affine per tile by 0.49 to 0.61 / 0.51 to 0.68 px (lab 0.45 to 0.52 / 0.39 to 0.50, scans 1.13 to 1.21 / 1.20 to 1.28); the step left at the former row lines is 0.35 to 0.63 px (lab 0.34 to 0.39, scans 3.87 to 4.18), at the former column lines 0.28 to 0.66 px (lab 0.20 to 0.27, scans 4.05 to 4.16), at the joints 0.40 to 0.66 px (lab 0.33 to 0.49, scans 3.34 to 3.46). The former thinned cells measure -1.50 to -0.47 / -1.63 to -0.43 px (rows / cols) short of a full cell on the blind twins against -0.24 to -0.12 / -0.21 to -0.03 on the lab's: the blind END lies after the lab's, so part of each inserted block falls into the next cell as the lab's index counts it. The raw single-threshold cell error over all cells: C 0.0556 to 0.0689 (lab 0.0547 to 0.0672, scans 0.0769 to 0.0920), on the former thinned cells 0.290 to 0.305 (lab 0.282 to 0.304, scans 0.233 to 0.254), elsewhere 0.0348 to 0.0481 (lab 0.0344 to 0.0477); M 0.0675 to 0.0866 (lab 0.0672 to 0.0860, scans 0.0836 to 0.1090), on the former thinned cells 0.271 to 0.288 (lab 0.275 to 0.294, scans 0.226 to 0.251), elsewhere 0.0485 to 0.0687 (lab 0.0479 to 0.0682); Y 0.1449 to 0.1651 (lab 0.1413 to 0.1637, scans 0.1605 to 0.1835), on the former thinned cells 0.303 to 0.323 (lab 0.287 to 0.310, scans 0.274 to 0.297), elsewhere 0.1309 to 0.1509 (lab 0.1284 to 0.1507).

**1200 dpi** (7 scans). After the blind repair the cell pitch against a uniform lattice is 4.004 to 4.011 / 4.005 to 4.025 px (y / x), against 4.004 to 4.009 / 4.005 to 4.023 on the lab's twins and 3.920 to 3.925 / 3.913 to 3.931 on the scans; the rows and columns scatter about one affine per tile by 0.30 to 0.41 / 0.33 to 0.40 px (lab 0.26 to 0.30 / 0.25 to 0.27, scans 0.59 to 0.64 / 0.62 to 0.63); the step left at the former row lines is 0.21 to 0.26 px (lab 0.13 to 0.19, scans 1.92 to 2.08), at the former column lines 0.24 to 0.31 px (lab 0.11 to 0.15, scans 1.99 to 2.14), at the joints 0.24 to 1.70 px (lab 0.24 to 0.32, scans 1.29 to 1.74). The former thinned cells measure -0.65 to -0.46 / -0.93 to -0.60 px (rows / cols) short of a full cell on the blind twins against -0.13 to -0.03 / -0.14 to -0.05 on the lab's: the blind END lies after the lab's, so part of each inserted block falls into the next cell as the lab's index counts it. The raw single-threshold cell error over all cells: C 0.0715 to 0.0866 (lab 0.0643 to 0.0849, scans 0.0880 to 0.1040), on the former thinned cells 0.282 to 0.308 (lab 0.260 to 0.291, scans 0.236 to 0.265), elsewhere 0.0513 to 0.0672 (lab 0.0469 to 0.0666); M 0.0783 to 0.1017 (lab 0.0768 to 0.0942, scans 0.0950 to 0.1160), on the former thinned cells 0.270 to 0.295 (lab 0.266 to 0.283, scans 0.240 to 0.257), elsewhere 0.0597 to 0.0844 (lab 0.0594 to 0.0780); Y 0.1537 to 0.1757 (lab 0.1503 to 0.1722, scans 0.1683 to 0.1883), on the former thinned cells 0.309 to 0.330 (lab 0.288 to 0.311, scans 0.282 to 0.303), elsewhere 0.1395 to 0.1615 (lab 0.1381 to 0.1600).

So the blind twins carry the lab's grid: the same pitch, a quarter to half a px more scatter
about a tile's affine, a step at the former lines a tenth to a third of a px larger (a few
tenths on the columns, where the joints written as dropped lines and the lines placed off the
constant lie), and a cell error one to two thousandths above the lab's twins on every plane,
against a tenth or more below the unrepaired scans. The former thinned cells read slightly worse
on both repairs than on the scans, more so on the blind twins, whose inserted block starts a px
or two later than the lab's cell edge.

### The channel reference, tested on page 7 (22:30, the owner's go)

The offset above has a part fixed in the page frame: the blind END followed the red channel's
lattice (the cyan plane), the lab's END the raster edge its templates fit on all planes, and
the plane registration separates the two (the column constant is +0.7 to +1.8 px on the pages
scanned at 0° and -0.5 to -1.1 px on the two scanned at 180°). `blind.py` now references the
combined lattice to the circular mean of the three channels' phases (one line in
`combine_channels`). Tested on page 7 at 2400 dpi only, into `scratch/e049-blind/mean3/`, the
twin under the receiver untouched (its sha256 unchanged); the table is printed by
`scratch/e049-blind/mean3/table.py` from the comparison and check files of both runs:

| quantity (page 7, 2400 dpi) | red reference (the twin the receiver reads) | mean of the three channels | the lab's twin |
|---|---|---|---|
| rows: axis constant, blind END minus lab END, px (per-line MAD) | -0.36 (0.27) | +0.65 (0.25) | 0 by definition |
| rows: dropped lines off the constant by more than p/4 | 0 | 0 | - |
| cols: axis constant, blind END minus lab END, px (per-line MAD) | +1.45 (0.14) | +0.20 (0.13) | 0 by definition |
| cols: dropped lines off the constant by more than p/4 | 8 | 3 | - |
| pitch y, px | 8.0113 | 8.0113 | 8.0109 |
| pitch x, px | 8.0176 | 8.0183 | 8.0228 |
| rms of the rows about a tile affine, px | 0.539 | 0.575 | 0.519 |
| rms of the columns, px | 0.643 | 0.519 | 0.453 |
| step at the former row lines, px | 0.346 | 0.401 | 0.362 |
| step at the former column lines, px | 0.588 | 0.353 | 0.264 |
| step at the joints, px | 0.465 | 0.374 | not in the file |
| former thinned cells, width short of a cell, rows, px | -0.47 | -0.91 | not in the file |
| the same, columns, px | -1.59 | -0.73 | not in the file |
| raw cell error C, all cells | 0.0654 | 0.0631 | 0.0634 |
| raw cell error C, former thinned cells | 0.3041 | 0.2857 | 0.2846 |
| raw cell error C, elsewhere | 0.0445 | 0.0436 | 0.0434 |
| raw cell error M, all cells | 0.0675 | 0.0677 | 0.0682 |
| raw cell error M, former thinned cells | 0.2840 | 0.2843 | 0.2857 |
| raw cell error M, elsewhere | 0.0485 | 0.0487 | 0.0485 |
| raw cell error Y, all cells | 0.1449 | 0.1452 | 0.1442 |
| raw cell error Y, former thinned cells | 0.3047 | 0.3089 | 0.2874 |
| raw cell error Y, elsewhere | 0.1309 | 0.1308 | 0.1312 |


On the columns the change removes the offset (the constant +1.45 to +0.20 px, the step left at
the former column lines 0.59 to 0.35 px, the cyan cell error to the lab's twin's value); on the
rows it moves the constant from -0.36 to +0.65 px and leaves every cell error where it was. So
the lab's END convention is the plane mean on x and not on y, and no single blind reference
matches it on both axes; the cell error, which is what the read sees, does not care on the rows
and prefers the mean of the three on the columns. The code keeps the mean-of-three reference;
the 14 twins the receiver is reading were made with the red reference and were not rerun.

The same test on page 1 at 2400 dpi, the page scanned at 180° (23:00, the owner's go), the twin under the
receiver again untouched (its sha256 unchanged):

| quantity (stage5-cmy8-2400-p1) | red reference (the twin the receiver reads) | mean of the three channels | the lab's twin |
|---|---|---|---|
| rows: axis constant, blind END minus lab END, px (per-line MAD) | +1.29 (0.24) | +0.37 (0.27) | 0 by definition |
| rows: dropped lines off the constant by more than p/4 | 0 | 0 | - |
| cols: axis constant, blind END minus lab END, px (per-line MAD) | -0.53 (0.16) | +0.63 (0.14) | 0 by definition |
| cols: dropped lines off the constant by more than p/4 | 0 | 0 | - |
| pitch y, px | 8.0223 | 8.0226 | 8.0227 |
| pitch x, px | 8.0420 | 8.0422 | 8.0450 |
| rms of the rows about a tile affine, px | 0.605 | 0.507 | 0.448 |
| rms of the columns, px | 0.507 | 0.553 | 0.462 |
| step at the former row lines, px | 0.435 | 0.360 | 0.367 |
| step at the former column lines, px | 0.277 | 0.374 | 0.264 |
| step at the joints, px | 0.397 | 0.413 | 0.413 |
| former thinned cells, width short of a cell, rows, px | -1.36 | -0.72 | -0.12 |
| the same, columns, px | -0.44 | -0.98 | -0.03 |
| raw cell error C, all cells | 0.0567 | 0.0554 | 0.0557 |
| raw cell error C, former thinned cells | 0.3035 | 0.2886 | 0.2920 |
| raw cell error C, elsewhere | 0.0349 | 0.0348 | 0.0347 |
| raw cell error M, all cells | 0.0741 | 0.0749 | 0.0763 |
| raw cell error M, former thinned cells | 0.2705 | 0.2819 | 0.2939 |
| raw cell error M, elsewhere | 0.0566 | 0.0565 | 0.0568 |
| raw cell error Y, all cells | 0.1518 | 0.1519 | 0.1509 |
| raw cell error Y, former thinned cells | 0.3112 | 0.3115 | 0.3022 |
| raw cell error Y, elsewhere | 0.1378 | 0.1378 | 0.1375 |


Read together, the two pages settle what the offset is. With the red reference the constant
flips sign with the page's orientation on both axes (rows -0.36 px on page 7 at 0°
against +1.29 on page 1 at 180°, columns +1.45 against -0.53): the cyan plane's
registration against the plane average, a vector fixed on the page. With the mean of the three
channels the constant no longer flips (rows +0.65 and +0.37, columns +0.20 and
+0.63): what is left, a quarter to two thirds of a px with one sign on both axes and both
orientations, is fixed in the scanner's frame, the gradient's edge against the lab's template
edge, and is a convention, not a registration. On page 1 the change also brings the rows to the
lab's grid (the step at the former row lines 0.44 to 0.36 px, the lab 0.37) and costs the
columns a tenth of a px; the cyan cell error on the former thinned cells goes from 0.304 to 0.289
(the lab 0.292), the other planes stay within a hundredth. So the mean-of-three reference is the
right one, and the twins the receiver is reading, made with the red reference, carry the
registration part of the offset: 1 to 1.5 px on one axis of each page.

## T7. The lab's check step on the blind twins, beside the lab's own twins

From `SCAN.blind.tiff.check.json` (the lab's `reinsert_lines_v2.py --step check` run on the scan and the blind twin with the evaluation list of `eval_lines.py`, which carries the lab's page affine and line indices for the evaluation only) and from the record's `SCAN-reinserted.tiff.check.json` (the same check on the scan and the lab's twin). Pitch: the cell pitch against a uniform lattice, y / x px; rms: the row / column positions about one affine per tile, px; step: the median absolute step left at the former row lines / column lines / joints, px (the lab's v1 twin of page 7 carries no joint figure); thin width: the median deviation of the former thinned cells' width from a full cell, rows / cols, px. "scan" rows are the unrepaired scan as each check measured it (the sets of former thinned cells differ where the blind list's lines differ from the lab's).

| scan | measured | tiles | pitch y / x px | rms rows / cols px | step rows / cols / joints px | thin width rows / cols px |
|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | scan (lab check) | 53 | 7.8528 / 7.8523 | 1.155 / 1.246 | 4.077 / 4.081 / 3.632 | -3.787 / -3.714 |
| stage5-cmy8-2400-p1 | scan (blind check) | 53 | 7.8528 / 7.8523 | 1.155 / 1.246 | 4.077 / 4.084 / 3.423 | -3.787 / -3.739 |
| stage5-cmy8-2400-p1 | lab twin | 53 | 8.0227 / 8.0450 | 0.448 / 0.462 | 0.367 / 0.264 / 0.413 | -0.117 / -0.026 |
| stage5-cmy8-2400-p1 | blind twin | 53 | 8.0223 / 8.0420 | 0.605 / 0.507 | 0.435 / 0.277 / 0.397 | -1.362 / -0.442 |
| stage5-cmy8-2400-p2 | scan (lab check) | 54 | 7.8450 / 7.8235 | 1.198 / 1.257 | 4.113 / 4.138 / 3.509 | -3.862 / -3.802 |
| stage5-cmy8-2400-p2 | scan (blind check) | 54 | 7.8450 / 7.8235 | 1.198 / 1.257 | 4.113 / 4.138 / 3.464 | -3.862 / -3.803 |
| stage5-cmy8-2400-p2 | lab twin | 54 | 8.0150 / 8.0129 | 0.473 / 0.434 | 0.341 / 0.225 / 0.495 | -0.230 / -0.102 |
| stage5-cmy8-2400-p2 | blind twin | 54 | 8.0153 / 8.0117 | 0.609 / 0.581 | 0.633 / 0.314 / 0.656 | -1.500 / -0.431 |
| stage5-cmy8-2400-p3 | scan (lab check) | 53 | 7.8474 / 7.8538 | 1.170 / 1.241 | 4.089 / 4.107 / 3.378 | -3.952 / -3.809 |
| stage5-cmy8-2400-p3 | scan (blind check) | 53 | 7.8474 / 7.8538 | 1.170 / 1.241 | 4.089 / 4.113 / 3.350 | -3.952 / -3.801 |
| stage5-cmy8-2400-p3 | lab twin | 53 | 8.0169 / 8.0420 | 0.478 / 0.387 | 0.346 / 0.202 / 0.326 | -0.238 / -0.214 |
| stage5-cmy8-2400-p3 | blind twin | 53 | 8.0153 / 8.0415 | 0.493 / 0.524 | 0.363 / 0.388 / 0.489 | -0.517 / -0.994 |
| stage5-cmy8-2400-p4 | scan (lab check) | 54 | 7.8425 / 7.8302 | 1.188 / 1.252 | 4.120 / 4.124 / 3.357 | -3.839 / -3.836 |
| stage5-cmy8-2400-p4 | scan (blind check) | 54 | 7.8425 / 7.8302 | 1.188 / 1.252 | 4.120 / 4.130 / 3.335 | -3.839 / -3.836 |
| stage5-cmy8-2400-p4 | lab twin | 54 | 8.0117 / 8.0151 | 0.474 / 0.418 | 0.375 / 0.271 / 0.384 | -0.151 / -0.166 |
| stage5-cmy8-2400-p4 | blind twin | 54 | 8.0140 / 8.0147 | 0.527 / 0.676 | 0.422 / 0.656 / 0.544 | -0.623 / -1.456 |
| stage5-cmy8-2400-p5 | scan (lab check) | 53 | 7.8483 / 7.8563 | 1.210 / 1.284 | 4.180 / 4.089 / 3.426 | -3.797 / -3.910 |
| stage5-cmy8-2400-p5 | scan (blind check) | 53 | 7.8483 / 7.8563 | 1.210 / 1.284 | 4.180 / 4.089 / 3.421 | -3.797 / -3.910 |
| stage5-cmy8-2400-p5 | lab twin | 53 | 8.0152 / 8.0442 | 0.498 / 0.498 | 0.394 / 0.263 / 0.437 | -0.118 / -0.175 |
| stage5-cmy8-2400-p5 | blind twin | 53 | 8.0174 / 8.0444 | 0.550 / 0.666 | 0.468 / 0.516 / 0.501 | -0.625 / -1.625 |
| stage5-cmy8-2400-p6 | scan (lab check) | 54 | 7.8418 / 7.8354 | 1.129 / 1.201 | 3.883 / 4.045 / 3.428 | -3.791 / -3.750 |
| stage5-cmy8-2400-p6 | scan (blind check) | 54 | 7.8418 / 7.8354 | 1.129 / 1.201 | 3.920 / 4.045 / 3.390 | -3.795 / -3.750 |
| stage5-cmy8-2400-p6 | lab twin | 54 | 8.0088 / 8.0166 | 0.496 / 0.442 | 0.359 / 0.267 / 0.340 | -0.121 / -0.156 |
| stage5-cmy8-2400-p6 | blind twin | 54 | 8.0019 / 8.0202 | 0.595 / 0.642 | 0.380 / 0.541 / 0.453 | -0.520 / -1.602 |
| stage5-cmy8-2400-p7 | scan (lab check) | 53 | 7.8422 / 7.8374 | 1.152 / 1.214 | 3.872 / 4.145 / not in the file | not in the file / not in the file |
| stage5-cmy8-2400-p7 | scan (blind check) | 53 | 7.8422 / 7.8374 | 1.152 / 1.214 | 3.872 / 4.157 / 3.336 | -3.782 / -3.925 |
| stage5-cmy8-2400-p7 | lab twin | 53 | 8.0109 / 8.0228 | 0.519 / 0.453 | 0.362 / 0.264 / not in the file | not in the file / not in the file |
| stage5-cmy8-2400-p7 | blind twin | 53 | 8.0113 / 8.0176 | 0.539 / 0.643 | 0.346 / 0.588 / 0.465 | -0.472 / -1.594 |
| stage5-cmy8-1200-p1 | scan (lab check) | 53 | 3.9228 / 3.9257 | 0.629 / 0.618 | 2.098 / 1.989 / 1.747 | -1.961 / -1.908 |
| stage5-cmy8-1200-p1 | scan (blind check) | 53 | 3.9228 / 3.9257 | 0.629 / 0.618 | 2.072 / 1.989 / 1.641 | -1.952 / -1.885 |
| stage5-cmy8-1200-p1 | lab twin | 53 | 4.0059 / 4.0172 | 0.278 / 0.274 | 0.151 / 0.130 / 0.260 | -0.034 / -0.053 |
| stage5-cmy8-1200-p1 | blind twin | 53 | 4.0106 / 4.0181 | 0.409 / 0.356 | 0.249 / 0.248 / 0.411 | -0.543 / -0.701 |
| stage5-cmy8-1200-p2 | scan (lab check) | 54 | 3.9196 / 3.9131 | 0.589 / 0.616 | 2.006 / 2.045 / 1.791 | -1.952 / -1.919 |
| stage5-cmy8-1200-p2 | scan (blind check) | 54 | 3.9196 / 3.9131 | 0.589 / 0.616 | 2.006 / 2.045 / 1.733 | -1.952 / -1.919 |
| stage5-cmy8-1200-p2 | lab twin | 54 | 4.0040 / 4.0050 | 0.258 / 0.270 | 0.191 / 0.135 / 0.310 | -0.130 / -0.072 |
| stage5-cmy8-1200-p2 | blind twin | 54 | 4.0039 / 4.0047 | 0.299 / 0.354 | 0.213 / 0.286 / 0.317 | -0.649 / -0.825 |
| stage5-cmy8-1200-p3 | scan (lab check) | 53 | 3.9244 / 3.9285 | 0.637 / 0.621 | 2.101 / 2.029 / 1.868 | -2.003 / -1.906 |
| stage5-cmy8-1200-p3 | scan (blind check) | 53 | 3.9244 / 3.9285 | 0.637 / 0.621 | 2.064 / 2.018 / 1.290 | -2.001 / -1.858 |
| stage5-cmy8-1200-p3 | lab twin | 53 | 4.0087 / 4.0212 | 0.273 / 0.263 | 0.176 / 0.118 / 0.268 | -0.121 / -0.088 |
| stage5-cmy8-1200-p3 | blind twin | 53 | 4.0115 / 4.0210 | 0.372 / 0.327 | 0.261 / 0.237 / 1.701 | -0.519 / -0.601 |
| stage5-cmy8-1200-p4 | scan (lab check) | 54 | 3.9213 / 3.9154 | 0.602 / 0.634 | 2.078 / 2.143 / 1.843 | -1.941 / -2.008 |
| stage5-cmy8-1200-p4 | scan (blind check) | 54 | 3.9213 / 3.9154 | 0.602 / 0.634 | 2.078 / 2.143 / 1.735 | -1.941 / -1.974 |
| stage5-cmy8-1200-p4 | lab twin | 54 | 4.0040 / 4.0065 | 0.267 / 0.246 | 0.182 / 0.144 / 0.241 | -0.047 / -0.135 |
| stage5-cmy8-1200-p4 | blind twin | 54 | 4.0050 / 4.0086 | 0.321 / 0.352 | 0.255 / 0.304 / 0.241 | -0.551 / -0.797 |
| stage5-cmy8-1200-p5 | scan (lab check) | 53 | 3.9250 / 3.9313 | 0.616 / 0.627 | 2.064 / 2.070 / 1.789 | -1.923 / -1.990 |
| stage5-cmy8-1200-p5 | scan (blind check) | 53 | 3.9250 / 3.9313 | 0.616 / 0.627 | 2.039 / 2.069 / 1.727 | -1.901 / -1.990 |
| stage5-cmy8-1200-p5 | lab twin | 53 | 4.0092 / 4.0232 | 0.256 / 0.271 | 0.135 / 0.152 / 0.238 | -0.099 / -0.141 |
| stage5-cmy8-1200-p5 | blind twin | 53 | 4.0114 / 4.0250 | 0.375 / 0.400 | 0.253 / 0.305 / 0.401 | -0.565 / -0.935 |
| stage5-cmy8-1200-p6 | scan (lab check) | 54 | 3.9202 / 3.9168 | 0.599 / 0.626 | 1.969 / 2.119 / 1.725 | -1.927 / -1.876 |
| stage5-cmy8-1200-p6 | scan (blind check) | 54 | 3.9202 / 3.9168 | 0.599 / 0.626 | 1.969 / 2.117 / 1.530 | -1.927 / -1.865 |
| stage5-cmy8-1200-p6 | lab twin | 54 | 4.0047 / 4.0087 | 0.296 / 0.255 | 0.171 / 0.118 / 0.319 | -0.102 / -0.049 |
| stage5-cmy8-1200-p6 | blind twin | 54 | 4.0040 / 4.0087 | 0.329 / 0.357 | 0.210 / 0.251 / 0.364 | -0.493 / -0.623 |
| stage5-cmy8-1200-p7 | scan (lab check) | 53 | 3.9225 / 3.9190 | 0.614 / 0.633 | 1.921 / 2.095 / 1.730 | -1.983 / -2.002 |
| stage5-cmy8-1200-p7 | scan (blind check) | 53 | 3.9225 / 3.9190 | 0.614 / 0.633 | 1.921 / 2.095 / 1.610 | -1.983 / -1.988 |
| stage5-cmy8-1200-p7 | lab twin | 53 | 4.0073 / 4.0066 | 0.298 / 0.248 | 0.180 / 0.108 / 0.302 | -0.063 / -0.102 |
| stage5-cmy8-1200-p7 | blind twin | 53 | 4.0040 / 4.0124 | 0.320 / 0.360 | 0.212 / 0.304 / 0.437 | -0.458 / -0.813 |

T7b. The raw single-threshold cell error per plane (as the check measures it: one threshold per plane and tile on the channel that sees the plane), over all cells / on the former thinned cells / elsewhere / on the joint cells; the lab's own record (e049 T3) gives the same for its twins.

| scan | measured | plane | all | former thinned cells | elsewhere | joint cells | cells / former thinned / joint |
|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | scan (lab check) | C | 0.0778 | 0.2341 | 0.0638 | 0.1388 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | scan (lab check) | M | 0.0974 | 0.2474 | 0.0841 | 0.1305 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | scan (lab check) | Y | 0.1734 | 0.2908 | 0.1629 | 0.2013 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | lab twin | C | 0.0557 | 0.2920 | 0.0347 | 0.0928 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | lab twin | M | 0.0763 | 0.2939 | 0.0568 | 0.1360 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | lab twin | Y | 0.1509 | 0.3022 | 0.1375 | 0.1700 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | blind twin | C | 0.0567 | 0.3035 | 0.0349 | 0.0744 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | blind twin | M | 0.0741 | 0.2705 | 0.0566 | 0.1241 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p1 | blind twin | Y | 0.1518 | 0.3112 | 0.1378 | 0.1645 | 217088 / 17491 / 1088 |
| stage5-cmy8-2400-p2 | scan (lab check) | C | 0.0829 | 0.2416 | 0.0688 | 0.0938 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | scan (lab check) | M | 0.0897 | 0.2316 | 0.0771 | 0.0990 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | scan (lab check) | Y | 0.1697 | 0.2839 | 0.1596 | 0.1814 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | lab twin | C | 0.0609 | 0.3040 | 0.0393 | 0.0790 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | lab twin | M | 0.0685 | 0.2833 | 0.0494 | 0.0894 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | lab twin | Y | 0.1473 | 0.3002 | 0.1338 | 0.1649 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | blind twin | C | 0.0626 | 0.3046 | 0.0413 | 0.0625 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | blind twin | M | 0.0686 | 0.2726 | 0.0506 | 0.0868 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p2 | blind twin | Y | 0.1483 | 0.3027 | 0.1347 | 0.1536 | 221184 / 17866 / 1152 |
| stage5-cmy8-2400-p3 | scan (lab check) | C | 0.0769 | 0.2326 | 0.0628 | 0.1464 | 217088 / 17491 / 1216 |
| stage5-cmy8-2400-p3 | scan (lab check) | M | 0.0977 | 0.2366 | 0.0852 | 0.1546 | 217088 / 17491 / 1216 |
| stage5-cmy8-2400-p3 | scan (lab check) | Y | 0.1735 | 0.2919 | 0.1629 | 0.2163 | 217088 / 17491 / 1216 |
| stage5-cmy8-2400-p3 | lab twin | C | 0.0547 | 0.2824 | 0.0344 | 0.1172 | 217088 / 17491 / 1152 |
| stage5-cmy8-2400-p3 | lab twin | M | 0.0758 | 0.2747 | 0.0581 | 0.1241 | 217088 / 17491 / 1152 |
| stage5-cmy8-2400-p3 | lab twin | Y | 0.1534 | 0.3022 | 0.1402 | 0.1684 | 217088 / 17491 / 1152 |
| stage5-cmy8-2400-p3 | blind twin | C | 0.0556 | 0.2903 | 0.0348 | 0.0954 | 217088 / 17491 / 1216 |
| stage5-cmy8-2400-p3 | blind twin | M | 0.0765 | 0.2783 | 0.0587 | 0.0872 | 217088 / 17491 / 1216 |
| stage5-cmy8-2400-p3 | blind twin | Y | 0.1546 | 0.3132 | 0.1406 | 0.1735 | 217088 / 17491 / 1216 |
| stage5-cmy8-2400-p4 | scan (lab check) | C | 0.0833 | 0.2405 | 0.0693 | 0.1357 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | scan (lab check) | M | 0.0920 | 0.2354 | 0.0791 | 0.1514 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | scan (lab check) | Y | 0.1713 | 0.2883 | 0.1610 | 0.1680 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | lab twin | C | 0.0641 | 0.2836 | 0.0446 | 0.1016 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | lab twin | M | 0.0689 | 0.2758 | 0.0506 | 0.0947 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | lab twin | Y | 0.1511 | 0.3034 | 0.1376 | 0.1611 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | blind twin | C | 0.0664 | 0.2981 | 0.0458 | 0.1357 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | blind twin | M | 0.0711 | 0.2866 | 0.0520 | 0.1182 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p4 | blind twin | Y | 0.1533 | 0.3209 | 0.1385 | 0.1689 | 221184 / 17866 / 1024 |
| stage5-cmy8-2400-p5 | scan (lab check) | C | 0.0920 | 0.2536 | 0.0774 | 0.1547 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | scan (lab check) | M | 0.1090 | 0.2511 | 0.0962 | 0.1539 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | scan (lab check) | Y | 0.1835 | 0.2971 | 0.1733 | 0.2234 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | lab twin | C | 0.0672 | 0.2865 | 0.0477 | 0.0891 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | lab twin | M | 0.0860 | 0.2851 | 0.0682 | 0.1305 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | lab twin | Y | 0.1637 | 0.3097 | 0.1507 | 0.1891 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | blind twin | C | 0.0689 | 0.3042 | 0.0481 | 0.0898 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | blind twin | M | 0.0866 | 0.2876 | 0.0687 | 0.1094 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p5 | blind twin | Y | 0.1651 | 0.3234 | 0.1509 | 0.1992 | 217088 / 17491 / 1280 |
| stage5-cmy8-2400-p6 | scan (lab check) | C | 0.0774 | 0.2390 | 0.0632 | 0.0712 | 221184 / 17866 / 576 |
| stage5-cmy8-2400-p6 | scan (lab check) | M | 0.0836 | 0.2261 | 0.0710 | 0.0903 | 221184 / 17866 / 576 |
| stage5-cmy8-2400-p6 | scan (lab check) | Y | 0.1605 | 0.2738 | 0.1506 | 0.1493 | 221184 / 17866 / 576 |
| stage5-cmy8-2400-p6 | lab twin | C | 0.0627 | 0.2991 | 0.0419 | 0.0660 | 221184 / 17866 / 576 |
| stage5-cmy8-2400-p6 | lab twin | M | 0.0672 | 0.2866 | 0.0479 | 0.0781 | 221184 / 17866 / 576 |
| stage5-cmy8-2400-p6 | lab twin | Y | 0.1413 | 0.2880 | 0.1284 | 0.1510 | 221184 / 17866 / 576 |
| stage5-cmy8-2400-p6 | blind twin | C | 0.0647 | 0.3038 | 0.0441 | 0.0469 | 221184 / 17499 / 576 |
| stage5-cmy8-2400-p6 | blind twin | M | 0.0683 | 0.2725 | 0.0507 | 0.0608 | 221184 / 17499 / 576 |
| stage5-cmy8-2400-p6 | blind twin | Y | 0.1450 | 0.3093 | 0.1309 | 0.1528 | 221184 / 17499 / 576 |
| stage5-cmy8-2400-p7 | scan (lab check) | C | 0.0796 | 0.2327 | 0.0658 | not in the file | 217088 / 18045 / not in the file |
| stage5-cmy8-2400-p7 | scan (lab check) | M | 0.0857 | 0.2280 | 0.0728 | not in the file | 217088 / 18045 / not in the file |
| stage5-cmy8-2400-p7 | scan (lab check) | Y | 0.1612 | 0.2746 | 0.1509 | not in the file | 217088 / 18045 / not in the file |
| stage5-cmy8-2400-p7 | lab twin | C | 0.0634 | 0.2846 | 0.0434 | not in the file | 217088 / 18045 / not in the file |
| stage5-cmy8-2400-p7 | lab twin | M | 0.0682 | 0.2857 | 0.0485 | not in the file | 217088 / 18045 / not in the file |
| stage5-cmy8-2400-p7 | lab twin | Y | 0.1442 | 0.2874 | 0.1312 | not in the file | 217088 / 18045 / not in the file |
| stage5-cmy8-2400-p7 | blind twin | C | 0.0654 | 0.3041 | 0.0445 | 0.0451 | 217088 / 17491 / 576 |
| stage5-cmy8-2400-p7 | blind twin | M | 0.0675 | 0.2840 | 0.0485 | 0.0816 | 217088 / 17491 / 576 |
| stage5-cmy8-2400-p7 | blind twin | Y | 0.1449 | 0.3047 | 0.1309 | 0.1372 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | scan (lab check) | C | 0.0944 | 0.2545 | 0.0803 | 0.1146 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | scan (lab check) | M | 0.1129 | 0.2561 | 0.1003 | 0.1319 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | scan (lab check) | Y | 0.1883 | 0.3056 | 0.1779 | 0.2465 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | lab twin | C | 0.0700 | 0.2703 | 0.0522 | 0.1528 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | lab twin | M | 0.0930 | 0.2796 | 0.0765 | 0.1528 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | lab twin | Y | 0.1722 | 0.3115 | 0.1600 | 0.1910 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p1 | blind twin | C | 0.0784 | 0.2920 | 0.0587 | 0.0712 | 217088 / 18350 / 576 |
| stage5-cmy8-1200-p1 | blind twin | M | 0.0991 | 0.2953 | 0.0808 | 0.1354 | 217088 / 18350 / 576 |
| stage5-cmy8-1200-p1 | blind twin | Y | 0.1757 | 0.3300 | 0.1615 | 0.1840 | 217088 / 18350 / 576 |
| stage5-cmy8-1200-p2 | scan (lab check) | C | 0.1040 | 0.2654 | 0.0897 | 0.1111 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | scan (lab check) | M | 0.1119 | 0.2573 | 0.0991 | 0.1181 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | scan (lab check) | Y | 0.1874 | 0.3028 | 0.1772 | 0.1997 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | lab twin | C | 0.0849 | 0.2913 | 0.0666 | 0.1076 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | lab twin | M | 0.0918 | 0.2827 | 0.0750 | 0.0955 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | lab twin | Y | 0.1696 | 0.3074 | 0.1574 | 0.1962 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | blind twin | C | 0.0866 | 0.3080 | 0.0672 | 0.0625 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | blind twin | M | 0.0927 | 0.2927 | 0.0751 | 0.0851 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p2 | blind twin | Y | 0.1715 | 0.3297 | 0.1575 | 0.1962 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p3 | scan (lab check) | C | 0.0880 | 0.2477 | 0.0740 | 0.1059 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p3 | scan (lab check) | M | 0.1085 | 0.2547 | 0.0957 | 0.1493 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p3 | scan (lab check) | Y | 0.1809 | 0.3012 | 0.1702 | 0.2292 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p3 | lab twin | C | 0.0643 | 0.2602 | 0.0469 | 0.1458 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p3 | lab twin | M | 0.0876 | 0.2683 | 0.0715 | 0.1580 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p3 | lab twin | Y | 0.1624 | 0.3017 | 0.1500 | 0.2170 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p3 | blind twin | C | 0.0715 | 0.2824 | 0.0513 | 0.1719 | 217088 / 18903 / 192 |
| stage5-cmy8-1200-p3 | blind twin | M | 0.0935 | 0.2759 | 0.0760 | 0.2083 | 217088 / 18903 / 192 |
| stage5-cmy8-1200-p3 | blind twin | Y | 0.1676 | 0.3119 | 0.1537 | 0.2240 | 217088 / 18903 / 192 |
| stage5-cmy8-1200-p4 | scan (lab check) | C | 0.0881 | 0.2468 | 0.0741 | 0.0920 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p4 | scan (lab check) | M | 0.0986 | 0.2484 | 0.0854 | 0.1285 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p4 | scan (lab check) | Y | 0.1753 | 0.2972 | 0.1646 | 0.1632 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p4 | lab twin | C | 0.0740 | 0.2745 | 0.0562 | 0.1181 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p4 | lab twin | M | 0.0813 | 0.2658 | 0.0649 | 0.1597 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p4 | lab twin | Y | 0.1595 | 0.3014 | 0.1469 | 0.1997 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p4 | blind twin | C | 0.0766 | 0.3016 | 0.0560 | 0.1262 | 221184 / 18420 / 832 |
| stage5-cmy8-1200-p4 | blind twin | M | 0.0827 | 0.2919 | 0.0636 | 0.1106 | 221184 / 18420 / 832 |
| stage5-cmy8-1200-p4 | blind twin | Y | 0.1626 | 0.3215 | 0.1480 | 0.1887 | 221184 / 18420 / 832 |
| stage5-cmy8-1200-p5 | scan (lab check) | C | 0.0995 | 0.2596 | 0.0852 | 0.1979 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p5 | scan (lab check) | M | 0.1160 | 0.2586 | 0.1033 | 0.1736 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p5 | scan (lab check) | Y | 0.1880 | 0.3041 | 0.1776 | 0.2726 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p5 | lab twin | C | 0.0754 | 0.2767 | 0.0575 | 0.1667 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p5 | lab twin | M | 0.0942 | 0.2776 | 0.0780 | 0.1146 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p5 | lab twin | Y | 0.1694 | 0.3057 | 0.1573 | 0.2014 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p5 | blind twin | C | 0.0854 | 0.3039 | 0.0650 | 0.1462 | 217088 / 18350 / 896 |
| stage5-cmy8-1200-p5 | blind twin | M | 0.1017 | 0.2875 | 0.0844 | 0.1384 | 217088 / 18350 / 896 |
| stage5-cmy8-1200-p5 | blind twin | Y | 0.1753 | 0.3254 | 0.1613 | 0.1964 | 217088 / 18350 / 896 |
| stage5-cmy8-1200-p6 | scan (lab check) | C | 0.0891 | 0.2531 | 0.0747 | 0.0694 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p6 | scan (lab check) | M | 0.0950 | 0.2435 | 0.0819 | 0.1059 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p6 | scan (lab check) | Y | 0.1683 | 0.2851 | 0.1580 | 0.1806 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p6 | lab twin | C | 0.0724 | 0.2813 | 0.0541 | 0.0503 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p6 | lab twin | M | 0.0788 | 0.2739 | 0.0616 | 0.1059 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p6 | lab twin | Y | 0.1503 | 0.2875 | 0.1381 | 0.1753 | 221184 / 17866 / 576 |
| stage5-cmy8-1200-p6 | blind twin | C | 0.0757 | 0.3010 | 0.0551 | 0.0885 | 221184 / 18420 / 768 |
| stage5-cmy8-1200-p6 | blind twin | M | 0.0789 | 0.2700 | 0.0613 | 0.1367 | 221184 / 18420 / 768 |
| stage5-cmy8-1200-p6 | blind twin | Y | 0.1537 | 0.3087 | 0.1395 | 0.1823 | 221184 / 18420 / 768 |
| stage5-cmy8-1200-p7 | scan (lab check) | C | 0.0892 | 0.2490 | 0.0752 | 0.0972 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p7 | scan (lab check) | M | 0.0965 | 0.2460 | 0.0833 | 0.1406 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p7 | scan (lab check) | Y | 0.1683 | 0.2835 | 0.1582 | 0.1753 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p7 | lab twin | C | 0.0742 | 0.2728 | 0.0567 | 0.0990 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p7 | lab twin | M | 0.0768 | 0.2745 | 0.0594 | 0.0920 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p7 | lab twin | Y | 0.1541 | 0.2876 | 0.1424 | 0.1476 | 217088 / 17491 / 576 |
| stage5-cmy8-1200-p7 | blind twin | C | 0.0750 | 0.2977 | 0.0548 | 0.0951 | 217088 / 17984 / 768 |
| stage5-cmy8-1200-p7 | blind twin | M | 0.0783 | 0.2816 | 0.0597 | 0.1094 | 217088 / 17984 / 768 |
| stage5-cmy8-1200-p7 | blind twin | Y | 0.1565 | 0.3126 | 0.1423 | 0.1797 | 217088 / 17984 / 768 |

T7c. The evaluation lists: how many blind lines took their cell index from the lab's paired line and how many from the lab's page affine.

| scan | from the lab | from the affine |
|---|---|---|
| stage5-cmy8-2400-p1 | 239 | 4 |
| stage5-cmy8-2400-p2 | 237 | 1 |
| stage5-cmy8-2400-p3 | 238 | 0 |
| stage5-cmy8-2400-p4 | 239 | 1 |
| stage5-cmy8-2400-p5 | 238 | 1 |
| stage5-cmy8-2400-p6 | 237 | 1 |
| stage5-cmy8-2400-p7 | 239 | 3 |
| stage5-cmy8-1200-p1 | 239 | 9 |
| stage5-cmy8-1200-p2 | 238 | 2 |
| stage5-cmy8-1200-p3 | 236 | 23 |
| stage5-cmy8-1200-p4 | 234 | 4 |
| stage5-cmy8-1200-p5 | 239 | 7 |
| stage5-cmy8-1200-p6 | 238 | 8 |
| stage5-cmy8-1200-p7 | 239 | 10 |


## Tables

T3's pairs, T6's detail (every unclassified entry and every lattice-frame candidate not kept)
and the reconciliations are in `scratch/e049-blind/tables.md`; the tables here are the rest.

## T1a. The scan and its pitch

Pitch: the device pitch in scan px (the full cell between steps). Blind, three estimates per axis: segments (`pitch.AX.device_pitch_segments_px`, marked *: the one the repair uses, as 2 w), z2 (`device_pitch_z2_px`) and lines (`device_pitch_lines_px`); the dpi the segments one implies for a 600-dpi dot (`implied_dpi_for_600dpi_dots`); lab: 2 x `AX.w_px_per_dot` of the lab list. `device_pitch_lines_px` runs low on an axis with joints: a joint inside a gap between two dropped lines shortens that gap by the loss. The resolution tag is reported, never used.

| scan | scan file | h x w | resolution tag dpi | lab list | blind pitch rows px: segments* / z2 / lines | dpi rows | lab pitch rows px | blind pitch cols px: segments* / z2 / lines | dpi cols | lab pitch cols px | detector runtime s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | scratch/typed-11-11/stage5-cmy8-2400-p1.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/e049/runs/machine-1/stage5-cmy8-2400-p1-reinserted.lines.json (v2) | 8.0166* / 8.0214 / 8.0195 | 2404.97 | 8.0193 | 8.0487* / 8.0425 / 8.0383 | 2414.62 | 8.0475 | 144.4 |
| stage5-cmy8-2400-p2 | scratch/typed-11-11/stage5-cmy8-2400-p2.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/e049/runs/machine-1/stage5-cmy8-2400-p2-reinserted.lines.json (v2) | 8.0087* / 8.0110 / 8.0120 | 2402.60 | 8.0149 | 8.0181* / 8.0143 / 8.0139 | 2405.43 | 8.0195 | 167.7 |
| stage5-cmy8-2400-p3 | scratch/typed-11-11/stage5-cmy8-2400-p3.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/e049/runs/machine-1/stage5-cmy8-2400-p3-reinserted.lines.json (v2) | 8.0148* / 8.0155 / 8.0194 | 2404.45 | 8.0197 | 8.0485* / 8.0499 / 8.0442 | 2414.56 | 8.0487 | 150.3 |
| stage5-cmy8-2400-p4 | scratch/typed-11-11/stage5-cmy8-2400-p4.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/e049/runs/machine-1/stage5-cmy8-2400-p4-reinserted.lines.json (v2) | 8.0102* / 8.0152 / 8.0125 | 2403.06 | 8.0134 | 8.0161* / 8.0149 / 8.0128 | 2404.84 | 8.0179 | 153.6 |
| stage5-cmy8-2400-p5 | scratch/typed-11-11/stage5-cmy8-2400-p5.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/e049/runs/machine-1/stage5-cmy8-2400-p5-reinserted.lines.json (v2) | 8.0152* / 8.0178 / 8.0211 | 2404.57 | 8.0180 | 8.0516* / 8.0569 / 8.0370 | 2415.47 | 8.0484 | 157.8 |
| stage5-cmy8-2400-p6 | scratch/typed-11-11/stage5-cmy8-2400-p6.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/e049/runs/machine-1/stage5-cmy8-2400-p6-reinserted.lines.json (v2) | 8.0178* / 8.0042 / 8.0133 | 2405.33 | 8.0194 | 8.0196* / 8.0243 / 8.0023 | 2405.87 | 8.0208 | 133.6 |
| stage5-cmy8-2400-p7 | scratch/typed-11-11/stage5-cmy8-2400-p7.tiff | 28064 x 20416 | 2400.0 x 2400.0 | scratch/typed-11-11/dots-2400/reinsert/lines-p7.json (v1) | 8.0120* / 8.0078 / 8.0121 | 2403.61 | 8.0166 | 8.0217* / 8.0244 / 8.0086 | 2406.50 | 8.0215 | 193.3 |
| stage5-cmy8-1200-p1 | scratch/typed-11-11/stage5-cmy8-1200-p1.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p1-reinserted.lines.json (v2) | 4.0080* / 4.0042 / 4.0084 | 1202.39 | 4.0097 | 4.0164* / 4.0164 / 4.0150 | 1204.93 | 4.0188 | 182.5 |
| stage5-cmy8-1200-p2 | scratch/typed-11-11/stage5-cmy8-1200-p2.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p2-reinserted.lines.json (v2) | 4.0032* / 4.0031 / 4.0046 | 1200.95 | 4.0051 | 4.0058* / 4.0074 / 4.0019 | 1201.74 | 4.0051 | 168.8 |
| stage5-cmy8-1200-p3 | scratch/typed-11-11/stage5-cmy8-1200-p3.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p3-reinserted.lines.json (v2) | 4.0085* / 4.0077 / 4.0087 | 1202.56 | 4.0115 | 4.0214* / 4.0214 / 4.0181 | 1206.41 | 4.0223 | 212.0 |
| stage5-cmy8-1200-p4 | scratch/typed-11-11/stage5-cmy8-1200-p4.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p4-reinserted.lines.json (v2) | 4.0086* / 4.0028 / 4.0066 | 1202.57 | 4.0086 | 4.0078* / 4.0056 / 4.0015 | 1202.33 | 4.0085 | 123.4 |
| stage5-cmy8-1200-p5 | scratch/typed-11-11/stage5-cmy8-1200-p5.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p5-reinserted.lines.json (v2) | 4.0100* / 4.0080 / 4.0096 | 1202.99 | 4.0128 | 4.0231* / 4.0243 / 4.0180 | 1206.92 | 4.0228 | 183.6 |
| stage5-cmy8-1200-p6 | scratch/typed-11-11/stage5-cmy8-1200-p6.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p6-reinserted.lines.json (v2) | 4.0068* / 4.0043 / 4.0050 | 1202.03 | 4.0079 | 4.0095* / 4.0098 / 4.0029 | 1202.84 | 4.0091 | 128.8 |
| stage5-cmy8-1200-p7 | scratch/typed-11-11/stage5-cmy8-1200-p7.tiff | 14032 x 10208 | 1200.0 x 1200.0 | scratch/e049/runs/machine-1/stage5-cmy8-1200-p7-reinserted.lines.json (v2) | 4.0072* / 4.0052 / 4.0068 | 1202.17 | 4.0101 | 4.0105* / 4.0117 / 4.0056 | 1203.15 | 4.0126 | 191.3 |

## T1b. What was found, against the lab

Lines: blind `rows.count`, `cols.count`; lab: printer lines (v2 `rows.count`, `cols.count`; v1 `rows.count` and the cols lines with `wandering` false). Joints: blind `joints.count`; lab v2 `joints.count`, v1 the wandering cols lines. Lattice (spacing / offset / rms px): "compare" fits both on the lab's k base (the lab's first joint and median spacing), so its blind column is not blind; "own" is each file's own lattice (a v1 list carries none); "blind own by compare" is compare.py's fit of the blind joints on their own base.

| scan | rows blind | rows lab | cols blind | cols lab | joints blind | joints lab | lattice blind own | lattice lab own | lattice blind compare | lattice lab compare | lattice blind own by compare |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | 142 | 141 | 101 | 98 | 10 | 11 | 1727.87 / 3288.50 / 2.51 | 1728.00 / 1559.17 / 0.33 | 1727.87 / 1560.63 / 2.51 | 1728.00 / 1559.17 / 0.34 | 1727.87 / 3288.50 / 2.51 |
| stage5-cmy8-2400-p2 | 141 | 141 | 97 | 98 | 10 | 11 | 1727.95 / 1560.46 / 0.54 | 1728.03 / 1559.32 / 0.21 | 1727.95 / 1560.46 / 0.54 | 1728.03 / 1559.31 / 0.20 | 1727.95 / 1560.46 / 0.54 |
| stage5-cmy8-2400-p3 | 141 | 141 | 97 | 98 | 10 | 11 | 1728.03 / 1560.12 / 0.63 | 1728.03 / 1559.33 / 0.20 | 1728.03 / 1560.12 / 0.63 | 1728.03 / 1559.34 / 0.20 | 1728.03 / 1560.12 / 0.63 |
| stage5-cmy8-2400-p4 | 141 | 141 | 99 | 98 | 11 | 11 | 1728.08 / 1560.35 / 0.82 | 1727.93 / 1559.95 / 0.36 | 1728.08 / 1560.35 / 0.82 | 1727.93 / 1559.95 / 0.36 | 1728.08 / 1560.35 / 0.82 |
| stage5-cmy8-2400-p5 | 140 | 141 | 99 | 98 | 11 | 11 | 1727.97 / 1560.57 / 0.95 | 1728.01 / 1559.70 / 0.09 | 1727.97 / 1560.57 / 0.95 | 1728.01 / 1559.70 / 0.09 | 1727.97 / 1560.57 / 0.95 |
| stage5-cmy8-2400-p6 | 139 | 141 | 99 | 98 | 10 | 11 | 1728.06 / 3291.22 / 5.67 | 1727.96 / 1559.72 / 0.49 | 1728.06 / 1563.15 / 5.67 | 1727.97 / 1559.72 / 0.49 | 1728.06 / 3291.22 / 5.67 |
| stage5-cmy8-2400-p7 | 141 | 141 | 101 | 98 | 8 | 11 | 1727.69 / 1561.97 / 2.61 | not in the file | 1727.69 / 1561.97 / 2.61 | 1728.12 / 1561.39 / 0.77 | 1727.69 / 1561.97 / 2.61 |
| stage5-cmy8-1200-p1 | 142 | 141 | 106 | 98 | 5 | 11 | 1266.22 / 2406.48 / 204.46 | 863.99 / 779.63 / 0.09 | 864.25 / 778.44 / 1.73 | 863.99 / 779.63 / 0.09 | 1266.22 / 2406.48 / 204.46 |
| stage5-cmy8-1200-p2 | 142 | 141 | 98 | 98 | 11 | 11 | 863.96 / 780.45 / 0.56 | 863.99 / 779.56 / 0.13 | 863.96 / 780.45 / 0.56 | 863.99 / 779.56 / 0.13 | 863.96 / 780.45 / 0.56 |
| stage5-cmy8-1200-p3 | 141 | 141 | 118 | 98 | 24 | 11 | 40.20 / 432.90 / 11.69 | 863.99 / 779.59 / 0.25 | 887.25 / 598.14 / 118.70 | 863.99 / 779.59 / 0.25 | 40.20 / 432.90 / 11.69 |
| stage5-cmy8-1200-p4 | 137 | 141 | 101 | 98 | 9 | 11 | 874.82 / 701.43 / 89.51 | 864.02 / 779.39 / 0.23 | 874.82 / 701.43 / 89.51 | 864.02 / 779.39 / 0.23 | 874.82 / 701.43 / 89.51 |
| stage5-cmy8-1200-p5 | 142 | 141 | 104 | 98 | 12 | 11 | 876.20 / 694.80 / 89.27 | 864.00 / 779.52 / 0.16 | 876.20 / 694.80 / 89.27 | 864.00 / 779.52 / 0.16 | 876.20 / 694.80 / 89.27 |
| stage5-cmy8-1200-p6 | 140 | 141 | 106 | 98 | 5 | 11 | 2218.51 / 777.02 / 268.22 | 863.97 / 779.67 / 0.18 | 888.22 / 595.26 / 79.80 | 863.97 / 779.67 / 0.18 | 2218.51 / 777.02 / 268.22 |
| stage5-cmy8-1200-p7 | 141 | 141 | 108 | 98 | 8 | 11 | 885.50 / 632.52 / 81.76 | 864.00 / 779.46 / 0.16 | 885.50 / 632.52 / 81.76 | 864.00 / 779.44 / 0.19 | 885.50 / 632.52 / 81.76 |

## T2. Lines against the lab, per axis

Counts as compare.py pairs them (on cols both families: the lab's printer lines and joints, the blind drops and joints). found counts a blind line within half the lab's printer spacing of a lab line, whatever its class; found at place are the drop|printer pairs within a quarter cell of the axis constant. Axis constant (`axis_constant_px`): the median over the drop|printer pairs of their median error, px; pairs off it: drop|printer pairs whose median error is off the constant by more than p/4 and p/2 (p = `lab_cell_px`); samples off it: the same over their samples, of the samples counted. Error of the drop|printer class (`by_class`), blind minus lab at the samples inside both polylines: samples, median / MAD / min / max in px and in lab cells (px / `lab_cell_px`), per-line median error median / MAD / min / max px; the errors pooled over all pairs are in tables.json only. Confusion: blind cls | lab family.

| scan | axis | lab | blind | found | found at place | missed | false | axis constant px | pairs off > p/4 / > p/2 | samples off > p/4 / > p/2 | drop|printer samples | drop|printer error px | drop|printer error cells | drop|printer per-line median px | confusion |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | 141 | 142 | 141 | 141 | 0 | 1 | 1.289 | 0 / 0 | 221 / 123 of 4783 | 4783 | 1.294 / 0.607 / -7.519 / 10.175 | 0.1614 / 0.0757 / -0.9377 / 1.2688 | 1.289 / 0.240 / 0.465 / 2.113 | drop\|printer 141 |
| stage5-cmy8-2400-p1 | cols | 109 | 111 | 109 | 98 | 0 | 2 | -0.535 | 0 / 0 | 224 / 138 of 4814 | 4814 | -0.513 / 0.272 / -17.341 / 17.053 | -0.0637 / 0.0338 / -2.1549 / 2.1191 | -0.535 / 0.161 / -1.586 / 0.890 | drop\|printer 98, drop\|joint 1, joint\|joint 10 |
| stage5-cmy8-2400-p2 | rows | 141 | 141 | 141 | 141 | 0 | 0 | 1.487 | 0 / 0 | 267 / 141 of 4222 | 4222 | 1.501 / 0.610 / -7.517 / 5.354 | 0.1873 / 0.0761 / -0.9379 / 0.6680 | 1.487 / 0.161 / 1.002 / 2.341 | drop\|printer 141 |
| stage5-cmy8-2400-p2 | cols | 109 | 107 | 107 | 88 | 2 | 0 | -1.145 | 8 / 8 | 676 / 594 of 4404 | 4404 | -1.141 / 0.370 / -94.095 / 41.915 | -0.1423 / 0.0461 / -11.7332 / 5.2266 | -1.145 / 0.137 / -12.069 / 6.650 | drop\|printer 96, joint\|joint 10, drop\|joint 1 |
| stage5-cmy8-2400-p3 | rows | 141 | 141 | 141 | 141 | 0 | 0 | -0.253 | 0 / 0 | 108 / 49 of 4345 | 4345 | -0.242 / 0.578 / -24.072 / 16.040 | -0.0301 / 0.0721 / -3.0016 / 2.0001 | -0.253 / 0.142 / -0.614 / 0.346 | drop\|printer 141 |
| stage5-cmy8-2400-p3 | cols | 109 | 107 | 107 | 84 | 2 | 0 | 0.726 | 13 / 12 | 888 / 737 of 4464 | 4464 | 0.695 / 0.388 / -47.520 / 43.340 | 0.0864 / 0.0482 / -5.9041 / 5.3847 | 0.726 / 0.270 / -8.650 / 8.977 | drop\|printer 97, joint\|joint 10 |
| stage5-cmy8-2400-p4 | rows | 141 | 141 | 141 | 141 | 0 | 0 | 0.245 | 0 / 0 | 56 / 20 of 4280 | 4280 | 0.204 / 0.522 / -8.525 / 6.353 | 0.0254 / 0.0652 / -1.0638 / 0.7928 | 0.245 / 0.093 / -0.616 / 0.633 | drop\|printer 141 |
| stage5-cmy8-2400-p4 | cols | 109 | 110 | 109 | 69 | 0 | 1 | 1.321 | 29 / 29 | 1610 / 1459 of 4507 | 4507 | 1.191 / 0.603 / -78.525 / 79.931 | 0.1485 / 0.0752 / -9.7937 / 9.9691 | 1.321 / 0.301 / -8.184 / 9.800 | drop\|printer 98, joint\|joint 11 |
| stage5-cmy8-2400-p5 | rows | 141 | 140 | 140 | 140 | 1 | 0 | 0.038 | 0 / 0 | 62 / 25 of 4611 | 4611 | -0.008 / 0.548 / -7.265 / 15.480 | -0.0010 / 0.0683 / -0.9061 / 1.9306 | 0.038 / 0.192 / -0.806 / 0.636 | drop\|printer 140 |
| stage5-cmy8-2400-p5 | cols | 109 | 110 | 109 | 89 | 0 | 1 | 1.537 | 9 / 8 | 1007 / 816 of 4727 | 4727 | 1.496 / 0.439 / -23.196 / 35.153 | 0.1858 / 0.0545 / -2.8820 / 4.3677 | 1.537 / 0.195 / -7.045 / 2.279 | drop\|printer 98, joint\|joint 11 |
| stage5-cmy8-2400-p6 | rows | 141 | 139 | 139 | 139 | 2 | 0 | -0.061 | 0 / 0 | 37 / 12 of 4667 | 4667 | -0.063 / 0.620 / -6.171 / 8.624 | -0.0078 / 0.0774 / -0.7695 / 1.0754 | -0.061 / 0.268 / -0.855 / 0.862 | drop\|printer 139 |
| stage5-cmy8-2400-p6 | cols | 109 | 109 | 109 | 81 | 0 | 0 | 1.761 | 17 / 15 | 1262 / 1044 of 4893 | 4893 | 1.701 / 0.550 / -14.104 / 10.775 | 0.2121 / 0.0686 / -1.7584 / 1.3434 | 1.761 / 0.255 / -6.479 / 2.394 | drop\|printer 98, drop\|joint 1, joint\|joint 10 |
| stage5-cmy8-2400-p7 | rows | 141 | 141 | 141 | 141 | 0 | 0 | -0.364 | 0 / 0 | 121 / 66 of 4749 | 4749 | -0.332 / 0.646 / -2.857 / 7.997 | -0.0414 / 0.0805 / -0.3564 / 0.9975 | -0.364 / 0.272 / -0.986 / 0.730 | drop\|printer 141 |
| stage5-cmy8-2400-p7 | cols | 109 | 109 | 109 | 90 | 0 | 0 | 1.450 | 8 / 8 | 828 / 675 of 4895 | 4895 | 1.424 / 0.364 / -45.335 / 11.432 | 0.1775 / 0.0454 / -5.6517 / 1.4251 | 1.450 / 0.141 / -8.324 / 2.269 | drop\|printer 98, joint\|joint 8, drop\|joint 3 |
| stage5-cmy8-1200-p1 | rows | 141 | 142 | 141 | 140 | 0 | 1 | 0.488 | 1 / 1 | 102 / 69 of 2350 | 2350 | 0.498 / 0.294 / -6.455 / 4.497 | 0.1243 / 0.0734 / -1.6099 / 1.1215 | 0.488 / 0.153 / -3.224 / 0.967 | drop\|printer 141 |
| stage5-cmy8-1200-p1 | cols | 109 | 111 | 109 | 91 | 0 | 2 | 0.818 | 7 / 7 | 486 / 401 of 2428 | 2428 | 0.812 / 0.251 / -30.918 / 28.208 | 0.2021 / 0.0625 / -7.6935 / 7.0191 | 0.818 / 0.116 / -3.517 / 1.286 | drop\|printer 98, drop\|joint 6, joint\|joint 5 |
| stage5-cmy8-1200-p2 | rows | 141 | 142 | 141 | 141 | 0 | 1 | 0.446 | 0 / 0 | 19 / 12 of 2132 | 2132 | 0.457 / 0.280 / -3.719 / 4.070 | 0.1142 / 0.0699 / -0.9285 / 1.0161 | 0.446 / 0.101 / 0.153 / 0.860 | drop\|printer 141 |
| stage5-cmy8-1200-p2 | cols | 109 | 109 | 108 | 71 | 1 | 1 | 1.179 | 26 / 25 | 862 / 755 of 2290 | 2290 | 1.104 / 0.393 / -48.933 / 23.435 | 0.2757 / 0.0981 / -12.2177 / 5.8514 | 1.179 / 0.110 / -36.298 / 5.278 | drop\|printer 97, joint\|joint 11 |
| stage5-cmy8-1200-p3 | rows | 141 | 141 | 140 | 140 | 1 | 1 | 0.311 | 0 / 0 | 55 / 15 of 2322 | 2322 | 0.310 / 0.301 / -2.509 / 4.454 | 0.0772 / 0.0751 / -0.6256 / 1.1104 | 0.311 / 0.142 / -0.179 / 0.861 | drop\|printer 140 |
| stage5-cmy8-1200-p3 | cols | 109 | 142 | 108 | 95 | 1 | 34 | 0.585 | 1 / 1 | 190 / 117 of 2370 | 2370 | 0.582 / 0.198 / -7.724 / 12.941 | 0.1448 / 0.0491 / -1.9203 / 3.2174 | 0.585 / 0.108 / -4.063 / 0.940 | drop\|printer 96, joint\|printer 2, drop\|joint 6, joint\|joint 4 |
| stage5-cmy8-1200-p4 | rows | 141 | 137 | 137 | 133 | 4 | 0 | 0.486 | 4 / 4 | 147 / 112 of 2306 | 2306 | 0.485 / 0.296 / -6.663 / 4.448 | 0.1209 / 0.0738 / -1.6622 / 1.1097 | 0.486 / 0.140 / -3.424 / 1.093 | drop\|printer 137 |
| stage5-cmy8-1200-p4 | cols | 109 | 110 | 107 | 80 | 2 | 3 | 0.858 | 17 / 14 | 639 / 520 of 2407 | 2407 | 0.786 / 0.305 / -7.555 / 9.165 | 0.1960 / 0.0760 / -1.8847 / 2.2864 | 0.858 / 0.147 / -3.773 / 1.120 | drop\|printer 97, joint\|joint 8, drop\|joint 2 |
| stage5-cmy8-1200-p5 | rows | 141 | 142 | 141 | 141 | 0 | 1 | 0.480 | 0 / 0 | 22 / 8 of 2254 | 2254 | 0.470 / 0.278 / -1.936 / 7.545 | 0.1172 / 0.0692 / -0.4826 / 1.8802 | 0.480 / 0.090 / 0.073 / 0.768 | drop\|printer 141 |
| stage5-cmy8-1200-p5 | cols | 109 | 116 | 109 | 83 | 0 | 7 | 0.987 | 15 / 15 | 619 / 523 of 2297 | 2297 | 0.949 / 0.281 / -28.864 / 20.461 | 0.2359 / 0.0699 / -7.1752 / 5.0863 | 0.987 / 0.136 / -6.403 / 1.343 | drop\|printer 98, joint\|joint 11 |
| stage5-cmy8-1200-p6 | rows | 141 | 140 | 140 | 139 | 1 | 0 | 0.381 | 1 / 1 | 66 / 37 of 2361 | 2361 | 0.393 / 0.323 / -4.144 / 4.128 | 0.0981 / 0.0806 / -1.0339 / 1.0299 | 0.381 / 0.134 / -3.360 / 0.914 | drop\|printer 140 |
| stage5-cmy8-1200-p6 | cols | 109 | 111 | 109 | 56 | 0 | 2 | 0.788 | 42 / 41 | 1120 / 1000 of 2441 | 2441 | 0.700 / 0.865 / -88.404 / 9.665 | 0.1745 / 0.2157 / -22.0504 / 2.4107 | 0.788 / 0.577 / -3.317 / 1.647 | drop\|printer 98, drop\|joint 7, joint\|joint 4 |
| stage5-cmy8-1200-p7 | rows | 141 | 141 | 141 | 141 | 0 | 0 | 0.266 | 0 / 0 | 55 / 25 of 2387 | 2387 | 0.281 / 0.333 / -3.463 / 4.014 | 0.0702 / 0.0830 / -0.8637 / 1.0011 | 0.266 / 0.143 / -0.221 / 0.928 | drop\|printer 141 |
| stage5-cmy8-1200-p7 | cols | 109 | 116 | 109 | 87 | 0 | 7 | 0.926 | 11 / 9 | 655 / 508 of 2445 | 2445 | 0.901 / 0.279 / -7.001 / 14.129 | 0.2244 / 0.0696 / -1.7447 / 3.5212 | 0.926 / 0.126 / -3.894 / 1.497 | drop\|printer 98, drop\|joint 5, joint\|joint 6 |

T2 lists: misclassified (lab id, index, family -> blind id, cls), missed (lab id, index, family, median position px), false (blind id, cls, median position px).

| scan | axis | misclassified | missed | false |
|---|---|---|---|---|
| stage5-cmy8-2400-p1 | rows | none | none | 131 drop at 25163.8 |
| stage5-cmy8-2400-p1 | cols | joints[0] (0, joint) -> 4 drop | none | 0 drop at 1065.7; 42 drop at 8484.7 |
| stage5-cmy8-2400-p2 | rows | none | none | none |
| stage5-cmy8-2400-p2 | cols | joints[6] (6, joint) -> 59 drop | cols[12] (2012, printer) at 3281.2; cols[87] (251, printer) at 17066.4 | none |
| stage5-cmy8-2400-p3 | rows | none | none | none |
| stage5-cmy8-2400-p3 | cols | none | cols[76] (1801, printer) at 15369.6; joints[4] (4, joint) at 8471.6 | none |
| stage5-cmy8-2400-p4 | rows | none | none | none |
| stage5-cmy8-2400-p4 | cols | none | none | 69 drop at 13777.9 |
| stage5-cmy8-2400-p5 | rows | none | rows[4] (117, printer) at 1922.7 | none |
| stage5-cmy8-2400-p5 | cols | none | none | 86 drop at 17090.2 |
| stage5-cmy8-2400-p6 | rows | none | rows[98] (2321, printer) at 19102.2; rows[117] (2776, printer) at 22666.7 | none |
| stage5-cmy8-2400-p6 | cols | joints[0] (0, joint) -> 3 drop | none | none |
| stage5-cmy8-2400-p7 | rows | none | none | none |
| stage5-cmy8-2400-p7 | cols | cols[14] (301, joint) -> 13 drop; cols[45] (964, joint) -> 42 drop; cols[97] (2067, joint) -> 90 drop | none | none |
| stage5-cmy8-1200-p1 | rows | none | none | 131 drop at 12578.6 |
| stage5-cmy8-1200-p1 | cols | joints[0] (0, joint) -> 5 drop; joints[1] (1, joint) -> 15 drop; joints[4] (4, joint) -> 44 drop; joints[6] (6, joint) -> 64 drop; joints[7] (7, joint) -> 74 drop; joints[10] (10, joint) -> 104 drop | none | 0 drop at 409.8; 105 drop at 9452.2 |
| stage5-cmy8-1200-p2 | rows | none | none | 0 drop at 437.5 |
| stage5-cmy8-1200-p2 | cols | none | cols[3] (87, printer) at 784.7 | 21 drop at 2508.4 |
| stage5-cmy8-1200-p3 | rows | none | rows[136] (3225, printer) at 13120.4 | 131 drop at 12579.4 |
| stage5-cmy8-1200-p3 | cols | cols[39] (932, printer) -> joints[9] joint; cols[42] (1003, printer) -> joints[17] joint; joints[1] (1, joint) -> 14 drop; joints[4] (4, joint) -> 49 drop; joints[5] (5, joint) -> 63 drop; joints[6] (6, joint) -> 74 drop; joints[7] (7, joint) -> 84 drop; joints[10] (10, joint) -> 115 drop | joints[0] (0, joint) at 779.3 | 0 drop at 435.7; 39 drop at 3839.9; 41 drop at 3930.8; 42 drop at 3972.4; 43 drop at 3982.9; 45 drop at 4026.1; 46 drop at 4119.3; 47 drop at 4127.8; 50 drop at 4265.0; 51 drop at 4272.6; 53 drop at 4302.9; 54 drop at 4314.3; 55 drop at 4408.7; 85 drop at 6840.3; 105 drop at 8566.5; 116 drop at 9434.3; joints[0] joint at 435.4; joints[3] joint at 3838.0; joints[4] joint at 4022.7; joints[5] joint at 4035.8; joints[6] joint at 4051.9; joints[7] joint at 4071.9; joints[8] joint at 4085.8; joints[10] joint at 4116.5; joints[11] joint at 4161.0; joints[12] joint at 4175.8; joints[13] joint at 4212.2; joints[14] joint at 4252.5; joints[15] joint at 4271.8; joints[16] joint at 4360.8; joints[18] joint at 5966.6; joints[20] joint at 7697.3; joints[22] joint at 9432.7; joints[23] joint at 9474.7 |
| stage5-cmy8-1200-p4 | rows | none | rows[70] (1675, printer) at 7016.5; rows[74] (1769, printer) at 7386.5; rows[79] (1886, printer) at 7845.5; rows[89] (2117, printer) at 8748.0 | none |
| stage5-cmy8-1200-p4 | cols | joints[4] (4, joint) -> 42 drop; joints[6] (6, joint) -> 62 drop | cols[78] (1848, printer) at 7697.9; joints[8] (8, joint) at 7691.6 | 0 drop at 467.6; 100 drop at 9480.8; joints[0] joint at 469.8 |
| stage5-cmy8-1200-p5 | rows | none | none | 131 drop at 12587.0 |
| stage5-cmy8-1200-p5 | cols | none | none | 0 drop at 417.7; 14 drop at 1671.9; 24 drop at 2492.9; 44 drop at 4224.5; 64 drop at 5952.9; 84 drop at 7698.9; joints[0] joint at 425.4 |
| stage5-cmy8-1200-p6 | rows | none | rows[29] (705, printer) at 3219.3 | none |
| stage5-cmy8-1200-p6 | cols | joints[0] (0, joint) -> 4 drop; joints[1] (1, joint) -> 14 drop; joints[2] (2, joint) -> 25 drop; joints[4] (4, joint) -> 45 drop; joints[6] (6, joint) -> 64 drop; joints[7] (7, joint) -> 75 drop; joints[9] (9, joint) -> 95 drop | none | 0 drop at 487.6; joints[0] joint at 486.8 |
| stage5-cmy8-1200-p7 | rows | none | none | none |
| stage5-cmy8-1200-p7 | cols | joints[0] (0, joint) -> 4 drop; joints[1] (1, joint) -> 15 drop; joints[4] (4, joint) -> 45 drop; joints[8] (8, joint) -> 85 drop; joints[9] (9, joint) -> 96 drop | none | 0 drop at 464.3; 16 drop at 1654.5; 49 drop at 4495.4; 51 drop at 4585.9; 107 drop at 9482.3; joints[0] joint at 463.0; joints[7] joint at 9479.9 |

## T3. The joints

dx = blind x minus lab x (px), median / MAD / min / max; found at place: pairs with |dx| at most half a lab cell. "vs ref": the blind joints paired with reference x (compare.py `lines.joints_vs_ref`, `--lab-joints-ref`), found / at place / missed / false and dx. Reference for stage5-cmy8-2400-p7: 1559.21, 3287.72, 5015.57, 6743.21, 8471.42, 10199.61, 11927.42, 13655.80, 15383.47, 17111.40, 18839.55 px, for each k the median of joints.lines[k].x_px over scratch/e049/runs/machine-1/stage5-cmy8-2400-p1-reinserted.lines.json, scratch/e049/runs/machine-1/stage5-cmy8-2400-p2-reinserted.lines.json, scratch/e049/runs/machine-1/stage5-cmy8-2400-p3-reinserted.lines.json, scratch/e049/runs/machine-1/stage5-cmy8-2400-p4-reinserted.lines.json, scratch/e049/runs/machine-1/stage5-cmy8-2400-p5-reinserted.lines.json, scratch/e049/runs/machine-1/stage5-cmy8-2400-p6-reinserted.lines.json.

| scan | lab | blind | found | found at place | missed | false | dx px | vs ref: found / at place / missed / false | dx vs ref px | lab x unpaired | blind x unpaired |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | 11 | 10 | 10 | 9 | 1 | 0 | 1.054 / 1.246 / -3.664 / 5.053 | 10 / 8 / 1 / 0 | 0.452 / 1.409 / -4.368 / 5.164 | 1558.9 | none |
| stage5-cmy8-2400-p2 | 11 | 10 | 10 | 10 | 1 | 0 | 0.830 / 0.474 / -0.331 / 2.007 | 10 / 10 / 1 / 0 | 0.790 / 0.641 / -0.203 / 1.887 | 11927.9 | none |
| stage5-cmy8-2400-p3 | 11 | 10 | 10 | 10 | 1 | 0 | 0.576 / 0.186 / 0.294 / 1.938 | 10 / 10 / 1 / 0 | 0.821 / 0.430 / 0.130 / 1.860 | 8471.6 | none |
| stage5-cmy8-2400-p4 | 11 | 11 | 11 | 11 | 0 | 0 | 1.088 / 0.597 / -0.559 / 2.960 | 11 / 11 / 0 / 0 | 1.129 / 0.199 / 0.175 / 3.481 | none | none |
| stage5-cmy8-2400-p5 | 11 | 11 | 11 | 11 | 0 | 0 | 0.415 / 0.499 / -1.117 / 2.200 | 11 / 11 / 0 / 0 | 0.873 / 0.569 / -1.443 / 2.567 | none | none |
| stage5-cmy8-2400-p6 | 11 | 10 | 10 | 6 | 1 | 0 | 1.173 / 2.146 / -1.492 / 18.669 | 10 / 6 / 1 / 0 | 1.271 / 2.003 / -1.409 / 18.426 | 1559.2 | none |
| stage5-cmy8-2400-p7 | 11 | 8 | 8 | 6 | 3 | 0 | -1.833 / 2.733 / -5.553 / 2.882 | 8 / 6 / 3 / 0 | 0.660 / 1.408 / -3.888 / 5.665 | 3289.1, 8473.4, 17113.9 | none |
| stage5-cmy8-1200-p1 | 11 | 5 | 5 | 3 | 6 | 0 | 0.513 / 0.609 / -2.787 / 2.847 | 5 / 3 / 6 / 0 | 0.436 / 0.756 / -2.790 / 2.897 | 779.7, 1643.7, 4235.6, 5963.5, 6827.6, 9419.5 | none |
| stage5-cmy8-1200-p2 | 11 | 11 | 11 | 11 | 0 | 0 | 0.789 / 0.237 / -0.885 / 1.736 | 11 / 11 / 0 / 0 | 0.811 / 0.206 / -0.792 / 1.720 | none | none |
| stage5-cmy8-1200-p3 | 11 | 24 | 7 | 3 | 4 | 17 | 2.025 / 2.087 / -0.724 / 16.666 | 7 / 3 / 4 / 17 | 2.104 / 2.190 / -0.405 / 16.896 | 779.3, 1643.9, 5099.7, 6827.5 | 435.4, 3838.0, 4022.7, 4035.8, 4051.9, 4071.9, 4085.8, 4105.4, 4116.5, 4161.0, 4175.8, 4212.2, 4271.8, 4360.8, 4379.9, 7697.3, 9474.7 |
| stage5-cmy8-1200-p4 | 11 | 9 | 8 | 7 | 3 | 1 | 0.552 / 0.763 / -0.321 / 3.832 | 8 / 7 / 3 / 1 | 0.529 / 0.735 / -0.749 / 3.881 | 4235.8, 5963.2, 7691.6 | 469.8 |
| stage5-cmy8-1200-p5 | 11 | 12 | 11 | 10 | 0 | 1 | 0.469 / 0.469 / -0.493 / 2.518 | 11 / 10 / 0 / 1 | 0.394 / 0.636 / -0.242 / 2.392 | none | 425.4 |
| stage5-cmy8-1200-p6 | 11 | 5 | 4 | 4 | 7 | 1 | 0.519 / 0.164 / 0.087 / 0.753 | 4 / 4 / 7 / 1 | 0.378 / 0.153 / -0.272 / 0.675 | 779.8, 1643.3, 2507.9, 4235.6, 5963.6, 6827.6, 8555.5 | 486.8 |
| stage5-cmy8-1200-p7 | 11 | 8 | 6 | 4 | 5 | 2 | 0.659 / 0.849 / -0.725 / 2.277 | 6 / 4 / 5 / 2 | 0.592 / 0.897 / -0.891 / 2.271 | 779.4, 1643.5, 4235.1, 7691.4, 8555.8 | 463.0, 9479.9 |

## T4. The emitted scan

From the repair's sidecar (`full_output_hw`, `inserted_rows_px`, `inserted_cols_px_printer`, `inserted_cols_px_joints`, `runtime_s`), the `.sha256` file, and the lab twin's sidecar (`full_output_hw`, `inserted_rows_px`, `inserted_cols_px` or printer + joints).

| scan | output h x w | mode / warp | rows px | printer cols px | joint px | lab twin h x w | lab rows / cols px | sha256 (.sha256) | = sidecar | repair runtime s |
|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | 28633 x 20855 | interp / v2 | 569 | 406 | 33 | 28629 x 20847 | 565 / 431 | 7024d200287d6c1d835522af9cacef007331040c289c8f41c40b53cb74f4ec99 | yes | 14.1 |
| stage5-cmy8-2400-p2 | 28629 x 20839 | interp / v2 | 565 | 389 | 34 | 28629 x 20847 | 565 / 431 | f27e008edbe370b1595d5a554aa90edac99849deefa44aae94c63d1dd4d484e3 | yes | 14.8 |
| stage5-cmy8-2400-p3 | 28629 x 20839 | interp / v2 | 565 | 390 | 33 | 28629 x 20846 | 565 / 430 | 3977a6321b44c5a0ae8837762a9988991dd8d9cdd60f98620140e5954f3c59c1 | yes | 14.8 |
| stage5-cmy8-2400-p4 | 28629 x 20848 | interp / v2 | 565 | 397 | 35 | 28629 x 20845 | 565 / 429 | 09179dce461dd466ae03ed5ab9426cd5371485dd8891a7200db11133fc5488a4 | yes | 14.5 |
| stage5-cmy8-2400-p5 | 28625 x 20852 | interp / v2 | 561 | 399 | 37 | 28629 x 20848 | 565 / 432 | 12f80dcbe6be2b8a4dda91eec5b3288b24bc4a220c03772afb3d17b1fb5217d7 | yes | 12.8 |
| stage5-cmy8-2400-p6 | 28621 x 20844 | interp / v2 | 557 | 397 | 31 | 28629 x 20846 | 565 / 430 | a975789efebdf32e783f0d4107c6922a604a0bf63186c152a1f092ecdbe42e28 | yes | 12.8 |
| stage5-cmy8-2400-p7 | 28629 x 20846 | interp / v2 | 565 | 405 | 25 | 28629 x 20853 | 565 / 437 | 65adf4be4f0d076467fae5d8a5d82ad4284c5eed1a5ecea197931f1c814d22f2 | yes | 16.0 |
| stage5-cmy8-1200-p1 | 14317 x 10430 | interp / v2 | 285 | 213 | 9 | 14315 x 10427 | 283 / 219 | ffffcf2445418c4323bd645b9afe851ae305e158249bb33051221cdca9667f10 | yes | 5.0 |
| stage5-cmy8-1200-p2 | 14316 x 10425 | interp / v2 | 284 | 196 | 21 | 14314 x 10425 | 282 / 217 | 5ba368779190163fc9145583c46602d754a0f4bbce895705bf8ddb45192ddd6b | yes | 5.2 |
| stage5-cmy8-1200-p3 | 14315 x 10494 | interp / v2 | 283 | 237 | 49 | 14315 x 10426 | 283 / 218 | e114d3f4557bbd5617e947b756a1aff21a06f1e593128d33c34dc7e7b0b1dc32 | yes | 5.1 |
| stage5-cmy8-1200-p4 | 14307 x 10426 | interp / v2 | 275 | 202 | 16 | 14315 x 10426 | 283 / 218 | 11f5a6bae4993c215b33f01d14aa4f058c24d3aadd51f731ad73b51acb796b85 | yes | 4.5 |
| stage5-cmy8-1200-p5 | 14317 x 10441 | interp / v2 | 285 | 209 | 24 | 14315 x 10426 | 283 / 218 | ca697e8473b922c5d59a84d18c9138e19d1cbe0449fa50dc5f1792063c6e58fd | yes | 4.8 |
| stage5-cmy8-1200-p6 | 14312 x 10431 | interp / v2 | 280 | 213 | 10 | 14315 x 10426 | 283 / 218 | 0f824e9b0e94d81c7c048e60d167e1d5413125ec1402e9c316ab709ad447d9e7 | yes | 4.8 |
| stage5-cmy8-1200-p7 | 14315 x 10438 | interp / v2 | 283 | 217 | 13 | 14315 x 10426 | 283 / 218 | f6b0db88e751c436c60c64945767da6b3b9d782ae73e3017f606205bf719fc71 | yes | 5.5 |

## T5. The pixel comparison

compare.json `pixels` (absent until compare.py is run with the TIFFs). Source map: output px whose source scan px is the same, off by 1 (y only, x only, both), by 2, by more, with % of px. Inserted: in both outputs, in the blind only, in the lab's only. Mean |diff| (px count): over px inserted in both, blind only, lab only, same source inserted in neither, same source inserted in both. Same source and inserted: output px with the same scan source that both repairs inserted, and that one repair only inserted. Insertion start offset: per paired line the median offset of the blind insertion start against the lab's (output px), median / MAD / min / max over the lines; the raw offset is the line's position error plus the difference of the px both sides inserted before it; the second column has that difference taken out.

| scan | sizes and sample | px | same source | off by 1 | off by 2; more | inserted | same source and inserted | mean abs diff | insertion start offset px (raw) | insertion start offset less the cumulative width difference px | consistency |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-2400-p1 | out h x w blind 28633 x 20855, lab 28629 x 20847; warps v2, v2; rows 448 (every 64 rows of the blind output), cols 0..20847 | 9339456 | 456755 (4.891 %) | 39459 (0.422 %): y 31781, x 7176, both 502 | 1283 (0.014 %); more 8841959 (94.673 %) | both 115901, blind only 233289, lab only 244507 | both 3927 (0.042 %); one only 54545 (0.584 %) | inserted_both 20.131 (115901); inserted_blind_only 17.823 (233289); inserted_lab_only 14.228 (244507); same_source_inserted_neither 0.000 (398283); same_source_and_inserted_both 4.815 (3927) | rows n 141: 1.375 / 0.296 / 0.031 / 5.580; cols n 109: 6.518 / 1.053 / 1.439 / 13.053 | rows n 141: 1.348 / 0.259 / 0.419 / 2.190; cols n 109: -0.473 / 0.198 / -3.664 / 5.053 | lab_tiff_vs_lab_copy px 9339456, differ 0, blind_tiff_vs_blind_copy px 9339456, differ 348845, blind_tiff_vs_blind_interp px 9339456, differ 0 |
| stage5-cmy8-2400-p2 | out h x w blind 28629 x 20839, lab 28629 x 20847; warps v2, v2; rows 448 (every 64 rows of the blind output), cols 0..20839 | 9335872 | 579428 (6.206 %) | 1086938 (11.643 %): y 264613, x 557421, both 264904 | 13291 (0.142 %); more 7656215 (82.009 %) | both 140262, blind only 220978, lab only 232240 | both 7147 (0.077 %); one only 62054 (0.665 %) | inserted_both 20.104 (140262); inserted_blind_only 14.929 (220978); inserted_lab_only 19.768 (232240); same_source_inserted_neither 0.000 (510227); same_source_and_inserted_both 9.971 (7147) | rows n 141: 1.174 / 0.348 / -0.187 / 1.877; cols n 107: -5.182 / 0.779 / -16.550 / 6.482 | rows n 141: 1.295 / 0.167 / 0.781 / 1.993; cols n 107: -1.054 / 0.171 / -11.550 / 11.482 | lab_tiff_vs_lab_copy px 9335872, differ 0, blind_tiff_vs_blind_copy px 9335872, differ 360900, blind_tiff_vs_blind_interp px 9335872, differ 0 |
| stage5-cmy8-2400-p3 | out h x w blind 28629 x 20839, lab 28629 x 20846; warps v2, v2; rows 448 (every 64 rows of the blind output), cols 0..20839 | 9335872 | 3385974 (36.268 %) | 477738 (5.117 %): y 425198, x 46720, both 5820 | 30743 (0.329 %); more 5441417 (58.285 %) | both 215351, blind only 150492, lab only 157942 | both 95816 (1.026 %); one only 43405 (0.465 %) | inserted_both 15.414 (215351); inserted_blind_only 12.687 (150492); inserted_lab_only 16.735 (157942); same_source_inserted_neither 0.000 (3246753); same_source_and_inserted_both 11.563 (95816) | rows n 141: -0.418 / 0.302 / -1.521 / 0.297; cols n 107: -2.028 / 2.787 / -15.401 / 3.067 | rows n 141: -0.262 / 0.236 / -1.033 / 0.297; cols n 107: 0.759 / 0.247 / -8.466 / 9.092 | lab_tiff_vs_lab_copy px 9335872, differ 0, blind_tiff_vs_blind_copy px 9335872, differ 365415, blind_tiff_vs_blind_interp px 9335872, differ 0 |
| stage5-cmy8-2400-p4 | out h x w blind 28629 x 20848, lab 28629 x 20845; warps v2, v2; rows 448 (every 64 rows of the blind output), cols 0..20845 | 9338560 | 2831431 (30.320 %) | 3350815 (35.881 %): y 519569, x 2393335, both 437911 | 992 (0.011 %); more 3155322 (33.788 %) | both 213778, blind only 160327, lab only 157994 | both 64875 (0.695 %); one only 70515 (0.755 %) | inserted_both 14.451 (213778); inserted_blind_only 8.541 (160327); inserted_lab_only 8.185 (157994); same_source_inserted_neither 0.000 (2696041); same_source_and_inserted_both 11.646 (64875) | rows n 141: 0.096 / 0.162 / -1.297 / 0.590; cols n 109: 0.490 / 2.967 / -8.440 / 13.701 | rows n 141: 0.142 / 0.127 / -0.716 / 0.590; cols n 109: 1.302 / 0.303 / -8.182 / 9.701 | lab_tiff_vs_lab_copy px 9338560, differ 0, blind_tiff_vs_blind_copy px 9338560, differ 373598, blind_tiff_vs_blind_interp px 9338560, differ 0 |
| stage5-cmy8-2400-p5 | out h x w blind 28625 x 20852, lab 28629 x 20848; warps v2, v2; rows 448 (every 64 rows of the blind output), cols 0..20848 | 9339904 | 633818 (6.786 %) | 47499 (0.509 %): y 15715, x 30593, both 1191 | 0 (0.000 %); more 8658587 (92.705 %) | both 105132, blind only 262869, lab only 269463 | both 8029 (0.086 %); one only 121287 (1.299 %) | inserted_both 19.630 (105132); inserted_blind_only 14.024 (262869); inserted_lab_only 18.678 (269463); same_source_inserted_neither 0.000 (504502); same_source_and_inserted_both 10.329 (8029) | rows n 140: -4.176 / 0.224 / -5.626 / 0.289; cols n 109: 1.564 / 0.453 / -7.090 / 5.594 | rows n 140: -0.156 / 0.188 / -0.907 / 0.659; cols n 109: 1.558 / 0.232 / -7.090 / 2.460 | lab_tiff_vs_lab_copy px 9339904, differ 0, blind_tiff_vs_blind_copy px 9339904, differ 367627, blind_tiff_vs_blind_interp px 9339904, differ 0 |
| stage5-cmy8-2400-p6 | out h x w blind 28621 x 20844, lab 28629 x 20846; warps v2, v2; rows 448 (every 64 rows of the blind output), cols 0..20844 | 9338112 | 2870828 (30.743 %) | 2388799 (25.581 %): y 147876, x 2130834, both 110089 | 1021460 (10.939 %); more 3057025 (32.737 %) | both 223294, blind only 154447, lab only 167408 | both 80319 (0.860 %); one only 55526 (0.595 %) | inserted_both 14.569 (223294); inserted_blind_only 14.349 (154447); inserted_lab_only 16.958 (167408); same_source_inserted_neither 0.000 (2734983); same_source_and_inserted_both 10.827 (80319) | rows n 139: -0.327 / 0.563 / -8.656 / 0.841; cols n 109: 1.061 / 0.815 / -7.204 / 22.669 | rows n 139: -0.056 / 0.283 / -1.013 / 0.841; cols n 109: 1.741 / 0.301 / -6.467 / 18.669 | lab_tiff_vs_lab_copy px 9338112, differ 0, blind_tiff_vs_blind_copy px 9338112, differ 377192, blind_tiff_vs_blind_interp px 9338112, differ 0 |
| stage5-cmy8-2400-p7 | out h x w blind 28629 x 20846, lab 28629 x 20853; warps v2, v1; rows 448 (every 64 rows of the blind output), cols 0..20846 | 9339008 | 1920150 (20.561 %) | 1156609 (12.385 %): y 350273, x 680721, both 125615 | 1373127 (14.703 %); more 4889122 (52.352 %) | both 214177, blind only 163536, lab only 190697 | both 50893 (0.545 %); one only 30459 (0.326 %) | inserted_both 15.865 (214177); inserted_blind_only 12.338 (163536); inserted_lab_only 17.704 (190697); same_source_inserted_neither 0.000 (1838798); same_source_and_inserted_both 11.819 (50893) | rows n 141: -0.361 / 0.313 / -1.821 / 0.858; cols n 109: -1.820 / 2.271 / -12.576 / 3.565 | rows n 141: -0.303 / 0.264 / -1.227 / 0.858; cols n 109: 1.452 / 0.144 / -8.406 / 2.913 | lab_tiff_vs_lab_copy px 9339008, differ 0, blind_tiff_vs_blind_copy px 9339008, differ 376997, blind_tiff_vs_blind_interp px 9339008, differ 0 |
| stage5-cmy8-1200-p1 | out h x w blind 14317 x 10430, lab 14315 x 10427; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10427 | 2335648 | 127463 (5.457 %) | 1384579 (59.280 %): y 24649, x 1142358, both 217572 | 646153 (27.665 %); more 177453 (7.598 %) | both 41224, blind only 52900, lab only 58161 | both 2513 (0.108 %); one only 8282 (0.355 %) | inserted_both 15.037 (41224); inserted_blind_only 8.566 (52900); inserted_lab_only 12.127 (58161); same_source_inserted_neither 0.000 (116668); same_source_and_inserted_both 6.380 (2513) | rows n 141: 0.495 / 0.175 / -3.075 / 2.641; cols n 109: 1.897 / 0.287 / -2.488 / 10.766 | rows n 141: 0.503 / 0.125 / -3.075 / 1.014; cols n 109: 0.841 / 0.134 / -3.488 / 9.766 | lab_tiff_vs_lab_copy px 2335648, differ 0, blind_tiff_vs_blind_copy px 2335648, differ 94003, blind_tiff_vs_blind_interp px 2335648, differ 0 |
| stage5-cmy8-1200-p2 | out h x w blind 14316 x 10425, lab 14314 x 10425; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10425 | 2335200 | 106532 (4.562 %) | 0 (0.000 %): y 0, x 0, both 0 | 2224675 (95.267 %); more 3993 (0.171 %) | both 17678, blind only 74376, lab only 75909 | both 948 (0.041 %); one only 35239 (1.509 %) | inserted_both 19.812 (17678); inserted_blind_only 13.622 (74376); inserted_lab_only 10.696 (75909); same_source_inserted_neither 0.000 (70345); same_source_and_inserted_both 8.368 (948) | rows n 141: 2.501 / 0.099 / 2.175 / 2.922; cols n 108: 1.057 / 0.226 / -37.175 / 5.152 | rows n 141: 0.501 / 0.099 / 0.175 / 0.922; cols n 108: 1.153 / 0.130 / -35.175 / 5.152 | lab_tiff_vs_lab_copy px 2335200, differ 0, blind_tiff_vs_blind_copy px 2335200, differ 91950, blind_tiff_vs_blind_interp px 2335200, differ 0 |
| stage5-cmy8-1200-p3 | out h x w blind 14315 x 10494, lab 14315 x 10426; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10426 | 2335424 | 75277 (3.223 %) | 591085 (25.310 %): y 20598, x 447869, both 122618 | 135987 (5.823 %); more 1533075 (65.644 %) | both 38151, blind only 71254, lab only 58657 | both 1650 (0.071 %); one only 2220 (0.095 %) | inserted_both 23.421 (38151); inserted_blind_only 28.751 (71254); inserted_lab_only 26.059 (58657); same_source_inserted_neither 0.000 (71407); same_source_and_inserted_both 2.157 (1650) | rows n 140: 0.254 / 0.225 / -1.194 / 2.495; cols n 108: 55.376 / 6.775 / 0.938 / 64.934 | rows n 140: 0.301 / 0.137 / -0.194 / 0.799; cols n 108: 0.573 / 0.143 / -6.737 / 2.560 | lab_tiff_vs_lab_copy px 2335424, differ 0, blind_tiff_vs_blind_copy px 2335424, differ 109329, blind_tiff_vs_blind_interp px 2335424, differ 0 |
| stage5-cmy8-1200-p4 | out h x w blind 14307 x 10426, lab 14315 x 10426; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10426 | 2335424 | 148978 (6.379 %) | 11554 (0.495 %): y 0, x 11554, both 0 | 729670 (31.244 %); more 1445222 (61.883 %) | both 15197, blind only 63616, lab only 72291 | both 705 (0.030 %); one only 12924 (0.553 %) | inserted_both 22.322 (15197); inserted_blind_only 24.434 (63616); inserted_lab_only 24.503 (72291); same_source_inserted_neither 0.000 (135349); same_source_and_inserted_both 4.627 (705) | rows n 137: -1.747 / 2.512 / -9.247 / 1.123; cols n 107: 2.756 / 1.135 / -2.188 / 8.746 | rows n 137: 0.465 / 0.156 / -3.460 / 1.123; cols n 107: 0.856 / 0.170 / -3.712 / 6.746 | lab_tiff_vs_lab_copy px 2335424, differ 0, blind_tiff_vs_blind_copy px 2335424, differ 78720, blind_tiff_vs_blind_interp px 2335424, differ 0 |
| stage5-cmy8-1200-p5 | out h x w blind 14317 x 10441, lab 14315 x 10426; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10426 | 2335424 | 69093 (2.958 %) | 13120 (0.562 %): y 13120, x 0, both 0 | 26697 (1.143 %); more 2226514 (95.337 %) | both 33109, blind only 67092, lab only 63711 | both 1140 (0.049 %); one only 670 (0.029 %) | inserted_both 29.301 (33109); inserted_blind_only 31.338 (67092); inserted_lab_only 30.006 (63711); same_source_inserted_neither 0.000 (67283); same_source_and_inserted_both 2.825 (1140) | rows n 141: 0.414 / 0.132 / -0.797 / 2.489; cols n 109: 11.048 / 2.937 / 0.987 / 17.518 | rows n 141: 0.407 / 0.093 / -0.011 / 0.783; cols n 109: 0.981 / 0.133 / -7.354 / 2.518 | lab_tiff_vs_lab_copy px 2335424, differ 0, blind_tiff_vs_blind_copy px 2335424, differ 100089, blind_tiff_vs_blind_interp px 2335424, differ 0 |
| stage5-cmy8-1200-p6 | out h x w blind 14312 x 10431, lab 14315 x 10426; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10426 | 2335424 | 25337 (1.085 %) | 1461 (0.063 %): y 1461, x 0, both 0 | 148232 (6.347 %); more 2160394 (92.505 %) | both 19890, blind only 65165, lab only 76962 | both 0 (0.000 %); one only 1132 (0.048 %) | inserted_both 27.003 (19890); inserted_blind_only 25.775 (65165); inserted_lab_only 23.927 (76962); same_source_inserted_neither 0.000 (24205); same_source_and_inserted_both - (0) | rows n 140: -1.589 / 0.217 / -5.341 / 0.964; cols n 109: 4.728 / 0.689 / 0.705 / 8.570 | rows n 140: 0.421 / 0.139 / -3.341 / 0.964; cols n 109: 0.728 / 0.689 / -3.295 / 4.570 | lab_tiff_vs_lab_copy px 2335424, differ 0, blind_tiff_vs_blind_copy px 2335424, differ 85019, blind_tiff_vs_blind_interp px 2335424, differ 0 |
| stage5-cmy8-1200-p7 | out h x w blind 14315 x 10438, lab 14315 x 10426; warps v2, v2; rows 224 (every 64 rows of the blind output), cols 0..10426 | 2335424 | 74531 (3.191 %) | 40634 (1.740 %): y 27317, x 9742, both 3575 | 8787 (0.376 %); more 2211472 (94.693 %) | both 40072, blind only 60192, lab only 55128 | both 370 (0.016 %); one only 718 (0.031 %) | inserted_both 29.384 (40072); inserted_blind_only 29.040 (60192); inserted_lab_only 27.337 (55128); same_source_inserted_neither 0.000 (73443); same_source_and_inserted_both 2.105 (370) | rows n 141: 0.196 / 0.254 / -1.137 / 0.993; cols n 109: 8.623 / 1.613 / 0.092 / 11.277 | rows n 141: 0.310 / 0.143 / -0.156 / 0.993; cols n 109: 0.919 / 0.155 / -3.908 / 2.277 | lab_tiff_vs_lab_copy px 2335424, differ 0, blind_tiff_vs_blind_copy px 2335424, differ 100162, blind_tiff_vs_blind_interp px 2335424, differ 0 |

## T6. What the blind method could not classify

From the lines json: `unclassified.AX` (position, loss px, bands, support, why) and `AX.other_lattice_frame_lines` (u px, step px, bands measured, support, why). Not repaired.

| scan | unclassified rows | unclassified cols | other lattice frame rows | other lattice frame cols |
|---|---|---|---|---|
| stage5-cmy8-2400-p1 | 25 | 0 | 0 | 12 |
| stage5-cmy8-2400-p2 | 24 | 0 | 0 | 7 |
| stage5-cmy8-2400-p3 | 19 | 0 | 0 | 3 |
| stage5-cmy8-2400-p4 | 15 | 0 | 0 | 10 |
| stage5-cmy8-2400-p5 | 27 | 0 | 2 | 10 |
| stage5-cmy8-2400-p6 | 23 | 0 | 0 | 2 |
| stage5-cmy8-2400-p7 | 28 | 1 | 0 | 8 |
| stage5-cmy8-1200-p1 | 29 | 2 | 2 | 9 |
| stage5-cmy8-1200-p2 | 26 | 0 | 1 | 6 |
| stage5-cmy8-1200-p3 | 31 | 7 | 2 | 25 |
| stage5-cmy8-1200-p4 | 31 | 3 | 4 | 9 |
| stage5-cmy8-1200-p5 | 22 | 1 | 2 | 20 |
| stage5-cmy8-1200-p6 | 33 | 4 | 2 | 9 |
| stage5-cmy8-1200-p7 | 35 | 3 | 2 | 10 |

## The step scorer (`score_steps.py`, 2026-11-21)

A second scorer of line lists beside `compare.py`, for the stepped fixtures and the receiver's
port of the detector (STEP-TERMS-PLAN section 8 and its F1 row); `compare.py` and its numbers
stay the record's. It scores a measured version-2 list against a truth list, lines only (no
pixels), and lifts compare.py's four limits:

- the cell is k-aware: the list's `pitch.AX.cell_px` (the fixtures) or
  `device_pitch_segments_px` (blind.py, the port), else k times `w_px_per_dot` with k from the
  list (`k_dots`, `steps_profile.k`) or `--truth-k` / `--measured-k`; without either it refuses,
  never 2 w (compare.py's cell is 2 w, 4 px on the k = 3 fixtures whose cell is 6 px);
- the pairing threshold is half the truth's cell (`--threshold cell`, the default), so an S-only
  list pairs its joints; compare.py's half printer spacing is `--threshold spacing`, under which
  an S-only list pairs nothing (the NaN threshold), as in compare.py;
- joints on both scan axes: the truth's `joints` and `row_joints`, the measured list's `joints`
  and `joints_rows`, scored with the lines of their axis (the class confusion) and apart (found,
  at place, missed, false, position error), compare.py reading the column joints only;
- confetti: a segment is scored inside its scrap (the truth's `scraps` table) and inside its own
  points, never extended past them; a measured line without a `scrap` key is cut into one piece
  per scrap it crosses, a line in no scrap is false, pairs stay within one scrap;
- signs per class over the pairs: right, wrong, unknown (a measured sign 0), no truth sign.

The output is a JSON and a markdown with compare.py's T2 columns (`lab` the truth, `blind` the
measured list), a joints table per axis, a signs table, and the cells and thresholds used.

    PYTHONPATH=src:. env/bin/python -m measure.e049_blind_steps.score_steps --measured M.lines.json --truth T.lines.json --out OUT.json --md OUT.md [--threshold cell|spacing] [--truth-k K] [--against-compare C.compare-lines.json]
    PYTHONPATH=src:. env/bin/python -m measure.e049_blind_steps.score_steps --self FIXTURE_DIR --out OUT.json
    PYTHONPATH=src:. env/bin/python -m pytest measure/e049_blind_steps/test_score_steps.py -n 0

Proofs (2026-11-21, outputs under `scratch/e049-score/` of the worktree it ran in):

- The twelve stepped fixtures' truth lists (`_h3_sims_steps.make_steps`, every list's sha256
  equal to `STEPS_SHA256`), each against itself, and the two confetti lists a second time with
  the measured side's scrap keys stripped: 14 of 14 perfect (every line and joint found, none
  missed or false, constant 0, every pair at place, every sign right). compare.py on the same
  lists: the two S-only fixtures pair 0 of their 6 and 4 column joints, their 7 and 6 row joints
  are not read, and the k = 3 lists are measured in a 4 px cell.
- The port's page-7 list (`scratch/e049-steps-port/stage5-cmy8-2400-p7.port.lines.json`)
  against the lab's v1 list (`lines-p7.json`, k = 2 by `--truth-k`, cell k w = 8.0166 /
  8.0215 px) under `--threshold spacing`: 54 of 54 fields equal to compare.py's own output
  (`port.p7.compare-lines.json`): rows 141 found, 141 at place, constant +0.650 px, per-line
  MAD 0.246; columns 109 found, 95 of 98 at place, constant +0.201, MAD 0.133; joints 8 of 11
  found, 5 at place, none false.
- The same two lists under the default half-cell threshold (4.008 / 4.011 px): rows unchanged;
  columns 102 found, 7 missed, 7 false (the three printer pairs 8.6 to 9.7 px off the constant,
  three of the eight joint | joint pairs and one of the three drop | joint pairs, whose match
  costs are 4.1 to 6.8 px against the lab's wandering joint lines, which step a cell between
  bands), 95 at place, constant +0.204, MAD 0.126; joints 5 of 11 found, 3 within a quarter
  cell, 3 false. The difference is by construction: the cell is the same on page 7 (k = 2), the
  threshold is not; compare.py's 91 px pairs a line a cell off, this scorer counts it missed
  and false.
