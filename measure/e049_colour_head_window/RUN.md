# e049_colour_head_window: how it was run (2026-11-22)

The owner's go, 2026-11-22: "measure out the per window thing". The receiver's colour read as a library
(no receiver decode, no run) on run A's record of page 7
(`scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/` under the placement-sawtooth-ea6003
worktree, read only), lane 1 (level_index 1, scale 2, 4 px a cell), its 354 windows, placements as stored in
facts.npz (the final refined ones, not the birth affine). The library is run A's own tree 1ad387ee
(`scratch/e049-placement/trees/src-1ad387ee`): its `data.Placement` carries the step terms and its
`region_window` reads them through `page_map.pose_for`; this worktree's tree has neither. The tables are in
`tables.md`, the per-window table in `per_window.csv`. The data (pickles, 199 MB) are under the session's
scratchpad, `<tmp>
and were not kept in the repository.

## Files

- `export_final.py`: the sister's `export.py`, run A only, every placement as stored.
- `read_lane.py`: the sister's `read_lane.py`, with an absolute planes path and an observer that keeps the
  last `RegionInputs` and `StackResult` a `region_job` built (the read is unchanged), and `head_stats`.
- `run.py`: the driver, the specs in `SPECS`, the stages `lane`, `m1`, `m2`, `m3`, `tables`.
- `tables.py`: `per_window.csv` and `tables.md` from the stage pickles.
- `check_labels.py`: the certified labels M3 feeds the fit, checked against the truth.

## Commands

With `S=<repo>`,
`M=measure/e049_colour_head_window`,
`SC=<the scratch dir above>`, `PY=env/bin/python`, and in every stage
`ENV="PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M"`
(the shell also carried PYTHONDONTWRITEBYTECODE=1; nothing was written under the sister worktree):

```
cd $S && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scratch/e049-placement/trees/src-1ad387ee $PY -P $M/export_final.py $SC/export_A.pkl
cd $SC && env $ENV $PY -P $M/run.py lane 1      # also writes $SC/lane1.pkl (run.py slim)
cd $SC && env $ENV $PY -P $M/run.py m1 6
cd $SC && env $ENV $PY -P $M/run.py m2 3 &  env $ENV $PY -P $M/run.py m3 3 & wait   # 6 processes together
cd $SC && env $ENV $PY -P $M/run.py tables
cd $SC && env $ENV $PY -P $M/check_labels.py
```

export_final printed: placements 1200, refined (stood_affines) 866, commits 1200, unique committed 1200,
certs 3398, minted-in-events 3398, colour fires 229. The slim step printed: lane-1 windows 354, first lane-1
fire at 233 commits, lane-1 windows committed before it 29.

## Cost

No receiver decode was running on the machine (`ps aux | grep holo.receiver`: none), so up to 6 worker
processes. CPU is the workers' `time.process_time` summed over jobs (worker start-up excluded); the
`/usr/bin/time` user + sys of the stage, which includes start-up, beside it.

| stage | measurement | processes | wall s | job cpu s | user + sys s (/usr/bin/time) |
|---|---|---|---|---|---|
| export_final | all | 1 | 2.1 | | 1.3 + 0.2 |
| lane (the lane head, its block decode) | M1 (c), M2 n = 354, M3 (i) | 1 | 67.3 | 63.7 (fit 38.1, decode 24.4) | 65.5 + 1.2 |
| m1 (708 jobs) | M1 | 6 | 283.9 | 1625.1 | 1604.2 + 38.4 |
| m2 (12 jobs) | M2 | 3 | 223.2 | 560.0 | 557.3 + 12.0 |
| m3 (3 jobs) | M3 | 3 | 162.3 | 321.7 | 317.0 + 13.9 |
| tables | all | 1 | 3.0 | | 2.1 + 0.3 |
| check_labels | M3 | 1 | 15.4 | | 14.5 + 0.7 |

m2 and m3 ran at the same time (3 + 3 processes). The measurement wall, first stage start to last stage end:
00:40:36 to 00:50:42, about 10 minutes. Nothing was cut for the cap.

Inside M1: the 354 one-window fits (a) cost 59.8 cpu-s (median 0.178 s a fit, p90 0.226), the 354 ring fits
(b) 1,022.9 cpu-s (median 2.914 s, p90 3.627; ring sizes 9 to 38 windows, median 25), the transfer
assemblies 516.2 cpu-s for 7,874 window reads (0.066 s a window). M2's fits cost 0.2 s (n = 1) to 34.4 s
(n = 256); its one-batch assemblies 5.9 to 28.6 s; a block decode 24 to 32 s. M3's fits 44.8, 66.9 and
136.0 s with 918, 1,591 and 3,398 certificates.

## Choices the specs fix

- The ring (M1 b) is literal: every lane-1 window whose half-open extent intersects the window's extent
  dilated by 160 cells a side. On the 160-cell step with 200-cell windows that reaches two steps out (a
  window two steps away overlaps the dilated square by 40 cells), so a full ring holds 25 windows of 200
  cells plus the 100-cell windows among them; the study's ring of up to nine (§5.2) was not run.
- Scores are over the payload (cargo) cells of each `ColorEvidenceRow` (`color_sites.cargo_cell_mask`), the
  cells the tile cut reads; the pilot cells the rows also carry are left out. LLR > 0 is read as bit 1; an
  exact zero (an unsupported plane's erasure) as bit 0. "Pooled" sums cells over window rows, so an overlap
  cell counts once for each row that carries it.
- M1 (c), M2 n = 354 and M3 (i) are one job: the inputs are identical (`region_job` sorts its windows).
- M2 and the transfer assemble all their non-fit windows in one `assembly_job` batch (context bins over that
  batch); the receiver assembled in smaller batches.
- M2 takes the first n windows of the lane-1 PoseCommitted order (354 distinct windows, no repeats); n = 29
  is fitted for the decode list and its curve row kept.
- M3 selects certificates by `minted[1]`, the number of PoseCommitted events (all levels) before the
  minting TileOutcome; below 453 gives 918, below 798 gives 1,591.
- The block decode is the sister's: tile rows 0-4, all 36 columns, every stream, `tiles.STAGE_SCAN`, over
  the evidence rows of the 33 lane-1 windows whose extent reaches into cell rows 0-319 (31 rows in M3 iv:
  two of those windows emit no row there, every tile they cover being fully certified).
- A window is in the cyan band when its centre column lies in 640..895.

## M4 and M5 (2026-11-22, the owner's go: "go for your plan, with all measurements and runs")

M4: M3's four certificate variants with run A's standing plane fields fed to `region_job(...,
plane_fields=...)`, so both registration arms are sampled and the three-way gate picks. M5: the held-out
legs of every M2, M3 and M4 head, and the receiver's `improves` applied head against head. Same tree, same
record, same rules as above; the data in the session scratchpad's `window2/` (fields_A.pkl, m4.pkl, the logs),
the stage pickles of M2 and M3 read from `window/`. Tables: `tables_fields.md` (M4), `tables_legs.md` (M5).

New files, the existing ones unchanged: `export_fields.py` (run A's PlaneField facts through tree 1ad387ee's
snapshot, per (page, plane) the highest ordinal; facts.npz holds three, one a plane, all at ordinal 5298),
`run_fields.py` (the M4 driver: run.py's `init_worker`, `certs_before`, `score_row`, `decode_block`,
`cover_full_tiles` and read_lane.py's `evidence`, `head_stats` reused; one observer added, on
`color_region_head.fit_detector`, which records each call's three legs and returns its result unchanged, so
both arms' legs are kept), `tables_fields.py` (both tables; the verdict is the receiver's own `improves`,
called on the legs).

With `S`, `M`, `PY` as above and `SC2=<the session scratchpad>/window2`:

```
cd $SC2 && PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC2/pycache PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee $PY -P $M/export_fields.py $SC2/fields_A.pkl
cd $SC2 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC2/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M /usr/bin/time -l $PY -P $M/run_fields.py m4 4
cd $SC2 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC2/pycache PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M $PY -P $M/tables_fields.py
```

No receiver decode was running (`ps aux | grep holo.receiver`: none). The forced-off arm of the
no-certificate variant was not re-run: the base arm under the same inputs is M3 (i) (`lane.pkl`), and the
observer's base-arm legs equal M3's head legs in all four variants (to 1e-12).

| stage | measurement | processes | wall s | job cpu s | user + sys s (/usr/bin/time) |
|---|---|---|---|---|---|
| export_fields | M4 | 1 | 2.0 | | 1.4 + 0.2 |
| m4 (4 jobs: i 67.2, ii 69.9, iii 91.4, iv 157.0 cpu s) | M4 | 4 | 160.6 | 385.5 | 386.9 + 9.2 |
| tables_fields | M4, M5 | 1 | 2.9 | | 2.3 + 0.2 |

The m4 stage's largest process peaked at 3.93 GB resident (`/usr/bin/time -l`). The measurement wall, first
stage start to last stage end: 01:37:37 to about 01:45 (the tables rebuilt twice after a wording fix), the runs themselves 01:37:37 to 01:41:06. M4's fits with both arms cost 44.9,
47.6, 69.3 and 140.0 cpu s (M3's base-only fits 38.1, 44.8, 66.9, 136.0).
