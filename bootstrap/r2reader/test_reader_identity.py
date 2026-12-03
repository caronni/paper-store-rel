"""test_reader_identity.py -- the typed stage-2 reader and its long form are
generated from one source, reader_template.TEMPLATE (since 2026-11-06,
step B of the landing plan in bootstrap/STAGE2-REVAMP-2026-11-05.md), and
are functionally identical (ruling 35 of RECORD-2026-10-20), by the pattern
of bootstrap/stage1/test_identity.py.

  A. the short form is the template rendered: gen_reader_lite.py's region,
     rename(TEMPLATE, LETTERS), is bootstrap/r2reader/reader_lite_v1.py's
     region between '# BEGIN READER' and '# END READER' byte for byte, and
     the whole file is the generator's output; the token rename is the ast
     rename; the template's roles are the typed program's bindings (every
     role occurrence resolves where its letter resolves, every other name
     is free: d, S2, builtins); every letter split into two roles within
     one scope can be two variables (no load of one role sees a store of
     the other, path by path; a module-level role read inside a function is
     the one every module-level call reaching it sees); the long names are
     distinct and capture nothing; count_reader.py passes on the file, a
     hard gate (exit 0, no VIOLATION); the role d never appears as a
     module-level binding, neither as the letter of a module-level role
     nor as a name the typed text binds at module level (q and k are free
     since the owner's ruling of 2026-11-06); one S2 token;
  B. reader_long_v1.py is gen_reader_long.py's output, its shared block is
     the region's, and its ast, every long name mapped back to its role, is
     the template's (statements, order, expressions; literal spellings with
     the same value, gen_reader_long.SPELL, compare equal: none since
     2026-11-06); its names are long names or free names only;
  S. the slice check of stage1/make_typed.py passes: the reader with S2
     baked behind a stand-in for a.py's definitions (the shared block, which
     defines d) -- b.py[:S2] ends at a line start, compiles and defines d,
     and S2 is that slice's length; and on the chain build's b.py and S2
     when a build is there, the build tied to the current reader text: the
     build's S2 is its a.py slice's length (build.json 'slice') plus
     make_typed.top_level_at of the current reader with S2 baked
     (make_typed.with_slice), and b.py past that slice is that baked reader
     byte for byte, so a stale chain build (made before the reader text
     changed) fails lane S;
  C. the program, on a chain build (stage1/chain_v2.py make and pages; by
     default bootstrap/build/sheets/stage1/upper/, or the directory in the
     environment variable READER_IDENTITY_CHAIN): reader_lite_v1.py and
     reader_long_v1.py, S2 replaced in both by the build's value
     (build.json's s2; whole NAME tokens), each beside a copy of the
     build's b.py (the primer the reader opens, ruling 34), fed a set of
     frames (absolute paths, one per line, then an empty line, from one
     file): exit 0, nothing on stderr, the same output, the same c.py, and
     c.py == b.py[:S2] + the build's bundle (build.json's sha256 of it).
     Since 2026-11-08 lanes S and C first check the chain build with
     bootstrap/paths.fresh (build.json's files_sha256 against the files,
     pages.json's b.py and bundle shas against the b.py and build.json;
     lane C requires the pages); the default folder is paths.chain('upper').
     Since 2026-11-09 a missing chain build (no build.json in that folder:
     a fresh checkout) skips lane C under pytest, "no chain build:
     chain_v2.py build makes it"; a stale one still fails.
     Two sets (SETS): the build's nominal renders (r2/page_pN.nominal-b030.pgm),
     and a set that runs the other input paths (an unreadable name, a
     quarter frame of the last page, the first page turned 90 degrees, and
     the last page's typed text grid turned into a P5 PGM by the Plate's
     one-liner, grid_to_pgm.py, run as the Plate prints it, python3 -c
     LINE, in a directory holding the grid as grid.txt); both close.  The
     quarter frame and the turn are rendered here by r2/camera.py from the
     build's page bitmaps, with build.py's arguments (Q3 --frame tl; the
     nominal blur 0.30 --rot90 1), by the interpreter in the environment
     variable READER_IDENTITY_CAMERA_PY (camera.py needs numpy and PIL),
     else this one.  The four runs go at once, each in its own subfolder of
     one temporary folder under bootstrap/build/changeset/ (each writes
     c.py), removed afterwards.  The build's pages must be R2-FORMAT v2's
     (residue blocks): a build whose pages are older closes nothing;
  D. mutations: one-token changes of the long form (a constant, a tuple's
     order, a dropped 'and sign', a name, the walk's gate, the pose's tie
     key, the guard's margin, the leave-one-out list) each make B fail; and
     template changes that keep A's byte identity each fail the binding or
     the split check (A's byte identity alone does not prove the roles),
     among them a load at the close, a load in the reconstruction and a
     function read that only the call-site check sees; and template
     changes the split check must refuse whatever the rendering (A's
     identity not asked of them): a generator function and a function
     returning a generator expression, whose reads of the module globals
     run after the call site the split check charges.  Since 2026-11-08
     (card 19 of bootstrap/PIPELINE-REVIEW-2026-11-08.md) lane D names
     roles only: a mutation that writes a letter, and every description
     that cites one, looks it up in reader_template.LETTERS at run time,
     so a landing that re-letters the reader needs no edit here; a
     mutation that puts one role in another's place needs the two on one
     letter (the pair it names), and when a landing moves them apart lane
     D says so by name.
Usage: python3 test_reader_identity.py   (or pytest on this file); ~1 min.
"""
import ast
import builtins
import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import tokenize

HERE: str = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import count_reader as CR  # noqa: E402
import gen_reader_lite as GL  # noqa: E402
import gen_reader_long as G  # noqa: E402
import reader_template as T  # noqa: E402

BOOT: str = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BOOT, 'stage1'))
import make_typed as M  # noqa: E402  (puts bootstrap/ on sys.path)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: the chain build's folder, fresh)

BUILD: str = os.path.join(BOOT, 'build')
SCRATCH: str = os.path.join(BUILD, 'changeset')
PLATE: str = os.path.join(HERE, 'grid_to_pgm.py')
LONG: str = os.path.join(HERE, 'reader_long_v1.py')
CHAIN: str = os.environ.get('READER_IDENTITY_CHAIN') or P.chain('upper')   # build/sheets/stage1/upper/
CAMERA_PY: str = os.environ.get('READER_IDENTITY_CAMERA_PY') or sys.executable
R2: str = os.path.join(CHAIN, 'r2')
CAMERA: str = os.path.join(BOOT, 'r2', 'camera.py')
NOM30: list[str] = ['--preset', 'nominal', '--blur', '0.30']           # build.py's nominal-b030
Q3: list[str] = ['--preset', 'nominal', '--spm', '3', '--blur', '0.45', '--persp', '0.02']   # build.py's quarters
RESERVED: frozenset[str] = frozenset(('d',))   # q and k lifted, the owner's ruling of 2026-11-06

Frame = str | tuple


def sets(npages: int) -> tuple[tuple[str, list[Frame]], ...]:
    """(what, frames): the first set is the task's; the second runs the other
    input paths.  A ('camera', page, name, args) entry is rendered from the
    build's page bitmap; a ('grid', path) entry goes through the Plate's line."""
    last = npages - 1
    return (
        ('the nominal frames of the %d pages' % npages,
         [os.path.join(R2, f'page_p{k}.nominal-b030.pgm') for k in range(npages)]),
        ('an unreadable name, a quarter frame, a page turned 90 degrees, a text grid through grid_to_pgm.py',
         [os.path.join(R2, 'no-such-frame.pgm'), ('camera', last, 'q-tl', Q3 + ['--frame', 'tl']),
          ('camera', 0, 'rot90-1', NOM30 + ['--rot90', '1'])]
         + [('grid', os.path.join(R2, f'page_p{last}.grid.txt'))]),
    )


def plate_line() -> str:
    """The Plate's one-liner: grid_to_pgm.py's last line (its docstring says
    the Plate prints it for python3 -c)."""
    return open(PLATE, encoding='ascii').read().rstrip('\n').split('\n')[-1]


def frame_path(frame: Frame, tmp: str) -> str:
    """A frame of sets() as the path fed to the reader: a ('grid', text) entry
    is converted by the Plate's line, run as the Plate prints it (no
    arguments: the grid copied to tmp/grid.txt, the line run in tmp, and
    tmp/grid.pgm is the frame); a ('camera', page, name, args) entry is
    rendered into tmp by r2/camera.py from the build's page bitmap."""
    if not isinstance(frame, tuple):
        return frame
    if frame[0] == 'camera':
        _, k, name, args = frame
        out = os.path.join(tmp, f'page_p{k}.{name}.pgm')
        subprocess.run([CAMERA_PY, CAMERA, os.path.join(R2, f'page_p{k}.pbm'), out, '--sidecar',
                        os.path.join(R2, f'page_p{k}.json'), '--seed', '1'] + args,
                       check=True, capture_output=True)
        return out
    shutil.copy(frame[1], os.path.join(tmp, 'grid.txt'))
    subprocess.run([sys.executable, '-c', plate_line()], cwd=tmp, check=True)
    return os.path.join(tmp, 'grid.pgm')


def put_token(text: str, name: str, value: int) -> tuple[str, int]:
    """Every NAME token `name` replaced by the decimal value (strings and
    comments untouched; make_typed.put_token's rule) -> (text, count)."""
    toks = [t for t in tokenize.generate_tokens(io.StringIO(text).readline)
            if t.type == tokenize.NAME and t.string == name]
    lines = text.splitlines(keepends=True)
    for t in reversed(toks):
        (row, c0), (_, c1) = t.start, t.end
        lines[row - 1] = lines[row - 1][:c0] + str(value) + lines[row - 1][c1:]
    return ''.join(lines), len(toks)


def b_holds(long_text: str) -> bool:
    """Requirement B, written here independently of the generator: the long
    form's ast without its shared block, long names mapped back to roles,
    equals the template's typed region's ast."""
    inverse = {v: k for k, v in T.LONG_NAMES.items()}
    tree = ast.parse(T.drop_shared(long_text))
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            n.id = inverse.get(n.id, n.id)
        elif isinstance(n, ast.arg):
            n.arg = inverse.get(n.arg, n.arg)
        elif isinstance(n, ast.FunctionDef):
            n.name = inverse.get(n.name, n.name)
    return ast.dump(tree) == ast.dump(ast.parse(T.drop_shared(T.TEMPLATE)))


def module_bound(typed: str) -> set[str]:
    """The names the typed text (shared block dropped) binds at module level."""
    return {n for n, _ in CR.module_bindings(ast.parse(T.drop_shared(typed)))}


def check_a() -> str:
    typed = T.typed_region()
    rendered = GL.region()                      # asserts gen_reader_lite.verify(): no problem
    assert rendered == T.typed_text() == typed, 'TEMPLATE rendered is not reader_lite_v1.py\'s region'
    assert open(GL.OUT, 'rb').read() == GL.text().encode('ascii'), \
        'reader_lite_v1.py is not gen_reader_lite.py\'s output'
    problems = GL.verify(typed)
    assert not problems, problems
    for check in (T.check_bindings, T.check_splits, T.check_long_names):
        problems = check()
        assert not problems, (check.__name__, problems)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'count_reader.py'), T.READER],
                       capture_output=True, text=True)
    assert r.returncode == 0 and 'VIOLATION' not in r.stdout, ('count_reader', r.returncode, r.stdout)
    counts = r.stdout.strip().split('\n')[0]
    roles_m = GL.module_letters()
    bad = sorted((rl, c) for rl, c in roles_m.items() if c in RESERVED)
    assert not bad, f'module-level roles with a reserved letter: {bad}'
    bound = module_bound(typed)
    assert not bound & RESERVED, f'the typed text binds {sorted(bound & RESERVED)} at module level'
    assert set(roles_m.values()) == bound, (sorted(set(roles_m.values()) ^ bound))
    nodes = T.bindings(T.drop_shared(T.TEMPLATE))[2]
    split = ', '.join(f'{c} in {getattr(nodes[at], "name", "the module")}: {"/".join(rs)}'
                      for at, c, rs in T.splits())
    return (f'the short form is TEMPLATE rendered ({len(typed.encode())} bytes, byte for byte; the file '
            f'is the generator\'s output); {len(T.ROLES)} roles are its bindings; splits sound ({split}); '
            f'{len(set(T.LONG_NAMES.values()))} long names, distinct; count_reader exit 0: {counts}; '
            f'module-level names {", ".join(sorted(bound))} (not d)')


def check_b() -> str:
    text = open(LONG, 'rb').read().decode('ascii')
    assert text == G.generate(), 'reader_long_v1.py is not gen_reader_long.py\'s output'
    assert T.shared_block(text) == T.shared_block(T.typed_region()), 'the shared block differs'
    assert b_holds(text), 'the long form\'s ast is not the template\'s'
    long_tree = ast.parse(T.drop_shared(text))
    names = {n.id for n in ast.walk(long_tree) if isinstance(n, ast.Name)}
    names |= {n.arg for n in ast.walk(long_tree) if isinstance(n, ast.arg)}
    names |= {n.name for n in ast.walk(long_tree) if isinstance(n, ast.FunctionDef)}
    stray = sorted(n for n in names if n not in set(T.LONG_NAMES.values()) | T.FREE
                   and not hasattr(builtins, n))
    assert not stray, f'names in the long form that are neither long names nor free: {stray}'
    numbers = [t.string for t in tokenize.generate_tokens(io.StringIO(T.drop_shared(text)).readline)
               if t.type == tokenize.NUMBER]
    typed_numbers = [t.string for t in tokenize.generate_tokens(io.StringIO(T.drop_shared(T.TEMPLATE)).readline)
                     if t.type == tokenize.NUMBER]
    assert not [v for v in G.SPELL if str(v) in numbers], 'a SPELL value left in its decimal spelling'
    assert sorted(ast.literal_eval(x) for x in numbers) == sorted(ast.literal_eval(x) for x in typed_numbers), \
        'the long form\'s numbers are not the template\'s'
    lines = text.split('\n')
    return (f'reader_long_v1.py is the generator\'s output ({len(lines) - 1} lines, longest '
            f'{max(map(len, lines))}); its ast with the names mapped back is the template\'s; '
            f'its {len(numbers)} number literals are the template\'s ({len(G.SPELL)} respelled); '
            f'shared block verbatim')


def check_s() -> str:
    reader = M.reader_text(T.READER)
    prefix = T.shared_block(T.TEMPLATE)          # stands for a.py's slice a[:E], d alone since 2026-11-06
    baked, s2 = M.with_slice(reader, len(prefix))
    bpy = (prefix + baked).encode()
    M.check_slice(bpy, s2)
    out = [f'the stand-in b.py ({len(bpy)} B): b.py[:{s2}] ends at a line start, compiles, defines d']
    rec_path = os.path.join(CHAIN, 'build.json')
    if os.path.exists(rec_path):
        rec = P.fresh(CHAIN)                     # build.json, its files checked (2026-11-08)
        built = open(os.path.join(CHAIN, 'b.py'), 'rb').read()
        M.check_slice(built, rec['s2'])
        out.append(f'the chain build\'s b.py ({len(built)} B, {os.path.relpath(CHAIN, BOOT)}): '
                   f'b.py[:{rec["s2"]}] the same')
        out.append(build_is_current(rec, built, reader))
    return '; '.join(out)


def build_is_current(rec: dict, built: bytes, reader: str) -> str:
    """The chain build is of the current reader text: build.json's S2 is the
    a.py slice's length plus top_level_at of the current reader with S2
    baked, and b.py past the slice is that reader.  -> the line of proof."""
    prefix_len = rec['slice'][1] - rec['slice'][0]
    baked, s2 = M.with_slice(reader, prefix_len)
    assert rec['s2'] == s2, (f'stale chain build: its S2 is {rec["s2"]}, the current reader\'s is {s2} '
                             f'({prefix_len} + top_level_at {s2 - prefix_len}): run stage1/chain_v2.py make again')
    assert built[prefix_len:] == baked.encode('ascii'), \
        'stale chain build: its b.py past the a.py slice is not the current reader with S2 baked'
    return (f'S2 {s2} = the slice\'s {prefix_len} B + top_level_at {s2 - prefix_len} of the current reader, '
            f'and b.py[{prefix_len}:] is that reader baked (the build is current)')


def check_c() -> str:
    rec = P.fresh(CHAIN, pages=True)             # build.json; its files and its pages checked (2026-11-08)
    bpy = open(os.path.join(CHAIN, 'b.py'), 'rb').read()
    s2 = rec['s2']
    bundle = open(os.path.join(BOOT, rec['bundle'].split('bootstrap/', 1)[-1]) if not os.path.isabs(rec['bundle'])
                  else rec['bundle'], 'rb').read()
    assert hashlib.sha256(bundle).hexdigest() == rec['bundle_sha256'], \
        'the bundle changed since the chain build: run stage1/chain_v2.py make upper again'
    assert tuple(rec['orders']) == (0, 1, 2, 3, 4, 6), "the build's tuple is not the shared block's default"
    npages = len([f for f in os.listdir(R2) if f.endswith('.nominal-b030.pgm')]) if os.path.isdir(R2) else 0
    assert npages, 'no R2 renders in the chain build: run stage1/chain_v2.py pages upper --out ...'
    want = bpy[:s2] + bundle
    os.makedirs(SCRATCH, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='reader-identity-', dir=SCRATCH)
    procs, feeds, written = {}, [], {}
    try:
        for k, (what, frames) in enumerate(sets(npages)):
            feed = os.path.join(tmp, f'frames{k}.txt')
            with open(feed, 'w', newline='\n') as f:
                f.write(''.join(frame_path(fr, tmp) + '\n' for fr in frames) + '\n')
            for name, src in (('typed', T.READER), ('long', LONG)):
                folder = os.path.join(tmp, f'{name}{k}')
                os.makedirs(folder)
                text = open(src, 'rb').read().decode('ascii')
                text, k2 = put_token(text, 'S2', s2)
                assert k2 == 1, (name, k2)
                with open(os.path.join(folder, os.path.basename(src)), 'w', newline='\n') as f:
                    f.write(text)
                open(os.path.join(folder, 'b.py'), 'wb').write(bpy)
                feeds.append(open(feed))
                procs[name, k] = subprocess.Popen(
                    [sys.executable, os.path.basename(src)], cwd=folder, stdin=feeds[-1],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        outs = {key: p.communicate(timeout=900) for key, p in procs.items()}
        for (name, k), p in procs.items():
            out, err = outs[name, k]
            assert p.returncode == 0 and err == '', (name, k, p.returncode, err[-2000:])
            path = os.path.join(tmp, f'{name}{k}', 'c.py')
            written[name, k] = open(path, 'rb').read() if os.path.exists(path) else None
    finally:
        for f in feeds:
            f.close()
        shutil.rmtree(tmp)
    report = []
    for k, (what, frames) in enumerate(sets(npages)):
        assert outs['typed', k][0] == outs['long', k][0], f'set {k}: the programs printed different lines'
        assert written['typed', k] == written['long', k] == want, f'set {k}: c.py differs'
        lines = [ln for ln in outs['typed', k][0].split('\n') if ln.strip()]
        report.append(f'{what}: the same {len(lines)} progress lines, closed '
                      f'("...{lines[-1][-34:]}")')
    return (f'{os.path.relpath(CHAIN, BOOT)}: S2 = {s2}; exit 0, empty stderr, c.py byte-identical '
            f'between the two and == b.py[:{s2}] + the bundle ({s2} + {len(bundle)} B) on each set; '
            + '; '.join(report))


LONG_MUTATIONS: tuple[tuple[str, str, str], ...] = (
    ('a changed constant (the block check\'s prime)', 'candidate % 4294965721 < 1', 'candidate % 4294965723 < 1'),
    ('a swapped tuple order', 'in (2, block_column), (3, block_row):',
     'in (3, block_row), (2, block_column):'),
    ("a dropped 'and sign'", 'if neighbour and sign:', 'if neighbour:'),
    ('a swapped name', 'abs(try_x - offset_x)', 'abs(try_x - offset_y)'),
    ("the walk's gate (a white slot no longer walked through)", 'if block_read != None:', 'if block_read:'),
    ("the pose's tie key (the largest |r| preferred)", '-abs(try_rotation)', 'abs(try_rotation)'),
    ("the guard's margin (64 bits)", 'product_rest >> 128 > crt_value %', 'product_rest >> 64 > crt_value %'),
    ('the leave-one-out list without "none left out"', 'in [1, *residues]:', 'in [*residues]:'),
)
# Lane D's template and generator mutations, keyed by role (card 19, 2026-11-08): in the
# description and the new text, {Role} stands for that role's letter of record, looked up in
# reader_template.LETTERS when lane D runs (letters(); a literal brace is written doubled);
# the last field names the two roles whose one letter keeps A's byte identity under the
# mutation (None: the mutation writes the letter itself).
TEMPLATE_MUTATIONS: tuple[tuple[str, str, str, str, tuple[str, str] | None], ...] = (
    ("the walk's read test reads the cell key role ({Walk_Read}, a split that is not sound)",
     'if Walk_Read:Residues', 'if Walk_Key:Residues', 'splits', ('Walk_Read', 'Walk_Key')),
    ("the walk's gate reads the Done flag's role ({Walk_Read}, but walk_blocks' own block_read)",
     'if Walk_Read!=None:', 'if Done!=None:', 'bindings', ('Walk_Read', 'Done')),
    ("the ring list in find_bullseyes' generator written as the generator's own role",
     'for Bulls_Rx,Bulls_Ry,Bulls_Rk in Rings)', 'for Bulls_Rx,Bulls_Ry,Bulls_Rk in Bulls_Ry)', 'bindings',
     ('Rings', 'Bulls_Ry')),
    ('a binding left as its letter', 'Walk_Sign=(Walk_Along>0)', '{Walk_Sign}=(Walk_Along>0)', 'bindings',
     None),
    ("the close decodes with the frame pixels' role as its primer ({Primer}, but the primer; until "
     "2026-11-07 the pose's letter)",
     'd(Value%Rest,Primer)', 'd(Value%Rest,Pixels)', 'splits', ('Primer', 'Pixels')),
    ("the guard reads the frame height's role ({Product}, but the product)",
     'Rest=Product//Left_Out', 'Rest=Height//Left_Out', 'splits', ('Product', 'Height')),
    ("walk_blocks reads the product's role ({Height}, but the frame height when the main loop calls it)",
     '16*Height-32-Walk_Block[1]', '16*Product-32-Walk_Block[1]', 'splits', ('Height', 'Product')),
)


GENERATOR_MUTATIONS: tuple[tuple[str, str, str], ...] = (
    ("grey_at a generator function (its reads of Width and Pixels, {Width} and {Pixels}, run at next())",
     ' return((Pixels[Grey_I]', ' yield((Pixels[Grey_I]'),
    ("score_at returning a generator expression (grey_at's reads run when it is consumed)",
     ' return sum(Grey(Score_Seed', ' return(Grey(Score_Seed'),
)


def letters(text: str) -> str:
    """text with every {Role} replaced by the role's letter of record
    (reader_template.LETTERS, read at run time: card 19, 2026-11-08)."""
    return text.format_map(T.LETTERS)


def check_d() -> str:
    text = open(LONG, 'rb').read().decode('ascii')
    assert b_holds(text)
    for what, old, new in LONG_MUTATIONS:
        assert text.count(old) == 1, (what, text.count(old))
        bad = text.replace(old, new)
        ast.parse(bad)
        assert not b_holds(bad), f'B does not see {what}'
    for what, old, new, check, same in TEMPLATE_MUTATIONS:
        what, new = letters(what), letters(new)
        assert T.TEMPLATE.count(old) == 1, what
        if same:
            one, other = same
            assert T.LETTERS[one] == T.LETTERS[other], (
                f'{what}: the mutation needs {one} and {other} on one letter, and they are '
                f'{T.LETTERS[one]} and {T.LETTERS[other]} (a landing moved them apart): '
                f'pick two roles that share one')
        bad = T.TEMPLATE.replace(old, new)
        assert T.rename(bad, T.LETTERS) == T.typed_region(), f'{what}: A should still hold'
        found = T.check_splits(bad) if check == 'splits' else T.check_bindings(bad)
        assert found, f'the {check} check does not see {what}'
    refused = []
    for what, old, new in GENERATOR_MUTATIONS:
        what = letters(what)
        assert T.TEMPLATE.count(old) == 1, what
        found = T.check_splits(T.TEMPLATE.replace(old, new))
        assert found, f'the split check does not refuse {what}'
        refused.append(f'{what}: {found[0]}')
    return (f'B fails on each of {len(LONG_MUTATIONS)} long-form mutations '
            f'({"; ".join(w for w, _, _ in LONG_MUTATIONS)}); '
            f'{len(TEMPLATE_MUTATIONS)} template mutations keep the byte identity and fail the '
            f'binding or split check; the split check refuses {len(GENERATOR_MUTATIONS)} generator '
            f'mutations ({"; ".join(refused)})')


def test_a_short_form_is_the_template_rendered() -> None:
    check_a()


def test_b_long_form_is_the_template() -> None:
    check_b()


def test_s_slice_check() -> None:
    check_s()


def test_c_same_program_on_frames() -> None:
    if not os.path.isfile(os.path.join(CHAIN, 'build.json')):     # since 2026-11-09: the cold lane skips
        import pytest
        pytest.skip('no chain build: chain_v2.py build makes it')
    check_c()


def test_d_mutations_are_seen() -> None:
    check_d()


if __name__ == '__main__':
    for tag, fn in (('A', check_a), ('B', check_b), ('S', check_s), ('C', check_c), ('D', check_d)):
        print(f'PASS {tag}: {fn()}', flush=True)
