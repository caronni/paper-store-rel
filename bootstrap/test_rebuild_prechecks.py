"""test_rebuild_prechecks.py -- rebuild_v2.py's pre-checks (2026-11-09): every input checked before the
first step (the stage-4 volume and its sheets.json, the faces against make_sheets_v2.py's FONT_SHA256,
status.py's lines, the stage-5 round trip), the run refused with every problem named and nothing built;
and under --twice a refused stage-5 row stops after the first run.  No build is run.

Run: PYTHONPATH=src:. env/bin/python -m pytest -n 0 bootstrap/test_rebuild_prechecks.py"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

BOOT = os.path.dirname(os.path.abspath(__file__))


@pytest.fixture(scope='module')
def rb() -> ModuleType:
    argv = sys.argv
    sys.argv = ['rebuild_v2.py']                  # the module parses its flags at import
    try:
        spec = importlib.util.spec_from_file_location('rebuild_v2_prechecks', os.path.join(BOOT, 'rebuild_v2.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


def make_vol(root: Path, payload: str = 'p' * 64, sheets_payload: str | None = None) -> Path:
    """A stage-4 volume folder as sheets_d.py leaves it: vol/ with manifest.json and two pages, sheets.json beside."""
    vol = root / 'sheets' / 'vol'
    vol.mkdir(parents=True)
    pages = []
    for k in range(2):
        ps = vol / f'page{k:03d}.ps'
        ps.write_bytes(b'%%!PS page %d\n' % k)
        (vol / f'page{k:03d}_gt.npy').write_bytes(b'gt')
        (vol / f'page{k:03d}.k.npy').write_bytes(b'k')
        pages.append({'page': k, 'ps': ps.name, 'ps_sha256': hashlib.sha256(ps.read_bytes()).hexdigest(),
                      'gt': f'page{k:03d}_gt.npy'})
    (vol / 'manifest.json').write_text(json.dumps({'format_id': '1i200-k-r0547-p100-v1@35x24', 'pages': pages,
                                                   'volume': {'n_pages': 2}, 'payload': {'sha256': payload}}))
    sp = sheets_payload or payload
    (root / 'sheets' / 'sheets.json').write_text(json.dumps({'volume': {'payload_sha256': sp},
                                                            'sheets': {'payload_sha256': sp}}))
    return vol


def test_check_volume(rb: ModuleType, tmp_path: Path) -> None:
    vol = make_vol(tmp_path / 'a')
    lines, bad = rb.check_volume(str(vol))
    assert not bad and 'OK' in lines[0] and '2 pages' in lines[0]
    _, bad = rb.check_volume(str(tmp_path / 'none'))
    assert bad and 'is missing' in bad[0] and 'stage4/sheets_d.py' in bad[0]
    (vol / 'page001.k.npy').unlink()
    (vol / 'page000.ps').write_bytes(b'%!PS edited\n')
    _, bad = rb.check_volume(str(vol))
    assert any('page000.ps is not the page the manifest names' in b for b in bad)
    assert any('page 1: page001.k.npy missing' in b for b in bad)
    vol = make_vol(tmp_path / 'b', sheets_payload='q' * 64)
    _, bad = rb.check_volume(str(vol))
    assert len(bad) == 1 and 'the volume carries pppppppp' in bad[0]
    (tmp_path / 'b' / 'sheets' / 'sheets.json').unlink()
    _, bad = rb.check_volume(str(vol))
    assert bad == [f"no sheets.json beside the stage-4 volume ({rb.prov.shown(str(tmp_path / 'b' / 'sheets' / 'sheets.json'))}); "
                   'stage4/sheets_d.py makes it (stage4/e2e_d.py sheets, or all)']


def test_fonts(rb: ModuleType, tmp_path: Path) -> None:
    want = rb.font_shas()
    assert set(want) == {'/System/Library/Fonts/Menlo.ttc', '/System/Library/Fonts/Supplemental/Andale Mono.ttf'}
    f = tmp_path / 'Face.ttf'
    f.write_bytes(b'a face')
    lines, bad = rb.check_fonts({str(f): hashlib.sha256(b'a face').hexdigest()})
    assert not bad and lines[0].endswith('OK')
    _, bad = rb.check_fonts({str(f): '0' * 64, str(tmp_path / 'gone.ttf'): '1' * 64})
    assert len(bad) == 2 and any('missing' in b for b in bad) and all('the print PDFs would differ' in b for b in bad)


def test_status_lines_for_a_foreign_volume(rb: ModuleType, tmp_path: Path) -> None:
    vol = make_vol(tmp_path)                      # outside this tree's build/stage4: the stage-4 lines not applied
    lines, bad = rb.status_lines(str(vol))
    assert any('lies outside it, so they are not applied' in t for t in lines)
    assert any(t.startswith('status.py: ') and ' c.py ' in t for t in lines)
    assert not any('stage4-' in t for t in lines)


def test_prechecks_refuse_before_any_step(rb: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr(rb, 'VOL', str(tmp_path / 'no-vol'))
    monkeypatch.setattr(rb, 'STAGE5', None)
    monkeypatch.setattr(rb, 'font_shas', lambda: {str(tmp_path / 'gone.ttf'): '1' * 64})
    monkeypatch.setattr(rb, 'status_lines', lambda vol: (['status.py: fresh  c.py'], ['status.py: stage4-pages is stale (x)']))
    with pytest.raises(SystemExit) as e:
        rb.prechecks()
    msg = str(e.value)
    assert msg.startswith('rebuild_v2.py: refused before any step, nothing built:')
    assert 'stage-4 volume' in msg and 'gone.ttf' in msg and 'stage4-pages is stale' in msg
    out = capsys.readouterr().out
    assert 'REFUSED: 3 problems' in out and 'the release clone' in out and 'stage 5: not built' in out
    monkeypatch.setattr(rb, 'VOL', str(make_vol(tmp_path / 'ok')))
    monkeypatch.setattr(rb, 'font_shas', lambda: {})
    monkeypatch.setattr(rb, 'status_lines', lambda vol: (['status.py: fresh'], []))
    lines = rb.prechecks()
    assert lines[0].startswith('pre-checks') and lines[-1] == '  all OK'


def test_twice_stops_after_a_refused_row(rb: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    runs = []

    def once() -> tuple:
        runs.append(1)
        rb.REFUSED.append(('c2-k-r0850@52x36', 'refused by a fake'))
        os.makedirs(rb.WORK + '/logs', exist_ok=True)
        return 'MANIFEST\n', 'SUMS\n'

    monkeypatch.setattr(rb, 'once', once)
    monkeypatch.setattr(rb, 'prechecks', lambda: ['pre-checks: faked'])
    monkeypatch.setattr(rb, 'DATE', '2026-11-08')
    monkeypatch.setattr(rb, 'COMMIT', '0' * 40)     # the header's commit is not under test; main() resolves none
    monkeypatch.setattr(rb.prov, 'git_state', lambda: {'head': '0' * 40, 'dirty': False, 'dirty_paths': 0})
    monkeypatch.setattr(rb.A, 'out', str(tmp_path / 'OUT'))
    monkeypatch.setattr(rb.A, 'twice', True)
    monkeypatch.setattr(rb.A, 'against', None)
    monkeypatch.setattr(rb, 'REFUSED', [])
    with pytest.raises(SystemExit) as e:
        rb.main()
    assert e.value.code == 2 and runs == [1] and not (tmp_path / 'OUT').exists()
