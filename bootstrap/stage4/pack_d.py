"""pack_d.py -- pack the stage-4 tree into d.ata with d.py's own decoder, and
assemble the stage-4 payload (the owner's layout of 2026-11-01; built here
since 2026-11-02).

THE TREE is the finder's folder: make_d_ata.py writes the six LDPC tables in
the eight-key form d.py regenerates (through eight() below), so the folder
d.py unpacks equals build/stage4/tree byte for byte.
THE STREAM: the tree's files less REGENERATED (the six tables, which d.py
writes itself from literal seed keys), in this order -- every .py in path
order, then the .json files (none since the tables left the stream; the
class stays for the lab's rows), then the rest in path order -- as d.py's
unpack() reads it: a table of `path\\nsize\\n` lines ended by an empty line,
then the bytes.
THE PACKING: the encoder derived (bootstrap/r3/arch/derive.py) from the
decoder text inside d.py, so the shipped decoder and the packer cannot
drift; d.ata = the CRC-32 (zlib polynomial, 4 bytes, big-endian) of the
stream followed by the tree's six REGENERATED files in sorted path order
(rung order, as d.py emits them), then the encoder's output (4 bytes of
length + the coder's bytes).  crc() is that one rule; arms/run.py calls it.
THE PAYLOAD (build/stage4/payload.bin; the owner's ruling of 2026-11-03):
1 byte n, the number of cm2 orders; n bytes, the orders ascending, one byte
each; the cm2 block's length L, 2 bytes big-endian; L bytes, cm2 of d.py's
text cold at those orders (typed/cm2_enc.encode, no primer); then d.ata.
No magic and no decoded length: the chain's decoder (since card 5.4 of
bootstrap/STAGE3-REVAMP-2026-11-03.md, 2026-11-03) takes no count and ends
its loop when its state is zero (since the flat decoder ruled 2026-11-06
night, one loop over the bits that stops only at a byte boundary), which
yields the text up to its last byte holding a one bit: d.py exactly, since d.py ends in a newline (a text
ending in a zero byte would lose it; d.py holds none).  The orders are orders_d.py's winner, read
from build/stage4/orders.json; a record made on another d.py is refused.
The header carries them so that c.py carries nothing of stage 4.  parse()
is the layout's one reader; chain_dec() is the typed program's decoder
(stage1/template.py's Dec, its shape checked), which --check decodes the
cm2 block with.
c.py's side, which takes the payload apart and writes d.py and d.ata, comes
later.

  env/bin/python bootstrap/stage4/pack_d.py [--tree DIR] [--d PATH] [--orders PATH] [--out DIR] [--check]
Reads build/stage4/tree/, build/stage4/d.py and build/stage4/orders.json; writes build/stage4/d.ata,
payload.bin and pack.json (every number, and the margin under the planner's
2-page line, PLANNER_SOURCE: 2 pages of C3-K-R0547@35x24 at q 0.5 hold
216,985 B of payload, 3 hold 327,602 B).  --check reads payload.bin back
(the header, the cm2 block through chain_dec() at the header's orders:
d.py exactly; the rest equal to d.ata),
then runs d.py on d.ata in a scratch folder with the system python3 and
compares every file with the tree.  Since 2026-11-08 the checks run before
anything is written (the payload in memory, d.ata from a scratch folder):
d.ata, payload.bin and pack.json are written only when both pass; a failed
check writes nothing to OUT, prints the record on stderr and exits 1.  Since
2026-11-08 (card 12) pack.prov.json is written beside pack.json
(bootstrap/prov.py: the inputs by sha256, the checks, the orders' rule).  The encode takes about 4 min a megabyte and about 1.4 GB (ESTIMATE, DECODER.md section 1; row 110
of arms/results.jsonl: 436 s for 1,749,858 B, MEASURED under load).
"""
import ast
import filecmp
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from typing import Callable

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap', 'r3', 'arch'))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap', 'typed'))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap'))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: pack.prov.json beside pack.json)
import derive   # noqa: E402
import cm2_enc  # noqa: E402

OUT = os.path.join(ROOT, 'bootstrap', 'build', 'stage4')
LDPC = 'src/holo/receiver/lib/ldpc_data/'
RIDS = ('r0547', 'r0550', 'r0625', 'r0700', 'r0775', 'r0850')
REGENERATED = tuple(LDPC + rid + '.json' for rid in RIDS)      # sorted path order = rung order
# the spelling of d_template.py's ldpc() (two copies: d.py is self-contained); unit_d test c pins them
FORM = ('{"n_bits": 4096, "z": 64, "k_bits": %d, "pi": %s, "heavy_rows": %s, "heavy_shifts": %s, '
        '"light_rows": %s, "light_shifts": %s}\n')
ORDERS_JSON = os.path.join(OUT, 'orders.json')                 # orders_d.py's record: the cm2 orders for d.py
TEMPLATE1 = os.path.join(ROOT, 'bootstrap', 'stage1', 'template.py')   # the typed program; its Dec is the chain's decoder
PLANNER = {'pages_2': 216985, 'pages_3': 327602}                # see PLANNER_SOURCE
PLANNER_SOURCE = ("RECORDED: holo.cli capacity --format C3-K-R0547@35x24 --source-fraction 0.5 --pages 2 / 3 "
                  "(src/holo/cli_gen.py cmd_capacity); sheets_d.py volume re-runs it and records 'equal'")
LAYOUT = ('1 byte n, n bytes of cm2 orders ascending, 2 bytes of cm2 length L (big-endian), '
          'L bytes of cm2(d.py) cold at those orders, d.ata')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--tree', metavar='DIR', default=os.path.join(OUT, 'tree'), help='default %(default)s')
    p.add_argument('--d', metavar='PATH', default=os.path.join(OUT, 'd.py'), help='default %(default)s')
    p.add_argument('--orders', metavar='PATH', default=ORDERS_JSON, help='default %(default)s')
    p.add_argument('--out', metavar='DIR', default=OUT, help='default %(default)s')
    p.add_argument('--check', action='store_true', help='read payload.bin back and run d.py on d.ata')
    return p


def eight(obj):
    """A parsed LDPC table -> its bytes in the eight-key form d.py writes (str() of int lists is json's list form)."""
    return (FORM % (obj['k_bits'], obj['pi'], obj['heavy_rows'], obj['heavy_shifts'],
                    obj['light_rows'], obj['light_shifts'])).encode()


def ordered(paths):
    def cls(p):
        return 0 if p.endswith('.py') else 1 if p.endswith('.json') else 2
    return sorted(paths, key=lambda p: (cls(p), p))


def tree_files(tree):
    out = []
    for dp, _, fs in os.walk(tree):
        for f in fs:
            out.append(os.path.relpath(os.path.join(dp, f), tree).replace(os.sep, '/'))
    return ordered(out)


def stream_paths(tree):
    """The tree's files in the stream's order, less the six tables d.py regenerates."""
    paths = tree_files(tree)
    missing = [p for p in REGENERATED if p not in paths]
    assert not missing, 'not in the tree: %s' % ', '.join(missing)
    return [p for p in paths if p not in REGENERATED]


def stream(tree, paths):
    datas = [open(os.path.join(tree, p), 'rb').read() for p in paths]
    table = ''.join('%s\n%d\n' % (p, len(d)) for p, d in zip(paths, datas)) + '\n'
    return table.encode('utf-8') + b''.join(datas)


def crc(tree, data):
    """d.ata's head: CRC-32 of the stream, then the tree's six REGENERATED files in sorted path order; 4 bytes big-endian."""
    tables = b''.join(open(os.path.join(tree, p), 'rb').read() for p in sorted(REGENERATED))
    return zlib.crc32(data + tables).to_bytes(4, 'big')


def orders_of(dtext, path=ORDERS_JSON):
    """The cm2 orders of orders_d.py's record, refused unless the record ran on this d.py text."""
    try:
        rec = json.load(open(path))
    except (OSError, ValueError) as e:
        raise SystemExit('pack_d: no orders record %s (%s); run orders_d.py' % (path, type(e).__name__))
    have, want = hashlib.sha256(dtext).hexdigest(), (rec.get('d_py') or {}).get('sha256')
    if want != have:
        raise SystemExit('pack_d: %s ran on d.py %s, not on the d.py packed here (%s); run orders_d.py'
                         % (path, (want or 'none')[:12], have[:12]))
    return tuple(rec['orders'])


def payload(dtext, d_ata, orders):
    """(payload bytes, cm2 block length): n, the n orders, 2 bytes of the cm2 block's length, cm2(d.py) cold, d.ata."""
    orders = tuple(orders)
    assert 0 < len(orders) < 256 and list(orders) == sorted(set(orders)) and orders[-1] < 256, orders
    c = cm2_enc.encode(dtext, b'', orders)
    assert len(c) < 65536
    return bytes([len(orders)]) + bytes(orders) + len(c).to_bytes(2, 'big') + c + d_ata, len(c)


def parse(pay):
    """The layout's reader: payload bytes -> (orders, the cm2 block, d.ata)."""
    n = pay[0]
    orders = tuple(pay[1:1 + n])
    c = int.from_bytes(pay[1 + n:3 + n], 'big')
    return orders, pay[3 + n:3 + n + c], pay[3 + n + c:]


def dec_text(path: str = TEMPLATE1, source: str = None) -> str:
    """The Dec text chain_dec() decodes with, as TEMPLATE spells it (its
    default tuple token @O@ kept): from the line 'def Dec(' to the first line
    that is not indented, plus a newline.  TEMPLATE is read from path by the
    ast, as the one string literal assigned to it (since 2026-11-08 evening,
    card 23 of PIPELINE-REVIEW-2026-11-08.md; chain_dec() executed the file
    for it before, which gave the same string): so bootstrap/status.py takes
    the text of a template without running it, and pack.prov.json records
    its sha256 (write_prov), the stage-4 input a change to Dec voids.
    source, when given, is the template's text in place of the file's (a
    template as git holds it at a record's HEAD)."""
    tree = ast.parse(open(path).read() if source is None else source, path)
    found = [n.value.value for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'TEMPLATE'
             and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)]
    assert len(found) == 1, '%s: not one string literal assigned to TEMPLATE' % path
    text = found[0]
    assert text.count('def Dec(') >= 1, '%s: TEMPLATE has no def Dec(' % path
    lines = ('def Dec(' + text.split('def Dec(', 1)[1]).split('\n')
    n = 1
    while n < len(lines) and lines[n].startswith(' '):
        n += 1
    return '\n'.join(lines[:n]) + '\n'


def chain_dec() -> Callable[[int, bytes, tuple[int, ...]], bytes]:
    """The chain's cm2 decoder as the typed program defines it: Dec(State, Primer, Orders) from
    stage1/template.py's TEMPLATE, no count (it stops when the state is zero at a byte boundary), its
    default tuple left out (the orders are passed).  Dec is cut out of TEMPLATE from its def line to
    the first line that is not indented (whatever follows it: since 2026-11-06 a.py opens with d, so
    Dec is TEMPLATE's first function and the program's text comes after it).  The shape is checked
    by the ast, not by the role names: three parameters, the third defaulting to the template's
    tuple token @O@, and a top-level while whose condition ors the first parameter with the bit's
    position walrus-bound as some name % 8 (either operand first), the flat decoder ruled
    2026-11-06 night; the byte loop of before, 'while State:' around 'for Bit in range(8):', is
    refused."""
    dec = dec_text()
    assert dec.count('=@O@):\n') == 1 and dec.split('\n', 1)[0].endswith('=@O@):'), dec[:60]
    dec = dec.replace('=@O@):', '):', 1)
    assert '@' not in dec, 'the template\'s Dec holds a build token other than its default tuple'
    fn = ast.parse(dec).body[0]
    assert isinstance(fn, ast.FunctionDef) and fn.name == 'Dec', 'the cut is not one function Dec'
    params = [a.arg for a in fn.args.args]
    assert len(params) == 3 and not fn.args.defaults, ('Dec does not take (state, primer, orders)', params)
    assert any(isinstance(s, ast.While) and is_walrus_loop(s.test, params[0]) for s in fn.body), \
        'the template\'s Dec is not the flat decoder (one while over the bits, the position walrus-bound, or the state)'
    out: dict = {}
    exec(dec, out)
    return out['Dec']


def is_walrus_loop(test: ast.expr, state: str) -> bool:
    """test is (Bit := Pos % 8) | State or State | (Bit := Pos % 8), any names, State the given one."""
    if not (isinstance(test, ast.BinOp) and isinstance(test.op, ast.BitOr)):
        return False
    for walrus, other in ((test.left, test.right), (test.right, test.left)):
        if (isinstance(walrus, ast.NamedExpr) and isinstance(walrus.value, ast.BinOp)
                and isinstance(walrus.value.op, ast.Mod) and isinstance(walrus.value.left, ast.Name)
                and isinstance(walrus.value.right, ast.Constant) and walrus.value.right.value == 8
                and isinstance(other, ast.Name) and other.id == state):
            return True
    return False


def check_payload(pay, dtext, d_ata, orders):
    """The payload read back: the header's orders, the cm2 block through chain_dec(), the rest."""
    got, block, rest = parse(pay)
    t = time.time()
    out = chain_dec()(int.from_bytes(block, 'big'), b'', got)
    secs = round(time.time() - t, 1)
    r = {'orders': list(got), 'orders_are_the_record': got == tuple(orders), 'cm2_bytes': len(block),
         'd_py_exact': out == dtext, 'no_zero_in_d_py': 0 not in dtext,
         'rest_is_d_ata': rest == d_ata, 'decode_s': secs}
    r['ok'] = all(r[k] for k in ('orders_are_the_record', 'd_py_exact', 'no_zero_in_d_py', 'rest_is_d_ata'))
    return r


def check(dpy, d_ata, tree, python='python3'):
    work = tempfile.mkdtemp(prefix='stage4-check-')
    shutil.copy(dpy, os.path.join(work, 'd.py'))
    shutil.copy(d_ata, os.path.join(work, 'd.ata'))
    t = time.time()
    r = subprocess.run([python, 'd.py', 'out'], cwd=work, capture_output=True, text=True)
    secs = round(time.time() - t, 1)
    if r.returncode:
        return {'ok': False, 'decode_s': secs, 'stderr': r.stderr[-800:], 'stdout': r.stdout[-400:], 'kept': work}
    diff = []

    def walk(c):
        diff.extend(c.left_only + c.right_only + c.diff_files + c.funny_files)
        for s in c.subdirs.values():
            walk(s)
    walk(filecmp.dircmp(tree, os.path.join(work, 'out'), ignore=[], shallow=False))
    ok = not diff
    if ok:
        shutil.rmtree(work)
    return {'ok': ok, 'decode_s': secs, 'differences': diff[:20], 'stdout': r.stdout.strip().splitlines()[-1:],
            'kept': None if ok else work}


def main():
    a = cli.parse(flags())
    tree = os.path.abspath(a.tree)
    dpy = os.path.abspath(a.d)
    ojs = os.path.abspath(a.orders)
    out = os.path.abspath(a.out)
    dtext = open(dpy, 'rb').read()
    orders = orders_of(dtext, ojs)
    man = os.path.join(os.path.dirname(tree), 'MANIFEST.sha256')
    if os.path.exists(man):
        want = {l.split('  ', 1)[1]: l.split('  ', 1)[0] for l in open(man).read().splitlines() if l}
        have = tree_files(tree)
        bad = sorted(set(want) ^ set(have)) + [
            p for p in have if p in want
            and hashlib.sha256(open(os.path.join(tree, p), 'rb').read()).hexdigest() != want[p]]
        if bad:
            raise SystemExit('pack_d: the tree differs from %s: %s' % (man, ', '.join(bad[:20])))
    paths = stream_paths(tree)
    data = stream(tree, paths)
    head = crc(tree, data)
    enc = derive.make_encoder(dpy)
    t = time.time()
    z = enc(data)
    secs = round(time.time() - t, 1)
    d_ata = head + z
    pay, c = payload(dtext, d_ata, orders)
    sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
    rec = {'tree': tree, 'files_in_stream': len(paths), 'order': 'py by path, then json, then the rest by path',
           'regenerated': list(REGENERATED), 'stream_bytes': len(data), 'stream_sha256': sha(data),
           'crc32': head.hex(), 'crc_over': 'the stream, then the tree\'s six regenerated files in sorted path order',
           'd_ata_bytes': len(d_ata), 'd_ata_sha256': sha(d_ata), 'ratio': round(len(d_ata) / len(data), 4),
           'encode_s': secs, 'd_py': dpy, 'd_py_bytes': len(dtext), 'd_py_sha256': sha(dtext),
           'cm2_d_py_bytes': c, 'cm2_orders': list(orders), 'orders_json': ojs,
           'header_bytes': 3 + len(orders),
           'payload': os.path.join(out, 'payload.bin'), 'payload_bytes': len(pay), 'payload_sha256': sha(pay),
           'payload_layout': LAYOUT,
           'planner': dict(PLANNER, source=PLANNER_SOURCE),
           'margin_under_2_pages': PLANNER['pages_2'] - len(pay),
           'python': sys.version.split()[0]}
    print('pack_d: %d files in the stream (%d regenerated by d.py), stream %s B -> d.ata %s B (%.2f %%) in %s s; '
          'CRC %s; d.py %s B -> cm2 %s B at the orders %s; payload %s B = %d + %s + %s, %s B under the 2-page line of %s B' % (
              len(paths), len(REGENERATED), format(len(data), ','), format(len(d_ata), ','), 100 * rec['ratio'], secs,
              head.hex(), format(len(dtext), ','), format(c, ','), ', '.join(map(str, orders)), format(len(pay), ','),
              rec['header_bytes'], format(c, ','),
              format(len(d_ata), ','), format(rec['margin_under_2_pages'], ','), format(PLANNER['pages_2'], ',')),
          flush=True)
    if a.check:
        rec['payload_check'] = check_payload(pay, dtext, d_ata, orders)
        print('pack_d --check: payload.bin read back: %s (orders %s, cm2 %s B through the chain\'s Dec in %s s, '
              'd.py exactly %s, the rest is d.ata %s)' % (
                  'OK' if rec['payload_check']['ok'] else 'FAILED', rec['payload_check']['orders'], c,
                  rec['payload_check']['decode_s'], rec['payload_check']['d_py_exact'],
                  rec['payload_check']['rest_is_d_ata']), flush=True)
        staged = tempfile.mkdtemp(prefix='stage4-pack-')   # the check reads d.ata from here, not from OUT
        with open(os.path.join(staged, 'd.ata'), 'wb') as f:
            f.write(d_ata)
        rec['check'] = check(dpy, os.path.join(staged, 'd.ata'), tree)
        shutil.rmtree(staged)
        print('pack_d --check: %s, decode %s s%s' % (
            'the unpacked folder equals the tree' if rec['check']['ok'] else 'FAILED',
            rec['check']['decode_s'], '' if rec['check']['ok'] else ' ' + json.dumps(rec['check'])[:600]))
        if not (rec['check']['ok'] and rec['payload_check']['ok']):
            # check first, write after (2026-11-08, PIPELINE-REVIEW-2026-11-08.md S7): a failed
            # check leaves OUT as it was; the record goes to stderr
            sys.stderr.write('pack_d --check FAILED: nothing written to %s\n%s\n' % (out, json.dumps(rec, indent=1)))
            sys.exit(1)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'd.ata'), 'wb') as f:
        f.write(d_ata)
    with open(os.path.join(out, 'payload.bin'), 'wb') as f:
        f.write(pay)
    with open(os.path.join(out, 'pack.json'), 'w') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    write_prov(os.path.join(out, 'pack.json'), rec, tree, man)   # since 2026-11-08 (card 12), additive


def write_prov(pj, rec, tree, man):
    """pack.prov.json beside pack.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from pack.json's
    values: the tree (and its MANIFEST.sha256, checked before the stream),
    d.py by the sha256 packed, orders.json, and since the evening of
    2026-11-08 (card 23) the template's Dec by the sha256 of dec_text(); the
    checks --check ran, or None without it; the orders' rule."""
    ins = [prov.entry(tree, role='the tree packed'), prov.entry(rec['d_py'], rec['d_py_sha256'], role='d.py'),
           prov.entry(rec['orders_json'], role="the cm2 orders (orders_d.py's record)")]
    if os.path.exists(man):
        ins.append(prov.entry(man, role="the tree's MANIFEST.sha256, checked against the tree"))
    # since 2026-11-08 evening (card 23): the template's Dec by the sha256 of its text, the decoder the cm2 block
    # is read back with; kind 'cut', so prov.status skips it and bootstrap/status.py compares the cut's sha256
    ins.append(prov.entry(TEMPLATE1, hashlib.sha256(dec_text().encode()).hexdigest(), kind='cut', cut='Dec',
                          role="the chain's decoder, stage1/template.py's Dec (dec_text)"))
    pc, ck = rec.get('payload_check'), rec.get('check')
    checks = [prov.check('the tree equals its MANIFEST.sha256', True if os.path.exists(man) else None),
              prov.check('--check: payload.bin read back (orders, d.py exactly, the rest d.ata)',
                         pc['ok'] if pc else None),
              prov.check('--check: d.py on d.ata with the system python3 equals the tree', ck['ok'] if ck else None,
                         ck and ck['stdout'])]
    decisions = [prov.decision('the cm2 orders', "orders.json's winner, made on this d.py (orders_of)", rec['cm2_orders'])]
    return prov.write(pj, os.path.abspath(__file__), ins, checks, decisions)


if __name__ == '__main__':
    main()
