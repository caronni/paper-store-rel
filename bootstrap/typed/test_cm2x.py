"""test_cm2x.py -- the fast lane of the cm2 order tools (2026-11-03), seconds:
the long-key scorer (cm2x.c / evx.py) against stage3/lab's cm2h.c below order
16 and against the exact encoder above it, its three forms against each
other, the pool reader's table on a known text, and the search's enumeration
and forward pass against direct scoring.  Standalone or under pytest; reads
only committed texts (stage3/c.py and r2reader/reader_lite_v1.py).
  PYTHONPATH=src:. python bootstrap/typed/test_cm2x.py
  env/bin/python -m pytest bootstrap/typed/test_cm2x.py"""
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # bootstrap/
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'stage3', 'lab'))   # ev.py, the old scorer
import cm2_enc        # noqa: E402
import ev             # noqa: E402
import evx            # noqa: E402
import orders_pool    # noqa: E402
import orders_search  # noqa: E402

CPY = open(os.path.join(ROOT, 'stage3', 'c.py'), 'rb').read()
RDR = open(os.path.join(ROOT, 'r2reader', 'reader_lite_v1.py'), 'rb').read()
TEXT, PRIMER = CPY[:4000], CPY[4000:5500]       # a small text with a primer, no zero byte
LOW = (0, 1, 2, 3, 4, 6)
HIGH = (0, 1, 2, 3, 5, 8, 13, 24)


def test_scorer_matches_old_scorer_below_16():
    t = evx.Text(TEXT, PRIMER, 16)
    for orders in (LOW, (0, 1, 2, 3), (0, 1, 2, 3, 5, 8, 13, 16), (0, 2, 4, 6, 8, 10, 12, 14, 16), (0, 1, 2, 3, 4, 5, 6, 7, 8)):
        old = ev.Handle(len(TEXT) + len(PRIMER) + 64, orders).bits(TEXT, PRIMER)
        assert t.bits_exactsum(orders) == old, (orders, t.bits_exactsum(orders), old)
        assert abs(t.bits(orders) - old) <= 1e-9 * old, (orders, t.bits(orders), old)


def test_scorer_matches_exact_encoder_above_16():
    t = evx.Text(TEXT, b'', 32)
    for orders in (HIGH, (0, 1, 2, 3, 4, 6, 20), (0, 1, 2, 3, 5, 8, 12, 16, 30, 32)):
        exact = len(cm2_enc.encode(TEXT, b'', orders))
        ideal = t.bits(orders) / 8
        assert abs(exact - ideal) <= 1.5, (orders, exact, ideal)


def test_three_forms_agree():
    t = evx.Text(RDR, b'', 40)
    for orders in (LOW, HIGH, (0, 1, 2, 3, 7, 15, 21, 23, 38)):
        a, b, c = t.bits(orders), t.bits_direct(orders), t.bits_exactsum(orders)
        assert abs(a - b) <= 1e-9 * b and abs(a - c) <= 1e-9 * c, (orders, a, b, c)


def test_pool_table_on_a_known_text():
    text = b'abcdefg' * 40 + b'XYZ'
    rows = orders_pool.table(text, b'', kmax=10)
    assert [k for k, _, _ in rows] == list(range(1, 11))
    # every position past the first period has a repeated context up to the period length and beyond
    for k, rep, frac in rows:
        assert frac > 0.9, (k, frac)
    assert orders_pool.longest_text(text, b'') >= 7 * 39
    # a primer counts as earlier text: every text position repeats the primer
    # except the first k, whose contexts straddle the boundary and are new
    rows2 = orders_pool.table(b'abcdefg' * 3, b'abcdefg', kmax=3)
    assert [rep for _, rep, _ in rows2] == [21 - k for k in (1, 2, 3)], rows2


def test_search_enumeration_against_direct_scores():
    low = (4, 5, 6)
    with Pool(2, initializer=orders_search._init, initargs=(TEXT, PRIMER, 8, low)) as P:
        scores, top = orders_search.exhaustive(P, low)
        n, runs, seen = orders_search.forward(P, [(0, 1, 2, 3)], [5, 7, 8])
    t = evx.Text(TEXT, PRIMER, 8)
    assert len(scores) == 2 ** len(low)
    for mask in range(2 ** len(low)):
        tup = orders_search.tup(mask, low)
        assert abs(scores[mask] - t.bits(tup)) <= 1e-9 * scores[mask], (tup, scores[mask], t.bits(tup))
    assert [v for _, v in top] == sorted(v for _, v in top)
    assert top[0][1] == min(scores)
    for r in runs:
        path = [r['start_ideal_bytes']] + [p['ideal_bytes'] for p in r['path']]
        assert path == sorted(path, reverse=True) and r['end_ideal_bytes'] == path[-1], r
    assert n == len(seen) >= 3


if __name__ == '__main__':
    for name, fn in sorted(globals().items()):
        if name.startswith('test_'):
            fn()
            print('ok ', name)
    print('OK')
