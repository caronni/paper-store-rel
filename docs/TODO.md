# TODO

Possible work, one line each, with where it was found. Not ruled, not
prioritised. Detail lives at the pointer.

## Analyzer

- The fixed point's re-target (`fixedpoint._retarget`) could include a
  neighbour's certificate in another stream. Found on e042 sheet I
  (`experiments/042-altalink-cell-encodings.md`, addendum 2026-10-16/17).
- The generation-tick test in `analyzer/tests/test_analyzer_progress.py`
  races the driver's progress counter under load (`git show
  dbafcaad^:CLAUDE.md`, Suite, KNOWN FLAKE 2026-09-20).
- `--ctx-mode local5|page` with any patch-family arm crashes a worker
  (UnmixError) instead of refusing — a CLI guard (e040 §040.4f, §040.5).
- A whole-snapshot union for runs on DISJOINT scan files: well defined
  for the families keyed by capture id (surveys, windows, seeds,
  placements, ctx, revisions); the page-keyed `PlaneField` and
  `PooledColorCtx` need a rule.  `analyzer merge-facts` carries
  certificates only (2026-11-13, `analyzer/README.md` §2.7a).
- A measured default for `merge-facts --fields-min-support`; 0.0 (carry
  all) is a placeholder, nothing gates on a field's support in the
  receiver (2026-11-13, `analyzer/README.md` §2.7a).
- The analyzer takes its live pages from the intersection with
  report.json's page list (`analyzer/inputs.py:376-380`), and a resumed
  receiver run left that list incomplete before 2026-11-27: e049's
  run-all-reinserted-complete.37264 and run-all-reinserted-final.55092
  list page 0 only (`scratch/e049/analysis/tables.md` T4, report pages).
  2026-11-26: on e049's page 7 three resumed runs that committed no pose
  listed page 0 only, the analyzer refused the resume2 run's directory
  with "no page carries an accepted placement", and `union-base` over a
  run whose report lists the page was the way through
  (`experiments/049-stage5-cmy8-dropped-lines.md` §049.17.6). Since
  2026-11-27 (`4e8a64d7`) a resume lists the pages its replayed
  placements and certificates lie on, not yet seen on a real resume
  (`analyzer/README.md` §2.8); `load_run`'s intersection is unchanged.
- The `--ctx-mode local5|page` crash with a patch-family arm (the line
  above) was found still unguarded on 2026-11-17 (`common` in
  `analyzer/commands/_shared.py`, no guard), when a local5 pass was
  proposed for e049's volume and not run
  (`scratch/e049/analysis/transcript-datapoints.md`, 2026-11-17 13:28 CET).
- Near-miss statistics for a pass: histograms of unsatisfied checks per
  open key, and re-rolled evidence that reaches only rungs L0 to L2
  (`analyzer/types.py:680`, `reroll_rungs`); a lab script
  `scratch/typed-11-11/near_misses.py` counted them on e049's ledgers.
- Which arm earned what on e049's volume: ladder-all-reinserted-max-2, a
  19-arm pass with the patch family (8,275 certificates over all arms in
  19:47:58 at a 45.67 GB peak), and the 21-arm pass
  ladder-all-reinserted-arms; a per-arm tally belongs to the analyzer's
  own record (`scratch/e049/analysis/tables.md` T5).

## Receiver (holo3)

- `./confetti.py sawtooth` in its one form (`--facts` where a decode's certified tiles see, the blind detector where they are blind) ran on 14 real captures, 2026-11-27 to 29, the seven stage-5 pages at 1200 and 2400 dpi, VERIFIED byte-exact (`experiments/049-stage5-cmy8-dropped-lines.md` section 049.18); open: the reading of the certified tiles is in its first form (its fix round is on branch truth-lines only), a blind line on a page's first or last cell is not removed (7 false row lines there in the first sight, 049.18.3), lines of one page are not pooled over its captures, on scrap captures the blind detector reads only near-square scraps and writes joints that are not there (the measuring mode is not for scrap captures), and the command's slow decode tests (`src/holo/sawtooth/tests/test_seen_e2e.py`, `test_seen_pages.py`) were not run on the tree of the merge a7fd9110, and no commit or tracked record says they have run since (`src/holo/receiver/docs/API.md` section 9b).
- No decode has compared a run with no `--sawtooth` file against the receiver before phase 1 (`8efe4c74`): text identity and the fast lane's frozen copies stand for it; the simulated decodes and the five real captures are one run on a go (`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` section 9).
- On the simulated P page the fitted window poses are skewed, their two axes 0.15 and 0.19 degrees from a right angle, up to about a quarter of a cell at a 200-cell window's corners, the same with no file, so it predates the step terms; which stage of the fit leaves it is not isolated (found 2026-11-27 while investigating the second run; `src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` section 9).
- The done check is asked per window since 2026-11-27 (no region map is rebuilt when a certificate lands; `src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md` section 4.3), but what it costs the engine thread in a decode against the old check is not measured (two bounded smoke decodes of 2026-11-27 on main's code charged it 1.064 s and 9.111 s, with no run of the old code beside them; `measure/main_thread/README.md`; the before-and-after, the brief's step 2, was not ordered, 2026-11-27), nor the memory of what it keeps (a probe of one byte per cell for each placed window a check consulted, about 40 KB for a 200 x 200 window, and one answer per unplaced window asked); the old map cost about 3 s a rebuild at 824 to 1,095 placements on the withdrawn phase-2 tree (`src/holo/receiver/docs/STEP-TERMS-REVIEW-2026-11-25.md` sections 2.3 and 5).
- A second, different survey of one capture would rebuild a region's frames under the done check's kept probes and answers, which the survey fold does not drop; one survey a capture is what the survey row gives, and the old region map shared the hazard for support and origin (found 2026-11-27; `src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md` section 4.3).
- `tiles.cover_keys` and `refine.reach_tiles` hold the same dedupe of cells to tiles, one number a tile, twice (found 2026-11-27; `src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md` section 4.4).
- The test fixture cache publishes the record of a decode stopped by a signal under the decode's key, and serves it to every later session: `cached_decode` and `_publish_decode` (`src/holo/receiver/tests/_h3_fixture_build.py`) keep whatever the decode returned, a stopped decode exits 2 like one that did not recover, and neither they nor `_load_decode` read the record's stderr, which says the decode was stopped; on 2026-11-27 one stopped decode of the simulated page `color-shifted` (28 certificates) failed 25 analyzer tests of the default lane's slow switch until it was removed by hand (`measure/main_thread/README.md`, the lanes).
- On a resumed run the status block says "regions unavailable before survey · support unavailable before survey", and `report.json`'s capture facts list no region and no placement, although the run holds the replayed survey and its placed windows: the pane's model counts regions from the survey's event (SurveyDone) and placements from the pose's event (PoseCommitted), and a replayed fact emits neither (`src/holo/receiver/diag/readout.py`, the capture row; `diag/model.py`, `_apply_pose`; seen 2026-11-27 on the resumed page 7 with 1,227 replayed placements, and in the status block of the owner's machine 5 run, which placed 1,227 windows itself; `measure/main_thread/README.md`, decode 1).
- On the stepped page 7, resumed, the place row's stage is the largest callback of the engine thread's trace, 24.113 s in 21,230 calls (1.136 ms a call), and the trace does not split it: the done check's meters (1.064 s) count the check's work wherever it ran, part of it in the Placement and Certificate folds, so the stage's time outside the check is not known; by the code the stage also builds the list of the region's placed windows as anchors (`place_sched.anchors_of`), the item "the place row's anchor list" of `src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md` section 6, and how much of the stage that takes is not measured; nor is the stage split by time, and 74,445 of the run's 99,533 wakes came in the resume's start before the first job, so how much of the 24.113 s is that one-off start is not known (2026-11-27, one bounded decode; `measure/main_thread/README.md`, decode 1 and "What is left on the engine thread"). The step that would keep that list in the placement fold (the brief's step 6) is not built: nothing was ordered to build it, and the brief reads the owner's question and order of 2026-11-27 as the decision not to; at 7 workers on machine 1 the worker slots were held 95.7 % of the slot time on this page and 98.3 % on its healthy twin; the lead named a traced decode on machine 5 as what would say whether the place row is worth it there, with no threshold, and none was ordered (the 18-worker figures of 22 % and 21 % are an estimate that assumes the same mix of jobs and that the engine thread and the workers speed up alike; `measure/main_thread/README.md`, "What is still on the engine thread"; the brief, section 10).
- On a resume, no job was out for the first 20 s after the intake and the engine thread was busy the whole stretch: on the stepped page 7 resumed from the machine 5 run's end snapshot (4,127 certificates and 1,227 placements), 7 workers on machine 1, bounded at 15 minutes, the intake ended at 13.023 s and the first job was submitted at 33.149 s, and at the first timeline row the engine thread had been busy 20.216 s, 17.576 s of it in the push category; by the code the snapshot's facts are folded back in one by one (`engine._replay`) and every bookmark they create or wake is asked whether it retires, then its stage and its price, and is seated on the frontier if it has work at a new price (`engine._push_worker`), all before the run's first fill hands a job to a worker; the stretch is 140.9 of the run's 273.9 empty slot seconds; seen in one decode; not in the brief's plan (2026-11-27; `measure/main_thread/README.md`, "How full the workers were").
- On a page decoded from nothing the engine thread's births category took 22.969 s (the twin of page 7, 7 workers, bounded at 25 minutes; 2.311 s on the stepped page resumed): each new bookmark, and each re-born one that has not retired, declares the keys it wakes on and subscribes them in the wake index (`engine._births`), and three read callbacks sit in it, tiles.local/reads 4.212 s in 64,103 calls, tiles.planek/reads 2.959 s in 82,120 and tiles.swim/reads 2.726 s in 66,877, as many calls as the trace counts births and re-births of each row; 10.673 s of the category the trace does not split; not in the brief's plan (2026-11-27; `measure/main_thread/README.md`, "What is still on the engine thread"; `src/holo/receiver/docs/MAIN-THREAD-2026-11-27.md` section 10).
- Two overlapping word-placed windows asserted one tile about one cell apart on page 7, 1.06 and 1.07 cells under the detector's lines (P3, phase 2's qualifying decode) and 1.28 under the lab's (each of the three truth runs); the receiver raises an alarm only, quarantine is not built (`experiments/049-stage5-cmy8-dropped-lines.md` section 049.17.9).
- The lab's list places a scanner joint a median 2.7 to 3.45 px after the detector's position (range -1.8 to +5.7 px), about a joint's width (2.9 to 3.8 px), and nobody has measured which reads better in a decode (`src/holo/receiver/docs/STEP-TERMS-PLAN.md`, its last section).
- `PavaMap.llrs` interpolates probability linearly between PAVA nodes;
  logit interpolation recovers 0.02–0.12 bit (`git show
  dbafcaad^:CLAUDE.md`, holo3 bullet, OWED 2026-10-10; `measure/cmy_calibration/RESULTS-2026-10-10.md`).
- The cross-capture sum of stored scores is overconfident on two
  captures of one sheet (same source).
- After a support refusal an armed parent latches once its children are
  minted; a later better lattice seed cannot revive it until the
  afterlife — base's behaviour, or lift the latch on a new seed?
  (`src/holo/receiver/docs/SCHED-LIFECYCLE-REVIEW-2026-10-17.md` §7, R1).
- `pose_refused` on a RING pass may keep RING ahead of an armed SUBDIVIDE
  on every wake, the same shape as D1 of that review — unprobed (§7).
- `cached_decode` refuses a traced run dir only at publication, after
  the decode; a pre-run refusal is stricter than needed (§7, R4).
- `measure/donegeo_realstate.py` has no test; its first run on a real
  post-2026-09-21 journal should check `WorkerRetired.cause` (§7, R6a).
- The residue rows' order and escalation per encoding: local's re-fires
  are the dearest minting work on every colour sheet while planek (cmy8)
  and swim (cmy) first fires are the cheapest and run last; the retry
  pays on cmy8 and confetti, not on cmy; resumes re-walk the residue for
  nothing (`measure/sched_trace/YIELD-OVER-CPU-2026-10-18.md`; the
  isolation arms need the LADDER §7.2 hatches). The price balance BUILT
  on it is `src/holo/receiver/docs/PRICE-BALANCE-2026-10-18.md`; owed:
  its paper A/B (the note's §5), the resume re-walk (ruling 13), a sixth
  decimation ladder level's retry at 251 (the note's §4). On 2026-11-27
  the healthy twin of e049's page 7 (cmy8, 7 workers, bounded at 25
  minutes) gave tiles.retry 3,481.6 of 9,188.7 job cpu-s (0.379) for 87
  of 2,702 certificates, against tiles.scan 1,481.6 (0.161) for 2,404 and
  tiles.local 2,117.4 (0.230) for 211 (`measure/main_thread/README.md`,
  "Where the workers' time went").
- A per-codec pricing table: the residue band's, the retry's and the
  field cadence's literals per family (K, cmy, cmy8; cmy7-by-erasure
  inherits cmy8 until measured), the backbone family-invariant, one
  price ladder printed and pinned per family, plus a confetti column (J:
  the retry's first fires pay, the swim's later fires do not) picked by
  an explicit flag or a derived default. The cmy retry at 241 is the
  embryo (`tiles_sched._retry_cost` reads the family); each column set
  on multi-sheet minima with its provenance named — today codec and
  engine are confounded (cmy8 = AltaLink, cmy = M281). Yield-fed prices
  that MOVE within a run were examined 2026-10-18 and not pursued: the
  measured yield variation is per encoding and per fire ordinal, a
  falling price needs a wake (PRICING-ESCALATION F7), and thread time
  cannot feed a deterministic price. A cmy8 data point for the table:
  e042's sheet I steered by hand on the diag row switch, 2026-11-22,
  closed on scan, union and planek, local and swim parked and never
  fired, in 25,843 cpu-s
  (`measure/e042_sheet_i_steered/`).
- Need-sorting at the close: among EQUAL-priced seats pop the tile whose
  fountain block or column group is furthest below need — a rank
  between price and arrival sequence, never a price (above-need
  certificates feed the field, the context and the refit). Early in a
  run every block is below need and the ranks tie; near the close it
  focuses. Needs the per-block / per-group shortness as a store cell
  the certificate fold writes (today in the close's diag status), read
  in coarse bands. Evidence: e046 M1 (count reached at 53 % of the CPU,
  groups never ready), e044 M2 (all 19 groups open at the symbol count,
  close 17 certificates later). Changes time-to-close, not the
  `--complete` outcome.
- The page field's re-collect cadence: what the right trigger is
  (held 2026-10-18; today 180 × its fire ordinal, which with the
  escalating residue rows now interleaves with their re-fires; the
  candidate is the stale-tile count per plane — `PRICE-BALANCE-2026-10-18.md`
  §2, the census note §6).

- Page-edge `cold_rest` windows hold the harvest's tail: on the 600 dpi
  pixma scans of the bootstrap archive pages (c3-k-r0547, d-01..d-09) 152
  queued placements, every window on a page edge ((960,0,1160,200),
  (0,0,200,200), …), no tiles inside but ink counted as support (the
  platen's edge shadow along the top, the stage-4 header strip down the
  left) that the done-geometry gate cannot retire; ~2 s each. The archived
  holo3 of 2115a595 with `--complete --diag 8023`, stopped before the close
  (`bootstrap/PAPER-2026-10-26.md`; scans in the main checkout's
  scratch/typed3/).
- Cold placement of narrow strips is pose-dependent: the same piece
  placed in one 2400-dpi view and refused in the other — 6 of 82 pieces
  of e048, all placed in scan 1 only, five 2.5–3.5 mm wide and one
  3.99–4.67 mm; support within 1 % for three of them (−11.6 %, +12.6 %,
  +1.7 % for the others)
  (`experiments/048-fine-k-cuts-p300.md` §048.4–5).
- A decode of a 2400-dpi cuts capture without `--max-pages` was SIGKILLed
  in the survey (e048 M1, exit 137, only the decimation pyramid written;
  cause as the owner named it, not verified): should the receiver refuse,
  or bound the page hypotheses by default? (`experiments/048-fine-k-cuts-p300.md`).
- The one-view stall: e048 scan 1 stopped at 173 of 184 with an empty
  frontier (51 FLOOR tiles, 21 failed attempts), while a second view of
  the same pieces added 25 `tiles.union` certificates and closed — what
  the single-view path leaves on the table (`experiments/048-fine-k-cuts-p300.md` §048.2–3, §048.5).
- Chip placement at c2 p200 is an area gate, not a width gate: one-tile
  chips (e048 sheet D, median 28 mm²) placed in about half their views
  each, nothing under 15 mm² ever, and the same chip above 20 mm² accepted
  in one view and refused in another — what the cold tier needs from a
  sub-tile piece, and whether a word stage below 90 visible sites
  (`words.py` STAGE_A_MIN_VISIBLE_SITES) could let a chip self-address
  (`experiments/048-fine-k-cuts-p300.md` §048.11).
- The 2400 scan's edge over the 1200 + 4800 pair on e048 sheet D's strip
  tiles (0.86 vs 0.56 certified, the 2400 on fewer sites per strip tile than the
  1200 on a recount, 76.6 against 81.6, §048.12) is confounded with
  the strips lying apart in that scan: the 1200 + 2400 and 2400 + 2400
  pairs were never run, and the 4800 shows no such edge over the 1200 on
  the abutting block (§048.12).
- p200 against p300 in pieces: e048's sheet B (`c2-cmy-r0547-p300@20x20`,
  generated, unprinted) cut like sheet D would separate pilot density from
  piece area, ink and scan mode, which the A/D comparison cannot (§048.13).
- The survey floor between 6.7 and 10.6 mm² of ink is untested (sheet D:
  5–6 printed slivers per scan made no region, nothing above 10.6 mm² was
  lost); whether a 9 mm² piece could add equations through union is open
  (§048.10).
- e048 sheet D: the readers' page-position identity (r1) redone on the
  receiver's frame (each PoseCommitted's native_affine and D0's) with the
  186 placed chip instances as the check; the (r) marks that rest on it
  (origin, view tally, correctness, coverage bins) drop only then (§048.10).
- The mapping's remaining work (`src/holo/receiver/docs/MAPPING-PLAN.md`
  §4, the end): the fixes that change results, each measured on its own,
  in the order the plan gives (the aperture's centre at an even width,
  the three probes' half native pixel, float64 in the colour lane's
  corrected arm, the field at the cell's centre, one rule off the raster,
  a pose's pitch); the aperture's pitch waits for the owner's answer;
  only then estimators for the print's plane-common part and for a
  scanner term.
- The colour lane has two ways through the schedule at eight workers on
  e048 sheet D at 2400 dpi, on one tree: about 400 assembly jobs, or 10
  with placement run in bulk and a quarter less cpu for the same
  certificates, when a field revision lands after the heads' early fits
  (`color_region._color_stage`: a refit debt outranks an assembly debt).
  One run in four; what makes the second field solve late was not traced
  (`measure/mapping_ab/README.md`, "two ways through the schedule").
- The diag pane's page, payload and pose selectors listed pages 0 to 5 on
  e049's resumed run run-all-reinserted-machine-4.20473 on 2026-11-13, while page
  6 was earning certificates; the field pane listed 0 to 6 (the owner, and
  /status, 2026-11-13 17:35 CET,
  `scratch/e049/analysis/transcript-datapoints.md`); why is not traced in
  a file (`src/holo/receiver/diag/readout.py`, `page_selectors`).
- Address contradictions have no quarantine: e049's verifying run
  run-all-reinserted-machine-4.20473 reported 2 ("quarantine is not built",
  its report.json and `scratch/e049/runs/machine-4/log-all-reinserted-machine-4`).
- A `--complete` run printed a negative tile-state count: e049's
  run-all-reinserted-complete.37264, "UNKNOWN -4200"
  (`scratch/e049/runs/machine-4/log-all-reinserted-complete`, line 24).
- A cold false pose on the spare page index 7 under `--max-pages 8`
  passed the provisional placement gate on e049's unrepaired scans
  (run-3.10060, report pages [0..7] in `scratch/e049/analysis/tables.md`
  T4): should
  `--max-pages` above the volume's page count be refused?
- Colour head, the certified cells as labels: BUILT 2026-11-22 (the context
  curves fitted on provisional bins, the rows read with exact bits where
  known; `measure/e049_colour_head_labels/` §7, the study §10); open: the
  selection's residue of about 0.002 with its over-confidence (the
  compromise R12 of the colour uplift plan), and the per-bin reliability
  under the fix, not tabulated.
- Colour head growth rule, the end-of-run bar: the qualification ran at
  40-minute caps (`measure/e049_colour_head_qual/`); run A's 3,398 at
  2 h 16 min and the twin's 3,725 need a full-length decode; run B's own
  tree and the twin on the base tree are not run.
- Colour head on cmy, the control: sheets A and B of e044 decode to the
  October payloads on main 8efe4c74 with the growth rule firing
  (`measure/e044_colour_head_cmy/`, 2026-11-22), but the October records
  are six weeks of tree, another machine and, on B, nine operator switches
  away, so no cpu, wall or certificate delta is the two changes' own; the
  control (sheet A on machine 5 from an export of fbcc2870's src, the line in
  that RUN.md) is not run. Sheet B's colour lane cost 1,096.6 cpu-s against
  538.4 in 143 fits against 48, the cause not shown.
- The measured-channel gate (`tests/holo/test_measured_channel_gate.py`)
  decodes a 128-byte payload, K = 1, so its three arms stop at the
  metadata floor of 48; a stimulus whose fountain binds (k_total > 48:
  c2-k-r0550@10x10 at q of about 0.7 or more, or a c3 matrix of more than
  49 tiles) is owed, its decode time unmeasured (the module's comment at
  the arms; lane review 2026-11-24).
- A rendered page with hard-edged cells reads at 3 pixels a cell, mostly at 1 and not at 2; to debug (found 2026-12-02/03, a side test for the front-page picture `docs/images/bootstrap-stages.png`; the images and logs were scratch and are not kept, the recipe is this line). The image: the first stage-4 page of the release-2 print (`1i200-k-r0547-p100-v1@35x24`, 2 pages, 840 symbols a page, 765 needed) rasterized by Ghostscript in grey at 200 dpi (`-sDEVICE=pnggray -r200`): 1,653 x 2,339 px, pure black and white, every pixel inside the field equal to one cell of the volume's dot mask; for 2 and 3 pixels a cell every pixel repeated as a 2 x 2 or 3 x 3 block, no grey added. One decode each, 8 workers. At 1 pixel, `--dpi 200`: the survey voted no printed pitch ("tie or no snap") and worked at the declared one; 645 tiles certified in the first 45 s, 757 after the cold placement search, 8 short of the volume, NOT RECOVERED after 12 min 41 s; 22 tiles never placed, 46 placed under the attempt floor, 15 attempted and failed; 53.5 GB peak, in the cold search. At 2 pixels, `--dpi 400 --max-pages 1`: again no vote; 1 tile certified of 840, 4 poses and 1 word from 4,879 placement jobs, NOT RECOVERED in 117 s; the same with `--dpi-force 400`, and the same under a blind `./confetti.py sawtooth` file, whose detector refused both axes of the field ("no lattice line", the line 4.5 and 4.3 times over its spectrum's median, under 10). At 3 pixels, `--dpi 600 --max-pages 1`: no warning from the survey; VERIFIED byte-exact in 27 s, 767 tiles certified, 1.8 GB peak. The 1-pixel run carried no `--max-pages`, so 1 against 2 pixels is not a clean pair; 2 against 3 is. Open: why placement finds almost nothing on hard-edged cells at exactly 2 pixels a cell; why 83 tiles of an exact image miss at 1 pixel; what the cold search holds in memory there. The earlier picture's pane 4 (120 dpi, 0.6 pixel a cell, the October page; replaced 2026-12-03) placed nothing, as it must: a point sample sees about a third of the cells.

## Experiments

- e046's log lists print, scan and decode as owed while
  `scratch2/e046/M1..M3` and `A1..A5` exist on machine 1 with M1 VERIFIED
  (`f8c0be63…`, two captures, 5,165 certificates at exhaustion) — the
  §046.1 rows are owed.

### Experiment 049, the stage-5 cmy8 print on the AltaLink (`experiments/049-stage5-cmy8-dropped-lines.md`)

- Whether the repair tool belongs in util/: its apply and check steps are
  generic, but its detector needs the page's ground truth and a start
  pitch set for this print's scale (`experiments/049-stage5-cmy8-dropped-lines/`).
- Not run: one receiver run, fresh, on the 14 repaired scans alone, on
  the tree that verified; whether the repair alone closes in one pass, or
  the close needed the 2,354 unrepaired and 1,002 analyzer certificates.
- Not run: the receiver on the untouched 2400 dpi page 7, fresh (proposed
  2026-11-12 with `--dpi-force 2354 --max-pages 7` into run-p7-control);
  whether page 7's 3,725 comes from the repair rather than the tree, the
  resolution or the page count.
- Not run: today's main on the unrepaired scans, and on the repaired
  scans; whether the exact level scale and the composite pose read the
  damaged print as it stands, and how far the old trees' numbers hold.
- Not run: each resolution alone, 1200 or 2400 dpi, repaired; which
  resolution carries the read, and whether one scan per sheet suffices.
- Not run: the read of a page against what is printed on its back (page 7
  has no back print, pages 1 to 6 have); whether double-sided printing
  costs anything on this paper.
- Not run: a blind estimate of the steps on unrepaired page 7, without the
  ground truth (the mean pitch as the prior, or a line finder from the
  scan alone); whether a finder without the original can repair or read
  such a print.
- Not run: the repair with each inserted pixel doubled, or 2 px before and
  2 after the line, instead of the 4 px block repeated; whether the
  insertion pattern changes the repaired cells' error.
- Not run: print-duplex.ps sent raw to the AltaLink with a ruler or comb
  check, or one cupsfilter line against the queue's printer description;
  the cause, and whether the PostScript route prints this job at true size.
- Not run: the same PDF sent with the job attribute print-scaling=none, or
  a PDF whose page is not taller than A4; whether the printer's auto
  scaling, set off by a page a quarter dot taller than the sheet, is the
  cause. The printer does not list print-scaling among its job-creation
  attributes, so the job may not carry it; a PDF whose page is not taller
  than A4 does not depend on that.
- Not run: comb_check.py and comb_fine.py on the 2026-11-12 Preview scan
  with the output kept, and a decode of that scan; whether the second
  route drops lines on another schedule, and what that does to the read.
- Not run: the comb step check on the HP M281's cmy8 sheet of 2026-11-08
  and on a true-size AltaLink PostScript sheet such as e046's, with the
  same instruments; whether the comb belongs only to the AltaLink's PDF
  path (an earlier comparison with an e046 sheet was judged not solid).

## LDPC ladder v2 (`ladder2/`, docs/LDPC-LADDER-V2.md; branch `ldpc-ladder-v2`)

- The planner's acceptance bar (union bound at Shannon + 0.8 dB) admits
  codes at the 1e-4 undetected edge by construction: the S4 refusals sit
  at 11–54 per 10⁵ at the 1 % point. A margin (Shannon + 0.5 dB, or the
  bar one weight up) or a bar on the post-CRC rate is §9 R3's call
  (design §4.3, §9 R3). Its constant 10.8 is 10.87 rounded down (one
  weight short at r0547/r0469) and assumes 64 words at Z 32 too; the
  lifter's gate knob (16) sits below the bar from r0469 down — make it
  max(gate bar, acceptance bar) (design §3.3, 2026-10-19 review).
- BUILT 2026-10-19 behind CampaignConfig flags, off for c1-rank /
  c2-accept and on for c3-search (design §8.1 Wave A; the Opus refuter's
  dispositions in §3.4): the S2 operating-region rate rule with a Poisson
  tail test at few trials, distinct-trial S3 counts recorded (the rate
  stays point-trial, refuter M3), Z in the S1 key, all-duplicate
  candidates dead for backfill, S4 walking down the ranking, the
  lifter's gate raised above the acceptance bar and extended to
  three-bit words (`lift_bar_margin`, `lift_gate_triples`). Still open
  here: the lifter's gate knob is below the acceptance bar whenever the
  levers are off (the margin lever is the fix, c1/c2 ran without it).
- `_apply_accept_bar` and the acceptance verdict never check that the
  digests are present (§4 item 1 says they are); latent.
- DONE 2026-10-20: the leaderboard ranking `v2` breaks ties within
  0.02 dB by the floor (fewer S4 undetected decodes) and no longer ranks
  on decode cost, whose v1 comparison used iterations measured at
  different Es/N0 grid points (the SET-1 review; design §1.2). SET-1
  stays on `v1`; SET-2 (the v2 picks) is the owner's call. Open: a cost
  comparison at a COMMON Es/N0 if cost should ever rank again, and the
  ranking statistic itself — the S3 1 % point carries the winner's
  curse at ~0.02 dB, an S4-corrected point would rank more honestly.
- `s2_keep` (4 + best per family) does not scale with the candidate
  pool: in c3-search (24 candidates, six seeds) c2-accept's accepted
  r0547 code fell out of the S2 picks before S3, and the S4 backfill
  then walked r0547 down to an F2 0.35 dB slower — scale the keep with
  the pool (8 at 24 candidates) and cap the backfill at, say, 0.1 dB
  behind the rung's fastest refused code (design §8.1, c3-search).
  BUILT 2026-10-20, off by default, no campaign sets them yet:
  `s2_keep_frac` (keep ≥ ceil(frac × the S2 pool), the pool being one
  best seed per candidate; 1/3 keeps that code, which sits at S2 rank
  18 of 52, and every SET-1 code in c3's pools, at 271 more S3 picks,
  ~40 M decodes), `s2_keep_within_db` (keep every code within that
  many dB of the best S2 es1; 0.031 keeps it at 56 more picks, ~8 M,
  but misses the SET-1 codes 0.05–0.47 dB behind) and
  `s4_backfill_max_db` (the walk skips every code more than that
  behind the ranking's best S3 1 % point and walks on in rank order —
  rank_s3 is not monotone in s3_es1 — and a rung whose within-cap walk
  is all refused alarms on the cap; at 0.1, c3's r0547 skips the F2
  0.39 dB behind).
  Tests: `ladder2/tests/test_l2_campaign_keep.py`.
- The planner's acceptance judges single and pair minima only; a
  recorded `triple_min` below the bar refuses nothing before S4 (by
  design; refuter L1).
- Small z (BUILT 2026-10-19, `ladder2/lib/peg_repair.py`,
  `families_cap.py`; `ladder2/docs/SMALL-Z-2026-10-19.md`) and the span
  rule (BUILT, `families_span.py`; `ladder2/docs/LAST-ROWS-2026-10-19.md`):
  k 3520's floor is reachable (z 32 span 3), k 3712's costs 0.07–0.11 dB
  for pair/triple ≥ 10 on every code. The CROWDING check is BUILT
  (2026-10-20): `ladder2/lib/floors_words.py` finds every
  codeword of ≤ t_max light-column information bits under a weight
  (exhaustive on the accumulator; recall and the union-bound floor
  against S4 in `measure/ladder2-floor-words/README.md`) and the lift
  gate `gate_words` / `word_bar` (CampaignConfig.lift_gate_words,
  word_bar_for) re-places against it. c6-low and c7-top (2026-10-23/24)
  lifted every rung with it: at the top four rungs no waterfall gain
  beyond the tie window (the finite-length price binds there), two
  picks moved on the pooled floor; PBRL at z 32 with the gate (c8-low,
  2026-10-24) took r0250 / r0203 at the floor bar's edge and lost
  everywhere above — the bottom rungs' lever is now a FLOOR lever for
  z 32 PBRL, and R3's ruling on the bar.
- F5, the ARA precode family, is BUILT and measured (branch `l2-ara`,
  `ladder2/lib/families_ara.py`, `ladder2/docs/ARA-2026-10-20.md`): not
  a floor lever (the accumulator maps u_j + u_{j+1} to one state flip;
  r0625 +0.04–1.0 dB, r0859 +0.27 dB and up, r0406's waterfall-tied
  full ARA at 3–6× the F3 reference's undetected share). Owed if wanted:
  S4 on the one clean F5 code (r0406 f 0.5 light, +0.086 dB, 0 of
  30,000); the lifter's distinct-shift mask and weight gate for
  punctured state columns (`peg.py`: 21 of 48 F5 lifts kept a repeated
  state shift); a precoder whose lightest input is not weight 2.
- Full density evolution is BUILT (`ladder2/lib/de_full.py`, 2026-10-19)
  and equals PEXIT within 0.02 dB where no DE floor binds; a DE-driven
  profile optimiser is parked until a compiled box-plus kernel brings a
  threshold under ~10 s (now ~150 cpu-s at 2¹¹ points; design §3.2).
- FUTURE (the owner stopped the search 2026-10-24 with SET-1 as
  published): the external cross-check — one 5G NR base graph (BG2, and
  BG1 at the top rates) lifted to n ≈ 4096 at three shared rates and
  measured on this harness under the production decoder, as the
  literature reference beside the ladder (ladder2/docs/LITERATURE.md).
  It improves no rung; it says whether any known construction does
  better at this length and decoder, where the ladder sits
  0.40–0.66 dB above the finite-length bound at every rung and the
  bottom four are floor-bound. A few hours; the one measurement that
  would close the search question for the record.
- `ladder2/lib/campaign_plan.py` is 1,090 lines after the 2026-10-20
  planner and gate plumbing: split it along the S3/S4 acceptance seam.
- `ladder2/lib/mc.py` records the undetected words' weights but not the
  words: a few stored words per code would let the CRC cover be checked
  per word rather than per weight class (design §3.7).
- F2 WEIGHT RULE (BUILT 2026-10-20; `ladder2/lib/families_pbrl.py`,
  `CampaignConfig.f2_rule`, record measure/ladder2-pbrl-weight/README.md).
  Under `f2_rule="weightn"` (pairs target), F2 at z 64 leads the published
  SET-1 code by 0.47 / 0.22 / 0.17 / 0.13 dB at r0203 / r0250 / r0313 /
  r0359. 10 of 12 codes read 0 undetected in 4,000 trials.
  - DONE: c6-low (2026-10-23) — its F2 weightn z 64 codes hold r0359 …
    r0203 in SET-1, −0.14 … −0.42 dB on the rung final, S4-accepted and
    clean on the pooled floor (the fastest F2 at r0250 / r0203 fail it).
  - DONE: c8-low (2026-10-24), z 32 under the word gate — r0250 / r0203
    by 0.08 / 0.06 dB at the bar's edge (pooled 19 / 20 of 20), behind
    at r0469–r0313; the fastest z 32 codes fail the bar by 2–5 counts.
  - DONE 2026-10-21 (refuter): ruled F2 lifts gate at max(campaign bar,
    T) (`campaign_plan.lift_kw_for_cand`). The rule bounds the SUPPORT
    (B ≥ T), not a codeword; the gate at T was met by 8 of 48 measured
    lifts (exact pairs 0.59–1.0 T), and an unmet gate keeps the best
    attempt for the acceptance bar of 24.
  - Owed (a ruling): whether a ruled F2 lift that misses T should be
    refused rather than judged at the common acceptance bar.
  - Owed: the z 32 crowding words (3–6 bits, weight 29–42) that the
    target does not reach.

## Bootstrap (`bootstrap/`, docs/BOOTSTRAP-DESIGN.md)

The live open list of the deep-time chain since 2026-10-26; it replaces
bootstrap/README.md "Open", FINDINGS.md "Open questions" and the stage
READMEs' lists (RECORD-2026-10-20.md "Owed after this session" is kept as
written). RECORD = bootstrap/RECORD-2026-10-20.md; rulings by number;
relative paths are under bootstrap/.

- The findings and considerations of the study of 2026-11-23, before release 2 (the finder's path, the paper's single points of failure, the stage-5 row and page boundaries, the tooling of the regeneration round, the owner's own list), with their pointers: bootstrap/bootstrap-open-items.md. A record of considerations, not a plan; nothing in it is ordered.

### Stage 5, the release tag on paper (`bootstrap/stage5/`, branch stage5-experiment, 2026-11-06)

- Not printed (2026-12-01): the print set of the run of 2026-12-01,
  bootstrap/build/print/2026-12-01-0e167372 (stages 1 to 4 and the three
  stage-5 rows of that day, c2-cmy-r0850, c2-cmy8-r0775x0850x0700 and
  c2-k-r0850, all @52x36, q 0.7, A4-6mm, 11, 8 and 21 pages, from the
  stage-5 payload ec6771b2…, 11,371,008 B); its simulated round trips
  VERIFIED on all three rows (the simulate.json records under
  bootstrap/build/stage5/simulate/). The stage-4 and stage-5 figures of
  this file are those of the run of 2026-12-01. The release carries this
  file itself, so its tree is not the tree of that run: a generation on
  the release prints the release's own commit id in the stage-4 and
  stage-5 headers and gives stage-5 sizes of its own, while stages 1 to 3
  and stage 4's payload are the same bytes (stage 4's payload does not
  depend on the commit: on 2026-12-02 a trial in a release checkout made
  from an export, whose stage-4 tree was cut from that checkout's own
  commit, gave the payload cd3f4290c796 of that run). Stage 5's pages are generated on the rows set on
  2026-12-02, the day after that run (the next line). Those rows have no
  pages and no simulated decode in these records; open. Each print
  on a go, after a VERIFIED simulated decode, with its line in docs/EXPERIMENT-LOG.md
  (`bootstrap/stage5/README.md`, State, 2026-12-01). Until 2026-12-01 the
  line read: Not printed (2026-11-09): the three stage-5 jobs with the stage-4 header
  rule (card 10 of bootstrap/PIPELINE-REVIEW-2026-11-08.md), under
  bootstrap/build/sheets-run9/stage5/, all from the ustar payload a54ffb5e
  (9,703,936 B): the cmy row (9 pages), the cmy8 three-width row (7 pages)
  and k-r0850-q07/ (18 pages). Their data fields are identical pixel for
  pixel to the jobs verified on 2026-11-08 (header_diff PASS on all three
  rows). Their simulated round trips have not run; the chain's rule wants
  them before any print (Process and evidence below). Each print on a go,
  with its line in docs/EXPERIMENT-LOG.md (`bootstrap/stage5/README.md`,
  State 2026-11-08). The hand-made jobs under bootstrap/build/stage5/print/
  were deleted on 2026-11-09 with the attic
  (bootstrap/ARCHIVE-INDEX-2026-11-09.md). Of the stages 1 to 4 print, the
  vector print print-2026-11-08-vector.pdf (524727ac…) was printed on
  2026-11-08 evening and read back to the restored tree; the 1-bit
  print-2026-11-08.pdf (bfc0924d88140ca4…) was not printed. One sheet of
  sheets-run4's cmy8 job went through the M281 the same evening, for
  completeness, and certified 0 tiles (docs/EXPERIMENT-LOG.md, 2026-11-08).
  Until 2026-11-09 the line read: Not printed (2026-11-08): the three
  stage-5 jobs of the chain's build,
  under bootstrap/build/sheets-run4/stage5/, all from the ustar payload
  a54ffb5e (9,703,936 B): cmy-r0850-q07/ (9 pages) and
  cmy8-r0775x0850x0700-q07/ (7 pages), both VERIFIED by holo3 on
  simulated 1200 dpi renders (the hand-made jobs of the morning,
  bootstrap/build/stage5/print/cmy-r0850-q07-sheets/ and
  cmy8-3w-q07-sheets/, equal in their PostScript), and k-r0850-q07/ (18
  pages, VERIFIED the same way on 2026-11-08 evening); and the print of stages 1 to 4,
  bootstrap/build/sheets-run4/print-2026-11-08.pdf (bfc0924d88140ca4…,
  six 1-bit pages, 3,878,775 B), with the vector print
  print-2026-11-08-vector.pdf (524727ac…) beside it. Each on a go, with
  its line in docs/EXPERIMENT-LOG.md (`bootstrap/stage5/README.md`, State
  2026-11-08).
- The row for stage 5 is the owner's choice: c2-cmy-r0850x0775@52x36, 11
  pages on the HP M281 (its rgb route; the cmy family's two streams, hi
  and lo, at r0850 and r0775: the stream that reads worse on that printer,
  lo, has the lower rate; the cmy row closed on paper there on 2026-11-07,
  at r0850 on both streams), or c2-cmy8-r0775x0775x0700@52x36, 8 pages on
  the Xerox AltaLink C8245 (cyan and magenta at r0775, yellow at r0700;
  the M281 refuses CMY8: single-toner cells only on its
  rgb route; no cmy8 volume across several sheets has closed on paper in
  one run from nothing (experiment 049's seven pages closed only through
  chains of resumed runs)),
  or c2-k-r0850@52x36, 21 pages on the M281, K only (the owner's third
  row of 2026-11-08; c2-k-r0850 has not been read on paper from the M281,
  only in simulation), all at q 0.7 on A4-6mm; for the stage-5 payload of
  the run of 2026-12-01, 11,371,008 B, the planner gives these page counts
  (e723c6ef). The owner set the rungs on 2026-12-02, his review of them,
  which he had expected on 2026-11-29 ("i expect the stage-5 rungs to
  change slightly, on cmy8 cmy k. to be discussed"): "CMY8: r0775 / r0775
  / r0700, M down only", "CMY: take the weaker stream done 1.", "K: leave
  as is." (e723c6ef). Until 2026-12-02 the rows were c2-cmy-r0850@52x36
  and c2-cmy8-r0775x0850x0700@52x36, 11 and 8 pages on the same payload
  (built and VERIFIED in simulation in the run of 2026-12-01); until
  2026-12-01 the line read: The row for stage 5 is the owner's choice:
  c2-cmy-r0850@52x36, 9 pages on the HP M281 (its rgb route; the row
  closed on paper there on 2026-11-07), or c2-cmy8-r0775x0850x0700@52x36,
  7 pages on the Xerox AltaLink C8245 (the M281 refuses CMY8: single-toner
  cells only on its rgb route; no cmy8 volume has closed across several
  sheets on paper), or c2-k-r0850@52x36, 18 pages on the M281, K only (the
  owner's third row of 2026-11-08).
- The page counts of the next line are of the payload of 2026-11-06, and
  the page boundaries of bootstrap/bootstrap-open-items.md, 3.2, of
  release 1's; neither was re-measured on the payload of the run of
  2026-12-01; open.
- The row and the source fraction are the owner's call: the payload of
  2026-11-06 (9,700,684 B) is 6 pages on c2-cmy8-r0850 at q 0.7 and 8 at
  q 0.5, 7 / 9 on the three-width row, 7 / 10 on c2-cmy8-r0700 (A4-4mm,
  p120; `bootstrap/stage5/pages.py`); cmy8 has only been printed on the
  AltaLink, and one cmy8 volume, experiment 049's seven pages, has spanned
  several sheets on paper (`bootstrap/stage5/README.md`).
- Boundaries within reach of small levers: c2-cmy8-r0547 at q 0.7 is
  46,258 B over the 9-page line; the three-width row at q 0.7 is 310,578 B
  over the 6-page line (both on release 1's payload, not re-measured on
  the payload of the run of 2026-12-01); e.py's 40,615 B with its three head lines, the
  ustar payload's first member since 2026-11-07 (in the stage-5 payload
  of the run of 2026-12-01; 40,701 B in the payload remade
  2026-11-08; 40,558 B in the payload of 2026-11-07; 40,219 B in the
  length-prefixed framing printed 2026-11-07), could travel in the stage-4 tree instead (ESTIMATE about 5 KB in d.ata); the chunks start
  cold (ESTIMATE 10-15 KB each); model arms not tried are listed in
  `bootstrap/stage5/cm/RESULTS.md`, Not done.
- The big .xz union (overnight-ALL, 1,634,252 B) travels as its 33,961,964 B
  of JSONL and is re-made by the finder's liblzma at preset 9 / CRC64
  (version-bound; a mismatch is reported and the content-equal file
  written); the four small unions and the two PNGs whose deflate no zlib
  here reproduces are stored (`bootstrap/stage5/DESIGN.md`).
- e.py's Python floor is 3.11 (int.from_bytes without a byte order);
  tested on 3.15t and refused by 3.9; 3.11-3.14 untested. The finder's
  decode time at fewer cores than 8 is ESTIMATE from the chunk sizes
  (`bootstrap/stage5/README.md`).
- The JPEG recoder's adversarial set was not re-run after the two
  exception-wrapping edits; no real progressive JPEG was tested
  (`bootstrap/stage5/codecs/RESULTS.md`, Not done).
- The print candidate of 2026-11-07 (c2-cmy-r0850@52x36, A4-6mm, hp-m281,
  q 0.7, 9 pages; print.pdf and the headed PostScript under
  bootstrap/build/stage5/print/) was printed, scanned at 1200 dpi and
  closed by holo3 the same day, the first c2-cmy close on paper and the
  first across nine sheets (docs/EXPERIMENT-LOG.md); the simulated round
  trip the rule wants first was never run for those sheets (it ran on
  2026-11-08 for the ustar payload's pages, VERIFIED). The sheets carry the
  length-prefixed framing; the ustar framing of the same afternoon needs
  its pages generated anew for a reprint, the count unchanged at 9
  (`bootstrap/stage5/README.md`, The print candidate).
- The header's margin took a tile on both axes (the fit to A4-6mm, 53x37 to
  52x36); the owner (2026-11-07): only x needed it, a 53x36 field on A4-4mm
  or the field shifted right keeps the y tiles' redundancy; whether the
  generator takes a grid below the paper's fit, and what the M281's clip
  does to a shifted field, is to be measured.
- CLOSED 2026-12-02 (e723c6ef): the release ids are read from git when a
  tool runs (bootstrap/release.py, its docstring). The release is the
  annotated tag release-N-export with the highest N that HEAD reaches, in the checkout
  that holds bootstrap/, else in ~/src/<repo>, where <repo> is the public
  repository's name, the one field bootstrap/release.json keeps; its commit, tag
  object, tree and date are the ones that tag names, and the two raw
  objects stage 5 puts into e.py come from git cat-file. The page headers
  print the commit's first 8 hex, read when the pages are built. So in a
  clone of the public repository at its tag, or of its main after a later
  commit, every tool of the chain takes that tag's release (the owner,
  2026-12-02: "will release-2-export be able to regenerate stage-1 -
  stage-5 in its main if the commit id are read out at runtime? they
  don't need to optimize, they can use what we worked out now.").
  From 2026-11-08 to 2026-12-02 bootstrap/release.json spelled the ids and
  two raw objects were kept under bootstrap/stage5/git/; on 2026-12-01
  they were written by hand for the run of that day (0e167372); release
  1's pair of raw objects stays there. The tag word on line 5 of
  bootstrap/stage4/stage-4-readme.md is spelled by hand
  (bootstrap/bootstrap-open-items.md, 1.5); open.
- A release checkout regenerating stages 1 to 5 from its own tag (the
  owner's question of 2026-12-02 in the line above), tried on 2026-12-02,
  22:41 to 22:59, on an export of the tree at e723c6ef made into a
  throwaway git repository with one commit and an annotated tag
  release-2-export (bootstrap/build/extreme/export-try/paper-store-rel;
  the logs bootstrap/build/extreme/logs/refresh.log and try-*.log). The
  export held 2,882 files, without bootstrap/test_release.py. In the
  throwaway repository release.py resolved the release to that
  repository itself, tag
  release-2-export. chain_v2.py build: exit 0, upper typed 2,684, a.py
  6372c495, b.py 950eaf99, the R2 payload 5,464 B on 2 pages, 211 blocks,
  the values of the tree it was exported from. stage4/e2e_d.py all --fresh
  --date 2026-12-01 --workers 8: exit 0, the tree 142 files, d.ata
  197,393 B (39d66691e57d), the payload 201,321 B (cd3f4290c796), the
  bytes of the run of 2026-12-01, on 2 pages, holo3 byte-exact on both
  simulated scan variants; its pages' PDF is another file (c03626c6c1b8
  against d314e9fac00f), with the same payload; its header names the
  throwaway repository's commit.
  stage5/export_tag.py: exit 0, the tag's tree exported and checked,
  2,882 files. The trial used this machine's interpreter and typefaces.
  Stage 5's pack, round trip and print set have not been run from a
  release checkout; open.

### Stage 4, the release (what c.py restores)

- (2026-11-02) The selection law, the requirements file, flat names, a
  release from a current commit and the self-unpacking payload are
  answered for the new payload by stage 4's d.py + d.ata
  (bootstrap/stage4/README.md); the printed T1 of 2026-10-26 keeps those
  gaps. Numpy-free reference implementations stay the far answer; the
  LDPC tables have one since 2026-11-02, the repo's
  src/paperholo/ldpc_pure.py, not in the stage-4 tree as selected (d.py
  regenerates the tables itself). What stays open is in the next line.
- Stage 4's payload of the run of 2026-12-01 is built
  (2026-12-01, 07:18:51 to 07:33:58, `e2e_d.py all --fresh --date
  2026-12-01 --workers 8`; `bootstrap/stage4/README.md`, State,
  2026-12-01): the header with the cm2 orders 0, 1, 2, 3, 5, 8, 12, 16 (a
  fresh search; four tuples tied at an objective of 3,925 B, the cm2 bytes
  plus 1 B an order; the fewer orders, then the lower ideal, decided) + d.py (13,004 B, cm2 3,917 B under the counting rule 2497
  (a weight's prior is 2, the count of the bit seen goes up by 4, the
  other count is cut to the smaller of itself and a ninth of itself plus
  7; until 2026-12-01 the rule 1142: prior 1, up by 1, a quarter plus 2),
  3,905 B under 1142 at the same orders, the same d.py, in the build of
  2026-11-09)
  + d.ata (197,393 B; 142 files under the rule
  d.ata-2026-11-30, whose analyzer holds the five commands ladder,
  export-facts, union-base, close and merge-facts) = 201,321 B, 15,664 B
  under the 2-page line, 2 pages of C3-K-R0547@35x24 at q 0.5, holo3
  byte-exact on both simulated scan variants. Stage 3's checks of c.py against
  it passed, 07:36:17 to 07:53:46: unit_c, and e2e_c end to end (run
  free, in both cases, upper and lower). Made again on 2026-12-02 with the
  same command, 22:59:59 to 23:14:46, from the release of the run of
  2026-12-01: the payload cd3f4290c796 and d.ata 39d66691e57d, the same
  bytes (bootstrap/build/extreme/logs/refresh.log, r3-stage4.out). The
  trial in a release checkout: Stage 5 above. Open: the print, on a go, and the driver's case
  rule (the next line). Until 2026-12-01 the line read: Stage 4's payload
  is built (2026-11-02, bootstrap/stage4/, its README):
  the header with the cm2 orders (2026-11-03: 0, 1, 2, 3, 5, 8, 13, 16,
  the backward elimination's winner) + d.py (self-primed union-7p, 13,004 B, cm2
  3,908 B) + d.ata (197,603 B) = 201,522 B, 2 pages of C3-K-R0547@35x24 at
  q 0.5, qualified by `e2e_d.py all` (simulated scans through holo3
  byte-exact). c.py's side is built (2026-11-03, cards 5.4 to 5.6 of
  STAGE3-REVAMP-2026-11-03.md: n and the orders from the header, the
  2-byte length, d.py through the zero-state decoder, d.ata; converged
  once, 5.9; `stage3/README.md`). Open: the re-pack at
  orders_d.py's search tuple (0, 1, 2, 3, 5, 8, 12, 16, 35, 3,904 B, -4 B)
  with the pages regenerated (done 2026-11-08: the payload 201,817 B with
  the readme's words of 2026-11-07, 2 pages, holo3 byte-exact;
  `bootstrap/stage4/README.md`, State 2026-11-08), the print (`rebuild_v2.py --out OUT --date D --stage5 build/stage5/cm2-final/payload.bin --twice`;
  since 2026-11-08 evening --commit and --vol default to release.json and stage4.json, OUT without --out to build/print/DATE-HEAD8/ with PRINT-SET.txt;
  on a go), the next public export so the finder's receiver takes the
  capital id itself (3cf7be15; the driver lower-cases until then).
- The stage-4 driver lower-cases every format id that does not begin
  with L: before the receiver reads it, a line written for release 1's receiver, which
  read lower case only (bootstrap/stage4/stage-4-driver.py:105). The
  receiver of release 2 takes the capital id itself: 3cf7be15
  (2026-11-02) is an ancestor of e723c6ef (git merge-base
  --is-ancestor). The driver still lower-cases, and stage 4's README
  lists it as owed (`bootstrap/stage4/README.md`, Owed); open.
- Where the unplaced tile of d-05 and d-08 sits (839 / 840 placed on
  paper), beside the left-margin header strip (0dfb3fed) or not: a c.py or
  holo3 diag on the existing scans, on the owner's go (today's record
  PAPER-2026-10-26.md).
- The stage-4 sheets' bigger margins (ruling 62) wait for the next
  regeneration; the regeneration of 2026-11-02 kept A4-6mm
  (bootstrap/stage4/README.md, Owed); the header strip is done
  (0dfb3fed), the bitmap untouched (RECORD:1969-1971, :2238-2239).
- holo3 from the release tree to the close on d-01..d-09 once the data
  files are in, with the result and its sha recorded (the 10-26 run was
  stopped by the owner at 7,554 / 7,560 certified) (today's record
  PAPER-2026-10-26.md).
- The 600 dpi margin: seven whole pages certified 5,723 of 6,260 (817.6 a
  page, worst 774), so the volume needs 8 pages at the mean and 9 at the
  worst page's rate, and a second scanner or 1200 dpi on paper would say
  more (today's record PAPER-2026-10-26.md).
- Other families for the archive (planner, q 0.5) are K c2 7 pages, cmy8
  c3 6, cmy8 c2 3, cmy c3 8, cmy c2 4 and cmy c3 r0850 5, but c.py is
  K-only and a colour monolith would not fit 2 R2 pages, so no action
  without a ruling (FINDINGS.md §16).
- Archive codec levers: paq8l -8 at −8.9 % (14 pages, pure-Python decode
  ~24-36 h ESTIMATE), source-code contexts in strong2 (ruling 31(c)), the
  strong2 A/Bs (bit-history counter, indent / line-start / identifier
  contexts, identifier dictionary), Roadroller on T1-T3, counter cap 8/11
  and AQC at the next codec revision, with the 10-26 lrzip -zpaq
  (1,853,119 B) and xz -9e matching the recorded rows (RECORD:803-806,
  :2177-2180; LEVERS §§1-4; `r3/arch/README.md:263-270`;
  `priorart/zpaq/README.md:33-49`).
- The archive row: r0700 at q 0.5 as the page lever (ruling 27) or c.py
  retargeted to the ladder v2 SET-1 codes now on main (ruling 36, "for
  later"), either of which changes c.py and re-opens the convergence
  (RECORD:529, :937-947).
- R3's open questions: the runtime target (~40 s a page on machine 1), partial
  pages and confetti, one volume or many (K > 16,384, i.e. over 4,315,100
  B, is refused; ruling 63 sets no K rule), and stop at the first close or
  read on (`r3/README.md:514-532`); one volume and the stop at the first
  close ruled 2026-11-03 and built (card 5.6 of STAGE3-REVAMP-2026-11-03.md).
- Ageing: re-scan the oldest sheets, mechanical stress on c3 pages, sub-Tg
  heat, an ISO 11798 battery, old printouts, a natural-ageing shelf (the
  10-26 printed pages could start it), and the optional paper test on the
  printed e033 sheets A/A2/G (r0550), hardware, each on the owner's go
  (RECORD:556-563, :2214-2217; `r3/AGING-2026-10-20.md`).

### Stage 3, c.py (`bootstrap/stage3/`)

- OPEN (2026-11-09): Scan.first_tile is the one step of c.py that fails on
  the 90 % print of 2026-11-08 (bootstrap/stage3/FIRST-TILE-2026-11-08.md):
  its 5 pads and 18 counter bits must read exact, and the page lattice is
  0.3 to 0.8 % off in pitch across a block. Measured pick: BCH decoding of
  the ordered candidates with one wrong pad allowed (about +350 coded B,
  under 1 s a block) and the origin shift by Scan.phase (+50 B); behind
  it the block refit's unwrapping, block offsets near the origin, and the
  1.2 contrast gate of track and phase. Not landed; c.py's convergence
  re-opens with it.
- NEXT (2026-11-06): the physical print of the new print PDF of 2026-11-06
  when the build lands (sheets 1 to 4 from the stage-2 revamp's chain, the
  stage-4 pages unchanged; the QR codes remade with segno and zxing-cpp
  from a scratch directory, print_sheets.py's chunk pin replaced by the
  block count; step F of STAGE2-REVAMP-2026-11-05.md) and its scans and
  phone pictures, on the owner's go; then Python 3.11.
  print-2026-11-05.pdf (2f6cd5ce…, round 2's) is superseded, never printed.
  The PDF to print is now the sheet review's
  build/sheets-review/print-2026-11-06.pdf (ded870a9…; the stage-1 round's
  print with the owner's layout items of 2026-11-06 evening,
  bootstrap/SHEETS-REVIEW-2026-11-06.md), once he passes its previews; the
  stage-1 round's build/sheets-stage1-round/print-2026-11-06.pdf and the
  stage-2 round's build/sheets/print-2026-11-06.pdf of 13:20 are
  superseded, never printed. Since 2026-11-07 morning the candidate is
  build/sheets-c2/print-2026-11-07.pdf (04c8c1da…, the sheet review's
  layout with c.py of the seeded search, 211 blocks), not printed; the
  stage-1 round's print-2026-11-06.pdf (d856c9fe…) was typed on paper
  2026-11-07 (typed-11-06, docs/EXPERIMENT-LOG.md). Since 2026-11-08 the
  candidate is build/sheets-run4/print-2026-11-08.pdf (bfc0924d88140ca4…,
  six 1-bit pages, 3,878,775 B; the all-out run: typed 2,692, 31 data
  lines, c.py 721b184e, 211 blocks, the stage-4 payload of 201,817 B),
  with the vector print print-2026-11-08-vector.pdf (524727ac…) beside
  it, not printed. The run's first build, build/sheets-run2/
  print-2026-11-08.pdf (5eae363f…, sheets 1 and 2 grey JPEG), is
  superseded, never printed. From 2026-11-10 the set of record was the
  cold round's, build/print/2026-11-09-360db5eb (25870aed).
  On 2026-12-01 the run of that day built the set
  build/print/2026-12-01-0e167372: print-2026-12-01.pdf (ebcabc82840abe0b…,
  3,879,509 B; the round of
  2026-12-01: typed 2,684, 31 data lines, c.py 8a35bc6a, 211 blocks, the
  stage-4 payload of 201,321 B), with the vector print
  print-2026-12-01-vector.pdf (decd4a48…)
  beside it, not printed.
- make_c's start from the tree's c.py does not continue the descent that
  made it: run on the landed text on 2026-12-01 (8 workers, 716 s), it
  rebuilt the program from the readable source and carried the text's
  names onto it, 99.2 % of the 644 bound names (bootstrap/build/extreme/
  measurements/wt-tree-confirm/make_c-20261201-065848.log), began at 43,771.8 ideal bits against the 43,703.6 of the text
  itself, and ended at 43,759.8, 56.3 bits (7.0 B) worse, so the tree's
  c.py stayed (7be2248d; bootstrap/build/extreme/measurements/
  wt-tree-confirm/make_c.json). A re-run from the tree thus searches from
  a worse point than the text it starts from; not addressed.
- make_c's default cap of 3 passes (bootstrap/cli.py:66) is below the 7
  passes the kept start of the round of 2026-12-01 needed (7be2248d, run
  with --passes 64; bootstrap/build/stage3/make_c.json); a run at the
  default stops short; not addressed.
- Not run, physical, on the owner's go after the print of record exists:
  2,400 dpi on paper (the ladder spans it, 12.07 px at c3).
- Not run: Python 3.11, the chain's floor (ruling 53), on the revamped
  chain (card 5.10); no 3.11 interpreter on this machine, and installing
  one needs the owner's approval.
- (2026-11-05) The final qualification ran on the final c.py: the end to
  end with d.py on arch, arch40 and free; the generated form against the
  readable on the 29 flat images and the 12 renders, identical; 146 pitch
  and distortion images, 90 closing from page 1, every placed tile of the
  38 partial pages certified, 18 whole pages not closing (plain 300 dpi,
  area 400, three heavy blurs, rotations of 15 degrees and more, the
  24 % keystone, the two strongest noisy warps); scale 0.90 to 1.10 all
  close. Not run as such: the review's rough channel (rough1200 p0/p1/p3,
  rough600 T1 15 pages; `stage3/review/REFUTER-2026-10-23.md:66-69,
  :183-188`), the channel variants combo and s2400, and turns 90 and 270
  (RECORD:1952); on the owner's go, or closed as covered.
- (2026-11-05) The owner's phone pictures of 2026-11-05 (EXPERIMENT-LOG)
  were read by the readable of the evening of 2026-11-04 (c_new.py
  633a1df0, before the guard and the respellings), not by today's c.py;
  their folder, scratch/typed-11-04/, was outside the night's reads. A
  re-read with the final c.py waits for the owner.
- (2026-11-05) d.py's walls in the e2e were 664 to 705 s against 431 to
  440 s before; the machine was loaded (other lanes at once); not
  investigated.

### Stage 2, b.py and the R2 page (`bootstrap/r2reader/`, R2-FORMAT.md)

- ANSWERED 2026-11-06: the order tuple of the stage-2 revamp (the owner,
  2026-11-05: "the interesting question will be what the optimal tuple is
  for b(), and then see if that works for c.py (or can be amended to the
  optimum)"). The tuple stays a.py's default (0,1,2,3,4,6); c.py's own
  best, (0,1,2,3,4,6,13,21), codes it 3 B smaller on pages with kilobytes
  to spare and would cost b.py's call d(g%x,c) an explicit tuple, about 20
  typed characters; the owner: "doesn't have to"
  (build/stage3-revamp/landing/round2/orders/).
- DECIDED 2026-11-06: the guard width, 128 bits (64 in the measured
  readers until then), with the generator's refusal of the structured
  payloads as step A built it (R2-FORMAT.md, "The gates").
- DECIDED 2026-11-06: the binding of blocks to their print: bound to
  nothing, the sheets labelled, one print a session (the owner's frame of
  2026-11-06, "agree"; ruling 63's "assume good labelling of sheets"); a
  full set from another print decodes under this b.py's bytes, a mix of
  two stalls; the length binding and the 32-bit tag (about 12 glyphs,
  unmeasured) not taken (STAGE2-REVAMP-2026-11-05.md, residue/v6).
- The structured gate (r2/gen.py, exit 3) refuses two payload shapes, the
  128 bits below bit 208(N-1) all zero and the 104 bits there all one,
  about once in 2^104 for a cm2 stream: make_typed.frontier records the
  refusal and takes the next tuple (build.py, which appended a newline,
  retired 2026-11-06), e2e reports the refusal and does not pad; gate_count runs
  before gate_structured, so an over-300 payload with its top bits one is
  refused as too large (cosmetic; the A review).
- Deferred 2026-11-06 to the close of the stage-1 round, the owner: "in
  the future we'll again be doing full passes, just not this one.": the
  full passes on b.py, the three hand angles, the rename and rewrite
  searches to convergence, make_c to its fixed point (done in the stage-1
  round, 2026-11-06 evening, 7ff6b74d; the line below), the exhaustive
  orders or masks search (STAGE2-REVAMP-2026-11-05.md, D round 3).
- The order tuple (0,1,2,3,4,6,17): 2,837 / 2,837 typed on round 2's text
  against 2,839 / 2,840 for (0,1,2,3,4,6), outside stage1/template.FRONTIER's
  list; taken up by round 3's order step on the final text (STAGE2-REVAMP-2026-11-05.md,
  D round 2).
- The joint a.py / b.py letter search (a.py's length-neutral renames
  searched jointly with b.py), never run until 2026-11-07
  (STAGE2-REVAMP-2026-11-05.md:248; changeset/RESULTS-2026-10-22.md:490):
  built and run on 2026-11-07 as stage1/joint.py (dc8de54e), typed 2,736 to
  2,725 upper and 2,738 to 2,727 lower, a proposal, not landed; it runs in
  the next end-to-end run (Stage 1 below).
- The scripts retired 2026-11-06 with dated notes (build.py,
  r2/xpage_e2e.py, r2/placement_stats.py, format-round/gen/gen_variant.py):
  kept as the record's; their removal goes with the tree cleanup, the
  owner's call. format-round/measure/e2e_fr.py,
  r2reader/changeset/run_search_nod.py and run_search_both.py left for the
  attic on 2026-11-09 (bootstrap/ARCHIVE-INDEX-2026-11-09.md).
- b.py's PGM reader cb becomes netpbm's reading within the sheets' "8-bit
  grey PGM (P5)" constraint (ruled 2026-11-04, card 5.11 of
  STAGE3-REVAMP-2026-11-03.md): P5 required, the maxval read and limited to
  255, comments and whitespace as libnetpbm's pm_getuint takes them, the
  raster taken from the byte after the maxval's delimiter and not from the
  file's end (today a comment before the dimensions is "cannot read", a
  trailing newline, 16-bit, P2, P6 and maxval 15 read silently wrong).
  Deferred by the owner ("b.py and the bullseye format come when we have
  settled"), and kept as it is by the frame of 2026-11-06, unchanged this
  round. Measured 2026-11-04 (card 5.11; build/stage3-revamp/shape/pgm/):
  the compliant 8-bit cb adds 165 typed glyphs (3,259 to 3,424), 186 if it
  also reads 16-bit; c.py calling it in place of its own parse saves 122 B
  (9,193 to 9,071) with pixels identical on 33 images and the e2e volume
  closing at the record's SHA-256. Ruled 2026-11-04: 165 glyphs
  "unacceptable", the reuse "nope"; c.py keeps its own parse. Measured
  2026-11-05 (STAGE2-REVAMP-2026-11-05.md): the comment tolerance alone
  37 glyphs (step 2's frame), 32 on the headerless text (V9); not taken.
- S2's deferred second walk and the finder's threshold are owed lines
  under ruling 52, and any b.py change moves the data sheet and re-opens
  the convergence (RECORD:1446-1447).
- A second format round with the reader port fixed (page-wide pitch
  consensus, a seed-quality rule for the pose, dd's dedupe fix; 114-155
  typed measured), and candidate V4, a cross of the two middle stripes:
  the owner's call (ruling 62) (RECORD:1615-1619, :1987-1991;
  `format-round/RESULTS-2026-10-22.md:647`).
- The walk's state as block corners (the owner's idea for the photos),
  per-block pose (fix #2 refused as specified, −60 to −90 glyphs if a
  carrier is found) and the ideation not built (timing-crossing seeds, a
  two-stage chain parked by ruling 33, syndrome decoding)
  (RECORD:1264-1268; `r2reader/ideation/IDEAS-2026-10-22.md` §3.3).
- Primer decoupling: none until the sizes are ideal (ruling 33)
  (RECORD:879).

### Stage 1, a.py and the data sheet (`bootstrap/stage1/`)

- The reader-code coupling (2026-11-08): a.py's 4-glyph reader code sits
  in the primer the reader is coded under, and the reader's search prices
  against the code as it stood, so a landing can come in a glyph off the
  search's count (the second landing of 2026-11-08 one glyph short), and
  two sites oscillated between the second and third landings; about one
  glyph of noise per landing, not addressed
  (STAGE1-REVAMP-2026-11-06.md, "The all-out run, 2026-11-08").
- converge.py's landing rule against stage1/test_joint.py (the round of
  2026-12-01, 47e8b04d): after its last round (lap) converge.py lands the
  lap with the lowest key, the typed total and then the smaller a.py,
  ties to the earliest (stage1/converge.py:92-98), while three tests of
  its landing check (stage1/test_joint.py) take a converged state to be
  one on which the joint renaming search moves nothing. Under the counting rule 2497 lap 1 reached
  2,684 typed on a state where the joint search still had one move (two names,
  f and g, exchanged, one exact bit, no typed character), and the gate refused
  it; lap 2 reached 2,684 on a state with none, lap 3 moved nothing, and
  converge landed nothing (exit 1; build/extreme/logs/2497-stage12.log).
  Lap 2's files were copied into the tree and the gate's steps run by
  hand. The same conflict stopped the clone run under the November
  study's rule 5557. Not resolved in the tools.
- After the exploration of 2026-12-01 (bootstrap/build/extreme/logs/
  explore.log; the bounds in bootstrap/build/extreme/measurements/
  explore-design/stage12-bounds.txt and stage3-bounds.txt): stages 1 and 2 stay at 2,684 typed; one glyph
  fewer needs the data sheet's number at 9,080 bits or fewer, and it is
  9,083. Not tried, each able to give that one character at most: the
  listing's letter search with its cap of 400 priced pairs a round lifted
  (stage1/search.py, PAIRCAP; reached in every pair round of every run); a walk over
  the states of equal typed total, each priced exactly (every search of
  today takes a step only when it gains); new spellings of a.py beyond the
  template's list (the owner's text). Stage 3: one block fewer needs 156
  bits under the kept text's 43,708; the second best of the nine ends of
  c.py's search is 30 bits behind the kept one. Open.
- Prints made under the counting rule 1142 cannot be read by the a.py of
  2026-12-01: every stream d() codes changed with the rule, the data
  sheet, the bullseye pages and stage 4's d.py block (47e8b04d). The
  prints on paper under 1142 include the vector print of 2026-11-08
  (Stage 5 above) and the stages 1 to 4 pages of the set of 2026-11-09,
  printed by the owner (bootstrap/bootstrap-open-items.md, 0.5); the
  stage 1 to 3 headers carry a date and no rule or release id
  (bootstrap/bootstrap-open-items.md, 2.5). Not addressed.
- LANDED 2026-11-06 evening: the stage-1 round on the discovery below
  (commits 6031ed5e to 7ff6b74d): a.py 21 lines, 743 characters, typed
  2,736 / 2,738 (from 2,794), 219 blocks, the print built into
  bootstrap/build/sheets-stage1-round/, not printed; the threads below are
  record of the discovery (STAGE1-REVAMP-2026-11-06.md, the round's
  section; stage1/README.md).
- The Crinkler masks and weights in cm2 (item 12 of ruling 43): measured
  2026-11-06 on the pre-fold b.py text, the best six masks 3,066 / 3,067
  typed against 3,084 / 3,083 (-18 / -16; a.py +9 characters,
  priorart/crinkler/fam.py), fitted to one text and re-searched (20 s) per
  reader change; a change to a.py, so deferred to the a.py round as its
  first item (RECORD:1097, :2174-2176; STAGE2-REVAMP-2026-11-05.md, D round 1).
  The alternative measured 2026-11-06: Astra's bit-level history, the same
  predictions with the masks line gone, -27 typed on the 2,794 text in its
  nested form (-25 flat), no search and no change to c.py or stage 4; the
  two exclude each other (both earn their saving on the same line; masks
  on top of Astra's form cost about +11). The choice is the owner's
  (STAGE1-REVAMP-2026-11-06.md, the decoder). Astra's counter update (-3,
  a model change) ruled out 2026-11-06. Since 2026-12-01 the counter
  update is the counting rule 2497, which won against 1142 and the
  November study's 5557 at 2,684 typed against 2,691 and 2,686 (the
  owner, 2026-11-30, on the rules that compete: "all three. probably no
  others, if the search (in the branch?) drove through them all."; asked
  whether a winning new rule lands: "yes"; 47e8b04d); the masks and Astra
  figures above are measured under 1142.
- The stage-1 round's working document: STAGE1-REVAMP-2026-11-06.md (the
  discovery of 2026-11-06: the levers measured on the 2,794 text, the two
  competing decoder changes, the sheets, the order of work). The chain's
  history by design space: GENESIS.md.
- Ruled 2026-11-06: the data sheet's line stays 60 glyphs plus 4 check
  glyphs ("this is a typing ergonomy/error check thing for humans. we
  might even make the lines a bit shorter, but not for now.").
- d() first in a.py and the slice from the start, `c[:414]`: measured -2
  typed (2,792); b.py loses the alphabet line and f, 131 B it never loads
  (only d is free in the reader); S2 shrinks; the R2 pages re-encode. The
  owner's idea of 2026-11-06, ruled the same evening: "take."
- a.py's letters and spellings (frozen_lower.json, frozen_upper.json) date
  from 2026-10-23 and were never re-searched against the zero-state d() or
  today's b.py; the joint search of a.py's length-neutral renames with
  b.py's coding was never run, nor the name search's pairs and restarts
  (`stage1/RESULTS.md:172-173, :277-279`): all owed in the stage-1 round,
  after the d() edit.
- Sheet 1's listing: its position is fixed (every line padded to 72
  columns, drawn at 10 mm, the type sized to fill 10-200 mm), with 6
  columns of air after line 13 (4 of padding, 2 fixed spaces); the owner
  wants the block moved right so that line 13 almost touches the codes
  (about 12 mm with one column of air, 7 mm keeping the two spaces), as
  the left margin of sheets 2-3 has; pages/compose_leaves.py WIDTH and
  pages/render_pdf.py text_page, shared with the print of record's leaf
  builder, so a parameter. The instructions of sheets 1 and 2 are to be
  reworked by the owner, every change called out; paragraph 3 of the
  text was changed twice on 2026-11-06, the afternoon's words his ruling
  (c26300b6), and its first sentence is now his "Provide grey images
  (carefully aligned photo or scan) ..." (applied in print_sheets.py, no
  pages emitted); no typing hazards go on paper ("checksums will take
  care") (STAGE1-REVAMP-2026-11-06.md, the sheets).
- The sources of truth per program (template.py, reader_lite_v1.py,
  c_readable.py; ruling 58's note) await the owner's confirmation
  (RECORD:1765).
- "Page 4: the owner's pending change to the loader listing": absorbed by
  ruling 43's a.py or not, ask (RECORD:2182).
- The printed QR codes were read on paper on 10-26 (sheet 2's data taken
  from its QR, sheet 1's as a cross-check); the reading device is not stated
  (`stage1/qr/README.md`; today's record PAPER-2026-10-26.md).
- A second typist who did not design the chain (PAPER-2026-10-20.md;
  today's record PAPER-2026-10-26.md). The timed typing session, open
  until 2026-11-07 (10-20 about 40 min; 10-26 not recorded), is CLOSED by
  typed-11-06: a.py in 15 minutes, the data sheet's first 8 lines in 10 to
  15 minutes, 00:04 to 00:49 overall (docs/EXPERIMENT-LOG.md;
  experiments/047's appendix).

### Stage 0, the Plate (`bootstrap/plate/`, the 10-18 draft)

- Cut to one leaf, deferred by ruling 38 until stages 1-3 are fixed, it
  owes the release volume's hash (ruling 39), the progress line, letter
  reuse and the module/inner bindings of y, s, r, b, z, "600 dpi or more
  for the archive pages" (2026-10-26), the spec gaps (`>>` and `&` on
  negatives, setdefault, precedence), a primed known-answer vector of at
  least 1 KB, the leaf naming and binding, the hash-chain line and a front
  page naming the pages and their order (31e), one sentence on sheets of
  another print (ruled 2026-11-03 as "a c.py which fails to compile means
  b.py and the sheets are from different prints"; under R2-FORMAT v2,
  2026-11-06, a mixed set stalls b.py and a full foreign set decodes under
  the wrong primer, so: feed one print, label the sheets; bootstrap/README.md's
  owed paragraph has the wording), while sheets 1-2 already
  print the floor, the grid one-liner and the progress line (rulings
  62-66) (RECORD:956; `stage1/RESULTS.md:305-307`).
- Micr'Olonys' full text, the nearest prior art (RECORD:806).

### Process and evidence

- bootstrap/PIPELINE-REVIEW-2026-11-08.md (the build-pipeline review of
  2026-11-08: 22 tools, 14 hand steps, 25 cards with gates): cards 1 to 8
  (its section 8), 11, 12, 14, 23 and 24 (section 9) and 10, 13, 15, 16,
  18 to 20 (section 10) and 9, 17, 21, 22 (section 11, the on-demand
  tools, built and dry-tested, never run) landed 2026-11-08 evening to
  2026-11-09, each phase gated (T, E, P; the stages 1 to 4 print files
  byte-identical to sheets-run4); the owner's rulings are in section 7;
  the attic (card 25) cleared 2026-11-09 on his word (eight tracked files
  and build/stage5/print, bootstrap/ARCHIVE-INDEX-2026-11-09.md); the first real runs of
  stage5/simulate.py, stage1/converge.py and `e2e_d.py all` under the
  order objective were the cold round of 2026-11-09/10 (bootstrap/COOKBOOK.md).
- The cold round on main of 2026-11-09/10 (bootstrap/COOKBOOK.md): every
  stage regenerated from the tree and the release clone; stages 1, 2 and 5
  byte-identical to the record, stage 3 three bits smaller (c.py
  d0a6f4af83a28762, 15,249 B, the R2 payload still 5,467 B and 211 blocks),
  stage 4 at the 8-order tuple of the cold scan (equal size, other bytes
  and pages); the print set build/print/current, dated 2026-11-09, its
  three stage-5 rows VERIFIED in simulation. Not printed. The bootstrap-next
  worktree's build (35 GB: sheets-run4 to run10, the 2026-11-08 records) is
  superseded by it and can be dropped with the worktree on the owner's word.
- The round of 2026-12-01 (bootstrap/COOKBOOK.md; commits 37ed6645,
  47e8b04d, 7be2248d, 0e167372, e723c6ef): the extreme run on stages 1 to 3 in
  throwaway clones under bootstrap/build/extreme, the counting rule 2497
  landed (typed 2,684 / 2,686, a.py 6372c495, b.py 950eaf99), c.py
  8a35bc6a from the full search (15,262 B, the R2 payload 5,464 B and 211
  blocks; nine starts, two at a time with four workers each, 20,051 s);
  then stages 4 and 5, the run of 2026-12-01: the stage-4 payload
  201,321 B on 2 pages, the stage-5 payload 11,371,008 B, restored to
  2,879 files with 0 differences; the print set
  build/print/2026-12-01-0e167372, its three stage-5 rows of that day
  VERIFIED in simulation (bootstrap/build/stage5/simulate/). Not
  printed. Since 2026-12-02 the release is read from git when a tool
  runs, and two of stage 5's three rows are on rungs the owner set that
  day (e723c6ef; Stage 5 above).
- The searches of stages 1 to 3 (the listing and reader searches of
  stages 1 and 2, c.py's search) have not been run again since the round
  of 2026-12-01; the chain is built from the states that round reached
  (the owner, 2026-12-02: "we can then later do an optimize run
  in the branch, and see if / what we left anything on the plate that is
  worth taking. probably, hopefully not."); open.
- The OCR-B typeface is not prechecked (found 2026-11-10 while checking the cookbook):
  pages/render_pdf.py reads it from $OCRB_FONT or an absolute path of this
  machine and falls back to Menlo with a warning only, so a cold checkout
  without scratch/fonts/ prints the leaves in the wrong typeface; rebuild_v2's
  check_fonts covers the two macOS typefaces by sha, not this one. Owed: the
  OCR-B typeface by sha in the prechecks, the path relative to the checkout.
- The stage-5 jobs with the stage-4 header rule (card 10) are
  build/sheets-run9/stage5/ (2026-11-09; data fields identical to the jobs
  verified on 2026-11-08, header_diff PASS on all three rows); their
  simulated round trips have not run (on demand, the owner's ruling) and
  are the chain's rule before any print of them: since 2026-11-09
  `bootstrap/stage5/simulate.py JOBDIR` per job, or `rebuild_v2.py
  --stage5 PAYLOAD --simulate` for all three (card 9). Superseded: the
  sets of 2026-11-09 and 2026-12-01 carry their own stage-5 rows, VERIFIED
  in simulation (above; Stage 5).
- The stage-5 print files' size (bootstrap/stage5/PRINT-SIZE-2026-11-08.md,
  2026-11-08 evening): four options measured with identical dots under
  ghostscript, none applied; the owner's call. The one-flag option
  (sheets_e.py's pdfwrite masks under Flate: cmy 63.6 to 34.4 MB, k 49.6 to
  26.9 MB) changes no PostScript; one sample per cell and the M281 RGB
  composite need a test print first.
- Left as found by 0058b0f4 (2026-11-08): an unused import in
  `stage5/sheets_e.py`, two unused names in `stage1/make_sheets_v2.py`'s build(); the
  text sheets rendered in mode '1' instead of thresholded (thinner
  strokes) would need render_pdf.py.
- Promote v3 (print-2026-10-23.pdf 4989446c…, closed on paper 2026-10-26)
  to the print of record, and say what becomes of loader/ (the 10-20
  print) and build.py: the owner's ruling, ruling 67's "Owed to paper"
  being done (RECORD:2106; today's record PAPER-2026-10-26.md).
- An experiments/048 writeup of the 10-26 close, or the bootstrap note
  alone (written): the owner's call (today's record PAPER-2026-10-26.md). [2026-10-30: 048 is now the fine-k-cuts record, experiments/048-fine-k-cuts-p300.md; the next free number is 049.]
- The tree cleanup table of 2026-10-23 awaits the owner's word
  (RECORD:1833-1834).
- Before any wipe of bootstrap/build/: build/w4 (the acceptance sets'
  frozen frames) and build/changeset (renders, names maps) are not cleanly
  regenerable, so commit compact fixtures or ledger them, the owner's call
  (`ARCHIVE-INDEX-2026-10-23.md:268-286`).
- The CONVERGENCE-2026-10-23b §7 items not run: the slow lanes,
  sizes_c.py, the lowercase sheets rendered, build.py (retired 2026-11-06), and the text-page
  and wrong-dpi rows on the final c.py
  (`CONVERGENCE-2026-10-23b.md:189-195`) (moot since 2026-11-04: c.py takes
  no dpi).
- Reproducibility is host-bound: the font files (Menlo, Andale Mono) are
  not in the tree, only their sha256 in build/sheets/MANIFEST.txt
  (47dfbab5) (RECORD:2226-2227).
- ARCHIVE-INDEX's items left at the judge's defaults: the shelf layout (11
  git mv), one driver for every family, strong / strong2 / Crinkler / ZPAQ
  never sized on T1_8k / T2_16k / T3_32k, and folding the wrapper chains
  (`ARCHIVE-INDEX-2026-10-23.md:239`).

### Closed (gathered 2026-11-09)

The CLOSED entries of the subsections above, moved here on 2026-11-09
word for word and in their original order, under the subsection each
stood in. A "below" or "above" in them, or in an open entry that points
at one of them, names its place before the move.

#### Stage 5, the release tag on paper (`bootstrap/stage5/`, branch stage5-experiment, 2026-11-06)

- CLOSED 2026-11-08 evening: the K row c2-k-r0850@52x36 (18 pages,
  build/sheets-run4/stage5/k-r0850-q07/) passed its simulated round trip
  through holo3: VERIFIED, 9,703,936 B byte for byte, K 22,973 of 22,921,
  cpu 4,753.9 s (`bootstrap/stage5/README.md`, State 2026-11-08).

#### Stage 4, the release (what c.py restores)

- (2026-11-03) Closed: `stage4/pack_d.py`'s chain_dec() and `stage4/unit_d.py`
  follow the zero-state Dec of `stage1/template.py` (18251640).

#### Stage 3, c.py (`bootstrap/stage3/`)

- CLOSED 2026-11-07 morning: make_c's fixed point coded worse than the
  text it replaced (under the stage-1 round's b.py the inherited c.py
  7173700249, 15,262 B, 5,601 B, 217 blocks; make_c's output 6a39202000,
  14,930 B, 5,656 B, 219 blocks). The owner's order of 2026-11-06
  evening, c.py to its smallest coded size with past configurations
  remembered: make_c now starts fresh, from the tree's c.py and from every
  text in stage3/seeds/, sweeps each to convergence with swap moves, and
  writes the smallest (07615123). The run of 25,903 s kept ba241062's
  descent: c.py 15,279 B (3a89c711), 5,470 / 5,472 B, 211 / 212 blocks;
  the inherited text's descent ended at 5,471.1 B ideal (c442f916;
  stage3/README.md, State 2026-11-07 morning).
- CLOSED 2026-11-07 evening: stage3/unit_c.py's prefix check expected a
  function b in b.py's slice, gone since 2026-11-05; it now checks c.py's
  own crc32() (c_readable.py) against zlib and refuses a function b in the
  slice; unit_c.py ALL OK on the new make_c.json.
- CLOSED 2026-11-05: the CRC-32 into c.py, the owner's order "bring a
  copy into c.py, so c.py depends on d() alone"
  (stage3/LANDING-2026-11-04.md, its last section): crc32() in
  c_readable.py, b.py's b() copied, make_c's INHERITED d alone. c.py 15,253 B (fe019f32), through cm2 5,583
  / 5,582 B (+35 / +34), 5,025 / 5,026 B spare, 215 chunks; the chain
  build of record, print_sheets.py's chunk pin (214) and the print are
  stale against it until the stage-2 round converges.
- CLOSED 2026-11-05: round 2 on c.py, the owner's order "remove the
  'big', check if there is anything else worthwhile left for
  minification. make sure variable name space is tight. regenerate the
  orders" (stage3/LANDING-2026-11-04.md, last section): the 11 'big'
  arguments gone, the appends as += [v], raise Exception, every def
  positional-only, make_c's M4 renaming the module scope (two-letter
  module names 19 -> 6, every pool letter in use). c.py 15,147 B
  (2730f982), through cm2 5,548 / 5,548 B (-137), 5,060 / 5,060 B spare,
  214 chunks; converged in one round, every gate green, the print rebuilt
  (2f6cd5ce…).
- CLOSED 2026-11-05: the shape pass on c.py, card 5.11 of
  STAGE3-REVAMP-2026-11-03.md, landed, generated, minimized and converged
  (stage3/LANDING-2026-11-04.md): the rulings of 2026-11-04 (the LDPC
  replay, the complex lattice, the row constants, AES keys and BCH
  generator as literals with the generator's asserts, the second-volume
  machinery, the dropped count, MAX_PAGES and the name guard gone, the
  messages compact, the walk by pixel distance, the LFSR without its
  memo), the local lattice with its lazy retry (form L3 of five, on the
  owner's question of 2026-11-05), a dot every 20 tiles decoded, the hand
  pass and the small respellings. c.py 15,462 B, through cm2 5,685 /
  5,685 B, 4,923 / 4,923 B spare on the two R2 pages (from 9,197 / 9,193
  and 1,411 / 1,415); the chain converged in one make_c run, every gate
  green but the print PDF.
- CLOSED 2026-11-05: the order search, re-run in round 2 on c.py
  2730f982 (pool 0..24): (0, 1, 2, 3, 4, 6, 13, 21) codes it to 5,545 B,
  3 B under the chain's (0,1,2,3,4,6) at 5,548 (the landing's c.py:
  (…,17,23) at 5,683, 2 B under). Built as chains, the search's best
  three type 3,265 / 3,266 against 3,258 / 3,259, and their upper
  known-answer proof finds no line-count fixed point; (…,8) types 3,263
  with the same proof failure. By the chain's rule the tuple stays;
  template.FRONTIER unchanged. The proof failure is recorded, not
  investigated.
- CLOSED 2026-11-05: M2's second sweep, SWEEPS = 2 in make_c.py, 5,982 B
  against 6,035 at one sweep (−53 B), a third not tried; the readers'
  rewrite kinds on the monolith are superseded by the hand pass and the
  small respellings (50 edits, −297 B).
- CLOSED 2026-11-05: stage3/lab/ev.py's default orders are the chain's
  (0,1,2,3,4,6); sizes_c.py's three missing inputs dropped with their
  rows, and sizes_c.py run on the final forms (c.py 5,685 B under all
  three primers).
- CLOSED 2026-11-05: the chain's lower end to end, red since the
  estimate's c.py of 2026-11-04 on its CRLF negative (the zero-state
  decoder under a CRLF-saved lower b.py never reached zero): the negative
  left stage1/e2e.py's gate by the ruling of 2026-11-04 ("not our problem
  to solve"), and the chain's end to end passes in both cases.
- CLOSED 2026-11-05: the open points after card 5.8's second build. The
  owner's answers of 2026-11-04 (card 5.11: the walk by pixel distance,
  the map's 'o' as built, the wrong estimate's 285 s accepted, the
  decoding's silence closed by the "decoding" line and since 2026-11-05 a
  dot every 20 tiles, the wider angle search and the floor of one not
  built) and the local lattice landed with its lazy retry; phone frames
  closed the volume on 2026-11-05 (four of the owner's eight pictures).
- CLOSED 2026-11-05: the print of record's files regenerated at the
  convergence (the R2 pages and the stage-1 sheets of the fixed point,
  the finder's text no longer saying "writes payload.bin"), all but the
  for-print PDF (NEXT).
- CLOSED 2026-11-04: the free-form resolution, card 5.8 of
  STAGE3-REVAMP-2026-11-03.md: c.py asks for the file alone and finds the
  pitch by the ladder of trial pitches, walked outward from the edge
  estimate (card 5.8, "Built 2026-11-04" and "Built 2026-11-04, the
  estimate in front, the tile map and the progress lines").
- CLOSED 2026-11-04 (answered from the record): the repair's owed lines of
  2026-10-22 are superseded by the rebuilt front end (card 5.8: the
  ladder, the edge estimate, the Cramer lattice fit): the local-scale cure
  and the 200 s fallback have no counterpart, the arbiter takes the first
  lattice that places a tile as built, and a page with no code on it
  costs about 400 s before its refusal, accepted under ruling 63's "assume
  good labelling of sheets". The c4 variant went with the row literals
  (card 5.11); tilt was measured to 10° in the estimate build; every e2e
  run feeds its pages shuffled; phone frames are outside the sheets' spec
  (a whole page on a flatbed). The `_os` variant went with the archive
  layer.
- CLOSED 2026-11-04 (answered from the record): the review's minors.
  Refusal messages that name verified scans go with the second-volume
  machinery (card 5.11); a truncated raster raises IndexError in c.py's
  parse and main reports it, not silent (shape/pgm cases of 2026-11-04);
  the first tile's 23 clean bits are refused as a concern: the close's
  SHA-256 is the authority on the volume. payload.bin, check_tar and the
  archive encoder went with the archive layer, 2026-11-03 (cards 5.2,
  5.4).
- CLOSED 2026-11-03: make_c's (d') for b4f7de22 / c0ffe2a5 (inferred, not
  run; longer cycles not detected, `CONVERGENCE-2026-10-23b.md:78-82`):
  b.py no longer bakes c.py's length or CRC, so the primer does not depend
  on c.py and at the convergence make_c gave c.py back byte for byte, no
  partner run (card 5.9).

#### Stage 2, b.py and the R2 page (`bootstrap/r2reader/`, R2-FORMAT.md)

- CLOSED 2026-11-06: the CRC-32 in b.py. b.py has none (R2-FORMAT v2: no
  header, the block check is the prime's, the payload is accepted by the
  128-bit guard); c.py carries its own CRC-32 since 2026-11-05 and takes d
  alone from b.py's slice.
- CLOSED 2026-11-06 (step D, round 1): r2/verify_grid.py's docstring said
  its subsets use the count rule's N while the code uses the exact count,
  and the sidecar's exact blocks_needed was never checked against it (the
  A review); the docstring says the exact count and the check compares
  the sidecar with it (a wrong sidecar fails).
- CLOSED 2026-11-06 (step D, round 1): reader_template.check_splits did
  not refuse a generator function or a returned generator expression, and
  lane S of test_reader_identity.py did not tie the chain build's S2 to
  the current reader (the B review); check_splits refuses both (lane D
  shows it), lane S fails a stale build.
- CLOSED 2026-11-06 evening: make_c's fixed-point run, deferred to the
  stage-1 round, ran under that round's b.py (7ff6b74d: c.py 14,930 B,
  6a392020…, the second run byte-identical), followed by the seeded search
  (07615123, c442f916). Until then: make_c's fixed-point run under round
  3's b.py deferred, make_c run once (round 2's c.py a32c0585, 15,260 B,
  5,593 B coded, 216 blocks, before it) (STAGE2-REVAMP-2026-11-05.md, D
  rounds 2 and 3).
- CLOSED 2026-11-06: the reader search's declined winners (ruling 62 point 3;
  CONVERGENCE-2026-10-23b r1 (2)) were folded in step D of the stage-2
  round (RECORD:1967-1968; `CONVERGENCE-2026-10-23b.md:35`); the new
  declined winners of that round are listed in r2/LANDING-2026-11-06.md.
- CLOSED 2026-11-06 by R2-FORMAT v2: the half-page trade-off of ruling 19
  (the 46 mm straight strip, under which a torn page lost 9-10 chunks
  whole, RECORD:2204-2206): any N blocks close, each top or bottom half of
  a page closes alone, a left or right half when N is at most 292.
- CLOSED 2026-11-06: the xpage_e2e 57-capture set (RECORD:832-833,
  :1168-1169): r2/xpage_e2e.py retired with v1 (no copies to place across
  pages); the v2 reader is measured on landA's renders and the chain's e2e.

#### Stage 1, a.py and the data sheet (`bootstrap/stage1/`)

- CLOSED 2026-11-08, the all-out run (STAGE1-REVAMP-2026-11-06.md, "The
  all-out run, 2026-11-08"; d9144b4f to aae8c3ad): four cycles of the
  reader's search, a.py's search and the joint stage until none moved,
  then make_c's seeded search, the e2e and the print: typed 2,692 / 2,693
  (from 2,733 / 2,740), 31 data lines, 1,825 / 1,826 glyphs, c.py
  15,257 B (721b184e), 5,467 / 5,466 B, 211 / 211 blocks; the print in
  bootstrap/build/sheets-run2/, rebuilt the same day into
  bootstrap/build/sheets-run4/ (print-2026-11-08.pdf bfc0924d88140ca4…,
  the vector print 524727ac… beside it), not printed. The measured expectation of
  1,840 glyphs on 31 lines was beaten by 15. The line as it stood:
- (was NEXT, on the owner's go) the next end-to-end run on the generators
  prepared 2026-11-07 (dc8de54e, 036cc48e; STAGE1-REVAMP-2026-11-06.md,
  "The generators prepared for the next run"): b.py's search with the
  swaps and the order families, a.py's search, the joint stage
  (stage1/joint.py), make_c under the new b.py, the e2e, the print. The
  tree's reader already carries the tail's z (typed 2,733 / 2,740, 212
  blocks under the c.py tuned to the old primer). Expected from the
  measurements: the data sheet at about 1,840 glyphs on 31 lines (full
  stack 9,192 exact bits on the reader of record), before the searches
  re-balance.
  The committed a_readable_upper.py follows the tree's build (8ZTA), one
  step ahead of the print (RTTS).
- CLOSED 2026-11-06 (marked 2026-11-09): the whole-file check code is
  built, in the stage-1 round's first commit (6031ed5e). It is the
  self-dump's last entry, `for Td in Prog.splitlines()+[Prog]` in
  stage1/template.py's TEMPLATE, the join measured that night in place of
  the separate print (STAGE1-REVAMP-2026-11-06.md, the line joins). The
  sheet sets it under the last listing line, unnumbered, half a line
  lower, in the code column (stage1/leaves.py, pages/compose_leaves.py;
  print_sheets.py sets the listing right to that column). The line as it stood:
  The whole-file check code for a.py: wanted since 2026-11-06 (the owner:
  "yes, we want the whole-file checksum, printed right under the last
  line, left-aligned"; set aside on 10-26 with "not doing that right
  now", ruling 68, RECORD:2271). Measured 2026-11-06 on the 2,794 text
  (STAGE1-REVAMP-2026-11-06.md): `print(f(0,c))` on its own line after the
  self-dump +13 typed (2,807), the cheapest; chaining each line's code on
  the text so far +20, on the previous state through a global +17, on the
  codes so far (his sketch) +26. Ruled 2026-11-06 evening, "yes.": the
  plain print; to build in the stage-1 round, the sheet printing the code
  under the last line, left-aligned.

#### Process and evidence

- CLOSED 2026-11-07: the merge to main. main merged bootstrap-next
  (c3cf0669) and stage5-experiment (21d71f79), and bootstrap-next was
  rebased onto main 21d71f79 (e74dfcdc). Until then: main had moved after
  the merge (370a1d68, CLAUDE.md +2 lines) and the local ref showed "ahead
  118" with no divergence (RECORD:2218-2219). Any push stays the owner's
  go.

## Elsewhere, open lists kept in place

- Scheduling line: `src/holo/receiver/docs/SCHED-OPEN-2026-10-03.md`.
- Page field: `docs/PAGE-FIELD-DESIGN.md` §7.1.
- Diag viewer: `src/holo/receiver/docs/DIAG-DESIGN.md` §8.
- CMY family rulings owed: `git show dbafcaad^:CLAUDE.md`, CMY FAMILY bullet.
- Rung ladder rulings: `docs/RUNG-LADDER-STUDY-2026-09-30.md` §8–§9.
- Evidence re-release after paper-store-rel, the adjustments owed: `docs/evidence-archive/NEXT-RUN.md`, section of 2026-10-27.
- CLAUDE.md has no pointer to measure/ (instrument code, neither tests/ nor
  scratch/: the owner's ruling of 2026-08-21, commit fd1eab16); the pre-reset
  copy docs/CLAUDE-2026-10-25.md only cited measure/ paths inside its
  records (CLAUDE.md).
- Colour lane head, the first fire's catch: CLOSED 2026-11-22 on main (the growth rule, 24403d17; the certified-label fix, 8efe4c74; `src/holo/receiver/docs/COLOUR-HEAD-2026-11-21.md`; the finding `measure/e049_colour_head/README.md`).
