"""test_sheet_words.py -- print_sheets.py's sheet words and numbers (since
2026-11-08 evening, card 14 of bootstrap/PIPELINE-REVIEW-2026-11-08.md):
  1. the words as they stand are the pinned set: words_sha() equals
     WORDS_PIN's sha256, and check_words passes;
  2. a changed word (one character of a paragraph, a header part, a
     caption) is refused by check_words, and by make_sheets_v2.build
     before it writes anything;
  3. check_words with approve lets the changed words through and prints on
     stderr the exact WORDS_PIN line to put in by hand (the new sha and
     today's date, pin_line, pending_pin), and writes nothing: print_sheets.py
     and the module's pin stay as they were (since 2026-11-08 evening; until
     then approve re-pinned the source, tested on a copy of it);
  4. numbers() on a synthetic build: a.py's lines, the data lines, the
     first and last prompt, the alphabet's line, the blocks needed and on
     the pages; a build whose records disagree is refused;
  5. on the chain build (bootstrap/build/sheets/stage1/upper, when it is
     there): the paragraphs carry numbers()'s values, and they equal the
     words of record filled by hand from the same values.
Usage: python test_sheet_words.py   or   pytest bootstrap/stage1/test_sheet_words.py
"""
import copy
import datetime
import json
import os
import re
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pages'))
sys.path.insert(0, os.path.dirname(HERE))
import make_sheets_v2 as M  # noqa: E402
import paths  # noqa: E402
import print_sheets as PS  # noqa: E402

ALPHA = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'


def changed(words, key, i=None):
    """A copy of words with one character of words[key] (its i-th part)
    changed."""
    w = copy.deepcopy(words)
    if i is None:
        w[key] = w[key] + '.'
    else:
        parts = [list(p) if isinstance(p, tuple) else p for p in w[key]]
        if isinstance(parts[i], list):
            parts[i][0] = parts[i][0] + ' '
        else:
            parts[i] = parts[i] + ' '
        w[key] = tuple(tuple(p) if isinstance(p, list) else p for p in parts)
    assert w != words
    return w


def test_words_pinned():
    assert PS.words_sha() == PS.WORDS_PIN[0]
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', PS.WORDS_PIN[1])
    assert PS.check_words() == dict(sha256=PS.WORDS_PIN[0], pinned=PS.WORDS_PIN[1])


@pytest.mark.parametrize('key,i', [('paragraphs', 0), ('header_r2', 0), ('header_stage4', 1), ('caption_sheet1', None)])
def test_changed_word_refused(monkeypatch, key, i):
    monkeypatch.setattr(PS, 'WORDS', changed(PS.WORDS, key, i))
    with pytest.raises(SystemExit) as e:
        PS.check_words()
    assert '--approve-words' in str(e.value)
    with tempfile.TemporaryDirectory() as t:
        out = os.path.join(t, 'out')
        with pytest.raises(SystemExit):
            M.build(t, t, out, '', '', '', '', '2026-11-08', 'abcdef12')
        assert not os.path.exists(out)


def test_approve_prints_the_pin(monkeypatch, capsys):
    src = open(PS.__file__, 'rb').read()
    pin = PS.WORDS_PIN
    assert PS.pending_pin() is None
    assert PS.check_words(approve=True) == dict(sha256=pin[0], pinned=pin[1])
    assert 'no pin to change' in capsys.readouterr().err
    monkeypatch.setattr(PS, 'WORDS', changed(PS.WORDS, 'caption_sheet2'))
    today = datetime.date.today().isoformat()
    line = f"WORDS_PIN = ('{PS.words_sha()}', '{today}')"
    assert PS.pin_line() == line and PS.pending_pin() == line
    assert PS.check_words(approve=True) == dict(sha256=PS.words_sha(), pinned=None)
    err = capsys.readouterr().err
    assert line in err.splitlines() and 'by hand' in err
    assert PS.WORDS_PIN == pin
    assert open(PS.__file__, 'rb').read() == src
    assert re.findall(r"^WORDS_PIN = .*$", src.decode('utf-8'), re.M) == [PS.pin_line(*pin)]


def synthetic(n_a=5, c=4, alpha_line=3, need=7):
    lines = [f'x{i} = {i}' for i in range(1, n_a + 1)]
    lines[alpha_line - 1] = f"A = '{ALPHA}'"
    first = n_a + 2
    b = dict(apy_lines=n_a, C=c, first_data_line=first, loop_bound=first + c, r2_blocks_needed=need, alphabet=ALPHA)
    pages = dict(blocks_needed=need, blocks_needed_formula=need, blocks_on_page=[615, 615])
    return b, pages, '\n'.join(lines) + '\n'


def test_numbers_synthetic():
    b, pages, apy = synthetic()
    assert PS.numbers(b, pages, apy) == dict(apy_lines=5, C=4, first_data_line=7, last_data_line=10,
                                             alphabet_line=3, blocks_needed=7, blocks_printed=1230)
    for bad in (dict(apy_lines=6), dict(loop_bound=99), dict(r2_blocks_needed=8)):
        bb = dict(b, **bad)
        with pytest.raises(AssertionError):
            PS.numbers(bb, pages, apy)
    with pytest.raises(AssertionError):
        PS.numbers(b, dict(pages, blocks_needed_formula=8), apy)


def test_numbers_of_the_chain_build():
    up = paths.chain('upper')
    if not all(os.path.exists(os.path.join(up, f)) for f in ('build.json', 'pages.json', 'a.py')):
        pytest.skip(f'no chain build in {up} (stage1/chain_v2.py build)')
    b, pages = (json.load(open(os.path.join(up, f))) for f in ('build.json', 'pages.json'))
    apy = open(os.path.join(up, 'a.py')).read()
    n = PS.numbers(b, pages, apy)
    para = PS.paragraphs(b, pages, 1, apy)
    assert para[0][0].startswith(f"Type the {n['apy_lines']} lines above into a.py,")
    assert (f"the alphabet is in line {n['alphabet_line']} of a.py" in para[1][0]
            and f"After line {n['last_data_line']} a.py writes b.py." in para[1][0])
    assert f"Any {n['blocks_needed']} of the {n['blocks_printed']:,} blocks write c.py." in para[2][2]
    assert PS.paragraphs(b, pages, 2, apy)[0][0].startswith(f"Type the {n['apy_lines']} lines of sheet 1 into")
    assert PS.headers('2026-11-08', 2, n['blocks_needed'])[2] == (
        'BOOTSTRAP', f"C.PY - STAGE 3 MONOLITH ({n['blocks_needed']} BLOCKS)", '1/2   2026-11-08')


if __name__ == '__main__':
    sys.exit(pytest.main([__file__, '-q', '-p', 'no:cacheprovider']))
