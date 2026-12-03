"""Compare two labels' decodes case by case.

MEASUREMENT ONLY: reads each side's ab-run.json, report.json,
events.jsonl and facts.npz (through the receiver's own snapshot reader);
runs nothing.

    cd <repo>
    PYTHONPATH=src:. env/bin/python -m measure.mapping_ab.compare \\
        base-29017a2f after-XXXXXXXX [--case NAME ...]

Per case: first the setup, from the two ab-run.json files (the decode's
arguments with argv[0] dropped and the case folder replaced by
`<case>`, the captures' sha256, the Python version, the HOLO3_*
variables removed); then status and payload; certificates only on one
side, and on both with different bits; placements (keyed by window) only
on one side, those whose address (page, turn, page origin) differs, and
for the rest the largest difference of the native affine as a
displacement in native pixels at the centres of the window's four corner
cells, also per route, with the windows whose route or cells differ; the
page fields (PlaneField) per (page, plane); the scheduler's jobs per
plugin; cpu and wall.  The case's outcome: SETUP DIFFERS when the two
decodes were not run the same way; else SAME DECODE when status,
payload, certificate keys and bits and placement addresses all agree,
else DIFFERENT with what differs.  Writes compare.json and compare.txt
under scratch/mapping/ab/compare/<A>__<B>/ and prints the table.  Exit 0
whether or not the sides agree: it measures, it does not gate.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from holo.receiver import data, snapshot
from holo.receiver.lib.geometry import apply_affine
from holo.receiver.lib.page_map import CellFrame
from measure.mapping_ab import _common

CertKey = tuple[int, int, int, str]
WindowId = tuple[Any, ...]
FieldKey = tuple[int, int]

#: How many window ids the plain table prints per kind.
LISTED_WINDOWS = 20
#: Stands in the normalised argv for the label's own case folder.
CASE_PLACEHOLDER = "<case>"


def _window_key(window_id: Any) -> WindowId:
    capture, level, region, extent = window_id
    return (str(capture), int(level), int(region),
            tuple(int(value) for value in extent))


def load_side(folder: Path) -> dict[str, Any]:
    """One side of one case, as plain values; `missing` names what is not
    there instead of raising."""
    side: dict[str, Any] = {"folder": str(folder)}
    record_path = folder / _common.RUN_RECORD
    if not record_path.is_file():
        side["missing"] = f"no {_common.RUN_RECORD}"
        return side
    record = json.loads(record_path.read_text())
    side["record"] = record
    run_dir = _common.receiver_run_dir(folder)
    if run_dir is None or not (run_dir / "report.json").is_file():
        side["missing"] = "no report.json"
        return side
    report = json.loads((run_dir / "report.json").read_text())
    done = report.get("run_done") or {}
    plugins = report.get("scheduler", {}).get("plugins", [])
    side.update(
        status=done.get("status"), certified=done.get("certified"),
        payload_sha256=done.get("payload_sha256"),
        n_bytes=done.get("n_bytes"),
        plane_certs=report.get("plane_certs"),
        contradictions=report.get("contradictions"),
        jobs={row["plugin"]: int(row["jobs"]) for row in plugins},
        job_cpu_s=round(sum(float(row["cpu_s"]) for row in plugins), 1),
        wall_s=record.get("wall_s"), cpu_s=record.get("cpu_s"),
        exit_code=record.get("exit_code"), stopped=record.get("stopped"),
        commit=record.get("commit"))
    facts_path = run_dir / snapshot.NAME
    if not facts_path.is_file():
        side["missing"] = f"no {snapshot.NAME}"
        return side
    certificates: dict[CertKey, data.Certificate] = {}
    placements: dict[WindowId, data.Placement] = {}
    fields: dict[FieldKey, data.PlaneField] = {}
    for fact in snapshot.read(facts_path):
        if isinstance(fact, data.Certificate):
            certificates[(int(fact.page), int(fact.ty), int(fact.tx),
                          str(fact.stream_id))] = fact
        elif isinstance(fact, data.Placement):
            placements[_window_key(fact.window_id)] = fact
        elif isinstance(fact, data.PlaneField):
            fields[(int(fact.page), int(fact.plane))] = fact
    side["certificates"] = certificates
    side["placements"] = placements
    side["fields"] = fields
    return side


def _capture_sha256s(record: dict[str, Any],
                     run_dir: Path | None) -> list[str] | None:
    """The captures' sha256 in argv order: from the run record; a record
    written before it kept them (2026-11-14) falls back to the decode's
    own CaptureOpen events."""
    if "captures" in record:
        return [str(capture["sha256"]) for capture in record["captures"]]
    events = run_dir / "events.jsonl" if run_dir is not None else None
    if events is None or not events.is_file():
        return None
    opened: list[tuple[int, str]] = []
    with open(events) as stream:
        for line in stream:
            if '"CaptureOpen"' not in line:
                continue
            event = json.loads(line)
            if event.get("type") == "CaptureOpen":
                opened.append((int(event["ordinal"]), str(event["capture"])))
    return [sha for _ordinal, sha in sorted(opened)]


def normalised_argv(argv: list[str]) -> list[str]:
    """argv without argv[0], with the case folder (the parent of the
    --run-dir value) replaced by a placeholder."""
    rest = [str(item) for item in argv[1:]]
    if "--run-dir" not in rest or rest.index("--run-dir") + 1 >= len(rest):
        return rest
    folder = str(Path(rest[rest.index("--run-dir") + 1]).parent)
    return [item.replace(folder, CASE_PLACEHOLDER) for item in rest]


def setup_of(folder: Path) -> dict[str, Any] | None:
    """What must agree for two decodes to be the same case, from the
    folder's ab-run.json; None without one."""
    record_path = folder / _common.RUN_RECORD
    if not record_path.is_file():
        return None
    record = json.loads(record_path.read_text())
    return {"argv": normalised_argv(list(record.get("argv", ()))),
            "capture_sha256": _capture_sha256s(
                record, _common.receiver_run_dir(folder)),
            "python": record.get("python"),
            "HOLO3_removed": (record.get("env") or {}).get("HOLO3_removed")}


def setup_differs(a: dict[str, Any] | None,
                  b: dict[str, Any] | None) -> list[str]:
    """The names of the setup items that differ (empty when either side
    has no record: that side is MISSING)."""
    if a is None or b is None:
        return []
    return [name for name in a if a[name] != b[name]]


def _address(placement: data.Placement) -> tuple[int, int, tuple[int, int]]:
    return (int(placement.page), int(placement.rot_k),
            (int(placement.page_origin_yx[0]),
             int(placement.page_origin_yx[1])))


def corner_page_cells(placement: data.Placement) -> np.ndarray:
    """The page cells of the window's four corner cells, by edge at their
    centres (index + 0.5), the convention of the native affine."""
    extent = _window_key(placement.window_id)[3]
    shape = (extent[2] - extent[0], extent[3] - extent[1])
    corners = np.asarray([[0, 0], [0, shape[1] - 1], [shape[0] - 1, 0],
                          [shape[0] - 1, shape[1] - 1]], np.int64)
    frame = CellFrame.window_cells(placement.rot_k, shape,
                                   placement.page_origin_yx)
    return frame.page_cells_of(corners).astype(np.float64) + 0.5


def affine_shift_px(a: data.Placement, b: data.Placement) -> float:
    """The largest distance, in native pixels, between where the two native
    affines put the window's four corner cells (same address assumed).

    Taken as the affine of the term-wise difference applied to the cells,
    not as the difference of the two applied affines: two terms a few
    units in the last place apart subtract exactly, while two finished
    points near 1e3 px would round a 1e-14 px move to zero."""
    cells = corner_page_cells(a)
    delta = tuple(float(left) - float(right) for left, right
                  in zip(a.native_affine, b.native_affine))
    dy, dx = apply_affine(delta, cells[:, 0], cells[:, 1])
    return float(np.max(np.hypot(np.asarray(dy), np.asarray(dx))))


def _bits_equal(a: data.Certificate, b: data.Certificate) -> bool:
    left = np.asarray(a.user_bits)
    right = np.asarray(b.user_bits)
    return left.shape == right.shape and bool(np.array_equal(left, right))


def _place_route(wid: WindowId, place_a: dict[WindowId, data.Placement],
                 place_b: dict[WindowId, data.Placement]) -> str:
    route_a, route_b = place_a[wid].route, place_b[wid].route
    return route_a if route_a == route_b else f"{route_a}->{route_b}"


def compare_fields(fields_a: dict[FieldKey, data.PlaneField],
                   fields_b: dict[FieldKey, data.PlaneField],
                   ) -> dict[str, Any]:
    """Each (page, plane) both sides hold: the largest term-wise
    difference of delta_dots_xy in printed dots, and whether it is
    bit-identical; the keys on one side only."""
    both = sorted(set(fields_a) & set(fields_b))
    rows: list[dict[str, Any]] = []
    for key in both:
        left = np.asarray(fields_a[key].delta_dots_xy, np.float64)
        right = np.asarray(fields_b[key].delta_dots_xy, np.float64)
        row: dict[str, Any] = {"page": key[0], "plane": key[1]}
        if left.shape != right.shape:
            row.update(shape=[list(left.shape), list(right.shape)],
                       identical=False, max_diff_dots=None)
        else:
            row.update(identical=left.tobytes() == right.tobytes(),
                       max_diff_dots=float(np.nanmax(np.abs(left - right)))
                       if left.size else 0.0)
        rows.append(row)
    diffs = [row["max_diff_dots"] for row in rows
             if row["max_diff_dots"] is not None]
    return {"n": [len(fields_a), len(fields_b)], "both": len(both),
            "identical": sum(1 for row in rows if row["identical"]),
            "max_diff_dots": max(diffs) if diffs else 0.0,
            "rows": rows,
            "only_a": [list(key) for key in sorted(set(fields_a)
                                                   - set(fields_b))],
            "only_b": [list(key) for key in sorted(set(fields_b)
                                                   - set(fields_a))]}


def compare_case(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    setup_a = setup_of(Path(a["folder"]))
    setup_b = setup_of(Path(b["folder"]))
    out["setup"] = {"a": setup_a, "b": setup_b,
                    "differs": setup_differs(setup_a, setup_b)}
    if "missing" in a or "missing" in b:
        out["outcome"] = "MISSING"
        out["differs"] = [f"A: {a.get('missing', 'ok')}",
                          f"B: {b.get('missing', 'ok')}"]
        return out
    differs: list[str] = []
    for name in ("status", "payload_sha256"):
        out[name] = [a[name], b[name]]
        if a[name] != b[name]:
            differs.append(f"{name} {a[name]} vs {b[name]}")
    for name in ("certified", "n_bytes", "plane_certs", "contradictions",
                 "exit_code", "stopped", "commit", "wall_s", "cpu_s",
                 "job_cpu_s"):
        out[name] = [a[name], b[name]]
    certs_a, certs_b = a["certificates"], b["certificates"]
    only_a = sorted(set(certs_a) - set(certs_b))
    only_b = sorted(set(certs_b) - set(certs_a))
    both = sorted(set(certs_a) & set(certs_b))
    bits = [key for key in both if not _bits_equal(certs_a[key],
                                                   certs_b[key])]
    source = [key for key in both
              if certs_a[key].source != certs_b[key].source]
    out["certificates"] = {
        "n": [len(certs_a), len(certs_b)], "only_a": only_a,
        "only_b": only_b, "bits_differ": bits,
        "source_differs": len(source)}
    if only_a or only_b:
        differs.append(f"certificates only in A {len(only_a)}, "
                       f"only in B {len(only_b)}")
    if bits:
        differs.append(f"certificates with different bits {len(bits)}")
    place_a, place_b = a["placements"], b["placements"]
    p_only_a = sorted(set(place_a) - set(place_b))
    p_only_b = sorted(set(place_b) - set(place_a))
    p_both = sorted(set(place_a) & set(place_b))
    moved = [wid for wid in p_both
             if _address(place_a[wid]) != _address(place_b[wid])]
    same = [wid for wid in p_both if wid not in set(moved)]
    shifts = {wid: affine_shift_px(place_a[wid], place_b[wid])
              for wid in same}
    identical = sum(1 for wid in same if tuple(place_a[wid].native_affine)
                    == tuple(place_b[wid].native_affine))
    worst = max(shifts, key=lambda wid: shifts[wid]) if shifts else None
    if worst is not None and shifts[worst] == 0.0:
        worst = None
    by_route: dict[str, dict[str, Any]] = {}
    for wid in same:
        row = by_route.setdefault(
            _place_route(wid, place_a, place_b),
            {"shared": 0, "affine_identical": 0, "max_shift_px": 0.0})
        row["shared"] += 1
        row["affine_identical"] += int(tuple(place_a[wid].native_affine)
                                       == tuple(place_b[wid].native_affine))
        row["max_shift_px"] = max(row["max_shift_px"], shifts[wid])
    out["placements"] = {
        "n": [len(place_a), len(place_b)],
        "only_a": [list(map(str, wid)) for wid in p_only_a],
        "only_b": [list(map(str, wid)) for wid in p_only_b],
        "address_differs": [
            {"window": list(map(str, wid)),
             "a": list(map(str, _address(place_a[wid]))),
             "b": list(map(str, _address(place_b[wid])))} for wid in moved],
        "same_address": len(same),
        "affine_identical": identical,
        "max_shift_px": shifts[worst] if worst is not None else 0.0,
        "max_shift_window": (list(map(str, worst)) if worst is not None
                             else None),
        "route_differs": [
            {"window": list(map(str, wid)), "a": place_a[wid].route,
             "b": place_b[wid].route} for wid in same
            if place_a[wid].route != place_b[wid].route],
        "cells_differ": [
            list(map(str, wid)) for wid in same if not np.array_equal(
                place_a[wid].local_cells_yx, place_b[wid].local_cells_yx)],
        "by_route": dict(sorted(by_route.items())),
    }
    out["fields"] = compare_fields(a["fields"], b["fields"])
    if p_only_a or p_only_b:
        differs.append(f"placements only in A {len(p_only_a)}, "
                       f"only in B {len(p_only_b)}")
    if moved:
        differs.append(f"placements at another address {len(moved)}")
    plugins = sorted(set(a["jobs"]) | set(b["jobs"]))
    out["jobs"] = {name: [a["jobs"].get(name, 0), b["jobs"].get(name, 0)]
                   for name in plugins}
    out["differs"] = differs
    if out["setup"]["differs"]:
        out["outcome"] = "SETUP DIFFERS"
    else:
        out["outcome"] = "DIFFERENT" if differs else "SAME DECODE"
    return out


def _fields_note(fields: dict[str, Any]) -> str:
    if not fields["n"][0] and not fields["n"][1]:
        return "no page fields"
    note = (f"page fields {fields['both']} on both "
            f"({fields['identical']} bit-identical, largest delta "
            f"difference {fields['max_diff_dots']:.3g} dots)")
    if fields["only_a"] or fields["only_b"]:
        note += (f", only in A {fields['only_a']}, only in B "
                 f"{fields['only_b']}")
    return note


def _line(name: str, result: dict[str, Any]) -> str:
    if result["outcome"] == "MISSING":
        return f"{name}: MISSING ({'; '.join(result['differs'])})"
    places = result["placements"]
    tail = (f"largest native-affine shift {places['max_shift_px']:.3g} px "
            f"over {places['same_address']} placements "
            f"({places['affine_identical']} bit-identical)")
    if places["route_differs"] or places["cells_differ"]:
        tail = (f"route differs {len(places['route_differs'])}, cells "
                f"differ {len(places['cells_differ'])}; {tail}")
    tail += f"; {_fields_note(result['fields'])}"
    head = result["outcome"]
    if result["outcome"] == "SETUP DIFFERS":
        head += f" ({', '.join(result['setup']['differs'])})"
    if result["differs"]:
        head += f": {'; '.join(result['differs'])}"
    return f"{name}: {head}; {tail}"


def table(label_a: str, label_b: str,
          results: dict[str, dict[str, Any]]) -> str:
    lines = [f"A = {label_a}", f"B = {label_b}", ""]
    for name, result in results.items():
        lines.append(_line(name, result))
    for name, result in results.items():
        if result["outcome"] == "MISSING":
            continue
        certs = result["certificates"]
        places = result["placements"]
        lines += ["", f"== {name}",
                  f"status         {result['status'][0]} | "
                  f"{result['status'][1]}",
                  f"payload        {result['payload_sha256'][0]} | "
                  f"{result['payload_sha256'][1]}",
                  f"certified      {result['certified'][0]} | "
                  f"{result['certified'][1]}   plane_certs "
                  f"{result['plane_certs'][0]} | {result['plane_certs'][1]}",
                  f"certificates   {certs['n'][0]} | {certs['n'][1]}; only A "
                  f"{len(certs['only_a'])}, only B {len(certs['only_b'])}, "
                  f"bits differ {len(certs['bits_differ'])}, source differs "
                  f"{certs['source_differs']}",
                  f"placements     {places['n'][0]} | {places['n'][1]}; only A "
                  f"{len(places['only_a'])}, only B {len(places['only_b'])}, "
                  f"other address {len(places['address_differs'])}, same "
                  f"address {places['same_address']} (affine bit-identical "
                  f"{places['affine_identical']}, route differs "
                  f"{len(places['route_differs'])}, cells differ "
                  f"{len(places['cells_differ'])})",
                  f"max shift      {places['max_shift_px']:.6g} px at "
                  f"{places['max_shift_window']}",
                  f"contradictions {result['contradictions'][0]} | "
                  f"{result['contradictions'][1]}",
                  f"exit           {result['exit_code'][0]} | "
                  f"{result['exit_code'][1]}",
                  f"wall s         {result['wall_s'][0]} | "
                  f"{result['wall_s'][1]}   cpu s (process) "
                  f"{result['cpu_s'][0]} | {result['cpu_s'][1]}   cpu s "
                  f"(jobs) {result['job_cpu_s'][0]} | "
                  f"{result['job_cpu_s'][1]}",
                  "jobs           " + ", ".join(
                      f"{plugin} {counts[0]}|{counts[1]}"
                      for plugin, counts in result["jobs"].items())]
        for route, row in places["by_route"].items():
            lines.append(f"  route {route}: shared {row['shared']}, affine "
                         f"bit-identical {row['affine_identical']}, largest "
                         f"shift {row['max_shift_px']:.6g} px")
        fields = result["fields"]
        lines.append(f"page fields    {fields['n'][0]} | {fields['n'][1]}; "
                     + _fields_note(fields))
        for row in fields["rows"]:
            lines.append(f"  field page {row['page']} plane {row['plane']}: "
                         f"bit-identical {row['identical']}, largest delta "
                         f"difference {row['max_diff_dots']} dots"
                         + (f", shapes {row['shape']}" if "shape" in row
                            else ""))
        for name_item in result["setup"]["differs"]:
            lines.append(f"  setup differs, {name_item}: A "
                         f"{result['setup']['a'][name_item]} | B "
                         f"{result['setup']['b'][name_item]}")
        for key in (certs["only_a"] + certs["only_b"])[:20]:
            side = "A" if key in certs["only_a"] else "B"
            lines.append(f"  certificate only in {side}: {key}")
        for key in certs["bits_differ"][:20]:
            lines.append(f"  certificate bits differ: {key}")
        for kind, windows in (
                ("placement only in A", places["only_a"]),
                ("placement only in B", places["only_b"]),
                ("placement at another address",
                 [row["window"] for row in places["address_differs"]]),
                ("placement route differs",
                 [f"{row['window']} {row['a']}->{row['b']}"
                  for row in places["route_differs"]]),
                ("placement cells differ", places["cells_differ"])):
            for window in windows[:LISTED_WINDOWS]:
                lines.append(f"  {kind}: {window}")
            if len(windows) > LISTED_WINDOWS:
                lines.append(f"  {kind}: ... {len(windows) - LISTED_WINDOWS}"
                             f" more in compare.json")
    return "\n".join(lines) + "\n"


def compare_labels(label_a: str, label_b: str, names: list[str] | None,
                   root: Path = _common.AB_ROOT,
                   ) -> dict[str, dict[str, Any]]:
    if names:
        chosen = names
    else:
        known = [case["name"] for case in _common.load_cases()]
        present = {path.name for label in (label_a, label_b)
                   if (root / label).is_dir()
                   for path in (root / label).iterdir()}
        chosen = [name for name in known if name in present]
    return {name: compare_case(
        load_side(_common.case_dir(label_a, name, root)),
        load_side(_common.case_dir(label_b, name, root)))
        for name in chosen}


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m measure.mapping_ab.compare")
    parser.add_argument("label_a")
    parser.add_argument("label_b")
    parser.add_argument("--case", action="append", dest="cases")
    parser.add_argument("--root", type=Path, default=_common.AB_ROOT)
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    results = compare_labels(args.label_a, args.label_b, args.cases,
                             args.root)
    text = table(args.label_a, args.label_b, results)
    out_dir = (args.out_dir if args.out_dir is not None else
               args.root / "compare" / f"{args.label_a}__{args.label_b}")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "compare.json").write_text(json.dumps(
        {"a": args.label_a, "b": args.label_b,
         "cases": _jsonable(results)}, indent=1) + "\n")
    (out_dir / "compare.txt").write_text(text)
    print(text, end="")
    print(f"written: {out_dir / 'compare.txt'}, {out_dir / 'compare.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
