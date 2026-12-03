"""make_d_ata.py -- the tree that d.ata packs (pack_d.py), from a commit of the
public release repository (paper-store-rel), with the prose stripped.

d.ata is the part of the release a finder needs to run holo3's receiver and
the analyzer on the printed release: the owner's rulings of 2026-10-30 (only
what decodes c2-cmy8; gen and characterize out, the analyzer in) and
2026-11-01 (no tests; every readme and non-code text out except LICENSE and
the dedicated stage-4 readme; no pyproject; no confetti3.py, a stage-4
driver of our own instead; the Python without its docstrings and comments
as the default form).  The RULE, over `git ls-tree -r COMMIT` of the
release repository:

  src/holo/__init__.py
  src/holo/receiver/**        except src/holo/receiver/tests/** and
                              src/holo/receiver/docs/**  (lib/ldpc_data's
                              six tables come with it, in the eight-key
                              form below)
  analyzer/**/*.py            the analyzer light (the owner, 2026-11-30): the
                              files the commands ladder, export-facts,
                              union-base, close and merge-facts need, their
                              modules analyzer/commands/* and what those
                              import at any depth, read off the commit's
                              blobs by analyzer/subset.py's closure();
                              --analyzer-commands names other commands, or
                              'all': every .py but analyzer/tests/** and
                              analyzer/sweeps/** (standalone measurements),
                              on a commit without analyzer/commands/ the
                              top level and planeview, as d.ata-2026-11-02
  requirements.txt, LICENSE

plus, at the tree's root, two files from THIS directory, which the release
repository does not hold: stage-4-readme.md (its wording is the owner's) and
stage-4-driver.py (sets up the environment and runs the receiver; it may use
imports).  This script writes neither; it refuses to build while one is
missing.

THE TABLES (rule d.ata-2026-11-02).  The six LDPC tables, pack_d.REGENERATED,
are written in the eight-key form d.py regenerates: the commit's blob parsed
with json (n_bits 4096 and z 64 asserted), then pack_d.eight(), the one
formatter (d_template.py's ldpc() format string, the eight keys the
receiver's loader reads).  So the tree is the finder's folder: what d.py
unpacks and emits equals it byte for byte, and pack_d.py leaves the six out
of the stream and covers them with d.ata's one CRC-32.

THE STRIP.  Every .py file from the commit loses its comments and its
docstrings (the two bootstrap files go in as written), by token position, so every other byte stays as it is and no line moves: a comment
is cut out of its line, a docstring (a string that is a statement of its
own) is cut and its lines left blank, or replaced by `pass` where it was
the block's only statement.  Nothing else is a comment or a docstring:
strings in expressions, help texts and messages stay.  The check that this
is the same program: the stripped file's syntax tree equals the original's
with its docstring nodes removed (`pass` where a body emptied), node for
node.  --keep-prose leaves the .py files as the commit has
them (the six tables still in the eight-key form); it measures the strip,
nothing packs it.

The bytes come from the commit's blobs (git cat-file), never from a working
copy; symbolic links and submodules are refused.  Writes, into OUT (default
bootstrap/build/stage4/):
  tree/             the tree, real directories, 0755 where the commit says so
  d.ata.files       the paths, one per line: the commit's in path order, then
                    the two bootstrap files (d.ata itself is the PACKED tree:
                    pack_d.py)
  MANIFEST.sha256   `<sha256>  <path>` of every file AS WRITTEN
  SOURCES.sha256    the same for the commit's blobs (what was stripped from)
  d.ata.json        repository, commit, rule, the analyzer's commands (the
                    list, or 'all'), counts, bytes before the strip
                    (bytes_from_commit: the commit's blobs; bootstrap_bytes:
                    the readme and the driver), after it (bytes_written),
                    prose_bytes_removed (the byte difference of the strip,
                    the blanks it leaves included), which bootstrap files
                    are in, the manifest's sha256
A run that finds a MANIFEST.sha256 from an earlier run in OUT asserts the new
one is byte-identical and prints the difference if not; --fresh removes that
MANIFEST.sha256 first (a deliberate rebuild); --twice builds twice and
asserts the same.

  env/bin/python bootstrap/stage4/make_d_ata.py \
      [--repo DIR] [--commit SHA] [--out DIR] [--analyzer-commands LIST]
      [--keep-prose] [--fresh] [--twice]

The repository and the commit (since 2026-12-02): without --repo and
--commit, the release bootstrap/release.py reads from git when the run
starts, its repository (this checkout when its HEAD reaches an annotated
tag release-N-export, else ~/src/paper-store-rel when its HEAD does) and
the commit that tag names; --repo DIR reads the release commit from DIR (as before, and as
export_tag.py's --repo, so the stage-4 headers, which sheets_d.py takes
from the release, name the commit cut); --commit SHA overrides the commit.  REPO and COMMIT, module constants
read from release.json from 2026-11-08 to 2026-12-02, are resolved on first
use since then, so importing this module needs no release repository.
"""
import ast
import difflib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tokenize

import pack_d

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap'))
sys.path.append(ROOT)        # last, for analyzer.subset alone (the build tool, 2026-11-30)
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import release  # noqa: E402  (bootstrap/release.py, 2026-11-08: the release id, from release.json; from git since 2026-12-02)
BOOTSTRAP_FILES = ('stage-4-readme.md', 'stage-4-driver.py')   # from HERE, at d.ata's root
RULE = 'd.ata-2026-11-30'          # the analyzer light; the six tables in the eight-key form since d.ata-2026-11-02
LIGHT = ('ladder', 'export-facts', 'union-base', 'close', 'merge-facts')   # the owner, 2026-11-30


def __getattr__(name):
    """REPO (the release repository's root; ~/src/paper-store-rel from release.json's name 2026-11-08 to
    2026-12-02) and COMMIT (the release commit; release.json's 2026-11-08 to 2026-12-02, spelled here
    before): bootstrap/release.py's REPO_PATH and COMMIT, read from git on first use since 2026-12-02."""
    if name == 'REPO':
        return release.REPO_PATH
    if name == 'COMMIT':
        return release.COMMIT
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--repo', metavar='DIR',
                   help="default the release's repository, read from git when the run starts (bootstrap/release.py)")
    p.add_argument('--commit', metavar='SHA', help="default the release commit, the HEAD of that repository")
    p.add_argument('--out', metavar='DIR', default=os.path.join(ROOT, 'bootstrap', 'build', 'stage4'),
                   help='default %(default)s')
    p.add_argument('--analyzer-commands', metavar='LIST', default=','.join(LIGHT),
                   help="the analyzer's commands, comma-separated, or all; default %(default)s")
    p.add_argument('--keep-prose', action='store_true', help='the .py files as the commit has them')
    p.add_argument('--fresh', action='store_true', help="remove OUT's MANIFEST.sha256 first")
    p.add_argument('--twice', action='store_true', help='build twice and assert the same')
    return p


def analyzer_paths(repo, commit, paths, commands):
    """The commit's analyzer files the rule takes: commands 'all' or a tuple of command names."""
    py = [p for p in paths if p.startswith('analyzer/') and p.endswith('.py')]
    if commands == 'all':
        return {p for p in py if not p.startswith(('analyzer/tests/', 'analyzer/sweeps/'))}
    if not any(p.startswith('analyzer/commands/') for p in py):
        raise SystemExit(f'make_d_ata: {commit[:8]} has no analyzer/commands/ (the command modules came on '
                         f'2026-11-30), so the files of the commands {", ".join(commands)} cannot be told '
                         f'apart; --analyzer-commands all takes the whole analyzer')
    from analyzer.subset import closure
    try:
        return set(closure({p: git(repo, 'cat-file', 'blob', f'{commit}:{p}') for p in py}, commands))
    except ValueError as e:
        raise SystemExit(f'make_d_ata: {commit[:8]}: {e}')


def selected(path, analyzer):
    """The rule, one path at a time; analyzer: analyzer_paths()."""
    if path == 'src/holo/__init__.py':
        return True
    if path.startswith('src/holo/receiver/'):
        return not (path.startswith('src/holo/receiver/tests/') or path.startswith('src/holo/receiver/docs/'))
    if path.startswith('analyzer/'):
        return path in analyzer
    return path in ('requirements.txt', 'LICENSE')


# ----------------------------------------------------------------- the strip

STMT_START = (tokenize.ENCODING, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT)
SKIP = (tokenize.NL, tokenize.COMMENT)


def strip_prose(src):
    """src (bytes) -> (stripped bytes, prose bytes removed).  Comments and
    docstrings cut by token position; lines never move."""
    toks = list(tokenize.tokenize(io.BytesIO(src).readline))
    parts = src.decode('utf-8').split('\n')     # the tokenizer's rows: '\n' only, never form feeds
    lines = [p + '\n' for p in parts[:-1]] + ([parts[-1]] if parts[-1] else [])
    edits = []                                  # (row1, col1, row2, col2, replacement)
    prev = None
    for i, t in enumerate(toks):
        if t.type == tokenize.COMMENT:
            edits.append((t.start[0], t.start[1], t.end[0], t.end[1], ''))
            continue
        if t.type == tokenize.STRING and prev in STMT_START:
            j = i + 1
            while toks[j].type in SKIP:
                j += 1
            if toks[j].type in (tokenize.NEWLINE, tokenize.ENDMARKER):
                k = j + 1
                while k < len(toks) and toks[k].type in SKIP:
                    k += 1
                only = prev == tokenize.INDENT and toks[k].type == tokenize.DEDENT
                edits.append((t.start[0], t.start[1], t.end[0], t.end[1], 'pass' if only else ''))
                prev = t.type
                continue
        if t.type not in SKIP:
            prev = t.type
    for r1, c1, r2, c2, rep in sorted(edits, reverse=True):
        head, tail = lines[r1 - 1][:c1], lines[r2 - 1][c2:]
        line = head + rep + tail
        nl = '\n' if line.endswith('\n') else ''
        body = line[:-1] if nl else line
        lines[r1 - 1] = body.rstrip(' \t') + nl          # no trailing blanks where a comment was
        if not lines[r1 - 1].strip():
            lines[r1 - 1] = nl
        for r in range(r1, r2):
            lines[r] = '\n'
    out = ''.join(lines).encode('utf-8')
    return out, len(src) - len(out)


def _without_docstrings(tree):
    for node in ast.walk(tree):
        body = getattr(node, 'body', None)
        if isinstance(body, list) and body:
            kept = [s for s in body
                    if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, (str, bytes)))]
            node.body = kept or ([] if isinstance(node, ast.Module) else [ast.Pass()])
    return tree


def same_program(original, stripped, name):
    """The stripped source parses to the original's tree without its docstring statements."""
    want = ast.dump(_without_docstrings(ast.parse(original, name)))
    got = ast.dump(ast.parse(stripped, name))
    return want == got


# ----------------------------------------------------------------- the build

def git(repo, *args):
    return subprocess.run(['git', '-C', repo] + list(args), capture_output=True, check=True).stdout


def tracked(repo, commit):
    """(mode, path) of every blob in the commit's tree, sorted by path; links and submodules refused."""
    out = []
    for rec in git(repo, 'ls-tree', '-r', '-z', commit).decode().split('\0'):
        if not rec:
            continue
        meta, path = rec.split('\t', 1)
        mode, kind, _ = meta.split(' ')
        if kind != 'blob' or mode not in ('100644', '100755'):
            raise SystemExit(f'{path}: {kind} {mode} is not a regular file')
        out.append((mode, path))
    return sorted(out, key=lambda t: t[1])


def build(repo, commit, strip, present, out, commands):
    """Write the tree under out/tree/, and d.ata.files, SOURCES.sha256 and
    d.ata.json in out; return (manifest text, record); MANIFEST.sha256 is
    main()'s."""
    listing = tracked(repo, commit)
    analyzer = analyzer_paths(repo, commit, [p for _, p in listing], commands)
    files = [(m, p) for m, p in listing if selected(p, analyzer)]
    tree = os.path.join(out, 'tree')
    if os.path.exists(tree):
        shutil.rmtree(tree)
    manifest, sources, before, boot, after, removed = [], [], 0, 0, 0, 0

    def put(path, data, mode='100644'):
        dst = os.path.join(tree, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'wb') as f:
            f.write(data)
        os.chmod(dst, 0o755 if mode == '100755' else 0o644)
        manifest.append(f'{hashlib.sha256(data).hexdigest()}  {path}')
        return len(data)

    for mode, path in files:
        blob = git(repo, 'cat-file', 'blob', f'{commit}:{path}')
        sources.append(f'{hashlib.sha256(blob).hexdigest()}  {path}')
        before += len(blob)
        data = blob
        if path in pack_d.REGENERATED:
            obj = json.loads(blob)
            assert obj['n_bits'] == 4096 and obj['z'] == 64, path
            data = pack_d.eight(obj)
        elif strip and path.endswith('.py'):
            data, cut = strip_prose(blob)
            compile(data, path, 'exec')
            if not same_program(blob, data, path):
                raise SystemExit(f'{path}: the stripped file is not the same program as the commit\'s')
            removed += cut
        after += put(path, data, mode)
    for name in present:
        data = open(os.path.join(HERE, name), 'rb').read()
        boot += len(data)
        after += put(name, data)
    paths = [p for _, p in files] + list(present)
    mtext = '\n'.join(manifest) + '\n'
    record = {'repo': repo, 'commit': commit, 'rule': RULE,
              'analyzer_commands': commands if commands == 'all' else list(commands), 'prose_stripped': strip,
              'tables_form': 'eight keys', 'tables': list(pack_d.REGENERATED),
              'files': len(paths), 'bytes_from_commit': before, 'bootstrap_bytes': boot, 'bytes_written': after,
              'prose_bytes_removed': removed, 'bootstrap_files': list(present),
              'manifest_sha256': hashlib.sha256(mtext.encode()).hexdigest()}
    with open(os.path.join(out, 'd.ata.files'), 'w') as f:
        f.write('\n'.join(paths) + '\n')
    with open(os.path.join(out, 'SOURCES.sha256'), 'w') as f:
        f.write('\n'.join(sources) + '\n')
    with open(os.path.join(out, 'd.ata.json'), 'w') as f:
        f.write(json.dumps(record, indent=1) + '\n')
    return mtext, record


def main():
    a = cli.parse(flags())
    rel = None if a.repo and a.commit else release.resolve()   # since 2026-12-02: from git; ReleaseError stops
    repo = os.path.abspath(a.repo) if a.repo else rel['path']
    commit = git(repo, 'rev-parse', '--verify', (a.commit or rel['commit']) + '^{commit}').decode().strip()
    out = os.path.abspath(a.out)
    strip = not a.keep_prose
    commands = 'all' if a.analyzer_commands == 'all' else tuple(dict.fromkeys(n for n in a.analyzer_commands.split(',') if n))
    if commands != 'all' and (not commands or any('_' in n for n in commands)):
        raise SystemExit("make_d_ata: --analyzer-commands takes command names as the analyzer spells them "
                         "(ladder,export-facts,...), or all")
    present = [n for n in BOOTSTRAP_FILES if os.path.isfile(os.path.join(HERE, n))]
    missing = [n for n in BOOTSTRAP_FILES if n not in present]
    if missing:
        raise SystemExit(f'not in {HERE}: {", ".join(missing)}; this script does not write them '
                         f'(the readme\'s wording is the owner\'s)')
    os.makedirs(out, exist_ok=True)
    mpath = os.path.join(out, 'MANIFEST.sha256')
    if a.fresh and os.path.exists(mpath):
        os.remove(mpath)
    manifest, record = build(repo, commit, strip, present, out, commands)
    if os.path.exists(mpath):
        old = open(mpath).read()
        if old != manifest:
            sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), manifest.splitlines(True),
                                                       'MANIFEST.sha256 (earlier run)', 'MANIFEST.sha256 (this run)'))
            raise SystemExit('make_d_ata: this run differs from the earlier one in OUT (the diff above); '
                             'MANIFEST.sha256 kept, the rest replaced')
    with open(mpath, 'w') as f:
        f.write(manifest)
    if a.twice:
        second = os.path.join(out, 'second')
        os.makedirs(second, exist_ok=True)
        manifest2, _ = build(repo, commit, strip, present, second, commands)
        assert manifest2 == manifest, 'make_d_ata --twice: the second build differs'
        shutil.rmtree(second)
    print(f"d.ata: {record['files']} files, {record['bytes_written']:,} B written from {record['bytes_from_commit']:,} "
          f"of the commit and {record['bootstrap_bytes']:,} of the bootstrap files "
          f"({record['prose_bytes_removed']:,} B of prose removed), {os.path.basename(repo)} {commit[:8]}, "
          f"the analyzer's commands {a.analyzer_commands}, "
          f"bootstrap files {', '.join(present) or 'none'}" + (f" (missing: {', '.join(missing)})" if missing else '')
          + f", manifest {record['manifest_sha256'][:12]}, in {out}" + (' (built twice, identical)' if a.twice else ''))


if __name__ == '__main__':
    main()
