"""tables_real.py: the full tables of the real-scan round, from the records only.

Reads truth.json, seeds.json, reads.json, ladder.json (runs/ladder.jsonl for
the per-rung detail), variants.json, proto.json and volume.json in
bootstrap/build/stage3-revamp/dpi/real/ and writes tables.md beside them:
every scan x every estimator, ranker key, read job, ladder rung, variant and
lattice reader. No number is computed here beyond formatting and simple sums.
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'build',
                   'stage3-revamp', 'dpi', 'real')
OUT = os.path.normpath(sys.argv[1] if len(sys.argv) > 1 else OUT)


def J(name):
    with open(os.path.join(OUT, name)) as f:
        return json.load(f)


def n(x):
    if x is None:
        return '-'
    if isinstance(x, int) and abs(x) >= 1000:
        return f'{x:,}'
    return str(x)


def f(x, d=2):
    if x is None:
        return '-'
    s = f'{x:,.{d}f}'
    return s


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    for r in rows:
        out.append('| ' + ' | '.join(str(c) for c in r) + ' |')
    return '\n'.join(out)


def main():
    truth, seeds, reads = J('truth.json'), J('seeds.json'), J('reads.json')
    ladder, variants = J('ladder.json'), J('variants.json')
    proto, volume = J('proto.json'), J('volume.json')
    L = []
    w = L.append
    w('# Real scans of the stand-in prints: the full tables\n')
    w('Written by bootstrap/stage3/lab/dpi/real/tables_real.py from the records '
      'in this folder (truth.json, seeds.json, reads.json, ladder.json and '
      'runs/ladder.jsonl, variants.json, proto.json, volume.json). Times in '
      'seconds; wall is perf_counter (time.time in the ladder), cpu/proc is '
      'the worker\'s process_time. The machine was shared throughout.\n')

    # catalogue
    w('## The scans\n')
    rows = []
    for im in truth['images']:
        rows.append([im['name'], im['print'], im['dpi'], im['scale'], im['pitch_px'],
                     f"{im['size_hw'][1]} x {im['size_hw'][0]}",
                     im['expected_turn'] if im['expected_turn'] is not None else '-',
                     im['sha256'][:12], 'ok' if truth['sha256_all_ok'] else '?'])
    w(table(['scan', 'print', 'dpi', 'scale', 'pitch px', 'W x H', 'expected turn',
             'sha256', 'sha'], rows) + '\n')
    names = [im['name'] for im in truth['images']]

    # seeds
    w('## The seeds: pitch px (error %), cpu s\n')
    ests = ['E1', 'e1min', 'e1mini', 'trough', 'troughmin', 'E2']
    rows = []
    for s in names:
        sc = seeds['scans'][s]
        r = [s, sc['truth_pitch']]
        for e in ests:
            x = sc['est'][e]
            if x.get('pitch') is None:
                r.append(f"none, {x['cpu_s']}")
            else:
                c = f", conf {x['confidence']:.2f}" if 'confidence' in x else ''
                r.append(f"{x['pitch']:.4f} ({x['err_pct']:+.3f}){c}, {x['cpu_s']}")
        rows.append(r)
    w(table(['scan', 'truth'] + ests, rows) + '\n')
    rows = []
    for e in ests:
        a = seeds['summary']['all'][e]
        rows.append([e, a['n'], a['within4'], a['within8'], a['none'], a['median_cpu_s']])
    w(table(['estimator', 'scans', 'within 4 %', 'within 8 %', 'no pitch',
             'median cpu s'], rows) + '\n')
    rows = []
    for grp in ('by_print', 'by_dpi'):
        for k, v in sorted(seeds['summary'][grp].items(), key=lambda kv: str(kv[0]).zfill(5)):
            rows.append([grp[3:] + ' ' + str(k), v['n']] +
                        [f"{v[e]['within4']}/{v[e]['within8']}" for e in ('E1', 'trough', 'E2')])
    w(table(['group', 'scans', 'E1 4 %/8 %', 'trough 4 %/8 %', 'E2 4 %/8 %'], rows) + '\n')

    # ranker
    w('## The phase ranker over the 22 rungs: rank of the nearest rung; top rung '
      '(pitch, over truth); rank of the 2p and p/2 rungs\n')
    rows = []
    for s in names:
        rk = seeds['scans'][s]['ranker']
        r = [s, rk['nearest_rung'] if rk['nearest_rung'] is not None else '-']
        for key in ('raw', 'per_sample', 'contrast'):
            k = rk[key]
            rel = k['related']
            p2 = rel.get('p/2') or {}
            tp = rel.get('2p') or {}
            r.append(f"{n(k['rank_of_nearest'])}; top {k['top']} ({k['top_pitch']}, "
                     f"x{k['top_pitch_over_truth']}); 2p {n(tp.get('rank'))}, "
                     f"p/2 {n(p2.get('rank'))}")
        r.append(seeds['scans'][s]['ranker_cpu_s'])
        rows.append(r)
    w(table(['scan', 'nearest rung', 'raw', 'per sample', 'contrast', 'cpu s'], rows) + '\n')
    rs = seeds['summary']['ranker']
    w(table(['key', 'nearest first', 'nearest in top 3', 'no rung within 4 %'],
            [[k, v['first'], v['top3'], v['no_rung']] for k, v in rs.items()]) + '\n')

    # reads
    jobs = ['declared', 'e1seed', 'troughseed', 'default']
    w('## The reads as the reader stands: certified/placed, wall/proc s, dpi given, '
      'la/lb of the placing lattice\n')
    rows = []
    for s in names:
        r = [s]
        for j in jobs:
            x = reads['table'].get(s, {}).get(j)
            if not x:
                r.append('-')
                continue
            ll = f", {x['la']:.4f}/{x['lb']:.4f}" if x.get('la') else ''
            r.append(f"{n(x['certified'])}/{n(x['placed'])}, {x['wall_s']}/{x['proc_s']}, "
                     f"@{x['dpi_given']:g}{ll}")
        rows.append(r)
    w(table(['scan'] + jobs, rows) + '\n')
    rows = []
    for j in jobs:
        a = reads['summary'][j]
        rows.append([j, a['reads'], a['placed_any'], a['placed_840'], a['certified_840'],
                     n(a['certified_total']), f(a['wall_total_s'], 1), f(a['proc_total_s'], 1),
                     ', '.join(a['not_placed'])])
    w(table(['job', 'reads', 'placed any', 'placed 840', 'certified 840', 'certified total',
             'wall s', 'proc s', 'not placed'], rows) + '\n')
    w('Passes per read (dpi: wall s, lattices, most placed), where a read took more '
      'than one pass or placed nothing:\n')
    rows = []
    for s in names:
        for j in jobs:
            x = reads['table'].get(s, {}).get(j)
            if not x:
                continue
            ps = x.get('passes') or []
            if len(ps) > 1 or not x['placed']:
                rows.append([s, j, '; '.join(f"{p['dpi']:g}: {p['wall_s']}, {p['lattices']}, "
                                              f"{p['placed_max']}" for p in ps),
                             x.get('n_candidates'), x.get('n_cand_lattices')])
    w(table(['scan', 'job', 'passes', 'candidates', 'lattices'], rows) + '\n')
    w('Against the declared read (certified, wall s, wall ratio):\n')
    rows = []
    for s in names:
        d = reads['deltas_vs_declared'].get(s, {})
        r = [s]
        for j in jobs[1:]:
            x = d.get(j)
            r.append('-' if not x else f"{x['certified']:+d}, {x['wall_s']:+.1f}, x{x['wall_ratio']}")
        rows.append(r)
    w(table(['scan'] + jobs[1:], rows) + '\n')
    w('The baselines beside today\'s declared read (certified/placed, wall s):\n')
    rows = []
    for s in names:
        b = reads['vs_baselines'].get(s, {})
        bl = b.get('baseline', {})
        o23 = '; '.join(f"@{x['dpi_given']} {x['certified']}/{x['placed']} {x['wall_s']}"
                        for x in (bl.get('oct23') or []))
        o26 = bl.get('oct26')
        o26 = '-' if not o26 else (f"{o26.get('certified')}/{o26.get('placed')}"
                                   if isinstance(o26, dict) else str(o26))
        x = reads['table'].get(s, {}).get('declared')
        rows.append([s, o23 or '-', o26, f"{x['certified']}/{x['placed']} {x['wall_s']}"])
    w(table(['scan', 'Oct 23', 'Oct 26', 'today declared'], rows) + '\n')

    # ladder
    w('## The ladder (runs.ladder_one, 22 rungs from 2.5 px, 8 % apart)\n')
    rows = []
    for s, x in ladder['scans'].items():
        rows.append([s, x['truth_pitch'], n(x['first_cert_rung']), x['first_cert_pitch'] or '-',
                     x['nearest_rung'] if x['nearest_rung'] is not None else '-',
                     x['nearest_rung_certified'], x['cert_rungs'], x['n_lattice_rungs'],
                     x['n_false_lattices'], n(x['seconds_to_first_cert']), x['ladder_s'],
                     f"{x['job_wall_s']:.1f}/{x['job_cpu_s']:.1f}"])
    w(table(['scan', 'truth px', 'first cert rung', 'its trial px', 'nearest rung',
             'nearest certifies', 'cert rungs', 'rungs with lattice', 'false lattices',
             's to first cert', 'ladder s', 'job wall/cpu s'], rows) + '\n')
    w('Per rung: lattice px (err %) or none, "T" a tile address found, wall s:\n')
    lrows = {}
    for line in open(os.path.join(OUT, 'runs', 'ladder.jsonl')):
        r = json.loads(line)
        lrows[r['name']] = r
    order = list(ladder['scans'])
    rows = []
    for k in range(22):
        tp = lrows[order[0]]['rungs'][k]['trial_pitch']
        r = [k, tp]
        for s in order:
            g = lrows[s]['rungs'][k]
            if g.get('lattice'):
                t = ' T' if g.get('tile_found') else ''
                r.append(f"{g['pitch']:.3f} ({g['pitch_err_pct']:+.1f}){t}, {g['t_total']:.1f}")
            else:
                r.append(f"none, {g['t_total']:.1f}")
        rows.append(r)
    w(table(['rung', 'trial px'] + order, rows) + '\n')

    # variants
    w('## Refusal and angle variants (harness.read_instrumented, dpi = 200 x truth)\n')
    rows = []
    for s, vs in variants['scans'].items():
        for v, x in vs.items():
            c = x['cpu_split']
            rows.append([s, v, x['placed'], x['decoded'], x['certified'], f(x['wall_s']),
                         f(x['cpu_s']), c['coarse'], c['walk'], c['first_tile'],
                         c['place_walk'], c['decode'], x['counts']['candidates'],
                         x['counts']['lattices'], x['counts']['passes']])
    w(table(['scan', 'variant', 'placed', 'decoded', 'certified', 'wall s', 'cpu s',
             'coarse', 'walk', 'first tile', 'place walk', 'decode', 'candidates',
             'lattices', 'passes'], rows) + '\n')
    rows = []
    for s, vs in variants['against_orig'].items():
        for v, x in vs.items():
            rows.append([s, v, x['lost_certified'], x['cpu_delta_s'], x['cpu_ratio'],
                         f"{x['coarse_cpu'][0]} -> {x['coarse_cpu'][1]}",
                         f"{x['candidates'][0]} -> {x['candidates'][1]}"])
    w(table(['scan', 'variant', 'certified lost', 'cpu delta s', 'cpu ratio',
             'coarse cpu s', 'candidates'], rows) + '\n')

    # proto
    w('## The incremental lattice, one page per fresh Receiver (dpi = 200 x truth)\n')
    w('Cells: placed / certified / placed by the local lattice / cpu s; regions '
      'certified centre/edges/corners of 96/376/368.\n')
    rd = ['orig', 'protor2', 'protoguardr2']
    rows = []
    for sc in proto['scans']:
        r = [sc['scan']]
        for k in rd:
            x = sc[k]
            g = x['regions_classes']
            r.append(f"{x['tiles_placed']}/{x['tiles_certified']}/{n(x['placed_local'])}/"
                     f"{x['process_s']}; {g['centre']}/{g['edges']}/{g['corners']}")
        r.append(sc['orig']['turn'])
        rows.append(r)
    w(table(['scan'] + rd + ['turn'], rows) + '\n')
    rows = []
    for k in rd:
        t = proto['totals'][k]
        rows.append([k, t['reads'], n(t['placed']), n(t['certified']), n(t['placed_local']),
                     f(t['process_s'], 1), f(t['wall_s'], 1)])
    w(table(['reader', 'reads', 'placed', 'certified', 'placed local', 'cpu s', 'wall s'],
            rows) + '\n')

    # volume
    w('## The volume: one Receiver, the reader\'s own main(), d01.. at 600 dpi\n')
    w('Cells: placed/decoded/certified, held/needed after the page, wall/cpu s.\n')
    rows = []
    po, pr = volume['orig']['pages'], volume['protor2']['pages']
    for a, b in zip(po, pr):
        name = os.path.basename(a['path'])
        rows.append([name] + [f"{x['placed']}/{x['decoded']}/{x['certified']}, "
                              f"{n(x['held'])}/{n(x['needed'])} {x['state']}, "
                              f"{x['wall_s']}/{x['process_s']}" for x in (a, b)])
    rows.append(['sum of reads'] + [f"{sum(x['wall_s'] for x in p):.2f}/"
                                    f"{sum(x['process_s'] for x in p):.2f}" for p in (po, pr)])
    w(table(['page', 'orig', 'protor2'], rows) + '\n')
    rows = []
    for k in ('orig', 'protor2'):
        v, d = volume[k]['volume'], volume[k]['d_call']
        h = v['header_today']
        rows.append([k, n(v['held']), n(v['K']), os.path.basename(v['closed_on']),
                     n(v['payload_bytes']), v['payload_sha256'][:16], v['matches_oct26'],
                     v['matches_runs_record'], h['n'], n(h['L']), n(h['d_ata_bytes']),
                     d['exception'], d['process_s'], volume[k]['main_wall_s']])
    w(table(['reader', 'held', 'K', 'closed on', 'payload B', 'sha256', 'Oct 26', 'record',
             'orders n read', 'L', 'd.ata B', 'd()', 'd() cpu s', 'main wall s'], rows) + '\n')

    with open(os.path.join(OUT, 'tables.md'), 'w') as fh:
        fh.write('\n'.join(L))
    print('wrote', os.path.join(OUT, 'tables.md'))


if __name__ == '__main__':
    main()
