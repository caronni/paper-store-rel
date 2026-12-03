"""test_identity.py -- the long form and the short form of stage 1 are
functionally identical (ruling 35), per case, on the build in
build/sheets/stage1/<case>/ (bootstrap/paths.CHAIN since 2026-11-08: the
chain build, which stage1/chain_v2.py build writes, and
bootstrap/rebuild_v2.py --out bootstrap/build/sheets through chain_v2.py make
(a default rebuild until card 11 of 2026-11-08); --build DIR for another,
e.g. build/stage1 after make_typed.py).  Since 2026-11-08 every step first
checks the build with bootstrap/paths.fresh (build.json's files_sha256
against the files; pages.json's b.py sha against the b.py when it is
there).

  1. mechanical: a.py is template.TEMPLATE with the frozen edits, the
     letters, the alphabet, the tuple and the print's constants, byte for
     byte; readable.py is gen_readable's output for the same inputs, and its
     ast, every descriptive name mapped back to its role, is the template's
     ast (the same statements, order and expressions);
  2. the program: a.py and readable.py, side by side in one directory (the
     long form reads that a.py, as a.py does), each fed data.txt at its
     prompts: exit 0, nothing on stderr (no DeprecationWarning either), the
     same screen, which opens with codes.txt's self-dump (the listing's
     codes, then the whole file's), and b.py byte-identical between the two
     and to the build's b.py, which starts with a.py's d (the slice a[:E],
     d alone since 2026-11-06);
  3. k(): the typed check and the long form's equal on 1,000 random byte
     strings with random line numbers (and both equal to the formula);
  4. d(): the typed decoder and the long form's equal on three payloads --
     the reader from data.txt's number (primer a.py, the default tuple), a
     random 3 KB text primed with b.py at the default tuple, and a KAT vector
     of typed/kat_v2.json with the long tuple passed as o;
  5. the committed long form (upper only): stage1/a_readable_upper.py minus
     its header (through COMMITTED_END) is the build's readable.py.  It is
     regenerated at the end of a round, so it fails on a build of a new
     template until then (the template of 2026-11-06 among them).
Usage: python test_identity.py [--case lower|upper ...] [--build DIR]   (default: both)
       or pytest bootstrap/stage1/test_identity.py
The script runs every step and prints PASS or FAIL for each (exit 1 when
one fails); under pytest a case is one test, all five steps.  Since
2026-11-09 a case without a chain build (no build.json in its folder: a
fresh checkout) is a pytest skip, "no chain build: chain_v2.py build makes
it"; a stale build stays a failure (paths.Stale).
Since 2026-11-09 the flags are read by bootstrap/cli.py (card 1 of
PIPELINE-REVIEW-2026-11-08.md's pattern): an unknown flag exits 2,
--help exits 0 and writes nothing, before any work.
"""
import os
import random
import subprocess
import sys
import tempfile
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import template as T  # noqa: E402
import gen_readable  # noqa: E402
import make_typed as M  # noqa: E402  (puts bootstrap/ on sys.path)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: CHAIN, fresh)
import cli  # noqa: E402  (bootstrap/cli.py: --help writes nothing, 2026-11-09)

BUILD = P.CHAIN      # build/sheets/stage1/, the chain build (stage1/chain_v2.py build; rebuild_v2.py --out build/sheets)
COMMITTED = {'upper': os.path.join(HERE, 'a_readable_upper.py')}           # the long form kept in the tree
COMMITTED_END = "# ---- end of the committed copy's header; readable.py follows ----\n"
NO_CHAIN = 'no chain build: chain_v2.py build makes it'


def load(case, build):
    d = os.path.join(build, case)
    b = P.fresh(d)                    # build.json, its files checked against it (2026-11-08)
    rd = lambda f: open(os.path.join(d, f), 'rb').read()   # noqa: E731
    return d, b, rd


def mechanical(case, build=BUILD):
    d, b, rd = load(case, build)
    orders = tuple(b['orders'])
    rt = gen_readable.role_text(b['edits'], case, orders, b['N'], b['loop_bound'],
                                b['reader_code'], *b['slice'])
    typed = T.rename(rt, b['letters'])
    assert (typed + '\n').encode() == rd('a.py'), 'a.py is not the template renamed'
    long_src = gen_readable.readable(b['edits'], case, orders, b['N'], b['loop_bound'],
                                     b['reader_code'], *b['slice'])
    assert long_src.encode() == rd('readable.py'), 'readable.py is not gen_readable\'s output'
    inv = {v: k for k, v in T.LONG_NAMES.items()}
    assert T.check_ast_equal(long_src, rt, inverse_a=inv), 'long form ast != template ast'
    return 'a.py == template renamed; readable.py == gen_readable; long-form ast == template ast'


def program(case, build=BUILD):
    d, b, rd = load(case, build)
    data = rd('data.txt').decode().split('\n')[:-1]
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, 'a.py'), 'wb').write(rd('a.py'))
        open(os.path.join(td, 'readable.py'), 'wb').write(rd('readable.py'))
        outs = []
        for name in ('a.py', 'readable.py'):
            p = subprocess.run([M.PY, name], input='\n'.join(data) + '\n', capture_output=True,
                               text=True, cwd=td, timeout=900)
            bp = os.path.join(td, 'b.py')
            got = open(bp, 'rb').read() if os.path.exists(bp) else None
            if got is not None:
                os.remove(bp)
            assert p.returncode == 0 and p.stderr == '', (name, p.returncode, p.stderr[-1000:])
            outs.append((p.stdout, got))
    (s1, b1), (s2, b2) = outs
    assert s1 == s2, 'the screens differ'
    codes = rd('codes.txt').decode().split('\n')[:b['apy_lines'] + 1]
    assert s1.split('\n')[:len(codes)] == codes, 'the self-dump is not codes.txt\'s'
    assert b1 == b2 == rd('b.py'), 'b.py differs'
    E = b['slice'][1]
    assert b['slice'][0] == 0 and b1[:E] == rd('a.py')[:E] and b1[:E].startswith(b'def d('), \
        'b.py does not start with a.py\'s d'
    return f'same screen ({len(s1.splitlines())} lines), b.py byte-identical ({len(b1)} B)'


def functions(case, build=BUILD, n_check=1000):
    with warnings.catch_warnings():
        warnings.simplefilter('error', DeprecationWarning)      # `~` on a bool, removed in 3.16
        return _functions(case, build, n_check)


def _functions(case, build, n_check):
    d, b, rd = load(case, build)
    L = b['letters']
    ty = M.defs(rd('a.py').decode())
    lf = M.defs(rd('readable.py').decode())
    tk, lk = ty[L['Check']], lf[T.LONG_NAMES['Check']]
    td, ld = ty[L['Dec']], lf[T.LONG_NAMES['Dec']]
    alpha = T.ALPHABETS[case]
    rng = random.Random(20261021)
    for _ in range(n_check):
        n = rng.randrange(0, 1 << 20)
        t = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 90)))
        want = n
        for c in t:
            want = (want + c) * 1000003 % 1048576
        want = ''.join(alpha[want >> s & 31] for s in (15, 10, 5, 0))
        assert tk(n, t) == lk(n, t) == want, (n, t)
    orders = tuple(b['orders'])
    num = 0
    for line in rd('data.txt').decode().split('\n')[:-1]:
        for c in line[:-4]:
            num = num * 32 + alpha.index(c)
    apy = rd('a.py').decode().strip().encode()
    r1 = td(num, apy)
    assert r1 == ld(num, apy) and len(r1) == b['N'] and M.check(0, r1.decode(), alpha) == b['reader_code']
    txt = bytes(rng.choice(b'abcdefghijklmnopqrstuvwxyz (),:=0123456789\n') for _ in range(3000))
    x = M.cm2_enc.encode_int(txt, rd('b.py'), orders)
    assert td(x, rd('b.py')) == ld(x, rd('b.py')) == txt
    kx, kn, kp, kd = M.kat_vectors()[-1]
    assert td(kx, kp, T.LONG_TUPLE) == ld(kx, kp, T.LONG_TUPLE) == kd
    return (f'k equal on {n_check} random byte strings and line numbers; d equal on 3 payloads '
            f'(the reader {len(r1)} B, a text of {len(txt)} B primed with b.py, a KAT vector of '
            f'{kn} B at the long tuple)')


def committed(case, build=BUILD):
    if case not in COMMITTED:
        return 'none kept for this case (generated)'
    _, _, rd = load(case, build)
    s = open(COMMITTED[case], 'rb').read()
    end = COMMITTED_END.encode()
    assert s.count(end) == 1, 'the committed long form has no header marker'
    assert s.split(end, 1)[1] == rd('readable.py'), 'the committed long form is not the build\'s readable.py'
    return f"{os.path.basename(COMMITTED[case])} minus its header == the build's readable.py"


STEPS = (('mechanical', mechanical), ('program', program), ('functions', functions),
         ('committed', committed))


def run(case, build=BUILD):
    """Every step on build/case (since 2026-11-08, card 16: build passed, chain_v2.py identity
    gives its --out; it patched this module's BUILD before)."""
    return dict(case=case, **{name: fn(case, build) for name, fn in STEPS})


def built_or_skip(case, build=None):
    """Skip the pytest case when the chain build (default BUILD) has no build.json for case (since 2026-11-09)."""
    if not os.path.isfile(os.path.join(build or BUILD, case, 'build.json')):
        import pytest
        pytest.skip(NO_CHAIN)


def test_lower():
    built_or_skip('lower')
    run('lower')


def test_upper():
    built_or_skip('upper')
    run('upper')


def flags():
    """The flags as the hand-read argv took them until 2026-11-09 (card 1's pattern since)."""
    p = cli.parser(__doc__)
    p.add_argument('--case', action='append', choices=('lower', 'upper'),
                   help='a case, given once or more; default both')
    p.add_argument('--build', metavar='DIR', help='the chain build; default build/sheets/stage1 (paths.CHAIN)')
    return p


if __name__ == '__main__':
    a = cli.parse(flags())
    cases = a.case or ['lower', 'upper']
    if a.build:
        BUILD = os.path.abspath(a.build)
    failed = 0
    for c in cases:
        for name, fn in STEPS:
            try:
                print(f'[{c}] PASS {name}: {fn(c, BUILD)}')
            except AssertionError as e:
                failed += 1
                print(f'[{c}] FAIL {name}: {e}')
    sys.exit(1 if failed else 0)
