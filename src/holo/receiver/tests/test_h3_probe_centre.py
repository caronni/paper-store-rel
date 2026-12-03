"""The three probes read a region cell where its native pixels are.

A region frame counts native pixels by edge: region cell c covers the
native pixels from `origin + pitch * c` up to `origin + pitch * (c + 1)`,
as the survey, the support sample and the window crop count it.  A
native affine maps page cells by edge to native pixels by centre (pixel
n's centre is at n).  So the centre of region cell c, as a native pixel
an affine reads, is `origin + pitch * (c + 1/2) - 1/2`
(`page_map.region_to_native`).  The regional seed, the done gate and the
contradiction alarm passed the point counted by edge until 2026-11-14,
half a native pixel late on both native axes at every turn
(src/holo/receiver/docs/MAPPING-PLAN.md, section 4, the half native pixel
of the three probes).  These tests hold:

- the rule against the native pixels a region cell covers, and through
  an affine whose region cells are page cells, at four turns;
- the done gate's verdict on a region cell whose page position lies a
  quarter of a native pixel from a tile edge or the page grid's edge, on
  both sides, at four turns;
- the alarm's delta and tiles for two placements with different
  2 x 2s, beside a tile edge on both page axes, at four turns;
- the regional seed for agreeing and for disagreeing anchors;
- the alarm's probe on a frame whose origin is not (0, 0), against the
  covered native pixels.  Placement on a rendered K page against the
  render's truth is `test_h3_aperture_centre`'s (2026-11-24: the probe's
  re-placement of that render left, its probe half held here).

Each holds its negative control: the point counted by edge, which the
tree before this fix passed, misses.

PIN LEDGER -- this module has no measured (`assert_measured`) pins:
every assertion is against exact arithmetic.
"""
from __future__ import annotations

import dataclasses
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver.lib import geometry, page_map
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.plugins import contradiction, place, tiles
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests._h3_fixture_geometry import TURNS

# The alarm's bench is `_h3_page_map_refs`' (the window lattice HOME, EAST
# and their OVERLAP, in region cells, at PITCH_PX native px a cell; copied
# there from `test_h3_contradiction` on 2026-11-24), read from there since
# 2026-11-27.
PITCH_PX = refs.ALARM_PITCH_PX
HOME = refs.ALARM_HOME_CELLS
EAST = refs.ALARM_EAST_CELLS
OVERLAP = refs.ALARM_OVERLAP_CELLS

ORIGIN_NATIVE_YX = (37, 52)
PITCHES_PX = (2.0, 2.7, 3.0, 8.0)
#: Floats give the rule's arithmetic to about 1e-13 here.
EXACT_TOL = 1e-12


def _covered_mean(origin: int, pitch_px: float, first: int,
                  count: int) -> float:
    """The mean of the native pixel indices that region cells `first` to
    `first + count - 1` cover, for a span of whole pixels."""
    start = origin + pitch_px * first
    stop = origin + pitch_px * (first + count)
    assert abs(start - round(start)) < 1e-9
    assert abs(stop - round(stop)) < 1e-9
    return float(np.arange(round(start), round(stop)).mean())


# ------------------------------------------------------------- the rule

@pytest.mark.parametrize("pitch_px", PITCHES_PX)
def test_a_region_cell_centre_is_the_mean_of_the_pixels_it_covers(pitch_px):
    """At a whole pitch one region cell covers whole native pixels; at
    2.7 ten region cells cover 27.  The centre the rule gives is the mean
    of their indices; the point counted by edge is half a pixel later."""
    block = 1 if pitch_px == round(pitch_px) else 10
    for first in range(0, 400, block):
        centre = first + 0.5 * block
        want = (_covered_mean(ORIGIN_NATIVE_YX[0], pitch_px, first, block),
                _covered_mean(ORIGIN_NATIVE_YX[1], pitch_px, first, block))
        got = page_map.region_to_native(ORIGIN_NATIVE_YX, pitch_px,
                                        centre, centre)
        assert type(got[0]) is float and type(got[1]) is float
        assert abs(got[0] - want[0]) <= EXACT_TOL, (first, got, want)
        assert abs(got[1] - want[1]) <= EXACT_TOL, (first, got, want)
        by_edge = (ORIGIN_NATIVE_YX[0] + pitch_px * centre,
                   ORIGIN_NATIVE_YX[1] + pitch_px * centre)
        assert abs(by_edge[0] - want[0] - 0.5) <= EXACT_TOL
        assert abs(by_edge[1] - want[1] - 0.5) <= EXACT_TOL


def test_a_region_cell_centre_at_a_pitch_of_2_7_is_its_area_centre():
    """One region cell at 2.7 covers parts of pixels.  Subsample every
    native pixel n over its own span, `n` to `n + 1` by edge, centre at
    n, and keep the subsamples the cell covers: their mean is the rule's
    point to the subsampling's resolution."""
    pitch_px, origin = 2.7, ORIGIN_NATIVE_YX[0]
    subsamples = 1000
    fraction = (np.arange(subsamples) + 0.5) / subsamples
    for cell in range(0, 60):
        pixels = np.arange(int(origin + pitch_px * cell) - 1,
                           int(origin + pitch_px * (cell + 1)) + 2)
        by_edge = (pixels[:, None] + fraction[None, :]).ravel()
        by_centre = (pixels[:, None] + fraction[None, :] - 0.5).ravel()
        kept = ((by_edge >= origin + pitch_px * cell)
                & (by_edge < origin + pitch_px * (cell + 1)))
        got = page_map.region_to_native((origin, 0), pitch_px,
                                        cell + 0.5, 0.0)[0]
        assert abs(got - by_centre[kept].mean()) <= 1.0 / subsamples, cell


def test_region_to_native_keeps_the_shape_of_its_arrays():
    region_y = np.arange(12, dtype=np.float64).reshape(3, 4) + 0.5
    region_x = region_y[::-1] + 7.0
    got_y, got_x = page_map.region_to_native(ORIGIN_NATIVE_YX, 2.7,
                                             region_y, region_x)
    assert got_y.shape == got_x.shape == (3, 4)
    assert np.array_equal(got_y, ORIGIN_NATIVE_YX[0] + 2.7 * region_y - 0.5)
    assert np.array_equal(got_x, ORIGIN_NATIVE_YX[1] + 2.7 * region_x - 0.5)


#: Overlaps in blocks of region cells (whole native pixels at every pitch):
#: unequal sides and unequal corners, so a swapped axis cannot pass.
PROBE_OVERLAPS_BLOCKS = ((0, 0, 1, 3), (4, 7, 2, 5), (13, 2, 3, 1))


@pytest.mark.parametrize("pitch_px", PITCHES_PX)
def test_the_alarm_s_probe_reads_a_frame_at_its_own_origin(pitch_px):
    """`contradiction.probe_native_yx` on a frame whose origin is not (0, 0)
    and differs on the two axes: the overlap's centre is the mean of the
    native pixels it covers.  Oracle check: the point counted by edge is
    half a pixel on, on both axes."""
    frame = SimpleNamespace(origin_native_yx=ORIGIN_NATIVE_YX,
                            pitch_native_px=pitch_px)
    block = 1 if pitch_px == round(pitch_px) else 10
    for by, bx, ny, nx in PROBE_OVERLAPS_BLOCKS:
        y0, x0 = by * block, bx * block
        overlap = (y0, x0, y0 + ny * block, x0 + nx * block)
        got = contradiction.probe_native_yx(frame, overlap)
        want = (_covered_mean(ORIGIN_NATIVE_YX[0], pitch_px, y0, ny * block),
                _covered_mean(ORIGIN_NATIVE_YX[1], pitch_px, x0, nx * block))
        assert type(got[0]) is float and type(got[1]) is float
        assert abs(got[0] - want[0]) <= EXACT_TOL, (overlap, got, want)
        assert abs(got[1] - want[1]) <= EXACT_TOL, (overlap, got, want)
        by_edge = (
            ORIGIN_NATIVE_YX[0] + pitch_px * 0.5 * (overlap[0] + overlap[2]),
            ORIGIN_NATIVE_YX[1] + pitch_px * 0.5 * (overlap[1] + overlap[3]))
        assert abs(by_edge[0] - want[0] - 0.5) <= EXACT_TOL
        assert abs(by_edge[1] - want[1] - 0.5) <= EXACT_TOL


def _region_affine(pitch_px: float, origin_yx: tuple[int, int],
                   turn: np.ndarray, page_at_region_zero: np.ndarray,
                   ) -> tuple[float, ...]:
    """The native affine of a page whose cells are region cells, turned:
    the region point r (by edge) is the page point `turn @ r +
    page_at_region_zero`, and region cell c's native pixels are the ones
    the frame counts.  Built from the covered pixels' mean: page point
    `turn @ (c + 1/2) + page_at_region_zero` goes to `origin + pitch * c
    + (pitch - 1)/2` per axis at a whole pitch."""
    inverse = np.linalg.inv(turn)
    linear = pitch_px * inverse
    offset = (np.asarray(origin_yx, np.float64) + 0.5 * pitch_px - 0.5
              - linear @ (turn @ np.full(2, 0.5) + page_at_region_zero))
    return (float(linear[0, 0]), float(linear[0, 1]), float(offset[0]),
            float(linear[1, 0]), float(linear[1, 1]), float(offset[1]))


REGION_SHAPE = (24, 31)


@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("pitch_px", PITCHES_PX)
def test_a_region_cell_centre_comes_back_as_its_page_cell_centre(
        pitch_px, rot_k):
    """Region cells are page cells, turned by `rot_k` within the region:
    region cell c is page cell `rotated_points(c)`.  Its centre, through
    the rule and pixel to page cell, is that page cell's centre.  The
    point counted by edge comes back `inverse(L) @ (1/2, 1/2)` off,
    1/(2 pitch) on each page axis, with the turn's signs."""
    turn, shift = geometry.rotation_affine(rot_k, REGION_SHAPE)
    # region cell c's centre goes to page cell `turn @ c + shift + (3, 5)`
    # plus 1/2, so the region point r goes to `turn @ r` plus this
    page_at_zero = shift + np.asarray((3.0, 5.0)) + 0.5 - turn @ np.full(
        2, 0.5)
    affine = _region_affine(pitch_px, ORIGIN_NATIVE_YX, turn, page_at_zero)
    cells = np.stack(np.meshgrid(np.arange(REGION_SHAPE[0]),
                                 np.arange(REGION_SHAPE[1]), indexing="ij"),
                     -1).reshape(-1, 2)
    want = (geometry.rotated_points(cells, REGION_SHAPE, rot_k)
            + np.asarray((3, 5)) + 0.5)
    native = page_map.region_to_native(ORIGIN_NATIVE_YX, pitch_px,
                                       cells[:, 0] + 0.5, cells[:, 1] + 0.5)
    got = np.stack(page_map.to_page_cells(affine, *native), -1)
    assert np.abs(got - want).max() <= EXACT_TOL
    by_edge = np.stack(page_map.to_page_cells(
        affine, ORIGIN_NATIVE_YX[0] + pitch_px * (cells[:, 0] + 0.5),
        ORIGIN_NATIVE_YX[1] + pitch_px * (cells[:, 1] + 0.5)), -1)
    miss = by_edge - want
    assert np.abs(miss - turn @ np.full(2, 0.5) / pitch_px).max() <= 1e-9
    assert np.abs(miss).min() >= 1.0 / (2.0 * pitch_px) - 1e-9


# ------------------------------------------------------------- done gate

#: A small region, its probed region cell at the middle.
DONE_SHAPE = (9, 9)
DONE_CELL = np.asarray((4, 4))
DONE_ORIGIN = (40, 55)
#: The page grid of the done gate: 2 x 2 tiles.
DONE_TILES = (2, 2)
#: The other axis's page position of the probed cell: inside tile 0.
DONE_OTHER_CELLS = 32.5


def _done_case(pitch_px: float, rot_k: int, axis: int, edge_cells: float,
               side: int) -> tuple[tuple[float, ...], np.ndarray, int]:
    """An affine whose region cells are page cells turned by `rot_k`,
    placed so that the probed cell's centre lies a quarter of a native
    pixel, 1/(4 pitch) cells, on `side` of `edge_cells` along page axis
    `axis`.  Returns the affine, every region cell's true page position,
    and the side the point counted by edge lies on, along that axis."""
    turn = geometry.rotation_affine(rot_k, DONE_SHAPE)[0]
    target = np.full(2, DONE_OTHER_CELLS)
    target[axis] = edge_cells + side / (4.0 * pitch_px)
    page_at_zero = target - turn @ (DONE_CELL + 0.5)
    affine = _region_affine(pitch_px, DONE_ORIGIN, turn, page_at_zero)
    cells = np.stack(np.meshgrid(np.arange(DONE_SHAPE[0]),
                                 np.arange(DONE_SHAPE[1]), indexing="ij"), -1)
    true_page = cells @ turn.T + turn @ np.full(2, 0.5) + page_at_zero
    bias_side = int(np.sign((turn @ np.full(2, 0.5))[axis]))
    return affine, true_page, bias_side


def _expected_done(true_page: np.ndarray, grid: np.ndarray) -> np.ndarray:
    tile = np.floor(true_page).astype(np.int64) // TILE_CELLS
    inside = ((tile[..., 0] >= 0) & (tile[..., 0] < grid.shape[0])
              & (tile[..., 1] >= 0) & (tile[..., 1] < grid.shape[1]))
    done = np.zeros(inside.shape, bool)
    done[inside] = grid[tile[inside][:, 0], tile[inside][:, 1]]
    return done


@pytest.mark.parametrize("side", (-1, 1), ids=("below", "above"))
@pytest.mark.parametrize("edge", ("tile", "page"))
@pytest.mark.parametrize("axis", (0, 1), ids=("y", "x"))
@pytest.mark.parametrize("rot_k", TURNS)
@pytest.mark.parametrize("pitch_px", (2.7, 3.0))
def test_the_done_gate_judges_a_region_cell_by_its_page_position(
        pitch_px, rot_k, axis, edge, side):
    """A tile edge (only the low tile certified) and the page grid's far
    edge (every tile certified): the done set is the floor of every
    region cell's true page position.  Negative control: the number by
    edge, the probe before this fix (`project_done` handed the origin
    plus 1/2), lies half a native pixel on; where that crosses the edge
    the verdicts of the line of region cells at the edge are inverted,
    and nowhere else."""
    grid = np.zeros(DONE_TILES, bool)
    if edge == "tile":
        edge_cells = float(TILE_CELLS)
        grid[0, 0] = True
    else:
        edge_cells = float(DONE_TILES[axis] * TILE_CELLS)
        grid[:] = True
    affine, true_page, bias_side = _done_case(pitch_px, rot_k, axis,
                                              edge_cells, side)
    support = np.ones(DONE_SHAPE, bool)
    poses = ((0, (0, 0) + DONE_SHAPE, affine),)
    expected = _expected_done(true_page, grid)
    assert expected.any() and not expected.all()
    done = tiles.project_done(poses, {0: grid}, DONE_ORIGIN, pitch_px,
                              DONE_SHAPE, support)
    assert np.array_equal(done, expected)
    old = tiles.project_done(poses, {0: grid},
                             (DONE_ORIGIN[0] + 0.5, DONE_ORIGIN[1] + 0.5),
                             pitch_px, DONE_SHAPE, support)
    line = np.abs(true_page[..., axis] - true_page[tuple(DONE_CELL)][axis]
                  ) < 1e-9
    assert int(line.sum()) == DONE_SHAPE[0]
    if bias_side == -side:
        assert np.array_equal(old[line], ~expected[line])
    else:
        assert np.array_equal(old[line], expected[line])
    assert np.array_equal(old[~line], expected[~line])


# ---------------------------------------------------- contradiction alarm

#: The standing placement's 2 x 2 is the arriving one's times this, a
#: scale and a shear of the page, so the delta depends on the point both
#: are read at.
ALARM_THEIRS_PAGE_LINEAR = np.asarray(((1.004, 0.003), (-0.002, 0.997)))
#: The arriving placement's page edges the overlap's centre sits beside.
ALARM_EDGES_CELLS = np.asarray((2.0, 3.0)) * TILE_CELLS


def _own_page(affine: tuple[float, ...], native_yx: np.ndarray) -> np.ndarray:
    """Pixel to page cell by the test's own solve."""
    matrix = geometry.affine_matrix(affine)
    return np.linalg.solve(matrix[:, :2], native_yx - matrix[:, 2])


@pytest.mark.parametrize("rot_k", TURNS)
def test_the_alarm_reads_both_affines_at_the_overlaps_native_pixels(rot_k):
    """Two placements of one page, turned by `rot_k`, two cells apart and
    with different 2 x 2s.  The overlap's centre (region (100, 170.5))
    lies 1/24 cell, a quarter of a native pixel, before a tile edge of the
    arriving placement's page on both page axes, on the side the half
    pixel points to.  The row's delta and both its tiles are the test's
    own pixel to page cell at the mean of the native pixels the overlap
    covers.  Negative control: at the point counted by edge the delta is
    another, and the arriving placement's tiles are the next ones on both
    axes."""
    store = refs.alarm_store()
    frame = store.frame(_wid_of(HOME)[:3])
    assert frame.origin_native_yx == (0, 0)
    assert frame.pitch_native_px == PITCH_PX
    assert OVERLAP == (0, 141, 200, 200)
    pixels = np.asarray((
        _covered_mean(0, PITCH_PX, OVERLAP[0], OVERLAP[2] - OVERLAP[0]),
        _covered_mean(0, PITCH_PX, OVERLAP[1], OVERLAP[3] - OVERLAP[1])))
    by_edge_px = PITCH_PX * np.asarray((100.0, 170.5))
    turn = geometry.rotation_affine(rot_k, REGION_SHAPE)[0]
    toward = np.sign(turn @ np.full(2, 0.5))
    page_mine = ALARM_EDGES_CELLS - toward / 24.0
    mine = _region_affine(PITCH_PX, (0, 0), turn,
                          page_mine - turn @ np.asarray((100.0, 170.5)))
    assert np.abs(_own_page(mine, pixels) - page_mine).max() <= EXACT_TOL
    linear = (geometry.affine_matrix(mine)[:, :2]
              @ ALARM_THEIRS_PAGE_LINEAR)
    offset = pixels - linear @ (page_mine + np.asarray((2.0, 0.0)))
    theirs = (float(linear[0, 0]), float(linear[0, 1]), float(offset[0]),
              float(linear[1, 0]), float(linear[1, 1]), float(offset[1]))
    standing = dataclasses.replace(refs.alarm_placement(HOME),
                                   native_affine=theirs)
    arriving = dataclasses.replace(refs.alarm_placement(EAST),
                                   native_affine=mine)
    store._ingest(standing)
    rows = contradiction.find(store, arriving)
    assert len(rows) == 1
    row = rows[0]
    assert row.overlap_cells == OVERLAP
    want_mine = _own_page(mine, pixels)
    want_theirs = _own_page(theirs, pixels)
    want_delta = want_mine - want_theirs
    assert np.abs(want_delta - (-2.0, 0.0)).max() <= 1e-9
    assert np.abs(np.asarray(row.delta_cells_yx) - want_delta).max() \
        <= EXACT_TOL
    assert row.tile_yx == tuple(
        int(v) for v in np.floor(want_mine) // TILE_CELLS)
    assert row.standing_tile_yx == tuple(
        int(v) for v in np.floor(want_theirs) // TILE_CELLS)
    edge_mine = _own_page(mine, by_edge_px)
    edge_delta = edge_mine - _own_page(theirs, by_edge_px)
    assert np.abs(edge_delta - want_delta).min() > 1e-5
    tiles_now = np.floor(want_mine) // TILE_CELLS
    tiles_by_edge = np.floor(edge_mine) // TILE_CELLS
    assert np.array_equal(tiles_by_edge - tiles_now, toward)


def _wid_of(extent: tuple[int, int, int, int]) -> tuple:
    return refs.alarm_placement(extent).window_id


# -------------------------------------------------------- regional seed

SEED_PITCH_PX = 3.0
SEED_EXTENTS = ((0, 0, 200, 200), (0, 160, 200, 360), (160, 0, 360, 200),
                (160, 160, 360, 360))
#: A turned, sheared page: the seed's fit must not pass by being aligned.
SEED_AFFINE = (0.02, -3.01, 1170.0, 2.98, 0.05, -40.0)


def _seed_frame() -> SimpleNamespace:
    """The two numbers `place.regional_seed` reads off a region frame."""
    return SimpleNamespace(origin_native_yx=ORIGIN_NATIVE_YX,
                           pitch_native_px=SEED_PITCH_PX)


def _corner_pixels(extent: tuple[int, int, int, int]) -> np.ndarray:
    """The four corner region cells of `extent` as the mean of the native
    pixels each covers: rows y0, y0 x1 - 1, y1 - 1 x0, y1 - 1 x1 - 1."""
    cy0, cx0, cy1, cx1 = extent
    ys = [_covered_mean(ORIGIN_NATIVE_YX[0], SEED_PITCH_PX, cell, 1)
          for cell in (cy0, cy1 - 1)]
    xs = [_covered_mean(ORIGIN_NATIVE_YX[1], SEED_PITCH_PX, cell, 1)
          for cell in (cx0, cx1 - 1)]
    return np.asarray([(y, x) for y in ys for x in xs], np.float64)


def _own_fit(anchors: tuple[place.AnchorPose, ...],
             shift_px: float) -> np.ndarray:
    """The least squares the test builds itself: native pixels against
    page cells over every anchor's corners, at the corner pixels moved by
    `shift_px` on both native axes."""
    rows = []
    for anchor in anchors:
        matrix = geometry.affine_matrix(anchor.native_affine)
        native = _corner_pixels(anchor.extent_cells) + shift_px
        page = np.linalg.solve(matrix[:, :2], (native - matrix[:, 2]).T).T
        rows.append(np.concatenate([page, native], axis=1))
    stacked = np.concatenate(rows, axis=0)
    design = np.stack([stacked[:, 0], stacked[:, 1],
                       np.ones(len(stacked))], axis=1)
    solution = np.linalg.lstsq(design, stacked[:, 2:], rcond=None)[0]
    return np.asarray((solution[0, 0], solution[1, 0], solution[2, 0],
                       solution[0, 1], solution[1, 1], solution[2, 1]))


def _anchors(affines: tuple[tuple[float, ...], ...],
             ) -> tuple[place.AnchorPose, ...]:
    return tuple(place.AnchorPose(f"a{index}", extent, 0, affine)
                 for index, (extent, affine)
                 in enumerate(zip(SEED_EXTENTS, affines)))


def test_agreeing_anchors_seed_their_own_affine():
    seed = place.regional_seed(_seed_frame(),
                               _anchors((SEED_AFFINE,) * 4), (0,))
    assert seed is not None and seed.page == 0
    assert seed.candidate_id.startswith(place.REGIONAL_SEED + "/")
    assert np.abs(np.asarray(seed.affine) - SEED_AFFINE).max() <= 1e-9
    far = np.asarray((400.0, 400.0, 1.0))
    assert np.abs((geometry.affine_matrix(seed.affine)
                   - geometry.affine_matrix(SEED_AFFINE)) @ far
                  ).max() <= 1e-9


def test_disagreeing_anchors_seed_the_fit_at_the_corner_pixels():
    """Anchors that differ by a fifth of a cell and one part in a
    thousand of their 2 x 2: the seed is the least squares over the
    corner region cells' pixels.  Negative control: the same fit at the
    point counted by edge, half a native pixel on, is another seed."""
    rng = np.random.default_rng(20261114)
    base = np.asarray(SEED_AFFINE)
    affines = []
    for _ in SEED_EXTENTS:
        moved = base.copy()
        moved[[0, 1, 3, 4]] *= 1.0 + rng.uniform(-1e-3, 1e-3, 4)
        moved[[2, 5]] += SEED_PITCH_PX * rng.uniform(-0.2, 0.2, 2)
        affines.append(tuple(float(term) for term in moved))
    anchors = _anchors(tuple(affines))
    seed = place.regional_seed(_seed_frame(), anchors, (0,))
    assert seed is not None
    got = np.asarray(seed.affine)
    assert np.abs(got - _own_fit(anchors, 0.0)).max() <= 1e-9
    assert np.abs(got - _own_fit(anchors, 0.5)).max() > 1e-6
