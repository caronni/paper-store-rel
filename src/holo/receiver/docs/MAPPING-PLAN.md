# MAPPING-PLAN: the mapping in holo3

This plan executes
`docs/COMPOSITE-POSE-DESIGN.md`, the owner's design of 2026-08-22, in
`src/holo/receiver`. That
design ruled its WHERE on the receiver that was retired on 2026-09-05, and
it says that any revival re-rules the WHERE against holo3. This is that
revival.

The owner's order, 2026-11-13: "i'm still looking for an unified, elegant,
'simple' solution that then everyone uses, and uses well, without kludgeing
or specialcasing something. but i guess fixing that means deeply
understanding the designs, the design gaps, and the diverging
implementations and how to fix them."

The owner's orders of 2026-11-14, in the order he gave them:

- On what this phase is: "nothing 'new' just yet, no coodinate fixes just
  yet, "just" equivalency?" It is: every step so far moved code and no
  result.
- "you can do the measurements on available contents in scratch and
  ~/src/evidence (you'll see how to unpack, and you will find out how to
  generate their ground truths ... it's not hard and should be documented
  in evidence or docs about evidence in our tree) to prepare for the
  better mapping changes, the discontinuity handlings, and the scale free
  work that will come later."
- "for now, once you are happy with getting all the coordinate
  translation pieces covered by our new model, you can also start fixing
  bugs that we discovered in the existing systems."
- "measurements you do are not experiments. they are ... measurements.
  experiments are for paper roundtrips etc. (be they old or new tech,
  mainly for new tech) not for evaulation of past content."
- On snapshots written before the aperture's centre was fixed: "Don't
  worry about old snapshots."

Ground rules, as in `PAGE-FIELD-PLAN.md`: holo3 style (no fallbacks, no
third path, tests as the spec). The receiver's fast lane is green at every
commit. The slow lane runs when a step is offered for merging (section 3).
A decode of real material is a measurement: it runs on the material in
scratch and in the evidence archive, by the owner's word above, and is
recorded under `measure/`, never as an experiment.

---

## 0. The model

The design's section 3, in letters that can be typed:

```
v  = u + D(u) + D_p(u)       (a) the print: all planes, then plane p        page
x  = J_w * v + o_w           (b) the pose of window w                       native pixels
x' = x + S(x) + S_c(x)       (c) the scanner: all channels, then channel c  native pixels
y  = (x' + 1/2) / s - 1/2    L   the level                                  level pixels
```

`u` is the centre of a cell on the page. The sample point of plane `p` in
channel `c` is `y`. With `D`, `D_p`, `S` and `S_c` at zero this is the pose
alone. The design calls that identity its null proof.

What differs from the design's own formula, and where the design already
says it:

- **`D`, the print's part common to all planes.** Design section 4.1:
  "Differential first, common optional. ... the slot exists, the solver
  fills it only under that condition". The design wrote one field `F_p`
  with an optional plane-common component. Here the plane-common part has
  its own letter. Its first measured content is a print route's dropped
  dot lines: along one axis `D(n) = -k(n)`, where `k(n)` counts the lines
  left out before line `n`. In general `D` along an axis is a sorted list
  of steps.
- **`S`, the scanner's part common to all channels.** The design's row (c)
  lists per-channel offsets and also scale and transport steps. Here the
  common part has its own letter too. Its measured content is sensor
  joints and the carriage curve.
- **Keys.** The design keys (c) by scanner and asks for a scanner identity
  on the capture. The owner admits no scanner identifiers (2026-11-13). So
  `S` is keyed by capture and `S_c` by capture and channel.
- **`D_p` is translation only.** The design's (a) carried a local affine
  per tile. `docs/PAGE-FIELD-DESIGN.md` built `D_p` as a translation on the
  tile grid, read per cell, and rules that its gradient is the only
  per-plane Jacobian.

One convention keeps the split unique: what is affine over a window belongs
to that window's pose. The design's table in section 5 says the same for
one capture: a plane-common part goes to (b).

Built today: `D_p` (`PlaneField`), `J_w` and `o_w` (`Placement`), and `L`.
Not built: `D`, `S` and `S_c`. Since step 3 the mapping in this form is
one function, `page_map.to_pixels`; not every reader goes through it yet
(section 4).

---

## 1. What the design asks, and what holo3 has

Read first-hand on 2026-11-13, at the tree before any step (commit
`b51c5711`); section 4 records what the steps have changed since.
"Design" is `docs/COMPOSITE-POSE-DESIGN.md`. "Field design" is
`docs/PAGE-FIELD-DESIGN.md`.

| # | The design asks | holo3 today |
|---|---|---|
| 1 | One mapping (the design's "composite pose"). "every reader of raw pixels goes through it and nothing else" (section 1). "One module owns the composite; nothing else computes logical→raster" (section 7). | Not one. A pose is spelled in six forms (section 2). `lib/page_map.py` is the one door for applying a page field. Readers that apply no field build their points themselves, and the field design names that as an allowed category (its invariant on the one mapping, amended 2026-09-08). |
| 2 | "Introduce all three with identity defaults first; the composite then equals today's pose exactly, which is the acceptance gate" (section 1). | The page field came in on its own, with the colour lane's base arm as its null. No mapping with identity defaults had been introduced, and no test pins a reader's sample points. |
| 3 | (a) a field per plane over the page, in printed dots (sections 2 and 4.1). | Built: `PlaneField(page, plane)` (`data.py:250-282`). |
| 4 | (a) "common optional ... the slot exists" (section 4.1). | No slot. The field's zero follows the pose's ink. Nothing holds a part of the print common to all planes. |
| 5 | (b) "ONE implementation (the four inline re-expansions collapse, the duplicated page→scan hint affine collapses)" (section 4.2; build steps 1 and 2). | Not collapsed. Section 2 lists the forms and the sites. |
| 6 | (b) "becomes a WRITER target: plane-common residuals from any reader refine it" (section 4.2). | Refused by measurement on 2026-08-23 for correlation offsets: 5 certificates lost (design section 6). Only the refinements write poses, on their own held-out gates. That stands. |
| 7 | (c) a scanner term per channel over the platen (the design's scanner field), with a scanner identity on the capture (section 4.3). | Not built. The field design says "Revisit only for yield". The capture carries no scanner identity. |
| 8 | L, the level rescale: exact, a coordinate convention outside the mapping (section 2). | Built: `lib/geometry.rescale_pixels`, exact fractions. One exception until 2026-11-14: placement truncated the scale to a whole number (`plugins/place.py:285` at `b51c5711`). Since then it reads the level's exact scale (section 4, the exact scale). |
| 9 | The table of what one capture can tell apart; "on a single capture the (a) differential is (a)+(c) mixed and must be labelled so" (section 5). | Not labelled. The page field holds both. `analyzer/README.md` says so for carried fields only. |
| 10 | Writers: every reader reports its residual in its own frame, and a service attributes it (section 6). | In part. `fields.collect` gathers raw rows per capture, tile and plane, and the field solve attributes them: a field per plane, and one translation per window that it publishes to nobody. No reader reports to a pose. |
| 11 | The service: `points_for(capture, lane, window, plane, cells_local)` returns level pixels; identity fields short-circuit (section 7). | No such function. Section 2 lists what stands in its place. |
| 12 | The gate for the collapsing steps: "BYTE-IDENTICAL outputs on the archived corpus" (section 8). | The receiver's null test compares the payload checksum of its two simulations and the counts of jobs, poses and certificates per plugin (`retirement_docs-2026-09/DELETION-LOG.md:56`; the slow lane). Nothing compares sample points. Section 3 adds that. |
| 13 | A seam inventory (Appendix A). | It lists the retired receiver. Section 2 is the same table for holo3. |
| 14 | "the field lookups are O(tiles) per window, not O(cells)" (section 7). | Changed by ruling: the field is evaluated per cell, because it turns by up to 0.28 dot per tile (field design, section 1). |

---

## 2. The seam inventory for holo3

The design's Appendix A, redone for holo3 on 2026-11-13, at the tree
before any step. Where a step has since resolved an item, the item says
so. Four readers
listed every place that maps between cells and pixels, in either
direction, that converts one form of a pose into another, or that samples
the raster at computed points: 153 rows. A checker opened every row: 138
stood as written, 15 had a field corrected, and 29 further sites were
added. The lead read the functions that make sample points himself.
Paths are under `src/holo/receiver/` unless they start with `analyzer/`
or `measure/`.
Line numbers are those of commit `b51c5711`, the tree before any step.
Where a step has moved the code since, the rows of 2.1 and the items of
2.3 name its home today; the consumers of 2.2 stand as at `b51c5711`, and
section 4 records what each step moved.

### 2.1 One pose in six forms

A pose is fitted once and then spelled in six forms. All six are "cells
times a 2 x 2, plus an origin". They differ in which cells, which pixels,
and where the half cell sits.

| Form | Cells | Pixels | Half cell | Where |
|---|---|---|---|---|
| R1, placement's pose | window-local | level, relative to the crop | in the origin: the phase runs from 0.5 to 1.5 | `plugins/pose.py` `Pose`; built at `:567-576`. Since step 1a the type is `lib/page_map.Pose` |
| R2, the native affine | page, by edge | native | not in it: every reader adds 0.5 | `Placement.native_affine`; written at `plugins/place.py:404-416` |
| R3, the colour window's affine | window-local | level | in the offset | `RegionWindow.affine`, `plugins/color_region.py:661-673`; `page_linear` rides beside it. Since step 1b built in `color_region.region_window` by `page_map.from_level`; since step 3b carried as `RegionWindow.pose`, a `page_map.Pose` |
| R4, K refinement's pose | page axes, from the smallest page cell of the evidence | level | in the origin | `refine.LocalPose` from `plugins/refine.py:421-438`. Since steps 1a and 1b a `page_map.Pose`, built since 2026-11-24 in `refine.placement_segment` (before, `refine.local_segment`, removed that day) by `page_map.from_native` |
| R5, colour refinement's pose | window-local | level | in the origin | `plugins/color_refine.py:178-188`, from R3. Since step 1a a `page_map.Pose`; since step 3b it starts from `RegionWindow.pose` (`color_refine.window_pose` is gone) |
| R6, K's sample points | page | level | added in the function | `plugins/calibrate.py:172-181` |

Two point functions with identical arithmetic already exist:
`color_region_anchor.pose_points` and `refine.LocalPose.points`. A test
pins them equal to the bit. Placement's `Pose` has no point function.
Since step 1a there is one, `page_map.cell_points`, and placement's pose
uses it too. Since step 3b `color_region_anchor.pose_points` is gone; the
tie it held is now that `page_map.to_pixels` with no shift is the pose's
own points
(`test_h3_plugins_color.test_a_window_s_pose_holds_the_composer_s_terms`).

### 2.2 Every consumer

| Consumer | Direction | Form | Field applied | Sites |
|---|---|---|---|---|
| Survey and its pitch vote | none: before any pose | none | no | `plugins/survey.py` |
| Level rasters | conversion | the level rule | no | `plugins/intake.py:94-108`, `lib/decimate.py` |
| Placement: phase fit | cell to pixel | R1, inline | no, and no hook | `plugins/pose.py:475` |
| Placement: window sampling | cell to pixel | R1, inline | no; an unused `offsets_px` | `plugins/pose.py:601-625` |
| Placement: its own refinement | cell to pixel | R1 with candidates, inline, three times | no, and no hook | `plugins/pose.py:704-715`, `:760-775`, `:787-811` |
| Address by word, by correlation, by chain | none: works on sampled bits | the address | no | `plugins/words.py`, `plugins/cold.py`, `plugins/place.py:550-580` |
| Placement writes the native affine | conversion | R1 to R2 | no | `plugins/place.py:404-416` |
| Chain prediction | pixel to cell | R2 of an anchor | no | `plugins/place.py:419-442` |
| Regional seed | pixel to cell | R2 inverted at points of the region frame | no | `plugins/place.py:502-547` |
| Contradiction alarm | pixel to cell | R2 inverted at points of the region frame | no | `plugins/contradiction.py:56-127` |
| Done gate for unplaced windows | pixel to cell | R2 inverted at points of the region frame | no | `plugins/tiles.py:682-712` |
| K evidence read | cell to pixel | R6 | no; an unused `offsets_px` | `plugins/calibrate.py:402-418` |
| K refinement | cell to pixel, and back | R2 to R4, candidates, R4 to R2 | no; an unused `offsets_px` | `plugins/refine.py:421-473`, `:476-595` |
| Plane-as-K | cell to pixel | R3 | yes, through `page_map`, plus a sweep along x | `plugins/plane_k.py:295-311`, `:375-528` |
| Colour lane, base arm | cell to pixel | R3 | no, by design | `plugins/color_region.py:463-490` |
| Colour lane, corrected arm | cell to pixel | R3 | yes, through `page_map.raster_points` | `plugins/color_region_anchor.py:120-165` |
| Colour refinement | cell to pixel, and back | R3 to R5, candidates, R5 to R2 | yes, as a shift of the local cells | `plugins/color_refine.py:178-243` |
| Swim | cell to pixel | R3 | yes: the field as a hint, plus its own affine per plane | `plugins/swim.py:367-510` |
| Field collector | cell to pixel | R3 | no: it measures the field; a grid of trial offsets through `page_map.raster_point_grid` | `plugins/fields_collect.py:131-199` |
| Local and uplift tile reads | cell to pixel | R3, through the lane's readers | as the lane | `plugins/local_ctx.py:525-571`, `plugins/uplift.py:244-293` |
| The field's own door | cell to pixel | `page_linear` | it is the field | `lib/page_map.py:61-91` |
| Pixel to page cell through the field | pixel to cell | not built | not built | `lib/page_map.py:24-31` |
| Analyzer reads | cell to pixel | R6, by calling the receiver; its own "form A" for a field | yes: the field as one fitted affine per owning window | `analyzer/sample.py:198-273`, `:515-587`; `analyzer/arms.py:260-315` |
| Diagnostics pane | cell to pixel | R2 inline for one wash; the plan's grid for outlines | no | `diag/panes.py:405-445`, `:487-514` |
| Fixtures and instruments | conversion | a stated R2 through the one sanctioned door | no | `tests/_h3_fixture_geometry.py`; about ten live files under `measure/` spell their own |

### 2.3 The same thing, done several ways

1. **A cell's centre in pixels.** Three spellings: R6, R4 and R3. They are
   equal in exact arithmetic and pinned to 1e-9 px. In floats about a third
   of the points differ in the last bits, by up to 3.6e-12 px. RESOLVED by
   step 1b for two of them: R4 and R3 are one formula,
   `page_map.from_level`. R6 keeps its own.
2. **The pose record.** `pose.Pose` and `refine.LocalPose` have the same
   five fields. Only the second has a point function. RESOLVED by step 1a:
   one `lib/page_map.Pose`.
3. **A candidate pose** (a rotation about the origin, plus a translation
   scaled by the unturned 2 x 2). Four spellings: three inline in
   `plugins/pose.py`, and `refine.pose_candidate`. RESOLVED by step 1a
   for three of them: `Pose.moved`. The batched scan keeps its own.
4. **A pose back to the native affine.** Three spellings:
   `place.page_affine_terms`, `refine.native_terms`,
   `color_refine.revised_native_affine`. The first truncates the scale;
   the other two use the exact fraction. RESOLVED by step 1b for
   the other two: both call `page_map.to_native`. RESOLVED by step 7 for
   placement's: `place.page_affine_terms` is gone and placement calls
   `to_native`. Since the exact scale (section 4) the scale it passes is
   the level's own.
5. **The quarter turn.** `pose.rotation_affine` and
   `geometry.rotated_points` are pinned equal. `np.rot90` on arrays in
   `pose`, `words` and `cold` is equal by derivation only. The chain
   prediction recovers the turn from a 2 x 2 instead of carrying it.
   RESOLVED by steps 0 and 2: a tie pins `np.rot90` to `rotated_points`,
   and the two coded views sit side by side in `lib/geometry.py`. The
   chain prediction is not a copy: it finds a turn that is not known
   before it.
6. **Window-local cells to page cells.** Four copies:
   `calibrate.window_page_cells`, `color_region.region_window`,
   `place_pass._address_coverage`, and `pose.fragment_reference_sites`
   through `np.rot90`. (The inventory first named the analyzer here. The
   analyzer has no copy: it calls `calibrate.window_page_cells`.)
   RESOLVED by step 2: `page_map.CellFrame.on_page`.
7. **Applying the page field.** `page_map.raster_points` on finished
   points; the colour refinement's shift of the local cells before the
   pose; the analyzer's fitted affine per owning window.
8. **Level and native.** `geometry.rescale_pixels` is exact. A float copy
   in `lib/decimate.py` and `intake.level_centres` have no caller in
   production. `place_pass.support_pixels` uses the truncated scale.
   RESOLVED: the float copy is gone since step 5; `intake.level_centres`
   and its one caller are gone, and `support_pixels` takes the native
   pixel under a level pixel from `geometry.native_pixel_at_level_centre`
   at the exact scale, since the exact scale (section 4).
9. **A region cell as a native point.** The regional seed, the done gate and
   the contradiction alarm take a native pixel index as a corner. That is
   half a native pixel from the convention every affine uses. RESOLVED
   2026-11-14: `page_map.region_to_native` (the end of section 4).
10. **Pixel to page.** Three sites invert R2 with no field. Applying an
    affine to points is spelled in `geometry.apply_affine` and inline.
11. **The aperture.** The number 0.7 is declared three times. Its pitch
    comes from six pools. Its filter is spelled in `calibrate` and in
    `color_region_anchor`, with a copy in the analyzer. RESOLVED 2026-11-14 for the
    declaration and for the centre: `lib/aperture.py` (the end of section
    4). The pitch is the owner's question there.
12. **A point off the raster.** K refuses the window. The colour lane's
    corrected arm drops the region's arm. The base arm, the swim and the
    collector do not test.
13. **A pose's pitch.** Three definitions. `Placement.pitch_px` is set at
    birth and is stale after a refinement. RESOLVED 2026-11-14:
    `page_map.pitch_of` and `native_pitch_px` (the end of section 4).
14. **The dtype of a sample.** `features_at` passes through float32. The
    base arm, the colour refinement and the swim read float64. RESOLVED
    2026-11-14: `features_at` reads through `sample_plane` into float64,
    and the field is read at the cell's centre (the end of section 4).

### 2.4 What holo3 already has of the design's build steps

- **Step 1, one point function.** In part. Two identical point functions
  exist and neither is placement's. No inline per-plane expansion is left:
  the old fourth one became `page_map.raster_points`. Since this plan's
  steps 1a and 1b: one type, one point function and one pair of
  conversions, with `calibrate.scan_points_yx` (K's sample points) and
  placement's conversion still outside (section 4).
- **Step 2, one quarter turn and one hint affine.** The turn is pinned but
  not single. The old pair of hint affines is gone: an anchor's native
  affine is the hint. Since this plan's step 2 the turn has one home.
- **Step 3, the mapping with identity fields.** Since this plan's step
  3, `page_map.to_pixels`, whose two shifts default to none; K's reads,
  placement's batched candidate scan and the field's second form are not
  on it yet (section 4) (AMENDED 2026-11-21, STEP-TERMS-PLAN F0: the
  batched candidate scan is on it; K's reads and the second form remain). Its parts
  existed before it: `page_map` as the one door for the page field,
  exact level conversion, and one sanctioned door for poses in fixtures
  (`tests/_h3_fixture_geometry.py`, guarded by `tests/test_h3_hygiene.py`).
- **The scanner term** (the design's scanner field). Nothing: no term per
  channel, no scanner identity.

---

## 3. The gate

The design's gate for steps that change nothing is byte-identical outputs.
holo3 has the tool for it already.

- **G1, outputs.** `tests/_h3_decode_diff.py` compares the decode records
  that two trees' slow lanes leave in their fixture caches. A record at one
  worker must be identical in status, payload checksum, certificate
  signature and attempt outcomes. Each side runs
  `HOLO3_RUN_SLOW_TESTS=1 HOLO3_RUN_ORACLE_SWEEPS=1` with its own
  `HOLO3_FIXTURE_CACHE`. The tool asks to be calibrated first: one tree
  against itself must read identical.
- **G2, points.** `tests/test_h3_plugins_sampling_geometry.py` ties R6, R4
  and R3 together to 1e-9 px at four turns and six scales, with planted
  half-cell slips as the negative. Added by step 0
  (`tests/test_h3_mapping_ties.py`, section 4), all but the last: the same
  tie for placement's R1 through `page_affine_terms`; the chain
  prediction's round trip; `np.rot90` against `rotated_points`; the colour
  refinement's round trip; `raster_points` against the local-cell shift;
  the analyzer's points against the colour lane's.
- **G3, the fast lane** at every commit.

Not in the gate without the owner's go: a replay on the archived facts of
a real sheet.

**G1 on steps 6 and 7, 2026-11-14.** The slow lane on `4f8927dc` with a
fresh cache took 4 minutes: 2,710 passed, 2 failed. The three sweep
modules that hold the remaining decodes (`test_h3_e2e_modes.py`,
`test_h3_e2e_sims.py`, `test_h3_multires.py`) and the two end-to-end
modules named above took 5 minutes more: 75 passed. `_h3_decode_diff`
against the cache of the unchanged tree: 46 records on both sides, 46
identical. The 15 decodes with one worker agree in status, payload,
certificate signature and attempt outcomes, K and colour alike; the 31
pooled ones in status, payload and the bits of the certificates both
sides hold. So the two steps that move last bits changed no simulated
decode.

The two failures are not this plan's. One is the instrument-import
check. The other is a measured pin that is flaky on the unchanged tree:
`test_h3_e2e_cmy.py::test_the_offset_pages_field_holds_c_at_zero_and_moves_m_and_y_from_c`
rounds the mean error of the simulated offset page's field to half
dots. Sampled with a fresh cache each time, the Y plane's mean error in
y was -0.23 dots with a spread of 0.04 over 9 runs of the unchanged
tree, and -0.21 with 0.04 over 8 runs of this one. The pin rounds at
-0.25. It flipped in 3 of the 9 and in 2 of the 8. The test fails on
main about one run in three on this machine; its own text says the
field moves between runs with 8 workers. Fixed on this branch on
2026-11-14 as a commit of its own: the pin reads whole dots, with these
numbers in the test module's ledger.

**Steps 6 and 7 on real captures, 2026-11-14** (`measure/mapping_ab`,
its README has the tables). At one worker the receiver is deterministic
on these captures: two runs of one tree agree in every certificate,
route, native affine and job count. There the tree before the two steps
and the tree after them give the same decode on the K page at 540 dpi,
on the K page at 600 dpi, on the colour sheet at 600 dpi and on the K
strips at 2400 dpi: every certificate, every route and every plugin's
job count equal (1,194 K refinements on the strips), native affines
moved by at most 7.5e-12 px, refined placements included, page fields
equal to 8.4e-14 dots. At eight workers all five cases agree in
status, payload, the bits of shared certificates and every address, and
what differs (refined placements, routes, certificates near the close)
differs as it does between two runs of one tree. So the two steps
changed last bits and nothing else, on simulated and on real material.
One worker is the instrument for the fixes that follow: a difference
there is the tree's. It costs 6 to 12 minutes per case where eight
workers take half a minute to four.

**Beside the gate, on real captures** (the owner, 2026-11-14: "you can do
the measurements on available contents in scratch and ~/src/evidence"):
`measure/mapping_ab` decodes the same captures with the tree before and
the tree after a step and compares what came out: status, payload,
certificates, placements with their native affines, page fields. Its
README has the cases, the commands and the results. Two facts from its
baseline of 2026-11-14 at `29017a2f` decide how a comparison is read:

- Two runs of one tree do not agree in everything. With 8 workers the
  order of jobs is not fixed. Which certificates exist near the close
  differs by a few tiles; a refined placement's native affine differs in
  6 of 140 cases, by up to 1.75 px; a page field by up to 0.08 dots.
- A placement on the chain, word or correlation route had a
  bit-identical native affine in both runs, in all 839 cases. So a
  shift there is the tree's doing, and a last-bit step is read there.
  Since step 7 every placement's offset terms differ from the base
  tree's by last bits, on every route: a shift of up to about 1.2e-10
  native px on a placement that kept its route is that step, and
  anything above it is a finding.

**How often each runs** (the owner, 2026-11-13: "the fast lane at every
commit is fine. the slow lane, if there is a reason for it (merge). the
other very very slow things: think it through, understand what they are
testing and what their runtime is, and rather not run them."):

- G3 at every commit. On this machine it takes 36 s.
- G2 is part of the fast lane.
- G1 once per step that is offered for merging, on the slow lane only.
- The oracle sweeps are not run as a lane. Two of their modules test what
  this plan touches from end to end: `tests/test_h3_e2e_rotations.py`
  (decodes at all four turns) and `tests/test_h3_e2e_field_frame.py` (the
  page field under the turns). Those two run with G1, and nothing else of
  the sweeps.

**Baseline of the unchanged tree, 2026-11-13.** One run of the slow lane
with the sweeps, cold: 9 min 58 s, 2,632 passed, 2 failed. Its fixture
cache is the base side for G1.
The tool was calibrated when it was built. The two
failures are not this plan's:

- `tests/test_h3_hygiene.py`, the check that every import of an
  instrument under `measure/` resolves, fails on
  `measure/evidence_regen/clean_decode_e018b.py`, which imports
  `gen_e018b` from `experiments/018b-payload-sheet` by putting that folder
  on the path. The check does not follow that. It fails in the fast lane
  too: 2,253 passed, 1 failed. Closed 2026-11-24 (the owner: "do it"): the
  check carries a declared per-driver table of extra resolution roots
  (`DRIVER_EXTRA_ROOTS` in test_h3_hygiene.py) with that driver's row; it
  passes, in the slow lane where the measure/ sweeps live since the same
  day's diet (SUITE-AUDIT-2026-11.md, sections 0 and 9).
- `tests/test_h3_planek_existence.py`, sweeps only: the test's stand-in
  for the store lacks `union_generation`, which
  `plugins/local_ctx.py:728` reads. Closed 2026-11-24: the stand-in gained
  `union_generation` and `tile_lane_generation` (both 0, the Store's
  never-bumped counter); the id passes alone with both flags.

---

## 4. The steps

The design's section 8, re-ruled for holo3. Steps 0 to 5 change no result.
G3 and G2 guard every commit, and G1 proves a step when it is offered for
merging.

0. **The gate.** DONE 2026-11-13. The missing ties of G2 are
   `tests/test_h3_mapping_ties.py`: 95 tests, 4 s, no production code.
   - Placement's pose through `page_affine_terms` equals K's sample
     points (`calibrate.scan_points_yx`): largest difference 6.8e-13 px.
   - The chain prediction returns the turn and the page origin that went
     in, exactly.
   - `np.rot90` has the index sense of `rotated_points`, exactly.
   - The colour refinement's round trip returns the native affine: to the
     bit at whole scales.
   - The page field's two spellings agree: 2.3e-13 px.
   - The native affine, inverted, returns the cells' centres: 1.7e-13
     cell.
   - The level's rule is stated on its own side: a level pixel's centre
     sits at native `s(j + 1/2) - 1/2`.
   Each tie covers the four turns and the scales 1, 2 and 4, on a
   window of 40 by 64 cells with a pose turned 0.7 degrees and unequal
   pitches. Each has a negative: a half-cell slip, a wrong turn, swapped
   axes or a dropped scale must break it. A reviewer patched production
   in memory with nine such mutations; the ties caught seven, and the
   level-rule tie was added for the other two. Not covered: fractional
   scales through `page_affine_terms`, which takes a whole number; and the
   analyzer's points, which are tied through `calibrate.scan_points_yx`,
   the function it calls. G1's base cache exists (section 3).
1. **One home for the pose's arithmetic.** In two parts.
   - **1a, one type for "cells to pixels".** Today there are `pose.Pose`
     with no point function, `refine.LocalPose` with one,
     `color_region_anchor.pose_points` on a bare tuple of six, and four
     spellings of a candidate pose. After: one frozen type in `lib/`, used
     by placement, both refinements and the colour readers. It holds an
     origin, which is the pixel of cell (0, 0)'s centre, and a 2 x 2 in
     pixels per cell. It has three things: `points(cells)`, which is cells
     times the 2 x 2 plus the origin; `moved(angle, du, dv)`, which is a
     candidate; and the pitch and angle read off the 2 x 2. All of today's
     spellings use this same arithmetic, so every point stays identical to
     the bit. The phase fit keeps its own line: it runs before an origin
     exists. This removes items 2 and 3 of section 2.3.

     DONE 2026-11-13: `lib/composite.py`, 76 lines, with `Pose` (`points`,
     `moved`), `rotation` and `cell_points`. `refine.LocalPose`,
     `refine.pose_candidate` and `pose._rotation_2x2` are gone; four
     plugins lost 77 lines net. Proof that no point moved: the builder
     saved the raw bytes of every result before the change (points, poses,
     candidates over the refinements' own grids, the coordinates handed to
     the sampler) and compared them after it: 0 of 44,709 entries differ,
     974 MB compared. A reviewer compared every changed expression
     operation by operation and found no change in arithmetic. The fast
     lane's counts are unchanged. Left as they are: the batched candidate
     scan keeps its factored spelling and shares only the rotation; the
     pitch and the angle are still stored fields, and reading them off the
     2 x 2 belongs to the step that owns item 13.
   - **1b, one pair of conversions with the native affine.** A pose's
     cells sit on the page by a quarter turn and a whole-cell offset: none
     for page cells, a corner cell for K's refinement, the window's turn
     and page origin for its local cells. With that written as one small
     record, each direction is one formula. From the native affine at a
     level, with linear part `L` and constant `c`: the 2 x 2 is `L @ R`
     and the origin is `L @ (t0 + 1/2) + c`. Back: `L = J @ R^-1` and
     `c = origin - L @ (t0 + 1/2)`. Four functions are that formula
     already and move without changing a bit: `refine.local_segment`,
     `color_region.region_window`, `refine.native_terms` and
     `color_refine.revised_native_affine`. This removes two of the three
     spellings of item 1 (R4 and R3) and two of the three of item 4
     (`refine.native_terms`, `color_refine.revised_native_affine`). Item
     6, the whole-cell mapping from a window's local cells to page cells,
     is not touched: its four copies stand.

     Two spellings are not that formula. `calibrate.scan_points_yx` adds
     the half cell before the product. `place.page_affine_terms`
     subtracts in two steps and takes a truncated scale. Bringing
     them over moves last bits, so they wait for the steps that move
     results.

     DONE 2026-11-13: `lib/composite.py` grows from 76 to 183 lines, with
     `CellFrame` (the turn and the whole-cell offset, made by
     `page_cells(corner)` or `window_cells(turn, translation,
     page_origin)`), `level_affine`, `from_level`, `from_native` and
     `to_native`. The four functions keep their names and signatures and
     call these. Proof that no bit moved: the builder saved the raw bytes
     of the four functions' results on the tree of step 1a and compared
     them after the change: 0 of 10,008 entries differ (`local_segment`
     96, `native_terms` 408, `region_window` 1,728,
     `revised_native_affine` 7,776). A reviewer retyped the four old
     bodies from the commit and compared them with the new functions on
     inputs of its own: 0 of 17,820 entries differ. The reviewer also
     compared every expression operation by operation and found no change
     in arithmetic. The fast lane's counts are unchanged.

     Three spellings were kept on purpose, because each can move a last
     bit or the sign of a zero:
     - Page cells take no product by the identity: `CellFrame.turn` is
       `None` for them. A product by `np.eye(2)` turns a -0.0 term into
       +0.0. Planted, the identity made 16 entries differ.
     - The half cell is added to the offset before the product,
       `L @ (t0 + 1/2)`. Planted, `L @ t0 + L @ 1/2` made 1,152 of 9,120
       entries differ.
     - The inverse of the turn stays `np.linalg.inv`. On this machine its
       bytes equal the transpose's in every product (planted, 0 entries
       differ), so no test here can tell the two apart. Adopting the
       transpose is a change to measure on a machine whose products keep
       the sign of a zero.

     Left as they are: `region_window` computes a pose's pitch and angle
     and discards them, and its `pitch_px` is still the stale one of item
     13; the read-off of pitch and angle from a 2 x 2 is spelled three
     times (`from_level`, `Pose.moved`, `color_refine.window_pose`);
     `RegionWindow.affine`, a bare tuple of six, and the `Pose` it is
     built from are two forms of one thing; the corner of K's evidence is
     spelled in both `local_segment` and `native_terms`; and the turn
     reaches `lib/` as a matrix from `pose.rotation_affine` until step 2.
2. **One quarter turn, and one way from a window's cells to page cells.**
   Items 5 and 6 of section 2.3. The turn has three views: on arrays
   (`np.rot90`), on whole cells (`geometry.rotated_points`) and as a
   matrix with a translation (`pose.rotation_affine`). Tests tie each to
   the next. After: the two coded views sit side by side in
   `lib/geometry.py`, and no plugin holds one. `CellFrame` (step 1b) is
   built from the turn's index, the window's shape and its page origin.
   It gives both forms of that one fact: whole page cells for whole
   cells, and the matrix and offset that the conversions use. "Turn the
   local cells, add the page origin, keep what is on the page" is
   spelled four times today: `calibrate.window_page_cells`,
   `color_region.region_window`, `place_pass` and, through an index
   array, `pose.fragment_reference_sites`. After: one function. Every
   result stays identical to the bit.

   Two things stay, because they are not copies. The address searches
   turn whole arrays with `np.rot90`: that is the array view itself. The
   chain prediction finds a new window's turn from an anchor's affine:
   that turn is not known before it.

   DONE 2026-11-13. `rotation_affine` sits beside `rotated_points` in
   `lib/geometry.py`, spelled as before, and `plugins/pose.py` has none.
   `CellFrame` is built from whole numbers: `window_cells(rot_k, shape,
   page_origin)` or `page_cells(corner)`. It gives R and t0 as floats
   (`turn_matrix`, `offset_cells`), and whole page cells for whole cells
   (`page_cells_of`); `on_page` keeps the cells that lie on the page.
   All four sites call `on_page`. `calibrate.window_page_cells` keeps
   its name and signature, because the store, the analyzer and
   instruments call it. `color_region.region_window` builds one
   `CellFrame` for its cells, its pose and its stored turn.
   `pose.fragment_reference_sites` is 9 lines where it had 22, with no
   index array. `lib/` grew by 62 lines and the plugins shrank by 46.

   Proof that no bit moved: the builder compared the raw bytes, types,
   dtypes, shapes, strides and flags of eleven functions' results before
   and after: 0 of 34,022 entries differ. A reviewer retyped the old
   bodies from the commit and compared them with the new functions on
   harder inputs of its own: 0 of 51,346 entries differ. Both
   comparisons were run again after the review's changes, with the same
   counts. Planted errors were caught: two turns swapped, the origin
   added before the turn, an integer identity, a +0.0 where
   `-np.eye(2)` has -0.0, `<=` at the page's far edge, a split half
   cell. The fast lane has its counts plus 12 new tests: `CellFrame`'s
   two forms agree at four turns, a wrong turn breaks that, and
   `CellFrame.page_cells(corner)` returns the page cells K refinement was
   given.

   Three things a caller could notice, and none does:
   - `CellFrame.window_cells` reduces `rot_k` modulo 4 once. The three
     old whole-cell sites passed it unreduced to `rotated_points`, which
     reads anything but 0, 1 and 2 as 3. Every producer of a placement's
     turn emits 0 to 3 (the word candidates, the cold search, the chain
     prediction).
   - With no overlap with the page, the old `fragment_reference_sites`
     returned one empty array twice. The new one returns two. Neither
     caller reads them then.
   - `fragment_reference_sites` is slower: 1.4 ms where it took 0.26 ms,
     on a full window of 200 by 200 cells. It runs once or twice per
     placed window.

   Left as they are: `page_cells_of` has no caller yet for page cells
   counted from a corner (it gets one when K's reads take a
   displacement); the corner of K's
   evidence is still spelled in both `refine.local_segment` and
   `refine.native_terms`; `pose.overlap_slices` now serves the score
   memo alone.
3. **The mapping in the model's own form.** The model says: displace the
   cell, apply the pose, displace the pixel. As code that is one
   function:

       to_pixels(pose, cells, shift_cells, shift_px)
           = pose.points(cells + shift_cells) + shift_px

   `shift_cells` is the print's part: a displacement along the page
   axes, in printed dots, turned into the pose's own cells by
   `CellFrame`'s quarter turn.
   Today that displacement is the page field of one plane. `D` is a
   second term of the same sum, and has no code until it has an
   estimator. `shift_px` is a displacement of the finished points, the
   form a scanner term has. Nothing computes one; the `offsets_px`
   doors of `pose.sample_segment`, `refine.sample_at` and the K reads
   are that argument, and an instrument under `measure/` uses the K
   one. The home is `lib/page_map`, which `docs/PAGE-FIELD-DESIGN.md`
   section 2.8 and its invariant I7 name "the mapping" (section 5).

   Today the page field is applied in two forms (item 7). The colour
   refinement shifts the cell before the pose. That is the model's form,
   and the only one that holds for a candidate pose. The colour lane,
   plane-as-K, the swim and the collector add the field to finished
   points through a second 2 x 2, `page_linear`. A tie pins the two
   forms equal to 2.3e-13 px; their last bits differ.

   This step is identical to the bit. The function exists, with the
   print's part beside it. The readers that hold a pose call it:
   placement's two, K's refinement and the colour refinement. A test
   reads the source and pins that no other module calls the pose's
   point function, with the excused ones named.

   Not in this step, each for its reason: the colour window, which
   holds its pose as a bare tuple of six (step 3b); the four readers of
   the second form, and K's sample points (`calibrate.scan_points_yx`),
   which move last bits (the
   list below); I7's wording in the design, amended on 2026-11-14
   (section 5).

   DONE 2026-11-13. `lib/page_map.py` has `to_pixels(pose, cells,
   shift_cells, shift_px)` and `cell_shift(delta_dots_xy, turn,
   cell_dots)`, the print's part. Five sites call them and keep their
   names and signatures: `pose.sample_segment`, the baseline of
   `pose.refine_patch_pose`, `refine.sample_at`,
   `color_refine.sample_planes` with its baseline, and
   `color_refine.local_field_offsets`. A test reads the source and pins
   that no module outside `lib/page_map` and `lib/composite` names the
   pose's point function; the colour window's module is excused by name
   until step 3b, and the pin fails when an excuse is no longer needed.

   Proof that no bit moved: the builder compared every returned value
   and every coordinate array handed to a sampler (44,592 sampler
   calls) before and after: 0 of 7,568 entries differ. A reviewer
   retyped the old bodies from the commit, loaded the commit's own
   `plugins/pose.py` beside the new one, and compared on inputs of its
   own: 0 of 48,513 entries differ. Both comparisons were run again
   after the review's changes, with the same counts. The comparisons
   see last bits: the field added the second way, through a 2 x 2 on
   finished points, changes 31,920 of 122,880 coordinates by at most
   2.3e-13 px, and both caught it.

   What the step is and is not. A reviewer's words: "the step did not
   make the tree simpler today. It moved an expression behind a name
   and added one more door." It is the place where `D` and a scanner
   term enter, and the pin keeps new readers at that door. One reader
   that holds a pose is still outside it: placement's batched candidate
   scan (`pose._batched_refine_scan`) applies its pose with arithmetic of
   its own, factored over a grid of candidates. The pin reads names and
   does not see it. The scan takes cells, so a displaced cell reaches it
   without a change; a displacement of the pixel does not. It comes to
   the one function before any displacement reaches placement.

   The function was built as `sample_points`. The lead renamed it,
   because `calibrate.sample_points` already exists and samples a crop at
   given points. The two shifts carry their unit in their names.
   - **3b, the colour window carries its pose.** `RegionWindow.affine`,
     the tuple, becomes the `Pose` it is built from. Its readers call
     the one function; `anchor.pose_points` and
     `color_refine.window_pose` go. Identical to the bit.

     DONE 2026-11-14. `RegionWindow.pose` is the very object
     `from_level` returns. `region_window` computes the window's scan
     points from it through `to_pixels`, `anchor.window_points` takes
     the corners of a crop from it, and the colour refinement starts
     from it. The pin of step 3 excuses no module any more. With it the
     read-off of pitch and angle from a 2 x 2 is spelled twice, not
     three times (step 1b's record).

     Proof that no bit moved: the builder compared the window, its pose
     in the three forms its readers took, the crop corners, the colour
     lane's reads, the collector's crops, the swim's fit and the colour
     refinement's whole result, with every array handed to a sampler or
     a crop, before and after: 0 entries differ, at four turns, three
     scales and six native affines. A reviewer loaded the
     commit's tree beside the new one and compared on inputs of its
     own, with fractional scales and windows of one cell and
     wholly off the page: 0 of 151,200 entries differ. A change of one
     unit in the last place of the pose's origin was planted and
     caught.

     Stays, for its reason: `anchor.pose_linear` and the alias
     `anchor.Affine`. No reader in the receiver calls them. The
     analyzer and two instruments under `measure/` call `pose_linear`
     on the six terms of a native affine, which is not a window's
     pose. They go with step 5.

     Owed, and named here: the test gate against a hand-built window
     pose (`tests/test_h3_hygiene.py`) knows the tuple of six. A
     hand-built `Pose` with a computed origin, handed to
     `window_points` or `to_pixels`, is not caught by it. One dated
     review script reads the tuple and no longer runs on this tree:
     `docs/reviews/page-field-receiver-2026-09-08/planek_border.py`.
     The window now carries two pitches side by side, the placement's
     own and the one read off the 2 x 2; item 13 owns that.

   **The names, after the glossary.** DONE 2026-11-14, on the owner's
   order of that day ("take current main and rebase the branch on that
   version, then adjust what your new semantics imply"). The
   glossary retires "composite" for the mapping and for the pose, and
   bare "factor" for the scale. So: everything in `lib/composite.py`
   moved into `lib/page_map.py`, and one module holds the mapping; this
   plan was renamed from COMPOSITE-POSE-PLAN; the ties moved to
   `tests/test_h3_mapping_ties.py`; the parameter `level_factor` became
   `scale`. Names only. Proof: the sixteen definitions of the two
   modules are the same syntax trees before and after, but for that
   one parameter's name; the byte comparisons of steps 2, 3 and 3b were
   run again on the renamed tree against their saved baselines, with 0
   of 36,902, 0 of 7,568 and 0 of 11,000 value entries differing; the
   fast lane's counts are unchanged.

   **The documents, after the glossary.** DONE 2026-11-14, on the same
   order. What the branch made untrue elsewhere was brought to the
   truth, and the branch's own texts were brought to the glossary's
   words. Three readers listed 186 corrections; a builder applied them;
   a checker opened 145 citations and a critic held every changed
   statement against the code.
   - `docs/GLOSSARY.md`: the entries for the mapping, the pose, the
     Jacobian, the page origin, the cell-edge convention and the sample
     point name today's code and say which readers still spell their
     points themselves; two rows of its tables that this branch
     resolved are gone.
   - `docs/PAGE-FIELD-DESIGN.md`, invariant I7: one dated amendment of
     three sentences, after the amendment of 2026-09-08, which stands
     as it was. The invariant itself is unchanged.
   - This plan, `API.md`, the docstrings of `lib/page_map.py` and the
     tests' comments say native affine, scale, scanner term,
     plane-common and region cell where they said durable affine, level
     factor, scanner field, common and plan cell. The records of past
     steps keep the identifiers those steps had. The ties' own test
     names followed.
   - Line citations into the files this branch changed were re-anchored
     by the cited line's text, in the glossary and in four more live
     documents (`docs/CMY-DESIGN.md`, `docs/P-AXIS-DESIGN.md`,
     `docs/PAGE-FIELD-DESIGN.md`, `measure/page_field/README.md`). Every
     later step moves lines again and owes the same.
   - `docs/GLOSSARY-SORTING.md` lists this plan as live and the
     coordinate study's files as historical. `docs/TODO.md` has the
     line for what is open.
   No code changed but comments and docstrings: every touched module is
   the same syntax tree as before once docstrings are set aside.
4. **Pixel to page cell, once.** A native pixel to a page cell is spelled
   at the three probes of item 9 and in `contradiction.page_cell_at`
   (item 10). After: one function in the mapping's home. Identical to
   the bit.

   DONE 2026-11-14. `page_map.to_page_cells(native_affine, native_y,
   native_x)` is `apply_affine(invert_affine(native_affine), y, x)`:
   pixel to page cell with no page field and no scanner term, page cells
   by edge as floats. The regional seed (`place.regional_seed`), the
   done gate (`tiles.project_done`) and the contradiction alarm
   (`contradiction.find`) call it; `contradiction.page_cell_at` is gone.
   A pin reads the source: in production only `lib/page_map` calls
   `geometry.invert_affine`. It reads names, so a hand-written inverse
   of a 2 x 2 is outside its reach.

   Proof that no bit moved: the builder compared the seed, the done
   grid and the alarm's rows, with every inverse and every result of
   the last step, before and after: 0 of 111,783 entries differ but
   one case, below. A reviewer compared 54,050 entries of its own, with
   nearly singular and non-finite affines, and found the same single
   case and nothing else; it planted an inverse by the adjugate, which
   moves last bits only, and the comparison caught it.

   One behaviour moved, on an error path. The alarm used to invert a
   placement's own affine before it looked for neighbours, so a
   placement whose native affine maps no cells raised at once, and the
   caller printed one line to stderr. Now the inverse is taken per
   probe, so such a placement with no overlapping neighbour prints
   nothing. With a neighbour it raises as before. Counts, events and
   rows are unchanged, and no producer of a placement emits such an
   affine. A call made only for its raise would have kept the line; the
   lead judged that a kludge and left it out.
5. **The analyzer and the diagnostics** read through the same functions.
   Item 8's two float copies of the level rule, which have no caller in
   production, are looked at here.

   DONE 2026-11-14, with two things left as they are.
   - The float copy of the level rule is gone: four methods of
     `lib/decimate.AreaPixelTransform`, which nothing but their own
     tests called, and the 17 test items that tested only them. The
     level rule is `geometry.rescale_pixels`, and its tests stand.
   - The diagnostics pane is left as it is. Its line applies the native
     affine to the corners of a box by a matrix product; the tree's one
     spelling is `geometry.apply_affine`. The two round differently in
     about one corner in twenty, and a box is four rounded integers.
     The builder found no box changed in 5.8 million; the reviewer set
     the affine's offset so that a scaled corner lies within a last bit
     of a half, and 329 of 1,585,738 boxes moved by one. So the pane
     keeps its line in a step that may move nothing. It is a drawing,
     not a read of the raster.
   - The analyzer makes its sample points with the receiver's own
     functions (`calibrate.scan_points_yx`, `page_map.raster_points`,
     `calibrate.window_page_cells`) and inverts no affine. It has two
     spellings of its own in the page-cell-to-pixel direction, left for
     the step that owns them: `arms.affine_terms_for_delta`, which fits
     a per-cell delta as an affine and composes a new one from the
     level's terms, and the sub-cell grids of `patchgrid.extract` and
     `patchcache.inside_mask`, a grid in cells times the owner's 2 x 2
     added to finished points.
   - Found beside it: `intake.level_centres`, the level rule in whole
     numbers, and `intake.region_support_crop`, its one caller, are
     reached by tests only; `AreaPixelTransform.is_identity` has no
     caller left but its test. Named, not removed. The first two were
     removed with the exact scale (below).

Then the last private spellings come to the mapping. Each moves last
bits: at most 2 units in the last place of the largest summand, which is
about 2e-12 px at a coordinate of 4,000 px and about 2e-11 px at 30,000
px. G1 decides once, and a measurement on real captures stands beside it
(`measure/mapping_ab`, before and after on the same captures):

6. **K's sample points read through the pose** (item 1).
   `calibrate.scan_points_yx` becomes `to_pixels` on the pose that
   `from_native` gives for page cells. The analyzer follows, because it
   calls that function.

   DONE 2026-11-14. The function keeps its name and its signature; its
   body is `from_native` on page cells counted from (0, 0), then
   `to_pixels` with its `offsets_px` as the shift of the pixel. Its
   callers did not change: the K evidence read, the crop of K's
   refinement, the analyzer at two sites and one instrument.

   The size of the move, measured on 4.6 million points by the builder
   and on 46 million coordinates by a reviewer: 43 % of the points
   differ; the largest difference is 2.9e-11 px, at coordinates above
   32,768 px; below 4,096 px it is 1.8e-12 px. In every case it is at
   most 2 units in the last place of the largest summand, and no input
   gives a difference that rounding does not explain. Points from exact
   inputs (whole-number terms on a whole scale) do not move at all.
   The cause is one thing: the old body added the half cell to the cell,
   which is exact, and the pose holds it in its origin, which is rounded
   once more. Checked against exact arithmetic on the same inputs, the
   old body was the nearer one in 805 of 4,000 coordinates and the new
   one in 325. The step buys one formula, not accuracy.

   Nothing else moved: of 564 source files, two differ as syntax trees,
   `calibrate.py` in this function and its imports, and one test.

   What a last bit can reach, followed from every caller by both
   workers:
   - A floor, a ceil or a comparison with the raster's edge (the
     off-raster refusal, the crop bounds, the lattice of the filter)
     flips only when a coordinate lies within 2 last places of a whole
     number or of the edge. On fitted affines: 0 flips in 12 million
     coordinates. A fixture that sets a window exactly flush with the
     raster's edge by the old arithmetic would flip in a third of the
     cases; no test does.
   - The K means are cast to float32. A last-bit move of a point moves a
     mean across a float32 rounding boundary in about 2 of a million. On
     the synthetic windows no mean moved, and with it no score, no
     likelihood, no knot and no hard bit. Forced on one mean per window,
     it moved about 37 likelihoods by at most 1.3e-5 and flipped no bit.
   - K's refinement is the one consumer that can turn such a change into
     a visible one: a search over candidate poses and a strict gate. It
     already lands up to 1.75 px apart between two runs of one tree
     (section 3), so it is read against that floor.
   - The analyzer keeps float64 values, so its losses move in their last
     bits; a choice between two arms flips only on a tie to about 1e-12
     relative. Its 916 fast tests pass unchanged. No analyzer pass was
     run.

   One assertion changed: a test that pinned K's points to a hand-written
   copy of the old arithmetic to the bit now holds to the file's tie
   tolerance, 1e-9 px (measured: 2 of 8 coordinates differ by one last
   place; a half-cell slip misses by 6 px). The ties of step 0 hold as
   they were, with their negatives. Cost: about 80 microseconds more per
   call on 40,000 cells, one fifth.

   Found beside it: numpy's matrix product gives last bits that depend
   on how many cells are in the array, in the old body and in the new.
   One cell computed alone differs from the same cell in an array of
   5,000 in about one coordinate in nine. So K's points were never
   bit-identical between callers that read different sets of cells.
7. **Placement writes the native affine through `to_native`** (item 4),
   at whole scales. The exact scale is a fix of its own, below.

   DONE 2026-11-14. `place.page_affine_terms` is gone.
   `place_pass.run_window_pass` moves the origin of the pose it holds
   by the crop's origin and calls `page_map.to_native` with the frame's
   whole scale and the window's `CellFrame`. Every native affine a
   placement is born with now comes from the one function that both
   refinements use.

   The size of the move, on 216,000 poses by the builder and 240,000 by
   a reviewer: 61 % of the affines differ, and only in their two offset
   terms. The linear part never differs, not even in the sign of a
   zero, so the stored pitch is bit-identical. The old body made the
   offset with two products and two subtractions, the new one with one
   of each. The offset differs by up to about 4 units in the last place
   of the largest summand at the level. As a displacement of a window's
   corners that is 3.6e-11 native px where the offset term is below
   4,096 px, 5.5e-11 px below 32,768 px and 1.2e-10 px below 262,144 px.
   On the 336 placements of a simulated K page it is 4.5e-13 px.
   Affines from exact inputs do not move. Against exact arithmetic the
   new formula was the nearer one in 2,972 of 8,000 terms, the old one
   in 2,243.

   A placement before and after, through `place_pass` on a simulated K
   page at four turns, three scales and three routes: 426 passes and
   336 placements on both sides, with the same outcome, route, turn,
   page origin, audited cells, pitch and quality; 273 native affines
   differ, in their offset terms only.

   What a last bit of a native affine can reach, followed by both
   workers:
   - The key of a pose in the refinements' guard is the affine rounded
     to six decimals. A key changes only if a term lies within its own
     move of a rounding boundary: 0 of 48,000 keys.
   - The chain prediction rounds a solved origin to whole cells. It
     flips only if the value lies within a few last places of a half.
     On fitted poses the value is near a whole number: 0 flips. A target
     planted exactly half a cell from its anchor flips in one case in
     six.
   - The done gate and the contradiction alarm floor a page position to
     a cell. They flip only on probes built exactly onto a cell's edge.
   - The refinements test whether a refit equals the stored affine to
     the bit. That is now true more often, because both come from one
     formula: 34,295 of 36,000 round trips against 31,415 before. It
     changes a refinement's label, not a placement.
   - Bytes: the snapshot, the events and the trace digests carry the
     moved floats. A snapshot written by the old tree resumes on the new
     one; a regional seed's id, which is the text of an affine, can then
     be tried once more.

   No assertion changed. The ties call `to_native` as placement does,
   and three planted errors in it (a swapped window shape, the turn not
   inverted, no half cell) fail 33, 22 and 51 of the 107 ties.

   Named, not fixed: no test of the fast lane runs placement's call on
   pixels. A swapped shape planted at the call site passes the fast
   lane and loses 44 chain placements on the simulated page. The slow
   lane and `measure/mapping_ab` are what cover it.
8. **One rule for the identity turn**, which today takes a product for a
   window and none for page cells (step 1b; it moves only the sign of a
   zero).

Kept, each for its reason (decided by the lead on 2026-11-14):

- **The page field's second form** (item 7). The colour lane,
  plane-as-K, the swim, the collector and the analyzer add a page-axis
  displacement to finished points through `page_linear`
  (`page_map.raster_points`, `raster_point_grid`). That is the same map
  as the shift of the cell, by the distributive law:
  `J(u + d) + o = (J u + o) + J d`. It lives in the mapping's module, a
  tie pins the two forms equal to 2.3e-13 px, and the page-field design
  rules it (its invariant I2). Converting it would rewrite the core of
  the colour lane and the analyzer's read to move last bits, and it
  would buy nothing: a plane-common displacement enters either form. So
  both stay: the shift of the cell where the pose is a candidate, the
  shift of the finished point where the pose stands. An earlier draft of
  this plan had this conversion as a step.
- **The chain prediction's own solve** (`place.predict_from_page_affine`).
  It yields whole numbers under a half-to-even rule that exact halves
  reach by design, so a last bit can change its answer. It is an address
  computation, not a sample point.
- **Placement's phase fit** (`pose._fit_phase`), which runs before an
  origin exists, and **placement's batched candidate scan**
  (`pose._batched_refine_scan`), whose arithmetic is factored over a
  grid of candidates. The scan takes cells, so a displaced cell reaches
  it without a change.

AMENDED 2026-11-21 (`STEP-TERMS-PLAN.md`, step F0): the chain's solve,
the phase fit and the batched scan moved into `lib/page_map` to the bit
(`predict_origin`, `to_pixels` with the phase as the cell shift,
`candidate_points`; `tests/test_h3_page_map_moves.py`), so of this list
only the page field's second form is left.
AMENDED 2026-11-26 (`SAWTOOTH-SPLIT-2026-11-26.md` section 3): the
chain's solve is back in `place.predict_from_page_affine` and the phase
fit back at its own arithmetic in `pose._fit_phase`, both as before F0;
only the batched scan stays on the mapping (`page_map.candidate_points`).
AMENDED 2026-11-27: so of this list the page field's second form, the
chain's solve and the phase fit are left, as the lead kept them on
2026-11-14.

AMENDED 2026-11-21 (`STEP-TERMS-PLAN.md`, steps F0b and F1): every
reader builds its pose from its placement through `page_map.pose_for`
(the colour window, `calibrate.placement_points_yx`,
`refine.placement_segment`; `scan_points_yx` and `local_segment` stay
for an affine that stands for no placement), and the pose carries the
print's and the scanner's terms (`Pose.terms`, `lib/page_terms`),
applied by `to_pixels` and inverted by `to_cells`, empty and
byte-identical until placement writes a slice
(`tests/test_h3_page_map_doors.py`, `tests/test_h3_page_map_terms.py`).

AMENDED 2026-11-24 (`STEP-TERMS-PLAN.md` section 5; the step-terms
suite plan's step 6, `69491f6f`; the owner: "production code exists
for production. for nothing else"): `refine.local_segment` is removed;
the tests and the ties build on `refine.placement_segment` through a
`page_map.AffineAlone`; `scan_points_yx` stays. The records of past
measurements in this plan that name `local_segment` stay as records.
AMENDED 2026-11-26 (`SAWTOOTH-SPLIT-2026-11-26.md` section 4):
`page_map.AffineAlone` is gone; the tests build an affine that stands for
no placement with `tests/_h3_fixture_geometry.affine_alone`, a stand-in
with empty slices.

After that, each on its own and each with its own measurement, because
each changes results:

- the exact scale in placement and in its support pixels (items 4
  and 8);

  DONE 2026-11-14. What changed:
  - `RegionFrame.scale` is the level's own scale, an exact `Fraction`,
    where it was `int(level.scale)`. `region_frame` derives the level
    pitch as the declared pitch over that scale, and the level origin as
    the level pixel that holds the region's native corner: `n * q // p`
    for a scale p/q, `geometry.level_pixel_containing`. That reads the
    corner's index n as a pixel edge, as the old `n // s` did. At a scale
    that is not whole, native pixel n can straddle two level pixels, and
    this is the first of them; read as a pixel centre, as item 9 asks of
    the three probes, the corner would give `floor((n + 1/2) / s)`, at
    most one level pixel later. Which of the two the frame takes belongs
    to item 9; the pose search absorbs a crop that starts one level
    pixel early (a planted ceiling moved no placement in the tests
    below).
  - `place_pass.support_pixels` reads the survey cell under the native
    pixel that holds each level pixel's centre: `(2j + 1) * p // (2q)`,
    `geometry.native_pixel_at_level_centre`. At a whole scale s that is
    `j * s + s // 2`, the old rule. Both functions sit in `lib/geometry.py`
    beside `rescale_pixels`, because they are the level rule L in whole
    numbers, and L is a convention outside the mapping (section 1, row
    8); `lib/page_map` joins page cells and pixels.
  - The chain prediction (`place.predict_from_page_affine`) and the native
    affine placement writes (`page_map.to_native` in
    `place_pass.run_window_pass`) take the frame's exact scale.
  - `intake.level_centres` and `intake.region_support_crop`, reached by
    tests only, are gone with the three tests that tested only them, so
    the tree has one rule. `level_centres` was another rule, the floor of
    the centre's coordinate with pixel centres at whole numbers, one native
    pixel lower at every
    even whole scale, and at a fractional scale wherever the centre's
    fractional part is at least one half. The removed tests asserted
    that `level_centres` gives 1, 4, 7, 10 at scale 3 and 0 to 3 at
    native; that `region_support_crop` leaves the crop outside the region
    and under the region's one unsupported survey cell empty, and is
    empty far off the region; and that the crop at the coarsest level
    equals the native crop read at `level_centres`.

  Why: at a level whose scale is not whole, the frame's level pitch and
  origin were wrong by the ratio of the truncated scale to the true one,
  and with them the crop, the pitch prior of the window fit, the support
  pixels, the chain prediction and the native affine. On both stage-4 K
  captures, whose coarsest levels have the scales 3/2 and 27/20, no
  placement landed at that level (`measure/mapping_ab`, the baseline).

  Proof that nothing moves at whole scales: the builder computed, in two
  processes on the tree before and after, every field of 480 region
  frames (dpi 540, 600, 1200 and 2400; pitches of 1/300, 1/200 and 7/1200
  inch, and 0.005 inch, which is 1/200; scales 1, 2, 3, 4, 6 and 8; five
  regions with odd origins and extents), their window plans (3,762
  windows), 1,920 calls of `support_pixels`, 912 crops of
  `_window_crop` with their window offsets and pixels, 11,520 chain
  predictions at the frame's scale and four turns, and 120 window passes
  on simulated K pages (dpi 600 to 3200, every whole level, four turns,
  word and chain routes; 117 placed, 3 refused the same on both sides),
  as 180,393 entries of type and raw bytes (2.3 GB). 480 differ, all of
  them the frame's scale, an `int` before and a `Fraction` now, equal in
  value; no other entry differs. With the centre rule planted one native
  pixel off, 3,486 entries of the same type differ (1,866 of the crops,
  752 of the support pixels, the rest in the passes). Run again on the
  final tree, after the reviews: the same counts. A reviewer's own
  comparison (scales 1 to 12 including 5 and 12, region origins down to
  negative and up to 40,001 px, extents down to 1 by 1 px, dpi given as
  float, string, int and Fraction, 90 window passes at 1200 to 4800
  dpi) found 171,941 entries on each side and none that differ.

  Tests: `tests/test_h3_place_exact_scale.py`, 85 items, about 1 s. The
  whole-number rule against Fractions both ways at 11 scales; the region
  frame's scale, level pitch and level origin; the support pixels
  against the survey cell under each centre computed in Fractions, and
  empty on a span wholly off the region; the
  chain prediction against the composition and the solve done in
  Fractions, at four turns; and one K window placed on pixels at the
  coarsest level of a 600 dpi capture (scale 3/2): rendered at native,
  decimated by the receiver's own kernel, placed through
  `run_window_pass` by its words and by the chain, at four turns, with a
  native affine whose 2 x 2 is the page's true one within 1 % and whose
  corners lie within a quarter cell of the page's (measured: the 2 x 2
  exact, the corners 0.25 native px off, at every turn and on both
  routes). This is the first test of the fast lane that runs
  placement's call of `to_native` on pixels: the swapped window shape
  that step 7 planted at that call fails it at three of the four turns
  (its window is 134 by 133 cells). On the tree before
  the fix 35 of the 85 fail: all 8 placements (`no_word_candidate` and
  `consult_refused`), the frame at all 11 scales (at whole scales only
  for the type of its scale), the support pixels at the 5 fractional
  scales, and the 11 cases of the rule's own test, whose functions do
  not exist there; the chain prediction's cases pass there, because the
  function itself composed at the scale it was handed. The ties of step
  0 (T1, T2) run at 3/2 and 27/20 too, but they hand the scale to
  `to_native` and to the chain prediction themselves and pass on the tree
  before the fix; that placement passes the level's own scale is held
  only by the frame's test and the K window on pixels. The pixel test is
  at 3/2 only: a reviewer's render of 2.7 ppc refused at its native
  level as well, so a pixel test at 27/20 waits for a render the pass
  can read.

  What it can reach: at whole scales nothing. At a fractional scale every
  placement at that level, and through them placements at the other
  levels of the same capture: anchors cross levels
  (`place_sched.anchors_of`, place_sched.py:80-93, filters on capture
  and region only, and so does `place.regional_seed`), so a placement at
  the coarsest level now seeds chain predictions for windows at the
  native level, and its certificates reach the done gate
  (`store.done_cells`), which suppresses windows of other levels sooner.
  Readers of `measure/mapping_ab` should expect routes, counts and order
  to change at the native level of such a capture too, not only at the
  coarsest. Nothing stores the frame: it is rebuilt from the survey at
  every fold (`store_folds._fold_survey`), it is not in the snapshot, the
  events, a key or an id, and nothing pickles or hashes it.

  A snapshot of the tree before the fix does carry what the truncated
  frame produced at a level whose scale is not whole: its lattice seeds
  (`snapshot.collect`, snapshot.py:113-116). On the K page of the test
  above at 3/2 the old tree's window fit passed the pitch gate on a
  spurious lattice of pitch 2.95 to 3.05 level px (the true one is 2.0)
  and emitted a `LatticeSeed` before it failed (a reviewer's probe, four
  turns). A seed is adopted by support and a later one does not displace
  it (`store_folds._fold_lattice_seed`), and `pose.fit_window_pose` uses
  it as the prior of its retry, and alone for small windows; against a
  prior of 2 a pitch near 3 fails `pose.PITCH_TOLERANCE`. So after such
  a resume, retries and subdivided children at that level cannot fit.
  The snapshot has no version stamp by design (snapshot.py:19-22), and
  the code has no special case for this: such a snapshot resumes at that
  level as it would have on the old tree, where the level was dead as
  well. A fresh run is what brings the level to life (decided by the
  lead).

  In the slow lane the mixed pair holds such a level: capture B of
  `_h3_sims` is read at 600 dpi (`MIXED_DPI_B`, _h3_sims.py:128) with c3
  cells, so its ladder is 2 and 3 ppc and its coarsest level has the
  scale 3/2. On the tree before the fix that level never placed, so ppc 2
  had one cover and no union subject; `test_h3_multires.py` pins exactly
  that (`UNPLACED_PPC`, :38, and the measured union census of
  `test_union_subjects_exist_exactly_at_the_shared_evidence_ppc`,
  :233-245). With the fix that level can place, so the census and the
  k-mixed decodes in `tests/_h3_decode_diff` are likely to move. Owed
  before a merge: `test_h3_multires` in the slow lane and the decode diff
  against the base cache; if the pin moves, it is re-pinned with a dated
  ledger line and the constant renamed, since ppc 2 is then not
  unplaced. No other simulated capture has a fractional level: all are
  1200 dpi with c3 cells, ladder 2, 3 and 6 ppc.

  Named, not fixed, each beside this fix and not needed for it:
  - K evidence and placement at a fractional level now read rasters of
    the fractional decimation kernel, whose K luma is an int64 channel
    sum over `3 p^2` (`decimate._uint8_rational_rows`,
    lib/decimate.py:156-176) where the whole-number kernel takes a
    float64 mean (`_uint8_integer_box_rows`, :85-101): at most one code
    value apart (study row U11). No K placement read that path before
    the fix.
  - API.md says "intake is u8 + integer factors only (C-10)" and "No
    rational/bigint intake kernels" (API.md:427, :1469-1470); both are
    false since `build_levels` takes fractions (the glossary's stale
    table lists them).
  - `survey._fine_geometry` spells its own `origin + i*step + step//2`
    (survey.py:579-580, study row U2): the survey's grid, not
    placement's.
  - The retirement records anchor a carried comment to the removed
    `intake.level_centres` (`g2a-013`,
    retirement_docs-2026-09/landing-set.json:2494 and
    COMMENT-CARRY-DIGEST.md:220); no code reads them. The comment's
    reason, that a float would make the rule depend on rounding where a
    level pixel is widest, now sits at the rule in `lib/geometry.py`.
  - `intake.level_extent`, `level_pitch_px`, `level_transform` and
    `native_level`, and `AreaPixelTransform.is_identity`, are reached by
    tests only.

  Measured on 2026-11-14 (`measure/mapping_ab/README.md`, the entry for
  this fix, has the table). The slow lane on the fix: 2,818 passed, 1
  failed (the instrument-import check), and `tests/_h3_decode_diff`
  against the cache of the tree before it: 46 records, 0 differ. The
  mixed pair did not move as the review expected: at one worker capture
  B's coarsest level now places 2 windows by the chain where it placed
  none, over tiles that are already certified, so certificates, attempts
  and the union census are what they were and `test_h3_multires`'s pins
  hold. On the two stage-4 captures, at one worker, where the whole
  difference is the tree's: about 125 windows place at the coarsest
  level where none did; the window passes refused there fall from 1,172
  and 712 to 48 and 62; the decode is verified with the expected payload
  and 767 to 770 certificates as before; no placement sits at another
  address. It costs more: process cpu up 14 % and 8 % at one worker, 25 %
  and 62 % at eight (the 600 dpi page: 48 s where it took 32 s), because
  the work moved from failed window passes, which were cheap, to tile
  attempts at 2 ppc, which certify less per attempt than the native
  level of 2.7 or 3 ppc (`tiles.retry` 96 to 331 jobs on the 600 dpi
  page). The dead level had been in these two captures' favour. Whether
  a level whose scale is 1.35 or 1.5 belongs on the ladder is a question
  about the ladder (`lib/decimate.auto_ppc_levels`), not about the
  mapping, and it is the owner's; this plan changes nothing there.
- the aperture's centre at an even width (item 11);

  DONE 2026-11-14. What changed:
  - The aperture has one home, `lib/aperture.py`: `APERTURE_CELLS = 0.7`,
    the only declaration (it stood in `plugins/pose.py`,
    `plugins/calibrate.py` and `plugins/color_region_anchor.py`, with
    literal copies in the analyzer); `width_px(pitch)`; and
    `lookup_yx(points, width)`, which says where a box-filtered raster's
    samples lie: it returns the points at an odd width and the points
    plus 1/2 at an even one. Nothing else in the tree branches on a
    width's parity.
  - A pose is the mapping: page cell to the pixel where the cell is.
    Every reader of a box-filtered raster turns its sample points into
    lookup coordinates once, through `lookup_yx`, before its own crop
    bounds, its tests against the crop or the raster, its lattice
    indices and its bilinear read, so all of that arithmetic is today's
    on today's numbers. The readers: K's read (`calibrate.window_crop`,
    `sampled_window_means`, `sample_points`, `points_inside_raster`,
    which now takes the pitch), K's refinement (`refine.sample_at`),
    plane-as-K through K's primitives with its admission and margin, the
    colour base arm (`color_region.base_features`, one function for
    `build_region_inputs` and `head_features`), the corrected arm
    (`color_region_anchor.features_at`), the colour refinement, the
    swim, the collector's crops and sampler, and the analyzer's box
    reads (`analyzer/sample.py`; its gaussian kind is centred already).
  - Placement's fit, address search, audit and own refinement work in
    the filtered crop's index space as before and are untouched. Where
    the fitted crop-local pose becomes a level pose
    (`place_pass._level_origin_yx`, used for the chain prediction and
    for the native affine) the lookup's translation is taken off once.

  Why: the first finding of the design pass above. A pose fitted at an
  even pose aperture width sat half a level pixel late, and the native
  affine `s/2` native px late.

  Proof of the truth. `tests/test_h3_aperture_centre.py` places a
  rendered K page (anti-aliased, turned by 0.4 degrees, blurred by 0.17
  cell) through the production window pass at four turns and holds the
  window's centre against the render. Mean over the turns, level px,
  after the fix and before it: 6 ppc, width 4: (-0.03, -0.02) and
  (+0.47, +0.48); 3 ppc at scale 2, width 2: (-0.02, -0.01) and
  (+0.48, +0.49); 2.7 ppc, width 2: (+0.01, +0.01) and (+0.51, +0.51);
  4 ppc, width 3, and 2 ppc, width 1: the same on both trees, within
  0.05. A reviewer's own renders (480 placements, 20 cases, widths
  1 to 8, scales 1, 2, 3, 5/4 and 27/20): at even widths the mean was
  (+0.505, +0.494) level px before and is (+0.005, -0.006) after, with
  the same spread of 0.07; at odd widths every native affine is equal to
  the bit; at even widths the 2 x 2 is equal to the bit and each offset
  term is smaller by exactly s/2.

  Proof that no value moved. The tree before reading the late placement
  against the tree after reading the true one, in two processes, on
  rasters of five pitches at two scales (the builder), and again on
  thirteen cases of the reviewer's: K's evidence, K's re-read, K's
  refinement samples and plane-as-K, about 2.8 million values in all, 0
  differ; the colour base arm, the corrected arm, the colour refinement,
  the swim and the analyzer's box reads differ in a few hundred of about
  2 million values, by at most 7.5e-13 (the last bits of a point plus
  1/2 against the old late point; 50 of 64,512 lookup coordinates
  differ, by at most 5.7e-14 px). 56 window passes: crop-local pose,
  audit, address, cells, route and events identical. With the late
  placement handed to the new tree as a control, a third to a half of
  all values differ.

  Proof across parity. A ramp read through every reader at widths 1 to
  8 returns the ramp at the true point; before the fix every reader was
  off by exactly half a pixel's worth at every even width. The
  page-field review's finding that a neighbour window could change what
  an owner measures by 0.29 dots (an owner aperture of 4 px against a
  lane aperture of 3 px) was mostly this: with true fixtures both
  apertures now read within 0.001 dots of each other
  (`tests/test_h3_field_evidence.py`, re-derived, with a bound of 0.002
  dots that the tree before fails at 0.30).

  One defect in the first build, found by all three reviews and fixed:
  it tested a point against the raster's edge at the true point and
  read it half a pixel later, so at an even width a point within half a
  pixel of the far edge was admitted and read past the filtered raster:
  K read 0, which is full ink. The test is made on the lookup
  coordinates, the ones the read uses, as it was before the fix; a read
  past the filtered raster cannot happen. Twelve planted errors (the
  wrong sign, an inverted parity, the lookup forgotten in each lane, the
  shift forgotten at the chain's sum) each fail 2 to 80 tests.

  Tests and fixtures. New: 46 items in `test_h3_aperture_centre.py` and
  8 in the analyzer's sample tests. Fixtures that painted cells half a
  pixel early, so that an even-width read came out right, now paint them
  where the mapping puts them: `_h3_fixture_geometry.page_native_affine`
  (the root of most), `test_h3_plane_fields._render`, the two existence
  fixtures, the analyzer's `_patch_world` and its sample tests. With
  the fixtures true, the swim's, plane-as-K's and the residue tests pass
  with no pin moved.

  The analyzer's patch family is the part that is not settled. It reads
  raw pixels at a pose's points, so at an even pose aperture width it
  read half a level pixel off the ink, and its test world was painted
  to match. On the true world the walk chooses other windows (state 1:
  2.0 cells where it chose 1.0; state 3 and the agnostic tier: 1.5 where
  it chose 2.0), and seven recorded claims of B7 fail
  (`analyzer/tests/test_analyzer_patch_walk.py` and
  `test_analyzer_walkeval.py`); they fail the same way on the tree
  before the fix once the world is true, so the cause is the stimulus.
  B7's evidence on real captures was taken with the same half pixel at
  8 ppc. The lead did not re-record them: they are marked as strict
  expected failures with this reason, and the permutation control in one
  of them is split off so that it stays enforced (it holds). Whether
  B7 is re-derived on centred patches is the owner's.
  2026-11-24: six of the seven strict expected failures were retired as a
  record, not a law (this paragraph is the record); the seventh, the
  labels-per-feature denominator law of `test_analyzer_walkeval.py`, was
  rewritten on a passing state and passes (SUITE-AUDIT-2026-11.md).

  What it does to a snapshot written before it (the first of the two
  questions below): at a level whose pose aperture width was even, the
  stored native affines are `s/2` native px late, and the new tree reads
  every box-filtered raster there half a level pixel late at every read
  width, where the old tree read the same parity right. K's and the
  colour refinement may pull such a placement to the truth. Levels with
  an odd pose aperture width are unaffected.

  What can move in a decode: native affines at levels with an even pose
  aperture width, by `-s/2`; what takes them into a whole-number
  decision (the three probes, which are the next fix; the chain
  prediction's round); reads whose parity differed from the pose's.
  Values read at the same parity stay to the last bit of a float.

  Named, not fixed: `measure/cmy_calibration/evaluator_lanes.py:243`
  restates a fixture and now places its window half a pixel early;
  `measure/crop_equivalence.py` chooses its path from sample points and
  its edge cases read with no gate; `measure/yask/_read.py` follows the
  raster test's new signature; the slow lane's truth tolerances of half
  a cell (`tests/test_h3_e2e_cmy.py`, `test_h3_e2e_cmy_c2.py`) cannot
  see half a pixel; placement cannot resolve its phase within a pixel
  when cells sit on whole pixels, because the bilinear read makes the
  contrast flat there (the truth test turns its page for that reason);
  the support mask that placement reads at its fitted points is
  unfiltered and is read as before.

  Measured, 2026-11-14 (`measure/mapping_ab/README.md` has the table).
  The slow lane: 2,882 passed; `tests/_h3_decode_diff` against the tree
  before: 46 records, 0 differ, since in a decode the poses were late by
  the same half pixel the reads were early. One measured pin moved and
  is re-pinned with its cause: `tests/test_h3_e2e_cmy.py` reads the
  simulated offset page at the render's own, true pose, where a read
  through that page's 4 px aperture sat half a pixel early; centred, the
  wrong states with no field fall from 43,502 to 25,257 and the
  information per cell rises from 0.740 and 0.929 to 0.752 and 0.964.
  Four real cases at one worker, each against the tree before: the
  colour sheet at 600 dpi, read at an odd width throughout, is the same
  to the bit in every native affine, page field and job count; on the
  two stage-4 pages and on the K strips at 2400 dpi every certificate
  and every evidence job is the same (1,194 K refinements on the
  strips), the placements at levels with an odd aperture width are
  bit-identical (125, 124 and 512 of them), and the placements at the
  native level, whose width is even, have each moved by exactly half a
  pixel on both axes (40, 47 and 240 of them). One native window of the
  540 dpi page is no longer placed, which is the done gate's probe
  without the pose's cancelling half pixel; the next fix removes it.
- the half native pixel of the three probes (item 9);

  DONE 2026-11-14, on top of the aperture's centre. `lib/page_map` has
  `region_to_native(origin, pitch, region_y, region_x)`, which is
  `origin + pitch * region - 1/2`: a region frame counts native pixels
  by edge (region cell c covers the native pixels from `origin + P c` up
  to `origin + P (c + 1)`, as the survey, the frame's support sample and
  the window crop count them), and a native affine gives native pixels
  by centre. The regional seed (`place.regional_seed`, the four corner
  cells of each anchor's extent), the contradiction alarm
  (`contradiction.probe_native_yx`, the centre of an overlap) and the
  done gate (`tiles.project_done`, every region cell's centre) pass
  their points through it before `page_map.to_page_cells`. They passed
  the number counted by edge, half a native pixel late on both native
  axes at every turn: `0.5/ppc` of a cell, 0.25 at 2 ppc and 0.06 at 8.
  The frame itself, `place._sample_support` and
  `place_pass.support_pixels` are right within the edge convention and
  did not change.

  Proof of the rule: `tests/test_h3_probe_centre.py`, 97 items. The
  point equals the mean of the native pixel indices a region cell
  covers; through an affine whose region cells are page cells it
  returns the cell's centre to 1e-12 at four turns and four pitches,
  where the point counted by edge misses by 1/(2P); the done gate on a
  line of region cells that lies 1/(4P) from a tile edge or from the
  page grid's far edge, on both sides, at four turns, gives the floor of
  the true page positions, where the old probe inverts exactly that
  line; the alarm's delta and tiles against the test's own solve at four
  turns; the seed against the test's own least-squares fit.

  Proof on pixels, the one that would catch a wrong pair: a rendered K
  page placed through the production window pass at four turns and five
  cases (aperture widths 4, 2, 3, 1 and 2), then the alarm's probe at
  blocks of region cells against the render: the four-turn mean miss is
  at most 0.05 native px after the fix and +0.45 to +0.53 native px
  before it (the aperture's centre alone), at every width.

  Proof that nothing else moved, tree before against tree after in two
  processes on seeded inputs (96 done frames, 48 alarm frames, 64 seed
  cases, four pitches, four turns): of 9,130,656 region cells of the
  done grid 9,496 flip, and they are the 9,496 the formula predicts,
  cell for cell; the alarm's 2,380 rows differ by exactly
  `(inverse(L_mine) - inverse(L_theirs)) (1/2, 1/2)` to 2.8e-13, with
  the 22 tiles that the formula says change; seeds of agreeing anchors
  are equal to 1.4e-12. A planted wrong sign and a planted missing turn
  each show as thousands of cells off the prediction, and ten planted
  errors in the tree each fail 1 to 65 tests.

  What it can reach: which unplaced windows the done gate suppresses,
  and so the count of place jobs and, rarely, a placement or a
  certificate near the close; the regional seed's terms where anchors
  disagree; the alarm's recorded deltas and, where a delta is near one
  cell, whether a row exists. No native affine of a placement whose
  address and route are unchanged, no page field, no payload. A seed's
  id is the text of its affine and changes, but the tried ids are not
  in the snapshot, so a resumed run starts with none on either tree.

  Named, not fixed: the seed's site has one test that catches a
  forgotten half pixel there; `docs/DONE-GEOMETRY.md:47` cites lines
  past the end of `place.py` (stale before this fix).

  Measured, 2026-11-14 (`measure/mapping_ab/README.md` has the table).
  The slow lane: 2,980 passed; `tests/_h3_decode_diff` against the
  aperture-centre tree: 46 records, 0 differ. Four real cases at one
  worker against the aperture-centre tree: on every one all
  certificates, all evidence jobs and every shared native affine are
  the same to the bit; the colour sheet at 600 dpi and the K strips at
  2400 dpi are the same decode in everything; on the 540 dpi page the
  native window the aperture's centre alone had lost is placed again
  and one other is left unplaced, and on the 600 dpi page one native
  window at the region's far edge is left unplaced. Those windows had
  led to no calibration and no certificate: they lay over tiles that
  were done, and the gate now sees it. The two fixes together, against
  the tree before both: certificates and evidence jobs of all four
  cases as they were, native affines at even-width levels moved by half
  a pixel on each axis, one window less placed on each stage-4 page.
- float64 for the sample values of the colour lane's corrected arm
  (item 14);

  DONE 2026-11-14. `color_region_anchor.features_at` reads each plane
  through `sample_plane`, the base arm's own read, into float64. It took
  scipy's default output before, which for float32 filtered nodes is
  float32, so every value of the corrected arm had been rounded to
  float32 on the way, and no other colour reader's had. No sample point
  was ever float32; the plan's own wording, "the dtype of a sample", was
  right, and the list above said "sample points" by mistake. With no
  offset, or a zero one, a plane of the corrected arm now equals the
  base arm at the same points bit for bit on the uint8 planes intake
  writes, and the gate that adopts the corrected arm
  (`color_region_head.improves`, a strict comparison with a slack of
  1e-9) refuses an arm equal to the base arm, which is the exact null
  its comment claims; before, rounding decided it. K's float32 chain has
  a recorded reason (v1's ruling that the stored scores are the computed
  scores) and is not touched.

  Proof, by a builder in two processes on the tree before and
  after, on seeded planes: 432,000 values of `features_at`, each old
  value the float32 of its new one and each new value the float64 read
  at the same points; with no or zero offsets 216,000 of 216,000 equal
  the base arm; every other array of the module byte-identical (313 of
  313). A reviewer on harder inputs (planes near 0 and near 1,
  points on whole and half pixels and on the raster's edges, planes in
  every order): old equals float32 of new in 684 of 684 arrays; 1,800
  arrays of the other readers (the base arm, `sample_plane`, the colour
  refinement's reads, the collector's sampler) byte-identical; every
  refusal off the raster the same. One limit, found by the reviewer: on
  float32 planes the equality with the base arm fails in 7 of 576 reads
  by up to 2.5e-9, because the two arms filter crops that start at
  different origins and scipy's running sum then differs in a node's
  last bit; on uint8 planes none of 2.1 billion nodes differ. The
  docstring and the test say uint8.

  Tests: four new items and one tightened from near-equality to
  equality, on a window whose points miss the pixel lattice (on whole
  pixels a float32 read cannot be told from a float64 one, and the first
  draft of the test passed with the error planted). 5 of the module's 75
  fail on the tree before the fix and with a float32 cast planted.

  What it can reach: the colour lane's corrected arm and what follows
  from it (adoption, evidence, certificates at the margin); in the slow
  lane the pins of `tests/test_h3_e2e_cmy.py` on the fielded read; the
  recorded counts of `measure/cmy_calibration`'s instruments. Measured
  with the field fix below: see the measurement after it.
- the page field read at the cell's centre (item 14);

  DONE 2026-11-14, ahead of the two fixes above it, which are larger
  and are built next. `plane_field.evaluate` reads cell index n at grid
  coordinate `(n + 1/2)/64 - 1/2` per axis, where it read `n/64 - 1/2`.
  A node of the tile grid stands for its tile's 64 by 64 cells and sits
  at the tile's centre, so the tile grid is a level of the page's cells
  with a scale of 64, and the old lookup read every cell at its top-left
  corner, half a cell early on both axes. Every reader passes whole cell
  indices (`page_map.plane_delta_dots`, the receiver's only caller, and
  the analyzer's `field2`), so the change is in `evaluate` and both read
  alike. The solve agrees with the new read: a row carries its tile's
  code alone and goes to that tile's node, and a certified tile's
  template is all 4,096 cells, whose centres average to the node; under
  the old read they averaged to the node less 1/128 tile.

  Proof, by a builder in two processes on the tree before and
  after: the new read at n equals the old read at n + 1/2 bit for bit at
  416,384 cells on nine grids (a sinusoid of the AltaLink's size, two
  fields solved by the production solve from noisy rows, six constants);
  on the fields that vary every cell stays within (step_y + step_x)/128,
  at most 0.0026 dots; the constants 0, 1 and 1/2 are unchanged to the
  bit and constants that are not short binary fractions move in their
  last bit (neither read returns them exactly). A reviewer derived
  the read in exact fractions for 186,137 cells on grids down to one
  tile, with cells before and beyond the grid: worst relative error
  3e-16; and compared 10.9 million values across the trees: all equal.
  The clamp now holds 32 cells at each end, where the low end held 33.

  Tests: `tests/test_h3_field_cell_centre.py`, 10 items: a cell away
  from the clamp reads the rule's value; the two cells either side of a
  node average to it; an interior tile's cells average to its node; the
  half tile at each page edge reads the edge node. Two receiver tests
  and two analyzer tests that pinned the corner are re-derived from the
  rule. All 14 fail on the tree before the fix and under each of three
  planted errors (the old corner, the half cell with the wrong sign, a
  half tile); a reviewer's plants on one axis only and with the axes
  swapped fail 11 to 14 of them. One measured pin moved and is re-pinned
  with its date: the swim's field at its injection reads 1.945 dots
  where it read 1.946 (`tests/test_h3_plugins_swim.py`).

  What it can reach: every colour read through a field that varies (the
  corrected arm, the colour refinement's shift of the cell, the swim's
  start, plane-as-K's start, the analyzer's `_field_delta`), by at most
  about 0.009 native px on the colour sheet at 2400 dpi; K reads no
  field. In the analyzer the zero collapse of `_field_delta` moves by
  one cell: a footprint reaches a cell past the first node at a halo of
  33 where it took 34, and Y's default halo of 32 is now the last that
  still collapses. `docs/PAGE-FIELD-DESIGN.md` has one dated sentence at
  "Per cell"; the glossary's tile grid entry and API.md give the lookup
  for a cell index. Measured with the fix below it, since both are far
  under the colour cases' noise floor: see there.

  Found beside it, named and not fixed: a pilot row's template is not
  centred on its tile (`field_tiers.furniture_template`; its centroid
  lies 1.16 cells from the tile's centre on x), and a cut tile's row
  stands for the cells it has, yet both go to the tile's node; at 0.28
  dots per tile a half-covered tile is up to about 0.14 dots off, far
  more than this fix's half cell. That belongs to the field's estimator.

  Both of these two fixes measured, 2026-11-14. The slow lane on the
  tree with both: 2,831 passed, and `tests/_h3_decode_diff` against the
  scale fix's cache: 46 records, 0 differ. The colour sheet at 600 dpi at
  one worker, before against after (`measure/mapping_ab/README.md`):
  the same decode, verified, 796 certificates with the same keys, 73
  placements with the same routes; the page fields move by at most
  0.0024 dots, which is what the half cell predicts; one refined
  placement lands 0.125 px elsewhere and three colour refinement jobs
  fewer run; every other job count and 72 of 73 native affines are
  equal to the bit.
- one rule for a point off the raster (item 12);
- a pose's pitch written by one function (item 13; last bits only);

  DONE 2026-11-14. `page_map.pitch_of(jacobian)` is the only definition
  of the pitch of a 2 x 2: the mean of the lengths of its two columns,
  in the order of operations all four old spellings had. A pose's pitch
  is that of its 2 x 2: `Pose.pitch_px` is a property now and no stored
  field, so a pose cannot carry a pitch other than its own (a test
  fixture did: 6.0 on a 2 x 2 whose pitch is 5.995); nothing in
  production reads it. A placement's pitch stays a stored field, since
  the snapshot, the analyzer and the events read it, and is written by
  `page_map.native_pitch_px(native_affine)` alone: at birth
  (`place_pass.run_window_pass`) and at every revision
  (`refine.revised_placement`, which both refinements reach through the
  store's fold and which left the birth pitch standing until now).
  Proof, tree before against tree after in two processes on 2,000
  seeded affines at four turns and four scales: every pitch written at
  birth, of a pose and of a placement, is bit-identical (about 98,000
  values); after a revision the stored pitch now equals the one function
  of the stored affine in all 32,000 cases, where it was the birth pitch
  in all of them, and 9,832 of those differ from the birth pitch, by 1
  or 2 units in the last place. Tests: `tests/test_h3_one_pitch.py`, 30
  items, among them a real K refinement and a real colour refinement
  folded through the store; 4 fail on the tree before the fix. What a
  last bit of a refined placement's pitch can reach: the snapshot's
  bytes; the region's median pitch and through it an aperture width,
  only where 0.7 times a pitch sits within a last bit of a half. A
  snapshot of the old tree keeps its birth pitches until the next
  revision.

  Measured, 2026-11-14: the slow lane, 3,010 passed, and
  `tests/_h3_decode_diff` against the probes' tree, 46 records, 0
  differ; at one worker the K strips at 2400 dpi (1,194 K refinements)
  and the colour sheet at 600 dpi (307 colour refinements) are the same
  decode, with every native affine, page field and job count equal to
  the bit (`measure/mapping_ab/README.md`).
- the aperture's pitch (items 11 and 13), which waits for the owner's
  answer to one question, below.

**The order of these, after a design pass on 2026-11-14.**
The list above is in the critic's order, which is
not the order this plan had. What changed it:

- **A pose fitted at an even aperture width sits half a level pixel
  late.** The aperture is a box of `w = max(1, round(0.7 * ppc))` pixels,
  made by `scipy.ndimage.uniform_filter`. For an even `w` that filter's
  sample `i` is the mean of the raw pixels `i - w/2` to `i + w/2 - 1`,
  so it is centred at `i - 1/2`. Placement fits its pose through that
  filter (`pose.window_pixels`), so the fitted origin is the place where
  the filtered raster must be looked up, not the place where the cell
  is: half a level pixel late on both raster axes, at every turn. The
  native affine carries that as `s/2` native px in its offset terms.
  Measured by the lead on the slow lane's cached K simulation, whose
  truth is exact, with no decode (record `k-complete-w1`, the centre of
  each placement against the render): at the native level (6 ppc, width
  4) the four placements lie (+0.500, +0.497) native px from the truth
  with a spread of 0.004; at 3 ppc (width 2, scale 2) nine lie
  (+0.81, +1.29) with a spread of 0.7, against +1.0 predicted; at 2 ppc
  (width 1) one lies (+0.13, +0.12), against 0 predicted. A read of the
  same parity compensates, because it looks the filtered raster up at
  the same late point. A read of the other parity is half a level pixel
  off the cell. On the five cases of `measure/mapping_ab` no read mixes
  parity; at 8 ppc a pooled pitch below 7.857 px would, and the print of
  2026-11-11 sits at 7.83 to 7.86. Whatever reads raw pixels at a pose's
  points (the analyzer's patches) reads half a level pixel off at an
  even width today.
- **The probes' half native pixel hides it.** The regional seed, the
  done gate and the contradiction alarm pass the true native point plus
  1/2 (item 9). At an even width and scale 1 the affine is late by the
  same 1/2, so the two cancel; that is the native level of four of the
  five cases. So the probes' fix alone would make the done gate wrong
  where it is right today, and the centre's fix alone carries the
  probes' error to every level. They are right as a pair: the centre
  first, then the probes, each measured against its parent.
- **The centre is fixed where a filtered crop is paired with its
  origin, not in the kernel.** An even-width box's samples lie half a
  pixel before the pixel centres; saying so at the crop's origin leaves
  every sampled value what it is today and moves the poses and native
  affines at even widths by exactly -1/2 level px. A centred kernel
  (weights 1/2, 1, ..., 1, 1/2) would also centre the samples, but it
  changes every sampled value at an even width, and the before and
  after on real captures would then test blur and position at once.
- The page field is read half a cell early: `plane_field.evaluate` takes
  cell indices `n` and reads the tile grid at `n/64 - 1/2`, where the
  cell's centre is at `(n + 1/2)/64 - 1/2`. At most about 0.009 px.
- A point off the raster gets one rule: the cell is dropped before
  sampling, on a cell set fixed per window. That keeps the page-field
  design's reason for refusing no pose candidate (its section on
  plane-as-K: a field value may never be an admission condition), since
  a fixed cell set refuses no candidate; one sentence of that design,
  "reject candidates one at a time", will need an amendment when the
  fix is built.

**Two questions for the owner; the first is answered.** The first: the
fix of the aperture's centre changes what a stored placement means. At a level whose aperture
width is even (the native level of 3-dot cells at 600 dpi, of 2-dot
cells at 2400 dpi) every native affine moves by half a level pixel, to
where the cell is. A snapshot written before the fix holds the late
ones, and the tree after the fix would read such a level half a level
pixel late until its placements are refined or placed again. The
snapshot has no version stamp by design. Three ways: a placement
carries which of the two it holds and an old one is converted when a
snapshot is read; a converter the operator runs once on an old
snapshot; or nothing, and an old snapshot is decoded afresh where it
matters. The lead's pick is the first, because the second cannot tell
a converted snapshot from one that is not, and the third fails without
a sign. The three probes read such a placement late by the same half
pixel. The owner, 2026-11-14: "Don't worry about old snapshots." So
nothing is built for them, which is the third way: a snapshot written
before the fix is decoded afresh where it matters.

The second, and nothing is built on it until he answers: should every
aperture take its width from the level's
declared ppc, or from each pose's own pitch? The declared ppc gives one
width per level, the same for the pose fit and every read, and removes
the region pitch with its five pools; it reverses the region-median
ruling of v1 and the collector's owner-local rule. A pose's own pitch
follows a print that came out at another size, but the pooled readers
then need one filtered crop per width, and the pose fit, which runs
before any pose exists, still needs the declared one. The critic's and
the lead's pick is the declared ppc. Once the centre is fixed, the
stake is a width step of one pixel at the boundaries
`(k + 1/2) / 0.7`, no longer a half pixel of position.

Only then: an estimator for `D`, and one for `S`. For `D`, the owner's
own study of the print of 2026-11-11, which came out at 97.87 % by
dropped dot lines, already holds what today's receiver does on those
pages (the main checkout's `scratch/typed-11-11/dots-2400/panel-state/`,
`SYNTHESIS.md` and `DIGEST.md`): one line in 46.97 dropped on both axes,
141 thinned cell rows and 98 thinned cell columns per page, each a step
of half a cell; one affine per window loses about 0.29 bit a cell,
about 86 % of it to the steps; the placements of the last full run lie a
median of 1.70 px from the true centres at 2400 dpi; stepped sample
positions recover 93 to 100 % of the reading loss. Truth per cell row
and column exists for page 7 at 1200 dpi (`lines-1200-p7.json`, version
2, and the tiles cache beside it). Not measured there: today's tree on
a damaged capture, and the K lane's evidence against the truth. A
measurement of this plan's own starts from those, not from a new
decode.

---

## 5. Open rulings

Ruled by the owner on 2026-11-13, in the glossary session:

- The whole is called "the mapping" ("sounds good"). That is the word of
  `docs/PAGE-FIELD-DESIGN.md` section 2.8 and of its invariant I7, with
  `lib/page_map` as the one home. This plan called the whole "the
  composite pose" until then, and was itself named
  COMPOSITE-POSE-PLAN until 2026-11-14. The design keeps its file name:
  it is the record.
- "Forward" is from the scan to the logical cell, and "inverse" is from
  the cell to the pixels on the scan and the paper. The page-field
  design and the code's comments have had the two words the other way
  round; the glossary session brought the design over
  (`docs/PAGE-FIELD-DESIGN.md` section 2.8), and this branch the docstring
  of `lib/page_map`. This plan
  and the code it adds say "cell to pixel" and "pixel to cell" in full.

Decided by the lead, as clear from the record:

- The native affine keeps its edge form, as ruled with the receiver's
  contract on 2026-08-28 and 29.
- Steps 1 to 5 move arithmetic without changing it. Reducing the
  spellings of one thing to one is a later step, because it moves last
  bits.
- The pose type and `CellFrame` move from `lib/composite.py` into
  `lib/page_map.py` once step 3b is done, so that one module holds the
  mapping. A move of names only, as its own commit. DONE 2026-11-14,
  with this plan's file, one test file and one parameter renamed after
  the glossary (section 4, after step 3b).

I7's wording: it kept "the pose's own reads with no field" as a category
beside the mapping. From steps 3 and 3b on, all of them but K's reads
(`calibrate.scan_points_yx`), placement's batched candidate scan and its
phase fit read their points through the mapping. AMENDED 2026-11-21
(STEP-TERMS-PLAN F0): the scan and the phase fit read through it too; K's
reads are the only ones left. AMENDED 2026-11-26 (SAWTOOTH-SPLIT-2026-11-26
section 3): the phase fit is its own arithmetic again (`pose._fit_phase`,
as before F0); the scan still reads through the mapping.
The invariant itself is unchanged. The
lead wrote the amendment on 2026-11-14, in `docs/PAGE-FIELD-DESIGN.md`
after the amendment of 2026-09-08: three sentences, which point to this
plan's section 4 for the list of what is left.
