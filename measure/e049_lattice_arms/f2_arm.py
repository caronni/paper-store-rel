"""f2_arm.py: a pointer.  STEP-TERMS-PLAN F2's bar, the production lattice rule on M0's forty
stored windows of page 7 (README.md, "F2, 2026-11-21" and "The pose's pitch from the lines and
the second sign"), ran the receiver's own code of that day: the lattice from the region's dots
(`place_pass.lattice_hypotheses` over `page_steps.region_dots`), the window placed once per sign
hypothesis (`place_pass.window_fits`) and the blind list made into the fact by
`measure/e049_placement_control/inject.py`'s `steps_of`.  None of these is in the tree since
2026-11-26 (SAWTOOTH-SPLIT-2026-11-26): the window fit looks for the cell size a capture's
sawtooth file gives its region (`place_pass.lattice_prior`), every line of a file carries its
sign, and a list reaches a decode as a file (`./confetti.py sawtooth SCAN --list LIST`).

The arm, its commands and the records the README cites are this module's text before 2026-11-26
in the repository's history; run it against that tree, on a copy of its src as its docstring
says.
"""
from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
