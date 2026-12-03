from __future__ import annotations

import dataclasses
import functools
import tempfile
from collections.abc import Iterable
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver import data, engine
from holo.receiver.data import WindowId
from holo.receiver.lib import sawtooth_file
from holo.receiver.descriptor import WorkerBookmark
from holo.receiver.format import tile_codec
from holo.receiver.plugins import calibrate, color_model, place, place_pass
from holo.receiver.plugins import place_sched
from holo.receiver.plugins import color_region_head, refine

FORMAT_REF = "c3-k-r0550@7x7"
CAPTURE_ID = "cafebabe" * 8
EXTENT = (0, 0, 64, 64)
WINDOW_ID = (CAPTURE_ID, 0, 0, EXTENT)
PROBE_ORDINAL = 9999

#: Every store cell a fold writes, and only those: `cells_written` and
#: `store_snapshot` range over this list, so "exactly" in
#: test_h3_store_wakes means exactly over it.  Five groups stay out on
#: purpose: (1) the intake lanes `_rasters`, `_planes_by_lane` (written by
#: engine._start and `declare_planes`, never by a fold); (2) the
#: accounting `_account` (the merge's); (3) the view caches `_*_view`;
#: (4) the done check's caches `_done_probes`, `_done_asks` (and the
#: constant `_no_done_tiles`), which nothing decides on: written by the
#: check, on the read path and on the placement fold's (the fold's
#: re-opening asks the check, and the fold drops a window's ask when it
#: places), as the done memo is; (5) the done memo
#: `_window_done_seen`, `_window_done_region`, a memo written on a fold's
#: path (store.reopened_done_windows pops it under `_fold_placement`) and
#: kept out by its own comment in `_Store.__init__`.  2026-11-24
#: (whole-lane review, R5 B1): the last four, fold-written and missing
#: until then, appended.  2026-11-27 (MAIN-THREAD 4.3): the done grid is
#: a fold-written cell now, `_done_grids`, and `_pose_stamp` became
#: `_region_placed`; the caches `_done_grid_cache` and `_done_cells_cache`
#: are gone.
STORE_CELLS = (
    "_captures", "_levels", "_surveys", "_capture_steps", "_frames",
    "_plan_total", "_windows",
    "_ordinal_wid", "_place_stages", "_placements", "_page_cells",
    "_pose_gen", "_lattice_seeds", "_live_pages", "_lanes_on_page",
    "_region_pitch", "_region_sampling", "_evidence", "_region_ctx",
    "_color_rows", "_color_pops", "_pop_lanes", "_pooled_ctx",
    "_tile_cover_k", "_tile_cover_color", "_window_cover",
    "_color_row_cover", "_color_lane_assembled", "_color_lane_head",
    "_color_lane_head_fits", "_color_lane_fit_windows",
    "_certificates", "_equations", "_attempt_outcomes",
    "_attempt_latest", "_attempt_ever_failed_footing", "_tile_lane_generation",
    "_union_generation",
    "_plane_fields", "_field_observations", "_evidence_revision",
    "_region_placed", "_lane_page_wids", "_window_reach", "_evidence_reach",
    "_done_grids")


@functools.cache
def _run_root() -> tempfile.TemporaryDirectory:
    """One temporary root a process for the benches' run dirs, removed
    when the process exits (2026-11-24, whole-lane review R1 row 13: a
    bare `tempfile.mkdtemp` run dir stayed behind in $TMPDIR, one per
    engine built; the sixty-odd callers in twenty modules keep their
    calls, so the helper owns the cleanup instead of a `tmp_path`)."""
    return tempfile.TemporaryDirectory(prefix="h3-benches-")


def bench_run_dir(prefix: str = "h3-facts-") -> Path:
    """A fresh, empty run dir of its own under the process's root."""
    return Path(tempfile.mkdtemp(prefix=prefix, dir=_run_root().name))


def new_engine(workers: int = 1) -> engine._Engine:
    request = data.DecodeRequest(
        scans=(Path("scan.tiff"),), dpis=(1200.0,), format_ref=FORMAT_REF,
        max_pages=1, workers=workers, complete=False, no_close=False,
        diag_port=None, run_dir=bench_run_dir())
    return engine._Engine(request, [])


def tile_cells(size: int = 64) -> np.ndarray:
    grid = np.stack(np.meshgrid(np.arange(size), np.arange(size),
                                indexing="ij"), axis=-1)
    return grid.reshape(-1, 2).astype(np.int64)


def capture() -> data.Capture:
    level = data.Level(index=0, ppc=Fraction(4), scale=Fraction(1),
                       shape_px=(4096, 4096), label="l0")
    return data.Capture(
        capture_id=CAPTURE_ID, path=Path("scan.tiff"), dpi=1200.0,
        shape_px=(4096, 4096), channels=1, platen_backing=0.9,
        levels=(level,), plane_dir=Path("planes"))


def survey() -> data.CaptureSurvey:
    region = data.Region(
        capture_id=CAPTURE_ID, region_index=0, origin_yx=(0, 0), step_px=32,
        cells=np.ones((16, 16), bool), extent_px=(2048, 2048),
        area_mm2=100.0, median_tensor_score=1.0)
    return data.CaptureSurvey(capture_id=CAPTURE_ID, regions=(region,),
                              pitch_class=Fraction(1, 300), pitch_px=4.0)


def capture_steps(capture_id: str = CAPTURE_ID) -> data.CaptureSteps:
    """A small profile on both axes at the fact's widths, over the survey's
    one region (`survey`), as a file gives it: two row lines (a loss of one
    dot and a gain of one dot), one column line, a gain of k - 1 = 2 dots,
    and one joint on each scan axis, a loss at its loss size and a gain at
    its doubled size (STEP-TERMS-PLAN section 3); each axis's cell size by
    the format's formula (`sawtooth_file.mean_cell_px`) on the survey's
    pitch."""
    region = survey().regions[0]
    rows = step_axis(
        polylines=([[0.0, 95.5], [2047.0, 96.5]],
                   [[0.0, 1023.5], [1024.0, 1024.0], [2047.0, 1025.5]]),
        region=(0, 0), dots=(1, 1), sign=(1, -1),
        joint_position_px=(511.5,), joint_size_px=(2.0,))
    cols = step_axis(polylines=([[0.0, 703.5], [2047.0, 701.5]],),
                     region=(0,), dots=(2,), sign=(-1,),
                     joint_position_px=(1279.5,), joint_size_px=(-2.0,))
    return steps_fact(capture_id, 3, (region,), rows, cols,
                      device_px=(survey().pitch_px,) * 2)


def step_axis(*, polylines: Iterable[object] = (), region: Iterable[int] = (),
              dots: Iterable[int] = (), sign: Iterable[int] = (),
              joint_position_px: Iterable[float] = (),
              joint_size_px: Iterable[float] = ()) -> data.StepAxis:
    """One axis of the fact from records ALREADY IN NATIVE PX BY CENTRE,
    at the fact's widths (`data.StepAxis`).  No conversion happens here."""
    lines = [list(values) for values in (region, dots, sign)]
    shapes = [np.asarray(points, np.float64).reshape(-1, 2)
              for points in polylines]
    joints = [list(values) for values in (joint_position_px, joint_size_px)]
    if {len(column) for column in lines} - {len(shapes)} \
            or len({len(column) for column in joints}) > 1:
        raise ValueError("step_axis: the per-line and per-joint columns "
                         "must each have one entry per line and joint")
    region_, dots_, sign_ = lines
    position_, size_ = joints
    return data.StepAxis(
        polylines=tuple(points.astype(np.float32) for points in shapes),
        region=np.asarray(region_, np.int16),
        dots=np.asarray(dots_, np.int8), sign=np.asarray(sign_, np.int8),
        joint_position_px=np.asarray(position_, np.float32),
        joint_size_px=np.asarray(size_, np.float32))


def steps_fact(capture_id: str, k: int, regions: Iterable[object],
               rows: data.StepAxis, cols: data.StepAxis, *,
               device_px: tuple[float, float] | None = None,
               cell_px: dict[tuple[int, str], float] | None = None,
               ) -> data.CaptureSteps:
    """The fact over `regions` (each with `region_index`, `origin_yx` and
    `extent_px`, as `data.Region`), its axes `rows` and `cols`, and per
    region and axis its cell size: `cell_px[(index, axis)]` where given;
    else, with `device_px` (per axis, rows then cols), the format's formula
    on that device size over the region's own lines of the axis where any
    stands (`sawtooth_file.mean_cell_px`, as a writer gives it); else none
    (NaN)."""
    regions = tuple(regions)
    cells = []
    for region in regions:
        index = int(region.region_index)
        row = []
        for side, (name, axis) in enumerate((("rows", rows),
                                             ("cols", cols))):
            mine = [SimpleNamespace(dots=int(d), sign=int(s))
                    for r, d, s in zip(axis.region, axis.dots, axis.sign)
                    if int(r) == index]
            if cell_px is not None and (index, name) in cell_px:
                row.append(float(cell_px[(index, name)]))
            elif device_px is not None and mine:
                row.append(sawtooth_file.mean_cell_px(
                    device_px[side], mine, k, float(region.extent_px[side])))
            else:
                row.append(np.nan)
        cells.append(row)
    return data.CaptureSteps(
        capture_id=capture_id, k=int(k),
        region_index=np.asarray([r.region_index for r in regions], np.int16),
        region_origin_yx=np.asarray([r.origin_yx for r in regions],
                                    np.int64).reshape(-1, 2),
        region_extent_px=np.asarray([r.extent_px for r in regions],
                                    np.int64).reshape(-1, 2),
        cell_px=np.asarray(cells, np.float64).reshape(-1, 2),
        rows=rows, cols=cols)


def sawtooth_file_of(capture: sawtooth_file.CaptureEntry,
                     declared: sawtooth_file.Declared, regions: Iterable[object],
                     lines: dict[str, Iterable[tuple]],
                     joints: dict[str, Iterable[tuple]] | None = None, *,
                     device_px: dict[tuple[int, str], float] | None = None,
                     verdict: str = "",
                     notes: dict[str, object] | None = None,
                     ) -> sawtooth_file.SawtoothFile:
    """A sawtooth file's content as a writer builds it: over `regions`
    (each with `region_index`, `origin_yx` and `extent_px`, as
    `data.Region`), per axis name the `lines` as `(points, region index,
    dots, sign)` (native px by centre, `[cross, along]`) and the `joints`
    as `(position, size)`; every axis measured, with `verdict`; per region
    and axis its `device_px[(index, axis)]` (absent: none) and, where a
    line stands, the cell size by the format's formula on that device size,
    else on the declared cell (`sawtooth_file.mean_cell_px`)."""
    regions = tuple(regions)
    joints = joints or {}
    device_px = device_px or {}

    def axis_entry(region: object, side: int, name: str
                   ) -> sawtooth_file.AxisEntry:
        index = int(region.region_index)
        mine = []
        for points, line_region, dots, sign in lines.get(name, ()):
            if int(line_region) != index:
                continue
            polyline = np.asarray(points, np.float64).reshape(-1, 2).copy()
            polyline.setflags(write=False)
            mine.append(sawtooth_file.LineEntry(polyline=polyline,
                                                dots=int(dots),
                                                sign=int(sign)))
        device = device_px.get((index, name))
        cell = (sawtooth_file.mean_cell_px(
            declared.cell_px if device is None else device, mine,
            declared.cell_dots, float(region.extent_px[side]))
            if mine else None)
        return sawtooth_file.AxisEntry(
            measured=True, reason="", verdict=verdict, device_px=device,
            cell_px=cell, lines=tuple(mine))

    return sawtooth_file.SawtoothFile(
        capture=capture, declared=declared,
        regions=tuple(sawtooth_file.RegionEntry(
            index=int(region.region_index),
            origin_yx=(int(region.origin_yx[0]), int(region.origin_yx[1])),
            extent_px=(int(region.extent_px[0]), int(region.extent_px[1])),
            rows=axis_entry(region, 0, "rows"),
            cols=axis_entry(region, 1, "cols")) for region in regions),
        joints_rows=tuple(sawtooth_file.JointEntry(float(p), float(z))
                          for p, z in joints.get("rows", ())),
        joints_cols=tuple(sawtooth_file.JointEntry(float(p), float(z))
                          for p, z in joints.get("cols", ())),
        notes=dict(notes or {}))


def window(wid: tuple = WINDOW_ID,
           ordinal: int = PROBE_ORDINAL) -> data.Window:
    return data.Window(
        window_id=wid, capture_id=wid[0], level_index=wid[1],
        region_index=wid[2], extent_cells=wid[3],
        supported_cells=64 * 64, depth=0, lane_depth=0, ordinal=ordinal)


def placement(wid: tuple = WINDOW_ID, route: str = "word", page: int = 0,
              origin_yx: tuple[float, float] = (0.0, 0.0),
              pitch_px: float = 4.0,
              quality: float = 0.0) -> data.Placement:
    return data.Placement(
        window_id=wid, capture_id=wid[0], level_index=wid[1],
        region_index=wid[2], patch_ordinal=0, page=page, rot_k=0,
        page_origin_yx=(0, 0),
        native_affine=(4.0, 0.0, origin_yx[0], 0.0, 4.0, origin_yx[1]),
        pitch_px=pitch_px, route=route,
        # the stored width (data.Placement): every fixture placement
        # carries what `place_pass.local_cells_of` mints, so the suite reads
        # the poses production writes
        local_cells_yx=tile_cells().astype(np.int16),
        quality=quality)


def evidence(wid: tuple = WINDOW_ID, loss: float | None = 0.1,
             ctx_adopted: bool = False, printed: float = 1.0,
             score: float = 0.0, accepted: bool = True,
             cells: np.ndarray | None = None) -> data.WindowEvidence:
    page_cells = tile_cells() if cells is None else np.asarray(cells,
                                                               np.int64)
    n = page_cells.shape[0]
    return data.WindowEvidence(
        window_id=wid, capture_id=wid[0], level_index=wid[1],
        region_index=wid[2], patch_ordinal=0, page=0,
        page_cells_yx=page_cells,
        scores=np.full(n, score, np.float32),
        reference_values=np.zeros(n, np.int8),
        knots=np.zeros(2, np.float32), probs=np.zeros(2, np.float32),
        n_search=0, marginal_llr=np.zeros(n, np.float32),
        printed_llr=np.full(n, printed, np.float32), accepted=accepted,
        refusal_reason="", heldout_logloss=loss, ctx_adopted=ctx_adopted)


def place_outcome(outcome: str = "accepted",
                  wid: tuple = WINDOW_ID) -> place_sched.PlaceOutcome:
    result = place_pass.WindowPassResult(
        outcome=outcome, route="word", placement=None, lattice_seed=None,
        tried_now=("probe",), stage_spent=None, wide_spent=False,
        cold_spent=None, hypotheses=1, events=())
    return place_sched.PlaceOutcome(window_id=wid, result=result)


def lattice_seed(support_cells: int = 10,
                 window_ordinal: int = 0) -> data.LatticeSeed:
    return data.LatticeSeed(
        capture_id=CAPTURE_ID, level_index=0, region_index=0,
        rows=np.zeros((2, 2), np.float64), support_cells=support_cells,
        window_ordinal=window_ordinal)


def region_ctx(adopted: bool = True, offset: float = 0.0,
               validation_logloss: float | None = None) -> data.RegionCtx:
    return data.RegionCtx(
        capture_id=CAPTURE_ID, level_index=0, region_index=0,
        offsets=np.full(4, offset, np.float32), adopted=adopted,
        reason="probe", validation_logloss=validation_logloss)


def ctx_outcome(adopted: bool = True, offset: float = 0.0,
                validation_logloss: float | None = None
                ) -> calibrate.CtxOutcome:
    return calibrate.CtxOutcome(
        region_key=(CAPTURE_ID, 0, 0),
        ctx=region_ctx(adopted, offset, validation_logloss))


def refine_outcome(adopted: bool = True,
                   shift: float = 8.0) -> refine.RefineOutcome:
    revision = refine.Revision(
        adopted=adopted, reason="probe",
        affine=(4.0, 0.0, shift, 0.0, 4.0, shift))
    return refine.RefineOutcome(window_id=WINDOW_ID, revision=revision)


def color_row(loss: float = 0.2) -> data.ColorEvidenceRow:
    cells = tile_cells()
    return data.ColorEvidenceRow(
        capture_id=CAPTURE_ID, level_index=0, patch_ordinal=0, page=0,
        page_cells_yx=cells,
        values=np.zeros((cells.shape[0], 3), np.float32),
        heldout_logloss=loss)


def lane_head() -> color_region_head.LaneHead:
    rng = np.random.default_rng(20260830)
    states = np.repeat(np.arange(8), 8)
    bits = tile_codec.states_to_planes(states.astype(np.uint8))
    features = (0.9 - 0.6 * bits.astype(np.float64)
                + rng.normal(0.0, 0.02, bits.shape))
    fit = color_region_head.DetectorFit(
        model=color_model.fit_qda(features, states, 8), detector=None,
        heldout_loss=0.2, word_heldout_loss=0.2, dust_heldout_loss=0.2,
        heldout_scores=None, heldout_states=None, heldout_keys=None)
    return color_region_head.LaneHead(fit, 6.0, 255.0, False, 0)


def color_lane_fit(head_fitted: bool = True,
                   assembled: tuple[int, ...] = (0,),
                   ) -> color_region_head.ColorLaneFit:
    return color_region_head.ColorLaneFit(
        capture_id=CAPTURE_ID, level_index=0, page=0,
        assembled=assembled, head_fitted=head_fitted,
        head=lane_head() if head_fitted else None)


def color_ctx_population(capture_id: str = CAPTURE_ID, page: int = 0,
                         rung: str = "4", n_rows: int = 240,
                         level_index: int = 0,
                         offset: float = 0.0) -> data.ColorCtxPopulation:
    index = np.arange(n_rows, dtype=np.int64)
    keys = np.stack((index // 16, index % 16), axis=-1)
    scores = (np.outer(index % 8, np.ones(8)) * 0.01
              + np.arange(8) * 0.1 + offset).astype(np.float32)
    return data.ColorCtxPopulation(
        capture_id=capture_id, level_index=level_index, page=page, rung=rung,
        keys_pyx=keys, scores=scores,
        states=(index % 8).astype(np.int8),
        kinds=(index % 2).astype(np.int8),
        bins=np.stack((index % 9, (index + 1) % 9, (index + 2) % 9),
                      axis=-1).astype(np.int8),
        search=(index % 2 == 0))


def pooled_color_ctx(adopted: bool = True, page: int = 0, rung: str = "4",
                     n_lanes: int = 2, n_rows: int = 480,
                     offset: float = 0.25,
                     validation_logloss: float | None = 0.5,
                     ) -> data.PooledColorCtx:
    return data.PooledColorCtx(
        page=page, rung=rung,
        offsets=np.full((8, 3, 9), offset, np.float64),
        applied=np.ones((8, 3), np.bool_), adopted=adopted, reason="probe",
        n_lanes=n_lanes, n_rows=n_rows,
        validation_logloss=validation_logloss)


def plane_field(plane: int = 2, page: int = 0, ordinal: int = 1,
                delta_dots: float = 0.4, uncertainty_dots: float = 0.1,
                tiles_yx: tuple[int, int] = (7, 7)) -> data.PlaneField:
    delta = np.zeros(tiles_yx + (2,), np.float64)
    delta[..., 0] = delta_dots
    return data.PlaneField(
        page=page, plane=plane, delta_dots_xy=delta,
        support=np.ones(tiles_yx, np.float64),
        uncertainty_dots=np.full(tiles_yx, uncertainty_dots, np.float64),
        n_observations=64, n_captures=1, ordinal=ordinal)


def field_observations(capture_id: str = CAPTURE_ID, page: int = 0,
                       revision: int = 8,
                       generation: int = 1, delta_dots: float = 0.4,
                       codes: tuple[int, ...] = (0, 1),
                       plane: int = 2,
                       wid: WindowId = WINDOW_ID,
                       ) -> data.FieldObservations:
    n = len(codes)
    delta = np.zeros((n, 2), np.float64)
    delta[:, 0] = delta_dots
    return data.FieldObservations(
        capture_id=capture_id, page=page,
        tile_code=np.asarray(codes, np.int64),
        plane=np.full(n, plane, np.int64), delta_dots_xy=delta,
        measured_xy=np.ones((n, 2), bool),
        weight=np.ones(n, np.float64),
        source=np.full(n, 1, np.int64),
        window=np.zeros(n, np.int64), window_ids=(wid,),
        window_generation=np.asarray([generation], np.int64),
        revision=revision)


def evidence_revision(capture_id: str = CAPTURE_ID, page: int = 1,
                      revision: int = 3) -> data.EvidenceRevision:
    return data.EvidenceRevision(capture_id=capture_id, page=page,
                                 revision=revision)


def certificate(page: int = 0, ty: int = 0, tx: int = 0,
                bit: int = 0) -> data.Certificate:
    bits = np.zeros(8, np.uint8)
    bits[0] = np.uint8(bit)
    return data.Certificate(page=page, ty=ty, tx=tx, stream_id="main",
                            user_bits=bits, source="tiles/scan")


def attempt(outcome: str = "attempted_failed") -> data.AttemptFact:
    return data.AttemptFact(
        page=0, ty=0, tx=0, stream_id="main", stage="scan", outcome=outcome,
        n_informative=100, n_iters=60, syndrome_ok=False, crc_ok=False,
        components=((CAPTURE_ID, 0),))


BUILD = {
    "Capture": capture,
    "CaptureSurvey": survey,
    "CaptureSteps": capture_steps,
    "Window": window,
    "Placement": lambda: placement(page=1),
    "PlaceOutcome": place_outcome,
    "LatticeSeed": lattice_seed,
    "WindowEvidence": evidence,
    "CtxOutcome": ctx_outcome,
    "RefineOutcome": refine_outcome,
    "ColorEvidenceRow": color_row,
    "ColorLaneFit": color_lane_fit,
    "ColorCtxPopulation": color_ctx_population,
    "PooledColorCtx": pooled_color_ctx,
    "Certificate": lambda: certificate(page=1),
    "AttemptFact": attempt,
    "PlaneField": plane_field,
    "FieldObservations": field_observations,
    "EvidenceRevision": evidence_revision,
}

PREREQUISITES = {
    "Capture": (),
    "CaptureSurvey": ("Capture",),
    # the profile's fold looks its capture up, as the survey's does
    "CaptureSteps": ("Capture",),
    "Window": ("Capture",),
    "Placement": ("Capture", "Window"),
    "PlaceOutcome": ("Capture", "Window"),
    "LatticeSeed": (),
    "WindowEvidence": ("Capture", "Window"),
    # the ctx row's write is the DECISION plus the catch-up over the
    # region's standing rows (2026-10-03): a fixture with no row there
    # would measure a decision that corrects nothing
    "CtxOutcome": ("Capture", "Window", "WindowEvidence"),
    "RefineOutcome": ("Capture", "Window", "Placement"),
    "ColorEvidenceRow": ("Capture", "Window"),
    "ColorLaneFit": (),
    "ColorCtxPopulation": (),
    "PooledColorCtx": (),
    # the certificate is seeded with a window PLACED on its own page:
    # a certificate advances the evidence revision of every capture
    # standing on that face (I12), and a fixture with no window there
    # would measure the write map of a page nobody is reading
    "Certificate": ("Capture", "Window", "Placement"),
    # an attempt reads a DECLARED lane: the fold keys its failure by
    # the lane's footing (2026-10-03), which is the capture's level
    "AttemptFact": ("Capture",),
    "PlaneField": (),
    "FieldObservations": (),
    "EvidenceRevision": (),
}


def _signature(value: object, keep: list) -> object:
    keep.append(value)
    if isinstance(value, dict):
        return tuple(sorted((repr(key), _signature(item, keep))
                            for key, item in value.items()))
    if isinstance(value, (set, frozenset)):
        return tuple(sorted(repr(item) for item in value))
    if isinstance(value, tuple):
        return tuple(_signature(item, keep) for item in value)
    if isinstance(value, np.ndarray):
        return (value.shape, str(value.dtype), value.tobytes())
    if (dataclasses.is_dataclass(value)
            and not value.__dataclass_params__.frozen):
        return repr(value)
    return id(value)


def store_snapshot(store: object) -> tuple[dict, list]:
    keep: list = []
    return ({name: _signature(getattr(store, name), keep)
             for name in STORE_CELLS}, keep)


def cells_written(before: dict, after: dict) -> tuple[str, ...]:
    return tuple(name for name in STORE_CELLS
                 if before[name] != after[name])


def declare_planes(instance: engine._Engine,
                   capture_id: str = CAPTURE_ID) -> engine._Engine:
    """The capture's native plane declared to the store, as a decode's
    intake declares every capture's (`engine._Engine._start`: the raster
    and its lane), for a prepare that reads the lane's planes.  No fold
    reads it.  The file is never opened: such a prepare gets the raster,
    not its pixels."""
    raster = data.PlaneRaster(capture_id=capture_id, level_index=0,
                              plane="g", path=Path("planes/l0-g.npy"),
                              shape_px=(4096, 4096))
    instance._rasters = tuple(instance._rasters) + (raster,)
    lane = (raster.capture_id, raster.level_index)
    instance._planes_by_lane.setdefault(lane, {})[raster.plane] = raster
    return instance


def start_as_decode(instance: engine._Engine, capture: data.Capture,
                    planes: Iterable[str],
                    monkeypatch: pytest.MonkeyPatch) -> engine._Engine:
    """`instance` started as a decode starts (`_start`), its intake
    replaced by `capture` alone with `planes` declared on its native level
    (the last); the bench starter of test_h3_steps_facts and
    test_h3_sawtooth_file."""
    native = capture.levels[-1]
    rasters = tuple(data.PlaneRaster(
        capture_id=capture.capture_id, level_index=native.index, plane=plane,
        path=Path(f"planes/{plane}.npy"), shape_px=capture.shape_px)
        for plane in planes)
    monkeypatch.setattr(engine, "_intake_run",
                        lambda request, row: ((capture,), rasters, ()))
    instance._start()
    return instance


def frozen_survey_fold(store: engine._Engine,
                       fact: data.CaptureSurvey) -> None:
    """`store_folds._fold_survey` as it stood before STEP-TERMS-PLAN F1
    (ce0ae405), body for body: the reference every mint test of the
    profile is held to (`test_h3_steps_facts`)."""
    store._surveys[fact.capture_id] = fact
    capture = store._captures[fact.capture_id]
    for level in capture.levels:
        base = 0
        for region in fact.regions:
            frame = place.region_frame(region, level, store.row.pitch_in,
                                       capture.dpi, capture.platen_backing)
            if frame is None:
                continue
            key = (fact.capture_id, level.index, region.region_index)
            store._frames[key] = frame
            plan = place.window_plan(frame, level.index, base)
            base += len(plan)
            for window in plan:
                store._ingest(window)
        store._plan_total[(fact.capture_id, level.index)] = base


def seated_windows(store: engine._Engine) -> list:
    """The place births in the order the engine seated them (the
    WorkerSeated events)."""
    return [event.subject for event in store._events
            if isinstance(event, data.WorkerSeated)
            and event.plugin == "place"]


def minted(store: engine._Engine) -> tuple:
    """What a mint wrote, by value: the windows, the ordinals, the plan
    totals, the frames' keys and the seating order."""
    return (tuple(store.window(wid) for wid in store.windows()),
            dict(store._ordinal_wid), dict(store._plan_total),
            sorted(store._frames), seated_windows(store))


def seeded_engine(fact_name: str) -> engine._Engine:
    instance = new_engine()
    for prerequisite in PREREQUISITES[fact_name]:
        instance._ingest(BUILD[prerequisite]())
    return instance


class Wakes:
    """The wake probe: it records every worker the engine pushes and
    subscribes probe bookmarks to any keys (moved 2026-11-24 from
    test_h3_store_wakes and test_h3_cell_classes, where it stood twice
    verbatim; whole-lane review R7 row 11)."""

    def __init__(self, engine: object) -> None:
        self.engine = engine
        self.pushed: list = []
        engine._push_worker = self.pushed.append

    def subscribe(self, *keys: tuple) -> WorkerBookmark:
        subject = ("probe", len(self.engine._bookmarks))
        worker = WorkerBookmark(plugin="probe", subject=subject, reads=keys)
        self.engine._bookmarks[("probe", subject)] = worker
        self.engine._register_reads(worker, keys)
        return worker


def wakes(fact_name: str) -> tuple[engine._Engine, Wakes]:
    """`seeded_engine(fact_name)` and its wake probe."""
    instance = seeded_engine(fact_name)
    return instance, Wakes(instance)


def fold_write_map() -> dict[str, tuple[str, ...]]:
    written: dict[str, tuple[str, ...]] = {}
    for fact_name in BUILD:
        instance = seeded_engine(fact_name)
        before, _hold_before = store_snapshot(instance)
        instance._fold(BUILD[fact_name]())
        after, _hold_after = store_snapshot(instance)
        written[fact_name] = cells_written(before, after)
    return written
