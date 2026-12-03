"""tables.py: the README's tables of measure/e049_steps_detector from the json outputs, none typed.

Reads scratch/e049-steps-detector/ (scores/, checks/ with twin_sites.py's twin-sites.json, lists/,
runs-*.json), the mean-of-three and red lists' `unclassified` blocks, the decode record
scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/events.jsonl, and for D's cost
against the plan STEP-TERMS-PLAN.md and the message of commit 30973bca (git log); writes
scratch/e049-steps-detector/tables.md and tables.json, and with --readme pastes tables.md verbatim
between the README's markers.

Run from the worktree root:  PYTHONPATH=src:. env/bin/python -m measure.e049_steps_detector.tables [--readme]
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import statistics as stats
import sys

import numpy as np

from measure.e049_steps_detector import captures as CAP
from measure.e049_steps_detector.check_lists import mean3_path

D = pathlib.Path(CAP.OUT)
SC = D / 'scores'
CK = D / 'checks'
DECODE = 'scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/events.jsonl'
README = pathlib.Path('measure/e049_steps_detector/README.md')
BEGIN, END = '<!-- tables.py: begin -->', '<!-- tables.py: end -->'
NAMES = [CAP.scan_name(d, n) for d, n in CAP.JOBS]


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def f3(v, d=3):
    return '-' if v is None else f'{v:+.{d}f}' if isinstance(v, float) else str(v)


def conf(d):
    return ', '.join(f'{k.replace("|", chr(92) + "|")} {v}' for k, v in sorted(d.items())) or '-'


def cmp_axis(C, ax):
    A = C['lines']['axes'][ax] if 'lines' in C else C['axes'][ax]
    dp = A['by_class'].get('drop|printer', {}).get('pair_median_error_px', {})
    return dict(lab=A['lab_lines'], found=A['found'], missed=A['missed'], false=A['false'], at_place=A['found_at_place'],
                constant=A['axis_constant_px'], mad=dp.get('mad'), measured=A['blind_lines'],
                confusion=A['confusion_blindcls_x_labfamily'])


def cmp_joints(C):
    L = C['lines'] if 'lines' in C else C
    J, R = L['joints'], L['joints_vs_ref']
    return dict(lab=J['lab_count'], measured=J['blind_count'], found=J['found'], missed=J['missed'], false=J['false'],
                at_place=J['found_at_place'], dx=J['dx_px'].get('median'),
                ref=dict(found=R['found'], missed=R['missed'], false=R['false'], at_place=R['found_at_place']))


def cell_row(S, ax):
    A = S['axes'][ax]; J = A['joints']
    return dict(truth=A['truth_lines'], measured=A['measured_lines'], found=A['found'], missed=A['missed'],
                false=A['false'], at_place=A['found_at_place'], constant=A.get('axis_constant_px'),
                confusion=A['confusion_measuredcls_x_truthfamily'],
                joints=dict(truth=J['truth_count'], measured=J['measured_count'], found=J['found'], missed=J['missed'],
                            false=J['false'], at_place=J['found_at_place']),
                pair_threshold_px=A['pair_threshold_px'])


PLAN = pathlib.Path('src/holo/receiver/docs/STEP-TERMS-PLAN.md')
FRAME_COMMIT = '30973bca'
ROW_FIXED = 'a fixed-position line on the row axis is reported, not inserted'
WHY_SHORT = {ROW_FIXED: 'fixed-position', 'a step only in the squared profile (a phase drift, not a joint)': 'phase drift',
             'at the field edge': 'field edge'}


def unclassified_rows(path, ax='rows'):
    """The entries of a blind list's `unclassified.AX` (rows by default): (position px, why); a
    fixed-position line carries x_px, the others pos_px."""
    U = load(path).get('unclassified', {}).get(ax, [])
    return [(float(u['x_px'] if 'x_px' in u else u['pos_px']), u.get('why', '?')) for u in U]


def u_match(pos, U, thr):
    """The nearest entry of U within thr of pos, else None."""
    if pos is None or not U:
        return None
    d, why, p = min((abs(pos - p), why, p) for p, why in U)
    return dict(px=p, why=why, d_px=d) if d <= thr else None


def split_rows_false(A, U):
    """A score's rows axis (score_steps): its false lines and its unpaired measured row joints,
    each set apart when it lies within the axis's pairing threshold of an entry of the blind
    list's unclassified.rows.  A port row joint is both a false line (src 'joints') and a false
    joint; set apart it leaves both counts."""
    thr = A['pair_threshold_px']
    ul = [dict(x, u=u_match(x['median_position_px'], U, thr)) for x in A['false_lines']]
    uj = [dict(px=x, u=u_match(x, U, thr)) for x in A['joints']['measured_unpaired_px']]
    return dict(lines=[x for x in ul if x['u']], joints=[x for x in uj if x['u']],
                false=A['false'] - sum(1 for x in ul if x['u']),
                joints_false=A['joints']['false'] - sum(1 for x in uj if x['u']), thr=thr)


def end_slope_px(nm):
    """The px the port's notes give for the lattice-frame candidates the END slope wrote in the
    scan frame, per axis (the merge's note carries a count only)."""
    import re
    V = load(D / 'lists' / f'{nm}.port.lines.json')['port_verdict']['axes']
    out = {}
    for ax in ('rows', 'cols'):
        px = []
        for n in V[ax]['notes']:
            m = re.match(r'^(rows|cols): \d+ lattice-frame candidates straight in the scan frame by their END slope \((.*)\)$', n)
            if m:
                px += [float(v) for v in re.findall(r'([\d.]+) px: END', m.group(2))]
        out[ax] = px
    return out


def truth_positions(T, ax):
    """score_steps' median position of every truth item of an axis (the samples of the truth's
    scan, no scraps), by id."""
    from measure.e049_blind_steps import score_steps as SS
    u = SS.samples(T, ax, [])
    return {r['id']: (r['cls'], float(np.median(SS.evaluate(r, u)))) for r in SS.read_items(T, ax, 'truth')}


def leaf_axis(path):
    """The scan axis an 'other' leaf of check_lists.py agree belongs to (None if none)."""
    p = path.split('.')
    if p[0] == 'pitch' or p[0] in ('rows', 'cols') or p[0] == 'unclassified':
        return p[1] if p[0] in ('pitch', 'unclassified') else p[0]
    if p[0] in ('page_affine_cells_to_px', 'page_pitch_px'):
        return {'0': 'rows', '1': 'cols'}.get(p[1])
    if p[0] == 'joints':
        return 'cols'
    if p[0] == 'joints_rows':
        return 'rows'
    return None


def plan_cost():
    """The plan's recorded serial cost of one 2400 dpi capture (section 1 and the F5 row of
    section 10) and the page-7 runs FRAME_COMMIT's message records."""
    import re
    import subprocess
    P = PLAN.read_text()
    s1 = re.search(r'Serial, one 2400 dpi A4 capture costs (\d+) s and ([\d.]+) GiB', P)
    f5 = next(l for l in P.splitlines() if l.startswith('| F5 |'))
    f5s = re.search(r'(\d+) s serial per 2400 dpi capture', f5)
    msg = subprocess.run(['git', 'log', '-1', '--format=%B', FRAME_COMMIT], capture_output=True, text=True).stdout
    fr = re.search(r"page 7's run (\d+) to (\d+) s against the stored (\d+)", msg)
    return dict(section1_s=int(s1.group(1)), section1_gib=float(s1.group(2)), f5_s=int(f5s.group(1)),
                frame_commit=FRAME_COMMIT, frame_p7_s=[int(fr.group(1)), int(fr.group(2))], frame_stored_s=int(fr.group(3)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--readme', action='store_true')
    a = ap.parse_args(argv)
    T = {}
    md = []
    runs = load(SC / 'runs.json')

    # ---------------------------------------------------------------- the checks
    p7 = load(CK / 'p7.json'); m3 = load(CK / 'mean3-repro-p7.json')
    md += ['### C1. The two reproductions', '',
           'From `checks/p7.json` and `checks/mean3-repro-p7.json` (check_lists.py; leaves compared exactly, '
           'list indices dropped from the key paths; the new lists name their scan by its absolute path). The two port '
           'checks leave out, on both sides, the two top-level blocks this measurement\'s driver adds and the reference '
           'lists do not carry, `port_verdict` and `capture` (check_lists.py `leaves(..., skip_top=(\'port_verdict\', '
           '\'capture\'))`); they are not compared.', '',
           '| check | reference | equal leaves | key paths that differ (leaves) | only in the new list | only in the reference | verdict |',
           '|---|---|---|---|---|---|---|']
    for tag, verdict in (('det-final2', p7['equal_to_det_final2_but_timing_and_path']),
                         ('port', p7['equal_to_wave1_port_but_sign_timing_and_path'])):
        R = p7[tag]
        md.append(f"| port, 2400-p7 | `{R['reference']}` | {R['equal_leaves']} | {conf(R['changed'])} | "
                  f"{conf(R['only_first'])} | {conf(R['only_second'])} | "
                  f"{'equal but ' + ('timing and path' if tag == 'det-final2' else 'the sign fields, timing and path') if verdict else 'DIFFERENT'} |")
    md.append(f"| mean of three, 2400-p7 (blind.py --workers 4) | `{m3['reference']}` | {m3['equal_leaves']} | "
              f"{conf(m3['changed'])} | {conf(m3['only_first'])} | {conf(m3['only_second'])} | "
              f"{'equal but workers, runtime and path' if m3['equal_but_workers_runtime_path'] else 'DIFFERENT'} |")
    md.append('')
    T['checks'] = dict(p7_det_final2=p7['equal_to_det_final2_but_timing_and_path'],
                       p7_wave1=p7['equal_to_wave1_port_but_sign_timing_and_path'],
                       mean3_repro=m3['equal_but_workers_runtime_path'])

    red_eq = runs['red_compare_lines_equal_to_t2_batch']
    ac, acd = {}, {}
    for nm in NAMES:
        for pair in ('port_lab', 'mean3_lab', 'red_lab'):
            S = load(SC / f'{nm}.{pair}.spacing.score.json')
            chk = S.get('against_compare', {}).get('checks', [])
            ac[(nm, pair)] = (sum(c['equal'] for c in chk), len(chk))
            acd[(nm, pair)] = [c['check'] for c in chk if not c['equal']]
    md += ['### C2. The instruments against each other', '',
           'From `scores/runs.json` (compare.py rerun, lines only, on the red-reference lists, its `lines` block against '
           'the T2 batch\'s `scratch/e049-blind/SCAN.compare.json`) and the `against_compare` block of '
           '`scores/SCAN.PAIR.spacing.score.json` (score_steps.py at the spacing threshold against compare.py\'s output of '
           'the same two lists, field by field).', '',
           '| scan | red: compare.py lines equal to T2\'s | port vs lab: score_steps = compare.py | mean3 vs lab | red vs lab |',
           '|---|---|---|---|---|']
    for nm in NAMES:
        md.append(f"| {nm} | {'yes' if red_eq[nm] else 'NO'} | " + ' | '.join(
            f'{ac[(nm, p)][0]} of {ac[(nm, p)][1]}' + (f" (differ: {', '.join(acd[(nm, p)])})" if acd[(nm, p)] else '')
            for p in ('port_lab', 'mean3_lab', 'red_lab')) + ' |')
    md.append('')
    T['instrument_checks'] = dict(red_equal=red_eq, against_compare={f'{k[0]} {k[1]}': v for k, v in ac.items()})

    # ---------------------------------------------------------------- lines against the lab
    md += ['### R1. Lines against the lab, under compare.py, per scan and axis', '',
           'From `scores/SCAN.{port,mean3,red}.compare-lines.json` (compare.py part 1: pairs within half the lab\'s '
           'printer spacing; found at place: drop|printer pairs within a quarter cell of the axis constant; constant: '
           'the median of the drop|printer pairs\' median errors, px; MAD: of those per-line medians). Each cell: '
           'found / missed / false / at place, constant (MAD). port: the receiver\'s lib/step_terms; mean3: blind.py '
           'with the mean-of-three reference; red: the T2 batch (blind.py with the red reference, '
           '`scratch/e049-blind/`).', '',
           '| scan | axis | lab | port | mean3 | red (T2) | confusion, port | confusion, mean3 if not the port\'s |',
           '|---|---|---|---|---|---|---|---|']
    R1 = {}
    for nm in NAMES:
        C = {w: load(SC / f'{nm}.{w}.compare-lines.json') for w in ('port', 'mean3', 'red')}
        for ax in ('rows', 'cols'):
            r = {w: cmp_axis(C[w], ax) for w in C}
            R1[f'{nm} {ax}'] = r
            cell = lambda x: f"{x['found']} / {x['missed']} / {x['false']} / {x['at_place']}, {f3(x['constant'])} ({f3(x['mad'])[1:] if x['mad'] is not None else '-'})"
            md.append(f"| {nm} | {ax} | {r['port']['lab']} | {cell(r['port'])} | {cell(r['mean3'])} | {cell(r['red'])} | "
                      f"{conf(r['port']['confusion'])} | "
                      f"{'same' if r['mean3']['confusion'] == r['port']['confusion'] else conf(r['mean3']['confusion'])} |")
    md.append('')
    # totals
    tot = {w: {ax: {k: sum(R1[f'{nm} {ax}'][w][k] for nm in NAMES) for k in ('lab', 'found', 'missed', 'false', 'at_place')}
               for ax in ('rows', 'cols')} for w in ('port', 'mean3', 'red')}
    md += ['Totals over the 14 scans (found / missed / false / at place of lab):', '',
           '| axis | port | mean3 | red (T2) |', '|---|---|---|---|']
    for ax in ('rows', 'cols'):
        md.append(f'| {ax} | ' + ' | '.join(f"{tot[w][ax]['found']} / {tot[w][ax]['missed']} / {tot[w][ax]['false']} / "
                                            f"{tot[w][ax]['at_place']} of {tot[w][ax]['lab']}" for w in ('port', 'mean3', 'red')) + ' |')
    md.append('')
    # the rows misses: class confusions (the port's row joints, which compare.py does not read, paired with a lab
    # printer line by score_steps at the same threshold) and lines the blind list left in unclassified.rows
    LP = {'port': lambda nm: D / 'lists' / f'{nm}.port.lines.json',
          'mean3': lambda nm: mean3_path(*CAP.JOBS[NAMES.index(nm)]),
          'red': lambda nm: f'{CAP.RED}/{nm}.blind.lines.json'}
    rm = {w: [] for w in ('port', 'mean3', 'red')}
    for nm in NAMES:
        for w in rm:
            A = load(SC / f'{nm}.{w}.compare-lines.json')['lines']['axes']['rows']
            missed = {x['id']: x for x in A['missed_lines']}
            conf_ids = {}
            if w == 'port':
                Ssp = load(SC / f'{nm}.port_lab.spacing.score.json')['axes']['rows']
                conf_ids = {m['truth']: m['measured'] for m in Ssp['misclassified'] if str(m['measured']).startswith('joints_rows')}
                jr = load(LP['port'](nm)).get('joints_rows', {}).get('lines', [])
            U = unclassified_rows(LP[w](nm)) if w != 'port' else []
            for lid, x in missed.items():
                e = dict(scan=nm, lab_id=lid, lab_px=x['median_position_px'])
                if lid in conf_ids:
                    k = int(conf_ids[lid].split('[')[1].rstrip(']'))
                    e.update(kind='row joint paired with a lab printer line', port_px=float(jr[k]['x_px']))
                elif (u := u_match(x['median_position_px'], U, A['pair_threshold_px'])):
                    e.update(kind='in the blind list\'s unclassified.rows', u_px=u['px'], u_why=WHY_SHORT.get(u['why'], u['why']),
                             d_px=u['d_px'])
                else:
                    e.update(kind='other')
                rm[w].append(e)
    md += ['The rows misses of these totals, by what the list holds at the lab\'s line: for the port, a row joint '
           '(`joints_rows`, which compare.py does not read) that score_steps.py at the same threshold '
           '(`scores/SCAN.port_lab.spacing.score.json`, `misclassified`) pairs with the lab\'s printer line, a class '
           'confusion compare.py counts as a missed line; for the blind lists, an entry of the list\'s own '
           '`unclassified.rows` within compare.py\'s pairing threshold of the lab\'s line (its `why` and the distance px):', '',
           '| list | rows missed | of them a class confusion (row joint) | of them in the list\'s unclassified.rows | other | where (scan: lab px -> what) |',
           '|---|---|---|---|---|---|']
    for w in rm:
        E = rm[w]
        md.append(f"| {w} | {len(E)} | {sum(e['kind'].startswith('row joint') for e in E)} | "
                  f"{sum(e['kind'].startswith('in the') for e in E)} | {sum(e['kind'] == 'other' for e in E)} | "
                  + ('; '.join(f"{e['scan'].replace('stage5-cmy8-', '')}: {e['lab_px']:.1f} -> "
                               + (f"row joint at {e['port_px']:.1f}" if 'port_px' in e else
                                  f"{e['u_why']} at {e['u_px']:.1f} ({e['d_px']:.1f})" if 'u_px' in e else 'nothing')
                               for e in E) or '-') + ' |')
    md.append('')
    T['R1_rows_misses'] = rm
    ctot ={w: {ax: {} for ax in ('rows', 'cols')} for w in ('port', 'mean3', 'red')}
    for nm in NAMES:
        for ax in ('rows', 'cols'):
            for w in ctot:
                for k, v in R1[f'{nm} {ax}'][w]['confusion'].items():
                    ctot[w][ax][k] = ctot[w][ax].get(k, 0) + v
    md += ['The class confusion (measured cls | lab family) summed over the 14 scans; drop\\|joint is a joint written as a '
           'dropped line (a false 4 px D step at 2400 dpi), joint\\|printer a printer line written as a joint:', '',
           '| axis | port | mean3 | red (T2) |', '|---|---|---|---|']
    for ax in ('rows', 'cols'):
        md.append(f'| {ax} | ' + ' | '.join(conf(ctot[w][ax]) for w in ('port', 'mean3', 'red')) + ' |')
    md.append('')
    T['R1'] = R1; T['R1_totals'] = tot; T['R1_confusion_totals'] = ctot

    md += ['### R2. The joints (scan columns) under compare.py', '',
           'From the same files, `lines.joints` and `lines.joints_vs_ref` (the reference: per joint the median x over the '
           'lab\'s v2 lists of the other pages at the same dpi, run_all.sh\'s rule). The lab\'s joints and the list\'s '
           '(its `joints` block and its cols lines of class joint not deduped) are paired by compare.py\'s `pair_joints`: '
           'greedily nearest first by |dx|, within the column axis\'s pairing threshold, half the lab\'s printer spacing '
           '(`lines.joints.pair_threshold_px`, its range in the table below). Each cell: found / missed / false / '
           'at place (|dx| <= half a lab cell), then the median dx px; "vs ref" the same four counts against the reference.', '',
           '| scan | lab | port | port vs ref | mean3 | mean3 vs ref | red (T2) | red vs ref |', '|---|---|---|---|---|---|---|---|']
    R2 = {}
    for nm in NAMES:
        r = {w: cmp_joints(load(SC / f'{nm}.{w}.compare-lines.json')) for w in ('port', 'mean3', 'red')}
        R2[nm] = r
        j = lambda x: f"{x['found']} / {x['missed']} / {x['false']} / {x['at_place']}, {f3(x['dx'])}"
        v = lambda x: f"{x['ref']['found']} / {x['ref']['missed']} / {x['ref']['false']} / {x['ref']['at_place']}"
        md.append(f"| {nm} | {r['port']['lab']} | {j(r['port'])} | {v(r['port'])} | {j(r['mean3'])} | {v(r['mean3'])} | "
                  f"{j(r['red'])} | {v(r['red'])} |")
    md.append('')
    jt = {w: {k: sum(R2[nm][w][k] for nm in NAMES) for k in ('lab', 'measured', 'found', 'missed', 'false', 'at_place')}
          for w in ('port', 'mean3', 'red')}
    md += ['Totals over the 14 scans: found / missed / false / at place of lab, measured count:', '',
           '| port | mean3 | red (T2) |', '|---|---|---|',
           '| ' + ' | '.join(f"{jt[w]['found']} / {jt[w]['missed']} / {jt[w]['false']} / {jt[w]['at_place']} of {jt[w]['lab']}, "
                            f"{jt[w]['measured']}" for w in ('port', 'mean3', 'red')) + ' |', '']
    T['R2'] = R2; T['R2_totals'] = jt
    # R1's column confusions in R2's joint counts: a joint|printer pair's joint left unpaired among the joints (a
    # false joint), a drop|joint pair's lab joint left unpaired among the joints (a missed joint)
    mv = {w: dict(jp=0, jp_false=0, dj=0, dj_missed=0, thr=[]) for w in ('port', 'mean3', 'red')}
    for nm in NAMES:
        for w in mv:
            Lc = load(SC / f'{nm}.{w}.compare-lines.json')['lines']
            jb = {p['blind_id'] for p in Lc['joints']['pairs']}; jl = {p['lab_id'] for p in Lc['joints']['pairs']}
            mv[w]['thr'].append(Lc['joints']['pair_threshold_px'])
            for p in Lc['axes']['cols']['pairs']:
                if p['class'] == 'joint|printer':
                    mv[w]['jp'] += 1; mv[w]['jp_false'] += int(p['blind']['id'] not in jb)
                elif p['class'] == 'drop|joint':
                    mv[w]['dj'] += 1; mv[w]['dj_missed'] += int(p['lab']['id'] not in jl)
    md += ['R1\'s column confusions in these counts (from the same files: a joint\\|printer pair whose joint is unpaired among '
           'the joints, a drop\\|joint pair whose lab joint is unpaired among the joints); joints pairing threshold px over '
           'the 14 scans, min .. max:', '',
           '| list | joint\\|printer pairs (R1) | of them false joints here | drop\\|joint pairs (R1) | of them missed joints here | threshold px |',
           '|---|---|---|---|---|---|']
    for w, x in mv.items():
        md.append(f"| {w} | {x['jp']} | {x['jp_false']} of {jt[w]['false']} | {x['dj']} | {x['dj_missed']} of {jt[w]['missed']} | "
                  f"{min(x['thr']):.1f} .. {max(x['thr']):.1f} |")
    md.append('')
    T['R2_confusion_moves'] = mv

    md += ['### R3. The same lists under score_steps.py\'s half-cell threshold, both joint axes', '',
           'From `scores/SCAN.{port_lab,mean3_lab}.cell.score.json` (pairs within half the truth\'s cell, k = 2; joints '
           'apart at place within a quarter cell; the lab\'s lists carry no row joints). Lines: found / missed / false / '
           'at place; joints: found / missed / false / at place of the lab\'s, measured count.', '',
           'Unclassified in blind.py: the port writes blind.py\'s row-axis fixed-position lines (the blind list\'s '
           '`unclassified.rows`) as row joints by construction, and score_steps.py reads a row joint both as a row-axis '
           'line and as a row joint, so one detection counted twice against the port. Here every false row-axis line '
           'and every unpaired row joint of the port\'s list that lies within the axis\'s pairing threshold of an entry '
           'of the mean-of-three list\'s `unclassified.rows` is set apart in its own column and taken out of the '
           'port\'s false counts: the column gives the row-axis lines so set apart (of them row joints) / the row joints '
           'so set apart.', '',
           '| scan | axis | lab lines | port lines | mean3 lines | port joints | mean3 joints | port, unclassified in blind.py: lines (of them row joints) / joints |',
           '|---|---|---|---|---|---|---|---|']
    R3 = {}
    r3u = dict(lines=0, lines_joints=0, joints=0)
    for nm in NAMES:
        S = {w: load(SC / f'{nm}.{w}_lab.cell.score.json') for w in ('port', 'mean3')}
        U = unclassified_rows(mean3_path(*CAP.JOBS[NAMES.index(nm)]))
        for ax in ('rows', 'cols'):
            r = {w: cell_row(S[w], ax) for w in S}
            uc = '-'
            if ax == 'rows':
                sp = split_rows_false(S['port']['axes']['rows'], U)
                r['port']['false_with_unclassified'] = r['port']['false']
                r['port']['false'] = sp['false']
                r['port']['joints']['false_with_unclassified'] = r['port']['joints']['false']
                r['port']['joints']['false'] = sp['joints_false']
                r['port']['unclassified_in_blind'] = dict(lines=[(x['median_position_px'], x['src']) for x in sp['lines']],
                                                          joints=[x['px'] for x in sp['joints']])
                nlj = sum(1 for x in sp['lines'] if x['src'] == 'joints')
                r3u['lines'] += len(sp['lines']); r3u['lines_joints'] += nlj; r3u['joints'] += len(sp['joints'])
                uc = f"{len(sp['lines'])} ({nlj}) / {len(sp['joints'])}"
            R3[f'{nm} {ax}'] = r
            l = lambda x: f"{x['found']} / {x['missed']} / {x['false']} / {x['at_place']}"
            jj = lambda x: f"{x['joints']['found']} / {x['joints']['missed']} / {x['joints']['false']} / {x['joints']['at_place']} of {x['joints']['truth']}, {x['joints']['measured']}"
            md.append(f"| {nm} | {ax} | {r['port']['truth']} | {l(r['port'])} | {l(r['mean3'])} | {jj(r['port'])} | {jj(r['mean3'])} | {uc} |")
    md.append('')
    r3t = {w: {k: sum(R3[f'{nm} rows'][w][k] for nm in NAMES) for k in ('found', 'missed', 'false')} for w in ('port', 'mean3')}
    r3tj = {w: sum(R3[f'{nm} rows'][w]['joints']['false'] for nm in NAMES) for w in ('port', 'mean3')}
    md += [f"Rows over the 14 scans: found / missed / false {r3t['port']['found']} / {r3t['port']['missed']} / "
           f"{r3t['port']['false']} (port, the unclassified set apart), {r3t['mean3']['found']} / {r3t['mean3']['missed']} / "
           f"{r3t['mean3']['false']} (mean3); false row joints {r3tj['port']} / {r3tj['mean3']}; set apart as unclassified in "
           f"blind.py: {r3u['lines']} row-axis lines ({r3u['lines_joints']} of them row joints) and {r3u['joints']} row joints.", '']
    T['R3'] = R3; T['R3_unclassified_totals'] = r3u; T['R3_rows_totals'] = dict(lines=r3t, false_row_joints=r3tj)

    # ---------------------------------------------------------------- port against mean3
    ag = load(CK / 'agree.json')
    md += ['### R4. The port against the mean-of-three lists', '',
           'From `checks/agree.json` (check_lists.py agree: the port\'s list on the blind list\'s keys, exact; the keys the '
           'port adds and those that differ by construction set apart) and `scores/SCAN.port_mean3.{cell,spacing}.score.json` '
           '(score_steps.py with the mean-of-three list, blind.py\'s, as the truth and the port\'s as the measured list; '
           'per axis found / missed / false, column joints found / false; "cell": pairs within half the mean-of-three '
           'list\'s cell on the axis, "spacing": pairs within half the median spacing of its printer lines on the axis).', '',
           'The last column counts, from the port\'s notes (`port_verdict.axes.AX.notes`), the two places where the port departs '
           'from blind.py by design (section 1 of STEP-TERMS-PLAN): pooled lines merged with a neighbour closer than the pool '
           'window, and lattice-frame candidates written in the scan frame by their END slope (30973bca); rows / cols.', '',
           'Row joints: the port writes blind.py\'s row-axis fixed-position lines (`unclassified.rows`, "a fixed-position line '
           'on the row axis is reported, not inserted") as `joints_rows`, by construction; check_lists.py takes them out '
           'before its comparison and their counts must agree (otherwise a difference). score_steps.py reads them, so in the '
           'rows columns every false row-axis line of the port within the axis\'s pairing threshold of an entry of the '
           'mean-of-three list\'s `unclassified.rows` is set apart as unclassified in blind.py and taken out of the false '
           'count; the column "rows unclassified in blind.py" gives them, cell / spacing (of them row joints).', '',
           '| scan | identical on the blind keys | differing leaves | differing lists and lines by class (the other leaves: pitches, counts, the joint lattice, the page affine; `checks/agree.json`) | rows, cell | cols, cell | '
           'col joints, cell | rows, spacing | cols, spacing | rows unclassified in blind.py, cell / spacing | lines port / mean3 (rows, cols, joints) | merged; END-slope frame |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|']
    R4 = {}
    import re
    def note_counts(nm):
        V = load(D / 'lists' / f'{nm}.port.lines.json')['port_verdict']['axes']
        out = {}
        for ax in ('rows', 'cols'):
            mg = sl = 0
            for n in V[ax]['notes']:
                m = re.match(r'^(rows|cols): (\d+) pooled lines merged with a neighbour', n)
                if m: mg += int(m.group(2))
                m = re.match(r'^(rows|cols): (\d+) lattice-frame candidates straight in the scan frame by their END slope', n)
                if m: sl += int(m.group(2))
            out[ax] = (mg, sl)
        return out
    U3 = {nm: unclassified_rows(mean3_path(*CAP.JOBS[NAMES.index(nm)])) for nm in NAMES}
    for nm in NAMES:
        A = ag[nm]
        S = {t: load(SC / f'{nm}.port_mean3.{t}.score.json') for t in ('cell', 'spacing')}
        sp = {t: split_rows_false(S[t]['axes']['rows'], U3[nm]) for t in S}
        fals = lambda t, ax: sp[t]['false'] if ax == 'rows' else S[t]['axes'][ax]['false']
        x = lambda t, ax: f"{S[t]['axes'][ax]['found']} / {S[t]['axes'][ax]['missed']} / {fals(t, ax)}"
        jc = S['cell']['axes']['cols']['joints']
        cnt = A['counts_by_class']
        n = lambda who, blk: sum(cnt[f'{who} {blk}'].values())
        R4[nm] = dict(identical=A['identical_on_blind_keys'], n_differences=A['n_differences'],
                      by_class=A['lines_differing_by_class'],
                      cell={ax: dict({k: S['cell']['axes'][ax][k] for k in ('found', 'missed')}, false=fals('cell', ax)) for ax in ('rows', 'cols')},
                      spacing={ax: dict({k: S['spacing']['axes'][ax][k] for k in ('found', 'missed')}, false=fals('spacing', ax)) for ax in ('rows', 'cols')},
                      rows_unclassified_in_blind={t: [(y['median_position_px'], y['src']) for y in sp[t]['lines']] for t in sp})
        nc = note_counts(nm)
        short = lambda d: (conf({k: v for k, v in d.items() if not k.startswith('other:')})
                           + (f"; {sum(v for k, v in d.items() if k.startswith('other:'))} other leaves" if any(k.startswith('other:') for k in d) else ''))
        ucs = lambda t: f"{len(sp[t]['lines'])} ({sum(1 for y in sp[t]['lines'] if y['src'] == 'joints')})"
        md.append(f"| {nm} | {'yes' if A['identical_on_blind_keys'] else 'no'} | {A['n_differences']} | "
                  f"{short(A['lines_differing_by_class'])} | {x('cell', 'rows')} | {x('cell', 'cols')} | "
                  f"{jc['found']} / {jc['false']} | {x('spacing', 'rows')} | {x('spacing', 'cols')} | {ucs('cell')} / {ucs('spacing')} | "
                  f"{n('port', 'rows')}, {n('port', 'cols')}, {n('port', 'joints')} / {n('blind', 'rows')}, {n('blind', 'cols')}, {n('blind', 'joints')} | "
                  f"{nc['rows'][0]} / {nc['cols'][0]}; {nc['rows'][1]} / {nc['cols'][1]} |")
        R4[nm]['merged'] = {ax: nc[ax][0] for ax in nc}; R4[nm]['end_slope_frame'] = {ax: nc[ax][1] for ax in nc}
    md.append('')
    T['R4'] = R4

    md += ['### R4b. Where the port and the mean-of-three lists differ, line by line', '',
           'From `scores/SCAN.port_mean3.cell.score.json` (the mean-of-three list as the truth, pairs within half its cell): '
           'per axis the mean-of-three lines the port does not have (the line\'s cls at its median position px, '
           'score_steps.py\'s), the port\'s lines the mean-of-three list does not have, the pairs whose class differs '
           '(the mean-of-three line\'s own cls -> the port\'s, at the mean-of-three line\'s median position px; the '
           'scorer\'s family and the line\'s id in brackets), and the column / row joints unpaired on either side. A port '
           'row-axis line or row joint within the pairing threshold of an entry of the mean-of-three list\'s '
           '`unclassified.rows` is marked [unclassified in blind.py: its why]. Scans with identical lists are left out.', '',
           '| scan | axis | only in mean3 | only in the port | class changed (mean3 -> port) | joints only in mean3 / only in the port px |',
           '|---|---|---|---|---|---|']
    R4b = {}
    for nm in NAMES:
        if ag[nm]['identical_on_blind_keys']:
            continue
        S = load(SC / f'{nm}.port_mean3.cell.score.json')
        Tm = load(mean3_path(*CAP.JOBS[NAMES.index(nm)]))
        for ax in ('rows', 'cols'):
            A = S['axes'][ax]; J = A['joints']; thr = A['pair_threshold_px']
            tp = truth_positions(Tm, ax)
            U = U3[nm] if ax == 'rows' else []
            um = lambda px: (lambda u: f" [unclassified in blind.py: {WHY_SHORT.get(u['why'], u['why'])}]" if u else '')(u_match(px, U, thr))
            pos = lambda x: '-' if x['median_position_px'] is None else f"{x['median_position_px']:.1f}"
            sites = []
            ms = '; '.join(f"{x['cls']} at {pos(x)}" for x in A['missed_lines']) or '-'
            sites += [('only in mean3', x['median_position_px']) for x in A['missed_lines']]
            fl = '; '.join(f"{x['cls']} at {pos(x)}{um(x['median_position_px'])}" for x in A['false_lines']) or '-'
            sites += [('only in the port' + (' (row joint)' if x['src'] == 'joints' else ''), x['median_position_px']) for x in A['false_lines']]
            chg = [p for p in A['pairs'] if (p['truth']['family'] == 'printer') != (p['measured']['cls'] == 'drop')]
            cc = '; '.join(f"{tp[p['truth']['id']][0]} -> {p['measured']['cls']} at {tp[p['truth']['id']][1]:.1f} px "
                           f"[{p['truth']['family']} {p['truth']['id']}]" for p in chg) or '-'
            sites += [('class changed', tp[p['truth']['id']][1]) for p in chg]
            jj = (', '.join(f'{x:.1f}' for x in J['truth_unpaired_px']) or '-') + ' / ' + \
                 (', '.join(f'{x:.1f}{um(x)}' for x in J['measured_unpaired_px']) or '-')
            sites += [('joint only in mean3', x) for x in J['truth_unpaired_px']] + \
                     [('joint only in the port', x) for x in J['measured_unpaired_px']]
            R4b[f'{nm} {ax}'] = dict(threshold_px=thr, positions=sites)
            if ms == fl == cc == '-' and jj == '- / -':
                continue
            md.append(f'| {nm} | {ax} | {ms} | {fl} | {cc} | {jj} |')
    md.append('')
    T['R4b'] = R4b

    # each R4b position and each differing joint against the px of the port's notes
    md += ['### R4c. The differences against the port\'s notes, by position', '',
           'For each scan R4b leaves in: every position R4b prints, and the x px of every port joint that check_lists.py '
           'finds differing in value only (`checks/agree.json`, `joints.lines.N.*`), grouped per axis into sites '
           '(positions within the axis\'s pairing threshold of R4b, half the mean-of-three list\'s cell, of each other are '
           'one site: a port joint paired with a mean-of-three line is printed twice, as a class change and as a joint '
           'only in the port). A site is matched to the END-slope frame when one of its positions lies within that '
           'threshold of a px the port\'s note gives for a lattice-frame candidate it wrote in the scan frame by its END '
           'slope; else to an entry of the mean-of-three list\'s `unclassified.rows` or `unclassified.cols` on the axis '
           'within the threshold (its entries counted in their own column); else it is unmatched. The merge\'s note carries a count and no px, so the merge can be tied to a site by count '
           'only (merged: the note\'s count on the axis). The other leaves of `checks/agree.json` (pitches, counts, the '
           'joint lattice, the page affine) are assigned to an axis by their key (pitch.AX, AX.*, joints.* to cols, '
           'joints_rows to rows, page_affine_cells_to_px and page_pitch_px by their index) and attributed to the END-slope '
           'frame where that axis has a matched site, else to the merge where that axis has a merge count, else to '
           'nothing.', '',
           '| scan | axis | END-slope note px | sites | at an END-slope px | entries of the mean-of-three list\'s unclassified.AX | at one of them (the port\'s kinds) | unmatched (px) | sites that are a port drop line only | merged | other differing keys of the axis (R4\'s other leaves; joints_rows where its count differs) | attributed to |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|']
    R4c = {}
    for nm in NAMES:
        if ag[nm]['identical_on_blind_keys']:
            continue
        es = end_slope_px(nm)
        Pj = load(D / 'lists' / f'{nm}.port.lines.json')['joints']['lines']
        dj = sorted({int(d[2].split('.')[2]) for d in ag[nm]['differences'] if d[2].startswith('joints.lines.')
                     and d[2].split('.')[2].isdigit()})
        others = {}
        for d in ag[nm]['differences']:
            full = d[2]
            if full.split('.')[0] in ('rows', 'cols', 'joints') and len(full.split('.')) > 1 and full.split('.')[1] == 'lines':
                continue
            axd = leaf_axis(full)
            others.setdefault(axd, []).append(d[0])
        for ax in ('rows', 'cols'):
            Uax = U3[nm] if ax == 'rows' else unclassified_rows(mean3_path(*CAP.JOBS[NAMES.index(nm)]), 'cols')
            E = list(R4b.get(f'{nm} {ax}', {}).get('positions', []))
            thr = R4b.get(f'{nm} {ax}', {}).get('threshold_px') or load(SC / f'{nm}.port_mean3.cell.score.json')['axes'][ax]['pair_threshold_px']
            if ax == 'cols':
                E += [('differing joint', float(Pj[i]['x_px'])) for i in dj]
            E = sorted((p, k) for k, p in E if p is not None)
            groups = []
            for p, k in E:
                if groups and p - groups[-1][-1][0] <= thr:
                    groups[-1].append((p, k))
                else:
                    groups.append([(p, k)])
            res = dict(end=[], unclassified=[], unmatched=[])
            for g in groups:
                ps = [p for p, _ in g]; kinds = sorted({k for _, k in g})
                if es[ax] and min(abs(p - q) for p in ps for q in es[ax]) <= thr:
                    res['end'].append(dict(px=ps, kinds=kinds))
                elif any(u_match(p, Uax, thr) for p in ps):
                    u = next(u_match(p, Uax, thr) for p in ps if u_match(p, Uax, thr))
                    res['unclassified'].append(dict(px=ps, kinds=kinds, why=WHY_SHORT.get(u['why'], u['why'])))
                else:
                    res['unmatched'].append(dict(px=ps, kinds=kinds))
            mg = R4[nm]['merged'][ax]
            ol = others.get(ax, [])
            att = ('the END-slope frame' if res['end'] else 'the merge (by count)' if mg else 'nothing') if ol else '-'
            R4c[f'{nm} {ax}'] = dict(end_slope_note_px=es[ax], sites=len(groups), threshold_px=thr, merged=mg, unclassified_entries=len(Uax),
                                     other_leaves=ol, attributed_to=att, **res)
            if not groups and not ol:
                continue
            kinds_u = {}
            for g in res['unclassified']:
                kk = 'row joint' if any('joint' in k for k in g['kinds']) else 'line'
                kinds_u[kk] = kinds_u.get(kk, 0) + 1
            drops_port = sum(1 for g in groups if {k for _, k in g} == {'only in the port'})
            R4c[f'{nm} {ax}']['drops_only_in_the_port'] = drops_port
            md.append(f"| {nm} | {ax} | {', '.join(f'{q:.1f}' for q in es[ax]) or '-'} | {len(groups)} | {len(res['end'])} | "
                      f"{len(Uax)} | {len(res['unclassified'])}" + (f" ({', '.join(f'{k} {v}' for k, v in sorted(kinds_u.items()))})" if kinds_u else '')
                      + f" | {len(res['unmatched'])}" + (f" ({'; '.join(', '.join(f'{p:.1f}' for p in g['px']) for g in res['unmatched'])})" if res['unmatched'] else '')
                      + f" | {drops_port} | {mg} | {len(ol)} | {att} |")
        if None in others:
            R4c[f'{nm} unassigned'] = others[None]
            md.append(f"| {nm} | - | | | | | | | | | {len(others[None])} ({', '.join(others[None])}) | nothing (no axis) |")
    md.append('')
    T['R4c'] = R4c

    # ---------------------------------------------------------------- healthy captures
    H = load(SC / 'healthy.json')
    md += ['### R5. The port on healthy captures', '',
           'From `scores/healthy.json` (the port\'s lists `lists/NAME.port.lines.json`, counted: every line and joint on a '
           'healthy capture is false). Lines rows / cols; joints on the column axis / row axis; measured: the profile\'s '
           '`measured` and each axis\'s; declared: the row\'s declared-pitch check applied after the fact '
           '(plugins/steps.py `held_to_declared`, 15 %); net: the axis\'s net sign. Reasons in R6.', '',
           '| capture | group | dpi | k | planes | lines rows / cols | joints cols / rows | lines and joints by kind | '
           'measured: profile, rows, cols | declared check | net rows / cols |', '|---|---|---|---|---|---|---|---|---|---|---|']
    R5 = {}
    for nm, h in H.items():
        c = h['capture']
        if h['missing']:
            md.append(f"| {nm} | {c['group']} | {c['dpi']} | {c['k']} | - | no list (see `{h['log']}`) | | | | | |")
            R5[nm] = dict(missing=True); continue
        V = h['verdict']; ax = V['axes']; dc = V['declared_check']
        kinds = '; '.join(f"{blk} {conf(kd)}" for blk, kd in
                          (('rows', h['lines_by_kind']['rows']), ('cols', h['lines_by_kind']['cols']),
                           ('joints', h['joints_by_kind']['cols']), ('row joints', h['joints_by_kind']['rows'])) if kd) or 'none'
        md.append(f"| {nm} | {c['group']} | {c['dpi']} | {c['k']} | {V['n_planes']} | {h['lines']['rows']} / {h['lines']['cols']} | "
                  f"{h['joints']['cols']} / {h['joints']['rows']} | {kinds} | {V['measured']}, {ax['rows']['measured']}, "
                  f"{ax['cols']['measured']} | {dc['measured']} (declared cell {dc['declared_px']:.3f} px) | "
                  f"{ax['rows']['net_sign']} / {ax['cols']['net_sign']} |")
        R5[nm] = dict(lines=h['lines'], joints=h['joints'], measured=V['measured'],
                      axes_measured={k: ax[k]['measured'] for k in ax}, declared=dc['measured'])
    md.append('')
    tl = sum(h['lines']['rows'] + h['lines']['cols'] for h in H.values() if not h['missing'])
    tj = sum(h['joints']['cols'] + h['joints']['rows'] for h in H.values() if not h['missing'])
    md.append(f"Over the {sum(not h['missing'] for h in H.values())} healthy captures with a list: {tl} lines and {tj} joints, all false.")
    md.append('')
    md += ['By group (captures; measured True on both axes; lines rows / cols; joints cols / rows):', '',
           '| group | dpi | captures | both axes measured | lines rows / cols | joints cols / rows |', '|---|---|---|---|---|---|']
    gt = {}
    for nm, h in H.items():
        if h['missing']:
            continue
        g = gt.setdefault((h['capture']['group'], h['capture']['dpi']), dict(n=0, both=0, lr=0, lc=0, jc=0, jr=0))
        g['n'] += 1; g['both'] += int(all(h['verdict']['axes'][a]['measured'] for a in ('rows', 'cols')))
        g['lr'] += h['lines']['rows']; g['lc'] += h['lines']['cols']; g['jc'] += h['joints']['cols']; g['jr'] += h['joints']['rows']
    for (grp, dpi), g in sorted(gt.items(), key=lambda kv: (kv[0][0] != 'twin', -kv[0][1])):
        md.append(f"| {grp} | {dpi} | {g['n']} | {g['both']} | {g['lr']} / {g['lc']} | {g['jc']} / {g['jr']} |")
    md.append('')
    T['R5_groups'] = {f'{k[0]} {k[1]}': v for k, v in gt.items()}
    T['R5'] = R5; T['R5_totals'] = dict(lines=tl, joints=tj)

    md += ['### R5b. Where the port puts joints on healthy captures', '',
           'From the same lists: the column joints\' x px and the row joints\' y px (`joints.lines[].x_px`, '
           '`joints_rows.lines[].x_px`, which carries the row position), sorted; the twins\' px are the twin\'s, '
           'after the lab\'s insertions (in the untouched scan\'s px: R5c).', '', '| capture | column joints x px | row joints y px |', '|---|---|---|']
    for nm, h in H.items():
        if h['missing'] or not (h['joints']['cols'] or h['joints']['rows']):
            continue
        L = load(h['list'])
        xs = sorted(j.get('x_px') for j in L.get('joints', {}).get('lines', []))
        ys = sorted((j.get('y_px') if j.get('y_px') is not None else j.get('x_px')) for j in L.get('joints_rows', {}).get('lines', []))
        md.append(f"| {nm} | {', '.join(f'{x:.1f}' for x in xs) or '-'} | {', '.join(f'{y:.1f}' for y in ys) or '-'} |")
    md.append('')

    TS = load(CK / 'twin-sites.json')['twins']
    SITES = ('at a reinserted line', 'at a joint', 'neither')
    md += ['### R5c. The twins\' false findings mapped back to the scan\'s px', '',
           'From `checks/twin-sites.json` (twin_sites.py): every line and joint of the port\'s list of a twin (all false), '
           'each of its points taken from the twin\'s px to the untouched scan\'s by the lab\'s own source map (the warp '
           'that made the twin, as its sidecar `scratch/typed-11-11/SCAN-reinserted.tiff.json` names the list: rows '
           'first, the n-th row line inserting round(n w) - round((n - 1) w) px, then the columns, a printer line the same '
           'with its axis\'s w, a joint its `width_px`, round(loss_px); w = the list\'s `w_px_per_dot`, half the device '
           'pitch; reinsert_lines_v2.py through repair.py, the twin of 2400-p7 by the v1 warp of reinsert_lines.py from a '
           'list whose 11 wandering column lines are its joints), so the px the lab inserted before each point are '
           'subtracted; then set against that list\'s lines and joints on the finding\'s axis, the median distance over '
           'the finding\'s points: at a reinserted line (the nearest printer line within half a cell, w), at a joint (else the '
           'nearest joint within half a cell), or neither. Lines: the port\'s rows and cols lines; joints: its column and '
           'row joints (a line with a joint on it and its joint are both counted). The check: 300 random scan px forward '
           'through the lab\'s `Lines.forward` and back through the twin\'s source map, on themselves.', '',
           '| twin | warp | lines: at a reinserted line / at a joint / neither | joints: at a reinserted line / at a joint / neither | '
           'the scan px of the findings at a site (kind, nearest lab item, distance px) | check: back on themselves |',
           '|---|---|---|---|---|---|']
    R5c = {}
    tot5c = {w: {k: 0 for k in SITES} for w in ('line', 'joint')}
    dist = {w: [] for w in ('line', 'joint')}
    for tw, r in TS.items():
        cnt = {w: {k: sum(1 for f in r['findings'] if f['what'] == w and f['site'] == k) for k in SITES} for w in ('line', 'joint')}
        for w in cnt:
            for k in SITES:
                tot5c[w][k] += cnt[w][k]
        for f in r['findings']:
            dist[f['what']].append(min(f['d_line_px'], f['d_joint_px']) / (2 * f['half_cell_px']))
        at = '; '.join(f"{f['block']} {f['scan_px']:.1f} ({f['nearest_line'] if f['site'].endswith('line') else f['nearest_joint']}, "
                       f"{(f['d_line_px'] if f['site'].endswith('line') else f['d_joint_px']):.1f})"
                       for f in r['findings'] if f['site'] != 'neither') or '-'
        rt = r['roundtrip']
        md.append(f"| {tw} | {r['warp']} | " + ' / '.join(str(cnt['line'][k]) for k in SITES) + ' | '
                  + ' / '.join(str(cnt['joint'][k]) for k in SITES) + f" | {at} | {rt['back_on_themselves']} of {rt['points']} |")
        R5c[tw] = cnt
    md.append(f"| total | | " + ' / '.join(str(tot5c['line'][k]) for k in SITES) + ' | '
              + ' / '.join(str(tot5c['joint'][k]) for k in SITES) + ' | | |')
    md.append('')
    bins = [(0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, float('inf'))]
    md += ['The same findings by the distance to the nearest lab item of either kind, in lab cells (half a cell is the '
           'rule above):', '',
           '| findings | ' + ' | '.join(f'<= {b}' if a == 0 else (f'{a} .. {b}' if b != float('inf') else f'> {a}') for a, b in bins) + ' |',
           '|---|' + '---|' * len(bins)]
    for w in ('line', 'joint'):
        md.append(f'| {w}s | ' + ' | '.join(str(sum(1 for d in dist[w] if (a < d <= b) or (a == 0 and d <= b))) for a, b in bins) + ' |')
    md.append('')
    T['R5c'] = R5c; T['R5c_totals'] = tot5c; T['R5c_distance_cells'] = dist

    md += ['### R6. The verdicts\' reasons on healthy captures', '',
           'From `scores/healthy.json`: per capture and axis the axis\'s `reason` (empty when measured), its `net_reason`, '
           'the device pitch px, and the declared check\'s reason where it refused.', '',
           '| capture | axis | device pitch px | reason | net reason | declared check |', '|---|---|---|---|---|---|']
    for nm, h in H.items():
        if h['missing']:
            continue
        V = h['verdict']
        for ax in ('rows', 'cols'):
            A = V['axes'][ax]; dca = V['declared_check']['axes'][ax]
            md.append(f"| {nm} | {ax} | {A['device_pitch_px']:.4f} | {A['reason'] or '-'} | {A['net_reason'] or '-'} | "
                      f"{dca['reason'] if not dca['measured'] and dca['reason'] != A['reason'] else '-'} |")
    md.append('')

    md += ['### R6b. The net-shift verdict on the untouched scans beside the twins', '',
           'From the port\'s lists of the 14 untouched scans (`lists/SCAN.port.lines.json`, `port_verdict.axes.AX`) and '
           'of their twins (`scores/healthy.json`, as R6): per axis the axis\'s `measured`, its `net_sign` and its '
           '`net_reason`; the stepped scan first, its twin beside it.', '',
           '| scan | axis | untouched: measured, net sign | untouched: net reason | twin: measured, net sign | twin: net reason |',
           '|---|---|---|---|---|---|']
    R6b = {}
    for nm in NAMES:
        Vu = load(D / 'lists' / f'{nm}.port.lines.json')['port_verdict']['axes']
        Vt = H[nm + '-reinserted']['verdict']['axes']
        for ax in ('rows', 'cols'):
            u, t = Vu[ax], Vt[ax]
            md.append(f"| {nm} | {ax} | {u['measured']}, {u['net_sign']} | {u['net_reason'] or '-'} | "
                      f"{t['measured']}, {t['net_sign']} | {t['net_reason'] or '-'} |")
            R6b[f'{nm} {ax}'] = dict(untouched=dict(measured=u['measured'], net_sign=u['net_sign'], net_reason=u['net_reason']),
                                     twin=dict(measured=t['measured'], net_sign=t['net_sign'], net_reason=t['net_reason']))
    md.append('')
    nr = lambda who: collections.Counter((v[who]['net_reason'] or '-').split(':')[0].split(' (')[0] for v in R6b.values())
    nsu = sum(1 for v in R6b.values() if v['untouched']['net_sign']); nst = sum(1 for v in R6b.values() if v['twin']['net_sign'])
    md += [f"Axes with a net sign (non-zero): {nsu} of {len(R6b)} untouched, {nst} of {len(R6b)} twins. The net reasons by "
           f"their opening words: untouched {conf(nr('untouched'))}; twins {conf(nr('twin'))}.", '']
    T['R6b'] = R6b; T['R6b_counts'] = dict(untouched_net_sign=nsu, twin_net_sign=nst, axes=len(R6b),
                                           reasons_untouched=nr('untouched'), reasons_twin=nr('twin'))

    # ---------------------------------------------------------------- cost
    allL = {}
    for nm in list(CAP.ALL):
        p = D / 'lists' / f'{nm}.port.lines.json'
        if p.exists():
            L = load(p); allL[nm] = dict(c=CAP.ALL[nm], t=L['timing'], shape=L['scan_shape_hw'])
    md += ['### R7. The port\'s cost per capture, by dpi and planes', '',
           'From the `timing` block of every `lists/NAME.port.lines.json`: measure_profile alone, serial '
           '(OMP_NUM_THREADS=1), wall and cpu (user + system) of the child process, peak RSS of the child; the sha256 and '
           'the list\'s writing are outside. Up to four captures ran at once (RUN.md), so the wall carries their '
           'contention; the cpu less so. median (min .. max).', '',
           'Band stages: the time inside `_axis.run_bands` (both passes, both axes); the rest: the wall minus it (the pools, '
           'the tracks, the per-line measurement and the sign\'s reader, serial).', '',
           'The ab rows are split by planes and by the profile\'s and each axis\'s measured flag (profile; rows, cols): '
           'an axis refused at pass 1 runs no pass 2, so a refused run\'s cost is not that of a measured profile; the '
           'pass-2 column: the band stages of `timing.band_stage_s` named pass 2 in the group\'s runs.', '',
           '| dpi | planes | group | measured: profile; rows, cols | captures | px (h x w, median) | wall s | cpu s | band stages s | the rest s | peak RSS GiB | pass-2 stages |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|']
    groups = {}
    for nm, x in allL.items():
        V = load(D / 'lists' / f'{nm}.port.lines.json')['port_verdict']
        x['planes'] = V['n_planes']
        x['meas'] = (V['measured'], V['axes']['rows']['measured'], V['axes']['cols']['measured'])
        key = (x['c']['dpi'], x['c']['group']) + ((x['planes'], x['meas']) if x['c']['group'] == 'ab' else ())
        groups.setdefault(key, []).append((nm, x))
    R7 = {}
    for key in sorted(groups, key=lambda k: (-k[0], k[1], k[2:] and k[2], k[2:] and str(k[3]))):
        xs = groups[key]
        pl = sorted({x['planes'] for _, x in xs})
        ms = sorted({x['meas'] for _, x in xs})
        p2 = sorted({k.split(' (')[0] for _, x in xs for k in x['t']['band_stage_s'] if 'pass 2' in k})
        w = [x['t']['wall_s'] for _, x in xs]; cp = [x['t']['cpu_s'] for _, x in xs]
        r = [x['t']['peak_rss_bytes'] / 2**30 for _, x in xs]
        hw = [x['shape'] for _, x in xs]
        mh = sorted(hw, key=lambda s: s[0] * s[1])[len(hw) // 2]
        rng = lambda v, d=0: f"{stats.median(v):.{d}f} ({min(v):.{d}f} .. {max(v):.{d}f})"
        bs = [sum(x['t']['band_stage_s'].values()) for _, x in xs]
        rest = [x['t']['wall_s'] - b for (_, x), b in zip(xs, bs)]
        mstr = ' / '.join(f'{m[0]}; {m[1]}, {m[2]}' for m in ms)
        md.append(f"| {key[0]} | {', '.join(map(str, pl))} | {key[1]} | {mstr} | {len(xs)} | {mh[0]} x {mh[1]} | {rng(w)} | {rng(cp)} | "
                  f"{rng(bs)} | {rng(rest)} | {rng(r, 2)} | {', '.join(p2) or 'none'} |")
        lab = f'{key[0]} {key[1]}' + (f' {key[2]}pl {mstr}' if key[1] == 'ab' else '')
        R7[lab] = dict(n=len(xs), wall=w, cpu=cp, rss_gib=r, names=[nm for nm, _ in xs], measured=ms, pass2=p2)
    md.append('')
    T['R7'] = R7

    ev = [json.loads(l) for l in open(DECODE)]
    jd = [e for e in ev if e.get('type') == 'JobDone' and e.get('plugin') == 'steps']
    p7L = allL.get('stage5-cmy8-2400-p7')
    md += ['### R8. The steps row inside the one decode record', '',
           f'From `{DECODE}` (the stepped decode of page 7 at 2400 dpi, tree 1ad387ee, 8 workers): every JobDone of '
           'plugin `steps`, its cpu_s (the thread-time meter); beside it the port\'s page-7 run of this measurement '
           '(alone on the machine but for the mean-of-three reproduction, RUN.md).', '',
           '| source | jobs | cpu s | wall s |', '|---|---|---|---|']
    for e in jd:
        md.append(f"| decode record, subject {e['subject'][:12]} | 1 | {e['cpu_s']:.1f} | - |")
    if p7L:
        md.append(f"| this measurement, stage5-cmy8-2400-p7 | 1 | {p7L['t']['cpu_s']:.1f} | {p7L['t']['wall_s']:.1f} |")
    md.append('')
    T['R8'] = dict(decode=[e['cpu_s'] for e in jd], port_p7=p7L['t'] if p7L else None)

    # the runs
    md += ['### R9. The runs', '', 'From `runs-*.json` (run_port.py: each child\'s rc, its wall with the read and the '
           'sha256, the 15-minute cap).', '', '| set | procs | captures | rc != 0 | timed out | set wall s |', '|---|---|---|---|---|---|']
    for p in sorted(D.glob('runs-*.json')):
        S = load(p)
        md.append(f"| {S['label']} | {S['procs']} | {len(S['runs'])} | {sum(r['rc'] != 0 for r in S['runs'])} | "
                  f"{', '.join(r['name'] for r in S['runs'] if r['timed_out']) or 0} | {S['wall_s']:.0f} |")
    md.append('')

    # ---------------------------------------------------------------- the bars, in sentences from T
    ident = [nm for nm in NAMES if R4[nm]['identical']]
    diff = [nm for nm in NAMES if not R4[nm]['identical']]
    dep = lambda nm: sum(R4[nm]['merged'].values()) + sum(R4[nm]['end_slope_frame'].values())
    tw = {k: v for k, v in T['R5_groups'].items() if k.startswith('twin')}
    abn = [nm for nm in H if H[nm]['capture']['group'] == 'ab' and not H[nm]['missing']]
    ab_true = [nm for nm in abn if H[nm]['verdict']['measured']]
    decl = {nm: H[nm]['verdict']['declared_check']['measured'] for nm in H if not H[nm]['missing']}
    c = ctot
    rmc = {w: dict(n=len(E), conf=[e for e in E if 'port_px' in e], unc=[e for e in E if 'u_px' in e]) for w, E in rm.items()}
    c4 = [v for k, v in R4c.items() if not k.endswith('unassigned')]
    n_sites = sum(v['sites'] for v in c4); n_end = sum(len(v['end']) for v in c4)
    n_unc = sum(len(v['unclassified']) for v in c4)
    n_unc_j = sum(1 for v in c4 for g in v['unclassified'] if any('joint' in k for k in g['kinds']))
    unm = [(k, g['px'], v['unclassified_entries']) for k, v in R4c.items() if not k.endswith('unassigned') for g in v['unmatched']]
    n_unc_c = sum(len(v['unclassified']) for k, v in R4c.items() if k.endswith(' cols'))
    mg_axes = [(k, v['merged'], v['drops_only_in_the_port']) for k, v in R4c.items() if not k.endswith('unassigned') and v['merged']]
    att = collections.Counter()
    for k, v in R4c.items():
        if k.endswith('unassigned'):
            att['nothing (no axis)'] += len(v)
        elif v['other_leaves']:
            att[v['attributed_to']] += len(v['other_leaves'])
    pc = plan_cost()
    u24 = R7['2400 untouched']; p7t = T['R8']['port_p7']
    m5 = T['R5c_totals']; R6c = T['R6b_counts']
    md += ['### D. The two bars, in numbers', '', 'Sentences printed by tables.py from the tables above.', '',
           f"- Equal lists: the port's list is identical to the mean-of-three list on the blind list's keys on {len(ident)} of 14 "
           f"scans ({', '.join(ident)}). Each of the other {len(diff)} carries at least one of the port's two designed departures "
           f"in its notes: {sum(dep(nm) > 0 for nm in diff)} of {len(diff)}; the identical ones carry none: "
           f"{sum(dep(nm) == 0 for nm in ident)} of {len(ident)} (R4).",
           f"- By position (R4c): of the {n_sites} sites where the lists differ, {n_end} lie at a px of the port's END-slope "
           f"note; {n_unc} at an entry of the mean-of-three list's unclassified lists ({n_unc - n_unc_c} on the rows, {n_unc_c} on "
           f"the columns; {n_unc_j} of them row joints, which the port writes there by construction, the other "
           f"{n_unc - n_unc_j} port drop lines); {len(unm)} unmatched"
           + (f" ({'; '.join(k.replace('stage5-cmy8-', '') + ' ' + ', '.join(f'{p:.1f}' for p in px) + f', its axis\'s unclassified list holding {ne} entries' for k, px, ne in unm)})" if unm else '')
           + f". The merge's note gives counts only: on the {len(mg_axes)} axes with a merge count, count / sites that are a "
           f"port drop line only: {'; '.join(k.replace('stage5-cmy8-', '') + f' {m} / {d}' for k, m, d in mg_axes)}. The other "
           f"differing keys by attribution: {conf(dict(att))}.",
           f"- Rows against the lab under compare.py, over the 14 scans: found {tot['port']['rows']['found']} (port), "
           f"{tot['mean3']['rows']['found']} (mean3), {tot['red']['rows']['found']} (red) of {tot['port']['rows']['lab']}; false "
           f"{tot['port']['rows']['false']} / {tot['mean3']['rows']['false']} / {tot['red']['rows']['false']}; at place "
           f"{tot['port']['rows']['at_place']} / {tot['mean3']['rows']['at_place']} / {tot['red']['rows']['at_place']} (R1). "
           f"Of the port's {rmc['port']['n']} misses, {len(rmc['port']['conf'])} are class confusions compare.py cannot see, "
           f"a lab printer line the port wrote as a row joint ("
           + '; '.join(f"{e['scan'].replace('stage5-cmy8-', '')} at {e['port_px']:.1f} px" for e in rmc['port']['conf'])
           + f"); of the mean-of-three list's {rmc['mean3']['n']} and the red list's {rmc['red']['n']}, "
           f"{len(rmc['mean3']['unc'])} and {len(rmc['red']['unc'])} lie at an entry of the list's own unclassified.rows (R1).",
           f"- Columns: found {tot['port']['cols']['found']} / {tot['mean3']['cols']['found']} / {tot['red']['cols']['found']} of "
           f"{tot['port']['cols']['lab']}, false {tot['port']['cols']['false']} / {tot['mean3']['cols']['false']} / "
           f"{tot['red']['cols']['false']}; by class, joints written as dropped lines (drop|joint) "
           f"{c['port']['cols'].get('drop|joint', 0)} / {c['mean3']['cols'].get('drop|joint', 0)} / {c['red']['cols'].get('drop|joint', 0)}, "
           f"printer lines written as joints (joint|printer) {c['port']['cols'].get('joint|printer', 0)} / "
           f"{c['mean3']['cols'].get('joint|printer', 0)} / {c['red']['cols'].get('joint|printer', 0)}, joints as joints "
           f"{c['port']['cols'].get('joint|joint', 0)} / {c['mean3']['cols'].get('joint|joint', 0)} / {c['red']['cols'].get('joint|joint', 0)} (R1).",
           f"- Column joints apart: found {jt['port']['found']} / {jt['mean3']['found']} / {jt['red']['found']} of {jt['port']['lab']}, "
           f"false {jt['port']['false']} / {jt['mean3']['false']} / {jt['red']['false']} (R2).",
           f"- The class confusions move counts between R1's and R2's buckets: each row joint above is a missed row line in R1 "
           f"({len(rmc['port']['conf'])} of the port's {rmc['port']['n']}); the joint|printer pairs are false joints in R2 "
           f"({mv['port']['jp_false']} / {mv['mean3']['jp_false']} / {mv['red']['jp_false']} of the {jt['port']['false']} / "
           f"{jt['mean3']['false']} / {jt['red']['false']}); the drop|joint pairs are missed joints in R2 "
           f"({mv['port']['dj_missed']} / {mv['mean3']['dj_missed']} / {mv['red']['dj_missed']} of the {jt['port']['missed']} / "
           f"{jt['mean3']['missed']} / {jt['red']['missed']}) (R1, R2).",
           f"- Under score_steps.py's half-cell threshold the port's row-axis findings at an entry of the mean-of-three list's "
           f"unclassified.rows, set apart: {T['R3_unclassified_totals']['lines']} row-axis lines "
           f"({T['R3_unclassified_totals']['lines_joints']} of them row joints) and {T['R3_unclassified_totals']['joints']} row "
           f"joints; rows false then {T['R3_rows_totals']['lines']['port']['false']} (port) and "
           f"{T['R3_rows_totals']['lines']['mean3']['false']} (mean3) (R3).",
           f"- Healthy twins: " + '; '.join(f"{k} dpi, {v['n']} captures, {v['both']} measured on both axes, lines rows / cols "
                                              f"{v['lr']} / {v['lc']}, joints cols / rows {v['jc']} / {v['jr']}" for k, v in sorted(tw.items(), key=lambda kv: -int(kv[0].split()[1])))
           + f"; the declared-pitch check passes on {sum(decl[nm] for nm in decl if nm.endswith('-reinserted'))} of "
             f"{sum(1 for nm in decl if nm.endswith('-reinserted'))} (R5).",
           f"- The twins' findings in the scan's px: lines at a reinserted line / at a joint / neither "
           f"{m5['line']['at a reinserted line']} / {m5['line']['at a joint']} / {m5['line']['neither']}, joints "
           f"{m5['joint']['at a reinserted line']} / {m5['joint']['at a joint']} / {m5['joint']['neither']} (R5c).",
           f"- The net-shift verdict: a net sign on {R6c['untouched_net_sign']} of the {R6c['axes']} untouched axes and on "
           f"{R6c['twin_net_sign']} of the {R6c['axes']} twin axes; the net reason \"every line steps half a cell\" on "
           f"{R6c['reasons_untouched'].get('every line steps half a cell', 0)} untouched and "
           f"{R6c['reasons_twin'].get('every line steps half a cell', 0)} twin axes (R6b).",
           f"- The ab lane's {len(abn)} captures: the profile measured on {len(ab_true)} ({', '.join(ab_true) or 'none'}), "
           f"with {sum(H[nm]['lines']['rows'] + H[nm]['lines']['cols'] for nm in ab_true)} lines and "
           f"{sum(H[nm]['joints']['cols'] + H[nm]['joints']['rows'] for nm in ab_true)} joints; the others refused by a pass-1 "
           f"bound on at least one axis, with {sum(H[nm]['lines']['rows'] + H[nm]['lines']['cols'] for nm in abn if nm not in ab_true)} "
           f"lines (R5, R6).",
           '- Cost, median serial wall / cpu / peak RSS per capture: ' + '; '.join(
               f"{k}: {stats.median(v['wall']):.0f} s / {stats.median(v['cpu']):.0f} s / {stats.median(v['rss_gib']):.2f} GiB ({v['n']})"
               for k, v in R7.items() if ' ab' not in k) + ' (R7).',
           f"- Against the plan: STEP-TERMS-PLAN records {pc['section1_s']} s serial and {pc['section1_gib']} GiB per 2400 dpi "
           f"capture (section 1; the F5 row of section 10: {pc['f5_s']} s); {pc['frame_commit']}'s message records page 7's run "
           f"at {pc['frame_p7_s'][0]} to {pc['frame_p7_s'][1]} s (against a stored {pc['frame_stored_s']}). Here the 2400 dpi "
           f"untouched scans take a median {stats.median(u24['wall']):.0f} s wall ({min(u24['wall']):.0f} .. {max(u24['wall']):.0f}), "
           f"{stats.median(u24['cpu']):.0f} s cpu, {stats.median(u24['rss_gib']):.2f} GiB, "
           f"{stats.median(u24['wall']) / pc['section1_s']:.2f} times the plan's {pc['section1_s']} s; page 7 alone "
           f"{p7t['wall_s']:.1f} s wall, {p7t['cpu_s']:.1f} s cpu (R7, R8).",
           f"- Inside the decode record the steps row's job took {', '.join(f'{x:.1f}' for x in T['R8']['decode'])} cpu s; this "
           f"measurement's page-7 run {T['R8']['port_p7']['cpu_s']:.1f} cpu s (R8).", '']
    T['plan_cost'] = pc

    text = '\n'.join(md) + '\n'
    (D / 'tables.md').write_text(text)
    (D / 'tables.json').write_text(json.dumps(T, indent=1, default=str))
    print(text)
    if a.readme:
        R = README.read_text()
        i, j = R.index(BEGIN) + len(BEGIN), R.index(END)
        README.write_text(R[:i] + '\n\n' + text + '\n' + R[j:])
        print('pasted into', README)
    return 0


if __name__ == '__main__':
    sys.exit(main())
