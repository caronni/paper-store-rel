"""score.py: every list of the measurement scored (README, "Method").

Per untouched scan (truth: the lab's list as measure/e049_blind_steps/run_all.sh chooses it, the
joints reference its median over the other pages; `captures.lab_list`, `captures.joints_ref`):

  compare.py, lines only (its part 1), for the port's list, the mean-of-three list and the red
  reference's list against the lab: NAME.{port,mean3,red}.compare-lines.json; the red one is
  checked equal to the 'lines' block of scratch/e049-blind/NAME.compare.json (the T2 batch);
  score_steps.py at both thresholds (cell, spacing) for port-vs-lab and mean3-vs-lab (truth k 2),
  the spacing runs with --against-compare on compare.py's output of the same two lists, and for
  port-vs-mean3 (the mean-of-three list as the truth): NAME.{pair}.{cell,spacing}.score.json;
  the red list at spacing with --against-compare on the T2 batch's own compare.json.

Per healthy capture (the 14 twins and the ab lane's six): the port's list against an empty truth
is a direct count, since score_steps reads the truth's cell from its pitch block and a list with
no lines has none: lines and joints per axis by kind, the verdicts and the cost
(healthy.json).

Run from the worktree root:  PYTHONPATH=src:. env/bin/python -m measure.e049_steps_detector.score [--procs 4]
Writes scratch/e049-steps-detector/scores/.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import pathlib
import subprocess
import sys
import time

from measure.e049_steps_detector import captures as CAP
from measure.e049_steps_detector.check_lists import mean3_path

PY = sys.executable
SC = pathlib.Path(CAP.OUT) / 'scores'
LISTS = pathlib.Path(CAP.OUT) / 'lists'


def run(cmd, log):
    t = time.time()
    with open(log, 'w') as f:
        rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode
    return dict(cmd=cmd, rc=rc, log=str(log), wall_s=time.time() - t)


def jobs_for(dpi, n):
    name = CAP.scan_name(dpi, n)
    lab, _ = CAP.lab_list(dpi, n)
    ref = ','.join(f'{x:.3f}' for x in CAP.joints_ref(dpi, n))
    L = dict(port=str(LISTS / f'{name}.port.lines.json'), mean3=mean3_path(dpi, n),
             red=f'{CAP.RED}/{name}.blind.lines.json')
    first, second = [], []
    for who in ('port', 'mean3', 'red'):
        out = SC / f'{name}.{who}.compare-lines.json'
        first.append(([PY, 'measure/e049_blind_steps/compare.py', '--blind-lines', L[who], '--lab-lines', lab,
                       '--lab-joints-ref', ref, '--out', str(out)], SC / f'{name}.{who}.compare-lines.log'))
    for pair, (m, t, tk) in dict(port_lab=(L['port'], lab, ['--truth-k', '2']),
                                 mean3_lab=(L['mean3'], lab, ['--truth-k', '2']),
                                 port_mean3=(L['port'], L['mean3'], []),
                                 red_lab=(L['red'], lab, ['--truth-k', '2'])).items():
        for thr in ('cell', 'spacing'):
            if pair == 'red_lab' and thr == 'cell':
                continue
            out = SC / f'{name}.{pair}.{thr}.score.json'
            cmd = [PY, '-m', 'measure.e049_blind_steps.score_steps', '--measured', m, '--truth', t, '--out', str(out),
                   '--md', str(out).replace('.json', '.md'), '--label', name, '--threshold', thr] + tk
            if thr == 'spacing' and pair in ('port_lab', 'mean3_lab'):
                cmd += ['--against-compare', str(SC / f"{name}.{pair.split('_')[0]}.compare-lines.json")]
            if pair == 'red_lab':
                cmd += ['--against-compare', f'{CAP.RED}/{name}.compare.json']
            second.append((cmd, str(out).replace('.json', '.log')))
    return name, first, second


def kinds(L, blk):
    out = {}
    for l in L.get(blk, {}).get('lines', []):
        k = f"{l.get('cls', '?')}/{l.get('kind', '?')}"
        out[k] = out.get(k, 0) + 1
    return out


def healthy():
    H = {}
    for c in CAP.SETS['twins'] + CAP.SETS['ab']:
        p = LISTS / f"{c['name']}.port.lines.json"
        if not p.exists():
            H[c['name']] = dict(capture=c, missing=True, log=str(pathlib.Path(CAP.OUT) / 'logs' / f"port-{c['name']}.log"))
            continue
        L = json.loads(p.read_text())
        V = L['port_verdict']
        H[c['name']] = dict(
            capture=c, list=str(p), missing=False,
            lines={ax: L.get(ax, {}).get('count', len(L.get(ax, {}).get('lines', []))) for ax in ('rows', 'cols')},
            lines_by_kind={ax: kinds(L, ax) for ax in ('rows', 'cols')},
            joints={'cols': len(L.get('joints', {}).get('lines', [])), 'rows': len(L.get('joints_rows', {}).get('lines', []))},
            joints_by_kind={'cols': kinds(L, 'joints'), 'rows': kinds(L, 'joints_rows')},
            verdict=V, timing=L['timing'], shape_hw=L.get('scan_shape_hw'))
    return H


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--procs', type=int, default=4)
    a = ap.parse_args(argv)
    SC.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    J = [jobs_for(dpi, n) for dpi, n in CAP.JOBS]
    recs = []
    with cf.ThreadPoolExecutor(a.procs) as ex:
        recs += list(ex.map(lambda cl: run(*cl), [x for _, f, _ in J for x in f]))
        recs += list(ex.map(lambda cl: run(*cl), [x for _, _, s in J for x in s]))
    # the red reference rerun by compare.py, against the T2 batch's own output
    red = {}
    for dpi, n in CAP.JOBS:
        name = CAP.scan_name(dpi, n)
        mine = json.loads((SC / f'{name}.red.compare-lines.json').read_text())['lines']
        theirs = json.loads(pathlib.Path(f'{CAP.RED}/{name}.compare.json').read_text())['lines']
        red[name] = mine == theirs
    (SC / 'healthy.json').write_text(json.dumps(healthy(), indent=1))
    S = dict(wall_s=time.time() - t0, runs=recs, failed=[r for r in recs if r['rc'] != 0],
             red_compare_lines_equal_to_t2_batch=red,
             lab_lists={CAP.scan_name(d, n): dict(zip(('path', 'why'), CAP.lab_list(d, n))) for d, n in CAP.JOBS},
             joints_ref={CAP.scan_name(d, n): CAP.joints_ref(d, n) for d, n in CAP.JOBS})
    (SC / 'runs.json').write_text(json.dumps(S, indent=1))
    print(f"{len(recs)} runs, {len(S['failed'])} with rc != 0 ({[pathlib.Path(r['log']).name for r in S['failed']]}); "
          f"red compare.py lines equal to the T2 batch on {sum(red.values())} of {len(red)}; {S['wall_s']:.0f} s")
    return 0


if __name__ == '__main__':
    sys.exit(main())
