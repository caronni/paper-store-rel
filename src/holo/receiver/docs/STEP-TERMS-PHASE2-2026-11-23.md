# STEP-TERMS-PHASE2-2026-11-23: the print sawtooth refined from certified tiles

**Status: WITHDRAWN (2026-11-27).** Built on 2026-11-24 and 25 on a branch that was not merged.
Qualified on the untouched 2400 dpi page 7 of experiment 049 on 2026-11-25 and 26, and failed: on
the page the schedule was right five times and wrong five times, every wrong call a removal, of two
lines held a cell off and of three true lines; the misplaced lines' certified tiles were not raised; and its installs held the engine
for an estimated 16 to 27 % of the decode (section 7, "What P3 showed"). The owner's ruling,
2026-11-27 (verbatim): "phase 2 is a failed attempt, we document how it was designed, what it
delivered and in which ways it failed. maybe it will be recreated at a later time on a different
basis." Superseded on main by the sawtooth split (`SAWTOOTH-SPLIT-2026-11-26.md`): none of what this
document adds to the receiver is in main's receiver.

**Reading this document (2026-11-27).** Its code paths, line numbers and commit hashes are those of
the tree it was built on, main at `b3228146` plus the branch that was not merged, and that tree is
not kept. The short names QUAL, RMC, CHAIN, SIG, TR and IG, and the paths under `measure/` for the
phase-2 qualification (`e049_phase2_qualification`), the removed columns
(`e049_phase2_removed_columns`), the chain (`e049_phase2_chain`), the identity gate
(`e049_phase2_identity_gate`), the tile reader (`e049_steps_tile_reader`), the tile signal
(`e049_steps_tile_signal`), the joints reading (`e049_steps_joints_read`), the reach reading
(`e049_steps_reach`, cited RCH) and the Canon joint test (`e046_s_ab`), name measurement records of
that branch that were not carried into main, by the owner's words of 2026-11-27: "it's either in
main, or it's out." The same holds for the truth resume's tools
`measure/e049_placement_control/inject_truth.py` and `check_truth.py`, and for the phase-2 code this
document cites (`lib/step_tiles.py`, `lib/step_solve.py`, `lib/page_schedule.py`,
`lib/page_schedule_reads.py`, `plugins/steps_tiles.py`, `plugins/steps_refine.py`,
`plugins/steps_slice.py`). The numbers quoted from them stand here, and in
`experiments/049-stage5-cmy8-dropped-lines.md` section 049.17, as what remains. Of the records cited,
`measure/e049_steps_residue` (RES) and `measure/e049_placement_control` (its README, `inject.py` and
the two records of 2026-11-24) are in this tree; so are `measure/e049_lattice_arms`,
`measure/e049_steps_detector` and `measure/e049_blind_steps`, which this document does not cite.

*The status of 2026-11-26, as written:* BUILT, fifth draft of 2026-11-24, amended 2026-11-25 by the build's refutations (sections 2, 4 and 7); P3 ran on 2026-11-25 (`measure/e049_phase2_qualification`): on page 7 the schedule put two of the detector's five misplaced columns and one misplaced row at the lab's cells, removed two of them and two true lines, kept the two invented rows unjudged, left the five lines' certified tiles where they were, and its installs' done-cell rebuilds held the engine for an estimated 16 to 27 % of the wall (rebuilds replayed on another machine). The review of 2026-11-25 (`STEP-TERMS-REVIEW-2026-11-25.md`) traces the faults of both phases to their decisions and proposes phase 2's three rows off by default until the evidence model is replaced; the owner's decision is pending. The owner's verdict of 2026-11-26, after the chain: "we'll have to fix D stage 1+2 first, and will then do recovery on the CMY and K sheets that also have defects, once we can prove our work is good. right now, it is not"; D's two stages are fixed first, the defective CMY and K sheets wait for that proof, and no second capture and no multi-sheet recovery come before it ("i do not plan to mix in the 1200 dpi sheet or do multi sheet recovery"). The truth resume (the lab's list injected as a capture-wide profile, every placement dropped) and the chain of decodes and analyzer passes on page 7 of 2026-11-25/26 are recorded in `measure/e049_phase2_chain` (section 7, "What the tail showed"). Phase 2 is the print sawtooth only, D, as the owner
ruled on 2026-11-24; the scanner's joints, S, are deferred (section 9). Citations are to main at
`b3228146`. The build started on the owner's go of 2026-11-24; the foundation and the library stand on the branch
(section 7).

Short names: PLAN = `STEP-TERMS-PLAN.md`; RES = `measure/e049_steps_residue/README.md`; SIG =
`measure/e049_steps_tile_signal/README.md`; RCH = `measure/e049_steps_reach/README.md`. Paths without
a prefix are under `src/holo/receiver/`. "(inf.)" marks reasoning of this draft, not a measurement.
Words used throughout: a *line* is a dropped (or repeated) dot line of the print; a *slice* is the
lines a placement's pose carries, in the window's own cells; the *profile* is phase 1's fact, the
lines of a capture in scan px; the *schedule* is phase 2's fact, the lines of a page in page cells;
*the lab* is the generator's own list of where it thinned the print, the ground truth of the stepped
test pages; cN is the format with N dots per cell; a line's *support* is the certified tiles that
cross it and show it; the *null rate* is the share of columns with no line on which the reader
calls one; the *stood set* is `Placement.stood_affines`, the affines a window's refits have already
tried; the *identity gate* compares 36 recorded decodes on their certificates and attempt outcomes
(`tests/_h3_decode_diff`).

## 1. What phase 2 does

Phase 1 reads the lines from the raw pixels before any window exists. The steps row measures each
survey region, writes the profile, the profile mints the windows, and every placement is fitted with
its slice, which the pose carries into every reader through one door, `pose_for`
(`lib/page_map.py:402-455`). Phase 1 cannot know where it is wrong. On page 7 the detector put five
column lines a cell off, and the tiles those lines run through certify at a quarter of the rate of
the rest of the page (RES:109-127, 184-186).

Phase 2 reads the tiles that did certify. A certificate gives the plane's printed cells exactly, so a
certified tile-plane is ground truth for the lines inside it. Where the profile's line is a cell off,
the known cells under the slice sit a quarter cell off on the two cells at the line and the thinned
column holds a quarter less ink. Where the profile has no line and the print has one, the known cells
step by a full dot. Both signatures were measured on page 7's record (section 2).

The truth of D lives in cell space: which lines of the print are thinned, per page, the same for
every capture of that page. Phase 2 publishes that truth as the schedule and maps it onto each
capture's scan as a revision of the profile, so that every reader, placed or not, acts on the
corrected lines and no false fact is retained (the owner, 2026-11-24: "defects in cell and tile space
ARE the ground truth, and they need to be mapped onto the scan, not the other way round").

The work is four rows, each one concept, each a worker like any other:

1. `steps`, phase 1's row, unchanged: the detector's first estimate.
2. `steps.tiles`, born by a certificate: reads the certified tile-plane where it certifies and writes
   its suspects.
3. `steps.refine`, the page's solve: judges the suspects of all the page's tiles, publishes the
   schedule and the profile's revision for each capture of the page.
4. `steps.slice`, born by a placement: when the truth under a placed window differs from its slice,
   installs the exact slice; the refine rows then refit the pose under it, as they refit today.

An unplaced window needs no row: the profile's revision re-arms its payload through the router that
exists today. The tile readers, the done gate, the mint and the plane field are untouched; the refine
rows change by one stamp on their outcome, one refusal in its fold and a new leading term in the
placement ordinal (section 5). Nothing blocks the mint and nothing waits.

## 2. The evidence a certified tile gives

A certificate carries the tile's user bits (`data.py:467-472`), from which the plane's printed cells
are re-derived, one plane per certificate on cmy8 and both streams on cmy (`plugins/field_tiers.py:250-285`;
`plugins/color_sites.py:121-174`; `plugins/refine.py:128-138` for K); on page 7's record the
projection agreed with the print on every known cell (SIG:38-40). Two signatures were measured on
that record (SIG):

- **The mass.** The thinned column's inked cells hold 0.75 to 0.82 of the neighbouring columns' ink
  against about 1.0 where no line is, and the dip sits at the lab's column whatever the slice says
  (SIG:91-120, 184-192).
- **The step.** With the slice carrying the line a cell off, the known cells sit a quarter cell off
  on the two cells at the line, with the sign of the error; with nothing modelling the line they step
  by a full dot (SIG:129-141, 172). The step called at a quarter cell or more found every C line case
  and 95 to 100 % of Y's, with 2 % false calls on columns with no line (SIG:150-180).

Those are c2's numbers, and the page measured was c2. The step is one dot over k dots per cell, so the
thresholds are per k and are fixed on the k = 3 fixtures before any claim beyond c2. A repeated line
mirrors both signatures, a fattened cell with more ink and a step the other way, and is read the same
way. c1 is outside both phases: a dropped line there removes a whole cell, the lattice phase does not
step, the detector refuses it, and no certified tile can straddle such a line.

How a tile-plane is read. Under a placement covering the tile, each known cell is sampled through the
pose with its slices: its intensity-weighted centre against the pose's prediction, and its ink in the
cell's box. Reduced per column and per row, with the cells three or more away registering the plane
locally, the mean offset along each axis shows a missing line as a step and a misindexed one as a
two-cell dipole, and the mean ink shows the thinned column. A step and a dip finder over the two
profiles, every column and every row of the tile, give the tile-plane's suspects. No plane field
enters: a field is a ramp across a three-cell signature and the local registration absorbs it (the
owner, 2026-11-24). One procedure serves every plane and family. The cost is one sampling pass over a
few thousand cells, tens of milliseconds a plane (inf.). The 2 % false rate was measured for a test at
a known index; the rate of a finder over every column is measured at B1.

The pilots' estimator was weighed in the plan and is not built: it accepts a schedule with most of its
lines a cell off (PLAN:886-892). A vote of the overlapping placements on a line's index (inf.) cannot
move a line every holder has wrong, which is page 7's case (RES:176-180).

**As built, 2026-11-25 (B1 and its refutation).** The pass reads native pixels through the placement's
pose at native scale, since a level at two px a cell cannot show a quarter cell. SIG's registration pass
comes first: the median along and across shift of the isolated cells moves every predicted centre before
the read. An inked cell is isolated when its along-neighbours are not this plane's ink, paper or another
toner alike, so cmy's cross-talk planes read (Y's isolated cells went from one to nine an index); its
mass is read beside true paper only. The position is an intensity centroid recentred to its fixed point,
in place of SIG's matched filter, whose null scatter is to be measured beside it on page 7 at P3. An
axis-wide linear trend is taken off jointly with the steps, since a pose fitted under a slice that misses
lines absorbs their trend. SIG's step fit runs over five indices either side; a call stands at half a dot
(1/(2k) cell, SIG's quarter cell at k = 2), located by the mass within two cells, where the mass shows
half a dot's ink, a dip read in a normal cell's box and a bump in a fattened cell's, or where no mass was
read. The mass ratio in the fact is the whole cell's ink in SIG's isolated-cell box: about 0.5 on a
thinned line (page 7's 0.38 to 0.46) and about 1.4 on a fattened one. The suspect's step is what the
slice's entry at the index leaves, the slice's own staircase added back, so a held line reads about 0, a
missed or misindexed line -1 dot at the true index, a repeated one +1, and the line's signed dots are the
held sign times the held dots less the step in dots. Each read reports, per axis, the longest contiguous run of the tile's
indices the step fit stood on, empty where it stood on none, so an edge read or an unread plane is no
evidence where it did not look; a held line stands at its held cell only where that cell's mass passes the
gate, else the call stays at the step fit's own peak (the two rulings of the row's third round, after a
verifier found cmy Y, whose mass is rarely read, confirming a misindexed slice). In the third round the
centroid's window narrows to half a cell beside another toner's cell, which cut cmy Y's clean false calls
from 51 to 11 of 2,048 at Y-like scatter (M from 17 to 4) at the price of reading Y's full-dot step at
0.65 of a dot; the registration runs twice and reaches 0.9 cell on both axes; a judged run must hold at
least eleven indices; a job costs 34 ms on K and 39 ms on a cmy8 Y plane; the record's section 11 holds
the per-plane rates and section 12 the tolerances the tests cite. Still the generator's numbers: on cmy
Y with every line held a cell off, 35 of 40 misindexed lines stand at the print's index and 5 at the
held cell, where M's ink beside them halves the quarter-cell signature and no mass is read. Lines closer than seven cells are not resolved. The finder's counts are
the generator's, not a print's, in `measure/e049_steps_tile_reader`: false calls over sixteen clean planes
0 and 1 of 2,048 at C-like scatter for k = 2 and 3, 15 and 10 at Y-like; detection 127 to 148 of 160 at
k = 2; the k = 3 thresholds follow the dot model until the fixtures at B4 and page 7 at P3.

## 3. The facts

| fact | key | holds | written by | durable |
|---|---|---|---|---|
| `CaptureSteps`, the profile | capture | per survey region the lines as polylines in scan px, the joints; `revision` | `steps` at revision 0; revised by `steps.refine` | yes; it mints the windows |
| `TileSteps`, the suspects | the tile-plane under one placed window `(page, ty, tx, plane, capture, window)` | the suspects read under that window, each with its page index, the step's size and direction in px, the mass ratio, the known cells behind it, and what the window's slice held at the index when read; empty where none was found | `steps.tiles` | no: re-derived at resume from the replayed certificates and placements; the fold keeps the page's suspects and their count in a store cell |
| `PrintSteps`, the schedule | capture-page | per axis the thinned cells of the page in page cells, with dots, sign, support and an unjudged flag, the sign 0 where an unjudged line's profile sign is unread; `revision`, 1 for the first schedule; the captures pooled | `steps.refine` | yes, beside `PlaneField` |
| `StepsSolved`, the solve's bookmark | page | the count of suspect facts, each capture's count of placed windows on the page, the profile revisions the last solve read, and per capture the last projection's basis, the windows that took part with their planned cells and their reads, so the next projection re-reads only the windows whose placement geometry or neighbourhood of lines changed (the library keys each read on its native affine, turn, origin, region and a digest of the lines and joints within a cell of its box; the slice is not in the key, since a read does not depend on it); empty after a resume | `steps.refine`, at every solve | no; terminal, the solve's own bookmark that wakes nobody |
| `Placement.steps_revision` | a field of the placement | the schedule revision the slice was taken from; 0 where the slice is the profile's, as `place` writes it | `place` writes 0, `steps.slice` the schedule's revision; the refine rows carry it unchanged | with the placement |

**The schedule is the truth; the profile is its projection.** The solve keeps each capture's profile
equal to the projection of the standing, published schedule onto the capture's scan, computed in its
job, and writes a revision whenever the two differ. A line's end edge, the boundary after the thinned
cell, lies at the cell's index plus or minus a half by the axis direction under the pose's turn, the
convention of the assignment (`lib/page_terms.py:470-477`). A line is projected point by point across
its region: each sample point goes through the finest-level placed window whose planned cells hold the
line's cell on the stepped axis and the point on the cross axis, the tie broken by the most planned
cells and then the lowest window id, by `to_pixels` under `pose_for` of that placement with its slice
replaced by the schedule's slice for that window (the slice helper's output, section 4) so that the
edge carries the schedule's own step, in the page frame and with the placement's level scale given,
since its joints are in level px (`lib/page_map.py:442-450, 558-590`); the points no placed window
covers keep the detector's polyline, and a region with no placed window keeps the detector's lines.
The page axis lands on the profile's rows or cols axis by the pose's quarter turn. A projected line
carries its survey region's index, the schedule's dots and sign, the kind of the line it replaces or
"line" where it is new, and NaN in the columns no reader uses; its points are stored as they come,
native px by centre, with no edge conversion; an axis the detector could not read becomes measured
with the schedule's lines, and the fact's own measured flag and reason follow, since certified tiles
outrank the detector's refusal; the joints' arrays are copied as they stand. A line is re-projected
when its schedule entry changed, when the set of placed windows covering its span grew, or when its
cell under any covering window differs from the schedule's, which is how a confirmed line with a
marginal px edge gets the exact edge; otherwise it is copied as a whole record in its standing order,
byte for byte, so the router of section 5 sees only the lines that changed, and a later refit moving
a covering window's affine does not re-project, the cold fits tolerating a fraction of a cell. Adding
or removing a line changes the region's dot density, which every window's lattice prior reads; the
router routes only the windows whose line selection moved, and a dormant window elsewhere in the
region keeps the old prior until its next wake. The projection is pinned to round-trip through
`steps_in_window` with margin. The detector's lines are the first estimate of this projection.

**The matching, the hypotheses and the basis** (the build's findings, 2026-11-25). The schedule's lines are
matched to the profile's records by each covering window's read of the profile, widened by one cell on
each side for the matching alone, so that a line read a cell past a window's planned edge is the line
it replaces; a region line no placed window reads is matched through the nearest covering window's pose;
a schedule line within a cell of a record takes it, nearest first; a record no schedule line takes is
removed only where every schedule line within a cell of it is covered and taken by another record, and
stands where such a line is uncovered. A window is read under the unread-sign hypothesis whose read
agrees best with the schedule's own slice for the window, the placement's slice breaking a tie, so a
window placed under the gain hypothesis is read under it; a window whose read the mapping refuses under
both (`lib/page_terms.TermsRefused`) takes no part and is reported on the basis, as is a region with
placed windows on two pages, whose lines stand. A window whose planned cells widened by one hold the
line's cell and which reads it counts as covering for the line's runs, after the windows whose planned
cells hold it. The third re-projection rule counts the windows that project some point of the line; a
non-covering window reading it elsewhere is its own refit's matter. A standing profile holding a
capture-wide line (region -1) is refused, since production writes region lines only. The projection
returns the profile with the basis it was computed on, the windows that took part with their planned
cells and their reads; the solve keeps both on its bookmark and hands them back, so a wake re-reads only
the windows whose geometry or neighbourhood of lines changed, each read keyed on its content (a cold
projection reads every placed window of the page: 2.9 s on a synthetic page of two thousand windows with
unread and short lines, 0.7 s with the reads handed back, measured), and passes no basis after a refused
or stale write and after a resume. The two functions live in `lib/page_schedule.py`, split
from `lib/page_steps.py` at its line cap, with `planned_page_cells` the one door to a window's planned
cells for the routing and the eligibility alike. An unjudged line whose profile sign is unread keeps
the sign 0 in the schedule, since no evidence judged it; the slice helper resolves it per placement
as the place pass resolves an unread sign, to the sign the placement's own slice holds at that cell
where it holds the line, else to the loss, so no slice holds a 0 and a window placed under the gain
keeps it; the projection re-projects such a line's position and keeps its record's own dots and sign,
never inventing one (ruled 2026-11-25 after the slice row's refutation). The per-window reads live in
`lib/page_schedule_reads.py`, split from `lib/page_schedule.py` at its line cap.

**The profile's revisions.** `CaptureSteps` gains `revision`, defaulted to 0 so that every snapshot
written before it reads back (`snapshot.py:198-219`, each class built from the wire's fields by
name). A writer declares the revision it derived from plus one. The fold (`store_folds_steps.py:575-629`)
takes the next revision, replaces the standing profile, emits `(KEY_CAPTURE_STEPS, capture)` and routes
(section 5), unless it is equal in content to the standing one, which it refuses with no key and no
change as it refuses an identical re-fold today (`profiles_equal`); it keeps today's rule at revision
0, two workers on one job agreeing to the bit; from revision 1 on, a write at the standing revision or
below is refused as stale, no key and no change, and its writer derives again; a write two or more
above it raises, whatever its content. Every accepted fold emits the capture's key, the first
included. The first profile to fold mints the
windows whatever its revision, since the store holds one profile per capture and the snapshot carries
the latest (`store_folds_steps.py:611-616, 626-629`). `CaptureSteps` leaves `TERMINAL_FACTS`
(`descriptor.py:84-99`); the test that pins it changes (`tests/test_h3_lifecycle.py:463-491`), as does the
one that holds a second profile of one capture to be an integrity error
(`tests/test_h3_steps_facts.py:170-189`), and so does the premise "written once" in `steps_payload`'s
comment (`plugins/place_sched.py:267-275`).

## 4. The rows

| row | subject | born by | reads | eligible | retires | writes |
|---|---|---|---|---|---|---|
| `steps.tiles` | the tile-plane under one placed window `(page, ty, tx, plane, capture, window)` | `Certificate`, for the planes it makes known under every placed window covering the tile; `Placement`, for the certified planes the placement covers | nothing | its fact is not written yet | it goes quiet after its one write, as `steps` does | `TileSteps`, emitting `(KEY_TILE_STEPS, page)` |
| `steps.refine` | the page | `TileSteps` | `(KEY_TILE_STEPS, page)`; `(KEY_CAPTURE_STEPS, capture)` and `(KEY_LANE_POSES, capture, level, page)` for every capture of the run and every level of each, the page fixed | the page's count of suspect facts, a capture's count of placed windows on the page, or a capture's profile revision differs from the last `StepsSolved` | never; it goes quiet when its eligibility is false, as `fields` does | `StepsSolved` at every solve; `PrintSteps` per capture-page on a publication; `CaptureSteps` at the standing revision plus one where the projection differs; `ScheduleSolved`, the event, on a publication |
| `steps.slice` | the placed window | `Placement` | `(KEY_WINDOW_STEPS, wid)`, declared by `place` and published by the two routings, and `(KEY_POSE_AFFINE, wid)`, so that an install refused because a refit landed meanwhile re-runs (`descriptor.py:58`; `plugins/place_sched.py:468`) | the schedule's cells inside the window's planned cells differ from its slice | when the window's reach is fully certified, where the refine rows retire (`plugins/refine.py:727-756`; `plugins/color_refine.py:524-553`) | `SliceInstalled`, whose fold writes the placement |

The prices, as ruled on the integration's measurement (2026-11-25 evening): `steps.tiles` and
`steps.refine` flat at the refine tier's price, 200, so the payload tier drains first and a page that
closes from phase 1 alone reads no tile and publishes no schedule, while a page whose tiles fail to
certify reaches the reads once the payload tier is empty, which is where phase 2 earns its keep; at the
payload tier's price the reads cost 3.4 cpu-s of a K page's 15 at one worker and up to 9.7 cpu-s on a
colour page that closes (measured on the gate's records), and the solve, one price below the reads, woke
once per tile fact. `steps.slice` flat and low, 15, one mapping call: it needs a schedule. The explicit
empty fact therefore comes only on a decode that runs past the payload tier (a page that does not close,
or `--complete`).

**`steps.tiles`.** The engine re-births no retired row and pushes no live one on a birth
(`engine.py:528-565`), and a row with no reads fires once, so each row is one read and its subject
says what it reads: a tile-plane under one placed window. A certificate births the rows for the
planes it makes known, one per placed window covering the tile, found through the page's lanes, the
lane's windows and each window's reach (`store.py:307-338`); a placement births the rows for the
certified planes its reach covers, so a window placed after the certificate reads too, and a second
birth of a standing subject is a no-op. A tile is decoded from components pooled over captures and
windows and no single placement certified it (`plugins/tiles.py:371-372, 385-398`), which is why
every covering window reads, two to eighteen a tile on page 7, six the median (RCH:62-84). On K the
plane is the one; on cmy8 the stream's own; on cmy the planes are known only once both streams are
certified (`plugins/field_tiers.py:258-263`), on either path, so the second stream's certificate births
them. Each row writes its fact, empty where it found nothing; the fold keeps the page's suspects and
their count. As built: the row is eligible while the store holds no fact for its subject and retires
once it does, so a resume re-fires nothing; a prepare that finds the window gone from the page or the
tile uses the subject up; colour planes are born only under a capture with three channels; a job costs
27 to 34 ms on the planted blocks.

**`steps.refine`.** It reads the page's suspects and, per capture, the profile's lines in page cells
through the placements' assignments. First it derives which captures of the page agree (the owner,
2026-11-21; PLAN:899-906): captures whose per-cell calls agree over the page's cells pool, captures
that disagree are different prints and get their own schedule, as page 1's two prints must. Then, per
cell index and axis, it counts the certified tiles that cross the index and the ones that show the
signature. A step with the mass locating the column is a line at that index, its sign from the
step's direction; a profile line whose mass sits a cell away moves there; a profile line with neither
signature on tiles that certify across it is removed; a step where the profile has nothing is added.
Every call, a confirmation, a move, a removal or an addition, stands on at least three distinct
tiles, the planes of one tile counting once, and on a share of the crossing tiles above the null rate
by a margin fixed on the fixtures at B2, where its false-line rate is measured; the three-tile count
alone does not bound it, since a page column crosses some fifty tiles. A profile line that fewer than
three certified tiles cross is unjudged and kept as the profile has it. The schedule is published
when the set of judged lines or a judged line's index changes, and only with grown support
(PLAN:893-897), so the sequence ends; its first publication, which confirms lines at the profile's
index, refits every placement whose assignment is a cell off (12 % of the column entries in placed
windows on page 7, RES:257-259); a page whose judged lines are none gets one explicit empty fact.
`PrintSteps` carries its own `revision` per capture-page. At every solve the row writes `StepsSolved`,
its bookmark: the count of suspect facts, each capture's count of placed windows on the page and the
profile revisions it read, which its eligibility compares, and the last projection's basis and reads,
which the next projection takes (section 3), cheap store stamps and no geometry on the
engine thread, so a solve that publishes nothing still goes quiet; its own profile write wakes it once
more through the capture's key, a no-op solve; after a resume the count climbs back from zero and the
support rule keeps a solve on partial evidence from publishing. In its job it computes the projection
of the standing, published schedule (section 3) and revises a capture's profile whenever that differs
from the standing profile, never from an unpublished judgement, so a write refused as stale is made
good when the capture's key re-arms the row, and a region's first or further placement, counted in
the stamp, brings its lines under the projection. A capture whose scraps span two pages has two page
solves writing its profile; they touch disjoint regions and the counter arbitrates. Each solve runs
over the page's suspects, milliseconds (inf.), once per wake.

**As built, 2026-11-25 (B2 and its refutation).** The profile's lines are read in page cells under the
hypothesis the projection chose for each window. A read calls a line where the step calls, at least a
quarter cell in dots by k, and the mass, where read, shows at least half a dot's ink in the same
direction, the step alone where the mass is unread; the mass alone is no call (SIG measured it a poor
one). A tile counts as crossing only the indices inside its reads' judged ranges, and shows a line on a
strict majority of its reads, planes, windows and captures counted as reads, so a two-read tile's null
rate is a read's and not twice it. A call stands on at least three distinct tiles and a share of at least
0.52, the 2 % null rate plus a margin of 0.50, whose false-line rate measured 1.7e-5 per judged cell on
synthetic null pages with one to three reads a tile; a cell is clear with three crossing tiles showing
nothing and a share under 0.25; unjudged covers open evidence too, three or more tiles crossing but
neither line nor clear, or a neighbour not quiet. A line moves a cell only where the target cell holds no
profile entry of its own or the line's own cell is clear. Captures pool on positive agreement alone,
judged lines in common on some band and few disagreements, in connected components; a pair splits where
at least three lines disagree and more than half of the lines either calls; a capture with no evidence is
judged alone and publishes nothing, so no schedule carries another print's support. The first
publication waits for one judged cell; later ones need grown support per change, the tiles behind a
change outnumbering the standing support of the line it displaces; a removed cell bars its re-addition
until the bar is beaten, and a dots or sign change in place needs three more tiles than the standing
support; a profile line no schedule line explains is published unjudged, else the projection would remove
a newly read region's lines without judgement. The explicit empty fact is a schedule with no judged line,
which may carry unjudged ones; a page that never gets a band of three read tiles gets no schedule fact.
The thresholds are c2's, re-measured at k = 3 on the fixtures at B4. The projection runs only when it
can change something, the schedule or the profile revision moved, the covering set grew, or a newly placed
window reads a line no schedule line takes, and every new window is read before the judgement so its
lines reach the publication; the bookmark carries per capture the basis, the reads and the removal bars,
and the windows the projection left out ride on the event and the revised profile's StepsMeasured.
Measured on a synthetic page of two thousand placed windows: a wake on suspects alone 0.05 s, one new
placement 0.5 s, the wake after the row's own profile revision 0.7 s, the first publication 2.1 s.

**`steps.slice`.** The slice follows the truth without a gate, and the row fits no pose: the receiver
has its pose fitters, the refine rows, and this row hands the window to them (the owner, 2026-11-24:
a dedicated row that does "not compete the refinement rows, and should not replicate the code the
refinement / placement rows hold"). It is born by every adopted placement, so a window placed after
the schedule stood is judged at birth. Its eligibility compares, in page cells and exactly, the
schedule's lines inside the window's planned cells with the slice the placement carries, the set a
slice can hold (`lib/page_terms.py:521-525`; the planned cells from the window's extent,
`lib/page_map.py:458-470`). When they differ, its job builds the new slice through one helper of the
mapping, the inverse of `_steps_in_frame` (`lib/page_map.py:473-499`), pinned to round-trip it, and
writes `SliceInstalled`: the window, the pose generation it read, the new slice and the schedule's
revision. The fold (section 5) writes the placement with the new slice, the standing affine and
pitch, the schedule's revision, the basis emptied and the stood set reset to the standing affine
alone. The row reads no certificate key, so a reach that fills while it sleeps retires it at its
next wake, which fires nothing meanwhile. The emptied basis is what hands the window on: the refine rows are eligible when the certified
reach outgrows the basis (`plugins/refine.py:595-600`; `plugins/color_refine.py:410-421`), so a window
with any certificate in reach refits under the new slice at its next wake, with its own numerics and
gates, through `pose_for` as every refit does; the slice change fires `affine_changed`, which wakes
them on the pose key they read. A window with no certificate in reach keeps the affine the place
pass fitted under the old slice until a certificate lets a refine row refit it; for D that affine is
nearly right, since a misindexed line misplaces two cells by a quarter cell and a least-squares fit
over a window's sites barely bends to a local error of that size (inf.; the one-off assignments of
RES:257-259 are placements that read with a line a cell off), and the tile readers re-read under the
installed slice meanwhile. The one window a revision does not reach is the one whose reach is fully
certified, which has nothing to gain (the owner, 2026-11-23).

**The refine rows, one change.** `refine` and `refine.color` keep their reads, their eligibility and
their gates. Their outcome gains the pose generation it was fitted on, read into the job closure at
prepare from `store.pose_generation` (`store.py:325`), and their fold refuses an outcome fitted on a
pose that is no longer standing (section 5). Their retire clauses rest on "after placement THIS ROW is
the only writer of this window's pose" (`plugins/refine.py:736-742`); `steps.slice` fits no pose and
retires on the same reach as the row whose bound it keeps, `evidence_reach` on K and `window_reach` on
colour, and its fold drops an outcome whose window's reach is fully certified when it lands, so the
bound holds. Their docstrings say so.

**The unplaced window.** Its payload reads the profile's lines near its box at every prepare
(`steps_payload`, `plugins/place_sched.py:278-292`). The profile's revision reaches it through the
router that exists for this, `steps_moved_windows`, which the profile's fold calls at every accepted revision (`store_folds_steps.py:836-906`):
it compares what each window's payload holds of the standing and the revised profile, byte for byte,
over the box the payload is cut over, and emits `(KEY_WINDOW_STEPS, wid)` for the windows whose
selection moved, which lifts their dormancy (`plugins/place_sched.py:168-172`); their next rung reads
the corrected lines, and a window placed later takes them in its first fit. A window whose ladder is
spent is retired and is not reached (`plugins/place_sched.py:488-517`; `engine.py:584`): on page 7 the
unplaced windows on the five lines were all live until about eighty minutes in, long after the first
schedule would have stood (RCH:85-108), and the fresh ladder that would reach a spent one is deferred
with S (section 9).

## 5. Where it hooks in

**The routing.** A profile revision routes through `steps_moved_windows` to every window of the
capture whose payload selection moved. A schedule revision routes `(KEY_WINDOW_STEPS, wid)` to every
placed window whose planned cells, widened by the two cells the assignment reads (`ASSIGN_REACH_CELLS`,
`lib/page_terms.py:97, 498-499`), hold the old or the new cell of a line that moved, was added or was
removed, a line's size or sign changing in place included, since a slice holds the triple (cell, dots,
sign) and nothing else; the widening is the routing's, the eligibility's test is the planned cells
alone. A capture-page's first schedule, with no standing schedule to differ from, routes every placed
window whose standing slice, the profile's, differs from the schedule's slice for its planned cells, the
eligibility's own test run once. Both run in the fold of the solve's facts.

**The adoption.** `SliceInstalled` has its own fold, listed with the refine outcome's in
`FOLD_DELEGATIONS` (`tests/test_h3_store_wakes.py:119-127`). It refuses an outcome whose pose generation
is not the standing one, a refine refit having landed meanwhile, and the row, still eligible, runs
again on the new pose; and it refuses one whose window's reach is fully certified, `evidence_reach` on
K and `window_reach` on colour; it refuses, with no change and no key, an install whose slice equals
the standing one or whose schedule revision is not above the placement's, and raises when no schedule
stands for the window's capture-page or the revision lies outside 1 up to the schedule's: schedule
revisions start at 1, a writer deriving from no schedule, 0, plus one, and the fold of `PrintSteps`
raises below 1. Otherwise it builds the placement from the standing one: the new
slice, the schedule's revision, the basis emptied, the stood set reset to the standing affine alone,
since the affines stood under the old slice are new under the new one, everything else kept. It hands
that placement to the placement fold, which runs the bookkeeping every placement needs, the evidence
advance, the pose generation, the page cells and the reach, the keys (`store_folds.py:482-539`), and
runs the births on it as the refine fold does (`store_folds.py:746-748`), so that the rows born by a
placement see the change. The placement fold's gate is the ordinal, `placement_ordinal`
(`data.py:219-226`), which becomes `(steps_revision, route, field_revision, certificates, -quality)`:
the installed placement passes it on the first term, since the row writes only where the slice is
behind the schedule, and the refine row's refit at the same revision outranks it on its certificates,
the emptied basis having none. A place-route placement, at revision 0, never outranks an installed
one. The refine rows' fold refuses an outcome on the same generation test; the two tests together
cover both orders of the one race, a refine job in flight when the slice lands, which the refine fold
refuses and the row then re-runs on its emptied basis, and an install in flight when a refine lands,
which the slice fold refuses and the row re-runs. The installed placement differs in its slice, so
`affine_changed` fires (`store_folds.py:489-501`), the pose generation moves, the tile readers re-read
the uncertified tiles, and the ring neighbours wake on `KEY_POSE_AFFINE`, which every window declares
at birth (`plugins/place_sched.py:461-481`). The pin that a refine revision keeps the slices
(`tests/test_h3_page_map_terms.py:267`) stays; a new pin covers the install.

**The chain.** The chain reads the revised profile; no change.

**The rest.** The done gate reads each placement's own slices (`store.py:612-625`; `plugins/tiles.py:679-728`)
and moves only through the placement folds. The mint stays on the first profile to fold. The snapshot
family gains `PrintSteps` after `Placement` and `Certificate` in `collect()` (`snapshot.py:86-173`);
`TileSteps` and `StepsSolved` are not durable, as `FieldObservations` is not (`snapshot.py:98-112`); `StepsSolved` joins `TERMINAL_FACTS` with its reason (`descriptor.py:84-99`), and the page's suspects cell joins `STORE_CELLS`. The diag: `ScheduleSolved`, one per
capture-page publication with its capture, joins the event union and the panes' table, and the page pane draws the schedule's lines, moved and
added and removed in their own marks, with the status block counting the revisions; the solve emits a
`StepsMeasured` for each revised profile with the lines from the fact and the gate's fields empty,
which pane A redraws from (`diag/model.py:266-267`), so the two can be compared by eye. The pinned sets
each move once: `KEY_KINDS_GOLDEN` (`tests/test_h3_descriptor.py:73`), `EVENT_UNION_GOLDEN` and the
record goldens (`tests/test_h3_descriptor.py:123-272`), `DURABLE` and `LEFT_BEHIND`
(`tests/test_h3_snapshot.py:35-61`), `BUILD` and `STORE_CELLS` (`tests/_h3_facts.py:400, 42`),
`FOLD_WRITE_MAP` (`tests/test_h3_store_wakes.py:66`), `FOLD_DISPATCH_GOLDEN` and `ESCALATING_GOLDEN`
(`tests/test_h3_schedule.py:76, 68`), SCHEDULE.md's generated block (`tests/test_h3_schedule.py:318`),
and `METER_SITES` for the new modules (`tests/test_h3_hygiene.py:95`). `data.py`, `store_folds.py`,
`engine.py`, `lib/page_map.py` and `plugins/pose.py` are within sixty lines of the thousand-line cap
(`tests/test_h3_hygiene.py:142`); new code goes to the steps modules.

## 6. Worth, cost, and what must not change

| item | measured | where |
|---|---|---|
| the worth on page 7: the five column lines a cell off | about 295 tile-planes, 13 % of the page's uncertified | RES:109-127, 184-186 |
| the one-off assignments the first schedule refits once | 12 % of the column entries in placed windows | RES:257-259 |
| a refit | 0.33 cpu-s median over 12,693 refits | RCH:144 |
| the tile pass | tens of milliseconds a plane, once per certified plane and covering window, two to eighteen a tile on page 7 (inf.; RCH:62-84) | section 2 |
| the solve | the judgement milliseconds over the page's suspects; the projection seconds over two thousand windows read cold, tens of milliseconds a wake with the reads carried on the bookmark (inf.); measured at B2 | sections 3 and 4 |

What must not change: a revision that moves no line refits and re-arms nothing, and an identical one
wakes nothing. On a page with no line the certificates and the attempt outcomes are today's, which
the identity gate's 36 recorded decodes compare (`tests/_h3_decode_diff`), while the record grows the
tile rows' jobs and the solve's explicit empty fact; whether the attempt order at one worker moves
under the added jobs is the integration's to show, not assumed. The stepped fixtures decode to their
clean twins' certificates or better.

## 7. The build

Held until the owner's go. Lanes as PLAN section 10 names them: fast at every commit, the slow lane
and the identity gate once when the rows stand, decodes from an exported tree capped at forty minutes
with `--diag 8023`, measured under `measure/` with a README. The three rows build in parallel
worktrees on the foundation's commit.

| step | what | proves | lane |
|---|---|---|---|
| B0, the foundation | the facts: `CaptureSteps.revision`, `PrintSteps`, `TileSteps`, `StepsSolved`, `SliceInstalled`, `Placement.steps_revision`, the pose generation on both outcomes; the keys `KEY_TILE_STEPS` and `KEY_CAPTURE_STEPS`, `CaptureSteps` out of `TERMINAL_FACTS`; the fold's revision rule, the two routings, the slice outcome's fold and the refine fold's generation test; the ordinal; the page's suspects cell; the slice helper and the projection function in `lib/page_schedule.py`, built in a parallel commit and split from `lib/page_steps.py` at its line cap; `place` writing `steps_revision`; the three rows as stubs with their final descriptors and `eligible` False, registered in `engine.DESCRIPTORS`, SCHEDULE.md regenerated, every pinned set moved once; the events; the docstrings of the refine rows and `steps_payload`; API.md's and SCHEDULE.md's prose | unit: the revision rule, the routings, the ordinal walk, the helper round-tripping `_steps_in_frame`, the projection round-tripping through `pose_for`; lifecycle: a revision wakes exactly the routed windows, an identical one none, a stale write refused and its writer re-armed, an outcome on a replaced pose refused in both orders, an install on a fully certified reach dropped, a refine row refitting after an install on its emptied basis; snapshot: a round trip at a revision above 0 with `PrintSteps`, a pre-revision snapshot read back at 0; the identity gate's 38 records identical with the stubs, run on the foundation's commit | fast, slow, records |
| B1, `steps.tiles` | `lib/step_tiles.py`, the pass of section 2, and `plugins/steps_tiles.py` replacing its stub | unit on page 7's record's cases: the step about a dot, the mass 0.75 to 0.82, the false rate of the finder over every column; the k = 3 fixtures; lifecycle: one row per tile-plane and covering window, born by the certificate and by a later placement; the identity gate | fast, slow |
| B2, `steps.refine` | `lib/step_solve.py`, the agreement, the call rule with its margin, the publication rule, and `plugins/steps_refine.py` | unit: the call rule's false-line rate on the fixtures; the first solve's list; publish only on a move, an addition or a removal with grown support; the explicit empty fact; the stamps; a stale profile write re-derived; a region's first placement re-projecting | fast, slow |
| B3, `steps.slice` | `plugins/steps_slice.py`: the eligibility in cells, the outcome | unit: eligibility on a moved, an added and a removed line, none on an unchanged one; the slice installed with the affine kept and the basis emptied; a refine row refitting after it on a fixture with labels; the retirement at a fully certified reach | fast, slow |
| B4, the integration | the stubs replaced on one tree; the fixtures of PLAN section 8 decoded with a profile carrying a line a cell off, an invented one and a missing one: the schedule equals the fixture's list after the first solve, the profile's lines follow it, the placements refit; the clean fixtures and the lab-repaired scans publish nothing but the first solve's confirmed list or the empty fact; page 1's two prints kept apart, the 2400 and 1200 dpi captures of one page pooled; the diag's pane; `METER_SITES`; the fast lane, the slow lane once, the identity gate with the attempt order read | the lanes green; what the gate's records show of the added jobs | fast, slow, records |
| P3, the qualification | page 7 at 2400 dpi on the built tree, capped at forty minutes, against the first stepped decode's record, on the owner's go and discussed first | the schedule against the lab's lists; the two invented rows removed where certified tiles cross them; the five lines' tiles after the refit against their 25 %, 0 % and 36 % certified today; the refits counted and costed | decode |
| later | page 7 at 1200 dpi with the 2400 dpi capture in the run: the pooling on real material, the detector's weaker case | | decode |

Where it stands, 2026-11-25, late: B0's gate run (38 records, 0 differ, `measure/e049_phase2_identity_gate`);
B4 built (the page pane, the status rows, the report, the merge dropping a step event whose fact was refused,
the trace label; the fixtures; the tile row's price; the fixtures run past the close under `--complete`, the
solve's price with the reads, the capture-wide profile named by a `StepsUnsolved` event and a status row), and
one fault the deferred close exposed: a re-projected line was
not its own fixed point, its float32 run edges falling outside the float64 spans, so a window reading a line
a cell off drove an unbounded revision loop, 5,700 solves in 165 s; the library computes the spans in the
record's precision and the law is pinned. The identity gate on the integrated tree: the 38 base
records identical, five labels only in head, the integration's fixture decodes; the whole slow lane on the
exported tree 3,716 passed, its one failure the tracked-file sweep that needs a git index
(`measure/e049_phase2_identity_gate`).
What B4 showed on the stepped K fixtures with the lab's list injected as the steps row writes it (region
0, the detector's errors laid on it): a row read a cell late, an invented row and a missing column were
moved, removed and added in one publication, since past the close every tile is read before the first
solve, and the schedule is the list, the profile's worst END error 0.04 and 0.16 px against a bar of half a
dot; of 15 windows 4 were installed, 6 held the schedule's slice from the place pass's own fit and 5 kept
the profile's slice because their reach was fully certified before the reads, so the slice row left them
alone (the owner's rule: nothing to gain), which is the normal case on a page that certifies and undoes
the claim that the first publication refits every placement a cell off; 49 certificates against the
twin's 48, all the printed page's; a 1200 and a 2400
dpi band of one print pool into one schedule; two prints on one page stay apart; a lab-repaired profile
publishes nothing moved or removed; a capture-wide profile is left unsolved and said so; a clean page gets
the explicit empty schedule once past the close and nothing at all when it closes from phase 1; the
solve, priced with the reads, runs 15 times on a colour page past its close against 801 one price below. What B4
could not show: the first publication is not yet the list (it holds the lines of the windows placed by
then); lines the detector read as scanner joints are invisible to phase 2, since the pose models them (6
of 14 rows and 4 of 15 columns read as lines on the untilted fixture); K's refine row never fires on these
sims, so the installs are the whole refit; pooling and two prints show only where no single capture closes
the page, which will hold on page 7 too. The k = 3 thresholds, re-run on these fixtures: 489 tile reads,
40,014 judged read-cells, 1,210 suspects, 0 calls off a print line, the generator's counts.

What P3 showed, 2026-11-25 (`measure/e049_phase2_qualification`). The owner decoded the untouched 2400 dpi
page 7 on `633b3c28` with 18 workers, uncapped, switching rows off and on from the pane, and stopped it
open at 3 h 9 min with 3,781 certificates (run A: 3,398 at 2 h 16 min on 8). The schedule published 31
times; two publications changed lines. At the end, against the lab's list: rows 140 of 141 at their cell,
3295 removed at revision 3; columns 94 of 98 at their cell, 768 held a cell off at 767 (unjudged, support
0), 674, 697 and 815 absent. Of the detector's five columns a cell off, 1049 and 744 moved to their cells
(revisions 1 and 3), 673 and 696 were removed at revision 1 and their lab cells never published, 767 stayed
unjudged; row 3144 moved to 3145; 964, a scanner joint the detector wrote as a line, was removed, as the lab
has it; 815 and 3295, true lines at their cells, were removed (the rule that removes is a clear cell with quiet
neighbours; the reads are not kept); row 3074 was removed and came back at revision 3 with support 10. The two invented
rows, page rows 0 and 3328, stayed unjudged with support 0 at every revision: no tile crosses 3328, one past
the page's last row, and no crossing tile showed 0 (fewer than three read it clear, or a neighbour was not
quiet; which one, the run's files cannot say). The five lines' 208 tiles certified C 52, M 0, Y 70 at
the stop against run A's 53, 0 and 75; tile columns 10 to 12 certified Y alone, so the solve judged them on Y
only. The refit: 655 installs on 544 windows, 39 slice rows retired on a full reach, 434 installs followed by
a refit that wrote a pose. The installs stalled the engine: a slice-only install counts as an affine change
(`store_folds.py:489-499`), moves the region's pose stamp (510-518) and forces a rebuild of the done-cell
projection (`store.py:627-647`; its stamp also counts the certificates), about 3 s each on the record's machine, up to three an install; 205
installs merged in a row after the owner's `all_on`, and the installs took an estimated 16 to 27 % of the wall. The fix
proposed, a stamp that moves on an affine change only, is not built and waits for the owner's word; under
it the done gate would judge on the old slice's projection near a changed line until the region's next
certificate or affine change. Why 674, 697, 815 and 768 were not called was measured in `measure/e049_phase2_removed_columns`, a record that is not kept (its numbers in experiment 049, section 049.17.3): on the
Y-only tile columns 10 to 12, Y's dip at the true cell reads 0.80 to 0.83 against the finder's gate of
0.75, so 674 reads clear and 697, 815 and 768 open, and the removals of 696 and 815 stood on the first
publication's fewer reads.

What the tail showed, 2026-11-25/26 (`measure/e049_phase2_chain`, cited CHAIN with the section of its
`tables.md`). The owner ran the chain on machine 5 after P3: two receiver resumes under the detector's D with
phase 2 live, three receiver runs under the lab's list, and nine analyzer passes between them, every receiver
run on 18 workers (CHAIN 1, 2). The first resume (`run-p7-2400-resume.35955`, on P3 and the everything pass's
239 certificates) published once, revision 32, and removed row 2368, a lab line (CHAIN 3). The second
(`run-p7-2400-resume2.37210`, on the maximal pass's 974 more) published twice with no change, its unjudged
lines down to 28 rows and 7 columns (CHAIN 3). Through both resumes the four columns stood as P3 left them:
768 at 767, and 674, 697 and 815 absent (CHAIN 3). Meanwhile the strip's Y grew from 45 tiles at P3's end to
126 by the second resume, and its M from 0 to 46 (CHAIN 5). The maximal pass's 45 M certificates on the strip
all lie on tiles that held Y when the second resume started, 28 of them on tiles that held Y before the pass (CHAIN
10). Under the plane-blind majority an M
read on such a tile adds a read to a tile already counted, not a tile to the line's support, and a read
that shows against one that does not is a tie, which does not show (the review's fault 2.2(3),
`lib/step_solve.py:397`); the record does not read what the M reads called. The resumes re-read every
certified tile-plane, 30,911 and 38,550 `steps.tiles` jobs, since the reads are not durable (CHAIN 2, the
plugin table). The truth resume: `measure/e049_placement_control/inject_truth.py` wrote the lab's list as a
capture-wide profile on the export after the second maximal pass (5,040 certificates), and dropped the
detector's profile (revision 25), the schedule (revision 34) and 1,098 placements, keeping 1,430 windows and
every certificate (CHAIN README section 1, from the injection's manifest). The truth run
(`run-p7-2400-truth.38160`) placed every window anew: place wrote 944 poses and refine.color 608 (CHAIN 2,
the plugin table). It ran 1:51:08 and 30,397.4 cpu-s and added 84 certificates, C 27, M 37, Y 20, to 5,124
(CHAIN 1, 2). It solved no schedule: its `CaptureSteps` is the injected profile by digest (revision 26,
region -1, 141 rows, 98 columns, 11 joints), it holds no `PrintSteps`, and its journal no `ScheduleSolved`
(CHAIN 3). `steps.tiles` still ran, 31,954 jobs and 856 cpu-s, feeding nothing (CHAIN 2). The strip, C / M /
Y certified of 156 tiles a plane: 0 / 0 / 45 at P3's end, 4 / 46 / 127 at the injection, 9 / 58 / 140 after
the truth run, 116 / 124 / 148 after the maximal pass on it (max3), and 117 / 125 / 148 at the chain's end
(CHAIN 5). max3 certified 107 of 147 C, 66 of 98 M and 8 of 16 Y strip targets (CHAIN 4, the strip table).
The second and third truth runs added 2 and 0 certificates, committed no pose, and their reports list page 0
only, as the second resume's does; the analyzer refuses such a run (`analyzer/inputs.py:376-383`), and the
passes reached them through `union-base` (CHAIN 8). The analyzer's yields: the everything pass +239 in
1:10:38, the maximal pass +974 in 2:43:59 and max2 +10 in 0:52:07 under the detector's D; max3 +323 in
0:43:35 under the lab's; then max4 +2, the three scrapes of `analyzer/README.md` 2.11's rung 4 +5, 0 and +1,
and max5 0 (CHAIN 1, 2). Under the detector's D the chain reached 5,040 certificates; under the lab's it added
417, to 5,457 (CHAIN README section 1, inf.). Of the 5,457 the receiver minted 3,903 and the analyzer 1,554;
the residue is 159 keys, C 51, M 90, Y 18, 78 of them on the strip (CHAIN 7). The lab's list replaced D and
S at once, and the truth run placed every window anew; the record separates none of the three (inf.; CHAIN
README section 9). The owner's
reading (2026-11-26, verbatim): "i think we can already say that the ground-truth corrected S and D make the
unresolved strip go away, what remains is just punch holes, paper and print artefacts, and the fact that M at
the given rung is marginal." Beside it the record: the strip still holds 78 of the 159 residue keys and 8 of
the 15 tiles with no plane certified; the lab's three punch-hole tiles lack every plane; tile column 0 holds
35 residue keys; M holds 90 of the residue keys, 59 of them off the strip (CHAIN 7; CHAIN README section 6).

Risks: the tile pass's cost and the finder's false rate are inferred until B1; the projection's cost per
wake rests on the reads carried across wakes, measured at B2 on a synthetic page of two thousand windows; the call rule's
margin is set on fixtures, not on a decode, until P3; a window with no certificate in reach keeps an
affine fitted under the old slice until one arrives, a fraction of a dot at most for D (inf.),
measured at P3; a spent unplaced window is not reached; the identity gate's records grow jobs; the fixtures' own list class named `PrintSteps`
(`tests/_h3_sims_steps_lists.py:55`) meets `data.PrintSteps` in a test that imports both.

## 9. Deferred: S, and the rest

The scanner's joints come later, on this design's machinery: the revisable profile with its counter,
the routing of a profile revision, the refit row. What S needs beyond it is laid out in the fourth
draft of this document (commit `a8ad1cdf`) and not carried here: a joints row reading the axes the
detector's gate left unread, a capture-keyed solve for S in scan px, a fresh ladder for the windows no
refit reaches, and a per-region marker of what the detector read. The decode A/B of 2026-11-23 on
e046 measured S worth 43 % more certified tile-planes on the tiles the joints cross at the runs' clean
mark, 11 % at the close, and nothing on the page's total (`measure/e046_s_ab/README.md:149, 177, 241-243`). The bow of 15 to 17 px in the placements' residual
(RCH:216-254) is measured, its frame is not, and it is no row of this design.
