reinsert_lines.py - put back the 600-dpi dot lines the printer dropped, on a 2400-dpi scan
==========================================================================================

What it does
  1. The printer shrank the stage-5 page to about 97.9 % by dropping whole 600-dpi dot
     lines: on page 7, 141 dot rows and 109 dot columns.  At each dropped line one cell is
     one dot high (or wide) instead of two, and everything after it sits about 4 px early.
  2. The script finds every dropped line by laying the ground truth over the scan and
     measuring where each cell row and column really lies, in 36 bands across the page
     (for the rows) and 52 bands down the page (for the columns).
  3. Each line is kept as a polyline in scan px: the end of the thinned cell, which is
     where the full-size cells start again.
  4. It then widens the scan: at every line it inserts round(w) px (w = one dot, about
     4.01 px) that repeat the px just before the line (the thinned cell's one dot), and
     moves everything after it on.  Rows first, then columns.  Whole-pixel copies only,
     no interpolation, so every output px is one scan px, unchanged.
  5. The result is a scan whose cells lie on one uniform lattice of about 8.02 px.
  6. A check step compares the grid and the raw cell errors before and after.

The three steps (run in order by default; --step detect|apply|check runs one alone)
  detect  reads the scan and the ground truth and writes LINES.json.  Page lock, page
          affine, then one local affine per 64 x 64-cell tile (1,872 tiles).  In each
          tile, every cell row and every cell column is matched as a one-row (one-column)
          template.  This gives the scan position of every row in each of the 36 bands
          and of every column in each of the 52 bands.  A thinned cell moves its own
          centre back by w/2 and all later cells by w.  Each band is decoded alone by a
          two-state Viterbi over the centre-to-centre gaps.  The thinned cells are then
          linked from band to band into lines.  A line's index may change between bands:
          on p7, 11 column lines move by 1 to 5 cells down the page.  In every band the
          line's position is fitted from up to 12 cells on each side.
  apply   reads the scan and LINES.json and writes OUT.tiff: uncompressed RGB uint8 with
          the scan's resolution tags (2400 dpi), written in row chunks by 8 workers.  No
          process holds more than a few hundred rows.  It also writes OUT.tiff.json (the
          crop origin, the shift, the sizes).  --crop y0,x0,h,w writes only that output
          rectangle (for tests).  --shift-lines-cells K moves every line K cells first,
          a control that must leave the grid broken.
  check   reads OUT.tiff (or its crop), the scan and the ground truth.  On a sample of
          64 x 64-cell tiles it measures, before (scan) and after (output), against a
          UNIFORM lattice: the cell pitch, the rms of the row and column positions about
          one local affine per tile, the step left at each former line, and the raw
          single-threshold cell error per toner.  It writes OUT.tiff.check.json.

The command for the whole of page 7 (from the project root, one line):
  PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines.py --scan scratch/typed-11-11/stage5-cmy8-2400-p7.tiff --gt bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy --out scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff --workers 8

  This writes four files:
    scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff               the repaired scan
    scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.lines.json         the lines (default path)
    scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff.json          sidecar
    scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff.check.json    the check
  The lines of the test run are in lines-p7.json beside this file.
  To skip detect and use them:
    add  --lines scratch/typed-11-11/dots-2400/reinsert/lines-p7.json  and run --step apply,
    then --step check.

Time and disk (this machine, 10 cores, 8 workers)
  detect  3.6 minutes (measured: 1,872 tiles at about 0.6 s each), at most 2.0 GB of
          memory over all its processes.
  apply   well under a minute (measured: a full-width block of 3,150 output rows, 197 MB,
          in 2 s; the page is 9 times that), at most 1.9 GB of memory.
  check   about 15 s on the page (it samples about 50 tiles; 216 tiles took 50 s).
  output  28,629 x 20,853 px RGB = 1.79 GB (the scan is 28,064 x 20,416 = 1.72 GB):
          565 more rows (141 lines) and 437 more columns (109 lines).  Leave 2 GB free.
          LINES.json about 1.6 MB.

What LINES.json holds
  scan, gt, scan_shape_hw, field_cells_yx, page_lock (orientation, z), page affine
  (cells -> px, at cell edges), the per-tile registration table (tiles, poor_tiles),
  conventions (the units and the meaning of every field), and per axis ("rows", "cols"):
    count, count_fixed_index, count_wandering, w_px_per_dot (half the median full-cell
    pitch between lines; the apply step inserts round(n w) px after n lines),
    gap_noise_sd_px, step_px_median and p5/p95, spacing tables (all lines; lines at one
    index), irregular gaps (not 23 or 24 cells), wandering_lines, the lines not found in
    every band, the thinned cells per band, band_span_check, the detections that were not
    linked, single-band corrections, the detections absorbed as noise of a fixed line, and
    lines: one entry per line, in scan order, with
      index          the thinned cell row (column) of the ground truth, the most common one
      wandering      true when the index differs between bands
      index_range    the smallest and largest index across the bands
      index_by_band  [band, first cell, end cell, index there, found by the band itself]
      points         the polyline in scan px: rows [x, y] (y = r(x)); columns [y, x]
                     (x = c(y)).  This is the END of the thinned cell: the first px whose
                     centre is at or past it belongs after the step.  Between points the
                     line is linear.  Beyond the ends it runs straight to the scan's edge
                     (with the slope of a line fitted to all the points).  Where a
                     wandering line changes index, the polyline steps by one cell pitch
                     midway between the two band centres.
      points_rejected, step_px and step_sd_px (the measured step J), pitch_px (2 w),
      fit_rms_px, bow_px (the range of the line about a straight line), bands_found,
      bands_filled, bands_located, confidence (the share of the bands with data that found
      the line on their own).
