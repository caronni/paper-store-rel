# measure/e049_truth_lines: the lab's line finder with truth on the certified tile-planes only

A measurement on page 7 of experiment 049 (`experiments/049-stage5-cmy8-dropped-lines.md`), on the
owner's words of 2026-11-27: "Scoring before trusting: go for it." and, on reading yellow alone in
tile columns 10 to 12, "let's find out! yellow is very soft both in signal and in print quality,
but it's all we have! :-)". No decode, no receiver run, no analyzer; nothing of the record is
edited. Everything it writes goes to `scratch/e049-truth-lines/` (OUT),
never committed.

## The question

The printer drops a 600-dpi dot line now and then across the whole page (a dropped line: locked to
a cell row or column, the same for C, M and Y, since it comes from the print's rescaling); the
flatbed loses a few px at fixed scan columns (a joint). The lab's script found both on page 7 with
the page's whole ground truth (`stage5-cmy8-2400-p7-reinserted.lines.json`, the reference). After a
decode, the truth is known only where a tile-plane is certified. How well does the lab's way of
finding lines work with that truth only, on all planes and on one plane alone, and in particular
on yellow alone in tile columns 10 to 12 (cell columns 640..831), where only yellow is certified
in this snapshot? And what does "not enough truth" mean, in bands?

## Method

**The finder** is the lab's own: `experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines.py`
(version 1; its detect step made the reference list) and `reinsert_lines_v2.py` (version 2, which
separates the scanner's joints from the printer's lines), imported by path (`inputs.py`), never
copied or edited. Their sha256 are the ones `experiments/049-stage5-cmy8-dropped-lines/SHA256.txt`
records (T0).

What runs unchanged: v1's `detect` (the whole detect step from its tiles cache: the tile-to-band
arrays, `detect_axis` per axis with its Viterbi, linking, corrections and line fits, the flips, the
line table, LINES.json); the functions `detect_axis`, `viterbi_thin`, `running_median`, `fit_step`,
`fit_joint`, `lin_terms`, and, called by the wrapper's tile lock, `render`, `xcorr`, `peak_sub`,
`hann2`, `bbox`, `fit_affine`, `dens`, `read_crop`, `Img`, `gt_cells`; v2's `detect` from the same
tiles cache (it loads v1's caches as they are) and v2's `band_thins` (v1's per-band decoding, the
first lines of `detect_axis`, used for the band-level tables; its gap noise is checked equal to the
list's, `band_decoding.equals_list_gap_noise` in results.json). Not run as a function but carried
as text: the middle of v1's `detect_axis` (lines 509 to 605, the call of a line from its bands),
which `link.py` re-expresses for one line's window so that the k-band table can apply it to drawn
bands; it is checked against the finder's own lists (T8).

What is substituted (`finder.py`), three callees of v1's `detect`, set on the imported module for
the call and restored after:

- `page_lock` and `page_affine` return the reference list's own stored page pose
  (`page_affine_cells_to_px`, its `page_lock` record, `page_affine_rms_px`). **A stated stand-in**:
  the finder locks the page with a template at the field's centre and a page affine over 49
  regions, which needs truth everywhere; a run after a decode would start from the decode's placed
  windows instead. Here every variant starts from the same page pose, made with full truth, so the
  variants differ only in the truth they are given.
- `run_tiles` is the same pool (spawn, `imap`, chunksize 2, the job tuples `detect` builds) whose
  workers hold the variant's truth and call `lock_tile_known`.
- `lock_tile_known` is v1's `lock_tile` text with three places made NaN-aware, each identical to
  v1 where every plane is known: (1) the plane mean of the normalised correlation (v1's
  `ncc_stack` and the strip correlation) is taken over the planes that have truth, where v1 always
  divides by 3; (2) a 16 x 16-cell block is skipped when more than half its px have truth on no
  plane, where v1 skips it when more than half of the px of all three planes are NaN; (3) the tile
  score averages the planes with truth in the tile, where v1 counts an unknown plane as 0, and a
  strip's denominator takes each plane's own truth support, where v1 takes plane 0's for all.
  A tile whose own cells hold no truth returns v1's poor outcome (score 0, no strip) without the
  correlations.

**The harness check** (T2, T3). On seven tiles, v1's `lock_tile` and `lock_tile_known` on full
truth return the same arrays bit for bit; on yellow's truth alone v1's `lock_tile` as it stands
scores every tile about a third of what the NaN-aware one does (so under TILE_SCORE_MIN), never
refines the tile affine (every block skipped) and returns strip correlations of order 1e13 (a
denominator of zero support plus 1e-12): the claim that the finder's correlation tolerates NaN
holds for `ncc_stack`'s template mean and nothing more. V1asis runs v1's `lock_tile` as it stands
on V1's truth, page-wide, to show the consequence. V0 runs the harness on full truth and must
reproduce the reference list.

**The truth mask** (`truth.py`). A certificate fixes every printed cell of its tile and plane. The
certificates are read with the receiver's own reader (`holo.receiver.snapshot.read`); for every
one of them (all 3,540 tile-planes, not a sample) the tile's printed cells of its plane come from
the receiver's own function (`plugins/field_tiers.certified_template`, format
`1i300-cmy8-r0775x0850x0700-p120-v1@52x36`, page index 6) and are compared cell for cell with the
ground truth as the lab's `gt_cells` lays it out (T1). They are identical, which settles the
conventions: tile (ty, tx) is cell rows 64 ty .. 64 ty + 63 and columns 64 tx .. 64 tx + 63 of the
array, planes C, M, Y in the array's order, no flip. A variant's truth is then the ground truth
with every tile-plane outside its mask set to NaN.

**The variants**, one at a time (`run_all.sh`), 8 workers: V0 full truth, all planes; V1 truth on
the certified tile-planes only, all planes; V2c, V2m, V2y one plane alone, on its own certified
tiles; V3c, V3m, V3y one plane alone with that plane's full truth everywhere (to separate "one
plane" from "holes in the truth"); V1asis, V1's truth through v1's `lock_tile` as it stands. Each
variant's tiles cache (`OUT/variants/NAME/tiles.npz`: the per-band centres Py, Qy, oky, Px, Qx,
okx, the page affine and the tile table), v1's list (`lines.v1.json`), v2's list (`lines.v2.json`)
and its mask (`mask.npy`, [3, 52, 36] tile-planes) are kept.

**The score** (`score.py`, its module doc has every definition). The reference's lines at one index
are the printer lines (rows and columns); its wandering column lines are the joints as v1 marks
them. Per variant and axis, one to one: a variant line at the reference's index (at index), else
one cell off, else missed; a joint found; what remains of the variant's lines is false. A line is
matched by its index AND by its position (`position.py`): every measured point of a variant line is
put to the nearest reference line of its axis, printer line or joint, if it lies within 2 px (half
a 600-dpi dot) after the variant's own local offset (the median offset of its lines found at index
within 64 cells, since one plane alone places every line by its own amount, up to 2.3 px here);
its identity is the reference line that more than half of its measured points stand at. A
variant line whose identity is another reference line is not taken at an index; a joint is found
only by a line whose identity is that joint, since the joint of cell columns 741 to 746 stands
about 4 px (half a cell) from the printer line 744 and v1 may give either index; a false line is
said to be a duplicate (its identity a reference line already matched) or at no reference line.
Each joint's coverage is also given: of the reference joint's measured points, those with a point
of some variant line at the joint. A line at index is split by its bands, the finder's own
index_by_band: every band at the index, or some bands at another index, one cell off there (the
finder then reports the line wandering, or not where those bands' fits were rejected); "at index"
means the line's most common index, not every band's. The path of a line at index: pass 1 if at
least half of the axis's bands with data have a thinned cell at its index, else pass 2. The pixel
offset of a line found at its index: the variant's polyline minus the reference's, both through
v1's `Lines.evaluate`, at the reference's own points within the variant's range. The finder's own
noise numbers (gap noise, the median fit rms) as its list reports them. Version 2's printer lines
are scored the same way; its joints against V0's version-2 joints, matched within 8 px of scan x.
The first scoring of 2026-11-27 took a joint as found by any line whose index range met the
joint's, without position; that rule's count stands beside the new one in T4 and T6 ("earlier
rule").

**Band level.** A band is one tile wide along the line (36 bands for the rows, 52 for the columns).
A band's own thinned cells are v1's per-band decoding on the variant's per-band data. A band has
data at a cell q when the centres of q - 1, q and q + 1 are usable there. One band: for a printer
line and a band with data, at index, one off, not found; a false line is a thinned cell at a cell
with data 2 or more from every printer line and outside every joint's range widened by 1, per
cell examined.

**k bands** (`kbands.py`, `link.py`). For k = 1, 2, 3, 5, 8, 12, 200 draws a line and k of k bands
among the line's bands with data, from one numpy generator a variant and axis
(`default_rng(SeedSequence([seed, crc32(variant name), axis]))`, seed in results.json), each draw
judged by two calls. The VOTE is a stand-in: at least half of the k drawn bands have a thinned cell
at the index (1 of 1, 1 of 2, 2 of 3, 3 of 5, 4 of 8, 6 of 12). It is the rule of v1's pass 1 with
the k bands as its denominator, where v1 divides by the axis's bands with data (26 of 52 on the
columns), and without keep_min; it is what a finder with a per-line denominator would call, not
what v1 calls. The FINDER is v1's own call: its pass 1 with the variant axis's own denominator,
its pass 2 (bands linked one to the next within 2 cells and 3 bands, pieces merged within 3
cells), the absorption of short pieces beside a line at one index, keep_min (a track is kept from
8 bands, at whatever index each band was linked), the one-band correction, the fill and the
track's most common index. That code runs inline inside v1's `detect_axis`, so `link.py` carries
its text statement for statement on the drawn bands' thinned cells within the line's index +- 6,
with two stated differences: the window, and the index taken over every band of the track where
v1 takes the bands whose fit succeeded. On each variant's own per-band data it reproduces the
finder's list line for line (T8's head). Both calls give: right (the index called), wrong (a
neighbour called and not the index), none, double (the index and a neighbour both called, two
lines where one stands); and, for the cells examined for false lines, the rate of a false call
from k bands. The printer lines within 2 cells of a joint are left out of this table (the joint is
a second, true line in the same window).

## The tables

Every cell below is written by `tables.py` from `OUT/results.json` (`score.py`), which reads
`OUT/check.json` (`run.py check`) and the variants' files.

<!-- tables: begin (written by tables.py from results.json) -->

### T0. The inputs and the runs

| input | path | bytes | sha256 |
|---|---|---|---|
| scan | `scratch/typed-11-11/stage5-cmy8-2400-p7.tiff` | 1718864112 | `4c0d2a128a15bc38f3073e72766549aa1c6280ed5e123d68dde105a9b0ac36dc` |
| reference | `scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.lines.json` | 1550190 | `3202e9a0463ce17b63ff959a5ab39477e8b50d64357283c6695341bd82ff4ea7` |
| ground_truth | `bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy` | 11501696 | `d7f841b05c37b96963556cc2ca9713121b6995df1fbc12c3d46f1073b791f4de` |
| snapshot | `scratch/e049-sawtooth/machine-5-run-p7-2400-lab.48677/facts-30min.npz` | 49860244 | `b349794322d554cba0a6f3f516631860ed42a32f38a37b3d5bcf8dd335f9f88a` |
| finder_v1 | `experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines.py` | 59066 | `699fd3fc7e2d4ab7db90be08a63a3548d21b00c48e1bb745929ed0123fceb482` |
| finder_v2 | `experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines_v2.py` | 100026 | `b6644785259a49acdb6d80e2b4714760e5bb323698925aa3f52803fbb6111b92` |

Python 3.15.2, numpy 2.5.4, arm64. Per variant (v1 detect: the tile pass and both axes; v2 detect: from the same tiles cache, one process):

| variant | planes | where | tile_planes with truth (C, M, Y) | lock_tile | workers | v1 detect s | v2 detect s |
|---|---|---|---|---|---|---|---|
| V0 | CMY | full | 5616 (1872, 1872, 1872) | known | 8 | 182.5 | 22.4 |
| V1 | CMY | certified | 3540 (1421, 675, 1444) | known | 8 | 151.3 | 38.7 |
| V2c | C | certified | 1421 (1421, 0, 0) | known | 8 | 96.7 | 41.7 |
| V2m | M | certified | 675 (0, 675, 0) | known | 8 | 40.7 | 11.9 |
| V2y | Y | certified | 1444 (0, 0, 1444) | known | 8 | 127.0 | 85.5 |
| V3c | C | full | 1872 (1872, 0, 0) | known | 8 | 150.4 | 87.4 |
| V3m | M | full | 1872 (0, 1872, 0) | known | 8 | 145.3 | 77.7 |
| V3y | Y | full | 1872 (0, 0, 1872) | known | 8 | 187.6 | 139.4 |
| V1asis | CMY | certified | 3540 (1421, 675, 1444) | v1 | 8 | 156.8 | 18.0 |

### T1. The certificates against the ground truth

Every certificate of the snapshot (3540 tile-planes), its printed cells from `holo.receiver.plugins.field_tiers.certified_template` (certificates read with `holo.receiver.snapshot.read`), against the ground truth at ground truth [plane C,M,Y, cell row, cell column] (lab gt_cells); tile (ty, tx) = rows ty*64..ty*64+63, columns tx*64..tx*64+63; no flip. Controls: the same cells against the other two planes of the tile, and against the tile turned 180 degrees (the fewest differing cells over all certificates).

| plane | tile-planes | identical | cells | cells differing | control: fewest differing, other plane | control: fewest differing, turned |
|---|---|---|---|---|---|---|
| C | 1421 | 1421 | 5820416 | 0 | 1915 | 1908 |
| M | 675 | 675 | 2764800 | 0 | 1915 | 1890 |
| Y | 1444 | 1444 | 5914624 | 0 | 1929 | 1890 |

Certified tile-planes per tile column 10, 11, 12 (of 52 tiles a column): column 10: C 2, M 0, Y 27; column 11: C 0, M 0, Y 28; column 12: C 0, M 0, Y 29. Tiles with no certified plane: 223 of 1872; by number of certified planes: 0: 223, 1: 401, 2: 605, 3: 643.

### T2. The harness: v1.lock_tile and lock_tile_known on the same tiles

Full truth: every returned array identical on all 7 tiles: yes. Yellow alone (V3y's truth), v1.lock_tile as it stands against lock_tile_known (TILE_SCORE_MIN 0.3, STRIP_NCC_MIN 0.12):

| tile r0, c0 | score, full truth | score Y: v1 | score Y: known | block rms px Y: v1 | block rms px Y: known | strip ncc median Y: v1 | strip ncc median Y: known |
|---|---|---|---|---|---|---|---|
| 0, 0 | 0.6219 | 0.1827 | 0.5672 | - | 0.827 | 5.49e+13 | 0.5996 |
| 640, 640 | 0.5478 | 0.1821 | 0.5471 | - | 0.865 | 5.1e+13 | 0.5794 |
| 1600, 704 | 0.5128 | 0.1762 | 0.5423 | - | 0.842 | 5.2e+13 | 0.569 |
| 2560, 1920 | 0.5715 | 0.1936 | 0.5848 | - | 0.773 | 5.67e+13 | 0.6079 |
| 3264, 2240 | 0.5225 | 0.1587 | 0.4761 | - | 0.878 | 4.6e+13 | 0.5114 |
| 640, 1280 | 0.6262 | 0.1866 | 0.5605 | - | 0.810 | 5.34e+13 | 0.5832 |
| 2048, 768 | 0.5297 | 0.1879 | 0.5703 | - | 0.946 | 5.34e+13 | 0.5901 |

### T3. V0 against the reference list

| axis | block identical | lines identical | lines (reference) | lines (V0) | keys differing |
|---|---|---|---|---|---|
| rows | yes | 141 | 141 | 141 | none |
| cols | yes | 109 | 109 | 109 | none |

Tile table identical: yes; poor tiles identical: yes; page affine identical: yes.

### T4. The score of v1 over the variants

Reference: rows 141 printer lines; columns 98 printer lines and 11 joints (v1's wandering lines). At index: a variant line at the reference line's index, split by its bands (the finder's index_by_band): every band at the index, or some bands at another index (one cell off there). A variant line is matched by index and by position: its identity is the reference line that more than half of its measured points stand at, within 2.0 px after the variant's local offset (score.py, position.py); a line whose identity is another reference line is not taken at an index, and a joint is found only by a line whose identity is the joint ("earlier rule": by index range alone). False: duplicate (its identity a reference line already matched) / at no reference line. Pass 2: lines at index that fewer than half of the axis's bands with data see at their index, so the finder linked them in its pass 2. Offsets: the variant's line minus the reference's at the reference's points, lines at index only, px (median, sd, p5..p95). Noise: the finder's own.

| variant | axis | tile-planes with truth | poor tiles | bands with data (finder) | cells with data | at index | of them: all bands at it / some bands elsewhere (bands) | one off | missed | false (duplicate / at no reference line) | joints found (earlier rule) | at index through pass 2 | offset median px | offset sd px | offset p5..p95 px | gap noise px | fit rms px |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | rows | 5616 | 3 | 36/36 | 99.8 % | 141 | 141 / 0 (0) | 0 | 0 | 0 (0 / 0) | - | 0 | 0.000 | 0.000 | 0.000..0.000 | 0.585 | 0.394 |
| V0 | cols | 5616 | 3 | 52/52 | 99.8 % | 98 | 98 / 0 (0) | 0 | 0 | 0 (0 / 0) | 11/11 (11) | 0 | 0.000 | 0.000 | 0.000..0.000 | 0.681 | 0.395 |
| V1 | rows | 3540 | 231 | 35/36 | 87.5 % | 141 | 141 / 0 (0) | 0 | 0 | 0 (0 / 0) | - | 0 | -0.048 | 0.485 | -1.079..0.481 | 0.643 | 0.421 |
| V1 | cols | 3540 | 231 | 52/52 | 87.4 % | 98 | 95 / 3 (12) | 0 | 0 | 0 (0 / 0) | 11/11 (11) | 9 | 0.206 | 0.886 | -0.621..2.066 | 0.719 | 0.427 |
| V2c | rows | 1421 | 451 | 30/36 | 75.7 % | 141 | 138 / 3 (7) | 0 | 0 | 0 (0 / 0) | - | 0 | -1.001 | 0.735 | -2.050..0.112 | 0.762 | 0.471 |
| V2c | cols | 1421 | 451 | 52/52 | 75.6 % | 87 | 84 / 3 (14) | 0 | 11 | 1 (0 / 1) | 10/11 (10) | 12 | 1.455 | 1.023 | 0.098..2.961 | 0.814 | 0.453 |
| V2m | rows | 675 | 1197 | 13/36 | 35.8 % | 103 | 103 / 0 (0) | 0 | 38 | 0 (0 / 0) | - | 0 | 0.574 | 0.556 | -0.354..1.465 | 0.764 | 0.471 |
| V2m | cols | 675 | 1197 | 6/52 | 35.7 % | 59 | 59 / 0 (0) | 0 | 39 | 2 (0 / 2) | 3/11 (4) | 0 | -0.882 | 1.750 | -5.043..0.022 | 0.818 | 0.458 |
| V2y | rows | 1444 | 428 | 31/36 | 76.9 % | 141 | 129 / 12 (53) | 0 | 0 | 0 (0 / 0) | - | 12 | 0.019 | 1.008 | -0.862..0.862 | 0.907 | 0.566 |
| V2y | cols | 1444 | 428 | 52/52 | 76.8 % | 92 | 80 / 12 (57) | 0 | 6 | 3 (1 / 2) | 8/11 (9) | 28 | -0.472 | 2.101 | -4.560..0.746 | 0.995 | 0.585 |
| V3c | rows | 1872 | 1 | 36/36 | 99.9 % | 141 | 139 / 2 (4) | 0 | 0 | 0 (0 / 0) | - | 0 | -0.995 | 0.771 | -2.244..0.108 | 0.778 | 0.480 |
| V3c | cols | 1872 | 1 | 52/52 | 99.8 % | 98 | 97 / 1 (1) | 0 | 0 | 7 (0 / 7) | 11/11 (11) | 0 | 1.555 | 1.046 | 0.186..3.300 | 0.853 | 0.477 |
| V3m | rows | 1872 | 3 | 36/36 | 99.8 % | 141 | 141 / 0 (0) | 0 | 0 | 0 (0 / 0) | - | 0 | 0.984 | 0.595 | 0.189..2.114 | 0.801 | 0.493 |
| V3m | cols | 1872 | 3 | 52/52 | 99.8 % | 98 | 97 / 1 (2) | 0 | 0 | 1 (0 / 1) | 11/11 (11) | 0 | -1.064 | 0.732 | -2.366..-0.086 | 0.843 | 0.470 |
| V3y | rows | 1872 | 3 | 36/36 | 99.7 % | 141 | 133 / 8 (18) | 0 | 0 | 1 (0 / 1) | - | 1 | 0.024 | 0.677 | -0.806..0.844 | 0.925 | 0.580 |
| V3y | cols | 1872 | 3 | 52/52 | 99.7 % | 98 | 87 / 11 (71) | 0 | 0 | 8 (0 / 8) | 9/11 (11) | 10 | -0.519 | 1.515 | -2.895..0.687 | 1.036 | 0.605 |
| V1asis | rows | 3540 | 626 | 25/36 | 66.3 % | 141 | 140 / 1 (2) | 0 | 0 | 0 (0 / 0) | - | 0 | -0.219 | 0.477 | -1.162..0.028 | 0.587 | 0.394 |
| V1asis | cols | 3540 | 626 | 48/52 | 66.2 % | 87 | 85 / 2 (12) | 0 | 11 | 0 (0 / 0) | 9/11 (9) | 19 | 0.041 | 1.445 | -1.830..1.291 | 0.669 | 0.400 |

The lines behind the counts:

- V2c cols: missed [650, 674, 697, 721, 744, 768, 791, 815, 838, 862, 885]; one off [reference, found] []; joints missed [743]; false [index, range, wandering, bands, kind, identity] [[1189, [1186, 1189], True, 10, 'none', None]]
- V2m rows: missed [23, 46, 776, 799, 823, 870, 893, 970, 994, 1017, 1228, 1252, 1275, 1299, 1322, 1346, 1364, 1388, 1411, 1435, 1458, 1604, 1628, 1651, 1675, 1792, 1816, 1839, 1862, 1886, 1909, 2117, 2141, 2164, 2188, 2211, 2235, 3318]; one off [reference, found] []; joints missed []; false [index, range, wandering, bands, kind, identity] []
- V2m cols: missed [16, 40, 63, 650, 674, 697, 721, 744, 768, 791, 815, 838, 862, 885, 909, 956, 979, 1003, 1026, 1049, 1073, 1096, 1120, 1143, 1801, 1824, 1848, 1871, 1895, 1918, 1942, 1965, 1989, 2012, 2036, 2059, 2247, 2271, 2294]; one off [reference, found] []; joints missed [80, 743, 964, 1405, 1625, 1846, 2067, 2288]; false [index, range, wandering, bands, kind, identity] [[80, [80, 80], False, 10, 'none', None], [81, [81, 84], True, 10, 'none', None]]
- V2y cols: missed [2177, 2200, 2224, 2247, 2271, 2294]; one off [reference, found] []; joints missed [743, 1405, 2288]; false [index, range, wandering, bands, kind, identity] [[203, [203, 205], True, 15, 'none', None], [744, [743, 744], True, 9, 'duplicate', 'line 744'], [2107, [2105, 2107], True, 9, 'none', None]]
- V3c cols: missed []; one off [reference, found] []; joints missed []; false [index, range, wandering, bands, kind, identity] [[769, [767, 771], True, 11, 'none', None], [790, [790, 792], True, 16, 'none', None], [814, [814, 816], True, 14, 'none', None], [839, [837, 839], True, 16, 'none', None], [861, [861, 863], True, 20, 'none', None], [884, [884, 886], True, 12, 'none', None], [1189, [1186, 1189], True, 10, 'none', None]]
- V3m cols: missed []; one off [reference, found] []; joints missed []; false [index, range, wandering, bands, kind, identity] [[1471, [1470, 1473], True, 8, 'none', None]]
- V3y rows: missed []; one off [reference, found] []; joints missed []; false [index, range, wandering, bands, kind, identity] [[2004, [2004, 2005], True, 8, 'none', None]]
- V3y cols: missed []; one off [reference, found] []; joints missed [1405, 1846]; false [index, range, wandering, bands, kind, identity] [[41, [39, 41], True, 8, 'none', None], [203, [203, 205], True, 15, 'none', None], [1072, [1070, 1072], True, 8, 'none', None], [1356, [1354, 1356], True, 8, 'none', None], [1403, [1403, 1405], True, 15, 'none', None], [1847, [1845, 1849], True, 19, 'none', None], [2105, [2105, 2105], False, 8, 'none', None], [2225, [2223, 2227], True, 15, 'none', None]]
- V1asis cols: missed [650, 674, 697, 721, 744, 768, 791, 815, 838, 862, 885]; one off [reference, found] []; joints missed [743, 2288]; false [index, range, wandering, bands, kind, identity] []


The lines at index with bands at another index (index: band:index of each such band, f where the band was filled from its neighbours; (w) where v1 reports the line wandering):

- V1 cols: 721 (w): 35:720, 36:720f, 37:720; 744 (w): 44:743, 45:743, 46:743, 47:743, 48:743; 815 (w): 1:816, 45:814, 46:816, 47:816
- V2c rows: 947 (w): 32:946, 33:946, 34:946; 1816 (w): 2:1815, 3:1815; 2321 (w): 1:2320, 2:2320
- V2c cols: 1895 (w): 17:1896, 18:1896f, 19:1896f, 20:1896f, 21:1896; 1942 (w): 4:1941, 5:1941f, 6:1941f, 7:1941f, 8:1941f, 9:1941, 10:1941; 2294 (w): 18:2295, 19:2295
- V2y rows: 46 (w): 1:45, 2:45f, 3:45, 4:47; 729 (w): 31:730, 32:730f, 33:730; 1228 (w): 25:1229, 26:1227; 1411 (w): 30:1412, 31:1412, 32:1412; 1675 (w): 22:1676, 23:1676; 1745 (w): 31:1746, 32:1746; 1886 (w): 1:1887, 2:1885, 7:1885, 8:1885, 9:1885, 10:1885f, 11:1885f, 12:1885f, 13:1885, 14:1885; 1933 (w): 28:1934, 29:1932, 30:1932, 31:1932, 32:1934; 2003 (w): 0:2004, 1:2004, 2:2004, 17:2004, 18:2004, 26:2004, 27:2005; 2070 (w): 3:2069, 4:2071, 5:2069; 2321 (w): 6:2322, 8:2320, 9:2320, 10:2320f, 11:2320f, 12:2320, 13:2320f, 14:2320, 31:2322, 32:2320; 2614 (w): 2:2615, 3:2613
- V2y cols: 16 (w): 36:15, 37:17, 38:17f, 39:17f, 40:17f, 41:17, 42:17, 43:17f, 44:17, 47:17, 49:15; 63 (w): 7:62, 8:64; 697 (w): 35:698, 36:698f, 37:698f, 38:698; 744 (w): 44:743, 45:743, 46:743, 47:743; 815 (w): 1:816, 46:816, 47:816; 909 (w): 16:908, 17:910; 932 (w): 0:931, 1:933; 1026 (w): 3:1025, 4:1027, 32:1023, 45:1025, 46:1025, 47:1025; 1355 (w): 0:1356, 2:1354, 3:1354, 39:1356, 40:1354, 44:1356, 45:1356; 1402 (w): 9:1403, 10:1403; 1942 (w): 3:1941, 4:1941, 12:1941, 17:1943, 26:1943, 27:1941, 28:1941, 29:1943, 30:1941, 31:1943; 1965 (w): 21:1966, 22:1964, 26:1964, 27:1964
- V3c rows: 870 (w): 0:869, 1:871; 3248 (w): 34:3249, 35:3247
- V3c cols: 838 (w): 1:835
- V3m cols: 63 (w): 0:64, 1:62
- V3y rows: 846 (w): 34:847, 35:845; 1299 (w): 34:1298, 35:1300; 1628 (w): 34:1627, 35:1627; 2003 (w): 34:2002, 35:2002; 2164 (w): 34:2163, 35:2165; 2321 (w): 6:2322, 8:2320, 9:2320, 31:2322, 32:2320; 2415 (w): 35:2413; 3201 (w): 34:3200, 35:3200
- V3y cols: 650 (w): 0:651, 1:651f, 2:651; 1049 (w): 0:1048, 1:1050, 12:1048, 13:1048f, 14:1048, 16:1047, 29:1048, 30:1046; 1120 (w): 17:1119, 18:1121, 19:1119; 1261 (w): 10:1262, 11:1262, 20:1262, 21:1260; 1308 (w): 48:1309, 49:1309f, 50:1309; 1355 (w): 2:1354, 3:1354; 1519 (w): 1:1520, 2:1520, 3:1520, 4:1520, 16:1518, 19:1520, 28:1520, 29:1518; 1613 (w): 23:1614, 24:1612; 1942 (w): 3:1941, 4:1941, 5:1941f, 6:1941, 7:1943, 26:1943, 27:1941, 28:1941, 29:1943, 30:1941, 31:1943; 2177 (w): 0:2176, 3:2178, 4:2176, 11:2178, 13:2176, 14:2178, 15:2178, 20:2178, 21:2176, 22:2176, 23:2176, 24:2176; 2200 (w): 24:2199, 25:2199f, 26:2199, 27:2199, 28:2199, 31:2202, 32:2201, 33:2199, 34:2199f, 35:2199f, 36:2199, 37:2199f, 38:2199f, 39:2199f, 40:2199
- V1asis rows: 1482 (w): 31:1483, 32:1481
- V1asis cols: 1003 (w): 14:1004, 16:1002; 1942 (w): 3:1941, 4:1941, 5:1941f, 6:1941f, 7:1941f, 8:1941f, 9:1941, 10:1941, 28:1943, 29:1943


The lines at index that came through pass 2 (index (bands with a thinned cell at it)):

- V1 cols (pass-1 threshold 26.0 bands): 63 (24), 650 (21), 674 (20), 697 (20), 721 (21), 744 (24), 768 (22), 791 (22), 815 (22)
- V2c cols (pass-1 threshold 26.0 bands): 16 (23), 40 (25), 63 (25), 909 (14), 932 (15), 956 (18), 1871 (23), 1895 (19), 1918 (25), 1942 (19), 1965 (21), 2294 (25)
- V2y rows (pass-1 threshold 15.5 bands): 46 (15), 1228 (13), 1346 (14), 1411 (13), 1675 (15), 1698 (13), 1745 (14), 1886 (14), 1933 (15), 2003 (13), 2070 (15), 2321 (13)
- V2y cols (pass-1 threshold 26.0 bands): 16 (16), 40 (18), 63 (16), 650 (19), 674 (17), 697 (17), 721 (16), 744 (24), 768 (21), 791 (21), 815 (18), 909 (24), 979 (22), 1003 (18), 1026 (9), 1049 (10), 1073 (10), 1284 (17), 1308 (18), 1331 (21), 1355 (17), 1378 (22), 1402 (19), 1918 (25), 1942 (20), 1965 (22), 2130 (15), 2153 (14)
- V3y rows (pass-1 threshold 18.0 bands): 2321 (16)
- V3y cols (pass-1 threshold 26.0 bands): 1049 (23), 1120 (25), 1261 (25), 1308 (25), 1519 (25), 1613 (25), 1942 (23), 2177 (24), 2200 (19), 2294 (22)
- V1asis cols (pass-1 threshold 24.0 bands): 16 (22), 40 (21), 63 (20), 909 (16), 932 (17), 956 (18), 1003 (22), 1026 (14), 1049 (12), 1073 (12), 1895 (23), 1918 (23), 1942 (18), 2177 (15), 2200 (17), 2224 (17), 2247 (8), 2271 (8), 2294 (8)


The joints one by one: found by position or not, and the reference joint's measured points with a variant point at the joint within 250 px in u, whichever variant line it is part of:

| variant | joint 80 | joint 301 | joint 522 | joint 743 | joint 964 | joint 1184 | joint 1405 | joint 1625 | joint 1846 | joint 2067 | joint 2288 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | found 46/46 | found 50/50 | found 44/44 | found 48/48 | found 46/46 | found 35/35 | found 41/41 | found 48/48 | found 46/46 | found 47/47 | found 50/50 |
| V1 | found 37/46 | found 44/50 | found 44/44 | found 12/48 | found 31/46 | found 29/35 | found 30/41 | found 38/48 | found 28/46 | found 30/47 | found 23/50 |
| V2c | found 25/46 | found 48/50 | found 41/44 | - 0/48 | found 25/46 | found 10/35 | found 25/41 | found 37/48 | found 18/46 | found 18/47 | found 19/50 |
| V2m | - 7/46 | found 28/50 | found 21/44 | - 0/48 | - 0/46 | found 12/35 | - 0/41 | - 0/48 | - 0/46 | - 0/47 | - 0/50 |
| V2y | found 33/46 | found 33/50 | found 37/44 | - 7/48 | found 27/46 | found 23/35 | - 0/41 | found 26/48 | found 10/46 | found 30/47 | - 0/50 |
| V3c | found 20/46 | found 47/50 | found 41/44 | found 23/48 | found 28/46 | found 10/35 | found 34/41 | found 33/48 | found 25/46 | found 24/47 | found 32/50 |
| V3m | found 36/46 | found 41/50 | found 38/44 | found 32/48 | found 29/46 | found 22/35 | found 32/41 | found 28/48 | found 27/46 | found 39/47 | found 46/50 |
| V3y | found 31/46 | found 30/50 | found 33/44 | found 25/48 | found 29/46 | found 22/35 | - 12/41 | found 25/48 | - 9/46 | found 32/47 | found 30/50 |
| V1asis | found 35/46 | found 47/50 | found 44/44 | - 0/48 | found 25/46 | found 32/35 | found 26/41 | found 41/48 | found 23/46 | found 30/47 | - 0/50 |

Every missed line, its own bands: with data, a thinned cell at the index, one off; and the finder's pass-1 threshold (half of the AXIS's bands with data; a line below it is left to pass 2, which keeps a track of at least 8 bands):

| variant | axis | index | bands with data | at index | one off | pass-1 threshold, bands |
|---|---|---|---|---|---|---|
| V2c | cols | 650 | 2 | 2 | 0 | 26.0 |
| V2c | cols | 674 | 2 | 2 | 0 | 26.0 |
| V2c | cols | 697 | 2 | 2 | 0 | 26.0 |
| V2c | cols | 721 | 0 | 0 | 0 | 26.0 |
| V2c | cols | 744 | 0 | 0 | 0 | 26.0 |
| V2c | cols | 768 | 0 | 0 | 0 | 26.0 |
| V2c | cols | 791 | 0 | 0 | 0 | 26.0 |
| V2c | cols | 815 | 0 | 0 | 0 | 26.0 |
| V2c | cols | 838 | 1 | 1 | 0 | 26.0 |
| V2c | cols | 862 | 1 | 1 | 0 | 26.0 |
| V2c | cols | 885 | 1 | 1 | 0 | 26.0 |
| V2m | rows | 23 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 46 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 776 | 6 | 4 | 2 | 6.5 |
| V2m | rows | 799 | 6 | 6 | 0 | 6.5 |
| V2m | rows | 823 | 6 | 5 | 1 | 6.5 |
| V2m | rows | 870 | 8 | 7 | 1 | 6.5 |
| V2m | rows | 893 | 8 | 7 | 1 | 6.5 |
| V2m | rows | 970 | 3 | 3 | 0 | 6.5 |
| V2m | rows | 994 | 3 | 3 | 0 | 6.5 |
| V2m | rows | 1017 | 3 | 3 | 0 | 6.5 |
| V2m | rows | 1228 | 7 | 5 | 0 | 6.5 |
| V2m | rows | 1252 | 7 | 7 | 0 | 6.5 |
| V2m | rows | 1275 | 7 | 5 | 1 | 6.5 |
| V2m | rows | 1299 | 8 | 7 | 1 | 6.5 |
| V2m | rows | 1322 | 8 | 7 | 1 | 6.5 |
| V2m | rows | 1346 | 6 | 5 | 1 | 6.5 |
| V2m | rows | 1364 | 6 | 4 | 2 | 6.5 |
| V2m | rows | 1388 | 6 | 5 | 1 | 6.5 |
| V2m | rows | 1411 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 1435 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 1458 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 1604 | 5 | 4 | 0 | 6.5 |
| V2m | rows | 1628 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 1651 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 1675 | 9 | 7 | 1 | 6.5 |
| V2m | rows | 1792 | 4 | 4 | 0 | 6.5 |
| V2m | rows | 1816 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 1839 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 1862 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 1886 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 1909 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 2117 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 2141 | 5 | 5 | 0 | 6.5 |
| V2m | rows | 2164 | 5 | 4 | 1 | 6.5 |
| V2m | rows | 2188 | 7 | 7 | 0 | 6.5 |
| V2m | rows | 2211 | 7 | 7 | 0 | 6.5 |
| V2m | rows | 2235 | 7 | 7 | 0 | 6.5 |
| V2m | rows | 3318 | 10 | 7 | 2 | 6.5 |
| V2m | cols | 16 | 6 | 6 | 0 | 3.0 |
| V2m | cols | 40 | 6 | 6 | 0 | 3.0 |
| V2m | cols | 63 | 6 | 6 | 0 | 3.0 |
| V2m | cols | 650 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 674 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 697 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 721 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 744 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 768 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 791 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 815 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 838 | 3 | 3 | 0 | 3.0 |
| V2m | cols | 862 | 3 | 2 | 1 | 3.0 |
| V2m | cols | 885 | 3 | 3 | 0 | 3.0 |
| V2m | cols | 909 | 8 | 6 | 1 | 3.0 |
| V2m | cols | 956 | 8 | 7 | 1 | 3.0 |
| V2m | cols | 979 | 4 | 4 | 0 | 3.0 |
| V2m | cols | 1003 | 4 | 3 | 1 | 3.0 |
| V2m | cols | 1026 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 1049 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 1073 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 1096 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 1120 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 1143 | 0 | 0 | 0 | 3.0 |
| V2m | cols | 1801 | 1 | 1 | 0 | 3.0 |
| V2m | cols | 1824 | 1 | 1 | 0 | 3.0 |
| V2m | cols | 1848 | 1 | 1 | 0 | 3.0 |
| V2m | cols | 1871 | 1 | 1 | 0 | 3.0 |
| V2m | cols | 1895 | 1 | 1 | 0 | 3.0 |
| V2m | cols | 1918 | 1 | 1 | 0 | 3.0 |
| V2m | cols | 1942 | 2 | 2 | 0 | 3.0 |
| V2m | cols | 1965 | 2 | 1 | 1 | 3.0 |
| V2m | cols | 1989 | 4 | 4 | 0 | 3.0 |
| V2m | cols | 2012 | 4 | 4 | 0 | 3.0 |
| V2m | cols | 2036 | 4 | 3 | 1 | 3.0 |
| V2m | cols | 2059 | 10 | 6 | 3 | 3.0 |
| V2m | cols | 2247 | 3 | 3 | 0 | 3.0 |
| V2m | cols | 2271 | 3 | 3 | 0 | 3.0 |
| V2m | cols | 2294 | 3 | 1 | 2 | 3.0 |
| V2y | cols | 2177 | 7 | 2 | 4 | 26.0 |
| V2y | cols | 2200 | 7 | 6 | 0 | 26.0 |
| V2y | cols | 2224 | 7 | 3 | 2 | 26.0 |
| V2y | cols | 2247 | 8 | 5 | 1 | 26.0 |
| V2y | cols | 2271 | 8 | 3 | 1 | 26.0 |
| V2y | cols | 2294 | 8 | 5 | 0 | 26.0 |
| V1asis | cols | 650 | 2 | 2 | 0 | 24.0 |
| V1asis | cols | 674 | 2 | 2 | 0 | 24.0 |
| V1asis | cols | 697 | 2 | 2 | 0 | 24.0 |
| V1asis | cols | 721 | 0 | 0 | 0 | 24.0 |
| V1asis | cols | 744 | 0 | 0 | 0 | 24.0 |
| V1asis | cols | 768 | 0 | 0 | 0 | 24.0 |
| V1asis | cols | 791 | 0 | 0 | 0 | 24.0 |
| V1asis | cols | 815 | 0 | 0 | 0 | 24.0 |
| V1asis | cols | 838 | 3 | 2 | 1 | 24.0 |
| V1asis | cols | 862 | 3 | 3 | 0 | 24.0 |
| V1asis | cols | 885 | 3 | 3 | 0 | 24.0 |

Certified tiles per tile column (of 52), 0 to 35:

| plane | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C | 27 | 43 | 49 | 49 | 50 | 52 | 52 | 52 | 52 | 40 | 2 | 0 | 0 | 1 | 18 | 48 | 52 | 52 | 52 | 52 | 48 | 38 | 44 | 52 | 52 | 50 | 48 | 49 | 37 | 27 | 24 | 37 | 41 | 52 | 49 | 30 |
| M | 6 | 30 | 23 | 31 | 35 | 46 | 44 | 39 | 37 | 18 | 0 | 0 | 0 | 3 | 8 | 4 | 0 | 0 | 30 | 47 | 27 | 13 | 27 | 46 | 47 | 23 | 24 | 10 | 1 | 1 | 2 | 4 | 10 | 23 | 13 | 3 |
| Y | 26 | 42 | 48 | 50 | 50 | 52 | 52 | 52 | 52 | 49 | 27 | 28 | 29 | 50 | 37 | 28 | 14 | 48 | 52 | 52 | 30 | 29 | 47 | 52 | 52 | 51 | 50 | 48 | 41 | 37 | 39 | 49 | 45 | 21 | 7 | 8 |

### T5. Version 2 from the same tiles caches

Printer lines scored against the reference (v1) as in T4; joints against V0's v2 joints, matched within 8.0 px of scan x.

| variant | rows at/off/missed/false | cols at/off/missed/false | joints | joints found/missed/false | joint x offset median px | joint x offset sd px | joint loss offset median px |
|---|---|---|---|---|---|---|---|
| V0 | 141/0/0/0 | 98/0/0/0 | 11 | 11/0/0 | 0.000 | 0.000 | 0.000 |
| V1 | 141/0/0/0 | 97/0/1/0 | 11 | 11/0/0 | -0.138 | 1.582 | 0.031 |
| V2c | 141/0/0/0 | 85/0/13/0 | 10 | 10/1/0 | -0.051 | 0.590 | 0.000 |
| V2m | 103/0/38/0 | 59/0/39/0 | 6 | 6/5/0 | -0.152 | 0.379 | -0.066 |
| V2y | 141/0/0/0 | 84/0/14/0 | 10 | 10/1/0 | 0.258 | 1.489 | -0.054 |
| V3c | 141/0/0/0 | 97/0/1/0 | 11 | 11/0/0 | 0.028 | 0.475 | -0.010 |
| V3m | 141/0/0/0 | 98/0/0/0 | 11 | 11/0/0 | -0.075 | 0.230 | -0.028 |
| V3y | 141/0/0/0 | 97/0/1/1 | 11 | 11/0/0 | 0.139 | 0.621 | -0.060 |
| V1asis | 141/0/0/0 | 87/0/11/0 | 9 | 9/2/0 | -0.132 | 0.571 | 0.014 |

V0's v2 joints against the reference's wandering lines (nearest by median x):

| v2 x px | v2 loss px | v1 wandering index | v1 index range | v1 median x - v2 x px |
|---|---|---|---|---|
| 1559.805 | 3.806 | 80 | [80, 85] | 2.02 |
| 3287.409 | 3.592 | 301 | [301, 305] | 1.68 |
| 5015.654 | 3.361 | 522 | [522, 525] | 2.41 |
| 6744.044 | 2.97 | 743 | [741, 746] | 1.48 |
| 8471.258 | 3.697 | 964 | [963, 966] | 2.13 |
| 10199.737 | 3.017 | 1184 | [1184, 1186] | 3.15 |
| 11927.586 | 3.367 | 1405 | [1404, 1407] | 2.62 |
| 13655.285 | 3.333 | 1625 | [1624, 1627] | 2.89 |
| 15383.242 | 3.323 | 1846 | [1845, 1847] | 1.64 |
| 17112.026 | 3.709 | 2067 | [2066, 2068] | 1.88 |
| 18839.618 | 3.285 | 2288 | [2287, 2288] | 4.54 |

### T6. Tile columns 10 to 12 (cell columns 640..831)

Reference column lines there: [650, 674, 697, 721, 743, 744, 768, 791, 815] (743 the joint). Column lines: scored as T4 on the reference lines whose index range meets 640..831 (identities over the whole axis). Row lines: per band (10, 11, 12) what the band alone sees of each of the reference's row lines; "three bands, vote" applies the vote (at least half of these bands with data) to these three bands alone, a stand-in: the finder itself calls nothing from three bands (keep_min is 8) and calls a row line from all the bands along it; "final" is what the finder's own row line at that index holds in the band (index_by_band: found by the band itself, or filled from its neighbours).

| variant | column lines | at index | of them: all bands at it / some elsewhere (bands) | one off | missed | false (duplicate / at no reference line) | at index through pass 2 | joint: found by position, points covered (earlier rule) | offset median px | offset sd px | missed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | 8 | 8 | 8 / 0 (0) | 0 | 0 | 0 (0 / 0) | 0 | 743: found, 48/48 (earlier rule 1/1) | 0.000 | 0.000 | [] |
| V1 | 8 | 8 | 5 / 3 (12) | 0 | 0 | 0 (0 / 0) | 8 | 743: found, 12/48 (earlier rule 1/1) | 0.247 | 1.408 | [] |
| V2c | 8 | 0 | 0 / 0 (0) | 0 | 8 | 0 (0 / 0) | 0 | 743: missed, 0/48 (earlier rule 0/1) | - | - | [650, 674, 697, 721, 744, 768, 791, 815] |
| V2m | 8 | 0 | 0 / 0 (0) | 0 | 8 | 0 (0 / 0) | 0 | 743: missed, 0/48 (earlier rule 0/1) | - | - | [650, 674, 697, 721, 744, 768, 791, 815] |
| V2y | 8 | 8 | 5 / 3 (11) | 0 | 0 | 1 (1 / 0) | 8 | 743: missed, 7/48 (earlier rule 1/1) | 0.304 | 1.557 | [] |
| V3c | 8 | 8 | 8 / 0 (0) | 0 | 0 | 3 (0 / 3) | 0 | 743: found, 23/48 (earlier rule 1/1) | 2.328 | 1.182 | [] |
| V3m | 8 | 8 | 8 / 0 (0) | 0 | 0 | 0 (0 / 0) | 0 | 743: found, 32/48 (earlier rule 1/1) | -2.120 | 0.336 | [] |
| V3y | 8 | 8 | 7 / 1 (3) | 0 | 0 | 0 (0 / 0) | 0 | 743: found, 25/48 (earlier rule 1/1) | 0.369 | 0.908 | [] |
| V1asis | 8 | 0 | 0 / 0 (0) | 0 | 8 | 0 (0 / 0) | 0 | 743: missed, 0/48 (earlier rule 0/1) | - | - | [650, 674, 697, 721, 744, 768, 791, 815] |

The column lines there one by one (bands elsewhere: tile row:index of each band at another index, f where the band was filled from its neighbours):

| variant | line | path | bands thinned at the index | bands found | bands filled | reported wandering | bands elsewhere | identity |
|---|---|---|---|---|---|---|---|---|
| V0 | 650 | pass 1 | 49 | 50 | 2 | no | - | line 650 |
| V0 | 674 | pass 1 | 45 | 45 | 7 | no | - | line 674 |
| V0 | 697 | pass 1 | 46 | 46 | 6 | no | - | line 697 |
| V0 | 721 | pass 1 | 47 | 47 | 5 | no | - | line 721 |
| V0 | 744 | pass 1 | 47 | 47 | 5 | no | - | line 744 |
| V0 | 768 | pass 1 | 44 | 44 | 8 | no | - | line 768 |
| V0 | 791 | pass 1 | 52 | 52 | 0 | no | - | line 791 |
| V0 | 815 | pass 1 | 47 | 47 | 5 | no | - | line 815 |
| V1 | 650 | pass 2 | 21 | 26 | 18 | no | - | line 650 |
| V1 | 674 | pass 2 | 20 | 25 | 19 | no | - | line 674 |
| V1 | 697 | pass 2 | 20 | 24 | 20 | no | - | line 697 |
| V1 | 721 | pass 2 | 21 | 26 | 22 | yes | 35:720, 36:720f, 37:720 | line 721 |
| V1 | 744 | pass 2 | 24 | 28 | 21 | yes | 44:743, 45:743, 46:743, 47:743, 48:743 | line 744 |
| V1 | 768 | pass 2 | 22 | 25 | 26 | no | - | line 768 |
| V1 | 791 | pass 2 | 22 | 27 | 24 | no | - | line 791 |
| V1 | 815 | pass 2 | 22 | 29 | 22 | yes | 1:816, 45:814, 46:816, 47:816 | line 815 |
| V2y | 650 | pass 2 | 19 | 24 | 19 | no | - | line 650 |
| V2y | 674 | pass 2 | 17 | 19 | 24 | no | - | line 674 |
| V2y | 697 | pass 2 | 17 | 21 | 14 | yes | 35:698, 36:698f, 37:698f, 38:698 | line 697 |
| V2y | 721 | pass 2 | 16 | 19 | 30 | no | - | line 721 |
| V2y | 744 | pass 2 | 24 | 24 | 21 | yes | 44:743, 45:743, 46:743, 47:743 | line 744 |
| V2y | 768 | pass 2 | 21 | 24 | 27 | no | - | line 768 |
| V2y | 791 | pass 2 | 21 | 24 | 25 | no | - | line 791 |
| V2y | 815 | pass 2 | 18 | 23 | 27 | yes | 1:816, 46:816, 47:816 | line 815 |
| V3c | 650 | pass 1 | 41 | 41 | 11 | no | - | line 650 |
| V3c | 674 | pass 1 | 34 | 34 | 17 | no | - | line 674 |
| V3c | 697 | pass 1 | 40 | 40 | 12 | no | - | line 697 |
| V3c | 721 | pass 1 | 41 | 41 | 10 | no | - | line 721 |
| V3c | 744 | pass 1 | 39 | 39 | 13 | no | - | line 744 |
| V3c | 768 | pass 1 | 34 | 35 | 16 | no | - | line 768 |
| V3c | 791 | pass 1 | 32 | 32 | 19 | no | - | line 791 |
| V3c | 815 | pass 1 | 34 | 34 | 17 | no | - | line 815 |
| V3m | 650 | pass 1 | 41 | 42 | 10 | no | - | line 650 |
| V3m | 674 | pass 1 | 43 | 43 | 9 | no | - | line 674 |
| V3m | 697 | pass 1 | 44 | 44 | 8 | no | - | line 697 |
| V3m | 721 | pass 1 | 44 | 44 | 8 | no | - | line 721 |
| V3m | 744 | pass 1 | 41 | 41 | 11 | no | - | line 744 |
| V3m | 768 | pass 1 | 44 | 44 | 8 | no | - | line 768 |
| V3m | 791 | pass 1 | 48 | 48 | 4 | no | - | line 791 |
| V3m | 815 | pass 1 | 42 | 42 | 10 | no | - | line 815 |
| V3y | 650 | pass 1 | 32 | 34 | 16 | yes | 0:651, 1:651f, 2:651 | line 650 |
| V3y | 674 | pass 1 | 31 | 31 | 20 | no | - | line 674 |
| V3y | 697 | pass 1 | 29 | 29 | 21 | no | - | line 697 |
| V3y | 721 | pass 1 | 37 | 37 | 15 | no | - | line 721 |
| V3y | 744 | pass 1 | 40 | 40 | 11 | no | - | line 744 |
| V3y | 768 | pass 1 | 35 | 36 | 16 | no | - | line 768 |
| V3y | 791 | pass 1 | 34 | 34 | 16 | no | - | line 791 |
| V3y | 815 | pass 1 | 34 | 34 | 16 | no | - | line 815 |

The same columns by version 2 (its printer lines; its joints between scan x 5929.5 and 7433.5 px, cell columns 640 and 832 at the field's middle row):

| variant | column lines | at index | one off | missed | false | offset median px | offset sd px | missed | v2 joints there |
|---|---|---|---|---|---|---|---|---|---|
| V0 | 8 | 8 | 0 | 0 | 0 | 0.000 | 0.507 | [] | x 6744.044, loss 2.97, 52 bands |
| V1 | 8 | 7 | 0 | 1 | 0 | 0.247 | 0.658 | [744] | x 6749.034, loss 6.357, 28 bands |
| V2c | 8 | 0 | 0 | 8 | 0 | - | - | [650, 674, 697, 721, 744, 768, 791, 815] | none |
| V2m | 8 | 0 | 0 | 8 | 0 | - | - | [650, 674, 697, 721, 744, 768, 791, 815] | none |
| V2y | 8 | 5 | 0 | 3 | 0 | 0.321 | 0.648 | [697, 744, 815] | x 6749.032, loss 6.384, 28 bands |
| V3c | 8 | 8 | 0 | 0 | 0 | 2.364 | 1.281 | [] | x 6743.927, loss 2.935, 52 bands |
| V3m | 8 | 8 | 0 | 0 | 0 | -2.092 | 0.500 | [] | x 6743.93, loss 2.942, 52 bands |
| V3y | 8 | 8 | 0 | 0 | 0 | 0.352 | 0.675 | [] | x 6743.736, loss 2.934, 52 bands |
| V1asis | 8 | 0 | 0 | 8 | 0 | - | - | [650, 674, 697, 721, 744, 768, 791, 815] | none |

Row lines (141 in the reference), band by band:

| variant | band | no data | at index | one off | not found | false / cells examined | final: found by band | final: filled | final: other index | final: not covered |
|---|---|---|---|---|---|---|---|---|---|---|
| V0 | 10 | 0 | 133 | 8 | 0 | 0/2903 | 133 | 8 | 0 | 0 |
| V0 | 11 | 0 | 130 | 10 | 1 | 0/2903 | 130 | 11 | 0 | 0 |
| V0 | 12 | 0 | 133 | 8 | 0 | 0/2903 | 133 | 8 | 0 | 0 |
| V1 | 10 | 72 | 57 | 12 | 0 | 2/1442 | 58 | 83 | 0 | 0 |
| V1 | 11 | 67 | 55 | 16 | 3 | 5/1553 | 56 | 85 | 0 | 0 |
| V1 | 12 | 63 | 65 | 12 | 1 | 1/1610 | 65 | 76 | 0 | 0 |
| V2c | 10 | 135 | 5 | 1 | 0 | 0/109 | 5 | 136 | 0 | 0 |
| V2c | 11 | 141 | 0 | 0 | 0 | 0/0 | 0 | 141 | 0 | 0 |
| V2c | 12 | 141 | 0 | 0 | 0 | 0/0 | 0 | 141 | 0 | 0 |
| V2m | 10 | 141 | 0 | 0 | 0 | 0/0 | 0 | 103 | 0 | 38 |
| V2m | 11 | 141 | 0 | 0 | 0 | 0/0 | 0 | 103 | 0 | 38 |
| V2m | 12 | 141 | 0 | 0 | 0 | 0/0 | 0 | 103 | 0 | 38 |
| V2y | 10 | 69 | 53 | 13 | 6 | 1/1499 | 55 | 84 | 2 | 0 |
| V2y | 11 | 67 | 50 | 14 | 10 | 1/1553 | 51 | 88 | 2 | 0 |
| V2y | 12 | 63 | 61 | 10 | 7 | 0/1610 | 60 | 79 | 2 | 0 |
| V3c | 10 | 0 | 118 | 16 | 7 | 1/2903 | 118 | 23 | 0 | 0 |
| V3c | 11 | 0 | 119 | 16 | 6 | 0/2903 | 119 | 22 | 0 | 0 |
| V3c | 12 | 0 | 118 | 20 | 3 | 0/2903 | 118 | 23 | 0 | 0 |
| V3m | 10 | 0 | 118 | 16 | 7 | 0/2903 | 118 | 23 | 0 | 0 |
| V3m | 11 | 0 | 114 | 23 | 4 | 0/2903 | 114 | 27 | 0 | 0 |
| V3m | 12 | 0 | 116 | 22 | 3 | 0/2903 | 116 | 25 | 0 | 0 |
| V3y | 10 | 0 | 97 | 20 | 24 | 4/2903 | 97 | 44 | 0 | 0 |
| V3y | 11 | 1 | 97 | 21 | 22 | 5/2903 | 97 | 44 | 0 | 0 |
| V3y | 12 | 0 | 107 | 15 | 19 | 0/2903 | 107 | 34 | 0 | 0 |
| V1asis | 10 | 135 | 6 | 0 | 0 | 0/109 | 6 | 135 | 0 | 0 |
| V1asis | 11 | 141 | 0 | 0 | 0 | 0/0 | 0 | 141 | 0 | 0 |
| V1asis | 12 | 141 | 0 | 0 | 0 | 0/0 | 0 | 141 | 0 | 0 |

Row lines, the three bands together under the vote (a stand-in, above):

| variant | vote: at index | vote: one off only | vote: not called | no band with data |
|---|---|---|---|---|
| V0 | 140 | 0 | 1 | 0 |
| V1 | 86 | 7 | 5 | 43 |
| V2c | 5 | 1 | 0 | 135 |
| V2m | 0 | 0 | 0 | 141 |
| V2y | 78 | 7 | 13 | 43 |
| V3c | 130 | 5 | 6 | 0 |
| V3m | 126 | 8 | 7 | 0 |
| V3y | 113 | 4 | 24 | 0 |
| V1asis | 6 | 0 | 0 | 135 |

### T7. One band

Over every (reference line, band with data) pair: what the band's own thinned cells say. False: thinned cells at cells examined (2 or more from every printer line, outside the joints' ranges).

| variant | axis | pairs | at index | one off | not found | false / cells examined | false per cell | joints: pairs, at index | bands with data a line, median (p5..p95) |
|---|---|---|---|---|---|---|---|---|---|
| V0 | rows | 5067 | 98.1 % | 1.7 % | 0.2 % | 3/104334 | 0.00003 | - | 36 (35..36) |
| V0 | cols | 5087 | 95.0 % | 3.8 % | 1.3 % | 9/101183 | 0.00009 | 502: 73.3 % | 52 (52..52) |
| V1 | rows | 4443 | 94.6 % | 4.8 % | 0.7 % | 23/91478 | 0.00025 | - | 32 (27..36) |
| V1 | cols | 4447 | 92.2 % | 5.9 % | 1.9 % | 19/88752 | 0.00021 | 423: 67.1 % | 49 (28..52) |
| V2c | rows | 3847 | 90.4 % | 7.2 % | 2.5 % | 1/79199 | 0.00001 | - | 27 (23..31) |
| V2c | cols | 3841 | 88.2 % | 7.2 % | 4.6 % | 7/76667 | 0.00009 | 386: 47.9 % | 48 (1..52) |
| V2m | rows | 1794 | 91.1 % | 6.5 % | 2.4 % | 1/37489 | 0.00003 | - | 14 (5..26) |
| V2m | cols | 1774 | 88.7 % | 6.6 % | 4.7 % | 0/36334 | 0.00000 | 155: 51.0 % | 13 (0..46) |
| V2y | rows | 3880 | 76.8 % | 12.9 % | 10.3 % | 15/80486 | 0.00019 | - | 27 (21..34) |
| V2y | cols | 3897 | 69.1 % | 12.0 % | 18.9 % | 17/77960 | 0.00022 | 375: 33.9 % | 46 (8..52) |
| V3c | rows | 5068 | 88.9 % | 8.2 % | 2.9 % | 6/104434 | 0.00006 | - | 36 (35..36) |
| V3c | cols | 5086 | 84.0 % | 9.4 % | 6.6 % | 39/101250 | 0.00039 | 501: 42.5 % | 52 (51..52) |
| V3m | rows | 5064 | 88.5 % | 8.1 % | 3.4 % | 8/104334 | 0.00008 | - | 36 (35..36) |
| V3m | cols | 5085 | 85.7 % | 8.7 % | 5.6 % | 8/101183 | 0.00008 | 502: 44.4 % | 52 (52..52) |
| V3y | rows | 5042 | 74.6 % | 12.9 % | 12.4 % | 31/104327 | 0.00030 | - | 36 (35..36) |
| V3y | cols | 5063 | 62.6 % | 12.9 % | 24.5 % | 59/101175 | 0.00058 | 502: 27.9 % | 52 (50..52) |
| V1asis | rows | 3353 | 97.4 % | 2.3 % | 0.3 % | 3/69419 | 0.00004 | - | 23 (18..31) |
| V1asis | cols | 3354 | 95.0 % | 4.0 % | 1.0 % | 8/67170 | 0.00012 | 331: 75.5 % | 38 (2..52) |

### T8. k bands

200 draws a line and k, numpy default_rng(SeedSequence([seed, crc32(variant name), axis: 0 rows, 1 cols])), one generator a variant and axis (seed 20261127), each draw judged by two calls (kbands.py). The vote, a stand-in: at least half of the k drawn bands at the index, the k bands taken as the denominator (the finder's pass 1 divides by the axis's bands with data instead). The finder: v1's own call from the drawn bands' thinned cells (link.py: its pass 1 with the variant axis's own denominator, pass 2, the merge, the absorption, keep_min = 8, the correction, the fill, the most common index), so from fewer than 8 bands it calls nothing. That call, run on each variant's own per-band data, reproduces the finder's list on 2151 of 2151 printer lines (all bands in the window) and 2151 of 2151 (the bands with data at the line, the population drawn from). right / wrong (a neighbour called, not the index) / none; double: the index and a neighbour both called. False: per 100 examined cells. "lines": the printer lines with at least k bands with data, the ones within 2 cells of a joint left out ([87, 744, 1402, 1848] on the columns).


V0 (the finder's denominator: rows 36, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 98.1 % | 1.7 % | 0.1 % | 0.1 % | 0.003 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 100.0 % | 0.0 % | 0.0 % | 3.6 % | 0.006 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 99.9 % | 0.1 % | 0.1 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 98.7 % | 0.0 % | 1.2 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 94 | 94.9 % | 3.7 % | 1.4 % | 0.1 % | 0.011 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 2 | 94 | 99.6 % | 0.4 % | 0.0 % | 7.0 % | 0.018 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 3 | 94 | 98.9 % | 0.4 % | 0.7 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 5 | 94 | 99.7 % | 0.0 % | 0.2 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 8 | 94 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 89.7 % | 0.1 % | 10.2 % | 0.0 % | 0.000 | 1949 |
| cols | 12 | 94 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.9 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 1949 |

V1 (the finder's denominator: rows 35, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 94.4 % | 4.9 % | 0.7 % | 0.4 % | 0.024 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 99.7 % | 0.3 % | 0.0 % | 9.5 % | 0.049 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 99.1 % | 0.4 % | 0.6 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 99.8 % | 0.1 % | 0.2 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 94.6 % | 0.1 % | 5.3 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.9 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 94 | 91.2 % | 6.7 % | 2.1 % | 0.2 % | 0.029 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 2 | 94 | 99.0 % | 1.0 % | 0.0 % | 11.6 % | 0.050 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 3 | 94 | 97.3 % | 0.9 % | 1.9 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 5 | 94 | 99.1 % | 0.1 % | 0.8 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 8 | 94 | 99.9 % | 0.0 % | 0.1 % | 0.0 % | 0.000 | 85.3 % | 0.4 % | 14.3 % | 0.0 % | 0.000 | 1949 |
| cols | 12 | 94 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.8 % | 0.1 % | 0.0 % | 0.0 % | 0.000 | 1949 |

V2c (the finder's denominator: rows 30, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 90.2 % | 7.0 % | 2.8 % | 0.1 % | 0.001 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 99.1 % | 0.8 % | 0.1 % | 12.8 % | 0.002 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 97.4 % | 0.9 % | 1.6 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 99.3 % | 0.1 % | 0.6 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 81.8 % | 0.3 % | 17.9 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.9 % | 0.1 % | 0.0 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 90 | 88.9 % | 6.6 % | 4.5 % | 0.0 % | 0.008 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1839 |
| cols | 2 | 87 | 98.6 % | 1.2 % | 0.3 % | 12.5 % | 0.018 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1784 |
| cols | 3 | 84 | 95.8 % | 0.9 % | 3.4 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1729 |
| cols | 5 | 84 | 98.4 % | 0.1 % | 1.5 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1729 |
| cols | 8 | 84 | 99.9 % | 0.0 % | 0.1 % | 0.0 % | 0.000 | 67.6 % | 0.3 % | 32.1 % | 0.0 % | 0.000 | 1729 |
| cols | 12 | 84 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.8 % | 0.1 % | 0.1 % | 0.0 % | 0.000 | 1729 |

V2m (the finder's denominator: rows 13, columns 6 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 90.7 % | 6.9 % | 2.4 % | 0.1 % | 0.003 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 99.2 % | 0.7 % | 0.1 % | 12.9 % | 0.006 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 97.9 % | 0.6 % | 1.5 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2901 |
| rows | 5 | 137 | 99.7 % | 0.0 % | 0.3 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2832 |
| rows | 8 | 109 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 58.0 % | 0.1 % | 41.8 % | 0.0 % | 0.000 | 2281 |
| rows | 12 | 82 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 1779 |
| cols | 1 | 81 | 89.3 % | 7.1 % | 3.6 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1670 |
| cols | 2 | 76 | 98.5 % | 1.3 % | 0.2 % | 13.4 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1561 |
| cols | 3 | 74 | 95.6 % | 0.5 % | 3.9 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1501 |
| cols | 5 | 63 | 98.9 % | 0.1 % | 1.0 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1292 |
| cols | 8 | 60 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 45.0 % | 0.0 % | 55.0 % | 0.0 % | 0.000 | 1237 |
| cols | 12 | 51 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.7 % | 0.0 % | 0.3 % | 0.0 % | 0.000 | 1079 |

V2y (the finder's denominator: rows 31, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 77.0 % | 13.1 % | 9.9 % | 0.1 % | 0.020 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 94.3 % | 4.4 % | 1.3 % | 19.4 % | 0.039 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 86.1 % | 2.8 % | 11.1 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 90.9 % | 0.6 % | 8.6 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 97.3 % | 0.2 % | 2.4 % | 0.1 % | 0.000 | 43.2 % | 0.7 % | 56.0 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 98.4 % | 0.0 % | 1.6 % | 0.0 % | 0.000 | 97.6 % | 0.9 % | 1.5 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 94 | 68.5 % | 12.6 % | 18.9 % | 0.2 % | 0.020 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 2 | 94 | 89.1 % | 7.0 % | 3.9 % | 16.7 % | 0.040 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 3 | 94 | 75.8 % | 2.2 % | 21.9 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 5 | 94 | 80.6 % | 0.7 % | 18.7 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 8 | 91 | 92.4 % | 0.1 % | 7.5 % | 0.1 % | 0.000 | 18.0 % | 0.3 % | 81.8 % | 0.0 % | 0.000 | 1892 |
| cols | 12 | 88 | 95.3 % | 0.0 % | 4.7 % | 0.0 % | 0.000 | 93.1 % | 0.9 % | 5.9 % | 0.0 % | 0.000 | 1843 |

V3c (the finder's denominator: rows 36, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 88.8 % | 8.3 % | 2.9 % | 0.1 % | 0.008 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 98.7 % | 1.2 % | 0.1 % | 14.9 % | 0.013 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 96.5 % | 1.1 % | 2.4 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 98.7 % | 0.3 % | 1.0 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 99.9 % | 0.0 % | 0.0 % | 0.1 % | 0.000 | 79.7 % | 0.4 % | 19.9 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.8 % | 0.1 % | 0.1 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 94 | 84.0 % | 9.6 % | 6.4 % | 0.2 % | 0.041 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 2 | 94 | 97.1 % | 2.5 % | 0.4 % | 15.3 % | 0.075 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 3 | 94 | 92.8 % | 1.5 % | 5.7 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 5 | 94 | 96.2 % | 0.4 % | 3.4 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 8 | 94 | 99.0 % | 0.1 % | 0.9 % | 0.1 % | 0.000 | 57.2 % | 0.4 % | 42.4 % | 0.0 % | 0.000 | 1949 |
| cols | 12 | 94 | 99.5 % | 0.0 % | 0.5 % | 0.0 % | 0.000 | 99.4 % | 0.3 % | 0.3 % | 0.0 % | 0.000 | 1949 |

V3m (the finder's denominator: rows 36, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 88.6 % | 8.1 % | 3.3 % | 0.1 % | 0.008 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 98.5 % | 1.3 % | 0.2 % | 14.5 % | 0.015 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 96.2 % | 1.0 % | 2.9 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 98.6 % | 0.1 % | 1.3 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 99.9 % | 0.0 % | 0.1 % | 0.0 % | 0.000 | 76.4 % | 0.3 % | 23.3 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 99.9 % | 0.1 % | 0.0 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 94 | 85.8 % | 8.5 % | 5.7 % | 0.0 % | 0.007 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 2 | 94 | 98.2 % | 1.5 % | 0.3 % | 14.6 % | 0.015 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 3 | 94 | 94.5 % | 1.2 % | 4.3 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 5 | 94 | 97.6 % | 0.2 % | 2.2 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 8 | 94 | 99.8 % | 0.0 % | 0.2 % | 0.0 % | 0.000 | 63.3 % | 0.2 % | 36.5 % | 0.0 % | 0.000 | 1949 |
| cols | 12 | 94 | 99.9 % | 0.0 % | 0.1 % | 0.0 % | 0.000 | 99.8 % | 0.2 % | 0.1 % | 0.0 % | 0.000 | 1949 |

V3y (the finder's denominator: rows 36, columns 52 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 74.9 % | 12.7 % | 12.4 % | 0.1 % | 0.032 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 93.1 % | 5.2 % | 1.8 % | 18.9 % | 0.064 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 83.3 % | 2.7 % | 14.0 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 88.3 % | 0.7 % | 11.1 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 96.4 % | 0.2 % | 3.5 % | 0.1 % | 0.000 | 36.5 % | 0.5 % | 63.0 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 97.4 % | 0.0 % | 2.5 % | 0.0 % | 0.000 | 97.3 % | 0.7 % | 2.0 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 94 | 63.4 % | 12.2 % | 24.4 % | 0.2 % | 0.059 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 2 | 94 | 85.5 % | 8.3 % | 6.2 % | 15.7 % | 0.106 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 3 | 94 | 68.0 % | 2.8 % | 29.2 % | 0.1 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 5 | 94 | 72.3 % | 0.8 % | 27.0 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1949 |
| cols | 8 | 94 | 84.9 % | 0.3 % | 14.8 % | 0.1 % | 0.000 | 10.2 % | 0.3 % | 89.5 % | 0.0 % | 0.000 | 1949 |
| cols | 12 | 94 | 86.4 % | 0.1 % | 13.6 % | 0.0 % | 0.000 | 82.0 % | 1.7 % | 16.2 % | 0.0 % | 0.000 | 1949 |

V1asis (the finder's denominator: rows 25, columns 48 bands with data):

| axis | k | lines | vote: right | vote: wrong | vote: none | vote: double | vote: false per 100 cells | finder: right | finder: wrong | finder: none | finder: double | finder: false per 100 cells | cells examined |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rows | 1 | 141 | 97.5 % | 2.2 % | 0.3 % | 0.1 % | 0.005 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 2 | 141 | 99.9 % | 0.1 % | 0.0 % | 4.8 % | 0.009 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 3 | 141 | 99.8 % | 0.1 % | 0.1 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 5 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 2903 |
| rows | 8 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 97.9 % | 0.0 % | 2.1 % | 0.0 % | 0.000 | 2903 |
| rows | 12 | 141 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 2903 |
| cols | 1 | 90 | 94.5 % | 4.3 % | 1.1 % | 0.2 % | 0.017 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1839 |
| cols | 2 | 90 | 99.6 % | 0.4 % | 0.0 % | 8.5 % | 0.034 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1839 |
| cols | 3 | 87 | 98.9 % | 0.4 % | 0.7 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1782 |
| cols | 5 | 84 | 99.7 % | 0.1 % | 0.3 % | 0.0 % | 0.000 | 0.0 % | 0.0 % | 100.0 % | 0.0 % | 0.000 | 1729 |
| cols | 8 | 84 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 91.1 % | 0.2 % | 8.6 % | 0.0 % | 0.000 | 1727 |
| cols | 12 | 81 | 100.0 % | 0.0 % | 0.0 % | 0.0 % | 0.000 | 100.0 % | 0.1 % | 0.0 % | 0.0 % | 0.000 | 1678 |

<!-- tables: end -->

## What it shows

Every number here is a cell of the tables above.

- **The certified cells are the truth.** All 3,540 certified tile-planes are identical to the ground
  truth cell for cell (T1); the controls differ in at least 1,890 of 4,096 cells, so the check can
  fail. "Truth on the certified tile-planes" is the ground truth with the rest made unknown.
- **The harness reproduces the reference.** V0 gives the reference list exactly: both axes'
  blocks, all 141 row and 109 column lines, the tile table, the poor tiles and the page affine
  identical (T3); only the scan and truth paths as written and the run time differ.
- **v1's tile lock as it stands cannot use a plane alone** (T2, T4's V1asis): on yellow's truth
  alone it scores a tile 0.159 to 0.194 where the NaN-aware lock scores 0.476 to 0.585 (the poor
  threshold is 0.3), never refines the tile affine, and returns strip correlations of order 1e13.
  Page-wide (V1asis) it loses every tile with one certified plane: 626 poor tiles against 231, and
  the 11 column lines 650 to 885 (tile columns 10 to 13) missed, which V1 finds.
- **With the certified truth (V1) the finder finds every line.** 141 of 141 rows and 98 of 98
  printer columns at their index, no false line, 11 of 11 joints by position (T4); its own gap
  noise 0.643 / 0.719 px against 0.585 / 0.681 with full truth. "At their index" is each line's
  most common index: 3 of the 98 columns (721, 744 and 815) carry 12 bands one cell off, and 9
  columns (63 and the 8 of 650 to 815) were linked in the finder's pass 2, since fewer than half
  of the axis's bands see them at their index. The joint 743 is found by a line that holds 8 of
  its 13 points at the joint and 4 at the printer line 744 (results.json, joints_detail); 12 of
  the joint's 48 reference points have a V1 point at it. Version 2 from the same per-band data
  misses one column line, 744 (T5).
- **Yellow alone in tile columns 10 to 12** (T6): V2y has all 8 column lines there at their index,
  none one off by its most common index, none missed. Band by band 3 of them are one cell off in
  11 bands: 697 is at 698 in tile rows 35 to 38, 744 at 743 in tile rows 44 to 47, 815 at 816 in
  tile rows 1, 46 and 47. All 8 came through pass 2: 16 to 24 bands thinned at the index, against
  a pass-1 threshold of 26. The joint 743 is MISSED: no V2y line stands at it with most of its
  points; its points lie in the two V2y lines at index 744, both standing at the printer line 744
  (4 of 11 and 3 of 22 of their points at the joint, 7 of its 48 reference points covered), and
  the second of them is a duplicate of 744, the one false line there. (The first scoring called
  the joint found, by index range alone.) Offset median 0.304 px, sd 1.557 px (V1 0.247 / 1.408,
  V3y 0.369 / 0.908). V1 shows the same three lines' pattern (721, 744 and 815, 12 bands) and
  finds the joint; V3y, yellow everywhere, has one line with 3 bands one off (650), takes all 8
  through pass 1 and finds the joint. Of the 141 row lines, bands 10, 11 and 12 each alone have no
  data at 69, 67 and 63, and see 53, 50 and 61 at their index, 13, 14 and 10 one off, 6, 10 and 7
  not at all; the three bands' vote (a stand-in) calls 78 at the index and 7 one off only. The
  finder's final row lines cover all 141 in those bands, most of them filled from the neighbouring
  bands (84, 88, 79), 2 a band at another index. Version 2 on the same data finds 5 of the 8
  column lines there; it misses 697, 744 and 815, the three lines with bands one off. It measures
  the joint at x 6749.032 px with a loss of 6.384 px against 2.97 px with full truth: with
  yellow's holes it takes the printer line 744 into the joint (V1 the same, 6.357 px; V3y keeps
  them apart, 2.934 px).
- **What one band gives** (T7): a band with data finds a printer row line at its index 98.1 % of
  the time with full truth, 94.6 % with the certified truth (V1), 76.8 % with yellow's certified
  truth (V2y), 74.6 % with yellow everywhere (V3y); columns 95.0, 92.2, 69.1 and 62.6 %. False
  thinned cells are rare everywhere: at most 59 in 101,175 cells examined (V3y, columns). That
  certified yellow reads a little better per band than yellow everywhere is an observation; its
  cause is not measured here.
- **What "not enough" means** (T8). The finder's call (link.py, which reproduces the finder's own
  lists on all 2,151 printer lines of the nine variants) needs 8 bands: from fewer than 8 bands
  it calls nothing, whatever they see (keep_min). From 8 bands drawn it calls a row line at its
  index in 98.7 % of draws with full truth (V0), 94.6 % with the certified truth (V1), 43.2 % with
  yellow's certified truth (V2y), 36.5 % with yellow everywhere (V3y); columns 89.7, 85.3, 18.0
  and 10.2 %. From 12 bands: rows 100.0, 99.9, 97.6 and 97.3 %; columns 99.9, 99.8, 93.1 and
  82.0 %. A wrong index is at most 1.7 % of draws (V3y columns, 12 bands), and no variant gives a
  false line from any k. The axis's denominator does not stop a line: what pass 1 leaves, pass 2
  links, as for all 8 yellow column lines of tile columns 10 to 12. keep_min does: V2m misses 38
  row lines with 3 to 10 bands with data each, most of which see the line at its index, and V2y
  the 6 column lines of tile columns 34 and 35, which 7 or 8 bands have data for (2 to 6 of them
  at the index). The vote, a stand-in with the k bands as its denominator, calls a line from 2 or
  3 bands in 97 to 100 % of draws with full or certified truth and in 76 to 94 % with yellow
  (V2y), and calls a neighbour too in 16.7 to 19.4 % of the draws of 2 yellow bands; its false
  lines are at most 0.106 per 100 cells (V3y columns, 2 bands) and none from 3 bands up. The first
  scoring's "finder" column (8 bands each at the exact index) was not v1's rule and is gone.
- **One plane places a line where that plane's lattice is.** A line found from one plane stands
  off the three-plane reference by a plane's own amount (T4, page medians, px, certified tiles
  then full truth): cyan rows -1.001 (V2c) and -0.995 (V3c), columns 1.455 and 1.555; magenta
  rows 0.574 and 0.984, columns -0.882 and -1.064; yellow rows 0.019 and 0.024, columns -0.472
  and -0.519. Holes in the truth leave it nearly unchanged for cyan and yellow; magenta's
  certified tiles cover another part of the page. In tile columns 10 to 12 the column offsets are
  2.328 (V3c), -2.120 (V3m) and 0.369 (V3y) (T6). That is as large as half the 4 px between the
  joint 743 and the printer line 744, so the identity by position takes each variant's own local
  offset off first; without it the line V3c and V3m find at the joint 743 stands nearer the
  printer line 744 (results.json, counts_without_local_offset). This is the owner's question of
  2026-11-27 on the dropped line and each plane's field: the line is the print's, and every line
  every variant finds is at the reference's cell index by its most common index, but band by band
  some lines carry bands one cell off (V2y 12 row and 12 column lines, V3y 8 and 11, V1 3 column
  lines, V0 none: T4), and its position in scan px as one plane locates it is that plane's, up to
  about 2 px (half a dot) from the three-plane position here, which fits each plane's own
  registration against the others; the registration itself is not measured apart here.

## What it does not show

- Every variant starts from the reference's page affine, made with full truth (page lock and 49
  regions). A run after a decode would start from the decode's placed windows; how far the tile
  locks would then start from where they start here is not measured.
- One page of one scanner at 2400 dpi: no other page, no 1200 dpi scan, no other scanner (the
  owner, 2026-11-27: the HP has joints on the x axis too, and a scanner's line spacing in y need
  not be uniform); nothing here tests a joint on the row axis.
- The reference list has its own faults, which the lab's files list: v1 takes the scanner's
  joints for wandering printer lines, 4 px along a zigzag (README-v2.txt, point 1), and a joint
  beside a printer line bends that line (point 3, fixed in version 2). T5's last table measures
  the first here: V0's version-2 joints stand 1.48 to 4.54 px from the reference's wandering lines.
  The scores against the reference inherit these faults; V0 against itself is exact by
  construction.
- The certified tile-planes of one snapshot (30 minutes of a decode on another machine); the
  certificates of a longer or another decode would cover other tiles.
- Only the lab's finder; not the receiver's reader of a sawtooth file, not the second run of
  `./confetti.py sawtooth`, not the blind detector.
- The k-band table resamples a line's bands with data as if any k of them were available; in a
  real snapshot the certified bands of a line are not a random draw (they cluster where the
  decode certified). Its finder call is link.py's text of v1's, on a window of 6 cells, with the
  index over every band of a track; checked against the finder on each variant's whole data, not
  draw by draw (that would run v1's whole detect_axis for each draw).
- The identity by position rests on v1's positions: v1 places a joint at the cell boundary of the
  index it gives in each band, so a band that gives the joint another index puts it about a cell
  (8 px) away, at no reference line; a joint's coverage is a lower bound of where it is seen. The
  2 px tolerance and the majority of points are this measurement's choices; with the first
  scoring's index-range rule the joints found are V2m 4, V2y 9, V3y 11 (T4, earlier rule).

## Run it again

From the repository root (`<repo>`), with the venv python, in the background with its log:

    measure/e049_truth_lines/run_all.sh > scratch/e049-truth-lines/logs/run_all.log 2>&1 &
    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run tables --readme

`run_all.sh` runs `run.py check`, then `run.py variant NAME` for V0 V1 V2c V2m V2y V3c V3m V3y
V1asis (a variant whose tiles cache exists is skipped), then `run.py score` and `run.py tables`.
One variant at a time, 8 workers.

## Files

| file | what |
|---|---|
| `inputs.py` | the inputs, the output root, the lab's scripts imported by path |
| `truth.py` | the certificates, the equivalence check, the variants' truth masks |
| `finder.py` | `lock_tile_known`, the pool, v1's `detect` with its three substitutes, v2's `detect`, the harness check |
| `score.py` | the score, the band level, the path of each line, tile columns 10 to 12: `results.json` |
| `position.py` | a variant line's identity by position: its points against the reference lines, the local offset |
| `link.py` | v1's call of a line from its bands (the middle of `detect_axis`) as text for one line's window |
| `kbands.py` | the k-band table (the vote and the finder's call) and the call's check against the finder's lists |
| `tables.py` | the tables above, from `results.json` |
| `run.py` | the steps: `check`, `variant`, `v2`, `score`, `tables` |
| `run_all.sh` | the whole run, one variant at a time |
| `test_score.py` | fast tests of the matching and the identity by position, one band, the two calls from k bands and v1's linking, on hand-written lists |
| `test_file_vs_lab.py`, `test_from_windows.py` | fast tests of `file_vs_lab.py` (a sawtooth file against the lab's list) and of `from_windows.py` (the truth reading's call against it, its inputs, tiles and owners), on hand-built files, lists and calls |

The three test modules are in no lane: run them by hand, `PYTHONPATH=src:. env/bin/python -m pytest
measure/e049_truth_lines -n 0 -q` (under two seconds), after any change to `holo.sawtooth.truth`,
`holo.receiver.lib.sawtooth_file` or `holo.receiver.data`, whose classes they build field by field.

## The run of 2026-11-27

On the 10-core machine, one variant at a time, 8 workers: `run.py check`, V0 alone, then
`run_all.sh V1 V2c V2m V2y V3c V3m V3y`, then `run_all.sh V1asis`; logs under `OUT/logs/`.
`finder.py` gained the V1asis job (an added function and a `lock` argument whose default is the
path every other variant runs) while V1 was running; V1 had imported the file before, V2c to V3y
imported it with the addition. `score.py` and `tables.py` were extended after the first scoring
(the missed lines' bands, version 2 in tile columns 10 to 12, the finder's keep_min call);
results.json and the tables above are from the last `run.py score` over every variant's files.

The fix round of the same day, after a refuter's reading: the joints are matched by position
(position.py) and no longer by index range alone; a line at index is split by its bands at
another index; each line's path (pass 1 or 2) is given; the k-band table's finder call is v1's
own (link.py, kbands.py) where it was 8 bands at the exact index; each variant and axis draws from
its own generator, where one generator was drawn through all variants in turn. Only `run.py score`
and `run.py tables --readme` ran again (log `OUT/logs/score-fix-round.log`): no variant's lists or
tiles cache changed. The first scoring's results are kept as `OUT/results.before-fix-round.json`
and `OUT/tables.before-fix-round.md`.
