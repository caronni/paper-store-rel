"""converge.py -- the stage 1-2 alternation as code, on demand only
(2026-11-09, card 21 of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding
H1 and hand step 1; the owner's ruling of 2026-11-08 evening: the heavy
steps "should only be on-demand, when full optimisation/minimisation is
requested").  No build runs it; the first lap is the owner's.

  PYTHONPATH=src:. env/bin/python bootstrap/stage1/converge.py [--laps N] [--dry-run] [--workers N] [--root DIR]

One lap is one cycle of the all-out run of 2026-11-08 (STAGE1-REVAMP-
2026-11-06.md, "The all-out run", its cycle table), done there by hand,
here by the steps below, each a run of the STAGED copy of its script (L
the lap's staging tree, B its chain build L/build/sheets/stage1, W
--workers):
   1. chain-start   chain_v2.py build --tree L --out B (the lap's own chain
                    build, the primer of the reader's search);
   2. reader-search r2reader/changeset/run_search_cv.py under B's upper a.py
                    (--case upper, the print's case: the owner's ruling of
                    2026-11-08 evening), its default bounds, the swaps and
                    the order families, into L/build/reader-search/;
   3. land-reader   land_reader.py --replay steps.json --search search.json
                    --write --r2reader L/r2reader (card 18), only when the
                    search's summary.json says the text moved; exit 1 with
                    'REFUSED: ' in its output is a refusal (below);
   4. chain-reader  chain_v2.py build, only when the reader landed;
   5. search-upper, search-lower  stage1/search.py --case C --freeze (the
                    C mirror, the seeds, the kicks), every input a flag
                    naming L's files, the frozen file and the seed written
                    into L/stage1/;
   6. chain-search  chain_v2.py build (joint.py --land refuses a chain
                    build that is not of the frozen files: the card lists
                    no build between a.py's search and the joint stage; the
                    tree's joint.land_check needs one, and the tree wins);
   7. joint         joint.py --land --case upper (card 20): exit 0 landed,
                    3 nothing to land (both accepted), 1 with 'NOT LANDED: '
                    in its output and no traceback a refusal (below);
   8. chain-joint   chain_v2.py build, only when the joint stage landed;
   9. readable      stage1/a_readable_upper.py: its header kept, the body
                    replaced by B/upper/readable.py (hand step 7; the header's
                    prose stays the lander's to write);
  10. the lanes     r2reader/test_reader_identity.py (lanes A, B, S, C, D,
                    READER_IDENTITY_CHAIN=B/upper), stage1/test_identity.py
                    --build B, chain_v2.py e2e lower and upper.
Every step's command line, exit code, wall time and log (L/logs/, written
as the step runs) go into the record.  A refusal (since 2026-11-09; steps 3
and 7, Step.refused and Step.refusal: a documented exit code with the
tool's refusal line in the output and no Python traceback) is nothing
landed by that step: the lap's state files are put back as they were before
it (the tools write none of them when they refuse), the step's record and
the lap's 'refused' list say which step refused and its line, and the lap
goes on.  Any other exit code, or a traceback, is a failure.

The staging tree (build/converge/lap-N/, or --root DIR/lap-N/): copies of
bootstrap/stage1/ and bootstrap/r2reader/ (lap 1 from the tree, lap N from
lap N-1), copies of bootstrap/'s top-level .py and .json files (so the
copied paths.py names L/build/ as the build: CHAIN, the reader search's
default primer and the lanes' default chain build are the lap's), a folder
L/stage3/ holding copies of stage3/c.py and c_readable.py (since
2026-11-09: the bundle the lap reads is fixed when the lap is staged, not
read live from the tree for hours) and a symbolic link for every other
entry of stage3/, and a symbolic link for every other top-level entry but
build/ (typed/, r2/ and the rest, read only).  The tree is untouched until
the gate.  A real run renames an earlier --root to ROOT.replaced-N first;
nothing is deleted.

The state of a tree is the sha256 of the six texts the cycle moves
(TEXTS: stage1/template.py, frozen_lower.json, frozen_upper.json and
r2reader/reader_template.py, reader_lite_v1.py, reader_long_v1.py) and of
the bundle stage3/c.py, which the lap reads and never moves (in the state
since 2026-11-09); its key the sha256 of the listing 'SHA256  PATH' per
file (state()).  A frozen file counts by its spelling (since 2026-11-09,
spelling_sha256): the sha256 of its case, edits and letters as canonical
JSON (sorted keys, no spaces), so the inputs key search.py --freeze writes
(card 6), its record, and the history[] and joint record joint.py --land
writes do not move the state; the other files count by their bytes.  So a
lap that lands nothing has the state it started with, and the stop rule's
"no move" fires.  The gate also checks every state file's bytes (state()'s
'bytes').

The rules, in code (decide(), best()):
  - the owner's key (stage1/objective.py since 2026-11-09, the one rule
    joint.py and run_search.py decide by too; the owner's ruling of
    2026-11-08 evening): the print's typed total (upper), then a.py's
    characters, as the lap's chain build has them (build.json typed_total
    and apy_chars; lower's are reported beside them); objective.better: a
    lower typed total, or an equal one with a smaller a.py; equal both,
    the incumbent stays;
  - a lap stops the run when it moves nothing (the state after is the state
    before), when its state after was seen before (the start's or an
    earlier lap's: an oscillation), when its key is worse than the key
    before it, or when a step fails; a lap whose key is lower or equal and
    whose state is new is accepted and the next lap starts from it;
  - after the last lap, the lap of the lowest key (ties to the earliest,
    the start first: objective.better against the incumbent) is the one
    landed; an equal-key lap is a step of the walk, never landed by
    itself; when that is the start, nothing
    is copied back (exit 3), so the tree changes only on a strict gain by
    the owner's key; a failed step lands nothing, not even an earlier
    lap's gain (exit 1; the laps stay in ROOT to be looked at); a refused
    step is not a failure (since 2026-11-09): the lap goes on with the
    texts that step left unchanged, is judged by these rules, and the run
    ends normally, an earlier lap's gain landed by the gate when it beats
    the start.
The gate (gate()): refused when the tree's state is no longer the start's
or a state file's bytes changed (someone changed the tree meanwhile); else the tree's files are saved into
ROOT/backup/, the staged texts copied back (the six TEXTS, a_readable_upper.py
and the new or changed files of stage1/seeds/; every other file of L's
stage1/ and r2reader/ that differs from the tree's is listed in the record,
not copied), and in the tree: chain_v2.py build into build/sheets/stage1/,
the lanes (pytest on r2reader/test_reader_identity.py, stage1/
test_identity.py, test_joint.py (since 2026-11-09), test_stage4_header.py
and test_print_vector.py, gate T of the review; chain_v2.py e2e lower and
upper), make_qr.py with its default --out, the tracked stage1/qr/ (a
landing step, card 13: the codes, qr.json and qr.prov.json, tracked since
2026-11-09), and run_sections.py --write --section qr, the table of the
codes in stage1/qr/README.md (since 2026-11-09).  A landing's commit
includes stage1/qr/ with the texts.  A step
that fails restores every file the gate wrote from ROOT/backup/, and since
2026-11-09 removes every file in stage1/qr/ that was not there before the
gate (the folder's listing is taken before the copy-back; a file make_qr
newly creates would otherwise survive), then runs the gate's first step
again, `chain_v2.py build` into the tree's chain build (bootstrap/
paths.CHAIN; a minute), so the chain build is of the restored texts and
the tree is exactly as it was (the gate record's 'rebuilt', its log in
ROOT/gate-restore-logs/; a failed rebuild is said in the record's 'why').
An interrupt (^C) restores the files and re-raises without the rebuild.

The record: ROOT/converge.json (rewritten after every lap and at the end):
the rules, the start's state and totals, every lap (its folder, the state
before and after, the totals and keys, each step's command, exit code, wall
time and log, the verdict), the lap landed, the gate's steps and copies,
and the hand steps left (the a_readable_upper.py header's prose, the
history line of reader_template's ROLE_TABLE when the reader moved);
ROOT/converge.prov.json beside it (bootstrap/prov.py).  Exit 0 landed, 3
nothing to land, 1 a failed step or a refused gate.

--dry-run prints the plan of one lap on the current tree (the staging
folder, the exact commands with their conditions, the gate's commands) and
the state key, with the tree's chain build totals when that build is
fresh; it runs none of the commands and writes nothing.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from typing import Callable

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.dirname(HERE)
sys.path.insert(0, BOOT)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import cli  # noqa: E402  (bootstrap/cli.py: unknown flags refused, --help writes nothing)
import env as E  # noqa: E402  (bootstrap/env.py: PY, ROOT, child_env)
import paths as P  # noqa: E402  (bootstrap/paths.py: CONVERGE, CHAIN, CASES, freshness)
import prov  # noqa: E402  (bootstrap/prov.py: converge.prov.json beside converge.json)
import objective as O  # noqa: E402  (stage1/objective.py, 2026-11-09: print_key and better, the one rule)

FORMAT = 'converge 1'
TEXTS = ('stage1/template.py', 'stage1/frozen_lower.json', 'stage1/frozen_upper.json',
         'r2reader/reader_template.py', 'r2reader/reader_lite_v1.py', 'r2reader/reader_long_v1.py')
BUNDLE = 'stage3/c.py'                           # in the state since 2026-11-09; read by the lap, never moved by it
STATE_FILES = TEXTS + (BUNDLE,)
FROZEN = ('stage1/frozen_lower.json', 'stage1/frozen_upper.json')   # keyed by their spelling (2026-11-09)
SPELLING = ('case', 'edits', 'letters')          # a frozen file's spelling: what make_typed builds from
READABLE = 'stage1/a_readable_upper.py'
READABLE_END = "# ---- end of the committed copy's header; readable.py follows ----\n"   # test_identity.COMMITTED_END
SEEDS = 'stage1/seeds'
QR = 'stage1/qr'
STAGED = ('stage1', 'r2reader')                  # the folders a lap copies; the texts move in them
STAGED_FILES = ('stage3/c.py', 'stage3/c_readable.py')   # copied into the lap's own stage3/ (2026-11-09)
SKIP = ('build', '__pycache__')                  # neither copied nor linked into a lap
CHAIN_REL = os.path.relpath(P.CHAIN, P.BOOT)     # build/sheets/stage1, the chain build in any tree
IGNORE = shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store')
PRINT_CASE = O.PRINT_CASE
KEY_RULE = "the owner's key: " + O.RULE
STOP_RULE = ('a lap stops the run when its state is the state before (no move), was seen before (revisited), '
             'its key is worse, or a step fails (a refused landing is no failure: nothing landed by that step, '
             'the lap goes on); a lower or equal key on a new state goes on; the lap landed '
             'is the one whose key is better (objective.better) than the start\'s and every earlier '
             "candidate's: an equal key never replaces the incumbent, so ties go to the earliest (the start first)")
LANDED, FAILED, NOTHING = 0, 1, 3
TOTAL_KEYS = ('typed_total', 'apy_chars', 'G', 'C', 'x_bits', 'orders')
GATE_TESTS = ('r2reader/test_reader_identity.py', 'stage1/test_identity.py', 'stage1/test_joint.py',
              'stage1/test_stage4_header.py', 'stage1/test_print_vector.py')
TRACEBACK = 'Traceback (most recent call last)'   # in a step's output: a failure, never a refusal


# ---- the state and the rules ----

def sha256_file(p: str) -> str:
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def spelling_sha256(p: str) -> str:
    """The sha256 of a frozen file's spelling, its case, edits and letters
    as canonical JSON (sorted keys, no spaces, ASCII): the record, the
    inputs, the history[] and the joint record a freeze or joint.py --land
    writes leave it as it is (since 2026-11-09)."""
    with open(p) as f:
        d = json.load(f)
    blob = json.dumps({k: d.get(k) for k in SPELLING}, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def state(tree: str) -> dict:
    """{files: {path: sha256}, key, bytes}: the state files of tree (a
    bootstrap/ or a lap), each by the sha256 of its content, a frozen file
    by the sha256 of its spelling (spelling_sha256); the key the sha256 of
    their listing; bytes every file's sha256 as it is on disk (the gate's
    check that nobody touched the tree)."""
    files = {r: spelling_sha256(os.path.join(tree, r)) if r in FROZEN else sha256_file(os.path.join(tree, r))
             for r in STATE_FILES}
    listing = ''.join(f'{s}  {r}\n' for r, s in files.items())
    return {'files': files, 'key': hashlib.sha256(listing.encode()).hexdigest(),
            'bytes': {r: sha256_file(os.path.join(tree, r)) for r in STATE_FILES}}


def print_key(totals: dict) -> tuple[int, int]:
    """The owner's order of the print (stage1/objective.print_key): upper's
    typed total, then upper's a.py characters."""
    return O.print_key(totals)


def decide(before: dict, after: dict, key_before: tuple, key_after: tuple, seen: set) -> tuple[bool, str]:
    """A lap's verdict -> (accepted, why).  before, after: state() of the
    lap's texts; seen: the state keys of the start and of every lap before."""
    if after['key'] == before['key']:
        return False, 'no move: the state after is the state before'
    if after['key'] in seen:
        return False, f'revisited: the state after ({after["key"][:16]}) was seen before'
    if O.better(key_before, key_after):
        return False, f'worse: the key {tuple(key_before)} -> {tuple(key_after)}'
    if not O.better(key_after, key_before):
        return True, f'equal key {tuple(key_after)} on a new state: accepted, the next lap starts from it'
    return True, f'gain: the key {tuple(key_before)} -> {tuple(key_after)}'


def best(start_key: tuple, laps: list) -> int:
    """The lap to land: the start (0) is the incumbent, and an accepted lap
    replaces it only when objective.better holds (a lower typed total, or
    an equal one with a smaller a.py), so ties go to the earliest; 0 when
    no accepted lap is better than the start."""
    n, k = 0, tuple(start_key)
    for lap in laps:
        if lap.get('accepted') and O.better(lap['key_after'], k):
            n, k = lap['n'], tuple(lap['key_after'])
    return n


# ---- the steps ----

@dataclasses.dataclass
class Step:
    name: str
    argv: list = dataclasses.field(default_factory=list)   # empty: a step of this file (kind 'py')
    when: str | None = None        # run only when this fact of the lap holds: reader_moved, reader_landed, joint_landed
    ok: tuple = (0,)               # the exit codes that pass
    env: dict = dataclasses.field(default_factory=dict)
    note: str = ''
    refused: tuple = ()            # the exit codes that are a refusal when the output says refusal (2026-11-09)
    refusal: str = ''              # the refusal's mark in the output, its line the record's why

    def shown(self) -> str:
        pre = ' '.join(f'{k}={shlex.quote(str(v))}' for k, v in self.env.items())
        cmd = shlex.join(str(a) for a in self.argv) if self.argv else f'(converge.py: {self.note})'
        cond = f'   [only when {self.when}]' if self.when else ''
        oks = f'   [exit {", ".join(map(str, self.ok))} passes]' if self.ok != (0,) else ''
        ref = (f'   [exit {", ".join(map(str, self.refused))} with {self.refusal.strip()!r} in the output and no '
               'traceback: refused, nothing landed by it]') if self.refused else ''
        return (pre + ' ' if pre else '') + cmd + cond + oks + ref

    def refusal_of(self, rc: int, out: str) -> str | None:
        """The refusal's line when exit rc with the output out is a refusal
        (a documented exit code, the mark in the output, no traceback);
        None for a pass or a failure."""
        if rc in self.ok or rc not in self.refused or TRACEBACK in out:
            return None
        lines = [ln.strip() for ln in out.splitlines() if self.refusal in ln]
        return lines[-1] if lines else None


def lap_steps(lap: str, workers: int, py: str = E.PY) -> list[Step]:
    """The plan of one lap in the staging tree lap (STAGED copies run)."""
    j = os.path.join
    b = j(lap, CHAIN_REL)
    rs = j(lap, 'build', 'reader-search')
    reader = j(lap, 'r2reader', 'reader_lite_v1.py')
    bundle = j(lap, 'stage3', 'c.py')
    w = str(workers)

    def chain(name: str, when: str | None = None) -> Step:
        return Step(name, [py, j(lap, 'stage1', 'chain_v2.py'), 'build', '--tree', lap, '--out', b], when)

    def search(case: str) -> Step:
        other = 'lower' if case == 'upper' else 'upper'
        return Step(f'search-{case}', [py, j(lap, 'stage1', 'search.py'), '--case', case, '--freeze', '--workers', w,
                                       '--bundle', bundle, '--reader', reader,
                                       '--frozen', j(lap, 'stage1', f'frozen_{case}.json'),
                                       '--other-frozen', j(lap, 'stage1', f'frozen_{other}.json'),
                                       '--seeds', j(lap, SEEDS), '--build', j(lap, 'build', 'stage1'),
                                       '--freeze-dir', j(lap, 'stage1')])

    def e2e(case: str) -> Step:
        return Step(f'e2e-{case}', [py, j(lap, 'stage1', 'chain_v2.py'), 'e2e', case, '--tree', lap, '--out', b])

    return [
        chain('chain-start'),
        Step('reader-search', [py, j(lap, 'r2reader', 'changeset', 'run_search_cv.py'), '--reader', reader,
                               '--bundle', bundle, '--case', PRINT_CASE, '--primer', j(b, PRINT_CASE, 'a.py'),
                               '--out', rs, '--workers', w]),
        Step('land-reader', [py, j(lap, 'r2reader', 'changeset', 'land_reader.py'), '--replay', j(rs, 'steps.json'),
                             '--search', j(rs, 'search.json'), '--write', '--chain', j(b, PRINT_CASE),
                             '--r2reader', j(lap, 'r2reader')], when='reader_moved', refused=(1,),
             refusal='REFUSED: '),
        chain('chain-reader', 'reader_landed'),
        search('upper'),
        search('lower'),
        chain('chain-search'),
        Step('joint', [py, j(lap, 'stage1', 'joint.py'), '--land', '--case', PRINT_CASE, '--out', j(lap, 'build', 'joint'),
                       '--workers', w, '--build', b, '--freeze-dir', j(lap, 'stage1'), '--reader', reader,
                       '--bundle', bundle, '--r2reader', j(lap, 'r2reader')], ok=(0, 3), refused=(1,),
             refusal='NOT LANDED: '),
        chain('chain-joint', 'joint_landed'),
        Step('readable', note=f'{READABLE} = its header + {j(b, PRINT_CASE, "readable.py")}'),
        Step('lane-reader', [py, j(lap, 'r2reader', 'test_reader_identity.py')],
             env={'READER_IDENTITY_CHAIN': j(b, PRINT_CASE)}),
        Step('lane-identity', [py, j(lap, 'stage1', 'test_identity.py'), '--build', b]),
        e2e('lower'),
        e2e('upper'),
    ]


def gate_steps(tree: str, py: str = E.PY) -> list[Step]:
    """The steps in the tree after the copy-back."""
    j = os.path.join
    b = j(tree, CHAIN_REL)
    chain_v2 = j(tree, 'stage1', 'chain_v2.py')
    return [Step('chain', [py, chain_v2, 'build', '--out', b]),
            Step('lanes', [py, '-m', 'pytest'] + [j(tree, t) for t in GATE_TESTS] + ['-q', '-p', 'no:cacheprovider']),
            Step('e2e-lower', [py, chain_v2, 'e2e', 'lower', '--out', b]),
            Step('e2e-upper', [py, chain_v2, 'e2e', 'upper', '--out', b]),
            Step('make_qr', [py, j(tree, 'stage1', 'qr', 'make_qr.py'), '--s1', b, '--out', j(tree, QR)]),
            Step('qr-readme', [py, j(tree, 'run_sections.py'), '--write', '--section', 'qr', '--root', tree])]


def stage(tree: str, src: str, lap: str) -> None:
    """The staging tree lap: src's stage1/ and r2reader/ copied (src the tree
    or the lap before), tree's top-level .py and .json files copied, a
    folder stage3/ with src's c.py and c_readable.py copied and every other
    entry of tree's stage3/ linked (since 2026-11-09: the bundle is not read
    live during the lap), every other top-level entry of tree but build/
    linked."""
    os.makedirs(lap)
    own = {os.path.dirname(f): set() for f in STAGED_FILES}
    for f in STAGED_FILES:
        own[os.path.dirname(f)].add(os.path.basename(f))
    for name in sorted(os.listdir(tree)):
        if name in SKIP or name.startswith('.'):
            continue
        dst = os.path.join(lap, name)
        if name in STAGED:
            shutil.copytree(os.path.join(src, name), dst, symlinks=True, ignore=IGNORE)
        elif name in own and os.path.isdir(os.path.join(tree, name)):
            os.makedirs(dst)
            for x in sorted(os.listdir(os.path.join(tree, name))):
                if x in SKIP or x == '.DS_Store':
                    continue
                if x in own[name]:
                    shutil.copy2(os.path.join(src, name, x), os.path.join(dst, x))
                else:
                    os.symlink(os.path.join(tree, name, x), os.path.join(dst, x))
        elif os.path.isfile(os.path.join(tree, name)) and name.endswith(('.py', '.json')):
            shutil.copy2(os.path.join(tree, name), dst)
        else:
            os.symlink(os.path.join(tree, name), dst)


def regenerate_readable(lap: str) -> str:
    """a_readable_upper.py of lap: its header kept, its body B/upper/readable.py."""
    p = os.path.join(lap, READABLE)
    text = open(p).read()
    if text.count(READABLE_END) != 1:
        raise RuntimeError(f'{p}: the header marker is not there once')
    body = open(os.path.join(lap, CHAIN_REL, PRINT_CASE, 'readable.py')).read()
    new = text.split(READABLE_END, 1)[0] + READABLE_END + body
    if new != text:
        open(p, 'w').write(new)
    return 'body replaced' if new != text else 'unchanged'


def snapshot(lap: str) -> dict[str, bytes]:
    """The lap's state files as bytes (taken before a step that may refuse)."""
    return {r: open(os.path.join(lap, r), 'rb').read() for r in STATE_FILES if os.path.isfile(os.path.join(lap, r))}


def put_back(lap: str, kept: dict[str, bytes]) -> list[str]:
    """The lap's state files as snapshot() kept them -> the files that differed and were written back."""
    out = []
    for r, b in kept.items():
        p = os.path.join(lap, r)
        if not os.path.isfile(p) or open(p, 'rb').read() != b:
            open(p, 'wb').write(b)
            out.append(r)
    return out


def listing(top: str) -> set[str] | None:
    """Every file and folder under top, relative to it; None when top is not there."""
    if not os.path.isdir(top):
        return None
    out: set[str] = set()
    for d, dirs, files in os.walk(top):
        for x in dirs + files:
            out.add(os.path.relpath(os.path.join(d, x), top))
    return out


def remove_new(top: str, before: set[str] | None) -> list[str]:
    """Remove every file and folder under top that is not in before (listing() taken earlier), top itself
    too when it was not there (before None) and is empty after; -> the removed paths, relative to top, sorted."""
    gone: list[str] = []
    if not os.path.isdir(top):
        return gone
    existed, before = before is not None, before or set()
    for d, dirs, files in os.walk(top, topdown=False):
        for f in files:
            r = os.path.relpath(os.path.join(d, f), top)
            if r not in before:
                os.remove(os.path.join(d, f))
                gone.append(r)
        for x in dirs:
            r = os.path.relpath(os.path.join(d, x), top)
            p = os.path.join(d, x)
            if r not in before and os.path.isdir(p) and not os.listdir(p):
                os.rmdir(p)
                gone.append(r + '/')
    if not existed and not os.listdir(top):
        os.rmdir(top)
        gone.append('./')
    return sorted(gone)


def changed(a: str, b: str, sub: str) -> list[str]:
    """The files under a/sub that are new or differ from b/sub, paths relative to a."""
    out = []
    top = os.path.join(a, sub)
    for d, dirs, files in os.walk(top):
        dirs[:] = sorted(x for x in dirs if x != '__pycache__')
        for f in sorted(files):
            if f.endswith('.pyc') or f == '.DS_Store':
                continue
            r = os.path.relpath(os.path.join(d, f), a)
            q = os.path.join(b, r)
            if not os.path.isfile(q) or sha256_file(q) != sha256_file(os.path.join(a, r)):
                out.append(r)
    return out


# ---- the driver ----

class Driver:
    """One run: the laps in ROOT, then the gate in TREE.  run(), facts()
    and totals() are the seams the tests replace."""

    def __init__(self, tree: str = BOOT, root: str = None, laps: int = 4, workers: int = 8,
                 say: Callable[[str], None] = None) -> None:
        self.tree = os.path.abspath(tree)
        self.root = os.path.abspath(root or os.path.join(self.tree, os.path.relpath(P.CONVERGE, P.BOOT)))
        self.laps = laps
        self.workers = workers
        self.cwd = os.path.dirname(self.tree)          # the repository root: the run lines' cwd
        self.say = say or (lambda m: print(time.strftime('%H:%M:%S ') + m, flush=True))
        self.rec: dict = {}

    # -- the seams --
    def run(self, step: Step, log: str, where: str) -> int:
        """step's command, cwd the repository root, PYTHONPATH src:., its
        output written to log and echoed as it comes -> its exit code."""
        with open(log, 'w') as f:
            f.write('$ ' + step.shown() + '\n')
            f.flush()
            p = subprocess.Popen([str(a) for a in step.argv], cwd=self.cwd, env=E.child_env(**step.env),
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in p.stdout:
                f.write(line)
                f.flush()
                sys.stdout.write(line)
            return p.wait()

    def totals(self, build: str) -> dict:
        """{case: build.json's typed_total, apy_chars, G, C, x_bits, orders}
        of the chain build, each case checked fresh with its pages."""
        out = {}
        for c in P.CASES:
            rec, _ = P.freshness(P.chain(c, build), pages=True)
            out[c] = {k: rec[k] for k in TOTAL_KEYS}
        return out

    def facts(self, lap: str, step: Step, rc: int) -> dict:
        """What a step tells the conditions after it."""
        if step.name == 'reader-search':
            s = json.load(open(os.path.join(lap, 'build', 'reader-search', 'summary.json')))
            return {'reader_moved': bool(s['moved'])}
        if step.name == 'land-reader':
            return {'reader_landed': rc == 0}
        if step.name == 'joint':
            return {'joint_landed': rc == 0}
        return {}

    # -- the record --
    def save(self) -> str:
        os.makedirs(self.root, exist_ok=True)
        p = os.path.join(self.root, 'converge.json')
        tmp = p + '.tmp'
        open(tmp, 'w').write(json.dumps(self.rec, indent=1) + '\n')
        os.replace(tmp, p)
        return p

    def steps_run(self, steps: list[Step], where: str, logs: str, facts_of=None,
                  lap: str | None = None) -> tuple[list, str | None]:
        """steps in order (a 'py' step works on the lap folder lap) -> ([step
        records], the name of the failed step or None).  A step that refuses
        (Step.refusal_of; since 2026-11-09) is not a failure: its record says
        refused and why, the lap's state files are put back as they were
        before it (a refusal writes none of them; one that did is listed under
        'restored'), and the steps after it run."""
        os.makedirs(logs, exist_ok=True)
        done, facts = [], {}
        for i, s in enumerate(steps, 1):
            r = dict(name=s.name, command=s.shown(), argv=[str(a) for a in s.argv], env=s.env, when=s.when)
            if s.when and not facts.get(s.when):
                r.update(skipped=True, rc=None, wall_s=0)
                done.append(r)
                self.say(f'{where} {s.name}: skipped ({s.when} does not hold)')
                continue
            log = os.path.join(logs, f'{i:02d}-{s.name}.log')
            self.say(f'{where} {s.name}: {s.shown()}')
            kept = snapshot(lap) if s.refused and lap else None
            t0 = time.time()
            try:
                if s.argv:
                    rc = self.run(s, log, where)
                else:
                    msg = regenerate_readable(lap) if s.name == 'readable' else None
                    open(log, 'w').write(f'{s.note}: {msg}\n')
                    rc = 0
            except Exception as e:      # noqa: BLE001  (a step that raises fails, the record says why)
                rc = 1
                r['error'] = f'{type(e).__name__}: {e}'
            r.update(rc=rc, wall_s=round(time.time() - t0, 1), log=prov.shown(log))
            done.append(r)
            self.say(f'{where} {s.name}: exit {rc}, {r["wall_s"]} s')
            why = s.refusal_of(rc, open(log, errors='replace').read()) if 'error' not in r and \
                os.path.isfile(log) else None
            if why:
                r.update(refused=True, why=why, restored=put_back(lap, kept) if kept else [])
                self.say(f'{where} {s.name}: refused, nothing landed by it ({why})')
            elif rc not in s.ok:
                return done, s.name
            if facts_of:
                try:
                    facts.update(facts_of(s, rc))
                except Exception as e:  # noqa: BLE001
                    r['error'] = f'{type(e).__name__}: {e}'
                    return done, s.name
        return done, None

    # -- a lap --
    def run_lap(self, n: int, src: str, seen: set) -> dict:
        lap = os.path.join(self.root, f'lap-{n}')
        stage(self.tree, src, lap)
        before = state(lap)
        rec = dict(n=n, dir=prov.shown(lap), source=prov.shown(src), state_before=before)
        self.say(f'lap {n}: staged in {lap} from {src}; state {before["key"][:16]}')
        totals_before: dict = {}

        def facts_of(s: Step, rc: int) -> dict:
            if s.name == 'chain-start':     # the lap's texts as built: the key before
                totals_before.update(self.totals(os.path.join(lap, CHAIN_REL)))
            return self.facts(lap, s, rc)
        steps, failed = self.steps_run(lap_steps(lap, self.workers), f'lap {n}', os.path.join(lap, 'logs'),
                                       facts_of, lap)
        rec['steps'] = steps
        rec['refused'] = [dict(step=x['name'], why=x['why']) for x in steps if x.get('refused')]
        if totals_before:
            rec['totals_before'] = totals_before
            rec['key_before'] = print_key(totals_before)
        if failed:
            rec.update(accepted=False, failed=failed, why=f'the step {failed} failed')
            return rec
        rec['totals_after'] = self.totals(os.path.join(lap, CHAIN_REL))
        rec['state_after'] = after = state(lap)
        rec['key_after'] = print_key(rec['totals_after'])
        rec['accepted'], rec['why'] = decide(before, after, rec['key_before'], rec['key_after'], seen)
        return rec

    def converge(self) -> int:
        if os.path.exists(self.root):
            k = 1
            while os.path.exists(f'{self.root}.replaced-{k}'):
                k += 1
            os.rename(self.root, f'{self.root}.replaced-{k}')
            self.say(f'an earlier {self.root} renamed to {self.root}.replaced-{k}')
        os.makedirs(self.root)
        start = state(self.tree)
        try:
            start_totals = self.totals(os.path.join(self.tree, CHAIN_REL))
        except Exception as e:          # noqa: BLE001  (the tree's chain build stale or absent: lap 1's own build)
            start_totals, self.rec['start_totals_note'] = None, f'{type(e).__name__}: {e}'
        self.rec.update(format=FORMAT, date=time.strftime('%Y-%m-%d'), tree=prov.shown(self.tree),
                        root=prov.shown(self.root), laps_max=self.laps, workers=self.workers,
                        rule=KEY_RULE, stop_rule=STOP_RULE, start={'state': start, 'totals': start_totals},
                        laps=[], landed=False, hand_left=[])
        seen, src, code = {start['key']}, self.tree, NOTHING
        start_key = None
        for n in range(1, self.laps + 1):
            lap = self.run_lap(n, src, seen)
            if n == 1:
                if lap['state_before']['key'] != start['key']:
                    lap.update(accepted=False, failed='stage', why='lap 1 was not staged with the tree\'s state')
                start_key = lap.get('key_before')     # the tree's texts as lap 1 built them
                self.rec['start']['key'] = start_key
            self.rec['laps'].append(lap)
            self.save()
            self.say(f'lap {n}: {lap["why"]}' + ''.join(f'; {x["step"]} refused: {x["why"]}'
                                                       for x in lap.get('refused', [])))
            if lap.get('failed') or not lap['accepted']:
                if lap.get('failed'):
                    code = FAILED
                break
            seen.add(lap['state_after']['key'])
            src = os.path.join(self.root, f'lap-{n}')
        if code != FAILED and start_key is not None:
            n = best(start_key, self.rec['laps'])
            self.rec['best'] = n
            if n:
                code = self.gate(self.rec['laps'][n - 1], start)
            else:
                self.say(f'nothing to land: no lap lowers the key {start_key} ({KEY_RULE})')
        self.rec['exit'] = code
        p = self.save()
        self.write_prov(p)
        self.say(f'converge.json: {p}; exit {code}')
        return code

    # -- the gate --
    def gate(self, lap: dict, start: dict) -> int:
        ldir = os.path.join(self.root, f'lap-{lap["n"]}')
        g = self.rec['gate'] = dict(lap=lap['n'], steps=[], copied=[], created=[], not_copied=[], restored=False)
        now = state(self.tree)
        if now['key'] != start['key'] or now['bytes'] != start['bytes']:
            moved = sorted(r for r in STATE_FILES if now['bytes'][r] != start['bytes'][r])
            g['why'] = (f'refused: the tree\'s state is {now["key"][:16]}, not the start\'s {start["key"][:16]}'
                        if now['key'] != start['key'] else
                        f'refused: the tree\'s {", ".join(moved)} changed since the start (the spelling the same)')
            self.say(g['why'])
            return FAILED
        files = list(TEXTS) + [READABLE] + changed(ldir, self.tree, SEEDS)   # c.py is never copied back
        skip = set(files)
        for sub in STAGED:
            g['not_copied'] += [r for r in changed(ldir, self.tree, sub) if r not in skip]
        backup = os.path.join(self.root, 'backup')
        saved = []                      # (path in the tree, its backup or None when it was not there)
        qr = os.path.join(self.tree, QR)
        qr_before = listing(qr)         # since 2026-11-09: a file make_qr creates is removed on a failed gate
        for r in files + [os.path.join(QR, f) for f in sorted(x for x in qr_before or () if os.path.isfile(
                os.path.join(qr, x)))]:
            t = os.path.join(self.tree, r)
            if os.path.isfile(t):
                bk = os.path.join(backup, r)
                os.makedirs(os.path.dirname(bk), exist_ok=True)
                shutil.copy2(t, bk)
                saved.append((t, bk))
            else:
                saved.append((t, None))
        try:
            for r in files:
                t = os.path.join(self.tree, r)
                if not os.path.isfile(t):
                    g['created'].append(r)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copy2(os.path.join(ldir, r), t)
                g['copied'].append(r)
            assert state(self.tree)['key'] == lap['state_after']['key'], 'the copied texts are not the lap\'s'
            steps, failed = self.steps_run(gate_steps(self.tree), 'gate', os.path.join(self.root, 'gate-logs'))
            g['steps'] = steps
            if failed:
                raise RuntimeError(f'the step {failed} failed in the tree')
        except BaseException as e:     # a failed step, a refused copy, ^C: the tree's files as they were
            for t, bk in saved:
                if bk:
                    shutil.copy2(bk, t)
                elif os.path.isfile(t):
                    os.remove(t)        # a seed file the copy-back created
            g['qr_removed'] = remove_new(qr, qr_before)   # what make_qr (or any step) added to qr/
            g.update(restored=True, why=f'{type(e).__name__}: {e}; the tree\'s files restored from {backup}'
                                        + (f', {len(g["qr_removed"])} new file(s) in {QR}/ removed'
                                           if g['qr_removed'] else ''))
            if not isinstance(e, Exception):     # ^C: no rebuild; the chain build may be of the staged texts
                g['why'] += '; interrupted: the chain build may be of the staged texts, chain_v2.py build remakes it'
                self.say(g['why'])
                raise
            # since 2026-11-09: the tree's chain build remade from the restored texts, so the tree is consistent
            rb, failed_rb = self.steps_run(gate_steps(self.tree)[:1], 'gate-restore',
                                           os.path.join(self.root, 'gate-restore-logs'))
            g['rebuilt'] = rb
            g['why'] += ('; the chain build remade from the restored texts (chain_v2.py build)' if not failed_rb else
                         '; the chain build NOT remade (chain_v2.py build failed, its log in gate-restore-logs/): '
                         'it may be of the staged texts')
            self.say(g['why'])
            return FAILED
        self.rec['landed'] = True
        self.rec['hand_left'] = [f'{READABLE}: the header\'s prose names the build it is of; the lander writes it']
        if lap['state_after']['files']['r2reader/reader_template.py'] != start['files']['r2reader/reader_template.py']:
            self.rec['hand_left'].append("r2reader/reader_template.py: ROLE_TABLE's history line for the new "
                                         "letters is the lander's to write (land_reader.py's report)")
        self.say(f'LANDED lap {lap["n"]}: {", ".join(g["copied"])}; the lanes, make_qr and the qr table passed '
                 f'in the tree; the commit takes {QR}/ with the texts')
        return LANDED

    def write_prov(self, p: str) -> None:
        ins = [prov.entry(os.path.join(self.tree, r), role='a text of the state') for r in STATE_FILES]
        checks = [prov.check(f'lap {lap["n"]}: {s["name"]}', None if s.get('skipped') else s['rc'] == 0, s['rc'])
                  for lap in self.rec['laps'] for s in lap.get('steps', [])]
        checks += [prov.check(f'gate: {s["name"]}', s['rc'] == 0, s['rc'])
                   for s in self.rec.get('gate', {}).get('steps', [])]
        checks += [prov.check(f'gate-restore: {s["name"]}', s['rc'] == 0, s['rc'])     # since 2026-11-09
                   for s in self.rec.get('gate', {}).get('rebuilt', [])]
        dec = [prov.decision(f'lap {lap["n"]}', KEY_RULE + '; ' + STOP_RULE,
                             {'accepted': lap.get('accepted'), 'why': lap.get('why')}) for lap in self.rec['laps']]
        dec.append(prov.decision('the lap landed', KEY_RULE, self.rec.get('best')))
        prov.write(p, os.path.abspath(__file__), ins, checks, dec)

    # -- the dry run --
    def plan(self) -> str:
        lap = os.path.join(self.root, 'lap-1')
        st = state(self.tree)
        out = [f'converge.py --dry-run: the plan of one lap on {self.tree} (nothing run, nothing written)', '',
               f'state key {st["key"]}']
        out += [f'  {s}  {r}' for r, s in st['files'].items()]
        try:
            t = self.totals(os.path.join(self.tree, CHAIN_REL))
            out.append(f'the tree\'s chain build {os.path.join(self.tree, CHAIN_REL)}: key {print_key(t)} '
                       f'(upper typed {t["upper"]["typed_total"]}, a.py {t["upper"]["apy_chars"]}; lower typed '
                       f'{t["lower"]["typed_total"]}, a.py {t["lower"]["apy_chars"]})')
        except Exception as e:          # noqa: BLE001
            out.append(f'the tree\'s chain build: not read ({type(e).__name__}: {e}); lap 1 builds its own')
        out += ['', f'the staging tree {lap}' + (f' ({self.root} exists: renamed to {self.root}.replaced-N first)'
                                                  if os.path.exists(self.root) else ''),
                f'  copies of {", ".join(os.path.join(self.tree, s) for s in STAGED)}; the top-level .py and .json '
                f'files copied; {" and ".join(STAGED_FILES)} copied into the lap\'s own stage3/, every other entry '
                f'of stage3/ linked; every other top-level entry but build/ linked', '',
                f'lap 1, cwd {self.cwd}, PYTHONPATH {E.PYTHONPATH}, logs in {os.path.join(lap, "logs")}:']
        out += [f'  {i:2d}. {s.name}: {s.shown()}' for i, s in enumerate(lap_steps(lap, self.workers), 1)]
        out += ['', f'the rule: {KEY_RULE}', f'the stop: {STOP_RULE}; at most {self.laps} laps, lap N staged from '
                                                      'lap N-1', '',
                f'the gate, in {self.tree}, only when a lap lowers the key: the state still the start\'s; the six '
                f'TEXTS, {READABLE} and the new seeds copied back (the tree\'s files saved in '
                f'{os.path.join(self.root, "backup")}, restored when a step fails, the new files of {QR}/ removed '
                f'and the chain build remade by its step 1); then:']
        out += [f'  {i}. {s.name}: {s.shown()}' for i, s in enumerate(gate_steps(self.tree), 1)]
        out += ['', f'the record: {os.path.join(self.root, "converge.json")} and converge.prov.json']
        return '\n'.join(out)


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--laps', type=int, default=4, metavar='N', help='at most N laps, default %(default)s (the '
                                                                    'all-out run of 2026-11-08 took four)')
    p.add_argument('--dry-run', action='store_true', help='print the plan of one lap and the state key; run and '
                                                          'write nothing')
    p.add_argument('--workers', type=int, default=8, metavar='N', help='the searches\' workers, default '
                                                                       '%(default)s (the all-out run\'s)')
    p.add_argument('--root', metavar='DIR', default=P.CONVERGE, help='the staging root, default %(default)s')
    return p


def main(argv: list | None = None) -> int:
    a = cli.parse(flags(), argv)
    if a.laps < 1 or a.workers < 1:
        sys.exit('converge.py: --laps and --workers take a positive number')
    d = Driver(root=a.root, laps=a.laps, workers=a.workers)
    if a.dry_run:
        print(d.plan())
        return 0
    return d.converge()


if __name__ == '__main__':
    sys.exit(main())
