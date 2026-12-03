"""Tile cuts built in the job (MAIN-THREAD-2026-11-27 4.4).

`prepare` of tiles.scan, tiles.union, tiles.retry and tiles.cond takes
the tile's covering records as references on the engine thread
(`tiles.lane_cover`, `tiles.union_covers`, `tiles.cut_plan`) and makes
every refusal it made before from the cover; the job masks the records
to the tile, settles the contested cells and decodes
(`tiles.attempt_many`).  What this module holds:

- the job's cut is the cut `prepare` built before, on planted K, colour
  and mixed covers, one lane and summed, for each of the four rows
  (against a frozen copy of the old assembly below);
- a lane yields a cut exactly when its cover holds a record, over
  planted cell sets on and off the page, a refused re-fit and a colour
  row that leaves the tile;
- `prepare` does no array work: the candidate functions, the masks and
  the owner settle run only once the job does, for all four rows, and a
  retry or cond whose baseline's lanes lost their cover fires nothing;
- a cover that yields no cut is an IntegrityError naming the tile;
- the job's meter covers the build and, for tiles.cond, the sibling's
  bits, and not the digests;
- the digests that reach the trace are the old digests, taken only while
  the trace is armed, on all four rows, handed over at the merge, the
  repeat test made in `fire_done`;
- `tiles.cover_keys` against its old row-wise form, negative tiles too.

The planted covers are `_h3_cut_bench`'s, shared with test_h3_job_reach.
"""
from __future__ import annotations

import dataclasses
import json
from concurrent.futures import Future
from fractions import Fraction
from types import SimpleNamespace
from typing import Callable, Sequence

import numpy as np
import pytest

from holo.receiver import data, sched_trace
from holo.receiver.data import IntegrityError
from holo.receiver.lib.geometry import tile_of_cell
from holo.receiver.plugins import calibrate, color_sites, tiles, tiles_sched
from holo.receiver.tests import _h3_facts
from holo.receiver.tests._h3_cut_bench import (
    CAPTURE_A, CAPTURE_B, COVERS, FULL, LEFT, PPC, TILE_T, TILE_U,
    bench_wid, block_cells, color_row, cond_store, cut_engine, fail,
    four_rows, plant, planted)

# ------------------------------------------ the old assembly, frozen here

def _old_tile_candidates(store: object, page: int, ty: int, tx: int,
                         capture_id: str, level_index: int,
                         ) -> tuple[list, list]:
    """`tiles._tile_candidates` as it stood before 2026-11-27, verbatim."""
    k_wids, color_keys = store.tile_cover(
        (page, ty, tx, capture_id, level_index))
    arity = tiles.evidence_arity(store.row)
    candidates, order_keys = tiles.k_candidates(
        store.lookup, arity, page, ty, tx,
        tuple((wid, store.evidence(wid)) for wid in k_wids))
    color_rows: list[tuple[tuple, int, object]] = []
    for row_key in color_keys:
        wid = store.window_by_ordinal(capture_id, level_index, row_key[3])
        color_rows.append((wid, int(store.window(wid).region_index),
                           store.color_row(row_key)))
    color_part, color_order = tiles.color_candidates(
        store.geometry, arity, page, ty, tx, color_rows, len(candidates))
    return candidates + color_part, order_keys + color_order


def _old_assemble_tile(store: object, page: int, ty: int, tx: int,
                       capture_id: str,
                       level_index: int) -> tiles.TileCut | None:
    candidates, order_keys = _old_tile_candidates(
        store, page, ty, tx, capture_id, level_index)
    return tiles.assemble_cut(candidates, order_keys, store.row.cells_yx,
                              capture_id, level_index, page, ty, tx)


def _old_assemble_union(store: object, page: int, ty: int, tx: int,
                        ppc: Fraction) -> tuple[tiles.TileCut, ...]:
    cuts = []
    for capture_id in store.captures():
        level_index = store.level_of_ppc(capture_id, ppc)
        if level_index is None:
            continue
        cut = _old_assemble_tile(store, page, ty, tx, capture_id,
                                 level_index)
        if cut is not None:
            cuts.append(cut)
    return tuple(cuts)


def _old_digests(components: Sequence[tiles.TileCut], stage: str,
                 pending: Sequence[str]) -> tuple[str, str, str]:
    """The parts `tiles_sched._note_cut` fed `note_input` before."""
    bare: list[object] = [tiles.component_signature(components)]
    for cut in components:
        bare.append(cut.values)
        bare.append(cut.observed_flat)
    return ("tile_cut",
            sched_trace.digest_of("tile_cut",
                                  (stage, tuple(pending), *bare)),
            sched_trace.digest_of("bare", tuple(bare)))


def _old_cover_keys(page: int, cells_yx: np.ndarray, capture_id: str,
                    level_index: int) -> tuple:
    cells = np.asarray(cells_yx, np.int64)
    if not cells.shape[0]:
        return ()
    ty, tx = tile_of_cell(cells[:, 0], cells[:, 1])
    pairs = np.unique(np.stack((ty, tx), axis=1), axis=0)
    return tuple((page, int(pair[0]), int(pair[1]), capture_id, level_index)
                 for pair in pairs)


# ---------------------------------------------------------- the benches

def _stub_result(stream_id: str, stage: str) -> tiles.TileAttemptResult:
    fact = dataclasses.replace(_h3_facts.attempt(), stream_id=stream_id,
                               stage=stage)
    event = data.TileOutcome(page=0, ty=0, tx=0, stream_id=stream_id,
                             source=tiles.source_tag(stage),
                             result=tiles.OUTCOME_FAILED, bp_iters=0)
    return tiles.TileAttemptResult(fact, None, event)


@pytest.fixture
def seen_cuts(monkeypatch: pytest.MonkeyPatch) -> list:
    """The components every attempt of a job was handed, the decoder
    itself stubbed out: these tests are about the cut, not BP."""
    seen: list[tuple[tiles.TileCut, ...]] = []

    def attempt_tile(row, geometry, components, stream_id, stage,
                     generation=0, sibling=None):
        seen.append(tuple(components))
        return _stub_result(stream_id, stage)

    monkeypatch.setattr(tiles, "attempt_tile", attempt_tile)
    return seen


def _same_cuts(left: Sequence[tiles.TileCut],
               right: Sequence[tiles.TileCut]) -> bool:
    return len(left) == len(right) and all(
        (a.capture_id, a.level_index, a.page, a.ty, a.tx)
        == (b.capture_id, b.level_index, b.page, b.ty, b.tx)
        and a.values.dtype == b.values.dtype
        and a.values.shape == b.values.shape
        and a.values.tobytes() == b.values.tobytes()
        and a.observed_flat.dtype == b.observed_flat.dtype
        and a.observed_flat.tobytes() == b.observed_flat.tobytes()
        for a, b in zip(left, right))


# -------------------------------------------- the job's cut is the old cut

@pytest.mark.parametrize("cover", sorted(COVERS))
def test_the_scan_jobs_cut_is_the_cut_prepare_built_before(cover,
                                                           seen_cuts):
    instance = planted(cover)
    old = _old_assemble_tile(instance, 0, 0, 0, CAPTURE_A, 0)
    assert old is not None
    job = tiles_sched.prepare_scan(instance, TILE_T, "payload")
    assert job is not None and not seen_cuts
    job()
    assert len(seen_cuts) == 1
    assert _same_cuts(seen_cuts[0], (old,))
    # the store's own entry point builds the same cut by the same path
    assert _same_cuts((tiles.assemble_tile(instance, 0, 0, 0, CAPTURE_A,
                                           0),), (old,))


@pytest.mark.parametrize("cover", sorted(COVERS))
def test_the_union_jobs_cuts_are_the_cuts_prepare_built_before(cover,
                                                               seen_cuts):
    instance = planted(cover, captures=(CAPTURE_B, CAPTURE_A))
    old = _old_assemble_union(instance, 0, 0, 0, PPC)
    assert len(old) == 2
    job = tiles_sched.prepare_union(instance, TILE_U, "payload")
    assert job is not None and not seen_cuts
    job()
    assert _same_cuts(seen_cuts[0], old), (
        "the same cuts in the same capture order")
    assert _same_cuts(tiles.assemble_union(instance, 0, 0, 0, PPC), old)


def test_the_retry_jobs_cut_is_its_baselines_cut(seen_cuts):
    instance = planted("mixed")
    fail(instance, tiles.STAGE_SCAN, ((CAPTURE_A, 0),),
         instance.tile_lane_generation(TILE_T))
    subject = (tiles.STAGE_SCAN, 0, 0, 0, "main", 0, CAPTURE_A)
    job = tiles_sched.prepare_retry(instance, subject, "payload")
    assert job is not None
    job()
    assert _same_cuts(seen_cuts[0],
                      (_old_assemble_tile(instance, 0, 0, 0, CAPTURE_A, 0),))


# ------------------------------------- a lane yields a cut iff it is covered

def _random_cells(rng: np.random.Generator) -> np.ndarray:
    """A few scattered blocks, some off the page (negative cells)."""
    blocks = []
    for _ in range(int(rng.integers(1, 4))):
        y0, x0 = (int(v) for v in rng.integers(-90, 150, 2))
        h, w = (int(v) for v in rng.integers(1, 20, 2))
        blocks.append(block_cells(y0, y0 + h, x0, x0 + w))
    return np.concatenate(blocks)


#: every tile the planted cells below can reach, and their neighbours
NEAR_TILES = tuple((ty, tx) for ty in range(-3, 5) for tx in range(-3, 5))


def test_a_lane_yields_a_cut_exactly_when_its_cover_holds_a_record():
    rng = np.random.default_rng(20261127)
    instance = cut_engine()
    for ordinal in range(12):
        kind = "k" if ordinal % 2 else "c"
        plant(instance, CAPTURE_A, ordinal, kind, _random_cells(rng),
              float(rng.random()), float(rng.normal()))
    # a K window refused at its re-fit, a colour row re-read off tile 0
    plant(instance, CAPTURE_A, 20, "k", FULL, 0.1)
    instance._fold(_h3_facts.evidence(wid=bench_wid(CAPTURE_A, 20),
                                      cells=FULL, accepted=False))
    plant(instance, CAPTURE_A, 21, "c", FULL, 0.1)
    instance._fold(color_row(CAPTURE_A, 21, FULL + 64 * 3, 0.1, 1))
    # format-known sites only, on a tile no random block reaches: nothing
    # the payload mask keeps
    sites = FULL[instance.lookup.kind[FULL[:, 0], FULL[:, 1]] >= 0] + 256
    plant(instance, CAPTURE_A, 22, "k", sites, 0.1)
    covered = 0
    for ty, tx in NEAR_TILES:
        lane = tiles.lane_cover(instance, 0, ty, tx, CAPTURE_A, 0)
        old = _old_assemble_tile(instance, 0, ty, tx, CAPTURE_A, 0)
        assert (lane is None) == (old is None), (ty, tx)
        if lane is not None:
            covered += 1
            plan = tiles.cut_plan(instance, 0, ty, tx, (lane,))
            assert _same_cuts((tiles.build_cut(plan, lane),), (old,))
    assert covered >= 5, "the planted cells reach several tiles"
    assert tiles.lane_cover(instance, 0, 4, 4, CAPTURE_A, 0) is None, (
        "the tile only format-known sites reach has no cover")
    assert bench_wid(CAPTURE_A, 20) not in instance.tile_cover(TILE_T)[0]


def test_an_uncovered_lane_fires_no_scan_and_arms_no_union():
    instance = cut_engine(captures=(CAPTURE_A, CAPTURE_B))
    plant(instance, CAPTURE_A, 0, "k", FULL, 0.1)
    assert tiles_sched.prepare_scan(instance, (0, 0, 0, CAPTURE_B, 0),
                                    "payload") is None
    assert tiles_sched.prepare_union(instance, TILE_U, "payload") is None
    plant(instance, CAPTURE_B, 1, "c", LEFT, 0.1)
    assert tiles_sched.prepare_scan(instance, (0, 0, 0, CAPTURE_B, 0),
                                    "payload") is not None
    assert tiles_sched.prepare_union(instance, TILE_U, "payload") is not None
    # lane B's only record re-read off the tile: one capture again
    instance._fold(color_row(CAPTURE_B, 1, LEFT + 64, 0.1, 1))
    assert tiles_sched.prepare_union(instance, TILE_U, "payload") is None


def test_a_cover_that_yields_no_cut_is_an_integrity_error_naming_the_tile():
    instance = planted("k")
    lane = tiles.lane_cover(instance, 0, 0, 0, CAPTURE_A, 0)
    plan = tiles.cut_plan(instance, 0, 3, 3, (lane,))
    with pytest.raises(IntegrityError, match=r"tile \(0, 3, 3\)"):
        tiles.build_cut(plan, lane)
    with pytest.raises(IntegrityError, match=r"tile \(0, 3, 3\)"):
        tiles.attempt_many(instance.row, instance.geometry, plan, ("main",),
                           tiles.STAGE_SCAN)


# ------------------------------------------------ prepare does no array work

@dataclasses.dataclass(frozen=True)
class _Row:
    """One of the four rows on a planted store: its prepare, the cut the
    old prepare built for it, and the stage and streams its digest names."""
    name: str
    prepare: Callable[[], object]
    old_cuts: Callable[[], tuple[tiles.TileCut, ...]]
    stage: str
    pending: tuple[str, ...]


def _four_rows() -> tuple[_Row, ...]:
    benches = {bench.name: bench for bench in four_rows()}
    scan, union, retry, cond = (benches[name].store for name in
                                ("scan", "union", "retry", "cond"))
    return (
        _Row("scan", benches["scan"].prepare,
             lambda: (_old_assemble_tile(scan, 0, 0, 0, CAPTURE_A, 0),),
             tiles.STAGE_SCAN, ("main",)),
        _Row("union", benches["union"].prepare,
             lambda: _old_assemble_union(union, 0, 0, 0, PPC),
             tiles.STAGE_UNION, ("main",)),
        _Row("retry", benches["retry"].prepare,
             lambda: _old_assemble_union(retry, 0, 0, 0, PPC),
             tiles.STAGE_RETRY150, ("main",)),
        _Row("cond", benches["cond"].prepare,
             lambda: (_old_assemble_tile(cond, 0, 0, 0, CAPTURE_A, 0),),
             tiles.STAGE_COND150, ("hi",)))


def test_each_rows_job_cuts_what_its_prepare_cut_before(seen_cuts):
    """The union-origin retry and the cond row too: the job sums the
    lanes the old prepare summed, in its order."""
    for row in _four_rows():
        old = row.old_cuts()
        assert old and all(cut is not None for cut in old), row.name
        job = row.prepare()
        assert job is not None, row.name
        job()
        assert _same_cuts(seen_cuts[-1], old), row.name


#: The names a cut's build passes through: the candidates, their payload
#: and cargo masks, the cover masks, and the owner settle.
ARRAY_WORK = (
    (tiles, "k_candidates"), (tiles, "color_candidates"),
    (tiles, "assemble_cut"), (tiles, "freeze_page_owners"),
    (tiles, "cargo_row_indices"), (tiles, "evidence_cover_cells"),
    (tiles, "color_cover_cells"), (calibrate, "payload_cell_mask"))


def test_prepare_does_no_array_work_and_the_job_does_all_of_it(
        monkeypatch, seen_cuts):
    rows = _four_rows()
    calls: list[str] = []
    for module, name in ARRAY_WORK:
        original = getattr(module, name)

        def counted(*args, _name=name, _original=original, **kwargs):
            calls.append(_name)
            return _original(*args, **kwargs)

        monkeypatch.setattr(module, name, counted)
    for row in rows:
        calls.clear()
        job = row.prepare()
        assert job is not None, row.name
        assert calls == [], (row.name, "prepare masked or cut the tile on "
                             "the engine thread", calls)
        job()
        assert {"color_candidates", "cargo_row_indices", "assemble_cut",
                "freeze_page_owners"} <= set(calls), row.name
        assert seen_cuts[-1], row.name


def test_a_retry_or_cond_whose_baseline_lost_its_cover_fires_nothing():
    """`_baseline_cut` decides from the covers: a scan-origin baseline
    whose lane is no longer covered, and a union-origin one whose second
    capture left the tile, refuse as the old empty cut did."""
    retry = cut_engine()
    plant(retry, CAPTURE_A, 0, "c", FULL, 0.1)
    fail(retry, tiles.STAGE_SCAN, ((CAPTURE_A, 0),),
         retry.tile_lane_generation(TILE_T))
    scan_subject = (tiles.STAGE_SCAN, 0, 0, 0, "main", 0, CAPTURE_A)
    assert tiles_sched.prepare_retry(retry, scan_subject, "payload")
    retry._fold(color_row(CAPTURE_A, 0, FULL + 64 * 3, 0.1,
                          tiles.evidence_arity(retry.row)))
    assert _old_assemble_tile(retry, 0, 0, 0, CAPTURE_A, 0) is None
    assert tiles_sched.prepare_retry(retry, scan_subject, "payload") is None

    cond, cond_subject = cond_store()
    assert tiles_sched.prepare_cond(cond, cond_subject, "payload")
    cond._fold(color_row(CAPTURE_A, 0, FULL + 64 * 3, 0.1,
                         tiles.evidence_arity(cond.row)))
    assert tiles_sched.prepare_cond(cond, cond_subject, "payload") is None

    union = cut_engine(captures=(CAPTURE_A, CAPTURE_B))
    plant(union, CAPTURE_A, 0, "c", FULL, 0.1)
    plant(union, CAPTURE_B, 1, "c", LEFT, 0.1)
    fail(union, tiles.STAGE_UNION, ((CAPTURE_A, 0), (CAPTURE_B, 0)),
         union.union_generation(0, 0, 0, PPC))
    union_subject = (tiles.STAGE_UNION, 0, 0, 0, "main", PPC, None)
    assert tiles_sched.prepare_retry(union, union_subject, "payload")
    union._fold(color_row(CAPTURE_B, 1, LEFT + 64,
                          0.1, tiles.evidence_arity(union.row)))
    assert len(_old_assemble_union(union, 0, 0, 0, PPC)) == 1
    assert tiles_sched.prepare_retry(union, union_subject, "payload") is None


# ----------------------------------------------------------- the meter

def test_the_jobs_meter_covers_the_build_and_the_siblings_bits(monkeypatch,
                                                              seen_cuts):
    now = [0.0]
    monkeypatch.setattr(tiles, "time",
                        SimpleNamespace(thread_time=lambda: now[0]))
    build_cuts = tiles.build_cuts

    def slow_build(plan):
        now[0] += 100.0
        return build_cuts(plan)

    bits = color_sites.certified_stream_bits

    def slow_bits(*args):
        now[0] += 10.0
        return bits(*args)

    monkeypatch.setattr(tiles, "build_cuts", slow_build)
    monkeypatch.setattr(color_sites, "certified_stream_bits", slow_bits)
    monkeypatch.setattr(sched_trace, "digest_of",
                        lambda kind, parts: now.__setitem__(
                            0, now[0] + 1000.0) or kind)
    scan = planted("k")
    cond, cond_subject = cond_store()
    for traced in (False, True):
        if traced:
            monkeypatch.setattr(sched_trace, "TRACE",
                                SimpleNamespace(enabled=True))
        result = tiles_sched.prepare_scan(scan, TILE_T, "payload")()
        assert result.cpu_s == 100.0, "the build is inside the meter"
        result = tiles_sched.prepare_cond(cond, cond_subject, "payload")()
        assert result.cpu_s == 110.0, (
            "the build and the sibling's bits are inside the meter")
        assert (result.input_digests is not None) is traced
    assert now[0] == 2 * (100.0 + 110.0) + 2 * 2000.0, (
        "the digests were taken, outside the meter")


# ------------------------------------------------------------ the trace

def test_the_digests_are_taken_in_the_job_only_while_the_trace_is_armed(
        monkeypatch, seen_cuts):
    digested: list[str] = []
    digest_of = sched_trace.digest_of
    monkeypatch.setattr(sched_trace, "digest_of",
                        lambda kind, parts: digested.append(kind)
                        or digest_of(kind, parts))
    for row in _four_rows():
        digested.clear()
        assert row.prepare()().input_digests is None, row.name
        assert digested == [], row.name
        monkeypatch.setattr(sched_trace, "TRACE",
                            SimpleNamespace(enabled=True))
        job = row.prepare()
        assert digested == [], (row.name, "prepare hashes nothing")
        monkeypatch.setattr(sched_trace, "TRACE",
                            SimpleNamespace(enabled=False))
        result = job()
        assert digested == ["tile_cut", "bare"], (
            row.name, "the job took the digests prepare armed it for, "
            "with no trace read")
        assert result.input_digests == _old_digests(
            row.old_cuts(), row.stage, row.pending), (
            row.name, "the digest of the old cut")


def test_the_jobs_digests_reach_the_trace_and_repeat_at_fire_done(
        tmp_path, seen_cuts):
    instance = planted("colour", captures=(CAPTURE_A, CAPTURE_B))
    trace = sched_trace.arm(tmp_path, workers=1, every_s=3600.0)
    try:
        results = []
        for ordinal in range(2):
            job = tiles_sched.prepare_union(instance, TILE_U, "payload")
            trace.clear_input()
            trace.fire(tiles_sched.PLUGIN_UNION, TILE_U, seq=ordinal,
                       stage="payload", cost=20, attempts=ordinal + 1,
                       version=ordinal, tried_version_before=ordinal - 1)
            results.append(job())
            trace.fire_done(tiles_sched.PLUGIN_UNION, TILE_U, 0.5, 0, 0, 0,
                            input_digests=results[-1].input_digests)
        trace.dump(object())
        rows = [json.loads(line) for line
                in (trace.out_dir / "fires.jsonl").read_text().splitlines()]
        summary = json.loads((trace.out_dir / "summary.json").read_text())
    finally:
        trace.finish(object())
        sched_trace.disarm()
    kind, digest, bare = _old_digests(
        _old_assemble_union(instance, 0, 0, 0, PPC), tiles.STAGE_UNION,
        ("main",))
    assert [row["input_digest"] for row in rows] == [digest, digest]
    assert [row["input_digest_bare"] for row in rows] == [bare, bare]
    assert [row["input_digest_kind"] for row in rows] == [kind, kind]
    assert [row["redundant_input"] for row in rows] == [False, True]
    assert summary["by_plugin"]["redundant_fires"] == {
        tiles_sched.PLUGIN_UNION: 1}
    assert summary["digest"]["by_kind"] == {"tile_cut": 2}


class _FireDoneRecorder:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def result_reasons(self, facts: tuple) -> None:
        return None

    def fire_done(self, *args: object, **kwargs: object) -> None:
        self.calls.append(kwargs)


def test_the_merge_hands_the_jobs_digests_to_the_trace():
    instance = cut_engine()
    instance._ingest(_h3_facts.window())
    instance._ingest(_h3_facts.evidence())
    plugin = tiles_sched.PLUGIN_SCAN
    assert (plugin, TILE_T) in instance._bookmarks
    recorder = _FireDoneRecorder()
    instance._trace = recorder
    instance._trace_on = True
    future: Future = Future()
    future.set_result(data.JobResult((), (), 0.25, ("tile_cut", "d", "b")))
    instance._inflight[future] = (plugin, TILE_T, 20, 1, "payload")
    instance._merge(future)
    assert [call["input_digests"] for call in recorder.calls] == [
        ("tile_cut", "d", "b")]


# ---------------------------------------------------------- cover_keys

def test_cover_keys_gives_the_old_tiles_in_the_old_order_off_the_page_too():
    rng = np.random.default_rng(20261127)
    cases = [np.zeros((0, 2), np.int64), np.array([[-1, -1]]),
             np.array([[0, 0]]), np.array([[-65, 200], [-64, -1]]),
             block_cells(-130, 70, -70, 130)]
    for _ in range(40):
        n = int(rng.integers(1, 400))
        cases.append(np.stack((rng.integers(-300, 700, n),
                               rng.integers(-300, 700, n)), axis=1))
    for cells in cases:
        new = tiles.cover_keys(2, cells, CAPTURE_A, 1)
        assert new == _old_cover_keys(2, cells, CAPTURE_A, 1)
        assert all(type(part) is int for key in new for part in key[1:3])
