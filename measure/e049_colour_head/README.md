# measure/e049_colour_head — the colour lane's head on page 7: why the second stepped decode certified nothing in cyan and magenta (2026-11-21)

Two decodes of the untouched 2400 dpi scan of page 7 through the receiver's own step profile placed the
same windows and certified very differently: run A (tree `1ad387ee`, wave 3 of STEP-TERMS-PLAN) had, at
453 windows placed, C 311 / M 8 / Y 599 certificates; run B (tree `6858f6b9`, waves 4 and 5 rebased onto
main) C 2 / M 0 / Y 51. The lead excluded the geometry first (the sample points of both read doors are
identical for the same placements through both trees; run B's placements differ from run A's by under
half a cell; the slices are as right against the lab's lines; the profiles differ in one joint). This
instrument then ran the receiver's own colour read as a library on the same windows with both trees.
An Opus worker at xhigh effort built and ran it; its scripts are here as it left them, their data under
the session's scratchpad (2.5 GB, not kept). The run records: `scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787`
and `run-p7-unrepaired-2400-steps-3b62faf9.94812`.

## Method

- `export.py` (run under tree B) reads both runs' facts.npz: the birth placement of each window (for the
  152 of A's 238 common level-1 windows later refined by `refine.color`, the affine of the first
  PoseCommitted event), the commit order, every certificate with its minting order, every colour fire.
- `read_lane.py` is the receiver's own read as a library: windows built by `color_region.region_window`
  on a duck-typed store; the planes the runs' own `l01-{r,g,b}.npy` (byte-identical between the runs);
  `region_job`, then `assembly_job`, then `tiles.color_candidates`, `assemble_cut` and `attempt_tile` at
  the scan stage. One process per tree: `PYTHONPATH=<tree>:. python read_lane.py export.pkl spec_eN.json out.pkl`.
- `score.py`, `score_decode.py`, `table.py` score against the page's truth
  (`bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy`,
  dots[::2, ::2]); LLR > 0 read as bit 1. `spec_e1..e4.json` are the four experiments' window sets.

## Findings

1. **The read is identical across trees** (E1, E2, E3): for every placement run through tree A and tree
   B, the scan points, the ColorEvidenceRow values and the head statistics are equal to the bit, and the
   decode outcome tables are equal. The corrected arm was never adopted (no plane field yet), the base arm
   was read.
2. **Run B's placements read as well as run A's or slightly better** (E1, the lane fitted on the ten test
   windows): errors C / M / Y over the ten windows 0.143 / 0.118 / 0.106 on A's placements, 0.130 /
   0.103 / 0.104 on B's; the per-window point shifts between A and B at most 1.89 level px.
3. **The difference is the lane-1 colour head.** Each run fits the head once, on whatever lane-1 windows
   have merged when the lane first fires, and applies it unchanged to every later window until the lane
   is debt-free, which came at placement 798 in run A and never in run B. Run A's head was fitted on
   about seven windows (inferred from the fire's 1.22 cpu-s against reproductions: 0.94 s for 5, 1.20 for
   7, 1.61 for 10), with the context matrix; run B's on its first window alone, the page corner
   (0, 0, 200, 200), with no context matrix (0.14 cpu-s against 0.15 for one window). Lane 0 was fitted on
   one window in both runs and certified about equally (27 against 30).
4. **The head alone reproduces the yield** (E3; certificates out of 180 tiles per stream over the 27
   level-1 windows of the top two window rows placed in both runs):

   | head | placements | C | M | Y |
   |---|---|---|---|---|
   | A's actual head (first 7 windows, context) | A | 38 | 1 | 76 |
   | A's head refit on 29 windows | A | 38 | 4 | 88 |
   | A's first window alone | A | 0 | 0 | 35 |
   | B's actual head (first window, no context) | B | 0 | 0 | 6 |
   | B's first window | A | 0 | 0 | 11 |
   | B's first 7 windows | B | 33 | 1 | 70 |

   The below-floor count is the same for every head (C 18, M 20, Y 16): the floor depends on coverage,
   not on the head.
5. **Where the one-window head is decided:** the engine's fill after each `wait(FIRST_COMPLETED)`. The
   colour subject (cost 17) is seated in the merge of the lane's first placement and popped at the next
   fill with whatever lane-1 placements that merge round held; that count is thread timing. Run A's first
   lane-1 placement was (0, 1280) in a burst, run B's the corner alone (the chain's start moved with wave
   4's seeds). The standing design that lets a one-window head stand, `_color_stage` assembling while
   there is debt and refitting only once the lane is debt-free at 160 x fits, dates from 381e0ddf and
   e6b06de2 (2026-08-30/31) and is in both trees.
6. **The bisect by trees agrees** (the control's run.sh with SRC=<exported tree>, 13 min caps, read with
   the lead's timeline script at equal placement counts): wave 4 on main (`bac72d0a`) C 4 / M 0 / Y 231
   at 453 windows with run A's below-floor counts (a head fitted on few windows); wave 3 on main
   (`57097605`, stopped at 260 windows once the cause was known) C 93 / M 3 / Y 186, healthy. So main's
   merge is clean and no commit changed the read or its judge: color_region.py, its head, ctx and anchor
   modules, tiles_sched.py and store_folds.py are unchanged between the trees; tiles.py differs only in
   the done gate, which is not involved.

## What follows

The proposed fix, not made, needing the owner's ruling: treat a head fitted on few windows as still
first work. `LaneHead` carries its fit's window count (`ColorLaneFit.assembled` already holds the
covered ordinals); while the lane's placed windows number at least twice that count, `prepare_color`
runs `region_job` over the whole lane at the assembly price instead of `assembly_job`, which gives about
log2(N) early fits per lane at first-work price with total fit cpu about twice the last fit. On this
page a refit at seven windows recovers C 33 / M 1 / Y 70 on the block against 0 / 0 / 6. The factor two
is the design choice; the alternative is a first fit that waits for a second window or a label minimum.

Not determined: exactly how many windows run A's first fit held (seven is inferred from cpu, since
`ColorLaneFit` is not persisted); whether the roughly 2,000 extra below-floor outcomes of run B are only
uncertified tiles re-attempted as their cover grows (consistent with E3, not checked against B's own
attempt sequence); the exact per-batch context bins of the runs' assemblies (the experiments assembled
each window set in one batch).
