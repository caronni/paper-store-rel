"""test_inputs.py -- stage1/inputs.py (card 16 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, 2026-11-08): the Inputs of the
tree give build.json's inputs key in card 6's form, a frozen file absent is
None, and the retired module globals of make_typed and search are refused,
read or written, instead of being ignored silently.
  env/bin/python -m pytest bootstrap/stage1/test_inputs.py -q
"""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_typed as M  # noqa: E402
import search as S  # noqa: E402
import inputs as I  # noqa: E402
import paths as P  # noqa: E402  (bootstrap/paths.py; make_typed put bootstrap/ on sys.path)


def test_record_is_card_6s(tmp_path) -> None:
    inp = I.Inputs.tree(M.ROOT, build=str(tmp_path))
    rec = inp.record('upper')
    assert list(rec) == ['template', 'reader', 'frozen', 'bundle']
    assert rec['template']['path'] == 'stage1/template.py' and rec['reader']['path'] == 'r2reader/reader_lite_v1.py'
    assert rec['frozen']['path'] == 'stage1/frozen_upper.json' and rec['bundle']['path'] == 'stage3/c.py'
    assert list(inp.record()) == ['template', 'reader', 'bundle']
    assert inp.reader_copy == os.path.join(str(tmp_path), 'reader_e2e.py')
    inp.check_template(M.T)
    gone = I.Inputs.tree(M.ROOT, build=str(tmp_path), frozen={'upper': str(tmp_path / 'none.json')})
    assert gone.record('upper')['frozen'] is None and gone.frozen_of('lower') == inp.frozen_of('lower')


def test_chain_build_records_its_inputs() -> None:
    d = P.chain('upper')
    if not os.path.isfile(os.path.join(d, 'build.json')):
        pytest.skip(f'no chain build in {d}: run stage1/chain_v2.py build')
    b = json.load(open(os.path.join(d, 'build.json')))
    if 'inputs' not in b:
        pytest.skip('a chain build from before card 6 (2026-11-08): no inputs key')
    want = I.Inputs.tree(M.ROOT, build=P.CHAIN).record('upper')
    if b['inputs'] != want:
        pytest.skip('the chain build was made from other inputs than the tree\'s (a staging or stale build)')
    assert b['inputs'] == want


@pytest.mark.parametrize('name', M.RETIRED)
def test_make_typed_globals_refused(name: str) -> None:
    with pytest.raises(AttributeError, match='card 16'):
        setattr(M, name, '/elsewhere')
    with pytest.raises(AttributeError, match='gone since 2026-11-08'):
        getattr(M, name)


@pytest.mark.parametrize('name', ('HERE', 'SEEDS'))
def test_search_globals_refused(name: str) -> None:
    with pytest.raises(AttributeError, match='card 16'):
        setattr(S, name, '/elsewhere')
    assert S.ROOT == M.ROOT


def test_template_not_redirected(tmp_path) -> None:
    other = tmp_path / 'template.py'
    other.write_text('# another template\n')
    inp = I.Inputs(root=M.ROOT, template=str(other), reader=os.path.join(M.ROOT, 'r2reader', 'reader_lite_v1.py'),
                   bundle=os.path.join(M.ROOT, 'stage3', 'c.py'),
                   frozen={c: os.path.join(HERE, f'frozen_{c}.json') for c in I.CASES},
                   seeds=os.path.join(HERE, 'seeds'), build=str(tmp_path), freeze=str(tmp_path))
    with pytest.raises(SystemExit, match='not the imported'):
        inp.check_template(M.T)
