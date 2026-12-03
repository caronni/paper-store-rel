# e048 — two rows hand-cut on 2026-10-30: A, c2-k-r0547-p300@20x20 (82 strips, two views); D, c2-cmy-r0547-p200@20x20 (nine strips and 124 chips, three views)

The record is `../048-fine-k-cuts-p300.md`. This folder holds what
regenerates the jobs byte-for-byte:

- `generate_set.py` — the counting payloads (e039's rule, k = 3, 4, 5, 6) and
  four `confetti.py generate` runs at `--source-fraction 0.5` on the
  default paper (A4-6mm, no `--paper` flag): sheet A
  `c2-k-r0547-p300@20x20` `--printer hp-m281` (PRINTED, cut, decoded);
  sheets B `c2-cmy-r0547-p300@20x20` `--printer hp-m281` and C
  `c2-cmy8-r0547-p300@20x20` `--printer xerox-altalink-c8245`, generated
  the same session and NOT printed; sheet D `c2-cmy-r0547-p200@20x20`
  `--printer hp-m281` (generated 16:37, PRINTED, cut, decoded from four
  scans). `--verify` checks against `JOB-SHA256.txt`.
- `JOB-SHA256.txt` — the four payload and four job digests.

Derived files are not committed. Their homes, under `scratch/e048/`
(its own `JOB-SHA256.txt` adds the seven scans and the recovered payloads):

- `jobs/` — `E048-{A,B,C,D}-page000.ps` (1,651,731 / 3,072,028 / 6,605,431 /
  3,072,338 B), `E048-{A,B,C,D}-manifest.json`, `E048-{A,B,C,D}-page000_gt.npy`;
  sheet D's `E048-D.generate.log`, the generate session's
  `shred-2026-10-30-JOB-SHA256.txt` (command lines) and the `--verify` log
  `verify-2026-10-31.log`;
- `payloads/` — `counting-A-c2-43825.bin`, `counting-B-c2-91500.bin`,
  `counting-C-c2-138698.bin`, `counting-D-c2-96300.bin`;
- `captures/` — `fine-k-cuts-2400-1.tiff`, `fine-k-cuts-2400-2.tiff`
  (572,954,846 B each, 8-bit grey, 20416 x 28064 at 2400 dpi; moved from
  `scratch/`, so the argv lines in the run logs name the old path);
  `fine-cmy-cuts-{600-whole,1200-1,2400-1,2400-2,4800-1}.tiff` (sheet D,
  RGB; 107 MB, 430 MB, 1.7 GB, 1.7 GB, 6.9 GB; moved from `scratch/` on
  2026-10-31, same remark);
- `runs/M1`–`M4/` (sheet A), `runs/D0`–`D6/` and `runs/not-a-result-both/`
  (sheet D) — each `decode.log`, `payload.bin` where verified, and the run
  dir without its capture folders (the 12-hex folders with the l00/l01/l02
  pyramid);
- `sim/{K,CMY,CMY8}/` — the simulated round trips' `decode.log` and
  `recovered.bin` (sheet A's session; none was run for D);
- `analysis/` — `scrap-measures.tsv`, `piece-matches-M3.tsv`,
  `piece-matches-M4.tsv` (sheet A); `D4/` (the cmy measurer's tables over
  run D4, `draft-findings.md`, `findings.md`), `D4-rerun/` (the tree copy's
  byte-identical re-run, `cmp` listing and log), `D6/`, `D4-readers/` (the
  readers' outputs: locate logs and pickles, footprints, `pos02.json`,
  `d4tiles.json`) (sheet D).

The analysis scripts are `measure/e048_fine_k_cuts/` (`measure_scraps.py`,
`compare_captures.py` for sheet A; `measure_cmy_pieces.py` for sheet D;
`readers/` the Opus readers' scripts of sheet D as run, the provenance of
the record's (r) statements, not re-verified — its README);
they need the capture folders, so they run against the run dirs under
`build/fine-k-cuts-2400-*/` and `build/fine-cmy-cuts-*/`, not against
`scratch/e048/runs/`.

Sheet D's run dirs with their capture folders (about 39 GB) stay in the
worktree's `build/fine-cmy-cuts-{600-whole,1200-1,1200-4800,2400-1,all3,
2400-2,all4,both}/` (= runs D0, D1, D2, D3, D4, D5, D6 and the run that is
not a result), its generate session in `build/shred-2026-10-30/` there
(record §048.15).

2026-11-09: the branch was merged to main (ebe21ce9) and its worktree
deleted with that `build/` (the owner's "merge and drop"): the run dirs
with their capture folders, sheet A's `fine-k-cuts-2400-*/` and sheet D's
`fine-cmy-cuts-*/`, and the generate session `shred-2026-10-30/` are gone
(about 45 GB, all derived). What remains is `scratch/e048/` as listed
above: the seven captures, the jobs, the payloads, the run dirs without
their capture folders, the analyses. The measurers need capture folders,
so a re-measurement first re-runs the receiver on `scratch/e048/captures/`
(the command lines are the run dirs' `argv` files under `scratch/e048/runs/`).
