"""Every numeric constant of the step detector, with its provenance (and the one label two of its
modules share, `WHY_LINE_WITH_JOINT`).

The detector is the blind one of `measure/e049_blind_steps/blind.py` (2026-11-18, commit d405514a,
the mean-of-three channel reference), ported here.  Its README
(`measure/e049_blind_steps/README.md`) is the record each comment below points at: "What is blind,
what is empirical" names the constants that were set while scoring page 7 of experiment 049 at
2400 dpi against the lab's line list, so page 7 at 2400 dpi is IN-SAMPLE for every constant marked
TUNED; "What the blind method cannot do" names the limits they imply.  A constant marked
BLIND.PY is blind.py's value in a function the README does not discuss separately: it came with
the method, was never varied on record, and is kept as found (inf.: it was set during the same
development on page 7).  None of them is a constant of experiment 049's print: no period of the
schedule (47 dots), no comb (1728 px), no resolution (2400 or 1200 dpi) and no scanner geometry
enters the method (the port's audit, 2026-11-21; what blind.py had of these, the dots per cell
fixed at 2 and the joints taken on the scan columns only, is now an input and both axes).

Units: CELLS are device cells (the pitch the detector measures), PX are native capture px.
"""
from __future__ import annotations

# ----------------------------------------------------------------------------- pass 1: the pitch
#: The pass-1 bands: 12 bands of 256 px spread evenly over the capture's across axis.  README
#: "What is blind": "Pass 1 estimates the pitch on 12 bands of 256 px spread over the scan".
PASS1_BANDS: int = 12
PASS1_BAND_PX: int = 256
#: The plain spectrum's search range, px per cell.  README "What is blind": the pass-1 pixel
#: constants "confine the method to cells of 2.5 to 24 px, about 750 to 7200 dpi for this format"
#: (k = 2 dots of 1/600 in).  A device pitch outside this range is out of the detector's range
#: and the axis is reported unmeasured (the port's rule, plan section 3: `measured` False).
F0_PITCH_MIN_PX: float = 2.5
F0_PITCH_MAX_PX: float = 24.0
#: The pass-1 gradient smoothing, px.  README "What is blind": "1 px of gradient smoothing".
F0_GRAD_SIGMA_PX: float = 1.0
#: The plain spectrum's high-pass: the projection minus its running mean over this many px.
#: README "What is blind": "a 64 px high-pass".
F0_HIGHPASS_PX: int = 64
#: Zero padding of the plain spectrum's FFT (blind.py `blind_f0`: n = 4 * n).  BLIND.PY.
F0_PAD: int = 4

# ----------------------------------------------------------------------------- the bounds of pass 1
# Two bounds of the method, the port's (F5's remainder, 2026-11-21), each read on the pass-1 bands
# and each making an axis unmeasured, with the reason, where the detector would otherwise write a
# false list.  Neither changes a computation on an axis that passes it: page 7 of e049 at 2400 dpi
# keeps its list to the bit, 179,795 leaves over 286 key paths equal to the sign reader's list but
# the run's time (scratch/e049-steps-port/run_p7_bounds.py, bounds-vs-sign.p7.fields.json).
#: No lattice line: the median pass-1 band's plain line over the median of its spectrum's in-range
#: bins (`_signal.plain_contrast`).  Measured 2026-11-21 (scratch/e049-steps-row/contrast.py): the
#: k-null sim's paper-noise region the survey hands the detector 2.8 and 2.9 (rows, cols; inf.: the
#: largest of some thousand Rayleigh bins over their median, about 3.4); the clean sims 67 (the
#: c2-cmy page) to 423 (K), the stepped fixtures 84 (P) to 223 (K); page 7 of e049 at 2400 dpi
#: 110 (rows) and 86 (cols), its two page-edge bands of twelve 7.5 to 9.7, which the median
#: outvotes (scratch/e049-steps-port/run_p7_bounds.py).  10 is three times noise's (inf.), under
#: every print by six times or more.
PASS1_MIN_CONTRAST: float = 10.0
#: A k-th power profile that does not hold the lattice's phase: the median over the pass-1 bands of
#: |device pitch / plain line pitch - 1|.  The refinement moves the plain line (the mean lattice or
#: its mirror) to the device lattice by the dots the lines drop, sum d / (k L): on page 7 of e049
#: at 2400 dpi 2.37 % (rows) and 2.00 % (cols), its page-edge bands 9.5 to 32 % (the median
#: outvotes them), on every clean sim 0.0 %.  On the clean c2-cmy page at 2400 dpi
#: (3 px dot gain, k = 2, an 8 px cell) the plain line is the cell line to 1e-4 in every band, but
#: the band's z at it has a coherence of 0.08 to 0.10 (0.998 with no gain) and its square 0.15 to
#: 0.22, so the refinement's first lag already steps 25 % off (8.0 to 10.3 or 6.8 px) and the
#: median band lands 33 to 41 % off on the page, its dead-toner twins and its crops; the gain
#: alone does it (0, 1 and 4 px read 8.000; 2 px reads the 4 px dot line), not the plane offsets,
#: the reference plane or the band size (scratch/e049-steps-row/c2_pitch.py, c2_stages.py).  10 %
#: is a dropped dot every five cells at k = 2 (inf.), four times page 7's and a third of c2's.
#: Not covered: a plain line at the DOT pitch (p / k), which the refinement keeps (departure 0):
#: the c2 page at 2 px of gain reads 4.000 px on rows; neither the sims nor page 7 show it.
PASS1_MAX_DEPARTURE: float = 0.10

# ----------------------------------------------------------------------------- the schedule gate
# The pass-1 verdict (`_axis.suspect_axis`; STEP-TERMS-PLAN section 1, "The schedule gate",
# 2026-11-23): does the axis carry a schedule of dropped or repeated dot lines at all?  A schedule
# moves the plain spectrum's line off the device line by the net phase it steps, sum d / (k L)
# for one-signed lines, in EVERY pass-1 band alike; a clean print leaves the two together.  The
# statistic is the per-band ratio f0_blind_pitch / pitch (the plain line's pitch over the k-th
# power profile's): the shift is how far the bands' ratios stand from one, the spread 1.4826 x
# their median absolute deviation.  For k >= 3 both are read on the ratios as they are,
# |median - 1| and the ratios' spread.  For k = 2 they are read on the ratios FOLDED about one,
# |ratio - 1| per band: the plain spectrum holds the line pair f_dev (1 +- e) at equal power
# (NET_MIRROR_AMBIGUOUS), and band by band the strongest is either one, ratio 1 + e or 1 - e;
# unfolded, the ratios of page 7 of e049 at 2400 dpi (the survey's region 0 crop, rows) read median
# 0.9991 and spread 0.0345, folded 0.0240 and 0.0037 (a pass-1 probe of 2026-11-23 over the dry
# runs' survey regions of scratch/steps-sheets/dry/, kept in the session's scratchpad, not
# committed).  The fold only at k = 2 (review of 2026-11-23): for k >= 3 a one-signed schedule
# leaves no mirror line, and folding a clean axis's symmetric scatter 1 + N(0, s) would read a
# shift of about 0.67 s at a spread of about 0.59 s, passing both bounds near s = 0.016.  The
# measurement (`holo.sawtooth.measure`) writes lines only on an axis whose verdict is a schedule
# and runs pass 2 on every axis pass 1 measures, for its joints (the owner, 2026-11-27: the
# scanner's joints are read whether or not the print drops lines); the library's analysis is
# unchanged by it.
# What it cannot see: a schedule whose phase steps cancel modulo the cell, a loss and a gain of
# one dot, or at k = 3 a one-dot and a two-dot loss (a two-dot step is the one-dot gain's phase):
# the fixture steps-k-irr-d2's page rows (every third line two dots) read 0.0049, the S-only
# fixtures' axes (joints, no line) 0.0028 to 0.0048, so no threshold separates them.
#: The shift at or over this is a schedule.  Measured 2026-11-23 on the shift as read (folded
#: at k = 2: e049, e042, e044 sheet a, e046, the cut sheets and the P and c2 fixtures; unfolded
#: at k = 3: e044 sheet b, the stage-4 K page, the K and colour fixtures): the stepped e049 pages
#: (14 scans, whole rasters, scratch/e049-steps-detector/lists/) 0.0195 to 0.0238, the survey's
#: region crops of three of them 0.0195 to 0.0333; the stepped fixtures of
#: tests/_h3_sims_steps.py 0.0108 (k = 3, one dot in 31 cells: 1/93) to 0.0216; clean whole
#: pages (e049's 14 lab-repaired twins, e042, e044, e046, the stage-4 K page) 0.0003 to 0.0036;
#: the S-only fixtures 0.0028 to 0.0048 (measure/steps_sheets for the cut sheets' scraps, most
#: of which the spread refuses).  0.010 lies between; the k = 3 period-31 fixtures sit 8 % over it.
SCHEDULE_MIN_DEPARTURE: float = 0.010
#: The shift's spread at or under this: a schedule moves every band alike.  Measured 2026-11-23:
#: the stepped e049 whole rasters 0.0005 to 0.0052 (2400-p7 rows; 2400-p4 rows 0.0050), the
#: clean whole pages 0.0000 to 0.0047 (the 1200-p2 twin's columns), the fixtures 0.0000; on the
#: healthy cut sheets' scraps (ab-cmy-e048-cuts-2400, ab-k-e048-strips-2400 twice: 488 measured
#: region axes, ratios of their band medians 0.79 to 1.29) the spread passes 6 axes with a shift
#: over SCHEDULE_MIN_DEPARTURE at this value and 3 at 0.005 (the same probe); measure/steps_sheets'
#: two scraps at 0.93 and 0.95 scatter 0.68 to 1.10 band by band (unfolded spread 0.028 and
#: 0.035).  0.010 is twice the stepped pages' largest; a scrap it passes goes to pass 2 and the
#: second barrier.
SCHEDULE_MAX_MAD: float = 0.010
#: The measurement's second barrier, after pass 2 on an axis with a schedule: an axis with fewer strong
#: dropped tracks than this (`_axis.analyse_axis`'s strong tracks whose step is a whole number of
#: dots, `strong_drops_n`) is written with no line, verdict 'unconfirmed'.  Measured 2026-11-23
#: (a probe of the full analysis on the survey regions of scratch/steps-sheets/dry/, kept in the
#: session's scratchpad, not committed; the fixtures through the measurement): on the axes that pass the
#: gate, the six cut-sheet scrap axes 0 and 1, the stepped e049 pages' main regions 65 to 141
#: (page 7 at 2400 dpi 141 rows, 71 columns), the stepped pages' small regions 0, 0, 0 and 3 (page
#: 7 at 2400 dpi, region 6's columns 3), the stepped fixtures 9 to 26 (a confetti scrap 9).  On
#: clean whole-page axes, which the gate stops before pass 2, the count is no separator: 0 to 7
#: (e046's and the stage-4 K page's columns 7).  3 stops every false axis measured past the gate
#: with two tracks to spare and keeps every stepped fixture's axis with six; a value near the
#: fixtures' 9 would guard a clean whole page's axis the gate let through, but would drop page
#: 7's region 6 columns and leave a stepped scrap of few lines one track of margin.
SCHEDULE_MIN_STRONG_TRACKS: int = 3

# ----------------------------------------------------------------------------- the pass-1 shear
# F5's remainder (STEP-TERMS-PLAN section 1, "The port"; 2026-11-21).  Pass 1 reads the plain line
# and its contrast on a band of PASS1_BAND_PX projected straight, so a lattice that drifts D cells
# across the band keeps |sinc(D)| of its line: on the P fixture (4 px a cell) at 15 mrad the band
# drifts 0.96 cell, the line falls to 6.4 to 9.1 times the spectrum's median against 70 to 81
# sheared, and the axis is refused by PASS1_MIN_CONTRAST (scratch/e049-steps-det/exp_shear.py).
# Where the axis drifts that far, every pass-1 band is read again with its projection sheared by
# its own tilt, and that reading replaces the straight one where its median band finds the line
# (PASS1_MIN_CONTRAST); where the axis does not drift that far, or the sheared pass finds no line
# either, pass 1 is today's to the bit (`_axis.analyse_axis`).  The k-null sim's paper-noise region
# drifts at random (its tilts are noise's) and its sheared pass reads 2.9 against the straight 2.8:
# the straight refusal stands there (scratch/e049-steps-det/clean_sims.py, 2026-11-21).
#: The tilt-free start of the shear (`_signal.tilt_free_f0`): sub-bands of 32 px, an eighth of the
#: pass-1 band, whose amplitude spectra are summed.  At the steepest tilt the tracks follow
#: (PREDICT_MAX_SLOPE_PX_PER_BAND, 31 mrad at 4 px a cell) a 32 px sub-band drifts a quarter cell
#: and keeps 0.90 of its line (inf.); on the P fixture at 15 mrad the sum reads the plain line
#: within 1e-4 px of the sheared projection's on every band.  The tilt is read from neighbouring
#: sub-bands too (`_signal.estimate_tilt_slabs`, which wraps at p / 64 rad where the halves of a
#: band wrap at p / 256: 15.6 mrad at 4 px a cell, where the P fixture at 20 mrad was refused by
#: PASS1_MAX_DEPARTURE until the sheared pass read its tilts from the slabs).  A slab of 32 px
#: needs at most 16 px a cell (TILT_MIN_HALF_CELLS); a coarser lattice reads no tilt-free tilt
#: and keeps the straight pass, which there holds: the tracks follow at most 2 px per 16 cells
#: (PREDICT_MAX_SLOPE_PX_PER_BAND, 7.8 mrad at 16 px a cell), an eighth of a cell across 256 px
#: (inf.).
PASS1_SUB_BAND_PX: int = 32
#: The early return: an axis whose pass-1 bands' lattice drifts less than half a cell across a
#: band (the median band, `_signal.drift_cells` at the tilt the tilt-free line gives) keeps the
#: straight projection, which there holds at least sinc(1/2) = 0.64 of the line (inf.: the prints'
#: lowest contrast, 67, would stand at 43, four times PASS1_MIN_CONTRAST).  Measured 2026-11-21
#: (scratch/e049-steps-det/p7_pass1_drift.py and run_det.py's notes): page 7 of e049 at 2400 dpi
#: 0.022 (rows) and 0.073 (cols), no band over 0.19, its page-edge bands reading no tilt-free
#: tilt; the tilted fixtures at 4.5 mrad 0.19 (K, colour) and 0.29 (P), all straight as before;
#: the P fixture (4 px a cell) at 9 mrad 0.58, at 15 mrad 0.96, at 20 mrad 1.28, read sheared.
PASS1_SHEAR_MIN_DRIFT_CELLS: float = 0.5

# ----------------------------------------------------------------------------- one band
#: The band across the lines, in cells, and its step.  README "What is blind": "the band (32
#: cells, stepping 16) are empirical".  TUNED.
BAND_CELLS: int = 32
STEP_CELLS: int = 16
#: The coherence threshold of a z-step and of a z^k-step.  README "What is blind": "the coherence
#: thresholds 0.4 and 0.12".  TUNED.
THR_Z: float = 0.4
THR_ZK: float = 0.12
#: The first pass of step detection runs at this multiple of THR_Z with 2-cell windows, to read
#: the steps' spacing that sizes the second pass's windows (blind.py `band_analysis`).  BLIND.PY.
THR_FIRST_FACTOR: float = 1.25
FIRST_PASS_WINDOW_CELLS: float = 2.0
#: The second pass's coherence window: a quarter of the median step spacing, clamped to
#: [1.5, 3] cells; 3 cells when fewer than 4 steps (blind.py `band_analysis`).  BLIND.PY.
WINDOW_SPACING_FRACTION: float = 0.25
WINDOW_MIN_CELLS: float = 1.5
WINDOW_MAX_CELLS: float = 3.0
WINDOW_FEW_STEPS: int = 3
#: Iterations of the band loop: 6 while the band estimates its own pitch (pass 1), 3 at the
#: global pitch (pass 2); the first 3 of pass 1 refine the pitch only (blind.py).  BLIND.PY.
BAND_ITER_PASS1: int = 6
BAND_ITER_PASS2: int = 3
BAND_ITER_PITCH_ONLY: int = 3
#: The z^k coherence window, cells (blind.py `band_analysis` L_k=32): long because z^k removes
#: the whole-dot steps; it assumes the non-dot steps (joints) lie more than about this far
#: apart (inf.), which a comb of 216 cells (page 7) and the fixtures' combs satisfy.  TUNED
#: (the README's 0.12 threshold was set with it).
ZK_WINDOW_CELLS: float = 32.0
#: The gradient's smoothing along, as a fraction of the cell (blind.py `band_analysis`). BLIND.PY.
GRAD_SIGMA_CELLS: float = 0.25
#: Projection bins per cell (blind.py: b = p0 / 16).  BLIND.PY.
BINS_PER_CELL: float = 16.0
#: A band shorter than this many cells across estimates no tilt (blind.py: 8 * p0).  BLIND.PY.
TILT_MIN_CELLS: float = 8.0
#: Bins of field a band needs, else it is empty (blind.py: on.size < 8).  BLIND.PY.
BAND_MIN_FIELD_BINS: int = 8
#: The bins left out beside a step when the segments' lattices are fitted (blind.py g1). BLIND.PY.
SEGMENT_GUARD_CELLS: float = 0.75
#: END is the after-lattice boundary nearest the split plus this fraction of a cell; START the
#: before-lattice boundary nearest END minus half a cell.  README "What is blind": "END at the
#: split plus an eighth of a cell".  TUNED.  (The half cell is blind.py's START rule: with any k
#: it picks the reading of the step modulo a cell that lies in [0, p], README "cannot do".)
END_PAST_SPLIT_CELLS: float = 0.125
START_BEFORE_END_CELLS: float = 0.5

# ----------------------------------------------------------------------------- 1-D pieces
#: `estimate_tilt`: chunks of 64 cells along, a polynomial of degree 1 in x / 1e4, chunks kept
#: above half the median coherence, outliers beyond 4 MAD (blind.py).  BLIND.PY.  The 1e4 is a
#: numerical conditioning scale of the polynomial's argument, not a length of any print.
TILT_CHUNK_CELLS: float = 64.0
TILT_DEG: int = 1
TILT_X_SCALE_PX: float = 1e4
TILT_KEEP_FRACTION: float = 0.5
TILT_REJECT_MAD: float = 4.0
#: No tilt from a band less than 2 cells high per half; chunks at least 8 px (blind.py). BLIND.PY.
TILT_MIN_HALF_CELLS: int = 2
TILT_MIN_CHUNK_PX: int = 8
#: `relocate` skips a split window under 4 bins; `flat_refine_powk` needs 8 boxes (blind.py).
#: BLIND.PY.
RELOCATE_MIN_BINS: int = 4
FLAT_MIN_BOXES: int = 8
#: `project`: rows splatted per chunk (an implementation size) and the bins' padding (px) past
#: the band's end (blind.py).  BLIND.PY; neither changes a result.
PROJECT_CHUNK_ROWS: int = 128
PROJECT_PAD_PX: int = 64
#: `flatten_ends`: the bins within 3 cells of either end are replaced by the median of the next
#: 10 cells inside (blind.py).  BLIND.PY.
FLATTEN_GUARD_CELLS: float = 3.0
FLATTEN_MEDIAN_CELLS: float = 10.0
#: `field_mask`: the field is the bins whose two-cell amplitude exceeds 0.35 of the median of
#: the bins above 0.2 of the maximum, the longest run after gaps of up to 16 cells are closed.
#: README "What is blind": "the field fraction 0.35".  TUNED (0.35); BLIND.PY (0.2, 16, 2).
FIELD_FRACTION: float = 0.35
FIELD_BIG_FRACTION: float = 0.2
FIELD_CLOSE_CELLS: float = 16.0
FIELD_BOX_CELLS: float = 2.0
#: `refine_f_powk`: lag products at 1, 3, 10, 30 and 100 cells; windows within 0.75 cell of a
#: known step left out (blind.py).  BLIND.PY.
POWK_LAGS_CELLS: tuple[float, ...] = (1, 3, 10, 30, 100)
POWK_GUARD_CELLS: float = 0.75
#: `detect_steps` and `detect_ksteps`: both half windows must carry 0.4 of the field's median
#: amplitude; a peak suppresses others within 0.8 of the window (blind.py).  BLIND.PY.
HALF_WINDOW_AMP_FRACTION: float = 0.4
PEAK_RADIUS_FRACTION: float = 0.8
#: `relocate`: a step's split searched between its neighbours, 1 cell from each, within 12
#: cells, two iterations (blind.py).  BLIND.PY.
RELOCATE_GUARD_CELLS: float = 1.0
RELOCATE_ITER: int = 2
RELOCATE_MAX_CELLS: float = 12.0
#: `split_segments`: a split added where the coherence loss exceeds THR_Z with both sides at
#: least 1.5 cells, 0.5 cell from a known step, three rounds (blind.py).  BLIND.PY.
SPLIT_MIN_CELLS: float = 1.5
SPLIT_GUARD_CELLS: float = 0.5
SPLIT_ROUNDS: int = 3
#: `zk_masked`: the z^k profile with 1.5 cells beside each z-step left out (blind.py).  BLIND.PY.
ZK_GUARD_CELLS: float = 1.5
#: `detect_ksteps`: the z^k window is at least 4 cells and at most a quarter of the field; its
#: relocation 2 cells from neighbours; the phase step read over 4 windows (blind.py).  BLIND.PY.
ZK_MIN_WINDOW_CELLS: float = 4.0
ZK_FIELD_FRACTION: float = 0.25
ZK_RELOCATE_GUARD_CELLS: float = 2.0
ZK_PHASE_WINDOWS: int = 4
#: `flat_refine_powk`: quarter-cell boxes, 41 trial frequencies over +-2e-3 of f, four rounds
#: each an eighth as wide; the guard beside a z-step a quarter of the step spacing clamped to
#: [0.5, 1.5] cells; 99 cells taken as the spacing with fewer than 4 steps (blind.py).  BLIND.PY.
FLAT_BOX_CELLS: float = 0.25
FLAT_TRIALS: int = 41
FLAT_SPAN: float = 2e-3
FLAT_ROUNDS: int = 4
FLAT_SPAN_SHRINK: float = 8.0
FLAT_GUARD_MIN_CELLS: float = 0.5
FLAT_GUARD_MAX_CELLS: float = 1.5
FLAT_FEW_STEPS_SPACING_CELLS: float = 99.0

# ----------------------------------------------------------------------------- tracks and pools
#: `link_tracks`: candidates within 0.75 cell of a track's prediction, a gap of up to 3 bands
#: bridged, fragments of 3 or more points merged over gaps of up to 60 bands; an established
#: track of 10 points served first (blind.py).  BLIND.PY.
LINK_TOL_CELLS: float = 0.75
LINK_MAX_GAP_BANDS: int = 3
LINK_MERGE_GAP_BANDS: int = 60
LINK_MIN_POINTS: int = 3
LINK_ESTABLISHED_POINTS: int = 10
#: `_predict`: the median of the last 5 positions moved by the median of the pairwise slopes
#: over the last 12 (20 when merging fragments), with at least 4 points; the slope clamped to
#: 2 px per band.  README "What is blind": "a track slope clamp of 2 px per band", one of the
#: two px floors that remain.  The clamp bounds the rotation a track can follow at 2 px per
#: STEP_CELLS cells: 15.6 mrad at 8 px a cell, 31 mrad at 4 px (inf.).  TUNED (the clamp), BLIND.PY.
PREDICT_LAST: int = 5
PREDICT_FIT: int = 12
PREDICT_FIT_MERGE: int = 20
PREDICT_MIN_POINTS: int = 4
PREDICT_MAX_SLOPE_PX_PER_BAND: float = 2.0
#: `band_candidates`: a z^k-only step within 2 cells of a z-step is dropped; of two candidates
#: within one cell one is kept (blind.py).  BLIND.PY.
CAND_ZK_EXCLUSION_CELLS: float = 2.0
CAND_DEDUPE_CELLS: float = 1.0
#: The exclusion around a known line's position in another pool (blind.py: 1.0 * pitch). BLIND.PY.
EXCLUDE_CELLS: float = 1.0
#: `robust_smooth`: a local quadratic over +-4 points, outliers beyond 2.5 MAD rejected once,
#: two passes; the tilt correction's smoothing over +-3 bands, linear (blind.py).  BLIND.PY.
SMOOTH_HALF: int = 4
SMOOTH_DEG: int = 2
SMOOTH_REJECT_MAD: float = 2.5
SMOOTH_PASSES: int = 2
#: `strong_tracks`: support in 0.6 of the bands with field and at least 10 finite ENDs
#: (blind.py).  BLIND.PY.
STRONG_MIN_SUPPORT: float = 0.6
STRONG_MIN_ENDS: int = 10
#: The displacement field comes from the strong dropped lines when there are at least 20, else
#: from the bands' tilts integrated down the capture.  README "Method": "with fewer than 20 of
#: them, the bands' tilts integrated down the page give it".  BLIND.PY (the README states it).
STRONG_FOR_FIELD: int = 20
#: The dot step from the strong tracks needs 10 of them, else one dot of the device pitch with a
#: spread floor of 0.05 cell; re-derived from the measured lines when 10 of them stand
#: (blind.py `analyse_axis`).  BLIND.PY.
STEP_FROM_TRACKS_MIN: int = 10
STEP_SPREAD_FLOOR_CELLS: float = 0.05
#: A strong track is a dropped line when its step lies within max(0.3 px, 3 spreads) of a whole
#: number of dots.  README "What is blind": "a step tolerance floor of 0.3 px in the strong
#: tracks' step cluster", the other px floor.  TUNED.
STEP_FLOOR_PX: float = 0.3
STEP_SPREAD_MULT: float = 3.0
#: The tolerance of a line's step about a whole number of dots: four spreads, at least an eighth
#: of a dot and at most 0.4 of one (blind.py: max(p / 16, min(4 J_spread, p / 5)) with k = 2,
#: written per dot so that it reads the same in dots for any k).  README "What is blind": "the
#: step tolerance".  TUNED.
STEP_TOL_SPREADS: float = 4.0
STEP_TOL_MIN_DOTS_DIVISOR: float = 8.0
STEP_TOL_MAX_DOTS_DIVISOR: float = 2.5
#: A step more than a whole number of dots by more than half a dot (blind.py: a quarter cell
#: with k = 2) and by more than the tolerance is a dropped line with a joint on it.  README
#: "Method": "stepping by more than a dot by a quarter cell".  TUNED.
MORE_THAN_DOTS_DIVISOR: float = 2.0
#: The label `_axis.analyse_axis` writes in such a line's record ('why') and `_profile._line`
#: reads to write it KIND_LINE_JOINT: one string the two modules share, defined here once
#: (2026-11-24, SUITE-AUDIT-2026-11 section 10.6 item 3; blind.py's own spelling).
WHY_LINE_WITH_JOINT: str = 'a dropped line with a joint on it'
#: The frame of a line: lattice when its positions scatter less about the lattice than about
#: their median by this factor, scan the other way.  README "What is blind": "the frame ratio
#: 0.6".  TUNED.
FRAME_RATIO: float = 0.6
#: The frame from the END slope (F5's remainder, 2026-11-21; STEP-TERMS-PLAN section 1, "The
#: port"): a lattice-frame candidate whose END polyline is straight in the scan frame while the
#: lattice beside it is tilted is the scanner's, whatever FRAME_RATIO read off its raw splits.
#: The raw splits follow the displacement field D, and where a one-dot joint is itself a strong
#: track D follows it: on the tilted colour fixture (steps-color-ds-rot1-tilt, 4.5 mrad) the four
#: lossy column joints that FRAME_RATIO wrote as dropped lines read mad_lattice 0.33 to 0.95 px
#: against mad_scan 1.67 (scratch/e049-steps-det/probe_frames.py).  The lattice's tilt is read off
#: the other candidates' END polylines, not the bands' tilts: on page 7 of e049 at 2400 dpi the
#: bands' tilt (the median over a line's bands) departs from the printer lines' own END slopes by
#: up to 1.1 mrad and halves them at the page's foot, where it would call printer row lines
#: straight (scratch/e049-steps-det/probe_axis.py, slope_ref.py).  The rule only ever writes
#: 'scan': a line following its neighbours is left to FRAME_RATIO (page 7's joint at 13,656 px,
#: which FRAME_RATIO places in the scan frame, follows its neighbours' slope, q 0.96 over 1.4 cells).
#: The lattice's tilt beside a candidate: the median END slope of its 4 nearest other
#: candidates by position, 2 a side where they stand (inf.: a median of 4 outvotes one joint among
#: them; with 2, page 7's joint at 5,014 px reads |q| 0.20 against its two neighbours).
FRAME_SLOPE_NEIGHBOURS: int = 4
#: The slope tells the frames apart only where the lattice moves at least a cell against the scan
#: over the line's across extent: under a cell the two frames lie within a cell of each other
#: everywhere (inf.).  The tilted fixtures at 4.5 mrad drift 2.9 cells (colour) and 2.0 (K); page 7's
#: candidates 0 to 11 cells, 80 of its 141 row and 95 of its 111 column candidates over one.
FRAME_SLOPE_MIN_DRIFT_CELLS: float = 1.0
#: Straight in the scan frame: |END slope| at most this fraction of the lattice's.  Measured
#: 2026-11-21 (slope_ref.py, the ratio q = END slope / lattice tilt over the candidates drifting a
#: cell or more): the colour fixture's four lossy column joints |q| 0.00 to 0.08; every printer
#: line of the tilted colour, K and P fixtures 0.88 to 1.00; page 7's smallest 0.34 (the column
#: candidate at 5,014 px, the joint FRAME_RATIO left as 'step unlike a dropped dot'), then 0.50,
#: 0.60.  0.2 is near the middle of the gap between 0.08 and 0.34 (inf.); page 7 is in-sample.
FRAME_SLOPE_SCAN_MAX_RATIO: float = 0.2
#: `pooled_lines`: a 1 px histogram of the candidates (Q-weighted, at least 0.05; a z^k-only
#: candidate weighs half) smoothed over +-win; win 1 cell in the lattice frame and 1.25 cells in
#: the scan frame; the pooled support a dropped line needs 0.15 and a joint 0.25 of the bands.
#: README "What is blind": "the pooled support 0.15 and 0.25".  TUNED (supports); BLIND.PY (rest).
#: The 1 px bin is a px constant; at 2.5 px a cell it is 0.4 cell, under the window (inf.).
POOL_BIN_PX: float = 1.0
POOL_Q_FLOOR: float = 0.05
POOL_ZK_WEIGHT: float = 0.5
POOL_EXTENT_PAD_CELLS: float = 4.0
POOL_WIN_LATTICE_CELLS: float = 1.0
POOL_WIN_SCAN_CELLS: float = 1.25
MIN_SUPPORT_DROP: float = 0.15
MIN_SUPPORT_JOINT: float = 0.25

# ----------------------------------------------------------------------------- the measurement
#: `measure_at`: the split within +-1 cell of the expected position maximising the coherent sums
#: over 6 cells each side (12 for z^k), 0.75 cell from the other lines; the segments' lattices
#: over 12 cells (blind.py).  BLIND.PY.
MEASURE_WINDOW_CELLS: float = 6.0
MEASURE_SEARCH_CELLS: float = 1.0
MEASURE_GUARD_CELLS: float = 0.75
MEASURE_SEGMENT_CELLS: float = 12.0
MEASURE_ZK_WINDOW_FACTOR: float = 2.0
#: A band's measurement is kept when its z coherence loss reaches 0.25 or its z^k one 0.15, and
#: both half windows carry 0.25 of the field's amplitude.  README "What is blind": "the
#: measurement's 0.25 and 0.15, the amplitude guard 0.25".  TUNED.
Q_MIN: float = 0.25
Q2_MIN: float = 0.15
AMP_GUARD: float = 0.25
#: A line is kept when measured in 0.3 of the bands with field.  README "What is blind": "the
#: measured share 0.3".  TUNED.
MIN_MEASURED: float = 0.3
#: A line within 2 cells of the field's edge is discarded.  README "cannot do": "a line within two
#: cells of the field's edge is discarded".  BLIND.PY (the README states it).
EDGE_GUARD_CELLS: float = 2.0
#: A line whose END residual about its smoothed polyline exceeds a fifth of a cell is not a
#: straight line.  README "Method": "exceeds a fifth of a cell".  BLIND.PY (the README states it).
STRAIGHT_MAX_CELLS: float = 0.2
#: Two scan-frame candidates within one cell are one (blind.py).  BLIND.PY.
JOINT_DEDUPE_CELLS: float = 1.0
#: `pitch_from_lines`: five iterations of the gap fit (blind.py).  BLIND.PY.
PITCH_LINES_ITER: int = 5
#: A joint whose step rounds to under 1 px is reported, not taken (blind.py: width_px >= 1).
#: BLIND.PY.
JOINT_MIN_WIDTH_PX: int = 1

# ----------------------------------------------------------------------------- the sign (the port's)
#: The net reader (plan section 1, "The sign, and who reads it"): the plain spectrum's strongest
#: line against the device line.  Within this many padded FFT bins of the device line the plain
#: line IS the device line and no net shift is visible: the Hann window's main lobe reaches 2
#: unpadded bins either side of a line, F0_PAD padded bins each (inf., the window's own width).
NET_LOBE_PAD_BINS: float = 8.0
#: The mirror of the plain line about the device frequency is a line of comparable power when it
#: carries at least half the plain line's amplitude.  For k = 2 a dropped line and a repeated one
#: are both a phase step of pi, the pure position model gives the two side lines f_dev (1 +- e)
#: EQUAL amplitude for losses and for gains alike (the port's derivation, 2026-11-21: the
#: positions p (n - m/2) and p (n + m/2) give lines at the same pair), so the spectrum cannot tell
#: the sign; for k >= 3 the step 2 pi d / k leaves no line at the mirror (amplitude ratio 0 in
#: the model, sinc(pi/3)/sinc(2pi/3) = 2 between the two strongest at d = 1).  0.5 is the middle
#: of the model's two cases (inf.); the fixtures measure it (holo/sawtooth/tests/test_detect.py).
NET_MIRROR_AMBIGUOUS: float = 0.5
#: The net shift is believed when it agrees with what the lines found predict (sum r / (k L))
#: within a factor of two either way (inf.: joints and the mirror's leakage move it by a few per
#: cent on page 7; a texture line or an S-only axis moves it by far more).
NET_AGREE_FACTOR: float = 2.0
#: The version-2 list's report key `implied_dpi_for_600dpi_dots` is defined for a 600-dpi dot
#: (the lab's v2 form); a report only, never read by the method.
V2_REPORT_DOT_DPI: float = 600.0

# ----------------------------------------------------------------------------- the content reader
# `_sign` (plan section 1, "The sign, and who reads it"): the repetition test in the raw pixels.
# Set 2026-11-21 by the reader's author from the model in `_sign`'s doc (inf.), then measured on
# the synthetic rasters of holo/sawtooth/tests/test_detect.py, the stepped fixtures of
# receiver/tests/_h3_sims_steps.py and page 7 of e049 at 2400 dpi (the F5 second-half report).  One was
# changed after page 7's first run, with the aggregation it gates: SIGN_MIN_CONTRAST, which says so.
#: A segment of a line or joint, cells along it: the detector's band (BAND_CELLS), about 32
#: cells of independent content per plane, which bounds a band pair's correlation noise to about
#: 1 / sqrt(32 n_planes) (inf.).
SIGN_SEGMENT_CELLS: int = 32
#: The cell test reads the cross px of a segment at a stride of floor(pitch / this): four
#: samples a cell along the line, where the content is one cell's for p / cos(angle) px, so the
#: correlations keep their independent samples (the cells) and lose only repeats of them; one
#: px at 4 px a cell (the fixtures), two at 8 px (page 7).  (inf.: a cost bound measured on the
#: C2 fixture at 8 px a cell, 4.5 ms a segment of 256 px at every px.)
SIGN_CROSS_SAMPLES_PER_CELL: float = 4.0
#: The trial phases of the dot bands' alignment, per cell: a sixteenth of a cell (0.5 px at
#: 8 px a cell), over one cell centred on the measured END (inf.: a cell spans every phase).
SIGN_PHASE_STEPS: int = 16
#: A step is read when the median correlation of two bands of one cell exceeds the median of two
#: bands of neighbouring cells by this much on both sides of it (the medians over the segments
#: that show the lattice): below it the content cannot tell one cell from two (blank paper, a
#: solid region).  Measured 2026-11-21: 0.5 to 1.0 on the fixtures and the synthetic rasters; on
#: page 7 of e049 at 2400 dpi, over all segments, the same-cell level 0.76 to 0.88 and the
#: different-cell level 0.66 to 0.76 (the scanner's blur and the toner's spread across a cell's
#: edge), a contrast of 0.05 to 0.21, median 0.14 (the reader's second page-7 run).  A first value
#: of 0.2 applied per segment left a median of 2 of 76 segments of a page-7 row line readable (the
#: first run), so page 7 is in-sample for this value and the median aggregation: 0.1 is under
#: the page's median contrast and far above blank content's 0 (inf.); it refuses 10 of the 98
#: printer column lines of page 7 at 0.05 to 0.099.
SIGN_MIN_CONTRAST: float = 0.1
#: A band pair's reading g runs from 0 (the different-cell level: a content boundary between
#: the bands) to 1 (the same-cell level: none).  A boundary reads at most SIGN_BOUNDARY_MAX, none
#: at least SIGN_NO_BOUNDARY_MIN, between is unclear and decides nothing.  Measured 2026-11-21 on
#: the steps' medians: no-boundary medians 0.96 to 1.02 on the stepped fixtures and 0.98 to 1.02
#: on the synthetic rasters, boundary medians -0.29 to 0.38 (the synthetic rasters' one plane and
#: six segments a line); 0.5 is the rule's midpoint (inf.), 0.8 the no-boundary group's floor less
#: a margin for real noise (inf.), which refuses the colour fixture's joint lying on a line (0.71)
#: and the K joints' fixture's mixed step (0.72) that a midpoint of 0.5 read as gains.
SIGN_BOUNDARY_MAX: float = 0.5
SIGN_NO_BOUNDARY_MIN: float = 0.8
#: A single segment's vote (the confidence) splits at the rule's midpoint.  (inf.)
SIGN_MIDPOINT: float = 0.5
#: At least this many readable segments.  (inf.: three make a median)
SIGN_MIN_SEGMENTS: int = 3
#: The joint test: the copy's boundary X searched within this many cells either side of the
#: joint's measured position (the detector's position is the median split, inside the changed
#: cell; half a cell keeps the search out of the full cells beside it, whose uniform interiors
#: copy themselves at any lag under half a cell: the P fixtures, 2026-11-21, where a whole cell
#: found such a copy at every joint); the content's accidental copies read at windows of the same
#: width centred these many whole cells away on both sides (the same lattice phase on an
#: axis-aligned lattice), at least two of them inside the capture.  (inf.)
JOINT_SEARCH_CELLS: float = 0.5
JOINT_NULL_CELLS: tuple[int, ...] = (3, 5, 7)
JOINT_MIN_NULL_WINDOWS: int = 2
#: The lags tried for a doubling band of m px: round(m) when m lies within this of a whole px,
#: else floor(m) and ceil(m) (the fixtures move whole px; the joint's size spread on page 7 is
#: about 0.6 px, README of measure/e049_blind_steps).  (inf.)
JOINT_LAG_ROUND_PX: float = 0.25
#: A normalised mean squared difference at or under this is a copy to the last bit: one px
#: differing by one level in a band of 512 px over a content spread of 60 levels is 1 / (2 * 3600
#: * 512) = 2.7e-7, so 1e-9 is float rounding only.  The fixtures copy whole px exactly; a real
#: scanner's two segments seeing one strip differ by their noise, which the ratio below reads.
#: (inf.; a first value of 0.02, set for real noise, took the blurred K fixtures' accidental copies
#: of 1e-3 to 1e-2 for exact ones, 2026-11-21)
JOINT_COPY_FLOOR: float = 1e-9
#: The joint's best copy against the content's accidental ones (both NMSD): under a quarter of
#: them a doubling, over half of them a loss, between unknown.  (inf.: a doubling's copy sits at
#: the floor, a loss's at the accidental level or above)
JOINT_Q_DOUBLE: float = 0.25
JOINT_Q_LOSS: float = 0.5
#: A segment whose content variance is under this fraction of the joint's median is blank paper
#: and not read.  (inf.)
JOINT_MIN_VAR_FRACTION: float = 0.1
