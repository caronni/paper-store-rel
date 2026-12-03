# stage3/lab/estimate: the estimate in front, built (2026-11-04)

The owner's order of 2026-11-04 on card 5.8 of
bootstrap/STAGE3-REVAMP-2026-11-03.md, given on the ladder's results: the
edge estimate names the rung and the ladder is walked outward from it, the
ranking by the lock's coarse sweep goes; a map of the tiles after each
capture; and a few lines while a page is read. The estimate is the second
round's edge estimate (../dpi/pitch.py edge_pitch) as ../dpi/e1min.py
writes it, in the reader's form without an import. It was built here as a
harness copy, checked, priced by hand and read on the ladder's 25 images,
then landed in stage3/c_readable.py, generated and converged. These files
feed the card's block "Built 2026-11-04, the estimate in front, the tile
map and the progress lines". Run from the worktree root with
`PYTHONPATH=src:.`; each docstring has its command line. The records are
under bootstrap/build/stage3-revamp/estimate/ (gitignored).

| file | what it is or measures | records |
|---|---|---|
| c_estimate.py | the harness copy: a header comment (54 lines, not part of the reader), then c_readable.py with the change; its body is c_readable.py as landed (59,114 B, sha256 `aa1c75f8…`) | — |
| c_estimate.diff | the change against c_readable.py of the morning (53,775 B, `48b34b42…`): 10 hunks, −23 / +114 lines; Scan.estimate new, Scan.sweep's docstring, Receiver.read_scan, the module docstring | — |
| check_estimate.py | scan-free checks: the copy and its hand-minified form compiled behind b.py[:S2], the change confined by ast, the provenance step (g) as it would land (37 hunks), main() driven with a stand-in, the estimate against e1min on synthetic pages and on cut and tiny pages, the walk's key, the lattice line's angle, read_scan with its search stubbed, the map against the sketch | check.json, synthetic/, g/, pages/, map-smoke.txt |
| price_estimate.py | the coded price by hand: the hunks carried into c.py's minified text, cm2 under the upper and lower b.py; two forms, the sweep kept or folded back into the lock (the same, 9,255 / 9,252 B) | price.json, c_estimate.min.py, c_estimate.min-keep.py, c_estimate.min-fold.py |
| scan_estimate.py | the scan tests: the ladder's 25 images (nine real scans, 16 renders, imported from ../ladder/scan_ladder.py) read by the copy with no dpi, the estimate, the rungs walked, per-stage wall and process times, the printed lines with their seconds, the map; one reader fed print d's pages 1 and 5 in turn | runs/scan.jsonl, logs/scan-run.log |
| collect_scan.py | the scan tests beside the ladder reader (../ladder's scan.json) and the reader at the declared dpi (../ladder/collect_scan.py's baseline); where the estimate was wrong and what it cost, the silences, the map counts, the pair's text | scan.json, scan_tables.md |

The landing and the convergence were run by scripts kept beside their
records, not here: landing.json and landing/ (land.py, timed.py,
record.py; the before-copies of c_readable.py, make_c.py and unit_c.py,
make_c.diff), convergence.json and conv/ (step.py, which runs and times
each step; collect.py; price_gen.py, the generator's price; snap_chain.py,
the chain's before and after; crlf_probe.py and crlf_reap.py, the lower
chain's CRLF check that hangs), logs/. collect/ holds the collector's run
on the finished scan tests and the partial tables it replaced.
