# 049 — the stage-5 cmy8 volume on seven pages, printed double-sided on the Xerox AltaLink from its PDF on 2026-11-11: the print came out short by 141 dot rows and 98 dot columns; the scans repaired with each page's ground truth; VERIFIED byte for byte through a chain of receiver runs and analyzer passes on two machines

STATUS: GENERATED 2026-11-09 (row `c2-cmy8-r0775x0850x0700@52x36` for the
Xerox AltaLink C8245, 7 pages, A4-6mm, q 0.7, in the print set
`bootstrap/build/print/2026-11-09-360db5eb`, `print.pdf` sha256
`5b1e9687…`; the owner, 2026-11-17: "yes, the same set as 9.11. the sha is
correct, i just checked"); simulated round trip VERIFIED before the print
(seven headed PostScript pages equal by sha256 to this job's, rendered at
1200 dpi, K 25,732 of 23,058; the record file dated 2026-11-10 01:46 CET);
PRINTED by the owner on the AltaLink on 2026-11-11 on 80 g white office
paper, the PDF sent by `lpr -o raw` as one double-sided job, so seven pages
on four sheets; page 1 printed again on 2026-11-12 from macOS Preview over
IPP with scaling set to 100 %; SCANNED by the owner on the Canon flatbed
with scanimage into TIFF from machine 1, at 1200 dpi on the evening of
2026-11-11 and at 2400 dpi by 01:21 CET on 2026-11-12. **On all seven
pages at both resolutions the repair's detector found 141 dot rows and 98
dot columns missing, at the same cell indices** (measured, T2); that the
print path dropped them after the PDF is inferred (§049.5). A periodic fit
on pages 1, 4 and 7 at 2400 dpi puts the print scale at 0.978709 on x; on y
the same fit gives 0.978708 but explains only 0.194 to 0.197 of the
variance. As
scanned, on machine 4's tree of 2026-11-09: **NOT RECOVERED, 3,413
certificates against K = 23,058**, after three receiver runs and two
analyzer passes, both passes stopped early by the owner, the second after
two generations. Repaired with a lab tool that needs each page's ground
truth, then carried through receiver runs and analyzer passes on machine 1 and
machine 4: **VERIFIED byte-exact, 9,703,936 B, sha256 `a54ffb5e…`, the stage-5
payload of record**, first at 26,187 certificates on 2026-11-13, and at the
end with 38,899 of 39,312 tile streams certified. The first close drew on
three origins: 22,831 certificates first earned by the receiver on repaired
scans, 2,354 by the receiver on unrepaired scans, 1,002 by the analyzer.
The chain as a whole closed from these scans and from nothing else except
each page's ground truth, which reached the scans only through the
repair's line lists. No run closed fresh: the closing run resumed 7,886
certificates earned by earlier runs and passes. Whether the repaired scans alone
close was not run. One volume, one engine: the cmy8 row only. The volume
was printed by one route (the raw PDF job of 2026-11-11); page 1 was
printed once more by a second route and not decoded. The stage-5 cmy and K
prints come later in this experiment. Addendum 2026-11-25/26 (§049.17): the untouched 2400 dpi page 7 alone, read by the receiver with its own step terms and then resumed under the lab's line list as facts: NOT RECOVERED (one page of seven), 5,457 of its 5,616 tile streams certified, 159 open; with the chain's commands as given and run, and what is known of why the 159 stayed open. Addendum 2026-11-27/29 (§049.18): the fourteen captures of the seven pages as scanned, at 1200 and 2400 dpi, no pixel repaired, decoded on machine 5 by a blind run, three truth sights from the snapshots' certified tiles and one maximal analyzer pass, every run resumed from the one before: VERIFIED byte-exact, first at 26,210 certificates, at the end 38,231 of the 39,312 tile streams certified, 1,081 open; no run from nothing.

How this record was written: from files, not from the conversation in
which the work was done. Every number comes from
`measure/e049_dropped_lines/tables.py` (its tables T0 to T10 in
`scratch/e049/analysis/tables.md` and `tables.json`) or from a lab file
named where it is used. The owner's
words are quoted from the transcript's data points
(`scratch/e049/analysis/transcript-datapoints.md`, every quote verified
there by a program); the transcript's clock is UTC and the times below are
given in CET, one hour ahead. Marks in the text: **measured** (a table or a
lab file), **by the owner's word**, **inferred** (a conclusion, not a
measurement), **not known**, **not run**.

## 049.0 What this is

The owner named it on 2026-11-17 (19:45 CET): "this is a 9.11 .pdf print
on the Altalink of bootstrap stage5 payload.bin (a ustar file)", its scans,
the defect found in the print, the repair of the scans and the recovery of
the payload. He asked, the same minute, whether it is not "a full
scan/paper cycle experiment and also validates stage-5 correctness?", and
described the recovery as "a series of receiver and analyzer runs combining
unrepaired and repaired sheets. it did close from nothing, just not in a
single pass?". §049.7 answers the second question from the files; §049.10
answers what the files say about the first.

Scope. The cmy8 row now. He also printed the stage-5 cmy and K PDFs (the
owner, 2026-11-12 16:56 CET: "i also have printed the cmy and k .pdf files
from stage5, we'll look at those later."); of them, on 2026-11-17 (about
22:00 CET): "they will also be part of this experiment, but later. for now,
we focus on cmy8." This record says no more about them.

## 049.1 The job, the print file and the print

**The job** (by the record: `bootstrap/stage5/README.md:20`, `:22-24`; the
job's `sheets.json`): `c2-cmy8-r0775x0850x0700@52x36` (canonical
`1i300-cmy8-r0775x0850x0700-p120-v1@52x36`) for `xerox-altalink-c8245`, 7
pages on A4-6mm at q 0.7, dated 2026-11-09, in
`bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07/`.
Its payload is `payload.bin`, an ustar archive of `e.py` and `e.ata`,
9,703,936 B. The ground truth of each page is the volume folder
`cmy8-r0775x0850x0700-q07-vol/` beside it (`pageNNN_gt.npy`); its field is
3328 x 2304 cells (`field_cells_yx` in every repair line list), two 600-dpi
dots a cell.

**The print files** (measured; table script, T1b):

| name | sha256[:16] | copies here | against the list |
|---|---|---|---|
| bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07/print.pdf | 5b1e9687a9d5d636 | none copied | no copy, no manifest |
| bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07/print-duplex.ps | 8d641e53e46216d9 | none copied | no copy, no manifest |

Both digests are in `scratch/e049/TOOL-SHA256.txt`; neither file is copied
into `scratch/e049/`. The table script checks `print.pdf` against the listed
sha256 before it reads it (T10's reconciliations). `print.pdf` is 30,336,240
B with seven pages (T10b). Ghostscript renders all seven pages of it at 600
dpi pixel-exact against the headed PostScript pages (by the record:
`bootstrap/stage5/README.md:24`; `sheets.json` `gs_check`, 7 of 7 at 600
dpi).

**The simulated round trip before the print** (lab:
`bootstrap/build/stage5/simulate/aa353afe86f4407a/simulate.json`, file time
2026-11-10 01:46:52 CET). It ran on the job folder
`bootstrap/build/print/2026-11-09-0a25e463-dirty/stage5/cmy8-r0775x0850x0700-q07`,
whose seven headed PostScript pages equal this job's page records in
`360db5eb` by sha256 (`sheets.json` `page_records`), and decoded VERIFIED,
9,703,936 B byte for byte, at K 25,732 of 23,058 (its receiver line:
"VERIFIED sha a54ffb5e418d0489… · K 25732/23058 · metadata rank 24/24 ·
equations 25732/48 · blocks 2/2").

**The print of 2026-11-11.** By the owner's word: "the print path was lpr
-o raw of the stage 5 pdf file yesterday, and macOS preview with 100%
setting today. both of those images appear to have the same size on
paper." (2026-11-12 16:52 CET), and on
2026-11-17 (about 22:00 CET): "no, this is a double-sided job." and "80g
office white". Seven pages double-sided are four sheets (arithmetic). The
file sent is `print.pdf` of the set built on 2026-11-09, sha256
`5b1e9687…`: "yes, the same set as 9.11. the sha is correct, i just
checked".

**The print of 2026-11-12.** Page 1 printed again by the owner: "a scan of
today's .pdf print (same file) through MacOS Preview at 100%" (2026-11-12
17:19 CET); on 2026-11-17: "scaling explicitly set to 100%, using IPP".

**The route the print set prescribes.** The print set's own text tells
every stage-5 row to print page 1 of `print.pdf` from a viewer at 100 % and
then `print-duplex.ps` as one raw job (by the record:
`bootstrap/rebuild_v2.py:822-827`). The print of 2026-11-11 sent the whole
PDF raw instead.

**Earlier AltaLink cmy8 prints.** Experiment 046's AltaLink cmy8 sheet of
2026-10-13 verified, sent as PostScript by `lpr -o raw`
(`experiments/046-altalink-cmy8-three-width.md:5`, `:83`). Of earlier prints the
owner says "september used .ps files." (2026-11-12 16:53 CET); the AltaLink
cmy8 sheets read in September are sheets H and I of 2026-08-18, in e036 and
e037 (`experiments/036-sheet-h-full-readout.md:12`); their route is not
restated here.

## 049.2 The scans

By the owner's word (2026-11-17, about 22:00 CET): "scan the usual canon
scanimage into tiff with 1200 and 2400 dpi from this machine", which is
machine 1. He had called it "the same printer /scanner combo" that "perfectly
decoded cmy8-r0850 sheets in the past, albeit with lots of work"
(2026-11-12 16:38 CET); that is e033's sheet H on the Canon flatbed
(`experiments/033-xerox-rung-experiments.md:3-4`). The scan sizes below
match that flatbed's captures (`docs/EXPERIMENT-LOG.md:26`).

When: the 1200 dpi set first, on the evening of 2026-11-11 (the owner,
22:53 CET: "i've scanned stage5 cmy8 1200 dpi, am moving them to machine 4, and
want to run the receiver on them"); at 01:21 CET on 2026-11-12 he wrote "i
let ladder run 50 tiles, 0 earned, now switching to second receiver run
with 1200dpi and 2400dpi scans...", and run-2.6182 began at 01:24:07 CET
(T9).

The 29 files of `scratch/e049/SCAN-SHA256.txt` (measured; table script,
T1; size from the twin's `.tiff.json` or the original's `.lines.json`):

| file | kind | page index (gt) | resolution dpi | size h x w px | declared dpi in runs | runs that read it | sha256[:16] |
|---|---|---|---|---|---|---|---|
| stage5-cmy8-1200-p1-reinserted.tiff | repaired twin | 0 | [1200.0, 1200.0] | 14315 x 10427 | 1200.0 | 4 | b2012f96cfc27be2 |
| stage5-cmy8-1200-p1.tiff | scan | 0 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | 56e0a463b7ecbca8 |
| stage5-cmy8-1200-p2-reinserted.tiff | repaired twin | 1 | [1200.0, 1200.0] | 14314 x 10425 | 1200.0 | 4 | 2f7e0a39422e0c69 |
| stage5-cmy8-1200-p2.tiff | scan | 1 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | f5632f3ec2b410bf |
| stage5-cmy8-1200-p3-reinserted.tiff | repaired twin | 2 | [1200.0, 1200.0] | 14315 x 10426 | 1200.0 | 4 | cf5a5fa465eb0b7b |
| stage5-cmy8-1200-p3.tiff | scan | 2 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | e21fa9530f57821e |
| stage5-cmy8-1200-p4-reinserted.tiff | repaired twin | 3 | [1200.0, 1200.0] | 14315 x 10426 | 1200.0 | 4 | 94eef495ab2f0ff2 |
| stage5-cmy8-1200-p4.tiff | scan | 3 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | a27ab75829ae41ed |
| stage5-cmy8-1200-p5-reinserted.tiff | repaired twin | 4 | [1200.0, 1200.0] | 14315 x 10426 | 1200.0 | 4 | 514cf0b2808e1d90 |
| stage5-cmy8-1200-p5.tiff | scan | 4 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | b56b3a13f915389a |
| stage5-cmy8-1200-p6-reinserted.tiff | repaired twin | 5 | [1200.0, 1200.0] | 14315 x 10426 | 1200.0 | 4 | 0f4f4c7e6ae11536 |
| stage5-cmy8-1200-p6.tiff | scan | 5 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | 8e35f03580ed192c |
| stage5-cmy8-1200-p7-reinserted.tiff | repaired twin | 6 | [1200.0, 1200.0] | 14315 x 10426 | 1200.0 | 4 | 254b40f3b510d8d9 |
| stage5-cmy8-1200-p7.tiff | scan | 6 | 1200.0 | 14032 x 10208 | 1177.0, 1200.0 | 3 | b902c3bb2b2737a8 |
| stage5-cmy8-2400-p1-print-11-12.tiff | scan | not in the file | not in the file | not in the file | no run | 0 | 8bfb1b23a41fe978 |
| stage5-cmy8-2400-p1-reinserted.tiff | repaired twin | 0 | [2400.0, 2400.0] | 28629 x 20847 | 2400.0 | 4 | 9fa3a395b0e6f79a |
| stage5-cmy8-2400-p1.tiff | scan | 0 | 2400.0 | 28064 x 20416 | 2353.0, 2400.0 | 2 | 738b563623633401 |
| stage5-cmy8-2400-p2-reinserted.tiff | repaired twin | 1 | [2400.0, 2400.0] | 28629 x 20847 | 2400.0 | 4 | 49ef8e6e3a421333 |
| stage5-cmy8-2400-p2.tiff | scan | 1 | 2400.0 | 28064 x 20416 | 2353.0, 2400.0 | 2 | 3af94a98bd85d41a |
| stage5-cmy8-2400-p3-reinserted.tiff | repaired twin | 2 | [2400.0, 2400.0] | 28629 x 20846 | 2400.0 | 4 | f2d717a83bbb8de6 |
| stage5-cmy8-2400-p3.tiff | scan | 2 | 2400.0 | 28064 x 20416 | 2353.0, 2400.0 | 2 | 5178393dd03786cd |
| stage5-cmy8-2400-p4-reinserted.tiff | repaired twin | 3 | [2400.0, 2400.0] | 28629 x 20845 | 2400.0 | 4 | f46ae5d02b511b2b |
| stage5-cmy8-2400-p4.tiff | scan | 3 | 2400.0 | 28064 x 20416 | 2353.0, 2400.0 | 2 | e5295f0230b03f65 |
| stage5-cmy8-2400-p5-reinserted.tiff | repaired twin | 4 | [2400.0, 2400.0] | 28629 x 20848 | 2400.0 | 4 | 44c151c59eb9a014 |
| stage5-cmy8-2400-p5.tiff | scan | 4 | 2400.0 | 28064 x 20416 | 2353.0, 2400.0 | 2 | f8479e0545fb39d7 |
| stage5-cmy8-2400-p6-reinserted.tiff | repaired twin | 5 | [2400.0, 2400.0] | 28629 x 20846 | 2400.0 | 4 | 6f459cdd27b3bc6e |
| stage5-cmy8-2400-p6.tiff | scan | 5 | 2400.0 | 28064 x 20416 | 2353.0, 2400.0 | 2 | 0da449331108707b |
| stage5-cmy8-2400-p7-reinserted.tiff | repaired twin | 6 | [2400.0, 2400.0] | 28629 x 20853 | 2400.0 | 5 | 9033edaa915602de |
| stage5-cmy8-2400-p7.tiff | scan | 6 | not in the file | 28064 x 20416 | 2353.0, 2400.0 | 2 | 4c0d2a128a15bc38 |

So: the seven pages at 1200 dpi, 14032 x 10208 px; the seven at 2400 dpi,
28064 x 20416 px; 14 repaired twins (§049.6); and one 2400 dpi scan of the
page-1 print of 2026-11-12. Page index is the ground-truth page the repair
laid over the scan (file pN is page N-1). The full sha256 of every file is
in `experiments/049-stage5-cmy8-dropped-lines/SHA256.txt`.

The set digests of the two scan sets and of their repaired twins, in the
form `docs/EXPERIMENT-LOG.md`'s header defines (`cd DIR && shasum -a 256
GLOB | shasum -a 256`), computed from the sha256 in
`scratch/e049/SCAN-SHA256.txt` (measured; table script, T1):

| set | glob | files | set digest (sha256) |
|---|---|---|---|
| scans at 1200 dpi | `stage5-cmy8-1200-p?.tiff` | 7 | bc869d5a4acf687621b949815225ebe4ea02c6a93df67a729d7b262c40fdda21 |
| scans at 2400 dpi | `stage5-cmy8-2400-p?.tiff` | 7 | a4343604c017c6281de6bab8e1df4c5768a0a04b75d803cace4ffc14745bae5b |
| repaired twins of the 1200 dpi scans | `stage5-cmy8-1200-p?-reinserted.tiff` | 7 | 59e432a4cff20b851e2396a0e99b7ab0768f7b5d0e2e13eed64f3eba29feb8d7 |
| repaired twins of the 2400 dpi scans | `stage5-cmy8-2400-p?-reinserted.tiff` | 7 | 0f9cc7e23fac88d28bf858963ddfff7f0a1084b1ef96dac220812b80ce791a6b |

**The scanner's joints** (measured, lab; T2). On 13 of the 14 scans the
repair found 11 column joints at fixed scan positions, on a lattice of
1,727.930 to 1,728.034 px at 2400 dpi and 863.971 to 864.022 px at 1200
dpi. The lab reads them as the flatbed's own, "where the flatbed loses
about 3.3 px of paper between sensor segments" (lab:
`lab/dots-2400/reinsert/README-v2.txt:5-9`). Version 1 of the repair, which
made the twin of page 7 at 2400 dpi, does not separate them (T2: "not in
the file" for that scan).

**The scan of the 2026-11-12 print** (sha256 `8bfb1b23a41fe978…`): no
receiver run read it (T1). On 2026-11-12 the lab's `comb_check.py` and
`comb_fine.py` measured it on the console, on one stretch per axis in cyan
only, and no output was kept: `lab/dots-2400/comb/` holds the two scripts
and nothing else. This record carries no number of that measurement.

**The back sides.** The pages were printed double-sided, so six of the
seven scans show a page with print on its back. What the back side adds to
the read was not examined (not known; no lab file measures it).

## 049.3 The decode of the scans as they came

Every receiver run of this experiment was `confetti3.py decode --format
1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --diag 8023` with `--dpi-force` on
every scan, `--max-pages 8` on the three runs on unrepaired scans and `7`
on the others; each run's `argv` file holds its full command line
(`scratch/e049/runs/machine-4/*/argv`, `runs/machine-1/*/argv`). The first, run.4939,
was `confetti3.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36
--workers 14 --diag 8023 --out scratch/typed-11-11/out.tar` with the seven
1200 dpi scans, `--dpi-force 1200` seven times, `--run-dir
scratch/typed-11-11/run --max-pages 8`. Its paths are on machine 4; the copy
of its run folder on machine 1 is `scratch/e049/runs/machine-4/run.4939/` (its small
files only; `out.tar` is not copied).

The three runs on the scans as they came, all on machine 4 on tree
`release-1-101-g408693af` (measured; table script, T4; the full table is in
§049.7):

| run | captures (declared dpi) | resumed from | workers | replayed at start | certified at end (by plane) | status | place jobs / poses | cpu s | wall | jobs queued at stop (in flight) |
|---|---|---|---|---|---|---|---|---|---|---|
| run.4939 | 7 @ 1200 x7 | none (fresh) | 14 | none | 650 (C 334 M 0 Y 316) | open | 156,985 / 998 | 102,849.3 | 2:07:52 | 8,997 (0 in flight) |
| run-2.6182 | 14 @ 1200 x7, 2400 x7 | run.4939 | 14 | 650 | 1,608 (C 813 M 26 Y 769) | open | 363,638 / 2,012 | 286,034.6 | 5:54:57 | 0 (0 in flight) |
| run-3.10060 | 14 @ 1177 x7, 2353 x7 | run-2.6182 | 14 | 1,608 | 2,690 (C 1,354 M 39 Y 1,297) | open | 263,579 / 2,409 | 236,903.5 | 5:07:39 | 0 (0 in flight) |

(wall: T9, argv file time to report.json file time; jobs queued at stop:
T4, report.json's scheduler.plugins[].queued summed, and .inflight
summed.) run.4939 read the
seven 1200 dpi scans fresh and ended open at 650. run-2.6182 resumed it
on all 14 scans declared at 1200 and 2400 dpi and ended open at 1,608;
run-3.10060, with the scans declared at 1177 and 2353 dpi, ended open at
2,690. run.4939 stopped with 8,997 jobs still queued and none in flight,
so it did not run out of work. run-2.6182 and run-3.10060 stopped with no
job queued and none in flight: both ran out of work (T4).

The declarations 1177 and 2353 were the assistant's advice of 2026-11-12,
01:22 CET; the owner resumed with them ("i resumed with these dpi's given,
is that good enough, or do i actually need to restart fresh?", 13:29 CET).
The advice was withdrawn at 13:44 CET (the transcript's data points): the
level scale is truncated (below), and 2353 is not twice 1177, so the two
scan sets did not share one declaration. 2354, twice 1177, is the value
the never-run control of §049.13 names.

The console logs of these three runs are empty (`runs/machine-4/log`, `log-2`,
`log-3`, 0 bytes; T9's note): their `tee` caught standard output only, and
the receiver writes its warnings to standard error.

Two analyzer passes followed (measured; T5, T9): ladder-pass1 on run.4939
was stopped by the owner at 0:02:17 with nothing earned ("i let ladder run
50 tiles, 0 earned", 2026-11-12 01:21 CET). ladder-pass2 on run-3.10060
added 723 in 18:14:44 over 2 of up to 8 generations, for 3,413 against
K = 23,058 (T5: "open; total 3,413 = production 2,690 + analyzer 723").
The owner ended it with ctrl-C (2026-11-13 11:29 CET: "i ended it with
ctrl-c.").

Inferred, from the code of both trees: the receiver of both trees that ran
here truncates a level's scale with `int()` in `place.region_frame`
(`src/holo/receiver/plugins/place.py:285`, `scale = int(level.scale)`, at
`408693af` and at `8b26bd3d`), so declaring 1177 or 2353 dpi could not put
the 2 ppc level at its true scale. Main dropped the truncation on
2026-11-14 (`f9c87511`).

The owner, 2026-11-17 19:18 CET: "given the 7 page scan was given up as
'unrecoverable' with column/row losses every 46 print dots, recoverying
almost everything is no mean feat."

## 049.4 The defect

The repair's detector, laying each page's ground truth over the scan, found
the same dropped lines on every scan (measured, lab; table script, T2,
from the line lists `runs/machine-1/*-reinserted.lines.json`):

| scan | script | printer rows | printer cols | wandering cols | scanner joints | joint period px | page pitch px y / x | w px/dot rows / cols | irregular col gaps | rows / cols = p7 |
|---|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-1200-p1.tiff | v2 | 141 | 98 | 0 | 11 | 863.987 | 3.9224 / 3.9241 | 2.0048 / 2.0094 | 0 | True / True |
| stage5-cmy8-1200-p2.tiff | v2 | 141 | 98 | 0 | 11 | 863.988 | 3.9187 / 3.9103 | 2.0025 / 2.0025 | 0 | True / True |
| stage5-cmy8-1200-p3.tiff | v2 | 141 | 98 | 0 | 11 | 863.989 | 3.9237 / 3.9278 | 2.0057 / 2.0111 | 0 | True / True |
| stage5-cmy8-1200-p4.tiff | v2 | 141 | 98 | 1 | 11 | 864.022 | 3.9200 / 3.9132 | 2.0043 / 2.0042 | 0 | True / True |
| stage5-cmy8-1200-p5.tiff | v2 | 141 | 98 | 0 | 11 | 864.003 | 3.9241 / 3.9280 | 2.0064 / 2.0114 | 0 | True / True |
| stage5-cmy8-1200-p6.tiff | v2 | 141 | 98 | 0 | 11 | 863.971 | 3.9202 / 3.9145 | 2.0040 / 2.0046 | 0 | True / True |
| stage5-cmy8-1200-p7.tiff | v2 | 141 | 98 | 0 | 11 | 863.997 | 3.9209 / 3.9166 | 2.0051 / 2.0063 | 0 | True / True |
| stage5-cmy8-2400-p1.tiff | v2 | 141 | 98 | 0 | 11 | 1728.004 | 7.8483 / 7.8603 | 4.0096 / 4.0237 | 0 | True / True |
| stage5-cmy8-2400-p2.tiff | v2 | 141 | 98 | 1 | 11 | 1728.030 | 7.8405 / 7.8318 | 4.0075 / 4.0098 | 0 | True / True |
| stage5-cmy8-2400-p3.tiff | v2 | 141 | 98 | 0 | 11 | 1728.034 | 7.8484 / 7.8609 | 4.0099 / 4.0244 | 0 | True / True |
| stage5-cmy8-2400-p4.tiff | v2 | 141 | 98 | 0 | 11 | 1727.930 | 7.8412 / 7.8311 | 4.0067 / 4.0090 | 0 | True / True |
| stage5-cmy8-2400-p5.tiff | v2 | 141 | 98 | 0 | 11 | 1728.013 | 7.8483 / 7.8589 | 4.0090 / 4.0242 | 0 | True / True |
| stage5-cmy8-2400-p6.tiff | v2 | 141 | 98 | 0 | 11 | 1727.965 | 7.8409 / 7.8319 | 4.0097 / 4.0104 | 0 | True / True |
| stage5-cmy8-2400-p7.tiff | v1 | 141 | 98 | 11 | not in the file | not in the file | 7.8416 / 7.8333 | 4.0083 / 4.0107 | 0 | True / True |

"v2" stands for the table's "v2 (reinsert_lines.py (v1), changed)" and
"v1" for "v1 (no version field)". Wandering columns: v1's
`count_wandering`, v2's `wandering_not_inserted`; v1's 11 wandering column
lines are the scanner joints v2 separates. Every scan has the same
irregular row gaps, "11: 31,17,30,18,28,20,16,34,21,16,33" (cells). The
last column compares the row and column sets with page 7's at the same
resolution; the table's note: "Row set identical to page 7's (same
resolution) on 14 of 14 scans; column set on 14; both on 14", and the two
page-7 references hold the same row and column sets.

What it shows (measured):

- On all 14 scans, 141 printer row lines and 98 printer column lines, at
  the same cell indices as on page 7.
- The column lines have no irregular gap; the row lines have 11 irregular
  gaps of 16 to 34 cells, at the same places on every scan.
- A cell is two printer dots wide, so a dropped dot line thins a row or
  column of cells to one dot, and the grid after it steps by half a cell
  (lab: `reinsert/reinsert_lines.py:65`; `reinsert/README.txt:5-7`: "At
  each dropped line one cell is one dot high (or wide) instead of two, and
  everything after it sits about 4 px early").
- On page 1 at 2400 dpi, y, a step fit gives the smallest strip residual
  at a 4.0 px step, one 600-dpi dot: rms 0.298 px, against 1.098 px with
  no step (lab: `lab/dots-2400/verify/q_free.json`, `p1.y`; 0.29844691 and
  1.09784279 in the file).
- A periodic fit on pages 1, 4 and 7 at 2400 dpi gives a print scale f of
  0.978709 on x and 0.978708 on y (lab:
  `lab/dots-2400/channels/results.json`, `pages.pN.global_periodic_fit_y`
  and `_x`, `f`; T10d). The three pages share one line set (T2), so the
  three equal values are one fit repeated, not three that agree. The x fit
  is the well-determined one: it explains 0.718 to 0.759 of the strip
  variance, and its step size is about 4 px, one 600-dpi dot (4.007 to
  4.053 in absolute value, `Q_px_per_dot`). On y, where the row gaps are
  irregular, it explains only 0.194 to 0.197 and models the steps at about
  half a dot (1.912 to 1.967 px in absolute value, `Q_px_per_dot`); its
  agreement with x is weak evidence of one scale on both axes.
- That scale is one dot line dropped in 46.97 on each axis (T10d,
  1 / (1 - f)).
- On pages 2 and 5 at 2400 dpi, an isolated one-dot (narrow) cell is
  absent 0.293 to 0.409 of the time, against 0.036 to 0.123 for a full
  cell, over 12 page, axis and plane cases (lab:
  `lab/dots-2400/grid/results.json`, `pages.p2` and `p5`,
  `cost.*.*.groups.narrow` and `normal`, `iso_absent_share`).

The owner's reading of the thinned cells, as the transcript replays it on
2026-11-15 (16:09 CET; the original message's date is not in the data
points): "i'm guessing that the resize under 300 cells
per inch actually killed cells, since one-dot-toner is not really working
well...". The grid study's absence shares above agree with it. And on
2026-11-17 (19:45 CET): "the print line drop every 46 rows/columns destroys
address placement."

Placement cost, measured but confounded: the seven unrepaired 1200 dpi
scans on machine 4 took 156,985 place jobs for 998 poses (run.4939), the
repaired 2400 dpi page 7 alone on machine 1 took 2,824 for 1,043
(run-p7-reinserted.2258; T4). Page count, resolution, machine and tree all
differ, and the control on the untouched page 7 was not run (§049.13).

## 049.5 The cause

**Where** (inferred). The same lines on all seven pages at both
resolutions (T2) put the defect in the print raster, not in the scanner.
Ghostscript renders the PDF without it (`sheets.json` `gs_check`), so if
that file was printed, and the owner says it was, the lines were dropped
further down the print path, at a place not measured.

**The owner's reading**: "the dropped lines due to the on-printer
rescalined of the pdf on the office printer" (2026-11-17 19:24 CET); he
first raised it as a question on 2026-11-12 (16:52 CET): "i am wondering if
it is the pdf rendering on the altalink that introduces the dropped
lines...".

**The page.** The PDF's page box is `[0 0 595.2 841.92]` on all seven
pages (T10b). The file carries no print-scaling entry: `/PrintScaling`
occurs 0 times in it and `/ViewerPreferences` 0 times, and it holds no
compressed object stream that could hide one (T10b). The data field,
3328 x 2304 cells, sits inside the page box.

**What the printer reports about itself** (measured; table script, T10a,
from `scratch/e049/altalink-ipp-attributes.txt`, an `ipptool`
get-printer-attributes response of 2026-11-17, six days after the print;
the printer's state on 2026-11-11 is not in a file). The file is a copy,
the same sha256, of `<volume>/altalink-ipp-attributes.txt`, file
time 2026-11-17 22:06, the file the owner pointed to on 2026-11-17. Its
header names the request: `get-printer-attributes.test` against
`ipp://<ip>:631/ipp/print`.

| attribute | value |
|---|---|
| printer-make-and-model | Xerox AltaLink C8245 Color MFP |
| print-scaling-default | auto |
| print-scaling-supported | auto,auto-fit,fill,fit,none |
| pdf-fit-to-page-default | false |
| pdf-fit-to-page-supported | false |
| document-format-default | application/octet-stream |
| sides-default | one-sided |
| media-default | iso_a4_210x297mm |
| media-col-default media-size x-dimension (1/100 mm) | 21000 = 210.00 mm (width) |
| media-col-default media-size y-dimension (1/100 mm) | 29700 = 297.00 mm (height) |
| media-col-default media-left-margin (1/100 mm) | 200 = 2.00 mm |
| media-col-default media-right-margin (1/100 mm) | 200 = 2.00 mm |
| media-col-default media-top-margin (1/100 mm) | 400 = 4.00 mm |
| media-col-default media-bottom-margin (1/100 mm) | 200 = 2.00 mm |
| printer-current-time, as the file gives it | 5146-11-17T22:05:46+0100 |
| file modification time | 2026-11-17 22:11:33 CET |
| file sha256 | 73e2d7154c89f957ec22ed3b95331888b6647f762ab1b15ae263c59260c36bd7 |

Before this, the owner had looked at the AltaLink's web page (2026-11-17,
about 22:00 CET): "just checked, nothing visible. where should i look?
properties are pw protected, i have no access."

**What the standard says** (by the record: PWG 5100.13-2023). Section
6.5.29: the printer applies `print-scaling-default` when a job omits
`print-scaling`. Section 6.2.5: under the value `auto`, input pages larger
than the requested media are scaled by the `fit` method when the margins
are non-zero, and `fit` scales the document into the printable area of the
media and keeps its aspect ratio.

**The page against the media, and the fit that follows** (computed;
table script, T10c, from T10a and T10b):

| quantity | value |
|---|---|
| page width x height (mm) | 209.9733 x 297.0107 |
| media width x height (mm), IPP | 210.0000 x 297.0000 |
| page height minus media height | +0.0107 mm = +0.252 dots at 600 dpi (taller) |
| page width minus media width | -0.0267 mm = -0.630 dots at 600 dpi (narrower) |
| printable area width x height (mm): media less the four margins | 206.0000 x 291.0000 |
| fit scale by width: printable width / page width | 0.981077 |
| fit scale by height: printable height / page height | 0.979763 |
| the smaller of the two (fit keeps the aspect ratio) | 0.979763, by height |
| one dropped dot line in, at that scale: 1 / (1 - scale) | 49.41 |

The PDF's page is a quarter of a 600-dpi dot taller than A4 and 0.630 of a
dot narrower, so on its height it is larger than the media. A fit of that
page into the declared printable area gives 0.979763, one dot line in
49.41.

**Beside it, the measured scale** (table script, T10d, from
`lab/dots-2400/channels/results.json`):

| page | scan | f y | f x | one dropped line in (y) | one dropped line in (x) | printable height for f y (mm) | minus the printable height IPP reports (mm) | printable width for f x (mm) | minus the printable width IPP reports (mm) |
|---|---|---|---|---|---|---|---|---|---|
| p1 | stage5-cmy8-2400-p1.tiff | 0.978708 | 0.978709 | 46.97 | 46.97 | 290.6867 | -0.3133 | 205.5028 | -0.4972 |
| p4 | stage5-cmy8-2400-p4.tiff | 0.978708 | 0.978709 | 46.97 | 46.97 | 290.6867 | -0.3133 | 205.5028 | -0.4972 |
| p7 | stage5-cmy8-2400-p7.tiff | 0.978708 | 0.978709 | 46.97 | 46.97 | 290.6867 | -0.3133 | 205.5028 | -0.4972 |

The table script's note: "The fit scale is computed here from those two
files; the printer's own choice on this job is not in any file."

**What would agree, and what does not** (inferred, not tested). If the raw
job carried no `print-scaling`, the standard gives it the default `auto`;
the page is a quarter dot taller than A4; under `auto` that page would be
fitted into the printable area, by one scale on both axes. No file shows
that this happened. The x scale, the well-determined one, is 0.978709
against the computed 0.979763: it corresponds to a printable width of
205.5028 mm, 0.4972 mm less than the printer declares. The y fit gives
0.978708, a printable height 0.3133 mm less than declared, but it models
the row steps at about half a dot (§049.4), so the equality of the two
axes is weak evidence of one scale. The difference from the computed fit
is not explained. Against the premise: the job printed double-sided while
the printer's `sides-default` is `one-sided`, so the job or its queue
carried attributes that no file holds; the printer does not list
`print-scaling` among its job-creation attributes
(`altalink-ipp-attributes.txt`, `job-creation-attributes-supported`); the
project's registry gives this engine's print path as "raw 9100"
(`src/holo/devices/registry.py:132`), and over a raw socket no IPP job
attribute travels. The queue's protocol for `lpr -o raw` is not recorded.
Whether the raw job carried a `print-scaling` attribute is in no file.

**The print of 2026-11-12**, sent from Preview over IPP with scaling set
to 100 % by the owner's word, was measured on the console only (§049.2),
and no output was kept, so the record holds no number for it. By the
owner's word (2026-11-12 16:52 CET): "both of those images appear to have
the same size on paper." What page size and attributes Preview sent is in
no file, and the printer lists no `print-scaling` job-creation attribute,
so "scaling explicitly set to 100%" does not show what the printer
received. What this route does is not measured.

**On this engine, by route** (inferred). PostScript sent raw has verified
on this engine, in e046 (`experiments/046-altalink-cmy8-three-width.md:5`),
and this PDF sent raw came out reduced. Whether the PostScript sheets
printed at true size is not measured in the record: e046 gives no measure
of print scale.

**Another engine.** Experiment 039's VersaLink documents a PDF "Layout"
default of AUTO SCALE (`experiments/039-xerox-versalink-candidate-set.md:442`,
from research). Its ruler check of 0.9996 (`:543-545`) was on job 121,
sent over IPP with `print-scaling none`, an A4 raster on a Legal page on
Legal paper (`:215`). It does not test the `auto` default, and it says
nothing about this engine.

**Not tested.** That the quarter-dot overshoot is what sends the printer
down the fit branch: no print was made with `print-scaling=none`, or with
a page not taller than A4. The printer does not list `print-scaling` among
its job-creation attributes, so a job may not carry it; a PDF whose page
is not taller than A4 does not depend on that. Why the printer chose exactly this scale, and
whether a setting turns it off, are not known. A fit of the page to the
printable area is a working explanation from arithmetic only; the
cupsfilter check against the queue's printer description was not run
(§049.13).

## 049.6 The repair

**The idea** is the owner's (2026-11-12 16:38 CET): "could we take one 2400
dpi scan, and you identify the missing rows and columns and re-insert them
by duplicating the neighbouring scan rows/columns so we get back to 2400
dpi effective, and see what the receiver would do with that?"

**What the tool does** (lab: `reinsert/README.txt`, copied into
`experiments/049-stage5-cmy8-dropped-lines/reinsert/`). Three steps.
`detect` lays the page's ground truth over the scan: a page lock, a page
affine, then one local affine per 64 x 64-cell tile; each cell row and
column is matched as a template, each band is decoded alone by a
two-state Viterbi over the centre-to-centre gaps, and the thinned cells are
linked from band to band into lines; it writes the line list
(`.lines.json`). `apply` widens the scan: at each line it inserts whole
pixels that repeat the pixels just before the line, the thinned cell's one
dot, with no interpolation, rows first, then columns ("so every output px
is one scan px, unchanged"). `check` measures, on a sample of tiles, the
grid and the raw single-threshold cell error per toner before and after,
against a uniform lattice, and writes `.tiff.check.json`.

**It needs the ground truth.** Both scripts require `--gt`, the page's
ground truth, to find the lines (`reinsert_lines.py:1108`,
`reinsert_lines_v2.py:1825`). Version 2 also carries page 7's line list
from version 1 (`EXPECTED_ROWS`, `EXPECTED_COLS`, from line 81), used
only to compare its findings against (`expected_check`, lines 1297 to
1300), and both carry a start pitch of 7.844 px a cell at 2400 dpi
(`reinsert_lines_v2.py:74`, used as a start value at `:116`). The ground
truth reaches the repaired scans only through the line lists: `detect`
and `check` read `--gt`; `apply` reads the scan and the line list, not
`--gt` (`reinsert_lines_v2.py:1511-1515`; `reinsert_lines.py:909`), and
copies scan pixels only (`README.txt`).

**Two versions.** Version 2 separates the scanner joints from the printer
lines, fixes the warp where lines cross, and takes any resolution
(`README-v2.txt:4-14`). The owner ran version 1 on the 2400 dpi page 7 on
machine 1 on 2026-11-12. Version 2 made the other 13 twins on his order of the
same day (23:56 CET: "please generate 'reinserted' sheets for p1-p6 at 2400
dpi? and if you think it works, also at 1200dpi?"), by the batch
`pages/run_final.sh`, whose log gives every job rc=0 from 02:18:21 to
02:38:46 (the log's own clock, no zone written; the date 2026-11-13 is the
log's file time) (`experiments/049-stage5-cmy8-dropped-lines/README.md`).
Page 7 at 2400 dpi kept its version-1 twin, which run-p7-reinserted.2258
and ladder-p7-reinserted had already read (T2 script column; T4).

**What it did, per twin** (measured; table script, T3, from the
`.tiff.json` and `.tiff.check.json` of each twin; before / after):

| twin | rows inserted px | cols inserted px | output h x w px | cell pitch y / x px, before | after | median step at row lines px, before / after | at column lines | at joints | former thin cells (sample) |
|---|---|---|---|---|---|---|---|---|---|
| stage5-cmy8-1200-p1-reinserted.tiff | 283 | 197 + 22 joints | 14315 x 10427 | 3.9228 / 3.9257 | 4.0059 / 4.0172 | 2.098 / 0.151 | 1.989 / 0.130 | 1.747 / 0.260 | 17491 of 217088 |
| stage5-cmy8-1200-p2-reinserted.tiff | 282 | 196 + 21 joints | 14314 x 10425 | 3.9196 / 3.9131 | 4.0040 / 4.0050 | 2.006 / 0.191 | 2.045 / 0.135 | 1.791 / 0.310 | 17866 of 221184 |
| stage5-cmy8-1200-p3-reinserted.tiff | 283 | 197 + 21 joints | 14315 x 10426 | 3.9244 / 3.9285 | 4.0087 / 4.0212 | 2.101 / 0.176 | 2.029 / 0.118 | 1.868 / 0.268 | 17491 of 217088 |
| stage5-cmy8-1200-p4-reinserted.tiff | 283 | 196 + 22 joints | 14315 x 10426 | 3.9213 / 3.9154 | 4.0040 / 4.0065 | 2.078 / 0.182 | 2.143 / 0.144 | 1.843 / 0.241 | 17866 of 221184 |
| stage5-cmy8-1200-p5-reinserted.tiff | 283 | 197 + 21 joints | 14315 x 10426 | 3.9250 / 3.9313 | 4.0092 / 4.0232 | 2.064 / 0.135 | 2.070 / 0.152 | 1.789 / 0.238 | 17491 of 217088 |
| stage5-cmy8-1200-p6-reinserted.tiff | 283 | 196 + 22 joints | 14315 x 10426 | 3.9202 / 3.9168 | 4.0047 / 4.0087 | 1.969 / 0.171 | 2.119 / 0.118 | 1.725 / 0.319 | 17866 of 221184 |
| stage5-cmy8-1200-p7-reinserted.tiff | 283 | 197 + 21 joints | 14315 x 10426 | 3.9225 / 3.9190 | 4.0073 / 4.0066 | 1.921 / 0.180 | 2.095 / 0.108 | 1.730 / 0.302 | 17491 of 217088 |
| stage5-cmy8-2400-p1-reinserted.tiff | 565 | 394 + 37 joints | 28629 x 20847 | 7.8528 / 7.8523 | 8.0227 / 8.0450 | 4.077 / 0.367 | 4.081 / 0.264 | 3.632 / 0.413 | 17491 of 217088 |
| stage5-cmy8-2400-p2-reinserted.tiff | 565 | 393 + 38 joints | 28629 x 20847 | 7.8450 / 7.8235 | 8.0150 / 8.0129 | 4.113 / 0.341 | 4.138 / 0.225 | 3.509 / 0.495 | 17866 of 221184 |
| stage5-cmy8-2400-p3-reinserted.tiff | 565 | 394 + 36 joints | 28629 x 20846 | 7.8474 / 7.8538 | 8.0169 / 8.0420 | 4.089 / 0.346 | 4.107 / 0.202 | 3.378 / 0.326 | 17491 of 217088 |
| stage5-cmy8-2400-p4-reinserted.tiff | 565 | 393 + 36 joints | 28629 x 20845 | 7.8425 / 7.8302 | 8.0117 / 8.0151 | 4.120 / 0.375 | 4.124 / 0.271 | 3.357 / 0.384 | 17866 of 221184 |
| stage5-cmy8-2400-p5-reinserted.tiff | 565 | 394 + 38 joints | 28629 x 20848 | 7.8483 / 7.8563 | 8.0152 / 8.0442 | 4.180 / 0.394 | 4.089 / 0.263 | 3.426 / 0.437 | 17491 of 217088 |
| stage5-cmy8-2400-p6-reinserted.tiff | 565 | 393 + 37 joints | 28629 x 20846 | 7.8418 / 7.8354 | 8.0088 / 8.0166 | 3.883 / 0.359 | 4.045 / 0.267 | 3.428 / 0.340 | 17866 of 221184 |
| stage5-cmy8-2400-p7-reinserted.tiff | 565 | 437 | 28629 x 20853 | 7.8422 / 7.8374 | 8.0109 / 8.0228 | 3.872 / 0.362 | 4.145 / 0.264 | not in the file | 18045 of 217088 |

At 2400 dpi it inserted 565 rows and 393 or 394 columns plus 36 to 38 px
at the joints; version 1's page 7 got 437 columns (its 98 printer lines and
11 joints all inserted as lines). At 1200 dpi it inserted 282 or 283 rows
and 196 or 197 columns plus 21 or 22 px. At 2400 dpi the median step at the
row lines fell from 3.872 to 4.180 px to 0.341 to 0.394 px, and at the
column lines from 4.045 to 4.145 px to 0.202 to 0.271 px; at 1200 dpi from
1.921 to 2.101 px to 0.135 to 0.191 px (rows) and from 1.989 to 2.143 px to
0.108 to 0.152 px (columns).

**The raw single-threshold cell error per plane** (measured; table script,
T3, second table; before / after):

| twin | plane | all cells | former thinned cells | elsewhere | joint cells |
|---|---|---|---|---|---|
| stage5-cmy8-1200-p1-reinserted.tiff | C | 0.0944 / 0.0700 | 0.2545 / 0.2703 | 0.0803 / 0.0522 | 0.1146 / 0.1528 |
| stage5-cmy8-1200-p1-reinserted.tiff | M | 0.1129 / 0.0930 | 0.2561 / 0.2796 | 0.1003 / 0.0765 | 0.1319 / 0.1528 |
| stage5-cmy8-1200-p1-reinserted.tiff | Y | 0.1883 / 0.1722 | 0.3056 / 0.3115 | 0.1779 / 0.1600 | 0.2465 / 0.1910 |
| stage5-cmy8-1200-p2-reinserted.tiff | C | 0.1040 / 0.0849 | 0.2654 / 0.2913 | 0.0897 / 0.0666 | 0.1111 / 0.1076 |
| stage5-cmy8-1200-p2-reinserted.tiff | M | 0.1119 / 0.0918 | 0.2573 / 0.2827 | 0.0991 / 0.0750 | 0.1181 / 0.0955 |
| stage5-cmy8-1200-p2-reinserted.tiff | Y | 0.1874 / 0.1696 | 0.3028 / 0.3074 | 0.1772 / 0.1574 | 0.1997 / 0.1962 |
| stage5-cmy8-1200-p3-reinserted.tiff | C | 0.0880 / 0.0643 | 0.2477 / 0.2602 | 0.0740 / 0.0469 | 0.1059 / 0.1458 |
| stage5-cmy8-1200-p3-reinserted.tiff | M | 0.1085 / 0.0876 | 0.2547 / 0.2683 | 0.0957 / 0.0715 | 0.1493 / 0.1580 |
| stage5-cmy8-1200-p3-reinserted.tiff | Y | 0.1809 / 0.1624 | 0.3012 / 0.3017 | 0.1702 / 0.1500 | 0.2292 / 0.2170 |
| stage5-cmy8-1200-p4-reinserted.tiff | C | 0.0881 / 0.0740 | 0.2468 / 0.2745 | 0.0741 / 0.0562 | 0.0920 / 0.1181 |
| stage5-cmy8-1200-p4-reinserted.tiff | M | 0.0986 / 0.0813 | 0.2484 / 0.2658 | 0.0854 / 0.0649 | 0.1285 / 0.1597 |
| stage5-cmy8-1200-p4-reinserted.tiff | Y | 0.1753 / 0.1595 | 0.2972 / 0.3014 | 0.1646 / 0.1469 | 0.1632 / 0.1997 |
| stage5-cmy8-1200-p5-reinserted.tiff | C | 0.0995 / 0.0754 | 0.2596 / 0.2767 | 0.0852 / 0.0575 | 0.1979 / 0.1667 |
| stage5-cmy8-1200-p5-reinserted.tiff | M | 0.1160 / 0.0942 | 0.2586 / 0.2776 | 0.1033 / 0.0780 | 0.1736 / 0.1146 |
| stage5-cmy8-1200-p5-reinserted.tiff | Y | 0.1880 / 0.1694 | 0.3041 / 0.3057 | 0.1776 / 0.1573 | 0.2726 / 0.2014 |
| stage5-cmy8-1200-p6-reinserted.tiff | C | 0.0891 / 0.0724 | 0.2531 / 0.2813 | 0.0747 / 0.0541 | 0.0694 / 0.0503 |
| stage5-cmy8-1200-p6-reinserted.tiff | M | 0.0950 / 0.0788 | 0.2435 / 0.2739 | 0.0819 / 0.0616 | 0.1059 / 0.1059 |
| stage5-cmy8-1200-p6-reinserted.tiff | Y | 0.1683 / 0.1503 | 0.2851 / 0.2875 | 0.1580 / 0.1381 | 0.1806 / 0.1753 |
| stage5-cmy8-1200-p7-reinserted.tiff | C | 0.0892 / 0.0742 | 0.2490 / 0.2728 | 0.0752 / 0.0567 | 0.0972 / 0.0990 |
| stage5-cmy8-1200-p7-reinserted.tiff | M | 0.0965 / 0.0768 | 0.2460 / 0.2745 | 0.0833 / 0.0594 | 0.1406 / 0.0920 |
| stage5-cmy8-1200-p7-reinserted.tiff | Y | 0.1683 / 0.1541 | 0.2835 / 0.2876 | 0.1582 / 0.1424 | 0.1753 / 0.1476 |
| stage5-cmy8-2400-p1-reinserted.tiff | C | 0.0778 / 0.0557 | 0.2341 / 0.2920 | 0.0638 / 0.0347 | 0.1388 / 0.0928 |
| stage5-cmy8-2400-p1-reinserted.tiff | M | 0.0974 / 0.0763 | 0.2474 / 0.2939 | 0.0841 / 0.0568 | 0.1305 / 0.1360 |
| stage5-cmy8-2400-p1-reinserted.tiff | Y | 0.1734 / 0.1509 | 0.2908 / 0.3022 | 0.1629 / 0.1375 | 0.2013 / 0.1700 |
| stage5-cmy8-2400-p2-reinserted.tiff | C | 0.0829 / 0.0609 | 0.2416 / 0.3040 | 0.0688 / 0.0393 | 0.0938 / 0.0790 |
| stage5-cmy8-2400-p2-reinserted.tiff | M | 0.0897 / 0.0685 | 0.2316 / 0.2833 | 0.0771 / 0.0494 | 0.0990 / 0.0894 |
| stage5-cmy8-2400-p2-reinserted.tiff | Y | 0.1697 / 0.1473 | 0.2839 / 0.3002 | 0.1596 / 0.1338 | 0.1814 / 0.1649 |
| stage5-cmy8-2400-p3-reinserted.tiff | C | 0.0769 / 0.0547 | 0.2326 / 0.2824 | 0.0628 / 0.0344 | 0.1464 / 0.1172 |
| stage5-cmy8-2400-p3-reinserted.tiff | M | 0.0977 / 0.0758 | 0.2366 / 0.2747 | 0.0852 / 0.0581 | 0.1546 / 0.1241 |
| stage5-cmy8-2400-p3-reinserted.tiff | Y | 0.1735 / 0.1534 | 0.2919 / 0.3022 | 0.1629 / 0.1402 | 0.2163 / 0.1684 |
| stage5-cmy8-2400-p4-reinserted.tiff | C | 0.0833 / 0.0641 | 0.2405 / 0.2836 | 0.0693 / 0.0446 | 0.1357 / 0.1016 |
| stage5-cmy8-2400-p4-reinserted.tiff | M | 0.0920 / 0.0689 | 0.2354 / 0.2758 | 0.0791 / 0.0506 | 0.1514 / 0.0947 |
| stage5-cmy8-2400-p4-reinserted.tiff | Y | 0.1713 / 0.1511 | 0.2883 / 0.3034 | 0.1610 / 0.1376 | 0.1680 / 0.1611 |
| stage5-cmy8-2400-p5-reinserted.tiff | C | 0.0920 / 0.0672 | 0.2536 / 0.2865 | 0.0774 / 0.0477 | 0.1547 / 0.0891 |
| stage5-cmy8-2400-p5-reinserted.tiff | M | 0.1090 / 0.0860 | 0.2511 / 0.2851 | 0.0962 / 0.0682 | 0.1539 / 0.1305 |
| stage5-cmy8-2400-p5-reinserted.tiff | Y | 0.1835 / 0.1637 | 0.2971 / 0.3097 | 0.1733 / 0.1507 | 0.2234 / 0.1891 |
| stage5-cmy8-2400-p6-reinserted.tiff | C | 0.0774 / 0.0627 | 0.2390 / 0.2991 | 0.0632 / 0.0419 | 0.0712 / 0.0660 |
| stage5-cmy8-2400-p6-reinserted.tiff | M | 0.0836 / 0.0672 | 0.2261 / 0.2866 | 0.0710 / 0.0479 | 0.0903 / 0.0781 |
| stage5-cmy8-2400-p6-reinserted.tiff | Y | 0.1605 / 0.1413 | 0.2738 / 0.2880 | 0.1506 / 0.1284 | 0.1493 / 0.1510 |
| stage5-cmy8-2400-p7-reinserted.tiff | C | 0.0796 / 0.0634 | 0.2327 / 0.2846 | 0.0658 / 0.0434 | not in the file |
| stage5-cmy8-2400-p7-reinserted.tiff | M | 0.0857 / 0.0682 | 0.2280 / 0.2857 | 0.0728 / 0.0485 | not in the file |
| stage5-cmy8-2400-p7-reinserted.tiff | Y | 0.1612 / 0.1442 | 0.2746 / 0.2874 | 0.1509 / 0.1312 | not in the file |

The error over all cells fell on all 42 twin-and-plane pairs, from 0.0769
to 0.1883 down to 0.0547 to 0.1722. **On the former thinned cells it rose
on all 42**, from 0.2261 to 0.3056 up to 0.2602 to 0.3115: the repair puts
the grid back, but a thinned cell's inserted pixels repeat its one dot,
and the check reads those cells worse than before.

**A control** (measured, lab: `lab/dots-2400/reinsert/verify/m-B5.json` and
`m-B.json`, `after.row_rms`, `col_rms`, `row_lines.J_med`; crop B of page 7,
[16900, 6000, 3000, 3000]). With every line moved by 5 cells the grid stayed
broken: rms 1.654 and 1.739 px, median step 4.959 px. At the right lines
the rms was 0.504 and 0.461 px and the step 0.406 px.

## 049.7 The chain of runs to the close

**Two machines, two trees.** The receiver ran on two trees: machine 4's
`release-1-101-g408693af` (commit of 2026-11-09) and machine 1's
`release-1-110-g8b26bd3d` (commit of 2026-11-12). Both are older than main
at the time of writing: both are ancestors of main's `7c478db4`, and main
has since changed placement (§049.3; `f9c87511` and the merge `7c478db4`).
Every run's tree file records `HOLO3_COLOR_ROW_ADOPT=last` (T4). Machine 1 has 64 GB and ran 8 workers; machine 4
ran 14 (by the record: `analyzer/README.md:1016-1017`;
`measure/ladder2-pbrl-weight/README.md:302`; workers from T4). The analyzer
passes record no tree.

**The runs on the repaired page 7, on machine 1.** run-p7-reinserted.2258
read the repaired 2400 dpi page 7 alone and fresh and ended open at
3,725 after 1:58:40; the owner had stopped it (2026-11-12 20:08 CET: "the
analyzer command line building on top of the interrupted receiver run").
ladder-p7-reinserted added 346, for 4,071 (T4, T5, T6, T9); it ended by
itself, at a generation that earned nothing (T5: g6+0).

**The merge.** The owner's proposal (2026-11-13 11:29 CET): "my optimum
would be to bring over the tile certificates from all possible sources,
and then kick off the new receiver with that facts for resumption?".
`merge_certificates.py` (sha256 `e5acc90219d1df37…`, T1b) copies a base
snapshot verbatim and appends only the certificates of other snapshots. Its
manifest gives the base `ladder-p7-reinserted/facts.npz` and the source
`m4-ladder-pass2-facts.npz` (ladder-pass2's facts from machine 4). The base
was written by `analyzer export-facts` from run-p7-reinserted.2258's
snapshot and the pass's ledger, run by the owner on machine 1 (2026-11-13
11:56 CET; the commands below). The merge added 3,010 certificates, 656 of them analyzer mints,
to the 4,071, for 7,081 (T6). On machine 1 run-all-reinserted.66563 read all
14 twins, resumed the 7,081 and ended open at 7,886 after 0:55:53; the
owner had planned to stop it once the images were copied to machine 4 (12:22
CET: "will ctrl-c the job when the image materials are copied").

**The first close, on machine 4.** The owner moved the run to machine 4 for its
power (2026-11-13 12:22 CET), where run-all-reinserted-machine-4.20473 resumed the
7,886, certified 18,301 more and **VERIFIED at 26,187 on 2026-11-13 at
21:24:52 CET, after 8:28:43** (T4, T6, T9). It ran without `--complete` and
stopped when it verified.

**The origins of the first close** (measured; table script, T6, the sums
under the chain): the step that first certified each of the 26,187
certificates in the chain that leads to the close.

- analyzer = ladder-pass2 656 + ladder-p7-reinserted 346 = 1,002
- receiver on repaired scans = run-p7-reinserted.2258 3,725 + run-all-reinserted.66563 805 + run-all-reinserted-machine-4.20473 18,301 = 22,831
- receiver on unrepaired scans = run.4939 524 + run-2.6182 884 + run-3.10060 946 = 2,354
- total = 1,002 + 22,831 + 2,354 = 26,187

The machine 4 run stopped when it verified, and the runs on repaired scans never
re-earned the certificates they carried, so 22,831 below K does not tell
whether the repaired scans alone would have closed (not known). Every
certificate in the chain was first earned from these scans, or from facts
read off them; the one input from outside the paper is each page's ground
truth, used in the repair, which reached the repaired scans only through
the line lists (inferred, from T6's origins and §049.6). This answers the
owner's question of §049.0: the chain as a whole closed from these scans
and the ground truth used in the repair, from no other facts; no run
closed fresh: the closing run resumed 7,886 certificates earned by earlier
runs and passes.

The certificates carried over from unrepaired scans passed the fountain's
consistency check: ladder-all-reinserted's close checked and proved the
29,496 certificates of its set, which include the 2,354, and found 550,541
consistent and 0 inconsistent (T5).

**After the first close.** Machine 4 ran three more receiver runs and six
analyzer passes, joined by two union folders and two exports (T6). One
receiver run, .37206, has only its argv, which names facts
(`ladder-all-reinserted/facts.npz`) written nine minutes after it started
(T9: argv 10:00:44 CET, the facts' manifest 10:09:51 CET on 2026-11-15); the
next run, .37264, started at 10:09:52 CET with the same argv, byte for byte. The passes
`-max` and `-2b` both built on the union of `-2` and were joined by
export-3. run-all-reinserted-final.55092 replayed 38,892 and earned none,
and ladder-all-reinserted-arms added the last 7.

**The receiver runs** (measured; table script, T4). Tree:
`408693af` is `release-1-101-g408693af78dd804242d4d4e8df96bf40b4fd0e39`,
`8b26bd3d` is `release-1-110-g8b26bd3d78bdc00a78db6c2c109ecec9a8e39103`, each
with `HOLO3_COLOR_ROW_ADOPT=last`. cpu s: the report's
plugins and the events' JobDone agree on every row, given once. Jobs queued
at stop: report.json's scheduler.plugins[].queued summed, in flight
.inflight summed; each equals the last EngineStat of the run's events.jsonl
(the table script's reconciliations).

| run (time order) | machine | tree | captures (declared dpi; repaired) | resumed from | workers | replayed at start | certified at end (total by plane) | this run by plane | status | place jobs / poses | refine.color poses | cpu s | report pages | jobs queued at stop (in flight) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| run.4939 | machine 4 | 408693af | 7 @ 1200 x7; repaired 0 | none (fresh) | 14 | none (report: null) | 650 (C 334 M 0 Y 316) | C 334 M 0 Y 316 | open | 156,985 / 998 | 238 | 102,849.3 | [0, 1, 2, 3, 4, 5, 6] | 8,997 (0 in flight) |
| run-2.6182 | machine 4 | 408693af | 14 @ 1200 x7, 2400 x7; repaired 0 | run.4939 | 14 | 650 | 1,608 (C 813 M 26 Y 769) | C 479 M 26 Y 453 | open | 363,638 / 2,012 | 1,003 | 286,034.6 | [0, 1, 2, 3, 4, 5, 6] | 0 (0 in flight) |
| run-3.10060 | machine 4 | 408693af | 14 @ 1177 x7, 2353 x7; repaired 0 | run-2.6182 | 14 | 1,608 | 2,690 (C 1,354 M 39 Y 1,297) | C 541 M 13 Y 528 | open | 263,579 / 2,409 | 1,352 | 236,903.5 | [0, 1, 2, 3, 4, 5, 6, 7] | 0 (0 in flight) |
| run-p7-reinserted.2258 | machine 1 | 8b26bd3d | 1 @ 2400 x1; repaired 1 | none (fresh) | 8 | none (report: null) | 3,725 (C 1,484 M 699 Y 1,542) | C 1,484 M 699 Y 1,542 | open | 2,824 / 1,043 | 878 | 45,731.4 | [0, 6] | 11,198 (0 in flight) |
| run-all-reinserted.66563 | machine 1 | 8b26bd3d | 14 @ 1200 x7, 2400 x7; repaired 14 | facts-all-sources.npz | 8 | 7,081 | 7,886 (C 3,230 M 924 Y 3,732) | C 248 M 7 Y 550 | open | 6,294 / 3,696 | 0 | 18,181.8 | [0, 1, 2, 3, 4, 5, 6] | 108,365 (0 in flight) |
| run-all-reinserted-machine-4.20473 | machine 4 | 408693af | 14 @ 1200 x7, 2400 x7; repaired 14 | run-all-reinserted.66563 | 14 | 7,886 | 26,187 (C 10,105 M 5,215 Y 10,867) | C 6,875 M 4,291 Y 7,135 | verified sha a54ffb5e418d0489 9,703,936 B | 38,316 / 8,285 | 10,036 | 310,523.6 | [0, 1, 2, 3, 4, 5, 6] | 76,190 (13 in flight) |
| run-all-reinserted-complete.37206 | machine 4 | 408693af | 14 @ 1200 x7, 2400 x7; repaired 14 | ladder-all-reinserted | 14 | not in the file | not in the file | not in the file | not in the file | not in the file | not in the file | not in the file | not in the file | not in the file |
| run-all-reinserted-complete.37264 | machine 4 | 408693af | 14 @ 1200 x7, 2400 x7; repaired 14 | ladder-all-reinserted | 14 | 29,496 | 29,613 (C 10,631 M 7,032 Y 11,950) | C 25 M 57 Y 35 | verified sha a54ffb5e418d0489 9,703,936 B | 15,063 / 0 | 555 | 381,308.4 | [0] | 17,076 (0 in flight) |
| run-all-reinserted-union | machine 4 | analyzer union-base folder, no receiver run | facts ladder-all-reinserted-2/facts.npz (59,110 facts) | | | | | | | | | | | |
| run-all-reinserted-union-2 | machine 4 | analyzer union-base folder, no receiver run | facts export-3/facts.npz (60,077 facts) | | | | | | | | | | | |
| run-all-reinserted-final.55092 | machine 4 | 408693af | 14 @ 1200 x7, 2400 x7; repaired 14 | export-4 | 14 | 38,892 | 38,892 (C 12,940 M 12,903 Y 13,049) | C 0 M 0 Y 0 | verified sha a54ffb5e418d0489 9,703,936 B | 5,605 / 0 | 128 | 21,099.2 | [0] | 0 (0 in flight) |

The union folders' report.json and argv are copies of
run-all-reinserted-complete.37264's. No report or event field holds a wall
time; T9 gives the file times.

What was left to do when each run stopped (T4, jobs queued at stop):
run.4939 stopped with 8,997 jobs queued; run-2.6182 and run-3.10060 with
none queued and none in flight, so both ran out of work;
run-p7-reinserted.2258 with 11,198 queued; run-all-reinserted.66563 with
108,365 queued; run-all-reinserted-machine-4.20473, which stopped when it
verified, with 76,190 queued and 13 in flight; .37206 left no report, so
its queue is not in the file; run-all-reinserted-complete.37264 with
17,076 queued; run-all-reinserted-final.55092 with none queued and none in
flight, so it ran out of work.

**The analyzer passes** (measured; table script, T5). Every pass's log
names its rules and rungs; the "profile" column gives the profile, the
number of arms, the workers and the most generations allowed.

| pass (time order) | machine | built on (set, certificates) | targets (header); open in base | pages of its mints | profile; arms; workers; generations at most | generations run (ledger) | per generation (log) | earned (mints) | close.json | wall (log) | peak memory (log) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ladder-pass1 | machine 4 | run.4939 (650) | 16,405; 38,662 | none | everything; 13; 14; 8 | not in the file | g0 unfinished | 0 | not in the file | stopped at 0:02:17 (no 'pass done') | 1.99 GB |
| ladder-pass2 | machine 4 | run-3.10060 (2,690) | 28,831; 36,622 | 0,1,2,3,4,5,6 | everything; 13; 14; 8 | 2 | g0+660, g1+63 | 723 | open; total 3,413 = production 2,690 + analyzer 723; consistency checked False | 18:14:44 | 36.85 GB |
| ladder-p7-reinserted | machine 1 | run-p7-reinserted.2258 (3,725) | 1,891; 35,587 | 6 | everything; 13; 8; 8 | 7 | g0+268, g1+55, g2+13, g3+5, g4+3, g5+2, g6+0 | 346 | open; total 4,071 = production 3,725 + analyzer 346; consistency checked False | 5:45:43 | 5.47 GB |
| ladder-all-reinserted | machine 4 | run-all-reinserted-machine-4.20473 (26,187) | 13,125; 13,125 | 0,1,2,3,4,5,6 | everything; 13; 14; 8 | 8 | g0+2407, g1+594, g2+186, g3+66, g4+29, g5+10, g6+11, g7+6 | 3,309 | verified; total 29,496 = production 26,187 + analyzer 3,309; proven True, redundant 66,323, consistent 550,541, inconsistent 0 | 13:12:21 | 38.84 GB |
| ladder-all-reinserted-2 | machine 4 | run-all-reinserted-complete.37264 (29,613) | 911; 9,699 | 0 | everything; 13; 14; 16 | 4 | g0+27, g1+9, g2+1, g3+0 | 37 | verified; total 29,650 = production 29,613 + analyzer 37; proven True, redundant 69,323, consistent 553,541, inconsistent 0 | 0:45:21 | 10.65 GB |
| ladder-all-reinserted-max | machine 4 | run-all-reinserted-union (set ladder-all-reinserted-2, 29,650) | 874; 9,662 | 0 | everything+patch+pure+cli; 19; 14; 32 | 5 | g0+689, g1+142, g2+12, g3+3, g4+0 | 846 | verified; total 30,496 = production 29,650 + analyzer 846; proven True, redundant 86,503, consistent 570,721, inconsistent 0 | 0:56:54 | 12.39 GB |
| ladder-all-reinserted-2b | machine 4 | run-all-reinserted-union (set ladder-all-reinserted-2, 29,650) | 8,788; 9,662 | 1,2,3,4,5,6 | everything; 13; 14; 16 | 5 | g0+86, g1+24, g2+10, g3+1, g4+0 | 121 | verified; total 29,771 = production 29,650 + analyzer 121; proven True, redundant 71,644, consistent 555,862, inconsistent 0 | 6:47:36 | 31.10 GB |
| ladder-all-reinserted-max-2 | machine 4 | run-all-reinserted-union-2 (set export-3, 30,617) | 8,695; 8,695 | 1,2,3,4,5,6 | everything+patch+pure+cli; 19; 14; 32 | 10 | g0+5389, g1+1889, g2+681, g3+202, g4+66, g5+31, g6+10, g7+4, g8+3, g9+0 | 8,275 | verified; total 38,892 = production 30,617 + analyzer 8,275; proven True, redundant 254,432, consistent 738,650, inconsistent 0 | 19:47:58 | 45.67 GB |
| ladder-all-reinserted-arms | machine 4 | run-all-reinserted-final.55092 (38,892) | 420; 420 | 3,4,5,6 | everything+patch+pure+cli; 21; 14; 32 | 3 | g0+5, g1+2, g2+0 | 7 | verified; total 38,899 = production 38,892 + analyzer 7; proven True, redundant 254,575, consistent 738,793, inconsistent 0 | 0:46:13 | 26.88 GB |

The table script's note: "The pages a pass targeted are not in its header
(the --pages flag is not recorded)"; the pages column gives the pages its
mints fall on. The command lines of the passes are not kept in their
records.

**The commands as given and run**, from the transcript's data points
(times in CET). "Given" means the command was handed to the owner; the
data point does not show it typed. Where the data point holds a line only
in part, it is quoted as far as it goes. Each line below follows
`PYTHONPATH=src:. env/bin/python` in the data point. The `scratch/typed-11-11/`
paths are on machine 4, except in the two commands run on machine 1
(ladder-p7-reinserted and the merge's base); the copies of machine 4's run,
pass, union and export folders they name are under
`scratch/e049/runs/machine-4/<name>/` on machine 1 (small files only, no full
ledgers or snapshots).

- ladder-pass1, given 2026-11-12 01:01:
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run.4939 --targets residue --profile everything --fixed-point --max-generations 8 --workers 14 --out scratch/typed-11-11/ladder-pass1`
- ladder-pass2: no command line in the data points.
- ladder-p7-reinserted, given 2026-11-12 20:09; a process list of that
  night shows it running:
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-p7-reinserted.2258 --targets residue --profile everything --fixed-point --max-generations 8 --workers 8 --out scratch/typed-11-11/ladder-p7-reinserted`
- The merge's base, run by the owner on machine 1, 2026-11-13 11:56 (in part;
  the data point names the ledger `ladder-p7-reinserted/ledger.jsonl` and
  the output `ladder-p7-reinserted/facts.npz`; "3725 + 346 = 4071
  certificates"):
  `-m analyzer export-facts --snapshot scratch/typed-11-11/run-p7-reinserted.2258/facts.npz`
- ladder-all-reinserted, given 2026-11-13 21:24 (the owner, 2026-11-15:
  "it ran nicely"):
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-all-reinserted-machine-4.20473 --targets residue --profile everything --fixed-point --max-generations 8 --workers 14 --out scratch/typed-11-11/ladder-all-reinserted 2>&1 | tee -i scratch/typed-11-11/ladder-all-reinserted.log`
- its export, given 2026-11-15 09:59:
  `-m analyzer export-facts --snapshot scratch/typed-11-11/run-all-reinserted-machine-4.20473/facts.npz --ledger scratch/typed-11-11/ladder-all-reinserted/ledger.jsonl --out scratch/typed-11-11/ladder-all-reinserted/facts.npz | tail -1`
- ladder-all-reinserted-2, given 2026-11-15 18:29; the owner's paste of
  19:35 shows it started on machine 4 (in part):
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-all-reinserted-complete.37264 --targets residue --profile everything --fixed-point --max-generations 16 --workers 14 --out scratch/typed-11-11/ladder-all-reinserted-2`
- its export, given 2026-11-15 18:51:
  `-m analyzer export-facts --snapshot scratch/typed-11-11/run-all-reinserted-complete.37264/facts.npz --ledger scratch/typed-11-11/ladder-all-reinserted-2/ledger.jsonl --out scratch/typed-11-11/ladder-all-reinserted-2/facts.npz`
- ladder-all-reinserted-max, given 2026-11-15 18:51 (in part):
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-all-reinserted-union --targets residue --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --cover-fraction 0.5`
- ladder-all-reinserted-2b, given 2026-11-15 20:02:
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-all-reinserted-union --pages 1,2,3,4,5,6 --targets residue --profile everything --fixed-point --max-generations 16 --workers 14 --out scratch/typed-11-11/ladder-all-reinserted-2b`
- export-3, given 2026-11-15 20:02:
  `-m analyzer export-facts --snapshot scratch/typed-11-11/ladder-all-reinserted-2/facts.npz --ledger scratch/typed-11-11/ladder-all-reinserted-max/ledger.jsonl --ledger scratch/typed-11-11/ladder-all-reinserted-2b/ledger.jsonl --out scratch/typed-11-11/export-3/facts.npz`
- ladder-all-reinserted-max-2, given 2026-11-15 20:02 (in part):
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-all-reinserted-union-2 --pages 0,1,2,3,4,5,6 --targets residue --profile everything+patch+pure`
- export-4, given 2026-11-15 20:02:
  `-m analyzer export-facts --snapshot scratch/typed-11-11/export-3/facts.npz --ledger scratch/typed-11-11/ladder-all-reinserted-max-2/ledger.jsonl --out scratch/typed-11-11/export-4/facts.npz`
- ladder-all-reinserted-arms, given 2026-11-17 13:12 (in part):
  `-u -m analyzer ladder --run-dir scratch/typed-11-11/run-all-reinserted-final.55092 --pages 0,1,2,3,4,5,6 --targets residue --profile everything+patch+pure --arms subtract+offset`

**The chain, step by step** (measured; table script, T6; "first certified"
counts a certificate for the step that first certified it):

| step (time order) | kind | machine | builds on | before | after | difference | where the difference came from |
|---|---|---|---|---|---|---|---|
| run.4939 | receiver | machine 4 | none | 0 | 650 | 650 | first certified in its events.jsonl; by source: tiles/scan 504; tiles/planek150 86; tiles/retry150 59; tiles/swim150 1; by plane C 334 M 0 Y 316 |
| ladder-pass1 | pass | machine 4 | run.4939 | 650 | 650 | 0 | its mints.jsonl; by plane C 0 M 0 Y 0 |
| run-2.6182 | receiver | machine 4 | run.4939 | 650 | 1,608 | 958 | first certified in its events.jsonl; by source: tiles/scan 464; tiles/planek150 238; tiles/union 174; tiles/retry150 66; tiles/local150 10; tiles/swim150 6; by plane C 479 M 26 Y 453 |
| run-3.10060 | receiver | machine 4 | run-2.6182 | 1,608 | 2,690 | 1,082 | first certified in its events.jsonl; by source: tiles/scan 799; tiles/planek150 186; tiles/retry150 89; tiles/swim150 6; tiles/local150 2; by plane C 541 M 13 Y 528 |
| ladder-pass2 | pass | machine 4 | run-3.10060 | 2,690 | 3,413 | 723 | its mints.jsonl; by plane C 311 M 8 Y 404 |
| run-p7-reinserted.2258 | receiver | machine 1 | none | 0 | 3,725 | 3,725 | first certified in its events.jsonl; by source: tiles/scan 1,943; tiles/local150 851; tiles/planek150 804; tiles/retry150 84; tiles/swim150 43; by plane C 1,484 M 699 Y 1,542 |
| ladder-p7-reinserted | pass | machine 1 | run-p7-reinserted.2258 | 3,725 | 4,071 | 346 | its mints.jsonl; by plane C 42 M 177 Y 127 |
| facts-all-sources.npz | merge | machine 1 | ladder-p7-reinserted | 4,071 | 7,081 | 3,010 | taken from ladder-pass2; by origin: run-3.10060 946; run-2.6182 884; ladder-pass2 656; run.4939 524; by plane C 1,456 M 41 Y 1,513 |
| run-all-reinserted.66563 | receiver | machine 1 | facts-all-sources.npz | 7,081 | 7,886 | 805 | first certified in its events.jsonl; by source: tiles/scan 740; tiles/retry150 65; by plane C 248 M 7 Y 550 |
| run-all-reinserted-machine-4.20473 | receiver | machine 4 | run-all-reinserted.66563 | 7,886 | 26,187 | 18,301 | first certified in its events.jsonl; by source: tiles/scan 8,513; tiles/planek150 3,702; tiles/local150 3,345; tiles/union 2,027; tiles/retry150 497; tiles/swim150 217; by plane C 6,875 M 4,291 Y 7,135 |
| ladder-all-reinserted | pass | machine 4 | run-all-reinserted-machine-4.20473 | 26,187 | 29,496 | 3,309 | its mints.jsonl; by plane C 501 M 1,760 Y 1,048 |
| run-all-reinserted-complete.37206 | receiver | machine 4 | ladder-all-reinserted | 29,496 | not in the file | not in the file | no events.jsonl or report.json copied: the run left no record |
| run-all-reinserted-complete.37264 | receiver | machine 4 | ladder-all-reinserted | 29,496 | 29,613 | 117 | first certified in its events.jsonl; by source: tiles/planek150 92; tiles/local150 13; tiles/swim150 6; tiles/retry150 4; tiles/scan 1; tiles/union 1; by plane C 25 M 57 Y 35 |
| ladder-all-reinserted-2 | pass | machine 4 | run-all-reinserted-complete.37264 | 29,613 | 29,650 | 37 | its mints.jsonl; by plane C 8 M 22 Y 7 |
| run-all-reinserted-union | union | machine 4 | ladder-all-reinserted-2 | 29,650 | 29,650 | 0 | a link to the facts it names, nothing added |
| ladder-all-reinserted-max | pass | machine 4 | run-all-reinserted-union | 29,650 | 30,496 | 846 | its mints.jsonl; by plane C 203 M 598 Y 45 |
| ladder-all-reinserted-2b | pass | machine 4 | run-all-reinserted-union | 29,650 | 29,771 | 121 | its mints.jsonl; by plane C 20 M 56 Y 45 |
| export-3 | export | machine 4 | ladder-all-reinserted-2 | 29,650 | 30,617 | 967 | the mints of ladder-all-reinserted-max, ladder-all-reinserted-2b; by origin: ladder-all-reinserted-max 846; ladder-all-reinserted-2b 121; by plane C 223 M 654 Y 90 |
| run-all-reinserted-union-2 | union | machine 4 | export-3 | 30,617 | 30,617 | 0 | a link to the facts it names, nothing added |
| ladder-all-reinserted-max-2 | pass | machine 4 | run-all-reinserted-union-2 | 30,617 | 38,892 | 8,275 | its mints.jsonl; by plane C 2,078 M 5,195 Y 1,002 |
| export-4 | export | machine 4 | export-3 | 30,617 | 38,892 | 8,275 | the mints of ladder-all-reinserted-max-2; by plane C 2,078 M 5,195 Y 1,002 |
| run-all-reinserted-final.55092 | receiver | machine 4 | export-4 | 38,892 | 38,892 | 0 | first certified in its events.jsonl; by plane C 0 M 0 Y 0 |
| ladder-all-reinserted-arms | pass | machine 4 | run-all-reinserted-final.55092 | 38,892 | 38,899 | 7 | its mints.jsonl; by plane C 2 M 5 Y 0 |

Certificates at the end state, by origin (T6):

- analyzer = ladder-pass2 656 + ladder-p7-reinserted 346 + ladder-all-reinserted 3,309 + ladder-all-reinserted-2 37 + ladder-all-reinserted-max 846 + ladder-all-reinserted-2b 121 + ladder-all-reinserted-max-2 8,275 + ladder-all-reinserted-arms 7 = 13,597
- receiver on repaired scans = run-p7-reinserted.2258 3,725 + run-all-reinserted.66563 805 + run-all-reinserted-machine-4.20473 18,301 + run-all-reinserted-complete.37264 117 = 22,948
- receiver on unrepaired scans = run.4939 524 + run-2.6182 884 + run-3.10060 946 = 2,354
- total = 13,597 + 22,948 + 2,354 = 38,899

**The times** (measured; table script, T9; file times kept by the copy, in
CET; a receiver run starts at its argv file and ends at its report.json; a
pass starts at its mints.jsonl time less the footer's seconds and ends at
its console log's last write):

| step (time order) | kind | machine | start | end | end - start |
|---|---|---|---|---|---|
| run.4939 | receiver | machine 4 | 2026-11-11 23:08:30 | 2026-11-12 01:16:22 | 2:07:52 |
| ladder-pass1 | pass | machine 4 | 2026-11-12 01:17:14 | 2026-11-12 01:19:31 | 0:02:17 |
| run-2.6182 | receiver | machine 4 | 2026-11-12 01:24:07 | 2026-11-12 07:19:04 | 5:54:57 |
| run-3.10060 | receiver | machine 4 | 2026-11-12 11:57:19 | 2026-11-12 17:04:58 | 5:07:39 |
| ladder-pass2 | pass | machine 4 | 2026-11-12 17:06:19 | 2026-11-13 11:25:46 | 18:19:27 |
| run-p7-reinserted.2258 | receiver | machine 1 | 2026-11-12 18:05:45 | 2026-11-12 20:04:25 | 1:58:40 |
| ladder-p7-reinserted | pass | machine 1 | 2026-11-12 20:09:51 | 2026-11-13 01:56:37 | 5:46:45 |
| facts-all-sources.npz | merge | machine 1 | 2026-11-13 11:58:26 | 2026-11-13 11:58:26 | - |
| run-all-reinserted.66563 | receiver | machine 1 | 2026-11-13 11:59:20 | 2026-11-13 12:55:13 | 0:55:53 |
| run-all-reinserted-machine-4.20473 | receiver | machine 4 | 2026-11-13 12:56:09 | 2026-11-13 21:24:52 | 8:28:43 |
| ladder-all-reinserted | pass | machine 4 | 2026-11-13 21:25:37 | 2026-11-14 10:52:00 | 13:26:24 |
| run-all-reinserted-complete.37206 | receiver | machine 4 | 2026-11-15 10:00:44 | not in the file | - |
| run-all-reinserted-complete.37264 | receiver | machine 4 | 2026-11-15 10:09:52 | 2026-11-15 18:53:38 | 8:43:46 |
| ladder-all-reinserted-2 | pass | machine 4 | 2026-11-15 18:53:58 | 2026-11-15 19:46:36 | 0:52:39 |
| run-all-reinserted-union | union | machine 4 | 2026-11-15 19:52:02 | 2026-11-15 19:52:02 | - |
| ladder-all-reinserted-max | pass | machine 4 | 2026-11-15 19:52:11 | 2026-11-15 20:56:48 | 1:04:37 |
| ladder-all-reinserted-2b | pass | machine 4 | 2026-11-15 20:57:08 | 2026-11-16 03:54:44 | 6:57:36 |
| export-3 | export | machine 4 | 2026-11-16 07:32:03 | 2026-11-16 07:32:03 | - |
| run-all-reinserted-union-2 | union | machine 4 | 2026-11-16 07:32:07 | 2026-11-16 07:32:07 | - |
| ladder-all-reinserted-max-2 | pass | machine 4 | 2026-11-16 07:32:29 | 2026-11-17 03:38:38 | 20:06:09 |
| export-4 | export | machine 4 | 2026-11-17 10:15:17 | 2026-11-17 10:15:17 | - |
| run-all-reinserted-final.55092 | receiver | machine 4 | 2026-11-17 10:15:17 | 2026-11-17 10:54:16 | 0:38:59 |
| ladder-all-reinserted-arms | pass | machine 4 | 2026-11-17 13:14:25 | 2026-11-17 14:11:00 | 0:56:35 |

The chain ran from the first run's argv on 2026-11-11 at 23:08:30 CET to
the last pass's log on 2026-11-17 at 14:11:00 CET. A pass's wall in T5 is
its own log's "pass done" time, loading not included; the span here
includes it.

## 049.8 The end state

38,899 of the 39,312 tile streams are certified, 7 pages x 52 x 36 tiles x
3 planes, and 413 are open: C 162, M 196, Y 55 (measured; table script, T7,
from `run-all-reinserted-final.55092/facts.npz` read with
`holo.receiver.snapshot.read`, plus the 7 mints of
ladder-all-reinserted-arms):

| page index | C certified / open | M certified / open | Y certified / open | all planes |
|---|---|---|---|---|
| 0 | 1,865 / 7 | 1,856 / 16 | 1,867 / 5 | 5,588 / 28 |
| 1 | 1,853 / 19 | 1,852 / 20 | 1,866 / 6 | 5,571 / 45 |
| 2 | 1,856 / 16 | 1,840 / 32 | 1,864 / 8 | 5,560 / 56 |
| 3 | 1,811 / 61 | 1,827 / 45 | 1,857 / 15 | 5,495 / 121 |
| 4 | 1,840 / 32 | 1,829 / 43 | 1,865 / 7 | 5,534 / 82 |
| 5 | 1,864 / 8 | 1,859 / 13 | 1,867 / 5 | 5,590 / 26 |
| 6 | 1,853 / 19 | 1,845 / 27 | 1,863 / 9 | 5,561 / 55 |
| all | 12,942 / 162 | 12,908 / 196 | 13,049 / 55 | 38,899 / 413 |

## 049.9 The fountain

The volume is two fountain blocks. A tile stream carries consecutive
column groups of one pooled symbol of 3,367 bits, cut into 21 column groups
of 160 bits x14 and 161 bits x7; the three planes have unequal symbol
widths, so a tile of each plane carries a different number of groups
(measured; table script, T7b, from the format code
`holo.format.resolve.resolve_format_ref('1i300-cmy8-r0775x0850x0700-p120-v1@52x36').column_groups`):

| plane | symbol width bits | column groups a tile carries | bits the carried groups span | bits after the last group |
|---|---|---|---|---|
| C | 3,047 | 19 | 3,046 | 1 |
| M | 3,367 | 21 | 3,367 | 0 |
| Y | 2,727 | 17 | 2,725 | 2 |

The owner on the structure (2026-11-17 19:45 CET): "several sheets
carrying two fountain blocks and 3 asymmetric subgroups"; asked whether the
three asymmetric subgroups are the three planes of unequal width, he
answered "yes" (about 22:00 CET).

**At the first close** (run-all-reinserted-machine-4.20473/report.json, status
verified, certified 26,187, k_total 23,058; T7b):

| block | column groups | rows each group needs (groups) | rows a group has (min .. max) | smallest surplus: group | its rows | its needed | surplus (rows - needed) |
|---|---|---|---|---|---|---|---|
| 0 | 21 | 11,529 (21 groups) | 11,557 .. 11,607 | 10 | 11,557 | 11,529 | 28 |
| 1 | 21 | 11,529 (21 groups) | 11,530 .. 11,606 | 2 | 11,530 | 11,529 | 1 |

Each block had 21 column groups needing 11,529 rows each. The group with
the smallest surplus was block 1, group 2, at 11,530 rows, one over its
need; that it was the last to fill is inferred from that surplus. The owner
had seen it at 21:03 CET, before the close at 21:24:52 CET: "block 1 subgroup 2 is 10 short, while everything else is closed
with reserve."

**Every close, in time order** (T7b; the two blocks of each close on one
row; have / short per block; needed 11,529 on every row):

| record | end (CET) | certified | status | block 0 have / short | block 1 have / short | solved |
|---|---|---|---|---|---|---|
| run.4939/report.json close | 2026-11-12 01:16:22 | 650 | open | 339 / 11,247 | 311 / 11,281 | False |
| run-2.6182/report.json close | 2026-11-12 07:19:04 | 1,608 | open | 787 / 10,867 | 821 / 10,855 | False |
| run-3.10060/report.json close | 2026-11-12 17:04:58 | 2,690 | open | 1,324 / 10,411 | 1,366 / 10,377 | False |
| run-p7-reinserted.2258/report.json close | 2026-11-12 20:04:25 | 3,725 | open | 1,877 / 9,882 | 1,848 / 9,908 | False |
| ladder-p7-reinserted/close.json | 2026-11-13 01:56:37 | 4,071 | open | 2,049 / 9,723 | 2,022 / 9,746 | False |
| ladder-pass2/close.json | 2026-11-13 11:25:46 | 3,413 | open | 1,694 / 10,099 | 1,719 / 10,079 | False |
| run-all-reinserted.66563/report.json close | 2026-11-13 12:55:13 | 7,886 | open | 3,957 / 8,102 | 3,929 / 8,135 | False |
| run-all-reinserted-machine-4.20473/report.json close | 2026-11-13 21:24:52 | 26,187 | verified | 13,101 / 0 | 13,086 / 0 | True |
| ladder-all-reinserted/close.json | 2026-11-14 10:52:00 | 29,496 | verified | 14,730 / 0 | 14,766 / 0 | True |
| run-all-reinserted-complete.37264/report.json close | 2026-11-15 18:53:38 | 29,613 | verified | 14,792 / 0 | 14,821 / 0 | True |
| ladder-all-reinserted-2/close.json | 2026-11-15 19:46:36 | 29,650 | verified | 14,811 / 0 | 14,839 / 0 | True |
| ladder-all-reinserted-max/close.json | 2026-11-15 20:56:48 | 30,496 | verified | 15,235 / 0 | 15,261 / 0 | True |
| ladder-all-reinserted-2b/close.json | 2026-11-16 03:54:44 | 29,771 | verified | 14,864 / 0 | 14,907 / 0 | True |
| ladder-all-reinserted-max-2/close.json | 2026-11-17 03:38:38 | 38,892 | verified | 19,447 / 0 | 19,445 / 0 | True |
| run-all-reinserted-final.55092/report.json close | 2026-11-17 10:54:16 | 38,892 | verified | 19,447 / 0 | 19,445 / 0 | True |
| ladder-all-reinserted-arms/close.json | 2026-11-17 14:11:00 | 38,899 | verified | 19,451 / 0 | 19,448 / 0 | True |

On an open block the rank is null in the file; on a solved one it is
11,529. No close is in the files of ladder-pass1 and
run-all-reinserted-complete.37206. The final close solved both blocks of
11,529 rows each, from 19,451 and 19,448 rows, and its consistency check
found 738,793 consistent and 0 inconsistent (T5).

## 049.10 The payload and stage 5

**Byte for byte** (measured; table script, T8): every verified record
names one payload, 9,703,936 B with sha256
`a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666`: "All
verified payload hashes equal: True (12 hashes, 15 byte counts:
9,703,936)". It equals `out-reinserted.tar` in `SCAN-SHA256.txt` and the
stage-5 payload of record (`bootstrap/stage5/README.md:20`).
`out-reinserted.tar`, in `scratch/typed-11-11/` on machine 1, is no run's
output by that name: the verifying run's argv names
`scratch/typed-11-11/out-all-reinserted.tar`, a path on machine 4 (the file is
not copied; the argv that names it is
`scratch/e049/runs/machine-4/run-all-reinserted-machine-4.20473/argv` on machine 1). That the file here
is that payload, copied and renamed, is inferred from the equal sha256;
the copy and its renaming are in no file.

| file | status | payload sha256 | bytes |
|---|---|---|---|
| run-all-reinserted-machine-4.20473/report.json run_done | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| ladder-all-reinserted/close.json | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| run-all-reinserted-complete.37264/report.json run_done | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| ladder-all-reinserted-2/close.json | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| ladder-all-reinserted-max/close.json | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| ladder-all-reinserted-2b/close.json | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| ladder-all-reinserted-max-2/close.json | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| run-all-reinserted-final.55092/report.json run_done | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |
| ladder-all-reinserted-arms/close.json | verified | a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666 | 9,703,936 |

(T8 also lists the three `close.verified` prefixes `a54ffb5e418d0489` of
the receiver reports and the three console logs that print VERIFIED, all
with 9,703,936 B; and the two open closes, of ladder-pass2 and
ladder-p7-reinserted, with no payload.)

**What stage 5 gains** (inferred). It is the first cmy8 volume across
several sheets to verify from paper, where the stage-5 record says none had
(`bootstrap/stage5/README.md:317`, `:485`), and it verified only after the
scans were repaired with each page's ground truth. On machine 4's tree of
2026-11-09 (`release-1-101-g408693af`), the receiver and two analyzer
passes did not read the unrepaired scans into a payload. The finder's
step 1 (`bootstrap/stage5/README.md:414-416`) uses the stage-4 tree that
d.py restores, which was not run on these scans. What that tree, or
today's main, does on them is not measured.

**The unpack** (by the owner's word). He ran the stage-5 unpack on the
recovered payload (2026-11-17, about 22:00 CET): "both the release and tag
were OK." No file keeps the verdict line. What the files hold:
`runs/machine-1/e.py` equals the payload's `e.py` by sha256 (`c06213de95ff0683…`,
the same as `bootstrap/build/stage5/cm2-final/e.py`), and a clone at
`9c906f86` sits in `scratch/typed-11-11/paper-store-stage5-rel`. The
unpack's procedure is `bootstrap/stage5/README.md:423-429`.

## 049.11 What the experiment shows

- The PDF sent raw to the AltaLink on 2026-11-11 came back reduced by whole
  dropped dot lines, on one schedule for all seven pages (inferred from
  §049.1, T2 and the periodic fit).
- Once the dropped lines are put back with the ground truth's help, the
  damaged scans still carry the payload: the chain closed it byte for
  byte, and every analyzer close that checked consistency found 0
  inconsistent (T5, T8; the repair as `reinsert/README.txt` describes it).
- The chain as a whole closed from these scans and from nothing else
  except each page's ground truth, used in the repair. No run closed
  fresh: the closing run resumed 7,886 certificates earned by earlier runs
  and passes (T4, T6).
- By the owner's word, stage 5 closed end to end from this paper, release
  and tag OK, on a payload recovered with the lab repair; the verdict is
  his statement and no file holds it.

## 049.12 What it does not show

- A blind read: the repair needs each page's ground truth, which a finder
  does not hold (§049.6).
- That the repaired scans alone close in one run, or which resolution
  carries the read (no such run in T4; T6).
- What today's receiver does on either set of scans: both trees predate
  main's fixes to placement (T4 tree column; `f9c87511`, `7c478db4`).
- The cause of the scale, or that `print-duplex.ps` sent raw would print
  this job at true size (§049.5).
- What the second print route, Preview over IPP at 100 %, does: it was
  measured on the console only, and no output was kept.
- Whether double-sided printing costs anything: the back sides were not
  examined.

## 049.13 Never run

Each control, and what it would decide (each is
also a line in `docs/TODO.md`, Experiments, under experiment 049):

- One receiver run, fresh, on the 14 repaired scans alone, on the tree
  that verified. Decides whether the repair alone closes in one pass, or
  whether the close needed the 2,354 unrepaired and 1,002 analyzer
  certificates.
- The receiver on the untouched 2400 dpi page 7, fresh; it was proposed on
  2026-11-12 with `--dpi-force 2354 --max-pages 7` into run-p7-control and
  never started. Decides whether page 7's 3,725 comes from the repair
  rather than the tree, the resolution or the page count.
- Today's main on the unrepaired scans, and on the repaired scans. Decides
  whether the exact level scale and the composite pose read the damaged
  print as it stands, and how far the old trees' numbers still hold.
- Each resolution alone, 1200 or 2400 dpi, repaired. Decides which
  resolution carries the read, and whether a single scan per sheet
  suffices.
- The read of a page against what is printed on its back: page 7 has no
  back print, pages 1 to 6 have. Decides whether double-sided printing
  costs anything on this paper.
- A blind estimate of the steps, without the ground truth, on unrepaired
  page 7: the mean pitch as the prior, or a line finder from the scan
  alone. Decides whether a finder without the original can repair or read
  such a print.
- The repair with each inserted pixel doubled, or with 2 px before and 2
  after the line, instead of the 4 px block repeated. Decides whether the
  insertion pattern changes the repaired cells' error.
- `print-duplex.ps` sent raw to the AltaLink, with a ruler or comb check;
  or one cupsfilter line against the queue's printer description. Decides
  the cause, and whether the PostScript route prints this job at true
  size.
- The same PDF sent with the job attribute `print-scaling=none`, or a PDF
  whose page is not taller than A4. Decides whether the printer's auto
  scaling, set off by a page a quarter dot taller than the sheet, is the
  cause. The printer does not list `print-scaling` among its job-creation
  attributes (`altalink-ipp-attributes.txt`), so the job may not carry it;
  a PDF whose page is not taller than A4 does not depend on that.
- `comb_check.py` and `comb_fine.py` re-run on the 2026-11-12 Preview scan
  with the output kept, and a decode of that scan. Decides whether the
  second route drops lines on another schedule, and what that does to the
  read.
- The comb step check on the HP M281's cmy8 sheet of 2026-11-08 and on a
  true-size AltaLink PostScript sheet such as e046's, with the same
  instruments. Decides whether the comb belongs only to the AltaLink's PDF
  path; an earlier comparison with an e046 sheet was judged not solid.

## 049.14 What this makes stale elsewhere

Listed, not edited here.

- `docs/EXPERIMENT-LOG.md`: the lines owed for the AltaLink print of
  2026-11-11, its 14 scans, the Preview print of 2026-11-12 and its scan
  are added with this record (lines 31 to 33). Line 34 records that the
  stage-5 cmy and K PDFs were printed; their engine, route, files and
  scans are still owed.
- `bootstrap/stage5/README.md:97`: it gives the cmy8 simulation as K 25,739
  and names no file, while `simulate.json` `aa353afe86f4407a`, run on the
  printed pages, says 25,732.
- `bootstrap/stage5/README.md:90-98`: the simulated gate before a print
  renders the PostScript with ghostscript and cannot see a printer's PDF
  interpreter; that limit is not stated.
- `bootstrap/stage5/README.md:122`: "Nothing printed." is stale for the
  cmy8 row, printed on 2026-11-11 and 2026-11-12.
- `bootstrap/stage5/README.md:317`: the line saying no cmy8 volume has
  spanned more than one sheet on paper is stale.
- `bootstrap/stage5/README.md:329-331` and `:355-357`: the only risk of the
  PDF route named is the M281 screening colour fills; on the AltaLink the
  PDF also printed reduced, by dropped dot lines.
- `bootstrap/stage5/README.md:414-416`: the finder's step 1 runs the
  stage-4 tree, which was not run on these scans; on machine 4's tree of
  2026-11-09 the unrepaired scans did not read into a payload without a
  ground-truth repair, and what the stage-4 tree does on them is not
  measured.
- `bootstrap/stage5/README.md:485`: the line saying no cmy8 volume has
  closed across several sheets is stale; the close it now has came with
  the lab repair.
- `docs/TODO.md:358`: "Not printed (2026-11-09)" for the stage-5 jobs is
  stale for the cmy8 row.
- `docs/TODO.md:392-393`: the stage-5 row-choice line repeats that no cmy8
  volume has closed across several sheets; it is stale.
- `docs/TODO.md:399-400`: the line saying no cmy8 volume has spanned more
  than one sheet is stale.
- `docs/TODO.md:82-92`: a third case for need-sorting at the close: the
  stage-5 cmy8 close came at 26,187 certificates against K 23,058, with the
  group of smallest surplus of 42 one row over its need (§049.9).
- `docs/TODO.md:76-77`: "codec and engine are confounded" now has a third
  variable, the print route, PDF against PostScript.
- `bootstrap/README.md:1313`: "Not printed." for the stage-5 rows is stale.
- `bootstrap/rebuild_v2.py:822-827`: the print set tells the AltaLink row to
  print page 1 from a viewer at 100 %; on the AltaLink that route was
  measured only on the console, on one stretch, with no output kept, so
  whether it prints at true size is not in a file.
- `bootstrap/rebuild_v2.py:447-448`: the text treats `print.pdf` and
  `print-duplex.ps` as interchangeable for a row's print. On the AltaLink,
  `print.pdf` sent raw printed short by dot lines. This job's
  `print-duplex.ps` was not printed, so whether the two differ there is not
  measured.
- `bootstrap/COOKBOOK.md:198-201`: the print set is pointed to with no word
  on which route each engine needs, and no warning about PDF scale.
- `src/holo/devices/registry.py:128-133`: the print path reads "raw 9100;
  PS RIP fixed-600, no resolution unlock on any path" and says nothing
  about PDF, and the colour text calls the CMY8 rows paper-unqualified,
  though a 7-page cmy8 volume has now verified with a lab repair.
- `docs/reviews/coordinate-study-2026-11-13/history-measured.md:40`: the
  row gives the 97.87 % print to the HP M281 and dates it 2026-11-07; it
  was the AltaLink on 2026-11-11. The review is dated and stays unedited,
  and `src/holo/receiver/docs/MAPPING-PLAN.md:1720-1723` notes the error.
- `src/holo/receiver/docs/MAPPING-PLAN.md:1714`: "a print came out at
  97.87 %": there were two prints by two routes, and the second was
  measured only on the console, with no output kept.
- `src/holo/receiver/docs/MAPPING-PLAN.md:1660-1661`: line truth exists for
  all 14 scans in the repair's line lists, not for page 7 at 1200 dpi
  only.
- `measure/scale_tolerance/README.md:9`: the motive cites the 97.87 %
  print, but a stepped print is not a uniform scale, so the measured
  window does not cover it.

## 049.15 What was left out, and where it went

The analyzer's and the receiver's side findings are not part of this
record:

- The analyzer's live pages, taken from the intersection with
  report.json's page list, which a resumed run leaves incomplete
  (`analyzer/inputs.py:376-380`): `docs/TODO.md:24`.
- `--ctx-mode local5|page` with a patch-family arm crashes a worker, and no
  command-line guard exists; already `docs/TODO.md:14-15`, its state on
  2026-11-17 at `docs/TODO.md:29`.
- Near-miss statistics: unsatisfied-check histograms, and re-rolled
  evidence reaching only rungs L0 to L2 (`analyzer/types.py:680`):
  `docs/TODO.md:33`.
- Which arm earned what: the patch family in max-2 and the 21-arm pass,
  and max-2's 8,275 in 19:47:58 at a 45.67 GB peak (T5): `docs/TODO.md:37`.
- `analyzer merge-facts` on main, which grew out of
  `merge_certificates.py`, and its placeholder `--fields-min-support`
  default: already `docs/TODO.md:16-23`.
- The diag pane's page, payload and pose selectors listed pages 0 to 5 on
  the resumed run on machine 4 while page 6 earned certificates:
  `docs/TODO.md:161`.
- Two address contradictions in the verifying run, with no quarantine
  built, and a negative state count printed by the `--complete` run:
  `docs/TODO.md:167` and `:170`.
- A cold false pose on the spare page index 7 under `--max-pages 8`, which
  passed the provisional placement gate: `docs/TODO.md:173`.
- The rest of the toner study on the damaged scans (d', unmixing, plane
  misregistration and narrow-cell widths, from `channels/`, `grid/` and
  `verify/`) and the per-scan page locks: the lab inventory of
  `measure/e049_dropped_lines/README.md`; the page locks are in each
  line list (`page_lock`).
- The repair's cost in time and memory, and its runner logs:
  `experiments/049-stage5-cmy8-dropped-lines/reinsert/README.txt` and
  `README-v2.txt` (their "Time" sections); the runner logs under
  `scratch/e049/lab/dots-2400/reinsert/pages/`.
- Whether the repair tool belongs in util/: its apply and check steps are
  generic, but its detector needs the ground truth and a start pitch set
  for this print's scale: `docs/TODO.md:188`.

## 049.16 Files

In the repository: this record; `experiments/049-stage5-cmy8-dropped-lines/`
(its `README.md`; the repair, `reinsert/reinsert_lines.py` with
`README.txt` and `reinsert/reinsert_lines_v2.py` with `README-v2.txt`;
`merge_certificates.py`; `SHA256.txt`, the sha256 of every scan, twin,
product, tool, print file and of the IPP attributes, and of the table
script `measure/e049_dropped_lines/tables.py` and its outputs
`scratch/e049/analysis/tables.md` and `tables.json`);
`measure/e049_dropped_lines/` (`tables.py`, the table script, and `lab/`,
the lab's measuring scripts as they ran, with its `README.md`); the lines
of `docs/EXPERIMENT-LOG.md` (31 to 34) and of `docs/TODO.md` named above.
The tables are printed by, from the project root:

    PYTHONPATH=src:. env/bin/python -m measure.e049_dropped_lines.tables --runs scratch/e049 --out scratch/e049/analysis --check

It writes `scratch/e049/analysis/tables.md` and `tables.json`; its 309
reconciliations hold. The sha256 of `tables.py` and of `tables.md` and
`tables.json` as they were after the last run are in
`experiments/049-stage5-cmy8-dropped-lines/SHA256.txt`, under a heading of
their own.

Not in the repository, `scratch/e049/`: `runs/machine-4/` and `runs/machine-1/`
(the run records copied from both machines; every path both copies hold is
the same bytes, T0), `lab/dots-2400/` (the repair's batches, line lists and
checks; the measuring scripts' outputs), `SCAN-SHA256.txt`,
`TOOL-SHA256.txt`, `altalink-ipp-attributes.txt`, `SKELETON.md` and
`analysis/` (the tables, the transcript's data points). The scans, the
repaired twins, the recovered payload (`out-reinserted.tar`) and the
machine 1 runs (run-p7-reinserted.2258, ladder-p7-reinserted,
run-all-reinserted.66563) are in `scratch/typed-11-11/` on machine 1.
Machine 4's runs, passes, full ledgers (`ledger.jsonl`), snapshots and exports
stay in machine 4's `scratch/typed-11-11/`, mounted on machine 1 as
`<volume>/typed-11-11`; `scratch/e049/runs/machine-4/` holds copies of
their small files only. The print files are in
`bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07/`.

## 049.17 Addendum 2026-11-25/26: the step terms on page 7's untouched scan, phase 2, the truth resume and the analyzer chain

The owner's order, 2026-11-26: "given our extensive runs, we have learned a
few things. let's write up the measurements, the addendum to e049 (since we
are processing a scan), and the added functionality and its problems both
for phase 1 and phase 2 D, and the plan for S. basically we do a wrap-up
report, and also make sure we'll not loose anything when this worktree
drops." This is the addendum. It covers one scan, the untouched 2400 dpi
page 7 (`scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`, sha256
`4c0d2a128a15…`), page index 6 in the files. No pixel was
repaired. D is the dropped dot lines, S the scanner's joints. The lab's
line list of §049.6 (`stage5-cmy8-2400-p7-reinserted.lines.json`, sha256
`3202e9a0463c…`: 141 row lines, 98 printer column lines, 11 joints)
entered only in the truth resume, as facts.

**Where the numbers come from.** The chain's counts, times, commands and
facts files were read on 2026-11-26 and 27 from the run files on the
owner's machine 5, under his checkout's `scratch/e049-phase2/` (run directories
with `argv`, `report.json`, `events.jsonl` and logs; the export manifests;
the union directories; `tenacious.log`) and `build/analyzer/p7-phase2-*`
(ledger headers, `ledger.md`, `mints.jsonl`, `close.json`, checkpoints).
Scripts on a branch that was not merged read them: the first full reading
was written on 2026-11-26 at 14:35:01 CET with every step of the chain
standing, and on 2026-11-27 every number kept here was checked against it
and every command line against the run files and the session's transcript.
Three kinds of number have other sources. The four columns' re-read of the
scan (049.17.3) and the timing of the done-cell rebuild (049.17.5) were
measured on 2026-11-25 on machine 1. The tile scores and the line cells are
the lab's, from its list. That branch and its measurement records are not
kept, by the owner's ruling of 2026-11-27 (verbatim): "i like your list of
things, with the exception of results files and records." and "keeping a
tag around and depending on it is not useful. it's either in main, or it's
out." So this section is the record. The design P3 qualified is
`src/holo/receiver/docs/STEP-TERMS-PHASE2-2026-11-23.md`, cited "the
withdrawn design"; the review of both phases after P3 is
`src/holo/receiver/docs/STEP-TERMS-REVIEW-2026-11-25.md`, cited "the
review".

"(inf.)" marks an inference or a figure computed here. Times are CET;
machine 5's local time reads 9.00 h behind (four checkpoints' `written_at`
against their mtimes), whether by its zone or its clock the files do not
tell. The session's transcript is kept in UTC; its times are given here in
CET. A tile is 64 cells a side, the page 52 by 36 tiles, 5,616 keys over
three planes. "The strip" is tile columns 10 to 12 (cells 640 to 831),
which P3 certified on Y alone. The targets of a step are the keys its
base had not certified.

### 049.17.1 What was run, and why, in order

Every run and pass ran on the owner's machine 5 with 18 workers.

1. **P3**, the qualification decode of phase 2 of the step terms
   (the withdrawn design, section 7).
   The owner's go, 2026-11-25: "i'm on machine 5, ready to start the decode.
   please give me the command line." Fresh, tree `633b3c28`. The owner
   switched rows off and on 43 times from the pane and stopped it with
   SIGINT, open.
2. **The detector's chain.** The everything pass `pass` on P3, exported
   as `resume`; the resume run; the maximal pass `max`, exported as
   `resume2`; the resume2 run with `--complete`, whose report the analyzer
   refused (049.17.6); `union2` over the resume run in its place; `max2`,
   exported as `resume3`.
3. **The truth resume.** The owner, 2026-11-25: "i'd like to export the
   facts, replace D and S with honest ground-truth numbers, and then run
   the receiver and analyzer on that one more time, to see if something
   happens", and his design: "can we install a global D, unplace all
   windows, but leave all certified tiles intact?" A tool written for it,
   not kept, wrote a new snapshot from `resume3`:
   - The capture's line list became the lab's list, capture-wide: 141 row
     lines and 98 printer column lines, each one dot, and the 11 joints.
   - Every line was carried to the page field's edges on its cross axis,
     linearly from its two outermost points, since the lab's points stop
     short: a median of 31.5 to 33.6 cells inside the page, and 45 row
     ends and 5 column ends about 97 cells in.
   - The drop's sign was written on every line (+1, dropped) and on every
     joint (+1, lost).
   - The two joints the list gives no size, 743 and 1846, were given the
     median of the others', 3.318 px, which is not a measurement.
   - Dropped: the detector's line list (revision 25: 141 rows, 95 columns,
     10 joints), phase 2's schedule (revision 34) and all 1,098
     placements. Kept: the 1,430 windows, the 5,040 certificates and every
     other fact (the survey, 21 lattice seeds, three plane fields, the
     evidence revision).
   - The tool's own read-back found every fact's digest equal. A check
     then compared the 26 other facts and the counts of windows (1,430) and
     certificates (5,040) and folded the result through an engine: the
     1,430 windows unplaced with a live place row and the word decode at
     their centre as the first rung, no schedule and no placement standing,
     and the lab's lines read on every dropped placement with no terms
     refused. It passed in 10.71 s
     (`scratch/e049-phase2/check-truth-p7-2400.log` on machine 5).

   On main the sawtooth command does this: its list mode writes a lab list
   as a sawtooth file, and its second run writes the snapshot to resume
   from without the capture's placements and line list
   (`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md`, sections 6 and
   7). The truth run, tree `b4ae815d`, placed 944 windows anew. Then
   `max3`, export `resume4`, truth2, `union-truth2`, `max4`.
4. **The scrapes**, rung 4 of `analyzer/README.md` §2.11. The owner,
   2026-11-25: "when you say an arm or option is harmful, i think it's only
   to be used at some point to try and eeke out one or two more certs from
   an otherwise exhausted escalation." `scratch/tenacious.sh` folded each
   before the next (export, then `union-base` over the truth run): the
   patch halo 16/16/32, local5 with the plain everything arms, the heavy
   patch filter at cover 0.3. Then truth3, bounded at 45 min, which closed
   on its own after 0:05:35 with its frontier empty. Then `union9`, `max5`
   and `resume9`, given by hand in the session at 13:30, after truth3 had
   closed, since the script would have run them only after its full 45 min
   sleep. They stand without a stamp in `tenacious.log`. Their logs on the
   share bear the names the given lines and the script both tee to
   (`run-p7-2400-union9.log` 13:31, `ladder-p7-phase2-max5.log` 13:45,
   `export-resume9-p7-2400.log` 13:46). `tenacious.log` did not grow at
   14:07, when the script's sleep would have ended, so the script no
   longer ran then (inf.).

**The commands** are 049.17.8.

### 049.17.2 The runs and the passes

**The receiver runs.** Wall is `argv` mtime to `report.json` mtime; cpu
and jobs are the log's last board; report pages are each run's
`report.json` `pages`.

| run | tree | resumed from (certificates) | D | this run C / M / Y | total | stop | place poses | wall | cpu s | jobs | report pages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P3 `run-p7-2400.34305` | 633b3c28 | none | detector, phase 2 live | 1,479 / 782 / 1,520 | 3,781 | SIGINT | 1,095 | 3:09:26 | 93,390.9 | 208,147 | [0, 6] |
| resume run `.35955` | 633b3c28 | resume (4,020) | detector, phase 2 live | 7 / 11 / 5 | 4,043 | frontier 0 | 3 | 0:57:43 | 55,187.1 | 106,887 | [0, 6] |
| resume2 run `.37210` | 633b3c28 | resume2 (5,017) | detector, phase 2 live | 6 / 4 / 3 | 5,030 | frontier 0 | 0 | 0:27:42 | 25,554.7 | 63,116 | [0] |
| truth `.38160` | b4ae815d | truth injection (5,040) | lab, capture-wide | 27 / 37 / 20 | 5,124 | frontier 0 | 944 | 1:51:08 | 30,397.4 | 66,424 | [0, 6] |
| truth2 `.42006` | b4ae815d | resume4 (5,447) | lab, capture-wide | 1 / 1 / 0 | 5,449 | frontier 0 | 0 | 0:10:10 | 8,104.8 | 40,901 | [0] |
| truth3 `.42408` | b4ae815d | resume8 (5,457) | lab, capture-wide | 0 / 0 / 0 | 5,457 | frontier 0 | 0 | 0:05:35 | 3,873.5 | 37,602 | [0] |

Every run ended open. The trees `633b3c28` and `b4ae815d` are commits of
a branch that was not merged, as each run directory's `tree` file records
them; neither is on main. From the one to the other,
compared before that branch was dropped, `src/` changed in comments,
docstrings and documents only (a renamed record path in comments and
docstrings of four files; three documents).

**The analyzer passes.** "max" is
`everything+patch+pure+cli`, 19 arms, halo C 48, M 48, Y 32, rungs
L0,L1,L2,L4,L3,L3f,L7,L7c, cover 0.5, at most 32 generations, with refit
2/26 from `max2` on. Every pass ran to a fixed point. Wall is the mints
footer's `seconds`.

| pass | built on (certificates) | settings | targets | generations | added C / M / Y | total | wall | peak GB |
|---|---|---|---|---|---|---|---|---|
| `p7-phase2-pass` | P3 (3,781) | everything, 13 arms, cover 0.9, at most 8 | 1,835 | 7 | 31 / 136 / 72 | 4,020 | 1:10:38 | 9.56 (checkpoint) |
| `p7-phase2-max` | resume run (4,043) | max, no refit | 1,573 | 7 | 130 / 630 / 214 | 5,017 | 2:43:59 | 13.60 |
| `p7-phase2-max2` | union2 (5,030) | max | 586 | 3 | 4 / 5 / 1 | 5,040 | 0:52:07 | 12.17 |
| `p7-phase2-max3` | truth (5,124) | max | 492 | 5 | 133 / 171 / 19 | 5,447 | 0:43:35 | 11.15 |
| `p7-phase2-max4` | union-truth2 (5,449) | max | 167 | 3 | 1 / 1 / 0 | 5,451 | 0:16:11 | 10.97 |
| `p7-phase2-scrape-halo16` | union5 (5,451) | max, halo C 16, M 16, Y 32 | 165 | 2 | 1 / 4 / 0 | 5,456 | 0:10:44 | 8.96 |
| `p7-phase2-scrape-local5` | union6 (5,456) | everything+cli, 13 arms, `--ctx-mode local5`, at most 8 | 160 | 1 | 0 / 0 / 0 | 5,456 | 0:05:54 | 8.65 |
| `p7-phase2-scrape-heavy` | union7 (5,456) | max, 16 patch samples a cell, 2.0-cell window, cover 0.3, at most 8 | 160 | 2 | 1 / 0 / 0 | 5,457 | 0:15:52 | 12.45 |
| `p7-phase2-max5` | union9 (5,457) | max | 159 | 1 | 0 / 0 / 0 | 5,457 | 0:14:00 | 11.07 |

The files read give no pass a cpu total. Every export added exactly its
pass's new mints, every manifest adds up, and every union added nothing.

**At the end**: 5,457 of 5,616 keys certified (C 1,821, M 1,782, Y 1,854),
159 open (C 51, M 90, Y 18). The receiver minted 3,903 (C 1,520, M 835, Y
1,548), the analyzer 1,554 (C 301, M 947, Y 306). The detector's D reached
5,040. The lab's D added 417: 86 by the receiver, 331 by the analyzer
(inf.). For reference, not like for like: the repaired chain of §049.7, on
repaired pixels at two resolutions and other trees, ended page index 6 at
5,561 certified and 55 open (§049.8).

### 049.17.3 The lines

**The detector's profile against the lab**, revision 1 with its changes
undone (inf.). Rows: 140 of 141 at their cell, 3145 a cell
early at 3144, and two invented rows at the field's edges, 0 and 3328.
Columns: 93 of 98 at their cell; five a cell off, 674 at 673, 697 at 696,
744 at 743, 768 at 767 and 1049 at 1050; and the scanner joint 964 written
as a line.

**What phase 2 did** (the review, section 1). It published 31
times in P3; two publications changed lines. It was right five times: the
moves 1050 to 1049, 743 to 744 and 3144 to 3145, the removal of the joint
964, and the return of row 3074 with support 10. It was wrong five times,
every one a removal: 673 and 696, held a cell off, with no line ever
published at 674 or 697; 815 and 3295, true lines at their cells; and
3074, true, removed at revision 1 before its return. 767 stayed unjudged
with support 0, so 768 was a cell off to the end. Rows 0 and 3328 stood
unjudged at every revision. The resume run published once and removed row
2368, a lab line. The detector's chain ended with rows 139 of
141 and columns 94 of 98 at their cell.

**Why four columns could not be called**, read again from the scan on
P3's last snapshot, since the run keeps no tile reads. Tile columns 10 to
12 certified on Y alone. On Y the thinned column's dip reads 0.80 to 0.83,
above the finder's gate of 0.75. The step was called on every judging
read, and the gate vetoed 125 of the 182. So 2 of 10, 3 of 10, 5 of 16 and
3 of 11 crossing tiles showed the line at 674, 697, 815 and 768. A removed
line returns only at 0.52 of its crossing tiles, which 0.2 to 0.31 never
reach. On the record's reads a gate of 0.80 keeps the near-null rate
within the solve's 2 % and passes 88 % of C's and 52 % of Y's true-cell
reads, against 79 % and 38 % at 0.75 (the review, section 2.2).

**What the truth resume did.** Each truth run's profile is the injected
one by digest: capture-wide, 141 rows, 98 columns, 11 joints; no run holds
a `PrintSteps` or a `ScheduleSolved`. Every placement was dropped, and the
truth run placed 944 windows anew under the lab's lines (against the 1,098
placements dropped). Tiles certified after every run and pass, on the strip
(156 a plane), on tile column 16, 1049's (52 a plane), and on the rest of
the page (1,664 a plane); every export, union and the injection equals the
step before it:

| after | strip C | strip M | strip Y | col 16 C | col 16 M | col 16 Y | rest C | rest M | rest Y |
|---|---|---|---|---|---|---|---|---|---|
| P3 | 0 | 0 | 45 | 52 | 0 | 25 | 1,427 | 782 | 1,450 |
| `pass` | 0 | 1 | 71 | 52 | 2 | 29 | 1,458 | 915 | 1,492 |
| resume run | 0 | 1 | 72 | 52 | 2 | 29 | 1,465 | 926 | 1,496 |
| `max` | 2 | 46 | 126 | 52 | 49 | 52 | 1,593 | 1,464 | 1,633 |
| resume2 run | 2 | 46 | 126 | 52 | 49 | 52 | 1,599 | 1,468 | 1,636 |
| `max2` (`resume3`, the detector's chain's end) | 4 | 46 | 127 | 52 | 49 | 52 | 1,601 | 1,473 | 1,636 |
| truth | 9 | 58 | 140 | 52 | 49 | 52 | 1,623 | 1,498 | 1,643 |
| `max3` | 116 | 124 | 148 | 52 | 52 | 52 | 1,649 | 1,600 | 1,654 |
| truth2 | 116 | 124 | 148 | 52 | 52 | 52 | 1,650 | 1,601 | 1,654 |
| `max4` | 117 | 125 | 148 | 52 | 52 | 52 | 1,650 | 1,601 | 1,654 |
| scrape halo16 | 117 | 125 | 148 | 52 | 52 | 52 | 1,651 | 1,605 | 1,654 |
| scrape local5 | 117 | 125 | 148 | 52 | 52 | 52 | 1,651 | 1,605 | 1,654 |
| scrape heavy | 117 | 125 | 148 | 52 | 52 | 52 | 1,652 | 1,605 | 1,654 |
| truth3 | 117 | 125 | 148 | 52 | 52 | 52 | 1,652 | 1,605 | 1,654 |
| `max5` (`resume9`, the end) | 117 | 125 | 148 | 52 | 52 | 52 | 1,652 | 1,605 | 1,654 |

The pass, the analyzer's first hand-back of 239 certificates (049.17.2),
added Y 26 and M 1 on the strip. The truth run certified C 5 of 152, M 12
of 110 and Y 13 of 29 strip targets; `max3` on it C 107 of 147, M 66 of 98
and Y 8 of 16. `max2`'s targets held a dead C band of 154 rows and a dead M
band of 52; `max3`'s a dead C band of 103 rows, of which it certified 72;
from `max4` on no stream's targets hold a dead band. The lab's list
replaced D and S at once, and every placement was dropped and the truth run
placed 944 windows anew under the lab's lines; the record separates none of
the three, D, S and the re-placement of the windows (inf.).

**The owner's reading**, 2026-11-26: "i think we can already say that the
ground-truth corrected S and D make the unresolved strip go away, what
remains is just punch holes, paper and print artefacts, and the fact that M
at the given rung is marginal." The record beside it:

- The strip ends at C 117, M 125, Y 148 of 156; the rest of the page off
  the strip and tile column 16 at C 1,652, M 1,605, Y 1,654 of 1,664.
  That is 75, 80 and 95 % on the strip against 99, 96 and 99 % (inf.).
  The strip holds 78 of the 159 open keys, C 39, M 31, Y 8, and 8 of the
  15 tiles with no plane certified.
- The lab's three "no print, punch hole" tiles, (18, 0), (20, 0) and
  (33, 0), lack every plane. Tile column 0 holds 35 open keys and 7 of the
  15 empty tiles; tile column 29 holds 13. The record has no measure of
  paper or print artefacts beyond the lab's tile score. The strip's
  complete tiles score a median 0.536 against 0.600 off the strip and
  tile columns 0 and 16.
- M is the largest remainder, 90 of the 159. 44 tiles lack M alone, 28
  lack C and M. 59 of the M keys lie off the strip, against C's 12 and
  Y's 10. `max5`'s M targets were 72 live and 18 marginal rows by the
  analyzer's bands, none certified.

### 049.17.4 Where the analyzer's certificates fell against the lab's lines

Every tile lies on lab lines in both axes: each tile row holds two or three
row lines, each tile column two or three column lines. So the record splits
by the count of lines, r2c2 150, r2c3 390, r3c2 370 and r3c3 962 tiles.
Certified of targets, every run and pass (for P3 the targets are every
tile):

| step | D | plane | all | r2c2 | r2c3 | r3c2 | r3c3 |
|---|---|---|---|---|---|---|---|
| P3 | detector | C | 1479/1872 | 131/150 | 307/390 | 299/370 | 742/962 |
| P3 | detector | M | 782/1872 | 91/150 | 171/390 | 181/370 | 339/962 |
| P3 | detector | Y | 1520/1872 | 132/150 | 320/390 | 303/370 | 765/962 |
| pass | detector | C | 31/393 | 0/19 | 9/83 | 6/71 | 16/220 |
| pass | detector | M | 136/1090 | 9/59 | 30/219 | 29/189 | 68/623 |
| pass | detector | Y | 72/352 | 5/18 | 14/70 | 25/67 | 28/197 |
| resume run | detector | C | 7/362 | 0/19 | 4/74 | 0/65 | 3/204 |
| resume run | detector | M | 11/954 | 1/50 | 5/189 | 2/160 | 3/555 |
| resume run | detector | Y | 5/280 | 0/13 | 2/56 | 2/42 | 1/169 |
| max | detector | C | 130/355 | 1/19 | 31/70 | 15/65 | 83/201 |
| max | detector | M | 630/943 | 30/49 | 128/184 | 94/158 | 378/552 |
| max | detector | Y | 214/275 | 9/13 | 44/54 | 30/40 | 131/168 |
| resume2 run | detector | C | 6/225 | 0/18 | 0/39 | 1/50 | 5/118 |
| resume2 run | detector | M | 4/313 | 0/19 | 2/56 | 1/64 | 1/174 |
| resume2 run | detector | Y | 3/61 | 1/4 | 0/10 | 1/10 | 1/37 |
| max2 | detector | C | 4/219 | 0/18 | 1/39 | 1/49 | 2/113 |
| max2 | detector | M | 5/309 | 0/19 | 0/54 | 2/63 | 3/173 |
| max2 | detector | Y | 1/58 | 0/3 | 1/10 | 0/9 | 0/36 |
| truth | lab | C | 27/215 | 1/18 | 4/38 | 10/48 | 12/111 |
| truth | lab | M | 37/304 | 3/19 | 7/54 | 10/61 | 17/170 |
| truth | lab | Y | 20/57 | 0/3 | 5/9 | 3/9 | 12/36 |
| max3 | lab | C | 133/188 | 13/17 | 26/34 | 25/38 | 69/99 |
| max3 | lab | M | 171/267 | 10/16 | 30/47 | 33/51 | 98/153 |
| max3 | lab | Y | 19/37 | 2/3 | 1/4 | 3/6 | 13/24 |
| truth2 | lab | C | 1/55 | 0/4 | 0/8 | 0/13 | 1/30 |
| truth2 | lab | M | 1/96 | 0/6 | 1/17 | 0/18 | 0/55 |
| truth2 | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |
| max4 | lab | C | 1/54 | 0/4 | 0/8 | 1/13 | 0/29 |
| max4 | lab | M | 1/95 | 0/6 | 0/16 | 1/18 | 0/55 |
| max4 | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |
| scrape halo16 | lab | C | 1/53 | 0/4 | 0/8 | 0/12 | 1/29 |
| scrape halo16 | lab | M | 4/94 | 0/6 | 0/16 | 0/17 | 4/55 |
| scrape halo16 | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |
| scrape local5 | lab | C | 0/52 | 0/4 | 0/8 | 0/12 | 0/28 |
| scrape local5 | lab | M | 0/90 | 0/6 | 0/16 | 0/17 | 0/51 |
| scrape local5 | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |
| scrape heavy | lab | C | 1/52 | 0/4 | 0/8 | 0/12 | 1/28 |
| scrape heavy | lab | M | 0/90 | 0/6 | 0/16 | 0/17 | 0/51 |
| scrape heavy | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |
| truth3 | lab | C | 0/51 | 0/4 | 0/8 | 0/12 | 0/27 |
| truth3 | lab | M | 0/90 | 0/6 | 0/16 | 0/17 | 0/51 |
| truth3 | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |
| max5 | lab | C | 0/51 | 0/4 | 0/8 | 0/12 | 0/27 |
| max5 | lab | M | 0/90 | 0/6 | 0/16 | 0/17 | 0/51 |
| max5 | lab | Y | 0/18 | 0/1 | 0/3 | 0/3 | 0/11 |

No one direction holds across the classes. `max` certified C 1 of 19
r2c2 targets against 83 of 201 r3c3, M 30 of 49 against 378 of 552. P3
certified M 91 of 150 r2c2 tiles against 339 of 962 r3c3, r2c3 and r3c2
between them. The record does not separate the count of lines from a
tile's place on the page (inf.). On the detector's wrong columns
`max` certified C 2 of 147, M 44 of 146 and Y 50 of 77 targets, against C
123 of 174, M 566 of 731 and Y 154 of 176 where its D was right.

**The late mints.** `max4`: (30, 11) C at L0 and M at L2:layered@300, an
r3c2 tile on the strip. The halo-16 scrape: (11, 13) C and M, (13, 29) M,
(34, 20) M and (38, 32) M, all on r3c3 tiles off the strip, all in
generation 0, four with `patch+affine` (one of them a reroll) and one with
`patch+field2+offset`. The heavy scrape: (51, 35) C at L2:layered@300, an
r3c3 tile of the edge ring. Six of the eight lie on r3c3 tiles (inf.). The
owner's reading, 2026-11-26, that the extreme runs earned certificates "for
cells with less toner mass (the lines)" needs the per-cell reads to test,
which the files do not hold; the record reads tiles only.

**The scrapes against rung 4.** After `max4`'s +2 in
0:16:11: the halo 16/16/32 added 5 in 0:10:44; local5 0 in 0:05:54; the
heavy filter 1 in 0:15:52. Truth3 then attempted 134 keys and certified
none, and `max5`, rung 3, added 0 in 0:14:00.

### 049.17.5 Time

**The install stall.** In the receiver P3 ran on, a slice-only install
counted as an affine change (`store_folds.py`, `affine_changed`) and moved
the region's pose stamp. That forced the done-cell projection's rebuild on
the engine thread (`store.py`, `done_cells`), 2.79 to 3.19 s at 824 and
1,095 placements, up to three an install, timed by replaying P3's
snapshots on machine 1, not on machine 5. After the owner's `all_on`, 205
installs merged in a row with no other job finishing. The next half hour
averaged 0.94 busy workers of 18. The installs took an estimated 16 to
27 % of P3's wall (inf.). The stamp also counts every certificate, so
certificates and pose merges can pay the same rebuild (the review,
section 1). A fix of the stamp alone was proposed and not built; the
review proposes an exact per-window done gate (the review, sections 2.3
and 5). Main's receiver has no slice install: its `affine_changed` in
`store_folds.py` holds no slice term.

**The detector's hold.** The receiver P3 ran on held every window until
the detector's profile folded (the review, section 2.3). In P3 it held
the mint for 150.7 cpu-s with 17 workers idle, 1.3 % of the wall (inf.)
(the review, section 1). No later run ran the steps job. Main's receiver
has neither the detector nor the hold
(`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md`, section 3).

**Busy workers** (inf., cpu over wall): P3 8.22, the resume run 15.94, the
resume2 run 15.38, the truth run 4.56, truth2 13.29, truth3 11.56. The
truth run placed 944 windows afresh, each moving its region's pose stamp;
the tool that wrote the truth resume, not kept, was designed knowing this
first wave would pay P3's stall. Its files do not separate that cause from
others.

**The receiver against the analyzer.** The six runs took 6:41:45 and
216,508.4 cpu-s. Phase 2's rows took 5,742 cpu-s of it, 2.7 % (inf.), and
2,860 of those ran in the truth runs, where no schedule was solved and the
reads fed nothing (inf.). The resume run's tile reader ran 30,911 jobs in
854 cpu-s, against P3's 28,797 in 723: it read the tile-planes again, since
the runs keep no tile reads (inf.). The nine passes took 6:33:00 of wall,
424,440 worker-seconds at 18 workers (inf.); how much was busy is not in
the files. After P3 the receiver added 122 certificates in 3:32:19 and
123,117.5 cpu-s (inf.); the analyzer 1,554 in 6:33:00. The chain spans
25:59:36, with 10:29:29 of gaps, 9:47:52 of them between the truth run's
end and `max3`.

### 049.17.6 The pages refusal, and the way through

The reports of the resume2 run, truth2 and truth3 list page 0 only; none
committed a pose. The analyzer takes its live pages
as the placed pages within the report's list (`analyzer/inputs.py:376-379`)
and refuses an empty set: "no page carries an accepted placement"
(`analyzer/inputs.py:380-383`). This is the open line on the analyzer's
live pages in the Analyzer section of `docs/TODO.md`, met before on
machine 4's resumed runs of §049.7. The way through is
`analyzer union-base`: a directory with a base run's `report.json` and
`argv` copied and the given facts linked. union2 took the resume run as
its base with the resume2 run's facts
(`<volume>/scratch/e049-phase2/run-p7-2400-union2/union-base.json`);
the later unions took the truth run (`BASE_RUN` in `scratch/tenacious.sh`
on machine 5). The copied report keeps the base's certified count: union2
says 4,043 over 5,030 facts' certificates, the later unions 5,124 over
5,449 to 5,457, and every pass on a union carries that count in its
header. Since 2026-11-27 a resumed run of main's receiver lists the pages
its replayed placements and certificates lie on (`analyzer/README.md`
§2.8), so this refusal should not recur on a run of that tree (inf.: no
resume of a real scan has run on it).

### 049.17.7 What it does not show

A blind read to the end: the truth resume used the lab's list, which needs
the ground truth (§049.6). Which of D and S earned the strip's gain. The
passes' cpu. Any page but page 7, or a payload. The reads behind P3's
calls: `TileSteps` is not durable. What the scan shows at the open tiles
(049.17.9).

### 049.17.8 The commands as given and run

From the run files and the session's transcript (times in CET). "Given"
means the line was handed to the owner in the session; the transcript
does not show it typed. A run's line is its `argv` on the share,
verbatim, as the receiver records it, but for machine 5 checkout's absolute
path, written `<checkout>`: the receiver's `__main__.py` path in place of
`env/bin/python -P -m holo.receiver`, then the arguments,
without the `2>&1 | tee` the line was given with. A given line follows
`PYTHONPATH=src:. env/bin/python` in the transcript and is quoted after
it. Every path is under machine 5's checkout.

- P3, the run's `argv` (`run-p7-2400.34305`). Given 2026-11-25 11:44,
  with `2>&1 | tee -i scratch/e049-phase2/p7-2400.log` after it. The run
  directories `.34213` and `.34240` beside it are two aborted
  starts with `--dpi 2400` in place of `--dpi-force 2400`, the second on
  the blind twin; they are not P3.
  `<checkout>/src/holo/receiver/__main__.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --run-dir scratch/e049-phase2/run-p7-2400 --out scratch/e049-phase2/out-p7-2400.tar scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`
- The everything pass `p7-phase2-pass`, given 14:51. Its ledger
  header agrees (run directory, profile, at most 8 generations, 18
  workers, cover 0.9 the profile's).
  `-m analyzer ladder --run-dir scratch/e049-phase2/run-p7-2400.34305 --targets residue --profile everything --fixed-point --max-generations 8 --workers 18 --out build/analyzer/p7-phase2-pass`
- The export `resume`, given 15:57. Its manifest names the same
  snapshot, ledger and output.
  `-m analyzer export-facts --snapshot scratch/e049-phase2/run-p7-2400.34305/facts.npz --ledger build/analyzer/p7-phase2-pass/ledger.jsonl --out scratch/e049-phase2/resume-p7-2400/facts.npz 2>&1 | tee -i scratch/e049-phase2/export-p7-2400.log`
- The resume run, its `argv` (`run-p7-2400-resume.35955`). Given 15:57,
  with `2>&1 | tee -i scratch/e049-phase2/p7-2400-resume.log`.
  `<checkout>/src/holo/receiver/__main__.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --resume scratch/e049-phase2/resume-p7-2400/facts.npz --run-dir scratch/e049-phase2/run-p7-2400-resume --out scratch/e049-phase2/out-p7-2400-resume.tar scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`
- The first maximal pass `p7-phase2-max`, given 18:02. Its ledger header
  agrees, with no refit knob.
  `-u -m analyzer ladder --run-dir scratch/e049-phase2/run-p7-2400-resume.35955 --targets residue --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18 --out build/analyzer/p7-phase2-max 2>&1 | tee -i build/analyzer/p7-phase2-max.log`
- The export `resume2`, given 19:49; its manifest agrees.
  `-m analyzer export-facts --snapshot scratch/e049-phase2/run-p7-2400-resume.35955/facts.npz --ledger build/analyzer/p7-phase2-max/ledger.jsonl --out scratch/e049-phase2/resume2-p7-2400/facts.npz 2>&1 | tee -i scratch/e049-phase2/export2-p7-2400.log`
- The resume2 run, its `argv` (`run-p7-2400-resume2.37210`), which
  carries `--complete`. Given 19:49 with
  `2>&1 | tee -i scratch/e049-phase2/p7-2400-resume2.log`.
  `<checkout>/src/holo/receiver/__main__.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --complete --resume scratch/e049-phase2/resume2-p7-2400/facts.npz --run-dir scratch/e049-phase2/run-p7-2400-resume2 --out scratch/e049-phase2/out-p7-2400-resume2.tar scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`
- `union-base` over the resume run, `union2`, given 21:24, after the
  analyzer refused the resume2 run (049.17.6). Its `union-base.json`
  names the same base and facts.
  `-m analyzer union-base --run-dir scratch/e049-phase2/run-p7-2400-resume.35955 --facts scratch/e049-phase2/run-p7-2400-resume2.37210/facts.npz --out scratch/e049-phase2/run-p7-2400-union2 2>&1 | tee -i scratch/e049-phase2/union2-p7-2400.log`
- The second maximal pass `p7-phase2-max2`, given 21:24. Its ledger
  header agrees, refit 2/26 included.
  `-u -m analyzer ladder --run-dir scratch/e049-phase2/run-p7-2400-union2 --targets residue --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18 --out build/analyzer/p7-phase2-max2 2>&1 | tee -i build/analyzer/p7-phase2-max2.log`
- The export `resume3`, given 23:16; its manifest agrees.
  `-P -m analyzer export-facts --snapshot scratch/e049-phase2/run-p7-2400-resume2.37210/facts.npz --ledger build/analyzer/p7-phase2-max2/ledger.jsonl --out scratch/e049-phase2/resume3-p7-2400/facts.npz 2>&1 | tee -i scratch/e049-phase2/export-resume3-p7-2400.log`
- The truth injection and its check, given 23:16, each a line of the tool
  written for them, which is not kept (what they did: 049.17.1, item 3).
  The injection read the lab's list
  `scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.lines.json` and
  `scratch/e049-phase2/resume3-p7-2400/facts.npz` with the format, and
  wrote `scratch/e049-phase2/resume3-truth-p7-2400/facts.npz` with its
  manifest beside it, logging to
  `scratch/e049-phase2/inject-truth-p7-2400.log`. The check read the list,
  the snapshot and the output with the format, `--dpi 2400` and
  `--max-pages 7`, logging to `scratch/e049-phase2/check-truth-p7-2400.log`.
- The truth run, its `argv` (`run-p7-2400-truth.38160`). Given 23:16, with
  `2>&1 | tee -i scratch/e049-phase2/run-p7-2400-truth.log`.
  `<checkout>/src/holo/receiver/__main__.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --resume scratch/e049-phase2/resume3-truth-p7-2400/facts.npz --run-dir scratch/e049-phase2/run-p7-2400-truth --out scratch/e049-phase2/out-p7-2400-truth.tar scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`
- The third maximal pass `p7-phase2-max3`, given 23:16 with `<pid>` for
  the truth run's directory; its ledger header names
  `scratch/e049-phase2/run-p7-2400-truth.38160`.
  `-P -u -m analyzer ladder --run-dir scratch/e049-phase2/run-p7-2400-truth.<pid> --targets residue --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18 --out build/analyzer/p7-phase2-max3 2>&1 | tee -i scratch/e049-phase2/ladder-p7-phase2-max3.log`
- The export `resume4`, given 2026-11-26 12:05; its manifest agrees.
  `-P -m analyzer export-facts --snapshot scratch/e049-phase2/run-p7-2400-truth.38160/facts.npz --ledger build/analyzer/p7-phase2-max3/ledger.jsonl --out scratch/e049-phase2/resume4-p7-2400/facts.npz 2>&1 | tee -i scratch/e049-phase2/export-resume4-p7-2400.log`
- truth2, its `argv` (`run-p7-2400-truth2.42006`). Given 12:05, with
  `2>&1 | tee -i scratch/e049-phase2/run-p7-2400-truth2.log`.
  `<checkout>/src/holo/receiver/__main__.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --resume scratch/e049-phase2/resume4-p7-2400/facts.npz --run-dir scratch/e049-phase2/run-p7-2400-truth2 --out scratch/e049-phase2/out-p7-2400-truth2.tar scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`
- `union-truth2`, given 12:31; its `union-base.json` agrees.
  `-P -m analyzer union-base --run-dir scratch/e049-phase2/run-p7-2400-truth.38160 --facts scratch/e049-phase2/run-p7-2400-truth2.42006/facts.npz --out scratch/e049-phase2/run-p7-2400-union-truth2 2>&1 | tee -i scratch/e049-phase2/union-truth2-p7-2400.log`
- The fourth maximal pass `p7-phase2-max4`, given 12:31; its ledger header
  agrees.
  `-P -u -m analyzer ladder --run-dir scratch/e049-phase2/run-p7-2400-union-truth2 --targets residue --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18 --out build/analyzer/p7-phase2-max4 2>&1 | tee -i scratch/e049-phase2/ladder-p7-phase2-max4.log`

**The script.** It was
given at 12:41, written to `<volume>/scratch/tenacious.sh`, to be
run from the checkout's root as (the line given, and the script's own
header):
`bash scratch/tenacious.sh 2>&1 | tee -i scratch/e049-phase2/tenacious.log`.
Its settings, verbatim: `PYTHONPATH=src:.` exported, `PY=env/bin/python`,
`E=scratch/e049-phase2`, `A=build/analyzer`,
`FMT=1i300-cmy8-r0775x0850x0700-p120-v1@52x36`,
`SCAN=scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`,
`BASE_RUN=$E/run-p7-2400-truth.38160`,
`RECEIVER_MINUTES=${RECEIVER_MINUTES:-45}`. Each step skips itself where
its output exists. Its three kinds of step, verbatim:

- export: `$PY -P -m analyzer export-facts --snapshot "$snap" --ledger "$ledger" --out "$E/$name/facts.npz" 2>&1 | tee -i "$E/export-$name.log"`
- union: `$PY -P -m analyzer union-base --run-dir "$BASE_RUN" --facts "$facts" --out "$E/$name" 2>&1 | tee -i "$E/$name.log"`
- ladder: `$PY -P -u -m analyzer ladder --run-dir "$base" --targets residue "$@" --out "$A/$name" 2>&1 | tee -i "$E/ladder-$name.log"`

Its steps in order, verbatim, after waiting for `$A/p7-phase2-max4/ledger.md`:

1. `export_facts resume5-p7-2400 "$E/run-p7-2400-truth2.42006/facts.npz" "$A/p7-phase2-max4/ledger.jsonl"`
2. `union run-p7-2400-union5 "$E/resume5-p7-2400/facts.npz"`
3. the halo-16 scrape: `ladder p7-phase2-scrape-halo16 "$E/run-p7-2400-union5" --profile everything+patch+pure --halo-cells C=16,M=16,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18`
4. `export_facts resume6-p7-2400 "$E/resume5-p7-2400/facts.npz" "$A/p7-phase2-scrape-halo16/ledger.jsonl"`
5. `union run-p7-2400-union6 "$E/resume6-p7-2400/facts.npz"`
6. the local5 scrape: `ladder p7-phase2-scrape-local5 "$E/run-p7-2400-union6" --profile everything --ctx-mode local5 --cover-fraction 0.5 --fixed-point --max-generations 8 --workers 18`
7. `export_facts resume7-p7-2400 "$E/resume6-p7-2400/facts.npz" "$A/p7-phase2-scrape-local5/ledger.jsonl"`
8. `union run-p7-2400-union7 "$E/resume7-p7-2400/facts.npz"`
9. the heavy scrape: `ladder p7-phase2-scrape-heavy "$E/run-p7-2400-union7" --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --knob patch_samples_per_cell=16 --knob patch_window_cells=2.0 --cover-fraction 0.3 --fixed-point --max-generations 8 --workers 18`
10. `export_facts resume8-p7-2400 "$E/resume7-p7-2400/facts.npz" "$A/p7-phase2-scrape-heavy/ledger.jsonl"`
11. the bounded receiver run, started in the background, then
    `sleep $((RECEIVER_MINUTES * 60))` and `kill -INT "$rpid"`:
    `$PY -P -m holo.receiver decode --format "$FMT" --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --resume "$E/resume8-p7-2400/facts.npz" --run-dir "$E/run-p7-2400-truth3" --out "$E/out-p7-2400-truth3.tar" "$SCAN" > "$E/run-p7-2400-truth3.log" 2>&1 &`
    truth3's `argv` (`run-p7-2400-truth3.42408`):
    `<checkout>/src/holo/receiver/__main__.py decode --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --workers 18 --diag 8023 --max-pages 7 --dpi-force 2400 --resume scratch/e049-phase2/resume8-p7-2400/facts.npz --run-dir scratch/e049-phase2/run-p7-2400-truth3 --out scratch/e049-phase2/out-p7-2400-truth3.tar scratch/typed-11-11/stage5-cmy8-2400-p7.tiff`

The script's last three steps, the same union, maximal pass and export,
were given by hand at 13:30, after truth3 had closed on its own at 13:28
(049.17.1, item 4):

- `union9`: `-P -m analyzer union-base --run-dir scratch/e049-phase2/run-p7-2400-truth.38160 --facts scratch/e049-phase2/run-p7-2400-truth3.42408/facts.npz --out scratch/e049-phase2/run-p7-2400-union9 2>&1 | tee -i scratch/e049-phase2/run-p7-2400-union9.log`
- the fifth maximal pass `p7-phase2-max5`; its ledger header agrees:
  `-P -u -m analyzer ladder --run-dir scratch/e049-phase2/run-p7-2400-union9 --targets residue --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18 --out build/analyzer/p7-phase2-max5 2>&1 | tee -i scratch/e049-phase2/ladder-p7-phase2-max5.log`
- the last export, `resume9`; its manifest agrees:
  `-P -m analyzer export-facts --snapshot scratch/e049-phase2/run-p7-2400-truth3.42408/facts.npz --ledger build/analyzer/p7-phase2-max5/ledger.jsonl --out scratch/e049-phase2/resume9-p7-2400/facts.npz 2>&1 | tee -i scratch/e049-phase2/export-resume9-p7-2400.log`

### 049.17.9 What stayed open, and what is known of why

The owner, 2026-11-27: "keeping the 5547 certificates is not important.
the chain of receiver and analyzer, and their yield is more relevant. plus
observations as to what defects caused tiles to not certify..." (His 5547
is the 5,457 certified at the end.) At the end
159 of the 5,616 keys stayed open: C 51, M 90, Y 18. Of the 1,872 tiles,
1,774 hold all three planes and 98 lack one or more.

**Tiles by the planes they lack**, with the lab's tile score (a tile's
mean correlation in the lab's registration, below 0.30 "no print, punch
hole": `experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines.py`,
`TILE_SCORE_MIN`):

| planes a tile lacks | tiles | open keys (inf.) | lab score median | min | max |
|---|---|---|---|---|---|
| none | 1,774 | 0 | 0.595 | 0.498 | 0.660 |
| C | 8 | 8 | 0.522 | 0.509 | 0.540 |
| M | 44 | 44 | 0.585 | 0.523 | 0.631 |
| C+M | 28 | 56 | 0.534 | 0.505 | 0.590 |
| M+Y | 3 | 6 | 0.577 | 0.471 | 0.582 |
| C+M+Y | 15 | 45 | 0.532 | 0.232 | 0.605 |

**The residue map**, tile row 0 at the top, tile column 0 at the left;
per tile the planes it lacks as a bitmask (C 1, M 2, Y 4; `.` none):

```
      000000000011111111112222222222333333
      012345678901234567890123456789012345
   0  ...........3..............2.........
   1  ............3.............2.........
   2  ...........13.......................
   3  ..2...2.....3.......................
   4  ..........311.......................
   5  ................................2...
   6  ................................2...
   7  ................................2...
   8  ...........33.......................
   9  ..........313.......................
  10  ..........3773......................
  11  ..........773.......................
  12  ...........33.......................
  13  ...........3................2.2.....
  14  ...........77.................2.....
  15  6..........33.......2.........2.....
  16  2...................................
  17  2...................................
  18  7.........3.3................2......
  19  6.........313...............23......
  20  7...................................
  21  ..............2.....................
  22  2...................................
  23  ....................................
  24  2...................................
  25  2...................................
  26  7..........13..2......2.............
  27  6.........11...2......2.............
  28  72........37..........2.............
  29  7.........73................2.......
  30  7...................................
  31  ......................2.............
  32  ....................................
  33  7...................................
  34  ....................................
  35  ....................................
  36  2............................2......
  37  2...........................23......
  38  2............................2......
  39  .............................3..2...
  40  .............................2..2...
  41  .............................2..2...
  42  .............................3......
  43  ....................................
  44  ....................................
  45  ....................................
  46  ....................................
  47  ....................................
  48  ............................2.......
  49  ....................................
  50  ....................................
  51  ...............2.2..2..............2
```

**The residue by tile column** (only the columns with residue):

| tile col | C | M | Y | all |
|---|---|---|---|---|
| 0 | 7 | 18 | 10 | 35 |
| 1 | 0 | 1 | 0 | 1 |
| 2 | 0 | 1 | 0 | 1 |
| 6 | 0 | 1 | 0 | 1 |
| 10 | 9 | 8 | 2 | 19 |
| 11 | 16 | 10 | 4 | 30 |
| 12 | 14 | 13 | 2 | 29 |
| 13 | 1 | 1 | 0 | 2 |
| 14 | 0 | 1 | 0 | 1 |
| 15 | 0 | 3 | 0 | 3 |
| 17 | 0 | 1 | 0 | 1 |
| 20 | 0 | 2 | 0 | 2 |
| 22 | 0 | 4 | 0 | 4 |
| 26 | 0 | 2 | 0 | 2 |
| 28 | 0 | 5 | 0 | 5 |
| 29 | 4 | 9 | 0 | 13 |
| 30 | 0 | 3 | 0 | 3 |
| 32 | 0 | 6 | 0 | 6 |
| 35 | 0 | 1 | 0 | 1 |

**By zone, edge ring, joint column and lines** (the edge ring is the
page's outer ring of tiles, 172 of the 1,872; a joint column is a tile
column holding one of the lab's 11 joints, columns 1, 4, 8, 11, 15, 18,
21, 25, 28, 32 and 35):

| class | C | M | Y | all (inf.) |
|---|---|---|---|---|
| the strip | 39 | 31 | 8 | 78 |
| off the strip | 12 | 59 | 10 | 81 |
| edge ring | 8 | 24 | 10 | 42 |
| interior | 43 | 66 | 8 | 117 |
| joint column | 16 | 26 | 4 | 46 |
| no joint | 35 | 64 | 14 | 113 |
| r2c2 | 4 | 6 | 1 | 11 |
| r2c3 | 8 | 16 | 3 | 27 |
| r3c2 | 12 | 17 | 3 | 32 |
| r3c3 | 27 | 51 | 11 | 89 |

**Against the lab's tile score**, by zone ("rest" is the page off the
strip and tile columns 0 and 16):

| zone | tiles | n | lab score median |
|---|---|---|---|
| tile column 0 | all planes certified | 34 | 0.612 |
| tile column 0 | some plane open | 18 | 0.583 |
| tile column 16 | all planes certified | 52 | 0.567 |
| rest | all planes certified | 1,571 | 0.600 |
| rest | some plane open | 41 | 0.586 |
| the strip | all planes certified | 117 | 0.536 |
| the strip | some plane open | 39 | 0.529 |

**The 15 tiles with no plane certified**, (tile row, tile column) and the
lab's score: on tile column 0, (18, 0) 0.239, (20, 0) 0.269, (26, 0)
0.584, (28, 0) 0.588, (29, 0) 0.593, (30, 0) 0.605, (33, 0) 0.232; on the
strip, (10, 11) 0.516, (10, 12) 0.532, (11, 10) 0.557, (11, 11) 0.517,
(14, 11) 0.528, (14, 12) 0.534, (28, 11) 0.504, (29, 10) 0.532.

**The causes**, each with what supports it and what does not:

- **(a) The detector's lines a cell off.** On the strip the detector held
  674, 697, 744 and 768 a cell off at first; phase 2 moved 743 to 744,
  removed 673, 696 and the true 815, and left 768 a cell off, so the
  detector's chain ended with 674, 697 and 815 absent and 768 a cell off
  (049.17.3). There P3 certified C 0, M 0, Y 45 of 156 tiles, the
  detector's chain ended at C 4, M 46, Y 127, and the end, under the lab's
  lines, stands at C 117, M 125, Y 148. On tile column 16, where revision 1
  moved 1050 to 1049, C went from 10 tiles at revision 1 to 52 by revision
  3 (their order in time only; inf.). Against it: the truth resume changed
  D, S and every window's placement at once, so the strip's gain is not the
  lines' alone, and 78 keys stay open on the strip under the lab's lines.
- **(b) Phase 2's removals of true lines.** Revision 1 removed 815 and
  row 3074 at their cells, and revision 3 removed 3295 (3074 returned at
  revision 3). The 394 installs after revision 1 carried its changes into
  the placed windows. Their effect on certification was never measured: no
  window was compared with and without its installed slice. The truth
  resume dropped every placement and its slice, so no removal stood in the
  truth runs.
- **(c) The three tiles the lab scores as no print, punch hole.** (18, 0),
  (20, 0) and (33, 0) score 0.239, 0.269 and 0.232, below the lab's 0.30,
  and lack every plane: 9 of the 159 keys (inf.). The support is the lab's
  score; nobody looked at the pixels for this record.
- **(d) The left edge column.** Tile column 0 holds 35 open keys (C 7, M
  18, Y 10) on 18 of its 52 tiles, 7 of them with no plane certified. Of
  the 18, three are the punch holes and one, (19, 0), scores 0.471; the
  other 14 are not among the page's 20 lowest scores, so they score at
  least 0.511 (inf.). The edge ring holds 42 open keys, 35 of them on
  column 0; the right edge column 35 holds 1. So the left edge, not the
  page's edges as a whole, holds them (inf.). Cause not identified: a
  normal lab score does not say the print is sound there, and the column
  was not looked at.
- **(e) Magenta's read.** M holds 90 of the 159 open keys, 59 of them off
  the strip, against C's 12 and Y's 10. 44 tiles lack M alone, at a median
  lab score of 0.585 (0.523 to 0.631) against 0.595 for the complete tiles.
  Of the 1,782 M certificates the receiver minted 835 and the analyzer 947;
  of C's 1,821 the receiver minted 1,520, of Y's 1,854 1,548. P3 alone
  certified M on 782 of 1,872 tiles, against C 1,479 and Y 1,520. M's share
  of the open keys, the 44 tiles that lack M alone and P3's M yield support
  the owner's reading that M at the given rung is marginal. The analyzer's
  bands do not add to it: of `max5`'s 90 open M targets, 72 lie in tile
  columns the analyzer's bands class live and 18 in columns they class
  marginal, and none certified. Nothing here measures M's signal on those
  tiles, so the read is not separated from the print.
- **(f) What is left of the strip under the lab's lines.** 78 keys (C 39,
  M 31, Y 8) and 8 of the 15 empty tiles lie on 3 of the 36 tile columns.
  The strip's tiles score lower with the lab even where they certified:
  0.536 on its 117 complete tiles and 0.529 on its 39 others, against
  0.600 and 0.586 on the rest. 15 of the page's 20 lowest scores lie on
  the strip, 11 of them on tile column 11 (inf.). Cause not identified.
- **(g) The scanner's joint columns.** The 11 joint columns hold 46 of
  the 159 open keys: 28.9 % of the keys on 30.6 % of the tile columns
  (inf.). Off the strip their 10 columns hold 16 of the 81 open keys there:
  19.8 % on 30.3 % of those columns (inf.). So the joint columns do not
  hold more than their share. Of the 11 joints only 743 stands within one
  cell of a printer line (744, tile column 11, on the strip), and 1846
  two cells from 1848 (tile column 28, 5 open M keys) (inf., from the
  lab's list). Whether such a pair costs reads is not measured.
- **(h) One pair of overlapping windows.** Two coarse windows, in the
  log's spelling `0.0 (320, 1280, 520, 1480)` and `0.0 (480, 1120, 680,
  1320)`, asserted tile (7, 20) of page index 6 over the same cells
  (480, 1280, 520, 1320) about one cell apart. The receiver's log says so
  on lines starting `CONTRADICTION`: twice in P3's (`p7-2400.log`),
  "apart by -0.08,+1.07 cells" and "-0.08,+1.06", under the detector's
  lines; once each in the truth run's, truth2's and truth3's logs,
  "apart by -0.06,-1.28 cells", under the lab's. The two resume runs'
  logs hold none. The log
  calls it an alarm ("quarantine is not built; the payload is
  unaffected"), and tile (7, 20) holds all three planes at the end. It
  explains no open key.

**What was never observed.** Nobody looked at the scan at the open
clusters off the strip: tile column 0, tile column 29 (13 keys) and the
M keys of tile columns 22, 28 and 32 (4, 5 and 6). So the owner's reading
of 2026-11-26 ("... what remains is just punch holes, paper and print
artefacts, and the fact that M at the given rung is marginal.") stands as
his reading, not as a recorded observation.

### 049.17.10 Pointers

- The withdrawn design of phase 2:
  `src/holo/receiver/docs/STEP-TERMS-PHASE2-2026-11-23.md` (section 7,
  the build and P3; section 10, its history).
- The review of both phases after P3, its ten decisions for the owner and
  what became of them: `src/holo/receiver/docs/STEP-TERMS-REVIEW-2026-11-25.md`
  (sections 7 and 9); its working papers
  `docs/reviews/step-terms-review-2026-11-25/`; the review of phase 1
  before P3, `docs/reviews/step-terms-phase1-review-2026-11-24.md`.
- Phase 1's plan and its dated section on page 7:
  `src/holo/receiver/docs/STEP-TERMS-PLAN.md`, section "2026-11-25/26:
  what page 7's decodes showed about phase 1", with its part on S.
- What main took in phase 2's place, the detector out of the receiver as
  `./confetti.py sawtooth` with its list mode and its second run:
  `src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md`.
- The escalation path and its scrape rung: `analyzer/README.md` §2.11.
- The run files stay on the owner's machine 5, under his checkout:
  `scratch/e049-phase2/` (the runs, the exports with their manifests, the
  unions, the injection's manifest, the logs, `tenacious.log`; P3's earlier
  snapshots in `p3-snapshots/`), `build/analyzer/p7-phase2-*` and
  `scratch/tenacious.sh`; from machine 1, `<volume>/scratch/e049-phase2/`,
  `<volume>/build/analyzer/` and `<volume>/scratch/tenacious.sh`.
  The facts files of the chain, by sha256:

| facts file (under `scratch/e049-phase2/`) | bytes | sha256 |
|---|---|---|
| `run-p7-2400.34305/facts.npz` (P3) | 57,930,112 | `182119ab73cec89f07cc4cc207c295703ce4730515cd9ce7c8a35b8c55ebffb4` |
| `resume-p7-2400/facts.npz` | 58,052,177 | `21d931987ece907e42f9fa0ff7b4128be90b565a2cb548b2d823a1703bc9a29f` |
| `run-p7-2400-resume.35955/facts.npz` | 58,115,417 | `9661aa79c9318f23d24abbaf16a97ffd1e0a8b49e1f3a35f96261e18c109333f` |
| `resume2-p7-2400/facts.npz` | 58,621,035 | `1d02bbefe14c91cfc569696e43276f7c2994ffbad19869a1b66a111956f9d846` |
| `run-p7-2400-resume2.37210/facts.npz` | 58,631,190 | `b340cdb4cf0cf8f4af4c9c1a5d9d40adf53b943f41f4df7c27ae781c04d0aff9` |
| `resume3-p7-2400/facts.npz` | 58,636,505 | `8513c12c9b79fe2cd8059fe44921f4788d3cb73f4e9c74dbd355dd14e11ed3cd` |
| `resume3-truth-p7-2400/facts.npz` (the injection) | 2,778,545 | `dc3b2cd7bc0d375152a1721a941a70c17ce7fb6051b68503241f019088cdfe61` |
| `run-p7-2400-truth.38160/facts.npz` | 49,253,290 | `12e2632fda462e51c360e4ee6ad7ad36d667616231e707958fe0e429b26f5421` |
| `resume4-p7-2400/facts.npz` | 49,421,330 | `bd8d0e914692f9c67e3aac0340680b28c3bada0ea4a46bb17ca7550f0d27ce0f` |
| `run-p7-2400-truth2.42006/facts.npz` | 49,423,041 | `c5a0865f655786dc6364bb0ff8e3496a9ea0ac44cab38b65a03765bc2907d3b8` |
| `resume5-p7-2400/facts.npz` | 49,424,094 | `7f487bd3d47d821e838fb6f10671a8ea5f37038fc4b03e5dfee730e2ad6f1b89` |
| `resume6-p7-2400/facts.npz` | 49,426,783 | `78cccd546a796fdae438cc72a1f599c11503c3237c0cd25c285b9d53d54cf394` |
| `resume7-p7-2400/facts.npz` (equal to resume6) | 49,426,783 | `78cccd546a796fdae438cc72a1f599c11503c3237c0cd25c285b9d53d54cf394` |
| `resume8-p7-2400/facts.npz` | 49,427,282 | `974a9cf8a457a042e2f518e693e1b6a18f1e263fb9a01fea26393b883910381b` |
| `run-p7-2400-truth3.42408/facts.npz` | 49,427,212 | `f7358b38167da3fe0154089950f70f628e68a0896fda76c5f2d3c37808cd7ad4` |
| `resume9-p7-2400/facts.npz` (the end, equal to truth3's) | 49,427,212 | `f7358b38167da3fe0154089950f70f628e68a0896fda76c5f2d3c37808cd7ad4` |

**The owner's verdict, 2026-11-26, after the chain** (verbatim): "i do not plan to mix in the 1200 dpi sheet
or do multi sheet recovery. we'll have to fix D stage 1+2 first, and will then do recovery on the CMY
and K sheets that also have defects, once we can prove our work is good. right now, it is not". So this
addendum closes the page-7 chain.

**The owner's ruling on phase 2, 2026-11-27** (verbatim): "phase 2 is a
failed attempt, we document how it was designed, what it delivered and in
which ways it failed. maybe it will be recreated at a later time on a
different basis." Phase 2 is not in main; main took the sawtooth split in
its place (`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md`), and what
became of the review's ten decisions is the review's section 9. The other
defective sheets of this experiment wait for the proof.

## 049.18 The fourteen captures on machine 5, 2026-11-27 to 29

The owner's order, 2026-11-29: "make sure we record the results in e049
like the other all-out 7 page run". This section is that record. It covers
the fourteen captures of the seven pages as scanned, at 1200 and 2400 dpi
(`scratch/typed-11-11/stage5-cmy8-{1200,2400}-p{1..7}.tiff`), decoded on
the owner's machine 5 with main's code from 2026-11-27 to 29. No pixel was
repaired. **VERIFIED byte-exact, 9,703,936 B, sha256 `a54ffb5e…`, the
stage-5 payload of record (§049.9)**: first at 26,210 certificates
(`run-all14-seen.58076/report.json`), and at the end with 38,231 of the
39,312 tile streams certified, 1,081 open. The four receivers' payload
files and the maximal pass's `payload.bin` all hash to
`a54ffb5e418d0489b49f78c686b4e8b153ee3a855df772c3b4c4e1d810fa6666`
(sha256 of `out-all14-seen.tar`, `out-all14-seen-c.tar`,
`out-all14-seen2.tar`, `out-all14-seen3.tar` and
`build/analyzer/all14-seen2-max/payload.bin`, taken 2026-11-29 on machine 1).
The lab's line lists of §049.6 entered no run of this chain: every line
and joint in its sawtooth files is the blind detector's or the reading of
the snapshot's certified tiles (their `source`, `blind` or `truth`; no
file's notes name a list), the one list-mode file of the page-7 runs it
stood on is a reading of a decode's certified tiles written in the lab's
list format (049.18.1), and the lab's lists were used only to score the
first truth sight on machine 1 (049.18.3) (inf., from those files' notes).

**Where the numbers come from.** The files on machine 5's share, read from
machine 1 on 2026-11-29, read-only: the receiver's run directories under
`<volume>/scratch/e049-sawtooth/` (`argv`, `tree`, `report.json`,
the pane's files; no run directory holds a `summary.json`), the command's
output folders `seen-all14`, `seen-all14-2` and `seen-all14-3` (one
`.sawtooth.json` a scan, the resume snapshot named after the first scan),
the logs `seen-all14-3.log`, `run-all14-seen3.log`,
`ladder-all14-seen2-max.log` and `export-all14-max.log`, the export
`export-all14-max/` with its manifest, and the maximal pass
`<volume>/build/analyzer/all14-seen2-max/` (`ledger.md`,
`mints.jsonl` with its header and footer, `checkpoint.json`, `close.json`,
the first line of `ledger.jsonl`). The work of a run (jobs, cpu) is the sum
of `report.json`'s `scheduler.plugins`; the one receiver log of the
fourteen-capture runs, `run-all14-seen3.log`, prints the same sums for its run. Wall is `argv`
mtime to `report.json` mtime. A run's certificates by plane are its
`report.json`'s `plane_certs`, which count what that run minted. The count
of open keys at the end is from the certificates in the meta spine of
`run-all14-seen3.68902/facts.npz` (read with numpy, no blob decoded). The
scoring against the lab's lists is the lead's, on machine 1,
`scratch/sawtooth-review/machine-5_seen14_scoring.md`, cited "the machine 1
scoring". The owner's words are quoted as the lead's record holds them and
as the machine 1 scoring quotes them; no transcript was read for this
section. Times are CET, the share's mtimes as machine 1 reads them; machine 5's
own clock reads 9 h behind here too (`checkpoint.json` `written_at`
07:43:11 against its mtime 16:43). "(inf.)" marks an inference or a figure
computed here. Page index 0 is page 1 (each sawtooth file's `page_axes`).
A key is a tile stream, 5,616 a page, 39,312 for the volume (§049.8).

### 049.18.1 What was run, and why, in order

Every receiver run, the sights, the pass and the export ran on machine 5
with 18 workers; the page-7 truth reading below was made on machine 1 (inf.).
Every receiver run
carries `HOLO3_COLOR_ROW_ADOPT=last` in its `tree` file, beside the tree.

**What the chain stood on**, page 7 only, 2026-11-27, in the same folder.
`run-p7-2400-lab.48677` (tree 19fd75c4) decoded the 2400 dpi page 7 from
nothing under the blind detector's file `measured/`, open at 3,914; a
truth reading of its certified tiles, run on the branch truth-lines'
code (`measure/e049_truth_lines/from_windows.py`, its list written by
`interim_list.py`, the list's `source`, whose `result` is a path on
machine 1, `scratch/e049-truth-lines/from_windows/final/result.json`, and
whose `facts` is 48677's snapshot on the share: so made on machine 1, inf.;
the sawtooth file's notes call it "interim") and handed to the command's list
mode (the file `truth/stage5-cmy8-2400-p7.sawtooth.json`, its notes:
`list_family` `lab-v2`, "region 0's lines, both axes, and the capture's
joints are the reading of the decode's certified tiles"); `run-p7-2400-truth.50088` under it,
resumed from `truth/stage5-cmy8-2400-p7.refined.facts.npz` (its `argv`), not
from 48677's own snapshot, open at 4,127; `run-p7-2400-1200.50766` (tree d104768a) with the 1200 dpi
page 7 added, open at 4,219, under the blind file
`measured-1200/stage5-cmy8-1200-p7.sawtooth.json` (2,633,619 B, 11-27
16:17, its notes' `detector` `holo3-step-terms-1`); a truth sight `seen-p7` (snapshot sha256
`9716f046…`); `run-p7-seen.51633` (tree a7fd9110), open at 4,266 after
1:15:28, blocks short 9,642 and 9,639 (`run-p7-seen.51633/report.json`).
`run-p7-seen.51619` beside it holds an `argv` equal to `.51633`'s and no
report. These page-7 runs are not recorded further here; their reports and
logs are on the share.

1. **The blind run of the fourteen captures**, `run-all14.52291`, tree
   b044c7c1, 2026-11-27 20:44:56. Page 7's two captures under
   `seen-p7`'s files, the twelve others under the blind detector's
   (`blind-p1-p6/`, written 20:27 to 20:43), resumed from
   `run-p7-seen.51633`'s snapshot. `run-all14.52263` a minute before, on
   tree a7fd9110 with a byte-equal `argv`, left seven capture directories
   and no report. Between a7fd9110 and b044c7c1 only tests and one
   document changed under `src` (`git diff --stat`). The owner, 2026-11-28: "i've
   stopped the machine 5 run 7 certificates short after many many many
   iterations". The report: open at 26,190, block 0 short 7 with 6 of its
   21 groups open, block 1 solved.
2. **The first truth sight**, `seen-all14`, 2026-11-28 13:52:
   `./confetti.py sawtooth` with `--facts` on the stopped run's snapshot
   (the machine 1 scoring's header; each file's snapshot sha256 `48e2cada…`).
3. **The resumed decode under it**, `run-all14-seen.58076`, 13:52:50,
   without `--complete`: VERIFIED at 26,210 after 0:07:38, when the close
   broke the loop with work still queued (API.md: "VERIFIED breaks the
   loop and finishes at once"). The owner (15:00, the machine 1 scoring): "the
   machine 5 run decoded successfully".
4. **The same resume with `--complete`**, `run-all14-seen.58301`, 14:28:09,
   from the same snapshot (26,190 replayed), to 20:28:45, verified at
   27,863, work still queued at its end (the plugin rows' `queued`, 47,847).
   The owner: "i'd like to ctrl-c the receiver on machine 5, run anothe
   rsawtooth, and then another receiver, and then an all-out analyzer".
   The machine 1 scoring's header names this run as "a second run the owner
   stopped (run-all14-seen.58301)".
5. **The second truth sight**, `seen-all14-2`, 21:19, from 58301's snapshot
   (the machine 1 scoring; snapshot sha256 `cc7d1247…`).
6. **The resumed decode under it**, `run-all14-seen2.60778`, 21:46:06, with
   `--complete`, to 2026-11-29 02:34:27: verified at 28,171, work still
   queued at its end (the plugin rows' `queued`, 55,707). What stopped it the files do not say; the pass began
   about a minute later (inf.).
7. **The all-out analyzer**, the maximal pass `all14-seen2-max` on
   `run-all14-seen2.60778` itself, 02:35 (inf., `checkpoint.json`) to 17:11
   (inf.), 13 generations to its fixed point, +10,037 (049.18.4). It took
   the resumed run's directory without a union base: the report lists pages
   0 to 6, as §049.17.6 expected of a resumed run on this tree.
8. **The export** of the pass's certificates onto the run's snapshot,
   `export-all14-max`, done 17:49: 28,171 + 10,037 = 38,208.
9. **The third truth sight**, `seen-all14-3`, done 19:01, with `--facts` on
   the export (each file's snapshot sha256 `ede6e967…`, the export's
   output's).
10. **The resumed decode under it**, `run-all14-seen3.68902`, 20:25:19,
    with `--complete`, to 21:43:31: 38,208 replayed, +23, VERIFIED at
    38,231, its frontier empty ("frontier queued 0 [-] · in flight 0",
    `run-all14-seen3.log`). The owner, 2026-11-29: "the receiver is done,
    and unlocked some more".

### 049.18.2 The runs and the passes

**The receiver runs**, trees from each `tree` file (`git describe`
spelling `release-1-320-gb044c7c1…`), all on main. Busy workers is cpu
over wall (inf.).

| run | tree | started | resumed from (certificates replayed) | line files | this run C / M / Y | close | blocks | end | wall | cpu s | jobs | busy workers |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `run-all14.52263` | a7fd9110 | 11-27 20:43:34 | `run-p7-seen.51633` | `seen-p7`, `blind-p1-p6` | — | no report | — | before the next start, 1:22 later (inf.) | — | — | — | — |
| `run-all14.52291` | b044c7c1 | 11-27 20:44:56 | `run-p7-seen.51633` (4,266) | `seen-p7`, `blind-p1-p6` | 8,671 / 3,862 / 9,391 | open, 26,190 | 0 short 7 (6 of 21 groups open); 1 solved | stopped by the owner, work queued | 16:17:51 | 987,339.0 | 1,891,223 | 16.83 |
| `run-all14-seen.58076` | b044c7c1 | 11-28 13:52:50 | `seen-all14` (26,190) | `seen-all14` | 5 / 12 / 3 | verified, 26,210 | 2 of 2 solved | the close | 0:07:38 | 2,222.7 | 19,608 | 4.85 |
| `run-all14-seen.58301` | b044c7c1 | 11-28 14:28:09 | `seen-all14` (26,190) | `seen-all14`, `--complete` | 366 / 980 / 327 | verified, 27,863 | 2 of 2 solved | stopped, work queued | 6:00:36 | 351,392.9 | 862,924 | 16.24 |
| `run-all14-seen2.60778` | b044c7c1 | 11-28 21:46:06 | `seen-all14-2` (27,863) | `seen-all14-2`, `--complete` | 80 / 158 / 70 | verified, 28,171 | 2 of 2 solved | stopped, work queued | 4:48:21 | 260,438.1 | 633,527 | 15.05 |
| `run-all14-seen3.68902` | b044c7c1 | 11-29 20:25:19 | `seen-all14-3` (38,208) | `seen-all14-3`, `--complete` | 6 / 1 / 16 | verified, 38,231 | 2 of 2 solved | frontier empty | 1:18:12 | 72,409.2 | 107,183 | 15.43 |

K is 23,058 in every close, metadata rank 24 of 24. At the end each block
has 21 groups, every group solved, holding 17,261 to 17,294 rows against
11,529 needed (`have` 19,105 and 19,126). Contradictions in the reports: 4,
1, 1, 3 and 1; fold errors 0 in every run. In the stopped blind run's
block 0 the open groups held 11,522 to 11,531 rows against 11,529 needed
(`run-all14.52291/report.json`). The five reporting runs took 28:32:38 of
wall and 1,673,801.8 cpu-s; with the pass, the chain spans 48:58:35 from
the blind run's start to the last run's end (inf.). The blind run's rows,
by cpu: `tiles.swim` 279,095.6 s for 607 certificates, `tiles.local`
270,259.4 s for 1,877, `tiles.planek` 192,681.1 s for 3,723,
`tiles.retry` 82,966.5 s for 727, `tiles.scan` 23,570.9 s for 12,840,
`tiles.union` 11,304.6 s for 2,150; `place` 36,291.8 s and `refine.color`
31,442.5 s placed 12,406 and 12,391 poses; `color` 33,023.6 s in 680 jobs.

**The analyzer pass and the export.**

| step | built on (certificates) | settings | targets | generations | added C / M / Y | total | wall | peak GB |
|---|---|---|---|---|---|---|---|---|
| `all14-seen2-max` | `run-all14-seen2.60778` (28,171) | max: `everything+patch+pure+cli`, 19 arms, halo C 48, M 48, Y 32, rungs L0, L1, L2, L4, L3, L3f, L7a, L7b, L7c, cover 0.5, at most 32 generations, refit 2/26, seed 20260903 | 11,135 | 13, fixed point | 1,976 / 6,595 / 1,466 | 38,208 (its own close, verified) | 14:36:39 | 51.29 |
| `export-all14-max` | the run's snapshot (28,171) and the pass's ledger | — | — | — | 1,976 / 6,595 / 1,466 | 38,208 | done by 17:49 | — |

Settings from the ledger header and `ledger.md`; wall the mints footer's
`seconds` 52,599.4 and the log's "pass done: 10037 certificates over 13
generation(s) in 14:36:39"; peak RSS from the log's last generation line.
The files give the pass no cpu total.

**The commands.** A receiver run's line is its `argv` on the share,
verbatim. No file on the share holds the command's lines, the pass's line
or the export's; each line below says its source.

- `run-all14.52291`, its `argv`; `run-all14.52263`'s is the same, byte for
  byte:
  `./confetti3.py decode scratch/typed-11-11/stage5-cmy8-2400-p7.tiff scratch/typed-11-11/stage5-cmy8-1200-p7.tiff scratch/typed-11-11/stage5-cmy8-2400-p1.tiff scratch/typed-11-11/stage5-cmy8-2400-p2.tiff scratch/typed-11-11/stage5-cmy8-2400-p3.tiff scratch/typed-11-11/stage5-cmy8-2400-p4.tiff scratch/typed-11-11/stage5-cmy8-2400-p5.tiff scratch/typed-11-11/stage5-cmy8-2400-p6.tiff scratch/typed-11-11/stage5-cmy8-1200-p1.tiff scratch/typed-11-11/stage5-cmy8-1200-p2.tiff scratch/typed-11-11/stage5-cmy8-1200-p3.tiff scratch/typed-11-11/stage5-cmy8-1200-p4.tiff scratch/typed-11-11/stage5-cmy8-1200-p5.tiff scratch/typed-11-11/stage5-cmy8-1200-p6.tiff --dpi-force 2400 --dpi-force 1200 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --sawtooth scratch/e049-sawtooth/seen-p7/stage5-cmy8-2400-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-p7/stage5-cmy8-1200-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-2400-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-2400-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-2400-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-2400-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-2400-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-2400-p6.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-1200-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-1200-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-1200-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-1200-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-1200-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/blind-p1-p6/stage5-cmy8-1200-p6.sawtooth.json --resume scratch/e049-sawtooth/run-p7-seen.51633/facts.npz --max-pages 7 --workers 18 --diag 8023 --run-dir scratch/e049-sawtooth/run-all14 --out scratch/e049-sawtooth/out-all14.tar`
- `run-all14-seen.58076`, its `argv`:
  `./confetti3.py decode scratch/typed-11-11/stage5-cmy8-2400-p7.tiff scratch/typed-11-11/stage5-cmy8-1200-p7.tiff scratch/typed-11-11/stage5-cmy8-2400-p1.tiff scratch/typed-11-11/stage5-cmy8-2400-p2.tiff scratch/typed-11-11/stage5-cmy8-2400-p3.tiff scratch/typed-11-11/stage5-cmy8-2400-p4.tiff scratch/typed-11-11/stage5-cmy8-2400-p5.tiff scratch/typed-11-11/stage5-cmy8-2400-p6.tiff scratch/typed-11-11/stage5-cmy8-1200-p1.tiff scratch/typed-11-11/stage5-cmy8-1200-p2.tiff scratch/typed-11-11/stage5-cmy8-1200-p3.tiff scratch/typed-11-11/stage5-cmy8-1200-p4.tiff scratch/typed-11-11/stage5-cmy8-1200-p5.tiff scratch/typed-11-11/stage5-cmy8-1200-p6.tiff --dpi-force 2400 --dpi-force 1200 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p6.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p6.sawtooth.json --resume scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p7.resume.facts.npz --max-pages 7 --workers 18 --diag 8023 --run-dir scratch/e049-sawtooth/run-all14-seen --out scratch/e049-sawtooth/out-all14-seen.tar`
- `run-all14-seen.58301`, its `argv`:
  `./confetti3.py decode scratch/typed-11-11/stage5-cmy8-2400-p7.tiff scratch/typed-11-11/stage5-cmy8-1200-p7.tiff scratch/typed-11-11/stage5-cmy8-2400-p1.tiff scratch/typed-11-11/stage5-cmy8-2400-p2.tiff scratch/typed-11-11/stage5-cmy8-2400-p3.tiff scratch/typed-11-11/stage5-cmy8-2400-p4.tiff scratch/typed-11-11/stage5-cmy8-2400-p5.tiff scratch/typed-11-11/stage5-cmy8-2400-p6.tiff scratch/typed-11-11/stage5-cmy8-1200-p1.tiff scratch/typed-11-11/stage5-cmy8-1200-p2.tiff scratch/typed-11-11/stage5-cmy8-1200-p3.tiff scratch/typed-11-11/stage5-cmy8-1200-p4.tiff scratch/typed-11-11/stage5-cmy8-1200-p5.tiff scratch/typed-11-11/stage5-cmy8-1200-p6.tiff --dpi-force 2400 --dpi-force 1200 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p6.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14/stage5-cmy8-1200-p6.sawtooth.json --resume scratch/e049-sawtooth/seen-all14/stage5-cmy8-2400-p7.resume.facts.npz --max-pages 7 --workers 18 --diag 8023 --run-dir scratch/e049-sawtooth/run-all14-seen --out scratch/e049-sawtooth/out-all14-seen-c.tar --complete`
- `run-all14-seen2.60778`, its `argv`:
  `./confetti3.py decode scratch/typed-11-11/stage5-cmy8-2400-p7.tiff scratch/typed-11-11/stage5-cmy8-1200-p7.tiff scratch/typed-11-11/stage5-cmy8-2400-p1.tiff scratch/typed-11-11/stage5-cmy8-2400-p2.tiff scratch/typed-11-11/stage5-cmy8-2400-p3.tiff scratch/typed-11-11/stage5-cmy8-2400-p4.tiff scratch/typed-11-11/stage5-cmy8-2400-p5.tiff scratch/typed-11-11/stage5-cmy8-2400-p6.tiff scratch/typed-11-11/stage5-cmy8-1200-p1.tiff scratch/typed-11-11/stage5-cmy8-1200-p2.tiff scratch/typed-11-11/stage5-cmy8-1200-p3.tiff scratch/typed-11-11/stage5-cmy8-1200-p4.tiff scratch/typed-11-11/stage5-cmy8-1200-p5.tiff scratch/typed-11-11/stage5-cmy8-1200-p6.tiff --dpi-force 2400 --dpi-force 1200 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p6.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-1200-p6.sawtooth.json --resume scratch/e049-sawtooth/seen-all14-2/stage5-cmy8-2400-p7.resume.facts.npz --max-pages 7 --workers 18 --diag 8023 --run-dir scratch/e049-sawtooth/run-all14-seen2 --out scratch/e049-sawtooth/out-all14-seen2.tar --complete`
- `run-all14-seen3.68902`, its `argv`:
  `./confetti3.py decode scratch/typed-11-11/stage5-cmy8-2400-p7.tiff scratch/typed-11-11/stage5-cmy8-1200-p7.tiff scratch/typed-11-11/stage5-cmy8-2400-p1.tiff scratch/typed-11-11/stage5-cmy8-2400-p2.tiff scratch/typed-11-11/stage5-cmy8-2400-p3.tiff scratch/typed-11-11/stage5-cmy8-2400-p4.tiff scratch/typed-11-11/stage5-cmy8-2400-p5.tiff scratch/typed-11-11/stage5-cmy8-2400-p6.tiff scratch/typed-11-11/stage5-cmy8-1200-p1.tiff scratch/typed-11-11/stage5-cmy8-1200-p2.tiff scratch/typed-11-11/stage5-cmy8-1200-p3.tiff scratch/typed-11-11/stage5-cmy8-1200-p4.tiff scratch/typed-11-11/stage5-cmy8-1200-p5.tiff scratch/typed-11-11/stage5-cmy8-1200-p6.tiff --dpi-force 2400 --dpi-force 1200 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 2400 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --dpi-force 1200 --format 1i300-cmy8-r0775x0850x0700-p120-v1@52x36 --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p7.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p6.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p1.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p2.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p3.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p4.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p5.sawtooth.json --sawtooth scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-1200-p6.sawtooth.json --resume scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p7.resume.facts.npz --max-pages 7 --workers 18 --diag 8023 --run-dir scratch/e049-sawtooth/run-all14-seen3 --out scratch/e049-sawtooth/out-all14-seen3.tar --complete`
  The command's own suggestion at the end of `seen-all14-3.log` is the
  same scans, `--dpi-force` values, `--format`, `--sawtooth` files and
  `--resume`, with `--out scratch/e049-sawtooth/seen-all14-3/stage5-cmy8-2400-p7.decode`
  and no `--max-pages`, `--workers`, `--diag`, `--run-dir` or `--complete`;
  the run added those and its own `--out`.
- The first truth sight, the machine 1 scoring's header, abbreviated there:
  `./confetti.py sawtooth ... --facts run-all14.52291/facts.npz --out seen-all14 --workers 18`.
  The second and third sights' lines are on no file. What their files show:
  the fourteen scans with their resolutions, the format
  `1i300-cmy8-r0775x0850x0700-p120-v1@52x36`, `--facts` on the snapshot
  whose sha256 each file names (`cc7d1247…` and `ede6e967…`), the output
  folders `seen-all14-2` and `seen-all14-3`; no `--list`.
- The maximal pass, the line the lead gave as `analyzer/README.md` §2.11's
  rung 2 (from the lead's record, not from a file):
  `--profile everything+patch+pure --halo-cells C=48,M=48,Y=32 --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --knob refit_rounds=2 --knob refit_max_evidence=26 --cover-fraction 0.5 --fixed-point --max-generations 32 --workers 18`.
  The ledger header agrees with every part of it (`L7` written out as
  `L7a`, `L7b`, `L7c`, `knobs_from` `profile:everything+patch+pure+cli`)
  and adds what the line lacks: `run_dir`
  `scratch/e049-sawtooth/run-all14-seen2.60778`, `targets_from`
  `residue`, the output `build/analyzer/all14-seen2-max/`. The log's first
  line: "targets 11135  arms 19  rules ('sum', 'best', 'platt', 'corr',
  'platt-state')  rungs ('L0', 'L1', 'L2', 'L4', 'L3', 'L3f', 'L7', 'L7c')
  workers 18  generations <=32". README's rung 2 says `--workers 14`; this
  pass ran 18.
- The export, its manifest's arguments (no line on file): snapshot
  `scratch/e049-sawtooth/run-all14-seen2.60778/facts.npz`, ledger
  `build/analyzer/all14-seen2-max/ledger.jsonl`, output
  `scratch/e049-sawtooth/export-all14-max/facts.npz`, tool
  `analyzer export-facts`.

### 049.18.3 What the truth sights read

A truth sight reads the lines and joints where the snapshot's certified
tiles see a scan and writes them over the blind file's; where they are
blind, the blind file stands. In the files a line or joint is "from the
truth" (`source` `truth`), "kept" (the blind detector's, not removed) or
"removed" (the blind detector's, with a reason). Totals over the fourteen
scans, from the files' `notes.truth`:

| sight | snapshot (certificates) | file row lines | file col lines | file joints | rows: truth / kept / removed | cols: truth / kept / removed | joints: truth / kept / removed | tile-planes read | read back: agree / differ / refused |
|---|---|---|---|---|---|---|---|---|---|
| `seen-all14` | `run-all14.52291` (26,190), `48e2cada…` | 1,981 | 1,393 | 165 | 1,974 / 7 / 1,974 | 1,369 / 24 / 1,396 | 154 / 11 / 159 | 52,360 | 10,024 / 4,332 / 53 |
| `seen-all14-2` | `run-all14-seen.58301` (27,863), `cc7d1247…` | 1,981 | 1,392 | 157 | 1,974 / 7 / 1,974 | 1,372 / 20 / 1,400 | 154 / 3 / 167 | 55,703 | 10,493 / 4,289 / 11 |
| `seen-all14-3` | `export-all14-max` (38,208), `ede6e967…` | 1,981 | 1,383 | 155 | 1,974 / 7 / 1,974 | 1,372 / 11 / 1,409 | 154 / 1 / 169 | 76,398 | 11,270 / 3,429 / 0 |

No tile-plane read failed in any sight. The removals' reasons: lines "the
same line" 3,299, 3,304 and 3,323, "no line here" 71, 70 and 60; joints
"the truth's joint there" 131 in each, "a sighted position" 28, 36 and 38.
Every joint lies on the column axis; 8 blind row joints were removed in
each sight. The tile-planes read rose with the snapshot: 52,360, 55,703
and 76,398 of the 78,624 the fourteen scans hold (inf.).

**Per scan, the third sight** (`seen-all14-3.log`, equal to its files),
with what the first and second kept of the blind file's columns and
joints (their files):

| scan | file rows / cols / joints | rows kept | cols from the truth | cols kept, 1st / 2nd / 3rd | joints kept, 1st / 2nd / 3rd | tile-planes read | read back agree / differ |
|---|---|---|---|---|---|---|---|
| 2400-p7 | 143 / 98 / 11 | 2 | 98 | 0 / 0 / 0 | 0 / 0 / 0 | 5,546 | 1,026 / 175 |
| 1200-p7 | 141 / 100 / 11 | 0 | 98 | 2 / 2 / 2 | 0 / 0 / 0 | 5,546 | 671 / 136 |
| 2400-p1 | 141 / 99 / 11 | 0 | 98 | 1 / 1 / 1 | 0 / 0 / 0 | 5,508 | 1,063 / 276 |
| 2400-p2 | 141 / 98 / 11 | 0 | 98 | 0 / 0 / 0 | 0 / 0 / 0 | 5,501 | 806 / 370 |
| 2400-p3 | 141 / 98 / 11 | 0 | 98 | 1 / 1 / 0 | 0 / 0 / 0 | 5,363 | 704 / 375 |
| 2400-p4 | 141 / 98 / 11 | 0 | 98 | 4 / 5 / 0 | 0 / 0 / 0 | 5,337 | 616 / 399 |
| 2400-p5 | 141 / 98 / 11 | 0 | 98 | 3 / 2 / 0 | 0 / 0 / 0 | 5,367 | 1,110 / 315 |
| 2400-p6 | 142 / 98 / 11 | 1 | 98 | 0 / 0 / 0 | 0 / 0 / 0 | 5,571 | 945 / 202 |
| 1200-p1 | 142 / 100 / 11 | 1 | 98 | 2 / 2 / 2 | 0 / 0 / 0 | 5,508 | 699 / 172 |
| 1200-p2 | 142 / 98 / 11 | 1 | 98 | 0 / 0 / 0 | 0 / 0 / 0 | 5,498 | 529 / 223 |
| 1200-p3 | 141 / 100 / 11 | 0 | 98 | 5 / 2 / 2 | 8 / 1 / 0 | 5,364 | 943 / 232 |
| 1200-p4 | 141 / 99 / 12 | 0 | 98 | 3 / 2 / 1 | 2 / 2 / 1 | 5,348 | 637 / 175 |
| 1200-p5 | 142 / 100 / 11 | 1 | 98 | 2 / 2 / 2 | 1 / 0 / 0 | 5,370 | 839 / 215 |
| 1200-p6 | 142 / 99 / 11 | 1 | 98 | 1 / 1 / 1 | 0 / 0 / 0 | 5,571 | 682 / 164 |

Every scan's rows hold 141 lines from the truth in every sight, and every
scan's joints 11 from the truth. In the first sight page 3 at 1200 held 95
column lines from the truth, in the later two 98. The seven kept row lines
are the same seven in all three sights: two on 2400-p7, one each on
2400-p6 and 1200-p1, p2, p5 and p6.

**The machine 1 scoring of the first sight** against the lab's lists
(`scratch/typed-11-11/stage5-cmy8-{1200,2400}-p{1..7}-reinserted.lines.json`,
version 2 but for 2400-p7's, version 1), totals of its tables (inf.):
rows, 1,974 of the lab's 1,974 lines at their cell, none a cell off, 7
false and none missed; the 7 false stand at the page's first or last cells,
"the blind detector's edge lines, which main's form does not filter", the
seven kept row lines above. Columns, 1,347 of the lab's 1,373 at their
cell, none a cell off, 43 false, 26 missed; 13 of the missed and 14 of the
false on 2400-p3, where "the file and the lab disagree about where the
lines are in those bands by about ten cells; which side is right the files
do not tell". Joints, matched within one cell: all 154 of the lab's, 11
extra, 8 of them on 1200-p3, 2 on 1200-p4, 1 on 1200-p5. Of the eight on
1200-p3, "the seven extra joints of page 3 at 1200 cluster between 4,073
and 4,200 px: the 'crazy scanner joints' of the blind file for that
capture" (the scoring's words; its table counts 8); the eighth is the one
at 9,481 px (the first sight's file for that scan, inf.). Of the second sight it scored page 3 at 1200's joints only: 12 in
the file, the lab's 11 matched, 1 extra at 9,481 px, positions within
0.56 px. The owner, 2026-11-29 00:40 (the machine 1 scoring): "true seeing
sawtooth has recovered 1200 dpi page 3 from the crazy scanner joints to
something that looks correct". The third sight was not scored against the
lab's lists; its files hold 155 joints, the 154 from the truth and one
kept on 1200-p4, and 2400-p3's 98 column lines all from the truth.

### 049.18.4 The maximal pass and the export

**The pass**, `build/analyzer/all14-seen2-max/`. Header: 19 arms
(`subtract+offset` to `mixture+offset`, `refused_arms` none), rules sum,
best, platt, corr, platt-state, `ctx_mode` production, cover 0.5, halo C
48, M 48, Y 32 from the command line, at most 32 generations, fixed point,
re-roll on L0 to L2 with the re-roll-only arms `pure+committed` and
`pure+field2`, `patch_selftrain_rounds` 4, refit 2 rounds of at most 26,
not non-blind, 11,135 targets from the residue, the fourteen captures. Its
generations, from the log's "generation N done" lines:

| generation | pending | added | total | wall |
|---|---|---|---|---|
| 0 | 11,135 | 7,832 | 7,832 | 9:06:51 |
| 1 | 2,891 | 1,609 | 9,441 | 3:00:38 |
| 2 | 1,071 | 434 | 9,875 | 1:22:49 |
| 3 | 404 | 123 | 9,998 | 0:35:17 |
| 4 | 151 | 23 | 10,021 | 0:15:13 |
| 5 | 36 | 7 | 10,028 | 0:04:28 |
| 6 | 15 | 2 | 10,030 | 0:02:22 |
| 7 | 8 | 1 | 10,031 | 0:01:59 |
| 8 | 6 | 2 | 10,033 | 0:01:15 |
| 9 | 7 | 2 | 10,035 | 0:01:42 |
| 10 | 6 | 1 | 10,036 | 0:01:36 |
| 11 | 6 | 1 | 10,037 | 0:01:17 |
| 12 | 6 | 0 | 10,037 | 0:01:07 |

Stop reason "fixed point" (the mints footer), 0 refused in every
generation. Its mints by certifying rung and stream (`mints.jsonl`, equal
to the export manifest's `by_stream` and `by_rung`):

| rung | C | M | Y | all |
|---|---|---|---|---|
| L0 | 1,616 | 5,811 | 1,157 | 8,584 |
| L1 | 41 | 106 | 33 | 180 |
| L2:damped@300 | 142 | 257 | 199 | 598 |
| L2:layered@300 | 48 | 111 | 70 | 229 |
| L3f.r0 | 119 | 284 | 6 | 409 |
| L3f.r1 | 9 | 25 | 1 | 35 |
| L4 | 1 | 1 | 0 | 2 |
| all | 1,976 | 6,595 | 1,466 | 10,037 |

By page index (C / M / Y): 0, 178 / 844 / 111; 1, 247 / 835 / 230; 2,
345 / 1,024 / 218; 3, 280 / 718 / 71; 4, 287 / 1,342 / 456; 5, 390 / 999
/ 198; 6, 249 / 833 / 182 (`mints.jsonl`). By the analyzer's bands
(`ledger.md`, targets / certified): C dead 1,386 / 1,085, live 339 / 313,
marginal 662 / 578; M dead 2,552 / 2,173, live 459 / 455, marginal 4,099 /
3,967; Y dead 45 / 43, live 359 / 325, marginal 1,234 / 1,098. The
arms' first-success marginals (`ledger.md`): `patch+offset` 4,912,
`patch+affine` 4,385, `patch+field2+offset` 2,156, `patch+committed`
1,420, `rings+offset` 408, `subtract+offset` 200, the other ten 1 to 92
each. The rule `sum|reroll:patch+offset` was first to certify 2,800, and
the only rule for those 2,800. Exposure: 10,039 distinct consultations,
E[false] 2.34e-06 against the bound 0.01; 1 row corroborated by
independent captures, 0 contradictions refused. Controls and parity: "NOT
RUN". The pass's own close: verified, 38,208 certificates (28,171 the
receiver's, 10,037 its own), the consistency check proven with 0
inconsistent (`n_redundant` 241,042, `n_consistent` 725,260), payload
sha256 `a54ffb5e…`.
The ledger: 15,742 rows read, 4,607 superseded (the log), 47,579,740,182 B
on disk.

**The export**, `export-all14-max/facts.npz.manifest.json`: the snapshot
`run-all14-seen2.60778/facts.npz` (sha256 `1bfefa6b…`, 68,675 facts,
28,171 certificates) and the ledger (sha256 `6c5a8c64…`, 15,742 rows,
4,607 superseded, not partial, no truncated lines); added 10,037, all
certified, none from a list rung, 0 already certified, 0 skipped on any
count; output 78,712 facts and 38,208 certificates (sha256
`ede6e96711bf…`); verified, the snapshot's facts unchanged, 10,037
appended; the consistency check proven in 282.4 s. The log's last line:
"scratch/e049-sawtooth/export-all14-max/facts.npz: 28171 + 10037 = 38208
certificates (0 already certified, 0 from list rungs)".

### 049.18.5 What stayed open

**After `run-all14-seen3.68902`**: VERIFIED, 38,231 equations over K 23,058, both
blocks and all 42 groups solved (049.18.2). 38,231 of the 39,312 keys are
certified and 1,081 open, from the certificates in the final snapshot's
meta spine, 38,231 unique keys:

| page index | C certified / open | M certified / open | Y certified / open | all planes |
|---|---|---|---|---|
| 0 | 1,838 / 34 | 1,816 / 56 | 1,857 / 15 | 5,511 / 105 |
| 1 | 1,829 / 43 | 1,818 / 54 | 1,856 / 16 | 5,503 / 113 |
| 2 | 1,778 / 94 | 1,755 / 117 | 1,833 / 39 | 5,366 / 250 |
| 3 | 1,752 / 120 | 1,766 / 106 | 1,837 / 35 | 5,355 / 261 |
| 4 | 1,790 / 82 | 1,753 / 119 | 1,834 / 38 | 5,377 / 239 |
| 5 | 1,860 / 12 | 1,845 / 27 | 1,867 / 5 | 5,572 / 44 |
| 6 | 1,850 / 22 | 1,835 / 37 | 1,862 / 10 | 5,547 / 69 |
| all | 12,697 / 407 | 12,588 / 516 | 12,946 / 158 | 38,231 / 1,081 |

By origin, from the certificates' `source`: the receiver 28,194 (C 10,721,
M 5,993, Y 11,480; `tiles/scan` 15,695, `tiles/planek150` 5,952,
`tiles/union` 2,356, `tiles/local150` 2,216, `tiles/swim150` 1,002,
`tiles/retry150` 973), the analyzer 10,037. The snapshot holds 7,514
placements, as many as the last run's `place` row placed poses, so the
truth sight's snapshot carried none (inf.). For reference, not like for like: the
repaired chain of §049.7 ended at 38,899 certified and 413 open (C 162, M
196, Y 55; §049.8), on repaired pixels.

**What the record cannot say.**

- Six keys, two of each stream (inf.), were neither certified before the
  pass nor among its targets: 39,312 − 28,171 = 11,141 against 11,135
  targets. After the pass its bands leave C 411, M 515, Y 172 open; the
  end's 407, 516, 158 are those less the last run's 6, 1, 16, plus 2 each
  (inf.). The files do not say which keys or why.
- Where the open keys lie on the page beyond the page and plane, and what
  defect holds them: no per-tile map was made, the scans were not looked
  at, and no lab tile score was compared, as §049.17.9 did for page 7.
- Whether the second and third sights' lines stand at the lab's cells:
  only the first sight and the second's joints on one scan were scored.
  On 2400-p3, which side of the ten-cell disagreement is right.
- The pass's cpu, and how busy its 18 workers were.
- What stopped `run-all14-seen2.60778`, and the exact start of the pass,
  of the export and of the second and third sights: no line, log or
  transcript for them was read.
- `run-all14.52263`'s end: it left no report and no log on the share.
- Whether the repaired scans alone, or these scans from nothing, close: no
  run tried either; the first run of the fourteen resumed page 7's 4,266.
- A further maximal pass, `all14-seen3-max` (`ladder-all14-seen3-max.log`,
  "targets 1078", output in `build/analyzer/all14-seen3-max/`), began on
  machine 5 after this section was written, on 2026-11-29 about 23:42; at the
  log's state of 23:50 it stood in generation 0. It is not recorded here.

**Files**, on machine 5's share, from machine 1
`<volume>/scratch/e049-sawtooth/`: the run directories
`run-p7-2400-lab.48677`, `run-p7-2400-truth.50088`,
`run-p7-2400-1200.50766`, `run-p7-seen.51633`, `run-all14.52263`,
`run-all14.52291`, `run-all14-seen.58076`, `run-all14-seen.58301`,
`run-all14-seen2.60778`, `run-all14-seen3.68902`; the line files
`measured/`, `measured-1200/`, `truth/`, `seen-p7/`, `blind-p1-p6/`, `seen-all14/`,
`seen-all14-2/`, `seen-all14-3/`; `export-all14-max/` with its manifest;
the logs named above; the payload files `out-all14-seen.tar`,
`out-all14-seen-c.tar`, `out-all14-seen2.tar`, `out-all14-seen3.tar`. The
pass: `<volume>/build/analyzer/all14-seen2-max/`. The snapshots by
the sha256 the files give (not re-hashed here):
`run-all14-seen2.60778/facts.npz` `1bfefa6b0e9e1d242828c5a6e88d9f3fd44fdd8096f4f0c8107e07c0ba785e36`
(the export manifest); `export-all14-max/facts.npz`
`ede6e96711bfff3d1b1715ffb8efa0b71530e65bc05f7adc8ea2bc58c32ced86` (the
manifest, and the third sight's files); the first sight's
`48e2cadae43b757a9caff440d3d173b0fa161ba66f2e4b9c7725007e084d1562` and
the second's `cc7d124725f5545f12b409764785de85fc724e45ba3e1304d1d70ad37ab6ae83`
(their files; the machine 1 scoring names the runs, `run-all14.52291` and
`run-all14-seen.58301`, as the sights' inputs, not these hashes; no hash
was taken here).
