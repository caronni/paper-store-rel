"""profile.py: a pointer.  Part 1 of the residue record (README.md), the run's `CaptureSteps`
fact written as a version-2 list and scored against the lab's by
`measure/e049_blind_steps/score_steps.py`, read the fact's columns of a phase-1 tree: each line's
kind (`data.STEP_KINDS`), each joint's sign and kind.  The fact holds none of them since
2026-11-26 (SAWTOOTH-SPLIT-2026-11-26 section 5: what a sawtooth file carries, the lines with
their region, dots and sign and the joints with their position and signed size), and a snapshot
written by a phase-1 tree no longer loads (`snapshot.read` refuses it by name).

`residue.py` calls this module's `score_all` and `physical_errors` and stops there with an
AttributeError.  The scoring, its error inventory and the records beside it are this module's
text before 2026-11-26 in the repository's history; run part 1 against that tree, on the run
directories that tree wrote.
"""
from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
