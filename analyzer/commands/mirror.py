"""`analyzer mirror`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import ledger as ledger_mod
from .. import mirror as mirror_mod

SUMMARY = "rebuild a run dir's rasters on local disk from the TIFFs"


def arguments(item: Any) -> None:
    item.add_argument("--src-run-dir", dest="src_run_dir", required=True,
                      type=Path,
                      help="the finished run dir whose rasters are "
                           "unreachable or slow (a network mount)")
    item.add_argument("--out", required=True, type=Path,
                      help="the local run dir to build")
    item.add_argument("--tiff-dir", dest="tiff_dir", type=Path,
                      default=None,
                      help="look the argv basenames up in this directory "
                           "instead of where argv says")
    item.add_argument(
        "--format-ref", dest="format_ref", default=None,
        help="replace the format id the run's RunOpen declares "
             "(pitch and family drive the level ladder)")


def run(args: Any) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        result = mirror_mod.mirror(args.src_run_dir, out,
                                   format_ref=args.format_ref,
                                   tiff_dir=args.tiff_dir)
    except mirror_mod.MirrorError as error:
        print(f"MIRROR REFUSED: {error}", file=sys.stderr)
        return 1
    (out / "mirror.json").write_text(
        json.dumps(ledger_mod.jsonable(result), indent=2), "utf-8")
    print(json.dumps(ledger_mod.jsonable(result), indent=2))
    return 0
