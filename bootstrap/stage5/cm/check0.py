"""check0.py -- dec_e.py at cfg 0 codes exactly as stage 4's union-7p: the encoder
derived from bootstrap/stage4/d_decoder.py (self-primed on its own file) and the
encoder derived from dec_e.py with L = that file's bytes give the same bytes.

  check0.py [N]      the py sample's first N bytes (default 16384)
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'bootstrap', 'r3', 'arch'))
import derive      # noqa: E402
import derive5     # noqa: E402
from bootstrap.stage5 import corpus  # noqa: E402

n = int(sys.argv[1]) if len(sys.argv) > 1 else 16384
data = corpus.sample('py', n)
d4 = os.path.join(ROOT, 'bootstrap', 'stage4', 'd_decoder.py')
t = time.time()
z4 = derive.make_encoder(d4)(data)
t4 = time.time() - t
t = time.time()
z5 = derive5.make_encoder(os.path.join(HERE, 'dec_e.py'))(data, open(d4, 'rb').read(), 0)
t5 = time.time() - t
print(f'stage4 {len(z4):,} B {t4:.1f} s; dec_e cfg 0 {len(z5):,} B {t5:.1f} s; identical {z4 == z5}')
