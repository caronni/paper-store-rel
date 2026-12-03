"""status.py -- which artifacts of the bootstrap chain are fresh and which are
stale, and why (2026-11-08 evening, card 23 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding S6: the cross-stage
invalidation map was written nowhere).

It reads the records the builders wrote (build.json, pages.json, qr.json,
make_c.json, stage4.json, pack.json, sheets.json, tag.json, finish.json,
rt.json, a print set's MANIFEST.txt, SHA256SUMS and prov/index.json), their
prov records where there are any (bootstrap/prov.py, <record>.prov.json,
card 12), and the folders bootstrap/paths.py names, and compares them with
the files and the texts as they are now.  It runs no builder and writes
nothing: no file, no bytecode cache (sys.dont_write_bytecode), and the only
process it starts is `git show HEAD:PATH`, a read, for a record from before
card 12 whose run was at a clean HEAD (below).  One line per artifact,

  STATE   NAME               WHERE: what was checked; STALE: why; not checked: what and why; note: ...

STATE is fresh, stale, absent (the artifact or its record is not there) or
none (no print set named: build/print/current does not exist and no --print
was given).  Exit 0 when no line is stale or absent, 1 otherwise (2 for a
bad flag, as every builder).  A line reads fresh with 'not checked:' when a
record is too old to say: each such clause names the record and the card it
predates (build.json's input sha256 since card 6, tag.json, finish.json and
pack.json's export and stage-4 fields since card 8, the prov records since
card 12; all of 2026-11-08).

THE INVALIDATION MAP, the one place it is written (finding S6).  What a
change voids, directly; everything downstream of a stale artifact is stale
too, by the upstream edges after it:
  - stage1/template.py (any byte; a.py is generated from it), its frozen
    spelling stage1/frozen_<case>.json, the reader r2reader/reader_lite_v1.py
    (b.py's text): the chain build of that case (chain-<case>, by build.json's
    input sha256), and the print (print, by MANIFEST.txt's text lines).
  - the template's Dec (pack_d.dec_text, the decoder the stage-4 payload's
    cm2 block is read back with): stage 4's payload (stage4-payload, by the
    Dec sha256 in pack.prov.json, or for an older record the template at the
    HEAD of stage4.json's run when that run was clean), so stages 4 and 5
    and the print.
  - a.py (the chain build's, made from the template): the QR codes (qr, by
    qr.json's source sha256), the pages and the print (print-stage1-<case>,
    by the print's a.py against the chain build's).
  - stage3/c.py (the R2 content, the bundle): the R2 pages (chain-<case>, by
    build.json's bundle sha256 and pages.json's) and the print (by
    MANIFEST.txt's c.py line); stage3/c_readable.py voids c.py (by
    make_c.json's readable sha256), and c.py itself must be make_c.json's
    output.  A b.py other than the one make_c searched under is a note on
    c.py, not a staleness: make_c runs on demand only (the owner's ruling of
    2026-11-08 evening on cards 9 and 21).  Since 2026-11-10 the same holds
    for make_c's own primer build (make_c-chain) after a landing: it bundles
    the c.py the run started from, the run wrote a smaller one over
    stage3/c.py, and when that is the only moved input, from make_c.json's
    tree sha256 to its output sha256, the line notes it instead of going
    stale (make_c rebuilds its primer build at its next start).
  - the release (bootstrap/release.json): the stage-4 tree (stage4-tree, by
    stage4.json's commit) and the tag export (stage5-export, by its git tree
    id); since 2026-12-02 the release as bootstrap/release.py reads it from
    git (this checkout when its HEAD reaches an annotated tag
    release-N-export, else ~/src/<repo> when its HEAD does), whatever --tree
    names; when it cannot be resolved, each comparison with it (the two
    above, the pack's export tree id, the round trip's restored tree,
    finish.json's git objects) is listed under 'not checked', with
    release.py's reason, not as stale, and the round trip's other checks
    are still made; the stage-4 texts that travel (stage4/stage-4-readme.md,
    stage-4-driver.py): the stage-4 tree; d.py's inputs (stage4/d_template.py,
    d_decoder.py): d.py (stage4-d.py, by make_d.assemble against d.py).
  - the stage-5 payload (finish_e.py's payload.bin): its round trip
    (stage5-roundtrip, by roundtrip_e.verdict), the stage-5 print jobs
    (print-job-<slug>, by sheets.json's payload sha256) and the print (by
    MANIFEST.txt's stage-5 payload line).
  - every record: a prov record whose record, or any file input, is no
    longer the file it was written with (prov.status's rule, here with the
    texts read from --tree).
The upstream edges (an artifact is stale when one it is made from is):
  chain-<case> <- c.py;  qr <- chain-upper;
  stage4-payload <- stage4-tree, stage4-d.py;  stage4-pages <- stage4-payload;
  stage5-pack <- stage5-export, stage4-tree, stage4-payload;
  stage5-finish <- stage5-pack;  stage5-roundtrip <- stage5-finish;
  print-stage1-<case> <- chain-<case>;
  print-job-<slug> <- stage5-roundtrip;
  print <- print-stage1-lower, print-stage1-upper, qr, c.py, stage4-pages,
           every print-job-<slug>.
make_c-chain (stage3/make_c.py's own chain build) is a leaf: it must be the
chain make_c.json ran under, and its inputs (when recorded) the texts now.
The producer scripts are not inputs, except where a record lists them
(finish.json lists pack_e.py, strip_e.py and finish_e.py; chain_v2 pages'
prov record e2e.py and r2/gen.py): what a record lists is compared.
Since 2026-11-09 a record's prov record whose producer script differs from
that script in the tree now (by sha256) adds a note, not a stale verdict:
'made by an older <tool> (<sha8> then, <sha8> now)' (sheets_e.py, say,
which makes other pages from the same volumes since the stage-5 header
changed); a record without a prov record says nothing about its producer.
Since 2026-11-09 (card 9) each print-job-<slug> line also notes whether a
passing simulated round trip exists for exactly its pages, by the job key
(stage5/simulate.py's lookup in build/stage5/simulate/<key16>/), or that
none is recorded; a note, not a stale verdict: the simulation runs on
demand only (the owner's ruling of 2026-11-08 evening).
The order objective (since 2026-11-09, card 22): build/stage4/orders.json
records the objective it was made under (order_cost_bytes, the bytes per
order; absent means 0, the cm2 bytes alone, as every record before
2026-11-09).  When that differs from stage4/orders_d.py's default
(HEADER_BYTES_PER_ORDER, read from the script by the ast, 1 since
2026-11-09) the stage4-payload line adds a note, not a stale verdict:
'orders.json made under another objective (order cost 0; the default is 1
since 2026-11-09)'.  The payload packed at the record's orders is still the
payload of that record; the next `e2e_d.py all` re-runs the scan under the
default, and its tie rule (orders_d.choose) keeps the record's tuple when
it ties the least objective.

The artifacts, in this order:
  c.py              stage3/c.py against build/stage3/make_c.json
  make_c-chain      build/stage3/stage1_chain/upper (paths.MAKE_C_CHAIN)
  chain-lower, chain-upper  the chain build, build/sheets/stage1/<case>
                    (paths.CHAIN, or --chain): paths.freshness with the R2
                    pages, then the inputs
  qr                stage1/qr/qr.json and its .pbm files
  stage4-tree       build/stage4/tree, d.ata, d.ata.json, MANIFEST.sha256
                    against stage4.json and the release (release.json
                    until 2026-12-02, since then read from git)
  stage4-d.py       build/stage4/d.py against stage4.json, pack.json,
                    orders.json and make_d.assemble of the texts now
  stage4-payload    build/stage4/payload.bin against stage4.json, pack.json
                    and the template's Dec
  stage4-pages      the volume stage4.json names, its sheets.json
  stage5-export     build/stage5/tag (paths.STAGE5_TAG) and tag.json
  stage5-pack       the pack the payload was finished from (finish.json's
                    packdir, else the payload's folder less '-final'): its
                    pack.json, e.ata and snap/
  stage5-finish     the payload's folder (paths.STAGE5_PAYLOAD, or
                    --stage5): payload.bin's members, finish.json
  stage5-roundtrip  the payload's rt.json (--stage5-rt, default
                    DIR/../rt-NAME/rt.json for DIR=.../NAME/payload.bin, as
                    rebuild_v2.py's --stage5-rt)
  print-stage1-lower, print-stage1-upper, print-job-<slug>, print
                    the print set (--print DIR, default build/print/current
                    when it exists): its stage1/<case> as a chain build and
                    against the chain build's files, SHA256SUMS against the
                    files, MANIFEST.txt's text, stage-4 and stage-5 payload
                    lines, prov/index.json's records against the records
                    now; each stage5/<slug>/ job against the payload.

--tree DIR reads the texts (template, frozen files, reader, c.py,
c_readable.py, qr/, the stage-4 and stage-5 texts; release.json until
2026-12-02, since then the release is read from git whatever --tree names) from the
bootstrap/ folder DIR (a scratch copy, say, with one text edited) instead
of this one; the builds are still read from this tree's build/ or from
--chain, --print and --stage5.

  PYTHONPATH=src:. env/bin/python bootstrap/status.py [--tree DIR] [--chain DIR]
      [--print DIR] [--stage5 PAYLOAD] [--stage5-rt RT.JSON]
It takes about 1 s with sheets-run4 as the print set, its 76 files of 1.1 GB
hashed from the page cache (MEASURED 2026-11-08).
"""
import sys

sys.dont_write_bytecode = True          # read-only: the imports below leave no __pycache__ behind

import hashlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import tarfile  # noqa: E402

BOOT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BOOT)
sys.path.insert(0, BOOT)
import cli  # noqa: E402  (bootstrap/cli.py: unknown flags refused, --help writes nothing)
import paths  # noqa: E402  (bootstrap/paths.py: the build folders, freshness())
import prov  # noqa: E402  (bootstrap/prov.py: the prov records, card 12)
sys.path.insert(0, os.path.join(BOOT, 'stage4'))
import make_d  # noqa: E402  (assemble: d.py from d_template.py and d_decoder.py, a pure function)
import pack_d  # noqa: E402  (dec_text: the template's Dec, read by the ast)
sys.path.insert(0, os.path.join(BOOT, 'stage5'))
import corpus  # noqa: E402  (git_tree_id, files: the export as git hashes it)
import release  # noqa: E402  (bootstrap/release.py: the release, read from git, since 2026-12-02)
import roundtrip_e  # noqa: E402  (verdict: does an rt.json pass for a payload)
import simulate  # noqa: E402  (lookup, summary: a job's simulated round trip by its key; since 2026-11-09)

CASES = paths.CASES
STATES = ('fresh', 'stale', 'absent', 'none')
UPSTREAM = {                        # the upstream edges of the docstring's map, the one copy the code applies
    'chain-lower': ('c.py',), 'chain-upper': ('c.py',), 'qr': ('chain-upper',),
    'stage4-payload': ('stage4-tree', 'stage4-d.py'), 'stage4-pages': ('stage4-payload',),
    'stage5-pack': ('stage5-export', 'stage4-tree', 'stage4-payload'), 'stage5-finish': ('stage5-pack',),
    'stage5-roundtrip': ('stage5-finish',),
    'print-stage1-lower': ('chain-lower',), 'print-stage1-upper': ('chain-upper',),
    'print': ('print-stage1-lower', 'print-stage1-upper', 'qr', 'c.py', 'stage4-pages'),
}
JOB_UPSTREAM = ('stage5-roundtrip',)
CARD = {6: 'card 6 of 2026-11-08', 8: 'card 8 of 2026-11-08', 12: 'card 12 of 2026-11-08'}


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--tree', metavar='DIR', default=BOOT,
                   help='the bootstrap/ folder whose texts the builds are compared with, default %(default)s')
    p.add_argument('--chain', metavar='DIR', default=paths.CHAIN, help='the chain build, default %(default)s')
    p.add_argument('--print', metavar='DIR', dest='print_set',
                   help='the print set, default build/print/current when it exists (rebuild_v2.py OUT)')
    p.add_argument('--stage5', metavar='PAYLOAD', default=paths.STAGE5_PAYLOAD,
                   help='the final stage-5 payload, default %(default)s')
    p.add_argument('--stage5-rt', metavar='RT.JSON',
                   help="its round trip record, default DIR/../rt-NAME/rt.json for PAYLOAD DIR=.../NAME/payload.bin")
    return p


# ---------------------------------------------------------------- reading

_SHA = {}


def sha(p: str):
    """sha256 of the file p, or None when it is not a file (cached per run: nothing changes under it)."""
    p = os.path.abspath(p)
    if p not in _SHA:
        _SHA[p] = prov.sha256_file(p) if os.path.isfile(p) else None
    return _SHA[p]


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load(p: str):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def short(h) -> str:
    return (h or 'none')[:16]


def at_head(head: str, rel: str):
    """The bytes of ROOT-relative rel at commit head, as git holds them (a read); None when git cannot say."""
    try:
        r = subprocess.run(['git', '--no-optional-locks', '-C', ROOT, 'show', f'{head}:{rel}'], capture_output=True)
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def order_cost_default(path: str = os.path.join(BOOT, 'stage4', 'orders_d.py')):
    """orders_d.py's default bytes per order (HEADER_BYTES_PER_ORDER), read by the ast without importing it
    (its import loads typed/evx.py, which may build a library); None when it cannot be read."""
    import ast
    try:
        tree = ast.parse(open(path).read(), path)
    except (OSError, SyntaxError):
        return None
    for n in tree.body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == 'HEADER_BYTES_PER_ORDER' and isinstance(n.value, ast.Constant)):
            return n.value.value
    return None


class Line:
    """One artifact: what was checked, why it is stale, what could not be checked, notes."""

    def __init__(self, name: str, where: str):
        self.name, self.where = name, prov.shown(where)
        self.checked, self.stale, self.unchecked, self.notes = [], [], [], []
        self.absent = None
        self.none = None

    def ok(self, what: str):
        self.checked.append(what)

    def bad(self, why: str):
        self.stale.append(why)

    def test(self, cond, what: str, why: str):
        (self.ok(what) if cond else self.bad(why))

    @property
    def state(self) -> str:
        return 'none' if self.none else 'absent' if self.absent else 'stale' if self.stale else 'fresh'

    def text(self) -> str:
        if self.none:
            body = self.none
        elif self.absent:
            body = 'ABSENT: ' + self.absent
        else:
            parts = []
            if self.stale:
                parts.append('STALE: ' + '; '.join(self.stale))
            if self.checked:
                parts.append('checked: ' + ', '.join(self.checked))
            if self.unchecked:
                parts.append('not checked: ' + '; '.join(self.unchecked))
            if self.notes:
                parts.append('note: ' + '; '.join(self.notes))
            body = '. '.join(parts)
        return f'{self.state:6}  {self.name:20}  {self.where}: {body}'


class Status:
    def __init__(self, a):
        self.tree = os.path.abspath(a.tree)
        self.chain = os.path.abspath(a.chain)
        if a.print_set:
            self.out = os.path.abspath(a.print_set)
        else:
            self.out = os.path.realpath(paths.PRINT_CURRENT) if os.path.lexists(paths.PRINT_CURRENT) else None
        self.payload5 = os.path.abspath(a.stage5)
        d = os.path.dirname(self.payload5)
        self.rt5 = (os.path.abspath(a.stage5_rt) if a.stage5_rt
                    else os.path.join(os.path.dirname(d), 'rt-' + os.path.basename(d), 'rt.json'))
        self.lines = {}
        # the release: release.json's values until 2026-12-02, since then read from git by bootstrap/release.py;
        # None when it cannot be resolved (the comparisons with it are then not checked)
        # (the reason, ReleaseError's message, is printed in each comparison not checked)
        try:
            self.release, self.no_release = release.resolve(), None
        except release.ReleaseError as e:
            self.release, self.no_release = None, str(e)

    # the texts, from --tree
    def text(self, rel: str) -> str:
        """bootstrap/-relative rel in the --tree folder."""
        return os.path.join(self.tree, rel)

    def src(self, shown: str, out: str = None) -> str:
        """A path as a record spells it (repository-relative, or bootstrap-relative when bare) -> the file
        to read now: a tracked bootstrap text from --tree, a build file from this tree, a print set's
        OUT.partial (the folder its records were written in) as OUT (out given, or OUT.partial gone and OUT
        there: rebuild_v2.py renames the one to the other when the build passed)."""
        p = shown
        if out:
            part = os.path.basename(out) + '.partial'
            p = re.sub(re.escape(part) + r'(?![\w.-])', os.path.basename(out), p)
        a = prov.resolve(p)
        if not os.path.exists(a) and '.partial' + os.sep in a:     # a landed print set's records name OUT.partial
            landed = re.sub(r'\.partial(?=' + re.escape(os.sep) + ')', '', a)
            a = landed if os.path.exists(landed) else a
        rel = os.path.relpath(a, BOOT)
        if not rel.startswith('..') and not rel.startswith('build' + os.sep) and rel != 'build':
            return os.path.join(self.tree, rel)
        return a

    def add(self, line: Line) -> Line:
        self.lines[line.name] = line
        return line

    # ---------------------------------------------------------------- shared checks

    def prov_check(self, line: Line, record: str, out: str = None) -> None:
        """The prov record beside record: the record unchanged since, each recorded file input unchanged
        (the texts from --tree), a 'cut' input (the template's Dec) by its text; or the note that there
        is none."""
        pp = prov.prov_path(record)
        name = os.path.basename(pp)
        if not os.path.isfile(pp):
            line.unchecked.append(f'no {name} beside {os.path.basename(record)} (the record predates '
                                  f'{CARD[12]})')
            return
        try:
            rec = prov.read(pp)
        except (ValueError, OSError) as x:
            line.bad(f'{name} is not a valid prov record ({x})')
            return
        if rec['record']['sha256'] != sha(record):
            line.bad(f'{os.path.basename(record)} changed after {name} was written')
        self.producer_note(line, rec, out)
        bad = []
        for i in rec['inputs']:
            if i.get('kind') == 'cut' and i.get('cut') == 'Dec':
                now = self.dec_sha(self.src(i['path'], out))
                if now != i.get('sha256'):
                    line.bad(f"the template's Dec changed since {name} (sha256 {short(i.get('sha256'))}, now "
                             f'{short(now)})')
                else:
                    line.ok(f"the template's Dec by {name}")
                continue
            if i.get('kind') == 'dir' and i.get('sha256'):
                q = self.src(i['path'], out)
                now = prov.dir_sha256(q)[0] if os.path.isdir(q) else None
                if now != i['sha256']:
                    bad.append(f"{i['path']}/ (listing {short(i['sha256'])}, now {short(now)})")
                continue
            if i.get('kind') or not i.get('sha256'):        # a git tree, a primer: checked by their own lines
                continue
            if sha(self.src(i['path'], out)) != i['sha256']:
                bad.append(f"{i['path']} (sha256 {short(i['sha256'])}, now {short(sha(self.src(i['path'], out)))})")
        if bad:
            line.bad(f'inputs changed since {name}: ' + ', '.join(bad))
        else:
            line.ok(f'{name}: the record and its {len(rec["inputs"])} inputs')

    def producer_note(self, line: Line, rec: dict, out: str = None) -> None:
        """A note (since 2026-11-09), never a stale verdict: the prov record's producer script is not the
        one in the tree now (the invalidation map stays on the input shas)."""
        pr = rec.get('producer') or {}
        then = pr.get('sha256')
        if not pr.get('path') or not then:
            return
        now = sha(self.src(pr['path'], out))
        if now != then:
            note = f"made by an older {pr['path']} ({then[:8]} then, {(now or 'none')[:8]} now)"
            if note not in line.notes:
                line.notes.append(note)

    def dec_sha(self, template: str):
        try:
            return sha_bytes(pack_d.dec_text(template).encode())
        except (OSError, AssertionError, SyntaxError) as x:
            return f'unreadable ({x})'

    def chain_line(self, name: str, d: str, pages: bool = True, bundle: bool = True, out: str = None) -> Line:
        """A chain build's case folder: paths.freshness, then build.json's inputs against the texts."""
        line = self.add(Line(name, d))
        bj = os.path.join(d, 'build.json')
        if not os.path.isfile(bj):
            line.absent = 'no build.json (stage1/chain_v2.py build makes the chain build)'
            return line
        try:
            rec, how = paths.freshness(d, pages=pages)
            line.ok(f'its files belong together ({how})')
        except paths.Stale as x:
            line.bad(str(x).replace(d + ': ', ''))
            rec = load(bj) or {}
        ins = rec.get('inputs')
        if ins:
            for k, v in sorted(ins.items()):
                if k == 'bundle' and not bundle:
                    continue
                now = sha(self.text(v['path']))
                line.test(now == v['sha256'], f"{k} {v['path']}",
                          f"{v['path']} changed since the build (sha256 {short(v['sha256'])}, now {short(now)})")
        else:
            cp = self.text('stage3/c.py')
            if bundle:
                line.test(rec.get('bundle_sha256') == sha(cp), 'the bundle stage3/c.py by sha256',
                          f"the bundle is another c.py (sha256 {short(rec.get('bundle_sha256'))}, stage3/c.py "
                          f'{short(sha(cp))})')
            case = rec.get('case', os.path.basename(d))
            line.unchecked.append(f'stage1/template.py, r2reader/reader_lite_v1.py, stage1/frozen_{case}.json '
                                  f'(build.json predates {CARD[6]}: no input sha256)')
        self.prov_check(line, bj, out)
        if pages:
            self.prov_check(line, os.path.join(d, 'pages.json'), out)
        return line

    # ---------------------------------------------------------------- the artifacts

    def c_py(self):
        cp = self.text('stage3/c.py')
        line = self.add(Line('c.py', cp))
        mj = os.path.join(paths.STAGE3, 'make_c.json')
        rec = load(mj)
        if not os.path.isfile(cp):
            line.absent = 'no stage3/c.py'
            return
        if rec is None:
            line.unchecked.append(f'no {prov.shown(mj)} (stage3/make_c.py writes it)')
            return
        if rec.get('dry'):
            line.bad(f'{prov.shown(mj)} is a --dry run')
        got = (rec.get('c_py') or {}).get('sha256')
        line.test(got == sha(cp), "make_c.json's output by sha256",
                  f"c.py (sha256 {short(sha(cp))}) is not make_c.json's output ({short(got)})")
        rd = rec.get('readable') or {}
        now = sha(self.text('stage3/c_readable.py'))
        line.test(rd.get('sha256') == now, 'its source stage3/c_readable.py',
                  f"stage3/c_readable.py changed since make_c ran (sha256 {short(rd.get('sha256'))}, now {short(now)})")
        primer = (rec.get('primer') or {}).get('sha256')
        bpy = sha(os.path.join(paths.chain('upper', self.chain), 'b.py'))
        if primer == bpy:
            line.ok("searched under the chain build's b.py")
        else:
            line.notes.append(f"searched under b.py {short(primer)}, the chain build's upper b.py is {short(bpy)} "
                              '(make_c runs on demand only)')
        self.prov_check(line, mj)

    def make_c_chain(self):
        d = paths.chain('upper', paths.MAKE_C_CHAIN)
        line = self.chain_line('make_c-chain', d, pages=False, bundle=False)
        if line.absent:
            return
        rec = load(os.path.join(paths.STAGE3, 'make_c.json')) or {}
        primer = (rec.get('primer') or {}).get('sha256')
        line.test(primer == sha(os.path.join(d, 'b.py')), "b.py is make_c.json's primer",
                  f"b.py (sha256 {short(sha(os.path.join(d, 'b.py')))}) is not make_c.json's primer ({short(primer)})")
        tree = (rec.get('tree') or {}).get('sha256')
        bundle = (load(os.path.join(d, 'build.json')) or {}).get('bundle_sha256')
        line.test(tree == bundle, "the bundle is make_c.py's c.py before the run",
                  f"the bundle ({short(bundle)}) is not the c.py make_c.json started from ({short(tree)})")
        self.landing_note(line, rec, tree)

    def landing_note(self, line: Line, rec: dict, tree: str) -> None:
        """A note (since 2026-11-10), never a stale verdict: make_c's primer build bundles the c.py the run
        started from, and the run then wrote a smaller one over stage3/c.py. The only input that moved is
        c.py, from the recorded start to the recorded output: the build is what the landing was priced
        under, and make_c rebuilds it at its next start."""
        out = (rec.get('output') or {}).get('sha256')
        now = sha(self.text('stage3/c.py'))
        if not (tree and out and out != tree and now == out):
            return
        keep, moved = [], []
        for why in line.stale:
            m = re.fullmatch(r'inputs changed since (\S+): bootstrap/stage3/c\.py \(sha256 (\w+), now (\w+)\)', why)
            if m and tree.startswith(m.group(2)) and out.startswith(m.group(3)):
                moved.append(m.group(1))
            else:
                keep.append(why)
        if moved:
            line.stale = keep
            line.notes.append(f"bundles the c.py make_c started from ({short(tree)}); the run wrote {short(out)} "
                              f'over stage3/c.py ({", ".join(moved)}; make_c rebuilds its primer build at its next '
                              'start)')

    def qr(self):
        qj = self.text('stage1/qr/qr.json')
        line = self.add(Line('qr', qj))
        rec = load(qj)
        if rec is None:
            line.absent = 'no stage1/qr/qr.json (stage1/qr/make_qr.py writes it)'
            return
        for name, m in sorted(rec.items()):
            pbm = self.text(f'stage1/qr/{name}.pbm')
            line.test(sha(pbm) == m.get('pbm_sha256'), f'{name}.pbm',
                      f'{name}.pbm is not the one qr.json names (sha256 {short(sha(pbm))}, qr.json '
                      f"{short(m.get('pbm_sha256'))})")
            src = os.path.join(paths.chain('upper', self.chain), os.path.basename(m.get('source', '')))
            line.test(sha(src) == m.get('source_sha256'), f"{name}'s source upper/{os.path.basename(src)}",
                      f"{name} was made from another upper/{os.path.basename(src)} (sha256 "
                      f"{short(m.get('source_sha256'))}, the chain build's {short(sha(src))})")
        self.prov_check(line, qj)

    def stage4(self):
        s4 = load(paths.STAGE4_JSON) or {}
        pj_path = os.path.join(paths.STAGE4, 'pack.json')
        pj = load(pj_path) or {}
        oj = load(os.path.join(paths.STAGE4, 'orders.json')) or {}
        dj = load(os.path.join(paths.STAGE4, 'd.ata.json')) or {}
        tree = os.path.join(paths.STAGE4, 'tree')

        # the tree and d.ata
        line = self.add(Line('stage4-tree', tree))
        if not s4 or not os.path.isdir(tree):
            line.absent = f'no {prov.shown(paths.STAGE4_JSON)} or no tree/ (stage4/e2e_d.py all makes them)'
        else:
            commit = (s4.get('tree') or {}).get('commit')
            if self.release is None:
                line.unchecked.append(f'the release commit ({self.no_release})')
            else:
                line.test(commit == self.release['commit'], "the release commit",
                          f"cut from commit {short(commit)}, the release is {short(self.release['commit'])}")
            man = os.path.join(paths.STAGE4, 'MANIFEST.sha256')
            line.test(sha(man) == dj.get('manifest_sha256') == (s4.get('tree') or {}).get('manifest_sha256'),
                      'MANIFEST.sha256 is the one d.ata.json and stage4.json name',
                      f'MANIFEST.sha256 (sha256 {short(sha(man))}) is not the one d.ata.json '
                      f"({short(dj.get('manifest_sha256'))}) and stage4.json name")
            probs = self.tree_problems(tree, man)
            line.test(not probs, 'the tree equals MANIFEST.sha256',
                      f"the tree differs from MANIFEST.sha256: {', '.join(probs[:3])}"
                      + (f' and {len(probs) - 3} more' if len(probs) > 3 else ''))
            for n in dj.get('bootstrap_files') or ():
                a, b = self.text(os.path.join('stage4', n)), os.path.join(tree, n)
                line.test(sha(a) == sha(b), f'stage4/{n}',
                          f'stage4/{n} changed since make_d_ata.py copied it into the tree')
            ata = sha(os.path.join(paths.STAGE4, 'd.ata'))
            line.test(ata == (s4.get('d_ata') or {}).get('sha256') == pj.get('d_ata_sha256'),
                      'd.ata is the one stage4.json and pack.json name',
                      f'd.ata (sha256 {short(ata)}) is not the one stage4.json and pack.json name')
            v = s4.get('verdict') or {}
            line.test(v.get('ok'), "stage4.json's verdict",
                      f"stage4.json's verdict names {', '.join(v.get('false') or ['no verdict'])}")
            self.prov_check(line, paths.STAGE4_JSON)

        # d.py
        dpy = os.path.join(paths.STAGE4, 'd.py')
        line = self.add(Line('stage4-d.py', dpy))
        if not os.path.isfile(dpy) or not s4:
            line.absent = 'no build/stage4/d.py or stage4.json'
        else:
            h = sha(dpy)
            for what, want in (('stage4.json', (s4.get('d_py') or {}).get('sha256')), ('pack.json', pj.get('d_py_sha256')),
                               ('orders.json', (oj.get('d_py') or {}).get('sha256'))):
                line.test(h == want, f'{what}', f'd.py (sha256 {short(h)}) is not the one {what} names ({short(want)})')
            try:
                text = make_d.assemble(self.text('stage4/d_template.py'), self.text('stage4/d_decoder.py'))
                same = text.encode() == open(dpy, 'rb').read()
                line.test(same, 'make_d.assemble of stage4/d_template.py and d_decoder.py',
                          'd.py is not make_d.py\'s assembly of stage4/d_template.py and d_decoder.py now')
            except (OSError, AssertionError, SyntaxError) as x:
                line.bad(f'make_d.assemble refuses the texts now ({x})')

        # the payload
        pay = os.path.join(paths.STAGE4, 'payload.bin')
        line = self.add(Line('stage4-payload', pay))
        if not os.path.isfile(pay) or not pj:
            line.absent = 'no build/stage4/payload.bin or pack.json'
        else:
            h = sha(pay)
            line.test(h == (s4.get('payload') or {}).get('sha256') == pj.get('payload_sha256'),
                      'stage4.json and pack.json', f'payload.bin (sha256 {short(h)}) is not the one stage4.json '
                      'and pack.json name')
            line.test(pj.get('cm2_orders') == oj.get('orders'), "the orders are orders.json's",
                      f"packed at orders {pj.get('cm2_orders')}, orders.json says {oj.get('orders')}")
            rc, dc = oj.get('order_cost_bytes', 0), order_cost_default()     # since 2026-11-09: a note only
            if oj and dc is not None and rc != dc:
                line.notes.append(f'orders.json made under another objective (order cost {rc}; the default is '
                                  f'{dc} since 2026-11-09)')
            c0, s0 = len(line.checked), len(line.stale)
            self.prov_check(line, pj_path)
            if not any("the template's Dec" in x for x in line.checked[c0:] + line.stale[s0:]):
                self.dec_by_head(line, s4)

        # the pages
        sj_path = os.path.join(paths.STAGE4, 'sheets', 'sheets.json')
        vol = (((s4.get('sheets') or {}).get('sheets') or {}).get('vol'))
        vol = prov.resolve(vol) if vol else paths.STAGE4_VOL
        line = self.add(Line('stage4-pages', vol))
        sj = load(sj_path)
        if sj is None or not os.path.isdir(vol):
            line.absent = f'no {prov.shown(sj_path)} or no volume (stage4/sheets_d.py all makes them)'
        else:
            h = sha(pay)
            vm = (load(os.path.join(vol, 'manifest.json')) or {}).get('payload') or {}
            line.test(vm.get('sha256') == h, "the volume's manifest names the payload",
                      f"the volume carries payload {short(vm.get('sha256'))}, payload.bin is {short(h)}")
            line.test((sj.get('volume') or {}).get('payload_sha256') == h == (sj.get('sheets') or {}).get('payload_sha256'),
                      "sheets.json's volume and sheets", "sheets.json was made for another payload")
            dg = s4.get('sheets_digest') or {}
            exact = dg.get('holo3_byte_exact') or {}
            line.test(dg.get('volume_of_this_payload') and exact and all(exact.values()),
                      f"the holo3 round trips ({', '.join(sorted(exact))}) byte-exact",
                      "stage4.json's sheets digest does not say the volume is this payload's, read back byte-exact")
            self.prov_check(line, sj_path)

    def tree_problems(self, tree: str, man: str) -> list:
        """The stage-4 tree against MANIFEST.sha256 (pack_e.stage4_manifest's rule)."""
        if not os.path.isfile(man):
            return ['no MANIFEST.sha256']
        want = {}
        for row in open(man, encoding='utf-8').read().splitlines():
            h, p = row.split('  ', 1)
            want[p] = h
        have = set()
        for dp, dns, fns in os.walk(tree):
            dns.sort()
            have |= {os.path.relpath(os.path.join(dp, f), tree).replace(os.sep, '/') for f in fns}
        out = []
        for p in sorted(set(want) | have):
            if p not in have or p not in want:
                out.append(f"{p} {'missing' if p not in have else 'not in the manifest'}")
            elif sha(os.path.join(tree, p)) != want[p]:
                out.append(f'{p} other bytes')
        return out

    def dec_by_head(self, line: Line, s4: dict) -> None:
        """For a pack.json without a pack.prov.json (before card 12): the template's Dec at the HEAD of
        stage4.json's run, when that run was at a clean HEAD, against the Dec of --tree's template."""
        g = s4.get('git') or {}
        if not g.get('head') or g.get('dirty') is not False:
            line.unchecked.append(f"the template's Dec (no pack.prov.json, and stage4.json's run was at "
                                  f"{'a dirty' if g.get('dirty') else 'an unrecorded'} HEAD)")
            return
        old = at_head(g['head'], 'bootstrap/stage1/template.py')
        if old is None:
            line.unchecked.append(f"the template's Dec (git cannot show stage1/template.py at {g['head'][:8]})")
            return
        try:
            then = sha_bytes(pack_d.dec_text(source=old.decode()).encode())
        except (AssertionError, SyntaxError, UnicodeDecodeError) as x:
            line.unchecked.append(f"the template's Dec (the template at {g['head'][:8]} has none: {x})")
            return
        now = self.dec_sha(self.text('stage1/template.py'))
        line.test(now == then, f"the template's Dec as at stage4.json's clean HEAD {g['head'][:8]} (git)",
                  f"the template's Dec changed since stage4.json's run at {g['head'][:8]} (sha256 {short(then)}, "
                  f'now {short(now)}): the cm2 block was read back with another Dec')

    def stage5(self):
        rel_tree = self.release['tree'] if self.release else None
        # the export
        tag = paths.STAGE5_TAG
        tj_path = tag + '.json'
        line = self.add(Line('stage5-export', tag))
        if not os.path.isdir(tag):
            line.absent = 'no tag export (stage5/export_tag.py makes it)'
        else:
            tid = corpus.git_tree_id(tag)
            n = len(corpus.files(tag))
            if rel_tree is None:
                line.unchecked.append(f"the export's git tree id {tid[:8]} against the release ({self.no_release})")
            else:
                line.test(tid == rel_tree, f"git tree id {tid[:8]} is the release's",
                          f"git tree id {tid[:8]}, the release's is {short(rel_tree)}")
            tj = load(tj_path)
            if tj is None:
                line.unchecked.append(f'no tag.json (the export predates {CARD[8]})')
            else:
                line.test(tj.get('tree_id') == tid and tj.get('files') == n, f'tag.json ({n} files)',
                          f"tag.json says tree {short(tj.get('tree_id'))}, {tj.get('files')} files; the export has "
                          f'{tid[:8]}, {n}')
                if self.release is None:
                    line.unchecked.append(f"tag.json's commit against the release ({self.no_release})")
                else:
                    line.test(tj.get('commit') == self.release['commit'], "tag.json's commit",
                              f"tag.json names commit {short(tj.get('commit'))}, the release {short(self.release['commit'])}")
                self.prov_check(line, tj_path)

        # the pack, the finish
        d = os.path.dirname(self.payload5)
        fj_path = os.path.join(d, 'finish.json')
        fj = load(fj_path)
        pack = prov.resolve(fj['packdir']) if fj and fj.get('packdir') else (d[:-len('-final')] if d.endswith('-final')
                                                                            else None)
        line = self.add(Line('stage5-pack', pack or d))
        pj_path = os.path.join(pack, 'pack.json') if pack else None
        pj = load(pj_path) if pj_path else None
        if pj is None:
            line.absent = 'no pack.json (stage5/pack_e.py writes it; finish_e.py --out names its pack in finish.json)'
        else:
            ata = os.path.join(pack, 'e.ata')
            line.test(os.path.isfile(ata) and os.path.getsize(ata) == pj.get('e_ata_bytes'), "e.ata's size",
                      f"e.ata is not the {pj.get('e_ata_bytes')} B pack.json names")
            snaps = pj.get('decoder_snapshots_sha256') or {}
            bad = [os.path.basename(r) for r, h in snaps.items()
                   if sha(os.path.join(pack, 'snap', os.path.basename(r))) != h]
            line.test(not bad, f'the {len(snaps)} decoder snapshots in snap/',
                      f"snap/{', snap/'.join(bad)} not the snapshots pack.json names")
            moved = [os.path.basename(r) for r, h in snaps.items() if sha(self.src(r)) != h]
            if moved:
                line.notes.append(f"{', '.join(moved)} changed since the pack (the pack carries its snapshots; a new "
                                  'pack would differ)')
            ex = pj.get('export')
            if ex and rel_tree is None:
                line.unchecked.append(f"the export's tree id against the release ({self.no_release})")
            elif ex:
                line.test(ex.get('tree_id') == rel_tree, "the export's tree id",
                          f"packed from an export of tree {short(ex.get('tree_id'))}, the release's is {short(rel_tree)}")
            s4m = pj.get('stage4_manifest')
            if s4m:
                now = sha(prov.resolve(s4m['path']))
                line.test(s4m.get('sha256') == now, "the stage-4 tree's manifest",
                          f"the stage-4 tree's MANIFEST.sha256 changed since the pack ({short(s4m.get('sha256'))}, now "
                          f'{short(now)})')
            if not ex or not s4m:
                line.unchecked.append(f"the export's tree id and the stage-4 manifest (pack.json predates {CARD[8]})")
            self.prov_check(line, pj_path)

        line = self.add(Line('stage5-finish', self.payload5))
        if not os.path.isfile(self.payload5):
            line.absent = 'no payload (stage5/finish_e.py PACKDIR writes it)'
        else:
            try:
                with tarfile.open(self.payload5, 'r:') as tf:
                    names = [m.name for m in tf.getmembers()]
                    same = names == ['e.py', 'e.ata'] and all(
                        tf.extractfile(n).read() == open(os.path.join(d, n), 'rb').read() for n in names
                        if os.path.isfile(os.path.join(d, n)))
            except (tarfile.ReadError, OSError):
                names, same = None, False
            line.test(same and names == ['e.py', 'e.ata'], 'payload.bin is ustar(e.py, e.ata) of its folder',
                      f'payload.bin is not the ustar archive of e.py and e.ata beside it (members {names})')
            if pack:
                line.test(sha(os.path.join(d, 'e.ata')) == sha(os.path.join(pack, 'e.ata')), "e.ata is the pack's",
                          "e.ata is not the pack's e.ata")
            if fj is None:
                line.unchecked.append(f'stage5/e_template.py, the decoder snapshots and the git objects (no finish.json: '
                                      f'the finish predates {CARD[8]})')
            else:
                bad = [i['path'] for i in fj.get('inputs') or () if sha(self.src(i['path'])) != i.get('sha256')]
                line.test(not bad, f"finish.json's {len(fj.get('inputs') or ())} inputs",
                          f"inputs changed since the finish: {', '.join(bad)}")
                bad = [o['path'] for o in fj.get('outputs') or () if sha(prov.resolve(o['path'])) != o.get('sha256')]
                line.test(not bad, "finish.json's outputs", f"not the files finish.json wrote: {', '.join(bad)}")
                g = fj.get('git_objects')       # since 2026-12-02 the raw objects are git's, named here (were inputs)
                if g and self.release is None:
                    line.unchecked.append(f"finish.json's git objects against the release ({self.no_release})")
                elif g:
                    c, t = release.objects()
                    line.test(g.get('tag_id') == self.release['tag_id'] and g.get('commit') == self.release['commit']
                              and g.get('commit_sha256') == hashlib.sha256(c).hexdigest()
                              and g.get('tag_sha256') == hashlib.sha256(t).hexdigest(),
                              "finish.json's git objects are the release's",
                              f"finish.json's git objects are tag {short(g.get('tag_id'))} on {short(g.get('commit'))}, "
                              f"the release's {short(self.release['tag_id'])} on {short(self.release['commit'])}")
                self.prov_check(line, fj_path)

        line = self.add(Line('stage5-roundtrip', self.rt5))
        if not os.path.isfile(self.rt5):
            line.absent = 'no rt.json (stage5/roundtrip_e.py PAYLOAD RUNDIR writes it)'
        elif os.path.isfile(self.payload5):
            ok, how, bad = roundtrip_e.verdict(self.rt5, self.payload5, check_tree=rel_tree is not None)
            line.test(ok, f'roundtrip_e.verdict passes (the payload matched by {how})', '; '.join(bad))
            rt = load(self.rt5) or {}
            if rel_tree is None:
                line.unchecked.append(f"the restored tree {short(rt.get('tree_id'))} against the release "
                                      f'({self.no_release})')
            else:
                line.test(rt.get('tree_id') == rel_tree, "the restored tree is the release's",
                          f"the restored tree is {short(rt.get('tree_id'))}, the release's is {short(rel_tree)}")
            self.prov_check(line, self.rt5)

    def print_set(self):
        if not self.out:
            for name in ('print-stage1-lower', 'print-stage1-upper', 'print'):
                line = self.add(Line(name, paths.PRINT_CURRENT))
                line.none = 'no print set named (build/print/current does not exist; --print DIR names one)'
            return
        out = self.out
        for case in CASES:
            line = self.chain_line(f'print-stage1-{case}', os.path.join(out, 'stage1', case), pages=True, out=out)
            if line.absent:
                continue
            files = sorted(set(paths.BUILD_FILES) | {'r2/payload.bin'})
            diff = [f for f in files if sha(os.path.join(out, 'stage1', case, f)) != sha(os.path.join(self.chain, case, f))]
            line.test(not diff, f"the chain build's {len(files)} files",
                      f"not the chain build's {', '.join(diff)}")

        h5 = sha(self.payload5)
        jobs = sorted(f for f in os.listdir(os.path.join(out, 'stage5'))
                      if os.path.isfile(os.path.join(out, 'stage5', f, 'sheets.json'))) \
            if os.path.isdir(os.path.join(out, 'stage5')) else []
        for slug in jobs:
            jd = os.path.join(out, 'stage5', slug)
            line = self.add(Line(f'print-job-{slug}', jd))
            sj = load(os.path.join(jd, 'sheets.json')) or {}
            line.test(sj.get('payload_sha256') == h5, 'the stage-5 payload',
                      f"made for payload {short(sj.get('payload_sha256'))}, {prov.shown(self.payload5)} is {short(h5)}")
            vm = (load(os.path.join(jd + '-vol', 'manifest.json')) or {}).get('payload') or {}
            line.test(vm.get('sha256') == sj.get('payload_sha256'), "its volume's payload",
                      f"its volume carries payload {short(vm.get('sha256'))}")
            for k, f in (('pdf_sha256', 'print.pdf'), ('duplex_ps_sha256', 'print-duplex.ps')):
                line.test(sha(os.path.join(jd, f)) == sj.get(k), f, f'{f} is not the file sheets.json names')
            self.prov_check(line, os.path.join(jd, 'sheets.json'), out)
            try:                            # since 2026-11-09 (card 9): a note, never a stale verdict
                key, rp, rec = simulate.lookup(jd, sha)
                line.notes.append(simulate.summary(key, rp, rec) + ('' if rec else
                                  '; the hand runs of 2026-11-08 (stage5/README.md, State 2026-11-08) left no '
                                  'record by key'))
            except (ValueError, OSError, KeyError) as x:
                line.notes.append(f'simulated round trip not looked up ({x})')

        line = self.add(Line('print', out))
        mp, sp = os.path.join(out, 'MANIFEST.txt'), os.path.join(out, 'SHA256SUMS')
        if not os.path.isfile(mp) or not os.path.isfile(sp):
            line.absent = 'no MANIFEST.txt or SHA256SUMS (bootstrap/rebuild_v2.py writes them)'
            return
        sums = {}
        for row in open(sp).read().splitlines():
            h, p = row.split('  ', 1)
            sums[p] = h
        bad = [p for p, h in sums.items() if sha(os.path.join(out, p)) != h]
        line.test(not bad, f'the {len(sums)} files of SHA256SUMS',
                  f"not the files SHA256SUMS names: {', '.join(bad[:4])}" + (f' and {len(bad) - 4} more' if len(bad) > 4 else ''))
        text = open(mp).read()
        texts = re.findall(r'^  ([0-9a-f]{64})  ((?:stage\d|r2reader)/\S+)  \(', text, re.M)
        bad = [p for h, p in texts if sha(self.text(p)) != h]
        if texts:
            line.test(not bad, f"MANIFEST.txt's {len(texts)} texts",
                      f"made from another {', '.join(bad)} than the tree's")
        else:
            line.unchecked.append("the texts (MANIFEST.txt names none)")
        m = re.search(r'^stage 4 sheets: .*?payload [\d,]+ B sha ([0-9a-f]+)', text, re.M)
        h4 = sha(os.path.join(paths.STAGE4, 'payload.bin'))
        if m:
            line.test(h4 and h4.startswith(m[1]), "the stage-4 payload",
                      f"its stage-4 pages carry payload {m[1][:16]}, build/stage4/payload.bin is {short(h4)}")
        m = re.search(r'^  payload (\S+), sha256 ([0-9a-f]{64})', text, re.M)
        if m:
            line.test(m[2] == h5, 'the stage-5 payload',
                      f'its stage 5 carries payload {m[2][:16]}, {prov.shown(self.payload5)} is {short(h5)}')
        elif 'stage 5: not built' in text:
            line.notes.append('built without stage 5')
        idx = load(os.path.join(out, 'prov', 'index.json'))
        if idx is None:
            line.unchecked.append(f"the records it consumed (no prov/index.json: the print set predates {CARD[12]})")
        else:
            bad = []
            n = 0
            for r in idx:
                rp = self.src(r['record'], out)
                if r.get('record_sha256') is None or not os.path.relpath(rp, out).startswith('..'):
                    continue                    # a record the build wrote inside the set: its own lines check it
                n += 1
                if sha(rp) != r['record_sha256']:
                    bad.append(f"{r['name']} ({r['record']})")
            line.test(not bad, f"prov/index.json's {n} records outside the set",
                      f"made from another {', '.join(bad)} than the one there now")

    # ---------------------------------------------------------------- the edges

    def upstream(self, name: str) -> tuple:
        """UPSTREAM's edges of name; a print job's are JOB_UPSTREAM, and the print's include its jobs."""
        if name.startswith('print-job-'):
            return JOB_UPSTREAM
        ups = UPSTREAM.get(name, ())
        return ups + tuple(n for n in self.lines if n.startswith('print-job-')) if name == 'print' else ups

    def propagate(self):
        """Upstream first (the order the lines were made in): a line made from a stale or absent one is
        stale, and says which."""
        for name, line in self.lines.items():
            if line.state in ('absent', 'none'):
                continue
            gone = [u for u in self.upstream(name) if u in self.lines and self.lines[u].state in ('stale', 'absent')]
            if gone:
                line.bad('made from ' + ', '.join(f'{u} ({self.lines[u].state})' for u in gone))

    def run(self) -> int:
        self.c_py()
        self.make_c_chain()
        for case in CASES:
            self.chain_line(f'chain-{case}', paths.chain(case, self.chain))
        self.qr()
        self.stage4()
        self.stage5()
        self.print_set()
        self.propagate()                  # in the order above, which is upstream first
        for line in self.lines.values():
            print(line.text(), flush=True)
        n = {s: sum(1 for x in self.lines.values() if x.state == s) for s in STATES}
        print(f"status: {n['fresh']} fresh, {n['stale']} stale, {n['absent']} absent"
              + (f", {n['none']} not named" if n['none'] else '')
              + (f'; texts from {prov.shown(self.tree)}' if self.tree != BOOT else ''))
        return 1 if n['stale'] or n['absent'] else 0


def main():
    a = cli.parse(flags())
    sys.exit(Status(a).run())


if __name__ == '__main__':
    main()
