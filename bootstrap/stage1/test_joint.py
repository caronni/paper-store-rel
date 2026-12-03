"""test_joint.py -- joint.py, the joint letter-transposition stage.

  1. one transposition round-trips: k <-> n on both sides of the upper case
     (the study's first move); the swapped reader is the reader up to its
     names; the swapped letters are valid on the template; the swapped a.py,
     run whole in a scratch directory on its own data lines, writes the
     b.py make_typed would (a.py's slice + the swapped reader), and its d
     decodes the swapped reader;
  2. the stage on the tree's inputs, for both cases: it starts at the
     state the chain build was made of (stage1/frozen_<case>.json and
     build/sheets/stage1/<case>/, bootstrap/paths.CHAIN: its exact bits,
     typed total and a.py characters as that build's build.json records
     them; since 2026-11-09 read from there, pinned as the literals 9,125,
     2,692 and 743 of upper before, which every landing broke) and moves
     nothing, the converged property, as the joint stage of cycles 3 and 4
     recorded (STAGE1-REVAMP-2026-11-06.md, "no move on either case"); the proposals
     written all the same, the letters accepted by make_typed (load_spec,
     stale), the record's history kept, the reader unchanged and
     land_reader.py taking best_typed.py as already landed (--check) and as
     no change (the dry run).  A move here means the inputs moved: the study
     record's six swaps (9,323 -> 9,288 bits, typed 2,736 -> 2,725) are in
     joint.py's docstring.
  3. joint.py --land (since 2026-11-08 night, card 20), on copies of the
     frozen files in a scratch folder, never the tree's: on the converged
     state it lands nothing and says why (exit code NOTHING, both files
     byte for byte as they were, land.json landed false); a proposal made
     from other inputs is refused before any build; a crafted transposition
     with the staging replaced by given as-built totals lands only when the
     print's typed total improves, ties to the smaller a.py, and then
     writes both files with the history carried and one entry appended
     (the staging itself, chain_v2.py build and e2e for both cases, is the
     manual check of card 20: a few minutes).
Tests 2 and 3 read the chain build; without one (a fresh checkout) they
skip with "no chain build: chain_v2.py build makes it"; a stale one fails.
  PYTHONPATH=src:. env/bin/python -m pytest bootstrap/stage1/test_joint.py -n 0
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

import pytest

HERE: str = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import joint as J  # noqa: E402

M, T, C, nm = J.M, J.T, J.C, J.nm
INP = J.I.Inputs.tree(J.ROOT, build=J.P.CHAIN)   # the tree's inputs, the chain build (2026-11-08, card 16)
NO_CHAIN: str = 'no chain build: chain_v2.py build makes it'


def built(case: str) -> dict:
    """build.json of the chain build's case folder (paths.CHAIN), checked
    fresh (a stale build fails); the test skips when there is none.  The
    expected totals of the converged state (since 2026-11-09, the literals
    of 2026-11-08 before)."""
    d = J.P.chain(case, J.P.CHAIN)
    if not os.path.isfile(os.path.join(d, 'build.json')):
        pytest.skip(NO_CHAIN)
    return J.P.fresh(d)


def test_one_transposition_round_trips(tmp_path) -> None:
    ctx, letters0, reader0, _ = J.inputs('upper', INP)
    l2, r2 = J.swap_letters(letters0, 'k', 'n'), J.swap_reader(reader0, 'k', 'n')
    assert r2 != reader0 and l2 != letters0
    assert nm.strip_names(r2) == nm.strip_names(reader0)
    J.check_transposed(reader0, r2, J.compose({c: c for c in J.POOL}, 'k', 'n'))
    assert T.valid_letters(T.apply_edits(list(ctx.edits)), l2)
    h = J.ev.Handle(J.MAX_BYTES, ctx.orders)
    pt = J.exact_point(ctx, l2, r2, h)
    assert J.round_trip(ctx, pt)
    # the whole program: a.py on its own data lines writes the slice + the swapped reader
    build = ctx.builder(l2)
    p = M.pack(pt.reader_baked, build, ctx.alpha, ctx.orders)
    assert p['prog'] == pt.prog
    s0, s1 = p['slice']
    open(tmp_path / 'a.py', 'w').write(pt.prog + '\n')
    proc, bpy = M.run_in(str(tmp_path), 'a.py', p['dl'], timeout=300)
    assert proc.returncode == 0, proc.stderr
    assert bpy == (pt.prog[s0:s1] + pt.reader_baked).encode()
    M.check_slice(bpy, pt.s2)


@pytest.mark.parametrize('case', ['upper', 'lower'])
def test_converged_state_reproduced(tmp_path, case) -> None:
    b = built(case)
    ctx, letters0, reader0, frozen = J.inputs(case, INP)
    out = tmp_path / 'out'
    letters_path = str(tmp_path / f'frozen_{case}.joint.json')
    t0 = time.time()
    rec = J.run(case, str(out), workers=2, letters_path=letters_path, log=lambda m: None, inp=INP)
    wall_s = time.time() - t0
    print(f'joint {case}, 2 workers: {wall_s:.1f} s; moves {[m["pair"] for m in rec["moves"]]}; '
          f'exact {rec["start"]["exact_bits"]} -> {rec["result"]["exact_bits"]}; typed '
          f'{rec["start"]["typed_total"]} -> {rec["result"]["typed_total"]}')
    assert (rec['start']['exact_bits'], rec['start']['typed_total'], rec['start']['apy_chars']) == \
        (b['x_bits'], b['typed_total'], b['apy_chars']), (rec['start'], 'the chain build of', b['letters'])
    assert rec['moves'] == [] and rec['permutation'] == {} and rec['reader_names_moved'] == {}, rec['moves']
    assert rec['result'] == rec['start'] and rec['letters'] == letters0
    assert rec['round_trip'] and not rec['audit']
    # the a.py proposal: make_typed takes it, the search's numbers kept under before_joint
    spec = M.load_spec(case, letters_path)
    prop = json.load(open(letters_path))
    assert spec['letters'] == rec['letters'] and M.stale(prop) is None
    assert prop['record']['final_exact'] == rec['result']['typed_total'] == frozen['record']['final_exact']
    assert prop['record']['exact_bits'] == rec['result']['exact_bits']
    assert prop['record']['joint']['moves'] == []
    assert prop['joint']['reader_candidate'] == 'reader unchanged'
    old_record = frozen['record']
    if 'joint' in old_record:
        original_numbers = old_record['before_joint']
        prior_rounds = old_record.get('joint_rounds', [old_record['joint']])
    else:
        original_numbers = {k: old_record.get(k) for k in ('final_exact', 'frozen_of_record_exact')}
        prior_rounds = []
    assert prop['record']['before_joint'] == original_numbers
    assert prop['record']['joint'] == prop['joint']
    assert prop['record']['joint_rounds'] == prior_rounds + [prop['joint']]
    assert prop.get('history', []) == frozen.get('history', [])
    # a landed proposal run again keeps the search's numbers and appends the round
    again = dict(prop, record=dict(prop['record']))
    (tmp_path / 'again').mkdir()
    start = J.exact_point(ctx, letters0, reader0, J.ev.Handle(J.MAX_BYTES, ctx.orders))
    J.write(case, str(tmp_path / 'again'), reader0, reader0, rec['letters'], again, start, start,
            dict(rec, moves=[], permutation={}), {}, str(tmp_path / 'again.json'), inp=INP)
    p2 = json.load(open(tmp_path / 'again.json'))['record']
    assert p2['before_joint'] == original_numbers
    assert p2['joint_rounds'] == prop['record']['joint_rounds'] + [p2['joint']]
    # the reader proposal: the reader of record, already landed
    assert open(out / 'best_typed.py').read() == reader0
    assert not (out / 'candidate_reader.py').exists()
    land = os.path.join(J.ROOT, 'r2reader', 'changeset', 'land_reader.py')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    base = [sys.executable, land, '--winner', str(out / 'best_typed.py'), '--search', str(out / 'search.json')]
    proc = subprocess.run(base + ['--check'], capture_output=True, text=True, timeout=300, env=env)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    proc = subprocess.run(base, capture_output=True, text=True, timeout=300, env=env)
    assert proc.returncode == 0 and 'no change' in proc.stdout, proc.stdout + proc.stderr


# ---- joint.py --land (card 20, 2026-11-08 night) ---------------------------------
def scratch_inputs(tmp_path) -> J.I.Inputs:
    """The tree's inputs with both frozen files copied into tmp_path/stage1 (the landing's folder)."""
    fd = tmp_path / 'stage1'
    fd.mkdir()
    for c in J.LAND_CASES:
        shutil.copy(os.path.join(HERE, f'frozen_{c}.json'), fd / f'frozen_{c}.json')
    return J.I.Inputs.tree(J.ROOT, build=J.P.CHAIN, frozen={c: str(fd / f'frozen_{c}.json') for c in J.LAND_CASES},
                           freeze=str(fd))


def frozen_bytes(inp) -> dict:
    return {c: open(inp.frozen_of(c), 'rb').read() for c in J.LAND_CASES}


def test_print_key_rule() -> None:
    b = dict(typed_total=2692, apy_chars=743)
    assert J.print_key(dict(typed_total=2691, apy_chars=760)) < J.print_key(b)       # the total first
    assert J.print_key(dict(typed_total=2692, apy_chars=742)) < J.print_key(b)       # a tie: the smaller a.py
    assert not J.print_key(dict(typed_total=2692, apy_chars=743)) < J.print_key(b)   # equal: no gain
    assert not J.print_key(dict(typed_total=2693, apy_chars=700)) < J.print_key(b)


def test_land_converged_lands_nothing(tmp_path) -> None:
    typed = built('upper')['typed_total']
    built('lower')
    inp = scratch_inputs(tmp_path)
    was = frozen_bytes(inp)
    tree = {c: open(os.path.join(HERE, f'frozen_{c}.json'), 'rb').read() for c in J.LAND_CASES}
    out = tmp_path / 'out'
    code = J.land(None, 'upper', str(out), 2, inp, os.path.join(J.ROOT, 'r2reader'))
    assert code == J.NOTHING
    assert frozen_bytes(inp) == was
    assert {c: open(os.path.join(HERE, f'frozen_{c}.json'), 'rb').read() for c in J.LAND_CASES} == tree
    rec = json.load(open(out / 'land.json'))
    assert rec['landed'] is False and 'moves nothing' in rec['why'], rec.get('why')
    assert rec['before']['upper']['typed_total'] == typed
    assert os.path.isfile(out / 'frozen_upper.joint.json')          # the search's proposal, in --out
    assert not os.path.exists(tmp_path / 'stage1' / 'frozen_upper.joint.json')


def crafted(tmp_path, inp) -> str:
    """The converged proposal with a.py's letters k and n exchanged (the reader unchanged)."""
    ctx, letters0, reader0, frozen = J.inputs('upper', inp)
    start = J.exact_point(ctx, letters0, reader0, J.ev.Handle(J.MAX_BYTES, ctx.orders))
    tau = {'k': 'n', 'n': 'k'}
    prop = dict(frozen, letters=J.permuted(letters0, tau), inputs=M.spelling_inputs(inp),
                joint=dict(moves=['kn'], permutation=tau, reader_candidate='reader unchanged',
                           start=start.summary(), result=start.summary()))
    path = str(tmp_path / 'frozen_upper.joint.json')
    open(path, 'w').write(json.dumps(prop, indent=1) + '\n')
    return path


def test_land_refuses_other_inputs(tmp_path, monkeypatch) -> None:
    inp = scratch_inputs(tmp_path)
    path = crafted(tmp_path, inp)
    prop = json.load(open(path))
    prop['inputs']['reader']['sha256'] = '0' * 64
    open(path, 'w').write(json.dumps(prop))
    monkeypatch.setattr(J, 'stage', lambda *a: (_ for _ in ()).throw(AssertionError('staged')))
    was = frozen_bytes(inp)
    assert J.land(path, 'upper', str(tmp_path / 'out'), 2, inp, os.path.join(J.ROOT, 'r2reader')) == J.REFUSED
    assert frozen_bytes(inp) == was
    assert 'other inputs' in json.load(open(tmp_path / 'out' / 'land.json'))['why']


@pytest.mark.parametrize('proposal_case', ['upper', 'lower'])
def test_reader_landing_uses_staged_proposal_case(tmp_path, monkeypatch, proposal_case) -> None:
    """Identity lanes need CASE/build.json, not the staging parent directory."""
    inp = scratch_inputs(tmp_path)
    was = frozen_bytes(inp)
    out = tmp_path / 'out'
    before = {c: dict(typed_total=100, apy_chars=20) for c in J.LAND_CASES}
    facts = dict(case=proposal_case, sha256='0' * 64, perm={'f': 'n', 'n': 'f'},
                 prop=dict(joint=dict(moves=['fn'])), before=before, reader_moved=True,
                 candidate=str(tmp_path / 'candidate_reader.py'))
    monkeypatch.setattr(J, 'land_check', lambda *args: facts)

    def stage(*args):
        for c in J.LAND_CASES:
            folder = out / 'land' / 'build' / c
            folder.mkdir(parents=True)
            (folder / 'build.json').write_text(json.dumps({'case': c}))
        return dict(before, upper=dict(typed_total=99, apy_chars=20))

    seen = []

    def check_command(cmd, logf, what):
        chain = cmd[cmd.index('--chain') + 1]
        assert chain == str(out / 'land' / 'build' / proposal_case)
        assert json.load(open(os.path.join(chain, 'build.json')))['case'] == proposal_case
        assert '--write' in cmd and '--search' in cmd and '--winner' in cmd
        seen.append(chain)
        raise J.Refused('identity-check failure must still stop the landing')

    monkeypatch.setattr(J, 'stage', stage)
    monkeypatch.setattr(J, 'run_logged', check_command)
    # An explicit proposal determines the case, not the separate CLI default.
    cli_case = 'lower' if proposal_case == 'upper' else 'upper'
    assert J.land(str(tmp_path / 'proposal.json'), cli_case, str(out), 2, inp,
                  os.path.join(J.ROOT, 'r2reader')) == J.REFUSED
    assert len(seen) == 1
    assert frozen_bytes(inp) == was
    assert 'identity-check failure' in json.load(open(out / 'land.json'))['why']


def test_land_decides_and_writes_history(tmp_path, monkeypatch) -> None:
    now = {c: built(c) for c in J.LAND_CASES}
    typed, chars = now['upper']['typed_total'], now['upper']['apy_chars']
    inp = scratch_inputs(tmp_path)
    path = crafted(tmp_path, inp)
    # an earlier landing's history in the upper file, which the landing carries
    up = json.load(open(inp.frozen_of('upper')))
    up['history'] = list(up.get('history', [])) + [dict(date='2026-11-01', by='earlier')]
    open(inp.frozen_of('upper'), 'w').write(json.dumps(up, indent=1) + '\n')
    was = frozen_bytes(inp)
    base = {c: J.totals(now[c]) for c in J.LAND_CASES}             # the as-built totals of now
    r2 = os.path.join(J.ROOT, 'r2reader')
    for upper_after, code in ((dict(typed_total=typed + 1, apy_chars=chars - 3), J.NOTHING),
                              (dict(typed_total=typed, apy_chars=chars), J.NOTHING),
                              (dict(typed_total=typed, apy_chars=chars - 1), J.LANDED)):
        after = dict(base, upper=dict(base['upper'], **upper_after))
        monkeypatch.setattr(J, 'stage', lambda *a, after=after: after)
        got = J.land(path, 'upper', str(tmp_path / 'out'), 2, inp, r2)
        assert got == code, (upper_after, got, json.load(open(tmp_path / 'out' / 'land.json')).get('why'))
        if code == J.NOTHING:
            assert frozen_bytes(inp) == was
    prop = json.load(open(path))
    sha = J.sha256_of(path)
    landed = {c: json.load(open(inp.frozen_of(c))) for c in J.LAND_CASES}
    assert landed['upper']['letters'] == prop['letters'] and M.stale(landed['upper']) is None
    assert landed['lower']['letters'] == json.loads(was['lower'])['letters']      # the reader did not move
    e = landed['upper']['history'][-1]
    assert e['by'] == 'stage1/joint.py --land'
    for c in J.LAND_CASES:
        assert landed[c]['history'] == json.loads(was[c]).get('history', []) + [e]
    assert e['proposal_sha256'] == sha and e['moves'] == ['kn'] and e['reader'] == 'unchanged'
    assert e['before']['upper']['typed_total'] == typed and e['after']['upper']['apy_chars'] == chars - 1
    assert e['inputs'] == M.spelling_inputs(inp) == landed['upper']['inputs'] == landed['lower']['inputs']
    assert e == landed['lower']['history'][-1]
    assert json.load(open(tmp_path / 'out' / 'land.json'))['landed'] is True
