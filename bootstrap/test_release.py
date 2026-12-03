"""test_release.py -- bootstrap/release.py, the release read from git (since
2026-12-02; the owner, 2026-12-02: "will release-2-export be able to
regenerate stage-1 - stage-5 in its main if the commit id are read out at
runtime?"), on throwaway repositories under tmp_path:
  1. resolve(repo=...) of a repository whose HEAD is the commit of the
     annotated tag release-9-export gives the ids git gives (the commit, the
     tag object, the tree, the tagger's day in the tagger's time zone), and
     the raw objects hash to them;
  2. a lightweight tag release-9-export is refused;
  3. with release-9-export and release-10-export at HEAD the higher number
     wins (not the higher string);
  4. a repository with no release-N-export tag (an annotated release-3, as
     the private repository carries) raises ReleaseError;
  5. a shallow clone of the tag (git clone --depth 1 --branch) resolves;
  6. importing release in a fresh interpreter with HOME an empty folder
     does not fail, and available() answers without raising;
  7. HEAD one commit past release-9-export resolves to the tag's commit,
     not to HEAD, with ahead 1 (the release is the newest tag HEAD reaches:
     a branch that moved past its tag still carries the tagged release),
     and a tag object whose tag line names another tag than its ref is
     refused (2026-12-02, added after the review of the change);
  8. a repository that has a release tag which HEAD does not reach (another
     line of history) raises ReleaseError and is not treated as absent.
Run: PYTHONPATH=src:. env/bin/python -m pytest bootstrap/test_release.py
"""
import hashlib
import os
import subprocess
import sys

import pytest

BOOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BOOT)
import release  # noqa: E402

DATE = '2026-12-01T23:30:00-0800'     # 07:30 UTC on 2026-12-02: the tagger's day is 2026-12-01


def env(home):
    """git without the user's configuration (no signing, no hooks), fixed names and dates."""
    return dict(os.environ, HOME=str(home), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t', GIT_COMMITTER_NAME='t',
                GIT_COMMITTER_EMAIL='t', GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE)


def git(repo, *args, home=None):
    return subprocess.run(['git', '-C', str(repo)] + list(args), capture_output=True, check=True, text=True,
                          env=env(home or repo)).stdout.strip()


def make(tmp_path, name, tags):
    """A repository with one commit and tags [(name, annotated)] on it."""
    repo = tmp_path / name
    repo.mkdir()
    git(repo, 'init', '-q')
    (repo / 'a.txt').write_text('a\n')
    git(repo, 'add', 'a.txt')
    git(repo, 'commit', '-q', '-m', 'one')
    for t, annotated in tags:
        git(repo, 'tag', *(['-a', '-m', t] if annotated else []), t)
    return repo


def sha1(kind, body):
    return hashlib.sha1(b'%s %d\0' % (kind, len(body)) + body).hexdigest()


def test_resolve_gives_the_ids_git_gives(tmp_path):
    repo = make(tmp_path, 'r', [('release-9-export', True)])
    r = release.resolve(repo=str(repo))
    assert r['repo'] == release.REPO and os.path.realpath(r['path']) == os.path.realpath(repo)
    assert r['commit'] == git(repo, 'rev-parse', 'HEAD')
    assert r['tag'] == 'release-9-export'
    assert r['tag_id'] == git(repo, 'rev-parse', 'refs/tags/release-9-export')
    assert git(repo, 'cat-file', '-t', r['tag_id']) == 'tag'
    assert r['tree'] == git(repo, 'rev-parse', 'HEAD^{tree}')
    assert r['date'] == '2026-12-01'
    commit, tagobj = release.objects(repo=str(repo))
    assert sha1(b'commit', commit) == r['commit'] and sha1(b'tag', tagobj) == r['tag_id']
    assert release.available(repo=str(repo))


def test_lightweight_tag_refused(tmp_path):
    repo = make(tmp_path, 'r', [('release-9-export', False)])
    with pytest.raises(release.ReleaseError, match='lightweight'):
        release.resolve(repo=str(repo))
    assert not release.available(repo=str(repo))


def test_higher_number_wins(tmp_path):
    repo = make(tmp_path, 'r', [('release-9-export', True), ('release-10-export', True)])
    assert release.resolve(repo=str(repo))['tag'] == 'release-10-export'


def test_no_release_tag_raises(tmp_path):
    repo = make(tmp_path, 'r', [('release-3', True)])
    with pytest.raises(release.ReleaseError) as e:
        release.resolve(repo=str(repo))
    assert 'release-3' in str(e.value) and 'git checkout release-N-export' in str(e.value)
    with pytest.raises(release.ReleaseError, match='not a git repository'):
        release.resolve(repo=str(tmp_path))


def test_shallow_clone(tmp_path):
    src = make(tmp_path, 'src', [('release-9-export', True)])
    (src / 'b.txt').write_text('b\n')
    git(src, 'add', 'b.txt')
    git(src, 'commit', '-q', '-m', 'two')
    git(src, 'tag', '-a', '-m', 'x', 'release-10-export')
    dst = tmp_path / 'dst'
    git(tmp_path, 'clone', '-q', '--depth', '1', '--branch', 'release-10-export', 'file://' + str(src), str(dst),
        home=tmp_path)
    assert git(dst, 'rev-parse', '--is-shallow-repository') == 'true'
    r = release.resolve(repo=str(dst))
    assert r['tag'] == 'release-10-export' and r['commit'] == git(src, 'rev-parse', 'HEAD')


def test_past_the_tag_carries_the_tag_and_a_misnamed_tag_is_refused(tmp_path, capsys):
    repo = make(tmp_path, 'r', [('release-9-export', True)])
    tagged = git(repo, 'rev-parse', 'HEAD')
    (repo / 'b.txt').write_text('b\n')
    git(repo, 'add', 'b.txt')
    git(repo, 'commit', '-q', '-m', 'two')
    head = git(repo, 'rev-parse', 'HEAD')
    r = release.resolve(repo=str(repo))
    assert head != tagged and r['commit'] == tagged and r['head'] == head and r['ahead'] == 1
    assert r['tag'] == 'release-9-export' and r['tree'] == git(repo, 'rev-parse', tagged + '^{tree}')
    commit, tagobj = release.objects(repo=str(repo))
    assert sha1(b'commit', commit) == tagged and sha1(b'tag', tagobj) == r['tag_id']
    assert '1 commit past release-9-export' in capsys.readouterr().err
    body = f'object {head}\ntype commit\ntag release-1-export\ntagger t <t> 1796196600 -0800\n\nx\n'
    tid = subprocess.run(['git', '-C', str(repo), 'mktag'], input=body, capture_output=True, check=True, text=True,
                         env=env(repo)).stdout.strip()
    git(repo, 'update-ref', 'refs/tags/release-10-export', tid)     # the highest N HEAD reaches, and misnamed
    release._CACHE.clear()
    with pytest.raises(release.ReleaseError, match='does not name'):
        release.resolve(repo=str(repo))


def test_a_release_tag_head_does_not_reach_is_an_error(tmp_path):
    repo = make(tmp_path, 'r', [('release-9-export', True)])
    git(repo, 'checkout', '-q', '--orphan', 'other')
    (repo / 'c.txt').write_text('c\n')
    git(repo, 'add', 'c.txt')
    git(repo, 'commit', '-q', '-m', 'another line')
    with pytest.raises(release.ReleaseError, match="reaches none of this repository's release tags"):
        release.resolve(repo=str(repo))
    assert not release.available(repo=str(repo))


def test_import_needs_no_release(tmp_path):
    home = tmp_path / 'home'
    home.mkdir()
    code = ('import sys; sys.path.insert(0, %r); import release; a = release.available(); '
            'assert a in (True, False); print("ok", a)' % BOOT)
    p = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env=dict(os.environ, HOME=str(home)))
    assert p.returncode == 0 and p.stdout.startswith('ok '), (p.stdout, p.stderr)
