from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping

import numpy as np

from .. import sched_trace
from ..data import (
    CalibrateAdopted,
    Certificate,
    ColorCtxPopulation,
    ColorEvidenceRow,
    JobResult,
    Placement,
    PlaneField,
    PlaneRaster,
    WindowRows,
)
from ..data import WindowId
from ..descriptor import (
    FactKey,
    Job,
    KEY_LANE_POSES,
    KEY_PAGE_CERTS,
    KEY_PLANE_FIELD,
    KEY_POOLED_CTX,
    PluginDescriptor,
    Subject,
)
from ..format import pilots, tile_codec
from ..format.identity import (
    Family,
    FormatRow,
    SiteGeometry,
)
from ..lib import aperture, page_map
from . import color_model
from . import color_region_anchor as anchor
from . import color_region_ctx as ctx
from .color_region_head import (
    ColorLaneFit,
    LaneHead,
    OwnerSelection,
    StackConfig,
    evidence_with_divisor,
    fit_region_stack,
    owner_selection,
    window_loss,
)

PLUGIN: str = "color"
STAGE_COLOR: str = "calibrate"
STAGE_COLOR_REFIT: str = "color_refit"
#: Assembly fires in the calibrate class (15+rung) applying the STANDING
#: head; only a re-fit pays 160 x head fits performed, floored at one, and
#: the growth fits of 2026-11-22 share the assembly price.
#: Splitting the two moved colour certificate latency from 95.2% to
#: 10.6% of placement.  conversion_docs/ARMS-2026-08-31.md:147-154.
COLOR_COST: int = 15
COLOR_REFIT_COST: int = 160
RUNG_COST: int = 2
#: The growth rule (2026-11-22, the owner's ruling on the study
#: docs/COLOUR-HEAD-2026-11-21.md): while the lane has assembly debt, a
#: wake refits the head over the whole lane-page instead of assembling
#: once the lane's placed windows number at least this factor times the
#: windows the lane's last fit covered. About log2(N) fits at
#: first-work price, their total cpu about twice the last one's; the head is
#: measured saturated by about 64 windows on page 7 (§9 there).
GROWTH_FACTOR: int = 2
PRICES: tuple[tuple[str, int], ...] = ((STAGE_COLOR, COLOR_COST),
                                       (STAGE_COLOR_REFIT, COLOR_REFIT_COST))
TILE: int = pilots.TILE_CELLS
TileKey = tuple[int, int, int, str]
Projection = tuple[np.ndarray, np.ndarray]


@dataclass(frozen=True)
class RegionWindow:
    """One placed window's pose, in both frames it is ever read in.

    `pose` is the `Pose` that `map_window` gets from
    `page_map.pose_for` for this window's placement, the very object: it
    maps the window's LOCAL cell index to the pixel at that cell's
    centre, with the placement's terms.  `scan_points_yx` is
    computed from it once, through `page_map.to_pixels`;
    `anchor.window_points` takes the corners of a crop from it; the
    colour refinement starts from it.  `rotation` is the local-cell ->
    page-cell quarter-turn the placement stands at, and `page_linear`
    is the PAGE-cell -> pixel 2x2 — `pose.matrix() @ rotation.T`, the
    matrix `lib/page_map` displaces a page-axis field through.  All
    three are composed once here rather than re-derived per consumer:
    a reader that re-composed one would be re-deciding the frame.

    Two pitches ride here and differ in general.  `pitch_px` is the
    placement's own over the level's scale as a float (the placement's
    is `page_map.native_pitch_px` of its native affine, written at birth
    and at every revision), and is what the halo and the read aperture
    take.  `pose.pitch_px` is `page_map.pitch_of` the pose's 2 x 2, and
    no reader of the window uses it.

    `local_cells_yx` is the placement's own list narrowed to the cells
    that land on the page, and it is int64 where the stored pose is
    int16 (`data.Placement`): this window is rebuilt per job and never
    stored, so it carries the width its readers do arithmetic in
    instead of the width the snapshot pays for.
    """

    patch_ordinal: int
    window_id: tuple[str, int, int, tuple[int, int, int, int]]
    page: int
    local_cells_yx: np.ndarray
    page_cells_yx: np.ndarray
    scan_points_yx: np.ndarray
    shape_yx_cells: tuple[int, int]
    pose: page_map.Pose
    pitch_px: float
    rotation: np.ndarray
    page_linear: np.ndarray


@dataclass(frozen=True)
class PlacedWindow:
    """What `map_window` reads to make a window's `RegionWindow`, taken
    from the store on the engine thread at a prepare (`placed_window`):
    the placement standing at the pop, its level's scale and the page's
    shape in cells, references and numbers only.  A placement is a frozen
    fact a revision replaces and never writes, so the job that maps this
    later maps the pose the pop saw (2026-11-27, MAIN-THREAD-2026-11-27
    section 4.5: the mapping left the engine thread for the jobs)."""

    window_id: WindowId
    placement: Placement
    scale: Fraction
    page_shape_yx_cells: tuple[int, int]


#: A plan's window as a prepare captured it, or already mapped where an
#: instrument or a test hands `RegionWindow`s in; `window_of` makes either
#: a `RegionWindow`, and a job calls it as its first work.
WindowSource = RegionWindow | PlacedWindow


from .color_sites import (
    cargo_cell_mask,
    cargo_site_mask,
    cell_dots_of,
    certified_projection,
    emission_mask,
    suppressed_tile_codes,
)


#: The provenance law: a cell is KNOWN from format truth (word/dust) or
#: from a prior-barrier certificate's re-encoded frame, and from
#: nothing else.  Detector marginals and candidate decisions are not
#: knowledge.  docs/RECEIVE-DESIGN.md 6.2a.
def build_window_rows(
    row: FormatRow,
    geometry: SiteGeometry,
    window: RegionWindow,
    certificates: Mapping[TileKey, Certificate],
    memo: dict[tuple[int, int, int], Projection | None],
) -> WindowRows:
    cells = np.asarray(window.page_cells_yx, np.int64)
    states, kinds = color_model.reference_states(
        row, geometry, window.page, cells)
    resolved = states.copy()
    bits = np.zeros((resolved.size, 3), np.uint8)
    known = np.zeros((resolved.size, 3), np.bool_)
    furniture = resolved >= 0
    if np.any(furniture):
        bits[furniture] = tile_codec.states_to_planes(
            resolved[furniture])
        known[furniture] = True
    tiles_x = row.tiles_yx[1]
    tile_code = (cells[:, 0] // TILE) * tiles_x + cells[:, 1] // TILE
    for code in np.unique(tile_code):
        ty, tx = divmod(int(code), tiles_x)
        address = (window.page, ty, tx)
        if address not in memo:
            memo[address] = certified_projection(
                row, geometry, window.page, ty, tx, certificates)
        projection = memo[address]
        if projection is None:
            continue
        projected_bits, projected_known = projection
        selected = np.flatnonzero(tile_code == code)
        local_y = cells[selected, 0] % TILE
        local_x = cells[selected, 1] % TILE
        tile_bits = projected_bits[local_y, local_x]
        tile_known = projected_known[local_y, local_x]
        selected_bits = bits[selected]
        selected_bits[tile_known] = tile_bits[tile_known]
        bits[selected] = selected_bits
        known[selected] |= tile_known
    complete = known.all(axis=1)
    if np.any(complete):
        resolved[complete] = tile_codec.planes_to_states(
            bits[complete]).astype(np.int8)
    return WindowRows(
        patch_ordinal=window.patch_ordinal,
        window_id=window.window_id,
        page=window.page,
        local_cells_yx=np.asarray(window.local_cells_yx, np.int64),
        page_cells_yx=cells,
        scan_points_yx=np.asarray(window.scan_points_yx, np.float64),
        states=resolved,
        furniture_kind=kinds,
        known_component_bits=bits,
        known_component_mask=known,
        heldout_logloss=None,
    )


PlaneFields = tuple[PlaneField | None, ...]
# a caller that derives its sampling offsets from cell POSITION is handed
# the rows instead of having to reproduce their order (see row_offsets)
# It answers per PLANE and never with a bare None: that spelling belongs
# to the page (see row_offsets), and a window borrowing it would take the
# whole region's corrected arm away with it.
OffsetsOf = Callable[[WindowRows], tuple[np.ndarray | None, ...]]


def field_revision_of(fields: PlaneFields | None) -> int:
    """The revision the page's standing field was solved at.

    The solve stamps every plane it publishes with the evidence revision
    it was fitted at (design §2.7, I12), so the page's revision is the
    number the facts themselves carry and nothing has to be recounted
    downstream.  Zero is "no field stands here", which is also what a
    head fitted before the page's first solve records.

    `store.field_revision(page)` is the same reduction over the same
    facts, and every caller that HAS a store uses it; this is the
    spelling for the pure job functions, which are handed the fields and
    never the store.
    """
    if fields is None:
        return 0
    return max((int(field.ordinal) for field in fields
                if field is not None), default=0)


def field_offsets(fields: PlaneFields | None,
                  page_cells_yx: np.ndarray,
                  ) -> tuple[np.ndarray | None, ...] | None:
    """Evaluate a page's standing per-plane fields at these cells.

    Returns the per-plane (N, 2) sampling offsets in PAGE-axis dots that
    `anchor.features_at` consumes, through the one mapping.  None means
    no plane of this page has been solved yet, and then there is no
    corrected arm to fit or to apply: the lane reads at the pose, which
    is what a zero field means anyway (design §2.3).
    """
    if fields is None:
        return None
    entries = tuple(
        None if field is None
        else page_map.plane_delta_dots(field, page_cells_yx)
        for field in fields)
    return None if all(entry is None for entry in entries) else entries


def row_offsets(offsets_override: Mapping[
                    int, tuple[np.ndarray | None, ...]] | None,
                fields: PlaneFields | None, rows: WindowRows,
                offsets_of: OffsetsOf | None = None,
                ) -> tuple[np.ndarray | None, ...] | None:
    """The per-plane sampling offsets one window's rows are read at.

    Three tiers, most specific first.  A MAPPING keyed by patch ordinal
    is the historical seam and must align row-for-row with the rows the
    caller knows this window will build.  A CALLABLE is handed the rows
    themselves, so a caller that computes its offsets from cell POSITION
    — an arm fitting a local affine, say — cannot misalign them; it is
    the seam `plugins/swim.py` uses.  With neither, the page's standing
    plane fields answer.

    `None` here is the PAGE's answer and not a window's: no plane of this
    page is solved, so there is no second arm to fit anywhere and
    `build_region_inputs` drops it for the whole region.  A window with
    nothing of its own to say answers with per-plane Nones instead and is
    read at its own pose, which leaves the region's arm standing.
    """
    if offsets_override is not None:
        return offsets_override.get(rows.patch_ordinal)
    if offsets_of is not None:
        return offsets_of(rows)
    return field_offsets(fields, rows.page_cells_yx)


def build_label_rows(
    row: FormatRow,
    geometry: SiteGeometry,
    window: RegionWindow,
) -> WindowRows | None:
    cells = np.asarray(window.page_cells_yx, np.int64)
    states, kinds = color_model.reference_states(
        row, geometry, window.page, cells)
    keep = np.flatnonzero(kinds >= 0)
    if not keep.size:
        return None
    site_states = states[keep]
    return WindowRows(
        patch_ordinal=window.patch_ordinal,
        window_id=window.window_id,
        page=window.page,
        local_cells_yx=np.asarray(
            window.local_cells_yx, np.int64)[keep],
        page_cells_yx=cells[keep],
        scan_points_yx=np.asarray(
            window.scan_points_yx, np.float64)[keep],
        states=site_states,
        furniture_kind=kinds[keep],
        known_component_bits=tile_codec.states_to_planes(site_states),
        known_component_mask=np.ones((keep.size, 3), np.bool_),
        heldout_logloss=None,
    )


def region_job(
    row: FormatRow,
    geometry: SiteGeometry,
    windows: tuple[WindowSource, ...],
    label_windows: tuple[WindowSource, ...],
    planes: tuple[PlaneRaster, PlaneRaster, PlaneRaster],
    certificates: Mapping[TileKey, Certificate],
    config: StackConfig,
    capture_id: str,
    level_index: int,
    offsets_override: Mapping[
        int, tuple[np.ndarray | None, np.ndarray | None,
                   np.ndarray | None]] | None = None,
    pool_rung: str | None = None,
    pooled: ctx.ContextHead | None = None,
    plane_fields: PlaneFields | None = None,
    offsets_of: OffsetsOf | None = None,
    growth: bool = False,
) -> JobResult:
    started = time.thread_time()
    windows = windows_of(windows)
    label_windows = windows_of(label_windows)
    covered = tuple(window.patch_ordinal
                    for window in windows + label_windows)
    inputs = build_region_inputs(
        row, geometry, windows, label_windows, planes, certificates,
        capture_id, level_index, offsets_override, plane_fields,
        offsets_of)
    pool_id = inputs.pool_id
    page = inputs.page
    if inputs.fully_certified:
        event = CalibrateAdopted(
            capture=capture_id, pool_id=pool_id, adopted=True,
            reason="fully_certified_pruned")
        pruned = ColorLaneFit(capture_id, level_index, page, covered,
                              False, None, growth)
        return JobResult((pruned,), (event,),
                         time.thread_time() - started)
    payload_rows = inputs.payload_rows
    emission_by_row = inputs.emission_by_row
    stack = fit_region_stack(
        row, inputs.selection, inputs.row_tuple, inputs.base_tuple,
        inputs.corrected, emission_by_row, config, pooled=pooled,
        publish_labels=pool_rung is not None)
    if stack.selected is None:
        event = CalibrateAdopted(
            capture=capture_id, pool_id=pool_id, adopted=False,
            reason=stack.refusal_reason)
        refused = ColorLaneFit(capture_id, level_index, page, covered,
                               True, None, growth)
        return JobResult((refused,), (event,),
                         time.thread_time() - started)
    fit = stack.selected
    facts: list[object] = []
    for ordinal, (rows, emit) in enumerate(
            zip(payload_rows, emission_by_row)):
        if not np.any(emit):
            continue
        features = stack.features[ordinal]
        bins = (
            None if stack.context_bins is None
            else stack.context_bins[ordinal][emit])
        values, _divisor_column = evidence_with_divisor(
            fit, features[emit], bins)
        facts.append(ColorEvidenceRow(
            capture_id=capture_id,
            level_index=level_index,
            patch_ordinal=rows.patch_ordinal,
            page=page,
            page_cells_yx=rows.page_cells_yx[emit],
            values=np.asarray(values, np.float32),
            heldout_logloss=window_loss(
                fit.model, rows, features, fit.heldout_loss,
                row.state_ids),
        ))
    if stack.labels is not None and pool_rung is not None:
        facts.append(ColorCtxPopulation(
            capture_id=capture_id,
            level_index=level_index,
            page=page,
            rung=pool_rung,
            keys_pyx=stack.labels.keys_pyx,
            scores=stack.labels.scores,
            states=stack.labels.states,
            kinds=stack.labels.kinds,
            bins=stack.labels.bins,
            search=stack.labels.search))
    facts.append(ColorLaneFit(
        capture_id, level_index, page, covered, True,
        LaneHead(fit, inputs.pitch_px, inputs.divisor, stack.adopted,
                 field_revision_of(plane_fields)),
        growth))
    reason = "pooled_head" if stack.pooled_adopted else "accepted"
    event = CalibrateAdopted(
        capture=capture_id, pool_id=pool_id, adopted=True,
        reason=reason + "_growth" if growth else reason)
    return JobResult(
        tuple(facts), (event,), time.thread_time() - started)


@dataclass(frozen=True)
class RegionInputs:
    pool_id: str
    page: int
    fully_certified: bool
    payload_rows: tuple[WindowRows, ...]
    emission_by_row: tuple[np.ndarray, ...]
    row_tuple: tuple[WindowRows, ...]
    base_tuple: tuple[np.ndarray, ...]
    corrected: tuple[np.ndarray, ...] | None
    selection: OwnerSelection
    # the region frame a fit is made in — what a later window must be
    # read through for the head to mean anything
    pitch_px: float = 0.0
    divisor: float = 1.0


def build_region_inputs(
    row: FormatRow,
    geometry: SiteGeometry,
    windows: tuple[RegionWindow, ...],
    label_windows: tuple[RegionWindow, ...],
    planes: tuple[PlaneRaster, PlaneRaster, PlaneRaster],
    certificates: Mapping[TileKey, Certificate],
    capture_id: str,
    level_index: int,
    offsets_override: Mapping[
        int, tuple[np.ndarray | None, np.ndarray | None,
                   np.ndarray | None]] | None = None,
    plane_fields: PlaneFields | None = None,
    offsets_of: OffsetsOf | None = None,
) -> RegionInputs:
    page = windows[0].page
    ordered = tuple(sorted(
        windows, key=lambda window: window.patch_ordinal))
    labels_ordered = tuple(sorted(
        label_windows, key=lambda window: window.patch_ordinal))
    pool_id = f"{PLUGIN}/{capture_id[:12]}/l{level_index:02d}/p{page}"
    suppressed = suppressed_tile_codes(row, certificates, page)
    site_mask = cargo_site_mask(geometry)
    emits = tuple(
        emission_mask(row, window.page_cells_yx, suppressed)
        for window in ordered)
    opens = tuple(
        bool(np.any(
            cargo_cell_mask(site_mask, window.page_cells_yx) & emit))
        for window, emit in zip(ordered, emits))
    if not any(opens):
        return RegionInputs(pool_id, page, True, (), (), (), (), None,
                            owner_selection(()))
    # Keyed by ADDRESS alone, which is only sound because the certificate
    # snapshot is frozen for the life of this job.  A memo reused across
    # snapshots would hand back stale projections as known bits.
    memo: dict[tuple[int, int, int], Projection | None] = {}
    payload_rows: list[WindowRows] = []
    payload_windows: list[RegionWindow] = []
    emission_by_row: list[np.ndarray] = []
    label_rows: list[WindowRows] = []
    label_row_windows: list[RegionWindow] = []
    for window, emit, is_open in zip(ordered, emits, opens):
        if not is_open:
            label = build_label_rows(row, geometry, window)
            if label is not None:
                label_rows.append(label)
                label_row_windows.append(window)
            continue
        payload_rows.append(
            build_window_rows(row, geometry, window, certificates, memo))
        payload_windows.append(window)
        emission_by_row.append(emit)
    for window in labels_ordered:
        label = build_label_rows(row, geometry, window)
        if label is not None:
            label_rows.append(label)
            label_row_windows.append(window)
    # PAYLOAD ROWS FIRST, then label rows.  Three consumers index the
    # fit's per-window arrays by that ordinal -- the emission loop, the
    # context bins, and deployment_saturation's leading slice -- so
    # reordering here silently reads the wrong windows.
    row_tuple = tuple(payload_rows) + tuple(label_rows)
    row_windows = tuple(payload_windows) + tuple(label_row_windows)
    # The region-pooled median INCLUDING label windows.  The aperture and
    # halo integers derive from it, so computing it from payload rows only
    # shifts the filter by a pixel on some regions and un-pins the read.
    # 09-detect-calibrate-k.md:404-407.
    pitch_px = float(np.median(tuple(
        window.pitch_px for window in ordered + labels_ordered)))
    plane_arrays: anchor.Planes = (
        planes[0].open(), planes[1].open(), planes[2].open())
    halo = anchor.window_halo(pitch_px)
    width = aperture.width_px(pitch_px)
    crop_windows = {
        window.patch_ordinal: window
        for window in ordered + labels_ordered
    }
    # One divisor probe for the whole region: 255 if any crop exceeds 1.5,
    # else 1 (u8 in, reflectance out).  A per-window probe would split one
    # region's photometric scale.  10-colour-heads.md:414-415.  The probe
    # cuts the read's own crops, so it takes their lookup coordinates.
    divisor = anchor.native_divisor(tuple(
        anchor.crop_maximum(
            plane_arrays,
            aperture.lookup_yx(
                anchor.window_points(window.shape_yx_cells, window.pose),
                width),
            halo)
        for window in crop_windows.values()))
    base_tuple = tuple(
        base_features(plane_arrays, crop_windows[rows.patch_ordinal],
                      rows.scan_points_yx, pitch_px, divisor)
        for rows in row_tuple)
    cell_dots = cell_dots_of(row)
    # The corrected arm IS the field-corrected read: where no plane of
    # this page has a field yet there is no second arm to fit, the head
    # is the base one and `adopted` is false.  What adjudicates the two
    # where both exist is the held-out gate below, unchanged.
    offsets_by_row = tuple(
        row_offsets(offsets_override, plane_fields, rows, offsets_of)
        for rows in row_tuple)
    corrected_rows = tuple(
        None if offsets is None
        else anchor.features_at(
            plane_arrays, rows, window.page_linear, offsets, cell_dots,
            pitch_px, divisor)
        for rows, window, offsets in zip(row_tuple, row_windows,
                                         offsets_by_row))
    corrected = (
        None
        if any(entry is None for entry in corrected_rows)
        else tuple(entry for entry in corrected_rows if entry is not None)
    )
    return RegionInputs(
        pool_id=pool_id,
        page=page,
        fully_certified=False,
        payload_rows=tuple(payload_rows),
        emission_by_row=tuple(emission_by_row),
        row_tuple=row_tuple,
        base_tuple=base_tuple,
        corrected=corrected,
        selection=owner_selection(row_tuple),
        pitch_px=pitch_px,
        divisor=divisor,
    )


def head_features(head: LaneHead, planes: anchor.Planes,
                  rows: WindowRows, window: RegionWindow,
                  cell_dots: int,
                  plane_fields: PlaneFields | None) -> np.ndarray | None:
    """Sample one window the way the standing head was fitted.

    The frame is the head's, and the page field is part of that frame:
    `prepare_color` reaches this stage only while the standing revision
    IS the head's own (W8 R-D, review F6), so the fields handed in here
    are the fields the detector was fitted against.  A newer field is a
    refit, never an assembly.
    """
    offsets = row_offsets(None, plane_fields, rows)
    if head.corrected and offsets is not None:
        return anchor.features_at(
            planes, rows, window.page_linear, offsets, cell_dots,
            head.pitch_px, head.divisor)
    return base_features(planes, window, rows.scan_points_yx,
                         head.pitch_px, head.divisor)


def base_features(planes: anchor.Planes, window: RegionWindow,
                  scan_points_yx: np.ndarray, pitch_px: float,
                  divisor: float) -> np.ndarray:
    """The base arm: one window's scan points read at its pose.

    The crop is cut around the window's own points with
    `anchor.window_halo`, and both the crop and the read take lookup
    coordinates at the read aperture of `pitch_px` (`lib/aperture`).
    The fit (`build_region_inputs`) and the assembly (`head_features`)
    read the base arm through this one call.
    """
    width = aperture.width_px(pitch_px)
    return anchor.crop_features(
        anchor.native_crop(
            planes,
            aperture.lookup_yx(
                anchor.window_points(window.shape_yx_cells, window.pose),
                width),
            anchor.window_halo(pitch_px)),
        aperture.lookup_yx(scan_points_yx, width), pitch_px, divisor)


def assembly_job(
    row: FormatRow,
    geometry: SiteGeometry,
    head: LaneHead,
    windows: tuple[WindowSource, ...],
    planes: tuple[PlaneRaster, PlaneRaster, PlaneRaster],
    certificates: Mapping[TileKey, Certificate],
    capture_id: str,
    level_index: int,
    plane_fields: PlaneFields | None = None,
    *,
    reason: str = "assembled",
) -> JobResult:
    """First evidence for windows the lane has never assembled.

    The standing head is APPLIED, never re-fitted, and the region frame
    rides with it, so these windows are read in the feature space the
    fit was made in. Only the debt windows are sampled — that is what
    makes this the lane's cheap stage. Context bins are counted over
    the debt windows alone, so a cell whose eight neighbours are not
    all in this batch reads with no context offset; the next genuine
    re-fit sees the whole lane and replaces every row written here.

    A fire that fits nothing has no context population to publish and
    no pooled head to weigh: both belong to the fit, and every fit
    still does them.

    ``reason`` is the success event's: ``assembled``, or
    ``assembled_after_refused_growth`` when the fire is the fallback of
    a refused growth fit (`prepare_color`), so the record tells the two
    apart. A fully certified batch says ``assembled_fully_certified``.
    """
    started = time.thread_time()
    windows = windows_of(windows)
    page = windows[0].page
    ordered = tuple(sorted(
        windows, key=lambda window: window.patch_ordinal))
    pool_id = f"{PLUGIN}/{capture_id[:12]}/l{level_index:02d}/p{page}"
    lane_fit = ColorLaneFit(
        capture_id, level_index, page,
        tuple(window.patch_ordinal for window in ordered), False, None)
    suppressed = suppressed_tile_codes(row, certificates, page)
    site_mask = cargo_site_mask(geometry)
    memo: dict[tuple[int, int, int], Projection | None] = {}
    open_rows: list[WindowRows] = []
    open_windows: list[RegionWindow] = []
    open_emits: list[np.ndarray] = []
    for window in ordered:
        emit = emission_mask(row, window.page_cells_yx, suppressed)
        if not np.any(
                cargo_cell_mask(site_mask, window.page_cells_yx) & emit):
            continue
        open_rows.append(
            build_window_rows(row, geometry, window, certificates, memo))
        open_windows.append(window)
        open_emits.append(emit)
    if not open_rows:
        event = CalibrateAdopted(
            capture=capture_id, pool_id=pool_id, adopted=True,
            reason="assembled_fully_certified")
        return JobResult((lane_fit,), (event,),
                         time.thread_time() - started)
    plane_arrays: anchor.Planes = (
        planes[0].open(), planes[1].open(), planes[2].open())
    cell_dots = cell_dots_of(row)
    features = tuple(
        head_features(head, plane_arrays, rows, window, cell_dots,
                      plane_fields)
        for rows, window in zip(open_rows, open_windows))
    fit = head.fit
    context_bins: tuple[np.ndarray, ...] | None = None
    if fit.context is not None and all(
            entry is not None for entry in features):
        context_bins = ctx.region_context_bins(
            tuple(open_rows),
            lambda ordinal: evidence_with_divisor(
                fit, features[ordinal], None)[0],
            fit.detector is not None, row.state_ids)
    facts: list[object] = []
    for ordinal, (rows, emit) in enumerate(zip(open_rows, open_emits)):
        sampled = features[ordinal]
        if sampled is None or not np.any(emit):
            continue
        bins = (None if context_bins is None
                else context_bins[ordinal][emit])
        values, _divisor_column = evidence_with_divisor(
            fit, sampled[emit], bins)
        facts.append(ColorEvidenceRow(
            capture_id=capture_id,
            level_index=level_index,
            patch_ordinal=rows.patch_ordinal,
            page=page,
            page_cells_yx=rows.page_cells_yx[emit],
            values=np.asarray(values, np.float32),
            heldout_logloss=window_loss(
                fit.model, rows, sampled, fit.heldout_loss,
                row.state_ids),
        ))
    facts.append(lane_fit)
    event = CalibrateAdopted(
        capture=capture_id, pool_id=pool_id, adopted=True,
        reason=reason)
    return JobResult(
        tuple(facts), (event,), time.thread_time() - started)


def placed_window(store: object, wid: WindowId) -> PlacedWindow:
    """The engine thread's half of the mapping: what `map_window` reads,
    off the store as it stands at this prepare.  An unplaced window is
    refused here, on the engine thread, as the mapping refused it when
    it ran in the prepare."""
    placement = store.placement(wid)
    if placement is None:
        raise ValueError(f"window {wid!r} has no placement to map")
    return PlacedWindow(wid, placement,
                        store.level(wid[0], wid[1]).scale,
                        store.row.cells_yx)


def map_window(placed: PlacedWindow) -> RegionWindow:
    """The job's half: the window's cells on the page and in scan
    pixels, a pure function of what `placed_window` captured."""
    placement = placed.placement
    wid = placed.window_id
    extent = wid[3]
    shape = (extent[2] - extent[0], extent[3] - extent[1])
    frame = page_map.CellFrame.window_cells(placement.rot_k, shape,
                                            placement.page_origin_yx)
    page_cells, local_cells = frame.on_page(placement.local_cells_yx,
                                            placed.page_shape_yx_cells)
    scale = placed.scale
    level_terms = page_map.level_affine(placement.native_affine, scale)
    pose = page_map.pose_for(placement, frame, scale)
    points = page_map.to_pixels(pose, local_cells)
    return RegionWindow(
        patch_ordinal=placement.patch_ordinal,
        window_id=wid,
        page=placement.page,
        local_cells_yx=local_cells,
        page_cells_yx=page_cells,
        scan_points_yx=points,
        shape_yx_cells=shape,
        pose=pose,
        pitch_px=placement.pitch_px / float(scale),
        rotation=frame.turn_matrix(),
        page_linear=level_terms[:, :2])


def region_window(store: object, wid: WindowId) -> RegionWindow:
    """One window mapped off the store at once, for the instruments and
    the tests; the rows' prepares capture (`placed_window`) and their
    jobs map (`window_of`)."""
    return map_window(placed_window(store, wid))


def window_of(source: WindowSource) -> RegionWindow:
    return map_window(source) if isinstance(source, PlacedWindow) else source


def windows_of(sources: Sequence[WindowSource]) -> tuple[RegionWindow, ...]:
    return tuple(window_of(source) for source in sources)


def pooled_head_of(store: object,
                   subject: Subject) -> ctx.ContextHead | None:
    cell = store.pooled_color_ctx(pooled_key(store, subject))
    if cell is None or not cell.adopted:
        return None
    return ctx.ContextHead(np.asarray(cell.offsets, np.float64),
                           np.asarray(cell.applied, np.bool_))


def pools_this_lane(store: object) -> bool:
    """A lane publishes its context population, and consults the pooled
    head, only where a second capture could ever pair with it."""
    return store.pooled_ctx_enabled() and len(store.captures()) > 1


def pooled_key(store: object, subject: Subject) -> tuple[int, str]:
    capture_id, level_index, page = subject
    return store.pooled_ctx_key(capture_id, level_index, page)


def prepare_color(store: object, subject: Subject,
                  stage: str) -> Job | None:
    capture_id, level_index, page = subject
    lane = (capture_id, level_index, page)
    wids = store.lane_page_windows(capture_id, level_index, page)
    if not wids:
        return None
    plane_rasters = store.rgb_planes((capture_id, level_index))
    certificates = store.certificates()
    row = store.row
    site_geometry = store.geometry
    fields = store.page_plane_fields(page)
    head = store.color_lane_head(lane)
    debt = store.color_lane_debt(lane) if stage == STAGE_COLOR else ()
    fit_windows = int(store.color_lane_fit_windows(lane))
    # Trace only (sched_trace, DEFAULT OFF), never acted on: a PROXY,
    # not the fit's real input -- the lane shape, its debt, the head-fit
    # ordinal, the field revision, the label population and the fit
    # basis.  What a refit is fitted to is the whole certificate set,
    # which cannot be digested on the engine thread at this price.
    if sched_trace.TRACE.enabled:
        sched_trace.TRACE.note_input(
            "color_lane", (stage, repr(lane), len(wids), len(debt),
                           int(store.color_lane_head_fits(lane)),
                           int(store.field_revision(page)),
                           len(certificates), fit_windows))
    growth = False
    assemble: Callable[..., JobResult] | None = None
    if head is not None and debt and not refit_owed(
            head, store.field_revision(page)):
        # The growth rule: a head fitted on few windows is first work
        # still, and the lane refits it at this price once its placed
        # windows have doubled since the last fit; below that, the
        # standing head is applied.
        growth = growth_owed(fit_windows, len(wids))
        owed = tuple(placed_window(store, wid) for wid in debt)

        def assemble(reason: str = "assembled") -> JobResult:
            return assembly_job(
                row, site_geometry, head, owed, plane_rasters,
                certificates, capture_id, level_index,
                plane_fields=fields, reason=reason)

        if not growth:
            return assemble
    windows = tuple(placed_window(store, wid) for wid in wids)
    config = StackConfig()
    pools = pools_this_lane(store)
    pool_rung = pooled_key(store, subject)[1] if pools else None
    pooled = pooled_head_of(store, subject) if pools else None

    def job() -> JobResult:
        result = region_job(
            row, site_geometry, windows, (), plane_rasters,
            certificates, config, capture_id, level_index,
            pool_rung=pool_rung, pooled=pooled,
            plane_fields=fields, growth=growth)
        if assemble is None or not fit_refused(result):
            return result
        # A refused growth fit may not leave the debt windows unread: the
        # standing head reads them as the assembly it displaced would
        # have.  Both facts fold: the refusal sets the lane's fit basis,
        # the assembly covers the debt and writes its rows under a
        # reason of its own, so the record never shows it as a plain one.
        fallback = assemble("assembled_after_refused_growth")
        return JobResult(result.facts + fallback.facts,
                         result.events + fallback.events,
                         result.cpu_s + fallback.cpu_s)

    return job


def fit_refused(result: JobResult) -> bool:
    """Did this fire run the fit and come back with no head?"""
    return any(isinstance(fact, ColorLaneFit) and fact.head_fitted
               and fact.head is None for fact in result.facts)


def growth_owed(fit_windows: int, placed_windows: int) -> bool:
    """Has the lane outgrown its last fit?

    True once the lane-page's placed windows number at least
    `GROWTH_FACTOR` times ``fit_windows``, the FIT BASIS: the store's
    count of the windows the lane's last fit covered
    (`color_lane_fit_windows`), zero before any fit (then the lane has
    no head and fits anyway), and set by every fit, so a refused fit of
    either kind moves it and no growth fit is owed again before the next
    doubling. The fire this decides is a `region_job` over the whole
    lane-page at the assembly price, with `ColorLaneFit.growth` set,
    which the fold keeps out of the re-fit ordinal
    (`store_folds_color._fold_color_lane_fit`).  A lane whose every tile
    is certified prunes its growth fit before any raster is read, at
    every wake, which is what its assembly would have done.
    """
    return (fit_windows > 0
            and placed_windows >= GROWTH_FACTOR * fit_windows)


def _color_subjects(store: object, fact: object) -> tuple[Subject, ...]:
    if store.row.family is Family.K:
        return ()
    return ((fact.capture_id, fact.level_index, fact.page),)


def _color_reads(store: object, subject: Subject) -> tuple[FactKey, ...]:
    keys: tuple[FactKey, ...] = ((KEY_LANE_POSES,) + tuple(subject),
                                 (KEY_PAGE_CERTS, subject[2]))
    keys = keys + tuple((KEY_PLANE_FIELD, int(subject[2]), plane)
                        for plane in range(3))
    if not store.pooled_ctx_enabled():
        return keys
    return keys + ((KEY_POOLED_CTX,) + pooled_key(store, subject),)


def _color_eligible(store: object, subject: Subject) -> bool:
    capture_id, level_index, page = subject
    return bool(store.lane_page_window_count(capture_id, level_index, page))


def _color_never_retire(store: object, subject: Subject) -> str | None:
    return None


def refit_owed(head: LaneHead, field_revision: int) -> bool:
    """Does this head owe a refit to the page's standing field?

    R-D's consumer clause: a consumer records the field revision it was
    fitted with and owes a refit whenever the standing revision differs
    (design §2.7, §2.8).  Not "is newer" — differs: a field that moved
    is a different feature space whichever direction its revision went.
    """
    return head.field_revision != int(field_revision)


def _color_stage(store: object, subject: Subject) -> str | None:
    """Assembly debt is the cheap stage; a settled lane re-fits.

    A window the lane has never assembled is FIRST work, not a re-fit:
    it prices at the assembly rung so it lands ahead of cold placement
    instead of behind it. Only once every placed window is covered does
    a wake mean what the re-fit price is for — fitting the head again,
    over the whole lane, because its evidence, its certificates, its
    plane fields or its pooled head moved.

    A REFIT DEBT OUTRANKS AN ASSEMBLY DEBT (W8 R-D, review F6). A new
    window and a field publication arriving together used to leave the
    lane assembling: the cheap stage covered the window, clearing that
    debt woke nobody, and the head went on reading the page through a
    detector fitted in the old feature space. The two debts are
    different states and only a fit clears the second one.
    """
    lane = tuple(subject)
    head = store.color_lane_head(lane)
    if head is not None and refit_owed(head,
                                       store.field_revision(subject[2])):
        return STAGE_COLOR_REFIT
    if store.color_lane_debt(lane):
        return STAGE_COLOR
    return STAGE_COLOR_REFIT


def _color_cost(store: object, subject: Subject, stage: str,
                attempts: int, last_cost: int) -> int:
    """The re-fit ordinal counts head fits, never fires.

    ``attempts`` is the bookmark's fire count, and assembly fires are
    fires — pricing off it would let cheap assembly work escalate the
    price of the fit it never performed. The lane's own count of head
    fits is the ordinal instead, and a lane that has never fitted still
    pays a full first re-fit.
    """
    if stage != STAGE_COLOR_REFIT:
        return COLOR_COST + RUNG_COST * subject[1]
    fits = max(1, store.color_lane_head_fits(tuple(subject)))
    return COLOR_REFIT_COST * fits + RUNG_COST * subject[1]


COLOR_DESCRIPTOR = PluginDescriptor(
    name="color",
    subject_kind="lane",
    born_by=(Placement,),
    subjects_of=_color_subjects,
    reads=_color_reads,
    eligible=_color_eligible,
    stage=_color_stage,
    cost=_color_cost,
    retire=_color_never_retire,
    prepare=prepare_color,
    produces=(ColorEvidenceRow, ColorCtxPopulation, ColorLaneFit),
    prices=PRICES,
)
