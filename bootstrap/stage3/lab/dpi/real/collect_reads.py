"""Card 5.8 on real scans, phase B1: collect reads_real.py's JSONL into
build/stage3-revamp/dpi/real/reads.json:
  table      scan x job: placed, certified, outcome, wall and process time,
             dpi given, the lattice that placed (la/lb/angle/skew), turn, the
             dpi passes with their times, the line;
  baselines  truth.json's Oct 23 and Oct 26 rows beside the declared read
             (and the default read where the baseline was a wrong-dpi read);
  deltas     each seeded read (e1seed, troughseed) and the default read
             against the declared read: certified and wall/process seconds;
  failures   every read that placed nothing or certified fewer than placed:
             what the reader said (the line and every printed line);
  summary    counts by job.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/collect_reads.py
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reads_real as RR                               # noqa: E402

KINDS = RR.KINDS


def load():
    recs = {}
    for ln in open(RR.JSONL):
        r = json.loads(ln)
        if 'traceback' in r:
            continue
        recs[tuple(r['_job'])] = r                     # the last line of a job wins
    return recs


def row(r):
    lat = r.get('lattice')
    return dict(dpi_given=r.get('dpi_given'), seed_pitch=r.get('seed_pitch'), placed=r.get('placed'),
                decoded=r.get('decoded'), certified=r.get('certified'), outcome=r.get('outcome'),
                error=r.get('error'), wall_s=r.get('wall_total_s'), proc_s=r.get('proc_total_s'),
                turn=r.get('turn'), page=r.get('page'),
                la=lat and lat['la'], lb=lat and lat['lb'], angle_deg=lat and lat['angle_deg'],
                skew_deg=lat and lat['skew_deg'], lattice_pass_dpi=lat and lat['pass_dpi'],
                n_candidates=r.get('n_candidates'), n_cand_lattices=r.get('n_cand_lattices'),
                lattices_to_place_page=len(r.get('place_pages', [])),
                passes=r.get('dpi_passes'), line=r.get('line'),
                volume=r.get('volume'), payload=r.get('payload'))


def main():
    T = RR.truth()
    base = json.load(open(os.path.join(RR.OUT, 'truth.json')))['baselines']
    recs = load()
    table, deltas, failures = {}, {}, []
    for name in sorted(T, key=lambda n: (T[n]['print'], T[n]['dpi'], n)):
        table[name] = {k: row(recs[(k, name)]) for k in KINDS if (k, name) in recs}
        d = table[name].get('declared')
        for k in ('e1seed', 'troughseed', 'default'):
            s = table[name].get(k)
            if d and s:
                deltas.setdefault(name, {})[k] = dict(
                    certified=s['certified'] - d['certified'], placed=s['placed'] - d['placed'],
                    wall_s=round(s['wall_s'] - d['wall_s'], 2), proc_s=round(s['proc_s'] - d['proc_s'], 2),
                    wall_ratio=round(s['wall_s'] / d['wall_s'], 3) if d['wall_s'] else None)
        for k, x in table[name].items():
            if not x['placed'] or x['certified'] < x['placed'] or x['error']:
                r = recs[(k, name)]
                failures.append(dict(name=name, kind=k, placed=x['placed'], certified=x['certified'],
                                     outcome=x['outcome'], error=x['error'], line=x['line'],
                                     printed=r.get('printed'), wall_s=x['wall_s'], proc_s=x['proc_s'],
                                     passes=x['passes'],
                                     cand_lattices=[{q: c[q] for q in ('pass_dpi', 'p', 'la', 'lb', 'angle_deg')}
                                                    for c in r.get('candidates', []) if 'la' in c],
                                     place_pages=[{q: p.get(q) for q in ('pass_dpi', 'placed', 'la', 'lb',
                                                                         'angle_deg', 's')}
                                                  for p in r.get('place_pages', [])]))
    o23, o26 = base['oct23']['rows'], base['oct26']['rows']
    vs = {}
    for name in table:
        b = dict(oct23=o23.get(name), oct26=o26.get(name))
        if any(b.values()):
            vs[name] = dict(baseline=b, today={k: dict(dpi_given=x['dpi_given'], placed=x['placed'],
                                                       certified=x['certified'], wall_s=x['wall_s'],
                                                       proc_s=x['proc_s'])
                                               for k, x in table[name].items()})
    summ = {}
    for k in KINDS:
        xs = [(n, t[k]) for n, t in table.items() if k in t]
        summ[k] = dict(reads=len(xs), placed_any=sum(1 for _, x in xs if x['placed']),
                       placed_840=sum(1 for _, x in xs if x['placed'] == 840),
                       certified_840=sum(1 for _, x in xs if x['certified'] == 840),
                       certified_total=sum(x['certified'] for _, x in xs),
                       wall_total_s=round(sum(x['wall_s'] or 0 for _, x in xs), 1),
                       proc_total_s=round(sum(x['proc_s'] or 0 for _, x in xs), 1),
                       not_placed=[n for n, x in xs if not x['placed']])
    expected = len(RR.jobs_all())
    out = dict(made=time.strftime('%Y-%m-%d %H:%M:%S'), jsonl=RR.JSONL, jobs_expected=expected,
               jobs_recorded=len(recs), missing=[j for j in RR.jobs_all() if tuple(j) not in recs],
               note='declared = the scan dpi (300/600/1200), print a included (its 96.3 % left to the '
                    'trial factors); default = read_scan(path, 1200) with the retry; seeded reads have the '
                    'retry removed (rf_harness.load(retry=False)).',
               summary=summ, table=table, deltas_vs_declared=deltas, vs_baselines=vs, failures=failures)
    p = os.path.join(RR.OUT, 'reads.json')
    json.dump(out, open(p, 'w'), indent=1)
    print('wrote %s: %d of %d jobs' % (p, len(recs), expected))
    hdr = '%-9s' + ' | %-34s' * len(KINDS)
    print(hdr % (('scan',) + KINDS))
    for name, t in table.items():
        cells = []
        for k in KINDS:
            x = t.get(k)
            cells.append('-' if not x else '%d/%d %.0fs w %.0fs p %s' % (
                x['certified'], x['placed'], x['wall_s'], x['proc_s'],
                '' if x['la'] is None else '%.4f/%.4f' % (x['la'], x['lb'])))
        print(hdr % ((name,) + tuple(cells)))
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
