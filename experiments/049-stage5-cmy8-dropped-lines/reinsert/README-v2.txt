reinsert_lines_v2.py - v1 (reinsert_lines.py) with the scanner joints apart, the crossing fix, any resolution
=============================================================================================================

What changed against v1, and why (ten lines)
  1. Columns hold two families: PRINTER lines (one cell index over the page) and SCANNER joints (fixed scan x,
     where the flatbed loses about 3.3 px of paper between sensor segments).  v1 took joints for wandering
     printer lines: 4 px along a zigzag, and on a rotated scan one joint split into several lines.
  2. Joints: what the printer lines leave over, clustered by scan x, on a lattice fitted per scan (1728.0 px
     at 2400 dpi, 864.0 at 1200); one line each, its own measured loss, round(loss) px inserted.
  3. Printer lines are located on cell centres with the joints taken out (a joint beside a line no longer
     bends it); a line found at one index in half the bands or more keeps that index in every band.
  4. The warp orders the lines by position in each output row (column) before giving out the cumulative
     insertion (v1 sorted after adding it: wrong offsets where lines cross).  px thresholds scale with dpi;
     check reports the step at the joints apart and the width and centre of the former thinned cells.

Commands (from the project root, one line each; give --workers as the machine allows)
  2400 dpi, page 4 (file pN is gt page00<N-1>):
    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines_v2.py --scan scratch/typed-11-11/stage5-cmy8-2400-p4.tiff --gt bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page003_gt.npy --out scratch/typed-11-11/stage5-cmy8-2400-p4-reinserted-v2.tiff --tiles-cache scratch/typed-11-11/dots-2400/reinsert/pages/tiles-2400-p4.npz --workers 8
  1200 dpi, page 7:
    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines_v2.py --scan scratch/typed-11-11/stage5-cmy8-1200-p7.tiff --gt bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy --out scratch/typed-11-11/stage5-cmy8-1200-p7-reinserted-v2.tiff --tiles-cache scratch/typed-11-11/dots-2400/reinsert/pages/tiles-1200-p7.npz --workers 8
  v1's tiles caches load as they are (the 2400-dpi page-7 cache is
  <tmp>
  the batch writes pages/tiles-2400-pN.npz).  A missing cache is written.  Without --step: detect, apply, check.
  LINES.json defaults to OUT with .lines.json.  Applying a v1 LINES.json works (all its lines as printer lines).

Time, memory, disk (measured on the shared machine on 2026-11-13, load about 380 on 10 cores, so slow)
  detect, tile pass (no cache): 2400 dpi 25 to 30 min with 6 workers (v1's batch tonight; unloaded v1 took
    3.6 min with 8); 1200 dpi 14 to 18 min with 2 workers.  The main process 0.53 GB, each worker under 0.25 GB.
  detect from a tiles cache: 40 to 190 s, one process, 0.21 GB.
  apply: about 6 s per 30 MB crop with 4 workers tonight; a whole page (1.8 GB at 2400 dpi) is 60 such crops,
    not run here (crops only); v1's same code path wrote a whole page in 28 s.  Memory under 2 GB.
  check: 1 to 2 min on a crop with 2 to 4 workers; on a whole page it samples about 50 tiles.
  output: 2400 dpi 28,629 x 20,846 px = 1.79 GB (+565 rows; +393 px for 98 printer columns and +36 or 37 px for
    the 11 joints); 1200 dpi 14,315 x 10,426 px = 0.45 GB.  LINES.json 1.5 MB, tiles cache 3 MB.  Leave 2 GB free.
