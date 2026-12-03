"""One row per declared dpi: what a decode at a wrong scale did.

MEASUREMENT ONLY: reads each derived case's ab-run.json, report.json,
events.jsonl and facts.npz (through the receiver's own snapshot reader)
under scratch/mapping/ab/LABEL/; runs nothing.

    cd <repo>
    PYTHONPATH=src:. env/bin/python \\
        -m measure.scale_tolerance.summarise scale-4f8927dc \\
        [--case k-stage4-100pct-600]

A derived case is a folder `CASE@D` or `CASE@D-force` (run.py).  Its row,
sorted by base case and declared dpi: the declared dpi and its ratio to
the base case's dpi in percent; exit code, status, whether the payload is
the expected one, certificates; placements in all, per level (with the
level's scale, the native ppc over the level's ppc, from CaptureOpen's
`levels_ppc`) and per route; WindowSettled counts by state; the pitch the
survey voted (SurveyDone: the median measured pitch of the components
whose measurement snapped to the voted pitch class) beside the declared
pitch, the native ppc; the median pitch of the placements' native affines
(the mean of the two column norms of the 2 x 2) and its ratio to the
declared pitch; wall and cpu seconds and whether the timeout stopped the
decode.  A derived case named in the label's ladder.json (run.py) or
found as a folder, without ab-run.json, is listed as not run.  When the
receiver wrote no report.json, the case's detail carries the last line
the decode printed to decode.log.  Prints a
plain table and writes scale_tolerance.json (scale_tolerance-CASE.json
with --case) under scratch/mapping/ab/LABEL/.  Exit 0: it gates nothing.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

from holo.receiver import data, snapshot
from measure.mapping_ab import _common
from measure.scale_tolerance import run

#: The events a row reads; every other line of events.jsonl is skipped
#: before it is parsed (a 2400 dpi decode writes hundreds of thousands).
READ_EVENTS = frozenset({"CaptureOpen", "SurveyDone", "SurveyPitchFallback",
                         "WindowSettled"})
_TYPE_HEAD = '{"type": "'


def derived_folders(label: str, base_name: str | None,
                    root: Path = _common.AB_ROOT,
                    ) -> list[tuple[str, float, bool, Path]]:
    """(base case, declared dpi, forced, folder) of every derived case
    under `label`, the folders and the ladder's names alike (a folder may
    not exist), sorted by base case, declared dpi and forced."""
    label_dir = root / label
    if not label_dir.is_dir():
        raise SystemExit(f"no folder {label_dir}")
    names = set(run.read_ladder(label, root)) | {
        folder.name for folder in label_dir.iterdir() if folder.is_dir()}
    found: list[tuple[str, float, bool, Path]] = []
    for name in names:
        parsed = run.parse_derived_name(name)
        folder = label_dir / name
        if parsed is None:
            continue
        if base_name is not None and parsed[0] != base_name:
            continue
        found.append((*parsed, folder))
    return sorted(found, key=lambda item: item[:3])


def _declared_in_argv(argv: list[str], forced: bool) -> list[str]:
    flag = run.FORCE_FLAG if forced else run.DPI_FLAG
    return [argv[index + 1] for index, item in enumerate(argv[:-1])
            if item == flag]


def read_events(path: Path) -> dict[str, Any]:
    """The events a row needs from one decode's events.jsonl."""
    opened: list[dict[str, Any]] = []
    surveys: list[dict[str, Any]] = []
    fallbacks: list[dict[str, Any]] = []
    settled: Counter[str] = Counter()
    with open(path) as stream:
        for line in stream:
            if not line.startswith(_TYPE_HEAD):
                continue
            kind = line[len(_TYPE_HEAD):line.index('"', len(_TYPE_HEAD))]
            if kind not in READ_EVENTS:
                continue
            event = json.loads(line)
            if kind == "CaptureOpen":
                opened.append(event)
            elif kind == "SurveyDone":
                surveys.append(event)
            elif kind == "SurveyPitchFallback":
                fallbacks.append(event)
            else:
                settled[str(event["state"])] += 1
    return {"opened": opened, "surveys": surveys, "fallbacks": fallbacks,
            "settled": dict(sorted(settled.items()))}


def levels_of(capture_open: dict[str, Any]) -> list[dict[str, Any]]:
    """Each level's index, ppc and scale; the last level is the native
    one (the ladder is strictly ascending and ends at native once)."""
    ppcs = [Fraction(value) for value in capture_open["levels_ppc"]]
    native = ppcs[-1]
    return [{"index": index, "ppc": str(ppc), "scale": str(native / ppc)}
            for index, ppc in enumerate(ppcs)]


def survey_pitch(events: dict[str, Any]) -> dict[str, Any]:
    """The pitch the survey voted, in native px per cell, and what it
    rests on.  Without a vote the survey works at the declared pitch and
    no measured number is in the run folder."""
    if len(events["surveys"]) != 1:
        return {"pitch_px": None,
                "source": f"{len(events['surveys'])} SurveyDone events"}
    survey = events["surveys"][0]
    if survey["pitch_class"] is None:
        causes = [str(event["cause"]) for event in events["fallbacks"]]
        return {"pitch_px": None,
                "source": "no vote: " + ("; ".join(causes) or "no regions")}
    regions = survey["regions"]
    if not regions:
        return {"pitch_px": None,
                "source": f"voted {survey['pitch_class']} in, no region"}
    return {"pitch_px": float(regions[0]["pitch_px"]),
            "source": f"voted {survey['pitch_class']} in"}


def affine_pitch_px(placement: data.Placement) -> float:
    """The mean of the two column norms of the native affine's 2 x 2:
    native px per page cell along y and along x."""
    a, b, _, d, e, _ = (float(term) for term in placement.native_affine)
    return 0.5 * (float(np.hypot(a, d)) + float(np.hypot(b, e)))


def placements_of(facts_path: Path) -> list[data.Placement]:
    return [fact for fact in snapshot.read(facts_path)
            if isinstance(fact, data.Placement)]


def _not_run(row: dict[str, Any], why: str) -> dict[str, Any]:
    row.update(run=False, why=why)
    return row


def row_of(base_name: str, declared_dpi: float, forced: bool, folder: Path,
           base_dpi: float) -> dict[str, Any]:
    row: dict[str, Any] = {
        "case": folder.name, "base_case": base_name,
        "declared_dpi": declared_dpi, "forced": forced,
        "ratio_pct": 100.0 * declared_dpi / base_dpi}
    record_path = folder / _common.RUN_RECORD
    if not folder.is_dir():
        return _not_run(row, "no folder")
    if not record_path.is_file():
        return _not_run(row, f"no {_common.RUN_RECORD}")
    record = json.loads(record_path.read_text())
    declared = _declared_in_argv(list(record["argv"]), forced)
    if declared != [run.dpi_token(declared_dpi)]:
        raise ValueError(f"{folder}: the decode declared {declared}, the "
                         f"folder's name {run.dpi_token(declared_dpi)}")
    row.update(
        run=True, exit_code=record["exit_code"], wall_s=record["wall_s"],
        cpu_s=record["cpu_s"], stopped=record["stopped"],
        timed_out=bool(record["stopped"]),
        payload_expected=(record["payload_sha256"] is not None
                          and record["payload_sha256"]
                          == record["expected_payload_sha256"]))
    run_dir = _common.receiver_run_dir(folder)
    if run_dir is None:
        row["missing"] = ["receiver run folder"]
        return row
    missing: list[str] = []
    report_path = run_dir / "report.json"
    if report_path.is_file():
        done = json.loads(report_path.read_text()).get("run_done") or {}
        row.update(status=done.get("status"),
                   certificates=done.get("certified"))
    else:
        missing.append("report.json")
        row["last_log_line"] = last_log_line(folder / "decode.log")
    events_path = run_dir / "events.jsonl"
    levels: list[dict[str, Any]] = []
    if events_path.is_file():
        events = read_events(events_path)
        if len(events["opened"]) != 1:
            raise ValueError(f"{events_path}: {len(events['opened'])} "
                             f"CaptureOpen events; a derived case has one "
                             f"capture")
        levels = levels_of(events["opened"][0])
        native_ppc = Fraction(events["opened"][0]["levels_ppc"][-1])
        row.update(levels=levels, declared_pitch_px=float(native_ppc),
                   survey=survey_pitch(events),
                   windows_settled=events["settled"])
    else:
        missing.append("events.jsonl")
    facts_path = run_dir / snapshot.NAME
    if facts_path.is_file():
        row.update(_placement_columns(placements_of(facts_path), levels,
                                      row.get("declared_pitch_px")))
    else:
        missing.append(snapshot.NAME)
    row["missing"] = missing
    return row


def last_log_line(path: Path) -> str | None:
    """The last line the decode printed: decode.log's last non-empty line
    before the `exit N after ...` line mapping_ab's loop appends."""
    if not path.is_file():
        return None
    lines = [line for line in path.read_text(errors="replace").splitlines()
             if line.strip()]
    if lines and lines[-1].startswith("exit "):
        lines.pop()
    return lines[-1] if lines else None


def _placement_columns(placements: list[data.Placement],
                       levels: list[dict[str, Any]],
                       declared_pitch_px: float | None) -> dict[str, Any]:
    per_level = Counter(int(place.level_index) for place in placements)
    per_route = Counter(str(place.route) for place in placements)
    pitches = [affine_pitch_px(place) for place in placements]
    median = float(np.median(pitches)) if pitches else None
    return {
        "placements": len(placements),
        "placements_per_level": [
            {"index": level["index"], "scale": level["scale"],
             "placements": per_level.get(level["index"], 0)}
            for level in levels],
        "placements_per_route": dict(sorted(per_route.items())),
        "affine_pitch_px_median": median,
        "affine_over_declared": (median / declared_pitch_px
                                 if median is not None
                                 and declared_pitch_px else None)}


def summarise(label: str, base_name: str | None,
              root: Path = _common.AB_ROOT,
              cases: tuple[dict[str, Any], ...] | None = None,
              ) -> list[dict[str, Any]]:
    known = {case["name"]: case for case in (
        cases if cases is not None else _common.load_cases())}
    if base_name is not None:
        _common.select(tuple(known.values()), [base_name])
    rows: list[dict[str, Any]] = []
    for base, declared_dpi, forced, folder in derived_folders(
            label, base_name, root):
        if base not in known:
            raise SystemExit(f"{folder}: no case {base} in the case list")
        base_dpi = float(known[base]["captures"][0]["dpi"])
        rows.append(row_of(base, declared_dpi, forced, folder, base_dpi))
    return rows


def _number(value: float | None, spec: str) -> str:
    return "-" if value is None else format(value, spec)


HEADER = (f"{'case':<34} {'dpi':>7} {'% base':>7} {'exit':>4} "
          f"{'status':<9} {'payload':<8} {'certs':>5} {'places':>6} "
          f"{'survey px':>9} {'decl px':>8} {'affine px':>9} "
          f"{'aff/decl':>8} {'wall s':>7} {'cpu s':>7} stopped")


def _row_line(row: dict[str, Any]) -> str:
    head = (f"{row['case']:<34} {run.dpi_token(row['declared_dpi']):>7} "
            f"{row['ratio_pct']:>7.2f}")
    if not row["run"]:
        return f"{head} not run ({row['why']})"
    survey = row.get("survey") or {}
    payload = "expected" if row["payload_expected"] else "no"
    return (f"{head} {row['exit_code']:>4} {str(row.get('status')):<9} "
            f"{payload:<8} {str(row.get('certificates', '-')):>5} "
            f"{str(row.get('placements', '-')):>6} "
            f"{_number(survey.get('pitch_px'), '.4f'):>9} "
            f"{_number(row.get('declared_pitch_px'), '.4f'):>8} "
            f"{_number(row.get('affine_pitch_px_median'), '.4f'):>9} "
            f"{_number(row.get('affine_over_declared'), '.5f'):>8} "
            f"{_number(row['wall_s'], '.1f'):>7} "
            f"{_number(row['cpu_s'], '.1f'):>7} "
            f"{'yes' if row['timed_out'] else 'no'}")


def _detail_lines(row: dict[str, Any]) -> list[str]:
    if not row["run"]:
        return []
    lines: list[str] = []
    if "placements_per_level" in row:
        lines.append("  levels: " + ", ".join(
            f"{level['index']} (scale {level['scale']}) "
            f"{level['placements']}"
            for level in row["placements_per_level"]))
        lines.append("  routes: " + (", ".join(
            f"{route} {count}" for route, count
            in row["placements_per_route"].items()) or "none"))
    if "windows_settled" in row:
        lines.append("  windows settled: " + (", ".join(
            f"{state} {count}" for state, count
            in row["windows_settled"].items()) or "none"))
        lines.append(f"  survey: {row['survey']['source']}")
    if row["stopped"]:
        lines.append(f"  {row['stopped']}")
    if row.get("missing"):
        lines.append(f"  missing: {', '.join(row['missing'])}")
    if row.get("last_log_line"):
        lines.append(f"  last line of decode.log: {row['last_log_line']}")
    return lines


def table(label: str, rows: list[dict[str, Any]]) -> str:
    lines = [f"label {label}", "", HEADER]
    lines += [_row_line(row) for row in rows]
    for row in rows:
        detail = _detail_lines(row)
        if detail:
            lines += ["", f"== {row['case']}", *detail]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m measure.scale_tolerance.summarise")
    parser.add_argument("label")
    parser.add_argument("--case", default=None)
    parser.add_argument("--root", type=Path, default=_common.AB_ROOT)
    args = parser.parse_args(argv)
    rows = summarise(args.label, args.case, args.root)
    text = table(args.label, rows)
    name = ("scale_tolerance.json" if args.case is None
            else f"scale_tolerance-{args.case}.json")
    out = args.root / args.label / name
    out.write_text(json.dumps({"label": args.label, "case": args.case,
                               "rows": rows}, indent=1) + "\n")
    print(text, end="")
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
