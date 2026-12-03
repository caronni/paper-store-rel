"""test_search.py -- search.py's pricing and choice (2026-11-07): the map is
priced as make_typed builds it (S2 and the check code baked per program, the
loop bound at the program's own fixed point), the cm2h.c mirror agrees with
the Python model, the exact choice takes the lowest exact total, the kicks
are deterministic and legal, the seeds give legal starts, and the three
bits-only spellings of template.CANDIDATES (zero-pair, byte-primer,
byte-out) keep the length and compose with key-swap and byte-shift; and
(since 2026-11-09) --freeze keeps the history[] and joint record of the
frozen file it rewrites (write_frozen).
  env/bin/python -m pytest bootstrap/stage1/test_search.py -n 0 -q
"""
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_typed as M  # noqa: E402
import search as S  # noqa: E402
import template as T  # noqa: E402
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08; make_typed put bootstrap/ on sys.path)
import inputs as I  # noqa: E402  (stage1/inputs.py, 2026-11-08: the Inputs, card 16)

BUILD = P.chain('upper')     # the chain build's upper case, build/sheets/stage1/upper/
O = (0, 1, 2, 3, 4, 6)


@pytest.fixture(scope='module')
def upper(tmp_path_factory: pytest.TempPathFactory) -> dict:
    """search.py's process state for the upper case, the reader copy in a
    temporary directory (nothing written under build/)."""
    d = str(tmp_path_factory.mktemp('stage1'))
    inp = I.Inputs.tree(M.ROOT, build=d)       # the tree's inputs, the build in a temporary directory
    tok, _, _ = M.the_reader(inp)
    S._init('upper', 0, True, tok)
    fr = S.frozen_of_record(inp, 'upper')
    assert fr and fr['applies'] and fr['valid'], fr
    ref = S.as_built(fr['edits'], fr['letters'], O)
    S._W['C'] = ref['C']
    return dict(frozen=fr, ref=ref, inp=inp)


def test_priced_as_built(upper: dict) -> None:
    fr, ref = upper['frozen'], upper['ref']
    got = S.exact_of(fr['edits'], fr['letters'], O)
    assert got['exact'] == ref['total'] and got['lines'] == ref['C'] and got['xbits'] == ref['xbits']
    prog, raw = S.program(fr['edits'], fr['letters'], O)
    assert f"'{ref['R']}'" in prog and str(ref['loop_bound']) in prog
    assert f'[:{ref["s2"]}]'.encode() in raw and b'S2' not in raw
    if os.path.isfile(os.path.join(BUILD, 'build.json')):
        b = P.fresh(BUILD)       # its files checked against build.json (2026-11-08)
        if b['edits'] == fr['edits'] and b['letters'] == fr['letters'] and b['orders'] == list(O):
            assert prog.strip() == open(os.path.join(BUILD, 'a.py')).read().strip()
            assert raw == open(os.path.join(BUILD, 'b.py'), 'rb').read()[b['slice'][1]:]
            assert ref['total'] == b['typed_total']


def test_mirror_agrees(upper: dict) -> None:
    fr = upper['frozen']
    prog, raw = S.program(fr['edits'], fr['letters'], O)
    pr = prog.strip().encode()
    assert abs(S.mirror_bits(raw, pr, O) - S.ideal_bits(raw, pr, O)) < 1e-6
    long = T.FRONTIER[-1]
    assert abs(S.mirror_bits(raw, pr, long) - S.ideal_bits(raw, pr, long)) < 1e-6


def test_new_candidates() -> None:
    for cid in ('zero-pair', 'byte-primer', 'byte-out'):
        t = T.CAND[cid][2](T.TEMPLATE)
        assert t is not None and len(t) == len(T.TEMPLATE) and t != T.TEMPLATE, cid
    old = T.TEMPLATE.replace('setdefault((Hist&(1<<8*Order+Bit)-1,Bit),[0,0])',
                             'setdefault((Bit,Hist&(1<<8*Order+Bit)-1),[0,0])')
    assert T.apply_edits(['key-swap']) == old
    assert T.apply_edits(['zero-pair', 'key-swap']) == T.apply_edits(['key-swap', 'zero-pair'])
    both = T.apply_edits(['pos-times', 'byte-primer', 'byte-out'])     # the two left after pos-times
    assert both == T.apply_edits(['pos-times', 'byte-shift'])
    assert T.CAND['byte-primer'][2](T.apply_edits(['byte-shift'])) is None
    mix = T.apply_edits(['pos-times', 'byte-out'])
    assert 'Primer[Pos//8]' in mix and 'to_bytes(Pos>>3)' in mix


class Fake:
    """A Search stand-in: smooth totals from a fixed function of the map,
    exact totals from a table (the rest smooth + 3)."""
    def __init__(self, exact: dict[tuple, int]) -> None:
        self.cache: dict[tuple, dict] = {}
        self.exact = exact
        self.evals = 0

    key = staticmethod(S.Search.key)

    def priced(self, e: list[str], m: dict, o: tuple) -> bool:
        return self.key(e, m, o) in self.cache

    def many(self, jobs: list) -> list[dict]:
        out = []
        for e, m, o, x in jobs:
            k = self.key(e, m, o)
            sm = 700 + sum((i + 1) * (ord(m[r]) - 96) for i, r in enumerate(T.ROLES)) / 1000
            r = dict(chars=700, bits=0.0, smooth=sm)
            if x:
                r.update(exact=self.exact.get(k, int(sm) + 3), xbits=0, glyphs=0, lines=0)
            self.cache.setdefault(k, r).update(r)
            out.append(self.cache[k])
        return out


def test_exact_choice(upper: dict) -> None:
    base = dict(T.BASE_LETTERS)
    text = T.apply_edits([])
    maps = [base]
    for r in ('Hist', 'Weights', 'Check', 'Glyph'):
        for L in 'bkvw':
            m = dict(base)
            m[r] = L
            if T.valid_letters(text, m):
                maps.append(m)
    fs = Fake({})
    fs.many([([], m, O, False) for m in maps])
    order = sorted(maps, key=lambda m: fs.cache[fs.key([], m, O)]['smooth'])
    win = order[2]                                  # not the smooth best: its exact is one lower
    fs.exact = {fs.key([], win, O): int(fs.cache[fs.key([], order[0], O)]['smooth']) + 2}
    e, m, r, rec = S.exact_choice(fs, O)
    assert m == win and r['exact'] == fs.exact[fs.key([], win, O)]
    assert rec['priced_exact'] == len(maps)
    bad = dict(base)
    bad['Hist'] = bad['Table']                      # a clash: priced in a move table, never chosen
    fs.many([([], bad, O, False)])
    fs.cache[fs.key([], bad, O)]['smooth'] = 0.0
    e, m, r, rec = S.exact_choice(fs, O)
    assert m == win and rec['illegal_skipped'] == 1


def test_kicks_deterministic(upper: dict) -> None:
    fr = upper['frozen']
    fs = Fake({})
    cur = fs.many([(fr['edits'], fr['letters'], O, False)])[0]
    pref = S.reader_order()
    text = T.apply_edits(fr['edits'])
    for j in range(6):
        m, moves = S.kick(fs, fr['edits'], fr['letters'], O, cur, j, pref)
        assert (m, moves) == S.kick(fs, fr['edits'], fr['letters'], O, cur, j, pref)
        assert T.valid_letters(text, m) and len(moves) >= 1


def test_seed_starts(upper: dict) -> None:
    fr = upper['frozen']
    starts = S.start_maps(upper['inp'], 'upper', [], fr, O)
    assert starts[0]['name'] == 'frozen' and starts[0]['edits'] == fr['edits']
    assert starts[0]['letters'] == fr['letters']
    names = [s['name'] for s in starts]
    # start_maps drops a start whose program repeats an earlier one's: when the two frozen files carry
    # the same letter map (joint.py's transposition landed in both), the other case's
    # letters on the frozen edits are the frozen program, so 'lower letters' is absent by design
    lower = S.frozen_of_record(upper['inp'], 'lower')
    assert lower is not None, 'no frozen_lower.json'
    if lower['letters'] == fr['letters']:
        assert 'lower letters' not in names, names
    else:
        assert 'lower letters' in names, names
    assert any(n.startswith('seed ') for n in names), names
    progs = set()
    for s in starts:
        assert T.valid_letters(T.apply_edits(s['edits']), s['letters']), s['name']
        progs.add(S.program(s['edits'], s['letters'], O)[0])
    assert len(progs) == len(starts)
    old = [s for s in S.load_seeds(upper['inp']) if 'line-inc-last' in s['edits']]
    assert old and S.applicable(old[0]['edits'])[1] == ['line-inc-last']


def test_exact_floor(upper: dict) -> None:
    fr, ref = upper['frozen'], upper['ref']
    S._W['mirror'] = True
    r = S.evaluate((fr['edits'], fr['letters'], O, True))
    assert S.exact_floor(r) <= r['exact'] == ref['total']
    assert r['xbits'] - r['bits'] >= -S.EXACT_SLACK


class Table:
    """A Search stand-in whose results are given per map (chars, ideal bits,
    smooth, exact, encode_int bits), so the floors differ."""
    def __init__(self, rows: dict[tuple, dict]) -> None:
        self.rows, self.cache, self.evals, self.exact_priced = rows, {}, 0, []

    key = staticmethod(S.Search.key)

    def many(self, jobs: list) -> list[dict]:
        out = []
        for e, m, o, x in jobs:
            k = self.key(e, m, o)
            row = self.rows[k]
            r = dict(chars=row['chars'], bits=row['bits'], smooth=row['smooth'])
            if x:
                r.update(exact=row['exact'], xbits=row['xbits'], glyphs=0, lines=0)
                self.exact_priced.append(k)
            self.cache.setdefault(k, r).update(r)
            out.append(self.cache[k])
        return out


def legal_maps(n: int) -> list[dict]:
    base, text, out = dict(T.BASE_LETTERS), T.apply_edits([]), []
    for r in ('Hist', 'Weights', 'Check', 'Glyph', 'Slot'):
        for L in 'bkvwe':
            m = dict(base)
            m[r] = L
            if T.valid_letters(text, m) and len(out) < n:
                out.append(m)
    assert len(out) == n
    return out


def floor_case(monkeypatch: pytest.MonkeyPatch) -> tuple[Table, dict, dict, list[dict]]:
    """A (bits 1000, exact 917, the lowest smooth), W (bits 999, exact 916,
    the true minimum, smooth above A's) share the floor 916; eight far maps
    (bits 1100, floor 936) are never worth pricing.  With the floor's sign
    flipped (bits + slack) A and W both floor at 917 and the walk stops after
    A: W, the minimum, is lost."""
    monkeypatch.setattr(S, 'EXACT_BATCH', 1)
    maps = legal_maps(10)
    A, W, far = maps[0], maps[1], maps[2:]
    rows = {Table.key([], A, O): dict(chars=700, bits=1000.0, smooth=900.0, exact=917, xbits=999),
            Table.key([], W, O): dict(chars=700, bits=999.0, smooth=905.0, exact=916, xbits=998)}
    for i, m in enumerate(far):
        rows[Table.key([], m, O)] = dict(chars=700, bits=1100.0, smooth=890.0 + i, exact=937, xbits=1100)
    t = Table(rows)
    t.many([([], m, O, False) for m in maps])
    return t, A, W, far


def test_exact_choice_floor_cutoff(monkeypatch: pytest.MonkeyPatch) -> None:
    t, A, W, far = floor_case(monkeypatch)
    assert S.exact_floor(t.cache[t.key([], W, O)]) == 916 and S.exact_floor(t.cache[t.key([], far[0], O)]) == 936
    e, m, r, rec = S.exact_choice(t, O)
    assert m == W and r['exact'] == 916
    assert rec['priced_exact'] == 2 and set(t.exact_priced) == {t.key([], A, O), t.key([], W, O)}


def test_exact_choice_slack_sign(monkeypatch: pytest.MonkeyPatch) -> None:
    """A floor with the slack's sign flipped loses the minimum on floor_case
    (so test_exact_choice_floor_cutoff catches that bug in exact_floor), and
    a flipped EXACT_SLACK is refused by exact_choice's own check."""
    def flipped(r: dict) -> int:
        G = math.ceil((r['bits'] + S.EXACT_SLACK) / 5)
        return r['chars'] + G + M.CHECK * -(-G // M.PAYLOAD)
    t, A, W, far = floor_case(monkeypatch)
    with monkeypatch.context() as mp:
        mp.setattr(S, 'exact_floor', flipped)
        assert S.exact_choice(t, O)[1] == A                         # W, the minimum, never priced
    t, A, W, far = floor_case(monkeypatch)
    monkeypatch.setattr(S, 'EXACT_SLACK', -S.EXACT_SLACK)
    with pytest.raises(AssertionError, match='EXACT_SLACK'):
        S.exact_choice(t, O)


def test_no_fixed_point_never_recorded(tmp_path: str, monkeypatch: pytest.MonkeyPatch) -> None:
    assert S.built_exact(dict(exact=2799, no_fixed_point=True)) is None
    assert S.built_exact(dict(exact=2735)) == 2735
    inp = I.Inputs.tree(M.ROOT, build=str(tmp_path), freeze=str(tmp_path))   # the seed written under tmp_path
    m = dict(T.BASE_LETTERS)
    S.add_seed(inp, 'upper', [], m, dict(final_exact=None))
    S.add_seed(inp, 'upper', ['zero-pair'], m, dict(final_exact=2735))
    lines = open(os.path.join(str(tmp_path), 'seeds', 'README.md')).read().splitlines()
    assert 'no fixed point' in lines[0] and 'None' not in lines[0] and 'exact 2,735' in lines[1]


def test_freeze_keeps_history_and_joint(tmp_path) -> None:
    """search.py --freeze rewrites frozen_<case>.json with the history[] and the joint record of the
    frozen file it read (joint.py --land's; since 2026-11-09, dropped before), the spelling the run's."""
    import json
    src = tmp_path / 'record.json'
    src.write_text(json.dumps(dict(case='upper', edits=['old'], letters={'r': 'k'}, record={'old': 1},
                                   inputs={'old': 1}, history=[{'by': 'stage1/joint.py --land'}],
                                   joint={'moves': ['kn']})))
    spec = dict(case='upper', edits=['new'], letters={'r': 'n'}, record={'new': 1}, inputs={'new': 1})
    out = tmp_path / 'freeze' / 'frozen_upper.json'
    got = S.write_frozen(str(out), spec, str(src))
    assert json.loads(out.read_text()) == got == dict(spec, history=[{'by': 'stage1/joint.py --land'}],
                                                      joint={'moves': ['kn']})
    assert S.write_frozen(str(out), spec, str(tmp_path / 'absent.json')) == spec     # nothing to carry
    assert json.loads(out.read_text()) == spec
