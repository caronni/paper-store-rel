"""export_tag.py -- stage 5's corpus: the release tag of the public repository
exported into bootstrap/build/stage5/tag/, and its record tag.json beside it
(2026-11-08, card 8 of bootstrap/PIPELINE-REVIEW-2026-11-08.md; until then a
hand step with no record).

  PYTHONPATH=src:. env/bin/python bootstrap/stage5/export_tag.py
      [--repo DIR] [--out DIR] [--check [--record]]

The release is bootstrap/release.json's (bootstrap/release.py): the
repository (release.REPO), the annotated tag (TAG, its object TAG_ID), its
commit (COMMIT) and the commit's tree (TREE_ID); the values are spelled
there and nowhere else.  Since 2026-12-02 release.py reads them from git
when the run starts (this checkout when its HEAD reaches an annotated tag
release-N-export, else the clone below when its HEAD does), and REPO's
default is the repository they were read from; release.json keeps the
repository's name only.  So --check, too, needs the release resolved (it
reads the ids from git, and still no file of a repository).

Export (no --check): OUT (default bootstrap/build/stage5/tag, corpus.TAG) must
not exist.  In REPO (default ~/src/paper-store-rel, the clone
stage4/make_d_ata.py reads) refs/tags/TAG must be TAG_ID, a tag object, on
COMMIT, whose tree is TREE_ID.  Then

    git -C REPO archive --format=tar refs/tags/TAG | tar -x -f - -C OUT.partial

writes the tag's tree: every tracked file at its path, mode 0644 or 0755,
mtime the commit's time (the tar's pax comment, the commit id, is not
extracted).  The export of 2026-11-08 was made by hand the same way (its
files carry the commit's time, 2026-10-30 13:45); the hand command was not
recorded, so this is the command of record from 2026-11-08 on.  The export
is checked (below) in OUT.partial and only then renamed to OUT, and tag.json
is written.

The check (export, and --check alone): no symbolic link under OUT; the git
tree id of OUT computed as git computes it (corpus.git_tree_id, a .git
folder skipped) equals TREE_ID; the files counted (corpus.files: 1,861 at the tag of
2026-10-30, 51,037,462 B, bootstrap/stage5/DESIGN.md).  --check reads
no repository and writes nothing: it checks the existing OUT against
release.json (the release read from git, since 2026-12-02) and, when OUT's
tag.json is there, against its tree id, file
count and bytes; a difference exits 1.  --check --record also writes
tag.json for an existing export that passes (the export of 2026-11-08 came
before this script; its record says so in 'how').

tag.json (OUT + '.json', bootstrap/build/stage5/tag.json by default, beside
the export and not in it, so the tree id is not touched): repo, tag,
tag_id, commit, tree_id (computed) and tree_id_ok, files, bytes,
exec_files, empty_files, how, command (the export's, or null), git's
version, this script's sha256, written, by.  Since 2026-11-08 (card 12 of
PIPELINE-REVIEW-2026-11-08.md) tag.prov.json beside it (bootstrap/prov.py:
the export by its tree id, release.json, the repository when exported, the
checks), written with every tag.json; since 2026-12-02 the release id is a
git entry (repository, tag, tag object, commit, tree) in place of
release.json.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import corpus   # noqa: E402
import cli      # noqa: E402  (bootstrap/cli.py: unknown flags refused, --help writes nothing)
import release  # noqa: E402  (bootstrap/release.py: the release id, from release.json; from git since 2026-12-02)
import prov     # noqa: E402  (bootstrap/prov.py, 2026-11-08: tag.prov.json beside tag.json)



def __getattr__(name):
    """REPO, stage4/make_d_ata.py's REPO: ~/src/ + release.REPO from 2026-11-08 to 2026-12-02, since then
    release.REPO_PATH, the repository the release was read from, resolved on first use."""
    if name == 'REPO':
        return release.REPO_PATH
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--repo', metavar='DIR', help="the clone of the public repository, default the release's "
                                                 'repository (bootstrap/release.py, read from git since 2026-12-02)')
    p.add_argument('--out', metavar='DIR', default=corpus.TAG, help='the export, default %(default)s')
    p.add_argument('--check', action='store_true', help='check the existing export only; no repository read, nothing '
                                                        'written')
    p.add_argument('--record', action='store_true', help='with --check: write tag.json for an existing export that '
                                                         'passes')
    return p


def record_path(out: str) -> str:
    return os.path.abspath(out).rstrip(os.sep) + '.json'


def git(repo: str, *args) -> str:
    return subprocess.run(['git', '-C', repo] + list(args), capture_output=True, text=True,
                          check=True).stdout.strip()


def repo_check(repo: str) -> None:
    """refs/tags/TAG in repo is release.json's tag object, on its commit, with its tree (since 2026-12-02 the
    release resolved from git by bootstrap/release.py)."""
    tag = 'refs/tags/' + release.TAG
    got = {'tag_id': git(repo, 'rev-parse', tag), 'type': git(repo, 'cat-file', '-t', tag),
           'commit': git(repo, 'rev-parse', tag + '^{commit}'), 'tree': git(repo, 'rev-parse', tag + '^{tree}')}
    want = {'tag_id': release.TAG_ID, 'type': 'tag', 'commit': release.COMMIT, 'tree': release.TREE_ID}
    bad = [f'{k} {got[k]} (the release {want[k]})' for k in want if got[k] != want[k]]
    if bad:
        sys.exit(f'export_tag.py: {repo} {tag} is not the release of bootstrap/release.py ({release.REPO_PATH}): '
                 + '; '.join(bad))


def survey(out: str) -> dict:
    """The export's numbers: tree id, files, bytes, exec bits, empty files, links."""
    links = [os.path.relpath(os.path.join(dp, n), out) for dp, dns, fns in os.walk(out)
             for n in dns + fns if os.path.islink(os.path.join(dp, n))]
    fl = corpus.files(out)
    tid = corpus.git_tree_id(out)
    return {'tree_id': tid, 'tree_id_ok': tid == release.TREE_ID, 'files': len(fl), 'bytes': sum(s for _, s, _ in fl),
            'exec_files': sum(1 for _, _, x in fl if x), 'empty_files': sum(1 for _, s, _ in fl if s == 0),
            'symlinks': links}


def problems(s: dict, rec: dict | None) -> list:
    bad = []
    if s['symlinks']:
        bad.append(f"{len(s['symlinks'])} symbolic links ({', '.join(s['symlinks'][:5])}); corpus.git_tree_id "
                   'hashes no link')
    if not s['tree_id_ok']:
        bad.append(f"tree id {s['tree_id']}, the release {release.TREE_ID}")
    if rec is not None:
        for k in ('tree_id', 'files', 'bytes'):
            if rec.get(k) != s[k]:
                bad.append(f'{k} {s[k]}, tag.json {rec.get(k)}')
    return bad


def write_record(out: str, s: dict, how: str, command, repo: str | None = None) -> str:
    me = os.path.abspath(__file__)
    with open(me, 'rb') as f:
        mine = hashlib.sha256(f.read()).hexdigest()
    try:
        gv = subprocess.run(['git', '--version'], capture_output=True, text=True).stdout.strip()
    except OSError:
        gv = None
    rec = {'repo': release.REPO, 'tag': release.TAG, 'tag_id': release.TAG_ID, 'commit': release.COMMIT,
           'tree_id': s['tree_id'], 'tree_id_ok': s['tree_id_ok'], 'files': s['files'], 'bytes': s['bytes'],
           'exec_files': s['exec_files'], 'empty_files': s['empty_files'], 'export': os.path.relpath(out, corpus.ROOT),
           'how': how, 'command': command, 'git': gv, 'export_tag_py_sha256': mine,
           'written': time.strftime('%Y-%m-%dT%H:%M:%S'), 'by': ' '.join(sys.argv)}
    p = record_path(out)
    with open(p, 'w') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    write_prov(p, rec, s, repo)               # since 2026-11-08 (card 12): tag.prov.json, additive
    return p


def write_prov(p: str, rec: dict, s: dict, repo: str | None) -> str:
    """tag.prov.json beside tag.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from tag.json's
    values: the export by its git tree id (computed), release.json, the
    repository's tag when this run exported it (repo_check passed); the
    checks of survey() and problems().  Since 2026-12-02 the release id is
    the release read from git (bootstrap/release.py), a git entry, in place
    of release.json's sha256."""
    ins = [{'path': prov.shown(prov.resolve(rec['export'])), 'kind': 'git-tree', 'tree_id': rec['tree_id'],
            'files': rec['files'], 'bytes': rec['bytes'], 'sha256': None, 'role': 'the export'},
           {'path': release.REPO_PATH, 'kind': 'git', 'tag': release.TAG, 'tag_id': release.TAG_ID,
            'commit': release.COMMIT, 'tree_id': release.TREE_ID, 'sha256': None,
            'role': 'the release id (bootstrap/release.py, read from git)'}]
    if repo is not None:
        ins.append({'path': repo, 'kind': 'git', 'tag': release.TAG, 'tag_id': release.TAG_ID, 'commit': release.COMMIT,
                    'sha256': None, 'role': 'the repository exported (repo_check passed)'})
    checks = [prov.check("the export's git tree id equals the release's", s['tree_id_ok'], s['tree_id']),
              prov.check('no symbolic link under the export', not s['symlinks'], len(s['symlinks'])),
              prov.check('the files counted', True, f"{s['files']} files, {s['bytes']} B")]
    return prov.write(p, os.path.abspath(__file__), ins, checks)


def say(out: str, s: dict) -> None:
    print(f"{os.path.relpath(out, corpus.ROOT)}: tree {s['tree_id']} ({'OK' if s['tree_id_ok'] else 'NOT'} "
          f"the release's), {s['files']:,} files, {s['bytes']:,} B, {s['exec_files']} with the exec bit, "
          f"{s['empty_files']} empty, {len(s['symlinks'])} links")


def main():
    a = cli.parse(flags())
    out = os.path.abspath(a.out)
    if a.record and not a.check:
        sys.exit('export_tag.py: --record goes with --check (an export writes tag.json itself)')
    if a.check:
        if not os.path.isdir(out):
            sys.exit(f'export_tag.py: {out}: no export; run export_tag.py without --check')
        rp = record_path(out)
        rec = None
        if os.path.exists(rp):
            with open(rp) as f:
                rec = json.load(f)
        s = survey(out)
        say(out, s)
        bad = problems(s, rec)
        if bad:
            print('export_tag.py --check: FAILED: ' + '; '.join(bad), file=sys.stderr)
            raise SystemExit(1)
        print('export_tag.py --check: OK' + (f' (and {os.path.relpath(rp, corpus.ROOT)})' if rec else
                                             ' (no tag.json beside it)'))
        if a.record:
            p = write_record(out, s, 'check --record on an existing export (the export itself was not made by this '
                                     'script)', None)
            print(f'export_tag.py: wrote {os.path.relpath(p, corpus.ROOT)}')
        return
    if os.path.exists(out):
        sys.exit(f'export_tag.py: {out} exists; check it with --check, or move it away to export anew')
    repo = os.path.abspath(a.repo) if a.repo else release.REPO_PATH
    repo_check(repo)
    part = out + '.partial'
    shutil.rmtree(part, ignore_errors=True)            # this script's own leftover from a stopped run
    os.makedirs(part)
    ref = 'refs/tags/' + release.TAG
    command = ['git', '-C', repo, 'archive', '--format=tar', ref, '|', 'tar', '-x', '-f', '-', '-C', part]
    arch = subprocess.Popen(['git', '-C', repo, 'archive', '--format=tar', ref], stdout=subprocess.PIPE)
    untar = subprocess.run(['tar', '-x', '-f', '-', '-C', part], stdin=arch.stdout)
    arch.stdout.close()
    if arch.wait() != 0 or untar.returncode != 0:
        sys.exit(f'export_tag.py: git archive exited {arch.returncode}, tar {untar.returncode}; {part} left as it is')
    s = survey(part)
    say(part, s)
    bad = problems(s, None)
    if bad:
        sys.exit(f'export_tag.py: the export in {part} FAILED its check: ' + '; '.join(bad))
    os.rename(part, out)
    p = write_record(out, s, 'export: extracted into OUT.partial, checked there, renamed to OUT', ' '.join(command),
                     repo)
    print(f'export_tag.py: {os.path.relpath(out, corpus.ROOT)} exported and checked; wrote '
          f'{os.path.relpath(p, corpus.ROOT)}')


if __name__ == '__main__':
    main()
