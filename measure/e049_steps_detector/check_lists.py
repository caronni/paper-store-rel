"""check_lists.py: line lists compared value by value (exact equality, NaN equal to NaN).

Three checks, each writing a json under scratch/e049-steps-detector/checks/:

  p7      the port's new page-7 list against scratch/e049-steps-port/'s two lists of it: the
          det-final2 list (the run on the final code of 30973bca, the last commit touching
          lib/step_terms; the same tree as this one) leaf by leaf, and the wave-1 port list
          (stage5-cmy8-2400-p7.port.lines.json, f32fcfe9, before the sign's reader 27af745c) leaf by
          leaf, whose expected differences are the sign fields and the timing (as
          scratch/e049-steps-port/sign-vs-port.p7.fields.json recorded them).
  mean3   the reproduced mean-of-three list of 2400-p7 against scratch/e049-blind/mean3/'s, leaf by
          leaf.
  agree   for each untouched scan, the port's list against the mean-of-three list on the blind
          list's keys (scratch/e049-steps-port/compare_lists.py's rule: the keys the port adds and
          the keys that differ by construction set apart), the differences grouped by line class.

Run from the worktree root:  PYTHONPATH=src:. env/bin/python -m measure.e049_steps_detector.check_lists p7|mean3|agree
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
from collections import Counter

from measure.e049_steps_detector import captures as CAP

OUT = pathlib.Path(CAP.OUT) / 'checks'
PORT_DIR = 'scratch/e049-steps-port'
TIMING = ('runtime_s', 'timing', 'port_verdict', 'capture', 'scan')   # this driver's own blocks and the path string


def key(path):
    return '.'.join(str(p) for p in path if not isinstance(p, int))


def leaves(a, b, skip_top=()):
    """Leaf-by-leaf comparison grouped by key path (indices dropped)."""
    changed, only_a, only_b, same = Counter(), Counter(), Counter(), [0]
    examples = {}

    def walk(x, y, path):
        if isinstance(x, dict) and isinstance(y, dict):
            for k in x:
                if not path and k in skip_top:
                    continue
                if k in y:
                    walk(x[k], y[k], path + (k,))
                else:
                    only_a[key(path + (k,))] += 1
            for k in y:
                if not path and k in skip_top:
                    continue
                if k not in x:
                    only_b[key(path + (k,))] += 1
            return
        if isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                changed[key(path) + ' (list length)'] += 1
                examples.setdefault(key(path) + ' (list length)', [len(x), len(y)])
                return
            for i, (u, v) in enumerate(zip(x, y)):
                walk(u, v, path + (i,))
            return
        eq = (x == y and type(x) is type(y)) or (isinstance(x, float) and isinstance(y, float)
                                                 and math.isnan(x) and math.isnan(y))
        if eq:
            same[0] += 1
        else:
            changed[key(path)] += 1
            examples.setdefault(key(path), [str(x)[:80], str(y)[:80]])
    walk(a, b, ())
    return dict(equal_leaves=same[0], changed=dict(changed), only_first=dict(only_a), only_second=dict(only_b),
                examples=examples)


# compare_lists.py's sets (scratch/e049-steps-port/compare_lists.py)
BY_CONSTRUCTION = {('version',), ('params', 'workers'), ('runtime_s',), ('scan',)}
ADDED_TOP = {'joints_rows', 'steps_profile', 'timing', 'port_verdict', 'capture'}
ADDED_LINE = {'residue', 'dots', 'sign', 'sign_reader', 'kind', 'end_reading', 'sign_confidence', 'sign_content'}
ADDED_JOINT = {'axis', 'sign', 'sign_reader', 'kind', 'size_if_doubled_px', 'sign_confidence', 'sign_content'}


ROW_FIXED = 'a fixed-position line on the row axis is reported, not inserted'


def blind_keys(port, blind):
    """The port's list on the blind list's keys; differences with the line they fall in.  By
    construction (lib/step_terms/_v2.py's doc): blind.py's row-axis fixed-position lines, listed under
    `unclassified.rows` with ROW_FIXED, are the port's `joints_rows`; they are taken out of the blind
    list's `unclassified.rows` before the comparison and counted beside it."""
    import copy
    blind = copy.deepcopy(blind)
    ur = blind.get('unclassified', {}).get('rows', [])
    fixed = [u for u in ur if u.get('why') == ROW_FIXED]
    if 'unclassified' in blind:
        blind['unclassified']['rows'] = [u for u in ur if u.get('why') != ROW_FIXED]
    row_joints = len(port.get('joints_rows', {}).get('lines', []))
    diffs, construct, added = [], [], set()

    def walk(a, b, path):
        if isinstance(b, dict):
            if not isinstance(a, dict):
                diffs.append((path, 'type')); return
            for k in b:
                p = path + (k,)
                if p in BY_CONSTRUCTION or (len(p) == 2 and p[0] == 'params' and k == 'workers'):
                    construct.append(key(p)); continue
                if k not in a:
                    diffs.append((p, 'missing in port')); continue
                walk(a[k], b[k], p)
            for k in a:
                if k not in b:
                    p = path + (k,)
                    if p in BY_CONSTRUCTION:
                        construct.append(key(p))
                    elif (len(path) == 0 and k in ADDED_TOP) or k in ADDED_LINE | ADDED_JOINT:
                        added.add(key(p))
                    else:
                        diffs.append((p, 'extra in port'))
        elif isinstance(b, list):
            if not isinstance(a, list) or len(a) != len(b):
                diffs.append((path, 'list length')); return
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + (i,))
        else:
            if isinstance(a, float) and isinstance(b, float):
                if not (a == b or (math.isnan(a) and math.isnan(b))):
                    diffs.append((path, 'value'))
            elif a != b:
                diffs.append((path, 'value'))
    walk(port, blind, ())
    # by class: a difference under BLOCK.lines[i] is the line's; the blind list's cls names it
    by_class = Counter()
    lines_differing = set()
    for p, what in diffs:
        if len(p) >= 3 and p[0] in ('rows', 'cols', 'joints') and p[1] == 'lines' and isinstance(p[2], int):
            cls = 'joint' if p[0] == 'joints' else blind[p[0]]['lines'][p[2]].get('cls', '?')
            lines_differing.add((p[0], p[2], cls))
        elif len(p) >= 2 and p[0] in ('rows', 'cols', 'joints') and p[1] == 'lines':
            by_class[f'{p[0]} list'] += 1
        else:
            by_class[f'other: {key(p)}'] += 1
    for blk, _, cls in lines_differing:
        by_class[f'{blk} {cls}'] += 1
    counts = {}
    for blk in ('rows', 'cols', 'joints'):
        for name, L in (('port', port), ('blind', blind)):
            c = Counter(('joint' if blk == 'joints' else l.get('cls', '?')) for l in L.get(blk, {}).get('lines', []))
            counts[f'{name} {blk}'] = dict(c)
    if len(fixed) != row_joints:
        diffs.append((('joints_rows',), f'port row joints {row_joints}, blind row-axis fixed lines {len(fixed)}'))
    return dict(identical_on_blind_keys=not diffs, n_differences=len(diffs),
                blind_row_fixed_lines=len(fixed), port_row_joints=row_joints,
                differences=[[key(p), w, '.'.join(map(str, p))] for p, w in diffs[:200]],
                lines_differing_by_class=dict(by_class), counts_by_class=counts,
                by_construction=sorted(set(construct)), added_keys=sorted(added))


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def main(argv=None):
    what = (argv or sys.argv[1:])[0]
    OUT.mkdir(parents=True, exist_ok=True)
    lists = pathlib.Path(CAP.OUT) / 'lists'
    if what == 'p7':
        new = load(lists / 'stage5-cmy8-2400-p7.port.lines.json')
        R = {}
        for tag in ('det-final2', 'port'):
            ref = f'{PORT_DIR}/stage5-cmy8-2400-p7.{tag}.lines.json'
            R[tag] = dict(reference=ref, **leaves(new, load(ref), skip_top=('port_verdict', 'capture')))
        # what the new list may differ in: the timing and the scan's path string (an absolute path here)
        tim = lambda k: k in ('runtime_s', 'scan') or k == 'timing' or k.startswith('timing.')
        ok_final = all(tim(k) for k in R['det-final2']['changed']) and all(tim(k) for k in R['det-final2']['only_first']) \
            and all(tim(k) for k in R['det-final2']['only_second'])
        sign_keys = {'rows.lines.sign', 'rows.lines.sign_reader', 'cols.lines.sign', 'cols.lines.sign_reader',
                     'joints.lines.sign', 'joints.lines.sign_reader'}
        ch = set(R['port']['changed'])
        ok_port = all(k in sign_keys or k == 'runtime_s' or k == 'scan' or k.startswith('timing.') for k in ch) \
            and all(k.split('.')[-1] in ('sign_confidence', 'sign_content') or k in ('steps_profile.sign_readers',)
                    or k.startswith('timing.') for k in R['port']['only_first']) and not R['port']['only_second']
        R['equal_to_det_final2_but_timing_and_path'] = ok_final
        R['equal_to_wave1_port_but_sign_timing_and_path'] = ok_port
        (OUT / 'p7.json').write_text(json.dumps(R, indent=1))
        print(json.dumps({t: dict(changed=R[t]['changed'], only_first=R[t]['only_first'],
                                  only_second=R[t]['only_second'], equal=R[t]['equal_leaves']) for t in R
                          if isinstance(R[t], dict)}, indent=1))
        print('det-final2 equal but timing/path:', ok_final, '; wave-1 port equal but sign/timing/path:', ok_port)
        return 0 if ok_final else 1
    if what == 'mean3':
        new = load(pathlib.Path(CAP.OUT) / 'mean3-repro' / 'stage5-cmy8-2400-p7.blind.lines.json')
        ref = f'{CAP.MEAN3_OLD}/stage5-cmy8-2400-p7.blind.lines.json'
        R = dict(reference=ref, **leaves(new, load(ref)))
        R['equal_but_workers_runtime_path'] = set(R['changed']) <= {'params.workers', 'runtime_s', 'scan'} \
            and not R['only_first'] and not R['only_second']
        (OUT / 'mean3-repro-p7.json').write_text(json.dumps(R, indent=1))
        print(json.dumps(R, indent=1)[:3000])
        return 0 if R['equal_but_workers_runtime_path'] else 1
    if what == 'agree':
        R = {}
        for dpi, n in CAP.JOBS:
            name = CAP.scan_name(dpi, n)
            m3 = mean3_path(dpi, n)
            R[name] = dict(port=str(lists / f'{name}.port.lines.json'), mean3=m3,
                           **blind_keys(load(lists / f'{name}.port.lines.json'), load(m3)))
            print(name, R[name]['identical_on_blind_keys'], R[name]['n_differences'], R[name]['lines_differing_by_class'])
        (OUT / 'agree.json').write_text(json.dumps(R, indent=1))
        return 0
    raise SystemExit(f'unknown check {what!r}')


def mean3_path(dpi, n):
    """The mean-of-three list of a scan: the two of scratch/e049-blind/mean3/ (2400-p1, 2400-p7)
    reused, the other twelve this measurement's."""
    if dpi == 2400 and n in (1, 7):
        return f'{CAP.MEAN3_OLD}/{CAP.scan_name(dpi, n)}.blind.lines.json'
    return f'{CAP.OUT}/mean3/{CAP.scan_name(dpi, n)}.blind.lines.json'


if __name__ == '__main__':
    sys.exit(main())
