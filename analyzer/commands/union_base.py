"""`analyzer union-base`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import unionbase as unionbase_mod

SUMMARY = "a run dir sharing another's rasters, with new facts"


def arguments(item: Any) -> None:
    item.add_argument("--run-dir", required=True, type=Path,
                      help="the base run dir whose rasters, report, "
                           "events and argv are borrowed")
    item.add_argument("--facts", required=True, type=Path,
                      help="the facts.npz the new dir uses (an "
                           "`export-facts` output); SYMLINKED, not copied")
    item.add_argument("--out", required=True, type=Path,
                      help="the new run dir to build")
    item.add_argument("--no-verify-facts", dest="verify_facts",
                      action="store_false", default=True,
                      help="skip reading the snapshot to check its capture "
                           "ids against the base run's (it costs 6-12 GB "
                           "of RSS; the check is what keeps a pose from "
                           "being applied to another capture's pixels)")


def run(args: Any) -> int:
    try:
        record = unionbase_mod.build(args.run_dir, args.facts, args.out,
                                     verify_facts=bool(args.verify_facts))
    except unionbase_mod.UnionBaseError as error:
        print(f"UNION BASE REFUSED: {error}", file=sys.stderr)
        return 1
    print(json.dumps(record, indent=2, sort_keys=True))
    print(f"{args.out}: {len(record['symlinked'])} symlink(s), facts -> "
          f"{record['facts']}")
    return 0
