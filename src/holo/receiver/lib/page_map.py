"""The one mapping from a page cell to the pixel a plane is read at.

Page space is where the field lives, the raster is where the evidence
is, and this module is the only thing in the receiver that joins them
(design §2.8, invariant I7).  A window's pose maps its own LOCAL cells
to pixels; the field is a displacement along the PAGE axes, in printed
dots; and a scrap read at rot 1 must say the same thing about the same
page as one read at rot 0.  Every consumer that applies a field —
the colour lane's read, the plane-as-K read, the swim's search, the
pose refinement — comes through here, so the frame algebra is written
once and every reader inherits the same answer.  The module holds, in
this order, the pose, `CellFrame`, the conversions with the native
affine and the readers' one constructor, cell to pixel and back, pixel
to page cell with no field, and the page field's functions
(src/holo/receiver/docs/MAPPING-PLAN.md, after
docs/COMPOSITE-POSE-DESIGN.md section 7).

THE POSE (plan step 1a) maps a window's cells to pixels as cells times
a 2 x 2 plus an origin, the pixel of cell (0, 0)'s centre.  Placement,
both refinements and the colour readers spell it with `Pose` and
nothing else; `cell_points` is the one line of its arithmetic,
`Pose.moved` a candidate and `rotation` the 2 x 2 of its small
rotation.  A pitch is the mean of the lengths of a 2 x 2's two columns,
written once, in `pitch_of`: a pose's pitch (`Pose.pitch_px`, level px
per cell) is it on the pose's 2 x 2, and a placement's
(`Placement.pitch_px`, native px per cell) is `native_pitch_px`, it on
the native affine's 2 x 2, the only number placement and
`refine.revised_placement` store there (MAPPING-PLAN section 4).

`CellFrame` (plan steps 1b and 2) says how a pose's cells sit on the
page, a quarter turn R and a whole-cell offset t0,
page_cell = R @ cell + t0.  It is built from whole numbers (a window's
turn, shape and page origin, or a corner), and it also gives the same
fact on whole cells: `CellFrame.on_page` is the one "turn the local
cells, add the page origin, keep what is on the page", for
`calibrate.window_page_cells`, `color_region.region_window`,
`place_pass._address_coverage` and `pose.fragment_reference_sites`.  The
turn's matrix and its index map sit side by side in `lib/geometry.py`.

THE CONVERSIONS with the native affine (`Placement.native_affine`: page
cells by edge to native pixels), each direction once (plan step 1b).
With the native affine composed down to the level of scale s
(`level_affine`), linear part L and constant c: `from_native` (through
`from_level`) gives the 2 x 2 L @ R and the origin L @ (t0 + 1/2) + c;
`to_native` gives L = J @ inverse(R) and c = origin - L @ (t0 + 1/2),
composed back up.  K's refinement (`refine.placement_segment`,
`refine.native_terms`) uses `CellFrame.page_cells` (page cells counted
from a corner), the colour lane (`color_region.region_window`,
`color_refine.revised_native_affine`) `CellFrame.window_cells`, and so
does placement, which writes every native affine a window is born with
through `to_native` (`place_pass.run_window_pass`, plan step 7), at the
level's exact scale.

THE READERS' ONE CONSTRUCTOR is `pose_for(placement, frame, scale)`
(STEP-TERMS-PLAN section 5, step F0b): the placement's native affine and
its two slices (`Placement.print_steps`, `scan_joints`), re-expressed in
the reader's frame and scale, the gauge computed inside; the joints sit on
the placement in native px by centre and come to the reader's level by
the level rule (`native_to_level`, written once here, which `crop_frame`
reads too), so no reader has to be at its placement's level.  Every reader
of a placement builds its pose there: the colour window
(`color_region.region_window`), K's sample points
(`calibrate.placement_points_yx`) and K's refinement
(`refine.placement_segment`); the analyzer's override arm reads a
placement copy carrying the override.  With empty slices `pose_for` is
`from_level` on `level_affine`, each door's pose before it to the bit.
`from_level` and `from_native` build the pose of an affine alone, which
carries no terms: `pose_for` builds on `from_level`, and the affine-alone
door `calibrate.scan_points_yx`, which the instruments call, names
`from_native`; no reader of a placement names them, `Terms` or
`NO_TERMS` (pinned, `test_h3_page_map_terms`).  `to_native` carries no
term: the native affine is the pose's affine part alone.

CELL TO PIXEL, in the model's own form (plan section 0 and step 3), is
`to_pixels`: displace the cell, apply the pose, displace the pixel.

  cell + D_w + shift_cells --pose.points--> pixels + S_w + shift_px

D_w and S_w are the pose's own terms (`Pose.terms`, `lib/page_terms`:
the print's dropped or repeated dot lines in its cells and the scanner's
joints in its pixels, each less its affine part over the window, which
the pose holds); with none (`NO_TERMS`, every pose until placement
writes a slice, STEP-TERMS-PLAN F3) it is today's arithmetic to the bit.
`shift_cells` is the print's per-plane part: a PAGE-axis delta in
printed dots, turned into the pose's own cells by `CellFrame`'s quarter
turn (`cell_shift` makes it); today that delta is one plane's page
field.  `shift_px` is a displacement of the finished points.
Placement's two readers (`plugins/pose.sample_segment`, the baseline of
`refine_patch_pose`), K's refinement (`plugins/refine.sample_at`), K's
sample points (`plugins/calibrate.placement_points_yx`, on the pose
`pose_for` gives for page cells: the K evidence read, the crop of K's
refinement and the analyzer call it) and the colour refinement
(`plugins/color_refine`) read their points here, and so does the colour
window, which carries the Pose `pose_for` returns (`RegionWindow.pose`,
plan step 3b:
`color_region.region_window` for its scan points,
`color_region_anchor.window_points` for the corners of its crop); no
other module names the pose's point function (pinned,
`test_h3_page_map.test_only_the_mapping_applies_a_pose_to_cells`, with
no module excused).
Placement's batched candidate scan reads here too (STEP-TERMS-PLAN F0,
2026-11-21, moved byte-identical and pinned in
`test_h3_page_map_moves`): `pose._batched_refine_scan` takes its stack of
candidates from `candidate_points`, every `Pose.moved` of an angle and a
phase pair factored over the grid, carrying the pose's terms.

The SECOND FORM, below: the colour lane, plane-as-K, the swim and the
collector add the field to finished points through `page_linear`: the
same map by the distributive law, equal to the first to about 1e-13 px.
Both forms stay (MAPPING-PLAN section 4 says why).

  page cell --evaluate--> delta in PAGE dots --page_linear--> pixels

`page_linear` is a window's PAGE-cell -> pixel 2x2, which
`color_region.region_window` composes as `level_terms[:, :2]` and
carries on the window; it equals `pose.matrix() @
RegionWindow.rotation.T` exactly, and it carries the scrap's
orientation, scale and shear in one step.  `RegionWindow.rotation` is
the same window's LOCAL-cell -> page-cell quarter-turn.  A consumer
whose search space is the window's own frame (the swim's local affine,
`refine.color`'s candidate poses) converts with `local_axes` and
`page_axes` and nothing else.

Still outside this module, each for its reason: the chain
prediction's own solve, which rounds to whole cells
(`place.predict_from_page_affine`); the quarter turn on
whole arrays (`np.rot90` in `pose.ScoreMemo`, `words` and `cold`),
which is the turn's third view and not a copy; and placement's phase
fit, which runs before an origin exists (`pose._fit_phase`).

PIXEL TO CELL through the scanner's term is `to_cells(pose, points)`,
for a pose that carries joints and no print line: x - S_w, closed form
on its seams (`lib/page_terms`), then the affine's inverse;
`lib/page_steps.steps_in_window` reads a capture's profile
(`CaptureSteps`, native px) through it into a window's two slices, and
`crop_frame` takes native px into a filtered crop's lookup space.

PIXEL TO PAGE CELL (the forward direction) with no page field and no
scanner term is `to_page_cells`: the native affine inverted and applied
to native pixels (plan step 4).  The regional seed
(`place.regional_seed`), the done gate (`tiles.probe_done_tiles` since
2026-11-27; `tiles.project_done`, its region map, before) and the
contradiction alarm (`contradiction.probe_native_yx`, read by
`contradiction.find`) read through it, and no other module calls
`geometry.invert_affine` (pinned,
`test_h3_page_map.test_only_the_mapping_inverts_the_native_affine`).
Each of the three starts from a point of a region frame, which counts
native pixels by edge, and turns it into native pixels by centre, the
ones a native affine gives, through `region_to_native` (MAPPING-PLAN
section 4, the half native pixel of the three probes).
The chain prediction keeps its own solve on a level's 2 x 2
(`place.predict_from_page_affine`, above).  The full direction, one
Newton step off `page_linear`'s inverse with the field subtracted at the
estimate, is NOT BUILT: no reader needs it yet.  The cold search is the
reader that will want it, and its door is on the page-cell-to-pixel
side: `plugins/pose.sample_segment` and `plugins/refine.sample_at` both
take an `offsets_px`, which is `to_pixels`' `shift_px`, and both are
unused today (design §5, PAGE-FIELD-PLAN §3).

Nothing under `lib/` imports the receiver's data model or its plugins.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from fractions import Fraction

import numpy as np

from . import aperture, page_terms, plane_field
from .geometry import (TILE_CELLS, apply_affine, compose_from_native,
                       compose_to_native, invert_affine, rotated_points,
                       rotation_affine)
from .page_terms import NO_TERMS, Terms


def rotation(dtheta_deg: float) -> np.ndarray:
    """The 2 x 2 that turns a pose by `dtheta_deg` about its own origin."""
    angle = np.deg2rad(float(dtheta_deg))
    return np.asarray(((np.cos(angle), np.sin(angle)),
                       (-np.sin(angle), np.cos(angle))), np.float64)


def cell_points(jacobian: np.ndarray, origin_yx: tuple[float, float],
                cells_yx: np.ndarray) -> np.ndarray:
    """Cells times the 2 x 2, plus the origin: pixels, one row per cell."""
    cells = np.asarray(cells_yx, np.float64)
    return cells @ np.asarray(jacobian, np.float64).T + np.asarray(
        origin_yx, np.float64)


def pitch_of(jacobian: np.ndarray) -> float:
    """The pitch of a 2 x 2 that takes cells to pixels: the mean of the
    lengths of its two columns, in pixels per cell.

    The only definition of the pitch of a 2 x 2: a pose's
    (`Pose.pitch_px`) and a placement's (`native_pitch_px`).
    """
    matrix = np.asarray(jacobian, np.float64)
    return 0.5 * (float(np.hypot(*matrix[:, 0]))
                  + float(np.hypot(*matrix[:, 1])))


def native_pitch_px(native_affine: tuple[float, ...]) -> float:
    """A placement's pitch in native px per cell: `pitch_of` the native
    affine's 2 x 2.  `Placement.pitch_px` holds exactly this number of
    its `native_affine`, written at birth (`place_pass.run_window_pass`)
    and at every revision (`refine.revised_placement`)."""
    terms = np.asarray(native_affine, np.float64).reshape(2, 3)
    return pitch_of(terms[:, :2])


@dataclass(frozen=True)
class Pose:
    origin_yx: tuple[float, float]
    jacobian_yx: tuple[tuple[float, float], tuple[float, float]]
    phase_yx: tuple[float, float]
    angle_deg: float
    #: The window's print and scanner terms in this pose's own frame
    #: (`lib/page_terms`, STEP-TERMS-PLAN section 5): keyword-only and
    #: never defaulted, so that every construction says what it carries.
    #: `NO_TERMS` is the identity; a reader's pose gets its terms from
    #: its placement (`pose_for`) and keeps them through `moved`.
    terms: Terms = field(kw_only=True)

    def matrix(self) -> np.ndarray:
        return np.asarray(self.jacobian_yx, np.float64)

    @property
    def pitch_px(self) -> float:
        """Level px per cell: `pitch_of` the 2 x 2, so never stored and
        never apart from the pose it describes."""
        return pitch_of(self.matrix())

    def points(self, cells_yx: np.ndarray) -> np.ndarray:
        return cell_points(self.matrix(), self.origin_yx, cells_yx)

    #: Rotation about the pose's OWN origin.  The pivot is load-bearing:
    #: refine.placement_segment re-origins at the window's corner first,
    #: because pivoting a page-frame affine turns 0.15 deg into many
    #: cells of translation -- bound kept in the term, broken in the
    #: geometry.
    def moved(self, dtheta_deg: float, du_cells: float,
              dv_cells: float) -> Pose:
        jacobian0 = self.matrix()
        jacobian = rotation(dtheta_deg) @ jacobian0
        origin = (np.asarray(self.origin_yx, np.float64)
                  + jacobian0 @ np.asarray((du_cells, dv_cells), np.float64))
        angle_deg = float(
            np.degrees(np.arctan2(jacobian[0, 1], jacobian[1, 1])))
        return Pose(
            (float(origin[0]), float(origin[1])),
            tuple(tuple(float(value) for value in row) for row in jacobian),
            self.phase_yx, angle_deg, terms=self.terms)


@dataclass(frozen=True)
class CellFrame:
    """How a pose's cells sit on the page: page_cell = R @ cell + t0.

    Held as whole numbers.  A window's local cells: its quarter turn
    (`rot_k`, 0 to 3) within its shape, then its page origin.  Page cells
    counted from a corner: no turn, and the corner as the origin.  It
    gives that one fact in both forms: whole page cells for whole
    cells (`page_cells_of`, `on_page`), and R and t0 as floats for the
    conversions below (`turn_matrix`, `offset_cells`), both from
    `geometry.rotation_affine`.

    Page cells have no R, not the identity, on purpose: a product by
    np.eye(2) turns a -0.0 term into +0.0, and the page-cell conversions
    never took that product.  A window at rot_k 0 does take it.
    """

    #: (rot_k, the window's shape in cells); None for page cells.
    turn: tuple[int, tuple[int, int]] | None
    origin_yx: tuple[int, int]

    @classmethod
    def page_cells(cls, corner_yx: np.ndarray) -> CellFrame:
        """Page cells counted from `corner_yx`, a whole page cell."""
        return cls(None, (int(corner_yx[0]), int(corner_yx[1])))

    @classmethod
    def window_cells(cls, rot_k: int, shape_yx: tuple[int, int],
                     page_origin_yx: tuple[int, int]) -> CellFrame:
        """A window's local cells: turned by `rot_k` within `shape_yx`,
        then moved to the window's page origin."""
        return cls((int(rot_k) % 4, (int(shape_yx[0]), int(shape_yx[1]))),
                   (int(page_origin_yx[0]), int(page_origin_yx[1])))

    def turn_matrix(self) -> np.ndarray | None:
        """R as floats; None for page cells, which take no product."""
        return None if self.turn is None else rotation_affine(*self.turn)[0]

    def offset_cells(self) -> np.ndarray:
        """t0 as floats: the turn's translation plus the origin."""
        origin = np.asarray(self.origin_yx, np.float64)
        if self.turn is None:
            return origin
        return rotation_affine(*self.turn)[1] + origin

    def page_cells_of(self, cells_yx: np.ndarray) -> np.ndarray:
        """Whole page cells for whole cells: R @ cell + t0, in int64."""
        cells = np.asarray(cells_yx, np.int64)
        origin = np.asarray(self.origin_yx, np.int64)
        if self.turn is None:
            return cells + origin
        rot_k, shape_yx = self.turn
        return rotated_points(cells, shape_yx, rot_k) + origin

    def on_page(self, cells_yx: np.ndarray, page_shape_yx: tuple[int, int],
                ) -> tuple[np.ndarray, np.ndarray]:
        """The page cells of `cells_yx` that lie on a page of
        `page_shape_yx`, and the cells they came from: both int64, in the
        order of `cells_yx`."""
        cells = np.asarray(cells_yx, np.int64)
        mapped = self.page_cells_of(cells)
        height, width = page_shape_yx
        inside = ((mapped[:, 0] >= 0) & (mapped[:, 0] < height)
                  & (mapped[:, 1] >= 0) & (mapped[:, 1] < width))
        return mapped[inside], cells[inside]

    def cells_of(self, page_cells_yx: np.ndarray) -> np.ndarray:
        """The inverse of `page_cells_of`: this frame's whole cells of
        whole page cells, int64.  The quarter turn's inverse is the turn
        the other way round within the turned shape."""
        page = np.asarray(page_cells_yx, np.int64)
        origin = np.asarray(self.origin_yx, np.int64)
        if self.turn is None:
            return page - origin
        rot_k, (height, width) = self.turn
        turned = (height, width) if rot_k % 2 == 0 else (width, height)
        return rotated_points(page - origin, turned, (4 - rot_k) % 4)


def level_affine(native_affine: tuple[float, ...],
                 scale: Fraction) -> np.ndarray:
    """The native affine composed down to the level, as a 2 x 3."""
    terms = compose_from_native(tuple(native_affine), scale)
    return np.asarray(terms, np.float64).reshape(2, 3)


def from_level(level_terms: np.ndarray, frame: CellFrame) -> Pose:
    """The pose of `frame`'s cells, from the native affine at the level.

    The 2 x 2 is L @ R; the origin is L @ (t0 + 1/2) + c.  The angle is
    read off the 2 x 2, and so is the pitch (`Pose.pitch_px`).
    """
    linear = level_terms[:, :2]
    turn = frame.turn_matrix()
    jacobian = linear if turn is None else linear @ turn
    origin = linear @ (frame.offset_cells() + 0.5) + level_terms[:, 2]
    return Pose(
        (float(origin[0]), float(origin[1])),
        tuple(tuple(float(value) for value in row) for row in jacobian),
        (0.0, 0.0),
        float(np.degrees(np.arctan2(jacobian[0, 1], jacobian[1, 1]))),
        terms=NO_TERMS)


def from_native(native_affine: tuple[float, ...], scale: Fraction,
                frame: CellFrame) -> Pose:
    """The pose at the level of scale `scale`."""
    return from_level(level_affine(native_affine, scale), frame)


def _slice_axes(slices: tuple) -> tuple:
    """A placement slice's per-axis entries: a print slice carries k after
    its two axes (`data.Placement.print_steps`), which is no axis."""
    return tuple(entry for entry in (slices or ()) if isinstance(entry, tuple))


def _slice_empty(slices: tuple) -> bool:
    """A placement's slice holds nothing: `()` (the data model's one
    spelling of empty) or per axis arrays with no entry."""
    return all(np.asarray(array).size == 0
               for axis in _slice_axes(slices) for array in axis)


def slices_empty(placement: object) -> bool:
    """Both of a placement's slices hold nothing (`print_steps` and
    `scan_joints`): `pose_for` is then `from_level` on `level_affine` of
    its native affine alone."""
    return (_slice_empty(placement.print_steps)
            and _slice_empty(placement.scan_joints))


def slice_cell_dots(print_steps: tuple) -> int:
    """k of a print slice that holds a line: its entry after the two axes
    (`data.Placement.print_steps`); a slice without one is refused, never
    guessed."""
    if len(print_steps) != 3 or isinstance(print_steps[2], tuple) \
            or int(print_steps[2]) < 1:
        raise ValueError("pose_for: a print slice holds dots and carries k "
                         "(cell_dots) after its two axes; this one does not")
    return int(print_steps[2])


def pose_for(placement: object, frame: CellFrame, scale: Fraction) -> Pose:
    """THE READERS' ONE CONSTRUCTOR (STEP-TERMS-PLAN section 5): the pose
    of `frame`'s cells at the level of scale `scale`, from a placement's
    native affine and its two slices.

    `placement` is duck-typed (nothing under `lib/` imports the data
    model): it gives `native_affine`, `print_steps` and `scan_joints`
    (`data.Placement`'s fields), and, where a slice holds a term, the
    window's `rot_k`, `page_origin_yx` and `window_id` (its extent at
    [3]).  With both slices empty the pose is `from_level` on
    `level_affine` of the native affine, the two steps every door took
    before this constructor, so each door's pose is today's to the bit
    (pinned, `test_h3_page_map_doors`).

    With a slice: `print_steps` (per LOCAL axis of the placement's window
    the stepped cells, dots and signs, then k) is re-expressed in
    `frame`'s cells, a stepped cell mapping as any whole cell does, its
    axis by the two frames' quarter turns, its sign and dots as they are;
    `scan_joints` (per scan axis the joints' scan position and signed size
    in native px by centre, the capture's own numbers) come into the
    reader's raster at `scale`, a position by the level rule
    (`native_to_level`) and a size over the scale, and to their device
    positions under the window's gauge there (`device_joints_in`), so the
    reader reads at any level.  The gauge lines are computed here, over the
    window's planned cells (its extent) in `frame`, so no caller sees one
    (`window_terms`).  k, the format's dots per cell, rides in the print
    slice since STEP-TERMS-PLAN F3 (2026-11-21), so no reader passes one;
    a slice with lines and no k is refused (`slice_cell_dots`).
    """
    level_terms = level_affine(placement.native_affine, scale)
    if slices_empty(placement):
        return from_level(level_terms, frame)
    bare = from_level(level_terms, frame)
    extent = placement.window_id[3]
    shape = (int(extent[2]) - int(extent[0]), int(extent[3]) - int(extent[1]))
    own = CellFrame.window_cells(placement.rot_k, shape,
                                 placement.page_origin_yx)
    planned = _planned_in(own, frame, shape)
    steps = _steps_in_frame(placement.print_steps, own, frame)
    span = planned_span(bare, planned)
    joints = tuple(
        device_joints_in(position, size, axis,
                         lambda native: native_to_level(native, scale),
                         scale, span[axis])
        for axis, (position, size) in enumerate(placement.scan_joints
                                                or (((), ()), ((), ()))))
    cell_dots = (slice_cell_dots(placement.print_steps)
                 if any(cells.size for cells, _dots, _signs in steps)
                 else None)
    return replace(bare, terms=window_terms(bare, steps, joints, planned,
                                            cell_dots))


def _planned_in(own: CellFrame, frame: CellFrame,
                shape_yx: tuple[int, int]) -> tuple[tuple[int, int],
                                                    tuple[int, int]]:
    """The window's planned cells, its local [0, H) x [0, W) in `own`,
    as the first cell and the count per axis of `frame`'s cells."""
    height, width = shape_yx
    corners = np.asarray(((0, 0), (0, width - 1), (height - 1, 0),
                          (height - 1, width - 1)), np.int64)
    mapped = frame.cells_of(own.page_cells_of(corners))
    low = mapped.min(axis=0)
    high = mapped.max(axis=0)
    return ((int(low[0]), int(low[1])),
            (int(high[0] - low[0] + 1), int(high[1] - low[1] + 1)))


def _steps_in_frame(print_steps: tuple, own: CellFrame,
                    frame: CellFrame) -> tuple[tuple[np.ndarray, ...], ...]:
    """A placement's print slice, per local axis of `own`, as per-axis
    (cells, dots, signs) of `frame`: a stepped cell maps as a whole cell
    does, along the axis its unit step maps to (module doc of
    `lib/page_terms`: an axis the turn reverses keeps the sign, D there
    differing by a constant, which the gauge takes)."""
    out: list[list[np.ndarray]] = [[np.zeros(0, np.int64)] * 3,
                                   [np.zeros(0, np.int64)] * 3]
    for axis, entry in enumerate(_slice_axes(print_steps)):
        cells, dots, signs = (np.asarray(value).reshape(-1)
                              for value in entry)
        if not cells.size:
            continue
        local = np.zeros((cells.size, 2), np.int64)
        local[:, axis] = cells
        step = local.copy()
        step[:, axis] += 1
        at = frame.cells_of(own.page_cells_of(local))
        unit = frame.cells_of(own.page_cells_of(step)) - at
        target = int(np.argmax(np.abs(unit[0])))
        order = np.argsort(at[:, target], kind="stable")
        out[target] = [at[order, target], dots[order].astype(np.int64),
                       signs[order].astype(np.int64)]
    return tuple(tuple(entry) for entry in out)


def window_terms(bare: Pose, print_steps: tuple, joints: tuple,
                 planned: tuple[tuple[int, int], tuple[int, int]],
                 cell_dots: int | None) -> Terms:
    """The terms of a window in `bare`'s frame, gauged over its planned
    cells: D's line per local axis over the planned cells' centres, S's
    per raster axis over the raster span of their centres under the bare
    pose (`lib/page_terms`).  `print_steps` per local axis
    (cells, dots, signs) in `bare`'s cells (a placement slice's k after
    the two axes is not read: `cell_dots` is); `joints` per raster axis
    (device positions, signed sizes) in `bare`'s px."""
    print_steps = _slice_axes(print_steps)
    first, count = planned
    step = 0.0 if cell_dots is None else 1.0 / float(cell_dots)
    lines = []
    for axis in (0, 1):
        cells, dots, signs = print_steps[axis]
        sigma = (np.asarray(signs, np.float64) * np.asarray(dots, np.float64)
                 * step)
        lines.append(page_terms.print_line(np.asarray(cells, np.int64),
                                           sigma, first[axis], count[axis]))
    span = planned_span(bare, planned)
    joint_lines = tuple(page_terms.scan_line(position, size, span[axis])
                        for axis, (position, size) in enumerate(joints))
    return Terms(tuple(np.asarray(entry[0]) for entry in print_steps),
                 tuple(np.asarray(entry[1]) for entry in print_steps),
                 tuple(np.asarray(entry[2]) for entry in print_steps),
                 step, tuple(lines), joints, joint_lines)


def planned_span(bare: Pose, planned: tuple[tuple[int, int],
                                            tuple[int, int]],
                 ) -> tuple[tuple[float, float], tuple[float, float]]:
    """Per raster axis, the span of the planned cells' centres under the
    bare pose: its corners' extremes, an affine image of a rectangle."""
    (y0, x0), (height, width) = planned
    corners = np.asarray(((y0, x0), (y0, x0 + width - 1),
                          (y0 + height - 1, x0),
                          (y0 + height - 1, x0 + width - 1)), np.float64)
    points = bare.points(corners)
    return ((float(points[:, 0].min()), float(points[:, 0].max())),
            (float(points[:, 1].min()), float(points[:, 1].max())))


def to_native(pose: Pose, scale: Fraction,
              frame: CellFrame) -> tuple[float, ...]:
    """The native affine of `pose`: L = J @ inverse(R),
    c = origin - L @ (t0 + 1/2), composed up from the level."""
    jacobian = pose.matrix()
    turn = frame.turn_matrix()
    linear = jacobian if turn is None else jacobian @ np.linalg.inv(turn)
    offset = (np.asarray(pose.origin_yx, np.float64)
              - linear @ (frame.offset_cells() + 0.5))
    return compose_to_native(
        (float(linear[0, 0]), float(linear[0, 1]), float(offset[0]),
         float(linear[1, 0]), float(linear[1, 1]), float(offset[1])),
        scale)


def to_pixels(pose: Pose, cells_yx: np.ndarray,
              shift_cells: np.ndarray | None = None,
              shift_px: np.ndarray | None = None) -> np.ndarray:
    """`(N, 2)` sample points: displace the cell, apply the pose, displace
    the pixel.

      cells + D_w(cells) + shift_cells --pose--> + S_w + shift_px

    D_w and S_w are the pose's own terms (`Pose.terms`, `lib/page_terms`):
    the print's dropped or repeated dot lines in its cells, the scanner's
    joints in its pixels, each less its affine part over the window, which
    the pose holds.  `shift_cells` is the print's per-plane part, in the
    pose's own cells (`cell_shift` makes it from a page-axis delta in
    printed dots).  `shift_px` is added to the finished points, in the
    pixels of the raster the pose reads: at a level of scale s a
    displacement of S native pixels enters as S / s.  With no terms this
    is today's arithmetic and no other, to the bit (pinned against a
    frozen copy, `test_h3_page_map_terms`): with neither shift it is
    `pose.points(cells_yx)`.
    """
    if pose.terms.empty:
        cells = cells_yx if shift_cells is None else cells_yx + shift_cells
        points = pose.points(cells)
        return (points if shift_px is None
                else points + np.asarray(shift_px, np.float64))
    cells = np.asarray(cells_yx, np.float64)
    cells = cells + page_terms.print_shift(pose.terms, cells)
    if shift_cells is not None:
        cells = cells + shift_cells
    points = pose.points(cells)
    points = points + page_terms.scan_shift(pose.terms, points)
    return (points if shift_px is None
            else points + np.asarray(shift_px, np.float64))


def to_cells(pose: Pose, points_yx: np.ndarray) -> np.ndarray:
    """Pixel to cell for a pose that carries the scanner's joints and no
    print line, the inverse of `to_pixels` with no shift there: `(N, 2)`
    cells of the pose's own frame (a cell's centre at its integer index)
    for points in the pixels of the raster it reads.

      x - S_w --the affine inverse--> c

    S_w is monotone and piecewise constant, so its inverse is closed form
    on its seams (`lib/page_terms`).  Exact on every pixel the scan shows;
    a device pixel inside a lossy joint's band shows in no scan pixel and
    so does not come back (the module doc of `lib/page_terms`).  With no
    terms it is the affine's inverse.  Its one reader,
    `lib/page_steps.steps_in_window`, reads the lines through the joints
    alone; a pose that carries a print line is refused.
    """
    if any(steps.size for steps in pose.terms.steps_yx):
        raise ValueError("to_cells: the pose carries a print line, whose "
                         "inverse is not the mapping's")
    points = np.asarray(points_yx, np.float64)
    if not pose.terms.empty:
        points = page_terms.scan_inverse(pose.terms, points)
    return np.linalg.solve(
        pose.matrix(),
        (points - np.asarray(pose.origin_yx, np.float64)).reshape(-1, 2).T,
    ).T.reshape(points.shape)


def native_to_level(points_native: np.ndarray, scale: Fraction) -> np.ndarray:
    """THE LEVEL RULE on native px by centre, elementwise: a native px edge
    x lies at x / s on the level of scale s, so a centre at
    y = (x + 1/2) / s - 1/2.  Its one spelling: `crop_frame` and
    `pose_for` read it."""
    return (np.asarray(points_native, np.float64) + 0.5) / float(
        Fraction(scale)) - 0.5


def crop_frame(points_native_yx: np.ndarray, crop_origin_yx: tuple[int, int],
               scale: Fraction, aperture_px: int) -> np.ndarray:
    """Native px by centre into the filtered crop's lookup space: the
    level rule (`native_to_level`), the aperture's lookup
    (`aperture.lookup_yx`, half a level px later at an even width) and the
    crop's origin taken off.  The inverse of what
    `place_pass._level_origin_yx` spells for the fitted pose's origin
    (crop origin plus the crop-local origin, less the lookup's
    translation), at odd and even widths (pinned)."""
    return (aperture.lookup_yx(native_to_level(points_native_yx, scale),
                               int(aperture_px))
            - np.asarray(crop_origin_yx, np.float64))


def device_joints_in(positions_px: np.ndarray, sizes_px: np.ndarray,
                     axis: int,
                     to_raster: Callable[[np.ndarray], np.ndarray],
                     scale: Fraction, span: tuple[float, float],
                     ) -> tuple[np.ndarray, np.ndarray]:
    """One scan axis of joints in NATIVE PX BY CENTRE (scan positions and
    signed sizes: a profile's, or a placement's `scan_joints`) in a pose's
    raster, its axis `axis`: the positions through `to_raster` (`(N, 2)`
    native points to the raster's), the sizes over the scale, and their
    device positions under the window's gauge over `span`, the raster span
    of its planned cells on that axis (`page_terms.device_joints`, sorted
    by scan position); empty where there is none.  The window's fit
    (`lib/page_steps.steps_in_window`) and every reader (`pose_for`) read
    the joints here."""
    positions = np.asarray(positions_px, np.float64).reshape(-1)
    if not positions.size:
        return np.zeros(0), np.zeros(0)
    native = np.zeros((positions.size, 2), np.float64)
    native[:, axis] = positions
    at = to_raster(native)[:, axis]
    size = np.asarray(sizes_px, np.float64).reshape(-1) / float(
        Fraction(scale))
    return page_terms.device_joints(at, size, span)


def cell_shift(delta_dots_xy: np.ndarray, turn: np.ndarray | None,
               cell_dots: int) -> np.ndarray:
    """A per-cell PAGE-axis delta in printed dots, as a shift of the pose's
    cells.

    The delta is `(N, 2)`, x then y; the shift is `(N, 2)`, y then x, in
    cells.  `turn` is `CellFrame`'s R, local cell to page cell
    (`CellFrame.turn_matrix()`, `RegionWindow.rotation`): the delta comes
    down onto the window's own axes through `local_axes`.  None means page
    cells, which have no turn; no reader passes it yet, because K, whose
    refinement counts page cells from a corner, has no field.
    """
    if turn is None:
        return np.asarray(delta_dots_xy, np.float64)[:, ::-1] / float(
            cell_dots)
    return local_axes(delta_dots_xy, turn)[:, ::-1] / float(cell_dots)

# The batched scan is placement's ONLY arm (1.9x, proved bit-identical
# against the scalar oracle when it was built): J depends on the angle
# alone and the base on the phase alone, so the stack factors exactly.
# Moved here from `pose._batched_refine_scan` byte-identical
# (STEP-TERMS-PLAN F0, 2026-11-21; `test_h3_page_map_moves` holds the old
# arithmetic as its frozen reference).
def candidate_points(pose: Pose, cells_yx: np.ndarray,
                     angles_deg: np.ndarray,
                     phase_pairs: np.ndarray) -> np.ndarray:
    """`(A, P, N, 2)` sample points of the candidates around `pose`.

    Entry `[a, p]` is the N cells' points under `pose.moved(angles_deg[a],
    *phase_pairs[p])`: the 2 x 2 turned by the angle about the pose's own
    origin, the origin moved by the phase pair in the pose's cells.
    Factored, it is `cells @ (rotation(a) @ J).T + (origin + J @ (dy, dx))`,
    which is `to_pixels(pose.moved(a, dy, dx), cells)` to the bit (pinned
    in `test_h3_page_map_moves`).  The phase moves the ORIGIN here, as
    `Pose.moved` does; the phase fit's grid shifts the CELLS instead, and
    the two differ in last bits, so they are two doors and not one.

    A pose with terms (STEP-TERMS-PLAN F3, 2026-11-21): every candidate
    carries them, as `Pose.moved` does, so D_w is one displacement of the
    cells for the whole stack and S_w is read at each candidate's finished
    points, the stack still `to_pixels(pose.moved(a, dy, dx), cells)` to
    the bit (pinned in `test_h3_place_terms`).  With no terms it is the
    factored arithmetic above and no other.
    """
    jacobian0 = pose.matrix()
    origin = np.asarray(pose.origin_yx, np.float64)
    local = np.asarray(cells_yx).astype(np.float64)
    if not pose.terms.empty:
        local = local + page_terms.print_shift(pose.terms, local)
    rotated = np.stack([
        local @ (rotation(float(delta_angle)) @ jacobian0).T
        for delta_angle in angles_deg])
    bases = np.stack([
        origin + jacobian0 @ np.array([float(delta_y), float(delta_x)])
        for delta_y, delta_x in phase_pairs])
    points: np.ndarray = rotated[:, None, :, :] + bases[None, :, None, :]
    if not pose.terms.empty:
        points = points + page_terms.scan_shift(pose.terms, points)
    return points


def to_page_cells(native_affine: tuple[float, ...],
                  native_y: np.ndarray | float,
                  native_x: np.ndarray | float,
                  ) -> tuple[np.ndarray | float, np.ndarray | float]:
    """Pixel to page cell (the mapping's forward direction), with no page
    field and no scanner term: the page position of native pixels.

    The native affine maps page cells by edge to native pixels, so this
    returns page cells by edge, as floats: a cell's centre comes back at
    its index plus 0.5.  The affine is inverted on every call
    (`invert_affine`, which raises on a singular one) and applied by
    `apply_affine`: scalars in give floats out, arrays in give arrays of
    their shape.  K has no field, and the probes that call this ignore
    one.  The full direction, with the field subtracted at the estimate,
    is not built.
    """
    return apply_affine(invert_affine(native_affine), native_y, native_x)


def region_to_native(origin_native_yx: tuple[float, float],
                     pitch_native_px: float,
                     region_y: np.ndarray | float,
                     region_x: np.ndarray | float,
                     ) -> tuple[np.ndarray | float, np.ndarray | float]:
    """A region frame's point as the native pixel a native affine reads.

    A region frame counts region cells by edge: region cell c covers the
    native pixels from `origin + pitch * c` up to `origin + pitch *
    (c + 1)`, as the survey, the frame's support sample and the window
    crop count them, so a region cell's centre is at its index plus 1/2.
    A native affine gives native pixels by centre (pixel n's centre is at
    n).  The same point is therefore `origin + pitch * region - 1/2`: at
    a pitch of 3 the centre of region cell c is the middle one of its
    three pixels, at a pitch of 2 the midpoint of its two.  The regional
    seed, the done gate and the contradiction alarm turn their
    region-frame points into native pixels here before `to_page_cells`.
    Plain numbers in, so that `lib/` names no plugin; scalars give floats
    and arrays give arrays of their shape, as `to_page_cells` takes them.
    """
    return (origin_native_yx[0] + pitch_native_px * region_y - 0.5,
            origin_native_yx[1] + pitch_native_px * region_x - 0.5)


def plane_delta_dots(field, page_cells_yx: np.ndarray) -> np.ndarray:
    """One standing plane field, evaluated per cell, in PAGE-axis dots.

    Bilinear on the tile grid (I11), and per CELL rather than once per
    tile or window: the AltaLink's sinusoid reaches 0.28 dots per tile.
    `page_cells_yx` are cell indices and each cell is read at its centre,
    grid coordinate `(n + 1/2) / TILE_CELLS - 1/2` per axis
    (`plane_field.evaluate`), the u of the mapping's model.
    A tile no evidence ever reached reads exactly zero, which is the
    pose — there is no support gate and no refusal (I6, I8).

    `field` carries no annotation because nothing under `lib/` imports
    the receiver's data model; it is DUCK-TYPED to `.delta_dots_xy` and
    reads nothing else off the fact.  `test_h3_page_map` puts a real
    `PlaneField` through this door so the duck is checked against the
    bird once.
    """
    return plane_field.evaluate(
        np.asarray(field.delta_dots_xy, np.float64), page_cells_yx,
        TILE_CELLS)


def raster_points(scan_points_yx: np.ndarray, page_linear: np.ndarray,
                  delta_dots_xy: np.ndarray,
                  cell_dots: int) -> np.ndarray:
    """`(N, 2)` sample points displaced by a per-cell PAGE-axis delta.

    The delta is `(N, 2)` in printed DOTS, x then y — the unit every
    field, tier and hint speaks.  Dots become page cells through
    `cell_dots` and page cells become pixels through `page_linear`, so
    a one-dot field moves the sampler one dot along the named page axis
    whatever the window's rotation (I2).
    """
    delta = np.asarray(delta_dots_xy, np.float64)[:, ::-1] / float(cell_dots)
    return (np.asarray(scan_points_yx, np.float64)
            + delta @ np.asarray(page_linear, np.float64).T)


def raster_point_grid(scan_points_yx: np.ndarray, page_linear: np.ndarray,
                      offsets_dots_xy: np.ndarray,
                      cell_dots: int) -> np.ndarray:
    """`(S, N, 2)`: N points at each of S UNIFORM page-axis offsets.

    The correlation tiers sweep one offset over a whole template and
    score hundreds of candidates; moving the points once per candidate
    is the same arithmetic `raster_points` does, broadcast instead of
    looped.
    """
    offsets = np.asarray(offsets_dots_xy, np.float64)
    delta = ((offsets[:, ::-1] / float(cell_dots))
             @ np.asarray(page_linear, np.float64).T)
    return np.asarray(scan_points_yx, np.float64)[None, :, :] \
        + delta[:, None, :]


def _in_frame(delta_xy: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    given = np.asarray(delta_xy, np.float64)
    delta = np.atleast_2d(given)
    moved = np.ascontiguousarray(
        (delta[:, ::-1] @ np.asarray(matrix, np.float64).T)[:, ::-1])
    return moved[0] if given.ndim == 1 else moved


def page_axes(delta_local_xy: np.ndarray,
              rotation: np.ndarray) -> np.ndarray:
    """A window-LOCAL-axis delta, expressed along the PAGE axes.

    `rotation` takes local cell coordinates to page cell coordinates,
    so it takes a local displacement to a page one; the reversals are
    the (x, y) delta convention meeting the (y, x) coordinate one.
    """
    return _in_frame(delta_local_xy, rotation)


def local_axes(delta_page_xy: np.ndarray,
               rotation: np.ndarray) -> np.ndarray:
    """A PAGE-axis delta, expressed along one window's LOCAL axes.

    The inverse of `page_axes`, and a quarter-turn is orthogonal, so it
    is the transpose.  A consumer searching in the window's own frame
    converts the standing field down with this, searches, and converts
    the answer back up.
    """
    return _in_frame(delta_page_xy, np.asarray(rotation, np.float64).T)
