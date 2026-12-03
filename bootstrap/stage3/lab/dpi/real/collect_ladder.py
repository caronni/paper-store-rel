"""Card 5.8 on real scans, phase B2 step 3: the summaries of ladder_real.py
and variants_real.py.

  runs/ladder.jsonl   -> build/stage3-revamp/dpi/real/ladder.json
  runs/variants.jsonl -> build/stage3-revamp/dpi/real/variants.json

Ladder, per scan: the first rung that certifies and its trial pitch, the rung
nearest the truth (log distance, runs.ladder_one's rule) and whether it
certifies, the rungs that certify, the false lattices (rungs where
find_lattice gave a lattice and no tile certified, with what happened on
them), the seconds to the first certifying rung in ladder order and the
whole ladder's, the job's wall and process time.

Variants, per job: placed, decoded, certified, wall and process time of the
read, the cpu split, the counts (dpi passes, lattice candidates, lattices,
first-tile searches), the dpi passes (pitch, candidates, lattices), the dpi
retry lines, the progress line; per scan, every variant against 'orig'.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/collect_ladder.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
LJ = os.path.join(OUT, 'runs', 'ladder.jsonl')
VJ = os.path.join(OUT, 'runs', 'variants.jsonl')
ORDER = ('a_1200', 'b_1200', 'a_600', 'b_600', 'd01_600', 'b_300', 'c_300')


def lines(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def ladder():
    R = {}
    for r in lines(LJ):
        if 'error' not in r:
            R[r['name']] = r
    per = {}
    for n in [x for x in ORDER if x in R] + sorted(set(R) - set(ORDER)):
        r = R[n]
        rows = r['rungs']
        false = [dict(rung=x['rung'], trial_pitch=x['trial_pitch'], lattice_pitch=round(x['pitch'], 4),
                      lattice_err_pct=x.get('pitch_err_pct'), tile_found=x.get('tile_found'),
                      tile_placed=x.get('tile_placed'), word_err=x.get('word_err'), rot=x.get('rot'),
                      counter=x.get('counter'), t_total=x['t_total'])
                 for x in rows if x['lattice'] and not x['certified']]
        cert = [dict(rung=x['rung'], trial_pitch=x['trial_pitch'], lattice_pitch=round(x['pitch'], 4),
                     lattice_err_pct=x.get('pitch_err_pct'), rot=x.get('rot'), counter=x.get('counter'),
                     block=x.get('block'), word_err=x.get('word_err'), t_total=x['t_total'])
                for x in rows if x['certified']]
        per[n] = dict(cls=r['cls'], truth_pitch=r['truth_pitch'],
                      first_cert_rung=r['first_cert_rung'], first_cert_pitch=r['first_cert_pitch'],
                      first_cert_over_truth=None if r['first_cert_pitch'] is None else
                      round(r['first_cert_pitch'] / r['truth_pitch'], 4),
                      nearest_rung=r['nearest_rung'], nearest_rung_pitch=r['nearest_rung_pitch'],
                      nearest_rung_certified=r['nearest_rung_certified'],
                      n_cert_rungs=r['n_cert_rungs'], cert_rungs=r['cert_rungs'], certified=cert,
                      n_lattice_rungs=r['n_lattice_rungs'], lattice_rungs=[x['rung'] for x in rows if x['lattice']],
                      n_false_lattices=len(false), false_lattices=false,
                      seconds_to_first_cert=r['stop_at_first_s'], ladder_s=r['ladder_s'], t_read=r['t_read'],
                      job_wall_s=r.get('job_wall_s'), job_cpu_s=r.get('job_cpu_s'),
                      rung_seconds=[x['t_total'] for x in rows])
    out = dict(source=os.path.relpath(LJ, BOOT), runner='bootstrap/stage3/lab/dpi/real/ladder_real.py',
               rungs='runs.RUNGS = 2.5*1.08^k, k=0..21', clock='rung seconds: wall (time.time) inside ladder_one; '
               'job_wall_s perf_counter, job_cpu_s process_time of the worker',
               missing=[x for x in ORDER if x not in R], scans=per)
    json.dump(out, open(os.path.join(OUT, 'ladder.json'), 'w'), indent=1)
    return out


def variants():
    R = {}
    for r in lines(VJ):
        if '_fail' not in r:
            R[(r['scan'], r['variant'])] = r
    per = {}
    for (s, v), r in R.items():
        per.setdefault(s, {})[v] = dict(
            placed=r['placed'], decoded=r['decoded'], certified=r['certified'], closed=r['closed'],
            wall_s=r['wall'], cpu_s=r['cpu'], cpu_split=r['cpu_split'], counts=r['counts'],
            passes=[dict(pitch=P['pitch'], dpi=round(200 * P['pitch'], 1), candidates=len(P['cands']),
                         lattices=sum(c['accepted'] for c in P['cands']),
                         lattice_pitches=[round((c['la'] + c['lb']) / 2, 4) for c in P['cands'] if c['accepted']],
                         lattice_angles=[c['angle_deg'] for c in P['cands'] if c['accepted']],
                         placed=[c['place']['placed'] for c in P['cands'] if 'place' in c])
                    for P in r['passes']],
            fallback=r['fallback'], line=r['line'], error=r['error'],
            decode_wall_s=round(sum(d[3] for d in r['decode']), 2),
            job_wall_s=r['job_wall_s'], job_cpu_s=r['job_cpu_s'], load_cpu_s=r['load_cpu_s'],
            volume_state=r.get('volume_state'))
    cmp_ = {}
    for s, vv in per.items():
        if 'orig' not in vv:
            continue
        o = vv['orig']
        for v, x in vv.items():
            if v == 'orig':
                continue
            cmp_.setdefault(s, {})[v] = dict(
                certified=[o['certified'], x['certified']], lost_certified=o['certified'] - x['certified'],
                placed=[o['placed'], x['placed']], wall_s=[o['wall_s'], x['wall_s']],
                cpu_s=[o['cpu_s'], x['cpu_s']], cpu_delta_s=round(x['cpu_s'] - o['cpu_s'], 2),
                cpu_ratio=round(x['cpu_s'] / o['cpu_s'], 4) if o['cpu_s'] else None,
                coarse_cpu=[o['cpu_split']['coarse'], x['cpu_split']['coarse']],
                candidates=[o['counts']['candidates'], x['counts']['candidates']])
    out = dict(source=os.path.relpath(VJ, BOOT), runner='bootstrap/stage3/lab/dpi/real/variants_real.py',
               read='harness.read_instrumented at dpi = 200 x truth pitch_px, fresh Receiver, one page',
               variants={'orig': 'c_readable.py as it stands', 'N2+D16': harness_note('N2+D16'),
                         'wide': 'coarse angle search -20..20 deg (orig -10..10), 0.5 deg apart'},
               clock='wall perf_counter, cpu process_time of the worker process', scans=per, against_orig=cmp_)
    json.dump(out, open(os.path.join(OUT, 'variants.json'), 'w'), indent=1)
    return out


def harness_note(v):
    return ('N2: a dpi pass ends after two lattices placed nothing; D16: a page\'s decoding ends once 16 tiles '
            'tried with none certified')


def main():
    L = ladder()
    for n, r in L['scans'].items():
        print('%-8s truth %.3f first cert rung %s (%s px) nearest %s (%s) cert %s; %d certify %s; '
              'false lattices %d %s; to first %s s, ladder %s s, cpu %s s' % (
                  n, r['truth_pitch'], r['first_cert_rung'], r['first_cert_pitch'], r['nearest_rung'],
                  r['nearest_rung_pitch'], r['nearest_rung_certified'], r['n_cert_rungs'], r['cert_rungs'],
                  r['n_false_lattices'], [x['rung'] for x in r['false_lattices']], r['seconds_to_first_cert'],
                  r['ladder_s'], r['job_cpu_s']))
    V = variants()
    for s, vv in V['scans'].items():
        for v, x in vv.items():
            print('%-8s %-7s placed %d cert %d wall %.1f cpu %.1f cand %d passes %d split %s' % (
                s, v, x['placed'], x['certified'], x['wall_s'], x['cpu_s'], x['counts']['candidates'],
                x['counts']['passes'], json.dumps(x['cpu_split'])))


if __name__ == '__main__':
    main()
