"""Card 5.8, second round: run a hand-minified c.py form as b.py writes it (the
chain's slice b.py[:S2] in front), as a program, its prompt fed one scan, to
check that the form priced by proto2_price.py reads (the first round's
proto_min_run.py, writing into the second round's folder instead).  The folder
it writes d.py and d.ata into is
build/stage3-revamp/dpi/round2/ll2_price/run-<tag>/; the program's output and
the wall and process times go to run-<tag>/out.txt.

  cd WORKTREE && env/bin/python bootstrap/stage3/lab/dpi/round2/min_run.py FORM.py IMAGE DPI TAG
"""
import contextlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
form, image, dpi, tag = sys.argv[1:5]
form = os.path.abspath(form)
b = json.load(open(os.path.join(BOOT, 'build/sheets/stage1/upper/build.json')))
pre = open(os.path.join(BOOT, 'build/sheets/stage1/upper/b.py'), 'rb').read()[:b['s2']]
run = os.path.join(BOOT, 'build/stage3-revamp/dpi/round2/ll2_price', 'run-' + tag)
os.makedirs(run, exist_ok=True)
os.chdir(run)
sys.stdin = io.StringIO('%s %s\n\n' % (image, dpi))
out = io.StringIO()
t, c = time.time(), time.process_time()
with contextlib.redirect_stdout(out):
    exec(compile(pre + open(form, 'rb').read(), form, 'exec'), {'__name__': '__main__'})
txt = out.getvalue() + '\nform %s\nimage %s dpi %s\nwall %.1f s process %.1f s; files: %s\n' % (
    form, image, dpi, time.time() - t, time.process_time() - c, sorted(os.listdir(run)))
open(os.path.join(run, 'out.txt'), 'w').write(txt)
print(txt)
