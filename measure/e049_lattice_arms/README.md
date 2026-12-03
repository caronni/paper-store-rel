# e049_lattice_arms: M0, the lattice lever on the forty stored windows of page 7

Status: done, 2026-11-21. It is a measurement on stored material. Nothing was decoded and the receiver's
code was not changed.

- Record run: 12:08:23 to 12:18:41, diagnostic 12:18:41 to 12:22:38.
- Receiver code: a `git archive` snapshot of HEAD 7353bf87, in `scratch/e049-lattice-arms/src_head`. Each
  window record carries the sha256 of the modules it ran through.
- An earlier run (11:50 to 12:06) imported the shared worktree's `src/`, which held other builders'
  uncommitted F0 edits to pose.py, place.py and page_map.py. Its 40 window records and 40 diagnostic records
  are identical to the snapshot run's, timing aside (`scratch/e049-lattice-arms/run1-shared-tree/`).
STEP-TERMS-PLAN section 6 (first bullet) and section 10, row M0. The question it answers is section 6.1's:
does placement need the annulus, the gate, or both?

## Material and method

- Scan: `scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`, the untouched 2400 dpi page 7, memory-mapped and
  read-only.
- Harness: the study's `real/rungs` harness (`scratch/typed-11-11/dots-2400/panel-state/real/rungs`,
  2026-11-12), copied and adapted here. The credit is at the top of each file.
- Windows: the same 40 windows of 200 x 200 cells on its 8 x 5 grid.
- Levels: /1, /2, /3 and /4 (7.84, 3.92, 2.61 and 1.96 px a mean cell), plus the rational level 98/25
  (2.00 px).
- Truth and the R scan: as in the harness, the truth comes in only through the LAB geometry. That covers the
  R lock, the 16 sub-tile locks, the lab's warp carried back to U and the one affine. It decides where a crop
  is cut, how the lines are named (dev, mean, mirror, alias_*, nyquist, other) and how an address is scored.
  No fit, gate or word search reads any of it.
- Pass after each fit: the harness's word pass (sample_segment, address core, words.stage_a centre then
  rest, place.word_address, refine_patch_pose, audit_segment).
- "Placed" means a word lock that passed the straddle audit. "Correct" means page 6, rotation 0 and an origin
  within 2 cells of the truth. Part (b) of the harness was skipped.

The arms. Every number they use comes from the blind list
`scratch/e049-blind/stage5-cmy8-2400-p7.blind.lines.json`:

| arm | what | profile numbers it uses |
|---|---|---|
| 1 base | `pose.fit_window_pose` at the declared prior, 6 % gate (the harness's "base") | none |
| 2 mirror | `rungs_lib.mirror_rows`: the reader's line mirrored about the device frequency, on y, then x, then both | device pitch 8.0120 / 8.0217 px (`pitch.<axis>.device_pitch_segments_px`) |
| 3 3 % gate | prior at the profile's mean pitch, gate 3 % around it (the harness's "mean" route) | mean pitch per axis = device x (1 - n / (2 L)), n = 141 / 101 lines, L = 3328 / 2304 cells: 7.8423 / 7.8458 px; the two axes' mean (7.8441) is the scalar prior, as the harness does it |
| 4 annulus | section 6.1: per axis, the annulus is centred at prior x (1 - sum d / (k L_crop)) and its half-width is min(0.22, sum d / (k L_crop)). The sum runs over the blind lines inside the spectral crop, with k = 2 and d = 1. The 6 % gate stays around the declared prior, and the retry diagonal uses the same per-axis centre | 8 or 9 lines a crop and axis, a share of 2.00 to 2.25 % (table.md) |

The annulus variant is in `annulus.py`. `lattice_reciprocal_axes` is a copy of `pose.lattice_reciprocal`
with two parameters added; `pose.py` is not edited. Each frequency bin uses the centre and band of its own
axis: y when |fy| >= |fx|, otherwise x. With no lines on either axis, it reproduces the receiver bit for bit
(measured two ways):

- `annulus.assert_identity` runs on all 240 crops the run fitted. It checks the reciprocal (`np.array_equal`)
  and the whole fit's Pose against `pose.fit_window_pose`. All 240 passed.
- `check_identity.py` checks 60 synthetic pairs (the argmax arm and the prior_f arm). It also confirms that
  the per-axis annulus finds a lattice at 7.8400 / 7.8240 on a crop at 7.8400 / 7.8240.

The base arm reproduces the record exactly on today's tree. In 40 of 40 windows at every level, the window
corner, the base line names and base placed agree with the study's `windows/wNN.json`, and the LAB pitches
agree too. The mapping changes of 2026-11-14 did not move any of these.

## Result (table.md, results.json; "rec" = the study's record with the truth's number in the arm)

| level | px a cell | base rec / now | mirror rec (truth dev) / now (blind dev) | 3 % gate rec (truth mean) / now (blind mean) | annulus (blind lines) | diagnostic: zoom at the annulus centre |
|---|---|---|---|---|---|---|
| /1 | 7.84 | 0.07 / 0.07 | 0.60 / 0.55 | 0.82 / 0.82 | 0.75 | 0.75 |
| /2 | 3.92 | 0.05 / 0.05 | 0.68 / 0.70 | 0.80 / 0.80 | 0.75 | 0.78 |
| /3 | 2.61 | 0.03 / 0.03 | 0.62 / 0.60 | 0.75 / 0.72 | 0.65 | 0.72 |
| /4 | 1.96 | 0.00 / 0.00 | 0.33 / 0.25 | 0.47 / 0.42 | 0.38 | 0.38 |
| 98/25, harness prior 2.0 | 2.00 | 0.17 / 0.17 | 0.42 / 0.28 | 0.65 / 0.60 | 0.28 | 0.00 |
| 98/25, format prior 2.0408 | 2.00 | - / 0.07 | - / 0.28 | (prior 2.0010, as above) | 0.50 | 0.40 |

- Wrong addresses: none in any cell, so the correct share equals the placed share throughout.
- The diagnostic (`diag_zoom.py`) uses only the annulus's centre, through pose's prior_f zoom at
  diag(1 / centre). It does no argmax, keeps the 6 % gate and uses the declared prior. It was added to
  separate the line from the rest (see deviations).

Which line each fit took, y / x, over the 40 windows (truth names):

- Today, /1: mirror 33 / mirror 22, other 9, mean 9, as in the record.
- Annulus, /1 to /3: mean 40 / mean 39, 39, 37. Every fit was blind and passed the 6 % gate (40 of 40).
- 3 % gate, /1 to /3: mean 40 / mean 40.
- At 1.96 px, under the annulus:
  - The annulus's own peak is mostly other or alias (y: other 16, dev 6, alias_mean 5, alias_dev 4,
    mean 4).
  - The 6 % gate refuses that peak on shear in 37 of 40.
  - The retry diagonal at the centre then fits mean 28, other 12 / mean 30, other 10.
- At 98/25 with the format's prior, the annulus fit is nyquist 22 / nyquist 22. At 2.00 px the mean line
  lies on the sampling limit, which `classify` names "nyquist".

## Answers

**On the untouched page 7, is the annulus the lever, the gate, or both?** The lever is the line the search
is pointed at: the mean pitch. Neither the annulus nor the gate matters as such (measured):

- At 7.84, 3.92 and 2.61 px, every route that puts the profile's mean pitch into the search takes the mean
  line on y in 40 of 40 windows. That is the annulus's argmax, the zoom at its centre, and the 3 % gate with
  its retry at the mean. Today's fit takes the mirror line on 33 of 40 and places 0.07.
- In the annulus arm, the 6 % gate passes all 40 fits, so the gate has nothing to refuse. The annulus removes
  the mirror before the argmax, and the tight gate removes it after.
- The study's finding that "the tight gate places" is really the gate together with its retry zoom at the
  mean prior. With the same centre, the zoom alone places as the gate does at 3.92 and 2.61 px (0.78 against
  0.80, 0.72 against 0.72).
- What is left differs by level:
  - At 7.84 px: 0.75 against 0.82, with the same line on both axes in all 40 (diagnostic). So the gap is not
    the line.
  - Inferred: it is the pixels. The 3 % arm builds its window at the mean prior, where the aperture is
    `width_px(7.844)` = 5 px against `width_px(8.0)` = 6 px, and the crop and phase-grid extents differ too.
    At 3.92 and 2.61 px both priors round to the same aperture, and the gap closes.
  - At 2.61 px the annulus's argmax takes an "other" line on x in 3 windows where the zoom takes the mean. A
    2 % half-width still admits a peak between the mean and the device line there.

**Does the annulus with the blind lines place as the truth-fed 3 % gate did?**

- Close, but not equal (measured):
  - Annulus: 0.75, 0.75, 0.65 and 0.38.
  - Truth-fed gate: 0.82, 0.80, 0.75 and 0.47.
  - Blind-fed gate: 0.82, 0.80, 0.72 and 0.42.
- The blind list's mean pitch matches the truth's per-window mean exactly at /1 and /2, and is within 0.03
  to 0.05 below it. So the blind profile is good enough for this lever.
- The annulus trails the gate fed the same blind mean by 0.05 to 0.07: the aperture at /1 (inferred), and the
  x argmax at /3 (measured).
- The mirror rule depends on the device pitch of the window. With the page-wide blind device pitch it loses
  up to 0.14 against the per-window truth (0.28 against 0.42 at 2.00 px). Of the four routes, it is the one
  that needs per-window truth.

**What happens at 1.96 px?**

- The mean line (0.510 cycle a px) lies above Nyquist. So the annulus around it, centred at 1.957 px with a
  2 % half-width, contains only the Nyquist bin on the axes.
- The argmax finds off-axis or alias peaks (y: other 16, alias_mean 5, alias_dev 4, dev 6; only 4 mean). The
  shear gate refuses them in 37 of 40.
- The retry zoom at the centre then takes the mean line on 28 / 30 windows (y / x). The zoom evaluates the
  spectrum at 0.511, and for a real signal that reads the same peak as its alias at 0.489.
- Placed: annulus 0.38, blind 3 % gate 0.42, truth 3 % gate 0.47.
- Even with the mean line on both axes, only 13 of 23 (annulus) and 13 of 24 (gate) windows place. So at
  1.96 px the lattice is no longer the only limit (measured).
- Inferred: the rest is the sawtooth under one affine. The study measured an address mismatch of 0.184
  against 0.105 on the repaired scan at 2 px. That is section 6.2's stepped sampling, F3, plus the level's
  own alias, which is a ladder item (F10).
- At 2.00 px (98/25), the mean line is the Nyquist line itself:
  - At the format's declared prior (2.0408), the annulus places 0.50, the zoom 0.40 and the blind 3 % gate
    0.60.
  - At the harness's prior of 2.0 (the truth's mean by construction), the rule counts the drops twice. The
    annulus centre falls 2 % below the mean and the zoom places 0.00.
  - So the rule needs the declared (device) prior, never a measured mean, as section 6.1 says.

**What does a blind, truth-free placement of the stepped page need from the profile?** Per axis, the mean
pitch over the crop: the device pitch, and the lost dots inside the crop (here 8 or 9 lines in 200 cells,
2.0 to 2.25 %).

- The positions of the lines only matter for deciding which crop a line is in.
- On that alone, both truth-free routes place 0.72 to 0.82 of the windows at 7.84 to 2.61 px (blind gate
  0.82 / 0.80 / 0.72; zoom 0.75 / 0.78 / 0.72; annulus 0.75 / 0.75 / 0.65), against 0.03 to 0.07 today.
- Two levels need more:
  - At 1.96 px, the stepped sampling, and the level's alias in the ladder.
  - At 2.00 px, a ladder that avoids the Nyquist level.
- None of this needs the lab's list or the truth.

## Cost

Record run:

- Two processes at one thread each, beside three other builders.
- Wall: 10 min 18 s, a median 31.5 s a window and process (the study took about 5 min).
- CPU: 1,217 s, of which 301 s was the LAB geometry.
- Peak RSS: 1.53 GB per process.

Diagnostic:

- Two processes.
- Wall: 3 min 57 s.
- CPU: 465 s (the per-window times at one thread, results.json `cost.diag_cpu_s_total`).

The first run on the shared tree cost the same: 10 min 27 s, 1,229 s, at a load of about 83 falling to
about 6.

`check_identity.py`: 2 s.

## Files

- `arms_lib.py`: the harness's pieces (LAB geometry, levels, fit, word pass, line names), adapted.
- `annulus.py`: the per-axis annulus variant, the blind profile, the section 6.1 terms and the identity
  assertion.
- `window_arms.py`: one window, the four arms at every level, written to
  `scratch/e049-lattice-arms/windows/wNN.json`.
- `diag_zoom.py`: the zoom diagnostic, written to `scratch/e049-lattice-arms/diag_zoom/wNN.json`.
- `aggregate.py`: produces `results.json` and `table.md` (which includes the diagnostic when present).
- `check_identity.py`: the standalone bit-for-bit check on synthetic crops.
- `run.sh`: snapshots HEAD's `src/holo` (once), runs the arms on two processes, then the diagnostic, then
  the aggregate. Logs go to `scratch/e049-lattice-arms/logs/`.
  - Re-run: `sh measure/e049_lattice_arms/run.sh`. It skips windows already written; delete
    `src_head/` to snapshot a newer HEAD.

## Interpretations and caveats

- **Half-width with no lines.** The literal min(0.22, 0) would give a zero-width annulus. An axis with no line
  inside the crop takes 0.22 instead, which is the identity section 6.1 states. No crop here has an axis
  without a line, so this rule was never exercised.
- **L_crop.** Taken as the crop's px over the declared level prior. This differs from px over the device pitch
  plus n / k by about 2 % of the share, which is negligible here.
- **Drops counted.** All blind lines of class "drop" count as d = 1. The list has 241 lines of step_class
  "dot" and one of "more than a dot"; that one is still counted as 1. Joints (the scanner's S) and the
  unclassified candidates are not counted.
- **98/25 at two priors.** At 98/25 the harness's declared prior is 2.0, the level's true mean (7.84 / 3.92).
  The prior-dependent arms ran at both 2.0 and the format's 2.0408. The 3 % arm used the blind mean / 3.92 =
  2.0010 in place of the harness's 2.0.
- **One window position per window.** As in the study, each window is placed at its own corner, with no
  seeds, corner retries or cold route. These shares rank routes; they are not the page's yield.
- **The aperture explanation is inferred.** The gap at /1 is put down to the aperture, but not measured. The
  measurement would be the annulus fitted on pixels built at the profile's mean prior.

## F2, 2026-11-21: the production rule on the same forty windows (`f2_arm.py`)

STEP-TERMS-PLAN section 6.1 and section 10, row F2, the bar.  A measurement on stored material: nothing
was decoded.

- What runs: the receiver's own code and nothing else in the arm.  `place_pass.lattice_hypotheses` on
  the profile's region dots (`page_steps.region_dots`), then `place_pass.fit_window`: per hypothesis the
  window's pixels built at the per-axis prior (the aperture at the mean of the two axes), the spectral
  search and the retry diagonal centred on it, the 3 % gate around it (`pose.PROFILE_PITCH_TOLERANCE`).
  Then the harness's word pass, as in M0.  The arm "F2 + F3" also reads the window's lines and joints
  into the pose's terms (`pose.WindowProfile`, `page_steps.steps_in_window`), the F3 build.
- The profile: M0's blind list, made into the receiver's fact by `inject.steps_of` (every sign unread,
  so two hypotheses, loss then gain).  The region: page 7's survey region 0 as the control decode of
  2026-11-20 framed it (origin (882, 682), extent (26160, 18528) native px, so 3270 x 2316 cells at the
  declared 8 px), read from that run's `facts.npz`.  The declared prior is the format's: 8 native px
  over the level's scale, 2.0408 at 98/25 (M0's "declared" set).
- Code: the working tree on 505efca8 with the F2 and F3 edits uncommitted, copied to
  `scratch/e049-lattice-arms/f2/src_tree` before the run; each window record carries the modules' sha256
  (pose.py `0c27d199c1e80854`, place_pass.py `d8e448a0c1ec7fda`, page_steps.py `64e4094dd392d17a`,
  page_map.py `8e84a5a2e858b972`).
- Run: 15:27:54 to 15:32:57, two processes at one thread, 589 cpu s (340 s of it the LAB geometry),
  a median 14.3 s a window, peak RSS 1.58 GB a process.  Records in `scratch/e049-lattice-arms/f2/windows/`,
  the aggregate in `scratch/e049-lattice-arms/f2/results.json`.

| level | px a cell | M0: 3 % gate at the blind mean (the bar) | F2 | F2 + F3 | wrong |
|---|---|---|---|---|---|
| /1 | 7.84 | 0.82 | 0.82 | 0.90 | 0 |
| /2 | 3.92 | 0.80 | 0.78 | 0.90 | 0 |
| /3 | 2.61 | 0.72 | 0.72 | 0.78 | 0 |
| /4 | 1.96 | 0.42 | 0.45 | 0.57 | 0 |
| 98/25 | 2.00 | 0.60 | 0.45 | 0.50 | 0 |

- The priors the rule gives (measured): at /1, 7.8275 / 7.8256 px under the loss hypothesis and 8.1725 /
  8.1744 under the gain one, from the region's 141 and 101 lines over 3270 and 2316 cells.  M0's arm used
  one scalar, 7.8441: the blind list's measured device pitch (8.0120 / 8.0217) and the field's
  3328 / 2304 cells.
- The hypothesis: every window fitted under the loss hypothesis at every level; the gain one was never
  reached, because no loss fit refused.
- The lines taken (truth names, y / x): mean 40 / 40 at /1 to /3; at /4 mean 28, other 12 / mean 31,
  other 9; at 98/25 nyquist 23, other 7, mean 5, alias_mean 5 / nyquist 23, mean 11, other 3,
  alias_mean 3.  Both arms take the same line in every window: the terms do not enter the fit's lattice.

Where F2 places fewer than M0's arm, and why:

- At 3.92 px, one window (w38).  F2 fits y at 3.9433 px against M0's 3.9517, both the mean line, and
  finds no word.  The search is centred elsewhere: per axis at 3.9138 / 3.9128 against M0's scalar
  3.9220.  Inferred: the zoom's peak moved with the centre.
- At 98/25, eighteen windows differ: twelve placed by M0's arm only, six by F2 only.  At 2.00 px a cell
  the mean line is the sampling limit.  The rule's prior there is 1.9968 / 1.9963 px, below 2.0; M0's was
  2.0010, above it, because the blind list's measured device pitch lies 0.15 % and 0.27 % over the
  declared one.  In the windows whose true mean lies within about 1 % of 2.0, the fit takes the alias on
  the prior's side (w35 to w39: F2 1.982 px, named "other"; M0 2.016, the window's mean).  The receiver
  has no measured device pitch (the plan stores none), so this is the Nyquist level's alias meeting the
  scanner's scale: the ladder item of F10 (a ladder that avoids the Nyquist level), not the rule's.

F2 + F3:

- It places above M0's arm at every level but 98/25.  At 7.84 px it places 0.90, against the repaired
  raster's 0.88 and M0's union of three arms, 0.88.
- The median true-address mismatch falls from 0.112 to 0.082 at /1 and from 0.194 to 0.170 at /4.
- Window by window against F2, it gains 4, 6, 4, 6 and 6 and loses 1, 1, 2, 1 and 4.
- The slices it wrote: 8 or 9 lines an axis, and one joint on the column axis in 31 of 40 windows at
  /1.  No window refused its terms.  The smallest assignment margin is 0.0012 cell at /1 (0.0008 at /4),
  the median 0.11.
- The plan's F3 measurements (page 7 decoded at 2400 and 1200 dpi, the 2 ppc level, jobs per placed
  window) are decodes and not this.

Re-run (from the worktree root): the commands in `f2_arm.py`'s docstring; `f2_arm.py aggregate`
prints this table. 2026-11-26: `f2_arm.py` is a pointer; its arm and commands need the tree before
2026-11-26 (commit `b838511a`). Today the window fit looks for the cell size a sawtooth file gives
(`place_pass.lattice_prior`) and a list reaches a decode by `./confetti.py sawtooth --list`; the
file's cell size against the pitch from a window's lines is not measured on these forty windows
(`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` section 9).

## The pose's pitch from the lines and the second sign, 2026-11-21 (`f2_arm.py`, three arms)

STEP-TERMS-PLAN section 10, the rows F2 and F3, what they left: the pose's pitch taken from the window's
lines, and the second sign decided by the word pass.  A measurement on stored material: nothing was
decoded.

- What the receiver does now.  Once the fit has the window's slices, `page_steps.line_pitch_scale` reads
  one device cell per axis off every pair of the window's lines (`page_terms.device_cell`: the cells
  between two ENDs less the dots lost, against what the fit measured between them; the median over the
  pairs) and `page_steps.at_line_pitch` scales the fitted 2 x 2 per axis to that pitch times (1 + a), a
  the gauge line's slope, keeping the angle and the phase and holding the centroid of the cells the phase
  fit read where the fit put it; the existing gate judges the scaled pose, and the terms are read again
  for it (`pose.fit_window_pose`).  With no line pair nothing changes.  The second sign: a window whose
  unread signs give two hypotheses runs the whole chain on the first and, when it places nothing, on the
  second (`place_pass.run_window_pass`).
- The arms, each the receiver's own code: "F2" (no terms), "F2 + F3 own pitch" (the terms, the pitch from
  the lines switched off by patching `page_steps.line_pitch_scale` to None: F3 as 1e62b4fa built it) and
  "F2 + F3" (as built now).  Every arm runs the second-sign rule over `place_pass.window_fits`: the
  harness's word pass on each hypothesis that fits, in order, the first that places wins; a window that
  places nothing records its first fitted hypothesis.
- Code: the working tree on fd7bf5dd with this step's edits and other builders' uncommitted edits
  (`store_folds_steps.py`'s axis sign rule among them, which leaves this blind list's signs unread: it
  reads none), copied to `scratch/e049-lattice-arms/f2-lines/src_tree` before the run; the records carry
  the modules' sha256 (pose.py `3e297f36652cfc0b`, place_pass.py `8aa3f8e6822ff821`, page_steps.py
  `f01ca9dc8b9c1b65`, page_terms.py `53f3d429249639a5`, page_map.py `8e84a5a2e858b972`; page_steps.py has
  changed since in one docstring only).
- Run: 17:24:51 to 17:31:05, two processes at one thread, 738 cpu s (293 s of it the LAB geometry), a
  median 17.6 s a window, peak RSS 1.58 GB a process.  Records in `scratch/e049-lattice-arms/f2-lines/`.

| level | px a cell | M0 (3 % gate, blind mean) | F2 + F3 of 1e62b4fa (the bar) | F2 | F2 + F3 own pitch | F2 + F3 | wrong |
|---|---|---|---|---|---|---|---|
| /1 | 7.84 | 0.82 | 0.90 | 0.82 | 0.90 | 0.93 | 0 |
| /2 | 3.92 | 0.80 | 0.90 | 0.78 | 0.90 | 0.88 | 0 |
| /3 | 2.61 | 0.72 | 0.78 | 0.72 | 0.78 | 0.80 | 0 |
| /4 | 1.96 | 0.42 | 0.57 | 0.45 | 0.57 | 0.60 | 0 |
| 98/25 | 2.00 | 0.60 | 0.50 | 0.45 | 0.50 | 0.57 | 0 |

- The own-pitch arm reproduces the bar at every level (36, 36, 31, 23 and 20 windows), so the second-sign
  rule changed nothing here: no window placed under the gain hypothesis in any arm, though every window
  that failed under the loss one tried it (every window's sign is unread), and no placed address is wrong.
- The pitch from the lines places 37, 35, 32, 24 and 23 windows against the own pitch's 36, 36, 31, 23
  and 20: seven gained (w11 at /1, w37 at /3, w05 and w32 at /4, w00, w07 and w32 at 98/25) and two lost.
  w11 at /2 is a marginal window: its true-address mismatch is 0.128 under the own pitch and 0.126 under
  the lines', a line of it sits 0.010 and 0.039 cell from its assignment's rounding boundary, and the
  same window is lost by the own pitch at /1 and placed by the lines'.  w04 at /4 is a fit on the wrong
  line: its x pitch is "other" (1.947 and 1.943 px, the level's alias at 1.96 px a cell, F10's ladder
  item) under both, and the own pitch placed it with an audit residual of 0.225 against the bar's 0.25
  (true mismatch 0.171; 0.209 under the lines', no word).  So the bar at /2 is missed by w11 alone and
  met everywhere else; the form with the pitch from the lines is kept (151 windows placed against 146).
- The median true-address mismatch falls from 0.082 to 0.075 at /1, 0.089 to 0.081 at /2, 0.097 to
  0.088 at /3 and 0.170 to 0.163 at /4, and rises from 0.166 to 0.170 at 98/25.
- The scaling the lines applied: a median of 0.09 to 0.13 % on y and 0.13 to 0.16 % on x by level, at
  most 0.56 %; no window's scaled pose left the gate and none refused its terms.  Against the window's
  true mean pitch (the LAB geometry's affine), the median error falls on x from 0.18 to 0.21 % to 0.03 to
  0.09 % at every level and on y from 0.30 and 0.26 % to 0.11 and 0.10 % at /4 and 98/25; on y at /1 to
  /3 it stays at 0.05 to 0.06 %.  The smallest assignment margin of a window rises, its median from
  0.113 to 0.175 cell at /1.
- A variant was measured first and dropped: the phase fitted again on the scaled 2 x 2 instead of the
  centroid held.  It placed 0.90, 0.85, 0.78, 0.57 and 0.55 (36, 34, 31, 23 and 22; run 17:12 to 17:18,
  746 cpu s, records and its `src_tree` in `scratch/e049-lattice-arms/f2-lines-refit/`), with the same
  scaled pitch.  It lost w06 and w07 at /1, which the fit's phase places: on w06 the second phase fit
  moved the x origin by 3.9 px, half a cell, and on both every column line then sat within 0.15 cell of
  its rounding boundary (the smallest 0.007 and 0.004), and the word pass found nothing.

Re-run (from the worktree root): the commands in `f2_arm.py`'s docstring with `F2_ARM_OUT=f2-lines`;
`f2_arm.py aggregate` prints this table. 2026-11-26: on the tree before 2026-11-26 (commit
`b838511a`) only, as above.
