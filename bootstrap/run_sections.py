"""run_sections.py -- the current-values lines of the bootstrap's READMEs,
generated from the build records (2026-11-08 evening, card 24 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding R3: the same numbers were
copied by hand into about ten places; a cross-check of 190 of them on
2026-11-07 found 2 wrong).

Each README holds its generated lines between two marker comments,

  <!-- run-section: NAME -->
  ... the lines this script writes ...
  <!-- /run-section -->

and nothing else of the README is touched: the dated State paragraphs and
every history paragraph stay hand-written text.  The lines are values only
(a label and its numbers, shas and counts), no prose.  The sections and
their files (SECTIONS below):

  stage1        stage1/README.md, above "The numbers, 2026-12-01"
  stage3        stage3/README.md, above "State, 2026-12-01"
  stage4        stage4/README.md, above "State, 2026-12-01"
  stage5        stage5/README.md, under "## State, 2026-12-01"
  readme-stage1, readme-stage3, readme-stage4, readme-stage5
                bootstrap/README.md, in the sections "Stages 1 and 2",
                "Stage 4" (c.py), "The release" and "Stage 5"
  qr            stage1/qr/README.md, the table of the codes (since
                2026-11-09), from stage1/qr/qr.json alone (TREE_SECTIONS:
                no print set or build record read), which make_qr.py
                writes; stage1/converge.py's gate runs --write --section qr
                after make_qr, and test_run_sections checks it on every run

The records read (a missing one stops the run, except finish.json, below):
  the print set PRINT (rebuild_v2.py's OUT): SHA256SUMS (the print PDFs'
    sha256), MANIFEST.txt (their pages and bytes, c.py's CRC-32, the stage-5
    rows' names and engines), stage1/<case>/build.json, sizes.txt and
    pages.json (both cases), stage1/upper/a.py (print_sheets.numbers), and
    stage5/<slug>/sheets.json for each stage-5 row;
  build/stage3/make_c.json (paths.STAGE3);
  build/stage4/stage4.json (paths.STAGE4_JSON);
  build/stage5/tag.json, cm2/pack.json, cm2-final/finish.json (written by
    finish_e.py since card 8; for a payload finished before it, the three
    files of cm2-final/ are read for their bytes and sha256 instead) and
    rt-cm2-final/rt.json (paths.STAGE5).
Every value that two records carry is asserted equal (c.py's sha256 in
build.json, make_c.json and MANIFEST.txt; the stage-5 payload's sha256 in
the payload and every row's sheets.json), so a section is written only from
records that belong together.

  run_sections.py [--print DIR]               --check: exit 1 when a section differs
  run_sections.py [--print DIR] --write       rewrite the sections that differ
  run_sections.py [--print DIR] --show NAME   print one section's lines
  run_sections.py [--print DIR] --crosscheck  every generated value against the
                                              hand-written paragraph after the block
  ... [--section NAME ...]                    only the sections named (since 2026-11-09);
                                              the records are read only when a named
                                              section needs them (qr needs none)

--print defaults to build/print/current (paths.PRINT_CURRENT) when it exists;
the print of record of 2026-11-08 is build/sheets-run4:

  PYTHONPATH=src:. env/bin/python bootstrap/run_sections.py --print bootstrap/build/sheets-run4 --write

--crosscheck is the done-check of card 24: each value of a section must be
spelled in the hand-written paragraph that held it on 2026-11-08 (the text
from the closing marker to the section's UNTIL line).  It lists every value
it does not find there.  Once the records move on, the dated paragraphs are
history and --crosscheck reports them as such; --check is the standing check.
"""
import json
import os
import re
import sys
import zlib

sys.dont_write_bytecode = True
BOOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BOOT)
sys.path.insert(0, os.path.join(BOOT, 'stage1'))
import cli  # noqa: E402  (bootstrap/cli.py: unknown flags refused, --help writes nothing)
import paths  # noqa: E402  (bootstrap/paths.py: the build folders)

OPEN = '<!-- run-section: {} -->'
CLOSE = '<!-- /run-section -->'
OPEN_RE = re.compile(r'^<!-- run-section: ([a-z0-9-]+) -->$')
CASES = ('upper', 'lower')                 # the order the READMEs pair them in: upper / lower

# NAME -> (README relative to bootstrap/, the regex of the line that ends the hand-written
#          paragraph --crosscheck compares with)
SECTIONS = {
    'stage1': ('stage1/README.md', r'^\*\*The numbers, 2026-11-07'),
    'stage3': ('stage3/README.md', r'^\*\*State, 2026-11-07'),
    'stage4': ('stage4/README.md', r'^## The files'),
    'stage5': ('stage5/README.md', r'^## The task'),
    'readme-stage1': ('README.md', r'^- The print of 2026-11-07'),
    'readme-stage3': ('README.md', r"^- make_c's seeded search under the stage-1 round"),
    'readme-stage4': ('README.md', r'^## The records'),
    'readme-stage5': ('README.md', r'^## Open'),
    'qr': ('stage1/qr/README.md', r'^The data lines:'),
}
TREE_SECTIONS = ('qr',)                    # made from tracked files of BOOT, no Records (since 2026-11-09)
QR_JSON = os.path.join(BOOT, 'stage1', 'qr', 'qr.json')
# the codes' places and contents on the sheets (stage1/print_sheets.py places them; ruling 62)
QR_PLACES = {'qr-a': ('sheet 2 (the data sheet)', 'the exact bytes of `a.py`'),
             'qr-d': ('sheet 1 (the listing)', "the data lines as typed at a.py's prompts")}
WORDS = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}


# ---------------------------------------------------------------- values

class Values:
    """The value formatter of one section: each call returns the value as the
    line spells it and keeps its other spellings for --crosscheck."""

    def __init__(self):
        self.seen = []                     # (spelled, alternatives)

    def _keep(self, s, alts=()):
        self.seen.append((s, tuple(dict.fromkeys((s,) + tuple(alts)))))
        return s

    def n(self, x):
        """An integer with thousands commas (3,512)."""
        x = int(x)
        return self._keep(f'{x:,}', (str(x),) + ((WORDS[x], WORDS[x].capitalize()) if x in WORDS else ()))

    def f(self, x, d=1):
        """A float to d places, with thousands commas (30,705.8)."""
        return self._keep(f'{x:,.{d}f}', (f'{x:.{d}f}',))

    def sha(self, h):
        """A sha256 by its first 16 hex digits."""
        return self._keep(f'`{h[:16]}…`', (h[:16], h[:12], h[:8]))

    def t(self, s):
        """A token as it is (a name, a code, a tuple)."""
        return self._keep(str(s))

    def flag(self, cond, yes, no):
        """A check's outcome as a word: yes when cond holds, else no."""
        return self._keep(yes if cond else no)

    def tup(self, xs):
        """An order tuple without spaces, (0,1,2,3,4,6); also matched with them."""
        s = '(' + ','.join(map(str, xs)) + ')'
        return self._keep(s, ('(' + ', '.join(map(str, xs)) + ')',))

    def pair(self, u, low, fmt=None):
        """upper / lower, each by fmt (default n)."""
        fmt = fmt or self.n
        return f'{fmt(u)} / {fmt(low)}'


def load(p):
    if not os.path.isfile(p):
        raise SystemExit(f'run_sections: {p}: no such record')
    with open(p) as f:
        return json.load(f)


def sha_file(p):
    return paths.sha256_file(p)


class Records:
    """The records of one print set and of the stage builds (the docstring's list)."""

    def __init__(self, print_dir, build=paths.BUILD):
        self.out = os.path.abspath(print_dir)
        self.out_rel = paths.rel(self.out)
        self.sums = self._sums(os.path.join(self.out, 'SHA256SUMS'))
        self.manifest = open(os.path.join(self.out, 'MANIFEST.txt')).read()
        self.build = {c: load(os.path.join(self.out, 'stage1', c, 'build.json')) for c in CASES}
        self.pages = {c: load(os.path.join(self.out, 'stage1', c, 'pages.json')) for c in CASES}
        self.sizes = {c: open(os.path.join(self.out, 'stage1', c, 'sizes.txt')).read() for c in CASES}
        self.apy = open(os.path.join(self.out, 'stage1', 'upper', 'a.py')).read()
        self.make_c = load(os.path.join(build, 'stage3', 'make_c.json'))
        self.stage4 = load(os.path.join(build, 'stage4', 'stage4.json'))
        s5 = os.path.join(build, 'stage5')
        self.tag = load(os.path.join(s5, 'tag.json'))
        self.pack = load(os.path.join(s5, 'cm2', 'pack.json'))
        self.final_dir = os.path.join(s5, 'cm2-final')
        fj = os.path.join(self.final_dir, 'finish.json')
        self.finish = load(fj) if os.path.isfile(fj) else None
        self.rt = load(os.path.join(s5, 'rt-cm2-final', 'rt.json'))
        self.rows = self._rows()
        self._agree()

    @staticmethod
    def _sums(p):
        out = {}
        for line in open(p):
            h, name = line.rstrip('\n').split('  ', 1)
            out[name] = h
        return out

    def pdfs(self):
        """The print set's three PDFs from MANIFEST.txt's PDF lines: [(name, sha256, pages, bytes)],
        each sha256 asserted equal to SHA256SUMS'."""
        got = []
        for m in re.finditer(r'^  ([0-9a-f]{64})  (\S+\.pdf)  \((\d+) pages, ([\d,]+) B\)$', self.manifest, re.M):
            h, name, pg, nb = m.groups()
            assert self.sums.get(name) == h, (name, 'MANIFEST.txt and SHA256SUMS differ')
            got.append((name, h, int(pg), int(nb.replace(',', ''))))
        assert len(got) == 3, ('MANIFEST.txt names', len(got), 'PDFs, not 3')
        return got

    def c_crc(self):
        m = re.search(r'^c\.py: ([\d,]+) B, CRC-32 (\d+)', self.manifest, re.M)
        assert m, 'MANIFEST.txt has no c.py line'
        return int(m.group(1).replace(',', '')), int(m.group(2))

    def _rows(self):
        """The stage-5 rows MANIFEST.txt names, each with its sheets.json."""
        rows = []
        for m in re.finditer(r'^  (c2-\S+) \((\S+)\), engine (\S+), (\d+) pages, in stage5/(\S+)/:$',
                             self.manifest, re.M):
            name, fmt, engine, pg, slug = m.groups()
            sj = load(os.path.join(self.out, 'stage5', slug, 'sheets.json'))
            assert sj['pages'] == int(pg) and sj['printer_id'] == engine and sj['format_id'] == fmt, (slug, 'sheets.json')
            for k, f in (('pdf_sha256', 'print.pdf'), ('duplex_ps_sha256', 'print-duplex.ps')):
                assert self.sums.get(f'stage5/{slug}/{f}') == sj[k], (slug, f, 'sheets.json and SHA256SUMS differ')
            rows.append(dict(name=name, engine=engine, slug=slug, sj=sj))
        return rows

    def final(self):
        """{name: (bytes, sha256)} of cm2-final's e.py, e.ata and payload.bin: finish.json's outputs,
        or the files themselves for a payload finished before card 8."""
        if self.finish:
            return {os.path.basename(o['path']): (o['bytes'], o['sha256']) for o in self.finish['outputs']}
        return {f: (os.path.getsize(p), sha_file(p)) for f in ('e.py', 'e.ata', 'payload.bin')
                for p in [os.path.join(self.final_dir, f)]}

    def _agree(self):
        c_sha = self.make_c['c_py']['sha256']
        for c in CASES:
            assert self.build[c]['bundle_sha256'] == c_sha, (c, "build.json's bundle is not make_c.json's c.py")
        assert self.make_c['output']['sha256'] == c_sha
        nb, crc = self.c_crc()
        assert nb == self.make_c['c_py']['bytes'] == self.build['upper']['bundle_bytes']
        c_py = os.path.join(BOOT, 'stage3', 'c.py')
        if os.path.isfile(c_py) and sha_file(c_py) == c_sha:
            assert zlib.crc32(open(c_py, 'rb').read()) == crc, "MANIFEST.txt's CRC-32 is not stage3/c.py's"
        pay_b, pay_h = self.final()['payload.bin']
        assert self.rt['payload_bytes'] == pay_b and self.rt.get('payload_sha256', pay_h) == pay_h, 'rt.json'
        for r in self.rows:
            assert (r['sj']['payload_bytes'], r['sj']['payload_sha256']) == (pay_b, pay_h), (r['slug'], 'payload')
        s4 = self.stage4
        assert s4['payload']['sha256'] == s4['sheets']['volume']['payload_sha256'], 'stage4.json'


# ---------------------------------------------------------------- the sections

def lead(R):
    return (f'Current values (generated by bootstrap/run_sections.py from the records of {R.out_rel}/ and '
            'build/; not edited by hand):')


def print_line(R, V):
    parts = [f'{name} {V.n(pg)} pages, {V.n(nb)} B, sha256 {V.sha(h)}' for name, h, pg, nb in R.pdfs()]
    return '- the print set: ' + '; '.join(parts)


def two(R, key):
    """build.json's key, asserted equal in both cases."""
    u, low = (R.build[c][key] for c in CASES)
    assert u == low, (key, u, low)
    return u


def longest(R, c):
    m = re.search(r'longest (\d+)', R.sizes[c])
    assert m, ('sizes.txt has no longest line', c)
    return int(m.group(1))


def numbers(R):
    import print_sheets                  # stage1/print_sheets.py: the numbers the sheets' words carry
    return print_sheets.numbers(R.build['upper'], R.pages['upper'], R.apy)


def r2_line(R, V, lead_words='the R2 payload'):
    b, p = R.build, R.pages
    on = [p[c]['blocks_on_page'] for c in CASES]
    cap = [p[c]['capacity_bytes'] for c in CASES]
    assert on[0] == on[1] and cap[0] == cap[1], (on, cap)
    per = on[0]
    assert len(set(per)) == 1, per
    return (f"- {lead_words}: {V.pair(b['upper']['r2_payload_bytes'], b['lower']['r2_payload_bytes'])} B, "
            f"{V.pair(b['upper']['r2_blocks_needed'], b['lower']['r2_blocks_needed'])} blocks needed of the "
            f"{V.n(sum(per))} on the {V.n(len(per))} R2 pages ({V.n(per[0])} a page), "
            f"{V.pair(p['upper']['headroom_bytes'], p['lower']['headroom_bytes'])} B spare of {V.n(cap[0])}")


def sec_stage1(R, V):
    b = R.build
    u, low = b['upper'], b['lower']
    for c in CASES:
        assert longest(R, c) == longest(R, 'upper')
    sl = two(R, 'slice')
    first = two(R, 'first_data_line')
    span = f"{first}..{first + two(R, 'C') - 1}"
    ns = numbers(R)
    return [
        print_line(R, V),
        f"- a.py: {V.n(two(R, 'apy_lines'))} lines, {V.pair(u['apy_chars'], low['apy_chars'])} characters "
        f"(upper / lower), longest {V.n(longest(R, 'upper'))}; the slice {V.t(f'a[{sl[0]}:{sl[1]}]')}",
        f"- the reader: N {V.n(two(R, 'N'))} B, code {V.t(u['reader_code'])} / {V.t(low['reader_code'])}",
        f"- the data sheet: {V.n(two(R, 'C'))} data lines ({V.t(span)}), "
        f"{V.pair(u['data_chars'], low['data_chars'])} characters, G {V.pair(u['G'], low['G'])} glyphs, "
        f"x {V.pair(u['x_bits'], low['x_bits'])} bits",
        f"- the typed total: {V.pair(u['typed_total'], low['typed_total'])}",
        f"- b.py: {V.pair(u['bpy_bytes'], low['bpy_bytes'])} B, S2 {V.pair(u['s2'], low['s2'])}, sha256 upper "
        f"{V.sha(R.sums['stage1/upper/b.py'])}, lower {V.sha(R.sums['stage1/lower/b.py'])}",
        f"- the orders: {V.tup(two(R, 'orders'))}",
        f"- c.py, the bundle: {V.n(two(R, 'bundle_bytes'))} B, sha256 {V.sha(two(R, 'bundle_sha256'))}",
        r2_line(R, V, 'through cm2, the R2 payload'),
        f"- print_sheets.numbers: apy_lines {V.n(ns['apy_lines'])}, C {V.n(ns['C'])}, last_data_line "
        f"{V.n(ns['last_data_line'])}, alphabet_line {V.n(ns['alphabet_line'])}, blocks_needed "
        f"{V.n(ns['blocks_needed'])}",
    ]


def start_label(R, V, s):
    """make_c's start s by name: the tree's c.py by its sha256, a seed by its name, fresh."""
    if s == 'tree':
        return 'tree ' + V.sha(R.make_c['tree']['sha256'])
    if s.startswith('seed-'):
        return V.sha(s[5:])
    return V.t(s)


def sec_stage3(R, V):
    m = R.make_c
    starts = m['starts_table']
    order = sorted(starts, key=lambda s: s['start_bits'])
    kept = m['kept_start']
    rank = [s['start'] for s in order].index(kept) + 1
    tree, out, cpy = m['tree'], m['output'], m['c_py']
    under = tree['bits'] - out['bits']
    pr = m['primer']
    nb, crc = R.c_crc()
    return [
        print_line(R, V),
        f"- make_c.json: verdict {V.t(m['verdict'])}, {V.n(m['workers'])} workers, {V.n(round(m['wall_s']))} s, "
        f"{V.n(len(starts))} starts ({', '.join(V.t(s) for s in m['starts_run'])}), {V.n(m['passes'])} passes each",
        '- ideal bytes at start and at end: ' + '; '.join(
            f"{start_label(R, V, s['start'])} {V.f(s['start_bits'] / 8)} to {V.f(s['bits'] / 8)}" for s in starts),
        f"- the kept start: {start_label(R, V, kept)}, rank {V.n(rank)} of {V.n(len(starts))} by its ideal bytes at start",
        f"- c.py: {V.n(cpy['bytes'])} B, {V.n(cpy['lines'])} lines, sha256 {V.sha(cpy['sha256'])}, CRC-32 "
        f"{V.t(crc)}, {V.f(out['bits'])} bits, {V.f(under)} bits ({V.f(under / 8)} B) under the tree's c.py "
        f"({V.n(tree['bytes'])} B) under the same primer",
        f"- the primer: b.py {V.n(pr['bytes'])} B, sha256 {V.sha(pr['sha256'])}, S2 {V.n(pr['s2'])}",
        r2_line(R, V, "through cm2 under the chain's upper / lower b.py"),
    ]


def sec_stage4(R, V):
    s = R.stage4
    tr, d, o, da, p, sd = s['tree'], s['d_py'], s['orders'], s['d_ata'], s['payload'], s['sheets_digest']
    assert p['header_bytes'] + o['cm2_bytes'] + da['bytes'] == p['bytes'], 'the payload is not its three parts'
    variants = sorted(k for k, v in sd['holo3_byte_exact'].items() if v)
    assert variants == sorted(sd['holo3_byte_exact']), sd['holo3_byte_exact']
    return [
        print_line(R, V),
        f"- stage4.json: {V.t(s['written'])}, `{s['by']}`, verdict {V.flag(s['verdict']['ok'], 'OK', 'NOT OK')}",
        f"- the tree: {V.t(os.path.basename(tr['repo']))} {V.t(tr['commit'][:8])}, {V.n(tr['files'])} files, "
        f"{V.n(tr['bytes_written'])} B, manifest {V.sha(tr['manifest_sha256'])}",
        f"- d.py: {V.n(d['bytes'])} B, {V.n(d['lines'])} lines, sha256 {V.sha(d['sha256'])}",
        f"- the orders: {V.tup(o['orders'])}, d.py cold through cm2 {V.n(o['cm2_bytes'])} B, the search "
        f"{V.f(s['times']['orders_search_s'])} s",
        f"- d.ata: {V.n(da['bytes'])} B, CRC-32 {V.t(da['crc32'])}",
        f"- the payload: {V.n(p['bytes'])} B = {V.n(p['header_bytes'])} + {V.n(o['cm2_bytes'])} + "
        f"{V.n(da['bytes'])}, sha256 {V.sha(p['sha256'])}, {V.n(p['margin_under_2_pages'])} B under the "
        f"2-page line of {V.n(p['planner']['pages_2'])} B, {V.n(p['pages_by_planner'])} pages by the planner",
        f"- the sheets: dated {V.t(sd['date'])}, {V.n(sd['pages'])} pages, holo3 byte-exact on "
        + ' and '.join(V.t(v) for v in variants),
    ]


def rows_lines(R, V):
    out = []
    for r in R.rows:
        sj = r['sj']
        gc = sj['gs_check']
        out.append(f"- {V.t(r['name'])} for {V.t(r['engine'])}: {V.n(sj['pages'])} pages; print.pdf "
                   f"{V.n(sj['pdf_bytes'])} B, sha256 {V.sha(sj['pdf_sha256'])}; print-duplex.ps "
                   f"{V.n(sj['duplex_ps_bytes'])} B, sha256 {V.sha(sj['duplex_ps_sha256'])}; "
                   f"{V.n(gc['pdf_pages_pixel_exact_against_headed_ps'])} of {V.n(gc['of'])} pages pixel-exact")
    return out


def payload_line(R, V):
    f = R.final()
    return (f"- the payload, build/stage5/cm2-final/: e.py {V.n(f['e.py'][0])} B; payload.bin "
            f"{V.n(f['payload.bin'][0])} B ({V.t(R.rt['container'])}: {', '.join(R.rt['members'])}), sha256 "
            f"{V.sha(f['payload.bin'][1])}")


def sec_stage5(R, V):
    t, pk, rt = R.tag, R.pack, R.rt
    g = rt['git']
    rows = R.rows
    q = {r['sj']['q'] for r in rows}
    paper = {r['sj']['paper'] for r in rows}
    date = {r['sj']['date'] for r in rows}
    assert len(q) == len(paper) == len(date) == 1, (q, paper, date)
    return [
        print_line(R, V),
        f"- the tag export, build/stage5/tag.json: {V.t(t['repo'])} {V.t(t['tag'])}, tree "
        f"{V.t(t['tree_id'][:8])}, tree id {V.flag(t['tree_id_ok'], 'OK', 'WRONG')}, {V.n(t['files'])} files, {V.n(t['bytes'])} B, "
        f"{V.n(t['exec_files'])} with the exec bit, {V.n(t['empty_files'])} empty",
        f"- the pack, build/stage5/cm2/pack.json: e.ata {V.n(pk['e_ata_bytes'])} B, e.py {V.n(pk['e_py_bytes'])} B "
        f"before the strip, {V.n(pk['jobs'])} jobs, {V.n(round(pk['seconds']))} s",
        payload_line(R, V),
        f"- the round trip, build/stage5/rt-cm2-final/rt.json: exit {V.n(rt['returncode'])}, e.py "
        f"{V.f(rt['e_py_seconds'])} s on {V.n(rt['jobs'])} jobs, {V.n(rt['files_restored'])} of "
        f"{V.n(rt['files_expected'])} files, {V.n(rt['bytes_restored'])} B, {V.n(rt['n_differences'])} differences, "
        f"tree id {V.flag(rt['tree_id_ok'], 'OK', 'WRONG')}; git fsck {V.flag(g['fsck'] == [0, ''], 'clean', 'NOT clean')}, "
        f"status {V.flag(g['status_porcelain'] == [0, ''], 'empty', 'NOT empty')}, HEAD {V.t(g['head'][1][:8])}, tag "
        f"{V.t(g['describe'][1])}, {V.flag(g['is_shallow'][1] == 'true', 'shallow', 'NOT shallow')}",
        f"- the rows ({V.n(len(rows))}), from {R.out_rel}/stage5/<slug>/sheets.json: {V.t(paper.pop())}, q "
        f"{V.t(q.pop())}, dated {V.t(date.pop())}",
    ] + rows_lines(R, V)


def sec_readme_stage1(R, V):
    b = R.build
    u, low = b['upper'], b['lower']
    first = two(R, 'first_data_line')
    span = f"{first}..{first + two(R, 'C') - 1}"
    sl = two(R, 'slice')
    ns = numbers(R)
    return [
        print_line(R, V),
        f"- a.py {V.n(two(R, 'apy_lines'))} lines, {V.pair(u['apy_chars'], low['apy_chars'])} characters, "
        f"longest {V.n(longest(R, 'upper'))}; the data sheet {V.n(two(R, 'C'))} lines "
        f"({V.t(span)}), {V.pair(u['G'], low['G'])} glyphs; typed total "
        f"{V.pair(u['typed_total'], low['typed_total'])}",
        f"- the slice {V.t(f'a[{sl[0]}:{sl[1]}]')}, b.py {V.n(two(R, 'bpy_bytes'))} B, S2 {V.n(two(R, 's2'))}, "
        f"code {V.t(u['reader_code'])}; the orders {V.tup(two(R, 'orders'))}",
        r2_line(R, V),
        f"- print_sheets.numbers: apy_lines {V.n(ns['apy_lines'])}, C {V.n(ns['C'])}, last_data_line "
        f"{V.n(ns['last_data_line'])}, alphabet_line {V.n(ns['alphabet_line'])}, blocks_needed "
        f"{V.n(ns['blocks_needed'])}",
    ]


def sec_readme_stage3(R, V):
    m = R.make_c
    cpy, tree, out = m['c_py'], m['tree'], m['output']
    nb, crc = R.c_crc()
    return [
        f"- make_c: {V.n(round(m['wall_s']))} s on {V.n(m['workers'])} workers, {V.n(len(m['starts_table']))} "
        f"starts, {V.n(m['passes'])} passes each; ideal bytes at the end "
        f"{V.f(min(s['bits'] for s in m['starts_table']) / 8)} to {V.f(max(s['bits'] for s in m['starts_table']) / 8)}",
        f"- c.py {V.n(cpy['bytes'])} B, {V.n(cpy['lines'])} lines, sha256 {V.sha(cpy['sha256'])}, CRC-32 "
        f"{V.t(crc)}, {V.f(tree['bits'] - out['bits'])} bits under the tree's c.py",
        r2_line(R, V, 'through cm2'),
    ]


def sec_readme_stage4(R, V):
    s = R.stage4
    o, d, da, p = s['orders'], s['d_py'], s['d_ata'], s['payload']
    return [
        f"- the orders {V.tup(o['orders'])}; d.py {V.n(d['bytes'])} B, {V.n(o['cm2_bytes'])} B through cm2; "
        f"d.ata {V.n(da['bytes'])} B",
        f"- the payload {V.n(p['bytes'])} B, sha256 {V.sha(p['sha256'])}, {V.n(p['pages_by_planner'])} pages, "
        f"{V.n(p['margin_under_2_pages'])} B under the 2-page line",
    ]


def sec_readme_stage5(R, V):
    t, rt = R.tag, R.rt
    return [
        f"- the tag {V.t(t['tag'])}: commit {V.t(t['commit'][:8])}, tree {V.t(t['tree_id'][:8])}, "
        f"{V.n(t['files'])} files, {V.n(t['bytes'])} B",
        payload_line(R, V),
        f"- the round trip: {V.n(rt['files_restored'])} files on {V.n(rt['jobs'])} jobs, tree id "
        f"{V.flag(rt['tree_id_ok'], 'OK', 'WRONG')}",
    ] + rows_lines(R, V)


GEN = {'stage1': sec_stage1, 'stage3': sec_stage3, 'stage4': sec_stage4, 'stage5': sec_stage5,
       'readme-stage1': sec_readme_stage1, 'readme-stage3': sec_readme_stage3,
       'readme-stage4': sec_readme_stage4, 'readme-stage5': sec_readme_stage5}
assert set(GEN) | set(TREE_SECTIONS) == set(SECTIONS) and not set(GEN) & set(TREE_SECTIONS)


def sec_qr(V, qr_json=QR_JSON):
    """The table of stage1/qr/README.md from qr.json (make_qr.py's record of the tracked codes)."""
    q = load(qr_json)
    assert sorted(q) == sorted(QR_PLACES), ('qr.json names', sorted(q))
    rows = ['| file | placed on | content | input | version | error | mode | mask |',
            '|---|---|---|---|---|---|---|---|']
    for name in sorted(q):
        m = q[name]
        place, content = QR_PLACES[name]
        src = os.path.basename(m['source'])
        inp = f"{V.n(m['input_bytes'])} B, sha256 `{V.t(m['input_sha256'])}`"
        inp += (f' (= {src})' if m['input_sha256'] == m['source_sha256'] else
                f", from {src} sha256 `{V.t(m['source_sha256'])}`")
        rows.append(f"| `{name}.pbm` | {place} | {content} | {inp} | {V.n(m['version'])} "
                    f"({V.n(m['modules'])} x {V.n(m['modules'])}) | {V.t(m['error'])} | {V.t(m['mode'])} | "
                    f"{V.n(m['mask'])} |")
    return rows


def generate(R, name):
    """-> (the section's text between the markers, its Values).  R is None for a TREE_SECTIONS name."""
    V = Values()
    if name in TREE_SECTIONS:
        lead_line = (f'Current values (generated by bootstrap/run_sections.py from '
                     f'{os.path.relpath(QR_JSON, BOOT)}; not edited by hand):')
        return '\n'.join([lead_line, ''] + sec_qr(V) + ['']), V
    lines = GEN[name](R, V)
    return '\n'.join([lead(R), ''] + lines + ['']), V


# ---------------------------------------------------------------- the READMEs

def blocks(text):
    """{name: (start, end)} of the text between each marker pair (start after the open line's newline,
    end at the close line's start)."""
    out = {}
    lines = text.split('\n')
    pos, i = 0, 0
    offs = []
    for ln in lines:
        offs.append(pos)
        pos += len(ln) + 1
    while i < len(lines):
        m = OPEN_RE.match(lines[i])
        if m:
            name = m.group(1)
            j = next((k for k in range(i + 1, len(lines)) if lines[k] == CLOSE), None)
            assert j is not None, (name, 'no closing marker')
            assert not any(OPEN_RE.match(lines[k]) for k in range(i + 1, j)), (name, 'nested marker')
            assert name not in out, (name, 'twice in one file')
            out[name] = (offs[i + 1], offs[j])
            i = j
        i += 1
    return out


def replace(text, name, body):
    """text with the block NAME's content replaced by body (body ends with a newline)."""
    b = blocks(text)
    assert name in b, (name, 'no such block')
    s, e = b[name]
    return text[:s] + body + text[e:]


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--print', metavar='DIR', dest='print_set',
                   help='the print set (rebuild_v2.py OUT), default build/print/current when it exists')
    g = p.add_mutually_exclusive_group()
    g.add_argument('--check', action='store_true', help='exit 1 when a section differs (the default)')
    g.add_argument('--write', action='store_true', help='rewrite the sections that differ')
    g.add_argument('--show', metavar='NAME', choices=sorted(SECTIONS), help="print one section's lines")
    g.add_argument('--crosscheck', action='store_true',
                   help="every generated value against the hand-written paragraph after the block")
    p.add_argument('--root', metavar='DIR', default=BOOT,
                   help='the bootstrap/ folder whose READMEs are checked or written, default %(default)s')
    p.add_argument('--section', metavar='NAME', action='append', choices=sorted(SECTIONS),
                   help='only this section (given once or more; default every one); since 2026-11-09')
    return p


def print_dir(a):
    d = a.print_set or (paths.PRINT_CURRENT if os.path.isdir(paths.PRINT_CURRENT) else None)
    if not d:
        raise SystemExit('run_sections: no print set: build/print/current does not exist; name one with --print DIR')
    return d


def crosscheck(text, name, V):
    """The values of V not spelled in text after the block NAME, up to its UNTIL line."""
    _, until = SECTIONS[name]
    e = blocks(text)[name][1]
    rest = text[e:].split('\n')[1:]
    end = next((i for i, ln in enumerate(rest) if re.match(until, ln)), len(rest))
    region = re.sub(r'\s+', ' ', '\n'.join(rest[:end]))
    return [s for s, alts in V.seen if not any(a in region for a in alts)]


def main(argv=None):
    a = cli.parse(flags(), argv)
    wanted = [a.show] if a.show else (a.section or list(SECTIONS))
    R = Records(print_dir(a)) if any(n not in TREE_SECTIONS for n in wanted) else None
    if a.show:
        print(generate(R, a.show)[0], end='')
        return 0
    by_file = {}
    for name, (f, _) in SECTIONS.items():
        if name in wanted:
            by_file.setdefault(f, []).append(name)
    differ, bad = [], 0
    for f, names in by_file.items():
        p = os.path.join(a.root, f)
        text = open(p).read()
        have = blocks(text)
        new = text
        for name in names:
            if name not in have:
                print(f'{f}: no block {name}')
                bad = 1
                continue
            body, V = generate(R, name)
            if a.crosscheck:
                missing = crosscheck(text, name, V)
                print(f'{name} ({f}): {len(V.seen)} values, {len(V.seen) - len(missing)} found in the paragraph'
                      + (', not found: ' + '; '.join(missing) if missing else ''))
                bad |= bool(missing)
                continue
            s, e = have[name]
            if text[s:e] != body:
                differ.append(f'{f}: {name}')
                new = replace(new, name, body)
        if a.write and new != text:
            with open(p, 'w') as fh:
                fh.write(new)
    if a.crosscheck:
        return bad
    for d in differ:
        print(('written ' if a.write else 'differs ') + d)
    if not differ and not bad:
        print(f'run_sections: {len(wanted)} sections current'
              + (f' against {paths.rel(R.out)}' if R else f' against {os.path.relpath(QR_JSON, BOOT)}'))
    return bad or (0 if a.write or not differ else 1)


if __name__ == '__main__':
    sys.exit(main())
