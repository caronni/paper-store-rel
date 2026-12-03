"""test_jpeg_recode.py -- round trip of the tag's six JPEGs through jpeg_recode,
and the negative tests (progressive, truncated, garbage).

Run from the worktree root:
  PYTHONPATH=src:. python bootstrap/stage5/codecs/test_jpeg_recode.py [--jobs N] [--only SUBSTR] [--nocheck]
Prints per file: original bytes, scan bytes, blob bytes, ratio, encode s, decode s, OK.
"""
import hashlib
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jpeg_recode as jr  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TAG = os.path.join(ROOT, 'bootstrap', 'build', 'stage5', 'tag')
FILES = ['docs/images/sheet-h-altalink-canon1200.jpg', 'docs/images/sheet-h-detail-1200dpi.jpg',
         'docs/images/sheet-j-confetti.jpg', 'qr-toy/photo-2026-09-08-a-crop-q50.jpg',
         'qr-toy/photo-2026-09-08-b-crop-q50.jpg', 'qr-toy/photo-2026-09-08-c-crop-q50.jpg']


def one(args):
    path, check = args
    j = open(os.path.join(TAG, path), 'rb').read()
    scan, exc = jr.stats(j)
    t0 = time.time()
    try:
        blob = jr.encode(j, check=False)
    except jr.NotReproducible as e:
        return path, len(j), scan, None, time.time() - t0, 0, 'NotReproducible: %s' % e, len(exc)
    te = time.time() - t0
    td, ok = 0.0, 'unchecked'
    if check:
        t0 = time.time()
        back = jr.decode(blob)
        td = time.time() - t0
        ok = 'OK' if back == j else 'MISMATCH'
    return path, len(j), scan, len(blob), te, td, ok, len(exc)


def negative():
    j = open(os.path.join(TAG, FILES[5]), 'rb').read()
    res = []
    # truncated: cut in the middle of the scan
    for cut in (len(j) // 2, len(j) - 3):
        try:
            jr.encode(j[:cut])
            res.append(('truncated at %d' % cut, 'encoded and round-tripped (lossless, acceptable)'))
        except jr.NotReproducible as e:
            res.append(('truncated at %d' % cut, 'NotReproducible: %s' % e))
    # progressive: SOF0 -> SOF2 in the header
    p = j.find(b'\xff\xc0')
    prog = j[:p] + b'\xff\xc2' + j[p + 2:]
    try:
        jr.encode(prog)
        res.append(('progressive (SOF2)', 'ENCODED -- wrong'))
    except jr.NotReproducible as e:
        res.append(('progressive (SOF2)', 'NotReproducible: %s' % e))
    # not a jpeg
    try:
        jr.encode(b'\x89PNG\r\n\x1a\n' + bytes(100))
        res.append(('png bytes', 'ENCODED -- wrong'))
    except jr.NotReproducible as e:
        res.append(('png bytes', 'NotReproducible: %s' % e))
    # a flipped bit in the scan: either an exact round trip or NotReproducible, never a wrong file
    q = j.find(b'\xff\xda') + 400
    bad = bytearray(j)
    bad[q] ^= 0x10
    try:
        blob = jr.encode(bytes(bad))
        res.append(('bit flip in scan', 'round trip exact: %s' % (jr.decode(blob) == bytes(bad))))
    except jr.NotReproducible as e:
        res.append(('bit flip in scan', 'NotReproducible: %s' % e))
    return res


def main():
    jobs, only, check = 3, None, True
    a = sys.argv[1:]
    if '--jobs' in a:
        jobs = int(a[a.index('--jobs') + 1])
    if '--only' in a:
        only = a[a.index('--only') + 1]
    if '--nocheck' in a:
        check = False
    fl = [f for f in FILES if only is None or only in f]
    with Pool(jobs) as pool:
        rows = pool.map(one, [(f, check) for f in fl], chunksize=1)
    print('%-46s %9s %9s %9s %7s %8s %8s %4s %s' % ('file', 'orig B', 'scan B', 'blob B', 'ratio', 'enc s', 'dec s', 'exc', 'result'))
    to = tb = 0
    for path, n, scan, blob, te, td, ok, ne in rows:
        to += n
        tb += blob or n
        print('%-46s %9d %9d %9s %7s %8.1f %8.1f %4d %s' % (path, n, scan, blob, '%.4f' % (blob / n) if blob else '-', te, td, ne, ok))
    print('%-46s %9d %9s %9d %7.4f  (saving %d B, %.2f %%)' % ('TOTAL', to, '', tb, tb / to, to - tb, 100 * (to - tb) / to))
    if not only:
        for name, r in negative():
            print('negative: %-22s %s' % (name, r))
    src = open(os.path.join(HERE, 'jpeg_recode.py')).read()
    d = src[src.index('\n# BEGIN DECODE SIDE\n') + 1:src.index('\n# END DECODE SIDE\n') + 1]
    print('decoder side: %d lines, %d chars' % (d.count('\n') - 1, len(d)))
    print('jpeg_recode.py sha256 %s' % hashlib.sha256(src.encode()).hexdigest()[:16])


if __name__ == '__main__':
    main()
