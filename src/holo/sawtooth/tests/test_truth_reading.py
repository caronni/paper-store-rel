"""The truth reading of one tile and plane (`holo.sawtooth.truth.reading`,
SAWTOOTH-TRUTH-2026-11-27 section 3.1) on a synthetic tile rendered from known cells through a
known grid with a dropped dot line on each axis (`_truth_support.render_tile`), and its
helpers: the start grid from a placement, the owner of a tile, the channels, the bands."""
from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pytest

from holo.receiver import data
from holo.sawtooth.tests._truth_support import render_tile
from holo.sawtooth.truth import reading

#: The synthetic tile: 32 x 32 cells of 6.3 px (not a whole px, so its edges fall at every
#: phase), its cell row 13 one dot of k = 2 narrower (3.15 px) and its cell column 21 likewise,
#: starting at px (40, 30); a margin of 4 cells round it on the render.
CELLS, PITCH, MARGIN = 32, 6.3, 4
STEP_ROW, STEP_COL, DOT = 13, 21, 3.15
ORIGIN_YX = (40.0, 30.0)
#: A centre read within 0.07 cell at worst and 0.03 in rms (2026-11-27: 0.058 and 0.024 at
#: worst over the three cases, where the render that puts each px in the one cell its centre
#: falls in read 0.089 and 0.040).  The narrow cell's own centre is read worse (a full-width
#: strip on a narrow row, up to a fifth of a cell here) and is not held to it: the pooled call
#: reads a cell by the centres either side of it (`series.spans`), which are.  That span reads
#: the narrow cell's dot within `SPAN_DOTS` (0.09 at worst; 0.24 with the one-cell render).
WORST_CELLS, RMS_CELLS, SPAN_DOTS = 0.07, 0.03, 0.15
#: The block fit's 4 x 4 blocks are 8 x 8 cells of this tile.
BLOCK = CELLS // reading.BLOCKS_PER_SIDE


def _edges(first_px: float, step_at: int) -> np.ndarray:
    widths = np.full(CELLS + 2 * MARGIN, PITCH)
    widths[MARGIN + step_at] -= DOT
    return first_px - MARGIN * PITCH + np.concatenate([[0.0], np.cumsum(widths)])


@pytest.fixture(scope="module")
def tile() -> dict:
    rng = np.random.default_rng(20261127)
    cells = (rng.random((3, CELLS + 2 * MARGIN, CELLS + 2 * MARGIN)) < 0.5).astype(np.float64)
    rows, cols = _edges(ORIGIN_YX[0], STEP_ROW), _edges(ORIGIN_YX[1], STEP_COL)
    planes = render_tile(cells, rows, cols, (int(rows[-1]) + 30, int(cols[-1]) + 30), 3.0, 7)
    inner = slice(MARGIN, MARGIN + CELLS)
    return {"planes": planes, "known": cells[:, inner, inner],
            # the px edges of the render's cells, the margin's included
            "row_edges": rows, "col_edges": cols,
            "rows": 0.5 * (rows[MARGIN:MARGIN + CELLS] + rows[MARGIN + 1:MARGIN + CELLS + 1]),
            "cols": 0.5 * (cols[MARGIN:MARGIN + CELLS] + cols[MARGIN + 1:MARGIN + CELLS + 1]),
            # the start grid: the tile's page cells (0, 0) by edge at the origin, the pitch
            # averaged over the narrow cell, a cell and a half off in y
            "start": np.array([[PITCH - DOT / CELLS, 0.0, ORIGIN_YX[0] + 1.5 * PITCH],
                               [0.0, PITCH - DOT / CELLS, ORIGIN_YX[1]]])}


@pytest.fixture(scope="module")
def blue(tile: dict) -> reading.TileReading:
    """The tile's plane 2 read alone, in its own channel (B for Y)."""
    return reading.read_tile(tile["planes"], [(2,)], tile["known"][2], (0, 0), tile["start"])


def _check(read: reading.TileReading, tile: dict) -> None:
    for axis, truth, at in ((read.rows, tile["rows"], STEP_ROW),
                            (read.cols, tile["cols"], STEP_COL)):
        assert axis.usable.all()
        error = np.delete(axis.centre_px - truth, at) / PITCH
        assert np.abs(error).max() < WORST_CELLS
        assert np.sqrt(np.mean(error ** 2)) < RMS_CELLS
        # the narrow cell's span, the centre after it less the centre before, one dot short
        span = axis.centre_px[at + 1] - axis.centre_px[at - 1]
        assert abs((2 * PITCH - span) - DOT) / DOT < SPAN_DOTS


def test_every_plane_known_reads_every_row_and_column_at_its_centre(tile):
    read = reading.read_tile(tile["planes"], [(0,), (1,), (2,)], tile["known"], (0, 0),
                             tile["start"])
    assert read.score > reading.TILE_SCORE_MIN
    assert read.rows.scan_axis == 0 and read.cols.scan_axis == 1
    _check(read, tile)


def test_one_plane_alone_reads_in_its_own_channel(tile: dict,
                                                  blue: reading.TileReading) -> None:
    _check(blue, tile)


def test_half_the_cells_unknown_weigh_nothing(tile):
    known = tile["known"].copy()
    hidden = np.random.default_rng(3).random(known.shape[1:]) < 0.5
    known[:, hidden] = np.nan
    read = reading.read_tile(tile["planes"], [(0,), (1,), (2,)], known, (0, 0), tile["start"])
    _check(read, tile)


def test_a_k_tile_reads_on_the_mean_of_the_three_channels(tile: dict,
                                                         blue: reading.TileReading) -> None:
    # a K tile on an RGB scan whose three channels differ px by px (+2d, -d, -d grey levels)
    # but average to plane 2's px exactly: it reads exactly as plane 2 alone does
    grey = tile["planes"][2].astype(np.int16)
    d = np.random.default_rng(11).integers(-8, 9, grey.shape).astype(np.int16)
    d[(grey + 2 * d > 255) | (grey + 2 * d < 0) | (grey - d > 255) | (grey - d < 0)] = 0
    rgb = [(grey + 2 * d).astype(np.uint8), (grey - d).astype(np.uint8),
           (grey - d).astype(np.uint8)]
    read = reading.read_tile(rgb, [reading.channels_of(3, 0, True)], tile["known"][2], (0, 0),
                             tile["start"])
    assert read.score == blue.score
    for axis, alone in ((read.rows, blue.rows), (read.cols, blue.cols)):
        assert np.array_equal(axis.centre_px, alone.centre_px)


def _no_cell(tile: dict) -> np.ndarray:
    return np.full((CELLS, CELLS), np.nan)


def _other_seeds_cells(tile: dict) -> np.ndarray:
    return (np.random.default_rng(2).random((CELLS, CELLS)) < 0.5).astype(np.float64)


#: The cell row whose certified cells are the inverse of its print.
WEAK_ROW = 5


def _one_row_inverted(tile: dict) -> np.ndarray:
    known = tile["known"][2].copy()
    known[WEAK_ROW] = 1.0 - known[WEAK_ROW]
    return known


def _all(value: bool, but: int | None = None) -> np.ndarray:
    out = np.full(CELLS, value)
    if but is not None:
        out[but] = not value
    return out


@pytest.mark.parametrize("known_of, good, rows, cols", [
    # no cell known: nothing to read
    (_no_cell, False, _all(False), _all(False)),
    # a certificate that does not match the scan (another seed's cells): the tile scores
    # under TILE_SCORE_MIN and none of its strips is used, though most of them peak over
    # STRIP_NCC_MIN on the scan's chance structure (2026-11-27: score 0.07; 27 rows and 30
    # columns peak over it)
    (_other_seeds_cells, False, _all(False), _all(False)),
    # one cell row's certified cells the inverse of its print: the tile scores well, that
    # row's strip peaks under STRIP_NCC_MIN and is not used, every other strip is (2026-11-27:
    # 0.07 against the others' 0.51 at least)
    (_one_row_inverted, True, _all(True, but=WEAK_ROW), _all(True)),
], ids=["no-known-cell", "wrong-cells", "one-row-wrong"])
def test_a_strip_is_used_only_on_a_good_tile_and_at_a_clear_peak(
        tile: dict, known_of: Callable[[dict], np.ndarray], good: bool, rows: np.ndarray,
        cols: np.ndarray) -> None:
    read = reading.read_tile(tile["planes"], [(2,)], known_of(tile), (0, 0), tile["start"])
    assert (read.score >= reading.TILE_SCORE_MIN) == good
    if known_of is _no_cell:
        # the early exit (reading.py's unread tile): exactly zero, not merely under the bar
        assert read.score == 0.0
    assert np.array_equal(read.rows.usable, rows)
    assert np.array_equal(read.cols.usable, cols)


def _over_a_hole(tile: dict) -> tuple[list[np.ndarray], np.ndarray, np.ndarray]:
    # seven blocks with known cells, two of them (0, 1) and (0, 2) over a hole in the paper
    # (white on the scan, a margin of two cells round them, where the certificate has ink);
    # five on print, under MIN_BLOCKS (2026-11-27: the two peak at 0.02 and 0.00, the five at
    # 0.88 to 0.98, BLOCK_KEEP of their median 0.29)
    planes = [plane.copy() for plane in tile["planes"]]
    rows, cols = tile["row_edges"], tile["col_edges"]
    y0, y1 = int(np.floor(rows[MARGIN - 2])), int(np.ceil(rows[MARGIN + BLOCK + 2]))
    x0, x1 = (int(np.floor(cols[MARGIN + BLOCK - 2])),
              int(np.ceil(cols[MARGIN + 3 * BLOCK + 2])))
    for plane in planes:
        plane[y0:y1, x0:x1] = 255
    known = np.full((CELLS, CELLS), np.nan)
    for bi, bj in ((0, 1), (0, 2), (2, 0), (2, 1), (2, 2), (2, 3), (3, 0)):
        part = (slice(bi * BLOCK, (bi + 1) * BLOCK), slice(bj * BLOCK, (bj + 1) * BLOCK))
        known[part] = tile["known"][2][part]
    return planes, known, tile["start"]


def _start_seven_percent_fine(tile: dict) -> tuple[list[np.ndarray], np.ndarray, np.ndarray]:
    # the start grid's pitch 7 % finer than the print's: the blocks place the print, and the
    # fit through them would move the grid's 2 x 2 by more than PITCH_CHANGE_MAX of it
    # (2026-11-27: unrefused it settles at the print's 6.15 px a cell, 0.39 px from the start's
    # 5.77, against 0.29)
    start = tile["start"].copy()
    start[:, :2] *= 0.93
    return tile["planes"], tile["known"][2], start


@pytest.mark.parametrize("case", [_over_a_hole, _start_seven_percent_fine],
                         ids=["under-MIN_BLOCKS", "over-PITCH_CHANGE_MAX"])
def test_a_refused_block_fit_keeps_the_start_grids_pitch(
        tile: dict, case: Callable[[dict], tuple[list[np.ndarray], np.ndarray,
                                                 np.ndarray]]) -> None:
    planes, known, start = case(tile)
    read = reading.read_tile(planes, [(2,)], known, (0, 0), start)
    assert np.array_equal(read.affine[:, :2], start[:, :2])
    assert np.isnan(read.block_rms_px)


def test_channels_of_each_plane():
    assert reading.channels_of(3, 0, False) == (0,)
    assert reading.channels_of(3, 2, False) == (2,)
    assert reading.channels_of(3, 0, True) == (0, 1, 2)
    assert reading.channels_of(1, 1, False) == (0,)


def _placement(level: int, origin_yx: tuple[int, int], extent: tuple[int, int, int, int],
               steps: tuple = ()) -> data.Placement:
    height, width = extent[2] - extent[0], extent[3] - extent[1]
    local = np.stack(np.meshgrid(np.arange(height), np.arange(width), indexing="ij"),
                     axis=-1).reshape(-1, 2).astype(np.int16)
    return data.Placement(window_id=("cap", level, 0, extent), capture_id="cap",
                          level_index=level, region_index=0, patch_ordinal=0, page=0, rot_k=0,
                          page_origin_yx=origin_yx,
                          native_affine=(7.9, 0.01, 120.0, -0.01, 7.8, 95.0), pitch_px=7.85,
                          route="test", local_cells_yx=local, print_steps=steps)


def test_the_start_grid_is_the_placements_native_affine_without_its_terms():
    steps = ((np.array([10], np.int16), np.array([1], np.int8), np.array([1], np.int8)),
             (np.zeros(0, np.int16), np.zeros(0, np.int8), np.zeros(0, np.int8)), 2)
    grid = reading.start_grid(_placement(0, (0, 0), (0, 0, 80, 80), steps))
    assert grid.shape == (2, 3)
    assert np.array_equal(grid, np.array([[7.9, 0.01, 120.0], [-0.01, 7.8, 95.0]]))


def test_the_owner_of_a_tile_is_the_finest_level_then_the_most_cells_on_the_page():
    # the receiver's rule itself is held by its own tests (test_h3_plane_fields); here the
    # wrapper's mapping: placements grouped by level, the winner's (lane, window) back to
    # its index in the caller's list, cells cut to the page
    coarse = _placement(1, (0, 0), (0, 0, 128, 128))
    fine_few = _placement(0, (40, 40), (0, 0, 30, 30))
    fine_many = _placement(0, (0, 0), (0, 0, 64, 64))
    page = (128, 128)
    assert reading.tile_owners([(coarse, 2.0), (fine_few, 8.0), (fine_many, 8.0)],
                               page)[(0, 0)] == 2
    assert reading.tile_owners([(coarse, 2.0), (fine_few, 8.0)], page)[(0, 0)] == 1
    # a window hanging past the page's right edge: its cells off the page count for no tile
    # (as tile codes they would fall on tile (1, 0)), so the small window owns that tile
    hanging = _placement(0, (0, 100), (0, 0, 64, 64))
    small = _placement(0, (64, 0), (0, 0, 30, 30))
    owners = reading.tile_owners([(hanging, 8.0), (small, 8.0)], page)
    assert owners == {(0, 1): 0, (1, 0): 1}


def test_band_series_put_each_tile_in_its_band(blue: reading.TileReading) -> None:
    moved = reading.TileReading(origin_cells=(CELLS, 0), affine=blue.affine,
                                block_rms_px=blue.block_rms_px, score=blue.score,
                                rows=blue.rows, cols=blue.cols)
    series = reading.band_series([(0, (0, 0), 2, blue), (0, (1, 0), 2, moved)],
                                 (2 * CELLS, CELLS))
    keys = [(s.page, s.axis, s.band, s.plane) for s in series]
    assert keys == [(0, 0, 0, 2), (0, 1, 0, 2), (0, 1, 1, 2)]
    rows = series[0]
    assert rows.scan_axis == 0 and rows.centre_px.size == 2 * CELLS
    assert np.array_equal(rows.centre_px[:CELLS], blue.rows.centre_px)
    assert np.array_equal(rows.centre_px[CELLS:], blue.rows.centre_px)
    assert rows.usable.all()
