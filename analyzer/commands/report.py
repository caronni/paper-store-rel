"""`analyzer report`."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from .. import ledger as ledger_mod

SUMMARY = "re-render the Markdown summary of an existing ledger"


def arguments(item: Any) -> None:
    item.add_argument("ledger", type=Path)
    item.add_argument("--out", type=Path, default=None)
    item.add_argument(
        "--format-ref", dest="format_ref", default=None,
        help="accepted for symmetry; a ledger carries its own header")


def run(args: Any) -> int:
    stats = ledger_mod.ReadStats()
    header = ledger_mod.read_header(args.ledger)
    summary = ledger_mod.summarize(
        ledger_mod.iter_rows_latest(args.ledger, stats=stats), header=header)
    if stats.truncated_lines:
        print(f"{args.ledger}: {stats.truncated_lines} truncated line(s) "
              f"skipped — this ledger's pass did not finish",
              file=sys.stderr)
    if args.out is not None:
        Path(args.out).mkdir(parents=True, exist_ok=True)
        (Path(args.out) / "summary.md").write_text(summary, "utf-8")
    print(summary)
    return 0
