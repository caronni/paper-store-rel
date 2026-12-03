"""cli.py -- the command line of the bootstrap's builders (2026-11-08, card 1
of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding I1).

Until 2026-11-08 each builder read its flags with a home-made arg(): an
unknown or misspelt flag was ignored, and --help was no flag at all, so
`stage3/make_c.py --help` started the 8.5-hour search and `rebuild_v2.py
--help` began a rebuild.  Every builder now declares its flags on parser()
and reads them with parse():

  - an unknown flag, an abbreviated one, a missing value or a stray
    positional stops the run with the usage line on stderr, exit 2,
    before the builder's work begins (only its imports have run);
  - -h / --help prints the usage, the builder's docstring and its flags,
    exit 0, and writes nothing (nothing in the builder runs after it);
  - flags and positionals may be mixed in any order, as arg() allowed
    (parse_intermixed_args).

Every flag keeps the spelling and the default it had under arg() (a value
flag's default is the string arg() returned, which the builder converts as
before; a bare flag is store_true), and each tool keeps its own worker
default (this module unifies none of them).

A builder that reads its flags at import time and is also imported by
another script (stage3/make_c.py by stage3/lab/ladder/check_ladder.py and
lab/estimate/check_estimate.py, by make_c_cv.py until it left for the attic
on 2026-11-09; r2reader/changeset/rw/run_search.py by run_search_cv.py), or
re-imported by a spawned worker process as __mp_main__, calls
parse(p, strict=__name__ == '__main__'): when
it is not the script that was run, flags it does not know and --help are
ignored, as arg() ignored them, and the script that was run checks the
whole command line with its own parser.  The two flag sets such a pair
shares live here, so the script that was run can refuse an unknown flag and
answer --help before it imports the other (whose import may write: ev.py
compiles its cm2h.so when the library is missing or stale, run_search.py
opens its log): make_c_flags() and run_search_flags().
"""
import argparse
import os
import sys

BOOT = os.path.dirname(os.path.abspath(__file__))
HELP_FLAGS = ('-h', '--help')


def parser(doc: str | None = None, **kw) -> argparse.ArgumentParser:
    """A builder's parser: doc (the module docstring) as the --help text,
    kept as written; no abbreviated flags."""
    return argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter,
                                   allow_abbrev=False, **kw)


def parse(p: argparse.ArgumentParser, argv: list | None = None, strict: bool = True) -> argparse.Namespace:
    """argv (default sys.argv[1:]) by p.  strict: an unknown flag is an
    error (exit 2), --help prints and exits 0.  Not strict (a module
    imported by another builder): unknown flags and --help are skipped."""
    argv = sys.argv[1:] if argv is None else list(argv)
    if strict:
        return p.parse_intermixed_args(argv)
    return p.parse_known_intermixed_args([a for a in argv if a not in HELP_FLAGS])[0]


def make_c_flags(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """stage3/make_c.py's flags, read when it is imported (make_c_cv.py took them too until 2026-11-09)."""
    p.add_argument('--workers', default='6', help='default %(default)s')
    p.add_argument('--sweeps', default='12', help="M2's and M4's cap of sweeps, default %(default)s")
    p.add_argument('--passes', default='3', help='M2, M3, M4 repeated at most this often, default %(default)s')
    p.add_argument('--starts', default='fresh,tree,seeds', help='the starts after M1, default %(default)s')
    p.add_argument('--seeds', metavar='DIR', default=os.path.join(BOOT, 'stage3', 'seeds'),
                   help='past c.py texts, the starts\' memory, default %(default)s')
    p.add_argument('--dry', action='store_true', help='every output under build/stage3/dry/, none in stage3/')
    p.add_argument('--allow-length-check', action='store_true',
                   help="accepted and without effect since 2026-11-08 evening: the minifier's calibration "
                        "without the record's minified-g file is a stderr note and the 24,460 B length check, "
                        'a present file that differs stops the run')
    return p


def run_search_flags(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """r2reader/changeset/rw/run_search.py's flags, read when it is imported (run_search_cv.py takes them too)."""
    p.add_argument('--workers', default='4', help='default %(default)s')
    p.add_argument('--case', default='lower', help='the chain build whose primer, orders and S2 score, '
                                                   'default %(default)s')
    p.add_argument('--primer', metavar='A.PY', help="default the chain build's build/sheets/stage1/CASE/a.py")
    p.add_argument('--out', metavar='DIR', help='default bootstrap/build/changeset/rw/')
    p.add_argument('--s2', metavar='DIGITS', help="default the chain build's build.json 's2'")
    p.add_argument('--orders', metavar='0,1,...', help="default the chain build's build.json 'orders'")
    p.add_argument('--phases', default='12', help='rename + rewrite phases, default %(default)s')
    p.add_argument('--sweeps', default='8', help='rename sweeps per phase, default %(default)s')
    p.add_argument('--rounds', default='400', help='greedy rewrite steps per phase, default %(default)s')
    p.add_argument('--swaps', default='1', metavar='0|1', help='the binding swaps, default %(default)s')
    p.add_argument('--order-kinds', default='1', metavar='0|1', help='the order families, default %(default)s')
    return p
