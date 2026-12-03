"""unit_d.py -- stage 4's fast lane: the generator's and d.py's parts checked
on small inputs, in seconds, without the full stream's encode.
  a  the two derivations: derive.body_of() of d.py (by content, no markers)
     is the block make_d.assemble() puts in from d_decoder.py, and the same
     as derive.body_of() of d_decoder.py (by its markers) less the seams;
  b  the round trips of the stream's first 65,536 B: the encoder derived from
     build/stage4/d.py through d.py's own unz() (the text executed with
     __file__ = its path, so it primes on itself), and the encoder derived
     from d_decoder.py through arms/run.py's decoder() of that file;
  c  ldpc(): d.py's six (path, bytes) pairs equal the tree's six tables byte
     for byte, and pack_d.eight() of the public export's JSON at
     make_d_ata.COMMIT (git show, read-only; skipped when the repository is
     not reachable, and since 2026-12-02 when bootstrap/release.py cannot
     resolve the release from git); and always: pack_d.eight() of each of them gives it
     back (pack_d.FORM equals the template's format);
  d  d.py's crc32() equals zlib.crc32 on b'', short strings and 100 KB of
     seeded random bytes;
  e  d.py's unpack()/put(): a synthetic stream of three files (a nested path,
     an empty file, binary bytes) written by pack_d.stream() round-trips into
     a folder; a path with '..', an absolute path and an empty component each
     raise SystemExit; a stream with trailing bytes raises SystemExit;
  f  make_d refuses a decoder whose HEAD carries 'big'
     (arms/dec_r3-union-7p.py) and a block with a stray comment line (a copy
     of d_decoder.py with one '# x' line added);
  g  pack_d.stream_paths(tree) leaves out exactly pack_d.REGENERATED, and
     pack_d.crc() is zlib.crc32 over the stream and then the six tree files in
     sorted path order (computed here independently; a reordering differs);
  h  the payload's header (the ruling of 2026-11-03): pack_d.payload() and
     parse() round-trip a short text at three orders, the chain's decoder
     (pack_d.chain_dec(), stage1/template.py's Dec, no count, the orders
     passed; since 2026-11-06 the flat decoder, its walrus loop over the
     bits checked by chain_dec) returns it exactly;
     pack_d.orders_of() refuses a record made on another d.py; then on the
     build: payload.bin's header parses back to orders.json's orders (a
     record of this d.py), the cm2 block decodes with the chain's decoder at
     the header's orders to d.py exactly (the decoder stops when its state
     is zero), d.py holds no zero byte (a text ending in one would lose it),
     and the rest is d.ata;
  i  orders_d's search (orders_search.py through orders_d.search()) on a
     synthetic text of about 3 KB over the pool 0, 1, 2, 3, 4, 6, 8, 13, 16
     (32 tuples, all exhaustive): its ideal first is the tuple direct
     scoring of every subset with evx ranks first, and its winner is the
     re-priced tuple with the fewest exact bytes, cm2_enc's size; since
     2026-11-09 (card 22 of bootstrap/PIPELINE-REVIEW-2026-11-08.md) both by
     orders_d's objective, the bytes plus the header's 1 B per order
     (orders_d.HEADER_BYTES_PER_ORDER), the ideal first by direct scoring's
     bits plus 8 per order; then on the build: orders.json is a record of
     this d.py, its cm2_bytes is cm2_enc's size of d.py at its orders, and a
     search record's winner is orders_d.choose()'s on its search block at
     the record's objective (order_cost_bytes, 0 for a record made before
     2026-11-09) against the record's own incumbent (its 'choice', none
     before 2026-11-09): the least objective, a tie to the incumbent, else
     to the fewer orders, then the lower ideal.
Tests b and g skip without build/stage4/tree (make_d_ata.py),
test_b_roundtrip_dpy also without build/stage4/d.py, test_h_payload_header
without payload.bin, orders.json or d.py, test_i_orders_record without
orders.json or d.py; c compares with the
tree only when it is there.  c, d and e use build/stage4/d.py when present,
else make_d's text written under build/stage4/unit/.  Every test is a pytest function; main() runs them all.
About 1.4 GB per encoder or decoder instance (ESTIMATE, DECODER.md section
1; b runs four, one at a time).

  PYTHONPATH=src:. env/bin/python -m pytest bootstrap/stage4/unit_d.py -q
  PYTHONPATH=src:. env/bin/python bootstrap/stage4/unit_d.py
Writes build/stage4/unit/results.json (main only).
"""
import contextlib
import importlib.util
import io
import json
import os
import random
import shutil
import subprocess
import sys
import time
import zlib

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for _p in (os.path.join(ROOT, 'bootstrap', 'r3', 'arch'), HERE, os.path.join(ROOT, 'bootstrap', 'typed')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import derive       # noqa: E402
import make_d       # noqa: E402
import make_d_ata   # noqa: E402
import orders_d     # noqa: E402
import pack_d       # noqa: E402
import cm2_enc      # noqa: E402
import evx          # noqa: E402

BUILD = os.path.join(ROOT, 'bootstrap', 'build', 'stage4')
TREE = os.path.join(BUILD, 'tree')
DPY = os.path.join(BUILD, 'd.py')
DATA = os.path.join(BUILD, 'd.ata')
OUT = os.path.join(BUILD, 'unit')
ARMS = os.path.join(HERE, 'arms')
BIG = os.path.join(ARMS, 'dec_r3-union-7p.py')
QUICK = 65536
DETAIL = {}          # test name -> what it measured (main() writes it to results.json)


def work(name):
    d = os.path.join(OUT, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    return d


def seamless(text):
    return ''.join(l + '\n' for l in text.splitlines() if l.strip() not in make_d.SEAMS)


def dpy_path():
    """build/stage4/d.py when make_d.py wrote it, else make_d's text under build/stage4/unit/."""
    if os.path.isfile(DPY):
        return DPY
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'd.py')
    with open(p, 'w') as f:
        f.write(make_d.assemble(make_d.TEMPLATE, make_d.DECODER))
    return p


def dpy_ns(path=None):
    """d.py's functions: its text executed with __file__ = its path, not as __main__."""
    path = path or dpy_path()
    ns = {'__name__': 'd_unit', '__file__': path}
    exec(compile(open(path).read(), path, 'exec'), ns)
    return ns


def need_tree():
    if not os.path.isdir(TREE):
        pytest.skip('no build/stage4/tree (make_d_ata.py)')


def head_of_stream():
    paths = pack_d.stream_paths(TREE)
    return pack_d.stream(TREE, paths)[:QUICK]


def quiet(f, *a):
    """f(*a) with the decoders' progress marks kept off the console."""
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


# ------------------------------------------------------------------ a

def test_a_two_derivations():
    dec = open(make_d.DECODER).read()
    text = make_d.assemble(make_d.TEMPLATE, make_d.DECODER)
    block = dec.split('# BEGIN DECODER\n', 1)[1].split('# END DECODER', 1)[0]
    bare = seamless(block)                               # what assemble() puts in
    content = derive.body_of(text)                       # d.py: by content
    marked = derive.body_of(dec)                         # d_decoder.py: by its markers
    assert text.count(bare) == 1, 'the bare block is not in make_d\'s text once'
    assert content == bare, 'derive.body_of(d.py) is not the block make_d put in'
    assert seamless(marked) == '\n' + bare, 'the marked body less the seams is not the block'
    on_disk = os.path.isfile(DPY)
    if on_disk:
        assert open(DPY).read() == text, 'build/stage4/d.py is not make_d\'s output from d_decoder.py and d_template.py'
    DETAIL['test_a_two_derivations'] = {'block_bytes': len(bare.encode()), 'block_lines': bare.count('\n'),
                                        'd_py_on_disk_equals_make_d': on_disk or None}


# ------------------------------------------------------------------ b

def test_b_roundtrip_dpy():
    need_tree()
    if not os.path.isfile(DPY):
        pytest.skip('no build/stage4/d.py (make_d.py)')
    data = head_of_stream()
    enc = derive.make_encoder(DPY)
    t = time.time()
    z = quiet(enc, data)
    te = time.time() - t
    t = time.time()
    out = quiet(dpy_ns(DPY)['unz'], z)
    td = time.time() - t
    assert out == data, 'd.py\'s unz did not return the stream\'s first %d B' % QUICK
    DETAIL['test_b_roundtrip_dpy'] = {'bytes': len(data), 'coded': len(z), 'encode_s': round(te, 1),
                                      'decode_s': round(td, 1)}


def test_b_roundtrip_decoder():
    need_tree()
    spec = importlib.util.spec_from_file_location('arms_run', os.path.join(ARMS, 'run.py'))
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    data = head_of_stream()
    enc = derive.make_encoder(make_d.DECODER)
    t = time.time()
    z = quiet(enc, data)
    te = time.time() - t
    t = time.time()
    out = quiet(run.decoder(make_d.DECODER), z)
    td = time.time() - t
    assert out == data, 'run.decoder(d_decoder.py) did not return the stream\'s first %d B' % QUICK
    DETAIL['test_b_roundtrip_decoder'] = {'bytes': len(data), 'coded': len(z), 'encode_s': round(te, 1),
                                          'decode_s': round(td, 1)}


# ------------------------------------------------------------------ c

def test_c_ldpc():
    t = time.time()
    got = dpy_ns()['ldpc']()
    secs = round(time.time() - t, 1)
    assert [p for p, _ in got] == sorted(pack_d.REGENERATED), 'ldpc() paths are not REGENERATED in sorted order'
    for p, x in got:
        assert pack_d.eight(json.loads(x)) == x, '%s: pack_d.FORM is not d_template.py\'s ldpc() format' % p
    det = {'tables': len(got), 'bytes': sum(len(x) for _, x in got), 'ldpc_s': secs}
    if os.path.isdir(TREE):
        for p, x in got:
            assert open(os.path.join(TREE, p), 'rb').read() == x, '%s: ldpc() differs from the tree' % p
        det['tree'] = 'equal'
    else:
        det['tree'] = 'no build/stage4/tree'
    try:
        repo, commit = make_d_ata.REPO, make_d_ata.COMMIT     # from git since 2026-12-02 (bootstrap/release.py)
        for p, x in got:
            blob = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (commit, p)],
                                  capture_output=True, check=True).stdout
            assert pack_d.eight(json.loads(blob)) == x, '%s: ldpc() differs from eight() of the export\'s table' % p
        det['export'] = 'equal at %s' % commit[:8]
    except make_d_ata.release.ReleaseError:
        det['export'] = 'skipped: the release cannot be resolved (bootstrap/release.py)'
        print('test_c_ldpc: ' + det['export'])
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        det['export'] = 'skipped: %s not reachable (%s)' % (repo, type(e).__name__)
        print('test_c_ldpc: ' + det['export'])
    DETAIL['test_c_ldpc'] = det


# ------------------------------------------------------------------ d

def test_d_crc32():
    crc32 = dpy_ns()['crc32']
    cases = [b'', b'a', b'123456789', bytes(range(256)), random.Random(20261102).randbytes(100_000)]
    for x in cases:
        assert crc32(x) == zlib.crc32(x), 'crc32 differs on %d B' % len(x)
    assert crc32(b'123456789') == 0xCBF43926
    DETAIL['test_d_crc32'] = {'cases': [len(x) for x in cases]}


# ------------------------------------------------------------------ e

def test_e_unpack_put():
    ns = dpy_ns()
    w = work('e')
    src, dst = os.path.join(w, 'src'), os.path.join(w, 'dst')
    files = {'a/b/c/nested.txt': b'nested\n', 'empty': b'', 'bin/x.bin': bytes(range(256)) * 3 + b'\0\n\r'}
    for p, x in files.items():
        os.makedirs(os.path.dirname(os.path.join(src, p)) or src, exist_ok=True)
        with open(os.path.join(src, p), 'wb') as f:
            f.write(x)
    paths = pack_d.ordered(list(files))
    data = pack_d.stream(src, paths)
    assert ns['unpack'](data, dst) == len(files)
    for p, x in files.items():
        assert open(os.path.join(dst, p), 'rb').read() == x, p
    refused = []
    for bad in ('../escape', '/abs/path', 'a//b', 'a/', 'x/../../y'):
        with pytest.raises(SystemExit):
            ns['put'](os.path.join(w, 'refuse'), bad, b'x')
        refused.append(bad)
    assert not os.path.exists(os.path.join(w, 'refuse')) and not os.path.exists(os.path.join(w, 'escape'))
    with pytest.raises(SystemExit):
        ns['unpack'](data + b'xx', os.path.join(w, 'trail'))
    with pytest.raises(SystemExit):
        ns['unpack'](b'../up\n1\n\nx', os.path.join(w, 'up'))
    shutil.rmtree(w)
    DETAIL['test_e_unpack_put'] = {'files': len(files), 'stream_bytes': len(data), 'refused': refused + ['trailing bytes', 'stream path ../up']}


# ------------------------------------------------------------------ f

def test_f_make_d_refuses():
    with pytest.raises(AssertionError, match="'big'"):
        make_d.assemble(make_d.TEMPLATE, BIG)
    w = work('f')
    dec = open(make_d.DECODER).read()
    line = '    L = open(__file__, \'rb\').read()\n'
    assert dec.count(line) == 1
    stray = os.path.join(w, 'd_decoder_stray.py')
    with open(stray, 'w') as f:
        f.write(dec.replace(line, '# x\n' + line))
    with pytest.raises(AssertionError, match='comment line'):
        make_d.assemble(make_d.TEMPLATE, stray)
    shutil.rmtree(w)
    DETAIL['test_f_make_d_refuses'] = {'big': os.path.relpath(BIG, ROOT), 'stray': "'# x' before the primer line"}


# ------------------------------------------------------------------ g

def test_g_stream_paths_and_crc():
    need_tree()
    every = pack_d.tree_files(TREE)
    paths = pack_d.stream_paths(TREE)
    assert set(every) - set(paths) == set(pack_d.REGENERATED)
    assert len(paths) == len(every) - len(pack_d.REGENERATED) and len(set(paths)) == len(paths)
    assert paths == [p for p in every if p not in pack_d.REGENERATED]
    data = pack_d.stream(TREE, paths)
    tables = [open(os.path.join(TREE, p), 'rb').read() for p in sorted(pack_d.REGENERATED)]
    want = zlib.crc32(data + b''.join(tables)).to_bytes(4, 'big')
    assert pack_d.crc(TREE, data) == want
    assert zlib.crc32(data + b''.join(reversed(tables))).to_bytes(4, 'big') != want
    det = {'tree_files': len(every), 'stream_files': len(paths), 'stream_bytes': len(data), 'crc32': want.hex()}
    if os.path.isfile(DATA):
        det['d_ata_head_equal'] = open(DATA, 'rb').read(4) == want
    DETAIL['test_g_stream_paths_and_crc'] = det


# ------------------------------------------------------------------ h

def test_h_header_synthetic():
    text, orders = b'print("hello, finder")\n' * 4, (0, 2, 5)
    pay, c = pack_d.payload(text, b'\x00d.ata\xff', orders)
    assert pay[:1 + len(orders)] == bytes([3, 0, 2, 5])
    got, block, rest = pack_d.parse(pay)
    assert (got, len(block), rest) == (orders, c, b'\x00d.ata\xff')
    dec = pack_d.chain_dec()
    x = int.from_bytes(block, 'big')
    assert dec(x, b'', got) == text
    w = work('h')
    bad = os.path.join(w, 'orders.json')
    with open(bad, 'w') as f:
        json.dump({'orders': list(orders), 'd_py': {'sha256': '0' * 64}}, f)
    with pytest.raises(SystemExit, match='not on the d.py packed here'):
        pack_d.orders_of(text, bad)
    shutil.rmtree(w)
    DETAIL['test_h_header_synthetic'] = {'text_bytes': len(text), 'orders': list(orders), 'cm2_bytes': c}


def test_h_payload_header():
    pay_p, oj_p = os.path.join(BUILD, 'payload.bin'), pack_d.ORDERS_JSON
    for p in (pay_p, oj_p, DPY):
        if not os.path.isfile(p):
            pytest.skip('no %s' % os.path.relpath(p, ROOT))
    pay, dtext = open(pay_p, 'rb').read(), open(DPY, 'rb').read()
    want = pack_d.orders_of(dtext, oj_p)                    # refuses a record of another d.py
    assert tuple(json.load(open(oj_p))['orders']) == want
    got, block, rest = pack_d.parse(pay)
    assert got == want, 'the header\'s orders %s are not orders.json\'s %s' % (got, want)
    assert pay[0] == len(got) and list(got) == sorted(set(got))
    dec, x = pack_d.chain_dec(), int.from_bytes(block, 'big')
    t = time.time()
    assert dec(x, b'', got) == dtext, 'the cm2 block does not decode to d.py exactly at the header\'s orders'
    secs = round(time.time() - t, 1)
    assert 0 not in dtext, 'd.py holds a zero byte: the decoder\'s stop at a zero state would lose a trailing one'
    if os.path.isfile(DATA):
        assert rest == open(DATA, 'rb').read(), 'the payload\'s rest is not build/stage4/d.ata'
    DETAIL['test_h_payload_header'] = {'orders': list(got), 'header_bytes': 3 + len(got), 'cm2_bytes': len(block),
                                       'payload_bytes': len(pay), 'decode_s': secs,
                                       'rest_is_d_ata': os.path.isfile(DATA) or None}


# ------------------------------------------------------------------ i

def synthetic_text(n=3000):
    rng = random.Random(20261103)
    words = ['x', 'y', 'total', 'count', 'data', 'out', 'i', 'k']
    lines = []
    while sum(map(len, lines)) < n:
        a, b = rng.sample(words, 2)
        lines.append(rng.choice(['def f%d(%s):\n    return %s * %d + %s\n' % (rng.randrange(40), a, a, rng.randrange(9), b),
                                 '    for %s in range(%d):\n        %s += %s\n' % (a, rng.randrange(99), b, a),
                                 'if %s > %d:\n    print(%s, %s)\n' % (a, rng.randrange(9), a, b)]))
    return ''.join(lines).encode()


def test_i_orders_search_synthetic():
    w = work('i')
    text, pool = synthetic_text(), [0, 1, 2, 3, 4, 6, 8, 13, 16]
    path = os.path.join(w, 'text.py')
    with open(path, 'wb') as f:
        f.write(text)
    t = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        win, exact, block, rep = orders_d.search(path, 4, 17, pool, os.path.join(w, 'search.json'))
    secs = round(time.time() - t, 1)
    above = [o for o in pool if o > 3]
    h = evx.Text(text, b'', max(pool))
    cost = orders_d.HEADER_BYTES_PER_ORDER                 # the objective since 2026-11-09 (card 22)

    def tup(m):
        return (0, 1, 2, 3) + tuple(o for i, o in enumerate(above) if m >> i & 1)
    direct = sorted((h.bits(tup(m)) + 8 * cost * len(tup(m)), m) for m in range(2 ** len(above)))
    first = tup(direct[0][1])
    assert block['stage1']['tuples'] == 2 ** len(above) and not block['forward_orders']
    assert tuple(rep['top'][0]['orders']) == first, 'the search\'s ideal first is not direct scoring\'s first'
    assert (exact + cost * len(win) == min(r['exact_bytes'] + cost * len(r['orders']) for r in block['top'])
            and exact == len(cm2_enc.encode(text, b'', win)))
    shutil.rmtree(w)
    DETAIL['test_i_orders_search_synthetic'] = {'text_bytes': len(text), 'pool': pool, 'ideal_first': list(first),
                                                'winner': list(win), 'exact_bytes': exact, 'search_s': secs}


def test_i_orders_record():
    if not (os.path.isfile(pack_d.ORDERS_JSON) and os.path.isfile(DPY)):
        pytest.skip('no orders.json or d.py')
    rec, dtext = json.load(open(pack_d.ORDERS_JSON)), open(DPY, 'rb').read()
    orders = pack_d.orders_of(dtext)                      # refuses a record of another d.py
    assert rec['cm2_bytes'] == len(cm2_enc.encode(dtext, b'', orders)), 'orders.json\'s cm2_bytes is not cm2_enc\'s'
    if rec.get('search'):
        cost = rec.get('order_cost_bytes', 0)             # the record's objective (card 22, 2026-11-09)
        best, _ = orders_d.choose(rec['search']['top'], cost, (rec.get('choice') or {}).get('incumbent'))
        assert tuple(best['orders']) == orders and best['exact_bytes'] == rec['cm2_bytes']   # choose()'s rule
    DETAIL['test_i_orders_record'] = {'orders': list(orders), 'cm2_bytes': rec['cm2_bytes'],
                                      'method': rec.get('method', 'greedy')}


TESTS = [test_a_two_derivations, test_b_roundtrip_dpy, test_b_roundtrip_decoder, test_c_ldpc, test_d_crc32,
         test_e_unpack_put, test_f_make_d_refuses, test_g_stream_paths_and_crc, test_h_header_synthetic,
         test_h_payload_header, test_i_orders_search_synthetic, test_i_orders_record]


def main():
    results, t0 = [], time.time()
    for fn in TESTS:
        t = time.time()
        row = {'test': fn.__name__}
        try:
            fn()
            row['ok'] = True
        except pytest.skip.Exception as e:
            row.update(ok=True, skipped=str(e))
        # a refusal that escaped, too, and pytest.raises' Failed (a BaseException); Ctrl-C stops the lane
        except (Exception, SystemExit, pytest.fail.Exception) as e:
            row.update(ok=False, error='%s: %s' % (type(e).__name__, str(e)[:300]))
        row['seconds'] = round(time.time() - t, 1)
        row['detail'] = DETAIL.get(fn.__name__)
        results.append(row)
        print(json.dumps(row), flush=True)
    ok = all(r['ok'] for r in results)
    print('%s in %.1f s' % ('ALL OK' if ok else 'FAILURES', time.time() - t0))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'results.json'), 'w') as f:
        f.write(json.dumps(results, indent=1) + '\n')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
