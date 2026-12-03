"""The engine thread's clocks, for the scheduler trace.

A SIBLING OF ``sched_trace``, split at the 1000-line seam along a
functional joint (2026-11-27, MAIN-THREAD 4.1): ``sched_trace`` keeps the
scheduler's LEDGER (wakes, seats, pops, fires, bookmarks), this module
keeps the TIME of the engine thread -- where its wall went, what the
tracer itself cost, and how much CPU the thread really had.

* ``Clock`` -- the exclusive category clock.  A nested region charges
  its own bucket and its parent pays only the time outside it, so the
  totals sum to the traced wall.  One of the buckets is the TRACER's own
  (``TRACER``): the input digests, the fold recorder's comparisons, the
  timeline rows and the dumps run inside it, so they leave the
  ``prepare``, fold, ``other`` and ``operator`` figures they used to sit
  in.
* ``Clock.mark`` / ``Clock.since`` -- the inclusive meters' reading: the
  wall between the two, LESS the tracer's own work inside it.  The
  callback table, the fold seconds by fact type and the named work
  meter all read through it.
* ``Inclusive`` -- one such table: calls and seconds by name.
* ``ThreadCpu`` -- ``time.thread_time()`` of the thread that armed the
  trace (the engine thread, at ``_start``), read only on that thread.

MEASUREMENT ONLY and DEFAULT OFF with the rest of the instrument:
nothing here is constructed unless ``HOLO3_SCHED_TRACE`` armed the
trace, and no scheduling decision reads any of it.
"""
from __future__ import annotations

import threading
import time
from typing import Any

__all__ = ["CATEGORIES", "TRACER", "BUSY_EXCLUDED", "Clock", "Inclusive",
           "ThreadCpu", "busy_s"]

#: The tracer's own bucket: the work the instrument does that the run
#: would not do untraced -- the input digests (`SchedTrace.note_input`),
#: the fold recorder's comparisons and writes (`FoldRecorder.note`,
#: `flush`), the timeline rows (`sample`) and the dumps (`_dump`, inside
#: the operator door's `operator` bracket).  Added 2026-11-27; a
#: schema-1 summary has no such bucket.
TRACER = "tracer"

#: EXCLUSIVE main-thread categories: a nested region charges its own
#: bucket and its parent pays only the time outside it, so the totals
#: sum to the traced wall.
CATEGORIES: tuple[str, ...] = (
    "fold", "births", "touch", "push", "fill", "merge", "close", "wait",
    "stat", "operator", "intake", "snapshot", TRACER, "other")

#: What `main_thread_busy_s` leaves out: the idle wait, and the intake,
#: which runs before any worker exists.  The busy figure WITHOUT the
#: tracer leaves out `TRACER` as well.
BUSY_EXCLUDED: tuple[str, ...] = ("wait", "intake")


def busy_s(totals_s: dict[str, float], tracer: bool = True) -> float:
    """The busy seconds of one category table: every bucket but the
    wait and the intake, and with ``tracer=False`` not the tracer's own
    either."""
    left_out = BUSY_EXCLUDED if tracer else BUSY_EXCLUDED + (TRACER,)
    return sum(value for name, value in totals_s.items()
               if name not in left_out)


class Clock:
    """Exclusive main-thread accounting over a category stack."""

    __slots__ = ("totals", "_stack", "_mark")

    def __init__(self) -> None:
        self.totals: dict[str, int] = {name: 0 for name in CATEGORIES}
        self._stack: list[str] = ["other"]
        self._mark = time.perf_counter_ns()

    def enter(self, category: str) -> None:
        now = time.perf_counter_ns()
        self.totals[self._stack[-1]] += now - self._mark
        self._mark = now
        self._stack.append(category)

    def leave(self) -> None:
        now = time.perf_counter_ns()
        self.totals[self._stack[-1]] += now - self._mark
        self._mark = now
        if len(self._stack) > 1:
            self._stack.pop()

    def settle(self) -> None:
        now = time.perf_counter_ns()
        self.totals[self._stack[-1]] += now - self._mark
        self._mark = now

    def mark(self) -> tuple[int, int]:
        """The start of an inclusive reading: the wall now, and the
        tracer's own nanoseconds so far."""
        return time.perf_counter_ns(), self.totals[TRACER]

    def since(self, mark: tuple[int, int]) -> int:
        """Nanoseconds since ``mark``, less the tracer's own work in
        between.  The wall is read FIRST, so the subtraction's own
        bookkeeping is not charged (review 2026-09-17, B-1).  Exact for a
        tracer bracket that opened and closed inside the reading, which
        is the only kind there is: every one is an enter/leave pair in
        one function."""
        now = time.perf_counter_ns()
        return (now - mark[0]) - (self.totals[TRACER] - mark[1])


class Inclusive:
    """Calls and nanoseconds by name, INCLUSIVE: nested work is in its
    parent's figure too, as in the callback table."""

    __slots__ = ("_rows",)

    def __init__(self) -> None:
        self._rows: dict[str, list[int]] = {}

    def add(self, name: str, elapsed_ns: int) -> None:
        row = self._rows.get(name)
        if row is None:
            self._rows[name] = [1, int(elapsed_ns)]
        else:
            row[0] += 1
            row[1] += int(elapsed_ns)

    def summary(self) -> dict[str, dict[str, Any]]:
        return {name: {"calls": row[0], "wall_s": round(row[1] / 1e9, 6)}
                for name, row in sorted(self._rows.items())}


class ThreadCpu:
    """The CPU seconds of the thread that built this, since it was built.

    Built at arming, on the engine thread (`_Engine._start`), so the
    figure is the engine thread's own CPU beside its elapsed wall: the
    difference is time the thread was runnable or blocked but not on a
    core.  A read on any other thread answers None rather than another
    thread's clock."""

    __slots__ = ("_ident", "_started_s")

    def __init__(self) -> None:
        self._ident = threading.get_ident()
        self._started_s = time.thread_time()

    def read_s(self) -> float | None:
        if threading.get_ident() != self._ident:
            return None
        return time.thread_time() - self._started_s
