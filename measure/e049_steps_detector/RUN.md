# measure/e049_steps_detector: the run of 2026-11-22

From the worktree root `<repo>`,
HEAD 1044d9f0, the tree clean but for this folder; the venv python
`env/bin/python` (free-threading 3.15), `PYTHONPATH=src:.`. Times are the
logs' and the run files'; everything under `scratch/e049-steps-detector/`. The machine: 10 cores,
64 GiB; at 15:31 another session's five worker processes were running and were gone by 15:34.

| when | what | command | wall |
|---|---|---|---|
| 15:34:08 to 15:39:49 | the port on 2400-p7 alone (beside the mean-of-three reproduction) | `env/bin/python -m measure.e049_steps_detector.run_port --set p7 --procs 1 --label p7 > scratch/e049-steps-detector/logs/run_port-p7.log` | 341 s |
| 15:34:40 to 15:37:22 | blind.py, mean of three, 2400-p7, 4 workers | `measure/e049_steps_detector/run_mean3.sh scratch/e049-steps-detector/mean3-repro 2400-7 > scratch/e049-steps-detector/logs/mean3-repro.log` | 162 s |
| 15:39:50 | the two checks | `env/bin/python -m measure.e049_steps_detector.check_lists mean3`; `... check_lists p7` | seconds |
| 15:37:57 to 16:11:17 | blind.py, mean of three, the other twelve scans, one after another, 4 workers each | `measure/e049_steps_detector/run_mean3.sh scratch/e049-steps-detector/mean3 2400-2 2400-3 2400-4 2400-5 2400-6 1200-1 1200-2 1200-3 1200-4 1200-5 1200-6 1200-7 > scratch/e049-steps-detector/logs/mean3-12.log` | 2,000 s |
| 15:40:31 to 16:09:35 | the port on the 13 other untouched scans, the 14 twins and the 6 ab captures, 4 processes at once, largest first | `env/bin/python -m measure.e049_steps_detector.run_port --names <the 33 names of captures.py's untouched, twins and ab sets but 2400-p7> --procs 4 --label main > scratch/e049-steps-detector/logs/run_port-main.log` | 1,744 s |
| 16:09:49 to 16:11:24 | the port on cmy-e048-d-2400-1 again | `env/bin/python -m measure.e049_steps_detector.run_port --names cmy-e048-d-2400-1 --procs 1 --label rerun-shear > scratch/e049-steps-detector/logs/run_port-rerun-shear.log` | 95 s |
| 16:11 to 16:16 | the agreement check, the scores, the tables | `env/bin/python -m measure.e049_steps_detector.check_lists agree`; `env/bin/python -m measure.e049_steps_detector.score --procs 4` (140 runs, 12 s); `env/bin/python -m measure.e049_steps_detector.tables --readme` | under a minute |
| after the refutation, the same day | the twins' findings mapped back (R5c), the tables again | `env/bin/python -m measure.e049_steps_detector.twin_sites` (reads the lists and the lab's lists and sidecars; 23 s); `env/bin/python -m measure.e049_steps_detector.tables`; `... tables --readme` | under a minute |

The measurement's wall from the first launch to the tables: 15:34 to 16:16, 42 minutes. No
capture reached the 15-minute cap (R9).

Incidents:

- The first launch of the main set (15:40:10) failed at once: zsh passed the 33 names as one
  argument (KeyError, nothing ran); relaunched at 15:40:31 with the list split.
- cmy-e048-d-2400-1 failed in the main set after 30 s: its columns take the pass-1 shear
  (`run_bands(..., shear=True)`), and the timing wrapper copied from run_p7.py passed no keyword
  arguments (TypeError; page 7 takes the straight path, so run_p7.py never met it). The wrapper
  now passes them through and names the sheared stage in `band_stage_s`; the capture was run again
  alone (the first log kept as `logs/port-cmy-e048-d-2400-1.first-TypeError.log`). Every other
  capture ran with the first wrapper, which only times; a capture that reached the shear would
  have failed the same way, and none other did.
- check_lists.py's p7 rule first named the timing keys one by one and missed `timing.band_stage_s`,
  which the det-final2 list does not carry; the rule now accepts any `timing.*` key, `runtime_s` and
  `scan`, and the comparison itself did not change (C1).
- check_lists.py's agree check first counted blind.py's row-axis fixed-position lines
  (`unclassified.rows`) as a difference where the port writes them as `joints_rows` by
  construction; they are now taken out and their counts compared (R4's note).
- score_steps.py returned 1 on six port-vs-lab spacing runs: its `--against-compare` found
  differences, all on the rows axis (C2): score_steps reads the port's row joints, compare.py does
  not.
