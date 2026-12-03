"""score_steps.py: a measured version-2 line list scored against a truth list, knowing k, both
scan axes, both joint axes, the signs and confetti scraps (STEP-TERMS-PLAN sections 8 and 10, F1:
"the scorer's four limits lifted").  compare.py stays the record's instrument; this one sits
beside it and, with ``--threshold spacing``, reproduces compare.py's line and joint numbers.

Run from the worktree root (PYTHONPATH=src:.):

    env/bin/python -m measure.e049_blind_steps.score_steps --measured M.lines.json \\
        --truth T.lines.json --out OUT.json [--md OUT.md] [--label NAME] \\
        [--threshold cell|spacing] [--truth-k K] [--measured-k K] [--against-compare C.json]

    env/bin/python -m measure.e049_blind_steps.score_steps --self DIR [DIR ...] --out OUT.json

What it lifts, against compare.py's four limits (STEP-TERMS-PLAN section 8):

- The cell is k-aware: per list and axis, `pitch.AX.cell_px` (the stepped fixtures), else
  `pitch.AX.device_pitch_segments_px` (blind.py and the port, the cell the repair uses), else
  k * `AX.w_px_per_dot` with k from the list (`k_dots`, `steps_profile.k`, `params.k`) or from
  --truth-k / --measured-k; with none of these the run stops and says so (compare.py takes 2 w).
- The pairing threshold is half the TRUTH's cell on the axis (``--threshold cell``, the default),
  so a list with no printer lines (S only) pairs its joints; compare.py's threshold, half the
  median spacing of the truth's printer lines, is ``--threshold spacing`` (NaN without two
  printer lines, so nothing pairs, as in compare.py).
- Joints on BOTH scan axes: the truth's `joints` (scan columns, x_px) and `row_joints` (scan rows,
  y_px); the measured list's `joints` and `joints_rows` (the port writes the row joints' position
  as x_px; y_px is read first); a v1 list's `wandering` column lines are joints, as compare.py
  reads them.  A joint is a straight line at its position on its axis.
- Confetti: when the truth carries `scraps`, every line is a segment inside one scrap's box on
  the platen (from `platen_yx`, `cut_y_px`, `cut_x_px` and `rot_k`); a truth segment, and a
  measured line, is evaluated only at samples inside its scrap and inside its own points (never
  extrapolated past them); a measured line without a `scrap` key is cut into one piece per scrap
  it passes through inside that scrap's box; a measured line in no scrap is false; pairs are
  made within one scrap only.  Joints stay the platen's (the scanner's), unclipped.

Per axis, as compare.py: the truth's items (printer lines and the axis's joints) and the measured
items are evaluated at sample coordinates along the axis (every SAMPLE_STEP px of the
perpendicular axis, compare.py's 512; on a confetti list every SCRAP_SAMPLES-th of the smallest
scrap side when that is finer) by the lab's rule (`Lines.evaluate`, through compare.evaluate);
paired greedily nearest first by the median absolute difference over the samples both items
cover (compare.greedy_pairs, the family-nearest rule); the error of a pair at the samples inside
both polylines (compare.py's rule) or, on confetti, both segments.  Reported: found, missed,
false; the class confusion (measured cls | truth family: drop | printer, joint | joint, drop |
joint, joint | printer); the axis constant (median of the drop|printer pairs' median errors),
found at place (drop|printer pairs within a quarter cell of it), pairs and samples off it by more
than a quarter and a half cell; the error statistics per class in px and in truth cells.  Joints
apart per axis: truth joints against measured joints by |d| below the axis's threshold: found,
missed, false, at place (|d| <= cell / 4; compare.py's cell / 2 under --threshold spacing),
d = measured minus truth.  Signs over the axis pairs, per class: right, wrong, unknown (measured
sign 0 or absent), no truth sign (the truth carries none: the lab's lists).

Proofs: ``--self`` scores every *.lines.json under the given folders against itself (and the
confetti lists a second time with the measured side's `scrap` keys stripped, the piece path) and
asserts the perfect score; ``--against-compare`` checks the run against a compare.py output's
`lines` (counts, constant, per-line MAD, joints) field by field.  The tests are
test_score_steps.py beside this file.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import pathlib
import sys
import time

import numpy as np

from measure.e049_blind_steps import compare as C

#: px along a line between position samples: compare.py's SAMPLE_STEP, so that a whole-scan
#: list is sampled where the record's instrument samples it.
SAMPLE_STEP = C.SAMPLE_STEP
#: On a confetti list the samples are at least this many across the smallest scrap side (a
#: choice of this instrument, 2026-11-21: the fixtures' scraps are 1,300 to 1,900 px, three or
#: four samples at 512 px).
SCRAP_SAMPLES = 16
AXES = ('rows', 'cols')
#: The truth's joint key per scan axis, and the measured list's (the port's joints_rows).
TRUTH_JOINTS = {'cols': 'joints', 'rows': 'row_joints'}
MEASURED_JOINTS = {'cols': ('joints',), 'rows': ('joints_rows', 'row_joints')}
POS_KEYS = {'cols': ('x_px',), 'rows': ('y_px', 'x_px')}
CLASSES = C.CLASSES
AT_PLACE_CLASS = C.AT_PLACE_CLASS


class Unknown(ValueError):
    """A quantity the lists do not give and no flag supplies: reported, never defaulted."""


# ------------------------------------------------------------------ the lists
def list_k(L: dict, override: int | None) -> tuple[int | None, str]:
    if override is not None:
        return int(override), 'flag'
    if L.get('k_dots') is not None:
        return int(L['k_dots']), 'k_dots'
    sp = L.get('steps_profile') or {}
    if sp.get('k') is not None:
        return int(sp['k']), 'steps_profile.k'
    if (L.get('params') or {}).get('k') is not None:
        return int(L['params']['k']), 'params.k'
    return None, 'none'


def list_cell(L: dict, ax: str, k: int | None) -> tuple[float, str]:
    """The cell (the full device pitch between steps) on an axis, with where it came from."""
    p = (L.get('pitch') or {}).get(ax)
    if isinstance(p, dict):
        for key in ('cell_px', 'device_pitch_segments_px'):
            if isinstance(p.get(key), (int, float)) and math.isfinite(p[key]):
                return float(p[key]), f'pitch.{ax}.{key}'
    w = (L.get(ax) or {}).get('w_px_per_dot')
    if k is not None and isinstance(w, (int, float)):
        return float(k) * float(w), f'k * {ax}.w_px_per_dot'
    raise Unknown(f'no cell on {ax}: the list has no pitch.{ax}.cell_px or device_pitch_segments_px, '
                  f'and k is {"unknown (pass --truth-k / --measured-k)" if k is None else k}'
                  f'{"" if isinstance(w, (int, float)) else " and no w_px_per_dot"}')


def scrap_boxes(T: dict) -> list[dict]:
    """The truth's scraps as boxes on the platen: px centres y0..y1, x0..x1 inclusive."""
    out = []
    for s in T.get('scraps') or []:
        h0 = int(s['cut_y_px'][1]) - int(s['cut_y_px'][0])
        w0 = int(s['cut_x_px'][1]) - int(s['cut_x_px'][0])
        h, w = (h0, w0) if int(s['rot_k']) % 2 == 0 else (w0, h0)
        y0, x0 = int(s['platen_yx'][0]), int(s['platen_yx'][1])
        out.append({'quadrant': int(s['quadrant']), 'y0': y0, 'y1': y0 + h - 1, 'x0': x0, 'x1': x0 + w - 1})
    return out


def _sign(rec: dict) -> int | None:
    s = rec.get('sign')
    return None if s is None else int(s)


def read_items(L: dict, ax: str, role: str) -> list[dict]:
    """The items of one scan axis: printer lines (cls drop or joint) and the axis's joints.  A
    polyline is [u, v] in the lab's convention (rows [x, y], cols [y, x])."""
    v1 = C.is_v1(L)
    items = []
    for k, l in enumerate((L.get(ax) or {}).get('lines', [])):
        pts = np.array(l.get('points', []), np.float64).reshape(-1, 2)
        if not len(pts):
            continue
        if 'cls' in l:
            cls = l['cls']
        elif v1 and ax == 'cols' and l.get('wandering'):
            cls = 'joint'
        else:
            cls = 'drop'
        items.append({'axis': ax, 'src': ax, 'json_idx': k, 'id': l.get('id', f'{ax}[{k}]'), 'kind': 'poly',
                      'pts': pts, 'cls': cls, 'sign': _sign(l), 'scrap': l.get('scrap')})
    keys = (TRUTH_JOINTS[ax],) if role == 'truth' else MEASURED_JOINTS[ax]
    sec = next((L[k] for k in keys if isinstance(L.get(k), dict)), {})
    for k, j in enumerate(sec.get('lines', [])):
        pk = next((p for p in POS_KEYS[ax] if p in j), None)
        if pk is None:
            raise Unknown(f'{role} joint {ax}[{k}] has none of {POS_KEYS[ax]}')
        items.append({'axis': ax, 'src': 'joints', 'json_idx': k, 'id': j.get('id', f'joints_{ax}[{k}]'),
                      'kind': 'straight', 'x': float(j[pk]), 'pos_key': pk, 'cls': 'joint',
                      'sign': _sign(j), 'scrap': None})
    return items


def dedupe(items: list[dict], cell: float) -> tuple[list[dict], list[dict]]:
    """compare.py's rule: a measured cols line of class joint within a quarter cell of a listed
    joint is the same joint (counted once)."""
    jx = [r['x'] for r in items if r['src'] == 'joints']
    keep, dup = [], []
    for r in items:
        if r['src'] != 'joints' and r['cls'] == 'joint' and jx and \
                min(abs(position(r) - x) for x in jx) < 0.25 * cell:
            dup.append({'json_idx': r['json_idx'], 'x': position(r)})
            continue
        keep.append(r)
    return keep, dup


def position(r: dict) -> float:
    """A line's representative position: a joint's, or the median v of its points."""
    return r['x'] if r['kind'] == 'straight' else float(np.median(r['pts'][:, 1]))


def samples(T: dict, ax: str, boxes: list[dict]) -> np.ndarray:
    H, W = T['scan_shape_hw']
    n = W if ax == 'rows' else H
    step = SAMPLE_STEP
    if boxes:
        side = min(min(b['y1'] - b['y0'], b['x1'] - b['x0']) + 1 for b in boxes)
        step = min(step, max(1, side // SCRAP_SAMPLES))
    return np.arange(0, n, step, dtype=np.float64)


def evaluate(r: dict, u: np.ndarray) -> np.ndarray:
    return np.full(len(u), r['x']) if r['kind'] == 'straight' else C.evaluate(r['pts'], u)


def own_range(r: dict, u: np.ndarray) -> np.ndarray:
    if r['kind'] == 'straight':
        return np.ones(len(u), bool)
    return (u >= r['pts'][:, 0].min()) & (u <= r['pts'][:, 0].max())


def in_box(ax: str, b: dict, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Samples (u along the line, v across) inside a scrap's box, by px edge."""
    (ua, ub), (va, vb) = ((b['x0'], b['x1']), (b['y0'], b['y1'])) if ax == 'rows' else \
        ((b['y0'], b['y1']), (b['x0'], b['x1']))
    return (u >= ua) & (u <= ub) & (v >= va - 0.5) & (v <= vb + 0.5)


def place_items(items: list[dict], u: np.ndarray, ax: str, boxes: list[dict], role: str):
    """Positions P [n, len(u)] and validity V; on confetti the measured lines cut into pieces.
    Returns (items, P, V, outside) with `outside` the measured lines in no scrap."""
    if not boxes:
        P = np.stack([evaluate(r, u) for r in items]) if items else np.zeros((0, len(u)))
        return items, P, np.ones(P.shape, bool), []
    by_q = {b['quadrant']: b for b in boxes}
    out, rows, vals, outside = [], [], [], []
    for r in items:
        p = evaluate(r, u)
        if r['kind'] == 'straight':
            out.append(dict(r)); rows.append(p); vals.append(np.ones(len(u), bool))
            continue
        own = own_range(r, u)
        if r.get('scrap') is not None and int(r['scrap']) not in by_q:
            raise Unknown(f'{role} line {r["id"]} names scrap {r["scrap"]}, not in the truth\'s scraps')
        tagged = [by_q[int(r['scrap'])]] if r.get('scrap') is not None else boxes
        pieces = 0
        for b in tagged:
            m = own & in_box(ax, b, u, p)
            if m.any():
                out.append(dict(r, scrap=b['quadrant'], piece=pieces)); rows.append(p); vals.append(m)
                pieces += 1
        if not pieces:
            outside.append({'id': r['id'], 'json_idx': r['json_idx'], 'median_position_px': float(np.median(p))})
    P = np.stack(rows) if rows else np.zeros((0, len(u)))
    V = np.stack(vals) if vals else np.zeros((0, len(u)), bool)
    return out, P, V, outside


def cost_matrix(PL, VL, PB, VB, tl, mb) -> np.ndarray:
    """Median |PB - PL| over the samples both cover; inf where none, or across two scraps."""
    if not len(PL) or not len(PB):
        return np.zeros((len(PL), len(PB)))
    D = np.abs(PB[None, :, :] - PL[:, None, :])
    both = VL[:, None, :] & VB[None, :, :]
    if both.all():
        return np.median(D, axis=2)              # compare.py's arithmetic, bit for bit
    D = np.where(both, D, np.nan)
    out = np.full(D.shape[:2], np.inf)
    ok = both.any(axis=2)
    out[ok] = np.nanmedian(D[ok], axis=1)
    sl = np.array([-1 if r.get('scrap') is None else int(r['scrap']) for r in tl])
    sb = np.array([-1 if r.get('scrap') is None else int(r['scrap']) for r in mb])
    out[(sl[:, None] >= 0) & (sb[None, :] >= 0) & (sl[:, None] != sb[None, :])] = np.inf
    return out


def error_domain(rl, rb, u, vl, vb, confetti):
    """The samples a pair's error is taken at: compare.py's inside-both-polylines rule, or on
    confetti the samples both segments cover; and whether it fell back to all samples."""
    if confetti:
        return vl & vb, False
    polys = [r for r in (rl, rb) if r['kind'] != 'straight']
    if not polys:
        return np.ones(len(u), bool), False
    lo = max(float(r['pts'][:, 0].min()) for r in polys)
    hi = min(float(r['pts'][:, 0].max()) for r in polys)
    inside = (u >= lo) & (u <= hi)
    if not inside.any():
        return np.ones(len(u), bool), True
    return inside, False


def family(cls: str) -> str:
    return C.lab_family(cls)


# ------------------------------------------------------------------ one axis
def score_axis(T, M, ax, cells, how, boxes):
    cell = cells['truth'][ax][0]
    u = samples(T, ax, boxes)
    tl, PL, VL, _ = place_items(read_items(T, ax, 'truth'), u, ax, boxes, 'truth')
    mi, dup = dedupe(read_items(M, ax, 'measured'), cells['measured'][ax][0])
    mb, PB, VB, outside = place_items(mi, u, ax, boxes, 'measured')
    printer = [i for i, r in enumerate(tl) if r['cls'] == 'drop']
    if how == 'spacing':
        med = np.sort(np.median(PL[printer], axis=1)) if printer else np.zeros(0)
        spacing = float(np.median(np.diff(med))) if len(med) > 1 else float('nan')
        thr = 0.5 * spacing
    else:
        spacing, thr = None, 0.5 * cell
    cost = cost_matrix(PL, VL, PB, VB, tl, mb)
    pairs = C.greedy_pairs(cost, thr, [family(r['cls']) for r in tl]) if math.isfinite(thr) else []
    pl, pb = {i for i, _ in pairs}, {j for _, j in pairs}
    A = {'samples': int(len(u)), 'sample_step_px': float(u[1] - u[0]) if len(u) > 1 else None,
         'truth_lines': len(tl), 'measured_lines': len(mb) + len(outside),
         'truth_by_family': {}, 'measured_by_cls': {},
         'cell_px': cell, 'cell_source': cells['truth'][ax][1],
         'measured_cell_px': cells['measured'][ax][0], 'measured_cell_source': cells['measured'][ax][1],
         'threshold_rule': how, 'truth_printer_median_spacing_px': spacing, 'pair_threshold_px': thr,
         'pair_threshold_cells': thr / cell,
         'found': len(pairs), 'missed': len(tl) - len(pairs), 'false': len(mb) - len(pairs) + len(outside),
         'measured_outside_every_scrap': outside, 'measured_joint_lines_also_in_joints': dup}
    for r in tl:
        f = family(r['cls']); A['truth_by_family'][f] = A['truth_by_family'].get(f, 0) + 1
    for r in mb:
        A['measured_by_cls'][r['cls']] = A['measured_by_cls'].get(r['cls'], 0) + 1
    desc = lambda r, P, V: {'id': r['id'], 'src': r['src'], 'cls': r['cls'], 'scrap': r.get('scrap'),
                            'median_position_px': float(np.median(P[V])) if V.any() else None}
    A['missed_lines'] = [dict(desc(tl[i], PL[i], VL[i]), family=family(tl[i]['cls']))
                         for i in range(len(tl)) if i not in pl]
    A['false_lines'] = [desc(mb[j], PB[j], VB[j]) for j in range(len(mb)) if j not in pb]
    conf, mis, plist, byerr, allerr = {}, [], [], {}, []
    signs = {}
    for i, j in sorted(pairs):
        rl, rb = tl[i], mb[j]
        e = PB[j] - PL[i]
        dom, fb = error_domain(rl, rb, u, VL[i], VB[j], bool(boxes))
        e_in = e[dom]
        key = f'{rb["cls"]}|{family(rl["cls"])}'
        conf[key] = conf.get(key, 0) + 1
        byerr.setdefault(key, []).append(e_in)
        allerr.append(e_in)
        st = C.stats(e_in)
        plist.append({'truth': {'id': rl['id'], 'src': rl['src'], 'family': family(rl['cls']), 'sign': rl['sign'],
                                'scrap': rl.get('scrap')},
                      'measured': {'id': rb['id'], 'src': rb['src'], 'cls': rb['cls'], 'sign': rb['sign']},
                      'class': key, 'match_cost_px': float(cost[i, j]), 'error_domain_fallback': fb,
                      'error_px': st, 'error_cells': C.stats(e_in / cell)})
        if (family(rl['cls']) == 'printer') != (rb['cls'] == 'drop'):
            mis.append({'truth': rl['id'], 'measured': rb['id'], 'class': key})
        S = signs.setdefault(key, {'pairs': 0, 'right': 0, 'wrong': 0, 'unknown': 0, 'no_truth_sign': 0})
        S['pairs'] += 1
        if not rl['sign']:
            S['no_truth_sign'] += 1
        elif not rb['sign']:
            S['unknown'] += 1
        elif rb['sign'] == rl['sign']:
            S['right'] += 1
        else:
            S['wrong'] += 1
    A['confusion_measuredcls_x_truthfamily'] = conf
    A['misclassified'] = mis
    A['signs'] = signs
    A['error_domain_fallback_pairs'] = sum(1 for p in plist if p['error_domain_fallback'])
    half = cell / 2.0                    # compare.py's helpers take w and use p = 2 w
    A.update(C.error_stats(np.concatenate(allerr) if allerr else np.zeros(0),
                           [p['error_px']['median'] for p in plist], half, None))
    A['by_class'] = {}
    for key in list(CLASSES) + sorted(k for k in byerr if k not in CLASSES):
        ek = np.concatenate(byerr[key]) if key in byerr else np.zeros(0)
        A['by_class'][key] = dict(pairs=sum(1 for p in plist if p['class'] == key),
                                  **C.error_stats(ek, [p['error_px']['median'] for p in plist
                                                       if p['class'] == key], half, None))
    A.update(C.axis_constant(plist, byerr.get(AT_PLACE_CLASS, []), half))
    A['found_at_place_rule'] = f'{AT_PLACE_CLASS} pairs with |off_constant_px| <= cell / 4'
    A['pairs'] = plist
    A['joints'] = joints_apart(tl, mb, thr, cell, how)
    return A


def joints_apart(tl, mb, thr, cell, how):
    """The truth's joints of the axis against the measured joints alone (compare.py's 'joints')."""
    lj = [r for r in tl if r['cls'] == 'joint']
    bj = [r for r in mb if r['cls'] == 'joint']
    lx = np.array([position(r) for r in lj]); bx = np.array([position(r) for r in bj])
    jp = C.greedy_pairs(np.abs(bx[None, :] - lx[:, None]) if len(lx) and len(bx)
                        else np.zeros((len(lx), len(bx))), thr) if math.isfinite(thr) else []
    d = [float(bx[j] - lx[i]) for i, j in sorted(jp)]
    lim = cell / 2 if how == 'spacing' else cell / 4
    signs = {'pairs': 0, 'right': 0, 'wrong': 0, 'unknown': 0, 'no_truth_sign': 0}
    for i, j in jp:
        signs['pairs'] += 1
        ts, ms = lj[i]['sign'], bj[j]['sign']
        signs['no_truth_sign' if not ts else 'unknown' if not ms else 'right' if ms == ts else 'wrong'] += 1
    pi, pj = {i for i, _ in jp}, {j for _, j in jp}
    return {'truth_count': len(lj), 'measured_count': len(bj), 'found': len(jp), 'missed': len(lj) - len(jp),
            'false': len(bj) - len(jp), 'found_at_place': sum(1 for v in d if abs(v) <= lim),
            'found_at_place_rule': f'pairs with |d_px| <= cell / {2 if how == "spacing" else 4}',
            'pair_threshold_px': thr, 'd_px': C.stats(d), 'signs': signs,
            'pairs': [{'truth_id': lj[i]['id'], 'measured_id': bj[j]['id'], 'truth_px': float(lx[i]),
                       'measured_px': float(bx[j]), 'd_px': float(bx[j] - lx[i])} for i, j in sorted(jp)],
            'truth_unpaired_px': [float(lx[i]) for i in range(len(lj)) if i not in pi],
            'measured_unpaired_px': [float(bx[j]) for j in range(len(bj)) if j not in pj]}


# ------------------------------------------------------------------ the two lists
def score(M: dict, T: dict, how: str = 'cell', truth_k: int | None = None,
          measured_k: int | None = None) -> dict:
    """The measured list M against the truth T (module doc)."""
    if how not in ('cell', 'spacing'):
        raise ValueError(f'threshold rule {how!r}: cell or spacing')
    kt, kts = list_k(T, truth_k)
    km, kms = list_k(M, measured_k)
    cells = {'truth': {ax: list_cell(T, ax, kt) for ax in AXES},
             'measured': {ax: list_cell(M, ax, km) for ax in AXES}}
    boxes = scrap_boxes(T)
    out = {'truth_format': 'v1' if C.is_v1(T) else 'v2', 'threshold_rule': how,
           'k': {'truth': kt, 'truth_source': kts, 'measured': km, 'measured_source': kms,
                 'agree': (kt == km) if (kt is not None and km is not None) else None},
           'cells': {r: {ax: {'cell_px': c[0], 'source': c[1]} for ax, c in v.items()} for r, v in cells.items()},
           'scraps': boxes, 'confetti': bool(boxes)}
    if list(M.get('scan_shape_hw', [])) != list(T['scan_shape_hw']):
        out['scan_shape_mismatch'] = [M.get('scan_shape_hw'), T['scan_shape_hw']]
    out['axes'] = {ax: score_axis(T, M, ax, cells, how, boxes) for ax in AXES}
    return out


def perfect(o: dict) -> list[str]:
    """What keeps a self-score from being perfect (empty when it is)."""
    bad = []
    for ax, A in o['axes'].items():
        for k, v in (('missed', A['missed']), ('false', A['false']), ('misclassified', len(A['misclassified']))):
            if v:
                bad.append(f'{ax} {k} {v}')
        if A['found'] != A['truth_lines']:
            bad.append(f'{ax} found {A["found"]} of {A["truth_lines"]}')
        e = A['error_px_all_pairs']
        if e['n'] and max(abs(e['min']), abs(e['max'])) != 0:
            bad.append(f'{ax} max |error| {max(abs(e["min"]), abs(e["max"]))}')
        if A['axis_constant_pairs'] and A['axis_constant_px'] != 0:
            bad.append(f'{ax} axis constant {A["axis_constant_px"]}')
        if A['found_at_place'] != A['axis_constant_pairs']:
            bad.append(f'{ax} at place {A["found_at_place"]} of {A["axis_constant_pairs"]}')
        for key, S in A['signs'].items():
            if S['right'] != S['pairs']:
                bad.append(f'{ax} signs {key} {S}')
        J = A['joints']
        if J['missed'] or J['false'] or J['found_at_place'] != J['truth_count'] or J['signs']['right'] != J['found']:
            bad.append(f'{ax} joints {J["found"]} / {J["truth_count"]}, at place {J["found_at_place"]}, '
                       f'signs {J["signs"]}')
    return bad


# ------------------------------------------------------------------ against compare.py
def against_compare(o: dict, cmp_lines: dict) -> list[dict]:
    """Field by field against a compare.py output's `lines` (the classes compare.py covers)."""
    res = []

    def chk(name, got, exp):
        ok = got == exp if not isinstance(exp, float) else (got is not None and got == exp)
        res.append({'check': name, 'compare_py': exp, 'score_steps': got, 'equal': bool(ok)})
    for ax in AXES:
        A, B = o['axes'][ax], cmp_lines['axes'][ax]
        for mine, theirs in (('truth_lines', 'lab_lines'), ('measured_lines', 'blind_lines'), ('found', 'found'),
                             ('missed', 'missed'), ('false', 'false'), ('found_at_place', 'found_at_place'),
                             ('axis_constant_px', 'axis_constant_px'),
                             ('off_constant_pairs_gt_quarter_cell', 'off_constant_pairs_gt_quarter_cell'),
                             ('off_constant_pairs_gt_half_cell', 'off_constant_pairs_gt_half_cell'),
                             ('off_constant_samples_gt_quarter_cell', 'off_constant_samples_gt_quarter_cell'),
                             ('off_constant_samples_gt_half_cell', 'off_constant_samples_gt_half_cell'),
                             ('pair_threshold_px', 'pair_threshold_px'), ('cell_px', 'lab_cell_px'),
                             ('confusion_measuredcls_x_truthfamily', 'confusion_blindcls_x_labfamily')):
            chk(f'{ax} {mine}', A[mine], B[theirs])
        for stat in ('median', 'mad', 'min', 'max'):
            chk(f'{ax} drop|printer per-line median {stat}',
                A['by_class'][AT_PLACE_CLASS]['pair_median_error_px'][stat],
                B['by_class'][AT_PLACE_CLASS]['pair_median_error_px'][stat])
            chk(f'{ax} drop|printer error px {stat}', A['by_class'][AT_PLACE_CLASS]['error_px_all_pairs'][stat],
                B['by_class'][AT_PLACE_CLASS]['error_px_all_pairs'][stat])
    J, K = o['axes']['cols']['joints'], cmp_lines['joints']
    for mine, theirs in (('truth_count', 'lab_count'), ('measured_count', 'blind_count'), ('found', 'found'),
                         ('missed', 'missed'), ('false', 'false'), ('found_at_place', 'found_at_place')):
        chk(f'joints {mine}', J[mine], K[theirs])
    for stat in ('median', 'mad', 'min', 'max'):
        chk(f'joints d {stat}', J['d_px'][stat], K['dx_px'][stat])
    return res


# ------------------------------------------------------------------ the tables
def s4(st, digits=3):
    return ' / '.join(f'{st[k]:.{digits}f}' if st.get(k) is not None else '-'
                      for k in ('median', 'mad', 'min', 'max')) if st else '-'


T2_HEAD = ('| scan | axis | lab | blind | found | found at place | missed | false | axis constant px | '
           'pairs off > p/4 / > p/2 | samples off > p/4 / > p/2 | drop\\|printer samples | drop\\|printer error px | '
           'drop\\|printer error cells | drop\\|printer per-line median px | confusion |')


def tables(label: str, o: dict) -> list[str]:
    """T2-shaped rows (README of measure/e049_blind_steps, T2: 'lab' is the truth, 'blind' the
    measured list), the joints of both axes, the signs, and the cells and thresholds."""
    t2 = [T2_HEAD, '|' + '---|' * 16]
    jt = ['| scan | joint axis | lab | blind | found | found at place | missed | false | d px | signs right / wrong / '
          'unknown / no truth sign | lab unpaired px | blind unpaired px |', '|' + '---|' * 12]
    sg = ['| scan | axis | class | pairs | right | wrong | unknown | no truth sign |', '|' + '---|' * 8]
    ct = ['| scan | axis | truth cell px (source) | measured cell px (source) | k truth / measured | threshold | '
          'pair threshold px (cells) | samples (step px) | outside every scrap |', '|' + '---|' * 9]
    f3 = lambda v: '-' if v is None else f'{v:.3f}'
    for ax, A in o['axes'].items():
        dp = A['by_class'].get(AT_PLACE_CLASS, {})
        conf = ', '.join(f'{k.replace("|", chr(92) + "|")} {v}' for k, v in A['confusion_measuredcls_x_truthfamily'].items()) or '-'
        t2.append(f"| {label} | {ax} | {A['truth_lines']} | {A['measured_lines']} | {A['found']} | {A['found_at_place']} | "
                  f"{A['missed']} | {A['false']} | {f3(A['axis_constant_px'])} | "
                  f"{A['off_constant_pairs_gt_quarter_cell']} / {A['off_constant_pairs_gt_half_cell']} | "
                  f"{A['off_constant_samples_gt_quarter_cell']} / {A['off_constant_samples_gt_half_cell']} of "
                  f"{A['off_constant_samples']} | {dp.get('error_px_all_pairs', {}).get('n', 0)} | "
                  f"{s4(dp.get('error_px_all_pairs'))} | {s4(dp.get('error_lab_cells_all_pairs'), 4)} | "
                  f"{s4(dp.get('pair_median_error_px'))} | {conf} |")
        J = A['joints']; S = J['signs']
        un = lambda xs: ', '.join(f'{x:.1f}' for x in xs) or 'none'
        jt.append(f"| {label} | {ax} | {J['truth_count']} | {J['measured_count']} | {J['found']} | {J['found_at_place']} | "
                  f"{J['missed']} | {J['false']} | {s4(J['d_px'])} | {S['right']} / {S['wrong']} / {S['unknown']} / "
                  f"{S['no_truth_sign']} | {un(J['truth_unpaired_px'])} | {un(J['measured_unpaired_px'])} |")
        for key, S in A['signs'].items():
            sg.append(f"| {label} | {ax} | {key.replace('|', chr(92) + '|')} | {S['pairs']} | {S['right']} | {S['wrong']} | "
                      f"{S['unknown']} | {S['no_truth_sign']} |")
        k = o['k']
        ct.append(f"| {label} | {ax} | {A['cell_px']:.4f} ({A['cell_source']}) | {A['measured_cell_px']:.4f} "
                  f"({A['measured_cell_source']}) | {k['truth']} ({k['truth_source']}) / {k['measured']} "
                  f"({k['measured_source']}) | {A['threshold_rule']} | {A['pair_threshold_px']:.3f} "
                  f"({A['pair_threshold_cells']:.3f}) | {A['samples']} ({A['sample_step_px']}) | "
                  f"{len(A['measured_outside_every_scrap'])} |")
    return t2 + [''] + jt + [''] + sg + [''] + ct


# ------------------------------------------------------------------ the runs
def load(p):
    return json.loads(pathlib.Path(p).read_text())


def strip_scraps(L: dict) -> dict:
    P = copy.deepcopy(L)
    for ax in AXES:
        for l in P.get(ax, {}).get('lines', []):
            l.pop('scrap', None)
    return P


def self_proof(dirs: list[str]) -> dict:
    """Every truth list under the folders scored against itself; the confetti ones again with the
    measured side's scrap keys stripped (the piece path)."""
    paths = sorted(p for d in dirs for p in pathlib.Path(d).rglob('*.lines.json'))
    runs = []
    for p in paths:
        T = load(p)
        cases = [('self', T)] + ([('self, scraps stripped', strip_scraps(T))] if T.get('scraps') else [])
        for what, M in cases:
            o = score(M, T)
            bad = perfect(o)
            runs.append({'list': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'case': what,
                         'k': o['k']['truth'], 'cells': {ax: o['axes'][ax]['cell_px'] for ax in AXES},
                         'perfect': not bad, 'why_not': bad, 'score': o})
    return {'lists': len(paths), 'runs': len(runs), 'all_perfect': all(r['perfect'] for r in runs), 'results': runs}


def self_table(P: dict) -> list[str]:
    lines = ['| list | case | k | cell px rows / cols | rows: lines found / truth, constant | cols: lines found / truth, '
             'constant | joints rows / cols found of truth | signs right of paired | perfect |', '|' + '---|' * 9]
    for r in P['results']:
        o = r['score']
        R, Cc = o['axes']['rows'], o['axes']['cols']
        sr = sum(S['right'] for A in (R, Cc) for S in A['signs'].values())
        sp = sum(S['pairs'] for A in (R, Cc) for S in A['signs'].values())
        f3 = lambda v: '-' if v is None else f'{v:.3f}'
        lines.append(f"| {pathlib.Path(r['list']).name} | {r['case']} | {r['k']} | {R['cell_px']:g} / {Cc['cell_px']:g} | "
                     f"{R['found']} / {R['truth_lines']}, {f3(R['axis_constant_px'])} | {Cc['found']} / {Cc['truth_lines']}, "
                     f"{f3(Cc['axis_constant_px'])} | {R['joints']['found']} of {R['joints']['truth_count']} / "
                     f"{Cc['joints']['found']} of {Cc['joints']['truth_count']} | {sr} of {sp} | "
                     f"{'yes' if r['perfect'] else 'NO: ' + '; '.join(r['why_not'])} |")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--measured'); ap.add_argument('--truth')
    ap.add_argument('--self', dest='self_dirs', nargs='+', metavar='DIR')
    ap.add_argument('--out', required=True); ap.add_argument('--md')
    ap.add_argument('--label', default=None)
    ap.add_argument('--threshold', default='cell', choices=['cell', 'spacing'])
    ap.add_argument('--truth-k', type=int); ap.add_argument('--measured-k', type=int)
    ap.add_argument('--against-compare', metavar='COMPARE.json',
                    help="a compare.py output of the same two lists: its 'lines' checked field by field")
    a = ap.parse_args(argv)
    t0 = time.time()
    if a.self_dirs:
        P = self_proof(a.self_dirs)
        P['wall_s'] = time.time() - t0
        pathlib.Path(a.out).write_text(json.dumps(C.jsonable(P), indent=1))
        md = self_table(P)
        if a.md:
            pathlib.Path(a.md).write_text('\n'.join(md) + '\n')
        print('\n'.join(md))
        print(f"{P['runs']} self-scores of {P['lists']} lists: {'all perfect' if P['all_perfect'] else 'NOT all perfect'}"
              f" ({P['wall_s']:.1f} s); wrote {a.out}")
        return 0 if P['all_perfect'] else 1
    if not (a.measured and a.truth):
        ap.error('--measured and --truth, or --self')
    try:
        o = score(load(a.measured), load(a.truth), a.threshold, a.truth_k, a.measured_k)
    except Unknown as exc:
        print(f'refused: {exc}', file=sys.stderr)
        return 2
    o['measured'] = a.measured; o['truth'] = a.truth
    o['measured_sha256'] = hashlib.sha256(pathlib.Path(a.measured).read_bytes()).hexdigest()
    o['truth_sha256'] = hashlib.sha256(pathlib.Path(a.truth).read_bytes()).hexdigest()
    rc = 0
    if a.against_compare:
        res = against_compare(o, load(a.against_compare)['lines'])
        o['against_compare'] = {'file': a.against_compare, 'checks': res, 'all_equal': all(r['equal'] for r in res)}
        bad = [r for r in res if not r['equal']]
        print(f"against compare.py ({a.against_compare}): {len(res) - len(bad)} of {len(res)} fields equal")
        for r in bad:
            print(f"  DIFFER {r['check']}: compare.py {r['compare_py']}, score_steps {r['score_steps']}")
        rc = 0 if not bad else 1
    o['wall_s'] = time.time() - t0
    pathlib.Path(a.out).write_text(json.dumps(C.jsonable(o), indent=1))
    md = tables(a.label or pathlib.Path(a.measured).name, o)
    if a.md:
        pathlib.Path(a.md).write_text('\n'.join(md) + '\n')
    print('\n'.join(md))
    print(f'wrote {a.out} ({o["wall_s"]:.1f} s)')
    return rc


if __name__ == '__main__':
    sys.exit(main())
