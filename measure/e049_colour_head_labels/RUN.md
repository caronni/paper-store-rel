# e049_colour_head_labels: how it was run (2026-11-22)

The owner's go, 2026-11-22: "ok, run the investigation": why certified cells as labels make the colour head read the
uncertified remainder worse (measure/e049_colour_head_window §4, §4b). The receiver's colour read as a library (no
receiver decode, no run) on run A's record of page 7 (`scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/`
under the placement-sawtooth-ea6003 worktree, read only), lane 1 (4 px a cell), its 354 windows, placements as stored,
through run A's own tree 1ad387ee. Scored against page006_gt.npy. Tables in `tables.md`.

## Files

- `hook.py`: THE LABEL HOOK. Replaces the two names `color_region` imports by name from `color_sites`,
  `certified_projection` and `suppressed_tile_codes`, with dispatchers: no label set = the receiver's own functions;
  a label set of tiles = those tiles fully certified with the truth's bits (known on their word, dust and payload cells,
  the payload optionally thinned to one cell in `stride`), every other tile None, the set suppressed from emission;
  with `passthrough`, the other tiles get the receiver's own projection from the certificates handed in. `check()`
  compares the hooked projection with the real one tile by tile.
- `check_hook.py`: `hook.check` on run A's certificates before 453, 600, 798, 1000 placements and all; no fit.
- `run_labels.py`: the driver. Reuses measure/e049_colour_head_window/run.py (`init_worker`, `certs_before`,
  `decode_block`) and read_lane.py (`evidence`, `head_stats`, `decode_tiles`, the `LAST` observer) by import, unchanged;
  adds the hook (installed in each worker's initializer, the label set set at each job's start from its spec), the
  observer on `fit_detector` (as run_fields.py), the plane fields (as run_fields.py), a per-(window, tile) score with
  |LLR| bins (`agg_row`), the per-kind feature statistics (`kind_stats`), and a dependency scheduler over one spawn
  pool of 6 (the pilots-only fits first, the full-page decodes as soon as their evidence rows are written, the S4 refits
  as soon as both decodes of a read are in).
- `tables_labels.py`: `tables.md` from the job pickles and the record pickles of measure/e049_colour_head_window
  (M3: `window/lane.pkl`, `window/m3.pkl`; M4: `window2/m4.pkl`), which are read, not re-run.

## Commands

With `T=scratch/e049-placement/trees/src-1ad387ee`,
`M=measure/e049_colour_head_labels`,
`SC=<tmp>
`PY=env/bin/python`:

```
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M /usr/bin/time $PY -P $M/check_hook.py | tee $SC/check_hook.log
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M /usr/bin/time -l $PY -P $M/run_labels.py run 6 > $SC/stage.out 2>&1
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache $PY -P $M/tables_labels.py
```

run_labels.py puts measure/e049_colour_head_window on `sys.path` itself (to import run.py and read_lane.py). Nothing was
written under the placement-sawtooth-ea6003 worktree; the data (job pickles, the evidence rows of the two pilots-only
heads, the float16 per-cell LLRs) are in `$SC`, not in the repository.

## The jobs

29 fit and decode jobs. The S1 variants, each at the pose and through run A's final plane fields (`fields_A.pkl`,
ordinal 5298): `a_*` pilots only (re-run: S4 needs their evidence rows, S2 / S3 their per-cell scores); `b_*` the hook
with the 121 tiles run A had fully certified before 798 placements (b'); `bx_pose` the same plus the real certificates
passed through for every other tile (the check); `c{1,2,3}_*` 121 tiles drawn uniformly from the 1,872
(`np.random.default_rng(seed).choice(1872, 121, replace=False)`, seeds 1, 2, 3); `d{1,2,3}_*` 121 drawn the same way
from the 1,302 tiles not among the 570; `e_*` the 121 tiles with their payload thinned to one cell in
480,779 / 221,355 = 2.172 (`hook.payload_keep`: payload cell i of `payload_flat` kept where floor(i / 2.172) steps,
3976 -> 1831 a tile), so the certified labels number about the pilots' 221,355; `f{600,1000}_*` the real certificates
minted before 600 and 1000 placements (453, 798 and all are M3 / M4, read from the record). S4: `dec_a_{pose,field}_{0,17,35}`
the receiver's tile cut and scan attempt (`read_lane.decode_tiles`, `tiles.STAGE_SCAN`) on every tile of tile rows
0-16, 17-34, 35-51, every stream, called per tile row on the evidence rows of the windows reaching that row; `h_pose`
and `g_field` the hook with each decode's fully certified tiles.

## The hook's check against the real certificates

1. Projection (`check_hook.py`): on every tile run A's certificates fully certify before 453 / 600 / 798 / 1000 / all
   (7 / 51 / 121 / 522 / 570 tiles), the hooked projection's known mask and known bits equal the receiver's own
   (0 cells differ of 86,016 / 626,688 / 1,486,848 / 6,414,336 / 7,004,160 cell-planes), and the suppressed codes are
   equal.
2. Fit, pure hook (`b_pose`, the 121 tiles at the pose): the per-state fit-side label counts equal M3 (iii)'s
   (78938 / 33398 / 33349 / 78834 / 33314 / 33189 / 33180 / 33733), the certified known cells 480,779, the held-out legs
   0.6999 / 0.9848 / 1.0578, the common cells 8,066,695; the common-cell error is 0.1215 / 0.1253 / 0.1597 against
   M3 (iii)'s 0.1208 / 0.1248 / 0.1531. The difference is the partly certified tiles: the real 1,591 certificates
   include tiles with one or two streams certified, which label no cell (a label needs all three planes) but whose
   known planes enter `color_region_ctx.region_context_bins` per plane (`known_component_mask`).
3. Fit with pass-through (`bx_pose`: the 121 tiles from the truth, every other tile from the real certificates): every
   window's error counts on the common cells and every block tile-stream outcome equal M3 (iii)'s, and the common-cell
   error is 0.1208 / 0.1248 / 0.1531. So the hook reproduces the real labels to the cell.
4. `a_pose` and `a_field` reproduce M3 (i) and M4 (i) per window and on the block exactly.
5. In every fit, every known label (word, dust, certified) equals the truth's state (`kind_stats`).

The oracle variants (c), (d), (e) are compared with (b'), the pure hook, which has the same kind of labels as they do
(fully certified tiles only, no partial planes).

## Cost

No receiver decode was running on the machine (`ps aux | grep holo.receiver`: none), so 6 worker processes. CPU is the
workers' `time.process_time` summed over jobs (worker start-up excluded); the `/usr/bin/time` user + sys of the stage,
which includes start-up and the scheduler, beside it. Per-job cost is the last table of `tables.md`.

| stage | jobs | processes | wall s | job cpu s | user + sys s (/usr/bin/time) |
|---|---|---|---|---|---|
| check_hook (no fit) | 1 | 1 | 3.9 | | 3.6 + 0.2 |
| run_labels: S1 / S2 / S3 fits (23; region_job 1,533.9 s of it, the block decodes 532.3 s) | 23 | 6 | | 2,153.1 | |
| run_labels: S4 full-page decodes (6 bands, 5,610 tile-streams a read) | 6 | | | 484.9 | |
| run_labels: S4 refits (g, h) | 2 | | | 130.8 | |
| run_labels, all | 31 | 6 | 577.5 (scheduler; 579.8 real) | 2,768.8 | 2,744.4 + 42.8 |
| tables_labels | | 1 | 3.5 | | 3.3 + 0.2 |

The largest process peaked at 4.54 GB resident (`/usr/bin/time -l`). Wall, first stage start to the tables: 10:57:15 to
11:11; the run itself 11:00:54 to 11:10:34. The 40-minute cap was not reached and nothing was cut. Scratch: 885 MB
(the evidence rows of `a_pose` and `a_field` for the decodes, 327 MB each; the float16 per-cell LLRs of `a_field`,
`b_field`, `c1_field`, 76 to 81 MB each; 31 job pickles, up to 1.6 MB each).

## Beyond the brief, and what it does not test

Added, each cheap and read off the same fits: `bx_pose` (the pass-through check, one fit); the remainder's feature
moments by true state (S2.1 to S2.3, so each label kind is compared with the cells the head must read); the context
matrix's recorded verdict per fit (S2.6, from `head_stats`). The decode bands' outcomes are counted per tile; the 2 of
1,872 tiles lane 1 does not cover are never attempted (5,610 tile-streams, not 5,616).

The context bins' train / read asymmetry, first inferred as a cause, is tested by the controls K below.

## K: the three controls (2026-11-22, the coordinator's order)

"Run the control you named, plus two that split the pieces": the lane head on all 354 lane-1 windows with run A's
field (K1 also at the pose), labels = pilots only, (b') the hook's 121 real tiles, (c) draw 1; each scored on the
common cells (for (c) outside its tiles) against the matching pilots-only control. No block decode. Switches in
`run_labels.py` (`specs_k`, `KSTATE`, the two wrappers installed in `init_labels_worker`), set per job from its spec:

- K1, context off: `StackConfig(context=ContextConfig(variant=CONTEXT_VARIANT_OFF))`; control `k1_a_*`.
- K2, bins provisional everywhere: `color_region_ctx.region_context_bins` (the module attribute `color_region_head`
  calls) is handed every row with `known_component_mask` all False, pilots included; region_job's emitted rows use
  the same bins (`stack.context_bins`), so the fit and the read are both provisional; context on; control `k2_a_field`.
- K3, known bits kept, payload labels withheld: `color_region.build_window_rows` (the module global
  `build_region_inputs` calls) returns its rows with `states` reset to -1 where `furniture_kind < 0`; the known bits
  and mask stay, so the bins at and around the label tiles are exact, but the certified cells enter neither the class
  model, the held-out half nor the calibration population; the control is the pilots-only head `a_field` (K3 leaves
  it unchanged: same labels, held-out legs 0.7521 / 0.7577 / 0.7226 in both K3 jobs). Its exact bins at LABELLED
  cells are only the pilot cells inside the 121 (or draw-1) tiles, about 121 x 120 = 14,520 of the 221,355 pilot
  labels; so K3 removes the payload labels and keeps the exact neighbour bits for the remainder's read in full.

A 6-window smoke test (not kept) showed each switch acting: K1 no context, K2 the same labels with a changed read,
K3 the pilots' label counts and a dust-only calibration population.

```
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M /usr/bin/time -l $PY -P $M/run_labels.py runk 6 > $SC/stage_k.out 2>&1
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache $PY -P $M/tables_labels.py
```

| stage | jobs | processes | wall s | job cpu s | user + sys s (/usr/bin/time) |
|---|---|---|---|---|---|
| run_labels runk (K1 5 fits 20.3 to 32.3 s, K2 3 fits 48.3 to 71.5 s, K3 2 fits 47.2 to 47.4 s) | 10 | 6 | 99.9 (102.1 real) | 421.1 | 431.4 + 7.7 |
| tables_labels | | 1 | 3.9 | | 3.7 + 0.2 |

No receiver decode was running. The largest process peaked at 3.37 GB resident. Wall from the order to the tables:
about 11:13 to 11:20; the run 11:16:38 to 11:18:20. Nothing cut. The table is `tables.md` §K.

## 2026-11-22, later: the drivers' paths

`check_hook.py` and `run_labels.py` had this worktree's absolute path on `sys.path` and
imported the window instrument's `run` by a bare name, which the hygiene gate's import
check refuses (`test_h3_hygiene`, the by-path drivers' imports). They now put the window
instrument's folder and the worktree root on `sys.path` relative to their own file and
import `run` through the `measure` namespace package; the scratchpad path is the default
of `LABELS_SCRATCH`. The commands above run as recorded with the worktree root added to
`PYTHONPATH` (`$T:$M:$W`); nothing in the measurement changed.

## K4: fit provisional, read exact (2026-11-22, the owner's go: "ok, measure out the fix")

The first design test named in the README's §5: the context matrix's curves (and their gate) fitted on bins with
every neighbour provisional (K2's fit), the rows the head emits keeping today's bins (exact bits where a neighbour is
known, as the receiver reads). In the receiver (`color_region_head.finish_region_stack`) one call of
`ctx.region_context_bins(rows, evidence_of, cmy8, state_ids)` serves both the fit population (`known_bins =
selection.gather(bins)`) and the emission (`StackResult.context_bins`); K4 splits it in the instrument only.

Files (new): `run_fix.py`, the driver, mode `runk4`: it imports run_labels.py's machinery (its worker initializer
with the hook, the K2 / K3 switches and the observers; `fit_spec`, `fit_job`, `decode_job`; unchanged, its recorded
modes untouched) and adds the K4 wrapper in its own initializer: `color_region.fit_region_stack` (the name region_job
calls, read_lane.py's observer under it) is wrapped; during the fit run_labels' K2 patch is on
(`KSTATE['bins_provisional']`) and the one bins call's arguments are captured; after the StackResult comes back, if it
carries context bins, they are recomputed by the same function with the patch off on the same rows and the same
`evidence_of` (the selected fit's context-free evidence) and `dataclasses.replace(stack, context_bins=exact)` is
returned (and put in read_lane's `LAST`), so region_job emits with exact bins. The wrapper's fit and read modes are
parameters of the job spec (`k4=(fit, read)`). `tables_fix.py` writes `tables_fix.md` from the job pickles in `$FX`
and the recorded ones in `labels/` (read, not re-run), reusing tables_labels.py's loader and scores.

```
cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M:$W /usr/bin/time -l $PY -P $M/run_fix.py runk4 6 > $FX/stage_k4.out 2>&1
cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache $PY -P $M/tables_fix.py
```

with `W` the worktree root and `FX=$SP/fix` (`SP` the session scratchpad, `$SC`'s parent; `FIX_SCRATCH` overrides it;
the label sets are read from `labels/specs.pkl`, so the 121 tiles and draw 1 are the recorded jobs' own).

The jobs (24): `chk_off_a_field`, `chk_ee_a_field`, `chk_pp_a_field` (the checks, pilots only, field, no block
decode); `k4_{a,b,c1,f600,fall}_{field,pose}` (K4 for (a) pilots only, (b') the hook's 121 tiles, (c) draw 1, (f51)
the real certificates before 600, (f) all the real certificates, `limit=10**9`; each with the block decode, tile rows
0-4); `f_all_{field,pose}`, the default fit with all the certificates, re-run here because M3 / M4 (iv) keep neither
the per-tile scores nor the evidence rows the whole-page decode needs (checked equal to the record, below); and
`dec_{k4_a_field,f_all_field,k4_fall_field}_{0,17,35}`, the whole-page decode on the evidence rows those three fits
saved (`rows_<job>.pkl`), as S4's; the pilots-only default's decode is S4's `dec_a_field_*`, reused.

The wrapper's checks (`tables_fix.md` F0), per window every emitted payload cell's per-tile count, errors and |LLR|
bin counts compared exactly, the per-tile |LLR| sums by their largest difference:

1. Installed and off (`chk_off_a_field`) against `a_field`: 354 of 354 windows equal, |LLR| sums differ by 0, legs
   equal.
2. On, fit exact and read exact (`chk_ee_a_field`, through the capture and the replace) against `a_field`: equal, 0;
   the read changed 0 of 34,995,876 bins.
3. On, fit provisional and read provisional (`chk_pp_a_field`) against `k2_a_field`: equal, 0.
4. Every K4 fit called the bins function once in the fit and carried context bins; the exact read changes 2.5 % of the
   bins of the pilots-only head with the field and 27 % of the all-570 head's.
5. `f_all_field` / `f_all_pose` against M4 / M3 (iv): fit-side labels, certified known cells (1,994,312), common cells,
   every window's common-cell errors and every block tile-stream outcome equal.

A 6-window smoke test of the four wrapper modes (not kept) ran first.

| stage | jobs | processes | wall s | job cpu s | user + sys s (/usr/bin/time) |
|---|---|---|---|---|---|
| run_fix runk4: fits (15; region_job 1,352.0 s of it, the block decodes 242.9 s) | 15 | 6 | | 1,657.5 | |
| run_fix runk4: whole-page decodes (9 bands, 3 heads, 5,610 or 3,900 tile-streams a head) | 9 | | | 563.1 | |
| run_fix runk4, all | 24 | 6 | 487.3 (scheduler; 487.6 real) | 2,220.6 | 2,186.5 + 50.5 |
| tables_fix | | 1 | 3.2 | | 3.1 + 0.1 |

No receiver decode was running on the machine (`ps`: none). The largest process peaked at 4.39 GB resident
(`/usr/bin/time -l`). The run 15:25:17 to 15:33:24; from the order to the tables about 15:23 to 15:35. The 40-minute cap
was not reached and nothing was cut. Scratch `$FX`: 777 MB (the evidence rows of the three decoded heads, 24 job
pickles). The held-out legs are the detector's, fitted before the context, so K4 leaves them equal by construction.

The hygiene gate on the new drivers (`env/bin/python -m pytest src/holo/receiver/tests/test_h3_hygiene.py`): 20
passed, 4 skipped, 1 failed, the known instrument-driver import failure (`measure/evidence_regen/clean_decode_e018b.py`,
`gen_e018b`); `run_fix.py` and `tables_fix.py` resolve (their bare imports are siblings in this folder).

## The tree these modes run on

Every mode here, K2, K3 and K4 included, patches `color_region_ctx.region_context_bins` by name
and runs on the sister tree `1ad387ee` as recorded (`run_fix.py`, `run_labels.py`), the tree
before the two-pass fit. On a tree with the two-pass fit (`region_context_bins_pair`,
2026-11-22) `finish_region_stack` no longer calls that name, so K2's and K4's switches would
not reach the fit there and `run_fix.py`'s one-call assert would fail; the modes are the
record of the measurement on the tree they name, not instruments for the built code.
