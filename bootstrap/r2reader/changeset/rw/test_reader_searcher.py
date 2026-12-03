"""test_reader_searcher.py -- the reader's rename Searcher on the lab's search2 (rw/reader_searcher.py), fast.

1. run(swaps=False) is byte-identical (text, score, log but the seconds) to the searcher of
   before, full and window mode, on a small text, unconstrained and with run_search's cand_fn
   (no module-level d).  The searcher of before was rw/search2.py until 2026-11-08; since
   card 15 of PIPELINE-REVIEW-2026-11-08.md rw/search2.py is a shim for the lab's module, and
   the reference is orig_run, the algorithm before the swaps that stage3/lab/
   test_search2_swaps.py keeps verbatim (loaded by path).
2. The guard: a swap that would hand a module-level binding the reserved letter d (a
   function's local d, refused the module-level letter it would capture) is screened out;
   without the guard the lab's screen_swaps offers it.  And a swaps=True run under the
   guard leaves no module-level d.

Run: env/bin/python -m pytest -p no:xdist bootstrap/r2reader/changeset/rw/test_reader_searcher.py"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ev  # noqa: E402
import names2 as nm  # noqa: E402
import reader_searcher as RSR  # noqa: E402

LAB_TEST = HERE.parents[2] / 'stage3' / 'lab' / 'test_search2_swaps.py'
_spec = importlib.util.spec_from_file_location('lab_test_search2_swaps', LAB_TEST)
OLD = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OLD)          # OLD.orig_run: the searcher before the swaps

MAXB = 20000
WORKERS = 2
ORDERS = (0, 1, 2, 3, 4, 6, 8)   # rw/ev.py's default until 2026-11-08 (card 15), passed explicitly since
PROG = '''def mix(data, seed):
    acc = seed
    for pos in range(len(data)):
        acc = (acc * 31 + data[pos]) % 65521
    return acc


def rows_of(text, width):
    out = []
    start = 0
    while start < len(text):
        out.append(text[start:start + width])
        start += width
    return out


table = rows_of('abcdefghijklmnopqrstuvwxyz' * 3, 7)
total = 0
for row in table:
    total = mix(row.encode(), total)
print(total, len(table))
'''
PRIMER = '''def d(a, b):
    n = a
    for i in range(len(b)):
        n = (n * 7 + b[i]) % 251
    return n
def g(s, w):
    r = []
    k = 0
    while k < len(s):
        r.append(s[k:k + w])
        k += w
    return r
'''
POOL = list('abdijknrsw')
RESERVED = {'d'}


def strip_s(lines: list[str]) -> list[str]:
    return [re.sub(r', \d+ s, tries ', ', _ s, tries ', x) for x in lines]


def cand_fn(b: tuple) -> list[str]:
    return [n for n in POOL if b[0] != 0 or n not in RESERVED]


class Guarded(RSR.Searcher):
    reserved = frozenset(RESERVED)


@pytest.mark.parametrize('window', (None, 120))
@pytest.mark.parametrize('constrained', (False, True))
def test_no_swaps_byte_identical(window: int | None, constrained: bool) -> None:
    la: list[str] = []
    lb: list[str] = []
    kw = dict(cand_fn=cand_fn) if constrained else {}
    a = OLD.orig_run(RSR.S.Searcher(PRIMER, MAXB, workers=WORKERS, window=window, log=la.append, orders=ORDERS),
                     PROG, POOL, sweeps=3, **kw)
    b = Guarded(PRIMER, MAXB, workers=WORKERS, window=window, log=lb.append, orders=ORDERS).run(
        PROG, POOL, sweeps=3, swaps=False, **kw)
    assert a == b
    assert a[0] != PROG and len(la) >= 2
    assert strip_s(la) == strip_s(lb)


GUARD_SRC = '''x = 5
def f(d):
    return d + x
print(f(x))
'''


def _screen(se: RSR.Searcher) -> list:
    tab = nm.table(GUARD_SRC)
    b = next(k for k in tab if k[0] != 0 and k[1] == 'd')          # f's parameter d
    spans = RSR.S.occ_spans(GUARD_SRC)
    # renaming f's d to x is Unsound (it would capture the module-level x f reads): x is refused
    with pytest.raises(nm.Unsound):
        nm.rename(GUARD_SRC, {b: 'x'})
    return se.screen_swaps(GUARD_SRC.encode(), spans, b, ['x'], GUARD_SRC, tab, None, se.full(GUARD_SRC.encode()))


def test_guard_keeps_d_out_of_module_scope() -> None:
    plain = _screen(RSR.Searcher(PRIMER, MAXB, workers=WORKERS, orders=ORDERS))
    assert [(n, c) for _, n, c, _ in plain] == [('x', (0, 'x'))]     # the lab offers {d: x, x: d}
    assert _screen(Guarded(PRIMER, MAXB, workers=WORKERS, orders=ORDERS)) == []


def test_guarded_run_has_no_module_level_d() -> None:
    se = Guarded(PRIMER, MAXB, workers=WORKERS, orders=ORDERS)
    out, _ = se.run(PROG, POOL, sweeps=3, cand_fn=cand_fn, swaps=True)
    assert nm.strip_names(out) == nm.strip_names(PROG)
    assert not [b for b in nm.table(out) if b[0] == 0 and b[1] in RESERVED]


def test_lab_module_binds_rw_modules() -> None:
    assert RSR.S.ev is ev and RSR.S.nm is nm
    assert Path(RSR.S.__file__).resolve() == (HERE.parents[2] / 'stage3' / 'lab' / 'search2.py').resolve()


def test_one_module_set() -> None:
    """card 15 (2026-11-08): rw's ev, names2 and search2 are the lab's modules, one object each;
    ev has no default order tuple."""
    import search2
    lab = HERE.parents[2] / 'stage3' / 'lab'
    for m in (ev, nm, search2):
        assert Path(m.__file__).resolve().parent == lab.resolve(), m.__file__
    assert search2 is RSR.S and not hasattr(ev, 'ORD')
    with pytest.raises(TypeError):
        ev.Handle(MAXB)
    with pytest.raises(TypeError):
        RSR.Searcher(PRIMER, MAXB)
