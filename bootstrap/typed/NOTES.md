# typed/ — checker, typist, finder_sim (key `checker`, 2026-10-18)

## Built
- `checker.py`: the hand-typed checker, **12 lines, 496 chars (468 without
  indent), longest 70**; no imports, floats, `/`, `;`, `~`, `@`. Uses
  `open`/`input`/`exec` (the spec needs them). Run it in an empty folder:
  prints `OK n` = type line n next or
  `BAD n` = retype line n. Accepted payloads go to `s.txt`, one per line, as
  they pass; restart = run it again (resumes). `RUN` writes the code section to `a.py` and execs it in
  the checker's globals, stdin attached.
- `typist.py` (`enc`/`dec`), `finder_sim.py` (docstrings say how).

## Measured
- `finder_sim.py 1..12`: 12/12 PASS; per seed 113–151 lines typed for 76,
  every mishap kind 2–17×, 0 lucky passes, two kill -9 + resume, a.py exact,
  the exec'd program decoded R2-FORMAT.md (4,966 B, cm2 → 2,183 B) from
  `t[1]` with primer `t[0]` and echoed 3 post-RUN lines.
- Plate test and self-test (checker accepts its own 12 printed lines) PASS.
- Guarantee (arithmetic): one substitution changes the sum by i·d, |i·d| ≤
  64·94 = 6016 < 32768; a transposition by k·d ≤ 5922 → always caught.

## Plate known-answer lines (fresh folder)
- reject first: `if 1:~@print(24)~snk` → `BAD 1`
- accept: `if 1:~@print(42)~snk` → `OK 2`; then `RUN` → prints `42`.
  Delete `s.txt` and `a.py` afterwards.

## Hand-worked check, payload `if 1:~@print(42)~`, line 1
Σ i·ord: 1·105=105, 2·102=204 (309), 3·32=96 (405), 4·49=196 (601),
5·58=290 (891), 6·126=756 (1647), 7·64=448 (2095), 8·112=896 (2991),
9·114=1026 (4017), 10·105=1050 (5067), 11·110=1210 (6277),
12·116=1392 (7669), 13·40=520 (8189), 14·52=728 (8917), 15·50=750 (9667),
16·41=656 (10323), 17·126=2142 (12465).
n·1000003 = 1000003 ≡ 16963 (mod 32768; hint: 1000003 − 30·32768).
16963 + 12465 = 29428. 29428 = 28·1024 + 756; 756 = 23·32 + 20.
Digits 28, 23, 20 → `s n k`. (The swap 42→24 changes the sum by −2 → `snm`.)

## Checker listing check codes (n = line, over the line exactly as printed,
leading spaces included): 1 m59, 2 fbi, 3 r0j, 4 0c6, 5 kkf, 6 rvl, 7 5of,
8 cqn, 9 0kq, 10 tg5, 11 r9o, 12 u5v.

## Decisions / spec questions
1. `###` is its own checked line (payload `###`), so data starts on a fresh
   line; the stream text is identical either way.
2. The shared stream variable is `t = stream.split('###')`: `t[0]` = code
   as typed (cm2's primer), `t[1]` = data base-32. Glue must use this.
   `A` (alphabet) is also visible to the glue.
3. No 64-char length check in the checker (a >64 payload passes only at
   1/32768); typist enforces width.
4. cm2_dec.py uses 2-space indents: typist encodes leading spaces as one
   `@` per 4 + remainder spaces (exact round trip), so cm2 types as
   `  ms = ...` / `@for ...`. Recommend cm2 re-indented to 4 before print.
5. Code may not contain `###` (typist refuses).
6. Relies on CPython closing un-named files at once (refcount) for the
   append and a.py; a non-refcounting Python needs `.close()` lines.
7. CRLF input (pipes) makes every line BAD; terminals are fine. Invalid
   UTF-8 → BAD under surrogateescape (measured), may raise under strict.

## cm2 v2 — the rANS coder (2026-10-20 night)
- `cm2_dec.py` / `cm2_enc.py` are v2 since 2026-10-20: cm2's count model
  (the same counts and update) with a big-integer rANS coder — the coded
  message is one integer x, decoded bit by bit (`slot = x % s`, `y = slot >=
  p0`, `x = x // s * p_y + slot - cum_y`), no window, no renormalisation, no
  12-bit clamp; contexts are masks of the whole history, orders
  (0,1,2,3,4,6,8,12,16). `encode` returns x as big-endian bytes, `decode`
  takes x as an int or bytes (the harness's door outside the region).
- Note of 2026-11-09: this section is the 2026-10-20 record. cm2_dec.py here
  keeps the nine orders, but the chain passes its own tuple: (0,1,2,3,4,6),
  a.py's default since 2026-10-23 (stage1/README.md) and make_c.py's ORDERS.
- Note of 2026-12-01: since commit 47e8b04d cm2_dec.py and cm2_enc.py
  count by the counting rule 2497 (a weight's prior is 2, the count of the
  bit seen goes up by 4, the other count is cut to the smaller of itself
  and a ninth of itself plus 7; until 2026-12-01 the rule 1142: prior 1, up
  by 1, a quarter plus 2), as a.py's d() does: `2 + sum`, `c[y] + 4`,
  `min(c[1 - y], c[1 - y] // 9 + 7)`. "The same counts and update" above is
  cm2's of 2026-10-20, under 1142. The 10-18 coder, cm2_v1_dec.py /
  cm2_v1_enc.py, keeps its own. `kat_v2.json` is regenerated under 2497
  (commit 47e8b04d).
- The 10-18 range coder is kept verbatim as `cm2_v1_dec.py` / `cm2_v1_enc.py`;
  `finder_sim.py` (the 10-18 harness) now imports those.
- KAT vectors: `kat_v2.json` (`kat_v2.py` derives them; `--check` compares).
- The measurements behind the choices (orders, keys, spellings, timing, v1
  against v2): `measure_v2.py`, `measure_v2_final.py`, `measure_v2-result.json`.

## 2026-11-03: the order search and its scorer (moved here from stage3/lab the same day)
- `cm2x.c`, `evx.py`: the cm2 model's ideal bits with exact integer counts and
  weights, keys up to 64 bytes (stage3/lab's `cm2h.c` holds 16 and is silently
  wrong above order 16), one handle per text reused for any number of order
  tuples; `bits` is the separable scorer the search uses, `bits_direct` the
  model as written, `bits_exactsum` bit-identical to cm2h.c. The library is
  built into `build/typed/` on first use. Limits: no zero byte in the text,
  primer + text under 32,000 B, 1 to 42 orders.
- `orders_pool.py`: the useful pool read off a text, the orders whose context
  repeats at one position in two hundred or more; `b`, `c`, `d` are the
  chain's three texts with their primers.
- `orders_search.py`: every ascending subset of the pool above 3 with 0..3
  fixed, scored in ideal bits on 8 processes, the top 20 re-priced with
  `cm2_enc`; exhaustive up to E orders above 3 (default 17), the higher
  orders of a larger pool added greedily after. Output `build/typed/orders/`.
  Since 2026-11-09 (card 22 of bootstrap/PIPELINE-REVIEW-2026-11-08.md):
  `--order-cost B` ranks by the coded size plus B bytes per order (default
  0, the size alone; stage4/orders_d.py passes 1, the payload header's
  byte per order); for the R2 payload (`c`, or `--r2` on a path) the report
  states the gain in R2 blocks (r2/gen.py's blocks_needed, 208 bits a
  block) and whether it is above two blocks, a question for the owner, or
  not, no change; it never changes c.py's tuple. `--report JSON` reads a
  search's record back and prints its report with both, no search run,
  nothing written: `PYTHONPATH=src:. env/bin/python
  bootstrap/typed/orders_search.py c --report SEARCH-C.json` on the scan of
  2026-11-08 gives 211 blocks against 211 (26 bits, 0.125 of a block), no
  change. `test_orders_objective.py`: the objective's arithmetic, the
  rankings and the blocks report with fakes, seconds.
- `verify_cm2x.py`: the scorer against cm2h.c (orders <= 16) and the exact
  encoder (orders > 16), and the speed. `test_cm2x.py`: the fast lane.
- Note of 2026-12-01: both scorers count by the rule 2497 since commit
  47e8b04d (from the November study's model patch): cm2x.c stores its folded
  counts in 32 bits, since under +4 a folded count passes the 16 bits that
  held under +1 (cm2x.c's head comment), and cm2h.c mixes in 128-bit sums.
  Since commit 37ed6645 stage3/lab's cm2h.c takes keys up to 64 bytes and
  42 orders, bounds checked; until then it held 16 and was silently wrong
  above order 16.
  `test_cm2x.py` passed under 1142, 5557 (the November study's rule: prior
  5, up by 5, a fifth plus 7) and 2497 on a throwaway clone under
  build/extreme with both patches applied (commit 37ed6645; the logs of the
  first two are build/extreme/logs/baseline-test_cm2x.log and
  5557-test_cm2x.log). The measurements below are of 1142.
- MEASURED 2026-11-03 (the results of that day under
  `build/stage3-revamp/orders/`, the record in STAGE3-REVAMP-2026-11-03.md
  card 5.7): the data sheet's optimum equals the chain's tuple in glyphs;
  c.py 10,121 B at (0,1,2,3,5,7,15,21,23), every subset of 4..23 scored;
  d.py 3,904 B at (0,1,2,3,5,8,12,16,35).
