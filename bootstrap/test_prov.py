"""test_prov.py -- bootstrap/prov.py, the one provenance record format
(2026-11-08, card 12 of bootstrap/PIPELINE-REVIEW-2026-11-08.md): the
record's shape and key order, its round trip through write and read, what
status() finds after a record or an input changes, the refusals of
validate(), fold()'s states and copies, and that the same build gives the
same record (no time stamp).

  PYTHONPATH=src:. env/bin/python -m pytest bootstrap/test_prov.py -q
"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prov  # noqa: E402

ME = os.path.abspath(__file__)


def files(tmp_path):
    rec = tmp_path / 'thing.json'
    rec.write_text('{"n": 1}\n')
    a = tmp_path / 'a.txt'
    a.write_text('alpha\n')
    d = tmp_path / 'tree'
    (d / 'sub').mkdir(parents=True)
    (d / 'x').write_text('x')
    (d / 'sub' / 'y').write_text('yy')
    return rec, a, d


def test_prov_path():
    assert prov.prov_path('/x/build.json') == '/x/build.prov.json'
    assert prov.prov_path('make_c.json') == 'make_c.prov.json'
    assert prov.prov_path('/x/tag') == '/x/tag.prov.json'


def test_shown():
    assert prov.shown(os.path.join(prov.ROOT, 'bootstrap', 'prov.py')) == os.path.join('bootstrap', 'prov.py')
    assert prov.shown('/nowhere/else') == '/nowhere/else'


def test_write_read_status(tmp_path):
    rec, a, d = files(tmp_path)
    p = prov.write(str(rec), ME, [str(a), prov.entry(str(a), 'f' * 64, role='given'), str(d)],
                   [prov.check('one', True, 3), prov.check('two', None)],
                   [prov.decision('the tuple', 'the smallest total', [0, 1])],
                   [prov.hand_edit('rename', 'the owner', 'a' * 64, 'b' * 64, 'test_x')])
    assert p == str(tmp_path / 'thing.prov.json')
    r = prov.read(str(rec))
    assert list(r) == list(prov.KEYS) and r == prov.read(p) and r['format'] == prov.FORMAT
    assert r['record'] == {'path': str(rec), 'sha256': prov.sha256_file(str(rec))}
    assert r['producer']['path'] == os.path.join('bootstrap', 'test_prov.py')
    assert r['producer']['sha256'] == prov.sha256_file(ME)
    assert set(r['producer']['env']) >= {'python', 'executable', 'gs', 'pillow'}
    assert r['inputs'][0] == {'path': str(a), 'sha256': prov.sha256_file(str(a))}
    assert r['inputs'][1] == {'path': str(a), 'sha256': 'f' * 64, 'role': 'given'}
    sha, n, b = prov.dir_sha256(str(d))
    assert r['inputs'][2] == {'path': str(d), 'kind': 'dir', 'sha256': sha, 'files': 2, 'bytes': 3}
    assert set(r['git']) == {'head', 'dirty', 'dirty_paths'}
    assert r['checks'][1] == {'name': 'two', 'ok': None, 'result': None}
    assert r['hand'][0]['verified_by'] == 'test_x' and r['decisions'][0]['rule'] == 'the smallest total'
    # the given sha256 is not the file's: status names that input, and nothing else
    assert prov.status(p) == [f'input {a} changed since (sha256 {"f" * 16})']
    a.write_text('beta\n')
    assert len(prov.status(p)) == 2
    rec.write_text('{"n": 2}\n')
    assert any('is not the one' in x for x in prov.status(p))


def test_same_build_same_record(tmp_path):
    rec, a, d = files(tmp_path)
    assert prov.make(str(rec), ME, [str(a), str(d)]) == prov.make(str(rec), ME, [str(a), str(d)])


def test_missing_input(tmp_path):
    e = prov.entry(str(tmp_path / 'no'))
    assert e['sha256'] is None and e['missing'] is True


def test_validate_refuses():
    good = {'format': prov.FORMAT, 'record': {'path': 'r', 'sha256': 's'},
            'producer': {'path': 'p', 'sha256': 's', 'argv': [], 'env': {}}, 'inputs': [], 'git': {},
            'checks': [], 'hand': [], 'decisions': []}
    assert prov.validate(good) is good
    for bad in (dict(good, format='x'), {k: v for k, v in good.items() if k != 'hand'},
                dict(good, hand=[{'kind': 'k'}]), dict(good, decisions=[{'what': 'w'}]),
                dict(good, checks=[{'name': 'n'}]), dict(good, inputs=[{'sha256': 's'}])):
        with pytest.raises(ValueError):
            prov.validate(bad)


def test_fold(tmp_path):
    rec, a, d = files(tmp_path)
    prov.write(str(rec), ME, [str(a)])
    bare = tmp_path / 'bare.json'
    bare.write_text('{}\n')
    stale = tmp_path / 'stale.json'
    stale.write_text('{}\n')
    prov.write(str(stale), ME, [])
    stale.write_text('{"changed": true}\n')
    dest = tmp_path / 'out' / 'prov'
    rows = prov.fold([('thing', str(rec)), ('bare', str(bare)), ('stale', str(stale)),
                      ('gone', str(tmp_path / 'gone.json'))], str(dest))
    assert [r['state'] for r in rows] == ['ok', 'none', 'stale', 'absent']
    assert rows[0]['prov'] == os.path.join('prov', 'thing.prov.json')
    assert sorted(os.listdir(dest)) == ['index.json', 'stale.prov.json', 'thing.prov.json']
    idx = json.load(open(dest / 'index.json'))
    assert [r['name'] for r in idx] == ['thing', 'bare', 'stale', 'gone'] and 'rec' not in idx[0]
    # a second fold starts from an empty folder
    rows = prov.fold([('bare', str(bare))], str(dest))
    assert sorted(os.listdir(dest)) == ['index.json']


def test_relocate(tmp_path):
    """prov.relocate (since 2026-11-08 evening): a build made in out.partial and renamed to out reads fresh."""
    work, out = tmp_path / 'out.partial', tmp_path / 'out'
    (work / 'sub').mkdir(parents=True)
    a = work / 'sub' / 'a.py'
    a.write_text('x = 1\n')
    build = work / 'build.json'
    build.write_text(json.dumps({'reader': f'{work}/sub/a.py', 'rel': '../out.partial/sub', 'keep': 'out.partial2'}))
    prov.write(str(build), ME, [str(a)])
    pages = work / 'pages.json'
    pages.write_text('{"n": 1}\n')
    prov.write(str(pages), ME, [str(build), str(a), prov.entry(str(work / 'sub'))])
    stale = work / 'stale.json'
    stale.write_text(f'"{work}"\n')
    prov.write(str(stale), ME, [])
    stale.write_text(f'"{work}" changed\n')                 # stale before the move: stays stale
    plain = work / 'data.txt'
    plain.write_text('no path here\n')
    got = prov.relocate(str(work), str(work), str(out))
    assert got == ['build.json', 'build.prov.json', 'pages.prov.json', 'stale.json', 'stale.prov.json']
    os.rename(work, out)
    assert prov.status(str(out / 'build.json')) == [] and prov.status(str(out / 'pages.json')) == []
    b = json.load(open(out / 'build.json'))
    assert b == {'reader': f'{out}/sub/a.py', 'rel': '../out/sub', 'keep': 'out.partial2'}
    assert prov.read(str(out / 'pages.json'))['inputs'][0]['path'] == str(out / 'build.json')
    assert any('is not the one' in x for x in prov.status(str(out / 'stale.json')))
    assert 'out.partial' not in ''.join(open(p).read() for p in (out / 'build.prov.json', out / 'pages.prov.json'))
    assert prov.relocate(str(out), str(tmp_path / 'x.partial'), str(tmp_path / 'x')) == []
