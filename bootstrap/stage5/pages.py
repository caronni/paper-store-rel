"""pages.py -- the pages a stage-5 payload needs, per holo row, from the planner.

    PYTHONPATH=src:. env/bin/python bootstrap/stage5/pages.py BYTES|payload.bin [--rows R1,R2] [--q 0.5,0.7] [--paper A4-4mm] [--json OUT]

Runs holo.cli capacity --payload-bytes for every (row, q) and prints one
table: bytes a page (the planner's max for one page), pages, the K/N the
planner reports and its plane tier (the dead-plane ceiling, informational).
Every number is MEASURED by the planner; nothing here estimates.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
ROOT = os.path.dirname(os.path.dirname(HERE))
PY = sys.executable
ROWS = ('c2-cmy8-r0700@53x37', 'c2-cmy8-r0775x0850x0700@53x37', 'c2-cmy8-r0850@53x37',
        'c2-cmy8-r0547@53x37', 'c2-cmy-r0850@53x37', 'c3-k-r0547@35x24')
QS = ('0.5', '0.7')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('src', metavar='BYTES|payload.bin', help='a byte count or a payload file')
    p.add_argument('--rows', metavar='R1,R2', default=','.join(ROWS), help='default %(default)s')
    p.add_argument('--q', metavar='0.5,0.7', default=','.join(QS), help='default %(default)s')
    p.add_argument('--paper', default='A4-4mm', help='default %(default)s')
    p.add_argument('--json', metavar='OUT', help='the table as JSON')
    return p


def planner(fmt, q, paper, **kw):
    cmd = [PY, '-m', 'holo.cli', 'capacity', '--format', fmt, '--paper', paper, '--source-fraction', q, '--json']
    for k, v in kw.items():
        cmd += ['--' + k.replace('_', '-'), str(v)]
    env = dict(os.environ, PYTHONPATH='src:.')
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        return {'error': (r.stderr or r.stdout).strip().splitlines()[-1][:160]}
    return json.loads(r.stdout)


def table(nbytes, rows=ROWS, qs=QS, paper='A4-4mm'):
    out = []
    for fmt in rows:
        for q in qs:
            one = planner(fmt, q, paper, pages=1)
            many = planner(fmt, q, paper, payload_bytes=nbytes)
            bpp, pages = one.get('max_payload_bytes'), many.get('n_pages')
            cap, below = None, None
            if bpp and pages:
                cap = planner(fmt, q, paper, pages=pages).get('max_payload_bytes')
                below = planner(fmt, q, paper, pages=pages - 1).get('max_payload_bytes') if pages > 1 else 0
            out.append({'row': fmt, 'q': float(q), 'paper': paper, 'payload_bytes': nbytes,
                        'bytes_per_page': bpp, 'pages': pages,
                        'spare': (cap - nbytes) if cap is not None else None,
                        'over_the_page_below': (nbytes - below) if below is not None else None,
                        'k_over_n': many.get('effective_k_over_n'), 'plane_tier': many.get('plane_tier'),
                        'error': one.get('error') or many.get('error')})
    return out


def main():
    a = cli.parse(flags())
    src = a.src
    nbytes = os.path.getsize(src) if os.path.exists(src) else int(src.replace(',', ''))
    rows = a.rows.split(',')
    qs = a.q.split(',')
    paper = a.paper
    t = table(nbytes, rows, qs, paper)
    print(f'payload {nbytes:,} B on {paper} (holo.cli capacity, MEASURED)')
    print('| row | q | bytes a page | pages | spare on the last page | over the page below | K/N | plane tier |')
    print('|---|---|---|---|---|---|---|---|')
    for r in t:
        if r['error']:
            print(f"| {r['row']} | {r['q']} | error: {r['error']} | | | | | |")
        else:
            print(f"| {r['row']} | {r['q']} | {r['bytes_per_page']:,} | {r['pages']} | {r['spare']:,} | {r['over_the_page_below']:,} | {r['k_over_n']} | {r['plane_tier']} |")
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(t, f, indent=1)


if __name__ == '__main__':
    main()
