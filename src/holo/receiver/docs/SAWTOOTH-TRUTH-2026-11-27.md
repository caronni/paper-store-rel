# SAWTOOTH-TRUTH-2026-11-27: lines and joints from the truth a decode has certified

Status: the brief and the record of the rebuild of `./confetti.py sawtooth`'s second run.
It supersedes section 7 of `SAWTOOTH-SPLIT-2026-11-26.md`
(the second run that tried each line one cell earlier and later). Names: BLIND is the detector
that knows nothing of the page's content (`src/holo/sawtooth/detect`, `measure.py`,
`convert.py`); TRUTH is what a decode's certificates fix (every printed cell of a certified tile
and plane); a BAND is one tile's width along a line (a row line crosses one band per tile column
of its page).

## 1. The owner's orders (2026-11-27, verbatim)

> should we try the following:
> 1) a run determines for each scanner pixel column and row how much support it has. if there is
> 'not enough' truth on that line, it's considered 'blind'.
> 2) a first run uses the blind detector, future runs use the blind detector where they are blind
> 3) for sufficiently supported lines, we use the lab-style ground truth detector.

> also, if sawtooth is run, it probably should always independently determin if there are scanner
> joints, and express those, even if there is no D.

> also, somehow we need to make columns with only one certified plane work as well as possible,
> even if eg Y is there and C and M are missing still...

On joints: "you can not assume there won't be x axis artefacts (the HP has them) and you can not
assume each scanner has the same uniform line distribtution in y." On a profile per scanner: "we
are not confident that the joints / defects (especially if there are X axis ones) are the same
for each capture. i'd caution against a per-device profile". On the planes: "yes, we assume it is
a print property (rescaling the print) and not a plane property." On lines that stay wrong
because they blind their own tiles: "an option is also a run without lines, for the operator to
use to get rid of persistent falsehoods". On the present second run ("should we trash your
'incremental' detector, and try the lab's one where relevant?"): it goes. The go: "Once your
investigation is done, rebuild sawtooth as discussed."

## 2. What was measured first

`measure/e049_truth_lines/README.md` is the record (page 7 of e049 at 2400 dpi, the snapshot of a
decode after 30 minutes: 3,540 certified tile-planes, C 1,421, M 675, Y 1,444; 1,649 of 1,872
tiles with at least one plane). In short:

- Certified cells are the ground truth, cell for cell (all 3,540 tile-planes, 14.5 million cells,
  none differing).
- The lab's finder with truth only on the certified tile-planes finds all 141 row lines and all
  98 column lines at their cell indices, with no false line, and all 11 joints at their scan
  positions. The blind detector's file for the same scan has 2 false row lines, 5 column lines a
  cell off, 1 false column line (a joint) and 10 of 11 joints.
- The lab's tile lock does not survive unknown cells as it stands; with three small changes it
  does, and is unchanged on full truth (`measure/e049_truth_lines/finder.py`, `lock_tile_known`).
- One band alone finds a line at its cell index 92 to 95 % of the time with the planes as
  certified, 69 to 77 % with yellow alone. A vote of k bands is right 97 to 99 % at k = 3 and
  about 100 % at k = 8 with the planes as certified; yellow alone 92 to 97 % at k = 8 and 95 to
  98 % at k = 12. From k = 3 up the vote called no false line.
- The lab's own rule calls nothing from fewer than 8 linked bands, which is too strict where truth
  is thin: magenta alone loses 38 row lines that most of their own 3 to 10 bands see.
- Yellow alone in tile columns 10 to 12 has all 8 column lines at their index by their most common
  index, three of them one cell off in some bands, and loses the joint that stands four pixels
  beside a printer line there (cell columns 743 and 744): a joint beside a line is the hard case.
- A line found from one plane sits on that plane's own lattice in pixels (with the plane's full
  truth: C rows -1.0 px, columns +1.6; M +1.0 and -1.1; Y 0.0 and -0.5) and at the same cell
  index in every plane.
- Not measured there: the start from a decode's placed windows (every variant started from the
  reference's page affine).

The record also holds: page 7 with no line list at all places 58 of 2,226 windows and certifies
97 tile-planes in 20 minutes (`measure/e049_placement_control/README.md`), against 1,200 windows
and 3,398 certificates with a list. In the receiver a line's shift is keyed on the cell index and
applied before a plane's own offset (`lib/page_map.to_pixels`), and a line of the file becomes a
cell index through the window's own grid with no plane offset (`lib/page_steps.steps_in_window`).

## 3. The design

**3.1 The reading (truth).** For each certified tile and plane: start from the placed window that
owns the tile (the receiver's owner rule: the finest level, then the most cells), take its grid
over the tile as the start, lock a local affine on the tile's known cells, then measure one
offset for each cell row and each cell column of the tile (the lab's reading: one row of known
cells rendered into scan pixels and correlated with the scan's density in that plane's own
channel, R for C, G for M, B for Y; for K the channel mean). Unknown cells weigh nothing and are
left out of every mean. The result of a tile and plane is, per axis, the centre of each cell row
(or column) with its peak quality. No constant of one page, printer or scanner: k is the
format's, the cell size is the placement's.

**3.2 Dropped lines, pooled before they are called.** A line that thins cell i by d dots of k
shortens the gap before i and the gap after i by d/2 dots each; a repeated line lengthens them.
Per band the gaps are taken against their own running baseline (the local cell size). For every
cell index of a page and axis the deficits of its two gaps are pooled over the bands and planes
that read it, each plane with its own measured noise: a mean in dots and a standard error. That
pooling is exact because a dropped line is locked to the cell index, the same in every plane.
- SIGHTED: a cell index is sighted where at least `MIN_BANDS` bands read it and the standard
  error is small enough that one dot would stand `Z_SIGHT` standard errors out. Elsewhere it is
  BLIND.
- CALLED: at a sighted index a line stands where the pooled mean is nearer a whole number of dots
  d != 0 than zero and is at least `Z_CALL` standard errors from zero; its dots are |d| and its
  sign that of the deficit. A sighted index with no call has NO line.
- The constants are few, stated with their reason, and checked against the measurement's stored
  per-band data (section 2) before they are trusted: the right index on every reference line that
  is sighted, no false line, for the planes as certified and for each plane alone.
- The first and the last cell index of a page are never a line.

**3.3 Joints, always, on both scan axes.** A joint is locked to the scan: the same scan column
(or row) in every band, drifting across cell indices where the page is not square to the scanner.
After the dropped lines are taken out of the gaps, the remaining deficits are pooled by scan
position, per scan axis, over the whole capture (every page and scrap that crosses that
position). A joint stands where at least `MIN_BANDS` bands show a deficit at one scan position
well beyond their scatter; its size is the pooled deficit in pixels, signed (lost or doubled). No
spacing is assumed, nothing is carried between captures, and both axes are read alike.

A SQUARE PAGE (amended 2026-11-27 while step A was being built; this wording overrides the steps'
orders where they differ). Where a page lies so square to the scanner that a joint sits on one
cell index in every band, a line and a joint cannot be told by where they stand, and they are
told by their form: a line's deficit is a whole number of dots and lies half on each of the two
gaps beside its cell, so its two neighbours read half of it; a joint's deficit is whatever the
scanner lost and lies on the gap it cuts. A deficit of a line's form is CALLED A LINE, there as on
any other page, and its record says the page was square there; every other deficit is a joint.
If such a line is in truth a joint that cuts its cell through the middle and loses a whole number
of dots, the file's line still maps cells to pixels as the joint would, on a page this square.
Nothing is left to the blind detector for this reason: an earlier wording had such an entry
written as the blind detector had it, which would have left every line of a square page blind.
Where a sheet was captured twice the question does not arise (3.8): a line keeps its cell index
on both captures, a joint does not.
The owner, told that the blind detector too can write a printed line as a joint on such a page:
"since the effects are indistinguishable, i guess it's okay that the attribution is not resolved.
if we have a drop line, it's a drop line, and if the page lies square, the coordinates match.
right?" It is so to within a fraction of a cell for the one row or column of cells the step falls
in, and it stops being so only where the page is tilted enough to tell the two apart.

**3.4 Truth replaces blind where it sees.** The second run's file is: at sighted cell indices the
truth's lines and nothing else; at blind ones the first file's lines; at sighted scan positions
the truth's joints, at blind ones the first file's. Every line and joint is recorded in the
file's notes with its source (truth or blind) and its numbers (bands, mean, standard error), and
each axis with its sighted stretches. The file format `holo-sawtooth-1` does not change: a new
line is written as a polyline through the measured END edges of its cell, one point a band; a
region's cell size is recomputed by the file module's function, its device size taken from the
reading's own baseline. (Amended 2026-11-27: the first wording put the polyline through the placed
windows' grid and carried it straight to the region's edges. Measured on page 7 the same day: a
printed column line bows by up to 15 px down the page, and each band's measured END edge stands
within about a pixel of the lab's line; so a point is held to its neighbouring bands, never to one
straight line, and the polyline is carried to the region's edges along its nearest few points.
The measured edges are used instead, the planes of a band
pooled, and the file made that way stands within about a pixel of the lab's three-plane lines.)

**3.5 The first run and blind places.** The blind detector stays. It reads joints on both scan
axes on every axis it can measure, whether or not it finds dropped lines there (today it reads
them only where it found lines, and discards them with an axis that has fewer than three strong
lines). Its merge of joints across regions counts agreement only among regions that cover the
position.

**3.6 What goes.** `evidence.read_lines` (the three candidates), `rule.py`, and the parts of
`second_run.py` that serve them (`move_line`, `moved_cell`, `near_keys`, `_found`, the judging and
its notes), with their tests. What stays: the inputs and their refusals, the scan check, the
snapshot to resume from, the next-step lines, the command's flags.

**3.7 Not built here.** No change to the receiver's decode. No per-scanner profile. The operator's
way out of a line that blinds its own tiles is a decode without a file, which exists.

**3.8 Several captures of one page** (the owner, 2026-11-27, while this was being built: "One
thought: sometimes we have multiple captures per page."). A certificate fixes a tile of a PAGE,
whichever capture's reading produced it; a dropped line is the print's, the same on every capture
of the sheet; a joint is one scan's. So:
- each scan reads, through its own placed windows, every certified tile of its pages, also those
  another capture certified;
- the second run takes every scan of the decode in one run, and a page's dropped-line deficits are
  pooled over all its scans, in dots, each scan and plane by its own noise, so that scans of
  different resolution pool; the page's call then serves each of its scans, which writes a line
  where its own bands measured it;
- two scans that call differently at a cell index each sights on its own do not show the same
  print: then every scan of that page is called on its own readings, and the run says so;
- joints are found per scan and never shared;
- one file a scan as before, and one snapshot to resume from for the whole run.
Not built: a line placed on a scan that has no placed window over a certified tile near it; there
the blind detector's result stands.

**3.9 Blind and seeing areas, not first and later runs** (the owner, 2026-11-27, of the second run
still to be built: "i don't think we need to distinguish between 1st and subsequent runs. instead
we distinguish between blind and true seeing areas?"). This overrides 3.4 and 3.6 wherever they
speak of a first file and a second run. The command has ONE way of working:
- it measures every scan it is given with the blind detector (or takes the operator's line list in
  its place);
- where a decode's snapshot is given with it, the certified tiles are read (3.1) and lines and
  joints decided by pooling (3.2, 3.3); where they SEE (a sighted cell index of a page axis, a
  sighted stretch of a scan axis) their result stands and the blind detector's is removed; where
  they are BLIND the blind detector's result stands as it is;
- with no snapshot every place is blind and the file is the blind detector's: what the command
  did before.
So nothing is taken from the file a decode ran under: that file is not an input any more. The
blind detector is run again on every call, which costs its time (its bands run on the operator's
workers). The file has one name whatever went into it; with a snapshot, the snapshot to resume
from is written beside it. The rules of 3.4 for a line of the first file apply to a line of the
blind detector, unchanged. The owner's plan of the morning says the same: "a first run uses the
blind detector, future runs use the blind detector where they are blind".

## 4. The steps

Gates: `env/bin/python -m pytest src/holo/sawtooth/tests -q`, the receiver's fast lane,
and the slow-gated files a step names, each alone.

| step | what | stands |
|---|---|---|
| A | the reading over certified tiles from placed windows (3.1) and the pooled call of lines and joints (3.2, 3.3) as modules of the command, checked against the measurement's stored per-band data and on the simulated stepped pages | |
| B | the blind detector reads joints always, on both axes (3.5) | |
| C | the command's one way of working (3.9): the blind detector on every scan, the reading where a snapshot's certified tiles see, truth replacing blind there, the file and its notes (3.4); several scans in one run, a page's lines pooled over its captures (3.8); the old second run removed (3.6) | |
| D | the rebuilt second run scored on page 7 against the lab's list, from the decode's placed windows; the documents; the review of the whole change | |
