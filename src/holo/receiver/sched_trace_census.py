"""The bookmark census of the scheduler trace, taken at each dump.

A SIBLING OF ``sched_trace``, split at the 1000-line seam along a
functional joint (2026-11-27, MAIN-THREAD 4.1): ``sched_trace`` keeps the
LEDGER as the run writes it (one ``_Book`` per bookmark), this module
REDUCES those books for ``summary.json`` -- the per-plugin census and
the most-fired subjects.  Pure functions over the books; they write
nothing and run on the engine thread inside the dump, as before.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .sched_trace import _Book

__all__ = ["census", "top_subjects"]


def top_subjects(books: Iterable[_Book], limit: int = 20) -> dict[str, Any]:
    """Per plugin, the ``limit`` subjects that fired most (then woke
    most), each with its whole ledger row."""
    by_plugin: dict[str, list[_Book]] = {}
    for book in books:
        by_plugin.setdefault(book.plugin, []).append(book)
    out: dict[str, Any] = {}
    for plugin, plugin_books in sorted(by_plugin.items()):
        ranked = sorted(plugin_books, key=lambda b: (-b.fires, -b.wakes,
                                              b.subject))[:limit]
        out[plugin] = [{
            "subject": book.subject, "fires": book.fires,
            "wakes": book.wakes, "cpu_s": round(book.cpu_s, 3),
            "zero_yield_fires": book.zero_yield_fires,
            "redundant_fires": book.redundant_fires,
            "certificates": book.certificates,
            "last_cert_fire": book.last_cert_fire,
            "pushes": dict(sorted(book.pushes.items())),
            "pops": dict(sorted(book.pops.items())),
            "retire_cause": book.retire_cause,
        } for book in ranked]
    return out


def census(books: Iterable[_Book]) -> dict[str, Any]:
    """Per plugin, the bookmarks' totals and histograms: how many
    fired, never fired, retired; fires, wakes and cpu; the seat-to-first-
    fire delay."""
    out: dict[str, Any] = {}
    for book in books:
        row = out.setdefault(book.plugin, {
            "bookmarks": 0, "fired": 0, "never_fired": 0,
            "retired": 0, "births": 0, "rebirths": 0,
            "wakes": 0, "fires": 0, "cpu_s": 0.0,
            "zero_yield_fires": 0, "zero_yield_cpu_s": 0.0,
            "redundant_fires": 0, "redundant_cpu_s": 0.0,
            "max_seats_one_bookmark": 0,
            "fires_hist": {}, "wakes_per_fire_hist": {},
            "seat_to_first_fire_s": {"n": 0, "sum": 0.0, "max": 0.0}})
        row["bookmarks"] += 1
        row["births"] += book.births
        row["rebirths"] += book.rebirths
        row["wakes"] += book.wakes
        row["fires"] += book.fires
        row["cpu_s"] += book.cpu_s
        row["zero_yield_fires"] += book.zero_yield_fires
        row["zero_yield_cpu_s"] += book.zero_yield_cpu_s
        row["redundant_fires"] += book.redundant_fires
        row["redundant_cpu_s"] += book.redundant_cpu_s
        row["max_seats_one_bookmark"] = max(
            row["max_seats_one_bookmark"], book.max_seats)
        if book.fires:
            row["fired"] += 1
        else:
            row["never_fired"] += 1
        if book.retire_cause is not None:
            row["retired"] += 1
        label = str(book.fires) if book.fires <= 10 else ">10"
        row["fires_hist"][label] = row["fires_hist"].get(label, 0) + 1
        if book.fires:
            per = book.wakes // book.fires
            bucket = ("0" if per == 0 else "1" if per == 1
                      else "2-9" if per < 10 else "10-99" if per < 100
                      else "100-999" if per < 1000 else ">=1000")
            row["wakes_per_fire_hist"][bucket] = \
                row["wakes_per_fire_hist"].get(bucket, 0) + 1
        if (book.first_seat_wall_s is not None
                and book.first_fire_wall_s is not None):
            delay = book.first_fire_wall_s - book.first_seat_wall_s
            stat = row["seat_to_first_fire_s"]
            stat["n"] += 1
            stat["sum"] += delay
            stat["max"] = max(stat["max"], delay)
    for row in out.values():
        row["cpu_s"] = round(row["cpu_s"], 3)
        row["zero_yield_cpu_s"] = round(row["zero_yield_cpu_s"], 3)
        row["redundant_cpu_s"] = round(row["redundant_cpu_s"], 3)
        stat = row["seat_to_first_fire_s"]
        stat["mean"] = round(stat["sum"] / stat["n"], 4) if stat["n"] \
            else 0.0
        stat["sum"] = round(stat["sum"], 3)
        stat["max"] = round(stat["max"], 4)
        row["fires_hist"] = dict(sorted(row["fires_hist"].items()))
        row["wakes_per_fire_hist"] = dict(
            sorted(row["wakes_per_fire_hist"].items()))
    return dict(sorted(out.items()))
