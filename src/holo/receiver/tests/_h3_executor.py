"""The hand-driven executor the scheduler tests fill and finish by hand.

Moved out of `test_h3_scheduler_law` on 2026-11-24 (the whole-lane review) so that
`test_h3_field_lifecycle`, which drives the engine's queue with it too, imports no test module.
`test_h3_place_lifecycle` and `test_h3_plugin_switch` still spell their own copies.

Importing this module builds nothing.
"""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import Future


class Executor:
    """`submit` queues a job and its future; nothing runs until `finish(index)` runs that job
    and sets its future's result."""

    def __init__(self) -> None:
        self.jobs: list[tuple[Callable[[], object], Future]] = []

    def submit(self, job: Callable[[], object]) -> Future:
        future: Future = Future()
        self.jobs.append((job, future))
        return future

    def finish(self, index: int = 0) -> Future:
        job, future = self.jobs[index]
        future.set_result(job())
        return future
