"""roundtrip_e.py -- stage 5's round trip: payload.bin (an ustar archive since 2026-11-07, e.py its
first member and e.ata its second) -> e.py + e.ata extracted into a fresh folder as the finder would ->
e.py OUT, compared with the tag export file by file (bytes, exec bit, the set of paths), by tree id and,
when OUT holds a .git, by git itself.

  PYTHONPATH=src:. env/bin/python bootstrap/stage5/roundtrip_e.py PAYLOAD RUNDIR
      [--python EXE] [--jobs N]

RUNDIR must not exist; it gets e.py, e.ata and out/; the result goes to RUNDIR/rt.json and stdout.
e.py's stdout and stderr go to RUNDIR/e.log as they are written (since 2026-11-08; the two were
written there one after the other when e.py had ended), and 'tree id OK' is looked for in that log.

Since 2026-11-08 (PIPELINE-REVIEW-2026-11-08.md finding S4, card 8) rt.json also carries the
payload's sha256, 'failures' (failures(): e.py's exit, the files restored against the export's,
the differences, the tree id, e.py's 'tree id OK', the git checks) and 'ok', and the script exits 1
when the round trip failed (it exited 0 whatever happened before); since 2026-11-08 (card 12) it
also writes RUNDIR/rt.prov.json beside rt.json (bootstrap/prov.py).  verdict(RT.JSON, PAYLOAD) is
rebuild_v2.py's check that a --stage5 payload has a passing round trip: the record's payload sha256
is PAYLOAD's (for a record from before 2026-11-08, which has none: RUNDIR's e.py and e.ata are
PAYLOAD's two members, byte for byte) and failures() of the record is empty.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import corpus  # noqa: E402
import cli     # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import release  # noqa: E402  (bootstrap/release.py, 2026-11-08: the release's tag, from release.json, from git since 2026-12-02; spelled here before)
import prov     # noqa: E402  (bootstrap/prov.py, 2026-11-08: rt.prov.json beside rt.json)


def flags():
    p = cli.parser(__doc__)
    p.add_argument('payload', metavar='PAYLOAD')
    p.add_argument('rundir', metavar='RUNDIR', help='must not exist')
    p.add_argument('--python', metavar='EXE', default=sys.executable, help='default %(default)s')
    p.add_argument('--jobs', metavar='N', default='4', help="e.py's --jobs, default %(default)s")
    return p


def failures(r: dict, check_tree: bool = True) -> list:
    """What a round trip record r (rt.json) says went wrong; empty when it passed.  check_tree False
    (since 2026-12-02, status.py when the release cannot be resolved) leaves out the comparison of the
    restored tree with the release's; every other check is made."""
    bad = []
    if r.get('returncode') != 0:
        bad.append('e.py exited %s' % r.get('returncode'))
    if not r.get('files_expected') or r.get('files_restored') != r.get('files_expected'):
        bad.append('%s of %s files restored' % (r.get('files_restored'), r.get('files_expected')))
    if r.get('n_differences') != 0:
        bad.append('%s differences' % r.get('n_differences'))
    if not r.get('tree_id_ok') or check_tree and r.get('tree_id') != corpus.TREE_ID:
        bad.append('tree id %s, the release %s' % (r.get('tree_id'), corpus.TREE_ID))
    if not r.get('e_py_said_tree_ok'):
        bad.append("e.py did not say 'tree id OK'")
    if not (r.get('git') or {}).get('ok'):
        bad.append('the git checks did not pass' if r.get('git') else 'the git checks did not run (no .git in out/, '
                                                                       'or no git)')
    return bad


def sha256_file(p: str) -> str:
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def verdict(rt_path: str, payload: str, check_tree: bool = True) -> tuple:
    """Does rt_path (an rt.json) record a passing round trip of payload?
    -> (ok, how, problems); how says how the payload was matched.  check_tree: failures()'s."""
    if not os.path.isfile(rt_path):
        return False, 'none', ['no round trip record %s (roundtrip_e.py PAYLOAD RUNDIR writes RUNDIR/rt.json)' % rt_path]
    r = json.load(open(rt_path))
    bad = failures(r, check_tree)
    if r.get('ok') is False and not bad:
        bad.append("rt.json says ok false")
    if 'payload_sha256' in r:
        how = 'payload sha256'
        if r['payload_sha256'] != sha256_file(payload):
            bad.append('rt.json is the round trip of payload sha256 %s, not of %s' % (r['payload_sha256'][:16], payload))
    else:
        how = "RUNDIR's e.py and e.ata against the payload's members (rt.json from before 2026-11-08 has no payload sha256)"
        rd = os.path.dirname(os.path.abspath(rt_path))
        try:
            with tarfile.open(payload, 'r:') as tf:
                names = [m.name for m in tf.getmembers()]
                same = names == ['e.py', 'e.ata'] and all(
                    os.path.isfile(os.path.join(rd, n))
                    and open(os.path.join(rd, n), 'rb').read() == tf.extractfile(n).read() for n in names)
        except tarfile.ReadError:                      # not an ustar archive (pack_e.py's intermediate payload.bin)
            same = False
        if not same:
            bad.append("%s's e.py and e.ata are not the members of %s" % (rd, payload))
    return not bad, how, bad


def write_prov(path: str, r: dict) -> str:
    """rt.prov.json beside rt.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from rt.json's
    values: the payload by the sha256 read, the export compared against by
    release.json's tree id (the release's, read from git, since 2026-12-02),
    the stage-4 tree e.py was given; the checks of
    failures(), each by name, and ok."""
    ins = [prov.entry(r['payload'], r['payload_sha256'], role='the payload'),
           {'path': prov.shown(corpus.TAG), 'kind': 'git-tree', 'tree_id': release.TREE_ID, 'sha256': None,
            'role': 'the export the restored tree is compared with'},
           prov.entry(corpus.STAGE4, role="e.py's --stage4 tree")]
    checks = [prov.check(f'{r["python"]} e.py exit 0', r['returncode'] == 0, r['returncode']),
              prov.check('every file restored, bytes and exec bit as the export', not r['n_differences']
                         and r['files_restored'] == r['files_expected'],
                         f"{r['files_restored']} of {r['files_expected']}, {r['n_differences']} differences"),
              prov.check("the restored tree's git id is the release's", r['tree_id_ok'], r['tree_id']),
              prov.check("e.py said 'tree id OK'", r['e_py_said_tree_ok']),
              prov.check('git fsck, status, HEAD, tag and tree in the clone', r['git'].get('ok') if r['git'] else None),
              prov.check('the round trip passed (failures() empty)', r['ok'], r['failures'])]
    return prov.write(path, os.path.abspath(__file__), ins, checks)


def main():
    a = cli.parse(flags())
    payload, rd = a.payload, a.rundir
    py = a.python
    jobs = a.jobs
    os.makedirs(rd)
    d = open(payload, 'rb').read()
    # the finder's way: the payload is an ustar archive, e.py first, e.ata second (tar xf, or python3 -m tarfile -e)
    with tarfile.open(payload, 'r:') as tf:
        names = [m.name for m in tf.getmembers()]
        assert names == ['e.py', 'e.ata'], names
        for name in names:
            with open(os.path.join(rd, name), 'wb') as f:
                f.write(tf.extractfile(name).read())
    head = open(os.path.join(rd, 'e.py'), encoding='utf-8').read().split('\n')[:3]
    out = os.path.join(rd, 'out')
    t0 = time.time()
    # e.py's stdout and stderr go to RUNDIR/e.log as they come (2026-11-08, PIPELINE-REVIEW-2026-11-08.md
    # S10: written at the end before, so a kill lost hours of log); unbuffered, in the order written
    elog = os.path.join(rd, 'e.log')
    with open(elog, 'w') as lf:
        p = subprocess.run([py, 'e.py', 'out', '--stage4', corpus.STAGE4, '--jobs', jobs], cwd=rd,
                           stdout=lf, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUNBUFFERED='1'))
    sec = time.time() - t0
    said = open(elog, encoding='utf-8', errors='replace').read()
    print(said[-6000:])
    want = {f: (s, x) for f, s, x in corpus.files()}
    got = {f: (s, x) for f, s, x in corpus.files(out)} if os.path.isdir(out) else {}
    diff = []
    for f in sorted(set(want) | set(got)):
        if f not in got or f not in want:
            diff.append((f, 'missing' if f not in got else 'extra'))
        elif got[f][1] != want[f][1]:
            diff.append((f, 'exec bit'))
        elif open(os.path.join(out, f), 'rb').read() != open(os.path.join(corpus.TAG, f), 'rb').read():
            diff.append((f, 'bytes'))
    tid = corpus.git_tree_id(out) if os.path.isdir(out) else None
    git = {}
    if os.path.isdir(os.path.join(out, '.git')) and shutil.which('git'):
        def g(*a):
            q = subprocess.run(['git', '-C', out] + list(a), capture_output=True, text=True)
            return [q.returncode, (q.stdout + q.stderr).strip()[:400]]
        git['fsck'] = g('fsck', '--no-progress')
        git['status_porcelain'] = g('status', '--porcelain', '--untracked-files=all')
        git['head'] = g('rev-parse', 'HEAD')
        git['describe'] = g('describe', '--tags', '--exact-match', 'HEAD')
        git['tag_id'] = g('rev-parse', 'refs/tags/' + release.TAG)
        git['tag_type'] = g('cat-file', '-t', release.TAG)
        git['is_shallow'] = g('rev-parse', '--is-shallow-repository')
        git['head_tree'] = g('rev-parse', 'HEAD^{tree}')
        git['ok'] = (git['fsck'][0] == 0 and git['status_porcelain'] == [0, ''] and git['head'][1] == corpus.COMMIT
                     and git['describe'][1] == release.TAG and git['tag_type'][1] == 'tag'
                     and git['head_tree'][1] == corpus.TREE_ID)
    r = {'payload': payload, 'payload_bytes': len(d), 'payload_sha256': hashlib.sha256(d).hexdigest(), 'python': py, 'jobs': int(jobs), 'returncode': p.returncode,
         'e_py_seconds': round(sec, 1), 'files_restored': len(got), 'files_expected': len(want),
         'bytes_restored': sum(s for s, _ in got.values()), 'differences': diff[:50], 'n_differences': len(diff),
         'tree_id': tid, 'tree_id_ok': tid == corpus.TREE_ID,
         'e_py_said_tree_ok': 'tree id OK' in said, 'git': git,
         'container': 'ustar', 'members': names, 'e_py_head_lines': head}
    r['failures'] = failures(r)
    r['ok'] = not r['failures']
    with open(os.path.join(rd, 'rt.json'), 'w') as f:
        json.dump(r, f, indent=1)
    write_prov(os.path.join(rd, 'rt.json'), r)   # since 2026-11-08 (card 12): rt.prov.json, additive
    print(json.dumps(r, indent=1))
    if not r['ok']:
        sys.exit('roundtrip_e.py: the round trip FAILED: ' + '; '.join(r['failures']))
    print('roundtrip_e.py: the round trip passed')


if __name__ == '__main__':
    main()
