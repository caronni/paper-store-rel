"""Scanner joints, pooled by scan position over the whole capture
(SAWTOOTH-TRUTH-2026-11-27 section 3.3).

A joint is the scanner's: a few px lost (or doubled) at one scan column
(or row), the same in every band and every page that crosses it, at
whatever cell index each band has there.  The cell whose extent the joint
cuts reads that much narrower (its uniform content loses or repeats J px
inside it), so its centre moves by J/2 and every later centre by J: in
each band a joint is the deficit of a thinned cell of J, at the cell
nearest its scan position.

THE ESTIMATE of a band at a scan position X is the sum of the deficits of
three gaps, the one whose midpoint is nearest X and its two neighbours
(`band_windows`): it holds both gaps of the cell nearest X, and both
gaps of a cell cut at its edge, so a joint at X reads its whole size
however it falls on the band's cells.  The estimates of every band of
every page axis that runs along this scan axis are pooled at X, each
plane weighted by its own noise (`position_pool`), on a grid of
`GRID_STEP_CELLS`.  Both scan axes are read alike and no spacing is
assumed.

A position is SIGHTED where at least `lines.MIN_BANDS` bands read it and
one dot would stand `lines.Z_SIGHT` standard errors out.  A JOINT
(`find_joints`) stands at the middle of the stretch around a peak where
the pooled estimate holds `TOP_SHARE` of the peak; its size is the pooled
estimate there, signed, + lost and - doubled.  It stands where that
estimate is `lines.Z_CALL` standard errors from zero, and so is the
weighted median of the bands' estimates (a joint is in every band
that crosses it, so a deficit a minority of bands carry, a tile's lock or
what is left of a line, does not make one), and where it is beyond
`JOINT_SCATTER_Z` of the bands' own noise.  On the told axes that cross
it, the fit held to its position and the best fit held to one cell index
near it are compared on the bands' gap deficits (`locking`): a deficit
the index fit explains better by `lines.Z_CALL` squared in chi-square is
not a joint (a line's, or the print's own structure, held to the index);
any other is a joint, and one the position fit does not explain better by
as much, like one on an untold axis only, is a joint told by its form
(`Peak.square`): the lines of a line's form were called before it and
taken out (`lines.call_lines`), so what is left there is not one.  Two
peaks within `JOINT_APART_CELLS` are one joint, and a peak inside the
stretch of one found is that one.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import locking
from .lines import MIN_BANDS, Z_CALL, Z_SIGHT
from .series import Gaps

#: The position pool's grid step, in cells: an eighth of a cell, so that a
#: joint's stretch at `TOP_SHARE` (some two cells wide) is placed to a
#: sixteenth of a cell at each end.
GRID_STEP_CELLS: float = 0.125
#: Two peaks closer than this, in cells, are one joint: a joint's pooled
#: estimate falls to nothing two cells to each side of it, so a second
#: peak within that is its own shoulder.
JOINT_APART_CELLS: float = 2.0
#: A joint is a deficit every band that crosses it sees beyond this many
#: of its own noise (the brief: "well beyond their scatter"), so that a
#: deficit far under one band's noise, which only a pool of many bands
#: lifts above its standard error (a reading's bias the bands share), is
#: not one.
JOINT_SCATTER_Z: float = 2.0
#: A joint stands at the middle of the stretch where the pooled estimate
#: holds this share of its peak: each band reads the joint whole over the
#: two cells about the cell it cuts and half of it a cell further out, so
#: three quarters falls between the two, where the pooled estimate is
#: steepest, and not on the half-sized shoulders.
TOP_SHARE: float = 0.75


@dataclass(frozen=True)
class BandTrack:
    """One series along the scan axis: its residual deficit per gap (by
    gap index), its read gaps' midpoints sorted along the scan axis with
    their gap indices, and its cells' centres (by cell index)."""

    deficit_dots: np.ndarray
    mid_sorted_px: np.ndarray
    gap_sorted: np.ndarray
    cell_centre_px: np.ndarray


def track_of(gaps: Gaps, deficit_dots: np.ndarray) -> BandTrack:
    """A series' track, with `deficit_dots` its residual deficits."""
    deficit = np.asarray(deficit_dots, np.float64)
    read = np.flatnonzero(np.isfinite(deficit) & np.isfinite(gaps.mid_px))
    order = read[np.argsort(gaps.mid_px[read], kind="stable")]
    centre = np.full(gaps.mid_px.size + 1, np.nan)
    centre[1:-1] = 0.5 * (gaps.mid_px[:-1] + gaps.mid_px[1:])
    return BandTrack(deficit, gaps.mid_px[order], order, centre)


def band_windows(track: BandTrack, at_px: np.ndarray,
                 cell_px: float) -> tuple[np.ndarray, np.ndarray]:
    """A band's estimate at each position of `at_px` (the module doc; NaN
    where the three gaps are not all read or the nearest read midpoint is
    more than a cell away) and the middle gap's index."""
    at = np.asarray(at_px, np.float64)
    estimate = np.full(at.size, np.nan)
    middle = np.full(at.size, -1, np.int64)
    xs = track.mid_sorted_px
    if xs.size == 0:
        return estimate, middle
    right = np.clip(np.searchsorted(xs, at), 0, xs.size - 1)
    left = np.clip(right - 1, 0, xs.size - 1)
    nearer = np.where(np.abs(xs[left] - at) <= np.abs(xs[right] - at),
                      left, right)
    close = np.abs(xs[nearer] - at) <= float(cell_px)
    gap = track.gap_sorted[nearer]
    deficit = track.deficit_dots
    inner = close & (gap >= 1) & (gap <= deficit.size - 2)
    gap_in = np.where(inner, gap, 1)
    total = deficit[gap_in - 1] + deficit[gap_in] + deficit[gap_in + 1]
    good = inner & np.isfinite(total)
    estimate[good] = total[good]
    middle[good] = gap[good]
    return estimate, middle


def joint_load(track: BandTrack, n_gaps: int, position_px: float,
               size_dots: float, cell_px: float) -> np.ndarray:
    """The deficit a joint puts on a series' gaps: half its size on each
    gap of the cell whose centre is nearest it, within a cell of it."""
    load = np.zeros(int(n_gaps))
    centre = track.cell_centre_px
    finite = np.flatnonzero(np.isfinite(centre))
    if finite.size == 0:
        return load
    cell = int(finite[np.argmin(np.abs(centre[finite] - position_px))])
    if abs(centre[cell] - position_px) > float(cell_px):
        return load
    load[cell - 1] += 0.5 * float(size_dots)
    load[cell] += 0.5 * float(size_dots)
    return load


@dataclass(frozen=True)
class PositionPool:
    """The pooled estimates along one scan axis on its grid: the mean in
    dots, its standard error, the distinct bands that read each point and
    whether each is sighted."""

    grid_px: np.ndarray
    mean_dots: np.ndarray
    se_dots: np.ndarray
    bands: np.ndarray
    sighted: np.ndarray


def position_pool(tracks: list[BandTrack], weights: np.ndarray,
                  band_ids: np.ndarray, grid_px: np.ndarray,
                  cell_px: float) -> PositionPool:
    """Every track's estimates pooled at each grid position, weighted per
    series; several planes of one band count once among the bands."""
    grid = np.asarray(grid_px, np.float64)
    total = np.zeros(grid.size)
    weighted = np.zeros(grid.size)
    ids = np.asarray(band_ids, np.int64)
    read = np.zeros((int(ids.max()) + 1 if ids.size else 0, grid.size),
                    bool)
    for track, weight, band in zip(tracks, weights, ids, strict=True):
        estimate, _middle = band_windows(track, grid, cell_px)
        finite = np.isfinite(estimate)
        total[finite] += weight
        weighted[finite] += weight * estimate[finite]
        read[band] |= finite
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(total > 0, weighted / total, np.nan)
        se = np.where(total > 0, 1.0 / np.sqrt(total), np.inf)
    bands = read.sum(axis=0)
    sighted = (bands >= MIN_BANDS) & (se <= 1.0 / Z_SIGHT)
    return PositionPool(grid, mean, se, bands, sighted)


def weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    """The value at which the weights of the values below and above are
    each at most half."""
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(np.asarray(weights, np.float64)[order])
    middle = int(np.searchsorted(cumulative, 0.5 * cumulative[-1]))
    return float(np.asarray(values, np.float64)[order][middle])


@dataclass(frozen=True)
class Peak:
    """A joint as found on one scan axis: its position (native px), its
    pooled size in dots, the weighted median of the bands' estimates, its
    standard error, the bands that read it, how much better its position
    explains the bands than the best deficit held to one index on the
    told axes that cross it, in chi-square (None where none does), and
    whether it was told from a line by its form rather than by where it
    stands (`square`)."""

    position_px: float
    size_dots: float
    median_dots: float
    se_dots: float
    bands: int
    margin: float | None
    square: bool


def _top_stretch(pool: PositionPool, at: int) -> tuple[int, int]:
    """The stretch of grid points around `at` where the pooled estimate
    keeps the peak's sign and `TOP_SHARE` of its size."""
    mean = np.where(np.isfinite(pool.mean_dots), pool.mean_dots, 0.0)
    keep = (np.sign(mean) == np.sign(mean[at])) & (
        np.abs(mean) >= TOP_SHARE * abs(mean[at]))
    lo = at
    while lo > 0 and keep[lo - 1]:
        lo -= 1
    hi = at
    while hi < mean.size - 1 and keep[hi + 1]:
        hi += 1
    return lo, hi


def position_margin(tracks: list[BandTrack], weights: np.ndarray,
                    middles: np.ndarray, position_px: float,
                    cell_px: float) -> float:
    """What the fit held to `position_px` explains of the tracks' gap
    deficits beyond the best fit held to one cell index near the tracks'
    cells there, in chi-square (`locking`): positive, held to the
    position."""
    windows = locking.windows_around(
        [track.deficit_dots for track in tracks],
        [track.cell_centre_px for track in tracks], weights, middles)
    cells = locking.nearest_cells(windows, np.asarray([position_px]),
                                  cell_px)[0]
    held = cells[cells >= 0]
    if held.size == 0:
        return 0.0
    reach = locking.LOCK_REACH_CELLS
    _cell, by_index = locking.best_by_index(
        windows, range(int(held.min()) - reach, int(held.max()) + reach + 1))
    return locking.explained_by_position(windows, position_px,
                                         cell_px) - by_index


def find_joints(pool: PositionPool, tracks: list[BandTrack],
                weights: np.ndarray, band_ids: np.ndarray,
                told: np.ndarray, cell_px: float) -> tuple[Peak, ...]:
    """The joints of one scan axis (the module doc).  `told` says per
    track whether its page axis is told."""
    mean = np.where(np.isfinite(pool.mean_dots), pool.mean_dots, 0.0)
    strong = pool.sighted & (np.abs(mean) >= Z_CALL * pool.se_dots)
    order = np.flatnonzero(strong)
    order = order[np.argsort(-np.abs(mean[order]), kind="stable")]
    apart = JOINT_APART_CELLS * float(cell_px)
    taken = np.zeros(mean.size, bool)
    found_at: list[float] = []
    out: list[Peak] = []
    for at in order:
        if taken[at] or any(abs(pool.grid_px[at] - x) < apart
                            for x in found_at):
            continue
        lo, hi = _top_stretch(pool, int(at))
        if taken[lo:hi + 1].any():
            continue
        taken[lo:hi + 1] = True
        position = 0.5 * float(pool.grid_px[lo] + pool.grid_px[hi])
        found_at.append(position)
        values, wts, middles, on, bands = [], [], [], [], set()
        for index, (track, weight, band) in enumerate(zip(
                tracks, weights, band_ids, strict=True)):
            estimate, middle = band_windows(track, np.asarray([position]),
                                            cell_px)
            if np.isfinite(estimate[0]):
                values.append(float(estimate[0]))
                wts.append(float(weight))
                middles.append(int(middle[0]))
                on.append(index)
                bands.add(int(band))
        if len(bands) < MIN_BANDS:
            continue
        value = np.asarray(values)
        wt = np.asarray(wts)
        size = float(np.sum(wt * value) / np.sum(wt))
        se = float(1.0 / np.sqrt(np.sum(wt)))
        median = weighted_median(value, wt)
        scatter = float(np.sqrt(wt.size / np.sum(wt)))
        if (abs(size) < Z_CALL * se or abs(median) < Z_CALL * se
                or np.sign(median) != np.sign(size)
                or abs(size) < JOINT_SCATTER_Z * scatter):
            continue
        told_rows = [row for row, index in enumerate(on) if told[index]]
        margin = None
        if len({int(band_ids[on[row]]) for row in told_rows}) >= MIN_BANDS:
            margin = position_margin(
                [tracks[on[row]] for row in told_rows], wt[told_rows],
                np.asarray(middles)[told_rows], position, cell_px)
            if margin <= -Z_CALL ** 2:
                continue
        out.append(Peak(position_px=position, size_dots=size,
                        median_dots=median, se_dots=se, bands=len(bands),
                        margin=margin,
                        square=margin is None or margin < Z_CALL ** 2))
    return tuple(sorted(out, key=lambda peak: peak.position_px))


def sighted_stretches(pool: PositionPool) -> tuple[tuple[float, float],
                                                   ...]:
    """The sighted stretches of a scan axis, each as its first and last
    grid position in native px."""
    sighted = np.asarray(pool.sighted, bool)
    if not sighted.any():
        return ()
    edges = np.flatnonzero(np.diff(np.concatenate([[0], sighted.astype(
        np.int8), [0]])))
    return tuple((float(pool.grid_px[start]), float(pool.grid_px[end - 1]))
                 for start, end in zip(edges[::2], edges[1::2], strict=True))
