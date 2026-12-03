"""The detector's profile as the capture's sawtooth file (SAWTOOTH-SPLIT-
2026-11-26 sections 5 and 6): the one place the detector's along
coordinate, a px edge E (the boundary between px E - 1 and E reads E),
becomes native px by centre, E + `detect.PX_EDGE_TO_CENTRE` = E - 1/2, on
every line's points and every joint's position (the cross coordinate is a
px index already), and the one place the axis sign rule resolves a line
no reader could tell.

THE AXIS SIGN RULE (`AXIS_SIGN_MIN_READ`).  One mechanism per axis is what
a print route does: a printer that drops dot lines on an axis drops them
there, a duplicating one duplicates, so per region and axis a line of
sign 0 takes the sign its axis's read lines share, where at least three
were read and all read one sign.  An axis that still holds a line of sign
0 is LEFT OUT of the file: `measured` False, its reason the count, and no
line (`left_out`); the receiver takes every line of a file at its sign.
Its pass still reads the scanner's joints, which no line's sign touches:
they are merged with every other region's as they would be with the axis
standing (`measure.capture_joints`).

THE FILE.  Per region and axis: the gate's verdict, the device pitch the
detector measured (`device_px`, a full cell, where it read one), and
where lines stand the mean cell the window fit looks for (the format's
formula, `sawtooth_file.mean_cell_px`);
each line's points spanning its region across its axis, extended
straight where the detector's bands stop short of the edge
(`spanning`).  A joint's signed size is the reading its sign names: the
doubling reading for a gain, the loss reading otherwise (sign 0
included, said in the notes).  The notes name what was left out and
why, and the dpi the measured cells imply (`implied_dpi`: measured
axes only; a refused axis's reading is printed apart by the command).
"""
from __future__ import annotations

import dataclasses
import math
from collections.abc import Callable, Mapping, Sequence

import numpy as np

from holo.receiver.data import Region
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.sawtooth_file import (AxisEntry, CaptureEntry,
                                             Declared, JointEntry, LineEntry,
                                             RegionEntry, SawtoothFile)

from . import detect, measure

#: THE AXIS SIGN RULE's least number of read lines (the module doc): two
#: readings of random sign agree half the time, three a quarter, so three
#: is the fewest whose agreement says something of the axis rather than
#: of one reading; the content reader's record (every planted sign right
#: on the synthetic rasters, one line wrong on the stepped fixtures,
#: STEP-TERMS-PLAN section 1, "Built on 2026-11-21") makes a wrong reading
#: rare, not impossible.  On page 7 of e049 the columns read 78 of their
#: 101 lines, every one a loss
#: (scratch/e049-steps-port/stage5-cmy8-2400-p7.sign.lines.json).
AXIS_SIGN_MIN_READ: int = 3
#: The `sign_reader` the rule writes on a line it decided.
AXIS_SIGN_READER: str = "axis"
#: The tool's name in the notes.
TOOL: str = "holo.sawtooth"


# ------------------------------------------------------ the axis sign rule
def _axis_sign(lines: Sequence[detect.StepLine]) -> int:
    """The sign the rule gives an axis's unread lines: the one sign of its
    read lines when at least `AXIS_SIGN_MIN_READ` were read; 0 where they
    are fewer or where two signs were read (a mixed axis)."""
    read = [int(line.sign) for line in lines
            if int(line.sign) != detect.SIGN_UNKNOWN]
    if len(read) < AXIS_SIGN_MIN_READ or len(set(read)) != 1:
        return detect.SIGN_UNKNOWN
    return read[0]


def _signed_by_axis(line: detect.StepLine, sign: int,
                    k: int) -> detect.StepLine:
    """An unread line given its axis's sign, in the detector's own reading
    of a signed line (`detect._profile._line`, `line_sign`): a loss keeps
    its residue as its dots and its END, the thinned cell's, which an
    unread line already carries; a gain takes k - residue dots and the END
    of the fattened cell, one cell (`pitch_px`) after the loss reading's,
    the content not having read it ending sooner."""
    if sign != detect.SIGN_GAIN:
        return dataclasses.replace(line, sign=int(sign),
                                   sign_reader=AXIS_SIGN_READER,
                                   dots=int(line.residue))
    moved = []
    for points in (line.polyline, line.polyline_raw):
        points = np.array(points, np.float64).reshape(-1, 2)
        points[:, 1] += float(line.pitch_px)
        moved.append(points)
    return dataclasses.replace(
        line, sign=int(sign), sign_reader=AXIS_SIGN_READER,
        dots=int(k) - int(line.residue), polyline=moved[0],
        polyline_raw=moved[1], stats={**line.stats, "end_reading": "gain"})


def axis_signs(profile: detect.StepProfile) -> detect.StepProfile:
    """THE AXIS SIGN RULE on one region's profile (the module doc): per
    axis, every line of sign 0 takes the axis's sign with reader 'axis'.
    The profile given is not touched; an axis the rule gives no sign to,
    and a profile with none, come back as they are.  Joints are the
    scanner's and keep their own reading."""
    axes = {}
    for name in detect.AXES:
        measured = profile.axis(name)
        sign = _axis_sign(measured.lines)
        if sign == detect.SIGN_UNKNOWN:
            continue
        lines = tuple(
            _signed_by_axis(line, sign, profile.k)
            if int(line.sign) == detect.SIGN_UNKNOWN else line
            for line in measured.lines)
        if any(new is not old for new, old in zip(lines, measured.lines)):
            axes[name] = dataclasses.replace(measured, lines=lines)
    return dataclasses.replace(profile, **axes) if axes else profile


def _unsigned(axis: detect.AxisProfile) -> int:
    """The lines of sign 0 on one region's axis."""
    return sum(1 for line in axis.lines
               if int(line.sign) == detect.SIGN_UNKNOWN)


def left_out(profile: detect.StepProfile) -> detect.StepProfile:
    """Every axis of one region's profile that holds a line of sign 0
    (after `axis_signs`) made `measured` False, its reason the count, with
    no line (its joints are the capture's, `measure.capture_joints`); a
    profile with none comes back as it is."""
    axes = {}
    for name in detect.AXES:
        measured = profile.axis(name)
        unsigned = _unsigned(measured)
        if not unsigned:
            continue
        axes[name] = dataclasses.replace(
            measured, measured=False, lines=(),
            reason=(f"{unsigned} of {len(measured.lines)} lines whose sign "
                    f"no reader could tell"))
    return dataclasses.replace(profile, **axes) if axes else profile


# ------------------------------------------------------------ the geometry
def cross_span(region: Region | RegionEntry, axis: str,
               shape_px: tuple[int, int]) -> tuple[float, float]:
    """The first and last px centre a line of `axis` crosses in its
    region, clipped to the capture: a rows line runs across scan x, a cols
    line across scan y (the reader's own test, `sawtooth_file.read`)."""
    side = 1 if axis == "rows" else 0
    origin = int(region.origin_yx[side])
    first = max(origin, 0)
    last = min(origin + int(region.extent_px[side]), int(shape_px[side])) - 1
    return float(first), float(last)


def along_extent_px(region: Region | RegionEntry, axis: str) -> float:
    """A region's extent along an axis, px: scan y for rows, x for cols."""
    return float(region.extent_px[0 if axis == "rows" else 1])


def _slope(points: np.ndarray) -> float:
    """The least-squares slope d along / d cross of a polyline's points;
    0 where they hold fewer than two distinct cross positions."""
    if np.unique(points[:, 0]).size < 2:
        return 0.0
    return float(np.polyfit(points[:, 0], points[:, 1], 1)[0])


def along_at(points: np.ndarray, cross: np.ndarray) -> np.ndarray:
    """A `[cross, along]` polyline's along position at `cross`: linear
    between its points and continued straight past its ends, at the slope
    of its points' least-squares line (a printed line is straight)."""
    order = np.argsort(points[:, 0], kind="stable")
    c, a = points[order, 0], points[order, 1]
    cross = np.asarray(cross, np.float64)
    slope = _slope(points)
    return np.where(cross < c[0], a[0] + slope * (cross - c[0]),
                    np.where(cross > c[-1], a[-1] + slope * (cross - c[-1]),
                             np.interp(cross, c, a)))


def spanning(points: np.ndarray, first: float, last: float) -> np.ndarray:
    """A `[cross, along]` polyline over exactly [first, last] across: its
    points inside the span, and one point at each edge on its straight
    continuation (`along_at`); read-only float64."""
    points = np.asarray(points, np.float64).reshape(-1, 2)
    inside = points[(points[:, 0] > first) & (points[:, 0] < last)]
    inside = inside[np.argsort(inside[:, 0], kind="stable")]
    edges = np.asarray([first, last], np.float64)
    ends = np.column_stack((edges, along_at(points, edges)))
    out = np.concatenate((ends[:1], inside, ends[1:]))
    out.setflags(write=False)
    return out


def _device_px(axis: detect.AxisProfile) -> float | None:
    pitch = float(axis.device_pitch_px)
    return pitch if math.isfinite(pitch) and pitch > 0.0 else None


def _line_entry(line: detect.StepLine, first: float,
                last: float) -> LineEntry:
    points = np.array(line.polyline, np.float64).reshape(-1, 2)
    points[:, 1] += detect.PX_EDGE_TO_CENTRE
    return LineEntry(polyline=spanning(points, first, last),
                     dots=int(line.dots), sign=int(line.sign))


def _joint_size(joint: detect.Joint) -> float:
    return float(joint.size_if_doubled_px if joint.sign == detect.SIGN_GAIN
                 else joint.size_px)


# ---------------------------------------------------------------- the file
def file_of(parts: measure.Parts, regions: Sequence[Region],
            capture: CaptureEntry, declared: Declared) -> SawtoothFile:
    """The capture's file from its regions' measured profiles (`parts`,
    `measure.measure_capture`, one a region of `regions`), the scan's
    identity and the declared values (the module doc)."""
    by_index = dict(parts)
    signed = {index: axis_signs(profile) for index, profile in parts}
    kept_by_index = {index: left_out(profile)
                     for index, profile in signed.items()}
    left: list[str] = []
    entries = []
    for region in regions:
        index = int(region.region_index)
        axes = {}
        for name in detect.AXES:
            held, axis = by_index[index].axis(name), kept_by_index[index].axis(name)
            first, last = cross_span(region, name, capture.shape_px)
            lines = tuple(_line_entry(line, first, last)
                          for line in axis.lines)
            device = _device_px(held)
            verdict = measure.axis_verdict(signed[index], name)
            axes[name] = AxisEntry(
                measured=bool(axis.measured), reason=str(axis.reason),
                verdict=verdict, device_px=device,
                cell_px=(sawtooth_file.mean_cell_px(
                    device, lines, declared.cell_dots,
                    along_extent_px(region, name))
                    if lines and device is not None else None),
                lines=lines)
            if not axis.measured:
                left.append(f"region {index} {name}: {axis.reason}")
            elif verdict == detect.VERDICT_UNCONFIRMED:
                left.append(f"region {index} {name}: "
                            f"{signed[index].suspicion[name]['reason']}")
        entries.append(RegionEntry(
            index=index,
            origin_yx=(int(region.origin_yx[0]), int(region.origin_yx[1])),
            extent_px=(int(region.extent_px[0]), int(region.extent_px[1])),
            rows=axes["rows"], cols=axes["cols"]))
    joints: dict[str, tuple[JointEntry, ...]] = {}
    unsigned: dict[str, str] = {}
    for name in detect.AXES:
        merged = measure.capture_joints(tuple(signed.items()), name)
        joints[name] = tuple(
            JointEntry(position_px=float(joint.position_px)
                       + detect.PX_EDGE_TO_CENTRE, size_px=_joint_size(joint))
            for joint in merged
            if math.isfinite(_joint_size(joint)) and _joint_size(joint) != 0)
        count = sum(1 for joint in merged if joint.sign == detect.SIGN_UNKNOWN)
        if count:
            unsigned[name] = (f"{count} of {len(merged)} joints with no sign "
                              f"read, written as the loss reading")
        if len(joints[name]) != len(merged):
            left.append(f"joints {name}: {len(merged) - len(joints[name])} "
                        f"of size zero or not finite")
    file = SawtoothFile(capture=capture, declared=declared,
                        regions=tuple(entries), joints_rows=joints["rows"],
                        joints_cols=joints["cols"])
    return dataclasses.replace(file, notes=_notes(file, left, unsigned))


def _notes(file: SawtoothFile, left: Sequence[str],
           unsigned: Mapping[str, str]) -> dict:
    return {"tool": TOOL, "detector": detect.VERSION,
            "left_out": list(left), "joints_unsigned": dict(unsigned),
            "implied_dpi": implied_dpi(file)}


def _median_device(file: SawtoothFile,
                   taken: Callable[[AxisEntry], bool]) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    for name in sawtooth_file.AXES:
        found = [getattr(region, name).device_px for region in file.regions
                 if getattr(region, name).device_px is not None
                 and taken(getattr(region, name))]
        out[name] = float(np.median(found)) if found else None
    return out


def measured_cell_px(file: SawtoothFile) -> dict[str, float | None]:
    """Per axis the median device pitch over the file's measured region
    axes, px (None where none read one)."""
    return _median_device(file, lambda entry: bool(entry.measured))


def refused_cell_px(file: SawtoothFile) -> dict[str, float | None]:
    """Per axis the median device pitch over the region axes refused
    (verdict 'refused': pass 1 or the declared-pitch check) that still
    carry their reading, px (None where there is none)."""
    return _median_device(file, lambda entry: (
        not entry.measured and entry.verdict == detect.VERDICT_REFUSED))


def implied_dpi(file: SawtoothFile,
                cells: Mapping[str, float | None] | None = None,
                ) -> dict[str, float | None]:
    """Per axis the dpi a cell implies: the declared dpi times the cell
    over the declared one, the cell the measured one (`measured_cell_px`)
    unless `cells` are given."""
    cells = measured_cell_px(file) if cells is None else cells
    return {name: (None if cell is None else float(file.declared.dpi) * cell
                   / float(file.declared.cell_px))
            for name, cell in cells.items()}
