# scale_tolerance: one capture decoded at a ladder of declared dpi

A measurement, not an experiment. The owner, 2026-11-14: "you can do the
measurements on available contents in scratch and ~/src/evidence ... to
prepare for the better mapping changes, the discontinuity handlings, and
the scale free work that will come later." And: "measurements you do are
not experiments. they are ... measurements."

One of his prints came out at 97.87 % of its size; another was printed at
90 % and decodes only when its scan is declared as 540 dpi instead of 600.
The receiver takes the scan resolution as declared (`--dpi`) and builds
its level ladder, its region frames and its window plan from the declared
pitch. Before any work on a receiver that does not need the declared
scale to be right, the record needs to say how far off the declared dpi
may be today, and what breaks first. This tool decodes one capture at a
ladder of declared dpi and lays the decodes side by side.

## Files

- `run.py`: `decode` derives one case per declared dpi from a case of
  `measure/mapping_ab/cases.json` and runs them through mapping_ab's own
  decode loop.
- `summarise.py`: one row per derived case under a label; a plain table
  and a JSON.
- `src/holo/receiver/tests/test_h3_scale_tolerance.py`: the derived cases,
  their argv, the refusals and the summary on three tiny hand-made run
  folders (fast lane, no decode).

## How to run

From the worktree, with the project's interpreter; the tree is one that
`measure.mapping_ab.run export` made:

    cd <repo>
    PY=env/bin/python
    mkdir -p scratch/mapping/ab/logs
    PYTHONPATH=src:. $PY -m measure.scale_tolerance.run decode \
        --tree scratch/mapping/ab/trees/4f8927dc --label scale-4f8927dc \
        --case k-stage4-100pct-600 --dpi 600 597 594 \
        > scratch/mapping/ab/logs/scale-4f8927dc.log 2>&1
    PYTHONPATH=src:. $PY -m measure.scale_tolerance.summarise scale-4f8927dc

`--case` names a case with exactly one capture; a case with more is
refused. Each `--dpi D` derives a case: the same capture, sha256,
arguments and expected payload, the capture's dpi replaced by D, and the
name `CASE@D`, D written as a whole number (594) or as the shortest
decimal that reads back as the same number (594.5). `--force` declares
with `--dpi-force` in place of `--dpi` (the survey then votes no pitch
and works at the declared one) and names the case `CASE@D-force`.
`--workers N` (default 8; 1 is the receiver's deterministic run) and
`--timeout-min M` are passed to the loop. The timeout's default is 6
minutes at eight workers and grows in proportion as the workers shrink,
48 minutes at one: the one-worker decodes of the stage-4 K page took 364
to 373 s when they closed, so a fixed 6 minutes would stop every one of
them just before its close. A declared dpi too far off may never close;
at the timeout the decode gets SIGINT and the receiver writes what it
has (SIGKILL after a 180 s drain).

The loop is mapping_ab's (its README says what it does): the lock on
`scratch/mapping/ab/.lock`, the process check before each decode (it
starts nothing beside a receiver decode or an analyzer pass it did not
start), the captures' size and sha256, the run record `ab-run.json`, the
folder `scratch/mapping/ab/LABEL/CASE@D/`. A derived case whose
`ab-run.json` exists is skipped, so a ladder grows under one label by
running `decode` again with more dpi. Before the loop starts, `decode`
adds the derived names to `scratch/mapping/ab/LABEL/ladder.json`, so a
declared dpi whose decode never started (the loop stopped at the lock or
at the process check) still shows in the summary.

`summarise LABEL [--case CASE]` lists every derived case under the label
(of one base case with `--case`), sorted by base case and declared dpi,
prints the table and writes `scale_tolerance.json`
(`scale_tolerance-CASE.json` with `--case`) under
`scratch/mapping/ab/LABEL/`. It exits 0 either way: it measures, it does
not gate.

## The columns

One line per derived case:

- `dpi`, `% base`: the declared dpi and its ratio to the base case's dpi
  in percent.
- `exit`: the decode's exit code, from `ab-run.json`.
- `status`, `certs`: `run_done` of the receiver's `report.json`.
- `payload`: `expected` when the payload's sha256 is the base case's
  expected one.
- `places`: the Placement facts of `facts.npz`.
- `survey px`: the pitch the survey voted, in native px per cell: the
  `pitch_px` of SurveyDone's regions, which is the median measured pitch
  of the components whose measurement snapped to the voted pitch class.
  Each measurement is an FFT bin of a 2048 px window with no step finer
  than the bin (2048/682 = 3.00293 at 3 ppc, 2048/756 = 2.70899 at 2.7),
  so the number moves in steps of about p^2/2048, 0.15 % at 3 ppc, close
  to the ladder's smallest step of 1/600. It measures the capture, not
  the declaration, and should stay nearly constant across a ladder; the
  fine number is `affine px`.
  `-` when the survey voted none (a tie, no snap within 4 %, a vote finer
  than the format row, or `--dpi-force`): it then works at the declared
  pitch and no measured pitch is in the run folder; the cause is on the
  case's `survey:` line, from SurveyPitchFallback. A vote coarser than
  the format row refuses the run; its row shows the exit code and no
  status.
- `decl px`: the declared pitch, the native ppc (the last entry of
  CaptureOpen's `levels_ppc`, declared dpi times the format's pitch).
- `affine px`, `aff/decl`: the median over the placements of the native
  affine's pitch (the mean of the two column norms of its 2 x 2, native
  px per page cell) and its ratio to the declared pitch. Above 1, the
  scan's cells are larger in pixels than the declaration says. The base
  cases are already off: the 100 % print at 600 reads 1.00226 and the
  90 % print declared at 540 reads 1.00456. So `% base` is not centred on
  the capture's own scale, and `aff/decl` is the better axis to read the
  ladder on.
- `wall s`, `cpu s`: wall time and process cpu of the decode.
- `stopped`: whether the timeout stopped it.

Below the table, per case: placements per level index, each with its
scale (the native ppc over the level's ppc); placements per route; the
WindowSettled events by state, which say how placement failed in the
windows that settled without one; what the survey's pitch rests on; and
what the run folder lacks. Two gates are the likely first to break: the
survey snaps a measured pitch to a format pitch only within 4 %
(`C_SNAP_TOLERANCE` in lib/pitch_line.py), and the window fit refuses
a pitch more than 6 % off the window's pitch prior (`PITCH_TOLERANCE` in
plugins/pose.py), which shows as `pose_refused`. The receiver writes `report.json`,
`events.jsonl` and `facts.npz` only when it finishes, so a decode that
raised (a survey vote coarser than the format row, for one) leaves none
of them; its detail then carries the last line the decode printed to
`decode.log`. A derived case without `ab-run.json` is listed as `not
run`: not yet run, never started (named in `ladder.json`, no folder), or
interrupted (a folder without the record, which mapping_ab's loop
refuses until it is moved away by hand).

## Suggested ladders

Not run yet. Case `k-stage4-100pct-600`, the 100 % print at its own
600 dpi, from 600 down and up:

    --dpi 600 599 598 597 596 594 591 588 582 570 540 \
          601 602 603 604 606 609 612 618 630 660

Case `k-stage4-90pct-540`, the 90 % print declared at 540, at the same
ratios:

    --dpi 540 539.1 538.2 537.3 536.4 534.6 531.9 529.2 523.8 513 486 \
          540.9 541.8 542.7 543.6 545.4 548.1 550.8 556.2 567 594

## Cost

One decode at a time. The K page of the stage-4 cases takes about 35 s at
eight workers when it closes; a decode that does not close runs to the
timeout, 6 minutes, plus up to 180 s of drain. A ladder of 21 declared
dpi therefore takes between about 12 minutes and, if none closed, about
3.2 hours. At one worker a decode that closes takes about ten times as
long, about 6 minutes, and one that does not runs 48 minutes plus
the drain, so a ladder of 21 takes between about 2.2 hours and, if
none closed, about 18 hours. Disk: about 65 MB per decode under
`scratch/mapping/ab/LABEL/` (the run folders hold the decimation pyramids).

## Results

One entry per run, newest last.

### 2026-11-14, the two stage-4 K captures (f9c87511)

Cases `k-stage4-100pct-600` and `k-stage4-90pct-540`, label
`scale-f9c87511`, eight workers, a timeout of 3 minutes. The tree is the
one with the exact scale in placement. "True ppc at the coarse level"
is the page's own pitch (the median of the placements' native affines)
over the coarse level's scale, which is half the declared ppc.

The page printed at 100 %, read at 600 dpi. Its own pitch is 3.006
native px per cell (the survey measures 3.0029, one bin of its
transform), 0.2 % more than a declaration of 600 dpi says:

| declared dpi | of the base | outcome | certificates | placements: coarse level / native level | true ppc at the coarse level | survey | cpu |
|---|---|---|---|---|---|---|---|
| 570 | 95.00 % | refused by the survey, exit 1 | | | 2.110 | voted another pitch class | 5 s |
| 573 | 95.50 % | refused by the survey, exit 1 | | | 2.099 | voted another pitch class | 4 s |
| 576 | 96.00 % | refused by the survey, exit 1 | | | 2.088 | voted another pitch class | 4 s |
| 579 | 96.50 % | verified | 771 | 133 / 0 | 2.077 | no vote | 81 s |
| 582 | 97.00 % | verified | 767 | 137 / 0 | 2.066 | no vote | 102 s |
| 588 | 98.00 % | verified | 768 | 134 / 0 | 2.045 | no vote | 87 s |
| 591 | 98.50 % | verified | 773 | 135 / 0 | 2.035 | no vote | 87 s |
| 594 | 99.00 % | verified | 768 | 132 / 0 | 2.024 | no vote | 81 s |
| 596 | 99.33 % | verified | 773 | 135 / 0 | 2.018 | voted | 86 s |
| 598 | 99.67 % | verified | 768 | 132 / 16 | 2.011 | voted | 107 s |
| 600 | 100.00 % | verified | 771 | 124 / 56 | 2.004 | voted | 181 s |
| 602 | 100.33 % | verified | 768 | 100 / 109 | 1.998 | voted | 232 s |
| 604 | 100.67 % | verified | 770 | 15 / 133 | 1.991 | voted | 160 s |
| 606 | 101.00 % | verified | 772 | 0 / 131 | 1.984 | voted | 139 s |
| 609 | 101.50 % | verified | 771 | 0 / 131 | 1.975 | voted | 146 s |
| 612 | 102.00 % | verified | 769 | 0 / 130 | 1.965 | voted | 135 s |
| 618 | 103.00 % | verified | 770 | 0 / 128 | 1.946 | voted | 125 s |
| 630 | 105.00 % | verified | 768 | 0 / 127 | 1.909 | no vote | 121 s |
| 636 | 106.00 % | verified | 770 | 0 / 121 | 1.891 | no vote | 115 s |
| 642 | 107.00 % | open, stopped at the timeout | 0 | 0 / 0 | 1.873 | no vote | 1255 s |
| 648 | 108.00 % | open, stopped at the timeout | 0 | 0 / 0 | 1.856 | no vote | 1308 s |
| 660 | 110.00 % | open, stopped at the timeout | 0 | 0 / 0 | 1.822 | no vote | 1389 s |

The page printed at 90 %, read at 600 dpi and declared as 540. Its own
pitch is 2.712 native px per cell, 0.45 % more than the declaration
says:

| declared dpi | of the base | outcome | certificates | placements: coarse level / native level | true ppc at the coarse level | survey | cpu |
|---|---|---|---|---|---|---|---|
| 513 | 95.00 % | open | 673 | 125 / 81 | 2.115 | no vote | 225 s |
| 518.4 | 96.00 % | verified | 770 | 146 / 0 | 2.093 | no vote | 98 s |
| 523.8 | 97.00 % | verified | 770 | 137 / 0 | 2.071 | voted | 89 s |
| 529.2 | 98.00 % | verified | 767 | 130 / 0 | 2.050 | voted | 77 s |
| 534.6 | 99.00 % | verified | 771 | 131 / 0 | 2.029 | voted | 83 s |
| 537.3 | 99.50 % | verified | 767 | 133 / 0 | 2.019 | voted | 79 s |
| 540 | 100.00 % | verified | 770 | 125 / 45 | 2.009 | voted | 120 s |
| 542.7 | 100.50 % | verified | 773 | 102 / 98 | 1.999 | voted | 211 s |
| 545.4 | 101.00 % | verified | 773 | 9 / 129 | 1.989 | voted | 159 s |
| 550.8 | 102.00 % | verified | 768 | 0 / 126 | 1.970 | voted | 137 s |
| 556.2 | 103.00 % | verified | 772 | 0 / 127 | 1.950 | voted | 145 s |
| 567 | 105.00 % | verified | 772 | 0 / 128 | 1.913 | no vote | 142 s |
| 577.8 | 107.00 % | open, stopped at the timeout | 15 | 0 / 2 | 1.878 | no vote | 1076 s |

How to read them:

- The declaration may be wrong by about -3.5 % to +6 % and the page
  still verifies with the expected payload: 579 to 636 dpi on the first
  page, 518 to 567 on the second. Inside that window every placement
  finds the page's own pitch whatever was declared (the median is 3.006
  to 3.010 px on the first page and 2.709 to 2.714 px on the second), so
  the window fit sets the geometry, not the declaration.
- The two ends fail differently. Below, it is the survey: its measured
  pitch must snap to the declared class within 4 %
  (`lib/pitch_line.C_SNAP_TOLERANCE`). On the first page a declaration
  of 576 or less is refused in 4 s, with a message that names another
  class: "survey of capture ad4b736be95d voted printed pitch 1/150 in,
  but the declared format row is 1/200 in". On the second page a
  declaration of 513 is not refused; the survey votes nothing there,
  placement works at both levels, and the decode stays open at 673
  certificates. Above, it is the pose's pitch gate, 6 %
  (`pose.PITCH_TOLERANCE`): at +7 % and more nothing places (0 to 2
  windows), the decode never closes, and it burns cpu until it is
  stopped (1,076 to 1,389 s in the 3 minutes it was given). The survey
  had measured the true pitch in every one of those runs.
- What the declaration decides inside the window is the ladder. The
  coarse level is built at 2 ppc of the DECLARED pitch, so its true ppc
  is 2 times the true pitch over the declared one. On both pages, where
  that is 2.018 or more the coarse level carries the whole decode (130
  to 146 placements there, none at the native level) and the decode is
  at its cheapest, 77 to 102 s of cpu; where it is 1.991 or less the
  coarse level is dead or nearly so and the native level carries the
  decode in 115 to 160 s; between 2.011 and 1.998 both levels work and
  the decode costs most, up to 232 s. With the nominal declaration the
  two captures sit at 2.004 and 2.009, at the edge of that band.
- So the 2 ppc level lies on the sampling limit of the cells, two
  pixels per cell, and a difference of one per cent in the print's or
  the scan's size decides whether that level is the cheapest way through
  the page or dead weight. That is also what the scale fix's measurement
  found on these two captures (`measure/mapping_ab/README.md`): the
  coarse level came alive on the wrong side of its best.

These are facts for the work on a receiver that does not need the
declared scale to be right, and for the ladder's lowest level
(`lib/decimate.MINIMUM_PPC`); nothing is changed here. The cpu figures
are the decode's own process time; other work ran on the machine, so
wall times are not given.
