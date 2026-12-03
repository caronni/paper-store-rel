"""`analyzer plane-view-decode`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import planeview

SUMMARY = "the production K receiver, over emitted plane captures"


def arguments(item: Any) -> None:
    item.add_argument("scans", nargs="+", type=Path,
                      help="the -plane-<S>.tiff captures")
    item.add_argument("--dpi", action="append", type=float,
                      default=[], required=True,
                      help="one per scan, in order")
    item.add_argument("--format", dest="format_ref", required=True,
                      help="the SOURCE cmy8 format id, e.g. "
                           "L:c2-cmy8-r0850-p120-x1@3392x2368")
    item.add_argument("--plane", default="C",
                      choices=("C", "M", "Y"),
                      help="which stream the captures hold")
    item.add_argument("--out", required=True, type=Path,
                      help="holo3 --out (never written: --no-close)")
    item.add_argument("--run-dir", dest="run_dir", required=True,
                      type=Path, help="holo3 --run-dir base")
    item.add_argument("--workers", type=int, default=1)
    item.add_argument("--diag", type=int, default=None,
                      metavar="PORT")
    item.add_argument("--manifest", type=Path, default=None,
                      help="write the row/seam/argv record here")
    item.add_argument("--dry-run", action="store_true",
                      help="build the row and the command line, "
                           "verify the seams, run nothing")
    item.add_argument("--holo3-option", dest="extra", default=[],
                      action="append", metavar="TOKEN",
                      help="extra holo3 decode token, repeatable")


def run(args: Any) -> int:
    try:
        decode_plan = planeview.plan(
            args.format_ref, args.plane, args.scans, args.dpi,
            out=args.out, run_dir=args.run_dir, workers=args.workers,
            diag_port=args.diag, extra=args.extra)
    except (planeview.PlaneRowError, ValueError) as error:
        print(f"PLANE VIEW REFUSED: {error}", file=sys.stderr)
        return 1
    try:
        seams = planeview.verify_seams()
    except planeview.SeamError as error:
        print(f"SEAM CHECK FAILED: {error}", file=sys.stderr)
        return 1
    print(f"plane-view row  {decode_plan.plane_ref}")
    print(f"source row      {decode_plan.source_ref}")
    for seam in seams:
        print(f"  seam ok       {seam}")
    print("  holo3 " + " ".join(decode_plan.argv))
    if args.dry_run:
        if args.manifest is not None:
            Path(args.manifest).parent.mkdir(parents=True, exist_ok=True)
            Path(args.manifest).write_text(json.dumps({
                "plane_view_ref": decode_plan.plane_ref,
                "source_ref": decode_plan.source_ref,
                "stream_id": args.plane,
                "argv": list(decode_plan.argv),
                "row": decode_plan.row_report,
                "seams": list(seams),
            }, indent=2, sort_keys=True), "utf-8")
        return 0
    code = planeview.run(
        args.format_ref, args.plane, args.scans, args.dpi, out=args.out,
        run_dir=args.run_dir, workers=args.workers, diag_port=args.diag,
        extra=args.extra, manifest=args.manifest)
    if code == planeview.EXPECTED_NO_CLOSE_CODE:
        # holo3 says NOT RECOVERED because the close is deferred by
        # construction (--no-close); the certificates are in the run dir.
        print("plane view finished with the close deferred (holo3 exit "
              f"{code}); read the certificates from the run dir")
        return 0
    return code
