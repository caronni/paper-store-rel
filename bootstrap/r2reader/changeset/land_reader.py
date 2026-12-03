#!/usr/bin/env python3
"""land_reader.py -- a b.py search winner landed in the reader's source of
record, r2reader/reader_template.py (card 5 of the landing plan in
bootstrap/STAGE1-REVAMP-2026-11-06.md: "its winner landed in
reader_template and regenerated").  The tracked form of the stage-2
session's untype() and permute() (build/stage2-revamp/landD2/land.py, a lab
bound to its own stack), working directly on TEMPLATE and ROLE_TABLE.

  python land_reader.py --winner DIR/best_typed.py [--search DIR/search.json]
      [--allow-permute] [--check] [--write [--keep] [--lanes ABSCD] [--chain BUILD]]
      [--r2reader R2DIR]

The winner is a typed region as run_search_cv.py writes it (best_typed.py:
the region between the READER markers without the shared block, S2 left as
the name S2); a whole reader file (candidate_reader.py) or a region with
the shared block is cut to that, its shared block required to be
TEMPLATE's.  The current typed text is rename(TEMPLATE, LETTERS), as
gen_reader_lite renders it.  The two are tokenized and must be the same
token stream up to
  - NAME spellings: a token that is a role in TEMPLATE may change its
    spelling, and from those changes each role gets its new letter; every
    other NAME (keywords, d, S2, builtins, methods, attributes) is kept;
  - line structure: NL, NEWLINE, INDENT, DEDENT and ';' (lines joined with
    ';' or after a ':', lines broken, implicit continuations moved, the
    spacing between tokens); TEMPLATE takes the winner's layout, in role
    names;
  - with --allow-permute, a reordering of the top-level statements under
    rewrites.top_moves' rule (only defs move; the other statements keep
    their order; a statement that reads a def comes after it); ROLE_TABLE's
    groups follow the new order.
The letters must be consistent: one letter per role; no role spelled d or
S2; within one scope two roles share a letter only if they shared it before
(a split of record kept; a split may be undone, none is made).  The new
template must then parse to the old one's ast (permuted), so a layout
change cannot move a statement into or out of a block; rename(new TEMPLATE,
new LETTERS) must be the winner byte for byte; and gen_reader_lite.verify
must pass on it (bindings, splits, long names, the reserved d, count_reader,
one S2).  With --search, search.json's 'names' (each module-level name of
the search's starting text -> its final spelling) must agree with the
module-level roles' old and new letters.

Rewrites that change tokens (the rewrite search's flip, comm, tperm, merge,
split, shift and aug steps) are out of scope for --winner: the tool refuses
them with a message naming the first differing token.  Such a winner lands
by replaying its steps on the template: --replay (since 2026-11-08, below;
until then a scratchpad replay.py with line:col labels on intermediate
texts, or by hand).

  python land_reader.py --replay DIR/steps.json [--replay-out CAND.PY] [--search DIR/search.json]
      [--write [--keep] [--lanes ABSCD] [--chain BUILD]] [--r2reader R2DIR]

--replay (card 18 of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding H2,
2026-11-08): the step log rw/run_search.py writes beside search.json
(rw/steplog.py: one rename move per rename phase, one rewrite move per
greedy step, each keyed by a token's text and its occurrence index on the
text it was applied to) is applied in order to the current typed text,
rename(TEMPLATE, LETTERS) without the shared block, and at the same time to
TEMPLATE in role names: a rename move re-letters the roles of the tokens it
renames (one letter per role, every occurrence of the role renamed), a
rewrite move replaces the template's span under the typed span it
changed, its names given the roles that spelled them in that span. A
top-level def move instead transports the matching whole role-name chunks:
the typed chunks must be byte-identical before and after their permutation,
and the move must obey top_moves' dependency rule. After
every move rename(new TEMPLATE, new LETTERS) must be the replayed text byte
for byte.  Refused when a move does not find its token or its span on the
text, when a name of a rewritten span is spelled by two roles of the span
or by none, and on the same letter and verify checks as --winner; when the
log's start is the current text, also when a move's result is not the
search's (after_sha256) or the candidate is not its candidate_reader.py
(candidate_sha256).  The candidate is the reader file gen_reader_lite
renders (R2DIR's) with its typed region replaced by the replayed text, as
run_search_cv.py's put_back writes it; --replay-out writes it.  Without
--write: the report and the candidate; --write lands it as for --winner.

Without --write: the report of what would change (roles re-lettered, lines
joined or broken, spacing, statements moved, the splits by letter) and
whether the regenerated region would match; exit 0 when it would land, 1
when refused.  --check: is the winner already landed (reader_lite_v1.py's
region is shared block + winner and the template renders that file)?  exit
0 or 1, nothing written.  --write: reader_template.py's TEMPLATE and
ROLE_TABLE rewritten in place (the rest of the file kept byte for byte;
LETTERS is ROLE_TABLE's), gen_reader_lite.py and gen_reader_long.py run,
reader_lite_v1.py's region required to be shared block + winner, then
test_reader_identity.py's lanes (--lanes, default ABSCD) on the chain build
--chain (default: the directory of search.json's primer when it holds a
build.json, else the test's own default).  Lane S's check that the chain
build is of the current reader cannot pass right after a land (the reader
text changed; chain_v2.py make is card 5's next step): it is reported STALE
and does not fail the land.  Any other failure restores reader_template.py,
reader_lite_v1.py and reader_long_v1.py as they were, unless --keep.
--r2reader names another copy of bootstrap/r2reader (a scratch tree).

reader_template.py's docstring and ROLE_TABLE's group headers name roles,
not letters (since 2026-11-08, card 19 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md), and test_reader_identity.py's
lane D looks its letters up by role at run time, so a re-lettering needs
no edit in them; a group header still spelled by its letter ('# def de')
is re-lettered as before.  ROLE_TABLE's preamble keeps the history of the
letters: after a rename the report prints the splits before and after, and
the history's new line is the lander's to write.
"""
import argparse
import ast
import hashlib
import importlib
import importlib.util
import io
import json
import keyword
import os
import re
import subprocess
import sys
import tokenize
from types import ModuleType

sys.dont_write_bytecode = True

HERE: str = os.path.dirname(os.path.abspath(__file__))
R2READER: str = os.path.dirname(HERE)
LAYOUT: frozenset[int] = frozenset((tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
                                    tokenize.ENCODING, tokenize.ENDMARKER))
KEPT_NAMES: frozenset[str] = frozenset(('d', 'S2'))
ROW = re.compile(r"^(\s*\(')([^']+)(', ')([^']*)(', '[^']*'\),)\s*$")
HEAD_DEF = re.compile(r'^(\s*# def )(\S+)$')
HEAD_SET = re.compile(r'^(\s*# )(\S+)( = \.\.\.)$')


class Refused(Exception):
    """The winner cannot land; the message says why."""


# ---- the modules of the r2reader directory ---------------------------------

def load(r2dir: str) -> tuple[ModuleType, ModuleType]:
    """reader_template and gen_reader_lite of r2dir, freshly imported."""
    sys.path.insert(0, r2dir)
    for m in ('reader_template', 'gen_reader_lite', 'count_reader'):
        sys.modules.pop(m, None)
    T = importlib.import_module('reader_template')
    GL = importlib.import_module('gen_reader_lite')
    assert os.path.dirname(os.path.abspath(T.__file__)) == os.path.abspath(r2dir), T.__file__
    return T, GL


def steplog() -> ModuleType:
    """rw/steplog.py, loaded by path (rw/ is not put on sys.path: its shims would shadow nothing
    here, but the r2reader modules are imported by name)."""
    spec = importlib.util.spec_from_file_location('steplog', os.path.join(HERE, 'rw', 'steplog.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---- tokens ------------------------------------------------------------------

def tokens(text: str, what: str) -> list[tokenize.TokenInfo]:
    try:
        return list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError) as e:
        raise Refused(f'{what} does not tokenize: {e}') from None


def stream(text: str, what: str) -> list[tokenize.TokenInfo]:
    """The tokens without the line structure: NL, NEWLINE, INDENT, DEDENT, ';'."""
    return [t for t in tokens(text, what)
            if t.type not in LAYOUT and not (t.type == tokenize.OP and t.string == ';')]


def at(t: tokenize.TokenInfo) -> str:
    return f'line {t.start[0]} col {t.start[1]}'


def is_plain_name(t: tokenize.TokenInfo) -> bool:
    return t.type == tokenize.NAME and not keyword.iskeyword(t.string)


def mask(text: str, what: str) -> tuple:
    """The stream with every plain name blanked: a statement's shape."""
    return tuple((t.type, '' if is_plain_name(t) else t.string) for t in stream(text, what))


def skeletons(text: str, what: str) -> list[str]:
    """Every line of text with its plain names blanked (spacing and
    punctuation kept), from the whole text's tokens."""
    lines = text.split('\n')
    cut: dict[int, list[tuple[int, int]]] = {}
    for t in tokens(text, what):
        if is_plain_name(t):
            cut.setdefault(t.start[0], []).append((t.start[1], t.end[1]))
    out = []
    for r, ln in enumerate(lines, 1):
        parts, last = [], 0
        for c0, c1 in cut.get(r, []):
            parts += [ln[last:c0], '_']
            last = c1
        out.append(''.join(parts) + ln[last:])
    return out


# ---- the winner --------------------------------------------------------------

def winner_rest(path: str, T: ModuleType) -> str:
    """The winner's typed region without the shared block."""
    text = open(path, 'rb').read().decode('ascii')
    if T.BEGIN + '\n' in text:
        text = T.region(text)
    if any(ln.rstrip('\r\n') == T.SHARED_BEGIN for ln in text.splitlines()):
        if T.shared_block(text) != T.shared_block(T.TEMPLATE):
            raise Refused('the winner\'s shared block is not TEMPLATE\'s (a.py\'s d, verbatim)')
        text = T.drop_shared(text)
    if '\r' in text:
        raise Refused('the winner has CR line ends')
    return text


# ---- the top-level statements --------------------------------------------------

def chunks(text: str, what: str) -> tuple[list[str], list[list[ast.stmt]]]:
    """The text cut into its top-level statements, line-granular (statements
    that share a line are one chunk). -> (texts, the statements of each)."""
    body = ast.parse(text).body
    lines = text.splitlines(keepends=True)
    spans: list[list] = []
    for st in body:
        if spans and st.lineno <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], st.end_lineno)
            spans[-1][2].append(st)
        else:
            spans.append([st.lineno, st.end_lineno, [st]])
    out = [''.join(lines[a - 1:b]) for a, b, _ in spans]
    if ''.join(out) != text or not text.endswith('\n'):
        raise Refused(f'{what}: text between or after the top-level statements; cannot cut it into statements')
    return out, [s for _, _, s in spans]


def label_of(sts: list[ast.stmt], text: str) -> str:
    st = sts[0]
    if isinstance(st, ast.FunctionDef):
        return f'def {st.name}'
    first = text.splitlines()[0]
    return first if len(first) <= 32 else first[:32] + '...'


def longest_run(idx: list[int]) -> list[int]:
    """A longest increasing subsequence of idx: the statements that stay."""
    best: list[list[int]] = []
    for i in idx:
        cand = max((b for b in best if b[-1] < i), key=len, default=[])
        best.append(cand + [i])
    return max(best, key=len, default=[])


def names_read(sts: list[ast.stmt]) -> set[str]:
    return {x.id for s in sts for x in ast.walk(s) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}


def permutation(rest: str, new: str, *, exact: bool = False) -> list[int] | None:
    """The order of rest's top-level chunks that the winner has, by shape
    (names blanked), checked against top_moves' rule; None when the winner's
    chunks are not a reordering of rest's. With exact=True the chunks must
    match byte for byte, retaining the identity of every name occurrence."""
    old_c, old_s = chunks(rest, 'TEMPLATE')
    try:
        new_c, _ = chunks(new, 'the winner')
    except (Refused, SyntaxError):
        return None
    ok = old_c if exact else [mask(c, 'TEMPLATE') for c in old_c]
    nk = new_c if exact else [mask(c, 'the winner') for c in new_c]
    if sorted(ok) != sorted(nk):
        return None
    if len(set(ok)) != len(ok):
        raise Refused('two top-level statements of TEMPLATE are '
                      + ('identical' if exact else 'alike up to their names') + ': '
                      'cannot tell which one moved')
    idx = [ok.index(k) for k in nk]
    is_def = [all(isinstance(s, ast.FunctionDef) for s in sts) for sts in old_s]
    nondef = [i for i in idx if not is_def[i]]
    if nondef != sorted(nondef):
        raise Refused('the winner reorders top-level statements that are not defs '
                      '(rewrites.top_moves moves defs only)')
    for i in idx:
        if is_def[i]:
            name = old_s[i][0].name
            pos = idx.index(i)
            early = [j for j in idx[:pos] if not is_def[j] and name in names_read(old_s[j])]
            if early:
                raise Refused(f'the winner moves def {name} after a statement that reads it '
                              f'({label_of(old_s[early[0]], old_c[early[0]])})')
    return idx


# ---- the alignment -------------------------------------------------------------

def align(rest: str, new: str, letters: dict[str, str]) -> tuple[dict[str, str], str]:
    """rest (TEMPLATE without the shared block, in role names) against the
    winner: -> (role -> new letter, the winner's text in role names)."""
    a, b = stream(rest, 'TEMPLATE'), stream(new, 'the winner')
    a_typed = stream(T_rename(rest, letters), 'the current typed text')
    assert len(a_typed) == len(a)
    new_letters: dict[str, str] = {}
    first_at: dict[str, tokenize.TokenInfo] = {}
    put: list[tuple[tokenize.TokenInfo, str]] = []
    for k in range(max(len(a), len(b))):
        if k >= len(a) or k >= len(b):
            extra = b[k] if k < len(b) else a_typed[k]
            side = 'the winner' if k < len(b) else 'the current typed text'
            raise Refused(f'token {k}: {side} goes on with {extra.string!r} ({at(extra)}) where the other '
                          f'ends: a rewrite that changes tokens, out of scope')
        x, y = a[k], b[k]
        if x.type == tokenize.NAME and x.string in letters and is_plain_name(y):
            if new_letters.setdefault(x.string, y.string) != y.string:
                raise Refused(f'role {x.string} is spelled {new_letters[x.string]} at the winner\'s '
                              f'{at(first_at[x.string])} and {y.string} at its {at(y)}: one letter per role')
            first_at.setdefault(x.string, y)
            put.append((y, x.string))
            continue
        if x.type != y.type or x.string != y.string:
            raise Refused(f'token {k}: the current typed text has {a_typed[k].string!r} ({at(a_typed[k])}), the winner '
                          f'{y.string!r} ({at(y)}): a rewrite that changes tokens, out of scope')
    lines = new.split('\n')
    for y, role in reversed(put):
        (r, c0), (_, c1) = y.start, y.end
        lines[r - 1] = lines[r - 1][:c0] + role + lines[r - 1][c1:]
    gone = sorted(set(letters) - set(new_letters))
    assert not gone, ('roles with no occurrence in the stream', gone)
    return new_letters, '\n'.join(lines)


def T_rename(text: str, names: dict[str, str]) -> str:
    """reader_template.rename's token rename (the same text; here so that
    align needs no module)."""
    toks = [t for t in tokenize.generate_tokens(io.StringIO(text).readline)
            if t.type == tokenize.NAME and t.string in names]
    lines = text.split('\n')
    for t in reversed(toks):
        (row, c0), (_, c1) = t.start, t.end
        lines[row - 1] = lines[row - 1][:c0] + names[t.string] + lines[row - 1][c1:]
    return '\n'.join(lines)


def scope_names(T: ModuleType, rest: str) -> dict[str, str]:
    """scope label -> a readable name: 'module', 'def ROLE', or 'a
    comprehension in' the nearest of those around it."""
    _, _, nodes = T.bindings(rest)

    def name(lab: str) -> str:
        node = nodes[lab]
        return 'module' if lab == 'm' else f'def {node.name}' if isinstance(node, ast.FunctionDef) else ''

    out = {}
    for lab in nodes:
        up = lab
        while not name(up):
            up = up.rsplit('.', 1)[0]
        out[lab] = name(lab) or f'a comprehension in {name(up)}'
    return out


def check_letters(T: ModuleType, rest: str, old: dict[str, str], new: dict[str, str]) -> None:
    bad = sorted(r for r, c in new.items() if c in KEPT_NAMES)
    if bad:
        raise Refused(f'role {bad[0]} would be spelled {new[bad[0]]}: d and S2 are not roles\' letters')
    _, bound, _ = T.bindings(rest)
    where = scope_names(T, rest)
    for lab in sorted(bound):
        by: dict[str, list[str]] = {}
        for r in sorted(bound[lab]):
            if r in new:
                by.setdefault(new[r], []).append(r)
        for c, rs in sorted(by.items()):
            if len(rs) > 1 and len({old[r] for r in rs}) > 1:
                was = ', '.join(f'{r} {old[r]}' for r in rs)
                raise Refused(f'scope {lab} ({where[lab]}): roles {", ".join(rs)} would share the letter {c} '
                              f'(they were {was}): a new split, which this tool does not make')


# ---- the layout report -----------------------------------------------------------

def line_starts(text: str, what: str) -> dict[int, int]:
    """stream index -> line number, for the first token of every line."""
    out, seen = {}, set()
    for i, t in enumerate(stream(text, what)):
        if t.start[0] not in seen:
            seen.add(t.start[0])
            out[i] = t.start[0]
    return out


def layout_report(old: str, new: str) -> list[str]:
    so, sn = line_starts(old, 'the current typed text'), line_starts(new, 'the winner')
    nl = new.split('\n')
    out = []
    joined = sorted(set(so) - set(sn))
    broken = sorted(set(sn) - set(so))
    nrow = {i: r for i, r in sn.items()}
    tn = stream(new, 'the winner')
    to = stream(old, 'the current typed text')
    for i in joined:
        r = tn[i].start[0]
        out.append(f'  joined: old line {so[i]} onto the line before; winner line {r}: {nl[r - 1][:100]}')
    for i in broken:
        r = to[i].start[0]
        out.append(f'  broken: old line {r} before {to[i].string!r}; winner line {nrow[i]}: {nl[nrow[i] - 1][:100]}')
    ko, kn = skeletons(old, 'the current typed text'), skeletons(new, 'the winner')
    common = sorted(set(so) & set(sn))
    for k, i in enumerate(common):
        nxt = common[k + 1] if k + 1 < len(common) else None
        same_span = (nxt is None and not [j for j in joined + broken if j > i]) or (
            nxt is not None and not [j for j in joined + broken if i < j < nxt])
        if same_span and ko[so[i] - 1] != kn[sn[i] - 1]:
            out.append(f'  spacing: old line {so[i]}, winner line {sn[i]}: {nl[sn[i] - 1][:100]}')
    return out


# ---- the source file -----------------------------------------------------------------

def node_of(tree: ast.Module, name: str) -> ast.Assign:
    hits = [s for s in tree.body if isinstance(s, ast.Assign) and len(s.targets) == 1
            and isinstance(s.targets[0], ast.Name) and s.targets[0].id == name]
    assert len(hits) == 1, (name, len(hits))
    return hits[0]


def table_groups(lines: list[str]) -> list[list[str]]:
    """ROLE_TABLE's body lines cut into groups: comment lines, then rows."""
    groups: list[list[str]] = []
    prev_row = True
    for ln in lines:
        is_row = bool(ROW.match(ln))
        if not ln.strip():
            raise Refused('a blank line in ROLE_TABLE: the groups cannot be cut')
        if not is_row and not ln.strip().startswith('#'):
            raise Refused(f'a ROLE_TABLE line that is neither a row nor a comment: {ln!r}')
        if not is_row and prev_row:
            groups.append([])
        if not groups:
            groups.append([])
        groups[-1].append(ln)
        prev_row = is_row
    return groups


def first_role(group: list[str]) -> str:
    return next(ROW.match(ln).group(2) for ln in group if ROW.match(ln))


def new_source(src: str, template: str, old: dict[str, str], new: dict[str, str], new_rest: str,
               moved: bool) -> tuple[str, bool]:
    """reader_template.py's text with TEMPLATE and ROLE_TABLE replaced; the
    rest byte for byte.  -> (text, whether ROLE_TABLE's groups moved)."""
    if '"""' in template or '\\' in template:
        raise Refused('the new TEMPLATE holds """ or a backslash: it cannot be written as the plain literal')
    tree = ast.parse(src)
    lines = src.split('\n')
    tn, rn = node_of(tree, 'TEMPLATE'), node_of(tree, 'ROLE_TABLE')
    assert tn.end_lineno < rn.lineno, 'TEMPLATE is expected before ROLE_TABLE'
    body = lines[rn.lineno:rn.end_lineno - 1]
    assert lines[rn.lineno - 1].rstrip() == 'ROLE_TABLE = (' and lines[rn.end_lineno - 1] == ')', \
        'ROLE_TABLE is expected as "ROLE_TABLE = (" ... ")"'
    groups = table_groups(body)
    order_moved = False
    if moved:
        top = ast.parse(new_rest).body
        index: dict[str, int] = {}
        for k, st in enumerate(top):
            if isinstance(st, ast.FunctionDef):
                index[st.name] = k
            elif isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                index[st.targets[0].id] = k
        slots = [k for k, g in enumerate(groups) if first_role(g) in index]
        keyed = sorted((groups[k] for k in slots), key=lambda g: index[first_role(g)])
        before = list(groups)
        for k, g in zip(slots, keyed):
            groups[k] = g
        order_moved = groups != before
    out_body = []
    for g in groups:
        lead = first_role(g)
        for ln in g:
            m = ROW.match(ln)
            if m:
                ln = m.group(1) + m.group(2) + m.group(3) + new[m.group(2)] + m.group(5)
            else:
                for pat in (HEAD_DEF, HEAD_SET):
                    h = pat.match(ln)
                    if h and h.group(2) == old[lead]:
                        ln = h.group(1) + new[lead] + (h.group(3) if pat is HEAD_SET else '')
            out_body.append(ln)
    head = lines[:tn.lineno - 1]
    t_line = lines[tn.lineno - 1]
    assert t_line.startswith('TEMPLATE = """') and lines[tn.end_lineno - 1].endswith('"""'), \
        'TEMPLATE is expected as TEMPLATE = """...""" on lines of its own'
    text = '\n'.join(head + ['TEMPLATE = """' + template + '"""'] + lines[tn.end_lineno:rn.lineno]
                     + out_body + lines[rn.end_lineno - 1:])
    t2 = ast.parse(text)
    assert ast.literal_eval(node_of(t2, 'TEMPLATE').value) == template, 'the written TEMPLATE reads back otherwise'
    table = ast.literal_eval(node_of(t2, 'ROLE_TABLE').value)
    assert {r: c for r, c, _ in table} == new and len(table) == len(new), 'the written ROLE_TABLE reads back otherwise'
    return text, order_moved


# ---- the lanes -------------------------------------------------------------------------

LANES_DRIVER = r"""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import test_reader_identity as t
fns = {'A': t.check_a, 'B': t.check_b, 'S': t.check_s, 'C': t.check_c, 'D': t.check_d}
bad = 0
for tag in sys.argv[2]:
    try:
        print(f'PASS {tag}: {fns[tag]()}', flush=True)
    except AssertionError as e:
        if tag == 'S' and str(e).startswith('stale chain build'):
            print(f'STALE {tag}: {e}', flush=True)
        else:
            print(f'FAIL {tag}: AssertionError: {e}', flush=True)
            bad = 1
    except Exception as e:
        print(f'FAIL {tag}: {type(e).__name__}: {e}', flush=True)
        bad = 1
sys.exit(bad)
"""


def run(cmd: list[str], env: dict[str, str]) -> tuple[int, str]:
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return p.returncode, (p.stdout + p.stderr).rstrip()


# ---- main --------------------------------------------------------------------------------

def plan(args: argparse.Namespace, T: ModuleType, GL: ModuleType) -> dict:
    """Everything a land needs, checked; Refused on the first problem."""
    shared = T.shared_block(T.TEMPLATE)
    rest = T.drop_shared(T.TEMPLATE)
    if T.TEMPLATE != shared + rest:
        raise Refused('TEMPLATE does not start with its shared block')
    letters = dict(T.LETTERS)
    typed_rest = T.rename(rest, letters)
    new = winner_rest(args.winner, T)
    idx = None
    try:
        new_letters, new_rest = align(rest, new, letters)
    except Refused as first:
        idx = permutation(rest, new)
        if idx is None or idx == list(range(len(idx))):
            raise first
        if not args.allow_permute:
            raise Refused(f'the winner reorders the top-level statements: give --allow-permute ({first})') from None
        old_c, _ = chunks(rest, 'TEMPLATE')
        rest = ''.join(old_c[i] for i in idx)
        typed_rest = T.rename(rest, letters)
        new_letters, new_rest = align(rest, new, letters)
    check_letters(T, rest, letters, new_letters)
    try:
        ast.parse(new_rest)
    except SyntaxError as e:
        raise Refused(f'the winner does not parse: {e}') from None
    if ast.dump(ast.parse(new_rest)) != ast.dump(ast.parse(rest)):
        a, b = ast.parse(rest).body, ast.parse(new_rest).body
        k = next((k for k, (x, y) in enumerate(zip(a, b)) if ast.dump(x) != ast.dump(y)), min(len(a), len(b)))
        raise Refused(f'the winner\'s line structure changes the program: top-level statement {k} '
                      f'({label_of([a[min(k, len(a) - 1)]], T.rename(ast.get_source_segment(rest, a[min(k, len(a) - 1)]), letters))}) '
                      f'is another statement after the joins and breaks')
    template = shared + new_rest
    typed = T.rename(template, new_letters)
    if T.drop_shared(typed) != new:
        raise Refused('rename(new TEMPLATE, new letters) is not the winner byte for byte')
    problems = GL.verify(typed, template, new_letters)
    if problems:
        problems = list(dict.fromkeys(problems))
        more = f' (and {len(problems) - 6} more)' if len(problems) > 6 else ''
        raise Refused('gen_reader_lite.verify refuses the landed text: ' + '; '.join(problems[:6]) + more)
    report = search_check(args, T, GL, letters, new_letters)
    return dict(shared=shared, rest=rest, typed_rest=typed_rest, new=new, new_rest=new_rest, template=template,
                letters=letters, new_letters=new_letters, idx=idx, typed=typed, report=report)


def search_check(args: argparse.Namespace, T: ModuleType, GL: ModuleType, letters: dict[str, str],
                 new_letters: dict[str, str]) -> list[str]:
    """With --search: search.json's module-level name map against the roles' old and new
    letters (Refused when they disagree). -> the report line."""
    if not args.search:
        return []
    module = GL.module_letters(T.TEMPLATE, letters)
    sj = json.load(open(args.search))
    names = sj.get('names', {})
    if set(names) != set(module.values()):
        raise Refused(f'search.json\'s names are not the module-level letters of the current text '
                      f'(the search started from another reader): {sorted(set(names) ^ set(module.values()))}')
    for r, o in module.items():
        if names[o] != new_letters[r]:
            raise Refused(f'search.json says {o} -> {names[o]}, the winner spells module-level role {r} '
                          f'(was {o}) {new_letters[r]}: the winner is not this search\'s text')
    steps = [s['label'] for p in sj.get('phases', []) for s in p.get('steps', [])]
    return [f'search.json: bits {sj.get("start_bits", 0):.3f} -> {sj.get("bits", 0):.3f}, '
            f'{len(sj.get("phases", []))} phases, rewrite steps {steps or "none"}; its module names agree']


# ---- the replay (--replay, card 18, 2026-11-08) ----------------------------------------------

def replay_rename(SL: ModuleType, role: str, typed: str, letters: dict[str, str], move: dict) -> dict[str, str]:
    """A rename move on TEMPLATE in role names: the roles of the renamed tokens re-lettered."""
    rt, tt = SL.toks(role), SL.toks(typed)
    assert len(rt) == len(tt), 'the template and its typed text are not token for token'
    new = dict(letters)
    first: dict[str, str] = {}
    for e in move['edits']:
        k = SL.find(tt, e['at'])
        r = rt[k][0]
        if r not in letters:
            raise Refused(f'the move renames {e["at"][0]!r} #{e["at"][1]} to {e["new"]!r}, which is '
                          f'{r!r} in TEMPLATE, not a role')
        if first.setdefault(r, e['new']) != e['new']:
            raise Refused(f'role {r} is renamed to {first[r]} and to {e["new"]}: one letter per role')
        new[r] = e['new']
    return new


def replay_rewrite(SL: ModuleType, role: str, typed: str, after: str, letters: dict[str, str],
                   move: dict) -> str:
    """A rewrite move on TEMPLATE in role names: the template's span under the typed span the
    move changed (widened to whole tokens) replaced by the new typed span, its names given the
    roles that spelled them in the old span. Whole-def moves transport the
    corresponding role chunks instead, so reused letters in other scopes
    are never inferred from the union of names in the changed span.
    -> the new template text (without the shared block)."""
    if move.get('label', '').startswith('move '):
        idx = permutation(typed, after, exact=True)
        if idx is None:
            raise Refused('a def move must be an exact permutation of top-level chunks')
        _, statements = chunks(typed, 'the current typed text')
        role_chunks, _ = chunks(role, 'TEMPLATE')
        assert len(role_chunks) == len(statements), 'the template and typed chunks differ'
        # A logged top_moves step moves one def, before every module-level
        # call of a defined function (including calls through another def).
        defs = {st[0].name for st in statements if len(st) == 1 and isinstance(st[0], ast.FunctionDef)}
        callers = [i for i, st in enumerate(statements)
                   if not all(isinstance(s, ast.FunctionDef) for s in st) and names_read(st) & defs]
        legal = False
        for i, st in enumerate(statements):
            if len(st) != 1 or not isinstance(st[0], ast.FunctionDef):
                continue
            order = [j for j in range(len(statements)) if j != i]
            order.insert(idx.index(i), i)
            if order == idx and (not callers or idx.index(i) < min(idx.index(j) for j in callers)):
                legal = True
                break
        if not legal:
            raise Refused('a def move must move one def before the module-level calls')
        out = ''.join(role_chunks[i] for i in idx)
        if T_rename(out, letters) != after:
            raise Refused('the permuted role chunks do not render the replayed def move')
        return out
    rt, tt = SL.toks(role), SL.toks(typed)
    assert len(rt) == len(tt), 'the template and its typed text are not token for token'
    p, q = SL.span(typed, move)
    a, b = p, q
    for _, t0, t1, _ in tt:
        if t0 < p < t1:
            a = min(a, t0)
        if t0 < q < t1:
            b = max(b, t1)

    def tmap(x: int) -> int:
        """a typed offset at a token boundary or between tokens -> the template's."""
        k = max((i for i, t in enumerate(tt) if t[1] <= x), default=None)
        if k is None:
            return x
        if x >= tt[k][2]:
            return rt[k][2] + (x - tt[k][2])
        assert x == tt[k][1], ('an offset inside a token', x, tt[k])
        return rt[k][1]
    ra, rb = tmap(a), tmap(b)
    spell: dict[str, set[str]] = {}
    for (ts, t0, t1, ty), (rs, *_) in zip(tt, rt):
        if a <= t0 and t1 <= b and ty == tokenize.NAME:
            spell.setdefault(ts, set()).add(rs)
    b2 = b + len(after) - len(typed)
    seg = after[a:b2]
    lettered = set(letters.values())
    put = []
    for s, t0, t1, ty in SL.toks(after):
        if not (a <= t0 and t1 <= b2) or ty != tokenize.NAME or keyword.iskeyword(s):
            continue
        cands = spell.get(s)
        if not cands:
            if s in lettered:
                raise Refused(f'{move.get("label", "a rewrite")}: it brings in the name {s}, which no token '
                              f'of the span it rewrites held')
            continue
        if len(cands) > 1:
            raise Refused(f'{move.get("label", "a rewrite")}: the name {s} is spelled by '
                          f'{", ".join(sorted(cands))} in the span it rewrites: cannot tell which role it is')
        put.append((t0 - a, t1 - a, next(iter(cands))))
    for c0, c1, r in sorted(put, reverse=True):
        seg = seg[:c0] + r + seg[c1:]
    return role[:ra] + seg + role[rb:]


def replay_plan(args: argparse.Namespace, T: ModuleType, GL: ModuleType) -> dict:
    """--replay: the log applied to the typed text and to TEMPLATE in role names, checked."""
    SL = steplog()
    doc = json.load(open(args.replay))
    shared = T.shared_block(T.TEMPLATE)
    rest = T.drop_shared(T.TEMPLATE)
    if T.TEMPLATE != shared + rest:
        raise Refused('TEMPLATE does not start with its shared block')
    letters = dict(T.LETTERS)
    typed_rest = T.rename(rest, letters)
    if doc.get('format') != SL.FORMAT:
        raise Refused(f'{args.replay}: not a step log of format {SL.FORMAT}')
    same_start = SL.sha(typed_rest) == doc['start_sha256']
    role, lets, typed = rest, dict(letters), typed_rest
    moved = False
    labels = []
    for n, m in enumerate(doc['moves']):
        what = f'move {n} ({m["kind"]}{" " + m["label"] if "label" in m else ""})'
        try:
            after = SL.apply(typed, m)
            if m['kind'] == 'rename':
                lets = replay_rename(SL, role, typed, lets, m)
            else:
                role = replay_rewrite(SL, role, typed, after, lets, m)
                moved |= m.get('label', '').startswith('move ')
                labels.append(m.get('label', '?'))
        except (SL.StepRefused, Refused) as e:
            raise Refused(f'{what}: {e}') from None
        if T.rename(role, lets) != after:
            raise Refused(f'{what}: rename(the replayed TEMPLATE, its letters) is not the replayed text')
        if same_start and SL.sha(after) != m['after_sha256']:
            raise Refused(f'{what}: the replayed text is not the search\'s text after this move')
        typed = after
    check_letters(T, role, letters, lets)
    template = shared + role
    full = T.rename(template, lets)
    if T.drop_shared(full) != typed:
        raise Refused('rename(new TEMPLATE, new letters) is not the replayed text byte for byte')
    problems = GL.verify(full, template, lets)
    if problems:
        problems = list(dict.fromkeys(problems))
        more = f' (and {len(problems) - 6} more)' if len(problems) > 6 else ''
        raise Refused('gen_reader_lite.verify refuses the replayed text: ' + '; '.join(problems[:6]) + more)
    shell = GL.text()
    head, tail = shell.split(T.BEGIN + '\n', 1)
    region, tail = tail.split(T.END, 1)
    candidate = head + T.BEGIN + '\n' + T.shared_block(region) + typed + T.END + tail
    cand_sha = hashlib.sha256(candidate.encode()).hexdigest()
    want = doc.get('candidate_sha256')
    if same_start and want and cand_sha != want:
        raise Refused(f'the replayed candidate (sha256 {cand_sha[:16]}) is not the search\'s candidate_reader.py '
                      f'(sha256 {want[:16]}): the reader file outside the region differs from the one searched')
    report = search_check(args, T, GL, letters, lets)
    report.append(f'step log {args.replay}: {len(doc["moves"])} moves '
                  f'({sum(1 for m in doc["moves"] if m["kind"] == "rename")} rename phases, '
                  f'rewrites {labels or "none"}), replayed on '
                  + ('the text the search started from' if same_start else
                     'ANOTHER text than the search started from (the template moved since; every move found its '
                     'token and span)'))
    if same_start and want:
        report.append(f'the replayed candidate is the search\'s candidate_reader.py byte for byte (sha256 {cand_sha[:16]})')
    elif same_start:
        report.append(f'the step log names no candidate (the search moved nothing, or ran without run_search_cv); '
                      f'candidate sha256 {cand_sha[:16]}')
    else:
        report.append(f'a new candidate, sha256 {cand_sha[:16]}')
    return dict(shared=shared, rest=rest, typed_rest=typed_rest, new=typed, new_rest=role, template=template,
                letters=letters, new_letters=lets, idx=None, moved=moved, typed=full, report=report,
                candidate=candidate, rewrites=labels)


def describe_replay(p: dict, T: ModuleType) -> list[str]:
    out = list(p['report'])
    old, new = p['letters'], p['new_letters']
    moved = [r for r in old if old[r] != new[r]]
    out.append(f'roles re-lettered: {len(moved)} of {len(old)}')
    out += [f'  {r}: {old[r]} -> {new[r]}' for r in moved]
    out.append('top-level defs moved: ' + ('yes (ROLE_TABLE\'s groups follow on --write)' if p['moved'] else 'no'))

    def named(template: str, letters: dict[str, str]) -> list[str]:
        return sorted(f'{c} {"/".join(rs)}' for lab, c, rs in T.splits(template, letters))
    s0, s1 = named(T.TEMPLATE, old), named(p['template'], new)
    if s0 != s1:
        out.append('the splits by letter changed (reader_template.py\'s docstring names them by letter):')
        out.append('  before: ' + '; '.join(s0))
        out.append('  after:  ' + '; '.join(s1))
    b0, b1 = len(p['typed_rest'].encode()), len(p['new'].encode())
    out.append(f'typed region (without the shared block): {b0} -> {b1} B, '
               f'{p["typed_rest"].count(chr(10))} -> {p["new"].count(chr(10))} lines')
    out.append('rename(new TEMPLATE, new LETTERS) is the replayed text byte for byte; gen_reader_lite.verify passes')
    return out


def describe(p: dict, T: ModuleType) -> list[str]:
    out = list(p['report'])
    old, new = p['letters'], p['new_letters']
    rest = T.drop_shared(T.TEMPLATE)
    _, bound, _ = T.bindings(rest)
    where = scope_names(T, rest)
    home = {r: lab for lab, rs in bound.items() for r in rs}
    moved = [r for r in old if old[r] != new[r]]
    out.append(f'roles re-lettered: {len(moved)} of {len(old)}')
    out += [f'  {r} ({where[home[r]]}): {old[r]} -> {new[r]}' for r in moved]
    if p['idx'] is not None:
        old_c, old_s = chunks(rest, 'TEMPLATE')
        idx = p['idx']
        stay = set(longest_run(idx))
        out.append('statements moved: ' + ', '.join(
            f'{label_of(old_s[i], T.rename(old_c[i], old))} from {i} to {k}'
            for k, i in enumerate(idx) if i not in stay))
    else:
        out.append('statements moved: none')
    lay = layout_report(p['typed_rest'], p['new'])
    out.append(f'line structure: {sum(1 for x in lay if "joined" in x)} joined, '
               f'{sum(1 for x in lay if "broken" in x)} broken, {sum(1 for x in lay if "spacing" in x)} respaced')
    out += lay
    def named(template: str, letters: dict[str, str]) -> list[str]:
        w = scope_names(T, T.drop_shared(template))
        return sorted(f'{w[lab]}: {c} {"/".join(rs)}' for lab, c, rs in T.splits(template, letters))
    s0, s1 = named(T.TEMPLATE, old), named(p['template'], new)
    if s0 != s1:
        out.append('the splits by letter changed (reader_template.py\'s docstring names them by letter):')
        out.append('  before: ' + '; '.join(s0))
        out.append('  after:  ' + '; '.join(s1))
    b0, b1 = len(p['typed_rest'].encode()), len(p['new'].encode())
    out.append(f'typed region (without the shared block): {b0} -> {b1} B, '
               f'{p["typed_rest"].count(chr(10))} -> {p["new"].count(chr(10))} lines')
    out.append('the regenerated region would match the winner byte for byte; gen_reader_lite.verify passes')
    return out


def write(args: argparse.Namespace, p: dict, T: ModuleType) -> int:
    src_path = os.path.abspath(T.__file__)
    r2dir = os.path.dirname(src_path)
    paths = [src_path, os.path.join(r2dir, 'reader_lite_v1.py'), os.path.join(r2dir, 'reader_long_v1.py')]
    saved = {q: open(q, 'rb').read() for q in paths}
    src = saved[src_path].decode('ascii')
    text, groups_moved = new_source(src, p['template'], p['letters'], p['new_letters'], p['new_rest'],
                                    p.get('moved', p['idx'] is not None))
    if text == src:
        print('reader_template.py: no change; nothing written')
        return 0
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    chain = args.chain
    if chain is None and args.search:
        d = os.path.dirname(os.path.abspath(json.load(open(args.search)).get('primer', '')))
        chain = d if os.path.exists(os.path.join(d, 'build.json')) else None
    if chain:
        env['READER_IDENTITY_CHAIN'] = os.path.abspath(chain)

    def restore(why: str) -> int:
        if args.keep:
            print(f'{why}; --keep: the written files are left as they are')
            return 1
        for q, b in saved.items():
            open(q, 'wb').write(b)
        print(f'{why}; reader_template.py, reader_lite_v1.py and reader_long_v1.py restored')
        return 1

    with open(src_path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)
    print(f'wrote {src_path} (TEMPLATE and ROLE_TABLE{", its groups reordered" if groups_moved else ""})')
    for gen in ('gen_reader_lite.py', 'gen_reader_long.py'):
        rc, out = run([sys.executable, os.path.join(r2dir, gen)], env)
        print(out)
        if rc:
            return restore(f'{gen} failed (exit {rc})')
    region = T.region(open(paths[1], 'rb').read().decode('ascii'))
    if region != p['shared'] + p['new']:
        return restore('the regenerated reader_lite_v1.py region is not the shared block + the winner')
    print('reader_lite_v1.py: its region is the shared block + the winner, byte for byte')
    print(f'test_reader_identity lanes {args.lanes} (chain {env.get("READER_IDENTITY_CHAIN", "the test default")}):')
    rc, out = run([sys.executable, '-c', LANES_DRIVER, r2dir, args.lanes], env)
    print(out)
    if rc:
        return restore('test_reader_identity failed')
    print('landed')
    return 0


def check(T: ModuleType, args: argparse.Namespace) -> int:
    new = winner_rest(args.winner, T)
    region = T.typed_region()
    same = region == T.shared_block(T.TEMPLATE) + new
    renders = T.typed_text() == region
    print(f'reader_lite_v1.py region {"is" if same else "is NOT"} the shared block + the winner; '
          f'the template {"renders" if renders else "does NOT render"} it')
    return 0 if same and renders else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--winner', help='best_typed.py (or a whole reader file)')
    ap.add_argument('--replay', metavar='LOG', help='steps.json of a run_search(_cv) run: its moves replayed on '
                    'TEMPLATE (since 2026-11-08)')
    ap.add_argument('--replay-out', metavar='CAND.PY', help='with --replay: write the replayed candidate reader')
    ap.add_argument('--search', help='search.json of the run, for the module-name cross-check')
    ap.add_argument('--allow-permute', action='store_true', help='accept a reordering of top-level defs')
    ap.add_argument('--check', action='store_true', help='is the winner already landed? nothing written')
    ap.add_argument('--write', action='store_true', help='rewrite reader_template.py, generate, test')
    ap.add_argument('--keep', action='store_true', help='with --write: keep the files when a lane fails')
    ap.add_argument('--lanes', default='ABSCD', help='test_reader_identity lanes after --write')
    ap.add_argument('--chain', help='the chain build for lanes S and C (READER_IDENTITY_CHAIN)')
    ap.add_argument('--r2reader', default=R2READER, help='the r2reader directory (default this tree\'s)')
    args = ap.parse_args()
    if set(args.lanes) - set('ABSCD'):
        ap.error('--lanes takes letters of ABSCD')
    if (args.winner is None) == (args.replay is None):
        ap.error('give one of --winner and --replay')
    if args.replay and args.check:
        ap.error('--check takes --winner')
    if args.replay_out and not args.replay:
        ap.error('--replay-out takes --replay')
    T, GL = load(os.path.abspath(args.r2reader))
    if args.check:
        return check(T, args)
    try:
        p = replay_plan(args, T, GL) if args.replay else plan(args, T, GL)
    except Refused as e:
        print(f'REFUSED: {e}')
        return 1
    if args.replay_out:
        with open(args.replay_out, 'w', encoding='ascii', newline='\n') as f:
            f.write(p['candidate'])
        print(f'wrote {args.replay_out} (the replayed candidate reader)')
    if p['template'] == T.TEMPLATE and p['new_letters'] == p['letters']:
        print(f'the {"replayed text" if args.replay else "winner"} is the current typed text: no change')
        return 0
    print('\n'.join(describe_replay(p, T) if args.replay else describe(p, T)))
    if not args.write:
        print('(not written: give --write)')
        return 0
    return write(args, p, T)


if __name__ == '__main__':
    sys.exit(main())
