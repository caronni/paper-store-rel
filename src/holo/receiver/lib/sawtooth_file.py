"""The sawtooth file, format `holo-sawtooth-1`: one capture's measured
print steps (D, dropped or repeated dot lines) and scanner joints (S) as
one JSON file (SAWTOOTH-SPLIT-2026-11-26 section 5).

This module defines the file, reads it and writes it; `decode --sawtooth`
reads it, and the command that measures a capture writes it through
`write`.  Every position is NATIVE PX BY CENTRE: a line's points are
`[cross, along]` (the rows axis holds lines that step scan y, points
`[x, y]`; the cols axis scan x, points `[y, x]`) at the END of the changed
cell; a joint's position is the scan row (rows) or column (cols) it sits
at, its size signed, positive px lost and negative px doubled.

`read` holds the file to the contract that needs no capture and raises
`ValueError` naming the entry; `matched` pairs read files with the scans a
decode declares, and `check_capture` holds each to its capture.  `to_fact`
gives the receiver's `data.CaptureSteps`, and
`to_event` the `data.StepsMeasured` pane A draws it from.  `mean_cell_px`
is the cell size a writer gives an axis that holds lines, the format's
one formula.  The written text is a function of the content alone: sorted
keys, floats by repr, a trailing newline.
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .. import data
from ..format.identity import resolve_format_ref

FORMAT: str = "holo-sawtooth-1"
AXES: tuple[str, ...] = ("rows", "cols")
#: The reason both axes of a file with no region carry in the event.
NO_REGION_REASON: str = "the survey found no region"
#: How far inside its region's edge a line may end, px: the writer
#: extends a line straight to the region's edges.
EDGE_SLACK_PX: float = 1.0
#: The largest dot count and region index a file may carry: the widths of
#: the fact's columns (`data.StepAxis.dots` int8, `.region` int16).  A
#: region index is a survey region's, never the capture-wide -1.
DOTS_MAX: int = int(np.iinfo(np.int8).max)
REGION_INDEX_MAX: int = int(np.iinfo(np.int16).max)


@dataclass(frozen=True)
class CaptureEntry:
    """The scan the file describes: the sha256 of its bytes (the
    receiver's capture id), its native shape and channels, and its name
    for people."""

    sha256: str
    shape_px: tuple[int, int]
    channels: int
    name: str


@dataclass(frozen=True)
class Declared:
    """The values the scan was measured under: the declared dpi and
    whether it was forced, the format, its dots per cell (k) and the
    declared cell in native px."""

    dpi: float
    dpi_forced: bool
    format_ref: str
    cell_dots: int
    cell_px: float


@dataclass(frozen=True, eq=False)
class LineEntry:
    """One stepped line: its float64 (n, 2) read-only `[cross, along]`
    polyline (the file's `points`), its size in dots and its sign (+1
    dropped, -1 repeated)."""

    polyline: np.ndarray
    dots: int
    sign: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LineEntry):
            return NotImplemented
        return (self.dots == other.dots and self.sign == other.sign
                and self.polyline.shape == other.polyline.shape
                and bool(np.array_equal(self.polyline, other.polyline)))

    __hash__ = None  # type: ignore[assignment]


@dataclass(frozen=True)
class AxisEntry:
    """One analysis axis of one region.  `measured` False with its
    `reason` where the axis could not be read or was left out;
    `verdict` the measuring tool's word on it; `device_px` the measured
    size of a full cell, `cell_px` the mean cell the window fit should
    look for (`mean_cell_px`; present exactly where a line stands, None
    elsewhere), both native px."""

    measured: bool
    reason: str
    verdict: str
    device_px: float | None
    cell_px: float | None
    lines: tuple[LineEntry, ...]


@dataclass(frozen=True)
class RegionEntry:
    """One survey region: its index, native corner and extent, and its
    two axes."""

    index: int
    origin_yx: tuple[int, int]
    extent_px: tuple[int, int]
    rows: AxisEntry
    cols: AxisEntry


@dataclass(frozen=True)
class JointEntry:
    position_px: float
    size_px: float


@dataclass(frozen=True)
class SawtoothFile:
    capture: CaptureEntry
    declared: Declared
    regions: tuple[RegionEntry, ...]
    joints_rows: tuple[JointEntry, ...]
    joints_cols: tuple[JointEntry, ...]
    #: Free, for people: the tool's version, what was left out and why.
    notes: Mapping[str, object] = field(default_factory=dict)


# ------------------------------------------------------------- the reader
def _keys(value: object, where: str, keys: tuple[str, ...]) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{where}: an object expected, not "
                         f"{type(value).__name__}")
    found = set(value)
    if found != set(keys):
        missing = sorted(set(keys) - found)
        extra = sorted(found - set(keys))
        raise ValueError(f"{where}: missing {missing}, unknown {extra}")
    return value


def _int(value: object, where: str, least: int | None = None,
         most: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{where}: an integer expected, not {value!r}")
    if least is not None and value < least:
        raise ValueError(f"{where}: {value} is under {least}")
    if most is not None and value > most:
        raise ValueError(f"{where}: {value} is over {most}")
    return int(value)


def _float(value: object, where: str, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where}: a number expected, not {value!r}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{where}: {number} is not finite")
    if positive and number <= 0:
        raise ValueError(f"{where}: {number} is not positive")
    return number


def _optional_float(value: object, where: str) -> float | None:
    return None if value is None else _float(value, where, positive=True)


def _bool(value: object, where: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{where}: true or false expected, not {value!r}")
    return value


def _str(value: object, where: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{where}: a string expected, not {value!r}")
    return value


def _pair(value: object, where: str, least: int | None = None
          ) -> tuple[int, int]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{where}: a pair expected, not {value!r}")
    return (_int(value[0], f"{where}[0]", least),
            _int(value[1], f"{where}[1]", least))


def _list(value: object, where: str) -> list:
    if not isinstance(value, list):
        raise ValueError(f"{where}: a list expected, not "
                         f"{type(value).__name__}")
    return value


def _line(value: object, where: str) -> LineEntry:
    entry = _keys(value, where, ("dots", "points", "sign"))
    sign = _int(entry["sign"], f"{where}.sign")
    if sign not in (1, -1):
        raise ValueError(f"{where}.sign: {sign} is not +1 or -1")
    raw = _list(entry["points"], f"{where}.points")
    if len(raw) < 2:
        raise ValueError(f"{where}.points: {len(raw)} points, at least two "
                         f"needed")
    rows = []
    for i, point in enumerate(raw):
        at = f"{where}.points[{i}]"
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError(f"{at}: a [cross, along] pair expected, not "
                             f"{point!r}")
        rows.append([_float(point[0], f"{at}[0]"),
                     _float(point[1], f"{at}[1]")])
    points = np.asarray(rows, np.float64)
    points.setflags(write=False)
    return LineEntry(polyline=points, dots=_int(entry["dots"], f"{where}.dots",
                                              least=1, most=DOTS_MAX),
                     sign=sign)


def _axis(value: object, where: str) -> AxisEntry:
    entry = _keys(value, where, ("cell_px", "device_px", "lines", "measured",
                                 "reason", "verdict"))
    return AxisEntry(
        measured=_bool(entry["measured"], f"{where}.measured"),
        reason=_str(entry["reason"], f"{where}.reason"),
        verdict=_str(entry["verdict"], f"{where}.verdict"),
        device_px=_optional_float(entry["device_px"], f"{where}.device_px"),
        cell_px=_optional_float(entry["cell_px"], f"{where}.cell_px"),
        lines=tuple(_line(line, f"{where}.lines[{i}]") for i, line in
                    enumerate(_list(entry["lines"], f"{where}.lines"))))


def _region(value: object, where: str) -> RegionEntry:
    entry = _keys(value, where, ("axes", "extent_px", "index", "origin_yx"))
    axes = _keys(entry["axes"], f"{where}.axes", AXES)
    return RegionEntry(
        index=_int(entry["index"], f"{where}.index", least=0,
                   most=REGION_INDEX_MAX),
        origin_yx=_pair(entry["origin_yx"], f"{where}.origin_yx"),
        extent_px=_pair(entry["extent_px"], f"{where}.extent_px", least=1),
        rows=_axis(axes["rows"], f"{where}.axes.rows"),
        cols=_axis(axes["cols"], f"{where}.axes.cols"))


def _joint(value: object, where: str) -> JointEntry:
    entry = _keys(value, where, ("position_px", "size_px"))
    size = _float(entry["size_px"], f"{where}.size_px")
    if size == 0.0:
        raise ValueError(f"{where}.size_px: a joint's size is nonzero")
    return JointEntry(position_px=_float(entry["position_px"],
                                         f"{where}.position_px"),
                      size_px=size)


def _span(region: RegionEntry, axis: str,
          shape_px: tuple[int, int]) -> tuple[float, float]:
    """The first and last px centre a line of `axis` crosses in its
    region, clipped to the capture: a rows line runs across scan x."""
    side = 1 if axis == "rows" else 0
    first = max(region.origin_yx[side], 0)
    last = min(region.origin_yx[side] + region.extent_px[side],
               shape_px[side]) - 1
    return float(first), float(last)


def _check(file: SawtoothFile) -> None:
    """The contract that needs no capture, beyond each entry's own form
    (which `read` checks as it parses): unique region indices, a cell size
    on a region's axis exactly where a line stands on it, every line
    spanning its region's extent across its axis, every dropped line under
    k dots (a dropped line keeps a dot of its cell), and no two joints of
    one axis at one position, compared at the fact's float32
    (`data.StepAxis`), as the mapping reads them."""
    seen: set[int] = set()
    k = int(file.declared.cell_dots)
    for at, region in enumerate(file.regions):
        if region.index in seen:
            raise ValueError(f"regions[{at}].index: region {region.index} "
                             f"is listed twice")
        seen.add(region.index)
        for axis in AXES:
            entry = getattr(region, axis)
            if bool(entry.lines) != (entry.cell_px is not None):
                raise ValueError(
                    f"regions[{at}].axes.{axis}.cell_px: "
                    + (f"null where {len(entry.lines)} lines stand"
                       if entry.lines else
                       f"{entry.cell_px} where no line stands"))
            first, last = _span(region, axis, file.capture.shape_px)
            for i, line in enumerate(entry.lines):
                if line.sign == 1 and line.dots >= k:
                    raise ValueError(
                        f"regions[{at}].axes.{axis}.lines[{i}].dots: a "
                        f"dropped line of {line.dots} dots, where a cell "
                        f"has {k} (declared.cell_dots): a dropped line "
                        f"keeps a dot of its cell")
                cross = line.polyline[:, 0]
                if cross.min() > first + EDGE_SLACK_PX \
                        or cross.max() < last - EDGE_SLACK_PX:
                    raise ValueError(
                        f"regions[{at}].axes.{axis}.lines[{i}]: spans "
                        f"{cross.min():.1f}..{cross.max():.1f} px across, "
                        f"its region {first:.0f}..{last:.0f} px")
    for axis in AXES:
        held: dict[float, int] = {}
        for i, joint in enumerate(getattr(file, f"joints_{axis}")):
            at = float(np.float32(joint.position_px))
            if at in held:
                raise ValueError(
                    f"joints.{axis}[{i}].position_px: {joint.position_px} "
                    f"is where joints.{axis}[{held[at]}] stands: two joints "
                    f"of one axis at one position")
            held[at] = i


def _parse(document: object) -> SawtoothFile:
    top = _keys(document, "file", ("capture", "declared", "format", "joints",
                                   "notes", "regions"))
    if top["format"] != FORMAT:
        raise ValueError(f"format: {top['format']!r} is not {FORMAT!r}")
    capture = _keys(top["capture"], "capture",
                    ("channels", "name", "sha256", "shape_px"))
    sha = _str(capture["sha256"], "capture.sha256")
    if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        raise ValueError(f"capture.sha256: {sha!r} is not a sha256 in "
                         f"lower-case hex")
    declared = _keys(top["declared"], "declared",
                     ("cell_dots", "cell_px", "dpi", "dpi_forced",
                      "format_ref"))
    joints = _keys(top["joints"], "joints", AXES)
    if not isinstance(top["notes"], dict):
        raise ValueError("notes: an object expected")
    return SawtoothFile(
        capture=CaptureEntry(
            sha256=sha,
            shape_px=_pair(capture["shape_px"], "capture.shape_px", least=1),
            channels=_int(capture["channels"], "capture.channels", least=1),
            name=_str(capture["name"], "capture.name")),
        declared=Declared(
            dpi=_float(declared["dpi"], "declared.dpi", positive=True),
            dpi_forced=_bool(declared["dpi_forced"], "declared.dpi_forced"),
            format_ref=_str(declared["format_ref"], "declared.format_ref"),
            cell_dots=_int(declared["cell_dots"], "declared.cell_dots",
                           least=1),
            cell_px=_float(declared["cell_px"], "declared.cell_px",
                           positive=True)),
        regions=tuple(_region(region, f"regions[{i}]") for i, region in
                      enumerate(_list(top["regions"], "regions"))),
        joints_rows=tuple(_joint(joint, f"joints.rows[{i}]") for i, joint in
                          enumerate(_list(joints["rows"], "joints.rows"))),
        joints_cols=tuple(_joint(joint, f"joints.cols[{i}]") for i, joint in
                          enumerate(_list(joints["cols"], "joints.cols"))),
        notes=dict(top["notes"]))


def read(path: Path) -> SawtoothFile:
    """The file at `path`, held to the contract that needs no capture;
    a breach raises `ValueError` naming the file and the entry, and a file
    that is not a UTF-8 JSON text (a scan given by mistake) one naming the
    file."""
    path = Path(path)
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"sawtooth file {path}: not a UTF-8 JSON text "
                         f"({exc})") from None
    try:
        file = _parse(document)
        _check(file)
    except ValueError as exc:
        raise ValueError(f"sawtooth file {path}: {exc}") from None
    return file


# ------------------------------------------------------------- the writer
def _axis_json(axis: AxisEntry) -> dict:
    return {
        "measured": bool(axis.measured), "reason": str(axis.reason),
        "verdict": str(axis.verdict),
        "device_px": None if axis.device_px is None
        else float(axis.device_px),
        "cell_px": None if axis.cell_px is None else float(axis.cell_px),
        "lines": [{"points": [[float(c), float(a)] for c, a in line.polyline],
                   "dots": int(line.dots), "sign": int(line.sign)}
                  for line in axis.lines]}


def to_text(file: SawtoothFile) -> str:
    """The file's text: sorted keys, floats by repr, a trailing newline;
    a function of the content alone."""
    document = {
        "format": FORMAT,
        "capture": {"sha256": str(file.capture.sha256),
                    "shape_px": [int(v) for v in file.capture.shape_px],
                    "channels": int(file.capture.channels),
                    "name": str(file.capture.name)},
        "declared": {"dpi": float(file.declared.dpi),
                     "dpi_forced": bool(file.declared.dpi_forced),
                     "format_ref": str(file.declared.format_ref),
                     "cell_dots": int(file.declared.cell_dots),
                     "cell_px": float(file.declared.cell_px)},
        "regions": [{"index": int(region.index),
                     "origin_yx": [int(v) for v in region.origin_yx],
                     "extent_px": [int(v) for v in region.extent_px],
                     "axes": {"rows": _axis_json(region.rows),
                              "cols": _axis_json(region.cols)}}
                    for region in file.regions],
        "joints": {name: [{"position_px": float(joint.position_px),
                           "size_px": float(joint.size_px)}
                          for joint in getattr(file, f"joints_{name}")]
                   for name in AXES},
        "notes": dict(file.notes)}
    return json.dumps(document, sort_keys=True, indent=1,
                      allow_nan=False) + "\n"


def write(file: SawtoothFile, path: Path) -> None:
    """Write `file` to `path`; a file `read` would refuse is refused here,
    with the same `ValueError`."""
    text = to_text(file)
    try:
        _check(_parse(json.loads(text)))
    except ValueError as exc:
        raise ValueError(f"sawtooth file {path}: {exc}") from None
    Path(path).write_text(text, encoding="utf-8")


# ------------------------------------------------- against the declared scan
def check_capture(file: SawtoothFile, capture: data.Capture,
                  format_ref: str) -> None:
    """The file is the scan's: its sha256, shape, dpi, forced flag and
    format are the declared capture's; otherwise `ValueError` naming the
    entry.  The format is compared as the receiver resolves it (the row's
    id, `identity.resolve_format_ref`), so one format spelled in another
    case or by its sugar is the same format."""
    if file.capture.sha256 != capture.capture_id:
        raise ValueError(f"capture.sha256: {file.capture.sha256} is not the "
                         f"scan's {capture.capture_id}")
    if tuple(file.capture.shape_px) != tuple(capture.shape_px):
        raise ValueError(f"capture.shape_px: {list(file.capture.shape_px)} "
                         f"is not the scan's {list(capture.shape_px)}")
    if float(file.declared.dpi) != float(capture.dpi):
        raise ValueError(f"declared.dpi: {file.declared.dpi} is not the "
                         f"scan's {capture.dpi}")
    if bool(file.declared.dpi_forced) != bool(capture.dpi_forced):
        raise ValueError(f"declared.dpi_forced: {file.declared.dpi_forced} "
                         f"is not the scan's {capture.dpi_forced}")
    try:
        filed = resolve_format_ref(file.declared.format_ref).row_id
    except ValueError as exc:
        raise ValueError(f"declared.format_ref: {file.declared.format_ref!r} "
                         f"is no format: {exc}") from None
    if filed != resolve_format_ref(format_ref).row_id:
        raise ValueError(f"declared.format_ref: "
                         f"{file.declared.format_ref!r} is not the "
                         f"decode's {format_ref!r}")


def matched(files: Sequence[tuple[Path, SawtoothFile]],
            captures: Sequence[data.Capture],
            ) -> tuple[tuple[Path, SawtoothFile, data.Capture], ...]:
    """Each read file `(path, file)` with the declared capture its sha256
    names, in the files' order; a file for no declared scan, and a second
    file for one scan, are refused naming the file."""
    by_id = {capture.capture_id: capture for capture in captures}
    taken: dict[str, Path] = {}
    out = []
    for path, file in files:
        capture = by_id.get(file.capture.sha256)
        if capture is None:
            raise ValueError(
                f"sawtooth file {path}: capture {file.capture.sha256} "
                f"is none of the declared scans")
        if capture.capture_id in taken:
            raise ValueError(
                f"sawtooth file {path}: a second file for scan "
                f"{capture.path} (the first: {taken[capture.capture_id]})")
        taken[capture.capture_id] = path
        out.append((path, file, capture))
    return tuple(out)


# ----------------------------------------------------------- the cell size
def mean_cell_px(device_px: float, lines: Sequence[LineEntry], k: int,
                 extent_px: float) -> float:
    """THE CELL SIZE A FILE GIVES an axis of a region that holds `lines`
    (SAWTOOTH-SPLIT-2026-11-26 section 5): the mean cell over the region's
    extent `extent_px` along the axis, whose lines lose
    `D = sum(sign * dots) / k` cells of the measured full cell
    `device_px`: `device_px / (1 + device_px * D / extent_px)`, native px.
    Every writer of a file spells it here; a line is read for its `dots`
    and `sign` alone."""
    lost = sum(int(line.sign) * int(line.dots) for line in lines) / int(k)
    return float(device_px) / (1.0 + float(device_px) * lost
                               / float(extent_px))


# ---------------------------------------------------------------- the fact
def _fact_axis(file: SawtoothFile, axis: str) -> data.StepAxis:
    lines = [(region.index, line) for region in file.regions
             for line in getattr(region, axis).lines]
    joints = getattr(file, f"joints_{axis}")
    return data.StepAxis(
        polylines=tuple(line.polyline.astype(np.float32)
                        for _index, line in lines),
        region=np.asarray([index for index, _line in lines], np.int16),
        dots=np.asarray([line.dots for _index, line in lines], np.int8),
        sign=np.asarray([line.sign for _index, line in lines], np.int8),
        joint_position_px=np.asarray([j.position_px for j in joints],
                                     np.float32),
        joint_size_px=np.asarray([j.size_px for j in joints], np.float32))


def to_fact(file: SawtoothFile) -> data.CaptureSteps:
    """The file as the receiver's fact: its regions (index, corner,
    extent) and per region its two axes' cell sizes (None as NaN), every
    line with its region's index, and the joints."""
    regions = file.regions
    return data.CaptureSteps(
        capture_id=file.capture.sha256, k=int(file.declared.cell_dots),
        region_index=np.asarray([region.index for region in regions],
                                np.int16),
        region_origin_yx=np.asarray([region.origin_yx for region in regions],
                                    np.int64).reshape(-1, 2),
        region_extent_px=np.asarray([region.extent_px for region in regions],
                                    np.int64).reshape(-1, 2),
        cell_px=np.asarray([[math.nan if entry.cell_px is None
                             else float(entry.cell_px)
                             for entry in (region.rows, region.cols)]
                            for region in regions],
                           np.float64).reshape(-1, 2),
        rows=_fact_axis(file, "rows"), cols=_fact_axis(file, "cols"))


# --------------------------------------------------------------- the event
def _axis_word(file: SawtoothFile, axis: str) -> tuple[bool, str]:
    """An axis is measured where any region measured it, its reason
    naming every region that did not; with no region, not measured."""
    if not file.regions:
        return False, NO_REGION_REASON
    entries = [(region.index, getattr(region, axis))
               for region in file.regions]
    return (any(entry.measured for _index, entry in entries),
            "; ".join(f"region {index}: {entry.reason}"
                      for index, entry in entries if not entry.measured))


def _yx_view(points: np.ndarray, axis: str) -> np.ndarray:
    """A fact's polyline as (y, x) columns: a read-only VIEW of the fact's
    own array (rows store [x, y], cols [y, x]), never a copy."""
    view = points[:, ::-1] if axis == "rows" else points[:, :]
    view.flags.writeable = False
    return view


def _axis_mark(file: SawtoothFile, fact: data.CaptureSteps,
               axis: str) -> data.StepsAxisMark:
    steps = getattr(fact, axis)
    entries = [(int(region.index), getattr(region, axis))
               for region in file.regions]
    measured, reason = _axis_word(file, axis)
    return data.StepsAxisMark(
        axis=axis, measured=measured, reason=reason,
        regions=tuple(
            (index, bool(entry.measured), str(entry.reason),
             str(entry.verdict),
             None if entry.device_px is None else float(entry.device_px),
             None if entry.cell_px is None else float(entry.cell_px))
            for index, entry in entries),
        lines_yx=tuple(_yx_view(points, axis) for points in steps.polylines),
        line_sign=tuple(int(sign) for sign in steps.sign),
        line_region=tuple(int(region) for region in steps.region),
        joints=tuple((float(position), float(size))
                     for position, size in zip(steps.joint_position_px,
                                               steps.joint_size_px)))


def to_event(file: SawtoothFile,
             fact: data.CaptureSteps) -> data.StepsMeasured:
    """The event pane A draws a folded file from: `fact` is the file's
    fact as folded (`to_fact`), whose lines and joints the event carries,
    its polylines as read-only (y, x) views of the fact's own arrays, its
    joints as (position, signed size).  Per region and axis the file's
    measured flag, reason, verdict, `device_px` and `cell_px` as the file
    gives them.  An axis is measured where any region of the file measured
    it, its reason naming every region that did not; the capture is
    measured where both axes are."""
    rows, cols = _axis_mark(file, fact, "rows"), _axis_mark(file, fact,
                                                             "cols")
    if not file.regions:
        measured, reason = False, NO_REGION_REASON
    else:
        measured = rows.measured and cols.measured
        reason = "; ".join(f"{mark.axis}: {mark.reason}"
                           for mark in (rows, cols) if mark.reason)
    return data.StepsMeasured(
        capture=str(fact.capture_id), measured=measured, reason=reason,
        k=int(fact.k), rows=rows, cols=cols)
