"""The operator's row switch: the diag pane's checkboxes, the parked
seats behind them, and the all-on rule (2026-11-21).

Two lanes in one file.  The engine lane drives `_schedule` on a bench
of probe rows, the way test_h3_scheduler_law drives `_fill`; the viewer
lane serves a switch on a loopback port and clicks it over HTTP.  No
decode anywhere: the fast lane.
"""
from __future__ import annotations

import http.client
import json
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import Future

import pytest

from holo.receiver import data, engine, operator
from holo.receiver.descriptor import PluginDescriptor, WorkerBookmark
from holo.receiver.diag import model, report, server
from holo.receiver.tests import _h3_facts

ROW_A = "row_a"
ROW_B = "row_b"
STAGE = "probe"
PRICE = 20
#: A subject's price where a test moves it (monkeypatch.setitem); every
#: other subject costs PRICE.
PRICES: dict[object, int] = {}


def _descriptor(name: str) -> PluginDescriptor:
    def prepare(store: object, subject: object, stage: str) -> object:
        return lambda: data.JobResult((), (), 0.0)

    return PluginDescriptor(
        name=name, subject_kind="probe", born_by=(data.Capture,),
        subjects_of=lambda store, fact: (),
        reads=lambda store, subject: (),
        eligible=lambda store, subject: True,
        stage=lambda store, subject: STAGE,
        cost=lambda store, subject, stage, attempts, last_cost: PRICES.get(
            subject, PRICE),
        retire=lambda store, subject: None,
        prepare=prepare, produces=(), prices=((STAGE, PRICE),))


class _Executor:

    def __init__(self) -> None:
        self.jobs: list = []

    def submit(self, job: object) -> Future:
        future: Future = Future()
        self.jobs.append((job, future))
        return future

    def finish(self, index: int = 0) -> Future:
        job, future = self.jobs[index]
        future.set_result(job())
        return future


def _bench(monkeypatch: pytest.MonkeyPatch,
           workers: int) -> tuple[object, _Executor]:
    instance = _h3_facts.new_engine(workers=workers)
    by_name = dict(engine.DESCRIPTOR_BY_NAME)
    by_name.update({name: _descriptor(name) for name in (ROW_A, ROW_B)})
    monkeypatch.setattr(engine, "DESCRIPTOR_BY_NAME", by_name)
    # the engine's own switch knows the shipped rows; the bench's knows
    # the probes too
    instance._switch = operator.PluginSwitch(by_name)
    return instance, _Executor()


@pytest.fixture()
def bench(monkeypatch: pytest.MonkeyPatch) -> tuple[object, _Executor]:
    return _bench(monkeypatch, workers=4)


def _seat(instance: object, plugin: str,
          subject: object = "s") -> WorkerBookmark:
    worker = WorkerBookmark(plugin=plugin, subject=subject, reads=())
    instance._bookmarks[(plugin, subject)] = worker
    instance._push_worker(worker)
    return worker


def _inflight(instance: object) -> list[str]:
    return sorted(row[0] for row in instance._inflight.values())


def _index_of(instance: object, executor: _Executor, plugin: str) -> int:
    """The executor's index of the one job of `plugin` in flight."""
    found = [index for index, (_job, future) in enumerate(executor.jobs)
             if future in instance._inflight
             and instance._inflight[future][0] == plugin]
    assert len(found) == 1, found
    return found[0]


def _switched(instance: object) -> list[tuple[tuple[str, ...], str]]:
    return [(event.off, event.cause) for event in instance._events
            if isinstance(event, data.PluginSwitched)]


# ------------------------------------------------------- the engine lane


def test_an_untouched_switch_leaves_the_schedule_as_it_was(bench):
    instance, executor = bench
    _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A, ROW_B]
    assert instance._parked == [] and instance._off == frozenset()
    assert _switched(instance) == []
    assert instance._switch.status() == {"rev": 0, "off": []}


def test_a_row_switched_off_keeps_its_seat_beside_the_frontier(bench):
    instance, executor = bench
    worker = _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_B]
    assert [entry[2] for entry in instance._parked] == [ROW_A]
    assert worker.seat_seq == instance._parked[0][1], "the seat is kept"
    assert instance._queued[ROW_A] == 1, "a parked seat is a seat"
    assert instance._frontier == []
    assert _switched(instance) == [((ROW_A,), "operator")]


def test_a_seat_taken_while_the_row_is_off_waits_too(bench):
    instance, executor = bench
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    _seat(instance, ROW_A, "late")
    assert instance._frontier == []
    assert [entry[2:] for entry in instance._parked] == [
        (ROW_A, STAGE, "late")]


def test_switching_a_row_on_re_seats_what_waited_and_fires_it(bench):
    instance, executor = bench
    _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    instance._switch.set_off([])
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A, ROW_B]
    assert instance._parked == []
    assert _switched(instance) == [((ROW_A,), "operator"), ((), "operator")]


def test_nothing_else_to_schedule_flips_every_row_on(bench):
    instance, executor = bench
    _seat(instance, ROW_A)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A]
    assert instance._parked == [] and instance._off == frozenset()
    assert instance._switch.status() == {"rev": 2, "off": []}
    assert _switched(instance) == [((ROW_A,), "operator"), ((), "all_on")]


def test_the_all_on_rule_waits_for_the_last_job_in_flight(bench):
    instance, executor = bench
    _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_B]
    assert instance._switch.status()["off"] == [ROW_A], (
        "a job in flight keeps the operator's set: its merge may seat "
        "rows that are on")
    instance._merge(executor.finish(0))
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A]
    assert instance._switch.status()["off"] == []
    assert [cause for _off, cause in _switched(instance)] == [
        "operator", "all_on"]


def test_a_worker_retired_while_waiting_is_skipped_when_re_seated(bench):
    instance, executor = bench
    worker = _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    instance._retire_worker(worker, "gone")
    assert worker.seat_seq == -1 and instance._queued[ROW_A] == 0
    instance._switch.set_off([])
    skips = instance._stale_skips
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_B]
    assert instance._stale_skips == skips + 1
    assert instance._parked == [] and instance._frontier == []


def test_the_switch_knows_its_rows_and_counts_changes_only():
    switch = operator.PluginSwitch(("a", "b"))
    assert switch.set_off(["b"]) == (1, frozenset({"b"}))
    assert switch.set_off(["b"]) == (1, frozenset({"b"}))
    assert switch.all_on(0) is False, "a stale revision flips nothing"
    assert switch.snapshot() == (1, frozenset({"b"}))
    assert switch.all_on(1) is True
    assert switch.snapshot() == (2, frozenset())
    assert switch.all_on(2) is True, "already on: agreed, no change"
    assert switch.snapshot() == (2, frozenset())
    with pytest.raises(ValueError, match="zz"):
        switch.set_off(["b", "zz"])
    assert switch.status() == {"rev": 2, "off": []}


def test_a_wake_at_a_new_price_while_parked_re_seats_beside_the_frontier(
        bench, monkeypatch):
    instance, executor = bench
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    worker = _seat(instance, ROW_A, "x")
    first = worker.seat_seq
    monkeypatch.setitem(PRICES, "x", PRICE + 10)
    worker.version += 1
    instance._push_worker(worker)
    assert [entry[1:3] for entry in instance._parked] == [
        (first, ROW_A), (worker.seat_seq, ROW_A)], (
        "the new price takes a new seat, parked too; the old one stays "
        "behind, stale, as a superseded heap entry does")
    assert worker.seat_seq > first
    assert instance._queued[ROW_A] == 1, "one worker, one seat"
    assert instance._frontier == []
    instance._switch.set_off([])
    skips = instance._stale_skips
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A, ROW_B], "A fired once"
    assert instance._stale_skips == skips + 1, (
        "the superseded parked entry is skipped at the pop, once")
    assert instance._queued[ROW_A] == 0
    assert instance._parked == [] and instance._frontier == []


def test_a_wake_at_the_same_price_while_parked_keeps_the_seat(bench):
    instance, executor = bench
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    worker = _seat(instance, ROW_A, "x")
    seat = worker.seat_seq
    worker.version += 1
    instance._push_worker(worker)
    assert [entry[1] for entry in instance._parked] == [seat], (
        "seat_stands: a parked seat is a seat, the wake adds none")
    assert worker.seat_seq == seat
    assert instance._queued[ROW_A] == 1
    assert instance._frontier == []


def test_a_job_in_flight_runs_on_and_its_repush_parks_at_the_merge(bench):
    instance, executor = bench
    worker = _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._schedule(executor)
    worker.version += 1
    instance._push_worker(worker)
    assert worker.pending, "a wake on a job in flight is held as pending"
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A, ROW_B], (
        "switching a row off never cancels its job in flight")
    instance._merge(executor.finish(_index_of(instance, executor, ROW_A)))
    assert [entry[2] for entry in instance._parked] == [ROW_A], (
        "the pending repush seats against the applied set: parked")
    assert worker.seat_seq == instance._parked[0][1]
    assert instance._frontier == []
    assert instance._queued[ROW_A] == 1


def test_a_repush_merged_before_the_click_is_applied_moves_at_the_next_turn(
        bench):
    instance, executor = bench
    worker = _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._schedule(executor)
    worker.version += 1
    instance._push_worker(worker)
    instance._switch.set_off([ROW_A])
    instance._merge(executor.finish(_index_of(instance, executor, ROW_A)))
    assert [entry[2] for entry in instance._frontier] == [ROW_A], (
        "a click is applied at the loop top, not at the merge")
    assert instance._parked == []
    instance._schedule(executor)
    assert [entry[2] for entry in instance._parked] == [ROW_A]
    assert worker.seat_seq == instance._parked[0][1]
    assert instance._frontier == []
    assert _inflight(instance) == [ROW_B]
    assert _switched(instance) == [((ROW_A,), "operator")]


def test_stale_parked_entries_alone_never_flip_the_rows_on(bench):
    # The positive twin, a live parked seat with nothing in flight, is
    # test_nothing_else_to_schedule_flips_every_row_on.
    instance, executor = bench
    worker = _seat(instance, ROW_A)
    _seat(instance, ROW_B)
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    instance._retire_worker(worker, "gone")
    instance._merge(executor.finish(_index_of(instance, executor, ROW_B)))
    instance._schedule(executor)
    assert _switched(instance) == [((ROW_A,), "operator")], (
        "no all_on: the parked entry holds no seat, so a flip would "
        "release no work")
    assert instance._switch.status()["off"] == [ROW_A]
    assert instance._off == frozenset({ROW_A})
    assert _inflight(instance) == []
    assert [entry[2] for entry in instance._parked] == [ROW_A], (
        "the stale entry stays, lazily deleted")
    assert instance._frontier == []


def test_one_apply_moves_the_off_set_from_one_row_to_another(monkeypatch):
    instance, executor = _bench(monkeypatch, workers=1)
    _seat(instance, ROW_B, "busy")
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_B], (
        "the one worker is busy: nothing below fires, and a job in "
        "flight holds the all-on rule off")
    _seat(instance, ROW_A, "a")
    _seat(instance, ROW_B, "b")
    instance._switch.set_off([ROW_A])
    instance._schedule(executor)
    instance._switch.set_off([ROW_B])
    instance._schedule(executor)
    # an entry is (cost, seq, plugin, stage, subject): (plugin, subject)
    assert [(e[2], e[4]) for e in instance._frontier] == [(ROW_A, "a")]
    assert [(e[2], e[4]) for e in instance._parked] == [(ROW_B, "b")]
    assert _inflight(instance) == [ROW_B]
    assert _switched(instance) == [((ROW_A,), "operator"),
                                   ((ROW_B,), "operator")]


def test_a_click_during_the_fill_is_applied_never_overwritten(bench):
    instance, executor = bench
    _seat(instance, ROW_A)
    instance._switch.set_off([ROW_A])
    original = instance._fill
    calls: list[int] = []

    def fill_then_click(executor_: object) -> None:
        original(executor_)
        calls.append(1)
        if len(calls) == 1:
            instance._switch.set_off([ROW_B])

    instance._fill = fill_then_click
    instance._schedule(executor)
    assert _inflight(instance) == [ROW_A], (
        "the newer set has A on: re-seated and fired")
    assert instance._switch.status()["off"] == [ROW_B], (
        "the all-on compare-and-swap saw the click and flipped nothing")
    assert _switched(instance) == [((ROW_A,), "operator"),
                                   ((ROW_B,), "operator")]
    assert instance._parked == []


def test_the_switch_under_two_writers_keeps_revisions_monotonic_and_the_set_consistent():
    switch = operator.PluginSwitch(("a", "b"))
    n = 3000
    seen: dict[str, list[tuple[int, frozenset[str]]]] = {
        "operator": [], "engine": []}
    verdicts: list[tuple[int, bool, int, frozenset[str]]] = []

    def operator_thread() -> None:
        for index in range(n):
            seen["operator"].append(
                switch.set_off(["b"] if index % 2 == 0 else []))

    def engine_thread() -> None:
        for _ in range(n):
            rev, off = switch.snapshot()
            seen["engine"].append((rev, off))
            agreed = switch.all_on(rev)
            after = switch.snapshot()
            seen["engine"].append(after)
            verdicts.append((rev, agreed, *after))

    # A short switch interval makes the two threads interleave inside
    # the loops instead of running them one after the other.
    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        threads = [threading.Thread(target=operator_thread),
                   threading.Thread(target=engine_thread)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    finally:
        sys.setswitchinterval(interval)
    for name, states in seen.items():
        revs = [rev for rev, _off in states]
        assert revs == sorted(revs), f"{name} saw the revision go back"
        # Every change flips the one row, from (0, all on): an odd
        # revision has it off, an even one on.
        assert all((rev % 2 == 1) == (off == frozenset({"b"}))
                   for rev, off in states), f"{name} saw a torn change"
    for rev, agreed, after_rev, after_off in verdicts:
        if not agreed:
            assert after_rev > rev, "refused only when a change landed"
        elif after_rev == rev:
            assert after_off == frozenset(), (
                "agreed with nothing landed since: every row is on")
    rev, off = switch.snapshot()
    assert switch.status() == {"rev": rev, "off": sorted(off)}


# ------------------------------------------------------- the viewer lane


def _call(port: int, path: str,
          body: bytes | None = None) -> tuple[int, bytes]:
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}", data=body,
        method="GET" if body is None else "POST",
        headers={} if body is None else {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def _post(port: int, off: object) -> tuple[int, bytes]:
    return _call(port, "/switch", json.dumps({"off": off}).encode("utf-8"))


def test_a_viewer_without_an_engine_has_no_switch():
    instance = server.serve(0, [])
    assert instance is not None
    try:
        code, body = _call(instance.port, "/status")
        assert code == 200
        assert "switch" not in json.loads(body)["scheduler"]
        code, _body = _post(instance.port, [])
        assert code == 404
    finally:
        instance.stop()


def test_a_pinned_viewer_refuses_the_click_and_still_shows_the_switch():
    switch = operator.PluginSwitch(("survey", "place"))
    instance = server.serve(0, [], None, switch)
    assert instance is not None
    try:
        code, _body = _call(instance.port, "/status")
        assert code == 200
        instance.pin()
        code, body = _post(instance.port, ["place"])
        assert code == 409, body
        assert switch.snapshot() == (0, frozenset()), (
            "after the run's end nothing would apply the click, so the "
            "switch must not show it")
        code, body = _call(instance.port, "/status")
        assert code == 200
        assert json.loads(body)["scheduler"]["switch"] == {
            "rev": 0, "off": []}
    finally:
        instance.stop()


def _post_declaring(port: int, declared: str) -> tuple[int, bytes]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.putrequest("POST", "/switch")
        connection.putheader("Content-Type", "application/json")
        connection.putheader("Content-Length", declared)
        connection.endheaders(b'{"off": []}')
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def test_the_viewer_click_moves_the_switch_and_a_refusal_never_does():
    # One viewer for the whole door (whole-lane review, 2026-11-24: each
    # server costs its stop's poll wait).  The refusals run AFTER a good
    # click, so a refusal that resets the switch to its initial state fails.
    switch = operator.PluginSwitch(("survey", "place"))
    instance = server.serve(0, [], None, switch)
    assert instance is not None
    clicked = (1, frozenset({"place"}))
    try:
        code, body = _call(instance.port, "/status")
        assert code == 200
        assert json.loads(body)["scheduler"]["switch"] == {
            "rev": 0, "off": []}
        code, body = _post(instance.port, ["place"])
        assert code == 200
        assert json.loads(body) == {"rev": 1, "off": ["place"]}
        assert switch.snapshot() == clicked
        code, body = _call(instance.port, "/status")
        assert json.loads(body)["scheduler"]["switch"] == {
            "rev": 1, "off": ["place"]}
        malformed = (b"", b"{}", b'{"off": [1]}', b'["place"]', b"null",
                     b'{"off": "place"}', b"not json")
        for raw in malformed:
            code, body = _call(instance.port, "/switch", raw)
            assert code == 400, (raw, body)
            assert body.startswith(b"switch refused: "), (
                raw, "one line, never a traceback")
            assert switch.snapshot() == clicked, (raw, "a refusal moves nothing")
        code, body = _post(instance.port, ["zz"])
        assert code == 400 and b"zz" in body
        assert body.startswith(b"switch refused: ")
        assert switch.snapshot() == clicked, "an unknown row moves nothing"
        for declared in ("-1", str(10 ** 9)):
            code, body = _post_declaring(instance.port, declared)
            assert code == 400, (declared, body)
            assert b"Content-Length" in body, (
                declared, "refused at the cap, before the read")
            assert switch.snapshot() == clicked, declared
        code, body = _call(instance.port, "/nope", b"{}")
        assert code == 404
        assert switch.snapshot() == clicked, "a refused post moves nothing"
        code, _body = _post(instance.port, [])
        assert code == 200, "the viewer still serves a good click"
        assert switch.snapshot() == (2, frozenset())
    finally:
        instance.stop()


def test_the_viewer_door_hands_the_engines_switch_to_the_server(
        monkeypatch):
    calls: list[tuple] = []
    sentinel = object()

    def recording_serve(*args: object, **kwargs: object) -> object:
        # positional or keyword, the door passes four things in order
        calls.append(args + tuple(kwargs.values()))
        return sentinel

    monkeypatch.setattr(server, "serve", recording_serve)
    events: list = []
    board = data.StatBoard()
    switch = operator.PluginSwitch(("survey",))
    assert operator._diag_serve(0, events, board, switch) is sentinel
    assert len(calls) == 1
    port, got_events, got_board, got_switch = calls[0]
    assert port == 0
    assert got_events is events and got_board is board
    assert got_switch is switch, "the viewer clicks the engine's own switch"


def test_the_switch_event_rides_events_jsonl_and_folds_to_nothing(tmp_path):
    event = data.PluginSwitched(off=("place",),
                                cause=operator.SWITCH_OPERATOR)
    path = tmp_path / "events.jsonl"
    report.write_events_jsonl(path, [event])
    assert [json.loads(line) for line in path.read_text().splitlines()] == [
        {"type": "PluginSwitched", "off": ["place"], "cause": "operator"}]
    before = model.empty()
    folded = model.fold(before, [event])
    assert folded.cursor == 1
    assert folded.fold_errors == before.fold_errors, (
        "the folds pass over it, they do not fail on it")
    assert folded.pane_revs == before.pane_revs, "no pane moves on a click"


def test_the_shell_draws_the_checkbox_and_posts_to_the_switch():
    assert '"/switch"' in server._PAGE_HTML
    assert '"checkbox"' in server._PAGE_HTML
