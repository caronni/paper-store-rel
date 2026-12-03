"""Line counter and typed-subset audit for the reader (adapted from
typed/count_lines.py).  Usage: python3 count_reader.py reader.py
(exit 1 on any VIOLATION; audit() is the same check for a caller:
gen_reader_lite.py and test_reader_identity.py gate on it).

The audited text is the region between '# BEGIN READER' and '# END READER'
minus every block of lines from '#--- shared with the loader (not typed) ---'
to '#--- end shared ---' (a.py's decoder d, which the loader provides;
make_typed.py drops it the same way).  Counts its non-blank, non-comment
physical lines.

The owner's ruling of 2026-11-06: five rules "all need to go away", because
they came from a.py's hand-typed listing or the print of record's loader and
serve nothing in b.py, which is never typed: lines of at most 72 characters;
no ';'; no '~' and no '@' outside a string literal; the builtin allow-list
(any builtin of Python 3.11 may be called now: pow, divmod, zip, ...); q and
k reserved beside d at module level.  What stays, ruled the same day ("yes"),
and is flagged here: an import, a float or complex literal, true division, a
call to exec, eval, compile or __import__, and a module-level binding of d
(a.py's cm2 v2 decoder, the one name c.py inherits).  Also staying, not
checked here: definitions before the top-level code (the S2 slice) and the
3.11 floor.  'longest' is still reported, as information only.
Reports how often the token S2 occurs (the bound of the slice of b.py's own
text that b.py writes in front of c.py: b.py writes c.py as b.py[:S2]
followed by the decoded block; card 5.3 of
bootstrap/STAGE3-REVAMP-2026-11-03.md; the build bakes it) and whether the
write of c.py (the reader's output, ruling 34) is present."""
import ast
import io
import sys
import tokenize

SHARED_BEGIN = '#--- shared with the loader (not typed) ---'
SHARED_END = '#--- end shared ---'
RESERVED = {'d'}
REFUSED_CALLS = {'exec', 'eval', 'compile', '__import__'}


def typed_text(src):
    if '# BEGIN READER\n' in src:      # as loader/make_typed.py's region()
        src = src.split('# BEGIN READER\n', 1)[1].split('# END READER', 1)[0]
    out, inside = [], False
    for t in src.splitlines(keepends=True):
        bare = t.rstrip('\r\n')
        if bare == SHARED_BEGIN:
            inside = True
        elif bare == SHARED_END:
            inside = False
        elif not inside:
            out.append(t)
    return ''.join(out)


def module_bindings(tree):
    """Names bound at module level (assignments, defs, for targets, ...),
    not inside functions."""
    names = []

    def targets(t):
        if isinstance(t, ast.Name):
            names.append((t.id, t.lineno))
        elif isinstance(t, (ast.Tuple, ast.List)):
            for x in t.elts:
                targets(x)
        elif isinstance(t, ast.Starred):
            targets(t.value)

    def walk(body):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                names.append((n.name, n.lineno))
                continue
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    targets(t)
            elif isinstance(n, (ast.AugAssign, ast.AnnAssign)):
                targets(n.target)
            elif isinstance(n, (ast.For, ast.AsyncFor)):
                targets(n.target)
            elif isinstance(n, (ast.With, ast.AsyncWith)):
                for it in n.items:
                    if it.optional_vars is not None:
                        targets(it.optional_vars)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    names.append(((a.asname or a.name).split('.')[0], n.lineno))
            for f in ('body', 'orelse', 'finalbody'):
                if hasattr(n, f) and isinstance(getattr(n, f), list):
                    walk(getattr(n, f))
            if isinstance(n, ast.Try):
                for hnd in n.handlers:
                    walk(hnd.body)
        for n in ast.walk(ast.Module(body, [])):
            if isinstance(n, ast.NamedExpr):
                targets(n.target)
    walk(tree.body)
    return names


def audit(src: str) -> tuple[str, list[str]]:
    """-> (the counts line, the violations) of a reader file's text."""
    body = typed_text(src)
    numbered = [(k, l) for k, l in enumerate(body.splitlines(), 1)
                if l.strip() and not l.strip().startswith("#")]
    lines = [l for k, l in numbered]
    viol = []
    tree = ast.parse(body)
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            viol.append(f"import at {n.lineno}")
        if isinstance(n, ast.Constant) and isinstance(n.value, (float, complex)):
            viol.append(f"float/complex literal at {n.lineno}")
        if isinstance(n, (ast.BinOp, ast.AugAssign)) and isinstance(n.op, ast.Div):
            viol.append(f"true division at {n.lineno}")
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            if n.func.id in REFUSED_CALLS:
                viol.append(f"{n.func.id}() at {n.lineno}")
    for name, ln in module_bindings(tree):
        if name in RESERVED:
            viol.append(f"reserved name {name!r} bound at module level, line {ln}")
    tok = [t.string for t in tokenize.generate_tokens(io.StringIO(body).readline) if t.type == tokenize.NAME]
    counts = (f"lines={len(lines)} chars={sum(len(l) for l in lines)} "
              f"stripped={sum(len(l.strip()) for l in lines)} longest={max(map(len, lines))} "
              f"S2 tokens={tok.count('S2')} writes c.py={'c.py' in body}")
    return counts, viol


def main(argv=None):
    """Since 2026-11-09 the one positional by bootstrap/cli.py (imported here, not at the top: this module is
    imported by gen_reader_lite.py and the lanes): --help exits 0, an unknown flag 2."""
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import cli  # noqa: E402  (bootstrap/cli.py)
    p = cli.parser(__doc__)
    p.add_argument('reader', metavar='READER.PY', help='the reader file to audit')
    counts, viol = audit(open(cli.parse(p, argv).reader).read())
    print(counts)
    for v in viol:
        print("VIOLATION:", v)
    sys.exit(1 if viol else 0)


if __name__ == '__main__':
    main()
