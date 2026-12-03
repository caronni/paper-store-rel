"""The aperture's centre: where a box-filtered raster's samples lie.

Every reader of a level raster averages a cell through a box of
`aperture.width_px(pitch)` pixels made with `scipy.ndimage.uniform_filter`.
At an odd width filtered sample `i` lies on pixel `i`; at an even width it
lies at `i - 1/2`.  Placement fits its pose through that filter, so before
this fix a pose fitted at an even width sat half a level pixel late, and
its native affine `s/2` native px late, while every read of the same
parity looked the raster up at the same late point and came out right.
Now the half pixel belongs to the read (`lib/aperture.lookup_yx`) and the
pose is the mapping (src/holo/receiver/docs/MAPPING-PLAN.md, section 4,
the aperture's centre).  These tests hold:

- the statement itself, on a ramp, at widths 1 to 8;
- placement on pixels against a render's exact truth, at even and odd
  widths and at two scales, with no parity term, through the native
  affine and through the chain route's prediction; the placement born
  with the pitch of its native affine;
- every receiver reader of a box-filtered raster, at widths 1 to 8,
  returns a ramp at the true sample point, whatever parity the pose was
  fitted at (the analyzer's box reads are held the same way in
  analyzer/tests/test_analyzer_sample.py);
- the crops are cut where they were before this fix, around the lookup
  coordinates, and a test against the raster is made on those too.

PIN LEDGER -- this module has no measured (`assert_measured`) pins: every
assertion is against exact arithmetic or a render's own truth.
"""
from __future__ import annotations

from dataclasses import replace as dataclass_replace
from fractions import Fraction
from types import SimpleNamespace

import numpy as np
import pytest
from scipy import ndimage

from holo.receiver import data
from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import aperture, geometry, page_map
from holo.receiver.lib.decimate import AreaPixelTransform, area_decimate
from holo.receiver.plugins import (calibrate, color_refine, color_region,
                                   fields_collect, intake, place, place_pass,
                                   plane_k, pose, refine, swim, words)
from holo.receiver.plugins import color_region_anchor as anchor
from holo.receiver.plugins.color_region_head import LaneHead
from holo.receiver.tests import _h3_fixture_geometry

WIDTHS_PX = (1, 2, 3, 4, 5, 6, 7, 8)


# ------------------------------------------------------------ the statement

def _old_width(pitch_px: float, cells: float) -> int:
    """The arithmetic every reader spelled before `lib/aperture`."""
    return max(1, int(round(cells * pitch_px)))


def test_the_width_is_the_arithmetic_every_reader_spelled():
    edges = [(k + 0.5) / aperture.APERTURE_CELLS for k in range(12)]
    pitches = sorted({*np.linspace(0.5, 12.0, 461).tolist(), *edges,
                      *(np.nextafter(e, 0.0) for e in edges),
                      *(np.nextafter(e, 20.0) for e in edges)})
    for pitch in pitches:
        assert aperture.width_px(pitch) == _old_width(pitch, 0.7), pitch
        for cells in (0.5, 0.7, 1.0, 1.4):
            assert aperture.width_px(pitch, cells) == _old_width(
                pitch, cells), (pitch, cells)
    assert aperture.APERTURE_CELLS == 0.7
    for module in (calibrate, anchor, pose):
        assert module.APERTURE_CELLS is aperture.APERTURE_CELLS, module


def test_lookup_is_the_points_at_an_odd_width_and_half_a_pixel_on_at_even():
    rng = np.random.default_rng(20261114)
    points = rng.uniform(-3.0, 300.0, (257, 2))
    for width in WIDTHS_PX:
        got = aperture.lookup_yx(points, width)
        assert got.dtype == np.float64 and got.shape == points.shape
        if width % 2:
            assert got.tobytes() == points.tobytes()
        else:
            assert np.array_equal(got, points + 0.5)
    assert np.array_equal(aperture.lookup_yx(np.zeros(2), 4), (0.5, 0.5))
    assert np.array_equal(aperture.lookup_yx(np.zeros(2), 3), (0.0, 0.0))


RAMP_A, RAMP_B, RAMP_C = 0.37, 0.23, 11.0
RAMP_SHAPE = (160, 190)
#: float32 ramp values reach about 115; their rounding is near 1e-5.
RAMP_TOL = 1e-3


def _ramp_plane(shape: tuple[int, int] = RAMP_SHAPE) -> np.ndarray:
    yy, xx = np.indices(shape, dtype=np.float64)
    return (RAMP_A * yy + RAMP_B * xx + RAMP_C).astype(np.float32)


def _ramp(points: np.ndarray) -> np.ndarray:
    points = np.asarray(points, np.float64)
    return RAMP_A * points[:, 0] + RAMP_B * points[:, 1] + RAMP_C


@pytest.mark.parametrize("width", WIDTHS_PX)
def test_a_box_filtered_ramp_read_at_the_lookup_is_the_ramp_at_the_point(
        width):
    """Where the samples lie, measured on the filter itself.  Negative
    control in the same test: read at the point itself, an even width is
    off by the ramp's step over half a pixel on both axes, (a + b)/2."""
    rng = np.random.default_rng(width)
    points = rng.uniform(12.0, 140.0, (400, 2))
    filtered = ndimage.uniform_filter(_ramp_plane(), size=width,
                                      mode="nearest")
    at_lookup = ndimage.map_coordinates(
        filtered, aperture.lookup_yx(points, width).T, order=1)
    assert np.abs(at_lookup - _ramp(points)).max() < RAMP_TOL
    at_point = ndimage.map_coordinates(filtered, points.T, order=1)
    lag = 0.5 * (RAMP_A + RAMP_B) if width % 2 == 0 else 0.0
    assert np.abs(at_point - (_ramp(points) - lag)).max() < RAMP_TOL


# ----------------------------------------------------- (a) truth, on pixels

K_ROW = "c3-k-r0550@2x2"
K_INK, K_PAPER = 35, 245
K_NOISE_SD = 3.0
K_MARGIN_PX = 61
K_SEED = 20261114
#: The render: cells turned by a small angle, so that their centres cross
#: every phase of the pixel lattice over the page.  With cells on whole
#: pixels the bilinear read makes the phase fit's contrast flat between
#: two filtered samples (measured: exactly flat over a whole pixel at
#: width 3 on 4 px cells), and the fit's answer is then anywhere on it.
K_ANGLE_DEG = 0.4
K_SUBSAMPLES = 4
#: The print's blur, in cells (1 px at 6 px a cell).
K_BLUR_CELLS = 0.17
#: (dpi, level index): 6 ppc at scale 1 (width 4) and 3 ppc at scale 2
#: (width 2), even; 4 ppc at scale 1 (width 3) and 2 ppc at scale 2
#: (width 1), odd; and 2.7 ppc at scale 1 (width 2), the stage-4 K
#: captures' native level.  Not held: 2 ppc at scale 3, where on this
#: render two turns of four place nothing and one lies 2.1 native px
#: off; it is width 1, where the lookup is the point itself.
TRUTH_CASES = ((1200, 2, 4), (1200, 1, 2), (800, 1, 3), (800, 0, 1),
               (540, 1, 2))
TURNS = _h3_fixture_geometry.TURNS
#: Of the window's centre against the truth, in level px.  The mean over
#: the four turns within 0.1 (0.1 native px at the native level); the
#: parity term this fix removes is +1/2 level px on both raster axes at
#: every turn, so it fails that by five times.  Each placement within
#: 0.2: placement's own refinement moves the phase in steps of 1/16 cell
#: (0.25 px at 4 ppc), and the largest single miss measured is 0.14 level
#: px, at 4 ppc.  That bound is this module's, for 2 to 6 ppc: a review's
#: renders (2026-11-14) missed by up to 0.39 level px at 8 ppc and 0.49
#: at 12 ppc in a single placement, equal on the trees before and after
#: this fix once its half pixel is taken off, with four-turn means within
#: 0.08.
TRUTH_MEAN_TOL_LEVEL_PX = 0.1
TRUTH_EACH_TOL_LEVEL_PX = 0.2


def _k_render(dpi: int) -> tuple[np.ndarray, tuple[float, ...],
                                 words.ReferenceField]:
    """The page at native, area-sampled from the exact cell map: each
    native pixel is the mean of K_SUBSAMPLES^2 points over its square,
    each point inked where the cell under it is.  The map sends page
    cells by edge to native pixels by centre, so it is the truth."""
    row = resolve_format_ref(K_ROW)
    field = words.ReferenceField(row)
    page = field.page(0)
    rng = np.random.default_rng(K_SEED)
    bits = np.where(page.sites, page.values.astype(bool),
                    rng.random(row.cells_yx) < 0.5)
    ppc = float(Fraction(dpi) * row.pitch_in)
    angle = np.radians(K_ANGLE_DEG)
    jacobian = ppc * np.asarray(((np.cos(angle), -np.sin(angle)),
                                 (np.sin(angle), np.cos(angle))))
    edge = np.full(2, K_MARGIN_PX - 0.5)
    size = int(np.ceil(ppc * row.cells_yx[0] + 2 * K_MARGIN_PX))
    sub = (np.arange(K_SUBSAMPLES) + 0.5) / K_SUBSAMPLES - 0.5
    yy = np.arange(size)[:, None, None, None] + sub[None, None, :, None]
    xx = np.arange(size)[None, :, None, None] + sub[None, None, None, :]
    inverse = np.linalg.inv(jacobian)
    uy = inverse[0, 0] * (yy - edge[0]) + inverse[0, 1] * (xx - edge[1])
    ux = inverse[1, 0] * (yy - edge[0]) + inverse[1, 1] * (xx - edge[1])
    iy = np.floor(uy).astype(np.int64)
    ix = np.floor(ux).astype(np.int64)
    inside = ((iy >= 0) & (ix >= 0) & (iy < row.cells_yx[0])
              & (ix < row.cells_yx[1]))
    ink = np.zeros(inside.shape, bool)
    ink[inside] = bits[iy[inside], ix[inside]]
    image = np.where(ink, float(K_INK), float(K_PAPER)).mean(axis=(2, 3))
    image = ndimage.gaussian_filter(image, K_BLUR_CELLS * ppc)
    image += rng.normal(0.0, K_NOISE_SD, image.shape)
    native = np.clip(np.rint(image), 0, 255).astype(np.uint8)
    truth = (jacobian[0, 0], jacobian[0, 1], edge[0],
             jacobian[1, 0], jacobian[1, 1], edge[1])
    return native, tuple(float(term) for term in truth), field


def _turned(image: np.ndarray, affine: tuple[float, ...],
            rot_k: int) -> tuple[np.ndarray, tuple[float, ...]]:
    """The capture turned by np.rot90, and the page's map with it."""
    matrix = geometry.affine_matrix(affine)
    for _ in range(rot_k):
        width = image.shape[1]
        image = np.rot90(image)
        matrix = np.asarray(((0.0, -1.0), (1.0, 0.0))) @ matrix
        matrix[0, 2] += width - 1
    return np.ascontiguousarray(image), geometry.affine_terms(matrix)


@pytest.fixture(scope="module")
def k_renders() -> dict[int, tuple]:
    return {dpi: _k_render(dpi) for dpi in {case[0] for case in TRUTH_CASES}}


def _place_level(native: np.ndarray, field: words.ReferenceField, dpi: int,
                 index: int, seeds: tuple[place.Seed, ...] = (),
                 ) -> tuple[data.Level, place_pass.WindowPassResult]:
    levels = intake.build_levels(dpi, field.row.pitch_in, native.shape)
    level = levels[index]
    plane = area_decimate(native, AreaPixelTransform(level.scale))
    origin = (K_MARGIN_PX - 9, K_MARGIN_PX - 8)
    extent = (native.shape[0] - 2 * origin[0], native.shape[1] - 2 * origin[1])
    cells = np.ones((-(-extent[0] // 16), -(-extent[1] // 16)), bool)
    cells.setflags(write=False)
    region = data.Region(
        capture_id="cap", region_index=0, origin_yx=origin, step_px=16,
        cells=cells, extent_px=extent, area_mm2=100.0,
        median_tensor_score=1.0)
    frame = place.region_frame(region, level, field.row.pitch_in, dpi,
                               float(K_PAPER))
    assert frame is not None
    windows = place.window_plan(frame, level.index)
    assert len(windows) == 1
    return level, place_pass.run_window_pass(place_pass.WindowPass(
        window=windows[0], frame=frame, planes=(plane,), row=field.row,
        reference=field, page_domain=(0,), stage=place.STAGE_WORD_CENTRE,
        wide=False, cold_flavour=None, cold_pages=(), seeds=seeds,
        tried_count=0, lattice_seed=None, patch_ordinal=0))


@pytest.mark.parametrize("dpi,index,width", TRUTH_CASES,
                         ids=[f"{d}dpi-level{i}-w{w}"
                              for d, i, w in TRUTH_CASES])
def test_placement_on_pixels_puts_the_window_where_the_render_put_it(
        k_renders, dpi, index, width):
    """The production window pass on a rendered, blurred K page, at the
    four turns: the window's centre through the native affine it is born
    with, against the render's exact map, with no parity term.  On the
    tree before the fix this fails at the even widths by +1/2 level px on
    both raster axes (+0.5 native px at scale 1, +1.0 at scale 2).
    The placement and its one PoseCommitted carry `native_pitch_px` of
    the native affine, to the bit, and its window-local cells are minted
    at int16 (`place_pass.local_cells_of`; folded from test_h3_one_pitch
    on 2026-11-24, at every case instead of one)."""
    native0, truth0, field = k_renders[dpi]
    misses: list[np.ndarray] = []
    for rot_k in TURNS:
        native, truth = _turned(native0, truth0, rot_k)
        level, result = _place_level(native, field, dpi, index)
        assert aperture.width_px(float(level.ppc)) == width
        assert result.outcome == "accepted", (rot_k, result.outcome)
        placement = result.placement
        pitch = page_map.native_pitch_px(placement.native_affine)
        assert placement.pitch_px == pitch
        assert placement.local_cells_yx.dtype == np.int16
        committed = [event for event in result.events
                     if isinstance(event, data.PoseCommitted)]
        assert len(committed) == 1
        assert committed[0].pitch_px == pitch
        assert committed[0].native_affine == placement.native_affine
        got = geometry.affine_matrix(result.placement.native_affine)
        want = geometry.affine_matrix(truth)
        centre = np.asarray((64.0, 64.0, 1.0))
        miss = (got @ centre - want @ centre) / float(level.scale)
        assert np.abs(miss).max() <= TRUTH_EACH_TOL_LEVEL_PX, (rot_k, miss)
        misses.append(miss)
    mean = np.mean(misses, axis=0)
    assert np.abs(mean).max() <= TRUTH_MEAN_TOL_LEVEL_PX, mean


#: The chain route's cases: the even and odd widths of TRUTH_CASES whose
#: pose before placement's refinement is already near the cell (2 ppc at
#: width 1 is not: its first pose misses by up to 0.5 level px here, and
#: its lookup is the point itself).
CHAIN_CASES = ((1200, 2, 4), (1200, 1, 2), (800, 1, 3), (540, 1, 2))
#: Of the prediction's page origin against a whole cell, per placement,
#: in level px along each raster axis.  Measured after the fix: at most
#: 0.163; with the half pixel left in the chain's sum every even case
#: has an axis at 0.45 or more.
CHAIN_EACH_TOL_LEVEL_PX = 0.25


def _unrounded_prediction(page_affine: tuple[float, ...],
                          target_jacobian: np.ndarray,
                          target_origin_level_yx: tuple[float, float],
                          target_shape_yx: tuple[int, int],
                          scale: Fraction) -> tuple[np.ndarray, np.ndarray]:
    """`place.predict_from_page_affine` before its round: the page cell
    the window's local cell zero lands on, and the page's level
    Jacobian that turns a miss in cells into level px."""
    matrix = geometry.affine_matrix(
        geometry.compose_from_native(page_affine, scale))
    jacobian = matrix[:, :2]
    rotations = [geometry.rotation_affine(rot_k, target_shape_yx)
                 for rot_k in range(4)]
    rot_k = min(range(4), key=lambda k: float(np.linalg.norm(
        target_jacobian @ rotations[k][0].T - jacobian)))
    offset = matrix[:, 2] + jacobian @ np.full(2, 0.5)
    origin = np.linalg.solve(
        jacobian, np.asarray(target_origin_level_yx, np.float64) - offset)
    return origin - rotations[rot_k][1], jacobian


@pytest.mark.parametrize("dpi,index,width", CHAIN_CASES,
                         ids=[f"{d}dpi-level{i}-w{w}"
                              for d, i, w in CHAIN_CASES])
def test_the_chain_prediction_puts_the_window_where_the_render_put_it(
        k_renders, monkeypatch, dpi, index, width):
    """The chain route's sum of the crop's origin and the fitted pose is
    the level pose too.  Seeded with the page's exact native affine, the
    prediction's page origin before its round is a whole cell, to the
    first pose's own error.  On the tree before the fix, and with the
    half pixel left in that sum alone, an even width misses by +1/2
    level px on both raster axes; the outcome need not show it, since
    the round and the local search absorb it."""
    native0, truth0, field = k_renders[dpi]
    calls: list[tuple] = []
    predict = place_pass.predict_from_page_affine

    def spy(*args):
        calls.append(args)
        return predict(*args)

    monkeypatch.setattr(place_pass, "predict_from_page_affine", spy)
    for rot_k in TURNS:
        native, truth = _turned(native0, truth0, rot_k)
        calls.clear()
        level, result = _place_level(
            native, field, dpi, index,
            seeds=(place.Seed("truth", 0, 0.0, truth),))
        assert aperture.width_px(float(level.ppc)) == width
        assert result.outcome == "accepted", (rot_k, result.outcome)
        assert result.route == place.ROUTE_CHAIN, (rot_k, result.route)
        assert len(calls) == 1
        origin, jacobian = _unrounded_prediction(*calls[0])
        miss = jacobian @ (origin - np.rint(origin))
        assert np.abs(miss).max() <= CHAIN_EACH_TOL_LEVEL_PX, (rot_k, miss)


# ------------------------------------ (c) every reader, at every width

COLOR_ROW = "c3-cmy8-r0550x0550x0547@10x10"
#: A window of the page, far from the raster's edges.
READ_EXTENT = (40, 52, 64, 80)
READ_MARGIN_PX = 3
CELL_DOTS = 3


def _pitch_for(width: int) -> float:
    pitch = width / aperture.APERTURE_CELLS
    assert aperture.width_px(pitch) == width
    return pitch


def _read_window(pitch_px: float, shift_px: float = 0.0):
    row = resolve_format_ref(COLOR_ROW)
    cy0, cx0, cy1, cx1 = READ_EXTENT
    shape = (cy1 - cy0, cx1 - cx0)
    gy, gx = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]),
                         indexing="ij")
    local = np.stack((gy.ravel(), gx.ravel()), axis=1).astype(np.int64)
    native = list(_h3_fixture_geometry.page_native_affine(pitch_px,
                                                          READ_MARGIN_PX))
    # a small turn, so the sample points miss the pixel lattice
    native[1], native[3] = 0.013 * pitch_px, -0.011 * pitch_px
    native[2] += shift_px
    native[5] += shift_px
    placement = _h3_fixture_geometry.window_placement(
        ("cap", 0, 0, READ_EXTENT), tuple(native), local)
    window = _h3_fixture_geometry.window_pose(row, placement)
    return row, placement, window


def _ramp_planes(pitch_px: float) -> tuple[np.ndarray, ...]:
    side = int(READ_EXTENT[3] * pitch_px + 4 * READ_MARGIN_PX + 40)
    plane = _ramp_plane((side, side))
    return (plane, plane.copy(), plane.copy())


def _reads(width: int) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Every receiver reader of a box-filtered raster at one width, each
    beside the true sample points it should have read the ramp at."""
    pitch = _pitch_for(width)
    _row, _placement, window = _read_window(pitch)
    planes = _ramp_planes(pitch)
    shape = planes[0].shape
    points = np.asarray(window.scan_points_yx, np.float64)
    cells = np.asarray(window.local_cells_yx, np.float64)
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    out["k_read"] = (calibrate.sampled_window_means(
        (planes[0],), points, shape, pitch), points)
    crop = calibrate.window_crop((planes[0],), points, shape, pitch)
    out["k_crop"] = (calibrate.sample_points(crop, points), points)
    out["k_refine"] = (refine.sample_at(
        crop.filtered, (crop.y0, crop.x0), crop.fill, window.pose, cells,
        aperture_px=crop.aperture_px), points)
    channels = plane_k.sample_channels(
        plane_k.channel_crops(planes, (points,), pitch), points)
    out["plane_k"] = (channels[:, 1], points)
    rows = SimpleNamespace(scan_points_yx=points,
                           page_cells_yx=window.page_cells_yx)
    colour = anchor.features_at(planes, rows, window.page_linear,
                                (None, None, None), CELL_DOTS, pitch, 1.0)
    out["colour_arm"] = (colour[:, 0], points)
    head = LaneHead(fit=None, pitch_px=pitch, divisor=1.0, corrected=False,
                    field_revision=0)
    base = color_region.head_features(head, planes, rows, window, CELL_DOTS,
                                      None)
    out["base_arm"] = (base[:, 2], points)
    filtered = fields_collect.window_crop(window, planes, pitch, 1.0)
    y0, x0, rgb, crop_width = filtered
    out["colour_refine"] = (color_refine.sample_planes(
        rgb, y0, x0, window.pose, cells, None,
        aperture_px=crop_width)[:, 1], points)
    zero = np.zeros((1, points.shape[0], 2), np.float64)
    out["swim"] = (swim._sample_candidates(
        filtered, points, window.page_linear, CELL_DOTS, 2, zero)[0], points)
    out["collector"] = (fields_collect.sampler(
        filtered, points, window.page_linear, 0, CELL_DOTS)(
            np.zeros((1, 2)))[0], points)
    return out


@pytest.mark.parametrize("width", WIDTHS_PX)
def test_every_reader_returns_the_ramp_at_the_true_sample_point(width):
    """Cross parity: the pose is the mapping, whatever width it was fitted
    at (the placement tests above), and a read of any width returns the
    cell: K's read and crop, K's refinement, plane-as-K, the corrected
    arm, the base arm, the colour refinement, the swim and the
    collector.  On the tree before the fix every reader of an even width is off
    here by -(a + b)/2, which a pose fitted at an even width used to hide
    for the reads of its own parity and to double for the others."""
    for name, (values, points) in _reads(width).items():
        error = np.asarray(values, np.float64) - _ramp(points)
        assert np.abs(error).max() < RAMP_TOL, (name, width,
                                                float(error.mean()))


# ------------------------------- crops and tests against the raster

#: The half pixel of an even width, spelled here and not taken from
#: `lib/aperture`, so that these tests can see a wrong lookup.
def _lag(width: int) -> float:
    return 0.5 if width % 2 == 0 else 0.0


#: Sample points whose bounding box moves by a whole pixel on all four
#: sides under +1/2: floor(20.7) and floor(21.2), ceil(80.6) and
#: ceil(81.1).
CROP_POINTS = np.asarray(((20.7, 20.7), (80.6, 80.6), (40.3, 61.9)))


@pytest.mark.parametrize("width", WIDTHS_PX)
def test_a_k_crop_is_cut_around_the_lookup_coordinates(width):
    """K's crop (`calibrate.window_crop`) is the crop of today's
    arithmetic on the lookup coordinates.  The halo hides a crop cut
    around the sample points from every value, so only its bounds can
    show it."""
    pitch = _pitch_for(width)
    plane = _ramp_plane((160, 160))
    crop = calibrate.window_crop((plane,), CROP_POINTS, plane.shape, pitch)
    halo = calibrate.sampling_pair(pitch)[0]
    lookup = CROP_POINTS + _lag(width)
    y0 = int(np.floor(lookup[:, 0].min())) - halo
    x0 = int(np.floor(lookup[:, 1].min())) - halo
    y1 = int(np.ceil(lookup[:, 0].max())) + halo
    x1 = int(np.ceil(lookup[:, 1].max())) + halo
    assert y0 > 0 and x0 > 0 and y1 < 160 and x1 < 160
    assert (crop.y0, crop.x0, crop.filtered.shape) == (
        y0, x0, (y1 - y0, x1 - x0))
    assert crop.aperture_px == width


@pytest.mark.parametrize("width", WIDTHS_PX)
def test_a_collector_crop_is_cut_around_the_lookup_coordinates(width):
    """The collector's and the swim's crop (`fields_collect.window_crop`),
    and the owner's (`owner_crop`): the window's corners, as lookup
    coordinates, with the window halo.  Over four sub-pixel positions of
    the window an even width moves at least one bound."""
    pitch = _pitch_for(width)
    seen = False
    for shift in (0.0, 0.25, 0.5, 0.75):
        _row, _placement, window = _read_window(pitch, shift)
        planes = _ramp_planes(pitch)
        corners = anchor.window_points(window.shape_yx_cells, window.pose)
        halo = anchor.window_halo(pitch)
        y0, x0, raw = anchor.native_crop(planes, corners + _lag(width), halo)
        early = anchor.native_crop(planes, corners, halo)
        seen = seen or (early[0], early[1], early[2].shape) != (
            y0, x0, raw.shape)
        crop = fields_collect.window_crop(window, planes, pitch, 1.0)
        assert crop is not None
        assert (crop[0], crop[1], crop[2].shape[:2], crop[3]) == (
            y0, x0, raw.shape[:2], width)
        owner = fields_collect.owner_crop(
            dataclass_replace(window, pitch_px=pitch), planes)
        assert owner is not None
        assert (owner[0], owner[1], owner[2].shape[:2], owner[3]) == (
            y0, x0, raw.shape[:2], width)
    assert seen is (width % 2 == 0)


EDGE_SHAPE = (60, 60)


@pytest.mark.parametrize("pitch", (2.9, 5.7, 4.4))
def test_a_point_is_on_the_raster_where_its_lookup_coordinate_is(pitch):
    """The test against the raster is made on the lookup coordinates,
    the coordinates of the filtered raster the read looks up: at an even
    width the sample points' domain is `[-1/2, n - 3/2]`, at an odd one
    `[0, n - 1]`.  K's gate, plane-as-K's ordering margin and the
    corrected arm's refusal agree on it; a gate on the sample points
    would admit a point whose read lies past the last filtered sample
    (0.0 in K's read, the crop's fill or its last node elsewhere)."""
    width = aperture.width_px(pitch)
    lag = _lag(width)
    far = EDGE_SHAPE[0] - 1 - lag
    planes = tuple(np.full(EDGE_SHAPE, 245, np.uint8) for _ in range(3))
    for at in (far, far + 0.2, -lag, -lag - 0.2):
        inside = -lag <= at <= far
        for points in (np.asarray(((at, 30.2), (30.0, 30.0))),
                       np.asarray(((30.0, 30.0), (30.2, at)))):
            assert calibrate.points_inside_raster(
                points, EDGE_SHAPE, pitch) is inside, (at, points)
            margin = plane_k.raster_margin_px(points, EDGE_SHAPE, pitch)
            assert (margin >= 0.0) is inside, (at, margin)
            rows = SimpleNamespace(scan_points_yx=points,
                                   page_cells_yx=np.zeros((2, 2), np.int64))
            got = anchor.features_at(planes, rows, np.eye(2),
                                     (None, None, None), CELL_DOTS, pitch,
                                     255.0)
            assert (got is not None) is inside, (at, got)
            if inside:
                means = calibrate.sampled_window_means(
                    (planes[0],), points, EDGE_SHAPE, pitch)
                assert np.allclose(means, 245.0)
                assert np.allclose(got, 245.0 / 255.0)
