"""corpus.py -- stage 5's corpus: the tag's files, their groups, the samples
and the Python primer (bootstrap/stage5/DESIGN.md, "Groups and the rule").

The export of the release (bootstrap/release.json: the repository, its tag,
the commit and the tree id; since 2026-12-02 bootstrap/release.py reads
them from git when a tool needs them, and TREE_ID and COMMIT here are
resolved on first use, so importing this module needs no release
repository) lives at
bootstrap/build/stage5/tag/ (gitignored); the stage-4 tree, which the
finder holds, at bootstrap/build/stage4/tree/ (bootstrap/stage4/make_d_ata.py).
Paths are repository-relative with '/' separators, in sorted order.
"""
import hashlib
import lzma
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(ROOT, 'bootstrap', 'build', 'stage5')
TAG = os.path.join(BUILD, 'tag')
STAGE4 = os.path.join(ROOT, 'bootstrap', 'build', 'stage4', 'tree')
if os.path.join(ROOT, 'bootstrap') not in sys.path:
    sys.path.append(os.path.join(ROOT, 'bootstrap'))
import release  # noqa: E402  (bootstrap/release.py: the release id, from release.json since 2026-11-08, from git since 2026-12-02)
XZRAW = 'measure/rung-ladder/results/search/overnight-ALL/results.jsonl.xz'
XZRAW_PRESET = 9            # lzma.compress(raw, format=FORMAT_XZ, check=CHECK_CRC64, preset=9) gives the file back (MEASURED 2026-11-06)
GROUPS = ('xzraw', 'jpg', 'png', 'stored', 'py', 'md', 'json', 'text')
CHUNK = 16 << 20            # the largest chunk a finder decodes alone (8 MiB for the lzma baselines of 2026-11-06; 16 MiB since the cm pack)


def __getattr__(name):
    """TREE_ID (git rev-parse TAG^{tree}; spelled here until 2026-11-08, release.json's to 2026-12-02) and
    COMMIT: the release's, bootstrap/release.py, read from git on first use since 2026-12-02 (module
    constants until then, which made importing this module read the release)."""
    if name in ('TREE_ID', 'COMMIT'):
        return getattr(release, name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def files(tag=TAG):
    """[(path, size, exec)] of every file under the export, sorted by path."""
    out = []
    for dp, dns, fns in os.walk(tag):
        dns[:] = sorted(d for d in dns if d != '.git')     # a restored clone's .git is not part of the tree
        for f in fns:
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, tag).replace(os.sep, '/')
            st = os.stat(full)
            out.append((rel, st.st_size, bool(st.st_mode & 0o100)))
    out.sort()
    return out


def group_of(path):
    if path == XZRAW:
        return 'xzraw'
    ext = path.rsplit('.', 1)[-1].lower() if '.' in path.rsplit('/', 1)[-1] else ''
    if ext == 'jpg':
        return 'jpg'
    if ext == 'png':
        return 'png'
    if ext in ('torrent', 'xz'):
        return 'stored'
    if ext == 'py':
        return 'py'
    if ext == 'md':
        return 'md'
    if ext in ('json', 'jsonl'):
        return 'json'
    return 'text'


def groups(tag=TAG):
    """name -> [path], path order inside each group."""
    out = {g: [] for g in GROUPS}
    for p, _, _ in files(tag):
        out[group_of(p)].append(p)
    return out


def content(path, tag=TAG):
    """The bytes the group codes: the file's bytes, or for XZRAW the JSONL inside it."""
    data = open(os.path.join(tag, path), 'rb').read()
    if path == XZRAW:
        data = lzma.decompress(data)
    return data


def group_bytes(name, tag=TAG):
    return b''.join(content(p, tag) for p in groups(tag)[name])


def sample(name, nbytes=1 << 20, tag=TAG):
    """The first nbytes of the group's content in path order."""
    out = bytearray()
    for p in groups(tag)[name]:
        out += content(p, tag)
        if len(out) >= nbytes:
            break
    return bytes(out[:nbytes])


def primer_py(stage4=STAGE4):
    """The stage-4 tree's .py files in path order: what the finder holds, the py chunks' primer."""
    paths = []
    for dp, dns, fns in os.walk(stage4):
        dns.sort()
        for f in fns:
            if f.endswith('.py'):
                paths.append(os.path.relpath(os.path.join(dp, f), stage4).replace(os.sep, '/'))
    paths.sort()
    return b''.join(open(os.path.join(stage4, p), 'rb').read() for p in paths)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_tree_id(root):
    """The git tree id of a folder as git would hash it: blobs 'blob N\\0...', trees sorted
    git's way (a directory sorts as its name + '/'), modes 100644 / 100755 / 40000."""
    def tree(d):
        entries = []
        for name in os.listdir(d):
            if name == '.git':
                continue
            full = os.path.join(d, name)
            if os.path.isdir(full):
                entries.append((name + '/', b'40000', name.encode(), tree(full)))
            else:
                st = os.stat(full)
                mode = b'100755' if st.st_mode & 0o100 else b'100644'
                blob = open(full, 'rb').read()
                sha = hashlib.sha1(b'blob %d\0' % len(blob) + blob).digest()
                entries.append((name, mode, name.encode(), sha))
        entries.sort(key=lambda e: e[0])
        body = b''.join(mode + b' ' + nm + b'\0' + sha for _, mode, nm, sha in entries)
        return hashlib.sha1(b'tree %d\0' % len(body) + body).digest()
    return tree(root).hex()


if __name__ == '__main__':
    gs = groups()
    total = 0
    for g in GROUPS:
        n = sum(os.path.getsize(os.path.join(TAG, p)) for p in gs[g])
        total += n
        print(f'{g:8s} {len(gs[g]):5d} files {n:12,d} B')
    print(f'{"total":8s} {sum(len(v) for v in gs.values()):5d} files {total:12,d} B')
    print('primer_py', f'{len(primer_py()):,d} B', sha256(primer_py())[:12])
    print('tree id', git_tree_id(TAG), 'expected', release.TREE_ID)
