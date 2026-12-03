"""header_diff.py -- a stage-5 job's page 1 against another job's, the field
proved untouched (2026-11-08 night, card 10 of PIPELINE-REVIEW-2026-11-08.md).

    PYTHONPATH=src:. env/bin/python bootstrap/stage5/header_diff.py OLD_JOB NEW_JOB

OLD_JOB and NEW_JOB are two folders stage5/sheets_e.py wrote for the same
volume (each with sheets.json and ps/page000.ps), for instance
build/sheets-run4/stage5/<row>/ (the one-line header in the left margin,
before 2026-11-08 night) and a job of today's sheets_e.py (stage 4's
three-part header in both margins).  Both jobs' page 1 (ps/page000.ps) is
rendered by ghostscript at 600 dpi as sheets_e.py renders it (ppmraw,
-dUseFastColor=true), and the script checks:

  - the two jobs head the same volume page: format_id, the payload's sha256,
    and page 1's ps_sha256 (the volume's page before the header) equal;
  - the field, sheets.json's field_dots of page 1 (equal in both jobs),
    identical pixel for pixel in the two renders;
  - every differing pixel in one of the two margin columns: x left of the
    field's first ink column or right of its last, y within the field's
    rows (the header columns span the field's height);
  - every differing pixel inside the header columns the two records name
    (the old job's column_dots, the new job's column_dots and
    right_column_dots, where present).

It prints the counts and the bounding box of the differences on each side
and exits 1 when a check fails.  Writes nothing.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cli                    # noqa: E402  (bootstrap/cli.py)
import gs as GH               # noqa: E402  (bootstrap/gs.py: render, pnm)

DPI = 600


def flags():
    p = cli.parser(__doc__)
    p.add_argument('old', metavar='OLD_JOB', help="a sheets_e.py job folder (sheets.json, ps/page000.ps)")
    p.add_argument('new', metavar='NEW_JOB', help='another job of the same volume')
    return p


def render(ps):
    """ghostscript -> RGB uint8 array of the page, as sheets_e.render."""
    a = GH.pnm(GH.render(ps, DPI, 'ppmraw', options=('-dUseFastColor=true',)))
    assert a.ndim == 3, a.shape
    return a


def job(d):
    """(sheets.json, page 1's record, page 1's headed PostScript path)."""
    s = json.load(open(os.path.join(d, 'sheets.json')))
    r = s['page_records'][0]
    assert r['page'] == 0, (d, r['page'])
    return s, r, os.path.join(d, 'ps', r['ps'])


def bbox(m, x_off=0):
    ys, xs = np.nonzero(m)
    return None if not len(xs) else [int(xs.min()) + x_off, int(ys.min()), int(xs.max()) + 1 + x_off, int(ys.max()) + 1]


def main():
    opts = cli.parse(flags())
    assert GH.GS, 'ghostscript (gs) is needed'
    (so, ro, po), (sn, rn, pn) = job(opts.old), job(opts.new)
    fails = []

    def check(ok, what):
        print(f"{'OK  ' if ok else 'FAIL'} {what}", flush=True)
        if not ok:
            fails.append(what)
    check(so['format_id'] == sn['format_id'], f"the same format: {so['format_id']} / {sn['format_id']}")
    check(so['payload_sha256'] == sn['payload_sha256'], f"the same payload: {so['payload_sha256'][:16]}... / {sn['payload_sha256'][:16]}...")
    check(ro['ps_sha256'] == rn['ps_sha256'], f"the same volume page 1: {ro['ps_sha256'][:16]}... / {rn['ps_sha256'][:16]}...")
    check(ro['field_dots'] == rn['field_dots'], f"the same field: {ro['field_dots']} / {rn['field_dots']} dots")
    a, b = render(po), render(pn)
    check(a.shape == b.shape, f'the same page size: {a.shape[1]}x{a.shape[0]} / {b.shape[1]}x{b.shape[0]} dots')
    if fails:
        sys.exit(f'header_diff.py: {len(fails)} check(s) failed')
    diff = (a != b).any(2)
    fx0, fy0, fx1, fy1 = rn['field_dots']
    nf = int(diff[fy0:fy1, fx0:fx1].sum())
    check(nf == 0, f'the field x {fx0}..{fx1} y {fy0}..{fy1} dots identical pixel for pixel '
                   f'({(fx1 - fx0) * (fy1 - fy0):,} pixels, {nf} differ)')
    margins = np.zeros(diff.shape, bool)
    margins[fy0:fy1, :fx0] = True
    margins[fy0:fy1, fx1:] = True
    out = int(diff[~margins].sum())
    check(out == 0, f'every difference in the two margin columns (x < {fx0} or x >= {fx1}, y {fy0}..{fy1}): '
                    f'{out} outside')
    cols = [ro['column_dots'], rn['column_dots']] + [r['right_column_dots'] for r in (ro, rn) if 'right_column_dots' in r]
    inc = np.zeros(diff.shape, bool)
    for x0, y0, x1, y1 in cols:
        inc[y0:y1, x0:x1] = True
    out = int(diff[~inc].sum())
    check(out == 0, f'every difference inside the header columns the records name {cols}: {out} outside')
    left, right = diff[:, :fx0], diff[:, fx1:]
    print(f'differences: {int(diff.sum()):,} pixels; left margin {int(left.sum()):,}, bbox {bbox(left)}; '
          f'right margin {int(right.sum()):,}, bbox {bbox(right, fx1)} (x0 y0 x1 y1 dots at {DPI} dpi)')
    if fails:
        sys.exit(f'header_diff.py: {len(fails)} check(s) failed')
    print('header_diff.py: PASS')


if __name__ == '__main__':
    main()
