"""reader_searcher.py -- the reader's rename Searcher (2026-11-07): the lab's
bootstrap/stage3/lab/search2.py, so the reader's search has the binding swaps
of 2026-11-06 (Searcher.run(..., swaps=True) by default, holders(),
screen_swaps()).  Until 2026-11-08 the lab file was loaded by path and
rw/search2.py, the copy from before the swaps, was the reference of the
byte-identity test; since card 15 of PIPELINE-REVIEW-2026-11-08.md
(2026-11-08) rw/search2.py, rw/ev.py and rw/names2.py are shims for the lab's
modules (rw/labset.py), `import search2` here is the lab's module, and the
reference is the algorithm before the swaps that stage3/lab/
test_search2_swaps.py keeps verbatim (test_reader_searcher.py:
run(swaps=False) here == that orig_run).

The lab module does `import names2 as nm, ev`; both are the lab's modules,
the one ev and names2 this module imports too.  The order tuple is the
caller's: Searcher(primer, maxbytes, ..., orders=TUPLE) (ev has no default).

The guard: a swap {b: n, c: b[1]} hands the partner binding c the letter b[1]
without cand_fn, so a local spelled with a reserved letter (d, a.py's decoder,
which locals may take) could hand it to a module-level binding.  screen_swaps
is overridden to keep only partners c that allowed(c, b[1]) accepts: by
default a module-level binding never takes a letter in `reserved`, the rule
run_search's cand_fn applies to single renames."""
from __future__ import annotations

import os
from typing import Callable

import ev
import names2
import search2 as S

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # bootstrap/
LAB_SEARCH2 = os.path.join(ROOT, 'stage3', 'lab', 'search2.py')
assert os.path.realpath(S.__file__) == os.path.realpath(LAB_SEARCH2), S.__file__
assert S.ev is ev and S.nm is names2, 'the lab search2 must bind the one ev and names2'
LOWER = S.LOWER


class Searcher(S.Searcher):
    """the lab Searcher; a swap never gives a partner binding a letter allowed() refuses."""
    reserved: frozenset[str] = frozenset()

    def allowed(s, binding: tuple, letter: str) -> bool:
        """may binding be spelled letter (module level: not a reserved letter)."""
        return binding[0] != 0 or letter not in s.reserved

    def screen_swaps(s, base: bytes, spans: dict[tuple, list[tuple[int, int]]], b: tuple,
                     refused: list[str], cur: str, tab: dict[tuple, int],
                     only: Callable[[tuple], bool] | None, best: float
                     ) -> list[tuple[float, str, tuple, float | None]]:
        x = b[1]

        def ok(c: tuple) -> bool:
            return (only is None or only(c)) and s.allowed(c, x)
        return super().screen_swaps(base, spans, b, refused, cur, tab, ok, best)
