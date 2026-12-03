"""common.py -- the search's inputs: the reader's typed text (stage 1's
reader_text(path): the region minus the shared block, the S2 token left in
as the name S2, which no search renames: it is free, and the build bakes it
only after the text is chosen), stage 1's primer (an a.py, .strip()), the
impure user functions by role, and the way back from a searched typed text
to a file of reader_lite_v1.py's shape (the shared block re-inserted at the
region's head, everything outside the markers untouched).

Since 2026-11-06 reader_lite_v1.py is generated from
r2reader/reader_template.TEMPLATE (gen_reader_lite.py): a search's winner,
written by put_back into a candidate file, is a proposal; it lands by
re-marking TEMPLATE (a rename: the new letters in ROLE_TABLE; a rewrite: the
rewritten statements in role form) and generating again.  Until then the
harness expected the N2 and B2 numerals (the bundle's length and CRC-32,
gone with the zero-state decoder and the bundle check of 2026-11-03) and a
three-argument reader_text.

Since 2026-11-06 (land D's harness) the primer is the chain build's a.py,
build/sheets/stage1/CASE/a.py (stage1/chain_v2.py make; CASE lower unless a
search chooses upper), overridable by --primer; and a search scores its
texts with the S2 token baked as that build's digits (build.json 's2' beside
the primer's a.py: the build's S2, read from build.json), not as the two letters 'S2': the
typed b.py carries the digits.  The working text keeps the name S2 (free,
never renamed), so put_back and the generator see the token.  The orders of
record are that build.json's 'orders'.  Before, PRIMER pointed at
build/changeset/stage1/lower/a.py, which no build writes any more.

Since 2026-11-08 (card 5 of PIPELINE-REVIEW-2026-11-08.md) the chain build's
folder is bootstrap/paths.CHAIN (SHEETS here is that name), and
build_record checks the build beside the primer with paths.fresh before it
gives its S2 and orders: a primer whose build.json was written with another
a.py stops the search (paths.Stale, a RuntimeError, so stage1/joint.py's
fallback to the frozen tuple on a missing build does not hide it)."""
import os
import re
import sys
from typing import Callable

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # bootstrap/
sys.path.insert(0, os.path.join(ROOT, 'stage1'))
sys.path.insert(0, os.path.join(ROOT, 'r2reader'))
import make_typed as M   # noqa: E402  (puts bootstrap/ on sys.path)
import reader_template as T   # noqa: E402
import paths as P   # noqa: E402  (bootstrap/paths.py, 2026-11-08: CHAIN, CHANGESET_RW, fresh)

READER = os.path.join(ROOT, 'r2reader', 'reader_lite_v1.py')
OUT = P.CHANGESET_RW
SHEETS = P.CHAIN       # the chain build, per case (stage1/chain_v2.py build)
CASES = P.CASES


def chain_primer(case: str = 'lower') -> str:
    """the chain build's a.py of the case (the default primer)."""
    return os.path.join(P.chain(case, SHEETS), 'a.py')


PRIMER = chain_primer('lower')
_S2_TOKEN = re.compile(rb'(?<![A-Za-z0-9_])S2(?![A-Za-z0-9_])')
BEGIN, END = '# BEGIN READER\n', '# END READER'
# The user functions that do I/O or mutate their arguments, kept in their
# order by the rewrites: fit_centre (moves the block in place), walk_blocks
# (grows its queue, moves its blocks, stores the residues), pose_frame (calls
# the finder on the frame globals).  Their letters are TEMPLATE's.  load_frame
# (role Load) is gone since land D's fold of 2026-11-06 (I16b inlined it into
# the frame loop; its open() is a builtin the rewrites treat as impure
# anyway); until then this tuple named it and impure_letters() failed on the
# folded TEMPLATE (the fold ran the searches through a scratch wrapper).
IMPURE_ROLES: tuple[str, ...] = ('Fit', 'Walk', 'Pose')


def impure_letters() -> tuple[str, ...]:
    """IMPURE_ROLES' letters of record in TEMPLATE (the starting text's names);
    a role TEMPLATE no longer has is refused by name, not by a bare KeyError."""
    gone = [r for r in IMPURE_ROLES if r not in T.LETTERS]
    assert not gone, ('IMPURE_ROLES names roles TEMPLATE no longer has: update rw/common.py', gone)
    return tuple(T.LETTERS[r] for r in IMPURE_ROLES)


def typed_of(path: str = READER) -> str:
    return M.reader_text(path)


def primer() -> bytes:
    return M.primer_of(open(PRIMER).read())


def build_record(primer_path: str | None = None) -> dict:
    """build.json beside the primer's a.py (the chain build the primer is of)."""
    d = os.path.dirname(os.path.abspath(primer_path or PRIMER))
    assert os.path.exists(os.path.join(d, 'build.json')), ('no build.json beside the primer: give --s2 and --orders', d)
    return P.fresh(d)                  # its files checked against it (2026-11-08)


def check_primer(primer_path: str | None = None) -> str:
    """paths.fresh on the chain build the primer's a.py sits in, when
    build.json is beside it (a --primer elsewhere has none) -> what was
    checked; so --s2 and --orders given on the command line skip no check."""
    d = os.path.dirname(os.path.abspath(primer_path or PRIMER))
    if not os.path.exists(os.path.join(d, 'build.json')):
        return f'{d}: no build.json beside the primer, not a chain build'
    return f'{P.rel(d)}: fresh ({P.freshness(d)[1]})'


def build_s2(primer_path: str | None = None) -> int:
    """the S2 digits of the primer's chain build."""
    return int(build_record(primer_path)['s2'])


def build_orders(primer_path: str | None = None) -> tuple[int, ...]:
    """the orders the primer's chain build chose."""
    return tuple(int(o) for o in build_record(primer_path)['orders'])


def baker(s2: int) -> Callable[[str | bytes], bytes]:
    """-> bake(text): the text (str or bytes) as bytes with its one S2 token
    replaced by the digits s2, the way the build types it (the typed text has
    no comments or string literal holding 'S2'; one textual occurrence is
    asserted, so the byte substitution is the token substitution)."""
    digits = str(int(s2)).encode()

    def bake(text: str | bytes) -> bytes:
        b = text.encode() if isinstance(text, str) else text
        out, k = _S2_TOKEN.subn(digits, b)
        assert k == 1, ('the text has not one S2 token', k)
        return out
    return bake


def put_back(typed: str, path: str = READER) -> str:
    """the file text with its typed region replaced by `typed` (the shared block
    re-inserted where it stood: at the region's head)."""
    f = open(path).read()
    head, rest = f.split(BEGIN, 1)
    region, tail = rest.split(END, 1)
    sh0 = region.index(M.SHARED_BEGIN)
    sh1 = region.index(M.SHARED_END) + len(M.SHARED_END) + 1
    assert sh0 == 0, 'the shared block is expected at the region head'
    new = head + BEGIN + region[sh0:sh1] + typed + END + tail
    assert typed_of_text(new) == typed
    return new


def typed_of_text(text: str) -> str:
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, '_probe.py')
    open(p, 'w').write(text)
    return typed_of(p)
