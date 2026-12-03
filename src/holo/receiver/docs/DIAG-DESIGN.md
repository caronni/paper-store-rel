# holo3 diag — design (v1.0, 2026-08-29)

The operator surface for `holo3 decode`. Ruled in dialogue 2026-08-29
(Germano); supersedes the pane contents built at integration (62c5cc2)
while keeping that build's plumbing verbatim: append-only event list,
cursor fold, render-on-demand, revision-keyed refetch, loopback-only
stdlib HTTP server, inert failures. Viewer binds only with `--diag PORT`
(contract ruling 13-3); `events.jsonl` + `argv` + `report.json` + final
frames always land in the run dir (ruling 13-2).

## 0. Hard invariants (carried, not negotiable)

- Diag is a pure event consumer with exactly TWO interfaces: the
  append-only event stream (facts; emission from the engine merge path
  and from plugins via `JobResult.events` only), and the ONE-SLOT
  GAUGE (`StatBoard`) for the engine's present tense. The gauge is
  engine-owned and immutable-replace: the merge thread assigns a
  freshly built frozen `EngineStat` to the slot; the viewer thread
  reads the slot reference once and uses whatever snapshot it saw.
  No shared object is ever mutated in place (the free-threading
  discipline), and no third channel exists (amended 2026-11-21, next
  bullet).
- AMENDED 2026-11-21 (the owner: "play with priorities and yield
  interactively"): ONE door leads back, the operator's row switch
  (`operator.PluginSwitch`) behind the checkboxes left of the plugin
  names in the SCHEDULER pane. It is an operator control like the stop
  signal, not an observation, and the viewer only carries the click:
  `POST /switch` replaces the switch's immutable `(rev, off)` pair, the
  engine applies it at its loop top (parks the off rows' seats,
  re-seats the on rows', records one `PluginSwitched` event per
  change), and flips every row on itself when nothing is in flight and
  nothing is left to pop but a live parked seat. Untouched, the switch is
  invisible and byte-identity holds; a run the operator clicked on is a
  different run, and `events.jsonl` says where (SCHEDULE.md, "the
  operator holds a row by hand").
- No diag failure may change payload, status, or exit code. Every diag
  entry point is guarded; failures are one stderr line.
- Byte-identity: for a run nobody clicks on, a run with the viewer on
  is byte-identical to the same run with it off.
- Never print zero where the fact is unavailable — say
  "unavailable before <producer>". A value becoming known must not move
  a row.
- Durable state owns fill colours; transient work is outline/stroke
  only. Deep red is reserved for contradiction and never painted
  without a contradiction producer.
- Frame revision is work-counted (`len(events)`), never a clock. The
  server reads no clocks; liveness and rate are client-side.
- Geometry rides events in the producer's native frame; the renderer
  applies exactly one transform.
- Events are values (scalars, tuples, small ndarrays). No live object
  ever crosses into diag.

## 1. Layout (ruled 2026-08-29)

```
rows      6 fixed status rows (+ conditional rows: one field row per
          page, the address-word alarm)
now/last  two fixed text lines: jobs in flight · most recent completion
selectors capture links (pane A) · page links (panes B/C, bands)
A CAPTURE (png) | B PAGE (png) | C PAYLOAD (png) | SCHEDULER + CLOSE (html)
POSE band (png, half the bottom row) | FIELD band (png, the other half)
overflow worker detail (html)
sparkline: certified over session (client-side)
```

- Every `<img>` scales to page width (`width:100%`); native render
  width is generous (§6) — the operator's monitor is large, browser
  zoom is the zoom feature.
- All PNGs are rendered from the fold taken at the last `/status`
  poll. Each pane carries its own revision (bumped only by the event
  types that change it); the browser refetches a pane only when its
  revision moved, and the cache is keyed (pane, selector,
  pane-revision) — an unchanged pane is never re-rendered and keeps
  its coherent older frame (the holo1 per-page-revision precedent).
- SCHEDULER, CLOSE, rows, now/last are HTML rendered from `/status`
  JSON — selectable, quotable, no glyph rasterization cost.

## 2. The six-row status block

Fixed shape, one formatter feeding the shell, the stderr epilogue, and
`report.json`.

1. `format   <format_id> · <ty>x<tx> tiles · <n> possible · streams C,M,Y · PROVISIONAL`
2. `capture  <n> ingested · <sha12>… · regions <n> · support <cells> cells · calibrated <k>/<n>`
3. `frontier queued <n> [survey 1 · place 31 · tiles 180 …] · in flight <m> · workers <w>`
   — plain plugin names, never raw cost integers. Queued counts are
   heap entries (stale entries included; the label says "queued").
4. `work     jobs <n> · cpu <s> · certs by plugin [tiles:1391 · refine:238]`
5. `tiles    UNKNOWN n · ADDRESSED n · FLOOR n · ATTEMPTED n · CERTIFIED n [C a · M b · Y c]`
   — per-stream split on colour rows; FLOOR (below attempt floor) and
   ATTEMPTED (attempted-failed) are separate states (they imply
   different next work — restored v1 ruling).
6. `close    <status> · K <used>/<total> · metadata rank <r>/24 · equations <e>/48 · blocks <s>/<n>`
   — while no solve has run the row shows the counting projection
   instead: `symbols <have>/<K> · … · blocks ready <r>/<n>`.
   2026-10-12 (the owner, on e044's M2 decode, whose row read
   `symbols 3118/2950 · blocks ready 0/1` and could not say which
   column groups were short by how much): once a column-grouped block
   holds its symbol count (`have ≥ needed`) and has not solved, the row
   appends, per such block,
   `#<b> groups open <o>/<z> [<g>:<rows> …]/<needed> · scarcest <s> short`
   — each open group's rows from the tiles that carry it, the
   decoder's own counts (`BlockStatus.group_*` carried on
   `CloseBlockRow`); nothing before the count, nothing on a one-group
   row (K, uniform cmy8), whose rows stay byte-identical. The epilogue's
   `needs` line spells its worst block the same way, `/status` and
   `report.json` carry every group of every block as
   `close.blocks[].groups` = `{group, rows, needed, rank, solved}`, and
   the CLOSE panel prints the same text under the block's bar.

Conditional rows follow the six, from the same formatter (`all_rows`);
`six_row_status` stays exactly six.

7. `fields   page <p> — C <m>±<u> M <m>±<u> Y <m>±<u> dots, support
   <s>% · rev <n> · passes <k>[ capped] · worst <plane> <r>x`
   — the page-field glance, ONE ROW PER PAGE, on colour runs only: a K
   run has no per-plane field, which is a different statement from
   "none measured yet" and is not spelled the same way. Before the
   first solve there is one row and it reads `unavailable before the
   first solve`; after it, every page a solve landed on carries its
   per-plane medians each with the solve's own error bar beside it, the
   page's support, the EVIDENCE REVISION it was fitted at, the
   reweighted PASSES the robust loss took — with `capped` beside the
   count when it stopped at `plane_field.IRLS_MAX_PASSES`, the one place
   a glance can tell an optimum from an iterate (2026-09-12, the
   review's R2) — and the loudest (capture, plane) residual energy over
   that plane's own noise expectation. A plane no template reached
   spells `unknown` and never a zero (I13). The revision replaced the
   trigger ratio at W8 (R-D):
   the page solves because its evidence moved, so what is worth a
   glance is the revision it was solved at, not a statistic that
   decided whether to solve. Per page because the field is
   per (page, plane): a duplex sheet's two faces carry different fields
   and a single latest-solve row could name only one of them. The
   per-plane medians are spelled out in the FIELD pane and every
   (capture, plane) residual in `report.json`.

The cmy lines (2026-10-12, CMY-RECEIVER-PLAN A7). A cmy run's streams
are its two LABEL bits, so row 1 reads `streams hi,lo · PROVISIONAL`,
row 5 splits `[hi a · lo b]` and the epilogue's `planes   certified
[hi:a · lo:b]` line counts the same two streams — every count here is
per STREAM (`plane_cert_counts` keeps its name), and a label stream is
no plane. The `fields` rows are gated on the run's FAMILY, recorded on
`RunOpen.family`, never on the stream count: K has none, every colour
family has them — cmy7 included, whose one `main` stream used to hide
them — and cmy's two streams are not its three planes. cmy's gauge holds
C at the pose (R7, `lib/field_gauge`), so C's field is zero BY NAME and
not a measurement: the solve marks it `held` on its `FieldPlaneRow`, the
row spells it `C 0 (gauge)` where a measured plane reads `<m>±<u>`, and
`support` counts the planes the field measures (M and Y), since C's
support is the nuisance-only rows that reach it. The FIELD band draws no
arrow and no blind tint for a held plane and its text line says `zero
by the gauge — the pose's own ink` with the observation count those
nuisance rows carry.

## 3. Panes

The done-wash projects each certified tile through the placement's
own `native_affine` — the renderer applies exactly one transform, the
producer's (never a rebuilt origin+pitch composite).

### A CAPTURE (scan space; capture selector)

Shows what the segmenter did and what placement is doing, for ONE
capture at a time.

- Region mask drawn as a THIN OUTLINE including holes (from the
  survey's own support mask at `step_px`), tinted region hue; label
  `N.M` where N = capture ordinal (ingest order) and M = region index
  (survey already ranks by area, biggest first).
- Bounding box only while a job on that region/window is in flight; no
  box otherwise.
- Window rectangles, folded over levels per (capture, region, extent):
  - scheduled: thin outline labelled with the NEXT placement stage by
    name (ring / word_centre / word_rest / wide / cold_live /
    cold_rest) — cost as secondary text;
  - in flight: emphasized outline (the active bbox);
  - unresolved after a pass: stays visible with its next stage — a
    window is never refused, only re-priced, and the residue must stay
    visible;
  - DONE WINDOWS DISAPPEAR — on the accepted placement, or on the
    retirement event that carries the reason (2026-08-31:
    `done_covered` reaches the fold as a retirement cause, never as a
    settle; 2026-09-21: that event is the generic `WorkerRetired`, and
    the window views filter it on `plugin == "place"`; 2026-10-03:
    `done_covered` is NO LONGER a retirement cause — the done gate
    suppresses through the stage and a `(window_done, wid)` key lifts
    it when a pose revision re-opens the window, 56928c45 — so a done
    window disappears from the frontier without an event, and the
    gate's firings are not counted by any tally);
    retired-after-subdivision parents disappear when their children
    appear.
- Done-wash (ruled 2026-08-29): CERTIFIED TILES PROJECTED BACK ONTO
  THE SCRAP — each fully certified page tile is mapped through its
  placement (inverse rotation, region frame, capture px) and washed
  pale green on the region. The scrap fills green tile by tile as
  certificates land; late-run pane A reads: washed = recovered,
  rectangles = outstanding work, bare = failed. (Supersedes the
  region-level won-wash.)
- Underlay: the survey preview (≤512 px, 1/99-percentile stretch,
  lightened) with "preview omitted by the survey" caption when absent.
- Per-pass refusals are not painted as terminal; refusal causes are
  tallied as text under the pane (cause → count), never one guessed
  cause.
- SAWTOOTH OVERLAY (2026-11-22, the owner's go: "the result on pane
  A"; made quiet 2026-11-26, the owner: "it is very domainant right
  now", and on ticks at a page's edge "doesn't work on confetti"). When
  the capture's `StepsMeasured` folds (§4), the `--sawtooth` file's
  marks are drawn through the pane's one transform (native px edge × the
  pane scale, the centre of px i at edge i + ½), over the region masks
  and the wash and under the window rectangles and labels
  (`diag/panes_sawtooth.py`, split out of `panes.py` for the line cap).
  By default each line is two ticks of `STEPS_TICK_PX` pane px, each at
  most `STEPS_TICK_SHARE` (a quarter) of the line's own length on the
  pane, one at each of its ends, drawn along the line's own first and
  last stretch from the end inward; a line ends at its own region's
  edge, so this holds on a capture of many scraps, and a short line's
  middle stays undrawn. Each joint is two ticks of the same length at
  both edges of the capture, at its scan row (rows) or scan column
  (cols). Thin strokes, no casing, never a fill: the print's lines in
  the ruled evidence blue, the scanner's joints in a magenta of their
  own (never the contradiction red); a repeated line and a doubled joint
  are dashed, a dropped line and a lost joint solid. The full lines and
  joints, one pane px wide, are behind pane A's switch, off by default:
  one small checkbox for the whole run, between the A of the capture
  line and its colon (`A[ ]: 0.… 1.…`), adds `lines=1` to the pane's
  image request for whichever capture is on show; a view option only,
  the run never sees it, and the
  pinned final frame is the switch-off one (the switched frame is drawn
  from the same final model on request). The checkbox is shown only
  where some capture has a file's event (`/status`'s `sawtooth` flag);
  with none the line reads `A: …` as before. 2026-11-27 (the owner,
  after the live page: "put the checkbox next to each capture line A",
  "remove the extra A: ...sawtooth' line", "make sure the checkbox is
  small, and does not extend line spacing", then "no, just one global
  on-off checkbox next to the A[]:"): the separate line with its words
  is gone; the box is a fixed element of the page's markup with a
  tooltip naming what it shows, never rebuilt by the script, and a rule
  of the stylesheet holds it about 10 px square on the text's middle
  with no margin above or below, so the A line is no taller than the
  `pages:` line (a default checkbox is taller than the 13 px line).
  One text line under the pane for each axis:
  `sawtooth  rows: N lines, M joints, cell C px` and
  `sawtooth  cols: …`, the cell sizes the file gives the axis (at most
  three regions', the rest counted, `STEPS_CELLS_SHOWN`; `cell as
  declared` where it gives none), then, on an axis the file measured in
  some regions and left out of others, `, N regions not measured
  (region I: <reason>)` for the first region left out; an axis the file
  marks unmeasured written as its reason (each reason whole: the
  pane's width is the one cut, `report.json` carries it whole);
  `sawtooth  no file`
  with no file for the capture. Every sawtooth line is cut to the
  pane's width at the rows' font, measured by the glyphs the pane
  draws, with `...` where it is cut. A malformed event never raises
  through the pane: what it drew stays, and the line reads
  `sawtooth  unreadable (<error>)`. A fact replayed from a snapshot
  carries no event and is not drawn (the replay precedent of surveys,
  poses and certificates). The replay event counts facts by type and
  names no capture, so where no event stands for the capture the line
  says what the counts know: with as many `CaptureSteps` replayed as
  the run has captures, `sawtooth  no file; the resumed snapshot's
  lines are in force, not drawn`, since the run applies those lines;
  with fewer, `sawtooth  no file; the resumed snapshot holds line lists
  for N of M captures, not drawn`. 2026-11-27 (SAWTOOTH-SPLIT step 6,
  the whole-diff review): the module split, a text line for each axis
  cut to the pane's width (one line of both axes ran past the pane on a
  capture of many scraps), the tick capped at a quarter of its line
  (the two ticks covered a short line at twice the switch's width), the
  resumed words counted (they were said for every capture of a resume
  of several), the reasons no longer cut at a count of characters,
  the checkbox hidden with no file (`/status`, and with it
  `report.json`, gains a top-level `sawtooth` flag, false with no file
  for any capture), and the report's `steps` key moved after the
  block's other keys in the report's dict (`report.json` is written
  with sorted keys, where `steps` already sorted last).

### B PAGE (page space; page selector)

PAGE-DOMAIN 2026-09-01: page selectors are live ∪ `{0}` (the
`field_pages` pattern plus the page-0 prior), clipped against possible.
A single-sheet run never grows pane slots for pages 1..`max_pages-1`.
Tile denominators count live pages.
2026-11-27 (the owner: "provide pages links for all 'known' pages, not
only 0 ... currently new logical pages only get added at placement.
this is a bad trigger for resumes"): live is KNOWN, a page the run
holds a placement or a certificate on however it came to hold it. The
model keeps one set, grown as events fold: an accepted
`PoseCommitted`'s page, a `TileOutcome`'s, a `FieldSolved`'s, and a
`SnapshotReplayed`'s `pages`, so a resume lists its replayed pages
from the replay on. The selector lines' links are rebuilt only when
what they show changes (the captures and the one on show; the pages
and the one on show); a poll that changes neither leaves both lines'
DOM untouched.

- Placed scraps shaded in their pane-A region hue at their page
  position, labelled `N.M` — regions of one capture may land on
  different pages; the identity travels.
- ADDRESS OVERLAY (the 13-5 word-fold, ruled 2026-08-29): per page
  tile, on the placed-support wash —
  - the NUMBER = observed sites toward the 100-bit address word
    (0..100), exact union across windows (OR of per-placement site
    masks);
  - the COLOUR (chip border) = word state: unseen / covered /
    word-solved (BCH decode validated, from `WordOutcome`) / conflict
    (deep red, sticky, and over the solved green — painted from
    `Contradiction` since 2026-09-04, on the tile EACH side of the
    disagreement names, so it shows on either page's pane).
- Pending/unplaced windows never draw here (an unplaced window has no
  page position — the fabrication rule).

### C PAYLOAD (page space; page selector)

- One grid, per-stream segments interleaved within each tile chip
  (holo2 style — ruled 2026-08-29 over stacked per-plane grids).
- FIVE states per (tile, stream): unseen · addressed-reachable ·
  below-floor · attempted-failed · certified. `TileOutcome.result`
  already carries the three terminal ones; floor and failed get
  distinct chips (amber vs orange), certified green; unseen sibling
  segments stay neutral so partial stream success never reads as a
  whole-tile state.
- Evidence count printed per touched tile under the one-font rule
  (omitted pane-wide when it cannot fit).

### SCHEDULER (html)

holo2's worker pane re-aimed at holo3's frontier nouns. Per plugin:
queued · in flight · jobs done · certificates · cpu-s (bars scaled to
block max). Below: attempts histogram (workers by attempt count —
1 / 2 / 3-5 / 6-10 / >10; the re-work band = churn), stale-skip count,
retired-worker count, wakes per merge. Only numbers the engine
actually produces — no promises without producers.

Since 2026-11-21 a checkbox stands left of each plugin name (§0,
amended): ticked, the default, the row is scheduled; unticked, its
seats wait beside the frontier and `queued` still counts them
(SCHEDULE.md, "the operator holds a row by hand"). The box shows what
was ASKED, not what is applied — `PluginSwitched` records that: the
click lands at the engine's next loop top, which is the next merge,
free slots or not (the loop waits on the jobs in flight); a job of the
row already in flight runs to its end; a click during a drain, or
after the loop's last turn, is never applied. When a fill leaves
nothing in flight and a live waiting seat stands, every row flips on
and the boxes re-tick by themselves; while any job is in flight the
clicked set stands, so switching rows off can leave slots idle (the
strict all-on rule, SCHEDULE.md).

A row and its box appear once the status counts a seat or a job in
flight of it, or a job of it has finished (never a row of zeros). A row
that never fired leaves the table with its last seat, still off if it
was: the page keeps it in the posted set. A row not yet in the table
can be switched off only by `POST /switch` (§5).

The page's guard: posts go out one at a time, the boxes show the
clicked set at once, and a poll in flight across a click is ignored
until the post answers, so a stale poll cannot un-tick a box; past
that the page keeps the highest switch revision it has seen. This
logic is not under test — the repo has no JS runner and none may be
installed. Verified by hand 2026-11-21 on a fixture-fed viewer
(untick `place` -> rev 1 off [place]; tick -> rev 2 off []), across
the 1 Hz re-render. A manual check on a live `--diag` run should
confirm: the box stays unticked across polls; a row that left the
table stays in the posted set; the boxes re-tick by themselves when the
all-on rule fires.

### CLOSE (html)

- Headline: `VERIFIED · <bytes> · sha …` green, or close status.
- `metadata rank r/24 · distinct certified equations e/48 · trusted?`
- Per-(stream, block) bars `have/needed`, green when solved; counting
  consults (`CloseCheck.blocks_counting`) carry have/needed rows with
  `rank: null` — lazy rank: rank exists only where a solve ran, and a
  count-ready bar says "ready", never a rank.

### POSE band (page space; page selector; half the bottom row, native
render 2x the page-pane width so it scales cleanly) — new

Estimated-geometry display, field-pane class honesty rules:
- one glyph per placed window: a rotation tick (exaggerated ×E, E in
  the title) + colour for pitch/scale deviation from nominal; per
  capture staggered so multi-capture poses stay distinguishable.
- Derived from `PoseCommitted.native_affine` / `pitch_px` vs the
  format's nominal pitch at the capture's declared dpi.
- Deltas, not decode consequences — the band predicts nothing.
- Encoding iterates on sight (open presentation item).

### FIELD band (page space; page selector; the bottom row's other half,
same 2x native width as POSE) — built with its producer, 2026-08-31;
one band per PAGE since 2026-09-08

The plane-fields arrow band, matched to v1's (user design 2026-08-21,
docs/PLANE-FIELDS.md §6.2): staggered exaggerated C/M/Y arrows over a
mid-grey base, BLACK = blind spot, dark green = done.

- One arrow per plane per BLOCK, drawn from the block centre, per-plane
  staggered 3 px against overdraw; C cyan / M magenta / Y gold, the
  stream palette both viewers use.
- Exaggerated, with the factor in the title: capped so no arrow reaches
  beyond 2 blocks on its OWN axis (per axis, so a mostly-x field keeps
  full-length arrows). Arrows stay isotropic in pixels, so the drawn
  direction is the measured direction. An illustration — no
  dots-per-pixel claim.
- A block is SHADED where any plane's pooled |delta| reaches the page
  field's own noise scale (`lib/plane_field.FIELD_NOISE_DOTS`, a
  quarter dot — an eighth of a c2 cell): one number, named once, and
  not a rendering constant of the band's own that could drift from the
  scale the solve is measured against. There is no publish floor to shade at
  (PAGE-FIELD-DESIGN I8). The shading IS the dead-band prediction.
- A block with no field data is split BY CAUSE: dark green where every
  tile in it is certified in every stream (nothing left to measure,
  benign), black otherwise (the actionable blind spot).
- Text block under the plot: the page, block geometry and factor; one
  line per plane — median delta, support tiles, observations and the
  captures behind them, with no verdict to carry (every plane of a
  solved page has a field); then the per-capture residual TABLE, one
  line per capture — its ordinal, its residual energy over its own
  noise expectation, and its observation count — LOUDEST FIRST. The
  table is how "which capture disagrees with the page" is read off the
  pane (PAGE-FIELD-DESIGN §7); it is an
  ordering over a sheet's whole scan history, thirteen captures on
  sheet H, and an ordering does not survive being packed onto one line.
- Present only where a solve has landed (`status.panes.field` lists
  those pages); a run without the arm renders exactly the four panes it
  always did.

Producer: one `FieldSolved` event per solve, carrying every plane, the
evidence revision the page was solved at, the residual energies per
(capture, PLANE) — never summed across planes, which hid a Y plane
disagreeing by a factor of 8 behind two healthy word planes (W8 R-F) —
the reweighted passes the robust loss took and whether they reached its
fixed point (2026-09-12: a fit stopped at the ceiling is published, and
this pair is where the `fields` row learns to print `capped`),
and per plane its median uncertainty,
with the per-tile field block-pooled to at most 24x24 blocks —
22,464 bytes of array per event whatever the tile matrix. A plane no
observation reached reads zero everywhere with zero support, and
`has_data` is what separates that from a measured zero, so no consumer
can print a zero the solve did not measure.

holo3's field is one measurement per (page, plane), the printer's own
displacement (PAGE-FIELD-DESIGN §2.2), so the band is per PAGE and
names no lane anywhere: captures, levels, lanes and platen placements
are what the evidence pools over. The certified-tile overlay is read
off the model's own tile states rather than riding in the event.

### now / last (html)

- `now`: the in-flight jobs (plugin · subject · stage · client-side
  "observed Ns ago"), or "idle — frontier empty" when nothing runs.
- `last`: the most recent `JobDone` with its headline numbers.
- Fixed two-line region; never a scrolling log.

### Client-side liveness

The shell keeps a session-local history of the certified count and
last revision movement across its 1 Hz polls: "last activity Ns ago"
plus a small sparkline. No server clocks.

## 4. Event contract (the producer bill)

Changed/new event types in `data.py` (all frozen dataclasses):

- `CaptureOpen` += `ordinal: int` (ingest order; the N of N.M).
  Producer: intake.
- `RegionMark` += `cells: np.ndarray` (the survey's own support mask,
  bool, at `step_px`), `step_px: int`. Producer: survey — publishes
  its record verbatim, no second decimation.
- `PoseCommitted` += `page_origin_yx: tuple[int, int]`, `rot_k: int`,
  `pitch_px: float`,
  `native_affine: tuple[float, float, float, float, float, float]` —
  the placement already holds all four; page-native reach is computed
  from origin + rot + extent (fixes the region-local ADDRESSED bug).
  Producer: place.
- `WindowSettled` — vocabulary is place's production strings
  (`pose_refused`, `terms_refused`, `insufficient_support`,
  `nothing_to_try`, `wide_refused`, `consult_refused`,
  `no_word_candidate_*`, `cold_refused_*`, `straddle_audit_refused`);
  diag groups them for display and tallies causes. Tests use the
  production vocabulary. `terms_refused` (2026-11-26) is settled by the
  placement pass where a window's lines or joints from a `--sawtooth`
  file could not be applied to its fitted pose; the ladder treats it as
  `pose_refused`. AMENDED 2026-08-31: `done_covered` LEFT this
  vocabulary. Every settle is a refusal that leaves the window live;
  leaving the frontier is a retirement event with a cause. The pass could
  never emit `done_covered` anyway — the scheduler's own consult retires
  a done window one line before the job is built.
- NEW `WindowScheduled(capture, level_index, region_index,
  extent_cells, stage, cost)` — engine, emitted when a place worker is
  pushed with a stage different from the last one emitted for that
  window (first entry + escalations only).
  SUPERSEDED 2026-09-21 by `WorkerSeated(plugin, subject, stage,
  cost)`, the same rule generalised to EVERY row: a new seat whose
  (stage, cost) differs from the last emitted for that worker. The
  window views and the `measure/` readers filter `plugin == "place"`
  and take the window from `subject`; archived journals carry the old
  spelling and the readers accept both.
- NEW `WindowRetired(capture, level_index, region_index,
  extent_cells, cause)` — engine, at place worker retire.
  SUPERSEDED 2026-09-21 by `WorkerRetired(plugin, subject, cause)`,
  emitted for every row through the engine's one retire door; every
  row's `descriptor.retire` answers `str | None` and the engine tallies
  the string without ever reading it.
  AMENDED 2026-08-31: `cause` names the clause of
  `place_sched.place_retire_cause` that fired — `placed`, `exhausted`
  (the ladder ran out; subdivision replaced the parent) or
  `done_covered` (done-geometry). Retirement WAS the only door the done
  gate had, so without the cause its firings were uncountable: four
  real-sheet runs read as "the gate never fires" while it was in fact
  suppressing 157 of sheet-I-first's 164 retirements. AMENDED
  2026-10-03 (56928c45): the gate no longer retires — the projection is
  not monotone under a pose revision — so `done_covered` left this
  vocabulary too, and the gate's firings are again uncounted (the
  store's `_window_done_seen` memo is where a counter would read them).
- NEW `EngineStat(queued, inflight, stale_skips, retired,
  attempts_hist, wakes, inflight_jobs, consult_cpu_s, retire_causes)` —
  the engine's GAUGE, not an
  event stream: the engine writes the latest frozen snapshot into a
  one-slot `StatBoard` shared with the viewer (holo2's main-thread
  push doctrine; single writer, atomic reference reads), and appends
  exactly ONE final EngineStat event before RunDone so the run-dir
  record keeps the terminal state. In-flight jobs, the now-lines and
  pane A's active-window marks all read the gauge — there is no
  JobStarted event. All counters maintained incrementally (no
  bookmark sweeps); the attempts histogram counts each worker exactly
  once (bucket moves are transfers). AMENDED 2026-08-31:
  `retire_causes` tallies the retirement event's `cause` — a GAUGE over that
  fact, in the same standing as `retired` beside it, not a second
  producer of it: `_retire_worker` derives the clause ONCE and feeds
  both the event and the tally. It exists because the alternative to a
  line in report.json was walking 1.9 M events (or folding a 1.8 GB
  snapshot) to ask whether the done gate fired.
- `JobDone.subject` carries the RAW subject value (one subject shape
  across the contract); the humanizer renders capture shas as
  ordinals everywhere.
- `CloseCheck` += `blocks_counting: bool` — true when no solve ran at
  this consult and the blocks are the incremental counting projection
  (have/needed, `rank=None`); metadata rank/n_unique ride `CloseCheck`,
  never the gauge.
- NEW `WordOutcome(page, ty, tx, errors, sites)` — place, for the
  accepted word-route candidate (sites = visible word sites of the
  decode, errors = BCH corrections).
- NEW `AddressCoverage(page, tiles: tuple[tuple[int, int, bytes], ...])`
  — place, at acceptance: per touched page tile, the 100-bit packed
  mask of word sites covered by this placement's audited cells; diag
  ORs masks per tile, displays popcount (exact union).
- `CalibrateAdopted` — unchanged, gains its consumer (row 2
  `calibrated k/n`; refusal reasons tallied in the pane-A text block).
- NEW `SnapshotReplayed(facts, certified, pages)` — engine, once, at
  `--resume` fold time (after the captures, before any work): the
  per-family fact counts and the certificate total the fold left
  standing, and (2026-11-27) `pages`, the pages of the replayed
  placements and certificates, sorted and unique, default empty, the
  page selectors' known pages of a resume (§3B). Diag-only
  accounting; nothing in the engine reads it. A resumed run
  regenerates evidence but not events, so its tile map
  holds only this run's own outcomes — row 5 leads with `replayed N
  certificates · this run …` and the capture/payload panes carry the
  same line, rather than letting an empty grid read as an empty run
  (the never-print-zero law over a resume).
- NEW `SurveyPitchFallback(capture, declared_pitch_in, pitch_px,
  n_regions)` — survey, at most once per capture, when the pitch vote
  ties or nothing snaps. ADDED 2026-09-04 with the D5 port
  (`retirement_docs-2026-09/RULINGS.md`): a no-vote survey used to leave
  the capture with no frames and no windows at all, so nothing
  downstream ever mentioned it; it now warns on stderr, emits this
  event and works at the DECLARED pitch. Report:
  `capture_facts[].pitch_fallback`, null when the capture voted. A
  CONTRADICTING vote still refuses the run and produces no event.
- NEW `StepsMeasured(capture, measured, reason, k, rows, cols)` — the
  engine, once per `--sawtooth` file it folds, beside the file's
  `CaptureSteps` (ADDED 2026-11-22 with pane A's overlay, the owner's
  go; since 2026-11-26 built from the file by `lib/sawtooth_file.to_event`
  and trimmed to what the pane draws and says; the fact stays the record,
  and nothing in the engine reads the event). Per analysis axis a
  `StepsAxisMark(axis, measured, reason, regions, lines_yx, line_sign,
  line_region, joints)`: `measured` where any region of the file
  measured the axis, `reason` naming each region that did not;
  `regions` per region of the file `(region index, measured, reason,
  verdict, device_px, cell_px)` as the file gives them, the two sizes
  null where it gives none; `lines_yx` the fact's own polylines turned
  to `(y, x)` native px by centre, read-only views and never copies (the
  store's fact buffers stay writeable underneath, so §0's "values only"
  holds by the rule that facts are never written); the signs (+1
  dropped, −1 repeated) and regions parallel to them; `joints` as
  `(position px, signed size px)`, positive lost, negative doubled. In
  `events.jsonl` each line is shape and dtype only, like every array.
  Report: `capture_facts[].steps` (the block's last key), with the
  top-level `sawtooth` flag of `/status` (some capture has a file's
  event), measured,
  reason and k, per axis the
  counts (lines, joints), measured and reason, and per region its
  index, measured flag, reason, verdict, `device_px` and `cell_px`
  (null where the file gives none), never an array; null with no file.
- `TileOutcome`, `CloseCheck`, `SurveyDone`, `JobDone`, `RunDone` —
  unchanged (diag stops collapsing floor into attempted).
- 2026-10-12 (cmy receiver A7): `RunOpen += family` (the row's family
  token, REQUIRED — the producer knows it; the readout gates the field
  rows on it, never on a stream count) and `FieldSolved`'s
  `FieldPlaneRow += held` (True for the gauge-origin plane, cmy's C,
  published as the zero field; default False). Nothing archived replays
  events (events.jsonl stores array stubs), snapshots carry neither.
- NEW `Contradiction(...)` — the STORE's place fold, once per adopted
  word-routed placement that names a printed position a standing
  placement of the same capture puts somewhere else (ruling D1,
  2026-09-04: the alarm without v1's quarantine). It carries both
  windows, both addresses, the shared cells and the disagreement in
  cells; each side's pose stays on its own `PoseCommitted`. Detection
  also prints ONE loud stderr line at the moment it happens — the
  operator surface here is a counter, the conditional `conflict` row,
  the deep-red chips of §1, and `report.json`'s `contradictions`.
  Nothing consumes it: admission, evidence, done projection and
  certificates are untouched, and a resume that re-folds the same
  placements says so again.
- NEW `PluginSwitched(off, cause)` (2026-11-21, §0 amended) — engine,
  at its loop top, once per change of the APPLIED off-set; `cause` is
  `operator` (a click) or `all_on` (the engine's own flip). Nothing in
  diag consumes it: model and readout do not fold it, the pane reads
  `scheduler.switch` off the switch itself, and `report.json` and the
  CLI epilogue carry no switch. So `events.jsonl` is the record that a
  run was held by hand.

## 5. Transport

- `/status` (1 Hz poll): folds `events[cursor:]`, returns rows,
  revision (= `len(events)` at fold), now/last, scheduler block, close
  block, capture list (`ordinal · sha12`), page list, per-pane
  revision, and `sawtooth` (2026-11-27: whether any capture has a
  `--sawtooth` file's event; the page shows pane A's full-lines switch
  only then).
- `/pane/<pane>-<selector>.png?rev=…` (selector = capture ordinal for
  the capture pane, page otherwise): rendered from the last `/status`
  fold, cached by (pane, selector, revision). A request for an unknown
  pane or selector 404s with a naming line.
- `POST /switch` with `{"off": [row, ...]}` (the whole set the pane
  wants off, 2026-11-21): sets the operator's switch and answers its
  standing `{"rev", "off"}`; `/status` carries the same under
  `scheduler.switch`, and a viewer with no engine behind it carries
  none. 400 names the refusal — a Content-Length that is not an
  integer in 0..65536, a body that is not a JSON object, an `off` that
  is missing or not a list of strings, an unknown row; 404 the
  engine-less viewer; 409 the pinned viewer (the run has ended). The
  one route that writes.
- End of run: pin final panes for every capture/page BEFORE the server
  stops; bounded grace (~2.5 s) only if a browser ever connected —
  the e018 lesson (0/40 final frames seen without it).
- Run dir (always, `--diag` or not): `events.jsonl`, `argv`,
  `report.json` (rows + scheduler + close + captures), final pane
  PNGs.
- CLI epilogue: the six rows, the plugin table, the per-plane
  certificate split, and one close-shortfall line derived from the
  last `CloseCheck` ("open · block M#2 needs 41 more symbols").
- One CHURN ADVISORY line, only when a row is anomalous:
  `churn    color: 3.2 cpu-s/fire at price 15 · 4.0 fires/subject` —
  an end-of-run observation from the same fold as the six rows
  (`scheduler.churn` in `/status` and `report.json`, printed under the
  scheduler pane). A row is named when its cpu-per-fire exceeds 20x
  what its declared price predicts under the run's own median
  price→cpu scale, or when it fires more than 3 times per subject
  (`JobDone.cost` gives the price actually paid, `JobDone.subject` the
  subject count). REPORT-ONLY: never a cap, never an exit code, absent
  before `RunDone` and absent when no row is anomalous.

## 6. Rendering notes

- Native pane width scales with content (page panes:
  `max(700, 16·tiles_x)` px, clamped ≤ 2200; capture pane 900),
  browser fits to page width.
- Glyph masks cached; text in PNGs limited to labels and tile counts
  (the measured frame hot spot is glyph rasterization — everything
  tabular is HTML).
- Palette: carried semantic palette — certified green, below-floor
  amber, attempted-failed orange, addressed pale blue, done cyan,
  transient purple, contradiction deep red (sticky), region hues from
  the 12-hue table; on pane A the step lines in evidence blue and the
  scanner's joints in their own magenta (§3A).

## 7. Not built (deliberate)

Websockets/frameworks; hover/click tile inspectors, tabs, fold-outs;
frame archives or history scrubbing (post-mortem = `events.jsonl` +
run-dir frames); HTML/SVG report family; resume seeding (no resume);
always-on serving; a BCH word-site pane (ruled 13-5 — folded into B);
any display fed by discovery-tier channel numbers; server-side clocks,
rate estimates, or ETAs.

## 8. Open items

- Pose-glyph encoding: iterate on sight (proposal: rotation tick ×E +
  scale colour).
- ~~Conflict producer: the deep-red path ships with the first
  contradiction detector (certificate divergence or word
  disagreement), in the same change — never before.~~ CLOSED
  2026-09-04: the word-disagreement detector landed
  (`plugins/contradiction.py`) and the deep-red path shipped with it,
  in the same change. Certificate divergence remains unbuilt — a
  conflicting certificate is already terminal at the fold.
- Field band arrow cap: v1's 2-blocks-per-axis is carried as-is. On a
  smooth field it chains consecutive arrows into a line, which reads as
  direction but not as magnitude; the magnitudes are in the text block
  and in `report.json`. Iterate on sight, like the pose glyph.
