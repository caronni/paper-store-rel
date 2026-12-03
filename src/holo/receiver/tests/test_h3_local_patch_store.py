"""The K local-patch capture's finished stores: zero wrong at one and at
eight workers, the address-word alarm on a real decode's own poses, and a
local job replayed on the finished store.

Every reader of `decode_k_local_patch_w8` is here (2026-11-24, the
whole-lane review's R5 B2 and R7 row 1): that decode keeps its engine, so
it is never cached and every xdist worker that asks for it decodes again;
one module is one loadscope scope and one decode a slow run.  The tests
came from test_h3_plugins_local_ctx.py (the zero-wrong pair and the replay)
and test_h3_contradiction.py (the two real-geometry alarm tests), their
bodies unchanged.  ORDER IS LOAD-BEARING: the replay ingests its facts
into the shared store, so it runs last, after the alarm tests have read
the placements (R7's refuter, Missed 1).  The row's on/off existence proof
and its pins stay in test_h3_plugins_local_ctx.py.
"""
from __future__ import annotations

import dataclasses
from pathlib import Path

import numpy as np
import pytest

from holo.receiver.lib import geometry, page_map
from holo.receiver.plugins import contradiction, local_ctx, place
from holo.receiver.tests import _h3_facts, _h3_sims, _h3_support
from holo.receiver.tests._h3_fixture_build import DecodeRecord, _decode_once


@pytest.fixture(scope="module")
def decode_k_local_patch_w8(sim_k_local_patch: _h3_sims.SimCapture,
                            decode_root: Path) -> DecodeRecord:
    # keeps its engine (so it is never cached): the finished live store
    # is what the contradiction alarms and the replay-transience proof
    # read, and at eight workers it is 4 s where the one-worker pair --
    # which carries the on/off existence proof -- is 36 s per arm.
    # Moved 2026-11-24 from conftest.py with its readers, all here.
    return _decode_once("k-local-patch-w8", sim_k_local_patch, decode_root,
                        workers=8,
                        extra_argv=("--complete", "--max-pages", "1"),
                        keep_engine=True)


# --- zero wrong, at one worker and at eight ------------------------------

def _assert_zero_wrong(label: str, record: object, reference: object) -> None:
    checks = _h3_support.Checks(label)
    truth = reference.certificates
    for key, certificate in sorted(record.certificates.items()):
        clean = truth.get(key)
        checks.check(f"{key} is an address the clean run also certified",
                     clean is not None)
        if clean is None:
            continue
        checks.check(f"{key} carries the clean run's user bits",
                     np.array_equal(np.asarray(certificate.user_bits),
                                    np.asarray(clean.user_bits)),
                     "a wrong certificate is the one failure no additive "
                     "tool may ever produce")
    checks.assert_clean()


def test_every_certificate_the_row_mints_carries_the_clean_runs_bits(
        decode_k_local_patch_w1, decode_k_complete):
    _assert_zero_wrong("local-patch zero-wrong", decode_k_local_patch_w1,
                       decode_k_complete)


def test_the_local_patch_volume_verifies_with_zero_wrong_at_eight_workers(
        decode_k_local_patch_w1, decode_k_local_patch_w8, decode_k_complete):
    # Renamed 2026-11-24 (the whole-lane read) from
    # `test_the_row_is_deterministic_and_safe_at_eight_workers`: nothing
    # here shows the row ran at eight workers -- the control recovers
    # (0, 2, 1) by itself there (MEASURED 2026-09-20, above) -- and the
    # determinism it held is payload equality, which the verify implies.
    assert decode_k_local_patch_w1.payload == decode_k_local_patch_w8.payload
    assert decode_k_local_patch_w8.payload is not None, (
        "the volume the row rescues at workers 1 must come back at "
        "workers 8 too: w8 gates payload bytes")
    _assert_zero_wrong("local-patch w8 zero-wrong", decode_k_local_patch_w8,
                       decode_k_complete)



# --- the alarm on a real decode's own geometry ---------------------------

def _overlapping_placed_pairs(store: object) -> tuple[tuple[tuple, tuple],
                                                      ...]:
    pairs = []
    for wid in store.placements():
        for other in contradiction.neighbour_windows(store, wid):
            if (store.placement(other) is not None
                    and contradiction.overlap_cells(wid[3], other[3])):
                pairs.append((wid, other))
    return tuple(pairs)


def _pair_delta_cells(store: object, wid: tuple, other: tuple) -> float:
    frame = store.frame(wid[:3])
    overlap = contradiction.overlap_cells(wid[3], other[3])
    native_y, native_x = contradiction.probe_native_yx(frame, overlap)
    deltas = []
    for placement in (store.placement(wid), store.placement(other)):
        deltas.append(page_map.to_page_cells(
            tuple(placement.native_affine), native_y, native_x))
    return max(abs(deltas[0][0] - deltas[1][0]),
               abs(deltas[0][1] - deltas[1][1]))


def test_a_real_decodes_own_poses_never_contradict_each_other(
        decode_k_local_patch_w8):
    """The false-alarm margin, measured rather than assumed.

    Every overlapping pair of placements a real sim decode committed,
    re-asked at the shared paper point.  Worst disagreement measured
    2026-09-04 on this (deliberately smeared and noisy) capture: 0.41
    cells over 100+ pairs — which is why the bar is a WHOLE cell and not
    the half a rounding rule would have given it.  Since 2026-09-20 the
    store is the eight-worker decode's (the one that keeps its engine);
    same capture, same placements law.
    """
    store = decode_k_local_patch_w8.engine
    pairs = _overlapping_placed_pairs(store)
    assert len(pairs) > 10
    worst = max(_pair_delta_cells(store, wid, other) for wid, other in pairs)
    assert worst < 0.5 * contradiction.DISAGREEMENT_CELLS, worst
    for wid in store.placements():
        assert contradiction.find(store, store.placement(wid)) == ()


def test_a_displaced_pose_over_a_real_decodes_paper_fires_the_alarm(
        decode_k_local_patch_w8):
    """Existence on real geometry, honestly labelled.

    The mis-addressed placement is INJECTED, not produced: the receiver
    admits no such pose on this material (the test above), and a page
    crop pasted to fabricate one cannot both pass the pose gate at the
    wrong address and leave its overlapping neighbour enough agreement
    to place — so this is the closest honest existence proof the sim
    lane holds.  Everything else here is real: the standing pose, its
    window, its region frame and the paper point they share.
    """
    store = decode_k_local_patch_w8.engine
    wid, other = _overlapping_placed_pairs(store)[0]
    standing = store.placement(other)
    displaced = dataclasses.replace(
        store.placement(wid), route=place.ROUTE_WORD,
        native_affine=geometry.shift_affine(
            tuple(store.placement(wid).native_affine), 2.0, 0.0))
    found = contradiction.find(store, displaced)
    named = [row for row in found if row.standing_window_id == other]
    assert len(named) == 1
    assert named[0].window_id == wid
    assert named[0].standing_page == standing.page
    # 2 cells of displacement plus the neighbour's own sub-cell
    # disagreement, which rides along and is bounded by the test above
    assert abs(named[0].delta_cells_yx[0]) == pytest.approx(2.0, abs=0.5)
    assert "CONTRADICTION" in contradiction.warning_line(named[0])



# --- last: a replay on the finished store (it writes into the store) -----

def test_replaying_a_local_job_on_the_finished_store_writes_no_evidence(
        decode_k_local_patch_w8):
    store = decode_k_local_patch_w8.engine
    assert store is not None
    jobs = []
    for plugin, subject in sorted(store._bookmarks, key=repr):
        if plugin != "tiles.local":
            continue
        job = local_ctx.prepare_local(store, subject, local_ctx.STAGE_LOCAL)
        if job is not None:
            jobs.append(job)
    assert jobs, (
        "no local job could be prepared on the finished store: this "
        "transience proof would then be vacuous")
    before, _hold_before = _h3_facts.store_snapshot(store)
    for job in jobs:
        for fact in job().facts:
            store._ingest(fact)
    after, _hold_after = _h3_facts.store_snapshot(store)
    written = set(_h3_facts.cells_written(before, after))
    assert "_evidence" not in written
    assert "_region_ctx" not in written
    assert written <= {"_attempt_outcomes", "_attempt_latest",
                       "_attempt_ever_failed_footing", "_certificates",
                       "_equations"}
