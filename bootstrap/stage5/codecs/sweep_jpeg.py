"""sweep_jpeg.py -- run lab_jpeg over a list of knob settings, one line each.

  PYTHONPATH=src:. python bootstrap/stage5/codecs/sweep_jpeg.py "LR=4" "LR=16 LIM=127" ...
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for spec in sys.argv[1:]:
    r = subprocess.run([sys.executable, os.path.join(HERE, 'lab_jpeg.py')] + spec.split(), capture_output=True, text=True)
    lines = r.stdout.strip().split('\n')
    tot = [x for x in lines if x.startswith('TOTAL')]
    print('%-30s %s %s' % (spec, tot[0].split()[2] if tot else '?', lines[-1] if lines else r.stderr[-300:]), flush=True)
