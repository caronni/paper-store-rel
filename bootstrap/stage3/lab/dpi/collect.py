"""Card 5.8: lock.json and decode.json from runs.py's records, and the
markdown tables of the report (printed).

  python3 bootstrap/stage3/lab/dpi/collect.py
"""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'build', 'stage3-revamp', 'dpi'))
RUNS = os.path.join(OUT, 'runs')
BRIEF = ('plain', 'scaled', 'rotated', 'cropped', 'blurred/noisy', 'perspective', 'warp', 'simulated scans')
DECODE = ['plain_600', 'plain_900', 'plain_1200', 'plain_2400',
          'rotated_1200_+2', 'rotated_1200_-2', 'rotated_1200_+5', 'rotated_1200_-5',
          'rotated_1200_+10', 'rotated_1200_-10', 'rotated_1200_+15',
          'scaled_1200_1.05', 'scaled_1200_0.95',
          'crop_1200_half_centre', 'crop_1200_half_corner', 'crop_1200_quarter_centre', 'crop_1200_quarter_corner',
          'blurnoise_600_b1.0_n0', 'persp_1200_k2', 'persp_1200_k4', 'warp_1200_a1',
          'arch_p0', 'arch_p1', 'arch40_p0', 'arch40_p1']


def load(what):
    p = os.path.join(RUNS, what + '.jsonl')
    rows = {}
    if os.path.exists(p):
        for ln in open(p):
            r = json.loads(ln)
            if 'name' in r:
                rows[tuple(r['_job']) if isinstance(r['_job'], list) else r['_job']] = r
    return rows


def classes(names, T):
    order = list(BRIEF) + sorted({T[n]['cls'] for n in names} - set(BRIEF))
    return [c for c in order if any(T[n]['cls'] == c for n in names)]


def main():
    T = {r['name']: r for r in json.load(open(os.path.join(OUT, 'truth.json')))['images']}
    lad = {k: v for k, v in load('ladder').items()}
    seed = load('seed')
    md = []

    # ---------------------------------------------------------- the ladder
    lad_by = {r['name']: r for r in lad.values()}
    lock = dict(made=__import__('time').strftime('%Y-%m-%d %H:%M'), rungs_px=None, ladder={}, seed={},
                ladder_classes={}, seed_classes={})
    if lad_by:
        any_r = next(iter(lad_by.values()))
        lock['rungs_px'] = [r['trial_pitch'] for r in any_r['rungs']]
        lock['ladder'] = lad_by
        md.append('### Ladder (E3) per class: rungs 2.5..12.58 px, 22 rungs 8 % apart\n')
        md.append('| class | n | certify at some rung | nearest rung certifies | first rung = nearest | '
                  'median rungs certifying | median ladder s | max ladder s | median stop-at-first s | max stop-at-first s |')
        md.append('|---|---|---|---|---|---|---|---|---|---|')
        for c in classes(lad_by, T):
            rs = [r for r in lad_by.values() if r['cls'] == c]
            ok = [r for r in rs if r['first_cert_rung'] is not None]
            st = [r['stop_at_first_s'] for r in ok]
            row = dict(n=len(rs), certify_some=len(ok), nearest_certifies=sum(r['nearest_rung_certified'] for r in rs),
                       first_is_nearest=sum(r['first_cert_rung'] == r['nearest_rung'] for r in ok),
                       median_cert_rungs=statistics.median([r['n_cert_rungs'] for r in rs]),
                       median_ladder_s=round(statistics.median([r['ladder_s'] for r in rs]), 1),
                       max_ladder_s=max(r['ladder_s'] for r in rs),
                       median_stop_s=round(statistics.median(st), 1) if st else None,
                       max_stop_s=max(st) if st else None)
            lock['ladder_classes'][c] = row
            md.append('| %s | %d | %d | %d | %d | %s | %s | %s | %s | %s |' % (
                c, row['n'], row['certify_some'], row['nearest_certifies'], row['first_is_nearest'],
                row['median_cert_rungs'], row['median_ladder_s'], row['max_ladder_s'], row['median_stop_s'],
                row['max_stop_s']))
        md.append('\n### Ladder per image\n')
        md.append('| image | truth px | nearest rung (px) cert | first cert rung (px) | rungs certifying | '
                  'rungs with a lattice | ladder s | stop-at-first s |')
        md.append('|---|---|---|---|---|---|---|---|')
        for c in classes(lad_by, T):
            for r in sorted((r for r in lad_by.values() if r['cls'] == c), key=lambda r: r['name']):
                md.append('| %s | %.4f | %d (%.3f) %s | %s | %s | %d | %.1f | %s |' % (
                    r['name'], r['truth_pitch'], r['nearest_rung'], r['nearest_rung_pitch'],
                    'yes' if r['nearest_rung_certified'] else 'no',
                    '-' if r['first_cert_rung'] is None else '%d (%.3f)' % (r['first_cert_rung'], r['first_cert_pitch']),
                    ','.join(map(str, r['cert_rungs'])) or '-', r['n_lattice_rungs'], r['ladder_s'],
                    '-' if r['stop_at_first_s'] is None else '%.1f' % r['stop_at_first_s']))

    # --------------------------------------------------------- the seeds
    tr = {k[0]: v for k, v in seed.items() if k[1] == 'truth'}
    e1 = {k[0]: v for k, v in seed.items() if k[1] == 'e1'}
    for n in sorted(set(tr) | set(e1)):
        a, b = tr.get(n), e1.get(n)
        rec = dict(cls=T[n]['cls'], truth_pitch=T[n]['pitch_px'])
        for tag, r in (('truth', a), ('e1', b)):
            if r is None:
                continue
            p = r.get('page1') or {}
            rec[tag] = dict(seed_pitch=r.get('seed_pitch'), skipped=r.get('skipped'), placed=p.get('placed'),
                            certified=p.get('certified'), decoded=p.get('decoded'), seconds=p.get('seconds'),
                            fallback=p.get('fallback'), place_s=p.get('place_s'), line=p.get('line'),
                            error=p.get('error'), state=p.get('state'))
        if a and b:
            ct = a['page1'].get('certified', 0)
            cb = (b.get('page1') or {}).get('certified', 0)
            rec['e1_success'] = (cb >= 0.8 * ct) if ct else None
            rec['e1_success_no_fallback'] = (rec['e1_success'] and not (b.get('page1') or {}).get('fallback')) if ct else None
            rec['e1_err_pct'] = None if not b.get('seed_pitch') else round(100 * (b['seed_pitch'] / T[n]['pitch_px'] - 1), 3)
        lock['seed'][n] = rec
    if lock['seed']:
        md.append('\n### Lock from the seed per class (success: E1-seeded certifies >= 80 % of the truth-seeded run)\n')
        md.append('| class | n | truth-seeded certifies >0 | truth: median certified | E1 no estimate | '
                  'E1 success | of which without the dpi fallback | E1 fail | E1 used the dpi fallback | median s truth / E1 |')
        md.append('|---|---|---|---|---|---|---|---|---|---|')
        names = list(lock['seed'])
        for c in classes(names, T):
            rs = [lock['seed'][n] for n in names if lock['seed'][n]['cls'] == c and 'truth' in lock['seed'][n]
                  and 'e1' in lock['seed'][n]]
            if not rs:
                continue
            row = dict(n=len(rs), truth_ok=sum((r['truth']['certified'] or 0) > 0 for r in rs),
                       truth_median_cert=statistics.median([r['truth']['certified'] or 0 for r in rs]),
                       e1_none=sum(bool(r['e1'].get('skipped')) for r in rs),
                       e1_success=sum(r.get('e1_success') is True for r in rs),
                       e1_fail=sum(r.get('e1_success') is False for r in rs),
                       e1_success_nofb=sum(r.get('e1_success_no_fallback') is True for r in rs),
                       e1_fallback=sum(bool(r['e1'].get('fallback')) for r in rs),
                       med_s_truth=statistics.median([r['truth']['seconds'] or 0 for r in rs]),
                       med_s_e1=statistics.median([r['e1']['seconds'] or 0 for r in rs if r['e1'].get('seconds')] or [0]))
            lock['seed_classes'][c] = row
            md.append('| %s | %d | %d | %s | %d | %d | %d | %d | %d | %.1f / %.1f |' % (
                c, row['n'], row['truth_ok'], row['truth_median_cert'], row['e1_none'], row['e1_success'],
                row['e1_success_nofb'], row['e1_fail'], row['e1_fallback'], row['med_s_truth'], row['med_s_e1']))
        md.append('\n### Lock from the seed per image\n')
        md.append('| image | truth px | truth: placed / certified / s / fallback | E1 px (err) | '
                  'E1: placed / certified / s / fallback | E1 success |')
        md.append('|---|---|---|---|---|---|')
        for c in classes(names, T):
            for n in sorted(x for x in names if lock['seed'][x]['cls'] == c):
                r = lock['seed'][n]
                a, b = r.get('truth') or {}, r.get('e1') or {}

                def cell(x):
                    if not x:
                        return '-'
                    if x.get('skipped'):
                        return 'no estimate'
                    return '%s / %s / %s / %s' % (x.get('placed'), x.get('certified'), x.get('seconds'),
                                                  len(x.get('fallback') or []))
                md.append('| %s | %.4f | %s | %s | %s | %s |' % (
                    n, r['truth_pitch'], cell(a),
                    '-' if not b or not b.get('seed_pitch') else '%.4f (%+.2f %%)' % (b['seed_pitch'], r['e1_err_pct']),
                    cell(b), {True: 'yes', False: 'NO', None: '-'}[r.get('e1_success')]
                    + (' (fallback)' if r.get('e1_success') and not r.get('e1_success_no_fallback') else '')))
    lock['ladder_low'] = {r['name']: r for r in load('ladder_low').values()}
    lock['ladder_full'] = {r['name']: r for r in load('ladder_full').values()}
    ex = os.path.join(OUT, 'extras.json')
    extras = json.load(open(ex)) if os.path.exists(ex) else []
    lock['crop_floor'] = [e for e in extras if e['job'].startswith('cropsweep')]
    json.dump(lock, open(os.path.join(OUT, 'lock.json'), 'w'), indent=1)

    # -------------------------------------------------------- the decode
    dec = dict(made=lock['made'], record_sha256='3f96e5811d9d2dcd08777ee845aad363a8d221cb3d827e71e24b287a1a3738bd',
               record_bytes=201522, conditions={})
    md.append('\n### Decode to the volume (truth seed)\n')
    md.append('| condition | page 1: placed / certified / s | page 2: placed / certified / s | closes | '
              'payload bytes, SHA-256 = record |')
    md.append('|---|---|---|---|---|')
    for n in DECODE:
        r = tr.get(n)
        if r is None:
            md.append('| %s | (not run yet) | | | |' % n)
            continue
        p1, p2 = r.get('page1') or {}, r.get('page2') or {}
        pay = p1.get('payload') or p2.get('payload')
        dec['conditions'][n] = dict(cls=r['cls'], truth_pitch=r['truth_pitch'], page1={k: p1.get(k) for k in (
            'placed', 'certified', 'decoded', 'seconds', 'line', 'fallback', 'held', 'needed', 'state')},
            page2=None if not p2 else {k: p2.get(k) for k in (
                'placed', 'certified', 'decoded', 'seconds', 'line', 'fallback', 'held', 'needed', 'state')},
            page2_path=r.get('page2_path'), closed_from=r.get('closed_from'), K=r.get('K'),
            volume_state=r.get('volume_state'), payload=pay)
        md.append('| %s | %s / %s / %s | %s | %s | %s |' % (
            n, p1.get('placed'), p1.get('certified'), p1.get('seconds'),
            '-' if not p2 else '%s / %s / %s' % (p2.get('placed'), p2.get('certified'), p2.get('seconds')),
            r.get('closed_from') or 'not (%s)' % (r.get('volume_state') or 'no volume'),
            '-' if not pay else '%d, %s' % (pay['bytes'], 'yes' if pay['is_record'] else 'NO ' + pay['sha256'])))
    for e in extras:
        if e['job'] == 'plain_1200 page 2 alone':
            dec['plain_1200_page2_alone'] = {k: e.get(k) for k in ('path', 'placed', 'certified', 'decoded', 'seconds',
                                                                   'line', 'volume_state', 'payload')}
            pay = e.get('payload')
            md.append('| plain_1200 page 2 alone (r1200_p2.pgm) | %s / %s / %s | - | %s | %s |' % (
                e.get('placed'), e.get('certified'), e.get('seconds'), 'page 2 alone' if pay else 'not',
                '-' if not pay else '%d, %s' % (pay['bytes'], 'yes' if pay['is_record'] else 'NO')))
    json.dump(dec, open(os.path.join(OUT, 'decode.json'), 'w'), indent=1)
    print('\n'.join(md))


if __name__ == '__main__':
    main()
