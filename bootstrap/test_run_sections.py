"""test_run_sections.py -- bootstrap/run_sections.py (2026-11-08 evening, card
24 of bootstrap/PIPELINE-REVIEW-2026-11-08.md): --help writes nothing and
exits 0, an unknown flag exits 2; the marker blocks are found and replaced
without touching the text around them; and, when the print set the READMEs
name is on disk (a gitignored build), every section is current against it,
and --write on a copy of the READMEs with one block emptied gives the
READMEs back byte for byte.  On a fresh checkout, where build/ holds none
of those records, the last two skip with the missing folder named (since
2026-11-08 evening); after a producer run they are the docs gate, and the
READMEs are regenerated with run_sections.py --write.  The qr section
(since 2026-11-09, stage1/qr/README.md's table of the codes) is made from
the tracked stage1/qr/qr.json alone, so its two tests run on every
checkout: the block is current, and --write --section qr on a copy with
the block emptied gives the README back without reading any build record.

  PYTHONPATH=src:. env/bin/python -m pytest bootstrap/test_run_sections.py -q
"""
import os
import re
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_sections as RS  # noqa: E402


def test_help_writes_nothing(tmp_path):
    exe = [sys.executable, os.path.join(HERE, 'run_sections.py')]
    r = subprocess.run(exe + ['--help'], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0 and 'run-section: NAME' in r.stdout
    assert os.listdir(tmp_path) == []
    assert subprocess.run(exe + ['--no-such-flag'], capture_output=True).returncode == 2


def test_blocks_and_replace():
    text = ('# t\n\nbefore\n' + RS.OPEN.format('one') + '\nold\nlines\n' + RS.CLOSE + '\nafter\n'
            + RS.OPEN.format('two') + '\n' + RS.CLOSE + '\n')
    b = RS.blocks(text)
    assert sorted(b) == ['one', 'two']
    s, e = b['one']
    assert text[s:e] == 'old\nlines\n'
    new = RS.replace(text, 'one', 'new\n')
    assert new == text.replace('old\nlines\n', 'new\n')
    assert RS.replace(new, 'two', 'x\n').endswith(RS.OPEN.format('two') + '\nx\n' + RS.CLOSE + '\n')
    with pytest.raises(AssertionError):
        RS.blocks(RS.OPEN.format('three') + '\nno close\n')


def test_values_spellings():
    V = RS.Values()
    assert V.n(3512) == '3,512' and V.f(30705.8) == '30,705.8' and V.tup((0, 1, 2)) == '(0,1,2)'
    assert V.sha('721b184e2a8ec223eef8') == '`721b184e2a8ec223…`'
    alts = dict(V.seen)
    assert '3512' in alts['3,512'] and '(0, 1, 2)' in alts['(0,1,2)'] and '721b184e' in alts['`721b184e2a8ec223…`']


# the build records run_sections.Records reads besides the print set (bootstrap/build/, gitignored)
RECORDS = ('stage3/make_c.json', 'stage4/stage4.json', 'stage5/tag.json', 'stage5/cm2/pack.json',
           'stage5/cm2-final/payload.bin', 'stage5/rt-cm2-final/rt.json')


def missing_skip(rel: str, what: str) -> None:
    """Skip, naming the folder (relative to bootstrap/) that does not hold rel (a fresh checkout has no build/)."""
    d = os.path.dirname(rel)
    while d and not os.path.isdir(os.path.join(HERE, d)):
        rel, d = d, os.path.dirname(d)
    where = f'bootstrap/{d}/ has no {os.path.relpath(rel, d) if d else rel}' if d else f'no bootstrap/{rel}'
    pytest.skip(f'{where} ({what}, a gitignored build output; a fresh checkout has none: this test is the docs gate '
                'once the producers have run)')


def named_print():
    """The print set the stage-1 block was generated from, when it and the
    build records the sections read are on disk; else the test is skipped
    with the missing folder named (since 2026-11-08 evening: every record
    run_sections.Records reads)."""
    text = open(os.path.join(HERE, 'stage1', 'README.md')).read()
    s, e = RS.blocks(text)['stage1']
    m = re.search(r'from the records of (\S+)/ and build/', text[s:e])
    assert m, 'the stage-1 block names no print set'
    d = os.path.join(HERE, m.group(1))
    if not os.path.isfile(os.path.join(d, 'MANIFEST.txt')):
        missing_skip(os.path.join(m.group(1), 'MANIFEST.txt'), 'the print set the READMEs name')
    for rec in RECORDS:
        if not os.path.isfile(os.path.join(HERE, 'build', rec)):
            missing_skip(os.path.join('build', rec), 'a record the run sections are made from')
    return d


def test_sections_current():
    assert RS.main(['--print', named_print()]) == 0


def test_write_restores(tmp_path):
    d = named_print()
    files = sorted({f for f, _ in RS.SECTIONS.values()})
    for f in files:
        os.makedirs(os.path.dirname(os.path.join(tmp_path, f)) or tmp_path, exist_ok=True)
        shutil.copy(os.path.join(HERE, f), os.path.join(tmp_path, f))
    p = os.path.join(tmp_path, 'stage4', 'README.md')
    emptied = RS.replace(open(p).read(), 'stage4', '')
    with open(p, 'w') as f:
        f.write(emptied)
    assert RS.main(['--print', d, '--root', str(tmp_path)]) == 1
    assert RS.main(['--print', d, '--root', str(tmp_path), '--write']) == 0
    for f in files:
        assert open(os.path.join(tmp_path, f)).read() == open(os.path.join(HERE, f)).read(), f


def test_qr_section_current():
    """stage1/qr/README.md's table is qr.json's (no print set, no build record read)."""
    assert RS.main(['--section', 'qr']) == 0


def test_qr_section_written_without_records(tmp_path, monkeypatch):
    f = RS.SECTIONS['qr'][0]
    os.makedirs(os.path.dirname(os.path.join(tmp_path, f)))
    p = os.path.join(tmp_path, f)
    with open(p, 'w') as fh:
        fh.write(RS.replace(open(os.path.join(HERE, f)).read(), 'qr', ''))

    def no_records(*a, **k):
        raise AssertionError('the qr section read the records')
    monkeypatch.setattr(RS, 'Records', no_records)
    assert RS.main(['--section', 'qr', '--root', str(tmp_path)]) == 1
    assert RS.main(['--section', 'qr', '--root', str(tmp_path), '--write']) == 0
    assert open(p).read() == open(os.path.join(HERE, f)).read()
