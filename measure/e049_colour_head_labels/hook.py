"""THE LABEL HOOK: feed the colour head labels that are not real
certificates.

`color_region.build_window_rows` labels a cell through the module-level
name `certified_projection` and `build_region_inputs` / `assembly_job`
suppress emission through `suppressed_tile_codes`; both are imported BY
NAME into `color_region` from `color_sites` (tree 1ad387ee,
color_region.py:116-122, 153, 426, 610).  `install(CR, ...)` replaces both
names on the `color_region` module with dispatchers:

  * while `STATE['tiles'] is None` the dispatchers call the receiver's own
    functions unchanged (real certificates, M3 / M4 behaviour);
  * while `STATE['tiles']` is a set of (ty, tx), a chosen tile is treated
    as FULLY CERTIFIED: `certified_projection` returns bits = the page's
    TRUTH (page006_gt.npy unpacked, cells = dots[:, ::2, ::2], per plane,
    arranged (64, 64, 3) in the tile's local cell order) and known = True
    on the tile's word, dust and payload cells (the payload subsampled by
    `STATE['stride']` when set: payload cell i of `geometry.payload_flat`
    is kept where floor(i / stride) steps, about one in `stride`); any
    other tile gives None (with `STATE['passthrough']`, the receiver's
    own projection from the `certificates` handed in: the check variant
    that adds the real certificates' partly certified tiles back);
    `suppressed_tile_codes` returns the chosen set as codes
    ty * tiles_x + tx.  Otherwise the `certificates` argument is ignored.

Why a pass-through exists: the context bins
(`color_region_ctx.region_context_bins`) read `known_component_mask` per
PLANE, so a tile with one or two certified streams, which labels no cell
(a label needs all three planes known), still moves the bins of its
cells.  The pure hook drops that; the pass-through keeps it.

Nothing else in the read takes certificates: `field_tiers` also imports
`certified_projection` by name but is not on this read's path, and the
tile cut (`tiles.color_candidates`, `assemble_cut`, `attempt_tile`) is
handed the evidence rows only.  `check()` compares the hooked projection
with the real one, tile by tile, for a real certificate set."""
from __future__ import annotations

from typing import Callable

import numpy as np

TILE: int = 64
PAGE: int = 6

#: The current job's label set: None = the receiver's own functions.
STATE: dict[str, object] = dict(tiles=None, stride=None, passthrough=False)
ORIG: dict[str, Callable] = {}
_CTX: dict[str, object] = {}


def payload_keep(n_payload: int, stride: float | None) -> np.ndarray:
    """Which payload cells (in payload_flat order) are labels: all, or
    about one in `stride` (cell i where floor(i / stride) steps)."""
    if stride is None:
        return np.ones(n_payload, bool)
    q = np.floor(np.arange(n_payload) / float(stride)).astype(np.int64)
    keep = np.ones(n_payload, bool)
    keep[1:] = q[1:] != q[:-1]
    return keep


def _known_mask(geometry: object, stride: float | None) -> np.ndarray:
    known = np.zeros((TILE, TILE), bool)
    w = np.asarray(geometry.word_cells_yx, np.int64)
    d = np.asarray(geometry.extra_cells_yx, np.int64)
    known[w[:, 0], w[:, 1]] = True
    known[d[:, 0], d[:, 1]] = True
    pf = np.asarray(geometry.payload_flat, np.int64)
    flat = known.reshape(-1)
    flat[pf[payload_keep(pf.size, stride)]] = True
    return np.repeat(known[:, :, None], 3, axis=2)


def truth_projection(ty: int, tx: int, stride: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    gt = _CTX['gt']
    bits = np.ascontiguousarray(
        gt[:, ty * TILE:(ty + 1) * TILE, tx * TILE:(tx + 1) * TILE].transpose(1, 2, 0)).astype(np.uint8)
    key = ('known', stride)
    if key not in _CTX:
        _CTX[key] = _known_mask(_CTX['geometry'], stride)
    return bits, _CTX[key].copy()


def _projection(row: object, geometry: object, page: int, ty: int, tx: int,
                certificates: object) -> tuple[np.ndarray, np.ndarray] | None:
    tiles = STATE['tiles']
    if tiles is None:
        return ORIG['certified_projection'](row, geometry, page, ty, tx, certificates)
    if int(page) == PAGE and (int(ty), int(tx)) in tiles:
        return truth_projection(int(ty), int(tx), STATE['stride'])
    if STATE['passthrough']:
        return ORIG['certified_projection'](row, geometry, page, ty, tx, certificates)
    return None


def _suppressed(row: object, certificates: object, page: int) -> np.ndarray:
    tiles = STATE['tiles']
    if tiles is None:
        return ORIG['suppressed_tile_codes'](row, certificates, page)
    if int(page) != PAGE:
        return np.zeros(0, np.int64)
    tx_n = int(row.tiles_yx[1])
    return np.asarray(sorted(ty * tx_n + tx for ty, tx in tiles), np.int64)


def install(CR: object, geometry: object, gt: np.ndarray) -> None:
    """Replace the two names on color_region (once per process)."""
    if ORIG:
        return
    ORIG['certified_projection'] = CR.certified_projection
    ORIG['suppressed_tile_codes'] = CR.suppressed_tile_codes
    _CTX['gt'] = gt
    _CTX['geometry'] = geometry
    CR.certified_projection = _projection
    CR.suppressed_tile_codes = _suppressed


def set_labels(tiles: set[tuple[int, int]] | None, stride: float | None = None,
               passthrough: bool = False) -> None:
    STATE['tiles'] = None if tiles is None else frozenset((int(a), int(b)) for a, b in tiles)
    STATE['stride'] = stride
    STATE['passthrough'] = bool(passthrough)


def check(row: object, geometry: object, certificates: dict) -> dict:
    """The hooked projection against the receiver's own, for every tile
    the real certificate set fully certifies: known masks equal, known
    bits equal, and the suppressed codes equal."""
    real_codes = np.asarray(ORIG['suppressed_tile_codes'](row, certificates, PAGE), np.int64)
    tx_n = int(row.tiles_yx[1])
    tiles = {divmod(int(c), tx_n) for c in real_codes}
    set_labels(tiles)
    hooked_codes = _suppressed(row, certificates, PAGE)
    n_known_diff = 0; n_bits_diff = 0; n_known = 0
    for ty, tx in sorted(tiles):
        rb, rk = ORIG['certified_projection'](row, geometry, PAGE, ty, tx, certificates)
        hb, hk = _projection(row, geometry, PAGE, ty, tx, {})
        n_known_diff += int(np.count_nonzero(rk != hk))
        n_bits_diff += int(np.count_nonzero((rb != hb) & rk))
        n_known += int(np.count_nonzero(rk))
    set_labels(None)
    return dict(tiles=len(tiles), codes_equal=bool(np.array_equal(real_codes, hooked_codes)),
                known_cells_x_planes=n_known, known_mask_differs=n_known_diff,
                known_bits_differ=n_bits_diff)
