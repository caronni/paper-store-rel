# CM2 experiments

This is the runnable companion to [the search report](../astra-ultra-extreme-cm2-search.md).
Use it to understand, repeat and extend the investigation on current source.
It contains experiment code and readable patches, not historical results or
an exact replay of the old optimization paths.

Since 2026-12-01 (commit 47e8b04d) the tree's decoder uses the counting rule
2497 (a weight's prior is 2, the count of the bit seen goes up by 4, the other
count is cut to the smaller of itself and a ninth of itself plus 7; until
2026-12-01 the rule 1142: prior 1, up by 1, a quarter plus 2). The commands
below were written for main at `fa7a471c`, before that commit, and are kept
as they stand. On this tree both `git apply` steps stop:
`search-support.patch` is in the tree since commit 37ed6645, and
`5557-model.patch` no longer matches the files commit 47e8b04d changed.
`chain/run.py` refuses a tree without the 1142 template.

| File | Purpose |
|---|---|
| `sweep/sweep.py`, `sweep/score.c` | Fixed-text/primer parameter grid, structural alternatives, exact checks |
| `chain/run.py` | Rebuild actual primers and compare complete typed programs and later CM2 blocks |
| `orders/search.py` | Context membership, source costs, shared/separate arguments and exact shortlists |
| `orders/current_permutations.py` | Reorder the current context set; position changes its mixing weight |
| `orders/order_spelling.py` | Price equivalent context expressions and nearby ranges |
| `validation/validate.py` | Compare native prediction masses with an independent flat-history model |
| `search-support.patch` | Shared order-expression, scorer, source-search and correctness improvements |
| `5557-model.patch` | Matching 5557 decoder, encoder, reader and native scorer changes |

The existing repository provides the chain builders, reader/decoder convergence,
full c.py optimizer, stage-4 order search, unit checks and optical pipeline.
The patches leave chosen variable names and historical winning artifacts out.
They apply to main's production bootstrap sources at the time of this handoff;
if those sources change, review and adapt the hunks instead of forcing them.

## Prepare comparable experiment copies

Use the repository's Python environment with NumPy and python-minifier, plus
a C compiler. The original study used Python 3.15.2 free-threading and
python-minifier 3.4.0. Run commands with the intended interpreter explicitly.

From the main checkout:

```sh
CM2_SOURCE=$(git rev-parse --show-toplevel)
CM2_PY="$CM2_SOURCE/env/bin/python"
CM2_TOOLS="$CM2_SOURCE/bootstrap/astra-ultra-extreme-cm2"
CM2_WORK=$(mktemp -d "${TMPDIR:-/tmp}/cm2-experiment.XXXXXX")
git clone --quiet --no-local --no-tags --single-branch --branch main \
  "$CM2_SOURCE" "$CM2_WORK/baseline"
git clone --quiet --no-local --no-tags --single-branch --branch main \
  "$CM2_SOURCE" "$CM2_WORK/5557"
for arm in baseline 5557; do
  git -C "$CM2_WORK/$arm" apply --check "$CM2_TOOLS/search-support.patch"
  git -C "$CM2_WORK/$arm" apply "$CM2_TOOLS/search-support.patch"
done
git -C "$CM2_WORK/5557" apply --check "$CM2_TOOLS/5557-model.patch"
git -C "$CM2_WORK/5557" apply "$CM2_TOOLS/5557-model.patch"
cd "$CM2_WORK/5557"
"$CM2_PY" bootstrap/typed/kat_v2.py
```

The last command generates fresh small known-answer vectors for the changed
model; baseline vectors cannot validate a 5557 implementation. Both copies
start with the same saved-seed pool. Keep that pool comparable when adding
new seeds, and do not change source while search workers are running.

These are ordinary disposable clones, not registered worktrees. Keep useful
changes and measurements deliberately, then remove the experiment copies
when finished. Neither command fetches retired research tags.

## Build fresh inputs and screen counter rules

```sh
for arm in baseline 5557; do
  cd "$CM2_WORK/$arm"
  PYTHONPATH=src:. "$CM2_PY" bootstrap/stage1/chain_v2.py build
  "$CM2_PY" bootstrap/stage4/make_d.py
done
"$CM2_PY" "$CM2_TOOLS/validation/validate.py"
"$CM2_PY" "$CM2_TOOLS/sweep/sweep.py" \
  --source "$CM2_WORK/baseline" --out "$CM2_WORK/measurements/grid" --phase all
```

The screen uses fresh `bootstrap/build/sheets/stage1/upper/` by default;
`--stage1` selects another built case. It needs the assembled d.py, not a
strong2 bulk payload. `--d-orders` controls the cold stage-4 tuple and defaults
to the studied `0,1,2,3,5,8,12,16`.

The grid spans priors 1–9, observed increments 1–9, divisors 2–9 and addends
1–9: 5,832 combinations. The structural screen varies purity boost, weight
shape, caps and decay family around selected candidates. Each stage is
ranked separately. `--phase grid`, `extras` and `exact` can be run in sequence
against the same output directory; later phases consume that run's outputs.

## Reprice candidates with their own primers

Run this against the **baseline** experiment copy. The driver changes the
counter rule in memory, builds each candidate's actual a.py and b.py, executes
the typed program, and round-trips the later CM2 blocks:

```sh
"$CM2_PY" "$CM2_TOOLS/chain/run.py" \
  --tree "$CM2_WORK/baseline" --out "$CM2_WORK/measurements/actual-primers" \
  --arm baseline 1 1 4 2 --arm proposed 2 4 9 7 --arm candidate5557 5 5 5 7
```

Each arm is `NAME PRIOR INCREMENT DIVISOR ADDEND`. Add grid finalists or
local neighbors as more `--arm` arguments. `--frontier` additionally compares
the production order frontier. The default freezes the studied six orders
to isolate the rule/primer interaction.

`--d-py` can select another assembled decoder. If a verified normal stage-4
build is available, `--record-stage4 BUILD_DIRECTORY` also checks and reports
the unchanged bulk tail and full payload accounting. It is optional: the
CM2 wrapper comparison itself needs only d.py. No bulk data is bundled here.

## Explore orders and source expressions

Repeat for each model arm you want to compare. `--start` is explicit below;
use a different tuple when exploring a new incumbent.

```sh
CM2_TREE="$CM2_WORK/5557"
"$CM2_PY" "$CM2_TOOLS/orders/search.py" \
  --tree "$CM2_TREE/bootstrap" --out "$CM2_WORK/measurements/orders-5557" \
  --start 0,1,2,3,4,6 --width 17
"$CM2_PY" "$CM2_TOOLS/orders/current_permutations.py" \
  --tree "$CM2_TREE/bootstrap" --out "$CM2_WORK/measurements/permutations-5557" \
  --start 0,1,2,3,4,6
"$CM2_PY" "$CM2_TOOLS/orders/order_spelling.py" \
  --tree "$CM2_TREE/bootstrap" --out "$CM2_WORK/measurements/spellings-5557" \
  --start 0,1,2,3,4,6 --improvements-only
```

Width 17 exhausts subsets of orders 4–20 while initially fixing 0–3;
higher orders and actual-source local moves extend that screen. The exact
shortlists include the real primer, printed costs, separate c.py argument
costs and R2 gates. Only `--install-frontier` changes a target source file;
otherwise review the measurements and deliberately select your next setup.
The expression probe's `--improvements-only` limits expensive c.py checks to
the incumbent and strict printing gains.

For cold d.py, use the normal stage-4 order-search tool in the chosen model:

```sh
"$CM2_PY" "$CM2_TREE/bootstrap/typed/orders_search.py" \
  "$CM2_TREE/bootstrap/build/stage4/d.py" --pool 0-38 --exhaustive 17 \
  --procs 2 --order-cost 1 --out "$CM2_WORK/measurements/d-orders-5557.json"
```

## Optimize source, then measure again

The existing orchestrator searches decoder/reader names, rewrites and joint
moves. The full c.py optimizer separately searches inline sets and local,
attribute and module names. Run both in each arm, with the same budgets:

```sh
cd "$CM2_TREE"
PYTHONPATH=src:. "$CM2_PY" bootstrap/stage1/converge.py \
  --laps 8 --workers 4 --root bootstrap/build/cm2-experiment/converge
PYTHONPATH=src:. "$CM2_PY" bootstrap/stage3/make_c.py \
  --starts fresh,tree,seeds --sweeps 12 --passes 64 --start-jobs 2 --workers 2
"$CM2_PY" - <<'PY'
import json
from pathlib import Path
r = json.loads(Path('bootstrap/build/stage3/make_c.json').read_text())
assert r['starts']
capped = [s['start'] for s in r['starts']
          if not s['passes'] or s['passes'][-1]['changed']]
assert not capped, f'Starts still moving at the cap: {capped}'
print('Every start completed an unchanged full pass')
PY
```

The larger pass cap avoids recreating the historical three-pass interruption.
Each start stops immediately after an unchanged full pass; 64 is a ceiling,
not a request to execute 64 passes. If a path hits the ceiling, the run has
not established closure. Raise the budget from the same chosen starting
source/pool; importing its last form as an ordinary seed is a different
search start because seed transfer can change names.

Inspect the selected/landed `c_py` and write-rule outcome, not only the final
batch candidate. Rebuild the chain after source changes and rerun relevant
order comparisons. Upstream text changes the downstream primer. The old
study's exact seed spellings and byte totals are not prerequisites for a
new controlled comparison.

Finally run normal `stage3/unit_c.py`, both `chain_v2.py e2e` typing cases,
and the repository's optical checks when qualifying a candidate for use.
Record current input hashes, tool versions, budgets and exact encoded sizes
with new measurements; the report explains which historical findings those
checks address.
