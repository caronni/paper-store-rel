"""Held to the index or held to the scan position: the test that tells a
dropped line from a scanner joint (SAWTOOTH-TRUTH-2026-11-27 section 3.3).

Both are a cell made narrower (or wider): a line the same cell index in
every band, a joint the cell nearest one scan position in each band,
whatever its index there.  So both are fitted the same way on the bands'
gap deficits around the place (`LOCK_REACH_CELLS` gaps each side of it in
every band): a deficit on the two gaps of one cell, each gap with its own
share (a narrow strip need not split it evenly), the cell either the same
index in every band (`explained_by_index`) or each band's cell nearest a
scan position (`explained_by_position`).  What a fit explains is the
weighted sum of squares it takes out of the deficits, in chi-square (each
band weighted by one over its plane's noise squared); two fits on the
same windows are compared by it.  Where the bands' cells at the place all
have one index, both fits are the same fit: the page is too square there
to tell them apart.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

#: How many gaps each side of the place every band's window holds, and
#: how far in cells the other fit looks for its best index or position:
#: a joint's index changes by a cell or two across a page's bands.
LOCK_REACH_CELLS: int = 3
#: The position fit's grid along the scan axis, in cells.
LOCK_STEP_CELLS: float = 0.125


@dataclass(frozen=True)
class Windows:
    """Every band's gap deficits around one place, as dense rows of
    2 `LOCK_REACH_CELLS` + 1 gaps: their gap indices, their deficits (NaN
    unread), the centres of the cells from the first gap's to one past
    the last gap's along the scan axis, and each band's weight."""

    gaps: np.ndarray
    deficits: np.ndarray
    cells: np.ndarray
    centres: np.ndarray
    weights: np.ndarray


def windows_around(deficit_rows: list[np.ndarray] | np.ndarray,
                   centre_rows: list[np.ndarray] | np.ndarray,
                   weights: np.ndarray,
                   middle_gaps: np.ndarray) -> Windows:
    """Each band's window around its `middle_gaps` entry."""
    offsets = np.arange(-LOCK_REACH_CELLS, LOCK_REACH_CELLS + 1)
    rows = len(middle_gaps)
    gaps = np.asarray(middle_gaps, np.int64)[:, None] + offsets[None, :]
    deficits = np.full(gaps.shape, np.nan)
    cells = np.concatenate([gaps, gaps[:, -1:] + 1], axis=1)
    centres = np.full(cells.shape, np.nan)
    for band in range(rows):
        row = np.asarray(deficit_rows[band], np.float64)
        inside = (gaps[band] >= 0) & (gaps[band] < row.size)
        deficits[band, inside] = row[gaps[band, inside]]
        centre = np.asarray(centre_rows[band], np.float64)
        inside = (cells[band] >= 0) & (cells[band] < centre.size)
        centres[band, inside] = centre[cells[band, inside]]
    return Windows(gaps, deficits, cells, centres,
                   np.asarray(weights, np.float64))


def _explained(windows: Windows, cells: np.ndarray) -> np.ndarray:
    """What a deficit on the two gaps of each band's cell takes out, each
    gap with its own share fitted over the bands; `cells` is (fits x
    bands), -1 where a band holds no cell, one number per fit."""
    cells = np.asarray(cells, np.int64)
    read = np.isfinite(windows.deficits)
    value = np.where(read, windows.deficits, 0.0)
    total = np.zeros(cells.shape[0])
    for shift in (1, 0):
        hit = (windows.gaps[None, :, :] == (cells - shift)[:, :, None]) \
            & read[None, :, :] & (cells >= 0)[:, :, None]
        weight = windows.weights[None, :, None] * hit
        sums = (weight * value[None, :, :]).sum(axis=(1, 2))
        counts = weight.sum(axis=(1, 2))
        with np.errstate(invalid="ignore", divide="ignore"):
            total += np.where(counts > 0, sums ** 2 / counts, 0.0)
    return total


def explained_by_index(windows: Windows, cell: int) -> float:
    """The fit of a deficit at cell index `cell` in every band."""
    return float(_explained(windows, np.full((1, windows.gaps.shape[0]),
                                             int(cell)))[0])


def nearest_cells(windows: Windows, positions_px: np.ndarray,
                  cell_px: float) -> np.ndarray:
    """Each band's cell whose centre is nearest each of `positions_px`
    (positions x bands), -1 where none is within a cell of it."""
    at = np.asarray(positions_px, np.float64)
    distance = np.abs(windows.centres[None, :, :] - at[:, None, None])
    distance = np.where(np.isfinite(distance), distance, np.inf)
    pick = np.argmin(distance, axis=2)
    near = np.take_along_axis(distance, pick[:, :, None], axis=2)[:, :, 0]
    cells = np.take_along_axis(np.broadcast_to(windows.cells[None],
                                               (at.size,) + windows.cells
                                               .shape), pick[:, :, None],
                               axis=2)[:, :, 0]
    return np.where(near <= float(cell_px), cells, -1)


def explained_by_position(windows: Windows, position_px: float,
                          cell_px: float) -> float:
    """The fit of a deficit at each band's cell nearest `position_px`."""
    return float(_explained(windows, nearest_cells(
        windows, np.asarray([position_px]), cell_px))[0])


def best_by_position(windows: Windows, around_px: float,
                     cell_px: float) -> tuple[float, float]:
    """The best position fit within `LOCK_REACH_CELLS` cells of
    `around_px`: its position and what it explains."""
    step = LOCK_STEP_CELLS * float(cell_px)
    reach = LOCK_REACH_CELLS * float(cell_px)
    grid = np.arange(around_px - reach, around_px + reach + 1e-9, step)
    explained = _explained(windows, nearest_cells(windows, grid, cell_px))
    best = int(np.argmax(explained))
    return float(grid[best]), float(explained[best])


def best_by_index(windows: Windows, cells: range) -> tuple[int, float]:
    """The best index fit over `cells`: its index and what it explains."""
    candidates = np.asarray(list(cells), np.int64)
    explained = _explained(windows, np.repeat(
        candidates[:, None], windows.gaps.shape[0], axis=1))
    best = int(np.argmax(explained))
    return int(candidates[best]), float(explained[best])


def explained_together(windows: Windows, cell: int, positions_px: np.ndarray,
                       cell_px: float) -> tuple[np.ndarray, np.ndarray]:
    """The fit of a deficit at cell index `cell` in every band and one at
    each band's cell nearest a position, both at once, for each of
    `positions_px`: what it explains, and the index deficit's size (its two
    shares summed) in that fit.  Where both fall on the same gaps the two
    are one and the size is shared by the least-squares solution of least
    norm."""
    at = np.asarray(positions_px, np.float64)
    nearest = nearest_cells(windows, at, cell_px)
    read = np.isfinite(windows.deficits)
    value = np.where(read, windows.deficits, 0.0)
    weight = windows.weights[:, None] * read
    index_hits = [(windows.gaps == int(cell) - shift) & read
                  for shift in (1, 0)]
    joint_hits = [(windows.gaps[None] == (nearest - shift)[:, :, None])
                  & read[None] & (nearest >= 0)[:, :, None]
                  for shift in (1, 0)]
    columns = [np.broadcast_to(hit[None], joint_hits[0].shape)
               for hit in index_hits] + joint_hits
    normal = np.zeros((at.size, 4, 4))
    rhs = np.zeros((at.size, 4))
    for a, left in enumerate(columns):
        rhs[:, a] = (weight[None] * left * value[None]).sum(axis=(1, 2))
        for b, right in enumerate(columns):
            normal[:, a, b] = (weight[None] * left * right).sum(axis=(1, 2))
    solution = np.einsum("pij,pj->pi", np.linalg.pinv(normal), rhs)
    return (rhs * solution).sum(axis=1), solution[:, 0] + solution[:, 1]
