"""Card 5.8, second round: the collector of the anatomy and angle records.

Reads build/stage3-revamp/dpi/round2/runs/{anatomy_orig,refusal}.jsonl,
runs/angle.jsonl and anatomy_price.json (and the first round's runs/seed.jsonl for the
first round's outcomes and wall times) and writes, in
build/stage3-revamp/dpi/round2/:
  anatomy.json        per image: totals, counts, the process-time split, per
                      dpi pass and per lattice candidate the coarse search,
                      the ring walk, the first-tile blocks and the placement
  refusal_rule.json   the rules, their savings computed from the anatomy
                      records (counterfactual: the process time after the
                      point where the rule stops), the re-runs with the rule
                      against the first round, and their prices
  angle.json          per angle: the estimates, the one-tile measure and the
                      full read with the narrow and the wide angle search;
                      the process time of the wide search on plain_600,
                      plain_1200 and arch_p0; its price
  anatomy_tables.md   the tables

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/collect.py
"""
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402

FOUR = ['rotated_1200_+15', 'persp_1200_k24', 'plain_300', 'plain_1200']
FAILING = ['rotated_1200_+45', 'rotated_1200_+30', 'rotated_1200_+15', 'blursweep_1200_b3.0', 'rotated_600_+45',
           'rotated_600_+30', 'rotsweep_600_+35', 'rotsweep_600_+40', 'rotsweep_600_+25', 'rotsweep_600_+20',
           'rotated_600_+15', 'blursweep_600_b1.4', 'blurnoise_600_b1.5_n0', 'cropsweep_1200_10mm',
           'cropsweep_600_15mm', 'cropsweep_1200_15mm', 'cropsweep_600_10mm', 'cropsweep_600_20mm',
           'cropsweep_1200_20mm', 'area_400', 'plain_300']
PASSING = ['rotsweep_600_+12.5', 'persp_600_k8', 'blursweep_1200_b2.8', 'cropsweep_1200_30mm',
           'crop_600_60mm_corner', 'arch40_p0', 'area_300', 'scaled_600_0.90', 'warp_600_a2',
           'blurnoise_600_b1.0_n12']
RULE = 'N2+D16'


def jl(name):
    p = os.path.join(H.RUNS, name)
    return [json.loads(x) for x in open(p)] if os.path.exists(p) else []


def r1(x, n=1):
    return None if x is None else round(x, n)


# ------------------------------------------------------------- anatomy
def cand_rows(rec):
    rows = []
    for pi, P in enumerate(rec['passes']):
        for ci, c in enumerate(P['cands']):
            row = dict(pass_=pi, pass_pitch=P['pitch'], cand=ci, start=[c['cy'], c['cx']], p=c['p'],
                       cpu=c['cpu'], coarse_cpu=c['coarse_cpu'], walk_cpu=c['walk_cpu'], accepted=c['accepted'])
            for k in ('la', 'lb', 'angle_deg', 'ortho_cos'):
                if k in c:
                    row[k] = c[k]
            if 'place' in c:
                pp = c['place']
                row.update(place_cpu=pp['cpu'], first_tile_cpu=pp['first_tile_cpu'], n_blocks=pp['n_blocks'],
                           pad_matches=pp['pad_matches'], address_matches=pp['address_matches'],
                           placed=pp['placed'], block_cpu=[b['cpu'] for b in pp['blocks']])
            rows.append(row)
    return rows


def anatomy_of(rec):
    rows = cand_rows(rec)
    passes = []
    for pi, P in enumerate(rec['passes']):
        rs = [r for r in rows if r['pass_'] == pi]
        passes.append(dict(pitch=P['pitch'], dpi=round(200 * P['pitch'], 2), candidates=len(rs),
                           lattices=sum(r['accepted'] for r in rs),
                           cpu=round(sum(r['cpu'] + r.get('place_cpu', 0) for r in rs), 2),
                           placed=max([r.get('placed', 0) for r in rs] or [0])))
    fail = [r['cpu'] for r in rows if not r['accepted']]
    acc = [r['cpu'] for r in rows if r['accepted']]
    lat_place = [r['place_cpu'] for r in rows if 'place_cpu' in r and not r['placed']]
    blocks = [b for r in rows for b in r.get('block_cpu', [])]
    dec = rec['decode']
    return dict(image=rec['image'], variant=rec['variant'], truth_pitch=rec['truth_pitch'], dpi=rec['dpi'],
                line=rec['line'], wall=r1(rec['wall']), cpu=r1(rec['cpu']), placed=rec['placed'],
                certified=rec['certified'], closed=rec['closed'], counts=rec['counts'], cpu_split=rec['cpu_split'],
                passes=passes,
                per_candidate=dict(
                    refused_n=len(fail), refused_cpu_median=r1(statistics.median(fail), 2) if fail else None,
                    accepted_n=len(acc), accepted_cpu_median=r1(statistics.median(acc), 2) if acc else None,
                    coarse_cpu_median=r1(statistics.median([r['coarse_cpu'] for r in rows]), 2) if rows else None,
                    failed_lattice_place_cpu_median=r1(statistics.median(lat_place), 2) if lat_place else None,
                    first_tile_block_cpu_median=r1(statistics.median(blocks), 3) if blocks else None),
                decode=dict(n=len(dec), certified=sum(d[2] for d in dec), cpu=r1(sum(d[4] for d in dec), 2),
                            cpu_per_failed=r1(statistics.median([d[4] for d in dec if not d[2]]), 3)
                            if any(not d[2] for d in dec) else None,
                            cpu_per_certified=r1(statistics.median([d[4] for d in dec if d[2]]), 3)
                            if any(d[2] for d in dec) else None,
                            first_certified_index=next((i for i, d in enumerate(dec) if d[2]), None)),
                candidates=rows)


def counterfactual(rec, N=None, D=None):
    """Process time the read would have spent with the rule: every pass cut
    after its N-th lattice that placed nothing, decoding cut after the first D
    tiles tried if all failed.  Returns (cpu kept, cpu saved)."""
    saved = 0.0
    for P in rec['passes']:
        nfail, cut = 0, False
        for c in P['cands']:
            cost = c['cpu'] + (c['place']['cpu'] if 'place' in c else 0)
            if cut:
                saved += cost
                continue
            if N and 'place' in c and not c['place']['placed']:
                nfail += 1
                if nfail >= N:
                    cut = True
    dec = rec['decode']
    if D and len(dec) > D and not any(d[2] for d in dec[:D]):
        saved += sum(d[4] for d in dec[D:])
    # a pass cut leaves the next dpi pass to run as recorded; the record holds its time
    return round(rec['cpu'] - saved, 1), round(saved, 1)


def seed_first_round():
    out = {}
    for ln in open(os.path.join(H.OUT1, 'runs', 'seed.jsonl')):
        r = json.loads(ln)
        if r.get('which') == 'truth':
            p = r['page1']
            out[r['name']] = dict(wall=p['seconds'], placed=p.get('placed', 0), certified=p.get('certified', 0),
                                  closed='payload' in p, lattices=len(p.get('place_s', [])))
    return out


def main():
    md = []
    # ---------------------------------------------------------------- (a)
    orig = {r['image']: r for r in jl('anatomy_orig.jsonl') if 'passes' in r}
    A = {n: anatomy_of(orig[n]) for n in FOUR if n in orig}
    json.dump(dict(note='true seed, the reader as it stands (dpi retry kept); times are process times '
                        '(time.process_time in the worker) unless named wall',
                   images=A), open(os.path.join(H.OUT, 'anatomy.json'), 'w'), indent=1)
    md.append('# Card 5.8, round 2: anatomy and angle\n')
    md.append('Records: build/stage3-revamp/dpi/round2/. Times are process seconds (time.process_time in '
              'the worker) unless marked wall.\n')
    md.append('## Where the time goes (true seed, the reader as it stands)\n')
    md.append('| image | wall s | cpu s | passes | candidates | lattices | first-tile searches | pad matches | '
              'address matches | placed | certified | coarse | ring walk | first tile | placement walk | '
              'decode | other |')
    md.append('|' + '---|' * 17)
    for n, a in A.items():
        c, s = a['counts'], a['cpu_split']
        md.append('| %s | %.0f | %.0f | %d | %d | %d | %d | %d | %d | %d | %d | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f |'
                  % (n, a['wall'], a['cpu'], c['passes'], c['candidates'], c['lattices'], c['first_tile_searches'],
                     c['pad_matches'], c['address_matches'], a['placed'], a['certified'], s['coarse'], s['walk'],
                     s['first_tile'], s['place_walk'], s['decode'], s['other']))
    md.append('\nPer candidate and per lattice (medians, cpu s):\n')
    md.append('| image | refused candidates | cpu each | accepted | cpu each | coarse search each | '
              'a lattice placing nothing, placement | one first-tile block | failed tile decode | certified tile decode |')
    md.append('|' + '---|' * 10)
    for n, a in A.items():
        q, d = a['per_candidate'], a['decode']
        md.append('| %s | %d | %s | %d | %s | %s | %s | %s | %s | %s |' % (
            n, q['refused_n'], q['refused_cpu_median'], q['accepted_n'], q['accepted_cpu_median'],
            q['coarse_cpu_median'], q['failed_lattice_place_cpu_median'], q['first_tile_block_cpu_median'],
            d['cpu_per_failed'], d['cpu_per_certified']))
    md.append('\nBy dpi pass:\n')
    md.append('| image | pass dpi | candidates | lattices | cpu s | placed |')
    md.append('|---|---|---|---|---|---|')
    for n, a in A.items():
        for P in a['passes']:
            md.append('| %s | %s | %d | %d | %.1f | %d |' % (n, P['dpi'], P['candidates'], P['lattices'], P['cpu'],
                                                            P['placed']))

    # ------------------------------------------------------------ refusal
    rules = {'N1': dict(N=1), 'N2': dict(N=2), 'N3': dict(N=3), 'D16': dict(D=16), 'N2+D16': dict(N=2, D=16)}
    cf = {n: {k: dict(zip(('cpu_kept', 'cpu_saved'), counterfactual(orig[n], **v))) for k, v in rules.items()}
          for n in FOUR if n in orig}
    rr = {r['image']: r for r in jl('refusal.jsonl') if 'passes' in r}
    fr = seed_first_round()
    rerun = {}
    for n in sorted(set(FOUR + FAILING + PASSING), key=lambda x: (x not in FOUR, x not in FAILING, x)):
        if n not in rr:
            continue
        r = rr[n]
        o = orig.get(n)
        f = fr.get(n)
        rerun[n] = dict(group='four' if n in FOUR else ('failing' if n in FAILING else 'passing'),
                        cls=r['cls'], cpu=r1(r['cpu']), wall=r1(r['wall']), placed=r['placed'],
                        certified=r['certified'], closed=r['closed'], counts=r['counts'], line=r['line'],
                        orig_round2=None if o is None else dict(cpu=r1(o['cpu']), wall=r1(o['wall']),
                                                                 placed=o['placed'], certified=o['certified'],
                                                                 closed=o['closed']),
                        first_round=f,
                        same_outcome=None if f is None and o is None else (
                            (r['certified'], r['closed']) == ((o['certified'], o['closed']) if o else
                                                              (f['certified'], f['closed']))))
    price = json.load(open(os.path.join(H.OUT, 'anatomy_price.json'))) if os.path.exists(os.path.join(H.OUT, 'anatomy_price.json')) else None
    prices = {r['variant']: r for r in price['rows']} if price else {}
    json.dump(dict(
        rule=RULE,
        readable={k: H.RULES[k] for k in ('N1', 'N2', 'N3', 'D16')},
        minified=price['subs'] if price else None,
        counterfactual_on_the_four=cf, rerun=rerun, prices=prices,
        note='counterfactual: the process time of the as-it-stands record after the point the rule stops '
             '(a pass cut hands over to the next dpi pass as recorded). rerun: the reader with the rule, '
             'instrumented, true seed, dpi retry kept; first_round: runs/seed.jsonl (wall s on a loaded machine)'),
        open(os.path.join(H.OUT, 'refusal_rule.json'), 'w'), indent=1)
    md.append('\n## A quick refusal\n')
    md.append('Counterfactual on the four (cpu s kept / saved, from the as-it-stands records):\n')
    md.append('| image | as it stands | ' + ' | '.join(rules) + ' |')
    md.append('|' + '---|' * (2 + len(rules)))
    for n, v in cf.items():
        md.append('| %s | %.0f | ' % (n, orig[n]['cpu']) + ' | '.join(
            '%.0f / %.0f' % (v[k]['cpu_kept'], v[k]['cpu_saved']) for k in rules) + ' |')
    md.append('\nRe-run with the rule %s (true seed, dpi retry kept):\n' % RULE)
    md.append('| image | group | cpu s with rule | coarse | ring walk | first tile | decode | '
              'as it stands, round 2 cpu s | first round wall s | candidates | lattices | '
              'placed | certified | closed | first round placed / certified | same certified and close |')
    md.append('|' + '---|' * 16)
    for n, v in rerun.items():
        o, f = v['orig_round2'], v['first_round'] or {}
        s = rr[n]['cpu_split']
        v['cpu_split'] = s
        md.append('| %s | %s | %.0f | %.1f | %.1f | %.1f | %.1f | %s | %s | %d | %d | %d | %d | %s | %s / %s | %s |' % (
            n, v['group'], v['cpu'], s['coarse'], s['walk'], s['first_tile'], s['decode'],
            '-' if o is None else '%.0f' % o['cpu'], f.get('wall', '-'), v['counts']['candidates'],
            v['counts']['lattices'], v['placed'], v['certified'], v['closed'], f.get('placed', '-'),
            f.get('certified', '-'), v['same_outcome']))
    groups = {}
    for g, names in (('four', FOUR), ('failing_21', FAILING), ('passing_10', PASSING)):
        vs = [rerun[n] for n in names if n in rerun]
        groups[g] = dict(n=len(vs), cpu_with_rule=round(sum(v['cpu'] for v in vs), 1),
                         first_round_wall=round(sum((v['first_round'] or {}).get('wall', 0) for v in vs), 1),
                         same_outcome=sum(1 for v in vs if v['same_outcome']),
                         coarse_cpu=round(sum(v['cpu_split']['coarse'] for v in vs), 1))
    md.append('\nTotals: ' + json.dumps(groups))
    rr_rec = json.load(open(os.path.join(H.OUT, 'refusal_rule.json')))
    rr_rec['rerun'] = rerun
    rr_rec['totals'] = groups
    json.dump(rr_rec, open(os.path.join(H.OUT, 'refusal_rule.json'), 'w'), indent=1)
    if prices:
        md.append('\nPrices through the compressor (c.py coded %d B; spare 1,915 B):\n' % prices['c.py']['coded'])
        md.append('| variant | raw delta B | coded B | coded delta B | % of spare |')
        md.append('|---|---|---|---|---|')
        for k, v in prices.items():
            md.append('| %s | %+d | %d | %+d | %.2f |' % (k, v['delta_raw'], v['coded'], v['delta_coded'],
                                                          v['pct_of_spare_1915']))

    # ---------------------------------------------------------------- (b)
    ang = jl('angle.jsonl')
    est = {r['image']: r for r in ang if r['_job'][0] == 'est' and 'E1' in r}
    one = {(r['variant'], r['image']): r for r in ang if r['_job'][0] == 'onetile' and 'lattice' in r}
    rd = {(r['variant'], r['image'], r['rep']): r for r in ang if r['_job'][0] == 'read' and 'passes' in r}
    from angle import ANGLES, ROT, COST, EXTRA
    per = []
    T = H.truth()
    for deg, n in list(zip(ANGLES, ROT)) + [(T[x]['rotation_deg'], x) for x in EXTRA]:
        row = dict(angle=deg, image=n)
        if n in est:
            e = est[n]
            row['estimates'] = {k: dict(pitch=e[k]['pitch'], err_pct=e[k]['err_pct'], within4=e[k]['within4'],
                                        cpu=e[k]['cpu'], **({'rotation': e[k]['rotation']} if k == 'E2' else {}))
                                for k in ('E1', 'E1min', 'E2')}
        for v in ('orig', 'wide'):
            o = one.get((v, n))
            if o:
                row['onetile_' + v] = {k: o.get(k) for k in ('lattice', 'candidates_to_lattice', 'angle_deg', 'la', 'lb',
                                                             'tile_found', 'certified', 'cpu', 'wall')}
            r = rd.get((v, n, 0))
            if r:
                row['read_' + v] = dict(cpu=r1(r['cpu']), wall=r1(r['wall']), placed=r['placed'],
                                        certified=r['certified'], closed=r['closed'], counts=r['counts'],
                                        cpu_split=r['cpu_split'], line=r['line'])
        per.append(row)

    def limit(key):
        ok = [r['angle'] for r in per if (r.get(key) or {}).get('certified')]
        bad = [r['angle'] for r in per if key in r and not r[key].get('certified')]
        return dict(certifying=ok, failing=bad, largest_certifying=max(ok) if ok else None,
                    smallest_failing=min(bad) if bad else None)
    limits = {k: limit(k) for k in ('onetile_orig', 'onetile_wide', 'read_orig', 'read_wide')}
    cost = []
    for n in COST:
        row = dict(image=n)
        for v in ('orig', 'wide'):
            rs = [rd[(v, n, k)] for k in (0, 1) if (v, n, k) in rd]
            row[v] = dict(cpu=[r1(r['cpu'], 2) for r in rs], coarse=[r['cpu_split']['coarse'] for r in rs],
                          track=[r['cpu_split']['track'] for r in rs], wall=[r1(r['wall']) for r in rs],
                          certified=[r['certified'] for r in rs], closed=[r['closed'] for r in rs])
        if row['orig']['cpu'] and row['wide']['cpu']:
            mo, mw = statistics.mean(row['orig']['cpu']), statistics.mean(row['wide']['cpu'])
            co, cw = statistics.mean(row['orig']['coarse']), statistics.mean(row['wide']['coarse'])
            row['delta_cpu_mean'] = round(mw - mo, 2)
            row['delta_cpu_pct'] = round(100 * (mw / mo - 1), 2)
            row['delta_coarse_mean'] = round(cw - co, 2)
        cost.append(row)
    json.dump(dict(angles=per, limits=limits, cost_of_the_wide_search=cost,
                   price_wide=prices.get('wide'),
                   note='true seed; onetile = the first lattice, first tile over nine blocks, placed and decoded; '
                        'read = read_scan as it stands (dpi retry kept), instrumented; orig = angle search -10..10 deg, '
                        'wide = -20..20 deg; cpu = process seconds'),
              open(os.path.join(H.OUT, 'angle.json'), 'w'), indent=1)
    md.append('\n## The angle limit (plain_600 rotated, true seed)\n')
    md.append('| angle | E1 err % | E1min err % | E2 err % | E2 angle | one tile, narrow | one tile, wide | '
              'first lattice angle, narrow / wide | read narrow: certified (cpu s) | read wide: certified (cpu s) |')
    md.append('|' + '---|' * 10)
    for r in per:
        e = r.get('estimates', {})

        def f(k):
            return '-' if k not in e or e[k]['err_pct'] is None else '%+.2f' % e[k]['err_pct']

        def t(k):
            o = r.get(k)
            return '-' if not o else ('certified' if o['certified'] else ('lattice, no tile' if o['lattice'] else 'no lattice'))

        def rr_(k):
            o = r.get(k)
            return '-' if not o else '%d%s (%.0f)' % (o['certified'], ', closed' if o['closed'] else '', o['cpu'])
        md.append('| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['angle'], f('E1'), f('E1min'), f('E2'), '-' if 'E2' not in e else r1(e['E2'].get('rotation'), 2),
            t('onetile_orig'), t('onetile_wide'), '%s / %s' % ((r.get('onetile_orig') or {}).get('angle_deg', '-'),
                                                         (r.get('onetile_wide') or {}).get('angle_deg', '-')),
            rr_('read_orig'), rr_('read_wide')))
    md.append('\nLimits: ' + json.dumps(limits))
    md.append('\nThe wider search on readable pages (cpu s per read, two reads each; the coarse search alone):\n')
    md.append('| image | narrow cpu | wide cpu | delta % | narrow coarse | wide coarse | certified narrow / wide |')
    md.append('|---|---|---|---|---|---|---|')
    for r in cost:
        md.append('| %s | %s | %s | %s | %s | %s | %s / %s |' % (r['image'], r['orig']['cpu'], r['wide']['cpu'],
                                                              r.get('delta_cpu_pct'), r['orig']['coarse'],
                                                              r['wide']['coarse'], r['orig']['certified'],
                                                              r['wide']['certified']))
    open(os.path.join(H.OUT, 'anatomy_tables.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
