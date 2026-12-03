# stage3/lab/ladder: the free-form resolution, built (2026-11-04)

The method of card 5.8 of bootstrap/STAGE3-REVAMP-2026-11-03.md as ruled on
2026-11-04: the ladder of trial pitches in the order of the lock's own
coarse sweep, with the quick refusal, no estimator, no dpi. It was built
here as a harness copy, read on scans, priced by hand, then landed in
stage3/c_readable.py, generated and converged. These files feed the card's
block "Built 2026-11-04". Run from the worktree root with `PYTHONPATH=src:.`;
each docstring has its command line. The records are under
bootstrap/build/stage3-revamp/ladder/ (gitignored).

| file | what it is or measures | records |
|---|---|---|
| c_ladder.py | the harness copy: a header comment (37 lines, not part of the reader), then c_readable.py with the change; its body is c_readable.py as landed | — |
| c_ladder.diff | the change against c_readable.py of 2026-11-03: 16 hunks, −46 / +62 lines | — |
| check_ladder.py | scan-free checks: the copy compiled behind b.py[:S2], the change confined by ast, a simulated provenance step (g), main() driven with a stand-in, the ranker on a synthetic page | check.json, synthetic/, g/, ranker-smoke.pgm |
| price_ladder.py | the coded price by hand: the hunks carried into c.py's minified text, cm2 under the upper b.py | price.json, c_ladder.min.py, c_ladder.min-named.py |
| scan_ladder.py | the scan tests: 25 images (nine real scans, 16 renders) read by the copy with no dpi, per-stage wall and process times | runs/scan.jsonl, logs/scan-run.log |
| collect_scan.py | the scan tests beside the reader as it stands and the lab's ladders | scan.json, scan_tables.md |

The landing and the convergence were run by scripts kept beside their
records, not here: landing.json and landing/ (the before-copies, diffs and
the free variant's material checks), convergence.json and conv/ (step.py,
which runs and times each step; collect.py; price_gen.py, the generator's
price; snap_chain.py, the chain's before and after), logs/.
