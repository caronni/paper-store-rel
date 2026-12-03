# e048 measure scripts (2026-10-30)

Companion scripts of experiments/048-fine-k-cuts-p300.md. All read the report, the events and the 600-dpi decimation of a holo3 run dir.

- measure_scraps.py: measures every ink piece on the scan's l00-g.npy (threshold < 200, 7x7 closing, hole fill, 3x3 opening, components >= 2 mm^2), matches pieces to the receiver's regions by bounding-box IoU, and classes each by DIN 66399 paper levels (P-1..P-7) from the minimum-area rectangle over the convex hull. The repo has no class table of its own.
- compare_captures.py: matches the physical pieces across the two captures of one run (area, width, length, support; linear_sum_assignment) and tabulates placement per piece per capture. Sheet A (K, grey scans; reads l00-g.npy).
- measure_cmy_pieces.py: the two above generalised for sheet D (colour: ink = darkest of R, G, B on l00-{r,g,b}.npy; any number of captures at any dpi; routes, address coverage and certificates from events.jsonl). One call writes pieces-cap*.tsv, skipped-cap*.tsv, piece-matches.tsv and summary.txt into an output folder. Its docstring lists the limits the readers found (shape-only twins wrong about one in ten, strip rows meaningless across layouts, ink area is not the survey's lattice area, min-rect widths overstate tapered strips).

Invocation, from the worktree root:

    PYTHONPATH=src env/bin/python -I measure/e048_fine_k_cuts/measure_scraps.py <run_dir> <out.tsv>
    PYTHONPATH=src env/bin/python -I measure/e048_fine_k_cuts/compare_captures.py <run_dir> <out.tsv>
    PYTHONPATH=src env/bin/python -I measure/e048_fine_k_cuts/measure_cmy_pieces.py <run_dir> <out_dir>

Outputs: sheet A, scratch/e048/analysis/scrap-measures.tsv (M2 run), piece-matches-M3.tsv, piece-matches-M4.tsv; sheet D, scratch/e048/analysis/D4/ (the three-scan run D4; written as build/fine-cmy-cuts-analysis/all3/), D4-rerun/ (the tree copy's byte-identical re-run) and D6/ (run D6).
readers/: the Opus readers' scripts of sheet D (2026-10-30/31) as run, absolute paths and all — the provenance of the record's (r) statements and of its event tallies, not instruments and not re-verified; outputs under scratch/e048/analysis/D4-readers/; see readers/README.md.
Inputs: the scripts need run dirs that still hold the 12-hex capture folders (l00/l01/l02 npy, 750 MB each at 2400 dpi), so they ran against build/fine-k-cuts-2400-*/rundir.* and build/fine-cmy-cuts-*/rundir.* in the branch's worktree, deleted on 2026-11-09 when the branch was merged to main. scratch/e048/runs/ holds the run dirs without those folders and cannot feed them; a re-measurement first re-runs the receiver on scratch/e048/captures/ (experiments/048-fine-k-cuts-p300/README.md).
