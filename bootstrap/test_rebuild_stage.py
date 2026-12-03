"""test_rebuild_stage.py -- rebuild_v2.py's staged OUT (2026-11-08, card 11
of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding I4): the default OUT's
name, the --against comparison, the name substitution of OUT.partial, and
the landing with build/print/current.  No build is run."""
import importlib.util
import os
import sys

import pytest

BOOT = os.path.dirname(os.path.abspath(__file__))


@pytest.fixture(scope='module')
def rb():
    argv = sys.argv
    sys.argv = ['rebuild_v2.py']                  # the module parses its flags at import
    try:
        spec = importlib.util.spec_from_file_location('rebuild_v2_card11', os.path.join(BOOT, 'rebuild_v2.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


def sums(d: dict) -> str:
    return ''.join(f'{h}  {p}\n' for p, h in d.items())


BASE = {'MANIFEST.txt': 'm' * 64, 'chain-2026-11-08.pdf': 'c' * 64, 'print-2026-11-08-vector.pdf': 'v' * 64,
        'print-2026-11-08.pdf': 'b' * 64, 'preview-print-01.png': 'p' * 64, 'stage4-ps/p0.ps': '4' * 64,
        'stage1/upper/a.py': 'a' * 64}


def test_default_out(rb):
    head = '3d9b0ab6' + '0' * 32
    assert rb.default_out('2026-11-08', {'head': head, 'dirty': False}).endswith('build/print/2026-11-08-3d9b0ab6')
    assert rb.default_out('2026-11-08', {'head': head, 'dirty': True}).endswith('2026-11-08-3d9b0ab6-dirty')
    assert rb.default_out('2026-11-08', {'head': None, 'dirty': None}).endswith('2026-11-08-nohead-dirty')


def test_must_equal(rb):
    assert [rb.must_equal(p) for p in BASE] == ['', 'print', 'print', 'print', '', 'stage4-ps', '']
    assert rb.must_equal('stage5/k-r0850-q07/print.pdf') == 'stage5'


def test_against_equal_lists_the_rest(rb):
    earlier = dict(BASE, **{'stage5/k/print.pdf': '5' * 64, 'stage1/upper/a.py': 'x' * 64})
    ok, lines = rb.against('build/sheets-run4', ('line 1\nold\n', sums(earlier)), ('line 1\nnew\n', sums(BASE)))
    text = '\n'.join(lines)
    assert ok, text
    assert 'the three print PDFs: EQUAL, 3 of 3' in text and 'the stage-4 ps pages: EQUAL, 1 of 1' in text
    assert 'the stage-5 files: not compared, this build has none (the earlier one 1)' in text
    assert 'differ: stage1/upper/a.py' in text and '-old' in text and '+new' in text
    assert lines[-1].endswith('PASS')


def test_against_fails_on_a_print_pdf(rb):
    new = dict(BASE, **{'print-2026-11-08.pdf': 'd' * 64})
    ok, lines = rb.against('E', ('m\n', sums(BASE)), ('m\n', sums(new)))
    assert not ok and any(t.strip().startswith('DIFFERS  print-2026-11-08.pdf') for t in lines)
    del new['print-2026-11-08.pdf']
    new['stage5/k/print.pdf'] = '5' * 64
    ok, lines = rb.against('E', ('m\n', sums(dict(BASE, **{'stage5/k/print.pdf': '6' * 64}))), ('m\n', sums(new)))
    assert not ok and '  MANIFEST.txt: byte-identical' in lines
    assert any(t.strip().startswith('DIFFERS  stage5/k/print.pdf') for t in lines)


def test_relocated(rb, monkeypatch, tmp_path):
    out = str(tmp_path / 'print' / '2026-11-08-3d9b0ab6')
    monkeypatch.setattr(rb, 'OUT', out)
    monkeypatch.setattr(rb, 'WORK', out + '.partial')
    text = f'leaf: {out}.partial/stage1/upper/r2/page_p0.pbm; bootstrap/build/print/2026-11-08-3d9b0ab6.partial)'
    assert rb.relocated(text) == f'leaf: {out}/stage1/upper/r2/page_p0.pbm; bootstrap/build/print/2026-11-08-3d9b0ab6)'
    assert rb.relocated('2026-11-08-3d9b0ab6.partial-x') == '2026-11-08-3d9b0ab6.partial-x'


def test_land(rb, monkeypatch, tmp_path):
    pr = tmp_path / 'print'
    monkeypatch.setattr(rb.paths, 'PRINT', str(pr))
    monkeypatch.setattr(rb.paths, 'PRINT_CURRENT', str(pr / 'current'))
    for name, mark in (('A', 'one'), ('A', 'two')):
        out = str(pr / name)
        os.makedirs(out + '.partial')
        (pr / (name + '.partial') / 'MANIFEST.txt').write_text(mark)
        monkeypatch.setattr(rb, 'OUT', out)
        monkeypatch.setattr(rb, 'WORK', out + '.partial')
        rb.land()
    assert (pr / 'A' / 'MANIFEST.txt').read_text() == 'two'
    assert (pr / 'A.replaced-1' / 'MANIFEST.txt').read_text() == 'one'
    assert not (pr / 'A.partial').exists()
    assert os.readlink(pr / 'current') == 'A' and (pr / 'current' / 'MANIFEST.txt').read_text() == 'two'
    other = tmp_path / 'elsewhere'                # an --out outside build/print/ leaves current alone
    os.makedirs(str(other) + '.partial')
    monkeypatch.setattr(rb, 'OUT', str(other))
    monkeypatch.setattr(rb, 'WORK', str(other) + '.partial')
    rb.land()
    assert other.is_dir() and os.readlink(pr / 'current') == 'A'
