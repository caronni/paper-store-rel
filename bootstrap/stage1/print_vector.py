"""print_vector.py -- print-DATE-vector.pdf, the compact print of stages 1-4
(since 2026-11-08), beside the 600 dpi bitmap print print-DATE.pdf, which
stays the file of record.

The same six pages at the same places: every glyph the bitmap print's
sheets got from Pillow is set as vector text in the same face, size and
baseline origin (print_sheets.recorded_text and glyph_run on sheets 1-4:
the listing, the data sheet, the headers, captions, instructions and grid
command; make_sheets_v2.strip_glyphs for the stage-4 margin headers, turned
as the strips are), and every bitmap as an image mask of whole cells scaled
to its dots: the QR codes one cell a module (14 dots), the R2 grids one cell
a module (12 dots) and the stage-4 fields one cell a code cell (3 dots), each
the coarsest grid that is exact (print_sheets.mask_cells).

Route: one PostScript page each (page_ps; the user space in device dots, y
down, so a mask's corners and the glyphs' origins are the bitmap print's
numbers), then ghostscript's pdfwrite over the six (write_pdf, through
bootstrap/gs.py's pdfwrite since 2026-11-08) with GS_OPTIONS
'-dOmitInfoDate -dOmitID -dOmitXMP' (no date, no file ID, no XMP: the same
file every run) and a Fontmap naming the faces' files, so the faces are
embedded as subsets: Menlo-Regular from /System/Library/Fonts/Menlo.ttc
through the entry's /SubfontID 0 (ghostscript reads the collection itself,
nothing extracted), AndaleMono from its .ttf.  Each glyph is shown by its
PostScript name (GLYPH_NAMES; a name the face lacks stops the job), each
line by xyshow with the pen moves Pillow's layout made.

The checks (check): each vector page rendered by ghostscript at 600 dpi
against the bitmap print's page (1 bit since 2026-11-08): the mask regions
pixel-identical; per glyph and per text line (the glyphs of one baseline)
the ink box inside the glyph's window (its advance by its ascent and
descent; for the glyph, TOL_DOTS in from each end of the advance, where a
neighbour's edge may reach, and the dots another glyph's window covers
left out) the same to
TOL_DOTS on each side, ink in both or in neither (a moved, missing or wrong
glyph fails); no ink outside the windows and the
masks in either; the fraction of differing dots per page reported (the
glyph edges: Pillow's hinted 300 dpi antialiased render thresholded at
128, or its 600 dpi mono render, or the stage-4 strips' dither, against
ghostscript's outlines).  The exactness of the masks depends on the RIP
scaling a cell by a whole number of its dots.

  build(pages, bitmaps, out_pdf) -> record    (make_sheets_v2.build calls it)
"""
import hashlib
import os
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import gs as GH  # noqa: E402  (bootstrap/gs.py, 2026-11-08: GS, GS_OPTIONS, render, pdfwrite)
import print_sheets as PS  # noqa: E402

DPI = 600
PT = 72 / DPI                            # 0.12 pt a dot
TOL_DOTS = 4                             # a glyph's or line's ink box edge may move this far: 0.17 mm, two
                                         # pixels of the 300 dpi render sheets 1 and 2 are doubled from
# the faces' PostScript names, by (file, face index); a Fontmap entry each
FACES_PS = {('/System/Library/Fonts/Menlo.ttc', 0): 'Menlo-Regular',
            ('/System/Library/Fonts/Supplemental/Andale Mono.ttf', 0): 'AndaleMono'}
_ASCII = ('space exclam quotedbl numbersign dollar percent ampersand quotesingle parenleft parenright asterisk plus '
          'comma hyphen period slash zero one two three four five six seven eight nine colon semicolon less equal '
          'greater question at A B C D E F G H I J K L M N O P Q R S T U V W X Y Z bracketleft backslash '
          'bracketright asciicircum underscore grave a b c d e f g h i j k l m n o p q r s t u v w x y z braceleft '
          'bar braceright asciitilde').split()
GLYPH_NAMES = {**{chr(32 + i): n for i, n in enumerate(_ASCII)}, '·': 'periodcentered'}
CODES = {ch: (ord(ch) if ord(ch) < 127 else 128 + i) for i, ch in enumerate(sorted(GLYPH_NAMES))}


def sha(p: str) -> str:
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def num(v: float) -> str:
    s = f'{v:.4f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def face_name(g: dict) -> str:
    key = (g['font'], g['index'])
    assert key in FACES_PS, ('a face print_vector has no PostScript name for', key)
    return FACES_PS[key]


def fontmap(path: str) -> None:
    """The Fontmap ghostscript reads with -sFONTMAP: each face's name to its
    file, the collection's face by /SubfontID."""
    with open(path, 'w') as f:
        for (src, idx), name in sorted(FACES_PS.items()):
            assert os.path.exists(src), src
            f.write(f'/{name} << /Path ({src}) /SubfontID {idx} >> ;\n' if src.endswith('.ttc')
                    else f'/{name} ({src}) ;\n')


def prologue(used: dict) -> list:
    """Each face of used (name -> the characters shown in it) re-encoded to
    CODES as /V-<name>, refused when a glyph name it is shown by is missing
    from the face."""
    enc = ' '.join(f'dup {CODES[ch]} /{n} put' for ch, n in sorted(GLYPH_NAMES.items()))
    out = [f'/VEnc 256 array 0 1 255 {{1 index exch /.notdef put}} for {enc} def']
    for n, chars in sorted(used.items()):
        out += [f'/{n} findfont dup length dict begin {{1 index /FID ne {{def}} {{pop pop}} ifelse}} forall',
                '/Encoding VEnc def currentdict end',
                f'dup /CharStrings get [{" ".join("/" + GLYPH_NAMES[c] for c in sorted(chars))}] '
                '{2 copy known {pop} {(print_vector: glyph missing from the face: ) print == flush '
                '/print_vector cvx /undefined signalerror} ifelse} forall pop',
                f'/V-{n} exch definefont pop']
    return out


def runs(glyphs: list) -> list:
    """The glyphs in drawing order cut into runs of one face, size, turn and
    baseline (a text line, or the part of one): [(key, [glyph])]."""
    out = []
    for g in glyphs:
        base = round(g['y'] if g['m'][1] == 0 else g['x'], 3)          # the coordinate across the baseline
        key = (face_name(g), round(g['em'], 6), tuple(g['m']), base)
        if out and out[-1][0] == key and len(out[-1][1]) < 120:
            out[-1][1].append(g)
        else:
            out.append((key, [g]))
    return out


def page_ps(glyphs: list, masks: list, page_wh: tuple, title: str) -> str:
    """One page: the user space in dots, y down; each run by xyshow, each
    mask as an imagemask of its cells scaled onto its box."""
    w, h = page_wh
    used = {}
    for g in glyphs:
        assert g['ch'] in GLYPH_NAMES, ('a character print_vector cannot name', g['ch'])
        used.setdefault(face_name(g), set()).add(g['ch'])
    out = ['%!PS-Adobe-3.0', f'%%Title: {title}', '%%Creator: bootstrap/stage1/print_vector.py', '%%LanguageLevel: 2',
           f'%%BoundingBox: 0 0 {round(w * PT)} {round(h * PT)}', '%%Pages: 1', '%%EndComments',
           f'<< /PageSize [{num(w * PT)} {num(h * PT)}] /HWResolution [{DPI} {DPI}] >> setpagedevice',
           *prologue(used), '%%Page: 1 1', f'0 {num(h * PT)} translate {num(PT)} {num(-PT)} scale', '0 setgray']
    for (name, em, m, _), gs in runs(glyphs):
        mat = ' '.join(num(em * v) for v in m)
        hexs = ''.join(f'{CODES[g["ch"]]:02x}' for g in gs)
        moves = []
        for a, b in zip(gs, gs[1:] + [None]):
            moves += [b['x'] - a['x'], b['y'] - a['y']] if b else [a['adv'] * m[0], a['adv'] * m[1]]
        out += [f'/V-{name} findfont [{mat} 0 0] makefont setfont {num(gs[0]["x"])} {num(gs[0]["y"])} moveto',
                f'<{hexs}> [{" ".join(num(v) for v in moves)}] xyshow']
    for k in masks:
        cells = np.asarray(k['bits'], bool)
        ch_, cw = cells.shape
        x0, y0, x1, y1 = k['box']
        assert (x1 - x0, y1 - y0) == (cw * k['pitch'], ch_ * k['pitch']), (k['what'], k['box'], cells.shape)
        hx = np.packbits(cells, axis=1).tobytes().hex()
        out += [f'% {k["what"]}: {cw} x {ch_} cells of {k["pitch"]} dots',
                f'gsave {x0} {y0} translate {x1 - x0} {y1 - y0} scale',
                f'{cw} {ch_} true [{cw} 0 0 {ch_} 0 0] currentfile /ASCIIHexDecode filter imagemask',
                *(hx[i:i + 128] for i in range(0, len(hx), 128)), '>', 'grestore']
    out += ['showpage', '%%EOF', '']
    return '\n'.join(out)


def write_pdf(ps_files: list, out_pdf: str, tmp: str) -> None:
    """The pages through ghostscript's pdfwrite, the faces embedded as subsets,
    the masks lossless and not downsampled, Flate (the stage-4 fields are
    random to a coder: 0.9 MB each under pdfwrite's default CCITT G4, half
    under Flate, measured 2026-11-08), the pages not turned (pdfwrite's
    AutoRotatePages would turn the stage-4 pages, whose text all runs up)."""
    fm = os.path.join(tmp, 'Fontmap')
    fontmap(fm)
    GH.pdfwrite(ps_files, out_pdf, options=GH.VECTOR, fontmap=fm)   # the switches in the order of record


def render_ink(pdf: str, tmp: str) -> list:
    """Every page of pdf rendered by ghostscript at DPI, 1 bit as gs_check
    reads it: ink where the grey is below 128."""
    d = os.path.join(tmp, 'render')
    os.makedirs(d)
    GH.render(pdf, DPI, 'pgmraw', f'{d}/p%03d.pgm', options=('-dInterpolateControl=0',))
    return [np.array(Image.open(os.path.join(d, f))) < 128 for f in sorted(os.listdir(d))]


def window(g: dict, shape: tuple, inset: float = 0) -> tuple:
    """The glyph's window in dots, x0 y0 x1 y1: its advance (less inset at
    each end) by its ascent and descent, turned with it, clipped to the page."""
    m = g['m']
    pts = [(g['x'] + u * m[0] + v * m[2], g['y'] + u * m[1] + v * m[3])
           for u in (inset, g['adv'] - inset) for v in (-g['desc'], g['asc'])]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (max(0, int(np.floor(min(xs)))), max(0, int(np.floor(min(ys)))),
            min(shape[1], int(np.ceil(max(xs)))), min(shape[0], int(np.ceil(max(ys)))))


def ink_box(a: np.ndarray, w: tuple, own: np.ndarray = None):
    """The ink box x0 y0 x1 y1 of a inside the window w (own: only where
    own is True), None when blank."""
    s = a[w[1]:w[3], w[0]:w[2]]
    if own is not None:
        s = s & own[w[1]:w[3], w[0]:w[2]]
    ys, xs = np.flatnonzero(s.any(1)), np.flatnonzero(s.any(0))
    if not len(ys):
        return None
    return (w[0] + int(xs[0]), w[1] + int(ys[0]), w[0] + int(xs[-1]) + 1, w[1] + int(ys[-1]) + 1)


def delta(a, b) -> int:
    return max(abs(p - q) for p, q in zip(a, b))


def check(page: dict, bitmap: np.ndarray, vector: np.ndarray) -> dict:
    """One page: bitmap and vector as ink (True), the page's glyphs and masks."""
    assert bitmap.shape == vector.shape, (bitmap.shape, vector.shape)
    covered = np.zeros(bitmap.shape, bool)
    mask_diff = []
    for k in page['masks']:
        x0, y0, x1, y1 = k['box']
        mask_diff.append(int((bitmap[y0:y1, x0:x1] != vector[y0:y1, x0:x1]).sum()))
        covered[y0:y1, x0:x1] = True
    gd, missing, lines = [], [], {}
    wins = [window(g, bitmap.shape) for g in page['glyphs']]
    count = np.zeros(bitmap.shape, np.uint8)
    for w in wins:
        count[w[1]:w[3], w[0]:w[2]] += 1
    own = count == 1                      # a glyph's box from the dots no other glyph's window covers
    for g, w in zip(page['glyphs'], wins):
        covered[w[1]:w[3], w[0]:w[2]] = True
        wi = window(g, bitmap.shape, TOL_DOTS)    # a neighbour's edge reaching into the cell left out
        a, b = ink_box(bitmap, wi, own), ink_box(vector, wi, own)
        if (a is None) != (b is None):
            missing.append((g['ch'], round(g['x'], 1), round(g['y'], 1), a, b))
        elif a is not None:
            gd.append(delta(a, b))
        key = (tuple(g['m']), round(g['y'] if g['m'][1] == 0 else g['x'], 3))
        lw = lines.get(key)
        lines[key] = w if lw is None else (min(lw[0], w[0]), min(lw[1], w[1]), max(lw[2], w[2]), max(lw[3], w[3]))
    ld = []
    for w in lines.values():
        a, b = ink_box(bitmap, w), ink_box(vector, w)
        ld.append(None if (a is None) != (b is None) else 0 if a is None else delta(a, b))
    diff = int((bitmap != vector).sum())
    rec = dict(masks=[dict(what=k['what'], cells=list(np.asarray(k['bits']).shape[::-1]), pitch=k['pitch'],
                           module_dots=k.get('module_dots', k['pitch']), box=list(k['box']), differing=d)
                      for k, d in zip(page['masks'], mask_diff)],
               glyphs=len(page['glyphs']), glyph_box_max_delta=max(gd, default=0), glyphs_missing=missing,
               lines=len(ld), lines_same_box=sum(v == 0 for v in ld),
               line_box_max_delta=max((v for v in ld if v is not None), default=0),
               lines_missing=sum(v is None for v in ld),
               ink_outside=[int((bitmap & ~covered).sum()), int((vector & ~covered).sum())],
               differing=diff, differing_fraction=diff / bitmap.size, differing_of_ink=diff / max(1, int(bitmap.sum())),
               ink=[int(bitmap.sum()), int(vector.sum())])
    rec['ok'] = (not any(mask_diff) and not missing and rec['glyph_box_max_delta'] <= TOL_DOTS
                 and rec['line_box_max_delta'] <= TOL_DOTS and not rec['lines_missing']
                 and rec['ink_outside'] == [0, 0])
    return rec


def build(pages: list, bitmaps: list, out_pdf: str, ps_dir: str = None) -> dict:
    """pages: per page dict(glyphs, masks) (the 'vector' records of
    print_sheets and make_sheets_v2); bitmaps: the bitmap print's pages (1
    bit, PIL); out_pdf: print-DATE-vector.pdf; ps_dir: where the PostScript
    pages are kept (default: a temporary directory).  -> the record, every
    page checked (check) and refused unless each passes."""
    assert len(pages) == len(bitmaps)
    with tempfile.TemporaryDirectory() as tmp:
        d = ps_dir or os.path.join(tmp, 'ps')
        os.makedirs(d, exist_ok=True)
        files = []
        for i, (p, im) in enumerate(zip(pages, bitmaps), 1):
            assert im.mode == '1' and im.size == PS.PAGE, (i, im.mode, im.size)
            f = os.path.join(d, f'page{i:02d}.ps')
            open(f, 'w', encoding='ascii').write(page_ps(p['glyphs'], p['masks'], im.size,
                                                         f'{os.path.basename(out_pdf)} p{i}'))
            files.append(f)
        write_pdf(files, out_pdf, tmp)
        got = render_ink(out_pdf, tmp)
    assert len(got) == len(bitmaps), (len(got), len(bitmaps))
    recs = [dict(page=i, **check(p, ~np.array(im), v)) for i, (p, im, v) in enumerate(zip(pages, bitmaps, got), 1)]
    bad = [r for r in recs if not r['ok']]
    assert not bad, ('print_vector: the vector pages are not the print', bad)
    return dict(pages=recs, bytes=os.path.getsize(out_pdf), sha256=sha(out_pdf), tol_dots=TOL_DOTS, dpi=DPI)
