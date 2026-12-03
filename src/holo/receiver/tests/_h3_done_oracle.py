"""The done gate as it stood before the per-window check, frozen, and a
planted region to hold the per-window check to it.

THE ORACLE.  MAIN-THREAD-2026-11-27 section 4.3 replaced the store's
region-wide done map (`store.done_cells`, rebuilt whenever a certificate
landed or a pose moved) and its done grid (`store.done_grid`, rebuilt by
walking every certificate) with a per-window check and a grid kept by the
certificate fold.  The law was to stay to the bit, so the old form is kept
here, body for body as main had it at d104768a, and the parity test of
`test_h3_done_check` compares the two after every fold:

* `done_tile_grid`, `project_done` (with its probe inline) and
  `done_covers` are `plugins/tiles.py`'s and `plugins/place.py`'s bodies;
* `FrozenDoneGate` is the store's `_region_done_poses`, `done_cells`,
  `window_extent_done`, `_note_window_done`, `reopened_done_windows` and
  `window_fully_done`, reading the store's facts through its accessors
  and keeping its own done memo.  The region map's cache is kept, its
  stamp spelled as the inputs themselves (every placed window's page and
  affine and the certificate count) where the store counted them;
  `_pose_stamp` is spelled as what it meant, "the region has a placed
  window".  The grid is recomputed at every read.

THE PLANTED REGION.  One capture at two levels, one region of 100 x 100
cells whose survey leaves two blocks unsupported, two pages; windows at
both levels with overlapping extents, the children of one subdivided
window, one window that is all unsupported; poses that magnify, shear and
shift, on both pages.  `affine` builds the poses; `FIRST_POSES` stand
before any certificate, `EVENTS` fold between the certificates, and
`certificate_order` is both pages' tiles in a seeded shuffle.  With
`copies`, the same region is planted three times (`COPIES`: beside it in
the same capture, and in a second capture), each copy's poses on the
other page, so that a check reading another region's or capture's poses
answers differently from the frozen map.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import numpy as np

from holo.receiver import data, engine
from holo.receiver.lib import page_map
from holo.receiver.lib.geometry import tile_of_cell
from holo.receiver.plugins import place
from holo.receiver.tests import _h3_facts

WindowId = tuple[str, int, int, tuple[int, int, int, int]]
DonePose = tuple[int, tuple[int, int, int, int], tuple[float, ...]]


# ------------------------------------------- the frozen bodies (d104768a)

def done_tile_grid(row: object, certs: Iterable[tuple[int, int, int, str]],
                   page: int) -> np.ndarray:
    tiles_y, tiles_x = row.tiles_yx
    grid = np.zeros((tiles_y, tiles_x), dtype=bool)
    seen: dict[tuple[int, int], set[str]] = {}
    for cert_page, ty, tx, stream_id in certs:
        if cert_page != page:
            continue
        seen.setdefault((ty, tx), set()).add(stream_id)
    wanted = {fact.stream_id for fact in row.streams}
    for (ty, tx), names in seen.items():
        if wanted <= names and 0 <= ty < tiles_y and 0 <= tx < tiles_x:
            grid[ty, tx] = True
    return grid


def project_done(poses: Iterable[DonePose], grids: dict[int, np.ndarray],
                 origin_yx: tuple[int, int], pitch_px: float,
                 shape_cells: tuple[int, int],
                 support: np.ndarray) -> np.ndarray:
    done = np.zeros(shape_cells, dtype=bool)
    for page, extent_cells, native_affine in poses:
        grid = grids.get(page)
        if grid is None or not grid.any():
            continue
        cy0, cx0, cy1, cx1 = extent_cells
        shape = (cy1 - cy0, cx1 - cx0)
        centres_y, centres_x = page_map.region_to_native(
            origin_yx, pitch_px,
            np.arange(cy0, cy1, dtype=np.float64) + 0.5,
            np.arange(cx0, cx1, dtype=np.float64) + 0.5)
        cell_y, cell_x = page_map.to_page_cells(
            native_affine,
            np.broadcast_to(centres_y[:, None], shape),
            np.broadcast_to(centres_x[None, :], shape))
        ty, tx = tile_of_cell(np.floor(cell_y).astype(np.int64),
                              np.floor(cell_x).astype(np.int64))
        inside = ((ty >= 0) & (ty < grid.shape[0])
                  & (tx >= 0) & (tx < grid.shape[1]))
        marked = np.zeros(inside.shape, dtype=bool)
        marked[inside] = grid[ty[inside], tx[inside]]
        done[cy0:cy1, cx0:cx1] |= marked & support[cy0:cy1, cx0:cx1]
    return done


def done_covers(done_cells: np.ndarray, support_cells: np.ndarray,
                extent_cells: tuple[int, int, int, int]) -> bool:
    cy0, cx0, cy1, cx1 = extent_cells
    window_support = support_cells[cy0:cy1, cx0:cx1]
    if not window_support.any():
        return False
    return bool(np.all(done_cells[cy0:cy1, cx0:cx1][window_support]))


class FrozenDoneGate:
    """The store's done gate before 2026-11-27, over a live store's facts."""

    def __init__(self, store: object) -> None:
        self.store = store
        self.seen: dict[WindowId, bool] = {}
        self.region: dict[tuple[str, int], set[WindowId]] = {}
        self._maps: dict[tuple[str, int, int],
                         tuple[tuple, np.ndarray]] = {}

    def done_grid(self, page: int) -> np.ndarray:
        return done_tile_grid(self.store.row, self.store.certificate_keys(),
                              page)

    def _region_done_poses(self, capture_id: str,
                           region_index: int) -> tuple[DonePose, ...]:
        rows = []
        for wid in self.store.placements():
            if wid[0] != capture_id or wid[2] != region_index:
                continue
            placement = self.store.placement(wid)
            rows.append((placement.page, wid[3],
                         tuple(placement.native_affine)))
        return tuple(rows)

    def done_cells(self, key: tuple[str, int, int]) -> np.ndarray | None:
        if not self.store.n_certificates():
            return None
        frame = self.store.frame(key)
        if frame is None:
            return None
        poses = self._region_done_poses(key[0], key[2])
        if not poses:
            return None
        stamp = (poses, self.store.n_certificates())
        cached = self._maps.get(key)
        if cached is not None and cached[0] == stamp:
            return cached[1]
        grids = {page: self.done_grid(page)
                 for page in sorted({page for page, _e, _a in poses})}
        done = project_done(poses, grids, frame.origin_native_yx,
                            frame.pitch_native_px, frame.shape_cells,
                            frame.support_cells)
        self._maps[key] = (stamp, done)
        return done

    def window_extent_done(self, wid: WindowId) -> bool:
        frame = self.store.frame(wid[:3])
        if frame is None:
            return False
        done = self.done_cells(wid[:3])
        if done is None:
            return False
        return done_covers(done, frame.support_cells, wid[3])

    def _note_window_done(self, wid: WindowId, done: bool) -> None:
        self.seen[wid] = done
        region = self.region.setdefault((wid[0], wid[2]), set())
        if done:
            region.add(wid)
        else:
            region.discard(wid)

    def reopened_done_windows(self, capture_id: str,
                              region_index: int) -> tuple[WindowId, ...]:
        suppressed = self.region.get((capture_id, region_index))
        if not suppressed:
            return ()
        reopened: list[WindowId] = []
        for wid in sorted(suppressed):
            if self.store.placement(wid) is not None:
                suppressed.discard(wid)
                self.seen.pop(wid, None)
                continue
            if not self.window_extent_done(wid):
                self._note_window_done(wid, False)
                reopened.append(wid)
        return tuple(reopened)

    def window_fully_done(self, wid: WindowId) -> bool:
        if not self.store.n_certificates():
            return False
        placement = self.store.placement(wid)
        if placement is None:
            done = self.window_extent_done(wid)
            self._note_window_done(wid, done)
            return done
        reach = ((self.store.window_reach(wid) or ())
                 + (self.store.evidence_reach(wid) or ()))
        if not reach:
            return False
        grid = self.done_grid(placement.page)
        tiles_y, tiles_x = grid.shape
        on_page = False
        for ty, tx in reach:
            if not (0 <= ty < tiles_y and 0 <= tx < tiles_x):
                continue
            if not grid[ty, tx]:
                return False
            on_page = True
        return on_page


# ------------------------------------------------------ the planted region

CAPTURE_ID = _h3_facts.CAPTURE_ID
SECOND_CAPTURE = "decafbad" * 8
PAGES = (0, 1)
#: Native pixels per region cell: 1200 dpi at the K coding's 1/200 inch.
PITCH_PX = 6.0
#: The survey's step and its cells: 10 x 10 of 60 px, so region cell c
#: reads survey cell c // 10.  Two blocks are unsupported: region cells
#: y 0..19 x 80..99 and y 50..59 x 0..29.
SURVEY_STEP_PX = 60
UNSUPPORTED = ((slice(0, 2), slice(8, 10)), (slice(5, 6), slice(0, 3)))
#: A region's width in native pixels: region 1 of a capture lies beside
#: region 0, its native origin this far along x.
REGION_WIDTH_PX = 600
#: The copies of the planted region, as (capture, region): the one every
#: test plants, region 1 of the same capture, region 0 of a second one.
COPIES: tuple[tuple[str, int], ...] = (
    (CAPTURE_ID, 0), (CAPTURE_ID, 1), (SECOND_CAPTURE, 0))


def survey_cells() -> np.ndarray:
    cells = np.ones((10, 10), bool)
    for block in UNSUPPORTED:
        cells[block] = False
    return cells


def capture(scales: tuple[Fraction, ...] = (Fraction(1), Fraction(2)),
            capture_id: str = CAPTURE_ID, regions: int = 1) -> data.Capture:
    width_px = REGION_WIDTH_PX * regions
    levels = tuple(
        data.Level(index=index, ppc=Fraction(4) / scale, scale=scale,
                   shape_px=(int(600 / scale), int(width_px / scale)),
                   label=f"l{index}")
        for index, scale in enumerate(scales))
    return data.Capture(
        capture_id=capture_id, path=Path("scan.tiff"), dpi=1200.0,
        shape_px=(600, width_px), channels=1, platen_backing=0.9,
        levels=levels, plane_dir=Path("planes"))


def survey(capture_id: str = CAPTURE_ID,
           regions: int = 1) -> data.CaptureSurvey:
    """`regions` regions side by side along x, each the planted one."""
    found = tuple(
        data.Region(
            capture_id=capture_id, region_index=index,
            origin_yx=(0, REGION_WIDTH_PX * index), step_px=SURVEY_STEP_PX,
            cells=survey_cells(), extent_px=(600, REGION_WIDTH_PX),
            area_mm2=100.0, median_tensor_score=1.0)
        for index in range(regions))
    return data.CaptureSurvey(capture_id=capture_id, regions=found,
                              pitch_class=Fraction(1, 200), pitch_px=PITCH_PX)


def planted_engine(run_dir: Path, format_ref: str = _h3_facts.FORMAT_REF,
                   copies: bool = False) -> engine._Engine:
    """The capture and its survey folded: the plan's one window per
    level, (0, 0, 100, 100), and nothing else yet; with `copies`, the
    capture has a second region and a second capture its one region,
    each with its plan windows."""
    request = data.DecodeRequest(
        scans=(Path("scan.tiff"),), dpis=(1200.0,),
        format_ref=format_ref, max_pages=len(PAGES), workers=1,
        complete=False, no_close=False, diag_port=None, run_dir=run_dir)
    instance = engine._Engine(request, [])
    instance._ingest(capture(regions=2 if copies else 1))
    instance._ingest(survey(regions=2 if copies else 1))
    if copies:
        instance._ingest(capture(capture_id=SECOND_CAPTURE))
        instance._ingest(survey(capture_id=SECOND_CAPTURE))
    return instance


def wid(level: int, extent: tuple[int, int, int, int]) -> WindowId:
    return (CAPTURE_ID, level, 0, extent)


def as_copy(target: WindowId, copy: tuple[str, int]) -> WindowId:
    """The window of the first copy's `target` in `copy`."""
    return (copy[0], target[1], copy[1], target[3])


def copy_pose(copy: tuple[str, int], page: int,
              native_affine: tuple[float, ...],
              ) -> tuple[int, tuple[float, ...]]:
    """The first copy's pose as `copy` places it: on the other page, and
    shifted by the copy's native origin, so that its cells land on the
    page cells the first copy's do."""
    if copy == COPIES[0]:
        return page, native_affine
    a, b, c, d, e, f = native_affine
    return 1 - page, (a, b, c, d, e, f + REGION_WIDTH_PX * copy[1])


PLAN = (0, 0, 100, 100)
#: Windows planted beside the plan's: the four children of level 0's plan
#: window (`place.child_windows`: 70 x 70, overlapping each other), and
#: windows of both levels that overlap them; `DEAD` lies in the
#: unsupported block and can never be done.
PLANTED: tuple[WindowId, ...] = (
    wid(1, (0, 50, 50, 100)), wid(1, (20, 20, 60, 60)),
    wid(0, (60, 10, 100, 40)), wid(0, (30, 70, 70, 100)),
    wid(1, (40, 40, 80, 80)), wid(1, (50, 0, 100, 50)),
    wid(0, (5, 5, 25, 45)))
DEAD = wid(0, (0, 80, 20, 100))


def plant_windows(instance: engine._Engine,
                  copy: tuple[str, int] = COPIES[0],
                  ) -> tuple[WindowId, ...]:
    """Fold the children and the planted windows of one copy (no births:
    the parity test asks the gate itself, so nothing else may ask it);
    each region of a capture takes its own ordinals."""
    parent = instance.window(as_copy(wid(0, PLAN), copy))
    frame = instance.frame(parent.window_id[:3])
    ordinal = 100 + 1000 * copy[1]
    folded: list[WindowId] = []
    for child in place.child_windows(frame, parent, ordinal):
        instance._fold(child)
        folded.append(child.window_id)
    for index, planted in enumerate(PLANTED + (DEAD,)):
        target = as_copy(planted, copy)
        instance._fold(_h3_facts.window(wid=target, ordinal=ordinal + 100
                                        + index))
        folded.append(target)
    return tuple(folded)


def affine(magnify: float, shift_cells: tuple[float, float],
           shear: float = 0.0) -> tuple[float, ...]:
    """A native affine (page cell index to native px by centre) under
    which region cell c lands near page cell `magnify * c + shift`, its
    x axis sheared into y by `shear` page cells per region cell."""
    pixels = PITCH_PX / magnify
    return (pixels, shear * pixels, -0.5 - pixels * shift_cells[0],
            0.0, pixels, -0.5 - pixels * shift_cells[1])


def placement(target: WindowId, page: int, native_affine: tuple[float, ...],
              revision: int = 0) -> data.Placement:
    """A chain-routed pose (no contradiction alarm reads it), each
    revision of a window adopted over the one before by its quality."""
    return replace(_h3_facts.placement(wid=target, route=place.ROUTE_CHAIN,
                                       page=page),
                   native_affine=native_affine, quality=-float(revision))


CHILD_A = wid(0, (0, 0, 70, 70))
CHILD_D = wid(0, (30, 30, 100, 100))
#: The poses before any certificate: overlapping extents at both levels,
#: on both pages, one sheared, one partly off its page.
FIRST_POSES: tuple[tuple[WindowId, int, tuple[float, ...]], ...] = (
    (wid(0, PLAN), 0, affine(3.0, (0.0, 0.0))),
    (wid(1, (0, 50, 50, 100)), 1, affine(3.0, (5.0, -20.0))),
    (wid(0, (60, 10, 100, 40)), 0, affine(2.5, (-30.0, 7.0), shear=0.2)),
    (wid(1, (20, 20, 60, 60)), 0, affine(3.0, (64.0, 64.0))),
    (CHILD_A, 1, affine(4.0, (-10.0, 3.0))),
)
#: What happens between certificates, by the number of certificates
#: folded before it: revisions that shrink the covered area (a pose
#: pushed off its page, onto open tiles, onto the other page) and grow it
#: back, and two windows that place for the first time (one of them an
#: asker the memo may hold as done).
EVENTS: dict[int, tuple[WindowId, int, tuple[float, ...]]] = {
    20: (wid(0, PLAN), 0, affine(3.0, (200.0, 0.0))),
    34: (wid(0, PLAN), 0, affine(3.0, (0.0, 0.0))),
    48: (wid(0, (60, 10, 100, 40)), 1, affine(2.5, (-30.0, 7.0), shear=0.2)),
    55: (CHILD_D, 0, affine(3.0, (1.0, 1.0))),
    62: (wid(1, (20, 20, 60, 60)), 0, affine(3.1, (0.0, 30.0), shear=-0.1)),
    70: (wid(1, (0, 50, 50, 100)), 1, affine(2.0, (0.0, 0.0))),
    78: (wid(0, PLAN), 1, affine(3.0, (40.0, 40.0))),
    84: (wid(1, (40, 40, 80, 80)), 0, affine(3.0, (0.0, 0.0))),
    90: (wid(0, PLAN), 0, affine(3.0, (0.0, 0.0))),
}
CERTIFICATE_SEED = 20261127


def certificate_order(row: object, seed: int = CERTIFICATE_SEED,
                      ) -> list[tuple[int, int, int]]:
    """Every tile of both pages, once, in a seeded shuffle."""
    tiles_y, tiles_x = row.tiles_yx
    tiles = [(page, ty, tx) for page in PAGES
             for ty in range(tiles_y) for tx in range(tiles_x)]
    order = np.random.default_rng(seed).permutation(len(tiles))
    return [tiles[int(index)] for index in order]
