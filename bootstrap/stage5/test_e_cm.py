"""test_e_cm.py -- the cm and jpeg plugs of e.py on a small sample: assemble e.py with both
decoder texts (pack_e.make_e), encode N bytes of a group with derive5's encoder, decode them with
the unz that e.py carries, and the same for one jpg through e.py's inlined decode.

  PYTHONPATH=src:. env/bin/python bootstrap/stage5/test_e_cm.py [--group md] [--bytes 16384] [--cfg 1] [--primer] [--jpeg PATH]
"""
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus  # noqa: E402
import pack_e  # noqa: E402


def main():
    g = pack_e.arg('--group', 'md')
    n = int(pack_e.arg('--bytes', 16384))
    cfg = int(pack_e.arg('--cfg', 1))
    jp = pack_e.arg('--jpeg')
    snap = os.path.join(corpus.BUILD, 'logs', 'snap-test')      # one text of each decoder for the whole test
    os.makedirs(snap, exist_ok=True)
    for k in ('DEC', 'DERIVE', 'JPEG'):
        if os.path.exists(pack_e.PATHS[k]):
            dst = os.path.join(snap, os.path.basename(pack_e.PATHS[k]))
            open(dst, 'wb').write(open(pack_e.PATHS[k], 'rb').read())
            pack_e.PATHS[k] = dst
    text, imports = pack_e.make_e(True, jp is not None)
    path = os.path.join(corpus.BUILD, 'logs', 'e_test.py')
    open(path, 'wb').write(text)
    print('e.py with the decoders: %d B, imports %s' % (len(text), imports), flush=True)
    spec = importlib.util.spec_from_file_location('e_test', path)
    e = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(e)
    data = corpus.sample(g, n)
    pp = []
    for dp, dns, fns in os.walk(corpus.STAGE4):
        dns.sort()
        pp += [os.path.relpath(os.path.join(dp, f), corpus.STAGE4).replace(os.sep, '/') for f in fns if f.endswith('.py')]
    pp.sort()
    want = corpus.primer_py()
    got = e.e_primer([len(want), corpus.sha256(want), sorted(pp)], corpus.STAGE4)
    print('e_primer over %d paths: %s' % (len(pp), 'OK' if got == want else 'FAILED'))
    for bad in ([len(want), '0' * 64, pp], [len(want), corpus.sha256(want), pp[1:]]):
        try:
            e.e_primer(bad, corpus.STAGE4)
            print('e_primer accepted a wrong primer: FAILED')
        except SystemExit as x:
            print('e_primer refuses a wrong primer: OK (%s)' % x)
    L = want if '--primer' in sys.argv else b''
    enc = pack_e.load(pack_e.PATHS['DERIVE'], 'derive5').make_encoder(pack_e.PATHS['DEC'])
    t0 = time.time()
    z = enc(data, L, cfg)
    t1 = time.time()
    d = e.e_job((0, 'cm', z, L, cfg))[1]
    t2 = time.time()
    print('cm %s %d B cfg %d primer %d B -> %d B; enc %.1f s, e.py unz %.1f s; round trip %s' % (
        g, len(data), cfg, len(L), len(z), t1 - t0, t2 - t1, 'OK' if d == data else 'FAILED'), flush=True)
    if jp:
        j = open(jp, 'rb').read()
        m = pack_e.load(pack_e.PATHS['JPEG'], 'jpeg_recode')
        t0 = time.time()
        b = m.encode(j)
        t1 = time.time()
        d = e.e_job((0, 'jpeg', b, None, None))[1]
        print('jpeg %s %d B -> %d B; enc %.1f s, e.py decode %.1f s; round trip %s' % (
            jp, len(j), len(b), t1 - t0, time.time() - t1, 'OK' if d == j else 'FAILED'))


if __name__ == '__main__':
    main()
