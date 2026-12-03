"""Dropped and repeated lines, pooled by cell index before they are called
(SAWTOOTH-TRUTH-2026-11-27 sections 3.2 and 3.3).

A dropped line is the print's, the same cell index in every band and every
plane, so the spans of a cell index (`series.spans`) are pooled over every
band and plane that reads it, each plane weighted by its own measured
noise: a mean in dots, its standard error and the number of bands
(`index_pool`).  A cell index is SIGHTED where at least `MIN_BANDS` bands
read it and its two neighbours, and one dot would stand `Z_SIGHT`
standard errors out; elsewhere it is BLIND.  The first and the last index
of an axis have one neighbour each, so they are never sighted and never a
line.

THE CALL (`call_lines`), largest pooled mean first.  At a sighted index a
candidate stands where the mean is nearer a whole number of dots d (at
most k - 1, at least 1) than zero and `Z_CALL` standard errors from zero;
a line's dots are |d|, its sign the deficit's (+1 dropped, -1 repeated).
A line's neighbours read what it puts on the gap each shares with it, so
a candidate whose neighbour is a candidate too, and holds a deficit on
its other gap as well, is read as two lines side by side, each its own
share of the two spans (`_own`); once a line is called it is taken out of
every band's two gaps (`line_loads`) before the next is looked at.  A
band shares a line between its two gaps as it reads them: the thinned
cell's own centre, which sets the split, is read up to a quarter cell off
by its narrow strip (test_truth_reading), one way in one band and the
other way in the next, so each band's split is its own.

TOLD BY PLACE OR BY FORM.  A scanner joint stands at one scan position, so
on a page that is not square to the scanner its cell index changes from
band to band, and pooled by index it can read more than half a dot where
some bands meet it.  On a TOLD axis (`pooled`) the candidate's bands' gap
deficits around it are fitted held to the index and held to the best scan
position near it (`locked`, `locking`): the index fit explaining more by
`Z_CALL` squared in chi-square makes it a line, the position fit
explaining more by as much leaves it to the joints.  Where neither fit
wins (the bands that read it lie within a cell of one another, so the two
fits are one) and on an UNTOLD axis, where the page lies so square that a
joint sits on one cell index in every band, a line is told by its form: a
candidate whose own share is a whole number of dots (`is_whole`) is a
line, and its record says it was told so (`Line.square`); any other is
left to the joints.  A JOINT ON A LINE: where the fit of both at once
explains more than the better fit alone by `Z_CALL` squared and the
index's share in it is a whole number of dots, the line is called at that
share and the joint is left for the joints, both where the position fit
refused the candidate and where the index fit called it at a size that
is not whole.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import locking

#: A cell index (or scan position) read by fewer bands is not read: with
#: two, one tile's lock read a dot off moves the pooled mean half a dot,
#: the call's own threshold; with three a third.
MIN_BANDS: int = 3
#: One dot must stand this many standard errors out at a sighted index, so
#: that a one-dot line there clears `Z_CALL` with three standard errors
#: to spare and a sighted index with no call can be said to hold none.
Z_SIGHT: float = 8.0
#: A line, and a joint, stands this many standard errors from zero: over
#: the few thousand indices and positions of a page's two axes the noise
#: alone reaches it far less than once a page.
Z_CALL: float = 5.0
#: A line's pooled deficit reads within this of its whole dots: it differs
#: from them by what the reading's bias leaves on the two centres of its
#: span, which bands that share one px phase (a square page) do not
#: average out, within a tenth of a dot on the synthetic tile
#: (test_truth_reading); half as much again is allowed.  A deficit told by
#: its form that stands further from every whole number is a joint, and a
#: joint this near a whole number is written as a line, which maps cells
#: to pixels within this of how the joint does.
WHOLE_TOL_DOTS: float = 0.15
#: Standard errors a pooled mean may stand beyond `WHOLE_TOL_DOTS` and
#: still read as whole: a mean from few bands is not clearly off a whole
#: number because its noise puts it there.
WHOLE_Z: float = 2.0
#: A candidate's neighbour is a line of its own where its gap away from
#: the candidate holds at least this, in dots: half of the half dot a
#: one-dot line puts on each of its gaps; a lone line's neighbour holds
#: there only the noise of a full gap.
PAIR_OUTER_DOTS: float = 0.25

STATE_BLIND: int = 0
STATE_NONE: int = 1
STATE_LINE: int = 2


@dataclass(frozen=True)
class Line:
    """A called line: its cell index, dots and sign (+1 dropped, -1
    repeated), the pooled mean in dots (signed, the neighbours' lines
    taken out), its standard error, the bands that read it, and whether
    it was told from a joint by its form rather than by where it stands
    (`square`: the page, or its bands at this index, lay square to the
    scanner there)."""

    index: int
    dots: int
    sign: int
    mean_dots: float
    se_dots: float
    bands: int
    square: bool


@dataclass(frozen=True)
class IndexPool:
    """The pooled spans of one page axis, per cell index: the weighted
    mean in dots, its standard error, the distinct bands that read it,
    and which indices are sighted."""

    mean_dots: np.ndarray
    se_dots: np.ndarray
    bands: np.ndarray
    sighted: np.ndarray


def index_pool(span_rows: np.ndarray, weights: np.ndarray,
               band_ids: np.ndarray) -> IndexPool:
    """`span_rows` (series x cells) pooled per index, each series weighted
    by `weights` (one over its plane's noise squared); `band_ids` names
    each series' band, so several planes of one band count once."""
    spans = np.asarray(span_rows, np.float64)
    finite = np.isfinite(spans)
    weight = np.where(finite, np.asarray(weights, np.float64)[:, None], 0.0)
    total = weight.sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(total > 0,
                        (weight * np.where(finite, spans, 0.0)).sum(axis=0)
                        / total, np.nan)
        se = np.where(total > 0, 1.0 / np.sqrt(total), np.inf)
    ids = np.asarray(band_ids, np.int64)
    read = np.zeros((int(ids.max()) + 1 if ids.size else 0, spans.shape[1]),
                    bool)
    np.logical_or.at(read, ids, finite)
    bands = read.sum(axis=0)
    neighbours = np.zeros_like(bands)
    neighbours[1:-1] = np.minimum(bands[:-2], bands[2:])
    sighted = ((bands >= MIN_BANDS) & (neighbours >= MIN_BANDS)
               & (se <= 1.0 / Z_SIGHT))
    return IndexPool(mean, se, bands, sighted)


def whole_dots(mean_dots: float, k: int) -> int:
    """The whole number of dots nearest a pooled mean, signed, held to 1
    to k - 1 in size (a cell keeps at least one of its k dots)."""
    size = min(max(int(np.round(abs(mean_dots))), 1), max(int(k) - 1, 1))
    return size if mean_dots >= 0 else -size


def is_whole(mean_dots: float, se_dots: float, k: int) -> bool:
    """A pooled mean reads as a whole number of dots (`WHOLE_TOL_DOTS`,
    `WHOLE_Z`)."""
    nearest = whole_dots(mean_dots, k)
    return abs(mean_dots - nearest) <= WHOLE_TOL_DOTS + WHOLE_Z * se_dots


@dataclass(frozen=True)
class Locking:
    """What the fits of a candidate at a cell index explain of its bands'
    gap deficits (`locking`), in chi-square: held to the index, held to
    the best scan position near it, and both at once (the best such
    position), with the index deficit's size in the fit of both."""

    by_index: float
    by_position: float
    together: float
    index_dots: float


def locked(deficit_rows: np.ndarray, centre_rows: np.ndarray,
           weights: np.ndarray, index: int, cell_px: float) -> Locking:
    """The candidate at cell `index` fitted held to the index, held to the
    best scan position near the bands' cells there, and both at once."""
    middles = np.full(len(deficit_rows), int(index))
    windows = locking.windows_around(deficit_rows, centre_rows, weights,
                                     middles)
    around = float(np.nanmedian(np.asarray(centre_rows, np.float64)[:, index]))
    _position, by_position = locking.best_by_position(windows, around, cell_px)
    step = locking.LOCK_STEP_CELLS * float(cell_px)
    reach = locking.LOCK_REACH_CELLS * float(cell_px)
    grid = np.arange(around - reach, around + reach + 1e-9, step)
    together, size = locking.explained_together(windows, int(index), grid,
                                                cell_px)
    best = int(np.argmax(together))
    return Locking(by_index=locking.explained_by_index(windows, int(index)),
                   by_position=by_position, together=float(together[best]),
                   index_dots=float(size[best]))


def _pooled(rows: np.ndarray, weights: np.ndarray) -> float:
    """One column of residual deficits (series) pooled by weight; zero
    where none is read."""
    finite = np.isfinite(rows)
    total = float(weights[finite].sum())
    return float((weights[finite] * rows[finite]).sum()) / total \
        if total > 0 else 0.0


def _own(work: np.ndarray, large: np.ndarray, index: int,
         gap: np.ndarray) -> tuple[float, bool]:
    """A candidate's own share of its span, and whether it is read beside
    a line: its span where no neighbour is a line of its own; where one is
    (its span a candidate's size too, `large`, and its other gap holding
    `PAIR_OUTER_DOTS`), the two read as lines side by side, each span its
    own line and half the other's, solved for this one.  `gap` holds the
    pooled residual deficit of every gap."""
    value = float(work[index])
    beside = []
    for neighbour, outer in ((index - 1, index - 2), (index + 1, index + 1)):
        if (0 <= neighbour < work.size and 0 <= outer < gap.size
                and large[neighbour] and abs(gap[outer]) >= PAIR_OUTER_DOTS):
            beside.append(neighbour)
    if not beside:
        return value, False
    other = float(work[max(beside, key=lambda n: abs(work[n]))])
    return (4.0 * value - 2.0 * other) / 3.0, True


def split_load(rows: np.ndarray, index: int, size: float,
               even: bool) -> tuple[np.ndarray, np.ndarray]:
    """A line's load on the two gaps of its cell in every series of
    `rows` (series x gaps): its size shared as each series reads the two
    gaps (the module doc), held to the line's own sign and size; evenly
    where the series reads them under half the size between them, or
    where `even` (a line beside it shares one of the gaps)."""
    left, right = rows[:, index - 1], rows[:, index]
    share = np.full(rows.shape[0], 0.5)
    if not even:
        total = left + right
        with np.errstate(invalid="ignore", divide="ignore"):
            own = left / total
        good = np.isfinite(own) & (np.abs(total) > 0.5 * abs(size))
        share = np.where(good, np.clip(own, 0.0, 1.0), 0.5)
    return size * share, size * (1.0 - share)


def line_loads(deficit_rows: np.ndarray,
               lines: tuple[Line, ...]) -> np.ndarray:
    """What the called `lines` put on every series' gaps (`split_load`),
    each its whole dots, so that what a joint beside a line adds to the
    line's mean is left for the joint."""
    rows = np.asarray(deficit_rows, np.float64)
    load = np.zeros(rows.shape)
    at = {line.index for line in lines}
    for line in lines:
        even = line.index - 1 in at or line.index + 1 in at
        left, right = split_load(rows, line.index,
                                 float(line.sign * line.dots), even)
        load[:, line.index - 1] += left
        load[:, line.index] += right
    return load


def call_lines(pool: IndexPool, deficit_rows: np.ndarray,
               centre_rows: np.ndarray, weights: np.ndarray, cell_px: float,
               k: int, told: bool) -> tuple[Line, ...]:
    """The lines of one page axis (the module doc).  `deficit_rows`
    (series x gaps) are the series' residual gap deficits, `centre_rows`
    (series x cells) their cells' centres along the scan axis, `weights`
    per series, `told` whether the axis can tell a line from a joint by
    where it stands."""
    deficits = np.array(deficit_rows, np.float64)
    centres = np.asarray(centre_rows, np.float64)
    weight = np.asarray(weights, np.float64)
    work = np.where(np.isfinite(pool.mean_dots), pool.mean_dots, 0.0)
    gap = np.asarray([_pooled(deficits[:, j], weight)
                      for j in range(deficits.shape[1])])
    decided = ~pool.sighted.copy()
    amplitude: dict[int, float] = {}
    shared: dict[int, float] = {}
    square: set[int] = set()
    while True:
        large = (pool.sighted & (np.abs(work) > 0.5)
                 & (np.abs(work) >= Z_CALL * pool.se_dots))
        open_ = large & ~decided
        if not open_.any():
            break
        index = int(np.argmax(np.where(open_, np.abs(work), -1.0)))
        decided[index] = True
        value, paired = _own(work, large, index, gap)
        if abs(value) <= 0.5:
            continue
        se = float(pool.se_dots[index])
        whole = is_whole(value, se, k)
        margin = 0.0
        if told:
            reading = (np.isfinite(deficits[:, index - 1])
                       & np.isfinite(deficits[:, index]))
            fits = locked(deficits[reading], centres[reading],
                          weight[reading], index, cell_px)
            margin = fits.by_index - fits.by_position
        if told and margin >= Z_CALL ** 2:
            if (not whole and fits.together - fits.by_index >= Z_CALL ** 2
                    and abs(fits.index_dots) > 0.5
                    and is_whole(fits.index_dots, se, k)):
                value = fits.index_dots
                shared[index] = value
            amplitude[index] = value
        elif whole and margin > -Z_CALL ** 2:
            amplitude[index] = value
            square.add(index)
        elif (told and fits.together - fits.by_position >= Z_CALL ** 2
              and abs(fits.index_dots) > 0.5
              and is_whole(fits.index_dots, se, k)):
            value = fits.index_dots
            amplitude[index] = value
            shared[index] = value
        else:
            continue
        even = paired or index - 1 in amplitude or index + 1 in amplitude
        left, right = split_load(deficits, index, value, even)
        deficits[:, index - 1] -= left
        deficits[:, index] -= right
        for j in (index - 1, index):
            gap[j] = _pooled(deficits[:, j], weight)
        for j in (index - 1, index, index + 1):
            if 0 < j < work.size - 1:
                work[j] = gap[j - 1] + gap[j]
        work[index] = 0.0
    return _lines_of(pool, amplitude, k, shared, square)


def _lines_of(pool: IndexPool, amplitude: dict[int, float], k: int,
              shared: dict[int, float], square: set[int]) -> tuple[Line, ...]:
    """The called lines with each mean less half of any called neighbour's,
    settled over a few passes (two lines one cell apart share a gap); a
    line on which a joint stands keeps its share of the fit of both
    (`shared`)."""
    called = dict(amplitude)
    for _ in range(4):
        called = {index: shared[index] if index in shared
                  else float(pool.mean_dots[index])
                  - 0.5 * (called.get(index - 1, 0.0)
                           + called.get(index + 1, 0.0))
                  for index in called}
    out = []
    for index in sorted(called):
        dots = whole_dots(called[index], k)
        out.append(Line(index=index, dots=abs(dots),
                        sign=1 if dots > 0 else -1,
                        mean_dots=float(called[index]),
                        se_dots=float(pool.se_dots[index]),
                        bands=int(pool.bands[index]),
                        square=index in square))
    return tuple(out)


def states_of(pool: IndexPool, lines: tuple[Line, ...]) -> np.ndarray:
    """Each cell index's state: a line, sighted with none, or blind."""
    state = np.where(pool.sighted, STATE_NONE, STATE_BLIND).astype(np.int8)
    for line in lines:
        state[line.index] = STATE_LINE
    return state
