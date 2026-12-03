"""prov.py -- one provenance record format for the bootstrap's builders,
<record>.prov.json beside each build record (2026-11-08, card 12 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, section 4's "one record format";
findings R1, R4 and R5).

Until 2026-11-08 each builder wrote a record of its own shape, and only
stage4.json carried HEAD, the dirty flag and argv; no record had a field for
a hand edit.  Each producer of those records keeps its own file as it was
and also writes, from the same values and after it, a prov record beside
it: the record R.json gets R.prov.json (build.json -> build.prov.json,
make_c.json -> make_c.prov.json; prov_path()).  The producers since
2026-11-08: stage1/make_typed.py (build.json, also under chain_v2.py make),
stage1/chain_v2.py pages (pages.json), stage1/qr/make_qr.py (qr.json),
stage3/make_c.py (make_c.json), stage4/e2e_d.py (stage4.json),
stage4/pack_d.py (pack.json), stage4/sheets_d.py (sheets.json),
stage5/export_tag.py (tag.json), stage5/pack_e.py (pack.json),
stage5/finish_e.py (finish.json), stage5/roundtrip_e.py (rt.json),
stage5/sheets_e.py (sheets.json); since 2026-11-09 stage5/simulate.py
(simulate.json, card 9).  bootstrap/rebuild_v2.py copies the prov
records of everything it consumed into OUT/prov/ (fold()) and writes
MANIFEST.txt's opening paragraph from them.

The record (FORMAT 'bootstrap-prov 1'), its keys in this order:
  format     FORMAT;
  record     {path, sha256}: the record this one stands beside, as it was on
             disk when this one was written (a record rewritten since, by
             any hand or tool, no longer matches: status());
  producer   {path, sha256, argv, command, cwd, env}: the script that wrote
             the record and its sha256; argv, sys.argv as the script saw it
             (stage1/chain_v2.py make sets make_typed.py's); command, the
             process's own command line after the interpreter
             (sys.orig_argv[1:]); cwd; env, the environment that matters:
             python (the version), executable, gs (gs --version, or None),
             pillow (the installed version, or None), and a producer's own
             additions (make_qr.py: segno, zxing-cpp);
  inputs     [{path, sha256, ...}]: each file the producer read, by the
             sha256 it read (a producer passes the value it used; entry()
             hashes the file otherwise); a folder is one entry with kind
             'dir', its file count and the sha256 of its listing
             (dir_sha256); a value that is not one file carries a kind and
             what identifies it ('git' a repository at a commit, 'git-tree'
             a folder by its git tree id, 'primer' bytes made from files,
             'cut' a part of a file by the sha256 of its text: since
             2026-11-08 evening stage4/pack_d.py's {cut: 'Dec'}, the
             template's Dec, which bootstrap/status.py compares);
  git        {head, dirty, dirty_paths}: the worktree of this module at the
             time of writing, by `git status --porcelain` (stage4/e2e_d.py's
             rule); null fields when git cannot say;
  checks     [{name, ok, result}]: the checks the producer ran and what
             they gave;
  hand       [{kind, by, before, after, verified_by}]: hand edits of the
             artifact, before and after as sha256; empty when none (every
             producer of 2026-11-08 writes it empty: a hand edit is
             recorded by whoever makes it, with hand_edit());
  decisions  [{what, rule, choice}]: the choices the producer made, each
             with the rule it applied, or 'judgement' when a person chose.
No time stamp: the same build makes the same prov record, so a rebuild run
twice gives the same MANIFEST.txt.  Paths are relative to the repository
root when they lie inside it, absolute otherwise (shown()).

  write(record, producer, inputs, checks, decisions, hand, env) -> the path
  read(path)       a prov record (or a record's, by its path), checked for
                   the format and the keys; ValueError otherwise
  status(p)        what no longer holds: the record's sha256 and each file
                   input's, against the files now
  fold(items, dest) the prov records of [(name, record path)] copied into
                   dest/NAME.prov.json, and dest/index.json listing each
                   with its state: ok, none (the record has no prov record:
                   written before 2026-11-08, or by a producer outside the
                   list above), stale (the record changed after it),
                   invalid, or absent (no record).
  relocate(d, old, new)  since 2026-11-08 evening: a build made in the
                   folder old, to be renamed to new (rebuild_v2.py's
                   OUT.partial and OUT), its .json and .txt files under d
                   rewritten to name new, and each .prov.json's record and
                   file inputs re-hashed where the rewrite changed them, so
                   that status() on the landed build reads them fresh.

A builder imports this module after putting bootstrap/ on sys.path, as it
does for cli.py.
"""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from importlib import metadata

BOOT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BOOT)
FORMAT = 'bootstrap-prov 1'
SUFFIX = '.prov.json'
KEYS = ('format', 'record', 'producer', 'inputs', 'git', 'checks', 'hand', 'decisions')
HAND_KEYS = ('kind', 'by', 'before', 'after', 'verified_by')
STATES = ('ok', 'none', 'stale', 'invalid', 'absent')


def prov_path(record: str) -> str:
    """R.json -> R.prov.json (a record without .json: R -> R.prov.json)."""
    record = str(record)
    return (record[:-5] if record.endswith('.json') else record) + SUFFIX


def shown(p: str) -> str:
    """p relative to the repository root when it lies inside, else absolute."""
    a = os.path.abspath(str(p))
    r = os.path.relpath(a, ROOT)
    return a if r == '..' or r.startswith('..' + os.sep) else r


def sha256_file(p: str) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def dir_sha256(d: str) -> tuple:
    """(sha256, files, bytes) of the folder d: the sha256 of its listing,
    one line 'SHA256  RELPATH\\n' per file in sorted path order (as
    sha256sum writes it), symbolic links read as the file they name."""
    rows, n = [], 0
    for top, dirs, files in os.walk(d):
        dirs.sort()
        for f in files:
            p = os.path.join(top, f)
            rows.append((os.path.relpath(p, d), sha256_file(p)))
            n += os.path.getsize(p)
    text = ''.join(f'{s}  {r}\n' for r, s in sorted(rows))
    return hashlib.sha256(text.encode()).hexdigest(), len(rows), n


def entry(p: str, sha256: str = None, **more) -> dict:
    """An input: {path, sha256, ...more}; sha256 given is the value the
    producer used, else the file is hashed now (a folder by dir_sha256, a
    missing path gets sha256 None and missing True)."""
    e = {'path': shown(p)}
    if sha256 is not None:
        e['sha256'] = sha256
    elif os.path.isfile(p):
        e['sha256'] = sha256_file(p)
    elif os.path.isdir(p):
        s, n, b = dir_sha256(p)
        e.update(kind='dir', sha256=s, files=n, bytes=b)
    else:
        e.update(sha256=None, missing=True)
    e.update(more)
    return e


def check(name: str, ok, result=None) -> dict:
    """A check the producer ran: ok True, False or None (not run)."""
    return {'name': name, 'ok': None if ok is None else bool(ok), 'result': result}


def decision(what: str, rule: str = 'judgement', choice=None) -> dict:
    """A choice: what was chosen, the rule applied ('judgement' when a person chose), the choice."""
    return {'what': what, 'rule': rule, 'choice': choice}


def hand_edit(kind: str, by: str, before: str, after: str, verified_by: str = None) -> dict:
    """A hand edit of the artifact: before and after as sha256, verified_by the check that passed on it."""
    return {'kind': kind, 'by': by, 'before': before, 'after': after, 'verified_by': verified_by}


def git_state(root: str = ROOT) -> dict:
    """{head, dirty, dirty_paths} of the worktree at root (None where git cannot say)."""
    def g(*a):
        try:
            r = subprocess.run(['git', '--no-optional-locks', '-C', root] + list(a), capture_output=True, text=True)
        except OSError:
            return None
        return r.stdout.strip() if r.returncode == 0 else None
    status = g('status', '--porcelain')
    return {'head': g('rev-parse', 'HEAD'), 'dirty': None if status is None else bool(status),
            'dirty_paths': None if status is None else len(status.splitlines())}


def gs_version():
    """gs --version by bootstrap/gs.py's ghostscript, or None."""
    try:
        sys.path.insert(0, BOOT)
        import gs as GH
        return GH.version() if GH.GS else None
    except Exception:          # no numpy, no gs: the record says None
        return None
    finally:
        if sys.path and sys.path[0] == BOOT:
            del sys.path[0]


def package_version(name: str):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def environment(**extra) -> dict:
    """python, executable, gs, pillow, then extra (a producer's own: make_qr.py's libraries)."""
    return dict({'python': platform.python_version(), 'executable': sys.executable, 'gs': gs_version(),
                 'pillow': package_version('Pillow')}, **extra)


def make(record: str, producer: str, inputs, checks=(), decisions=(), hand=(), env: dict = None,
         argv: list = None) -> dict:
    """The prov record of the record file record (already written) by the
    script producer.  inputs: entries (entry()) or paths."""
    record = str(record)
    ins = [i if isinstance(i, dict) else entry(i) for i in inputs]
    return {'format': FORMAT,
            'record': {'path': shown(record), 'sha256': sha256_file(record)},
            'producer': {'path': shown(producer), 'sha256': sha256_file(producer),
                         'argv': list(sys.argv if argv is None else argv),
                         'command': list(getattr(sys, 'orig_argv', sys.argv)[1:]), 'cwd': shown(os.getcwd()),
                         'env': environment() if env is None else env},
            'inputs': ins, 'git': git_state(), 'checks': list(checks), 'hand': list(hand),
            'decisions': list(decisions)}


def write(record: str, producer: str, inputs, checks=(), decisions=(), hand=(), env: dict = None,
          argv: list = None) -> str:
    """make() written to prov_path(record) (by a rename, so a reader never
    sees half a file) -> its path."""
    rec = make(record, producer, inputs, checks, decisions, hand, env, argv)
    validate(rec)
    p = prov_path(record)
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    os.replace(tmp, p)
    return p


def validate(rec: dict) -> dict:
    """rec, or ValueError when it is not a prov record of FORMAT."""
    if not isinstance(rec, dict) or rec.get('format') != FORMAT:
        raise ValueError(f'not a {FORMAT!r} record: format {rec.get("format") if isinstance(rec, dict) else rec!r}')
    missing = [k for k in KEYS if k not in rec]
    if missing:
        raise ValueError(f'prov record without {", ".join(missing)}')
    for k in ('path', 'sha256'):
        if k not in rec['record']:
            raise ValueError(f'prov record: record has no {k}')
    for k in ('path', 'sha256', 'argv', 'env'):
        if k not in rec['producer']:
            raise ValueError(f'prov record: producer has no {k}')
    if not all(isinstance(i, dict) and 'path' in i for i in rec['inputs']):
        raise ValueError('prov record: an input without a path')
    if not all(isinstance(c, dict) and 'name' in c and 'ok' in c for c in rec['checks']):
        raise ValueError('prov record: a check without name or ok')
    if not all(isinstance(h, dict) and all(k in h for k in HAND_KEYS) for h in rec['hand']):
        raise ValueError('prov record: a hand entry without ' + ', '.join(HAND_KEYS))
    if not all(isinstance(d, dict) and 'rule' in d for d in rec['decisions']):
        raise ValueError('prov record: a decision without a rule')
    return rec


def read(path: str) -> dict:
    """The prov record at path, or the one beside the record at path."""
    path = str(path)
    p = path if path.endswith(SUFFIX) else prov_path(path)
    with open(p) as f:
        return validate(json.load(f))


def resolve(p: str) -> str:
    """A path as shown() spells it, back to an absolute one."""
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def status(p: str) -> list:
    """What the prov record at p (or beside the record at p) says that no
    longer holds: the record's sha256, each file input's sha256 (an entry
    with a kind, a folder, a git tree or a primer, and one without a sha256
    are not re-hashed)."""
    rec = read(p)
    bad = []
    r = resolve(rec['record']['path'])
    if not os.path.isfile(r) or sha256_file(r) != rec['record']['sha256']:
        bad.append(f"the record {rec['record']['path']} is not the one this prov record was written with")
    for i in rec['inputs']:
        q = resolve(i['path'])
        if i.get('kind') or not i.get('sha256'):          # a folder, a git tree, a primer: not one file
            continue
        if not os.path.isfile(q) or sha256_file(q) != i['sha256']:
            bad.append(f"input {i['path']} changed since (sha256 {i['sha256'][:16]})")
    return bad


def fold(items, dest: str) -> list:
    """[(name, record path)] -> rows {name, record, record_sha256, state,
    prov, problems, rec}: each record's prov record copied to
    dest/NAME.prov.json when it is there and valid (state ok, or stale when
    its record changed after it), and dest/index.json written (the rows
    without rec).  dest is emptied first."""
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    rows = []
    for name, record in items:
        row = {'name': name, 'record': shown(record), 'record_sha256': None, 'state': 'absent', 'prov': None,
               'problems': [], 'rec': None}
        if os.path.isfile(record):
            row['record_sha256'] = sha256_file(record)
            pp = prov_path(record)
            if not os.path.isfile(pp):
                row['state'] = 'none'
            else:
                try:
                    rec = read(pp)
                except (ValueError, OSError) as x:
                    row.update(state='invalid', problems=[str(x)])
                else:
                    row['rec'] = rec
                    row['state'] = 'ok' if rec['record']['sha256'] == row['record_sha256'] else 'stale'
                    if row['state'] == 'stale':
                        row['problems'].append('the record changed after its prov record was written')
                    shutil.copyfile(pp, os.path.join(dest, name + SUFFIX))
                    row['prov'] = os.path.relpath(os.path.join(dest, name + SUFFIX), os.path.dirname(dest))
        rows.append(row)
    with open(os.path.join(dest, 'index.json'), 'w') as f:
        f.write(json.dumps([{k: v for k, v in r.items() if k != 'rec'} for r in rows], indent=1) + '\n')
    return rows


def renamed(text: str, old_name: str, new_name: str) -> str:
    """text with the folder name old_name replaced by new_name in every
    spelling of a path that ends in it or runs through it (absolute, from
    the repository root, relative): the name, then no further name
    character (so 'out.partial' is replaced in 'x/out.partial/a' and not in
    'out.partial2')."""
    return re.sub(re.escape(old_name) + r'(?![\w.-])', new_name, text)


def relocate(d: str, old: str, new: str) -> list:
    """The records of a build made in the folder old that is about to be
    renamed to new (old and new in the same parent folder; rebuild_v2.py's
    OUT.partial and OUT, since 2026-11-08 evening), made to name new: every
    .json and .txt file under d (old itself, or a folder in it) that spells
    old's name gets it replaced by new's (renamed(), the whole text: a prov
    record's argv and command too, the logs keep the run's own spelling),
    then each .prov.json under d gets its record's sha256, and the sha256
    of each input that lies under new (by its path now) and is a file or a
    folder this rewrite changed, set to the file's new sha256, but only
    where the recorded value was the file's before the rewrite: a record
    that was already stale stays stale.  The files are read at old meanwhile
    (a path under new is read at the same place under old).  -> the files
    rewritten, relative to d, in sorted order."""
    old, new, d = os.path.abspath(old), os.path.abspath(new), os.path.abspath(d)
    assert os.path.dirname(old) == os.path.dirname(new) and old != new, (old, new)
    on, nn = os.path.basename(old), os.path.basename(new)

    def here(p: str) -> str:
        """A recorded path (under new) -> where the file is now (under old)."""
        a = os.path.abspath(resolve(p))
        if a == new or a.startswith(new + os.sep):
            return old + a[len(new):]
        return a

    files = []
    for top, dirs, names in os.walk(d):
        dirs.sort()
        files += [os.path.join(top, n) for n in sorted(names) if n.endswith(('.json', '.txt'))]
    provs = [p for p in files if p.endswith(SUFFIX)]
    dirs_before = {}                       # a folder input under new -> its listing's sha256 before the rewrite
    for pp in provs:
        try:
            rec = json.load(open(pp))
        except ValueError:
            continue
        for i in rec.get('inputs') or []:
            if i.get('kind') == 'dir':
                q = here(renamed(i.get('path', ''), on, nn))
                if os.path.isdir(q) and q not in dirs_before:
                    dirs_before[q] = dir_sha256(q)[0]
    before, changed = {}, []
    for p in files:
        with open(p, encoding='utf-8') as f:
            text = f.read()
        t = renamed(text, on, nn)
        if t != text:
            before[p] = sha256_file(p)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(t)
            changed.append(p)
    for pp in provs:
        try:
            rec = validate(json.load(open(pp)))
        except ValueError:
            continue
        dirty = False
        r = here(rec['record']['path'])
        if r in before and rec['record']['sha256'] == before[r]:
            rec['record']['sha256'] = sha256_file(r)
            dirty = True
        for i in rec['inputs']:
            q = here(i['path'])
            if q == r or not (q == old or q.startswith(old + os.sep)):
                continue
            if i.get('kind') == 'dir' and q in dirs_before and i.get('sha256') == dirs_before[q]:
                s, n, b = dir_sha256(q)
                if s != i['sha256']:
                    i.update(sha256=s, files=n, bytes=b)
                    dirty = True
            elif not i.get('kind') and q in before and i.get('sha256') == before[q]:
                i['sha256'] = sha256_file(q)
                dirty = True
        if dirty:
            tmp = pp + '.tmp'
            with open(tmp, 'w') as f:
                f.write(json.dumps(rec, indent=1) + '\n')
            os.replace(tmp, pp)
            if pp not in changed:
                changed.append(pp)
    return sorted(os.path.relpath(p, d) for p in changed)
