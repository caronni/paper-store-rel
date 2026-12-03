"""gen_reader_lite.py -- writes reader_lite_v1.py, the typed stage-2 reader
(b.py's text), GENERATED from reader_template.TEMPLATE, the one source of
the reader since 2026-11-06 (step B of the landing plan in
bootstrap/STAGE2-REVAMP-2026-11-05.md).  Its sibling gen_reader_long.py
writes the long form reader_long_v1.py from the same TEMPLATE.

The method is build/stage2-revamp/sot/render_short.py's, with no layout
channel: TEMPLATE is already in the typed layout, so the short form is the
token rename rename(TEMPLATE, LETTERS), byte for byte (strings, comments
and spacing untouched), and the file is HEADER, the line '# BEGIN READER',
that region and the line '# END READER'.  Before it writes, the generator
checks the region and refuses it on any problem:
  - the token rename equals the ast rename: TEMPLATE parsed, every role
    (Name, arg, def) renamed by the ast to its letter, any other name
    refused unless it is free (d, S2, a builtin), equals the region's ast;
  - the shared block (a.py's d) is TEMPLATE's, verbatim;
  - reader_template's proofs: the roles are the typed program's bindings,
    every split letter can be two variables, the long names are sound;
  - no module-level role has the reserved letter d (a.py's decoder, in the
    text b.py starts with, the one name c.py inherits; q and k are free
    since the owner's ruling of 2026-11-06);
  - one S2 token;
  - count_reader.py's audit, a hard gate: any VIOLATION (an import, a
    float or complex literal, true division, a call to exec, eval, compile
    or __import__, a module-level d) refuses the file.  Line length, ';',
    '~', '@', the builtin allow-list and q, k are lifted (the owner's
    ruling of 2026-11-06).

Usage (from anywhere):  python3 gen_reader_lite.py          writes reader_lite_v1.py
                        python3 gen_reader_lite.py --check  compares the file only
Since 2026-11-09 the flags are read by bootstrap/cli.py (card 1 of
PIPELINE-REVIEW-2026-11-08.md's pattern): an unknown flag exits 2,
--help exits 0 and writes nothing (until then a bare --help wrote
the file).
"""
import ast
import builtins
import os
import sys

HERE: str = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import count_reader as CR  # noqa: E402
import reader_template as T  # noqa: E402

OUT: str = os.path.join(HERE, 'reader_lite_v1.py')
BEGIN: str = T.BEGIN + '\n'
END: str = T.END + '\n'
RESERVED: frozenset[str] = frozenset(('d',))

HEADER: str = """
# reader_lite_v1.py -- the typed stage-2 reader b.py: the text the finder
# types as base-32 data lines (a.py writes it out as b.py).  GENERATED, do
# not edit: written 2026-11-06 by bootstrap/r2reader/gen_reader_lite.py from
# bootstrap/r2reader/reader_template.py's TEMPLATE, every role replaced by
# its letter of record (ROLE_TABLE), byte for byte.  The long form beside
# it, reader_long_v1.py, is generated from the same TEMPLATE by
# gen_reader_long.py, and test_reader_identity.py proves the two the same
# program.  To change the reader, change TEMPLATE and generate both.  The
# history of this text until 2026-11-05 (the 10-20 diet, the 10-22 change
# set and its searches, the grey padding, the convergences, the close of
# 2026-11-03) is in NOTES.md.
#
# The page is R2-FORMAT v2's (bootstrap/R2-FORMAT.md; the design and its
# measurements in bootstrap/STAGE2-REVAMP-2026-11-05.md): no header, no
# CRC-32.  Every data slot holds one 256-bit block: its offset number c,
# the payload's residue modulo 2^208 - c, and 32 check bits that make the
# block divisible by the prime 4294965721.  ft reads a block plain and with
# each single module flipped and returns offset<<208|residue at the first
# read that passes; a white slot reads 0 and passes (the white test is
# gone: arm C7 of build/stage2-revamp/cuts/); a block that fails is a wall
# of the walk.  The finder, the pose and the walk are the 2026-10-22 change
# set's.
#
# The session pools the residues by modulus over every frame and page,
# rebuilds the payload by the Chinese remainder theorem after each frame,
# and closes when, leaving out none or one of the moduli held, the value
# modulo the product of the others is below that product >> 128: the
# leave-one-out guard with a margin of 128 bits (64 until 2026-11-06; the
# headerless finding).  Then it decodes the payload with a.py's d (the
# shared block below), primed with b.py's own bytes, and writes c.py as
# b.py[:S2] followed by the decoded block; S2 is the build's token for the
# slice bound (stage1/make_typed.py bakes it).  The progress line is N@ H:
# the bullseyes found in the frame, the residues held.
#
# Only the region between the READER markers is typed, minus the shared
# block (a.py's d, here so the file runs on its own).  Run: python3
# reader_lite_v1.py beside b.py (the primer), one P5 PGM frame per line; an
# empty line or the end of input stops; each file is answered with the
# line N@ H, a file that cannot be read with 'cannot read', and skipped.
"""


def rename_tree(tree: ast.AST, names: dict[str, str]) -> None:
    """Every role of names (Name, arg, def) renamed in place to its letter;
    a name that is neither a role nor free (d, S2, a builtin) is refused."""
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            if n.id in names:
                n.id = names[n.id]
            elif n.id not in T.FREE and not hasattr(builtins, n.id):
                raise ValueError(f'name {n.id!r} is neither a role nor free (line {n.lineno})')
        elif isinstance(n, ast.arg):
            n.arg = names[n.arg]
        elif isinstance(n, ast.FunctionDef):
            n.name = names[n.name]


def module_letters(template: str = T.TEMPLATE, letters: dict[str, str] = T.LETTERS) -> dict[str, str]:
    """The roles bound at module level -> their letters."""
    bound = T.bindings(T.drop_shared(template))[1]['m']
    return {r: letters[r] for r in sorted(bound) if r in letters}


def verify(typed: str, template: str = T.TEMPLATE, letters: dict[str, str] = T.LETTERS) -> list[str]:
    """The checks of the docstring on a typed region.  -> problems (empty: sound)."""
    problems: list[str] = []
    tree = ast.parse(T.drop_shared(template))
    try:
        rename_tree(tree, letters)
    except (KeyError, ValueError) as e:
        return [f'the ast rename: {e}']
    if ast.dump(ast.parse(T.drop_shared(typed))) != ast.dump(tree):
        problems.append('the token rename is not the ast rename')
    if T.shared_block(typed) != T.shared_block(template):
        problems.append('the shared block is not the template\'s')
    problems += [f'bindings: {p}' for p in T.check_bindings(template, letters, typed)]
    problems += [f'splits: {p}' for p in T.check_splits(template, letters)]
    problems += [f'long names: {p}' for p in T.check_long_names(T.LONG_NAMES, template, letters)]
    problems += [f'module-level role {r} has the reserved letter {c!r}'
                 for r, c in module_letters(template, letters).items() if c in RESERVED]
    _, viol = CR.audit(BEGIN + typed + END)
    problems += [f'count_reader: {v}' for v in viol]
    n_s2 = sum(1 for n in ast.walk(ast.parse(T.drop_shared(typed)))
               if isinstance(n, ast.Name) and n.id == 'S2')
    if n_s2 != 1:
        problems.append(f'{n_s2} S2 tokens, one expected')
    return problems


def region() -> str:
    """The typed region, checked."""
    typed = T.typed_text()
    problems = verify(typed)
    assert not problems, problems
    return typed


def text() -> str:
    """reader_lite_v1.py's text: the header, the markers, the region."""
    return HEADER.lstrip('\n') + BEGIN + region() + END


def flags():
    """The flag as the hand-read argv took it until 2026-11-09; bootstrap/cli.py imported here, not at the
    top, so an import of this module (land_reader.py's) changes no sys.path."""
    sys.path.insert(0, os.path.dirname(HERE))
    import cli  # noqa: E402  (bootstrap/cli.py)
    p = cli.parser(__doc__)
    p.add_argument('--check', action='store_true', help='compare reader_lite_v1.py with the output; write nothing')
    return p, cli


def main(argv: list | None = None) -> None:
    p, cli = flags()
    a = cli.parse(p, argv)
    out = text()
    if a.check:
        same = os.path.exists(OUT) and open(OUT, 'rb').read() == out.encode('ascii')
        print(f'{OUT}: {"the generator\'s output" if same else "DIFFERS from the generator\'s output"}')
        sys.exit(0 if same else 1)
    with open(OUT, 'w', encoding='ascii', newline='\n') as f:
        f.write(out)
    print(f'wrote {OUT} ({len(out.splitlines())} lines; {CR.audit(out)[0]})')


if __name__ == '__main__':
    main()
