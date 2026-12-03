"""test_stages_picture.py -- stage1/stages_picture.py, the picture of the
bootstrap chain for the front page (2026-12-03):
  1. the layout at 120 dpi is the hand-made picture's of 2026-10-28, as
     measured from its file: the panes' images at x 40, 1072, 2104, 3136 and
     y 20, 992 x 1,403 px each, a 1-pixel frame of grey 170 around each, the
     picture 4,168 px wide; with Helvetica, the labels' ink from y 1441 to
     1474, the first label's from x 43, and the picture 1,513 px tall; at 200
     dpi every length scaled by 200/120 and rounded, the frame 2 px;
  2. the reduction to at most 32 greys keeps black, white and the frame grey
     exact and maps every level to the nearest kept one; the read-back check
     passes on the file as written and, with one pixel changed in the file,
     removes it and stops;
  3. on a small synthetic print (a three-page PDF of 1-bit pages at 600 dpi,
     made with Pillow in tmp_path) the panes are ghostscript's renders at
     200 dpi pasted unresampled: each cut out of the picture equals its
     render, and the render is the page's dots sampled one in three;
  4. stages_picture.cells_held on a synthetic stage-4-like page (a field of
     3-dot cells, the page 902 dots tall, so the 200-dpi raster's rows begin
     above the page's top edge as the A4 print's do): all cells held, one
     changed pixel one cell fewer;
  5. on a synthetic set in tmp_path with 3 R2 pages the archive page is
     page 6, and on the print set of the build folder (bootstrap/build/print/current):
     the archive page is page 3 + the set's count of R2 pages, the date the
     bitmap print's, the release 8 hex.
The tests that need ghostscript, Helvetica or the print set skip with the
reason when it is absent.
Usage: python test_stages_picture.py   or   pytest bootstrap/stage1/test_stages_picture.py
"""
import os
import sys

import numpy as np
import pytest
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import gs as GH  # noqa: E402
import paths  # noqa: E402
import stages_picture as SP  # noqa: E402


def need_gs() -> None:
    if not GH.GS:
        pytest.skip('ghostscript (gs) is not on this system')


def need_helvetica() -> None:
    if not os.path.isfile(SP.HELVETICA[0]):
        pytest.skip(f'{SP.HELVETICA[0]} (the labels\' face) is not on this system')


def test_layout_of_record() -> None:
    g = SP.geometry(992, 1403, 120)
    assert g['panes'] == [(40, 20), (1072, 20), (2104, 20), (3136, 20)]
    assert g['frame'] == 1 and g['width'] == 4168 and g['label_px'] == 36 and g['under'] == 38
    assert g['labels'] == [(x, 1439) for x in (40, 1072, 2104, 3136)]
    g2 = SP.geometry(1653, 2339, 200)
    assert g2['frame'] == 2 and g2['panes'][0] == (65 + 2, 32 + 2) and g2['label_px'] == 60
    assert g2['panes'][1][0] - g2['panes'][0][0] == 1653 + 2 * 2 + 63


def test_layout_with_labels() -> None:
    need_helvetica()
    white = [np.full((1403, 992), 255, np.uint8)] * 4
    pic, g = SP.compose(white, 120)
    assert pic.shape == (1513, 4168) and g['height'] == 1513
    assert g['label_ink_rows'] == [1441, 1475]
    assert (pic[19, 39:1033] == 170).all() and (pic[1423, 39:1033] == 170).all()
    assert (pic[19:1424, 39] == 170).all() and (pic[19:1424, 1032] == 170).all()
    assert (pic[20:1423, 40:1032] == 255).all() and (pic[:19] == 255).all() and (pic[:, :39] == 255).all()
    xs = np.flatnonzero((pic[1430:, 35:1040] < 200).any(0)) + 35
    assert xs[0] == 43


def test_greys_and_read_back(tmp_path) -> None:
    pic = np.full((40, 300), 255, np.uint8)
    pic[:, :256] = np.arange(256, dtype=np.uint8)[None, :]
    pic[0, 260:270] = 170
    levels = SP.grey_levels(pic, {170})
    assert len(levels) <= SP.GREYS and {0, 170, 255} <= set(levels)
    q = SP.reduce(pic, levels)
    assert set(np.unique(q).tolist()) <= set(levels)
    assert (q[pic == 0] == 0).all() and (q[pic == 255] == 255).all() and (q[pic == 170] == 170).all()
    lv = np.array(levels)
    assert all(abs(int(q[0, v]) - v) == np.abs(lv - v).min() for v in range(256))
    out = str(tmp_path / 'p.png')
    SP.write_png(out, q, levels)
    pane = q[5:25, 10:60].copy()
    assert SP.check_back(out, q, [((10, 5), pane)]) == [0]
    im = Image.open(out)
    a = np.array(im)
    a[10, 20] = (a[10, 20] + 1) % len(levels)
    a[0, 0] = (a[0, 0] + 1) % len(levels)             # outside the pane: caught by the whole-picture comparison
    bad = Image.fromarray(a, 'P')
    bad.putpalette(im.getpalette())
    bad.save(out)
    with pytest.raises(SystemExit, match='pane 1: 1 pixels differ.*2 pixels differ from the picture composed'):
        SP.check_back(out, q, [((10, 5), pane)])
    assert not os.path.exists(out)


def synthetic_pdf(path: str, pages: list) -> None:
    ims = [Image.fromarray(np.where(p == 1, 0, 255).astype(np.uint8)).convert('1') for p in pages]
    ims[0].save(path, save_all=True, append_images=ims[1:], resolution=600)


def test_compose_pastes_renders_unresampled(tmp_path) -> None:
    need_gs()
    need_helvetica()
    rng = np.random.default_rng(20261203)
    pages = [np.kron(rng.integers(0, 2, (300, 200), dtype=np.uint8), np.ones((3, 3), np.uint8)) for _ in range(3)]
    pdf = str(tmp_path / 'print.pdf')
    synthetic_pdf(pdf, pages)
    renders = [SP.render_page(pdf, k, 200) for k in (1, 2, 3, 1)]
    for p, r in zip(pages + pages[:1], renders):
        assert r.shape == (300, 200) and ((r < 128) == (p[1::3, 1::3] == 1)).all()
    pic, g = SP.compose(renders, 200)
    q = SP.reduce(pic, SP.grey_levels(pic, {170, 0, 255}))
    for (x, y), r in zip(g['panes'], renders):
        assert (q[y:y + 300, x:x + 200] == r).all()
    assert g['width'] == 2 * 65 + 4 * (200 + 2 * 2) + 3 * 63


def test_cells_held(tmp_path) -> None:
    need_gs()
    rng = np.random.default_rng(3)
    ny, nx, oy, ox = 250, 180, 10, 14
    man = dict(cell_dots=3, origin_dots_yx=[oy, ox], page_cells_yx=[ny, nx], engine_dpi=600,
               page_dots_xy=[600, 902])
    a = np.zeros((902, 600), np.uint8)
    a[oy:oy + 3 * ny, ox:ox + 3 * nx] = np.kron(rng.integers(0, 2, (ny, nx), dtype=np.uint8), np.ones((3, 3), np.uint8))
    pdf = str(tmp_path / 'page.pdf')
    synthetic_pdf(pdf, [a])
    r = SP.render_page(pdf, 1, 200)
    assert r.shape[0] * 3 > 902
    assert SP.cells_held(r, man, a, 200) == (ny * nx, ny * nx)
    rows = np.flatnonzero((r < 128).any(1))
    cols = np.flatnonzero((r < 128).any(0))
    r2 = r.copy()
    r2[rows[5], cols[7]] = 255 - r2[rows[5], cols[7]]
    assert SP.cells_held(r2, man, a, 200) == (ny * nx - 1, ny * nx)


def test_read_set_synthetic(tmp_path) -> None:
    need_gs()
    k = 3                                                # R2 pages; the archive page is 3 + k = 6, not 5
    synthetic_pdf(str(tmp_path / 'print-2026-01-02.pdf'), [np.zeros((30, 20), np.uint8)] * (2 + k + 1))
    (tmp_path / 'stage1' / SP.CASE).mkdir(parents=True)
    (tmp_path / 'stage1' / SP.CASE / 'pages.json').write_text(f'{{"pages": {k}}}')
    (tmp_path / 'MANIFEST.txt').write_text("header 'BOOTSTRAP RELEASE 0123abcd'\n")
    s = SP.read_set(str(tmp_path))
    assert (s['archive_page'], s['pages'], s['date'], s['hex']) == (6, 6, '2026-01-02', '0123abcd')
    assert s['vol'] is None and 'missing' in s['vol_note']


def test_print_set() -> None:
    need_gs()
    if not os.path.isdir(paths.PRINT_CURRENT):
        pytest.skip(f'no print set at {paths.PRINT_CURRENT} (bootstrap/rebuild_v2.py builds one)')
    s = SP.read_set(paths.PRINT_CURRENT)
    assert s['archive_page'] == 3 + s['n_r2'] and s['pages'] >= s['archive_page']
    assert os.path.basename(s['pdf']) == f"print-{s['date']}.pdf" and len(s['hex']) == 8
    int(s['hex'], 16)


if __name__ == '__main__':
    sys.exit(pytest.main([__file__, '-q']))
