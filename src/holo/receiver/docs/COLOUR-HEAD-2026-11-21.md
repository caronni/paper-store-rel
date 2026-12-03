# COLOUR-HEAD — the colour lane's head: what it is, how it is scheduled, why one window is too few, and what a refit while the lane grows or a head per window would cost and buy (study, 2026-11-21)

A study, not a design: nothing here is built. It was asked for after the second
stepped decode of page 7 (experiment 049, the untouched 2400 dpi scan) certified
C 2 / M 0 / Y 52 at 453 placements (the sister README says 51; the record's
report says 52) where the morning's decode of the same scan had certified
C 311 / M 8 / Y 599, with the colour read itself bit-identical across the
two trees (`measure/e049_colour_head/README.md` on branch
`claude/placement-sawtooth-ea6003`, 2026-11-21). The cause named there is the
lane-1 colour head: fitted once, on whatever lane-1 windows the lane's first fire
caught (about seven in the morning, one in the evening), and applied unchanged to
every later window until the lane became debt-free, which for run A came only
when placement stalled and for run B never. Two remedies are on
the table: a refit of the lane's head while the lane grows, or a head per window
fitted on the window and its halo, perhaps later smoothed into a colour field
beside the plane field. This study reads the head's design and code, the
scheduler's rule, the record of the two runs, and the owner's own prior rulings
and measurements, and values the two remedies. Paths are relative to the
repository root; `receiver/` means `src/holo/receiver/` and `conversion_docs/`
its `docs/conversion_docs/`. Every number is from a
file named beside it. The owner's decisions are listed at the end.

## 0. The finding in one paragraph

The head of a cmy8 lane-page is an 8-state class model in RGB plus three
calibration maps plus a context matrix, fitted on the known cells of the windows
the fitting fire covers (§1). A full 200-cell window holds about 1,170 known cells, but
about 970 of them are word sites in only two states (W and CM); the six other
states are carried by the 183 to 207 dust cells, about 33 each, half of them on
the fit side (§1.2). So a one-window head knows six of its eight classes from
typically 13 to 24 cells each, its calibration maps from about 200 cells, and
its context matrix is thin or refused for those states (§1.6). The scheduler fits the head at the lane's first
fire, on the windows that happened to have merged by then, and then only applies
it: a refit is priced 160 times the fits performed and runs only once the lane is
debt-free, which on a page placed by chaining comes only when placement stalls
(§2). The record shows exactly that (§3): run B's one-window head stood for the
whole of its twelve minutes; run A's seven-window head stood through 73
assemblies, from the lane's 29th window to its 298th, until placement stalled at
798 windows and a settled-lane refit ran at price 162. The
owner's own record already contains the pieces of the answer (§4): v1 refit the
region stack as labels grew; the port left the cadence as an open question; the
pricing study of 2026-09-30 named "window doubling" as a release rule and left it
unruled; the local-versus-global measurement on K found a per-window head adds
noise about a page-global one; the per-window photometric map pays on the HP
engine's mottle and as a residue arm, and costs certificates at 2 px a cell. The valuation (§5) is that a refit while the lane
grows, at the doubling of the lane's placed windows and at first-work price,
repairs the defect at about twice the cost of one whole-lane fit, touches the
lane's prepare, its fit fact and the fold and no ruling, and leaves the one-head-per-lane-page law
intact; a head per window does not repair the first windows' reads (their halo is
as empty as the lane was), costs a hundred times more fits and ten to twenty
times the cpu, amends the one-head-per-lane-page law of the port that R11
adopted, needs a new scale law across windows, and the record's evidence on
colour locality is mixed and, on this page, absent. The per-window measurement
that would decide the field question is named (§6) and costs minutes on run A's
record, on the owner's go.

## 1. What the head is

The format of page 7 is `1i300-cmy8-r0775x0850x0700-p120-v1@52x36`: family cmy8,
three toner streams C, M, Y, 52 x 36 tiles of 64 x 64 cells (3,328 x 2,304 cells),
120 pilot sites a tile (100 word sites, 20 dust), 3,976 payload cells a tile
(`receiver/format/identity.py`, `receiver/format/pilots.py:17-23`; the counts
printed by `identity.build_site_geometry` on that row). The receiver reads it at
three levels of the 2400 dpi scan: level 0 at scale 4 (2 px a cell), level 1 at
scale 2 (4 px), level 2 at scale 1 (8 px). The placement unit is the window, at
most 200 x 200 cells on a 160-cell step (`receiver/lib/geometry.py:12-13`): 21 x
15 = 315 windows a level on this page before subdivision. The colour subject is
the lane-page (capture, level, page), and the head is the object the glossary calls the colour head
(`docs/GLOSSARY.md:1084-1089`). For the cmy family CMY-DESIGN §2.7
(`docs/CMY-DESIGN.md:602-610`) states the law it adopted from cmy8: "calibrated
at EVIDENCE time, one head per lane-page (capture, level, page) — cmy8's locus
and cascade (R11, RULED 2026-10-10; the lane-page is `region_job`'s subject,
API.md): the QDA, the chain maps, the registration arm, the feature divisor and
the context matrix fitted once and applied to every window on the page". For
cmy8 itself, page 7's family, the law is the port's: one region assembly and one
fit per lane-page (`conversion_docs/10-colour-heads.md:47-67`;
`docs/COLOR-INTEGRATION-DESIGN.md:662-665`, "Adoption granularity for reuse is
the region").

### 1.1 The features and the frame

One cell gives three numbers: the R, G and B of the level raster at the cell's
scan point, read through a uniform box filter of the aperture's width (0.7 cell,
`receiver/lib/aperture.py:40`) and divided by the region's divisor (255 or 1,
one probe over every crop of the fit: `receiver/plugins/color_region.py:482-493`,
`color_region_anchor.py:68-77`). The scan point comes from the window's placement
through the level affine (`color_region.region_window`, `:674-697`). The pitch
the aperture is cut at is the median placement pitch over the fit's windows
(`:472-476`). Two arms sample the planes: the base arm at the pose, the corrected
arm through the page's standing plane fields (`:496-517`); on page 7 at the first
fire no field stood, so there was one arm, the base one.

The head travels as `LaneHead`: the fit, the pitch, the divisor, which arm won,
and the page-field revision it was fitted at (`color_region_head.py:124-146`).
"Carrying the five together is what lets a window that arrived AFTER the fit be
read by that head without re-fitting it." An assembly reads a later window
through exactly this frame (`color_region.head_features`, `:531-552`).

### 1.2 The labels

A cell is KNOWN from format truth (a word site or a dust site, whose state the
keystream fixes) or from a certified tile's re-encoded frame, and from nothing
else (`color_region.build_window_rows`, `:128-183`; `color_sites.certified_projection`).
On this format a word site prints W for '0' and CM for '1' (`pilots.py`,
`color_word_states`; `identity.py:300`, `word_states = (0, 3)`), and the 20 dust
sites of a tile cycle through the six other states C, M, Y, CY, MY, CMY
(`identity.py:96`, `CMY8_DUST_CYCLE = (1, 2, 4, 5, 6, 7)`; `pilots._cycle_dust`),
so one tile's pilots are the word's 100 sites in W or CM as its BCH bits fall
(about half each) and 3 or 4 dust of each other state. Counted through
`color_model.reference_states` on this row over every one of the 21 x 15 window
starts, a full 200 x 200 window holds 1,163 to 1,174 known cells: 413 to 522 W,
451 to 556 CM, and 183 to 207 dust, 31 to 38 of each of the six other states.
The known cells are split by site parity into a fit half and a held-out half
(`color_region_head.deterministic_fit_split`, `owner_selection`; `:177-191,
207-231`): about 250 W and 250 CM, and 8 to 31 of each other state (typically
13 to 24) on the fit side of one window, 4 to 23 (typically 10 to 19) on the
held-out side. Certified cells join as class labels at later fits only where all
three planes are known, which for cmy8 means a tile certified on C, M and Y
(`build_window_rows`, `:128-183`, `complete = known.all(axis=1)`); a certificate
on one plane feeds only the known bits the context counts (`color_region_ctx.py:204-207`).

### 1.3 The class model and the calibration maps

The detector is an equal-prior QDA over the eight ink states in the three RGB
features, fitted on the fit half: a mean per state and a covariance per state
shrunk toward the pooled covariance by `(n_features + 2) / count`
(`color_model.fit_qda`, `:143-200`); both halves must hold every state or the
region refuses (`color_region_head.fit_detector`, `:248-253`). Its raw per-plane
marginal, `log p(ink in plane k) - log p(no ink in plane k)` over the eight
states, is then calibrated per plane by a PAVA map fitted on the calibration
population: the dust cells and the certified cells of BOTH halves, the word sites
deliberately left out "so their structured W-heavy population cannot dominate a
deliberately balanced map" (`fit_detector`, `:266-271`, the kinds 1 and -1 of both halves;
`color_model.fit_cmy8_detector`, `:528-576`). A plane's map qualifies on floors
of 6 labels a class, 2 states a class and 3 labels a state (`color_model.py:18-24`,
`qualify_cmy8_support`); an unsupported plane emits exactly 0.0, an erasure
(`Cmy8Detector.llrs`, `:509-521`). A held-out loss (the mean negative
log-likelihood of the held-out half, with a word leg and a dust leg) is the
head's quality figure, and the three-way gate (total strictly better, neither
leg worse) decides between arms (`improves`, `:325-338`).

### 1.4 The context matrix

The context matrix is the head's one neighbour term. For each (state, plane) it
holds a curve over nine bins, the bin being the count 0..8 of the cell's eight
neighbours that carry provisional ink in that plane; the curve is added to the
state's log score before the marginal is taken
(`color_region_ctx.ContextHead.apply_states`, `:84-100`;
`conversion_docs/11-colour-planes-ctx.md:187-190`). Provisional ink comes from the
head's own read of the region, known bits winning where a cell is known, over the
region's cells deduplicated in patch order (`region_context_bins`, `:183-229`).
A cell whose eight neighbours are not all in the batch gets bin -1 and exactly
zero correction (`:91-92`, `:218-220`). Each curve is monotone in the direction
the state's plane bit fixes, fitted by isotonic regression and anchored to zero
mean (it carries shape, never level; `ordered_offsets`, `anchor_curve`,
`:238-296`), gated per curve on the validation half, and the whole matrix gated
by the three-way region gate (`_fit_one_curve`, `context_verdict`,
`:452-505, 613-651`). Its floors are 80 fit cells and 20 a class, 40 validation
cells and 10 a class, per curve (`receiver/lib/pava.py:31-34`; the classes being
the state against the rest among the cells with a complete neighbourhood in that
plane). Three
coordinate-ascent sweeps (`CONTEXT_SWEEPS`, `:33-37`). The matrix is 8 x 3 x 9
offsets with an applied flag per curve.

### 1.5 The fit, in one job

`region_job` (`color_region.py:291-380`) builds the rows of every window of the
lane-page, samples both arms, selects the arm by the gate, fits the detector and
its maps, fits the context matrix over every label of the region, and emits one
`ColorEvidenceRow` per window (the per-plane LLRs of its emitting cells, with the
window's held-out loss) and one `ColorLaneFit` carrying the `LaneHead`. A fit
that refuses (`stack.selected is None`) still publishes a `ColorLaneFit` with
`head_fitted=True` and no head (`:325-339`). The pooled context head across
captures is a candidate only where the run asked for it and holds more than one
capture (`pools_this_lane`, `:709-712`); page 7 has one.

### 1.6 What a one-window head has, in numbers

| part of the head | its population at one window | at seven windows | the floor it meets |
|---|---|---|---|
| QDA means and covariances, W and CM | about 250 cells each on the fit side | about 1,700 | every state on both sides |
| QDA means and covariances, the six other states | 8 to 31 cells each on the fit side, typically 13 to 24 (shrinkage 0.16 to 0.63 toward pooled, `color_model.py:177-178`) | about 120 to 150 | every state on both sides |
| PAVA maps, per plane | 183 to 207 dust cells (both sides), no certified cells yet | about 1,400 | 6 / 2 / 3 |
| context curves of W and CM | about 250 fit, 250 validation | about 1,700 | 80 / 20 / 40 / 10: met |
| context curves of the six other states | typically 13 to 24 positives on the fit side, 10 to 19 on the validation side, fewer with a complete neighbourhood | about 120 to 150 | 20 a class: about 28 % of the window-and-state pairs pass it on one window, 72 % do not |

The counts are `reference_states` over every full window of this format with
the parity split of `owner_selection` and the complete-neighbourhood test of
`_fit_one_curve` (`measure/e049_colour_head_record/count_labels.py`); the
seven-window column is seven times one window. So a one-window head's weakest
parts are the six rare classes of the class model, the calibration maps on
about 200 points, and the context matrix, which at one window fits curves for W
and CM and for about a quarter of the rare-state cases, then has to pass the
region gate; the sister measurement found no context matrix in run B's head
(`measure/e049_colour_head/README.md`, finding 3: "with no context matrix").
Every one of these populations grows linearly with the windows the fit covers.
The design's floor table for the cmy family's chain maps, which admit word
sites, says they "break even at ~2 tiles' furniture on U12, ~8 on B3/X10" and
"the gate, not the floors, protects yield cold" (`docs/CMY-DESIGN.md:1719`,
R11); cmy8's dust-only maps have no such measurement, and a window is about ten
tiles' dust.

## 2. How the lane schedules fits and assemblies

(The engine and store lines are the Opus reader's, checked against the files.)

### 2.1 Birth, seat, first fire

A Placement fact is born by a place job and folded at the engine's merge
(`receiver/engine.py:803-804`; `store_folds.py:515-533`). The colour descriptor
is `born_by=(Placement,)` with subject (capture, level, page)
(`color_region.py:772-775, 854-855`); the fold seats the subject at the price of
its stage (`engine.py:558-565, 429-439`). With no head standing, `_color_stage`
returns the assembly stage while debt exists (`:826-831`), so the first fire is
priced 15 + 2 x level, and `prepare_color` falls through to `region_job` over
every window of the lane-page because `head is None` (`:745, 756-769`). A fit is
therefore never priced 160 the first time.

The engine fills its workers at the loop top, waits with FIRST_COMPLETED, merges
every finished job in seat order, runs the close consult, then fills again
(`engine.py:209-246, 681-683`). `prepare` runs on the engine thread inside the
pop, before submit (`:765, 778`), and reads `lane_page_windows` then
(`color_region.py:724, 756`). So the first fit covers one window plus every other
Placement of that lane-page folded before that pop: in practice, the place jobs
that finished in the same wait. Which jobs are in the batch depends on how long
the engine thread was busy merging and preparing, not on anything the design
decides. That is the thread timing the sister measurement named: run A's first
lane-1 fire caught about seven windows, run B's one (§3).

### 2.2 Assembly

While a head stands, the lane has debt (a placed window no fire has covered,
`store.py:317-322`) and no refit is owed to the page field, a fire is an
assembly: `assembly_job`
applies the standing head to the debt windows only, through the head's frame,
and emits their rows; it fits nothing (`color_region.py:587-662`). Its context
bins are counted over the debt batch alone, so a cell whose neighbours are not in
the batch reads with no context offset (`:639-645`; the approximation stated in
381e0ddf). Priced 15 + 2 x level: in the ladder it sits between survey at 10 and
tiles at 20, ahead of every place rung at 40 to 120 and of cold placement at
250 / 260 plus 20 a depth rung (`docs/SCHEDULE.md:106-132`; `plugins/place.py:97-105`).
After a refused fit no head stands, and every debt fire is then a whole-lane
`region_job` at the same price, each counting in the refit ordinal
(`color_region.py:333-339, 745-769`; `store_folds.py:945-949`).

### 2.3 Refit

A refit, `region_job` over the whole lane-page, runs in two cases
(`_color_stage`, `:808-832`): when the head's page-field revision differs from
the page's standing one (`refit_owed`, `:797-805`; W8 R-D, "the colour head
refits once per REAL field change — never once per certificate",
`docs/PAGE-FIELD-DESIGN.md:1009-1013`), which outranks assembly and blocks it
until the refit runs; or when the lane is debt-free and something woke it. Both
are priced 160 x max(1, fits performed) + 2 x level (`_color_cost`, `:835-848`),
the ordinal being the store's count of fits the lane has performed, refused fits
included (`store_folds.py:945-947`). At 160 the refit sits behind every place
rung and ahead of refine (200) and the residue rows (210 to 241).

A lane becomes debt-free only when no Placement of the lane-page lands between
an assembly's pop and its merge; a Placement landing while the assembly runs
re-seats it at 15 + 2 x level (`engine.py:376-381, 835-838`). On a page that
places by chaining for two hours, that moment does not come while placement runs
(§3 confirms it for run B), and a 160-priced seat pops only when nothing cheaper
is live: not while place rungs keep re-seating at 40 to 120.

### 2.4 What a refit replaces, and what it leaves

A row is one `ColorEvidenceRow` per (capture, level, page, patch ordinal), last
write wins by default (`store_folds.py:784-805`; an identical row neither writes
nor wakes, and the measurement hatch `HOLO3_COLOR_ROW_ADOPT` can refuse a row). A refit re-reads every window of the
lane-page and replaces every row that still has emitting cells; each changed row
bumps the generations of the tiles its cells cover and wakes them, so `tiles.scan`
re-attempts at 20 + 2 x level (`store_folds.py:806-813, 916-926`;
`tiles_sched.py:44-45, 117-146`). Certificates are never revoked; a certified tile is
suppressed from emission and its cells become known labels (`color_sites.py`,
`suppressed_tile_codes`). Measured on two paper sheets, every colour row was
written exactly twice in a run, once by assembly and once by the lane's single
refit, with 96.6 % and 87.7 % of the second writes improving the held-out loss
(`measure/sched_trace/LOGLOSS-2026-09-20.md:127-155`; `receiver/docs/API.md:1131-1133`).

Neither the head nor the rows are in the snapshot (`snapshot.py:55-65`): a
resumed run starts with no head and refits over every replayed window at its
first fire.

### 2.5 What keeps windows on one scale

One head per lane-page (`store.py:167-168`), the pitch median and the one
divisor probe of the fit, and the head's frame carried into every assembly. A
tile's cut gives every cell to the first covering row in the order (held-out
loss, extent, region index), the lowest loss first, and within one lane never
sums rows (`plugins/tiles.py:241-272`; `lib/owners.py`); every row of a
single-lane cut therefore comes from the same lane-page head, apart from rows an
earlier head wrote and a refit has not yet rewritten. Across captures the union
sums each capture's LLRs on the assumption that each is bounded by its own label
count (`tiles.py:384-397`). `window_loss` is computed per window with the
lane-page's one model on the window's parity-1 known cells and falls back to the
fit's global loss (`color_region_head.py:403-423`), which is the owner rank
above; the context population and `refit_owed` are per lane-page.

## 3. The record: page 7, runs A and B

Read from the four records' `events.jsonl` and `facts.npz` by an Opus reader
(`measure/e049_colour_head_record/`, its README; every number below is from
its `out_fires_*`, `out_coverage_*`, `out_merge_seq_l1.txt`, `out_totals.txt`,
`out_extra_A.txt`). The records carry no wall clock; "cum cpu" is the summed
cpu of the jobs done before an event. `ColorLaneFit` and `ColorEvidenceRow` are
not in the snapshot (`receiver/snapshot.py:12-14, 55-66`), so the windows a fit
covered are counted from the `tiles.scan` seats its rows birthed: a window
counts as covered when every tile wholly inside it got a seat in that fire's
merge.

### 3.1 The runs

| run | tree | stopped at | lane-1 first fit: windows, cpu | lane-1 fires after it | lane-1 refits (placements; price; cpu) | certified C / M / Y at 453 placements | at the stop |
|---|---|---|---|---|---|---|---|
| A, the morning's decode | 1ad387ee (wave 3) | 2 h 16 min, 1,200 windows | 7 windows, 1.22 s | 73 assemblies, 0.08 to 2.2 s each (most under 0.75), median 2 windows | 798; 162; 60.6 s. Then 1,200; 322; 141.5 s and 1,200; 482; 151.8 s | 311 / 8 / 599 | 1,411 / 597 / 1,390 |
| B, the evening's | 6858f6b9 (waves 4 and 5 on main) | 12 min, 453 windows | 1 window, the corner (0, 0, 200, 200), 0.14 s | 72 assemblies | none | 2 / 0 / 52 | 2 / 0 / 52 |
| bisect, wave 4 on main | bac72d0a | 13 min, 718 windows | 1 window, (0, 1120), 0.18 s | 81 assemblies | none | 4 / 0 / 231 | 49 / 0 / 492 |
| bisect, wave 3 on main | 57097605 | stopped at 266 windows | 7 windows, the same seven as A, 1.18 s | 8 assemblies | none | 93 / 3 / 186 at 260 | |

Lane 0 fitted on one window (its first) in all four runs and certified about
equally (A 1 / 0 / 29 at 200 placements, B 0 / 0 / 29). Run A's lane 2 fitted
on six windows (strictly counted; eight by the looser assignment) at placement
517, the lane's 15th.

### 3.2 The first fire's catch is the merge round

The colour subject of lane 1 is seated in the merge of the lane's first
placement and pops at the next fill (§2.1). In run A the seat was made in P1's
merge (event 33983); the first eight lane-1 place JobDones followed back to back
(33991 to 34037, no other JobDone between them), 29 lane-1 placements and 98
JobDones lie between the seat and the colour JobDone (34469), and the fit held
the first seven of them, counted from the tile seats its rows birthed, not from
any gap in the events. In run B one lane-1 placement merged (29658) before the
colour job popped; the seven place JobDones that followed (29661, which placed
nothing, and 29671 to 29701, six placements) merged while the 0.14 s fit ran,
too late for a fit that had read the store at its pop. Wave 3 on main shows run
A's shape, wave 4 on main run B's. Nothing in the design decides this; the batch
is whatever finished while the engine thread was busy.

### 3.3 Assemblies, and when the lane settled

Run A's lane 1 fired 73 assemblies between its fit at the lane's 29th window
and placement 798: 0.08 to 2.2 cpu-s each, most under 0.75, covering a median
of 2 windows (0 to 18 by the seat assignment), birthing 0 to 142 tile seats.
The head never changed in that stretch: 270 windows were read by the
seven-window head. The lane became
debt-free only when placement stalled: placements 1 to 798 were done by cum cpu
3,790 s and placement 799 came at cum cpu 26,815 s, the ladder's rows in
between. In that stall every lane's first refit ran at 798 placements: lane 0 at
160 (42.2 cpu-s over 204 windows), lane 1 at 162 (60.6 cpu-s over 298 windows,
0.20 s a window), lane 2 at 164 (76.8 s over 296). The first two came before the
page's first FieldSolved event (141238), so they were settled-lane refits, woken
by a certificate or a pose revision (both wake the lane; the events do not say
which); lane 2's came after it. The refits at prices 320 to 484 ran at 1,200
placements with 125 to 169 cpu-s each (0.25 to 0.48 s a window, the certified
cells now labels), after the second and third field solves (144496, 268863):
field-owed refits by the order of events (inferred). Run B's lane 1
never settled in its twelve minutes; its lane 2 never fired.

### 3.4 What the record says the refit at 798 bought

Directly, little: between run A's lane-1 refit and its lane-2 refit, lane-1
`tiles.scan` minted C 9 / M 7 / Y 1; from there to placement 799 the ladder's
rows (`tiles.local`, `planek`, `swim`, each with its own transient fit) minted
lane 1 C 401 / M 65 / Y 153 and lane 2 C 274 / M 224 / Y 165. Run A's 3,398
certificates came from `tiles.scan` 1,767, `planek` 732, `local` 648, `swim`
194, `retry` 57; run B's 54 from `scan` 46 and `retry` 8, the ladder never
reached. By plugin, run A's 50,266 cpu-s went to `swim` 12,692, `planek`
11,631, `local` 10,610 (the three residue rows, 69 %), `retry` 5,064,
`refine.color` 4,174, `scan` 2,093, `place` 2,001 and `color` 1,152 (2.3 %);
run B's colour lane was 1.4 % of its cpu.

### 3.5 Certificates by lane against placements

| run | placements | lane 0 C / M / Y | lane 1 | lane 2 | total |
|---|---|---|---|---|---|
| A | 200 | 1 / 0 / 29 | 0 / 0 / 0 | | 1 / 0 / 29 |
| A | 300 | 1 / 0 / 29 | 150 / 3 / 262 | | 151 / 3 / 291 |
| A | 453 | 1 / 0 / 29 | 310 / 8 / 570 | | 311 / 8 / 599 |
| A | 600 | 1 / 0 / 29 | 370 / 14 / 687 | 54 / 53 / 71 | 425 / 67 / 787 |
| A | 798, before the first refit | 1 / 0 / 29 | 370 / 14 / 687 | 128 / 150 / 212 | 499 / 164 / 928 |
| A | 798, through the stall | 139 / 16 / 88 | 780 / 86 / 841 | 437 / 439 / 379 | 1,356 / 541 / 1,308 |
| A | 1,200 | 146 / 19 / 93 | 800 / 94 / 865 | 465 / 484 / 432 | 1,411 / 597 / 1,390 |
| B | 300 | 0 / 0 / 34 | 0 / 0 / 16 | | 0 / 0 / 50 |
| B | 453 | 0 / 0 / 34 | 2 / 0 / 18 | | 2 / 0 / 52 |
| wave 4 on main | 453 | 1 / 0 / 44 | 3 / 0 / 187 | | 4 / 0 / 231 |

### 3.6 The mechanism, from the sister measurement

On the same records the receiver's own read, run as a library on the same
windows with both trees, is bit-identical (`measure/e049_colour_head/README.md`,
E1 to E3), and run B's placements read as well as run A's. On 27 windows' tiles
of the top two rows: A's actual head (seven windows, with context) certifies
C 38 / M 1 / Y 76; A's head refit on 29 windows 38 / 4 / 88; A's first window
alone 0 / 0 / 35; B's actual head (one window, no context) 0 / 0 / 6; B's first
seven windows 33 / 1 / 70; the below-floor count is the same under every head
(E3). So the step from one window to seven is the whole of the collapse, and
seven to 29 is a modest gain beyond it, which agrees with what the refit at 798
minted (§3.4). The library's fit cost 0.15 cpu-s for one window, 0.94 for five,
1.20 for seven, 1.61 for ten; the run's own fits cost 0.20 s a window at 798
placements and 0.25 to 0.48 with certified labels.

## 4. Prior art: what the owner's record already says

1. **v1 refit the region stack as labels grew, and the port left the cadence
   open.** `conversion_docs/11-colour-planes-ctx.md:460-464`, §8 question 1:
   "holo1 refit the region stack per lane as certified labels grew. In holo3's
   frontier loop, when does a region-fit job re-fire — on a threshold of new
   certified labels in the region, per rung, or both?"
2. **The 160 price (2026-08-29 night).** The owner: "price colour refit at 160,
   and remove the 40k context label cap (but price re-runs high. (the worker
   receives the previous cost and run ordinal and can adjust cost accordingly."
   (`conversion_docs/RULINGS-NIGHT.md:10-15`). The thrash it stopped was refits
   at every fire.
3. **Assembly is first work, not a refit (2026-08-30/31, 381e0ddf and
   e6b06de2).** Measured defect: every fire after the first was priced as a
   refit, so a window placed later got its first colour evidence at 160 x the
   fire count, behind cold placement, and half the colour certificates landed
   after 95.2 % of placement. The split moved that to 10.6 %. The commit states
   the approximation of an assembly's context bins and says "the next re-fit,
   which sees the whole lane, replaces every row it wrote". What it did not say
   is when that next refit comes on a page that settles only when placement
   stalls (§3.3).
4. **W8 R-D (2026-09-08, the lead's ruling, vetoable item by item;
   `docs/PAGE-FIELD-DESIGN.md:4-9`).** "The colour head's assembly stage may not
   clear a refit debt." (`:1048-1049`). A lane owing a refit to a new field
   revision refuses assembly until the refit runs, which "left 118 of sheet F's
   636 windows without first colour evidence until price 320–486"
   (`receiver/docs/PRICING-ESCALATION-2026-09-30.md:112-122`).
5. **The pricing study's ruling 10, open (2026-09-30).** "Colour refit release;
   W8 R-D: (a) release on field move / window doubling / plane residue halving,
   R-D kept; (b) only a field-owed refit at a flat 160; (c) (a) + reopen R-D;
   (d) today" — recommended "(d) until D3; then (b) if F's or J's late windows
   waited at a justified cost" (`:471`, `:360-364`); the header says "Nothing
   here is ruled", and of D3 ("simulate colour refit release per plane on I, F, J
   with its re-read cost", `:489`) no record was found. Window doubling was named
   there as a release rule for the settled refit; today's defect is the fit
   before any refit, which that study did not see.
6. **R11 (2026-10-10, "we follow cmy8").** The cmy family adopts cmy8's law: one head per
   lane-page, fitted once and applied to every window; "the per-tile levels are
   the EXISTING residue rows (`tiles.local` reruns the head over one failed
   tile's windows; ...) — no per-tile standing fit, no new region type"; per-tile-first calibration discussed and
   not taken, "a lone tile's pilots cannot carry a nonparametric map"
   (`docs/CMY-DESIGN.md:1719, 1567-1571`).
7. **E9, local versus page-global calibration, the K instance (2026-08-23).**
   Refit the head on the window holding a residue tile plus a halo, with
   certified labels, against a page-global refit: zero certificates from every
   arm, order page-global > 2-window halo > 1-window halo > window-only; "the
   per-window head is not tracking a toner field; it is adding noise about a
   page-global one"; what paid was dense certified labels, not locality
   (`docs/TOOLBOX-INVENTORY.md:1286-1330`;
   `receiver/docs/COLOR-REDESIGN.md:68-76`, "E9 on K, E3' on colour: the arm
   ordering is page-global > halo-2 > halo-1 > window at BOTH lanes"). E3' is
   the AltaLink colour sheet, whose toner is uniform, where the page-global head
   beat a per-stratum oracle (`docs/INDEPENDENT-PLANES.md:1164, 1237`); the
   halo ladder itself was run on K only, and its colour instance is recorded as
   owed.
8. **A3, the per-window photometric map (v1, 2026-08).** A gain and offset per
   RGB channel per window toward the region QDA's class means: +46 certificates
   ladder-side on hp c3-cmy8, whose "cm-scale C/M mottle plus process banding"
   was the measured reason the arm exists, and +6 and +7 as a residue arm on hp
   c3-cmy8 and xerox c2-cmy8; it cost certificates at 2 px a cell, fired on
   noise, and no applicability floor separated help from harm, so it is
   override-only in the residue row `tiles.uplift` (`docs/TOOLBOX-INVENTORY.md:1110-1145`;
   `receiver/plugins/color_photometry.py:1-60`; `color_arms.py:1-70`). Its halo
   lesson: "a neighbour's cells are evidence about the NEIGHBOUR's photometry"
   (own-window-only +27 against +14.7 at the smallest halo weight).
9. **The transient local head exists already, and the record for it on colour
   is positive.** `tiles.local`'s colour arm runs `region_job` over the windows
   covering one failed tile, uses the rows once and folds nothing
   (`receiver/plugins/local_ctx.py:14-60, 549-571`), because "the crop-parity
   batteries found tiles that fail full-sheet under both receiver generations and
   certify from a crop" and "a crop is an accidental local head" (`:21-29`);
   `tiles.swim` and `tiles.uplift` do the same over their own window sets. Priced
   220 x n and later: residue rows, 69 % of run A's cpu (§3.4), and 648 of its
   certificates from `tiles.local`.
10. **The page's homogeneity, measured on this page and its clean twin
    (`scratch/typed-11-11/dots-2400/panel-state/`, 2026-11-12/13).** The
    pilot-trained equaliser's weights carry across the 180-degree turn of the
    control sheet with at most 0.18 points of cell error lost (weight cosine
    0.99), and from page 7 to the control with magenta whole (0.25 points at
    most) and cyan and yellow in part (0.1 to 0.9 points)
    (`real/control-e046/equaliser-null/README.txt:124-136`). The receiver's own
    head, run as a library with a truth-fitted geometry, was in every run fitted
    on one half of the page by tile rows and applied to the other half
    (`equaliser-null/notes.txt:12`); the held-out errors sit 0.1 to 0.4 points
    above in-sample (C / M / Y 3.24 / 2.07 / 5.37 against 3.15 / 1.80 / 5.05 on
    the control, `notes.txt:24`; 2.29 / 2.31 / 4.43 against 2.11 / 2.18 / 4.08
    on page 7 at the stepped geometry, `notes.txt:32`, `table.txt:157-159`).
    What the record measures varying across page 7 is registration and one band:
    the plane offsets, median C (-0.89, +1.62), M (+0.98, -1.07), Y (+0.02,
    -0.57) px, up to 4.8 px, with a strip spread of 0.6 to 0.95 px
    (`thin-real/README.txt:24-28`); the cyan band at tile columns 10 to 13 where
    C reads 7.4 % wrong against 0.66 % outside even through the equaliser (46 of
    the 48 cyan tile-planes below rate sit there; `thin-real/verify/README.txt:124-138`);
    the thinned rows and columns; the scanner's chip joints. On the clean control
    sheet the C-M registration runs as a wave of about 87 mm along x (C-M dy from
    -0.14 to -0.83 dots) whose low points sit at that sheet's cyan-failure columns
    (`scanner-null/README.txt:91-100`). No measurement of toner density or paper
    varying across a sheet exists, and no run fits the receiver's head on one
    200-cell window and reads another.

## 5. The two remedies, valued

### 5.1 A refit while the lane grows (the doubling rule)

(The tail MEASURED 2026-11-22, §9: the head is saturated by 64 windows, the tail loses nothing.)

**Mechanics.** The standing head carries the number of windows its fit
covered: `ColorLaneFit.assembled` lists them per fire, but the fold keeps only
their union and the fit count (`store_folds_color.py`), so the count needs a
carrier, a field of `LaneHead` set where `region_job` builds it
(`color_region.py:376-379`). While a head stands, the lane has debt and no
field-owed refit, `prepare_color` runs `region_job` over the whole lane-page
instead of `assembly_job` whenever the lane's placed windows number at least
twice the standing head's fit count; otherwise it assembles as today. The stage
and the price are unchanged: it is the assembly stage at 15 + 2 x level, because
a head fitted on few windows is still first work for the lane, by the reading of
2026-08-30. The field-owed refit and the settled refit stay as they are, and W8
R-D stays. (2026-11-22, the review: the count is the FIT BASIS, a store cell
`color_lane_fit_windows` every fit sets, accepted or refused, growth or settled,
the form the pricing study of 2026-09-30 designed as B2 for K and recommended under its ruling 6,
which nothing there rules; the head stays a read frame.)

**Cost in fits.** With a first catch of n0 windows and N windows in the lane-page
at the end of placement, the growth fits come at 2 n0, 4 n0, ... while that is
at most N: about log2(N / n0) fits, the last over at most N windows, their total
about twice the last one. On page 7's lane 1 (354 windows placed) from one
window: fits at 2, 4, 8, 16, 32, 64, 128 and 256 windows, nine fits with the
first, 511 window-reads in all; from seven windows: at 14, 28, 56, 112 and 224,
six fits, 441 window-reads. At the run's own 0.20 cpu-s a window (§3.3) that is
about 100 cpu-s a lane, and 130 to 250 at the 0.25 to 0.48 s a window the run
paid once certified cells were labels; three lanes, three to seven hundred
cpu-s, against run A's 50,266 cpu-s (about 1 %) and its colour lane's 1,152
(§3.4). Each growth fit replaces every row of the lane-page, so every tile the
lane covers is re-scanned once per fit at 20 + 2 x level; at run A's 0.103 cpu-s
a scan (20,322 scans, 2,093 cpu-s) the nine waves over a lane of up to 1,872
tiles sum to about 400 cpu-s, most of it in the last two waves. Those re-scans
are the yield itself, not an overhead.

**Effect on the first windows' reads.** In run B the six windows that merged
right after the first fire (§3.2) would have made the lane's second fire a
seven-window fit, run A's head within seconds of run B's first. The first window is
re-read by the two-window head at the next assembly wake (seconds after its own
fire), by the
four-window head after that, and by a head of the sister measurement's
seven-window quality within the lane's first dozen placements; E3's table puts
the one-window head at C 0 / M 0 / Y 6 and the seven-window head at 33 / 1 / 70
on the same 27 windows' tiles. The windows of the first row of the page, which
run B never read well, are read by a head fitted on the whole row at the 16- and
32-window fits.

**What it touches.** `prepare_color` (the growth test and the fallback assembly
after a refused growth fit), `region_job` and `assembly_job` (the `growth` flag and the
fallback's reason), `ColorLaneFit` (one flag), `store.py` (the fit basis cell and its
accessor) and the fold in `store_folds_color.py` (the basis set by every fit, the
ordinal untouched by growth fits); about a dozen tests of `test_h3_plugins_color.py`
and the engine test of `test_h3_field_lifecycle.py`, the store-cell lists of
`_h3_facts.py` and `test_h3_store_wakes.py`; SCHEDULE.md's assembly entry, API.md's
lane note and module table, and CMY-DESIGN §2.7's "fitted once" sentence. It touches no ruling: one head per
lane-page (the port's law, R11 for cmy), the assembly price (2026-08-30), the
160 ordinal (2026-08-29), W8 R-D, the gauge and the arms are all as they were.

**One decision inside it: the ordinal.** Today every fit performed raises the
refit ordinal, so the field-owed refit of a lane that has grown through nine
fits would be priced 1,440 + 2 x level and, since assembly may not clear a refit
debt, would hold the lane's new windows without first evidence behind everything
down to cold placement at 250 / 260 and more: the sheet-F defect of 118 windows,
nine times heavier. So a growth fit must not count toward the ordinal: it is first
work, and the ordinal was made to stop a thrash that a log2 cadence cannot
produce. The alternative is ruling 10's option (b), a flat 160 for the field-owed
refit; either keeps the sheet-F cost where it is.

**The identity gate.** The gate compares a deterministic record (workers 1) on
status, exit code, payload sha, certificate signature and the attempt log, and a
pooled record on status, exit code, payload sha and the user bits of the
certificates both sides hold (`receiver/tests/_h3_decode_diff.py:8-15`). On
every sim whose first colour fire catches fewer than half the lane's windows,
the growth fits change the rows and so the attempt log, and the gate will report
those deterministic records as differing; the bar at the build is the payload
and the certificate signature identical on every record, as they were across
381e0ddf, with the attempt-log mechanism named for each record that differs, as
that commit did when it moved its goldens.

### 5.2 A head per window on the window and its halo

(MEASURED 2026-11-22, §9: worse than the lane head on every window; closed.)

**Mechanics.** A head per window, fitted on the window and its placed
neighbours (a ring of up to nine windows on the 160-cell step, a 520-cell
square, about 66 tiles and 7,900 known cells when full),
refit when the ring doubles; each window read by its own head; later, perhaps,
the heads' parameters smoothed across the page as a field beside the plane
field.

**Cost in fits.** N heads a lane-page, each a fit over up to nine windows (about
1.5 cpu-s at the library's rate, more as certified labels join), refit as the
ring fills from one to two, four and nine neighbours: three to four fits a
window, 350 windows a lane: about 1,500 to 2,000 cpu-s a lane, 5,000 to 6,000 a
run, ten to twenty times the doubling rule, about 10 % of run A's cpu; the
re-scan waves are per window and sum to about the same as the doubling rule's.

**Effect on the first windows' reads.** None that the doubling rule does not
give, and less: the first window's ring is empty when it is placed, so its first
head is the one-window head of run B, and it improves only as its own
neighbours arrive, which on a page placed by chaining is the same growth as the
lane's but confined to the ring. In the lane's first minutes the lane-wide head
and the ring head see the same windows; the ring head never sees more.

**What it buys.** Locality: a head that follows the page where the page's
photometry varies. The record on that is mixed. Against: on K the per-window
head "is adding noise about a page-global one" (E9, zero certificates from every
local arm, page-global best), and on the AltaLink colour sheet the page-global
head beat a per-stratum oracle (E3'); the per-window photometric map's own halo
lesson is that a neighbour's cells describe the neighbour; on this page the
equaliser's weights carry across the turn and the receiver's own head carries
across half the page at 0.1 to 0.4 points, and what the record measures varying
is registration and one band that no photometric map fixes (§4.10). For: the
per-window photometric map paid +46 on the HP engine's mottle and +6 / +7 as a
residue arm; crops, accidental local heads, certify tiles the full sheet fails,
which is why `tiles.local` exists (§4.9); and on the faint cmy page "tiles.scan
failed hi on EVERY tile, outside the band too — the page-wide colour head thrown
by the band" (`receiver/docs/CMY-RECEIVER-PLAN.md:405-407`). The design's
answer to that mix was to put locality in the residue rows, transient and per
failed tile, under the page-wide head (R11's reading of the port). Whether this
page's head parameters vary across the page is not measured (§4.10, §6).

**What it costs beyond cpu.** The one-head-per-lane-page law is amended; the
tile cut's owner rule orders the covering rows by held-out loss, a loss every
window now gets from the one lane-page model, and would order losses of
different models; the context bins, the
pooled context population, `refit_owed` and `window_loss` are per lane-page and
become per window; the store gains a head per window; the overlap zones (40
cells on a 160-cell step) read through two heads whose calibrations differ by
their own sampling noise. Every piece exists today in transient form in
`tiles.local`, `tiles.swim` and `tiles.uplift`, which is where the design put
locality (R11: "the per-tile levels are the EXISTING residue rows").

**The colour field.** A smooth field of head parameters is the principled form
of locality; it needs, first, evidence that the per-window parameters vary
smoothly and by more than their sampling noise (E9's finding on K was the
opposite: scatter with "no spatial structure at all"). That evidence does not
exist for colour; §6 names the measurement that produces it.

### 5.3 Side by side

| | refit while the lane grows (doubling) | head per window with halo |
|---|---|---|
| repairs the first-fire defect | yes: the first window is re-read within seconds, the first row by the 16- and 32-window fits | no: the first head of every early window is the one-window head; it grows only with its ring |
| fits a lane-page of 354 windows | 6 to 9, about 100 cpu-s early and up to 250 with certified labels | 1,000 to 1,400, about 1,500 to 2,000 cpu-s: a hundred times the fits, ten to twenty times the cpu |
| rulings touched | none (the port's one head per lane-page and R11, the assembly price, the 160 ordinal, W8 R-D, the gauge, the arms stand) | the one head per lane-page (the port's law, R11 for cmy); a new scale law across heads |
| code touched | `prepare_color`, `region_job`, `LaneHead` and `ColorLaneFit` (a field and a flag), the fit-count fold, about ten tests, three docs | store, fold, descriptor, cut owner rule, context bins, pooled ctx, refit debt per window, tests, docs |
| what the record says about its mechanism | E3: 1 -> 7 -> 29 windows reads C 0 / 38 / 38, M 0 / 1 / 4, Y 6 (35) / 76 / 88; the H and I sheets: the refit improves 87 to 97 % of rows | mixed: E9 on K and E3' on the AltaLink against; A3 on HP mottle and the crop batteries for; this page: the head carries across half the page at 0.1 to 0.4 points; per-window variation unmeasured |
| risk | growth fits must stay out of the refit ordinal; attempt logs change on the sims | scale mixing in overlaps; a head per window fires on noise where A3 did; the field needs evidence that does not exist |

## 6. Recommendation, and what is measured next

Build the doubling rule first, at first-work price, with growth fits outside the
refit ordinal. It repairs the measured defect on the mechanism the record
supports, at under one per cent of a run's cpu, and leaves every ruling in
place. The head per window is not a repair of this defect; the record's evidence on
colour locality is mixed and on this page absent, and the design already keeps
locality in the residue rows; it stays a question, and the question is
answerable cheaply: the sister instrument (`measure/e049_colour_head/read_lane.py`,
the receiver's own read as a library on run A's planes and placements) can fit
a head per window and per ring over the 354 lane-1 windows of run A (238 of
them common with run B) and score
each head on its own window, on its ring and on the whole lane against the
page's truth, in minutes of cpu, which gives the head parameters' variation
across the page and their sampling noise at one, nine and all windows. That
measurement decides whether a colour field is worth designing; it does not
block the doubling rule, and the doubling rule does not prejudge it.

If the owner says build: the change on this branch; CMY-DESIGN §2.7's "fitted
once and applied to every window on the page" amended, dated and reasoned;
SCHEDULE.md's assembly entry; API.md's lane row; tests in the fast lane for the
trigger (the fit count carried, the doubling test, the ordinal untouched by a
growth fit, assembly below the doubling), the slow lane, the identity gate with
each reclassified record named; the qualification on page 7 against run A
(3,398 certificates in 2 h 16 min; C 311 / M 8 / Y 599 at 453 placements) and
no regression on the lab-repaired twin (`scratch/typed-11-11/run-p7-reinserted.2258/`),
every decode on the owner's go, from an exported tree, capped, with `--diag 8023`.

## 7. Decisions owed to the owner

1. Build the doubling rule (the pick), or the head per window, or neither.
   (2026-11-22: the head per window is closed by measurement, §9.) The owner,
   2026-11-22: build the doubling rule (ruled, "go for your plan").
2. The factor: two (the pick, log2 N fits, total about twice the last fit), or
   another; or a first fit that waits for a minimum, which the 2026-08-30 record
   argues against (the latency it cured). The owner, 2026-11-22: factor two
   (ruled).
3. The ordinal: growth fits do not count toward the 160 x refit price (the
   pick), or they do, or the field-owed refit goes to a flat 160 (ruling 10 b).
   The owner, 2026-11-22: growth fits do not count toward the ordinal (ruled).
4. The per-window library measurement on run A's record: run it (the pick,
   minutes, no decode), before or after the build, or not. (Run 2026-11-22 on
   the owner's go, §9.) The owner, 2026-11-22: run (run 2026-11-22, §9).
5. The certificates as labels: the owner, 2026-11-22, on a cap of their share: "we
   don't even understand the failure mode yet, too early of suppressing symptoms";
   the failure mode is §10, the context fit's bins own the fix, docs/TODO.md.
   Built 2026-11-22.

## 8. Not determined

The windows of run A's first lane-1 fit are counted from the tile seats its
rows birthed (seven), not from a persisted `ColorLaneFit`, which the snapshot
does not hold; whether the refits at 798 were woken by a certificate or by a
pose revision is not in the events (both wake the lane), only that they ran
before the first field solve; the head parameters' variation across this page
(§6); whether the doubling rule changes any sim's payload or certificate set
(the identity gate answers at the build).

## 9. Amendment 2026-11-22: the per-window measurement, and the doubling rule's tail

On the owner's go ("measure out the per window thing") and his question of the same
message ("after 50 %, it will never run again? and not running during half the gains
seems like a lot?"), the receiver's own read was run as a library on run A's record,
lane 1, 354 windows (`measure/e049_colour_head_window/README.md`, its tables and
its verification). What it changes here:

- **§5.2 is closed.** A head fitted on a window alone reads that window worse than
  the lane head on 353 of 353 windows for C and M (median cell error 0.128 / 0.133 /
  0.144 against 0.084 / 0.088 / 0.091), and reads its ring's other windows no worse
  than its own: its defect is labels, not locality. A head on the window and a ring of
  25 windows is within 0.004 to 0.006 of the lane head and still worse on 92 to 98 %
  of windows. The page's photometry does vary, by an RMS of 0.005 to 0.009 of the
  state means with a gradient down the page, and that variation is worth less than
  the ring head's margin; the cyan band is worse under every head. A colour field has
  nothing measured to win on this page.
- **§5.1's tail loses nothing.** Heads on the first n windows in commit order reach
  the lane head's read by n = 64 (18 % of the lane): cell error 0.095 / 0.098 / 0.114
  against 0.094 / 0.097 / 0.114 at 354, block certificates 69 / 7 / 101 against
  71 / 9 / 102 of 180 a stream. The fits at 128 and 256 and the growth past them move
  C and Y by about 0.001 and M by up to 0.006 (0.098 at 64, 0.103 at 128, 0.097 at 354),
  and the block by two certificates. The rule's value is its first six fits, and
  that is what the record's collapse was about (one window to seven: C 0 to 56 on the
  block).
- **The other half of the gains, the certificates, do not help the head.** The lane
  head refit with run A's certificates as labels reads the cells that remain
  uncertified worse than the pilots-only head: on the common cells 0.121 / 0.125 /
  0.153 with the 121 fully certified tiles standing at placement 798, 0.108 / 0.130 /
  0.138 with all 570, against 0.111 / 0.115 / 0.134; on the block's tile-streams not
  given it certifies fewer (C 7 against 11, Y 0 against 5 at 798). The labels are
  right (0 of 20.4 million bits wrong); the total held-out loss falls as they come,
  while the receiver's own held-out legs on the pilots worsen (word 1.005 to 1.040,
  dust 0.916 to 0.992), so the gate's total does not see it and its legs do. The
  certified tiles are the clean ones, in a few column bands and never in the cyan
  band, and their cells outnumber the pilots 37 to one for the rare states; inferred:
  they move the model away from the cells still to be read, which the pilots represent
  at every tile. So a trigger on the lane's label count would buy nothing
  here, and the design's own population for the settled refit (CMY-DESIGN §2.7, "plus
  certified cells read from the store at fire time") is a question of its own, on
  more pages than this one; it is not part of the doubling rule's build, which fits
  as today's fit does.

- **The plane field is the largest lever on this page's read** (the same instrument,
  run A's final field fed to the read, `measure/e049_colour_head_window/README.md`
  §4b): the gate adopts the corrected arm, the cell error falls by about 40 % on every
  plane (pilots only: 0.111 / 0.115 / 0.134 to 0.066 / 0.065 / 0.088 on the common
  cells) and the block certifies 126 / 15 / 120 against 71 / 9 / 102. In run A the
  field first stood after placement 798, so the head read two thirds of the page's
  placement at the pose. When the field arrives is a question for the field's rows,
  not for this rule; with the field in, the certificates as labels still read the
  remainder worse, by a smaller margin.

The recommendation of §6 stands as it was, minus the per-window measurement, which is
done: build the doubling rule at first-work price, factor two, growth fits outside the
160 x ordinal. Built 2026-11-22 (`color_region.growth_owed`, `GROWTH_FACTOR`,
the fit basis `color_lane_fit_windows`, `ColorLaneFit.growth`, the fold in `store_folds_color.py`);
its qualification is `measure/e049_colour_head_qual/README.md`: at 453 placements
C 439 / M 75 / Y 749 on run A's own tree against run A's 311 / 8 / 599, 441 / 79 / 747
on the tree that had collapsed to 4 / 0 / 231, and 497 / 127 / 803 on the lab twin
against its record's 236 / 13 / 619; at equal cpu in the stall 3 to 5 % under the
records, because the rule enters the stall 820 to 1,230 cpu-s later (inferred from the prices, not traced: the re-scans
after each growth fit run ahead of placement); at equal cpu since the stall it is
ahead of run A and level with the twin; the end-of-run totals not measured at the 40-minute cap.

## 10. Amendment 2026-11-22 (evening): the certified-label failure mode, found

On the owner's go ("ok, run the investigation"), the degradation of §9's third point was
taken apart on run A's record (`measure/e049_colour_head_labels/README.md`). It is not the
selection of certified tiles toward the easy ones, the compromise the record registered as
R12 on 2026-08-07: tiles drawn at random from the page, or from the tiles that never
certified, harm the remainder as much as run A's own. It is not a difference of kind between
payload cells and pilots, which match the remainder's features alike. It sits in the context
matrix's fit: a certified payload cell's eight neighbours are all known, so its bins are
exact, while a pilot's and the remainder's bins come from the head's provisional read; with
480,000 such cells against 221,000 pilots the curves are fitted on exact counts and read on
provisional ones. With every bin made provisional in the fit the harm is gone and random
payload labels help by 0.001 a plane; with the context off it is gone too, but the context is
worth 0.03 of error on every plane; with the certified bits kept for reading and the payload
cells withheld as labels nothing moves. The selection's own residue is about 0.002, with the
over-confidence. The step that owns the fix is the context fit's population law
("EXACT BITS WIN", `region_context_bins`); the first design test, fit on provisional bins
and read with exact bits where known, was measured on 2026-11-22 and then built (the note
below). The growth rule is
untouched by this: its early fits hold few certificates, its late ones inherit the law
every fit has, and a fix at the context fit serves them all.

**Measured 2026-11-22, later** (`measure/e049_colour_head_labels/README.md` §7, the owner's
go "measure out the fix"): with the context curves fitted on provisional bins and the rows read
with exact bits where known, the harm of run A's 121 certified tiles falls from
+0.0078 / +0.0094 / +0.0197 to +0.0015 / +0.0003 / +0.0024 with the field (the selection's
residue), random certified labels help by 0.001 a plane, the pilots-only head is unchanged
within 0.0003, the head on all 570 certified tiles reads better than the pilots alone on every
plane (-0.0028 / -0.0005 / -0.0040) and certifies 29 more remainder tile-streams on the whole
page. The built fit reads the region once and counts the neighbours twice, 7 to 17 % more on a
settled refit (the qualification's Q4); the instrument's 50 to 64 cpu-s was its wrapper's
double read. The change is two bin
passes in `finish_region_stack`. Built 2026-11-22 on the owner's order ("build the fix, test,
qualify, and merge to main"): `region_context_bins_pair` and `finish_region_stack`'s two bin
sets; its qualification is in `measure/e049_colour_head_qual/README.md` (the decodes Q4 and Q5): on run A's tree with the growth rule, the untouched page 7 at 453 placements C 459 / M 86 / Y 824 against the growth rule's 439 / 75 / 749 and at the cap 2,180 tile-planes against 1,935 and run A's 2,049 at equal cpu; the lab twin on this tree at 453 placements 563 / 194 / 964 against 497 / 127 / 803 and at the cap 3,191 against 2,679 and the record's 2,759 at equal cpu, magenta 494 against 342; the fit's second count 7 to 17 % on a settled refit.

**Measured on cmy 2026-11-22, later** (`measure/e044_colour_head_cmy/README.md`, the owner's
go "go and do the measurements that we are doing this for"): sheets A and B of experiment 044
on the owner's machine 5 from main 8efe4c74 decode to the October payloads (sheet A VERIFIED with
3,141 tile-streams against the record's 3,135 and the left band unmoved at 36.0 % against
35.5 %; sheet B 1,680 of 1,680), with the growth rule's first fits on cmy (eleven on A's three
lane-pages, 69.1 cpu-s; twenty-one on B's eight, 130.3 cpu-s). What the two changes contribute
to cpu or wall is not shown: the October records are on trees six weeks older, other machines
and worker counts, and sheet B's run carries nine operator switches on the diag pane; sheet B's
colour lane cost 1,096.6 cpu-s against 538.4 in 143 fits against 48, the cause not shown. The
control that isolates the changes, sheet A on machine 5 from an export of fbcc2870's src, is not
run.
