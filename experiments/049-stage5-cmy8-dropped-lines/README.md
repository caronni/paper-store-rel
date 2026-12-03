# e049 — the stage-5 cmy8 volume printed on the Xerox AltaLink on 2026-11-11 (seven pages, double-sided, from a PDF): dropped dot lines, the lab repair, the recovery

The record is `../049-stage5-cmy8-dropped-lines.md`. This folder holds the
tools that rewrote the scans and merged the certificates, as byte-identical
copies of the files that ran, and the sha256 of what the record stands on.
By the project's precedent (`../018-confetti-c3-play/decimate_scan.py`) a
one-off tool that rewrites a scan lives in its experiment's folder. The
copies are not edited: their docstrings and READMEs name the paths of the
lab (`scratch/typed-11-11/...`) where they ran, and so do the commands below.

- `reinsert/reinsert_lines.py` (version 1) and `reinsert/README.txt`;
  `reinsert/reinsert_lines_v2.py` (version 2) and `reinsert/README-v2.txt`:
  the repair. Each puts back the 600-dpi dot lines missing from the print, by
  whole-pixel copies of the pixels just before each line. Copied from
  `scratch/e049/lab/dots-2400/reinsert/`.
- `merge_certificates.py`: copies a base snapshot verbatim and appends only
  the certificates of other snapshots, for a resumed receiver run. Copied
  from `scratch/e049/runs/machine-1/merge_certificates.py`.
- `SHA256.txt`: the lines of `scratch/e049/SCAN-SHA256.txt` (the 15 scans,
  the 14 repaired twins, the payload and four other products) and of
  `scratch/e049/TOOL-SHA256.txt` (the three scripts and the two print files),
  the sha256 of `scratch/e049/altalink-ipp-attributes.txt`, and the sha256
  of the table script `measure/e049_dropped_lines/tables.py` and of its
  outputs `scratch/e049/analysis/tables.md` and `tables.json` after its last
  run. The three scripts here have the sha256 that `TOOL-SHA256.txt` lists.

## What the repair takes

Both versions need the page's ground truth: `--gt`, the page's
`pageNNN_gt.npy` of the cmy8 volume of the print set,
`bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/`
(scan file pN is ground-truth page N-1). Detection lays it over the scan to
find where each cell row and column lies; both parsers require it.

The arguments, from the scripts' parsers (`reinsert_lines.py` lines 1106 to
1116, `reinsert_lines_v2.py` lines 1823 to 1839):

- both: `--scan` (the TIFF), `--gt`, `--out` (the repaired TIFF), `--lines`
  (the line list, default OUT with `.lines.json`), `--workers` (default 8),
  `--crop y0,x0,h,w` (write or check only that rectangle), `--shift-lines-cells K`
  (a control that moves every line K cells), `--step detect|apply|check`
  (default: all three in order), `--tiles-cache` (the tile measurements:
  read when the file exists, else written);
- version 2 adds `--dpi` (default: the scan's TIFF tags), `--joint-width`,
  `--no-joints` (what to insert at the scanner joints) and `--shift-lines-px`.

Fixed in the code: a start pitch of 7.844 px a cell at 2400 dpi
(`reinsert_lines.py` line 51, `reinsert_lines_v2.py` line 74). Version 2
also carries page 7's line indices from version 1 (`EXPECTED_ROWS`,
`EXPECTED_COLS`, lines 80 to 95), which it only compares its findings
against (`expected_check`, lines 1297 to 1300).

## Which version made which repaired scan

As the line lists say (`tables.md` T2):

- `stage5-cmy8-2400-p7-reinserted.tiff`: version 1, the command of
  `reinsert/README.txt`, run on machine 1 on 2026-11-12:

      PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines.py --scan scratch/typed-11-11/stage5-cmy8-2400-p7.tiff --gt bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy --out scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff --workers 8

- the other 13 (2400 dpi pages 1 to 6, 1200 dpi pages 1 to 7): version 2,
  by the batch `scratch/e049/lab/dots-2400/reinsert/pages/run_final.sh`
  (detect from the tiles cache where one existed, apply, check; 8 workers;
  outputs staged under `pages/final/` and then moved to
  `scratch/typed-11-11/`), run as

      scratch/typed-11-11/dots-2400/reinsert/pages/run_final.sh 2400-1 2400-2 2400-3 2400-4 2400-5 2400-6 1200-7 1200-4 1200-1 1200-2 1200-3 1200-5 1200-6 > scratch/typed-11-11/dots-2400/reinsert/pages/runner-final.log 2>&1

  Its log `pages/runner-final.log` gives every job rc=0, from 02:18:21 to
  02:38:46 (the log's own clock, no zone written; the date 2026-11-13 is
  the log's file time).

An earlier batch, `pages/run_pages_2400.sh`, ran version 1 on the 2400 dpi
pages 1 to 6 into `pages/v1/`:

    scratch/typed-11-11/dots-2400/reinsert/pages/run_pages_2400.sh 4 2 3 1 5 6 > scratch/typed-11-11/dots-2400/reinsert/pages/runner-2400.log 2>&1

No repaired scan of record comes from it: T2 gives version 2 for those
pages. Its line lists and check files stay in `pages/`.

## The merge

`facts-all-sources.npz.manifest.json` (under `scratch/e049/runs/machine-1/`)
records the merge's inputs: base `scratch/typed-11-11/ladder-p7-reinserted/facts.npz`,
one source `scratch/typed-11-11/m4-ladder-pass2-facts.npz`, format
`1i300-cmy8-r0775x0850x0700-p120-v1@52x36`, 7 pages, output
`scratch/typed-11-11/facts-all-sources.npz`, each with its sha256. In the
script's own usage line that is

    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/merge_certificates.py --base scratch/typed-11-11/ladder-p7-reinserted/facts.npz --from scratch/typed-11-11/m4-ladder-pass2-facts.npz --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --max-pages 7 --out scratch/typed-11-11/facts-all-sources.npz

The manifest holds no command line; this one is built from its fields.
`analyzer merge-facts` is this script made a subcommand.

## Where the rest is

Never committed. The run records, the lab and the analysis are in
`scratch/e049/`: `runs/machine-4/`, `runs/machine-1/`, `lab/dots-2400/` (the repair's
batches, line lists and checks; the measuring scripts' outputs),
`SCAN-SHA256.txt`, `TOOL-SHA256.txt`, `altalink-ipp-attributes.txt`,
`analysis/`. The scans, the repaired twins, the recovered payload and the
machine 1 runs (run-p7-reinserted.2258, ladder-p7-reinserted,
run-all-reinserted.66563) are in `scratch/typed-11-11/` on machine 1.
Machine 4's runs, passes, full ledgers (`ledger.jsonl`), snapshots and exports
stay in machine 4's `scratch/typed-11-11/`, mounted on machine 1 as
`<volume>/typed-11-11`; `scratch/e049/runs/machine-4/` holds copies of
their small files only.

The measuring scripts of the lab, as they ran, are in
`measure/e049_dropped_lines/lab/`; that folder's README lists them. The
tables every number of the record comes from are printed by, from the
project root:

    PYTHONPATH=src:. env/bin/python -m measure.e049_dropped_lines.tables --runs scratch/e049 --out scratch/e049/analysis --check

It writes `scratch/e049/analysis/tables.md` and `tables.json`.
