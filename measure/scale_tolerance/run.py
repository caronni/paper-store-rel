"""Decode one case's capture at a ladder of declared scan resolutions.

MEASUREMENT ONLY: runs the receiver of an exported tree on the owner's
capture (read-only) through measure/mapping_ab's own decode loop, and
writes nothing outside scratch/mapping/ab/.

    cd <repo>
    PYTHONPATH=src:. env/bin/python \\
        -m measure.scale_tolerance.run decode \\
        --tree scratch/mapping/ab/trees/4f8927dc --label scale-4f8927dc \\
        --case k-stage4-100pct-600 --dpi 600 597 594

For each declared dpi D it derives a case from CASE (a case of
measure/mapping_ab/cases.json with exactly one capture): the same
capture, sha256, arguments and expected payload, the capture's dpi
replaced by D, and the name `CASE@D` (D a whole number, or the shortest
decimal that reads back as the same float, so 594 or 594.5).  With
`--force` the flag is `--dpi-force` in place of `--dpi` (the survey then
takes the declared pitch and votes none) and the name is `CASE@D-force`.
The derived cases run through mapping_ab's loop: its lock
(scratch/mapping/ab/.lock), its check that no other decode or analyzer
pass is running, its run record (ab-run.json) and its folders
scratch/mapping/ab/LABEL/CASE@D/.  A decode longer than `--timeout-min`
gets SIGINT and the receiver writes what it has.  The default is 6
minutes at eight workers and grows as the workers shrink (48 at one
worker), since a one-worker decode of the stage-4 K page takes 364 to
373 s when it closes.  Before the loop starts, the requested names are
added to scratch/mapping/ab/LABEL/ladder.json, so the summary lists a
declared dpi as not run even when the loop stopped before its folder.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path
from typing import Any

from measure.mapping_ab import _common
from measure.mapping_ab import run as ab_run

#: A declared dpi too far off may never close; 6 minutes at eight
#: workers is ten times the stage-4 K page's 35 s.  default_timeout_min
#: scales it to the worker count.
DEFAULT_TIMEOUT_MIN = 6.0
#: Under scratch/mapping/ab/LABEL/: every derived name `decode` was asked
#: for under the label, sorted.
LADDER_NAME = "ladder.json"
#: Between the base case's name and the declared dpi in a derived name.
SEPARATOR = "@"
#: Ends the name of a derived case run with `--dpi-force`.
FORCE_SUFFIX = "-force"
DPI_FLAG = "--dpi"
FORCE_FLAG = "--dpi-force"


def default_timeout_min(workers: int) -> float:
    """6 minutes at eight workers, in proportion to fewer or more."""
    return DEFAULT_TIMEOUT_MIN * ab_run.WORKERS / workers


def dpi_token(declared_dpi: float) -> str:
    """The declared dpi as a folder name writes it: a whole number without
    a point, else the shortest decimal that reads back as the same float."""
    if not math.isfinite(declared_dpi) or declared_dpi <= 0:
        raise SystemExit(f"declared dpi {declared_dpi}: finite and above 0")
    if float(declared_dpi).is_integer():
        return str(int(declared_dpi))
    return repr(float(declared_dpi))


def derived_name(base_name: str, declared_dpi: float, forced: bool) -> str:
    return (f"{base_name}{SEPARATOR}{dpi_token(declared_dpi)}"
            f"{FORCE_SUFFIX if forced else ''}")


def parse_derived_name(name: str) -> tuple[str, float, bool] | None:
    """(base case, declared dpi, forced) of a derived case's name; None for
    any other folder name."""
    if name.count(SEPARATOR) != 1:
        return None
    base_name, token = name.split(SEPARATOR)
    forced = token.endswith(FORCE_SUFFIX)
    if forced:
        token = token[:-len(FORCE_SUFFIX)]
    try:
        declared_dpi = float(token)
    except ValueError:
        return None
    if not math.isfinite(declared_dpi) or declared_dpi <= 0 or dpi_token(
            declared_dpi) != token or not base_name:
        return None
    return base_name, declared_dpi, forced


def derive_case(base: dict[str, Any], declared_dpi: float,
                forced: bool) -> dict[str, Any]:
    """`base` with its one capture declared at `declared_dpi`."""
    if len(base["captures"]) != 1:
        raise SystemExit(f"case {base['name']} has {len(base['captures'])} "
                         f"captures; a ladder of declared dpi takes a case "
                         f"with exactly one")
    if SEPARATOR in base["name"]:
        raise SystemExit(f"case {base['name']}: its name holds "
                         f"{SEPARATOR!r}, which a derived name reserves")
    if base["dpi_flag"] != DPI_FLAG:
        raise SystemExit(f"case {base['name']} declares with "
                         f"{base['dpi_flag']}, not {DPI_FLAG}")
    case = copy.deepcopy(base)
    token = dpi_token(declared_dpi)
    case["name"] = derived_name(base["name"], declared_dpi, forced)
    case["captures"][0]["dpi"] = token
    case["dpi_flag"] = FORCE_FLAG if forced else DPI_FLAG
    return case


def derive_cases(base: dict[str, Any], declared_dpis: list[float],
                 forced: bool) -> tuple[dict[str, Any], ...]:
    cases = tuple(derive_case(base, declared_dpi, forced)
                  for declared_dpi in declared_dpis)
    names = [case["name"] for case in cases]
    if len(set(names)) != len(names):
        raise SystemExit(f"a declared dpi appears twice: {', '.join(names)}")
    return cases


def ladder_path(label: str, root: Path = _common.AB_ROOT) -> Path:
    return root / label / LADDER_NAME


def read_ladder(label: str, root: Path = _common.AB_ROOT) -> list[str]:
    path = ladder_path(label, root)
    return list(json.loads(path.read_text())) if path.is_file() else []


def record_ladder(label: str, cases: tuple[dict[str, Any], ...],
                  root: Path = _common.AB_ROOT) -> None:
    """Adds the derived names to the label's ladder.json."""
    names = sorted(set(read_ladder(label, root))
                   | {case["name"] for case in cases})
    path = ladder_path(label, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(names, indent=1) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m measure.scale_tolerance.run")
    sub = parser.add_subparsers(dest="command", required=True)
    decode = sub.add_parser("decode", help="decode one case's capture at "
                            "each declared dpi with a tree")
    decode.add_argument("--tree", type=Path, required=True)
    decode.add_argument("--label", required=True)
    decode.add_argument("--case", required=True)
    decode.add_argument("--dpi", type=float, nargs="+", required=True,
                        dest="dpis")
    decode.add_argument("--force", action="store_true",
                        help="declare with --dpi-force: the survey votes "
                        "no pitch and takes the declared one")
    decode.add_argument("--timeout-min", type=float, default=None,
                        help="default 6 at eight workers, 48 at one")
    decode.add_argument("--workers", type=int, default=ab_run.WORKERS,
                        help="1 is the receiver's deterministic run")
    args = parser.parse_args(argv)
    ab_run.check_label(args.label)
    if args.workers < 1:
        raise SystemExit(f"--workers {args.workers}: at least 1")
    base = _common.select(_common.load_cases(), [args.case])[0]
    cases = derive_cases(base, list(args.dpis), args.force)
    timeout_min = (default_timeout_min(args.workers)
                   if args.timeout_min is None else args.timeout_min)
    record_ladder(args.label, cases, _common.AB_ROOT)
    return ab_run.decode_case_list(args.tree, args.label, cases,
                                   timeout_min, args.workers)


if __name__ == "__main__":
    raise SystemExit(main())
