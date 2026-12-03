"""make_typed.py v4 -- stage 1 of the bootstrap (bootstrap/stage1/, ruling 43
of 2026-10-21; v3 = bootstrap/loader/make_typed.py, the print of record).

What changed against v3 (the rest -- the fixed point on C, the base-32
data lines with their Horner checks, the proofs -- is v3's):
  - the typed program comes from template.py (one source, roles for
    names), with the rewrite candidates and the letter map that search.py
    chose and froze in frozen_<case>.json (items 10 and 11; without that
    file the template's base spelling and today's letters, with a warning;
    since 2026-11-08 only with --allow-base, refused otherwise, below);
  - item 2: a.py writes b.py (v3: r.py); the reader it carries is the e2e
    copy of r2reader/reader_lite_v1.py with its two file literals following
    the stage names (ruling 34): it reads its primer from 'b.py' (was
    'r.py') and writes 'c.py' (was 'b.py').  The copy lives in
    build/stage1/reader_e2e.py; r2reader/reader_lite_v1.py is not touched;
  - item 3 (until 2026-11-06): k and the alphabet line above d, the b.py
    slice a[D:E] starting with them; since the owner's ruling of 2026-11-06
    night d is first and the slice is a[:E], d alone (below);
  - item 4: the baked constants (the reader's bytes, its check code, the loop
    bound, the slice) by the fixed point, as in v3;
  - the reader's token (bootstrap/STAGE3-REVAMP-2026-11-03.md card 5.3,
    2026-11-03): S2, the slice bound of b.py's own
    text that b.py writes in front of c.py (everything before b.py's
    top-level code: a.py's slice a[:E], d alone, plus the reader's definitions
    and data lists, up to the first top-level statement after its last
    def).  S2 is computed per tuple of the frontier, since a.py's default
    tuple is spelled inside the slice; the slice is checked to end at a line
    start, to compile and to define d (until 2026-11-06 also b, the
    reader's CRC-32: the residue reader has none, and c.py carries its
    own; bootstrap/STAGE2-REVAMP-2026-11-05.md, step B).  The B2 token and
    b.py's check of c.py's CRC went (ruled 2026-11-03: the sheets' CRCs
    carry the integrity);
  - the zero-state decoder (card 5.4, 2026-11-03), in the flat form ruled
    2026-11-06: d(y,r,o=(...)) loops over bits and stops when the state is
    zero at a byte boundary, so it takes no count: a.py's call d(i,c), bound
    to the reader by the walrus in the assert, and the reader's
    d(x,primer) carry none, the reader's length (@N@) and c.py's (N2) are
    not baked, and the units compare against the text less its trailing
    zero bytes, the one limit of that decoder;
  - the order tuple o a parameter of d with a default (kept so by the
    owner, 2026-11-06 evening); the default is chosen PER RUN over
    template.FRONTIER by the typed total (a.py characters + data glyphs + 4
    per line, newlines not counted), among the tuples whose R2 payload (cm2
    of the bundle, stage 3's c.py, primed with this run's b.py, the reader
    decoding it with the default) the printer prints: r2/gen.py's
    gate_payload (R2-FORMAT v2, 2026-11-06: two pages always, at most 300
    blocks needed, the structured payloads and P = 0 refused) on at most
    R2_PAGES_BOUND = 2 pages (3 until v2, whose fixed two pages it no
    longer filters); a tuple whose a.py has no fixed point of the loop
    bound (C lines code to C+1 and C+1 to C) is recorded as such and not
    chosen (2026-10-23);
  - item 8 (explored): --case lower|upper -- the alphabet constant, and so the
    data glyphs and the check glyphs, in that case; nothing else changes;
  - the text the owner ruled on 2026-11-06 night (template.py's docstring,
    bootstrap/STAGE1-REVAMP-2026-11-06.md): d first, so a.py's slice is
    a[:E], from the start to the end of d, and b.py starts with d; the
    self-dump counts with the data counter and ends with the whole file's
    code, numbered L+1 and seeded with it, the last entry of codes.txt, so
    the data lines are numbered from L+2 and their checks seeded with those
    numbers; the input loop's check folded into the line's truth; the
    reader bound by the walrus in the assert.  The audit binds the order
    (line 1 is def d(, the slice binds d alone, k and the alphabet line
    below it, the last line writes a[:E]); the known answer's b.py has d
    and nothing else of a.py, so it calls d alone.  The frozen spellings of
    2026-10-23 name candidates and roles of the old template: when
    frozen_<case>.json does not apply, the base spelling and the base
    letters are built, with a warning, until search.py freezes anew.
    Since 2026-11-08 (card 6 of PIPELINE-REVIEW-2026-11-08.md, finding S1)
    that fallback, absent or stale, is refused (exit 1, the reason on
    stderr) unless --allow-base is given: it gave an a.py some 30 to 50
    characters longer with every proof passing and exit 0.
Proofs, every run: (1) units -- the typed d against the long form's d, the
reference typed/cm2_dec.py (the long tuple, the KAT vectors of
typed/kat_v2.json passed as o: the bit history keys the same counters as
the byte history did, so the vectors of record still hold) and the encoder
typed/cm2_enc.py at the chosen tuple, a DeprecationWarning an error (`~` on
a bool); the typed k against the long form's k and the formula; the
linear census; (2) whole program -- a known-answer reader packed with its
own fixed point, the typed a.py and the long form (readable.py, beside it in
the same directory, reading the same a.py) run on the same keystrokes:
the same screen, the same b.py (= the slice + the known answer), which runs
and prints the answer (d's alone: the slice is d); the screen is every
listing line's code, then the whole file's, then the prompts from L+2; a
wrong reader code (its data packed against its own text: a.py is its own
primer) fires the assert in both, no
b.py.  The files are built twice and compared byte for byte.
Output: build/stage1/<case>/ a.py, data.txt, codes.txt, b.py, readable.py,
build.json (every constant, the frontier, the search record; since
2026-11-08 files_sha256, the sha256 of the six other files as written, which
bootstrap/paths.fresh checks in every tool that reads the build; and inputs,
the path and sha256 of template.py, the reader, the frozen file and the
bundle), sizes.txt; since 2026-11-08 (card 12) also build.prov.json beside
build.json (bootstrap/prov.py: this script and its argv, the environment,
the inputs with their sha256, HEAD and the dirty flag, the proofs passed,
the order tuple's and the spelling's rules), written after it.
The inputs (since 2026-11-08, card 16 of PIPELINE-REVIEW-2026-11-08.md,
finding I2): one stage1/inputs.Inputs (template, reader, bundle, the frozen
file, the build directory, each path with its sha256), made by main() from
the flags or given by the caller (chain_v2.py make calls make(), search.py
and joint.py pass theirs to the_reader, load_spec and input_shas); the
module globals BUNDLE, BUILD, READER_SRC and READER_COPY, which
chain_v2.py, search_v2.py (in the attic since 2026-11-09) and
run_search_cv.py patched before (a missed one
fell back silently to the tree's file), are gone, and an assignment to one
is refused.
Usage: python make_typed.py --case lower|upper [--frozen PATH] [--out DIR] [--build DIR] [--allow-base]
                            [--bundle PATH] [--reader PATH]
(--build: the build directory in place of build/stage1/, the reader copy included;
--allow-base, 2026-11-08: the base spelling when the frozen file is absent or does not apply;
--bundle and --reader, 2026-11-08: the R2 content in place of stage3/c.py and the reader's
source in place of r2reader/reader_lite_v1.py)
"""
import ast
import hashlib
import io
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import tokenize
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'typed'))
sys.path.insert(0, os.path.join(ROOT, 'r2'))
sys.path.insert(0, ROOT)
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import paths  # noqa: E402  (bootstrap/paths.py, 2026-11-08: the build folders, BUILD_FILES)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: build.prov.json beside build.json)
import cm2_enc  # noqa: E402
import template as T  # noqa: E402
import gen_readable  # noqa: E402
import inputs as I  # noqa: E402  (stage1/inputs.py, 2026-11-08: the Inputs, passed explicitly)

DEC = os.path.join(ROOT, 'typed', 'cm2_dec.py')
KATS = os.path.join(ROOT, 'typed', 'kat_v2.json')
# The reader's source (r2reader/reader_lite_v1.py), the build directory (build/stage1/ run alone,
# paths.MAKE_TYPED), the reader copy in it and the R2 content (stage 3's c.py; build/bundle/b.py, the
# default until 2026-11-06, is no longer written by the chain) were module globals until 2026-11-08,
# READER_SRC, BUILD, READER_COPY and BUNDLE, which callers patched; they are an inputs.Inputs since
# (card 16), main()'s from the flags, the tree's files by default (inputs.Inputs.tree).
RETIRED = ('BUNDLE', 'BUILD', 'READER_SRC', 'READER_COPY')
# The R2 page count (frozen at 3 on 2026-10-23, the control rebuild): R2-FORMAT v2 (2026-11-06)
# prints two pages always, so the bound is 2 and the frontier's gate is gen.gate_payload (frontier()).
R2_PAGES_BOUND = 2
PY = sys.executable
PAYLOAD = 60
CHECK = 4
MOD = 1 << 20
MAXLINE = 72
K = 1000003
SHARED_BEGIN = '#--- shared with the loader (not typed) ---'
SHARED_END = '#--- end shared ---'
# The e2e copy's two literals (ruling 34: the loader writes b.py, the reader c.py).
LITERALS = (("open('r.py','rb')", "open('b.py','rb')"), ("open('b.py','wb')", "open('c.py','wb')"))


# ---- the reader (v3's helpers, unchanged) -----------------------------------
def region(path, begin, end):
    s = open(path).read()
    if begin + '\n' not in s:
        return s
    return s.split(begin + '\n', 1)[1].split(end, 1)[0]


def drop_shared(s):
    lines = s.splitlines(keepends=True)
    out, inside = [], False
    for t in lines:
        bare = t.rstrip('\r\n')
        if bare == SHARED_BEGIN:
            assert not inside, 'nested shared region'
            inside = True
        elif bare == SHARED_END:
            assert inside, 'end of a shared region that never began'
            inside = False
        elif '#--- shared' in bare or '#--- end shared' in bare:
            raise AssertionError(f'shared-region marker that is not an exact line: {bare!r}')
        elif not inside:
            out.append(t)
    assert not inside, 'shared region never ends'
    return ''.join(out)


def put_token(s, name, value):
    toks = [t for t in tokenize.generate_tokens(io.StringIO(s).readline)
            if t.type == tokenize.NAME and t.string == name]
    if not toks:
        return s, 0
    lines = s.splitlines(keepends=True)
    for t in reversed(toks):
        (row, c0), (_, c1) = t.start, t.end
        lines[row - 1] = lines[row - 1][:c0] + str(value) + lines[row - 1][c1:]
    return ''.join(lines), len(toks)


def reader_copy(inp):
    """inp.reader_copy (BUILD/reader_e2e.py) = inp.reader (r2reader/reader_lite_v1.py)
    with the two file literals of ruling 34 (each must occur exactly once; a
    no-op where the reader already carries the new literal, since the
    2026-10-22 change set)."""
    s = open(inp.reader).read()
    for old, new in LITERALS:
        if s.count(new) == 1 and old not in s:
            continue
        assert s.count(old) == 1, ('literal not found once in the reader', old)
        s = s.replace(old, new)
    os.makedirs(inp.build, exist_ok=True)
    if not os.path.exists(inp.reader_copy) or open(inp.reader_copy).read() != s:
        open(inp.reader_copy, 'w').write(s)
    return inp.reader_copy


def reader_text(path):
    """The typed region; the S2 token is left for with_slice()."""
    s = drop_shared(region(path, '# BEGIN READER', '# END READER'))
    names = [t.string for t in tokenize.generate_tokens(io.StringIO(s).readline) if t.type == tokenize.NAME]
    assert 'B2' not in names and 'N2' not in names, 'a B2 or N2 token'
    return s


def the_reader(inp):
    """-> (the reader with its S2 token, the bundle's length, the bundle's sha256),
    of inp.reader and inp.bundle (the bundle was a default argument, patched,
    until 2026-11-08)."""
    b = open(inp.bundle, 'rb').read()
    return reader_text(reader_copy(inp)), len(b), hashlib.sha256(b).hexdigest()


def top_level_at(reader):
    """The offset in the reader's text of its top-level code: the first
    top-level statement after its last def (the definitions and the data
    lists before it are what b.py hands c.py)."""
    body = ast.parse(reader).body
    last = max(i for i, x in enumerate(body) if isinstance(x, ast.FunctionDef))
    assert last + 1 < len(body), 'the reader has no top-level code after its definitions'
    lines = reader.split('\n')
    return sum(len(t) + 1 for t in lines[:body[last + 1].lineno - 1])


def with_slice(reader, prefix_len):
    """The reader with S2 baked: prefix_len (a.py's slice, b.py's first bytes) +
    the offset of the reader's top-level code.  -> (reader, S2)."""
    s2 = prefix_len + top_level_at(reader)
    out, k = put_token(reader, 'S2', s2)
    assert k == 1, ('the reader has not one S2 token', k)
    assert top_level_at(out) == s2 - prefix_len, 'S2 moved the top-level code'
    return out, s2


def check_slice(bpy, s2):
    """b.py[:S2] is what b.py writes in front of c.py: it ends at a line end
    where the top-level code begins, compiles, and defines d (the modular
    block check took b(), the CRC-32, out of b.py: c.py carries its own)."""
    head = bpy[:s2]
    assert head.endswith(b'\n') and bpy[s2:s2 + 1] not in (b' ', b'\n'), 'S2 is not at a line start'
    ns = {}
    exec(compile(head, 'b.py[:S2]', 'exec'), ns)
    assert callable(ns.get('d')), 'the slice does not define d'


# ---- the check and the digits ----------------------------------------------
def check(n, t, alpha):
    """Horner (ruling 5 of 2026-10-19) over the characters of t (ASCII)."""
    for c in t:
        n = (n + ord(c)) * K % MOD
    return ''.join(alpha[n >> sh & 31] for sh in (15, 10, 5, 0))


def b32(x, alpha):
    out = []
    while x:
        out.append(alpha[x & 31])
        x >>= 5
    return ''.join(reversed(out))


def primer_of(prog):
    return prog.strip().encode()


# ---- the spec: the frozen search result --------------------------------------
class BaseRefused(SystemExit):
    """The frozen spelling is absent or does not apply, and the base fallback
    was not allowed (since 2026-11-08: card 6 of PIPELINE-REVIEW-2026-11-08.md,
    finding S1).  A SystemExit with the message: exit 1, the message on stderr."""


def load_spec(case, path, allow_base=False):
    """The frozen spelling of case (path: inputs.Inputs.frozen_of(case), the
    tree's stage1/frozen_<case>.json by default; required since 2026-11-08,
    card 16, when it defaulted to this file's folder).
    Absent, or not applying to the template (stale()): until 2026-11-08 the
    template's base spelling and its base letters with a warning, exit 0,
    an a.py some 30 to 50 characters longer with every proof passing; since
    then BaseRefused, unless allow_base (make_typed.py --allow-base), which
    keeps the old fallback and its warning.  spec['frozen_path'] is the file
    read (None when absent), whose sha256 build.json records under inputs."""
    assert path, 'load_spec: the frozen file is named by the caller (inputs.Inputs.frozen_of)'
    redo = f'run search.py --case {case} --freeze, or make_typed.py --allow-base for the base spelling'
    if not os.path.exists(path):
        if not allow_base:
            raise BaseRefused(f'make_typed: {os.path.relpath(path, ROOT)} absent: refused, the base '
                              f'spelling is not built without --allow-base ({redo})')
        print(f'WARNING: {os.path.relpath(path, ROOT)} absent: the template\'s base spelling '
              'and the letters of record (--allow-base; run search.py --case ' + case + ' --freeze)',
              file=sys.stderr)
        return dict(case=case, edits=[], letters=dict(T.BASE_LETTERS), frozen=None, frozen_path=None)
    s = json.load(open(path))
    assert s['case'] == case, (s['case'], case)
    why = stale(s)
    if why:
        if not allow_base:
            raise BaseRefused(f'make_typed: {os.path.relpath(path, ROOT)} does not apply to the template '
                              f'({why}): refused, the base spelling is not built without --allow-base ({redo})')
        print(f'WARNING: {os.path.relpath(path, ROOT)} does not apply to the template ({why}): '
              'the template\'s base spelling and its base letters, the frozen file set aside '
              f'(--allow-base; run search.py --case {case} --freeze)', file=sys.stderr)
        return dict(case=case, edits=[], letters=dict(T.BASE_LETTERS), frozen=None,
                    set_aside=os.path.relpath(path, ROOT), frozen_path=os.path.abspath(path))
    return dict(case=case, edits=s['edits'], letters=s['letters'], frozen=os.path.relpath(path, ROOT),
                search=s, frozen_path=os.path.abspath(path))


def input_shas(inp, spec):
    """build.json's inputs (since 2026-11-08, card 6 of
    PIPELINE-REVIEW-2026-11-08.md, finding R5): the path (relative to
    bootstrap/) and sha256 of each file the build read: template.py, the
    reader (inp.reader, of which reader_e2e.py is the copy), the frozen file
    (None when absent, built with --allow-base) and the bundle.  Since
    2026-11-08 (card 16) inp's own record (inputs.Inputs.record, the sha256
    taken when the Inputs were made), the module globals as patched before;
    the frozen file is the one load_spec read, which must be inp's."""
    inp.check_template(T)
    fp = spec.get('frozen_path')
    assert fp is None or fp == inp.frozen_of(spec['case']), ('the spelling read is not the Inputs\'', fp)
    return inp.record(spec['case'])


def spelling_inputs(inp):
    """A frozen file's inputs (since 2026-11-08, card 6): input_shas without
    the frozen file itself (template.py, the reader, the bundle), which
    search.py --freeze and joint.py's proposal write beside the spelling."""
    inp.check_template(T)
    return inp.record()


def stale(s):
    """Why a frozen spelling does not apply to today's template, or None:
    an edit the candidates no longer hold or that no longer applies, a
    letter map whose roles are not the template's, or one the template's
    scopes refuse (the template of 2026-11-06 replaced that of 10-23)."""
    unknown = [e for e in s['edits'] if e not in T.CAND]
    if unknown:
        return 'candidates gone: ' + ', '.join(unknown)
    try:
        text = T.apply_edits(s['edits'])
    except AssertionError as e:
        return str(e)
    if set(s['letters']) != set(T.ROLES):
        gone, new = sorted(set(s['letters']) - set(T.ROLES)), sorted(set(T.ROLES) - set(s['letters']))
        return f'roles gone {gone}, roles new {new}'
    if not T.valid_letters(text, s['letters']):
        return 'the letter map is invalid on the template'
    return None


def builder(spec, orders):
    """-> build(N, C, R) -> (program, first data line number, slice)."""
    text = T.typed_text(spec['edits'], spec['letters'], spec['case'], orders)
    first = T.first_data_line(T.apply_edits(spec['edits']))

    def build(N, C, R):
        prog, s0, s1 = T.bake(text, N, first + C, R)
        return prog, first, (s0, s1)
    return build


class NoFixedPoint(AssertionError):
    """pack() found no C within one of the estimate whose a.py codes the reader
    into exactly C data lines (the line count flips with the loop bound)."""


def pack(reader, build, alpha, orders):
    """Fixed point of C (data lines), which sits inside the primer as the loop
    bound (v3).  -> dict(prog, C, data lines, x, first, slice); NoFixedPoint
    when there is none (C lines -> C+1 lines and C+1 -> C, measured
    2026-10-23 at (0,...,8,12) on the 24,163 B c.py)."""
    raw = reader.encode()
    N, R = len(raw), check(0, reader, alpha)

    def attempt(C):
        prog, first, sl = build(N, C, R)
        x = cm2_enc.encode_int(raw, primer_of(prog), orders)
        s = b32(x, alpha)
        lines = [s[i:i + PAYLOAD] for i in range(0, len(s), PAYLOAD)]
        if len(lines) != C:
            return None, len(lines)
        dl = [t + check(n, t, alpha) for n, t in enumerate(lines, first)]
        return dict(prog=prog, C=C, dl=dl, x=x, first=first, slice=sl, N=N, R=R), len(lines)

    _, c0 = attempt(1)
    best = None
    for C in range(max(1, c0 - 1), c0 + 2):
        got, _ = attempt(C)
        if got and (best is None or cost(got) < cost(best)):
            best = got
    if not best:
        raise NoFixedPoint('no C fixed point near the estimate')
    return best


def chars(prog):
    return sum(map(len, prog.strip().split('\n')))


def cost(p):
    """The typed total: a.py characters + data characters (newlines not counted)."""
    return chars(p['prog']) + sum(map(len, p['dl']))


# ---- the subset audit ---------------------------------------------------------
def module_bindings(src):
    out, todo = set(), list(ast.parse(src).body)
    while todo:
        x = todo.pop()
        if isinstance(x, ast.FunctionDef):
            out.add(x.name)
            continue
        if isinstance(x, (ast.Lambda,) + T.COMPS):
            continue
        if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store):
            out.add(x.id)
        todo.extend(ast.iter_child_nodes(x))
    return out


def slice_end(lines):
    """The end of d, a.py's slice a[:E]: the offset of the first unindented
    line after line 1 (template.bake's rule)."""
    m = next(i for i, s in enumerate(lines) if i > 0 and not s.startswith(' '))
    return sum(len(s) + 1 for s in lines[:m])


# The builtins and the attributes a typed program may reach (the audit, 2026-11-06): the
# template's and its candidates' own, and range; anything else (getattr, globals,
# __import__, a dunder attribute) is refused.
BUILTINS = frozenset(('open', 'input', 'print', 'len', 'sum', 'min', 'enumerate', 'range'))
ATTRIBUTES = frozenset(('read', 'strip', 'encode', 'splitlines', 'replace', 'join', 'find', 'index',
                        'setdefault', 'to_bytes', 'write'))


def unbound_loads(src):
    """The names a program loads that no scope on the way out binds and that
    are not in BUILTINS.  A scope binds its parameters, its stored names
    (assignments, for targets, the walrus) and its defs; a comprehension
    binds its targets, and a walrus inside it binds in the function or
    module around it; a def's defaults and a comprehension's first iterable
    are read in the scope around them."""
    scopes = (ast.FunctionDef, ast.Lambda) + T.COMPS

    def bound_in(node):
        b = set()
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            g = node.args
            b |= {x.arg for x in g.posonlyargs + g.args + g.kwonlyargs}
            b |= {x.arg for x in (g.vararg, g.kwarg) if x}
        if isinstance(node, T.COMPS):
            for g in node.generators:
                b |= {n.id for n in ast.walk(g.target) if isinstance(n, ast.Name)}

        def walk(n, in_comp):
            for c in ast.iter_child_nodes(n):
                if isinstance(c, ast.FunctionDef):
                    b.add(c.name)
                elif isinstance(c, ast.Lambda):
                    pass
                elif isinstance(c, T.COMPS):
                    if not isinstance(node, T.COMPS):
                        walk(c, True)                     # a walrus in it binds here
                elif isinstance(c, ast.NamedExpr) and isinstance(c.target, ast.Name):
                    b.add(c.target.id)
                    walk(c, in_comp)
                elif not in_comp and isinstance(c, ast.Name) and isinstance(c.ctx, ast.Store):
                    b.add(c.id)
                else:
                    walk(c, in_comp)
        walk(node, False)
        return b

    bad = set()

    def visit(node, chain):
        here = chain + [bound_in(node)]
        outer = []
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            outer = node.args.defaults + [x for x in node.args.kw_defaults if x]
        elif isinstance(node, T.COMPS):
            outer = [node.generators[0].iter]
        for x in outer:
            check(x, chain)
        skip = {id(x) for x in outer}
        for c in ast.iter_child_nodes(node):
            if id(c) not in skip and not isinstance(c, ast.arguments):
                check(c, here)

    def check(n, chain):
        if isinstance(n, scopes):
            visit(n, chain)
            return
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if n.id not in BUILTINS and not any(n.id in b for b in chain):
                bad.add(n.id)
        for c in ast.iter_child_nodes(n):
            check(c, chain)

    tree = ast.parse(src)
    visit(tree, [])
    return sorted(bad)


def audit(a, spec):
    """The typed-subset rules (rulings 5, 7, 8, 9, 11 of 2026-10-19; the layout
    rulings of 2026-10-20; ruling 43): integers only, no imports, no floats,
    no '/', builtins only (since 2026-11-06 checked: every name loaded is
    bound in a.py or one of BUILTINS, every attribute one of ATTRIBUTES);
    capitals only inside the alphabet literal."""
    alpha = T.ALPHABETS[spec['case']]
    tree = ast.parse(a)
    bad = []
    for name in unbound_loads(a):
        bad.append(f'the name {name} is neither bound in a.py nor an allowed builtin')
    for x in ast.walk(tree):
        if isinstance(x, ast.Attribute) and x.attr not in ATTRIBUTES:
            bad.append(f'the attribute .{x.attr} is not an allowed method')
    for x in ast.walk(tree):
        if isinstance(x, (ast.Import, ast.ImportFrom)):
            bad.append('import')
        if isinstance(x, ast.Constant) and isinstance(x.value, (float, complex)):
            bad.append('float literal')
        if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Div):
            bad.append('true division')
        if isinstance(x, ast.Name) and x.id in ('exec', 'eval', 'compile'):
            bad.append(x.id)
        if isinstance(x, ast.Name) and x.id == 'l':
            bad.append('identifier l')
    codes = [m for m in re.findall(r"'([^']{4})'", a.split('\n')[-2]) if set(m) <= set(alpha)]
    rest = a.replace(f"'{alpha}'", '')
    for c in codes[:1]:                  # the reader's check code, in the alphabet's case
        rest = rest.replace(f"'{c}'", '')
    if any(c.isupper() for c in rest):
        bad.append('capital letter outside the alphabet literal and the reader code')
    if '\\' in a or '"' in a or '\t' in a:
        bad.append('backslash, double quote or tab')
    calls = [x.func.id for x in ast.walk(tree)
             if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)]
    if calls.count('print') != 1:
        bad.append('a print beside the self-dump')
    lines = a.split('\n')
    if not (lines[-2].startswith('assert') and lines[-1].startswith("open('b.py','wb').write(")):
        bad.append('program does not end with the assert and the write of b.py')
    # d first, the slice d alone (the owner's ruling of 2026-11-06): b.py receives d and nothing else
    L = spec['letters']
    if not lines[0].startswith(f'def {L["Dec"]}('):
        bad.append('line 1 is not def d(')
    end = slice_end(lines)
    if module_bindings(a[:end]) != {L['Dec']}:
        bad.append(f'the slice binds {sorted(module_bindings(a[:end]))}, not d alone')
    dump = next((i for i, t in enumerate(lines) if i > 0 and t.startswith('for')), len(lines))
    head = '\n'.join(lines[a[:end].count('\n'):dump])         # below d, above the self-dump
    if module_bindings(head) != {L['Prog'], L['Num'], L['Alpha'], L['Line'], L['Check']}:
        bad.append(f'the head below d binds {sorted(module_bindings(head))}, not the program,'
                   ' the alphabet line and k')
    if f'def {L["Check"]}(' not in head or f"'{alpha}'" not in head:
        bad.append('k or the alphabet line is not below d, above the self-dump')
    if f'[:{end}]' not in lines[-1]:
        bad.append(f'the b.py slice is not a[:{end}]')
    for tok in tokenize.generate_tokens(io.StringIO(a).readline):
        if tok.type == tokenize.NUMBER and not tok.string.isdigit():
            bad.append(f'non-plain numeric literal {tok.string}')
        if tok.type == tokenize.OP and tok.string in ('/', '/='):
            bad.append('/')
    for i, t in enumerate(lines, 1):
        if len(t) > MAXLINE:
            bad.append(f'line {i} longer than {MAXLINE}')
        if t != t.rstrip():
            bad.append(f'trailing space on line {i}')
        for mt in re.finditer('l', t):
            j = mt.start()
            if not (j > 0 and t[j - 1].isalpha() or j + 1 < len(t) and t[j + 1].isalpha()):
                bad.append(f'lone l on line {i}')
    return bad


def self_dump(prog, alpha):
    """What a.py prints first, and what codes.txt lists: every line's number
    and check code, then the whole file's code under the number after the
    last line (seeded by it; the owner's ruling of 2026-11-06)."""
    al = prog.split('\n')
    return ([f'{i} {check(i, t, alpha)}' for i, t in enumerate(al, 1)]
            + [f'{len(al) + 1} {check(len(al) + 1, prog, alpha)}'])


# ---- proofs -------------------------------------------------------------------
def defs(src):
    """The module-level functions and constant assignments of a program."""
    def const(v):
        return isinstance(v, ast.Constant) or (
            isinstance(v, ast.Tuple) and all(isinstance(e, ast.Constant) for e in v.elts))
    tree = ast.parse(src)
    keep = [x for x in tree.body if isinstance(x, ast.FunctionDef) or (
        isinstance(x, ast.Assign) and const(x.value))]
    ns = {}
    exec(compile(ast.Module(keep, []), '<defs>', 'exec'), ns)
    return ns


def linear_census(maxlen=MAXLINE):
    """v3's census: Horner mod 2**20 passes no single substitution, wrong line
    number or ASCII transposition up to maxlen glyphs."""
    P = [pow(K, x, MOD) for x in range(maxlen + 1)]
    single = sum(dl * P[x] % MOD == 0 for dl in range(1, 256) for x in range(maxlen + 1))
    swaps = sum(dl * (P[x1] - P[x2]) % MOD == 0 for dl in range(1, 128)
                for x1 in range(1, maxlen + 1) for x2 in range(x1 + 1, maxlen + 1))
    return single, swaps, 255 * (maxlen + 1) + 127 * maxlen * (maxlen - 1) // 2


def kat_vectors():
    kat = json.load(open(KATS))
    assert tuple(kat['orders']) == T.LONG_TUPLE
    return [(int(v['x'], 16), v['n'], bytes.fromhex(v['primer']), bytes.fromhex(v['data']))
            for v in kat['vectors']]


def prove_units(typed_src, long_src, spec, orders):
    with warnings.catch_warnings():
        warnings.simplefilter('error', DeprecationWarning)      # `~` on a bool, removed in 3.16
        return _prove_units(typed_src, long_src, spec, orders)


def _prove_units(typed_src, long_src, spec, orders):
    L, alpha = spec['letters'], T.ALPHABETS[spec['case']]
    ty, lf = defs(typed_src), defs(long_src)
    td, tk = ty[L['Dec']], ty[L['Check']]
    ld, lk = lf[T.LONG_NAMES['Dec']], lf[T.LONG_NAMES['Check']]
    ref = {}
    exec(region(DEC, '# BEGIN DECODER', '# END DECODER'), ref)
    rng = random.Random(20261021)
    for trial in range(30):
        n = rng.randrange(0, 500)
        data = bytes(rng.choice(b'abcdefgh \n()=:01') if trial % 2 else rng.randrange(256)
                     for _ in range(n))
        if trial % 5 == 4:
            data += bytes(rng.randrange(1, 4))               # trailing zeros: the decoder's one limit
        want = data.rstrip(b'\0')
        pr = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 300)))
        for o in (orders, T.LONG_TUPLE):
            x = cm2_enc.encode_int(data, pr, o)
            got = [td(x, pr, o), ld(x, pr, o)]
            if o == orders:
                got += [td(x, pr), ld(x, pr)]                # the default
            if o == T.LONG_TUPLE:
                got.append(ref['decode'](x, pr))
            assert all(g == want for g in got), ('decoders differ', trial, o)
    for x, n, pr, data in kat_vectors():
        assert td(x, pr, T.LONG_TUPLE) == ld(x, pr, T.LONG_TUPLE) == data and len(data) == n, 'KAT'
    for trial in range(3000):
        n = rng.randrange(0, MOD)
        t = ''.join(chr(rng.randrange(32, 127)) for _ in range(rng.randrange(0, 80)))
        want = n
        for c in t:
            want = (want + ord(c)) * 1000003 % 1048576
        want = alpha[want >> 15] + alpha[want >> 10 & 31] + alpha[want >> 5 & 31] + alpha[want & 31]
        b = t.encode()
        assert tk(n, b) == lk(n, b) == check(n, t, alpha) == want, ('checks differ', n, t)
    single, swaps, tried = linear_census()
    assert single == 0 and swaps == 0
    assert ty[L['Alpha']] == lf[T.LONG_NAMES['Alpha']] == alpha and len(set(alpha)) == 32
    assert not set(alpha.lower()) & set('ilou')
    return tried


def run_in(cwd, name, stdin_lines, timeout=900):
    p = subprocess.run([PY, name], input='\n'.join(stdin_lines) + '\n', capture_output=True,
                       text=True, cwd=cwd, timeout=timeout)
    bp = os.path.join(cwd, 'b.py')
    out = open(bp, 'rb').read() if os.path.exists(bp) else None
    if out is not None:
        os.remove(bp)
    return p, out


def grouped(t):
    p = t[:-CHECK]
    return ' '.join(p[i:i + 5] for i in range(0, len(p), 5)) + ' ' + t[-CHECK:]


def kat_stream(dl, first, alpha):
    """v3's known-answer keystrokes: line 1 doubled, a typo on line 2 then the
    right line, line 3 typed with its group spaces, the rest plain with a
    trailing space on the last."""
    assert len(dl) >= 4
    s, t = alpha[25], alpha[26]                     # 's' / 't' in the case of the print
    bad = dl[1][:5] + (s if dl[1][5] != s else t) + dl[1][6:]
    lines = [dl[0], dl[0], bad, dl[1], grouped(dl[2])] + dl[3:-1] + [dl[-1] + ' ']
    prompts = [first, first + 1, first + 1, first + 1, first + 2] + list(
        range(first + 3, first + len(dl)))
    return lines, ''.join(f'[{p}]' for p in prompts)


KAT_PADS = 8        # prove_program tries 6 to 13 comment lines until the known answer packs


def known_answer(spec, orders, pad=6):
    """A reader that prints a known answer through b.py's d: at the default
    tuple and at the long one passed as the parameter.  Since 2026-11-06
    b.py's slice is d alone, so d is all of a.py the answer may call (it
    called k and the alphabet before).  pad lines of random glyphs as
    comments, six as of record, give it data lines enough for kat_stream;
    prove_program asks for more when the six-line text does not pack."""
    alpha = T.ALPHABETS[spec['case']]
    x = cm2_enc.encode_int(b'hello, finder', b'primer', orders)
    y = cm2_enc.encode_int(b'long tuple', b'primer', T.LONG_TUPLE)
    rng = random.Random(42)
    kat = (f"print('known answer',6*7,"
           f"d({x},b'primer'),d({y},b'primer',{str(T.LONG_TUPLE).replace(' ', '')}))\n"
           + ''.join('# ' + ''.join(rng.choice(alpha) for _ in range(66)) + '\n'
                     for _ in range(pad)))
    want = "known answer 42 b'hello, finder' b'long tuple'\n"
    return kat, want


def prove_program(spec, orders):
    """The typed a.py and the long form on the same keystrokes, in one
    directory (the long form reads the a.py beside it): the same screen, the
    same b.py; b.py runs; a wrong reader code stops both before b.py."""
    alpha = T.ALPHABETS[spec['case']]
    # The known answer is a proof text of our own making, six comment lines of
    # padding as of record.  Under some spellings its line count has no fixed
    # point (pack's NoFixedPoint, the flip of 2026-10-23), which says nothing
    # about the spelling: one more padding line moves the count (2026-11-30,
    # met in the lower case under the 5557 rule).  The first pad that packs.
    for pad in range(6, 6 + KAT_PADS):
        kat, want = known_answer(spec, orders, pad)
        try:
            p = pack(kat, builder(spec, orders), alpha, orders)
            break
        except NoFixedPoint:
            continue
    else:
        raise NoFixedPoint(f'no known answer of 6 to {5 + KAT_PADS} comment lines has a C fixed point')
    prog, dl, first = p['prog'], p['dl'], p['first']
    long_src = gen_readable.readable(spec['edits'], spec['case'], orders, p['N'],
                                     first + p['C'], p['R'], *p['slice'])
    lines, prompts = kat_stream(dl, first, alpha)
    want_dump = '\n'.join(self_dump(prog, alpha)) + '\n'
    assert first == prog.count('\n') + 3, 'the data do not start at the line count + 2'
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, 'a.py'), 'w').write(prog + '\n')
        open(os.path.join(td, 'readable.py'), 'w').write(long_src)
        r1, b1 = run_in(td, 'a.py', lines)
        r2, b2 = run_in(td, 'readable.py', lines)
        for r in (r1, r2):
            assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stderr[-2000:])
        assert r1.stdout == r2.stdout == want_dump + prompts, 'screens differ'
        assert b1 == b2 == (prog[p['slice'][0]:p['slice'][1]] + kat).encode(), 'b.py differs'
        open(os.path.join(td, 'b.py'), 'wb').write(b1)
        r3 = subprocess.run([PY, 'b.py'], capture_output=True, text=True, cwd=td, timeout=120)
        assert r3.returncode == 0 and r3.stdout == want, (r3.stdout, r3.stderr)
        os.remove(os.path.join(td, 'b.py'))
        prog_w, long_w, lines_w = wrong_code(spec, orders, kat, p, alpha)
        open(os.path.join(td, 'a.py'), 'w').write(prog_w + '\n')
        open(os.path.join(td, 'readable.py'), 'w').write(long_w)
        for name in ('a.py', 'readable.py'):
            r, b = run_in(td, name, lines_w, timeout=120)
            assert r.returncode == 1 and 'AssertionError' in r.stderr and b is None, name
    return dict(kat_lines=len(dl), first=first)


def wrong_code(spec, orders, kat, p, alpha):
    """The known-answer program with a wrong reader code baked in and its data
    packed anew against that text, on the same C lines: it decodes the
    known answer exactly, whose code is not the one baked, so the assert
    must fire.  The data of the right text will not do: a.py is its own
    primer, so a changed code changes the model, and a mis-primed zero-state
    decode need not end (measured 2026-11-06: three of eleven candidate
    spellings ran past five minutes on the right text's data with 'zzzz'
    baked).  -> (a.py, readable.py, keystrokes)."""
    build = builder(spec, orders)
    for k in range(len(alpha)):
        wrong = alpha[k] * CHECK
        if wrong == p['R']:
            continue
        prog_w, first, sl = build(p['N'], p['C'], wrong)
        s = b32(cm2_enc.encode_int(kat.encode(), primer_of(prog_w), orders), alpha)
        lines = [s[i:i + PAYLOAD] for i in range(0, len(s), PAYLOAD)]
        if len(lines) == p['C']:
            break
    else:
        raise AssertionError('no wrong reader code packs into the C lines of the right one')
    dl = [t + check(n, t, alpha) for n, t in enumerate(lines, first)]
    long_w = gen_readable.readable(spec['edits'], spec['case'], orders, p['N'], first + p['C'],
                                   wrong, *sl)
    return prog_w, long_w, kat_stream(dl, first, alpha)[0]


# ---- the tuple, per run ------------------------------------------------------
def r2_payload(bundle_bytes, bpy, orders):
    return cm2_enc.encode(bundle_bytes, bpy, orders)


def frontier(spec, reader_tok, bundle_bytes, pages_max):
    """Every tuple of the frontier, packed (its reader with its own S2: a.py's
    slice holds the tuple); the R2 payload computed in order of the typed
    total, ties to fewer orders, until one passes the printer's gates
    (gen.gate_payload: count <= 300, structured shapes and P = 0 refused, each
    refusal's reason recorded) on at most pages_max pages (v2: always 2).  The
    tie decides a.py's tuple, a design input, not the print key (objective.py)."""
    import gen  # noqa: E402  (r2/gen.py: gate_payload, n_pages)
    alpha = T.ALPHABETS[spec['case']]
    rows = []
    for o in T.FRONTIER:
        build = builder(spec, o)
        s0, s1 = build(1, 1, 'xxxx')[2]           # the slice does not depend on N, C, R
        reader, s2 = with_slice(reader_tok, s1 - s0)
        try:
            p = pack(reader, build, alpha, o)
        except NoFixedPoint:
            rows.append(dict(orders=list(o), total=None, no_fixed_point=True, s2=s2))
            continue
        assert p['slice'] == (s0, s1)
        rows.append(dict(orders=list(o), total=cost(p), apy_chars=chars(p['prog']),
                         glyphs=len(b32(p['x'], alpha)), lines=p['C'], s2=s2, packed=p, reader=reader))
    chosen = None
    for r in sorted((r for r in rows if r['total'] is not None),
                    key=lambda r: (r['total'], len(r['orders']))):
        p = r['packed']
        bpy = (p['prog'][p['slice'][0]:p['slice'][1]] + r['reader']).encode()
        z = r2_payload(bundle_bytes, bpy, tuple(r['orders']))
        r['r2_bytes'], r['r2_pages'] = len(z), gen.n_pages(len(z))
        try:
            _, r['r2_blocks_needed'] = gen.gate_payload(z)
        except gen.PayloadRefused as e:
            r['r2_refused'] = dict(status=e.code, reason=str(e))
            continue
        if r['r2_pages'] <= pages_max:
            chosen = r
            break
    assert chosen, 'no tuple of the frontier passes the R2 printer\'s gates (gen.gate_payload)'
    return rows, chosen


# ---- the print ---------------------------------------------------------------
def build_print(spec, reader_tok, n2, bundle_sha, out, pages_max, bundle_bytes, inp):
    alpha = T.ALPHABETS[spec['case']]
    rows, ch = frontier(spec, reader_tok, bundle_bytes, pages_max)
    orders = tuple(ch['orders'])
    p, reader, s2 = ch['packed'], ch['reader'], ch['s2']
    prog, dl, first = p['prog'], p['dl'], p['first']
    bad = audit(prog, spec)
    assert not bad, bad
    al = prog.split('\n')
    s0, s1 = p['slice']
    bpy = (prog[s0:s1] + reader).encode()
    check_slice(bpy, s2)
    long_src = gen_readable.readable(spec['edits'], spec['case'], orders, p['N'], first + p['C'],
                                     p['R'], s0, s1)
    lc, dc = chars(prog), sum(map(len, dl))
    G = len(b32(p['x'], alpha))
    codes = self_dump(prog, alpha)                  # the listing's codes, the whole file's last
    counts = [
        f'a.py lines {len(al)} chars {lc} (newlines not counted), longest {max(map(len, al))}',
        f'data lines {p["C"]} (numbered {first}..{first + p["C"] - 1}) chars {dc} incl. checks, '
        f'no spaces (G {G} base-32 glyphs = x of {p["x"].bit_length()} bits; reader N {p["N"]} '
        f'bytes, S2 {s2}; orders {orders})',
        f'typed chars {lc + dc}',
        f'b.py {len(bpy)} bytes = d a[{s0}:{s1}] + reader {p["N"]}'
        f' (the primer of the R2 pages, written and read in binary); b.py[:{s2}] in front of c.py',
        f'R2 payload {ch["r2_bytes"]} B, {ch["r2_pages"]} pages, {ch["r2_blocks_needed"]} blocks needed '
        f'(gen.gate_payload passed)',
    ]
    rec = dict(case=spec['case'], alphabet=alpha, reader=os.path.relpath(inp.reader_copy, ROOT),
               reader_source=os.path.relpath(inp.reader, ROOT), reader_literals=LITERALS,
               bundle=os.path.relpath(inp.bundle, ROOT), bundle_bytes=len(bundle_bytes),
               bundle_sha256=bundle_sha, s2=s2, N=p['N'], C=p['C'], G=G,
               first_data_line=first, loop_bound=first + p['C'], reader_code=p['R'],
               slice=[s0, s1], orders=list(orders), apy_lines=len(al), apy_chars=lc,
               data_chars=dc, typed_total=lc + dc, x_bits=p['x'].bit_length(),
               bpy_bytes=len(bpy), r2_payload_bytes=ch['r2_bytes'], r2_pages=ch['r2_pages'],
               r2_pages_of_record=pages_max, r2_blocks_needed=ch['r2_blocks_needed'],
               frontier=[{k: v for k, v in r.items() if k not in ('packed', 'reader')} for r in rows],
               edits=spec['edits'], letters=spec['letters'], frozen=spec.get('frozen'),
               frozen_set_aside=spec.get('set_aside'),
               search=spec.get('search', {}).get('record'))
    rec['inputs'] = input_shas(inp, spec)          # since 2026-11-08 (card 6; card 16: inp's record)
    files = {
        'a.py': (prog + '\n').encode(),
        'data.txt': ('\n'.join(dl) + '\n').encode(),
        'codes.txt': ('\n'.join(codes + counts) + '\n').encode(),
        'b.py': bpy,
        'readable.py': long_src.encode(),
        'sizes.txt': ('\n'.join(counts) + '\n').encode(),
    }
    # since 2026-11-08 (card 5 of PIPELINE-REVIEW-2026-11-08.md): the sha256 of every file written beside build.json,
    # which bootstrap/paths.fresh checks in every consumer of the build
    assert tuple(files) == paths.BUILD_FILES, tuple(files)
    rec['files_sha256'] = {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}
    files['build.json'] = (json.dumps(rec, indent=1) + '\n').encode()
    return files, counts, rec, (prog, long_src, orders)


def write_prov(out, rec, tried, kp):
    """build.prov.json beside build.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from the values
    build.json carries: its inputs with the sha256 the build read, the
    proofs' code (cm2_dec.py, kat_v2.json), the checks this run passed (each
    an assert: a failed one ends the run before anything is written), the
    order tuple's and the spelling's rules."""
    ins = [prov.entry(os.path.join(ROOT, v['path']), v['sha256'], role=k)
           for k, v in rec['inputs'].items() if v is not None]
    ins += [prov.entry(DEC, role='the units\' reference decoder'), prov.entry(KATS, role='the KAT vectors')]
    checks = [prov.check('audit: line 1 def d(, the slice a[:E] binds d alone (audit)', True),
              prov.check('the slice of b.py ends at a line start, compiles and defines d (check_slice)', True,
                         f"S2 {rec['s2']}"),
              prov.check('R2 payload under gen.gate_payload (frontier)', True,
                         f"{rec['r2_payload_bytes']} B, {rec['r2_pages']} pages, {rec['r2_blocks_needed']} blocks"),
              prov.check('units, KATs and the known answer, typed and long form (prove_units, prove_program)', True,
                         f"data lines from {kp['first']}; census: 0 of {tried} single errors pass"),
              prov.check('a second build byte-identical', True)]
    decisions = [prov.decision('the order tuple', 'the smallest typed total over template.FRONTIER among the '
                               'tuples with a C fixed point whose R2 payload gen.gate_payload passes on at most '
                               f'R2_PAGES_BOUND = {R2_PAGES_BOUND} pages (frontier)', rec['orders']),
                 prov.decision('the spelling', 'the frozen file when it applies to the template (load_spec); the '
                               "template's base spelling only under --allow-base",
                               rec['frozen'] or 'template base' + (f" ({rec['frozen_set_aside']} set aside)"
                                                                    if rec.get('frozen_set_aside') else ''))]
    return prov.write(os.path.join(out, 'build.json'), os.path.abspath(__file__), ins, checks, decisions)


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--case', default='lower', help='lower or upper, default %(default)s')
    p.add_argument('--frozen', metavar='PATH', help='the spelling, default stage1/frozen_CASE.json')
    p.add_argument('--out', metavar='DIR', help='default BUILD/CASE')
    p.add_argument('--build', metavar='DIR', help='the build directory in place of build/stage1/, the reader '
                                                  'copy included')
    p.add_argument('--allow-base', action='store_true',
                   help='build the template\'s base spelling when the frozen file is absent or does not apply '
                        '(since 2026-11-08 refused without it, exit 1)')
    p.add_argument('--bundle', metavar='PATH', help='the R2 content, default stage3/c.py (2026-11-08)')
    p.add_argument('--reader', metavar='PATH', help='the reader\'s source, default r2reader/reader_lite_v1.py '
                                                   '(2026-11-08)')
    return p


def inputs_of(a):
    """The Inputs of make_typed.py's flags: the tree's files but for the
    ones given (--frozen for --case, --bundle, --reader), the build
    directory --build or build/stage1/."""
    return I.Inputs.tree(ROOT, build=a.build if a.build is not None else paths.MAKE_TYPED, bundle=a.bundle,
                         reader=a.reader, frozen={a.case: a.frozen})


def main(argv=None):
    a = cli.parse(flags(), argv)
    assert a.case in T.ALPHABETS
    make(inputs_of(a), a.case, a.out, a.allow_base)


def make(inp, case, out=None, allow_base=False):
    """The build of case from the Inputs inp into out (default
    inp.build/case): main()'s body until 2026-11-08, called by chain_v2.py
    make with its own Inputs since (card 16)."""
    assert case in T.ALPHABETS
    inp.check_template(T)
    spec = load_spec(case, inp.frozen_of(case), allow_base)
    out = out if out is not None else os.path.join(inp.build, case)
    os.makedirs(out, exist_ok=True)
    reader, n2, bundle_sha = the_reader(inp)
    bundle_bytes = open(inp.bundle, 'rb').read()
    pages_max = R2_PAGES_BOUND
    assert T.valid_letters(T.apply_edits(spec['edits']), spec['letters']), 'letter map invalid'
    files, counts, rec, (prog, long_src, orders) = build_print(
        spec, reader, n2, bundle_sha, out, pages_max, bundle_bytes, inp)
    tried = prove_units(prog, long_src, spec, orders)
    kp = prove_program(spec, orders)
    print(f'equivalence: units + KATs + known answer (typed and long form, one directory, data '
          f'lines from [{kp["first"]}]) PASS (census: 0 of {tried} single errors pass)')
    again, _, _, _ = build_print(spec, reader, n2, bundle_sha, out, pages_max, bundle_bytes, inp)
    assert again == files, 'regeneration is not byte-identical'
    for name, data in files.items():
        open(os.path.join(out, name), 'wb').write(data)
    write_prov(out, rec, tried, kp)                # since 2026-11-08 (card 12): build.prov.json, additive
    print(f'case {case}; spelling {spec.get("frozen") or "template base"}'
          + (f' ({spec["set_aside"]} set aside: it does not apply)' if spec.get('set_aside') else '')
          + f'; reader '
          f'{os.path.relpath(inp.reader_copy, ROOT)} (S2 {rec["s2"]})')
    print('frontier: ' + '; '.join(f"{tuple(r['orders'])} {r['total'] or 'no C fixed point'}" +
                                  (f" (R2 {r['r2_bytes']} B, refused, status {r['r2_refused']['status']})"
                                   if 'r2_refused' in r else
                                   f" (R2 {r['r2_bytes']} B {r['r2_pages']} p, {r['r2_blocks_needed']} blocks)"
                                   if 'r2_bytes' in r else '')
                                  for r in rec['frontier']))
    print('\n'.join(counts))
    print(f"orders {tuple(rec['orders'])}  N={rec['N']} C={rec['C']} G={rec['G']} reader code "
          f"{rec['reader_code']} slice a[{rec['slice'][0]}:{rec['slice'][1]}] -> {out}")


I.seal(__name__, RETIRED, 'pass an inputs.Inputs (card 16 of PIPELINE-REVIEW-2026-11-08.md)')

if __name__ == '__main__':
    main()
