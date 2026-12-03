"""print_sheets.py -- the stage 1-3 sheets of the for-print PDF (ruling 62,
2026-10-23: rendering only, the payloads frozen).  Called by
make_sheets_v2.py, which appends the stage-4 pages (the volume's count, 2
since 2026-11-03), their bitmaps unchanged and the margin strips of
make_sheets_v2.margin_header laid into the left margin (7 pt Menlo rotated
to read bottom to top, ink at x 4.7-7.0 mm; since the owner's sheet review
of 2026-11-06 in three parts: "BOOTSTRAP RELEASE <commit>" from the field's
bottom corner up, "STAGE 4 PAYLOAD <row> Q=<q>" centred between, "n/N
<date>" ending at its top corner; one line "BOOTSTRAP     RELEASE <commit> -
STAGE 4 PAYLOAD <row> Q=<q>     <date>" and "n/N" before; since his ruling
on the review's item 8 the column 3 dots nearer the field, ink at x
4.8-7.1 mm, and turned 180 degrees into the right margin as well), and
writes print-DATE.pdf.

Every sheet is A4 at 600 dpi with a header at the top in the sheet's
monospace face, one character per CELL_MM cell, its baseline HEAD_BASE_MM
below the top edge, in three parts set on the sheet's block since the
owner's sheet review of 2026-11-06 (draw_header): BOOTSTRAP's ink from the
block's left edge (sheet 2: from the 10 mm margin, as before), the date
(sheets 3-4: the page count and the date) ending at the block's right ink
edge, the program and stage centred in the white between; before the
review the three fields stood in fixed columns from the 10 mm margin:
  sheet 1  leaf 3 (the listing, Menlo) without its identity line, and the
           whole-file code under the last line when a.py prints it, alone
           in the text column, half a line lower (stage1/leaves.py,
           compose_leaves.leaf3 fit and whole); the leaf sets the block
           right so its longest line ends one column short of the codes at
           the right margin (2026-11-06); since the review the numbers and
           the text slid left so their leftmost ink sits on sheet 3's grid
           edge (426 dots, 18.0 mm), the codes left at the right margin,
           the type as before (slide_listing); the block's right ink edge
           is the codes'
  sheet 2  leaf 4 (the data sheet, Andale Mono) without its identity line,
           its line numbers set [n] as a.py's prompts show them, right-
           justified, each ']' flush left of the line's first data glyph
           (ruling 63; bracket_data_page); the block's right ink edge is
           the check column's
  sheets 3-4  the R2 page bitmaps, 1 bit, the header in the raster's top
           margin above the grid (Menlo), aligned to the grid's ink edges,
           no caption below the grid; 'C.PY - STAGE 3 MONOLITH (N BLOCKS)'
           and 'p/n   date'; sheet 4, the back of sheet 3 printed duplex,
           with its grid translated left so its gutter is at the right
           (r2_sheet, since the review).
Sheets 1 and 2 are rendered by pages/render_pdf.py's text_page and by
bracket_data_page (data_page's layout with the bracketed numbers; both at
300 dpi, its 10 mm margins), doubled pixel for pixel to 600 dpi, and get in
the free space AIR_MM below their text's lowest ink: the cross-placed QR
code (sheet 1 the data sheet's lines, sheet 2 a.py), right-bound to the
rightmost ink of the text above it (sheet 1 the margin, sheet 2 the data
block's edge, 12.9 mm in; 2026-10-23), its caption under it; left of it,
from the sheet's left edge (sheet 1: its leftmost ink on the listing's
edge, since the review; sheet 2: the 10 mm margin), the owner's
instruction text of 2026-10-23 verbatim (its b.py paragraph brought to R2-FORMAT v2 on 2026-11-06, the
changes listed in paragraphs(); since 2026-11-08 evening its words in WORDS, pinned by sha256 (WORDS_PIN,
check_words), and its numbers derived from the build (numbers), where a hand-typed PIN checked them before)
(TEXT_PT, the sheet's face, first
cap height level with the QR's top, the paragraphs re-wrapped to the column,
no command split); and under both, from the same left edge, the code the text
calls "the code below": grid_to_pgm.py's last line as its python3 -c
command (no arguments: the line names grid.txt and grid.pgm), every space
a middle dot (CODE_PT Menlo, hard-wrapped at statement boundaries, no
character added or dropped).  The QR module matrices are read
from stage1/qr/ (qr-a.pbm, qr-d.pbm, made by qr/make_qr.py), or since
2026-11-08 night from the folder build()'s qr_dir names (card 13 of
PIPELINE-REVIEW-2026-11-08.md: make_sheets_v2.py --qr, which
bootstrap/rebuild_v2.py points at the codes it made from its own chain
build); qr.json holds the sha of each code's input, and a build whose a.py
or data.txt moved is refused.
Since 2026-11-08 sheets 1 and 2 leave text_sheet in 1 bit, every dot
darker than 128 ink (one_bit; the grey render was stored as JPEG until
then, the only pages of the print not on the engine's plain dot grid), and
every sheet's record carries 'vector': the glyphs Pillow drew, recorded as
they were drawn (recorded_text, glyph_run: font, size, baseline origin in
the sheet's dots), and its bitmaps as masks of whole cells (the QR codes at
MODULE_DOTS a module, the R2 grid at its module_dots, mask_cells), which
stage1/print_vector.py sets as print-DATE-vector.pdf.
"""
import contextlib
import datetime
import hashlib
import json
import math
import os
import re
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BOOT, 'pages'))
import compose_leaves as CL  # noqa: E402
import render_pdf as RP  # noqa: E402

QR_DIR = os.path.join(HERE, 'qr')
GRID_TO_PGM = os.path.join(BOOT, 'r2reader', 'grid_to_pgm.py')
DPI = 600
UP = DPI // RP.DPI                       # the text sheets doubled
MM = DPI / 25.4
CELL = RP.CELL_MM * MM                   # the header's character cell (the data sheet's)
HEAD_BASE_MM = 14.0                      # the header's baseline below the top edge
TEXT_PT = 8                              # the instructions, in the sheet's face
CAPTION_PT = 7                           # the QR captions, in the sheet's face
CODE_PT = 10                             # the code block, Menlo on both sheets (7 until 2026-10-23)
MODULE_DOTS = 14                         # QR module 14 dots = 0.593 mm
QUIET = 4                                # QR quiet zone, modules
AIR_MM = 12.0                            # the payload text's lowest ink -> the QR's ink and the first cap height
GAP_MM = 5.0                             # the instruction column -> the QR's quiet zone
CODE_AIR_MM = 5.0                        # the instructions and the caption -> the code block
LEADING = 1.3                            # the instructions' line pitch, in font sizes
PARA_AIR = 0.6                           # air between the paragraphs, in line pitches
CODE_LEADING = 1.3
LEFT = RP.MARGIN * UP                    # 10 mm
PAGE = (4960, 7016)                      # A4 at 600 dpi, the R2 pages' size (render_pdf's
                                         # 300-dpi sheet doubled is 4960 x 7014: padded white)
RIGHT = PAGE[0] - RP.MARGIN * UP
BOTTOM = PAGE[1] - RP.MARGIN * UP

# The sheets' numbers and words (since 2026-11-08 evening, card 14 of
# bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding H3).  The numbers are
# derived from the chain build by numbers() (build.json, pages.json and
# a.py: a.py's lines, the data lines, the first and last prompt, the
# alphabet's line of a.py, the blocks needed); until then a dict PIN typed
# by hand after each landing refused any other build, last (2026-11-08, the
# all-out run: stages 1 and 2 converged in four cycles of the reader's,
# a.py's and the joint searches, c.py 721b184e2a8ec223..., 15,257 B, from
# make_c's seeded search under that b.py; typed total 2,692) apy_lines 21,
# C 31, last_data_line 53, alphabet_line 14, blocks_needed 211, which
# numbers() gives on that build.  (Before: 2026-11-07 morning, 32 data
# lines, the last line 54, c.py 3a89c7115d438440..., 15,279 B, 211 blocks,
# typed 2,736; 2026-11-06 evening, c.py 6a3920200066bc1b..., 219 blocks;
# the stage-2 revamp's build: a.py 28 lines, the last line 60, the alphabet
# on line 2, 216 blocks, c.py 7173700249b61b66..., typed 2,794.)
# The words stay literal: WORDS holds every header, caption and instruction
# string of the print as the owner approved them (the sheet review of
# 2026-11-06, bootstrap/SHEETS-REVIEW-2026-11-06.md; the stage-4 header's
# three parts with them), each number a {field} that numbers() or the page
# fills; headers(), paragraphs(), build()'s captions and
# make_sheets_v2.stage4_header / stage4_end set them by str.format.
# WORDS_PIN is the sha256 of WORDS (words_sha) and the day it was pinned; a
# build whose words differ is refused (check_words) unless make_sheets_v2.py
# or rebuild_v2.py is given --approve-words, which lets the build go on and
# prints on stderr, then again at the end of the run, the exact line to put
# here by hand (pin_line); no tool writes this line (since 2026-11-08
# evening; first the flag re-pinned it in place).
WORDS = dict(
    header_sheet1=('BOOTSTRAP', 'A.PY - STAGE 1 INPUT READER', '{date}'),
    header_sheet2=('BOOTSTRAP', 'B.PY - STAGE 2 DATA SHEET', '{date}'),
    header_r2=('BOOTSTRAP', 'C.PY - STAGE 3 MONOLITH ({blocks_needed} BLOCKS)', '{page}/{pages}   {date}'),
    header_stage4=('BOOTSTRAP RELEASE {commit}', 'STAGE 4 PAYLOAD {row} Q={q:g}', '{page}/{pages}   {date}'),
    # since 2026-11-09 its own entry: stage5/sheets_e.py read header_stage4 with 'STAGE 4' as 'STAGE 5' until then
    header_stage5=('BOOTSTRAP RELEASE {commit}', 'STAGE 5 PAYLOAD {row} Q={q:g}', '{page}/{pages}   {date}'),
    caption_sheet1="QR: the data sheet's {C} lines, as typed at a.py's prompts",
    caption_sheet2='QR: a.py, the {apy_lines} lines of sheet 1',
    where_sheet1='above',
    where_sheet2='of sheet 1',
    paragraphs=(
        ('Type the {apy_lines} lines {where} into a.py, middle dots are spaces. Do not enter the checksums. Run a.py '
         'with Python >= 3.11. Verify the checksums. They must match exactly as a.py seeds the decompressor.',),
        ('At each prompt: Type its data line from sheet 2, the alphabet is in line {alphabet_line} of a.py, spaces '
         'optional. After line {last_data_line} a.py writes b.py.',),
        ('Run b.py. Provide grey images (carefully aligned photo or scan) of entire or partial stage 3 pages until '
         'c.py is written. Images are 8-bit grey PGM (P5) files,',
         'e.g.  djpeg -grayscale p.jpg > p.pgm',
         'The line 9@ 150 means: bullseyes found on current image, total blocks held. Any {blocks_needed} of the '
         '{blocks_printed:,} blocks write c.py. Without a camera: write the image dots as text lines of 0/1 (1 = ink) '
         'in grid.txt and convert them to a PGM along the lines of the code below.'),
        ('Scan the stage 4 pages grey to PGM and run c.py: it writes d.py and d.ata. Then run d.py with a folder '
         'name: it unpacks the release into that folder.',),
    ),
)
# Re-pinned by hand on 2026-11-09 for the new header_stage5 entry alone: its
# words are not new ('STAGE 5 PAYLOAD <row> Q=<q>' is what the owner printed on
# the stage-5 pages of 2026-11-07 and 2026-11-08, then in the one-line header;
# start and end are header_stage4's), only the entry is (sheets_e derived the
# middle from header_stage4 until then); every other word as pinned on
# 2026-11-08 (sha256 babe6d9b9a4d7140...).
WORDS_PIN = ('7f799bdc55ae94e458162abe1e9d24f6270ef1a42d8274bca257741df99534bb', '2026-11-09')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def words_sha(words=None):
    """The sha256 of the word set (WORDS, or words): its canonical JSON,
    keys sorted, tuples as lists, UTF-8."""
    w = WORDS if words is None else words
    return sha(json.dumps(w, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))


def pin_line(new=None, day=None):
    """The WORDS_PIN line of this file for the words' sha256 new (default
    words_sha()) pinned on day (default today), as it is to be typed in by
    hand: WORDS_PIN = ('SHA256', 'YYYY-MM-DD')."""
    new = words_sha() if new is None else new
    day = datetime.date.today().isoformat() if day is None else day
    return f"WORDS_PIN = ('{new}', '{day}')"


def pending_pin():
    """pin_line() when WORDS differ from WORDS_PIN, else None: what a build
    with --approve-words asks to put into this file at its end."""
    return None if words_sha() == WORDS_PIN[0] else pin_line()


def check_words(approve=False):
    """WORDS against WORDS_PIN (since 2026-11-08 evening): equal, nothing
    happens; different, refused (SystemExit) unless approve, which lets the
    build go on with the words as they are and prints on stderr the exact
    WORDS_PIN line to put into this file by hand (pin_line; this function
    writes no file: until the same evening approve re-pinned the source in
    place, finding S8's pattern).  -> dict(sha256, pinned): the words' sha
    and the day of the pin they match, or None when they match none."""
    now, (pinned, day) = words_sha(), WORDS_PIN
    if now == pinned:
        if approve:
            print(f'print_sheets: --approve-words: the sheet words equal the pin of {day} ({pinned[:16]}...); '
                  'no pin to change', file=sys.stderr)
        return dict(sha256=now, pinned=day)
    me = os.path.relpath(__file__, os.path.dirname(BOOT))
    if not approve:
        raise SystemExit(f'print_sheets: the sheet words (WORDS in {me}) differ from the set pinned on {day}: sha256 '
                         f'{now[:16]}..., pinned {pinned[:16]}...; a word the owner approved has changed: show him the '
                         'change, then build with --approve-words and put the WORDS_PIN line it prints into the file '
                         'by hand')
    print(f'print_sheets: --approve-words: the sheet words differ from the pin of {day} ({pinned[:16]}...); the build '
          f'goes on with them ({now[:16]}...). Nothing is re-pinned: put this line into {me} by hand, in place of its '
          f'WORDS_PIN line:\n{pin_line(now)}', file=sys.stderr)
    return dict(sha256=now, pinned=None)


def numbers(b, pages, apy):
    """The numbers the sheets' words carry, derived from the chain build
    (since 2026-11-08 evening; until then typed by hand as PIN): b its
    build.json, pages its pages.json, apy a.py's text.  -> dict(apy_lines,
    C, first_data_line, last_data_line, alphabet_line, blocks_needed,
    blocks_printed); each asserted against the build's other records."""
    n_a, c, first = b['apy_lines'], b['C'], b['first_data_line']
    assert apy.endswith('\n') and apy.count('\n') == n_a, ('a.py and its build.json disagree on its lines', n_a)
    last = first + c - 1
    # first == n_a + 1 until 2026-11-06; n_a + 2 since the whole file's code is the self-dump's last entry
    # (the stage-1 round of 2026-11-06, bootstrap/STAGE1-REVAMP-2026-11-06.md), so the prompts start one later
    assert last == b['loop_bound'] - 1 and first - n_a in (1, 2), (first, n_a)
    need, printed = pages['blocks_needed'], sum(pages['blocks_on_page'])
    assert need == pages['blocks_needed_formula'] == b['r2_blocks_needed'], need
    return dict(apy_lines=n_a, C=c, first_data_line=first, last_data_line=last, alphabet_line=alphabet_line(b, apy),
                blocks_needed=need, blocks_printed=printed)


UPRIGHT = (1.0, 0.0, 0.0, -1.0)          # glyph space (x right, y up) -> the page's dots (x right, y down)


@contextlib.contextmanager
def recorded_text():
    """Every ImageDraw.text call while open, appended to the yielded list as
    dict(im, xy, text, font, anchor, fill), the drawing itself unchanged
    (since 2026-11-08: print_vector.py sets the same glyphs as vector text
    at the positions the bitmap print's sheets got)."""
    log = []
    orig = ImageDraw.ImageDraw.text

    def text(self, xy, text, fill=None, font=None, anchor=None, *args, **kw):
        log.append(dict(im=self._image, xy=(float(xy[0]), float(xy[1])), text=text, font=font, anchor=anchor,
                        fill=fill))
        return orig(self, xy, text, fill, font, anchor, *args, **kw)
    ImageDraw.ImageDraw.text = text
    try:
        yield log
    finally:
        ImageDraw.ImageDraw.text = orig


def glyph_run(text, x, y, font, scale=1.0, m=UPRIGHT, slide=None):
    """text set by Pillow from the baseline origin (x, y) of its image, as
    glyphs on the page: [dict(ch, x, y, font, index, em, m, adv, asc, desc)],
    each glyph's baseline origin in the page's dots (the image's
    coordinates times scale; the pen advance font.getlength of the text
    before it, Pillow's own layout), m its axes (the glyph's x and y unit
    vectors in page dots, UPRIGHT for text read left to right), em, adv,
    asc and desc in dots; spaces carry no glyph.  slide (dots, split):
    a glyph whose origin lies left of split moved left by dots
    (slide_listing)."""
    out = []
    for i, ch in enumerate(text):
        if ch == ' ':
            continue
        d = font.getlength(text[:i]) * scale
        gx, gy = x * scale + d * m[0], y * scale + d * m[1]
        if slide and gx < slide[1]:
            gx -= slide[0]
        asc, desc = font.getmetrics()
        out.append(dict(ch=ch, x=gx, y=gy, font=font.path, index=font.index, em=font.size * scale, m=m,
                        adv=font.getlength(ch) * scale, asc=asc * scale, desc=desc * scale))
    return out


def glyphs(log, im, scale=1, slide=None):
    """The glyphs recorded_text's log drew on the image im, by glyph_run, in
    the sheet's dots (scale: sheet dots per dot of im)."""
    out = []
    for e in log:
        if e['im'] is not im or not e['text'].strip():
            continue
        f, t, a = e['font'], e['text'], e['anchor'] or 'la'
        assert e['fill'] == 0 and '\n' not in t and a[0] in 'lm' and a[1] in 'as', (t, e['fill'], a)
        x = e['xy'][0] - (f.getlength(t) / 2 if a[0] == 'm' else 0)
        y = e['xy'][1] + (f.getmetrics()[0] if a[1] == 'a' else 0)
        out += glyph_run(t, x, y, f, scale, slide=slide)
    return out


def one_bit(im):
    """A grey sheet as 1 bit at the same dots, every dot darker than 128 ink
    (inked's rule; since 2026-11-08, the engine's plain dot grid for sheets
    1 and 2, which until then were stored grey, as JPEG)."""
    return Image.fromarray(np.array(im) >= 128) if im.mode != '1' else im


def mask_cells(a, box, pitch):
    """The ink a (bool, True = ink) inside box (x0, y0, x1, y1) as cells of
    the coarsest grid that is exact, pitch or else the largest divisor of
    pitch whose every block is uniform -> (the pitch used, the cells, bool)."""
    x0, y0, x1, y1 = box
    b = a[y0:y1, x0:x1]
    for k in sorted((k for k in range(1, pitch + 1) if pitch % k == 0), reverse=True):
        if b.shape[0] % k or b.shape[1] % k:
            continue
        c = b.reshape(b.shape[0] // k, k, b.shape[1] // k, k)
        if (c.min((1, 3)) == c.max((1, 3))).all():
            return k, c[:, 0, :, 0].copy()
    raise AssertionError('no exact grid', box)


ENTRY = re.compile(r'\d+ \S{4}')                 # a self-dump line of codes.txt, 'N CODE'
LISTING = re.compile(r'^ *\d+ \S')                # a line of sheet 1's listing


def headers(date, n_r2, need):
    """The four headers as (left, middle, right): BOOTSTRAP, the program and
    stage, the date; on sheets 3-4 the right part is the page count and the
    date (the owner's sheet review of 2026-11-06: "bootstrap left aligned,
    the page count and date right aligned, and the rest in the middle").
    draw_header places them on the sheet's block.  Sheets 3-4 name the
    blocks needed (the owner, 2026-11-06: "go back to monolith and append
    (216 BLOCKS) right behind it before the 1/2 or 2/2"; 'BULLSEYE PAGE'
    stood in the build of 2026-11-06 only).  Until the review the three
    fields stood in fixed columns from the left margin, the page count
    after the blocks.  The words are WORDS' (since 2026-11-08 evening)."""
    out = [tuple(t.format(date=date) for t in WORDS[k]) for k in ('header_sheet1', 'header_sheet2')]
    out += [tuple(t.format(blocks_needed=need, page=p, pages=n_r2, date=date) for t in WORDS['header_r2'])
            for p in range(1, n_r2 + 1)]
    return out


def data_lines(text):
    """The data sheet's lines as a finder types them: data.txt's lines with
    the two spaces before the check as printed, the group spaces dropped
    (the 32-line sheet of 2026-10-23 was 3,036 B as printed and did not fit
    a version-40 QR at level L; the code holds the unspaced text, 2,042 B
    for the 31 lines of 2026-11-08)."""
    ls = text.split('\n')
    assert ls[-1] == '' and all(ls[:-1])
    return ''.join(f'{t[:-4]}  {t[-4:]}\n' for t in ls[:-1]).encode('ascii')


def qr_inputs(upper):
    """{'qr-a': a.py's bytes, 'qr-d': the data lines} of a stage-1 build."""
    return {'qr-a': open(os.path.join(upper, 'a.py'), 'rb').read(),
            'qr-d': data_lines(open(os.path.join(upper, 'data.txt')).read())}


def load_qr(name, data, source, qr_dir=QR_DIR):
    """The stored module matrix of QR `name` (True = dark) in qr_dir (default
    stage1/qr/; the parameter since 2026-11-08 night), refused unless its
    recorded input sha is the sha of `data` and its source's sha the sha of
    the file `source` (the build's a.py or data.txt)."""
    meta = json.load(open(os.path.join(qr_dir, 'qr.json')))[name]
    if sha(open(source, 'rb').read()) != meta['source_sha256']:
        raise SystemExit(f'{name}: {source} is not the file the stored QR was made from '
                         f'({meta["source_sha256"][:16]}...): run stage1/qr/make_qr.py')
    if sha(data) != meta['input_sha256']:
        raise SystemExit(f'{name}: the stored QR encodes {meta["input_sha256"][:16]}..., the build has '
                         f'{sha(data)[:16]}... ({meta["source"]} moved): run stage1/qr/make_qr.py')
    p = os.path.join(qr_dir, name + '.pbm')
    assert sha(open(p, 'rb').read()) == meta['pbm_sha256'], p
    dark = ~np.array(Image.open(p).convert('1'))
    n = 17 + 4 * meta['version']
    assert dark.shape == (n, n), (p, dark.shape)
    for y, x in ((0, 0), (0, n - 7), (n - 7, 0)):          # the three finder patterns
        f = dark[y:y + 7, x:x + 7]
        assert f[0].all() and f[6].all() and f[:, 0].all() and f[:, 6].all() and f[2:5, 2:5].all() \
            and not f[1, 1:6].any(), (p, 'finder')
    return dark, meta


def face_font(face, size_px):
    """The face's first present file, else Menlo (render_pdf.use_face's fallback;
    make_sheets_v2.font_lines reports what was drawn)."""
    src = next((s for s in RP.FACES[face] if isinstance(s, str) and os.path.exists(s)), RP.FALLBACK)
    return RP._truetype(src, size_px)


def cell_font(face):
    s = 10
    while face_font(face, s + 1).getlength('M') <= CELL:
        s += 1
    return face_font(face, s)


def inked(a):
    """Ink of an image array: black in 1 bit, below 128 in grey."""
    return ~a if a.dtype == bool else a < 128


def part_ink(text, f, mode):
    """The ink columns of text drawn by RP.draw_line one character per CELL
    from x = 0, as (first, last + 1); measured in the target's mode (the
    run's pixels move with its origin when the origin is a whole dot)."""
    pad = round(4 * CELL)
    s = Image.new(mode, (round(len(text) * CELL) + 2 * pad, 3 * f.size), 255)
    RP.draw_line(ImageDraw.Draw(s), pad, f.size, text, f, cell=CELL)
    xs = np.flatnonzero(inked(np.array(s)).any(0))
    return int(xs[0]) - pad, int(xs[-1]) + 1 - pad


def changed_box(before, im):
    """The box (x0, y0, x1, y1), ends exclusive, of the pixels im changed
    from the array before."""
    ys, xs = np.nonzero(np.array(im) != before)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def draw_header(im, parts, face, x_left, x_right):
    """The header (left, middle, right) in the sheet's face, one character
    per CELL, baseline at HEAD_BASE_MM (the owner's sheet review of
    2026-11-06): the left part's ink starts at x_left (None: the part
    starts at the left margin, as before the review), the right part's ink
    ends at x_right (exclusive), the middle part is centred in the white
    between them, the two whites equal to a dot.  -> record: the parts'
    origins and ink columns, the two whites."""
    f = cell_font(face)
    y = round(HEAD_BASE_MM * MM) - f.getmetrics()[0]
    (l0, l1), (m0, m1), (r0, r1) = (part_ink(t, f, im.mode) for t in parts)
    xl, xr = (LEFT if x_left is None else x_left - l0), x_right - r1
    white = (xr + r0) - (xl + l1) - (m1 - m0)
    assert white >= 2 * CELL, ('the header does not fit between its edges', parts, x_left, x_right)
    xm = xl + l1 + white // 2 - m0
    d = ImageDraw.Draw(im)
    for x, t in zip((xl, xm, xr), parts):
        RP.draw_line(d, x, y, t, f, cell=CELL)
    ink = [[xl + l0, xl + l1], [xm + m0, xm + m1], [xr + r0, xr + r1]]
    return dict(parts=list(parts), origins=[xl, xm, xr], ink_x=ink,
                white=[ink[1][0] - ink[0][1], ink[2][0] - ink[1][1]])


def pt_font(face, pt):
    return face_font(face, round(pt / 72 * DPI))


NBSP = ' '
KEEP = ('Python >= 3.11', 'djpeg -grayscale p.jpg > p.pgm', '9@ 150', 'line {alphabet_line}',
        'line {last_data_line}', '(1 = ink)')     # filled from numbers() since 2026-11-08 evening (was from PIN)


def wrap(t, cols, n):
    """t at cols, the KEEP spans (their numbers from n, numbers()'s dict; and
    the whole line when t is a lone command) never broken across lines; no
    word added, dropped or split."""
    for k in (k.format(**n) for k in KEEP):
        t = t.replace(k, k.replace(' ', NBSP))
    out = [ln.replace(NBSP, ' ') for ln in textwrap.wrap(t, cols, break_long_words=False, break_on_hyphens=False,
                                                         replace_whitespace=False)]
    assert max(map(len, out)) <= cols, ('a word wider than the column', out)
    return out


def alphabet_line(b, apy):
    """The number of the one line of a.py that holds the alphabet string."""
    alpha = b['alphabet']
    assert alpha[:10] == '0123456789' and alpha == ''.join(sorted(alpha))
    hits = [i for i, t in enumerate(apy.split('\n'), 1) if f"'{alpha}'" in t]
    assert len(hits) == 1, ('the alphabet is not on exactly one line of a.py', hits)
    return hits[0]


def grid_command():
    """grid_to_pgm.py's last line as the shell command (it names grid.txt and
    grid.pgm itself, no arguments), every space a middle dot."""
    grid = open(GRID_TO_PGM).read().rstrip('\n').split('\n')[-1]
    assert '"' not in grid and '·' not in grid and '$' not in grid and '`' not in grid
    return f'python3 -c "{grid}"'.replace(' ', '·')


def code_lines(cmd, cols):
    """The command in lines of at most cols, no character added or dropped:
    the fewest lines plus break penalties (0 after a statement's ';' or a
    ')+' before a name, 1 after a visible space, 2 after a ',', 5 inside a
    quoted string), then the shortest longest line."""
    quoted, inq = [], None
    for ch in cmd:
        if inq is None and ch in "\'\"" or ch == inq:
            inq = ch if inq is None else None
        quoted.append(inq not in (None, '"'))                 # the -c argument itself is the outer "..."

    def pen(k):
        ch = cmd[k]
        if quoted[k]:
            return 5
        if ch == ';' or ch == '+' and cmd[k - 1] == ')' and cmd[k + 1].isalpha():
            return 0
        return {'\u00b7': 1, ',': 2}.get(ch)

    cut = [(k + 1, pen(k)) for k in range(1, len(cmd) - 1) if pen(k) is not None]
    best = {0: (0, 0, [])}                       # break -> (lines + penalties, longest, breaks)
    for k, p in sorted(cut) + [(len(cmd), 0)]:
        opts = [(c + 1 + p, max(w, k - j), bs + [k]) for j, (c, w, bs) in best.items() if 0 < k - j <= cols]
        if opts:
            best[k] = min(opts)
    assert len(cmd) in best, ('the command does not break into lines of', cols)
    bs = [0] + best[len(cmd)][2]
    return [cmd[a:b] for a, b in zip(bs, bs[1:])]


def paragraphs(b, pages, sheet, apy):
    """The owner's text of 2026-10-23, verbatim (sheet 2 says 'of sheet 1' for
    'above'; the opening parenthesis of paragraph 2 added) -> paragraphs, each
    a list of its hard lines (paragraph 3 sets the djpeg example on a line of
    its own, as he wrote it); since 2026-11-08 evening the words are
    WORDS['paragraphs'] and the numbers numbers()'s (until then the text
    stood here and its numbers were asserted against PIN).  Paragraph 3
    since 2026-11-06 (R2-FORMAT v2): the progress line has no total ('9@ 150',
    from '9@ 150/214 ... total blocks held of needed'), and two sentences on
    the count, either page or half of one, and one print added (shortened to
    keep sheet 2's code block on the page; 'straight pictures help' left out);
    the owner's sheet review of the same evening took ': either page
    suffices, half a page usually' out of the count's sentence."""
    n = numbers(b, pages, apy)
    #   chunks until 2026-11-06 (R2-FORMAT v1): 383 for c.py 92c48a39 (9,947 B), 390 for b4f7de22 (10,133 B),
    #   219 for ba241062 (5,685 B, the landing of 2026-11-04/05), 214 for 2730f982 (5,548 B, round 2 of 2026-11-05);
    #   blocks since: 217 for fe019f32 (15,253 B; 5,613 B coded under the v2 b.py, 2026-11-06), 216 for
    #   7173700249 (15,262 B; 5,587 B, the stage-2 revamp's build), 219 for 6a39202000 (14,930 B; 5,656 B
    #   under the stage-1 round's b.py, 2026-11-06 evening), 211 for 3a89c7115d (15,279 B; 5,470 B, make_c's
    #   seeded search of 2026-11-07 under the same b.py), 211 for 721b184e2a (15,257 B; 5,467 B, 2026-11-08)
    assert n['blocks_printed'] == 1230, pages['blocks_on_page']     # the two R2-FORMAT v2 pages, 615 a page
    where = WORDS['where_sheet1' if sheet == 1 else 'where_sheet2']
    return [[t.format(where=where, **n) for t in para] for para in WORDS['paragraphs']]


def place_qr(im, dark, x_right, y_top):
    """The modules, ink right edge at x_right, quiet zone top at y_top -> the
    ink box (x0, y0, x1, y1)."""
    n = dark.shape[0]
    side = n * MODULE_DOTS
    x0, y0 = x_right - side, y_top + QUIET * MODULE_DOTS
    a = np.array(im)
    q = QUIET * MODULE_DOTS
    assert (a[y0 - q:y0 + side + q, x0 - q:x0 + side + q] == 255).all(), 'the QR quiet zone is not blank'
    a[y0:y0 + side, x0:x0 + side] = np.where(np.kron(dark, np.ones((MODULE_DOTS, MODULE_DOTS), bool)), 0, 255)
    im.paste(Image.fromarray(a))
    return x0, y0, x0 + side, y0 + side


def bracket_data_page(lines, nw):
    """render_pdf.data_page's per-character CELL_MM layout (300 dpi, its
    margins, its face), the line number printed as the prompt shows it, [n],
    right-justified in nw + 2 cells so every closing bracket sits one cell
    left of the first data glyph, one cell of air between (ruling 63); the groups, the half-cell
    gaps and the check column as data_page sets them, one cell further right."""
    im = Image.new('L', RP.A4, 255)
    d = ImageDraw.Draw(im)
    cell = RP.CELL_MM / 25.4 * RP.DPI
    font = RP.font_for_width(int(cell), 1)
    pitch = (RP.A4[1] - 2 * RP.MARGIN) // (RP.ROWS + 1)

    def put(x, y, ch):
        if RP.has_glyph(font, ch):
            d.text((x + (cell - font.getlength(ch)) / 2, y), ch, font=font, fill=0)
        else:
            RP.draw_line(d, x, y, ch, font, cell=cell)

    lay = []
    for i, line in enumerate(lines[:RP.ROWS]):
        y, x = RP.MARGIN + (i + 1) * pitch, RP.MARGIN
        m = RP.DATA_LINE.match(line)
        if not m:
            for ch in line.rstrip('\n'):
                put(x, y, ch)
                x += cell
            continue
        num, groups, chk = m.groups()
        for ch in f'[{num}]'.rjust(nw + 2):
            put(x, y, ch)
            x += cell
        x += cell                      # one cell of air after the bracket
        x0 = x
        for g in groups.split(' '):
            for ch in g:
                put(x, y, ch)
                x += cell
            x += cell / 2
        x += cell / 2
        x = max(x, RP.MARGIN + (nw + 3 + RP.FULL_GROUPS * 5.5 + 0.5) * cell)
        xc = x
        for ch in chk:
            put(x, y, ch)
            x += cell
        assert x <= RP.A4[0] - RP.MARGIN, 'data line wider than the page'
        lay.append(tuple(round((v - RP.MARGIN) / cell, 6) for v in (x0, xc, x)))
    assert len({v[0] for v in lay}) == 1 and len({v[1] for v in lay}) == 1
    return im, dict(number_cells=[0, nw + 2], first_data_cell=lay[0][0], check_cell=lay[0][1],
                    line_end_cells=max(v[2] for v in lay), cell_mm=RP.CELL_MM)


def ink_rows(im):
    """The first and last rows of im holding ink."""
    r = np.flatnonzero((np.array(im) < 255).any(axis=1))
    return int(r[0]), int(r[-1])


def flush_left(draw, x):
    """The origin at which draw(d, origin) puts its leftmost ink (below 128)
    at x: one trial on a blank sheet (the runs' pixels move with a
    whole-dot origin)."""
    s = Image.new('L', PAGE, 255)
    draw(ImageDraw.Draw(s), x)
    return x - (int(np.flatnonzero(inked(np.array(s)).any(0))[0]) - x)


def text_sheet(lines, face, data, head, qr, caption, b, pages, sheet, apy, x_left=None):
    """Sheet 1 or 2 by _text_sheet, in 1 bit (one_bit, since 2026-11-08),
    its record with 'vector': the glyphs drawn (recorded_text: the leaf's at
    render_pdf's 300 dpi doubled, sheet 1's slid as slide_listing slid
    them; the header, caption, instructions and code at 600 dpi) and the
    QR as a mask of one cell per module at MODULE_DOTS, for print_vector.
    -> (image, layout record, the printed lines)"""
    with recorded_text() as log:
        im, rec, printed = _text_sheet(lines, face, data, head, qr, caption, b, pages, sheet, apy, x_left)
    im300, slide, qb = rec.pop('_im300'), rec.pop('_slide'), rec.pop('_qr_box')
    split = None if data else listing_split(lines)
    rec['vector'] = dict(glyphs=glyphs(log, im300, UP, (slide, split) if slide else None) + glyphs(log, im),
                         masks=[dict(what=f"QR {rec['qr']['name']}", bits=qr[0], box=qb, pitch=MODULE_DOTS)])
    return one_bit(im), rec, printed


def _text_sheet(lines, face, data, head, qr, caption, b, pages, sheet, apy, x_left=None):
    """Sheet 1 or 2: the leaf's lines by render_pdf, doubled to 600 dpi
    (sheet 1: the listing's numbers and text slid left to x_left,
    slide_listing); the header on the block (draw_header: to its right ink
    edge, sheet 1 the codes, sheet 2 the checks; from its left ink edge on
    sheet 1, from the left margin on sheet 2); in the
    free space below, AIR_MM under the text's lowest ink: the QR right-bound
    with its caption under it, the owner's text left of it (its first cap
    height level with the QR's top), and under both the code block.  The
    text and the code block start at the left margin on sheet 2 and, since
    the owner's sheet review of 2026-11-06, with their leftmost ink at
    x_left on sheet 1.  -> (image, layout record, the printed lines)"""
    RP.use_face(face)
    if data:
        nw = max([2] + [len(m.group(1)) for m in map(RP.DATA_LINE.match, lines) if m])
        im300, numcol = bracket_data_page(lines, nw)
    else:
        im300 = RP.text_page(lines, '')
    im = Image.new('L', PAGE, 255)
    im.paste(im300.resize((im300.width * UP, im300.height * UP), Image.NEAREST), (0, 0))
    slide = 0 if data else slide_listing(im, lines, x_left)
    pitch = (RP.A4[1] - 2 * RP.MARGIN) // (RP.ROWS + 1)
    first_row = UP * (RP.MARGIN + 2 * pitch)                       # row 1 (row 0 is blank)
    text_bottom = ink_rows(im)[1]
    body = inked(np.array(im)[first_row:text_bottom + 1]).any(0)
    text_left, text_right = int(np.flatnonzero(body)[0]), int(np.flatnonzero(body)[-1])
    assert data or text_left == x_left, (text_left, x_left)
    before = np.array(im)
    hr = draw_header(im, head, face, None if data else text_left, text_right + 1)   # to the block's ink edge(s)
    hb = changed_box(before, im)
    assert hb[3] < first_row and (before[hb[1]:hb[3], hb[0]:hb[2]] == 255).all(), ('the header reaches the text', hb)
    assert (np.array(im)[hb[3]:first_row] == 255).all()
    top = text_bottom + round(AIR_MM * MM)                         # the QR's ink top
    q = QUIET * MODULE_DOTS
    dark, meta = qr
    qb = place_qr(im, dark, text_right + 1, top - q)                # right-bound to the text's right ink edge
    assert qb[1] == top
    d = ImageDraw.Draw(im)
    fc = pt_font(face, CAPTION_PT)
    cy = qb[3] + q - fc.getbbox('Q')[1]                            # the caption's cap height one quiet zone under
    d.text((qb[0], cy), caption, font=fc, fill=0)
    cb = d.textbbox((qb[0], cy), caption, font=fc)
    assert cb[2] <= RIGHT, ('the caption', cb)
    f = pt_font(face, TEXT_PT)
    adv = f.getlength('M')
    tx = LEFT if data else x_left
    x_lim = qb[0] - q - round(GAP_MM * MM)
    cols = int((x_lim - tx) // adv)
    lp = round(f.size * LEADING)
    y = top - f.getbbox('T')[1]                                    # the first cap height level with the QR's top
    ins, at = [], []
    n = numbers(b, pages, apy)
    for para in paragraphs(b, pages, sheet, apy):
        if ins:
            y += round(lp * PARA_AIR)
        for hard in para:
            got = wrap(hard, cols, n)
            assert ' '.join(got) == hard, ('the wrap changed the words', hard)
            for ln in got:
                at.append((y, ln))
                ins.append(ln)
                y += lp

    def put_text(dd, x):
        for yy, ln in at:
            RP.draw_line(dd, x, yy, ln, f)
    if not data:
        tx = flush_left(put_text, x_left)                         # the text's leftmost ink at x_left
    put_text(d, tx)
    boxes = [d.textbbox((tx, yy), ln, font=f) for yy, ln in at]
    ib = (tx, min(bx[1] for bx in boxes), max(bx[2] for bx in boxes), max(bx[3] for bx in boxes))
    assert ib[2] <= x_lim, ('the instructions reach the QR', ib, x_lim)
    fk = pt_font('menlo', CODE_PT)
    kadv = fk.getlength('M')
    kx, ky0 = (LEFT if data else x_left), max(ib[3], cb[3])       # under both
    kcols = int((RIGHT - kx) // kadv)
    code = code_lines(grid_command(), kcols)
    grid = open(GRID_TO_PGM).read().rstrip('\n').split('\n')[-1]
    assert ''.join(code).replace('·', ' ') == f'python3 -c "{grid}"'
    ky = ky0 + round(CODE_AIR_MM * MM) - fk.getbbox('T')[1]
    klp = round(fk.size * CODE_LEADING)

    def put_code(dd, x):
        for i, ln in enumerate(code):
            RP.draw_line(dd, x, ky + i * klp, ln, fk, cell=kadv)
    if not data:
        kx = flush_left(put_code, x_left)                         # the code's leftmost ink at x_left
    put_code(d, kx)
    kboxes = [d.textbbox((kx, ky + i * klp), ln, font=fk) for i, ln in enumerate(code)]
    kb = (kx, min(bx[1] for bx in kboxes), max(bx[2] for bx in kboxes), max(bx[3] for bx in kboxes))
    assert kb[2] <= RIGHT and kb[3] <= BOTTOM, ('the code block', kb)
    assert ink_rows(im)[1] == max(kb[3], cb[3], ib[3], qb[3]) - 1 <= BOTTOM, 'ink outside the boxes'
    a = inked(np.array(im))

    def ink_left_mm(y0, y1):
        return round(int(np.flatnonzero(a[y0:y1].any(0))[0]) / MM, 2)
    rec = dict(header=list(head), header_box_mm=[round(v / MM, 1) for v in hb],
               header_ink_x_mm=[[round(v / MM, 2) for v in p] for p in hr['ink_x']],
               header_white_mm=[round(v / MM, 2) for v in hr['white']],
               block_ink_x_mm=[round(text_left / MM, 2), round((text_right + 1) / MM, 2)],
               qr=dict(name=meta['name'], version=meta['version'], modules=dark.shape[0],
                       module_mm=round(MODULE_DOTS / MM, 3), ink_box_mm=[round(v / MM, 1) for v in qb]),
               caption=caption, caption_box_mm=[round(v / MM, 1) for v in cb],
               instructions_box_mm=[round(v / MM, 1) for v in ib], instruction_lines=len(ins),
               instructions_ink_left_mm=ink_left_mm(ib[1], ib[3]),
               instruction_cols=cols, small_font_px=f.size, caption_font_px=fc.size,
               text_bottom_mm=round(text_bottom / MM, 1),
               code_box_mm=[round(v / MM, 1) for v in kb], code_lines=len(code), code_cols=kcols,
               code_ink_left_mm=ink_left_mm(kb[1], kb[3]),
               code_font_px=fk.size, bottom_air_mm=round((BOTTOM - ink_rows(im)[1]) / MM, 1),
               _im300=im300, _slide=slide, _qr_box=qb)
    if data:
        rec['data_layout'] = numcol
    else:
        rec['listing'] = listing_layout(lines, slide)
    return im, rec, ins + code


def listing_geometry(lines):
    """text_page's columns of sheet 1's listing: (the columns the type is
    sized to, the advance in 300-dpi pixels, the number column's first
    column, the longest line's columns, the listing's lines)."""
    body = [ln for ln in lines if LISTING.match(ln)]
    cols = min(96, max(RP.COLS, max(len(ln) for ln in lines if ln != RP.GAP_MARK)))
    adv = RP.font_for_width(RP.A4[0] - 2 * RP.MARGIN, cols).getlength('M')
    lead = min(len(ln) - len(ln.lstrip(' ')) for ln in body)
    return cols, adv, lead, max(map(len, body)), body


def listing_split(lines):
    """The dot column where sheet 1's code column starts (its left cell
    edge): slide_listing moves the ink left of it."""
    cols, adv, lead, w, _ = listing_geometry(lines)
    return math.floor(UP * (RP.MARGIN + (w - CL.CHECK) * adv))


def slide_listing(im, lines, x_left):
    """Sheet 1, the owner's sheet review of 2026-11-06 ("the left margin on
    the code block of page 1 is much larger [than on page 3]. make it the
    same as on page 3"): the listing's numbers and text, with the
    whole-file code under them, slid left so their leftmost ink sits at
    x_left (the R2 grid's left edge); the code column stays at the right
    margin, the type and every pixel of the glyphs as text_page drew them
    (doubled; until 2026-11-08 the PDF then stored the sheet grey, as JPEG;
    since, text_sheet makes it 1 bit, one_bit).  Refused
    unless the half column before the codes is blank and the listing's ink
    starts right of x_left.  -> the slide in dots."""
    cols, adv, lead, w, _ = listing_geometry(lines)
    split = listing_split(lines)                                   # the code column's left cell edge
    a = np.array(im)
    part = a[:, :split].copy()
    assert (part[:, split - round(UP * adv / 2):] == 255).all(), 'no air before the code column'
    s = int(np.flatnonzero(inked(part).any(0))[0]) - x_left
    assert s > 0 and (part[:, :s] == 255).all(), ('the listing already starts left of', x_left, s)
    a[:, :split] = 255
    a[:, :split - s] = part[:, s:]
    im.paste(Image.fromarray(a))
    return s


def listing_layout(lines, slide=0):
    """Where sheet 1's listing stands: the left edge of its number column,
    of its text and of its code column (the 4-glyph checks), in mm from the
    sheet's left edge (cell edges; the numbers and the text slid left by
    slide dots, slide_listing), the columns the type is sized to, the
    columns of air between the longest line and the codes, the listing's
    lines and the whole-file code (None when a.py does not print it)."""
    cols, adv, lead, w, body = listing_geometry(lines)
    tail = lines[lines.index(body[-1]) + 1:]
    whole = tail[1].strip() if tail[:1] == [RP.GAP_MARK] else None
    longest = max(len(ln.rstrip(' ')[:-CL.CHECK].rstrip(' ')) for ln in body)

    def mm(c, s=0):
        return round(((RP.MARGIN + c * adv) * UP - s) / MM, 2)
    return dict(type_cols=cols, number_left_mm=mm(lead, slide), text_left_mm=mm(lead + 3, slide),
                check_left_mm=mm(w - CL.CHECK), check_right_mm=mm(w), slide_mm=round(slide / MM, 2),
                air_cols=round(w - CL.CHECK - longest + slide / (UP * adv), 2), lines=len(body),
                whole_file_code=whole)


def r2_sheet(pbm, head, back=False):
    """An R2 page: the bitmap with the header in its top margin.  Since the
    owner's sheet review of 2026-11-06: the header aligned to the grid
    (BOOTSTRAP's ink from the grid's left edge, the page count and the date
    ending at its right edge, the stage centred between, draw_header), and
    on the back of a sheet (back) the bitmap translated left so the grid's
    white at the left and at the right swap, the gutter at the right as on
    sheet 2 ("indent on the page 4 should also be on the right side"); the
    grid's pixels unchanged, the PBM as gen.py wrote it.  The record's
    'vector' (since 2026-11-08, for print_vector): the header's glyphs
    (recorded_text) and the grid as a mask, one cell per module_dots (or the
    coarsest finer grid that is exact, mask_cells)."""
    im = Image.open(pbm).convert('1')
    assert im.size == PAGE, im.size
    src = np.array(im)
    g = json.load(open(os.path.splitext(pbm)[0] + '.json'))
    gx0, gx1 = g['x0_dots'], g['x0_dots'] + g['W'] * g['module_dots']
    xs = np.flatnonzero((~src).any(0))
    assert (int(xs[0]), int(xs[-1]) + 1) == (gx0, gx1), ('the ink is not the grid', xs[0], xs[-1])
    shift = gx0 - (PAGE[0] - gx1) if back else 0                     # dots to the left
    if shift:
        assert shift > 0 and src[:, :shift].all()
        moved = np.ones_like(src)
        moved[:, :PAGE[0] - shift] = src[:, shift:]
        assert (moved[:, gx0 - shift:gx1 - shift] == src[:, gx0:gx1]).all() and moved.sum() == src.sum()
        src = moved
        im = Image.fromarray(src)
    gy0, gy1 = g['y0_dots'], g['y0_dots'] + g['H'] * g['module_dots']
    ys = np.flatnonzero((~src).any(1))
    assert (int(ys[0]), int(ys[-1]) + 1) == (gy0, gy1), ('the ink is not the grid', ys[0], ys[-1])
    gbox = (gx0 - shift, gy0, gx1 - shift, gy1)
    pitch, cells = mask_cells(~src, gbox, g['module_dots'])
    with recorded_text() as log:
        hr = draw_header(im, head, 'menlo', gx0 - shift, gx1 - shift)
    hb = changed_box(src, im)
    out = np.array(im)
    m = np.zeros_like(src, dtype=bool)
    m[hb[1]:hb[3], hb[0]:hb[2]] = True
    assert (out[~m] == src[~m]).all() and (src[m]).all(), 'the header touched the grid'
    assert hb[3] <= g['y0_dots'] - 4 * g['module_dots'], ('the header is too close to the grid', hb)
    return im, dict(header=list(head), header_box_mm=[round(v / MM, 1) for v in hb],
                    header_ink_x_mm=[[round(v / MM, 2) for v in p] for p in hr['ink_x']],
                    header_white_mm=[round(v / MM, 2) for v in hr['white']],
                    grid_x_mm=[round((gx0 - shift) / MM, 2), round((gx1 - shift) / MM, 2)],
                    grid_top_mm=round(g['y0_dots'] / MM, 1), shift_dots=-shift, back=back,
                    pbm_sha256=sha(open(pbm, 'rb').read()),
                    vector=dict(glyphs=glyphs(log, im), masks=[dict(what='R2 grid', bits=cells, box=gbox, pitch=pitch,
                                                                    module_dots=g['module_dots'])]))


def build(upper, date, qr_dir=QR_DIR):
    """The four stage 1-3 sheets -> (images, record); refused (check_words)
    when WORDS is not the pinned set.  The record carries numbers (numbers()
    of the build) and words (check_words': their sha256 and the pin's day)
    since 2026-11-08 evening.  qr_dir (since 2026-11-08 night, card 13): the
    folder of the QR codes and their qr.json, default stage1/qr/."""
    b = json.load(open(os.path.join(upper, 'build.json')))
    pages = json.load(open(os.path.join(upper, 'pages.json')))
    r2 = os.path.join(upper, 'r2')
    n_r2 = 0
    while os.path.exists(os.path.join(r2, f'page_p{n_r2}.pbm')):
        n_r2 += 1
    assert n_r2 == pages['pages'] == b['r2_pages']
    words = check_words()                              # since 2026-11-08 evening: the words as pinned, or refused
    heads = headers(date, n_r2, pages['blocks_needed'])
    inp = qr_inputs(upper)
    qa = load_qr('qr-a', inp['qr-a'], os.path.join(upper, 'a.py'), qr_dir)
    qd = load_qr('qr-d', inp['qr-d'], os.path.join(upper, 'data.txt'), qr_dir)
    apy = open(os.path.join(upper, 'a.py')).read()
    l3 = open(os.path.join(upper, 'leaf3.txt'), encoding='utf-8').read().split('\n')
    l4 = open(os.path.join(upper, 'leaf4.txt'), encoding='utf-8').read().split('\n')
    assert l3[0].startswith('VOLUME {V}  R1 LEAF 3') and l3[1] == ''
    assert l4[0] == RP.DATA_MARK and l4[1].startswith('VOLUME {V}  R1 LEAF 4') and l4[2] == ''
    l3, l4 = l3[1:], [l4[0]] + l4[2:]                  # the identity lines out, the text unchanged
    while l3[-1] == '':
        l3.pop()
    while l4[-1] == '':
        l4.pop()
    ent = [ln.split() for ln in open(os.path.join(upper, 'codes.txt')).read().split('\n')
           if ENTRY.fullmatch(ln)]
    n_a = b['apy_lines']
    assert len(ent) in (n_a, n_a + 1) and [int(n) for n, _ in ent] == list(range(1, len(ent) + 1)), len(ent)
    assert len(ent) + 1 == b['first_data_line'], ('the self-dump entries and the first prompt disagree', len(ent), b['first_data_line'])
    want = [w for _, c in ent[n_a:] for w in (RP.GAP_MARK, c)]     # the whole-file code, when a.py prints it
    got = [ln.lstrip(' ') for ln in l3[1 + n_a:]]
    assert got == want, ('leaf3.txt and codes.txt disagree on the whole-file line', got, want)
    gutter = json.load(open(os.path.join(r2, 'page_p0.json')))['x0_dots']   # sheet 3's grid, its left edge
    n = numbers(b, pages, apy)                        # since 2026-11-08 evening derived (until then PIN)
    s1, r1, i1 = text_sheet(l3, 'menlo', False, heads[0], qd, WORDS['caption_sheet1'].format(**n), b, pages, 1, apy,
                            x_left=gutter)
    s2, r2r, i2 = text_sheet(l4[1:], 'andale', True, heads[1], qa, WORDS['caption_sheet2'].format(**n), b, pages, 2,
                             apy)
    sheets, recs = [s1, s2], [r1, r2r]
    for p in range(n_r2):                              # sheet 3 + p; an even sheet is a back (duplex)
        im, rec = r2_sheet(os.path.join(r2, f'page_p{p}.pbm'), heads[2 + p], back=(3 + p) % 2 == 0)
        sheets.append(im)
        recs.append(rec)
    return sheets, dict(sheets=recs, instructions={'sheet 1': i1, 'sheet 2': i2}, numbers=n, words=words,
                        grid_to_pgm_sha256=sha(open(GRID_TO_PGM, 'rb').read()),
                        qr={k: json.load(open(os.path.join(qr_dir, 'qr.json')))[k] for k in ('qr-a', 'qr-d')})
