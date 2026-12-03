"""chain_v2.py -- the stage-1 chain with c.py as the R2 content, for the
convergence of ruling 60 (2026-10-23) and the rebuild of the candidate print
of record v2 (bootstrap/rebuild_v2.py).  build/sheets/chain_sheets.py with
every input explicit:

  --tree DIR     the bootstrap/ tree whose stage1/ (template.py,
                 make_typed.py, e2e.py, gen_readable.py), r2reader/
                 reader_lite_v1.py, typed/ and r2/ are run (default: this
                 file's bootstrap/); a staging tree under build/converge/
                 holds the round's candidate texts;
  --bundle PATH  the R2 content (default DIR/stage3/c.py);
  --frozen PATH  the spelling (default DIR/stage1/frozen_CASE.json);
  --reader PATH  the reader text in place of DIR/r2reader/reader_lite_v1.py;
  --out DIR      the build directory (make_typed's --build; the reader copy
                 reader_e2e.py goes there too); required but for build, whose
                 default is the chain build, bootstrap/paths.CHAIN
                 (build/sheets/stage1/, since 2026-11-08).

  python bootstrap/stage1/chain_v2.py make|e2e|pages|identity CASE --out DIR [--tree DIR] [--bundle PATH] [--frozen PATH] [--reader PATH]
  python bootstrap/stage1/chain_v2.py build [CASE] [--out DIR] [--tree DIR] [--bundle PATH] [--frozen PATH] [--reader PATH]
build (since 2026-11-08, card 5 of PIPELINE-REVIEW-2026-11-08.md): make,
then pages, for both cases (lower, then upper; CASE for one), each its own
run of this script with the same --tree, --bundle and --reader (--frozen
only with CASE: it names one case's spelling), into --out, default the
chain build that the searches, the tests, unit_c.py, e2e_c.py, make_qr.py
and orders_pool.py read; then bootstrap/paths.fresh on every case folder
built, pages included; then (since 2026-11-08 night, card 13 of
PIPELINE-REVIEW-2026-11-08.md, finding H3) stage1/qr/make_qr.py --s1 OUT
on the upper case, so the QR codes are never older than the a.py and
data.txt they encode: into OUT/qr/, the build's own folder (so
build/sheets/stage1/qr/ for the chain build); not run for `build lower`.
make_qr.py is this file's bootstrap/'s, whatever --tree is.  Since
2026-11-09 build never writes the tracked stage1/qr/ (its first form wrote
the codes there whenever OUT was the chain build, the pattern of finding
S8): those files stay the record of the codes of the print, regenerated
only by an explicit make_qr.py run (its default --out), a landing step.
make: since 2026-11-08 it first removes the case folder's r2/ and
pages.json (and pages.prov.json, card 12), which the b.py before it made (finding S2), so a make is never
read with the pages of another b.py; then stage1/make_typed.py (the fixed point, the frontier under the R2
printer's gates, gen.gate_payload, the proofs, the second byte-compared
build).  e2e: stage1/e2e.py (the R2 pages of the bundle under this build's
b.py, renders, the typing LF / CRLF on a second interpreter / pty, b.py's
reads: the reader closes and c.py == b.py[:S2] + the bundle; the CRLF
negative retired 2026-11-04, "not our problem to solve").  pages: e2e.py's
page step alone (the R2 payload, gen.py's pages, verify_grid, the nominal
renders) into OUT/CASE/r2/, its record in OUT/CASE/pages.json (since
2026-11-06, R2-FORMAT v2: blocks_needed, blocks_needed_formula,
blocks_on_page and offsets_on_page from the sidecars, no chunk fields;
since 2026-11-08 bpy_sha256 and bundle_sha256, the b.py and the bundle the
pages were made from); since 2026-11-08 it first removes the r2/ and
pages.json it replaces and checks OUT/CASE with bootstrap/paths.fresh, and
(card 12) writes pages.prov.json beside pages.json (bootstrap/prov.py); make's
make_typed.py writes build.prov.json beside build.json.
identity: stage1/test_identity.py on OUT/CASE.
Every command but make reads a build and checks it with bootstrap/paths.fresh
first (build.json's files_sha256 against the files; pages.json's b.py and
bundle shas when it is there): pages here, e2e in e2e.run, identity in
test_identity.load.
The inputs (since 2026-11-08, card 16 of PIPELINE-REVIEW-2026-11-08.md,
finding I2): the flags make one stage1/inputs.Inputs of the tree's
stage1/inputs.py (the tree's files but for --bundle, --frozen and
--reader; the build directory --out), passed to make_typed.make, e2e.run,
e2e.pages and test_identity.run; until then this script patched
make_typed's module globals (BUNDLE, the_reader's default, BUILD,
READER_COPY, READER_SRC) and test_identity's BUILD, and a global it missed
fell back silently to the tree's file.  make records make_typed.py's flags
for those Inputs (--case, --frozen, --build, --bundle, --reader) as the
argv of build.prov.json.  --tree must hold a stage1/inputs.py (a tree from
2026-11-08 on).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: the chain build's folder, fresh)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: pages.prov.json beside pages.json)


def flags():
    p = cli.parser(__doc__)
    p.add_argument('cmd', choices=('make', 'e2e', 'pages', 'identity', 'build'))
    p.add_argument('case', metavar='CASE', nargs='?', choices=P.CASES,
                   help='lower or upper; build: optional, default both')
    p.add_argument('--out', metavar='DIR', help="the build directory (make_typed's --build); required but for build, "
                                                f'whose default is the chain build {P.CHAIN}')
    p.add_argument('--tree', metavar='DIR', default=Path(__file__).resolve().parents[1],
                   help="the bootstrap/ tree run, default this file's (%(default)s)")
    p.add_argument('--bundle', metavar='PATH', help='the R2 content, default DIR/stage3/c.py')
    p.add_argument('--frozen', metavar='PATH', help='the spelling, default DIR/stage1/frozen_CASE.json')
    p.add_argument('--reader', metavar='PATH', help='the reader text in place of DIR/r2reader/reader_lite_v1.py')
    return p


A = cli.parse(flags(), strict=__name__ == '__main__')
if A.cmd != 'build' and (A.case is None or A.out is None):
    sys.exit(f'chain_v2.py {A.cmd}: CASE and --out are required (only build has defaults)')
if A.cmd == 'build' and A.frozen and A.case is None:
    sys.exit('chain_v2.py build: --frozen names one case\'s spelling; give CASE with it')
TREE = Path(A.tree).resolve()
STAGE1 = TREE / 'stage1'
CASE = A.case
BUNDLE = Path(A.bundle or TREE / 'stage3' / 'c.py').resolve()
FROZEN = Path(A.frozen or STAGE1 / f'frozen_{CASE}.json').resolve()
BUILD = Path(A.out or P.CHAIN).resolve()
READER = A.reader
if A.cmd != 'build':                       # build runs this script once per step; it imports nothing of the tree
    sys.path.insert(0, str(STAGE1))
    os.chdir(STAGE1)
    import make_typed as M  # noqa: E402
    import inputs as I  # noqa: E402  (the tree's stage1/inputs.py, 2026-11-08: card 16)

    assert Path(M.HERE).resolve() == STAGE1, (M.HERE, STAGE1)
    assert Path(I.__file__).resolve().parent == STAGE1, (I.__file__, STAGE1)
    INP = I.Inputs.tree(str(TREE), build=str(BUILD), bundle=str(BUNDLE),
                        reader=str(Path(READER).resolve()) if READER else None, frozen={CASE: str(FROZEN)})
    INP.check_template(M.T)


def remove_stale(d: str) -> list:
    """The derived files of an earlier make in the case folder d (r2/,
    pages.json and pages.prov.json, paths.STALE_DERIVED) removed -> their names."""
    gone = []
    for name in P.STALE_DERIVED:
        p = os.path.join(d, name)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)
        else:
            continue
        gone.append(name)
    return gone


def write_prov(d: str, rec: dict) -> str:
    """pages.prov.json beside pages.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from pages.json's
    values: the b.py and the bundle by the sha256 the pages were made from,
    build.json, the page step's code; the checks gen.py's exit, verify_grid
    and the sidecars' agreement (asserted when gen.py passed)."""
    import e2e
    ins = [prov.entry(os.path.join(d, 'b.py'), rec['bpy_sha256'], role='the primer'),
           prov.entry(INP.bundle, rec['bundle_sha256'], role='the bundle'),
           prov.entry(os.path.join(d, 'build.json'), role="the build's record")]
    ins += [prov.entry(f) for f in (os.path.abspath(e2e.__file__), str(TREE / 'r2' / 'gen.py'),
                                    str(TREE / 'r2' / 'verify_grid.py'), str(TREE / 'r2' / 'camera.py'))]
    checks = [prov.check('r2/gen.py pages', rec.get('gen_rc') == 0, f"exit {rec.get('gen_rc')}"),
              prov.check('r2/verify_grid.py on the grids against the payload', rec.get('verify_rc') == 0
                         if 'verify_rc' in rec else None, rec.get('verify_grid')),
              prov.check('the sidecars agree on the format and the data sha256', True if 'format' in rec else None)]
    return prov.write(os.path.join(d, 'pages.json'), os.path.abspath(__file__), ins, checks)


def qr_out() -> str:
    """Where build writes the QR codes (since 2026-11-08 night, card 13):
    OUT/qr/, the build's own folder, whatever OUT is (since 2026-11-09; the
    tracked stage1/qr/ is written only by an explicit make_qr.py run)."""
    return os.path.join(BUILD, 'qr')


def build():
    """make, then pages, per case, each a run of this script; then fresh;
    then make_qr.py on the upper case (since 2026-11-08 night, card 13)."""
    cases = (CASE,) if CASE else P.CASES
    common = ['--out', str(BUILD), '--tree', str(TREE), '--bundle', str(BUNDLE)]
    common += ['--reader', str(Path(READER).resolve())] if READER else []
    common += ['--frozen', str(FROZEN)] if A.frozen else []
    me = str(Path(__file__).resolve())
    for case in cases:
        for cmd in ('make', 'pages'):
            print(f'== chain_v2.py {cmd} {case} --out {BUILD}', flush=True)
            r = subprocess.run([sys.executable, me, cmd, case] + common)
            if r.returncode:
                sys.exit(f'chain_v2.py build: {cmd} {case} failed (exit {r.returncode})')
    for case in cases:
        d = os.path.join(BUILD, case)
        rec, how = P.freshness(d, pages=True)
        print(f'[{case}] fresh ({how}): {d}; a.py {rec["files_sha256"]["a.py"][:16]}, b.py '
              f'{rec["files_sha256"]["b.py"][:16]}, bundle {rec["bundle_sha256"][:16]}, typed total '
              f'{rec["typed_total"]}, orders {tuple(rec["orders"])}')
    if 'upper' not in cases:
        print('chain_v2.py build: the QR codes not made (they encode the upper case; build lower only)')
        return
    qr = qr_out()
    print(f'== stage1/qr/make_qr.py --s1 {BUILD} --out {qr}', flush=True)
    r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'qr' / 'make_qr.py'),
                        '--s1', str(BUILD), '--out', qr])
    if r.returncode:
        sys.exit(f'chain_v2.py build: make_qr.py failed (exit {r.returncode})')


def main():
    cmd = A.cmd
    if cmd == 'build':
        build()
    elif cmd == 'make':
        gone = remove_stale(os.path.join(INP.build, CASE))
        if gone:
            print(f'chain_v2.py make: removed the earlier build\'s {", ".join(gone)} in {os.path.join(INP.build, CASE)}')
        sys.argv = [str(STAGE1 / 'make_typed.py')] + INP.make_typed_argv(CASE)   # build.prov.json's argv
        M.make(INP, CASE)
    elif cmd == 'e2e':
        import e2e
        assert e2e.M is M
        sys.exit(0 if e2e.run(CASE, INP) else 1)
    elif cmd == 'identity':
        import test_identity
        assert test_identity.M is M
        r = test_identity.run(CASE, INP.build)    # its load() checks the build with paths.fresh
        for k in ('mechanical', 'program', 'functions', 'committed'):
            print(f'[{CASE}] PASS {k}: {r[k]}')
    elif cmd == 'pages':
        import json
        import e2e
        assert e2e.M is M
        d = os.path.join(INP.build, CASE)
        remove_stale(d)                           # the pages this step replaces, so a failed step leaves none
        rec, frames = e2e.pages(CASE, P.fresh(d), INP)
        open(os.path.join(d, 'pages.json'), 'w').write(json.dumps(rec, indent=1) + '\n')
        write_prov(d, rec)
        print(json.dumps(rec))
        sys.exit(0 if rec.get('gen_rc') == 0 and rec.get('verify_rc') == 0 else 1)
    else:
        raise SystemExit(f'unknown command {cmd}')


if __name__ == '__main__':
    main()
