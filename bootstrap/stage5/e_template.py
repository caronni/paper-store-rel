"""e_template.py -- the template of e.py, stage 5's program (bootstrap/stage5/CONTAINER.md).

pack_e.py replaces the seam lines '# CM-DECODER' and '# JPEG-DECODER' by the
decoder texts (or by nothing when no chunk needs them) and drops this
docstring; the rest travels as written. The line 'GIT = {}' is replaced by
the release's commit and tag objects (bootstrap/stage5/git/, finish_e.py;
since 2026-12-02 read from the release repository with git cat-file), so that e.py leaves the finder a shallow clone at the tag: the working tree,
and .git with every blob and tree as a loose object, the commit and the tag
object, HEAD detached at the commit, the tag ref, the shallow mark and an
index that matches the files.
"""
import hashlib
import lzma
import multiprocessing
import os
import sys
import zlib

if sys.version_info < (3, 11):
    raise SystemExit('e.py needs Python 3.11 or newer; this is %d.%d' % sys.version_info[:2])

# CM-DECODER

# JPEG-DECODER

GIT = {}

USAGE = 'usage: python3 e.py OUT [--stage4 DIR] [--jobs N] [--ata FILE] [--no-git]'
RAW = [{'id': lzma.FILTER_LZMA2, 'dict_size': 1 << 26}]
M32 = 0xFFFFFFFF


def e_say(*a):
    print('e.py:', *a, flush=True)


def e_clock():
    return os.times()[4]


def e_parts(p):
    parts = p.split('/')
    if p.startswith('/') or '..' in parts or '' in parts or '\\' in p or '\0' in p:
        raise SystemExit('e.py: refusing the path %r' % p)
    return parts


def e_manifest(m):
    """The manifest text -> (tree id, primer, groups); groups: [name, length, sha256, chunks, files]."""
    tree, primer, groups = None, None, []
    for line in m.decode('utf-8').split('\n'):
        if not line:
            continue
        k, _, r = line.partition(' ')
        if k == 'e':
            if r != '1':
                raise SystemExit('e.py: manifest version %s, this e.py reads 1' % r)
        elif k == 'tree':
            tree = r
        elif k == 'primer':
            n, h = r.split(' ')
            primer = [int(n), h, []]
        elif k == 'p':
            e_parts(r)
            primer[2].append(r)
        elif k == 'group':
            g, n, h = r.split(' ')
            groups.append([g, int(n), h, [], []])
        elif k == 'chunk':
            meth, cfg, pr, n, c = r.split(' ')
            groups[-1][3].append((meth, int(cfg), pr, int(n), int(c)))
        elif k in ('f', 'x'):
            n, p = r.split(' ', 1)
            e_parts(p)
            groups[-1][4].append((p, int(n), k == 'x', None, int(n), None))
        elif k == 't':
            n, x, tr, c, h, p = r.split(' ', 5)
            e_parts(p)
            groups[-1][4].append((p, int(n), x == '1', tr, int(c), h))
        else:
            raise SystemExit('e.py: unknown manifest line %r' % line[:60])
    return tree, primer, groups


def e_primer(primer, d4):
    n, h, paths = primer
    if d4 is None:
        raise SystemExit('e.py: the Python chunks need the stage-4 tree; give it with --stage4 DIR')
    try:
        L = b''.join(open(os.path.join(d4, *e_parts(p)), 'rb').read() for p in paths)
    except OSError as x:
        raise SystemExit('e.py: the stage-4 tree under %s is incomplete (%s)' % (d4, x))
    if len(L) != n or hashlib.sha256(L).hexdigest() != h:
        raise SystemExit('e.py: the stage-4 .py files under %s are not the ones the stage-5 pages were made against' % d4)
    return L


def e_job(t):
    """One unit of work: decode a chunk, or redo a file's transform. It never raises: an error comes back as a string."""
    i, k, z, a, b = t
    try:
        if k == 'cm':
            d = unz(z, a, b)
        elif k == 'lzma':
            d = lzma.decompress(z, lzma.FORMAT_RAW, filters=RAW)
        elif k == 'stored':
            d = z
        elif k == 'xz':
            d = lzma.compress(z, lzma.FORMAT_XZ, check=b, preset=a)
        elif k == 'jpeg':
            d = decode(z)
        else:
            d = 'unknown method %r' % k
    except Exception as x:
        d = repr(x)
    return i, d


def e_worker(t, path):
    """A worker process: the bytes go to the file path, an error string to path + '.err'."""
    try:
        i, d = e_job(t)
    except BaseException as x:
        d = repr(x)
    if isinstance(d, str):
        with open(path + '.err', 'w') as f:
            f.write(d)
    else:
        with open(path, 'wb') as f:
            f.write(d)


def e_run(jobs, tasks, tmp):
    """Run tasks (largest first) in up to jobs processes; yield (index, bytes or an error string) as each ends.
    Results pass through files under tmp, not through a pipe: a worker that dies is seen, not waited for,
    and closing the generator ends the workers still running."""
    tasks = sorted(tasks, key=lambda t: -len(t[2]))
    if jobs <= 1 or len(tasks) <= 1:
        for t in tasks:
            yield e_job(t)
        return
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    pending, live, k = list(tasks), {}, 0
    try:
        while pending or live:
            while pending and len(live) < jobs:
                t, k = pending.pop(0), k + 1
                path = os.path.join(tmp, 'w%d' % k)
                p = multiprocessing.Process(target=e_worker, args=(t, path))
                p.start()
                live[p] = (t[0], path)
            for p in list(live):
                p.join(0.2)
                if p.exitcode is None:
                    continue
                i, path = live.pop(p)
                if os.path.exists(path + '.err'):
                    with open(path + '.err') as f:
                        d = f.read()
                    os.remove(path + '.err')
                elif os.path.exists(path):
                    with open(path, 'rb') as f:
                        d = f.read()
                    os.remove(path)
                else:
                    d = 'the worker ended with exit code %s and no result' % p.exitcode
                yield i, d
    finally:
        for p in live:
            if p.exitcode is None:
                p.terminate()
        for f in os.listdir(tmp):
            os.remove(os.path.join(tmp, f))
        os.rmdir(tmp)


def e_obj(put, kind, body):
    """The git id of an object; put(id, raw) stores it when given."""
    raw = kind + b' %d\0' % len(body) + body
    h = hashlib.sha1(raw).digest()
    if put is not None:
        put(h, raw)
    return h


def e_tree(d, put=None):
    """The git tree id of a folder, from the files on disk; with put, every blob and tree is stored."""
    es = []
    for nm in os.listdir(d):
        if nm == '.git':
            continue
        p = os.path.join(d, nm)
        if os.path.isdir(p):
            es.append((nm + '/', b'40000 ' + nm.encode() + b'\0' + e_tree(p, put)))
        else:
            with open(p, 'rb') as f:
                x = f.read()
            m = b'100755' if os.stat(p).st_mode & 0o100 else b'100644'
            es.append((nm, m + b' ' + nm.encode() + b'\0' + e_obj(put, b'blob', x)))
    es.sort()
    return e_obj(put, b'tree', b''.join(e for _, e in es))


def e_index(out, files):
    """A git index (version 2) of the written files, with their stat data, so the clone starts clean."""
    es = []
    for p, d, x, *_ in files:
        st = os.stat(os.path.join(out, *p.split('/')))
        pb = p.encode()
        e = b''.join(v.to_bytes(4, 'big') for v in (
            int(st.st_ctime) & M32, st.st_ctime_ns % 10 ** 9, int(st.st_mtime) & M32, st.st_mtime_ns % 10 ** 9,
            st.st_dev & M32, st.st_ino & M32, 0o100755 if x else 0o100644, st.st_uid & M32, st.st_gid & M32, len(d) & M32))
        e += hashlib.sha1(b'blob %d\0' % len(d) + d).digest() + min(len(pb), 4095).to_bytes(2, 'big') + pb + b'\0'
        e += b'\0' * (-len(e) % 8)
        es.append((pb, e))
    es.sort()
    body = b'DIRC' + (2).to_bytes(4, 'big') + len(es).to_bytes(4, 'big') + b''.join(e for _, e in es)
    return body + hashlib.sha1(body).digest()


def e_git(out, files, tree):
    """Make OUT a shallow clone at the tag: the loose objects, the commit, the tag, the refs, the index."""
    g = os.path.join(out, '.git')
    for sub in ('objects/info', 'objects/pack', 'refs/heads', 'refs/tags'):
        os.makedirs(os.path.join(g, sub), exist_ok=True)
    n = [0]

    def put(h, raw):
        q = os.path.join(g, 'objects', h[:1].hex(), h[1:].hex())
        if not os.path.exists(q):
            os.makedirs(os.path.dirname(q), exist_ok=True)
            with open(q, 'wb') as f:
                f.write(zlib.compress(raw, 6))
            n[0] += 1

    got = e_tree(out, put).hex()
    ok = got == tree
    cid = e_obj(put, b'commit', GIT['commit']).hex()
    tid = e_obj(put, b'tag', GIT['tag']).hex()
    ok = ok and cid == GIT['commit_id'] and tid == GIT['tag_id']
    with open(os.path.join(g, 'HEAD'), 'w') as f:
        f.write(cid + '\n')
    with open(os.path.join(g, 'refs', 'tags', GIT['tagname']), 'w') as f:
        f.write(tid + '\n')
    if b'\nparent ' in GIT['commit']:
        with open(os.path.join(g, 'shallow'), 'w') as f:
            f.write(cid + '\n')
    with open(os.path.join(g, 'config'), 'w') as f:
        f.write('[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n\tlogallrefupdates = true\n')
    with open(os.path.join(g, 'description'), 'w') as f:
        f.write('paper-store-rel at tag %s, restored from paper by e.py\n' % GIT['tagname'])
    with open(os.path.join(g, 'index'), 'wb') as f:
        f.write(e_index(out, files))
    e_say('git: %d objects written; commit %s %s; tag %s %s %s; HEAD detached at the commit%s' % (
        n[0], cid, 'OK' if cid == GIT['commit_id'] else 'MISMATCH, expected ' + GIT['commit_id'],
        GIT['tagname'], tid, 'OK' if tid == GIT['tag_id'] else 'MISMATCH, expected ' + GIT['tag_id'],
        ', shallow' if b'\nparent ' in GIT['commit'] else ''))
    return got, ok


def e_main():
    t0, a = e_clock(), sys.argv[1:]
    opt, pos, nogit = {'--stage4': None, '--jobs': None, '--ata': None}, [], False
    while a:
        x = a.pop(0)
        if x in opt and a:
            opt[x] = a.pop(0)
        elif x == '--no-git':
            nogit = True
        elif x.startswith('-') or pos:
            raise SystemExit(USAGE)
        else:
            pos.append(x)
    if not pos:
        raise SystemExit(USAGE)
    out = pos[0]
    jobs = int(opt['--jobs'] or min(4, os.cpu_count() or 1))
    ata = opt['--ata'] or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'e.ata')
    if os.path.exists(out) and (not os.path.isdir(out) or os.listdir(out)):
        raise SystemExit('e.py: %s exists and is not an empty folder' % out)
    z = open(ata, 'rb').read()
    n = int.from_bytes(z[:4], 'big')
    tree, primer, groups = e_manifest(lzma.decompress(z[4:4 + n], lzma.FORMAT_RAW, filters=RAW))
    nf = sum(len(g[4]) for g in groups)
    L = b''
    if any(c[2] == 'py' for g in groups for c in g[3]):
        L = e_primer(primer, opt['--stage4'])
        e_say('stage-4 primer OK, %d B' % len(L))
    tasks, o = [], 4 + n
    for gi, g in enumerate(groups):
        for ci, (meth, cfg, pr, dn, cn) in enumerate(g[3]):
            tasks.append(((gi, ci), meth, z[o:o + cn], L if pr == 'py' else b'', cfg))
            o += cn
    if o != len(z):
        raise SystemExit('e.py: e.ata is %d B, the manifest accounts for %d B' % (len(z), o))
    e_say('%d files, %d chunks, %d B coded, %d jobs' % (nf, len(tasks), len(z), jobs))
    got, bad = {}, []
    tmp = out.rstrip('/').rstrip(os.sep) + '.tmp'
    runner = e_run(jobs, tasks, tmp)
    for k, d in runner:
        meth, cfg, pr, dn, cn = groups[k[0]][3][k[1]]
        if isinstance(d, str) or len(d) != dn:
            runner.close()
            why = d if isinstance(d, str) else 'decoded to %d B, not %d' % (len(d), dn)
            raise SystemExit('e.py: chunk %d of %s: %s; nothing written' % (k[1], groups[k[0]][0], why))
        got[k] = d
        e_say('chunk %s/%d %-6s %-6s %10d B  %6.1f s' % (groups[k[0]][0], k[1], meth, 'ok', dn, e_clock() - t0))
    files, redo = [], []
    for gi, g in enumerate(groups):
        s = b''.join(got.pop((gi, ci)) for ci in range(len(g[3])))
        if len(s) != g[1]:
            raise SystemExit('e.py: group %s is %d B, not %d; nothing written' % (g[0], len(s), g[1]))
        if hashlib.sha256(s).hexdigest() != g[2]:
            bad.append('group ' + g[0])
            e_say('group %s: the content sha256 does not match' % g[0])
        o = 0
        for p, size, x, tr, cn, h in g[4]:
            files.append([p, s[o:o + cn], x])
            if tr:
                kind, *par = tr.split(':')
                if kind == 'xz':
                    redo.append((len(files) - 1, 'xz', files[-1][1], int(par[0]), int(par[1])))
                else:
                    redo.append((len(files) - 1, kind, files[-1][1], None, None))
                files[-1].append(h)
            o += cn
        if o != len(s):
            raise SystemExit('e.py: group %s: %d B left after its files' % (g[0], len(s) - o))
    for i, d in e_run(jobs, redo, tmp):
        p, c, x, h = files[i]
        if isinstance(d, str):
            bad.append(p)
            e_say('%s: the transform failed (%s); the file is not written' % (p, d))
            files[i] = None
            continue
        if hashlib.sha256(d).hexdigest() != h:
            bad.append(p)
            e_say('%s: not the original bytes after the transform; the content-equal file is written' % p)
        files[i] = [p, d, x]
        e_say('file %s restored (%d B)' % (p, len(d)))
    os.makedirs(out, exist_ok=True)
    nb = 0
    files = [f for f in files if f]
    for p, d, x, *_ in files:
        q = os.path.join(out, *e_parts(p))
        os.makedirs(os.path.dirname(q) or '.', exist_ok=True)
        with open(q, 'wb') as f:
            f.write(d)
        os.chmod(q, 0o755 if x else 0o644)
        nb += len(d)
    if GIT and not nogit:
        got, gok = e_git(out, files, tree)
    else:
        got, gok = e_tree(out).hex(), True
    if got == tree:
        e_say('tree id OK', got)
    else:
        e_say('tree id MISMATCH: got %s, expected %s' % (got, tree))
    for p in bad:
        e_say('sha256 mismatch:', p)
    e_say('%d files, %d B under %s, %.1f s' % (len(files), nb, out, e_clock() - t0))
    return 0 if got == tree and gok and not bad else 1


if __name__ == '__main__':
    sys.exit(e_main())
