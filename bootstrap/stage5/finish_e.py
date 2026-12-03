"""finish_e.py -- the final e.py and payload from a pack: e.py re-assembled from the
template as it stands now and the pack's decoder snapshots (pack_e.make_e), the
release's commit and tag objects put in (bootstrap/stage5/git/<tag>.commit,
<tag>.tag), the text stripped (strip_e.py: no docstrings, no comments, no blank
lines, one space an indent), three comment lines put at its head (what the
file is, how to open the archive, how to run it: the only comment lines e.py
carries), and the payload written as an ustar archive (the owner's ruling of
2026-11-07): e.py the first member, e.ata the second, nothing else, so that
`head payload.bin` shows the three lines at byte 512 and `tar xf payload.bin`
or `python3 -m tarfile -e payload.bin` opens it. e.ata never changes, so
nothing is re-encoded, and a template fixed after the pack still reaches e.py.

    PYTHONPATH=src:. env/bin/python bootstrap/stage5/finish_e.py PACKDIR [--out DIR] [--tag NAME] [--keep-text]

PACKDIR is pack_e.py's output (e.ata, manifest.txt, snap/). Writes DIR/e.py,
DIR/e.ata (a copy) and DIR/payload.bin; DIR defaults to PACKDIR + '-final'.
The archive's headers are fixed (mode 0644, uid and gid 0, no names, the
mtime the release commit's committer time), so the payload is reproducible
byte for byte. The commit and tag ids are re-derived from the raw objects and
checked against corpus.COMMIT and TAG_ID (both from bootstrap/release.json
since 2026-11-08, as is the default --tag; spelled here before).

Since 2026-12-02 the release is read from git when the run starts
(bootstrap/release.py: the repository whose HEAD reaches the annotated tag
release-N-export), and the raw commit and tag objects are git's (git
cat-file, release.objects()), no longer the files
bootstrap/stage5/git/<tag>.commit and <tag>.tag; --tag defaults to the
release's tag and any other is refused (its objects are not the release's).
finish.json names the release (repository, tag, tag object, commit) and the
sha256 of the two raw objects in 'git_objects', where its inputs listed the
two files before.  TAG and TAG_ID, module constants until then, are
resolved on first use.

Since 2026-11-08 (PIPELINE-REVIEW-2026-11-08.md finding R5, card 8) it also
writes DIR/finish.json, the record it had not: the command, the python, the
tag and the options; the inputs with their sha256 (PACKDIR's e.ata,
manifest.txt, pack.json and the snap/ decoders it inlines, e_template.py,
pack_e.py, strip_e.py, this script, the two git objects); the outputs (e.py,
e.ata, payload.bin) with bytes and sha256.  When PACKDIR has a pack.json, its
e_ata_bytes must be e.ata's size and its decoder_snapshots_sha256 the
snapshots' (a pack folder whose files do not belong together is refused).
Since 2026-11-08 (card 12) also DIR/finish.prov.json beside finish.json
(bootstrap/prov.py: the same inputs by sha256, HEAD and the dirty flag, the
checks).
"""
import ast
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus       # noqa: E402
import pack_e       # noqa: E402
import strip_e      # noqa: E402
sys.path.insert(0, os.path.dirname(HERE))
import cli          # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import release      # noqa: E402  (bootstrap/release.py, 2026-11-08: the release id, from release.json; from git since 2026-12-02)
import prov         # noqa: E402  (bootstrap/prov.py, 2026-11-08: finish.prov.json beside finish.json)

HEAD = ('# stage 5 of the bootstrap: this is e.py, the first member of an ustar archive; the second member, e.ata, is its data\n'
        '# open the archive: tar xf payload.bin   (or, with Python alone: python3 -m tarfile -e payload.bin)\n'
        '# then, with Python 3.11 or newer: python3 e.py paper-store-rel --stage4 DIR   (paper-store-rel: a new folder for the clone; DIR: the stage-4 tree d.py wrote)\n')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('packdir', metavar='PACKDIR', help="pack_e.py's output (e.ata, manifest.txt, snap/)")
    p.add_argument('--out', metavar='DIR', help="default PACKDIR + '-final'")
    p.add_argument('--tag', metavar='NAME', help="default the release's tag (bootstrap/release.py, from git since "
                                                 '2026-12-02); another is refused')
    p.add_argument('--keep-text', action='store_true', help='e.py not stripped')
    return p


def __getattr__(name):
    """TAG and TAG_ID, release.TAG and release.TAG_ID resolved on first use (module constants until 2026-12-02)."""
    if name in ('TAG', 'TAG_ID'):
        return getattr(release, name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def git_objects(tag):
    """(commit, tag object, commit id, tag id) of the release; since 2026-12-02 git's raw objects
    (release.objects()), until then the files git/<tag>.commit and <tag>.tag beside this script."""
    if tag != release.TAG:
        raise SystemExit(f'finish_e.py: --tag {tag} is not the release {release.TAG} ({release.REPO_PATH}); '
                         'the raw objects are read from the release repository (since 2026-12-02)')
    commit, tagobj = release.objects()
    cid = hashlib.sha1(b'commit %d\0' % len(commit) + commit).hexdigest()
    tid = hashlib.sha1(b'tag %d\0' % len(tagobj) + tagobj).hexdigest()
    assert cid == corpus.COMMIT, (cid, corpus.COMMIT)
    assert tid == release.TAG_ID, (tid, release.TAG_ID)
    return commit, tagobj, cid, tid


def git_literal(tag):
    commit, tagobj, cid, tid = git_objects(tag)
    return 'GIT = %r' % {'tagname': tag, 'commit': commit, 'commit_id': cid, 'tag': tagobj, 'tag_id': tid}


def commit_time(tag):
    m = re.search(rb'\ncommitter [^\n]* (\d+) [+-]\d{4}\n', git_objects(tag)[0])
    return int(m.group(1))


def ustar(members, mtime):
    """An ustar archive of (name, bytes) members with fixed headers, two zero blocks at the end, no record padding."""
    out = bytearray()
    for name, data in members:
        ti = tarfile.TarInfo(name)
        ti.size, ti.mode, ti.mtime, ti.uid, ti.gid, ti.uname, ti.gname, ti.type = len(data), 0o644, mtime, 0, 0, '', '', tarfile.REGTYPE
        out += ti.tobuf(tarfile.USTAR_FORMAT, 'utf-8', 'surrogateescape') + data + b'\0' * (-len(data) % 512)
    return bytes(out + b'\0' * 1024)


def assemble(src):
    """e.py from the current template and the pack's snapshots, the decoders the manifest's chunks and transforms use."""
    man = open(os.path.join(src, 'manifest.txt')).read().split('\n')
    use_cm = any(l.startswith('chunk cm ') for l in man)
    use_jpeg = any(l.startswith('t ') and ' jpeg ' in l for l in man)
    pack_e.PATHS['DEC'] = os.path.join(src, 'snap', 'dec_e.py')
    pack_e.PATHS['JPEG'] = os.path.join(src, 'snap', 'jpeg_recode.py')
    epy, imports = pack_e.make_e(use_cm, use_jpeg)
    return epy.decode('utf-8'), use_cm, use_jpeg


def sha256_file(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def file_rec(p):
    """{path (repository-relative), bytes, sha256} of a file."""
    return {'path': os.path.relpath(os.path.abspath(p), corpus.ROOT), 'bytes': os.path.getsize(p), 'sha256': sha256_file(p)}


def pack_check(src):
    """PACKDIR's pack.json (or None) against its e.ata and snap/ (2026-11-08)."""
    pj = os.path.join(src, 'pack.json')
    if not os.path.exists(pj):
        return None
    rec = json.load(open(pj))
    n = os.path.getsize(os.path.join(src, 'e.ata'))
    assert rec.get('e_ata_bytes') == n, 'e.ata is %d B, %s says %s' % (n, pj, rec.get('e_ata_bytes'))
    for rel, h in (rec.get('decoder_snapshots_sha256') or {}).items():
        sp = os.path.join(src, 'snap', os.path.basename(rel))
        assert os.path.exists(sp) and sha256_file(sp) == h, '%s is not the snapshot %s names' % (sp, pj)
    return rec


def write_prov(path, rec, pj):
    """finish.prov.json beside finish.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from finish.json's
    inputs (by the sha256 recorded there); the checks the run asserted.
    Since 2026-12-02 also the release's raw objects, a git entry from
    finish.json's git_objects (they were two of the file inputs before)."""
    ins = [prov.entry(prov.resolve(i['path']), i['sha256']) for i in rec['inputs']]
    g = rec['git_objects']
    ins.append({'path': g['repo'], 'kind': 'git', 'tag': g['tag'], 'tag_id': g['tag_id'], 'commit': g['commit'],
                'sha256': None, 'role': "the release's raw commit and tag objects (git cat-file)"})
    checks = [prov.check("the pack's pack.json against its e.ata and snapshots (pack_check)", True if pj else None),
              prov.check("the git ids re-derived from the raw objects are the release's", True),
              prov.check('the stripped text is the same program (ast) and carries only the three head comments', True),
              prov.check('the ustar archive reads back: e.py then e.ata, byte for byte', True)]
    decisions = [prov.decision('the text', '--keep-text keeps it, else strip_e.strip_text',
                               'kept' if rec['keep_text'] else 'stripped')]
    return prov.write(path, os.path.abspath(__file__), ins, checks, decisions)


def main():
    a = cli.parse(flags())
    src = a.packdir
    out = a.out if a.out is not None else src.rstrip('/') + '-final'
    tag = a.tag or release.TAG                 # since 2026-12-02: from git; ReleaseError stops the run
    pj = pack_check(src)
    text, use_cm, use_jpeg = assemble(src)
    lines = text.split('\n')
    hits = [i for i, l in enumerate(lines) if l.startswith('GIT = {}')]
    assert len(hits) == 1, 'the template has %d GIT lines' % len(hits)
    lines[hits[0]] = git_literal(tag)
    text = '\n'.join(lines)
    new = HEAD + (text if a.keep_text else strip_e.strip_text(text))
    compile(new, 'e.py', 'exec')
    assert ast.dump(strip_e.undoc(ast.parse(text))) == ast.dump(ast.parse(new)), 'the final text is not the same program'
    assert new.count('\n#') == 2 and new.startswith('#'), 'e.py carries comment lines beyond the three at its head'
    os.makedirs(out, exist_ok=True)
    e = new.encode('utf-8')
    with open(os.path.join(out, 'e.py'), 'wb') as f:
        f.write(e)
    shutil.copyfile(os.path.join(src, 'e.ata'), os.path.join(out, 'e.ata'))
    ata = open(os.path.join(src, 'e.ata'), 'rb').read()
    pay = ustar([('e.py', e), ('e.ata', ata)], commit_time(tag))
    with open(os.path.join(out, 'payload.bin'), 'wb') as f:
        f.write(pay)
    with tarfile.open(os.path.join(out, 'payload.bin'), 'r:') as tf:
        names = [m.name for m in tf.getmembers()]
        assert names == ['e.py', 'e.ata'], names
        assert tf.extractfile('e.py').read() == e and tf.extractfile('e.ata').read() == ata
    ins = [os.path.join(src, f) for f in ('e.ata', 'manifest.txt', 'pack.json') if os.path.exists(os.path.join(src, f))]
    ins += [os.path.join(src, 'snap', f) for f in ('dec_e.py', 'jpeg_recode.py')
            if (f == 'dec_e.py' and use_cm or f == 'jpeg_recode.py' and use_jpeg)]
    ins += [pack_e.TEMPLATE, pack_e.__file__, strip_e.__file__, os.path.abspath(__file__)]
    commit, tagobj, cid, tid = git_objects(tag)    # since 2026-12-02 git's objects, named in git_objects (were inputs)
    rec = {'command': ' '.join(sys.argv), 'when': time.strftime('%Y-%m-%d %H:%M:%S'),
           'python': sys.version.split()[0], 'packdir': os.path.relpath(os.path.abspath(src), corpus.ROOT),
           'tag': tag, 'tag_id': tid, 'commit': cid, 'keep_text': a.keep_text, 'use_cm': use_cm,
           'use_jpeg': use_jpeg, 'ustar_mtime': commit_time(tag), 'e_py_assembled_bytes': len(text.encode()),
           'inputs': [file_rec(p) for p in ins],
           'git_objects': {'repo': release.REPO_PATH, 'tag': tag, 'tag_id': tid, 'commit': cid,
                           'commit_sha256': hashlib.sha256(commit).hexdigest(),
                           'tag_sha256': hashlib.sha256(tagobj).hexdigest()},
           'outputs': [file_rec(os.path.join(out, f)) for f in ('e.py', 'e.ata', 'payload.bin')]}
    with open(os.path.join(out, 'finish.json'), 'w') as f:
        json.dump(rec, f, indent=1)
    write_prov(os.path.join(out, 'finish.json'), rec, pj)   # since 2026-11-08 (card 12): finish.prov.json, additive
    print('e.py %d B assembled (cm %s, jpeg %s) -> %d B (git objects in, %s, three head lines); payload.bin %d B = ustar(e.py, e.ata %d B) in %s' % (
        len(text.encode()), use_cm, use_jpeg, len(e), 'text kept' if a.keep_text else 'stripped', len(pay), len(ata), out))


if __name__ == '__main__':
    main()
