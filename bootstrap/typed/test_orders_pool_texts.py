"""test_orders_pool_texts.py -- orders_pool.texts() and orders_search's named texts (2026-11-09), fast:
the b text's offset read off a.py's own write (b_slice; the fixed b.py[552:] was a.py's decoder slice of
2026-11-03 and had gone stale), and a missing build named with the tool that makes it (Missing, and
orders_search's SystemExit) instead of a bare FileNotFoundError; texts(names) reads only those named.

Run: PYTHONPATH=src:. env/bin/python -m pytest -n 0 bootstrap/typed/test_orders_pool_texts.py"""
from __future__ import annotations

import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orders_pool  # noqa: E402
import orders_search  # noqa: E402

DEC = b"def d(j,z):\n return z[::-1]\n"
A_PY = DEC + b"z=open('a.py').read().strip().encode()\nopen('b.py','wb').write(z[:%d]+k)\n" % len(DEC)


def test_b_slice_reads_the_offset_off_a_py() -> None:
    b = DEC + b"the decoded reader\n"
    assert orders_pool.b_slice(A_PY + b"\n\n", b) == len(DEC)            # a.py stripped, as a.py strips itself
    with pytest.raises(ValueError, match="does not start with"):
        orders_pool.b_slice(A_PY, b"another b.py")
    with pytest.raises(ValueError, match="0 writes"):
        orders_pool.b_slice(b"print(1)\n", b)


def test_b_slice_on_the_chain_build() -> None:
    up = orders_pool.paths.chain('upper')
    if not os.path.isfile(os.path.join(up, 'b.py')):
        pytest.skip(f'{up} absent: stage1/chain_v2.py build makes it')
    a, b = (open(os.path.join(up, f), 'rb').read() for f in ('a.py', 'b.py'))
    n = orders_pool.b_slice(a, b)
    assert b[:n] == a.strip()[:n] and b[:n].startswith(b'def d(')        # the decoder a.py hands on


def test_missing_builds_are_named(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setattr(orders_pool, 'ROOT', str(tmp_path))                 # no build/stage4/d.py here
    with pytest.raises(orders_pool.Missing, match=r'build/stage4/d\.py is missing.*stage4/make_d\.py'):
        orders_pool.texts(('d',))
    monkeypatch.setattr(orders_pool.paths, 'chain', lambda case: str(tmp_path / 'no-chain' / case))
    with pytest.raises(orders_pool.Missing, match=r'stage1/chain_v2\.py build'):
        orders_pool.texts(('b',))
    with pytest.raises(SystemExit, match=r'orders_search: text d: build/stage4/d\.py is missing'):
        orders_search.named_text('d')
    with pytest.raises(SystemExit, match=r'orders_search: text c: .*chain_v2\.py build'):
        orders_search.named_text('c')
