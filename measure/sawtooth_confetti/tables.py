"""tables.py: the README's tables from the files the runs wrote (run_one.sh, run.py).

    PYTHONPATH=src:. env/bin/python -m measure.sawtooth_confetti.tables [RUNS_DIR] > tables.md

Reads, per capture folder of RUNS_DIR and variant (a, b, c, h): the command's file
(`*.sawtooth.json`), the detector's per-region records (`regions.json`), the command's stdout (its
summary line) and stderr (`/usr/bin/time -l`). For the simulated pages it reads their planted line
lists from the test suite's render cache, found as the suite finds it
(`_h3_fixture_build._cache_root`), and scores a list only where its sha256 is the suite's frozen
one (`_h3_sims_steps.STEPS_SHA256`). No clock, no randomness, no scan read.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from measure.sawtooth_confetti import score

_ROOT: Path = Path(__file__).resolve().parents[2]
MAIN: Path = next((d for d in (_ROOT, *_ROOT.parents) if (d / "env/bin/python").exists()), _ROOT)  # the main checkout, bootstrap/env.py's rule
RUNS: Path = MAIN / "scratch/sawtooth-confetti/runs"
#: a: main 19fd75c4; b: the branch with the joint acceptance; c: b with it switched off (run_one.sh);
#: h: the branch's HEAD deb93250, no acceptance (run_018.sh).
VARIANTS: tuple[str, ...] = ("a", "b", "c", "h")
AXES: tuple[str, ...] = ("rows", "cols")
#: The run folders of the two scrap pages: their line list's place in the render cache.
SIMS: dict[str, tuple[str, str]] = {
    "sim-color-confetti": ("steps-color", "sim-steps-color-confetti-1200dpi.lines.json"),
    "sim-p-confetti": ("steps-p", "sim-steps-p-confetti-1200dpi.lines.json")}
#: A line is at a planted one within 1 px: a quarter of P's 4 px cell, a sixth of the colour
#: page's 6 px; the suite holds the blind detector's lines to 0.05 px of the END or of one cell
#: before it (test_gate.LINE_END_TOL_PX), so 1 px loses none of its lines and joins no neighbour.
LINE_TOL_PX: float = 1.0
#: The Canon's joints at 2400 dpi measured on another sheet (the yardstick; never an input).
CANON_COMB_X_PX: tuple[float, ...] = (1562, 3289, 5018, 6746, 8473, 10203, 11930, 13658, 15385,
                                      17114, 18844)
#: The resolution CANON_COMB_X_PX is in; a capture at another dpi gets it scaled (`comb_of`).
CANON_COMB_DPI: float = 2400.0
#: A file joint matches a comb column within 8 px (one 8 px cell at 2400 dpi): the declared cell of
#: sheet J's captures, which is what `comb_of` gives every capture (one declared cell).
COMB_TOL_PX: float = 8.0
#: Joints listed by position up to this many; beyond, their count and sizes.
JOINTS_LISTED: int = 15
#: The tilt bins of the regions' lattice angle to the scan axes (tilt.py), degrees.
TILT_BINS_DEG: tuple[float, ...] = (3.0, 8.0, 45.0)
#: The detector's edge guard in device pitches (`detect._params.EDGE_GUARD_CELLS`, both trees).
EDGE_GUARD_CELLS: float = 2.0
#: Two regions' readings within this many device pitches are one joint
#: (`detect._params.JOINT_DEDUPE_CELLS`, the branch).
JOINT_DEDUPE_CELLS: float = 1.0
#: The records give a joint's position by pixel edge (run.py), the file by pixel centre: a record's
#: position less this is the file's.
RECORD_TO_FILE_PX: float = 0.5


def planted_list(name: str) -> tuple[dict[str, Any] | None, str]:
    """A scrap page's planted line list from the suite's render cache, None (with why) where the
    cache holds none or a list whose sha256 is not the suite's frozen one."""
    from holo.receiver.tests import _h3_fixture_build, _h3_sims_steps
    root = _h3_fixture_build._cache_root()
    folder, file_name = SIMS[name]
    if root is None or not (root / folder / file_name).exists():
        return None, f"no line list in the render cache ({root})"
    data = (root / folder / file_name).read_bytes()
    if hashlib.sha256(data).hexdigest() != _h3_sims_steps.STEPS_SHA256[file_name]:
        return None, f"{root / folder / file_name}: sha256 is not the suite's frozen one"
    return json.loads(data), str(root / folder / file_name)


def _one(pattern: str, folder: Path) -> Path | None:
    found = sorted(folder.glob(pattern))
    return found[0] if found else None


def load_run(folder: Path) -> dict[str, Any] | None:
    """One run's files, None where the run left no records."""
    records = folder / "regions.json"
    if not records.exists():
        return None
    out: dict[str, Any] = dict(records=json.loads(records.read_text()))
    path = _one("*.sawtooth.json", folder)
    out["file"] = None if path is None else json.loads(path.read_text())
    stdout = (folder / "stdout.txt").read_text().splitlines()
    out["summary"] = stdout[0] if stdout and not stdout[0].startswith("exit") else ""
    out["exit"] = stdout[-1] if stdout else ""
    err = (folder / "stderr.txt").read_text()
    wall = re.search(r"([\d.]+) real", err)
    rss = re.search(r"(\d+)\s+maximum resident set size", err)
    out["wall_s"] = float(wall.group(1)) if wall else None
    out["peak_rss_gb"] = int(rss.group(1)) / 1e9 if rss else None
    out["stderr_tail"] = [line for line in err.splitlines()
                          if line.strip() and "real" not in line and not re.match(r"^\s+\d+\s", line)]
    return out


#: The opening of the detector's refusal of an axis whose device pitch departs from the declared.
PITCH_REFUSAL: str = "the measured device pitch"
#: The detector's refusal of a device pitch outside its period search (`detect._params`,
#: F0_PITCH_MIN_PX to F0_PITCH_MAX_PX); the record keeps that pitch only in the reason's words.
RANGE_REFUSAL: re.Pattern[str] = re.compile(r"^device pitch (\d+(?:\.\d+)?) px outside the "
                                            r"detector's range \[([\d.]+), ([\d.]+)\] px")


#: A refused pitch this near the declared cell is the lattice just past the edge of the search
#: (page 7 reads its cell to 0.31 %, `holo.sawtooth.measure.DECLARED_PITCH_TOLERANCE`'s comment).
NEAR_DECLARED: float = 0.01
#: The declared-pitch check's bound (`holo.sawtooth.measure.DECLARED_PITCH_TOLERANCE`): a pitch
#: within it would have passed that check had the search reached it.
DECLARED_PITCH_TOLERANCE: float = 0.15


def range_refused_pitches(regions: list[dict[str, Any]], axis: str) -> list[float]:
    """The device pitches of the axes refused for lying outside the detector's range, read from
    the reasons (RANGE_REFUSAL)."""
    found = [RANGE_REFUSAL.match(r[axis]["reason"]) for r in regions if not r[axis]["measured"]]
    return [float(m.group(1)) for m in found if m is not None]


def _reason(text: str) -> str:
    return re.sub(r"-?\d+(\.\d+)?(e-?\d+)?%?", "#", text)


def region_table(run: dict[str, Any]) -> list[str]:
    """Regions, verdicts, refusals and lines of one run, from the records and the file."""
    capture = run["records"]["captures"][0]
    regions = capture["regions"]
    file_regions = {r["index"]: r for r in run["file"]["regions"]} if run["file"] else {}
    out = [f"- survey regions {capture['survey_regions']}; the detector measured the region "
           f"(both axes) on {sum(r['measured'] for r in regions)}"]
    for axis in AXES:
        verdicts = Counter(str(r[axis]["verdict"]) for r in regions)
        measured = sum(r[axis]["measured"] for r in regions)
        refused = Counter(_reason(r[axis]["reason"]) for r in regions if not r[axis]["measured"])
        in_file = Counter(
            "measured" if file_regions[r["index"]]["axes"][axis]["measured"] else "left out"
            for r in regions) if file_regions else Counter()
        lines = {r["index"]: len(file_regions[r["index"]]["axes"][axis]["lines"])
                 for r in regions} if file_regions else {}
        with_lines = {i: n for i, n in lines.items() if n}
        out.append(f"- {axis}: measured {measured}, verdicts "
                   + ", ".join(f"{k} {v}" for k, v in sorted(verdicts.items()))
                   + f"; in the file {dict(in_file)}; lines {sum(lines.values())} in "
                   f"{len(with_lines)} regions"
                   + (f" ({', '.join(f'r{i}: {n}' for i, n in sorted(with_lines.items()))})"
                      if with_lines else ""))
        for why, n in refused.most_common():
            out.append(f"  - not measured x{n}: {why}")
        pitches = [r[axis]["device_pitch_px"] for r in regions if not r[axis]["measured"]
                   and r[axis]["reason"].startswith(PITCH_REFUSAL)
                   and r[axis]["device_pitch_px"] is not None]
        if pitches:
            out.append(f"  - the device pitch the {len(pitches)} pitch refusals read: "
                       f"{min(pitches):.2f} to {max(pitches):.2f} px, median "
                       f"{float(np.median(pitches)):.2f}")
        outside = range_refused_pitches(regions, axis)
        if outside and run["file"] is not None:
            declared = float(run["file"]["declared"]["cell_px"])
            near = [sum(1 for x in outside if abs(x / declared - 1.0) <= bound)
                    for bound in (NEAR_DECLARED, DECLARED_PITCH_TOLERANCE)]
            out.append(f"  - the device pitch the {len(outside)} range refusals read: "
                       f"{min(outside):.3f} to {max(outside):.3f} px, median "
                       f"{float(np.median(outside)):.3f}; of them within {NEAR_DECLARED:.0%} of "
                       f"the declared {declared:g} px {near[0]}, within "
                       f"{DECLARED_PITCH_TOLERANCE:.0%} (the declared-pitch check) {near[1]}")
    return out


#: A tilt reading whose period departs from the declared cell by more than this peaked on something
#: other than the lattice (tilt.py's doc; its ring runs from 0.8 to 1.25 cells), and its angle is
#: not the lattice's.
TILT_PERIOD_OFF: float = 0.10


def period_off(tilt_reading: dict[str, float], cell_px: float) -> bool:
    """Whether a tilt reading's period departs from the cell by more than TILT_PERIOD_OFF."""
    return abs(float(tilt_reading["period_px"]) / float(cell_px) - 1.0) > TILT_PERIOD_OFF


def tilt_line(run: dict[str, Any], tilts: dict[str, Any]) -> str:
    """The regions by their lattice's angle to the scan axes (tilt.py): per bin, how many, how
    many of those the detector measured on at least one axis, and of the measured how many read
    a period off the cell (`period_off`: their angle is not the lattice's)."""
    regions = run["records"]["captures"][0]["regions"]
    cell = float(run["file"]["declared"]["cell_px"]) if run["file"] else None
    cells, low = [], 0.0
    for high in TILT_BINS_DEG:
        inside = [r for r in regions if (t := tilts.get(str(r["index"]))) is not None
                  and low <= t["angle_deg"] < high + (1e-9 if high == TILT_BINS_DEG[-1] else 0)]
        read = [r for r in inside if r["rows"]["measured"] or r["cols"]["measured"]]
        off = (0 if cell is None else
               sum(1 for r in read if period_off(tilts[str(r["index"])], cell)))
        cells.append(f"{low:g} to {high:g} deg: {len(inside)} regions, {len(read)} measured"
                     + (f" ({off} of them with a tilt period off the cell by more than "
                        f"{TILT_PERIOD_OFF:.0%}: angle not the lattice's)" if off else ""))
        low = high
    unread = sum(1 for r in regions if tilts.get(str(r["index"])) is None)
    return "- tilt of the regions' lattice: " + "; ".join(cells) + (
        f"; {unread} too small to read" if unread else "")


def measured_axes_line(run: dict[str, Any], tilts: dict[str, Any] | None) -> str:
    """Every measured region axis: its device pitch (and its ratio to the declared cell), the
    joints the region read on it, and the region's tilt reading (angle, period in cells; `!`
    where `period_off`)."""
    regions = run["records"]["captures"][0]["regions"]
    cell = float(run["file"]["declared"]["cell_px"]) if run["file"] else None
    rows = []
    for r in regions:
        for axis in AXES:
            record = r[axis]
            if not record["measured"]:
                continue
            pitch = float(record["device_pitch_px"])
            text = (f"r{r['index']} {axis} {pitch:.3f} px"
                    + (f" ({pitch / cell:.3f})" if cell else "")
                    + f" {len(record['joints'])} joints")
            t = None if tilts is None else tilts.get(str(r["index"]))
            if t is not None and cell:
                text += (f", tilt {t['angle_deg']:.1f} deg period {t['period_px'] / cell:.2f}"
                         + ("!" if period_off(t, cell) else ""))
            rows.append(text)
    return ("- measured region axes (device pitch, its ratio to the declared cell, the region's "
            "joints, its tilt and the tilt's period in cells): " + ("; ".join(rows) or "none"))


#: The detector's period search ends here (`detect._params.F0_PITCH_MAX_PX`, the branch).
F0_PITCH_MAX_PX: float = 24.0
#: A capture's run folder beside the run folder of its decimation (the same scan at a lower dpi).
DECIMATIONS: dict[str, str] = {"e018-1-4800": "e018-1-1600",
                               "e018-1-2ndtake-4800": "e018-1-2ndtake-1600"}


def decimation_line(run: dict[str, Any], decimated: dict[str, Any], name: str) -> str:
    """Per axis, the median measured device pitch of the decimation's run scaled to this run's dpi
    (the cell this capture holds), against the detector's search edge and this run's measured
    pitches."""
    scale = float(run["file"]["declared"]["dpi"]) / float(decimated["file"]["declared"]["dpi"])
    parts = []
    for axis in AXES:
        low = [float(r[axis]["device_pitch_px"]) for r in decimated["records"]["captures"][0][
            "regions"] if r[axis]["measured"]]
        here = sorted(float(r[axis]["device_pitch_px"]) for r in run["records"]["captures"][0][
            "regions"] if r[axis]["measured"])
        parts.append((f"{axis} {float(np.median(low)) * scale:.3f} px" if low else
                      f"{axis} none measured in the decimation")
                     + (f" (here measured {', '.join(f'{x:.3f}' for x in here)})" if here else
                        " (here none measured)"))
    return (f"- the cell of the decimation ({name}: its measured axes' median device pitch times "
            f"{scale:g}): " + "; ".join(parts) + f"; the detector's search ends at "
            f"{F0_PITCH_MAX_PX:g} px")


def fields_known(regions: list[dict[str, Any]], axis: str) -> bool:
    """Whether every measured axis record names its field: main's tree leaves it unset where its
    joints' pass never ran, and coverage is then unknown, not zero."""
    return all(None not in r[axis]["field_px"] for r in regions if r[axis]["measured"])


def merge_line(run: dict[str, Any], axis: str) -> str | None:
    """The merge rebuilt on the records (`score.merge_joints`): groups, written, vetoed (more than
    one region sees the place, one reads it), and whether the rebuild gives the file's joints."""
    regions = run["records"]["captures"][0]["regions"]
    if not fields_known(regions, axis) or not any(
            r[axis]["joints"] for r in regions if r[axis]["measured"]):
        return None
    groups = score.merge_joints(regions, axis, EDGE_GUARD_CELLS, JOINT_DEDUPE_CELLS)
    written = [g for g in groups if g["written"]]
    vetoed = [g for g in groups if not g["written"]]
    in_file = sorted(round(float(j["position_px"]), 3) for j in run["file"]["joints"][axis])
    same = sorted(round(g["position_px"] - RECORD_TO_FILE_PX, 3) for g in written) == in_file
    vetoers = Counter(len(g["seen_by"]) - len(g["readers"]) for g in vetoed)
    return (f"  - the merge rebuilt on the records: {len(groups)} places read by the regions, "
            f"{len(written)} written ({'the file\'s joints exactly' if same else 'NOT the file\'s'}"
            f"), {len(vetoed)} vetoed (one region read the place, others covering it did not; "
            "by the count of covering regions that did not read: "
            + (", ".join(f"{k}: {v}" for k, v in sorted(vetoers.items())) or "none") + ")")


def joints_lines(run: dict[str, Any]) -> list[str]:
    out = []
    if run["file"] is None:
        return ["- no file written"]
    for axis in AXES:
        joints = run["file"]["joints"][axis]
        per_region = sum(len(r[axis]["joints"]) for r in run["records"]["captures"][0]["regions"]
                         if r[axis]["measured"])
        sizes = [j["size_px"] for j in joints]
        if not joints:
            listed = ""
        elif len(joints) <= JOINTS_LISTED:
            listed = ": " + ", ".join(f"{j['position_px']:.1f} ({j['size_px']:+.2f})"
                                      for j in joints)
        else:
            listed = (f": sizes {min(sizes):+.2f} to {max(sizes):+.2f} px, median "
                      f"{float(np.median(sizes)):+.2f}")
        out.append(f"- joints {axis} ({'scan x' if axis == 'cols' else 'scan y'}): file "
                   f"{len(joints)}, read by the regions {per_region}" + listed)
        merged = merge_line(run, axis)
        if merged is not None:
            out.append(merged)
    return out


def comb_of(declared: dict[str, Any]) -> tuple[tuple[float, ...], float]:
    """The comb at a file's declared dpi (CANON_COMB_X_PX times dpi / CANON_COMB_DPI) and the match
    tolerance, one declared cell in px: at 2400 dpi and an 8 px cell the comb as measured and
    COMB_TOL_PX."""
    scale = float(declared["dpi"]) / CANON_COMB_DPI
    return tuple(float(c) * scale for c in CANON_COMB_X_PX), float(declared["cell_px"])


def chance_matches(n_joints: int, width_px: float, tol_px: float = COMB_TOL_PX,
                   n_targets: int = len(CANON_COMB_X_PX)) -> float:
    """The targets (the comb's columns by default) that n joints strewn evenly over width_px would
    match within tol_px: per target 1 - exp(-n 2 tol / width)."""
    return n_targets * (1.0 - float(np.exp(-n_joints * 2 * tol_px / width_px)))


#: Two captures of the same scraps, the second placed anew on the same scanner: a joint is the
#: scanner's and stands at one scan position in both, a false one need not.
TWINS: dict[str, str] = {"e018-1-4800": "e018-1-2ndtake-4800",
                         "e018-1-1600": "e018-1-2ndtake-1600"}


def twin_lines(first: dict[str, Any], second: dict[str, Any]) -> list[str]:
    """Per scan axis, on the scan stretches both takes' measured regions cover
    (`score.covered_intervals`, intersected): the two files' joints there matched one to one within
    one declared cell (`score.match_comb`, the second take's as the targets), against the count
    joints strewn evenly over those stretches would match (`chance_matches`)."""
    _comb, tol = comb_of(first["file"]["declared"])
    out = []
    for axis in AXES:
        both = score.intersect_intervals(
            *(score.covered_intervals(run["records"]["captures"][0]["regions"], axis,
                                      EDGE_GUARD_CELLS) for run in (first, second)))
        length = sum(hi - lo for lo, hi in both)
        a = [float(j["position_px"]) for j in first["file"]["joints"][axis]]
        b = [float(j["position_px"]) for j in second["file"]["joints"][axis]]
        a_in = [x for x in a if score.inside(x, both)]
        b_in = [x for x in b if score.inside(x, both)]
        matched, _off = score.match_comb(a_in, b_in, tol)
        pairs = ", ".join(f"{a_in[i]:.1f} / {b_in[t]:.1f}" for t, i in sorted(matched.items()))
        chance = chance_matches(len(a_in), length, tol, len(b_in)) if length > 0 else 0.0
        out.append(f"- joints {axis} ({'scan x' if axis == 'cols' else 'scan y'}): of the files' "
                   f"{len(a)} and {len(b)}, {len(a_in)} and {len(b_in)} lie on the {length:.0f} px "
                   f"both takes cover; at one place in both (within {tol:g} px) {len(matched)}, "
                   f"by chance {chance:.2f}"
                   + (f" ({pairs})" if 0 < len(matched) <= JOINTS_LISTED else ""))
    return out


def pooled_clusters(regions: list[dict[str, Any]], axis: str,
                    tol_px: float = COMB_TOL_PX) -> list[tuple[float, int]]:
    """Every region's own joints of one axis pooled by scan position: readings chained within
    tol_px of the previous one form a cluster; each cluster read by two or more distinct
    regions as (its median position, its regions)."""
    found = sorted((float(j["position_px"]), int(r["index"])) for r in regions
                   if r[axis]["measured"] for j in r[axis]["joints"]
                   if j["position_px"] is not None)
    clusters: list[list[tuple[float, int]]] = []
    for row in found:
        if clusters and row[0] - clusters[-1][-1][0] <= tol_px:
            clusters[-1].append(row)
        else:
            clusters.append([row])
    return [(float(np.median([x for x, _ in c])), len({i for _, i in c}))
            for c in clusters if len({i for _, i in c}) >= 2]


def comb_table(runs: dict[str, dict[str, Any]]) -> list[str]:
    """Per comb column and variant: regions spanning / covering / reading it, and the file's
    joint there (position offset), from the records and the file; the comb and its tolerance at
    the capture's declared dpi (`comb_of`, every variant of a capture declares the same)."""
    comb, tol = comb_of(next(iter(runs.values()))["file"]["declared"])
    head = "| comb x | spanned | " + " | ".join(
        f"{v}: covered / read / file" for v in VARIANTS if v in runs) + " |"
    out = [head, "|" + "---|" * (2 + sum(1 for v in VARIANTS if v in runs))]
    covers = {v: score.comb_coverage(run["records"]["captures"][0]["regions"], "cols",
                                     comb, tol, EDGE_GUARD_CELLS)
              for v, run in runs.items()}
    matches = {}
    for v, run in runs.items():
        positions = [j["position_px"] for j in run["file"]["joints"]["cols"]] if run["file"] else []
        matches[v] = (positions, score.match_comb(positions, comb, tol)[0])
    first = next(iter(covers.values()))
    for ci, c in enumerate(comb):
        cells = []
        for v in VARIANTS:
            if v not in runs:
                continue
            row = covers[v][ci]
            positions, matched = matches[v]
            wrote = (f"{positions[matched[ci]] - c:+.1f}" if ci in matched else "-")
            cover = (str(len(row["covered"])) if fields_known(
                runs[v]["records"]["captures"][0]["regions"], "cols") else "?")
            cells.append(f"{cover} / {len(row['read'])} / {wrote}")
        out.append(f"| {c:.0f} | {len(first[ci]['spanned'])} | " + " | ".join(cells) + " |")
    if any("? /" in row for row in out[2:]):
        out += ["", "(? : the records name no field, main's tree where its joints' pass never "
                "ran: coverage unknown, not zero.)"]
    for v, (positions, _matched) in matches.items():
        _m, off = score.match_comb(positions, comb, tol)
        regions = runs[v]["records"]["captures"][0]["regions"]
        out.append("")
        if fields_known(regions, "cols"):
            bare = [f"{c:.0f}" for ci, c in enumerate(comb) if not covers[v][ci]["covered"]]
            out.append(f"{v}: comb columns no measured region covers: "
                       + (", ".join(bare) if bare else "none"))
            vetoed = [g for g in score.merge_joints(regions, "cols", EDGE_GUARD_CELLS,
                                                    JOINT_DEDUPE_CELLS)
                      if not g["written"] and min(abs(g["position_px"] - c)
                                                  for c in comb) <= 2 * tol]
            out.append(f"{v}: places the merge vetoed within {2 * tol:g} px of a comb column: "
                       + (", ".join(f"{g['position_px']:.1f} (read by r"
                                    + ", r".join(map(str, g["readers"])) + "; covered unread by r"
                                    + ", r".join(str(i) for i in g["seen_by"]
                                                 if i not in g["readers"]) + ")"
                                    for g in vetoed) or "none"))
        for ci, c in enumerate(comb):
            if ci in _m:
                continue
            near = [x for x in positions if abs(x - c) <= 2 * tol]
            reads = sorted((float(j["position_px"]), int(r["index"])) for r in regions
                           if r["cols"]["measured"] for j in r["cols"]["joints"]
                           if abs(float(j["position_px"]) - c) <= 2 * tol)
            if near or reads:
                out.append(f"{v}: near miss at {c:.0f} (within {2 * tol:g} px, outside "
                           f"{tol:g}): file joint "
                           + (", ".join(f"{x:.1f} ({x - c:+.1f})" for x in near) or "none")
                           + "; the regions' readings (by edge) "
                           + (", ".join(f"r{i} {x:.1f}" for x, i in reads) or "none"))
        width = float(runs[v]["records"]["captures"][0]["shape_hw"][1])
        out.append(f"{v}: file column joints off the comb: {len(off)}"
                   + (" (" + ", ".join(f"{positions[i]:.1f}" for i in off) + ")"
                      if 0 < len(off) <= JOINTS_LISTED else "")
                   + f"; comb columns a joint would match by chance, were the file's "
                   f"{len(positions)} column joints strewn evenly over the {width:.0f} px: "
                   f"{chance_matches(len(positions), width, tol):.2f}")
        alone = sum(1 for x in positions
                    if sum(1 for r in regions if score.covered(r["cols"], x, EDGE_GUARD_CELLS)) <= 1)
        out.append(f"{v}: of the file's {len(positions)} column joints, {alone} stand where at most "
                   f"one region covers the position, {len(positions) - alone} where two or more do")
        pooled = pooled_clusters(regions, "cols", tol)
        near = [(x, n) for x, n in pooled
                if min(abs(x - c) for c in comb) <= 2 * tol]
        out.append(f"{v}: the regions' own column joints pooled by scan x: {len(pooled)} places "
                   f"read by two or more regions, {len(near)} of them within {2 * tol:g} px of a "
                   "comb column" + (" (" + ", ".join(f"{x:.1f} by {n}" for x, n in near) + ")"
                               if near else ""))
    return out


def _crosses(region: dict[str, Any], axis: str, points: np.ndarray) -> bool:
    """Whether a planted line's cross range meets the region's box across the axis (a rows line
    runs across scan x)."""
    side = 1 if axis == "rows" else 0
    first = float(region["origin_yx"][side])
    last = first + float(region["extent_px"][side]) - 1.0
    return float(points[:, 0].min()) <= last and float(points[:, 0].max()) >= first


def one_off_note(got: dict[str, Any]) -> str:
    """The signed offsets of the lines a cell off (file minus planted along: negative is a cell
    before the planted END, which the suite's law for the blind detector accepts,
    test_gate.LINE_END_TOL_PX; positive is a cell after it, which it does not)."""
    offsets = [c["offset_px"] for c in got["classes"] if c["kind"] == "one_off"]
    if not offsets:
        return ""
    before = sum(1 for o in offsets if o < 0)
    return (f"; the lines a cell off stand at {', '.join(f'{o:+.2f}' for o in offsets)} px: "
            f"{before} a cell before the END (right by the suite's law), "
            f"{len(offsets) - before} a cell after it")


def sim_score(run: dict[str, Any], listed: dict[str, Any]) -> list[str]:
    out = []
    cell = float(listed["pitch"]["rows"]["cell_px"])
    for axis in AXES:
        planted = [np.asarray(line["points"], np.float64) for line in listed[axis]["lines"]]
        found = [np.asarray(line["points"], np.float64) for region in run["file"]["regions"]
                 for line in region["axes"][axis]["lines"]] if run["file"] else []
        got = score.score_lines(found, planted, cell, LINE_TOL_PX)
        region_joints = [(r, j["position_px"]) for r in run["records"]["captures"][0]["regions"]
                         if r[axis]["measured"] for j in r[axis]["joints"]]
        on_line = sum(1 for r, x in region_joints if any(
            abs(x - float(np.median(p[:, 1]))) <= cell and _crosses(r, axis, p)
            for p in planted))
        out.append(f"- lines {axis}: planted {got['planted']}, at their cell {got['at_cell']}, "
                   f"a cell off {got['one_off']}, missed {got['missed']}; file lines "
                   f"{got['file_lines']}, false {got['false']}, duplicate {got['duplicate']}; "
                   f"the regions' own joints on this axis {len(region_joints)}, of them within a "
                   f"cell of a planted line of their scrap {on_line}; the file's joints "
                   f"{len(run['file']['joints'][axis]) if run['file'] else 0}, every one false "
                   "(none planted)" + one_off_note(got))
    return out


#: The detector's share of the bands with field a reading needs (`detect._params.MIN_MEASURED`).
MIN_MEASURED: float = 0.3


def would_refuse(acceptance: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The candidates the switched-off acceptance would have refused: fewer bands read them as one
    joint than MIN_MEASURED of the bands with field (n_field = n_meas / support, `_axis`)."""
    out = []
    for a in acceptance:
        if not a["n_meas"] or not a.get("support"):
            continue
        n_field = round(a["n_meas"] / a["support"])
        if a["fixed"] < MIN_MEASURED * n_field:
            out.append(a)
    return out


def report(root: Path) -> list[str]:
    out = []
    for capture in sorted(p for p in root.iterdir() if p.is_dir()):
        runs = {v: run for v in VARIANTS
                if (run := load_run(capture / v)) is not None}
        stopped = [v for v in VARIANTS if (capture / v / "stopped.txt").exists()]
        if not runs and not stopped:
            continue
        out += [f"### {capture.name}", ""]
        for v in stopped:
            out += [f"**{v}** {(capture / v / 'stopped.txt').read_text().strip()}; no file", ""]
        for v, run in runs.items():
            wall = "-" if run["wall_s"] is None else f"{run['wall_s']:.0f} s"
            rss = "-" if run["peak_rss_gb"] is None else f"{run['peak_rss_gb']:.1f} GB"
            out += [f"**{v}** (wall {wall}, peak RSS {rss}, {run['exit']})", "",
                    f"`{run['summary']}`" if run["summary"] else "(no summary line)", ""]
            out += region_table(run)
            tilts = (json.loads((capture / "tilt.json").read_text())
                     if (capture / "tilt.json").exists() else None)
            if tilts is not None:
                out.append(tilt_line(run, tilts))
            if capture.name not in SIMS:
                out.append(measured_axes_line(run, tilts))
            low = DECIMATIONS.get(capture.name)
            if low is not None and run["file"] is not None:
                decimated = load_run(root / low / v)
                if decimated is not None and decimated["file"] is not None:
                    out.append(decimation_line(run, decimated, low))
            out += joints_lines(run)
            if capture.name in SIMS and run["file"] is not None:
                listed, where = planted_list(capture.name)
                out += (sim_score(run, listed) if listed is not None
                        else [f"- not scored: {where}"])
            if run["records"]["acceptance"]:
                acc = run["records"]["acceptance"]
                out.append(f"- the acceptance (switched off) judged {len(acc)} scan-frame "
                           f"candidates; it would have refused {len(would_refuse(acc))}")
            out.append("")
        if runs and capture.name not in SIMS and all(r["file"] for r in runs.values()):
            declared = next(iter(runs.values()))["file"]["declared"]
            _comb, tol = comb_of(declared)
            scaled = ("" if float(declared["dpi"]) == CANON_COMB_DPI else
                      f", its {CANON_COMB_DPI:g} dpi positions times {declared['dpi']:g} / "
                      f"{CANON_COMB_DPI:g}")
            out += [f"Column joints against the Canon comb{scaled} (regions: covered / read a "
                    f"joint within {tol:g} px / the file's joint, offset px):", ""]
            out += comb_table(runs) + [""]
        twin = TWINS.get(capture.name)
        if twin is not None and "h" in runs and runs["h"]["file"] is not None:
            other = load_run(root / twin / "h")
            if other is not None and other["file"] is not None:
                out += [f"The two takes ({capture.name}, {twin}), variant h:", ""]
                out += twin_lines(runs["h"], other) + [""]
    return out


if __name__ == "__main__":
    print("\n".join(report(Path(sys.argv[1]) if len(sys.argv) > 1 else RUNS)))
