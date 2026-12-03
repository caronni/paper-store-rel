#!/usr/bin/env python3
"""run_search_cv.py -- run_search_at.py's loop (ruling 32's rename-and-rewrite
search, rw/run_search.py's pieces, constrained: d kept out of module scope;
the 72 columns and q, k lifted by the owner's ruling of 2026-11-06) for the convergence of ruling 60 (2026-10-23): the reader text
of a staging tree (its S2 token left as the name S2; until 2026-11-03 its
N2/B2 were baked from the round's candidate c.py), scored by ideal cm2 bits
under the round's a.py (a stage-1 chain build with c.py as the content,
stage1/chain_v2.py) at the tuple that build chose.  The impure set is
rw/common.IMPURE_ROLES' letters in reader_template.TEMPLATE (section 20's
be, v, cb, fr; the roles since 2026-11-06).

  python run_search_cv.py --reader R.PY --bundle C.PY [--primer A.PY] [--orders 0,1,2,3,4,6] --out DIR
      [--workers N] [--case lower|upper] [--s2 DIGITS] [--phases P] [--sweeps W] [--rounds R]
      [--swaps 0|1] [--order-kinds 0|1]
Outputs in DIR: search.log, best_typed.py, search.json and steps.json
(run_search's), and
candidate_reader.py = R.PY with its typed region replaced by the winner
(rw/common.put_back: shared block and markers restored; a proposal, which
lands by re-marking reader_template.TEMPLATE and generating again).

Since 2026-11-06 (land D's harness): --primer defaults to the chain build's
build/sheets/stage1/CASE/a.py (rw/common.chain_primer, CASE lower), --orders
to that build's build.json 'orders', and every text is scored with its S2 token baked as that build.json's 's2' (--s2
overrides), as run_search.py does; the bounds --phases, --sweeps, --rounds
are run_search.py's (a dry run: --phases 1 --sweeps 1 --rounds 1).
Since 2026-11-07 the renames are the lab Searcher's with the binding swaps
(--swaps 0: without) and the rewrites include the order families
(--order-kinds 0: without), as in run_search.py.
Since 2026-11-08 (card 15 of PIPELINE-REVIEW-2026-11-08.md) the loop is
run_search.search, imported (this file kept a copy of it before), with this
file's START, names and END lines; the order tuple is passed to every handle
(ev has no default tuple; Handle's default was patched here before).
Since 2026-11-08 (card 16) it no longer patches make_typed's BUNDLE and
the_reader's default, which nothing of the reader search read (make_typed
refuses the assignment now); --bundle is recorded in summary.json and the
START line as before.
Since 2026-11-08 (card 18) DIR/steps.json is the step log of the winner's
moves (rw/steplog.py), its candidate_sha256 the sha256 of candidate_reader.py;
land_reader.py --replay DIR/steps.json [--r2reader R.PY's folder] replays it
on that folder's reader_template.py and gives candidate_reader.py byte for
byte.
Since 2026-11-09 (card 17) every phase is decided by the owner's key as
built (run_search.py's docstring: the print's typed total, upper, then
a.py's characters; equal both, kept only with strictly lower exact bits:
stage1/objective.search_better, since 2026-11-09), priced by stage1/joint.Pricer
on R.PY's tree (the template and frozen files of this file's tree, the
chain build of --primer when build.json is beside it, else
build/sheets/stage1/; --reader and --bundle as given); summary.json
carries typed_start and typed (both cases: typed_total, apy_chars, glyphs,
data_lines, exact_bits) and the rule (objective), the lower case a report
beside the decision; the END line says both.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'rw'))


sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)


def flags():
    p = cli.run_search_flags(cli.parser(__doc__))   # run_search.py's, which it reads when imported below
    p.add_argument('--reader', required=True, metavar='R.PY', help='the reader text of the staging tree')
    p.add_argument('--bundle', required=True, metavar='C.PY', help="the round's candidate c.py")
    return p


_p = flags()
A = cli.parse(_p, strict=__name__ == '__main__')   # before run_search's import, which opens its log
if A.out is None:
    _p.error('the following arguments are required: --out')
SRC = os.path.abspath(A.reader)
BUNDLE = os.path.abspath(A.bundle)
OUT = os.path.abspath(A.out)
import common as C   # noqa: E402

PRIMER = os.path.abspath(A.primer) if A.primer is not None else C.chain_primer(A.case)

C.READER = SRC   # (make_typed.BUNDLE, never read here, was patched too until 2026-11-08: card 16)
C.PRIMER = PRIMER
C.OUT = OUT
os.makedirs(OUT, exist_ok=True)
_typed_of, _put_back = C.typed_of, C.put_back
C.typed_of = lambda path=SRC: _typed_of(path)
C.put_back = lambda typed, path=SRC: _put_back(typed, path)

import run_search as RS   # noqa: E402  (after C.OUT: its log opens there; it reads --s2, --orders)

ORDERS, BAKE = RS.ORDERS, RS.BAKE
IMPURE_START = C.impure_letters()


def main() -> None:
    log = RS.log
    src = C.typed_of()
    primer = C.primer()
    cur, best, start, _, _ = RS.search(
        src, primer,
        lambda start: (f'START cv {SRC} {start:.3f} bits, glyphs/lines {RS.glyphs(start)}, typed bytes '
                       f'{len(BAKE(src))} (S2 baked {RS.S2}), primer {PRIMER} ({len(primer)} B), orders {ORDERS}, '
                       f'bundle {BUNDLE}, impure {IMPURE_START}, swaps {RS.SWAPS}, kinds {RS.KINDS}, '
                       f'bounds phases {RS.PHASES} sweeps {RS.SWEEPS} rounds {RS.ROUNDS}'),
        IMPURE_START, lambda names: f'names moved { {k: v for k, v in names.items() if k != v} }',
        pricer=RS.J.Pricer(RS.price_inputs(SRC, BUNDLE)))   # the owner's key on both cases (card 17, 2026-11-09)
    x = C.M.cm2_enc.encode_int(BAKE(cur), primer, ORDERS)
    x0 = C.M.cm2_enc.encode_int(BAKE(src), primer, ORDERS)
    moved = cur != src
    if moved:
        cand = C.put_back(cur)
        open(os.path.join(OUT, 'candidate_reader.py'), 'w').write(cand)
        RS.STEP_LOG.candidate(cand)   # the step log names the candidate it replays to (card 18)
    json.dump(dict(start_bits=start, bits=best, exact_bits_start=x0.bit_length(), exact_bits=x.bit_length(),
                   glyphs_start=-(-x0.bit_length() // 5), glyphs=-(-x.bit_length() // 5), moved=moved,
                   orders=list(ORDERS), primer=PRIMER, s2_baked=RS.S2, bundle=BUNDLE, reader=SRC,
                   typed_start=RS.PRICE_START, typed=RS.PRICE, objective=RS.J.SEARCH_RULE),
              open(os.path.join(OUT, 'summary.json'), 'w'), indent=1)
    log(f'END cv ideal {best:.3f} (start {start:.3f}, {best - start:+.3f}); exact bits {x0.bit_length()} -> '
        f'{x.bit_length()}, glyphs {-(-x0.bit_length() // 5)} -> {-(-x.bit_length() // 5)}; text moved {moved}; '
        f'priced as built {RS.J.report(RS.PRICE_START)} -> {RS.J.report(RS.PRICE)}')


if __name__ == '__main__':
    main()
