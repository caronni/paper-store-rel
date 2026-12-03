"""test_status.py -- bootstrap/status.py (2026-11-08 evening, card 23 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md): --help writes nothing and exits 0;
a prov record's Dec input (kind 'cut', pack_d.dec_text) is fresh until the
template's Dec changes, and an edit elsewhere in the template leaves it
fresh; the upstream edges make a line stale and say which; and, when the
stage-4 build is on disk, a scratch tree whose template's Dec is edited
flags stage 4's payload, its pages and stage 5; since 2026-11-09 an
orders.json made under another order cost than orders_d.py's default is a
note on the stage4-payload line; since 2026-11-10 make_c's primer build
after a landing (c.py moved from make_c.json's tree sha256 to its output
sha256, nothing else) is a note on the make_c-chain line.  The build-reading tests read
gitignored build outputs (build/stage4/ and the volume it names): on a
fresh checkout each skips with the missing folder named (since 2026-11-08
evening); the others read only tracked files and a tmp folder.

  PYTHONPATH=src:. env/bin/python -m pytest bootstrap/test_status.py -q
"""
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths  # noqa: E402
import prov  # noqa: E402
import status  # noqa: E402

TEMPLATE = os.path.join(HERE, 'stage1', 'template.py')
DEC_LINE = 'PairU[Y-1]//9+7'          # a line of the template's Dec (//4+2 until the rule 2497 of 2026-12-01)


def run_status(argv):
    return status.Status(status.cli.parse(status.flags(), argv))


def test_help_writes_nothing(tmp_path):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'status.py'), '--help'], cwd=tmp_path,
                       capture_output=True, text=True)
    assert r.returncode == 0 and 'THE INVALIDATION MAP' in r.stdout
    assert os.listdir(tmp_path) == []
    r = subprocess.run([sys.executable, os.path.join(HERE, 'status.py'), '--no-such-flag'], capture_output=True)
    assert r.returncode == 2


def test_dec_cut_in_a_prov_record(tmp_path):
    tpl = tmp_path / 'template.py'
    shutil.copyfile(TEMPLATE, tpl)
    rec = tmp_path / 'pack.json'
    rec.write_text('{}\n')
    dec = status.sha_bytes(status.pack_d.dec_text(str(tpl)).encode())
    prov.write(str(rec), os.path.abspath(__file__), [prov.entry(str(tpl), dec, kind='cut', cut='Dec')])
    s = run_status(['--tree', str(tmp_path)])

    def line():
        status._SHA.clear()
        x = status.Line('stage4-payload', str(rec))
        s.prov_check(x, str(rec))
        return x
    x = line()
    assert x.state == 'fresh' and any("the template's Dec" in c for c in x.checked)
    text = tpl.read_text()
    tpl.write_text(text.replace("FIXED = {'Dec': 'd'}", "FIXED = {'Dec': 'd'}  "))   # outside Dec
    assert line().state == 'fresh'
    tpl.write_text(text.replace(DEC_LINE, 'PairU[Y-1]//4+3'))                         # inside Dec
    x = line()
    assert x.state == 'stale' and "the template's Dec changed" in x.stale[0]


def test_upstream_edges():
    s = run_status([])
    for name in ('c.py', 'chain-lower', 'chain-upper', 'qr', 'print-job-x', 'print'):
        s.add(status.Line(name, HERE))
    s.lines['c.py'].bad('edited')
    s.lines['print-job-x'].absent = 'gone'
    s.propagate()
    assert [n for n, x in s.lines.items() if x.state == 'stale'] == ['c.py', 'chain-lower', 'chain-upper', 'qr', 'print']
    assert 'made from chain-upper (stale)' in s.lines['qr'].stale[0]
    assert 'print-job-x (absent)' in s.lines['print'].stale[0]


def stage4_build() -> str:
    """'' when the stage-4 build this test reads is on disk (stage4.json, pack.json, payload.bin and the volume
    stage4.json names, with its sheets.json), else what is missing, its folder named (a gitignored build output:
    a fresh checkout has none; since 2026-11-08 evening)."""
    if not os.path.isdir(paths.STAGE4):
        return f'no {prov.shown(paths.STAGE4)}/ (stage4/e2e_d.py all makes it)'
    for f in ('stage4.json', 'pack.json', 'payload.bin'):
        if not os.path.isfile(os.path.join(paths.STAGE4, f)):
            return f'{prov.shown(paths.STAGE4)}/ has no {f} (stage4/e2e_d.py all makes it)'
    vol = (((status.load(paths.STAGE4_JSON) or {}).get('sheets') or {}).get('sheets') or {}).get('vol')
    vol = prov.resolve(vol) if vol else paths.STAGE4_VOL
    if not os.path.isfile(os.path.join(os.path.dirname(vol), 'sheets.json')):
        return f'{prov.shown(os.path.dirname(vol))}/ has no sheets.json (the stage-4 volume, stage4/sheets_d.py)'
    return ''


@pytest.mark.skipif(bool(stage4_build()), reason=stage4_build() or 'the stage-4 build is on disk')
def test_dec_edit_flags_stages_4_and_5(tmp_path, capsys):
    tree = tmp_path / 'bootstrap'
    shutil.copytree(HERE, tree, ignore=shutil.ignore_patterns('build', '__pycache__'))
    t = tree / 'stage1' / 'template.py'
    t.write_text(t.read_text().replace(DEC_LINE, 'PairU[Y-1]//4+3'))
    s = run_status(['--tree', str(tree), '--print', str(tmp_path / 'no-print')])
    s.run()
    capsys.readouterr()
    pay = s.lines['stage4-payload']
    if pay.state != 'stale':
        assert any("the template's Dec" in u for u in pay.unchecked)      # a dirty stage-4 run: Dec not recorded
        pytest.skip("stage4.json's run records no Dec (a dirty HEAD and no pack.prov.json)")
    assert any("the template's Dec changed" in r for r in pay.stale)
    assert s.lines['stage4-pages'].state == 'stale'
    for name in ('stage5-pack', 'stage5-finish', 'stage5-roundtrip'):
        assert s.lines[name].state in ('stale', 'absent'), name


def test_order_objective_note(tmp_path, capsys):
    """Since 2026-11-09: orders.json made under another order cost than orders_d.py's default is a note on
    the stage4-payload line, never a stale verdict; the default read by the ast, orders_d not imported."""
    f = tmp_path / 'orders_d.py'
    f.write_text('import nothing_here\nHEADER_BYTES_PER_ORDER = 3   # a comment\n')
    assert status.order_cost_default(str(f)) == 3
    assert status.order_cost_default(str(tmp_path / 'absent.py')) is None
    assert status.order_cost_default() == 1
    oj = os.path.join(paths.STAGE4, 'orders.json')
    if not os.path.isfile(oj) or not os.path.isfile(os.path.join(paths.STAGE4, 'payload.bin')):
        pytest.skip(f'{oj} or payload.bin absent (stage4/e2e_d.py all makes them)')
    s = run_status(['--print', str(tmp_path / 'no-print')])
    s.run()
    capsys.readouterr()
    pay = s.lines['stage4-payload']
    cost = status.load(oj).get('order_cost_bytes', 0)
    notes = [n for n in pay.notes if 'made under another objective' in n]
    assert bool(notes) == (cost != 1) and not any('objective' in x for x in pay.stale)
    if notes:
        assert notes[0] == f'orders.json made under another objective (order cost {cost}; the default is 1 since 2026-11-09)'


def test_make_c_landing_note(tmp_path, monkeypatch):
    """Since 2026-11-10: after a make_c landing its primer build bundles the c.py the run started from;
    when c.py is the only moved input, from make_c.json's tree sha256 to its output sha256, the make_c-chain
    line notes it and is not stale. Any other change of c.py, or another moved input, stays stale."""
    start, out = tmp_path / 'start.py', tmp_path / 'out.py'
    start.write_text('x = 1\n')
    out.write_text('x=1\n')
    t, o = status.sha(str(start)), status.sha(str(out))
    rec = {'tree': {'sha256': t}, 'output': {'sha256': o}}
    s = run_status(['--print', str(tmp_path / 'no-print')])
    monkeypatch.setattr(s, 'text', lambda rel: str(out))
    moved = f'inputs changed since build.prov.json: bootstrap/stage3/c.py (sha256 {t[:16]}, now {o[:16]})'

    line = status.Line('make_c-chain', str(tmp_path))
    line.bad(moved)
    s.landing_note(line, rec, t)
    assert line.state == 'fresh' and len(line.notes) == 1
    assert line.notes[0].startswith(f'bundles the c.py make_c started from ({t[:16]}); the run wrote {o[:16]}')

    line = status.Line('make_c-chain', str(tmp_path))       # another input moved too: stale, no note
    line.bad(moved + ', bootstrap/typed/cm2_dec.py (sha256 aa, now bb)')
    s.landing_note(line, rec, t)
    assert line.state == 'stale' and not line.notes

    line = status.Line('make_c-chain', str(tmp_path))       # c.py is not the run's output: stale
    line.bad(moved)
    monkeypatch.setattr(s, 'text', lambda rel: str(start))
    s.landing_note(line, rec, t)
    assert line.state == 'stale' and not line.notes
