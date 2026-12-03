"""pooled_check.py: the sawtooth command's pooled call of lines and joints
(`holo.sawtooth.truth.pooled`) on the measurement's stored per-band data, scored against the
lab's reference list of page 7 (SAWTOOTH-TRUTH-2026-11-27 section 4, step A).

Run from the repository root, after the variants (README, "Run it again"):

    PYTHONPATH=src:. env/bin/python measure/e049_truth_lines/pooled_check.py

INPUT.  Each variant's tiles cache (`OUT/variants/NAME/tiles.npz`): per band the centre of every
cell row (Py, oky; 36 bands, the tile columns) and of every cell column (Px, okx; 52 bands, the
tile rows) in scan px, read by the lab's tile lock from the reference's page affine.  A variant
is fed as ONE plane, whatever truth it had (V1's tiles mix the certified planes of each tile in
one lock); "V2cmy" feeds V2c, V2m and V2y together as three planes, pooled by the call's own
per-plane noise.  Rows run along scan y, columns along scan x; k = 2; the cell size is the
reference's page pitch.  The stored data are read only; nothing is decoded and the scan is not
opened.

THE SCORE.  Lines against the reference's printer lines (its lines at one index), per axis, one
to one: AT INDEX, else ONE OFF (a call at the index +- 1 that no reference line holds), else
MISSED, split by the index's state (blind, or sighted with no line: a wrong call); what remains
of the calls is FALSE.  The lines told by their form (`Line.square`) are counted.  Joints against
the reference's joints, its column lines with wandering true, each at the median of its points'
second coordinate (scan x): a joint of the call within one cell (`TOLERANCE_CELLS`) of a
reference joint, nearest first, one to one, is FOUND; a reference joint with none is MISSED; a
joint of the call at no reference joint is FALSE; any joint on scan y is false (the reference
has none there).  The joints told by their form (`Joint.square`) are counted.  For the reference
lines at index: the pooled mean in dots, its standard error and their ratio, weakest and median.
The table is printed and written with every number to `OUT/pooled_check.json`.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from holo.sawtooth.truth.lines import STATE_BLIND, STATE_LINE, STATE_NONE
from holo.sawtooth.truth.pooled import PooledCall, pooled_call
from holo.sawtooth.truth.series import BandSeries

_ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[2]
MAIN: pathlib.Path = next((d for d in (_ROOT, *_ROOT.parents) if (d / 'env/bin/python').exists()), _ROOT)  # the main checkout, bootstrap/env.py's rule
OUT: pathlib.Path = MAIN / 'scratch/e049-truth-lines'
REFERENCE: pathlib.Path = (
    MAIN / 'scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.lines.json')
VARIANTS: tuple[str, ...] = ('V0', 'V1', 'V2c', 'V2m', 'V2y', 'V3c', 'V3m', 'V3y', 'V1asis')
POOLED: dict[str, tuple[str, ...]] = {'V2cmy': ('V2c', 'V2m', 'V2y')}
K: int = 2
#: A joint of the call matches a reference joint within one cell of scan x: the reference places
#: a joint at the end of the cell v1 took for thinned, the call at the deficit's middle, and the
#: lab's version 2 stands 1.5 to 4.5 px from the reference (README, T5).
TOLERANCE_CELLS: float = 1.0
AXES: tuple[tuple[int, str], ...] = ((0, 'rows'), (1, 'cols'))


def series_of(name: str, plane: int) -> list[BandSeries]:
    """One variant's stored bands as one plane: rows along scan y, columns along scan x."""
    z = np.load(OUT / 'variants' / name / 'tiles.npz', allow_pickle=False)
    out = []
    for axis, centres, usable in ((0, z['Py'], z['oky']), (1, z['Px'], z['okx'])):
        for band in range(centres.shape[0]):
            out.append(BandSeries(page=0, axis=axis, band=band, plane=plane, scan_axis=axis,
                                  centre_px=centres[band], usable=usable[band]))
    return out


def reference() -> tuple[dict[str, list[int]], list[float], float]:
    ref = json.loads(REFERENCE.read_text())
    lines = {name: sorted(int(L['index']) for L in ref[name]['lines'] if not L['wandering'])
             for _axis, name in AXES}
    joints = sorted(float(np.median([p[1] for p in L['points']]))
                    for L in ref['cols']['lines'] if L['wandering'])
    cell = float(np.mean(ref['page_pitch_px']))
    return lines, joints, cell


def score_lines(call: PooledCall, axis: int, ref_lines: list[int]) -> dict:
    found = [a for a in call.axes if a.axis == axis][0]
    called = {line.index: line for line in found.lines}
    at = [q for q in ref_lines if q in called]
    used = set(at)
    one_off, missed = [], []
    for q in ref_lines:
        if q in called:
            continue
        near = [c for c in (q - 1, q + 1) if c in called and c not in used and c not in ref_lines]
        if near:
            one_off.append([q, near[0]])
            used.add(near[0])
        else:
            missed.append(q)
    state = found.state
    missed_blind = [q for q in missed if state[q] == STATE_BLIND]
    missed_wrong = [q for q in missed if state[q] == STATE_NONE]
    false = [[c, called[c].sign * called[c].dots, round(called[c].mean_dots, 3), called[c].bands]
             for c in sorted(called) if c not in used]
    ratio = np.asarray([called[q].mean_dots / called[q].se_dots for q in at])
    weakest = min(at, key=lambda q: called[q].mean_dots / called[q].se_dots) if at else None
    return {
        'axis': AXES[axis][1], 'told': bool(found.told), 'drift_cells': round(found.drift_cells, 3),
        'noise_dots': {str(p): round(v, 4) for p, v in found.noise_dots.items()},
        'reference': len(ref_lines), 'at_index': len(at), 'one_off': one_off,
        'missed': len(missed), 'missed_blind': missed_blind, 'missed_sighted_none': missed_wrong,
        'false': false, 'square': sum(1 for line in found.lines if line.square),
        'sighted': int((state != STATE_BLIND).sum()), 'blind': int((state == STATE_BLIND).sum()),
        'lines_called': int((state == STATE_LINE).sum()),
        'ref_mean_dots': {str(q): [round(called[q].mean_dots, 4), round(called[q].se_dots, 4),
                                   called[q].bands] for q in at},
        'ratio_weakest': None if weakest is None else
        [weakest, round(called[weakest].mean_dots, 4), round(called[weakest].se_dots, 4),
         round(float(ratio.min()), 2)],
        'ratio_median': None if not at else round(float(np.median(ratio)), 2),
        'mean_dots_range': None if not at else
        [round(min(called[q].mean_dots for q in at), 4), round(max(called[q].mean_dots for q in at), 4)],
    }


def score_joints(call: PooledCall, ref_joints: list[float], cell_px: float) -> dict:
    tolerance = TOLERANCE_CELLS * cell_px
    out = {'found': [], 'missed': [], 'false': [], 'square': 0, 'tolerance_px': round(tolerance, 3)}
    for scan in call.scan_axes:
        joints = list(scan.joints)
        out['square'] += sum(1 for j in joints if j.square)
        if scan.scan_axis == 0:
            out['false'] += [['y', round(j.position_px, 2), round(j.size_px, 3), j.bands, j.square]
                             for j in joints]
            continue
        pairs = sorted((abs(j.position_px - x), i, r) for i, j in enumerate(joints)
                       for r, x in enumerate(ref_joints) if abs(j.position_px - x) <= tolerance)
        taken_j, taken_r = set(), set()
        for _d, i, r in pairs:
            if i in taken_j or r in taken_r:
                continue
            taken_j.add(i)
            taken_r.add(r)
            j = joints[i]
            out['found'].append([round(ref_joints[r], 2), round(j.position_px, 2),
                                 round(j.position_px - ref_joints[r], 2), round(j.size_px, 3),
                                 round(j.se_px, 3), j.bands, j.square])
        out['missed'] = [round(x, 2) for r, x in enumerate(ref_joints) if r not in taken_r]
        out['false'] += [['x', round(j.position_px, 2), round(j.size_px, 3), j.bands, j.square]
                         for i, j in enumerate(joints) if i not in taken_j]
    return out


def check(name: str, parts: tuple[str, ...], ref_lines: dict[str, list[int]],
          ref_joints: list[float], cell_px: float) -> dict:
    series = [s for plane, part in enumerate(parts) for s in series_of(part, plane)]
    call = pooled_call(series, K, cell_px)
    return {'variant': name, 'planes': list(parts), 'rounds': call.rounds,
            'lines': [score_lines(call, axis, ref_lines[label]) for axis, label in AXES],
            'joints': score_joints(call, ref_joints, cell_px)}


def table(results: list[dict]) -> str:
    head = ('| variant | axis | at index | one off | missed (blind / sighted none) | false '
            '| told by form | sighted | blind | joints found / missed / false (by form) '
            '| ref mean dots min..max | ref mean/se weakest (index) | median |')
    rows = [head, '|' + '---|' * 13]
    for res in results:
        joints = res['joints']
        for lines in res['lines']:
            j = (f"{len(joints['found'])} / {len(joints['missed'])} / {len(joints['false'])} "
                 f"({joints['square']})") if lines['axis'] == 'cols' else '-'
            weak = lines['ratio_weakest']
            rows.append(
                f"| {res['variant']} | {lines['axis']} | {lines['at_index']} | {len(lines['one_off'])} "
                f"| {lines['missed']} ({len(lines['missed_blind'])} / "
                f"{len(lines['missed_sighted_none'])}) | {len(lines['false'])} | {lines['square']} "
                f"| {lines['sighted']} | {lines['blind']} | {j} | "
                + ('-' if lines['mean_dots_range'] is None else
                   f"{lines['mean_dots_range'][0]:.3f}..{lines['mean_dots_range'][1]:.3f}")
                + ' | ' + ('-' if weak is None else f"{weak[3]:.1f} ({weak[0]})")
                + f" | {lines['ratio_median'] if lines['ratio_median'] is not None else '-'} |")
    return '\n'.join(rows)


def main() -> int:
    ref_lines, ref_joints, cell_px = reference()
    jobs = [(name, (name,)) for name in VARIANTS] + list(POOLED.items())
    results = [check(name, parts, ref_lines, ref_joints, cell_px) for name, parts in jobs
               if all((OUT / 'variants' / p / 'tiles.npz').exists() for p in parts)]
    text = table(results)
    print(text)
    for res in results:
        for lines in res['lines']:
            detail = {key: lines[key] for key in ('one_off', 'missed_blind',
                                                  'missed_sighted_none', 'false') if lines[key]}
            if detail:
                print(f"{res['variant']} {lines['axis']}: {detail}")
        joints = res['joints']
        detail = {key: joints[key] for key in ('missed', 'false') if joints[key]}
        if detail:
            print(f"{res['variant']} joints: {detail}")
    (OUT / 'pooled_check.json').write_text(json.dumps(
        {'reference': str(REFERENCE), 'k': K, 'cell_px': cell_px,
         'tolerance_cells': TOLERANCE_CELLS, 'results': results, 'table': text}, indent=1))
    print(f'wrote {OUT / "pooled_check.json"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
