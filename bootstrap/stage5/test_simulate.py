"""test_simulate.py -- stage5/simulate.py with a fake ghostscript and a fake
receiver (2026-11-09, card 9 of bootstrap/PIPELINE-REVIEW-2026-11-08.md):
the job key, the skip, the verdict, the record and --dry; since 2026-11-09
--job-label (the landed OUT's folder in the record, as rebuild_v2.py
--simulate passes it); since 2026-11-09 night --run-dir DIR/run, the renders
deleted after VERIFIED unless --keep-renders, and the peak RSS through the
time wrapper.  No page is
rendered and no holo decode runs: render_page writes a stand-in file,
RECEIVER is a small script that prints the receiver's summary lines and
writes --out, and TIME a small wrapper that runs it and prints time -l's
"maximum resident set size" line."""
import hashlib
import io
import json
import os
import sys
import textwrap

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import simulate as S  # noqa: E402
import prov  # noqa: E402

PAYLOAD = b'stage-5 payload, a stand-in\n' * 64

FAKE = textwrap.dedent('''
    import sys
    a = sys.argv[1:]
    assert a[0] == 'decode', a
    out = a[a.index('--out') + 1]
    scans = [x for x in a if x.endswith('.tiff')]
    assert a.count('--dpi-force') == len(scans) and '--diag' in a and a[a.index('--diag') + 1] == '8023', a
    import os
    run = a[a.index('--run-dir') + 1] + '.4242'          # holo.receiver.cli.run_dir_for: base.<pid>
    os.makedirs(run)
    mode = open(sys.argv[0] + '.mode').read().strip()
    print('close    VERIFIED sha 0123456789abcdef… · K 25/20 · metadata rank 24/24', file=sys.stderr)
    print('tiles    UNKNOWN 1 · CERTIFIED 25', file=sys.stderr)
    print('work     jobs 42 · cpu 12.5s · certs by plugin [tiles.scan:25]', file=sys.stderr)
    print(f'run dir: {run}', file=sys.stderr)
    if mode == 'fail':
        print('NOT RECOVERED — status stalled, 3 certificates', file=sys.stderr)
        sys.exit(2)
    data = open(sys.argv[0] + '.payload', 'rb').read()
    if mode == 'differ':
        data = data[:-1] + b'X'
    open(out, 'wb').write(data)
    import hashlib
    print(f'VERIFIED {len(data)} bytes sha256 {hashlib.sha256(data).hexdigest()}')
''')


FAKE_TIME = textwrap.dedent('''
    import subprocess, sys
    rc = subprocess.call(sys.argv[2:])
    print(f'      {300 * 2 ** 20}  maximum resident set size', file=sys.stderr)
    sys.exit(rc)
''')


def make_job(root, family='k', pages=3):
    """A job folder as sheets_e.py writes it, with tiny pages."""
    jd = root / f'{family}-r0850-q07'
    (jd / 'ps').mkdir(parents=True)
    recs = []
    for k in range(pages):
        p = jd / 'ps' / f'page{k:03d}.ps'
        p.write_bytes(f'%!PS page {k} of {family}\nshowpage\n'.encode())
        recs.append({'page': k, 'ps': p.name, 'headed_ps_sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    sj = {'format_id': f'1i300-{family}-r0850-p100-v1@52x36', 'printer_id': 'hp-m281', 'header': 'H', 'pages': pages,
          'payload_bytes': len(PAYLOAD), 'payload_sha256': hashlib.sha256(PAYLOAD).hexdigest(),
          'page_records': list(reversed(recs))}          # the order is sheets.json's 'page', not the list's
    (jd / 'sheets.json').write_text(json.dumps(sj))
    return jd


@pytest.fixture
def fakes(tmp_path, monkeypatch):
    script = tmp_path / 'fake_receiver.py'
    script.write_text(FAKE)
    (tmp_path / 'fake_receiver.py.payload').write_bytes(PAYLOAD)
    mode = tmp_path / 'fake_receiver.py.mode'
    mode.write_text('ok')
    calls = {'render': [], 'mode': mode}

    def render_page(ps, tiff, dev, options):
        calls['render'].append((os.path.basename(ps), dev, tuple(options)))
        with open(tiff, 'wb') as f:
            f.write(b'TIFF ' + open(ps, 'rb').read())

    monkeypatch.setattr(S, 'render_page', render_page)
    monkeypatch.setattr(S, 'RECEIVER', [sys.executable, str(script)])
    timer = tmp_path / 'fake_time.py'
    timer.write_text(FAKE_TIME)
    monkeypatch.setattr(S, 'TIME', [sys.executable, str(timer), '-l'])
    monkeypatch.setattr(S.GH, 'version', lambda: 'fake-gs')
    return calls


def test_key_is_the_pages_in_order(tmp_path):
    jd = make_job(tmp_path)
    j = S.job(jd)
    assert [n for n, _, _ in j['pages']] == ['page000.ps', 'page001.ps', 'page002.ps']
    key, rows = S.job_key(j)
    listing = ''.join(f'{hashlib.sha256((jd / "ps" / n).read_bytes()).hexdigest()}  ps/{n}\n'
                      for n in ('page000.ps', 'page001.ps', 'page002.ps'))
    assert key == hashlib.sha256(listing.encode()).hexdigest()
    assert [n for n, _ in rows] == ['page000.ps', 'page001.ps', 'page002.ps']
    # the same pages elsewhere: the same key; the PDF and the folder are not in it
    other = make_job(tmp_path / 'elsewhere')
    (other / 'print.pdf').write_bytes(b'another pdf')
    assert S.job_key(S.job(other))[0] == key
    # a page changed after sheets_e.py: refused
    (jd / 'ps' / 'page001.ps').write_bytes(b'%!PS edited\n')
    with pytest.raises(ValueError, match='page001.ps not the page sheets.json names'):
        S.job_key(S.job(jd))
    # a stray file in ps/: refused
    (other / 'ps' / 'page009.ps').write_bytes(b'x')
    with pytest.raises(ValueError, match='holds 4 files'):
        S.job(other)


def test_verified_record_then_skip(tmp_path, fakes):
    jd = make_job(tmp_path)
    out = tmp_path / 'sim'
    payload = tmp_path / 'payload.bin'
    payload.write_bytes(PAYLOAD)
    buf = io.StringIO()
    assert S.run(str(jd), str(out), 3, str(payload), stream=buf) == 0, buf.getvalue()
    assert [c[1:] for c in fakes['render']] == [('tiffgray', ())] * 3
    rec = json.loads((out / 'simulate.json').read_text())
    key = S.job_key(S.job(jd))[0]
    assert rec['format'] == S.FORMAT and rec['key'] == key and rec['ok'] is True and rec['verdict'] == 'VERIFIED'
    r = rec['receiver']
    assert r['k'] == [25, 20] and r['cpu_s'] == 12.5 and r['jobs'] == 42 and r['exit'] == 0 and r['workers'] == 3
    assert r['close'].startswith('VERIFIED sha')
    assert r['run_dir'] == prov.shown(str(out / 'run')) + '.4242' and (out / 'run.4242').is_dir()   # with the record
    assert r['run_dir_flag'] == prov.shown(str(out / 'run'))
    assert r['command'][2:6] == ['decode', '--format', '1i300-k-r0850-p100-v1@52x36', '--out']
    assert r['command'].count('--dpi-force') == 3 and r['command'][r['command'].index('--diag') + 1] == '8023'
    assert r['command'][r['command'].index('--run-dir') + 1] == prov.shown(str(out / 'run'))
    assert r['max_rss_mb'] == 300.0 and r['wrapper'][-1] == '-l'
    assert rec['rt']['sha256'] == hashlib.sha256(PAYLOAD).hexdigest() and 'byte for byte' in rec['rt']['compared']
    want = [hashlib.sha256(b'TIFF ' + (jd / 'ps' / f'page{k:03d}.ps').read_bytes()).hexdigest() for k in range(3)]
    assert [f['sha256'] for f in rec['render']['files']] == want      # recorded, then deleted after VERIFIED
    assert rec['render']['deleted'] is True and rec['render']['kept'] is False and not (out / 'render').exists()
    assert rec['render']['dpi'] == 1200 and rec['render']['gs'] == 'fake-gs'
    assert 'maximum resident set size' in (out / 'receiver.log').read_text()
    assert 'K 25/20' in (out / 'receiver.log').read_text()
    p = prov.read(str(out / 'simulate.json'))
    assert p['record']['sha256'] == prov.sha256_file(str(out / 'simulate.json'))
    assert all(c['ok'] for c in p['checks']) and len(p['inputs']) == 1 + 3 + 1
    assert prov.status(str(out / 'simulate.json')) == []
    # the second call: a no-op that says so, nothing rendered, nothing decoded
    fakes['render'].clear()
    fakes['mode'].write_text('fail')
    buf = io.StringIO()
    assert S.run(str(jd), str(out), 3, str(payload), stream=buf) == 0
    assert 'a passing record of these pages exists' in buf.getvalue() and not fakes['render']
    assert json.loads((out / 'simulate.json').read_text()) == rec
    assert not list(tmp_path.glob('sim.previous-*'))


def test_colour_row_renders_rgb(tmp_path, fakes):
    jd = make_job(tmp_path, family='cmy', pages=2)
    assert S.run(str(jd), str(tmp_path / 'sim'), 2, stream=io.StringIO()) == 0
    assert [c[1:] for c in fakes['render']] == [('tiff24nc', ('-dUseFastColor=true',))] * 2
    rec = json.loads((tmp_path / 'sim' / 'simulate.json').read_text())
    assert rec['ok'] and rec['rt']['compared'].startswith('by sha256 and size')


def test_not_verified_then_moved_aside(tmp_path, fakes):
    jd = make_job(tmp_path)
    out = tmp_path / 'sim'
    fakes['mode'].write_text('differ')
    assert S.run(str(jd), str(out), 1, stream=io.StringIO()) == 1
    rec = json.loads((out / 'simulate.json').read_text())
    assert rec['verdict'] == 'DIFFERS' and rec['ok'] is False
    assert rec['render']['kept'] is True and len(list((out / 'render').glob('*.tiff'))) == 3   # kept to diagnose
    assert not all(c['ok'] for c in prov.read(str(out / 'simulate.json'))['checks'])
    fakes['mode'].write_text('fail')
    buf = io.StringIO()
    assert S.run(str(jd), str(out), 1, stream=buf) == 1          # a failed record is no skip: run again
    assert 'moved to sim.previous-1' in buf.getvalue()
    assert json.loads((tmp_path / 'sim.previous-1' / 'simulate.json').read_text())['verdict'] == 'DIFFERS'
    rec = json.loads((out / 'simulate.json').read_text())
    assert rec['verdict'] == 'NOT RECOVERED' and rec['receiver']['exit'] == 2 and rec['rt']['sha256'] is None
    assert rec['render']['kept'] is True and (out / 'render').is_dir()
    fakes['mode'].write_text('ok')
    assert S.run(str(jd), str(out), 1, stream=io.StringIO()) == 0
    assert (tmp_path / 'sim.previous-2').is_dir() and json.loads((out / 'simulate.json').read_text())['ok']


def test_dry_writes_nothing(tmp_path, fakes):
    jd = make_job(tmp_path)
    out = tmp_path / 'sim'
    buf = io.StringIO()
    assert S.run(str(jd), str(out), 4, dry=True, stream=buf) == 0
    text = buf.getvalue()
    key = S.job_key(S.job(jd))[0]
    assert f'job key {key}' in text and 'no passing record' in text
    assert text.count('-sDEVICE=tiffgray -r1200') == 3 and '--dpi-force 1200 --dpi-force 1200 --dpi-force 1200' in text
    assert '--workers 4 --diag 8023 --run-dir ' in text and 'nothing rendered, decoded or written' in text
    assert 'would delete ' in text and 'after a VERIFIED verdict' in text
    assert not out.exists() and not fakes['render']
    # with a passing record there, --dry says so
    assert S.run(str(jd), str(out), 4, stream=io.StringIO()) == 0
    buf = io.StringIO()
    assert S.run(str(jd), str(out), 4, dry=True, stream=buf) == 0 and 'a passing record' in buf.getvalue()


def test_keep_renders(tmp_path, fakes):
    """--keep-renders keeps DIR/render/ after a VERIFIED verdict, and the record says so."""
    jd = make_job(tmp_path)
    out = tmp_path / 'sim'
    buf = io.StringIO()
    assert S.run(str(jd), str(out), 1, dry=True, stream=buf, keep_renders=True) == 0
    assert 'would keep ' in buf.getvalue() and '(--keep-renders)' in buf.getvalue()
    assert S.run(str(jd), str(out), 1, stream=io.StringIO(), keep_renders=True) == 0
    rec = json.loads((out / 'simulate.json').read_text())
    assert rec['ok'] and rec['render']['kept'] is True and rec['render']['why'] == '--keep-renders'
    assert len(list((out / 'render').glob('*.tiff'))) == 3
    assert any(d['choice'] == 'kept' for d in prov.read(str(out / 'simulate.json'))['decisions'])


def test_max_rss_mb():
    assert S.max_rss_mb('x\n   1073741824  maximum resident set size\n') == 1024.0
    assert S.max_rss_mb('no time line') is None


def test_payload_must_be_the_jobs(tmp_path, fakes):
    jd = make_job(tmp_path)
    wrong = tmp_path / 'other.bin'
    wrong.write_bytes(b'not it')
    buf = io.StringIO()
    assert S.run(str(jd), str(tmp_path / 'sim'), 1, str(wrong), stream=buf) == 1
    assert 'refused: --payload' in buf.getvalue() and not (tmp_path / 'sim').exists()


def test_lookup_and_summary(tmp_path, fakes, monkeypatch):
    monkeypatch.setattr(S.paths, 'STAGE5_SIMULATE', str(tmp_path / 'store'))
    jd = make_job(tmp_path)
    key, rp, rec = S.lookup(str(jd))
    assert rp is None and rec is None and 'no passing record for these pages' in S.summary(key, rp, rec)
    assert S.run(str(jd), None, 2, stream=io.StringIO()) == 0
    assert (tmp_path / 'store' / key[:16] / 'simulate.json').is_file()
    key2, rp, rec = S.lookup(str(jd))
    assert key2 == key and rec['ok'] and 'VERIFIED for these pages' in S.summary(key, rp, rec)
    assert 'K 25 of 20, cpu 12.5 s, 2 workers' in S.summary(key, rp, rec)


def test_job_label_names_the_landed_folder(tmp_path, fakes, monkeypatch):
    """rebuild_v2.py --simulate runs the job in OUT.partial and passes --job-label OUT/stage5/<slug>
    (2026-11-09): the record and its prov inputs name the label, with the sha256 of the files read; after
    the rename OUT.partial -> OUT the prov record is fresh and the lookup by key finds the record."""
    monkeypatch.setattr(S.paths, 'STAGE5_SIMULATE', str(tmp_path / 'store'))
    work, out = tmp_path / 'OUT.partial', tmp_path / 'OUT'
    jd = make_job(work / 'stage5')
    label = out / 'stage5' / jd.name
    buf = io.StringIO()
    assert S.run(str(jd), None, 2, stream=buf, job_label=str(label)) == 0, buf.getvalue()
    key = S.job_key(S.job(jd))[0]
    rp = tmp_path / 'store' / key[:16] / 'simulate.json'
    rec = json.loads(rp.read_text())
    assert rec['job']['dir'] == prov.shown(str(label)) and rec['job']['built_in'] == prov.shown(str(jd))
    assert rec['job']['sheets_json'] == prov.shown(str(label / 'sheets.json'))
    assert 'OUT.partial' not in json.dumps(rec['job']['dir']) + rec['job']['sheets_json']
    p = prov.read(str(rp))
    assert all('OUT.partial' not in i['path'] for i in p['inputs'])
    assert prov.status(str(rp)) != []                     # before the landing the labelled files are not there
    os.rename(work, out)                                  # the landing
    assert prov.status(str(rp)) == []                     # after it the record's inputs are the landed files
    key2, rp2, rec2 = S.lookup(str(label))
    assert key2 == key and rec2 == rec and rp2 == str(rp)
    # without a label the record names the folder it ran in, as before, and no built_in
    assert S.run(str(label), str(tmp_path / 'sim0'), 1, stream=io.StringIO()) == 0
    rec0 = json.loads((tmp_path / 'sim0' / 'simulate.json').read_text())
    assert rec0['job']['dir'] == prov.shown(str(label)) and 'built_in' not in rec0['job']


def test_rebuild_passes_the_landed_label():
    """rebuild_v2.py's --simulate step names the job in OUT, the folder OUT.partial lands as."""
    src = open(os.path.join(os.path.dirname(HERE), 'rebuild_v2.py')).read()
    assert "'--job-label', os.path.join(OUT, os.path.relpath(sheets, WORK))" in src
