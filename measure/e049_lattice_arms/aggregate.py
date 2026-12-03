"""aggregate.py -- scratch/e049-lattice-arms/windows/w*.json -> results.json and table.md beside this file.

CREDIT: the shares and line tallies follow the study's aggregate.py (scratch/typed-11-11/dots-2400/
panel-state/real/rungs, 2026-11-12); the record's numbers are recomputed from its own windows/wNN.json
(the 'record_placed' copied into each of this run's window records), not typed in.
Run from the worktree root:  env/bin/python measure/e049_lattice_arms/aggregate.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = HERE.parents[1]
W = [json.loads(p.read_text()) for p in sorted((TREE / 'scratch/e049-lattice-arms/windows').glob('w*.json'))]
N = len(W)
LEVELS = list(W[0]['levels']) if W else []
PPC = {'1': 7.84, '2': 3.92, '3': 2.61, '4': 1.96, '98/25': 2.00}   # the level's true mean pitch (study)
ARMS = ('base', 'mirror', 'mean', 'annulus')


def share(v):
    return round(sum(bool(x) for x in v) / N, 3)


def tally(v):
    return dict(Counter(v).most_common())


def arm_block(Ps, arm):
    rs = [P[arm] for P in Ps]
    d = dict(placed=share(r['placed'] for r in rs), correct=share(r['correct'] for r in rs),
             wrong=sum(1 for r in rs if r['placed'] and not r['correct']),
             lock=share(r['lock'] for r in rs))
    if 'route' in rs[0]:
        d['route'] = tally(r['route'] for r in rs)
    if arm == 'mirror':
        d['axes'] = tally(str(r.get('axes')) for r in rs if r['placed'])
    if 'lines' in rs[0]:
        d['lines_y'] = tally((r['lines'] or ['none'])[0] for r in rs)
        d['lines_x'] = tally((r['lines'] or ['none', 'none'])[1] for r in rs)
        d['lines_y_placed'] = tally(r['lines'][0] for r in rs if r['placed'])
        d['lines_x_placed'] = tally(r['lines'][1] for r in rs if r['placed'])
    if 'blind_lines' in rs[0]:
        d['blind_y'] = tally(r['blind_lines'][0] for r in rs)
        d['blind_x'] = tally(r['blind_lines'][1] for r in rs)
    if 'blind_gate' in rs[0]:
        d['blind_gate'] = tally((r['blind_gate'] or 'pass').split(' ')[0] for r in rs)
    if arm == 'annulus':
        tm = [r['terms'] for r in rs]
        d['terms'] = dict(lines_y=tally(t['lines'][0] for t in tm), lines_x=tally(t['lines'][1] for t in tm),
                          share_y_range=[round(min(t['share'][0] for t in tm), 4), round(max(t['share'][0] for t in tm), 4)],
                          share_x_range=[round(min(t['share'][1] for t in tm), 4), round(max(t['share'][1] for t in tm), 4)],
                          axes_without_lines=sum((t['lines'][0] == 0) + (t['lines'][1] == 0) for t in tm))
    return d


out = dict(n_windows=N, levels={})
for lab in LEVELS:
    Ps = [w['levels'][lab] for w in W]
    L = dict(ppc=PPC.get(lab), prior=Ps[0]['prior'], mean_prior=Ps[0]['mean']['prior'],
             record={k: share(P['record_placed'][k] for P in Ps) for k in ('base', 'mirror', 'mean')},
             reproduction=dict(origin_equal=sum(P['origin'] == P['record_origin'] for P in Ps),
                               base_placed_equal=sum(P['base']['placed'] == P['record_placed']['base'] for P in Ps),
                               base_lines_equal=sum(P['base']['lines'] == P['record_base_lines'] for P in Ps)),
             identity_asserted=sum(bool(P['identity_no_lines']) for P in Ps))
    for arm in ARMS:
        L[arm] = arm_block(Ps, arm)
    a = [P['annulus']['placed'] for P in Ps]; m = [P['mean']['placed'] for P in Ps]
    L['annulus_vs_mean'] = dict(both=sum(x and y for x, y in zip(a, m)), annulus_only=sum(x and not y for x, y in zip(a, m)),
                                mean_only=sum(y and not x for x, y in zip(a, m)), neither=sum(not x and not y for x, y in zip(a, m)))
    L['any_of_2_3_4'] = share(P['mirror']['placed'] or P['mean']['placed'] or P['annulus']['placed'] for P in Ps)
    if 'declared' in Ps[0]:
        D = [P['declared'] for P in Ps]
        L['declared'] = dict(prior=D[0]['prior'], identity_asserted=sum(bool(x['identity_no_lines']) for x in D),
                             **{arm: arm_block(D, arm) for arm in ('base', 'mirror', 'annulus')})
    out['levels'][lab] = L
geo = sum(w['geometry']['pitch_yx'] == w['geometry']['record_pitch_yx'] for w in W)
out['reproduction_geometry_equal'] = geo
out['cost'] = dict(cpu_s_total=round(sum(w['timing']['cpu_s'] for w in W), 1),
                   wall_s_per_window_median=sorted(w['timing']['total_s'] for w in W)[N // 2] if W else None,
                   geometry_s_total=round(sum(w['timing']['geometry_s'] for w in W), 1))
(HERE / 'results.json').write_text(json.dumps(out, indent=1))

# ------------------------------------------------------------------ table.md
T = []
T.append(f'# M0 lattice arms: {N} windows of 200 x 200 cells, untouched 2400 dpi page 7\n')
T.append('Share of the windows placed (word lock + straddle audit); "rec" is the study\'s record with the truth\'s '
         'number in the arm (rungs/windows, recomputed), "now" this run with the blind list\'s.  Wrong = placed at a '
         'wrong address.\n')
T.append('| level | px a cell | base rec | base now | mirror rec (truth dev) | mirror now (blind dev) | '
         '3 % gate rec (truth mean) | 3 % gate now (blind mean) | annulus (blind lines) | wrong (all arms) |')
T.append('|---|---|---|---|---|---|---|---|---|---|')
for lab, L in out['levels'].items():
    wrong = sum(L[a]['wrong'] for a in ARMS)
    T.append(f"| {lab} | {L['ppc']} | {L['record']['base']:.2f} | {L['base']['placed']:.2f} | {L['record']['mirror']:.2f} | "
             f"{L['mirror']['placed']:.2f} | {L['record']['mean']:.2f} | {L['mean']['placed']:.2f} | "
             f"{L['annulus']['placed']:.2f} | {wrong} |")
    if 'declared' in L:
        D = L['declared']
        T.append(f"| {lab} at the format's prior {D['prior']:.4f} | | | {D['base']['placed']:.2f} | | "
                 f"{D['mirror']['placed']:.2f} | | | {D['annulus']['placed']:.2f} | "
                 f"{sum(D[a]['wrong'] for a in ('base', 'mirror', 'annulus'))} |")
T.append('\nShare correct equals share placed in every cell where wrong = 0.\n')
T.append('## The line each fit took (truth names; y | x; all windows)\n')
T.append('| level | base (today) | annulus: spectral peak | annulus: fit used | annulus route | annulus blind gate | 3 % gate: fit used |')
T.append('|---|---|---|---|---|---|---|')


def fmt(d):
    return ', '.join(f'{k} {v}' for k, v in d.items())


for lab, L in out['levels'].items():
    rows = [(lab, L)]
    if 'declared' in L:
        rows.append((f"{lab} at {L['declared']['prior']:.4f}", dict(L['declared'], mean=None)))
    for name, X in rows:
        a = X['annulus']; b = X['base']; m = X.get('mean')
        T.append(f"| {name} | {fmt(b['lines_y'])} / {fmt(b['lines_x'])} | {fmt(a['blind_y'])} / {fmt(a['blind_x'])} | "
                 f"{fmt(a['lines_y'])} / {fmt(a['lines_x'])} | {fmt(a['route'])} | {fmt(a['blind_gate'])} | "
                 f"{(fmt(m['lines_y']) + ' / ' + fmt(m['lines_x'])) if m else '-'} |")
T.append('\n## The annulus against the 3 % gate, window by window (blind lines both)\n')
T.append('| level | both | annulus only | 3 % gate only | neither | any of mirror, gate, annulus |')
T.append('|---|---|---|---|---|---|')
for lab, L in out['levels'].items():
    v = L['annulus_vs_mean']
    T.append(f"| {lab} | {v['both']} | {v['annulus_only']} | {v['mean_only']} | {v['neither']} | {L['any_of_2_3_4']:.2f} |")
T.append('\n## Reproduction of the record and the identity\n')
T.append(f"- LAB geometry (R and U pitch of the window) equal to the record's: {geo} of {N} windows.")
for lab, L in out['levels'].items():
    r = L['reproduction']
    T.append(f"- {lab}: window corner equal {r['origin_equal']}/{N}, base line names equal {r['base_lines_equal']}/{N}, "
             f"base placed equal {r['base_placed_equal']}/{N}; annulus with no lines == pose's fit asserted on "
             f"{L['identity_asserted']}/{N} crops" + (f" (+{L['declared']['identity_asserted']} at the format's prior)"
                                                       if 'declared' in L else '') + '.')
T.append('\n## Annulus terms (blind list lines inside the spectral crop)\n')
for lab, L in out['levels'].items():
    t = L['annulus']['terms']
    T.append(f"- {lab}: lines y {fmt(t['lines_y'])}; x {fmt(t['lines_x'])}; share y {t['share_y_range']}, "
             f"x {t['share_x_range']}; axes with no line {t['axes_without_lines']}")
# ------------------------------------------------------------------ the diagnostic (diag_zoom.py), if run
DZ = {json.loads(p.read_text())['k']: json.loads(p.read_text())
      for p in sorted((TREE / 'scratch/e049-lattice-arms/diag_zoom').glob('w*.json'))}
if DZ and len(DZ) == N:
    out['diag_zoom'] = {}
    T.append('\n## Diagnostic: the annulus centre by zoom alone (diag_zoom.py; no argmax, 6 % gate, declared prior)\n')
    T.append('| level | prior | zoom placed | annulus placed | 3 % gate placed | zoom line y / x | zoom and gate both | gate only | zoom only |')
    T.append('|---|---|---|---|---|---|---|---|---|')
    for lab in LEVELS:
        for name in DZ[0]['levels'][lab]:
            z = [DZ[w['k']]['levels'][lab][name] for w in W]
            A = [(w['levels'][lab] if name == 'zoom' else w['levels'][lab]['declared'])['annulus']['placed'] for w in W]
            G = [w['levels'][lab]['mean']['placed'] for w in W]
            zp = [x['placed'] for x in z]
            d = dict(prior=z[0]['prior'], placed=share(zp), wrong=sum(x['placed'] and not x['correct'] for x in z),
                     lines_y=tally(x['lines'][0] for x in z), lines_x=tally(x['lines'][1] for x in z),
                     gate=tally((x['gate'] or 'pass').split(' ')[0] for x in z),
                     with_gate=dict(both=sum(a and b for a, b in zip(zp, G)), gate_only=sum(b and not a for a, b in zip(zp, G)),
                                    zoom_only=sum(a and not b for a, b in zip(zp, G))))
            out['diag_zoom'][f'{lab} {name}'] = d
            T.append(f"| {lab} | {d['prior']:.4f} | {d['placed']:.2f} | {share(A):.2f} | {share(G):.2f} | "
                     f"{fmt(d['lines_y'])} / {fmt(d['lines_x'])} | {d['with_gate']['both']} | {d['with_gate']['gate_only']} | "
                     f"{d['with_gate']['zoom_only']} |")
    out['cost']['diag_cpu_s_total'] = round(sum(x['total_s'] for x in DZ.values()), 1)
    (HERE / 'results.json').write_text(json.dumps(out, indent=1))
c = out['cost']
T.append(f"\nCost: {c['cpu_s_total']} cpu s over {N} windows (geometry {c['geometry_s_total']} s of it); "
         f"median wall {c['wall_s_per_window_median']} s a window at one process.")
(HERE / 'table.md').write_text('\n'.join(T) + '\n')
print('\n'.join(T))
