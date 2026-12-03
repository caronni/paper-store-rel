# measure/e042_sheet_i_steered — e042's sheet I steered by hand on the diag row switch: where the CPU went and what minted (2026-11-22)

A measurement on the material of experiment 042 (`experiments/042-altalink-cell-encodings.md`,
the addendum at 348-400): the AltaLink's print of sheet I, `c2-cmy8-r0850@53x37`, 1,973,446 B,
K 4,689 of 5,883, from its four Canon 2400 dpi RGB captures (sha256 at 042:362-365; the copies on
his machine are matched to the record's by size and by the capture ids `decode.log` names,
d8df72ba7b75 = capture d and 41e1515ec46e = capture c at 042:364-365, not re-hashed: `PROVENANCE.tsv`). It reads
the products of one receiver run the owner made on 2026-11-22 and steered by hand, and prints
per-row and per-segment tables (`tables.py`) beside the record's chain. Recorded for the
repricing discussion (the owner, 2026-11-22): the per-codec pricing table of `docs/TODO.md:69-84`
("one price ladder printed and pinned per family"), and the paper A/B that
`src/holo/receiver/docs/PRICE-BALANCE-2026-10-18.md` §5 asked for and never got. No decode is
run here; nothing here is a ruling.

The price balance of 2026-10-18 WAS implemented: commits `0853d2be` (the residue rows pay their
base once, then their base again per earlier fire; `tiles.local` escalates) and `b638eab7`
(`tiles.retry` at 241 on cmy, `tiles.cond` at the scan's price), both ancestors of main's
`0cb35093`; the generated ladder prints `220*n tiles.local`, `230*n tiles.planek`,
`240*n tiles.swim`, `241 tiles.retry retry_cmy` (`src/holo/receiver/docs/SCHEDULE.md:126-130`).
On cmy8 the retry kept the payload price, 20 + 2·rung, beside scan and union (PRICE-BALANCE §1;
SCHEDULE.md:111). What stayed owed is its §5, the measurement on paper, and §4's open items (the
sixth-level rung bound, a per-row step literal, yield-fed pricing, the resume re-walk). The record's run predates
the balance: its tree `2fa8fd5c` is of 2026-10-13, and `git merge-base --is-ancestor 0853d2be
2fa8fd5c` fails.

## The run

The owner's machine 5 (core count and memory not recorded), 18 workers, tree
`release-1-177-g0cb35093` (main's `0cb35093`, which holds the row switch), the colour-row
adoption hatch at its default `last` (`tree`; `src/holo/receiver/store_folds.py:66-79`), one
fresh run, no resume: `./confetti3.py decode` on the four captures, `--dpi 2400` each,
`--format c2-cmy8-r0850@53x37 --max-pages 1 --workers 18 --diag 8023` (`argv`, `i.sh`).
2026-11-22 00:09:46 to 00:43:15 local, 33 m 29 s (the mtimes of `argv` and `report.json` on his
machine; `PROVENANCE.tsv`'s header).
It closed VERIFIED, sha256 `0d248fb3404083ad2e67f3830d2190fb3ca6d24f3ae9c31e0c1681996ac3c2fd`,
the bytes the record's chain produced (042:351-352), 4,690 of 4,689 (`decode.log`; T1's last line).

## Method

The row switch (`src/holo/receiver/docs/DIAG-DESIGN.md` §0, "AMENDED 2026-11-21"; SCHEDULE.md:30-43):
a checkbox per plugin row on the diag pane; a row that is off keeps its seats parked beside the
frontier and nothing of it fires; a job of that row already in flight finishes; every change of
the applied off-set is one `PluginSwitched` event in `events.jsonl`; when nothing is in flight
and only live parked seats remain, every row flips back on (the all-on rule). The owner clicked
nine times, each adding one row to the off-set and none removing one; the all-on rule never
fired (T2's `cause` column), so the last off-set stood to the close.

`flips.py` (copied here) made `flips.tsv` on his machine in one pass over the run's
`events.jsonl`: for each `PluginSwitched` (flips 0-8) and the `RunDone` (row 9), the jobs, cpu-s
and certificates folded from the `JobDone` events before it, and the off-set it applied; then
per segment i (the `JobDone` events between flip i-1 and flip i; segment 0 before the first
flip, segment 9 after the last to the end) the jobs, cpu-s and certificates per row. Cumulative
job cpu is the clock: `events.jsonl` carries no timestamps. A job counts in the segment its
`JobDone` falls in, so a job in flight at a flip lands after it (segment 1's 17 retry jobs,
segment 9's 9 colour jobs). `tables.py` reads `report.json` and `flips.tsv` and types no count of
this run (T4's wall, workers and tree are typed from `PROVENANCE.tsv`, `argv` and `tree`); T4's
record column is literals, each with its source in a comment.

The small products are copied here; their sha256 match `PROVENANCE.tsv` (argv, tree,
report.json, decode.log = the run's `.log`). The 87 MB `events.jsonl` and the 186 MB
`facts.npz` stay on his machine, hashed in `PROVENANCE.tsv`; `flips.py`, `flips.tsv` and `i.sh`
are not in it.

## The tables: `tables.py`

`env/bin/python measure/e042_sheet_i_steered/tables.py`, standard library only, 0.1 s:

```
T1  per-row totals at the close (report.json scheduler.plugins)
row                 jobs    cpu_s  cpu_%  certs  cpu_s/cert  poses  words  queued  inflight
----------------  ------  -------  -----  -----  ----------  -----  -----  ------  --------
color                229   2126.2    8.2      0                  0      0      12         0
color.pooled_ctx       9    138.6    0.5      0                  0      0       3         0
fields                 5    341.0    1.3      0                  0      0       1         0
fields.collect        12    982.4    3.8      0                  0      0       4         0
place               7267    427.7    1.7      0               3014     33     905         0
refine.color         145     13.5    0.1      0                123      0    2496         0
survey                 4     35.9    0.1      0                  0      0       0         0
tiles.local            0      0.0    0.0      0                  0      0    2743         0
tiles.planek        7204  13859.7   53.6    871        15.9      0      0    2528        17
tiles.retry        24608   2435.0    9.4      9       270.6      0      0   49881         0
tiles.scan         51161   3302.9   12.8   2724         1.2      0      0       0         0
tiles.swim             0      0.0    0.0      0                  0      0    2743         0
tiles.union        28599   2180.4    8.4   1086         2.0      0      0       0         0
tiles.uplift           0      0.0    0.0      0                  0      0      24         0
total             119243  25843.4  100.0   4690         5.5   3137     33   61340        17

minting rows 21778.0 cpu-s (84.3 %), the others 4065.4 cpu-s (15.7 %)
wakes 3082752 · retired 35786 [certified:32257 · placed:3014 · reach_exhausted:515] · stale_skips 13427 · consult cpu 2.133 s · attempts [1:28651 · 2:10453 · 3-5:15020 · 6-10:2459 · >10:65]
churn color: 9.28 cpu-s/fire at price 40 · 19.1 fires/subject; fields: 68.2 cpu-s/fire at price 40 · 5.0 fires/subject; fields.collect: 81.9 cpu-s/fire at price 240 · 3.0 fires/subject; survey: 8.96 cpu-s/fire at price 10 · 1.0 fires/subject; tiles.union: 0.0762 cpu-s/fire at price 22 · 5.0 fires/subject
planes C 1650 · M 1950 · Y 1090 · close verified 4690/4689 · run_done verified 0d248fb3404083ad2e67f3830d2190fb3ca6d24f3ae9c31e0c1681996ac3c2fd

T2  the flips (flips.tsv, first table): folded BEFORE each event
flip             cause    jobs    cpu_s  certs         added_off  removed_off
----  ----------------  ------  -------  -----  ----------------  -----------
0             operator   38552   3698.0    143       tiles.retry            -
1             operator   40738   3919.6    143        tiles.swim            -
2             operator   41222   3969.9    143       tiles.local            -
3             operator   73573   6568.4   2151             place            -
4             operator   97389   8584.4   3752      refine.color            -
5             operator  105282  21092.8   4582             color            -
6             operator  105284  21095.0   4582  color.pooled_ctx            -
7             operator  105295  21111.7   4582            fields            -
8             operator  105299  21118.9   4582    fields.collect            -
9     RunDone verified  119243  25843.4   4690                 -            -

T3  per segment (flips.tsv, second table; segment i = the JobDone events between flip i-1 and flip i,
    segment 9 = after flip 8 to the RunDone; a job counts where its JobDone falls)

segment 0  OFF: none
row                jobs   cpu_s  certs  cpu_s/cert
----------------  -----  ------  -----  ----------
color                51    72.8      0
color.pooled_ctx      2     0.6      0
place              2599   149.6      0
survey                4    35.9      0
tiles.retry       24591  2433.3      9       270.4
tiles.scan         9167   797.9    124         6.4
tiles.union        2138   208.1     10        20.8
segment           38552  3698.2    143        25.9

segment 1  OFF: tiles.retry
row          jobs  cpu_s  certs  cpu_s/cert
-----------  ----  -----  -----  ----------
color           9    4.1      0
place         200   11.9      0
tiles.retry    17    1.7      0
tiles.scan    983   94.5      0
tiles.union   977  109.3      0
segment      2186  221.5      0

segment 2  OFF: tiles.retry,tiles.swim
row          jobs  cpu_s  certs  cpu_s/cert
-----------  ----  -----  -----  ----------
color           3    1.7      0
place          31    1.4      0
tiles.scan    226   22.6      0
tiles.union   224   24.6      0
segment       484   50.3      0

segment 3  OFF: tiles.local,tiles.retry,tiles.swim
row                jobs   cpu_s  certs  cpu_s/cert
----------------  -----  ------  -----  ----------
color               140   113.3      0
color.pooled_ctx      1     0.3      0
place              4436   264.8      0
tiles.scan        13944  1008.8   1649         0.6
tiles.union       13830  1211.3    359         3.4
segment           32351  2598.5   2008         1.3

segment 4  OFF: place,tiles.local,tiles.retry,tiles.swim
row                jobs   cpu_s  certs  cpu_s/cert
----------------  -----  ------  -----  ----------
color                14   429.9      0
color.pooled_ctx      3     1.5      0
fields                1    22.7      0
fields.collect        2   222.2      0
place                 1     0.0      0
refine.color        144    13.4      0
tiles.scan        17031   939.3    919         1.0
tiles.union        6620   386.9    682         0.6
segment           23816  2015.9   1601         1.3

segment 5  OFF: place,refine.color,tiles.local,tiles.retry,tiles.swim
row               jobs    cpu_s  certs  cpu_s/cert
----------------  ----  -------  -----  ----------
color                3    132.2      0
color.pooled_ctx     3    136.3      0
fields               3    223.0      0
fields.collect       9    705.8      0
refine.color         1      0.1      0
tiles.planek      5527  11202.5    825        13.6
tiles.scan        1184     43.8      3        14.6
tiles.union       1163     64.7      2        32.4
segment           7893  12508.4    830        15.1

segment 6  OFF: color,place,refine.color,tiles.local,tiles.retry,tiles.swim
row           jobs  cpu_s  certs  cpu_s/cert
------------  ----  -----  -----  ----------
tiles.planek     2    2.2      0
segment          2    2.2      0

segment 7  OFF: color,color.pooled_ctx,place,refine.color,tiles.local,tiles.retry,tiles.swim
row           jobs  cpu_s  certs  cpu_s/cert
------------  ----  -----  -----  ----------
tiles.planek    11   16.7      0
segment         11   16.7      0

segment 8  OFF: color,color.pooled_ctx,fields,place,refine.color,tiles.local,tiles.retry,tiles.swim
row           jobs  cpu_s  certs  cpu_s/cert
------------  ----  -----  -----  ----------
tiles.planek     4    7.2      0
segment          4    7.2      0

segment 9  OFF: color,color.pooled_ctx,fields,fields.collect,place,refine.color,tiles.local,tiles.retry,tiles.swim
row              jobs   cpu_s  certs  cpu_s/cert
--------------  -----  ------  -----  ----------
color               9  1372.2      0
fields              1    95.3      0
fields.collect      1    54.5      0
tiles.planek     1660  2631.1     46        57.2
tiles.scan       8626   395.9     29        13.7
tiles.union      3647   175.5     33         5.3
segment         13944  4724.5    108        43.7

T4  this run against the record's chain (I-M1 + resume1)
                                        this run                    record (I-M1 + resume1)
---------------------  -------------------------  -----------------------------------------
wall                                   33 m 29 s                            4 h 25 m + 49 m
workers                           18 (machine 5)                             14 (machine 4)
tree                     release-1-177-g0cb35093                                   2fa8fd5c
jobs                                      119243                           286,140 + 71,291
cpu-s                                    25843.4                           195,827 + 35,889
certs at the close                          4690                         4,633 + 59 = 4,692
C / M / Y                     1650 / 1950 / 1090                      1,690 / 1,949 / 1,053
scan+union certs                            3810                                 3,519 + 26
scan+union cpu-s/cert                        1.4                            1.8 (first run)
local cpu-s / certs                      0.0 / 0                          159,585 / 642 + 3
planek cpu-s / certs               13859.7 / 871                           6,359 / 368 + 30
planek cpu-s/cert                           15.9             17.3 (first run; fire 1 at 14)
retry cpu-s / certs                   2435.0 / 9  - / 104 (45 at 150, 22 at 216, 37 at 105)
swim                   never fired (2743 queued)                 never fired (2,843 queued)
Y of 1,961                         1090 (55.6 %)                             1,053 (53.7 %)
```

## What the numbers say for the pricing discussion

- **With every row on, the retry took segment 0.** Segment 0 (today's prices, untouched): 38,552
  jobs, 3,698.2 cpu-s, 143 certificates; `tiles.retry` 24,591 of those jobs and 2,433.3 of those
  cpu-s for 9 certificates, 270.4 cpu-s each, beside scan's 124 at 6.4 and union's 10 at 20.8
  (T3, segment 0). On cmy8 the retry is priced in the payload band at 20 + 2·rung with scan and
  union (SCHEDULE.md:111-113; PRICE-BALANCE §1, "unchanged" on cmy8). The owner parked it at
  flip 0; it held 49,881 queued at the close (T1). Over the run it is 9.4 % of the CPU for 9 of
  4,690 (T1).
- **Scan and union with retry, swim and local parked, then place too.** Segments 1-2 (retry, then
  swim off) minted 0 in 2,670 jobs (T3). With local off too (it had never fired: T1, 0 jobs),
  segment 3 gave scan 1,649 and union 359, the two rows at 1.1 cpu-s per certificate, and with
  place off, segment 4 another 1,601 at 0.8 (T3; the segment lines, 1.3, carry the colour, place,
  field and refine jobs too): 3,752 certificates at 8,584.4 cpu-s (T2, flip 4). In segment 5 scan and union fell to 5 in
  2,347 jobs (T3). Over the run scan and union gave 3,810 at 1.4 cpu-s each (T4), against the
  record's first run's 3,519 at 1.8 (YIELD-OVER-CPU-2026-10-18.md:19) and its 3,623 cheap-row
  certificates in the first 90 minutes (042:392-393).
- **Then planek.** No planek job finished before segment 5; it came after place and
  `refine.color` were parked. Place's ring-to-wide stages (40-120) and `refine.color` (200) sit
  below planek's 230 on the ladder, place's cold stages (250, 260) above it (SCHEDULE.md:115-132);
  the timing is the clicks', not a price's. Segment 5: planek 5,527 jobs, 11,202.5 cpu-s, 825
  certificates at 13.6 each, beside scan and union's 5 in 2,347 jobs; segment 9: 1,660 jobs,
  2,631.1 cpu-s, 46 at 57.2, beside scan and union's 62 (T3). The run: 871 at 15.9, 53.6 % of its
  CPU (T1). Fire ordinals are not in `flips.tsv`; the record's planek is 6,359 cpu-s for 368
  (17.3 each) in its first run, fire 1 at 14, none before the sixth decile (042:393-394;
  YIELD:24).
- **Local and swim, parked from flips 2 and 1 on, never fired, and the run closed.** 0 jobs
  each, 2,743 seats each queued at the close (T1); before their flips neither had popped (T3,
  segments 0-1). `tiles.uplift` (210*n, never parked) ran 0 jobs with 24 queued at the close
  (T1). The record's first run spent 159,585 cpu-s in `tiles.local` for 642, 249 each
  (042:393), its fires 6+ at 2,092 cpu-s per certificate, 38 % of that run (YIELD:23); its swim
  never fired either (YIELD:27).
- **The rows that write no certificate** (colour, pooled context, field, collect, place,
  `refine.color`, survey) cost 4,065.4 cpu-s of the run's 25,843.4, 15.7 % (T1). The colour and
  field rows were parked at flips 5-8; segment 9's colour 1,372.2 cpu-s is 9 jobs that started
  before flip 5 and finished after flip 8 (T3; a row that is off fires nothing new and a job
  already running finishes, SCHEDULE.md:36 and :52-53; the all-on rule never fired, T2).
- **The whole.** 119,243 jobs and 25,843.4 cpu-s to a fresh VERIFIED close at 4,690, against the
  record's chain of 286,140 + 71,291 jobs and 195,827 + 35,889 cpu-s to 4,692 after a stop by
  hand and a resume (T4; 042:375-376; YIELD:29, :31). 33 m 29 s wall against 4 h 25 m + 49 m.
- **The Y plane** stays the short one: C 1,650 / M 1,950 / Y 1,090, Y 55.6 % of 1,961, against
  the record's 1,053 at its close (53.7 %; 042:375-376) (T4). The record's Y dead and marginal
  bands are at 042:402-404.

## Caveats

- **Confounded with the price balance.** The record's run is on `2fa8fd5c` (2026-10-13), before
  `0853d2be` and `b638eab7` (2026-10-18); this one on `0cb35093`, 428 commits later, 53 of them
  touching `src/holo/receiver` (`git rev-list --count`). Every difference in T4 is the balance,
  the operator's hand, the other receiver changes and the machine together.
- **The un-steered arm with today's prices is unrun.** Neither this run nor the record answers
  what `0cb35093` does on this sheet untouched; segment 0 is its first 3,698.2 cpu-s only.
  PRICE-BALANCE §5's first row is a resume from `scratch2/e042/I-M1`'s snapshot at `99ccff57`
  against `b638eab7` (PRICE-BALANCE:122); this is a fresh run, not that arm.
- **An operator's hand is not a policy.** The nine flips were chosen watching the pane's live
  yield, which no price sees; the order is one sample of one sheet of one family on one engine
  (cmy8 = AltaLink: TODO.md:76-77).
- **What never ran here is not measured here.** The retry's later fires (the record's 22 at fire
  2 at 216 cpu-s each, 37 at fires 3+ at 105: YIELD:26), local's first fire (the record's 526 at
  38: YIELD:20) and swim: whether they would have minted on this tree is unknown. The
  counterfactual of a row run earlier needs isolation arms (YIELD:9-11).
- **Segments are bounded by clicks, not by exhaustion.** That scan and union fell to 5 in segment
  5 does not show the core was dry at flip 4; that segments 1-2 minted 0 does not show the
  retry's parking made segment 3's 2,008.
- **The machine differs**: Machine 5 at 18 workers against machine 4 at 14 (042:368). Cpu-s are the
  comparable unit; wall is not.
- **The close is resume-free and at K+1** (4,690 of 4,689); the record's came at K+3 after a
  resume (042:376). The receiver's reach past the close is unmeasured on both.
- `decode.log`'s second line names 4,647 certificates written to `facts.npz` where the close
  counts 4,690; not examined here. One address contradiction (tile 5,12, word vs chain), the
  payload unaffected (`decode.log`).
- T3's segment sums add `flips.tsv`'s per-row cpu-s rounded to 0.1 (segment 0: 3,698.2 against
  T2's 3,698.0).

## Where things are

- The run dir on the owner's machine 5: `scratch/switch-e042-sheetI-run.7770/` (with `events.jsonl`
  and `facts.npz`), the payload `scratch/switch-e042-sheetI-payload.bin`, the log
  `scratch/switch-e042-sheetI.log`, the captures `scratch/e042-canon-i-6.10-2400-{a,b,c,d}.tiff`
  (`PROVENANCE.tsv`).
- Here: `argv`, `tree`, `i.sh`, `decode.log`, `report.json`, `flips.py`, `flips.tsv`,
  `PROVENANCE.tsv`, `tables.py`, this README.
