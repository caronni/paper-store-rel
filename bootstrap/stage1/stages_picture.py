"""stages_picture.py -- the picture of the bootstrap chain, one page per stage,
from a print set (2026-12-03): docs/images/bootstrap-stages.png, which the
public front page shows, made from the print set's own bitmap print.

Until 2026-12-03 the picture was composed by hand (2026-10-28, from the
print of 2026-10-23, docs/images/README.md's recipe); this tool makes it
in that picture's layout from any print set of bootstrap/rebuild_v2.py,
on request.  The owner, 2026-12-03: "in the bootstrap or cookbook, add an
optional step on how to regenerate the docs/images/bootstrap-stages.png
image".

The four panes are pages of the set's print-DATE.pdf (the bitmap print, the
file of record): page 1 (the a.py listing, sheet 1), page 2 (the data
sheet, sheet 2), page 3 (the first R2 page) and the first archive page
(stage 4), whose number is 3 + the set's count of R2 pages
(stage1/upper/pages.json).  Each is rasterized by Ghostscript at --dpi
(bootstrap/gs.py's render, pnggray, -dInterpolateControl=0) and pasted at
its rendered size on whole pixels; nothing is resampled.  At the default
200 dpi a stage-4 cell (3 dots at 600 dpi) is one pixel, so the archive
pane holds the page's cells exactly and can be read back by the receiver
(the owner, 2026-12-02: "render them at 200dpi instead?"); at 120 dpi, the
hand-made picture's, it cannot.

--release-text TEXT: a picture that ships inside a release cannot show that
release's own commit in the archive page's margin header (the owner,
2026-12-02: "using literal <release 2 id> with the brackets").  With it the
archive pane is not taken from the PDF: the first page of the stage-4
volume the set was built from (the set's prov/stage4-sheets.prov.json names
its manifest and sha256) is headed again by make_sheets_v2's own functions
(stage4_header, stage4_end, margin_header with HEAD4_CLOSER and both
columns), the header's start the words of print_sheets.WORDS
['header_stage4'] with TEXT in the place of the commit's 8 hex, its middle
and end as the set has them (the row and q from the volume's manifest, the
set's date), written as a one-page PDF by make_sheets_v2.save_pdf and
rasterized by the same Ghostscript path.  margin_header refuses a header
that does not fit, and its refusal stops the tool.  Whenever the volume is
at hand the tool first heads the page with the set's own commit hex (read
from the set's MANIFEST.txt) by the same path and requires the render to
equal the PDF's page pixel for pixel, so the path is the print's own; a
difference stops the tool.

The layout is the hand-made picture's, measured from its file (4,168 x
1,513 px at 120 dpi), scaled by dpi/120 and rounded to whole pixels: white
ground; 39 px of white left and right, 19 above; each pane in a frame of
grey 170, 1 px (scaled, at least 1); 38 px between two frames; under each
pane a label in Helvetica 36 px (the system's /System/Library/Fonts/
Helvetica.ttc, face 0), its origin at the pane's left edge, 16 px below the
pane; 38 px of white under the labels' lowest ink.

The output is a PNG of at most 32 greys: the panes' levels (black and white),
the frame's grey 170 and the labels' antialiasing levels mapped to the
nearest of evenly spaced greys, so pure black and pure white stay exact.
The file is read back, the four panes cut out, and each must equal the
render pasted there, pixel for pixel; a mismatch removes the file and stops.
When the dpi is a multiple of 200 and the volume is at hand, the archive
pane is also compared with the volume's cells (a cell N/200 pixels wide,
each pixel taken by the cell its centre falls in) and the count of cells it
holds exactly is printed; for a pane taken from the print it must be all of
them.  The tool prints the set and the PDF's sha256, the pages, the dpi, the
text, the picture's size and sha256, the checks, and the line for
docs/images/README.md's row of the picture.  It changes no tracked file but
--out; the default --out is a build output, and the tree's picture changes
only when --out names docs/images/bootstrap-stages.png.

  PYTHONPATH=src:. env/bin/python bootstrap/stage1/stages_picture.py [--print DIR] [--dpi N] [--release-text TEXT] [--out FILE]
"""
import glob
import hashlib
import json
import os
import re
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.dirname(HERE)
ROOT = os.path.dirname(BOOT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(BOOT, 'pages'))
sys.path.insert(0, BOOT)
import cli  # noqa: E402  (bootstrap/cli.py: unknown flags refused, --help writes nothing)
import gs as GH  # noqa: E402  (bootstrap/gs.py: the one door to ghostscript)
import paths  # noqa: E402  (bootstrap/paths.py: the build folders)

OUT = os.path.join(paths.BUILD, 'picture', 'bootstrap-stages.png')
CASE = 'upper'                           # the case the print is made of (make_sheets_v2.CASE)
REF_DPI = 120                            # the hand-made picture of 2026-10-28, measured from its file
REF = dict(margin=39, frame=1, gap=38, top=19, label_px=36, label_dy=16, under=38)
FRAME_GREY = 170
GREYS = 32
HELVETICA = ('/System/Library/Fonts/Helvetica.ttc', 0)
LABELS = ('1  the typed program (sheet 1)', '2  the data sheet (sheet 2)',
          '3  the first R2 page, for phone photos', '4  the first archive page, for flatbed scans')
GS_OPTIONS = ('-dInterpolateControl=0',)


def sha_file(p: str) -> str:
    return paths.sha256_file(p)


def shown(p: str) -> str:
    """p relative to the repository when inside it, else as given."""
    a = os.path.realpath(p)
    root = os.path.realpath(ROOT)
    return os.path.relpath(a, root) if a.startswith(root + os.sep) else p


def scaled(v: int, dpi: int) -> int:
    """v pixels of the 120-dpi picture at dpi, rounded half up."""
    return int(v * dpi / REF_DPI + 0.5)


def geometry(pw: int, ph: int, dpi: int) -> dict:
    """The layout for four panes of pw x ph pixels at dpi, all but the
    height (which follows the labels' ink): the panes' top left corners,
    the frame's width, the picture's width, the labels' origins and size."""
    m, g, t = scaled(REF['margin'], dpi), scaled(REF['gap'], dpi), scaled(REF['top'], dpi)
    f = max(1, scaled(REF['frame'], dpi))
    xs = [m + f + i * (pw + 2 * f + g) for i in range(4)]
    y = t + f
    return dict(panes=[(x, y) for x in xs], frame=f, width=2 * m + 4 * (pw + 2 * f) + 3 * g,
                labels=[(x, y + ph + scaled(REF['label_dy'], dpi)) for x in xs],
                label_px=scaled(REF['label_px'], dpi), under=scaled(REF['under'], dpi), pane=(pw, ph))


def label_font(px: int):
    path, index = HELVETICA
    if not os.path.isfile(path):
        raise SystemExit(f'stages_picture.py: the labels are set in Helvetica, and {path} is not on this system')
    return ImageFont.truetype(path, px, index=index)


def compose(renders: list, dpi: int, font=None) -> tuple:
    """The picture (uint8, 0 = black) of four renders (uint8 arrays of one
    size) at dpi: each pasted unresampled in its frame, the labels under
    them.  -> (picture, geometry with 'height')."""
    assert len(renders) == 4
    ph, pw = renders[0].shape
    if any(r.shape != (ph, pw) for r in renders):
        raise SystemExit(f'stages_picture.py: the four renders differ in size: {[r.shape[::-1] for r in renders]}')
    geo = geometry(pw, ph, dpi)
    font = font or label_font(geo['label_px'])
    band_top = geo['labels'][0][1] - geo['label_px']
    band = Image.new('L', (geo['width'], band_top + 4 * geo['label_px']), 255)
    d = ImageDraw.Draw(band)
    for (x, y), t in zip(geo['labels'], LABELS):
        d.text((x, y), t, font=font, fill=0)
    b = np.array(band)
    rows = np.flatnonzero((b[band_top:] < 255).any(1)) + band_top
    height = int(rows[-1]) + 1 + geo['under']
    assert height <= b.shape[0], 'the label band is too short'
    pic = b[:height].copy()
    f = geo['frame']
    for (x, y), r in zip(geo['panes'], renders):
        pic[y - f:y + ph + f, x - f:x + pw + f] = FRAME_GREY
        pic[y:y + ph, x:x + pw] = r
    geo.update(height=height, label_ink_rows=[int(rows[0]), int(rows[-1]) + 1])
    return pic, geo


def grey_levels(pic: np.ndarray, keep: set, n: int = GREYS) -> list:
    """At most n greys for pic: every level in keep (black, white, the frame,
    the panes' levels) and, when pic has more than n levels, evenly spaced
    greys for the rest."""
    have = set(np.unique(pic).tolist())
    keep = set(keep) | {0, 255}
    if len(keep) > n:
        raise SystemExit(f'stages_picture.py: {len(keep)} levels must stay exact, more than {n} greys')
    if len(have | keep) <= n:
        return sorted(have | keep)
    free, spaced = n - len(keep), set()
    for k in range(1, 256):              # k greys evenly spaced between black and white, the finest that fits
        cand = {round(i * 255 / (k + 1)) for i in range(1, k + 1)} - keep
        if len(cand) > free:
            break
        spaced = cand
    return sorted(keep | spaced)


def reduce(pic: np.ndarray, levels: list) -> np.ndarray:
    """Each pixel to the nearest of levels (ties to the darker); a level maps to itself."""
    lv = np.array(levels)
    lut = np.array([lv[np.argmin(np.abs(lv - v))] for v in range(256)], np.uint8)
    return lut[pic]


def write_png(path: str, pic: np.ndarray, levels: list) -> None:
    """pic (each pixel one of levels) as a palette PNG of len(levels) greys."""
    index = np.zeros(256, np.uint8)
    for i, v in enumerate(levels):
        index[v] = i
    im = Image.fromarray(index[pic], 'P')
    im.putpalette([c for v in levels for c in (v, v, v)])
    im.save(path, optimize=True)


def read_back(path: str) -> np.ndarray:
    return np.array(Image.open(path).convert('L'))


def check_back(path: str, pic: np.ndarray, placed: list) -> list:
    """The written file against what was meant: the whole picture, and each
    pane cut out against its render.  A mismatch removes the file and stops.
    -> the panes' results."""
    got = read_back(path)
    bad = []
    if got.shape != pic.shape:
        bad.append(f'size {got.shape[::-1]}, meant {pic.shape[::-1]}')
    else:
        res = []
        for k, ((x, y), r) in enumerate(placed, 1):
            cut = got[y:y + r.shape[0], x:x + r.shape[1]]
            n = int((cut != r).sum())
            res.append(n)
            if n:
                bad.append(f'pane {k}: {n} pixels differ from its render')
        if (got != pic).any():
            bad.append(f'{int((got != pic).sum())} pixels differ from the picture composed')
        levels = len(np.unique(got))
        if levels > GREYS:
            bad.append(f'{levels} greys, more than {GREYS}')
    if bad:
        os.remove(path)
        raise SystemExit(f'stages_picture.py: {path} read back is not the picture; removed: ' + '; '.join(bad))
    return res


def render_page(pdf: str, page: int, dpi: int) -> np.ndarray:
    """Page page of pdf rasterized by ghostscript at dpi, grey (pnggray, no interpolation)."""
    with tempfile.TemporaryDirectory() as t:
        out = os.path.join(t, 'p.png')
        GH.render(pdf, dpi, 'pnggray', out, first=page, last=page, options=GS_OPTIONS)
        return np.array(Image.open(out).convert('L'))


def release_hex(manifest_txt: str) -> str:
    """The commit's 8 hex in the stage-4 headers of a set's MANIFEST.txt
    (the lines that quote the header's start, print_sheets.WORDS)."""
    import print_sheets as PS
    pre, post = PS.WORDS['header_stage4'][0].split('{commit}')
    found = set(re.findall("'" + re.escape(pre) + r'([0-9a-f]{8})' + re.escape(post) + "'", open(manifest_txt).read()))
    if len(found) != 1:
        raise SystemExit(f'stages_picture.py: {manifest_txt} quotes the stage-4 header\'s release {len(found)} ways '
                         f'({sorted(found)}), not one')
    return found.pop()


def read_set(d: str) -> dict:
    """What the picture needs of the print set d: the bitmap print, its date,
    the archive page's number, the release hex of its headers, and the
    stage-4 volume it was built from (None, with the reason, when absent)."""
    d = os.path.realpath(d)
    if not os.path.isdir(d):
        raise SystemExit(f'stages_picture.py: no print set at {d} (bootstrap/rebuild_v2.py builds one)')
    pdfs = [p for p in glob.glob(os.path.join(d, 'print-*.pdf')) if re.fullmatch(r'print-\d{4}-\d\d-\d\d\.pdf',
                                                                               os.path.basename(p))]
    if len(pdfs) != 1:
        raise SystemExit(f'stages_picture.py: {d} holds {len(pdfs)} bitmap prints print-DATE.pdf, not one')
    pdf = pdfs[0]
    date = os.path.basename(pdf)[6:16]
    pj = os.path.join(d, 'stage1', CASE, 'pages.json')
    if not os.path.isfile(pj):
        raise SystemExit(f'stages_picture.py: {pj} is missing (the set\'s count of R2 pages)')
    n_r2 = int(json.load(open(pj))['pages'])
    rec = dict(dir=d, pdf=pdf, date=date, n_r2=n_r2, archive_page=2 + n_r2 + 1, pdf_sha256=sha_file(pdf),
               pdf_bytes=os.path.getsize(pdf), pages=GH.page_count(pdf))
    if rec['pages'] < rec['archive_page']:
        raise SystemExit(f"stages_picture.py: {pdf} has {rec['pages']} pages, the archive page would be "
                         f"{rec['archive_page']}")
    rec['hex'] = release_hex(os.path.join(d, 'MANIFEST.txt'))
    rec['vol'], rec['vol_note'] = None, None
    pv = os.path.join(d, 'prov', 'stage4-sheets.prov.json')
    if not os.path.isfile(pv):
        rec['vol_note'] = f'{shown(pv)} is missing'
        return rec
    ins = [i for i in json.load(open(pv))['inputs'] if os.path.basename(i['path']) == 'manifest.json']
    if len(ins) != 1:
        rec['vol_note'] = f'{shown(pv)} names {len(ins)} volume manifests'
        return rec
    man = os.path.join(ROOT, ins[0]['path'])
    if not os.path.isfile(man):
        rec['vol_note'] = f"the volume {os.path.dirname(ins[0]['path'])} is not on this machine"
    elif sha_file(man) != ins[0]['sha256']:
        rec['vol_note'] = f"{ins[0]['path']} is not the manifest the set was built from (sha256)"
    else:
        rec['vol'] = os.path.dirname(man)
        n4 = len(json.load(open(man))['pages'])
        if rec['pages'] != 2 + n_r2 + n4:
            raise SystemExit(f"stages_picture.py: {pdf} has {rec['pages']} pages, not 2 + {n_r2} R2 + {n4} stage-4")
    return rec


def first_page(vol: str) -> tuple:
    """The volume's manifest and its first page's dots (1 = ink), checked as
    make_sheets_v2.stage4_pages checks them."""
    import make_sheets_v2 as MS
    man = json.load(open(os.path.join(vol, 'manifest.json')))
    pg = man['pages'][0]
    g = np.load(os.path.join(vol, pg['gt']))
    assert MS.sha(os.path.join(vol, pg['ps'])) == pg['ps_sha256'], 'the page PostScript is not the manifest\'s'
    assert hashlib.sha256(g.tobytes()).hexdigest() == pg['gt_sha256'], 'the GT is not the manifest\'s'
    a = np.load(os.path.join(vol, f"page{pg['page']:03d}.k.npy"))
    bits = np.unpackbits(g, axis=1, bitorder=pg['gt_bitorder'])
    oy, ox = man['origin_dots_yx']
    h, w = bits.shape
    assert (a[oy:oy + h, ox:ox + w] == bits).all() and a.sum() == bits.sum(), 'the page is not its GT'
    return man, a


def headed_render(vol: str, date: str, set_hex: str, text: str | None, dpi: int) -> tuple:
    """The volume's first page headed by make_sheets_v2 (the start with text
    in the place of the commit's 8 hex, or set_hex's own start when text is
    None), written as a one-page PDF as the print's pages are, and rendered
    at dpi.  -> (render, the header's three parts)."""
    import make_sheets_v2 as MS
    import print_sheets as PS
    man, a = first_page(vol)
    start, middle = MS.stage4_header(man, date, set_hex)
    if text is not None:
        start = PS.WORDS['header_stage4'][0].format(commit=text)
    end = MS.stage4_end(1, len(man['pages']), date)
    im = MS.margin_header(a, start, end, middle=middle, closer=MS.HEAD4_CLOSER, both=True)[0]
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, 'page.pdf')
        MS.save_pdf(p, [im], MS.DPI2)
        return render_page(p, 1, dpi), (start, middle, end)


def cells_held(pane: np.ndarray, man: dict, a: np.ndarray, dpi: int) -> tuple:
    """The volume's field cells (3 dots each at 600 dpi) against pane, a render
    at dpi (a multiple of 200): each pixel belongs to the cell its centre
    falls in, and a cell is held when all its pixels show its ink.
    -> (cells held exactly, cells)."""
    assert dpi % 200 == 0
    c = man['cell_dots']
    oy, ox = man['origin_dots_yx']
    ny, nx = man['page_cells_yx']
    field = a[oy:oy + ny * c, ox:ox + nx * c].reshape(ny, c, nx, c)
    cells = field[:, 0, :, 0]
    assert (field == cells[:, None, :, None]).all(), 'the field is not whole cells'
    dots = man['engine_dpi'] / dpi
    # the PDF's origin is the page's bottom left corner, so the raster's whole rows (2,339 at 200 dpi for a page
    # 2,338.67 px tall) begin above the page's top edge by what they exceed it; the columns begin at its left edge
    top = pane.shape[0] * dots - man['page_dots_xy'][1]

    def index(n_px, o, n, shift):     # the cell index of each pixel's centre along one axis, -1 outside
        k = np.floor(((np.arange(n_px) + 0.5) * dots - shift - o) / c).astype(int)
        return np.where((k >= 0) & (k < n), k, -1)
    iy, ix = index(pane.shape[0], oy, ny, top), index(pane.shape[1], ox, nx, 0)
    r = dpi // 200
    assert all((iy == k).sum() == r for k in range(ny)) and all((ix == k).sum() == r for k in range(nx))
    ys, xs = np.flatnonzero(iy >= 0), np.flatnonzero(ix >= 0)
    ink = pane[np.ix_(ys, xs)] < 128
    want = cells[np.ix_(iy[ys], ix[xs])] == 1
    ok = (ink == want).reshape(ny, r, nx, r).all((1, 3))
    return int(ok.sum()), int(ny * nx)


def readme_row(s: dict, dpi: int, text: str | None, geo: dict, nlev: int, out_sha: str, out_bytes: int) -> str:
    """The row of docs/images/README.md's table for the picture (source, transform)."""
    arch = 'the first archive page' + (f", its header's release id set to `{text}`" if text else '')
    cmd = f'--dpi {dpi}' + (f" --release-text '{text}'" if text else '')
    return (f"| `bootstrap-stages.png` | the bootstrap's print set of {s['date']}, `print-{s['date']}.pdf` "
            f"({s['pdf_bytes']:,} B, sha256 `{s['pdf_sha256'][:16]}…`, {s['pages']} pages; built by "
            f"`bootstrap/rebuild_v2.py`): pages 1 (the a.py listing, sheet 1), 2 (the data sheet, sheet 2), 3 (the "
            f"first R2 page) and {s['archive_page']} ({arch}), rasterized at {dpi} dpi with Ghostscript | four A4 "
            f"pages side by side at {geo['pane'][0]:,} px each, not resampled, labels in Helvetica, composed by "
            f"`bootstrap/stage1/stages_picture.py {cmd}`, {nlev}-grey PNG, {geo['width']:,} x {geo['height']:,} px, "
            f"{out_bytes:,} B, sha256 `{out_sha[:16]}…` |")


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--print', dest='print_dir', metavar='DIR', default=paths.PRINT_CURRENT,
                   help='the print set, default %(default)s')
    p.add_argument('--dpi', type=int, default=200, metavar='N', help='the panes\' resolution, default %(default)s')
    p.add_argument('--release-text', metavar='TEXT',
                   help="the archive pane headed again with TEXT in the place of the release commit's 8 hex "
                        "(e.g. '<release 2 id>'); without it the pane is the PDF's page")
    p.add_argument('--out', metavar='FILE', default=OUT, help='the PNG, default %(default)s')
    return p


def main():
    a = cli.parse(flags())
    if a.dpi <= 0:
        raise SystemExit('stages_picture.py: --dpi must be positive')
    if not GH.GS:
        raise SystemExit('stages_picture.py: ghostscript (gs) is needed and is not on this system')
    out = os.path.abspath(a.out)
    s = read_set(a.print_dir)
    font = label_font(scaled(REF['label_px'], a.dpi))
    pages = [1, 2, 3, s['archive_page']]
    renders = [render_page(s['pdf'], k, a.dpi) for k in pages]
    lines = [f"print set {shown(s['dir'])}, print-{s['date']}.pdf sha256 {s['pdf_sha256']} "
             f"({s['pdf_bytes']:,} B, {s['pages']} pages, {s['n_r2']} R2 pages)",
             f"pages {', '.join(map(str, pages))} at {a.dpi} dpi (ghostscript {GH.version()}, pnggray, "
             f"{' '.join(GS_OPTIONS)}), each {renders[0].shape[1]} x {renders[0].shape[0]} px",
             f"the set's stage-4 header names release {s['hex']}"]
    if s['vol'] is None:
        if a.release_text is not None:
            raise SystemExit(f"stages_picture.py: --release-text needs the stage-4 volume the set was built from: "
                             f"{s['vol_note']}")
        lines.append(f"heading check: not made, {s['vol_note']}")
    else:
        own, _ = headed_render(s['vol'], s['date'], s['hex'], None, a.dpi)
        if own.shape != renders[3].shape or (own != renders[3]).any():
            n = int((own != renders[3]).sum()) if own.shape == renders[3].shape else None
            raise SystemExit(f"stages_picture.py: the first stage-4 page headed with the set's own release "
                             f"{s['hex']} by make_sheets_v2 does not render as page {s['archive_page']} of the PDF "
                             f"({n} pixels differ, sizes {own.shape[::-1]} {renders[3].shape[::-1]}): the heading "
                             'path is not the print\'s')
        lines.append(f"heading check: the volume {shown(s['vol'])}'s first page headed with {s['hex']} by "
                     f"make_sheets_v2 renders equal to page {s['archive_page']} of the PDF, pixel for pixel")
    if a.release_text is not None:
        renders[3], parts = headed_render(s['vol'], s['date'], s['hex'], a.release_text, a.dpi)
        if renders[3].shape != renders[0].shape:
            raise SystemExit('stages_picture.py: the headed page renders at another size than the PDF\'s pages')
        lines.append(f"archive pane: the volume's first page headed {' | '.join(parts)!r}")
    else:
        lines.append(f"archive pane: page {s['archive_page']} of the PDF as it is")
    if a.dpi % 200 == 0 and s['vol'] is not None:
        man, dots = first_page(s['vol'])
        held, total = cells_held(renders[3], man, dots, a.dpi)
        lines.append(f"cells: the archive pane holds {held:,} of the field's {total:,} cells exactly "
                     f"({man['page_cells_yx'][1]} x {man['page_cells_yx'][0]}, {a.dpi // 200} px a cell)")
        if a.release_text is None and held != total:
            raise SystemExit(f'stages_picture.py: the archive pane from the print holds {held} of {total} cells')
    else:
        lines.append('cells: not checked (' + ('the volume is not at hand' if s['vol'] is None else
                                               f'{a.dpi} dpi is not a multiple of 200') + ')')
    pic, geo = compose(renders, a.dpi, font)
    keep = {FRAME_GREY} | {v for r in renders for v in np.unique(r).tolist()}
    levels = grey_levels(pic, keep)
    pic = reduce(pic, levels)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    write_png(out, pic, levels)
    placed = list(zip(geo['panes'], renders))
    check_back(out, pic, placed)
    osha, obytes = sha_file(out), os.path.getsize(out)
    lines += [f"picture {shown(out)}: "
              f"{geo['width']:,} x {geo['height']:,} px, {obytes:,} B, sha256 {osha}, {len(levels)} greys "
              f"(black and white exact, frame grey {FRAME_GREY}, frame {geo['frame']} px, labels Helvetica "
              f"{geo['label_px']} px from {HELVETICA[0]} sha256 {sha_file(HELVETICA[0])[:16]}...)",
              'read back: the four panes equal their renders pixel for pixel, the picture equal to the one composed',
              "docs/images/README.md's row for the picture:", readme_row(s, a.dpi, a.release_text, geo, len(levels),
                                                                          osha, obytes)]
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
