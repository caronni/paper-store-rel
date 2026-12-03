# STEP-TERMS-PLAN: the print's dropped dot lines and the scanner's joints in holo3

**On 2026-11-26 the owner ordered phase 1 out of the receiver: the `steps` row and the windows' wait for it, the detector (now `./confetti.py sawtooth`, `src/holo/sawtooth/`, its tests under `src/holo/sawtooth/tests/`), the two sign hypotheses, the chain's correction, and the terms in the done gate, the alarm and the regional seed left it; it keeps the fact, fed from a `--sawtooth` file, the coordinate translation where cells are read and the cell size from the file. What the receiver holds now is `SAWTOOTH-SPLIT-2026-11-26.md` section 4; the body below is the record of phase 1.** This plan fills the
two slots of the mapping that `MAPPING-PLAN.md` section 0 leaves unbuilt, D (the print's common
part) and S (the scanner's), on the shape the owner sketched on 2026-11-20: the survey isolates
regions; a worker between survey and placer looks at the pixels for the sawtooth and hands the
windows what they need; placement reads it; a later worker refines the term from what placed and
from certified cells. His words: "work out in detail what the right-shaped solution is for the
receiver ... propose a specific workplan that takes isolation, abstraction, simplicity of concepts,
and good use of the available mechanisms into consideration ... i'm looking for something
elegant"; "if we can learn from the work of 'blind step repair of the e049 scans' conversation and
tooling, we should"; and the fundamental question, "sawtooth is _not_ a receiver problem, but
should be solved before sheets arrive at the receiver. would that be the better approach?"

Section 11 names what is the owner's to decide. "(inf.)" marks arithmetic or
reasoning, not a reading; where a claim is about the code it names the line.

On 2026-11-21 the owner ordered the measurement and the build ("measure and build this") with
three rulings. Every page stands on its own, so D is never pooled
across pages: the printer has its own variance with a different starting point per page, the
engine's rasteriser may drop lines at different places per job or page, and each sheet sits
differently in the print area; captures of one page share the print's terms and differ in the
scanner's. D and S are of a general form, on both axes and with both signs: a scanner may double
lines as well as lose them, a print route may repeat dot lines. Nothing in the detector, the
facts or the fixtures assumes the defect of experiment 049 (one dropped line in 47 on both axes,
a comb of eleven joints on the scan columns): the fixtures carry other schedules and other combs,
and this print is one of them.

## 1. The model on one page

```
v  = u + D(u) + D_p(u)     (a) the print: all planes, then plane p       page cells
x  = J_w v + o_w           (b) the pose of window w                      native px
x' = x + S(x) + S_c(x)     (c) the scanner: all channels, then channel c  native px
y  = (x' + 1/2) / s - 1/2  (L) the level                                  level px
```

Built: D_p (`PlaneField`), J_w and o_w (`Placement`), L. This plan builds D and the joints of S.
The scanner's carriage curve (about 6 px over a page on the Canon, the study's DIGEST) and the
per-channel term S_c stay unbuilt and are named in F10. The numbers below are page 7 of
experiment 049 at 2400 dpi, printed by `example.py` from the lab's line list and one placed
window of the stopped decode of 2026-11-20 (`docs/reviews/step-terms-panel-2026-11-20/example/`).

**D, the print's common term.** Along each page axis a sorted list of dot lines dropped or
repeated. A line is the index t of the cell it changed, with the size d in dots (k dots per cell
from the format row, `color_sites.cell_dots_of`; here one) and the sign s_t: +1 for a dropped
line (the cell kept k - d of its k dots), -1 for a repeated one (the cell holds k + d), both
admitted from the first fact on. For a continuous position u along the axis, in cells by edge:

```
D(u) = - sum over lines t with t + 1 <= u of s_t d_t / k          (the whole dot lost before u)
       - s_t d_t / k * (u - t)   for the one line with t <= u < t + 1  (a ramp through the thinned cell)
```

so after a loss the thinned cell's centre sits half its lost dot early and every cell after it a
whole dot, after a gain the other way, and the map is piecewise linear with the breakpoints at
the cells' edges, monotone where the lines on an axis share a sign. Page 7: 141
row lines (gaps of 23 and 24 cells, with eleven irregular gaps of 16 to 34) and 98 column lines
(gaps of 23 and 24); the lab's device pitch 8.017 (y) and 8.022 px (x) against the page's mean
lattice 7.842 and 7.833 px, the ratios 0.978 and 0.977. D belongs to the print: the same raster
lines in every plane (the field keeps the registration between planes) and in every capture of
the same sheet. Not to the job: by the owner's ruling of 2026-11-21 every page stands on its own
(the printer's variance per page, the engine's placement of the drops per job or page, the
sheet's seat in the print area), so this job's seven pages sharing one schedule is a fact of
this job, never an assumption. Its first home in the receiver is the capture that shows it
(section 3), its pooled home the captures of the same page whose measured schedules agree
(section 9). The
empty list is the identity and is written explicitly.

**S, the scanner's joints.** Along each scan axis of a capture a sorted list of joints (position
X_j in native px, the first pixel after the band, and a signed size l_j in px: positive where the
scanner lost pixels, negative where it doubled them): `S(x) = - sum{l_j : X_j <= x}`, monotone
where the joints on an axis share a sign. On the Canon flatbed the joints lie on its sensor axis,
the scan columns, and are straight in the scan frame; page 7 has eleven, 1728 px apart, losing
3.0 to 3.7 px each (the lab's list), at the same columns on nine captures a month apart (DIGEST);
its carriage adds events on the row axis (a row event at scan row 25156 that the pilots see,
DIGEST), and another scanner, the HP, may carry its joints on the lines. So the fact holds both
axes and both signs, and the detector looks on both axes (the blind detector left row-axis
joints unclassified; the port classifies them). S belongs to the scanner and to the capture: it
varies with the scan and with the sheet's seat on the platen. With no scanner identity admitted
it is keyed by capture, written by the profile and revised by nothing in this plan (a pooling by
agreement across a run's captures is phase 2's, section 9).

**The profile, the capture's own view before any cell exists.** `CaptureSteps`, keyed by capture,
written once by the `steps` row from the pixels: per survey region the dropped lines as polylines
in native px with their size in dots, sign and class; per capture the joints on both scan axes.
It is what one
capture's pixels show of D and S before a pose maps pixels to cells: S exactly, D as one capture
sees it, with the lines' positions in px and not yet in cells. The device pitch per axis the
detector measures is reported in its event and not stored: nothing in this plan reads it (the
survey's scale-free step will, F10). On page 7 at 2400 dpi the blind profile found the 141 row
lines at their place (the per-line medians scatter with a MAD of 0.27 px about one constant per
axis, the END convention's: -0.36 px on rows with the red reference, +0.65 with the mean of the
three channels), 90 of the 98 column lines within a quarter cell of their constant (+1.45 px)
with the red reference and 95 with the mean of three (+0.20 px), 8 of 11 joints, and called 3
joints dropped lines, one of them the joint inside the example window
(`measure/e049_blind_steps/README.md`, T2 and the mean-of-three table; the example's tables 1
and 8). A blind list injected into the receiver therefore carries misindexed column lines on this
page, which the F2 to F4 measurements read against the lab's list as well. A joint written as a
dropped line enters D as a 1/k step at a cell that is full: on this print 4.0 px where the joint
lost 3.0 to 3.7, so the positions after it are off by under a px and one cell carries a thinned
label it does not deserve; F5 and F6 count that class.

**The port (F5's first half, done).** `lib/step_terms/` is blind.py with its method intact: on
page 7 at 2400 dpi its line list equals blind.py's mean-of-three list to the bit (141 row lines,
101 column lines, 8 joints, the pitches, the joint lattice), and compare.py gives the README's
table again (rows +0.650 px, MAD 0.246; columns +0.201, MAD 0.133; 95 of 98 at place; joints 8 of
11, none false). Serial, one 2400 dpi A4 capture costs 266 s and 2.3 GiB: 162 s in the band stage,
which is one function and can fan out, and 104 s in the pools and the per-line measurement,
serial in blind.py too. It takes k from the format (the squared profile is the k-th power), reads
joints on both scan axes, and carries no constant of this print: the 47-cell period, the 1728 px
comb and the dpi enter no computation. One change of method, with no effect on page 7: two pooled
lines closer than the pooling window are merged, which a clean fixture needed. Its positions are
edge coordinates (the boundary between px E - 1 and E reads E); the receiver's native px are by
centre, so `CaptureSteps` stores E - 1/2, converted once at the fact's birth and pinned on the
fixtures' truth lists. Limits the fixtures showed on 2026-11-21, owned by F5's remainder: on the
2400 dpi c2-cmy base (`CMY_C2`, 3 px dot gain, channel offsets) the detector reads the pitch as
11 px against the 8 px cell, so its lines and joints there are false (91 and 145); axis-aligned
lines are classed as joints; some lines on the K base are written a cell off. Measured and
bounded on 2026-11-21 (`17c4b070`): the c2-cmy case is the dot gain, 3 px on a 4 px dot, which
splits the ink's edges onto lattices 2g px apart so that the k-th power refinement walks off
the cell line (the plain pass-1 line reads 8.000 px on every band, the refined one 10.5 to 11.8;
gains of 0, 1 and 4 px read 8.000, 2 px reads the dot line); no change keeping page 7
bit-identical makes that page measurable, so it is a bound of the method,
`PASS1_MAX_DEPARTURE` = 0.10 on the median departure of the refined pitch from the plain line
(the sims 0.0, page 7 0.024 and 0.020, the c2 family 0.33 to 0.41), and a capture over it is
measured False with that reason. A second bound, `PASS1_MIN_CONTRAST` = 10 (the median band's
plain line over its spectrum's median: noise 2.8, prints 67 to 423, page 7 110 and 86), stops
paper noise from reading as lines. With both, all 38 clean captures the slow lane decodes hold
no line and no joint, nine of them measured False with a reason. Not covered by any bound: a
plain line at the dot pitch (p / k), which a check of the measured device pitch against the
declared pitch would catch in the row; named, not built. The axis-aligned classing is the
fixtures' zero tilt: a scan-frame line and a lattice-frame line coincide there, which no real
scan does, so the fixtures owe a tilted variant (section 8). Measured on the tilted fixtures on
2026-11-21 (`a2149e56`): with 4.5 mrad of tilt every planted line of the K and P fixtures is found at
place as a line with the right sign and no false joint, and the method needs about 1 mrad (at 0.5
mrad a few lines still read as joints). The colour fixture's one-dot joints (2 px at 1200 dpi,
the size of a dot) are still written as dropped lines there, because the frame test reads the raw
split positions, which follow the lattice, where each such line's own END polyline is straight in
the scan frame; and at 15 mrad the 4 px cell's pass 1 refuses because the band is projected
straight and drifts a cell. The two detector changes owed, each with page 7's list as its
bit-identity bar: the frame read from the END polyline's slope against the lattice's, and the
pass-1 projection sheared by the estimated tilt. The row's declared-pitch check (`b7be28e1`,
`DECLARED_PITCH_TOLERANCE` = 0.15: page 7 departs 0.1 and 0.3 %, the clean sims under 1e-5, a lock
at a dot multiple by at least 1/k) closes the dot-pitch line: a raster the detector reads at 4 px
where 8 is declared is measured False naming both pitches. The two detector changes landed on
2026-11-21 (`30973bca`), page 7's list bit-identical but for timing: the frame from the END slope (a
lattice-frame candidate measured in enough bands is the scanner's when the lattice drifts at least
a cell across its extent and its own END slope is under 0.2 of the lattice's, read from its four
nearest candidates' slopes, since the bands' tilts are biased by up to 1.1 mrad on page 7; the rule
writes 'scan' only; page 7's ratios are 0.34 and above, the colour fixture's one-dot joints 0.00 to
0.08) finds 4 of the tilted colour fixture's 6 lossy column joints as joints with the right sign and
no false joint (3 at place by the quarter-cell rule, one at 1.64 px), the two missed lying on or
beside a printer line; its doubling row joints are still read as two-dot lines, their ENDs following
the lattice, which needs another reader; and the pass-1 shear (a tilt-free tilt per band from 32 px
slab pairs, the band re-read sheared by it when the median band drifts half a cell or more, the
sheared reading adopted only above the contrast bound, page 7 at 0.02 and 0.07 cell of drift
taking the straight path bit for bit) reads the P fixture's 4 px cell at 15 and 20 mrad with every
line at place where pass 1 refused it before. The third change, owed: a line the content reader
flags as misplaced or unclear is re-measured a cell either side and the END with the clean loss
signature kept, before the fact is born; on page 7 the flagged lines are the five columns F7 found a
cell off, 13 % of the uncertified tile-planes.

**The schedule gate (2026-11-23, the owner's order: "if we don't have a suspicion for sawtooth, the
exclusive and expensive 5' run should not even happen; we still want D and S eventually, but not as
a hard precondition"; docs/TODO.md's precondition line, idea (a)).** On every healthy capture the
row wrote false lines and joints (`measure/e049_steps_detector/`, `measure/steps_sheets/`), and
every capture's windows waited minutes for them. The separating statistic is pass 1's own: per
band the plain line's pitch over the device pitch, `f0_blind_pitch / pitch`; the shift is how
far the twelve bands' ratios stand from one, the spread their 1.4826 x MAD. A schedule moves the
plain line off the device line by the net phase it steps in every band alike. For k >= 3 the
ratios are read as they are, |median - 1| and their spread; for k = 2 they are FOLDED about one,
|ratio - 1| per band, since the line pair f_dev (1 +- e) carries equal power and the bands read
either side (page 7 at 2400 dpi, the row's region 0 rows: the unfolded ratios' median 0.9991 and
spread 0.0345, folded 0.0240 and 0.0037). The fold is k = 2's alone (the review of 2026-11-23): at
k >= 3 it would turn a clean axis's symmetric band scatter into a shift, about 0.67 s at a spread
of 0.59 s for scatter s, passing both bounds near s = 0.016. `lib/step_terms._axis.suspect_axis` is exactly
pass 1 with its verdict: 'schedule' where the axis passes pass 1's bounds, the shift is at least
`SCHEDULE_MIN_DEPARTURE` = 0.010 and the spread at most `SCHEDULE_MAX_MAD` = 0.010, 'no schedule'
otherwise, pass 1's refusal as it was. Measured on the shift as read: the 14 stepped e049 scans
0.0195 to 0.0238 (spread up to 0.0052), the stepped fixtures 0.0108 to 0.0216 (spread 0), clean
whole pages (the 14 twins, e042, e044, e046, the stage-4 K page) 0.0003 to 0.0036 (spread up to
0.0047); on the healthy cut sheets' 488 measured scrap axes 6 pass both bounds and go to pass 2.
`analyse_axis` runs `suspect_axis` as its pass 1, so there is one implementation, and the default
`measure_profile` is unchanged: page 7's list equal leaf for leaf (179,793 leaves) but for
timing. `measure_profile(..., suspicion_only=True)` returns the two verdicts;
`schedule_only=True` runs pass 2 only on an axis with a schedule (pass 1 handed on, so such an
axis is the default's to the bit: page 7's whole raster reads a schedule on both axes, shift
0.0238 and 0.0204, 141 and 69 strong dropped tracks, and its list is equal leaf for leaf too), the
others measured with no line. The row
(`plugins/steps.py`) takes `schedule_only` per region; after pass 2 a second barrier at no cost,
`SCHEDULE_MIN_STRONG_TRACKS` = 3 strong dropped tracks, under which the axis is written with no line,
verdict 'unconfirmed' (measured 2026-11-23 on the axes past the gate: the six scrap axes 0 and 1,
the stepped pages' small regions 0, 0, 0 and 3 (page 7 at 2400 dpi, region 6's columns 3), their
main regions 65 to 141, the fixtures through the row 9 to 26; on clean whole-page axes, which the
gate stops before pass 2, 0 to 7, so the count is no separator there and the barrier is the
scraps'); the joints come only
from regions whose full pass stood, and where more
than one did, a joint is kept only where two of them read it within one device cell (the
confetti fixtures' false joints, 42 and 43 a capture's axis on the colour platen, 36 and 38 on P,
fall to 1, 0, 0 and 0). The verdicts ride `StepsMeasured` (`StepsAxisMark.schedule`), pane A's
text line naming an axis without a schedule by its numbers. Cost: on e049's lab-repaired 2400 dpi
twin of page 7 the row's job took 17.5 s against 145.0 s before (serial, one thread; 3 false
column lines before, none after). Deferred, by the owner's "not as a hard precondition": S on a
capture with no schedule, so an S-only capture gets no joints from this row (the S-only fixtures
at the row level carry none); a later background row reads it (TODO idea (b)). What the gate
cannot see: a schedule whose phase steps cancel modulo the cell, a loss beside a gain of one dot,
or at k = 3 one-dot and two-dot losses (a two-dot step is the one-dot gain's phase): the fixture
steps-k-irr-d2's page rows (every third line two dots) read a shift of 0.0049 and are written
with no line, against 3 lines before; the S-only fixtures' axes read 0.0028 to 0.0048, so no
threshold separates the two (`test_h3_steps_gate` pins it as the expected miss, every other
stepped fixture's axis passing the gate with the ungated fact). Nor can the two-region joint
agreement keep a true joint that only one region spans: joints sit at fixed scan positions and
disjoint survey regions need not overlap there, so on a stepped multi-region capture a joint read
by one region alone is dropped; joint recall under that rule is not measured. The slow lane's 36 decode records are identical to the tree
before the gate (`_h3_decode_diff`). Not measured: page 7's region crops through the full row
(their pass 1 reads a schedule on both axes of region 0, its rows only by the fold), the gate on
real decodes.

**The sign, and who reads it.** A step's size is measured on the lattice phase modulo one cell,
and for k = 2 that phase carries no sign at all: a dropped dot line and a repeated one both shift
the lattice after the line by half a cell, the periodic structure is the same, and the plain
spectrum shows the same symmetric pair of lines about the device pitch either way. The port
measured it: the stronger line is the lower frequency on every k = 2 fixture and on page 7 (rows
8.192 px against the device 8.008), where a print that only loses lines would read "gain". So
the fourth draft's net reader is withdrawn. The sign lives in the content at the line: a gain
duplicates a band (a dot row, a few pixel columns), a loss removes one. Three readers. For k >= 3
the phase step's direction tells (2π/3 against 4π/3), and the port reads it (the k = 3 fixtures:
dropped +1, repeated -1, both axes). For any k a repetition test in the raw pixels at each
measured line: the content across the line equals itself at the band's width where a band was
duplicated and not where one was lost (a thinned cell shows k - d dots of self-similar content,
a fattened one k + d; at a joint the same test, where run lengths alone cannot tell a loss of l
from a gain of p - l). And the pilots and the addresses placement reads, for an axis that mixes
both and as the judge of last resort at phase 2. The port writes sign 0 with its reason where it
cannot read one; a profile with sign 0 gives placement two hypotheses in order, loss then gain,
which is the mirror pair about the device line (section 6), and the measured print needs the
first. F5's second half builds the repetition test; every consumer treats the sign as data.
Both rules were built on 2026-11-21. The axis rule (`b7be28e1`, in `capture_steps_from_profile`, so
the detector's own output is untouched and the fact carries the resolved signs): an axis with at
least three read lines that all agree and no conflict among them gives its unread lines that
sign, reader 'axis'; a mixed axis, fewer than three read lines or a conflict leave the axis as it
was; on page 7 the 23 unread column lines take +1 and nothing else moves. The second hypothesis
is judged by the whole chain (`98830ddf`): when the first hypothesis fits and anything after the fit
refuses (support, the word lock, the chain or cold consult, the audit) the gain hypothesis runs
through the whole chain, and both samples are declared in stage A's union bound as every stage
declares every slot, 2 x 147,456 for a 200-cell window against the 290,537 the false-accept
limit allows, the cold floor two higher on a two-hypothesis window; on the generator's rasters a
gain print with every sign unread places under gain, within 0.012 cell, after the loss
hypothesis fitted its mirror line and its word pass refused; a clean raster is unchanged.

Built on 2026-11-21 (`27af745c`, `lib/step_terms/_sign.py`): the cell test reads bands one dot
wide at the line's END and at the changed cell's start and one cell beyond each, against the
levels of the cells beside the step; the copy test reads a joint by the mean squared difference
of the band before and after it against the content's accidental copies three to seven cells
away. Measured: on the synthetic rasters every planted sign is right at k = 2 and 3, lines and
joints; on the stepped fixtures no joint reads wrong and one line does (a lossy joint 14 px
before it added its 2 px to the line's step, so the phase reader read gain), the d = 2 losses at
k = 3 end in conflict (the content reads loss, the widths gain); on page 7 all 141 row lines and
all 8 joints read loss, 77 of the 98 printer column lines read loss and 21 stay unknown (ten under
the contrast gate, eight consecutive ones unclear a cell after, two misplaced, one with a joint on
it), none reads gain; the reader costs 43 s on the page (303.6 s in all). The contrast gate (0.1)
and the median aggregation were set after a first run on page 7, so the page is in-sample for
them, as `_params` says.

**The pose, and how the terms enter a window.** The pose is the window's own lattice as placement
fits and stores it: the mean lattice the spectrum shows (decision 1; the device lattice is the
same map with the affine part moved into J, and the window's own lines convert one into the other:
with the dots lost summing to sum d over L cells, `p_mean = p_dev (1 - sum d / (k L))`, which
reproduces the repaired twin's 8.036 px from this window's 7.874 and 7.853 px to 0.02 %). The
terms enter a window as their non-affine part, `D_w = D - line_w`, S_w likewise in level px,
where line_w is the affine part of D over the window, which the convention of MAPPING-PLAN
section 0 gives to the pose. Built exactly, not to first order: `D_w = (D - line_w) / (1 +
slope_w)`, because the mean-lattice pose holds the line's slope in its 2 x 2; the first-order
spelling leaves up to 0.009 cell on the K fixtures, the exact form under 5e-13 px
(`lib/page_terms.py`, 2026-11-21). Two gauges define that line. The first draft took the
pose-consistent one, the slope `p_fit / p_dev - 1` from the pose's fitted pitch and the profile's
device pitch: the term then also carries whatever the fitted pitch is off by, so the sampled
points follow the lines even where the fit's pitch is wrong, at the price that the device pitch
must be known at the window. The profile's is the page's (8.017 px on y, where this window's own
lines give 8.033; the blind estimate differs from the lab's by -778 to +393 ppm), and over the
example window the page's device pitch would move the term by 0.7 cell on y, the window's own by
0.3. This draft takes D's own least-squares line over the window's planned cells, per axis: the
term depends on the lines alone, and the pose's fitted pitch error stays in the pose, where it
is the fit's to remove: on the example window 0.3 cell over 200 cells on y and 0.001 on x,
which the refinement cannot touch, since it fits angle and translation and never scale. That is
the "two estimators of one slope" the first panel's refuters named, now with its size: the
spectrum's pitch and the lines' density disagree by 0.15 % here. F3 measures both gauges on the
stepped fixtures, where the truth is known, and the remedy for the chosen one, the pose's pitch
taken from the lines inside the window or a refinement that fits scale, is measured there
before it is built. On the example window the least-squares slope is -0.0212 (y)
and -0.0214 (x) cells per cell; D_w runs between -0.23 and +0.24 cell, up to 1.9 px; a measured
line's END lands at the edge after its thinned cell to within D_w (mean +0.01 cell, sd 0.06 on y;
-0.12 and 0.14 on x, where a joint sits inside the window; the rounding margin of the thinned
cell's assignment is 0.006 cell on one column line). One joint crosses the window at its 14th
column, 3.68 px lost, nearly half a cell (0.47) over 186 columns; the pose absorbed most of it as
a translation, and after the gauge S_w spans +0.36 to -0.11 cell.

**The two directions, one module.**

```
to_pixels(pose, cells, shift_cells, shift_px)   cells + D_w + shift_cells -> J, o -> + S_w + shift_px
to_cells(pose, points_yx)                       x - S_w -> the affine inverse -> u - D_w(u), closed form
```

Both carry the terms, which the pose holds in its own frame (`Pose.terms`). Each term is monotone
and piecewise linear, so the inverse is one `searchsorted` on the breakpoints' images; on the
example window the bare affine inverse lands in the right cell at every tested cell centre (its
error is D_w, under a quarter cell) and the corrected one leaves 2e-13 cells; the inverse is
defined at every px, not only at centres, by the ramp above, and F1 tests it at random px with
S at four turns and three scales. Why both directions: the chain predicts a neighbour's origin
from an anchor's affine; with the mean-lattice affine it errs by 0.05 and 0.09 cells, with a
device-lattice affine and no D by 4.0 cells on x (seven lines and a joint between the two
origins), beyond the chain's three-cell search. The device form therefore needs D in the inverse
from the first chain hop; the mean form does not.

**The frames.**

| frame | unit | centre or edge | function |
|---|---|---|---|
| page cells | cells | by edge; a cell's centre at +1/2 | - |
| window cells | cells | the window's quarter turn and page origin | `CellFrame.window_cells`; `CellFrame.page_cells` for K's readers |
| native px | px | by centre | `to_pixels` at scale 1 |
| level px | px | `y = (x + 1/2)/s - 1/2` | `level_affine`, `from_level` |
| the crop's lookup space | px | the aperture's centre, `aperture.lookup_yx` | `crop_frame` (what `_level_origin_yx` spells, place_pass.py 148-165) |
| the profile's px | native px | a line's position is the END of its thinned cell, the edge after it | `steps_in_window`: the profile's lines into a window's cells through `to_cells` |

**Invariants.** (1) Empty terms give today's points and today's cells to the bit, on every
reader. (2) `to_cells(pose, to_pixels(pose, u))` returns u at every cell and at random px,
thinned cells included, at four turns and three scales, with and without S. (3) A term value is
never an admission condition: no gate reads `Terms`, pinned by a source-reading test. (4) The
field and the terms are one sum, `v = u + D + D_p`; D never enters through the field's doors.
(5) The pixel-to-cell direction carries the terms wherever the cell-to-pixel direction does: one
tie per probe. (6) One module names the terms' arithmetic, the chain's solve included. (7) A step
carries its sign and size; the detector writes the sign it reads, and the fixtures of section 8
carry both signs on both axes so that every consumer is exercised on each.

**What the example leaves open, owned by F3.** On x the measured cell positions show a step of
about 0.2 cell between the window's 53rd and 99th columns that neither D nor S explains; and the
pose's 0.3 cell drift on y is the fit's. F3's fixtures separate the two: a planted pose error
against a planted unexplained step.

## 2. Where the sawtooth is solved: the debate

| approach | what it is | verdict |
|---|---|---|
| A. repair before the receiver | the blind pixel repair as an operator's tool, the receiver untouched | the bar and the instrument, not the architecture: an operator step per scan, a second capture identity the receiver cannot police, false lines baked into pixels, no rotated scraps, no attribution, no refinement |
| B. measure before, consume inside | a term pass writes the profile; the mapping consumes it; nothing revises it | the lawful core, and this plan's first half: every piece has a measurement behind it; "never revise" is an unmeasured bound |
| C. terms inside the receiver | this plan, with a later refinement from placed windows and certified cells | the owner's model with its slots filled; its first draft's refinement only re-indexed the detector's own lines, which adds no evidence |
| D. resample at intake | device-pitch rasters built once from the terms | folds the print and the scanner silently into the raster, the thing the mapping was written to end; no scraps; a refinement means a re-intake |
| E. placement finds the steps itself | the pilots' ratio-and-phase estimator from placed windows, no pixel detector | the only refinement measured on this material (from 614 placements, 43 % of the page, 140 of 141 rows and 97 of 98 columns; none of 522 false proposals on the clean print; its held-out rule also accepts a schedule with 70 % of its lines one cell off), blind to the joints unless S is first removed in the scan frame, and starting from two word locks and a broken chain |

The facts that decided it, with their conditions: at the receiver's own aperture and with the
geometry taken from the truth, stepped sample positions read 1.916 bit a cell against 1.923 on
the repaired raster and 1.609 with one affine a window, so the read does not choose between a
pixel repair and a term; the thinned cells read 0.260 stepped against 0.257 repaired at that
aperture (cyan, the lab's repair, the truth's stepped centres); placement's loss is the chain's
lattice, not the word route; and the blind route closed the volume with the analyzer
(`scratch/e049-blind/ladder-all-blind/close.json`: verified, 22,399 certificates from the
receiver and 12,369 from the analyzer against k 23,058, the stage-5 payload), a fact experiment
049 still lists as not shown. On the 2 ppc level the record is conditional: the mean-lattice
prior taken from the truth with a 3 % gate places 0.47 of the windows on the untouched level,
whose true pitch is 1.96 px a cell, and 0.65 at 2.00 px (the study's rungs table), against 0.80
on the repaired raster; at 1.96 px the level's own alias, which strikes the clean e046 print too,
is in play, and that belongs to the ladder, not to this plan. What the study measured as the
placement lever was the tight gate ("the tight gate ... is what places the windows", DIGEST),
not the annulus this plan proposes, which no harness has run yet (section 6, the first
measurement).

**Adopted.** One fact (the profile) and one application (the mapping), with the estimators
swappable behind them: from B the first estimate's place and discipline, from C the application
in both directions, from E the refiner, from A the bar. The owner's instinct holds in the
application: only placement holds page cells and scan px together, and only there do D and S
separate, does the END convention vanish and does a thinned cell stay a known cell. It does not
hold in the first estimate: the pixels give the lattice and the lines before any window exists.

The critic's additions, each outside this plan's build and each named because the plan's size
depends on them: prevention at the print (a page box no larger than A4 so an automatic scaler
can only enlarge, a filter check of the queue's output, a ruler on the first sheet: four scaled
prints in three weeks put the recurring fault in the route); the read as the lever on M (the
thinned cell as a labelled state with pilot-trained taps: on page 7's 520 held-out tiles at
truth-fed positions, stepped sampling leaves magenta at 0.19 of tile-planes above rate and the
equaliser reaches 0.98); the scanner's field as its own fact (the joints and the carriage curve
are constant on a scanner, present on clean prints, and removing them in the scan frame before D
closes the comb trap that makes the pilots take joints for steppers); D keyed by the measured
schedule (the ratio 0.97870805 fits all seven pages of this job; the second print of page 1 reads
0.97978), which the owner ruled out as an assumption on 2026-11-21: pages of one job need not
share a schedule, so D stays per page and this job's agreement is a fact of this job; placing once per capture and
reading at every level (the coarse levels by prediction, so no window at 2 ppc runs a spectral
fit); and two measurements on stored material (section 6).

## 3. The facts

| fact | key | frame and unit | content | written | durable | identity |
|---|---|---|---|---|---|---|
| `CaptureSteps` | capture | native px by centre (an edge is a half-integer: the detector's E becomes E - 1/2 at the fact's birth) | per survey region: the dropped lines as polylines `[cross, along]` with `dots`, `sign` and `kind` (drop, drop with a joint on it); per capture: the joints on both scan axes `(axis, position_px, size_px, sign)`; `measured` (False for a capture outside the detector's range, which gets an empty profile and says so; a grey capture is measured on its one plane) | once, by the `steps` row | yes, folded before the windows | no lines, no joints |
| `Placement.print_steps` and `Placement.scan_joints` (new fields, default empty) | window | window-local cells; level px of the pose's level | the terms the pose was fitted with: per local axis the stepped cells (int16) with dots and sign (int8), and the joints crossing the window (position in level px, signed size), beside `local_cells_yx` (data.py:145); `affine_changed` (store_folds.py 477-485) gains both, so a refit that moves only a slice wakes the readers, pinned. A reader's pose is built from the placement alone (`pose_for`, section 5), so no reader reads a term | by placement and by any refit | with the placement | empty |
| `PrintSteps` (phase 2, section 9) | capture-page, fixed at birth | page cells | per axis the sorted stepped cells with dots, sign and support; the store derives, on values, which captures of the same page agree on their schedule, and the solve pools over that set and never across pages (the owner, 2026-11-21); its own revision, `steps_revision`, carried in the snapshot and in both refinement bases | by `steps.refine` | yes, beside `PlaneField` | an explicit empty list, never an absent fact (PAGE-FIELD-DESIGN I13) |

S's slice rides in the placement like D's (the owner, 2026-11-21: the terms are the mapping's,
and a reader must not assemble them), so an S revision at phase 2 reaches a window the way D's
does, by an owed refit, and no door reads the capture's profile. Built on 2026-11-21
(`6952c621`): `CaptureSteps` holds a `StepAxis` per analysis axis, each with its own `measured`
and `reason`, so an unmeasured axis never reads as the identity; `print_steps` is, per local
axis, (cells int16, dots int8, sign int8); `scan_joints` is, per level axis, (position float64 in
level px, signed size float64); the half-pixel conversion lives in one function,
`capture_steps_from_profile`, which the injection instrument and F5's row share. The slice a placement carries is a fitted output, as `local_cells_yx` is: it depends
on the pose's phase, and "sampling geometry and the detector fitted for it are one version"
(PAGE-FIELD-DESIGN section 2.7). Two prints of one page in one run (page 1 of e049 was printed
twice, at 97.87 % and 97.98 %) are two captures with two profiles and two capture-pages, which a
page key could not hold and a capture-page key with agreement derived on values can.

What a new fact touches, read off the tree: data.py; descriptor.py `KEY_KINDS` 49-56 and
`TERMINAL_FACTS` 65-76; a store cell and accessor; a branch of `_Folds._fold` (store_folds.py
168-206; the file is at 992 of its 1000 lines, so the new folds go into a `store_folds_steps`
module the dispatcher imports, named in F1); `snapshot.FAMILIES` 55-65, `collect()` 81-148 at
its dependency position and the nested classes in `_CLASSES` 67-69; the pinned sets
`KEY_KINDS_GOLDEN` and `KEY_CONSTANTS_GOLDEN` (test_h3_descriptor.py), `DURABLE` and
`LEFT_BEHIND` (test_h3_snapshot.py), `_h3_facts.BUILD` and `PREREQUISITES`, `STORE_CELLS`,
`FOLD_DISPATCH_GOLDEN` (test_h3_schedule.py), `FOLD_WRITE_MAP` (test_h3_store_wakes.py);
SCHEDULE.md's generated block; API.md sections 2, 6b and 9a. Each step of section 10 names the
sets it moves.

## 4. The rows

| row | subject | born by | reads | eligible | stage, cost | retire | produces |
|---|---|---|---|---|---|---|---|
| `survey` | capture | `Capture` | () | as today | survey, 10 | surveyed | `CaptureSurvey`: the frames and the plan total; the window mint moves out of its fold |
| `steps` (new) | capture | `CaptureSurvey` | () | no profile yet | steps, 10 | measured | `CaptureSteps` |
| `place` | window | `Window` | as today (place_sched.py 359-377) plus, from F1, `(KEY_WINDOW_STEPS, wid)` | as today | as today | as today | `Placement` with `print_steps` |
| `steps.refine` (phase 2) | capture-page | `Placement` | its own key | its own revision moved | solve | never, as `fields` | `PrintSteps` |
| `steps.collect` (phase 2b) | capture-page | `Placement`, `Certificate` | its own reads, born on K too | placed on the page | collect | page done | the step observations from certified cells |

**The mint.** The windows are minted by whichever of the pair folds second, `CaptureSurvey` or
`CaptureSteps`, the pattern of `tiles.cond` (API.md "whichever lands second"): today's loop of
`_fold_survey` (store_folds.py 239-243) moves into one `_mint_windows(capture)` called from both
folds, with the frames and the plan total left in the survey's fold, in the same order over
`capture.levels` and the regions, so window ids and ordinals do not move (the one-worker records of
`measure/mapping_ab` prove it; API.md section 7: one worker is the reference for every gate). So no window exists before its capture's profile, by
the owner's order (survey, then sawtooth, then placer), with no wake, no re-birth and no
eligibility wait; `born_by` is one `isinstance` (engine.py:500). An injected profile (F1's
instrument) folds at replay before the survey job and the survey's fold then mints; the `steps`
row finds its profile present and retires. A snapshot that holds windows of a capture without its
`CaptureSteps` fails at the fold with an integrity error that names the capture, the receiver's
own kind of refusal (store_folds.py 205-206), not a format guard (snapshot.py 19-22; API.md
1438-1442). A `steps` job that raises ends the decode, as a raising job of every row does: the
engine's merge takes the job's result with `future.result()` (engine.py 783-785) and so re-raises
its exception, with no per-job exception path (amended 2026-11-24, the suite plan's step 8, on the
owner's answer recorded in docs/reviews/step-terms-tests-2026-11-24/PLAN.md section 8; pinned by
`test_h3_steps_facts.test_a_raising_steps_job_ends_the_run_with_its_own_exception`, a stub row
through the engine, step 4, `c247ec16`: the run raises the job's own exception, the capture holds
no profile and no window, no JobDone) [2026-11-27, SAWTOOTH-SPLIT step 6: that test left with the
`steps` row on 2026-11-26 (`7f77b1a0`); the receiver runs no detector job now]. Superseded: "A `steps` job that raises leaves its capture
windowless, which the run reports", a drafting assertion of 2026-11-20 (the third draft,
`2fca12e6`) that was never built. The alternative,
windows minted by the survey as today with `place` waiting on a `(KEY_CAPTURE_STEPS, cap)` read,
adds a key kind and a read on every window of every capture for the same latency (both wait for
the detector's run); the mint when the second of the pair folds adds neither and keeps the
owner's order literally. Built on 2026-11-21 (`6952c621`, `store_folds_steps.py`): `_mint_windows`
with the readiness predicate `profile_expected` (`STEPS_ROW_BUILT`, False until F5, so the survey's
fold mints as today and the ids, ordinals and seating order are proven equal to the old loop's
and to the control's 966 recorded windows); the fold refuses any second write of a capture's
profile, identical or not, which F5 revisits when the row exists (the certificate fold accepts an
identical re-fold, and two workers may run one job); the routing is the store method
`steps_moved_windows`, for a revising fold to call at phase 2, since a terminal fact's fold may
name no key (test_h3_lifecycle); the resume check stands, inert until F5. The row landed on
2026-11-21 (`17c4b070`, `plugins/steps.py`): born by the survey, reads (), stage "steps" at the
survey's price, retiring as measured; its job opens the native planes through the survey's own
view and runs the detector once per survey region on that region's crop with its origin, since
the regions are crops of one raster, and merges the joints across regions (readings within a
cell are one joint, the one measured in more bands kept; opposite signs give 0 with the reason);
every conversion goes through the one function. `STEPS_ROW_BUILT` is True, with one refinement
of the readiness rule: a profile is expected when the row is built and the capture has a raster
declared, which every capture of a decode or a resume has, so that the benches that fold facts by
hand keep the survey's mint. An identical re-fold is accepted by value, a different one is the
integrity error; the resume check is live, so every snapshot written before this row fails at
its first window's fold naming the capture (decision 5, built as the plan says). Cost: 2 s on a
grey 1200 dpi K sim, 6 to 7 s on a colour sim, 4 s on the refused c2 sim, 303 to 352 s on page 7
at 2400 dpi; at one worker the K and colour sims decode identically to the tree without the row,
every compared field and the push order of every other row equal, one job more. The row holds
each measured axis to the declared cell pitch (the format's at the capture's dpi, the pitch every
frame is built on) and resolves the unread signs per axis before the fact is born (section 1).

**The detector's job.** It runs over the capture's survey regions, serially, on the native planes
the survey already opens (`native_view`, survey.py 791-801; one plane for a grey capture, so
`combine_channels` has a one-plane branch). The serial cost is measured: 266 s on page 7 at 2400 dpi (28,064 x 20,416 px, three planes), 162 s
of it in the band stage, 104 s in the pools and the per-line measurement, 2.3 GiB; blind.py at 8
workers took 228 s. Every window of the capture waits that long, four and a half minutes on a 2400
dpi A4 page; the row stays one job per capture at phase 1, and the band fan-out (band rows and a
pooling fold, the two serial stages after the bands as one job) is named for the step after F6
if the wait is measured to cost. Phase 1 as its own row rather
than inside the survey: the survey job stays byte-identical, the detector gets its own contract,
tests, job count, price and A/B, and one writer owns the fact.

**The wake.** A window's reads are fixed at birth and a retired row takes no new ones (API.md
section 6a; engine.py 529-541: a re-birth of a retired bookmark is counted and dropped, of a live
one appends reads and pushes nothing). So the key a term revision wakes a window on is declared at
birth, `(KEY_WINDOW_STEPS, wid)`, and the store routes a revision to the windows whose slice it
moved, as it routes `KEY_WINDOW_DONE` today (store_folds.py 540-541). A placed window then owes a
refit under the new slice; an unplaced live window is re-armed by that key; an exhausted window
cannot be reached without one of two changes that are the owner's (decision 6): a fresh `Window`
generation minted for it, or the read-set law changed for retired rows.

## 5. The mapping

`lib/page_map` after the change. The pose carries its terms; a reader never names one. Done in
wave 1: `candidate_points` and `predict_origin` (F0, byte-identical, with their signatures as the
callers need them: the turn's recovery needs the target's 2 x 2, so `predict_origin` keeps
`(page_affine, target_jacobian, target_origin_level_yx, target_shape_yx, scale)` and the anchor's
terms enter it at F4).

```
Terms(steps_yx, dots_yx, signs_yx, step_cells, line_yx, joints)   frozen, in the pose's frame: the stepped cells per local axis with dots and signs, the step in cells (1/k), the gauge line per axis, the joints in the pose's raster px with their signed size; NO_TERMS
Pose(origin_yx, jacobian_yx, phase_yx, angle_deg, terms)           terms required; `moved` carries them, pinned
pose_for(placement, frame, scale) -> Pose                          THE READERS' ONE CONSTRUCTOR: the placement's affine and its two slices, re-expressed in the reader's frame (a K reader's page cells from a corner, a colour reader's window cells) at the reader's scale, the gauge over the window's planned extent; empty slices give today's pose bit for bit
from_level(level_terms, frame, *, terms, scale) -> Pose            the fit's and the instruments' constructors, terms required; no reader module names them (pinned)
from_native(native_affine, scale, frame, *, terms) -> Pose
to_native(pose, scale, frame) -> affine                            unchanged: the terms are not in it
to_pixels(pose, cells, shift_cells=None, shift_px=None)            cells + D_w + shift_cells -> J, o -> + S_w + shift_px
to_cells(pose, points_yx) -> cells                                 x - S_w, the affine inverse, u - D_w(u): closed form on the breakpoints
steps_in_window(pose, lines_px, shape_yx, cell_dots) -> slices     PIXEL TO CELL for the profile's lines: each polyline through to_cells, the stepped cell the cell whose edge the END falls on, corrected once by the term itself; the joints crossing the window into the pose's level px
crop_frame(points_native, crop_origin, scale, aperture_px) -> points   native px into the filtered crop's lookup space
candidate_points(pose, cells_yx, angles_deg, phase_pairs)          DONE (F0)
predict_origin(page_affine, target_jacobian, ...)                  DONE (F0); the anchor's terms at F4
```

[2026-11-27, SAWTOOTH-SPLIT step 6: `from_level(level_terms, frame)` and
`from_native(native_affine, scale, frame)` are their form before phase 1 again (`8efe4c74`):
no `terms` keyword, and `from_level` no `scale`.]

Built on 2026-11-21 (`78099cdf`), in three modules under the cap: `lib/page_terms.py` holds the
terms' arithmetic (D and S with their gauges, the inverses, the device position of a joint, the
assignment of the stepped cells with its margins); `lib/page_map.py` holds `Pose.terms`
(keyword-only, no default; `moved` carries it), `to_pixels` returning early with today's
expression when there are no terms, `to_cells`, `crop_frame`, `pose_for` and `AffineAlone` (a
native affine that stands for no placement: the analyzer's override arm, the instruments and
the ties); `lib/page_steps.py` holds `steps_in_window` and `WindowSteps`, the two slices with
each line's margin and measured END. `pose_for` has one path, since `from_native` is literally
`from_level(level_affine(...))`, bit for bit on 400 random placements, so the colour door and
K's doors share it; it takes `cell_dots` when a print slice is non-empty, because the slice
holds dots and not k, which F3 ends by putting k into the slice so that no reader passes
anything, and `level_scale` (None: the placement's own level, every door today).
`steps_in_window` takes the scale, an optional crop and `unread_sign`: a line of sign 0 is
refused unless the hypothesis is named, which is section 6's two signs in order; every line
within two cells of the window enters the running total and the gauge (a line just outside
made the assignment oscillate). A joint's position in the terms is its device breakpoint, the
edge before the first device px after the band, as the fixtures define it, converted from the
scan position by a fixed point; inside a lossy band there is no scan pixel, so the inverse is
defined past it. Measured: with no terms every pose and every sampler array equals today's by
raw bytes (400 poses and 98,885 points against a frozen copy of `to_pixels`; each door's pose on
400 random placements; 438 sampler calls and 800,768 coordinates through the K read, the K
refinement's full grid and the colour arms); the inverse's residual is at most 8.4e-13 cell over
24 cases of 20,840 points with D and S of both signs; the K fixtures' slices are recovered
exactly through a known affine with a margin of 0.5 cell, and the pose with the recovered terms
puts every cell centre within 4.5e-13 px of the fixture's own dot counts; the gauges' means are
zero to 1e-12; `crop_frame` equals `_level_origin_yx` to 1e-9 at odd and even widths; the slow
lane's 36 records identical to the base tree's. The affine-alone doors `calibrate.scan_points_yx`
and `refine.local_segment` stay for the analyzer's override arm, the ties and `measure/yask`,
pinned so that no reader of the receiver calls them; the override arm moves onto the
placement's slices at F4. Amended 2026-11-24: `refine.local_segment` is removed (`69491f6f`,
the suite plan's step 6; the owner: "production code exists for production. for nothing else");
the tests and the ties build on `refine.placement_segment` through a `page_map.AffineAlone`, its
identity line and its `AFFINE_ALONE_DOORS` entry gone with it (`b693cd34`);
`calibrate.scan_points_yx` stays. The measurements above that name it stay as records.

The probes' door, F4, built on 2026-11-21 (`98830ddf`): `page_map.page_cells_at(placement, y, x,
level_scale)` is the one way from a pixel to a page cell; with neither slice it returns early
with `to_page_cells`' expression, because no expression on the pose gives the native affine's
inverse back to the bit (34 to 70 % of coordinates differ), so the early return is keyed on the
placement's empty slices and `to_page_cells` stays only as that body (pinned: one caller); with
slices it builds the pose at scale 1 with `pose_for` and calls `to_cells`. The regional seed, the
contradiction alarm and the done gate call it, each equal to a frozen copy of itself by raw
bytes with empty slices; the done gate accepts the store's affine-only form until the store hands
it the placement (one line in `store._done_probe` since 2026-11-27, `store._region_done_poses`
before, owed). The chain prediction carries the anchor's terms: `predict_origin` takes the
anchor's pose over the span the two windows share
(`chain_span`, the anchor's planned cells to the target's cell with a margin of four cells;
`chain_pose`: the anchor's own slice inside its cells, the profile's lines read over the span
outside them, the joints at their device positions, all gauged over the anchor's planned extent,
the anchor's gauge line extrapolated), under the target fit's hypothesis, and refuses the seed
when the two signs of an unread span disagree; the payload's box is the ring neighbours' union
(`chain_box`, 20 to 48 lines on page 7, 0.01 ms more per prepare; the store's routing box owes
the same union). On a planted region the ring neighbour's origin is predicted within 0.001 cell
under the terms where the affine alone misses by 2.8 cells. The analyzer's override arm reads
through `placement_points_yx` on a placement copy carrying the override affine. On 2026-11-21
(`54562f2e`) the store hands the done gate each placement at its own frame's scale, so the gate reads
through the terms and the affine-only form is gone; and the routing of a profile revision uses
the payload's own box, `chain_box`, one function for both (27 of 39 windows routed by the ring
union on the planted fixture against 18 by the window's own crop). With empty terms
the chain equals today's solve on 400 random cases and the exact half, and the K and colour sims
decode identically at one worker, 12 chain placements among them. The gauge is computed inside `pose_for`; no caller
sees it. Outside a window's extent (the chain's target, the regional seed's corners) the terms
come from `CaptureSteps` through `steps_in_window` over the span the two windows share, under the
anchor's gauge line extrapolated; a window's own gauge is undefined there. `steps_in_window`
itself: a line's END through the bare affine inverse gives an edge estimate e, and the stepped
cell is `round(e - D_w(e)) - 1` with D_w built from the lines before it, so one pass in line order
suffices. The assignment is right while the residual at the line (D's fidelity line by line, the
detector's END bias, the pose's drift, and S_w where a joint sits in the window) stays under half
a cell; on the example window it reaches 0.49 cell on one column line, so F1's test reports the
margin per line and the stepped fixtures put the bound on record.

The door refactor is its own step, F0b, before any term exists: every reader builds its pose
through `pose_for(placement, frame, scale)` with empty slices, byte-identical, gated by the same
slow lane as F0. From then on a term reaches every reader by being in the placement, and the next
term (the carriage curve, the per-channel offset) enters with no reader change. Pins, from F0b: no
module outside `lib/page_map` and the fit names `from_level` or `from_native`; `Pose.moved` keeps
the terms; no gate reads `Terms`; one tie per probe; only `lib/page_map` names the terms'
arithmetic; and, from F4, no production module passes `NO_TERMS` (the instruments under
`measure/` and the analyzer on a snapshot without a profile pass it by name). The existing door
pins of `test_h3_page_map` (277-302, 470-517, 543-565, 574-596) keep every reader at its door. The
per-plane field stays where it is: `shift_cells` at the colour doors and the second form
(`raster_points`) on finished points. D never enters through `field_offsets` or
`field_delta_dots`: the colour corrected arm, plane-as-K and the colour refinement gate on "a
field stands" there (color_region.py 503-511; plane_k.py 391, 488; color_refine.py 205-221).

## 6. Placement

**M0, done 2026-11-21** (`measure/e049_lattice_arms/`, an instrument on the study's harness; 10
min at two processes, 1,217 cpu s, no decode). Four arms on the forty stored windows of the
untouched page 7, share placed, every placed address correct:

| px a cell | today's fit | mirror rule, the profile's device pitch (truth's) | 3 % gate at the profile's mean pitch (truth's) | the annulus | zoom at the centre, no argmax |
|---|---|---|---|---|---|
| 7.84 | 0.07 | 0.55 (0.60) | 0.82 (0.82) | 0.75 | 0.75 |
| 3.92 | 0.05 | 0.70 (0.68) | 0.80 (0.80) | 0.75 | 0.78 |
| 2.61 | 0.03 | 0.60 (0.62) | 0.72 (0.75) | 0.65 | 0.72 |
| 1.96 | 0.00 | 0.25 (0.33) | 0.42 (0.47) | 0.38 | 0.38 |
| 2.00 (98/25) | 0.17 | 0.28 (0.42) | 0.60 (0.65) | 0.28; 0.50 at the format's prior 2.0408 | 0.00; 0.40 |

The lever is the line the search is pointed at: the profile's mean pitch as the prior, with the
window's pixels built at it (their aperture follows the prior: 5 px against 6 at 7.84, the
inferred cause of the gate arm's last 0.07 at the native level) and a gate tight enough to
exclude the mirror. The profile's numbers do what the truth's did, within 0.05 at every level. The
annulus is not the lever and is dropped: with the same line taken on both axes it placed less
(the argmax takes an "other" line on three windows at 2.61 px, and at 98/25 its centre is wrong
unless the level's declared prior is the device pitch at the level, 2.0408, not the mean 2.0). The
union of the mirror rule, the gate and the annulus reaches 0.88 at 7.84 px, the repaired raster's
0.88. At 1.96 px only 13 of the 23 or 24 windows with the mean line on both axes place (the
level's alias and the sawtooth under one affine, F3 and F10). Bars for F2: 0.82, 0.80, 0.72, 0.42
and 0.60 on these forty windows.

Then, in order of effect, each measurable alone:

1. **The lattice to look for.** Per axis, the prior at the level is the declared device prior
   scaled by the profile, `prior * (1 - s * sum d / (k L))` over the capture's lines on that axis
   (L the field's cells on the axis); with no lines it is the declared prior, bit for bit. The
   window's pixels are built at that prior (the aperture follows it), the spectral search and the
   retry arm are centred on it, and the gate is 3 % around it where a profile stands (M0's
   measured width; 6 % with none, today's, pose.py 13-18). The prior becomes a 2-vector; equal
   axes reproduce today's scalar; no annulus change. With the sign unread (s = 0) the two signs
   are tried in order, loss then gain, which is the mirror pair about the device line; the
   measured print needs the first. The region seed (`_seed_fact`, place_pass.py 168-178) then
   carries the mean lattice. Built on 2026-11-21 (`1e62b4fa`, `place_pass.lattice_hypotheses` and
`fit_window`): L is the survey region's cells and the lines are those crossing the region (the
page's turn is unknown before placement and a scrap's extent is not the field); the gate is
`pose.PROFILE_PITCH_TOLERANCE` = 0.03 on an axis with lines; the profile reaches the job through
the prepared payload (`place_sched.steps_payload`: k, the region's dots per axis, the lines and
joints near the window), None where there is no profile and nothing near the window, which is
today's job; the pixels are built per hypothesis at that prior with one aperture at the mean of
the two axes. Measured on the forty stored windows, the production rule fed the blind list's
profile against M0's arm: 0.82, 0.78, 0.72, 0.45 and 0.45 at 7.84, 3.92, 2.61, 1.96 and 2.00 px
against 0.82, 0.80, 0.72, 0.42 and 0.60. The one window lost at 3.92 px took the mean line both
times and found no word; the loss at 2.00 px is the prior's side of the sampling limit (the
rule's 1.9968 against the instrument's 2.0010, which used the blind list's measured device pitch
where the receiver stores none), the level's alias, F10's ladder item. Every window fitted under
the loss hypothesis. Amended 2026-11-24: `place_pass.fit_window` (and `_window_fit`) is removed
(`69491f6f`, the suite plan's step 6: production code exists for production); the fits in order
are `place_pass.window_fits`, the pass's `_window_fits`, which the tests drive.
**The mirror, a measurement for F2's record (2026-11-24).** Without a profile today's spectral
fit takes the mirror line about the device pitch p, `1 / (2/p - 1/mean)`; under the profile's
lattice (the loss hypothesis first) it takes the mean line `p (1 - lines / (2 cells))`. Measured
once on the synthetic raster the retired test half used (`test_today_s_fit_takes_the_mirror_and_
the_profile_s_the_mean`, dropped in `69491f6f` on the owner's answer, the suite plan's section 8:
a measurement, not a law), driven as `test_h3_place_terms`' `planted[k2-unread]` drives it now
(`place_pass.window_fits` on the cached raster, a scratch script, no test added): the step
detector's generator (`tests/_h3_step_raster.render`) at k = 2, 200 cells an axis, 4 px a dot
(p = 8 px), one plane, turned 0.003 rad, noise 4.0; 9 loss lines of one dot on each axis
(`schedule(200, (20, 26), 8, 5)` on rows, `schedule(200, (21, 25), 10, 6)` on columns), every
sign unread; the window 186 x 186 cells with its corner at (88, 88) px of the 1660 px square raster. The mean line is
7.8200 px and the mirror 8.1885 px on both axes. Today's fit (no lattices, no profile): 8.1807
and 8.1807 px, 0.096 % under the mirror and 4.6 % over the mean, `unread_sign` None. The fit
under the profile's lattices (7.82 then 8.18 px) without the terms: 7.8272 and 7.8273 px, 0.09 %
over the mean, `unread_sign` 1 (the loss); with the terms, 7.8291 and 7.8270 px. The mean half
is the law and stands in `planted[k2-unread]` (`MEAN_PITCH_TOL` 0.003); the mirror half pins how
today's estimator behaves, which a better one would change.
2. **The points placement samples.** The term is computed from the profile through
   `steps_in_window` for the candidate pose; the phase fit's grid and the batched scan go through
   `candidate_points` (moved first, byte-identical, F0), `sample_segment` (pose.py 586-607), the
   refinement's evaluate (723) and the final sampling (746) through `to_pixels` on a pose that
   carries its terms. The audit, the word decode, the chain consult and the cold search work on
   sampled bits and change nothing.
3. **What is written.** `to_native` is unchanged; the placement gains `print_steps`. The chain
   prediction (`predict_origin`), the regional seed (place.py 492-527), the done gate (tiles.py
   684-711) and the contradiction alarm (contradiction.py 56-100) go through `to_cells` with the
   terms of the window read (F4); under the mean lattice that moves them by less than a cell, and
   the one-worker records measure the chain's rounding.
4. **Built on 2026-11-21** (`1e62b4fa`): for a candidate pose the slices come from the profile
   through `steps_in_window` under the fit's hypothesis; the phase fit reads the lattice's terms;
   `candidate_points` routes them (D once on the cells, S at each candidate's points, equal to
   the moved poses bit for bit); the sampling, the refinement and the final sampling read a pose
   that carries its terms; the written placement carries both slices with k. Measured: planted
   stepped lattices of both signs sampled within 0.026 cell at every centre at k = 2 and 0.019 at
   k = 3 with D alone; with joints or irregular d = 2 lines 0.10 to 0.12 cell, of which the terms
   leave 3e-4 and the rest is the fitted pitch disagreeing with the terms' line by about 0.1 %,
   the "two estimators of one slope" (section 1): the remedy, the pose's pitch taken from the
   lines in the window, is the next step; the forty stored windows with F2 and F3 together
   place 0.90, 0.90, 0.78, 0.57 and 0.50, above the repaired raster's 0.88 at the native level,
   with the median address mismatch 0.112 to 0.082 at 7.84 px, 8 or 9 lines a slice and a joint
   in 31 of 40 windows, no window refusing its terms, the smallest assignment margin 0.0012 cell.
   Both slices apply, S included, so F6's first half is in. Limits measured: the gain hypothesis
   is tried on the pose gate's refusal, which does not separate the signs (the word pass must,
   section 1); the retry diagonal's reach is about 0.4 degrees on a 1600 px crop and clips a
   0.69 degree turn (a limit of today's retry arm); an axis mixing losses and gains makes the fit
   take a sideband with or without the profile (phase 2's case). On the stepped fixtures the
   detector's own profiles are poor (the zero-tilt classing, section 8), so their decodes measure
   placement on those profiles: the K fixtures place 9 of 10 windows with and without the
   profile against the clean twins' 10, the P fixture 3 against 4. The pose's pitch from the lines, built on 2026-11-21 (`98830ddf`): each
pair of a window's measured ENDs on an axis gives a device pitch (the gap in px over the gap in
device cells, v = u + D(u)), the window's lines their median, and the pose carries that pitch
times (1 + the gauge's slope) in the exact form; the fitted 2 x 2 is rescaled per axis once the
slices are known, the angle and the phase field kept and the origin re-read so that the centroid
of the cells standing on support stays where the fit put it (holding the first cell instead
keeps the whole error, since the phase fit balances the pitch error near the centre; fitting the
phase again met the planted bar but cost windows, 0.90 against 0.93, and was dropped); the gate
judges the scaled pose; with no lines nothing changes. Measured: the planted lattices with joints
now sample within 0.010 and 0.023 cell (0.0995 and 0.117 before), the irregular d = 2 fixture
within 0.007 (0.052), the D-only cases better, not worse; the forty stored windows place 0.93,
0.875, 0.80, 0.60 and 0.57 (151 windows against 146; seven gained, two lost, one of them marginal
at 3.92 px with a line 0.01 cell from its rounding boundary, so the 0.90 bar there is short by one
window) with the median address mismatch 0.075 at 7.84 px (0.082 before) and the pitch closer to
the window's true mean pitch on x at every level (0.03 to 0.09 % against 0.18 to 0.21); kept as
the better form. The two gauges measured on the planted lattices are the same map up to a
translation when the device pitch comes from the window's own lines, equal within 1e-4 cell, so
the least-squares form stays. A window with only two lines on an axis gets its pitch from one
pair, whose scatter is as large as the correction; no minimum was set for want of a
measurement.
**S alone, a measurement for F3's record (2026-11-24, `6548f81c`, the suite plan's step 7).** On
the excerpt of `steps-k-joints` (S alone, lossy and doubling joints on both scan axes, no line),
its four 200-cell windows through `place_pass.run_window_pass` with the planted list's joints
handed in (`test_h3_place_steps_fixtures.TestKJoints`), the full arm misses F3 (b)'s 0.05-cell
bar: the worst centre per window 0.0597, 0.0616, 0.0281 and 0.0346 cell, and less each window's
best affine at most 3e-5, so the leftover is all affine: with no line in the window the pose's
pitch is the fit's own (`page_steps.at_line_pitch` has nothing to take it from), the "two
estimators of one slope" above with only one of them present. The bar on S alone is 0.1 cell
(`S_ALONE_CENTRE_TOL_CELLS`, twice F3 (b)'s), the worst 0.06 at two places pinned with
`assert_measured` and a dated ledger line in that module; where lines stand, the 0.05 bar holds
(steps-k-reg31, its tilt, steps-k-irr-d2 and the colour fixture, less the best affine 1e-5).
**The first decode, 2026-11-21.** The untouched 2400 dpi page 7 decoded through the profile its own
`steps` row measured, on the tree of wave 3 (`fd7bf5dd`: F2, F3 and the row, not wave 4), eight
workers, stopped in order at 2 h 14 min with the ladder's tail queued (`measure/e049_placement_control`,
the Results of that date): 1,200 of 1,517 windows placed, 79.1 % (67.9 % at 2 px a cell, 90.8 at 4,
88.2 at 8), 6 word locks and the rest by the chain, 4.5 place jobs per placed window, mismatch median
0.106, no contradiction, 3,398 certificates (C 1,411, M 597, Y 1,390), against the control's 58
windows at 229 jobs each and 97 certificates, and the lab-repaired twin's 1,043 of 1,179 (88.5 %;
82.9 / 92.5 / 91.5), 2.7 jobs, 3,725 certificates (1,484 / 699 / 1,542) in a comparable time. The 4
and 8 px levels place like the twins'; the 2 px level is where the gap is, the level's alias under the
mean lattice that M0 measured, F10's ladder item; magenta lags on both, the read's limit. The residue on
lines is F7's, `measure/e049_steps_residue/`. A second decode the same evening, on the tree with
waves 4 and 5 rebased onto main, placed the same windows but certified almost nothing in cyan and
magenta; the library read of both trees on the same windows found the read bit-identical and the cause
in the colour lane's head, fitted once on whatever lane-1 windows the first fire caught (one window
there, about seven in the morning's run), a standing fragility of the colour lane that the new seeds'
timing exposed, not the terms' (`measure/e049_colour_head/`, docs/TODO.md).

5. **No second path.** A window does not try with and without the term. The profile applies, an
   empty profile is the identity, the gates that exist judge each candidate, and the decode A/B on
   the untouched scans against the blind twins judges the whole. "If things place better with a
   sawtooth, put that back" is phase 2: what placed is the evidence the refiner reads.

## 7. Every reader's door

| reader | door today | change |
|---|---|---|
| colour window (`color_region.region_window` 674-697) and, through its `scan_points_yx`, the base arm, the corrected arm, plane-as-K, the swim, the collector, local and uplift; colour refinement (`color_refine.sample_planes` 210-232) and the crop corners (`color_region_anchor.window_points` 38-47); K evidence (`calibrate.scan_points_yx` 175-191) and K refinement (`refine.local_segment` 383-391, `sample_at` 413-428); `DonePose` (tiles.py 80, built at store.py 557-560) and `AnchorPose`; the analyzer (`analyzer/sample.py` 268, 592-594; `arms.py` 260-286) | `from_level` or `from_native` with the reader's frame | DONE 2026-11-21 (`78099cdf`): `pose_for(placement, frame, scale)` at the colour door and, through the new `calibrate.placement_points_yx` and `refine.placement_segment`, at K's doors and the analyzer's footprint read, byte-identical with empty slices; the terms then arrive with the placement at F3 and no reader changes again. `revised_placement` (refine.py 555-565) keeps both slices; both refinement bases carry `steps_revision` beside the field's (data.py 161, 182-187). 2026-11-24: `refine.local_segment`, named in the reader column as K refinement's door of 2026-11-21, is removed (`69491f6f`, section 5's amendment); K refinement's door is `refine.placement_segment` |
| regional seed, done gate, contradiction alarm, chain prediction | their own inverse or solve | DONE 2026-11-21 (`98830ddf`): `page_cells_at` on the window's placement; `predict_origin` with the anchor's pose over the chain's span (section 5); the done gate's placement form owed one line in the store |
| field solve (`fields.py` 346) | none | the collector starts from the shifted points (fields_collect.py 417-423), so the fields come out net of the term by construction. A residual of D is common to all planes: C's and M's fields cannot hold it (the gauge makes them one differential summing to zero, PAGE-FIELD-DESIGN I5), so on those planes it stays in the sampled positions, where the refiner reads it; Y's field, which the gauge leaves free, absorbs it, so Y's field is never evidence on D (section 9) |
| the analyzer's `merge-facts` and `export-facts`; form A | - | F9: the new facts with their ordinals; form A fits its affine with the term on top |
| diag (`diag/panes.py` 405-445) | none | BUILT 2026-11-22 on the owner's go ("let's do this"): the `steps` row returns a `StepsMeasured` event beside its fact (the fact unchanged), with the fact's lines and joints in native px by centre and the regions' device pitches; pane A draws them on the capture in scan space, stroke only (lines in the evidence blue, joints in their own magenta, the sign as the pattern), with one text line per capture (DIAG-DESIGN section 3A, section 4) |

## 8. The fixtures and the material: the truth every step is judged on

- **The stepped simulations**, `src/holo/receiver/tests/_h3_sims_steps.py` beside
  `_h3_sims_field.py`, added to the fixture cache key (`_h3_fixture_build.py` 51-54): the clean
  emits' coverage (`_page_coverage`) with scheduled dot rows and columns deleted on all planes
  before `_render_coverage`, each fixture on its own base and with its own line counts, since the
  fixture pages are 10 x 10 tiles of 64 cells (about 27 lines an axis at the print's spacing):
  the c3 colour and K pages (k = 3) and the c2 bases `P_AXIS` (c2-cmy8 at 1200 dpi) and `CMY_C2`
  (c2-cmy at 2400 dpi) (k = 2); a regular schedule and an irregular one (gaps of 16 to 34 cells);
  a repeated-line fixture for the sign; schedules unlike this print's (another period, irregular
  gaps, one axis only, a page mixing a loss and a gain on one axis, d = 1 and d = 2 where k = 3);
  the joints as whole pixel rows or columns deleted or repeated in the rendered image after the
  quarter turn (the sims move whole px only, so 2 px at 1200 dpi and 3 px at 2400), on both scan
  axes, lossy and doubling, at periods unlike 1728 px and one aperiodic set, and one joint of
  exactly half a cell for the ambiguous sign; D alone, S alone, both; the scraps cut on the stepped tile
  boundaries from a square render (`confetti_quadrant_px` needs one); the same functions with
  nothing deleted give today's fixtures bit for bit; the ground truth is the clean page's, and a
  version-2 line list per fixture is written beside it so `compare.py` scores the detector on
  them. These are the slow lane's proof of the detector, of `steps_in_window` and the gauge, of
  placement with and without each term, of the readers, of the identity, and the simulated round
  trip a stepped print needs before it is printed (the owner's rule for physical runs). Built in
  wave 1: twelve fixtures from ten renders (about 17 s in all), on the K base (c3-k, k = 3), the
  colour base (c3-cmy8, k = 3), `P_AXIS` (c2-cmy8 at 1200 dpi, k = 2) and `CMY_C2` (c2-cmy at 2400
  dpi, k = 2): regular period 31 (coprime with the 64-cell tile), irregular gaps 16 to 34, gains
  (periods 29 and 37), one axis only, a loss and a gain mixed on one axis, d = 2 at k = 3; combs at
  500 to 1100 px and seeded aperiodic sets on both scan axes, lossy and doubling, every P joint
  exactly half its 4 px cell; D alone, S alone, both; quarter turns rot1 and rot3; confetti on
  colour and P cut on the stepped tile boundaries. Every artefact's sha256 is frozen
  (`STEPS_SHA256`), the empty schedule gives the clean renders bit for bit, and the truth lists
  self-score under compare.py. compare.py's four limits (it pairs nothing on an S-only list, reads column joints only,
  assumes k = 2 for the cell size, and extends a confetti segment past its scrap) were lifted on
  2026-11-21 by `measure/e049_blind_steps/score_steps.py` (`07ba1a6b`), which self-scores every
  fixture list perfect and reproduces compare.py's page-7 numbers on 54 of 54 fields under
  compare.py's own threshold; under the half-cell threshold the columns pair 102 with 7 missed
  and 7 false and the joints 5 with 3 false, which the lab's wandering-line threshold hid. Judged on at F2 and F3
  (placement), F4 (the readers), F5 (the detector), F6 (S). Owed after wave 3: a tilted variant
  of each fixture (a few mrad, as every real scan has), because at zero tilt a scan-frame line
  and a lattice-frame line coincide and the detector classes the planted lines as joints (on the
  P fixture it found 2 and 1 lines of 21 and 21 and 19 and 20 false joints), which makes the
  fixtures' decodes a test of placement on a poor profile rather than of the chain. Built on 2026-11-21 (`a2149e56`): a tilt option (`TILT_MRAD` = 4.5, the
smaller of the two tilts the study's DIGEST names; the field's own bilinear turn from
`holo.qualification.scrap_scan`, applied after the quarter turn and before the joints, the truth
polylines turned with the page with a point every 32 px, the joints unchanged) and three tilted
fixtures, `steps-k-reg31-tilt`, `steps-p-reg31-tilt` and `steps-color-ds-rot1-tilt`, each
reusing its twin's render, frozen in `STEPS_SHA256`, the untilted artefacts unchanged; the
detector's results on them are in section 1. The module was split on 2026-11-21 (`54562f2e`): the renderers stay in `_h3_sims_steps.py` (678
lines) and the line lists, the term records and the confetti platen live in
`_h3_sims_steps_lists.py` (515), its digest in the cache key, every frozen sha unchanged. The
tilted fixtures are the bars from here on; a zero-tilt page is one no scan produces.
**The excerpts, the slow lane's stimuli since 2026-11-24** (`0898b810`, the suite plan's step 3,
on the owner's answer recorded in docs/reviews/step-terms-tests-2026-11-24/PLAN.md section 8: the
slow lane reads the smallest render per fixture class that still holds a schedule under the
gate). `make_steps(base, ..., excerpt=True)` cuts the base's clean page to its top-left
`EXCERPT_TILES` tiles (K 4, colour 4, P 6, so 256, 256 and 384 cells a side; at 4 tiles P's
confetti scraps carry only 7 pass-2 bands and read 'unconfirmed') BEFORE the dot lines are
dropped and repeated and the joints laid, then lays every fixture of the base on that page as on
the whole one, into its own group, frozen apart (`EXCERPT_SHA256`, 28 hashes from two builds in
separate processes; the whole groups' paths and `STEPS_SHA256` unchanged); every group is built
once through `_h3_steps_support.steps_group`, which routes `make_steps` through
`_h3_fixture_build._materialise` (content-keyed, locked, shared across modules, workers and
runs). The gate's verdict table, the S-only "no schedule, no joints" check, the K signs and the
window-level placement arms read the excerpts; the c2 base has none; the tilted colour fixture's
one-dot joints are read on the whole render, and the one end-to-end case decodes the whole
steps-k-reg31 page (section 10's proofs). Findings on the excerpts, named for the owner and not
ruled (step 3's and step 7's commits):
- the copy test reads `steps-k-joints`' doubling row joint at 202 px as a loss on the whole K
  excerpt (NMSD ratio 0.52 against `JOINT_Q_LOSS` 0.5, on 0.44 of its segments); the 1400 px
  crop of `test_h3_step_terms_fixtures` does not reach it and keeps the no-wrong-sign test;
- one half-cell joint on a short region reads a false schedule (shift 0.0107 at 864 px) that
  only the strong-track barrier stops;
- the expected miss moves: `steps-k-irr-d2`'s excerpt reads a schedule (0.0185), where its whole
  page missed (0.0049), and the colour excerpt's scan rows are the miss now (0.0062);
- the tilted colour excerpt at 256 cells finds none of its three one-dot column joints (two read
  as dropped lines), so that law stays on the whole render. The cut decides it (2026-11-24,
  SUITE-AUDIT-2026-11 section 10.6 item 6): at 4.5 mrad a 256-cell excerpt drifts 0.0045 x 256 =
  1.15 cells over its lattice and 0.0045 x 224 = 1.008 over the fifteen pass-2 band centres it
  carries (0.936 over fourteen), against the one-cell `FRAME_SLOPE_MIN_DRIFT_CELLS` the END slope
  needs (`_params`, read at `_axis.py:194-195`), so a joint reaches the scan frame only where every
  band measures it, by 0.8 %, and no tilted excerpt can hold a frame-slope law;
- the synthetic k = 2 rasters of `test_h3_step_terms` (not excerpts, the per-commit stimuli) stay
  at 200 cells: their doubling row joint reads as an extra dropped line at 8 of 10 sizes between
  120 and 192 cells; the k = 3 rasters went from 150 to 120;
- no synthetic stimulus produced `KIND_LINE_JOINT` in 16 tries, so that class is held as a unit;
- steps-k-reg31's 4 x 4-tile excerpt cannot verify end to end (16 tiles against the volume's 23
  source symbols: 16 of 16 certified, not verified, 9.4 s under `--max-pages 1`) and has no clean
  twin render, so the end-to-end case decodes the whole page.
- **The real material with its truth:** the lab's line lists for all 14 e049 scans, the blind
  lists (the red-reference batch of 14, and the mean-of-three lists for pages 7 and 1), the
  lab-repaired and blind-repaired twins, the twins' run (22,399; it does not close the volume on
  its own) and its close with the analyzer, the control's instrument, the study's forty stored
  windows, and page 1's second print (the Preview scan of 2026-11-12: stepped at 0.97978, rows 134
  of 135 and columns 93 of 93 by the study's schedule fit, scanned and never decoded). Judged on at F2 to F4 (the two lists injected, the stored
  windows), F5 (the 14 scans and page 1's second print), F6 (the twins' run and its close), F7
  (the lab's lists against the placements' slices).
- **The clean controls for false lines:** e046's true-size AltaLink pair (scanned on the same
  flatbed, so its joints are the scanner's and must be found at the comb), e048's fragments, the study's synthetic beds, and the simulated fixtures. Judged on at F5 and F6.

## 9. Phase 2: refining the terms from what placed and from certified cells

Built only after F7 measures the residue (decision 3). Its shape, so that F1 to F6 leave room:

- **The refiner is the pilots' estimator** (approach E), not a re-indexing of the detector's lines:
  `steps.refine` reads the placed windows' sampled pilots and, through `steps.collect`, the
  certified cells as known cells, fits per axis the ratio-and-phase hypotheses with the held-out
  rule and the per-line judge the study measured, after the capture's S has been removed in the
  scan frame, which closes the comb trap. Its caveats are the study's: the held-out rule accepts a
  schedule with 70 % of its lines one cell off, a line no placed window holds cannot be judged, and
  the measured numbers came from 614 placements, 43 % of a page; F7 scores one-cell-off schedules
  and states the placement volume the refiner needs. It writes `PrintSteps` with `steps_revision`,
  publishes only when a line's index moves or a line is added or removed (integer indices, so
  "changed" is exact) and only when its support has grown since its last revision (more windows
  or certified cells judging the schedule), so the sequence of revisions is finite and stops at a
  fixed point; an emptied term is an explicit empty. D's residual is read on the C and M pilots
  and certified cells, where the field's gauge pins it, never from Y's field (section 7).
- **D is pooled across the captures of one page whose schedules agree**, on a key fixed at
  birth, the capture-page: the store derives the agreement on values (the same step list, never a
  RIP's rule), the solve pools over that set, and captures of one page index that disagree are
  different prints (page 1's two prints). Never across pages (the owner, 2026-11-21). On this job
  that is at most two captures per page, 2400 and 1200 dpi, so a capture's false lines are
  outvoted only where the other disagrees; the per-line judge, not the count, decides. Two
  captures of one sheet are correlated where the noise is the print's, so the pooling weights are
  the study's, not a sum.
- **S stays per capture in this plan.** Phase 2 may pool it by agreement across a run's captures
  in scan coordinates where the joints agree (on the Canon they sit at the same columns a month
  apart) and never where they do not (the sheet's seat and the scan's path differ per capture); a
  one-capture run gets what it shows; once S is revised, placements carry its revision.
- **A revision reaches the windows whose points moved and nobody else**, on `KEY_WINDOW_STEPS`
  (section 4): a placed window by an owed refit under the new slice (never a patched slice under a
  pose fitted through the old one), the done stamp and the reopen route moving with it (store.py
  563-583); an unplaced live window by its re-arm; an exhausted window by decision 6.
  `steps.collect` is the owner's dedicated certification worker, born on K too (the field's
  collector is not, fields_collect.py 585-586), with its own subject and reads.
- **The one caution on record:** the plane-common feedback of 2026-08-23 lost 5 certificates and
  added 2.1 pp of cell error; that fed calibrated NCC offsets into poses, a different evidence
  tier from integer steps, so it is a caution for phase 2's gate, not a measurement of it.

## 10. The workplan

Amended on the measurements of 2026-11-21 (the first stepped decode and F7): the ladder's
cross-level seed is promoted from F10 into the build as F10a, since the 2 px level is the measured
gap (68 % placed against the twins' 83, three quarters of its failures with no line error); the
detector's END re-measurement at flagged lines goes ahead of phase 2 (F5's remainder), since the
residue on lines is five columns a cell off; phase 2 (F8) waits for a re-measurement on the tree
with the pitch from the lines; a measurement decode is capped at about forty minutes unless its
tail is the measurement; the next decode is page 7 at 1200 dpi, the detector's weaker case.

Each step is measurable alone. Lanes: fast (the receiver's fast lane at every commit), slow (the
46 decode records of `tests/_h3_decode_diff`, which compares status, payload, certificates and
attempt outcomes, not placements or job counts, when a step is offered), records (placements and
job counts by `measure/e049_placement_control/tables.py` on run records, which gains a
contradiction counter in F1), ab (`measure/mapping_ab` at one worker for bit-identity on real captures, five cases: the stage-4 K page at 540 and at 600 dpi, e048's K strips at 2400 dpi (two captures), e048's colour sheet at 600 and at 2400 dpi; no file names their scanner), decode (a decode of e049 material: heavy, on a go, in the
background, with a log and `--diag 8023`; the twins' run of 14 scans took 25 h at 8 workers). The
workers-N noise on identical code is 84, 90 and 80 certificates on three cases (API.md section
7's measurement). The twins' run of 2026-11-18 stands as the bar while the empty-profile
identity holds on the 46 records and the ab cases; if either breaks, the twins are decoded again
on the new tree with an empty profile before any A/B.

| step | changes | proves | lane | must not change | unblocks |
|---|---|---|---|---|---|
| M0 | DONE 2026-11-21, `measure/e049_lattice_arms/` | the four arms on the forty windows (section 6's table); today's fit and the record reproduced on 40 of 40 at every level; the annulus with no lines equal to the fit bit for bit on 240 real crops | records | nothing | section 6.1's final form, written |
| F0 | DONE 2026-11-21: the batched scan onto `page_map.candidate_points`, the phase fit's grid through `to_pixels` with the phase as the cell shift, the chain's solve onto `page_map.predict_origin` | `tests/test_h3_page_map_moves.py`: frozen copies of the old arithmetic; 25,336 sampler calls and 54.6 million coordinates equal by raw bytes, 657 chain predictions equal, four planted mutations caught; source pins on the emptied sites; the slow lane's 36 decode records identical to the base tree's (`_h3_decode_diff`, 0 differ) | fast, slow | the one-worker ab cases, run with F0b's: all five equal | F0b |
| F0b | DONE 2026-11-21 (`78099cdf`): every reader's door onto `pose_for` (section 5, "Built"); the pins of section 5 | the doors byte-identical (438 sampler calls, 800,768 coordinates; each door's pose on 400 placements); the 36 records identical; the ab cases at one worker against the base tree (7353bf87 exported, both at one worker, `measure/mapping_ab`): all five real-capture cases equal, the stage-4 K page at 540 and 600 dpi, e048's K strips at 2400 dpi and its colour sheet at 600 and 2400 dpi, payload bytes, 767 to 796 certificates, 73 to 752 placements with every affine bit-identical, every job count equal, the open 2400 dpi colour case equal in its 355 certificates and 475 placements | fast, slow, ab | every decode | F1 |
| F1 | store side DONE 2026-11-21 (`6952c621`: the facts, the folds, the snapshot family, the read key, the mint hook, inject.py; the 36 records identical) and the scorer (`07ba1a6b`); the mapping half DONE with F0b (`78099cdf`, section 5, "Built"): `CaptureSteps` (native px by centre, converted once from the port's edge coordinates) with its fold (terminal) in a `store_folds_steps` module, snapshot family and pins (`BUILD`, `PREREQUISITES`, `DURABLE`, `LEFT_BEHIND`, `STORE_CELLS`, `FOLD_DISPATCH_GOLDEN`, `FOLD_WRITE_MAP`, `_CLASSES`); both slices in `affine_changed`; the scorer's four limits lifted (a k-aware, both-axes, S-only-able scorer beside compare.py, the record's numbers unchanged); `(KEY_WINDOW_STEPS, wid)` in place's reads and `KEY_KINDS` (twenty); `lib/page_map` section 5 with `NO_TERMS` everywhere; the stepped fixtures of section 8; `inject.py` (a `facts.npz` of `CaptureSteps` from a version-2 list for `--resume`) and a `RESUME` switch in the control's `run.sh`; the contradiction counter in `tables.py`; SCHEDULE.md's block; dated amendments of MAPPING-PLAN sections 0 and 4 and PAGE-FIELD-DESIGN I7 (b) | unit tests: empty is identity to the bit; planted lines recovered by `steps_in_window` within the blind lists' measured spread, with the margin to the half-cell bound reported per line; the gauge's mean zero over the planned extent; invariant 2 at random px with S at four turns and three scales; `crop_frame` against `_level_origin_yx` at odd and even widths; `Pose.moved` keeps the terms; no gate reads `Terms`; a snapshot round trip; the fixtures' ground truth unchanged and their line lists scored by `compare.py` | fast, slow | every decode: no reader passes terms yet | F2 |
| F2 | DONE 2026-11-21 (`1e62b4fa`, section 6, item 1 "Built"; the second sign by the chain and the axis rule `98830ddf`, `b7be28e1`, section 1) | a pin on a synthetic stepped crop: the fit takes the mirror line without the profile and the mean line with it [2026-11-24: the proof's home moved, "The proofs since the suite plan" below the table]; empty profile bit-identical; the forty stored windows at M0's bars (0.82, 0.80, 0.72, 0.42, 0.60). Measured: page 7 at 2400 dpi with the lab's list injected, then the blind list, against the control (2 word locks, 58 placed at 20 min, 229 jobs each) and the blind twin (89.8 %, 2.4 jobs), at a fixed job count with no pass beside it, contradictions counted; the stepped fixtures' placement share | fast, slow, ab, decode | the 46 records; the one-worker cases | F3 |
| F3 | DONE 2026-11-21 (`1e62b4fa`; the pitch from the lines, the gauges measured and the tilted fixtures `98830ddf`, `a2149e56`, section 6 item 4 and section 8); both gauges measured on the stepped fixtures, and the example's two open residues separated | the byte comparison with an empty profile; a planted stepped lattice sampled within 0.05 cell at every centre; the stepped fixtures placed like their clean twins [2026-11-24: the proof's home moved, "The proofs since the suite plan" below the table]. Measured: page 7 at 2400 and 1200 dpi, both lists; the 2 ppc level against 0.47 at 1.96 px and 0.65 at 2.00 px, not the twin's 83.5 %; jobs per placed window; mismatch median | fast, slow, decode | as F2 | F4 |
| F4 | DONE 2026-11-21 (`98830ddf`, section 5 "The probes' door"; the done gate's placement form, the routing union and the docs `54562f2e`); the pin that no production module passes `NO_TERMS` | the reader ties again; one tie per probe; the stepped fixtures decoded to their clean twins' certificates [2026-11-24: the proof's home moved, "The proofs since the suite plan" below the table]. Measured: page 7's certificates against a D-only expectation (the twins had their joints repaired too, so the 14-scan A/B waits for F6) | fast, slow, ab, decode | the 46 records; ab | F5, F6 |
| F5 | first half DONE 2026-11-21: `lib/step_terms/`, the port (section 1, "The port"), bit-equal to blind.py on page 7, k from the format, both scan axes, the sign from the phase step's direction at k >= 3 and 0 with a reason otherwise, no constant of this print, 266 s serial per 2400 dpi capture. Second half DONE 2026-11-21: the sign's reader (`27af745c`), the row with the mint on the profile's fold, the identical re-fold accepted, the two bounds and the clean sweep of 38 sim captures (`17c4b070`, sections 1 and 4); the declared-pitch check and the axis sign rule (`b7be28e1`); the frame from the END slope and the pass-1 shear (`30973bca`, section 1); the 14 scans MEASURED 2026-11-22 without a decode (`measure/e049_steps_detector/`: the port's lists identical to blind.py's mean-of-three on 5 of 14 scans and differing on the other 9 only at its two designed departures, each tied to a position or a count; against the lab under compare.py rows found 1972 of 1974 against the mean-of-three's 1964, columns 1517 against 1516 of 1526, column joints 129 against 125 of 154, joints written as dropped lines 24 against 28; on 1200 dpi scans 4 printer columns written as joints against 2); the schedule gate BUILT 2026-11-23 (section 1, "The schedule gate": `suspect_axis` as pass 1, pass 2 only on a suspected axis, the strong-track barrier, the two-region joint agreement; page 7's default list leaf for leaf); left: the END re-measurement at flagged lines (section 1) and the held-out material on a go | its line lists equal the blind measurement's on the 14 scans under `compare.py`, by class (a joint written as a drop is a false 4 px D step, counted), against the mean-of-three reference rerun on the 14 (about 40 min, on a go); the stepped fixtures' lines found (k = 2 and 3) and the clean fixtures' none [2026-11-24: the proof's home moved, "The proofs since the suite plan" below the table]; zero dropped lines on e046's true-size pair and its joints found at the comb (the same flatbed by the study's scanner-null: eleven joints at fixed scan columns 1728.05 px apart, 3.0 to 3.5 px each); page 1's second print at its 134 and 93 lines; empty out of range; the serial cost per capture, which fixes the row's shape; push order equal on the one-worker cases. Measured: page 7 with the row's own profile against F3's blind-list arm | fast, slow, ab, records | the 46 records but the new row's job; the 540, 600 and colour-600 ab cases | F6 |
| F6 | S in placement is in since F3 (both slices apply), the joints' sign is the copy test, the done gate's terms and the routing union landed (`54562f2e`); the cost on healthy captures MEASURED 2026-11-22 without a decode (`measure/e049_steps_detector/`: 354 s serial and 2.35 GiB per 2400 dpi capture, 1.33 x the 266 s above, 264 s at 1200 dpi; on the 14 lab-repaired twins the detector writes false lines and joints, 11 lines and 4 joints over the seven 2400 dpi pages, 77 lines and 35 joints over the seven 1200 dpi pages, most of the lines away from the lab's insertion sites; every twin axis measured and past the declared-pitch check; no axis of the untouched scans or the twins carries a net sign; what the false lines cost the read is a decode, not measured); since the schedule gate (2026-11-23, section 1) the row writes no line on a healthy axis and reads no joint on a capture with no schedule (S there deferred to a background row, docs/TODO.md idea (b)), the twin's job 17.5 s against 145.0 s; left: decision 4's ruling, the 14-scan A/B on a go, S on unstepped captures | bit-identical without joints; the S-only fixtures [2026-11-24: the proof's home moved, "The proofs since the suite plan" below the table]; the joints' class on the 14 scans (a joint taken for a drop, a drop for a joint) counted against the lab's lists. Measured: F5's tree against F6's on the 14 scans; the two e048 2400 dpi cases of ab as the A/B; then the 14 untouched scans against the twins' run (22,399; C 9,537, M 2,740, Y 10,122) within the noise above; the cost on healthy captures of that scanner (decision 4) | fast, slow, ab, decode | records without joints | F7 |
| F7 | DONE 2026-11-21, `measure/e049_steps_residue/` on the first stepped decode's record: the profile against the lab (rows 141 of 141 at place and 2 invented at the field's edges; columns 93 at place, 5 a cell off the constant: 674, 697, 744, 768, 1049; 3 of the lab's joints written as lines; none missed), the slices against the lab per window (rows 97 % exact at 4 and 8 px, 90 % at 2 px; columns 87 % exact and 12 % one cell off, mostly per-window assignments on lines the profile has at place, the pose's scale error, which the pitch from the lines of wave 4 addresses), the residue on tiles (the 208 tiles on the five off-constant columns certify C 25 %, M 0 %, Y 36 % against 84, 40 and 80 elsewhere: 294 tile-planes, 13 % of the 2,218 uncertified; the joints written as lines cost nothing measurable; magenta certifies 37 % even where every line is held exact), the 2 px level (227 unplaced of 722, 223 of them through the whole ladder, no relation to joints or line density, three quarters with no line error: the alias). The pilots' estimator not run: it needs the scan's pixels and the truth, outside the order | the residue on lines: five columns a cell off, 13 % of the uncertified tile-planes; the rest the magenta read and the 2 px alias | records | nothing | decision 3, now measured |
| F10a | the ladder's cross-level seed: a window at a coarse level whose area a finer placement covers takes that placement's pose through `pose_for` at its own scale, terms included, as a seed the word pass and the audit judge, no spectral fit; promoted from F10 on the first stepped decode | the 2 px level's share on page 7 against 68 % today and the twins' 83; the 36 records identical (a clean capture gains the same seed, which must place what the fit placed) | fast, slow, decode | the 46 records | F8 |
| F8 | phase 2 (section 9), after the END re-measurement and a re-measurement of the residue on the tree with the pitch from the lines | lifecycle tests: a revision that moves no index wakes nothing; a moved slice re-arms a refit; the re-arm and decision 6's reach; the schedule agreement on page 1's two prints. Measured: `PrintSteps` against the lab's thinned-cell lists; F6's measurements again | fast, slow, decode | decodes where no index moves | F9 |
| F9 | form A, `merge-facts` and `export-facts` (the slot and the ordinal rewrite); the diag overlay (built ahead 2026-11-22, section 7's diag row) | analyzer tests; clean snapshots identical | fast | clean outputs | - |
| F10 | named, not here: the thinned cells as a labelled state of the read (the equaliser on M), which `print_steps` makes possible; the carriage curve and S_c; the ladder's lowest level (the alias under 2 px); the survey's pitch and ladder from the profile's device pitch (scale-free); the print route's prevention; the record's line on the blind close | - | - | - | - |

**The proofs since the suite plan (2026-11-24).** The branch's tests were rebuilt on the owner's
order of 2026-11-24 (docs/reviews/step-terms-tests-2026-11-24/PLAN.md, its section 9 the commits
`e031dc40` to `6548f81c`); the table's "proves" column is kept as written, and where it named a
test or a stimulus whose test moved, the law is held now as follows (fast: the receiver's fast
lane; slow: `HOLO3_RUN_SLOW_TESTS=1`, never a step's gate).
- F0: unchanged in `tests/test_h3_page_map_moves.py`, one id per family since step 2 (fast).
- F1: the fixtures' ground truth and lists by `tests/test_h3_sims_steps.py`, the frozen K sim,
  the lines, the joints and the lists on small pages (fast) and every group built to its frozen
  artefacts, `test_each_group_builds_to_its_frozen_artefacts`, one id a base (k, color, p, c2),
  which fills the render cache the other slow modules read (slow).
- F2: the mean line with the profile by `tests/test_h3_place_terms.py`
  `TestPlanted::test_a_planted_stepped_lattice_is_sampled_at_its_centres[k2-unread]` (fast;
  `[k2-loss]` since 2026-11-26, every line of a file carrying its sign); the
  mirror line without it is no longer pinned, a measurement recorded in section 6 item 1 ("The
  mirror"), the retired half's numbers reproduced there.
- F3: the planted lattices within 0.05 cell by the same `TestPlanted` (k2-joints, k2-unread,
  k3-joints; fast; k2-loss for k2-unread since 2026-11-26); "the stepped fixtures placed like their clean twins" is held at window level
  against the planted truth, not against twins: `tests/test_h3_place_steps_fixtures.py`, one
  class per fixture (`TestKReg31`, `TestKIrrD2`, `TestKJoints`, `TestKReg31Tilt`,
  `TestColourDsRot1Tilt`), four arms (full, D only, S only, none) through the production window
  pass on the excerpts, three laws (the terms place; a term taken away misses by the step; a term
  the fixture lacks changes nothing) (slow); S alone is held at 0.1 cell, section 6 item 4's
  dated line. The no-profile identity by `tests/test_h3_place_terms_identity.py` (fast).
- F4: "the stepped fixtures decoded to their clean twins' certificates" by ONE case,
  `tests/test_h3_e2e_sims.py::test_a_stepped_k_page_decodes_like_its_clean_twin` (slow, in the
  existing sim decode family; since 2026-11-26
  `test_a_stepped_k_page_decodes_from_its_truth_file`, the page decoded with `--sawtooth` from a
  file written from its planted truth list, and
  `src/holo/sawtooth/tests/test_e2e.py::test_a_stepped_k_page_decodes_from_its_measured_file`): the WHOLE steps-k-reg31 page at one worker against `decode_k_w1`,
  verified, the K sim's payload, every placement with a print slice at k = 3, every certificate
  the printed page's, 48 certified against the twin's 48 (pinned); 19.0 s against the twin's
  17.1. The plan named an excerpt; its 4 x 4 tiles cannot verify (16 tiles against the volume's
  23 source symbols) and have no clean twin render, so the whole page stands (section 8's
  findings). The other fixtures are held at window level (F3) and not decoded.
- F5 (the detector's tests moved with it on 2026-11-26: `tests/test_h3_step_terms.py` is
  `src/holo/sawtooth/tests/test_detect.py`, `tests/test_h3_steps_gate.py` is
  `src/holo/sawtooth/tests/test_gate.py`, `tests/test_h3_step_terms_fixtures.py` is
  `src/holo/sawtooth/tests/test_detect_fixtures.py`, the names in them kept): per commit by the
  detector's synthetic classes in `tests/test_h3_step_terms.py` (planted
  rasters: `TestK2Loss`, `TestK2Gain`, `TestK3Loss`, `TestK3Gain` find every planted line and no
  other; `TestClean` none, and the gate ends it after pass 1; `TestJointsOnly`, `TestUnblurred`,
  `TestSteep`, `TestDotJoints`, `TestUnits`) (fast); on the rendered fixtures by the gate's slow
  classes on the excerpts, `tests/test_h3_steps_gate.py` `TestKExcerpts`, `TestPExcerpts`,
  `TestColourExcerpts` (the verdict table through the row's job, gated equal to ungated where a
  schedule is read) [2026-11-27, SAWTOOTH-SPLIT step 6: the row is gone; these classes, in
  `src/holo/sawtooth/tests/test_gate.py`, run through `holo.sawtooth.measure`], and `tests/test_h3_step_terms_fixtures.py` (the K signs on 1400 px crops of
  the excerpts, the tilted colour one-dot joints on the whole render, P turned 15 mrad) (slow).
- F6: the S-only fixtures (`steps-k-joints`, `steps-p-joints-half`) as the gate's "no schedule,
  no joints" check in the same excerpt classes (slow), since the owner's answer of 2026-11-24
  ("S as the gate gives it": joints only on an axis whose pass 1 reads a schedule); S placed by
  `TestKJoints` and the colour class of `test_h3_place_steps_fixtures` (slow); bit-identical
  without joints by `test_h3_place_terms_identity` (fast).

Cost: M0 took 10 min at two processes; F7 is minutes on stored material; the fixture matrix
renders in 17 s and is cached; the detector costs 266 s serial per 2400 dpi capture; the decodes
are F2 (two of page 7), F3 (four), F4 (one), F5 (the detector on 14 scans, the mean-of-three
rerun), F6 (14 scans twice), each on a go.

## 11. The owner's decisions

1. **What the pose means once D exists.** *Mean lattice, D gauged by its own least-squares line
   over the window* (the panel's majority, the judge and the debate's judges): no stored affine
   and no affine consumer moves, the lattice gain is measured alone, the chain stays within a
   tenth of a cell, the drift a fitted pitch leaves is the pose's own and a scale-fitting
   refinement's to remove, and the switch to the other form is a change inside `window_terms` and
   the fit, the facts being the same; "a false line costs only the bits near it" is an inference.
   *Device lattice, D cumulative in the window's cells*: the model's literal list and `pitch_px`
   the printed cell, one J per region; but the fit must then return the device lattice (the
   window's lines convert it exactly), every stored native affine of a stepped capture changes
   meaning (the analyzer, the diag, about ten instruments under `measure/`), the chain prediction
   and every probe must subtract D from the first placement on (4 cells over one stride on page
   7), and section 0 of MAPPING-PLAN is rewritten.
2. **D's pooled subject at phase 2: decided 2026-11-21.** Each page stands on its own; the
   captures of one page pool by agreement on values on a capture-page key; never across pages.
   The print-keyed measurement is dropped.
3. **Phase 2's go.** F7 has measured it (its row): the profile's residue on page 7 is five column
   lines a cell off, worth 13 % of the uncertified tile-planes, which a pilots-and-certified-cells
   refiner re-indexes; the larger residues are the 2 px level's alias (F10's ladder item, 15 points
   of placement) and the magenta read (F10's equaliser). The pick is now the order: the ladder's
   cross-level seed first, then phase 2. *The original terms:* F1 to F6 ship first; phase 2 is built if the
   residue on lines shows lines the profile missed or invented (the 1200 dpi scans are the likely
   case: 22 false joints over the seven scans, page 3's cluster of 12 false dropped lines and 13
   false joints among them); the S/D split of those errors is already in `compare.py`'s output
   and can be read before the decision. *Unconditionally*: the full sketch at once.
4. **Whether healthy captures of that scanner may move once S applies.** The joints sit at the
   same columns on every capture of the flatbed, clean prints included; the cost on their read is
   unmeasured and F6 measures it.
5. **Old snapshots.** Every snapshot in the record that predates the profile fails at the fold by
   section 4's rule, which names the capture; the alternative is a window state deferred until the
   capture's profile stands.
6. **Reaching exhausted windows** when a term revision moves their lines: a fresh `Window`
   generation minted for them (no law change, a new window id), or the read-set law changed for
   retired rows.
7. **The certification worker**: dedicated, born on K too (this plan),
   or a second product of `fields.collect`, which is absent on K.
8. **Outside the receiver, each needing its own go:** the print route's prevention (the page box,
   the queue check, the ruler); the record's line on the blind close (experiment 049 lists it as
   not shown); the read's equaliser on M. And every heavy run above.

## 2026-11-25/26: what page 7's decodes showed about phase 1

The detector no longer lives in the receiver. Since the sawtooth split of 2026-11-26 it is
`src/holo/sawtooth/detect/` and runs as `./confetti.py sawtooth`, which writes a capture's lines
and joints into a sawtooth file that a decode reads (`SAWTOOTH-SPLIT-2026-11-26.md` sections 4
and 6). Its faults travelled with it (same, section 9), and the code citations below are to its
files in this tree. Phase 2, which refined D from certified tiles inside the receiver, was built on
a branch that was not merged; its withdrawn design is `STEP-TERMS-PHASE2-2026-11-23.md`, and what
its runs on page 7 delivered is `experiments/049-stage5-cmy8-dropped-lines.md` section 049.17.

P3 decoded the untouched 2400 dpi page 7 under the detector's profile with phase 2 live. Its tail
of resumed runs and analyzer passes decoded the page further under the detector's D, and the truth
resume under the lab's list (049.17.1 and 049.17.2). The review of 2026-11-25
(`STEP-TERMS-REVIEW-2026-11-25.md`, REV, cited by section) traced phase 1's faults to their
decisions; each is listed here with the review's citations. Short names for records in this tree,
cited by line: DET = `measure/e049_steps_detector/README.md`, BLIND =
`measure/e049_blind_steps/README.md`, RES = `measure/e049_steps_residue/README.md`. Run A is the
first decode of page 7 through the receiver's own profile (section 6, "The first decode,
2026-11-21"). Nothing below is built.

1. **The index is a cell off by construction.** The detector's evidence is lattice phase, which fixes a
   line's residue but not its cell (section 1, "The sign, and who reads it"). The per-line slip repair is
   a circular mean modulo one cell, to which a whole-cell error is invisible
   (`src/holo/sawtooth/detect/_axis.py:137-144`), and the cell is then fixed from the pooled split
   (`src/holo/sawtooth/detect/_tracks.py:339`) (REV 2.1(1)). Existence is strong: rows 1,972 of 1,974
   and columns 1,517 of 1,526 found over the 14 e049 scans (DET:544-545). The index is not: 47 of 686
   columns over the seven 2400 dpi pages are not at place within a quarter cell of the axis constant
   (DET:137-149; REV 2.1(1)). On page 7 P3's profile held five columns a cell off (673, 696, 743, 767 and
   1050 for the lab's 674, 697, 744, 768 and 1049) and one row (3144 for 3145) (REV 1; 049.17.3).
2. **The re-measurement of flagged lines stayed owed.** The content reader flags a line misplaced or
   unclear where a content boundary sits a cell from the measured END
   (`src/holo/sawtooth/detect/_sign.py:250-286`). The third change of section 1 ("The port"), a flagged
   line re-measured a cell either side before the fact is born, was never built, and the command does
   not do it either. The sign reader's own count on page 7 is ten column lines read misplaced or unclear
   (section 1, "The sign, and who reads it"), so which lines the re-measurement would touch is for the
   review's M3 to settle (REV 2.1(2), 6). The command's second run asks the same question of certified
   tiles after a decode: each line tried where it stands and a cell either side (SAWTOOTH-SPLIT section
   7); it is not measured on real material.
3. **The fact drops the content verdict and the sign doubt.** The detector's `StepLine` holds the content
   verdict and the sign reader's confidence (`src/holo/sawtooth/detect/_profile.py:64-91`, the stats at
   269-280). A line of the file keeps its points, its dots and its sign only
   (`src/holo/receiver/lib/sawtooth_file.py:75-82`; `src/holo/sawtooth/convert.py:203-208`), so both are
   lost on the way to the decode (REV 2.1(3)). An unread sign takes its axis's sign where at least three
   lines of the axis were read and all read one sign, and an axis that still holds an unread line is left
   out of the file with its count as the reason (`src/holo/sawtooth/convert.py:8-20, 67-75, 128-142`).
   Phase 2's projection wrote a NaN confidence for every line it moved or added, and its solve read only
   dots and sign, so the detector's whole-page evidence for a line weighed nothing against three tile
   reads (REV 2.1(3), 2.2(6)). That code is not on main. The second run's rule judges a line on the
   tiles' evidence alone (SAWTOOTH-SPLIT section 7), so the detector's evidence weighs nothing there
   either (inf.).
4. **Joints read as lines.** A joint loses 2.9 to 3.8 px against a dot's 4.0 px, inside the step
   tolerance (BLIND:159). The frame separates the two only where the lattice drifts more than a joint's
   scatter, and the scanner's comb is barred as an input by the owner's ruling of 2026-11-21 that no
   constant of the print or the scanner enters (this plan's head) (REV 2.1(4)). Run A's profile wrote
   three of page 7's eleven joints as lines, lab 80, 301 and 964 (RES:133-134). P3's profile wrote one,
   964 (REV 1; 049.17.3). Phase 2 removed 964 at revision 1, right by the lab, and a joint written as a
   line and then removed was modelled by nothing, since the pose models only the joints the profile
   names (REV 2.1(4), inf.). A decode on main models only the joints its file names (SAWTOOTH-SPLIT
   section 4), and the second run removes no line (same, section 7), so a joint the detector wrote as a
   line stays a line (inf.).
5. **The invented edge rows.** P3's profile carried rows at page rows 0 and 3328, which phase 2 left
   unjudged at every revision (REV 1; 049.17.3). They come from the per-region crop (inf.): the
   whole-raster list had none (RES:127-129), and the edge guard reads against the crop's field
   (`src/holo/sawtooth/detect/_axis.py:395-417`) (REV 2.1(5)). The command measures each region on its own
   crop (`src/holo/sawtooth/measure.py:8-20`), so the fault stands (inf.).
6. **The serial bands.** The band stage is serial though written to fan out
   (`src/holo/sawtooth/detect/_band.py:199-211`; section 4, "The detector's job"). The per-line
   re-measurement rebuilds every other line's position per band in Python, about lines squared times
   bands (`src/holo/sawtooth/detect/_axis.py:398-401, 473`; inf.). Standalone the detector takes 354 s
   at 2400 dpi, 209 s of it in the bands (DET:512). Inside P3 the receiver's steps row held the mint for
   150.7 cpu-s with 17 workers idle, 1.3 % of the wall (inf.; REV 1, 2.1(6); 049.17.5). On main no window
   waits for it: the windows are minted at the survey's fold (SAWTOOTH-SPLIT section 8, step 2a), and the
   detector's time is the command's, paid before the decode.

What the lab's list did in the detector's place. The truth run decoded page 7 from the export after
the second maximal pass, with the lab's list as a capture-wide profile, every placement dropped and
944 windows placed anew, and the chain then added 417 certificates to the detector D's 5,040 (inf.;
049.17.2). The strip, tile columns 10 to 12, where the detector's misplaced columns 673, 696 and 767
and the removed true 815 lie, went from C 4, M 46, Y 127 of 156 tiles at the injection to C 117, M
125, Y 148 at the chain's end (049.17.3). The lab's list replaced D and S at once, and every placement
was dropped and the truth run placed 944 windows anew; the record separates none of the three (inf.;
049.17.3).

### S: where it stands and the plan

**What S is today.** S is per capture, in scan px. On main it comes from the capture's sawtooth file:
one list of joints per scan axis, each a position and a signed size in native px
(`src/holo/receiver/lib/sawtooth_file.py:123-135`). The placement carries the joints that cross its
window as its `scan_joints` slice, in native px, and `pose_for` reads them in each reader's raster
(SAWTOOTH-SPLIT section 4, "The joints' frame"). The detector writes joints only on an axis whose pass
1 reads a schedule, only from regions whose full pass stood, and, where more than one region stood,
only a joint two of them read within one device cell (`src/holo/sawtooth/measure.py:32-50, 238-258`).
That is the owner's answer of 2026-11-24, "S as the gate gives it" (section 10, "The proofs since the
suite plan", F6). Joint recall under the two-region rule is not measured (section 1, "The schedule
gate").

**The gate.** On a capture with no dropped lines the detector reads no joints: pass 2, which alone
reads them, runs only on an axis whose pass 1 reads a schedule (`src/holo/sawtooth/measure.py:32-48`).
A decode of such a capture carries no S (SAWTOOTH-SPLIT section 9, "no S on an axis with no D"). What
that costs is measured once, on e046's clean capture, (i) below: the comb's joints, supplied through a
resume snapshot, certified +163 tile-planes (+43 %) on the tiles they cross at the last moment neither
arm had been steered, +137 (+11 %) at the close, and nothing on the page's total.

**Page 7.** Run A's profile held 8 of the 11 joints and wrote the other three, lab 80, 301 and 964 at
1,561.8, 3,289.1 and 8,473.4 px, as D lines (RES:133-134). P3's first profile wrote 964 as a line
(049.17.3), and phase 2 removed it at revision 1. The detector's profile the truth injection dropped
(revision 25) held 10 joints and no line at 964: its joint positions skip the slot between 6,741 and
10,198 px, and the nearest of its 95 column lines lies at 8,413 px by its median, 60 px from 964's
8,473 px (inf., read from the injection's base snapshot, `scratch/e049-phase2/resume3-p7-2400/facts.npz`
among the run files on machine 5). So 964 carried no S in it. Phase 2 did nothing for S: its design
deferred the scanner's joints (`STEP-TERMS-PHASE2-2026-11-23.md`, status and section 9). The truth
injection carried the lab's 11 joints, each of sign +1 (lost). The two without a `step_px`, 743 and
1846, were given the others' median, 3.318 px, which is no measurement; the detector's dropped profile
read them 2.465 and 3.305 px.

**(i) The joints on a clean capture, experiment 046, 2026-11-23.** Two decodes on machine 5 of e046's
un-turned 2400 dpi Canon capture of the three-width sheet
(`scratch/e046/e046-c2-cmy8-r0775x0850x0700-scan-2.tiff`, format `c2-cmy8-r0775x0850x0700@53x37`), from
one tree, at 18 workers and `--diag 8023`, each capped at forty minutes, one after the other. Arm noS
was the decode as it then was: the gated steps row read no schedule on either axis and wrote no line
and no joint. Arm S resumed from a snapshot holding one fact, the capture's profile with the comb's
joints across the width and no line.

The joints were supplied by the detector's full pass on the whole raster. It found 7 column joints, at
j = 0, 2, 4, 6, 8, 9 and 10 of the lattice, sizes 3.25 to 3.71 px, and no row line or row joint. It
also found 4 column lines, false on a clean print, which were dropped. The found joints were fitted to
the lattice x = a + b j, a = 1,558.51 px and b = 1,728.097 px, residuals -3.25 to +2.51 px, and
completed to the scanner's 1,728 px comb: eleven joints across the width, each of the found median
size, 3.559 px, and the loss sign. The comb sits 1.62 to 4.72 px before page 7's lab joints on the same
platen, 3.02 px at the median (inf.).

| arm | certified C / M / Y (all) at the close | placements | summed cpu-s | wall |
|---|---|---|---|---|
| noS | 1,328 / 1,570 / 1,837 (4,735) | 945 | 18,575.1 | 26 min 43 s |
| S | 1,352 / 1,565 / 1,807 (4,724) | 906 | 17,276.0 | 32 min 34 s |

Both arms ended VERIFIED with the same payload before the cap. Both closes fire at the page's fountain
threshold, so the count at the close measures the threshold, not the arm. Certified tile-planes by
the tile's place against the comb, at 1,170 cpu-s (the clean mark, before either arm was switched)
and at the close:

| tiles | noS, clean mark | S, clean mark | S - noS | noS, close | S, close | S - noS |
|---|---|---|---|---|---|---|
| crossed by a joint (584) | 375 | 538 | +163 | 1,244 | 1,381 | +137 |
| within 32 cells of one (582) | 644 | 597 | -47 | 1,480 | 1,446 | -34 |
| beyond 32 cells (795) | 968 | 916 | -52 | 2,011 | 1,897 | -114 |
| all (1,961) | 1,987 | 2,051 | +64 | 4,735 | 4,724 | -11 |

On the crossed tiles S certified 43 % more than noS at the clean mark and 11 % more at the close
(inf.). At the close 190 of their tile-planes were certified in S only and 53 in noS only. Off them S
certified 99 fewer at the clean mark and 148 fewer at the close. At the clean mark S had 477
placements and noS 517.

Placement under S: 794 of its 906 placements carried one comb joint in their x slice, each of 3.5592
native px; none carried two, none a gain. The 39 fewer placements are 55 windows placed in noS only
and 16 placed in S only. Of the 55, 49 are at level 2, and 46 of those were seated in S and had run
no place job when S closed. Of the 16, 14 hold a joint, and noS had settled 13 of the 16 as refused.

What the records cannot say. The owner steered both arms from the pane, differently. S's place row
was switched off at 1,170 cpu-s with 477 placements and stood off for 15,320 cpu-s; noS's first
switch came at 4,824 cpu-s, after its last placement. So past the clean mark every number, the close
included, compares two steerings as well as S against none. Neither run had `--complete`. At more
than one worker the certificate set varies from run to run (84, 90 and 80 certificates on identical
code at eight workers), and there is no repeat at 18 workers. The -11 at the close and the +64 at the
clean mark are inside that bar, and the +163 and +137 on the crossed tiles above it, but nothing
measures a class's own noise. It is one capture and one run per arm. The runs lie on machine 5 under
`scratch/phase2-s/`.

**(ii) The joints read on page 7, run A's record, 2026-11-23.** A library read of run A's stored
placements, no decode: the receiver's colour read and its tile cut and scan attempt, at level 1 (4 px
a cell) and level 2 (8 px a cell). Arm K is the placement as stored, arm D the same with its joint
slice emptied, arm L the same with its joint slice replaced by the lab's joints. D - K is an upper
bound of what S is worth: every placement's affine was fitted with its joint slice, and a decode
without S would absorb part of each joint into its translation and scale.

| what | level 1 | level 2 |
|---|---|---|
| cell error S is worth within 8 cells of a joint, C / M / Y (D - K) | +0.030 / +0.034 / +0.026 | +0.029 / +0.035 / +0.025 |
| the same from 8 to 32 cells | +0.025 / +0.013 / +0.010 | +0.025 / +0.015 / +0.010 |
| the same beyond 32 cells | under 0.005 | under 0.005 |
| certified tile-planes on the 416 tiles of the 8 joints the slices carry, K against D | 226 against 153 | 312 against 211 |
| what S is worth there, and as a share of K's | 73, 32 % | 101, 32 % |
| the lab's joints in place of the profile's, L against K | 224 against 226 | 307 against 312 |
| the 156 tiles of the three joints written as lines, K against L (the lab's joint added) | 129 against 62 | 158 against 75 |

The lab's joints read the same as the profile's: L's cell error lies within 0.007 of K's in each band
and plane. On the three joints written as lines S is not missing, since the joint is modelled as a
print line. Adding the lab's joint on top of that line models the joint twice: it costs 67 and 83
tile-planes and +0.020 to +0.038 of cell error within 8 cells. The arm that removes the line and adds
the joint was not run. The read cannot say how many certificates a whole decode without S would mint,
nor whether the same windows would place without S.

**(iii) Where the two lists put a joint.** The lab's list puts a joint a median 2.7 to 3.45 px after
the detector's position (range -1.8 to +5.7 px), about a joint's own width (2.9 to 3.8 px, BLIND:159):

| the detector's joints | joints both lists hold | lab after detector | median |
|---|---|---|---|
| run A's profile | 8 | -1.8 to +5.7 px, seven of the eight after | +3.45 px |
| the profile the truth injection dropped (revision 25) | 10 | -1.8 to +5.7 px | +2.7 px |

Both lists are in native px by centre once in a file (`src/holo/sawtooth/lists.py:1-16`), so the half
px of the two conventions is not the difference (inf.). The lab's x is the END of the thinned cell, the
detector's the first px after the joint's band. A joint's band lies inside the thinned cell, so the
lab's x would sit at or after the joint's own edge; that is a reading of the conventions, not a
measurement. Under affines fitted with the detector's joints the two read the same, (ii). Which reads
better in a decode, where placement fits under each, is not measured.

**What else the records say S costs.** On run A's record the three joints written as lines "cost no
certificates measurably (the excess is -32, -4 and +4 tile-planes)" (RES:250-251). The chain on page 7
cannot separate S's part from D's: the truth run replaced both at once (049.17.3). On the joint tile
columns the truth run certified C 6 of 60 targets against 21 of 155 off them, and `max3` C 36 of 54
against 97 of 134; the strip holds joint tile column 11 (inf.).

**The plan for S, proposals.** Each item is a proposal for the owner's decision; none is built. The
order is this wrap-up's own; items 3 and 4 are the review's families D and B (REV 3). The review's lead
orders D's no-regret set and gives no order for S (REV 5).

1. **The measurement that comes first, now cheap.** Two sawtooth files for one capture of page 7 that
   differ only in their joints, D held at the lab's: both carry the lab's lines (`sawtooth --list` on the
   lab's list), one the lab's joints and the other the detector's (`sawtooth` measuring the same scan).
   One decode each, `decode --sawtooth FILE`, with the pane left alone in both, since (i)'s arms cannot
   be compared past their first switch. It measures in a decode what (ii) could not, placement under
   each S, and it decides (iii). A file holds one joint list per scan axis
   (`src/holo/receiver/lib/sawtooth_file.py:129-137`), so the second file is the first with those lists
   taken from the detector's file (inf.); no tool writes it today.
2. **Joints read on an axis with no dropped lines.** The gate reads none there (the gate, above), and
   (i) measures what that leaves on a clean page: +11 to +43 % on the tiles the comb crosses, nothing on
   the total. Reading them means pass 2 on such an axis, which the gate spares: the full pass takes 354 s
   at 2400 dpi (DET:512), where the gated one ends after pass 1 in seconds
   (`src/holo/sawtooth/measure.py:47-48`).
3. **A classifier of joints against the capture's own joint lattice** (REV 3, family D). A line is
   tested against the capture's fitted joint lattice and written as a joint where it fits, with an
   exception for a line that has a joint on it, the 744 case. On page 7 it addresses the three joints run
   A wrote as lines and 964 on P3 (REV 1, 2.1(4)). The lattice is fitted from the capture's own joints,
   as (i)'s comb was, not from the comb's constants (inf.); whether that stands under the ruling of
   2026-11-21 is part of the decision. On main it would sit in the command, where the joints of a capture
   are merged across regions (`src/holo/sawtooth/measure.py:238-258`), not in the receiver (inf.). In the
   review's comparison it is the only family that classifies joints (REV 4).
4. **The device view** remains the review's proposal B (REV 3, family B) and is not main's design. It
   writes the capture's native planes through a per-row index map that inserts whole scan pixels, the
   joints inserted in px with D's lines (REV 4), the slices empty. Main reads a file's lines and joints
   where cells are read instead (SAWTOOTH-SPLIT section 4). The device view bakes the detector's index
   into pixels, so the lead names it the strongest candidate only once the owed re-measurement of fault 2
   above holds on the 14 scans, its premise measured first (REV 5; REV 6, M1 and M3).

Note of 2026-11-30: where this section speaks of the command's second run (faults 2, 3 and 4
above), it describes the command as it stood before the merge a7fd9110 of 2026-11-27. Since that
merge the second run is gone and the command has one form (SAWTOOTH-TRUTH-2026-11-27 section 3.9): with
`--facts` the lines and joints a decode's certified tiles read replace the blind file's where they
see, and where they are blind the blind file stands. The command as it is: API.md section 9b; how
well it works on the fourteen captures of experiment 049: that experiment's section 049.18.
