"""make_sheets_v2.py -- the sheets of the bootstrap chain, stages 1-4, as PDF:
build/sheets/make_sheets.py (the interim set of 2026-10-23) with its inputs
and outputs explicit, for the chain as the tree holds it (since 2026-11-08
the all-out run; first for the candidate print of record v2, the convergence
of ruling 60, CONVERGENCE-2026-10-23.md) and bootstrap/rebuild_v2.py.

Inputs:
  --s1 DIR   a stage-1 chain build with c.py as the content (stage1/chain_v2.py
             make, both cases, plus its R2 pages: chain_v2.py pages): DIR/upper/
             {a.py, codes.txt, data.txt, build.json, r2/page_p*.pbm + .json}
             and DIR/lower/{sizes.txt, build.json}; since 2026-11-08 both
             case folders are checked first with bootstrap/paths.fresh, the
             pages included (build.json's files_sha256 against the files,
             pages.json's b.py and bundle shas against b.py and build.json);
  --vol DIR  the stage-4 volume, build/stage4/sheets/vol (stage4/sheets_d.py:
             2 pages of 1i200-k-r0547-p100-v1@35x24, C3-K-R0547@35x24 in the
             header; stage3/e2e_c.py has built no volume since 2026-11-03):
             page0NN.k.npy, .ps, _gt.npy, manifest.json, each page checked
             against its imagemask and the manifest's shas;
  --commit SHA  the release in the stage-4 header, 8 to 40 hex; default
             bootstrap/release.json's since 2026-11-08 evening (from 2026-11-03
             to then required, stage3/e2e_c.py having named no T1_COMMIT);
             since 2026-12-02 the release commit bootstrap/release.py reads
             from git when the run starts (no flag and no release: the run
             stops with release.py's message);
  --c-py, --reader, --template, --frozen-dir: the texts whose shas the
             manifest records;
  --qr DIR   the QR codes (qr-a.pbm, qr-d.pbm and their qr.json, made by
             stage1/qr/make_qr.py), default stage1/qr/; since 2026-11-08
             night (card 13 of PIPELINE-REVIEW-2026-11-08.md), so
             bootstrap/rebuild_v2.py reads the codes it made from its own
             chain build (OUT/qr/); print_sheets.py refuses codes made from
             another a.py or data.txt;
  --out DIR  where the PDFs, previews and MANIFEST.txt go;
  --date     the identity lines' date, required since 2026-11-08 evening (as
             rebuild_v2.py's; until then default 2026-10-23);
  --approve-words  since 2026-11-08 evening (card 14 of
             PIPELINE-REVIEW-2026-11-08.md): the sheet words (every header,
             caption and instruction string, print_sheets.WORDS, the stage-4
             header's three parts among them) are pinned by their sha256 and
             its day (print_sheets.WORDS_PIN); a build whose words differ
             stops before it writes anything, unless this flag is given,
             which lets the build go on with the words as they are and
             prints on stderr, at the check and again at the end of the
             run, the exact WORDS_PIN line to put into print_sheets.py by
             hand; it never writes the source (since the same evening;
             first it re-pinned that line in place).  The numbers in the words (a.py's lines, the data
             lines, the last prompt, the alphabet's line, the blocks needed)
             are derived from the build (print_sheets.numbers).
Stages 1 and 2 (ruling 34: stage 1 = a.py, stage 2 = the data sheet): leaf 3
(the listing, Menlo) and leaf 4 (the data, Andale Mono) are still set by
stage1/leaves.py's run() (its BUILD pointed at --s1) into DIR/upper/
(leaf3.txt and leaf4.txt, which print_sheets.py reads), as before; they are
not part of the print.  leaves.pdf is not written there since 2026-11-09
(card 25 of PIPELINE-REVIEW-2026-11-08.md: run(..., pdf=False)) and is not
part of the print set; stage1/leaves.py run alone still writes it, a
reading aid.
Stage 4: the holo K pages (the archive sheets; the volume manifest's count,
2 since 2026-11-03), each with its HEADER in the left margin (the owner's
ruling of 2026-10-23, after the printed sample),
the bitmap not shifted: HEAD4_PT Menlo, turned to read bottom to top, centred
in the white between the M281's print clip CLIP_MM (e028) and the field's
first ink column (text 4.7-7.0 mm from the left edge); since the owner's
sheet review of 2026-11-06 in three parts on one baseline, "so it survives
potential punch holes": 'BOOTSTRAP RELEASE <commit>' starts at the field's
bottom edge, 'STAGE 4 PAYLOAD <row> Q=<q>' centred by ink in the white
between, 'n/N   <date>' ends at the field's top edge (the commit given by
--commit, which is required; the row as its display id with
the grid since 2026-11-02, and q the volume manifest's); before, the one
line 'BOOTSTRAP     RELEASE <commit> - STAGE 4 PAYLOAD <row> Q=<q>     <date>'
from the bottom edge and n/N ending at the top edge
(the manifest's boxes give y from the page's top edge, as the images do).
Since the owner's ruling on the review's item 8 (the same evening) the
column stands HEAD4_CLOSER = 3 dots nearer the field (its ink 8 dots from
the field's), and the same column turned 180 degrees about the field's
centre heads the right margin, so the page reads the same upside down.
The strips are drawn in grey and made 1 bit by Pillow's convert('1'), the
lead's sample of 2026-10-23 reproduced pixel for pixel (before the grid was
added to the header); the headed PostScript of the same pages, OUT/stage4-ps/page0NN.ps, is holo's page0NN.ps with the
margin column as a second imagemask before showpage, rendered back by
ghostscript equal to the PDF's page.  Every 1-bit page is checked by
rendering the PDF back with ghostscript at 600 dpi.
The FOR-PRINT PDF (ruling 62), print-DATE.pdf, the file to print: the stage
1-3 sheets of stage1/print_sheets.py (headers at the top, the cross-placed
QR codes read from --qr, the instructions; the R2 pages without a
caption), then the stage-4 pages appended unchanged (their image streams
byte-equal to the same pages written alone, checked); previews
preview-print-01..05.png (the four stage 1-3 sheets and the first stage-4
page, a third of 600 dpi).
THE READING COPY, chain-DATE.pdf (since 2026-11-08): the print's own pages,
print-DATE.pdf rendered by ghostscript at 600 dpi and each 2x2 block of
dots averaged to one 300 dpi grey pixel (an exact 2:1 box filter), 8-bit
DeviceGray, Flate-compressed, no date and no file ID in the file
(reading_copy, write_grey_pdf); it shows what the print shows and is never
printed.  Its checks: the copy rendered by ghostscript at 300 dpi equals
the box filter pixel for pixel; against the print rendered at 300 dpi,
every pixel the print inks is inked in the copy.  Until 2026-11-08
chain-DATE.pdf concatenated three viewing PDFs (stages1-2-listing-data-upper.pdf,
the leaves at 300 dpi with an identity line; stage3-r2-pages.pdf, the R2
pages with a caption below the grid; stage4-archive-pages.pdf), whose
headers, footers and bitmap places were not the print's; since then those
three PDFs and their previews preview-01..NN.png are not made (no code read
them; the records quote their shas from earlier runs).
Since 2026-11-08 every page of print-DATE.pdf is 1 bit (sheets 1 and 2,
until then a grey render stored as JPEG, are made 1 bit at 128 by
print_sheets.one_bit), so the ghostscript check covers all six.
THE COMPACT PRINT, print-DATE-vector.pdf (since 2026-11-08,
stage1/print_vector.py): the same pages as vector text in the print's faces
at the glyph positions the bitmap print got, the QR codes, R2 grids and
stage-4 fields as image masks of whole cells, through ghostscript's
pdfwrite; each page rendered at 600 dpi checked against the bitmap print's
(the masks pixel-identical, the glyphs' ink boxes to print_vector.TOL_DOTS);
print-DATE.pdf stays the file of record.
The two system faces (Menlo, Andale Mono; macOS's,
not redistributable, no copy in the tree) are recorded in MANIFEST.txt by path
and sha256; one that differs from FONT_SHA256 or is missing gives a WARNING
line there and on stderr, never a failure.
MANIFEST.txt's opening (since 2026-11-08, card 12 of
PIPELINE-REVIEW-2026-11-08.md, finding R4): run alone, the lines before
'print-DATE.pdf is the file to print' name this script, --s1 and --vol;
bootstrap/rebuild_v2.py replaces them with the paragraph it writes from the
prov records it folds into OUT/prov/.  Until then they named the convergence
of 2026-10-23 and 'stages 1-4, ruling 34', and a line said 'Built by
bootstrap/rebuild_v2.py' also when this script ran alone.

  python bootstrap/stage1/make_sheets_v2.py --s1 DIR --vol DIR --out DIR --date D [--commit SHA] [--c-py P] [--reader P] [--template P] [--frozen-dir D] [--qr DIR] [--approve-words]
"""
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import zlib

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BOOT, 'stage1'))
sys.path.insert(0, os.path.join(BOOT, 'pages'))
sys.path.insert(0, BOOT)
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import release  # noqa: E402  (bootstrap/release.py: the release id for --commit's default, 2026-11-08 evening; from git since 2026-12-02)
import gs as GH  # noqa: E402  (bootstrap/gs.py, 2026-11-08: GS, GS_OPTIONS, render, pdfwrite)
import paths  # noqa: E402  (bootstrap/paths.py, 2026-11-08: fresh, the chain build's check)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: shown, the paths of MANIFEST.txt's opening)
import leaves  # noqa: E402
import print_sheets as PS  # noqa: E402
import print_vector as PV  # noqa: E402
import render_pdf as RP  # noqa: E402
from PIL import PdfParser  # noqa: E402

CASE = 'upper'
DPI2 = 600
MM2 = DPI2 / 25.4
READ_DPI = 300                           # the reading copy, chain-DATE.pdf: 2:1 of DPI2
CLIP_MM = 4.2                            # the M281's print clip, all edges (e028)
HEAD4_PT = 7                             # the stage-4 header, Menlo
HEAD4_CLOSER = 3                         # dots the header columns stand closer to the field than centred in
                                         # the margin (one preview pixel; the owner, 2026-11-06, item 8)
# The faces of the print of record, measured on machine 1 2026-10-23 (macOS 26.7.1).
FONT_SHA256 = {'/System/Library/Fonts/Menlo.ttc':
               'dc256e0b39c2a6fec947129d421fef41b8b429f58f9b6e5d1b148c87f775c1f6',
               '/System/Library/Fonts/Supplemental/Andale Mono.ttf':
               'ca436a8f07f6699107542ebe19dcc9478f12aa666927699e9fa10115e7d2ee95'}


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def font_lines():
    """One 'fonts:' line per face (the source render_pdf.use_face takes: the
    face's path, or Menlo in its place), and a WARNING line, also on stderr,
    when that file is not the print of record's."""
    lines = []
    draws = {'menlo': 'sheets 1-4 (the listing, the code blocks, the R2 headers) and the stage-4 headers',
             'andale': 'sheet 2 (the data sheet)'}
    for face in ('menlo', 'andale'):
        want = RP.FACES[face][0]
        src = RP.use_face(face)
        got = sha(src) if src and os.path.isfile(src) else 'missing'
        lines.append(f'fonts: {face}: {src}, sha256 {got}')
        if src != want or got != FONT_SHA256[want]:
            w = (f'WARNING: font {face}: {src} {got[:16]}, the print of record\'s {want} '
                 f'{FONT_SHA256[want][:16]}...: {draws[face]} not pixel-identical to the print of record')
            print(w, file=sys.stderr)
            lines.append(w)
    return lines


def _g4_strip_only(save):
    """Pillow's PDF writer stores a 1-bit page as its group-4 TIFF minus the
    8-byte header (PdfImagePlugin._write_image: stream = tiff[8:]), so the
    stream carries libtiff's IFD after the G4 data, and that IFD holds a byte
    libtiff leaves uninitialised: the interim build's stage-3 PDF changed sha
    from run to run at equal pixels.  Here the TIFF Pillow writes for the PDF
    is cut to 8 bytes + the one strip (StripOffsets / StripByteCounts), so the
    stream is the G4 data alone: deterministic, the same pixels."""
    def wrapped(self, fp, format=None, **kw):
        if format == 'TIFF' and kw.get('compression') == 'group4' and isinstance(fp, io.BytesIO):
            t = io.BytesIO()
            save(self, t, format, **kw)
            raw = t.getvalue()
            tif = Image.open(io.BytesIO(raw))
            (off,), (cnt,) = tif.tag_v2[273], tif.tag_v2[279]
            fp.write(b'\0' * 8 + raw[off:off + cnt])
            return None
        return save(self, fp, format, **kw)
    return wrapped


def save_pdf(path, pages, dpi):
    save = Image.Image.save
    Image.Image.save = _g4_strip_only(save)
    try:
        pages[0].save(path, save_all=True, append_images=pages[1:], resolution=dpi,
                      creationDate='', modDate='')
    finally:
        Image.Image.save = save


def stage4_header(man, date, commit=None):
    """The header of the stage-4 pages, its parts as they stand along the
    margin (the owner's sheet review of 2026-11-06: "page number and then
    date right aligned, bootstrap release hex left aligned, and the rest in
    the middle, so it survives potential punch holes"): the start 'BOOTSTRAP
    RELEASE <hex>', the first 8 hex of commit, which is required (until
    2026-11-03 it fell back to stage3/e2e_c.py's T1_COMMIT, which is gone);
    the middle 'STAGE 4 PAYLOAD <row>
    Q=<q>', the row as its display id in capitals with the tile grid
    (c<cell dots>-<family>-<rate>@<grid> of the manifest's coding and
    format_id; since 2026-11-02 a spelling the receiver's resolver accepts),
    q the source fraction (holo generate --source-fraction, the manifest's
    q_dial); the end, page by page, stage4_end, carries the date (date is
    not used here since the review; the signature is kept).
    -> (start, middle)
    Until the review one line 'BOOTSTRAP     RELEASE <hex> - STAGE 4 PAYLOAD
    <row> Q=<q>     <date>' from the field's bottom corner and 'n/N' ending
    at its top corner."""
    assert commit is not None, ('no commit given: stage3/e2e_c.py names no T1_COMMIT since 2026-11-03, '
                                'so the release must be passed (make_sheets_v2.py --commit SHA)')
    assert re.fullmatch(r'[0-9a-f]{8,40}', commit), commit
    grid = man['format_id'].split('@', 1)[1]
    row = f"c{man['dots_per_cell']}-{man['coding_id'].split('-')[1]}-{man['rate_id']}".upper() + f"@{grid}"
    start, middle, _ = PS.WORDS['header_stage4']     # the words since 2026-11-08 evening (print_sheets.WORDS, pinned)
    return start.format(commit=commit[:8]), middle.format(row=row, q=man['volume']['q_dial'])


def stage4_end(page, pages, date):
    """The end of a stage-4 page's header: the page number, then the date
    (the spacing of the R2 sheets' 'p/n   date'; the words
    print_sheets.WORDS' since 2026-11-08 evening)."""
    return PS.WORDS['header_stage4'][2].format(page=page, pages=pages, date=date)


def margin_strip(text, frame=None):
    """text in HEAD4_PT Menlo (print_sheets.pt_font: render_pdf's face), drawn
    grey at its textbbox offsets with 1 px of white around, turned to read
    bottom to top.  frame: the (top, bottom) of the text box the strip spans
    across its reading direction (the parts of one header share it, so
    their baselines line up); default the text's own."""
    f, (x, y), (w, h) = strip_geometry(text, frame)
    im = Image.new('L', (w, h), 255)
    ImageDraw.Draw(im).text((x, y), text, font=f, fill=0)
    return im.rotate(90, expand=True)


def strip_geometry(text, frame=None):
    """margin_strip's font, the text's origin (Pillow's 'la' anchor) and the
    strip's size, both before the turn."""
    f = PS.pt_font('menlo', HEAD4_PT)
    bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), text, font=f)
    top, bottom = (bb[1], bb[3]) if frame is None else frame
    return f, (1 - bb[0], 1 - top), (bb[2] - bb[0] + 2, bottom - top + 2)


def strip_glyphs(text, frame, at):
    """The glyphs of margin_strip(text, frame) pasted with its top left
    corner at the dot at (x, y), by print_sheets.glyph_run (since
    2026-11-08, for print_vector): the turn by 90 degrees takes the strip's
    (u, v) to (v, width - u), so the baseline runs up the page and each
    glyph's top faces the page's left edge."""
    f, (x, y), (w, _) = strip_geometry(text, frame)
    u, v = x, y + f.getmetrics()[0]
    return PS.glyph_run(text, at[0] + v, at[1] + w - u, f, 1, m=(0.0, -1.0, -1.0, 0.0))


def margin_header(a, header, number, grey=False, middle=None, closer=0, both=False):
    """The stage-4 page a (1 = ink) with its header in the left margin,
    reading bottom to top: header from the field's bottom corner (its strip
    ends at the field's last ink row + 1), number ending at its top corner
    (its strip starts at the first); x0 centres the header's strip between
    CLIP_MM and the field's first ink column, closer dots nearer the field.
    middle (the owner's sheet review of 2026-11-06): a third part centred in
    the white between the two, by ink, the two whites equal to a dot, the
    three strips on one baseline (margin_strip's shared frame); without it
    the page is headed as before the review (the lead's sample of
    2026-10-23).  both (the owner's ruling on the review's item 8, the same
    evening): the left column copied into the right margin turned 180
    degrees about the field's centre, so the page reads the same upside
    down.  -> (the page, 1 bit (grey: L), the left column (x0, y0, x1, y1)
    the strips lie in, its bits (1 = ink), record: with both, the right
    column and the gaps between the columns' ink, the field and the clip
    lines; since 2026-11-08 'glyphs', every strip's glyphs on the page,
    strip_glyphs, the right column's turned with it); refused when the
    strips meet, reach a clip line or the field."""
    rows, cols = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    fy0, fy1, fx0, fx1 = int(rows[0]), int(rows[-1]) + 1, int(cols[0]), int(cols[-1]) + 1
    clip = CLIP_MM * MM2
    texts = (header, number) if middle is None else (header, middle, number)
    frame = None
    if middle is not None:
        f = PS.pt_font('menlo', HEAD4_PT)
        bbs = [ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), t, font=f) for t in texts]
        frame = (min(b[1] for b in bbs), max(b[3] for b in bbs))
    strips = [margin_strip(t, frame) for t in texts]
    h, n = strips[0], strips[-1]
    x0 = round((clip + fx0) / 2 - h.width / 2) + closer
    hb = (x0, fy1 - h.height, x0 + h.width, fy1)
    nb = (x0, fy0, x0 + n.width, fy0 + n.height)
    if nb[3] > hb[1]:
        raise SystemExit(f'stage-4 header: {header!r} and {number!r} take {h.height} + {n.height} dots, the field '
                         f'is {fy1 - fy0} dots tall: they do not fit beside it')
    col = (x0, fy0, x0 + max(s.width for s in strips), fy1)
    if x0 < clip or col[2] > fx0:
        raise SystemExit(f'stage-4 header: the strip column x {x0}..{col[2]} dots leaves the margin between the '
                         f'clip line ({clip:.1f}) and the field ({fx0})')
    im = Image.fromarray(np.where(a == 1, 0, 255).astype(np.uint8))
    if not grey:
        im = im.convert('1')
        strips = [s.convert('1') for s in strips]
        h, n = strips[0], strips[-1]

    def strip_rows(s):                    # the strip's first and last + 1 rows of ink
        ys = np.flatnonzero((np.array(s) < 128 if grey else ~np.array(s)).any(1))
        return int(ys[0]), int(ys[-1]) + 1
    boxes = [hb, nb]
    if middle is not None:
        m = strips[1]
        top, bottom = nb[1] + strip_rows(n)[1], hb[1] + strip_rows(strips[0])[0]
        m0, m1 = strip_rows(m)
        white = bottom - top - (m1 - m0)
        adv = PS.pt_font('menlo', HEAD4_PT).getlength('M')
        if white < 2 * adv:
            raise SystemExit(f'stage-4 header: {header!r}, {middle!r} and {number!r} do not fit beside the field '
                             f'({fy1 - fy0} dots tall) with a character of white between them')
        my = top + white // 2 - m0
        boxes = [hb, (x0, my, x0 + m.width, my + m.height), nb]
    for s, b in zip(strips, boxes):
        im.paste(s, b[:2])
    glyphs = [g for t, b in zip(texts, boxes) for g in strip_glyphs(t, frame, b[:2])]
    rcol = None
    if both:                              # the left column turned 180 degrees about the field's centre
        rcol = (fx0 + fx1 - col[2], fy0 + fy1 - col[3], fx0 + fx1 - col[0], fy0 + fy1 - col[1])
        if rcol[0] < fx1 or rcol[2] > a.shape[1] - clip:
            raise SystemExit(f'stage-4 header: the right column x {rcol[0]}..{rcol[2]} dots leaves the margin '
                             f'between the field ({fx1}) and the clip line ({a.shape[1] - clip:.1f})')
        arr = np.array(im)
        left = arr[col[1]:col[3], col[0]:col[2]]
        assert (arr[rcol[1]:rcol[3], rcol[0]:rcol[2]] == (255 if grey else True)).all()
        arr[rcol[1]:rcol[3], rcol[0]:rcol[2]] = left[::-1, ::-1]
        im = Image.fromarray(arr)
        glyphs += [dict(g, x=fx0 + fx1 - g['x'], y=fy0 + fy1 - g['y'], m=tuple(-v for v in g['m'])) for g in glyphs]
    ink = np.array(im) < 128 if grey else ~np.array(im)
    msk = np.zeros(a.shape, bool)
    for c in (col, rcol) if both else (col,):
        msk[c[1]:c[3], c[0]:c[2]] = True
    assert (ink[~msk] == (a[~msk] == 1)).all() and not a[msk].any(), 'the header touched the field'
    xs = np.flatnonzero(ink[msk.any(1)][:, :fx0].any(0))
    assert xs[0] >= clip and xs[-1] < fx0, ('the header ink', xs[0], xs[-1])

    def box(b):
        ys, xs = np.nonzero(ink[b[1]:b[3], b[0]:b[2]])
        return [round(float(v) / MM2, 1) for v in (b[0] + xs.min(), b[1] + ys.min(), b[0] + xs.max() + 1,
                                                   b[1] + ys.max() + 1)]
    if middle is None:
        rec = dict(header=header, number=number, header_ink_mm=box(hb), number_ink_mm=box(nb),
                   column_dots=list(col))
    else:
        rec = dict(header=list(texts), header_ink_mm=[box(b) for b in boxes], column_dots=list(col),
                   white_dots=[white - white // 2, white // 2])          # below the middle, above it
    rec['glyphs'] = glyphs                # since 2026-11-08: the strips' glyphs on the page, for print_vector
    if both:
        xr = np.flatnonzero(ink[:, fx1:].any(0)) + fx1
        assert xr[0] > fx1 - 1 and xr[-1] < a.shape[1] - clip, ('the right header ink', xr[0], xr[-1])
        ys = np.flatnonzero(ink[:, xr[0]:].any(1))
        assert fy0 <= ys[0] and ys[-1] < fy1
        rec.update(right_column_dots=list(rcol),
                   ink_x_dots=[[int(xs[0]), int(xs[-1]) + 1], [int(xr[0]), int(xr[-1]) + 1]],
                   field_x_dots=[fx0, fx1],
                   field_gap_dots=[fx0 - int(xs[-1]) - 1, int(xr[0]) - fx1],
                   clip_gap_dots=[round(float(xs[0] - clip), 1), round(float(a.shape[1] - clip - xr[-1] - 1), 1)])
    return im, col, ink[col[1]:col[3], col[0]:col[2]], rec


def headed_ps(txt, col, bits, more=()):
    """holo's page PostScript with the margin column as a second imagemask (the
    same device dots at 600 dpi, holo's construct) before showpage; more:
    further (column, bits), each one imagemask more (the right column since
    2026-11-06)."""
    tail = 'grestore\nshowpage\n'
    assert txt.count(tail) == 1 and '%%BoundingBox: 0 0 596 842\n' in txt
    pt = 72 / DPI2
    masks = ''
    for (x0, y0, x1, y1), b in [(col, bits), *more]:
        w, h = x1 - x0, y1 - y0
        hx = np.packbits(b, axis=1).tobytes().hex()
        masks += (f'gsave\n{x0 * pt:.6f} {(PS.PAGE[1] - y1) * pt:.6f} translate\n{w * pt:.6f} {h * pt:.6f} scale\n'
                  f'0.000 0.000 0.000 1.000 setcmykcolor\n{w} {h} true [{w} 0 0 -{h} 0 {h}]\n'
                  'currentfile /ASCIIHexDecode filter imagemask\n'
                  + ''.join(hx[i:i + 128] + '\n' for i in range(0, len(hx), 128)) + '>\ngrestore\n')
    return txt.replace(tail, 'grestore\n' + masks + 'showpage\n')


def stage4_pages(vol, date, ps_out=None, commit=None):
    """The stage-4 pages (the manifest's count), each checked against its GT
    and imagemask, headed in the left margin; ps_out: the headed PostScript
    written there; commit: the release in the header (stage4_header)."""
    man = json.load(open(os.path.join(vol, 'manifest.json')))
    assert man['format_id'] == '1i200-k-r0547-p100-v1@35x24' and man['volume']['n_pages'] == len(man['pages'])
    oy, ox = man['origin_dots_yx']
    start, middle = stage4_header(man, date, commit)
    pages, rec = [], []
    for pg in man['pages']:
        k = pg['page']
        ps, gt = os.path.join(vol, pg['ps']), os.path.join(vol, pg['gt'])
        g = np.load(gt)
        assert sha(ps) == pg['ps_sha256'] and hashlib.sha256(g.tobytes()).hexdigest() == pg['gt_sha256'], k
        assert list(g.shape) == pg['gt_packed_shape'], k
        a = np.load(os.path.join(vol, f'page{k:03d}.k.npy'))
        assert a.shape == (man['page_dots_xy'][1], man['page_dots_xy'][0]) and a.dtype == np.uint8
        bits = np.unpackbits(g, axis=1, bitorder=pg['gt_bitorder'])
        h, w = bits.shape
        assert (a[oy:oy + h, ox:ox + w] == bits).all() and a.sum() == bits.sum(), k
        txt = open(ps, encoding='ascii').read()
        m = re.search(r'(\d+) (\d+) true \[\1 0 0 -\2 0 \2\]\ncurrentfile /ASCIIHexDecode filter imagemask\n', txt)
        assert m and (int(m.group(1)), int(m.group(2))) == (w, h), k
        hexdata = re.sub(r'\s', '', txt[m.end():].split('>', 1)[0])
        assert bytes.fromhex(hexdata) == g.tobytes(), f'page {k}: the imagemask is not the GT'
        im, col, bits, hr = margin_header(a, start, stage4_end(k + 1, len(man['pages']), date), middle=middle,
                                          closer=HEAD4_CLOSER, both=True)
        assert hr['column_dots'][1:4:2] == [oy, oy + h] and ox == int(np.flatnonzero(a.any(0))[0]), k
        assert hr['right_column_dots'][1:4:2] == [oy, oy + h] and hr['field_x_dots'] == [ox, ox + w], k
        pages.append(im)
        fbox = (ox, oy, ox + w, oy + h)
        pitch, cells = PS.mask_cells(a == 1, fbox, man['cell_dots'])
        hr['vector'] = dict(glyphs=hr.pop('glyphs'), masks=[dict(what='stage-4 field', bits=cells, box=fbox,
                                                                  pitch=pitch, module_dots=man['cell_dots'])])
        r = dict(page=k, ps_sha256=pg['ps_sha256'], ink_dots=int(a.sum()), **hr)
        if ps_out:
            p = os.path.join(ps_out, pg['ps'])
            rc = hr['right_column_dots']
            right = ~np.array(im)[rc[1]:rc[3], rc[0]:rc[2]]
            open(p, 'w', encoding='ascii').write(headed_ps(txt, col, bits, [(rc, right)]))
            r.update(headed_ps=p, headed_ps_sha256=sha(p))
        rec.append(r)
    return man, pages, rec


def r2_records(d):
    """The R2 pages gen.py made (page_p0.pbm, ...), the paths and shas the
    manifest quotes; the print draws them through print_sheets."""
    rec, p = [], 0
    while os.path.exists(os.path.join(d, f'page_p{p}.pbm')):
        pbm = os.path.join(d, f'page_p{p}.pbm')
        rec.append(dict(page=p, pbm=os.path.abspath(pbm), pbm_sha256=sha(pbm)))   # spelled by shown() (2026-11-09)
        p += 1
    return rec


def gs_check(pdf, pages, dpi):
    """Render the PDF (or a list of PostScript pages) back with ghostscript at
    dpi and compare every pixel of every 1-bit page with its source."""
    with tempfile.TemporaryDirectory() as t:
        GH.render(pdf, dpi, 'pgmraw', f'{t}/p%03d.pgm', options=('-dInterpolateControl=0',))
        got = sorted(os.listdir(t))
        assert len(got) == len(pages), (pdf, len(got), len(pages))
        bad = []
        for f, im in zip(got, pages):
            if im.mode != '1':
                continue
            r = np.array(Image.open(os.path.join(t, f))) >= 128
            s = np.array(im)
            if r.shape != s.shape or (r != s).any():
                bad.append((f, r.shape, s.shape, int((r != s).sum()) if r.shape == s.shape else None))
        assert not bad, (pdf, bad)
    return sum(im.mode == '1' for im in pages)


def image_streams(pdf):
    """The image XObjects of a Pillow-written PDF, in object order: [(the
    dictionary without /Length as text, the stream's bytes)]."""
    p = PdfParser.PdfParser(pdf)
    out = []
    for k in sorted(p.xref_table.keys()):
        try:
            o = p.read_indirect(PdfParser.IndirectReference(k, 0))
        except Exception:
            continue
        if isinstance(o, PdfParser.PdfStream) and o.dictionary.get(PdfParser.PdfName(b'Subtype')) == b'Image':
            dic = {n.name: v for n, v in o.dictionary.items() if n.name != b'Length'}
            out.append((repr(sorted(dic.items())), bytes(o.buf)))
    p.close()
    return out


def gs_render(pdf: str, dpi: int) -> list:
    """Every page of pdf rendered by ghostscript at dpi, grey, as uint8
    arrays: pnggray, which keeps all 256 levels of an 8-bit image (pgmraw
    drops the lowest bit of some, measured 2026-11-08 on gs 10.08)."""
    with tempfile.TemporaryDirectory() as t:
        GH.render(pdf, dpi, 'pnggray', f'{t}/p%03d.png', options=('-dInterpolateControl=0',))
        return [np.array(Image.open(os.path.join(t, f))) for f in sorted(os.listdir(t))]


def box2(a: np.ndarray) -> np.ndarray:
    """The exact 2:1 box filter: each 2x2 block of a (uint8, even sides) to
    the mean of its four values, rounded half up."""
    h, w = a.shape
    assert h % 2 == 0 and w % 2 == 0, a.shape
    s = a.reshape(h // 2, 2, w // 2, 2).astype(np.uint16).sum((1, 3))
    return ((s + 2) // 4).astype(np.uint8)


def write_grey_pdf(path: str, pages: list, dpi: int) -> None:
    """pages (uint8 arrays, 0 = black) as a PDF of one 8-bit DeviceGray
    image a page, Flate (zlib level 9), each image filling its page at dpi;
    no /Info, no /ID, so the same pixels give the same bytes."""
    def num(x: float) -> str:
        return f'{x:.4f}'.rstrip('0').rstrip('.')
    n = len(pages)
    objs = [b'<< /Type /Catalog /Pages 2 0 R >>',
            f"<< /Type /Pages /Kids [{' '.join(f'{3 + 3 * i} 0 R' for i in range(n))}] /Count {n} >>".encode()]
    for i, g in enumerate(pages):
        assert g.dtype == np.uint8 and g.ndim == 2
        h, w = g.shape
        pw, ph = num(w * 72 / dpi), num(h * 72 / dpi)
        objs.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw} {ph}] /Resources << /XObject << /Im0 '
                    f'{5 + 3 * i} 0 R >> /ProcSet [/PDF /ImageB] >> /Contents {4 + 3 * i} 0 R >>'.encode())
        content = f'q {pw} 0 0 {ph} 0 0 cm /Im0 Do Q\n'.encode()
        objs.append(b'<< /Length %d >>\nstream\n' % len(content) + content + b'\nendstream')
        data = zlib.compress(np.ascontiguousarray(g).tobytes(), 9)
        objs.append(f'<< /Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace /DeviceGray '
                    f'/BitsPerComponent 8 /Filter /FlateDecode /Length {len(data)} >>\nstream\n'.encode()
                    + data + b'\nendstream')
    out, offs = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'), []
    for k, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b'%d 0 obj\n' % k + o + b'\nendobj\n'
    xref = len(out)
    out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % o for o in offs)
    out += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xref)
    open(path, 'wb').write(bytes(out))


def reading_copy(print_pdf: str, out_pdf: str) -> dict:
    """chain-DATE.pdf, the print's reading copy: print_pdf rendered by
    ghostscript at DPI2, box2 to READ_DPI grey, write_grey_pdf.  Checked:
    out_pdf rendered by ghostscript at READ_DPI equals the box filter pixel
    for pixel; against print_pdf rendered at READ_DPI (ghostscript samples one
    dot of each 2x2 block), every pixel the print inks (darker than mid-grey,
    < 128) is inked in the copy (not white: the blocks with any ink; until
    2026-11-08 the JPEG grey of sheets 1 and 2 decoded at 300 dpi with
    near-white 253 / 254 noise where the 600 dpi decode was white; since then
    every page of the print is 1 bit).  -> the record, per page."""
    assert DPI2 == 2 * READ_DPI
    grey = [box2(a) for a in gs_render(print_pdf, DPI2)]
    write_grey_pdf(out_pdf, grey, READ_DPI)
    back, p300 = gs_render(out_pdf, READ_DPI), gs_render(print_pdf, READ_DPI)
    assert len(back) == len(p300) == len(grey), (len(back), len(p300), len(grey))

    def ink_box(m: np.ndarray) -> list:
        ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
        return [int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1]
    pages = []
    for k, (g, b, p) in enumerate(zip(grey, back, p300), 1):
        assert b.shape == p.shape == g.shape, (k, b.shape, p.shape, g.shape)
        ci, pi = g < 255, p < 128
        pages.append(dict(page=k, px=list(g.shape[::-1]), exact=bool((b == g).all()), copy_ink_px=int(ci.sum()),
                          print_ink_px=int(pi.sum()), print_ink_in_copy=bool((pi <= ci).all()),
                          copy_ink_box_px=ink_box(ci), print_ink_box_px=ink_box(pi)))
    assert all(r['exact'] and r['print_ink_in_copy'] for r in pages), pages
    return dict(pages=pages, dpi=READ_DPI)


def vector_lines(v: dict, date: str) -> list:
    """MANIFEST.txt's section on print-DATE-vector.pdf (print_vector.build's
    record)."""
    fonts = '; '.join(f'{n} from {src}' + (f' (face {i}, a Fontmap entry with /SubfontID {i}: ghostscript reads the '
                                           'collection, nothing extracted)' if src.endswith('.ttc') else '')
                      for (src, i), n in sorted(PV.FACES_PS.items()))
    out = ['', f'print-{date}-vector.pdf, the compact print (since 2026-11-08; stage1/print_vector.py): the same '
           f"{len(v['pages'])} pages at the same places, {v['bytes']:,} B,",
           "  every glyph Pillow drew on the print's sheets as vector text in the same face and size at the same "
           'baseline origin (the stage-4',
           '  strips turned as they stand), every bitmap as an image mask of whole cells (Flate); a PostScript '
           f"page each through ghostscript's pdfwrite with GS_OPTIONS='{GH.GS_OPTIONS}' (no date, no file ID, no "
           'XMP), the faces embedded as subsets:',
           f'  {fonts}.',
           f'  print-{date}.pdf is the file of record; this one is the compact print, exact only as far as the RIP '
           'scales each mask by whole numbers',
           "  (one cell to 14, 12 or 3 dots at 600 dpi) and sets the faces' outlines as ghostscript does.",
           f"  checks, ghostscript at {v['dpi']} dpi against print-{date}.pdf's page: the masks pixel-identical; "
           f"per glyph and per text line the ink box the same to {v['tol_dots']} dots",
           '  on each side, no glyph in one and not the other; no ink outside the glyph windows and the masks; the '
           'dots that differ (glyph edges):']
    for r in v['pages']:
        masks = '; '.join(f"{k['what']} {k['cells'][0]}x{k['cells'][1]} cells of {k['pitch']} dots"
                          + ('' if k['pitch'] == k.get('module_dots', k['pitch']) else
                             f" (not its {k['module_dots']}-dot grid: the finest exact)")
                          + f", {k['differing']} dots differ" for k in r['masks'])
        out.append(f"  p{r['page']}: {masks}; {r['glyphs']:,} glyphs in {r['lines']} line{'s' * (r['lines'] != 1)} ({r['lines_same_box']} with "
                   f"the same ink box), box deltas max glyph {r['glyph_box_max_delta']} / line "
                   f"{r['line_box_max_delta']} dots; ink outside {r['ink_outside'][0]} / {r['ink_outside'][1]}; "
                   f"{r['differing']:,} dots differ, {100 * r['differing_fraction']:.3f}% of the page, "
                   f"{100 * r['differing_of_ink']:.2f}% of the print's ink")
    return out


def preview(im, path):
    g = im.convert('L')
    g.resize((im.width // 3, im.height // 3), Image.LANCZOS).save(path)


def rel(p):
    return os.path.relpath(os.path.abspath(p), os.path.dirname(BOOT))


def shown(p: str, out: str) -> str:
    """A path as MANIFEST.txt spells it (since 2026-11-09, the rule of
    rebuild_v2.record_path, card 12): relative to out when inside it (so a
    build in OUT.partial reads the same once landed as OUT), else relative to
    the repository when inside it; never absolute and never climbing.  A
    path outside both is spelled '.../' and its last three parts (the sha
    beside it names the file).  Until 2026-11-09 the QR sources and the
    stage-3 leaves were spelled relative to the repository root, which
    climbed ('../../..') for an out outside it."""
    a, o, root = os.path.abspath(p), os.path.abspath(out), os.path.dirname(BOOT)
    for d in (o, root):
        if a == d or a.startswith(d + os.sep):
            return os.path.relpath(a, d)
    return '.../' + '/'.join(a.split(os.sep)[-3:])


def build(s1, vol, out, c_py, reader, template, frozen_dir, date, commit=None, approve_words=False, qr_dir=PS.QR_DIR):
    PS.check_words(approve_words)               # since 2026-11-08 evening: the sheet words as pinned, before any write
    for case in paths.CASES:                    # since 2026-11-08: the chain build's files and pages belong together
        paths.fresh(os.path.join(s1, case), pages=True)
    os.makedirs(out, exist_ok=True)
    leaves.BUILD = s1
    face = leaves.run(CASE, 'andale', date=date, listing_face='menlo', pdf=False)   # no leaves.pdf since 2026-11-09
    d = os.path.join(s1, CASE)
    RP.use_face('menlo')
    r2rec = r2_records(os.path.join(d, 'r2'))
    psd = os.path.join(out, 'stage4-ps')
    shutil.rmtree(psd, ignore_errors=True)
    os.makedirs(psd)
    man, s3, s3rec = stage4_pages(vol, date, psd, commit)
    gps = gs_check([r['headed_ps'] for r in s3rec], s3, DPI2)
    for f in os.listdir(out):
        if f.startswith('preview-') and f.endswith('.png'):
            os.remove(os.path.join(out, f))
    # the stage-4 pages written alone, as the print's writer does, BEFORE the print, as until 2026-11-08: written
    # after the print's save, one page came out as another G4 stream (measured 2026-11-08, cause not traced)
    with tempfile.TemporaryDirectory() as t:
        save_pdf(os.path.join(t, 'stage4.pdf'), s3, DPI2)
        st4 = image_streams(os.path.join(t, 'stage4.pdf'))
    ps_, prec = PS.build(d, date, qr_dir)          # qr_dir since 2026-11-08 night (card 13)
    printp = ps_ + s3
    outp = os.path.join(out, f'print-{date}.pdf')
    save_pdf(outp, printp, DPI2)
    gp = gs_check(outp, printp, DPI2)
    outv = os.path.join(out, f'print-{date}-vector.pdf')        # since 2026-11-08, the compact print
    vrec = PV.build([r['vector'] for r in prec['sheets']] + [r['vector'] for r in s3rec], printp, outv)
    assert image_streams(outp)[len(ps_):] == st4 and len(st4) == len(s3), 'the stage-4 pages are not unchanged'
    for i, im in enumerate(printp[:len(ps_) + 1], 1):
        preview(im, os.path.join(out, f'preview-print-{i:02d}.png'))
    outc = os.path.join(out, f'chain-{date}.pdf')
    rc = reading_copy(outp, outc)
    b = json.load(open(os.path.join(d, 'build.json')))
    pay = os.path.join(d, 'r2', 'payload.bin')
    files = [(f'print-{date}.pdf', outp, len(printp)), (f'print-{date}-vector.pdf', outv, len(vrec['pages'])),
             (f'chain-{date}.pdf', outc, len(rc['pages']))]
    srcs = [('stage1/template.py', template), ('stage1/frozen_lower.json', os.path.join(frozen_dir, 'frozen_lower.json')),
            ('stage1/frozen_upper.json', os.path.join(frozen_dir, 'frozen_upper.json')),
            ('r2reader/reader_lite_v1.py', reader), ('stage3/c.py', c_py)]
    for case in ('lower', 'upper'):
        for f in ('a.py', 'data.txt', 'b.py', 'r2/payload.bin'):
            srcs.append((f'{f} ({case})', os.path.join(s1, case, f)))
    # the opening (since 2026-11-08, card 12 of PIPELINE-REVIEW-2026-11-08.md, finding R4: until then it named the
    # convergence of 2026-10-23 and 'stages 1-4, ruling 34' whatever was built, and 'Built by bootstrap/rebuild_v2.py'
    # when run alone): what this run knows; rebuild_v2.py replaces every line before the 'is the file to print' line
    # with the paragraph it writes from the prov records it folds into OUT/prov/
    lines = [f'bootstrap sheets of {date}, made by bootstrap/stage1/make_sheets_v2.py from the chain build '
             f'{prov.shown(s1)} and the stage-4 volume {prov.shown(vol)}',
             '(bootstrap/rebuild_v2.py replaces this paragraph with one written from the provenance records it '
             'folds into prov/).',
             f'print-{date}.pdf is the file to print (the for-print PDF of ruling 62).',
             f'print-{date}-vector.pdf is the compact print beside it (since 2026-11-08): the same pages, vector text '
             'and image masks.',
             f'chain-{date}.pdf is its reading copy, never printed: the same pages at {READ_DPI} dpi grey.',
             'Since 2026-11-08 the viewing PDFs stages1-2-listing-data-upper.pdf, stage3-r2-pages.pdf and',
             'stage4-archive-pages.pdf and their previews preview-01..NN.png are not made: no code read them, and',
             'their headers, footers and bitmap places were not the print\'s.',
             '', 'PDFs (sha256, pages, bytes):']
    for name, p, n in files:
        lines.append(f'  {sha(p)}  {name}  ({n} pages, {os.path.getsize(p):,} B)')
    lines.append(f'  ghostscript at {DPI2} dpi, every pixel of every 1-bit page equal: print {gp} 1-bit pages '
                 f'of {len(printp)}')
    lines += ['', f'print-{date}.pdf (ruling 62; stage1/print_sheets.py): the stage 1-3 sheets at 600 dpi with '
              'headers, then the', f'  {len(s3)} stage-4 pages appended unchanged (image streams byte-equal to '
              'the same pages written alone); every page 1 bit, CCITT G4',
              '  (since 2026-11-08 sheets 1 and 2 too: their grey render made 1 bit at 128, print_sheets.one_bit; '
              'stored grey, as JPEG, before)']
    for r in prec['sheets']:
        q = r.get('qr')
        lines.append(f"  {' | '.join(r['header'])}  header box {r['header_box_mm']} mm, the parts' ink x "
                     f"{r['header_ink_x_mm']} mm, white {r['header_white_mm']} mm"
                     + (f"; block ink x {r['block_ink_x_mm']} mm; QR {q['name']} v{q['version']} {q['modules']} "
                        f"modules at {q['module_mm']} mm, ink {q['ink_box_mm']} mm; instructions "
                        f"{r['instruction_lines']} lines x {r['instruction_cols']} cols {r['instructions_box_mm']} mm, "
                        f"ink from {r['instructions_ink_left_mm']} mm; code {r['code_lines']} lines "
                        f"{r['code_box_mm']} mm, ink from {r['code_ink_left_mm']} mm" if q else
                        f"; grid x {r['grid_x_mm']} mm (moved {r['shift_dots']} dots), top {r['grid_top_mm']} mm"))
        if r.get('listing'):
            g = r['listing']
            lines.append(f"    listing: numbers from {g['number_left_mm']} mm, text from {g['text_left_mm']} mm "
                         f"(slid left {g['slide_mm']} mm), codes {g['check_left_mm']}-{g['check_right_mm']} mm, "
                         f"type sized to {g['type_cols']} columns, {g['air_cols']} columns of air after the "
                         f"longest line")
    for k in ('qr-a', 'qr-d'):
        m = prec['qr'][k]
        src = shown(os.path.normpath(os.path.join(BOOT, m['source'])), out)   # qr.json's: relative to bootstrap/
        lines.append(f"  {k}: {src} sha {m['source_sha256'][:16]}..., input {m['input_bytes']} B sha "
                     f"{m['input_sha256'][:16]}..., version {m['version']}-{m['error']} {m['mode']} mask {m['mask']}; "
                     f"{m['decode']}")
    lines.append(f"  r2reader/grid_to_pgm.py sha {prec['grid_to_pgm_sha256'][:16]}... (its last line quoted on "
                 'sheets 1 and 2)')
    lines += vector_lines(vrec, date)
    lines += ['', f'chain-{date}.pdf, the reading copy (make_sheets_v2.reading_copy): print-{date}.pdf rendered by '
              f'ghostscript at {DPI2} dpi', f'  (pnggray), each 2x2 block of dots averaged to one {READ_DPI} dpi '
              'grey pixel (an exact 2:1 box filter), 8-bit DeviceGray, Flate,',
              '  no date and no file ID in the file; it shows what the print shows. print-%s.pdf is the file to '
              'print.' % date,
              f'  ghostscript at {READ_DPI} dpi: the copy equal to the box filter pixel for pixel on '
              f"{sum(r['exact'] for r in rc['pages'])} of {len(rc['pages'])} pages; against print-{date}.pdf "
              f'rendered at {READ_DPI} dpi',
              '  (one dot of each 2x2 block sampled), every pixel the print inks (< 128) inked in the copy '
              f"(< 255) on {sum(r['print_ink_in_copy'] for r in rc['pages'])} of {len(rc['pages'])} pages; "
              'ink px and ink boxes x0 y0 x1 y1 px, copy / print:',
              *(f"  p{r['page']} {r['px'][0]}x{r['px'][1]} px: ink {r['copy_ink_px']:,} / {r['print_ink_px']:,}, "
                f"boxes {r['copy_ink_box_px']} / {r['print_ink_box_px']}" for r in rc['pages'])]
    lines += ['', 'texts and stage-1 outputs (sha256, bytes):']
    for name, p in srcs:
        lines.append(f'  {sha(p)}  {name}  ({os.path.getsize(p):,} B)')
    c = open(c_py, 'rb').read()
    lines += ['', f"c.py: {len(c):,} B, CRC-32 {zlib.crc32(c)} (b.py writes its first S2 bytes in front of it)"]
    for case in ('lower', 'upper'):
        bj = json.load(open(os.path.join(s1, case, 'build.json')))
        lines.append(f"stage 1 ({case}): typed total {bj['typed_total']} = a.py {bj['apy_chars']} chars "
                     f"({bj['apy_lines']} lines) + data {bj['data_chars']} chars ({bj['C']} lines, G {bj['G']} "
                     f"glyphs); reader N {bj['N']}, code {bj['reader_code']}, slice a[{bj['slice'][0]}:"
                     f"{bj['slice'][1]}], b.py {bj['bpy_bytes']} B, S2 {bj.get('s2')}, orders {tuple(bj['orders'])}; R2 payload "
                     f"{bj['r2_payload_bytes']} B, {bj['r2_pages']} pages (bound {bj['r2_pages_of_record']})")
        pj = os.path.join(s1, case, 'pages.json')
        if os.path.exists(pj):
            pg = json.load(open(pj))
            lines.append(f"  R2 pages ({case}, {pg.get('format')}): payload {pg['payload_bytes']} B, {pg['pages']} "
                         f"pages, capacity {pg['capacity_bytes']} B, headroom {pg['headroom_bytes']} B, blocks needed "
                         f"{pg['blocks_needed']} (count rule {pg['blocks_needed_formula']}), on the pages "
                         f"{pg['blocks_on_page']}, verify_grid {pg.get('verify_grid')}")
    lines += ['', f'stages 1-2: leaf 3 (listing, Menlo) and leaf 4 (data, Andale Mono) set by stage1/leaves.py into '
              f'stage1/{CASE}/ as leaf3.txt and leaf4.txt, not printed; leaves.pdf is not part of the set since '
              f'2026-11-09; data face source {face}',
              *font_lines(),
              'stage 3 sheets: ' + '; '.join(f"leaf {r['page'] + 1}: {shown(r['pbm'], out)} sha {r['pbm_sha256'][:16]}..."
                                             for r in r2rec),
              f"stage 4 sheets: {len(s3)} pages of {man['format_id']} (paper {man['paper']}), payload "
              f"{man['payload']['bytes']:,} B sha {man['payload']['sha256'][:16]}..., k_total "
              f"{man['volume']['k_total']}, {man['volume']['n_symbols_total']} symbols",
              '  ' + '; '.join(f"p{r['page']} ps {r['ps_sha256'][:12]}" for r in s3rec),
              f'stage 4 headers ({HEAD4_PT} pt Menlo, in the left margin bottom to top between the {CLIP_MM} mm clip '
              f'and the field, {HEAD4_CLOSER} dots nearer the field than centred, and the same column turned 180 '
              f'degrees in the right margin; three parts from the field\'s bottom corner, centred, ending at its top '
              f'corner; ink boxes x0 y0 x1 y1 mm of the left column; the white below and above the middle part, the '
              f'columns, their ink x, the gaps ink to field and ink to clip line, left and right, in dots); the '
              f'headed PostScript stage4-ps/ (holo\'s page + each margin column as one more imagemask), ghostscript '
              f'at {DPI2} dpi equal to the PDF\'s page: {gps} of {len(s3)}',
              *(f"  p{r['page']} " + ', '.join(f'{t!r} {b}' for t, b in zip(r['header'], r['header_ink_mm']))
                + f"; white {r['white_dots']}; columns {r['column_dots']} {r['right_column_dots']}, ink x "
                f"{r['ink_x_dots']}, field x {r['field_x_dots']}, gaps to the field {r['field_gap_dots']}, to the "
                f"clip lines {r['clip_gap_dots']}; {os.path.relpath(r['headed_ps'], out)} {r['headed_ps_sha256']}"
                for r in s3rec),
              '', 'previews: preview-print-01..%02d.png = print-%s.pdf\'s first %d pages, a third of 600 dpi'
              % (len(ps_) + 1, date, len(ps_) + 1)]
    open(os.path.join(out, 'MANIFEST.txt'), 'w').write('\n'.join(lines) + '\n')
    return lines


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--s1', required=True, metavar='DIR', help='the stage-1 chain build, both cases')
    p.add_argument('--vol', required=True, metavar='DIR', help='the stage-4 volume')
    p.add_argument('--out', required=True, metavar='DIR', help='where the PDFs, previews and MANIFEST.txt go')
    p.add_argument('--commit', metavar='SHA',
                   help='the release in the stage-4 header, 8 to 40 hex; default the release commit, read from git '
                        'when the run starts (bootstrap/release.py, since 2026-12-02; release.json\'s from 2026-11-08 '
                        'evening, as rebuild_v2.py)')
    p.add_argument('--c-py', metavar='P', default=os.path.join(BOOT, 'stage3', 'c.py'), help='default %(default)s')
    p.add_argument('--reader', metavar='P', default=os.path.join(BOOT, 'r2reader', 'reader_lite_v1.py'),
                   help='default %(default)s')
    p.add_argument('--template', metavar='P', default=os.path.join(BOOT, 'stage1', 'template.py'),
                   help='default %(default)s')
    p.add_argument('--frozen-dir', metavar='D', default=os.path.join(BOOT, 'stage1'), help='default %(default)s')
    p.add_argument('--qr', metavar='DIR', default=PS.QR_DIR,
                   help="the QR codes and their qr.json (stage1/qr/make_qr.py's --out); default %(default)s "
                        '(since 2026-11-08 night)')
    p.add_argument('--date', metavar='D', required=True,
                   help="the identity lines' date, YYYY-MM-DD; required since 2026-11-08 evening (as rebuild_v2.py; was 2026-10-23)")
    p.add_argument('--approve-words', action='store_true',
                   help="build with sheet words that differ from the pinned set (print_sheets.WORDS_PIN) and print "
                        "on stderr the WORDS_PIN line to put into print_sheets.py by hand, never writing it; without "
                        'it such a build is refused (since 2026-11-08 evening)')
    return p


def main():
    a = cli.parse(flags())
    if a.commit is None:
        a.commit = release.COMMIT              # since 2026-12-02: from git; ReleaseError stops the run
    if not re.fullmatch(r'[0-9a-f]{8,40}', a.commit or ''):
        sys.exit('make_sheets_v2.py: --commit SHA must be 8 to 40 hex (the release in the stage-4 header)')
    s1 = os.path.abspath(a.s1)
    out = os.path.abspath(a.out)
    lines = build(s1, os.path.abspath(a.vol), out, os.path.abspath(a.c_py), os.path.abspath(a.reader),
                  os.path.abspath(a.template), os.path.abspath(a.frozen_dir), a.date, a.commit, a.approve_words,
                  os.path.abspath(a.qr))
    print('\n'.join(lines))
    pin = PS.pending_pin() if a.approve_words else None
    if pin:                                     # since 2026-11-08 evening: the pin is set by hand, never by the build
        sys.stdout.flush()
        print('make_sheets_v2.py: --approve-words: built with sheet words that differ from the pin; nothing was '
              're-pinned. Put this line into bootstrap/stage1/print_sheets.py by hand, in place of its WORDS_PIN '
              'line:\n' + pin, file=sys.stderr)


if __name__ == '__main__':
    main()
