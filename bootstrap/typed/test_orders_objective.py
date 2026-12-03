"""test_orders_objective.py -- the order objective and the R2 blocks report
(2026-11-09, card 22 of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding S9),
in seconds and with fakes: no search runs.

  - the arithmetic: the objective is the coded size plus the cost per order,
    and the cost of 1 B is the payload header's (pack_d.payload spends 3 + n
    bytes on the header of n orders);
  - the rankings by the objective: stage 1's enumeration and the forward
    pass's step and stop, on a fake scorer whose bits are known;
  - the re-ranking of a record (orders_search.rerank) with its .f64;
  - the R2 report: the blocks the pages need (r2/gen.py's count, 208 bits a
    block), the blocks gained and the owner's threshold of two blocks;
  - orders_d: the search's command line carries the cost, the winner is the
    report's optimum, and --dry-run writes nothing; since 2026-11-09 the
    choice (orders_d.choose): a tie keeps the incumbent (orders.json's
    tuple), a strictly smaller objective replaces it, without one the
    fewer orders, then the lower ideal; --dry-run reports the choice.

  PYTHONPATH=src:. env/bin/python -m pytest bootstrap/typed/test_orders_objective.py -q"""
import json
import os
import sys
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # bootstrap/
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'stage4'))
import orders_search as S   # noqa: E402
import orders_d             # noqa: E402
import pack_d               # noqa: E402


class FakeText:
    """bits(t): a base of 8000 bits less a known gain per order."""

    def __init__(self, gain):
        self.gain = gain

    def bits(self, t):
        return 8000.0 - sum(self.gain.get(o, 0.0) for o in t)


class FakePool:
    def imap_unordered(self, f, jobs):
        return map(f, jobs)

    def map(self, f, jobs, chunksize=None):
        return list(map(f, jobs))


def use(gain, low=()):
    S._T, S._LOW = FakeText(gain), tuple(low)


def test_objective_arithmetic_is_the_header_bytes_per_order():
    t = (0, 1, 2, 3, 5, 8, 12, 16)
    assert S.objective(t, 3905, 1) == 3913
    assert S.objective(t + (35,), 3904, 1) == 3913      # the record of 2026-11-08: a tie at 3,913 B
    assert S.objective(t, 3905, 0) == 3905              # cost 0: the size alone, as before
    assert orders_d.objective(t, 3905) == 3913          # orders_d's default cost is the header's
    assert orders_d.HEADER_BYTES_PER_ORDER == 1
    # the header of n orders is 3 + n bytes: one byte per order on top of n's byte and the 2-byte length
    text = b'def f(x):\n    return x + 1\n' * 4
    for orders in ((0, 1, 2, 3), (0, 1, 2, 3, 5, 8, 12, 16, 35)):
        pay, c = pack_d.payload(text, b'DATA', orders)
        assert len(pay) - c - len(b'DATA') == 3 + orders_d.HEADER_BYTES_PER_ORDER * len(orders)


def test_stage1_ranking_counts_the_order_cost():
    # order 4 saves 5 bits (under a byte), order 5 saves 12 bits (1.5 B): at 1 B an order only 5 pays
    use({4: 5.0, 5: 12.0}, (4, 5))
    _, top0 = S.exhaustive(FakePool(), (4, 5))
    _, top1 = S.exhaustive(FakePool(), (4, 5), (), 1)
    assert top0[0][0] == (0, 1, 2, 3, 4, 5)
    assert top1[0][0] == (0, 1, 2, 3, 5)
    assert [t for t, _ in top1] == [(0, 1, 2, 3, 5), (0, 1, 2, 3, 4, 5), (0, 1, 2, 3), (0, 1, 2, 3, 4)]
    assert top1[0][1] == 8000.0 - 12.0                    # the tuples carry their ideal bits, not the objective


def test_forward_pass_stops_when_an_order_does_not_pay_its_byte():
    use({21: 6.0, 22: 10.0})                              # 0.75 B and 1.25 B
    start = (0, 1, 2, 3)
    _, path0, _ = S._forward((start, [21, 22]))
    _, path1, _ = S._forward((start, [21, 22], 1))
    assert [t for t, _ in path0] == [start, (0, 1, 2, 3, 22), (0, 1, 2, 3, 21, 22)]
    assert [t for t, _ in path1] == [start, (0, 1, 2, 3, 22)]
    assert path1[-1][1] == 8000.0 - 10.0


def test_rerank_of_a_record(tmp_path):
    low = [4, 5]
    sc = array('d', [8000.0, 8000.0 - 4.0, 8000.0 - 12.0, 8000.0 - 16.0])   # masks 0..3 over (4, 5)
    f = tmp_path / 's.f64'
    with open(f, 'wb') as fh:
        sc.tofile(fh)
    rep = {'exhaustive_orders': low,
           'repriced': [dict(orders=[0, 1, 2, 3, 4, 5], ideal_bytes=998.0, exact_bytes=998),
                        dict(orders=[0, 1, 2, 3, 5], ideal_bytes=998.5, exact_bytes=999),
                        dict(orders=[0, 1, 2, 3], ideal_bytes=1000.0, exact_bytes=1000)],
           'optimum': dict(orders=[0, 1, 2, 3, 4, 5], exact_bytes=998),
           'stage2': {'runs': [{'start_ideal_bytes': 998.0, 'path': [{'ideal_bytes': 997.4}, {'ideal_bytes': 997.1}]}]}}
    rr = S.rerank(rep, 1, str(f))
    # 998 + 6 = 1004 ties 999 + 5 = 1004; the tie goes to the lower ideal objective: 998.5 + 5 < 998 + 6
    assert rr['repriced_best']['orders'] == [0, 1, 2, 3, 5] and rr['repriced_best']['objective_bytes'] == 1004
    assert rr['recorded_optimum']['objective_bytes'] == 1004
    assert rr['stage1_best']['orders'] == [0, 1, 2, 3, 5]
    assert abs(rr['stage1_best']['ideal_objective_bytes'] - (998.5 + 5)) < 1e-9
    assert abs(rr['forward_largest_step_gain_bytes'] - 0.6) < 1e-9 and rr['forward_steps'] == 2
    assert S.rerank(rep, 0, str(f))['repriced_best']['orders'] == [0, 1, 2, 3, 4, 5]   # cost 0: the old winner


def test_r2_blocks_and_the_owners_threshold():
    gen = S._gen()
    assert gen.MODULUS_BITS == 208 and gen.GUARD_BITS == 128
    # the c.py scan of 2026-11-08: the chain's tuple 43,733 bits (pages.json: 211 blocks), the optimum 43,707
    assert S.r2_blocks(bits=43733) == 211 == S.r2_blocks(bits=43707)
    assert S.r2_blocks(P=(1 << 43732) + 12345) == 211
    g = S.r2_gain(43733, 43707, 211, 211)
    assert g['blocks_gained'] == 0 and not g['ask_owner'] and abs(g['gain_block_fraction'] - 26 / 208) < 1e-12
    assert 'no change' in g['line'] and '211' in g['line']
    # the count rule: ceil((bits + 128) / 208); two blocks gained is not above two, three is
    two = S.r2_gain(43733, 43733 - 2 * 208, S.r2_blocks(bits=43733), S.r2_blocks(bits=43733 - 2 * 208))
    three = S.r2_gain(43733, 43733 - 3 * 208, S.r2_blocks(bits=43733), S.r2_blocks(bits=43733 - 3 * 208))
    assert two['blocks_gained'] == 2 and not two['ask_owner']
    assert three['blocks_gained'] == 3 and three['ask_owner'] and 'a question for the owner' in three['line']


def fake_report(path, out, cost):
    rep = {'text_sha256': S.sha(open(path, 'rb').read()), 'primer_bytes': 0, 'exhaustive_orders': [4],
           'forward_orders': [], 'stage1': {'tuples': 2, 'wall_s': 0.0},
           'repriced': [dict(orders=[0, 1, 2, 3], rank_ideal=1, ideal_bytes=10.0, exact_bytes=10,
                             objective_bytes=14)],
           'top': [dict(orders=[0, 1, 2, 3], ideal_bytes=10.0)], 'baselines': {}, 'drop': [], 'wall_s': {},
           'per_tuple_ms': 0.1, 'optimum': dict(orders=[0, 1, 2, 3], exact_bytes=10, objective_bytes=14)}
    if cost:
        rep['order_cost_bytes'] = cost
    with open(out, 'w') as f:
        json.dump(rep, f)


def test_orders_d_passes_the_cost_and_takes_the_optimum(tmp_path, monkeypatch):
    d = tmp_path / 'd.py'
    d.write_bytes(b'import os\n')
    out = str(tmp_path / 'orders-search.json')
    seen = []

    def main():
        seen.append(list(sys.argv))
        a = S.cli.parse(S.flags(), sys.argv[1:])
        fake_report(a.text, a.out, int(a.order_cost))

    monkeypatch.setattr(orders_d.orders_search, 'main', main)
    win, s, block, rep = orders_d.search(str(d), 2, 1, [0, 1, 2, 3, 4], out)
    assert seen[0][-2:] == ['--order-cost', '1'] and win == (0, 1, 2, 3) and s == 10
    assert block['top'][0]['objective_bytes'] == 14
    orders_d.search(str(d), 2, 1, [0, 1, 2, 3, 4], out, cost=0)
    assert '--order-cost' not in seen[1]                  # cost 0: the command line before 2026-11-09


def test_orders_d_dry_run_writes_nothing(tmp_path):
    d = tmp_path / 'd.py'
    d.write_bytes(b'import os\nimport sys\n')
    before = sorted(os.listdir(tmp_path))
    lines = orders_d.dry_run(str(d), str(tmp_path / 'orders.json'), 8, 17, None, 1, log=lambda m: None)
    assert sorted(os.listdir(tmp_path)) == before
    assert any('--order-cost 1' in x for x in lines) and any('plus 1 B per order' in x for x in lines)


def test_orders_d_choice_keeps_the_incumbent_on_a_tie():
    """orders_d.choose (2026-11-09): a strictly smaller objective replaces the incumbent; a tie keeps it;
    without an incumbent the fewer orders, then the lower ideal (the record's numbers of 2026-11-08)."""
    nine = dict(orders=[0, 1, 2, 3, 5, 8, 12, 16, 35], exact_bytes=3904, ideal_bytes=3903.756)
    nine2 = dict(orders=[0, 1, 2, 3, 5, 8, 12, 16, 36], exact_bytes=3904, ideal_bytes=3903.787)
    eight = dict(orders=[0, 1, 2, 3, 5, 8, 12, 16], exact_bytes=3905, ideal_bytes=3904.329)
    rows = [nine, nine2, eight]
    win, ch = orders_d.choose(rows, 1, tuple(nine['orders']))
    assert win is nine and ch['why'].startswith('kept') and ch['least_objective_bytes'] == 3913
    assert sorted(map(tuple, ch['tied'])) == sorted(tuple(r['orders']) for r in rows)   # all three at 3,913 B
    win, ch = orders_d.choose(rows, 1)                            # no incumbent: the fewer orders
    assert win is eight and ch['incumbent'] is None
    win, ch = orders_d.choose(rows, 1, (0, 1, 2, 3, 4))           # not among the candidates: as without one
    assert win is eight and not ch['incumbent_among_candidates']
    win, ch = orders_d.choose(rows, 0, tuple(nine2['orders']))    # cost 0: the incumbent ties at 3,904 B
    assert win is nine2
    win, ch = orders_d.choose(rows, 0, tuple(eight['orders']))    # strictly smaller: replaced, the lower ideal
    assert win is nine and ch['why'].startswith('replaced')


def test_orders_d_search_passes_the_incumbent(tmp_path, monkeypatch):
    d = tmp_path / 'd.py'
    d.write_bytes(b'import os\n')
    out = str(tmp_path / 'orders-search.json')

    def main():
        a = S.cli.parse(S.flags(), sys.argv[1:])
        fake_report(a.text, a.out, int(a.order_cost))
        rep = json.load(open(a.out))
        rep['repriced'] = [dict(orders=[0, 1, 2, 3, 5], rank_ideal=1, ideal_bytes=9.0, exact_bytes=10),
                           dict(orders=[0, 1, 2, 3, 4, 5], rank_ideal=2, ideal_bytes=9.5, exact_bytes=9)]
        json.dump(rep, open(a.out, 'w'))

    monkeypatch.setattr(orders_d.orders_search, 'main', main)
    win, s, block, _ = orders_d.search(str(d), 2, 1, [0, 1, 2, 3, 4, 5], out, incumbent=(0, 1, 2, 3, 4, 5))
    assert win == (0, 1, 2, 3, 4, 5) and s == 9 and block['choice']['why'].startswith('kept')
    win, s, block, _ = orders_d.search(str(d), 2, 1, [0, 1, 2, 3, 4, 5], out)
    assert win == (0, 1, 2, 3, 5) and s == 10


def test_orders_d_dry_run_reports_the_choice(tmp_path):
    d = tmp_path / 'd.py'
    d.write_bytes(b'import os\n')
    fake_report(str(d), str(tmp_path / 'orders-search.json'), 1)
    (tmp_path / 'orders.json').write_text(json.dumps({'orders': [0, 1, 2, 3], 'cm2_bytes': 10,
                                                      'd_py': {'sha256': S.sha(d.read_bytes())}}))
    before = sorted(os.listdir(tmp_path))
    lines = orders_d.dry_run(str(d), str(tmp_path / 'orders.json'), 8, 17, [0, 1, 2, 3], 1, log=lambda m: None)
    assert sorted(os.listdir(tmp_path)) == before
    assert any('the choice on the record' in x and 'kept' in x for x in lines)
