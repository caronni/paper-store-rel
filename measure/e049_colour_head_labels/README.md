# measure/e049_colour_head_labels — why certified cells as labels make the colour head read the remainder worse (2026-11-22)

The owner's go of 2026-11-22 ("ok, run the investigation") on the finding of
`measure/e049_colour_head_window/README.md` §4: the lane head of page 7 refit with run A's
certified cells as labels reads the cells that remain uncertified worse than the pilots
alone (on the 8,066,695 common cells 0.121 / 0.125 / 0.153 against 0.111 / 0.115 / 0.134 at
the pose with the 121 tiles fully certified before placement 798, with the labels right and
the receiver's own pilot legs worsening while its total held-out loss falls). What the record
already held: the selection of certified tiles toward the easy ones was registered as the
compromise R12 on 2026-08-07 (`docs/COLOR-UPLIFT-PLAN.md:374-377`) and measured the next day
on A4b's conditioned strata, where the harm scaled with how selective the certification was
(`docs/COLOR-UPLIFT-MEASUREMENTS.md:1690-1708`); the growing held-out population was noted on
2026-09-20 (`measure/sched_trace/LOGLOSS-2026-09-20.md:72-80`); E9 on a K page 99 % certified
found certified labels helpful (`docs/TOOLBOX-INVENTORY.md:1286-1330`). Nothing had measured
the colour head's own refit population, which CMY-DESIGN §2.7 adopted ("plus certified cells
read from the store at fire time"). An Opus worker built and ran this in 27 minutes of wall
on six processes; a second Opus reader verified it (§6). `RUN.md` has the commands and the
cost, `tables.md` every table with its command. Lane 1 of run A, 354 windows, the receiver's
read as a library on run A's own tree, every variant at the pose and through run A's final
plane field, scored on the common cells (for a drawn tile set, outside its tiles too).

## 1. The instrument: tiles made certified from the truth

`hook.py` replaces `certified_projection` and `suppressed_tile_codes` in `color_region` so
that a chosen tile set is treated as fully certified with the page's printed bits as its
labels, exactly as a real certificate's re-encoded frame would be (run A's certified bits
equal the truth, 0 wrong of 20.4 million). Checked: on run A's own fully certified tiles at
every placement mark the hooked projection equals the receiver's, 0 cell-planes differing;
with the 121 tiles of placement 798 and the real certificates passed through for every other
tile, the fit reproduces the record's per-state label counts, per-window errors and block
outcomes exactly. The pure hook (the 121 tiles alone) reads 0.1215 / 0.1253 / 0.1597 where the
record reads 0.1208 / 0.1248 / 0.1531: the record's partly certified tiles label no cell but
their known planes enter the context bins, worth 0.0066 on Y. The controls below compare like
with like, the hook's full tiles.

## 2. Selection is not the cause, and the labels are not of a different kind

Harm = the difference against the pilots-only head on the same cells (`tables.md` S1):

| labels, 121 tiles unless said | at the pose C / M / Y | through the field |
|---|---|---|
| (b') run A's own 121 tiles, truth bits | +0.0108 / +0.0103 / +0.0256 | +0.0078 / +0.0094 / +0.0197 |
| (c) 121 tiles drawn uniformly over the page, mean of 3 draws | +0.0097 / +0.0207 / +0.0295 | +0.0057 / +0.0076 / +0.0222 |
| (d) 121 tiles drawn from the tiles that never certified, mean of 3 | +0.0093 / +0.0203 / +0.0302 | +0.0049 / +0.0082 / +0.0237 |
| (e) the 121 tiles with their payload thinned to the pilots' count | +0.0015 / -0.0003 / +0.0058 | +0.0020 / +0.0012 / +0.0040 |

Tiles drawn at random, and tiles drawn from the hard remainder itself, harm as much as run
A's selected tiles, twice as much on M at the pose; the spread over draws (0.001 to 0.006) is
below the effect. The random tiles' cells match the remainder's feature means within 0.1
standard deviations and its spread within 4 %, as the pilots do (S2.2); run A's own tiles'
cells are offset up to 0.33 sd and 8 to 16 % tighter, the selection's signature, and only
that head is over-confident (mean |LLR| 3.55 / 3.45 / 3.25 against 3.12 / 3.08 / 2.69 at
higher error in every bin; the random-label head is less confident and still worse, S2.5).
Thinning the labels to the pilots' count removes most of the harm, but thinning also leaves
most label cells' neighbours unknown, which is the piece §4 isolates. Along run A's own
certificate timeline (f) the harm rises to its peak at 121 tiles (6.5 % of the page), then C
and Y fall back at 522 and 570 tiles while M stays +0.010 to +0.015; the shape is recorded,
not explained.

## 3. Where it lands, and the field's selection route

The harm is everywhere: worse on 340 of 340 windows for C and Y, 337 for M, a median of
+0.0075 / +0.0092 / +0.0192 per window with the field; a little larger far from the label
tiles (Spearman 0.18 to 0.30) and in the cyan band (+0.0100 / +0.0095 / +0.0224 against
+0.0076 / +0.0094 / +0.0194 outside), not on the thinned lines, and most of all where the
pilots-only head already errs (rho 0.42 to 0.53) (S3). The receiver's own scan over all
1,870 covered tiles certifies 62 tiles fully at the pose and 139 through the field, every one
among run A's 570 and none in the band; refitting on either set harms the remainder by the
same amount (+0.0076 / +0.0065 / +0.0204 with the field), so the field changes neither the
selection's shape nor the harm (S4).

## 4. The piece that carries it: payload labels in the context fit with exact bins

Three controls with the field, each against its own pilots-only head (`tables.md` K):

| control | (b') run A's 121 tiles | (c) 121 random tiles |
|---|---|---|
| as the receiver fits today | +0.0078 / +0.0094 / +0.0197 | +0.0045 / +0.0091 / +0.0236 |
| K1 the context matrix off | +0.0018 / +0.0003 / +0.0006 | -0.0002 / -0.0002 / -0.0000 |
| K2 every context bin provisional, in the fit and the read | +0.0016 / +0.0004 / +0.0026 | -0.0012 / -0.0013 / -0.0012 |
| K3 the certified bits kept for the bins, the payload cells withheld as labels | +0.0000 / -0.0002 / +0.0002 | +0.0000 / -0.0001 / +0.0002 |

The context matrix is fitted on the known cells' bins, the count of a cell's eight
neighbours with ink in a plane; a neighbour that is known enters with its exact bit, a
neighbour that is not with the head's provisional read ("EXACT BITS WIN",
`color_region_ctx.region_context_bins`). A pilot's neighbours are payload, so a pilot's bins
are provisional, as the remainder's are when the head reads it. A certified payload cell's
neighbours are all known, so its bins are exact. With 480,000 such cells against 221,000
pilots, the curves are fitted on exact counts and then read on provisional ones, and that
mismatch is the harm: with the bins made provisional everywhere (K2) it is gone and random
payload labels help by 0.0012 a plane; with the context off (K1) it is gone too, but the
context is worth 0.030 to 0.038 of error on every plane by itself (the pilots-only head reads
0.0993 / 0.1025 / 0.1175 without it); with the known bits kept for reading but the payload
cells withheld as labels (K3) nothing moves, so the exact neighbour bits the remainder's read
uses are harmless (the pilots' own exact bits are worth 0.0003). What survives in K1 and K2
for run A's own tiles, C +0.0016 to +0.0018 and Y +0.0026 with the over-confidence, is the
selection's residue, R12 as the record described it, small beside the bins' share.

## 5. What it decides

- The failure mode is a train-against-read mismatch inside the context matrix's fit, not the
  selection of certified tiles (R12), which adds a residue of about 0.002, nor a difference
  of kind between payload cells and pilots, nor the labels' mass as such.
- It is a property of every fit that holds certified cells: the settled and field-owed refits
  of today's design, and the growth rule's late fits once certificates stand. It bites
  hardest at about 6 % of the page certified and persists at 30 %.
- The step that owns the fix is the context matrix's fit population law
  (`conversion_docs/11-colour-planes-ctx.md:192-200`, "EXACT BITS WIN", in
  `region_context_bins`), and the first design test, fit the curves on provisional bins for every label cell (K2's fit) and
  read with exact bits where known (today's read), which K2 and K3 together predicted would remove
  the harm and keep the context's 0.03 and the exact bits' 0.0003, was measured (§7) and built
  the same day. The open line, with the owner's ruling on that law owed,
  is in `docs/TODO.md` (Receiver, "Colour head, the certified cells as labels").

## 6. Verification

A second Opus reader re-aggregated the job pickles with its own code, with the 570 and the
121 tiles recomputed from run A's export: the hook's reproduction of the record (every window
and block outcome equal through the pass-through; the pure hook's gap in 14 of 354 windows and
40 block tile-streams, with the labels, the certified count and the legs equal to the record's,
so the gap is the partly certified tiles' known planes alone); every S1 difference for the
drawn sets, the thinned set and the curve, and that each draw's own tiles are excluded from the
variant's and the control's cells alike (the draws overlap the 570 by 39 / 32 / 43 tiles, the
outside draws by 0); every row of the controls' table and the controls' own errors; and the
switches: K1 turns the context off before the fit and leaves the legs as they were; K2 patches
the bins function both heads call, so the fit, the validation population and the read are all
provisional with the labels, the calibration, the split and the emitted cells unchanged; K3
leaves every payload cell at state -1 so the certified cells leave the class model, the
held-out half and the maps together while their known bits stay for the bins. Its reading of
K2: the relief is in the variant (run A's tiles fall from 0.0740 / 0.0742 / 0.1073 to
0.0680 / 0.0656 / 0.0906, the random tiles beat their control on 281 / 294 / 307 of 334
windows where under the default fit they lose on 334 / 338 / 340) while the pilots-only
control moves by 0.0002 to 0.0004, so the pilots' own bins are provisional in effect already
and the fully certified tiles are the only labels whose bins are all exact. One confound is
in the design, not an artefact: under every variant a head's provisional ink is its own base
detector's.

## 7. The fix measured: fit on provisional bins, read with exact bits (K4)

On the owner's go ("ok, measure out the fix"), the first design test of §5 was run with the
same instrument (`run_fix.py`, mode `runk4`; `tables_fix.md`): the context curves and their
gate fitted on bins with every neighbour provisional, the emitted rows keeping today's bins,
exact where a neighbour is known. The wrapper was checked three ways on the pilots-only head:
off it reproduces the default fit to the window, exact in both places it reproduces the
default, provisional in both it reproduces K2. The read's exact bits then change 2.5 % of the
pilots-only head's bins, 4.7 % with 121 certified tiles, 27 % with 570.

| labels, with the field | harm as the receiver fits today | harm under K4 | K2 for comparison |
|---|---|---|---|
| run A's 121 tiles before 798 | +0.0078 / +0.0094 / +0.0197 | +0.0015 / +0.0003 / +0.0024 | +0.0016 / +0.0004 / +0.0026 |
| 121 random tiles | +0.0045 / +0.0091 / +0.0236 | -0.0012 / -0.0013 / -0.0011 | -0.0012 / -0.0013 / -0.0012 |
| the 51 tiles before 600 | +0.0046 / +0.0059 / +0.0090 | +0.0011 / +0.0004 / -0.0006 | |
| all 570 tiles | -0.0003 / +0.0096 / +0.0054 | -0.0028 / -0.0005 / -0.0040 | |

(the harm = the variant's error minus its own pilots-only head's on the same cells; `tables_fix.md` F2.)
The fix removes the harm to the selection's residue, keeps the exact bits' worth (K4 reads 0.0001 to
0.0007 below K2 on every variant), leaves the pilots-only head where it was (within 0.0003), and
turns the head fitted on all 570 certified tiles from worse than the pilots alone on M and Y into
better on every plane. At the pose the same, larger: run A's tiles from +0.0108 / +0.0103 / +0.0256
to +0.0024 / -0.0007 / +0.0035, all 570 from -0.0030 / +0.0150 / +0.0041 to -0.0056 / -0.0018 /
-0.0072. The block's not-yet-certified tile-streams go from below the pilots-only head to its level
or above (random tiles at the pose: 55 / 2 / 55 to 69 / 11 / 100 against 67 / 9 / 97). On the whole
page through the field (F3), the head fitted on all 570 tiles certifies 29 more remainder
tile-streams under K4 than under today's fit (1,463 against 1,434; C -6, M 0, Y +35), the
pilots-only head 4 more (1,258 against 1,252); and both all-570 heads certify more of the remainder
than the pilots-only heads do, so dense certified labels pay in certificates on this page even
under today's fit, where their cell error says otherwise, and pay more once the bins match. The
held-out legs are the detector's, fitted before the context, and do not move; the pilots' judge of
the context is the matrix's own validation gate.

A second Opus reader re-aggregated every number of `tables_fix.md` from the pickles and read the
wrapper against the tree: the fit's bins are provisional in both populations and in the context's
gates, the emitted bins are recomputed from the selected fit's own evidence with known bits
winning, and nothing else in the fit moves. It also reconciled the two measures: the pooled error
on the common cells is dominated by the hard tiles no head certifies (C 0.096 against 0.104 and Y
0.116 against 0.134 on the 555 and 587 tiles neither head certifies, pilots-only against the
default all-570 head), while in the tiles near the threshold the all-570 head reads better (C
0.042 against 0.037 and Y 0.058 against 0.053 on the tiles both certify; the median tile error
lower under all-570 on C and Y, not on M), so the whole-page certification count is the yield's
measure and the pooled error overstates the harm in certificates. In certificates the curve is:
at 121 tiles today's fit costs them (the block 101 / 2 / 84 against the pilots-only 108 / 6 /
102) and K4 restores them (107 / 7 / 104); at 570 tiles today's fit already gains 182 remainder
tile-streams over the pilots alone and K4 adds 29 more. Cost: the fit's bin pass runs twice; the
pilots-only fit of 354 windows goes from 50 to 64 cpu-s. Not tabulated: the per-bin reliability
under K4 (the certified heads read more confidently and more accurately; whether the
over-confidence of §2 is gone needs the bins). Built 2026-11-22 on the owner's order:
`color_region_ctx.region_context_bins_pair`, `finish_region_stack`'s two bin sets; the
receiver's own qualification is `measure/e049_colour_head_qual/README.md`.

## Files

| file | what |
|---|---|
| `hook.py` | the tile set treated as fully certified with the truth's bits, the pass-through of real certificates, the thinning and the K3 withholding |
| `check_hook.py` | the hook's projection against the receiver's on run A's certificates |
| `run_labels.py` | the driver: the S1 to S4 jobs (`run`) and the three controls (`runk`), workers patched in their initializer |
| `tables_labels.py` | `tables.md` from the job pickles |
| `tables.md`, `RUN.md` | every table with its command; the commands, cost and switches |
| `run_fix.py`, `tables_fix.py`, `tables_fix.md` | the fix measured (§7): the K4 wrapper, its tables |
