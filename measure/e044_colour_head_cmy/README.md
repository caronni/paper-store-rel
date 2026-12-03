# measure/e044_colour_head_cmy — the colour head's two changes on the cmy family: sheets A and B of experiment 044 (2026-11-22)

The owner's go of 2026-11-22: "give me the sheet b command line for the machine 5 terminal ... and you
should go and do the measurements that we are doing this for?".

## The question

The colour head's two changes of 2026-11-22, the growth rule (8369e379; CMY-DESIGN §2.7, amended
2026-11-22) and the two-pass context fit (dd907e6c; the same section's note), are on main since
8efe4c74. Both were qualified on page 7 of experiment 049, a cmy8 page
(`measure/e049_colour_head_qual/`). The cmy family's head runs through the same code
(`finish_region_stack`, `growth_owed`), unmeasured on cmy paper until now.

This measurement reads today's decodes of sheets A and B against their October records. It can
decide whether today's main reads the cmy sheets to the same VERIFIED payload, whether the growth
rule fires on a cmy lane (how often, at what lane sizes, at what cpu), and whether the certificates
move, in total, by stream, by tile column and by band of tile rows.

What it cannot decide: what the two changes contribute to cpu or wall. The October runs are on trees
of 2026-10-12 (6e8a61d0 for sheet A, 2abb8316 for sheet B), six weeks behind main. Those six weeks
carry other receiver changes. The October runs are also on other machines with other worker counts.
Today's sheet B run was also steered by the operator: nine PluginSwitched events, cause `operator`,
the owner's clicks on the diag pane (`src/holo/receiver/operator.py`), that parked and re-seated
rows (tables_B.md §9); sheet A's records carry none. So sheet A's cpu and wall carry the tree, the
machine, the workers and `--max-pages`; sheet B's the tree, the machine, the workers and the
operator's switches; VERIFIED and the payload sha carry none of them. The control that isolates the two changes, sheet A on machine 5 from an export of fbcc2870's src
(whose src equals aeb70b03's, the tree before the two changes), is not run.

## The material

Four run records, copied read-only into `scratch/e044-cmy/` (RUN.md has the sources). Each folder
holds `events.jsonl`, `report.json`, `argv`, `tree` and `decode.log`. The copies went with the
worktree; `runs/` holds each record's small products (`argv`, `tree`, `report.json`, `decode.log`)
and `PROVENANCE.tsv` the size and sha256 of its `events.jsonl` and `facts.npz` on the shares.

| record | sheet | captures | machine | workers | tree | launched | wall to VERIFIED |
|---|---|---|---|---|---|---|---|
| `ctxfit-A` | A, c2-cmy-r0775x0700@53x37 | one, 2400 dpi | machine 5 | 18 | main at 8efe4c74 (`release-1-190-g8efe4c74`) | 2026-11-22 22:20:27 (argv mtime on machine 5 share; the copies carry the copy time) | 13 min 52 s (report.json 22:34:19 on the share) |
| `M2` | A, the same capture `2fd8430b…` | one, 2400 dpi | machine 1 | 8 | 6e8a61d0 (`pre-v1-v2-deletion-449`) | 2026-10-12 11:49:09 | 70 min (closed 12:58; 044.4) |
| `ctxfit-B` | B, c3-cmy-r0850@35x24 | both, 2400 dpi, `--complete` | machine 5 | 18 | main at 8efe4c74 (`release-1-190-g8efe4c74`) | 2026-11-22 22:48:33 (argv mtime on machine 5 share) | 13 min 54 s (report.json 23:02:27 on the share), the rows the operator parked included (tables_B.md §9) |
| `M3` | B, the same two captures | both, 2400 dpi, `--complete` | machine 4 | 14 | 2abb8316 (`pre-v1-v2-deletion-460`) | 2026-10-12 14:17 (argv mtime on machine 4 share; 044.6: launched 14:18) | about 24 min (report.json 14:41 on machine 4 share; 044.6: the payload written 14:41) |

The command lines are each folder's `argv`. Beside the tree, ctxfit-A carries `--max-pages 1` and M2
does not (its log: "133 possible" pages, against "1 possible"); its effect on placement work is not
measured. The cmy streams are the two label streams hi and lo; a certificate is a (tile, stream)
pair, a tile-stream; sheet A has 1,961 tiles, 3,922 tile-streams.

## The method

`compare_cmy.py` reads each record's `events.jsonl` once, standard library only, and prints
`tables_A.md` and `tables_B.md` (the command is each file's first line): §1 the headline; §2
certificates, cpu and jobs at placement marks 100 to 900; §3 the same at cumulative cpu marks 500 to
20,000 s; §4 the JobDone sums per plugin, each row checked against `decode.log`'s plugin table; §5
the colour lane, every CalibrateAdopted reason paired by its pool_id with the colour JobDone of its
lane-page (capture, level, page), the pooled context's listed apart, with fires, fits, refit-priced fires and fits, cost, cpu and the lane-page
placements at the fire's end; §6 certified tile-streams by tile column, by the four column groups of
044.4 and by bands of five tile rows; §7 the close; §8 the FieldSolved events (cumulative cpu,
placements, certificates then); §9 the PluginSwitched events (cumulative cpu, placements,
certificates, jobs, what is off after the switch) and the certificates per plugin minted between
switches.

Certificates count the first certification of a tile-stream; repeats are counted apart (3 on
ctxfit-A, 11 on M2, 88 on ctxfit-B, 37 on M3). A colour fire is a growth fit when its reason ends in `_growth`, a refit when
priced at 160 or more, otherwise a first fit or an assembly (the pairing and the cost classes of
`measure/e049_colour_head_qual/compare.py`). Every number below names its source; sums and ratios
are arithmetic on the tables.

## Results, sheet A

### The headline (tables_A.md §1, §7; decode.log)

| | ctxfit-A (today) | M2 (October) |
|---|---|---|
| RunDone; payload | verified; 1,123,545 B, sha256 `8682fe0a85cdb83e…` | verified; the same bytes, the same sha256 |
| certified hi / lo / total; attempted, not certified (decode.log) | 1,452 / 1,689 / 3,141; 781 | 1,458 / 1,677 / 3,135; 787 |
| placements, accepted; tiles with both streams | 922, 922; 1,451 | 922, 922; 1,458 |
| jobs; cpu s; workers, wall | 30,855; 5,115.9; 18, 13 min 52 s | 66,347; 22,058.4; 8, 70 min |
| page field (decode.log) | M 1.00 ± 2.34, Y 1.36 ± 2.29 dots, support 71 %, rev 1242, 18 passes | the same means and support, rev 1222, 18 passes |
| queued at the close (decode.log) | 15,379, of them `tiles.retry` 10,461 | 4,004, no `tiles.retry` |

Both runs close verified at their first non-open CloseCheck, with 3,141 and 3,135 certified against
K 2,950 (decode.log; the CloseCheck's k_total). Today's run certifies 6 tile-streams more: 6 fewer
on hi, 12 more on lo. It uses 23 % of the October cpu and 47 % of its jobs. The page field solved
twice on both runs (two FieldSolved events each), to the same means.

### At equal placements and at equal cpu (tables_A.md §2, §3)

| placements | ctxfit-A certs, cpu s | M2 certs, cpu s | | cpu s | ctxfit-A certs (placed) | M2 certs (placed) |
|---|---|---|---|---|---|---|
| 100 | 0, 28 | 29, 958 | | 500 | 169 (523) | 0 (13) |
| 300 | 12, 77 | 71, 1,779 | | 1,000 | 212 (922) | 31 (108) |
| 500 | 169, 493 | 81, 2,673 | | 2,000 | 567 (922) | 73 (348) |
| 900 | 211, 876 | 203, 4,390 | | 3,000 | 1,713 (922) | 97 (578) |
| 922, at the last placement | 211, 899 | 203, 4,500 | | 4,000 | 2,447 (922) | 177 (809) |
| end of run | 3,141, 5,116 | 3,135, 22,058 | | 5,000 | 3,118 (922) | 226 (922) |
| | | | | 20,000 | | 3,068 (922) |

Today's run places all 922 windows in its first 900 cpu-s, M2 by 4,500 (4,390 cpu-s at placement
900). Below 400 placements today's run trails because it has done almost no tile work yet (77 cpu-s
at 300 against 1,779): this axis shows today's tree placing first. At equal cpu today's run leads at
every mark: at 5,000 cpu-s it has 3,118 certificates; M2 reaches 3,068 at 20,000. Neither axis
isolates the head; both carry the tree, the machine, the workers and `--max-pages`.

### By plugin (tables_A.md §4, every row equal to decode.log's table)

| plugin | ctxfit-A jobs / cpu s / certs | M2 jobs / cpu s / certs |
|---|---|---|
| color | 65 / 168.0 / 0 | 258 / 161.2 / 0 |
| place | 2,040 / 151.3 / 0 | 2,130 / 804.5 / 0 |
| refine.color | 7,613 / 1,375.1 / 0 | 11,432 / 2,887.0 / 0 |
| tiles.local | 2,732 / 1,877.1 / 2,889 | 9,175 / 11,734.5 / 2,875 |
| tiles.scan | 16,768 / 1,323.2 / 194 | 15,899 / 1,783.4 / 182 |
| tiles.cond | 1,632 / 163.7 / 58 | 1,873 / 282.9 / 75 |
| tiles.retry | not run | 25,575 / 4,304.2 / 3 |
| fields, fields.collect, survey | 5 / 57.5 / 0 | 5 / 100.7 / 0 |

Of the 16,942 cpu-s between the runs, `tiles.local` accounts for 9,857, `tiles.retry` for 4,304,
`refine.color` for 1,512, `place` for 653. `tiles.local` certifies about the same (2,889 against
2,875) with 30 % of the jobs at 0.69 cpu-s a job against 1.28. The colour lane is the one plugin
that costs more today, by 6.8 cpu-s. None of these deltas is attributable to the two changes: the
tree, the machine, the workers and `--max-pages` differ. Neither record carries a PluginSwitched event (tables_A.md §9).

### The colour lane (tables_A.md §5)

| lane (level) | ctxfit-A: first fit (lane-page placements at the fire's end, cpu s) | ctxfit-A: growth fits, the same count (cpu s) | ctxfit-A: refit-priced fit, 160 + 2 × level (cost, cpu s, at cum cpu) | M2: first fit | M2: refit-priced fit |
|---|---|---|---|---|---|
| 0 | 3, 0.08 | 50 (0.20), 262 (1.92), 262 (11.99) | 160, 17.45, at 1,142 | 7, 0.18 | 160, 22.17, at 4,597 |
| 1 | 13, 0.11 | 19 (0.55), 46 (1.83), 95 (4.55), 189 (9.42) | 162, 21.07, at 1,164 | 8, 0.23 | 162, 31.19, at 4,642 |
| 2 | 11, 0.83 | 43 (2.21), 79 (4.54), 163 (11.00), 315 (20.90) | 164, 31.85, at 1,309 | 11, 0.73 | 164, 46.34, at 6,356 |

| | ctxfit-A | M2 |
|---|---|---|
| colour fires | 65 | 258 |
| first fits / growth fits / refit-priced fits / assemblies | 3 / 11 / 3 / 48 | 3 / 0 / 3 / 252 |
| growth-fit cpu s | 69.1 | 0 |
| refit-priced fit cpu s | 70.4 | 99.7 |
| colour cpu s, share of the run | 168.0, 3.3 % | 161.2, 0.7 % |

These eleven growth fits are the first on a cmy page: three on lane 0, four each on lanes 1 and 2,
with the lane-page at 19 to 315 placements at the fires' ends (page 7 of e049 had three to six a
lane). Whether each came at a doubling of its basis the record cannot show: the basis
(`color_lane_fit_windows`, the windows the last fit covered) is a store cell with no event, and the
table's count is the lane-page's placements when the fit's job ended, after the fit. Lane 0 shows
the gap: two growth fits at 262, the lane's full count, at 281 and 325 placements in all. The growth
fits cost 0.2 to 20.9 cpu-s each, 69.1 in all. The first fits came at 10, 39 and 566 cumulative
cpu-s today, at 316, 1,659 and 3,060 on M2. The refit-priced fits ran at 1,142 to 1,309 cpu-s today,
before the first field solve at 1,703, so they are the settled refits of the rule; on M2 at 4,597 to
6,356, and lane 2's at 6,356 came after the field solved at 6,230 and 6,287, so whether it was
settled or field-owed the events do not show. The two-pass fit carries no event of its own; its 7 to
17 % cost on a settled refit (e049, Q4 and Q5) is not readable here, since today's refits are
cheaper than M2's on another machine and tree.

### The left band (tables_A.md §6)

| tile columns | ctxfit-A | M2 |
|---|---|---|
| tx 0-5 (044.4: x 4-36 mm) | 229 / 636, 36.0 % | 226 / 636, 35.5 % |
| tx 6-18 (37-107 mm) | 1,262 / 1,378, 91.6 % | 1,258 / 1,378, 91.3 % |
| tx 19-22 (107-129 mm) | 333 / 424, 78.5 % | 321 / 424, 75.7 % |
| tx 23-36 (129-204 mm) | 1,317 / 1,484, 88.7 % | 1,330 / 1,484, 89.6 % |

The left band is where it was: 36.0 % against 35.5 %. Experiment 045 places its cause in the print,
cyan's step at about 33 mm (044.5's dated note); the two changes leave it there. The middle dip (tx
19-22, yellow's step at about 114 mm) gains 12 tile-streams; the right group loses 13. By column the
largest moves are tx 26 (+7), tx 20 (+6), tx 3 and tx 7 (+5 each), tx 25 and tx 35 (-5 each). By
band of five tile rows the two runs differ by at most 15 tile-streams (rows 20-24: 327 against 342;
rows 0-4: 338 against 328).

## Results, sheet B

### The headline (tables_B.md §1, §7; decode.log)

| | ctxfit-B (today) | M3 (October) |
|---|---|---|
| RunDone, payload | verified, 558,886 B, sha256 `3310f2171e2e79ee…` | verified, the same bytes and sha256 |
| certified hi / lo / total (repeats, not counted) | 840 / 840 / 1,680, the whole page (88) | the same (37) |
| placements; jobs; cpu s; workers, wall | 880; 31,786; 8,869.0; 18, 13 min 54 s, the parked rows included (§9) | 1,009; 61,091; 12,660.7; 14, about 24 min (044.6) |
| page field (decode.log); solves (`fields` jobs), `fields.collect` fires and cpu s (§4) | M 1.44 ± 1.75, Y 1.32 ± 1.75 dots, support 100 %, rev 4265, 30 passes; 19, 19 and 689.9 | M 1.42 ± 1.74, Y 1.30 ± 1.74 dots, support 100 %, rev 4771, 30 passes; 10 (044.6: "TEN times"), 11 and 592.1 |
| close (§7, decode.log); conflicts | first CloseCheck deferred (70 placements, 36 cpu-s); VERIFIED, K 1,680 against 1,328; 2 address contradictions, capture `aeeca25cfab0…`, tiles 2,5 and 2,17 | deferred (14, 35); the same; none |

Both argv carry `--max-pages 1` and `--complete`: the close is deferred, every row drains. The pair
differs in the tree, the machine, the workers and the operator's nine switches (§9). On the
contradictions decode.log says "quarantine is not built — the payload is unaffected". Today's run
uses 70 % of the October cpu and 52 % of its jobs. `tiles.local` was parked from 467.6 to 4,239.9
cpu-s (§9): its cpu is 2,733.2 lower, while `tiles.planek` and `tiles.swim`, which minted in the
parked windows, are 2,363.3 higher (§4); `tiles.retry`, never switched, ran 21,625 fewer jobs and
2,574.8 cpu-s less. What the run would cost without the switches is not shown. §6 reads 100.0 % in every tile column and row band on both. §2 and §3:

| placements | ctxfit-B certs, cpu s | M3 certs, cpu s | | cpu s | ctxfit-B certs (placed) | M3 certs (placed) |
|---|---|---|---|---|---|---|
| 100 | 3, 48 | 105, 219 | | 500 | 465 (580) | 257 (227) |
| 300 | 397, 253 | 289, 665 | | 1,000 | 609 (782) | 362 (434) |
| 700 | 588, 763 | 429, 1,699 | | 3,000 | 1,162 (782) | 529 (970) |
| 800 | 1,655, 5,282 | 453, 1,974 | | 5,000 | 1,649 (782) | 584 (970) |
| the last (880; 1,009) | 1,657, 5,469 | 1,667, 11,180 | | 8,000 | 1,675 (880) | 1,485 (970) |

Today's run trails below 300 placements and leads from 300 to 800; at each run's last placement
(880; 1,009) it has 1,657 against 1,667. It leads at every cpu mark. The plateau at 782
placements from the 1,000 to the 5,000 cpu-s mark is `place` switched off, 978.0 to 5,262.5 cpu-s
(§9); the 800-placement row (1,655 at 5,282) comes after the switch back. Both axes carry the tree,
the machine, the workers and the operator's switches.

### By plugin (tables_B.md §4, every row equal to decode.log's table; the colour rows below)

| plugin | ctxfit-B jobs / cpu s / certs | M3 jobs / cpu s / certs |
|---|---|---|
| place; refine.color | 2,513 / 224.1; 890 / 151.8 | 3,717 / 328.0; 7,211 / 1,572.8 |
| tiles.planek; tiles.swim | 1,611 / 2,323.6 / 672; 594 / 1,301.7 / 296 | 426 / 792.1 / 16; 175 / 470.0 / 36 |
| tiles.scan; tiles.cond | 11,841 / 780.8 / 522; 4,397 / 410.1 / 146 | 11,756 / 803.0 / 388; 3,106 / 335.3 / 131 |
| tiles.local; tiles.union; tiles.retry | 416 / 812.1 / 23; 4,162 / 303.5 / 21; 5,036 / 509.7 / 0 | 2,188 / 3,545.3 / 1,034; 5,603 / 471.3 / 64; 26,661 / 3,084.5 / 11 |

The minting moved, `tiles.planek` (672 against 16) and `tiles.local` (23 against 1,034) above all.
It carries the operator's switches as well as the tree; none of it is attributed to the six weeks or
to the two changes. By §9's windows `tiles.planek` mints 661 of its 672 from 2,584 to 4,206 cpu-s,
with `tiles.local`, `tiles.swim`, `place` and `refine.color` off; `tiles.swim` 259 of its 296 from
1,952 to 2,216; `tiles.local` none before 4,240, 23 in all. Of the 3,791.7 cpu-s less, as
differences of §4's sums: `tiles.local` is 2,733.2 cpu-s lower, `tiles.retry` 2,574.8,
`refine.color` 1,421.0; `tiles.planek` is 1,531.5 higher, `tiles.swim` 831.8, the colour lane 558.2,
the pooled context 120.3. All of these rows but `tiles.retry` and the two colour rows were switched
by the operator (§9, cause `operator` on all nine; M3 has none):

| switch | cum cpu s | placements | certified | off after the switch |
|---|---|---|---|---|
| 1 | 467.6 | 549 | 432 | tiles.local, tiles.planek |
| 2 | 978.0 | 782 | 607 | place, tiles.local, tiles.planek |
| 3 | 1,951.9 | 782 | 637 | place, refine.color, tiles.local, tiles.planek |
| 4 | 2,216.0 | 782 | 897 | place, refine.color, tiles.local, tiles.planek, tiles.swim |
| 5 | 2,584.1 | 782 | 904 | place, refine.color, tiles.local, tiles.swim |
| 6 | 4,205.6 | 782 | 1,605 | place, refine.color, tiles.local |
| 7 | 4,239.9 | 782 | 1,608 | place, refine.color |
| 8 | 5,258.4 | 782 | 1,655 | place |
| 9 | 5,262.5 | 782 | 1,655 | none |

Steering a decode by hand on the diag pane is itself a measurement in
`measure/e042_sheet_i_steered/` (the owner's sheet I run of 2026-11-22, recorded for the repricing
discussion; its flips.py places each switch in jobs, cpu-s and certificates). Here the switches are
read as a confound only; a per-segment reading of this record is not made.

### The colour lane (tables_B.md §5)

Refit-priced: 160 + 2 × level and up by 160; §5 gives such fires and such fits apart; this table
gives the fits.

| lane | ctxfit-B first fit: lane-page placements at the fire's end, cpu s, at cum cpu | growth fits: the same count (cpu s) | refit-priced fits, cpu s; assemblies | lane cpu s | M3 first fit: the same count, at cum cpu; refit-priced fits, cpu s; assemblies | M3 lane cpu s |
|---|---|---|---|---|---|---|
| 5dd6…/0 | 1, 0.11, at 22 | 6 (0.16), 6 (0.29), 29 (0.84) | 17, 12.8; 23 | 14.4 | 1, at 23; 5, 3.6; 9 | 4.2 |
| 5dd6…/1 | 10, 0.17, at 25 | 64 (0.61), 94 (3.15), 140 (8.65) | 15, 103.0; 5 | 117.2 | 9, at 25; 5, 41.8; 19 | 47.8 |
| 5dd6…/2 | 19, 0.24, at 114 | 35 (1.46), 51 (3.98), 140 (10.31) | 14, 150.4; 6 | 169.5 | 4, at 25; 5, 57.3; 19 | 64.7 |
| 5dd6…/3 | 14, 2.39, at 287 | 66 (4.78), 103 (10.30), 140 (20.68) | 8, 238.9; 4 | 282.4 | 13, at 693; 5, 125.7; 16 | 142.6 |
| aeec…/0 | 14, 0.09, at 448 | 57 (1.51), 118 (6.12), 119 (13.73) | 16, 71.1; 5 | 92.6 | 2, at 1,000; 5, 31.6; 19 | 36.7 |
| aeec…/1 | 16, 0.08, at 492 | 30 (1.76), 64 (5.21), 140 (14.09) | 15, 111.0; 6 | 135.1 | 8, at 1,281; 5, 39.7; 21 | 45.8 |
| aeec…/2 | 31, 1.79, at 781 | 49 (4.13), 92 (12.77) | 15, 120.0; 7 | 142.0 | 2, at 1,631; 5, 52.2; 18 | 56.9 |
| aeec…/3 | 30, 3.09, at 5,325 | 39 (5.81) | 14, 134.1; 1 | 143.5 | 10, at 2,064; 5, 125.8; 17 | 139.8 |

| | ctxfit-B | M3 |
|---|---|---|
| colour fires: first / growth / refit-priced fits (first; later); assemblies; pruned | 211: 8 / 21 / 114 (8; 106); 57; 11 | 200: 8 / 0 / 40 (8; 32); 138; 14 |
| cpu s: first / growth / first refit-priced / later refit-priced / other fires | 8.0 / 130.3 / 153.0 / 788.1 / 17.1 | 4.7 / 0 / 166.9 / 310.8 / 56.0 |
| colour cpu s, share of the run | 1,096.6 of 8,869.0, 12.4 % | 538.4 of 12,660.7, 4.3 % |
| `color.pooled_ctx` fires (adopted, gate failed), cpu s | 75 (69, 6), 225.0 | 25 (18, 7), 104.7 |

Both runs have eight lane-pages, two captures of levels 0 to 3 (sheet A: three). The fits, read from
the events, differ: 143 against 48. The cpu per fit, the fits' cpu over their count, is 7.5 against
10.1; the colour cpu, its share of the run and the cpu per fit carry the tree, the machine, the
workers and the operator's switches (§9). The 558.2 cpu-s more, from §5's per-fit rows with
unrounded class sums: later refit-priced fits +477.4, growth fits +130.3, first fits +3.2, first
refit-priced fits -13.9, other fires -38.8. The later refit-priced fits: on M3 all 32 after its last
placement (11,180 cum cpu-s), at 11,204 to 12,657; today 99 of 106 after the last placement
(5,469), seven at 4,949 to 5,315 before it, six of them while `place` was parked (§9), the first
after 817 / 832 tile-streams were certified, while `refine.color` was parked too; what raised the
count from 32 to 106 the tables do not show. The first refit-priced fits, read as on sheet A: seven
of today's eight ran at 981 to 1,648 cum cpu-s, before the first field solve at 1,789.2 (§8), so
they are the settled refits of the rule, all seven after `place` was switched off at 978.0 cpu-s
(§9), as are the first four solves (1,789.2 to 1,940.3), so their marks carry the operator's
switch; on M3 seven of eight at 2,764 to 3,023, before its first solve at 4,825.2, after its own
plateau at 970 placements (§3). The eighth, aeec…/3's, came after on both, at 5,395 and 4,996; whether it was settled or
field-owed the events do not show. aeec…/3's first fit at 5,325 came after `place` was switched back
on at 5,262.5. 5dd6…/0's growth fits at 6 and 6 and aeec…/0's at 118 and 119 show sheet A's gap
between the count and the basis. The pooled context's fires are 0.52 of the lane fits' count on both
runs (75 / 143, 25 / 48); §5 pairs none with a lane fit.

## What it decides

- **Today's main reads sheet A to the same payload.** VERIFIED, 1,123,545 bytes, sha256
  `8682fe0a85cdb83e…`, as in October, with 3,141 tile-streams certified against 3,135.
- **The growth rule fires on a cmy page.** Eleven growth fits on the three lanes, three to four a
  lane, 69.1 cpu-s in all; the colour lane is 3.3 % of the run. Whether each fired at a doubling of
  its basis the record cannot show. No growth fit ran in October (that tree had no rule).
- **No total, stream, column group or row band moves by more than 15 tile-streams.** hi 6 fewer, lo
  12 more; every column group within 13; every row band within 15; the left band at 36.0 % against
  35.5 %. By plugin the minting moves more: `tiles.cond` 17 fewer, `tiles.local` 14 more,
  `tiles.scan` 12 more, `tiles.retry` 3 fewer.
- **The run is cheaper and faster; by what, this measurement cannot say.** 5,115.9 cpu-s against
  22,058.4, 13 min 52 s at 18 workers against 70 min at 8, ahead at every cpu mark. The difference
  sits in `tiles.local` (which reruns the head), `tiles.retry` (not run today), `refine.color` and
  `place`; the tree's six weeks, the machine, the workers and `--max-pages` all differ, no operator
  switch on either record, and the colour lane itself costs 6.8 cpu-s more.
- **Today's main reads sheet B to the same payload.** VERIFIED, 558,886 bytes, sha256
  `3310f2171e2e79ee…`, 1,680 of 1,680 tile-streams, as in October.
- **The growth rule fires on a two-capture cmy page.** 21 growth fits on eight lane-pages, 130.3
  cpu-s; 143 lane fits against 48. The pooled context, which ran in October (044.6), fires 75 times
  against 25.
- **The colour lane costs twice October's cpu, in the number of fits.** 1,096.6 cpu-s against 538.4,
  12.4 % of the run against 4.3 %; 106 later refit-priced fits against 32 carry +477.4 of the 558.2
  more. The fit count is read from the events; its cause (the two changes, the tree, the scheduling
  in the drain, or the operator's switches) is not shown. The later refit-priced fits ran at 4,949 to
  8,868 cum cpu-s today, 99 of 106 after the last placement, and at 11,204 to 12,657 on M3, all 32
  after its last; the first of today's came while `place` and `refine.color` were still parked.
  The colour cpu, its share of the run and the cpu per fit (7.5 against 10.1) carry the tree, the
  machine, the workers and the operator's switches.
- **The run is cheaper and faster; by what, this measurement cannot say.** 8,869.0 cpu-s against
  12,660.7, 13 min 54 s against about 24 min, the wall with the parked rows. The tree's six weeks,
  the machine, the workers and the operator's nine switches all differ; `tiles.local` was parked from
  467.6 to 4,239.9 cpu-s, its cpu 2,733.2 lower while `tiles.planek` and `tiles.swim` are 2,363.3
  higher; `tiles.retry`, never switched, ran 21,625 fewer jobs; what the run would cost without the
  switches is not shown. The minting by plugin carries the
  switches as well as the tree (§9); none of it is attributed to the six weeks or the two changes.

## Not shown

- The control that isolates the two changes: sheet A on machine 5 from an export of fbcc2870's src.
  Without it no cpu, wall or certificate delta is the two changes' own.
- Sheet B's control, the same export on sheet B; a sheet B run without the operator's switches;
  sheet B without `--complete`, to the close, which both records defer.
- The two-pass fit's own effect on cmy: it carries no event, and the certified-label harm it fixes
  (e049_colour_head_labels) is not measured on a cmy head; nor the uplift arms (A3, A4b).
- The basis of each growth fit on both sheets (the windows it covered; sheet A's lane 0 has two
  fits at 262 lane-page placements, sheet B's 5dd6…/0 two at 6); a second capture of sheet A; a
  comparison at equal workers on one machine.

## Files

| file | what |
|---|---|
| `compare_cmy.py` | the tables, from one read-only pass over each record's `events.jsonl` and its `decode.log` |
| `tables_A.md`, `tables_B.md` | sheet A's tables, ctxfit-A against M2, and sheet B's, ctxfit-B against M3; each file's first line is the command |
| `RUN.md` | where the records came from, and the commands for sheets A and B |
| `runs/<record>/` | each record's small products: `argv`, `tree`, `report.json`, `decode.log` (M2 also `launched-at.txt`) |
| `PROVENANCE.tsv` | the size and sha256 of each record's `events.jsonl` and `facts.npz`, with the share that holds them |
