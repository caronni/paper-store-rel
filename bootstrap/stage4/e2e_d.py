"""e2e_d.py -- stage 4's one command: the tree, d.py, the packing and its
round trip, the cleanliness of d.py, the round trip under the oldest
promised Python, the sheets, and every number of the stage in one record.

'all' runs, in order, each step a subprocess with sys.executable and
PYTHONPATH=src:. from the worktree's root:
  tree    make_d_ata.py (--fresh passes make_d_ata --fresh)
  dpy     make_d.py
  orders  orders_d.py (the search for the cm2 orders on d.py,
          build/stage4/orders.json; since 2026-11-09 by the objective
          of the cm2 bytes plus the header's 1 B per order, card 22,
          and pack takes its winner: the optimum, no hand step)
  pack    pack_d.py --check (the encode at orders.json's orders, payload.bin
          read back through the chain's decoder, then d.py on d.ata with the
          system python3 against the tree), and `python3 --version` of that
          check
  check   d.py's cleanliness: it compiles; no '#' at all; it imports os and
          sys only; no 'big'; exactly one open(__file__); its first line is
          'import os'.  Then the round trip under the oldest promised Python
          when it is on PATH (python3.11: d.py and d.ata copied to a scratch
          folder, `python3.11 d.py out`, dircmp against the tree, as
          pack_d.check does); else 'python3.11: not present' and the system
          python3's version from pack's check
  sheets  sheets_d.py all (--date, --workers passed on; --no-sheets skips it),
          then build/stage4/sheets/sheets.json folded in
and then writes build/stage4/stage4.json (record).  One step alone:
`e2e_d.py tree|dpy|orders|pack|check|sheets`; `e2e_d.py record` folds what is on
disk into stage4.json without running anything.

THE RECORD, build/stage4/stage4.json: tree (repo, commit, rule, files,
bytes, prose removed, manifest sha256, from d.ata.json, and the count on
disk), d_py (bytes, lines, sha256, cm2 bytes from the payload's header,
whether it is make_d's output now and the d.py pack_d packed with), orders
(orders.json's winner, its cm2 size, the method, the elimination's steps or
the search's pool and top five, the wall time, and whether it ran on this
d.py; since 2026-11-09 order_cost_bytes and objective_bytes when orders.json
names them), d_ata
(bytes, sha256, CRC-32, whether the CRC matches the tree now, the stream's
bytes, sha256 and file count, whether the stream matches pack.json's),
payload (bytes, sha256, the header's orders, the layout checked against
d.ata and orders.json, pack_d's read-back, pack_d.PLANNER's 2-page and
3-page lines RECORDED in bootstrap/stage4/README.md, the margin under the
2-page line, the pages by that line), times (the orders search's wall from
orders.json, encode and decode from pack.json, the oldest Python's decode,
each step's wall), python (the
interpreter, the children's, pack's python3, the oldest), check (the last
cleanliness and oldest-Python result, with the d.py sha it ran on), sheets
(sheets.json as written, or absent; sheets_digest: its pages, the holo3
round trips byte-exact against payload.bin now, the PDF's sha), git (the
worktree's HEAD and whether it is dirty: rev-parse and status, read-only),
steps (each step's command line, exit code, wall seconds, time, last
lines).  Since 2026-11-08 (card 12 of PIPELINE-REVIEW-2026-11-08.md) every
write of stage4.json also writes stage4.prov.json beside it
(bootstrap/prov.py: the inputs it folds by sha256, the checks, the orders'
rule).  'verdict' names the consistency flags that are False (d_py,
orders, d_ata, payload, check.current, sheets_digest); 'all' fails when any is.  A step
that fails stops the run; stage4.json then keeps its fold and gains only
the step, 'last_failure' and, for check, the check result.

THE REFUSAL.  Every command, record too, refuses without --fresh while
build/stage4/d.ata.json's manifest_sha256 differs from the last
stage4.json's (tree.manifest_sha256): the d.py/d.ata pair on disk belongs to
the tree of that record, and a different tree would overwrite it.  'all'
and 'tree' check again after make_d_ata.py, before make_d.py and pack_d.py
run.  --fresh is the deliberate rebuild.  With no stage4.json there is
nothing to refuse.  The tree folder itself is replaced before either
refusal; d.py and d.ata are not.

  env/bin/python bootstrap/stage4/e2e_d.py all [--fresh] [--no-sheets] [--date D] [--workers N]
  env/bin/python bootstrap/stage4/e2e_d.py tree|dpy|orders|pack|check|sheets|record [--fresh]
'all' takes about 19 minutes (MEASURED 2026-11-09, the cold run, stage4.json
steps: tree 4.3 s, orders 24.5 s, pack 913 s, the encode 501 s and its check
408 s, sheets 195 s; 2026-11-03: about 20 minutes, orders 180 s, pack 845 s,
the encode 441 s and its check 402 s, sheets 196 s), about 1.4 GB per
encode or decode (ESTIMATE, DECODER.md section 1) and 2.8 GB peak in holo3 at
4 workers (MEASURED, sheets.json max_rss_mb).
"""
import ast
import datetime
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for _p in (os.path.join(ROOT, 'bootstrap', 'r3', 'arch'), HERE, os.path.join(ROOT, 'bootstrap', 'typed')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
sys.path.insert(0, os.path.join(ROOT, 'bootstrap'))
import cli      # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import make_d   # noqa: E402
import pack_d   # noqa: E402
import prov     # noqa: E402  (bootstrap/prov.py, 2026-11-08: stage4.prov.json beside stage4.json)

BUILD = os.path.join(ROOT, 'bootstrap', 'build', 'stage4')
TREE = os.path.join(BUILD, 'tree')
DPY = os.path.join(BUILD, 'd.py')
DATA = os.path.join(BUILD, 'd.ata')
PAYLOAD = os.path.join(BUILD, 'payload.bin')
DATA_JSON = os.path.join(BUILD, 'd.ata.json')
PACK_JSON = os.path.join(BUILD, 'pack.json')
ORDERS_JSON = os.path.join(BUILD, 'orders.json')
SHEETS_JSON = os.path.join(BUILD, 'sheets', 'sheets.json')
REC = os.path.join(BUILD, 'stage4.json')
OLDEST = 'python3.11'                 # the oldest promised Python: int.from_bytes without 'big'
STEPS = ('tree', 'dpy', 'orders', 'pack', 'check', 'sheets')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('cmd', choices=STEPS + ('all', 'record'))
    p.add_argument('--fresh', action='store_true', help='the deliberate rebuild (past the refusal)')
    p.add_argument('--no-sheets', action='store_true', help="all: without the sheets step")
    p.add_argument('--date', help="the sheets step's --date (sheets_d.py's default: today)")
    p.add_argument('--workers', help="the sheets step's --workers (sheets_d.py's default: 4)")
    return p


A = None   # main()'s flags


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return datetime.datetime.now().isoformat(timespec='seconds')


def rel(p):
    return os.path.relpath(p, ROOT) if os.path.isabs(p) and p.startswith(ROOT) else p


# ----------------------------------------------------------------- the refusal

def guard(fresh, when):
    if fresh:
        return
    last, now_ = load(REC), load(DATA_JSON)
    want = ((last or {}).get('tree') or {}).get('manifest_sha256')
    have = (now_ or {}).get('manifest_sha256')
    if want and have and want != have:
        raise SystemExit('e2e_d: %s: build/stage4/d.ata.json\'s manifest %s is not the last stage4.json\'s %s; '
                         'the d.py/d.ata pair would be overwritten by a different tree; --fresh rebuilds deliberately'
                         % (when, have[:12], want[:12]))


# ----------------------------------------------------------------- the steps

def run(cmd):
    """cmd as a subprocess from ROOT with PYTHONPATH=src:.; its output echoed; (exit, wall, last lines)."""
    env = dict(os.environ, PYTHONPATH='src:.')
    t = time.time()
    p = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    tail = []
    for line in p.stdout:
        sys.stdout.write(line)
        sys.stdout.flush()
        tail = (tail + [line.rstrip('\n')])[-6:]
    rc = p.wait()
    return rc, round(time.time() - t, 1), tail


def step_row(cmd, rc, wall, tail, **more):
    return dict({'cmd': shlex.join(rel(c) for c in cmd), 'exit': rc, 'wall_s': wall, 'at': now(), 'tail': tail}, **more)


def py_version(exe):
    try:
        r = subprocess.run([exe, '--version'], capture_output=True, text=True)
        return (r.stdout or r.stderr).strip()
    except FileNotFoundError:
        return None


def clean(path):
    """d.py's cleanliness, the owner's rulings of 2026-11-02 (README.md, d.py's shape)."""
    text = open(path, encoding='utf-8').read()
    r = {'d_py_sha256': sha(text.encode())}
    try:
        tree = ast.parse(text, path)
        compile(text, path, 'exec')
        r['compiles'] = True
    except SyntaxError as e:
        tree, r['compiles'] = None, 'SyntaxError: %s' % e
    mods = set()
    for node in ast.walk(tree) if tree else ():
        if isinstance(node, ast.Import):
            mods.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            mods.add('from ' + (node.module or '.'))
    r['imports'] = sorted(mods)
    r['hash_chars'] = text.count('#')
    r['big'] = text.count("'big'") + text.count('"big"')
    r['open_file'] = text.count('open(__file__')
    r['first_line'] = text.split('\n', 1)[0]
    r['ok'] = (r['compiles'] is True and r['hash_chars'] == 0 and mods == {'os', 'sys'} and r['big'] == 0
               and r['open_file'] == 1 and r['first_line'] == 'import os')
    return r


def oldest_round_trip():
    exe = shutil.which(OLDEST)
    if not exe:
        last = (load(REC) or {}).get('steps', {}).get('pack', {})
        return {'python': OLDEST, 'present': False, 'note': '%s: not present' % OLDEST,
                'system_python3_of_pack_check': last.get('python3') or py_version('python3')}
    return dict({'python': OLDEST, 'present': True, 'path': exe, 'version': py_version(exe)},
                **pack_d.check(DPY, DATA, TREE, python=exe))


def do(name, fresh):
    """One step; (row, extra record fields or None)."""
    me = os.path.join(HERE, '%s.py')
    if name == 'tree':
        cmd = [sys.executable, me % 'make_d_ata'] + (['--fresh'] if fresh else [])
        return step_row(cmd, *run(cmd)), None
    if name == 'dpy':
        cmd = [sys.executable, me % 'make_d']
        return step_row(cmd, *run(cmd)), None
    if name == 'orders':
        cmd = [sys.executable, me % 'orders_d']
        return step_row(cmd, *run(cmd)), None
    if name == 'pack':
        cmd = [sys.executable, me % 'pack_d', '--check']
        return step_row(cmd, *run(cmd), python3=py_version('python3')), None
    if name == 'check':
        t = time.time()
        c = clean(DPY)
        print('e2e_d check: d.py %s: compiles %s, %d #, imports %s, %d \'big\', %d open(__file__), first line %r'
              % ('clean' if c['ok'] else 'NOT CLEAN', c['compiles'], c['hash_chars'], ', '.join(c['imports']),
                 c['big'], c['open_file'], c['first_line']), flush=True)
        o = oldest_round_trip()
        print('e2e_d check: %s' % (o['note'] + ', pack\'s check ran on ' + str(o['system_python3_of_pack_check'])
                                   if not o['present'] else '%s round trip %s, decode %s s'
                                   % (o['version'], 'OK' if o['ok'] else 'FAILED', o['decode_s'])), flush=True)
        ok = c['ok'] and o.get('ok', True)
        cmd = ['e2e_d.py', 'check', '(in-process: cleanliness)'] + ([OLDEST, 'd.py', 'out'] if o['present'] else [])
        return step_row(cmd, 0 if ok else 1, round(time.time() - t, 1), []), {'cleanliness': c, 'oldest': o, 'at': now()}
    if name == 'sheets':
        cmd = [sys.executable, me % 'sheets_d', 'all']
        for k in ('date', 'workers'):
            if getattr(A, k):
                cmd += ['--' + k, getattr(A, k)]
        return step_row(cmd, *run(cmd)), None
    raise SystemExit(__doc__)


# ----------------------------------------------------------------- the record

def git_state():
    def g(*a):
        r = subprocess.run(['git', '--no-optional-locks', '-C', ROOT] + list(a), capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    status = g('status', '--porcelain')
    return {'head': g('rev-parse', 'HEAD'), 'branch': g('rev-parse', '--abbrev-ref', 'HEAD'),
            'dirty': None if status is None else bool(status),
            'dirty_paths': None if status is None else len(status.splitlines())}


def fold(old):
    """Every number of the stage from what is on disk; old's check, steps kept."""
    rec = {'written': now(), 'by': 'e2e_d.py ' + ' '.join(sys.argv[1:])}
    dj, pj, oj = load(DATA_JSON) or {}, load(PACK_JSON) or {}, load(ORDERS_JSON) or {}
    tree = {k: dj.get(k) for k in ('repo', 'commit', 'rule', 'files', 'bytes_from_commit', 'bootstrap_bytes', 'bytes_written',
                                   'prose_bytes_removed', 'manifest_sha256', 'tables_form')}
    if os.path.isdir(TREE):
        files = pack_d.tree_files(TREE)
        tree['files_on_disk'] = len(files)
        tree['bytes_on_disk'] = sum(os.path.getsize(os.path.join(TREE, p)) for p in files)
    rec['tree'] = tree
    dpy = open(DPY, 'rb').read() if os.path.isfile(DPY) else None
    pay = open(PAYLOAD, 'rb').read() if os.path.isfile(PAYLOAD) else None
    dat = open(DATA, 'rb').read() if os.path.isfile(DATA) else None
    orders, block, rest = pack_d.parse(pay) if pay else (None, None, None)
    c = len(block) if pay else None
    if dpy is not None:
        made = make_d.assemble(make_d.TEMPLATE, make_d.DECODER).encode()
        rec['d_py'] = {'bytes': len(dpy), 'lines': dpy.count(b'\n'), 'sha256': sha(dpy), 'cm2_bytes': c,
                       'is_make_d_output': made == dpy, 'packed_with_this_d_py': pj.get('d_py_sha256') == sha(dpy)}
    if oj:
        se = oj.get('search') or {}
        rec['orders'] = {'orders': oj.get('orders'), 'cm2_bytes': oj.get('cm2_bytes'),
                         'method': oj.get('method', 'greedy'), 'rule': oj.get('rule'),
                         'steps': len(oj['path']) - 1 if oj.get('path') else None,
                         'pool': se.get('pool'), 'top': (se.get('top') or [])[:5], 'wall_s': oj.get('wall_s'),
                         'd_py_sha256': (oj.get('d_py') or {}).get('sha256'),
                         'of_this_d_py': dpy is not None and (oj.get('d_py') or {}).get('sha256') == sha(dpy)}
        # since 2026-11-09 (card 22): the objective the record was made under, when it names one
        rec['orders'].update({k: oj[k] for k in ('order_cost_bytes', 'objective_bytes') if k in oj})
    if dat is not None:
        da = {'bytes': len(dat), 'sha256': sha(dat), 'crc32': dat[:4].hex(),
              'decoded_bytes': int.from_bytes(dat[4:8], 'big'), 'ratio': pj.get('ratio'),
              'files_in_stream': pj.get('files_in_stream'), 'stream_bytes': pj.get('stream_bytes'),
              'stream_sha256': pj.get('stream_sha256'), 'is_pack_json_d_ata': pj.get('d_ata_sha256') == sha(dat)}
        if os.path.isdir(TREE):
            data = pack_d.stream(TREE, pack_d.stream_paths(TREE))
            da['stream_matches_tree'] = sha(data) == pj.get('stream_sha256') and len(data) == da['decoded_bytes']
            da['crc_matches_tree'] = pack_d.crc(TREE, data) == dat[:4]
        rec['d_ata'] = da
    if pay is not None:
        n = len(pay)
        rec['payload'] = {
            'bytes': n, 'sha256': sha(pay), 'layout': pack_d.LAYOUT, 'orders': list(orders),
            'header_bytes': 3 + len(orders),
            'layout_ok': (dat is not None and rest == dat and len(pay) == 3 + len(orders) + c + len(dat)
                          and list(orders) == sorted(set(orders)) and list(orders) == oj.get('orders')),
            'read_back': pj.get('payload_check'),
            'read_back_ok': ((pj.get('payload_check') or {}).get('ok') and pj.get('payload_sha256') == sha(pay)
                             if pj.get('payload_check') else None),
            'is_pack_json_payload': pj.get('payload_sha256') == sha(pay),
            'planner': dict(pack_d.PLANNER, source=pack_d.PLANNER_SOURCE),
            'margin_under_2_pages': pack_d.PLANNER['pages_2'] - n,
            'margin_under_3_pages': pack_d.PLANNER['pages_3'] - n,
            'pages_by_planner': 2 if n <= pack_d.PLANNER['pages_2'] else 3 if n <= pack_d.PLANNER['pages_3'] else '>3'}
    steps = {k: (old.get('steps') or {})[k] for k in STEPS if k in (old.get('steps') or {})}
    check = old.get('check')
    if check and dpy is not None:
        check = dict(check, current=check.get('cleanliness', {}).get('d_py_sha256') == sha(dpy))
    rec['check'] = check
    rec['times'] = {'orders_search_s': oj.get('wall_s'), 'encode_s': pj.get('encode_s'),
                    'decode_s': (pj.get('check') or {}).get('decode_s'),
                    'decode_oldest_s': ((check or {}).get('oldest') or {}).get('decode_s'),
                    'steps_wall_s': {k: v.get('wall_s') for k, v in steps.items()}}
    rec['python'] = {'interpreter': sys.executable, 'version': sys.version.split()[0],
                     'pack_d': pj.get('python'), 'pack_check_python3': (steps.get('pack') or {}).get('python3'),
                     'oldest': ((check or {}).get('oldest') or {}).get('version')
                     or ((check or {}).get('oldest') or {}).get('note')}
    sh = load(SHEETS_JSON)
    rec['sheets'] = sh if sh is not None else {'present': False, 'path': rel(SHEETS_JSON)}
    rec['sheets_digest'] = digest(sh, sha(pay) if pay is not None else None)
    rec['git'] = git_state()
    rec['steps'] = steps
    if old.get('last_failure'):
        rec['last_failure'] = old['last_failure']
    bad = verdict(rec)
    rec['verdict'] = {'ok': not bad, 'false': bad}
    return rec


def verdict(rec):
    """The dotted names of the record's consistency flags that are exactly False."""
    flags = [('d_py', 'is_make_d_output'), ('d_py', 'packed_with_this_d_py'), ('orders', 'of_this_d_py'),
             ('d_ata', 'crc_matches_tree'), ('d_ata', 'stream_matches_tree'), ('payload', 'layout_ok'),
             ('payload', 'read_back_ok'), ('check', 'current'),
             ('sheets_digest', 'volume_of_this_payload')]
    bad = ['%s.%s' % f for f in flags if (rec.get(f[0]) or {}).get(f[1]) is False]
    h3 = (rec.get('sheets_digest') or {}).get('holo3_byte_exact') or {}
    return bad + ['sheets_digest.holo3_byte_exact.%s' % v for v, ok in h3.items() if ok is False]


def digest(sh, pay_sha):
    """The sheets' record in one line's worth: pages, the holo3 round trips, the PDF; against payload.bin now."""
    if sh is None:
        return None
    vol, h3, she = sh.get('volume') or {}, sh.get('holo3') or {}, sh.get('sheets') or {}
    return {'date': she.get('date'), 'pages': vol.get('pages'), 'pages_expected': vol.get('pages_expected'),
            'volume_of_this_payload': vol.get('payload_sha256') == pay_sha if vol else None,
            'holo3_byte_exact': {v: r.get('payload_byte_exact') and r.get('payload_sha256') == pay_sha
                                 for v, r in h3.items() if isinstance(r, dict)},
            'pdf': she.get('pdf'), 'pdf_sha256': she.get('pdf_sha256'), 'pdf_pages': she.get('pdf_pages'),
            'pdf_of_this_payload': she.get('payload_sha256') == pay_sha if she.get('payload_sha256') else None,
            'header': she.get('header'),
            'steps_present': sorted(k for k in sh if isinstance(sh[k], dict))}


def write(rec):
    os.makedirs(BUILD, exist_ok=True)
    with open(REC, 'w') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    write_prov(rec)                   # since 2026-11-08 (card 12): stage4.prov.json, additive


def write_prov(rec):
    """stage4.prov.json beside stage4.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from the record's
    values: the step records and products it folds (each hashed as it is on
    disk now, as fold() read them), the tree, the source repository at its
    commit; the checks: the verdict's flags, each step's exit, d.py's
    cleanliness, the payload's read-back, the holo3 round trips; the order
    tuple's rule.  Written on every write, a failed step's too."""
    t = rec.get('tree') or {}
    ins = [prov.entry(p) for p in (DATA_JSON, PACK_JSON, ORDERS_JSON, SHEETS_JSON, DPY, DATA, PAYLOAD) if os.path.exists(p)]
    if os.path.isdir(TREE):
        ins.append(prov.entry(TREE, role="make_d_ata.py's tree"))
    if t.get('repo'):
        ins.append({'path': t['repo'], 'kind': 'git', 'commit': t.get('commit'), 'sha256': None,
                    'role': "the release's repository, d.ata's source (make_d_ata.py)"})
    checks = [prov.check('verdict: no consistency flag False', (rec.get('verdict') or {}).get('ok'),
                         (rec.get('verdict') or {}).get('false'))]
    checks += [prov.check(f'step {k} exit 0', not v.get('exit'), v.get('cmd')) for k, v in (rec.get('steps') or {}).items()]
    ck = rec.get('check') or {}
    if ck:
        checks.append(prov.check("d.py's cleanliness", (ck.get('cleanliness') or {}).get('ok'), ck.get('at')))
    pay = rec.get('payload') or {}
    if pay:
        checks.append(prov.check("payload.bin read back by pack_d --check", pay.get('read_back_ok')))
    for v, ok in ((rec.get('sheets_digest') or {}).get('holo3_byte_exact') or {}).items():
        checks.append(prov.check(f'holo3 {v} byte-exact against payload.bin', ok))
    if rec.get('last_failure'):
        checks.append(prov.check('the last run', False, rec['last_failure']))
    o = rec.get('orders') or {}
    decisions = [prov.decision('the cm2 orders of d.py', o.get('rule') or o.get('method') or 'orders.json', o.get('orders'))] if o else []
    return prov.write(REC, os.path.abspath(__file__), ins, checks, decisions)


def summary(rec):
    t, d, a, p = rec['tree'], rec.get('d_py') or {}, rec.get('d_ata') or {}, rec.get('payload') or {}
    f = lambda v: format(v, ',') if isinstance(v, int) and not isinstance(v, bool) else str(v)  # noqa: E731
    print('stage4: the tree %s files (%s on disk), %s B, %s %s, manifest %s' % (
        f(t.get('files')), f(t.get('files_on_disk')), f(t.get('bytes_written')), t.get('rule'),
        (t.get('commit') or '')[:8], (t.get('manifest_sha256') or '')[:12]))
    print('stage4: d.py %s B, %s lines, sha %s, cm2 %s B, make_d\'s output %s, packed with it %s' % (
        f(d.get('bytes')), f(d.get('lines')), (d.get('sha256') or '')[:12], f(d.get('cm2_bytes')),
        d.get('is_make_d_output'), d.get('packed_with_this_d_py')))
    o = rec.get('orders') or {}
    print('stage4: orders %s (cm2 %s B, %s, %s s), of this d.py %s' % (
        o.get('orders'), f(o.get('cm2_bytes')), o.get('method'), o.get('wall_s'), o.get('of_this_d_py')))
    print('stage4: d.ata %s B, sha %s, CRC %s (matches the tree %s), stream %s B in %s files (matches %s)' % (
        f(a.get('bytes')), (a.get('sha256') or '')[:12], a.get('crc32'), a.get('crc_matches_tree'),
        f(a.get('stream_bytes')), f(a.get('files_in_stream')), a.get('stream_matches_tree')))
    if p:
        print('stage4: payload %s B (header %s B, orders %s), sha %s, layout %s; %s pages by the planner (2 hold %s B, 3 hold %s B, RECORDED); '
              '%s B under the 2-page line' % (f(p['bytes']), p['header_bytes'], p['orders'], p['sha256'][:12], 'OK' if p['layout_ok'] else 'WRONG',
                                              p['pages_by_planner'], f(p['planner']['pages_2']),
                                              f(p['planner']['pages_3']), f(p['margin_under_2_pages'])))
    ti, py = rec['times'], rec['python']
    print('stage4: orders search %s s, encode %s s, decode %s s, oldest decode %s s; steps %s' % (
        ti['orders_search_s'], ti['encode_s'], ti['decode_s'], ti['decode_oldest_s'],
        ', '.join('%s %s s' % kv for kv in ti['steps_wall_s'].items()) or 'none recorded'))
    print('stage4: python %s (%s), pack_d %s, pack\'s check %s, oldest %s' % (
        py['version'], py['interpreter'], py['pack_d'], py['pack_check_python3'], py['oldest']))
    ck = rec.get('check')
    print('stage4: check %s' % ('none recorded' if not ck else '%s, d.py clean %s, current %s' % (
        ck.get('at'), ck['cleanliness']['ok'], ck.get('current'))))
    sd = rec.get('sheets_digest')
    print('stage4: sheets %s' % ('absent (%s)' % rec['sheets']['path'] if not sd else
                                 '%s: %s pages (expected %s), the volume of this payload %s, holo3 byte-exact %s, '
                                 'PDF %s pages sha %s' % (
                                     sd['date'], sd['pages'], sd['pages_expected'], sd['volume_of_this_payload'],
                                     ', '.join('%s %s' % kv for kv in sd['holo3_byte_exact'].items()) or 'none',
                                     sd['pdf_pages'], (sd['pdf_sha256'] or '')[:12])))
    g = rec['git']
    print('stage4: git %s %s%s; written %s' % (g['branch'], (g['head'] or '')[:8],
                                              ' dirty (%s paths)' % g['dirty_paths'] if g['dirty'] else ' clean' if g['dirty'] is False else ' (no git)',
                                              rel(REC)))


def main():
    global A
    A = cli.parse(flags())
    cmd = A.cmd
    fresh = A.fresh
    guard(fresh, cmd)
    old = load(REC) or {}
    if cmd == 'record':
        rec = fold(old)
        write(rec)
        summary(rec)
        return
    todo = [s for s in STEPS if s != 'sheets' or not A.no_sheets] if cmd == 'all' else [cmd]
    for name in todo:
        print('e2e_d: step %s' % name, flush=True)
        row, extra = do(name, fresh)
        old.setdefault('steps', {})[name] = row
        if extra is not None:
            old['check'] = extra
        if row['exit']:
            old['last_failure'] = {'step': name, 'exit': row['exit'], 'at': row['at']}
            write(old)
            raise SystemExit('e2e_d: step %s exited %s; stage4.json keeps its fold, the step recorded'
                             % (name, row['exit']))
        if name == 'tree':
            guard(fresh, 'after make_d_ata')
    lf = old.get('last_failure')
    if cmd == 'all' or (lf and lf.get('step') in todo):
        old.pop('last_failure', None)
    rec = fold(old)
    write(rec)
    summary(rec)
    if cmd == 'all' and rec['verdict']['false']:
        raise SystemExit('e2e_d: not qualified: ' + ', '.join(rec['verdict']['false']))


if __name__ == '__main__':
    main()
