# stage3/lab/dpi: the free-form resolution's experiments (2026-11-03/04)

The experiments of card 5.8 of bootstrap/STAGE3-REVAMP-2026-11-03.md, in
three rounds, each feeding one measured block of the card. Every reader run
loads bootstrap/stage3/c_readable.py, or a harness copy of it, as b.py
writes c.py: the chain build's slice build/sheets/stage1/upper/b.py[:S2] in
front, one namespace (runs.py's load_ns, which the later rounds import);
nothing in stage3/ is edited. Each script's docstring has its command line;
run from the worktree root with `PYTHONPATH=src:.`. The records are under
bootstrap/build/stage3-revamp/dpi/ (gitignored). The ladder that was built
from them is in ../ladder/, and the edge estimate in front of it (e1min.py's
form, 2026-11-04) in ../estimate/.

## The first round (this folder)

Feeds "Measured 2026-11-03 and 04, the first round of the experiments".
Records in build/stage3-revamp/dpi/.

| script | what it measures | records |
|---|---|---|
| material.py | renders and distortions of stage-4 page 1, with the truth | material/*.pgm, truth.json, manifest.txt (renders in base/) |
| material2.py | the area-averaged renders, the blur, crop and angle sweeps | material/, truth.json |
| pitch.py | the estimators: the edge estimate (pure Python) and holo3's survey in miniature (numpy); imported, not run | — |
| estimates.py | both estimators on every image | estimates.json (estimates-v1 to v6: the rule's revisions) |
| e1min.py, e1mini.py, e1mini_nomul.py | the edge estimate as it would stand in c.py, readable and hand-minified | — |
| e1check.py | the compact forms against the edge estimate, timed; its size knobs | e1check.json |
| cm2cost.py | the edge estimate's coded price on the R2 pages | cm2cost.json |
| runs.py | the ladder of 22 rungs from 2.5 px, the lock from a seed, the decode to the volume; load_ns() and read_one() | runs/ladder.jsonl, runs/seed.jsonl |
| ladder2.py | the rungs below 2.5 px, and the reader's full flow per rung | runs/ladder_low.jsonl, runs/ladder_full.jsonl |
| extras.py | page 2 alone to the volume; why the failing crops place nothing | extras.json |
| collect.py | the collector of the round | lock.json, decode.json, tables.md |
| status.py | progress of runs.py | — |
| diag_lock.py | what in the lock limits an image, candidate by candidate | logs/diag__IMAGE.json |
| c_incremental.py, c_incremental_r2.py | harness copies with the local lattice, radius 3 and 2 | — |
| proto_material.py | stronger keystones and warps, and their page 2 | proto_material/, proto_truth.json |
| proto_run.py, proto_report.py | the local lattice against the reader as it stands | proto.json |
| proto_price.py, proto_min_run.py | the local lattice's coded price, and its minified form run | proto_price/ |

## round2/

Feeds "Measured 2026-11-04, the second round of the experiments". Records
in build/stage3-revamp/dpi/round2/.

| script | what it measures | records |
|---|---|---|
| harness.py | the shared harness: load with exact substitutions (the wider angle search, the refusal rules), instrument() for per-stage times; not run | — |
| trough.py, trough_readable.py, trough_mini.py | the signed-gradient trough, readable and minified, and the confidences of both estimates | trough.json, confidence.json |
| trough_price.py | the trough's coded price | trough_price.json |
| ranker.py | the reader's phase score as a coarse ranker of the rungs | ranker.json, ranker_scores.jsonl, ranker_py.jsonl |
| capture.py | the lock's capture range from an offset seed, and the ladder's midpoints | capture.json, capture.jsonl, capture_tables.md, crops.json |
| anatomy.py | where the time goes when the reader fails, per variant | runs/, collected by collect.py |
| angle.py, angle_material.py | the angle limit, 11 to 20 degrees | angle.json (via collect.py), material/ |
| rf_material.py, rf_harness.py, refusals.py | the refusal pages (blank, noise, text, photograph), their estimates and reads | refusals.json, truth_rf.json |
| footprint.py | the footprint rule for crops, and the floor of one | footprint.json, footprint_tables.md, fp_price.json, fp_minrun.json |
| price.py | the coded price of the wider angle search and the refusal rules | anatomy_price.json |
| collect.py | the collector of the anatomy, angle and refusal records | anatomy.json, anatomy_tables.md, angle.json, refusal_rule.json |
| area400.py, area400_probe.py | why the area-averaged 400 dpi render fails | area400.json |
| material_p2.py | page 2 distorted as page 1, for the warps and the two-axis keystone | material/, ll2_truth.json |
| c_incremental_guard.py, c_incremental_guard_r2.py | harness copies with the guard, radius 3 and 2 | — |
| proto2_run.py, proto2_price.py, proto2_collect.py | the local lattice at radius 2 and the guard against the reader, their prices | proto2.json, proto2_price.json, proto2_tables.md |
| min_run.py | a hand-minified form run as b.py writes it | ll2_price/ |

## real/

Feeds "Measured 2026-11-04, the real scans of the stand-in prints". The 20
flatbed scans are read in place under scratch/ in the main checkout, never
written. Records in build/stage3-revamp/dpi/real/, the round's text in its
RESULTS.md, every table in tables.md.

| script | what it measures | records |
|---|---|---|
| truth_real.py | the catalogue of the scans, their sha256 checked, the baselines of 23 and 26 October | truth.json, catalogue.md |
| seeds_real.py | the seeds (edge estimate, trough, survey) and the phase ranker on every scan | seeds.jsonl, seeds.json |
| reads_real.py, collect_reads.py | the reader as it stands, at the scan's dpi, seeded, and with no dpi | runs/reads.jsonl, reads.json |
| ladder_real.py | the first round's 22-rung ladder on seven scans | runs/ladder.jsonl |
| variants_real.py | the quick refusal and the wider angle search | runs/variants.jsonl |
| collect_ladder.py | the ladder's and the variants' summaries | ladder.json, variants.json |
| proto_real.py | the local lattice and the guard against the reader | runs/proto.jsonl |
| volume_real.py | print d's 26 October volume through c.py's own main() | volume.json, volume_run/ |
| collect_proto.py | the lattice readers and the volume, collected | proto.json |
| tables_real.py | the full tables from the records only | tables.md |
