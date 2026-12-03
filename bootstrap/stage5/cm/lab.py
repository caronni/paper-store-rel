"""lab.py -- stage 5's CM lab: quick, screen, measure an arm of dec_e.py on a group sample.

  lab.py quick DEC --group G [--cfg C] [--primer] [--bytes N]
        encode the sample's first N bytes (default 65536) with the encoder derived
        from DEC (derive5.make_encoder), decode with DEC's own unz, byte compare;
        prints OK or the first difference.
  lab.py screen DEC --group G --bytes N --cfg C [--primer]
        encode only; prints coded bytes and seconds; one row (kind 'screen') to
        results.jsonl.
  lab.py measure DEC --group G --bytes N --cfg C [--primer]
        encode, decode, compare; one row (kind 'measure') to results.jsonl.
  lab.py table
        every row of results.jsonl as a Markdown table.

The sample is corpus.sample(G, N), or with --paths P1,P2,... the first N bytes
of the named files' contents concatenated (a name ending in '/' stands for
every file of group G under that prefix, in path order). --primer passes
corpus.primer_py() as L (the py chunks' primer); otherwise L = b''.
Rows: kind, dec, dec_sha (12 hex), group, sample ('group' or the --paths
spec), bytes, cfg, primer, coded, lzma9e (lzma.compress(sample,
preset=9 | PRESET_EXTREME), xz container), enc_s, dec_s, ok, load (the
1-minute load average at the start), time.
"""
import hashlib
import json
import lzma
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import derive5                     # noqa: E402
from bootstrap.stage5 import corpus  # noqa: E402
from bootstrap import cli          # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused)

RESULTS = os.path.join(HERE, 'results.jsonl')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('cmd', choices=('quick', 'screen', 'measure', 'table'))
    p.add_argument('dec', nargs='?', metavar='DEC', help='the arm of dec_e.py (all but table)')
    p.add_argument('--group', metavar='G', help='the corpus group')
    p.add_argument('--bytes', metavar='N', help='the sample size, default 65536 (quick) or 262144')
    p.add_argument('--cfg', metavar='C', default='0', help='default %(default)s')
    p.add_argument('--primer', action='store_true', help="L = corpus.primer_py(), the py chunks' primer")
    p.add_argument('--paths', metavar='P1,P2,...', help="the named files' contents in place of the group sample")
    return p


A = None   # main()'s flags


def sample(group, nbytes):
    spec = A.paths
    if not spec:
        return corpus.sample(group, nbytes), 'group'
    names = []
    gpaths = corpus.groups()[group]
    for p in spec.split(','):
        names += [q for q in gpaths if q.startswith(p)] if p.endswith('/') else [p]
    out = bytearray()
    for p in names:
        out += corpus.content(p)
        if len(out) >= nbytes:
            break
    return bytes(out[:nbytes]), spec


def setup(default_bytes):
    dec = os.path.abspath(A.dec)
    group = A.group
    assert group in corpus.GROUPS, group
    n = int(A.bytes if A.bytes is not None else default_bytes)
    cfg = int(A.cfg)
    primer = A.primer
    L = corpus.primer_py() if primer else b''
    data, spec = sample(group, n)
    return dec, group, cfg, primer, L, data, spec


def first_diff(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def row(kind, dec, group, spec, data, cfg, primer, z, enc_s, dec_s, ok, load):
    r = {'kind': kind, 'dec': os.path.relpath(dec, ROOT),
         'dec_sha': hashlib.sha256(open(dec, 'rb').read()).hexdigest()[:12],
         'group': group, 'sample': spec, 'bytes': len(data), 'cfg': cfg, 'primer': primer,
         'coded': len(z), 'lzma9e': len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)),
         'enc_s': enc_s, 'dec_s': dec_s, 'ok': ok, 'load': load,
         'time': time.strftime('%Y-%m-%d %H:%M:%S')}
    with open(RESULTS, 'a') as f:
        f.write(json.dumps(r) + '\n')
    return r


def quick():
    dec, group, cfg, primer, L, data, spec = setup(65536)
    enc = derive5.make_encoder(dec)
    t = time.time()
    z = enc(data, L, cfg)
    te = time.time() - t
    t = time.time()
    out = derive5.decoder(dec)(z, L, cfg)
    td = time.time() - t
    ok = out == data
    print(f"quick {os.path.basename(dec)} {group} cfg {cfg} primer {primer}: {len(data):,} B -> {len(z):,} B, "
          f"encode {te:.1f} s, decode {td:.1f} s, "
          f"{'OK' if ok else 'FAILED at byte %d (out %d B)' % (first_diff(out, data), len(out))}", flush=True)
    return ok


def screen():
    load = round(os.getloadavg()[0], 1)
    dec, group, cfg, primer, L, data, spec = setup(262144)
    enc = derive5.make_encoder(dec)
    t = time.time()
    z = enc(data, L, cfg)
    enc_s = round(time.time() - t, 1)
    r = row('screen', dec, group, spec, data, cfg, primer, z, enc_s, None, None, load)
    print(f"screen {os.path.basename(dec)} {group} cfg {cfg} primer {primer}: {len(data):,} B -> {len(z):,} B "
          f"(lzma9e {r['lzma9e']:,} B), encode {enc_s} s, load {load}", flush=True)
    return True


def measure():
    load = round(os.getloadavg()[0], 1)
    dec, group, cfg, primer, L, data, spec = setup(1 << 20)
    enc = derive5.make_encoder(dec)
    t = time.time()
    z = enc(data, L, cfg)
    enc_s = round(time.time() - t, 1)
    t = time.time()
    out = derive5.decoder(dec)(z, L, cfg)
    dec_s = round(time.time() - t, 1)
    ok = out == data
    r = row('measure', dec, group, spec, data, cfg, primer, z, enc_s, dec_s, ok, load)
    print(f"measure {os.path.basename(dec)} {group} cfg {cfg} primer {primer}: {len(data):,} B -> {len(z):,} B "
          f"(lzma9e {r['lzma9e']:,} B), encode {enc_s} s, decode {dec_s} s, load {load}, "
          f"{'OK' if ok else 'FAILED at byte %d' % first_diff(out, data)}", flush=True)
    return ok


def table():
    rows = [json.loads(l) for l in open(RESULTS) if l.strip()]
    print('| # | kind | group | sample | bytes | cfg | primer | coded | lzma9e | cm/lzma | enc s | dec s | ok | load | dec_sha |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for k, r in enumerate(rows, 1):
        print(f"| {k} | {r['kind']} | {r['group']} | {r['sample']} | {r['bytes']:,} | {r['cfg']} | {r['primer']} | "
              f"{r['coded']:,} | {r['lzma9e']:,} | {r['coded'] / r['lzma9e']:.3f} | {r['enc_s']} | {r['dec_s']} | "
              f"{r['ok']} | {r['load']} | {r['dec_sha']} |")


def main():
    global A
    p = flags()
    A = cli.parse(p)
    cmd = A.cmd
    if cmd == 'table':
        return table()
    if A.dec is None:
        p.error(f'{cmd} needs DEC')
    sys.exit(0 if {'quick': quick, 'screen': screen, 'measure': measure}[cmd]() else 1)


if __name__ == '__main__':
    main()
