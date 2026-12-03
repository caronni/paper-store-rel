"""The page field is read at the centre of each cell.

A plane field (`data.PlaneField`) has one node per tile, and the solve
gives node t the translation of tile t's cells (`fields_collect.Rows`
carries a tile code and nothing finer), so node t sits at the tile's
centre, page-cell edge coordinate 64 t + 32.  The tile grid is a level
of the page's cells with a scale of 64 cells per tile, and the level
rule reads cell index n at grid coordinate (n + 1/2)/64 - 1/2, its
centre, which is the u of the mapping's model (MAPPING-PLAN section 0).
`plane_field.evaluate` read n/64 - 1/2, the cell's top-left corner,
until 2026-11-14.  These tests hold the rule on a grid linear in the
tile index, where bilinear interpolation is exact.
"""
from __future__ import annotations

import numpy as np
import pytest

from holo.receiver.lib import plane_field
from holo.receiver.lib.geometry import TILE_CELLS

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion is against the rule's own arithmetic.

TILES_YX = (5, 7)

#: Generic slopes for the 1e-12 check, in dots per tile, per component
#: (x then y) and per tile axis (y then x).
SLOPES_GENERIC = ((0.2871, -0.1342), (-0.0913, 0.4127))


def _linear_grid(slopes: tuple[tuple[float, float], ...]) -> np.ndarray:
    """F = a ty + b tx per component, on the page's tile grid."""
    ty, tx = np.meshgrid(np.arange(TILES_YX[0], dtype=np.float64),
                         np.arange(TILES_YX[1], dtype=np.float64),
                         indexing="ij")
    grid = np.empty(TILES_YX + (2,), np.float64)
    for component, (a, b) in enumerate(slopes):
        grid[..., component] = a * ty + b * tx
    return grid


def _rule_value(slopes: tuple[tuple[float, float], ...],
                cells_yx: np.ndarray) -> np.ndarray:
    """The linear field at each cell's centre, (n + 1/2)/64 - 1/2."""
    cells = np.asarray(cells_yx, np.float64)
    t_y = (cells[:, 0] + 0.5) / TILE_CELLS - 0.5
    t_x = (cells[:, 1] + 0.5) / TILE_CELLS - 0.5
    return np.stack([a * t_y + b * t_x for a, b in slopes], axis=1)


def _interior_cells() -> np.ndarray:
    """Every cell whose centre lies between the first and last node."""
    rows = np.arange(TILE_CELLS // 2,
                     TILE_CELLS * (TILES_YX[0] - 1) + TILE_CELLS // 2)
    cols = np.arange(TILE_CELLS // 2,
                     TILE_CELLS * (TILES_YX[1] - 1) + TILE_CELLS // 2)
    y, x = np.meshgrid(rows, cols, indexing="ij")
    return np.stack((y.ravel(), x.ravel()), axis=1).astype(np.int64)


def test_a_cell_away_from_the_clamp_reads_the_grid_at_its_centre():
    cells = _interior_cells()
    grid = _linear_grid(SLOPES_GENERIC)
    read = plane_field.evaluate(grid, cells, TILE_CELLS)
    assert read.shape == cells.shape
    assert np.max(np.abs(read - _rule_value(SLOPES_GENERIC, cells))) \
        <= 1e-12


@pytest.mark.parametrize("axis", [0, 1])
def test_the_half_tile_at_each_page_edge_reads_the_edge_node(axis: int):
    """Cells 0 to 31 lie before node 0 and read it; the last 32 cells
    lie past the last node and read that.  Cell 32 is already past node
    0, and reads the rule's value."""
    grid = _linear_grid(SLOPES_GENERIC)
    tiles = TILES_YX[axis]
    other = 2 * TILE_CELLS + 17
    t_other = (other + 0.5) / TILE_CELLS - 0.5
    before = np.arange(0, TILE_CELLS // 2)
    after = np.arange(TILE_CELLS * (tiles - 1) + TILE_CELLS // 2,
                      TILE_CELLS * tiles)
    for along, node in ((before, 0), (after, tiles - 1)):
        cells = np.empty((along.size, 2), np.int64)
        cells[:, axis] = along
        cells[:, 1 - axis] = other
        read = plane_field.evaluate(grid, cells, TILE_CELLS)
        expected = np.asarray([slope[axis] * node + slope[1 - axis] * t_other
                               for slope in SLOPES_GENERIC])
        assert np.max(np.abs(read - expected[None, :])) <= 1e-12
    first_past = np.empty((1, 2), np.int64)
    first_past[0, axis] = TILE_CELLS // 2
    first_past[0, 1 - axis] = other
    read = plane_field.evaluate(grid, first_past, TILE_CELLS)
    assert np.max(np.abs(read - _rule_value(SLOPES_GENERIC, first_past))) \
        <= 1e-12
    expected_node = np.asarray([slope[1 - axis] * t_other
                                for slope in SLOPES_GENERIC])
    assert np.min(np.abs(read[0] - expected_node)) > 1e-4
