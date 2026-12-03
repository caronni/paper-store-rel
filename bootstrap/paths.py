"""paths.py -- the build folders of the bootstrap's builders, and the check
that a chain build is fresh (2026-11-08, card 5 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, findings D2 and S2).

Until 2026-11-08 every tool that read the stage-1 chain build spelled its
folder itself (BOOT/build/sheets/stage1 in eleven files, as a path, a
string or a relative literal), and none checked that the files it read
belonged together: build/sheets/MANIFEST.txt named an 814 B a.py while the
a.py beside it was 764 B, and chain_v2.py make left the r2/ and pages.json
of the b.py before it in place.  The builders take the folders from here:

  BUILD         bootstrap/build/, gitignored.
  CHAIN         build/sheets/stage1/, THE chain build: one folder per case
                (chain(case)), written by `stage1/chain_v2.py build` (make,
                then pages, for both cases); read by the reader search
                (r2reader/changeset/rw/common.py, so rw/run_search.py,
                run_search_cv.py and stage1/joint.py), the tests
                (stage1/test_identity.py, test_search.py,
                r2reader/test_reader_identity.py), stage3/unit_c.py,
                stage3/e2e_c.py, stage1/qr/make_qr.py and typed/orders_pool.py.
  SHEETS        build/sheets/, CHAIN's parent; rebuild_v2.py's default OUT
                until 2026-11-08 (a default rebuild then wrote its OUT/stage1
                into CHAIN; since card 11 only `--out build/sheets` does).
  PRINT         build/print/, the print sets (since 2026-11-08, card 11):
                rebuild_v2.py's default OUT is PRINT/<date>-<HEAD8>[-dirty]/,
                built in that folder's .partial twin and renamed on success,
                and PRINT_CURRENT, build/print/current, a symlink to the last
                print set built there.
  MAKE_C_CHAIN  build/stage3/stage1_chain/, stage3/make_c.py's own chain
                build (upper only, remade every run; make_c_chain(dry) gives
                build/stage3/dry/stage1_chain/ under --dry).  It stays its own
                folder, as rebuild's OUT/stage1 does, as of 2026-11-08.
  MAKE_TYPED    build/stage1/, stage1/make_typed.py's --build default when
                it runs alone (stage1/e2e.py's too); not the chain build.
  STAGE3, STAGE3_DRY, STAGE4, STAGE4_JSON, STAGE4_VOL, STAGE5, CHANGESET_RW,
  TYPED_ORDERS  the other derived folders, as their tools spell them.
  STAGE5_TAG, STAGE5_PAYLOAD  the tag export (stage5/corpus.py's TAG,
                stage5/export_tag.py's default) and the final stage-5 payload
                of record (stage5/finish_e.py's output for the pack
                build/stage5/cm2, the payload rebuild_v2.py's docstring names
                for --stage5); since 2026-11-08 evening, for bootstrap/status.py
                (card 23), which reads both by default.
  STAGE5_PACK   build/stage5/cm2/, since 2026-11-09: the pack the payload of
                record is finished from, the folder stage5/finish_e.py takes
                as PACKDIR (its default output STAGE5_PAYLOAD's folder is
                PACKDIR + '-final'), the one rebuild_v2.py finds through
                finish.json's packdir and run_sections.py reads pack.json in.
                stage5/pack_e.py's --out does not default to it yet (its
                default is stage5/corpus.py's BUILD); named here so that it
                can.
  STAGE5_SIMULATE  build/stage5/simulate/, since 2026-11-09 (card 9):
                stage5/simulate.py's default --out is STAGE5_SIMULATE/<the
                first 16 hex of the job key>/ (renders, rt.bin, the
                receiver's log, simulate.json), outside any print set, so a
                rebuild that makes the same pages finds the record by their
                key; rebuild_v2.py and bootstrap/status.py look there.
  CONVERGE      build/converge/, since 2026-11-09 (card 21):
                stage1/converge.py's default --root, its staging trees
                lap-N/ (each with its own chain build, lap-N/build/sheets/
                stage1/), backup/ and converge.json; on demand only.

The freshness rule, which every consumer of a chain build applies to the
case folder it reads (fresh(d), or fresh(d, pages=True) when it reads the
R2 pages):
  - build.json's files_sha256 (stage1/make_typed.py writes it since
    2026-11-08: the sha256 of a.py, data.txt, codes.txt, b.py, readable.py
    and sizes.txt as written) equals each file's sha256;
  - pages.json, when it is there (and it must be, with r2/, under
    pages=True), carries the sha256 of the b.py and of the bundle it was
    made from (stage1/e2e.pages since 2026-11-08): the first equals the
    b.py beside it, the second build.json's bundle_sha256.
A build from before 2026-11-08 has neither field; for it the check falls
back to the counts its records carry (a.py's characters without newlines
and its lines against apy_chars and apy_lines, b.py's bytes against
bpy_bytes; pages.json's payload_bytes against build.json's
r2_payload_bytes and r2/payload.bin's size), says so on stderr, and passes
when they agree.  A failure raises Stale, a RuntimeError (not an
AssertionError, which stage1/joint.py catches to fall back to the frozen
tuple).

A builder imports this module after putting bootstrap/ on sys.path, as it
does for cli.py.  Paths are strings, as in env.py.
"""
import hashlib
import json
import os
import sys

BOOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(BOOT, 'build')
SHEETS = os.path.join(BUILD, 'sheets')
CHAIN = os.path.join(SHEETS, 'stage1')
PRINT = os.path.join(BUILD, 'print')
PRINT_CURRENT = os.path.join(PRINT, 'current')
CASES = ('lower', 'upper')
STAGE3 = os.path.join(BUILD, 'stage3')
STAGE3_DRY = os.path.join(STAGE3, 'dry')
MAKE_C_CHAIN = os.path.join(STAGE3, 'stage1_chain')
MAKE_TYPED = os.path.join(BUILD, 'stage1')
STAGE4 = os.path.join(BUILD, 'stage4')
STAGE4_JSON = os.path.join(STAGE4, 'stage4.json')
STAGE4_VOL = os.path.join(STAGE4, 'sheets', 'vol')
STAGE5 = os.path.join(BUILD, 'stage5')
STAGE5_TAG = os.path.join(STAGE5, 'tag')
STAGE5_PAYLOAD = os.path.join(STAGE5, 'cm2-final', 'payload.bin')
STAGE5_PACK = os.path.join(STAGE5, 'cm2')            # finish_e.py's PACKDIR of record (2026-11-09)
STAGE5_SIMULATE = os.path.join(STAGE5, 'simulate')   # stage5/simulate.py's records by job key (2026-11-09)
CONVERGE = os.path.join(BUILD, 'converge')           # stage1/converge.py's staging root (2026-11-09, card 21)
CHANGESET_RW = os.path.join(BUILD, 'changeset', 'rw')
TYPED_ORDERS = os.path.join(BUILD, 'typed', 'orders')
# the files make_typed.py writes into a case folder whose sha256 build.json carries (files_sha256)
BUILD_FILES = ('a.py', 'data.txt', 'codes.txt', 'b.py', 'readable.py', 'sizes.txt')
STALE_DERIVED = ('r2', 'pages.json', 'pages.prov.json')   # what chain_v2.py make removes before it builds
                                                            # (pages.prov.json since 2026-11-08, card 12)


class Stale(RuntimeError):
    """A chain build whose files do not belong together."""


def chain(case: str, root: str = CHAIN) -> str:
    """The case folder of a chain build (default the chain build, CHAIN)."""
    assert case in CASES, case
    return os.path.join(root, case)


def make_c_chain(dry: bool = False) -> str:
    """stage3/make_c.py's chain build: MAKE_C_CHAIN, or its --dry twin."""
    return os.path.join(STAGE3_DRY, 'stage1_chain') if dry else MAKE_C_CHAIN


def rel(p: str) -> str:
    """p relative to bootstrap/, as the records spell it."""
    return os.path.relpath(os.path.abspath(p), BOOT)


def sha256_file(p: str) -> str:
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def freshness(d: str, pages: bool = False) -> tuple:
    """Check the case folder d of a chain build -> (build.json, how): how is
    'sha256' or the fallback's note for a build from before 2026-11-08.
    Raises Stale."""
    d = os.path.abspath(str(d))
    bj = os.path.join(d, 'build.json')
    if not os.path.isfile(bj):
        raise Stale(f'{d}: no build.json; run stage1/chain_v2.py build (or make CASE --out ...)')
    with open(bj) as f:
        rec = json.load(f)
    hows = []
    want = rec.get('files_sha256')
    if want is not None:
        for name in sorted(want):
            p = os.path.join(d, name)
            got = sha256_file(p) if os.path.isfile(p) else None
            if got != want[name]:
                raise Stale(f'{d}: {name} is not the file build.json was written with (sha256 {got and got[:16]}, '
                            f'build.json {want[name][:16]}); run stage1/chain_v2.py build again')
        hows.append('sha256')
    else:
        a = open(os.path.join(d, 'a.py')).read()
        lines = a.strip().split('\n')
        chars = sum(map(len, lines))
        nb = os.path.getsize(os.path.join(d, 'b.py'))
        if (chars, len(lines), nb) != (rec.get('apy_chars'), rec.get('apy_lines'), rec.get('bpy_bytes')):
            raise Stale(f'{d}: a.py ({chars} chars, {len(lines)} lines) or b.py ({nb} B) is not the one build.json '
                        f"records ({rec.get('apy_chars')}, {rec.get('apy_lines')}, {rec.get('bpy_bytes')} B); "
                        'run stage1/chain_v2.py build again')
        hows.append('counts (build.json from before 2026-11-08 has no files_sha256)')
    pj = os.path.join(d, 'pages.json')
    if os.path.isfile(pj):
        with open(pj) as f:
            pg = json.load(f)
        if 'bpy_sha256' in pg:
            if pg['bpy_sha256'] != sha256_file(os.path.join(d, 'b.py')):
                raise Stale(f'{d}: pages.json was made from another b.py; run stage1/chain_v2.py build again')
            if pg.get('bundle_sha256') != rec.get('bundle_sha256'):
                raise Stale(f'{d}: pages.json was made from another bundle than build.json; run stage1/chain_v2.py '
                            'build again')
            hows.append('pages sha256')
        else:
            pay = os.path.join(d, 'r2', 'payload.bin')
            n = os.path.getsize(pay) if os.path.isfile(pay) else None
            if not (pg.get('payload_bytes') == rec.get('r2_payload_bytes') == n):
                raise Stale(f"{d}: pages.json's payload ({pg.get('payload_bytes')} B), r2/payload.bin ({n} B) and "
                            f"build.json's ({rec.get('r2_payload_bytes')} B) differ; run stage1/chain_v2.py build again")
            hows.append('pages counts (pages.json from before 2026-11-08 has no bpy_sha256)')
    elif pages:
        raise Stale(f'{d}: no pages.json; run stage1/chain_v2.py build (or pages CASE --out ...)')
    if pages and not os.path.isdir(os.path.join(d, 'r2')):
        raise Stale(f'{d}: no r2/; run stage1/chain_v2.py build again')
    return rec, '; '.join(hows)


def fresh(d: str, pages: bool = False) -> dict:
    """freshness(d, pages)'s build.json; the fallback named on stderr."""
    rec, how = freshness(d, pages)
    if 'before 2026-11-08' in how:
        print(f'paths.fresh: {rel(d)}: checked by {how}', file=sys.stderr)
    return rec
