"""Measure current bootstrap artifacts under a CM2 parameter tuple.

Run from any directory with the repository's Python environment:
  python run.py --out /tmp/cm2-chain --arm baseline 1 1 4 2 --arm proposed 2 4 9 7

Each arm is NAME PRIOR INCREMENT DIVISOR ADDEND. Uses the production
fixed-point builder with current frozen spelling. Changes to TEMPLATE and
cm2_enc.model live only in this process. No production source is edited.
The typed program is executed with its actual data lines and must produce
the expected b.py. c.py and d.py are decoded by that generated d().
The primary result freezes current context orders; --frontier additionally
examines the production frontier. No spelling/order search is implied.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[1]
sys.dont_write_bytecode = True
M = gen = BASE_TEMPLATE = BASE_ENCODER = None
ORDERS = (0, 1, 2, 3, 4, 6)
D_ORDERS = (0, 1, 2, 3, 5, 8, 12, 16)


def configure(tree):
    global BOOT, M, gen, BASE_TEMPLATE, BASE_ENCODER
    BOOT = Path(tree).resolve() / 'bootstrap'
    sys.path.insert(0, str(BOOT / 'stage1'))
    M = importlib.import_module('make_typed')
    assert Path(M.__file__).resolve() == BOOT / 'stage1/make_typed.py'
    gen = importlib.import_module('gen')
    BASE_TEMPLATE = M.T.TEMPLATE
    BASE_ENCODER = (BOOT / 'typed/cm2_enc.py').read_text()
    # Refuse an unrecognized model instead of silently measuring unchanged code.
    for token in ('Weights=[1+', 'PairU[Y]+=1;', 'PairU[Y-1]//4+2,'):
        if BASE_TEMPLATE.count(token) != 1:
            raise ValueError('--tree must contain the baseline 1142 template for parameter substitution')
    for token in ('p = [1 +', 'c[y] + 1, min(c[1 - y], c[1 - y] // 4 + 2)'):
        if BASE_ENCODER.count(token) != 1:
            raise ValueError('--tree must contain the baseline 1142 encoder for parameter substitution')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def metadata(args):
    sources = ['stage1/template.py', 'stage1/make_typed.py', 'typed/cm2_enc.py',
               'stage1/frozen_upper.json', 'stage1/frozen_lower.json',
               'r2reader/reader_lite_v1.py', 'stage3/c.py',
               'stage4/d_template.py', 'stage4/d_decoder.py']
    return dict(completed_utc=datetime.now(timezone.utc).isoformat(),
                git_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=BOOT,
                                                 text=True).strip(),
                python=sys.version, executable=sys.executable, command=args,
                input_sha256={p: sha((BOOT / p).read_bytes()) for p in sources},
                harness_sha256=sha(Path(__file__).read_bytes()),
                objective='current frozen spelling and order tuples; regenerate actual primer fixed point',
                scope='typing and codec round trips; no page rendering or optical simulation')


def install(prior, increment, divisor, addend):
    M.T.TEMPLATE = BASE_TEMPLATE.replace('Weights=[1+', f'Weights=[{prior}+')
    M.T.TEMPLATE = M.T.TEMPLATE.replace('PairU[Y]+=1;', f'PairU[Y]+={increment};')
    M.T.TEMPLATE = M.T.TEMPLATE.replace('PairU[Y-1]//4+2,', f'PairU[Y-1]//{divisor}+{addend},')
    # apply_edits captures TEMPLATE in a default at import time.
    M.T.apply_edits.__defaults__ = (M.T.TEMPLATE,)
    source = BASE_ENCODER.replace('p = [1 +', f'p = [{prior} +')
    source = source.replace('c[y] + 1, min(c[1 - y], c[1 - y] // 4 + 2)',
                            f'c[y] + {increment}, min(c[1 - y], c[1 - y] // {divisor} + {addend})')
    mod = types.ModuleType('measurement_cm2_enc')
    exec(compile(source, '<measurement_cm2_enc>', 'exec'), mod.__dict__)
    M.cm2_enc = mod
    return mod


def fixed(spec, reader_tok, orders):
    build = M.builder(spec, orders)
    s0, s1 = build(1, 1, 'xxxx')[2]
    reader, s2 = M.with_slice(reader_tok, s1 - s0)
    p = M.pack(reader, build, M.T.ALPHABETS[spec['case']], orders)
    assert p['slice'] == (s0, s1)
    return p, reader, s2


def measure_case(name, enc, case, out, frontier):
    target = out / case
    target.mkdir(parents=True, exist_ok=True)
    spec = M.load_spec(case, str(BOOT / f'stage1/frozen_{case}.json'))
    reader_tok = M.reader_text(str(BOOT / 'r2reader/reader_lite_v1.py'))
    p, reader, s2 = fixed(spec, reader_tok, ORDERS)
    prog = p['prog']
    primer = M.primer_of(prog)
    bpy = (prog[p['slice'][0]:p['slice'][1]] + reader).encode()
    M.check_slice(bpy, s2)
    decoder = M.defs(prog)['d']
    assert decoder(p['x'], primer) == reader.encode()
    (target / 'a.py').write_text(prog + '\n')
    (target / 'data.txt').write_text('\n'.join(p['dl']) + '\n')
    # Actual typed application, including its whole-reader checksum and write.
    r = subprocess.run([sys.executable, 'a.py'], input='\n'.join(p['dl']) + '\n',
                       text=True, capture_output=True, cwd=target, timeout=120)
    assert r.returncode == 0 and not r.stderr, (r.returncode, r.stderr)
    assert (target / 'b.py').read_bytes() == bpy
    (target / 'typing.stdout.txt').write_text(r.stdout)
    cpy = (BOOT / 'stage3/c.py').read_bytes()
    coded_c = enc.encode(cpy, bpy, ORDERS)
    c_x = int.from_bytes(coded_c)
    assert decoder(c_x, bpy) == cpy
    _, needed = gen.gate_payload(coded_c)
    inherited_cpy = bpy[:s2] + cpy
    (target / 'c.py').write_bytes(inherited_cpy)
    (target / 'c.cm2').write_bytes(coded_c)
    # Independent equivalent byte-context reference model drives the encoder;
    # the emitted d uses flat bit-history contexts, so round trips also check
    # the shared-key behaviour and every parameter on real payloads.
    model = enc.model(reader.encode(), primer, ORDERS)
    ideal = sum(math.log2((p0 + p1) / (p1 if y else p0)) for y, p0, p1 in model)
    result = dict(case=case, arm=name, orders=ORDERS, apy_chars=M.chars(prog),
                  apy_lines=len(prog.splitlines()), apy_longest=max(map(len, prog.splitlines())),
                  decoder_bytes=p['slice'][1] - p['slice'][0], reader_bytes=len(reader.encode()),
                  reader_sha256=sha(reader.encode()), reader_code=p['R'],
                  s2=s2, bpy_bytes=len(bpy), bpy_sha256=sha(bpy), apy_sha256=sha(primer),
                  reader_bits=p['x'].bit_length(), reader_ideal_bits=ideal,
                  reader_cm2_bytes=(p['x'].bit_length() + 7)//8,
                  data_glyphs=len(M.b32(p['x'], M.T.ALPHABETS[case])),
                  data_lines=p['C'], data_chars=sum(map(len, p['dl'])), typed_total=M.cost(p),
                  cpy_source_bytes=len(cpy), cpy_source_sha256=sha(cpy),
                  cpy_inherited_bytes=len(inherited_cpy), cpy_bits=c_x.bit_length(),
                  cpy_cm2_bytes=len(coded_c), cpy_blocks_needed=needed,
                  r2_pages=gen.n_pages(len(coded_c)),
                  checks=dict(typing_execution=True, reader_decode=True,
                              cpy_decode=True, r2_gate=True))
    if frontier:
        rows, chosen = M.frontier(spec, reader_tok, cpy, M.R2_PAGES_BOUND)
        result['frontier'] = [{k: v for k, v in row.items() if k not in ('packed', 'reader')}
                              for row in rows]
        result['frontier_chosen'] = chosen['orders']
    (target / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    return result, decoder


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--arm', nargs=5, action='append', required=True,
                   metavar=('NAME', 'PRIOR', 'INC', 'DIV', 'ADD'))
    p.add_argument('--frontier', action='store_true')
    p.add_argument('--tree', type=Path, default=BOOT.parent,
                   help='baseline source repository root; default: this script\'s checkout')
    p.add_argument('--out', type=Path, required=True, help='directory for generated programs and result JSON')
    p.add_argument('--d-py', type=Path, help='stage-4 source; default: TREE/bootstrap/build/stage4/d.py')
    p.add_argument('--record-stage4', type=Path,
                   help='optional verified build with pack.json and d.ata; also price the complete payload')
    a = p.parse_args()
    configure(a.tree)
    dpy = (a.d_py or BOOT / 'build/stage4/d.py').read_bytes()
    record = data = None
    if a.record_stage4:
        record = json.loads((a.record_stage4 / 'pack.json').read_text())
        data = (a.record_stage4 / 'd.ata').read_bytes()
        assert sha(dpy) == record['d_py_sha256']
        assert sha(data) == record['d_ata_sha256']
    all_results = []
    for name, *nums in a.arm:
        start = time.monotonic()
        params = tuple(map(int, nums))
        enc = install(*params)
        out = a.out / name
        cases = []
        for case in ('upper', 'lower'):
            result, decoder = measure_case(name, enc, case, out, a.frontier)
            cases.append(result)
        coded_d = enc.encode(dpy, b'', D_ORDERS)
        assert decoder(int.from_bytes(coded_d), b'', D_ORDERS) == dpy
        (out / 'd.py').write_bytes(dpy)
        (out / 'd.cm2').write_bytes(coded_d)
        drow = dict(dpy_bytes=len(dpy), dpy_sha256=sha(dpy), orders=D_ORDERS,
                    dpy_cm2_bytes=len(coded_d), dpy_bits=int.from_bytes(coded_d).bit_length(),
                    header_bytes=3 + len(D_ORDERS), dpy_decode=True, bulk_priced=data is not None)
        if data is not None:
            payload = bytes([len(D_ORDERS), *D_ORDERS]) + len(coded_d).to_bytes(2) + coded_d + data
            # The large unchanged strong2 tail is identified, not duplicated.
            drow.update(data_bytes=len(data), data_sha256=sha(data),
                        payload_bytes=len(payload), payload_sha256=sha(payload),
                        margin_under_2_pages=record['planner']['pages_2'] - len(payload),
                        strong2_payload_unchanged=True)
        result = dict(arm=name, parameters=dict(zip(('prior', 'increment', 'divisor', 'addend'), params)),
                      cases=cases, stage4=drow, seconds=time.monotonic() - start,
                      metadata=metadata([sys.executable, *sys.argv]))
        (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        all_results.append(result)
        print(json.dumps(dict(arm=name, stage4=drow)), flush=True)
    (a.out / 'summary.json').write_text(json.dumps(all_results, indent=2) + '\n')


if __name__ == '__main__':
    main()
