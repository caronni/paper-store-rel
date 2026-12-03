"""Independent CM2 scorer check on small alias-heavy streams.

Run with the repository's Python environment (NumPy is needed by sweep.py):
  python bootstrap/astra-ultra-extreme-cm2/validation/validate.py

The scorer's byte-context IDs and C counter evolution are compared with a
fresh predictor using the decoder's flat bit-history keys. No saved prediction
trace drives the reference. Includes zero bytes, empty and zero primers,
repeated/unsorted orders, every extra decay/weight family, caps and boost variants.
Prints JSON; --out optionally saves it. The C library uses a temporary directory.
"""
import argparse
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SWEEP = HERE.parent / 'sweep'
SEED = 41391
PARAMETERS = [
    (1, 1, 4, 2, 1, 0, 0, 0),
    (2, 4, 9, 7, 1, 0, 0, 0),
    (5, 5, 5, 7, 1, 0, 0, 0),
    (1, 9, 2, 1, 2, 1, 16, 0),
    (9, 1, 9, 9, 0, 4, 0, 1),
    (2, 4, 9, 7, 1, 2, 32, 2),
    (3, 5, 4, 6, 1, 3, 128, 3),
]
ORDERS = [(0, 1, 2, 3, 4, 6), (0, 1, 2, 3, 5, 8, 12, 16),
          (0, 0, 1, 3), (3, 0, 1, 0)]
PRIMERS = [b'', b'\x00' * 16, b'\x00a\x00']


def flat_predictions(data, primer, orders, params):
    prior, inc, divisor, add, boost, weight_mode, cap, decay_mode = params
    table, history, output = {}, 0, []
    stream = primer + data
    for position in range(8 * len(stream)):
        in_byte = position % 8
        pairs = [table.setdefault(
            (history & ((1 << (8 * order + in_byte)) - 1), in_byte), [0, 0])
            for order in orders]
        shifts = [(w, w - w // 4, w + w // 4, w * 3 // 4, 0)[weight_mode]
                  for w in range(len(orders))]
        masses = [prior + sum(pair[y] << (weight + boost * (pair[1-y] == 0))
                              for weight, pair in zip(shifts, pairs))
                  for y in (0, 1)]
        y = stream[position // 8] >> (7 - in_byte) & 1
        if position >= 8 * len(primer):
            output.append((y, *masses))
        for pair in pairs:
            old = pair[1-y]
            decayed = (old // divisor + add, old * (divisor - 1) // divisor,
                       max(0, old - add), (old + add) // divisor)[decay_mode]
            pair[y] += inc
            if cap:
                pair[y] = min(pair[y], cap)
            pair[1-y] = min(old, decayed)
        history = 2 * history + y
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='optional JSON destination; default: stdout only')
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('audited_sweep', SWEEP / 'sweep.py')
    sweep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sweep)
    rng = random.Random(SEED)
    cases, data_bits, alias_rows = 0, 0, 0
    with tempfile.TemporaryDirectory(prefix='cm2-validate-') as temporary:
        library = Path(temporary) / 'score.so'
        subprocess.run(['cc', '-O3', '-shared', '-fPIC', str(SWEEP / 'score.c'),
                        '-o', str(library), '-lm'], check=True)
        loaded = ctypes.CDLL(str(library))
        score = loaded.score
        score.argtypes = ([ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long,
                           ctypes.c_int, ctypes.c_long, ctypes.c_long]
                          + [ctypes.c_int] * 7
                          + [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p,
                             ctypes.c_void_p])
        score.restype = None
        for orders in ORDERS:
            for primer in PRIMERS:
                data = bytes(rng.choice([0, 0, 0, 1, 2, 10, 32, 65, 255])
                             for _ in range(120))
                ids, ys, nctx = sweep.contexts(data, primer, orders)
                fixture = dict(name='alias-heavy', data=data, primer=primer,
                               orders=orders, ids=ids, ys=ys, nctx=nctx)
                alias_rows += sum(len(set(row.tolist())) < len(row) for row in ids)
                for params in PARAMETERS:
                    _, trace = sweep.score(score, fixture, params, trip=True)
                    actual = [(int(y), int(p0), int(p1)) for y, (p0, p1)
                              in zip(ys[8*len(primer):], trace)]
                    expected = flat_predictions(data, primer, orders, params)
                    assert actual == expected, (orders, primer.hex(), params)
                    assert sweep.reference(fixture, params) == expected
                    cases += 1
                    data_bits += len(expected)
    result = dict(
        result='PASS', seed=SEED, trace_cases=cases,
        predicted_data_bits_compared=data_bits,
        integer_weights_compared=2*data_bits,
        input_streams=len(ORDERS)*len(PRIMERS),
        alias_rows_in_input_streams=alias_rows,
        data_bytes_per_stream=120, orders=ORDERS,
        primers_hex=[p.hex() for p in PRIMERS],
        parameter_fields=['prior', 'increment', 'divisor', 'addend', 'boost',
                          'shift_mode', 'cap', 'decay_mode'],
        parameters=PARAMETERS,
        comparison='C scorer with byte-context IDs versus independent flat bit-history predictor; pre-update integer masses match exactly',
        sources_sha256={f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                        for f in (SWEEP/'score.c', SWEEP/'sweep.py', Path(__file__))},
        python=sys.version.split()[0],
        scope='Small model-fidelity check; not a compression search or end-to-end bootstrap test',
    )
    text = json.dumps(result, indent=2) + '\n'
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
