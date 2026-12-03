"""2026-11-04, B1 of the estimate: the scan tests of c_estimate.py, collected.

Reads build/stage3-revamp/estimate/runs/scan.jsonl (scan_estimate.py) and, read
only, the two records it is compared with:
  the ladder copy: build/stage3-revamp/ladder/scan.json images[name] (lab/
    ladder/scan_ladder.py, c_ladder.py = c.py as landed this morning: the
    rungs ranked by the sweep at the page's centre);
  the reader as it stood at the declared dpi: the 'baseline' scan_ladder's
    collector (lab/ladder/collect_scan.py baseline()) found, recomputed here
    by that same function: real scans dpi/real/runs/reads.jsonl
    ['declared', name] (wall_total_s perf_counter, proc_total_s process
    time, passes = the dpi passes made); renders dpi/decode.json
    conditions[name].page1, else dpi/runs/seed.jsonl which=truth page1, else
    round two's crop read (wall only, time.time).
Writes build/stage3-revamp/estimate/scan.json and scan_tables.md.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/estimate/collect_scan.py
"""
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'estimate')
LADDER = os.path.join(BOOT, 'build', 'stage3-revamp', 'ladder')
JSONL = os.path.join(OUT, 'runs', 'scan.jsonl')
sys.path.insert(0, HERE)
from scan_estimate import REAL, RENDERS, PAIR_NAME  # noqa: E402

_spec = importlib.util.spec_from_file_location('ladder_collect', os.path.join(HERE, '..', 'ladder', 'collect_scan.py'))
ladder_collect = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ladder_collect)


def load():
    recs = {}
    for ln in open(JSONL):
        r = json.loads(ln)
        recs[r['name']] = r                      # the last record of a name counts
    lad = {r['name']: r for r in json.load(open(os.path.join(LADDER, 'scan.json')))['images']}
    _, declared, _, dec, seed, _ = ladder_collect.load()
    return recs, lad, declared, dec, seed


def silences(r):
    """The longest stretch with no line printed, seconds of wall: from the
    start, between lines, and from the last line to the return."""
    ts = [0.0] + [a for a, _ in r['printed_at']] + [r['wall_s']]
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    return round(max(gaps), 1) if gaps else None


def progress_lines(r):
    return [ln for ln in r['printed'] if ': pitch estimate' in ln or ': no pitch estimate' in ln
            or ': trial pitch' in ln or 'cell lattice found' in ln]


def wrongness(r):
    """Where the estimate was wrong: no estimate; its rung not the truth's
    nearest; the placing rung not the first tried."""
    e, why = r['estimate'], []
    if e['value'] is None:
        why.append('no estimate (walk from 3.0 px)')
    elif r.get('nearest_rung') is not None and e['rung'] != r['nearest_rung']:
        why.append('estimate %.3f px = rung %d, truth %.3f px nearest rung %d (%+.1f %%, x%.3f)' % (
            e['value'], e['rung'], r['truth_pitch'], r['nearest_rung'], e.get('err_pct', 0), e.get('ratio', 0)))
    pl = r['placing']
    if pl is None:
        why.append('no rung placed (%d tried)' % r['rungs_tried'])
    elif pl['order'] > 0:
        why.append('placed on the %d. rung tried (k%d), %d before it' % (pl['order'] + 1, pl['k'], pl['order']))
    return why


def d(a, b):
    if a is None or b is None:
        return None
    return round(a - b, 3)


def main():
    recs, lad, declared, dec, seed = load()
    rows, missing = [], []
    for name in REAL + RENDERS:
        r = recs.get(name)
        if r is None or r.get('line') is None and r.get('error'):
            missing.append(dict(name=name, error=(r or {}).get('error')))
            continue
        L = lad.get(name)
        b = ladder_collect.baseline(name, r['kind'], declared, dec, seed)
        if b is not None and r['kind'] == 'real':
            b['passes'] = len(declared[name].get('passes') or [])
        before = r.get('before_placing') or {}
        row = dict(
            name=name, kind=r['kind'], cls=r['cls'], size_hw=r['size_hw'], truth_pitch=r['truth_pitch'],
            estimate=r['estimate'], nearest_rung=r.get('nearest_rung'),
            nearest_rung_pitch=r.get('nearest_rung_pitch'), nearest_rank=r.get('nearest_rank'),
            walk_order=r['walk_order'], tried=r['tried'], order_matches_tried=r['order_matches_tried'],
            rungs_tried=r['rungs_tried'], n2_events=r['n2_events'],
            rung_detail=[{k: v for k, v in x.items() if k not in ('track_list', 'places')} |
                         dict(places=[{k: v for k, v in p.items() if k != 'blocks'} for p in x['places']])
                         for x in r['rungs']],
            placing=r['placing'], rungs_before_placing=before.get('rungs'), before_placing_ks=before.get('ks'),
            before_placing_cpu_s=before.get('cpu'), before_placing_wall_s=before.get('wall'),
            placed=r['placed'], decoded=r['decoded'], certified=r['certified'], d16=r['d16'],
            state=r.get('state'), page=r.get('page'), turn=r.get('turn'), line=r['line'],
            lattice_line=r.get('lattice_line'), progress_lines=progress_lines(r),
            longest_silence_s=silences(r), printed_at=r['printed_at'],
            times=r['times'], wall_s=r['wall_s'], cpu_s=r['cpu_s'],
            map=r['map'], map_counts=r['map_counts'], rules=r['rules'],
            wrong=wrongness(r))
        row['ladder'] = None if L is None else dict(
            source='build/stage3-revamp/ladder/scan.json images.%s' % name, tried=L['tried'],
            rungs_tried=L['rungs_tried'], placed=L['placed'], certified=L['certified'],
            cpu_s=L['cpu_s'], wall_s=L['wall_s'], rank_sweep_cpu_s=L['sweep']['rank_cpu'],
            before_placing_cpu_s=L['before_placing_cpu_s'], rungs_before_placing=L['rungs_before_placing'],
            placing_k=(L['placing'] or {}).get('k'))
        row['declared'] = b
        row['delta_vs_ladder'] = None if L is None else dict(
            cpu_s=d(r['cpu_s'], L['cpu_s']), wall_s=d(r['wall_s'], L['wall_s']),
            rungs=r['rungs_tried'] - L['rungs_tried'], placed=r['placed'] - L['placed'],
            certified=r['certified'] - L['certified'])
        row['delta_vs_declared'] = None if b is None else dict(
            cpu_s=d(r['cpu_s'], b.get('cpu_s')), wall_s=d(r['wall_s'], b.get('wall_s')),
            placed=r['placed'] - (b['placed'] or 0), certified=r['certified'] - (b['certified'] or 0))
        rows.append(row)
    pair = recs.get(PAIR_NAME)
    summary = summarize(rows, pair)
    doc = dict(made=time.strftime('%Y-%m-%d %H:%M'),
               source='build/stage3-revamp/estimate/runs/scan.jsonl (lab/estimate/scan_estimate.py)',
               copy='bootstrap/stage3/lab/estimate/c_estimate.py behind build/sheets/stage1/upper/b.py[:s2]',
               ladder='LADDER_P0 x 1.08^k, k < LADDER_K (1.4, 29), walked by p/e + e/p from the edge estimate',
               clocks='wall perf_counter, cpu time.process_time of the worker; ladder the same; declared: '
                      'real perf_counter/process_time, renders wall (time.time) only',
               processes=3, missing=missing, summary=summary, images=rows,
               pair=None if pair is None else dict(
                   names=[s['name'] for s in pair['scans']], wall_s=pair['wall_s'], cpu_s=pair['cpu_s'],
                   volume_state=pair['volume_state'],
                   scans=[dict(name=s['name'], line=s['line'], printed=s['printed'], map_counts=s['map_counts'],
                               estimate=s['estimate'], tried=s['tried'], wall_s=s['wall_s'], cpu_s=s['cpu_s'],
                               placed=s['placed'], certified=s['certified'], rules=s['rules'])
                          for s in pair['scans']]))
    json.dump(doc, open(os.path.join(OUT, 'scan.json'), 'w'), indent=1)
    text = tables(rows, summary, missing, doc['pair'])
    open(os.path.join(OUT, 'scan_tables.md'), 'w').write(text)
    print(text)


def summarize(rows, pair):
    s = dict(n=len(rows))
    s['estimate_none'] = [r['name'] for r in rows if r['estimate']['value'] is None]
    s['estimate_rung_is_nearest'] = sum(r['estimate']['rung'] == r['nearest_rung'] for r in rows)
    s['placed_on_first_rung'] = sum(r['placing'] is not None and r['placing']['order'] == 0 for r in rows)
    s['placed_any'] = sum(r['placed'] > 0 for r in rows)
    s['certified_any'] = sum(r['certified'] > 0 for r in rows)
    s['same_placed_certified_as_ladder'] = sum(
        r['ladder'] is not None and r['placed'] == r['ladder']['placed'] and r['certified'] == r['ladder']['certified']
        for r in rows)
    s['differs_from_ladder'] = {r['name']: r['delta_vs_ladder'] for r in rows
                                if r['ladder'] and (r['delta_vs_ladder']['placed'] or r['delta_vs_ladder']['certified'])}
    s['order_matches_tried_all'] = all(r['order_matches_tried'] for r in rows)
    s['estimate_cpu_s'] = dict(min=min(r['estimate']['cpu'] for r in rows), max=max(r['estimate']['cpu'] for r in rows),
                               sum=round(sum(r['estimate']['cpu'] for r in rows), 3))
    s['cpu_s_total'] = round(sum(r['cpu_s'] for r in rows), 1)
    s['ladder_cpu_s_total'] = round(sum(r['ladder']['cpu_s'] for r in rows if r['ladder']), 1)
    s['cpu_s_saved_vs_ladder'] = round(s['ladder_cpu_s_total'] - s['cpu_s_total'], 1)
    s['rule_violations'] = {r['name']: r['rules'] for r in rows
                            if r['rules']['printed_violations'] or (r['placed'] and not r['rules']['final_line_parses'])}
    s['d16_events'] = [r['name'] for r in rows if r['d16']]
    s['n2_events_total'] = sum(r['n2_events'] for r in rows)
    s['wrong'] = {r['name']: r['wrong'] for r in rows if r['wrong']}
    s['pair'] = None if pair is None else pair.get('volume_state')
    return s


def f(x, nd=1):
    if x is None:
        return '-'
    if isinstance(x, float):
        return ('%.' + str(nd) + 'f') % x
    return str(x)


def sg(x, nd=1):
    return '-' if x is None else ('%+.' + str(nd) + 'f') % x


def tables(rows, s, missing, pair):
    L = ['# The estimate copy on scans and renders (scan_estimate.py), 2026-11-04', '',
         'c_estimate.py: the edge estimate names the rung, the ladder 1.4 x 1.08^k (k < 29) is walked '
         'by p/e + e/p from it (no estimate: from 3.0 px), N2, D16; the progress lines; the tile map. '
         'One fresh Receiver per image; 3 worker processes. cpu = process time of the worker, wall = '
         'perf_counter. Ladder = c_ladder.py (this morning\'s c.py, rungs ranked by the centre sweep), '
         'build/stage3-revamp/ladder/scan.json. Declared = the reader as it stood at the declared dpi '
         '(real: reads.jsonl "declared", cpu; renders: first-round truth-seed page 1, wall only).', '',
         '## Per image', '',
         '| image | truth px | estimate px (err %) | est rung / nearest | rungs tried | before placing: rungs (cpu s) '
         '| estimate cpu s | placed/cert | cpu s | wall s | ladder rungs | ladder placed/cert | ladder cpu s '
         '| Δcpu vs ladder | declared passes | declared placed/cert | declared s | Δ vs declared s |',
         '|' + '---|' * 18]
    for r in rows:
        e, la, b = r['estimate'], r['ladder'] or {}, r['declared'] or {}
        es = '-' if e['value'] is None else '%.3f (%+.1f)' % (e['value'], e.get('err_pct', 0))
        bs = b.get('cpu_s') if b.get('cpu_s') is not None else b.get('wall_s')
        bkind = '' if b.get('cpu_s') is not None else ' wall'
        dd = r['delta_vs_declared'] or {}
        dds = dd.get('cpu_s') if b.get('cpu_s') is not None else dd.get('wall_s')
        L.append('| %s | %s | %s | %s / %s | %d | %s (%s) | %.3f | %d/%d | %s | %s | %s | %s/%s | %s | %s | %s | %s/%s | %s%s | %s |' % (
            r['name'], f(r['truth_pitch'], 3), es, e['rung'], r['nearest_rung'], r['rungs_tried'],
            f(r['rungs_before_placing']), f(r['before_placing_cpu_s']), e['cpu'], r['placed'], r['certified'],
            f(r['cpu_s']), f(r['wall_s']), f(la.get('rungs_tried')), la.get('placed', '-'), la.get('certified', '-'),
            f(la.get('cpu_s')), sg((r['delta_vs_ladder'] or {}).get('cpu_s')), f(b.get('passes')),
            b.get('placed', '-'), b.get('certified', '-'), f(bs), bkind, sg(dds)))
    L += ['', '## Where the estimate was wrong, and what it cost', '',
          '| image | truth px | estimate px | ratio | rungs tried (k: + placed, N2, x exhausted) | before placing cpu s | ladder: rungs, rank sweep cpu s, before placing cpu s | note |',
          '|---|---|---|---|---|---|---|---|']
    for r in rows:
        if not r['wrong']:
            continue
        e, la = r['estimate'], r['ladder'] or {}
        L.append('| %s | %s | %s | %s | %s | %s | %s, %s, %s | %s |' % (
            r['name'], f(r['truth_pitch'], 3), f(e['value'], 3), f(e.get('ratio'), 3),
            ', '.join('%d%s' % (x['k'], {'placed': '+', 'N2': 'N2', 'exhausted': 'x'}.get(x['ending'], '?'))
                      for x in r['rung_detail']),
            f(r['before_placing_cpu_s']), f(la.get('rungs_tried')), f(la.get('rank_sweep_cpu_s')),
            f(la.get('before_placing_cpu_s')), '; '.join(r['wrong'])))
    L += ['', '## Progress: the lines printed and the longest silence', '',
          '| image | longest silence s (wall) | lines (estimate, trial pitches, lattice) |', '|---|---|---|']
    for r in rows:
        L.append('| %s | %s | %s |' % (r['name'], f(r['longest_silence_s']), ' / '.join(
            ln.split(': ', 1)[1] if ': ' in ln else ln for ln in r['progress_lines'])))
    L += ['', '## Stage times (cpu s)', '',
          '| image | init | estimate | sweep (in lock) | lock | first tile | place | decode |', '|---|---|---|---|---|---|---|---|']
    for r in rows:
        t = r['times']
        L.append('| %s | %s |' % (r['name'], ' | '.join(f(t[k]['cpu'], 2) for k in
                                                       ('init', 'estimate', 'sweep', 'track', 'first_tile', 'place', 'decode'))))
    L += ['', '## Rungs tried, per image', '']
    for r in rows:
        L.append('- %s: ' % r['name'] + '; '.join(
            'k%d %.3f px: %d tracks, %d lattices, %d placed nothing, %s, %.1f s cpu%s' % (
                x['k'], x['p'], x['tracks'], x['lattices_found'], x['lattices_placed_nothing'], x['ending'],
                x['cpu'], ''.join(' [lattice %.4f px placed %d]' % (p['pitch'], p['placed']) for p in x['places']))
            for x in r['rung_detail']))
    L += ['', '## Map counts (last capture)', '', '| image | page: held # / placed not held o / empty . |', '|---|---|']
    for r in rows:
        L.append('| %s | %s |' % (r['name'], '; '.join('p%s %d/%d/%d' % (p, c['held'], c['placed_not_held'], c['empty'])
                                                       for p, c in r['map_counts'].items()) or '-'))
    if pair:
        L += ['', '## One Receiver: %s then %s' % tuple(pair['names']), '',
              'wall %.1f s, cpu %.1f s; %s' % (pair['wall_s'], pair['cpu_s'], pair['volume_state']), '']
        for sc in pair['scans']:
            L += ['### %s' % sc['name'], '', '```'] + [ln.replace('scratch/', '')
                                                       for ln in sc['printed']] + \
                 [sc['line'].replace('scratch/', '') if sc['line'] else '-', '```', '']
    L += ['', '## Summary', '', '```', json.dumps(s, indent=1), '```']
    if missing:
        L += ['', 'Missing: ' + ', '.join(m['name'] for m in missing)]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    main()
