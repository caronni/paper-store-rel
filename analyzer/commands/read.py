"""`analyzer read`: the ladder's pass with an empty ladder."""

from __future__ import annotations

from typing import Any

from . import ladder

SUMMARY = "the evidence stage only (no ladder)"

arguments = ladder.arguments


def run(args: Any) -> int:
    return ladder._pass(args, rungs=())
