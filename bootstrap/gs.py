"""gs.py -- ghostscript for the bootstrap's builders (2026-11-08, card 2 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding D6; bootstrap/env.py is its
other half, for the interpreter and the folders).

Until 2026-11-08 ghostscript was located three ways (the literal
/opt/homebrew/bin/gs in stage1/make_sheets_v2.py and stage3/e2e_c.py,
shutil.which('gs') in stage5/sheets_e.py, the two in that order in
stage1/print_vector.py) and its pdfwrite was reproducible in sheets_e.py only
when the caller set GS_OPTIONS (rebuild_v2.py did; sheets_e.py run alone
wrote a dated print.pdf with a file ID).  The builders take it from here:

  GS          /opt/homebrew/bin/gs when it is there (the four spellings'
              common value on this machine), else the gs on PATH, else None
              (a caller that needs it asserts GS).
  GS_OPTIONS  '-dOmitInfoDate -dOmitID -dOmitXMP': pdfwrite without its time
              stamps, file ID and XMP packet, so the same pages give the
              same PDF on every run.  pdfwrite() sets it in the child's
              environment itself, whatever the caller's GS_OPTIONS was.
  render(inputs, dpi, device, out='-', ...)
              one raster run: '-q -dNOPAUSE -dBATCH -dSAFER', the options,
              -sDEVICE, -r, the page range, -sOutputFile, the inputs (a path
              or a list, rendered as one job); out '-' returns the raster's
              bytes from stdout, a path (with %03d for several pages) writes
              there.  The callers' options as of 2026-11-08: sheets_e.py
              -dUseFastColor=true on ppmraw; make_sheets_v2.py's gs_check
              (pgmraw) and gs_render (pnggray) and print_vector.py's
              render_ink (pgmraw) -dInterpolateControl=0; e2e_c.py pgmraw
              with safer=False (it never passed -dSAFER; ghostscript 10 is
              SAFER by default, so the raster is the same); since 2026-11-09
              stage5/simulate.py tiff24nc with -dUseFastColor=true for a
              colour row and tiffgray for K, at 1200 dpi.  The caller's
              environment is passed through as it is.
  render_cmd(...)
              since 2026-11-09: the command line render() runs, for a
              caller that prints its plan (stage5/simulate.py --dry).
  pnm(data)   a binary PGM (P5) or PPM (P6) of maxval 255 as a uint8 array,
              comment lines skipped (ghostscript writes one).
  pdfwrite(ps_files, out_pdf, options=LOSSLESS, fontmap=None)
              the pages through pdfwrite: '-q -dNOPAUSE -dBATCH -dSAFER
              -sDEVICE=pdfwrite -dCompatibilityLevel=1.4', the options in
              their order, -sFONTMAP=fontmap when one is given, -sOutputFile,
              the pages; GS_OPTIONS in the environment.  LOSSLESS (sheets_e.py's
              print.pdf): no image auto-filter and no downsampling for colour,
              grey and mono, so 1-bit masks keep pdfwrite's default lossless
              CCITT G4.  VECTOR (print_vector.py's print-DATE-vector.pdf): the
              fonts embedded as subsets, the pages not turned, 1-bit masks
              Flate and not downsampled.  The mono filter is one of the
              options, not a parameter of its own (the card named one):
              pdfwrite writes its command line, GS_OPTIONS first, into the
              PDF's header comment, so the switches' order is part of the
              file's bytes (measured 2026-11-08: -dMonoImageFilter moved
              after -dDownsampleMonoImages changes 58 bytes of the vector
              print, nothing else), and each caller's order of 2026-11-08 is
              kept as it was.
  page_count(pdf), version()
              the PDF's page count by ghostscript's PDF interpreter, and
              gs --version (for the records).
"""
import os
import shutil
import subprocess

import numpy as np

HOMEBREW_GS = '/opt/homebrew/bin/gs'
GS = HOMEBREW_GS if os.access(HOMEBREW_GS, os.X_OK) else shutil.which('gs')
GS_OPTIONS = '-dOmitInfoDate -dOmitID -dOmitXMP'
# pdfwrite's switches, in the order each print of record was made with (the order is in the PDF's bytes)
LOSSLESS = ('-dAutoFilterColorImages=false', '-dAutoFilterGrayImages=false', '-dAutoFilterMonoImages=false',
            '-dDownsampleMonoImages=false', '-dDownsampleColorImages=false', '-dDownsampleGrayImages=false')
VECTOR = ('-dEmbedAllFonts=true', '-dSubsetFonts=true', '-dAutoRotatePages=/None', '-dAutoFilterMonoImages=false',
          '-dMonoImageFilter=/FlateEncode', '-dDownsampleMonoImages=false')


def _inputs(inputs) -> list:
    return [str(inputs)] if isinstance(inputs, (str, os.PathLike)) else [str(p) for p in inputs]


def render_cmd(inputs, dpi: int, device: str, out: str = '-', first: int = None, last: int = None,
               options: tuple = (), safer: bool = True) -> list:
    """The command line render() runs (since 2026-11-09, for stage5/simulate.py's
    --dry, which prints the commands it would run)."""
    assert GS, 'ghostscript (gs) is needed'
    cmd = [GS, '-q', '-dNOPAUSE', '-dBATCH'] + (['-dSAFER'] if safer else []) + list(options)
    cmd += [f'-sDEVICE={device}', f'-r{dpi}']
    if first is not None:
        cmd.append(f'-dFirstPage={first}')
    if last is not None:
        cmd.append(f'-dLastPage={last}')
    return cmd + [f'-sOutputFile={out}'] + _inputs(inputs)


def render(inputs, dpi: int, device: str, out: str = '-', first: int = None, last: int = None,
           options: tuple = (), safer: bool = True):
    """inputs (a path, or a list of paths as one job) rasterised by device at
    dpi into out ('-': the bytes are returned); first, last: the page range."""
    cmd = render_cmd(inputs, dpi, device, out, first, last, options, safer)
    r = subprocess.run(cmd, capture_output=out == '-', check=True)
    return r.stdout if out == '-' else None


def pnm(data: bytes) -> np.ndarray:
    """A P5 (h, w) or P6 (h, w, 3) raster of maxval 255 as uint8; the header's
    fields may be separated by comment lines."""
    pos, fields = 0, []
    while len(fields) < 4:
        while data[pos:pos + 1].isspace():
            pos += 1
        if data[pos:pos + 1] == b'#':
            pos = data.index(b'\n', pos) + 1
            continue
        end = pos
        while not data[end:end + 1].isspace():
            end += 1
        fields.append(data[pos:end])
        pos = end
    pos += 1                                                          # the single whitespace after maxval
    assert fields[0] in (b'P5', b'P6') and fields[3] == b'255', fields
    w, h = int(fields[1]), int(fields[2])
    if fields[0] == b'P6':
        return np.frombuffer(data[pos:pos + w * h * 3], np.uint8).reshape(h, w, 3)
    return np.frombuffer(data[pos:pos + w * h], np.uint8).reshape(h, w)


def pdfwrite(ps_files, out_pdf: str, options: tuple = LOSSLESS, fontmap: str = None) -> None:
    """ps_files (a path or a list) through pdfwrite into out_pdf, with
    GS_OPTIONS in the environment, so the file carries no date and no ID;
    options in their order (it is written into the PDF)."""
    assert GS, 'ghostscript (gs) is needed'
    cmd = [GS, '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.4']
    cmd += list(options)
    if fontmap is not None:
        cmd.append(f'-sFONTMAP={fontmap}')
    cmd += [f'-sOutputFile={out_pdf}'] + _inputs(ps_files)
    subprocess.run(cmd, check=True, env=dict(os.environ, GS_OPTIONS=GS_OPTIONS))


def page_count(pdf: str) -> int:
    """The pages of pdf as ghostscript's PDF interpreter counts them (0 when it cannot)."""
    assert GS, 'ghostscript (gs) is needed'
    out = subprocess.run([GS, '-q', '-dNODISPLAY', '-dNOSAFER', '-c', f'({pdf}) (r) file runpdfbegin pdfpagecount = quit'],
                         capture_output=True, text=True).stdout.strip()
    return int(out or '0')


def version() -> str:
    """gs --version."""
    assert GS, 'ghostscript (gs) is needed'
    return subprocess.run([GS, '--version'], capture_output=True, text=True).stdout.strip()
