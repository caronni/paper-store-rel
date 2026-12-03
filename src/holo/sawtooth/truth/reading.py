"""The reading of one certified tile and plane (SAWTOOTH-TRUTH-2026-11-27
section 3.1): `read_tile`.

GIVEN the scan's native planes, the tile's known cells of the planes read
(a value per cell, NaN where the cell is unknown), the channels each of
them is read in (`channels_of`: R for C, G for M, B for Y, the mean of
the channels for K), the tile's first page cell and a start grid over it
(a 2 x 3 affine from page cells, counted by their edges, to native px by
centre: `start_grid`, from the placement that owns the tile,
`tile_owners`), the reading is the lab's tile lock (experiments/049-stage5-
cmy8-dropped-lines/reinsert/reinsert_lines.py, `lock_tile`) with the three
changes that let it read unknown cells (measure/e049_truth_lines/
finder.py, `lock_tile_known`) and a fourth:

1. the known cells, rendered into the scan's px, are placed on the
   scan's density by one shift over the tile and its margin; the plane
   mean of a normalised correlation is taken over the planes that hold
   known cells there;
2. a local affine is fitted to 4 x 4 blocks of the tile, each placed by
   its own shift, a block skipped where more than half its px hold no
   known cell on any plane, until it moves no more;
3. the tile's score is the mean over the planes with known cells of the
   correlation of the scan's density with the render; then every cell
   row and every cell column, rendered alone across the tile, is placed
   by its own shift, its correlation normalised over each plane's own
   known px;
4. every render gives a px the area mean of the cells its footprint
   covers, where the lab's gives it the one cell its centre falls in: a
   cell rendered so has a whole number of px, its centroid up to half a px
   from the cell's centre, and the strip placed by it carries that much
   of the px grid's phase into its centre, which bands that share the
   phase (a square page) do not average out.

Only the tile's own known cells are rendered, where the lab rendered the
page's whole truth into the tile's margin as well: a neighbouring tile's
cells are known only where it is certified too, and the strips and blocks
are placed on the tile's own cells either way.

THE RESULT, per page axis: the centre of every cell row (or column) of
the tile at the tile's middle across, in native px along the scan axis
that page axis runs along (the larger of its affine column), the peak of
its correlation, and whether it is usable (a good tile and a peak of at
least `STRIP_NCC_MIN`).  Unknown cells weigh nothing and are left out of
every template mean.  Every length is in cells of the start grid's pitch
(the lab's px at its 7.844 px a cell, rounded to the nearest cell
fraction), so no number of one page, printer or scanner is held here.

The reading is one plain function of its arguments: a caller maps it
over tiles and planes on a pool of its own.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.lib.page_map import CellFrame, pitch_of
from holo.receiver.plugins import fields_collect

from .series import BandSeries

#: How far, in cells, the tile's first shift is looked for around the
#: start grid (the lab's 40 px margin less 4).
SEARCH_MARGIN_CELLS: float = 5.0
#: Blocks per tile side for the local affine (16 x 16 cells each).
BLOCKS_PER_SIDE: int = 4
#: A block's crop margin and its shift's reach, in cells (the lab's 8 and
#: 5 px).
BLOCK_MARGIN_CELLS: float = 1.0
BLOCK_SEARCH_CELLS: float = 0.625
#: A block placed further than this from the affine through the others
#: is left out of it, in cells (the lab's 1.5 px).
BLOCK_OUTLIER_CELLS: float = 0.1875
#: A block whose peak is under this share of the median block peak is not
#: used, and fewer than `MIN_BLOCKS` used blocks leave the affine as it
#: is: a block on white paper places nothing.
BLOCK_KEEP: float = 0.3
MIN_BLOCKS: int = 6
#: Rounds of the block fit, and the step under which it has settled, in
#: cells (the lab's 0.01 px).
LOCK_ROUNDS: int = 6
CONVERGED_CELLS: float = 0.00125
#: A block fit whose 2 x 2 moves by more than this share of the start
#: grid's is a wrong lock and is not taken.
PITCH_CHANGE_MAX: float = 0.05
#: The score is read this far, in cells, inside the tile's edge.
SCORE_INSET_CELLS: float = 0.25
#: A strip's crop margin and its shift's reach, in cells (the lab's 10
#: and 7 px).
STRIP_MARGIN_CELLS: float = 1.25
STRIP_SEARCH_CELLS: float = 0.875
#: A strip whose normalised peak is below this is not used.
STRIP_NCC_MIN: float = 0.12
#: A tile whose mean correlation is below this is poor (no print, a punch
#: hole, a lock on the wrong place), and none of its strips is used.
TILE_SCORE_MIN: float = 0.30


@dataclass(frozen=True)
class AxisReading:
    """One page axis of a tile: per cell row (or column) its centre in
    native px along `scan_axis`, its strip peak, and whether it is
    usable."""

    scan_axis: int
    centre_px: np.ndarray
    quality: np.ndarray
    usable: np.ndarray


@dataclass(frozen=True)
class TileReading:
    """One tile and plane read: its first page cell, the locked affine
    (page cells by edge to native px), the block fit's residual (NaN
    where the blocks did not fit), its score, and its two axes."""

    origin_cells: tuple[int, int]
    affine: np.ndarray
    block_rms_px: float
    score: float
    rows: AxisReading
    cols: AxisReading


def channels_of(native_planes: int, plane: int, k_family: bool) -> tuple[
        int, ...]:
    """The native planes a template plane is read in: of an RGB scan R for
    C (plane 0), G for M, B for Y, and all three for K, whose density is
    read on their mean; a grey scan's one plane for every plane."""
    if native_planes == 1:
        return (0,)
    if k_family:
        return tuple(range(native_planes))
    return (int(plane),)


def start_grid(placement: object) -> np.ndarray:
    """A tile's start grid from the placement that owns it: the
    placement's native affine (page cells by edge to native px by centre)
    alone, without the first file's lines and joints, which it holds
    only on their affine part over its window; an affine has no edge, so
    a tile reaching past the window's cells is read on the same grid and
    locked on its own cells."""
    return np.asarray(placement.native_affine, np.float64).reshape(2, 3)


@dataclass(frozen=True)
class _Lane:
    """What the receiver's tile assignment reads of a level's lane."""

    ppc: float


def tile_owners(placements: Sequence[tuple[object, float]],
                page_cells_yx: tuple[int, int]) -> dict[tuple[int, int], int]:
    """Which of `placements` (each with its level's px per cell, all on one
    page of `page_cells_yx` cells) owns each tile it covers: the receiver's
    own assignment (`fields_collect.assign_tiles`: the finest level, then
    the window that holds the most of the tile's cells, the first of
    equals), on each window's cells that lie on the page as the receiver
    counts them (`color_region.region_window`).  Tiles as (ty, tx), owners
    as indices into `placements`."""
    height, width = (int(v) for v in page_cells_yx)
    tiles_yx = (-(-height // TILE_CELLS), -(-width // TILE_CELLS))
    levels: dict[int, list[int]] = {}
    for index, (placement, _ppc) in enumerate(placements):
        levels.setdefault(int(placement.level_index), []).append(index)
    lanes, grouped = [], []
    for members in levels.values():
        lanes.append(_Lane(float(placements[members[0]][1])))
        rows = []
        for index in members:
            placement = placements[index][0]
            extent = placement.window_id[3]
            shape = (int(extent[2]) - int(extent[0]),
                     int(extent[3]) - int(extent[1]))
            frame = CellFrame.window_cells(placement.rot_k, shape,
                                           placement.page_origin_yx)
            on_page, _local = frame.on_page(placement.local_cells_yx,
                                            (height, width))
            rows.append(fields_collect.tile_rows(on_page, tiles_yx))
        grouped.append(tuple(rows))
    owner = fields_collect.assign_tiles(tuple(lanes), tuple(grouped))
    members = list(levels.values())
    return {divmod(int(code), tiles_yx[1]): members[lane][window]
            for code, (lane, window) in owner.items()}


def _px(cells: float, pitch_px: float) -> int:
    return max(1, int(round(cells * pitch_px)))


def _bbox(affine: np.ndarray, r0: float, r1: float, c0: float, c1: float,
          margin_px: int) -> tuple[int, int, int, int]:
    """The whole px box (y0, x0, h, w) of cells [r0, r1) x [c0, c1) plus
    `margin_px`."""
    corners = np.array([[r0, c0], [r0, c1], [r1, c0], [r1, c1]], float)
    points = corners @ affine[:, :2].T + affine[:, 2]
    y0 = int(np.floor(points[:, 0].min())) - margin_px
    y1 = int(np.ceil(points[:, 0].max())) + margin_px
    x0 = int(np.floor(points[:, 1].min())) - margin_px
    x1 = int(np.ceil(points[:, 1].max())) + margin_px
    return y0, x0, y1 - y0, x1 - x0


def _density(planes: Sequence[np.ndarray], channels: tuple[int, ...],
             y0: int, x0: int, h: int, w: int) -> np.ndarray:
    """The scan's density over a box, on the mean of `channels`: minus the
    log of the value plus a half (a constant that only shifts the
    density, which every normalised correlation drops); white outside
    the scan."""
    height, width = planes[0].shape[:2]
    ya, xa, yb, xb = max(y0, 0), max(x0, 0), min(y0 + h, height), \
        min(x0 + w, width)
    white = float(np.iinfo(planes[0].dtype).max) if np.issubdtype(
        planes[0].dtype, np.integer) else 1.0
    out = np.full((h, w), white, np.float64)
    if yb > ya and xb > xa:
        out[ya - y0:yb - y0, xa - x0:xb - x0] = np.mean(
            [np.asarray(planes[c][ya:yb, xa:xb], np.float64)
             for c in channels], axis=0)
    return -np.log10(out + 0.5)


@dataclass(frozen=True)
class _Footprints:
    """Per px of a box, the four cells its footprint can meet (its square
    spans under a cell on each axis, so at most two on each): their page
    cell row and column, the share of the px each covers (zero off the
    tile) and each one's known value per template plane (NaN unknown)."""

    rows: np.ndarray
    cols: np.ndarray
    share: np.ndarray
    values: np.ndarray


def _footprints(known: np.ndarray, origin: tuple[int, int],
                affine: np.ndarray, y0: int, x0: int, h: int,
                w: int) -> _Footprints:
    """The footprints of a box's px on the tile's cells under `affine`."""
    ys = np.arange(y0, y0 + h, dtype=np.float64)[:, None]
    xs = np.arange(x0, x0 + w, dtype=np.float64)[None, :]
    inverse = np.linalg.inv(affine[:, :2])
    offset = affine[:, 2]
    dy, dx = ys - offset[0], xs - offset[1]
    cell_y = inverse[0, 0] * dy + inverse[0, 1] * dx
    cell_x = inverse[1, 0] * dy + inverse[1, 1] * dx
    half_y = 0.5 * (abs(inverse[0, 0]) + abs(inverse[0, 1]))
    half_x = 0.5 * (abs(inverse[1, 0]) + abs(inverse[1, 1]))
    first_y = np.floor(cell_y - half_y).astype(np.int32)
    first_x = np.floor(cell_x - half_x).astype(np.int32)
    rows = np.empty((4, h, w), np.int32)
    cols = np.empty((4, h, w), np.int32)
    share = np.zeros((4, h, w), np.float32)
    values = np.full((4, known.shape[0], h, w), np.nan, np.float32)
    for quarter, (step_y, step_x) in enumerate(((0, 0), (0, 1), (1, 0),
                                                (1, 1))):
        iy, ix = first_y + step_y, first_x + step_x
        rows[quarter], cols[quarter] = iy, ix
        inside = ((iy >= origin[0]) & (iy < origin[0] + known.shape[1])
                  & (ix >= origin[1]) & (ix < origin[1] + known.shape[2]))
        share_y = np.clip(np.minimum(cell_y + half_y, iy + 1)
                          - np.maximum(cell_y - half_y, iy), 0.0, None)
        share_x = np.clip(np.minimum(cell_x + half_x, ix + 1)
                          - np.maximum(cell_x - half_x, ix), 0.0, None)
        share[quarter] = np.where(inside, share_y * share_x
                                  / (4.0 * half_y * half_x), 0.0)
        values[quarter][:, inside] = known[:, iy[inside] - origin[0],
                                           ix[inside] - origin[1]]
    return _Footprints(rows, cols, share, values)


def _cut(footprints: _Footprints, sy: int, sx: int, h: int, w: int,
         rows: tuple[int, int] | None = None,
         cols: tuple[int, int] | None = None) -> tuple[np.ndarray,
                                                       np.ndarray]:
    """The render of the part of a box from px (sy, sx) of `h` x `w`, each px
    the area mean of the cells its footprint covers (change 4, the module
    doc): per plane the sum of the known cells' values times the share of
    the px each covers, and that share summed, its COVERAGE (0 where the
    px lies on no known cell of the tile or of the page cell `rows` /
    `cols` range, 1 where it lies wholly on known ones)."""
    part = (slice(sy, sy + h), slice(sx, sx + w))
    planes = footprints.values.shape[1]
    value = np.zeros((planes, h, w))
    coverage = np.zeros((planes, h, w))
    for quarter in range(4):
        share = footprints.share[quarter][part].astype(np.float64)
        if rows is not None:
            row = footprints.rows[quarter][part]
            share = share * ((row >= rows[0]) & (row < rows[1]))
        if cols is not None:
            col = footprints.cols[quarter][part]
            share = share * ((col >= cols[0]) & (col < cols[1]))
        cell = footprints.values[quarter][:, part[0], part[1]]
        held = np.isfinite(cell)
        value += np.where(held, cell, 0.0) * share
        coverage += held * share
    return value, coverage


def _render(known: np.ndarray, origin: tuple[int, int], affine: np.ndarray,
            y0: int, x0: int, h: int, w: int) -> tuple[np.ndarray,
                                                       np.ndarray]:
    """The known cells (planes x rows x cols of the tile) rendered on a
    box's px grid (`_cut`)."""
    return _cut(_footprints(known, origin, affine, y0, x0, h, w), 0, 0, h, w)


def _centred(value: np.ndarray, coverage: np.ndarray) -> np.ndarray:
    """A plane's template less its mean over the known px, weighted by
    coverage, so that a px off every known cell is zero and a px partly on
    one counts for its share."""
    total = float(coverage.sum())
    mean = float(value.sum()) / total if total > 0 else 0.0
    return value - mean * coverage


def _xcorr(scan: np.ndarray, template: np.ndarray) -> np.ndarray:
    """c[d] = sum_p scan[p + d] template[p], circular."""
    spectrum = np.fft.rfft2(scan) * np.conj(np.fft.rfft2(template))
    return np.fft.irfft2(spectrum, s=scan.shape)


def _peak(correlation: np.ndarray, reach: int) -> tuple[np.ndarray, float]:
    """The largest value within `reach` px of no shift, placed to a
    fraction of a px by a parabola on each axis: the shift (y, x), the
    value."""
    window = np.roll(np.roll(correlation, reach, 0), reach, 1)[
        :2 * reach + 1, :2 * reach + 1]
    i, j = np.unravel_index(int(np.argmax(window)), window.shape)

    def vertex(a: float, b: float, c: float) -> float:
        den = a - 2 * b + c
        return 0.0 if den >= 0 else 0.5 * (a - c) / den

    dy = vertex(window[i - 1, j], window[i, j], window[i + 1, j]) \
        if 0 < i < 2 * reach else 0.0
    dx = vertex(window[i, j - 1], window[i, j], window[i, j + 1]) \
        if 0 < j < 2 * reach else 0.0
    return np.array([i - reach + dy, j - reach + dx]), float(window[i, j])


def _hann2(h: int, w: int) -> np.ndarray:
    return np.outer(np.hanning(h), np.hanning(w))


def _ncc_known(scan: np.ndarray, template: tuple[np.ndarray, np.ndarray],
               window: np.ndarray | None = None) -> np.ndarray:
    """The plane mean of normalised circular correlations over the planes
    whose template covers a known px (change 1); zeros where none does."""
    value, coverage = template
    held = [p for p in range(value.shape[0]) if coverage[p].any()]
    if not held:
        return np.zeros(scan.shape[1:])
    total = np.zeros(scan.shape[1:])
    for p in held:
        s = scan[p] - scan[p].mean()
        m = _centred(value[p], coverage[p])
        if window is not None:
            s = s * window
            m = m * window
        total = total + _xcorr(s, m) / (np.sqrt((s ** 2).sum()
                                                * (m ** 2).sum()) + 1e-12)
    return total / len(held)


def _fit_affine(cells: np.ndarray, pix: np.ndarray) -> tuple[np.ndarray,
                                                             np.ndarray]:
    design = np.c_[cells, np.ones(len(cells))]
    solution, *_ = np.linalg.lstsq(design, pix, rcond=None)
    return solution.T, pix - design @ solution


def _block_fit(density: np.ndarray, known: np.ndarray,
               origin: tuple[int, int], start: np.ndarray, affine: np.ndarray,
               box: tuple[int, int, int, int],
               pitch: float) -> tuple[np.ndarray, float]:
    """Change 2: the tile's local affine from its 4 x 4 blocks, each placed
    by its own shift, until it settles (the module doc)."""
    y0, x0, h, w = box
    r0, c0 = origin
    nr, nc = known.shape[1:]
    side_r, side_c = nr // BLOCKS_PER_SIDE, nc // BLOCKS_PER_SIDE
    rms = float("nan")
    for _round in range(LOCK_ROUNDS):
        value, coverage = _render(known, origin, affine, y0, x0, h, w)
        cells, pix, peaks = [], [], []
        for bi in range(BLOCKS_PER_SIDE):
            for bj in range(BLOCKS_PER_SIDE):
                rb, cb = r0 + bi * side_r, c0 + bj * side_c
                by, bx, bh, bw = _bbox(affine, rb, rb + side_r, cb,
                                       cb + side_c,
                                       _px(BLOCK_MARGIN_CELLS, pitch))
                sy, sx = by - y0, bx - x0
                scan = density[:, sy:sy + bh, sx:sx + bw]
                part = (value[:, sy:sy + bh, sx:sx + bw],
                        coverage[:, sy:sy + bh, sx:sx + bw])
                if (min(sy, sx) < 0 or scan.shape[1:] != (bh, bw)
                        or (part[1].max(axis=0) == 0).mean() > 0.5):
                    continue
                shift, peak = _peak(_ncc_known(scan, part, _hann2(bh, bw)),
                                    _px(BLOCK_SEARCH_CELLS, pitch))
                centre = np.array([rb + side_r / 2, cb + side_c / 2])
                cells.append(centre)
                pix.append(affine[:, :2] @ centre + affine[:, 2] + shift)
                peaks.append(peak)
        if len(peaks) < MIN_BLOCKS:
            break
        cells_a, pix_a, peaks_a = np.array(cells), np.array(pix), \
            np.array(peaks)
        keep = peaks_a > BLOCK_KEEP * np.median(peaks_a)
        if keep.sum() < MIN_BLOCKS:
            break
        fitted, residual = _fit_affine(cells_a[keep], pix_a[keep])
        distance = np.hypot(residual[:, 0], residual[:, 1])
        outlier = BLOCK_OUTLIER_CELLS * pitch
        if distance.max() > outlier and (distance < outlier).sum() \
                >= MIN_BLOCKS:
            kept = np.flatnonzero(keep)[distance < outlier]
            fitted, residual = _fit_affine(cells_a[kept], pix_a[kept])
            distance = np.hypot(residual[:, 0], residual[:, 1])
        if np.abs(fitted[:, :2] - start[:, :2]).max() \
                > PITCH_CHANGE_MAX * np.abs(start[:, :2]).max():
            break
        step = np.abs(fitted - affine).max()
        affine = fitted
        rms = float(np.sqrt((distance ** 2).mean()))
        if step < CONVERGED_CELLS * pitch:
            break
    return affine, rms


def _score(density: np.ndarray, known: np.ndarray, origin: tuple[int, int],
           affine: np.ndarray, box: tuple[int, int, int, int],
           pitch: float) -> float:
    """Change 3: the mean over the planes with known px inside the tile of
    the correlation of the scan's density with the render, over the px
    wholly on known cells."""
    y0, x0, h, w = box
    nr, nc = known.shape[1:]
    value, coverage = _render(known, origin, affine, y0, x0, h, w)
    ty, tx, th, tw = _bbox(affine, origin[0], origin[0] + nr, origin[1],
                           origin[1] + nc,
                           -_px(SCORE_INSET_CELLS, pitch))
    sy, sx = ty - y0, tx - x0
    scores = []
    for p in range(known.shape[0]):
        a = density[p, sy:sy + th, sx:sx + tw].ravel()
        b = value[p, sy:sy + th, sx:sx + tw].ravel()
        held = coverage[p, sy:sy + th, sx:sx + tw].ravel() > 1.0 - 1e-9
        if not held.any():
            continue
        scores.append(float(np.corrcoef(a[held], b[held])[0, 1])
                      if held.sum() > 10 and b[held].std() > 0 else 0.0)
    return float(np.mean(scores)) if scores else 0.0


def _strip(density: np.ndarray, known: np.ndarray, origin: tuple[int, int],
           affine: np.ndarray, box: tuple[int, int, int, int],
           footprints: _Footprints, axis: int, q: int,
           pitch: float) -> tuple[np.ndarray, float] | None:
    """One cell row (axis 0) or column (axis 1) rendered alone across the
    tile and placed by its own shift, normalised over each plane's own
    known px (change 3); None where its crop leaves the box or no plane
    holds a known px of it."""
    y0, x0, _h, _w = box
    r0, c0 = origin
    nr, nc = known.shape[1:]
    rows = (r0 + q, r0 + q + 1) if axis == 0 else (r0, r0 + nr)
    cols = (c0, c0 + nc) if axis == 0 else (c0 + q, c0 + q + 1)
    by, bx, bh, bw = _bbox(affine, rows[0], rows[1], cols[0], cols[1],
                           _px(STRIP_MARGIN_CELLS, pitch))
    sy, sx = by - y0, bx - x0
    scan = density[:, sy:sy + bh, sx:sx + bw]
    if min(sy, sx) < 0 or scan.shape[1:] != (bh, bw):
        return None
    value, coverage = _cut(footprints, sy, sx, bh, bw, rows, cols)
    centred = scan - scan.mean(axis=(1, 2), keepdims=True)
    total, held = np.zeros((bh, bw)), 0
    for p in range(known.shape[0]):
        support = coverage[p] > 0
        if not support.any():
            continue
        m = _centred(value[p], coverage[p])
        den = np.sqrt((m ** 2).sum() * (centred[p][support] ** 2).sum()) \
            + 1e-12
        total = total + _xcorr(centred[p], m) / den
        held += 1
    if not held:
        return None
    return _peak(total / held, _px(STRIP_SEARCH_CELLS, pitch))


def _scan_axis(affine: np.ndarray, axis: int) -> int:
    """The scan axis a page axis runs along: the larger component of its
    column of the affine's 2 x 2."""
    return int(np.argmax(np.abs(affine[:, axis])))


def _axis_reading(density: np.ndarray, known: np.ndarray,
                  origin: tuple[int, int], affine: np.ndarray,
                  box: tuple[int, int, int, int], axis: int, good: bool,
                  pitch: float) -> AxisReading:
    r0, c0 = origin
    nr, nc = known.shape[1:]
    n = nr if axis == 0 else nc
    scan_axis = _scan_axis(affine, axis)
    q = np.arange(n)
    cells = (np.c_[r0 + q + 0.5, np.full(n, c0 + nc / 2)] if axis == 0
             else np.c_[np.full(n, r0 + nr / 2), c0 + q + 0.5])
    centre = cells @ affine[:, :2].T + affine[:, 2]
    offset = np.full(n, np.nan)
    quality = np.zeros(n)
    footprints = _footprints(known, origin, affine, *box)
    for index in range(n):
        placed = _strip(density, known, origin, affine, box, footprints, axis,
                        index, pitch)
        if placed is not None:
            offset[index] = placed[0][scan_axis]
            quality[index] = placed[1]
    usable = good & (quality >= STRIP_NCC_MIN) & np.isfinite(offset)
    return AxisReading(scan_axis=scan_axis,
                       centre_px=centre[:, scan_axis] + offset,
                       quality=quality, usable=usable)


def _unread(origin: tuple[int, int], affine: np.ndarray,
            shape: tuple[int, int]) -> TileReading:
    def axis(n: int, index: int) -> AxisReading:
        return AxisReading(scan_axis=_scan_axis(affine, index),
                           centre_px=np.full(n, np.nan),
                           quality=np.zeros(n), usable=np.zeros(n, bool))
    return TileReading(origin_cells=origin, affine=affine,
                       block_rms_px=float("nan"), score=0.0,
                       rows=axis(shape[0], 0), cols=axis(shape[1], 1))


def read_tile(planes: Sequence[np.ndarray],
              channels: Sequence[tuple[int, ...]], known: np.ndarray,
              origin_cells: tuple[int, int],
              start: np.ndarray) -> TileReading:
    """One tile read (the module doc).  `planes` are the scan's native
    planes, `channels` per template plane the native planes it is read
    in, `known` (template planes x rows x cols) the tile's known cells
    (1 ink, 0 none, NaN unknown), `origin_cells` the tile's first page
    cell, `start` the start grid.  A tile none of whose cells is known
    reads nothing."""
    known = np.asarray(known, np.float64)
    if known.ndim == 2:
        known = known[None]
    start = np.asarray(start, np.float64).reshape(2, 3)
    origin = (int(origin_cells[0]), int(origin_cells[1]))
    if len(channels) != known.shape[0]:
        raise ValueError(f"read_tile: {known.shape[0]} template planes and "
                         f"{len(channels)} channel sets")
    if not np.isfinite(known).any():
        return _unread(origin, start, known.shape[1:])
    pitch = pitch_of(start[:, :2])
    nr, nc = known.shape[1:]
    margin = _px(SEARCH_MARGIN_CELLS, pitch)
    box = _bbox(start, origin[0] - 2, origin[0] + nr + 2, origin[1] - 2,
                origin[1] + nc + 2, margin)
    density = np.stack([_density(planes, tuple(c), *box) for c in channels])
    affine = start.copy()
    shift, _peak_value = _peak(
        _ncc_known(density, _render(known, origin, affine, *box)),
        margin - _px(0.5, pitch))
    affine[:, 2] += shift
    affine, rms = _block_fit(density, known, origin, start, affine, box,
                             pitch)
    score = _score(density, known, origin, affine, box, pitch)
    good = score >= TILE_SCORE_MIN
    return TileReading(
        origin_cells=origin, affine=affine, block_rms_px=rms, score=score,
        rows=_axis_reading(density, known, origin, affine, box, 0, good,
                           pitch),
        cols=_axis_reading(density, known, origin, affine, box, 1, good,
                           pitch))


def band_series(readings: Sequence[tuple[int, tuple[int, int], int,
                                         TileReading]],
                page_cells_yx: tuple[int, int]) -> list[BandSeries]:
    """The tiles' readings as band series (`series.BandSeries`): each
    (page, (ty, tx), plane, reading) put into the band of its tile column
    (for the page's cell rows) and of its tile row (for its cell
    columns), a series per page, axis, band and plane, each page axis
    along the scan axis most of its tiles' readings run along."""
    height, width = (int(v) for v in page_cells_yx)
    found: dict[tuple[int, int, int, int], tuple[np.ndarray, np.ndarray]] = {}
    votes: dict[tuple[int, int], list[int]] = {}
    for page, (ty, tx), plane, reading in readings:
        r0, c0 = reading.origin_cells
        for axis, part, band, first, n_cells in (
                (0, reading.rows, int(tx), r0, height),
                (1, reading.cols, int(ty), c0, width)):
            key = (int(page), axis, band, int(plane))
            if key not in found:
                found[key] = (np.full(n_cells, np.nan),
                              np.zeros(n_cells, bool))
            centre, usable = found[key]
            span = slice(int(first), int(first) + part.centre_px.size)
            centre[span] = part.centre_px
            usable[span] = part.usable
            votes.setdefault((int(page), axis), []).append(part.scan_axis)
    scan_of = {key: int(np.bincount(axes).argmax())
               for key, axes in votes.items()}
    return [BandSeries(page=page, axis=axis, band=band, plane=plane,
                       scan_axis=scan_of[(page, axis)], centre_px=centre,
                       usable=usable)
            for (page, axis, band, plane), (centre, usable)
            in sorted(found.items())]
