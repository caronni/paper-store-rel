"""slices.py: part 2, each placement's `print_steps` and `scan_joints` against the lab, per window.

A placement's `print_steps` is, per LOCAL axis (y, x), the stepped cells (window-local, int16) with
their dots and signs, then k (`data.Placement`, layout of 1e62b4fa and of the run's tree fd7bf5dd):
`((cells, dots, sign), (cells, dots, sign), k)`, or `()` for a window that held no line.  A
stepped cell t on local axis a is the page cell `CellFrame.window_cells(rot_k, shape,
page_origin).page_cells_of` gives for the local cell with t on axis a (`lib/page_map`, the run's
tree); its page axis is the one that moves with t.  The lab's `index` is the thinned cell itself
(the list's `conventions.index`), and the slice's cell is the changed cell, the one before the
line's END (`page_terms.assign_steps`: round(e - D_w) less one on an axis the scan runs along), so
a right slice entry equals the lab's index.

Per window and page axis, the lab lines whose index lies inside the window's page extent (the
planned cells mapped to the page, clipped to the field) are paired one to one with the slice's
entries, nearest first, within `PAIR_REACH_CELLS`; then exact (offset 0), one cell off, farther
(2 to the reach), MISSED (a lab line in the extent with no slice entry), INVENTED (a slice entry
with no lab line within the reach, the lab lines just outside the extent included so that a
boundary line is not called invented).

The joints: `scan_joints` is, per LEVEL axis (y, x), (device position in level px of the pose's
level, signed size).  The scanner's joints of this page lie on the column axis (the lab's eleven
wandering column lines); per window the count on x is set against the profile's column joints whose
native x lies inside the window's native x span (`steps_in_window` keeps exactly those: their scan
position inside the raster span of the planned cells) and against the lab's joints in that span.
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from holo.receiver import data
from holo.receiver.lib import geometry, page_map
from measure.e049_steps_residue.record import LabTruth, RunRecord

#: The pairing reach in cells: under the smallest gap between two lab lines on one axis (16 rows,
#: the lab list's `spacing_table_fixed_lines`; 23 on the columns), so a pair never jumps a line.
PAIR_REACH_CELLS = 3
#: A lab line this close (cells) to the extent's first or last cell is a BOUNDARY line: its END
#: may sit on the far side of the window's edge, so its absence from the slice is reported apart.
BOUNDARY_CELLS = 1
#: A profile joint within this many cells of a lab joint is the same joint (the fact's joints sit
#: -5.3 to +2.4 px from the lab's, part 1's joints-apart pairs; a cell is 8 px).
JOINT_MATCH_CELLS = 2
#: The window's local axis cut into this many parts, from its local cell 0, for the offsets'
#: position (a pitch error grows from the window's middle to both ends).
FIFTHS = 5
LOCAL_AXES = ('y', 'x')
PAGE_AXES = ('rows', 'cols')


def page_axis_of(frame: page_map.CellFrame, shape_yx: tuple[int, int], local: int) -> int:
    """The page axis a local axis runs along (0 rows, 1 cols)."""
    zero = np.zeros((1, 2), np.int64)
    one = zero.copy(); one[0, local] = 1
    d = frame.page_cells_of(one)[0] - frame.page_cells_of(zero)[0]
    nz = np.nonzero(d)[0]
    if len(nz) != 1:
        raise ValueError(f'local axis {local} maps to page delta {d}')
    return int(nz[0])


def page_cells_on_axis(frame: page_map.CellFrame, local: int, cells: np.ndarray, page_axis: int) -> np.ndarray:
    pts = np.zeros((len(cells), 2), np.int64)
    pts[:, local] = np.asarray(cells, np.int64)
    return frame.page_cells_of(pts)[:, page_axis] if len(cells) else np.zeros(0, np.int64)


def pair(slice_page: np.ndarray, lab_near: np.ndarray, reach: int) -> list[tuple[int, int]]:
    """One-to-one pairs (i slice, j lab) nearest first within `reach` cells."""
    if not len(slice_page) or not len(lab_near):
        return []
    d = np.abs(slice_page[:, None] - lab_near[None, :])
    order = np.argsort(d, axis=None, kind='stable')
    used_i, used_j, out = set(), set(), []
    for flat in order:
        i, j = divmod(int(flat), d.shape[1])
        if d[i, j] > reach:
            break
        if i in used_i or j in used_j:
            continue
        used_i.add(i); used_j.add(j); out.append((i, j))
    return out


def window_extent(frame: page_map.CellFrame, shape_yx: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    corners = np.array([[0, 0], [shape_yx[0] - 1, shape_yx[1] - 1], [0, shape_yx[1] - 1],
                        [shape_yx[0] - 1, 0]], np.int64)
    page = frame.page_cells_of(corners)
    return page.min(0), page.max(0)


def native_span(p: data.Placement, lo: np.ndarray, hi: np.ndarray) -> tuple[float, float, float, float]:
    """The native box of the window's page cells (by edge) through its own native affine."""
    rr = np.array([lo[0], lo[0], hi[0] + 1, hi[0] + 1], np.float64)
    cc = np.array([lo[1], hi[1] + 1, lo[1], hi[1] + 1], np.float64)
    y, x = geometry.apply_affine(p.native_affine, rr, cc)
    return float(y.min()), float(x.min()), float(y.max()), float(x.max())


def profile_errors_by_index(errs: list[dict]) -> dict[str, dict[int, str]]:
    """The lab indices the profile got wrong, per page axis (part 1's inventory)."""
    out: dict[str, dict[int, str]] = {'rows': {}, 'cols': {}}
    for e in errs:
        if e.get('lab_index') is not None and e['class'] in ('off_constant', 'missed_line'):
            out[e['axis']][int(e['lab_index'])] = e['class']
    return out


def compare(run: RunRecord, lab: LabTruth, errs: list[dict], fact_joints_x_px: np.ndarray,
            lab_joints_x_px: np.ndarray) -> dict:
    """Part 2 over every placement (module doc)."""
    n_rows, n_cols = lab.field_cells_yx
    lab_idx = {0: lab.rows_index, 1: lab.cols_index}
    wrong = profile_errors_by_index(errs)
    joint_as_line_x = np.array([float(np.median(np.asarray(e['pts'])[:, 1])) for e in errs
                                if e['class'] == 'joint_as_line' and e.get('pts') is not None])
    tally: dict = defaultdict(Counter)
    offsets: dict = defaultdict(Counter)
    by_fifth: dict = defaultdict(Counter)
    signs: dict = defaultdict(Counter)
    detail: list[dict] = []
    joints: dict = defaultdict(Counter)
    joint_offsets_px: list[float] = []
    for p in run.placements:
        level = int(p.level_index)
        ext = p.window_id[3]
        shape = (int(ext[2]) - int(ext[0]), int(ext[3]) - int(ext[1]))
        frame = page_map.CellFrame.window_cells(p.rot_k, shape, p.page_origin_yx)
        lo, hi = window_extent(frame, shape)
        steps = p.print_steps
        has_k = bool(steps) and len(steps) == 3
        win = {'key': [level, int(p.region_index), list(ext)], 'page_origin_yx': list(p.page_origin_yx),
               'rot_k': int(p.rot_k), 'route': p.route, 'axes': {}}
        y0, x0, y1, x1 = native_span(p, lo, hi)
        fact_in = fact_joints_x_px[(fact_joints_x_px >= x0) & (fact_joints_x_px <= x1)]
        lab_in = lab_joints_x_px[(lab_joints_x_px >= x0) & (lab_joints_x_px <= x1)]
        jclass = joint_class(lab_in, fact_joints_x_px, lab.cell_px['cols'])
        for local in (0, 1):
            pa = page_axis_of(frame, shape, local)
            ax = PAGE_AXES[pa]
            first, last = max(int(lo[pa]), 0), min(int(hi[pa]), (n_rows, n_cols)[pa] - 1)
            if steps:
                cells, dots, sgn = (np.asarray(v) for v in steps[local])
            else:
                cells, dots, sgn = np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, np.int64)
            sp = page_cells_on_axis(frame, local, cells, pa)
            near = lab_idx[pa][(lab_idx[pa] >= first - PAIR_REACH_CELLS) & (lab_idx[pa] <= last + PAIR_REACH_CELLS)]
            inside = (near >= first) & (near <= last)
            pairs = pair(sp, near, PAIR_REACH_CELLS)
            pi, pj = {i for i, _ in pairs}, {j for _, j in pairs}
            k = (level, ax)
            for i, j in pairs:
                d = int(sp[i] - near[j])
                offsets[k][d] += 1
                fifth = min(int(FIFTHS * abs(int(near[j]) - int(page_cells_on_axis(frame, local, np.zeros(1), pa)[0]))
                                / shape[local]), FIFTHS - 1)
                by_fifth[k][(fifth, int(np.sign(d)))] += 1
                cls = 'exact' if d == 0 else 'one_off' if abs(d) == 1 else 'far'
                tally[k][cls] += 1
                signs[k][f'paired sign {int(sgn[i]):+d}'] += 1
                if d != 0:
                    tally[k][f'{cls}: lab line a profile error ({wrong[ax].get(int(near[j]), "no")})'] += 1
                    tally[k][f'{cls}: window\'s lab joints {jclass}'] += 1
                tally[k][f'paired lines: window\'s lab joints {jclass}'] += 1
            for j in range(len(near)):
                if j in pj or not inside[j]:
                    continue
                t = int(near[j])
                tally[k]['missed'] += 1
                edge = min(t - first, last - t) < BOUNDARY_CELLS
                tally[k]['missed at the extent boundary' if edge else 'missed inside'] += 1
                tally[k][f'missed: lab line a profile error ({wrong[ax].get(t, "no")})'] += 1
            for i in range(len(sp)):
                if i in pi:
                    continue
                tally[k]['invented'] += 1
                signs[k][f'invented sign {int(sgn[i]):+d}'] += 1
                why = 'no'
                if ax == 'cols' and len(joint_as_line_x):
                    # the invented column cell against the lab joints the profile wrote as lines, at the
                    # window's middle row, through the window's own affine
                    mid_r = 0.5 * (lo[0] + hi[0] + 1)
                    _, x = geometry.apply_affine(p.native_affine, np.array([mid_r]), np.array([sp[i] + 1.0]))
                    if np.min(np.abs(joint_as_line_x - x[0])) < 2 * lab.cell_px['cols']:
                        why = 'a lab joint the profile wrote as a line'
                if why == 'no' and ax == 'rows' and (sp[i] <= 1 or sp[i] >= n_rows - 2):
                    why = 'at the field edge'
                tally[k][f'invented: {why}'] += 1
            tally[k]['lab lines in extent'] += int(inside.sum())
            tally[k]['slice entries'] += int(len(sp))
            tally[k]['windows'] += 1
            tally[k][f'windows: lab joints {jclass}'] += 1
            win['axes'][ax] = {'slice_page': sp.tolist(), 'lab_in_extent': near[inside].tolist(),
                               'pairs': [[int(sp[i]), int(near[j])] for i, j in pairs]}
            dots_set = Counter(int(v) for v in dots)
            for dv, n in dots_set.items():
                signs[k][f'dots {dv}'] += n
        if has_k:
            signs[(level, 'k')][f'k {int(steps[2])}'] += 1
        # the joints on the level's x axis
        sj = p.scan_joints
        n_y = len(sj[0][0]) if sj else 0
        n_x = len(sj[1][0]) if sj else 0
        J = joints[level]
        J['windows'] += 1
        J['slice joints on y'] += n_y
        J['slice joints on x'] += n_x
        J['profile joints in span'] += int(len(fact_in))
        J['lab joints in span'] += int(len(lab_in))
        J['windows: slice count = profile joints in span'] += int(n_x == len(fact_in))
        J['windows with a lab joint in span'] += int(len(lab_in) > 0)
        J['windows with a lab joint in span and none in the slice'] += int(len(lab_in) > 0 and n_x == 0)
        if n_x:
            scale = scale_of(run, level)
            native = (np.asarray(sj[1][0], np.float64) + 0.5) * scale - 0.5
            for xv in native:
                if len(lab_in):
                    joint_offsets_px.append(float(xv - lab_in[np.argmin(np.abs(lab_in - xv))]))
        win['joints'] = {'slice_x': n_x, 'slice_y': n_y, 'profile_in_span': len(fact_in), 'lab_in_span': len(lab_in)}
        detail.append(win)
    return {'tally': {f'L{k[0]} {k[1]}': dict(v) for k, v in sorted(tally.items())},
            'offsets': {f'L{k[0]} {k[1]}': {str(d): n for d, n in sorted(v.items())} for k, v in sorted(offsets.items())},
            'offset_sign_by_fifth_of_the_window': {
                f'L{k[0]} {k[1]}': {f'fifth {f + 1}': {'-': v[(f, -1)], '0': v[(f, 0)], '+': v[(f, 1)]}
                                    for f in range(FIFTHS)} for k, v in sorted(by_fifth.items())},
            'signs': {f'L{k[0]} {k[1]}': dict(v) for k, v in sorted(signs.items(), key=lambda kv: str(kv[0]))},
            'joints': {f'L{k}': dict(v) for k, v in sorted(joints.items())},
            'joint_slice_minus_lab_native_px': {'n': len(joint_offsets_px),
                                                'median': float(np.median(joint_offsets_px)) if joint_offsets_px else None,
                                                'min': float(np.min(joint_offsets_px)) if joint_offsets_px else None,
                                                'max': float(np.max(joint_offsets_px)) if joint_offsets_px else None},
            'per_lab_line': per_lab_line(detail, wrong),
            'windows': detail}


#: A lab line is listed as POORLY HELD when fewer than this share of the placements whose extent
#: holds it carry it exact (a choice of this instrument, 2026-11-21: the median line is held exact
#: by about nine in ten).
POORLY_HELD_SHARE = 0.5


def per_lab_line(detail: list[dict], wrong: dict[str, dict[int, str]]) -> dict:
    """Per page axis and lab line: the placements whose extent holds it, how many carry it exact,
    one off, farther, or not at all; the lines held exact by under `POORLY_HELD_SHARE`."""
    out = {}
    for ax in PAGE_AXES:
        held: dict = defaultdict(Counter)
        for w in detail:
            a = w['axes'][ax]
            paired = {l: s_ - l for s_, l in a['pairs']}
            for t in a['lab_in_extent']:
                d = paired.get(t)
                held[t]['held'] += 1
                held[t]['missed' if d is None else 'exact' if d == 0 else 'one_off' if abs(d) == 1 else 'far'] += 1
        shares = {t: c['exact'] / c['held'] for t, c in held.items()}
        poor = sorted(t for t, v in shares.items() if v < POORLY_HELD_SHARE)
        out[ax] = {'lines': len(held), 'median_exact_share': float(np.median(list(shares.values()))) if shares else None,
                   'poorly_held': [{'lab_index': t, **dict(held[t]), 'exact_share': round(shares[t], 3),
                                    'profile_error': wrong[ax].get(t)} for t in poor]}
    return out


def joint_class(lab_in: np.ndarray, fact_x_px: np.ndarray, cell_px: float) -> str:
    """What the profile made of the lab joints in a window's span: 'none in span', 'all carried'
    (each has a profile joint within `JOINT_MATCH_CELLS`), or 'one not carried'."""
    if not len(lab_in):
        return 'none in span'
    carried = [bool(len(fact_x_px)) and float(np.min(np.abs(fact_x_px - x))) <= JOINT_MATCH_CELLS * cell_px
               for x in lab_in]
    return 'all carried' if all(carried) else 'one not carried'


def scale_of(run: RunRecord, level: int) -> float:
    """Native px per level px: the native level's cells per cell over this level's (levels_ppc of
    CaptureOpen, '2', '4', '8' on this record: scales 4, 2, 1)."""
    ppc = [float(v) for v in run.levels_ppc]
    return ppc[-1] / ppc[level]
