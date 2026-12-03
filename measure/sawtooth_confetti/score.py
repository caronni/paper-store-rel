"""score.py: the scoring of a sawtooth file of a confetti capture; pure functions, no file read.

LINES (the simulated scrap pages). Both sides are `[cross, along]` polylines in native px by pixel
centre at the END of the changed cell (the file's module doc; the planted list's `conventions`).
A file line's OFFSET from a planted line is the median, over the cross range both polylines cover,
of the file's along minus the planted along, both interpolated linearly at every point of either
inside that range (at least `MIN_SAMPLES` samples; else they are not compared). A file line is
AT a planted line within `tol_px`, ONE CELL OFF where its |offset| is within `tol_px` of the cell,
else FALSE. One to one per planted line: it is AT ITS CELL where a file line is at it, else ONE
OFF where a file line is one cell off it, else MISSED; a second file line at (or one off) a planted
line already held is a DUPLICATE. The test suite's law for the blind detector is the same: at the
END or one whole cell before it (src/holo/sawtooth/tests/test_gate.py, LINE_END_TOL_PX).

JOINTS (the real captures). The file's joints of one scan axis against a COMB of known positions
(a yardstick, never an input): a comb position is MATCHED by the nearest file joint within
`tol_px`, one to one; a file joint matched to none is OFF THE COMB. COVERAGE of a comb position by
a capture's regions, from the detector's per-region records (run.py): SPANNED where the region's
box contains the position along the axis; COVERED where the region's axis is measured and the
position lies inside its measured field less the detector's edge guard (`edge_cells` device
pitches, the rule of `holo.sawtooth.measure.covers`); READ where the region itself read a joint
within `tol_px` of it.

MERGE (`merge_joints`): the command's merge of the regions' joints into the file's, rebuilt on
the records, so that the groups it drops (one region reads, another covers and does not) are
counted.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

#: A file line and a planted one are compared only on two or more shared samples.
MIN_SAMPLES: int = 2


def offset_px(file_points: np.ndarray, ref_points: np.ndarray) -> float | None:
    """The median of file along minus reference along over the cross range both cover, None
    where they share fewer than `MIN_SAMPLES` samples."""
    f = np.asarray(file_points, np.float64).reshape(-1, 2)
    r = np.asarray(ref_points, np.float64).reshape(-1, 2)
    f = f[np.argsort(f[:, 0], kind="stable")]
    r = r[np.argsort(r[:, 0], kind="stable")]
    lo, hi = max(f[0, 0], r[0, 0]), min(f[-1, 0], r[-1, 0])
    u = np.unique(np.concatenate([f[:, 0], r[:, 0]]))
    u = u[(u >= lo) & (u <= hi)]
    if u.size < MIN_SAMPLES:
        return None
    return float(np.median(np.interp(u, f[:, 0], f[:, 1]) - np.interp(u, r[:, 0], r[:, 1])))


def classify(points: np.ndarray, planted: Sequence[np.ndarray], cell_px: float,
             tol_px: float) -> tuple[str, int | None, float | None]:
    """One file line against the planted lines of its axis: ('at' | 'one_off' | 'false', the
    planted index or None, the offset or None); 'at' wins over 'one_off', the nearest first."""
    offsets = [(i, offset_px(points, ref)) for i, ref in enumerate(planted)]
    offsets = [(i, o) for i, o in offsets if o is not None]
    at = sorted((abs(o), i, o) for i, o in offsets if abs(o) <= tol_px)
    if at:
        return "at", at[0][1], at[0][2]
    off = sorted((abs(abs(o) - cell_px), i, o) for i, o in offsets
                 if abs(abs(o) - cell_px) <= tol_px)
    if off:
        return "one_off", off[0][1], off[0][2]
    return "false", None, None


def score_lines(file_lines: Sequence[np.ndarray], planted: Sequence[np.ndarray], cell_px: float,
                tol_px: float) -> dict[str, Any]:
    """One axis of a file against its planted lines (the module doc): counts of planted lines at
    their cell, one off, missed, and of file lines false and duplicate, with each file line's
    class."""
    classes = [classify(points, planted, cell_px, tol_px) for points in file_lines]
    at = {i for kind, i, _ in classes if kind == "at"}
    one_off = {i for kind, i, _ in classes if kind == "one_off"} - at
    held = [i for kind, i, _ in classes if kind in ("at", "one_off")]
    return dict(planted=len(planted), file_lines=len(file_lines), at_cell=len(at),
                one_off=len(one_off), missed=len(planted) - len(at) - len(one_off),
                false=sum(1 for kind, _, _ in classes if kind == "false"),
                duplicate=len(held) - len(set(held)),
                classes=[dict(kind=k, planted=i, offset_px=o) for k, i, o in classes])


def match_comb(positions: Sequence[float], comb: Sequence[float],
               tol_px: float) -> tuple[dict[int, int], list[int]]:
    """File joint positions against a comb, nearest pairs first, one to one within `tol_px`:
    ({comb index: joint index}, the joint indices matched to none)."""
    pairs = sorted((abs(float(p) - float(c)), ci, pi)
                   for ci, c in enumerate(comb) for pi, p in enumerate(positions)
                   if abs(float(p) - float(c)) <= tol_px)
    matched: dict[int, int] = {}
    used: set[int] = set()
    for _, ci, pi in pairs:
        if ci in matched or pi in used:
            continue
        matched[ci] = pi
        used.add(pi)
    return matched, [pi for pi in range(len(positions)) if pi not in used]


def _along_span(region: Mapping[str, Any], axis: str) -> tuple[float, float]:
    side = 0 if axis == "rows" else 1
    first = float(region["origin_yx"][side])
    return first, first + float(region["extent_px"][side]) - 1.0


def covered_span(record: Mapping[str, Any], edge_cells: float) -> tuple[float, float] | None:
    """The scan stretch one region's axis record covers (the module doc, COVERED: its measured
    field less the edge guard), None where it covers nothing."""
    if not record["measured"] or record["device_pitch_px"] is None:
        return None
    first, last = record["field_px"]
    if first is None or last is None:
        return None
    edge = float(edge_cells) * float(record["device_pitch_px"])
    lo, hi = float(first) + edge, float(last) - edge
    return (lo, hi) if lo <= hi else None


def covered(record: Mapping[str, Any], position_px: float, edge_cells: float) -> bool:
    """Whether one region's axis record covers a scan position (`covered_span`)."""
    span = covered_span(record, edge_cells)
    return span is not None and span[0] <= float(position_px) <= span[1]


def comb_coverage(regions: Sequence[Mapping[str, Any]], axis: str, comb: Sequence[float],
                  tol_px: float, edge_cells: float) -> list[dict[str, Any]]:
    """Per comb position: the regions that span it, cover it and read a joint at it (the module
    doc), as region index lists."""
    out = []
    for c in comb:
        spanned, cover, read = [], [], []
        for region in regions:
            first, last = _along_span(region, axis)
            if first <= float(c) <= last:
                spanned.append(int(region["index"]))
            record = region[axis]
            if covered(record, c, edge_cells):
                cover.append(int(region["index"]))
            if record["measured"] and any(
                    j["position_px"] is not None and abs(float(j["position_px"]) - float(c))
                    <= tol_px for j in record["joints"]):
                read.append(int(region["index"]))
        out.append(dict(position_px=float(c), spanned=spanned, covered=cover, read=read))
    return out


def merge_joints(regions: Sequence[Mapping[str, Any]], axis: str, edge_cells: float,
                 dedupe_cells: float) -> list[dict[str, Any]]:
    """The command's merge of the regions' joints of one axis rebuilt on the records (the rule of
    `holo.sawtooth.measure.capture_joints` on the branch): the readings sorted by position (ties:
    the earlier record), chained into one group while each is less than `dedupe_cells` of the
    larger device pitch from the previous; per group the reading of the most bands is kept (ties:
    the earlier record); the regions that read the group and those that cover the kept position;
    the group is VETOED where more than one region sees it and fewer than two read it, else
    WRITTEN.  Per group: dict(position_px, readers, seen_by, written)."""
    found = []
    for order, region in enumerate(regions):
        record = region[axis]
        if not record["measured"]:
            continue
        for joint in record["joints"]:
            found.append((float(joint["position_px"]), order, int(region["index"]),
                          float(record["device_pitch_px"]), int(joint.get("bands") or 0)))
    found.sort(key=lambda row: (row[0], row[1]))
    groups: list[list[tuple[float, int, int, float, int]]] = []
    for row in found:
        if groups and row[0] - groups[-1][-1][0] < dedupe_cells * max(groups[-1][-1][3], row[3]):
            groups[-1].append(row)
        else:
            groups.append([row])
    out = []
    for group in groups:
        kept = min(group, key=lambda row: (-row[4], row[1]))
        readers = sorted({row[2] for row in group})
        seen_by = sorted(set(readers) | {int(r["index"]) for r in regions
                                         if covered(r[axis], kept[0], edge_cells)})
        out.append(dict(position_px=kept[0], readers=readers, seen_by=seen_by,
                        written=not (len(seen_by) > 1 and len(readers) < 2)))
    return out


def covered_intervals(regions: Sequence[Mapping[str, Any]], axis: str,
                      edge_cells: float) -> list[tuple[float, float]]:
    """The scan stretches of one axis some region covers (`covered_span`), merged and sorted."""
    spans = [span for region in regions
             if (span := covered_span(region[axis], edge_cells)) is not None]
    merged: list[tuple[float, float]] = []
    for lo, hi in sorted(spans):
        if merged and lo <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def intersect_intervals(a: Sequence[tuple[float, float]],
                        b: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    """The stretches two sorted, merged interval lists share."""
    out = []
    for lo_a, hi_a in a:
        for lo_b, hi_b in b:
            lo, hi = max(lo_a, lo_b), min(hi_a, hi_b)
            if lo < hi:
                out.append((lo, hi))
    return sorted(out)


def inside(position_px: float, intervals: Sequence[tuple[float, float]]) -> bool:
    """Whether a scan position lies in one of the intervals (ends included)."""
    return any(lo <= float(position_px) <= hi for lo, hi in intervals)
