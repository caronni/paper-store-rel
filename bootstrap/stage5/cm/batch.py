"""batch.py -- run lab.py jobs, at most J at once (CM encodes are ~1.5 GB and one core each).

  batch.py JOBS.txt [--jobs 3]
JOBS.txt: one lab.py argument list per line ('#' lines skipped). Each job's
output is appended to bootstrap/build/stage5/logs/<JOBS basename>.log as it ends.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
LOGS = os.path.join(ROOT, 'bootstrap', 'build', 'stage5', 'logs')

jobs_file = sys.argv[1]
J = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 3
lines = [l.split() for l in open(jobs_file) if l.strip() and not l.startswith('#')]
os.makedirs(LOGS, exist_ok=True)
log = os.path.join(LOGS, os.path.splitext(os.path.basename(jobs_file))[0] + '.log')
env = dict(os.environ, PYTHONPATH='src:.')
running = []
with open(log, 'a') as lf:
    lf.write(f'# {time.strftime("%Y-%m-%d %H:%M:%S")} start {len(lines)} jobs, {J} at once\n')
    lf.flush()
    while lines or running:
        while lines and len(running) < J:
            a = lines.pop(0)
            p = subprocess.Popen([sys.executable, os.path.join(HERE, 'lab.py')] + a, cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            running.append((p, a, time.time()))
        time.sleep(2)
        for item in running[:]:
            p, a, t0 = item
            if p.poll() is not None:
                out = p.stdout.read()
                lf.write(f'## {" ".join(a)} rc {p.returncode} {time.time() - t0:.0f} s\n{out}')
                lf.flush()
                running.remove(item)
    lf.write(f'# {time.strftime("%Y-%m-%d %H:%M:%S")} done\n')
