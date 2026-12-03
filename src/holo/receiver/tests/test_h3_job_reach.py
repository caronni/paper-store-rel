"""What a job closure captures (MAIN-THREAD-2026-11-27 sections 4.4, 4.5
and 5).

THE CONTRACT (API.md, "jobs are pure functions over frozen snapshots"):
no job reads the store or the scheduler trace.  The batch of 2026-11-27
moved work from `prepare` into the job closures of the tile rows that
cut in the job (tiles.scan, tiles.union, tiles.retry, tiles.cond) and of
the colour-side rows that map their windows in the job (the colour row's
fit, growth and assembly, refine.color, tiles.local's K and colour arms,
tiles.planek and its label lane, tiles.swim, the field collection,
tiles.uplift).  A closure that took the store, the trace or a cell the
engine thread goes on writing would let a job on the pool read the store
while the engine thread folds into it.

THE TEST.  Each row is driven from its real prepare on the planting of
test_h3_tile_cuts_job (`_h3_cut_bench`) or test_h3_window_mapping_jobs
(`_h3_mapping_bench`), with only its gates stubbed, once with the trace
off and once with a real `SchedTrace` armed.  Two things are added to
every planting before the prepare runs.  The colour-side plantings
carry one certificate more, on a tile no row here reads, so that the
certificate table a prepare captures is the store's and not the empty
one it hands out before any.  And every planting is given the done
check's kept state, made by the check itself (`_keep_done_state`): a
probe, an ask and a region's placed windows, so that the identity test
on them has something to catch.  The job the prepare returns is walked
without being called (`_h3_closure_walk.reach`), and nothing it reaches
may be:

- the engine the prepare was given, or any store;
- `sched_trace.TRACE`, or any `SchedTrace` or `NullTrace` (or a fold
  recorder of theirs);
- by identity, the store's own mutable state, found by walking
  everything the store holds (`_h3_closure_walk.store_state`): its
  dicts, lists and sets at every depth, the arrays it keeps bare and
  writable, its non-frozen records (the bookmarks, the place stages,
  the boards); and the done check's kept state (the probes, the asks
  and what they hold, each region's placed windows).  The empty tuple
  is CPython's one object and is no state of anybody's;
- a WRITABLE numpy array that no frozen fact or record of the store
  holds.

THE ARRAY LINE, and why it is the right one.  What must never be
reachable is an array the engine thread writes later.  A test cannot see
"later", so the line is drawn on what the store is allowed to write: the
store writes its own cells, and never a fact.  The facts are frozen
dataclasses (`data.Placement`, `WindowEvidence`, `ColorEvidenceRow`,
`Certificate`, the lane head), and so are the format's tables built
once with the store (`FormatRow`, `SiteGeometry`); a fold replaces a
cell's fact with a new one and writes no fact's array in place
(store.py and store_folds*.py, read 2026-11-27), so an array a fact
holds is never written after the pop.  An array is therefore allowed
when it is read-only, or when it is, BY IDENTITY, an array one of the
store's frozen facts or records holds (found by walking them); an array
the store keeps bare in its own containers is the store's cell, and is
refused even read through a record the prepare built or through a
read-only view (the walk follows `.base`).  Which path the walk met an
array by does not matter.  A scratch array a prepare made for its job
is neither, and is refused too: no row has one today, and a prepare
that wants one makes it read-only at no cost.

Every case also says which fire its planting reaches (`arms`, functions
the walk must meet), so that a case whose gate fell through to another
arm, or to no job at all, fails instead of passing on the wrong closure.
"""
from __future__ import annotations

import dataclasses
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import engine, sched_trace, sched_trace_folds
from holo.receiver.plugins import (color_arms, color_refine, color_region,
                                   fields_collect, local_ctx, place,
                                   plane_k, swim, tiles, uplift)
from holo.receiver.store import _Store
from holo.receiver.tests import _h3_closure_walk, _h3_facts
from holo.receiver.tests import _h3_cut_bench as cut
from holo.receiver.tests import _h3_mapping_bench as mapping

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion is an identity, a type or an array flag.

Prepared = tuple[engine._Engine, Callable[[], object]]


@dataclasses.dataclass(frozen=True)
class Row:
    """One row: its planting and prepare, and the functions its fire is
    made of (`module:qualname`), which the walk must reach."""
    name: str
    plant: Callable[[pytest.MonkeyPatch], Prepared]
    arms: tuple[str, ...]


def _cut_row(name: str) -> Callable[[pytest.MonkeyPatch], Prepared]:
    def plant(monkeypatch: pytest.MonkeyPatch) -> Prepared:
        bench = {row.name: row for row in cut.four_rows()}[name]
        return bench.store, bench.prepare
    return plant


def _colour_store(format_ref: str = mapping.COLOR_FORMAT_REF,
                  ) -> engine._Engine:
    """The mapping planting with one certificate on a tile no row here
    reads (tile (3, 3), the coding's first stream): the certificate table
    a prepare captures is then the store's own, not the empty one it
    hands out before any certificate, so a table that were a live view
    of the store's would be caught."""
    store = mapping.mapping_engine(format_ref)
    store._ingest(dataclasses.replace(
        _h3_facts.certificate(0, 3, 3),
        stream_id=store.row.streams[0].stream_id))
    return store


def _colour_fit(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    return store, lambda: color_region.prepare_color(
        store, mapping.LANE_PAGE, color_region.STAGE_COLOR_REFIT)


#: a second placed window of the lane-page, not yet assembled
SECOND_WID = (mapping.CAPTURE_ID, 0, 0, (64, 0, 128, 64))


def _colour_growth(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    """A head fitted on one window, two placed: the lane has doubled since
    its fit, so the assembly stage fires a growth fit, which carries the
    assembly of the debt as its fallback."""
    store = _colour_store()
    store._ingest(_h3_facts.window(wid=SECOND_WID, ordinal=1))
    store._ingest(dataclasses.replace(
        _h3_facts.placement(SECOND_WID, quality=1.0), patch_ordinal=1))
    store._ingest(_h3_facts.color_lane_fit(assembled=(0,)))
    assert store.color_lane_debt(mapping.LANE_PAGE) == (SECOND_WID,)
    return store, lambda: color_region.prepare_color(
        store, mapping.LANE_PAGE, color_region.STAGE_COLOR)


def _colour_assembly(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    """test_h3_window_mapping_jobs's: a standing head that covered no
    window, so the window is debt and no growth fit is owed."""
    store = _colour_store()
    store._ingest(_h3_facts.color_lane_fit(assembled=()))
    return store, lambda: color_region.prepare_color(
        store, mapping.LANE_PAGE, color_region.STAGE_COLOR)


def _refine_color(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    streams = tuple(stream.stream_id for stream in store.row.streams)
    store._ingest(dataclasses.replace(_h3_facts.certificate(0, 0, 0),
                                      stream_id=streams[0]))
    mapping.stub_method(monkeypatch, store, "rgb_planes",
                        lambda _self, lane: mapping.ZEROS)
    return store, lambda: color_refine.prepare_color_refine(
        store, mapping.WID, color_refine.STAGE_REFINE)


def _local_colour(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    mapping.tile_gates(monkeypatch, store, armed=("C",))
    return store, lambda: local_ctx.prepare_local(
        store, (0, 0, 0, mapping.PPC), local_ctx.STAGE_LOCAL)


def _local_k(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    """The K arm on the tile cuts' K cover, its gates answered as the
    colour arm's are."""
    store = cut.planted("k")
    mapping.tile_gates(monkeypatch, store, armed=("main",))
    return store, lambda: local_ctx.prepare_local(
        store, (0, 0, 0, cut.PPC), local_ctx.STAGE_LOCAL)


def _planek(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    mapping.tile_gates(monkeypatch, store)
    return store, lambda: plane_k.prepare_planek(
        store, (0, 0, 0, "C", mapping.PPC), plane_k.STAGE_PLANEK)


def _planek_label(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store(mapping.LABEL_FORMAT_REF)
    mapping.tile_gates(monkeypatch, store)
    stream_id = store.row.streams[0].stream_id
    return store, lambda: plane_k.prepare_planek(
        store, (0, 0, 0, stream_id, mapping.PPC), plane_k.STAGE_PLANEK)


def _swim(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    mapping.tile_gates(monkeypatch, store, armed=("C",))
    return store, lambda: swim.prepare_swim(
        store, (0, 0, 0, mapping.PPC), swim.STAGE_SWIM)


def _collect(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    return store, lambda: fields_collect.prepare_collect(
        store, (mapping.CAPTURE_ID, 0), fields_collect.STAGE_COLLECT)


def _uplift(monkeypatch: pytest.MonkeyPatch) -> Prepared:
    store = _colour_store()
    # its targets are the residue of the tiles the window covers
    monkeypatch.setattr(uplift, "lane_targets",
                        lambda *args: ((0, 0, ("C",)),))
    return store, lambda: uplift.prepare_uplift(
        store, mapping.LANE_PAGE + (color_arms.UPLIFT_ARM_A3,),
        uplift.STAGE_A3)


#: Every row the batch moved work into, a case each.  None is left out:
#: each is driven from its own prepare on the existing planting; the
#: growth fire takes a second placed window and a lane fit over the
#: first, and the K arm of tiles.local the tile cuts' K cover with the
#: colour arm's gate stubs.
ROWS: tuple[Row, ...] = (
    Row("tiles.scan", _cut_row("scan"),
        ("tiles_sched:prepare_scan.<locals>.job",)),
    Row("tiles.union", _cut_row("union"),
        ("tiles_sched:prepare_union.<locals>.job",)),
    Row("tiles.retry", _cut_row("retry"),
        ("tiles_sched:prepare_retry.<locals>.job",)),
    Row("tiles.cond", _cut_row("cond"),
        ("tiles_sched:prepare_cond.<locals>.job",
         "tiles_sched:prepare_cond.<locals>.sibling_bits")),
    Row("color.fit", _colour_fit,
        ("color_region:prepare_color.<locals>.job",)),
    Row("color.growth", _colour_growth,
        ("color_region:prepare_color.<locals>.job",
         "color_region:prepare_color.<locals>.assemble")),
    Row("color.assembly", _colour_assembly,
        ("color_region:prepare_color.<locals>.assemble",)),
    Row("refine.color", _refine_color,
        ("color_refine:prepare_color_refine.<locals>.job",)),
    Row("tiles.local.color", _local_colour,
        ("local_ctx:_local_job.<locals>.job",
         "local_ctx:_prepare_color.<locals>.<lambda>")),
    Row("tiles.local.k", _local_k,
        ("local_ctx:_local_job.<locals>.job",
         "local_ctx:_prepare_k.<locals>.<lambda>")),
    Row("tiles.planek", _planek,
        ("plane_k:prepare_planek.<locals>.job",)),
    Row("tiles.planek.label", _planek_label,
        ("plane_k:prepare_planek.<locals>.label_job",)),
    Row("tiles.swim", _swim, ("swim:prepare_swim.<locals>.job",)),
    Row("fields.collect", _collect,
        ("fields_collect:prepare_collect.<locals>.job",)),
    Row("tiles.uplift", _uplift, ("uplift:prepare_uplift.<locals>.job",)),
)

#: What a job may never hold of the trace.
TRACE_TYPES = (sched_trace.SchedTrace, sched_trace.NullTrace,
               sched_trace_folds.FoldRecorder, sched_trace_folds.NullFolds)

#: The capture the done check's kept state is planted on, where a
#: planting has no placed window of its own (the tile cuts' covers are
#: evidence only); a capture of its own, so no lane of the rows moves.
KEPT_CAPTURE = "c0ffee00" * 8
#: The tile completed in every stream for the kept state's done grid:
#: one no row here reads (the colour plantings' extra certificate).
KEPT_TILE = (3, 3)


def _keep_done_state(store: engine._Engine) -> None:
    """Give the store the done check's kept state, made by the check:
    a placed window's region gets its frame (as the survey fold would
    make it, without the survey's plan windows), the page its pose
    stands on a done tile (every stream of `KEPT_TILE` certified), and
    the window is asked once, which probes it and keeps the answer."""
    placed = store.placements()
    if placed:
        wid = placed[0]
    else:
        store._fold(dataclasses.replace(
            _h3_facts.capture(), capture_id=KEPT_CAPTURE,
            path=Path("scan-kept.tiff")))
        wid = (KEPT_CAPTURE, 0, 0, _h3_facts.EXTENT)
        store._fold(_h3_facts.window(wid=wid, ordinal=0))
        store._fold(_h3_facts.placement(wid))
    capture = store.capture(wid[0])
    region = dataclasses.replace(_h3_facts.survey().regions[0],
                                 capture_id=wid[0], region_index=wid[2])
    store._frames[wid[:3]] = place.region_frame(
        region, capture.levels[wid[1]], store.row.pitch_in, capture.dpi,
        capture.platen_backing)
    page = store.placement(wid).page
    certified = set(store.certificate_keys())
    for stream in store.row.streams:
        if (page, *KEPT_TILE, stream.stream_id) not in certified:
            store._fold(dataclasses.replace(
                _h3_facts.certificate(page, *KEPT_TILE),
                stream_id=stream.stream_id,
                user_bits=np.zeros(tiles.stream_fact(
                    store.row, stream.stream_id).user_bits, np.uint8)))
    store.window_extent_done(wid)
    assert store._done_probes and store._done_asks and \
        store._region_placed, "the done check kept nothing to hold to"


def _store_owned(store: engine._Engine) -> tuple[dict[int, str], set[int]]:
    """By identity, what the store owns and a job may not hold (its
    mutable state outside its facts, and the done check's kept state),
    and the arrays its frozen facts and records hold."""
    state = _h3_closure_walk.store_state(store)
    owned = dict(state.owned)

    def own(part: object, what: str) -> None:
        if part is None or (isinstance(part, tuple) and not part):
            return  # the empty tuple is CPython's one object
        owned[id(part)] = what

    for wid, probe in store._done_probes.items():
        for part in (probe,) + probe[1:]:
            own(part, f"the done probe of {wid!r}")
    for wid, ask in store._done_asks.items():
        for part in (ask, ask.consulted, ask.generations, ask.waiting):
            own(part, f"the done ask of {wid!r}")
        for entry in ask.waiting:
            own(entry, f"the done ask of {wid!r}")
            own(entry[2], f"the done ask of {wid!r}")
    for region, placed in store._region_placed.items():
        own(placed, f"the placed windows of region {region!r}")
    return owned, state.fact_arrays


def _function_name(value: object) -> str | None:
    if not callable(value) or not hasattr(value, "__qualname__"):
        return None
    module = getattr(value, "__module__", None) or ""
    return f"{module.rsplit('.', 1)[-1]}:{value.__qualname__}"


def _offences(store: engine._Engine, job: object) -> tuple[list[str],
                                                          set[str]]:
    walk = _h3_closure_walk.reach(job)
    owned, fact_arrays = _store_owned(store)
    trace = sched_trace.TRACE
    offences = [f"the walk stopped at the depth bound at {path}"
                for path in walk.truncated]
    names: set[str] = set()
    for reached in walk.reached:
        value, path = reached.value, reached.path
        name = _function_name(value)
        if name is not None:
            names.add(name)
        if value is store or isinstance(value, _Store):
            offences.append(f"{path} is the store")
        if value is trace or isinstance(value, TRACE_TYPES):
            offences.append(f"{path} is the scheduler trace "
                            f"({type(value).__name__})")
        if id(value) in owned:
            offences.append(f"{path} is the store's {owned[id(value)]}")
        if (isinstance(value, np.ndarray) and value.flags.writeable
                and id(value) not in fact_arrays):
            offences.append(f"{path} is a writable array no frozen fact "
                            f"or record of the store holds")
    return offences, names


@pytest.mark.parametrize("row", ROWS, ids=[row.name for row in ROWS])
def test_no_job_closure_reaches_the_store_the_trace_or_a_live_cell(
        row: Row, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    store, prepare = row.plant(monkeypatch)
    _keep_done_state(store)
    for traced in (False, True):
        armed = None
        if traced:
            armed = sched_trace.SchedTrace(tmp_path / "trace",
                                           every_s=3600.0)
            monkeypatch.setattr(sched_trace, "TRACE", armed)
        try:
            job = prepare()
            assert job is not None, (row.name, traced,
                                     "the planting fires no job")
            offences, names = _offences(store, job)
        finally:
            if armed is not None:
                armed.finish(object())
                monkeypatch.setattr(sched_trace, "TRACE",
                                    sched_trace.NullTrace())
        missing = [arm for arm in row.arms if arm not in names]
        assert not missing, (row.name, traced, "the planting did not reach "
                             "this fire", missing)
        assert not offences, (row.name, "traced" if traced else "untraced",
                              offences)
