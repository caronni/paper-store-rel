"""G2's missing ties (MAPPING-PLAN section 3): one pose, its forms.

`test_h3_plugins_sampling_geometry` already ties R6 (K's sample points,
`calibrate.scan_points_yx`), R4 (K refinement's pose) and R3 (the colour
window's pose) to 1e-9 px; this module adds placement's R1 through the
native affine R2, the chain prediction, `np.rot90`, the colour
refinement R5, the page field's two spellings and pixel to page cell
through the inverted native affine (T6).  `geometry.rotation_affine`
against `geometry.rotated_points` is pinned in `test_h3_plugins_pose`
(`test_rotation_affine_agrees_with_the_lib_rotated_points`); T3b ties
`page_map.CellFrame`, built on both, with its page origin.  Window poses
come through `_h3_fixture_geometry` only.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import geometry, page_map
from holo.receiver.plugins import (calibrate, color_refine, color_region,
                                   place, pose, refine)
from holo.receiver.tests import _h3_fixture_geometry as geo

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion is a tie between two production spellings.

AGREEMENT_TOL_PX = 1e-9
AGREEMENT_TOL_CELLS = 1e-9
#: `sample_segment` hands its means out as float32, so a tie read back
#: through its sampler is good to float32 at a few hundred px, not 1e-9.
SAMPLER_FLOAT32_TOL_PX = 1e-3
#: A half cell of this pose is about 3 level px on either axis.
HALF_CELL_FLOOR_PX = 2.5

TURNS = (0, 1, 2, 3)
WHOLE_SCALES = (1, 2, 4)
#: Placement writes its native affine and predicts the chain at the
#: level's exact scale, so the ties hold `to_native` and the chain
#: prediction at levels such as 3/2 (3-dot cells at 600 dpi) and 27/20
#: (at 540 dpi) too.  They hand the scale in themselves; that placement
#: passes the level's own is held by `test_h3_place_exact_scale`.
PLACEMENT_SCALES = (Fraction(1), Fraction(2), Fraction(4), Fraction(3, 2),
                    Fraction(27, 20))

PITCH_Y_PX = 6.02
PITCH_X_PX = 5.97
ANGLE_DEG = 0.7
CROP_ORIGIN_LEVEL_YX = (1200, 950)
POSE_ORIGIN_IN_CROP_YX = (34.37, 37.61)
WINDOW_SHAPE_CELLS = (40, 64)
PAGE_ORIGIN_CELLS_YX = (400, 300)
WHOLE_CELL_SHIFTS = ((3, -5), (-7, 11), (0, 1))

COLOR_FOSSIL = "L:c3-cmy7-p120-v0@2240x1536"
WINDOW_ID = ("cap", 3, 0, (100, 200, 100 + WINDOW_SHAPE_CELLS[0],
                           200 + WINDOW_SHAPE_CELLS[1]))
FIELD_SEED = 20261113
FIELD_SPREAD_DOTS = 1.5


def _jacobian() -> np.ndarray:
    """Local cell -> level px: a small turn and unequal pitches."""
    angle = np.radians(ANGLE_DEG)
    turn = np.asarray(((np.cos(angle), -np.sin(angle)),
                       (np.sin(angle), np.cos(angle))))
    return turn @ np.diag((PITCH_Y_PX, PITCH_X_PX))


def _origin_level_yx() -> tuple[float, float]:
    """The origin of the pose `place_pass` hands `page_map.to_native`:
    crop + pose origin."""
    return (CROP_ORIGIN_LEVEL_YX[0] + POSE_ORIGIN_IN_CROP_YX[0],
            CROP_ORIGIN_LEVEL_YX[1] + POSE_ORIGIN_IN_CROP_YX[1])


def _local_cells() -> np.ndarray:
    return geo.grid_cells((0, 0), WINDOW_SHAPE_CELLS)


def _placement_points_level(local_cells: np.ndarray) -> np.ndarray:
    """R1 spelled out, as `pose.sample_segment` reads it through
    `page_map.to_pixels` (`plugins/pose.py:575-582`), with the crop origin
    added back."""
    return (np.asarray(local_cells, np.float64) @ _jacobian().T
            + np.asarray(_origin_level_yx(), np.float64))


def _native_affine(rot_k: int,
                   scale: int | Fraction) -> tuple[float, ...]:
    """Placement's native affine, as `place_pass` writes it: its pose,
    origin moved by the crop's, through `page_map.to_native`."""
    placed = page_map.Pose(
        _origin_level_yx(), tuple(map(tuple, _jacobian().tolist())),
        (0.5, 0.5), ANGLE_DEG, terms=page_map.NO_TERMS)
    return page_map.to_native(
        placed, Fraction(scale),
        page_map.CellFrame.window_cells(rot_k, WINDOW_SHAPE_CELLS,
                                        PAGE_ORIGIN_CELLS_YX))


def _page_cells(local_cells: np.ndarray, rot_k: int) -> np.ndarray:
    return (geometry.rotated_points(local_cells, WINDOW_SHAPE_CELLS, rot_k)
            + np.asarray(PAGE_ORIGIN_CELLS_YX, np.int64))


def _window(rot_k: int, scale: int) -> color_region.RegionWindow:
    placement = geo.window_placement(
        WINDOW_ID, _native_affine(rot_k, scale), _local_cells(),
        page_origin_yx=PAGE_ORIGIN_CELLS_YX, rot_k=rot_k)
    return geo.window_pose(resolve_format_ref(COLOR_FOSSIL), placement,
                           scale=Fraction(scale))


def _max_abs(one: np.ndarray, other: np.ndarray) -> float:
    return float(np.abs(np.asarray(one) - np.asarray(other)).max())


# ------------------------------------------------ T1: R1 through R2 is R6

@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", PLACEMENT_SCALES, ids=str)
def test_placement_pose_through_the_native_affine_gives_k_s_sample_points(
        rot_k, scale):
    local = _local_cells()
    points_a = _placement_points_level(local)
    points_b = calibrate.scan_points_yx(
        _native_affine(rot_k, scale), Fraction(scale),
        _page_cells(local, rot_k))
    delta = _max_abs(points_a, points_b)
    assert delta <= AGREEMENT_TOL_PX, (rot_k, scale, delta)


@pytest.mark.parametrize("rot_k", TURNS)
def test_a_half_cell_slip_or_a_wrong_turn_breaks_the_placement_k_tie(rot_k):
    local = _local_cells()
    points_a = _placement_points_level(local)
    affine = _native_affine(rot_k, 2)
    page = _page_cells(local, rot_k)
    slipped = calibrate.scan_points_yx(affine, Fraction(2),
                                       page.astype(np.float64) - 0.5)
    assert _max_abs(points_a, slipped) > HALF_CELL_FLOOR_PX
    turned = calibrate.scan_points_yx(
        affine, Fraction(2), _page_cells(local, (rot_k + 1) % 4))
    assert _max_abs(points_a, turned) > HALF_CELL_FLOOR_PX
    unscaled = calibrate.scan_points_yx(affine, Fraction(1), page)
    assert _max_abs(points_a, unscaled) > HALF_CELL_FLOOR_PX
    swapped = calibrate.scan_points_yx(affine, Fraction(2), page)[:, ::-1]
    assert _max_abs(points_a, swapped) > HALF_CELL_FLOOR_PX


# Every other tie goes to the level and back through the one
# `geometry.rescale_pixels`, so a rescale rewritten elsewhere would pass
# them all (measured in review: with it patched to the identity, every
# other test of this module still passes).  This tie states the level's
# rule on its own side: level pixel j is the area mean of native
# [j*s, (j+1)*s), so its centre sits at native s*(j + 1/2) - 1/2
# (`lib/geometry.py:50-53`).

@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", (2, 4))
def test_native_points_follow_the_area_average_rule_of_the_level(
        rot_k, scale):
    local = _local_cells()
    level = _placement_points_level(local)
    native = calibrate.scan_points_yx(
        _native_affine(rot_k, scale), Fraction(1), _page_cells(local, rot_k))
    delta = _max_abs(native, scale * (level + 0.5) - 0.5)
    assert delta <= AGREEMENT_TOL_PX, (rot_k, scale, delta)


def test_sample_segment_reads_placement_pose_at_the_spelled_points():
    """The bridge: what `sample_segment` reads IS the R1 spelling above.

    A linear ramp is reproduced exactly by order-1 interpolation, so the
    means of a ramp-of-y and a ramp-of-x raster are the points
    themselves, to float32 (`SAMPLER_FLOAT32_TOL_PX`).
    """
    jacobian = _jacobian()
    height, width = 330, 470
    segment = pose.PoseSegment(
        pose.Pose(POSE_ORIGIN_IN_CROP_YX,
                  tuple(map(tuple, jacobian.tolist())), (0.5, 0.5),
                  ANGLE_DEG, terms=page_map.NO_TERMS),
        WINDOW_SHAPE_CELLS, 0, 0.0, (PITCH_Y_PX, PITCH_X_PX), 0.0)
    ramps = np.meshgrid(np.arange(height, dtype=np.float32),
                        np.arange(width, dtype=np.float32), indexing="ij")
    expected = (_placement_points_level(_local_cells())
                - np.asarray(CROP_ORIGIN_LEVEL_YX, np.float64))
    read = np.empty_like(expected)
    for axis, ramp in enumerate(ramps):
        pixels = pose.WindowPixels(
            CROP_ORIGIN_LEVEL_YX, WINDOW_SHAPE_CELLS, ramp, ramp,
            np.ones((height, width), np.float32), 0.0, PITCH_Y_PX, 1,
            resolve_format_ref(COLOR_FOSSIL))
        sample = pose.sample_segment(pixels, segment)
        assert sample is not None and bool(sample.mask.all())
        read[:, axis] = np.asarray(sample.means, np.float64).ravel()
    assert _max_abs(read, expected) <= SAMPLER_FLOAT32_TOL_PX
    slipped = expected - jacobian @ np.full(2, 0.5)
    assert _max_abs(read, slipped) > HALF_CELL_FLOOR_PX


# --------------------------------------- T2: the chain prediction round trip

@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", PLACEMENT_SCALES, ids=str)
def test_the_chain_prediction_returns_the_turn_and_origin_that_went_in(
        rot_k, scale):
    affine = _native_affine(rot_k, scale)
    origin = np.asarray(_origin_level_yx(), np.float64)
    got = place.predict_from_page_affine(
        affine, _jacobian(), tuple(origin), WINDOW_SHAPE_CELLS,
        Fraction(scale))
    assert got == (rot_k, PAGE_ORIGIN_CELLS_YX), got
    zero = geometry.rotated_points(np.zeros((1, 2), np.int64),
                                   WINDOW_SHAPE_CELLS, rot_k)[0]
    for shift in WHOLE_CELL_SHIFTS:
        moved = origin + _jacobian() @ np.asarray(shift, np.float64)
        turned = geometry.rotated_points(np.asarray([shift], np.int64),
                                         WINDOW_SHAPE_CELLS, rot_k)[0] - zero
        want = (PAGE_ORIGIN_CELLS_YX[0] + int(turned[0]),
                PAGE_ORIGIN_CELLS_YX[1] + int(turned[1]))
        got = place.predict_from_page_affine(
            affine, _jacobian(), tuple(moved), WINDOW_SHAPE_CELLS,
            Fraction(scale))
        assert got == (rot_k, want), (shift, got, want)


@pytest.mark.parametrize("rot_k", TURNS)
def test_the_chain_prediction_sees_a_quarter_turned_target(rot_k):
    """The negative: a wrong turn.  A half-cell slip is not this tie's to
    catch.  The origin rounds to whole cells on purpose
    (`place.py:403-406`), so a slipped half lands exactly on a rounding
    boundary: at the even origin it is absorbed, and at the odd shifted
    origins of the test above it shows only through the half-to-even
    rounding of exact halves.  Nothing here relies on that."""
    turn, _translation = geometry.rotation_affine(1, WINDOW_SHAPE_CELLS)
    got_turn, _origin = place.predict_from_page_affine(
        _native_affine(rot_k, 2), _jacobian() @ turn.T, _origin_level_yx(),
        WINDOW_SHAPE_CELLS, Fraction(2))
    assert got_turn != rot_k


# ---------------------------------------- T3: np.rot90 is rotated_points

@pytest.mark.parametrize("rot_k", TURNS)
def test_np_rot90_has_the_index_sense_of_rotated_points(rot_k):
    shape = (5, 8)
    values = np.arange(shape[0] * shape[1]).reshape(shape)
    local = geo.grid_cells((0, 0), shape)
    turned = geometry.rotated_points(local, shape, rot_k)
    rotated = np.rot90(values, rot_k)
    assert np.array_equal(rotated[turned[:, 0], turned[:, 1]],
                          values[local[:, 0], local[:, 1]])
    if rot_k in (1, 3):
        clockwise = np.rot90(values, -rot_k)
        assert not np.array_equal(clockwise[turned[:, 0], turned[:, 1]],
                                  values[local[:, 0], local[:, 1]])


# ------------------ T3b: `CellFrame`'s two forms of one fact, for a window
# `page_map.CellFrame` gives whole page cells for whole cells (what
# `window_page_cells`, `region_window`, the coverage and
# `pose.fragment_reference_sites` read) and R and t0 as floats (what the
# conversions with the native affine take).

def _frame_by_matrix(frame: page_map.CellFrame,
                     local_cells: np.ndarray) -> np.ndarray:
    return (np.asarray(local_cells, np.float64) @ frame.turn_matrix().T
            + frame.offset_cells())


@pytest.mark.parametrize("rot_k", TURNS)
def test_a_window_frame_s_whole_cells_are_its_matrix_and_offset(rot_k):
    frame = page_map.CellFrame.window_cells(rot_k, WINDOW_SHAPE_CELLS,
                                            PAGE_ORIGIN_CELLS_YX)
    local = _local_cells()
    whole = frame.page_cells_of(local)
    assert whole.dtype == np.int64
    assert np.array_equal(whole.astype(np.float64),
                          _frame_by_matrix(frame, local))


@pytest.mark.parametrize("rot_k", TURNS)
def test_a_wrong_turn_breaks_the_frame_s_two_forms(rot_k):
    local = _local_cells()
    whole = page_map.CellFrame.window_cells(
        rot_k, WINDOW_SHAPE_CELLS, PAGE_ORIGIN_CELLS_YX).page_cells_of(local)
    for wrong in TURNS:
        if wrong == rot_k:
            continue
        other = page_map.CellFrame.window_cells(
            wrong, WINDOW_SHAPE_CELLS, PAGE_ORIGIN_CELLS_YX)
        assert not np.array_equal(whole.astype(np.float64),
                                  _frame_by_matrix(other, local))


@pytest.mark.parametrize("rot_k", TURNS)
def test_a_corner_frame_returns_the_page_cells_k_refinement_was_given(rot_k):
    page_cells = _page_cells(_local_cells(), rot_k)[5:]
    corner = page_cells.min(axis=0)
    _pose, local = refine.placement_segment(
        geo.affine_alone(_native_affine(rot_k, 1)), Fraction(1),
        page_cells)
    frame = page_map.CellFrame.page_cells(corner)
    assert frame.turn_matrix() is None
    assert np.array_equal(frame.offset_cells(), corner.astype(np.float64))
    assert np.array_equal(frame.page_cells_of(local), page_cells)
    assert not np.array_equal(
        page_map.CellFrame.page_cells(corner + 1).page_cells_of(local),
        page_cells)


# ------------------------------------ T4: R2 -> R3 -> R5 -> R2 round trip
# `test_h3_plugins_color.test_revised_native_affine_inverts_the_region_
# window_affine` ties this on a square window at scales 1 and 3 with a
# term bar of 1e-11 px; this adds the non-square window, scales 2 and 4,
# and the fixture door.  The bar here is in
# native PIXELS at the window's four corner cells (the terms scaled to
# where they act), not on the raw terms.

def _corner_cells(rot_k: int) -> np.ndarray:
    height, width = WINDOW_SHAPE_CELLS
    corners = np.asarray(((0, 0), (0, width - 1), (height - 1, 0),
                          (height - 1, width - 1)), np.int64)
    return _page_cells(corners, rot_k)


def _corner_drift_px(recovered: tuple[float, ...],
                     native: tuple[float, ...], rot_k: int) -> float:
    cells = _corner_cells(rot_k)
    return _max_abs(calibrate.scan_points_yx(recovered, Fraction(1), cells),
                    calibrate.scan_points_yx(native, Fraction(1), cells))


@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", WHOLE_SCALES)
def test_the_colour_refinement_round_trip_returns_the_native_affine(
        rot_k, scale):
    window = _window(rot_k, scale)
    recovered = color_refine.revised_native_affine(
        window.pose, rot_k, window.shape_yx_cells,
        PAGE_ORIGIN_CELLS_YX, Fraction(scale))
    drift = _corner_drift_px(recovered, _native_affine(rot_k, scale), rot_k)
    assert window.shape_yx_cells == WINDOW_SHAPE_CELLS
    assert drift <= AGREEMENT_TOL_PX, (rot_k, scale, drift)


# ----------------------------- T5: the page field's two spellings agree
# `test_h3_page_map.test_a_page_delta_moves_a_point_the_same_way_at_every_
# rotation` ties a UNIFORM delta on a square window with allclose; this
# runs a real per-cell PlaneField through `color_refine.
# local_field_offsets` against `page_map.raster_points`, to 1e-9 px.

def _plane_fields() -> color_region.PlaneFields:
    row = resolve_format_ref(COLOR_FOSSIL)
    tiles_yx = (-(-row.cells_yx[0] // geometry.TILE_CELLS),
                -(-row.cells_yx[1] // geometry.TILE_CELLS))
    rng = np.random.default_rng(FIELD_SEED)

    def field(plane: int) -> data.PlaneField:
        return data.PlaneField(
            page=0, plane=plane,
            delta_dots_xy=rng.uniform(-FIELD_SPREAD_DOTS, FIELD_SPREAD_DOTS,
                                      size=(*tiles_yx, 2)),
            support=np.ones(tiles_yx, np.float64),
            uncertainty_dots=np.zeros(tiles_yx, np.float64),
            n_observations=8, n_captures=1, ordinal=1)

    return (field(0), None, field(2))


def _field_spellings(rot_k: int, scale: int,
                     ) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Per solved plane: (raster_points, the pose on shifted local cells,
    the local shift)."""
    row = resolve_format_ref(COLOR_FOSSIL)
    window = _window(rot_k, scale)
    fields = _plane_fields()
    shifts = color_refine.local_field_offsets(row, fields, window,
                                              window.page_cells_yx)
    assert shifts is not None and shifts[1] is None
    local_pose = window.pose
    out = []
    for plane in (0, 2):
        delta_dots_xy = page_map.plane_delta_dots(fields[plane],
                                                  window.page_cells_yx)
        assert np.ptp(delta_dots_xy, axis=0).min() > 0.1
        assert not np.allclose(delta_dots_xy[:, 0], delta_dots_xy[:, 1])
        by_page = page_map.raster_points(
            window.scan_points_yx, window.page_linear, delta_dots_xy,
            color_region.cell_dots_of(row))
        shift = shifts[plane]
        by_pose = local_pose.points(window.local_cells_yx + shift)
        out.append((by_page, by_pose, shift))
    return out


@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", WHOLE_SCALES)
def test_raster_points_equal_the_pose_on_field_shifted_local_cells(
        rot_k, scale):
    for by_page, by_pose, _shift in _field_spellings(rot_k, scale):
        delta = _max_abs(by_page, by_pose)
        assert delta <= AGREEMENT_TOL_PX, (rot_k, scale, delta)


@pytest.mark.parametrize("rot_k", TURNS)
def test_a_half_cell_slip_or_an_unturned_field_breaks_the_field_tie(rot_k):
    window = _window(rot_k, 2)
    local_pose = window.pose
    cell_dots = color_region.cell_dots_of(resolve_format_ref(COLOR_FOSSIL))
    fields = _plane_fields()
    for by_page, _by_pose, shift in _field_spellings(rot_k, 2):
        slipped = local_pose.points(window.local_cells_yx + shift - 0.5)
        assert _max_abs(by_page, slipped) > HALF_CELL_FLOOR_PX
    delta_dots_xy = page_map.plane_delta_dots(fields[0],
                                              window.page_cells_yx)
    by_page = _field_spellings(rot_k, 2)[0][0]
    unturned = local_pose.points(window.local_cells_yx
                                 + delta_dots_xy[:, ::-1] / cell_dots)
    unturned_delta = _max_abs(by_page, unturned)
    if rot_k == 0:
        assert unturned_delta <= AGREEMENT_TOL_PX
    else:
        assert unturned_delta > 0.5, unturned_delta


# ------------------------------------------------- T6: the inverse of R2

def _inverse_spellings(rot_k: int, scale: int,
                       ) -> tuple[np.ndarray, np.ndarray]:
    """(page cells, apply_affine of the inverse).  `page_map.to_page_cells`
    against the truth is held in `test_h3_page_map`."""
    native = _native_affine(rot_k, scale)
    page = _page_cells(_local_cells(), rot_k)
    centres = calibrate.scan_points_yx(native, Fraction(1), page)
    inverse = geometry.invert_affine(native)
    by_apply = np.stack(geometry.apply_affine(
        inverse, centres[:, 0], centres[:, 1]), axis=1)
    return page.astype(np.float64), by_apply


#: The round trip is read at `Fraction(1)` and holds for any invertible
#: affine, so the build scale cannot fail it: scale 1 only.
@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("scale", (1,))
def test_the_inverted_native_affine_returns_the_page_cell_centres(
        rot_k, scale):
    page, by_apply = _inverse_spellings(rot_k, scale)
    delta = _max_abs(by_apply, page + 0.5)
    assert delta <= AGREEMENT_TOL_CELLS, (rot_k, scale, delta)


@pytest.mark.parametrize("rot_k", TURNS)
def test_the_inverse_sees_a_half_cell_slip_and_a_wrong_turn(rot_k):
    page, by_apply = _inverse_spellings(rot_k, 2)
    native = _native_affine(rot_k, 2)
    # a cell-to-pixel spelling that drops the half cell, then the
    # inverted affine
    slipped = calibrate.scan_points_yx(native, Fraction(1), page - 0.5)
    back = np.stack(geometry.apply_affine(
        geometry.invert_affine(native), slipped[:, 0], slipped[:, 1]),
        axis=1)
    assert _max_abs(back, page + 0.5) == pytest.approx(0.5, abs=1e-9)
    wrong = _page_cells(_local_cells(), (rot_k + 1) % 4) + 0.5
    assert _max_abs(by_apply, wrong) > 1.0
