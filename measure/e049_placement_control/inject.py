"""inject.py: a pointer.  A capture's step profile reaches a decode as its sawtooth file
(SAWTOOTH-SPLIT-2026-11-26 section 6), no longer as a fact written into a snapshot:

    ./confetti.py sawtooth SCAN --dpi N --format REF --list LIST [--list-sign loss|gain] --out DIR
    ./confetti3.py decode SCAN --dpi N --format REF --sawtooth DIR/SCAN-STEM.sawtooth.json ...

`src/holo/sawtooth/lists.py` reads the lists this module read (the port's and blind.py's in px
edges, the lab's version 2 and version 1 by centre).  This module's injection, which the records
beside it cite, is its text before 2026-11-26 in the repository's history.

Two drivers still call names this module no longer has and stop with an AttributeError when run:
`measure/e049_lattice_arms/f2_arm.py` (`inject.steps_of`) and
`measure/e049_steps_residue/residue.py` (`inject.lab_steps`, in `self_check`).  Both build the
fact from a list; run either against the tree before 2026-11-26, where those names live.
"""
from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
