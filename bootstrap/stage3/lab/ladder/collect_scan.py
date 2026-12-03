"""Card 5.8, 2026-11-04, B1: the scan tests of the ladder's copy, collected.

Reads build/stage3-revamp/ladder/runs/scan.jsonl (scan_ladder.py) and, read
only, the records it is compared with:
  real scans: dpi/real/runs/reads.jsonl, job ['declared', name] (the reader
    as it stands at the scan's dpi; wall_total_s perf_counter, proc_total_s
    process time), dpi/real/ladder.json (the lab's 22 rungs 2.5 x 1.08^k on
    7 scans);
  renders: dpi/decode.json conditions[name].page1, else dpi/runs/seed.jsonl
    which='truth' page1 (the reader from the true pitch; seconds = wall,
    time.time), dpi/lock.json ladder (the first round's 22 rungs) and
    ladder_low (8 rungs 2.31 .. 1.35 px) where they hold the image.
Writes build/stage3-revamp/ladder/scan.json and scan_tables.md.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/ladder/collect_scan.py
"""
import ast
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DPI = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi')
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'ladder')
JSONL = os.path.join(OUT, 'runs', 'scan.jsonl')
import sys  # noqa: E402
sys.path.insert(0, HERE)
from scan_ladder import REAL, RENDERS  # noqa: E402

LOW_PX = 2.5      # 'below 2.5 px': the rungs the lab never tried


def load():
    recs = {}
    for ln in open(JSONL):
        r = json.loads(ln)
        recs[r['name']] = r                      # the last record of a name counts
    declared = {}
    for ln in open(os.path.join(DPI, 'real', 'runs', 'reads.jsonl')):
        r = json.loads(ln)
        if r['_job'][0] == 'declared':
            declared[r['_job'][1]] = r
    lad_real = json.load(open(os.path.join(DPI, 'real', 'ladder.json')))['scans']
    dec = json.load(open(os.path.join(DPI, 'decode.json')))['conditions']
    seed = {}
    for ln in open(os.path.join(DPI, 'runs', 'seed.jsonl')):
        r = json.loads(ln)
        if r.get('which') == 'truth':
            seed[r['name']] = r
    lock = json.load(open(os.path.join(DPI, 'lock.json')))
    for ln in open(os.path.join(DPI, 'round2', 'runs', 'fp_read.jsonl')):   # round two's crops, floor 3
        r = json.loads(ln)                                                  # = the reader as it stands
        if r.get('_job', [None])[0] == 'crop' and r.get('floor') == 3 and r['name'] not in seed:
            p = r['page1'] if isinstance(r['page1'], dict) else ast.literal_eval(r['page1'])
            seed[r['name']] = dict(page1=dict(placed=p.get('placed', 0), certified=p.get('certified', 0),
                                              decoded=p.get('decoded'), seconds=p.get('wall_s'),
                                              proc_s=p.get('proc_s'), line=p.get('line')),
                                   _src="dpi/round2/runs/fp_read.jsonl ['crop', %s, 3] page1" % r['name'])
    return recs, declared, lad_real, dec, seed, lock


def baseline(name, kind, declared, dec, seed):
    if kind == 'real':
        r = declared.get(name)
        if not r:
            return None
        return dict(source="dpi/real/runs/reads.jsonl ['declared', %s]" % name, dpi=r['seed_dpi'],
                    placed=r['placed'], certified=r['certified'], decoded=r.get('decoded'),
                    wall_s=r['wall_total_s'], cpu_s=r['proc_total_s'], outcome=r['outcome'], line=r['line'])
    if name in dec:
        p, src = dec[name]['page1'], 'dpi/decode.json conditions.%s.page1' % name
    elif name in seed:
        p = seed[name]['page1']
        src = seed[name].get('_src', "dpi/runs/seed.jsonl which=truth %s page1" % name)
    else:
        return None
    return dict(source=src, placed=p.get('placed', 0), certified=p.get('certified', 0), decoded=p.get('decoded'),
                wall_s=p.get('seconds'), cpu_s=p.get('proc_s'), state=p.get('state'), line=p.get('line'))


def lab(name, kind, lad_real, lock):
    out = {}
    if kind == 'real' and name in lad_real:
        s = lad_real[name]
        out['real_ladder'] = dict(source='dpi/real/ladder.json scans.%s' % name, rungs='2.5 x 1.08^k, k < 22',
                                  first_cert_rung=s['first_cert_rung'], first_cert_pitch=s['first_cert_pitch'],
                                  nearest_rung=s['nearest_rung'], n_cert_rungs=s['n_cert_rungs'],
                                  n_lattice_rungs=s['n_lattice_rungs'], ladder_s=s['ladder_s'],
                                  job_cpu_s=s.get('job_cpu_s'))
    if kind == 'render':
        for key, rungs in (('ladder', '2.5 x 1.08^k, k < 22'), ('ladder_low', '2.5 / 1.08^(k+1), k < 8')):
            s = lock.get(key, {}).get(name)
            if s and s.get('first_cert_rung', 'x') != 'x':
                out[key] = dict(source='dpi/lock.json %s.%s' % (key, name), rungs=rungs,
                                first_cert_rung=s['first_cert_rung'], first_cert_pitch=s['first_cert_pitch'],
                                nearest_rung=s['nearest_rung'], n_cert_rungs=s['n_cert_rungs'],
                                cert_rungs=s.get('cert_rungs'), n_lattice_rungs=s.get('n_lattice_rungs'),
                                ladder_s=s['ladder_s'], stop_at_first_s=s.get('stop_at_first_s'))
    return out


def verdict(r, b):
    """Does the ladder read what the reader as it stands reads?"""
    if b is None:
        return 'no baseline'
    lp, lc, bp, bc = r['placed'], r['certified'], b['placed'] or 0, b['certified'] or 0
    if bc == 0 and lc == 0:
        return 'neither certifies (both read nothing)' if lp == 0 and bp == 0 else \
            'neither certifies (placed %d vs %d)' % (lp, bp)
    if lc == 0:
        return 'NO: the reader as it stands certifies %d, the ladder none' % bc
    if bc == 0:
        return 'MORE: the ladder certifies %d, the reader as it stands none' % lc
    if lp == bp and lc == bc:
        return 'same (placed %d, certified %d)' % (lp, lc)
    return 'differs: placed %d vs %d, certified %d vs %d' % (lp, bp, lc, bc)


def main():
    recs, declared, lad_real, dec, seed, lock = load()
    rows, missing = [], []
    for name in REAL + RENDERS:
        r = recs.get(name)
        if r is None or r.get('line') is None and r.get('error'):
            missing.append(dict(name=name, error=(r or {}).get('error')))
            continue
        b = baseline(name, r['kind'], declared, dec, seed)
        rank_px = {x['k']: x['p'] for x in r['rank']}
        first = r['ranked_order'][0] if r['ranked_order'] else None
        pl = r['placing']
        before = r.get('before_placing') or {}
        row = dict(
            name=name, kind=r['kind'], cls=r['cls'], size_hw=r['size_hw'], truth_pitch=r['truth_pitch'],
            first_ranked_rung=first, first_ranked_pitch=rank_px.get(first),
            first_ranked_score=next((x['score'] for x in r['rank'] if x['k'] == first), None),
            nearest_rung=r.get('nearest_rung'), nearest_rung_pitch=r.get('nearest_rung_pitch'),
            nearest_rank=r.get('nearest_rank'),
            nearest_score=next((x['score'] for x in r['rank'] if x['k'] == r.get('nearest_rung')), None),
            ranked_order=r['ranked_order'], tried=r['tried'], rungs_tried=r['rungs_tried'],
            order_matches_tried=r['order_matches_tried'], n2_events=r['n2_events'],
            rung_detail=[{k: v for k, v in x.items() if k not in ('track_list', 'places')} |
                         dict(places=[{k: v for k, v in p.items() if k != 'blocks'} for p in x['places']])
                         for x in r['rungs']],
            placing=pl, rungs_before_placing=before.get('rungs'), before_placing_cpu_s=before.get('cpu'),
            before_placing_wall_s=before.get('wall'),
            placed=r['placed'], decoded=r['decoded'], certified=r['certified'], d16=r['d16'],
            state=r.get('state'), line=r['line'], printed=r['printed'],
            sweep=r['sweep'], lock=r['lock'], place=r['times']['place'], decode=r['decode_s'],
            wall_s=r['wall_s'], cpu_s=r['cpu_s'], job_wall_s=r.get('job_wall_s'), job_cpu_s=r.get('job_cpu_s'),
            baseline=b, lab=lab(name, r['kind'], lad_real, lock),
            verdict=verdict(r, b),
            rank=r['rank'])
        row['low_rungs'] = [x for x in r['rank'] if x['p'] < LOW_PX]
        rows.append(row)
    summary = summarize(rows)
    doc = dict(made=time.strftime('%Y-%m-%d %H:%M'),
               source='build/stage3-revamp/ladder/runs/scan.jsonl (lab/ladder/scan_ladder.py)',
               copy='bootstrap/stage3/lab/ladder/c_ladder.py behind build/sheets/stage1/upper/b.py[:s2]',
               ladder='LADDER_P0 x 1.08^k, k < LADDER_K (1.4, 29): 1.4 .. 12.08 px',
               clocks='wall perf_counter, cpu time.process_time of the worker; baselines: real perf_counter/'
                      'process_time, renders wall (time.time) only',
               processes=3, missing=missing, summary=summary, images=rows)
    json.dump(doc, open(os.path.join(OUT, 'scan.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'scan_tables.md'), 'w').write(tables(rows, summary, missing))
    print(tables(rows, summary, missing))


def summarize(rows):
    s = dict(n=len(rows))
    s['first_is_nearest'] = sum(r['first_ranked_rung'] == r['nearest_rung'] for r in rows)
    s['placed_any'] = sum(r['placed'] > 0 for r in rows)
    s['certified_any'] = sum(r['certified'] > 0 for r in rows)
    s['baseline_certified_any'] = sum((r['baseline'] or {}).get('certified', 0) > 0 for r in rows)
    s['reads_what_baseline_reads'] = sum(
        ((r['certified'] > 0) == ((r['baseline'] or {}).get('certified', 0) > 0)) for r in rows)
    s['placed_on_first_rung'] = sum(r['placing'] is not None and r['placing']['order'] == 0 for r in rows)
    s['order_matches_tried_all'] = all(r['order_matches_tried'] for r in rows)
    s['d16_events'] = [r['name'] for r in rows if r['d16']]
    s['n2_events_total'] = sum(r['n2_events'] for r in rows)
    s['verdicts'] = {r['name']: r['verdict'] for r in rows}
    return s


def f(x, nd=1):
    if x is None:
        return '-'
    if isinstance(x, float):
        return ('%.' + str(nd) + 'f') % x
    return str(x)


def tables(rows, s, missing):
    L = ['# Card 5.8 B1: the ladder copy on scans and renders (scan_ladder.py)', '',
         'Ladder 1.4 x 1.08^k, k < 29; ranker = the coarse sweep at the page centre; N2, D16. '
         'One fresh Receiver per image; 3 worker processes. Seconds: cpu = process time of the worker, '
         'wall = perf_counter. Baseline: real = reads.jsonl "declared" (the reader as it stands at the '
         'scan\'s dpi, cpu/wall); renders = decode.json / seed.jsonl truth-seed page 1 (wall only).', '',
         '## Per image', '',
         '| image | truth px | 1st ranked k (px) | nearest k (px) | rank of nearest | rungs tried | N2 | '
         'placing k | lattice px (err %) | sweep cpu s | lock cpu s | place cpu s | decode cpu s | '
         'placed/cert | D16 | read cpu s | read wall s | as it stands placed/cert | as it stands s | lab ladder |',
         '|' + '---|' * 20]
    for r in rows:
        b = r['baseline'] or {}
        pl = r['placing']
        lab_ = r['lab']
        if 'real_ladder' in lab_:
            lb = 'k%s %s px (%s s)' % (lab_['real_ladder']['first_cert_rung'], lab_['real_ladder']['first_cert_pitch'],
                                       lab_['real_ladder']['ladder_s'])
        elif 'ladder' in lab_ or 'ladder_low' in lab_:
            parts = []
            for key in ('ladder', 'ladder_low'):
                if key in lab_:
                    parts.append('%s: %s' % (key, 'none' if lab_[key]['first_cert_rung'] is None else
                                             '%s px' % lab_[key]['first_cert_pitch']))
            lb = '; '.join(parts)
        else:
            lb = '-'
        bs = '%s/%s' % (f(b.get('wall_s')), f(b.get('cpu_s'))) if b.get('cpu_s') is not None else f(b.get('wall_s'))
        L.append('| %s | %s | %s (%s) | %s (%s) | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s/%s | %s | %s | %s | %s/%s | %s | %s |' % (
            r['name'], f(r['truth_pitch'], 3), r['first_ranked_rung'], f(r['first_ranked_pitch'], 3),
            r['nearest_rung'], f(r['nearest_rung_pitch'], 3), r['nearest_rank'], r['rungs_tried'], r['n2_events'],
            '-' if not pl else pl['k'], '-' if not pl else '%.4f (%+.2f)' % (pl['pitch'], pl['pitch_err_pct']),
            f(r['sweep']['cpu']), f(r['lock']['cpu']), f(r['place']['cpu']), f(r['decode']['cpu']),
            r['placed'], r['certified'], 'yes' if r['d16'] else '-', f(r['cpu_s']), f(r['wall_s']),
            b.get('placed', '-'), b.get('certified', '-'), bs, lb))
    L += ['', 'Baseline seconds: real "wall/cpu", renders wall.', '', '## Verdict and the cost of the order', '',
          '| image | verdict | rungs before the placing one | their cpu s | their wall s | ranker sweep cpu s | rungs tried (k, order) |',
          '|---|---|---|---|---|---|---|']
    for r in rows:
        L.append('| %s | %s | %s | %s | %s | %s | %s |' % (
            r['name'], r['verdict'], f(r['rungs_before_placing']), f(r['before_placing_cpu_s']),
            f(r['before_placing_wall_s']), f(r['sweep']['rank_cpu']),
            ', '.join('%d%s' % (x['k'], {'placed': '+', 'N2': 'N2', 'exhausted': 'x'}.get(x['ending'], '?'))
                      for x in r['rung_detail'])))
    L += ['', '(+ placed, N2 two lattices placed nothing, x the nine start points exhausted.)', '',
          '## Rungs tried, per image', '']
    for r in rows:
        L.append('- %s: ' % r['name'] + '; '.join(
            'k%d %.3f px: %d tracks, %d lattices, %d placed nothing, %s, %.1f s cpu%s' % (
                x['k'], x['p'], x['tracks'], x['lattices_found'], x['lattices_placed_nothing'], x['ending'],
                x['cpu'], ''.join(' [lattice %.4f px placed %d]' % (p['pitch'], p['placed']) for p in x['places']))
            for x in r['rung_detail']))
    L += ['', '## Sweep scores below 2.5 px (the ranker\'s key, r[3] at the best angle), in full', '',
          '| image | truth px | ' + ' | '.join('k%d' % k for k in range(12)) + ' |',
          '|' + '---|' * 14]
    low = [r for r in rows if r['name'] in ('b_300', 'c_300', 'area_300', 'area_400', 'plain_300', 'plain_400')]
    for r in rows:
        sc = {x['k']: x for x in r['rank']}
        if r in low or r['name'] in ('a_600', 'b_600', 'plain_600'):
            L.append('| %s | %s | ' % (r['name'], f(r['truth_pitch'], 3)) + ' | '.join(
                f(sc[k]['score'], 3) for k in range(12)) + ' |')
    L += ['', 'Rung pitches: ' + ', '.join('k%d %.3f' % (k, 1.4 * 1.08 ** k) for k in range(12)) + '.', '',
          'Full rank rows of the low images (k, px, score, best angle, variance, cpu s):', '']
    for r in low:
        L.append('- %s (truth %s px): ' % (r['name'], f(r['truth_pitch'], 3)) + '; '.join(
            'k%d %.3f %s %s° var %.4g %.2fs' % (x['k'], x['p'], f(x['score'], 3), x.get('angle_deg', '-'),
                                                 x.get('var') or 0, x['cpu'])
            for x in r['rank']) + '; order: ' + ', '.join(map(str, r['ranked_order'])))
    L += ['', '## Summary', '', '```', json.dumps(s, indent=1), '```']
    if missing:
        L += ['', 'Missing: ' + ', '.join(m['name'] for m in missing)]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    main()
