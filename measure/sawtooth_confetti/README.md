# measure/sawtooth_confetti: `./confetti.py sawtooth` on confetti (2026-11-27)

The owner, 2026-11-27: "and you may want to run sawtooth on some of the confetti pages (real and
simulated), and see what happens?" A measurement: the command was run as it stands, nothing in it
changed. Every number of the runs below is printed by `tables.py` from the files the runs wrote under
`scratch/sawtooth-confetti/runs/` (its whole output is the last section).

## The material

- REAL: experiment 035, sheet J (`experiments/035-sheet-j-confetti.md`): `L:c2-cmy8-r0547@53x37`
  (k = 2, the 1/300 in cell 8 px at 2400 dpi), printed by `lpr -o raw` (PostScript) on the Xerox
  AltaLink C8245, scanned on the Canon. Rebuilt from the evidence release with its own
  `tools/unpack.sh` (`unpack.sh` here), each `.jxl` and each rebuilt TIFF checked against the
  release's `MANIFEST.tsv` (columns 3 and 8): all three match.
  - `J-confetti-canon-2400rgb-3a` (sha256 `07cd1055c755...`): 107 survey regions, the most of the
    eight 2400 dpi loads by the record's table (tied with 4a; 3a taken, the first).
  - `J-confetti-canon-2400rgb-6a` (`21c59f22c30e...`): 12 regions, the fewest and largest scraps.
  - the control `J-whole-canon-2400rgb-a` (`19a6b33a71ba...`): the second, uncut sheet.
  - Declared as the decodes declared them: `--format L:c2-cmy8-r0547@53x37`, `--dpi 2400` (the
    release README's commands; the September runs on tree 1faa7a2b wrote `--format
    c2-cmy8-r0547@53x37`; today's resolver gives `L:...` the manifest's seed
    `holo/v2/c2-cmy8-r0547@53x37`).
- SIMULATED: `steps-color-confetti` (k = 3, 6 px cells) and `steps-p-confetti` (k = 2, 4 px), the
  whole pages from the render cache (sha256 equal to `_h3_sims_steps.STEPS_SHA256`), 1200 dpi:
  four scraps cut on tile boundaries, each turned by a quarter turn; dropped lines planted (45/47
  and 41/43 row/column lines), no joints.
- REAL, the older era: e018's confetti (`paper-store-evidence-paperholo-era/018-confetti-c3-play`),
  section "Experiment 018" below. An earlier version of this bullet said the command cannot take
  it; that was wrong. The release's README ("Decoding a sheet") says the paperholo-era sheets
  carry no format identity the current receiver reads and are DECODED by their experiment's own
  driver; the command decodes nothing in its blind mode and needs only a reference that declares
  the right cell (k and the cell pitch, `src/holo/sawtooth/scan.py`), which a legacy `L:` reference
  of the same cell does. Found and not run: e048's fragment captures
  (`scratch/e048/captures/fine-{k,cmy}-cuts-*.tiff`).

## The code

Three frozen copies, each run from its own root with `PYTHONPATH=src -P` (`run.py` checks that
`holo` is the copy's): (a) main at 19fd75c4, before the joints' change, one worker; (b) the branch
today, `--workers 8`; (c) (b) with the joint acceptance (`detect._axis.fixed_bands`) answering a
count no candidate fails, in the process only. `run.py` also writes the detector's per-region
records (`regions.json`). One run at a time (`run_all.sh`); the machine carried a load average of
25 to 110 on 10 cores from other work, so wall times are not comparable between runs.

## What happened

| capture | var | regions measured (rows/cols) | lines | joints rows / cols | comb columns matched | col joints off the comb | wall, peak RSS |
|---|---|---|---|---|---|---|---|
| 6a (12 regions) | a, b, c | 0 / 0 | 0 | 0 / 0 | 0 | 0 | 151, 77, 107 s; 3.0 GB |
| 3a (107 regions) | a | 18 / 21 | 0 | 0 / 0 | 0 | 0 | 598 s, 2.7 GB |
| 3a | b | 18 / 21 | 0 | 90 / 83 | 2 (-7.2, -8.0 px; chance 0.69) | 81 | 277 s, 3.7 GB |
| 3a | c | 18 / 21 | 0 | 173 / 146 | 2 (the same; chance 1.19) | 144 | 254 s, 3.7 GB |
| whole sheet | a | 1 / 1 | 0 | 0 / 0 | 0 | 0 | 47 s, 2.6 GB |
| whole sheet | b | 1 / 1 | 0 | 0 / 5 | 5 of 11 (-1.9 to -4.4 px) | 0 | 174 s, 6.3 GB |
| whole sheet | c | 1 / 1 | 0 | 0 / 10 | 10 of 11 (-1.5 to -5.9 px) | 0 | 78 s, 6.3 GB |
| sim colour | a, b, c | 4 / 4 | rows 1 of 45, cols 1 of 47, both a cell off | 1 / 0, false | - | - | 25, 29, 9 s |
| sim P | a, b, c | 4 / 4 | rows 4 of 41, cols 2 of 43, at their cell | 0 / 0 | - | - | 12, 16, 6 s |

The sims' and 6a's files are byte-identical under a, b and c.

- WHY THE SCRAPS ARE NOT READ. The scraps lie on the platen at any angle. `tilt.py` reads each
  region's lattice angle to the scan axes from one crop's spectrum: on 3a 22 regions lie within
  8 degrees of square and 20 of them were measured; of the 85 beyond, 2, both with a tilt period
  more than 10 % off the cell, so their angle is not the lattice's. On 6a every scrap lies
  4.5 degrees or more off and none was measured. That tilt causes the refusals is a correlation
  read off these counts, not a test. The refusals: the declared-pitch check, against the declared
  8 px (3a: 73 rows reading 12.33 to 19.30 px, median 15.90, and 69 cols reading 11.47 to
  19.01 px, median 15.79; 6a: 9 rows at 14.00 to 16.47 px and 10 cols at 15.03 to 17.05 px), and
  the k-th power profile losing the lattice's phase (15 / 15 on 3a, 3 / 2 on 6a).
- LINES. The record has the print sent raw as PostScript (e035; e049 places the dropped lines in
  the PDF route), so none are expected. No real file holds a line in any variant: every measured
  axis was read "no schedule". Suspect lines: 0.
- THE SIMS. The scraps are square to the scanner, and the detector reads the planted lines as
  joints: 43 / 43 (colour) and 36 / 38 (P) readings, every one within a cell of a planted line of
  its own scrap; two scraps cover each scan column, they read different lines, so the merge drops
  nearly all (one false row joint on the colour page). Of 176 planted lines the files hold 8. The
  colour page's two lines scored "a cell off" stand 6.00 and 6.01 px (one 6 px cell) before the
  planted END, which the suite's law for the blind detector accepts (test_gate.py,
  `LINE_END_TOL_PX`): by the suite they are right.

## The owner's questions

1. Joints on scraps: not found. On 3a two comb columns get a joint, at -7.2 and -8.0 px (the edge
   of the 8 px), where 83 (b) or 146 (c) joints strewn evenly would hit 0.69 or 1.19 by chance;
   81 and 144 column joints are off the comb. The comb is of columns only; the 90 (b) and 173 (c)
   row joints are called false on one ground: the whole sheet, on the same Canon, has no row
   joint in any variant. Near misses (within 16 px, outside 8): at 11930 under (c) three scraps
   read 11934.6, 11937.9, 11939.1 px (by edge; the file is by centre, 0.5 px less) and the file
   writes 11938.6, +8.6 px; at 18844 under (c) the file writes 18834.9, -9.1 px; at 15385 both
   (b) and (c) write 15397.8, +12.8 px. No measured scrap covers comb columns 6746 and 17114 in
   (b) or (c); 6a has no measured scrap, so it covers none of the eleven.
2. (b) against (a): (a) wrote no joint on any real capture (no axis read a schedule, so pass 2 never
   ran; main's records then name no measured field, so (a)'s coverage in the comb table is
   unknown, "?", not zero). (b) writes 5 true joints on the whole sheet and none false; on 3a it
   writes 83 column joints, 65 where at most one scrap covers the spot (standing alone), 18 where
   two or more agreed. THE VETO, counted by rebuilding the merge on the records (it gives the
   file's joints exactly in every run): on 3a under (b) the regions read 232 column places, the
   merge writes 83 and vetoes 149 (one scrap read the place, 1, 2 or 3 covering scraps did not:
   87, 48, 14); rows 139 places, 90 written, 49 vetoed. Under (c) cols 350, 146, 204; rows 260,
   173, 87. Near the comb, (b) vetoes 4 places: 5002.6 and 5020.0 (r104 read, r76 covered), 11937.9
   (r82 read, r6 and r31 covered) and 18835.4 (r36 read, r45 covered). On the sims every place is
   vetoed but one row place on the colour page.
3. The condemned acceptance, (c) against (b): on the whole sheet it refused 5 of the 10 true joints
   (b 5, c 10, no false in either). On 3a it refused 999 of 2,337 candidates; (c) adds 83 row and
   63 column joints, none of the columns on the comb (the rows by the ground in 1). It also cost
   one veto at a comb column: at 11930 under (b) r6 and r31 covered and, their readings refused,
   vetoed r82's; under (c) they read it, and the joint is written at +8.6 px. On the sims it
   refused nothing.
4. Per scrap, then merged: yes. Per comb column on 3a, 8 to 15 scraps lie across it, 0 to 3
   measured scraps cover it, 0 to 2 read a joint there. All scraps' readings pooled by scan x give
   18 (b) / 35 (c) places read by two or more scraps; 0 / 2 of them within 16 px of a comb column
   (c: 11937.9 by 3, 18833.6 by 2). Pooling the readings this detector makes would not find more.
   The scraps that span the joints are there, but this detector does not read tilted scraps. This
   pools each scrap's accepted joints; it says nothing of pooling the bands' deficits by scan
   position over the capture, as the truth reader does (brief 3.3), which was not run here.
5. The control, the whole sheet: (c) 10 of 11 comb columns at -1.5 to -5.9 px, sizes +2.89 to
   +3.73 px, nothing false; 1562 is covered and read by none in any variant.

Not found: no decode snapshot of sheet J on this machine. The records archive holds
`J-after-analyzer-20260910-facts.npz.manifest.json` only, and the record keeps the `facts.npz`
files on <host> (`<volume>/J-run*`).

## Experiment 018

The owner, 2026-11-27, of the bullet above as it stood: "please review the evidence documentation
-- this should not be true", and earlier: "everything can be read. i'll just require an L:
format."

Every number of the runs is printed by `tables.py`; the format's by the resolver (below), the
sha256 of the captures and decimations by `unpack018.sh` and `decimate018.sh` into
`scratch/sawtooth-confetti/logs/`.

THE FORMAT. The job manifest (`018-confetti-c3-play/confetti/jobs/e018_manifest.json`) has one
K patch, `cell_dots` 3 at `hw_dpi` 600, `encoding_id` `kcell-c3`, 2220 x 1500 cells. Resolved
the way `scan.open_scan` does (`identity.resolve_format_ref`, `color_sites.cell_dots_of`,
`measure.declared_pitch_px`), `L:c3-r0550@2240x1536` is family K, pitch 1/200 in, k = 3: a
declared cell of 24.0 px at 4800 dpi and 8.0 px at 1600. It is the catalogue's one K fossil of 3
dots (`src/holo/format/fossils.py`) and has e018's rung, r0550; the command takes from it only
the family, the pitch and k (its 2240 x 1536 cells enter nothing the command does). The CMY
fossils of 3 dots declare the same cell but another family; the v2 grammar refuses a K page of
e018's size (`c3-k-r0550@2220x1500`: the tile matrix exceeds the 18-bit counter space). None
declares the cell better.

THE MATERIAL. Scan 1, `confetti-canon-4800grey-1` (sha256 `293c6c9490f0...`), the capture the
record's footing A/B was run on (e018 sections 018.2 and 018.4, the manifest's `record_ref`; the
paperholo segmenter found 25 pieces on it at 4800 dpi, 24 at 1600), and its second take
(`b0a9fd56b11b...`): the same scraps on the same Canon, chosen so that a joint, which is the
scanner's, must stand at one scan position in both. The scraps were placed anew for the second
take: the record's protocol scans "re-placed scans" (e018, line 54) and its closure names
"confetti batches 1/2/3, two placements each" (018.10, line 682); the survey's regions lie at
other angles in the two takes (the tilt lines below). Both 56128 x 40832 px (height x width),
8-bit grey, rebuilt by `unpack018.sh` with the release's `tools/unpack.sh` and the TIFF header
from its `headers/` folder; both `.jxl` and both rebuilt TIFFs equal `MANIFEST.tsv`. Decimated to
1600 dpi by e018's own tool
(`experiments/018-confetti-c3-play/decimate_scan.py --factor 3`, a 3 x 3 box mean;
`decimate018.sh`), 18709 x 13610 px (height x width), sha256:

    e018-confetti-canon-4800grey-1-dec3-1600.tiff          cd087916bf9fb241514d87353168741f0b976befd05610290c70aa73ce305af1
    e018-confetti-canon-4800grey-1-2ndtake-dec3-1600.tiff  527e96db65d4ae19f55ad827dd999088bf683e29647ca6c0116a81181f47ac53

The print: the record's protocol names the M281 over raw JetDirect 9100, PostScript
(`scripts/print_plane.sh`), the manifest the engine; the date and route of the print itself are
in no file. What the record measures of this print's geometry is smooth: a y-scale of -0.31 %
on a 47 mm piece, "M281 print-y-short class" (e018, lines 138 and 194), and the design puts the
M281's share of the geometry at smooth wander and anisotropic scale (`docs/DESIGN.md`, v0.4's
note); the record names no dropped line. So none are expected here, and every written line
would be counted suspect.

THE CODE. (h) the branch's HEAD deb93250 (no joint acceptance, the command's one way of working),
frozen by `git archive` under the session's scratchpad, `--workers 8` (`run_018.sh`, one run at
a time, a fifteen-minute stop that no run reached).

| capture, dpi | regions measured rows / cols of 17 | refused for the 24 px edge rows / cols | within 8 deg read / beyond | lines | joints rows / cols | comb columns matched (chance) | wall, peak RSS |
|---|---|---|---|---|---|---|---|
| take 1, 4800 | 3 / 1 | 11 / 9 | 3 of 6 / 1 of 11 | 0 | 2 / 45 | 1, -22.4 px (0.57) | 63 s, 4.8 GB |
| take 2, 4800 | 2 / 1 | 9 / 10 | 2 of 9 / 1 of 8 | 0 | 1 / 17 | 0 (0.22) | 64 s, 4.8 GB |
| take 1, 1600 | 7 / 8 | 0 / 0 | 6 of 6 / 2 of 11 | 0 | 82 / 49 | 2, -2.8 and -0.1 px (0.62) | 42 s, 1.2 GB |
| take 2, 1600 | 10 / 10 | 0 / 0 | 9 of 9 / 1 of 8 | 0 | 108 / 37 | 2, +3.3 and -0.4 px (0.47) | 48 s, 1.2 GB |

- AT 4800 DPI THE CELL IS AT THE EDGE OF THE SEARCH. The detector's period search ends at 24 px
  (`detect/_params.py`, `F0_PITCH_MAX_PX`), the declared cell. 20 of 34 region axes on take 1 and
  19 of 34 on take 2 are refused "device pitch ... px outside the detector's range [2.5, 24.0]
  px", reading 24.011 to 30.310 px (medians 24.086 to 24.455); 4 and 6 (take 1), 7 and 9 (take 2)
  of them lie within 1 % of 24 px, and all but one within the declared-pitch check's 15 %. The
  rest are the k-th power profile losing the lattice's phase (3 / 7 and 4 / 5) and, on take 2,
  three axes reading 17 px against 24. No region is measured on both axes. The cell these scans
  hold is over the edge: the decimations' measured axes read a median 24.070 / 24.090 px (take 1,
  rows / cols) and 24.077 / 24.085 px (take 2) at this dpi (their 1600 dpi pitch times 3). So at
  4800 an axis passes the range only by reading under 24 px, and every axis measured there is a
  suspect reading: on take 1 rows 23.891 to 23.997 px and cols 23.833 (r4), on take 2 rows 23.603
  and 23.999 and cols 20.836 (r13, 0.868 of the declared cell, 13 % under it: a misread of the
  lattice, in the summary line's "cell 23.801/20.836").
- AT 1600 DPI the range refuses nothing; the refusals are the declared-pitch check (7 / 7 and
  5 / 4, reading 14.65 to 18.19 px on take 1 and 5.65 to 19.24 on take 2, against 8) and the
  profile's phase (3 / 2 and 2 / 3), as on sheet J's scraps. The tilt as there (`tilt.py`, a crop
  of 64 cells, unchanged for sheet J's 8 px cell): every region within 8 degrees of square is
  measured on at least one axis (6 of 6, 9 of 9), of those beyond 2 of 11 and 1 of 8. Those
  beyond that were read have no trusted angle: their tilt reading peaks more than 10 % off the
  cell (take 1 r15 and r16, take 2 r15, at 1.22 to 1.25 cells; at 4800 take 1 r16 the same), at the
  ring's outer edge, where `tilt.py`'s doc says the crop peaked on something else. The one
  beyond read with its period on the cell is take 2's r13 at 4800 (41.9 degrees), the misread
  above.
- LINES: none written in any run; every measured axis reads "no schedule".
- JOINTS. Yardstick: the Canon's comb measured at 2400 dpi on sheet J's whole sheet, scaled by
  dpi / 2400, matched within one declared cell (24 px at 4800, 8 px at 1600); about 3.3 px lost a
  joint at 2400, so about 6.6 px at 4800 and 2.2 px at 1600. At 4800 every column joint of a
  file comes from one region (take 1 r4, 3.6 degrees, 23.833 px; take 2 r13, 41.9 degrees,
  20.836 px, the misread above, all 17), sizes 1.25 to 23.41 px
  (median 8.55) and 2.85 to 21.08 px (median 9.84), up to a whole cell: on take 1 one of 45 falls
  on the comb, 22.4 px from it, with 0.57 by chance; on take 2 none of 17. At 1600 the files hold
  49 and 37 column joints, 0.71 to 7.76 px (median 3.06) and 0.65 to 7.73 px (median 2.69); 2 fall
  on the comb in each take, at different columns (9105 and 10257; 4497 and 7953), as many as
  chance gives (0.62, 0.47). The row joints (82 and 108 at 1600, 2 and 1 at 4800) are not
  decided: the yardstick has no row comb, and the whole sheet J, which has no row joint on the
  same Canon, was scanned at 2400 dpi in colour, not in this 4800 grey mode.
- THE TWO TAKES. At 1600 dpi on the scan stretches both takes' measured regions cover, the column
  joints of take 1 (49) and take 2 (27) stand at one place within 8 px 4 times, 2.75 by chance,
  none of the 4 within 16 px of the comb; the row joints (78 and 84) 20 times, 10.72 by chance.
  Twice chance on rows: whether any of them is the scanner's is not decided here. At 4800 the
  takes share no covered column stretch.
- WHAT IT GIVES. The command takes e018 with `L:c3-r0550@2240x1536`. At 4800 dpi it is blind on
  most of it for the 24 px edge of its search; at 1600 it reads the scraps lying near square to
  the scanner and refuses the turned ones, as on sheet J. It writes no line (none expected),
  column joints that the comb and the second take do not bear out, and row joints that nothing
  here decides.
- THE OTHER CONFETTI OF THAT ERA in the release: 018b's c2 sheet, K `kcell-c2` (2 dots a cell,
  `e018b-c2-424e41a28257_manifest.json`), seven Canon 4800 grey confetti captures
  (`c2-confetti-canon-4800grey-{a,a-2nd,a-3rd,b,b-2nd,b-3rd,c}`) beside its whole sheet. The same
  way would take them: `L:c2-r0550@3328x2304` (K, k = 2) declares 16 px at 4800 dpi, inside the
  search, so no decimation is needed (e018's factor 3 would give a cell of 5.33 px). Not run.
  018b's c3 sheet has whole-sheet captures only.

The command lines, from the frozen tree's root (`command.txt` of each run):

    cd <tmp> && TMPDIR=scratch/sawtooth-confetti/tmp PYTHONPATH=src /usr/bin/time -l env/bin/python -P measure/sawtooth_confetti/run.py --records scratch/sawtooth-confetti/runs/e018-1-4800/h/regions.json -- scratch/sawtooth-confetti/captures/e018-confetti-canon-4800grey-1.tiff --dpi 4800 --format L:c3-r0550@2240x1536 --out scratch/sawtooth-confetti/runs/e018-1-4800/h --workers 8

and the same for `e018-1-2ndtake-4800` (`e018-confetti-canon-4800grey-1-2ndtake.tiff`), and for
`e018-1-1600` and `e018-1-2ndtake-1600` on the `-dec3-1600.tiff` decimations at `--dpi 1600`.
`tilt.py` was run on each, from scratch/sawtooth-confetti, with the
declared cell (24 at 4800, 8 at 1600):

    env/bin/python -I measure/sawtooth_confetti/tilt.py captures/e018-confetti-canon-4800grey-1.tiff runs/e018-1-4800/h/regions.json 24 runs/e018-1-4800/tilt.json

## Files

`unpack.sh` (rebuild and check the captures), `run_one.sh` (one run of one variant), `run_all.sh`
(every run after the first), `unpack018.sh`, `decimate018.sh` and `run_018.sh` (experiment
018's two captures, their decimations, one run of variant h; it runs the worktree's `run.py`,
which is HEAD's unchanged), `run.py` (the command with the records and the switch), `tilt.py`
(each region's lattice angle; beyond the track, reads the scan only), `score.py` (lines against a
planted list, joints against a comb, coverage, the merge rebuilt, the stretches two takes
cover), `tables.py` (everything below; the comb scaled to each capture's dpi; every measured region
axis with its pitch and tilt; the cell of a capture's decimation;
it finds the sims' line lists as the suite does and scores them only where their sha256 is the
suite's frozen one), `test_score.py` (`PYTHONPATH=src:. env/bin/python -m pytest
measure/sawtooth_confetti -n 0 -q`).

`tilt.py` was run once per real capture on a run's region boxes (the same boxes in every
variant; the line was not logged at the time and is written here after it), from
scratch/sawtooth-confetti:

    env/bin/python -I measure/sawtooth_confetti/tilt.py captures/J-confetti-canon-2400rgb-3a.tiff runs/J-3a/b/regions.json 8 runs/J-3a/tilt.json

and the same for 6a and `J-whole-canon-2400rgb-a` into `runs/J-6a/` and `runs/J-whole-a/`.

The tables: from the worktree root, `PYTHONPATH=src:. env/bin/python -m
measure.sawtooth_confetti.tables`.

## tables.py's output

### J-3a

**a** (wall 598 s, peak RSS 2.7 GB, exit 0)

`J-confetti-canon-2400rgb-3a.tiff: rows 0 lines 0 joints, cols 0 lines 0 joints; cell 8.048/8.045 px against 8.000 declared; implied dpi 2414.4/2413.5 (declared 2400); refused rows 15.902 px (dpi 4770.5); refused cols 15.794 px (dpi 4738.3); wrote scratch/sawtooth-confetti/runs/J-3a/a/J-confetti-canon-2400rgb-3a.sawtooth.json`

- survey regions 107; the detector measured the region (both axes) on 17
- rows: measured 18, verdicts no schedule 91, refused 16; in the file {'left out': 89, 'measured': 18}; lines 0 in 0 regions
  - not measured x73: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x15: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: the capture (# x # px across x along) is smaller than a pass# band (# px)
  - the device pitch the 73 pitch refusals read: 12.33 to 19.30 px, median 15.90
- cols: measured 21, verdicts no schedule 90, refused 17; in the file {'left out': 86, 'measured': 21}; lines 0 in 0 regions
  - not measured x69: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x15: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: no lattice line: the plain line stands # times over its spectrum's median in the median pass# band, under #
  - not measured x1: the capture (# x # px across x along) is smaller than a pass# band (# px)
  - the device pitch the 69 pitch refusals read: 11.47 to 19.01 px, median 15.79
- tilt of the regions' lattice: 0 to 3 deg: 11 regions, 10 measured; 3 to 8 deg: 11 regions, 10 measured (1 of them with a tilt period off the cell by more than 10%: angle not the lattice's); 8 to 45 deg: 85 regions, 2 measured (2 of them with a tilt period off the cell by more than 10%: angle not the lattice's)
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r6 rows 8.115 px (1.014) 0 joints, tilt 1.8 deg period 1.00; r6 cols 8.022 px (1.003) 0 joints, tilt 1.8 deg period 1.00; r14 rows 8.045 px (1.006) 0 joints, tilt 7.5 deg period 1.20!; r14 cols 8.036 px (1.005) 0 joints, tilt 7.5 deg period 1.20!; r24 rows 8.043 px (1.005) 0 joints, tilt 0.0 deg period 1.00; r24 cols 8.024 px (1.003) 0 joints, tilt 0.0 deg period 1.00; r30 rows 8.018 px (1.002) 0 joints, tilt 0.0 deg period 1.00; r30 cols 8.012 px (1.001) 0 joints, tilt 0.0 deg period 1.00; r31 rows 8.017 px (1.002) 0 joints, tilt 5.4 deg period 1.01; r31 cols 8.068 px (1.009) 0 joints, tilt 5.4 deg period 1.01; r36 rows 8.015 px (1.002) 0 joints, tilt 4.5 deg period 1.00; r36 cols 8.148 px (1.019) 0 joints, tilt 4.5 deg period 1.00; r41 rows 8.085 px (1.011) 0 joints, tilt 4.5 deg period 1.00; r41 cols 8.042 px (1.005) 0 joints, tilt 4.5 deg period 1.00; r45 rows 8.092 px (1.011) 0 joints, tilt 32.8 deg period 1.20!; r45 cols 8.064 px (1.008) 0 joints, tilt 32.8 deg period 1.20!; r51 rows 8.028 px (1.003) 0 joints, tilt 0.0 deg period 1.00; r51 cols 8.017 px (1.002) 0 joints, tilt 0.0 deg period 1.00; r56 rows 8.034 px (1.004) 0 joints, tilt 0.9 deg period 1.00; r56 cols 8.011 px (1.001) 0 joints, tilt 0.9 deg period 1.00; r59 rows 8.051 px (1.006) 0 joints, tilt 6.2 deg period 0.99; r59 cols 8.056 px (1.007) 0 joints, tilt 6.2 deg period 0.99; r61 cols 8.092 px (1.012) 0 joints, tilt 7.2 deg period 1.01; r64 rows 8.058 px (1.007) 0 joints, tilt 1.8 deg period 1.00; r64 cols 8.049 px (1.006) 0 joints, tilt 1.8 deg period 1.00; r76 rows 8.018 px (1.002) 0 joints, tilt 4.5 deg period 1.00; r76 cols 8.034 px (1.004) 0 joints, tilt 4.5 deg period 1.00; r82 rows 8.112 px (1.014) 0 joints, tilt 4.5 deg period 1.01; r82 cols 8.045 px (1.006) 0 joints, tilt 4.5 deg period 1.01; r87 cols 8.058 px (1.007) 0 joints, tilt 2.8 deg period 1.02; r89 cols 8.050 px (1.006) 0 joints, tilt 5.4 deg period 1.09; r97 rows 7.965 px (0.996) 0 joints, tilt 0.9 deg period 1.00; r97 cols 8.024 px (1.003) 0 joints, tilt 0.9 deg period 1.00; r99 rows 8.078 px (1.010) 0 joints, tilt 2.7 deg period 1.00; r99 cols 8.039 px (1.005) 0 joints, tilt 2.7 deg period 1.00; r101 rows 8.103 px (1.013) 0 joints, tilt 6.3 deg period 1.01; r104 cols 8.723 px (1.090) 0 joints, tilt 14.9 deg period 1.22!; r106 rows 8.085 px (1.011) 0 joints, tilt 0.0 deg period 1.02; r106 cols 8.051 px (1.006) 0 joints, tilt 0.0 deg period 1.02
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 0, read by the regions 0

**b** (wall 277 s, peak RSS 3.7 GB, exit 0)

`J-confetti-canon-2400rgb-3a.tiff: rows 0 lines 90 joints, cols 0 lines 83 joints; cell 8.048/8.045 px against 8.000 declared; implied dpi 2414.4/2413.5 (declared 2400); refused rows 15.902 px (dpi 4770.5); refused cols 15.794 px (dpi 4738.3); wrote scratch/sawtooth-confetti/runs/J-3a/b/J-confetti-canon-2400rgb-3a.sawtooth.json`

- survey regions 107; the detector measured the region (both axes) on 17
- rows: measured 18, verdicts no schedule 91, refused 16; in the file {'left out': 89, 'measured': 18}; lines 0 in 0 regions
  - not measured x73: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x15: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: the capture (# x # px across x along) is smaller than a pass# band (# px)
  - the device pitch the 73 pitch refusals read: 12.33 to 19.30 px, median 15.90
- cols: measured 21, verdicts no schedule 90, refused 17; in the file {'left out': 86, 'measured': 21}; lines 0 in 0 regions
  - not measured x69: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x15: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: no lattice line: the plain line stands # times over its spectrum's median in the median pass# band, under #
  - not measured x1: the capture (# x # px across x along) is smaller than a pass# band (# px)
  - the device pitch the 69 pitch refusals read: 11.47 to 19.01 px, median 15.79
- tilt of the regions' lattice: 0 to 3 deg: 11 regions, 10 measured; 3 to 8 deg: 11 regions, 10 measured (1 of them with a tilt period off the cell by more than 10%: angle not the lattice's); 8 to 45 deg: 85 regions, 2 measured (2 of them with a tilt period off the cell by more than 10%: angle not the lattice's)
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r6 rows 8.115 px (1.014) 1 joints, tilt 1.8 deg period 1.00; r6 cols 8.022 px (1.003) 35 joints, tilt 1.8 deg period 1.00; r14 rows 8.045 px (1.006) 34 joints, tilt 7.5 deg period 1.20!; r14 cols 8.036 px (1.005) 20 joints, tilt 7.5 deg period 1.20!; r24 rows 8.043 px (1.005) 0 joints, tilt 0.0 deg period 1.00; r24 cols 8.024 px (1.003) 0 joints, tilt 0.0 deg period 1.00; r30 rows 8.018 px (1.002) 1 joints, tilt 0.0 deg period 1.00; r30 cols 8.012 px (1.001) 0 joints, tilt 0.0 deg period 1.00; r31 rows 8.017 px (1.002) 18 joints, tilt 5.4 deg period 1.01; r31 cols 8.068 px (1.009) 13 joints, tilt 5.4 deg period 1.01; r36 rows 8.015 px (1.002) 19 joints, tilt 4.5 deg period 1.00; r36 cols 8.148 px (1.019) 10 joints, tilt 4.5 deg period 1.00; r41 rows 8.085 px (1.011) 3 joints, tilt 4.5 deg period 1.00; r41 cols 8.042 px (1.005) 17 joints, tilt 4.5 deg period 1.00; r45 rows 8.092 px (1.011) 23 joints, tilt 32.8 deg period 1.20!; r45 cols 8.064 px (1.008) 11 joints, tilt 32.8 deg period 1.20!; r51 rows 8.028 px (1.003) 0 joints, tilt 0.0 deg period 1.00; r51 cols 8.017 px (1.002) 0 joints, tilt 0.0 deg period 1.00; r56 rows 8.034 px (1.004) 0 joints, tilt 0.9 deg period 1.00; r56 cols 8.011 px (1.001) 0 joints, tilt 0.9 deg period 1.00; r59 rows 8.051 px (1.006) 9 joints, tilt 6.2 deg period 0.99; r59 cols 8.056 px (1.007) 19 joints, tilt 6.2 deg period 0.99; r61 cols 8.092 px (1.012) 18 joints, tilt 7.2 deg period 1.01; r64 rows 8.058 px (1.007) 0 joints, tilt 1.8 deg period 1.00; r64 cols 8.049 px (1.006) 0 joints, tilt 1.8 deg period 1.00; r76 rows 8.018 px (1.002) 7 joints, tilt 4.5 deg period 1.00; r76 cols 8.034 px (1.004) 22 joints, tilt 4.5 deg period 1.00; r82 rows 8.112 px (1.014) 4 joints, tilt 4.5 deg period 1.01; r82 cols 8.045 px (1.006) 14 joints, tilt 4.5 deg period 1.01; r87 cols 8.058 px (1.007) 26 joints, tilt 2.8 deg period 1.02; r89 cols 8.050 px (1.006) 35 joints, tilt 5.4 deg period 1.09; r97 rows 7.965 px (0.996) 0 joints, tilt 0.9 deg period 1.00; r97 cols 8.024 px (1.003) 0 joints, tilt 0.9 deg period 1.00; r99 rows 8.078 px (1.010) 15 joints, tilt 2.7 deg period 1.00; r99 cols 8.039 px (1.005) 3 joints, tilt 2.7 deg period 1.00; r101 rows 8.103 px (1.013) 11 joints, tilt 6.3 deg period 1.01; r104 cols 8.723 px (1.090) 8 joints, tilt 14.9 deg period 1.22!; r106 rows 8.085 px (1.011) 0 joints, tilt 0.0 deg period 1.02; r106 cols 8.051 px (1.006) 0 joints, tilt 0.0 deg period 1.02
- joints rows (scan y): file 90, read by the regions 145: sizes +1.09 to +7.14 px, median +3.28
  - the merge rebuilt on the records: 139 places read by the regions, 90 written (the file's joints exactly), 49 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 32, 2: 17)
- joints cols (scan x): file 83, read by the regions 251: sizes +0.52 to +8.25 px, median +3.30
  - the merge rebuilt on the records: 232 places read by the regions, 83 written (the file's joints exactly), 149 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 87, 2: 48, 3: 14)

**c** (wall 254 s, peak RSS 3.7 GB, exit 0)

`J-confetti-canon-2400rgb-3a.tiff: rows 0 lines 173 joints, cols 0 lines 146 joints; cell 8.048/8.045 px against 8.000 declared; implied dpi 2414.4/2413.5 (declared 2400); refused rows 15.902 px (dpi 4770.5); refused cols 15.794 px (dpi 4738.3); wrote scratch/sawtooth-confetti/runs/J-3a/c/J-confetti-canon-2400rgb-3a.sawtooth.json`

- survey regions 107; the detector measured the region (both axes) on 17
- rows: measured 18, verdicts no schedule 91, refused 16; in the file {'left out': 89, 'measured': 18}; lines 0 in 0 regions
  - not measured x73: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x15: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: the capture (# x # px across x along) is smaller than a pass# band (# px)
  - the device pitch the 73 pitch refusals read: 12.33 to 19.30 px, median 15.90
- cols: measured 21, verdicts no schedule 90, refused 17; in the file {'left out': 86, 'measured': 21}; lines 0 in 0 regions
  - not measured x69: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x15: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: no lattice line: the plain line stands # times over its spectrum's median in the median pass# band, under #
  - not measured x1: the capture (# x # px across x along) is smaller than a pass# band (# px)
  - the device pitch the 69 pitch refusals read: 11.47 to 19.01 px, median 15.79
- tilt of the regions' lattice: 0 to 3 deg: 11 regions, 10 measured; 3 to 8 deg: 11 regions, 10 measured (1 of them with a tilt period off the cell by more than 10%: angle not the lattice's); 8 to 45 deg: 85 regions, 2 measured (2 of them with a tilt period off the cell by more than 10%: angle not the lattice's)
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r6 rows 8.115 px (1.014) 2 joints, tilt 1.8 deg period 1.00; r6 cols 8.022 px (1.003) 67 joints, tilt 1.8 deg period 1.00; r14 rows 8.045 px (1.006) 67 joints, tilt 7.5 deg period 1.20!; r14 cols 8.036 px (1.005) 43 joints, tilt 7.5 deg period 1.20!; r24 rows 8.043 px (1.005) 0 joints, tilt 0.0 deg period 1.00; r24 cols 8.024 px (1.003) 0 joints, tilt 0.0 deg period 1.00; r30 rows 8.018 px (1.002) 2 joints, tilt 0.0 deg period 1.00; r30 cols 8.012 px (1.001) 0 joints, tilt 0.0 deg period 1.00; r31 rows 8.017 px (1.002) 37 joints, tilt 5.4 deg period 1.01; r31 cols 8.068 px (1.009) 35 joints, tilt 5.4 deg period 1.01; r36 rows 8.015 px (1.002) 39 joints, tilt 4.5 deg period 1.00; r36 cols 8.148 px (1.019) 24 joints, tilt 4.5 deg period 1.00; r41 rows 8.085 px (1.011) 16 joints, tilt 4.5 deg period 1.00; r41 cols 8.042 px (1.005) 36 joints, tilt 4.5 deg period 1.00; r45 rows 8.092 px (1.011) 40 joints, tilt 32.8 deg period 1.20!; r45 cols 8.064 px (1.008) 19 joints, tilt 32.8 deg period 1.20!; r51 rows 8.028 px (1.003) 0 joints, tilt 0.0 deg period 1.00; r51 cols 8.017 px (1.002) 0 joints, tilt 0.0 deg period 1.00; r56 rows 8.034 px (1.004) 0 joints, tilt 0.9 deg period 1.00; r56 cols 8.011 px (1.001) 0 joints, tilt 0.9 deg period 1.00; r59 rows 8.051 px (1.006) 21 joints, tilt 6.2 deg period 0.99; r59 cols 8.056 px (1.007) 24 joints, tilt 6.2 deg period 0.99; r61 cols 8.092 px (1.012) 22 joints, tilt 7.2 deg period 1.01; r64 rows 8.058 px (1.007) 0 joints, tilt 1.8 deg period 1.00; r64 cols 8.049 px (1.006) 0 joints, tilt 1.8 deg period 1.00; r76 rows 8.018 px (1.002) 12 joints, tilt 4.5 deg period 1.00; r76 cols 8.034 px (1.004) 24 joints, tilt 4.5 deg period 1.00; r82 rows 8.112 px (1.014) 6 joints, tilt 4.5 deg period 1.01; r82 cols 8.045 px (1.006) 19 joints, tilt 4.5 deg period 1.01; r87 cols 8.058 px (1.007) 28 joints, tilt 2.8 deg period 1.02; r89 cols 8.050 px (1.006) 43 joints, tilt 5.4 deg period 1.09; r97 rows 7.965 px (0.996) 0 joints, tilt 0.9 deg period 1.00; r97 cols 8.024 px (1.003) 0 joints, tilt 0.9 deg period 1.00; r99 rows 8.078 px (1.010) 17 joints, tilt 2.7 deg period 1.00; r99 cols 8.039 px (1.005) 4 joints, tilt 2.7 deg period 1.00; r101 rows 8.103 px (1.013) 14 joints, tilt 6.3 deg period 1.01; r104 cols 8.723 px (1.090) 8 joints, tilt 14.9 deg period 1.22!; r106 rows 8.085 px (1.011) 0 joints, tilt 0.0 deg period 1.02; r106 cols 8.051 px (1.006) 0 joints, tilt 0.0 deg period 1.02
- joints rows (scan y): file 173, read by the regions 273: sizes +0.51 to +7.93 px, median +3.81
  - the merge rebuilt on the records: 260 places read by the regions, 173 written (the file's joints exactly), 87 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 52, 2: 35)
- joints cols (scan x): file 146, read by the regions 396: sizes +0.52 to +8.25 px, median +3.67
  - the merge rebuilt on the records: 350 places read by the regions, 146 written (the file's joints exactly), 204 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 119, 2: 68, 3: 17)
- the acceptance (switched off) judged 2337 scan-frame candidates; it would have refused 999

Column joints against the Canon comb (regions: covered / read a joint within 8 px / the file's joint, offset px):

| comb x | spanned | a: covered / read / file | b: covered / read / file | c: covered / read / file |
|---|---|---|---|---|
| 1562 | 8 | ? / 0 / - | 1 / 1 / -7.2 | 1 / 1 / -7.2 |
| 3289 | 12 | ? / 0 / - | 3 / 0 / - | 3 / 0 / - |
| 5018 | 11 | ? / 0 / - | 2 / 1 / - | 2 / 1 / - |
| 6746 | 15 | ? / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 8473 | 14 | ? / 0 / - | 1 / 0 / - | 1 / 0 / - |
| 10203 | 15 | ? / 0 / - | 1 / 1 / -8.0 | 1 / 1 / -8.0 |
| 11930 | 11 | ? / 0 / - | 3 / 1 / - | 3 / 2 / - |
| 13658 | 13 | ? / 0 / - | 1 / 0 / - | 1 / 0 / - |
| 15385 | 14 | ? / 0 / - | 1 / 0 / - | 1 / 0 / - |
| 17114 | 13 | ? / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 18844 | 10 | ? / 0 / - | 2 / 0 / - | 2 / 0 / - |

(? : the records name no field, main's tree where its joints' pass never ran: coverage unknown, not zero.)

a: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 0 column joints strewn evenly over the 20416 px: 0.00
a: of the file's 0 column joints, 0 stand where at most one region covers the position, 0 where two or more do
a: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

b: comb columns no measured region covers: 6746, 17114
b: places the merge vetoed within 16 px of a comb column: 5002.6 (read by r104; covered unread by r76), 5020.0 (read by r104; covered unread by r76), 11937.9 (read by r82; covered unread by r6, r31), 18835.4 (read by r36; covered unread by r45)
b: near miss at 5018 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r104 5002.6, r104 5020.0
b: near miss at 11930 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r82 11937.9
b: near miss at 15385 (within 16 px, outside 8): file joint 15397.8 (+12.8); the regions' readings (by edge) r89 15398.3
b: near miss at 18844 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r36 18835.4
b: file column joints off the comb: 81; comb columns a joint would match by chance, were the file's 83 column joints strewn evenly over the 20416 px: 0.69
b: of the file's 83 column joints, 65 stand where at most one region covers the position, 18 where two or more do
b: the regions' own column joints pooled by scan x: 18 places read by two or more regions, 0 of them within 16 px of a comb column

c: comb columns no measured region covers: 6746, 17114
c: places the merge vetoed within 16 px of a comb column: 5002.6 (read by r104; covered unread by r76), 5020.0 (read by r104; covered unread by r76)
c: near miss at 5018 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r104 5002.6, r104 5020.0
c: near miss at 11930 (within 16 px, outside 8): file joint 11938.6 (+8.6); the regions' readings (by edge) r31 11934.6, r82 11937.9, r6 11939.1
c: near miss at 15385 (within 16 px, outside 8): file joint 15397.8 (+12.8); the regions' readings (by edge) r89 15398.3
c: near miss at 18844 (within 16 px, outside 8): file joint 18834.9 (-9.1); the regions' readings (by edge) r45 18831.9, r36 18835.4
c: file column joints off the comb: 144; comb columns a joint would match by chance, were the file's 146 column joints strewn evenly over the 20416 px: 1.19
c: of the file's 146 column joints, 111 stand where at most one region covers the position, 35 where two or more do
c: the regions' own column joints pooled by scan x: 35 places read by two or more regions, 2 of them within 16 px of a comb column (11937.9 by 3, 18833.6 by 2)

### J-6a

**a** (wall 151 s, peak RSS 3.0 GB, exit 0)

`J-confetti-canon-2400rgb-6a.tiff: rows 0 lines 0 joints, cols 0 lines 0 joints; cell -/- px against 8.000 declared; implied dpi -/- (declared 2400); refused rows 15.164 px (dpi 4549.2); refused cols 16.045 px (dpi 4813.4); wrote scratch/sawtooth-confetti/runs/J-6a/a/J-confetti-canon-2400rgb-6a.sawtooth.json`

- survey regions 12; the detector measured the region (both axes) on 0
- rows: measured 0, verdicts no schedule 9, refused 3; in the file {'left out': 12}; lines 0 in 0 regions
  - not measured x9: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x3: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 9 pitch refusals read: 14.00 to 16.47 px, median 15.16
- cols: measured 0, verdicts no schedule 10, refused 2; in the file {'left out': 12}; lines 0 in 0 regions
  - not measured x10: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x2: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 10 pitch refusals read: 15.03 to 17.05 px, median 16.04
- tilt of the regions' lattice: 0 to 3 deg: 0 regions, 0 measured; 3 to 8 deg: 1 regions, 0 measured; 8 to 45 deg: 11 regions, 0 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): none
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 0, read by the regions 0

**b** (wall 77 s, peak RSS 3.0 GB, exit 0)

`J-confetti-canon-2400rgb-6a.tiff: rows 0 lines 0 joints, cols 0 lines 0 joints; cell -/- px against 8.000 declared; implied dpi -/- (declared 2400); refused rows 15.164 px (dpi 4549.2); refused cols 16.045 px (dpi 4813.4); wrote scratch/sawtooth-confetti/runs/J-6a/b/J-confetti-canon-2400rgb-6a.sawtooth.json`

- survey regions 12; the detector measured the region (both axes) on 0
- rows: measured 0, verdicts no schedule 9, refused 3; in the file {'left out': 12}; lines 0 in 0 regions
  - not measured x9: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x3: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 9 pitch refusals read: 14.00 to 16.47 px, median 15.16
- cols: measured 0, verdicts no schedule 10, refused 2; in the file {'left out': 12}; lines 0 in 0 regions
  - not measured x10: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x2: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 10 pitch refusals read: 15.03 to 17.05 px, median 16.04
- tilt of the regions' lattice: 0 to 3 deg: 0 regions, 0 measured; 3 to 8 deg: 1 regions, 0 measured; 8 to 45 deg: 11 regions, 0 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): none
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 0, read by the regions 0

**c** (wall 107 s, peak RSS 3.0 GB, exit 0)

`J-confetti-canon-2400rgb-6a.tiff: rows 0 lines 0 joints, cols 0 lines 0 joints; cell -/- px against 8.000 declared; implied dpi -/- (declared 2400); refused rows 15.164 px (dpi 4549.2); refused cols 16.045 px (dpi 4813.4); wrote scratch/sawtooth-confetti/runs/J-6a/c/J-confetti-canon-2400rgb-6a.sawtooth.json`

- survey regions 12; the detector measured the region (both axes) on 0
- rows: measured 0, verdicts no schedule 9, refused 3; in the file {'left out': 12}; lines 0 in 0 regions
  - not measured x9: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x3: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 9 pitch refusals read: 14.00 to 16.47 px, median 15.16
- cols: measured 0, verdicts no schedule 10, refused 2; in the file {'left out': 12}; lines 0 in 0 regions
  - not measured x10: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x2: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 10 pitch refusals read: 15.03 to 17.05 px, median 16.04
- tilt of the regions' lattice: 0 to 3 deg: 0 regions, 0 measured; 3 to 8 deg: 1 regions, 0 measured; 8 to 45 deg: 11 regions, 0 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): none
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 0, read by the regions 0
- the acceptance (switched off) judged 377 scan-frame candidates; it would have refused 204

Column joints against the Canon comb (regions: covered / read a joint within 8 px / the file's joint, offset px):

| comb x | spanned | a: covered / read / file | b: covered / read / file | c: covered / read / file |
|---|---|---|---|---|
| 1562 | 3 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 3289 | 5 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 5018 | 4 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 6746 | 4 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 8473 | 4 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 10203 | 4 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 11930 | 3 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 13658 | 2 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 15385 | 0 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 17114 | 0 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |
| 18844 | 0 | 0 / 0 / - | 0 / 0 / - | 0 / 0 / - |

a: comb columns no measured region covers: 1562, 3289, 5018, 6746, 8473, 10203, 11930, 13658, 15385, 17114, 18844
a: places the merge vetoed within 16 px of a comb column: none
a: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 0 column joints strewn evenly over the 20416 px: 0.00
a: of the file's 0 column joints, 0 stand where at most one region covers the position, 0 where two or more do
a: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

b: comb columns no measured region covers: 1562, 3289, 5018, 6746, 8473, 10203, 11930, 13658, 15385, 17114, 18844
b: places the merge vetoed within 16 px of a comb column: none
b: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 0 column joints strewn evenly over the 20416 px: 0.00
b: of the file's 0 column joints, 0 stand where at most one region covers the position, 0 where two or more do
b: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

c: comb columns no measured region covers: 1562, 3289, 5018, 6746, 8473, 10203, 11930, 13658, 15385, 17114, 18844
c: places the merge vetoed within 16 px of a comb column: none
c: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 0 column joints strewn evenly over the 20416 px: 0.00
c: of the file's 0 column joints, 0 stand where at most one region covers the position, 0 where two or more do
c: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

### J-whole-a

**a** (wall 47 s, peak RSS 2.6 GB, exit 0)

`J-whole-canon-2400rgb-a.tiff: rows 0 lines 0 joints, cols 0 lines 0 joints; cell 8.004/8.011 px against 8.000 declared; implied dpi 2401.1/2403.3 (declared 2400); wrote scratch/sawtooth-confetti/runs/J-whole-a/a/J-whole-canon-2400rgb-a.sawtooth.json`

- survey regions 1; the detector measured the region (both axes) on 1
- rows: measured 1, verdicts no schedule 1; in the file {'measured': 1}; lines 0 in 0 regions
- cols: measured 1, verdicts no schedule 1; in the file {'measured': 1}; lines 0 in 0 regions
- tilt of the regions' lattice: 0 to 3 deg: 1 regions, 1 measured; 3 to 8 deg: 0 regions, 0 measured; 8 to 45 deg: 0 regions, 0 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r0 rows 8.004 px (1.000) 0 joints, tilt 0.0 deg period 1.00; r0 cols 8.011 px (1.001) 0 joints, tilt 0.0 deg period 1.00
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 0, read by the regions 0

**b** (wall 174 s, peak RSS 6.3 GB, exit 0)

`J-whole-canon-2400rgb-a.tiff: rows 0 lines 0 joints, cols 0 lines 5 joints; cell 8.004/8.011 px against 8.000 declared; implied dpi 2401.1/2403.3 (declared 2400); wrote scratch/sawtooth-confetti/runs/J-whole-a/b/J-whole-canon-2400rgb-a.sawtooth.json`

- survey regions 1; the detector measured the region (both axes) on 1
- rows: measured 1, verdicts no schedule 1; in the file {'measured': 1}; lines 0 in 0 regions
- cols: measured 1, verdicts no schedule 1; in the file {'measured': 1}; lines 0 in 0 regions
- tilt of the regions' lattice: 0 to 3 deg: 1 regions, 1 measured; 3 to 8 deg: 0 regions, 0 measured; 8 to 45 deg: 0 regions, 0 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r0 rows 8.004 px (1.000) 0 joints, tilt 0.0 deg period 1.00; r0 cols 8.011 px (1.001) 5 joints, tilt 0.0 deg period 1.00
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 5, read by the regions 5: 3286.7 (+3.55), 5016.1 (+3.50), 11926.2 (+3.27), 13653.6 (+3.08), 17111.8 (+3.48)
  - the merge rebuilt on the records: 5 places read by the regions, 5 written (the file's joints exactly), 0 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: none)

**c** (wall 78 s, peak RSS 6.3 GB, exit 0)

`J-whole-canon-2400rgb-a.tiff: rows 0 lines 0 joints, cols 0 lines 10 joints; cell 8.004/8.011 px against 8.000 declared; implied dpi 2401.1/2403.3 (declared 2400); wrote scratch/sawtooth-confetti/runs/J-whole-a/c/J-whole-canon-2400rgb-a.sawtooth.json`

- survey regions 1; the detector measured the region (both axes) on 1
- rows: measured 1, verdicts no schedule 1; in the file {'measured': 1}; lines 0 in 0 regions
- cols: measured 1, verdicts no schedule 1; in the file {'measured': 1}; lines 0 in 0 regions
- tilt of the regions' lattice: 0 to 3 deg: 1 regions, 1 measured; 3 to 8 deg: 0 regions, 0 measured; 8 to 45 deg: 0 regions, 0 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r0 rows 8.004 px (1.000) 0 joints, tilt 0.0 deg period 1.00; r0 cols 8.011 px (1.001) 10 joints, tilt 0.0 deg period 1.00
- joints rows (scan y): file 0, read by the regions 0
- joints cols (scan x): file 10, read by the regions 10: 3286.7 (+3.55), 5016.1 (+3.50), 6743.2 (+2.89), 8471.5 (+3.73), 10200.1 (+2.93), 11926.2 (+3.27), 13653.6 (+3.08), 15380.2 (+3.42), 17111.8 (+3.48), 18838.1 (+3.47)
  - the merge rebuilt on the records: 10 places read by the regions, 10 written (the file's joints exactly), 0 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: none)
- the acceptance (switched off) judged 10 scan-frame candidates; it would have refused 5

Column joints against the Canon comb (regions: covered / read a joint within 8 px / the file's joint, offset px):

| comb x | spanned | a: covered / read / file | b: covered / read / file | c: covered / read / file |
|---|---|---|---|---|
| 1562 | 1 | ? / 0 / - | 1 / 0 / - | 1 / 0 / - |
| 3289 | 1 | ? / 0 / - | 1 / 1 / -2.3 | 1 / 1 / -2.3 |
| 5018 | 1 | ? / 0 / - | 1 / 1 / -1.9 | 1 / 1 / -1.9 |
| 6746 | 1 | ? / 0 / - | 1 / 0 / - | 1 / 1 / -2.8 |
| 8473 | 1 | ? / 0 / - | 1 / 0 / - | 1 / 1 / -1.5 |
| 10203 | 1 | ? / 0 / - | 1 / 0 / - | 1 / 1 / -2.9 |
| 11930 | 1 | ? / 0 / - | 1 / 1 / -3.8 | 1 / 1 / -3.8 |
| 13658 | 1 | ? / 0 / - | 1 / 1 / -4.4 | 1 / 1 / -4.4 |
| 15385 | 1 | ? / 0 / - | 1 / 0 / - | 1 / 1 / -4.8 |
| 17114 | 1 | ? / 0 / - | 1 / 1 / -2.2 | 1 / 1 / -2.2 |
| 18844 | 1 | ? / 0 / - | 1 / 0 / - | 1 / 1 / -5.9 |

(? : the records name no field, main's tree where its joints' pass never ran: coverage unknown, not zero.)

a: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 0 column joints strewn evenly over the 20416 px: 0.00
a: of the file's 0 column joints, 0 stand where at most one region covers the position, 0 where two or more do
a: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

b: comb columns no measured region covers: none
b: places the merge vetoed within 16 px of a comb column: none
b: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 5 column joints strewn evenly over the 20416 px: 0.04
b: of the file's 5 column joints, 5 stand where at most one region covers the position, 0 where two or more do
b: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

c: comb columns no measured region covers: none
c: places the merge vetoed within 16 px of a comb column: none
c: file column joints off the comb: 0; comb columns a joint would match by chance, were the file's 10 column joints strewn evenly over the 20416 px: 0.09
c: of the file's 10 column joints, 10 stand where at most one region covers the position, 0 where two or more do
c: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 16 px of a comb column

### e018-1-1600

**h** (wall 42 s, peak RSS 1.2 GB, exit 0)

`e018-confetti-canon-4800grey-1-dec3-1600.tiff: rows 0 lines 82 joints, cols 0 lines 49 joints; cell 8.023/8.030 px against 8.000 declared; implied dpi 1604.7/1606.0 (declared 1600); refused rows 16.236 px (dpi 3247.2); refused cols 17.841 px (dpi 3568.2); wrote scratch/sawtooth-confetti/runs/e018-1-1600/h/e018-confetti-canon-4800grey-1-dec3-1600.sawtooth.json`

- survey regions 17; the detector measured the region (both axes) on 7
- rows: measured 7, verdicts no schedule 14, refused 3; in the file {'measured': 7, 'left out': 10}; lines 0 in 0 regions
  - not measured x7: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x3: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 7 pitch refusals read: 14.65 to 17.26 px, median 16.24
- cols: measured 8, verdicts no schedule 15, refused 2; in the file {'measured': 8, 'left out': 9}; lines 0 in 0 regions
  - not measured x7: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x2: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 7 pitch refusals read: 17.16 to 18.19 px, median 17.84
- tilt of the regions' lattice: 0 to 3 deg: 3 regions, 3 measured; 3 to 8 deg: 3 regions, 3 measured; 8 to 45 deg: 11 regions, 2 measured (2 of them with a tilt period off the cell by more than 10%: angle not the lattice's)
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r0 rows 8.000 px (1.000) 0 joints, tilt 0.0 deg period 1.00; r0 cols 8.028 px (1.003) 2 joints, tilt 0.0 deg period 1.00; r4 rows 8.070 px (1.009) 45 joints, tilt 3.6 deg period 1.00; r4 cols 7.973 px (0.997) 36 joints, tilt 3.6 deg period 1.00; r7 cols 8.080 px (1.010) 27 joints, tilt 7.1 deg period 0.99; r9 rows 8.030 px (1.004) 30 joints, tilt 4.5 deg period 1.01; r9 cols 8.043 px (1.005) 25 joints, tilt 4.5 deg period 1.01; r11 rows 8.030 px (1.004) 62 joints, tilt 2.7 deg period 1.00; r11 cols 8.018 px (1.002) 14 joints, tilt 2.7 deg period 1.00; r12 rows 7.999 px (1.000) 1 joints, tilt 1.8 deg period 1.00; r12 cols 8.023 px (1.003) 0 joints, tilt 1.8 deg period 1.00; r15 rows 8.023 px (1.003) 18 joints, tilt 33.1 deg period 1.25!; r15 cols 8.033 px (1.004) 5 joints, tilt 33.1 deg period 1.25!; r16 rows 7.964 px (0.996) 4 joints, tilt 40.4 deg period 1.22!; r16 cols 8.048 px (1.006) 14 joints, tilt 40.4 deg period 1.22!
- joints rows (scan y): file 82, read by the regions 160: sizes +0.51 to +7.85 px, median +2.66
  - the merge rebuilt on the records: 145 places read by the regions, 82 written (the file's joints exactly), 63 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 16, 2: 47)
- joints cols (scan x): file 49, read by the regions 123: sizes +0.71 to +7.76 px, median +3.06
  - the merge rebuilt on the records: 116 places read by the regions, 49 written (the file's joints exactly), 67 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 66, 2: 1)

Column joints against the Canon comb, its 2400 dpi positions times 1600 / 2400 (regions: covered / read a joint within 8 px / the file's joint, offset px):

| comb x | spanned | h: covered / read / file |
|---|---|---|
| 1041 | 4 | 1 / 0 / - |
| 2193 | 2 | 0 / 0 / - |
| 3345 | 4 | 2 / 0 / - |
| 4497 | 2 | 1 / 0 / - |
| 5649 | 4 | 0 / 0 / - |
| 6802 | 4 | 2 / 1 / - |
| 7953 | 1 | 0 / 0 / - |
| 9105 | 4 | 2 / 2 / -2.8 |
| 10257 | 4 | 1 / 1 / -0.1 |
| 11409 | 2 | 0 / 0 / - |
| 12563 | 0 | 0 / 0 / - |

h: comb columns no measured region covers: 2193, 5649, 7953, 11409, 12563
h: places the merge vetoed within 16 px of a comb column: 3358.3 (read by r11; covered unread by r4), 6788.7 (read by r7; covered unread by r15), 6798.2 (read by r15; covered unread by r7)
h: near miss at 3345 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r11 3358.3
h: near miss at 6802 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r7 6788.7, r15 6798.2
h: file column joints off the comb: 47; comb columns a joint would match by chance, were the file's 49 column joints strewn evenly over the 13610 px: 0.62
h: of the file's 49 column joints, 42 stand where at most one region covers the position, 7 where two or more do
h: the regions' own column joints pooled by scan x: 7 places read by two or more regions, 1 of them within 16 px of a comb column (9104.7 by 2)

The two takes (e018-1-1600, e018-1-2ndtake-1600), variant h:

- joints rows (scan y): of the files' 82 and 108, 78 and 84 lie on the 9145 px both takes cover; at one place in both (within 8 px) 20, by chance 10.72
- joints cols (scan x): of the files' 49 and 37, 49 and 27 lie on the 7288 px both takes cover; at one place in both (within 8 px) 4, by chance 2.75 (2468.3 / 2464.7, 2621.7 / 2616.4, 4333.1 / 4328.7, 4533.4 / 4534.2)

### e018-1-2ndtake-1600

**h** (wall 48 s, peak RSS 1.2 GB, exit 0)

`e018-confetti-canon-4800grey-1-2ndtake-dec3-1600.tiff: rows 0 lines 108 joints, cols 0 lines 37 joints; cell 8.026/8.028 px against 8.000 declared; implied dpi 1605.2/1605.7 (declared 1600); refused rows 13.844 px (dpi 2768.8); refused cols 16.928 px (dpi 3385.6); wrote scratch/sawtooth-confetti/runs/e018-1-2ndtake-1600/h/e018-confetti-canon-4800grey-1-2ndtake-dec3-1600.sawtooth.json`

- survey regions 17; the detector measured the region (both axes) on 10
- rows: measured 10, verdicts no schedule 15, refused 2; in the file {'measured': 10, 'left out': 7}; lines 0 in 0 regions
  - not measured x5: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x2: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 5 pitch refusals read: 5.65 to 19.24 px, median 13.84
- cols: measured 10, verdicts no schedule 14, refused 3; in the file {'measured': 10, 'left out': 7}; lines 0 in 0 regions
  - not measured x4: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - not measured x3: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 4 pitch refusals read: 5.68 to 17.55 px, median 16.93
- tilt of the regions' lattice: 0 to 3 deg: 7 regions, 7 measured; 3 to 8 deg: 2 regions, 2 measured; 8 to 45 deg: 8 regions, 1 measured (1 of them with a tilt period off the cell by more than 10%: angle not the lattice's)
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r0 rows 8.022 px (1.003) 0 joints, tilt 0.9 deg period 1.00; r0 cols 8.028 px (1.004) 2 joints, tilt 0.9 deg period 1.00; r1 rows 7.994 px (0.999) 40 joints, tilt 6.1 deg period 0.98; r1 cols 8.075 px (1.009) 52 joints, tilt 6.1 deg period 0.98; r4 rows 8.061 px (1.008) 37 joints, tilt 4.5 deg period 1.00; r4 cols 8.010 px (1.001) 36 joints, tilt 4.5 deg period 1.00; r6 rows 7.867 px (0.983) 1 joints, tilt 0.0 deg period 1.00; r6 cols 8.032 px (1.004) 1 joints, tilt 0.0 deg period 1.00; r7 rows 8.053 px (1.007) 48 joints, tilt 2.7 deg period 1.00; r7 cols 8.024 px (1.003) 26 joints, tilt 2.7 deg period 1.00; r9 rows 8.073 px (1.009) 25 joints, tilt 2.7 deg period 1.01; r9 cols 8.027 px (1.003) 12 joints, tilt 2.7 deg period 1.01; r10 rows 7.999 px (1.000) 0 joints, tilt 0.9 deg period 1.00; r10 cols 8.059 px (1.007) 0 joints, tilt 0.9 deg period 1.00; r11 rows 8.025 px (1.003) 59 joints, tilt 2.7 deg period 1.00; r11 cols 8.032 px (1.004) 14 joints, tilt 2.7 deg period 1.00; r12 rows 8.026 px (1.003) 0 joints, tilt 0.9 deg period 1.00; r12 cols 8.029 px (1.004) 0 joints, tilt 0.9 deg period 1.00; r15 rows 8.036 px (1.004) 0 joints, tilt 42.6 deg period 1.24!; r15 cols 8.009 px (1.001) 0 joints, tilt 42.6 deg period 1.24!
- joints rows (scan y): file 108, read by the regions 210: sizes +0.65 to +8.17 px, median +3.20
  - the merge rebuilt on the records: 191 places read by the regions, 108 written (the file's joints exactly), 83 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 38, 2: 7, 3: 38)
- joints cols (scan x): file 37, read by the regions 143: sizes +0.65 to +7.73 px, median +2.69
  - the merge rebuilt on the records: 131 places read by the regions, 37 written (the file's joints exactly), 94 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 67, 2: 27)

Column joints against the Canon comb, its 2400 dpi positions times 1600 / 2400 (regions: covered / read a joint within 8 px / the file's joint, offset px):

| comb x | spanned | h: covered / read / file |
|---|---|---|
| 1041 | 3 | 2 / 1 / - |
| 2193 | 2 | 1 / 0 / - |
| 3345 | 4 | 3 / 2 / - |
| 4497 | 3 | 1 / 1 / +3.3 |
| 5649 | 3 | 2 / 0 / - |
| 6802 | 4 | 3 / 1 / - |
| 7953 | 2 | 1 / 1 / -0.4 |
| 9105 | 4 | 2 / 1 / - |
| 10257 | 4 | 2 / 0 / - |
| 11409 | 1 | 0 / 0 / - |
| 12563 | 0 | 0 / 0 / - |

h: comb columns no measured region covers: 11409, 12563
h: places the merge vetoed within 16 px of a comb column: 1042.8 (read by r1; covered unread by r12), 3330.4 (read by r11; covered unread by r1, r4), 3340.0 (read by r4; covered unread by r1, r11), 3352.5 (read by r11; covered unread by r1, r4), 9096.2 (read by r9; covered unread by r0), 9104.8 (read by r0; covered unread by r9)
h: near miss at 1041 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r1 1042.8
h: near miss at 3345 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r11 3330.4, r4 3340.0, r11 3352.5
h: near miss at 6802 (within 16 px, outside 8): file joint 6791.7 (-10.3); the regions' readings (by edge) r7 6792.2, r6 6799.8
h: near miss at 9105 (within 16 px, outside 8): file joint none; the regions' readings (by edge) r9 9096.2, r0 9104.8
h: file column joints off the comb: 35; comb columns a joint would match by chance, were the file's 37 column joints strewn evenly over the 13610 px: 0.47
h: of the file's 37 column joints, 27 stand where at most one region covers the position, 10 where two or more do
h: the regions' own column joints pooled by scan x: 10 places read by two or more regions, 1 of them within 16 px of a comb column (6796.0 by 2)

### e018-1-2ndtake-4800

**h** (wall 64 s, peak RSS 4.8 GB, exit 0)

`e018-confetti-canon-4800grey-1-2ndtake.tiff: rows 0 lines 1 joints, cols 0 lines 17 joints; cell 23.801/20.836 px against 24.000 declared; implied dpi 4760.2/4167.2 (declared 4800); refused rows 17.085 px (dpi 3417.0); refused cols 17.076 px (dpi 3415.1); wrote scratch/sawtooth-confetti/runs/e018-1-2ndtake-4800/h/e018-confetti-canon-4800grey-1-2ndtake.sawtooth.json`

- survey regions 17; the detector measured the region (both axes) on 0
- rows: measured 2, verdicts no schedule 4, refused 13; in the file {'left out': 15, 'measured': 2}; lines 0 in 0 regions
  - not measured x9: device pitch # px outside the detector's range [#, #] px
  - not measured x4: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x2: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - the device pitch the 2 pitch refusals read: 16.95 to 17.22 px, median 17.08
  - the device pitch the 9 range refusals read: 24.054 to 27.389 px, median 24.119; of them within 1% of the declared 24 px 7, within 15% (the declared-pitch check) 9
- cols: measured 1, verdicts no schedule 2, refused 15; in the file {'left out': 16, 'measured': 1}; lines 0 in 0 regions
  - not measured x10: device pitch # px outside the detector's range [#, #] px
  - not measured x5: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - not measured x1: the measured device pitch (# px) departs from the declared cell pitch (# px, the format's at the capture's dpi) by #, more than #
  - the device pitch the 1 pitch refusals read: 17.08 to 17.08 px, median 17.08
  - the device pitch the 10 range refusals read: 24.011 to 27.027 px, median 24.087; of them within 1% of the declared 24 px 9, within 15% (the declared-pitch check) 10
- tilt of the regions' lattice: 0 to 3 deg: 7 regions, 2 measured; 3 to 8 deg: 2 regions, 0 measured; 8 to 45 deg: 8 regions, 1 measured
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r6 rows 23.603 px (0.983) 1 joints, tilt 0.0 deg period 1.00; r10 rows 23.999 px (1.000) 0 joints, tilt 0.9 deg period 1.00; r13 cols 20.836 px (0.868) 17 joints, tilt 41.9 deg period 0.99
- the cell of the decimation (e018-1-2ndtake-1600: its measured axes' median device pitch times 3): rows 24.077 px (here measured 23.603, 23.999); cols 24.085 px (here measured 20.836); the detector's search ends at 24 px
- joints rows (scan y): file 1, read by the regions 1: 41728.1 (+6.16)
  - the merge rebuilt on the records: 1 places read by the regions, 1 written (the file's joints exactly), 0 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: none)
- joints cols (scan x): file 17, read by the regions 17: sizes +2.85 to +21.08 px, median +9.84
  - the merge rebuilt on the records: 17 places read by the regions, 17 written (the file's joints exactly), 0 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: none)

Column joints against the Canon comb, its 2400 dpi positions times 4800 / 2400 (regions: covered / read a joint within 24 px / the file's joint, offset px):

| comb x | spanned | h: covered / read / file |
|---|---|---|
| 3124 | 3 | 0 / 0 / - |
| 6578 | 2 | 0 / 0 / - |
| 10036 | 4 | 0 / 0 / - |
| 13492 | 3 | 0 / 0 / - |
| 16946 | 3 | 0 / 0 / - |
| 20406 | 4 | 0 / 0 / - |
| 23860 | 2 | 0 / 0 / - |
| 27316 | 4 | 0 / 0 / - |
| 30770 | 4 | 1 / 0 / - |
| 34228 | 1 | 0 / 0 / - |
| 37688 | 0 | 0 / 0 / - |

h: comb columns no measured region covers: 3124, 6578, 10036, 13492, 16946, 20406, 23860, 27316, 34228, 37688
h: places the merge vetoed within 48 px of a comb column: none
h: file column joints off the comb: 17; comb columns a joint would match by chance, were the file's 17 column joints strewn evenly over the 40832 px: 0.22
h: of the file's 17 column joints, 17 stand where at most one region covers the position, 0 where two or more do
h: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 48 px of a comb column

### e018-1-4800

**h** (wall 63 s, peak RSS 4.8 GB, exit 0)

`e018-confetti-canon-4800grey-1.tiff: rows 0 lines 2 joints, cols 0 lines 45 joints; cell 23.995/23.833 px against 24.000 declared; implied dpi 4798.9/4766.6 (declared 4800); wrote scratch/sawtooth-confetti/runs/e018-1-4800/h/e018-confetti-canon-4800grey-1.sawtooth.json`

- survey regions 17; the detector measured the region (both axes) on 0
- rows: measured 3, verdicts no schedule 3, refused 14; in the file {'measured': 3, 'left out': 14}; lines 0 in 0 regions
  - not measured x11: device pitch # px outside the detector's range [#, #] px
  - not measured x3: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 11 range refusals read: 24.059 to 30.310 px, median 24.455; of them within 1% of the declared 24 px 4, within 15% (the declared-pitch check) 10
- cols: measured 1, verdicts no schedule 1, refused 16; in the file {'left out': 16, 'measured': 1}; lines 0 in 0 regions
  - not measured x9: device pitch # px outside the detector's range [#, #] px
  - not measured x7: the k-th power profile does not hold the lattice's phase: its refinement left the plain line (# px) by # in the median pass# band (to # px), more than #
  - the device pitch the 9 range refusals read: 24.046 to 26.909 px, median 24.086; of them within 1% of the declared 24 px 6, within 15% (the declared-pitch check) 9
- tilt of the regions' lattice: 0 to 3 deg: 3 regions, 2 measured; 3 to 8 deg: 3 regions, 1 measured; 8 to 45 deg: 11 regions, 1 measured (1 of them with a tilt period off the cell by more than 10%: angle not the lattice's)
- measured region axes (device pitch, its ratio to the declared cell, the region's joints, its tilt and the tilt's period in cells): r0 rows 23.995 px (1.000) 1 joints, tilt 0.0 deg period 1.00; r4 cols 23.833 px (0.993) 45 joints, tilt 3.6 deg period 1.00; r12 rows 23.997 px (1.000) 1 joints, tilt 1.8 deg period 1.00; r16 rows 23.891 px (0.995) 9 joints, tilt 40.4 deg period 1.22!
- the cell of the decimation (e018-1-1600: its measured axes' median device pitch times 3): rows 24.070 px (here measured 23.891, 23.995, 23.997); cols 24.090 px (here measured 23.833); the detector's search ends at 24 px
- joints rows (scan y): file 2, read by the regions 11: 19109.6 (+5.58), 28877.0 (+6.19)
  - the merge rebuilt on the records: 11 places read by the regions, 2 written (the file's joints exactly), 9 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 9)
- joints cols (scan x): file 45, read by the regions 45: sizes +1.25 to +23.41 px, median +8.55
  - the merge rebuilt on the records: 45 places read by the regions, 45 written (the file's joints exactly), 0 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: none)

Column joints against the Canon comb, its 2400 dpi positions times 4800 / 2400 (regions: covered / read a joint within 24 px / the file's joint, offset px):

| comb x | spanned | h: covered / read / file |
|---|---|---|
| 3124 | 4 | 0 / 0 / - |
| 6578 | 2 | 0 / 0 / - |
| 10036 | 4 | 1 / 0 / - |
| 13492 | 2 | 1 / 1 / -22.4 |
| 16946 | 4 | 0 / 0 / - |
| 20406 | 4 | 0 / 0 / - |
| 23860 | 1 | 0 / 0 / - |
| 27316 | 4 | 0 / 0 / - |
| 30770 | 4 | 0 / 0 / - |
| 34228 | 2 | 0 / 0 / - |
| 37688 | 0 | 0 / 0 / - |

h: comb columns no measured region covers: 3124, 6578, 16946, 20406, 23860, 27316, 30770, 34228, 37688
h: places the merge vetoed within 48 px of a comb column: none
h: file column joints off the comb: 44; comb columns a joint would match by chance, were the file's 45 column joints strewn evenly over the 40832 px: 0.57
h: of the file's 45 column joints, 45 stand where at most one region covers the position, 0 where two or more do
h: the regions' own column joints pooled by scan x: 0 places read by two or more regions, 0 of them within 48 px of a comb column

The two takes (e018-1-4800, e018-1-2ndtake-4800), variant h:

- joints rows (scan y): of the files' 2 and 1, 1 and 0 lie on the 5706 px both takes cover; at one place in both (within 24 px) 0, by chance 0.00
- joints cols (scan x): of the files' 45 and 17, 0 and 0 lie on the 0 px both takes cover; at one place in both (within 24 px) 0, by chance 0.00

### sim-color-confetti

**a** (wall 25 s, peak RSS 0.5 GB, exit 0)

`sim-steps-color-confetti-1200dpi.tiff: rows 1 lines 1 joints, cols 1 lines 0 joints; cell 6.000/6.000 px against 6.000 declared; implied dpi 1200.0/1200.0 (declared 1200); wrote scratch/sawtooth-confetti/runs/sim-color-confetti/a/sim-steps-color-confetti-1200dpi.sawtooth.json`

- survey regions 4; the detector measured the region (both axes) on 4
- rows: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 1 in 1 regions (r3: 1)
- cols: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 1 in 1 regions (r3: 1)
- joints rows (scan y): file 1, read by the regions 43: 1335.4 (+2.00)
  - the merge rebuilt on the records: 42 places read by the regions, 1 written (the file's joints exactly), 41 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 41)
- joints cols (scan x): file 0, read by the regions 43
  - the merge rebuilt on the records: 43 places read by the regions, 0 written (the file's joints exactly), 43 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 43)
- lines rows: planted 45, at their cell 0, a cell off 1, missed 44; file lines 1, false 0, duplicate 0; the regions' own joints on this axis 43, of them within a cell of a planted line of their scrap 43; the file's joints 1, every one false (none planted); the lines a cell off stand at -6.00 px: 1 a cell before the END (right by the suite's law), 0 a cell after it
- lines cols: planted 47, at their cell 0, a cell off 1, missed 46; file lines 1, false 0, duplicate 0; the regions' own joints on this axis 43, of them within a cell of a planted line of their scrap 43; the file's joints 0, every one false (none planted); the lines a cell off stand at -6.01 px: 1 a cell before the END (right by the suite's law), 0 a cell after it

**b** (wall 29 s, peak RSS 0.8 GB, exit 0)

`sim-steps-color-confetti-1200dpi.tiff: rows 1 lines 1 joints, cols 1 lines 0 joints; cell 6.000/6.000 px against 6.000 declared; implied dpi 1200.0/1200.0 (declared 1200); wrote scratch/sawtooth-confetti/runs/sim-color-confetti/b/sim-steps-color-confetti-1200dpi.sawtooth.json`

- survey regions 4; the detector measured the region (both axes) on 4
- rows: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 1 in 1 regions (r3: 1)
- cols: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 1 in 1 regions (r3: 1)
- joints rows (scan y): file 1, read by the regions 43: 1335.4 (+2.00)
  - the merge rebuilt on the records: 42 places read by the regions, 1 written (the file's joints exactly), 41 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 41)
- joints cols (scan x): file 0, read by the regions 43
  - the merge rebuilt on the records: 43 places read by the regions, 0 written (the file's joints exactly), 43 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 43)
- lines rows: planted 45, at their cell 0, a cell off 1, missed 44; file lines 1, false 0, duplicate 0; the regions' own joints on this axis 43, of them within a cell of a planted line of their scrap 43; the file's joints 1, every one false (none planted); the lines a cell off stand at -6.00 px: 1 a cell before the END (right by the suite's law), 0 a cell after it
- lines cols: planted 47, at their cell 0, a cell off 1, missed 46; file lines 1, false 0, duplicate 0; the regions' own joints on this axis 43, of them within a cell of a planted line of their scrap 43; the file's joints 0, every one false (none planted); the lines a cell off stand at -6.01 px: 1 a cell before the END (right by the suite's law), 0 a cell after it

**c** (wall 9 s, peak RSS 0.7 GB, exit 0)

`sim-steps-color-confetti-1200dpi.tiff: rows 1 lines 1 joints, cols 1 lines 0 joints; cell 6.000/6.000 px against 6.000 declared; implied dpi 1200.0/1200.0 (declared 1200); wrote scratch/sawtooth-confetti/runs/sim-color-confetti/c/sim-steps-color-confetti-1200dpi.sawtooth.json`

- survey regions 4; the detector measured the region (both axes) on 4
- rows: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 1 in 1 regions (r3: 1)
- cols: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 1 in 1 regions (r3: 1)
- joints rows (scan y): file 1, read by the regions 43: 1335.4 (+2.00)
  - the merge rebuilt on the records: 42 places read by the regions, 1 written (the file's joints exactly), 41 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 41)
- joints cols (scan x): file 0, read by the regions 43
  - the merge rebuilt on the records: 43 places read by the regions, 0 written (the file's joints exactly), 43 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 43)
- lines rows: planted 45, at their cell 0, a cell off 1, missed 44; file lines 1, false 0, duplicate 0; the regions' own joints on this axis 43, of them within a cell of a planted line of their scrap 43; the file's joints 1, every one false (none planted); the lines a cell off stand at -6.00 px: 1 a cell before the END (right by the suite's law), 0 a cell after it
- lines cols: planted 47, at their cell 0, a cell off 1, missed 46; file lines 1, false 0, duplicate 0; the regions' own joints on this axis 43, of them within a cell of a planted line of their scrap 43; the file's joints 0, every one false (none planted); the lines a cell off stand at -6.01 px: 1 a cell before the END (right by the suite's law), 0 a cell after it
- the acceptance (switched off) judged 32 scan-frame candidates; it would have refused 0

### sim-p-confetti

**a** (wall 12 s, peak RSS 0.3 GB, exit 0)

`sim-steps-p-confetti-1200dpi.tiff: rows 4 lines 0 joints, cols 2 lines 0 joints; cell 4.000/4.000 px against 4.000 declared; implied dpi 1200.0/1200.0 (declared 1200); wrote scratch/sawtooth-confetti/runs/sim-p-confetti/a/sim-steps-p-confetti-1200dpi.sawtooth.json`

- survey regions 4; the detector measured the region (both axes) on 4
- rows: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 4 in 2 regions (r2: 1, r3: 3)
- cols: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 2 in 2 regions (r1: 1, r3: 1)
- joints rows (scan y): file 0, read by the regions 36
  - the merge rebuilt on the records: 36 places read by the regions, 0 written (the file's joints exactly), 36 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 36)
- joints cols (scan x): file 0, read by the regions 38
  - the merge rebuilt on the records: 38 places read by the regions, 0 written (the file's joints exactly), 38 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 38)
- lines rows: planted 41, at their cell 4, a cell off 0, missed 37; file lines 4, false 0, duplicate 0; the regions' own joints on this axis 36, of them within a cell of a planted line of their scrap 36; the file's joints 0, every one false (none planted)
- lines cols: planted 43, at their cell 2, a cell off 0, missed 41; file lines 2, false 0, duplicate 0; the regions' own joints on this axis 38, of them within a cell of a planted line of their scrap 38; the file's joints 0, every one false (none planted)

**b** (wall 16 s, peak RSS 0.5 GB, exit 0)

`sim-steps-p-confetti-1200dpi.tiff: rows 4 lines 0 joints, cols 2 lines 0 joints; cell 4.000/4.000 px against 4.000 declared; implied dpi 1200.0/1200.0 (declared 1200); wrote scratch/sawtooth-confetti/runs/sim-p-confetti/b/sim-steps-p-confetti-1200dpi.sawtooth.json`

- survey regions 4; the detector measured the region (both axes) on 4
- rows: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 4 in 2 regions (r2: 1, r3: 3)
- cols: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 2 in 2 regions (r1: 1, r3: 1)
- joints rows (scan y): file 0, read by the regions 36
  - the merge rebuilt on the records: 36 places read by the regions, 0 written (the file's joints exactly), 36 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 36)
- joints cols (scan x): file 0, read by the regions 38
  - the merge rebuilt on the records: 38 places read by the regions, 0 written (the file's joints exactly), 38 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 38)
- lines rows: planted 41, at their cell 4, a cell off 0, missed 37; file lines 4, false 0, duplicate 0; the regions' own joints on this axis 36, of them within a cell of a planted line of their scrap 36; the file's joints 0, every one false (none planted)
- lines cols: planted 43, at their cell 2, a cell off 0, missed 41; file lines 2, false 0, duplicate 0; the regions' own joints on this axis 38, of them within a cell of a planted line of their scrap 38; the file's joints 0, every one false (none planted)

**c** (wall 6 s, peak RSS 0.5 GB, exit 0)

`sim-steps-p-confetti-1200dpi.tiff: rows 4 lines 0 joints, cols 2 lines 0 joints; cell 4.000/4.000 px against 4.000 declared; implied dpi 1200.0/1200.0 (declared 1200); wrote scratch/sawtooth-confetti/runs/sim-p-confetti/c/sim-steps-p-confetti-1200dpi.sawtooth.json`

- survey regions 4; the detector measured the region (both axes) on 4
- rows: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 4 in 2 regions (r2: 1, r3: 3)
- cols: measured 4, verdicts schedule 4; in the file {'measured': 4}; lines 2 in 2 regions (r1: 1, r3: 1)
- joints rows (scan y): file 0, read by the regions 36
  - the merge rebuilt on the records: 36 places read by the regions, 0 written (the file's joints exactly), 36 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 36)
- joints cols (scan x): file 0, read by the regions 38
  - the merge rebuilt on the records: 38 places read by the regions, 0 written (the file's joints exactly), 38 vetoed (one region read the place, others covering it did not; by the count of covering regions that did not read: 1: 38)
- lines rows: planted 41, at their cell 4, a cell off 0, missed 37; file lines 4, false 0, duplicate 0; the regions' own joints on this axis 36, of them within a cell of a planted line of their scrap 36; the file's joints 0, every one false (none planted)
- lines cols: planted 43, at their cell 2, a cell off 0, missed 41; file lines 2, false 0, duplicate 0; the regions' own joints on this axis 38, of them within a cell of a planted line of their scrap 38; the file's joints 0, every one false (none planted)
- the acceptance (switched off) judged 1 scan-frame candidates; it would have refused 0

