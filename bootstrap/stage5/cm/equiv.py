"""equiv.py -- the frozen dec_e.py codes exactly as the lab copy at the screened cfg:
encoder(final, cfg F) and encoder(lab copy, cfg A) give the same bytes on a group sample.

  equiv.py FINAL LAB GROUP F A [N]      N default 65536
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import derive5     # noqa: E402
from bootstrap.stage5 import corpus  # noqa: E402

final, lab, group, f, a = sys.argv[1:6]
n = int(sys.argv[6]) if len(sys.argv) > 6 else 65536
data = corpus.sample(group, n)
z1 = derive5.make_encoder(final)(data, b'', int(f))
z2 = derive5.make_encoder(lab)(data, b'', int(a))
print(f'{group} {n:,} B: {os.path.basename(final)} cfg {f} {len(z1):,} B, {os.path.basename(lab)} cfg {a} {len(z2):,} B, identical {z1 == z2}')
