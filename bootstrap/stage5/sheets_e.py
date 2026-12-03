"""sheets_e.py -- the stage-5 pages headed like stage 4's pages, the PDF for a
duplex print, the raw-PostScript job, and the checks (2026-11-07; the header
of stage 4 in both margins since 2026-11-08 night, card 10 of
PIPELINE-REVIEW-2026-11-08.md).

    PYTHONPATH=src:. env/bin/python bootstrap/stage5/sheets_e.py VOLDIR --out DIR --date D [--commit C]

VOLDIR is holo generate's volume (manifest.json, pageNNN.ps, pageNNN_gt.npy)
of a colour row on the rgb route (three imagemasks a page, one per toner)
or, since 2026-11-08, of a K row (one imagemask a page, K; its GT one plane,
field_ink).  Every page gets stage 4's header (the owner, 2026-11-08
evening: "yes, should be the same everywhere"), made by
bootstrap/stage1/make_sheets_v2.py's margin_header with stage 4's arguments
(middle, closer=HEAD4_CLOSER, both): three parts on one baseline in the
left margin, turned to read bottom to top, 'BOOTSTRAP RELEASE <commit[:8]>'
from the field's foot, 'STAGE 5 PAYLOAD <ROW> Q=<q>' centred by ink in the
white between, '<k>/<N>   <date>' ending at the field's head, the column 3
dots nearer the field than centred between the M281's clip line (CLIP_MM)
and the field's first ink column, and the same column turned 180 degrees
about the field's centre in the right margin (the sheet review of
2026-11-06, item 8); refused when it does not fit.  The words are
print_sheets.WORDS['header_stage5'] (pinned; header_parts and the end),
since 2026-11-09 an entry of its own, the words the stage-5 pages print;
until then they were header_stage4's with 'STAGE 4' read 'STAGE 5', the
same text.  The row is
c<cell dots>-<family>-<rate>@<grid> in capitals, q the manifest's q_dial.
Until 2026-11-08 night the pages carried the one-line header from before
that review in the left column only, 'BOOTSTRAP     RELEASE <commit[:8]> -
STAGE 5 PAYLOAD <ROW> Q=<q>     <date>' at the field's foot and 'k/N' at
its head (the jobs of build/sheets-run4/stage5/ and every stage-5 print
until then); stage5/header_diff.py compares an old job's page with a new
one.  Each column is one more imagemask, '0 0 0 1 setcmykcolor', put before
showpage; the page's own masks (three toners, or K) are not touched
(asserted by text).  --commit defaults to the release commit, since
2026-12-02 read from git when the run starts (bootstrap/release.py, through
corpus.COMMIT; the default was read when the flags were declared until
then).  Writes into DIR:

  ps/pageNNN.ps     the headed pages, one job each (scripts/print_plane.sh or lpr -o raw)
  print.pdf         the pages in order through ghostscript's pdfwrite, for a duplex print from a viewer;
                    since 2026-11-08 through bootstrap/gs.py's pdfwrite, which sets GS_OPTIONS
                    '-dOmitInfoDate -dOmitID -dOmitXMP' itself, so this script run alone writes the
                    same print.pdf as under rebuild_v2.py (until then only a caller's GS_OPTIONS did)
  print-duplex.ps   one job of every page with /Duplex true in its setpagedevice (untested on the printer)
  preview-pN.png    40 dpi
  sheets.json       every number: the header, the ink boxes, the shas, the ghostscript checks; 'header'
                    is page 1's three parts joined by ' | ' since 2026-11-08 night (the one line before),
                    each page record's 'header' its three parts with margin_header's record beside them
  sheets.prov.json  since 2026-11-08 (card 12 of PIPELINE-REVIEW-2026-11-08.md): bootstrap/prov.py's
                    record beside sheets.json (the volume's files by sha256, HEAD, the checks)

The checks: the volume's page blank in both margin columns, by its GT
(margin_header) and by its render; each headed page rendered by ghostscript
at 600 dpi (RGB) differs from the volume's page only inside the two
columns, and there exactly where the columns have ink, in black (header ink
and field ink told apart by position, as a K row's are the same colour);
each page of print.pdf rendered at 600 dpi equals the headed page's render
pixel for pixel.  A failure of the first two stops the run (an assert);
since 2026-11-08 a print.pdf page that is not pixel-exact, or a page count
that is not the volume's, makes the script exit 1 after sheets.json is
written (PIPELINE-REVIEW-2026-11-08.md finding S7; it exited 0 before, with
the count in sheets.json's gs_check only).
"""
import hashlib
import json
import os
import re
import shutil
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap', 'stage1'))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap'))
sys.path.insert(0, HERE)
import make_sheets_v2 as MS   # noqa: E402  margin_header, HEAD4_CLOSER, CLIP_MM, MM2 (and PS, print_sheets)
import corpus                 # noqa: E402
import cli                    # noqa: E402  (bootstrap/cli.py, 2026-11-08)
import gs as GH               # noqa: E402  (bootstrap/gs.py: GS, render, pdfwrite with GS_OPTIONS; 2026-11-08)
import prov                   # noqa: E402  (bootstrap/prov.py, 2026-11-08: sheets.prov.json beside sheets.json)

DPI = 600
PT = 72 / DPI


def flags():
    p = cli.parser(__doc__)
    p.add_argument('vol', metavar='VOLDIR', help="holo generate's volume")
    p.add_argument('--out', metavar='DIR', help="default VOLDIR + '-sheets'")
    p.add_argument('--date', metavar='D', default=time.strftime('%Y-%m-%d'), help='default today, %(default)s')
    p.add_argument('--commit', metavar='C', help='default the release commit (bootstrap/release.py, from git since '
                                               '2026-12-02)')
    return p


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def header_parts(man, date, commit):
    """The header's start and middle (make_sheets_v2.stage4_header's form,
    since 2026-11-08 night): print_sheets.WORDS['header_stage5']'s start
    with commit[:8] (since 2026-11-09; until then header_stage4's, its
    middle with 'STAGE 4' read 'STAGE 5'), its middle with the row
    'C<cell dots>-<FAMILY>-<RATE>@<grid>' (the coding id's family and rate
    parts, as this script named the row before) and q the manifest's
    q_dial; the end, page by page, is end_part (header_stage5's end, since
    2026-11-09; make_sheets_v2.stage4_end, the same words, until then).  Until then
    header_text gave the one line 'BOOTSTRAP     RELEASE <commit[:8]> -
    STAGE 5 PAYLOAD <row> Q=<q>     <date>'."""
    assert re.fullmatch(r'[0-9a-f]{8,40}', commit), commit
    start, middle, _ = MS.PS.WORDS['header_stage5']   # its own entry since 2026-11-09 (pinned, WORDS_PIN)
    parts = man['coding_id'].split('-')          # 1i300-cmy-r0850-p120-v1
    grid = man['format_id'].split('@', 1)[1]
    row = f"c{man['dots_per_cell']}-{parts[1]}-{parts[2]}".upper() + f"@{grid}"
    return start.format(commit=commit[:8]), middle.format(row=row, q=man['volume']['q_dial'])


def end_part(page, pages, date):
    """The header's end on page page of pages: print_sheets.WORDS['header_stage5']'s
    end (since 2026-11-09; make_sheets_v2.stage4_end, header_stage4's same words, until then)."""
    return MS.PS.WORDS['header_stage5'][2].format(page=page, pages=pages, date=date)


def field_ink(vol, pg):
    """The page's ink (any toner) as a bool array of the field, from the GT: a
    colour row's (plane, y, packed_x), as its gt_axis_order says; a K row's
    (y, packed_x), one plane, its page records without an axis order (since
    2026-11-08)."""
    g = np.load(os.path.join(vol, pg['gt']))
    assert list(g.shape) == pg['gt_packed_shape'], pg['page']
    assert hashlib.sha256(g.tobytes()).hexdigest() == pg['gt_sha256'], pg['page']
    if g.ndim == 2:                                                   # K: one plane
        assert 'gt_axis_order' not in pg and 'gt_plane_order' not in pg, pg['page']
        g = g[None]
    else:
        assert pg['gt_axis_order'] == ['plane', 'y', 'packed_x'], pg['page']
    bits = np.unpackbits(g, axis=2, bitorder=pg['gt_bitorder'])      # plane, y, x
    return bits.any(0).astype(bool)


def columns(man, pg, start, middle, end, page_wh):
    """The two header columns of the page by make_sheets_v2.margin_header
    (stage 4's call: middle, closer=HEAD4_CLOSER, both; since 2026-11-08
    night) on the page's field ink placed at the manifest's origin ->
    ([(column box, column bits)] left then right, record).  margin_header
    asserts the field blank in both columns and refuses a header that does
    not fit; its glyph list (print_vector's input) is not kept.  Until then
    strips() placed the one-line header and the number in the left column
    only."""
    oy, ox = man['origin_dots_yx']
    f = field_ink(os.path.dirname(pg['_ps']), pg)
    pw, ph = page_wh
    a = np.zeros((ph, pw), np.uint8)
    a[oy:oy + f.shape[0], ox:ox + f.shape[1]] = f
    rows, cols = np.flatnonzero(f.any(1)), np.flatnonzero(f.any(0))
    fx0, fy0, fx1, fy1 = ox + int(cols[0]), oy + int(rows[0]), ox + int(cols[-1]) + 1, oy + int(rows[-1]) + 1
    im, col, bits, rec = MS.margin_header(a, start, end, middle=middle, closer=MS.HEAD4_CLOSER, both=True)
    rec.pop('glyphs')
    rc = tuple(rec['right_column_dots'])
    right = ~np.array(im)[rc[1]:rc[3], rc[0]:rc[2]]
    assert (right == bits[::-1, ::-1]).all(), 'the right column is not the left one turned'
    assert rec['field_x_dots'] == [fx0, fx1] and rec['column_dots'][1:4:2] == [fy0, fy1], rec
    clip = MS.CLIP_MM * MS.MM2
    rec.update(field_dots=[fx0, fy0, fx1, fy1], clip_mm=MS.CLIP_MM, margin_free_mm=round((fx0 - clip) / MS.MM2, 2))
    return [(tuple(col), bits), (rc, right)], rec


def headed(txt, cols, page_h_dots):
    """The page's PostScript with each (column, bits) of cols as one more
    imagemask in K before showpage (two since 2026-11-08 night)."""
    assert txt.count('\nshowpage\n') == 1, 'one showpage expected'
    masks = ''
    for (x0, y0, x1, y1), bits in cols:
        w, h = x1 - x0, y1 - y0
        assert bits.shape == (h, w), (bits.shape, w, h)
        hx = np.packbits(bits, axis=1).tobytes().hex()
        masks += (f'gsave\n{x0 * PT:.6f} {(page_h_dots - y1) * PT:.6f} translate\n{w * PT:.6f} {h * PT:.6f} scale\n'
                  f'0.000 0.000 0.000 1.000 setcmykcolor\n{w} {h} true [{w} 0 0 -{h} 0 {h}]\n'
                  'currentfile /ASCIIHexDecode filter imagemask\n'
                  + ''.join(hx[i:i + 128] + '\n' for i in range(0, len(hx), 128)) + '>\ngrestore\n')
    out = txt.replace('\nshowpage\n', '\n' + masks + 'showpage\n')
    assert out.replace(masks, '') == txt, 'the toner masks changed'
    return out


def render(ps_or_pdf, dpi, page=None):
    """ghostscript -> RGB uint8 array (one page): ppmraw, -dUseFastColor=true
    (gs.render, the P6 read by gs.pnm)."""
    a = GH.pnm(GH.render(ps_or_pdf, dpi, 'ppmraw', first=page, last=page, options=('-dUseFastColor=true',)))
    assert a.ndim == 3, a.shape
    return a


def write_prov(path, res, vol, man):
    """sheets.prov.json beside sheets.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from sheets.json's
    values: the volume's manifest and each page's PostScript by the sha256
    checked before the page was headed; the checks (the render check of
    every page, asserted; print.pdf's pages pixel-exact, and its page
    count)."""
    ins = [prov.entry(os.path.join(vol, 'manifest.json'), role="the volume's manifest")]
    ins += [prov.entry(os.path.join(vol, pg['ps']), pg['ps_sha256'], role=f"page {pg['page']}") for pg in man['pages']]
    g = res['gs_check']
    checks = [prov.check('each headed page differs from the volume\'s only by the two header columns, in black, at %d dpi' % DPI,
                         True, len(res['page_records'])),
              prov.check("print.pdf's pages pixel-exact against the headed PostScript at %d dpi" % g['dpi'],
                         g['pdf_pages_pixel_exact_against_headed_ps'] == g['of'],
                         f"{g['pdf_pages_pixel_exact_against_headed_ps']} of {g['of']}"),
              prov.check("print.pdf's page count is the volume's", res['pdf_pages'] == res['pages'], res['pdf_pages'])]
    return prov.write(path, os.path.abspath(__file__), ins, checks)


def main():
    t0 = time.time()
    opts = cli.parse(flags())
    vol = os.path.abspath(opts.vol)
    out = os.path.abspath(opts.out if opts.out is not None else vol.rstrip('/') + '-sheets')
    date = opts.date
    commit = opts.commit or corpus.COMMIT       # since 2026-12-02: from git; ReleaseError stops the run
    assert GH.GS, 'ghostscript (gs) is needed'
    man = json.load(open(os.path.join(vol, 'manifest.json')))
    assert man['volume']['n_pages'] == len(man['pages'])
    pw, ph = man['page_dots_xy']
    start, middle = header_parts(man, date, commit)
    psd = os.path.join(out, 'ps')
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(psd)
    pages, texts, head = [], [], None
    for pg in man['pages']:
        k = pg['page']
        ps = os.path.join(vol, pg['ps'])
        assert sha(ps) == pg['ps_sha256'], k
        pg['_ps'] = ps
        end = end_part(k + 1, len(man['pages']), date)
        cols, rec = columns(man, pg, start, middle, end, (pw, ph))
        if head is None:
            head = ' | '.join(rec['header'])
        txt = open(ps, encoding='ascii').read()
        new = headed(txt, cols, ph)
        p = os.path.join(psd, pg['ps'])
        open(p, 'w', encoding='ascii').write(new)
        texts.append(new)
        # the render check: only the two columns differ, and there exactly where they have ink, in black
        a, b = render(ps, DPI), render(p, DPI)
        assert a.shape == b.shape == (ph, pw, 3), (a.shape, pw, ph)
        diff = (a != b).any(2)
        m = np.zeros(diff.shape, bool)
        # header ink and field ink told apart by position, not colour (a K row's header and field are both K):
        # the volume's page has no ink in either column, so all ink there is the header's
        for (x0, y0, x1, y1), bits in cols:
            assert (a[y0:y1, x0:x1] == 255).all(), f'page {k}: the field has ink in the column x {x0}..{x1}'
            assert (diff[y0:y1, x0:x1] == bits).all(), f'page {k}: the render inside the column x {x0}..{x1} is not the header'
            assert (b[y0:y1, x0:x1][bits] == 0).all(), f'page {k}: the header is not black'
            m[y0:y1, x0:x1] = True
        assert not diff[~m].any(), f'page {k}: the render differs outside the two columns'
        rec.update(page=k, ps=pg['ps'], ps_sha256=pg['ps_sha256'], headed_ps=os.path.relpath(p, ROOT), headed_ps_sha256=sha(p),
                   headed_ps_bytes=os.path.getsize(p),
                   render_check='only the two columns differ, exactly by the header, in black')
        pages.append(rec)
        print(f"page {k + 1}/{len(man['pages'])}: header {rec['header_ink_mm']} mm, columns {rec['column_dots']} "
              f"{rec['right_column_dots']} dots, margin free {rec['margin_free_mm']} mm, {time.time() - t0:.0f} s", flush=True)
    # the PDF: every headed page in order, images lossless (gs.LOSSLESS), no date and no ID (gs.GS_OPTIONS)
    pdf = os.path.join(out, 'print.pdf')
    files = [os.path.join(psd, pg['ps']) for pg in man['pages']]
    GH.pdfwrite(files, pdf)
    npdf = GH.page_count(pdf)
    g_pdf = 0
    for i, pg in enumerate(man['pages']):
        a = render(files[i], DPI)
        b = render(pdf, DPI, page=i + 1)
        if a.shape == b.shape and (a == b).all():
            g_pdf += 1
        else:
            print(f'print.pdf page {i + 1}: NOT pixel-exact against the headed PostScript', flush=True)
    # the one duplex job: every page, /Duplex true
    dup = os.path.join(out, 'print-duplex.ps')
    body = []
    for i, t in enumerate(texts):
        t = t.replace('/Duplex false', '/Duplex true')
        assert t.count('/Duplex true') == 1, i
        head_end = t.index('%%EndComments\n') + len('%%EndComments\n')
        page = t[head_end:].replace('%%Page: 1 1', f'%%Page: {i + 1} {i + 1}')
        if i == 0:
            body.append(t[:head_end].replace('%%Pages: 1', f'%%Pages: {len(texts)}'))
        body.append(page)
    open(dup, 'w', encoding='ascii').write(''.join(body))
    previews = []
    for i in range(len(files)):
        im = Image.fromarray(render(pdf, 40, page=i + 1))
        p = os.path.join(out, f'preview-p{i + 1}.png')
        im.save(p)
        previews.append(os.path.relpath(p, ROOT))
    res = {'vol': os.path.relpath(vol, ROOT), 'format_id': man['format_id'], 'paper': man['paper'], 'printer_id': man['printer_id'],
           'commit': commit, 'date': date, 'header': head, 'q': man['volume']['q_dial'], 'pages': len(man['pages']),
           'payload_bytes': man['payload'].get('length') or man['payload'].get('bytes'), 'payload_sha256': man['payload']['sha256'],
           'pdf': os.path.relpath(pdf, ROOT), 'pdf_sha256': sha(pdf), 'pdf_bytes': os.path.getsize(pdf), 'pdf_pages': npdf,
           'gs_check': {'pdf_pages_pixel_exact_against_headed_ps': g_pdf, 'of': len(files), 'dpi': DPI},
           'duplex_ps': os.path.relpath(dup, ROOT), 'duplex_ps_sha256': sha(dup), 'duplex_ps_bytes': os.path.getsize(dup),
           'duplex_ps_note': 'one job, /Duplex true /Tumble false in every setpagedevice; not tested on the printer',
           'page_records': pages, 'previews': previews, 'gs': GH.version(),
           'wall_s': round(time.time() - t0, 1)}
    with open(os.path.join(out, 'sheets.json'), 'w') as f:
        json.dump(res, f, indent=1)
    write_prov(os.path.join(out, 'sheets.json'), res, vol, man)   # since 2026-11-08 (card 12): additive
    print(json.dumps({k: v for k, v in res.items() if k not in ('page_records', 'previews')}, indent=1))
    # a page that is not exact fails the run (2026-11-08, PIPELINE-REVIEW-2026-11-08.md S7: it exited 0 before)
    if npdf != len(files) or g_pdf != len(files):
        sys.exit(f'sheets_e.py: print.pdf has {npdf} pages, {g_pdf} of {len(files)} pixel-exact against the headed '
                 'PostScript at %d dpi; not a print job (sheets.json records it)' % DPI)


if __name__ == '__main__':
    main()
