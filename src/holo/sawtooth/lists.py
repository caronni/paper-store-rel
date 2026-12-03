"""A line list written as one scan's sawtooth file (SAWTOOTH-SPLIT-
2026-11-26 section 6, `sawtooth SCAN --list LIST`).

The lists, told apart by their `version` (`list_family`):

- the port's (`detect.to_v2_lines`, version `detect.VERSION`) and
  blind.py's (`measure/e049_blind_steps/blind.py`, `BLIND_VERSION`), read
  by `detect.from_v2_lines`: their along coordinate is a px EDGE (the
  package doc of `detect`), moved to native px by centre,
  `detect.PX_EDGE_TO_CENTRE`, on every line and joint;
- the lab's (`experiments/049-stage5-cmy8-dropped-lines/reinsert/`,
  version 2, or no version for version 1), by CENTRE already (their
  `conventions.px`, "integer = pixel centre"): each line one dot of a cell
  of `LAB_K` dots, each joint a loss reading; in a version-1 list the
  wandering column lines are the joints (x the median along position of
  their points, size their `step_px`, none where the list has none).

The file: the survey's regions (`scan.open_scan`); each list line given to
every region it crosses (`crosses`), spanning the region across its axis
(`convert.spanning`), a line that crosses none named in the notes; each
line's sign the list's, or `list_sign` where the list carries none,
which is refused without it (a gain moves the line's END to the
fattened cell's, one cell on, the detector's own reading,
`convert._signed_by_axis`); the device size of each region and
axis from the list's pitch block where it has one, else from the
detector's pass 1 on the region (`detect.suspect_axis`), held to the
declared cell pitch as the measuring mode holds it (`measure.held_pitch`),
and where lines stand the cell size by the format's formula
(`sawtooth_file.mean_cell_px`) on that device size, or on the declared
cell where neither reads one or pass 1's departs (said in the notes, as
the format wants a cell size wherever a line stands); a joint with no
size given the median of the list's other joints, said in the notes, and
refused where no joint has one.  A list of another scan (its
`scan_sha256`) or of another k than the format's is refused.
"""
from __future__ import annotations

import dataclasses
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from holo.receiver.data import Region
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.sawtooth_file import (AxisEntry, JointEntry, LineEntry,
                                             RegionEntry, SawtoothFile)

from . import convert, detect, measure
from .scan import Scan

#: blind.py's list version (`measure/e049_blind_steps/blind.py` VERSION).
BLIND_VERSION: str = "e049-blind-1"
#: The lab's version-2 lists carry this `version`; its version-1 lists
#: carry none.
LAB_V2_VERSION: int = 2
#: The lab's cell is two dots (`conventions.pitch_px`: "the full cell
#: pitch between lines (2 w)").
LAB_K: int = 2
#: `--list-sign`'s words.
LIST_SIGNS: dict[str, int] = {"loss": detect.SIGN_LOSS,
                              "gain": detect.SIGN_GAIN}
#: The verdict a list's file writes on every axis.
LIST_VERDICT: str = "list"


@dataclass(frozen=True)
class _Line:
    """One list line by centre over the capture: `[cross, along]` points,
    its residue (dots modulo a cell read as a loss), dots and sign (0 where
    the list carries none), and its own cell pitch where the list gives
    one."""

    axis: str
    points: np.ndarray
    residue: int
    dots: int
    sign: int
    pitch_px: float | None


@dataclass(frozen=True)
class _Joint:
    axis: str
    position_px: float
    size_px: float | None


def list_family(listed: Mapping) -> str:
    """'edge' for a list in the detector's px-edge coordinates (the
    port's, blind.py's), 'lab-v2' or 'lab-v1' for the lab's (by centre);
    anything else is refused."""
    version = listed.get("version")
    if version in (detect.VERSION, BLIND_VERSION):
        return "edge"
    if version == LAB_V2_VERSION:
        return "lab-v2"
    if (version is None and "rows" in listed and "cols" in listed
            and "joints" not in listed):
        return "lab-v1"
    raise ValueError(f"a line list of version {version!r} is none this "
                     f"reads (the port's {detect.VERSION!r}, blind.py's "
                     f"{BLIND_VERSION!r}, the lab's 2 or 1)")


def _stated_k(listed: Mapping) -> int | None:
    profile = listed.get("steps_profile")
    if profile and "k" in profile:
        return int(profile["k"])
    k = listed.get("params", {}).get("k")
    return None if k is None else int(k)


def _finite(value: object) -> float | None:
    if value is None:
        return None
    number = float(value)
    return number if math.isfinite(number) else None


def _edge_items(listed: Mapping, k: int
                ) -> tuple[list[_Line], list[_Joint], dict[str, float | None]]:
    """The port's or blind.py's list by centre (the module doc), with the
    device pitch of its pitch block per axis."""
    profile = dataclasses.replace(detect.from_v2_lines(listed), k=int(k))
    shift = detect.PX_EDGE_TO_CENTRE
    lines, joints, device = [], [], {}
    for name in detect.AXES:
        axis = profile.axis(name)
        for line in axis.lines:
            points = np.array(line.polyline, np.float64).reshape(-1, 2)
            points[:, 1] += shift
            lines.append(_Line(name, points, int(line.residue),
                               int(line.dots), int(line.sign),
                               _finite(line.pitch_px)))
        for joint in axis.joints:
            size = (joint.size_if_doubled_px if joint.sign == detect.SIGN_GAIN
                    else joint.size_px)
            joints.append(_Joint(name, float(joint.position_px) + shift,
                                 _finite(size)))
        block = listed.get("pitch", {}).get(name)
        device[name] = (None if block is None
                        else _finite(block.get("device_pitch_z2_px")))
    return lines, joints, device


def _lab_items(listed: Mapping, family: str
               ) -> tuple[list[_Line], list[_Joint], dict[str, float | None]]:
    """The lab's list as it is (the module doc); it has no pitch block."""
    lines = []
    for name in detect.AXES:
        for rec in listed[name]["lines"]:
            if family == "lab-v1" and name == "cols" and rec.get("wandering"):
                continue
            lines.append(_Line(name, np.asarray(rec["points"], np.float64)
                               .reshape(-1, 2), 1, 1, detect.SIGN_UNKNOWN,
                               None))
    joints = []
    if family == "lab-v1":
        for rec in listed["cols"]["lines"]:
            if rec.get("wandering"):
                points = np.asarray(rec["points"], np.float64).reshape(-1, 2)
                joints.append(_Joint("cols", float(np.median(points[:, 1])),
                                     _finite(rec.get("step_px"))))
    else:
        axis = listed["joints"].get("axis", "cols")
        if axis not in detect.AXES:
            raise ValueError(f"the lab list's joints lie on axis {axis!r}, "
                             f"neither rows nor cols")
        joints = [_Joint(axis, float(rec["x_px"]), _finite(rec.get("loss_px")))
                  for rec in listed["joints"]["lines"]]
    return lines, joints, {name: None for name in detect.AXES}


def _items(listed: Mapping, scan: Scan
           ) -> tuple[str, list[_Line], list[_Joint], dict[str, float | None]]:
    family = list_family(listed)
    sha = listed.get("scan_sha256")
    if sha is not None and sha != scan.capture.capture_id:
        raise ValueError(f"the list is of scan {sha}, not of "
                         f"{scan.capture.capture_id}")
    if family != "edge":
        if scan.k != LAB_K:
            raise ValueError(f"the lab's lists model a cell of {LAB_K} dots; "
                             f"the format has {scan.k}")
        return (family, *_lab_items(listed, family))
    stated = _stated_k(listed)
    if stated is not None and stated != scan.k:
        raise ValueError(f"the list was measured at k = {stated}, the format "
                         f"has k = {scan.k}")
    return (family, *_edge_items(listed, scan.k))


def crosses(points: np.ndarray, region: Region, axis: str,
            shape_px: tuple[int, int]) -> bool:
    """Does a `[cross, along]` line, continued straight
    (`convert.along_at`), pass through the region over its span across
    the axis?"""
    first, last = convert.cross_span(region, axis, shape_px)
    inside = points[(points[:, 0] > first) & (points[:, 0] < last), 0]
    values = convert.along_at(points, np.concatenate(([first, last], inside)))
    side = 0 if axis == "rows" else 1
    low = max(int(region.origin_yx[side]), 0)
    high = min(int(region.origin_yx[side]) + int(region.extent_px[side]),
               int(shape_px[side])) - 1
    return bool(values.max() >= low and values.min() <= high)


def _signed(line: _Line, list_sign: str | None, k: int,
            cell_px: float | None) -> tuple[np.ndarray, int, int]:
    """A line's points, dots and sign: the list's where it carries one;
    else `list_sign`'s, a loss keeping the loss reading's END and its
    residue as its dots, a gain its END one cell on (`cell_px`) and k -
    residue dots (the detector's reading, `convert._signed_by_axis`)."""
    if line.sign != detect.SIGN_UNKNOWN:
        return line.points, line.dots, line.sign
    sign = LIST_SIGNS[str(list_sign)]
    if sign == detect.SIGN_LOSS:
        return line.points, line.residue, sign
    if cell_px is None:
        raise ValueError(f"a {line.axis} line given the gain sign has no "
                         f"cell pitch in the list and its region none held "
                         f"to the declared pitch")
    points = line.points.copy()
    points[:, 1] += float(cell_px)
    return points, int(k) - int(line.residue), sign


def _device_px(scan: Scan, region: Region, axis: str,
               listed: float | None, planes: Sequence[np.ndarray],
               workers: int = 1) -> tuple[float | None, str]:
    """A region's device pitch on an axis: the list's, else pass 1's on
    the region's crop held to the declared cell pitch as the measuring
    mode holds it (`measure.held_pitch`: a lock on the dot pitch reads k
    times too small); none, with the reason, where pass 1 reads none or
    the one it reads departs.  Pass 1's bands run on `workers` threads."""
    if listed is not None:
        return listed, ""
    y0, y1, x0, x1 = measure.region_box(region, scan.capture.shape_px)
    record = detect.suspect_axis(tuple(plane[y0:y1, x0:x1]
                                       for plane in planes), axis, scan.k,
                                 workers=workers)
    pitch = _finite(record.get("pitch")) if record["measured"] else None
    if pitch is None:
        return None, f"pass 1 read no device pitch: {record['reason']}"
    if not measure.held_pitch(pitch, scan.declared_px):
        return None, (f"pass 1: "
                      f"{measure.departure_reason(pitch, scan.declared_px)}")
    return pitch, ""


def _sized(joints: Sequence[_Joint]) -> tuple[list[_Joint], int]:
    """Every joint with a size: one with none given the median of the
    others' (refused where none has one); and how many were given it."""
    sizes = [joint.size_px for joint in joints if joint.size_px is not None]
    missing = len(joints) - len(sizes)
    if missing and not sizes:
        raise ValueError(f"{missing} joints of the list carry no size and "
                         f"none carries one")
    median = float(np.median(sizes)) if sizes else None
    return ([dataclasses.replace(joint, size_px=median)
             if joint.size_px is None else joint for joint in joints],
            missing)


def file_of_list(listed: Mapping, scan: Scan, list_sign: str | None,
                 name: str, workers: int = 1) -> SawtoothFile:
    """The scan's file from a line list (the module doc); `name` names the
    list in the notes; `workers` the threads pass 1's bands run on where a
    region's device size is read (`_device_px`), which change nothing."""
    family, lines, joints, listed_device = _items(listed, scan)
    unsigned = sum(1 for line in lines if line.sign == detect.SIGN_UNKNOWN)
    if unsigned and list_sign is None:
        raise ValueError(f"{unsigned} of {len(lines)} lines of the list "
                         f"carry no sign: give --list-sign loss or gain")
    joints, median_sized = _sized(joints)
    shape = scan.capture.shape_px
    planes: tuple[np.ndarray, ...] | None = None
    notes_device: list[str] = []
    given: set[int] = set()
    entries = []
    for region in scan.regions:
        axes = {}
        for axis in detect.AXES:
            if listed_device[axis] is None and planes is None:
                planes = scan.planes()
            device, why = _device_px(scan, region, axis, listed_device[axis],
                                     planes or (), workers)
            if why:
                notes_device.append(f"region {region.region_index} {axis}: "
                                    f"{why}; a cell size where lines stand "
                                    f"from the declared cell")
            first, last = convert.cross_span(region, axis, shape)
            found = []
            for number, line in enumerate(lines):
                if line.axis != axis or not crosses(line.points, region,
                                                    axis, shape):
                    continue
                given.add(number)
                points, dots, sign = _signed(line, list_sign, scan.k,
                                             line.pitch_px or device)
                found.append(LineEntry(
                    polyline=convert.spanning(points, first, last),
                    dots=int(dots), sign=int(sign)))
            found = tuple(found)
            axes[axis] = AxisEntry(
                measured=True, reason="", verdict=LIST_VERDICT,
                device_px=device,
                cell_px=(sawtooth_file.mean_cell_px(
                    float(scan.declared_px) if device is None else device,
                    found, scan.k, convert.along_extent_px(region, axis))
                    if found else None),
                lines=found)
        entries.append(RegionEntry(
            index=int(region.region_index),
            origin_yx=(int(region.origin_yx[0]), int(region.origin_yx[1])),
            extent_px=(int(region.extent_px[0]), int(region.extent_px[1])),
            rows=axes["rows"], cols=axes["cols"]))
    file = SawtoothFile(
        capture=scan.capture_entry(), declared=scan.declared(),
        regions=tuple(entries),
        joints_rows=tuple(JointEntry(j.position_px, float(j.size_px))
                          for j in joints if j.axis == "rows"),
        joints_cols=tuple(JointEntry(j.position_px, float(j.size_px))
                          for j in joints if j.axis == "cols"))
    notes = {"tool": convert.TOOL, "list": str(name), "list_family": family,
             "signs": (f"{unsigned} of {len(lines)} lines given the sign "
                       f"--list-sign {list_sign}" if unsigned
                       else "every line the list's"),
             "device_px": ("the list's pitch block"
                           if all(v is not None for v in
                                  listed_device.values())
                           else "the detector's pass 1 on each region"),
             "device_px_unread": notes_device,
             "left_out": [f"{line.axis} line at along "
                          f"{float(np.median(line.points[:, 1])):.1f} px: "
                          f"crosses no survey region"
                          for number, line in enumerate(lines)
                          if number not in given],
             "joints_sized_by_median": (
                 f"{median_sized} joints with no size given the median of "
                 f"the others" if median_sized else ""),
             "implied_dpi": convert.implied_dpi(file)}
    return dataclasses.replace(file, notes=notes)


def read_list(path: Path) -> Mapping:
    """The list at `path`, JSON."""
    return json.loads(Path(path).read_text(encoding="utf-8"))
