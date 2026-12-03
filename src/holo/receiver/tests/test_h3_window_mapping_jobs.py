"""The window mapping in the jobs, the one certificate table, the counts
(2026-11-27, MAIN-THREAD-2026-11-27 section 4.5).

Each prepare of the colour side captures what `color_region.map_window`
reads (`placed_window`: the placement at the pop, its level's scale, the
page's shape in cells) and its job maps.  Pinned here, over the in-memory
engine of test_h3_wake_hygiene on a cmy8 page with one placed window:

- no prepare maps: neither `map_window` nor the pixel projection
  (`page_map.pose_for`, `page_map.to_pixels`) is called before the job
  runs;
- each job maps first, inside its cpu clock, and what reaches the row's
  first consumer is
  `region_window` of the store AS IT STOOD AT THE PREPARE: the pose is
  revised between the prepare and the job, and the job still reads the
  pose the pop saw;
- `store.certificates()` is one read-only table until the next certificate
  lands, then a new one, and the old one is left as it was;
- the colour row's and tiles.uplift's eligible read the kept count.

Every row is driven from its own prepare through the job the prepare
returns; where a prepare's gate needs certified neighbours or armed
streams, the gate is answered by a stub, so the prepare's own capture
runs as in a decode.  Each job is stopped by a sentinel at its first
consumer of the mapped windows, so no raster is opened.  The planting
is `_h3_mapping_bench`'s, shared with test_h3_job_reach.
"""
from __future__ import annotations

import dataclasses
import sys
import time
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver import engine
from holo.receiver.lib import page_map
from holo.receiver.plugins import (color_arms, color_refine, color_region,
                                   fields_collect, local_ctx, plane_k,
                                   swim, uplift)
from holo.receiver.tests import _h3_facts
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests._h3_mapping_bench import (
    CAPTURE_ID, COLOR_FORMAT_REF, LABEL_FORMAT_REF, LANE_PAGE, PPC, WID,
    ZEROS, mapping_engine, tile_gates)

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion compares the job's windows with `region_window` of the
# same store, or counts calls.

#: the revision folded between a prepare and its job
REVISED_ORIGIN_YX = (1.5, 0.0)


class Stop(Exception):
    """Raised at a job's first consumer of its mapped windows."""


def _bench(monkeypatch: pytest.MonkeyPatch,
           format_ref: str = COLOR_FORMAT_REF) -> SimpleNamespace:
    """The engine, `map_window` and the pixel projection counted, the
    window as it stands, and the order of the mappings and the jobs' cpu
    clock readings."""
    instance = mapping_engine(format_ref)
    calls: list[object] = []
    projections: list[str] = []
    order: list[str] = []
    real = color_region.map_window
    clock = time.thread_time

    def counted(placed: color_region.PlacedWindow) -> object:
        calls.append(placed.window_id)
        order.append("map")
        return real(placed)

    def projection(name: str) -> object:
        inner = getattr(page_map, name)

        def projected(*args: object, **kwargs: object) -> object:
            projections.append(name)
            return inner(*args, **kwargs)

        return projected

    def read_clock() -> float:
        # named by the function that reads it, so that the row's job is
        # told from a clock its inner calls read (`region_job`'s own)
        order.append(f"clock:{sys._getframe(1).f_code.co_name}")
        return clock()

    standing = color_region.region_window(instance, WID)
    monkeypatch.setattr(color_region, "map_window", counted)
    for name in ("pose_for", "to_pixels"):
        monkeypatch.setattr(page_map, name, projection(name))
    monkeypatch.setattr(time, "thread_time", read_clock)
    return SimpleNamespace(engine=instance, calls=calls,
                           projections=projections, order=order,
                           standing=standing)


@pytest.fixture
def bench(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    return _bench(monkeypatch)


def _revise(instance: engine._Engine) -> None:
    """A pose revision of the window, folded after the prepare."""
    instance._ingest(_h3_facts.placement(WID, origin_yx=REVISED_ORIGIN_YX,
                                         quality=0.5))


def _stopper(monkeypatch: pytest.MonkeyPatch, module: object, name: str,
             windows_of: object) -> list[object]:
    """`module.name` records the windows its call is handed and stops."""
    seen: list[object] = []

    def stop(*args: object, **kwargs: object) -> object:
        seen.extend(windows_of(*args, **kwargs))
        raise Stop

    monkeypatch.setattr(module, name, stop)
    return seen


def _assert_job_maps_the_pose_of_the_pop(bench: SimpleNamespace,
                                         run_job: object,
                                         seen: list[object],
                                         clocked: str) -> None:
    """Nothing was mapped before the job; the pose moves; the job maps
    and its consumer is handed the window of the pop.  `clocked` names
    the row's job body whose cpu clock gives the job's `cpu_s`: it starts
    before the first mapping, so `cpu_s` covers the mapping."""
    assert bench.calls == [], "the prepare mapped a window"
    assert bench.projections == [], (
        "the pixel projection ran before the job", bench.projections)
    _revise(bench.engine)
    moved = color_region.region_window(bench.engine, WID)
    assert refs.bits(moved) != refs.bits(bench.standing)
    bench.calls.clear()
    bench.order.clear()
    with pytest.raises(Stop):
        run_job()
    assert bench.calls, "the job did not map its windows"
    assert seen, "the job's consumer was not reached"
    for window in seen:
        assert isinstance(window, color_region.RegionWindow)
        assert refs.bits(window) == refs.bits(bench.standing)
    first_map = bench.order.index("map")
    assert f"clock:{clocked}" in bench.order[:first_map], (
        "the job mapped before its cpu clock started", bench.order)


def _inputs_windows(row: object, geometry: object, windows: tuple,
                    label_windows: tuple, *rest: object,
                    **kw: object) -> tuple:
    return tuple(windows) + tuple(label_windows)


# --------------------------------------------------------------- the rows

def test_the_colour_fit_maps_in_its_job(bench, monkeypatch):
    seen = _stopper(monkeypatch, color_region, "build_region_inputs",
                    _inputs_windows)
    job = color_region.prepare_color(bench.engine, LANE_PAGE,
                                     color_region.STAGE_COLOR_REFIT)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="region_job")


def test_the_colour_assembly_maps_in_its_job(bench, monkeypatch):
    # a standing head that covered no window: the window is debt, the
    # basis is zero, so no growth fit is owed and the stage assembles
    bench.engine._ingest(_h3_facts.color_lane_fit(assembled=()))
    assert bench.engine.color_lane_debt(LANE_PAGE) == (WID,)
    seen = _stopper(monkeypatch, color_region, "build_window_rows",
                    lambda row, geometry, window, *rest: (window,))
    # a fit would fail here, not stop: the fire must be the assembly
    monkeypatch.setattr(color_region, "build_region_inputs", None)
    job = color_region.prepare_color(bench.engine, LANE_PAGE,
                                     color_region.STAGE_COLOR)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="assembly_job")


def test_refine_color_maps_in_its_job(bench, monkeypatch):
    streams = tuple(stream.stream_id for stream in bench.engine.row.streams)
    bench.engine._ingest(dataclasses.replace(
        _h3_facts.certificate(0, 0, 0), stream_id=streams[0]))
    # the job opens the lane's planes before its first consumer
    monkeypatch.setattr(bench.engine, "rgb_planes", lambda lane: ZEROS)
    seen = _stopper(monkeypatch, color_refine, "refine_color_window",
                    lambda row, geometry, window, *rest, **kw: (window,))
    job = color_refine.prepare_color_refine(bench.engine, WID,
                                            color_refine.STAGE_REFINE)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="job")


def test_the_local_colour_arm_maps_in_its_job(bench, monkeypatch):
    tile_gates(monkeypatch, bench.engine, armed=("C",))
    seen = _stopper(monkeypatch, color_region, "build_region_inputs",
                    _inputs_windows)
    job = local_ctx.prepare_local(bench.engine, (0, 0, 0, PPC),
                                  local_ctx.STAGE_LOCAL)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="job")


def test_planek_maps_in_its_job(bench, monkeypatch):
    tile_gates(monkeypatch, bench.engine)
    seen = _stopper(monkeypatch, plane_k, "read_window",
                    lambda row, geometry, window, *rest: (window,))
    job = plane_k.prepare_planek(bench.engine, (0, 0, 0, "C", PPC),
                                 plane_k.STAGE_PLANEK)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="planek_job")


def test_a_label_lane_maps_in_its_job_once_for_every_toner(monkeypatch):
    bench = _bench(monkeypatch, LABEL_FORMAT_REF)
    stream_id = bench.engine.row.streams[0].stream_id
    toners = plane_k.stream_toners(bench.engine.row, stream_id)
    assert len(toners) == 2
    tile_gates(monkeypatch, bench.engine)
    # every toner's read of the lane is reached; the last one stops
    seen: list[object] = []

    def toner_read(row, geometry, plan, *rest, **kwargs):
        seen.extend(plan.windows)
        if len(seen) == len(toners):
            raise Stop
        return SimpleNamespace(), []

    monkeypatch.setattr(plane_k, "plane_reads", toner_read)
    job = plane_k.prepare_planek(bench.engine, (0, 0, 0, stream_id, PPC),
                                 plane_k.STAGE_PLANEK)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="label_job")
    assert bench.calls == [WID], (
        "the toners' plans share one captured window: it is mapped once")


def test_swim_maps_in_its_job(bench, monkeypatch):
    tile_gates(monkeypatch, bench.engine, armed=("C",))
    seen = _stopper(monkeypatch, swim, "fit_window",
                    lambda row, geometry, window, *rest: (window,))
    job = swim.prepare_swim(bench.engine, (0, 0, 0, PPC), swim.STAGE_SWIM)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="swim_job")


def test_the_field_collection_maps_in_its_job(bench, monkeypatch):
    seen = _stopper(monkeypatch, fields_collect, "assign_tiles",
                    lambda lanes, grouped: tuple(
                        window for lane in lanes for window in lane.windows))
    job = fields_collect.prepare_collect(bench.engine, (CAPTURE_ID, 0),
                                         fields_collect.STAGE_COLLECT)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="collect_job")


def test_uplift_maps_in_its_job(bench, monkeypatch):
    # its targets are the residue of the tiles the window covers
    monkeypatch.setattr(uplift, "lane_targets",
                        lambda *args: ((0, 0, ("C",)),))
    seen = _stopper(monkeypatch, color_region, "build_region_inputs",
                    _inputs_windows)
    job = uplift.prepare_uplift(
        bench.engine, LANE_PAGE + (color_arms.UPLIFT_ARM_A3,),
        uplift.STAGE_A3)
    assert job is not None
    _assert_job_maps_the_pose_of_the_pop(bench, job, seen, clocked="uplift_job")


def test_a_mapped_window_passes_through_and_a_placed_one_maps():
    instance = mapping_engine()
    placed = color_region.placed_window(instance, WID)
    window = color_region.map_window(placed)
    assert color_region.window_of(window) is window
    assert refs.bits(color_region.window_of(placed)) == refs.bits(
        color_region.region_window(instance, WID))



def test_an_unplaced_window_is_refused_at_the_capture():
    """On the engine thread, as the mapping refused it in the prepare:
    the job is never handed a window it cannot map."""
    instance = mapping_engine()
    unplaced = (CAPTURE_ID, 0, 0, (64, 0, 128, 64))
    instance._ingest(_h3_facts.window(wid=unplaced, ordinal=1))
    assert instance.placement(unplaced) is None
    with pytest.raises(ValueError, match="no placement"):
        color_region.placed_window(instance, unplaced)

# ------------------------------------------------------ the one table

def test_the_certificate_table_is_one_read_only_object_per_certificate():
    instance = mapping_engine()
    streams = tuple(stream.stream_id for stream in instance.row.streams)
    first = instance.certificates()
    assert instance.certificates() is first, (
        "between two certificates the store hands out one table")
    instance._ingest(dataclasses.replace(_h3_facts.certificate(0, 0, 0),
                                         stream_id=streams[0]))
    second = instance.certificates()
    assert second is not first and instance.certificates() is second
    key = (0, 0, 0, streams[0])
    assert key in second and key not in first, (
        "a table handed out before a certificate is left as it was")
    with pytest.raises(TypeError):
        second[(0, 0, 1, streams[0])] = second[key]
    assert (0, 0, 1, streams[0]) not in instance.certificates()


# ------------------------------------------------------ the counts

def _counting_store() -> SimpleNamespace:
    def listed(*lane: object) -> tuple:
        raise AssertionError("eligible built the sorted window list")

    return SimpleNamespace(
        lane_page_windows=listed,
        lane_page_window_count=lambda *lane: 1,
        done_grid=lambda page: np.zeros((2, 2), bool))


def test_the_colour_row_and_uplift_eligible_read_the_kept_count():
    store = _counting_store()
    assert color_region._color_eligible(store, LANE_PAGE) is True
    assert uplift._uplift_eligible(
        store, LANE_PAGE + (color_arms.UPLIFT_ARM_A3,)) is True
