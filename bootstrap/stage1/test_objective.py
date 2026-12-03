"""test_objective.py -- stage1/objective.py, the key of the print and its two
rules (2026-11-09; the owner's ruling of 2026-11-08 evening).  RULE
(better), the landing: a lower typed total wins, an equal one goes to the
smaller a.py, equal both the incumbent stays; joint.py --land and
converge.py's best() use it.  SEARCH_RULE (search_better), inside a search:
better, or an equal key with strictly lower exact bits; joint.decide (joint's
moves, rw/run_search.py's phases) uses it.  No tool has a rule of its own.

Run: PYTHONPATH=src:. env/bin/python -m pytest bootstrap/stage1/test_objective.py -q
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import objective as O  # noqa: E402


def test_print_key_reads_every_form() -> None:
    b = dict(typed_total=2692, apy_chars=743, G=1, C=2)
    assert O.print_key(b) == (2692, 743)
    assert O.print_key({'upper': b, 'lower': dict(typed_total=1, apy_chars=1)}) == (2692, 743)
    assert O.print_key((2692, 743)) == O.print_key([2692, 743]) == (2692, 743)


def test_better_is_the_owner_rule() -> None:
    inc = (2692, 743)
    assert O.better((2691, 900), inc)                 # the typed total first
    assert O.better((2692, 742), inc)                 # a tie: the smaller a.py
    assert not O.better((2692, 743), inc)             # equal both: the incumbent stays
    assert not O.better((2692, 744), inc)
    assert not O.better((2693, 1), inc)
    assert not O.better(None, inc)                    # no fixed point never wins
    assert not O.better({'upper': None, 'lower': dict(typed_total=1, apy_chars=1)}, {'upper': dict(
        typed_total=2692, apy_chars=743)})


def test_search_better_takes_an_equal_key_by_lower_exact_bits() -> None:
    inc = dict(typed_total=2692, apy_chars=743, exact_bits=9125)
    one = lambda t, a, b: dict(typed_total=t, apy_chars=a, exact_bits=b)  # noqa: E731
    assert O.search_better(one(2692, 743, 9124), inc)          # equal key, lower exact bits: the proxy
    assert not O.search_better(one(2692, 743, 9125), inc)      # equal key, equal bits: refused
    assert not O.search_better(one(2692, 743, 9200), inc)
    assert O.search_better(one(2691, 800, 99999), inc)         # a better key, whatever the bits
    assert O.search_better(one(2692, 742, 99999), inc)
    assert not O.search_better(one(2693, 743, 1), inc)         # a worse key, whatever the bits
    assert not O.search_better(one(2692, 744, 1), inc)
    assert not O.search_better(None, inc)
    assert O.search_better({'upper': one(2692, 743, 9000)}, {'upper': inc})
    assert O.search_better((2692, 743), (2692, 743), 9000, 9125) and not O.better((2692, 743), (2692, 743))


def test_the_tools_use_the_one_rule() -> None:
    import converge as C
    import joint as J
    assert J.print_key is O.print_key and J.PRINT_CASE == C.PRINT_CASE == O.PRINT_CASE
    assert O.SEARCH_RULE in J.SEARCH_RULE and O.RULE in J.LAND_RULE and O.RULE in C.KEY_RULE
    t = {'upper': dict(typed_total=2692, apy_chars=743, exact_bits=9125)}
    assert not J.decide(t, t) and J.decide({'upper': dict(typed_total=2692, apy_chars=742, exact_bits=9999)}, t)
    assert J.decide({'upper': dict(typed_total=2692, apy_chars=743, exact_bits=9124)}, t)   # the search's proxy
    assert not C.best((2692, 743), [dict(n=1, accepted=True, key_after=(2692, 743))])      # the landing: strict
    jt = open(os.path.join(HERE, 'joint.py')).read()
    assert 'if not O.better(a, b):' in jt and 'return O.search_better(' in jt
    rs = open(os.path.join(os.path.dirname(HERE), 'r2reader', 'changeset', 'rw', 'run_search.py')).read()
    assert 'J.decide(pr, cur_pr)' in rs and 'print_key' not in rs.split('def search', 1)[1]
