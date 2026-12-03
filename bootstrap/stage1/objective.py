"""objective.py -- the owner's key of the print, in one place (2026-11-09,
the review of phase 4 of bootstrap/PIPELINE-REVIEW-2026-11-08.md; the
owner's ruling of 2026-11-08 evening: "What matters is the total amount of
typed characters ... If there is a tie, making a.py smaller has
preference").

The key of a state is (typed total, a.py characters) on the print's case,
upper (PRINT_CASE): make_typed.cost's typed total (a.py's characters + the
data glyphs + the check glyphs per line) as built, then a.py's characters.
print_key() reads it from a build.json, a priced() dict of stage1/joint.py
(both carry typed_total and apy_chars), a {case: either} map (the print's
case is read, the other is a report), or a (typed_total, apy_chars) pair.

Two rules, side by side (2026-11-09):
  RULE, better(candidate, incumbent): the decision that LANDS.  A lower
    typed total wins; at an equal typed total the smaller a.py wins; equal
    both, the incumbent stays (a tie is not an improvement, it lands
    nothing).  joint.py --land, converge.py's lap to land (best()) and,
    with its own key, stage4/orders_d.choose decide by it.
  SEARCH_RULE, search_better(candidate, incumbent): the acceptance INSIDE a
    search, a phase of r2reader/changeset/rw/run_search.py and a move of
    joint.py's greedy (joint.decide).  better() holds, or the key is equal
    and the print's exact bits (cm2_enc.encode_int's bit length as built)
    are strictly lower: the bits are the proxy that leads to the next glyph
    boundary, so a move inside a boundary that lowers them stays accepted
    and two such moves can reach the next glyph.  A move that worsens the
    key, or ties it without lowering the exact bits, is refused.
make_typed.frontier's tie among order tuples (fewer orders) decides a.py's
tuple, a design input, not this key.
"""
from __future__ import annotations

PRINT_CASE: str = 'upper'       # the print's case (the owner, 2026-11-08 evening)
RULE: str = ("the print's typed total (upper, as built: a.py's characters + the data glyphs + the check glyphs "
             'per line) lower, or equal with a smaller a.py; equal both, the incumbent stays (the owner, '
             '2026-11-08 evening; one rule since 2026-11-09, stage1/objective.py); the lower case priced '
             'beside it as a report, never a constraint')

SEARCH_RULE: str = ("inside a search (a phase of run_search, a move of joint's greedy): the print's key better "
                    '(RULE without its tie), or the key equal and the print\'s exact bits strictly lower (the bits '
                    'the proxy toward the next glyph boundary); a worse key, or an equal one without lower exact '
                    'bits, refused; the landing decides by RULE (stage1/objective.py, 2026-11-09)')

Key = tuple[int, int]


def print_key(x) -> Key:
    """(typed total, a.py characters) of x: a build.json or priced() dict, a
    {case: such a dict} map (PRINT_CASE's), or a (typed_total, apy_chars) pair."""
    if isinstance(x, dict):
        if 'typed_total' in x:
            return (int(x['typed_total']), int(x['apy_chars']))
        return print_key(x[PRINT_CASE])
    a, b = x
    return (int(a), int(b))


def better(candidate, incumbent) -> bool:
    """True when candidate's key beats incumbent's: a lower typed total, or
    an equal one with a smaller a.py; equal both: False, the incumbent
    stays.  Either side may be anything print_key reads; a candidate None
    (no fixed point) never wins."""
    if candidate is None or (isinstance(candidate, dict) and 'typed_total' not in candidate
                             and candidate.get(PRINT_CASE) is None):
        return False
    c, i = print_key(candidate), print_key(incumbent)
    return c[0] < i[0] or (c[0] == i[0] and c[1] < i[1])


def _at(x):
    """The print's case of a {case: ...} map; x itself otherwise."""
    return x.get(PRINT_CASE) if isinstance(x, dict) and 'typed_total' not in x else x


def search_better(candidate, incumbent, candidate_bits: int | None = None,
                  incumbent_bits: int | None = None) -> bool:
    """SEARCH_RULE: better(candidate, incumbent), or an equal key with
    strictly lower exact bits.  The bits are given, or read as 'exact_bits'
    of the print's case of candidate and incumbent (priced() dicts); a
    candidate None never wins."""
    c, i = _at(candidate), _at(incumbent)
    if c is None:
        return False
    if better(c, i):
        return True
    if print_key(c) != print_key(i):
        return False
    cb = c['exact_bits'] if candidate_bits is None else candidate_bits
    ib = i['exact_bits'] if incumbent_bits is None else incumbent_bits
    return int(cb) < int(ib)
