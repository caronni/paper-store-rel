"""A band's reading as gaps against their own running baseline
(SAWTOOTH-TRUTH-2026-11-27 section 3.2).

A BAND SERIES is one plane's reading of one band of one page axis: the
centre of every cell row (or column) of the band, in native px along the
scan axis that page axis runs along, with whether it was read.  Its GAPS
are the distances between consecutive centres, each taken against the
band's own running baseline (the local cell size, a median over
`BASELINE_HALF_CELLS` gaps on each side, taken twice, the second time
without the gaps beside a line, `BASELINE_CUT_DOTS`), and a gap's DEFICIT
is how much shorter than the baseline it is, in dots of the format's k a
cell.  A cell that a dropped line thins by d dots moves its own centre
back by d/2 dots and every later centre by d, so it shortens the gap
before it and the gap after it by d/2 dots each; a repeated line lengthens
them.  A cell's SPAN is the sum of the deficits of its two gaps, the
centre after it less the centre before it against two baselines: d for a
line at the cell, d/2 at its two neighbours, and the cell's own centre,
which a thinned cell's narrow strip places worst, does not enter it.

A series is oriented by its own centres: the gaps are taken in the
direction the centres run, so a page turned on the scanner reads as one
that is not.

A BASELINE DISTURBED by a line or a joint: each moves two (a joint cut at
a cell's edge three) of the 2 `BASELINE_HALF_CELLS` + 1 gaps of the
window by half its size or less, and a median holds as long as fewer
than half the window's gaps are moved, which lines at the formats'
spacing never reach (a line every ten cells moves sixteen of 81); the
second median leaves them out as well.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

#: The running baseline's half window, in gaps: wide enough that the few
#: lines inside it (a line every 16 to 24 cells at the formats' k) leave
#: its median where the full cells put it, narrow enough to follow a
#: scan's cell size as it changes slowly along a band.
BASELINE_HALF_CELLS: int = 40
#: A gap further than this from the first median is left out of the
#: second, so that the half-dot gaps beside a line do not pull the
#: baseline toward them.
BASELINE_CUT_DOTS: float = 0.25


@dataclass(frozen=True)
class BandSeries:
    """One plane's reading of one band of one page axis.

    `axis` is the PAGE axis (0 the cell rows, a row line's band is a tile
    column; 1 the cell columns, a band a tile row), `band` the band's
    tile index across, `scan_axis` the scan axis the page axis runs along
    (0 scan rows y, 1 scan columns x).  `centre_px` holds the centre of
    every cell of the axis in native px along `scan_axis` (NaN where not
    read) and `usable` which of them were read well enough to use."""

    page: int
    axis: int
    band: int
    plane: int
    scan_axis: int
    centre_px: np.ndarray
    usable: np.ndarray

    @property
    def page_axis(self) -> tuple[int, int]:
        return (int(self.page), int(self.axis))

    @property
    def band_key(self) -> tuple[int, int, int]:
        return (int(self.page), int(self.axis), int(self.band))


@dataclass(frozen=True)
class Gaps:
    """A series' gaps: entry i is the gap between cells i and i + 1, its
    deficit in dots (NaN where either centre is unread), its baseline in
    px and its midpoint in native px along the scan axis."""

    series: BandSeries
    deficit_dots: np.ndarray
    cell_px: np.ndarray
    mid_px: np.ndarray


def running_median(values: np.ndarray, half: int) -> np.ndarray:
    """The median of the finite values within `half` entries on each side
    of every entry; NaN where none is finite."""
    values = np.asarray(values, np.float64)
    padded = np.concatenate([np.full(half, np.nan), values,
                             np.full(half, np.nan)])
    window = np.lib.stride_tricks.sliding_window_view(padded, 2 * half + 1)
    ordered = np.sort(window, axis=1)
    count = np.isfinite(window).sum(axis=1)
    low = np.clip((count - 1) // 2, 0, None)
    high = np.clip(count // 2, 0, None)
    pick = np.take_along_axis
    median = 0.5 * (pick(ordered, low[:, None], axis=1)[:, 0]
                    + pick(ordered, high[:, None], axis=1)[:, 0])
    return np.where(count > 0, median, np.nan)


def gaps_of(series: BandSeries, k: int) -> Gaps:
    """The series' gaps against its running baseline (the module doc)."""
    centres = np.where(np.asarray(series.usable, bool),
                       np.asarray(series.centre_px, np.float64), np.nan)
    raw = np.diff(centres)
    finite = np.isfinite(raw)
    direction = 1.0 if not finite.any() or np.median(raw[finite]) >= 0 \
        else -1.0
    gap = direction * raw
    first = running_median(gap, BASELINE_HALF_CELLS)
    with np.errstate(invalid="ignore"):
        near = np.abs(gap - first) <= BASELINE_CUT_DOTS * first / k
    baseline = running_median(np.where(near, gap, np.nan),
                              BASELINE_HALF_CELLS)
    with np.errstate(invalid="ignore", divide="ignore"):
        deficit = k * (baseline - gap) / baseline
    return Gaps(series=series, deficit_dots=deficit, cell_px=baseline,
                mid_px=0.5 * (centres[:-1] + centres[1:]))


def spans(deficit_dots: np.ndarray) -> np.ndarray:
    """Each cell's span: the deficits of its two gaps summed (the module
    doc); NaN at the first and last cell and where a gap is unread."""
    deficit = np.asarray(deficit_dots, np.float64)
    out = np.full(deficit.size + 1, np.nan)
    out[1:-1] = deficit[:-1] + deficit[1:]
    return out


def robust_sd(values: np.ndarray) -> float:
    """1.4826 times the median absolute deviation of the finite values
    from their median: the spread of the bulk, which the few lines and
    joints among the values do not move; NaN where none is finite."""
    finite = np.asarray(values, np.float64)
    finite = finite[np.isfinite(finite)]
    if finite.size == 0:
        return float("nan")
    return float(1.4826 * np.median(np.abs(finite - np.median(finite))))
