from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from types import MappingProxyType

import numpy as np

from . import data, sched_trace
from .data import CertKey, DecodeRequest, LaneKey, RegionKey, WindowId
from .descriptor import Subject, WorkerBookmark
from .format import identity
from .format.identity import FormatRow, SiteGeometry
from .plugins import (
    calibrate,
    color_region,
    color_region_head,
    place,
    place_sched,
    tiles,
    words,
)
from .store_folds import _Folds, color_row_adopt_by_env


def _overlaps(a: tuple[int, int, int, int],
              b: tuple[int, int, int, int]) -> bool:
    """Two extents in region cells (half-open boxes) share a cell."""
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


@dataclass(frozen=True, eq=False)
class _DoneAsk:
    """What one asking window's done answer rests on (2026-11-27).

    `consulted` are the region's placed windows, any level, whose extents
    overlap the asker's, read off the first `seen` of the region's placed
    windows; `generations` their pose generations when it was judged.  A
    TRUE answer can be undone only by a pose change among the consulted:
    a new placement or a certificate only adds marks.  A FALSE one can
    also turn true on a new placement overlapping the asker, or when a
    tile it waits for becomes done: `waiting` holds, per page, the grid
    it was judged on and the tile codes its unmarked supported cells land
    on, or `(page, None, None)` for a page that had no done tile yet.
    """
    done: bool
    consulted: tuple[WindowId, ...]
    generations: tuple[int, ...]
    seen: int
    waiting: tuple[tuple[int, np.ndarray | None, np.ndarray | None], ...]


class _Store(_Folds):

    #: The job whose facts are folding now, set by `engine._merge` for
    #: the length of that job's facts and None otherwise; and whether a
    #: fact folded by somebody else bumped its bookmark between the pop
    #: that prepared it and this merge.  Class defaults, so an engine
    #: built by hand (contract tests) and a fact ingested outside any
    #: merge read "no job merging".
    _merging: WorkerBookmark | None = None
    _merging_woken: bool = False

    def __init__(self, request: DecodeRequest,
                 events: list[data.Event]) -> None:
        self._request = request
        self._events = events
        # The colour row's adoption rule, read ONCE (store_folds: a
        # MEASUREMENT hatch; the default is the shipped fold).
        self._color_row_adopt = color_row_adopt_by_env()
        self.row: FormatRow = identity.resolve_format_ref(
            request.format_ref)
        self.geometry: SiteGeometry = identity.build_site_geometry(self.row)
        self.stream_index: dict[str, int] = {
            s.stream_id: i for i, s in enumerate(self.row.streams)}
        bound = (self.row.max_pages if request.max_pages is None
                 else int(request.max_pages))
        # POSSIBLE pages, everywhere -- word admission and cold alike.  The
        # live set is a separate consult (`live_pages`), never a second
        # meaning of this tuple (PAGE-DOMAIN.md §3, edit 1).
        self.page_domain: tuple[int, ...] = tuple(range(bound))
        self.reference = words.ReferenceField(self.row)
        self.lookup = calibrate.build_site_lookup(self.geometry)
        self._captures: dict[str, data.Capture] = {}
        self._rasters: tuple[data.PlaneRaster, ...] = ()
        self._planes_by_lane: dict[LaneKey, dict[str, data.PlaneRaster]] = {}
        self._levels: dict[LaneKey, data.Level] = {}
        self._surveys: dict[str, data.CaptureSurvey] = {}
        # the step profile per capture, written once by its one writer
        # (store_folds_steps; STEP-TERMS-PLAN section 3)
        self._capture_steps: dict[str, data.CaptureSteps] = {}
        self._frames: dict[RegionKey, place.RegionFrame] = {}
        self._plan_total: dict[LaneKey, int] = {}
        self._windows: dict[WindowId, data.Window] = {}
        self._ordinal_wid: dict[tuple[str, int, int], WindowId] = {}
        self._place_stages: dict[WindowId,
                                 place_sched.WindowState] = {}
        self._placements: dict[WindowId, data.Placement] = {}
        self._page_cells: dict[WindowId, np.ndarray] = {}
        self._pose_gen: dict[WindowId, int] = {}
        self._lattice_seeds: dict[RegionKey, data.LatticeSeed] = {}
        # The `{0}` prior is load-bearing, not an initialiser: without it the
        # first cold on a word-failed single sheet is a full-possible REST
        # sweep at the rest floor, and small-support windows never rest-place
        # (PAGE-DOMAIN.md §3, edit 2; contract 07-7 reborn as a prior).
        self._live_pages: set[int] = {0}
        self._lanes_on_page: dict[int, set[LaneKey]] = {}
        self._region_pitch: dict[RegionKey, float] = {}
        # the (halo, aperture) pair the standing pitch samples with at
        # its level: `KEY_REGION_PITCH` moves with THIS, not the float
        self._region_sampling: dict[RegionKey, tuple[int, int]] = {}
        self._evidence: dict[WindowId, data.WindowEvidence] = {}
        self._region_ctx: dict[RegionKey, data.RegionCtx] = {}
        self._color_rows: dict[tuple[str, int, int, int],
                               data.ColorEvidenceRow] = {}
        self._color_pops: dict[tuple[str, int, int],
                               data.ColorCtxPopulation] = {}
        self._pop_lanes: dict[tuple[int, str],
                              set[tuple[str, int, int]]] = {}
        self._pooled_ctx: dict[tuple[int, str], data.PooledColorCtx] = {}
        self._plane_fields: dict[tuple[int, int], data.PlaneField] = {}
        self._field_observations: dict[tuple[str, int],
                                       data.FieldObservations] = {}
        # the evidence revision per (capture, page): one integer
        # advanced by every placement birth, change or removal on that
        # page and by every certificate on it, and by nothing else
        # (I12).  It is the collection's ordinal, so a collection whose
        # inputs really changed is never mistaken for one already done;
        # it is restored on resume rather than recounted, because it
        # counts EVENTS and events do not survive their facts.
        self._evidence_revision: dict[tuple[str, int], int] = {}
        self._tile_cover_k: dict[tiles.CoverKey, set[WindowId]] = {}
        self._tile_cover_color: dict[tiles.CoverKey,
                                     set[tiles.ColorRowKey]] = {}
        self._window_cover: dict[WindowId, tuple[tiles.CoverKey, ...]] = {}
        self._color_row_cover: dict[tiles.ColorRowKey,
                                    tuple[tiles.CoverKey, ...]] = {}
        self._certificates: dict[CertKey, data.Certificate] = {}
        self._equations: dict[int, int] = {}
        self._attempt_outcomes: dict[tuple[object, ...], str] = {}
        # The NARROW attempt ledger, beside the component-keyed one: the
        # newest `(outcome, generation)` per `(page, ty, tx, stream_id,
        # stage, lane)`.  `_attempt_outcomes` stays exactly as it was --
        # `prepare_retry`'s idempotence floor and two `measure/` readers
        # take it as strings -- and this is the cell the KEY_ATTEMPT wake
        # key and the residue rows' `eligible` read.
        self._attempt_latest: dict[tuple[object, ...],
                                   tuple[str, int]] = {}
        # The FOOTINGS that have EVER carried a failed verdict:
        # `(page, ty, tx, stream_id, stage, ppc)`.  The standing verdict
        # above is last-write-wins, so it forgets a failure the next read
        # replaces; the residue rungs' franchise may not
        # (`local_ctx._failed_at`), so this remembers it, and only a
        # certificate takes a stream out of the residue.  It is keyed by
        # footing, not by lane: the residue rows' arming can only
        # enumerate the lanes that cover the tile NOW, so a lane that
        # failed and then left the cover (its window's evidence refused,
        # or re-placed elsewhere) would take a lane-keyed failure with
        # it.  A lane's footing never moves, so this one cannot be lost
        # that way (2026-10-03).  The lane-keyed ledger it replaced was
        # written on every failure and read by nothing in production; it
        # was deleted 2026-10-18 (SCHED-LIFECYCLE-REVIEW D11).
        self._attempt_ever_failed_footing: set[tuple[object, ...]] = set()
        # One counter per (tile, lane): bumped by every evidence or
        # colour-row fold that could change the cut assembled over that
        # tile at that lane.  DERIVED, never snapshotted -- AttemptFact
        # is not snapshotted either, so the ledger starts empty on a
        # resume and no generation is ever compared across runs.
        self._tile_lane_generation: dict[tiles.CoverKey, int] = {}
        # And one per (tile, FOOTING), maintained the same way and for
        # the same reason.  It was SUMMED over the current cover until
        # the 2026-09-21 review measured the sum going DOWN (1 -> 2 -> 0
        # on one capture: a refused re-fit empties the cover, and a
        # lane leaving takes its whole term with it, however often it
        # was bumped on the way out).  A quantity two `eligible`
        # predicates compare with `==` may never come back to a value a
        # standing verdict was stamped with, so the footing counts its
        # own events instead of adding up somebody else's.
        self._union_generation: dict[tuple[int, int, int, Fraction],
                                     int] = {}
        self._account: dict[str, list[float]] = {}
        #: THE DONE GRIDS (2026-11-27, MAIN-THREAD 4.3): per page, the
        #: tiles certified in every stream of the coding.  A DERIVED cell
        #: and the certificate fold its one writer: the certificate that
        #: completes a tile makes the page's next grid, a new read-only
        #: array (`tiles.with_done_tile`), and every other certificate
        #: leaves it.  A page with no done tile has no entry.
        self._done_grids: dict[int, np.ndarray] = {}
        self._no_done_tiles: np.ndarray = np.zeros(self.row.tiles_yx, bool)
        self._no_done_tiles.setflags(write=False)
        #: Each region's placed windows, every level, in the order they
        #: placed (a new tuple at each birth; the placement fold's): what
        #: an asking window's done check reads for the poses overlapping
        #: it.  Nothing is decided on the order -- the marks are an OR.
        self._region_placed: dict[tuple[str, int],
                                  tuple[WindowId, ...]] = {}
        #: THE DONE PROBES, a cache of the done check like the views
        #: below: per placed window, `(pose generation, tile codes, cell
        #: index)`, what the cells of its extent land on through the pose
        #: that stands (`tiles.probe_done_tiles`).  Made the first time a
        #: done check consults the window on a page with a done tile,
        #: replaced the first time one does after its pose changed; a
        #: certificate touches none of it.  Written by the check, which
        #: also runs on the placement fold's path
        #: (`reopened_done_windows`).
        self._done_probes: dict[
            WindowId, tuple[int, np.ndarray, np.ndarray]] = {}
        #: THE DONE ASKS, the memo of `window_extent_done`: per asking
        #: window, its answer and what the answer rests on (`_DoneAsk`),
        #: checked at the next ask and kept while it holds.  Written by the
        #: check, on the read path and the placement fold's; the placement
        #: fold drops a window's entry when it places.
        self._done_asks: dict[WindowId, _DoneAsk] = {}
        self._placements_view: tuple[int, tuple[WindowId, ...]] = (0, ())
        self._windows_view: tuple[int, tuple[WindowId, ...]] = (0, ())
        self._cert_keys_view: tuple[int, tuple[CertKey, ...]] = (0, ())
        #: The certificate table `certificates()` hands out, read-only,
        #: kept until the next certificate lands (2026-11-27,
        #: MAIN-THREAD-2026-11-27 section 4.5): certificates are terminal
        #: and the fold only adds, so the count is the table's stamp.
        self._certificates_view: tuple[
            int, Mapping[CertKey, data.Certificate]] = (
                0, MappingProxyType({}))
        self._color_keys_view: tuple[
            int, tuple[tuple[str, int, int, int], ...]] = (0, ())
        self._evidences_view: tuple[int, tuple[WindowId, ...]] = (0, ())
        self._window_reach: dict[WindowId,
                                 tuple[tuple[int, int], ...]] = {}
        self._evidence_reach: dict[WindowId,
                                   tuple[tuple[int, int], ...]] = {}
        self._lane_page_wids: dict[tuple[str, int, int],
                                   set[WindowId]] = {}
        self._color_lane_assembled: dict[tuple[str, int, int],
                                         set[int]] = {}
        self._color_lane_head: dict[tuple[str, int, int],
                                    color_region_head.LaneHead] = {}
        self._color_lane_head_fits: dict[tuple[str, int, int],
                                         int] = {}
        #: THE FIT BASIS (2026-11-22, the growth rule): the lane-page
        #: windows the lane's last fit covered, accepted or refused,
        #: growth or settled (`color_region.growth_owed`).
        self._color_lane_fit_windows: dict[tuple[str, int, int],
                                           int] = {}
        #: THE DONE MEMO (2026-10-03): the last answer `window_fully_done`
        #: gave for an UNPLACED window, written by that reader itself --
        #: the one place the answer exists, so the one honest place to
        #: record it.  It is a memo, not a fact: nothing is decided on
        #: it except which windows `_fold_placement` re-judges when an
        #: adopted affine moves in their region, so it stays out of the
        #: fold write map like the done probes and asks above.  The
        #: per-region index holds the windows last judged DONE, which
        #: bounds that re-judging by the suppressed windows of the one
        #: region (and, since 2026-11-27, of those the overlapping ones).
        self._window_done_seen: dict[WindowId, bool] = {}
        self._window_done_region: dict[tuple[str, int],
                                       set[WindowId]] = {}

    def capture(self, capture_id: str) -> data.Capture | None:
        return self._captures.get(capture_id)

    def captures(self) -> tuple[str, ...]:
        return tuple(sorted(self._captures))

    def level(self, capture_id: str, level_index: int) -> data.Level:
        return self._levels[(capture_id, level_index)]

    def rasters(self, capture_id: str) -> tuple[data.PlaneRaster, ...]:
        return tuple(raster for raster in self._rasters
                     if raster.capture_id == capture_id)

    def lane_planes(self, lane: LaneKey) -> dict[str, data.PlaneRaster]:
        return self._planes_by_lane[lane]

    def sampling_planes(self,
                        lane: LaneKey) -> tuple[data.PlaneRaster, ...]:
        planes = self.lane_planes(lane)
        if len(planes) == 1:
            return (next(iter(planes.values())),)
        if "y" in planes:
            return (planes["y"],)
        return (planes["r"], planes["g"], planes["b"])

    def rgb_planes(self, lane: LaneKey) -> tuple[data.PlaneRaster,
                                                 data.PlaneRaster,
                                                 data.PlaneRaster]:
        planes = self.lane_planes(lane)
        return (planes["r"], planes["g"], planes["b"])

    def survey(self, capture_id: str) -> data.CaptureSurvey | None:
        return self._surveys.get(capture_id)

    def capture_steps(self, capture_id: str) -> data.CaptureSteps | None:
        """The capture's step profile, or None while it has none: an
        explicit empty profile is a value, never an absent one."""
        return self._capture_steps.get(capture_id)

    def frame(self, key: RegionKey) -> place.RegionFrame | None:
        return self._frames.get(key)

    def plan_total(self, lane: LaneKey) -> int:
        return self._plan_total.get(lane, 0)

    def window(self, wid: WindowId) -> data.Window | None:
        return self._windows.get(wid)

    def windows(self) -> tuple[WindowId, ...]:
        if self._windows_view[0] != len(self._windows):
            self._windows_view = (len(self._windows),
                                  tuple(sorted(self._windows)))
        return self._windows_view[1]

    def window_by_ordinal(self, capture_id: str, level_index: int,
                          ordinal: int) -> WindowId:
        return self._ordinal_wid[(capture_id, level_index, ordinal)]

    def place_stage(self,
                    wid: WindowId) -> place_sched.WindowState | None:
        return self._place_stages.get(wid)

    def placement(self, wid: WindowId) -> data.Placement | None:
        return self._placements.get(wid)

    def placements(self) -> tuple[WindowId, ...]:
        if self._placements_view[0] != len(self._placements):
            self._placements_view = (len(self._placements),
                                     tuple(sorted(self._placements)))
        return self._placements_view[1]

    def lane_page_windows(self, capture_id: str, level_index: int,
                          page: int) -> tuple[WindowId, ...]:
        wids = self._lane_page_wids.get((capture_id, level_index, page))
        return () if wids is None else tuple(sorted(wids))

    def lane_page_window_count(self, capture_id: str, level_index: int,
                               page: int) -> int:
        return len(self._lane_page_wids.get((capture_id, level_index,
                                             page), ()))

    def window_reach(self,
                     wid: WindowId) -> tuple[tuple[int, int], ...] | None:
        return self._window_reach.get(wid)

    def evidence_reach(self,
                       wid: WindowId) -> tuple[tuple[int, int], ...] | None:
        return self._evidence_reach.get(wid)

    def pose_generation(self, wid: WindowId) -> int:
        return self._pose_gen.get(wid, 0)

    def page_cells(self, wid: WindowId) -> np.ndarray | None:
        return self._page_cells.get(wid)

    def lattice_seed(self, key: RegionKey) -> data.LatticeSeed | None:
        return self._lattice_seeds.get(key)

    def live_pages(self) -> frozenset[int]:
        return frozenset(self._live_pages)

    def lanes_on_page(self, page: int) -> frozenset[LaneKey]:
        return frozenset(self._lanes_on_page.get(page, frozenset()))

    def region_pitch(self, key: RegionKey) -> float | None:
        return self._region_pitch.get(key)

    def evidence(self, wid: WindowId) -> data.WindowEvidence | None:
        return self._evidence.get(wid)

    def evidences(self) -> tuple[WindowId, ...]:
        if self._evidences_view[0] != len(self._evidence):
            self._evidences_view = (len(self._evidence),
                                    tuple(sorted(self._evidence)))
        return self._evidences_view[1]

    def region_ctx(self, key: RegionKey) -> data.RegionCtx | None:
        return self._region_ctx.get(key)

    def color_row(self, key: tuple[str, int, int, int],
                  ) -> data.ColorEvidenceRow | None:
        return self._color_rows.get(key)

    def color_row_keys(self) -> tuple[tuple[str, int, int, int], ...]:
        if self._color_keys_view[0] != len(self._color_rows):
            self._color_keys_view = (len(self._color_rows),
                                     tuple(sorted(self._color_rows)))
        return self._color_keys_view[1]

    def color_lane_head(self, lane_page: tuple[str, int, int],
                        ) -> color_region_head.LaneHead | None:
        return self._color_lane_head.get(lane_page)

    def color_lane_head_fits(self,
                             lane_page: tuple[str, int, int]) -> int:
        return self._color_lane_head_fits.get(lane_page, 0)

    def color_lane_fit_windows(self,
                               lane_page: tuple[str, int, int]) -> int:
        """The lane's fit basis; 0 when no fit has run."""
        return self._color_lane_fit_windows.get(lane_page, 0)

    def color_lane_debt(self, lane_page: tuple[str, int, int],
                        ) -> tuple[WindowId, ...]:
        assembled = self._color_lane_assembled.get(lane_page, ())
        return tuple(sorted(
            wid for wid in self._lane_page_wids.get(lane_page, ())
            if self._placements[wid].patch_ordinal not in assembled))

    def pooled_ctx_enabled(self) -> bool:
        return bool(self._request.pooled_color_context)

    def lane_rung(self, capture_id: str, level_index: int) -> str:
        return str(self._levels[(capture_id, level_index)].ppc)

    def pooled_ctx_key(self, capture_id: str, level_index: int,
                       page: int) -> tuple[int, str]:
        return (int(page), self.lane_rung(capture_id, level_index))

    def color_ctx_population(
        self, lane_page: tuple[str, int, int],
    ) -> data.ColorCtxPopulation | None:
        return self._color_pops.get(lane_page)

    def pooled_ctx_lanes(
        self, pooled_key: tuple[int, str],
    ) -> tuple[tuple[str, int, int], ...]:
        return tuple(sorted(self._pop_lanes.get(pooled_key, ())))

    def pooled_ctx_captures(self, pooled_key: tuple[int, str]) -> int:
        return len({lane[0] for lane in self._pop_lanes.get(pooled_key, ())})

    def pooled_color_ctx(
        self, pooled_key: tuple[int, str],
    ) -> data.PooledColorCtx | None:
        return self._pooled_ctx.get(pooled_key)

    def refine_gate_context(self) -> bool:
        return self._request.refine_gate == data.REFINE_GATE_CONTEXT

    def page_plane_fields(self, page: int,
                          ) -> tuple[data.PlaneField | None, ...]:
        """This printed face's three fields, C, M, Y, missing ones None."""
        return tuple(self._plane_fields.get((int(page), plane))
                     for plane in range(3))

    def field_observations(self,
                           page: int) -> tuple[data.FieldObservations, ...]:
        """Every capture's measurements of this page, capture id order."""
        return tuple(
            self._field_observations[key]
            for key in sorted(self._field_observations)
            if key[1] == int(page))

    def evidence_revision(self, capture_id: str, page: int) -> int:
        """What this capture-page's collection would be measuring (I12)."""
        return self._evidence_revision.get((str(capture_id), int(page)), 0)

    def page_evidence_revision(self, page: int) -> int:
        """The revision the page's standing EVIDENCE was collected at.

        The sum over the page's collections of the revision each was
        made at — monotone, because every term is monotone and a
        collection is adopted only at a higher one.  It is what a solve
        stamps on its fields and what says whether the page owes
        another: a store revision that has moved without a collection
        behind it is a measurement nobody has made yet.
        """
        return sum(int(fact.revision)
                   for fact in self.field_observations(int(page)))

    def field_revision(self, page: int) -> int:
        """The revision the page's standing field was fitted at (I12).

        Zero where no plane has been solved, which is the same answer a
        consumer that has never seen a field records — it owes a refit
        the moment a real one arrives.  ONE reduction, in
        `color_region`, because the job functions are handed the fields
        and never the store and would otherwise carry a second.
        """
        return color_region.field_revision_of(
            self.page_plane_fields(int(page)))

    def tile_cover(self, key: tiles.CoverKey,
                   ) -> tuple[tuple[WindowId, ...],
                              tuple[tiles.ColorRowKey, ...]]:
        return (tuple(sorted(self._tile_cover_k.get(key, ()))),
                tuple(sorted(self._tile_cover_color.get(key, ()))))

    def window_cover_tiles(self, wid: WindowId,
                           ) -> tuple[tiles.CoverKey, ...]:
        return self._window_cover.get(wid, ())

    def color_row_cover_tiles(self, key: tiles.ColorRowKey,
                              ) -> tuple[tiles.CoverKey, ...]:
        return self._color_row_cover.get(key, ())

    def level_of_ppc(self, capture_id: str, ppc: Fraction) -> int | None:
        for level in self._captures[capture_id].levels:
            if level.ppc == ppc:
                return level.index
        return None

    def union_rung_ordinal(self, ppc: Fraction) -> int:
        indices = [index for capture_id in self._captures
                   if (index := self.level_of_ppc(capture_id, ppc))
                   is not None]
        return min(indices)

    def cover_lanes(self, page: int, ty: int, tx: int,
                    ppc: Fraction) -> tuple[LaneKey, ...]:
        lanes: list[LaneKey] = []
        for capture_id in sorted(self._captures):
            level_index = self.level_of_ppc(capture_id, ppc)
            if level_index is None:
                continue
            key = (page, ty, tx, capture_id, level_index)
            if key in self._tile_cover_k or key in self._tile_cover_color:
                lanes.append((capture_id, level_index))
        return tuple(lanes)

    def certificate(self, key: CertKey) -> data.Certificate | None:
        return self._certificates.get(key)

    def certificates(self) -> Mapping[CertKey, data.Certificate]:
        """Every certificate, as one read-only table that stays the same
        object until the next certificate lands; a job that tries to
        write it fails.  A caller that needs a table of its own copies it.
        Engine thread only, as the store's other views: the call writes
        its cache cell."""
        if self._certificates_view[0] != len(self._certificates):
            self._certificates_view = (
                len(self._certificates),
                MappingProxyType(dict(self._certificates)))
        return self._certificates_view[1]

    def certificate_keys(self) -> tuple[CertKey, ...]:
        if self._cert_keys_view[0] != len(self._certificates):
            self._cert_keys_view = (len(self._certificates),
                                    tuple(sorted(self._certificates)))
        return self._cert_keys_view[1]

    def has_certificate(self, key: CertKey) -> bool:
        return key in self._certificates

    def n_certificates(self) -> int:
        return len(self._certificates)

    def attempt_outcome(self, key: tuple[object, ...]) -> str | None:
        return self._attempt_outcomes.get(key)

    def attempt_verdict(self, page: int, ty: int, tx: int, stream_id: str,
                        stage: str, lane: object,
                        ) -> tuple[str, int] | None:
        """The newest `(outcome, generation)` for one tile-stream cut.

        The tail of the KEY_ATTEMPT key, spelled from a subscriber's own
        subject: `lane` is `(capture_id, level_index)` for a single-lane
        stage and the footing's ppc for a summed one.
        """
        return self._attempt_latest.get(
            (page, ty, tx, stream_id, stage, lane))

    def attempt_ever_failed_at_footing(self, page: int, ty: int, tx: int,
                                       stream_id: str, stage: str,
                                       ppc: Fraction) -> bool:
        """Has any cut of this stage at this FOOTING ever come back failed?

        Cover-independent: whichever lane (or summed set of lanes) at
        `ppc` failed, and whether or not it still covers the tile.
        Monotone; only a certificate takes the stream out of the
        residue.  This is the ONE failure memory the store keeps; the
        standing verdict per lane is `attempt_verdict`.
        """
        return (page, ty, tx, stream_id, stage,
                ppc) in self._attempt_ever_failed_footing

    def tile_lane_generation(self, key: tiles.CoverKey) -> int:
        """How often this tile's cut at this lane could have moved."""
        return self._tile_lane_generation.get(key, 0)

    def union_generation(self, page: int, ty: int, tx: int,
                         ppc: Fraction) -> int:
        """How often this tile's SUMMED cut at this footing could have moved.

        A counter of its own, bumped by `_advance_tile_lanes` once for
        every lane event at this footing, and so monotone by
        construction -- which a sum over the current cover was NOT (see
        `_union_generation`).  Monotone is the whole requirement:
        `tiles.retry`'s union arm compares a standing verdict's stamp
        with `==`, and a quantity that can come back to an old value
        makes a verdict taken on components that no longer exist look
        current.
        """
        return self._union_generation.get((int(page), int(ty), int(tx),
                                           ppc), 0)

    def worker_version(self, plugin: str, subject: Subject) -> int:
        worker = self._bookmarks.get((plugin, subject))
        return 0 if worker is None else worker.version

    def merging_sleep_version(self, subject: Subject) -> int | None:
        """The version `subject` may sleep at, or None: stay awake.

        A SLEEP IS STAMPED AGAINST WHAT THE PASS READ (S7, 2026-10-03).
        `_touch` bumps a bookmark's version even while its job is in
        flight -- the push only marks it pending -- so the bookmark's
        version at merge time already holds every wake that arrived
        during the pass: a neighbour's pose, a page going live.  A
        sleep stamped there swallowed them, and the window never saw
        the anchor it was refused for want of.  So the sleep is granted
        only when nothing woke the merging job's bookmark between its
        pop and this merge; the version returned is the bookmark's NOW,
        which counts the wakes the job's OWN facts folded ahead of this
        one (a lattice seed the pass itself produced) and nothing else.
        Outside a merge, or for a subject that is not the merging job's,
        there is no pass to sleep on: None.  Generic -- no plugin name;
        the one writer of a fact that sleeps is that fact's producer.
        """
        worker = self._merging
        if worker is None or worker.subject != subject \
                or self._merging_woken:
            return None
        return worker.version

    def done_grid(self, page: int) -> np.ndarray:
        """The page's done tiles: inside its grid and certified in every
        stream of the coding, which is `tiles.done_tile_grid` over the
        certificates at every moment.  Kept by the certificate fold, not
        rebuilt here (2026-11-27): read-only, and never written after it
        is handed out, since a completed tile makes a new grid."""
        grid = self._done_grids.get(page)
        return self._no_done_tiles if grid is None else grid

    def suppressed_codes(self, page: int) -> np.ndarray:
        return np.flatnonzero(self.done_grid(page).ravel()).astype(
            np.int64, copy=False)

    #: One pose per posed window -- the LATEST adopted, never the union.
    #: Unioning parent and revision over-claimed +860 done cells on e029
    #: and +588 on Xerox for revisions that sampled no pixel (ruling I3,
    #: 2026-08-23); the residual boundary sliver is UNMEASURED both ways.
    #: The probe is made in the asking window's frame, as the region map
    #: was, and kept per placed window for every asker: a region's frames
    #: are made from the one region by one fold at every level of a
    #: capture (`_fold_survey`), so their native origin and pitch, what
    #: the probe reads, are the same at every level (pinned in
    #: test_h3_done_check), and so is what a pose lands on.
    def _done_probe(self, wid: WindowId, frame: place.RegionFrame,
                    ) -> tuple[np.ndarray, np.ndarray]:
        generation = self._pose_gen.get(wid, 0)
        kept = self._done_probes.get(wid)
        if kept is not None and kept[0] == generation:
            return kept[1], kept[2]
        traced = sched_trace.TRACE.enabled  # the work meter, trace only
        mark = sched_trace.TRACE.work_begin() if traced else (0, 0)
        tile_codes, index = tiles.probe_done_tiles(
            wid[3], tuple(self._placements[wid].native_affine),
            frame.origin_native_yx, frame.pitch_native_px, self.row.tiles_yx)
        self._done_probes[wid] = (generation, tile_codes, index)
        if traced:
            sched_trace.TRACE.charge("done_probe", mark)
        return tile_codes, index

    def _done_marks(self, wid: WindowId, consulted: tuple[WindowId, ...],
                    ) -> tuple[np.ndarray, np.ndarray, list[tuple]]:
        """`wid`'s supported cells and those of them a consulted pose puts
        on a done tile of its own page, both over `wid`'s extent; and per
        consulted pose its page, tile codes, cell index over the overlap
        and the overlap's place in the extent (for a pose on a page with
        no done tile, its page alone: such a pose marks nothing)."""
        cy0, cx0, cy1, cx1 = wid[3]
        frame = self._frames[wid[:3]]
        support = frame.support_cells[cy0:cy1, cx0:cx1]
        marked = np.zeros(support.shape, bool)
        pieces: list[tuple] = []
        for other in consulted:
            page = self._placements[other].page
            grid = self._done_grids.get(page)
            if grid is None:
                pieces.append((page, None, None, None))
                continue
            tile_codes, index = self._done_probe(other, frame)
            oy0, ox0, oy1, ox1 = other[3]
            y0, y1 = max(cy0, oy0), min(cy1, oy1)
            x0, x1 = max(cx0, ox0), min(cx1, ox1)
            cells = index[y0 - oy0:y1 - oy0, x0 - ox0:x1 - ox0]
            mine = (slice(y0 - cy0, y1 - cy0), slice(x0 - cx0, x1 - cx0))
            marked[mine] |= tiles.done_tile_hits(tile_codes, grid)[cells]
            pieces.append((page, tile_codes, cells, mine))
        marked &= support
        return support, marked, pieces

    def _done_judge(self, wid: WindowId, consulted: tuple[WindowId, ...],
                    seen: int) -> _DoneAsk:
        support, marked, pieces = self._done_marks(wid, consulted)
        generations = tuple(self._pose_gen.get(other, 0)
                            for other in consulted)
        if place.done_covers(marked, support, (0, 0) + marked.shape):
            return _DoneAsk(True, consulted, generations, seen, ())
        # FALSE: what could turn it true without a pose moving is a tile
        # becoming done under an unmarked supported cell, through a pose
        # that reaches the cell; a page with no done tile yet waits on
        # any.  A cell no pose reaches waits on a placement.
        open_cells = support & ~marked
        waits: dict[int, list[np.ndarray] | None] = {}
        for page, tile_codes, cells, mine in pieces:
            if tile_codes is None:
                waits[page] = None
                continue
            here = open_cells[mine]
            if here.any():
                codes = tile_codes[np.unique(cells[here])]
                waits.setdefault(page, []).append(codes[codes >= 0])
        waiting: list[tuple] = []
        for page in sorted(waits):
            codes = waits[page]
            if codes is None:
                waiting.append((page, None, None))
                continue
            joined = np.unique(np.concatenate(codes))
            if joined.size:
                waiting.append((page, self._done_grids[page], joined))
        return _DoneAsk(False, consulted, generations, seen, tuple(waiting))

    def _done_ask_holds(self, wid: WindowId, ask: _DoneAsk,
                        placed: tuple[WindowId, ...]) -> bool:
        """Does `ask` still answer for `wid`?  A FALSE answer that holds is
        re-stamped with what was read, so the next ask reads less."""
        for other, generation in zip(ask.consulted, ask.generations):
            if self._pose_gen.get(other, 0) != generation:
                return False
        if ask.done:
            return True
        if any(_overlaps(wid[3], other[3]) for other in placed[ask.seen:]):
            return False
        moved = len(placed) != ask.seen
        waiting: list[tuple] = []
        for page, grid, codes in ask.waiting:
            standing = self._done_grids.get(page)
            if standing is not grid:
                if codes is None or standing.ravel()[codes].any():
                    return False
                grid, moved = standing, True
            waiting.append((page, grid, codes))
        if moved:
            self._done_asks[wid] = replace(ask, seen=len(placed),
                                           waiting=tuple(waiting))
        return True

    def window_extent_done(self, wid: WindowId) -> bool:
        """The pose-free half of the done gate: every supported cell of
        this window's extent already carries a certified tile, through
        the latest pose of a placed window of the region (any level)
        whose extent holds the cell; false for an extent with no
        supported cell.  Asked per window since 2026-11-27: only the
        placed windows overlapping this one are consulted, and the
        answer is kept while what it rests on stands (`_DoneAsk`)."""
        if not self._certificates or wid[:3] not in self._frames:
            return False
        placed = self._region_placed.get((wid[0], wid[2]), ())
        ask = self._done_asks.get(wid)
        traced = sched_trace.TRACE.enabled  # the work meter, trace only
        if ask is not None:
            mark = sched_trace.TRACE.work_begin() if traced else (0, 0)
            holds = self._done_ask_holds(wid, ask, placed)
            if traced:  # every kept answer checked, held or not
                sched_trace.TRACE.charge("done_hold", mark)
            if holds:
                return ask.done
        known, start = ((), 0) if ask is None else (ask.consulted, ask.seen)
        consulted = known + tuple(other for other in placed[start:]
                                  if _overlaps(wid[3], other[3]))
        mark = sched_trace.TRACE.work_begin() if traced else (0, 0)
        ask = self._done_judge(wid, consulted, len(placed))
        if traced:  # inclusive: the probes this judging made are in it
            sched_trace.TRACE.charge("done_judge", mark)
        self._done_asks[wid] = ask
        return ask.done

    def window_done_cells(self, wid: WindowId) -> np.ndarray | None:
        """The cells of this window's extent `window_extent_done` counts
        as done, or None where the region has no certificate, frame or
        placed window.  For the instruments (`measure/donegeo_*`); what
        the decode asks is `window_extent_done`."""
        placed = self._region_placed.get((wid[0], wid[2]), ())
        if not self._certificates or wid[:3] not in self._frames \
                or not placed:
            return None
        consulted = tuple(other for other in placed
                          if _overlaps(wid[3], other[3]))
        return self._done_marks(wid, consulted)[1]

    def _note_window_done(self, wid: WindowId, done: bool) -> None:
        """Record the done memo for one UNPLACED window (see __init__)."""
        self._window_done_seen[wid] = done
        region = self._window_done_region.setdefault((wid[0], wid[2]),
                                                      set())
        if done:
            region.add(wid)
        else:
            region.discard(wid)

    def reopened_done_windows(self, moved: WindowId) -> tuple[WindowId, ...]:
        """The unplaced windows of `moved`'s region last judged DONE that
        the region's current poses no longer cover, memo updated.

        Called by the placement fold once `moved`'s adopted affine has
        changed (or it placed): the pose-free verdict runs through the
        LATEST pose of every placed window, so a revision can SHRINK it,
        and a window suppressed on the old geometry has to hear that it
        is open again.  Only windows previously judged done are re-judged
        -- the opposite direction is found at the window's next wake --
        and of those only the ones whose extent overlaps `moved`'s
        (2026-11-27): a window's marks come from the poses overlapping
        it, every pose change re-judges the suppressed windows it
        reaches, and a certificate only adds marks, so a suppressed
        window `moved` does not reach is done still.  A window that has
        since PLACED leaves the memo: its own reach judges it now, and
        its place row retires on `placed`.
        """
        suppressed = self._window_done_region.get((moved[0], moved[2]))
        if not suppressed:
            return ()
        reopened: list[WindowId] = []
        for wid in sorted(suppressed):
            if wid in self._placements:
                suppressed.discard(wid)
                self._window_done_seen.pop(wid, None)
                continue
            if not _overlaps(wid[3], moved[3]):
                continue
            if not self.window_extent_done(wid):
                self._note_window_done(wid, False)
                reopened.append(wid)
        return tuple(reopened)

    def window_fully_done(self, wid: WindowId) -> bool:
        """True when every tile this window could still contribute
        evidence to is certified in EVERY stream of the coding.

        Such a window has nothing left to mint while the answer holds,
        so no row of it needs posing, sampling, refitting or revisiting.
        `done_grid` is the AND across streams — a tile with C and M
        certified and Y open is NOT done — and only grows, because
        certificates are terminal (`_fold_certificate` raises on a
        conflict and never removes one).  The answer is monotone in
        that frontier AT FIXED GEOMETRY ONLY.  The unplaced half is NOT
        monotone under a pose revision: its projection runs through the
        LATEST adopted pose of every placed window in the region, and a
        revision can shrink it, turning a done window open again.  That
        is why `place_sched.worker_stage` SUPPRESSES on this verdict
        instead of retiring (56928c45), and why the store keeps the
        done memo and emits `KEY_WINDOW_DONE` from
        `reopened_done_windows` when the projection moves.

        A placed window is judged on its exact tile reach, the derived
        cell maintained beside `page_cells` (window reach) and the
        evidence fit (evidence reach); that reach is a superset of the
        tiles its evidence covers, because the cover is cut from the
        same cells (`tiles.evidence_cover_cells` keeps a payload subset
        of `page_cells_yx`).  An unplaced one is judged pose-free on the
        projection above.  Tiles outside the page grid carry no payload
        and can never certify, so they are ignored — the supported-extent
        law of docs/DONE-GEOMETRY.md §4.6.
        """
        if not self._certificates:
            return False
        placement = self._placements.get(wid)
        if placement is None:
            done = self.window_extent_done(wid)
            self._note_window_done(wid, done)
            return done
        reach = (self._window_reach.get(wid, ())
                 + self._evidence_reach.get(wid, ()))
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

