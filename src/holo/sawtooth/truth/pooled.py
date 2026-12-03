"""The pooled call of a capture's lines and joints from its bands
(SAWTOOTH-TRUTH-2026-11-27 sections 3.2 and 3.3): `pooled_call`.

INPUT: band series (`series.BandSeries`), one per band, plane and page
axis of every page of one capture, k and the cell size.  Each series
becomes gaps against its own baseline (`series.gaps_of`); each plane's
noise is measured per page axis on its spans (`series.robust_sd`), and
one over its square weighs every reading of that plane.

TOLD AND UNTOLD AXES.  A page axis is TOLD where its bands' positions of
one cell index span `DRIFT_MIN_CELLS` or more (`DRIFT_PERCENTILE` over
the indices enough bands read, per plane, the largest plane's): a joint
then changes its index across the bands and a line does not, and the two
are told apart by where they stand (`locking`, `lines.locked`,
`joints.position_margin`).  On an UNTOLD axis the page lies so square that
a joint sits on one cell index in every band, and the two are told by
their form (the brief, 3.3): a deficit of a whole number of dots on the
two gaps of one cell (its span) is a line, and its record says so
(`Line.square`); every other deficit is a joint (`Joint.square`).  How
the span splits between its two gaps is not used: the thinned cell's own
centre, which sets the split, is read up to a quarter cell off by its
narrow strip (test_truth_reading), on a line and a joint alike.  The same holds on a
told axis where the bands that read a place lie within a cell of one
another, so the two fits are one.  Nothing is left undecided.

THE ROUNDS.  The lines of every page axis are called on the deficits with
the joints found so far taken out (`lines.call_lines`), then the joints
of each scan axis on the deficits with those lines taken out
(`joints.find_joints`), and again, until a round calls what the one
before it called (at most `MAX_ROUNDS`).  A line is taken out as its
whole dots, shared between its cell's two gaps as each band reads them
(`lines.line_loads`), a joint as half its size on each gap of the cell
nearest it in every band.  So a line
beside a joint is called on its own deficit and the joint on its own.

A LINE AT A TILE'S EDGE has its two gaps in two tiles of one band (a band
runs along its axis through every tile of its tile column or row,
`reading.band_series`): the gap between the tiles is measured between two
tiles' locks, each centre on its own strip, so it is read as any other.
A tile whose centres all stand some amount off its neighbour's moves only
that one gap, in every band of a square page alike: its two cells read
two thirds of it each, side by side (`lines._own`), under half a dot, so
no line, where the amount is under three quarters of a dot.
TWO LINES CLOSER than the baseline's window leave its median where the
full cells put it (`series`), and two lines one cell apart are read side
by side (`lines._own`).

OUTPUT (`PooledCall`): per page axis the lines, every cell index's state
(`lines.STATE_LINE`, `STATE_NONE` sighted with no line, `STATE_BLIND`)
and the numbers behind each (pooled mean, standard error, bands), the
axis's drift and noise; per scan axis the joints (position and signed
size in native px, size in dots, standard errors, bands, whether told by
form, and the cell indices they stand at on each page axis) and its
sighted stretches.  Nothing here reads a clock, draws a number or keeps
state between calls.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from . import joints as joints_
from . import lines as lines_
from .series import BandSeries, Gaps, gaps_of, robust_sd, spans

#: A page axis whose bands' positions of one cell index span less than
#: this, in cells, holds a joint on one index in every band, so that a
#: line there cannot be told from a joint by where it stands.
DRIFT_MIN_CELLS: float = 1.0
#: The percentile, over the cell indices that enough bands read, of the
#: bands' spread of one index taken as the axis' drift: high, so that the
#: indices read at both ends of a page count, and not the top, which one
#: misplaced lock can set.
DRIFT_PERCENTILE: float = 90.0
#: Rounds of lines then joints before the call stands as it is; each
#: round after the first only moves a line or a joint next to the other.
MAX_ROUNDS: int = 6


@dataclass(frozen=True)
class Joint:
    """A joint of one scan axis: its scan position and signed size in
    native px (+ lost, - doubled), its size and standard error in dots
    and the standard error in px, the bands that read it, whether it was
    told from a line by its form (`square`), and (page, axis, cell index)
    where it stands on each page axis that crosses it."""

    scan_axis: int
    position_px: float
    size_px: float
    size_dots: float
    se_dots: float
    se_px: float
    bands: int
    square: bool
    cells: tuple[tuple[int, int, int], ...]


@dataclass(frozen=True)
class AxisCall:
    """One page axis: its lines, each cell index's state and the numbers
    behind it, whether the axis is told, its drift in cells and each
    plane's noise in dots."""

    page: int
    axis: int
    scan_axis: int
    told: bool
    drift_cells: float
    noise_dots: dict[int, float]
    lines: tuple[lines_.Line, ...]
    state: np.ndarray
    mean_dots: np.ndarray
    se_dots: np.ndarray
    bands: np.ndarray


@dataclass(frozen=True)
class ScanAxisCall:
    """One scan axis of the capture: its joints and its sighted
    stretches (first and last native px of each)."""

    scan_axis: int
    joints: tuple[Joint, ...]
    sighted_px: tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class PooledCall:
    axes: tuple[AxisCall, ...]
    scan_axes: tuple[ScanAxisCall, ...]
    rounds: int


@dataclass(frozen=True)
class _Axis:
    """A page axis' gaps and what the rounds need of them."""

    key: tuple[int, int]
    scan_axis: int
    gaps: tuple[Gaps, ...]
    weights: np.ndarray
    band_ids: np.ndarray
    noise: dict[int, float]
    drift: float
    centres: np.ndarray


def _drift_cells(gaps: list[Gaps]) -> float:
    """The axis' drift (the module doc): per plane, the spread over bands
    of one cell index's centre at each index enough bands read, in cells
    of the bands' median baseline; the largest plane's."""
    by_plane: dict[int, list[Gaps]] = defaultdict(list)
    for item in gaps:
        by_plane[item.series.plane].append(item)
    best = 0.0
    for members in by_plane.values():
        centres = np.stack([np.where(np.asarray(g.series.usable, bool),
                                     np.asarray(g.series.centre_px,
                                                np.float64), np.nan)
                            for g in members])
        enough = np.isfinite(centres).sum(axis=0) >= lines_.MIN_BANDS
        cell = np.concatenate([g.cell_px[np.isfinite(g.cell_px)]
                               for g in members])
        if not enough.any() or cell.size == 0:
            continue
        spread = (np.nanmax(centres[:, enough], axis=0)
                  - np.nanmin(centres[:, enough], axis=0))
        best = max(best, float(np.percentile(spread, DRIFT_PERCENTILE))
                   / float(np.median(cell)))
    return best


def _cell_positions(gaps: Gaps) -> np.ndarray:
    """Each cell's centre along the scan axis as its span sees it: the
    mean of its two gaps' midpoints."""
    out = np.full(gaps.mid_px.size + 1, np.nan)
    out[1:-1] = 0.5 * (gaps.mid_px[:-1] + gaps.mid_px[1:])
    return out


def _axis_of(key: tuple[int, int], members: list[Gaps]) -> _Axis:
    scan_axes = {g.series.scan_axis for g in members}
    if len(scan_axes) != 1:
        raise ValueError(f"page {key[0]} axis {key[1]}: its series run "
                         f"along scan axes {sorted(scan_axes)}, not one")
    noise = {plane: robust_sd(np.concatenate(
        [spans(g.deficit_dots) for g in members if g.series.plane == plane]))
        for plane in sorted({g.series.plane for g in members})}
    bands = sorted({g.series.band for g in members})
    weights = np.asarray([1.0 / noise[g.series.plane] ** 2
                          if np.isfinite(noise[g.series.plane])
                          and noise[g.series.plane] > 0 else 0.0
                          for g in members])
    return _Axis(key=key, scan_axis=scan_axes.pop(), gaps=tuple(members),
                 weights=weights,
                 band_ids=np.asarray([bands.index(g.series.band)
                                      for g in members], np.int64),
                 noise=noise, drift=_drift_cells(members),
                 centres=np.stack([_cell_positions(g) for g in members]))


def _joint_loads(gaps: Gaps, found: tuple[joints_.Peak, ...],
                 cell_px: float) -> np.ndarray:
    """The deficit the joints found put on one series' gaps."""
    track = joints_.track_of(gaps, gaps.deficit_dots)
    load = np.zeros(gaps.deficit_dots.size)
    for peak in found:
        load += joints_.joint_load(track, gaps.deficit_dots.size,
                                   peak.position_px, peak.size_dots, cell_px)
    return load


def pooled_call(series: list[BandSeries] | tuple[BandSeries, ...], k: int,
                cell_px: float) -> PooledCall:
    """The lines of every page axis and the joints of every scan axis of
    one capture's `series` (the module doc).  `cell_px` is the cell size
    in native px that the position pool's grid, its reach and the joints'
    apart distance are counted in."""
    if not series:
        return PooledCall((), (), 0)
    grouped: dict[tuple[int, int], list[Gaps]] = defaultdict(list)
    for item in series:
        grouped[item.page_axis].append(gaps_of(item, k))
    axes = {key: _axis_of(key, members)
            for key, members in sorted(grouped.items())}
    told = {key: axis.drift >= DRIFT_MIN_CELLS for key, axis in axes.items()}
    scan_axes = sorted({axis.scan_axis for axis in axes.values()})
    called: dict[tuple[int, int], tuple[lines_.Line, ...]] = {
        key: () for key in axes}
    found: dict[int, tuple[joints_.Peak, ...]] = {s: () for s in scan_axes}
    pools: dict[tuple[int, int], lines_.IndexPool] = {}
    positions: dict[int, joints_.PositionPool] = {}
    loads: dict[tuple[int, int], np.ndarray] = {}
    previous = None
    rounds = 0
    for rounds in range(1, MAX_ROUNDS + 1):
        for key, axis in axes.items():
            residual = [g.deficit_dots
                        - _joint_loads(g, found[axis.scan_axis], cell_px)
                        for g in axis.gaps]
            span_rows = np.stack([spans(row) for row in residual])
            pools[key] = lines_.index_pool(span_rows, axis.weights,
                                           axis.band_ids)
            called[key] = lines_.call_lines(
                pools[key], np.stack(residual), axis.centres, axis.weights,
                cell_px, k, told[key])
            loads[key] = lines_.line_loads(np.stack(residual), called[key])
        for scan_axis in scan_axes:
            members = [(axis, g) for axis in axes.values()
                       if axis.scan_axis == scan_axis for g in axis.gaps]
            tracks = [joints_.track_of(g, g.deficit_dots - load)
                      for axis in axes.values()
                      if axis.scan_axis == scan_axis
                      for g, load in zip(axis.gaps, loads[axis.key],
                                         strict=True)]
            weights = np.concatenate([axis.weights for axis in axes.values()
                                      if axis.scan_axis == scan_axis])
            band_ids = _scan_band_ids(members)
            on_told = np.asarray([told[axis.key] for axis, _g in members])
            positions[scan_axis] = joints_.position_pool(
                tracks, weights, band_ids, _grid(members, cell_px), cell_px)
            found[scan_axis] = joints_.find_joints(
                positions[scan_axis], tracks, weights, band_ids, on_told,
                cell_px)
        state = (tuple((key, tuple((line.index, line.dots, line.sign)
                                   for line in value))
                       for key, value in sorted(called.items())),
                 tuple((scan_axis, tuple(round(peak.position_px / cell_px
                                               / joints_.GRID_STEP_CELLS)
                                         for peak in value))
                       for scan_axis, value in sorted(found.items())))
        if state == previous:
            break
        previous = state
    return _result(axes, told, called, found, pools, positions, k, cell_px,
                   rounds)


def _scan_band_ids(members: list[tuple[_Axis, Gaps]]) -> np.ndarray:
    keys = sorted({g.series.band_key for _axis, g in members})
    return np.asarray([keys.index(g.series.band_key) for _axis, g in members],
                      np.int64)


def _grid(members: list[tuple[_Axis, Gaps]], cell_px: float) -> np.ndarray:
    mids = np.concatenate([g.mid_px[np.isfinite(g.mid_px)]
                           for _axis, g in members])
    if mids.size == 0:
        return np.zeros(0)
    step = joints_.GRID_STEP_CELLS * float(cell_px)
    return np.arange(float(mids.min()), float(mids.max()) + step, step)


def _cells_at(axes: dict[tuple[int, int], _Axis], scan_axis: int,
              position_px: float) -> tuple[tuple[int, int, int], ...]:
    """Where a scan position stands on each page axis that crosses it: the
    median over its series of the cell whose centre is nearest."""
    out = []
    for key, axis in axes.items():
        if axis.scan_axis != scan_axis:
            continue
        nearest = []
        for row in axis.centres:
            finite = np.flatnonzero(np.isfinite(row))
            if finite.size < 2 or not (row[finite].min() <= position_px
                                       <= row[finite].max()):
                continue
            nearest.append(int(finite[np.argmin(np.abs(row[finite]
                                                       - position_px))]))
        if nearest:
            out.append((key[0], key[1], int(np.median(nearest))))
    return tuple(out)


def _px_per_dot(axes: dict[tuple[int, int], _Axis], scan_axis: int,
                position_px: float, k: int, cell_px: float) -> float:
    """Native px a dot at a scan position: the median baseline of the
    gaps within a cell of it, over k; the given cell size where none is."""
    near = [g.cell_px[np.isfinite(g.cell_px)
                      & (np.abs(g.mid_px - position_px) <= float(cell_px))]
            for axis in axes.values() if axis.scan_axis == scan_axis
            for g in axis.gaps]
    values = np.concatenate(near) if near else np.zeros(0)
    return float(np.median(values) if values.size else cell_px) / float(k)


def _result(axes: dict[tuple[int, int], _Axis],
            told: dict[tuple[int, int], bool],
            called: dict[tuple[int, int], tuple[lines_.Line, ...]],
            found: dict[int, tuple[joints_.Peak, ...]],
            pools: dict[tuple[int, int], lines_.IndexPool],
            positions: dict[int, joints_.PositionPool], k: int,
            cell_px: float, rounds: int) -> PooledCall:
    scan_calls = []
    for scan_axis in sorted(found):
        out = []
        for peak in found[scan_axis]:
            px_per_dot = _px_per_dot(axes, scan_axis, peak.position_px, k,
                                     cell_px)
            out.append(Joint(scan_axis=scan_axis,
                             position_px=peak.position_px,
                             size_px=peak.size_dots * px_per_dot,
                             size_dots=peak.size_dots, se_dots=peak.se_dots,
                             se_px=peak.se_dots * px_per_dot,
                             bands=peak.bands, square=peak.square,
                             cells=_cells_at(axes, scan_axis,
                                             peak.position_px)))
        scan_calls.append(ScanAxisCall(
            scan_axis=scan_axis, joints=tuple(out),
            sighted_px=joints_.sighted_stretches(positions[scan_axis])))
    axis_calls = []
    for key, axis in axes.items():
        pool = pools[key]
        axis_calls.append(AxisCall(
            page=key[0], axis=key[1], scan_axis=axis.scan_axis,
            told=told[key], drift_cells=axis.drift, noise_dots=axis.noise,
            lines=called[key], state=lines_.states_of(pool, called[key]),
            mean_dots=pool.mean_dots, se_dots=pool.se_dots,
            bands=pool.bands))
    return PooledCall(tuple(axis_calls), tuple(scan_calls), rounds)
