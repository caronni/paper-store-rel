"""test_rewrites_order.py -- rewrites.py's order families (assoc, sub, minmax, iter) and the
int proofs they stand on (intkinds.py), fast.

1. On an int program with sites of every family: every candidate parses, keeps the text's
   length, and prints what the program prints (run here); each family has candidates.
2. Type safety: a * chain with a bytes operand (bytes * a * h) gets no assoc candidate, an
   all-int one does; a text that makes a float (/, a float literal) gets no candidate at
   all; a list that escapes (passed to a function) is not typed, one that does not is;
   min/max with no provable int argument, and any/all, get none.
3. On the reader of record (reader_lite_v1.py's typed text): every family but assoc has
   candidates, each parses and keeps the length; the impure calls are never moved.

Run: env/bin/python -m pytest -n 0 bootstrap/r2reader/changeset/rw/test_rewrites_order.py"""
from __future__ import annotations

import ast
import collections
import contextlib
import io
import pytest
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import intkinds as IK  # noqa: E402
import rewrites as R  # noqa: E402

PROG = '''xs = [3, 1, 4, 1, 5, 9, 2, 6]
out = []
for i in range(len(xs)):
    for j in range(len(xs)):
        p = xs[i]
        q = xs[j]
        r = i - j
        out.append(p * q * (r + 1))
        out.append(p - q + r - 2 * i + j)
        out.append(min(p, q - r, 3 * i, j))
        out.append(max((p * k - q, k) for k in (-2, 2, -1, 1, 0)))
        out.append(sum(p * k for k in (1, 2, 3)))
        out.append(p ^ q ^ r ^ 7)
        out.append(i & p & q)
print(out)
'''


def run(src: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(src, '<cand>', 'exec'), {})
    return buf.getvalue()


def families(cands: list[tuple[str, str]]) -> collections.Counter:
    return collections.Counter(lab.split('@')[0] for lab, _ in cands)


def test_candidates_run_the_same() -> None:
    want = run(PROG)
    cands = list(R.gen(PROG, R.ORDER_KINDS))
    fam = families(cands)
    assert set(fam) == set(R.ORDER_KINDS), fam
    for lab, txt in cands:
        assert len(txt) == len(PROG), lab
        ast.parse(txt)
        assert run(txt) == want, lab


def test_old_kinds_unchanged() -> None:
    old = ('flip', 'comm', 'tperm', 'merge', 'split', 'shift', 'aug')
    assert not [lab for lab, _ in R.gen(PROG, old) if lab.split('@')[0] in R.ORDER_KINDS]


def test_bytes_chain_gets_no_assoc() -> None:
    src = "z = bytes([1, 2])\na, h = 3, 2\ny = a * z * h\nn = a * h * len(z)\nprint(y, n)\n"
    labs = [lab for lab, _ in R.gen(src, ('assoc',))]
    assert labs and all(lab.startswith('assoc@4:') for lab in labs), labs


def test_float_text_gets_nothing() -> None:
    for extra in ('w = 1.5\n', 'w = len(xs) / 2\n'):
        src = PROG + extra
        assert not IK.Kinds(src).ok
        assert not list(R.gen(src, R.ORDER_KINDS))


def test_escaping_list_is_not_typed() -> None:
    kept = "def g(v):\n    v.append('s')\nz = [1, 2]\ng(z)\nm = min(z[0], z[1])\nprint(m)\n"
    K = IK.Kinds(kept)
    assert K.env[(0, 'z')] is None
    inside = "t = ([1, 2], 3)\na, b = t\na[0] = 's'\nprint(t, b)\n"     # a list reached through a tuple
    K = IK.Kinds(inside)
    assert K.env[(0, 't')] == ('tuple', (None, IK.INT)) and K.env[(0, 'a')] is None
    local = "z = [1, 2]\nm = min(z[0], z[1])\nprint(m)\n"
    assert IK.Kinds(local).env[(0, 'z')] == ('list', IK.INT)
    assert [lab for lab, _ in R.gen(local, ('minmax',))]


def test_untyped_min_and_any_get_nothing() -> None:
    src = "def f(a, b):\n    return min(a, b), any(x > 0 for x in (a, b)), max(x for x in (a, b))\nprint(f(1, 2))\n"
    assert not list(R.gen(src, R.ORDER_KINDS))


# the review probes of 2026-11-07: each text has a candidate that would print something else
PROBES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ('an impure call in the generator element (next)',
     "it = iter('abc')\nprint(sum(ord(next(it)) * k for k in (1, 2, 3)))\n", ()),
    ('an impure user function in the generator element',
     "def f(k):\n    print(k)\n    return abs(k)\nprint(sum(f(k) for k in (1, 2, 3)))\n", ('f',)),
    ('an impure call in an if-clause',
     "it = iter('abcdef')\nprint(max(k for k in (1, 2, 3) if next(it) < 'c'))\n", ()),
    ('float passed as a value to map', "v = sum(map(float, ['0.1']))\nprint(v + 1 - 1)\n", ()),
    ('round bound to a name', "g = round\nv = g(7, -1)\nprint(min(v, 1) + 1 - 1)\n", ()),
    ('pow passed as a value', "p = pow\nprint(p(10, -16) + 1 - 1)\n", ()),
    ('true division', "v = len('abc') / 2\nprint(v + 1 - 1)\n", ()),
    ('a chained assignment of a list', "a = b = [1, 2]\na[0] = 's'\nprint(b[0] + 't')\n", ()),
    ('a chained assignment into unpacking targets',
     "a, b = c, e = [1, 2], 3\nc[0] = 's'\nprint(a[0] + 't')\n", ()),
    ('a min tie between True and 1', "v = 1 < 2\nprint(min(v, 1))\n", ()),
    ('a max tie between True and 1 in a generator', "print(max(x for x in (True, 1)))\n", ()),
    ('an iterator consumed by an inner for-clause',
     "g = iter((5,))\nprint(sum(k for k in (1, 2) for _ in g))\n", ()),
    ('an iterator consumed by an in test', "g = iter((2, 1, 3))\nprint(max(k for k in (1, 2, 3) if k in g))\n", ()),
    ('an iterator consumed by a call in the element',
     "g = iter((4, 5, 6))\nprint(sum(k * sum(g) for k in (1, 2)))\n", ()),
)


@pytest.mark.parametrize('what,src,imp', PROBES, ids=[p[0] for p in PROBES])
def test_review_probes_get_no_candidate(what: str, src: str, imp: tuple[str, ...]) -> None:
    want = run(src)
    bad = [lab for lab, txt in R.gen(src, R.ORDER_KINDS, imp) if run(txt) != want]
    assert not bad, (what, bad)
    assert not list(R.gen(src, R.ORDER_KINDS, imp)), what


def test_bool_ties_kept_where_erased() -> None:
    src = "v = 1 < 2\nprint(min(v, 1) + 0, 96 * max(v, 1))\n"      # True + 0 == 1 + 0: a tie is harmless
    assert {lab.split('@')[0] for lab, _ in R.gen(src, ('minmax',))} == {'minmax'}


def test_reader_of_record() -> None:
    import common as C
    src = C.typed_of()
    imp = set(C.impure_letters())
    cands = list(R.gen(src, R.ORDER_KINDS, imp))
    fam = families(cands)
    assert {'sub', 'minmax', 'iter'} <= set(fam), fam
    calls = lambda t: sorted((x.lineno, x.col_offset, x.func.id) for x in ast.walk(ast.parse(t))
                             if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id in imp)
    want = calls(src)
    for lab, txt in cands:
        assert len(txt) == len(src), lab
        assert calls(txt) == want, lab
