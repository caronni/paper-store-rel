"""strip_e.py -- e.py without its docstrings, comments and blank lines, the
indentation one space a level: the chain's form for a program on paper
(stage 4's d.py has no docstring and no comment line). e.ata does not depend
on e.py's text, so the payload is re-assembled, not re-encoded.

    PYTHONPATH=src:. env/bin/python bootstrap/stage5/strip_e.py PACKDIR [--out DIR]

PACKDIR holds e.py and e.ata (pack_e.py's output). Writes DIR/e.py (the
stripped text), DIR/e.ata (a copy) and DIR/payload.bin = 4-byte big-endian
len(e.py) + e.py + e.ata; DIR defaults to PACKDIR + '-stripped'. The check:
the stripped text compiles, and its syntax tree equals the original's with
the docstring statements removed, node for node (the same rule as
bootstrap/stage4/make_d_ata.py's strip). Prints both sizes.
"""
import ast
import io
import os
import re
import shutil
import sys
import tokenize


def strip_text(src):
    """Comments and docstrings cut out by token position; blank lines dropped; 4-space indents to 1 space."""
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    lines = src.splitlines(keepends=True)
    cuts = []   # (row, col_start, row_end, col_end) to blank out
    # docstrings: a STRING token that is the first token of a statement and is followed by NEWLINE
    prev_sig = None
    for i, t in enumerate(toks):
        if t.type == tokenize.COMMENT:
            cuts.append((t.start, t.end))
        elif t.type == tokenize.STRING:
            after = next((u for u in toks[i + 1:] if u.type not in (tokenize.NL, tokenize.COMMENT)), None)
            if prev_sig in (None, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT) and after is not None and after.type == tokenize.NEWLINE:
                cuts.append((t.start, t.end))
        if t.type not in (tokenize.NL, tokenize.COMMENT):
            prev_sig = t.type
    # apply the cuts from the end
    for (r0, c0), (r1, c1) in sorted(cuts, reverse=True):
        if r0 == r1:
            l = lines[r0 - 1]
            lines[r0 - 1] = l[:c0] + l[c1:]
        else:
            lines[r0 - 1] = lines[r0 - 1][:c0] + '\n'
            for r in range(r0, r1 - 1):
                lines[r] = '\n'
            lines[r1 - 1] = lines[r1 - 1][c1:]
    out = []
    for l in lines:
        s = l.rstrip()
        if not s.strip():
            continue
        m = re.match(r'^( {4})+', s)
        if m:
            s = ' ' * (len(m.group(0)) // 4) + s[len(m.group(0)):]
        out.append(s + '\n')
    text = ''.join(out)
    # a statement left empty by a cut docstring needs 'pass': compile tells us
    return text


def undoc(tree):
    """The syntax tree with docstring statements removed, for the identity check."""
    for node in ast.walk(tree):
        body = getattr(node, 'body', None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], 'value', None), ast.Constant) and isinstance(body[0].value.value, str):
            body.pop(0)
            if not body:
                body.append(ast.Pass())
    return tree


def main():
    src = sys.argv[1]
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else src.rstrip('/') + '-stripped'
    text = open(os.path.join(src, 'e.py')).read()
    new = strip_text(text)
    try:
        compile(new, 'e.py', 'exec')
    except SyntaxError as e:
        # a function whose body was only a docstring: put 'pass' where the body emptied
        raise SystemExit('stripped text does not compile: %s' % e)
    a = ast.dump(undoc(ast.parse(text)))
    b = ast.dump(ast.parse(new))
    assert a == b, 'the stripped text is not the same program'
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'e.py'), 'w') as f:
        f.write(new)
    shutil.copyfile(os.path.join(src, 'e.ata'), os.path.join(out, 'e.ata'))
    ata = open(os.path.join(src, 'e.ata'), 'rb').read()
    pay = len(new.encode()).to_bytes(4, 'big') + new.encode() + ata
    with open(os.path.join(out, 'payload.bin'), 'wb') as f:
        f.write(pay)
    print('e.py %d B -> %d B stripped; payload.bin %d B (e.ata %d B) in %s' % (len(text.encode()), len(new.encode()), len(pay), len(ata), out))


if __name__ == '__main__':
    main()
