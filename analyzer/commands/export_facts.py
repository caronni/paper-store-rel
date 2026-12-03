"""`analyzer export-facts`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import export_facts as export_mod
from .. import ledger as ledger_mod
from . import EXIT_WRONG

SUMMARY = "snapshot + ledger(s) -> a snapshot holo3 can resume"


def arguments(item: Any) -> None:
    item.add_argument("--snapshot", required=True, type=Path,
                      help="the base run's facts.npz (never overwritten)")
    item.add_argument("--ledger", required=True, type=Path,
                      action="append", dest="ledgers",
                      help="analyzer ledger.jsonl; repeatable, first wins")
    item.add_argument("--out", required=True, type=Path,
                      help="the new snapshot; its manifest is written "
                           "beside it as <out>.manifest.json")
    item.add_argument(
        "--format-ref", dest="format_ref", default=None,
        help="override the format ref the ledger headers declare (the "
             "consistency check resolves it; sheet J needs "
             "L:c2-cmy8-r0547@53x37)")
    item.add_argument("--include-list-rungs", dest="include_list_rungs",
                      action="store_true", default=True,
                      help="fold certified_list rows too (the default; "
                           "they are counted separately)")
    item.add_argument("--no-list-rungs", dest="include_list_rungs",
                      action="store_false")
    item.add_argument("--dry-run", action="store_true",
                      help="print the manifest and write nothing")


def run(args: Any) -> int:
    try:
        manifest = export_mod.export(
            args.snapshot, args.ledgers, args.out,
            format_ref=args.format_ref,
            include_list_rungs=bool(args.include_list_rungs),
            dry_run=bool(args.dry_run))
    except export_mod.ExportError as error:
        print(f"EXPORT REFUSED: {error}", file=sys.stderr)
        return EXIT_WRONG
    print(json.dumps(ledger_mod.jsonable(manifest), indent=2))
    counts = manifest["counts"]
    print(f"{'DRY RUN — nothing written' if args.dry_run else args.out}: "
          f"{counts['snapshot_certificates']} + {counts['added']} = "
          f"{counts['total_after_export']} certificates "
          f"({counts['skipped_already_certified']} already certified, "
          f"{counts['added_certified_list']} from list rungs)")
    return 0
