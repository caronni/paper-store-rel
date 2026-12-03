"""sizes.py PRIMER_B_PY: the code-size cost of each first-tile scheme
(2026-11-09; the lab copy).  Run: `env/bin/python
bootstrap/stage3/lab/first_tile/sizes.py PATH/TO/b.py`.  Each scheme's
functions (from probe2.py) are appended to c_readable.py's text; the whole
is minified as the record's minify(src, True) does (python-minifier,
literals dropped, globals renamed), then sized raw, zlib-9, lzma and by the
chain's cm2 coder (bootstrap/typed/cm2_enc.py) with the given b.py as the
primer and the chain's orders (0,1,2,3,4,6).  The delta of a scheme is against the
base with today's search appended the same way (search_today), so every
scheme pays for exactly what replaces today's loop.
"""
import importlib.util
import inspect
import lzma
import re
import sys
import time
import zlib
from pathlib import Path

import python_minifier

ROOT = str(Path(__file__).resolve().parents[4])          # the worktree root
sys.path.insert(0, ROOT + '/bootstrap/typed')
import cm2_enc  # noqa: E402

SRC = open(ROOT + '/bootstrap/stage3/c_readable.py').read()
if len(sys.argv) != 2:
    sys.exit("usage: sizes.py PRIMER_B_PY   (the chain's b.py the cm2 price is taken under)")
PRIMER = open(sys.argv[1], 'rb').read()
ORDERS = (0, 1, 2, 3, 4, 6)

spec = importlib.util.spec_from_file_location('probe2', str(Path(__file__).with_name('probe2.py')))
p2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p2)
P2 = open(Path(__file__).with_name('probe2.py')).read()
GF = re.search(r'^GF_EXP = \[1\]\n.*?^GF_LOG = .*?$', P2, re.S | re.M).group(0) + '\n'


def src(*fns):
    return '\n\n'.join(inspect.getsource(f) for f in fns) + '\n'


def strip_doc(s):
    return re.sub(r'^\s*"""(?:.|\n)*?"""\n', '', s, flags=re.M)


SCHEMES = {
    'A today (search_today)': src(p2.sites_of, p2.search_today),
    'B low 11 bits': src(p2.sites_of, p2.search_low11),
    'C chase': src(p2.sites_of, p2.search_chase),
    'D nine readings': src(p2.sites_of, p2.square_delta, p2.on_page, p2.search_nine),
    'E bch': GF + src(p2.sites_of, p2.square_delta, p2.on_page, p2.bch_decode, p2.word_counter, p2.search_bch),
    'R block lattice (refine)': src(p2.sites_of, p2.search_today, p2.block_lattice),
    'R0 origin shift': src(p2.sites_of, p2.search_today, p2.shift_lattice),
    'Es/Et bch in todays scan': GF + src(p2.sites_of, p2.bch_decode, p2.word_counter, p2.search_bch_sorted),
}


def minify(s):
    return python_minifier.minify(s, remove_literal_statements=True, rename_globals=True) + '\n'


def sizes(text):
    b = text.encode()
    t = time.time()
    c = len(cm2_enc.encode(b, PRIMER, ORDERS))
    return dict(min=len(b), zlib=len(zlib.compress(b, 9)), lzma=len(lzma.compress(b, preset=9 | lzma.PRESET_EXTREME)),
                cm2=c, s=round(time.time() - t, 1))


base_text = SRC[:SRC.rindex('\nmain()')] + '\n'
rows = {}
for name, fns in SCHEMES.items():
    fns = strip_doc(fns)
    m = minify(base_text + '\n' + fns)
    rows[name] = (len(fns.encode()), sizes(m))
    print(name, 'raw fn bytes', rows[name][0], rows[name][1], flush=True)
ref = rows['A today (search_today)'][1]
print()
print(f'{"scheme":28s} {"raw fns":>8s} {"minified":>9s} {"zlib":>6s} {"lzma":>6s} {"cm2":>6s}   (deltas against A, the whole module)')
for name, (raw, r) in rows.items():
    print(f'{name:28s} {raw:8d} {r["min"] - ref["min"]:+9d} {r["zlib"] - ref["zlib"]:+6d} {r["lzma"] - ref["lzma"]:+6d} {r["cm2"] - ref["cm2"]:+6d}')
print(f'\nbase with A: minified {ref["min"]} B, zlib {ref["zlib"]}, lzma {ref["lzma"]}, cm2 {ref["cm2"]} (encode {ref["s"]} s)')
