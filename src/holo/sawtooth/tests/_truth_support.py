"""Synthetic band series for the truth call's tests (`holo.sawtooth.truth`): the centres a
tile lock would read on a page with planted lines and joints, drawn from seeded generators.

A band's cells have their edges on a lattice of `cell_px` along the scan axis, moved by the
band's drift (`drift_px` per band: a page turned on the scanner); a page turned a half
(`descending`) has its cells run down the scan axis.  A planted line at cell c of d dots
makes that cell d * cell_px / k narrower (+1 dropped) or wider (-1 repeated), so every later
edge moves.  A joint at scan position X (in the scan as read, after the joints before it)
loses (+) or doubles (-) its size there: a loss takes out the scan between X and X + size,
so an edge inside it moves to X and every edge past it in by the size; a doubling repeats the
scan from X, so every edge past X moves out by it.  A cell's centre is the middle of its two
edges, plus the reading's two errors: the plane's noise on each centre, and its tile's lock,
which moves every centre of one tile (`tile_cells` cells of one band, read in one plane) by
one amount, drawn uniform within `lock_dots` of a dot (under half a dot by default), or set
per tile by `locks`."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from holo.sawtooth.truth.series import BandSeries


@dataclass(frozen=True)
class Page:
    """One page axis to draw: its cells, bands, k, the cell size, the start of its lattice and
    its drift per band, along `scan_axis`, and whether its cells run down it; lines as (cell,
    dots, sign); joints as (scan position px, size px, + lost); the cells of a tile, the
    largest lock error of a tile in dots, and tiles whose lock reads a set amount off as
    (band, tile, dots)."""

    n_cells: int = 200
    n_bands: int = 24
    k: int = 2
    cell_px: float = 8.0
    origin_px: float = 100.0
    drift_px: float = 0.0
    descending: bool = False
    page: int = 0
    axis: int = 0
    scan_axis: int = 0
    lines: tuple[tuple[int, float, int], ...] = ()
    joints: tuple[tuple[float, float], ...] = ()
    tile_cells: int = 64
    lock_dots: float = 0.45
    locks: tuple[tuple[int, int, float], ...] = ()


def centres(page: Page, band: int) -> np.ndarray:
    """The centres of one band as the print and the scanner put them, before the reading's
    errors."""
    dot = page.cell_px / page.k
    widths = np.full(page.n_cells, page.cell_px)
    for cell, dots, sign in page.lines:
        widths[cell] -= sign * dots * dot
    run = np.concatenate([[0.0], np.cumsum(widths)])
    if page.descending:
        run = run[-1] - run
    edges = page.origin_px + band * page.drift_px + run
    moved = edges.copy()
    for at, size in sorted(page.joints):
        if size > 0:
            moved = np.where(moved >= at + size, moved - size, np.minimum(moved, at))
        else:
            moved = np.where(moved > at, moved - size, moved)
    return 0.5 * (moved[:-1] + moved[1:])


def lock_px(page: Page, band: int, rng: np.random.Generator) -> np.ndarray:
    """Each cell's share of its tile's lock error in one band and plane, in px."""
    dot = page.cell_px / page.k
    n_tiles = -(-page.n_cells // page.tile_cells)
    offset = rng.uniform(-page.lock_dots, page.lock_dots, n_tiles)
    for at_band, tile, dots in page.locks:
        if at_band == band:
            offset[tile] = dots
    return dot * np.repeat(offset, page.tile_cells)[:page.n_cells]


def draw(page: Page, noise_px: float, seed: int, plane: int = 0,
         bands: tuple[int, ...] | None = None) -> list[BandSeries]:
    """The page axis' series of one plane: each centre with Gaussian noise of `noise_px` and
    its tile's lock error (the module doc), each from its own generator of `seed`."""
    rng = np.random.default_rng(seed)
    locks = np.random.default_rng((seed, 1))
    out = []
    for band in range(page.n_bands) if bands is None else bands:
        centre = centres(page, band) + rng.normal(0.0, noise_px, page.n_cells)
        centre += lock_px(page, band, locks)
        out.append(BandSeries(page=page.page, axis=page.axis, band=band, plane=plane,
                              scan_axis=page.scan_axis, centre_px=centre,
                              usable=np.ones(page.n_cells, bool)))
    return out


def noise_for(sd_dots: float, page: Page) -> float:
    """The centre noise in px that gives a cell's span (two centres) a spread of `sd_dots`."""
    return sd_dots * (page.cell_px / page.k) / np.sqrt(2.0)


def render_tile(cells: np.ndarray, row_edges_px: np.ndarray, col_edges_px: np.ndarray,
                shape_px: tuple[int, int], noise: float, seed: int,
                upsample: int = 4) -> list[np.ndarray]:
    """A scan of known cells (planes x rows x cols, 1 ink) whose cell rows and columns end at
    the given px edges (by centre, so a step between two edges is a narrower cell): each plane
    in its own uint8 channel (ink reads 0.6 darker), box-filtered from `upsample` sub-px and
    with seeded Gaussian noise of `noise` grey levels; white off the cells."""
    rng = np.random.default_rng(seed)
    height, width = shape_px
    ys = (np.arange(height * upsample) + 0.5) / upsample - 0.5
    xs = (np.arange(width * upsample) + 0.5) / upsample - 0.5
    iy = np.searchsorted(row_edges_px, ys, side='right') - 1
    ix = np.searchsorted(col_edges_px, xs, side='right') - 1
    on_y = (iy >= 0) & (iy < cells.shape[1])
    on_x = (ix >= 0) & (ix < cells.shape[2])
    out = []
    for plane in range(cells.shape[0]):
        fine = cells[plane][np.clip(iy, 0, cells.shape[1] - 1)][:, np.clip(ix, 0,
                                                                         cells.shape[2] - 1)]
        fine = np.where(on_y[:, None] & on_x[None, :], fine, 0.0)
        ink = fine.reshape(height, upsample, width, upsample).mean(axis=(1, 3))
        grey = 255.0 * (1.0 - 0.6 * ink) + rng.normal(0.0, noise, ink.shape)
        out.append(np.clip(np.round(grey), 0, 255).astype(np.uint8))
    return out
