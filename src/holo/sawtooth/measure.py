"""The step detector's measuring half on one capture: the print's dropped
or repeated dot lines (D) and the scanner's joints (S), read from its
native planes over its survey's regions (SAWTOOTH-SPLIT-2026-11-26
section 6, "Measure"; STEP-TERMS-PLAN.md section 4, "The detector's job").
What it measures becomes the capture's sawtooth file through
`convert.file_of`.

THE MEASUREMENT.  The detector (`detect.measure_profile`) runs over
every survey region in turn, each pass's bands on `workers` threads
(`detect._band.run_bands`; one, the default, runs them one after the
other), on the native planes the survey itself opens
(`survey.native_view`: r, g, b for a colour capture, the one plane of a
grey one).  The regions are CROPS of that one raster --
`Region.origin_yx` and `extent_px` are native px of the capture
(`survey.survey_capture`) -- so each region is measured on its own crop
with its corner as `origin_yx`, and every position the profile writes is
the capture's native px: a capture's fragments may lie at different turns
on the platen, and the detector assumes one lattice per raster (one
pitch, one tilt per band).  k, the dots per cell, is the format's
(`color_sites.cell_dots_of`).  Per region the lines keep their region
index; the joints, which are the scanner's and so the capture's, are
merged across regions into one list per scan axis (`capture_joints`).

THE DECLARED-PITCH CHECK.  The detector takes no dpi by design, so a
lattice it locks at another pitch than the format's -- the plain line at
the DOT pitch p / k, which its refinement keeps with departure 0 and no
pass-1 bound covers (STEP-TERMS-PLAN section 1, "The port") -- is caught
here, where the declared cell pitch is known: the format's cell pitch at
the capture's dpi, the pitch `place.region_frame` builds every frame on.
A region's axis whose measured device pitch departs from it by more than
`DECLARED_PITCH_TOLERANCE` is measured False with both pitches in its
reason, and holds no line and no joint (`held_to_declared`).

THE SCHEDULE GATE (2026-11-23, the owner's order: "if we don't have a
suspicion for sawtooth, the exclusive and expensive 5' run should not
even happen"; STEP-TERMS-PLAN section 1, "The schedule gate") decides
the LINES.  Per region the detector's pass 1 runs on both axes first,
and pass 2 on every axis pass 1 measures
(`detect.measure_profile(..., schedule_only=True)`); the lines are kept
only on an axis whose pass-1 verdict is a schedule: the plain spectral
line off the device line by at least `SCHEDULE_MIN_DEPARTURE` in every
band alike (`detect._params`, "the schedule gate").  After pass 2 a
second barrier at no cost: an axis with a schedule and fewer than
`SCHEDULE_MIN_STRONG_TRACKS` strong dropped tracks keeps no line,
verdict 'unconfirmed' (`confirmed`).

THE JOINTS, ALWAYS (2026-11-27, the owner: "if sawtooth is run, it
probably should always independently determin if there are scanner
joints, and express those, even if there is no D";
SAWTOOTH-TRUTH-2026-11-27 section 3.5).  Every axis pass 2 reads keeps
its joints, on both scan axes, whatever the gate and the barrier do to
its lines; only the declared-pitch check takes them, since an axis
locked at another pitch than the declared cell reads every step modulo
the wrong cell.  The regions' joints are merged into one list per scan
axis (`capture_joints`): where two or more regions cover a joint's scan
position (`covers`), at least two of them must read it within one
device cell; where one region alone covers it, its reading stands.
Nothing of one capture is carried to another.  So pass 2 runs on a
healthy page too.  On a page lying square to the scanner a printed line
and a joint of a whole number of dots are one step, fixed in both frames:
the blind detector can write a printed line as a joint, and a joint it
reads as a line is lost with that line where the axis's lines do not
pass the gate.  The reading of the certified tiles under `--facts`, which
tells the two by their form, settles those places
(SAWTOOTH-TRUTH-2026-11-27 sections 3.3 and 3.4).  The library's
analysis is unchanged by the gate: an axis is analysed exactly as
without it, and loses only its lines where the verdict is no schedule.

`measure_capture` is the composition: every region's profile through the
gate, the barrier and the declared-pitch check.  It reads no store and no
clock and draws nothing, so its result is a function of the pixels, the
regions, k and the declared pitch alone, the same for any count of
workers.
"""
from __future__ import annotations

import dataclasses
from collections.abc import Sequence
from fractions import Fraction

import numpy as np

from holo.receiver.data import Capture, Region
from holo.receiver.lib.decimate import as_fraction

from . import detect
from .detect import _params as step_params

#: THE DECLARED-PITCH CHECK's bound on |measured device pitch / declared
#: cell pitch - 1| per region and axis (the module doc).  Measured
#: 2026-11-21: page 7 of e049 at 2400 dpi reads 8.0078 and 8.0244 px
#: against the declared 8.0 (0.10 % and 0.31 %); the 38 clean sim
#: captures the slow lane decodes read their declared pitch to 2e-5
#: (scratch/e049-steps-row/clean_sims.json); a lock at j p / k (j < k)
#: departs by at least 1 / k (0.50 at k = 2 and 0.33 at k = 3, the
#: formats' k; 0.25 at k = 4, 0.17 at k = 6), a lock at a multiple of the
#: cell by 1.0 or more.  0.15 is under the smallest of those for every
#: k <= 6 and about fifty times page 7's departure; it is also past the
#: 6 % the placement's pose gate allows on an axis without lines
#: (`pose.PITCH_TOLERANCE`), so it refuses nothing placement could use.
DECLARED_PITCH_TOLERANCE: float = 0.15

#: A region's profile in survey order: (its survey region index, the
#: detector's `StepProfile` of its crop, positions in native px).
Parts = tuple[tuple[int, detect.StepProfile], ...]


# ---------------------------------------------------------- the measurement
def region_box(region: Region,
               shape_hw: tuple[int, int]) -> tuple[int, int, int, int]:
    """A region's native crop (y0, y1, x0, x1), clipped to the capture:
    its corner and extent are native px (`survey.survey_capture`)."""
    y0, x0 = (int(value) for value in region.origin_yx)
    height, width = (int(value) for value in region.extent_px)
    return (max(0, y0), min(int(shape_hw[0]), y0 + height),
            max(0, x0), min(int(shape_hw[1]), x0 + width))


def measure_regions(planes: Sequence[np.ndarray],
                    regions: Sequence[Region], k: int,
                    workers: int = 1) -> Parts:
    """Every region's profile, in survey order, through THE SCHEDULE GATE
    (the module doc): pass 2 on every axis pass 1 measures, the lines kept
    only on the axes with a schedule, then the strong-track barrier
    (`confirmed`); each pass's bands on `workers` threads."""
    shape = tuple(int(value) for value in planes[0].shape)
    out = []
    for region in regions:
        y0, y1, x0, x1 = region_box(region, shape)
        crops = tuple(plane[y0:y1, x0:x1] for plane in planes)
        profile = detect.measure_profile(crops, k, origin_yx=(y0, x0),
                                         schedule_only=True, workers=workers)
        out.append((int(region.region_index), confirmed(profile)))
    return tuple(out)


def verdict_of(profile: detect.StepProfile, axis: str) -> str | None:
    """The schedule gate's verdict on one region's axis, None where the
    profile carries none (k = 1, where pass 1 never ran)."""
    record = profile.suspicion.get(axis)
    return None if record is None else str(record["verdict"])


def axis_verdict(profile: detect.StepProfile, axis: str) -> str:
    """The word the file writes on one region's axis: the gate's verdict
    where the axis is measured, 'refused' where pass 1 or the
    declared-pitch check refused it, '' where pass 1 never ran."""
    verdict = verdict_of(profile, axis)
    if verdict is None:
        return ""
    return verdict if profile.axis(axis).measured else detect.VERDICT_REFUSED


def confirmed(profile: detect.StepProfile) -> detect.StepProfile:
    """THE SECOND BARRIER (the module doc) on one region's gated profile:
    an axis whose pass 2 ran on a schedule and found fewer than
    `SCHEDULE_MIN_STRONG_TRACKS` strong dropped tracks keeps its pitches
    and its joints and loses its lines, its verdict 'unconfirmed'.  A
    profile the barrier changes nothing on comes back as it is."""
    axes, suspicion = {}, dict(profile.suspicion)
    for name in detect.AXES:
        record = suspicion.get(name)
        measured = profile.axis(name)
        if (record is None or record["verdict"] != detect.VERDICT_SCHEDULE
                or not measured.measured):
            continue
        strong = int(record.get("strong_dropped_tracks") or 0)
        if strong >= step_params.SCHEDULE_MIN_STRONG_TRACKS:
            continue
        why = (f"unconfirmed: {strong} strong dropped tracks after pass 2, "
               f"under {step_params.SCHEDULE_MIN_STRONG_TRACKS}")
        suspicion[name] = dict(record, verdict=detect.VERDICT_UNCONFIRMED,
                               reason=why)
        axes[name] = dataclasses.replace(
            measured, lines=(),
            notes=tuple(measured.notes) + (f"{name}: {why}",))
    if not axes:
        return profile
    return dataclasses.replace(profile, suspicion=suspicion, **axes)


def declared_pitch_px(capture: Capture, pitch_in: Fraction) -> float:
    """The declared cell pitch in native px: the format's cell pitch at
    the capture's dpi, the expression `place.region_frame` frames on."""
    return float(as_fraction(capture.dpi) * pitch_in)


def pitch_departure(pitch_px: float, declared_px: float) -> float:
    """|pitch / declared - 1|, not a number where the pitch is not."""
    return abs(float(pitch_px) / float(declared_px) - 1.0)


def held_pitch(pitch_px: float, declared_px: float) -> bool:
    """THE DECLARED-PITCH CHECK on one device pitch (the module doc): its
    departure from `declared_px` is at most `DECLARED_PITCH_TOLERANCE`; a
    pitch that is not finite never passes."""
    return pitch_departure(pitch_px, declared_px) <= DECLARED_PITCH_TOLERANCE


def departure_reason(pitch_px: float, declared_px: float) -> str:
    """The words a device pitch the check refuses is refused with, naming
    both pitches and the departure."""
    return (f"the measured device pitch ({float(pitch_px):.3f} px) departs "
            f"from the declared cell pitch ({float(declared_px):.3f} px, the "
            f"format's at the capture's dpi) by "
            f"{pitch_departure(pitch_px, declared_px):.1%}, more than "
            f"{DECLARED_PITCH_TOLERANCE:.0%}")


def held_to_declared(profile: detect.StepProfile,
                     declared_px: float) -> detect.StepProfile:
    """THE DECLARED-PITCH CHECK on one region's profile (the module doc):
    every measured axis whose device pitch fails it (`held_pitch`) becomes
    `measured` False with the reason naming both pitches
    (`departure_reason`), its lines and joints dropped (its pitches kept
    as the evidence); the profile is `measured` False where an axis is
    not.  A profile every measured axis of which passes comes back as it
    is."""
    axes = {}
    for name in detect.AXES:
        measured = profile.axis(name)
        pitch = float(measured.device_pitch_px)
        if not measured.measured or held_pitch(pitch, declared_px):
            continue
        axes[name] = dataclasses.replace(
            measured, measured=False, lines=(), joints=(),
            reason=departure_reason(pitch, declared_px))
    if not axes:
        return profile
    checked = dataclasses.replace(profile, **axes)
    bad = [f"{name}: {checked.axis(name).reason}" for name in detect.AXES
           if not checked.axis(name).measured]
    return dataclasses.replace(checked, measured=False, reason="; ".join(bad))


def measure_capture(planes: Sequence[np.ndarray], regions: Sequence[Region],
                    k: int, declared_px: float, workers: int = 1) -> Parts:
    """The capture's profile from its native planes and its survey's
    regions through THE SCHEDULE GATE, each region held to the declared
    cell pitch `declared_px`, the bands on `workers` threads; pure over its
    arguments, `workers` changing nothing (the module doc)."""
    return tuple((index, held_to_declared(profile, declared_px))
                 for index, profile in measure_regions(planes, regions, k,
                                                       workers))


# ------------------------------------------------------------- the joints
def _bands(joint: detect.Joint) -> int:
    return int(joint.stats.get("bands") or 0)


def covers(profile: detect.StepProfile, axis: str,
           position_px: float) -> bool:
    """Whether one region could read a joint of `axis` at the scan
    position `position_px` (native px, the profile's along coordinate):
    its axis measured and the position inside its field along the axis,
    the detector's edge guard taken off (`_params.EDGE_GUARD_CELLS`: a
    step nearer the field's edge is not taken there).  An axis whose field
    was not read covers nothing."""
    measured = profile.axis(axis)
    if not measured.measured:
        return False
    first, last = (float(value) for value in measured.field_px)
    edge = step_params.EDGE_GUARD_CELLS * float(measured.device_pitch_px)
    return first + edge <= float(position_px) <= last - edge


def capture_joints(parts: Parts, axis: str) -> tuple[detect.Joint, ...]:
    """One scan axis's joints over every region, as the capture's list.

    A joint is the scanner's: a band of the sensor lost or doubled at one
    scan column (or row), across every region it crosses, so the regions
    that cover its position each read it.  Two readings within one device
    cell of each other (`_params.JOINT_DEDUPE_CELLS`, the detector's own
    rule for two scan-frame candidates, at the larger of the two regions'
    device pitches) are one joint: the reading measured in more bands is
    kept (ties: the earlier region, the survey's larger), and where two
    readings name opposite signs the kept one's sign becomes unknown, with
    the reason, never a silent pick.  THE AGREEMENT (the module doc): a
    joint stands on the regions that cover the kept reading's position
    (`covers`) and those that read it; where that is one region, its
    reading stands, where it is more, a joint read by fewer than two
    distinct regions is dropped.  Every measured region's reading counts,
    whatever became of its lines.  Sorted by position."""
    found = []
    for order, (region_index, profile) in enumerate(parts):
        measured = profile.axis(axis)
        if not measured.measured:
            continue
        for joint in measured.joints:
            found.append((float(joint.position_px), order, region_index,
                          float(measured.device_pitch_px), joint))
    found.sort(key=lambda row: (row[0], row[1]))
    groups: list[list[tuple]] = []
    for row in found:
        if groups:
            last = groups[-1][-1]
            reach = step_params.JOINT_DEDUPE_CELLS * max(last[3], row[3])
            if row[0] - last[0] < reach:
                groups[-1].append(row)
                continue
        groups.append([row])
    merged = []
    for group in groups:
        kept = min(group, key=lambda row: (-_bands(row[4]), row[1]))
        readers = {row[2] for row in group}
        seen_by = readers | {index for index, profile in parts
                             if covers(profile, axis, kept[0])}
        if len(seen_by) > 1 and len(readers) < 2:
            continue
        joint = kept[4]
        signs = {row[4].sign for row in group
                 if row[4].sign != detect.SIGN_UNKNOWN}
        if len(signs) > 1:
            others = ", ".join(f"region {row[2]} {row[4].sign:+d}"
                               for row in group)
            joint = dataclasses.replace(
                joint, sign=detect.SIGN_UNKNOWN,
                sign_reader=f"conflict across regions: {others}")
        merged.append(joint)
    return tuple(merged)
