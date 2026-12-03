"""The planted covers of the four tile rows that build their cut in the job
(MAIN-THREAD-2026-11-27 4.4): tiles.scan, tiles.union, tiles.retry and
tiles.cond on in-memory stores, K evidence and colour rows over one tile.

Moved here from test_h3_tile_cuts_job on 2026-11-27 unchanged, so that
test_h3_job_reach drives the same rows from the same prepares: a test
module imports no other test module.
"""
from __future__ import annotations

import dataclasses
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import numpy as np

from holo.receiver import data, engine
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.plugins import tiles, tiles_sched
from holo.receiver.tests import _h3_facts

CAPTURE_A = _h3_facts.CAPTURE_ID
CAPTURE_B = "decafbad" * 8
PPC = Fraction(4)
TILE_T = (0, 0, 0, CAPTURE_A, 0)
TILE_U = (0, 0, 0, PPC)
CMY_REF = "c2-cmy-r0775x0700@10x10"


def block_cells(y0: int, y1: int, x0: int, x1: int) -> np.ndarray:
    grid = np.stack(np.meshgrid(np.arange(y0, y1), np.arange(x0, x1),
                                indexing="ij"), axis=-1)
    return grid.reshape(-1, 2).astype(np.int64)


def bench_wid(capture_id: str, ordinal: int) -> tuple:
    return (capture_id, 0, ordinal % 3,
            (0, 64 * ordinal, 64, 64 * ordinal + 64))


def color_row(capture_id: str, ordinal: int, cells: np.ndarray,
              loss: float, arity: int, value: float = 1.0,
              ) -> data.ColorEvidenceRow:
    return data.ColorEvidenceRow(
        capture_id=capture_id, level_index=0, patch_ordinal=ordinal, page=0,
        page_cells_yx=np.asarray(cells, np.int64),
        values=np.full((cells.shape[0], arity), value, np.float32),
        heldout_logloss=loss)


def cut_engine(format_ref: str = _h3_facts.FORMAT_REF,
               captures: tuple[str, ...] = (CAPTURE_A,)) -> engine._Engine:
    instance = engine._Engine(dataclasses.replace(
        _h3_facts.new_engine()._request, format_ref=format_ref), [])
    for capture_id in captures:
        instance._fold(dataclasses.replace(
            _h3_facts.capture(), capture_id=capture_id,
            path=Path(f"scan-{capture_id[:4]}.tiff")))
    return instance


def plant(instance: engine._Engine, capture_id: str, ordinal: int,
          kind: str, cells: np.ndarray, loss: float,
          value: float = 1.0) -> None:
    """One window and its record: K evidence or a colour row."""
    wid = bench_wid(capture_id, ordinal)
    instance._fold(_h3_facts.window(wid=wid, ordinal=ordinal))
    if kind == "k":
        instance._fold(_h3_facts.evidence(wid=wid, loss=loss, printed=value,
                                          cells=cells))
    else:
        instance._fold(color_row(capture_id, ordinal, cells, loss,
                                 tiles.evidence_arity(instance.row), value))


FULL = block_cells(0, TILE_CELLS, 0, TILE_CELLS)
LEFT = block_cells(0, TILE_CELLS, 0, TILE_CELLS // 2)
#: a window reaching past the tile's corner, onto three neighbours
STRADDLE = block_cells(32, 96, 32, 96)

#: (kind, cells, loss, value) per window of one lane: K alone, colour
#: alone, and both contesting the tile with losses that interleave.
COVERS = {
    "k": (("k", FULL, 0.20, 2.0), ("k", LEFT, 0.10, -3.0),
          ("k", STRADDLE, 0.15, 5.0)),
    "colour": (("c", FULL, 0.30, 1.5), ("c", STRADDLE, 0.05, -2.5)),
    "mixed": (("k", FULL, 0.20, 2.0), ("c", LEFT, 0.10, -1.0),
              ("c", STRADDLE, 0.25, 4.0), ("k", STRADDLE, 0.25, 6.0)),
}


def planted(cover: str, captures: tuple[str, ...] = (CAPTURE_A,),
            ) -> engine._Engine:
    instance = cut_engine(captures=captures)
    for shift, capture_id in enumerate(captures):
        for ordinal, (kind, cells, loss, value) in enumerate(COVERS[cover]):
            plant(instance, capture_id, ordinal, kind, cells,
                  loss + 0.01 * shift, value + shift)
    return instance


def fail(instance: engine._Engine, stage: str, components: tuple,
         generation: int, stream_id: str = "main") -> None:
    instance._fold(dataclasses.replace(
        _h3_facts.attempt(), stream_id=stream_id, stage=stage,
        components=components, generation=generation))


def cond_store() -> tuple[engine._Engine, tuple]:
    instance = cut_engine(CMY_REF)
    plant(instance, CAPTURE_A, 0, "c", FULL, 0.1)
    fail(instance, tiles.STAGE_SCAN, ((CAPTURE_A, 0),),
         instance.tile_lane_generation(TILE_T), "hi")
    fact = tiles.stream_fact(instance.row, "lo")
    instance._fold(data.Certificate(
        page=0, ty=0, tx=0, stream_id="lo",
        user_bits=np.zeros(fact.user_bits, np.uint8), source="tiles/scan"))
    return instance, (tiles.STAGE_SCAN, 0, 0, 0, "hi", 0, CAPTURE_A)


@dataclasses.dataclass(frozen=True)
class RowBench:
    """One of the four rows on its planted store, and its prepare."""
    name: str
    store: engine._Engine
    prepare: Callable[[], object]


def four_rows() -> tuple[RowBench, ...]:
    """Each of the four rows on a store where its prepare fires: the
    scan on a mixed cover, the union over two captures, the union-origin
    retry over a failed union, the cond over a failed scan whose sibling
    is certified."""
    scan = planted("mixed")
    union = planted("mixed", captures=(CAPTURE_A, CAPTURE_B))
    retry = planted("mixed", captures=(CAPTURE_A, CAPTURE_B))
    fail(retry, tiles.STAGE_UNION, ((CAPTURE_A, 0), (CAPTURE_B, 0)),
         retry.union_generation(0, 0, 0, PPC))
    cond, cond_subject = cond_store()
    return (
        RowBench("scan", scan,
                 lambda: tiles_sched.prepare_scan(scan, TILE_T, "payload")),
        RowBench("union", union,
                 lambda: tiles_sched.prepare_union(union, TILE_U,
                                                   "payload")),
        RowBench("retry", retry,
                 lambda: tiles_sched.prepare_retry(
                     retry, (tiles.STAGE_UNION, 0, 0, 0, "main", PPC, None),
                     "payload")),
        RowBench("cond", cond,
                 lambda: tiles_sched.prepare_cond(cond, cond_subject,
                                                  "payload")))
