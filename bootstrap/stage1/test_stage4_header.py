"""test_stage4_header.py -- make_sheets_v2.py's stage-4 margin header (the
owner's ruling of 2026-10-23), on a synthetic page with the volume's field
(rows 148..6868, columns 176..4784 at 600 dpi):
  1. the strips' ink lies between the clip line (CLIP_MM) and the field's
     first ink column, nothing outside the strip column changes, the page
     number's strip starts at the field's first ink row (its text ends
     there, reading bottom to top) and the header's ends at the last + 1;
  2. a header longer than the field beside it is refused with a message, and
     so is a field that leaves no margin between the clip line and itself;
  3. the headed PostScript of a one-imagemask page carries the column as a
     second imagemask before showpage, the page itself unchanged;
  4. when the volume and the lead's sample are on disk (build/stage3/e2e/
     T1/vol, build/sheets/sample/): stage4_header of the volume's manifest
     equals HEAD (the grid since 2026-11-02); page 1 headed with the
     sample's own header of 2026-10-23 (SAMPLE_HEAD, without the grid) in
     grey equals stage4-p1-header-sample.png pixel for pixel, and in 1 bit
     that PNG through Pillow's convert('1') (the sample PDF's page);
  5. stage4_header with a commit: the release's 8 hex and the grid, as the
     start and the middle of the three-part header (the owner's sheet review
     of 2026-11-06); a non-hex commit refused; the commit is
     bootstrap/release.json's (bootstrap/release.py) since 2026-11-08,
     spelled here before; since 2026-12-02 the release commit release.py
     reads from git, and the test skips its release part when it cannot be
     resolved (release.available() false);
  6. the three-part header: the start's strip ends at the field's last ink
     row + 1, the end's starts at its first, the middle centred in the white
     between them by ink (the two whites equal to a dot), the three strips
     one width (one baseline) in one column; a three-part header longer
     than the field is refused;
  7. both columns (the owner's ruling on the review's item 8): the left
     column HEAD4_CLOSER dots nearer the field, the right column the left
     turned 180 degrees about the field's centre (the margins read the same
     upside down), the gaps ink to field equal on both sides, the field
     untouched; the headed PostScript with both columns renders equal to
     the page.
Usage: python test_stage4_header.py   or   pytest bootstrap/stage1/test_stage4_header.py
"""
import os
import sys

import numpy as np
import pytest
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import make_sheets_v2 as M  # noqa: E402
import release  # noqa: E402  (bootstrap/release.py: the release id, from release.json; from git since 2026-12-02)

BUILD = os.path.join(os.path.dirname(HERE), 'build')
HEAD = 'BOOTSTRAP     RELEASE 2115a595 - STAGE 4 PAYLOAD C3-K-R0547@35x24 Q=0.5     2026-10-23'   # the grid since 2026-11-02
HEAD3 = ('BOOTSTRAP RELEASE 2115a595', 'STAGE 4 PAYLOAD C3-K-R0547@35x24 Q=0.5')   # since the review of 2026-11-06
SAMPLE_HEAD = 'BOOTSTRAP     RELEASE 2115a595 - STAGE 4 PAYLOAD C3-K-R0547 Q=0.5     2026-10-23'   # the sample of 2026-10-23, before the grid
FY0, FY1, FX0, FX1 = 148, 6868, 176, 4784


def field():
    a = np.zeros((M.PS.PAGE[1], M.PS.PAGE[0]), np.uint8)
    a[FY0:FY1:7, FX0:FX1] = 1
    a[FY0:FY1, FX0:FX1:5] = 1
    a[FY1 - 1, FX0:FX1] = 1
    return a


def test_strip_in_the_margin():
    a = field()
    for num in ('1/15', '15/15'):
        im, col, bits, rec = M.margin_header(a, HEAD, num)
        ink = ~np.array(im)
        side = ink.copy()
        side[:, FX0:] = False
        xs = np.flatnonzero(side.any(0))
        ys = np.flatnonzero(side.any(1))
        assert xs[0] >= M.CLIP_MM * M.MM2 and xs[-1] < FX0, (xs[0], xs[-1])
        assert FY0 <= ys[0] and ys[-1] < FY1
        assert (ink[:, FX0:] == (a[:, FX0:] == 1)).all()
        assert col[1] == FY0 and col[3] == FY1
        assert (bits == ink[col[1]:col[3], col[0]:col[2]]).all() and not side[:, :col[0]].any()
        n, h = M.margin_strip(num), M.margin_strip(HEAD)
        assert not bits[n.height:FY1 - FY0 - h.height].any()           # the two strips, the white between
        assert bits[:n.height].any() and bits[-h.height:].any()
        assert 4.6 < rec['header_ink_mm'][0] and rec['header_ink_mm'][2] < 7.0, rec


def test_long_header_refused():
    try:
        M.margin_header(field(), HEAD * 3, '1/15')
    except SystemExit as e:
        assert 'do not fit' in str(e), e
    else:
        raise AssertionError('a header longer than the field was accepted')
    narrow = field()
    narrow[FY0:FY1, 120:FX0] = narrow[FY0:FY1, FX0:FX0 + FX0 - 120]  # the field starts at x 120: no margin
    try:
        M.margin_header(narrow, HEAD, '1/15')
    except SystemExit as e:
        assert 'leaves the margin' in str(e), e
    else:
        raise AssertionError('a strip column reaching the field was accepted')


def test_headed_ps():
    a = field()
    im, col, bits, _ = M.margin_header(a, HEAD, '1/15')
    page = ('%!PS-Adobe-3.0\n%%BoundingBox: 0 0 596 842\n%%Page: 1 1\ngsave\n21.120000 17.760000 translate\n'
            'IMAGE\ngrestore\nshowpage\n%%Trailer\n%%EOF\n')
    out = M.headed_ps(page, col, bits)
    head, rest = out.split('IMAGE\ngrestore\n')
    assert head == page.split('IMAGE')[0] and rest.endswith('grestore\nshowpage\n%%Trailer\n%%EOF\n')
    w, h = col[2] - col[0], col[3] - col[1]
    assert f'{w} {h} true [{w} 0 0 -{h} 0 {h}]\n' in rest and f'{col[0] * 0.12:.6f} 17.760000 translate' in rest
    hx = ''.join(rest.split('imagemask\n')[1].split('>')[0].split())
    assert bytes.fromhex(hx) == np.packbits(bits, axis=1).tobytes()


def test_sample_page_1():
    vol = os.path.join(BUILD, 'stage3', 'e2e', 'T1', 'vol', 'page000.k.npy')
    smp = os.path.join(BUILD, 'sheets', 'sample', 'stage4-p1-header-sample.png')
    if not (os.path.exists(vol) and os.path.exists(smp)):
        print('test_sample_page_1: skipped, no volume or sample on disk (the T1 volume of 2026-10-23 is no longer built)')
        return
    a, ref = np.load(vol), Image.open(smp)
    import json
    man = json.load(open(os.path.join(os.path.dirname(vol), 'manifest.json')))
    head = M.stage4_header(man, '2026-10-23', commit='2115a595')   # --commit is required since 2026-11-08
    assert head == HEAD3, head                      # the values come from the volume, not the literal
    im, _, _, _ = M.margin_header(a, SAMPLE_HEAD, '1/15', grey=True)
    assert (np.array(im) == np.array(ref)).all(), 'page 1 is not the sample'
    im, _, _, _ = M.margin_header(a, SAMPLE_HEAD, '1/15')
    assert (np.array(im) == np.array(ref.convert('1'))).all(), 'page 1, 1 bit, is not the sample PDF\'s page'


def test_header_commit_and_grid():
    man = {'dots_per_cell': 3, 'coding_id': '1i200-k-r0547-p100-v1', 'rate_id': 'r0547',
           'format_id': '1i200-k-r0547-p100-v1@35x24', 'volume': {'q_dial': 0.5}}
    assert M.stage4_end(2, 15, '2026-11-02') == '2/15   2026-11-02'
    try:
        M.stage4_header(man, '2026-11-02', 'XYZ')
    except AssertionError:
        pass
    else:
        raise AssertionError('a non-hex commit was taken')
    if not release.available():          # the checks above need no release (2026-12-02)
        pytest.skip('the release cannot be resolved from git (bootstrap/release.py): no annotated tag '
                    'release-N-export that HEAD reaches, here or in the clone')
    assert len(release.COMMIT) == 40
    assert M.stage4_header(man, '2026-11-02', release.COMMIT) == \
        ('BOOTSTRAP RELEASE ' + release.COMMIT[:8], 'STAGE 4 PAYLOAD C3-K-R0547@35x24 Q=0.5')


def test_three_parts():
    a = field()
    start, middle = HEAD3
    for k in (1, 15):
        end = M.stage4_end(k, 15, '2026-11-06')
        im, col, bits, rec = M.margin_header(a, start, end, middle=middle)
        ink = ~np.array(im)
        assert (ink[:, FX0:] == (a[:, FX0:] == 1)).all() and col[1] == FY0 and col[3] == FY1
        side = ink.copy()
        side[:, FX0:] = False
        xs = np.flatnonzero(side.any(0))
        assert xs[0] >= M.CLIP_MM * M.MM2 and xs[-1] < FX0 and xs[0] >= col[0] and xs[-1] < col[2]
        assert rec['header'] == [start, middle, end]
        rows = np.flatnonzero(bits.any(1))                             # the column's ink rows, page y - FY0
        runs = np.split(rows, np.flatnonzero(np.diff(rows) > 200) + 1)  # the three parts (gaps of > 8 mm)
        assert len(runs) == 3, [(r[0], r[-1]) for r in runs]
        top, mid, bot = runs
        assert top[0] < 40 and FY1 - FY0 - bot[-1] - 1 < 40           # the end at the top corner, the start at the bottom
        w_above, w_below = mid[0] - top[-1] - 1, bot[0] - mid[-1] - 1
        assert abs(w_above - w_below) <= 1 and rec['white_dots'] == [w_below, w_above], (w_above, w_below, rec)
        f = M.PS.pt_font('menlo', M.HEAD4_PT)
        bbs = [M.ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), t, font=f) for t in (start, middle, end)]
        frame = (min(b[1] for b in bbs), max(b[3] for b in bbs))
        assert len({M.margin_strip(t, frame).width for t in (start, middle, end)}) == 1
    try:
        M.margin_header(a, start * 3, M.stage4_end(1, 15, '2026-11-06'), middle=middle * 3)
    except SystemExit as e:
        assert 'do not fit' in str(e), e
    else:
        raise AssertionError('a three-part header longer than the field was accepted')


def test_both_columns():
    a = field()
    start, middle = HEAD3
    plain = M.margin_header(a, start, M.stage4_end(1, 15, '2026-11-06'), middle=middle)
    im, col, bits, rec = M.margin_header(a, start, M.stage4_end(1, 15, '2026-11-06'), middle=middle,
                                         closer=M.HEAD4_CLOSER, both=True)
    ink = ~np.array(im)
    assert (ink[:, FX0:FX1] == (a[:, FX0:FX1] == 1)).all()                # the field untouched
    assert col[0] == plain[1][0] + M.HEAD4_CLOSER and (bits == plain[2]).all()
    rc = rec['right_column_dots']
    assert rc == [FX0 + FX1 - col[2], FY0, FX0 + FX1 - col[0], FY1]
    assert (ink[FY0:FY1, rc[0]:rc[2]] == bits[::-1, ::-1]).all()
    side = ink.copy()
    side[:, FX0:FX1] = False
    assert (side == side[FY0 + FY1 - 1 - np.arange(side.shape[0])][:, FX0 + FX1 - 1 - np.arange(side.shape[1])]).all()
    g = rec['field_gap_dots']
    assert g[0] == g[1] == FX0 - rec['ink_x_dots'][0][1] == rec['ink_x_dots'][1][0] - FX1, rec
    assert min(rec['clip_gap_dots']) > 0
    page = ('%!PS-Adobe-3.0\n%%BoundingBox: 0 0 596 842\n%%Page: 1 1\ngsave\nIMAGE\ngrestore\nshowpage\n'
            '%%Trailer\n%%EOF\n')
    out = M.headed_ps(page, col, bits, [(rc, ink[rc[1]:rc[3], rc[0]:rc[2]])])
    assert out.count('imagemask') == 2 and out.index('IMAGE') < out.index('imagemask') < out.index('showpage')


if __name__ == '__main__':
    for t in (test_strip_in_the_margin, test_long_header_refused, test_headed_ps, test_sample_page_1,
              test_header_commit_and_grid, test_three_parts, test_both_columns):
        t()
        print(t.__name__, 'ok')
