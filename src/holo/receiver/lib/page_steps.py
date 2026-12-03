"""A capture's step profile read into one window: its two slices.

STEP-TERMS-PLAN section 5, `steps_in_window`: PIXEL TO CELL for the
profile's lines (`CaptureSteps`, native px by centre) through the
mapping's `to_cells`, the stepped cell the cell whose edge the END falls
on, corrected by the term itself until no cell moves
(`page_terms.assign_steps`), and the joints crossing the window, kept in
native px.  Split beside `lib/page_map` along its seam (the mapping
there; the profile read through it here, by placement's fit and by the
sawtooth command's read-back, from STEP-TERMS-PLAN F3); the terms' sums
are `lib/page_terms`'.  Nothing here imports the data model: the profile
is duck-typed to `data.CaptureSteps`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Callable

import numpy as np
from scipy import ndimage

from . import page_terms
from .page_map import (NO_TERMS, Pose, crop_frame, device_joints_in,
                       planned_span, to_cells, to_pixels, window_terms)
# The mapping's refusal of what a capture's lines or joints cannot do in a
# window, named here for the fit that reads them (`plugins/pose`), which
# names no part of the terms' arithmetic (pinned, `test_h3_page_map_terms`).
from .page_terms import TermsRefused  # noqa: F401


@dataclass(frozen=True)
class WindowSteps:
    """`steps_in_window`'s answer: the window's two slices in
    `data.Placement`'s form (`()` where a slice holds nothing; a print
    slice carries k after its two axes; the joints the profile's own
    numbers, native px by centre) and `pose`, the pose it was given
    carrying those terms in its own raster (the crop's lookup space),
    gauged over the window's planned cells, which is the pose placement
    fits, samples and refines (STEP-TERMS-PLAN F3); with neither slice,
    the bare pose."""

    print_steps: tuple
    scan_joints: tuple
    pose: Pose
    #: Per local axis, one device cell's length in the given pose's cells,
    #: from the window's lines (`page_terms.device_cell`), None on an axis
    #: with fewer than two; the pitch the pose should carry is
    #: `line_pitch_scale`'s.
    device_cells_yx: tuple[float | None, float | None] = (None, None)


@dataclass(frozen=True)
class AxisLines:
    """One scan axis of a profile as `steps_in_window` reads it: the lines'
    `[cross, along]` polylines (native px by centre), dots and signs, the
    joints' positions and signed sizes, the fields of `data.StepAxis` it
    reads and no other."""

    polylines: tuple[np.ndarray, ...]
    dots: np.ndarray
    sign: np.ndarray
    joint_position_px: np.ndarray
    joint_size_px: np.ndarray


@dataclass(frozen=True)
class NearLines:
    """The lines and joints of a profile near one window (`lines_near`):
    `rows` the lines along scan y and the joints at a scan row, `cols` the
    others, as `data.CaptureSteps` holds them."""

    rows: AxisLines
    cols: AxisLines

    @property
    def empty(self) -> bool:
        return not any(len(axis.polylines) or len(axis.joint_position_px)
                       for axis in (self.rows, self.cols))


@dataclass(frozen=True)
class WindowProfile:
    """The capture's step profile as one window's fit reads it
    (STEP-TERMS-PLAN F3): the lines and joints near the window
    (`NearLines`, native px by centre), k, the level's scale and the crop's
    origin in level px, from which `steps_in_window` reads them into the
    filtered crop's lookup space (`plugins/pose._with_terms`).  Moved here
    from `plugins/pose` on 2026-11-21, unchanged, when that module reached
    its line cap; `pose.WindowProfile` names this class."""

    lines: NearLines
    cell_dots: int
    scale: Fraction
    crop_origin_yx: tuple[int, int]


def _crosses(polyline: np.ndarray, cross: tuple[float, float],
             along: tuple[float, float]) -> bool:
    """Does a `[cross, along]` polyline pass through the box?  Linear
    between its points and held at its ends (`np.interp`)."""
    points = np.asarray(polyline, np.float64).reshape(-1, 2)
    if not len(points):
        return False
    order = np.argsort(points[:, 0], kind="stable")
    c, a = points[order, 0], points[order, 1]
    values = np.concatenate((a[(c >= cross[0]) & (c <= cross[1])],
                             np.interp(cross, c, a)))
    return bool(values.max() >= along[0] and values.min() <= along[1])


def _axes_in(profile: object, box_native: tuple[float, float, float, float]):
    """Per scan axis of a profile (rows, then cols): the axis, its cross
    range and its along range of the box `(y0, y1, x0, x1)`."""
    y0, y1, x0, x1 = box_native
    return ((profile.rows, (x0, x1), (y0, y1)),
            (profile.cols, (y0, y1), (x0, x1)))


def _lines_in(axis: object, region: int, cross, along):
    return [index for index in range(len(axis.polylines))
            if int(axis.region[index]) == region
            and _crosses(axis.polylines[index], cross, along)]


def lines_near(profile: object, region: int,
               box_native: tuple[float, float, float, float]) -> NearLines:
    """What of a profile (duck-typed `data.CaptureSteps`) a window's pixels
    hold: on each scan axis the lines of survey region `region` crossing
    `box_native` (native px, `(y0, y1, x0, x1)`) and the joints inside its
    along range."""
    out = []
    for axis, cross, along in _axes_in(profile, box_native):
        keep = _lines_in(axis, region, cross, along)
        position = np.asarray(axis.joint_position_px, np.float64)
        joints = np.flatnonzero((position >= along[0])
                                & (position <= along[1]))
        out.append(AxisLines(
            tuple(axis.polylines[index] for index in keep),
            np.asarray(axis.dots)[keep], np.asarray(axis.sign)[keep],
            np.asarray(axis.joint_position_px)[joints],
            np.asarray(axis.joint_size_px)[joints]))
    return NearLines(out[0], out[1])


def region_cell_px(profile: object, region: int
                   ) -> tuple[float | None, float | None]:
    """The cell size a profile (duck-typed `data.CaptureSteps`) gives
    survey region `region` per scan axis (y: its `rows`, x: its `cols`),
    native px; None on an axis where it gives none (not-a-number) and on
    both where the profile does not hold the region."""
    rows = np.flatnonzero(np.asarray(profile.region_index) == int(region))
    if not rows.size:
        return None, None
    found = np.asarray(profile.cell_px, np.float64)[int(rows[0])]
    return tuple(float(value) if np.isfinite(value) else None
                 for value in found)


def _raster_of(scale: Fraction, crop: tuple[tuple[int, int], int],
               ) -> Callable[[np.ndarray], np.ndarray]:
    """Native px by centre into the pose's raster, the crop's lookup space
    (`crop_frame`; the crop's origin and the aperture width it is read
    at)."""
    origin, width = crop
    return lambda native: crop_frame(native, origin, scale, width)


def _line_points(polyline: np.ndarray, axis: int,
                 raster: Callable[[np.ndarray], np.ndarray],
                 cross_span: tuple[float, float],
                 samples: int) -> np.ndarray | None:
    """A profile line's `[cross, along]` polyline (native px), in the
    pose's raster, read at `samples` positions across the window's span
    on the cross axis (linear between its points, as the store's routing
    reads one); None where it does not cross the span."""
    points = np.asarray(polyline, np.float64).reshape(-1, 2)
    if not points.size:
        return None
    native = np.empty_like(points)
    native[:, axis] = points[:, 1]
    native[:, 1 - axis] = points[:, 0]
    mapped = raster(native)
    order = np.argsort(mapped[:, 1 - axis], kind="stable")
    cross, along = mapped[order, 1 - axis], mapped[order, axis]
    low = max(cross_span[0], float(cross[0]))
    high = min(cross_span[1], float(cross[-1]))
    if high < low:
        return None
    at = np.linspace(low, high, max(1, int(samples)))
    out = np.empty((at.size, 2), np.float64)
    out[:, 1 - axis] = at
    out[:, axis] = np.interp(at, cross, along)
    return out


def steps_in_window(pose: Pose, lines: object, shape_yx: tuple[int, int],
                    cell_dots: int, *, scale: Fraction,
                    crop: tuple[tuple[int, int], int]) -> WindowSteps:
    """PIXEL TO CELL for a capture's profile: the window's two slices.

    `pose` maps the window's LOCAL cells (planned `shape_yx`, from cell
    (0, 0)) to its raster, the filtered crop's lookup space at the level
    of scale `scale` (`crop`: the crop's origin and its aperture width),
    as placement fits it.  Its own terms are not read: the profile
    is what makes them.  `lines` is duck-typed to `data.CaptureSteps`:
    `rows` and `cols`, each with `polylines` (native px by centre,
    `[cross, along]`, at the END of the changed cell), `dots`, `sign`,
    `joint_position_px` and `joint_size_px`; `rows` holds the lines along
    scan y and the joints at a scan row.

    The joints first: those whose scan position lies in the window's
    raster span are kept, as the profile gives them (native px, sorted by
    scan position), and go into the raster with their sizes over the
    scale, to their device positions under the window's gauge
    (`page_map.device_joints_in`, as every reader takes them,
    `page_map.pose_for`).  Then each line: its polyline across the window
    through `to_cells` on the bare pose with those joints, the median of
    its stepped-axis coordinate over the points inside the window giving
    its END e by edge; the stepped cell is round(e - D_w(e)) less one
    (less none on an axis the pose's cells run against the scan), with
    D_w from the lines up to it in one pass under the gauge of the
    window's own lines, repeated until no cell moves
    (`page_terms.assign_steps`, which reads the lines whose END lies
    within `ASSIGN_REACH_CELLS` of the window), a sign and dots carried
    through.  The joints come back in native px, the slice's frame; the
    lines are read where they cross the window, whatever survey region
    they carry.  What the mapping cannot apply raises `TermsRefused`.
    """
    bare = replace(pose, terms=NO_TERMS)
    height, width = int(shape_yx[0]), int(shape_yx[1])
    planned = ((0, 0), (height, width))
    span = planned_span(bare, planned)
    raster = _raster_of(scale, crop)
    joints, native_joints = [], []
    for axis, measured in enumerate((lines.rows, lines.cols)):
        position = np.asarray(measured.joint_position_px, np.float64)
        native = np.zeros((position.size, 2), np.float64)
        native[:, axis] = position
        at = raster(native)[:, axis] if native.size else np.zeros(0)
        keep = np.flatnonzero((at >= span[axis][0]) & (at <= span[axis][1]))
        keep = keep[np.argsort(position[keep], kind="stable")]
        kept = (position[keep],
                np.asarray(measured.joint_size_px, np.float64)[keep])
        native_joints.append(kept)
        joints.append(device_joints_in(*kept, axis, raster, scale,
                                       span[axis]))
    none = (np.zeros(0, np.int64),) * 3
    scan_only = replace(bare, terms=window_terms(
        bare, (none, none), tuple(joints), planned, None))
    inverse = np.linalg.inv(bare.matrix())
    found: list[list[tuple[float, int, int]]] = [[], []]
    reverse = [False, False]
    for axis, measured in enumerate((lines.rows, lines.cols)):
        local = int(np.argmax(np.abs(inverse[:, axis])))
        other = 1 - local
        reverse[local] = bool(inverse[local, axis] < 0.0)
        for index, polyline in enumerate(measured.polylines):
            points = _line_points(polyline, axis, raster, span[1 - axis],
                                  (height, width)[other])
            if points is None:
                continue
            cells = to_cells(scan_only, points)
            inside = ((cells[:, other] >= -0.5)
                      & (cells[:, other] <= (height, width)[other] - 0.5))
            if not inside.any():
                continue
            end = float(np.median(cells[inside, local])) + 0.5
            reach = page_terms.ASSIGN_REACH_CELLS
            if not -reach <= end <= (height, width)[local] + reach:
                continue
            found[local].append((end, int(measured.dots[index]),
                                 int(measured.sign[index])))
    print_steps, device = [], []
    for local in (0, 1):
        rows = found[local]
        assigned = page_terms.assign_steps(
            np.asarray([row[0] for row in rows], np.float64),
            np.asarray([row[1] for row in rows], np.int64),
            np.asarray([row[2] for row in rows], np.int64),
            1.0 / float(cell_dots), reverse[local], 0,
            (height, width)[local])
        print_steps.append((assigned.cells, assigned.dots, assigned.signs))
        device.append(page_terms.device_cell(
            assigned, 1.0 / float(cell_dots), reverse[local]))
    has_lines = any(cells.size for cells, _d, _s in print_steps)
    has_joints = any(position.size for position, _size in native_joints)
    # k enters the terms where a line stands, as in `page_map.pose_for`, so
    # that the pose of a window with joints and no line is the reader's.
    stepped = bare if not (has_lines or has_joints) else replace(
        bare, terms=window_terms(bare, tuple(print_steps), tuple(joints),
                                 planned,
                                 int(cell_dots) if has_lines else None))
    return WindowSteps(
        (*print_steps, int(cell_dots)) if has_lines else (),
        tuple(native_joints) if has_joints else (), stepped, tuple(device))


def line_pitch_scale(found: WindowSteps | None) -> np.ndarray | None:
    """THE POSE'S PITCH FROM THE LINES (STEP-TERMS-PLAN F3's remedy of the
    "two estimators of one slope"): per local axis, the factor the pose's
    2 x 2 column is scaled by so that its pitch is the lines' device pitch
    times (1 + a), a the gauge line's slope (`lib/page_terms`: the
    mean-lattice pose holds the device lattice times (1 + a), exactly):
    `device_cells_yx` times (1 + a), 1.0 on an axis with fewer than two
    lines.  None where no axis has two, or the window read no profile:
    the pose keeps its fitted pitch (an early return)."""
    if found is None or all(cell is None for cell in found.device_cells_yx):
        return None
    return np.asarray([
        1.0 if cell is None
        else cell * (1.0 + found.pose.terms.line_yx[axis][0])
        for axis, cell in enumerate(found.device_cells_yx)], np.float64)


#: The coverage over which a cell's centre stands on the window's support:
#: `plugins/pose._fit_phase`'s own criterion for the cells its phase reads
#: (`coverage > 0.9` there), so that `at_line_pitch` holds the cells the
#: phase was fitted on.
PHASE_COVERAGE: float = 0.9


def at_line_pitch(pose: Pose, found: WindowSteps | None,
                  shape_yx: tuple[int, int],
                  support: np.ndarray) -> Pose | None:
    """`pose` (the fitted pose carrying its window's terms, `found.pose`)
    at the pitch of its window's lines, without its terms, which are read
    again for it: the 2 x 2 scaled per local axis by `line_pitch_scale`,
    the angle and the phase kept, and the origin re-read so that the
    centroid of the window's planned cells (`shape_yx`) standing on
    `support` (read at the pose's points, in its raster, over
    `PHASE_COVERAGE`) stays where the fit put it, D_w included.  There the
    phase fit balanced the fitted pitch's error: it reads every such cell
    alike, so a pitch off by e leaves the cells off by e times their
    distance from that centroid
    (measured on the planted lattices of `test_h3_place_terms`, 2026-11-21:
    the zero of the error 92.8 and 79.8 cells into windows of 186 and 136,
    their centres 92.5 and 67.5); holding the window's first cell instead
    kept the error whole (0.099 and 0.117 cell), and fitting the phase
    again on the scaled 2 x 2 placed fewer of page 7's forty stored windows
    than this at every level (0.90, 0.85, 0.78, 0.57, 0.55 against 0.93,
    0.88, 0.80, 0.60, 0.57; `measure/e049_lattice_arms/README.md`,
    2026-11-21).  None where `line_pitch_scale` is None: the pose keeps
    its fitted pitch."""
    scale = line_pitch_scale(found)
    if scale is None:
        return None
    cells = np.argwhere(np.ones((int(shape_yx[0]), int(shape_yx[1])),
                                bool)).astype(np.float64)
    covered = ndimage.map_coordinates(
        np.asarray(support, np.float32), to_pixels(pose, cells).T, order=1,
        cval=0.0) > PHASE_COVERAGE
    anchor = (cells[covered] if covered.any() else cells).mean(axis=0)
    device = anchor + page_terms.print_shift(pose.terms, anchor[None, :])[0]
    jacobian = pose.matrix()
    scaled = jacobian * scale[None, :]
    origin = np.asarray(pose.origin_yx, np.float64) + (jacobian
                                                       - scaled) @ device
    return replace(pose, origin_yx=(float(origin[0]), float(origin[1])),
                   jacobian_yx=tuple(tuple(float(value) for value in row)
                                     for row in scaled), terms=NO_TERMS)
