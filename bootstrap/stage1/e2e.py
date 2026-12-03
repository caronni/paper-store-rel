"""e2e.py -- stage 1 end to end, per case (ruling 43), on the build in
build/stage1/<case>/ (make_typed.py writes it).

A. The R2 pages against the NEW primer: payload = cm2 v2 (typed/cm2_enc.py)
   of the bundle (the Inputs' bundle, stage 3's c.py since 2026-11-06,
   untouched; make_typed.BUNDLE until 2026-11-08) primed with this
   build's b.py at its default tuple, the state x as big-endian bytes;
   r2/gen.py pages (R2-FORMAT v2, 2026-11-06: two pages of residue blocks,
   no header), r2/verify_grid.py, and r2/camera.py renders of both pages
   at nominal blur 0.30 (--preset nominal --blur 0.30 --seed 1), into
   build/stage1/<case>/r2/.  The record takes the sidecars' counts:
   blocks_needed (the worst case over sets of blocks) and
   blocks_needed_formula (the count rule ceil((bits + 128) / 208)), the
   blocks on each page.  gen.py's refusals (gen.gate_payload: exit 3, N - 1
   blocks would pass the reader's guard; 4, empty; 5, more than 300
   blocks) are reported, not padded around: padding would change the
   bundle, and c.py is compared with the bundle.  Since 2026-11-08 the
   record carries the sha256 of the b.py and of the bundle the payload was
   made from (bpy_sha256, bundle_sha256; chain_v2.py pages writes it as
   pages.json), and the run starts with bootstrap/paths.fresh on the case
   folder (build.json's files_sha256 against the files; card 5 of
   PIPELINE-REVIEW-2026-11-08.md).
B. The typing, as bootstrap/loader/e2e_pipe.py does it: a.py written line by
   line into a fresh directory under an editor's convention, run as `PY
   a.py`, the data lines typed at the prompt with injected faults (each
   refused and retyped: the look-alikes 0->O/o, 1->L/l, 1->I/i, V->U/v->u,
   5->S/s, 2->Z/z in the print's case, a letter in the other case, a doubled
   line, a dropped line, a line from far away; accepted: a line with its
   group spaces, one with a trailing space, the last line as the leaf prints
   it).  Runs: pipes on env python (a.py typed LF; bootstrap/env.PY) and the
   first python3 on PATH (shutil.which; /opt/homebrew/bin/python3 on this
   machine; a.py typed CRLF -- the CRLF positive: text mode makes it
   decode), a pty on env python (no final newline); since 2026-11-09 the
   two are found, not spelled, and the record names them ('pythons').  Asserted each time: the self-dump == codes.txt
   (and the codes recomputed here): the listing's lines, then the whole
   file's code numbered after the last line (the owner's ruling of
   2026-11-06), so the prompts start at the line count + 2; the prompts as
   injected (the input loop folds the check into the line's truth since
   2026-11-06: a refused line leaves the prompt where it is, as the if did),
   exit 0 and silence after the last prompt, b.py == the build's b.py, which
   is a.py's slice a[:E], d alone since 2026-11-06, + the reader; the typed
   d (that slice, as typed) decodes typed/kat_v2.json's vectors (the long
   tuple passed as o).
C. The chain: after each pipe run, in the same directory, one `PY b.py` (the
   reader, stage 2) fed the pages' renders in order, then an empty line:
   exit 0, empty stderr; the reader closed (2026-11-06, the residue
   reader: its progress line is '15@ 613', the bullseyes found and the
   blocks held, with no total; it stops reading at the frame that closes
   it): its last progress line holds at least the count rule's N (the
   sidecar's blocks_needed_formula; no set of fewer blocks can pass the
   guard) and c.py is written; c.py == b.py[:S2] + the bundle byte for
   byte (b.py writes c.py with its own definitions in front, card 5.3 of
   bootstrap/STAGE3-REVAMP-2026-11-03.md, 2026-11-03); the progress lines
   are kept.  Then one `PY b.py` on each later page alone, the same checks
   (the reader stops at the frame that closes it, and a v2 page closes
   alone, so the run on all pages reads the first only).  THE NEGATIVE
   (b.py re-saved with CRLF line ends must write a c.py that does not
   compile) was retired 2026-11-04 by the owner's ruling, quoted from STAGE3-REVAMP-2026-11-03.md (the third round's
   record): "On b.py re-saved by an editor afterwards: 'not our problem to
   solve.' Ruled: neither the decoder nor b.py guards against it; the
   negative leaves stage1/e2e.py's gate when the chain's end-to-end is next
   touched".  It is not run and not gated; nothing about a re-saved b.py
   still holds that could be asserted (Python runs a CRLF b.py, which reads
   the frames and decodes against the wrong primer).
Output: build/stage1/<case>/e2e.json, e2e.txt.
Usage: python e2e.py [--case lower|upper ...] [--no-pages] [--build DIR] [--bundle PATH]  (default both
cases; --build: the build make_typed.py --build wrote, in place of build/stage1/; --bundle, 2026-11-08:
the R2 content the build was made with, in place of stage3/c.py)
Since 2026-11-08 (card 16 of PIPELINE-REVIEW-2026-11-08.md) run() and pages()
take the build directory and the bundle from a stage1/inputs.Inputs passed
to them (chain_v2.py passes its own), not from make_typed's module globals.
Since 2026-11-09 the flags are read by bootstrap/cli.py (card 1 of
PIPELINE-REVIEW-2026-11-08.md's pattern): an unknown flag exits 2,
--help exits 0 and writes nothing, before any work.
"""
import hashlib
import json
import os
import pty
import re
import select
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import template as T  # noqa: E402
import make_typed as M  # noqa: E402  (puts bootstrap/ on sys.path)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: fresh, the chain build's check)
import inputs as I  # noqa: E402  (stage1/inputs.py, 2026-11-08: the Inputs, card 16)
import cli  # noqa: E402  (bootstrap/cli.py, on the path through make_typed: --help writes nothing, 2026-11-09)
import env  # noqa: E402  (bootstrap/env.py: PY, the venv interpreter; 2026-11-09)

# the two interpreters (since 2026-11-09 found, spelled as literals before: env/bin/python of this
# checkout and /opt/homebrew/bin/python3): bootstrap/env.PY, and the first python3 on PATH
PYS = [env.PY, shutil.which('python3')]
EDITORS = {'LF': lambda ls: '\n'.join(ls) + '\n',
           'CRLF': lambda ls: '\r\n'.join(ls) + '\r\n',
           'no final newline': lambda ls: '\n'.join(ls)}
CHECK = 4
PROGRESS = re.compile(r'([^:]*): (?:([^:]*), )?(\d+) blocks(?: accepted)?, chunks (\d+) / (\S+) '
                      r'(?:- )?(done|more frames needed|more)\s*$')
# The typed reader from ruling 56 on (amended 2026-10-22): '9@ 500/557'
# after its prompt -- the seeds found, '@', chunks held / the header's total
# ('?' before a header) -- no name, no blocks count, no flag; 'cannot read'
# alone for a file that fails to load.  The older wordings still parse.
PROGRESS56 = re.compile(r'(?:^|\s)(\d+)@ (\d+)/(\S+)\s*$')
# The residue reader (R2-FORMAT v2, 2026-11-06): '15@ 613' -- the seeds
# found, '@', the distinct blocks held -- and no total: the reader closes by
# the residue rule, not at a count it prints.
PROGRESS_V2 = re.compile(r'(?:^|\s)(\d+)@ (\d+)\s*$')
CANNOT56 = re.compile(r'(?:^|\s)cannot read\s*$')
TWINS = {'lower': (('0', 'o'), ('1', 'l'), ('1', 'i'), ('v', 'u'), ('5', 's'), ('2', 'z')),
         'upper': (('0', 'O'), ('1', 'L'), ('1', 'I'), ('V', 'U'), ('5', 'S'), ('2', 'Z'))}


def progress_lines(stdout: str, frames: list[str], need: int | None = None) -> list[list]:
    """Per frame [name, note, blocks, held, total, flag] from a reader's
    stdout, every wording.  The older lines name the frame and carry the
    blocks and the flag.  The 9@ line (ruling 56) names no frame -- it is
    the frame typed in its turn -- and has no blocks (None) and no flag:
    'done' when held == total (the reader's own done signal is its exit with
    the output written), 'more' otherwise; 'cannot read' alone keeps the
    session's held and total.  The v2 line '15@ 613' has no total: total is
    `need` (the caller's, from the sidecar) and the flag 'held' (whether the
    reader closed is read from its output, not from the line)."""
    per = []
    for ln in stdout.split('\n'):
        m = PROGRESS.search(ln)
        if m:
            per.append([m[1].strip(), m[2] or '', int(m[3]), int(m[4]),
                        int(m[5]) if m[5].isdigit() else m[5], m[6]])
            continue
        m2 = PROGRESS_V2.search(ln)
        if m2:
            name = frames[len(per)] if len(per) < len(frames) else '?'
            per.append([name, m2[1] + '@', None, int(m2[2]), need if need is not None else '?', 'held'])
            continue
        m, c = PROGRESS56.search(ln), CANNOT56.search(ln)
        if m or c:
            name = frames[len(per)] if len(per) < len(frames) else '?'
            if m:
                held, tot = int(m[2]), int(m[3]) if m[3].isdigit() else m[3]
                per.append([name, m[1] + '@', None, held, tot, 'done' if held == tot else 'more'])
            else:
                held, tot = (per[-1][3], per[-1][4]) if per else (0, '?')
                per.append([name, 'cannot read', None, held, tot, 'more'])
    return per


def code(n, t, alpha):
    """The ruled check, retyped: n = (n + ord(c)) * 1000003 mod 2**20."""
    for c in t:
        n = (n + ord(c)) * 1000003 % 2**20
    return alpha[n >> 15] + alpha[n >> 10 & 31] + alpha[n >> 5 & 31] + alpha[n & 31]


# ---- A. the pages ---------------------------------------------------------------
def pages(case, b, inp):
    import gen
    d = os.path.join(inp.build, case, 'r2')
    os.makedirs(d, exist_ok=True)
    bundle = open(inp.bundle, 'rb').read()
    bpy = open(os.path.join(inp.build, case, 'b.py'), 'rb').read()
    shas = dict(bpy_sha256=hashlib.sha256(bpy).hexdigest(), bundle_sha256=hashlib.sha256(bundle).hexdigest())
    z = M.cm2_enc.encode(bundle, bpy, tuple(b['orders']))
    open(os.path.join(d, 'payload.bin'), 'wb').write(z)
    t0 = time.time()
    p = subprocess.run([M.PY, os.path.join(ROOT, 'r2', 'gen.py'), 'pages', 'payload.bin', 'page'],
                       cwd=d, capture_output=True, text=True)
    gen_s = round(time.time() - t0, 2)
    rec = dict(payload_bytes=len(z), payload_bits=int.from_bytes(z, 'big').bit_length(),
               pages=gen.n_pages(len(z)),
               capacity_bytes=gen.geometry()['capacity_bytes'] * gen.n_pages(len(z)),
               blocks_by_length=gen.n_blocks_for_length(len(z)), gen_rc=p.returncode, gen_s=gen_s, **shas)
    if p.returncode:
        rec['gen_stderr'] = p.stderr.strip()[-300:]
        return rec, []
    grids = [f'page_p{q}.grid.txt' for q in range(rec['pages'])]
    t0 = time.time()
    v = subprocess.run([M.PY, os.path.join(ROOT, 'r2', 'verify_grid.py')] + grids
                       + ['--payload', 'payload.bin', '--pbm'], cwd=d, capture_output=True, text=True)
    rec['verify_s'] = round(time.time() - t0, 2)
    rec['verify_grid'] = v.stdout.strip().split('\n')[-1]
    rec['verify_rc'] = v.returncode
    frames, rec['render_s'] = [], []
    for q in range(rec['pages']):
        f = f'page_p{q}.nominal-b030.pgm'
        t0 = time.time()
        r = subprocess.run([M.PY, os.path.join(ROOT, 'r2', 'camera.py'), f'page_p{q}.pbm', f,
                            '--sidecar', f'page_p{q}.json', '--preset', 'nominal', '--blur',
                            '0.30', '--seed', '1'], cwd=d, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-1000:]
        rec['render_s'].append(round(time.time() - t0, 2))
        frames.append(os.path.join(d, f))
    sides = [json.load(open(os.path.join(d, f'page_p{q}.json'))) for q in range(rec['pages'])]
    assert all(s['format'] == sides[0]['format'] and s['data_sha256'] == sides[0]['data_sha256']
               for s in sides), 'the sidecars disagree'
    rec['format'] = sides[0]['format']
    rec['blocks_needed'] = sides[0]['blocks_needed']
    rec['blocks_needed_formula'] = sides[0]['blocks_needed_formula']
    rec['blocks_on_page'] = [s['blocks_on_page'] for s in sides]
    rec['offsets_on_page'] = [[s['offsets']['page_first'], s['offsets']['page_last']] for s in sides]
    rec['headroom_bytes'] = rec['capacity_bytes'] - len(z)
    return rec, frames


# ---- B. the typing -----------------------------------------------------------------
def sub1(t, x, y):
    i = t[:-CHECK].index(x)
    return t[:i] + y + t[i + 1:]


def grouped(t):
    p = t[:-CHECK]
    return ' '.join(p[i:i + 5] for i in range(0, len(p), 5)) + ' ' + t[-CHECK:]


def as_printed(t):
    return grouped(t)[:-CHECK - 1].ljust(71) + '  ' + t[-CHECK:]


def finder_stream(data, first, case):
    """e2e_pipe's injected faults, numbered from the first data line."""
    used, plan = set(), {}
    C = len(data)

    def pick(pred):
        for i, t in enumerate(data):
            if i not in used and 1 < i < C - 2 and pred(t):
                used.add(i)
                return i
        raise LookupError

    for x, y in TWINS[case]:
        plan[pick(lambda t: x in t[:-CHECK])] = ('refused-twin/typo', x, y)
    i_cap = pick(lambda t: any(c.isalpha() for c in t[:-CHECK]))
    c0 = next(c for c in data[i_cap][:-CHECK] if c.isalpha())
    plan[i_cap] = ('refused-other-case', c0, c0.swapcase())
    plan[pick(lambda t: True)] = ('doubled',)
    plan[pick(lambda t: True)] = ('dropped',)
    plan[pick(lambda t: True)] = ('wrong-position',)
    plan[pick(lambda t: True)] = ('accepted-grouped',)
    plan[pick(lambda t: True)] = ('accepted-trailing-space',)
    plan[C - 1] = ('accepted-as-printed-last',)
    out, prompts, log = [], [], []
    for i, t in enumerate(data):
        n = first + i
        p = plan.get(i, ('plain',))
        if p[0].startswith('refused-'):
            out += [sub1(t, p[1], p[2]), t]
            prompts += [n, n]
        elif p[0] == 'dropped':
            out += [data[i + 1], t]
            prompts += [n, n]
        elif p[0] == 'wrong-position':
            out += [data[(i + C // 2) % C], t]
            prompts += [n, n]
        elif p[0] == 'accepted-grouped':
            out.append(grouped(t))
            prompts.append(n)
        elif p[0] == 'accepted-trailing-space':
            out.append(t + ' ')
            prompts.append(n)
        elif p[0] == 'accepted-as-printed-last':
            out.append(as_printed(t))
            prompts.append(n)
        else:
            out.append(t)
            prompts.append(n)
        if p[0] == 'doubled':
            out.append(t)
            prompts.append(n + 1)
        if p[0] != 'plain':
            log.append((n,) + p)
    return out, prompts, log


class Pipe:
    def __init__(self, argv, cwd):
        self.p = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.buf, self.err = bytearray(), bytearray()
        self.lock = threading.Lock()
        self.threads = [threading.Thread(target=self._pump, args=(f, b), daemon=True)
                        for f, b in ((self.p.stdout, self.buf), (self.p.stderr, self.err))]
        for th in self.threads:
            th.start()

    def _pump(self, f, b):
        fd = f.fileno()
        while True:
            d = os.read(fd, 65536)
            if not d:
                return
            with self.lock:
                b.extend(d)

    def size(self):
        with self.lock:
            return len(self.buf)

    def settle(self, mark, timeout=60.0, quiet=0.05):
        t0 = time.time()
        while self.size() <= mark:
            if time.time() - t0 > timeout or self.p.poll() is not None:
                return
            time.sleep(0.002)
        last, t1 = self.size(), time.time()
        while time.time() - t1 < quiet:
            time.sleep(0.005)
            if self.size() != last:
                last, t1 = self.size(), time.time()

    def type(self, line):
        self.p.stdin.write(line.encode() + b'\n')
        self.p.stdin.flush()


def kat_check(py, work, alines, letters):
    """The typed a.py's d (its slice a[:E], from line 1 to the first
    unindented line after it, as make_typed's audit cuts it: d alone since
    2026-11-06, when k and the alphabet line came before it in the slice)
    decodes typed/kat_v2.json (long tuple)."""
    defs = '\n'.join(alines)[:M.slice_end(alines)]
    nv = len(json.load(open(M.KATS))['vectors'])
    open(os.path.join(work, 'kat.py'), 'w').write(
        defs + 'import json\n'
        f"w=json.load(open({M.KATS!r}))['vectors']\n"
        f"print(sum({letters['Dec']}(int(x['x'],16),bytes.fromhex(x['primer']),"
        f"{str(T.LONG_TUPLE).replace(' ', '')})==bytes.fromhex(x['data'])for x in w),len(w))\n")
    p = subprocess.run([py, 'kat.py'], capture_output=True, text=True, cwd=work, timeout=600)
    os.remove(os.path.join(work, 'kat.py'))
    return p.returncode == 0 and p.stdout.split() == [str(nv), str(nv)], nv


def read_once(py, work, frames, need):
    """One `PY b.py` in the work directory (no c.py before it), the frames
    typed in turn, then an empty line.  -> (process, per-frame lines, c.py
    or None, wall s)."""
    cpy = os.path.join(work, 'c.py')
    if os.path.exists(cpy):
        os.remove(cpy)
    t0 = time.time()
    p = subprocess.run([py, 'b.py'], input=''.join(f + '\n' for f in frames) + '\n',
                       capture_output=True, text=True, cwd=work, timeout=3600)
    wall = time.time() - t0
    per = [[os.path.basename(x[0])] + x[1:] for x in progress_lines(p.stdout, frames, need[0])]
    return p, per, open(cpy, 'rb').read() if os.path.exists(cpy) else None, wall


def read_pages(py, work, frames, bundle, s2, need):
    """C. `PY b.py` in the work directory: once on every page's render typed
    in turn, then (R2-FORMAT v2, 2026-11-06: the reader stops at the frame
    that closes it, and the first page closes alone, so the later pages are
    never read in that run) once on each later page alone.
    need = (the sidecar's blocks_needed, its blocks_needed_formula)."""
    bpy = open(os.path.join(work, 'b.py'), 'rb').read()
    runs = [('fed %d page(s) in one run' % len(frames), frames)] + [
        (f'fed {os.path.basename(f)} alone', [f]) for f in frames[1:]]
    res, info = {}, []
    for what, fr in runs:
        p, per, got, wall = read_once(py, work, fr, need)
        held = per[-1][3] if per else 0
        res[f'PY b.py {what}: exit 0, empty stderr'] = p.returncode == 0 and not p.stderr.strip()
        res[f'PY b.py {what}: the reader closed (c.py written, the last progress line holds '
            f'{held} >= {need[1]} blocks, the count rule; the sidecar: {need[0]} needed)'] = (
            got is not None and bool(per) and per[-1][1] != 'cannot read' and held >= need[1])
        res[f'PY b.py {what}: c.py == b.py[:{s2}] + the bundle ({s2} + {len(bundle)} B)'] = (
            got == bpy[:s2] + bundle)
        info.append(dict(what=what, per_frame=per, frames_fed=len(fr), frames_read=len(per),
                         blocks=None if any(x[2] is None for x in per) else sum(x[2] for x in per),
                         held=held, need=need[0], need_formula=need[1], wall_s=round(wall, 1)))
    return res, info


def run_pipe(py, editor, alines, lines, prompts, codes, want_bpy, letters, frames, bundle, s2, tmp,
             need=(None, 0)):
    work = tempfile.mkdtemp(prefix='s1-e2e-', dir=tmp)
    open(os.path.join(work, 'a.py'), 'wb').write(EDITORS[editor](alines).encode())
    nd = len(alines) + 1                    # the listing's entries and the whole file's
    ch = Pipe([py, 'a.py'], work)
    ch.settle(0)
    head = bytes(ch.buf).decode()
    dump, seen = head.split('\n')[:nd], ['\n'.join(head.split('\n')[nd:])]
    for i, t in enumerate(lines):
        mark = ch.size()
        ch.type(t)
        if i < len(lines) - 1:
            ch.settle(mark)
            seen.append(bytes(ch.buf[mark:]).decode())
    ch.p.stdin.close()
    rc = ch.p.wait(timeout=3600)
    for th in ch.threads:
        th.join()
    tail = bytes(ch.buf[mark:]).decode()
    bp = os.path.join(work, 'b.py')
    got = open(bp, 'rb').read() if os.path.exists(bp) else None
    res = {
        'self-dump == codes.txt (the whole file\'s code last)': dump == codes[:nd],
        'prompts as injected': seen == [f'[{n}]' for n in prompts],
        'exit 0, silent after the last prompt, empty stderr': rc == 0 and tail == '' and not ch.err,
        "b.py == the build's b.py": got == want_bpy,
    }
    ok, nv = kat_check(py, work, alines, letters)
    res[f"the typed d decodes the {nv} KAT vectors (long tuple as o)"] = ok
    info = dict(interpreter=py, editor=editor, lines_typed=len(lines), prompts=len(seen),
                refused=len(seen) - len(set(seen)))
    if frames and got is not None:
        more, rinfo = read_pages(py, work, frames, bundle, s2, need)
        res.update(more)
        info['read'] = rinfo
    info['checks'] = res
    if all(res.values()):
        shutil.rmtree(work)
    else:
        info['work_kept'] = work
        info['stderr'] = bytes(ch.err).decode()[-2000:]
    return all(res.values()), info


def drain(fd, quiet, limit):
    buf, t_last, t0 = b'', time.time(), time.time()
    while time.time() - t0 < limit:
        r, _, _ = select.select([fd], [], [], 0.02)
        if r:
            try:
                d = os.read(fd, 65536)
            except OSError:
                break
            if not d:
                break
            buf += d
            t_last = time.time()
        elif buf and time.time() - t_last > quiet:
            break
    return buf


def run_pty(py, editor, alines, lines, prompts, codes, want_bpy, tmp):
    work = tempfile.mkdtemp(prefix='s1-e2e-pty-', dir=tmp)
    open(os.path.join(work, 'a.py'), 'wb').write(EDITORS[editor](alines).encode())
    nd = len(alines) + 1                    # the listing's entries and the whole file's
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(work)
        os.execve(py, [py, 'a.py'], {'PATH': '/usr/bin:/bin', 'HOME': work,
                                     'TERM': 'xterm-256color'})
    out = drain(fd, 0.3, 30)
    for t in lines:
        os.write(fd, t.encode() + b'\r')
        out += drain(fd, 0.1, 30)
    t0, status = time.time(), None
    while time.time() - t0 < 1800:
        out += drain(fd, 0.5, 2)
        got, st = os.waitpid(pid, os.WNOHANG)
        if got:
            status = st
            break
    else:
        os.kill(pid, 9)
        os.waitpid(pid, 0)
    try:
        out += drain(fd, 0.2, 2)
    except OSError:
        pass
    os.close(fd)
    txt = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', out.decode('utf-8', 'replace')).replace('\r', '')
    tl = txt.split('\n')
    want = [f'[{p}]{t}' for p, t in zip(prompts, lines)]
    bp = os.path.join(work, 'b.py')
    res = {
        'self-dump == codes.txt (the whole file\'s code last)': tl[:nd] == codes[:nd],
        'each line reads [n]<typed>': tl[nd:nd + len(want)] == want,
        'exit 0, nothing on the screen after the last line':
            status is not None and os.waitstatus_to_exitcode(status) == 0 and
            tl[nd + len(want):] == [''],
        "b.py == the build's b.py": os.path.exists(bp) and open(bp, 'rb').read() == want_bpy,
    }
    info = dict(interpreter=py, editor=editor, tty=True, checks=res)
    if all(res.values()):
        shutil.rmtree(work)
    else:
        info['work_kept'] = work
        info['screen_tail'] = tl[-20:]
    return all(res.values()), info


def run(case, inp, with_pages=True):
    d = os.path.join(inp.build, case)
    b = P.fresh(d)                             # build.json, its files checked (2026-11-08)
    alpha = T.ALPHABETS[case]
    alines = open(os.path.join(d, 'a.py')).read().strip().split('\n')
    data = open(os.path.join(d, 'data.txt')).read().split('\n')[:-1]
    codes = open(os.path.join(d, 'codes.txt')).read().split('\n')
    want_bpy = open(os.path.join(d, 'b.py'), 'rb').read()
    bundle = open(inp.bundle, 'rb').read()
    letters = b['letters']
    nl = len(alines)
    whole = '\n'.join(alines)                  # what a.py reads: the file, stripped
    E = M.slice_end(alines)
    rec = dict(case=case, codes_recomputed=codes[:nl + 1] == [
        f'{i} {code(i, t, alpha)}' for i, t in enumerate(alines, 1)] + [
        f'{nl + 1} {code(nl + 1, whole, alpha)}'],
        first_is_lines_plus_2=b['first_data_line'] == nl + 2,
        bpy_is_slice_and_reader=b['slice'] == [0, E] and alines[0].startswith('def d(') and
        want_bpy[:E] == whole[:E].encode() and len(want_bpy) == E + b['N'])
    frames, need = [], (None, 0)
    if with_pages:
        rec['pages'], frames = pages(case, b, inp)
        need = (rec['pages'].get('blocks_needed'), rec['pages'].get('blocks_needed_formula', 0))
    first = b['first_data_line']
    lines, prompts, log = finder_stream(data, first, case)
    rec['injected'] = log
    if not PYS[1]:
        raise SystemExit('e2e.py: no python3 on PATH for the CRLF run (shutil.which)')
    rec['pythons'] = dict(zip(('LF', 'CRLF', 'pty'), (PYS[0], PYS[1], PYS[0])))   # since 2026-11-09
    tmp = os.path.join(d, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    runs = []
    for py, editor in zip(PYS, ('LF', 'CRLF')):
        runs.append(run_pipe(py, editor, alines, lines, prompts, codes, want_bpy, letters,
                             frames, bundle, b['s2'], tmp, need))
    runs.append(run_pty(PYS[0], 'no final newline', alines, lines, prompts, codes, want_bpy, tmp))
    rec['runs'] = [r[1] for r in runs]
    rec['all_pass'] = (rec['codes_recomputed'] and rec['first_is_lines_plus_2'] and
                       rec['bpy_is_slice_and_reader'] and all(r[0] for r in runs)) and (
        not with_pages or (rec['pages'].get('gen_rc') == 0 and rec['pages'].get('verify_rc') == 0))
    shutil.rmtree(tmp, ignore_errors=True)
    json.dump(rec, open(os.path.join(d, 'e2e.json'), 'w'), indent=1)
    out = [f'== stage 1 e2e, case {case}: {"ALL PASS" if rec["all_pass"] else "SOME FAILED"}',
           f'   codes.txt == the check recomputed here (the whole file\'s code last): '
           f'{rec["codes_recomputed"]}',
           f'   the data start at the listing\'s lines + 2: {rec["first_is_lines_plus_2"]}',
           f'   b.py == a.py[:E] (d alone) + the reader: {rec["bpy_is_slice_and_reader"]}']
    if with_pages:
        pg = rec['pages']
        out.append(f"   pages: payload {pg['payload_bytes']} B ({pg['payload_bits']} bits), "
                   f"{pg['pages']} pages, headroom {pg.get('headroom_bytes')} B, blocks needed "
                   f"{pg.get('blocks_needed')} (count rule {pg.get('blocks_needed_formula')}), on the "
                   f"pages {pg.get('blocks_on_page')}, gen exit {pg['gen_rc']}, verify_grid: "
                   f"{pg.get('verify_grid')}" + (f", gen: {pg['gen_stderr']}" if 'gen_stderr' in pg else ''))
        out.append(f"   walls: gen.py {pg.get('gen_s')} s, verify_grid {pg.get('verify_s')} s, the "
                   f"nominal-b030 render per page {pg.get('render_s')} s")
    out += [f'   injected {x}' for x in log]
    for r in rec['runs']:
        out.append(f"== {'pty' if r.get('tty') else 'pipe'} {r['interpreter']} (a.py typed "
                   f"{r['editor']})" + (f": {r['lines_typed']} lines typed, {r['prompts']} prompts, "
                                         f"refused {r['refused']}" if 'prompts' in r else ''))
        if 'read' in r:
            for rr in r['read']:
                out.append(f"   b.py {rr['what']}: read {rr['frames_read']} of {rr['frames_fed']} "
                           f"frame(s) in {rr['wall_s']} s")
                for f in rr['per_frame']:
                    out.append(f'     read {f[0]}: {f[1]}, {f[2]} blocks accepted, chunks {f[3]} / '
                               f'{f[4]} {f[5]}' if f[2] is not None else
                               f'     read {f[0]}: {f[1]} {f[3]} blocks held (need {f[4]})'
                               if f[5] == 'held' else                   # the v2 line, 2026-11-06
                               f'     read {f[0]}: {f[1]} {f[3]}/{f[4]}')   # the 9@ line (ruling 56)
        for k, v in r['checks'].items():
            out.append(f"   {'PASS' if v else 'FAIL'} {k}")
        if 'work_kept' in r:
            out.append(f"   work dir kept: {r['work_kept']}")
    open(os.path.join(d, 'e2e.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out), flush=True)
    return rec['all_pass']


def flags():
    """The flags as the hand-read argv took them until 2026-11-09 (card 1's pattern since)."""
    p = cli.parser(__doc__)
    p.add_argument('--case', action='append', choices=('lower', 'upper'),
                   help='a case, given once or more; default both')
    p.add_argument('--no-pages', action='store_true', help='skip part A, the R2 pages')
    p.add_argument('--build', metavar='DIR', help='the build make_typed.py --build wrote; default build/stage1/')
    p.add_argument('--bundle', metavar='PATH', help='the R2 content the build was made with; default stage3/c.py')
    return p


if __name__ == '__main__':
    a = cli.parse(flags())
    inp = I.Inputs.tree(ROOT, build=os.path.abspath(a.build) if a.build else P.MAKE_TYPED,
                        bundle=os.path.abspath(a.bundle) if a.bundle else None)
    cases = a.case or ['lower', 'upper']
    oks = [run(c, inp, not a.no_pages) for c in cases]
    sys.exit(0 if all(oks) else 1)
