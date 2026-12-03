"""residue_lines.py: parts 3 and 4, where the run's residue lies against the lines.

Part 3, windows.  Every planned window (a place subject the scheduler seated, quartered children
included, as `measure/e049_placement_control/tables.py` counts them) has a native box, its region
cells through the survey's region frame (`page_map.region_to_native`).  A profile error (part 1's
inventory, one entry per physical item) CROSSES a window when, at the window's native centre on the
other axis, its position along its own axis lies inside the box: a row line `[x, y]` at the centre
x, a column line `[y, x]` at the centre y (both by the lab's rule, `compare.evaluate`), a joint
(a straight scan column) by its x.  Per level, the share of the unplaced windows (planned minus
placed) that an error of each class crosses is set beside the placed windows' share.

Part 3, tiles: `residue_tiles.py`.

Part 4, the 2 px level.  The unplaced windows of level 0 with their settled states (the multiset of
`WindowSettled` states each walked) and their positions, set against the joints (the lab's eleven
joint columns crossing the window's box; whether one of them is one the profile wrote as a line)
and against the line density (the lab lines inside the window's page box per 100 cells per axis,
and whether one of the row axis's eleven irregular gaps lies inside).
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from measure.e049_blind_steps import compare as C
from measure.e049_steps_residue.record import LabTruth, PlannedWindow, RunRecord
from measure.e049_steps_residue.slices import JOINT_MATCH_CELLS
from holo.receiver.lib import page_map



def position_on(e: dict, ax: str, at: float) -> float:
    """An error's position along its axis (native px) at `at` on the other axis."""
    if 'x_px' in e and (e.get('pts') is None or e['class'] in ('missed_joint', 'invented_joint', 'joint_as_line')):
        return float(e['x_px'])
    pts = np.asarray(e['pts'], np.float64)
    return float(C.evaluate(pts, np.array([at], np.float64))[0])


def crosses(e: dict, box: tuple[float, float, float, float]) -> bool:
    y0, x0, y1, x1 = box
    if e['axis'] == 'rows':
        v = position_on(e, 'rows', 0.5 * (x0 + x1))
        return y0 <= v <= y1
    v = position_on(e, 'cols', 0.5 * (y0 + y1))
    return x0 <= v <= x1


def level_name(run: RunRecord, level: int) -> str:
    return f'L{level} ({run.levels_ppc[level]} ppc)' if level < len(run.levels_ppc) else f'L{level}'


def windows_part(run: RunRecord, lab: LabTruth, errs: list[dict]) -> dict:
    """Part 3, windows (module doc)."""
    classes = sorted({e['class'] for e in errs})
    rows: dict = defaultdict(lambda: {'planned': 0, 'placed': 0, 'unplaced': 0,
                                      'crossed': defaultdict(Counter)})
    per_window = []
    for key, w in sorted(run.windows.items()):
        level, region, ext = key
        if region != 0:
            continue
        hit = Counter(e['class'] for e in errs if crosses(e, w.native_box))
        R = rows[level]
        R['planned'] += 1
        state = 'placed' if w.placed else 'unplaced'
        R[state] += 1
        for cls in classes:
            R['crossed'][state][cls] += int(hit[cls] > 0)
        R['crossed'][state]['any'] += int(sum(hit.values()) > 0)
        per_window.append({'key': [level, region, list(ext)], 'placed': w.placed, 'errors': dict(hit)})
    out = {}
    for level, R in sorted(rows.items()):
        share = {}
        for state in ('placed', 'unplaced'):
            n = R[state]
            share[state] = {cls: (R['crossed'][state][cls], n) for cls in classes + ['any']}
        out[level_name(run, level)] = {'planned': R['planned'], 'placed': R['placed'],
                                       'unplaced': R['unplaced'], 'crossed_by_class': share}
    small = sum(1 for k in run.windows if k[1] != 0)
    small_placed = sum(1 for k, w in run.windows.items() if k[1] != 0 and w.placed)
    return {'levels': out, 'classes': classes,
            'small_regions': {'planned': small, 'placed': small_placed,
                              'note': 'regions 1 to 7 (the survey\'s small regions at the margins) left out of the rates'},
            'windows': per_window}


def lab_in_box(lab: LabTruth, w: PlannedWindow) -> dict:
    r0, c0, r1, c1 = w.page_box_lab
    rows = lab.rows_index[(lab.rows_index >= r0) & (lab.rows_index < r1)]
    cols = lab.cols_index[(lab.cols_index >= c0) & (lab.cols_index < c1)]
    irregular = [g for g in lab.raw['rows']['irregular_gaps_fixed_lines'] if r0 <= g[0] < r1 or r0 <= g[1] < r1]
    return {'rows': len(rows), 'cols': len(cols), 'rows_per_100': 100 * len(rows) / max(r1 - r0, 1),
            'cols_per_100': 100 * len(cols) / max(c1 - c0, 1), 'irregular_row_gap': bool(irregular)}


def level0_part(run: RunRecord, lab: LabTruth, errs: list[dict]) -> dict:
    """Part 4 (module doc)."""
    as_line_x = [e['x_px'] for e in errs if e['class'] == 'joint_as_line']
    states = Counter()
    combos = Counter()
    by: dict = defaultdict(lambda: Counter())
    positions = []
    dens_by: dict = defaultdict(list)
    placed_child = {w.parent for w in run.windows.values() if w.parent is not None and w.placed}
    for key, w in sorted(run.windows.items()):
        level, region, ext = key
        if level != 0 or region != 0:
            continue
        y0, x0, y1, x1 = w.native_box
        js = lab.joints_x_px[(lab.joints_x_px >= x0) & (lab.joints_x_px <= x1)]
        as_line = any(x0 <= x <= x1 for x in as_line_x)
        dens = lab_in_box(lab, w)
        r0, c0, r1, c1 = w.page_box_lab
        edge = min(r0, c0, lab.field_cells_yx[0] - r1, lab.field_cells_yx[1] - c1) < 1
        size = f'{w.shape_yx[0]}x{w.shape_yx[1]}'
        state = 'placed' if w.placed else 'unplaced'
        feats = {'size': size, 'lab joints crossing': str(len(js)),
                 'a joint the profile wrote as a line crosses': str(as_line),
                 'an irregular row gap inside': str(dens['irregular_row_gap']),
                 'on the field edge (page box past the field)': str(edge),
                 'a column line the profile placed off the constant crosses': str(any(
                     crosses(e, w.native_box) for e in errs if e['class'] == 'off_constant')),
                 'page-row band (cells, by the box centre)': row_band(w),
                 'kind': ('quarter (100 x 100)' if w.parent is not None else
                          'whole (200 x 200), a quarter of it placed' if key in placed_child else
                          'whole (200 x 200), no quarter placed'),
                 'route': str(w.route)}
        dens_by[state].append((dens['rows_per_100'], dens['cols_per_100']))
        for f, v in feats.items():
            by[(f, v)][state] += 1
        if not w.placed:
            for s in w.settled:
                states[s] += 1
            combos[' + '.join(f'{s} x{n}' if n > 1 else s for s, n in sorted(Counter(w.settled).items()))] += 1
            positions.append({'extent_cells': list(ext), 'page_box_lab': [round(v, 1) for v in w.page_box_lab],
                              'joints': len(js), 'joint_as_line': as_line,
                              'rows_per_100': round(dens['rows_per_100'], 2),
                              'cols_per_100': round(dens['cols_per_100'], 2), 'settled': dict(Counter(w.settled))})
    table = {f'{f} = {v}': dict(c) for (f, v), c in sorted(by.items())}
    density = {st: {'windows': len(v), 'rows_per_100_mean': float(np.mean([a for a, _ in v])),
                    'cols_per_100_mean': float(np.mean([b for _, b in v]))} for st, v in dens_by.items() if v}
    return {'unplaced_settled_events': dict(states.most_common()),
            'unplaced_settled_combinations': dict(combos.most_common()),
            'placed_vs_unplaced_by_feature': table, 'lab_line_density': density,
            'unplaced_windows': positions,
            'map': level0_map(run, lab, as_line_x)}


#: The page-row bands of part 4's feature table, in page cells (a 200-cell window's 160-cell step
#: times five: the page's 3,328 rows in five bands).
ROW_BAND_CELLS = 800


def row_band(w: PlannedWindow) -> str:
    centre = 0.5 * (w.page_box_lab[0] + w.page_box_lab[2])
    b = int(max(centre, 0) // ROW_BAND_CELLS)
    return f'{b * ROW_BAND_CELLS}..{(b + 1) * ROW_BAND_CELLS - 1}'


def level0_map(run: RunRecord, lab: LabTruth, as_line_x: list[float]) -> list[str]:
    """The level-0 parent windows (200 x 200, step 160) on a grid: 'P' placed, 'q' not placed with a
    placed quarter, 'x' neither.  The first line marks the grid columns whose first 160 region cells
    a lab joint crosses: '|' a joint the profile holds, '#' one it wrote as a line, '-' none."""
    parents = {k: w for k, w in run.windows.items() if k[0] == 0 and k[1] == 0 and w.parent is None}
    children = defaultdict(list)
    for k, w in run.windows.items():
        if k[0] == 0 and w.parent is not None:
            children[w.parent].append(w)
    ys = sorted({k[2][0] for k in parents}); xs = sorted({k[2][1] for k in parents})
    origin, step = run.region_frames[0]
    header = ''
    for x in xs:
        _y, xa = page_map.region_to_native(origin, step, 0, x)
        _y, xb = page_map.region_to_native(origin, step, 0, x + (xs[1] - xs[0] if len(xs) > 1 else 200))
        inside = [j for j in lab.joints_x_px if xa <= j < xb]
        header += '-' if not inside else '#' if any(abs(j - a) < JOINT_MATCH_CELLS * lab.cell_px['cols']
                                                       for j in inside for a in as_line_x) else '|'
    out = [header]
    for y in ys:
        s = ''
        for x in xs:
            cand = [k for k in parents if k[2][0] == y and k[2][1] == x]
            if not cand:
                s += ' '
                continue
            w = parents[cand[0]]
            if w.placed:
                s += 'P'
            elif any(c.placed for c in children.get(cand[0], [])):
                s += 'q'
            else:
                s += 'x'
        out.append(s)
    return out
