# 048 — two rows hand-cut on 2026-10-30: A, c2-k-r0547-p300@20x20 in 82 strips, closed from two views; D, c2-cmy-r0547-p200@20x20 in nine strips and 124 chips, closed from three

STATUS: GENERATED 2026-10-30 ~14:09 (job + payload byte-identical by
`experiments/048-fine-k-cuts-p300/generate_set.py --verify`; the GT
`page000_gt.npy` byte-identical by `cmp`, which `--verify` does not check);
simulated round trip VERIFIED before the print; PRINTED by the owner the same
afternoon on the HP M281 (home) by `lpr -o raw` (the owner, 2026-10-30: "both lpr -o raw", the K sheet and the cmy p200 sheet); CUT BY HAND into strips; SCANNED twice
(15:08, 15:35; the same pieces moved on the glass between them; scanner
inferred, §048.0). **One view: NOT RECOVERED, 173 of 184 symbols (M2).
Two views: VERIFIED byte-exact, 43,825 B, sha256 `217b081f…` == the
counting payload, at 185 certificates (M3) and 219 with `--complete`
(M4).** 82 pieces in the capture: 1 at DIN 66399 P-5, 57 at P-4, 24 at P-3;
80 placed in at least one view: all 24 P-3, 56 of the 57 P-4, not the P-5.
About a third of the page (136 of 400 tiles) never reached the glass.
Single sheet, one K row — NO promotion; the row stays PROVISIONAL.

**Sheet D** (§048.8–§048.15, added 2026-10-31): `c2-cmy-r0547-p200@20x20`,
96,300 B counting payload (k = 6), GENERATED 16:37 the same day, no
simulated round trip, PRINTED by the owner on the M281 by `lpr -o raw`,
SCANNED whole at 600 dpi (VERIFIED, 796 of 800 tile-streams), CUT BY HAND
into nine strips and about 124 one-tile chips with a third of the sheet
(about 130 tiles, most of rows 0–8 x columns 5–19) kept off the glass, SCANNED four times
(4800, 1200, 2400, 2400; the pieces rearranged between). **No view run alone
closes (245, 352, 368 of 384; the 4800 never ran alone); the 1200 + 4800 pair 347; 1200 + 2400 +
4800 VERIFIED byte-exact at 423 (D4); all four at 451 (D6).** A chip
(median 4.2 x 7.0 mm, 28 mm²) never shows a whole tile: no separated piece
decoded an address word, 197 of 199 placements began cold, the chips
placed 50 / 52 / 61 / 48 % per view (0.69 at one tile's area) — by area,
not width — and the tiles reached by
chips alone gave 129 of the 423 certificates (30 %). One sheet per row:
NO promotion, both rows PROVISIONAL.

The owner's ask (2026-10-30) was one K sheet and one number: "can you give
me a .ps at c2-k-r0547 ... how many bytes of payload?"; the cmy/cmy8 sheets
and the sim round trips were beyond it. First row at any `p` but 100 (K) /
120 (colour) on paper (FORMAT-SPACE §18, HOLO-DESIGN §13.37,
P-AXIS-DESIGN:15); it touches INNER-CODE-SYNTHESIS-2026-10-27 §8 item (f),
"which p a shredder-resistant row runs at".

## 048.0 What was printed

`c2-k-r0547-p300@20x20` (canonical `1i300-k-r0547-p300-v1@20x20`, seed
`holo/v2/1i300-k-r0547-p300-v1@20x20`, site seed `holo/v1/sites/p300`) on
A4-6mm (the default paper), 600 dpi, 2 dots per cell; field 1280 x 1280
cells = 108.4 mm square centred on A4 (borders 94.32 mm top/bottom, 50.8
mm left/right; `manifest.json`), 400 tiles of 64 x 64 cells = 5.42 mm,
`--source-fraction 0.5`.

Capacity: per tile 1,907 fountain bits = k_bits 2,240 − p 300 − CRC 32 − 1
metadata bit; K = 184 source symbols of 400 after a 16-symbol reserve;
184 x 1,907 = 350,888 bits = 43,861 B − 36 B envelope = **43,825 B**, the
row's `max_payload_bytes` for one page at q 0.5 (K/N 0.46, the generate
log). The close needs 184 tiles = 46 % of the page.

Payload: e039's counting rule byte[i] = (i + 0x39 + k) mod 256 with k = 3
(continuing e044's 0, 1 and e046's 2); sha256 `217b081f375104e2b91a740311f336ca593f35b1450ab61f5bfb831db2001e4a`.
Job `page000.ps` 1,651,731 B, sha256 `e39a48a8a9e61c15ffc1ec3b33e5a7c033ac91b50a69866185914c3fe74dd2db`.
Generated with `--printer hp-m281`, which the manifest records and nothing
else uses: the K job's bytes do not depend on `--printer` (`emit.py`, the K
leaf). Generated on worktree `claude/shredder-experiment-kcmy-28cac9` at
`b3077a34` (run-dir tree marker "release-1").

Simulated round trip before the print (`gs tiff24nc` 600 dpi →
`holo.qualification.color_distort --profile nominal --output-dpi 1200
--seed 0` → `confetti3.py decode --dpi 1200`): **VERIFIED, 187
certificates** (tiles.scan 185, tiles.retry 2), 53.5 cpu-s (the log records cpu-s only, no wall clock)
(`scratch/e048/sim/K/decode.log`).

The print: the owner, 2026-10-30 between 14:10 and 15:08, **engine not
recorded**; cut by hand into strips ("fine-k-cuts"). Scans
`fine-k-cuts-2400-1.tiff` (written 15:08) and `-2.tiff` (15:35), each
572,954,846 B, 8-bit grey, 20416 x 28064 px at 2400 dpi (capture ids
`1e5423893788`, `c1fd98a63edd` = each file's sha256 prefix); the same
pieces, each moved on the glass between them. Scanner **inferred**, not
recorded: the Canon flatbed, 2400 dpi grey (geometry identical to e046's
Canon 2400 captures). 136 of 400 tiles have no support in either capture —
the top tile rows of the page (page pane): about a third of the page never
reached the glass.

Not part of this experiment, recorded for completeness — two unprinted p300
siblings of the same session: B `c2-cmy-r0547-p300@20x20`, k = 4, 91,500 B,
job 3,072,028 B, `--printer hp-m281` (rgb route; `--printer` matters only
for cmy, the route carries the engine's measured solid RGB points), sim
VERIFIED at 385; C `c2-cmy8-r0547-p300@20x20`, k = 5, 138,698 B, job
6,605,431 B, `--printer xerox-altalink-c8245` (cmyk1; hp-m281 refuses cmy8,
"the rgb route prints single-toner cells only; CMY8 has overlap states",
`emit.py` `color_route`), sim VERIFIED at 584. Digests in §048.7.

## 048.1 Runs

This machine (10 cores, 64 GB), tree `b3077a34`, `HOLO3_COLOR_ROW_ADOPT=last`.
Every argv as recorded in the run's `decode.log` (prefix `confetti3.py
decode`; `<1>`, `<2>` = `../../../scratch/fine-k-cuts-2400-1.tiff`,
`-2.tiff`, today under `scratch/e048/captures/`; every run also carries
`--format c2-k-r0547-p300@20x20 --workers 8 --diag 8023 --run-dir
build/<dir>/rundir --out build/<dir>/payload.bin`).

| run | when | argv beyond the common part | exit | result |
|---|---|---|---|---|
| M1 | 15:14:21 → 15:18:08 | `<1> --dpi 2400` (no `--max-pages`) | 137 (SIGKILL) | died in the survey; `rundir.32948` holds argv, tree and the decimation pyramid (l00/l01/l02) only |
| M2 | 15:19:50 → 15:21:59 | `<1> --dpi 2400 --max-pages 1` | 2 | NOT RECOVERED, 173 certificates, frontier empty (`rundir.34058`) |
| M3 | 15:36:00 → 15:38:10 | `<1> <2> --dpi 2400 --dpi 2400 --max-pages 1` | 0 | VERIFIED 43,825 B at 185 (`rundir.34633`) |
| M4 | 15:39:45 → 15:42:15 | `<1> <2> --dpi 2400 --dpi 2400 --max-pages 1 --complete` | 0 | VERIFIED, same sha, at 219 (`rundir.34839`) |

`<dir>`: M1, M2 `fine-k-cuts-2400-1`; M3 `fine-k-cuts-2400-both`; M4
`fine-k-cuts-2400-both-complete`. M1's cause is the owner's: a cuts decode
takes `--max-pages 1`, "cold-rest can go crazy otherwise" — not
independently verified. M3 and M4 `payload.bin` are cmp-identical to the
printed payload. Logs and run dirs: `scratch/e048/runs/M1`–`M4/`.

## 048.2 One view: NOT RECOVERED at 173 (M2)

Scan 1 alone (counts in §048.3's table, `scratch/e048/runs/M2/decode.log`):
**CERTIFIED 173**, metadata rank 24/24, block 0 needed 11 more symbols. The
frontier ran empty (queued 0, in flight 0): nothing left to try on this
view, with 51 tiles at FLOOR and 21 at ATTEMPTED.

After the stall the owner: "i've moved each piece. start a second receiver
using both available scans".

## 048.3 Two views: VERIFIED at 185, complete at 219 (M3, M4)

After M3 closed, the owner: "--complete".

| run | regions | support cells | calibrated | UNKNOWN / ADDRESSED / FLOOR / ATTEMPTED / CERTIFIED | certificates by row | jobs, cpu-s | place jobs, poses, words |
|---|---|---|---|---|---|---|---|
| M2 (one view) | 82 | 974,374 | 658/681 | 137 / 18 / 51 / 21 / 173 | scan 168, local 4, retry 1 | 6,784, 573.1 | 2,036, 464, 19 |
| M3 (two, to close) | 166 (82 + 84) | 1,951,946 | 829/847 | 136 / 19 / 43 / 17 / 185 | scan 156, union 25, retry 4 | 9,657, 704.0 | 3,443, 602, 34 |
| M4 (two, `--complete`) | 166 | 1,951,946 | 953/975 | 136 / 17 / 24 / 4 / 219 | scan 177, union 37, retry 4, local 1 | 10,930, 847.0 | 3,804, 748, 34 |

M3 closed one symbol over K (185/184) with 301 jobs still queued; 25 of its
185 certificates (13.5 %) are `tiles.union`, the cross-capture row (best
view per scan, scans summed). M4 ran the frontier dry: 219, union 37 of 219 (16.9 %), the
FLOOR from 51 (one view) to 24. M4 placed 80 of 82 regions in scan 1 and
76 of 84 in scan 2.

## 048.4 The pieces

`measure/e048_fine_k_cuts/measure_scraps.py` on scan 1's 600-dpi
decimation (`l00-g.npy`): ink footprint (threshold < 200, 7x7 closing,
holes filled, 3x3 opening), components ≥ 2 mm², matched to the receiver's regions by bounding-box IoU;
width and length from the minimum-area rectangle over the convex hull. 82
pieces matched one to one to scan 1's 82 regions (scan 2 surveys 84: two
pieces that touched a neighbour in scan 1 lie apart there); five non-piece
components excluded (a 1.8 x 248 mm line along the platen edge, four 0.3 mm
hairlines). Inked area about 7,100 mm² = about 60 % of the 11,744 mm² field
(`scratch/e048/analysis/scrap-measures.tsv`; its `poses` column is M2's count, the run the table was measured on).

DIN 66399 paper classes (P-1 width ≤ 12 mm or area ≤ 2000 mm², P-2 ≤ 6 or
≤ 800, P-3 ≤ 2 or ≤ 320, P-4 ≤ 6 and ≤ 160, P-5 ≤ 2 and ≤ 30, P-6 ≤ 1 and ≤
10, P-7 ≤ 1 and ≤ 5; each piece at the finest level it satisfies; the repo
has no class table of its own):

| class | pieces | widths | areas | note |
|---|---|---|---|---|
| P-5 | 1 | 1.8 mm | 23 mm² | region 79, 1.8 x 27 mm |
| P-4 | 57 | 2.6–5.8 mm | 15–143 mm² | median 4.2 x 17 mm, 65 mm² |
| P-3 | 24 | 4.8–16.3 mm | 44–211 mm² | P-3 on area only |
| P-1, P-2, P-6, P-7 | 0 | | | |

Largest: region 0, 15.5 x 48 mm, 211 mm², 21 poses. Smallest: region 81,
4.7 x 6.1 mm, 15 mm², 3 poses. As one shredder's output the set is classed
by its largest particle: P-3.

Placement by width (`compare_captures.py` on M4's report; pieces paired
across captures by area, width, length, support: 75 tight matches, 7 loose
(cost > 2): six among large pieces (96–211 mm²) the two surveys outlined
differently, and region 81, the smallest, against scan-2 region 83 at cost
2.59; scan-2 regions 34
and 50, both placed, have no twin). Width = the smaller of the two:

| width | pieces | placed in both | in one view | in neither |
|---|---|---|---|---|
| < 2 mm | 1 | 0 | 0 | 1 |
| 2–3 mm | 6 | 1 | 4 | 1 |
| 3–3.5 mm | 3 | 2 | 1 | 0 |
| 3.5–4.5 mm | 24 | 23 | 1 | 0 |
| 4.5–6 mm | 28 | 28 | 0 | 0 |
| > 6 mm | 20 | 20 | 0 | 0 |
| all | 82 | 74 | 6 (all scan 1) | 2 |

**The two never placed.** Region 79, the P-5 sliver (scan 1: 28 windows
without a word candidate, cold refused, 2 poses refused; scan 2 as region
81: 1 pose refused, 5 windows nothing), and region 78, 2.7 x 15 mm, 25 mm²
(scan 1: 3 poses refused; scan 2 as region 80: 3 windows without a
candidate, cold refused).

**The six placed in scan 1 only**: five 2.5–3.5 mm wide, 21–35 mm long; the
sixth (scan-1 region 81 against scan-2 region 83, itself a loose match at
cost 2.59) 4.67 / 3.99 mm wide, 6.1 / 11.9 mm long; in scan 1
placed cold with mismatch 0.003–0.05, then chained; in scan 2 the pose
candidates were refused (regions 77 x3, 73 x11, 42 x3) or no candidate came
and cold refused (78, 71, 83). Support, scan 2 against scan 1 (M4
`report.json`, `support_cells`): within 1 % for three (75/77 −0.49 %,
76/78 −0.08 %, 41/42 +0.72 %), +1.71 % for 81/83, −11.61 % for 69/73
(6701 → 5923) and +12.56 % for 71/71 (5939 → 6685).
Tables `scratch/e048/analysis/piece-matches-M3.tsv`, `-M4.tsv`.

**Routes** (M3 events). 123 (capture, piece) placements: 100 began on route
`correlation` — the receiver's cold tier (`place.py` `ROUTE_COLD =
"correlation"`, v1's name kept) — and never produced a word; 23 began with a
decoded word, every such piece ≥ 5.7 mm wide (one tile = 5.42 mm at c2);
later poses on a piece are route `chain`. Of 34 WordOutcome events, 13
decoded on 90–99 of the 100 sites (erasure fill), 2–11 bit errors
corrected. The narrowest pieces placed cold-first: 2.58 x 21.3 mm, 2.58 x
20.8 mm, 2.64 x 7.6 mm — placed without a word, i.e. without a decoded
address of their own.

## 048.5 The reading

**Survivability, on this sheet.** PILOTS-DESIGN §14's v1 c3 ladder:
≥ ~15 mm self-addresses, ~5–15 mm places by correlation, < ~3 mm nothing;
"P-4 cross-cut strips, 4 mm < one 7.62 mm tile" can never self-address.
Here, at c2 p300: words at ≥ 5.7 mm (one 5.42 mm tile), correlation
placement down to 2.5 mm, nothing at 1.8 mm — against v1 c3, 2.6× tighter
for a word (15 → 5.7 mm) and 1.9× for a pose (~5 → 2.6 mm); §14 already
credits c3 → c2 alone with ~1.5×, so what p300 and holo3's cold tier add
is not separable on one sheet. P-4
geometry places and closes here: 56 of 57 P-4 pieces placed (the
exception region 78, 2.7 mm wide), all 48 pieces ≥ 4.5 mm wide in both
views; P-5 does not (the one P-5 piece, 1.8 mm, never). Nothing narrower
than 2.5 mm placed (2.52 / 2.58 mm by the two measurements of the same
piece); between 2 and 3.5 mm placement was partial (3 of 9 in
both views, 5 in one, 1 in neither).

**Tile yield.** 264 tiles had support (400 − 136): certified 173 = 66 %
(one view, M2), 185 = 70 % (two views at the close, M3), 219 = 83 % (two
views, complete, M4). The format needs 184 = 46 % of the page; the whole
sheet at 83 % would have given about 330 tiles.

**The second view, not more paper, closed the page.** M3 had the same 82
pieces as M2: the 12 more certificates came with 25 union certificates and
a FLOOR down from 51 to 43; `--complete` took the FLOOR to 24.

**Against the prior record.** e018 recovered a c3-r0550 scissors-confetti
volume byte-exact; e035's sheet J (`c2-cmy8-r0547@53x37`, p120, paper
cutter, 1,048,576 B at q 0.686) byte-exact twice with a fifth of the
tile-streams never attempted. P-AXIS-DESIGN §3 rated p300's confetti value
at r0547 "probably NEGATIVE": the attempt floor relieved by about 2.2 pp
against +9.4 % tiles to close. This sheet does not test that prediction —
there is no p120 twin cut beside it — it is the first measurement of a p300
row in pieces.

## 048.6 What this does not show

Hand cuts (clean edges, flat, face up, long for their width), not a
shredder; one sheet, one K row, a third of it absent; one scanner
(inferred) at one dpi; no p120 twin cut beside it; the print route from the owner's word, not a log. The
receiver's gate constants remain the p120 ones (`place.py` `BER_ENVELOPE =
0.08`, PROVISIONAL). The front page's "aspirationally shred P-1 to P-4"
stays aspirational.

Open: the p120 twin of this sheet, cut the same way (the sign of P-AXIS §3);
a shredder's P-4 output; the place gate at p300 against the six
scan-1-only refusals (opposite verdicts; same support within 1 % for three
of the six); INNER-CODE-SYNTHESIS §8 (f).

## 048.7 Files

Committed: this record; `experiments/048-fine-k-cuts-p300/`
(`generate_set.py`, `JOB-SHA256.txt`, `README.md`);
`measure/e048_fine_k_cuts/`: `PYTHONPATH=src env/bin/python -I
measure/e048_fine_k_cuts/measure_scraps.py <run_dir> <out.tsv>`, the same
for `compare_captures.py`; both need the capture folders, so they run against
`build/fine-k-cuts-2400-*/rundir.*`, not `scratch/e048/runs/` [the
worktree's `build/`, deleted 2026-11-09; see the folder's README]. Not
committed, `scratch/e048/` (no README; digests in its `JOB-SHA256.txt`):
`jobs/`, `payloads/`, `sim/`, `analysis/`, `captures/`
(the two tiffs, moved from `scratch/`; sha256 `1e5423893788a97d…`,
`c1fd98a63edd5fd6…`), `runs/M1`–`M4/` (`decode.log` and the run dir
without its capture folders, the ~750 MB l00/l01/l02 pyramids).

| file | bytes | sha256 |
|---|---|---|
| `counting-A-c2-43825.bin` | 43,825 | `217b081f375104e2b91a740311f336ca593f35b1450ab61f5bfb831db2001e4a` |
| `E048-A-page000.ps` | 1,651,731 | `e39a48a8a9e61c15ffc1ec3b33e5a7c033ac91b50a69866185914c3fe74dd2db` |
| `counting-B-c2-91500.bin` (not printed) | 91,500 | `04076562451595b3880b292dd32057507465d630c2f08317010e42b49e74a364` |
| `E048-B-page000.ps` (not printed) | 3,072,028 | `b32c7ede152808673283c7e2cb62fb99b050a7db29984683151b0eaa09cb9a35` |
| `counting-C-c2-138698.bin` (not printed) | 138,698 | `e99d4c781a5d5dd2a23d57362894fd8576e607d909d25f9f8c53654baab85cb1` |
| `E048-C-page000.ps` (not printed) | 6,605,431 | `71866b52cbdbc7d14b098d14dc504303e9f27b10668e48e302244ff08e87e43d` |

## 048.8 Sheet D: what was printed

Added 2026-10-31 (the owner, 2026-10-30: "cmy p200 will go in e048 as
well, once we have something"). `c2-cmy-r0547-p200@20x20` (canonical
`1i300-cmy-r0547-p200-v1@20x20`, seed `holo/v2/1i300-cmy-r0547-p200-v1@20x20`,
site seed `holo/v1/sites/p200`), the geometry of sheet A (A4-6mm, 600 dpi,
2 dots per cell, field 1280 x 1280 cells = 108.4 mm, borders 94.32 / 50.8
mm, 400 tiles of 5.42 mm), two label streams `hi` and `lo` per tile = 800
tile-streams, `--source-fraction 0.5`, `--printer hp-m281` — the rgb
route, three imagemasks, one per toner, at the engine's measured solid
points C (0, 176, 255), M (240, 0, 192), Y (255, 255, 0); here `--printer`
shapes the job (§048.0).

Capacity: 2,007 fountain bits per tile-stream = k_bits 2,240 − p 200 − CRC
32 − 1 metadata bit; K = 384 source symbols of 800 (k_meta 192 per stream,
pooled); 384 x 2,007 = 770,688 bits = 96,336 B − 36 B envelope = **96,300
B** (K/N 0.48, the generate log). The close needs 384 tile-streams = 48 %
of the page's.

Payload: the counting rule with k = 6, sha256
`2fa329b24e1c71be137d4f373e2c1b486ea1d08c4e3001393e2bd68f318409a7`. Job
`page000.ps` 3,072,338 B, sha256
`f34f9a3f78890e50fe660296850a05a377c81a1a3f9551d4b5b377b027b6510c`;
`page000_gt.npy` (3 x 2560 x 320 packed, planes C, M, Y) with the
manifest's `gt_sha256` `72fba5ab…` over the packed array. Generated
2026-10-30 16:37 by a direct `confetti.py generate --format
c2-cmy-r0547-p200@20x20 --printer hp-m281 --source-fraction 0.5` (the
command line in the worktree's `build/shred-2026-10-30/JOB-SHA256.txt`, a
copy at `scratch/e048/jobs/shred-2026-10-30-JOB-SHA256.txt`; the log
`CMY-p200.generate.log`, today `scratch/e048/jobs/E048-D.generate.log`) at `b3077a34` with the sheet-A record uncommitted
(16abbd09 and df9e3f60 followed at 17:10 and 17:16; neither touches
`src/`; 16abbd09 added `generate_set.py` with rows A–C). Row D of
`generate_set.py`, added 2026-10-31, regenerates payload, job and GT
byte-identically (`--verify`; the log `scratch/e048/jobs/verify-2026-10-31.log`). **No simulated round trip preceded this print**
(`scratch/e048/sim/` holds K, CMY, CMY8 only): the owner's call,
as for e046 ("a sim only when asked", §048.0).

The print: the owner, between 16:37 and 17:20, HP M281 (home) by `lpr -o
raw` ("both lpr -o raw"). The uncut sheet was scanned at 600 dpi RGB
(`fine-cmy-cuts-600-whole.tiff`, 5104 x 7016, written 17:20) and decoded at
once: **VERIFIED, 796 of 800 tile-streams** (D0, §048.9) — the p200 cmy row
from the M281 reads nearly whole from a 600-dpi scan. Then cut by hand
(tool not recorded) into nine strips of the field's width (tile rows about
12.7–19, so strip tiles in rows 12–19) and about 124 chips (rows 9–12 across the field, columns 0–4 of
rows 0–8, and the column-0 ends of the strip rows); most of the block rows 0–8 x
columns 5–19 — about 130 of its 135 tiles, a third of the page — never
reached the glass (the receiver: 127 tiles never addressed; support 1.09 M
of the uncut 1.65 M cells, 66 %).

Four scans of the pieces, scanner not recorded (inferred: the flatbed of
sheet A's scans, identical 2400-dpi geometry), RGB, uncompressed TIFF;
capture ids are the files' sha256 prefixes (digests in §048.15):

| scan | capture | dpi | pixels | bytes | written | layout |
|---|---|---|---|---|---|---|
| `fine-cmy-cuts-4800-1.tiff` | `f12f875fb4d5` | 4800 | 40832 x 56128 | 6,875,455,728 | 19:34 | the nine strips and nine end-chips abutting in page order as one block; chips scattered |
| `fine-cmy-cuts-1200-1.tiff` | `20176d244dd4` | 1200 | 10208 x 14032 | 429,716,208 | 19:38 | the same arrangement, not the same layout: against the 4800 scan the chips had moved a median 3 mm (25 by 5–12 mm, none by more in the saved nearest-neighbour pairing, a lower bound), the block 10 mm (r5, §048.10) |
| `fine-cmy-cuts-2400-1.tiff` | `b70d3227f58f` | 2400 | 20416 x 28064 | 1,718,864,112 | 20:08 | rearranged: strips apart, two of them touching at one end (one region) |
| `fine-cmy-cuts-2400-2.tiff` | `7a51fe89eeee` | 2400 | 20416 x 28064 | 1,718,864,112 | 20:38 | rearranged again: all nine strips apart, five tilted (region boxes 98–104 x 30–46 mm, one strip's support each) |

## 048.9 Sheet D: runs

This machine, tree `df9e3f60` (`release-1-2-gdf9e3f60`, each run dir's
`tree`), `HOLO3_COLOR_ROW_ADOPT=last`. Every run `confetti3.py decode
<scans> --dpi <d>… --format c2-cmy-r0547-p200@20x20 --max-pages 1 --complete
--workers 8 --diag 8023 --run-dir build/<dir>/rundir --out
build/<dir>/payload.bin` (the `argv` file of each run dir), scans as
`../../../scratch/fine-cmy-cuts-*.tiff` (moved on 2026-10-31 to
`scratch/e048/captures/`, so the `argv` lines name the old path). Each run
on the owner's order naming its scans (the quotes: REASONING-LOG, session
2026-10-30). Start = the run dir's birth time, end = the log's `exit`
line. Logs and run dirs: `scratch/e048/runs/D0`–`D6/` and
`not-a-result-both/` (each `decode.log`, `payload.bin` where verified, the
run dir without its capture folders); with the capture folders, the
worktree's `build/fine-cmy-cuts-*/`.

| run | `<dir>` | scans | start → end | exit | result |
|---|---|---|---|---|---|
| D0 | `fine-cmy-cuts-600-whole` | uncut, 600 | 17:21:25 → 17:25:02 | 0 | VERIFIED 96,300 B at 796 (`rundir.38437`) |
| D1 | `fine-cmy-cuts-1200-1` | 1200 | 19:40:08 → 19:43:24 | 2 | NOT RECOVERED, 245, needs 139 (`rundir.40293`) |
| — | `fine-cmy-cuts-both` | uncut 600 + 1200 | 19:45:39 → 19:46:31 (log mtime; no exit line) | signal 15 | started on a misreading of "run a receiver with both scans"; the owner: "nope. run the 1200 and the 4800. using the whole sheet is meaningless"; drained at VERIFIED 612 (support 2,739,465 = both scans' sum). **Not a cuts result** (`rundir.40458`) |
| D2 | `fine-cmy-cuts-1200-4800` | 1200 + 4800 | 19:46:35 → 19:57:50 | 2 | NOT RECOVERED, 347, needs 37 (`rundir.40522`) |
| D3 | `fine-cmy-cuts-2400-1` | 2400-1 | 20:08:56 → 20:12:48 | 2 | NOT RECOVERED, 352, needs 32 (`rundir.41048`) |
| D4 | `fine-cmy-cuts-all3` | 1200 + 2400-1 + 4800 | 20:13:40 → 20:23:57 | 0 | **VERIFIED 96,300 B at 423** (`rundir.41151`) |
| D5 | `fine-cmy-cuts-2400-2` | 2400-2 | 20:39:01 → 20:42:35 | 2 | NOT RECOVERED, 368, needs 16 (`rundir.42072`) |
| D6 | `fine-cmy-cuts-all4` | all four | 20:43:57 → 20:57:45 | 0 | **VERIFIED at 451** (`rundir.42536`) |

D0, D4 and D6 `payload.bin` are cmp-identical to the counting payload.
With `--complete` on every run the close point itself was never logged: in
D4 the 384th certificate came at event 52,523 (scan certificates to then:
2400 183, 1200 38, 4800 29; union 19), CloseCheck "deferred" 236 times and
"verified" once, at the end.

| run | regions | support cells | calibrated | UNKNOWN / ADDRESSED / FLOOR / ATTEMPTED / CERTIFIED [hi · lo] | certificates by row | jobs, cpu-s | place jobs, poses, words |
|---|---|---|---|---|---|---|---|
| D0 | 1 | 1,647,333 | 1/1 | 0 / 0 / 0 / 4 / 796 [398 · 398] | scan 610, swim 69, cond 49, local 41, planek 27 | 1,871, 1,104.2 | 101, 73, 8 |
| D1 | 114 | 1,092,132 | 2/2 | 252 / 24 / 188 / 91 / 245 [124 · 121] | scan 96, local 88, planek 28, swim 25, cond 8 | 6,066, 1,314.4 | 2,850, 203, 1 |
| D2 | 227 (114 + 113) | 2,181,683 | 8/8 | 240 / 20 / 122 / 71 / 347 [174 · 173] | scan 164, local 91, union 30, planek 23, swim 21, cond 18 | 15,816, 4,406.3 | 6,775, 667, 5 |
| D3 | 132 | 1,094,670 | 3/3 | 246 / 36 / 138 / 28 / 352 [176 · 176] | scan 181, local 78, swim 49, cond 29, planek 15 | 10,253, 1,303.7 | 4,864, 451, 0 |
| D4 | 359 | 3,276,353 | 12/12 | 218 / 28 / 106 / 25 / 423 [212 · 211] | scan 255, local 80, union 33, swim 23, planek 17, cond 15 | 19,012, 3,665.7 | 11,489, 1,092, 5 |
| D5 | 134 | 1,095,590 | 3/3 | 250 / 34 / 134 / 14 / 368 [185 · 183] | scan 291, local 33, swim 21, cond 21, retry 2 | 7,321, 1,024.5 | 4,617, 489, 0 |
| D6 | 493 | 4,371,943 | 15/15 | 216 / 28 / 94 / 11 / 451 [226 · 225] | scan 263, local 83, union 63, swim 17, cond 14, planek 9, retry 2 | 24,499, 4,598.9 | 15,869, 1,523, 5 |

The tile-state counts are tile-streams (of 800), unlike sheet A's tiles
(of 400). The scan pass certifies a stream once, for whichever capture's
job reaches it first, so its per-capture credit is order-dependent: in D4
184 / 38 / 33 to the 2400 / 1200 / 4800 captures (the 4800's jobs certified
first, from event 17,023, the 1200's at 48,262–48,961, the 2400's at
49,129–54,866, with 141 streams already certified by event 48,262); in D6
31 / 55 / 127 / 50 to 1200 / 2400-1 / 2400-2 / 4800.

## 048.10 Sheet D: the pieces and what reached the glass

**Methods and provenance.**
`measure/e048_fine_k_cuts/measure_cmy_pieces.py` on D4's run dir
(`PYTHONPATH=src env/bin/python -I … <run_dir> <out_dir>`): ink = the
darkest of R, G, B below 200 on each capture's 600-dpi l00 planes, 7 x 7
closing, holes filled, 3 x 3 opening, components ≥ 2 mm², each joined to
the receiver's region of best bounding-box IoU (> 0.2; boxes scaled from
capture pixels to 600 dpi), width x length from the minimum-area rectangle
over the convex hull, DIN 66399 classes as §048.4; routes, first route,
address coverage (the AddressCoverage event after each PoseCommitted) and
the first certificate per tile-stream from `events.jsonl`; twins across
captures by shape (Hungarian assignment on area, width, length, support;
tight = cost ≤ 2). Tables `scratch/e048/analysis/D4/`
(`summary.txt`, `pieces-cap{0,1,2}-*.tsv`, `skipped-cap*.tsv`,
`piece-matches.tsv`; written as `build/fine-cmy-cuts-analysis/all3/`); the
tree copy re-run on 2026-10-31 reproduces all eight byte for byte
(`analysis/D4-rerun/`, with the `cmp` listing and its log); `analysis/D6/`
is the same over D6. Readers of the record computed what the measurer
does not, with code written in
the session's scratchpad and kept since 2026-10-31 as run, paths and all,
in `measure/e048_fine_k_cuts/readers/` (its README: what each script
computed, what ran inline and is lost, the weaknesses found); their
outputs are under `scratch/e048/analysis/D4-readers/`: (r1) piece identity
by page position — each chip's masked 600-dpi crop located in the uncut
scan (D0's l00 planes) by FFT cross-correlation over three channels, the
chip rotated by its min-rect angle ± 1.5° and by quarter turns; 124 of 124
chips located in the 2400-1 scan (correlation z 26.9–79.4, median 46.8;
noise peaks about 6), one chip each in the 1200 and 4800 scans located
only at noise level (z 5.9, 6.1; how the two were counted is not
recorded), the other scans' chips matched to the nearest 2400-1 chip
within 15 cells;
(r2) per-tile coverage classes (strip / chip-only / mixed) and certificate
attribution from the events; (r3) Mann-Whitney AUC and logistic fits of
placement on size; (r4) head-to-head certification per tile between
captures; (r5) the 1200-to-4800 offset (a vote on pairwise centroid
differences, an affine fit; the per-chip displacements by nearest
neighbour among look-alike chips, so lower bounds). Statements below that
rest on (r1)–(r5) are marked (r). The event tallies not marked — the close
point and per-capture scan credit (§048.9), sites per pose, the settle
states, the word and chain mismatch medians, row 14 per run — are the
readers' `d4.py`–`d4e.py` and `runs.py` over `events.jsonl`, in the same
folder; the rest are the measurer's or the receiver's own. An
Opus audit of 2026-10-31: (r2) and (r3) recompute exactly from the
measurer's tables and the events; (r4)'s tile set and failure definition
were not recorded, and a recount under one reasonable definition keeps
every direction but not the ratios (chip tiles 20 : 1, 2 : 0, 1 : 2; strip
tiles 43 : 0 and 39 : 0; single-view strip rates 0.56 of 308 for the 1200
at 81.6 sites per strip tile and 0.83 of 324 for the 2400-1 at 76.6, 0.84
of 320 without the two false-pose tiles); (r1)'s page frame is a hand-set
origin, (2196, 1186) / 2, without the 0.007 skew and the 0.2 % y scale of
D0's committed poses (4–5 cells each across the field), its angle search
(`locate2`, `locate3`) stops at the first z above 25, and the
1.6-tile tolerance of the correctness check cannot catch a one-tile
misplacement. A redo takes its frame from each PoseCommitted's
`native_affine` and D0's, with the 186 placed chip instances as the check
(TODO).

- **Nine strips** 105–116 mm long (2400-1's eight regions; 2400-2's
  min-area rectangles run to 145 mm on the tilted ones), 3.1–5.3 mm wide
  (area / length in 2400-1, 3.0–5.2 in 2400-2; the min-area rectangle
  gives 4.5–10.5 mm and overstates tapered or tilted strips — region 0 of
  2400-1 has fill 0.67), 331–556 mm² each in 2400-2 where all nine lie
  apart, 4,286 mm² in all in 2400-1 (4,317 in 2400-2), DIN P-2 by area.
  In 2400-1 they lie as eight regions: region 0 (10.46 x 109 mm, 764 mm²) is two
  strips about 3.1 and 4.2 mm wide, side by side and touching over their
  last 8 mm (row-run count on the l00 crop: 91 of 99 sampled rows show two
  runs; 2400-2 surveys them apart as regions 6 and 8, supports 59,057 +
  44,464 = 103,521 against the fused 103,661). In the 1200 and 4800 scans
  all nine plus nine end-chips lie abutting with hairline seams and the
  survey made ONE region of them (1200: 40.6 x 110 mm, 4,353 mm², 607,457
  support cells; 4800: 40.5 x 112 mm, 4,345 mm², 605,715 cells) — hence
  114 and 113 regions against 132 and 134.
- **124 chips** (the 2400-1 layout; in 2400-2 the measurer finds 122 P-4
  chips plus one 12.5 x 12.9 mm ink component that the receiver surveyed as
  two regions, 18 and 61, both placed, and a 0.66 x 22 mm sliver, region
  133, 8.2 mm² of ink on 79 support cells, unplaced), all P-4: 3.04–5.51 mm wide (median 4.19), 3.61–14.49 mm long
  (median 7.03), 10.9–59.6 mm² (median 28.4), 3,721 mm² in all. A c2 tile
  is 5.42 mm = 29.4 mm²: a chip is about one tile's area and never shows a
  whole tile — at most 76 / 77 / 78 of a tile's 100 pilot sites in one
  pose (1200 / 2400-1 / 4800). The two "P-3" regions in each of the 1200
  and 4800 scans (1200: 10.1 x 15.8 and 8.4 x 13.8 mm, fill 0.54–0.64;
  4800: 6.5 x 10.3 and 6.3 x 9.3 mm, fill 0.60–0.70) are touching chips or
  irregular outlines, not single pieces.
- **Origin on the page** (r): 54 chips (2,202 mm², median 41.5 mm²) from
  the full-width band at tile rows 9–12; 61 (1,349 mm², median 20.8 mm²)
  from the five-tile column, columns 0–4 of rows 0–8; 9 (170 mm², median
  18.9 mm²) the column-0 ends cut off the strip rows; the strips cover
  rows about 12.7–19. Absent: most of the block rows 0–8 x columns 5–19 (135
  tiles) — 128 with under 2 % paper, and (4,10), (5,10) addressed only by
  the one false pose (§048.11): about 130 of 400 (32.5 %); the rest of the
  block, in row 8's columns 11–18, was reached by chips. D4 never addressed
  125 of the 135, plus (2,0) and (7,4) outside it: 127. The
  set classed by its largest particle is P-2.
- **On the glass**: ink 8,000–8,200 mm² per scan (68–70 % of the 11,750
  mm² field; the platen-edge line and hairlines included, 70–180 mm², so
  7,900–8,000 of paper);
  receiver support 1,092,132 / 1,094,670 / 1,089,551 / 1,095,590 cells
  (1200 / 2400-1 / 4800 / 2400-2) against the uncut 1,647,333 (66 %); 273
  tiles addressed by some pose in D4, 127 never; 212 certified.
- **Under the survey floor** (D4's three scans): 5–6 printed pieces per
  scan made no region, each with 2–6.7 mm² of ink — a mostly blank margin
  chip carrying a band of data about 1 mm wide (4.6 x 6.5 mm, 6.6–6.7 mm²,
  in every scan), one to three chips 3.4–4.3 x 4.6–7.0 mm at 4.4–6.1 mm²,
  and 0.9–2 mm slivers; in 2400-2 the largest skipped printed piece is 5.1 x
  5.3 mm, 6.8 mm². Receiver support is 0.92–1.02 x ink area on every
  surveyed region of the three scans (none was partly surveyed or merged;
  2400-2 up to 1.03, and 0.07 on its surveyed sliver), and the smallest
  surveyed chip has 10.8–10.9 mm² of ink (10.6–10.7 mm² of support):
  nothing printed above the floor was lost, and the floor's position
  (`survey.py` MIN_AREA_MM2 = 9.0 over lattice-active 340-µm cells after a
  log-Otsu threshold and a 5-of-9 density rule — ink area is a different
  quantity) is untested between 6.8 and 10.8 mm² of ink. The other skipped
  components are not paper: the platen edge (0.30 x 214 mm at 1200, 1.69 x
  297 mm at 2400-1 and 4800, 0.25 x 118 mm at 2400-2), 3–7 hairlines
  0.13–0.53 x 13–61 mm per scan and one 1.27 x 42.6 mm sliver — edge
  shadows of unprinted margin strips lying on the glass (a crop of the
  2400-1 scan), not cut fibres.

## 048.11 Sheet D: placement

- Strips: always placed — 8 of 8 regions in 2400-1, 9 of 9 in 2400-2, the
  block in 1200 and 4800 (53 and 176 poses).
- Chips per view: 55 of 111 (1200), 64 of 124 (2400-1), 67 of 110 (4800) =
  50 / 52 / 61 % in D4; 60 of 124 chip regions (48 %) in 2400-2 (D5). By page identity
  over D4's three scans (r): of 124 chips, 43 placed in no view, 16 in
  one, 28 in two, 37 in all three. (The measurer's shape-twin tally,
  38 / 20 / 29 / 37, is wrong for about one twin in ten and counts loose
  twins; its strip rows mean nothing across these layouts.)
- **The size axis is area, not width** (r): Mann-Whitney AUC of placement
  pooled over the three views — width 0.646, length 0.711, area 0.742,
  support 0.744; a logistic fit on width and area together gives width z
  2.1, area z 5.6 (pooled over 345 rows of 124 chips seen up to three
  times; deflated to one row per chip, width z about 1.2 and area z about
  3.3: area stays clear of zero, width does not). Per-view placement rate of the 104 chips surveyed in all
  three views, by area: < 15 mm² 0 of 11 in any view; 15–20 0.31; 20–25
  0.44; 25–30 0.69; 30–40 0.84; 40–50 0.56; 50–80 0.79. By width: 3–3.5 mm
  0.15; 3.5–5 0.53–0.59; 5–6 0.96 (n 8). Within width 3.5–4.5 mm
  (measurer, per-view placements): < 20 mm² 13 of 57, 20–35 44 of 72,
  35–70 51 of 73. Smallest chip ever placed 15.3 mm² (3.40 x 4.81 mm);
  largest never placed 47.2 mm² (4.87 x 10.15 mm). Field-edge chips place
  like interior ones (0.67 vs 0.73 at 30–60 mm²).
- **View dependence** (r): views agree more than chance — at 20–35 mm² the
  chips placed in 0 / 1 / 2 / 3 views number 5 / 6 / 16 / 13 against 1.8 /
  9.9 / 17.7 / 10.6 if views were independent at the band's rate; at 35–70,
  5 / 5 / 12 / 18 against 1.2 / 7.9 / 17.7 / 13.2 — a piece-intrinsic
  factor beyond area; yet 44 of the 81 placed chips (16 + 28) were placed
  in only one or two of three views. A "view" is pose + dpi + scan pass:
  the 1200 and 4800 scans are not one layout (chips moved a median 3 mm,
  25 by 5–12 mm, none by more in the saved pairing; the block 10 mm; the scanner frame identical,
  offset 0.2 / 0.5 mm, affine the identity). On chip tiles the 1200 view
  is the weakest: head to head on tiles both captures' scan jobs reached,
  2400-1 certified 20 the 1200 had failed against 2 the other way; 4800
  against 1200 12 : 6; 2400-1 against 4800 1 : 2 (the ratios depend on
  the tile set, the failure definition and job order, none recorded; the
  directions survive a recount, §048.10).
- **Where unplaced chips end**: 57 of the 60 unplaced regions of 2400-1
  settle with exactly {no_word_candidate_centre, no_word_candidate_rest,
  cold_refused_cold_live, nothing_to_try}, 3 add pose_refused — the cold
  gate, after the word stage found nothing (P-4 windows report
  no_word_candidate 417 / 632 / 624 times in the three scans).
- **No separated piece ever decoded an address word.** 5 word poses in
  D4's 1,092 (chain 849, correlation 238), all on the abutting block (1 at
  1200, mismatch 0.138; 4 at 4800), WordOutcome errors 2, 9, 3, 3, 6 on 100
  sites, tiles (14,1), (18,11), (17,11), (17,8), (18,8); 197 of the 199
  (view, piece) placements began on route `correlation`, the cold tier.
  Mechanism: a word needs ≥ 90 of a tile's 100 pilot sites visible in one
  64 x 64 slot (`words.py` STAGE_A_MIN_VISIBLE_SITES = 90); one chip pose
  reached at most 76–78 (a touching-chip "P-3" outline 77), a separated
  strip 89 (2400-1 region 3; 90 on one tile over the union of its poses),
  the fused pair 62 (81 over its poses), the block 100 (51 and 58 of its
  tiles at 100 sites in one pose at 1200 and 4800; 70 and 74 over all
  poses). The boundary is whole-tile visibility, not a width: the 7 mm (by
  area) fused pair got no word either. Cold-pose mismatch median 0.022, max 0.170; chain median
  0.028, max 0.200; word median 0.138.
- **Correctness** (r): all 184 checkable chip placements (55 / 64 / 65)
  agree with the template location within 1.6 tiles. One false pose:
  2400-1 strip region 6, a correlation pose with mismatch 0.106 (5 x the
  cold median), addressed tiles (4,10) and (5,10) inside the absent block;
  no certificate followed.

## 048.12 Sheet D: what carried the close

- Strip tiles: 162 addressed by strip poses — all 160 of rows 12–19, plus
  (4,10) and (5,10) from the false pose — 147 certified on both streams =
  294 of 320; the strips alone cap at 320 tile-streams < 384. **The chips
  carried the close** (r): 111 tiles were reached by chips only (strip-only
  141, the two false-pose tiles among them; mixed 21); 65 certified, 64 on both streams and 1 on one = 129 of
  D4's 423 tile-streams (30 %). First sources: scan pass 86 (2400-1 46,
  1200 34, 4800 6), union 23, swim 10, cond 6, local 4. The scan-pass ones
  were stitched within one view from the chips of that capture lying on
  the tile (`tiles.py` merges every window of one capture that covers the
  tile): 1 chip 13, 2 chips 36, 3 chips 24, 4 chips 12, 6 chips 1; the 23
  union ones sum ≥ 2 captures. 60 of the 65 were addressed in all three
  captures. A tile certifies once the placed chips (union over views)
  cover most of it: coverage ≥ 90 % 36 of 38 tiles, 75–90 % 19 of 22,
  50–75 % 8 of 21, 25–50 % 0 of 18, under 25 % 1 of 11 (110 of the 111 chip-only tiles; the recount from
  the saved footprint, 20 of 22 and 1 of 12, puts the 111th under 25 %);
  14 tiles certified with no single chip covering half. Certified chip-only tiles were touched
  by a median 6 distinct (view, chip) pairs (1–15; median 21 poses) with a
  best single-pose coverage of 56 sites, the 46 uncertified by 26.5. The
  largest chip on a certified chip-only tile was under 20 mm² for 1 of 65,
  under 30 for 10, under 40 for 27: chips under 20 mm² almost never carried
  a tile. 11 of the 65 involve the touching-chip "P-3" outlines up to 10 x
  16 mm; P-4 chips alone give 98 tiles, 54 certified, 107 streams (25 %).
- Row 14 lies along a cut between two strips (2400-1's regions 0 and 7 see
  at most 62 and 20 of a row-14 tile's sites in one pose): 22 of its 40
  tile-streams certified in D4 (D1 10, D2 14, D3 14); the 2400-2 view
  filled it (D5 38, D6 40).
- **One 2400 view (352) against the 1200 + 4800 pair (347)** (r): the
  2400's gain is on the strip tiles — 0.86 of their tile-streams certified
  (242 of 282) against 0.56 for the 1200 alone (165 of 296) at identical
  pilot coverage (83.6 vs 83.7 sites per strip tile; 4800 89.9), the pair
  0.74–0.76; on chip tiles the pair beats the 2400 (0.55 vs 0.43). Head to
  head in D4, 2400-1 certified 34 strip tiles where the 1200 had failed and
  34 where the 4800 had failed, none the other way; in D2 the 4800 and the
  1200 were even on the block (21 : 18). The 4800 does not share the 2400's
  strip edge, so the effect is not monotone in dpi — it fits the strips
  lying apart, or that scan session, and the two are confounded here.
  (The denominators were not recorded; a recount gives 0.83 of 324 for
  the 2400-1 at 76.6 sites per strip tile against 0.56 of 308 for the 1200
  at 81.6: the coverage was not identical, and the 2400 certified more on
  fewer sites.)
  "Needed three views" is not shown: no pair with a 2400 scan was run,
  2400-1 alone was 32 short, 2400-2 alone 16.
- **Totals**: 212 of 400 tiles certified (211 on both streams), 273
  addressed, 127 never; of the ~528 tile-streams on the glass (66 % of 800)
  D4 certified 423 = 80 % (77.5 % of the 546 on addressed tiles), D6 451 =
  85 % (union 63); the uncut sheet 796 of 800. Rows 0–11 gave 129
  certificates, rows 12–19 294 of 320. The format needs 48 %.

## 048.13 Sheet D: the reading

**Survivability, on this sheet.** The ladder at c2 p200 cmy, in hand-cut
pieces: no word on any separated piece. A word needs 90 of a tile's 100
pilot sites in one slot; a one-tile chip (median 4.2 x 7.0 mm, 28 mm²,
against the tile's 5.42 mm and 29.4 mm²) shows at most 78, a separated
3–5 mm strip 89, and only the block of abutting strips reached 100: 5 word
poses in 1,092, all on the block, 197 of 199 placements cold. The word rung
is whole-tile visibility: a chip of one tile's area or less cannot hold a
whole 5.42 mm tile, the separated strips (3.1–5.3 mm) are narrower than
one, and only the abutting block showed all 100 sites; A's 5.7 mm word
floor was a width floor, its word pieces at least one tile wide. Below the
word rung the axis is area, not width: no chip under 15 mm² placed in any
view, 0.31 at 15–20 mm², 0.44 at 20–25, 0.69 at 25–30, 0.84 at 30–40. The
chips (median 28 mm², about one tile's area) placed 50 / 52 / 61 % per
view in D4 and 48 % in 2400-2; by chip, 37 of 124 placed in all three D4
views, 44 in one or two, 43 in none, and the same chip is accepted in one
view and refused in another: pose and view decide a chip's placement
beside its size, and the views agree more than chance, a piece-intrinsic
factor beyond area (§048.11). Strips 3.1–5.3 mm wide always placed, as A's
pieces did from 4.5 mm up (A placed cold down to 2.5 mm, in some views
only below 3.5 mm). By DIN class: P-2 strips always place; P-4 pieces
place by area, 0.44–0.69 per view at 20–30 mm² (one tile 29.4 mm²), never
under half a tile (15 mm²); nothing finer than P-4 was cut.

**Tile yield.** 273 of 400 tiles addressed, 127 never (125 of them in the
absent block of 135). Certified 212 (211 on both streams); of the ~528
tile-streams on the glass, 423 = 80 % from three views, 451 = 85 % from
four (63 union). The format needs 384 = 48 % of the page; had the absent
third yielded like the rest, 85 % of 800 is about 680 tile-streams (an
extrapolation, as §048.5's); the uncut sheet read 796 of 800.

**Views, not paper, closed the page.** The same pieces lay in every scan:
no view run alone closed (1200 245, 2400-1 352, 2400-2 368 of 384; the
4800 never ran alone), the 1200 + 4800 pair 347, three views 423, four
451. The strips alone cap at 320 tile-streams (the 160 tiles of rows
12–19), under the 384; the chips reached 132 tiles, 111 of them without
any strip; neither half closes without the other. The chip-only tiles gave
129 of the 423 certificates: 86 from the scan pass within one view (13
from a single chip, 73 stitched from two to six chips lying on the tile),
23 from the union of views, 20 from the swim, cond and local tiers. The
stitch is mostly the receiver's: a tile certifies once the placed chips
cover most of it (36 of 38 at ≥ 90 % coverage, 0 of 18 at 25–50 %).

**Against the prior record.** e018 (c3 r0550, scissors confetti) and e035
sheet J (c2 cmy8 p120, paper cutter) closed byte-exact from cut pieces; A
from 82 strips (median 79 mm²; its 57 P-4 pieces 65 mm²). D is the first
row of the cmy family (HOLO-DESIGN §13.38; e035's sheet was cmy8) in
pieces, the first p200 row on paper, and the first sheet whose pieces were
about one tile's area. P-AXIS-DESIGN §3's confetti valuation of raising p
at r0547 ("probably NEGATIVE") is as untested by D as by A: no p120 twin
was cut beside either. Sheet B, the unprinted p300 cmy sibling (§048.0),
would separate p200 from p300, not test that sign.

**Against A.**

| | A: `c2-k-r0547-p300`, 82 strips, two 2400-dpi grey views | D: `c2-cmy-r0547-p200`, 9 strips + 124 chips, three RGB views (1200 / 2400 / 4800) |
|---|---|---|
| P-4 pieces | 57; median 4.2 x 17 mm, 65 mm² (all 82: 4.7 x 18.3 mm, 79 mm²) | 124; median 4.2 x 7.0 mm, 28 mm² |
| placed per view | 80 of 82, 76 of 84 | chips 50 / 52 / 61 % (strips always) |
| placed in every view | 74 of 82 | 37 of 124 chips |
| cold floor | width 2.5 mm (the narrow pieces 7.6–33.5 mm long, 18–81 mm²) | area 15 mm² (no chip under 3.0 mm wide: the width floor untested) |
| words | 23 of 123 placements word-first, pieces ≥ 5.7 mm | none on a separated piece; 197 of 199 cold-first |
| absent | 136 of 400 tiles without support | 127 of 400 never addressed (34 % by support) |
| yield of present material | 219 of 264 = 83 % (two views, complete) | 423 of ~528 = 80 % (three views), 451 = 85 % (four) |
| `tiles.union` share | 25 of 185 (M3), 37 of 219 (M4) | 33 of 423 (D4), 63 of 451 (D6) |

The owner's question (2026-10-30), "did we see any loss in fidelity due to
p300->p200, even though these slices now are smaller?": in the yield of
present material, none visible; in per-view placement, the one-tile cmy
chips place about half the time where A's longer strips placed at 98 % and 90 % per view,
and the gap persists at matched area — at 25–50 mm² A's scan 1 placed 9 of
9, D's 2400-1 44 of 63 — but A has only four pieces of chip area (15 mm²
placed in one view; 2.64 x 7.6 mm, about 18 mm², placed in both; 23 and 25
mm² slivers 1.8 and 2.7 mm wide, never), too few to separate p200 from
area, and ink family, scan mode, piece shape and the number of views
differ as well. Sheet B, the unprinted p300 cmy twin (§048.0), cut like D,
would separate them.

## 048.14 What sheet D does not show

Hand cuts, one sheet, one cmy row; no simulated round trip before the
print; scanner inferred; the pieces rearranged between every scan, so no
two views differ by dpi alone; no 1200 + 2400 or 2400 + 2400 pair, so
"needed three views" is open; the strips-apart layout and the 2400 scan
session confounded; p200 against p300 not separable from piece area
(§048.13); the gate constants p120's (§048.6); piece identity (r1), the
coverage bins and the view tally built on it, and the head-to-head (r4) by
readers' code kept as run and not re-verified ((r2) and (r3) recompute
exactly), with the weaknesses §048.10–§048.11 list (the page frame, the
angle search, the 1.6-tile check, the pooled z, the head-to-head
definitions); the chip-area floor measured on hand-cut rectangles with
clean edges lying face up. The DIN class of the set is P-2 by its strips; the chips alone
would be P-4, and the chips alone did not close (the strips' 294 streams
were needed too). The front page's "aspirationally shred P-1 to P-4" stays
aspirational.

## 048.15 Sheet D files

Committed (2026-10-31): §048.8–§048.15 of this record; `generate_set.py`
row D and the two digests in `JOB-SHA256.txt`;
`measure/e048_fine_k_cuts/measure_cmy_pieces.py`, `readers/` (the
readers' scripts as run, with their README) and the three READMEs;
EXPERIMENT-LOG (the print and five scans), TODO, REASONING-LOG. Not
committed, `scratch/e048/` (sheet A's layout; moved there on 2026-10-31 on
the owner's order, "take care of this second part of the experiment as you
did for the first one"; digests appended to its `JOB-SHA256.txt` and
checked): `jobs/E048-D-page000.ps`, `E048-D-manifest.json`,
`E048-D-page000_gt.npy`, `E048-D.generate.log`,
`shred-2026-10-30-JOB-SHA256.txt` (the generate session's digest file with
the command lines), `verify-2026-10-31.log`;
`payloads/counting-D-c2-96300.bin`;
`captures/fine-cmy-cuts-{600-whole,1200-1,2400-1,2400-2,4800-1}.tiff` (the
five scans, moved from `scratch/`); `runs/D0`–`D6/` and
`runs/not-a-result-both/` (each `decode.log`, `payload.bin` where verified,
the run dir without its capture folders, 7–35 MB each); `analysis/D4/`
(the measurer's tables over D4, `draft-findings.md`, `findings.md`),
`analysis/D4-rerun/` (the tree copy's byte-identical re-run, the `cmp`
listing and its log), `analysis/D6/` (the tables over D6 and the
measurer's log), `analysis/D4-readers/` (the readers' outputs: locate logs
and pickles, footprints, `pos02.json`, `off.npy`, `d4tiles.json`). No
`sim/` entry: no simulated round trip was run for D.
Staying in the worktree's `build/`: the eight `fine-cmy-cuts-*/` run dirs
with their capture folders (109 MB to 13 GB each, about 39 GB in all),
which the measurer needs, and the generate session `shred-2026-10-30/`
(`CMY-p200/`, `payloads/counting-CMY-p200-c2-96300.bin`,
`CMY-p200.generate.log`). [2026-11-09: deleted with the worktree when the
branch was merged to main; the folder's README says what remains and how
to re-measure.]

| file | bytes | sha256 |
|---|---|---|
| `counting-D-c2-96300.bin` (= `payloads/counting-CMY-p200-c2-96300.bin`) | 96,300 | `2fa329b24e1c71be137d4f373e2c1b486ea1d08c4e3001393e2bd68f318409a7` |
| `E048-D-page000.ps` (= `CMY-p200/page000.ps`) | 3,072,338 | `f34f9a3f78890e50fe660296850a05a377c81a1a3f9551d4b5b377b027b6510c` |
| `E048-D-page000_gt.npy` (= `CMY-p200/page000_gt.npy`) | 2,457,728 | `33780b5f33b90b1c559337355f928979e71ade45694927068bf4aa32b9dcc9d0` (the file; the manifest's `gt_sha256` `72fba5ab6c0cc2d0…` is over the packed array) |
| `fine-cmy-cuts-600-whole.tiff` | 107,429,232 | `ec43bc939aac53ad19a8a978558c020d16ef112c23ec0924af6a125922d0faf6` |
| `fine-cmy-cuts-1200-1.tiff` | 429,716,208 | `20176d244dd4bbbe1c5340d427f20049386bcb4fd93470e33f4ed15ae6a88253` |
| `fine-cmy-cuts-2400-1.tiff` | 1,718,864,112 | `b70d3227f58ff7983300833732632e793cefbccb9f8c92b34f4496598920d56f` |
| `fine-cmy-cuts-2400-2.tiff` | 1,718,864,112 | `7a51fe89eeeee7f254adcdf2d77400a81df07eb76cfe3fc2c7f5758c3ea28a3b` |
| `fine-cmy-cuts-4800-1.tiff` | 6,875,455,728 | `f12f875fb4d5b41e7cc21a6babdc570b0fd7e09898a589d8b4eed2802a3a7430` |
| `runs/D0/payload.bin`, `D4/`, `D6/` (recovered, D0 D4 D6 VERIFIED) | 96,300 | `2fa329b24e1c71be137d4f373e2c1b486ea1d08c4e3001393e2bd68f318409a7` (= the payload) |
