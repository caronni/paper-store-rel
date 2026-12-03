"""The mapping's frozen references and planted windows, shared by the step-terms tests.

Split out of `test_h3_page_map_doors`, `test_h3_page_map_moves` and `test_h3_page_map_terms` on
2026-11-24, so that the modules which compare with them share one copy.  The mapping modules
(those three) import no test module, directly or through a helper: what they borrowed from one
is copied here or in `_h3_place_stimuli` (2026-11-24).
What is here:

* the frozen copy of 07ba1a6b (F0b's doors): the four-field pose with its `points` and `moved`,
  `cell_points`, `from_level`, `from_native` and `to_pixels`, `color_region.region_window`,
  `calibrate.scan_points_yx` and `refine.local_segment`, verbatim but for the names, and
  `pose_bits`, which reads a pose by its four geometric fields;
* `bits`, which reads any value to the bit; the phase pairs; the pose knocked off the planted
  lattice and its first cell;
* the frozen batched candidate scan of 7353bf87 (`old_batched_refine_scan`, `OLD_SCAN`), and the
  one recording sampler and its driver (`RecordingSampler`, `sampled`, `assert_same_runs`), which
  `test_h3_page_map_moves`, `test_h3_page_map_doors` and `test_h3_place_terms_identity` each
  spelled until 2026-11-27;
* F1's planted window (`planted`: `SHAPE` cells with planted D and S at a level), the cells a
  lossy joint's band holds (`lost`), a version-2 truth list as the fact (`list_steps`) and a
  stepped fixture's own centres (`stepped_centres`);
* the stimuli the mapping modules borrow, moved here from the test modules that built them
  (2026-11-24), which now read them from here: `test_h3_plugins_pose`'s CMY R window,
  `test_h3_plugins_calibrate_refine`'s synthetic K print and `test_h3_contradiction`'s alarm
  bench;
* the source sweep (`swept`): the receiver's and the analyzer's production modules on one
  cached parse a process, which the name and door pins of `test_h3_page_map_terms` and the I7
  pins of `test_h3_page_map` read (the door pins left `test_h3_page_map_doors` on 2026-11-24).

Importing this module builds nothing.
"""

from __future__ import annotations

import ast
import dataclasses
import functools
import hashlib
import struct
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import scipy.ndimage
from scipy import ndimage

from holo.receiver import data
from holo.receiver.lib import geometry, page_map, page_terms
from holo.receiver.plugins import (calibrate, color_region, contradiction,
                                   place, pose, tiles)
from holo.receiver.tests import _h3_facts
from holo.receiver.tests import _h3_fixture_geometry as geo
from holo.receiver.tests import _h3_place_stimuli as stimuli
from holo.receiver.tests import _h3_sims_steps

if TYPE_CHECKING:
    import pytest

#: Level scales the random poses and placements are read at: whole, and the
#: ladder's fractional ones (3/2 at 600 dpi, 27/20 at 540 dpi) and a few more.
SCALES = (Fraction(1), Fraction(2), Fraction(3), Fraction(4), Fraction(8),
          Fraction(3, 2), Fraction(27, 20), Fraction(5, 2), Fraction(8, 3))


# ------------------------------------------------ the frozen references
# Verbatim from 07ba1a6b, the names prefixed `old`/`Old` and the module
# prefixes of names the old modules held bare added.

def old_cell_points(jacobian, origin_yx, cells_yx):
    cells = np.asarray(cells_yx, np.float64)
    return cells @ np.asarray(jacobian, np.float64).T + np.asarray(
        origin_yx, np.float64)


@dataclass(frozen=True)
class OldPose:
    origin_yx: tuple[float, float]
    jacobian_yx: tuple[tuple[float, float], tuple[float, float]]
    phase_yx: tuple[float, float]
    angle_deg: float

    def matrix(self):
        return np.asarray(self.jacobian_yx, np.float64)

    @property
    def pitch_px(self):
        return page_map.pitch_of(self.matrix())

    def points(self, cells_yx):
        return old_cell_points(self.matrix(), self.origin_yx, cells_yx)

    def moved(self, dtheta_deg, du_cells, dv_cells):
        jacobian0 = self.matrix()
        jacobian = page_map.rotation(dtheta_deg) @ jacobian0
        origin = (np.asarray(self.origin_yx, np.float64)
                  + jacobian0 @ np.asarray((du_cells, dv_cells), np.float64))
        angle_deg = float(
            np.degrees(np.arctan2(jacobian[0, 1], jacobian[1, 1])))
        return OldPose(
            (float(origin[0]), float(origin[1])),
            tuple(tuple(float(value) for value in row) for row in jacobian),
            self.phase_yx, angle_deg)


def old_from_level(level_terms, frame):
    linear = level_terms[:, :2]
    turn = frame.turn_matrix()
    jacobian = linear if turn is None else linear @ turn
    origin = linear @ (frame.offset_cells() + 0.5) + level_terms[:, 2]
    return OldPose(
        (float(origin[0]), float(origin[1])),
        tuple(tuple(float(value) for value in row) for row in jacobian),
        (0.0, 0.0),
        float(np.degrees(np.arctan2(jacobian[0, 1], jacobian[1, 1]))))


def old_from_native(native_affine, scale, frame):
    return old_from_level(page_map.level_affine(native_affine, scale), frame)


def old_to_pixels(pose, cells_yx, shift_cells=None, shift_px=None):
    cells = cells_yx if shift_cells is None else cells_yx + shift_cells
    points = pose.points(cells)
    return (points if shift_px is None
            else points + np.asarray(shift_px, np.float64))


@dataclass(frozen=True)
class OldRegionWindow:
    """The old `region_window`'s answer, field for field
    (`color_region.RegionWindow`'s eleven).  The frozen copy below is the
    production composer of 07ba1a6b verbatim; it returns its fields in
    this record and not in a `RegionWindow` because `test_h3_hygiene`'s
    gate bans a fixture building that carrier by hand, and this module
    composes nothing by hand.  `pose_bits` reads the two records as one."""

    patch_ordinal: int
    window_id: tuple
    page: int
    local_cells_yx: np.ndarray
    page_cells_yx: np.ndarray
    scan_points_yx: np.ndarray
    shape_yx_cells: tuple[int, int]
    pose: OldPose
    pitch_px: float
    rotation: np.ndarray
    page_linear: np.ndarray


def old_region_window(store, wid):
    placement = store.placement(wid)
    extent = wid[3]
    shape = (extent[2] - extent[0], extent[3] - extent[1])
    frame = page_map.CellFrame.window_cells(placement.rot_k, shape,
                                            placement.page_origin_yx)
    page_cells, local_cells = frame.on_page(placement.local_cells_yx,
                                            store.row.cells_yx)
    scale = store.level(wid[0], wid[1]).scale
    level_terms = page_map.level_affine(placement.native_affine, scale)
    pose = old_from_level(level_terms, frame)
    points = old_to_pixels(pose, local_cells)
    return OldRegionWindow(
        patch_ordinal=placement.patch_ordinal,
        window_id=wid,
        page=placement.page,
        local_cells_yx=local_cells,
        page_cells_yx=page_cells,
        scan_points_yx=points,
        shape_yx_cells=shape,
        pose=pose,
        pitch_px=placement.pitch_px / float(scale),
        rotation=frame.turn_matrix(),
        page_linear=level_terms[:, :2])


def old_scan_points_yx(native_affine, frame, page_cells_yx,
                       offsets_px=None):
    pose = old_from_native(tuple(native_affine), frame,
                           page_map.CellFrame.page_cells((0, 0)))
    return old_to_pixels(pose, np.asarray(page_cells_yx, np.float64),
                         shift_px=offsets_px)


def old_local_segment(native_affine, source_per_output, page_cells_yx):
    cells = np.asarray(page_cells_yx, np.int64)
    corner = cells.min(axis=0).astype(np.int64)
    pose = old_from_native(native_affine, source_per_output,
                           page_map.CellFrame.page_cells(corner))
    local = (cells - corner).astype(np.int64)
    return pose, local


# ------------------------------------------------------------- the bits

def pose_bits(value):
    """A value's exact bits: arrays by dtype, shape and bytes, floats by
    their IEEE bytes, a pose by its four geometric fields (the old pose
    has no terms; the new one's are checked to be `NO_TERMS` apart),
    dataclasses and containers member by member."""
    if isinstance(value, np.ndarray):
        return ("array", value.dtype.str, value.shape,
                np.ascontiguousarray(value).tobytes())
    if isinstance(value, (float, np.floating)):
        return (type(value).__name__, struct.pack("<d", float(value)))
    if isinstance(value, (page_map.Pose, OldPose)):
        return ("pose", pose_bits(value.origin_yx), pose_bits(value.jacobian_yx),
                pose_bits(value.phase_yx), pose_bits(value.angle_deg))
    if isinstance(value, (color_region.RegionWindow, OldRegionWindow)):
        assert ([f.name for f in dataclasses.fields(value)]
                == [f.name for f in dataclasses.fields(OldRegionWindow)])
        return ("region_window",
                tuple((field.name, pose_bits(getattr(value, field.name)))
                      for field in dataclasses.fields(value)))
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return (type(value).__name__,
                tuple((field.name, pose_bits(getattr(value, field.name)))
                      for field in dataclasses.fields(value)))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(pose_bits(item) for item in value))
    if isinstance(value, (bool, int, np.integer, str, type(None))):
        return (type(value).__name__, value)
    raise TypeError(f"no bits for {type(value).__name__}")


def bits(value):
    """A value's exact bits: arrays by dtype, shape and bytes, floats by
    their IEEE bytes, dataclasses and containers member by member."""
    if isinstance(value, np.ndarray):
        return ("array", value.dtype.str, value.shape,
                np.ascontiguousarray(value).tobytes())
    if isinstance(value, (float, np.floating)):
        return (type(value).__name__, struct.pack("<d", float(value)))
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return (type(value).__name__,
                tuple((field.name, bits(getattr(value, field.name)))
                      for field in dataclasses.fields(value)
                      if field.name != "row"))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(bits(item) for item in value))
    if isinstance(value, (bool, int, np.integer, str, type(None))):
        return (type(value).__name__, value)
    raise TypeError(f"no bits for {type(value).__name__}")


# ------------------------------------------------------ random placements

def random_affine(rng: np.random.Generator) -> tuple[float, ...]:
    """A native affine as placement writes one: a small turn, unequal
    pitches, a shear, any quarter turn folded in, an offset on a page."""
    pitch = rng.uniform(4.0, 16.0, 2)
    linear = (page_map.rotation(rng.uniform(-3.0, 3.0))
              @ np.asarray(((1.0, rng.uniform(-0.03, 0.03)), (0.0, 1.0)))
              @ np.diag(pitch))
    turn = page_map.CellFrame.window_cells(
        int(rng.integers(4)), (8, 8), (0, 0)).turn_matrix()
    linear = linear @ turn
    offset = rng.uniform(-200.0, 30000.0, 2)
    return (float(linear[0, 0]), float(linear[0, 1]), float(offset[0]),
            float(linear[1, 0]), float(linear[1, 1]), float(offset[1]))


# ------------------------------------------- the frozen scan and the sampler

def old_batched_refine_scan(pixels, pose, points, midpoint, train, heldout,
                            expected, expected_sign, angles, phases):
    """`pose._batched_refine_scan` verbatim from 7353bf87, whose
    `plugins/pose.py` is the receiver's before phase 1 (8efe4c74) to the
    byte (moved here from `test_h3_page_map_moves` on 2026-11-27)."""
    jacobian0 = pose.matrix()
    origin = np.asarray(pose.origin_yx, np.float64)
    local = points.astype(np.float64)
    rotated = np.stack([
        local @ (page_map.rotation(float(delta_angle)) @ jacobian0).T
        for delta_angle in angles])
    phase_pairs = np.stack(
        np.meshgrid(phases, phases, indexing="ij"), axis=-1).reshape(-1, 2)
    bases = np.stack([
        origin + jacobian0 @ np.array([float(delta_y), float(delta_x)])
        for delta_y, delta_x in phase_pairs])
    scan_points = rotated[:, None, :, :] + bases[None, :, None, :]
    hypotheses = angles.size * phase_pairs.shape[0]
    means = ndimage.map_coordinates(
        pixels.filtered,
        scan_points.reshape(
            hypotheses, local.shape[0], 2).transpose(2, 0, 1),
        order=1, cval=pixels.backing)
    margins = np.mean(
        (midpoint - means[:, train]) * -expected_sign[train], axis=1)
    heldout_mismatches = np.mean(
        (means[:, heldout] < midpoint) != (expected[heldout] > 0), axis=1)
    winner = 0 if np.isnan(margins[0]) else int(np.nanargmax(margins))
    angle_index, phase_index = divmod(winner, phase_pairs.shape[0])
    return (float(margins[winner]),
            float(angles[angle_index]),
            float(phase_pairs[phase_index, 0]),
            float(phase_pairs[phase_index, 1]),
            float(heldout_mismatches[winner]))


#: A patch, as `sampled` sets it for one run: (module, name, value).
Patch = tuple[object, str, object]
#: The candidate scan before its move into the mapping, patched in.
OLD_SCAN: tuple[Patch, ...] = (
    (pose, "_batched_refine_scan", old_batched_refine_scan),)
#: `ndimage.map_coordinates` itself, taken when this module is imported,
#: before any test patches it.
REAL_SAMPLE = ndimage.map_coordinates
#: One sampler call as recorded: the raster's (dtype, shape, sha256 of its
#: bytes), a copy of the coordinates, the options sorted.
Call = tuple[tuple[str, tuple[int, ...], str], np.ndarray, tuple]
#: A recorded run: its sampler calls in order, and its result.
Run = tuple[list[Call], object]


class RecordingSampler:
    """`ndimage.map_coordinates`, recording every call: the raster by its
    dtype, shape and the sha256 of the bytes it holds at that call, a copy
    of the coordinates, the options.  The digest is per call: the readers
    cut and filter their crops inside a run, and the two runs compared build
    their pixels apart, so neither the object nor a digest taken once per
    object stands for the bytes sampled.  A raster sampled again is not
    hashed again where its bytes are the bytes it was hashed at, compared
    whole at every call (a memory compare, a fraction of a hash); the
    sampler holds each raster it saw, so that no id is reused."""

    def __init__(self) -> None:
        self.calls: list[Call] = []
        self._held: dict[int, tuple[np.ndarray, bytes,
                                    tuple[str, tuple[int, ...], str]]] = {}

    def _digest(self, raster: np.ndarray) -> tuple[str, tuple[int, ...], str]:
        array = np.ascontiguousarray(raster)
        content = array.tobytes()
        shape = (array.dtype.str, array.shape)
        held = self._held.get(id(raster))
        if held is None or held[2][:2] != shape or held[1] != content:
            held = (raster, content,
                    (*shape, hashlib.sha256(content).hexdigest()))
            self._held[id(raster)] = held
        return held[2]

    def __call__(self, raster: np.ndarray, coordinates: np.ndarray,
                 **options: object) -> np.ndarray:
        self.calls.append((self._digest(raster),
                           np.array(coordinates, copy=True),
                           tuple(sorted(options.items()))))
        return REAL_SAMPLE(raster, coordinates, **options)


def sampled(monkeypatch: pytest.MonkeyPatch, run: Callable[[], object],
            patches: Iterable[Patch] = ()) -> Run:
    """`run()` under `patches` (a frozen tree, a planted mutation, or none:
    the tree as it is), set for that run alone, with every sampler call
    recorded."""
    sampler = RecordingSampler()
    with monkeypatch.context() as patch:
        patch.setattr(scipy.ndimage, "map_coordinates", sampler)
        for module, name, value in patches:
            patch.setattr(module, name, value)
        result = run()
    return sampler.calls, result


def assert_same_runs(before: Run, after: Run,
                     read: Callable[[object], object] = bits) -> Run:
    """Two recorded runs equal at every sampler call (the raster's digest
    and the options by value, the coordinates read by `read`) and in their
    results (read by `read`, `bits` by default); `after`."""
    assert len(before[0]) == len(after[0]), "the runs differ in their call count"
    for index, (one, other) in enumerate(zip(before[0], after[0])):
        assert (one[0], one[2]) == (other[0], other[2]), \
            f"the runs differ at call {index}"
        assert read(one[1]) == read(other[1]), f"the runs differ at call {index}"
    assert read(before[1]) == read(after[1]), "the runs differ in their result"
    return after


# ------------------------------------------------ the planted lattice of F0

def pairs(phases: np.ndarray) -> np.ndarray:
    return np.stack(np.meshgrid(phases, phases, indexing="ij"),
                    axis=-1).reshape(-1, 2)


#: A pose knocked off the planted lattice, which the refinement pulls back
#: (measured 2026-11-21: it adopts -0.15 deg and (-0.1875, 0.0625) cells,
#: held-out mismatch 0.0215 before and 0 after).
KNOCKED_OFF = (0.1, 0.12, -0.1)


def first_cell(origin_yx, jacobian, lattice_origin_yx) -> tuple[int, int]:
    """The page cell a fitted pose's origin lands on, on a lattice whose
    cell 0 starts at `lattice_origin_yx` (`test_h3_plugins_pose`'s)."""
    truth = (np.asarray(lattice_origin_yx, np.float64)
             + jacobian @ np.full(2, 0.5))
    cell = np.rint(np.linalg.solve(jacobian,
                                   np.asarray(origin_yx) - truth))
    return int(cell[0]), int(cell[1])


# ---------------------------------------------- F1's planted window

K_DOTS = 3
SHAPE = (120, 90)
#: Planted D on the window's two local axes, (cell, dots, sign), k = 3:
#: both signs on each axis, d = 2 on both.
PLANTED_STEPS = (((10, 1, 1), (33, 1, -1), (57, 2, 1), (80, 1, 1),
                  (101, 2, -1)),
                 ((5, 1, -1), (40, 1, 1), (70, 2, 1)))
#: Planted S on the two raster axes, (px into the window's span, size px):
#: a loss and a gain on y, a loss on x, sizes about the Canon's 3 px.
PLANTED_JOINTS = (((180.0, 3.0), (455.5, -2.5)), ((230.25, 3.4),))


def slices(steps=PLANTED_STEPS, joints=PLANTED_JOINTS, *, span, scale):
    """The planted slices in `data.Placement`'s form: per local axis
    (cells int16, dots int8, signs int8), then k; per scan axis the
    joints as the capture gives them, native px by centre: each one's scan
    position the planted offset (native px) past the native px of `span`'s
    start (the window's raster span at the level of scale `scale`), and
    its planted size (native px)."""
    print_steps = (*(
        (np.asarray([c for c, _d, _s in axis], np.int16),
         np.asarray([d for _c, d, _s in axis], np.int8),
         np.asarray([s for _c, _d, s in axis], np.int8)) for axis in steps),
        K_DOTS)
    scan = tuple(
        (np.asarray([float(scale) * (span[axis][0] + 0.5) - 0.5 + at
                     for at, _l in joints[axis]], np.float64),
         np.asarray([size for _at, size in joints[axis]], np.float64))
        for axis in (0, 1))
    return print_steps, scan


def planted(rot_k: int, scale: Fraction, *, with_scan: bool = True,
            steps=PLANTED_STEPS, joints=PLANTED_JOINTS):
    """A placed window of `SHAPE` with planted D and S, at a level."""
    pitch = 8.0
    native = (pitch, 0.3, 4000.0, -0.25, pitch * 1.013, 3000.0)
    turn = page_map.CellFrame.window_cells(rot_k, SHAPE, (0, 0)).turn_matrix()
    linear = np.asarray(native, np.float64).reshape(2, 3)[:, :2] @ turn.T
    native = (float(linear[0, 0]), float(linear[0, 1]), native[2],
              float(linear[1, 0]), float(linear[1, 1]), native[5])
    wid = ("cap", 1, 0, (300, 200, 300 + SHAPE[0], 200 + SHAPE[1]))
    placement = geo.window_placement(wid, native,
                                     geo.grid_cells((0, 0), SHAPE),
                                     rot_k=rot_k)
    frame = page_map.CellFrame.window_cells(rot_k, SHAPE, (300, 200))
    bare = page_map.pose_for(placement, frame, scale)
    span = page_map.planned_span(bare, ((0, 0), SHAPE))
    print_steps, scan = slices(steps, joints, span=span, scale=scale)
    if not with_scan:
        scan = ((np.zeros(0), np.zeros(0)), (np.zeros(0), np.zeros(0)))
    placement = dataclasses.replace(placement, print_steps=print_steps,
                                    scan_joints=scan)
    pose = page_map.pose_for(placement, frame, scale)
    return placement, frame, pose


def lost(pose: page_map.Pose, cells: np.ndarray) -> np.ndarray:
    """The cells whose device point lies in a lossy joint's band, which
    no scan px shows (`lib/page_terms`): [X - l / (1 - slope), X)."""
    device = dataclasses.replace(pose, terms=page_map.NO_TERMS).points(
        cells + page_terms.print_shift(pose.terms, cells))
    held = np.zeros(cells.shape[0], bool)
    for axis, (positions, sizes) in enumerate(pose.terms.joints):
        slope = pose.terms.joint_line_yx[axis][0]
        for at, size in zip(positions, sizes):
            if size > 0.0:
                held |= ((device[:, axis] >= at - size / (1.0 - slope))
                         & (device[:, axis] < at))
    return held


# ---------------------------------------------- a stepped fixture's truth list

#: Dots along an axis for D's own count, any bound past the K page's
#: 448 cells of 3 dots (the count only reads the dots before a cell).
PAGE_DOTS_BOUND = 3 * 512


def list_steps(truth: dict, regions: tuple = ()) -> data.CaptureSteps:
    """A version-2 truth list as the fact: its px are native by centre
    already (`_h3_sims_steps._conventions`), so nothing is converted; every
    line on region 0.  Over `regions` (each with `region_index`,
    `origin_yx` and `extent_px`, as `data.Region`) each axis's cell size is
    the format's formula (`sawtooth_file.mean_cell_px`) on the device size
    the render was made at (the list's `pitch`), where a line stands."""
    def axis(key: str, joints: str, position: str) -> data.StepAxis:
        lines = truth[key]["lines"]
        found = truth[joints]["lines"]
        return _h3_facts.step_axis(
            polylines=[line["points"] for line in lines],
            region=[0] * len(lines), dots=[l["dots"] for l in lines],
            sign=[l["sign"] for l in lines],
            joint_position_px=[j[position] for j in found],
            joint_size_px=[j["loss_px"] for j in found])

    return _h3_facts.steps_fact(
        "cap", int(truth["k_dots"]), regions, axis("rows", "row_joints", "y_px"),
        axis("cols", "joints", "x_px"),
        device_px=tuple(float(truth["pitch"][name]["cell_px"])
                        for name in ("rows", "cols")))


def stepped_centres(truth: dict, steps, origin, local) -> np.ndarray:
    """Each local cell's centre in the stepped capture, from the fixture's
    own dot counts and its clean page affine (cells by edge to px)."""
    k = int(truth["k_dots"])
    affine = np.asarray(truth["page_affine_cells_to_px"], np.float64)
    page = np.asarray(local, np.int64) + np.asarray(origin, np.int64)
    edge = np.empty(page.shape, np.float64)
    for axis, lines in enumerate((steps.rows, steps.cols)):
        cum = np.concatenate(([0], np.cumsum(_h3_sims_steps.dot_counts(
            PAGE_DOTS_BOUND, lines, k))))
        n = page[:, axis]
        edge[:, axis] = 0.5 * (cum[n * k] + cum[(n + 1) * k]) / k
    return edge @ affine[:, :2].T + affine[:, 2]


# ------------------------------------- the stimuli the mapping borrows
# Copied on 2026-11-24 from the test modules that first built them, so that
# the mapping modules import no test module (STEP-TERMS-PLAN's suite plan,
# section 4); the same day those modules gave up their own copies and read
# these (the whole-lane review), so each stimulus has one spelling.  The
# chain probes of `test_h3_mapping_ties` and `test_h3_place_exact_scale`
# left this module with their one reader here (R9 B4): those modules hold
# the only spelling.

# `test_h3_plugins_pose`'s CMY R window, drawn on the planted lattice of
# `_h3_place_stimuli` (`LATTICE_*`, `render_states`).
#: The R plane of a cmy page (R7, R24): C dark, W, Y and M light, at R of
#: e043c sheet 3's bars (`_h3_sims_cmy.e043c_sheet3_bars`), indexed by
#: presence id W 0, C 1, M 2, Y 4.
CMY_ROW = "c3-cmy-r0850@10x10"
CMY_R_LEVELS = (231.0, 51.0, 217.0, 0.0, 230.0)
CMY_STATES_SEED = 20261012
#: The lattice's one rasteriser and noise seed are `_h3_place_stimuli`'s; these names are the
#: same objects (one rasteriser, one seed, 2026-11-24, R9 B15).
RENDER_NOISE_SEED = stimuli.LATTICE_NOISE_SEED
render_states = stimuli.render_states


# `test_h3_plugins_calibrate_refine`'s synthetic K page: its placement and
# its print shifted by a quarter cell off it, with the raw plane.
K_FOSSIL = "L:c3-r0550@2240x1536"
K_SAMPLE_AFFINE = (7.0, 0.02, 60.0, -0.03, 7.05, 50.0)
K_SAMPLE_PITCH_PX = 7.0
K_FIT_TILE = (0, 1, 1)
K_FIT_SHIFT_CELLS = 0.25
K_FIT_PAPER = 235.0
K_FIT_INK = 60.0
#: `refine_window` is handed the print's raw plane as its crop: a raster
#: no box has filtered, which is a box of one pixel (`lib/aperture`).
K_RAW_PLANE_WIDTH_PX = 1
K_PRINT_SEED = 4242


def k_placement(rot_k: int, extent: tuple[int, int, int, int],
                local: np.ndarray,
                origin: tuple[int, int] = (128, 192)) -> data.Placement:
    return data.Placement(
        window_id=("cap", 0, 0, extent), capture_id="cap", level_index=0,
        region_index=0, patch_ordinal=0, page=0, rot_k=rot_k,
        page_origin_yx=origin, native_affine=K_SAMPLE_AFFINE,
        pitch_px=K_SAMPLE_PITCH_PX, route="word", local_cells_yx=local)


def k_shifted_print(k_row: object, k_geometry: object,
                    lookup: calibrate.SiteLookup, du_cells: float) -> tuple:
    """(placement, evidence, plane, printed): the tile printed `du_cells`
    off its placement along the first axis, read by `calibrate_window`."""
    shape = (geometry.TILE_CELLS, geometry.TILE_CELLS)
    local = np.stack(np.meshgrid(np.arange(shape[0]), np.arange(shape[1]),
                                 indexing="ij"), axis=-1).reshape(-1, 2)
    placement = k_placement(0, (0, 0) + shape, local,
                            origin=(geometry.TILE_CELLS, geometry.TILE_CELLS))
    cells = calibrate.window_page_cells(placement, shape, k_row.cells_yx)
    rng = np.random.default_rng(K_PRINT_SEED)
    user = rng.integers(0, 2, size=k_row.streams[0].user_bits,
                        dtype=np.uint8)
    field = tiles.printed_cells_for(k_row, k_geometry, *K_FIT_TILE, user)
    ink = field[cells[:, 0] % geometry.TILE_CELLS,
                cells[:, 1] % geometry.TILE_CELLS]
    matrix = np.asarray(K_SAMPLE_AFFINE, np.float64).reshape(2, 3)
    truth = matrix.copy()
    truth[:, 2] += matrix[:, :2] @ np.asarray((du_cells, 0.0), np.float64)
    points = (cells.astype(np.float64) + 0.5) @ truth[:, :2].T + truth[:, 2]
    plane = np.full((int(np.ceil(points[:, 0].max())) + 20,
                     int(np.ceil(points[:, 1].max())) + 20), K_FIT_PAPER,
                    np.float32)
    for point, dark in zip(np.rint(points).astype(np.int64), ink,
                           strict=True):
        if dark:
            plane[point[0] - 1:point[0] + 2,
                  point[1] - 1:point[1] + 2] = K_FIT_INK
    evidence = calibrate.calibrate_window(
        (plane,), placement, shape, k_row, lookup, K_SAMPLE_PITCH_PX,
        Fraction(1))
    return placement, evidence, plane, {K_FIT_TILE: field}


# `test_h3_contradiction`'s bench: one region of `_h3_facts`' capture at
# 6 px a cell, its window lattice HOME, EAST and their overlap, in region
# cells (`geometry.window_starts(341)` over a 2048 px region).
ALARM_PITCH_PX = 6.0
ALARM_HOME_CELLS = (0, 0, 200, 200)
ALARM_EAST_CELLS = (0, 141, 200, 341)
ALARM_OVERLAP_CELLS = (0, 141, 200, 200)


def alarm_placement(extent: tuple[int, int, int, int],
                    offset_cells: tuple[float, float] = (0.0, 0.0)
                    ) -> data.Placement:
    """A placement of `extent` that reads the paper cell under it as the
    page cell `offset_cells` away (zero is the honest one)."""
    dy, dx = offset_cells
    return data.Placement(
        window_id=(_h3_facts.CAPTURE_ID, 0, 0, extent),
        capture_id=_h3_facts.CAPTURE_ID, level_index=0, region_index=0,
        patch_ordinal=0, page=0, rot_k=0,
        page_origin_yx=(extent[0], extent[1]),
        native_affine=(ALARM_PITCH_PX, 0.0, -ALARM_PITCH_PX * dy - 0.5,
                       0.0, ALARM_PITCH_PX, -ALARM_PITCH_PX * dx - 0.5),
        pitch_px=ALARM_PITCH_PX, route=place.ROUTE_WORD,
        local_cells_yx=_h3_facts.tile_cells())


def alarm_store() -> object:
    """A store with the bench's one-level capture and its region,
    supported over its whole extent so the plan lays the windows."""
    base = _h3_facts.capture()
    capture = dataclasses.replace(base, levels=(data.Level(
        index=0, ppc=Fraction(4), scale=Fraction(1),
        shape_px=base.shape_px, label="l0"),))
    survey = _h3_facts.survey()
    region = dataclasses.replace(survey.regions[0],
                                 cells=np.ones((64, 64), bool))
    store = _h3_facts.new_engine()
    store._ingest(capture)
    store._ingest(dataclasses.replace(survey, regions=(region,)))
    return store


def alarm_find(store: object, standing: data.Placement,
               arriving: data.Placement) -> tuple[data.Contradiction, ...]:
    store._ingest(standing)
    return contradiction.find(store, arriving)


# ------------------------------------------------------- the source sweep
# The receiver's and the analyzer's production modules on ONE parse a
# process (`swept`, cached): each file's names, the attributes it reads and
# the functions it calls, taken in one walk of its tree.  The name and door
# pins of `test_h3_page_map_terms` and the I7 pins of `test_h3_page_map`
# read it.

RECEIVER_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RECEIVER_ROOT.parents[2]


@dataclass(frozen=True)
class Source:
    tree: ast.Module
    #: Every name it binds, reads or imports (`source_facts`).
    names: frozenset[str]
    #: Every attribute it reads (`x.terms`).
    attributes: frozenset[str]
    #: Every function it calls, by its last name (`page_map.pose_for(...)`).
    calls: frozenset[str]


def call_name(node: ast.Call) -> str:
    func = node.func
    return (func.attr if isinstance(func, ast.Attribute)
            else func.id if isinstance(func, ast.Name) else "")


def source_facts(tree: ast.Module) -> Source:
    """One walk of a module's tree: every name it binds, reads or imports (a Name's id, an
    attribute, a class or function defined, an import's last name and its alias), the
    attributes alone, and the calls by their last name."""
    names: set[str] = set()
    attributes: set[str] = set()
    calls: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            attributes.add(node.attr)
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            names.add(node.name)
        elif isinstance(node, (ast.ImportFrom, ast.Import)):
            names.update(alias.name.split(".")[-1] for alias in node.names)
            names.update(alias.asname for alias in node.names if alias.asname)
        elif isinstance(node, ast.Call):
            calls.add(call_name(node))
    return Source(tree, frozenset(names | attributes), frozenset(attributes),
                  frozenset(calls))


@functools.cache
def swept() -> dict[str, Source]:
    """The receiver's production modules and the analyzer's, parsed once a process, by path
    from the repository root."""
    receiver = [path for path in RECEIVER_ROOT.rglob("*.py")
                if "tests" not in path.parts and "docs" not in path.parts]
    analyzer = [path for path in (REPO_ROOT / "analyzer").rglob("*.py")
                if "tests" not in path.parts]
    assert receiver and analyzer
    return {str(path.relative_to(REPO_ROOT)): source_facts(ast.parse(
                path.read_text(), filename=str(path)))
            for path in sorted(receiver + analyzer)}
