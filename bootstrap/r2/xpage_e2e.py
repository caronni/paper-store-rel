#!/usr/bin/env python3
"""RETIRED 2026-11-06 with R2-FORMAT v2 (bootstrap/R2-FORMAT.md; the measured
record: bootstrap/STAGE2-REVAMP-2026-11-05.md).

This was the end-to-end check of v1's copies-across-pages amendment of
2026-10-20 night: the stand-in payload's pages, the placement of every copy
for P = 1 .. 13 against the generator before the amendment, the pooled seed
reads old layout against new, and the near-white page.  v2 has no copies,
no placement, no groups and no white slots: every slot of the two pages
carries a distinct residue block, and any N of them give the payload back.
Nothing of this harness's purpose remains, so its code is retired; it lives
in git history (bootstrap/r2/xpage_e2e.py at 1eff1768 and earlier).

What replaced it: bootstrap/r2/test_gen_v1.py (the v2 generator, verifier,
genie and camera) and the chain's own e2e (bootstrap/stage1/e2e.py), which
generates, verifies, renders and reads the pages of the build.
"""
import sys


def main() -> int:
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
