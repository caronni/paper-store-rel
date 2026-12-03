"""The hook's check against the real certificates, without a fit: for
run A's certificates minted before 453, 600, 798, 1000 placements and all,
the hooked projection (truth bits on every fully certified tile) against
the receiver's own `certified_projection` tile by tile (hook.check), and
the facts the stages are sized on: the tiles lane 1 covers, the fully
certified tiles of each cut, the tile geometry.  One process.

usage: PYTHONPATH=<tree 1ad387ee>:<this folder> <env>/bin/python -P check_hook.py"""
from __future__ import annotations

import sys

import numpy as np

from pathlib import Path  # noqa: E402

# the window instrument's folder, for its own sibling imports, and the
# worktree root, for the `measure` namespace package (2026-11-22: relative
# to this file, no worktree path hard-coded)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'e049_colour_head_window'))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import hook  # noqa: E402
from measure.e049_colour_head_window import run as R  # noqa: E402


def main() -> None:
    R.init_worker()
    G = R.G
    hook.install(G['CR'], G['geom'], G['gt'])
    geom = G['geom']
    print('gt cells', G['gt'].shape, 'tiles_yx', G['row'].tiles_yx,
          'payload', np.asarray(geom.payload_flat).size, 'word', np.asarray(geom.word_cells_yx).shape[0],
          'dust', np.asarray(geom.extra_cells_yx).shape[0])
    cover = set()
    for w in G['wids']:
        c = np.asarray(G['wins'][w].page_cells_yx, np.int64)
        cover.update(np.unique((c[:, 0] // 64) * 36 + c[:, 1] // 64).tolist())
    print('lane-1 cover tiles', len(cover), 'of', 52 * 36)
    for lim in (453, 600, 798, 1000, 10 ** 9):
        certs = R.certs_before(lim)
        res = hook.check(G['row'], geom, certs)
        codes = np.asarray(hook.ORIG['suppressed_tile_codes'](G['row'], certs, 6))
        print('before', lim, 'certificates', len(certs), 'fully certified tiles', codes.size,
              'in cover', len(set(codes.tolist()) & cover), 'check', res, flush=True)


if __name__ == '__main__':
    main()
