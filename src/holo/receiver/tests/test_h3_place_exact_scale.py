"""Placement at a level whose scale is not a whole number.

The ladder's coarsest level is always 2 ppc (`decimate.auto_ppc_levels`),
so its scale is 3/2 for 3-dot cells read at 600 dpi and 27/20 at 540
dpi.  Placement used to truncate it (`int(level.scale)`) in the region
frame, the support pixels, the chain prediction and the native affine
it writes; on the stage-4 K captures no placement landed at level 0
(`measure/mapping_ab/README.md`, the baseline of 2026-11-14).  These
tests hold each of those four against exact arithmetic in Fractions,
and place one K window on pixels at a level of scale 3/2.  Whole scales
are in the cases too: there the exact rule gives the old one's bits
(MAPPING-PLAN section 4, the exact scale).
"""
from __future__ import annotations

import dataclasses
import math
from fractions import Fraction

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.lib import geometry, page_map
from holo.receiver.lib.decimate import as_fraction
from holo.receiver.plugins import intake, place, place_pass, words
from holo.receiver.tests import _h3_place_stimuli as stimuli

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion is against exact arithmetic or the page's true map.

FRACTIONAL_SCALES = (Fraction(3, 2), Fraction(27, 20), Fraction(5, 2),
                     Fraction(7, 3), Fraction(8, 3))
WHOLE_SCALES = (Fraction(1), Fraction(2), Fraction(3), Fraction(4),
                Fraction(6), Fraction(8))
ALL_SCALES = FRACTIONAL_SCALES + WHOLE_SCALES
TURNS = (0, 1, 2, 3)

DPI = 600.0
PITCH_IN = Fraction(1, 200)
SURVEY_STEP_PX = 16
REGION_ORIGIN_YX = (101, 64)
REGION_EXTENT_PX = (307, 251)
SURVEY_SEED = 20261114

#: The probe window of the chain prediction: a small turn, unequal
#: pitches, a non-square shape and an origin with fractional parts.
PROBE_PITCH_YX_PX = (2.01, 1.98)
PROBE_ANGLE_DEG = 0.6
PROBE_ORIGIN_LEVEL_YX = (812.37, 455.61)
PROBE_SHAPE_CELLS = (40, 64)
PROBE_PAGE_ORIGIN_YX = (400, 300)
PROBE_SHIFTS = ((0, 0), (3, -5), (-7, 11), (17, 2))

#: The rendered K page (`_h3_place_stimuli.k_page`): `c3` cells of 3
#: printed dots, 3 native px at 600 dpi, read at level 0 of the ladder
#: (2 ppc, scale 3/2).  Its paper level is the region frames' below too.
K_PAPER = stimuli.K_PAPER
#: Of the fitted native affine against the page's true one: its 2 x 2
#: to 1 % of a pitch, its corners to a quarter of a cell.
K_LINEAR_TOL = 0.01
K_CORNER_TOL_CELLS = 0.25


def _level(scale: Fraction) -> data.Level:
    return data.Level(index=0, ppc=as_fraction(DPI) * PITCH_IN / scale,
                      scale=scale, shape_px=(4000, 4000), label="l00")


def _region(cells: np.ndarray) -> data.Region:
    cells = np.asarray(cells, bool)
    cells.setflags(write=False)
    return data.Region(
        capture_id="cap", region_index=0, origin_yx=REGION_ORIGIN_YX,
        step_px=SURVEY_STEP_PX, cells=cells, extent_px=REGION_EXTENT_PX,
        area_mm2=100.0, median_tensor_score=1.0)


def _survey_cells() -> np.ndarray:
    rng = np.random.default_rng(SURVEY_SEED)
    shape = (-(-REGION_EXTENT_PX[0] // SURVEY_STEP_PX),
             -(-REGION_EXTENT_PX[1] // SURVEY_STEP_PX))
    return rng.random(shape) < 0.7


def _frame(scale: Fraction) -> place.RegionFrame:
    frame = place.region_frame(_region(_survey_cells()), _level(scale),
                               PITCH_IN, DPI, float(K_PAPER))
    assert frame is not None
    return frame


# ------------------------------ the level rule in whole numbers, both ways

def _containing_level_pixel(native: int, scale: Fraction) -> int:
    """In Fractions: the j with j*s <= n < (j + 1)*s, by pixel edge."""
    j = math.floor(Fraction(native) / scale)
    assert j * scale <= native < (j + 1) * scale
    return j


def _native_pixel_at_centre(level: int, scale: Fraction) -> int:
    """In Fractions: the n with n <= (j + 1/2)*s < n + 1."""
    centre = (level + Fraction(1, 2)) * scale
    n = math.floor(centre)
    assert n <= centre < n + 1
    return n


@pytest.mark.parametrize("scale", ALL_SCALES, ids=str)
def test_the_whole_number_level_rule_is_exact_both_ways(scale):
    natives = np.arange(0, 400, dtype=np.int64)
    levels = np.arange(0, 300, dtype=np.int64)
    assert np.array_equal(
        geometry.level_pixel_containing(natives, scale),
        [_containing_level_pixel(int(n), scale) for n in natives])
    assert np.array_equal(
        geometry.native_pixel_at_level_centre(levels, scale),
        [_native_pixel_at_centre(int(j), scale) for j in levels])
    if scale.denominator == 1:
        # the rule the code had before the exact scale, at whole scales
        whole = int(scale)
        assert np.array_equal(
            geometry.native_pixel_at_level_centre(levels, scale),
            levels * whole + whole // 2)
        assert np.array_equal(
            geometry.level_pixel_containing(natives, scale),
            natives // whole)


# --------------------------------------------------------- the region frame

@pytest.mark.parametrize("scale", ALL_SCALES, ids=str)
def test_region_frame_holds_the_level_s_exact_scale(scale):
    frame = _frame(scale)
    pitch_native = as_fraction(DPI) * PITCH_IN
    assert isinstance(frame.scale, Fraction) and frame.scale == scale
    assert frame.pitch_native_px == float(pitch_native)
    assert frame.pitch_level_px == float(pitch_native / scale)
    assert frame.origin_native_yx == REGION_ORIGIN_YX
    assert frame.origin_level_yx == tuple(
        _containing_level_pixel(n, scale) for n in REGION_ORIGIN_YX)
    if scale.denominator != 1:
        truncated = int(scale)
        assert frame.pitch_level_px != float(pitch_native / truncated)


@pytest.mark.parametrize("scale", ALL_SCALES, ids=str)
def test_support_pixels_read_the_survey_cell_under_each_level_centre(scale):
    frame = _frame(scale)
    level_origin = frame.origin_level_yx
    span = (int(REGION_EXTENT_PX[0] / scale) + 6,
            int(REGION_EXTENT_PX[1] / scale) + 6)
    y0, x0 = level_origin[0] - 3, level_origin[1] - 3
    y1, x1 = y0 + span[0], x0 + span[1]
    got = place_pass.support_pixels(frame, y0, y1, x0, x1)
    cells = frame.survey_cells
    ny = [_native_pixel_at_centre(j, scale) - REGION_ORIGIN_YX[0]
          for j in range(y0, y1)]
    nx = [_native_pixel_at_centre(k, scale) - REGION_ORIGIN_YX[1]
          for k in range(x0, x1)]
    want = np.zeros((y1 - y0, x1 - x0), bool)
    for iy, row in enumerate(ny):
        for ix, col in enumerate(nx):
            if (0 <= row < REGION_EXTENT_PX[0]
                    and 0 <= col < REGION_EXTENT_PX[1]):
                want[iy, ix] = cells[row // SURVEY_STEP_PX,
                                     col // SURVEY_STEP_PX]
    assert got.any() and not got.all()
    assert np.array_equal(got, want)
    # a span wholly off the region, below it and to its right
    far = place_pass.support_pixels(frame, y1 + 5, y1 + 9, x1 + 5, x1 + 12)
    assert far.shape == (4, 7) and not far.any()


# ------------------------------------------------------ the chain prediction

def _probe_jacobian() -> np.ndarray:
    angle = math.radians(PROBE_ANGLE_DEG)
    turn = np.asarray(((math.cos(angle), -math.sin(angle)),
                       (math.sin(angle), math.cos(angle))))
    return turn @ np.diag(PROBE_PITCH_YX_PX)


def _exact_prediction(native_affine: tuple[float, ...], scale: Fraction,
                      target_origin_yx: tuple[float, float],
                      rot_k: int) -> tuple[int, int]:
    """The page origin of a window at `target_origin_yx`, composed down to
    the level and solved in Fractions: L u = target - c - L (1/2, 1/2),
    then the turn's translation off, rounded half to even."""
    a, b, c, d, e, f = (Fraction(term) for term in native_affine)
    inverse = 1 / scale
    shift = (inverse - 1) / 2
    a, b, d, e = a * inverse, b * inverse, d * inverse, e * inverse
    c, f = c * inverse + shift, f * inverse + shift
    ry = Fraction(target_origin_yx[0]) - c - (a + b) / 2
    rx = Fraction(target_origin_yx[1]) - f - (d + e) / 2
    determinant = a * e - b * d
    uy = (e * ry - b * rx) / determinant
    ux = (a * rx - d * ry) / determinant
    _turn, translation = geometry.rotation_affine(rot_k, PROBE_SHAPE_CELLS)
    return (round(uy - Fraction(float(translation[0]))),
            round(ux - Fraction(float(translation[1]))))


@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", ALL_SCALES, ids=str)
def test_the_chain_prediction_composes_the_anchor_at_the_exact_scale(
        rot_k, scale):
    jacobian = _probe_jacobian()
    anchor = page_map.Pose(
        PROBE_ORIGIN_LEVEL_YX, tuple(map(tuple, jacobian.tolist())),
        (0.5, 0.5), PROBE_ANGLE_DEG, terms=page_map.NO_TERMS)
    native = page_map.to_native(
        anchor, scale, page_map.CellFrame.window_cells(
            rot_k, PROBE_SHAPE_CELLS, PROBE_PAGE_ORIGIN_YX))
    zero = geometry.rotated_points(np.zeros((1, 2), np.int64),
                                   PROBE_SHAPE_CELLS, rot_k)[0]
    for shift in PROBE_SHIFTS:
        target = tuple(np.asarray(PROBE_ORIGIN_LEVEL_YX)
                       + jacobian @ np.asarray(shift, np.float64))
        turned = geometry.rotated_points(
            np.asarray([shift], np.int64), PROBE_SHAPE_CELLS, rot_k)[0] - zero
        truth = (PROBE_PAGE_ORIGIN_YX[0] + int(turned[0]),
                 PROBE_PAGE_ORIGIN_YX[1] + int(turned[1]))
        exact = _exact_prediction(native, scale, target, rot_k)
        assert exact == truth, (shift, exact, truth)
        got = place.predict_from_page_affine(
            native, jacobian, target, PROBE_SHAPE_CELLS, scale)
        assert got == (rot_k, exact), (shift, got, exact)


# ------------------------------------- one K window placed on pixels at 3/2

def _turned(image: np.ndarray, affine: tuple[float, ...],
            rot_k: int) -> tuple[np.ndarray, tuple[float, ...]]:
    """The capture turned by np.rot90, and the page's map with it: one
    quarter turn sends native (y, x) to (width - 1 - x, y)."""
    matrix = geometry.affine_matrix(affine)
    for _ in range(rot_k):
        width = image.shape[1]
        image = np.rot90(image)
        matrix = np.asarray(((0.0, -1.0), (1.0, 0.0))) @ matrix
        matrix[0, 2] += width - 1
    return np.ascontiguousarray(image), geometry.affine_terms(matrix)


@pytest.fixture(scope="module")
def k_page() -> tuple[np.ndarray, tuple[float, ...], words.ReferenceField]:
    """The page and its job have one spelling, `_h3_place_stimuli`'s
    (2026-11-24, the whole-lane review, R3 B18: they were spelled here and
    copied there)."""
    return stimuli.k_page()


def _place(native: np.ndarray, field: words.ReferenceField,
           seeds: tuple[place.Seed, ...]) -> place_pass.WindowPassResult:
    """`stimuli.k_job` at this test's seeds and stage, at the level of scale
    3/2 it is built at (its survey cells are read-only from the helper on,
    2026-11-24)."""
    job = stimuli.k_job(native, field)
    level = intake.build_levels(stimuli.K_DPI, field.row.pitch_in,
                                native.shape)[0]
    assert level.scale == Fraction(3, 2)
    (plane,) = job.planes
    assert plane.shape == level.shape_px
    return place_pass.run_window_pass(dataclasses.replace(
        job, seeds=seeds, stage=None if seeds else place.STAGE_WORD_CENTRE))


@pytest.mark.parametrize("route", (place.ROUTE_WORD, place.ROUTE_CHAIN))
@pytest.mark.parametrize("rot_k", TURNS)
def test_a_k_window_places_at_a_level_of_scale_3_2(k_page, rot_k, route):
    """Rendered at native, decimated to level 0 by the receiver's own
    kernel, placed through the production window pass: by its words, and
    by the chain from an anchor that holds the page's true map.  The
    native affine it is born with is the page's own."""
    native, truth, field = k_page
    native, truth = _turned(native, truth, rot_k)
    seeds = ((place.Seed("anchor", 0, 1.0, truth),)
             if route == place.ROUTE_CHAIN else ())
    result = _place(native, field, seeds)
    assert result.outcome == "accepted", result.outcome
    assert result.route == route
    placement = result.placement
    assert placement is not None and placement.page == 0
    got = geometry.affine_matrix(placement.native_affine)
    want = geometry.affine_matrix(truth)
    pitch = float(np.hypot(want[0, 0], want[1, 0]))
    assert np.abs(got[:, :2] - want[:, :2]).max() <= K_LINEAR_TOL * pitch
    height, width = field.row.cells_yx
    corners = np.asarray(((0, 0), (0, width), (height, 0), (height, width)),
                         np.float64)
    miss = np.abs(corners @ (got[:, :2] - want[:, :2]).T
                  + (got[:, 2] - want[:, 2])).max()
    assert miss <= K_CORNER_TOL_CELLS * pitch, miss
