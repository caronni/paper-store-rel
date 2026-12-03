"""The done check per window (MAIN-THREAD-2026-11-27 section 4.3).

The law is test_h3_done_geometry's, unchanged: an unplaced window is done
when every supported cell of its extent lies on a tile certified in every
stream, through the latest pose of a placed window of its region (any
level) whose extent holds the cell.  What changed on 2026-11-27 is how the
store finds the answer.  It no longer keeps a region-wide done map rebuilt
at every certificate and pose, nor a done grid rebuilt from every
certificate: a placed window's probe (what its extent's cells land on
through its standing pose) is kept until that pose changes; an asking
window consults only the placed windows whose extents overlap it and keeps
its answer while what it rests on stands; the certificate that completes a
tile makes the page's next grid.  The frozen copy of the old form in
`_h3_done_oracle` is the oracle these tests hold the store to; the rest
count what the store probes and re-judges.
"""

from __future__ import annotations

import ast
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import data, engine, snapshot
from holo.receiver.descriptor import KEY_POSE_AFFINE, KEY_WINDOW_DONE
from holo.receiver.plugins import tiles
from holo.receiver.tests import (
    _h3_done_oracle, _h3_facts, _h3_sims, _h3_support)


def _counting_probe(monkeypatch: pytest.MonkeyPatch) -> list:
    """Every probe the store makes, as `(extent, native affine)`."""
    calls: list = []
    real = tiles.probe_done_tiles

    def probe(extent_cells: tuple, native_affine: tuple,
              *rest: object) -> tuple[np.ndarray, np.ndarray]:
        calls.append((tuple(extent_cells), tuple(native_affine)))
        return real(extent_cells, native_affine, *rest)

    monkeypatch.setattr(tiles, "probe_done_tiles", probe)
    return calls


def _counting_judge(instance: engine._Engine,
                    monkeypatch: pytest.MonkeyPatch) -> list:
    """Every window the store re-judges (its answer not kept)."""
    judged: list = []
    real = instance._done_judge

    def judge(wid: tuple, consulted: tuple, seen: int) -> object:
        judged.append(wid)
        return real(wid, consulted, seen)

    monkeypatch.setattr(instance, "_done_judge", judge)
    return judged


def _planted(run_dir: Path, copies: int = 1,
             ) -> tuple[engine._Engine, _h3_done_oracle.FrozenDoneGate,
                        dict[tuple, int]]:
    """The planted region (the first `copies` of its copies) with its
    first poses, no certificate yet."""
    instance = _h3_done_oracle.planted_engine(run_dir, copies=copies > 1)
    for copy in _h3_done_oracle.COPIES[:copies]:
        _h3_done_oracle.plant_windows(instance, copy)
    return _planted_on(instance, copies)


def _planted_on(instance: engine._Engine, copies: int,
                ) -> tuple[engine._Engine, _h3_done_oracle.FrozenDoneGate,
                           dict[tuple, int]]:
    """`instance`, its windows planted, with the first poses."""
    oracle = _h3_done_oracle.FrozenDoneGate(instance)
    revisions: dict[tuple, int] = {}
    for copy in _h3_done_oracle.COPIES[:copies]:
        for target, page, native_affine in _h3_done_oracle.FIRST_POSES:
            _pose(instance, oracle, revisions,
                  _h3_done_oracle.as_copy(target, copy),
                  *_h3_done_oracle.copy_pose(copy, page, native_affine))
    return instance, oracle, revisions


def _pose(instance: engine._Engine, oracle: _h3_done_oracle.FrozenDoneGate,
          revisions: dict[tuple, int], target: tuple, page: int,
          native_affine: tuple) -> tuple:
    """Fold one adopted pose; the windows the store re-opened, checked
    against the frozen re-opening over the same state."""
    revisions[target] = revisions.get(target, -1) + 1
    changed, keys, _kind = instance._fold(_h3_done_oracle.placement(
        target, page, native_affine, revisions[target]))
    assert changed and (KEY_POSE_AFFINE, target) in keys
    reopened = tuple(key[1] for key in keys if key[0] == KEY_WINDOW_DONE)
    assert reopened == oracle.reopened_done_windows(target[0], target[2]), (
        f"the pose of {target} re-opened other windows than the region "
        f"map's re-judging did")
    return reopened


@pytest.mark.parametrize(("asks", "copies"),
                         (("every", 1), ("sparse", 1), ("every", 3)),
                         ids=("every", "sparse", "copies"))
def test_the_per_window_check_answers_as_the_region_map_did(
        tmp_path, monkeypatch, asks, copies):
    """THE PARITY.  The planted region (two levels, overlapping extents,
    a subdivided window, unsupported cells, poses on two pages) takes
    both pages' certificates one at a time in a seeded shuffle, with pose
    revisions that push poses off their page, onto open tiles and onto
    the other page and back, and two first placements in between.  After
    every fold the done grids, every window's verdict and marks, the
    windows the fold re-opened and the done memo are the frozen region
    map's.  `every` asks every window after every fold; `sparse` asks a
    seeded third of them, so answers are kept across several folds
    before they are read, and compares every window at the end; `copies`
    plants the region three times (beside itself in the capture and in a
    second capture, each copy's poses on the other page), so that a check
    reading the poses of another region or capture is caught.  Each
    adopted pose is probed at most once (a probe is kept per placed
    window and pose, whichever level asks)."""
    instance, oracle, revisions = _planted(tmp_path, copies)
    windows = instance.windows()
    assert len(windows) == 14 * copies
    rng = np.random.default_rng(_h3_done_oracle.CERTIFICATE_SEED)
    reopened: list = []
    judged_done: set = set()
    probes = _counting_probe(monkeypatch)
    probed: set = set()

    def check(everyone: bool) -> None:
        for page in _h3_done_oracle.PAGES:
            assert np.array_equal(instance.done_grid(page),
                                  oracle.done_grid(page))
        asked = [wid for wid in windows
                 if everyone or rng.random() < 1 / 3]
        for wid in asked:
            verdict = instance.window_fully_done(wid)
            assert verdict is oracle.window_fully_done(wid), wid
            assert instance.window_extent_done(wid) is \
                oracle.window_extent_done(wid), wid
            if verdict and instance.placement(wid) is None:
                judged_done.add(wid)
            if everyone:
                region_map = oracle.done_cells(wid[:3])
                marks = instance.window_done_cells(wid)
                assert (marks is None) is (region_map is None), wid
                if marks is not None:
                    cy0, cx0, cy1, cx1 = wid[3]
                    assert np.array_equal(
                        marks, region_map[cy0:cy1, cx0:cx1]), wid
        assert instance._window_done_seen == oracle.seen
        assert instance._window_done_region == oracle.region
        probed.update((wid, kept[0])
                      for wid, kept in instance._done_probes.items())

    order = _h3_done_oracle.certificate_order(instance.row)
    for folded, (page, ty, tx) in enumerate(order):
        event = _h3_done_oracle.EVENTS.get(folded)
        if event is not None:
            target, event_page, native_affine = event
            for copy in _h3_done_oracle.COPIES[:copies]:
                reopened.extend(_pose(
                    instance, oracle, revisions,
                    _h3_done_oracle.as_copy(target, copy),
                    *_h3_done_oracle.copy_pose(copy, event_page,
                                               native_affine)))
                check(asks == "every")
        instance._fold(_h3_facts.certificate(page, ty, tx))
        check(asks == "every")
    check(True)
    assert len(probes) == len(probed), (
        "a pose was probed more than once: a certificate or an asker at "
        "another level re-probed it")
    # the run has to have bitten both ways in every copy, or it proved
    # nothing
    for copy in _h3_done_oracle.COPIES[:copies]:
        assert any(wid[0] == copy[0] and wid[2] == copy[1]
                   for wid in reopened), (
            f"no revision in {copy} re-opened a window judged done")
        assert sum(wid[0] == copy[0] and wid[2] == copy[1]
                   for wid in judged_done) >= 4, judged_done
        assert not instance.window_extent_done(_h3_done_oracle.as_copy(
            _h3_done_oracle.DEAD, copy)), (
            "an all-unsupported extent is dead, not done")


#: A certificate of the replay test: its tile and stream.
CertTile = tuple[int, int, int, str]


def _live_sequence(row: object,
                   ) -> tuple[list[CertTile], dict[int, tuple], int]:
    """The parity run's sequence for `row`'s coding: every tile of both
    pages in every stream, the tiles in the parity test's seeded
    shuffle; the EVENTS keyed by how many certificates fold before them;
    and where the mid-run snapshot is taken.  With one stream these are
    the parity test's order, EVENTS and `MID_RUN`.  With several, each
    tile's streams fold one after another in a seeded order of their
    own, so a tile is completed by whichever stream that order puts
    last, where the snapshot's sort puts the last by name; the events
    and the mid-run point stand at the same fraction of the tiles as in
    the parity test's 98."""
    streams = tuple(stream.stream_id for stream in row.streams)
    tiles = _h3_done_oracle.certificate_order(row)
    if len(streams) == 1:
        return ([tile + streams for tile in tiles],
                dict(_h3_done_oracle.EVENTS), MID_RUN)
    rng = np.random.default_rng(_h3_done_oracle.CERTIFICATE_SEED)
    order = [tile + (streams[int(index)],) for tile in tiles
             for index in rng.permutation(len(streams))]

    def scaled(folded: int) -> int:
        return folded * len(tiles) // PARITY_TILES * len(streams)

    events = {scaled(folded): event
              for folded, event in _h3_done_oracle.EVENTS.items()}
    return order, events, scaled(MID_RUN)


def _drive(instance: engine._Engine, revisions: dict[tuple, int],
           order: list[CertTile], events: dict[int, tuple], folds: range,
           copies: int, rng: np.random.Generator) -> list[tuple]:
    """The parity run's sequence over `folds` (certificates by their
    place in `order`, each event before the certificate it is keyed by),
    a seeded third of the windows asked after every fold, so that kept
    probes and answers are made at many points of the run and read
    after several folds have passed them.  Returns, per pose folded, the
    windows its fold re-opened (`KEY_WINDOW_DONE`)."""
    windows = instance.windows()
    reopened: list[tuple] = []

    def ask() -> None:
        for wid in windows:
            if rng.random() < 1 / 3:
                instance.window_fully_done(wid)
                instance.window_extent_done(wid)

    for folded in folds:
        event = events.get(folded)
        if event is not None:
            target, event_page, native_affine = event
            for copy in _h3_done_oracle.COPIES[:copies]:
                moved = _h3_done_oracle.as_copy(target, copy)
                revisions[moved] = revisions.get(moved, -1) + 1
                changed, keys, _kind = instance._fold(
                    _h3_done_oracle.placement(
                        moved, *_h3_done_oracle.copy_pose(
                            copy, event_page, native_affine),
                        revisions[moved]))
                assert changed, moved
                reopened.append((folded, moved, tuple(
                    key[1] for key in keys if key[0] == KEY_WINDOW_DONE)))
                ask()
        page, ty, tx, stream_id = order[folded]
        instance._fold(replace(_h3_facts.certificate(page, ty, tx),
                               stream_id=stream_id))
        ask()
    return reopened


def _resumed(live: engine._Engine, run_dir: Path,
             copies: int) -> engine._Engine:
    """A fresh engine resumed from the live one's snapshot as `--resume`
    does it (`engine._Engine.run`): the captures declared first, in
    capture order, then the snapshot written by the receiver's writer,
    read back by its reader and folded by `_replay` -- placements sorted
    by window, then certificates sorted by tile and stream, all after
    every pose, where the live run interleaved them in its own order."""
    path = run_dir / snapshot.NAME
    snapshot.write(path, snapshot.collect(live))
    resumed = engine._Engine(replace(live._request, run_dir=run_dir), [])
    resumed._ingest(_h3_done_oracle.capture(regions=2 if copies > 1 else 1))
    if copies > 1:
        resumed._ingest(_h3_done_oracle.capture(
            capture_id=_h3_done_oracle.SECOND_CAPTURE))
    resumed._replay(snapshot.read(path))
    return resumed


def _unplaced_memo(instance: engine._Engine) -> tuple[dict, dict]:
    """The re-opening memo over the unplaced windows: a window that has
    placed leaves it lazily, at its region's next re-opening, so a live
    run may still hold one a replay never noted."""
    unplaced = {wid for wid in instance.windows()
                if instance.placement(wid) is None}
    seen = {wid: done for wid, done in instance._window_done_seen.items()
            if wid in unplaced}
    region = {key: frozenset(wids & unplaced)
              for key, wids in instance._window_done_region.items()
              if wids & unplaced}
    return seen, region


def _assert_same_done_state(live: engine._Engine,
                            resumed: engine._Engine) -> None:
    """Every pose, every page's grid, every window's verdict, every
    unplaced window's marks and the re-opening memo: the resumed
    engine's, judged on what its replay kept, are the live engine's,
    served from what the live run kept."""
    assert resumed.windows() == live.windows()
    assert resumed.placements() == live.placements()
    for wid in live.placements():
        mine, theirs = live.placement(wid), resumed.placement(wid)
        assert (theirs.page, tuple(theirs.native_affine), theirs.quality) \
            == (mine.page, tuple(mine.native_affine), mine.quality), wid
    assert resumed.certificate_keys() == live.certificate_keys()
    for page in _h3_done_oracle.PAGES:
        assert np.array_equal(resumed.done_grid(page), live.done_grid(page))
    verdicts: set = set()
    for wid in live.windows():
        verdict = live.window_fully_done(wid)
        assert resumed.window_fully_done(wid) is verdict, wid
        if live.placement(wid) is not None:
            continue
        verdicts.add(verdict)
        marks = live.window_done_cells(wid)
        again = resumed.window_done_cells(wid)
        assert (again is None) is (marks is None), wid
        if marks is not None:
            assert np.array_equal(again, marks), wid
    assert verdicts == {True, False}, (
        "the unplaced windows must be both done and open here, or the "
        "comparison proved nothing")
    assert _unplaced_memo(resumed) == _unplaced_memo(live)


#: The mid-run snapshot, after 80 of the 98 certificates: past a pose
#: pushed off its page and back, poses moved to the other page and a
#: first placement (EVENTS 20 to 78), with six of the eight unplaced
#: windows done, and before the first placement at 84 and the revision
#: at 90, which the resumed engine takes on what its replay kept.
MID_RUN = 80
#: The parity test's sequence: both pages' tiles of the 7 x 7 K coding.
PARITY_TILES = 2 * 7 * 7
#: A coding of three streams at the K coding's cell (1/200 inch), so
#: that a tile is done only when its last stream lands.
STREAMS_FORMAT_REF = "c3-cmy8-r0550x0550x0547@10x10"


@pytest.mark.parametrize(
    ("stop", "copies", "format_ref"),
    (("mid", 1, _h3_facts.FORMAT_REF), ("end", 1, _h3_facts.FORMAT_REF),
     ("mid", 3, _h3_facts.FORMAT_REF), ("mid", 1, STREAMS_FORMAT_REF)),
    ids=("mid-run", "run-end", "mid-run-copies", "mid-run-streams"))
def test_a_resumed_runs_done_check_is_the_live_runs(tmp_path, stop, copies,
                                                    format_ref):
    """THE LAW: what the done check answers is a function of the facts
    folded, not of the order they were folded in nor of when it was
    asked.  The answers are every page's done grid (stepped by the
    certificate fold), `window_fully_done` of every window, the marks
    of every unplaced window, the re-opening memo, and the windows a
    later pose change re-opens.  What the check KEEPS is not the same
    after a resume and need not be: the replay places each region's
    windows in another order (asserted below, so that the comparison is
    not of two runs in one order), and its kept probes and answers were
    made at other points of other runs.

    The planted region of the parity test runs its live sequence --
    first poses, certificates in a seeded shuffle, revisions and first
    placements between them, a seeded third of the windows asked after
    every fold -- to a snapshot taken mid-run (`mid`) or at its end.  A
    fresh engine resumes from that snapshot as a `--resume` does, in
    the snapshot's order: every placement in window order before any
    certificate, the certificates in tile and stream order.  The two
    engines agree on every pose, every page's done grid,
    `window_fully_done` of every window, placed and unplaced, the marks
    of every unplaced window (`window_done_cells`) and the memo of the
    unplaced ones.  After a mid-run snapshot both engines then take the
    rest of the live sequence, from the same revisions and with the same
    seeded asks, and every pose folded re-opens the same windows on
    both; they agree again at the end.  `copies` plants the region three
    times (two regions of a capture and a second capture);
    `mid-run-streams` runs the sequence on a coding of three streams,
    where which certificate completes a tile depends on the order."""
    instance = _h3_done_oracle.planted_engine(tmp_path / "live", format_ref,
                                              copies=copies > 1)
    for copy in _h3_done_oracle.COPIES[:copies]:
        _h3_done_oracle.plant_windows(instance, copy)
    live, _oracle, revisions = _planted_on(instance, copies)
    order, events, mid_run = _live_sequence(live.row)
    stop_at = mid_run if stop == "mid" else len(order)
    _drive(live, revisions, order, events, range(stop_at), copies,
           np.random.default_rng(_h3_done_oracle.CERTIFICATE_SEED))
    (tmp_path / "resumed").mkdir()
    resumed = _resumed(live, tmp_path / "resumed", copies)
    # the replay placed each region's windows in another order than the
    # live run, so the kept list it scans is not the live one's
    assert any(resumed._region_placed[region] != placed
               and set(resumed._region_placed[region]) == set(placed)
               for region, placed in live._region_placed.items())
    _assert_same_done_state(live, resumed)
    if stop_at == len(order):
        return
    rest = range(stop_at, len(order))
    revisions_at_snapshot = dict(revisions)
    reopened = _drive(live, revisions, order, events, rest, copies,
                      np.random.default_rng(
                          _h3_done_oracle.CERTIFICATE_SEED + 1))
    assert _drive(resumed, revisions_at_snapshot, order, events, rest,
                  copies, np.random.default_rng(
                      _h3_done_oracle.CERTIFICATE_SEED + 1)) == reopened
    assert reopened, "no pose folded after the snapshot"
    _assert_same_done_state(live, resumed)


@pytest.fixture()
def planted_asked(tmp_path: Path) -> tuple:
    """The planted region with half of each page certified and every
    window asked once, so that every pose a check needs is probed."""
    instance, oracle, revisions = _planted(tmp_path)
    order = _h3_done_oracle.certificate_order(instance.row)
    for page, ty, tx in order[:len(order) // 2]:
        instance._fold(_h3_facts.certificate(page, ty, tx))
    for wid in instance.windows():
        instance.window_extent_done(wid)
    return instance, oracle, revisions, order[len(order) // 2:]


def test_a_certificate_re_probes_no_pose(planted_asked, monkeypatch):
    """Every pose a check needs already probed (the fixture asks every
    window with both pages carrying a done tile): the rest of the
    certificates, every window asked after each, probe nothing.  What a
    pose lands on does not move with the certificates.  (A pose is
    probed the first time a check consults it on a page with a done
    tile, so the certificate that gives a page its first done tile is
    followed by the first probes of that page's poses; the parity run
    holds that each pose is probed once.)"""
    instance, _oracle, _revisions, rest = planted_asked
    windows = instance.windows()
    before = [instance.window_extent_done(wid) for wid in windows]
    calls = _counting_probe(monkeypatch)
    for page, ty, tx in rest:
        instance._fold(_h3_facts.certificate(page, ty, tx))
        for wid in windows:
            instance.window_extent_done(wid)
    after = [instance.window_extent_done(wid) for wid in windows]
    assert before != after, "the certificates must turn some answer"
    assert calls == [], (
        "what a pose lands on does not move with the certificates: a "
        "certificate re-probes no pose")


def test_a_pose_change_probes_the_one_window_that_moved(planted_asked,
                                                        monkeypatch):
    instance, oracle, revisions, _rest = planted_asked
    windows = instance.windows()
    calls = _counting_probe(monkeypatch)
    moved = _h3_done_oracle.wid(1, (20, 20, 60, 60))
    revised = _h3_done_oracle.affine(3.0, (10.0, 10.0))
    _pose(instance, oracle, revisions, moved, 0, revised)
    for _again in range(2):
        for wid in windows:
            instance.window_extent_done(wid)
    assert calls == [(moved[3], revised)], (
        "a pose change re-probes the window that moved, once, and no other")
    placing = _h3_done_oracle.wid(1, (50, 0, 100, 50))
    first = _h3_done_oracle.affine(3.0, (2.0, 2.0))
    _pose(instance, oracle, revisions, placing, 0, first)
    for wid in windows:
        instance.window_extent_done(wid)
    assert calls[1:] == [(placing[3], first)], (
        "a first placement probes that window and no other")


def test_an_asker_probes_only_the_placed_windows_overlapping_it(
        tmp_path, monkeypatch):
    """Nothing probed yet, two placed windows, both pages with a done
    tile: the asker's check probes the one whose extent overlaps its own
    and not the other, so no map of the region is built for it."""
    instance = _h3_done_oracle.planted_engine(tmp_path)
    _h3_done_oracle.plant_windows(instance)
    near = _h3_done_oracle.wid(1, (0, 50, 50, 100))
    far = _h3_done_oracle.wid(0, (60, 10, 100, 40))
    asker = _h3_done_oracle.wid(0, (30, 70, 70, 100))
    near_affine = _h3_done_oracle.affine(3.0, (5.0, -20.0))
    instance._fold(_h3_done_oracle.placement(near, 1, near_affine))
    instance._fold(_h3_done_oracle.placement(
        far, 0, _h3_done_oracle.affine(2.5, (-30.0, 7.0), shear=0.2)))
    instance._fold(_h3_facts.certificate(0, 0, 0))
    instance._fold(_h3_facts.certificate(1, 0, 0))
    calls = _counting_probe(monkeypatch)
    instance.window_extent_done(asker)
    assert calls == [(near[3], near_affine)], (
        "an asker probes the placed windows overlapping it, and no other")


#: An asker under one pose alone: the plan's window of level 0, placed on
#: page 0 at three page cells a region cell, puts the asker's cells on
#: page rows 16 to 73 and columns 16 to 133, tiles (0, 0) to (1, 2).  A
#: tile of page 0 it does not reach is certified first: a page with no
#: done tile at all is one an answer waits on whole.
LONE_ASKER = _h3_done_oracle.wid(0, (5, 5, 25, 45))
LONE_TILES = ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2))


def _lone(run_dir: Path) -> engine._Engine:
    instance = _h3_done_oracle.planted_engine(run_dir)
    _h3_done_oracle.plant_windows(instance)
    instance._fold(_h3_done_oracle.placement(
        _h3_done_oracle.wid(0, _h3_done_oracle.PLAN), 0,
        _h3_done_oracle.affine(3.0, (0.0, 0.0))))
    instance._fold(_h3_facts.certificate(0, 6, 6))
    return instance


def test_a_false_answer_is_kept_until_a_tile_it_waits_for_is_done(
        tmp_path, monkeypatch):
    """The asker waits for the six tiles it lands on and is re-judged when
    one of them completes, never for another tile."""
    instance = _lone(tmp_path)
    assert instance.window_extent_done(LONE_ASKER) is False
    judged = _counting_judge(instance, monkeypatch)
    for page, ty, tx in ((0, 5, 5), (0, 2, 0), (1, 0, 0)):
        instance._fold(_h3_facts.certificate(page, ty, tx))
        assert instance.window_extent_done(LONE_ASKER) is False
    assert judged == [], "a tile it does not wait for re-judges nothing"
    for ty, tx in LONE_TILES:
        instance._fold(_h3_facts.certificate(0, ty, tx))
        instance.window_extent_done(LONE_ASKER)
    assert judged == [LONE_ASKER] * len(LONE_TILES)
    assert instance.window_extent_done(LONE_ASKER) is True


def test_a_true_answer_stands_until_a_pose_it_consulted_moves(
        tmp_path, monkeypatch):
    """A new pose and a certificate only add marks: an answer already
    true is kept through both, and re-judged when its own pose moves."""
    instance = _lone(tmp_path)
    for ty, tx in LONE_TILES:
        instance._fold(_h3_facts.certificate(0, ty, tx))
    assert instance.window_extent_done(LONE_ASKER) is True
    judged = _counting_judge(instance, monkeypatch)
    instance._fold(_h3_done_oracle.placement(
        _h3_done_oracle.CHILD_A, 1, _h3_done_oracle.affine(4.0, (0.0, 0.0))))
    instance._fold(_h3_facts.certificate(0, 4, 4))
    assert instance.window_extent_done(LONE_ASKER) is True
    assert judged == []
    # a quarter-cell shift: the asker's cells stay on the same six tiles
    instance._fold(_h3_done_oracle.placement(
        _h3_done_oracle.wid(0, _h3_done_oracle.PLAN), 0,
        _h3_done_oracle.affine(3.0, (0.25, 0.25)), revision=1))
    assert instance.window_extent_done(LONE_ASKER) is True
    assert judged == [LONE_ASKER], (
        "a change of a consulted pose re-judges the answer it held")


def test_an_asker_that_places_leaves_the_asks(tmp_path):
    """A placed window is judged on its reach (`window_fully_done`), so
    its answer as an asker is dropped when it places, not kept for good."""
    instance = _lone(tmp_path)
    assert instance.window_fully_done(LONE_ASKER) is False
    assert LONE_ASKER in instance._done_asks
    instance._fold(_h3_done_oracle.placement(
        LONE_ASKER, 0, _h3_done_oracle.affine(3.0, (0.0, 0.0))))
    assert LONE_ASKER not in instance._done_asks


def test_a_pose_change_re_judges_only_the_suppressed_windows_it_reaches(
        planted_asked, monkeypatch):
    """Every tile certified, every unplaced window judged: of the windows
    suppressed as done, a move of one pose re-judges those whose extent
    overlaps the moved window's, and no other."""
    instance, oracle, revisions, rest = planted_asked
    for page, ty, tx in rest:
        instance._fold(_h3_facts.certificate(page, ty, tx))
    for wid in instance.windows():
        assert instance.window_fully_done(wid) is oracle.window_fully_done(
            wid)
    moved = _h3_done_oracle.wid(0, (60, 10, 100, 40))
    suppressed = sorted(instance._window_done_region[(moved[0], moved[2])])

    def reaches(wid: tuple) -> bool:
        (a0, a1, a2, a3), (b0, b1, b2, b3) = wid[3], moved[3]
        return a0 < b2 and b0 < a2 and a1 < b3 and b1 < a3

    assert {reaches(wid) for wid in suppressed} == {True, False}
    asked: list = []
    real = instance.window_extent_done
    monkeypatch.setattr(instance, "window_extent_done",
                        lambda wid: asked.append(wid) or real(wid))
    _pose(instance, oracle, revisions, moved, 0,
          _h3_done_oracle.affine(2.5, (-29.0, 7.0), shear=0.2))
    assert asked == [wid for wid in suppressed if reaches(wid)]


def test_a_regions_frames_agree_at_every_level_in_what_the_probe_reads(
        tmp_path):
    """The premise of a probe kept per placed window, not per asking
    level: one fold makes a region's frame at every level of a capture
    from the one region, so what the probe reads (the native origin and
    pitch) and what the asker reads (the cell shape and support) is the
    same whichever level's frame it is read off."""
    instance = engine._Engine(data.DecodeRequest(
        scans=(Path("scan.tiff"),), dpis=(1200.0,),
        format_ref=_h3_facts.FORMAT_REF, max_pages=1, workers=1,
        complete=False, no_close=False, diag_port=None, run_dir=tmp_path),
        [])
    scales = (Fraction(1), Fraction(3, 2), Fraction(2))
    instance._ingest(_h3_done_oracle.capture(scales))
    instance._ingest(_h3_done_oracle.survey())
    frames = [instance.frame((_h3_facts.CAPTURE_ID, level, 0))
              for level in range(len(scales))]
    assert len({frame.scale for frame in frames}) == len(scales)
    for frame in frames[1:]:
        assert frame.origin_native_yx == frames[0].origin_native_yx
        assert frame.pitch_native_px == frames[0].pitch_native_px
        assert frame.shape_cells == frames[0].shape_cells
        assert np.array_equal(frame.support_cells, frames[0].support_cells)


def test_the_done_grid_moves_only_on_the_certificate_completing_a_tile(
        tmp_path):
    """The colour coding's three streams, every tile of the page and one
    tile off its grid, one certificate at a time in a seeded shuffle: the
    grid equals the frozen grid at every step, is a new array exactly
    when a certificate completes an in-grid tile, and no grid handed out
    is ever written."""
    instance = _h3_done_oracle.planted_engine(
        tmp_path, _h3_sims.COLOR_FORMAT_REF)
    tiles_y, tiles_x = instance.row.tiles_yx
    streams = [stream.stream_id for stream in instance.row.streams]
    keys = [(ty, tx, stream) for ty in range(tiles_y)
            for tx in range(tiles_x) for stream in streams]
    keys += [(tiles_y, 0, stream) for stream in streams]
    rng = np.random.default_rng(_h3_done_oracle.CERTIFICATE_SEED)
    handed: list = []
    moved = 0
    for index in rng.permutation(len(keys)):
        ty, tx, stream = keys[int(index)]
        before = instance.done_grid(0)
        instance._fold(data.Certificate(
            page=0, ty=ty, tx=tx, stream_id=stream,
            user_bits=np.zeros(8, np.uint8), source="probe"))
        after = instance.done_grid(0)
        completes = ty < tiles_y and all(
            instance.has_certificate((0, ty, tx, name)) for name in streams)
        assert (after is not before) == completes, (ty, tx, stream)
        moved += after is not before
        assert np.array_equal(after, _h3_done_oracle.done_tile_grid(
            instance.row, instance.certificate_keys(), 0))
        assert not after.flags.writeable
        handed.append((after, after.copy()))
    assert moved == tiles_y * tiles_x and instance.done_grid(0).all()
    assert all(np.array_equal(grid, copy) for grid, copy in handed)


def test_a_certificate_of_a_stream_outside_the_coding_completes_nothing(
        tmp_path):
    """The K coding (one stream, not pooled, so the fold takes a
    certificate of another stream): on a tile already done it completes
    nothing, and the grid handed out stays the page's grid."""
    instance = _h3_done_oracle.planted_engine(tmp_path)
    assert not instance.row.pooled_fountain
    instance._fold(_h3_facts.certificate(0, 0, 0))
    done = instance.done_grid(0)
    assert done[0, 0]
    changed, _keys, _kind = instance._fold(replace(
        _h3_facts.certificate(0, 0, 0), stream_id="foreign"))
    assert changed
    assert instance.done_grid(0) is done


def test_no_production_module_builds_a_region_map():
    """The decode asks per window: `tiles.project_done` keeps its
    definition for the instruments and the probe's tests, and no module
    of the receiver calls it."""
    callers = []
    for path in _h3_support.source_files(
            _h3_support.HOLO3_ROOT,
            exclude_dirs=("__pycache__", "conversion_docs", "tests")):
        text = path.read_text()
        if "project_done" not in text:
            continue
        for node in ast.walk(ast.parse(text, filename=str(path))):
            if (isinstance(node, ast.Call)
                    and getattr(node.func, "attr",
                                getattr(node.func, "id", None))
                    == "project_done"):
                callers.append(str(path.relative_to(_h3_support.HOLO3_ROOT)))
    assert callers == []
