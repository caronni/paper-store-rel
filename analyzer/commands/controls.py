"""`analyzer controls`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import controls as controls_mod
from .. import ledger as ledger_mod
from ._shared import (_census, _config, _list, _load, _out_dir, _targets,
                      common, knob_door)

SUMMARY = "null arm, frame null, positive control, parity sample"


def arguments(item: Any) -> None:
    common(item)
    knob_door(item)
    item.add_argument("--parity", type=int, default=100)
    item.add_argument("--null", type=int, default=5)
    item.add_argument("--frame-null", type=int, default=3)
    item.add_argument("--withhold-run-mints", action="store_true")
    item.add_argument("--withhold-keys", type=Path, default=None)
    item.add_argument("--withhold-source", default=None)
    item.add_argument(
        "--holdout-stratified", default=None, metavar="SPEC",
        help="Q1.7: withhold production certificates by (stream, source), "
             "e.g. 'Y:tiles/planek150=60,C:tiles/local150=20'; one pass, "
             "no cascade, recovered fraction per (stream, source, band)")
    item.add_argument("--arms", default=None)
    item.add_argument("--rules", default=None)
    item.add_argument("--rungs", default=None)
    item.add_argument(
        "--targets", default=None, metavar="SPEC",
        help="W8 B3: restrict the census population the controls draw "
             "from, in `read`/`ladder`'s own target grammar ('list FILE', "
             "'band:dead', 'stream:C', 'open-after LEDGER').  NOTE that "
             "every control draws its donors from PRODUCTION CERTIFICATES "
             "(`null_arm` and `frame_null` shift a certified tile's "
             "pixels or frame; `parity_sample` re-derives certificates), "
             "so a residue spec — or a list of open rows — leaves them "
             "nothing to draw and they refuse.  Name certified rows of "
             "the regime you want controlled.")


def run(args: Any) -> int:
    run = _load(args)
    rows = _census(run, args)
    if getattr(args, "targets", None):
        rows = _targets(rows, str(args.targets))
    config = _config(args)
    out = _out_dir(args)
    report: dict[str, Any] = {}

    certified = [row for row in rows if row.certified_by_production]
    if args.parity:
        report["parity"] = controls_mod.parity_sample(
            run, rows, config, n_per_stream=int(args.parity))
    if args.null:
        keys = [row.key for row in controls_mod.stratified_sample(
            certified, max(1, int(args.null) // 3), config.seed)]
        report["null_arm"] = controls_mod.null_arm(run, keys, config)
    if args.frame_null:
        keys = [row.key for row in controls_mod.stratified_sample(
            certified, max(1, int(args.frame_null) // 3), config.seed)]
        report["frame_null"] = controls_mod.frame_null(run, keys, config)
    if getattr(args, "holdout_stratified", None):
        report["stratified_holdout"] = controls_mod.stratified_holdout(
            run, rows, args.holdout_stratified, config)
    if args.withhold_run_mints or args.withhold_keys or args.withhold_source:
        withheld = controls_mod.withheld_keys(
            run, run_mints=bool(args.withhold_run_mints),
            keys_file=args.withhold_keys,
            sources=_list(args.withhold_source, ()))
        report["positive_control"] = controls_mod.positive_control(
            run, withheld, config, census_rows=rows)
    (out / "controls.json").write_text(
        json.dumps(ledger_mod.jsonable(report), indent=2, sort_keys=True),
        "utf-8")
    print(json.dumps(ledger_mod.jsonable(report), indent=2, sort_keys=True))
    failures = [name for name, body in report.items()
                if isinstance(body, dict) and body.get("passes") is False]
    if failures:
        print(f"CONTROLS FAILED: {failures}", file=sys.stderr)
        return 1
    return 0
