# SAWTOOTH-SPLIT-2026-11-26: the detector out of the receiver, the receiver back to its shape

This document is the brief the builders work from and the record of what was decided. BASE is
commit `8efe4c74`, the receiver before phase 1 of the step terms. "The detector" is what measures
the print's dropped or repeated dot lines (D) and the scanner's joints (S) from the pixels.

## 1. The owner's orders (2026-11-26, verbatim)

"right now i'm tempted to say we rip phase 1 out of the receiver completely. all that stays in is
the coordinate transform. instead we make a standalone preprocessor that measures out the input
tiff(s) captures, and for each one generates a jsonl with the D and S. these can optionally be
given to the receiver."

"ok, so i want to revert the receiver agressively and as much as possible to it's pre phase 1
shape. the D and S translations and consequent changes need to be critically reviewed as to
whether they are optimal, optional, or broken. the actual phase 1 work needs to go out into a
separate confetti.py subcommand like sawtooth or similar, taking their tests with them. capture
identity can be made by .json files carrying the capture hash. sawtooth can invoke the survey to
get regions etc. and can feedback pitch corrections through the json. the user will still give
--dpi or --force-dpi, and might be unaware as to what the real, decimated resolution is. an
additional mode for sawtooth is to be run a second time, with a facts.npz file or other work
products from the decode, mapping the capture to actual certified tiles. this should allow
authoritative refinement of the first given grid -- and the nervous antonelli branch already
carries some hints on how this could fold back into the next receiver run."

His answers to the review of the same day, each on the piece named:
- the two sign hypotheses in the window pass: "should it not again be a 'simple' coordinate
  translation job, and that's it?"
- the per-axis search and the correction inside the phase fit: "this is all go-away stuff, no?
  coordinate translation should remain, and that's it?!"
- the signs: "see the work in the branches, i think this has a clear determination already"
- the pitch taken from a window's own lines, kept until it is compared with the file's cell size:
  "i'm okay, but it is surprising with me."
- correcting the dpi: "scanner dpi did not change?!"
- the second run placing every window anew: "placing fresh is much cheaper, code wise, right?"
- the tile reader of the phase-2 branch: "anything in the receiver we could use instead?"
- pane A's overlay: "keep, or pick another visualisation (it is very domainant right now)"; on
  ticks at the page's edges: "doesn't work on confetti"
- the go: "well, go for it. do that change, and in the end, show me how the receiver differs from
  what it was before (both the coordinate mapping, and everything else)"

## 2. What phase 1 is in the tree

`git diff 8efe4c74 main -- src/holo/receiver` without tests and docs: 34 files, 7,103 lines
added, 400 removed. The only commit outside the sawtooth branch that touched them is `14f26420`.
About 4,300 of the added lines are the detector (`lib/step_terms/`, `plugins/steps.py`, most of
`store_folds_steps.py`). Every production file outside those 34 is BASE's text today.

## 3. The verdicts

Read from the diff, the records and three reviews by seven readers, seven refuters and a critic
(2026-11-26; no run). "Optional" means its only support is a design principle, a test image or an
inference, or its measured gain on real material is nil.

| piece | verdict | what happens |
|---|---|---|
| the list as a fact (`CaptureSteps`), its fold and snapshot family | needed | stays, fed from a file; the unread columns leave |
| D and S applied where cells are read (`to_pixels` with the terms, the per-window slices, the line-to-cell assignment) | needed: truth geometry reads 1.916 bit a cell against 1.609 with one affine a window (STEP-TERMS-PLAN section 2) | stays |
| the cell size the window fit looks for, and its 3 % acceptance where lines stand | needed: forty stored windows placed 0.82 against 0.07 (measure/e049_lattice_arms) | stays as a number from the file; the formula in placement leaves |
| the correction on the fitted pose, the slices written on the `Placement`, every reader through `pose_for` | needed | stays |
| the refinement scan carrying the correction (`candidate_points`) | needed for consistency | stays |
| the pitch taken from a window's own lines (`at_line_pitch`) | optional, kept until compared with the file's cell size on the forty stored windows | stays for now |
| two sign hypotheses and the loop around the window pass | optional: no real line reached placement unsigned | goes; the file carries a sign on every line |
| the neighbour prediction following the lines between two windows (chain) | optional: 1,194 chain placements without it | goes |
| done gate, contradiction alarm, regional seed through the correction | optional: a design principle only; under 0.4 cell against 64-cell tiles | go, back to BASE's text |
| a separate search centre for each axis; the correction inside the phase fit | optional | go (built 2026-11-26: the ring has one centre; the narrower second search keeps a size for each axis, section 4) |
| the key and router for a revised profile; the fact's `confidence`, `step_px`, `joint_kind`; the done gate's shim; margins and ends on the slices | dead | go |
| a correction's refusal reported as a plain pose refusal; a broad `ValueError` catch | defect | fixed: its own reason, caught by name |
| a line read only over the extent of its points; a joint with no size never settling | defect on the list's path | fixed by the file's contract (section 5) |
| main refusing to resume a snapshot written before phase 1 | defect | gone with the windows' wait |
| the windows waiting for the profile, the `steps` row, its event's source | serve the row only | leave; the windows are minted by the survey's fold as at BASE |
| the candidate scan and the chain's solve moved into `lib/page_map` | bit-identical | the scan stays (it carries the correction); the solve returns to `place.py` |

## 4. The receiver after

Three things remain of phase 1, and nothing else:

1. **The file reader.** `decode --sawtooth FILE` (repeatable). A file is matched to a scan by the
   scan's sha256, which is the receiver's name for a capture (`plugins/intake.py`). At the start of
   a run, after the captures are declared and before any snapshot is replayed, each file becomes
   one `CaptureSteps` fact and is folded. No file, no fact, and the run is BASE's.
2. **The coordinate translation where cells are read.** `lib/page_terms.py`, `lib/page_steps.py`
   and the terms in `lib/page_map.py`: `Pose.terms`, `to_pixels`, `window_terms`, `pose_for`, the
   slices on the `Placement`. A window's fit reads its lines and joints from the fact, the fitted
   pose carries them, the placement stores them, and every reader of cells follows through
   `pose_for`.
3. **The cell size from the file.** Where the file gives a cell size for a region and axis, the
   window fit looks for that size and accepts within 3 %; elsewhere it looks for the declared size
   within 6 %, as at BASE. The dpi is never corrected.

Target by file (production, `src/holo/receiver/`):

| file | target |
|---|---|
| `engine.py` | BASE, plus the files: read before the intake, folded in `_start` after the captures, the file's k held to the format, a resume that does not go with a file refused (+39/-3 lines over BASE) |
| `cli.py`, `data.DecodeRequest` | BASE plus `--sawtooth` |
| `descriptor.py` | BASE plus `CaptureSteps` among the terminal facts |
| `store.py` | BASE plus the fact's cell and accessor |
| `store_folds.py` | BASE plus the fact's fold; `affine_changed` and the mint as at BASE; the regions' check called in the survey's fold; a window settled `terms_refused` sleeps as one settled `pose_refused` does |
| `store_folds_steps.py` | the fact's fold only (written once; an identical second fold accepted, a different one refused; the file's regions checked against the survey's when both stand); `resume_agrees`, the two refusals of a resume that does not go with a file |
| `snapshot.py` | BASE plus the `CaptureSteps` family, written first; a family whose fields are not this tree's is refused by name at load, the refusal naming the snapshot's path |
| `data.py` | BASE plus `Placement.print_steps` and `scan_joints` |
| `data_steps.py` | the fact, trimmed (section 5), and the event pane A draws from |
| `plugins/steps.py`, `lib/step_terms/` | gone from the receiver |
| `plugins/words.py`, `plugins/tiles.py`, `plugins/contradiction.py` | BASE's text |
| `plugins/place.py` | BASE's text plus one entry: `terms_refused` among the refusals that quarter a window at once (built 2026-11-26; the refusal's own reason needs its one reader) |
| `plugins/place_sched.py` | BASE plus the payload read at prepare (the fact's lines near the window's own box, the region's cell sizes) |
| `plugins/place_pass.py` | BASE's straight body plus: the payload on the job, the fit handed the cell size and the lines, the slices written on the `Placement`, a correction's refusal under its own reason |
| `plugins/pose.py` | BASE plus: a cell size and acceptance for each axis in the fit's size tests and gate (the aperture and the spectral search's ring centred on their mean, as one number; the second, narrower search the fit makes when the first finds no acceptable lattice keeps a size for each axis, since with the mean there the planted case `k2-joints` locks 7.94 / 7.96 px where 7.82 / 8.18 px are planted, 2026-11-26), the correction read on the fitted pose (`_with_terms`, one sign, refusal caught by name), the pitch from the window's lines with its second read, `PoseSegment.slices`, `candidate_points` |
| `plugins/calibrate.py`, `plugins/refine.py`, `plugins/color_region.py` | today's doors through `pose_for`; `calibrate.scan_points_yx` back to BASE's text |
| `lib/page_map.py` | BASE plus `Pose.terms` (`from_level` and `from_native` keep BASE's signatures and build a pose with no terms), `pose_for` without a level scale, `window_terms` and its helpers, `to_pixels` with the terms, `to_cells` for the scanner's part, `crop_frame`, `candidate_points`. Gone: `page_cells_at`, `chain_span`, `chain_pose`, `predict_origin` (back in `place.py`), `AffineAlone`, `_window_shape` |
| `lib/page_terms.py` | without `print_inverse` and its helper |
| `lib/page_steps.py` | without the unread sign, the uncropped branch, `region_dots`, margins and ends |
| `diag/` | pane A's overlay kept and made quiet (section 6), its code in `diag/panes_sawtooth.py` |
| `plugins/fields_collect.py` | BASE's text but for one name: `sampler`, public since the second run reads through it |
| `analyzer/sample.py` | today's two reads through the placement's slices; an override on a placement that carries a slice is composed up to native px and read at the lane's level, one on a placement with none reads as at BASE to the bit |

**The joints' frame.** The scanner's joints sit on the `Placement` in native px. `pose_for` turns
them into the reader's raster with the reader's own scale, by the level rule
`y = (x + 1/2)/s - 1/2`. No reader has to be at the placement's level, and no level scale is
handed around. (Commit `ec674ea6` built this form once; it was reverted with the cleanup.)

## 5. The file

One JSON file for each capture, format `holo-sawtooth-1`. One module defines it, reads it and
writes it: `src/holo/receiver/lib/sawtooth_file.py`. The command imports that module to write; the
receiver never imports the command.

```
format         "holo-sawtooth-1"
capture        sha256 of the scan file's bytes; shape_px [h, w]; channels; name (for people)
declared       dpi, dpi_forced, format_ref, cell_dots (k), cell_px (the declared cell in native px)
regions[]      index, origin_yx, extent_px (the survey's regions, native px)
  axes.rows / axes.cols      rows: lines that step scan y; cols: scan x
    measured, reason         false with its reason where the axis could not be read or was left out
    verdict                  the detector's word on the axis ("schedule", "no schedule", ...)
    device_px                the measured size of a full cell on this axis, native px, or null
    cell_px                  the mean cell size the window fit should look for, native px; null
                             where no line stands on the axis
    lines[]                  points [[cross, along], ...] native px by centre, at the END of the
                             changed cell; dots (int >= 1); sign (+1 dropped, -1 repeated)
joints.rows / joints.cols[]  position_px, size_px (signed: positive lost, negative doubled)
notes          free, for people: the tool's version, what was left out and why, the implied dpi
```

**The contract.** The reader refuses a file that breaks any of these, naming the entry:
- the sha256 is a declared scan's, and the shape, dpi, forced flag and format are that scan's;
- every line has a sign of +1 or -1, at least two finite points, and spans its region's extent
  across its axis (the writer extends a line straight to the region's edges);
- every joint has a finite, nonzero size, and no two joints of one axis stand at one position;
- a dropped line is of fewer dots than a cell has (k);
- `declared.cell_dots` is the format's dots per cell (held where the engine folds the file,
  since the mapping divides by it);
- the file is UTF-8 JSON (refused naming the path), and it is parsed before the intake, so a
  malformed file is refused at once;
- at most one line a cell after assignment is the mapping's own refusal, as today.

When the survey folds for a capture that has a fact, the file's regions must be the survey's
(index, origin, extent); otherwise the fold refuses, naming both. The command calls the receiver's
own survey with the same declared values, so they agree by construction.

A resume and a file must go together (built 2026-11-27). `decode --resume SNAP --sawtooth FILE`
is refused, naming the file, the snapshot and the capture and giving the remedy, where SNAP holds
another line list for the capture, and where SNAP holds placements of the capture and no line
list: those were fitted without the file, and the run would mix corrected and uncorrected poses.
The snapshot the second run writes holds neither and folds.

**The fact.** `CaptureSteps` holds what the mapping reads: `k`, the regions' boxes, for each
region and axis the cell size (or none), for each analysis axis the lines (polylines, region,
dots, sign) and the joints (position, signed size). `confidence`, `step_px`, `kind`,
`joint_kind` and `joint_sign` leave. A snapshot written by a phase-1 tree (2026-11-21 to 26: commit `6952c621`, on main since the merge of 2026-11-24)
carries the old columns and no longer loads; a snapshot from before phase 1 loads and resumes
again.

**The cell size.** `device_px` is what the detector measures with no dpi. For an axis with lines
the writer computes the mean cell: with `D = sum(sign * dots) / k` cells lost over a region
extent of `E` px, `cell_px = device_px / (1 + device_px * D / E)`. The receiver uses `cell_px`
only on axes where lines stand. A healthy axis keeps the declared size and BASE's 6 %; the file
still reports `device_px` there, and the command prints the dpi it implies, so a user who declared
the wrong resolution is told.

## 6. The command

`./confetti.py sawtooth`, intercepted in `src/holo/cli.py` beside `discover`, as its own package
`src/holo/sawtooth/`. It imports the receiver as a library (intake, survey, format, the file
module, the snapshot reader); the receiver's firewall test keeps the reverse from happening.

```
sawtooth SCAN... --dpi N [--dpi-force N] --format REF [--out DIR]        measure, one file a scan
sawtooth SCAN --dpi N --format REF --list LIST.json [--out DIR]          a lab or version-2 list as a file
sawtooth SCAN --dpi N --format REF --facts FACTS.npz [--sawtooth FIRST.json] [--out DIR]
                                                                         the second run (section 7)
```

- **Measure.** The scan is hashed and opened as the intake does, the receiver's survey gives the
  regions, the detector runs on each region's crop under the schedule gate, and the file is
  written. What the detector could not read is said in the file, not hidden.
- **Signs, as determined on the branches** (the cleanup's commit `638c6586`; the phase-1 review of
  2026-11-24, `docs/reviews/step-terms-phase1-review-2026-11-24.md`, its first finding): the
  reader that looks at the pixels around a line decides its sign wherever it reads; where it does
  not, the step's own direction stands at k >= 3; no reading is zeroed because two readers
  disagree; lines still unsigned take their axis's sign where at least three lines of the axis are
  read and every read line has that one sign (`convert._axis_sign`). An axis that still holds an
  unsigned line is left out of the file, with its count as the reason.
- **What moves here:** `lib/step_terms/` (as `holo/sawtooth/detect/`), the job half of
  `plugins/steps.py` (the per-region measurement, the gate's barrier, the declared-pitch check,
  the joints' merge), the conversion from the detector's profile (px edge to px centre, the axis
  sign rule), and their tests, under `src/holo/sawtooth/tests/`. The stepped renders and their
  truth lists stay with the receiver's tests as shared stimuli; both sides import them.
- **Pane A.** The receiver emits one event when a file is folded, built from the fact. The pane
  draws a short tick at each end of every line and at the capture's edges for every joint, which
  holds on confetti since a line ends at its own region's edge. The full lines are behind a
  switch. Built 2026-11-26 and 27: ticks of 14 pane px, a repeated line or a doubled joint
  dashed, a tick at most a quarter of its line, the switch one small checkbox right after the
  A of the capture line (`A[box]: ...`, the owner's form of 2026-11-27; shown where the run
  has a file, and no taller than the line), one text line for each axis (`sawtooth  rows: ...`, `sawtooth  cols: ...`)
  cut to the pane's width, with the counts, the cell sizes and the regions the file left out,
  and on a resumed run with no file the count of captures the snapshot holds line lists for.

## 7. The second run

Note of 2026-11-30: this section is the record of the second run as it was built, and the command
no longer works this way. Since the merge a7fd9110 of 2026-11-27 it has one form
(SAWTOOTH-TRUTH-2026-11-27 section 3.9): `--sawtooth FIRST` and the second run (`second_run.py`,
`evidence.py`, `rule.py`) are gone; every scan gets its blind file, and with `--facts` the lines and
joints a decode's certified tiles read replace the blind file's where they see; the file keeps its
one name, SCAN-STEM.sawtooth.json, and the snapshot to resume from is named after the first scan.
The command as it is: API.md section 9b; how well it works: experiment 049 section 049.18.

`sawtooth SCAN --dpi N --format REF --facts FACTS.npz [--sawtooth FIRST.json]` reads the scan
again and a decode's snapshot, and writes a refined file (`<stem>.refined.sawtooth.json`) and,
with it, a snapshot to resume from (`<stem>.refined.facts.npz`). Without `--sawtooth` the first
file is the snapshot's own line list. Its last lines are the next decode's arguments in two
forms, each said in a sentence: continue a decode that did not finish (`--resume` with the
snapshot written), or decode afresh under the refined file. A finished decode resumes finished
and places no window, so for that one the second form is the way to use the refinement.

- **Evidence** (`src/holo/sawtooth/second_run.py`, `evidence.py`). A certificate fixes every
  printed cell of its tile and plane. For every placement that carries lines, the mapping's own
  assignment (`lib/page_steps.steps_in_window`) says which line of the file became which stepped
  cell of that window. Each line is then tried at three cells: where it stands, one before and
  one after, every other line standing. Under each, the known cells of the cell rows the three
  place differently are read at the centres that pose gives, with the page field collector's own
  crop and sampler (`plugins/fields_collect.py`), and scored against the certificate's printed
  cells by the receiver's correlation (`plugins/field_tiers.weighted_ncc`). K tiles take their
  printed cells from `refine.certified_fields`, colour tiles from `field_tiers.certified_template`.
- **Rule** (`src/holo/sawtooth/rule.py`; built 2026-11-27 in place of a fixed margin of
  correlation, which had no measurement behind it). The unit of evidence is the tile: the planes
  of one tile are read through one pose. For each neighbour the paired differences against the
  standing cell over the line's n tiles give a mean and a standard error. The line moves to a
  neighbour only on at least `MIN_TILES` = 4 tiles and where the mean is positive and at least the
  one-sided critical value of Student's t at `MOVE_SIGNIFICANCE` = 0.001 times the standard error.
  Both numbers are provisional. No line is removed and none is added. A line no certified tile was
  read on is left as it is, unjudged. Where both neighbours pass, or where the moves taken
  together would put two lines on one cell, the lines are kept and marked unclear. Every line's
  numbers go into the refined file's notes.
- **Fold-back** (`src/holo/sawtooth/resume.py`). The snapshot to resume from holds every fact of
  the decode's snapshot except the capture's placements and its line list (what the truth resume
  of 2026-11-25 did on page 7, `experiments/049-stage5-cmy8-dropped-lines.md` section 049.17.1).
  The next decode folds the refined file at its start and places the windows anew. On a snapshot
  whose decode ran without a file nothing is refined, and the snapshot written is the one such a
  decode can be resumed from under a file.
- **Standing, as measured on the simulated stepped pages (2026-11-27).** No line moved to a wrong
  cell on any page, no unplanted line read even half its critical value toward a wrong cell, and
  with the right file every judged line was kept. Of eight lines planted one cell off:
  - on the K page (k = 3, seven tiles a side) five came back (t 5.82 to 10.28 against 5.21);
    three scored best at their planted cell and stayed short (t 4.60, 4.90 and 1.59);
  - on the colour page (turned a quarter, joints on both axes) four came back (t 15.5 to 31.0
    against 5.89) and four were read on three tiles only, under the minimum;
  - on the page at k = 2 none came back: the decode closes after two placements, so four are
    unjudged and two were read on three tiles, and the two read on six tiles stayed short (t 2.43
    and 2.00 against 5.89).

  The fold-back is shown on the K page: with one certificate dropped from the snapshot, the
  resumed decode places nine windows, certifies the missing tile and verifies.
- **Why it is weak, measured.** The fitted window poses are slightly off: on the page at k = 2
  their two axes stand 0.15 and 0.19 degrees from a right angle (section 9), so along a line the
  pose's own error on the stepped axis runs from about -0.3 to +0.3 level px across a window,
  where the three candidates differ by 0.5. With the pose replaced by a fit to the simulation's
  truth the gains are the same on every tile (+0.086 to +0.091, t 112).
- **Three readings that measure each tile's place first, tried and taken out (2026-11-27).** Each
  tile's offset was measured with the receiver's page-field measurement before its candidates
  were read: on all the tile's known cells but the line's own rows; on the cells within eight
  cells of the line; and that per half tile. They brought back 8, 2 and 3 planted lines (K, k = 2,
  colour), 8, 1 and 1, and 8, 2 and 0, against 5, 0 and 4 without; and each moved a line to a
  WRONG cell on the colour page with strong evidence (two at t 20.8 and 34.4 under the planted
  file; one at t 19.1 and one at t 21.2 under the right file). The cause is measured: along the
  stepped axis the correlation of a tile's full cells is flat to within 0.002 over three quarters
  of a dot to a whole dot, so such a measurement is placed almost wholly by the few cells that
  are not full, the two rows of another line or the cells a joint cuts. With that other line
  planted a cell off, its rows stand half a dot off and the measurement follows them, and the
  neighbour is then read 0.17 to 0.40 dots toward the same wrong move on every tile, which a test
  of the scatter between tiles cannot see. By the rule set before the measurement (no wrong move
  and no unplanted line at its critical value on any page) only the reading at the pose is
  acceptable; the others' code is out of the tree and their numbers are in the two slow test
  modules' ledgers.
- The law "every planted line read on enough tiles comes back" stands as a strict expected
  failure on the K page and the page at k = 2, and holds on the colour page; "no line moves to a
  wrong cell" is a plain assertion on all three. Nothing here is measured on real material; the
  measurement that says whether it holds is a fresh decode of page 7 under a sawtooth file, then
  the second run on its snapshot, against the lab's list, on the owner's go (page 7's stored
  snapshots cannot serve: each was written by a tree with phase 1 or phase 2, this tree's snapshot
  reader refuses them, tried 2026-11-27 on two of them and refused at the line list's columns, and
  the second run needs placements made under a file by this tree).

## 8. The steps

The gate at every step is the receiver's fast lane
(`env/bin/python -m pytest src/holo/receiver/tests -q`; 2,938 passed, 393 skipped, 1 xfailed at
the start) and, where the step touches them, the slow-gated step and placement test files run
alone with their switch. The full slow lane and real decodes are no step's gate.

| step | what | stands |
|---|---|---|
| 1 | the file module, `--sawtooth`, the fact folded at the start of a run; a stepped fixture decoded from a file | built 2026-11-26: fast lane 2,971 passed; the stepped K page decoded from a file written from its planted truth list verifies with 48 certificates, as through the row |
| 2a | the `steps` row, the windows' wait for the profile and the row's event out of the run; the survey's fold mints the windows as at BASE; a file's fold emits the event pane A draws | built 2026-11-26: fast lane 2,964 passed; `engine.py` is BASE plus the file's fold, `_fold_survey` and `_fold_window` are BASE's text; a snapshot from before phase 1 resumes again; the stepped K page from its truth file still 48 certificates |
| 2b | the detector's code out to `holo.sawtooth`, `./confetti.py sawtooth` (measure and `--list`), the sign rule, its tests moved | built 2026-11-26: the receiver holds no detector (no `lib/step_terms`, no `plugins/steps.py`, no conversion from a profile); the package is 4,431 production lines; receiver fast lane 2,879 passed, `src/holo/sawtooth/tests` 108 passed, default lane 2,023 passed; the stepped K page measured by the command and decoded from its file: 48 certificates, as from the truth file |
| 3 | the receiver's reverts: dead pieces, the chain's correction, the done gate, the alarm and the regional seed back to BASE, the sign hypotheses and the loop, the per-axis search, the phase fit | built 2026-11-26: `place.py`, `words.py`, `tiles.py` and `contradiction.py` are BASE's text; the receiver's production code over BASE is 22 files, +2,707/-100; one deviation, the narrower second search keeps a size for each axis (section 4); the planted placement cases read 0.0264, 0.0181 and 0.0237 cell off where they read 0.0101, 0.0062 and 0.0227 with the correction inside the phase fit (bar 0.05); receiver fast lane 2,810 passed, `src/holo/sawtooth/tests` 108 passed, default lane 2,023 passed; both stepped K decodes still 48 certificates |
| 4 | the kept path: the fact trimmed, the joints in native px, the cell size from the file, refusals by name and under their own reason | built 2026-11-26: the fact holds k, the regions, a cell size for each region and axis, the lines and the joints; the file's regions are checked against the survey's in both fold orders; a snapshot of a phase-1 tree is refused by name; `Placement.scan_joints` are the file's native px and `pose_for` reads them at any level; the fit's cell size is the file's (`lattice_prior`), the formula written once in the file's module; `TermsRefused` raised at seven sites of `lib/page_terms`, caught by name, settled as `terms_refused`; receiver production over BASE 23 files, +2,768/-103; receiver fast lane 2,834 passed, `src/holo/sawtooth/tests` 109 passed, default lane 2,027 passed; both stepped K decodes still 48 certificates |
| 5 | the second run; pane A's quiet overlay | built 2026-11-27: `sawtooth --facts` (second_run.py 766 lines, rule.py 238, resume.py 116) writes the refined file and the snapshot to resume from; on the simulated pages no line moves to a wrong cell and the right file comes back unchanged; of eight planted lines five come back on the K page, four on the colour page, none on the page at k = 2 (section 7); the fold-back places nine windows and verifies; the event trimmed to what the pane draws, the pane quiet by default; receiver production over BASE 25 files, +2,850/-122; receiver fast lane 2,844 passed, `src/holo/sawtooth/tests` 136 passed, default lane 2,027 passed; both stepped K decodes still 48 certificates |
| 6 | review of the whole diff, the documents (API.md, SCHEDULE.md, STEP-TERMS-PLAN's status, docs/TODO.md), the measure scripts' imports | built 2026-11-27: seven readers by lens, each finding checked by a second reader (8 must, 25 should confirmed); the mapping's arithmetic found right; the file's k held to the format, two more faults refused at the reader, the files parsed before the intake, a resume that does not go with a file refused with the remedy (section 5); tests added for the file's cell size reaching the fit, for each named refusal and for a pre-phase-1 placement in a snapshot; pane A's text one line an axis; the documents brought in line and a usage section for the command in API.md; the second run's reading settled at the pose after three readings that measure each tile's place first each moved a line wrongly on the colour page (section 7); the pitch from a window's lines measured against the fit's own on the simulated pages (section 9); receiver production over BASE 27 files, +3,062/-127 (main: 34 files, +7,103/-400); receiver fast lane 2,877 passed, `src/holo/sawtooth/tests` 143 passed, default lane 2,027 passed; both stepped K decodes still 48 certificates |

## 9. Not done here

- No decode has compared a tree with no file against BASE itself; text identity (`git diff
  8efe4c74`) stands for the files that return whole, and the fast lane's frozen copies for the
  rest. The comparison of the simulated decodes and the five real captures is one run on a go.
- The pitch from a window's lines: measured 2026-11-27 on the simulated pages only, with that
  step switched off inside the measuring process (four decodes a page, all twelve verified with
  the same certificates). Without it the fit's own pitch is off on the two CMY pages (-0.10 to
  -0.12 % on one axis of the colour page, -0.144 % on the level-0 window of the page at k = 2,
  which then places four windows where it placed two); with it the pitch stands within 0.03 %.
  The mean distance of a cell from its true place over a window is 0.024 cell with it against
  0.062 without on the colour page, 0.124 against 0.109 on the page at k = 2 (worst 0.265
  against 0.370), 0.049 against 0.038 on the K page. So it stays. Its comparison with the file's
  cell size on the forty stored windows of real material is not done.
- The second run on real material (section 7).
- The detector's own faults travel with it: lines a cell off, joints written as lines, no S on an
  axis with no D, and the refusal of an axis more than 15 % off the declared cell.
- Whether slices should be read again after the refinement moves a pose: unmeasured, left as it is.
- A `TermsRefused` raised in a reader is caught nowhere. `pose_for` solves the joints again in
  each reader's raster, on the affine the refinement left; only the fit catches the refusal. The
  same joints settled at the fit, so it is not expected; a raise would end the run.
- `holo/sawtooth/scan.py` opens a scan through the receiver's whole intake, which builds every
  pyramid level, where measuring and `--list` read the native planes only. The intake offers no
  way to stop there, and the receiver was not changed for it.
- The tilted window poses, found 2026-11-27 while the second run's weak evidence was
  investigated on the simulated P page (two dots a cell): the two fitted window poses' axes
  stand 0.15 and 0.19 degrees from a right angle, so a cell at a corner of a 200-cell window is
  read up to about a quarter of a cell from its place. Decodes with no file carry the same tilt, so it predates the step terms.
  The decode verifies all the same. Which stage of the fit leaves it is not isolated, and
  nothing in the receiver was changed for it.
