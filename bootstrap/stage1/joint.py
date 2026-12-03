"""joint.py -- the joint letter-transposition stage over a.py and the reader
together (the study proposal of 2026-11-06 night, "A joint
letter-transposition stage over a.py and the reader together": measured on
the upper case, 9,323 -> 9,288 exact bits, six swaps, typed 2,736 -> 2,725).

Neither side's search can make this move.  search.py changes one role or a
pair of roles of a.py against a fixed reader; run_search(_cv).py changes one
binding of the reader against a fixed a.py.  A transposition x <-> y of two
lowercase letters, applied to BOTH texts at once, keeps the context a.py
gives the reader (a.py is the reader's primer) while moving every name of
both: the study found eighteen such moves that gain jointly, each of which
costs 15 to 52 bits on one side alone.

A move, for each pair of letters of POOL (a-z without d, a.py's decoder and
the one module-level name the reader may not bind, and without l, the
typed-subset rule; run_search's pool and its RESERVED):
  - a.py's side: the permutation x <-> y of the values of the frozen letter
    map (stage1/frozen_<case>.json 'letters' over template.ROLES); every
    single-letter name of a.py is a role, so this is the token swap of the
    text; template.valid_letters holds (a permutation keeps the shares);
  - the reader's side: every binding spelled x or y, in every scope, renamed
    to the other through r2reader/changeset/rw/names2.rename, which proves
    it (each occurrence re-resolves to its own binding, builtins stay, no
    two bindings merge, no keyword argument is renamed); the reader's text
    is common.typed_of(), the region of r2reader/reader_lite_v1.py with the
    name S2 left in.
The score is the reader's code length under the swapped a.py as primer, the
way make_typed builds the pair: S2 baked by make_typed.with_slice (a.py's
slice length + the offset of the reader's top-level code), the reader's
check code re-baked (make_typed.check(0, reader)), and the loop bound
first + C at make_typed.pack's fixed point.  Screening: the C mirror
(rw/ev.Handle, cm2h.c) at the current state's C, every pair, in --workers
processes.  Decision: the screened candidates that lower the mirror bits,
best first, are packed by make_typed.pack (the exact coder,
cm2_enc.encode_int, at the fixed point of C) and the first the owner's key
takes is taken; at most EXACT_TRIES a round.  Rounds until no move is taken.
The key (since 2026-11-09, card 17 of PIPELINE-REVIEW-2026-11-08.md, the
owner's ruling of 2026-11-08 evening; until then the first candidate whose
(exact bits, mirror bits at its own fixed point) was below the current
one's was taken, a proxy): both cases priced as built (Pricer: the
searched case's pair as above; the other case's frozen letters under the
move's composite permutation when the reader moved, as --land stages it,
else as they are, packed with the same reader), and a candidate is taken
when the print's typed total (upper; a.py characters + data glyphs + the
check glyphs per line, make_typed.cost) is lower, or equal with a smaller
a.py, or, the key equal, when the print's exact bits are strictly lower
(decide(), stage1/objective.search_better, SEARCH_RULE: the bits are the
proxy that leads to the next glyph boundary, so a move inside a boundary
that lowers them is taken; a worse key, or an equal one without lower
exact bits, is not).  The mirror bits order the screened candidates.  The
landing (--land, below) decides by the strict rule, objective.better
(RULE): an equal key lands nothing.  The lower case is priced beside
every decision as a report (the log, joint.json 'priced' and the moves'
and tries' 'typed', search.json 'typed_start' and 'typed'), never a
constraint; a --case lower run is decided by upper's key the same way.

The impure functions of rw/common.IMPURE_ROLES (Walk is the single letter
q) are not kept out: run_search's renames move them too and track them by
the module-level name map, and run_search_cv re-derives them from
reader_template's letters; `kept_out` of run() can add letters.

Output (proposals; joint.py never writes a.py, the frozen files, the
reader of record or reader_template.py, but under --land, below, since
2026-11-08 night):
  BUILD/joint/frozen_<case>.joint.json  the frozen file with the
      transposed letters and a 'joint' record (make_typed.py --frozen takes
      it; it lands by joint.py --land); in --freeze-dir when given, else
      since 2026-11-09 in the chain build's joint/ folder (--build's,
      build/sheets/stage1/joint/ by default, created as needed), a build
      output: until 2026-11-09 the default was the tracked stage1/, so a
      run without --land wrote into the tree; since 2026-11-08 its inputs
      are this run's (make_typed.spelling_inputs: template.py, the reader
      of record, the bundle), not the frozen file's;
  DIR/best_typed.py      the reader's typed region (S2 as the name), as
      run_search writes it: land_reader.py --winner;
  DIR/candidate_reader.py  reader_lite_v1.py with that region
      (common.put_back), as run_search_cv writes it;
  DIR/search.json        run_search's shape: 'names' (every module-level
      name of the starting text -> its final spelling; land_reader --search
      cross-checks it; c.py's inherited names follow it), 'primer' the chain
      build's a.py (land_reader finds the chain build by it), bits;
  DIR/joint.json         the record: the start and the result (ideal, exact
      bits, glyphs, lines, typed total, loop bound, reader code, S2), the
      moves, the rounds, the round trip, the audit;
  DIR/joint.log.

  PYTHONPATH=src:. python bootstrap/stage1/joint.py --case upper|lower --out DIR [--workers N]
      [--frozen PATH] [--reader PATH] [--bundle PATH] [--build DIR] [--freeze-dir DIR]
The inputs (since 2026-11-08, card 16 of PIPELINE-REVIEW-2026-11-08.md,
finding I2): one stage1/inputs.Inputs from the flags, the tree's files but
for the ones given, passed to inputs(), run() and write(): --frozen the
spelling read (default stage1/frozen_CASE.json), --reader the reader's
source (default r2reader/reader_lite_v1.py, rw/common.READER), --bundle the
R2 content its record names (default stage3/c.py), --build the chain build
whose CASE/build.json gives the orders and whose a.py search.json names
(default build/sheets/stage1/, bootstrap/paths.CHAIN), --freeze-dir the
directory the proposal frozen_CASE.joint.json is written to (default
since 2026-11-09 BUILD/joint/, build/sheets/stage1/joint/, made as needed;
stage1/ until then; run()'s letters_path still overrides it).  Only
--land writes the tree's frozen files.

  PYTHONPATH=src:. python bootstrap/stage1/joint.py --land [PROPOSAL] --out DIR [--case upper|lower]
      [--workers N] [--freeze-dir DIR] [--reader PATH] [--bundle PATH] [--build DIR] [--r2reader DIR]
--land (since 2026-11-08 night, card 20 of PIPELINE-REVIEW-2026-11-08.md,
hand step 5; the landing was by hand before: the proposal renamed into
frozen_<case>.json, both cases rebuilt, the lanes run).  Without PROPOSAL
the joint search of --case runs first (seconds on a converged tree), its
proposal written into DIR, never into the frozen files' folder.  The two
frozen files read and landed are FREEZE-DIR/frozen_lower.json and
frozen_upper.json (default stage1/'s; --frozen is refused with --land).
In order, each step refusing the landing with the frozen files untouched:
  1. the proposal against the current tree and build, both cases: its
     inputs (card 6's key) are the tree's now; each case's chain build
     (--build) is fresh, of that case's frozen file, and types what the
     current texts pack to at its orders (the exact typed totals as
     built); the proposal's edits, its letters (the frozen ones under its
     permutation) and its start are that state's;
  2. a proposal with no transposition lands nothing;
  3. staging in DIR/land/ only: both candidate frozen files (the proposal
     for its case; for the other case, when the reader moved, its letters
     under the same permutation, since the reader of record carries one
     letter set), then for both cases `chain_v2.py build CASE` (make_typed,
     its proofs, the pages) and `chain_v2.py e2e CASE`, with the reader
     candidate when the proposal moves the reader;
  4. the decision on the staged builds: the print's typed total (upper)
     lower, or equal with a smaller a.py (the owner's ruling of
     2026-11-08 evening; stage1/objective.better: equal both, nothing
     lands); the lower case reported beside it;
  5. a proposal that moves the reader: land_reader.py --winner
     best_typed.py --search search.json --write into --r2reader (default
     bootstrap/r2reader/), its lanes on the proposal case's staged build
     DIR/land/build/CASE (it restores its files when a lane fails);
  6. the two frozen files written, each with the history[] of the file it
     replaces carried and one entry appended (date, the proposal's path
     and sha256, its moves, the typed totals and a.py sizes before and
     after for both cases, the rule, the landing's inputs in card 6's
     form) and the inputs key refreshed.
The chain build is then stale (bootstrap/status.py says so; `chain_v2.py
build` remakes it).  DIR/land.json records the decision either way.  Exit
0 landed, 3 nothing to land (no move, or no gain for the print), 1 refused
by a check or a failed step.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from typing import Callable

HERE: str = os.path.dirname(os.path.abspath(__file__))
ROOT: str = os.path.dirname(HERE)                                   # bootstrap/
RW: str = os.path.join(ROOT, 'r2reader', 'changeset', 'rw')
for _p in (HERE, RW):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import common as C          # noqa: E402  (rw/common: the reader's typed text, put_back, the chain build)
import ev                   # noqa: E402  (rw/ev: the C mirror of cm2; stage3/lab/ev.py through rw's shim, 2026-11-08)
import names2 as nm         # noqa: E402  (rw/names2: the scope-exact rename and its proof; stage3/lab/names2.py)
import cli                  # noqa: E402  (bootstrap/cli.py, on the path through make_typed, 2026-11-08)
import inputs as I          # noqa: E402  (stage1/inputs.py, 2026-11-08: the Inputs, card 16)
import paths as P           # noqa: E402  (bootstrap/paths.py: CHAIN, chain())
import objective as O       # noqa: E402  (stage1/objective.py, 2026-11-09: print_key and better, the one rule)

M = C.M                     # stage1/make_typed
T = M.T                     # stage1/template

Letters = dict[str, str]
RESERVED: tuple[str, ...] = ('d', 'l')     # a.py's decoder (template.FIXED, run_search.RESERVED); the l rule
POOL: tuple[str, ...] = tuple(c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in RESERVED)
MAX_BYTES: int = 12000      # the mirror's buffer (run_search.MAXB)
EPS_BITS: float = 1e-9
EXACT_TRIES: int = 8        # screened candidates packed exactly per round before the round gives up


# ---- the two sides of a move ----------------------------------------------------
def swap_letters(letters: Letters, x: str, y: str) -> Letters:
    """a.py's side: the frozen map's values permuted by x <-> y."""
    tau = {x: y, y: x}
    return {r: tau.get(c, c) for r, c in letters.items()}


def swap_reader(reader: str, x: str, y: str) -> str:
    """The reader's side: every binding spelled x or y, in every scope, renamed
    to the other by names2.rename (which proves the rename; nm.Unsound when it
    cannot hold).  The text unchanged when neither letter is bound."""
    tau = {x: y, y: x}
    m = {b: tau[b[1]] for b in nm.table(reader) if b[1] in tau}
    return nm.rename(reader, m) if m else reader


def compose(perm: dict[str, str], x: str, y: str) -> dict[str, str]:
    """The composite permutation after one more transposition (perm[c]: the
    letter that the start's letter c is spelled with now)."""
    tau = {x: y, y: x}
    return {c: tau.get(v, v) for c, v in perm.items()}


def check_transposed(old: str, new: str, perm: dict[str, str]) -> None:
    """The proof of the composite on the reader: the same program up to the
    binding names (names2.strip_names), and every occurrence of a non-builtin
    binding spelled with the start's letter c now spelled perm[c]."""
    assert nm.strip_names(old) == nm.strip_names(new), 'the reader changed beyond its names'
    a, b = nm.bindings(old)[0], nm.bindings(new)[0]
    assert len(a) == len(b), 'occurrence count'
    for (_, k0, n0, b0), (_, k1, n1, b1) in zip(a, b):
        assert k0 == k1
        want = n0 if b0[0] == 'builtin' else perm.get(n0, n0)
        assert n1 == want, (n0, n1, want, b0)


def module_names(old: str, new: str) -> dict[str, str]:
    """Every module-level name of old -> its spelling in new (run_search's
    'names'; the occurrences align one to one across a rename)."""
    a, b = nm.bindings(old)[0], nm.bindings(new)[0]
    assert len(a) == len(b)
    out: dict[str, str] = {}
    for (_, _, n0, b0), (_, _, n1, _) in zip(a, b):
        if b0[0] == 0:
            assert out.setdefault(n0, n1) == n1
    return out


# ---- the pair as make_typed builds it ------------------------------------------
@dataclass(frozen=True)
class Context:
    case: str
    edits: tuple[str, ...]
    orders: tuple[int, ...]

    @property
    def alpha(self) -> str:
        return T.ALPHABETS[self.case]

    def builder(self, letters: Letters) -> Callable:
        return M.builder(dict(case=self.case, edits=list(self.edits), letters=letters), self.orders)


def baked_reader(ctx: Context, build: Callable, reader: str) -> tuple[str, int]:
    """The reader with S2 baked for this a.py (make_typed.with_slice) -> (text, S2)."""
    s0, s1 = build(1, 1, 'xxxx')[2]
    return M.with_slice(reader, s1 - s0)


def program_at(ctx: Context, letters: Letters, reader: str, data_lines: int) -> tuple[str, str]:
    """a.py and the baked reader at a given C (the screening's pair: the reader's
    check code re-baked, the loop bound first + data_lines) -> (a.py, reader)."""
    build = ctx.builder(letters)
    rb, _ = baked_reader(ctx, build, reader)
    prog = build(len(rb.encode()), data_lines, M.check(0, rb, ctx.alpha))[0]
    return prog, rb


@dataclass
class Point:
    """One state at make_typed.pack's fixed point."""
    ideal_bits: float           # the C mirror at the fixed point
    exact_bits: int             # cm2_enc.encode_int's bit length
    glyphs: int
    data_lines: int
    typed_total: int            # a.py characters + data glyphs + 4 per line (make_typed.cost)
    apy_chars: int
    loop_bound: int
    reader_code: str
    s2: int
    prog: str
    reader_baked: str

    def key(self) -> tuple[int, float]:
        return (self.exact_bits, self.ideal_bits)

    def summary(self) -> dict:
        return {k: v for k, v in asdict(self).items() if k not in ('prog', 'reader_baked')}


def exact_point(ctx: Context, letters: Letters, reader: str, h: ev.Handle) -> Point:
    """The pair packed by make_typed.pack (the fixed point of C, the exact coder)."""
    build = ctx.builder(letters)
    rb, s2 = baked_reader(ctx, build, reader)
    p = M.pack(rb, build, ctx.alpha, ctx.orders)
    return Point(ideal_bits=h.bits(rb.encode(), M.primer_of(p['prog'])), exact_bits=p['x'].bit_length(),
                 glyphs=len(M.b32(p['x'], ctx.alpha)), data_lines=p['C'], typed_total=M.cost(p),
                 apy_chars=M.chars(p['prog']), loop_bound=p['first'] + p['C'], reader_code=p['R'],
                 s2=s2, prog=p['prog'], reader_baked=rb)


def round_trip(ctx: Context, pt: Point) -> bool:
    """The swapped a.py's d decodes the swapped reader: d from a.py's slice
    a[:E] run on cm2_enc's state of the reader under a.py, and the reader's
    code is the one a.py asserts."""
    lines = pt.prog.split('\n')
    end = M.slice_end(lines)
    ns: dict = {}
    exec(compile(pt.prog[:end], 'a.py[:E]', 'exec'), ns)
    primer = M.primer_of(pt.prog)
    x = M.cm2_enc.encode_int(pt.reader_baked.encode(), primer, ctx.orders)
    out = ns['d'](x, primer)
    return out == pt.reader_baked.encode() and f"'{M.check(0, out.decode(), ctx.alpha)}'" in lines[-2]


# ---- screening, in worker processes ---------------------------------------------
_W: dict = {}


def _init(ctx: Context) -> None:
    _W['ctx'] = ctx
    _W['h'] = ev.Handle(MAX_BYTES, ctx.orders)


def _screen(job: tuple[Letters, str, int, str, str]) -> tuple[float | None, str, str, str]:
    """-> (mirror bits of the joint move at the current C, or None; x; y; why None)."""
    letters, reader, data_lines, x, y = job
    try:
        r2 = swap_reader(reader, x, y)
    except (nm.Unsound, SyntaxError) as e:
        return None, x, y, f'unsound: {e}'
    l2 = swap_letters(letters, x, y)
    if r2 == reader and l2 == letters:
        return None, x, y, 'neither text has the letters'
    prog, rb = program_at(_W['ctx'], l2, r2, data_lines)
    return _W['h'].bits(rb.encode(), M.primer_of(prog)), x, y, ''


class Screener:
    def __init__(self, ctx: Context, workers: int) -> None:
        self.workers = workers
        if workers > 1:
            self.ex: ProcessPoolExecutor | None = ProcessPoolExecutor(workers, initializer=_init,
                                                                      initargs=(ctx,))
        else:
            self.ex = None
            _init(ctx)

    def screen(self, jobs: list[tuple]) -> list[tuple[float | None, str, str, str]]:
        if self.ex is None:
            return [_screen(j) for j in jobs]
        return list(self.ex.map(_screen, jobs, chunksize=max(1, len(jobs) // (4 * self.workers))))

    def close(self) -> None:
        if self.ex is not None:
            self.ex.shutdown()


# ---- the inputs -----------------------------------------------------------------
def frozen_path(inp: I.Inputs, case: str) -> str:
    return inp.frozen_of(case)


def proposal_path(inp: I.Inputs, case: str) -> str:
    """The letters' proposal, in inp.freeze (main()'s default since 2026-11-09: the chain build's joint/,
    a build output; stage1/ until then); never over the frozen file."""
    return os.path.join(inp.freeze, f'frozen_{case}.joint.json')


def proposal_dir(build: str) -> str:
    """The proposal's default folder without --land (since 2026-11-09): the
    chain build's joint/ (build/sheets/stage1/joint/ for bootstrap/paths.CHAIN),
    a build output, so a run without --land writes nothing in the tree."""
    return os.path.join(os.path.abspath(build), 'joint')


def primer_path(inp: I.Inputs, case: str) -> str:
    """The chain build's a.py of the case (inp.build: build/sheets/stage1/ by default)."""
    return os.path.join(P.chain(case, inp.build), 'a.py')


def inputs(case: str, inp: I.Inputs) -> tuple[Context, Letters, str, dict]:
    """-> (context, the frozen letters, the reader's typed text, the frozen file),
    of the Inputs inp (since 2026-11-08, card 16; the tree's files, named by
    the module and by rw/common's globals, before).  The orders: the chain
    build's (build.json beside its a.py), else the frozen search's tuple."""
    inp.check_template(T)
    spec = M.load_spec(case, frozen_path(inp, case))
    assert spec.get('frozen'), f'{frozen_path(inp, case)} does not apply to the template: run search.py first'
    frozen = json.load(open(frozen_path(inp, case)))
    try:
        orders = C.build_orders(primer_path(inp, case))
    except AssertionError:
        orders = tuple(frozen['record']['search_tuple'])
    reader = C.typed_of(inp.reader)
    for _, new in M.LITERALS:
        assert reader.count(new) == 1, ('the reader does not carry the e2e literal once', new)
    return Context(case=case, edits=tuple(spec['edits']), orders=tuple(orders)), dict(spec['letters']), reader, frozen


# ---- the owner's key in the searches (since 2026-11-09, card 17) -----------------
SEARCH_RULE: str = "card 17 (2026-11-09): " + O.SEARCH_RULE


def priced(pt: Point | None) -> dict | None:
    """The as-built numbers of one case that a decision carries and records
    (None: no fixed point of the loop bound)."""
    if pt is None:
        return None
    return dict(typed_total=pt.typed_total, apy_chars=pt.apy_chars, glyphs=pt.glyphs, data_lines=pt.data_lines,
                exact_bits=pt.exact_bits)


def decide(new: dict, cur: dict) -> bool:
    """The acceptance inside a search (card 17, 2026-11-09): new and cur map
    each case to its priced() numbers; new is taken by
    objective.search_better (SEARCH_RULE): PRINT_CASE's typed total lower,
    or equal with a smaller a.py, or the key equal and PRINT_CASE's exact
    bits strictly lower; a worse key, or an equal one without lower exact
    bits, never; a new without a fixed point for the print never.  The
    other case's numbers are not read: a report.  The landing is strict
    (objective.better, LAND_RULE)."""
    return O.search_better(new.get(PRINT_CASE), cur[PRINT_CASE])


def report(pr: dict) -> str:
    """The priced cases for a log line, the print's first."""
    def one(c: str) -> str:
        t = pr.get(c)
        return f'{c} no fixed point' if t is None else f'{c} typed {t["typed_total"]} (a.py {t["apy_chars"]})'
    return ', '.join(one(c) for c in (PRINT_CASE,) + tuple(c for c in sorted(pr) if c != PRINT_CASE))


class Pricer:
    """The as-built pricing of a reader text for both cases (card 17,
    2026-11-09): each case's context and frozen letters from inputs() (the
    chain build's orders, else the frozen search's tuple), and the pair
    packed by exact_point (make_typed.pack's fixed point, the exact coder,
    make_typed.cost: the pricing of stage1/search.py's as_built and of
    joint's own search).  run_search(_cv) prices its phases with it; run()
    its other case."""

    def __init__(self, inp: I.Inputs, cases: tuple[str, ...] | None = None) -> None:
        self.inp = inp
        cases = LAND_CASES if cases is None else cases   # (defined with the landing, below)
        self.ctx: dict[str, Context] = {}
        self.letters: dict[str, Letters] = {}
        self.h: dict[str, ev.Handle] = {}
        for c in cases:
            ctx, letters, _, _ = inputs(c, inp)
            self.ctx[c], self.letters[c] = ctx, letters
            self.h[c] = ev.Handle(MAX_BYTES, ctx.orders)

    def point(self, case: str, reader: str, letters: Letters | None = None) -> Point | None:
        """The case's pair at its fixed point (letters: the frozen ones by default); None without one."""
        try:
            return exact_point(self.ctx[case], self.letters[case] if letters is None else letters, reader,
                               self.h[case])
        except M.NoFixedPoint:
            return None

    def price(self, reader: str) -> dict[str, dict | None]:
        """{case: priced()} of the reader text under each case's frozen letters."""
        return {c: priced(self.point(c, reader)) for c in self.ctx}

    def orders(self) -> dict[str, list[int]]:
        return {c: list(x.orders) for c, x in self.ctx.items()}


# ---- the greedy -----------------------------------------------------------------
def run(case: str, out: str, workers: int = 2, letters_path: str | None = None,
        kept_out: tuple[str, ...] = (), log: Callable[[str], None] | None = None, *, inp: I.Inputs) -> dict:
    """The stage on the Inputs inp: greedy joint transpositions to
    convergence; the proposals written (out/, and letters_path, default
    proposal_path(inp, case)).  -> the record."""
    os.makedirs(out, exist_ok=True)
    logf = open(os.path.join(out, 'joint.log'), 'a')

    def say(m: str) -> None:
        m = time.strftime('%H:%M:%S ') + m
        (log or print)(m)
        logf.write(m + '\n')
        logf.flush()

    t_start = time.time()
    ctx, letters0, reader0, frozen = inputs(case, inp)
    pool = [c for c in POOL if c not in kept_out]
    pairs = list(itertools.combinations(pool, 2))
    h = ev.Handle(MAX_BYTES, ctx.orders)
    start = exact_point(ctx, letters0, reader0, h)
    # the other case, priced beside every decision (card 17, 2026-11-09): its frozen letters under the
    # composite permutation once the reader moved (the reader of record carries one letter set, as --land stages)
    other = next(c for c in LAND_CASES if c != case)
    pricer = Pricer(inp, (other,))

    def both(pt: Point, perm2: dict[str, str], r2: str) -> dict:
        ol = permuted(pricer.letters[other], perm2) if r2 != reader0 else None
        return {case: priced(pt), other: priced(pricer.point(other, r2, ol))}
    perm = {c: c for c in POOL}
    start_pr = both(start, perm, reader0)
    assert start_pr[PRINT_CASE] is not None, f'the {PRINT_CASE} case has no fixed point at the start'
    say(f'START joint {case}: orders {ctx.orders}, edits {list(ctx.edits)}; ideal {start.ideal_bits:.3f} bits, '
        f'exact {start.exact_bits}, G {start.glyphs}, C {start.data_lines}, typed {start.typed_total} '
        f'(a.py {start.apy_chars}), loop bound {start.loop_bound}, code {start.reader_code}, S2 {start.s2}; '
        f'{len(pairs)} pairs over {"".join(pool)}, workers {workers}; priced as built: {report(start_pr)} '
        f"(the decision: {PRINT_CASE}'s typed total, then a.py; {other}'s orders {pricer.ctx[other].orders})")
    letters, reader, cur, cur_pr = letters0, reader0, start, start_pr
    moves: list[dict] = []
    rounds: list[dict] = []
    sc = Screener(ctx, workers)
    try:
        while True:
            t0 = time.time()
            res = sc.screen([(letters, reader, cur.data_lines, x, y) for x, y in pairs])
            unsound = [f'{x}{y}: {why}' for b, x, y, why in res if b is None and why.startswith('unsound')]
            gaining = sorted((b, x, y) for b, x, y, _ in res if b is not None and b < cur.ideal_bits - EPS_BITS)
            taken, tries = None, []
            for b, x, y in gaining[:EXACT_TRIES]:
                l2, r2 = swap_letters(letters, x, y), swap_reader(reader, x, y)
                try:
                    pt = exact_point(ctx, l2, r2, h)
                except M.NoFixedPoint as e:      # not taken, as search.py's exact_of and make_typed.frontier
                    tries.append(dict(pair=x + y, screen_bits=round(b, 3), no_fixed_point=str(e)))
                    say(f'  {x}<->{y}: screened {b:.3f} bits, no fixed point of the loop bound ({e}); not taken')
                    continue
                pr = both(pt, compose(perm, x, y), r2)
                ok = decide(pr, cur_pr)     # objective.search_better: the key, an equal key by lower exact bits
                tries.append(dict(pair=x + y, screen_bits=round(b, 3), ideal_bits=round(pt.ideal_bits, 3),
                                  exact_bits=pt.exact_bits, typed=pr, taken=ok))
                say(f'  {x}<->{y}: screened {b:.3f} bits, exact {pt.exact_bits}; {report(pr)}: '
                    f'{"taken" if ok else "not taken"}')
                if ok:
                    taken = (x, y, l2, r2, pt, b, pr)
                    break
            rounds.append(dict(round=len(rounds), pairs=len(pairs), gaining=len(gaining), unsound=unsound,
                               exact_tries=tries, wall_s=round(time.time() - t0, 1)))
            if taken is None:
                say(f'round {len(rounds) - 1}: {len(gaining)} pairs gain by the mirror, none taken by the '
                    f'exact coder ({len(tries)} tried), {time.time() - t0:.1f} s; converged')
                break
            x, y, letters, reader, pt, b, pr = taken
            perm = compose(perm, x, y)
            moves.append(dict(pair=x + y, screen_bits=round(b, 3), ideal_bits=round(pt.ideal_bits, 3),
                              delta_ideal_bits=round(pt.ideal_bits - cur.ideal_bits, 3),
                              exact_bits=pt.exact_bits, typed_total=pt.typed_total, data_lines=pt.data_lines,
                              typed=pr))
            say(f'round {len(rounds) - 1}: {x}<->{y} {pt.ideal_bits - cur.ideal_bits:+.3f} -> '
                f'{pt.ideal_bits:.3f} bits, exact {pt.exact_bits}, G {pt.glyphs}, C {pt.data_lines}, typed '
                f'{pt.typed_total}; {report(pr)} ({len(gaining)} gaining, {len(unsound)} unsound, '
                f'{time.time() - t0:.1f} s)')
            cur, cur_pr = pt, pr
    finally:
        sc.close()
    # ---- the proofs of the result
    check_transposed(reader0, reader, perm)
    assert letters == {r: perm.get(c, c) for r, c in letters0.items()}
    assert T.valid_letters(T.apply_edits(list(ctx.edits)), letters), 'the transposed letters are invalid'
    spec = dict(case=case, edits=list(ctx.edits), letters=letters)
    bad = M.audit(cur.prog, spec)
    assert not bad, bad
    s0, s1 = M.builder(spec, ctx.orders)(1, 1, 'xxxx')[2]
    M.check_slice((cur.prog[s0:s1] + cur.reader_baked).encode(), cur.s2)
    ok = round_trip(ctx, cur)
    assert ok, 'the transposed a.py does not decode the transposed reader'
    names = module_names(reader0, reader)
    rec = dict(case=case, orders=list(ctx.orders), edits=list(ctx.edits),
               frozen=os.path.relpath(frozen_path(inp, case), ROOT),
               reader=os.path.relpath(inp.reader, ROOT), pool=''.join(pool), kept_out=list(kept_out),
               start=start.summary(), result=cur.summary(), moves=moves, rounds=rounds,
               priced=dict(start=start_pr, result=cur_pr), objective=SEARCH_RULE,
               permutation={c: v for c, v in perm.items() if c != v}, letters=letters,
               reader_names_moved={k: v for k, v in names.items() if k != v}, round_trip=ok, audit=bad,
               apy_sha256=hashlib.sha256((cur.prog + '\n').encode()).hexdigest(), workers=workers,
               wall_s=round(time.time() - t_start, 1))
    rec['written'] = write(case, out, reader0, reader, letters, frozen, start, cur, rec, names,
                           letters_path or proposal_path(inp, case), inp=inp)
    json.dump(rec, open(os.path.join(out, 'joint.json'), 'w'), indent=1)
    say(f'END joint {case}: {len(moves)} moves {" ".join(m["pair"] for m in moves) or "(none)"}; ideal '
        f'{start.ideal_bits:.3f} -> {cur.ideal_bits:.3f}, exact {start.exact_bits} -> {cur.exact_bits}, '
        f'G {start.glyphs} -> {cur.glyphs}, C {start.data_lines} -> {cur.data_lines}, typed '
        f'{start.typed_total} -> {cur.typed_total}; priced as built {report(start_pr)} -> {report(cur_pr)}; '
        f'round trip {ok}; {rec["wall_s"]} s')
    logf.close()
    return rec


def joint_record(old_rec: dict, joint: dict, numbers: dict) -> dict:
    """A frozen file's record refreshed with a joint result (make_typed
    carries it into build.json's 'search'): numbers (final_exact and the
    others) over the old record's, the joint round appended; the search's
    own numbers kept under before_joint (a landed joint proposal run again:
    the search's own numbers carried forward, this round appended).  write()'s
    body until 2026-11-08 night; --land uses it for the other case (card 20)."""
    if 'joint' in old_rec:
        before = old_rec['before_joint']
        joint_rounds = list(old_rec.get('joint_rounds', [old_rec['joint']])) + [joint]
    else:
        before = {k: old_rec.get(k) for k in ('final_exact', 'frozen_of_record_exact')}
        joint_rounds = [joint]
    return dict(old_rec, **numbers, joint=joint, joint_rounds=joint_rounds, before_joint=before)


def write(case: str, out: str, reader0: str, reader: str, letters: Letters, frozen: dict, start: Point,
          cur: Point, rec: dict, names: dict[str, str], letters_path: str, *, inp: I.Inputs) -> list[str]:
    """The proposals: the letters next to the frozen file, the reader where
    run_search(_cv) writes its winner.  -> the paths written."""
    assert os.path.abspath(letters_path) != os.path.abspath(frozen_path(inp, case)), 'never over the frozen file'
    cand = os.path.join(out, 'candidate_reader.py')
    joint = dict(source=rec['frozen'], moves=[m['pair'] for m in rec['moves']],
                 permutation=rec['permutation'], orders=rec['orders'],
                 reader_candidate=cand if reader != reader0 else 'reader unchanged',
                 start=start.summary(), result=cur.summary(),
                 note='a.py side of joint.py; lands by replacing frozen_%s.json, together with the '
                      'reader candidate (land_reader.py)' % case)
    prop = dict(frozen)
    prop['letters'] = letters
    prop['record'] = joint_record(frozen.get('record', {}), joint, dict(
        final_exact=cur.typed_total, frozen_of_record_exact=cur.typed_total, exact_bits=cur.exact_bits,
        ideal_bits=round(cur.ideal_bits, 3), glyphs=cur.glyphs, data_lines=cur.data_lines))
    prop['joint'] = joint
    prop['inputs'] = M.spelling_inputs(inp)  # since 2026-11-08 (card 6): this run's template, reader, bundle sha256
    os.makedirs(os.path.dirname(os.path.abspath(letters_path)), exist_ok=True)   # BUILD/joint/ (2026-11-09)
    open(letters_path, 'w').write(json.dumps(prop, indent=1) + '\n')
    paths = [letters_path]
    best = os.path.join(out, 'best_typed.py')
    open(best, 'w').write(reader)
    paths.append(best)
    if reader != reader0:
        saved = C.OUT
        C.OUT = out                         # put_back's probe file goes here, not into build/changeset/rw
        try:
            text = C.put_back(reader, inp.reader)
        finally:
            C.OUT = saved
        probe = os.path.join(out, '_probe.py')
        if os.path.exists(probe):
            os.remove(probe)
        open(cand, 'w').write(text)
        paths.append(cand)
    sj = os.path.join(out, 'search.json')
    json.dump(dict(start_bits=start.ideal_bits, bits=cur.ideal_bits, names=names, s2_baked=cur.s2,
                   orders=rec['orders'], primer=primer_path(inp, case), joint=True,
                   primer_note='the chain build (land_reader finds its lanes by it); the reader was scored '
                               'under the transposed a.py of ' + letters_path,
                   exact_bits_start=start.exact_bits, exact_bits=cur.exact_bits,
                   typed_start=rec.get('priced', {}).get('start'), typed=rec.get('priced', {}).get('result'),
                   objective=rec.get('objective')),
              open(sj, 'w'), indent=1)
    paths.append(sj)
    return paths


# ---- the landing (since 2026-11-08 night, card 20) --------------------------------
PRINT_CASE: str = O.PRINT_CASE  # the print's case (the owner, 2026-11-08 evening)
LAND_CASES: tuple[str, ...] = (PRINT_CASE, 'lower')
LAND_RULE: str = O.RULE + ' (the owner, 2026-11-08 evening: "What matters is the total amount of typed ' \
                          'characters ... If there is a tie, making a.py smaller has preference")'
LANDED, REFUSED, NOTHING = 0, 1, 3   # --land's exit codes (2: argparse)
CHAIN_V2: str = os.path.join(HERE, 'chain_v2.py')
LAND_READER: str = os.path.join(ROOT, 'r2reader', 'changeset', 'land_reader.py')


class Refused(Exception):
    """--land lands nothing; the message says why.  code: REFUSED (a check or
    a step failed) or NOTHING (the proposal does not improve the print)."""

    def __init__(self, why: str, code: int = REFUSED) -> None:
        super().__init__(why)
        self.code = code


def sha256_of(path: str) -> str:
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def totals(b: dict) -> dict:
    """The as-built numbers of a build.json the landing compares and records."""
    return {k: b[k] for k in ('typed_total', 'apy_chars', 'G', 'C', 'x_bits', 'orders')}


print_key = O.print_key       # the owner's order of the print (stage1/objective.py since 2026-11-09)


def permuted(letters: Letters, perm: dict[str, str]) -> Letters:
    """The letter map with the composite permutation applied (perm[c]: the
    letter that the start's letter c is spelled with now)."""
    return {r: perm.get(c, c) for r, c in letters.items()}


def land_check(prop_path: str, inp: I.Inputs, say: Callable[[str], None]) -> dict:
    """The proposal against the current tree and the current build, both
    cases: the proposal carries the inputs of now (template, reader, bundle;
    card 6's key); each case's build (inp.build) is fresh (paths.fresh), of
    that case's frozen file (edits and letters as build.json records them;
    build.json's inputs by sha256 when it has them, the bundle's sha256
    else) and its typed total is the one the current texts pack to at its
    orders (exact_point: the exact typed total as built); the proposal was
    made from that state (its edits, its letters the permutation of the
    frozen ones, its start the build's typed total).  -> the facts."""
    prop = json.load(open(prop_path))
    case = prop.get('case')
    if case not in LAND_CASES or 'joint' not in prop:
        raise Refused(f'{prop_path} is not a joint proposal (no case or no joint record)')
    now = M.spelling_inputs(inp)
    if prop.get('inputs') != now:
        raise Refused(f'the proposal was made from other inputs than the tree\'s now (its inputs '
                      f'{prop.get("inputs")}, now {now}); run joint.py again')
    j = prop['joint']
    perm = dict(j.get('permutation', {}))
    frozen, before, built = {}, {}, {}
    for c in LAND_CASES:
        fp = inp.frozen_of(c)
        frozen[c] = json.load(open(fp))
        d = P.chain(c, inp.build)
        try:
            b = P.fresh(d)
        except P.Stale as e:
            raise Refused(f'the build {d} is stale: {e}')
        if (b['edits'], b['letters']) != (frozen[c]['edits'], frozen[c]['letters']):
            raise Refused(f'the build {d} is not of {fp} (edits or letters differ); run chain_v2.py build first')
        if b.get('inputs'):
            want = inp.record(c)
            bad = [k for k, v in b['inputs'].items() if v is not None and (want.get(k) or {}).get('sha256') !=
                   v['sha256']]
            if bad:
                raise Refused(f'the build {d} was made from other {", ".join(bad)} than the tree\'s now')
        elif b.get('bundle_sha256') != inp.shas[inp.bundle]:
            raise Refused(f'the build {d} was made from another bundle than {inp.bundle}')
        ctx, letters0, reader0, _ = inputs(c, inp)
        pt = exact_point(ctx, letters0, reader0, ev.Handle(MAX_BYTES, ctx.orders))
        if (pt.typed_total, pt.apy_chars) != (b['typed_total'], b['apy_chars']):
            raise Refused(f'the build {d} types {b["typed_total"]} (a.py {b["apy_chars"]}), the current texts pack '
                          f'to {pt.typed_total} (a.py {pt.apy_chars}) at its orders; run chain_v2.py build first')
        before[c], built[c] = totals(b), (ctx, letters0, reader0)
        say(f'[{c}] the build {P.rel(d)}: typed {b["typed_total"]} (a.py {b["apy_chars"]}, G {b["G"]}, C {b["C"]}, '
            f'{b["x_bits"]} bits, orders {tuple(b["orders"])}), of {fp}; the current texts pack to the same')
    if prop['edits'] != frozen[case]['edits']:
        raise Refused(f'the proposal\'s edits are not {inp.frozen_of(case)}\'s: made from another spelling')
    if prop['letters'] != permuted(frozen[case]['letters'], perm):
        raise Refused(f'the proposal\'s letters are not its permutation {perm} of {inp.frozen_of(case)}\'s')
    if j.get('start', {}).get('typed_total') != before[case]['typed_total']:
        raise Refused(f'the proposal starts at typed {j.get("start", {}).get("typed_total")}, the build of {case} '
                      f'types {before[case]["typed_total"]}: made from another state')
    cand = j.get('reader_candidate')
    reader_moved = cand != 'reader unchanged'
    if reader_moved:
        rdir = os.path.dirname(cand)
        for f in (cand, os.path.join(rdir, 'best_typed.py'), os.path.join(rdir, 'search.json')):
            if not os.path.isfile(f):
                raise Refused(f'the proposal moves the reader, and its {f} is not there')
    return dict(prop=prop, case=case, perm=perm, frozen=frozen, before=before, reader_moved=reader_moved,
                candidate=cand if reader_moved else None, sha256=sha256_of(prop_path))


def land_files(facts: dict, entry: dict, after: dict | None, inputs_now: dict) -> dict[str, dict]:
    """The two frozen files as they land: the proposal's case is the
    proposal; the other case's letters take the same permutation when the
    reader moved (the reader of record carries one letter set, so the move
    is applied to both sides of both cases), its record refreshed with the
    as-built numbers (joint_record), and stays as it is otherwise; each with
    the history of the frozen file it replaces and entry appended, and the
    inputs of the landing.  after None: the staging's files, without entry."""
    out = {}
    for c in LAND_CASES:
        old = facts['frozen'][c]
        if c == facts['case']:
            f = dict(facts['prop'])
        elif facts['reader_moved'] and facts['perm']:
            j = facts['prop']['joint']
            joint = dict(source=os.path.relpath(facts['paths'][c], ROOT), moves=j['moves'],
                         permutation=facts['perm'], carried_from=f"frozen_{facts['case']}.joint.json",
                         reader_candidate=j['reader_candidate'],
                         note=f"the permutation of the {facts['case']} proposal applied to this case's letters "
                              '(the reader of record carries one letter set), by joint.py --land')
            f = dict(old, letters=permuted(old['letters'], facts['perm']))
            if after is not None:
                a = after[c]
                f['record'] = joint_record(old.get('record', {}), joint, dict(
                    final_exact=a['typed_total'], frozen_of_record_exact=a['typed_total'],
                    exact_bits=a['x_bits'], glyphs=a['G'], data_lines=a['C']))
            f['joint'] = joint
        else:
            f = dict(old)
        f.pop('history', None)
        if after is not None:
            f['history'] = list(old.get('history', [])) + [entry]
        f['inputs'] = inputs_now
        out[c] = f
    return out


def run_logged(cmd: list[str], logf, what: str) -> None:
    logf.write(f'$ {" ".join(cmd)}\n')
    logf.flush()
    r = subprocess.run(cmd, stdout=logf, stderr=subprocess.STDOUT)
    if r.returncode:
        raise Refused(f'{what} failed (exit {r.returncode}); its output in {logf.name}')


def stage(facts: dict, inp: I.Inputs, sdir: str, say: Callable[[str], None]) -> dict:
    """make_typed for both cases and chain_v2.py e2e, in sdir only: the
    candidate frozen files in sdir/frozen/, `chain_v2.py build CASE` (make,
    the fixed point and the proofs of make_typed, then the pages) and
    `chain_v2.py e2e CASE` into sdir/build/, with the reader candidate when
    the proposal moves the reader.  -> the as-built numbers per case."""
    if os.path.exists(sdir):
        shutil.rmtree(sdir)               # the staging of an earlier --land into the same --out (scratch)
    fdir, bdir = os.path.join(sdir, 'frozen'), os.path.join(sdir, 'build')
    os.makedirs(fdir)
    files = land_files(facts, {}, None, M.spelling_inputs(inp))
    reader = facts['candidate'] or inp.reader
    after = {}
    with open(os.path.join(sdir, 'stage.log'), 'w') as logf:
        for c in LAND_CASES:
            fp = os.path.join(fdir, f'frozen_{c}.json')
            open(fp, 'w').write(json.dumps(files[c], indent=1) + '\n')
            common = ['--out', bdir, '--tree', inp.root, '--bundle', inp.bundle, '--reader', reader, '--frozen', fp]
            for cmd in ('build', 'e2e'):
                t0 = time.time()
                run_logged([sys.executable, CHAIN_V2, cmd, c] + common, logf, f'chain_v2.py {cmd} {c} (staging)')
                say(f'[{c}] staging: chain_v2.py {cmd} passed, {time.time() - t0:.0f} s')
            b = json.load(open(os.path.join(bdir, c, 'build.json')))
            assert b['letters'] == files[c]['letters'], 'the staged build is not of the staged letters'
            after[c] = totals(b)
    return after


def land(prop_path: str | None, case: str, out: str, workers: int, inp: I.Inputs, r2reader: str) -> int:
    """joint.py --land (card 20 of PIPELINE-REVIEW-2026-11-08.md, hand step 5).
    -> LANDED, REFUSED or NOTHING; out/land.json the decision either way."""
    os.makedirs(out, exist_ok=True)
    rec: dict = dict(proposal=prop_path, frozen={c: inp.frozen_of(c) for c in LAND_CASES}, build=inp.build,
                     rule=LAND_RULE, landed=False)

    def say(m: str) -> None:
        print(time.strftime('%H:%M:%S ') + m, flush=True)

    try:
        if not prop_path:
            prop_path = os.path.join(out, f'frozen_{case}.joint.json')    # never into the frozen files' folder
            say(f'--land without a proposal: the joint search of {case} first, its proposal {prop_path}')
            run(case, out, workers, letters_path=prop_path, inp=inp)
            rec['proposal'] = prop_path
        facts = land_check(prop_path, inp, say)
        facts['paths'] = {c: inp.frozen_of(c) for c in LAND_CASES}
        rec.update(proposal_sha256=facts['sha256'], proposal_case=facts['case'], moves=facts['prop']['joint']['moves'],
                   permutation=facts['perm'], reader_moved=facts['reader_moved'], before=facts['before'])
        if not facts['perm']:
            raise Refused(f'the proposal moves nothing (no transposition; typed {facts["before"][PRINT_CASE]["typed_total"]} '
                          f'upper, {facts["before"]["lower"]["typed_total"]} lower stay): it does not improve the '
                          "print's typed total", NOTHING)
        if facts['reader_moved'] and os.path.abspath(inp.reader) != os.path.abspath(
                os.path.join(r2reader, 'reader_lite_v1.py')):
            raise Refused(f'the proposal moves the reader, and the reader read ({inp.reader}) is not the one '
                          f'land_reader.py regenerates in {r2reader}')
        after = stage(facts, inp, os.path.join(out, 'land'), say)
        rec['after'] = after
        b, a = facts['before'][PRINT_CASE], after[PRINT_CASE]
        say(f'as built: upper typed {b["typed_total"]} -> {a["typed_total"]} (a.py {b["apy_chars"]} -> '
            f'{a["apy_chars"]}); lower (the report) {facts["before"]["lower"]["typed_total"]} -> '
            f'{after["lower"]["typed_total"]}')
        if not O.better(a, b):
            raise Refused(f'the proposal does not improve the print: upper typed {b["typed_total"]} -> '
                          f'{a["typed_total"]}, a.py {b["apy_chars"]} -> {a["apy_chars"]} ({LAND_RULE})', NOTHING)
        if facts['reader_moved']:
            rdir = os.path.dirname(facts['candidate'])
            with open(os.path.join(out, 'land', 'land_reader.log'), 'w') as logf:
                run_logged([sys.executable, LAND_READER, '--winner', os.path.join(rdir, 'best_typed.py'),
                            '--search', os.path.join(rdir, 'search.json'), '--write', '--r2reader', r2reader,
                            '--chain', P.chain(facts['case'], os.path.join(out, 'land', 'build'))], logf,
                           'land_reader.py --write (it restores the reader files it wrote)')
            say(f'the reader landed by land_reader.py --write in {r2reader}')
        inp_now = I.Inputs.tree(inp.root, build=inp.build, reader=inp.reader, bundle=inp.bundle,
                                frozen=dict(inp.frozen), freeze=inp.freeze)   # the sha256 after the reader landed
        entry = dict(date=time.strftime('%Y-%m-%d'), by='stage1/joint.py --land',
                     proposal=os.path.relpath(prop_path, ROOT), proposal_sha256=facts['sha256'],
                     proposal_case=facts['case'], moves=facts['prop']['joint']['moves'], permutation=facts['perm'],
                     reader='landed by land_reader.py --write' if facts['reader_moved'] else 'unchanged',
                     before={c: facts['before'][c] for c in LAND_CASES}, after={c: after[c] for c in LAND_CASES},
                     rule=LAND_RULE, inputs=M.spelling_inputs(inp_now))
        files = land_files(facts, entry, after, entry['inputs'])
        old = {c: open(inp.frozen_of(c), 'rb').read() for c in LAND_CASES}
        try:
            for c in LAND_CASES:
                tmp = inp.frozen_of(c) + '.landing'
                open(tmp, 'w').write(json.dumps(files[c], indent=1) + '\n')
                os.replace(tmp, inp.frozen_of(c))
        except OSError:
            for c in LAND_CASES:
                open(inp.frozen_of(c), 'wb').write(old[c])
            raise
        rec.update(landed=True, history_entry=entry)
        say(f'LANDED: {" ".join(inp.frozen_of(c) for c in LAND_CASES)} written with the history entry; the chain '
            f'build {inp.build} is now stale: `chain_v2.py build` remakes it, bootstrap/status.py lists what else is')
        code = LANDED
    except Exception as e:                  # noqa: BLE001  (a failed step: the frozen files as they were)
        code = e.code if isinstance(e, Refused) else REFUSED
        if not isinstance(e, Refused):
            traceback.print_exc()
        rec['why'] = str(e) if isinstance(e, Refused) else f'{type(e).__name__}: {e}'
        say(f'NOT LANDED: {rec["why"]}; nothing written to {", ".join(inp.frozen_of(c) for c in LAND_CASES)}')
    json.dump(rec, open(os.path.join(out, 'land.json'), 'w'), indent=1)
    return code


def main() -> None:
    ap = cli.parser(__doc__)
    ap.add_argument('--case', choices=sorted(T.ALPHABETS), default='upper')
    ap.add_argument('--out', required=True, help='the directory of the reader proposal and the record')
    ap.add_argument('--workers', type=int, default=2)
    # the Inputs (2026-11-08, card 16): every input a flag, the tree's file by default
    ap.add_argument('--frozen', metavar='PATH', help='the spelling read, default stage1/frozen_CASE.json')
    ap.add_argument('--reader', metavar='PATH', help="the reader's source, default r2reader/reader_lite_v1.py")
    ap.add_argument('--bundle', metavar='PATH', help='the R2 content the record names, default stage3/c.py')
    ap.add_argument('--build', metavar='DIR', default=P.CHAIN,
                    help='the chain build (CASE/build.json gives the orders), default %(default)s')
    ap.add_argument('--freeze-dir', metavar='DIR', help='where the proposal frozen_CASE.joint.json goes, '
                                                        'default BUILD/joint/ (since 2026-11-09; stage1/ until '
                                                        'then); with --land the folder of the two frozen files '
                                                        'read and landed, default stage1/')
    # the landing (2026-11-08 night, card 20)
    ap.add_argument('--land', nargs='?', const='', metavar='PROPOSAL',
                    help='land PROPOSAL (a frozen_CASE.joint.json), or without it the joint search of --case first; '
                         'refused, nothing written, unless the print\'s typed total improves')
    ap.add_argument('--r2reader', metavar='DIR', default=os.path.join(ROOT, 'r2reader'),
                    help="with --land: the r2reader directory land_reader.py writes when the proposal moves the "
                         'reader, default %(default)s')
    a = cli.parse(ap)
    if a.land is None:
        inp = I.Inputs.tree(ROOT, build=a.build, reader=a.reader, bundle=a.bundle, frozen={a.case: a.frozen},
                            freeze=a.freeze_dir or proposal_dir(a.build))
        run(a.case, os.path.abspath(a.out), a.workers, inp=inp)
        return
    if a.frozen:
        ap.error('--land reads and writes both frozen files in --freeze-dir; --frozen names one, not with --land')
    fd = os.path.abspath(a.freeze_dir or HERE)
    inp = I.Inputs.tree(ROOT, build=a.build, reader=a.reader, bundle=a.bundle,
                        frozen={c: os.path.join(fd, f'frozen_{c}.json') for c in LAND_CASES}, freeze=fd)
    sys.exit(land(os.path.abspath(a.land) if a.land else None, a.case, os.path.abspath(a.out), a.workers, inp,
                  os.path.abspath(a.r2reader)))


if __name__ == '__main__':
    main()
