# stage1/revamp-2026-11-06: the discovery's instruments

The record behind bootstrap/STAGE1-REVAMP-2026-11-06.md:
the three small instruments that measured the levers on the build of
record. Nothing here is run by the chain.

- `check_astra.py` — Astra's bit-level forms of d() (nested, flat, and
  Astra's own text) against the d() of record: sizes, prediction traces on
  24 cases, the three blocks of record decoded through each form, and the
  typed total of each form through the loop-bound fixed point (the trace
  of d() encoded, the number's base-32 digits, the bound re-baked). Reads
  bootstrap/build/sheets/stage1/upper/ and build/stage4/payload.bin; writes
  nothing. `astra-on-today.log` is its run on the 2,794 text (9397 bits),
  `check_astra.log` the first run on the 3,258 text of 2026-11-05.
- `wfc.py` — the whole-file check constructions and d() first, the same
  way; `wfc.log` its run on the 2,794 text.
- `make_dcompare.py` — builds `dcompare.html`, the four texts of d() side
  by side with per-line character counts and the changed lines marked.

The scripts name the worktree by its absolute path on machine 1
(<repo>); run them with
`env/bin/python -I` from anywhere.

## The evening's measurements (2026-11-06)

- `lab2.py` — the combinations on the 2,794 text: today's form with the masks found on today's b.py, Astra's nested and flat forms with the masks spelled as mask+1 under `&` (and, invalid, under `%`), the `%` key for orders, the `~` indexing, no parameter; `lab2.log`. `lab3rows.py` / `lab3rows.log`: the masks with `~` and no parameter, the stored weight (equal to `~`, a model change, exclusive with it); `lab3b.log` the orders with `~` and no parameter without `%`; `lab3c.log` the order tuples under Astra's form; `price.log` the R2 payload and the stage-4 block under today's masks.
- `masklab/` — the stage-2 lab's greedy (search_sp.py, copied from build/stage2-revamp/landD/masks/) run on today's b.py for both cases; `masks-today.json` the subsets found (seven masks).
- `lab4.py` / `lab4.log` / `a_all.py` — a.py with everything applied (Astra's nested form, `~`, no parameter, d() first with `c[:372]`, the whole-file print): 757 characters, 27 lines, 2,770 typed.
- `lab5.py` / `lab5.log`, `orders/` — the exhaustive order scans with typed/orders_search.py: the reader under the all-applied a.py (`search-b-new`) and c.py under the new b.py (`search-c-new`), and the exact cross-evaluation of the two optima.
- `lab4p.py` / `lab4p.log` / `a_all_param.py` — the same with the orders kept as the parameter `o` (the owner's ruling of 2026-11-06 evening): 762 characters, 27 lines, 2,775 typed, the slice `c[:377]`.
- `lab6.py` and `lab6*.log` — the line joins on the all-applied a.py: the whole-file code as the last self-dump entry (`c.splitlines()+[c]`), the input loop folded through a boolean, the walrus in the assert, the flat walrus d(); the real typing runs (two wrong lines refused, b.py exact, silent with deprecations as errors); the finding that `~` on the rANS bit (a bool) is deprecated in Python 3.12 and removed in 3.16, hence `c[h-1]`; the history-as-b.py idea priced (loses 53). `a_ruled.py` — the text the owner ruled on 2026-11-06 night: the flat walrus d() with `c[h-1]`, `c[~y]`, o as the parameter, d() first, the three joins: 744 characters, 21 lines, 1,897 glyphs on 32 lines, 2,769 typed.
