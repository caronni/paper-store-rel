"""Card 5.8: run a c.py form as b.py writes it (the chain's slice b.py[:S2] in
front), as a program, its prompt fed one scan; the folder it writes d.py and
d.ata into is build/stage3-revamp/dpi/proto_price/run-<tag>/.  Checks that
the hand-minified form priced by proto_price.py reads.

  cd WORKTREE && env/bin/python bootstrap/stage3/lab/dpi/proto_min_run.py FORM.py IMAGE DPI TAG
"""
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
form, image, dpi, tag = sys.argv[1:5]
b = json.load(open(os.path.join(BOOT, 'build/sheets/stage1/upper/build.json')))
pre = open(os.path.join(BOOT, 'build/sheets/stage1/upper/b.py'), 'rb').read()[:b['s2']]
run = os.path.join(BOOT, 'build/stage3-revamp/dpi/proto_price', 'run-' + tag)
os.makedirs(run, exist_ok=True)
os.chdir(run)
sys.stdin = io.StringIO('%s %s\n\n' % (image, dpi))
t = time.time()
exec(compile(pre + open(form, 'rb').read(), form, 'exec'), {'__name__': '__main__'})
print('\nwall %.1f s; files: %s' % (time.time() - t, sorted(os.listdir(run))))
