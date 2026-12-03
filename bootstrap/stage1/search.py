"""search.py -- the rewrite search on a.py's own text (item 10) and the joint
name search (item 11) of the stage-1 change list of 2026-10-21; the pair
moves and the restarts added 2026-11-06 for the full convergence of that
night; on 2026-11-07 the reader priced as built, the final choice by the
exact total, the C mirror, the warm starts with their own rewrite passes,
the seeds and the kicks (the generator study of that night, the owner's
"don't gate by achieving line break only. every char can count").
Reproducible: no RNG anywhere, a fixed order of everything, the candidate
list frozen in template.CANDIDATES.

The objective is the TYPED TOTAL: a.py characters + data glyphs + 4 check
glyphs per data line (newlines not counted, as the record counts).  Every
character of a.py is typed raw, so a spelling that saves one character saves
one typed character; and a.py is the primer of the data lines, so its
spelling and its single-letter names move the data glyphs at no a.py cost.
Every map is priced as make_typed builds it: the data are the cm2 v2 state
x of the reader (make_typed.the_reader(inputs): r2reader/reader_lite_v1.py through
its e2e copy) with its S2 token baked for this a.py (S2 = E +
make_typed.top_level_at(reader), E the end of d, the slice a[:E], as
make_typed.with_slice does per program), the check code @R@ computed on that
baked text, and the loop bound first + C with C the data-line count of the
build (make_typed.pack's fixed point on the frozen spelling at the search
tuple, or on the base when none applies).  The search's GUIDE is the SMOOTH
total, a.py characters + bits/5 * (1 + 4/60) from the model's ideal code
length, scored by the cm2h.c mirror (stage3/lab/ev.py's Handle, the one ev
of the search module set since 2026-11-08, r2reader/changeset/rw/ev.py
before, one per worker and order tuple; the Python loop over cm2_enc.model,
ideal_bits(), stays as the reference and --python-model), so the descents
see no glyph or line step.  The DECISION is the EXACT total, every character
counted: chars + ceil(bits/5) glyphs + 4 x ceil(glyphs/60) checks, from
encode_int's state at the program's own fixed point of the loop bound
(exact_of(), make_typed.pack's search of the fixed points; the winner checked
against make_typed.pack itself): after the starts and the kicks, every map
the run priced at the search tuple is ranked by its floor, the least exact
total its ideal bits allow (exact_floor(): the glyphs of bits - EXACT_SLACK
and their lines; encode_int's state is never more than EXACT_SLACK bits
under the ideal length, checked on every map priced), then by its smooth
total, and priced exactly in that order until the next one's floor is above
the best exact total found (or equal to it with no lower smooth total); the
lowest exact total wins (ties to the lower smooth, then to the earlier
priced).  The coders' agreement is
checked once at start: cm2_enc against compressor-exploration/harness/
cm2lab.py and the typed d() (the long tuple), and the C mirror against
ideal_bits() at the search tuple on the map of record as built.  Every map
is priced once per run (a cache keyed by the edits, the letters and the
tuple), so a start, a kick or a pair round that revisits a map costs nothing.

Stages, per case:
  1. base -- the template (items 2, 3, 7), today's letters; the tuple the
     run would choose (make_typed.frontier: the typed total among the tuples
     whose R2 payload passes the printer's gates) is the tuple of the search;
     the frozen spelling of record (stage1/frozen_<case>.json, when its
     edits still apply to the template) is priced as the reference, and its
     exact total must equal make_typed.pack's;
  2. each rewrite candidate alone against the base (its gain, smooth and
     exact);
  3. greedy: the candidates in the order of their gains alone, each
     re-evaluated on the current text and taken when it lowers the smooth
     total (a candidate whose target an earlier one rewrote is skipped);
  4. names and rewrites from each start, each start's own edits and
     letters (the edits that no longer apply dropped in order, the letters
     made legal role by role: a role whose letter clashes with an earlier
     role of its scope takes the first legal letter of the reader's order,
     below).  The starts, in this order, a start whose program repeats an
     earlier one's dropped:
       frozen    the frozen spelling of record, its edits and its letters;
       <other>   the other case's frozen letters on the frozen edits (the
                 roles are the same);
       seeds     every stage1/seeds/*.json (--seeds DIR) in name order:
                 past (edits, letters) maps, this run's winner added at its
                 end into FREEZE/seeds/ (--freeze-dir; not with --dry);
       greedy    the greedy's edits and the letters of record, only when
                 none of the above exists;
     each run to convergence by the descent below, then stage 5 on it; the
     lowest smooth total after stage 5 is the incumbent (ties to the
     earlier start).  The descent:
       single moves: coordinate descent over the roles (template.ROLES, d
         fixed), every legal letter for the role and the swap with the one
         conflicting role holding it, the best taken when it lowers the
         total; passes until none changes (at most MAXPASS);
       pair moves, once the single moves no longer gain: every role present
         priced alone at every letter but its own, legal or not (the move
         table; a clash still prices, only the pair must be legal); every
         two single moves of two different roles ordered by the sum of
         their gains alone (role and letter order breaking ties), the
         first PAIRCAP legal pairs not priced before evaluated (the ones
         priced before come free), the best taken when it lowers the
         total, and the descent goes back to single moves; at most
         MAXROUNDS pair rounds per descent;
  5. (per start and per kick) the rewrite candidates again on the renamed
     text: each one not taken is tried, each one taken is tried removed,
     until nothing changes; then the descent once more (singles and pairs)
     and the rewrite pass again if anything moved;
  6. kicks from the incumbent (in place of the cold restarts base, winners,
     frequency and reversed of 2026-11-06): kick j re-letters the k =
     KICK_SIZES[j % 3] roles of the highest-regret cells of the incumbent's
     move table (each role at its best cell, the cells by their smooth
     total; the first j // 3 such roles skipped, so the kicks reach further
     down the table), a holder of a new letter given the kicked role's old
     one (a swap), the rest made legal around them, then the descent and
     stage 5; kept when it lowers the incumbent's smooth total (the move
     table is then the new incumbent's); KICKS kicks (KICKS_FAST with
     --fast, --kicks N to set);
  7. the exact choice above, among every map priced (the starts', the
     kicks' and the last descents' moves included);
  8. the frontier on the final text (reported; make_typed chooses per run).
--fast: no pair moves and KICKS_FAST kicks (the starts and stage 5 as
above).  --dry DIR: search.json and the reader copy under DIR, nothing
written to stage1/ (no frozen file, no seed).
Output: build/stage1/<case>/search.json (--build DIR: DIR/<case>/); with
--freeze also stage1/frozen_<case>.json (--freeze-dir DIR: DIR/frozen_<case>.json;
the edits, the letters and the record, and since 2026-11-08 inputs, the
path and sha256 of template.py, the reader and the bundle the search ran
on; since 2026-11-09 also the history[] and the joint record of the frozen
file read (--frozen's), which joint.py --land writes and a re-freeze
dropped before: write_frozen), which make_typed.py reads; the winner added to seeds/ beside the frozen
file (stage1/seeds/, FREEZE/seeds/ with --freeze-dir; not with --dry).
The inputs (since 2026-11-08, card 16 of PIPELINE-REVIEW-2026-11-08.md,
finding I2): one stage1/inputs.Inputs from the flags, the tree's files but
for the ones given, passed to every function that reads or writes one
(run, frozen_of_record, load_seeds, add_seed, start_maps; make_typed's
the_reader and spelling_inputs); search_v2.py, which patched make_typed's
globals and this module's HERE from the environment, was no longer needed
and left for the attic on 2026-11-09 (card 25, ARCHIVE-INDEX-2026-11-09.md):
  --bundle PATH        the R2 content (default stage3/c.py): the frontier's payload;
  --reader PATH        the reader's source (default r2reader/reader_lite_v1.py);
  --frozen PATH        this case's spelling of record (default stage1/frozen_CASE.json);
  --other-frozen PATH  the other case's (default stage1/frozen_OTHER.json), its letters a start;
  --seeds DIR          the seed maps read (default stage1/seeds/);
  --build DIR          search.json's home DIR/CASE/ and the reader copy (default build/stage1/);
  --freeze-dir DIR     where --freeze writes frozen_CASE.json and the winner's seed (default stage1/).
--dry DIR is --build DIR with nothing frozen and no seed written.  An
assignment to HERE or SEEDS, what search_v2.py did before, is refused
(inputs.seal).
Usage: python search.py --case lower|upper [--freeze] [--fast] [--workers 4]
       [--kicks N] [--dry DIR] [--python-model] [--bundle PATH] [--reader PATH]
       [--frozen PATH] [--other-frozen PATH] [--seeds DIR] [--build DIR] [--freeze-dir DIR]
"""
import concurrent.futures as cf
import dataclasses
import hashlib
import importlib.util
import io
import json
import math
import os
import sys
import time
import tokenize
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EV = os.path.join(ROOT, 'stage3', 'lab', 'ev.py')   # the cm2h.c mirror's handle (rw/ev.py is its shim, 2026-11-08)
LABSET = os.path.join(ROOT, 'r2reader', 'changeset', 'rw', 'labset.py')   # the module set's loader (card 15)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'compressor-exploration', 'harness'))
import template as T  # noqa: E402
import make_typed as M  # noqa: E402
import cli  # noqa: E402  (bootstrap/cli.py, on the path through make_typed; 2026-11-08: unknown flags refused)
import inputs as I  # noqa: E402  (stage1/inputs.py, 2026-11-08: the Inputs, card 16)
import paths  # noqa: E402  (bootstrap/paths.py: MAKE_TYPED, the default build)

SMOOTH = (1 + 4 / 60) / 5           # typed characters per bit of x (glyphs + their checks)
EPS = 1e-6
MAXPASS = 4                         # single-move passes per round of the descent
PAIRCAP = 400                       # pairs newly priced per pair round
MAXROUNDS = 6                       # pair rounds per descent
KICKS = 12                          # kicks from the incumbent (stage 6)
KICKS_FAST = 4                      # the same with --fast
KICK_SIZES = (2, 3, 4)              # roles re-lettered per kick, in turn
EXACT_SLACK = 3.0                   # a margin, not a bound: ideal - encode_int bits measured at most 1.81
                                    # (2026-11-07 dry run, 32 maps); exact_choice asserts it every run
EXACT_BATCH = 32                    # maps priced exactly per batch of the exact choice
MAXBYTES = 16384                    # the mirror's handle: data + primer (3.1 KB + 0.8 KB)
_W: dict[str, Any] = {}

Letters = dict[str, str]
Job = tuple[list[str], Letters, tuple[int, ...], bool]
Result = dict[str, Any]


def ideal_bits(data: bytes, primer: bytes, orders: tuple[int, ...]) -> float:
    """The reference: the ideal code length from cm2_enc.model, in Python."""
    tot = 0.0
    for y, p0, p1 in M.cm2_enc.model(data, primer, orders):
        tot += math.log2((p0 + p1) / (p1 if y else p0))
    return tot


def _labset() -> Any:
    """rw/labset.py as sys.modules['labset'] (the one a later `import labset` of the rw shims returns)."""
    m = sys.modules.get('labset')
    if m is None:
        spec = importlib.util.spec_from_file_location('labset', LABSET)
        m = importlib.util.module_from_spec(spec)
        sys.modules['labset'] = m
        spec.loader.exec_module(m)
    return m


def _ev() -> Any:
    """stage3/lab/ev.py as sys.modules['ev'], through rw/labset.use (no sys.path change): since
    2026-11-09 the one module object joint.py's `import ev` (the rw shim) gives too, whichever
    runs first in the process; until then it was loaded by path a second time, as 'lab_ev'."""
    if 'ev' not in _W:
        m = sys.modules.get('ev')
        if m is None:
            m = _labset().use('ev')
        assert os.path.realpath(getattr(m, '__file__', None) or '') == os.path.realpath(EV), \
            ("sys.modules['ev'] is not stage3/lab/ev.py", getattr(m, '__file__', None))
        _W['ev'] = m
    return _W['ev']


def mirror_bits(data: bytes, primer: bytes, orders: tuple[int, ...]) -> float:
    """The ideal code length from the cm2h.c mirror; one handle per tuple and
    process, the tuple always passed (ev.py has no default tuple since 2026-11-08)."""
    hs = _W.setdefault('handles', {})
    h = hs.get(orders)
    if h is None:
        h = hs[orders] = _ev().Handle(MAXBYTES, tuple(orders))
    return h.bits(data, primer)


def model_bits(data: bytes, primer: bytes, orders: tuple[int, ...]) -> float:
    return mirror_bits(data, primer, orders) if _W['mirror'] else ideal_bits(data, primer, orders)


def _init(case: str, C: int, mirror: bool, tok: str) -> None:
    """A process's state: the reader with its S2 token (passed, so a worker
    reads no file), the build's data-line count C, the model."""
    _W.update(case=case, tok=tok, text=tok, alpha=T.ALPHABETS[case], C=C, mirror=mirror, readers={})


def reader_as_built(E: int) -> tuple[bytes, str, int]:
    """The reader b.py carries behind a.py's slice a[:E]: S2 = E +
    top_level_at baked (make_typed.with_slice), the check code on that text.
    -> (its bytes, R, S2)."""
    got = _W['readers'].get(E)
    if got is None:
        rd, s2 = M.with_slice(_W['tok'], E)
        got = _W['readers'][E] = (rd.encode(), M.check(0, rd, _W['alpha']), s2)
    return got


def program(edits: list[str], letters: Letters, orders: tuple[int, ...],
            C: int | None = None) -> tuple[str, bytes]:
    """The a.py make_typed builds for this map at C data lines (the build's C
    when None), and the reader it codes. -> (a.py, the reader's bytes)."""
    text = T.typed_text(edits, letters, _W['case'], orders)
    first = T.first_data_line(T.apply_edits(edits))
    E = T.bake(text, 0, 0, 'xxxx')[2]
    raw, R, _ = reader_as_built(E)
    prog, _, _ = T.bake(text, len(raw), first + (_W['C'] if C is None else C), R)
    return prog, raw


def exact_of(edits: list[str], letters: Letters, orders: tuple[int, ...]) -> Result:
    """The exact total as make_typed.pack takes it: c0 the line count of the
    program at C = 1, then every C in c0-1..c0+1 whose program codes to
    exactly C lines (a fixed point of the loop bound), the cheapest kept
    (ties to the lower C, as pack's strict comparison does); none is
    recorded as no_fixed_point, its total the largest one tried."""
    def attempt(C: int) -> tuple[int, int, int, int]:
        prog, raw = program(edits, letters, orders, C)
        x = M.cm2_enc.encode_int(raw, prog.strip().encode(), orders)
        G = len(M.b32(x, _W['alpha']))
        lines = -(-G // M.PAYLOAD)
        return lines, G, x.bit_length(), M.chars(prog) + G + M.CHECK * lines

    c0 = attempt(1)[0]
    best: Result | None = None
    worst = 0
    for C in range(max(1, c0 - 1), c0 + 2):
        lines, G, xb, total = attempt(C)
        worst = max(worst, total)
        if lines == C and (best is None or total < best['exact']):
            best = dict(glyphs=G, lines=C, xbits=xb, exact=total)
    return best or dict(glyphs=None, lines=None, xbits=None, exact=worst, no_fixed_point=True)


def built_exact(r: Result) -> int | None:
    """A result's exact total for a record: None when the map has no fixed
    point of the loop bound (exact_of's number then is no build's)."""
    return None if r.get('no_fixed_point') else r['exact']


def evaluate(job: Job) -> Result:
    edits, letters, orders, exact = job
    prog, raw = program(edits, letters, orders)
    ch = M.chars(prog)
    bits = model_bits(raw, prog.strip().encode(), orders)
    r = dict(chars=ch, bits=bits, smooth=ch + bits * SMOOTH)
    if exact:
        r.update(exact_of(edits, letters, orders))
    return r


def as_built(edits: list[str], letters: Letters, orders: tuple[int, ...]) -> Result:
    """make_typed's own path for one map at one tuple (the frontier's: the
    builder, the slice, with_slice, pack's fixed point). -> its numbers."""
    spec = dict(case=_W['case'], edits=edits, letters=letters)
    build = M.builder(spec, orders)
    s0, s1 = build(1, 1, 'xxxx')[2]
    reader, s2 = M.with_slice(_W['tok'], s1 - s0)
    p = M.pack(reader, build, _W['alpha'], orders)
    return dict(C=p['C'], total=M.cost(p), chars=M.chars(p['prog']), glyphs=len(M.b32(p['x'], _W['alpha'])),
                xbits=p['x'].bit_length(), s2=s2, R=p['R'], loop_bound=p['first'] + p['C'])


class Search:
    def __init__(self, case: str, workers: int, C: int, mirror: bool) -> None:
        self.case = case
        self.ex = cf.ProcessPoolExecutor(workers, initializer=_init, initargs=(case, C, mirror, _W['tok']))
        self.log: list[Any] = []
        self.cache: dict[tuple, Result] = {}
        self.evals = 0

    @staticmethod
    def key(edits: list[str], letters: Letters, orders: tuple[int, ...]) -> tuple:
        return tuple(edits), tuple(letters[r] for r in T.ROLES), tuple(orders)

    def priced(self, edits: list[str], letters: Letters, orders: tuple[int, ...]) -> bool:
        return self.key(edits, letters, orders) in self.cache

    def many(self, jobs: list[Job]) -> list[Result]:
        """The results of the jobs; each map is evaluated once per run (an
        exact job re-evaluates a map priced smooth only)."""
        need: dict[tuple, Job] = {}
        for e, m, o, x in jobs:
            k = self.key(e, m, o)
            r = self.cache.get(k)
            if (r is None or (x and 'exact' not in r)) and (k not in need or (x and not need[k][3])):
                need[k] = (e, m, o, x)
        keys = list(need)
        for k, r in zip(keys, self.ex.map(evaluate, [need[k] for k in keys], chunksize=1)):
            self.cache[k] = r
        self.evals += len(keys)
        return [self.cache[self.key(e, m, o)] for e, m, o, _ in jobs]

    def one(self, edits: list[str], letters: Letters, orders: tuple[int, ...],
            exact: bool = False) -> Result:
        return self.many([(edits, letters, orders, exact)])[0]


def present_roles(text: str) -> list[str]:
    names = {t.string for t in tokenize.generate_tokens(io.StringIO(text).readline)
             if t.type == tokenize.NAME}
    return [r for r in T.ROLES if r in names and r not in T.FIXED]


def partners_of(conf: set[tuple[str, str]]) -> dict[str, set[str]]:
    """role -> the roles it must not share a letter with."""
    return {r: {b if a == r else a for a, b in conf if r in (a, b)} for r in T.ROLES}


def names_pass(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...],
               cur: Result) -> tuple[Letters, Result, list[dict]]:
    text = T.apply_edits(edits)
    conf = T.conflicts(text)
    partners = partners_of(conf)
    changes = []
    for r in present_roles(text):
        moves = []
        for L in T.LETTERS:
            if L == letters[r]:
                continue
            m = dict(letters)
            m[r] = L
            if T.valid_letters(text, m, conf):
                moves.append((f'{r} {letters[r]}->{L}', m))
                continue
            holders = [x for x in partners[r] if letters[x] == L]
            if len(holders) == 1:
                m[holders[0]] = letters[r]
                if T.valid_letters(text, m, conf):
                    moves.append((f'{r} {letters[r]}->{L} (swap with {holders[0]})', m))
        res = S.many([(edits, m, orders, False) for _, m in moves])
        if not res:
            continue
        i = min(range(len(res)), key=lambda i: (res[i]['smooth'], i))
        if res[i]['smooth'] < cur['smooth'] - EPS:
            changes.append(dict(move=moves[i][0], gain=round(res[i]['smooth'] - cur['smooth'], 3)))
            letters, cur = moves[i][1], res[i]
    return letters, cur, changes


def move_table(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...],
               roles: list[str]) -> dict[tuple[str, str], float]:
    """(role, letter) -> the smooth total with that one role moved, for every
    role given and every letter but its own, legal or not (a clash renames
    two bindings alike, the text still prices; the table only orders the
    pairs, and only legal maps are ever taken)."""
    cells, jobs = [], []
    for r in roles:
        for L in T.LETTERS:
            if L != letters[r]:
                m = dict(letters)
                m[r] = L
                cells.append((r, L))
                jobs.append((edits, m, orders, False))
    return {c: x['smooth'] for c, x in zip(cells, S.many(jobs))}


def pair_pass(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...],
              cur: Result, cap: int = PAIRCAP) -> tuple[Letters, Result, dict]:
    """One round of pair moves: the cap legal pairs by the sum of their single
    gains, the best taken when it lowers the total."""
    text = T.apply_edits(edits)
    conf = T.conflicts(text)
    part = partners_of(conf)
    roles = present_roles(text)
    n0 = S.evals
    tab = move_table(S, edits, letters, orders, roles)
    n_table = S.evals - n0
    base = cur['smooth']
    rank = {r: i for i, r in enumerate(roles)}
    sing = sorted((s - base, rank[r], L, r) for (r, L), s in tab.items())
    est = sorted((sing[i][0] + sing[j][0], i, j) for i in range(len(sing))
                 for j in range(i + 1, len(sing)) if sing[i][3] != sing[j][3])

    def legal(r: str, L: str, s: str, Mv: str) -> bool:
        for x in part[r]:
            if (Mv if x == s else letters[x]) == L:
                return False
        for x in part[s]:
            if (L if x == r else letters[x]) == Mv:
                return False
        return True

    moves: list[tuple[float, str, Letters]] = []
    new = 0
    for e, i, j in est:
        if new >= cap:
            break
        (_, _, L, r), (_, _, Mv, s) = sing[i], sing[j]
        if not legal(r, L, s, Mv):
            continue
        m = dict(letters)
        m[r], m[s] = L, Mv
        if not S.priced(edits, m, orders):
            new += 1
        moves.append((e, f'{r} {letters[r]}->{L} + {s} {letters[s]}->{Mv}', m))
    res = S.many([(edits, m, orders, False) for _, _, m in moves])
    out = dict(table_priced=n_table, pairs=len(moves), pairs_priced=new, taken=None)
    if not res:
        return letters, cur, out
    k = min(range(len(res)), key=lambda k: (res[k]['smooth'], k))
    out['best'] = dict(move=moves[k][1], gain=round(res[k]['smooth'] - base, 3),
                       alone_sum=round(moves[k][0], 3))
    if res[k]['smooth'] < base - EPS:
        assert T.valid_letters(text, moves[k][2], conf), moves[k][1]
        out['taken'] = out['best']
        return moves[k][2], res[k], out
    return letters, cur, out


def descend(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...],
            cur: Result, pairs: bool, tag: str) -> tuple[Letters, Result, list[list[dict]], list[dict]]:
    """Single moves to convergence, then a pair round; a pair taken sends the
    descent back to single moves (at most MAXROUNDS pair rounds)."""
    singles: list[list[dict]] = []
    rounds: list[dict] = []
    for _ in range(MAXROUNDS):
        for _ in range(MAXPASS):
            letters, cur, ch = names_pass(S, edits, letters, orders, cur)
            singles.append(ch)
            print(f'{tag} names pass {len(singles)}:', ch, round(cur['smooth'], 2), flush=True)
            if not ch:
                break
        if not pairs:
            break
        letters, cur, pr = pair_pass(S, edits, letters, orders, cur)
        rounds.append(pr)
        print(f'{tag} pair round {len(rounds)}:', pr, round(cur['smooth'], 2), flush=True)
        if not pr['taken']:
            break
    return letters, cur, singles, rounds


def reader_order() -> list[str]:
    """The letters by their count as one-letter names in the reader, then by
    their count in its whole text, then alphabetical."""
    text = _W['text']
    one = {L: 0 for L in T.LETTERS}
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type == tokenize.NAME and t.string in one:
            one[t.string] += 1
    return sorted(T.LETTERS, key=lambda L: (-one[L], -text.count(L), L))


def legalize(text: str, want: Letters, order: list[str], pref: list[str]) -> Letters:
    """A legal map near want: the roles in order, each its wanted letter when
    no earlier role of its scope holds it, else the first legal letter of
    pref; the roles absent from the text keep the letters of record."""
    conf = T.conflicts(text)
    part = partners_of(conf)
    m = dict(T.BASE_LETTERS)
    m.update(T.FIXED)
    done = set(T.FIXED)
    for r in order:
        for L in [want.get(r)] + pref:
            if L in T.LETTERS and all(m[x] != L for x in part[r] if x in done):
                m[r] = L
                break
        done.add(r)
    assert T.valid_letters(text, m, conf), want
    return m


def frozen_of_record(inp: I.Inputs, case: str) -> dict | None:
    """The frozen spelling of record (inp.frozen_of(case), make_typed's
    frozen_<case>.json by default), or None."""
    path = inp.frozen_of(case)
    if not os.path.exists(path):
        return None
    s = json.load(open(path))
    rec = dict(path=os.path.relpath(path, ROOT), edits=s['edits'],
               letters={r: s['letters'].get(r, T.BASE_LETTERS[r]) for r in T.ROLES})
    try:
        text = T.apply_edits(s['edits'])
    except (AssertionError, KeyError) as e:
        rec.update(applies=False, why=f'its edits do not apply to the template: {e!r}')
        return rec
    rec.update(applies=True, valid=T.valid_letters(text, rec['letters']))
    return rec


def rewrite_pass(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...],
                 cur: Result) -> tuple[list[str], Result, list[dict]]:
    """Stage 5: add any candidate not taken, remove any taken, best first,
    until nothing lowers the total."""
    log = []
    while True:
        trials = []
        for cid, _, fn in T.CANDIDATES:
            if cid in edits:
                e = [x for x in edits if x != cid]
                try:
                    T.apply_edits(e)
                except AssertionError:
                    continue
                trials.append((f'-{cid}', e))
            elif fn(T.apply_edits(edits)) is not None:
                trials.append((f'+{cid}', edits + [cid]))
        trials = [(n, e) for n, e in trials if T.valid_letters(T.apply_edits(e), letters)]
        res = S.many([(e, letters, orders, False) for _, e in trials])
        if not res:
            return edits, cur, log
        i = min(range(len(res)), key=lambda i: (res[i]['smooth'], i))
        if res[i]['smooth'] >= cur['smooth'] - EPS:
            return edits, cur, log
        log.append(dict(move=trials[i][0], gain=round(res[i]['smooth'] - cur['smooth'], 3)))
        edits, cur = trials[i][1], res[i]


def applicable(edits: list[str]) -> tuple[list[str], list[str]]:
    """The edits that still apply, in their order (one the candidates no
    longer hold, or whose target an earlier one rewrote, dropped).
    -> (kept, dropped)."""
    kept, dropped = [], []
    for e in edits:
        try:
            T.apply_edits(kept + [e])
            kept.append(e)
        except AssertionError:
            dropped.append(e)
    return kept, dropped


def load_seeds(inp: I.Inputs) -> list[dict]:
    """inp.seeds/*.json (stage1/seeds/) in name order: past (edits, letters) maps."""
    if not os.path.isdir(inp.seeds):
        return []
    out = []
    for fn in sorted(os.listdir(inp.seeds)):
        if fn.endswith('.json'):
            s = json.load(open(os.path.join(inp.seeds, fn)))
            out.append(dict(name=f'seed {fn[:-5]}', edits=s['edits'], letters=s['letters']))
    return out


def seed_name(case: str, edits: list[str], letters: Letters) -> str:
    """<case>-<the first 16 hex digits of the sha256 of the map>."""
    blob = json.dumps(dict(edits=edits, letters={r: letters[r] for r in T.ROLES}), sort_keys=True)
    return f'{case}-{hashlib.sha256(blob.encode()).hexdigest()[:16]}'


def add_seed(inp: I.Inputs, case: str, edits: list[str], letters: Letters, record: dict) -> str | None:
    """The run's winner into seeds/ beside the frozen file's home (inp.freeze:
    stage1/ itself, or --freeze-dir, so a staging run
    writes into its staging directory and never into the tree's
    stage1/seeds/), with a line in its README; None when the folder holds it
    already."""
    name = seed_name(case, edits, letters)
    home = os.path.join(inp.freeze, 'seeds')
    path = os.path.join(home, name + '.json')
    if os.path.exists(path):
        return None
    os.makedirs(home, exist_ok=True)
    json.dump(dict(case=case, edits=edits, letters={r: letters[r] for r in T.ROLES},
                   source='search.py', record=record), open(path, 'w'), indent=1)
    with open(os.path.join(home, 'README.md'), 'a') as f:
        ex = record.get('final_exact')
        f.write(f'- {name}.json: search.py, {time.strftime("%Y-%m-%d %H:%M")}, {case}, '
                + (f'exact {ex:,}, ' if isinstance(ex, int) else 'no fixed point, ') + f'{len(edits)} edits.\n')
    return name


CARRIED: tuple[str, ...] = ('history', 'joint')   # the keys a re-freeze keeps (since 2026-11-09)


def write_frozen(path: str, spec: dict, carried_from: str | None) -> dict:
    """spec written to path as frozen_<case>.json, with the keys CARRIED
    (joint.py --land's history[] and its joint record) of carried_from, the
    frozen file of record the run read, when it holds them (since
    2026-11-09: a re-freeze dropped them before).  -> what was written."""
    out = dict(spec)
    if carried_from and os.path.isfile(carried_from):
        old = json.load(open(carried_from))
        out.update({k: old[k] for k in CARRIED if k in old})
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    json.dump(out, open(path, 'w'), indent=1)
    return out


def start_maps(inp: I.Inputs, case: str, greedy_edits: list[str], frozen: dict | None,
               orders: tuple[int, ...]) -> list[dict]:
    """The starts of stage 4, in the docstring's order, each its own edits
    (those that apply) and letters (made legal); a start whose program
    repeats an earlier one's is dropped."""
    pref = reader_order()
    raw: list[tuple[str, list[str], Letters]] = []
    if frozen is not None and frozen['applies']:
        raw.append(('frozen', frozen['edits'], frozen['letters']))
    other = frozen_of_record(inp, 'lower' if case == 'upper' else 'upper')
    if other is not None:
        on = frozen['edits'] if frozen is not None and frozen['applies'] else greedy_edits
        raw.append((f'{"lower" if case == "upper" else "upper"} letters', on, other['letters']))
    for s in load_seeds(inp):
        raw.append((s['name'], s['edits'], s['letters']))
    if not raw:
        raw.append(('greedy', greedy_edits, dict(T.BASE_LETTERS)))
    out, seen = [], {}
    for name, e, want in raw:
        kept, dropped = applicable(e)
        text = T.apply_edits(kept)
        want = {r: want.get(r, T.BASE_LETTERS[r]) for r in T.ROLES}
        m = want if T.valid_letters(text, want) else legalize(text, want, present_roles(text), pref)
        prog = program(kept, m, orders)[0]
        if prog in seen:
            continue
        seen[prog] = name
        out.append(dict(name=name, edits=kept, letters=m, dropped=dropped,
                        relettered=sorted(r for r in present_roles(text) if m[r] != want[r])))
    return out


def polish(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...], cur: Result,
           pairs: bool, tag: str) -> tuple[list[str], Letters, Result, dict]:
    """The descent, then stage 5 (the rewrite pass; if it moved, the descent
    and the rewrite pass once more)."""
    letters, cur, sl, pl = descend(S, edits, letters, orders, cur, pairs, tag)
    after_descent = cur['smooth']
    edits, cur, re_log = rewrite_pass(S, edits, letters, orders, cur)
    print(f'{tag} rewrite re-pass:', re_log, flush=True)
    if re_log:
        letters, cur, sl2, pl2 = descend(S, edits, letters, orders, cur, pairs, f'{tag} again')
        sl, pl = sl + sl2, pl + pl2
        edits, cur, re2 = rewrite_pass(S, edits, letters, orders, cur)
        re_log += re2
    return edits, letters, cur, dict(names=sl, pairs=pl, rewrite_repass=re_log,
                                     after_descent=round(after_descent, 3))


def kick(S: Search, edits: list[str], letters: Letters, orders: tuple[int, ...], cur: Result,
         j: int, pref: list[str]) -> tuple[Letters, list[str]]:
    """Kick j: the incumbent's move table, each role at its best cell, the
    roles by that cell's smooth total (role order breaking ties); the first
    j // len(KICK_SIZES) skipped, the next KICK_SIZES[j % len] re-lettered to
    their cells, a role of their scope holding a new letter given the kicked
    role's old one (a swap), the rest made legal around them (legalize).
    -> (the map, the moves)."""
    text = T.apply_edits(edits)
    roles = present_roles(text)
    tab = move_table(S, edits, letters, orders, roles)
    rank = {r: i for i, r in enumerate(roles)}
    best: dict[str, tuple[float, int, str]] = {}
    for (r, L), s in tab.items():
        c = (s, T.LETTERS.index(L), L)
        if r not in best or c < best[r]:
            best[r] = c
    order = sorted(roles, key=lambda r: (best[r][0], rank[r]))
    k, skip = KICK_SIZES[j % len(KICK_SIZES)], j // len(KICK_SIZES)
    picked = order[skip:skip + k]
    part = partners_of(T.conflicts(text))
    want, holders = dict(letters), []
    for r in picked:
        want[r] = best[r][2]
    for r in picked:                                # a holder of the new letter takes the old one (a swap)
        for x in sorted(part[r]):
            if x not in picked and x not in holders and want[x] == want[r]:
                want[x] = letters[r]
                holders.append(x)
    m = legalize(text, want, picked + holders + [r for r in roles if r not in picked and r not in holders], pref)
    moves = [f'{r} {letters[r]}->{m[r]}' for r in roles if m[r] != letters[r]]
    return m, moves


def exact_floor(r: Result) -> int:
    """The least exact total a map's ideal bits allow: the glyphs of
    bits - EXACT_SLACK, their check lines, the map's characters."""
    G = math.ceil((r['bits'] - EXACT_SLACK) / 5)
    return r['chars'] + G + M.CHECK * -(-G // M.PAYLOAD)


def exact_choice(S: Search, orders: tuple[int, ...]) -> tuple[list[str], Letters, Result, dict]:
    """Stage 7: every legal map priced at the search tuple, by its floor and
    then its smooth total, priced exactly in that order until the next one
    cannot beat the best exact total found (its floor above it, or equal to
    it with no lower smooth total). -> the winner and the record."""
    cands = sorted((exact_floor(r), r['smooth'], i, k) for i, (k, r) in enumerate(S.cache.items())
                   if k[2] == tuple(orders))
    conf: dict[tuple, Any] = {}

    def legal(k: tuple) -> bool:
        if k[0] not in conf:
            text = T.apply_edits(list(k[0]))
            conf[k[0]] = (text, T.conflicts(text))
        text, c = conf[k[0]]
        return T.valid_letters(text, dict(zip(T.ROLES, k[1])), c)

    def beaten(c: tuple) -> bool:
        return best is not None and (c[0], c[1]) >= best[0]

    best: tuple | None = None
    priced, illegal, i, slack = 0, 0, 0, math.inf
    while i < len(cands) and not beaten(cands[i]):
        batch = []
        while i < len(cands) and len(batch) < EXACT_BATCH and not beaten(cands[i]):
            k = cands[i][3]
            i += 1
            if legal(k):
                batch.append((list(k[0]), dict(zip(T.ROLES, k[1]))))
            else:
                illegal += 1
        res = S.many([(e, m, orders, True) for e, m in batch])
        priced += len(batch)
        for (e, m), r in zip(batch, res):
            if r.get('no_fixed_point'):
                continue
            slack = min(slack, r['xbits'] - r['bits'])
            c = ((r['exact'], r['smooth']), e, m, r)
            if best is None or c[0] < best[0]:
                best = c
    assert best is not None, 'no map priced at the search tuple has a fixed point'
    assert slack >= -EXACT_SLACK, ('encode_int below the ideal bits by more than EXACT_SLACK', slack)
    _, e, m, r = best
    rec = dict(priced_exact=priced, illegal_skipped=illegal, maps_at_tuple=len(cands),
               min_exact_minus_ideal_bits=round(slack, 3), lowest_floor=cands[0][0],
               chosen=dict(smooth=round(r['smooth'], 3), exact=r['exact'], xbits=r['xbits'],
                           glyphs=r['glyphs'], lines=r['lines']))
    return e, m, r, rec


def agreement(case: str, orders: tuple[int, ...], edits: list[str], letters: Letters) -> dict:
    """The coders once: cm2_enc (the encoder make_typed uses), the
    exploration's cm2lab mirror and the typed d() decoding it, at the long
    tuple on the base map as built; and the C mirror against ideal_bits() at
    the search tuple on the given map as built, with the time of each (and
    of a whole smooth evaluation each way)."""
    import cm2lab
    prog, raw = program([], dict(T.BASE_LETTERS), T.LONG_TUPLE)
    pr = prog.strip().encode()
    x1 = M.cm2_enc.encode_int(raw, pr, T.LONG_TUPLE)
    x2 = cm2lab.encode_x(cm2lab.model(raw, pr, orders=T.LONG_TUPLE))
    d = M.defs(prog)['d']
    rt = d(x1, pr) == raw
    prog, raw = program(edits, letters, orders)
    pr = prog.strip().encode()
    t = time.perf_counter()
    ib = ideal_bits(raw, pr, orders)
    t_py = time.perf_counter() - t
    mirror_bits(raw, pr, orders)                  # the handle made
    t = time.perf_counter()
    for _ in range(20):
        cb = mirror_bits(raw, pr, orders)
    t_c = (time.perf_counter() - t) / 20
    keep = _W['mirror']
    job = (edits, letters, orders, False)
    _W['mirror'] = False
    t = time.perf_counter()
    evaluate(job)
    e_py = time.perf_counter() - t
    _W['mirror'] = True
    t = time.perf_counter()
    for _ in range(20):
        evaluate(job)
    e_c = (time.perf_counter() - t) / 20
    _W['mirror'] = keep
    ok = x1 == x2 and rt and abs(ib - cb) < 1e-6
    return dict(cm2_enc_equals_cm2lab=x1 == x2, typed_d_round_trip=rt, exact_bits_long=x1.bit_length(),
                search_tuple=list(orders), python_ideal_bits=round(ib, 6), mirror_bits=round(cb, 6),
                mirror_minus_python=cb - ib, model_s=dict(python=round(t_py, 4), mirror=round(t_c, 5),
                                                          speedup=round(t_py / t_c, 1)),
                evaluate_s=dict(python=round(e_py, 4), mirror=round(e_c, 5), speedup=round(e_py / e_c, 1)),
                ok=ok)


def run(inp: I.Inputs, case: str, workers: int, freeze: bool, fast: bool | None = None,
        kicks: int | None = None, dry: str | None = None, mirror: bool = True) -> None:
    """The search of case on the Inputs inp (since 2026-11-08, card 16; the
    module globals of make_typed before).  fast None: --fast as given on the
    command line (search_v2.py passed its own argv through without the
    flag, until it left for the attic on 2026-11-09).  dry: inp's build
    replaced by dry, nothing frozen, no seed."""
    if fast is None:
        fast = '--fast' in sys.argv[1:]
    if kicks is None:
        kicks = KICKS_FAST if fast else KICKS
    if dry:
        inp = dataclasses.replace(inp, build=os.path.abspath(dry))
        freeze = False
    os.makedirs(inp.build, exist_ok=True)
    inp.check_template(T)
    t0 = time.time()
    tok, _, _ = M.the_reader(inp)
    _init(case, 0, mirror, tok)
    letters = dict(T.BASE_LETTERS)
    base_spec = dict(case=case, edits=[], letters=letters)
    rows, ch = M.frontier(base_spec, tok, open(inp.bundle, 'rb').read(), M.R2_PAGES_BOUND)
    orders = tuple(ch['orders'])
    frontier0 = [{k: v for k, v in r.items() if k not in ('packed', 'reader')} for r in rows]
    print('base frontier:', [(tuple(r['orders']), r['total'], r.get('r2_pages')) for r in frontier0],
          '-> search tuple', orders, flush=True)
    frozen = frozen_of_record(inp, case)
    use = frozen if frozen and frozen['applies'] and frozen['valid'] else None
    ref = as_built(use['edits'], use['letters'], orders) if use else as_built([], letters, orders)
    _W['C'] = ref['C']
    print(f'the build\'s C at {orders} ({"frozen" if use else "base"} as built):', ref, flush=True)
    agree = agreement(case, orders, use['edits'] if use else [], use['letters'] if use else letters)
    print('coder agreement:', agree, flush=True)
    assert agree['ok'], agree
    S = Search(case, workers, ref['C'], mirror)
    base = S.one([], letters, orders, True)
    print('base', base, flush=True)
    if use:
        frozen.update(S.one(frozen['edits'], frozen['letters'], orders, True), as_built=ref)
        assert frozen['exact'] == ref['total'], ('the search prices the frozen map off the build', frozen, ref)
    print('frozen of record:', frozen and {k: v for k, v in frozen.items() if k != 'letters'}, flush=True)

    # 2. each candidate alone
    alone = []
    jobs = [(cid, [cid]) for cid, _, fn in T.CANDIDATES if fn(T.TEMPLATE) is not None]
    res = S.many([(e, letters, orders, True) for _, e in jobs])
    for (cid, _), r in zip(jobs, res):
        alone.append(dict(id=cid, what=T.CAND[cid][1], chars=r['chars'] - base['chars'],
                          smooth=round(r['smooth'] - base['smooth'], 3),
                          exact=None if built_exact(r) is None or built_exact(base) is None
                          else r['exact'] - base['exact']))
    print('alone:', [(a['id'], a['smooth'], a['exact']) for a in alone], flush=True)

    # 3. greedy
    edits, cur, greedy = [], base, []
    for a in sorted(alone, key=lambda a: (a['smooth'], a['id'])):
        if a['smooth'] >= 0:
            break
        e = edits + [a['id']]
        try:
            text = T.apply_edits(e)
        except AssertionError:
            greedy.append(dict(id=a['id'], taken=False, why='target rewritten by an earlier one'))
            continue
        if not T.valid_letters(text, letters):
            greedy.append(dict(id=a['id'], taken=False, why='letters invalid'))
            continue
        r = S.one(e, letters, orders)
        g = round(r['smooth'] - cur['smooth'], 3)
        if r['smooth'] < cur['smooth'] - EPS:
            edits, cur = e, r
            greedy.append(dict(id=a['id'], taken=True, gain=g))
        else:
            greedy.append(dict(id=a['id'], taken=False, gain=g))
    after_rewrite = S.one(edits, letters, orders, True)
    print('after the rewrite greedy:', edits, after_rewrite, flush=True)
    t3 = time.time()

    # 4 and 5. names and rewrites from each start
    starts = start_maps(inp, case, edits, frozen, orders)
    restarts, best = [], None
    for st in starts:
        c0 = S.one(st['edits'], st['letters'], orders, True)
        ts = time.time()
        e, m, c, lg = polish(S, st['edits'], st['letters'], orders, c0, not fast, st['name'])
        restarts.append(dict(start=st['name'], edits_start=st['edits'], letters_start=st['letters'],
                             dropped=st['dropped'], relettered=st['relettered'],
                             start_smooth=round(c0['smooth'], 3), start_exact=built_exact(c0),
                             final_smooth=round(c['smooth'], 3), edits=e, letters=m, **lg,
                             wall_s=round(time.time() - ts, 1)))
        print(f'start {st["name"]}: {c0["smooth"]:.2f} (exact {built_exact(c0)}) -> {lg["after_descent"]:.2f}'
              f' -> {c["smooth"]:.2f}', flush=True)
        if best is None or c['smooth'] < best[2]['smooth'] - EPS:
            best = (e, m, c, st['name'])
    edits, letters, cur, best_start = best
    after_names = S.one(edits, letters, orders, True)
    print(f'best start: {best_start}', after_names, flush=True)
    t4 = time.time()

    # 6. kicks from the incumbent
    pref = reader_order()
    kick_log = []
    for j in range(kicks):
        tk = time.time()
        m0, moves = kick(S, edits, letters, orders, cur, j, pref)
        c0 = S.one(edits, m0, orders)
        e, m, c, lg = polish(S, edits, m0, orders, c0, not fast, f'kick {j}')
        kept = c['smooth'] < cur['smooth'] - EPS
        kick_log.append(dict(kick=j, size=KICK_SIZES[j % len(KICK_SIZES)], moves=moves,
                             start_smooth=round(c0['smooth'], 3), final_smooth=round(c['smooth'], 3),
                             incumbent=round(cur['smooth'], 3), kept=kept, **lg,
                             wall_s=round(time.time() - tk, 1)))
        print(f'kick {j} {moves}: {c0["smooth"]:.2f} -> {c["smooth"]:.2f} against {cur["smooth"]:.2f}'
              + (' KEPT' if kept else ''), flush=True)
        if kept:
            edits, letters, cur = e, m, c
    after_kicks = S.one(edits, letters, orders, True)
    print('after the kicks', edits, after_kicks, flush=True)
    t6 = time.time()

    # 7. the exact choice
    edits, letters, final, choice = exact_choice(S, orders)
    check = as_built(edits, letters, orders)
    assert check['total'] == final['exact'], ('the exact choice is priced off the build', final, check)
    choice.update(as_built=check, smooth_incumbent=dict(smooth=round(after_kicks['smooth'], 3),
                                                         exact=built_exact(after_kicks)))
    print('exact choice:', choice, flush=True)
    print('final', edits, final, flush=True)
    if frozen and 'exact' in frozen:
        print(f'against the frozen spelling of record: {final["exact"] - frozen["exact"]:+d} exact, '
              f'{final["smooth"] - frozen["smooth"]:+.2f} smooth', flush=True)

    # 8. the frontier on the final text
    fin = [dict(orders=list(o), **S.one(edits, letters, o, True)) for o in T.FRONTIER]
    S.ex.shutdown()
    rec = dict(case=case, fast=fast, model='mirror' if mirror else 'python', coder_agreement=agree,
               search_tuple=list(orders), build_C=ref['C'], base_frontier=frontier0, frozen_of_record=frozen,
               base=base, alone=alone, greedy=greedy, after_rewrite=after_rewrite,
               restarts=restarts, best_start=best_start, after_names=after_names,
               kicks=kick_log, after_kicks=after_kicks, exact_choice=choice,
               final=final, final_frontier_unpacked=fin, evaluations=S.evals,
               wall_s=dict(to_greedy=round(t3 - t0, 1), starts=round(t4 - t3, 1), kicks=round(t6 - t4, 1),
                           total=round(time.time() - t0, 1)),
               bounds=dict(MAXPASS=MAXPASS, PAIRCAP=PAIRCAP, MAXROUNDS=MAXROUNDS, KICKS=kicks,
                           KICK_SIZES=list(KICK_SIZES), EXACT_SLACK=EXACT_SLACK),
               note='smooth = chars + bits*(1+4/60)/5 from ideal bits at the build\'s C; exact = chars + G + '
                    '4*ceil(G/60) at the program\'s own fixed point of the loop bound, the reader as built '
                    '(S2 and R baked per program)')
    out = os.path.join(inp.build, case)
    os.makedirs(out, exist_ok=True)
    spec = dict(case=case, edits=edits, letters=letters,
                record=dict(base_exact=built_exact(base), after_rewrite_exact=built_exact(after_rewrite),
                            after_names_exact=built_exact(after_names), after_kicks_exact=built_exact(after_kicks),
                            final_exact=built_exact(final),
                            frozen_of_record_exact=built_exact(frozen) if frozen and 'exact' in frozen else None,
                            search_tuple=list(orders), alone=alone, greedy=greedy,
                            fast=fast, best_start=best_start,
                            restarts=[dict(start=x['start'], final_smooth=x['final_smooth'])
                                      for x in restarts],
                            kicks=[dict(kick=x['kick'], final_smooth=x['final_smooth'], kept=x['kept'])
                                   for x in kick_log],
                            exact_choice=dict(priced=choice['priced_exact'], chosen=choice['chosen'])),
                inputs=M.spelling_inputs(inp))    # since 2026-11-08 (card 6): template, reader, bundle sha256
    json.dump(rec, open(os.path.join(out, 'search.json'), 'w'), indent=1)
    fz = os.path.join(inp.freeze, f'frozen_{case}.json')
    if freeze:                            # history[] and joint kept from the file of record (2026-11-09)
        write_frozen(fz, spec, inp.frozen_of(case))
    seeded = None if dry else add_seed(inp, case, edits, letters, spec['record'])
    print(f'wrote {out}/search.json' + (f' and {os.path.relpath(fz, inp.root)}' if freeze else '')
          + (f' and seeds/{seeded}.json' if seeded else '')
          + f'  [{rec["wall_s"]["total"]} s, {S.evals} evaluations]')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--case', default='lower', help='lower or upper, default %(default)s')
    p.add_argument('--workers', type=int, default=4, help='default %(default)s')
    p.add_argument('--freeze', action='store_true', help='also write frozen_CASE.json (into stage1/ or --freeze-dir)')
    p.add_argument('--fast', action='store_true', help='no pair moves, KICKS_FAST kicks')
    p.add_argument('--kicks', type=int, metavar='N', help='the kicks, default KICKS (KICKS_FAST with --fast)')
    p.add_argument('--dry', metavar='DIR', help='search.json and the reader copy under DIR, nothing frozen')
    p.add_argument('--python-model', action='store_true', help='the Python model in place of the cm2h.c mirror')
    # the Inputs (2026-11-08, card 16): every input a flag, the tree's file by default
    p.add_argument('--bundle', metavar='PATH', help='the R2 content, default stage3/c.py')
    p.add_argument('--reader', metavar='PATH', help="the reader's source, default r2reader/reader_lite_v1.py")
    p.add_argument('--frozen', metavar='PATH', help="this case's spelling of record, default stage1/frozen_CASE.json")
    p.add_argument('--other-frozen', metavar='PATH',
                   help="the other case's spelling (its letters a start), default stage1/frozen_OTHER.json")
    p.add_argument('--seeds', metavar='DIR', help='the seed maps read, default stage1/seeds/')
    p.add_argument('--build', metavar='DIR', help="search.json's home DIR/CASE/ and the reader copy, "
                                                  'default build/stage1/')
    p.add_argument('--freeze-dir', metavar='DIR', help="where --freeze writes frozen_CASE.json and the winner's "
                                                       'seed, default stage1/')
    return p


def inputs_of(a) -> I.Inputs:
    """The Inputs of search.py's flags: the tree's files but for the ones given."""
    other = 'lower' if a.case == 'upper' else 'upper'
    return I.Inputs.tree(ROOT, build=a.build if a.build is not None else paths.MAKE_TYPED, bundle=a.bundle,
                         reader=a.reader, frozen={a.case: a.frozen, other: a.other_frozen}, seeds=a.seeds,
                         freeze=a.freeze_dir)


I.seal(__name__, ('HERE', 'SEEDS'), 'pass an inputs.Inputs to run() (card 16 of PIPELINE-REVIEW-2026-11-08.md)')

if __name__ == '__main__':
    a = cli.parse(flags())
    run(inputs_of(a), a.case, a.workers, a.freeze, a.fast, a.kicks, a.dry, not a.python_model)
