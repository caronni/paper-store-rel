"""release.py -- the release the bootstrap carries, read from git when a tool
needs it (since 2026-12-02); from bootstrap/release.json from 2026-11-08 to
then (card 4 of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding D4).

Until 2026-11-08 the release id was spelled in five places:
stage4/make_d_ata.py's COMMIT, stage5/corpus.py's COMMIT and TREE_ID,
stage5/finish_e.py's TAG and TAG_ID, stage5/roundtrip_e.py's tag name, and
rebuild_v2.py's required --commit.  They read it from here:

  REPO       the public repository's name, paper-store-rel (release.json's
             "repo", the one field it keeps)
  REPO_PATH  the root of the release repository the ids were read from
  COMMIT     the release commit, 40 hex
  TAG        the annotated tag on it
  TAG_ID     the tag object's id, 40 hex
  TREE_ID    the commit's tree, 40 hex
  DATE       the tag's date, YYYY-MM-DD, in the tagger's time zone

From 2026-11-08 to 2026-12-02 COMMIT, TAG, TAG_ID, TREE_ID and DATE were
spelled in release.json, and on import the raw objects
stage5/git/<TAG>.commit and <TAG>.tag were hashed as git hashes them, and
their ids had to be COMMIT and TAG_ID, the commit's tree line TREE_ID, the
tag's object line COMMIT and its tagger date DATE: a release.json that did
not match the objects stage 5 puts into e.py stopped every tool that read
it.  Since 2026-12-02 they are read from git when a tool runs, so the release
commit and its export can regenerate stages 1 to 5 without naming
themselves (the owner, 2026-12-02: "will release-2-export be able to
regenerate stage-1 - stage-5 in its main if the commit id are read out at
runtime? they don't need to optimize, they can use what we worked out now").

The release repository is (a) the checkout that holds this file (git
rev-parse --show-toplevel from its folder) when its HEAD reaches an
annotated tag named release-N-export (N digits), else (b) ~/src/<REPO> when
that is a git repository whose HEAD reaches such a tag; otherwise the
release cannot be resolved.  A tag is reached when its commit is HEAD or an
ancestor of HEAD (git tag --merged HEAD).  TAG is the reached tag with the
highest N, COMMIT is the commit it names, TAG_ID the tag object's id,
TREE_ID the commit's tree, DATE the tagger's day in the tagger's time zone;
objects() gives the raw commit and tag objects as git cat-file prints them.
So a checkout of the tag carries itself, and a checkout of a branch that has
moved past the tag (a later fix on the public main) still carries the tagged
release, not its own HEAD; the first resolution then says on stderr how many
commits HEAD is past the tag.  A lightweight tag does not count.  A shallow
clone of the tag works (only the tag object and its commit are read).  The
private repository carries tags release-N, never release-N-export, so a
private checkout resolves through (b).  A checkout that has release-N-export
tags of which HEAD reaches none stops the run: it is a release repository on
another line of history, and (b) is not tried.  A tag at (a) whose objects
fail the checks below stops the run there as well (an inconsistent release
is an error, not an absence).  When the ids come from (b), the first
resolution says so in one line on stderr, naming why (a) did not resolve and
the repository read (2026-12-02).  git runs without an inherited GIT_DIR,
GIT_WORK_TREE or the like, so each place is read as its own repository.

The checks of 2026-11-08 stay, made on what git gave: the raw objects hash
to COMMIT and TAG_ID, the commit's tree line is TREE_ID, the tag's object,
type and tag lines name COMMIT and TAG, and its tagger date is DATE.

Importing this module runs no git and never fails.  The ids are resolved on
first use (the module attributes above, by __getattr__) and cached for the
run.  resolve(repo=None) returns them as a dict (keys repo, path, commit,
tag, tag_id, tree, date, head, ahead) or raises ReleaseError, whose message names both
places, what was found there and what to do; resolve(repo=PATH) reads the
release of the repository at PATH alone (tests).
available() says whether the release resolves, without raising.
ReleaseError is a SystemExit: a tool that needs the ids and cannot have
them stops with the message, without a traceback.  A builder imports this
module after putting bootstrap/ on sys.path, as it does for cli.py.
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'release.json')
TAG_RE = re.compile(r'release-([0-9]+)-export')

with open(PATH) as _f:
    REPO = json.load(_f)['repo']

_ATTRS = {'REPO_PATH': 'path', 'COMMIT': 'commit', 'TAG': 'tag', 'TAG_ID': 'tag_id', 'TREE_ID': 'tree', 'DATE': 'date'}
_CACHE = {}          # None (the default places) or a repository root -> (values, (commit bytes, tag bytes))


class ReleaseError(SystemExit):
    """The release cannot be resolved (or git's objects do not agree with
    each other).  A SystemExit, so a tool stops with the message alone."""


_GIT_ENV = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY',
            'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE')


def _git(repo: str, *args) -> bytes:
    env = {k: v for k, v in os.environ.items() if k not in _GIT_ENV}   # each place read as its own repository
    return subprocess.run(['git', '--no-optional-locks', '-C', repo] + list(args), capture_output=True,
                          check=True, env=env).stdout


def git_id(kind: bytes, body: bytes) -> str:
    return hashlib.sha1(b'%s %d\0' % (kind, len(body)) + body).hexdigest()


def tag_day(tagobj: bytes) -> str:
    """The tagger's day of a raw tag object, YYYY-MM-DD in the tagger's time zone."""
    m = re.search(rb'\ntagger [^\n]* (\d+) ([+-])(\d\d)(\d\d)\n', tagobj)
    if not m:
        raise ReleaseError('release.py: the tag object has no tagger line')
    tz = datetime.timezone((1 if m[2] == b'+' else -1) * datetime.timedelta(hours=int(m[3]), minutes=int(m[4])))
    return datetime.datetime.fromtimestamp(int(m[1]), tz).date().isoformat()


def check(r: dict, commit: bytes, tagobj: bytes) -> None:
    """The checks of 2026-11-08 on what git gave (since 2026-12-02): ReleaseError when one fails."""
    where = f"release.py: {r['path']} {r['tag']}"
    for k in ('commit', 'tag_id', 'tree'):
        if not re.fullmatch(r'[0-9a-f]{40}', r[k] or ''):
            raise ReleaseError(f'{where}: {k} {r[k]!r} is not 40 hex')
    bad = []
    if git_id(b'commit', commit) != r['commit']:
        bad.append(f"the commit object hashes to {git_id(b'commit', commit)}, not {r['commit']}")
    if git_id(b'tag', tagobj) != r['tag_id']:
        bad.append(f"the tag object hashes to {git_id(b'tag', tagobj)}, not {r['tag_id']}")
    if not commit.startswith(b'tree %s\n' % r['tree'].encode()):
        bad.append(f"the commit's tree line is {commit[:46]!r}")
    if not tagobj.startswith(b'object %s\ntype commit\ntag %s\n' % (r['commit'].encode(), r['tag'].encode())):
        bad.append(f'the tag does not name commit {r["commit"][:8]} and tag {r["tag"]} ({tagobj[:80]!r})')
    if tag_day(tagobj) != r['date']:
        bad.append(f"the tagger's day is {tag_day(tagobj)}, not {r['date']}")
    if bad:
        raise ReleaseError(f'{where}: ' + '; '.join(bad))


def _read(path: str):
    """(values, objects) of the release at the repository holding path, or (None, why not)."""
    if not os.path.isdir(path):
        return None, 'no such folder'
    try:
        root = _git(path, 'rev-parse', '--show-toplevel').decode().strip()
    except OSError:
        return None, 'git cannot be run'
    except subprocess.CalledProcessError as e:
        why = e.stderr.decode(errors='replace').strip().splitlines()
        return None, 'not a git repository' + (f' (git: {why[0]})' if why else '')
    try:
        head = _git(root, 'rev-parse', '--verify', 'HEAD^{commit}').decode().strip()
        names = _git(root, 'tag', '--merged', 'HEAD').decode().split()      # the tags HEAD reaches
    except subprocess.CalledProcessError:
        return None, 'no commit at HEAD'
    try:
        return _read_tag(root, head, names)
    except subprocess.CalledProcessError as e:        # a git call on a listed tag failed: an absence, said so
        return None, f"git {' '.join(e.cmd[4:])} failed: {e.stderr.decode(errors='replace').strip()}"


def _read_tag(root: str, head: str, names: list):
    match = [n for n in names if TAG_RE.fullmatch(n)]
    if not match:
        other = [n for n in _git(root, 'tag', '--list', 'release-*-export').decode().split() if TAG_RE.fullmatch(n)]
        if other:        # a release repository on another line of history: an error, the next place is not tried
            raise ReleaseError(f"release.py: {root}: HEAD {head[:8]} reaches none of this repository's release tags "
                               f"({', '.join(sorted(other))}): check out a release tag (git checkout "
                               'release-N-export) or a branch that contains one')
        seen = (f" (the tags it reaches: {', '.join(names)})" if 0 < len(names) <= 3 else
                f' (it reaches {len(names)} tags, none of that name)' if names else ' (it reaches no tag at all)')
        return None, f'HEAD {head[:8]} reaches no tag release-N-export' + seen
    annotated = [n for n in match if _git(root, 'cat-file', '-t', 'refs/tags/' + n).decode().strip() == 'tag']
    if not annotated:
        return None, (f"HEAD {head[:8]} reaches only the lightweight tag{'s' if len(match) > 1 else ''} "
                      f"{', '.join(match)}; the release is an annotated tag")
    tag = max(annotated, key=lambda n: int(TAG_RE.fullmatch(n)[1]))
    tag_id = _git(root, 'rev-parse', '--verify', 'refs/tags/' + tag).decode().strip()
    commit_id = _git(root, 'rev-parse', '--verify', 'refs/tags/' + tag + '^{commit}').decode().strip()
    commit = _git(root, 'cat-file', 'commit', commit_id)
    tagobj = _git(root, 'cat-file', 'tag', tag_id)
    m = re.match(rb'tree ([0-9a-f]{40})\n', commit)
    ahead = 0 if commit_id == head else int(_git(root, 'rev-list', '--count', commit_id + '..' + head).decode())
    r = {'repo': REPO, 'path': root, 'commit': commit_id, 'tag': tag, 'tag_id': tag_id,
         'tree': m[1].decode() if m else None, 'date': tag_day(tagobj), 'head': head, 'ahead': ahead}
    check(r, commit, tagobj)
    return r, (commit, tagobj)


def _resolve(repo=None):
    key = None if repo is None else os.path.abspath(repo)
    if key not in _CACHE:
        if key is None:
            places = [('this checkout', HERE), ('~/src/' + REPO, os.path.expanduser(os.path.join('~', 'src', REPO)))]
        else:
            places = [('the repository given', key)]
        found = []
        for label, path in places:
            r, got = _read(path)
            if r is not None:
                _CACHE[key] = (r, got)
                if found:                   # not from the checkout itself: said, never silent (2026-12-02)
                    print(f"release.py: {found[0]}; the release is read from {r['path']}: {r['tag']} "
                          f"{r['commit'][:8]}", file=sys.stderr)
                if r['ahead']:              # a checkout past its tag carries the tagged release, not its HEAD
                    print(f"release.py: {r['path']}: HEAD {r['head'][:8]} is {r['ahead']} commit"
                          f"{'s' if r['ahead'] > 1 else ''} past {r['tag']}; the release carried is the tag's "
                          f"commit {r['commit'][:8]}", file=sys.stderr)
                break
            found.append(f'{label} ({path}): {got}')
        else:
            raise ReleaseError(
                'release.py: the release cannot be resolved. ' + '; '.join(found) + '. The release is the commit '
                f'that an annotated tag release-N-export of the public repository {REPO} names, read from git when a '
                'tool needs it (since 2026-12-02): check out that tag (git checkout release-N-export), or a branch '
                f'that contains it, in the checkout that holds bootstrap/ or in a clone at ~/src/{REPO} (a clone without tags: git fetch '
                '--tags first; no .git at all, an unpacked archive: git clone --branch release-N-export of the '
                'public repository).')
    return _CACHE[key]


def resolve(repo=None) -> dict:
    """The release's ids: {repo, path, commit, tag, tag_id, tree, date, head, ahead}; ReleaseError when it
    cannot be resolved.  head is the repository's HEAD and ahead the commits it is past the tag (0 in a
    checkout of the tag).  repo: a repository's path, read alone (default: the two places of the docstring)."""
    return dict(_resolve(repo)[0])


def objects(repo=None) -> tuple:
    """(commit bytes, tag bytes): the release's raw objects as git cat-file prints them (since 2026-12-02;
    before, the files stage5/git/<tag>.commit and <tag>.tag)."""
    return _resolve(repo)[1]


def available(repo=None) -> bool:
    """Whether the release resolves, without raising."""
    try:
        _resolve(repo)
    except ReleaseError:
        return False
    return True


def __getattr__(name):
    """REPO_PATH, COMMIT, TAG, TAG_ID, TREE_ID and DATE, resolved on first use (since 2026-12-02)."""
    if name in _ATTRS:
        return _resolve()[0][_ATTRS[name]]
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')
