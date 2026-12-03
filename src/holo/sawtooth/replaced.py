"""Truth replaces blind where it sees (SAWTOOTH-TRUTH-2026-11-27 sections
3.4 and 3.9): one scan's file from its blind file (the detector's or the
operator's list), the bands its certified tiles were read in
(`certified.bands_of`) and the pooled call of its lines and joints
(`truth.pooled.pooled_call`): `seen_file`.

A page axis of the call runs along one scan axis: the file's `rows` holds
the lines along scan y, `cols` along scan x, so a page axis is written on
the file axis its scan axis names, and its joints likewise.  A band's
cells are placed by their measured END edges (`END`), each band and plane
on its own baseline.

END.  The END of a cell is its edge in scan order (the larger scan
coordinate).  Of a cell thinned by d of k dots it is its measured centre
plus (k - d)/2 dots, and the next cell's centre (the next in scan order)
less half that cell's own width (k/2 dots where no line stands on it); of a
cell fattened by d, centre plus (k + d)/2: the mean of the two where both
centres were read, the dot the band's own baseline gap (`truth.series.
gaps_of`) over k; the planes of a band pooled by their mean.

THE RULES, per scan, in order:
a. THE TRUTH'S LINES.  Every line the call holds is written in each region
   where at least one band read its cell: a polyline through that region's
   measured END edges of the cell, one point a band.  A printed line bows
   down a page (on page 7 of experiment 049 a column line by up to 15 px,
   each band's point within about a px of the lab's line), so a point is
   held to its neighbouring bands and never to one straight line: a point
   further than `POINT_HELD_CELLS` from the median of the points of the
   `NEIGHBOUR_BANDS` bands on each side of it is put on that median; the
   polyline is carried to the region's edges, as the format's contract
   asks, on the straight line through the nearest `CARRY_POINTS` points (a
   single band: along that tile's own locked grid).  Dots and sign as
   called.
b. THE SAME LINE.  A blind line whose median distance along the axis from a
   line the truth wrote in its region is within `SAME_LINE_CELLS` is that
   line, found at its cell or a cell off: it is removed.
c. NO LINE HERE.  A blind line is placed in each band whose cells it runs
   through: at the cell whose END is nearest, within half a cell (at a
   page's ends the band's grid carried on, `EDGE_BEYOND_CELLS`).  It is
   SEEN where at least `truth.lines.MIN_BANDS` bands place it.  A seen
   line that in most of its bands stands on an index the call holds
   sighted with no line is removed (a joint taken for a line wanders over
   indices band by band, each sighted with no line).  A line not seen, or
   on blind indices, stays as it is; so does a seen line most of whose
   bands place it on sighted indices without most of them being sighted
   with no line (some of them hold a line), its record saying so.
d. THE PAGE'S EDGE.  The first and the last index of a page axis are never
   a line.  A seen blind line that in most of its bands stands at the first
   or the last index, or up to `EDGE_BEYOND_CELLS` beyond it, is removed
   where the nearest inner index (the second, or the last but one) is
   sighted, and stays where it is blind.
e. A REGION NOTHING WAS READ ON keeps every entry of the blind file, and so
   does a region's axis no band of its scan axis read.
f. THE CELL SIZES.  On a region's axis the truth read, the device size is
   the median of the baselines of the gaps read in that region, and the
   mean cell is the file module's own formula on it and the axis's final
   lines (`sawtooth_file.mean_cell_px`); its verdict says how many of its
   indices are sighted.
g. THE JOINTS, per scan axis.  A blind joint at a sighted scan position
   (the call's sighted stretches), or within `JOINT_SAME_CELLS` of a joint
   the truth found, is replaced by the truth's joint there or by nothing; a
   blind joint at a blind position stays; every joint the truth found is
   written.  A line or joint told by its form on a page lying square to the
   scanner (`Line.square`, `Joint.square`) is written like any other, its
   record saying so.
h. THE NOTES: the blind source's own notes under their keys, and under
   "truth" the snapshot, the call's constants, the counts, per page axis
   and scan axis what is sighted, and one record per written line and per
   removed blind line, then per joint, each named by its content (region,
   axis, page, index, its scan position at the region's middle), never by
   its place in a list.  Every number finite.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from types import ModuleType

import numpy as np

from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.sawtooth_file import (AXES, AxisEntry, JointEntry,
                                             LineEntry, RegionEntry,
                                             SawtoothFile)

from . import convert
from .certified import Band
from .truth import joints as truth_joints
from .truth import lines as truth_lines
from .truth import pooled as truth_pooled
from .truth import series as truth_series
from .truth.series import BandSeries, gaps_of

#: Rule a: a band's point further than this, in cells, from the median of
#: its neighbours' points is put on that median, and the neighbours are the
#: `NEIGHBOUR_BANDS` bands on each side of it.
POINT_HELD_CELLS: float = 0.5
NEIGHBOUR_BANDS: int = 2
#: Rule a: a polyline is carried to its region's edges on the straight line
#: through this many of its points nearest each edge.
CARRY_POINTS: int = 5
#: Rule b: a blind line within this many cells of a truth line is that line.
SAME_LINE_CELLS: float = 1.5
#: Rules c and d: a band's grid is carried this many cells past a page's
#: first and last index.
EDGE_BEYOND_CELLS: int = 2
#: Rule g: a blind joint within this many cells of a truth joint is that
#: joint.
JOINT_SAME_CELLS: float = 1.0

#: What removed a blind line, and why one stayed.
SAME_LINE: str = "the same line"
NO_LINE_HERE: str = "no line here"
PAGE_EDGE: str = "the page's edge"
JOINT_SIGHTED: str = "a sighted position"
JOINT_THERE: str = "the truth's joint there"
NOT_SEEN: str = "not seen"
ON_BLIND: str = "on blind indices"
NOT_MOSTLY_NO_LINE: str = "on sighted indices, not most with no line"
EDGE_BLIND: str = "at the page's edge, its inside blind"
NOT_READ: str = "its region's axis not read"

#: The modules whose constants the call is made under (rule h).
CALL_MODULES: tuple[ModuleType, ...] = (truth_series, truth_lines,
                                        truth_joints, truth_pooled)


@dataclass(frozen=True)
class _Pooled:
    """One band of one page axis, its planes pooled: per cell its END (NaN
    unread), its cell size, its position across, its row's slope and the
    region that read it; the planes that read each cell; and per plane its
    gap baselines with the region each gap was read in (-1: two regions or
    unread)."""

    page: int
    axis: int
    band: int
    scan_axis: int
    end_px: np.ndarray
    cell_px: np.ndarray
    across_px: np.ndarray
    slope: np.ndarray
    region: np.ndarray
    planes: tuple[tuple[int, np.ndarray], ...]
    gaps: tuple[tuple[np.ndarray, np.ndarray], ...]


def _finite(value: float) -> float | None:
    number = float(value)
    return number if np.isfinite(number) else None


def _mean(stack: list[np.ndarray]) -> np.ndarray:
    """The mean over the finite values of each column; NaN where none."""
    values = np.stack(stack)
    finite = np.isfinite(values)
    count = finite.sum(axis=0)
    total = np.where(finite, values, 0.0).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(count > 0, total / np.maximum(count, 1), np.nan)


def _plane_end(band: Band, widths_dots: np.ndarray,
               k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One plane's END per cell (the module doc), its cell size per cell
    and its gap baselines."""
    centre = np.asarray(band.centre_px, np.float64)
    gaps = gaps_of(BandSeries(page=band.page, axis=band.axis, band=band.band,
                              plane=band.plane, scan_axis=band.scan_axis,
                              centre_px=centre, usable=np.isfinite(centre)),
                   k)
    baseline = np.asarray(gaps.cell_px, np.float64)
    diffs = np.diff(centre)
    read = np.isfinite(diffs)
    direction = 1 if not read.any() or np.median(diffs[read]) >= 0 else -1
    n = centre.size
    index = np.arange(n)
    after = index + direction
    gap = np.minimum(index, after)
    dot = np.full(n, np.nan)
    on = (gap >= 0) & (gap <= n - 2)
    dot[on] = baseline[gap[on]] / k
    held = baseline[np.isfinite(baseline)]
    dot = np.where(np.isfinite(dot), dot,
                   float(np.median(held)) / k if held.size else np.nan)
    inside = (after >= 0) & (after < n)
    next_centre = np.full(n, np.nan)
    next_centre[inside] = centre[after[inside]]
    next_width = np.full(n, float(k))
    next_width[inside] = widths_dots[after[inside]]
    own = centre + 0.5 * widths_dots * dot
    other = next_centre - 0.5 * next_width * dot
    end = np.where(np.isfinite(other), 0.5 * (own + other), own)
    return np.where(np.isfinite(centre), end, np.nan), k * dot, baseline


def pooled_bands(bands: Sequence[Band], widths: Mapping[tuple[int, int],
                                                         np.ndarray],
                 k: int) -> tuple[_Pooled, ...]:
    """The bands with their planes pooled (`_Pooled`), each cell's END
    taken with the widths in dots `widths` gives its page axis (k where no
    line stands)."""
    grouped: dict[tuple[int, int, int], list[Band]] = defaultdict(list)
    for band in bands:
        grouped[(int(band.page), int(band.axis), int(band.band))].append(band)
    out = []
    for (page, axis, number), members in sorted(grouped.items()):
        n = members[0].centre_px.size
        width = widths.get((page, axis), np.full(n, float(k)))
        ends, cells, planes, gaps = [], [], [], []
        for band in members:
            end, cell, baseline = _plane_end(band, width, k)
            ends.append(end)
            cells.append(cell)
            planes.append((int(band.plane), np.isfinite(end)))
            region = np.asarray(band.region, np.int64)
            same = (region[:-1] == region[1:]) & (region[:-1] >= 0)
            gaps.append((baseline, np.where(same, region[:-1], -1)))
        out.append(_Pooled(
            page=page, axis=axis, band=number,
            scan_axis=int(members[0].scan_axis), end_px=_mean(ends),
            cell_px=_mean(cells),
            across_px=_mean([np.asarray(b.across_px, np.float64)
                             for b in members]),
            slope=_mean([np.asarray(b.slope, np.float64) for b in members]),
            region=np.max(np.stack([np.asarray(b.region, np.int64)
                                    for b in members]), axis=0),
            planes=tuple(planes), gaps=tuple(gaps)))
    return tuple(out)


def widths_of(call: truth_pooled.PooledCall,
              n_cells: Mapping[tuple[int, int], int],
              k: int) -> dict[tuple[int, int], np.ndarray]:
    """Per page axis each cell's width in dots under the call's lines."""
    out = {}
    for found in call.axes:
        key = (int(found.page), int(found.axis))
        width = np.full(int(n_cells[key]), float(k))
        for line in found.lines:
            width[int(line.index)] = float(k - line.sign * line.dots)
        out[key] = width
    return out


# ---------------------------------------------------- rule a: the truth's lines
@dataclass(frozen=True)
class _Point:
    across: float
    end: float
    cell: float
    slope: float
    plane_ids: tuple[int, ...]


def _held(points: list[_Point]) -> tuple[np.ndarray, int]:
    """Rule a's points along, each held to its neighbours' median, and how
    many were moved."""
    ends = np.asarray([p.end for p in points])
    out = ends.copy()
    moved = 0
    for at, point in enumerate(points):
        near = np.r_[ends[max(0, at - NEIGHBOUR_BANDS):at],
                     ends[at + 1:at + 1 + NEIGHBOUR_BANDS]]
        if near.size == 0:
            continue
        middle = float(np.median(near))
        if abs(point.end - middle) > POINT_HELD_CELLS * point.cell:
            out[at] = middle
            moved += 1
    return out, moved


def _carried(across: np.ndarray, along: np.ndarray, at: float,
             slope: float) -> float:
    """The along position at `at` on the straight line through the given
    points; through one point (or several at one place) at `slope`."""
    if across.size == 1 or float(np.ptp(across)) == 0.0:
        return float(np.mean(along) + slope * (at - np.mean(across)))
    fitted, offset = np.polyfit(across, along, 1)
    return float(fitted * at + offset)


def truth_polyline(points: list[_Point], first: float,
                   last: float) -> tuple[np.ndarray, int]:
    """Rule a's polyline over [first, last] across through `points` (the
    module doc), read-only, and how many points were held to their
    neighbours."""
    points = sorted(points, key=lambda p: p.across)
    across = np.asarray([p.across for p in points])
    along, moved = _held(points)
    slope = float(np.mean([p.slope for p in points]))
    head = slice(0, min(CARRY_POINTS, len(points)))
    tail = slice(max(0, len(points) - CARRY_POINTS), len(points))
    inner = (across > first) & (across < last)
    out = np.vstack([[first, _carried(across[head], along[head], first,
                                      slope)],
                     np.column_stack([across[inner], along[inner]]),
                     [last, _carried(across[tail], along[tail], last,
                                     slope)]])
    out.setflags(write=False)
    return out, moved


def _line_points(pooled: Sequence[_Pooled], page: int, axis: int,
                 index: int) -> dict[int, list[_Point]]:
    """Per region the bands' points of one cell (rule a)."""
    out: dict[int, list[_Point]] = defaultdict(list)
    for band in pooled:
        if (band.page, band.axis) != (page, axis):
            continue
        region = int(band.region[index])
        end = float(band.end_px[index])
        if region < 0 or not np.isfinite(end):
            continue
        out[region].append(_Point(
            across=float(band.across_px[index]), end=end,
            cell=float(band.cell_px[index]),
            slope=float(np.nan_to_num(band.slope[index])),
            plane_ids=tuple(plane for plane, read in band.planes
                            if read[index])))
    return out


# ---------------------------------------------- rules c and d: a blind line
def _place(polyline: np.ndarray, band: _Pooled, region: int,
           n_cells: int) -> int | None:
    """Where a blind line stands in one band (rule c): the index whose END
    is nearest it among the cells this band read in `region`, within half
    a cell; past a page's first or last index the band's grid carried on
    up to `EDGE_BEYOND_CELLS`; None where the band does not read it."""
    mine = np.flatnonzero((band.region == region)
                          & np.isfinite(band.end_px))
    if mine.size == 0:
        return None
    along = convert.along_at(polyline, band.across_px[mine])
    offset = band.end_px[mine] - along
    at = int(np.argmin(np.abs(offset)))
    index, cell = int(mine[at]), float(band.cell_px[mine[at]])
    if not np.isfinite(cell) or cell <= 0:
        return None
    steps = int(np.round(-offset[at] / cell))
    if steps == 0:
        return index
    direction = 1 if mine.size < 2 or np.median(np.diff(
        band.end_px[mine])) >= 0 else -1
    placed = index + direction * steps
    if -EDGE_BEYOND_CELLS <= placed <= 0 or \
            n_cells - 1 <= placed <= n_cells - 1 + EDGE_BEYOND_CELLS:
        return placed
    return None


@dataclass(frozen=True)
class Placed:
    """A blind line placed in the bands that read it: per band (page, page
    axis, band) its index."""

    at: tuple[tuple[int, int, int, int], ...]

    @property
    def bands(self) -> int:
        return len({entry[:3] for entry in self.at})

    def where(self) -> tuple[int, int, int] | None:
        """The page, page axis and median index of its most read page
        axis; None where no band reads it."""
        if not self.at:
            return None
        axes = [entry[:2] for entry in self.at]
        page, axis = max(set(axes), key=lambda key: (axes.count(key), key))
        indices = [entry[3] for entry in self.at if entry[:2] == (page, axis)]
        return page, axis, int(np.median(indices))


def place_blind(polyline: np.ndarray, pooled: Sequence[_Pooled],
                scan_axis: int, region: int,
                n_cells: Mapping[tuple[int, int], int]) -> Placed:
    """A blind line of `region` on scan axis `scan_axis` placed in every
    band of that scan axis that reads it (`_place`)."""
    found = []
    for band in pooled:
        if band.scan_axis != scan_axis:
            continue
        index = _place(polyline, band, region,
                       int(n_cells[(band.page, band.axis)]))
        if index is not None:
            found.append((band.page, band.axis, band.band, index))
    return Placed(tuple(found))


def judge_blind(placed: Placed, states: Mapping[tuple[int, int], np.ndarray],
                ) -> tuple[bool, str]:
    """Rules c and d on a placed blind line: (removed, the rule or why it
    stays)."""
    if placed.bands < truth_lines.MIN_BANDS:
        return False, NOT_SEEN
    half = 0.5 * len(placed.at)
    first = sum(1 for p, a, _b, i in placed.at if i <= 0)
    last = sum(1 for p, a, _b, i in placed.at if i >= states[(p, a)].size - 1)
    for count, inner in ((first, 1), (last, -2)):
        if count > half:
            sighted = [states[(p, a)][inner] != truth_lines.STATE_BLIND
                       for p, a, _b, _i in placed.at]
            if sum(sighted) > 0.5 * len(sighted):
                return True, PAGE_EDGE
            return False, EDGE_BLIND
    none = sum(1 for p, a, _b, i in placed.at
               if 0 <= i < states[(p, a)].size
               and states[(p, a)][i] == truth_lines.STATE_NONE)
    if none > half:
        return True, NO_LINE_HERE
    blind = sum(1 for p, a, _b, i in placed.at
                if not 0 <= i < states[(p, a)].size
                or states[(p, a)][i] == truth_lines.STATE_BLIND)
    return False, ON_BLIND if blind > half else NOT_MOSTLY_NO_LINE


def _distance(left: np.ndarray, right: np.ndarray, first: float,
              last: float) -> float:
    """Rule b: the median distance along between two polylines over the
    stretch both cover."""
    cross = np.unique(np.r_[left[:, 0], right[:, 0]])
    lo = max(first, float(left[:, 0].min()), float(right[:, 0].min()))
    hi = min(last, float(left[:, 0].max()), float(right[:, 0].max()))
    cross = cross[(cross >= lo) & (cross <= hi)]
    if cross.size == 0:
        return float("inf")
    return float(np.median(np.abs(convert.along_at(left, cross)
                                  - convert.along_at(right, cross))))


# ------------------------------------------------------------------ the file
@dataclass(frozen=True)
class Seen:
    """What one scan's certified tiles gave: the call, the bands they were
    read in, the page's cells (rows, columns), the snapshot (its name and
    sha256) and the reading's counts, JSON-ready."""

    call: truth_pooled.PooledCall
    bands: tuple[Band, ...]
    page_cells_yx: tuple[int, int]
    snapshot: Mapping[str, str]
    counts: Mapping[str, object]


@dataclass(frozen=True)
class Tally:
    """Per file axis the lines written from the truth, kept from the blind
    source and removed; per scan axis the joints likewise."""

    lines: Mapping[str, Mapping[str, int]]
    joints: Mapping[str, Mapping[str, int]]


def _at_middle(polyline: np.ndarray, first: float, last: float) -> float:
    return float(convert.along_at(polyline, np.asarray([0.5 * (first
                                                               + last)]))[0])


def _stretches(mask: np.ndarray) -> list[list[int]]:
    """The runs of True in `mask` as [first, last] index pairs."""
    edges = np.flatnonzero(np.diff(np.r_[0, np.asarray(mask, np.int8), 0]))
    return [[int(a), int(b) - 1] for a, b in zip(edges[::2], edges[1::2])]


def _constants() -> dict[str, dict[str, float | int]]:
    """The call's constants and this module's (rule h), by module."""
    def of(module: ModuleType) -> dict[str, float | int]:
        return {name: value for name, value in sorted(vars(module).items())
                if name.isupper() and not name.startswith("STATE_")
                and isinstance(value, (int, float))
                and not isinstance(value, bool)}
    held = {module.__name__.rsplit(".", 1)[-1]: of(module)
            for module in CALL_MODULES}
    held["replaced"] = of(sys.modules[__name__])
    return held


@dataclass
class _Axis:
    """One region's axis as it is built: its entry, its records and its
    counts."""

    entry: AxisEntry
    records: list[dict]
    truth: int = 0
    kept: int = 0
    removed: int = 0


def _region_axis(region: RegionEntry, name: str, blind: SawtoothFile,
                 pooled: Sequence[_Pooled], call: truth_pooled.PooledCall,
                 states: Mapping[tuple[int, int], np.ndarray],
                 k: int) -> _Axis:
    """Rules a to f on one region's axis."""
    scan_axis = AXES.index(name)
    index = int(region.index)
    entry = getattr(region, name)
    first, last = convert.cross_span(region, name, blind.capture.shape_px)
    mine = [band for band in pooled if band.scan_axis == scan_axis
            and bool((band.region == index).any())]
    if not mine:
        records = [{"source": "blind", "region": index, "axis": name,
                    "page": None, "index": None,
                    "at_px": _at_middle(line.polyline, first, last),
                    "dots": int(line.dots), "sign": int(line.sign),
                    "kept": NOT_READ} for line in entry.lines]
        return _Axis(entry, records, kept=len(entry.lines))
    n_cells = {key: value.size for key, value in states.items()}
    records: list[dict] = []
    written: list[tuple[LineEntry, int]] = []
    for found in call.axes:
        if found.scan_axis != scan_axis:
            continue
        for line in found.lines:
            points = _line_points(mine, found.page, found.axis,
                                  int(line.index)).get(index)
            if not points:
                continue
            polyline, held = truth_polyline(points, first, last)
            written.append((LineEntry(polyline=polyline, dots=int(line.dots),
                                      sign=int(line.sign)),
                            int(line.index)))
            records.append({
                "source": "truth", "region": index, "axis": name,
                "page": int(found.page), "index": int(line.index),
                "at_px": _at_middle(polyline, first, last),
                "dots": int(line.dots), "sign": int(line.sign),
                "bands": int(line.bands), "points": len(points),
                "held_to_neighbours": int(held),
                "planes": sorted({plane for point in points
                                  for plane in point.plane_ids}),
                "mean_dots": _finite(line.mean_dots),
                "se_dots": _finite(line.se_dots),
                "square": bool(line.square)})
    device = _device_px(mine, index)
    cell = device if device is not None else float(
        entry.device_px or blind.declared.cell_px)
    kept: list[LineEntry] = []
    removed = 0
    for line in entry.lines:
        placed = place_blind(line.polyline, mine, scan_axis, index, n_cells)
        where = placed.where()
        record = {"source": "blind", "region": index, "axis": name,
                  "page": None if where is None else where[0],
                  "index": None if where is None else where[2],
                  "at_px": _at_middle(line.polyline, first, last),
                  "dots": int(line.dots), "sign": int(line.sign),
                  "bands": placed.bands}
        same = [(distance, at) for distance, at in (
            (_distance(line.polyline, truth.polyline, first, last), at)
            for truth, at in written) if distance <= SAME_LINE_CELLS * cell]
        if same:
            record.update(removed=SAME_LINE, same_as_index=min(same)[1])
            removed += 1
        else:
            gone, why = judge_blind(placed, states)
            if gone:
                record["removed"] = why
                removed += 1
            else:
                record["kept"] = why
                kept.append(line)
        records.append(record)
    lines = sorted([line for line, _at in written] + kept,
                   key=lambda line: _at_middle(line.polyline, first, last))
    device_px = device if device is not None else entry.device_px
    verdict = "; ".join(part for part in (entry.verdict, _sighted_words(
        mine, index, states)) if part)
    new = AxisEntry(
        measured=True, reason="", verdict=verdict, device_px=device_px,
        cell_px=(sawtooth_file.mean_cell_px(
            float(device_px if device_px is not None
                  else blind.declared.cell_px), lines, k,
            convert.along_extent_px(region, name)) if lines else None),
        lines=tuple(lines))
    return _Axis(new, records, truth=len(written), kept=len(kept),
                 removed=removed)


def _device_px(mine: Sequence[_Pooled], region: int) -> float | None:
    """Rule f: the median baseline of the gaps read in `region`."""
    values = [baseline[(gap_region == region) & np.isfinite(baseline)]
              for band in mine for baseline, gap_region in band.gaps]
    held = np.concatenate(values) if values else np.zeros(0)
    return float(np.median(held)) if held.size else None


def _sighted_words(mine: Sequence[_Pooled], region: int,
                   states: Mapping[tuple[int, int], np.ndarray]) -> str:
    """Rule f's verdict: per page axis read in `region`, how many of the
    indices read there are sighted."""
    read: dict[tuple[int, int], set[int]] = defaultdict(set)
    for band in mine:
        read[(band.page, band.axis)].update(
            int(i) for i in np.flatnonzero((band.region == region)
                                           & np.isfinite(band.end_px)))
    words = []
    for (page, axis), indices in sorted(read.items()):
        state = states[(page, axis)]
        sighted = sum(1 for i in indices if state[i] != truth_lines.STATE_BLIND)
        words.append(f"truth: page {page} {AXES[axis]} {sighted} of "
                     f"{len(indices)} cell indices read here sighted")
    return "; ".join(words)


def _joints(blind: SawtoothFile, call: truth_pooled.PooledCall,
            cell_px: float) -> tuple[dict[str, tuple[JointEntry, ...]],
                                     list[dict], dict[str, dict[str, int]]]:
    """Rule g on every scan axis: the joints, their records and counts."""
    scans = {int(scan.scan_axis): scan for scan in call.scan_axes}
    out, records, counts = {}, [], {}
    for scan_axis, name in enumerate(AXES):
        standing = getattr(blind, f"joints_{name}")
        scan = scans.get(scan_axis)
        found = () if scan is None else scan.joints
        stretches = () if scan is None else scan.sighted_px
        written = [JointEntry(float(joint.position_px), float(joint.size_px))
                   for joint in found]
        for joint in found:
            records.append({
                "source": "truth", "scan_axis": name,
                "position_px": float(joint.position_px),
                "size_px": float(joint.size_px),
                "size_dots": _finite(joint.size_dots),
                "se_px": _finite(joint.se_px), "bands": int(joint.bands),
                "square": bool(joint.square),
                "cells": [[int(p), AXES[int(a)], int(i)]
                          for p, a, i in joint.cells]})
        kept = removed = 0
        for joint in standing:
            at = float(joint.position_px)
            record = {"source": "blind", "scan_axis": name,
                      "position_px": at, "size_px": float(joint.size_px)}
            if any(abs(at - float(j.position_px)) <= JOINT_SAME_CELLS
                   * cell_px for j in found):
                record["removed"] = JOINT_THERE
                removed += 1
            elif any(lo <= at <= hi for lo, hi in stretches):
                record["removed"] = JOINT_SIGHTED
                removed += 1
            else:
                record["kept"] = "a blind position"
                written.append(joint)
                kept += 1
            records.append(record)
        out[name] = tuple(sorted(written, key=lambda j: j.position_px))
        counts[name] = {"truth": len(found), "blind": kept,
                        "removed": removed}
    return out, records, counts


def _page_axes(call: truth_pooled.PooledCall) -> list[dict]:
    out = []
    for found in call.axes:
        state = np.asarray(found.state)
        out.append({
            "page": int(found.page), "axis": AXES[int(found.axis)],
            "scan_axis": AXES[int(found.scan_axis)], "told": bool(found.told),
            "drift_cells": _finite(found.drift_cells),
            "noise_dots": {str(plane): _finite(value)
                           for plane, value in sorted(found.noise_dots.items())},
            "lines": len(found.lines),
            "sighted": int((state != truth_lines.STATE_BLIND).sum()),
            "blind": int((state == truth_lines.STATE_BLIND).sum()),
            "sighted_stretches": _stretches(state != truth_lines.STATE_BLIND)})
    return out


def _record_key(record: dict) -> tuple:
    return (str(record.get("region", "")), str(record.get("axis", "")),
            str(record.get("scan_axis", "")),
            float(record.get("at_px", record.get("position_px", 0.0))),
            str(record["source"]))


def seen_file(blind: SawtoothFile, seen: Seen,
              k: int) -> tuple[SawtoothFile, Tally]:
    """The scan's file (the module doc's rules a to h) and its counts."""
    call = seen.call
    states = {(int(found.page), int(found.axis)): np.asarray(found.state)
              for found in call.axes}
    n_cells = {key: state.size for key, state in states.items()}
    pooled = pooled_bands(seen.bands, widths_of(call, n_cells, k), k)
    regions, line_records = [], []
    lines = {name: {"truth": 0, "blind": 0, "removed": 0} for name in AXES}
    for region in blind.regions:
        axes = {}
        for name in AXES:
            built = _region_axis(region, name, blind, pooled, call, states, k)
            axes[name] = built.entry
            line_records.extend(built.records)
            for key, value in (("truth", built.truth), ("blind", built.kept),
                               ("removed", built.removed)):
                lines[name][key] += value
        regions.append(replace(region, rows=axes["rows"], cols=axes["cols"]))
    joints, joint_records, joint_counts = _joints(
        blind, call, float(blind.declared.cell_px))
    notes = dict(blind.notes)
    notes["truth"] = {
        "snapshot": dict(seen.snapshot), "constants": _constants(),
        "counts": dict(seen.counts), "rounds": int(call.rounds),
        "page_axes": _page_axes(call),
        "scan_axes": [{"scan_axis": AXES[int(scan.scan_axis)],
                       "sighted_px": [[float(lo), float(hi)]
                                      for lo, hi in scan.sighted_px]}
                      for scan in call.scan_axes],
        "lines": sorted(line_records, key=_record_key),
        "joints": sorted(joint_records, key=_record_key)}
    file = replace(blind, regions=tuple(regions), joints_rows=joints["rows"],
                   joints_cols=joints["cols"], notes=notes)
    return file, Tally(lines=lines, joints=joint_counts)
