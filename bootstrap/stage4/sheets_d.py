"""sheets_d.py -- the stage-4 sheets: build/stage4/payload.bin (pack_d.py: 2
bytes of length, cm2(d.py), d.ata) as holo K pages of the row C3-K-R0547@35x24
at source fraction 0.5 (format_id 1i200-k-r0547-p100-v1@35x24, ruling 36 of bootstrap/RECORD-2026-10-20.md, the archive row r0547),
headed in the left margin with the release, qualified by a simulated scan
through holo3's receiver.  Harness only (numpy, scipy, ghostscript, src/holo);
no c.py in the loop.

The row and its line: the planner (holo.cli capacity, src/holo/gen/plan.py's
max_payload_bytes) gives 216,985 B for 2 pages and 327,602 B for 3 (RECORDED,
pack_d.PLANNER and PLANNER_SOURCE); `volume` runs it again for 2
and 3 pages and for the payload's own size, and records its lines beside the
recorded ones.  2 pages expected; another count is refused.

  PYTHONPATH=src:. env/bin/python bootstrap/stage4/sheets_d.py \\
      volume | scans | holo3 | sheets | all  [--date YYYY-MM-DD] [--workers N]

volume  make_test_volume.py's own volume(), loaded as e2e_arch.mtv_for()
        loads it (OUT = build/stage4/sheets/, FORMAT C3-K-R0547@35x24,
        make_payload = payload.bin's bytes, PAYLOAD_BYTES = its length):
        `holo generate --source-fraction 0.5` into sheets/vol/, every
        page's PostScript rasterised by ghostscript's bitcmyk K plane and
        checked equal to the generator's GT.  A vol/ left by another
        payload is removed first, with the scans and holo3 runs made from it.
        make_test_volume writes sheets/payload.bin (the payload's copy) and
        sheets/volume.json (the truth scans() reads).
scans   make_test_volume.py's scans() with stage 3's two variants
        (e2e_arch.py's VARIANTS and CHANNEL, as e2e_c.py uses them): 'arch'
        (1200 dpi, 0.5 degree, +0.4 %, Canon seams, blur 0.5 dot, paper
        220 / ink 60 grey, noise 12) and 'arch40' (the same with 40 % of each
        page's tiles whited out, seeded); sheets/<variant>_p<k>.pgm and
        their .truth.json sidecars.
holo3   `python -m holo.receiver decode` over a variant's pages (--dpi 1200
        each, --format C3-K-R0547@35x24, --workers N, default 4, --run-dir
        sheets/holo3_<variant>/rundir; the receiver appends .<pid>;
        --diag 8023 since 2026-11-08, the pane at localhost:8023 while a
        variant runs, the two variants one after the other), a copy
        of e2e_c.holo3 with this payload as the truth and peak RSS added
        (stage 3's file is left as it is), and the
        payload it writes compared with build/stage4/payload.bin byte for
        byte; both variants; exit, wall, peak RSS (/usr/bin/time -l).
sheets  make_sheets_v2.stage4_pages(vol, date, ps_out, commit) with the
        release make_d_ata.COMMIT (paper-store-rel's commit, from
        bootstrap/release.json since 2026-11-08; read from git when the
        step runs since 2026-12-02, bootstrap/release.py), not stage 3's
        T1_COMMIT: every page checked against its GT and imagemask, the
        header in the left margin in three parts since 2026-11-06
        ('BOOTSTRAP RELEASE <its first 8 hex>' from the bottom corner, 'STAGE 4
        PAYLOAD C3-K-R0547@35x24 Q=0.5' centred, 'k/N   <date>' ending at
        the top corner; one line and k/N before), and the same column
        turned 180 degrees in the right margin; the
        headed PostScript in sheets/stage4-ps/, the pages as sheets/stage4-release-pages.pdf at
        600 dpi (save_pdf), both rendered back by ghostscript and compared
        pixel for pixel (gs_check, as build() does); one preview per page,
        sheets/preview-p<k>.png, a third of 600 dpi.
all     the four in order.
holo3 and all exit non-zero when a variant is not byte-exact; the record is
written first.

Every result goes into sheets/sheets.json, one key per command (volume and
its planner, scans, holo3, sheets), each with its wall time, and since
2026-11-08 (card 12 of PIPELINE-REVIEW-2026-11-08.md) sheets/sheets.prov.json
beside it, rewritten with every key (bootstrap/prov.py); the file
carries no timestamp; the --date argument (default today's date) is in the
sheets entry, with the payload's sha256.  The print
assembly (rebuild_v2.py, the volume as --vol) is not here.  holo.cli and the
receiver run under bootstrap/env.py's PY, the venv interpreter, with
PYTHONPATH src (since 2026-11-08; sys.executable before, the same
interpreter under the run line above); gs_check's renders go through
bootstrap/gs.py.
"""
import datetime
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parent
ROOT = BOOT.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BOOT / 'stage1'))
sys.path.insert(0, str(BOOT))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import env as ENV  # noqa: E402  (bootstrap/env.py, 2026-11-08: PY, src_env)
import make_d_ata       # noqa: E402
import pack_d           # noqa: E402
import prov             # noqa: E402  (bootstrap/prov.py, 2026-11-08: sheets.prov.json beside sheets.json)

PAYLOAD = BOOT / 'build' / 'stage4' / 'payload.bin'
OUT = BOOT / 'build' / 'stage4' / 'sheets'
FORMAT = 'C3-K-R0547@35x24'          # the display id as the margin prints it; the resolver takes any case (2026-11-02)
FORMAT_ID = '1i200-k-r0547-p100-v1@35x24'
Q = '0.5'
PAGES = 2                                   # the planner's line for payload.bin
VARIANTS = ('arch', 'arch40')
DPI = 600
PDF = 'stage4-release-pages.pdf'
PY = ENV.PY                                 # the venv interpreter (bootstrap/env.py, 2026-11-08)
DIAG = 8023                                 # every holo.receiver decode carries --diag 8023 (2026-11-08)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record(key, value):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / 'sheets.json'
    d = json.loads(p.read_text()) if p.exists() else {}
    d[key] = value
    p.write_text(json.dumps(d, indent=1) + '\n')
    write_prov(p, d)                         # since 2026-11-08 (card 12): sheets.prov.json, additive


def write_prov(p, d):
    """sheets.prov.json beside sheets.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), rewritten with every
    key recorded, from sheets.json's values as they stand: the payload by
    the sha256 the volume carries, the volume's manifest, the scans; the
    checks of every key present (the volume's pages against their GT, the
    planner's lines, the holo3 round trips, the PDF's ghostscript checks).
    The producer is the command that wrote the last key; sheets.json's keys
    each name their own command."""
    vol, h3, sh, pl = d.get('volume') or {}, d.get('holo3') or {}, d.get('sheets') or {}, d.get('planner') or {}
    ins = [prov.entry(PAYLOAD, vol.get('payload_sha256'), role='the payload')]
    if (OUT / 'vol' / 'manifest.json').exists():
        ins.append(prov.entry(OUT / 'vol' / 'manifest.json', role="the volume's manifest"))
    ins += [prov.entry(OUT / f['pgm'], f['sha256'], role=f'scan {v}')
            for v, r in ((d.get('scans') or {}).get('variants') or {}).items() for f in r['pages']]
    checks = []
    if vol:
        checks.append(prov.check("the volume's pages: field identical to the GT, no ink outside the field",
                                 all(g['field_identical'] and g['ink_outside_field'] == 0 for g in vol['gs_vs_gt'])))
        checks.append(prov.check('the pages the planner said', vol.get('pages') == vol.get('pages_expected'),
                                 vol.get('pages')))
    for k in ('pages_2', 'pages_3'):
        if isinstance(pl.get(k), dict):
            checks.append(prov.check(f'planner {k}: holo.cli capacity equals the recorded line', pl[k].get('equal'),
                                     pl[k].get('max_payload_bytes')))
    for v, r in h3.items():
        if isinstance(r, dict):
            checks.append(prov.check(f'holo3 {v}: payload byte-exact', not r.get('exit') and r.get('payload_byte_exact'),
                                     r.get('cmd')))
    if sh:
        g = sh.get('gs_check') or {}
        checks.append(prov.check('the PDF and the headed PostScript pixel-exact at %s dpi' % sh.get('dpi'),
                                 g.get('pdf_pages_pixel_exact') == g.get('headed_ps_pixel_exact') == g.get('of'), g))
    return prov.write(str(p), str(Path(__file__).resolve()), ins, checks)


def mtv():
    """make_test_volume.py with the payload swapped in, a copy of
    e2e_arch.mtv_for()'s body, which reads OUT/<tree>/container.bin instead
    (its argv cleared for the module's --c4 test)."""
    ea = load('e2e_arch', BOOT / 'r3' / 'arch' / 'e2e_arch.py')
    argv, sys.argv = sys.argv, [sys.argv[0]]
    m = load('mtv', BOOT / 'r3' / 'make_test_volume.py')
    sys.argv = argv
    data = PAYLOAD.read_bytes()
    m.OUT = OUT
    m.FORMAT = FORMAT
    m.make_payload = lambda: data
    m.PAYLOAD_BYTES = len(data)
    m.VARIANTS.update(ea.VARIANTS)
    for v in ea.VARIANTS:
        m.ROUGH[v] = dict(ea.CHANNEL)
    assert m.Q == Q and m.CELL_DOTS == 3, (m.Q, m.CELL_DOTS)
    return m, ea


def capacity(*args):
    env = ENV.src_env()
    cmd = [PY, '-m', 'holo.cli', 'capacity', '--format', FORMAT, '--source-fraction', Q, *args, '--json']
    cp = subprocess.run(cmd, capture_output=True, text=True, env=env, check=True)
    return ' '.join(cmd[1:]), json.loads(cp.stdout)


def planner(n_payload):
    """The planner's line for the row at q 0.5, MEASURED (holo.cli capacity),
    beside the line RECORDED in bootstrap/stage4/README.md."""
    rows = {}
    for n in (2, 3):
        cmd, out = capacity('--pages', str(n))
        rows[f'pages_{n}'] = {'max_payload_bytes': out['max_payload_bytes'], 'cmd': cmd,
                              'recorded': pack_d.PLANNER[f'pages_{n}'],
                              'equal': out['max_payload_bytes'] == pack_d.PLANNER[f'pages_{n}']}
    cmd, out = capacity('--payload-bytes', str(n_payload))
    rows['payload'] = {k: out[k] for k in ('payload_bytes', 'k_total', 'n_pages', 'n_repair',
                                           'effective_k_over_n', 'net_bits_per_mm2')}
    rows['payload']['cmd'] = cmd
    rows['geometry'] = {k: out[k] for k in ('spec_id', 'display_id', 'paper', 'field_cells', 'tiles_per_page',
                                            'borders_mm')}
    rows['margin_under_2_pages'] = rows['pages_2']['max_payload_bytes'] - n_payload
    rows['source'] = 'MEASURED, holo.cli capacity (src/holo/cli_gen.py cmd_capacity, plan.max_payload_bytes); ' \
                     'recorded: ' + pack_d.PLANNER_SOURCE
    return rows


def clear_stale(data):
    """A vol/ of another payload goes, with what was made from it."""
    man = OUT / 'vol' / 'manifest.json'
    if not man.exists():
        return False
    m = json.loads(man.read_text())
    if m['payload']['sha256'] == hashlib.sha256(data).hexdigest() and m['format_id'] == FORMAT_ID:
        return False
    shutil.rmtree(OUT / 'vol')
    for p in list(OUT.glob('*_p*.pgm')) + list(OUT.glob('*_p*.truth.json')):
        p.unlink()
    for v in VARIANTS:
        shutil.rmtree(OUT / ('holo3_' + v), ignore_errors=True)
    print('sheets_d: removed the volume of another payload and its scans', file=sys.stderr)
    return True


def volume():
    t = time.time()
    data = PAYLOAD.read_bytes()
    OUT.mkdir(parents=True, exist_ok=True)
    stale = clear_stale(data)
    m, _ = mtv()
    m.volume()
    vt = json.loads((OUT / 'volume.json').read_text())
    man = vt['manifest']
    assert man['format_id'] == FORMAT_ID, man['format_id']
    assert man['payload']['sha256'] == hashlib.sha256(data).hexdigest() == vt['payload_sha256']
    assert all(g['field_identical'] and g['ink_outside_field'] == 0 for g in vt['gs_vs_gt']), vt['gs_vs_gt']
    n = vt['pages']
    if n != PAGES:
        raise SystemExit(f'sheets_d: {n} pages, the planner said {PAGES}')
    vol = man['volume']
    res = {'payload': rel(PAYLOAD), 'payload_bytes': len(data), 'payload_sha256': hashlib.sha256(data).hexdigest(),
           'format': FORMAT, 'format_id': man['format_id'], 'q': Q, 'pages': n, 'pages_expected': PAGES,
           'payload_bytes_per_page': round(len(data) / n, 1),
           'manifest': {'paper': man.get('paper'), 'dots_per_cell': man.get('dots_per_cell'),
                        'coding_id': man.get('coding_id'), 'rate_id': man.get('rate_id'),
                        'origin_dots_yx': man.get('origin_dots_yx'), 'page_dots_xy': man.get('page_dots_xy'),
                        'volume': vol, 'pages': [{k: p[k] for k in ('page', 'ps', 'ps_sha256', 'gt_sha256')}
                                                 for p in man['pages']]},
           'gs_vs_gt': vt['gs_vs_gt'], 'stale_volume_removed': stale,
           'cmd': f'{rel(BOOT / "r3" / "make_test_volume.py")} volume(): python -m holo.cli generate --format '
                  f'{FORMAT} --source-fraction {Q} -o vol payload.bin',
           'wall_s': round(time.time() - t, 1)}
    record('volume', res)
    t = time.time()
    p = planner(len(data))
    p['wall_s'] = round(time.time() - t, 1)
    record('planner', p)
    print(json.dumps({'volume': {k: v for k, v in res.items() if k != 'manifest'}, 'planner': p}, indent=1))


def scans():
    t = time.time()
    m, ea = mtv()
    m.scans(list(VARIANTS))
    files = {v: [{'pgm': p.name, 'sha256': sha(p), 'bytes': p.stat().st_size}
                 for p in sorted(OUT.glob(f'{v}_p*.pgm'), key=lambda p: int(p.stem.rsplit('_p', 1)[1]))]
             for v in VARIANTS}
    res = {'variants': {v: {'dpi_rot_scale_seams_blank': list(ea.VARIANTS[v]), 'channel': ea.CHANNEL,
                            'pages': files[v]} for v in VARIANTS},
           'source': 'bootstrap/r3/arch/e2e_arch.py VARIANTS and CHANNEL; make_test_volume.scans()',
           'wall_s': round(time.time() - t, 1)}
    record('scans', res)
    print(json.dumps(res, indent=1))


def holo3(variant, workers):
    """holo's own receiver on every page of the variant at the declared row
    (e2e_c.holo3 with this payload as the truth)."""
    rd = OUT / ('holo3_' + variant)
    if rd.exists():
        shutil.rmtree(rd)
    rd.mkdir(parents=True)
    pages = sorted(OUT.glob(f'{variant}_p*.pgm'), key=lambda p: int(p.stem.rsplit('_p', 1)[1]))
    assert pages, variant
    payload = rd / 'payload.bin'
    cmd = [PY, '-m', 'holo.receiver', 'decode', *map(str, pages)]
    for _ in pages:
        cmd += ['--dpi', '1200']
    cmd += ['--format', FORMAT, '--out', str(payload), '--workers', str(workers), '--run-dir', str(rd / 'rundir'),
            '--diag', str(DIAG)]
    env = ENV.src_env()
    t = time.time()
    with open(rd / 'log.txt', 'w') as log:
        cp = subprocess.run(['/usr/bin/time', '-l'] + cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
    wall = time.time() - t
    got = payload.read_bytes() if payload.exists() else b''
    log = (rd / 'log.txt').read_text(errors='replace')
    rss = re.search(r'(\d+)\s+maximum resident set size', log)
    res = {'variant': variant, 'format': FORMAT, 'pages': len(pages), 'workers': workers, 'exit': cp.returncode,
           'wall_s': round(wall, 1), 'payload_byte_exact': got == PAYLOAD.read_bytes(),
           'payload_bytes': len(got), 'payload_sha256': hashlib.sha256(got).hexdigest() if got else None,
           'max_rss_mb': round(int(rss.group(1)) / 2 ** 20, 1) if rss else None,
           'log': rel(rd / 'log.txt'),
           'cmd': ' '.join([Path(cmd[0]).name] + [rel(c) if c.startswith(str(ROOT)) else c for c in cmd[1:]])}
    print(json.dumps(res, indent=1))
    return res


def holo3_all(workers):
    res = {v: holo3(v, workers) for v in VARIANTS}
    record('holo3', res)
    bad = [v for v, r in res.items() if r['exit'] or not r['payload_byte_exact']]
    if bad:
        raise SystemExit('sheets_d: holo3 not byte-exact on %s (sheets.json holo3)' % ', '.join(bad))
    return res


def sheets(date):
    import make_sheets_v2 as MS
    t = time.time()
    vol, psd, pdf = OUT / 'vol', OUT / 'stage4-ps', OUT / PDF
    shutil.rmtree(psd, ignore_errors=True)
    psd.mkdir(parents=True)
    commit = make_d_ata.COMMIT              # the release, from git (a module constant COMMIT until 2026-12-02)
    man, pages, rec = MS.stage4_pages(str(vol), date, str(psd), commit)
    want = [f'BOOTSTRAP RELEASE {commit[:8]}', f'STAGE 4 PAYLOAD {FORMAT} Q={Q}']    # three parts since 2026-11-06
    assert all(r['header'] == want + [MS.stage4_end(r['page'] + 1, len(rec), date)] for r in rec), \
        (rec[0]['header'], want)
    MS.save_pdf(str(pdf), pages, DPI)
    g_pdf = MS.gs_check(str(pdf), pages, DPI)
    g_ps = MS.gs_check([r['headed_ps'] for r in rec], pages, DPI)
    for p in OUT.glob('preview-p*.png'):
        p.unlink()
    previews = []
    for r, im in zip(rec, pages):
        p = OUT / f"preview-p{r['page'] + 1}.png"
        MS.preview(im, str(p))
        previews.append(rel(p))
    res = {'vol': rel(vol), 'format_id': man['format_id'], 'commit': commit, 'date': date, 'header': want,
           'payload_sha256': hashlib.sha256(PAYLOAD.read_bytes()).hexdigest(),
           'pdf': rel(pdf), 'pdf_sha256': sha(pdf), 'pdf_bytes': pdf.stat().st_size, 'pdf_pages': len(pages),
           'dpi': DPI,
           'gs_check': {'pdf_pages_pixel_exact': g_pdf, 'headed_ps_pixel_exact': g_ps, 'of': len(pages)},
           'pages': [{'page': r['page'], 'header': r['header'], 'header_ink_mm': r['header_ink_mm'],
                      'white_dots': r['white_dots'], 'column_dots': r['column_dots'],
                      'ink_dots': r['ink_dots'], 'ps_sha256': r['ps_sha256'], 'headed_ps': rel(r['headed_ps']),
                      'headed_ps_sha256': r['headed_ps_sha256']} for r in rec],
           'previews': previews,
           'source': 'bootstrap/stage1/make_sheets_v2.py stage4_pages, save_pdf, gs_check, preview',
           'wall_s': round(time.time() - t, 1)}
    record('sheets', res)
    print(json.dumps(res, indent=1))


def flags():
    p = cli.parser(__doc__)
    p.add_argument('cmd', choices=('volume', 'scans', 'holo3', 'sheets', 'all'))
    p.add_argument('--date', metavar='YYYY-MM-DD', default=datetime.date.today().isoformat(),
                   help='default today, %(default)s')
    p.add_argument('--workers', default='4', help="holo3's workers, default %(default)s")
    return p


def main():
    a = cli.parse(flags())
    cmd = a.cmd
    date = a.date
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', date), date
    workers = int(a.workers)
    if cmd in ('volume', 'all'):
        volume()
    if cmd in ('scans', 'all'):
        scans()
    if cmd in ('holo3', 'all'):
        holo3_all(workers)
    if cmd in ('sheets', 'all'):
        sheets(date)


if __name__ == '__main__':
    main()
