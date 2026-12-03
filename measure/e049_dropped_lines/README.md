# measure/e049_dropped_lines — the e049 record's tables (2026-11-17)

The instrument behind the record of experiment 049: the seven stage-5 pages of
`c2-cmy8-r0775x0850x0700@52x36`, printed double-sided on four sheets on the Xerox
AltaLink on 2026-11-11, whose print came out short by dot lines; the scans repaired,
with each page's ground truth, by the lab's re-insertion scripts; the volume recovered
through receiver runs and analyzer passes on machine 1 and machine 4. It reads
the copied run records under `scratch/e049/` (`runs/machine-4/`, `runs/machine-1/`, `lab/`,
`SCAN-SHA256.txt`, `TOOL-SHA256.txt`, `altalink-ipp-attributes.txt`) and, for T10, the
print file `TOOL-SHA256.txt` names (its sha256 checked first), treats them as read-only, runs no decode and no
ladder pass, and opens no TIFF. Outputs go to `scratch/e049/analysis/` and are never
committed. Run the command from the repo root.

Every number in the tables is read from a file at run time; no result number is typed in
`tables.py`. The one exception to "from a file" is T7b's column groups per tile, which the
generation side's format code computes
(`holo.format.resolve.resolve_format_ref(<format>).column_groups`) for the format the
first verified run's argv `--format` names. The chain is rebuilt as
sets of certified tile streams: a receiver run adds the keys its `events.jsonl` certifies
first (e046's `scan_events`) to the set its argv `--resume` names; a pass adds its
`mints.jsonl` keys to the set of its header's `run_dir`; union-base folders, exports and the
merge are followed through their manifests' paths and sha256. The rebuilt end set is
checked against the one copied snapshot (`run-all-reinserted-final.55092/facts.npz`, read
with `holo.receiver.snapshot.read`). Reused from e046 by import: `scan_events`,
`read_mints`, `key_of`, `parse_log`, `read_certs`.

| module | measures | command | output | wall / peak |
|---|---|---|---|---|
| `tables.py` | T0 the copies held on both machines; T1 the 29 scans and 14 twins (resolution, pixel size, sha256), the set digests of the 1200 and 2400 dpi scans `stage5-cmy8-1200-p?.tiff` and `stage5-cmy8-2400-p?.tiff` and of their repaired twins, in the form `docs/EXPERIMENT-LOG.md`'s header defines, from the sha256 in `SCAN-SHA256.txt`, and the tools of `TOOL-SHA256.txt`; T2 the dropped lines per scan (printer rows and columns, scanner joints, joint period, page pitch, irregular gaps, line sets against page 7's); T3 the repair per scan (rows and columns inserted, output size, pitch, step at the lines and joints, raw cell error per plane on former thinned cells and elsewhere, before and after); T4 the receiver runs (each run's whole tree file, and the jobs queued and in flight at stop, summed over report.json's scheduler.plugins); T5 the analyzer passes; T6 the chain step by step and the certificates at the first VERIFIED close and at the end as sums of named terms (receiver on repaired scans, receiver on unrepaired scans, analyzer); T7 the end state by page and plane; T7b the fountain at the closes (the close at the first VERIFIED: blocks, column groups, rows each group needs, each block's group of smallest surplus; every close.json and report.json close per block, have, needed, rank, short, solved, in time order; the column groups a tile of C, M and Y carries and the bit widths behind them, from the format code); T8 the payload hashes; T9 the times (CET); the reconciliations internal to the files (a run's replayed count against the end of what it resumed, a close's total against its base plus its mints, the rebuilt end set against the copied snapshot, a solved block's rank against its needed rows, a close's reason against its blocks, a run's queued and in-flight jobs at stop against the last EngineStat of its events.jsonl, one file per page in each set digested, and so on); T10 what the printer reports about scaling over IPP (make and model, print-scaling default and supported, pdf-fit-to-page, document format and sides defaults, the default media and its four margins, the file's printer time, file time and sha256), every /MediaBox of the print file and how many pages carry it, how many times /PrintScaling and /ViewerPreferences occur in it, the fit computed from those two (the page against the media in mm and in 600-dpi dots, the printable area, the fit scale by width and by height and the smaller, one dropped dot line in how many), and beside it the lab's measured scale f on pages 1, 4 and 7 (`lab/dots-2400/channels/results.json`) with one dropped line in how many and the printable height and width that f gives for this page against the reported ones; T10's reconciliations: the IPP request passed, each attribute read appears once, the media size equals the default media keyword's, the print file's sha256 equals the listed one, every page object carries one /MediaBox, their number equals the page tree's /Count and /Kids, no /MediaBox elsewhere, all pages carry the same one, the file holds no compressed object stream (so the key counts read every object), the channels pages are the scans and ground-truth pages they name. `--check` exits 1 when a reconciliation fails | `PYTHONPATH=src:. env/bin/python -m measure.e049_dropped_lines.tables --runs scratch/e049 --out scratch/e049/analysis --check` | `tables.md` (also printed), `tables.json` | 33 s / 6.1 GB |

Wall and peak measured on machine 1 (10 cores, 64 GB) on 2026-11-17 with `/usr/bin/time -l`,
before T10 was added: 33.3 s real, maximum resident set size 6,062,653,440 bytes. The inputs
it reads are the 663 MB final snapshot and 1.9 GB of events.jsonl. With T10, the run of
2026-11-17 on machine 1 recorded in `tables.json` (`instrument`): wall 32.4 s, peak RSS
6,064,275,456 bytes; T10 adds the 30 MB print file.

## The lab's measuring scripts, as they ran: `lab/`

`lab/` holds byte-identical copies of the measuring scripts of
`scratch/e049/lab/dots-2400/` (the lab's `scratch/typed-11-11/dots-2400/`), in the same
subfolders: `comb/`, `channels/`, `grid/`, `verify/`, `reinsert/verify/`,
`reinsert/verify-v2/` (the `.py` files, and in `reinsert/verify-v2/` its `.sh` drivers too).
No outputs and no images are copied; the outputs stay under `scratch/e049/lab/`. These are
lab scripts: they carry the absolute paths of the machine they ran on
(`scratch/typed-11-11/...`, and work folders under
`<tmp> which are gone), and they are kept
as they were, not tidied. They are not part of `tables.py`. The repair scripts themselves
and the merge script are in `experiments/049-stage5-cmy8-dropped-lines/`.

"Output the record cites" names the file under `scratch/e049/lab/dots-2400/` that the
skeleton of the record (`scratch/e049/SKELETON.md`) cites; "-" when it cites none. "Command"
is the command as run where a file shows it; otherwise the usage the script's own docstring
gives, marked as such.

| script | what it measured | output the record cites | command |
|---|---|---|---|
| `comb/comb_check.py` | whether the page is reduced: blocks of the ground truth locked in the scan by FFT cross-correlation, cyan against the red channel; the pitch from locks far apart, against 8.02 px a cell as true size at 2400 dpi; `COMB_SCALE` for 1200 dpi | - (run on the console, no output kept) | no file shows one; usage in its docstring: `comb_check.py SCAN.tiff PAGE_gt.npy` |
| `comb/comb_fine.py` | the comb itself: blocks 4 cells wide and 160 long, one cell apart, so that a dropped dot line shows as a step; `COMB_LEN`, `COMB_K` for shorter blocks | - (run on the console, no output kept) | no file shows one; usage in its docstring: `comb_fine.py SCAN.tiff PAGE_gt.npy` |
| `channels/toner_channels.py` | toner-dot articulation in C, M and Y on the 2400 dpi scans of pages 1, 4 and 7; the page affine; the per-plane offsets (registration, misregistration) of each tile lock; raw and unmixed cell values; the periodic fit of the print scale f per page and axis and the variance it explains; the band drop fit; cell error by tile | `channels/results.json` (pages.pN.global_periodic_fit_y and _x: f, var_explained) | no file shows one; usage in its docstring: `PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/channels/toner_channels.py [--step 3]` (`--files` defaults to 1,4,7) |
| `grid/dots_grid.py` | toner-dot articulation and the printer's dot grid on the 2400 dpi scans of pages 2 and 5 (and an e046 sheet with `--e046`): the toner amounts unmixed per strip; the per-plane offset (misregistration, `plane_offset_median_px`); narrow-cell widths, isolated-dot absence for narrow and full cells | `grid/results.json` (pages.p2/p5 cost.*.groups.narrow and normal iso_absent_share) | no file shows one; usage in its docstring: `PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/grid/dots_grid.py [--pages 2,5] [--e046]` |
| `verify/vlib.py`, `verify/edges.py` | helpers of the independent check: registration, density, crops; averaged edge profiles and cell centres | - (no output of their own) | imported by the scripts below |
| `verify/q_free.py` | whether the channels study's strip offsets prefer a 4 px (one 600-dpi dot) step at each dropped line: its band drop model refitted with the step fixed at 0 to 6 px, pages 1, 4, 7, per axis | `verify/q_free.json` (p1.y) | no file shows one; it takes no arguments |
| `verify/v1_wrongpage.py` | wrong-page and shifted-page controls run with the channels and grid studies' own functions | - (`verify/v1_wrongpage.json` exists) | no file shows one; its one flag is `--grid-only` |
| `verify/v2_tiles.py` | an independent recomputation on two tiles of page 7: cell pitch, raw d' and bit error per toner, isolated dot against solid | - (`verify/v2_tiles.json` exists) | usage in its docstring: `PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/verify/v2_tiles.py` (its one flag is `--long`) |
| `verify/v3_crossreg.py` | each study's registration run on a page of the other, against an own lock | - (`verify/v3_crossreg.json` exists) | no file shows one; it takes no arguments |
| `verify/v4_strip.py` | the narrow-cell comb on the grid study's strips of page 2 with own code: widths, narrow detections and spacings, the step at each narrow cell, pixel-locking tests | - (`verify/v4_strip_own.json` exists) | no file shows one; it takes no arguments |
| `verify/v4b_grid_method.py` | the grid study's own method on one strip of page 2, as is, blurred and jittered | - (`verify/v4b_grid_method.json` exists) | no file shows one; it takes no arguments |
| `verify/v5_p2_ber.py` | whether ignoring the per-plane offset (misregistration) explains the grid study's cyan error on page 2, with the raw channel and an in-sample unmixing | - (`verify/v5_p2_ber.json` exists) | no file shows one; it takes no arguments |
| `reinsert/verify/v_measure.py` | an own before and after measurement of an output crop of `reinsert_lines.py`: pitch, rms of row and column positions, the step at each line, on a uniform lattice; with `SHIFT_CELLS` the control of lines moved by K cells | `reinsert/verify/m-B.json` and `m-B5.json` (after.row_rms, col_rms, row_lines.J_med); `m-A`, `m-C`, `m-D.json` exist | no file shows one; usage in its docstring: `v_measure.py LINES.json OUT_CROP.tiff SHIFT_CELLS LABEL` (the files record label, crop and shift: B and B5 are crop [16900, 6000, 3000, 3000] at shift 0 and 5) |
| `reinsert/verify/v_warp.py` | an own re-implementation of the warp rule, compared pixel for pixel with an output crop | - (its `.vwarp.json` was written beside the crop, not kept) | no file shows one; usage in its docstring: `v_warp.py LINES.json OUT_CROP.tiff SHIFT_CELLS` |
| `reinsert/verify/v_pair.py` | column-centre residuals around a close pair of column lines, before and after | - (prints only) | no file shows one; usage in its docstring: `v_pair.py LINES.json CROP.tiff U0 CELL_LO CELL_HI TV0,TV1,...` |
| `reinsert/verify/v_scanner_cols.py` | whether the 11 wandering column lines of version 1 are fixed in scan x (the scanner) rather than in the print's cell lattice | - (`reinsert/verify/scanner_cols.json` exists) | no file shows one; it takes a LINES.json |
| `reinsert/verify-v2/vv.py` | the verifier of version 2: own helpers and an own warp model | - | imported by the scripts below |
| `reinsert/verify-v2/vmeas.py`, `m.sh` | an own before and after measurement of version 2 (and version 1) outputs on chosen tiles | - (written to the gone work folder) | `m.sh` is the driver: `m.sh NAME DPI PAGE TRUTH TILES [--img ...]`; no file shows its arguments as run |
| `reinsert/verify-v2/vexact.py`, `ex.sh` | the exactness of a version-2 output crop against the verifier's own warp model, and the inserted bands against the pixels before them | - (written to the gone work folder) | `ex.sh` is the driver: `ex.sh LABEL CROP LINES [nojoints] [--ref FILE]`; no file shows its arguments as run |
| `reinsert/verify-v2/plan.py`, `crop.sh`, `mkcrops.sh` | tile lists and the version-2 output crops that cover them | - (written to the gone work folder) | `mkcrops.sh DPI PAGE LINES PREFIX "name tv0 tv1 tu0 tu1" ...` calls `plan.py` and `crop.sh`; no file shows its arguments as run |
| `reinsert/verify-v2/redetect.sh`, `redetect56.sh` | version 2's detect re-run from the tiles caches, each job skipped where its cache was missing: page 7 at 2400 dpi twice (determinism), pages 1, 3, 4, 2 at 2400 dpi, pages 4 and 7 at 1200 dpi; then pages 5 and 6 at 2400 dpi | - (written to the gone work folder) | the scripts are the commands as run; they take no arguments |
| `reinsert/verify-v2/vgap.py`, `near.py`, `perjoint.py`, `summ.py`, `table.py` | cell-centre gaps around a column range; displacement near a printer line and joint pair; the step per joint; summaries and one line per crop of the vmeas files | - | no file shows one; usage in each docstring |

The checks `src/holo/receiver/tests/test_h3_hygiene.py` and `tests/holo/test_trust_boundaries.py`
were run before and after the copy: no new failure (the one failure, the instrument-import
check on `measure/evidence_regen/clean_decode_e018b.py`, is main's own).
