"""test_land_replay.py -- land_reader.py --replay on a step log (card 18 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding H2, 2026-11-08), fast.

1. A synthetic log on the current TEMPLATE, read only: a rename move that
   changes a name's length (the case the line:col replay broke on), then two
   rewrites of rewrites.gen on the renamed text, written with rw/steplog.Log as
   run_search.search writes it; --replay gives the candidate reader byte for
   byte (the reader file with its typed region replaced, as run_search_cv's
   put_back writes it), and the replayed TEMPLATE renders it.
2. The refusals: a move whose token is not on the text, and a move whose span
   does not read what the move expects.
3. A search's own output, when READER_REPLAY_RUN names a run_search_cv.py --out
   DIR (steps.json and candidate_reader.py in it; the r2reader folder is the
   one beside the reader the log names): --replay reproduces candidate_reader.py
   byte for byte.  Skipped without it.  The run of 2026-11-08 (a scratch copy
   of r2reader/ with Read_Thr re-lettered and one comparison flipped,
   run_search_cv.py --case upper --phases 2 --sweeps 1 --rounds 4 --workers 6,
   40 s) gave a rename, a flip and a swap; its replay was byte for byte.

Run: PYTHONPATH=src:. env/bin/python -m pytest -p no:cacheprovider bootstrap/r2reader/changeset/test_land_replay.py
     READER_REPLAY_RUN=DIR ... for test 3."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
R2 = HERE.parent
LAND = HERE / 'land_reader.py'
sys.path.insert(0, str(HERE / 'rw'))
sys.path.insert(0, str(R2))
import reader_template as T  # noqa: E402
import rewrites as R  # noqa: E402
import steplog as SL  # noqa: E402


def put_back(shell: str, typed: str) -> str:
    """The reader file shell with its typed region replaced (rw/common.put_back, without its probe file)."""
    head, rest = shell.split(T.BEGIN + '\n', 1)
    region, tail = rest.split(T.END, 1)
    return head + T.BEGIN + '\n' + T.shared_block(region) + typed + T.END + tail


def replay(log: Path, out: Path, r2: Path = R2) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(LAND), '--replay', str(log), '--replay-out', str(out),
                           '--r2reader', str(r2)], capture_output=True, text=True,
                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))


def synthetic(tmp: Path) -> tuple[Path, str]:
    """The log of test 1 in tmp; -> (its path, the candidate it must replay to)."""
    rest = T.drop_shared(T.TEMPLATE)
    start = T.rename(rest, T.LETTERS)
    used = {t[0] for t in SL.toks(start)}
    role = 'Read_Thr'                       # a local of Read; a fresh two-letter name is no capture
    fresh = next(a + b for a in 'qwz' for b in 'qwz' if a + b not in used)
    renamed = T.rename(rest, dict(T.LETTERS, **{role: fresh}))
    assert len(fresh) != len(T.LETTERS[role]) and renamed != start
    log = SL.Log(str(tmp / 'steps.json'), start, str(R2 / 'reader_lite_v1.py'))
    log.add(renamed, 'rename', phase=0, bits=0.0)
    cur = renamed
    for kind in ('flip', 'comm'):
        lab, txt = next(iter(R.gen(cur, (kind,), set())))
        log.add(txt, 'rewrite', phase=0, label=lab, bits=0.0)
        cur = txt
    cand = put_back((R2 / 'reader_lite_v1.py').read_text(), cur)
    log.candidate(cand)
    return tmp / 'steps.json', cand


def test_replay_synthetic(tmp_path: Path) -> None:
    log, cand = synthetic(tmp_path)
    doc = json.loads(log.read_text())
    assert [m['kind'] for m in doc['moves']] == ['rename', 'rewrite', 'rewrite']
    keyed = [m['at'] for m in doc['moves'] if m['kind'] == 'rewrite'] + [e['at'] for e in doc['moves'][0]['edits']]
    assert all(isinstance(k[0], str) and isinstance(k[1], int) for k in keyed if k)   # token and index, no line:col
    out = tmp_path / 'replayed.py'
    p = replay(log, out)
    assert p.returncode == 0, p.stdout + p.stderr
    assert out.read_bytes() == cand.encode(), 'the replayed candidate is not the log\'s candidate'
    assert 'byte for byte' in p.stdout and 'gen_reader_lite.verify passes' in p.stdout, p.stdout


def test_replay_refuses(tmp_path: Path) -> None:
    log, _ = synthetic(tmp_path)
    doc = json.loads(log.read_text())
    bad = json.loads(json.dumps(doc))
    bad['moves'][1]['at'] = [bad['moves'][1]['at'][0], 10 ** 6]
    (tmp_path / 'bad1.json').write_text(json.dumps(bad))
    p = replay(tmp_path / 'bad1.json', tmp_path / 'x.py')
    assert p.returncode == 1 and 'REFUSED' in p.stdout and 'is not on the text' in p.stdout, p.stdout
    bad = json.loads(json.dumps(doc))
    bad['moves'][2]['old'] = bad['moves'][2]['old'] + '#'
    (tmp_path / 'bad2.json').write_text(json.dumps(bad))
    p = replay(tmp_path / 'bad2.json', tmp_path / 'y.py')
    assert p.returncode == 1 and 'REFUSED' in p.stdout and 'the move expects' in p.stdout, p.stdout
    assert not (tmp_path / 'x.py').exists() and not (tmp_path / 'y.py').exists()


def test_replay_search_output(tmp_path: Path) -> None:
    run = os.environ.get('READER_REPLAY_RUN')
    if not run:
        pytest.skip('READER_REPLAY_RUN names no run_search_cv.py --out folder')
    run = Path(run)
    if not (run / 'steps.json').exists() or not (run / 'candidate_reader.py').exists():
        pytest.skip(f'{run}: no steps.json and candidate_reader.py (the search moved nothing, or did not run)')
    doc = json.loads((run / 'steps.json').read_text())
    r2 = Path(doc['reader']).parent
    out = tmp_path / 'replayed.py'
    p = replay(run / 'steps.json', out, r2)
    assert p.returncode == 0, p.stdout + p.stderr
    assert out.read_bytes() == (run / 'candidate_reader.py').read_bytes()
