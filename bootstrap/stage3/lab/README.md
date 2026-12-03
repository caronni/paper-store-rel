# stage3/lab

The encoder lab: the chain's cm2 model mirrored in C, pricing texts in ideal
bits without the exact encoder, as the rename search and make_c.py use it.
stage3/README.md's `lab/` row says where the copied files came from; each
file's docstring says what it does.

- `cm2h.c`, `ev.py`: the scorer of 2026-10-21 and its handle. Its key buffer
  is 16 bytes, so it is right only for orders up to 16; every tuple the
  record used stays within that. ev.py's default orders were the chain's
  (0,1,2,3,4,6) from 2026-11-05, the tuple make_c.py sets as ORDERS; since
  2026-11-08 (card 15 of PIPELINE-REVIEW-2026-11-08.md) ev.py has no default
  tuple: `Handle(maxbytes, orders)`, `bits(data, primer, orders)` and
  `search2.Searcher(..., orders=...)` take it from every caller.
- `names2.py`, `search2.py`, `mono_inline.py`: the rename-and-rewrite search
  and the inliner, copied. mono_inline.py run alone takes the tuple as a
  fourth argument (default 0,1,2,3,4,6, 2026-11-08).
- Since 2026-11-08 `ev.py`, `names2.py`, `search2.py` and `cm2h.c` here are
  the one search module set: r2reader/changeset/rw/'s files of those names
  were copies (search2.py the one from before the swaps); they are now
  shims that import these under their own names (rw/labset.py), so the
  reader search, joint.py, stage1/search.py and make_c.py score with one ev
  and one cm2h.so (build/stage3/lab/).
- `seeds.py` (2026-11-06, 07615123): a past c.py's letters carried onto the
  current M1 form by a structural fingerprint, the starts of make_c.py's
  seeded search. Written here, not copied.
- `test_seeds.py`, `test_search2_swaps.py` (2026-11-06): the tests of
  seeds.py's transfer and of search2.py's swap moves (run(swaps=True)).

The long-key scorer, the order pool reader, the order search and their
verifier were written here on 2026-11-03 and moved the same day to
`bootstrap/typed/`, the compressor's folder, where the exact encoder lives
and from where every stage imports them (`cm2x.c`, `evx.py`,
`orders_pool.py`, `orders_search.py`, `verify_cm2x.py`, `test_cm2x.py`;
see typed/NOTES.md). The measured record of the search of 2026-11-03 is
card 5.7 of `bootstrap/STAGE3-REVAMP-2026-11-03.md`, its files under
`bootstrap/build/stage3-revamp/orders/` (gitignored).

The experiments of the revamp's cards, each folder with its own README
except shape/, which is indexed below: `dpi/` (card 5.8, the free-form
resolution, 2026-11-03/04: the first round, `round2/`, the real scans in
`real/`), `ladder/` (card 5.8's ladder, the harness copy c_ladder.py) and
`estimate/` (the edge estimate in front, the tile map and the progress
lines, the harness copy c_estimate.py).

`first_tile/` (2026-11-08/09, its own README): the probes behind
`bootstrap/stage3/FIRST-TILE-2026-11-08.md`, why c.py did not read the 90 %
print of 2026-11-08: c_readable.py run step by step on the two 600-dpi
scans, Scan.first_tile found as the one failing step, the page lattice's
drift measured, the candidate fixes (Chase, known-zero bits, nine readings,
true BCH decoding, lattice refinements) scored on the same blocks, timed
and sized through the minifier and cm2, with their logs.

## shape/: card 5.11's shape pass (2026-11-04)

The measurements behind card 5.11 of `bootstrap/STAGE3-REVAMP-2026-11-03.md`,
run on a snapshot of the morning's c.py (20,802 B, 8,653 coded) with the
whole b.py as primer; nothing in stage3/ is edited by them. Each script's
docstring has its command line; run from the worktree root with
`PYTHONPATH=src:.`. The records are under
`bootstrap/build/stage3-revamp/shape/` (gitignored), the write-up its
CANDIDATES.md. What landed from them, and how, is
`bootstrap/stage3/LANDING-2026-11-04.md`.

| script | what it measures |
|---|---|
| costmap.py | where c.py's bytes go: every unit's cost under make_c's scorer |
| read_tables.py, read_scan.py, read_volume.py | the three section readers (sections 1-6, section 7, sections 8-10 and the messages): candidate edits, each re-scored |
| cross.py, cross_lib.py, cross_more.py, cross_order.py, cross_probe.py | the cross-cutting reader: spellings, coordinated renames, the order of the units, the baseline and its fingerprint |
| judge_lib.py, judge_singles.py, judge_stack.py, judge_g2.py, judge_scan.py | the judge: every candidate alone and stacked, the rulings (group 2) and the prefix reuse (group 3) on top, the stacked texts read end to end |
| dpy_ldpc.py, ldpc_r0547.py | d.py's LDPC regenerator, and stripped to r0547 alone, priced against the table |
| ldpc_replay.py | the replay of the construction draw with its 35 skip counts, the form that landed |
| pgm_cases.py, pgm_bpy.py, pgm_survey.py, pgm_writers.py | b.py's PGM reader and c.py's parse on header variants, the headers in the build tree, which writer writes what |
| pgm_variants.py, pgm_reuse.py | two netpbm-reading variants of b.py's reader, their typed cost, and c.py calling b.py's reader |
