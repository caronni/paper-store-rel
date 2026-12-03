"""run_search.py -- ruling 32's compression-aware rename-and-rewrite search
(the cloud session's encoder lab, compressor-exploration/encoder-side:
search2.Searcher for scope-exact renames, run_rewrites' greedy best-first over
rewrites.gen + rewrites.top_moves) re-run on the current reader_lite_v1.py,
scored by ideal cm2 bits under the chain build's primer and orders (see
'Since 2026-11-06' below; the lab's lowercase primer and (0,1,2,3,4,6,8)
are gone).  Phases alternate (renames, rewrites, renames, ...) until
neither gains.  Additions to the lab's loop: the user functions that do I/O
or mutate their arguments (common.IMPURE_ROLES: fit_centre, walk_blocks,
pose_frame, under their current names; load_frame is gone since land D's
fold of 2026-11-06) are impure for the
rewrites; no module-level binding is renamed to count_reader.py's reserved
name d (a.py's decoder, the one name c.py inherits; the 72-column bound and
q, k were lifted by the owner's ruling of 2026-11-06); module-level renames are tracked so the harnesses' names
can be mapped: search.json 'names' = every module-level name of the starting
text -> its final spelling.  The S2 token stays the name S2 (free, never
renamed).

  python run_search.py [--workers N] [--case lower|upper] [--primer A.PY]
      [--s2 DIGITS] [--orders 0,1,...] [--out DIR]
      [--phases P] [--sweeps W] [--rounds R] [--swaps 0|1] [--order-kinds 0|1]
Outputs under bootstrap/build/changeset/rw/ (or --out DIR): search.log,
best_typed.py, search.json (phases, steps, module-level name map, bits),
steps.json (the step log of the winner's moves, since 2026-11-08).

Since 2026-11-06 (land D's harness): the primer is the chain build's
build/sheets/stage1/CASE/a.py (CASE lower by default; --primer overrides),
the orders are that build's (build.json 'orders' beside the primer; the
lab's (0,1,2,3,4,6,8) is no longer stage 1's tuple; --orders overrides), and
every text is scored with its S2 token
baked as that build's digits (build.json 's2'; --s2 overrides), as b.py
types it.  The bounds: --phases (rename + rewrite phases, default 12),
--sweeps (rename sweeps per phase, default 8), --rounds (greedy rewrite
steps per phase, default 400); a dry run is --phases 1 --sweeps 1 --rounds 1.

Since 2026-11-07: the renames run on the lab's Searcher (rw/reader_searcher.py:
bootstrap/stage3/lab/search2.py, with the binding swaps;
--swaps 0 runs without them, byte-identical to the searcher of before), guarded so no
swap hands a module-level binding a RESERVED letter; the rewrites include
rewrites.py's order families assoc, sub, minmax, iter (--order-kinds 0: the
seven of before).

Since 2026-11-08 (card 5 of PIPELINE-REVIEW-2026-11-08.md) the primer's
chain build, when build.json is beside the primer, is checked with
bootstrap/paths.fresh before the search starts (rw/common.check_primer;
build.json's files_sha256 against the files), with --s2 and --orders given
too; a stale build stops the run.

Since 2026-11-08 (card 15 of the same review): ev, names2 and search2 are
stage3/lab/'s (rw/'s files of those names are shims), every handle and
Searcher is given ORDERS explicitly (ev has no default tuple; this module
patched Handle's default before), and the loop is search(), which
run_search_cv.py imports instead of keeping its own copy.

Since 2026-11-08 (card 18 of the same review, finding H2): search() writes
steps.json beside search.json as it applies the winner's moves (rw/steplog.py:
one rename move per rename phase, one rewrite move per greedy step, each
keyed by a token's text and its occurrence index on the text it was applied
to, never line:col; STEP_LOG is the run's log), so
r2reader/changeset/land_reader.py --replay DIR/steps.json replays them on
reader_template.TEMPLATE.

Since 2026-11-09 (card 17 of the same review; the owner's ruling of
2026-11-08 evening: "what matters is the total amount of typed characters
... If there is a tie, making a.py smaller has preference"): the inner
loops keep the mirror bits as their proxy (the Searcher's sweeps, the
greedy rewrite steps), and the end of every phase is decided by the
owner's key as built: the phase's text is priced for both cases by
stage1/joint.Pricer (each case's frozen letters and its chain build's
orders, the reader text packed by make_typed.pack: a.py's characters +
the data glyphs ceil(bits/5) + the check glyphs per line, S2 baked as
built), and joint.decide keeps the phase by stage1/objective.search_better
(SEARCH_RULE, the acceptance inside a search, joint's moves too): the
print's typed total (upper) lower, or equal with a smaller a.py, or the
key equal and the print's exact bits strictly lower (the bits are the
proxy that leads to the next glyph boundary); a phase that worsens the
key, or ties it without lowering the exact bits, is not kept.  The
landing of the result (land_reader, converge.py's copy-back, joint.py
--land) decides by the strict rule, objective.better (RULE): an equal key
lands nothing.  A refused phase is taken
back (the text, its bits, the names, the step log: steplog.Log.revert)
and the loop stops when a round keeps no phase.  The
lower case is priced beside every decision as a report, never a
constraint: the log ('priced as built' lines), search.json ('typed_start',
'typed', each phase's 'typed' and 'accepted', 'objective'), the END line.
The chain build priced is the primer's (build.json beside it), else
bootstrap/paths.CHAIN; the frozen files and the template are the tree's
(the tree this file sits in: a converge.py lap's own)."""
import json
import math
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)

# the flags (cli.run_search_flags: run_search_cv.py takes the same set), read before ev's import, which may
# compile its cm2h.so; when run_search_cv.py imports this module, its flags are skipped here
A = cli.parse(cli.run_search_flags(cli.parser(__doc__)), strict=__name__ == '__main__')
import common as C  # noqa: E402
import ev  # noqa: E402
import names2 as nm  # noqa: E402
import reader_searcher as RSR  # noqa: E402
import rewrites as R  # noqa: E402
import steplog as SL  # noqa: E402  (rw/steplog.py, 2026-11-08: the step log of the winner's moves, card 18)
import joint as J  # noqa: E402  (stage1/joint.py, on the path through common: the owner's key, card 17)
import inputs as I  # noqa: E402  (stage1/inputs.py: the Inputs the pricing reads)
import paths as P  # noqa: E402  (bootstrap/paths.py: CHAIN)

S = RSR.S   # the lab's search2 (stage3/lab/search2.py, with the swaps), loaded by path


WORKERS = int(A.workers)
CASE = A.case
C.PRIMER = os.path.abspath(A.primer) if A.primer is not None else C.chain_primer(CASE)
PRIMER_CHECK = C.check_primer()   # since 2026-11-08: the primer's chain build is fresh (bootstrap/paths.fresh)
if A.out is not None:
    C.OUT = os.path.abspath(A.out)
S2 = int(A.s2) if A.s2 is not None else C.build_s2()
ORDERS = (tuple(int(x) for x in A.orders.split(',')) if A.orders is not None
          else C.build_orders())
BAKE = C.baker(S2)
PHASES = int(A.phases)
SWEEPS = int(A.sweeps)
ROUNDS = int(A.rounds)
SWAPS = A.swaps != '0'
KINDS = R.ALL_KINDS if A.order_kinds != '0' else R.ALL_KINDS[:7]
MAXB = 12000
RESERVED = {'d'}   # count_reader.py: a.py's decoder, never bound at module level (q, k lifted 2026-11-06)
LOGP = os.path.join(C.OUT, 'search.log')
STEPS = os.path.join(C.OUT, 'steps.json')   # the step log (card 18, 2026-11-08)
STEP_LOG: SL.Log | None = None              # the last search()'s log
PRICE_START: dict | None = None             # the last search()'s pricing of its start and its winner,
PRICE: dict | None = None                   # {case: joint.priced()} (card 17, 2026-11-09)
os.makedirs(C.OUT, exist_ok=True)
logf = open(LOGP, 'a')


def log(m: str) -> None:
    m = time.strftime('%H:%M:%S ') + m
    print(m, flush=True)
    logf.write(m + '\n')
    logf.flush()


class Searcher(RSR.Searcher):
    reserved = frozenset(RESERVED)   # a swap never hands a module-level binding d

    def full(s, text: str | bytes) -> float:
        return super().full(BAKE(text))


def module_map(old: str, new: str) -> dict[str, str]:
    """module-level name map across a pure rename (occurrences align 1:1)."""
    a, b = nm.bindings(old)[0], nm.bindings(new)[0]
    assert len(a) == len(b)
    out = {}
    for (_, _, n0, b0), (_, _, n1, b1) in zip(a, b):
        if b0[0] == 0:
            assert out.setdefault(n0, n1) == n1
    return out


def glyphs(bits: float) -> tuple[int, int]:
    g = -(-math.ceil(bits) // 5)
    return g, -(-g // 60)


def price_inputs(reader: str, bundle: str | None = None) -> I.Inputs:
    """The Inputs of the pricing (card 17, 2026-11-09): the tree's template
    and frozen files, the reader read, the bundle (the tree's c.py by
    default; the pricing does not read it), and the chain build of the
    primer (its build.json's folder's parent) when it is one, else
    bootstrap/paths.CHAIN."""
    d = os.path.dirname(os.path.abspath(C.PRIMER))
    build = os.path.dirname(d) if os.path.exists(os.path.join(d, 'build.json')) else P.CHAIN
    return I.Inputs.tree(C.ROOT, build=build, reader=reader, bundle=bundle)


def search(src: str, primer: bytes, start_line, impure: tuple[str, ...], names_line,
           pricer: 'J.Pricer | None' = None) -> tuple:
    """The loop (run_search.py's; run_search_cv.py's since 2026-11-08): phases of
    renames (Searcher, SWEEPS) and greedy rewrites (ROUNDS), each phase saved,
    until a round keeps no phase or PHASES ran.  start_line(start bits) is the
    START log line; impure, the starting text's impure letters (mapped through
    the renames); names_line(names) the rename phase's name part of its log
    line.  Every move it applies goes to the step log STEPS (STEP_LOG) at
    once.  Since 2026-11-09 (card 17) each phase's end is decided by the
    owner's key: pricer (default joint.Pricer(price_inputs(C.READER))) prices
    the text for both cases as built, joint.decide (objective.search_better)
    keeps the phase when the print's key is better, or equal with strictly
    lower exact bits; otherwise the phase is taken back (the step log
    reverted to its mark); PRICE_START and PRICE hold the pricing of the
    start and of the winner.  -> (text, bits, start bits, phases, names)."""
    global STEP_LOG, PRICE_START, PRICE
    pricer = pricer or J.Pricer(price_inputs(C.READER))
    pool = [c for c in S.LOWER if c != 'l']
    tl = threading.local()

    def sc(t: str | bytes) -> float:
        b = BAKE(t)
        h = getattr(tl, 'h', None)
        if h is None:
            h = tl.h = ev.Handle(MAXB, ORDERS)
        return h.bits(b, primer)
    ex = ThreadPoolExecutor(WORKERS)
    start = sc(src)
    log(start_line(start))
    cur_pr = PRICE_START = PRICE = pricer.price(src)
    assert cur_pr[J.PRINT_CASE] is not None, f'the {J.PRINT_CASE} case has no fixed point at the start'
    log(f'START priced as built: {J.report(cur_pr)}; orders {pricer.orders()}; the decision: {J.SEARCH_RULE}')
    names = {b[1]: b[1] for b in nm.table(src) if b[0] == 0}
    for k in impure:
        assert k in names, k
    cur, best = src, start
    phases = []
    slog = STEP_LOG = SL.Log(STEPS, src, C.READER)
    for ph in range(PHASES):
        # ---- renames
        two = sorted({b[1] for b in nm.table(cur) if len(b[1]) == 2})
        se = Searcher(primer, MAXB, workers=WORKERS, log=log, orders=ORDERS)
        t0 = time.time()
        new, nb = se.run(cur, pool, sweeps=SWEEPS, extra=two,
                         cand_fn=lambda b: [n for n in pool + two if b[0] != 0 or n not in RESERVED], swaps=SWAPS)
        assert nm.strip_names(new) == nm.strip_names(cur)
        gain_r = nb - best
        moved_r = new != cur
        pr = pricer.price(new) if moved_r else cur_pr
        kept_r = moved_r and J.decide(pr, cur_pr)    # objective.search_better: the key, an equal key by lower exact bits
        if kept_r:
            mm = module_map(cur, new)
            names = {k: mm.get(v, v) for k, v in names.items()}
        phases.append(dict(phase=ph, kind='rename', bits=nb, delta=gain_r, wall_s=round(time.time() - t0),
                           typed=pr, accepted=kept_r))
        log(f'phase {ph} renames: {nb:.3f} ({gain_r:+.3f}), {time.time() - t0:.0f} s, {names_line(names)}; '
            f'priced as built: {J.report(pr)}, {verdict(moved_r, kept_r)}')
        if kept_r:
            slog.add(new, 'rename', phase=ph, bits=nb)
            cur, best, cur_pr = new, nb, pr
            PRICE = cur_pr
        save(cur, best, start, phases, names)
        # ---- rewrites
        t0 = time.time()
        steps = []
        mark, best0 = slog.mark(), best
        for rnd in range(ROUNDS):
            imp = {names[k] for k in impure}
            cands = list(R.gen(cur, KINDS, imp))
            cands += list(R.top_moves(cur))
            res = list(ex.map(lambda c: (sc(c[1]), c[0], c[1]), cands))
            res.sort(key=lambda r: r[0])
            if not res or res[0][0] >= best - 1e-9:
                break
            b, lab, txt = res[0]
            steps.append(dict(label=lab, bits=b, delta=b - best, raw_delta=len(txt.encode()) - len(cur.encode())))
            log(f'  rw {rnd}: {lab} {b - best:+.3f} -> {b:.3f} ({len(cands)} cands)')
            slog.add(txt, 'rewrite', phase=ph, label=lab, bits=b)
            cur, best = txt, b
        gain_w = sum(s['delta'] for s in steps)
        pr = pricer.price(cur) if steps else cur_pr
        kept_w = bool(steps) and J.decide(pr, cur_pr)   # objective.search_better (SEARCH_RULE)
        phases.append(dict(phase=ph, kind='rewrite', bits=best, delta=gain_w, steps=steps,
                           wall_s=round(time.time() - t0), typed=pr, accepted=kept_w))
        log(f'phase {ph} rewrites: {best:.3f} ({gain_w:+.3f}), {len(steps)} steps, {time.time() - t0:.0f} s; '
            f'priced as built: {J.report(pr)}, {verdict(bool(steps), kept_w)}')
        if kept_w:
            cur_pr = PRICE = pr
        elif steps:
            slog.revert(mark)
            cur, best = mark[1], best0
            phases[-1]['taken_back_to_bits'] = best
        save(cur, best, start, phases, names)
        if not kept_r and not kept_w:   # a round that keeps no phase ends the search (until 2026-11-09: no bits gain)
            break
    return cur, best, start, phases, names


def verdict(moved: bool, kept: bool) -> str:
    """A phase's word in the log: nothing moved, kept, or refused by the owner's key and taken back."""
    return 'kept' if kept else 'refused by the key, taken back' if moved else 'nothing moved'


def main() -> None:
    src = C.typed_of()
    primer = C.primer()
    cur, best, start, _, _ = search(
        src, primer,
        lambda start: (f'START {start:.3f} bits, glyphs/lines {glyphs(start)}, typed bytes {len(BAKE(src))} '
                       f'(S2 baked {S2}), primer {C.PRIMER} ({len(primer)} B), orders {ORDERS}, workers {WORKERS}, '
                       f'bounds phases {PHASES} sweeps {SWEEPS} rounds {ROUNDS}, swaps {SWAPS}, kinds {KINDS}'),
        C.impure_letters(), lambda names: f'names {names}')
    x = C.M.cm2_enc.encode_int(BAKE(cur), primer, ORDERS)
    log(f'END ideal {best:.3f} (start {start:.3f}, {best - start:+.3f}); exact bits {x.bit_length()}, '
        f'glyphs {-(-x.bit_length() // 5)}; priced as built {J.report(PRICE_START)} -> {J.report(PRICE)}')


def save(cur: str, best: float, start: float, phases: list, names: dict[str, str]) -> None:
    open(os.path.join(C.OUT, 'best_typed.py'), 'w').write(cur)
    json.dump(dict(start_bits=start, bits=best, phases=phases, names=names, s2_baked=S2,
                   orders=list(ORDERS), primer=C.PRIMER, typed_start=PRICE_START, typed=PRICE,
                   objective=J.SEARCH_RULE),
              open(os.path.join(C.OUT, 'search.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
