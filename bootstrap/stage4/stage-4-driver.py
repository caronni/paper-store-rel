#!/usr/bin/env python3
"""stage-4-driver.py -- the door to the release.  Draft of 2026-11-01; the dpi made mandatory 2026-11-02.

You hold stage 4 of the paper-store bootstrap: this directory is holo3's
receiver and the analyzer, stripped of their prose, with the data they need.
They read the dense printed pages of the NEXT stage, the full release.  This
program does three things, in order, and tells you what it does:

  python3 stage-4-driver.py setup
      makes a Python environment in env/ beside this file and installs the
      packages requirements.txt names (numpy, scipy, pillow, tifffile,
      cryptography and the rest).  Python 3.11 or newer; the free-threaded
      3.14 build (python3.14t) is preferred because the receiver runs its
      workers in threads.
  python3 stage-4-driver.py decode --format FORMAT_ID --dpi DPI [--workers N] [--out DIR] SCAN...
      runs the receiver over your scans of the release pages (colour TIFF,
      1200 or 2400 dpi) and writes DIR/payload.bin when the volume closes, plus
      DIR/run/ with everything the receiver learned.  The format id is
      printed on the pages' margin.  The dpi is the scans' resolution, one
      value for all of them: the receiver does not read it from the files.
  python3 stage-4-driver.py analyze --run-dir DIR/run [--out DIR]
      runs the analyzer's ladder over a decode that did not close, to mint
      the certificates the receiver could not; stage-4-readme.md says how
      they go back into the decode, and how to run the slower, larger pass.

With no command it asks: it sets up if env/ is missing, asks for the format
id and the scan files, decodes, and offers the analyzer if the volume did
not close.  Nothing here needs the network except setup's package install.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.join(HERE, 'env')
SRC = os.path.join(HERE, 'src')
REQ = os.path.join(HERE, 'requirements.txt')
PY = os.path.join(ENV, 'bin', 'python')
MIN_PYTHON = (3, 11)
RELEASE_FORMAT = None          # the build bakes the release pages' format id here; None asks for it


def say(*a):
    print('stage 4:', *a, flush=True)


def die(msg):
    sys.exit(f'stage 4: {msg}')


def find_python():
    """The interpreter for env/: python3.14t if there is one, else this one."""
    for name in ('python3.14t', 'python3.14', 'python3'):
        p = shutil.which(name)
        if p:
            v = subprocess.run([p, '-c', 'import sys; print(sys.version_info[0], sys.version_info[1])'],
                               capture_output=True, text=True).stdout.split()
            if len(v) == 2 and tuple(map(int, v)) >= MIN_PYTHON:
                return p
    if sys.version_info >= MIN_PYTHON:
        return sys.executable
    die(f'needs Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer; found {sys.version.split()[0]}')


def env_ready():
    return os.path.exists(PY)


def setup(args):
    if env_ready() and not args.force:
        say(f'env/ exists ({PY}); nothing to do.  --force rebuilds it.')
        return
    py = find_python()
    say(f'making env/ with {py}')
    if os.path.exists(ENV):
        shutil.rmtree(ENV)
    subprocess.run([py, '-m', 'venv', ENV], check=True)
    say('installing the packages of requirements.txt (this needs the network, or a local package source)')
    r = subprocess.run([os.path.join(ENV, 'bin', 'pip'), 'install', '-r', REQ])
    if r.returncode:
        die('the package install failed.  requirements.txt names what the receiver needs; provide those '
            'packages by any means and run setup again, or point pip at a local index with PIP_INDEX_URL.')
    gil = subprocess.run([PY, '-c', 'import sys; print(getattr(sys, "_is_gil_enabled", lambda: True)())'],
                         capture_output=True, text=True).stdout.strip()
    say(f'env/ ready; free-threaded: {"yes" if gil == "False" else "no (the receiver still runs, slower)"}')


def run(cmd, cwd=HERE):
    env = dict(os.environ)
    env['PYTHONPATH'] = SRC + os.pathsep + HERE
    say('running:', ' '.join(cmd))
    return subprocess.run(cmd, cwd=cwd, env=env).returncode


def decode(args):
    if not env_ready():
        die('no env/ yet: run `python3 stage-4-driver.py setup` first')
    fmt = args.format or RELEASE_FORMAT
    if not fmt:
        die('which format?  --format FORMAT_ID, as printed on the pages\' margin (for example C2-CMY8-R0547@52x36)')
    if not fmt.startswith('L:'):
        fmt = fmt.lower()            # the margin prints capitals; a receiver older than 2026-11-02 reads lower case only
    if not args.dpi or args.dpi <= 0:
        die('which resolution?  --dpi DPI, the scans\' resolution (1200 or 2400 for the release pages); '
            'the receiver does not read it from the files')
    scans = []
    for s in args.scans:
        if os.path.isdir(s):
            scans += sorted(os.path.join(s, f) for f in os.listdir(s)
                            if f.lower().endswith(('.tif', '.tiff', '.png', '.pgm', '.ppm')))
        elif os.path.isfile(s):
            scans.append(s)
        else:
            die(f'no such scan: {s}')
    if not scans:
        die('no scans given')
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    payload = os.path.join(out, 'payload.bin')
    rundir = os.path.join(out, 'run')
    workers = str(args.workers or max(1, (os.cpu_count() or 2) - 2))
    cmd = [PY, '-m', 'holo.receiver', 'decode', '--format', fmt, '--out', payload, '--workers', workers,
           '--run-dir', rundir, '--snapshot-every', str(args.snapshot_every)]
    if args.diag:
        cmd += ['--diag', str(args.diag)]
        say(f'the receiver\'s diagnostic pane: http://localhost:{args.diag}/ while it runs (--diag 0 turns it off)')
    cmd += ['--dpi', str(args.dpi)] * len(scans)              # one per scan, the same for all
    if args.max_pages:
        cmd += ['--max-pages', str(args.max_pages)]
    if args.complete:
        cmd.append('--complete')
    cmd += [os.path.abspath(s) for s in scans]
    say(f'{len(scans)} scan(s), format {fmt}, {workers} workers; results in {out}')
    rc = run(cmd)
    actual = run_dir_of(rundir)
    if os.path.exists(payload):
        data = open(payload, 'rb').read()
        say(f'the volume closed: {payload}, {len(data):,} bytes, sha256 {hashlib.sha256(data).hexdigest()}')
        say('that file is the release volume; the pages of the next stage say how to open it')
    else:
        say(f'no payload yet (receiver exit {rc}).  More or better scans of the same pages help most; '
            f'`python3 stage-4-driver.py analyze --run-dir {actual or rundir}` runs the analyzer over what was learned.')
    return rc


def run_dir_of(rundir):
    """The receiver appends its process id to --run-dir; the newest such directory, or None."""
    cands = [rundir] if os.path.isdir(rundir) else []
    parent, base = os.path.dirname(rundir), os.path.basename(rundir)
    if os.path.isdir(parent):
        cands += [os.path.join(parent, d) for d in os.listdir(parent)
                  if d.startswith(base + '.') and os.path.isdir(os.path.join(parent, d))]
    return max(cands, key=os.path.getmtime) if cands else None


def analyze(args):
    if not env_ready():
        die('no env/ yet: run `python3 stage-4-driver.py setup` first')
    rundir = run_dir_of(os.path.abspath(args.run_dir))
    if rundir is None:
        die(f'no run dir at {args.run_dir} (the receiver appends its process id: look for {args.run_dir}.NNNN)')
    out = os.path.abspath(args.out or os.path.join(os.path.dirname(rundir), 'analyzer'))
    os.makedirs(out, exist_ok=True)
    workers = str(args.workers or max(1, (os.cpu_count() or 2) - 2))
    # -u: the analyzer's numbers go to stdout, which Python block-buffers into a file; its progress goes to stderr
    cmd = [PY, '-u', '-m', 'analyzer', 'ladder', '--run-dir', rundir, '--out', out, '--workers', workers]
    if args.max_generations:
        cmd += ['--max-generations', str(args.max_generations)]
    else:
        cmd.append('--fixed-point')          # to convergence under the analyzer's cap; one generation is not the point
    say(f'watch it with: tail -f {out}/mints.jsonl (one line per certificate) and the progress lines of this output; '
        f'the analyzer has no web pane, and it runs alone: never beside a decode')
    if args.format:
        cmd += ['--format-ref', args.format]
    say(f'analyzer ladder over {rundir}; artefacts in {out}')
    return run(cmd)


def interactive():
    print(__doc__ or 'stage 4: the door to the release')
    if not env_ready():
        setup(argparse.Namespace(force=False))
    fmt = RELEASE_FORMAT or input('format id, as printed on the pages\' margin: ').strip()
    given = input('scan files of the release pages, or a directory holding them: ').strip().split()
    dpi = ''
    while not dpi.isdigit() or int(dpi) <= 0:
        dpi = input('the scans\' resolution in dpi (1200 or 2400 for the release pages; the receiver does not read it from the files): ').strip()
    ns = argparse.Namespace(format=fmt, scans=given, out='release', workers=None, dpi=int(dpi),
                            max_pages=None, complete=False, snapshot_every=5, diag=8023)
    rc = decode(ns)
    if rc and input('run the analyzer over this decode? [y/N] ').strip().lower().startswith('y'):
        analyze(argparse.Namespace(run_dir=os.path.join('release', 'run'), out=None, workers=None, format=fmt,
                                   max_generations=None))


def main():
    p = argparse.ArgumentParser(prog='stage-4-driver.py', description='the door to the release',
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = p.add_subparsers(dest='cmd')
    s = sub.add_parser('setup', help='make env/ and install requirements.txt')
    s.add_argument('--force', action='store_true', help='rebuild env/ even if it exists')
    d = sub.add_parser('decode', help='run the receiver over scans of the release pages')
    d.add_argument('--format', help='the format id printed on the pages')
    d.add_argument('--workers', type=int)
    d.add_argument('--dpi', type=int, help='the scans\' resolution, one value for all (1200 or 2400 for the release pages); '
                   'required, the receiver does not read it from the files')
    d.add_argument('--diag', type=int, default=8023, metavar='PORT',
                   help='the receiver\'s diagnostic web pane, on by default at http://localhost:8023/ (0 = off)')
    d.add_argument('--max-pages', type=int, help='how many printed pages the volume has, when known')
    d.add_argument('--snapshot-every', type=int, default=5, help='minutes between safety snapshots of the run (0 = off)')
    d.add_argument('--complete', action='store_true', help='read every tile, not only until the volume closes')
    d.add_argument('--out', default='release', help='where payload.bin and run/ go (default ./release)')
    d.add_argument('scans', nargs='+')
    a = sub.add_parser('analyze', help='the analyzer ladder over a decode that did not close')
    a.add_argument('--run-dir', required=True)
    a.add_argument('--out')
    a.add_argument('--workers', type=int)
    a.add_argument('--format', help='the format id, if the run dir does not carry it')
    a.add_argument('--max-generations', type=int, metavar='N',
                   help='bound the cascade at N generations (default: run it to its fixed point)')
    args = p.parse_args()
    if args.cmd is None:
        return interactive()
    return {'setup': setup, 'decode': decode, 'analyze': analyze}[args.cmd](args)


if __name__ == '__main__':
    sys.exit(main())
