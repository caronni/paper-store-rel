"""simulate.py -- the simulated round trip of one stage-5 print job, on
demand (2026-11-09, card 9 of bootstrap/PIPELINE-REVIEW-2026-11-08.md,
finding H4; the owner's ruling of 2026-11-08 evening on cards 9 and 21:
"they should only be on-demand, when full optimisation/minimisation is
requested", keyed by sha, never run by a plain build).

    PYTHONPATH=src:. env/bin/python bootstrap/stage5/simulate.py JOBDIR [--workers N] [--dry] [--out DIR]
        [--payload FILE] [--job-label DIR] [--keep-renders]

JOBDIR is one stage-5 job as stage5/sheets_e.py writes it
(OUT/stage5/<slug>/ of bootstrap/rebuild_v2.py: ps/pageNNN.ps, sheets.json,
print.pdf, print-duplex.ps).  The steps, as the hand runs of 2026-11-08 did
them (stage5/README.md, State 2026-11-08; STAGE1-REVAMP-2026-11-06.md, its
stage-5 section; the logs holo3-cmy.log, holo3-cmy8.log, holo3-k.log and
stage5-render.log of that session):

  1. the job key: the sha256 of the job's PostScript pages in order, that
     is of the listing '<sha256>  ps/<name>\\n', one line a page in
     sheets.json's page order (sha256sum's form); each page must be the
     one sheets.json names (its headed_ps_sha256), and ps/ must hold those
     pages and no other, else the job is refused (exit 1).  The key names
     the pages only: the folder, the PDF and the duplex job are not in it,
     so the same pages built into another print set have the same key.
  2. the skip: when DIR/simulate.json is a passing record (ok true) of the
     same key, the call is a no-op that says so (exit 0).  Any other content
     of DIR (a failed attempt, another key's record) is renamed to
     DIR.previous-N first (the first free N; nothing is removed).
  3. the renders: each headed page through bootstrap/gs.py's render at
     1200 dpi into DIR/render/pageNNN.tiff, tiff24nc with
     -dUseFastColor=true (ghostscript's plain CMYK arithmetic) for a colour
     row (cmy, cmy8), tiffgray for a K row (the row's family, the second
     field of sheets.json's format id).  ghostscript writes a time stamp
     into each TIFF, so the renders' sha256 differ from run to run; they are
     recorded, not keyed.
  4. the receiver, from the repository root, under /usr/bin/time -l (its
     peak RSS, as stage4/sheets_d.py takes it; since 2026-11-09):
         PYTHONPATH=src:. /usr/bin/time -l env/bin/python confetti3.py decode --format FORMAT
             --out DIR/rt.bin --workers N --diag 8023 --run-dir DIR/run RENDER... --dpi-force 1200 ...
     FORMAT the volume manifest's format id (sheets.json's format_id, the
     manifest's copy, checked against the manifest when the volume folder
     is there), one --dpi-force 1200 per scan in the scans' order (the
     receiver's declaration rule, src/holo/receiver/cli.py: the n-th --dpi
     or --dpi-force is the n-th scan's; the first K launch of 2026-11-08
     stopped there with the 18 folded into one), --diag 8023 always (the
     pane at localhost:8023), --run-dir DIR/run (since 2026-11-09; the
     receiver makes DIR/run.<its pid>/, so its run facts stay with the
     record; before, a mkdtemp folder under $TMPDIR).  Its output, stdout
     and stderr, is streamed to DIR/receiver.log and to this script's
     stdout as it runs; time's "maximum resident set size" line is in it.
  5. the verdict: VERIFIED when the receiver exited 0 with its VERIFIED
     line and DIR/rt.bin has the payload's sha256 and size as sheets.json
     names them, and, with --payload FILE (the payload itself, whose
     sha256 must be sheets.json's), equals FILE byte for byte; DIFFERS when
     the receiver recovered other bytes; NOT RECOVERED or FAILED (exit N)
     otherwise.  Exit 0 for VERIFIED, 1 for anything else.  After a
     VERIFIED verdict the 1200-dpi renders (DIR/render/) are deleted, unless
     --keep-renders; on any other verdict they stay, for the diagnosis
     (since 2026-11-09; they are 139 MB to 418 MB a page and were kept
     always before).  The record says which (render.kept, render.deleted).
  6. the record: DIR/simulate.json (format 'bootstrap-simulate 1'): the key
     and its rule, the job (its folder, sheets.json's sha256, the format
     id, the engine, the pages and the payload), the renders (dpi, device,
     options, gs version, each file's sha256 and size), the receiver (the
     command, the workers, its exit, the close line, K certified and
     needed, the tiles line, jobs and cpu seconds, the run dir it named,
     the wrapper and the peak RSS in MiB, max_rss_mb, None when time's
     line is missing),
     rt.bin's sha256 and size and how it was compared, the verdict, ok, and
     the wall seconds of the renders and the decode; and
     DIR/simulate.prov.json beside it by bootstrap/prov.py (the pages,
     sheets.json and the payload as inputs, the checks, the decisions).
     With --job-label DIR (since 2026-11-09) the record's job folder
     (job.dir, job.sheets_json) and the prov record's page and sheets.json
     inputs name DIR in place of JOBDIR, their sha256 taken from JOBDIR's
     files: rebuild_v2.py --simulate passes the job's folder in the landed
     OUT, since JOBDIR is in OUT.partial, which is renamed to OUT when the
     build passes; job.built_in names JOBDIR.  The lookup is by the key
     alone, so the label changes no lookup, only the folder the record
     names.

DIR is --out, by default bootstrap/build/stage5/simulate/<the key's first
16 hex>/ (bootstrap/paths.STAGE5_SIMULATE), outside any print set: a
rebuild's OUT.partial is emptied on every run, and the renders are 139 MB
(K) to 418 MB (RGB) a page.  bootstrap/rebuild_v2.py and bootstrap/status.py
look a job's record up there by its key (lookup()); a record written to
another --out is not found by them.

--dry renders nothing, decodes nothing and writes nothing: it prints the
job key, whether a passing record exists, what would be moved aside, and
the exact commands it would run.  --workers N, default 8 (the K run of
2026-11-08; the cmy and cmy8 runs of that day used 2 beside other work).

This is a heavy step: the decode of a row took 980 s to 4,754 s of cpu on
2026-11-08.  It runs only when it is called, by hand or by
bootstrap/rebuild_v2.py --simulate, never by a plain build.
"""
import filecmp
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.dirname(HERE)
ROOT = os.path.dirname(BOOT)
sys.path.insert(0, BOOT)
import cli    # noqa: E402  (bootstrap/cli.py: unknown flags refused, --help writes nothing)
import env as ENV  # noqa: E402  (bootstrap/env.py: PY, child_env)
import gs as GH    # noqa: E402  (bootstrap/gs.py: render, render_cmd, version)
import paths  # noqa: E402  (bootstrap/paths.py: STAGE5_SIMULATE)
import prov   # noqa: E402  (bootstrap/prov.py: simulate.prov.json)

FORMAT = 'bootstrap-simulate 1'
DPI = 1200
DIAG = 8023                    # every holo.receiver decode launch carries --diag 8023
RECEIVER = [ENV.PY, 'confetti3.py']    # the receiver's launcher, run with cwd ROOT and PYTHONPATH src:.
RECORD = 'simulate.json'
TIME = ['/usr/bin/time', '-l']         # the receiver's wrapper: its peak RSS, as stage4/sheets_d.py takes it
RUN_DIR = 'run'                        # --run-dir DIR/run; the receiver adds .<pid> (holo.receiver.cli.run_dir_for)
KEY_RULE = ("sha256 of the listing '<sha256>  ps/<name>\\n' of the job's headed PostScript pages, "
            "one line a page in sheets.json's page order")


def flags():
    p = cli.parser(__doc__)
    p.add_argument('jobdir', metavar='JOBDIR', help="one stage-5 job, sheets_e.py's output folder")
    p.add_argument('--workers', default='8', help="the receiver's workers, default %(default)s")
    p.add_argument('--dry', action='store_true', help='render nothing, decode nothing, write nothing: print the plan')
    p.add_argument('--out', metavar='DIR', help='default build/stage5/simulate/<the job key\'s first 16 hex>/')
    p.add_argument('--payload', metavar='FILE',
                   help="the payload, compared with rt.bin byte for byte; without it by sheets.json's sha256 and size")
    p.add_argument('--job-label', metavar='DIR',
                   help="the job's folder as the record names it, default JOBDIR (rebuild_v2.py passes the landed "
                        "OUT's; since 2026-11-09)")
    p.add_argument('--keep-renders', action='store_true',
                   help='keep DIR/render/ after a VERIFIED verdict (deleted then by default; kept on any other)')
    return p


def sha(p: str) -> str:
    return prov.sha256_file(p)


# ---------------------------------------------------------------- the job and its key

def job(jobdir: str) -> dict:
    """The job in jobdir: sheets.json and its pages in order, refused
    (ValueError) when ps/ does not hold exactly the pages sheets.json
    names."""
    jobdir = os.path.abspath(jobdir)
    sp = os.path.join(jobdir, 'sheets.json')
    if not os.path.isfile(sp):
        raise ValueError(f'{prov.shown(jobdir)}: no sheets.json (stage5/sheets_e.py writes it)')
    with open(sp) as f:
        sj = json.load(f)
    recs = sorted(sj.get('page_records') or [], key=lambda r: r['page'])
    if not recs:
        raise ValueError(f'{prov.shown(sp)}: no page_records')
    names = [r['ps'] for r in recs]
    psd = os.path.join(jobdir, 'ps')
    there = sorted(os.listdir(psd)) if os.path.isdir(psd) else []
    if there != sorted(names):
        raise ValueError(f'{prov.shown(psd)} holds {len(there)} files, sheets.json names {len(names)} pages')
    fmt = sj['format_id']
    return {'dir': jobdir, 'sheets': sp, 'rec': sj, 'format_id': fmt, 'family': fmt.split('@')[0].split('-')[1],
            'pages': [(n, os.path.join(psd, n), r.get('headed_ps_sha256')) for n, r in zip(names, recs)]}


def job_key(j: dict, sha_of=sha) -> tuple:
    """(the key, [(name, sha256)]) of the job j; each page checked against
    sheets.json's headed_ps_sha256 (ValueError when one differs)."""
    rows, bad = [], []
    for name, p, want in j['pages']:
        h = sha_of(p)
        rows.append((name, h))
        if want is not None and h != want:
            bad.append(name)
    if bad:
        raise ValueError(f"{prov.shown(j['dir'])}: {', '.join(bad)} not the page sheets.json names "
                         '(the job changed after stage5/sheets_e.py)')
    listing = ''.join(f'{h}  ps/{n}\n' for n, h in rows)
    return hashlib.sha256(listing.encode()).hexdigest(), rows


def default_out(key: str) -> str:
    return os.path.join(paths.STAGE5_SIMULATE, key[:16])


def passing(out: str, key: str):
    """out's simulate.json when it is a passing record of key, else None."""
    p = os.path.join(out, RECORD)
    try:
        with open(p) as f:
            rec = json.load(f)
    except (OSError, ValueError):
        return None
    return rec if rec.get('format') == FORMAT and rec.get('key') == key and rec.get('ok') is True else None


def lookup(jobdir: str, sha_of=sha) -> tuple:
    """(key, the record's path or None, the record or None) for the job in
    jobdir, by its key in the default store (rebuild_v2.py's and
    status.py's question: is there a passing simulation of exactly these
    pages?).  ValueError for a job that is refused."""
    key, _ = job_key(job(jobdir), sha_of)
    out = default_out(key)
    rec = passing(out, key)
    return key, (os.path.join(out, RECORD) if rec else None), rec


def summary(key: str, rec_path, rec) -> str:
    """One line on a job's simulation, for MANIFEST.txt, PRINT-SET.txt and status.py."""
    if rec is None:
        return (f'simulated round trip: no passing record for these pages (key {key[:16]}); '
                'bootstrap/stage5/simulate.py JOBDIR runs it, on demand')
    r = rec.get('receiver') or {}
    k = r.get('k') or [None, None]
    return (f"simulated round trip: {rec['verdict']} for these pages (key {key[:16]}), {prov.shown(rec_path)}; "
            f"K {k[0]} of {k[1]}, cpu {r.get('cpu_s')} s, {r.get('workers')} workers")


# ---------------------------------------------------------------- the plan

def device(j: dict) -> tuple:
    """(gs device, options) of the job's renders: grey for a K row, RGB with plain CMYK arithmetic otherwise."""
    return ('tiffgray', ()) if j['family'] == 'k' else ('tiff24nc', ('-dUseFastColor=true',))


def renders(j: dict, out: str) -> list:
    """[(page, render)] in page order."""
    return [(p, os.path.join(out, 'render', os.path.splitext(n)[0] + '.tiff')) for n, p, _ in j['pages']]


def receiver_cmd(fmt: str, rt: str, tiffs: list, workers: int, run_dir: str | None = None) -> list:
    """The receiver's command line, run with cwd ROOT; paths as prov.shown spells them (from ROOT when inside).
    run_dir: its --run-dir (the receiver adds .<pid>)."""
    cmd = RECEIVER + ['decode', '--format', fmt, '--out', prov.shown(rt), '--workers', str(workers),
                      '--diag', str(DIAG)]
    if run_dir is not None:
        cmd += ['--run-dir', prov.shown(run_dir)]
    cmd += [prov.shown(t) for t in tiffs]
    for _ in tiffs:
        cmd += ['--dpi-force', str(DPI)]
    return cmd


def render_page(ps: str, tiff: str, dev: str, options: tuple) -> None:
    """One headed page at DPI into tiff (the step tests replace)."""
    GH.render(ps, DPI, dev, out=tiff, options=options)


def run_receiver(cmd: list, log: str, stream) -> tuple:
    """cmd from ROOT with PYTHONPATH src:., its output streamed to log and stream -> (exit, the output)."""
    lines = []
    with open(log, 'w') as f:
        p = subprocess.Popen(cmd, cwd=ROOT, env=ENV.child_env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, bufsize=1)
        for line in p.stdout:
            f.write(line)
            f.flush()
            stream.write(line)
            stream.flush()
            lines.append(line)
        rc = p.wait()
    return rc, ''.join(lines)


def max_rss_mb(text: str) -> float | None:
    """The peak RSS in MiB from /usr/bin/time -l's "maximum resident set size" line (bytes on macOS), as
    stage4/sheets_d.py reads it; None without the line."""
    m = re.search(r'(\d+)\s+maximum resident set size', text)
    return round(int(m.group(1)) / 2 ** 20, 1) if m else None


def parse(text: str) -> dict:
    """The receiver's summary lines: close, tiles, K, jobs, cpu, run dir, the VERIFIED line."""
    def one(pat):
        m = re.search(pat, text, re.M)
        return m
    close = one(r'^close\s+(.*\S)\s*$')
    tiles = one(r'^tiles\s+(.*\S)\s*$')
    work = one(r'^work\s+jobs (\d+) · cpu ([\d.]+)s')
    k = re.search(r'\bK (\d+)/(\d+)', close[1]) if close else None
    ver = one(r'^VERIFIED (\d+) bytes sha256 ([0-9a-f]{64})\s*$')
    rd = one(r'^run dir: (.*\S)\s*$')
    nr = one(r'^NOT RECOVERED(.*)$')
    return {'close': close[1] if close else None, 'tiles': tiles[1] if tiles else None,
            'k': [int(k[1]), int(k[2])] if k else None, 'jobs': int(work[1]) if work else None,
            'cpu_s': float(work[2]) if work else None, 'run_dir': rd[1] if rd else None,
            'verified': {'bytes': int(ver[1]), 'sha256': ver[2]} if ver else None,
            'not_recovered': ('NOT RECOVERED' + nr[1]).strip() if nr else None}


def aside(out: str) -> str:
    """The first free out.previous-N."""
    n = 1
    while os.path.lexists(f'{out}.previous-{n}'):
        n += 1
    return f'{out}.previous-{n}'


# ---------------------------------------------------------------- the run

def run(jobdir: str, out: str = None, workers: int = 8, payload: str = None, dry: bool = False,
        stream=sys.stdout, job_label: str = None, keep_renders: bool = False) -> int:
    """The steps of the docstring -> the exit code (0 VERIFIED or a passing record already there, 1 otherwise).
    job_label: the folder the record names for the job (--job-label), default the job's own.
    keep_renders: keep DIR/render/ after a VERIFIED verdict (--keep-renders)."""
    def say(text=''):
        stream.write(text + '\n')
        stream.flush()

    try:
        j = job(jobdir)
        key, rows = job_key(j)
    except (ValueError, OSError, KeyError) as x:
        say(f'simulate: refused: {x}')
        return 1
    sj = j['rec']
    label = os.path.abspath(job_label) if job_label else j['dir']

    def named(p: str) -> str:
        """A path under the job's folder, as the label names it."""
        return os.path.join(label, os.path.relpath(p, j['dir']))
    out = os.path.abspath(out) if out else default_out(key)
    say(f"simulate: job {prov.shown(j['dir'])}, {sj.get('format_id')}, engine {sj.get('printer_id')}, "
        f"{len(rows)} pages")
    say(f'simulate: job key {key} ({KEY_RULE})')
    vol_man = os.path.join(j['dir'] + '-vol', 'manifest.json')
    if os.path.isfile(vol_man):
        with open(vol_man) as f:
            mf = json.load(f).get('format_id')
        if mf != j['format_id']:
            say(f"simulate: refused: sheets.json's format id {j['format_id']} is not its volume's {mf}")
            return 1
    if payload:
        payload = os.path.abspath(payload)
        ph = sha(payload)
        if ph != sj['payload_sha256']:
            say(f"simulate: refused: --payload {prov.shown(payload)} is {ph[:16]}, the job carries "
                f"{sj['payload_sha256'][:16]}")
            return 1
    rec = passing(out, key)
    if rec is not None:
        say(f'simulate: a passing record of these pages exists, {prov.shown(os.path.join(out, RECORD))} '
            f"({rec['verdict']}); nothing to do")
        return 0
    say(f'simulate: no passing record in {prov.shown(out)}')
    moved = aside(out) if os.path.lexists(out) and (not os.path.isdir(out) or os.listdir(out)) else None
    dev, opts = device(j)
    plan = renders(j, out)
    rt = os.path.join(out, 'rt.bin')
    rcmd = receiver_cmd(j['format_id'], rt, [t for _, t in plan], workers, os.path.join(out, RUN_DIR))
    wrap = list(TIME) if os.path.exists(TIME[0]) else []    # the peak RSS where /usr/bin/time is there
    if dry:
        if moved:
            say(f'would move {prov.shown(out)} to {os.path.basename(moved)} (it holds no passing record of this key)')
        say(f'would render {len(plan)} pages at {DPI} dpi, {dev}' + (f' {" ".join(opts)}' if opts else '') + ':')
        for ps, tiff in plan:
            say('  ' + shlex.join(GH.render_cmd(ps, DPI, dev, out=tiff, options=opts)))
        say(f'would run the receiver, from {ROOT}:')
        say('  PYTHONPATH=src:. ' + shlex.join(wrap + rcmd))
        say(f"would compare {prov.shown(rt)} with the payload {sj['payload_sha256'][:16]}, "
            f"{sj['payload_bytes']:,} B" + (f', byte for byte with {prov.shown(payload)}' if payload else
                                            ", by sha256 and size (no --payload)"))
        say(f'would write {prov.shown(os.path.join(out, RECORD))} and simulate.prov.json'
            + (f', the job named {prov.shown(label)} (--job-label)' if label != j['dir'] else ''))
        say(f"would {'keep' if keep_renders else 'delete'} {prov.shown(os.path.join(out, 'render'))}/ after a "
            'VERIFIED verdict' + (' (--keep-renders)' if keep_renders else '') + '; keep it on any other')
        say('simulate: --dry, nothing rendered, decoded or written')
        return 0

    if moved:
        os.rename(out, moved)
        say(f'simulate: {prov.shown(out)} moved to {os.path.basename(moved)}')
    os.makedirs(os.path.join(out, 'render'), exist_ok=True)
    t0 = time.time()
    files = []
    for ps, tiff in plan:
        render_page(ps, tiff, dev, opts)
        files.append({'path': prov.shown(tiff), 'sha256': sha(tiff), 'bytes': os.path.getsize(tiff)})
        say(f'simulate: rendered {os.path.basename(tiff)}')
    t1 = time.time()
    say('simulate: PYTHONPATH=src:. ' + shlex.join(wrap + rcmd))
    rc, text = run_receiver(wrap + rcmd, os.path.join(out, 'receiver.log'), stream)
    t2 = time.time()
    got = parse(text)
    rth = sha(rt) if os.path.isfile(rt) else None
    rtn = os.path.getsize(rt) if rth else None
    same = rth == sj['payload_sha256'] and rtn == sj['payload_bytes']
    if same and payload:
        same = filecmp.cmp(rt, payload, shallow=False)
    if rc == 0 and got['verified'] and rth:
        verdict = 'VERIFIED' if same else 'DIFFERS'
    else:
        verdict = 'NOT RECOVERED' if got['not_recovered'] else f'FAILED (exit {rc})'
    ok = verdict == 'VERIFIED'
    rdir = os.path.join(out, 'render')
    kept = keep_renders or not ok
    if not kept:                                  # since 2026-11-09: the renders go after a VERIFIED verdict
        shutil.rmtree(rdir)
        say(f'simulate: {prov.shown(rdir)}/ deleted after the VERIFIED verdict (--keep-renders keeps it)')
    rec = {'format': FORMAT, 'key': key, 'key_rule': KEY_RULE,
           'job': {'dir': prov.shown(label), 'sheets_json': prov.shown(named(j['sheets'])),
                   **({'built_in': prov.shown(j['dir'])} if label != j['dir'] else {}),
                   'sheets_json_sha256': sha(j['sheets']), 'format_id': j['format_id'],
                   'printer_id': sj.get('printer_id'), 'header': sj.get('header'), 'pages': len(rows),
                   'ps': [{'name': n, 'sha256': h} for n, h in rows],
                   'payload_sha256': sj['payload_sha256'], 'payload_bytes': sj['payload_bytes']},
           'render': {'dpi': DPI, 'device': dev, 'options': list(opts), 'gs': GH.version(), 'files': files,
                      'kept': kept, 'deleted': not kept,
                      'rule': ('deleted after a VERIFIED verdict unless --keep-renders; kept on any other verdict '
                               '(since 2026-11-09)'),
                      'why': ('--keep-renders' if keep_renders else f'the verdict {verdict}, kept for the diagnosis')
                      if kept else 'the verdict VERIFIED'},
           'receiver': {'command': rcmd, 'wrapper': wrap, 'cwd': '.', 'workers': int(workers), 'exit': rc,
                        'close': got['close'], 'max_rss_mb': max_rss_mb(text),
                        'tiles': got['tiles'], 'k': got['k'], 'jobs': got['jobs'], 'cpu_s': got['cpu_s'],
                        'run_dir': got['run_dir'], 'run_dir_flag': prov.shown(os.path.join(out, RUN_DIR)),
                        'verified_line': got['verified'],
                        'not_recovered': got['not_recovered'], 'log': prov.shown(os.path.join(out, 'receiver.log'))},
           'rt': {'path': prov.shown(rt), 'sha256': rth, 'bytes': rtn,
                  'compared': 'byte for byte with ' + prov.shown(payload) if payload else
                  "by sha256 and size against sheets.json's payload"},
           'verdict': verdict, 'ok': ok, 'wall_s': {'render': round(t1 - t0, 1), 'decode': round(t2 - t1, 1)}}
    rp = os.path.join(out, RECORD)
    with open(rp + '.tmp', 'w') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    os.replace(rp + '.tmp', rp)
    ins = [prov.entry(named(j['sheets']), sha(j['sheets']), role="the job's sheets.json")]
    ins += [prov.entry(named(p), h, role=f'page {n}') for (n, p, _), (_, h) in zip(j['pages'], rows)]
    if payload:
        ins.append(prov.entry(payload, sj['payload_sha256'], role='the payload'))
    checks = [prov.check("the job's pages are the ones sheets.json names", True, key),
              prov.check('the receiver exited 0 with its VERIFIED line', rc == 0 and bool(got['verified']),
                         got['close']),
              prov.check('rt.bin is the payload' + (' byte for byte' if payload else ' by sha256 and size'), same,
                         rth)]
    decisions = [prov.decision('workers', 'the --workers flag (default 8)', int(workers)),
                 prov.decision('render', 'the hand runs of 2026-11-08: 1200 dpi, RGB with -dUseFastColor for a '
                               'colour row, grey for K', dev),
                 prov.decision('the renders after the verdict', 'deleted after VERIFIED unless --keep-renders, '
                               'kept on any other verdict', 'kept' if kept else 'deleted')]
    prov.write(rp, os.path.abspath(__file__), ins, checks, decisions)
    say(f"simulate: {verdict}; K {(got['k'] or ['?', '?'])[0]} of {(got['k'] or ['?', '?'])[1]}, cpu "
        f"{got['cpu_s']} s; {prov.shown(rp)}")
    return 0 if ok else 1


def main():
    a = cli.parse(flags())
    sys.exit(run(a.jobdir, a.out, int(a.workers), a.payload, a.dry, job_label=a.job_label,
                 keep_renders=a.keep_renders))


if __name__ == '__main__':
    main()
