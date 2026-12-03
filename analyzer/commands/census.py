"""`analyzer census`."""

from __future__ import annotations

import json
from typing import Any

from .. import ledger as ledger_mod
from .. import residue as residue_mod
from ._shared import _census, _load, _out_dir, common

SUMMARY = "coverage, bands, residue, the rank cross-check"


def arguments(item: Any) -> None:
    common(item)
    item.add_argument("--check-rank", action="store_true", default=True)
    item.add_argument("--no-check-rank", dest="check_rank",
                      action="store_false")


def run(args: Any) -> int:
    run = _load(args)
    rows = _census(run, args)
    out = _out_dir(args)
    ledger_mod.write_rows(out / "census.jsonl", rows,
                          {"command": "census", "run_dir": str(args.run_dir),
                           "format_ref": run.format_ref,
                           "seed": int(args.seed)})
    residue = residue_mod.residue_rows(rows)
    ranks = residue_mod.rank_check(run)
    print(f"rows {len(rows)}  covered "
          f"{sum(1 for row in rows if row.covered)}  "
          f"certified {sum(1 for row in rows if row.certified_by_production)} "
          f" residue {len(residue)}")
    for row in residue:
        print(f"  residue {row.key} band={row.band} band_any={row.band_any} "
              f"neighbours={row.neighbours_certified} "
              f"siblings={row.siblings_certified} "
              f"labels={row.n_discriminating_labels}")
    print("rank:", json.dumps(ledger_mod.jsonable(ranks)))
    (out / "census-rank.json").write_text(
        json.dumps(ledger_mod.jsonable(ranks), indent=2), "utf-8")
    return 0
