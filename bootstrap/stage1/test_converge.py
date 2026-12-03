"""test_converge.py -- stage1/converge.py (2026-11-09, card 21 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md) on a synthetic bootstrap tree in a
temporary folder, every step's result faked (no search, no build, no lane
runs): the acceptance rule (the owner's key, upper's typed total then a.py's
characters), the stop rules (a lap that moves nothing; a revisited state; a
worse key; a failed step), the copy-back gate (the texts copied only on a
strict gain, the tree's files restored when a step in the tree fails, a
file new in stage1/qr/ removed and the chain build remade after it, since
2026-11-09; refused when the tree moved meanwhile, by its spelling or by
its bytes), the staging tree's shape (stage3/c.py and c_readable.py
copied, since 2026-11-09), the state key (a frozen file by its spelling,
c.py in it, since 2026-11-09), a refused landing that is nothing landed
for its step and not a failure (since 2026-11-09), and the dry run (the
plan and the state key, nothing written).  --help and
--dry-run of the real script run as a child, with --root in the temporary
folder.

Usage: pytest bootstrap/stage1/test_converge.py
"""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import converge as C  # noqa: E402

HEADER = '# the committed copy\'s header, prose by hand\n' + C.READABLE_END


def texts(upper: tuple, lower: tuple = (2693, 743), tag: str = '') -> str:
    """A template.py whose content is the totals the fake chain build reports."""
    return f'upper {upper[0]} {upper[1]}\nlower {lower[0]} {lower[1]}\n{tag}'


def fake_tree(root) -> str:
    t = os.path.join(str(root), 'bootstrap')
    files = {
        'stage1/template.py': texts((2692, 743)),
        'stage1/frozen_lower.json': '{"letters": "lower"}\n',
        'stage1/frozen_upper.json': '{"letters": "upper"}\n',
        'stage1/a_readable_upper.py': HEADER + 'BODY of record\n',
        'stage1/seeds/2026-11-08.json': '{}\n',
        'stage1/qr/qr.json': '{"qr": 1}\n',
        'stage1/chain_v2.py': '# fake\n',
        'r2reader/reader_template.py': 'TEMPLATE\n',
        'r2reader/reader_lite_v1.py': 'LITE\n',
        'r2reader/reader_long_v1.py': 'LONG\n',
        'stage3/c.py': 'C\n',
        'stage3/c_readable.py': 'C READABLE\n',
        'stage3/lab/ev.py': '# linked, not copied\n',
        'cli.py': '# fake top-level module\n',
        'release.json': '{}\n',
        'build/sheets/stage1/upper/readable.py': 'BODY of record\n',
    }
    for r, s in files.items():
        p = os.path.join(t, r)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(s)
    return t


def snapshot(tree: str) -> dict:
    out = {}
    for d, dirs, fs in os.walk(tree):
        dirs[:] = [x for x in dirs if x != 'build']
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, tree)] = open(p, 'rb').read()
    return out


class Fake(C.Driver):
    """moves: {lap n: {step name: {path in the lap: new text}}}; rcs: {(where, step name): exit code};
    hook: {(where, step name): callable()}; outs: {(where, step name): the step's output, its log}."""

    def __init__(self, tree, root, moves=None, rcs=None, hook=None, laps=4, outs=None):
        super().__init__(tree=tree, root=root, laps=laps, workers=1, say=lambda m: None)
        self.moves, self.rcs, self.hook, self.calls = moves or {}, rcs or {}, hook or {}, []
        self.outs = outs or {}

    def run(self, step, log, where):
        self.calls.append((where, step.name))
        open(log, 'w').write(self.outs.get((where, step.name), 'fake\n'))
        if where.startswith('lap '):
            n = int(where.split()[1])
            lap = os.path.join(self.root, f'lap-{n}')
            for r, s in self.moves.get(n, {}).get(step.name, {}).items():
                p = os.path.join(lap, r)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'w').write(s)
            if step.name.startswith('chain-'):
                p = os.path.join(lap, C.CHAIN_REL, 'upper', 'readable.py')
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'w').write(f'BODY {C.state(lap)["key"][:8]}\n')
        if (where, step.name) in self.hook:
            self.hook[(where, step.name)]()
        return self.rcs.get((where, step.name), 0)

    def facts(self, lap, step, rc):
        n = int(os.path.basename(lap).split('-')[1])
        if step.name == 'reader-search':
            return {'reader_moved': 'land-reader' in self.moves.get(n, {})}
        return super().facts(lap, step, rc)

    def totals(self, build):
        tree = build[:-len(C.CHAIN_REL) - 1]
        lines = open(os.path.join(tree, 'stage1', 'template.py')).read().split('\n')
        out = {}
        for ln in lines[:2]:
            c, typed, chars = ln.split()
            out[c] = dict(typed_total=int(typed), apy_chars=int(chars), G=0, C=0, x_bits=0, orders=[0, 1, 2, 3, 4, 6])
        return out


def record(d):
    return json.load(open(os.path.join(d.root, 'converge.json')))


# ---- the rules alone ----

def test_decide_and_best():
    a, b, c = {'key': 'a'}, {'key': 'b'}, {'key': 'c'}
    assert C.decide(a, a, (5, 9), (4, 1), {'a'}) == (False, 'no move: the state after is the state before')
    ok, why = C.decide(a, b, (5, 9), (4, 1), {'a', 'b'})
    assert not ok and why.startswith('revisited')
    ok, why = C.decide(a, c, (5, 9), (5, 10), {'a'})
    assert not ok and why.startswith('worse')
    ok, why = C.decide(a, c, (5, 9), (5, 8), {'a'})            # ties on the typed total go to the smaller a.py
    assert ok and why.startswith('gain')
    ok, why = C.decide(a, c, (5, 9), (6, 1), {'a'})            # the typed total first
    assert not ok and why.startswith('worse')
    ok, why = C.decide(a, c, (5, 9), (5, 9), {'a'})
    assert ok and why.startswith('equal key')
    laps = [dict(n=1, accepted=True, key_after=(5, 9)), dict(n=2, accepted=True, key_after=(4, 9)),
            dict(n=3, accepted=True, key_after=(4, 9)), dict(n=4, accepted=False, key_after=(1, 1))]
    assert C.best((5, 9), laps) == 2                           # the lowest, ties to the earliest; a refused lap never
    assert C.best((5, 9), laps[:1]) == 0                       # an equal key never beats the start
    assert C.print_key({'upper': {'typed_total': 2692, 'apy_chars': 743},
                        'lower': {'typed_total': 1, 'apy_chars': 1}}) == (2692, 743)


def test_state_key_names_the_six_texts(tmp_path):
    t = fake_tree(tmp_path)
    s = C.state(t)
    assert list(s['files']) == list(C.STATE_FILES) == list(C.TEXTS) + ['stage3/c.py']
    open(os.path.join(t, 'stage1', 'a_readable_upper.py'), 'a').write('more\n')   # not a text of the state
    assert C.state(t) == s
    open(os.path.join(t, 'r2reader', 'reader_long_v1.py'), 'a').write('more\n')
    assert C.state(t)['key'] != s['key']


def test_state_key_takes_a_frozen_file_by_its_spelling(tmp_path):
    """Since 2026-11-09: the inputs key of a --freeze, the record, the history[] and the joint record of
    joint.py --land leave the key as it is; the case, the edits, the letters and c.py move it."""
    t = fake_tree(tmp_path)
    p = os.path.join(t, 'stage1', 'frozen_upper.json')
    spelling = dict(case='upper', edits=['e1', 'e2'], letters={'role_a': 'k', 'role_b': 'n'})
    open(p, 'w').write(json.dumps(dict(spelling, record={'final_exact': 2692}), indent=1))
    s = C.state(t)
    for extra in ({'inputs': {'template': {'sha256': '0' * 64}}}, {'record': {'final_exact': 1, 'alone': [3]}},
                  {'history': [{'by': 'stage1/joint.py --land'}], 'joint': {'moves': ['kn']}}):
        open(p, 'w').write(json.dumps(dict(spelling, **extra), indent=4) + '\n')     # other bytes, other layout
        now = C.state(t)
        assert now['key'] == s['key'] and now['files'] == s['files'] and now['bytes'] != s['bytes']
    reordered = {'letters': {'role_b': 'n', 'role_a': 'k'}, 'edits': ['e1', 'e2'], 'case': 'upper'}
    open(p, 'w').write(json.dumps(reordered))                                          # key order is not spelling
    assert C.state(t)['key'] == s['key']
    for moved in (dict(spelling, letters={'role_a': 'n', 'role_b': 'k'}), dict(spelling, edits=['e1']),
                  dict(spelling, case='lower')):
        open(p, 'w').write(json.dumps(moved))
        assert C.state(t)['key'] != s['key']
    open(p, 'w').write(json.dumps(spelling))
    assert C.state(t)['key'] == s['key']
    open(os.path.join(t, 'stage3', 'c.py'), 'a').write('more\n')                      # the bundle is in the state
    assert C.state(t)['key'] != s['key']


def test_a_refreeze_of_the_same_spelling_is_no_move(tmp_path):
    """A lap whose search re-freezes the same spelling with a new record and inputs, and whose joint
    stage appends history: no move (the stop rule fires on lap 1)."""
    t = fake_tree(tmp_path)
    fz = 'stage1/frozen_upper.json'
    moves = {1: {'search-upper': {fz: json.dumps({'letters': 'upper', 'record': {'new': 1}, 'inputs': {'x': 1}})},
                 'joint': {fz: json.dumps({'letters': 'upper', 'history': [{'by': 'joint'}]})}}}
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves)
    assert d.converge() == C.NOTHING
    r = record(d)
    assert len(r['laps']) == 1 and r['laps'][0]['why'].startswith('no move') and 'gate' not in r


def test_marker_is_test_identitys():
    assert repr(C.READABLE_END.rstrip('\n'))[1:-1] in open(os.path.join(HERE, 'test_identity.py')).read()


# ---- the driver on fakes ----

def test_gain_then_no_move_lands_with_the_gate(tmp_path):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    moves = {1: {'search-upper': {'stage1/template.py': texts((2690, 743)),
                                  'stage1/seeds/2026-11-09.json': '{"new": 1}\n'},
                 'land-reader': {'r2reader/reader_template.py': 'TEMPLATE 2\n'}}}
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves)
    assert d.converge() == C.LANDED
    r = record(d)
    assert [lap['n'] for lap in r['laps']] == [1, 2]
    l1, l2 = r['laps']
    assert l1['accepted'] and l1['why'].startswith('gain') and l1['key_before'] == [2692, 743]
    assert l1['key_after'] == [2690, 743]
    assert not l2['accepted'] and l2['why'].startswith('no move')
    assert l2['state_before'] == l1['state_after']             # lap 2 staged from lap 1
    assert r['best'] == 1 and r['landed'] and r['exit'] == 0
    # the copy-back: the lap's texts, the new seed and the long form's body; the header kept
    lap1 = os.path.join(d.root, 'lap-1')
    assert C.state(t) == C.state(lap1)
    assert open(os.path.join(t, 'stage1/template.py')).read() == texts((2690, 743))
    assert open(os.path.join(t, 'stage1/seeds/2026-11-09.json')).read() == '{"new": 1}\n'
    ro = open(os.path.join(t, C.READABLE)).read()
    assert ro.startswith(HEADER) and ro != before[C.READABLE].decode()
    assert r['gate']['created'] == ['stage1/seeds/2026-11-09.json']
    assert any('ROLE_TABLE' in h for h in r['hand_left'])     # the reader moved
    # the steps: the conditions held in lap 1, not in lap 2; the gate's five in order
    lap1_calls = [n for w, n in d.calls if w == 'lap 1']
    assert 'land-reader' in lap1_calls and 'chain-reader' in lap1_calls and 'chain-joint' in lap1_calls
    lap2_calls = [n for w, n in d.calls if w == 'lap 2']
    assert 'land-reader' not in lap2_calls and 'chain-reader' not in lap2_calls
    assert [n for w, n in d.calls if w == 'gate'] == ['chain', 'lanes', 'e2e-lower', 'e2e-upper', 'make_qr',
                                                      'qr-readme']
    assert os.path.isfile(os.path.join(d.root, 'converge.prov.json'))
    assert os.path.isdir(os.path.join(d.root, 'backup', 'stage1'))


def test_a_smaller_apy_on_an_equal_total_is_a_gain(tmp_path):
    t = fake_tree(tmp_path)
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), {1: {'joint': {'stage1/template.py': texts((2692, 741))}}},
             rcs={('lap 1', 'joint'): 3}, laps=1)                  # exit 3, nothing landed by joint: still passes
    assert d.converge() == C.LANDED
    assert record(d)['laps'][0]['why'].startswith('gain')
    assert 'chain-joint' not in [n for w, n in d.calls if w == 'lap 1']


def test_a_revisited_state_stops_and_lands_nothing(tmp_path):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    start = before['stage1/template.py'].decode()
    moves = {1: {'search-upper': {'stage1/template.py': texts((2692, 743), tag='# other\n')}},   # equal key, new
             2: {'search-upper': {'stage1/template.py': start}}}                               # back to the start
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves)
    assert d.converge() == C.NOTHING
    r = record(d)
    assert r['laps'][0]['accepted'] and r['laps'][0]['why'].startswith('equal key')
    assert not r['laps'][1]['accepted'] and r['laps'][1]['why'].startswith('revisited')
    assert len(r['laps']) == 2 and r['best'] == 0 and not r['landed'] and 'gate' not in r
    assert snapshot(t) == before
    assert not os.path.exists(os.path.join(d.root, 'backup'))


def test_a_worse_lap_is_not_landed(tmp_path):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), {1: {'search-lower': {'stage1/template.py': texts((2695, 700))}}})
    assert d.converge() == C.NOTHING
    r = record(d)
    assert len(r['laps']) == 1 and r['laps'][0]['why'].startswith('worse')
    assert snapshot(t) == before


def test_a_failed_step_stops_with_the_tree_untouched(tmp_path):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), {1: {'search-upper': {'stage1/template.py': texts((2600, 1))}}},
             rcs={('lap 1', 'lane-identity'): 1})
    assert d.converge() == C.FAILED
    r = record(d)
    assert r['laps'][0]['failed'] == 'lane-identity' and 'gate' not in r
    assert [n for w, n in d.calls][-1] == 'lane-identity'      # nothing after the failed step
    assert snapshot(t) == before


def test_the_gate_restores_the_tree_when_a_lane_fails(tmp_path):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    moves = {1: {'search-upper': {'stage1/template.py': texts((2690, 743)),
                                  'stage1/seeds/2026-11-09.json': '{"new": 1}\n'}}}

    def make_qr_like():       # the gate's chain step writes into the tree's qr folder, as a landing would
        open(os.path.join(t, 'stage1', 'qr', 'qr.json'), 'w').write('{"qr": 2}\n')
        open(os.path.join(t, 'stage1', 'qr', 'qr-new.pbm'), 'w').write('P1 new\n')   # a file new in qr/
        os.makedirs(os.path.join(t, 'stage1', 'qr', 'sub'))
        open(os.path.join(t, 'stage1', 'qr', 'sub', 'x.txt'), 'w').write('x\n')
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves, rcs={('gate', 'lanes'): 1},
             hook={('gate', 'chain'): make_qr_like})
    assert d.converge() == C.FAILED
    r = record(d)
    assert r['gate']['restored'] and not r['landed']
    assert [n for w, n in d.calls if w == 'gate'] == ['chain', 'lanes']
    assert snapshot(t) == before                                # every file as it was, the new seed gone
    assert sorted(os.listdir(os.path.join(t, 'stage1', 'qr'))) == ['qr.json']     # the new files and folder gone
    assert r['gate']['qr_removed'] == ['qr-new.pbm', 'sub/', 'sub/x.txt']
    # since 2026-11-09 the tree's chain build is remade from the restored texts, after the restore
    assert [n for w, n in d.calls if w == 'gate-restore'] == ['chain'] and d.calls[-1] == ('gate-restore', 'chain')
    assert r['gate']['rebuilt'][0]['argv'][2:4] == ['build', '--out']
    assert 'the chain build remade from the restored texts' in r['gate']['why']


def test_a_failed_rebuild_after_the_restore_is_said(tmp_path):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    moves = {1: {'search-upper': {'stage1/template.py': texts((2690, 743))}}}
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves,
             rcs={('gate', 'e2e-lower'): 1, ('gate-restore', 'chain'): 1})
    assert d.converge() == C.FAILED
    r = record(d)
    assert snapshot(t) == before and 'NOT remade' in r['gate']['why'] and r['gate']['rebuilt'][0]['rc'] == 1


def test_the_gate_is_refused_when_the_tree_moved(tmp_path):
    t = fake_tree(tmp_path)
    p = os.path.join(t, 'stage1', 'frozen_upper.json')

    def someone_edits():
        open(p, 'w').write('{"letters": "by hand"}\n')
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), {1: {'search-upper': {'stage1/template.py': texts((2690, 743))}}},
             hook={('lap 1', 'joint'): someone_edits}, laps=1)
    assert d.converge() == C.FAILED
    r = record(d)
    assert r['gate']['why'].startswith('refused') and not r['gate']['copied']
    assert open(p).read() == '{"letters": "by hand"}\n'
    assert open(os.path.join(t, 'stage1', 'template.py')).read() == texts((2692, 743))


def test_the_gate_is_refused_when_a_frozen_files_bytes_moved(tmp_path):
    """Since 2026-11-09 the key reads a frozen file's spelling only; the gate still refuses a tree
    whose state files changed in their bytes since the start."""
    t = fake_tree(tmp_path)
    p = os.path.join(t, 'stage1', 'frozen_upper.json')

    def someone_edits_the_record():
        open(p, 'w').write('{"letters": "upper", "record": "by hand"}\n')
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), {1: {'search-upper': {'stage1/template.py': texts((2690, 743))}}},
             hook={('lap 1', 'joint'): someone_edits_the_record}, laps=1)
    assert d.converge() == C.FAILED
    r = record(d)
    assert r['gate']['why'].startswith('refused') and 'frozen_upper.json changed' in r['gate']['why']
    assert not r['gate']['copied'] and open(p).read() == '{"letters": "upper", "record": "by hand"}\n'


# ---- a refused landing (since 2026-11-09) ----

def test_refusal_of():
    s = C.lap_steps('/L', 1, py='PY')
    joint = next(x for x in s if x.name == 'joint')
    land = next(x for x in s if x.name == 'land-reader')
    assert land.refusal_of(1, 'x\nREFUSED: the move 3 does not find its token\n') == \
        'REFUSED: the move 3 does not find its token'
    assert joint.refusal_of(1, '00:01:02 NOT LANDED: the build is stale; nothing written to a, b\n') == \
        '00:01:02 NOT LANDED: the build is stale; nothing written to a, b'
    assert joint.refusal_of(1, 'Traceback (most recent call last):\n  ...\nNOT LANDED: KeyError: x\n') is None
    assert joint.refusal_of(2, 'NOT LANDED: usage\n') is None              # not a documented refusal code
    assert joint.refusal_of(3, 'NOT LANDED: moves nothing\n') is None      # exit 3 passes: nothing to land
    assert land.refusal_of(1, 'test_reader_identity failed; ... restored\n') is None   # no refusal line
    assert all(not x.refused for x in s if x.name not in ('joint', 'land-reader'))
    assert "'REFUSED:' in the output" in land.shown()


def test_a_refused_joint_goes_on_and_lands_the_earlier_gain(tmp_path):
    t = fake_tree(tmp_path)
    fz = 'stage1/frozen_upper.json'
    why = '12:00:00 NOT LANDED: the build is stale; nothing written to frozen_upper.json, frozen_lower.json'
    moves = {1: {'search-upper': {'stage1/template.py': texts((2690, 743))}},
             2: {'joint': {fz: '{"letters": "written before the refusal"}\n'}}}     # put back by the driver
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves, rcs={('lap 2', 'joint'): 1},
             outs={('lap 2', 'joint'): 'priced\n' + why + '\n'})
    assert d.converge() == C.LANDED
    r = record(d)
    l1, l2 = r['laps']
    assert l1['accepted'] and l1['refused'] == []
    assert not l2.get('failed') and l2['why'].startswith('no move') and l2['refused'] == [dict(step='joint', why=why)]
    j = next(x for x in l2['steps'] if x['name'] == 'joint')
    assert j['refused'] and j['rc'] == 1 and j['restored'] == [fz]
    lap2 = [n for w, n in d.calls if w == 'lap 2']
    assert 'chain-joint' not in lap2 and lap2[-3:] == ['lane-identity', 'e2e-lower', 'e2e-upper']   # it went on
    assert r['best'] == 1 and r['landed'] and r['exit'] == C.LANDED
    assert open(os.path.join(t, fz)).read() == '{"letters": "upper"}\n'              # lap 1's, the tree's
    assert open(os.path.join(t, 'stage1', 'template.py')).read() == texts((2690, 743))


def test_a_refused_land_reader_skips_its_build_and_goes_on(tmp_path):
    t = fake_tree(tmp_path)
    moves = {1: {'land-reader': {}, 'search-upper': {'stage1/template.py': texts((2691, 743))}}}
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves, rcs={('lap 1', 'land-reader'): 1},
             outs={('lap 1', 'land-reader'): 'REFUSED: the move 4 (rename) does not find its token\n'}, laps=1)
    assert d.converge() == C.LANDED
    r = record(d)
    assert r['laps'][0]['refused'] == [dict(step='land-reader', why='REFUSED: the move 4 (rename) does not find its token')]
    lap1 = [n for w, n in d.calls if w == 'lap 1']
    assert 'land-reader' in lap1 and 'chain-reader' not in lap1 and 'search-upper' in lap1
    assert not any('ROLE_TABLE' in h for h in r['hand_left'])                        # the reader did not move


@pytest.mark.parametrize('rc,out', [(1, 'Traceback (most recent call last):\n  File x\nNOT LANDED: KeyError: 1\n'),
                                    (2, 'NOT LANDED: something\n'), (1, 'no refusal line\n')])
def test_a_failed_landing_still_stops_the_run(tmp_path, rc, out):
    t = fake_tree(tmp_path)
    before = snapshot(t)
    moves = {1: {'search-upper': {'stage1/template.py': texts((2690, 743))}}}
    d = Fake(t, os.path.join(str(tmp_path), 'converge'), moves, rcs={('lap 2', 'joint'): rc},
             outs={('lap 2', 'joint'): out})
    assert d.converge() == C.FAILED
    r = record(d)
    assert r['laps'][1]['failed'] == 'joint' and 'gate' not in r and snapshot(t) == before
    assert [n for w, n in d.calls][-1] == 'joint'


def test_an_earlier_root_is_renamed_not_deleted(tmp_path):
    t = fake_tree(tmp_path)
    root = os.path.join(str(tmp_path), 'converge')
    os.makedirs(root)
    open(os.path.join(root, 'old.txt'), 'w').write('kept\n')
    assert Fake(t, root, laps=1).converge() == C.NOTHING
    assert open(root + '.replaced-1/old.txt').read() == 'kept\n'


def test_the_staging_tree(tmp_path):
    t = fake_tree(tmp_path)
    lap = os.path.join(str(tmp_path), 'lap-1')
    C.stage(t, t, lap)
    for s in C.STAGED:
        assert os.path.isdir(os.path.join(lap, s)) and not os.path.islink(os.path.join(lap, s))
    assert os.path.isfile(os.path.join(lap, 'cli.py')) and not os.path.islink(os.path.join(lap, 'cli.py'))
    assert os.path.isfile(os.path.join(lap, 'release.json')) and not os.path.islink(os.path.join(lap, 'release.json'))
    s3 = os.path.join(lap, 'stage3')                       # since 2026-11-09 its own folder: the bundle copied
    assert os.path.isdir(s3) and not os.path.islink(s3)
    for f in ('c.py', 'c_readable.py'):
        assert os.path.isfile(os.path.join(s3, f)) and not os.path.islink(os.path.join(s3, f))
        assert open(os.path.join(s3, f)).read() == open(os.path.join(t, 'stage3', f)).read()
    assert os.path.islink(os.path.join(s3, 'lab')) and os.path.realpath(os.path.join(s3, 'lab')) == \
        os.path.realpath(os.path.join(t, 'stage3', 'lab'))
    open(os.path.join(t, 'stage3', 'c.py'), 'a').write('the tree moved\n')     # the lap's bundle does not
    assert open(os.path.join(s3, 'c.py')).read() == 'C\n'
    lap2 = os.path.join(str(tmp_path), 'lap-2')
    C.stage(t, lap, lap2)                                  # lap N's bundle is lap N-1's
    assert open(os.path.join(lap2, 'stage3', 'c.py')).read() == 'C\n'
    open(os.path.join(t, 'stage3', 'c.py'), 'w').write('C\n')
    assert not os.path.exists(os.path.join(lap, 'build'))
    assert C.state(lap) == C.state(t)
    steps = C.lap_steps(lap, 3, py='PY')
    assert all(str(a).startswith(lap) for s in steps for a in s.argv[1:2])   # every script run is the lap's copy
    assert all(s.argv[s.argv.index('--bundle') + 1] == os.path.join(lap, 'stage3', 'c.py')
               for s in steps if '--bundle' in s.argv)
    assert [s.name for s in steps if s.when] == ['land-reader', 'chain-reader', 'chain-joint']


def test_dry_run_prints_the_plan_and_writes_nothing(tmp_path):
    t = fake_tree(tmp_path)
    root = os.path.join(str(tmp_path), 'converge')
    d = Fake(t, root)
    text = d.plan()
    assert C.state(t)['key'] in text and 'key (2692, 743)' in text
    for s in C.lap_steps(os.path.join(root, 'lap-1'), 1) + C.gate_steps(t):
        assert s.shown() in text
    assert not os.path.exists(root) and d.calls == []


@pytest.mark.parametrize('flag', ['--help', '--dry-run'])
def test_the_script(tmp_path, flag):
    root = os.path.join(str(tmp_path), 'converge')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'converge.py'), flag, '--root', root],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert ('the stage 1-2 alternation' in r.stdout) if flag == '--help' else ('state key ' in r.stdout)
    assert not os.path.exists(root)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'converge.py'), '--no-such-flag'], capture_output=True)
    assert r.returncode == 2


def test_remove_new_leaves_the_folder_as_it_was(tmp_path):
    top = tmp_path / 'qr'
    assert C.listing(str(top)) is None
    top.mkdir()
    assert C.listing(str(top)) == set()
    before = C.listing(str(top))
    (top / 'a.pbm').write_text('a\n')
    assert C.remove_new(str(top), before) == ['a.pbm'] and top.is_dir()      # an empty folder that was there stays
    (top / 'b.pbm').write_text('b\n')
    assert C.remove_new(str(tmp_path / 'qr'), None) == ['./', 'b.pbm'] and not top.exists()   # it was not there
