"""test_print_vector.py -- stage1/print_vector.py, the compact print (since
2026-11-08), on synthetic A4 pages at 600 dpi:
  1. print_sheets.glyph_run is Pillow's layout: a line drawn whole at a
     fractional origin equals its glyphs drawn one by one at the recorded
     origins, pixel for pixel, in both faces;
  2. a text page (Menlo and Andale Mono, middle dots, a 300 dpi render
     doubled and made 1 bit as sheets 1 and 2 are) with a QR-like mask of
     14-dot cells, and a stage-4-like page (a field of 3-dot cells, the
     three-part margin header in both columns, make_sheets_v2.margin_header),
     through print_vector.build: every check passes, the masks
     pixel-identical, the faces embedded as subsets, the PDF the same bytes
     on a second build (the header's start names the release commit, read
     from git since 2026-12-02; skipped when bootstrap/release.py cannot
     resolve it);
  3. a glyph moved by one cell, or left out, fails the check;
  4. print_sheets.mask_cells takes the coarsest exact grid: 12 when every
     12x12 block is uniform, else the largest exact divisor;
  5. a character print_vector has no glyph name for is refused.
Usage: python test_print_vector.py   or   pytest bootstrap/stage1/test_print_vector.py
"""
import os
import sys
import tempfile

import numpy as np
import pytest
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pages'))
sys.path.insert(0, os.path.dirname(HERE))
import make_sheets_v2 as M  # noqa: E402
import print_sheets as PS  # noqa: E402
import print_vector as PV  # noqa: E402
import release  # noqa: E402  (bootstrap/release.py: the release id, from release.json since 2026-11-08, from git since 2026-12-02)


def start4() -> str:
    """The stage-4 header's start (a module constant START4 until 2026-12-02, which made the import read the
    release); skips when the release cannot be resolved."""
    if not release.available():
        pytest.skip('the release cannot be resolved from git (bootstrap/release.py): no annotated tag '
                    'release-N-export that HEAD reaches, here or in the clone')
    return 'BOOTSTRAP RELEASE ' + release.COMMIT[:8]


MENLO, ANDALE = '/System/Library/Fonts/Menlo.ttc', '/System/Library/Fonts/Supplemental/Andale Mono.ttf'
SEED = 20261108


def font(path: str, px: int):
    return PS.RP._truetype(path, px)


def test_glyph_run_is_pillows_layout() -> None:
    for path in (MENLO, ANDALE):
        f = font(path, 46)
        text = 'print(a[0:3])·x = 9@ 150'
        whole = Image.new('L', (1400, 120), 255)
        with PS.recorded_text() as log:
            ImageDraw.Draw(whole).text((10.37, 20.6), text, font=f, fill=0)
        g = PS.glyphs(log, whole)
        assert [x['ch'] for x in g] == [c for c in text if c != ' ']
        each = Image.new('L', whole.size, 255)
        d = ImageDraw.Draw(each)
        for x in g:
            d.text((x['x'], x['y']), x['ch'], font=f, fill=0, anchor='ls')
        assert (np.array(each) == np.array(whole)).all(), path


def text_page():
    """A sheet-1-like page: a 300 dpi listing doubled, 600 dpi lines, a mask."""
    lo = Image.new('L', (PS.PAGE[0] // 2, PS.PAGE[1] // 2), 255)
    im = Image.new('L', PS.PAGE, 255)
    with PS.recorded_text() as log:
        d = ImageDraw.Draw(lo)
        f = font(MENLO, 46)
        for i in range(12):
            d.text((118, 200 + 51 * i), f'{i + 1:3d} for·i·in·range({i}):·x[i]=(i*{i})%7  {i:04X}', font=f, fill=0)
        im.paste(lo.resize(PS.PAGE, Image.NEAREST), (0, 0))
        d = ImageDraw.Draw(im)
        fa = font(ANDALE, 56)
        for i in range(8):
            d.text((236.5, 2000 + 90 * i), f'[{i + 1}] a0Zq9 k3M1x Pw7Ty 00ffQ  {i}abc', font=fa, fill=0)
        PS.RP.draw_line(d, 300, 3000, 'BOOTSTRAP | C.PY - STAGE 3', font(MENLO, 48), cell=55.5)
    rng = np.random.default_rng(SEED)
    cells = rng.random((41, 41)) < 0.5
    box = (3000, 3600, 3000 + 41 * 14, 3600 + 41 * 14)
    a = np.array(im)
    a[box[1]:box[3], box[0]:box[2]] = np.where(np.kron(cells, np.ones((14, 14), bool)), 0, 255)
    page = dict(glyphs=PS.glyphs(log, lo, 2) + PS.glyphs(log, im),
                masks=[dict(what='QR test', bits=cells, box=box, pitch=14)])
    return page, PS.one_bit(Image.fromarray(a))


def stage4_page():
    """A stage-4-like page: a field of 3-dot cells, the three-part header in both margins."""
    rng = np.random.default_rng(SEED + 1)
    cells = rng.random((2240, 1536)) < 0.5
    a = np.zeros((PS.PAGE[1], PS.PAGE[0]), np.uint8)
    box = (176, 148, 176 + 1536 * 3, 148 + 2240 * 3)
    a[box[1]:box[3], box[0]:box[2]] = np.kron(cells, np.ones((3, 3), np.uint8))
    im, _, _, rec = M.margin_header(a, start4(), '1/2   2026-11-08',
                                    middle='STAGE 4 PAYLOAD C3-K-R0547@35x24 Q=0.5', closer=M.HEAD4_CLOSER, both=True)
    pitch, got = PS.mask_cells(a == 1, box, 3)
    assert pitch == 3 and (got == cells).all()
    return dict(glyphs=rec['glyphs'], masks=[dict(what='field test', bits=got, box=box, pitch=3)]), im


def test_build_checks_and_is_reproducible() -> None:
    pages, ims = zip(text_page(), stage4_page())
    with tempfile.TemporaryDirectory() as t:                  # the name is in the PDF (the pages' %%Title)
        os.makedirs(os.path.join(t, 'a'))
        os.makedirs(os.path.join(t, 'b'))
        r1 = PV.build(list(pages), list(ims), os.path.join(t, 'a', 'v.pdf'))
        r2 = PV.build(list(pages), list(ims), os.path.join(t, 'b', 'v.pdf'))
        pdf = open(os.path.join(t, 'a', 'v.pdf'), 'rb').read()
    assert r1['sha256'] == r2['sha256'] and r1['bytes'] == len(pdf)
    for r in r1['pages']:
        assert r['ok'] and all(k['differing'] == 0 for k in r['masks']) and not r['glyphs_missing'], r
        assert r['ink_outside'] == [0, 0] and r['glyph_box_max_delta'] <= PV.TOL_DOTS, r
    assert r1['pages'][1]['glyphs'] == 2 * sum(len(t.replace(' ', '')) for t in (
        start4(), 'STAGE 4 PAYLOAD C3-K-R0547@35x24 Q=0.5', '1/2   2026-11-08'))
    assert b'+Menlo-Regular' in pdf and b'+AndaleMono' in pdf and pdf.count(b'/FontFile2') == 2


def test_moved_or_missing_glyph_fails() -> None:
    page, im = text_page()
    with tempfile.TemporaryDirectory() as t:
        ok = PV.build([page], [im], os.path.join(t, 'ok.pdf'))['pages'][0]
        assert ok['ok'], ok
        bitmap = ~np.array(im)
        for k, g in enumerate(page['glyphs']):
            if g['ch'] == 'Z':
                break
        moved = dict(page, glyphs=page['glyphs'][:k] + [dict(g, x=g['x'] + g['adv'])] + page['glyphs'][k + 1:])
        dropped = dict(page, glyphs=page['glyphs'][:k] + page['glyphs'][k + 1:])
        for bad in (moved, dropped):
            p = os.path.join(t, 'bad.pdf')
            PV.write_pdf([write_ps(t, bad)], p, t)
            v = PV.render_ink(p, tempfile.mkdtemp(dir=t))[0]
            r = PV.check(page, bitmap, v)
            assert not r['ok'] and (r['glyphs_missing'] or r['glyph_box_max_delta'] > PV.TOL_DOTS
                                    or r['line_box_max_delta'] > PV.TOL_DOTS), r


def write_ps(t: str, page: dict) -> str:
    p = os.path.join(t, 'bad.ps')
    open(p, 'w').write(PV.page_ps(page['glyphs'], page['masks'], PS.PAGE, 'test'))
    return p


def test_mask_cells_coarsest_exact() -> None:
    rng = np.random.default_rng(SEED + 2)
    cells = rng.random((10, 8)) < 0.5
    a = np.zeros((200, 200), bool)
    a[24:144, 36:132] = np.kron(cells, np.ones((12, 12), bool))
    k, got = PS.mask_cells(a, (36, 24, 132, 144), 12)
    assert k == 12 and (got == cells).all()
    a[24 + 6, 36 + 6] = ~a[24 + 6, 36 + 6]                      # one dot flipped: only the 1-dot grid is exact
    k, got = PS.mask_cells(a, (36, 24, 132, 144), 12)
    assert k == 1 and got.shape == (120, 96)
    a[24 + 6, 36 + 6] = ~a[24 + 6, 36 + 6]
    a[24:30, 36:42] = ~a[24:30, 36:42]                          # one 6x6 quarter flipped: 6 is exact
    k, got = PS.mask_cells(a, (36, 24, 132, 144), 12)
    assert k == 6 and got.shape == (20, 16)


def test_unnamed_character_refused() -> None:
    g = dict(ch='≥', x=100.0, y=100.0, font=MENLO, index=0, em=46.0, m=PS.UPRIGHT, adv=27.7, asc=43, desc=11)
    try:
        PV.page_ps([g], [], PS.PAGE, 'test')
    except AssertionError as e:
        assert 'cannot name' in str(e)
    else:
        raise AssertionError('a character without a glyph name was set')


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_'):
            fn()
            print(name, 'ok')
