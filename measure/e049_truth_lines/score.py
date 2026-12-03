"""score.py: every variant's lines scored against the reference list, band by band and by resampling.

Reads OUT/check.json, the reference list and, per variant, OUT/variants/NAME/{lines.v1.json,
lines.v2.json, tiles.npz}; writes OUT/results.json.  No number is typed here.

The reference (the lab's v1 list of page 7): its lines at one index are the PRINTER lines (rows 141,
columns 98); its wandering lines are the scanner's JOINTS as v1 marks them (columns 11).

Matching a variant's lines (per axis, one to one, greedy in this order), with each variant line's
IDENTITY by position (position.py: the reference line, printer line or joint, that more than half
of its measured points lie at, within 2 px after the variant's own local offset):
  1. a printer line of the reference and a variant line at the same index ("at index"), among
     several the one with the most points at that reference line, then one v1 reports at one
     index, then the first; a variant line whose identity is ANOTHER reference line is not taken;
  2. the rest: a variant line one cell off ("one off"), chosen the same way;
  3. a joint of the reference and a variant line whose identity is that joint ("joint found");
  4. what is left of the variant's lines is "false" (where the reference has none), each said:
     a duplicate (its identity a reference line already matched), at no reference line (no
     identity), or at a reference line matched to none (identity, but its index 2 or more off).
A line at index is split by its bands (index_by_band, the finder's own per-band index): every band
at the index, or some bands at another index (which v1 then reports as wandering, or not where the
band's fit was rejected).  Each joint's COVERAGE: of the reference joint's measured points, those
with a point of some variant line at the joint (within 250 px in u), whichever line it is part of.
The earlier rule (a joint found by any line whose index range meets the joint's widened by one
cell, no position) is kept beside it as joints_found_by_index_range_rule.
The pixel offset of a matched line: the variant's polyline minus the reference's, both evaluated
with v1's own Lines.evaluate at the u of the reference's points that lie within the variant's
points (no extrapolation), in px along the axis.

The PATH of a line found at index: pass 1 if at least half of the axis's bands with data (v1's
denominator) have a thinned cell at its index, else pass 2 (linked band to band; v1 keeps such a
track from keep_min = 8 bands at whatever index each was linked).

Band level (one band = one tile wide along the line): a band's own thinned cells are v1's per-band
decoding (the first lines of v1.detect_axis, which v2 exposes as band_thins; the gap noise it
returns is checked equal to the list's), on the per-band data in the variant's tiles cache.  A band
HAS DATA at a cell q when the centres of q - 1, q and q + 1 are usable there (finite and ok).  For a
printer line at q and a band with data: at index (the band has a thinned cell at q), one off (at
q - 1 or q + 1, not q), not found.  A cell examined for false lines: a cell with data whose
distance to every reference printer line is 2 or more and that lies outside every joint's index
range widened by 1; false if the band has a thinned cell there.  k bands: kbands.py.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time

import numpy as np

from measure.e049_truth_lines import inputs, kbands, position, truth

AXES: tuple[str, ...] = ('rows', 'cols')
YELLOW_TILE_COLS: tuple[int, ...] = (10, 11, 12)
CELL_COLS_640_831: tuple[int, int] = (640, 832)
#: A v2 joint matches another within this many px of scan x (one cell is about 7.84 px).
JOINT_MATCH_PX: float = 8.0
#: A reference joint's point is covered by a variant point at the joint within this many px in u
#: (half a band).
COVER_DU_PX: float = 250.0


# ------------------------------------------------------------------ lists
def load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text())


def printer_and_joints(L: dict, axis: str) -> tuple[list[dict], list[dict]]:
    lines = L[axis]['lines']
    return [l for l in lines if not l['wandering']], [l for l in lines if l['wandering']]


def evaluate(points: list, u: np.ndarray) -> np.ndarray:
    """v1's Lines.evaluate (linear between points, straight beyond with the fitted slope)."""
    return inputs.v1().Lines.evaluate(np.array(points, float), u)


def offsets(var_line: dict, ref_line: dict) -> np.ndarray:
    """The variant's position minus the reference's (px along the axis) at the reference's own
    points that lie within the variant's u range."""
    rp = np.array(ref_line['points'], float); vp = np.array(var_line['points'], float)
    if not len(rp) or not len(vp):
        return np.zeros(0)
    u = rp[:, 0]
    inside = (u >= vp[:, 0].min()) & (u <= vp[:, 0].max())
    if not inside.any():
        return np.zeros(0)
    return evaluate(var_line['points'], u[inside]) - rp[inside, 1]


def spread(v: np.ndarray) -> dict[str, object]:
    v = np.asarray(v, float)
    if not len(v):
        return dict(n=0)
    mad = float(np.median(np.abs(v - np.median(v))))
    return dict(n=int(len(v)), median_px=round(float(np.median(v)), 3), sd_px=round(float(np.std(v)), 3),
                mad_sd_px=round(1.4826 * mad, 3), p5_px=round(float(np.percentile(v, 5)), 3),
                p95_px=round(float(np.percentile(v, 95)), 3),
                median_abs_px=round(float(np.median(np.abs(v))), 3))


def bands_elsewhere(var_line: dict, q: int) -> list[list[int]]:
    """The variant line's bands at an index other than q: [band, index, found by the band (1) or
    filled from its neighbours (0)], from the finder's own index_by_band."""
    return [[int(e[0]), int(e[3]), int(bool(e[4]))] for e in var_line['index_by_band'] if int(e[3]) != q]


def key_name(k: position.Key | None) -> str | None:
    return None if k is None else f'{k[0]} {k[1]}'


def index_range_rule(ref: dict, var: dict, axis: str, ref_filter=None) -> list[int]:
    """The earlier rule, kept for comparison: printer lines by index (a line at one index first),
    then a joint found by any remaining line whose index range meets the joint's widened by one
    cell.  The joints it calls found."""
    rp, rj = printer_and_joints(ref, axis)
    if ref_filter is not None:
        rp = [l for l in rp if ref_filter(l)]; rj = [l for l in rj if ref_filter(l)]
    vl = list(var[axis]['lines']) if axis in var else []
    used: set[int] = set()
    def take(cands: list[int]) -> int | None:
        cands = sorted((i for i in cands if i not in used), key=lambda i: (vl[i]['wandering'], i))
        if not cands:
            return None
        used.add(cands[0]); return cands[0]
    pending = [l for l in rp if take([i for i, v in enumerate(vl) if v['index'] == l['index']]) is None]
    for l in pending:
        take([i for i, v in enumerate(vl) if abs(v['index'] - l['index']) == 1])
    found = []
    for l in rj:
        lo, hi = l['index_range'][0] - 1, l['index_range'][1] + 1
        if take([i for i, v in enumerate(vl) if v['index_range'][1] >= lo and v['index_range'][0] <= hi]) is not None:
            found.append(l['index'])
    return found


def match(ref: dict, var: dict, axis: str, ref_filter=None) -> dict[str, object]:
    """The matching of the module doc for one axis; `ref_filter(line)` limits the reference lines
    scored (the false ones are then the variant's unmatched lines whose index passes it too).  The
    identities and local offsets are always taken over the whole axis."""
    rp_all, rj_all = printer_and_joints(ref, axis)
    rp = [l for l in rp_all if ref_filter is None or ref_filter(l)]
    rj = [l for l in rj_all if ref_filter is None or ref_filter(l)]
    vl = list(var[axis]['lines']) if axis in var else []
    R = position.Reference(rp_all + rj_all)
    # the local offsets from a first pick by index alone (a line at one index first)
    first: dict[int, float] = {}
    for l in rp_all:
        c = sorted((i for i, v in enumerate(vl) if v['index'] == l['index']), key=lambda i: (vl[i]['wandering'], i))
        if c:
            d = offsets(vl[c[0]], l)
            if len(d):
                first[int(l['index'])] = float(np.median(d))
    local = position.LocalOffset(first)
    loc = [local(v['index']) for v in vl]
    asg = [R.assign_with_u(v, loc[i][0]) for i, v in enumerate(vl)]
    ids = [position.identity([k for _, k in a]) for a in asg]
    used: set[int] = set()

    def pts_at(i: int, key: position.Key) -> int:
        return sum(1 for _, k in asg[i] if k == key)

    def take(cands: list[int], key: position.Key, own: bool) -> int | None:
        """The best unused candidate for the reference line `key`; with own, a candidate whose
        identity is another reference line is not taken."""
        cands = [i for i in cands if i not in used and (not own or ids[i]['identity'] in (None, key))]
        if not cands:
            return None
        cands.sort(key=lambda i: (-pts_at(i, key), vl[i]['wandering'], i))
        used.add(cands[0]); return cands[0]
    at, off, missed, pending, refused = [], [], [], [], []
    for l in rp:
        key = position.key_of(l)
        same = [i for i, v in enumerate(vl) if v['index'] == l['index']]
        i = take(same, key, True)
        if i is None:
            pending.append(l)
            if [j for j in same if j not in used]:
                refused.append([l['index'], [key_name(ids[j]['identity']) for j in same if j not in used]])
        else:
            at.append((l, i))
    for l in pending:
        i = take([i for i, v in enumerate(vl) if abs(v['index'] - l['index']) == 1], position.key_of(l), True)
        if i is None:
            missed.append(l)
        else:
            off.append((l, i))
    jf, jm = [], []
    for l in rj:
        key = position.key_of(l)
        i = take([i for i in range(len(vl)) if ids[i]['identity'] == key], key, True)
        if i is None:
            jm.append(l)
        else:
            jf.append((l, i))
    matched = {position.key_of(l) for l, _ in at + off + jf}
    false = [i for i in range(len(vl)) if i not in used and (ref_filter is None or ref_filter(vl[i]))]

    def false_kind(i: int) -> str:
        k = ids[i]['identity']
        return 'none' if k is None else ('duplicate' if k in matched else 'unmatched_reference_line')
    # joints: coverage, the track taken, and the rule's numbers for each
    joints_detail = []
    for l in rj:
        key = position.key_of(l)
        ref_u = position.measured(l['points'])[:, 0]
        at_j = np.array([u for a in asg for u, k in a if k == key], float)
        covered = int(sum(1 for u in ref_u if len(at_j) and np.min(np.abs(at_j - u)) <= COVER_DU_PX))
        hit = [i for jl, i in jf if jl is l]
        lo_px, nloc, reach = local(l['index'])
        det = dict(index=l['index'], index_range=l['index_range'], found=bool(hit),
                   reference_points=int(len(ref_u)), reference_points_covered=covered,
                   local_offset_px=round(lo_px, 3), local_offset_lines=nloc, local_offset_reach_cells=reach,
                   tracks_with_points_at_it=[[vl[i]['index'], vl[i]['index_range'], pts_at(i, key), ids[i]['points'],
                                              key_name(ids[i]['identity'])] for i in range(len(vl)) if pts_at(i, key)])
        if hit:
            i = hit[0]
            det.update(track=dict(index=vl[i]['index'], index_range=vl[i]['index_range'], wandering=vl[i]['wandering'],
                                  bands_found=vl[i]['bands_found'], points=ids[i]['points'], counts=ids[i]['counts'],
                                  mixed=ids[i]['mixed'],
                                  # the same track's points with no local offset taken off
                                  counts_without_local_offset=position.identity(R.assign(vl[i], 0.0))['counts']))
        joints_detail.append(det)
    d_at = np.concatenate([offsets(vl[i], l) for l, i in at]) if at else np.zeros(0)
    d_off = np.concatenate([offsets(vl[i], l) for l, i in off]) if off else np.zeros(0)
    d_j = np.concatenate([offsets(vl[i], l) for l, i in jf]) if jf else np.zeros(0)
    per_line_at = [float(np.median(offsets(vl[i], l))) for l, i in at if len(offsets(vl[i], l))]
    at_lines = [dict(index=l['index'], wandering=bool(vl[i]['wandering']), bands_found=vl[i]['bands_found'],
                     bands_filled=vl[i]['bands_filled'], index_range=vl[i]['index_range'],
                     bands_elsewhere=bands_elsewhere(vl[i], l['index']),
                     identity=key_name(ids[i]['identity']), mixed=ids[i]['mixed'], counts=ids[i]['counts'])
                for l, i in at]
    some_off = [d for d in at_lines if d['bands_elsewhere']]
    return dict(
        reference_printer_lines=len(rp), at_index=len(at), one_off=len(off), missed=len(missed),
        at_index_all_bands_at_it=len(at) - len(some_off), at_index_some_bands_elsewhere=len(some_off),
        at_index_bands_elsewhere=sum(len(d['bands_elsewhere']) for d in some_off),
        at_index_reported_wandering=sum(1 for d in at_lines if d['wandering']),
        at_index_no_identity=sum(1 for d in at_lines if d['identity'] is None),
        at_index_mixed=sum(1 for d in at_lines if d['mixed']),
        at_index_refused_by_position=refused,
        reference_joints=len(rj), joints_found=len(jf), joints_missed=len(jm),
        joints_found_by_index_range_rule=len(index_range_rule(ref, var, axis, ref_filter)) if rj else 0,
        joints_found_reported_at_one_index=sum(1 for _, i in jf if not vl[i]['wandering']),
        joints_detail=joints_detail,
        false=len(false), false_wandering=sum(1 for i in false if vl[i]['wandering']),
        false_duplicate=sum(1 for i in false if false_kind(i) == 'duplicate'),
        false_at_no_reference_line=sum(1 for i in false if false_kind(i) == 'none'),
        false_at_unmatched_reference_line=sum(1 for i in false if false_kind(i) == 'unmatched_reference_line'),
        variant_lines=len(vl),
        missed_indices=[l['index'] for l in missed],
        one_off_pairs=[[l['index'], vl[i]['index']] for l, i in off],
        joints_missed_indices=[l['index'] for l in jm],
        false_lines=[[vl[i]['index'], vl[i]['index_range'], bool(vl[i]['wandering']), vl[i]['bands_found'],
                      false_kind(i), key_name(ids[i]['identity'])] for i in false],
        at_index_lines_with_bands_elsewhere=[[d['index'], d['wandering'], d['bands_elsewhere']] for d in some_off],
        offset_at_index_points=spread(d_at), offset_at_index_per_line_median=spread(np.array(per_line_at)),
        offset_one_off_points=spread(d_off), offset_joints_points=spread(d_j),
        bands_found_at_index=spread(np.array([vl[i]['bands_found'] for _, i in at], float)),
        at_lines=at_lines)


def noise(L: dict, axis: str) -> dict[str, object]:
    A = L[axis]
    fr = [l['fit_rms_px'] for l in A['lines']]
    return dict(gap_noise_sd_px=round(float(A['gap_noise_sd_px']), 4),
                fit_rms_px_median=round(float(np.median(fr)), 4) if fr else None,
                w_px_per_dot=round(float(A['w_px_per_dot']), 5),
                step_px_median=round(float(A['step_px_median']), 4),
                count=int(A['count']), count_wandering=int(A.get('count_wandering', 0)))


# ------------------------------------------------------------------ bands
def band_arrays(cache: dict, axis: str) -> tuple[np.ndarray, list[list[int]], float, int]:
    """The axis's per-band centres (usable ones finite, the rest NaN) and each band's own thinned
    cells, the gap noise and the bands with data, by v1's per-band decoding (v2.band_thins)."""
    v2 = inputs.v2(); v2.set_dpi(2400)
    P, ok = (cache['Py'], cache['oky']) if axis == 'rows' else (cache['Px'], cache['okx'])
    A = cache['A']
    assert (A[0, 0] > 0 if axis == 'rows' else A[1, 1] > 0), 'flipped axis: not handled here'
    Pm = np.where(ok, P, np.nan)
    thins, _, sig, nbd = v2.band_thins(Pm)
    return Pm, thins, float(sig), int(nbd)


def has_data(Pm: np.ndarray) -> np.ndarray:
    """[bands, N] bool: q - 1, q and q + 1 finite."""
    f = np.isfinite(Pm)
    d = np.zeros_like(f)
    d[:, 1:-1] = f[:, :-2] & f[:, 1:-1] & f[:, 2:]
    return d


def thin_matrix(thins: list[list[int]], shape: tuple[int, int]) -> np.ndarray:
    T = np.zeros(shape, bool)
    for b, t in enumerate(thins):
        T[b, t] = True
    return T


def exclusion(ref: dict, axis: str, N: int) -> np.ndarray:
    """[N] bool: cells within 1 of a reference printer line or inside a joint's range widened by 1."""
    rp, rj = printer_and_joints(ref, axis)
    ex = np.zeros(N, bool)
    for l in rp:
        ex[max(l['index'] - 1, 0):l['index'] + 2] = True
    for l in rj:
        ex[max(l['index_range'][0] - 1, 0):l['index_range'][1] + 2] = True
    return ex


def one_band(ref: dict, Pm: np.ndarray, Tm: np.ndarray, axis: str, bands: list[int] | None = None) -> dict:
    """The one-band rates of the module doc, over all bands or the given ones."""
    nb, N = Pm.shape
    D = has_data(Pm)
    bsel = np.zeros(nb, bool); bsel[list(range(nb)) if bands is None else bands] = True
    rp, rj = printer_and_joints(ref, axis)
    out = dict(pairs=0, at_index=0, one_off=0, not_found=0)
    for l in rp:
        q = l['index']
        for b in np.where(bsel & D[:, q])[0]:
            out['pairs'] += 1
            if Tm[b, q]:
                out['at_index'] += 1
            elif Tm[b, q - 1] or (q + 1 < N and Tm[b, q + 1]):
                out['one_off'] += 1
            else:
                out['not_found'] += 1
    j = dict(pairs=0, at_index=0, one_off=0, not_found=0)
    for l in rj:
        for b, _, _, q, _ in l['index_by_band']:
            if bsel[b] and D[b, q]:
                j['pairs'] += 1
                if Tm[b, q]:
                    j['at_index'] += 1
                elif Tm[b, q - 1] or (q + 1 < N and Tm[b, q + 1]):
                    j['one_off'] += 1
                else:
                    j['not_found'] += 1
    ex = exclusion(ref, axis, N)
    exam = D & ~ex[None, :] & bsel[:, None]
    fa = dict(cells_examined=int(exam.sum()), false=int((exam & Tm).sum()))
    def rates(d: dict, n: str) -> dict:
        tot = d[n]
        return dict(d, **{k + '_rate': (round(d[k] / tot, 4) if tot else None) for k in d if k != n})
    return dict(printer=rates(out, 'pairs'), joints=rates(j, 'pairs'),
                false_per_cell=dict(fa, rate=round(fa['false'] / fa['cells_examined'], 5) if fa['cells_examined'] else None),
                bands_with_data_per_printer_line=spread(np.array([int((bsel & D[:, l['index']]).sum()) for l in rp], float)))


def pass_path(at_lines: list[dict], Tm: np.ndarray, nbands_data: int) -> dict[str, object]:
    """The path of each line found at index (module doc): pass 2 where fewer than half of the axis's
    bands with data have a thinned cell at its index."""
    thr = 0.5 * nbands_data
    p2 = [[d['index'], int(Tm[:, d['index']].sum())] for d in at_lines if Tm[:, d['index']].sum() < thr]
    return dict(pass1_threshold_bands=thr, found_at_index=len(at_lines), through_pass2=len(p2),
                through_pass2_lines=p2)


# ------------------------------------------------------------------ tile columns 10 to 12
def yellow_columns(ref: dict, var: dict, band: dict[str, dict]) -> dict:
    """The owner's question on tile columns 10 to 12 (cell columns 640..831).  band[axis]: the
    axis's Pm, Tm and nbd."""
    lo, hi = CELL_COLS_640_831
    in_cols = lambda l: (l['index_range'][1] >= lo and l['index_range'][0] < hi)
    cols = match(ref, var, 'cols', in_cols)
    Tc, nbd_c = band['cols']['Tm'], band['cols']['nbd']
    cols['path'] = pass_path(cols['at_lines'], Tc, nbd_c)
    # every reference column line there: how the finder holds it
    cols['lines'] = [dict(d, thinned_at_index_bands=int(Tc[:, d['index']].sum()),
                          path='pass 1' if Tc[:, d['index']].sum() >= 0.5 * nbd_c else 'pass 2')
                     for d in cols['at_lines']]
    Pm_rows, Tm_rows = band['rows']['Pm'], band['rows']['Tm']
    rp, _ = printer_and_joints(ref, 'rows')
    D = has_data(Pm_rows)
    per_band = {}
    for b in YELLOW_TILE_COLS:
        c = dict(no_data=0, at_index=0, one_off=0, not_found=0)
        for l in rp:
            q = l['index']
            if not D[b, q]:
                c['no_data'] += 1
            elif Tm_rows[b, q]:
                c['at_index'] += 1
            elif Tm_rows[b, q - 1] or Tm_rows[b, q + 1]:
                c['one_off'] += 1
            else:
                c['not_found'] += 1
        per_band[str(b)] = c
    # the three bands together under the vote (at least half of these bands with data; a
    # stand-in: the finder itself calls nothing from three bands, keep_min is 8)
    called = dict(called_at_index=0, called_one_off_only=0, not_called=0, no_band_with_data=0)
    for l in rp:
        q = l['index']
        bs = [b for b in YELLOW_TILE_COLS if D[b, q]]
        if not bs:
            called['no_band_with_data'] += 1; continue
        need = 0.5 * len(bs)
        at = sum(int(Tm_rows[b, q]) for b in bs)
        nbr = max(sum(int(Tm_rows[b, q - 1]) for b in bs), sum(int(Tm_rows[b, q + 1]) for b in bs))
        if at >= need:
            called['called_at_index'] += 1
        elif nbr >= need:
            called['called_one_off_only'] += 1
        else:
            called['not_called'] += 1
    # what the finder's final row lines hold in those bands (index_by_band of the line at the index)
    vl = var['rows']['lines']
    by_index: dict[int, list[dict]] = {}
    for v in vl:
        by_index.setdefault(v['index'], []).append(v)
    final = {}
    for b in YELLOW_TILE_COLS:
        f = dict(found_by_band_at_index=0, filled_at_index=0, other_index=0, not_covered=0)
        for l in rp:
            q = l['index']
            ent = None
            for v in by_index.get(q, []):
                for e in v['index_by_band']:
                    if e[0] == b:
                        ent = e
            if ent is None:
                f['not_covered'] += 1
            elif ent[3] != q:
                f['other_index'] += 1
            elif ent[4]:
                f['found_by_band_at_index'] += 1
            else:
                f['filled_at_index'] += 1
        final[str(b)] = f
    ex = exclusion(ref, 'rows', Pm_rows.shape[1])
    fa = {str(b): dict(cells_examined=int((D[b] & ~ex).sum()), false=int((D[b] & ~ex & Tm_rows[b]).sum()))
          for b in YELLOW_TILE_COLS}
    cols.pop('at_lines')
    return dict(cols=cols, rows_per_band=per_band, rows_three_bands_called=called,
                rows_final_lines_in_band=final, rows_false_per_band=fa,
                reference_row_lines=len(rp))


# ------------------------------------------------------------------ v2
def x_of(ref: dict, cell_col: float) -> float:
    """Scan x (px) of a cell-column edge at the field's middle row, by the reference's page affine."""
    A = np.array(ref['page_affine_cells_to_px'], float)
    return float(A[1, 0] * ref['field_cells_yx'][0] / 2 + A[1, 1] * cell_col + A[1, 2])


def v2_joints(L: dict) -> list[dict]:
    return list((L.get('joints') or {}).get('lines', []))


def score_v2_joints(ref2: dict, var2: dict) -> dict:
    rj = v2_joints(ref2); vj = v2_joints(var2)
    used: set[int] = set(); found = []; missed = []
    for j in rj:
        c = [(abs(v['x_px'] - j['x_px']), i) for i, v in enumerate(vj) if i not in used
             and abs(v['x_px'] - j['x_px']) <= JOINT_MATCH_PX]
        if c:
            d, i = min(c); used.add(i); found.append((j, vj[i]))
        else:
            missed.append(j)
    false = [v for i, v in enumerate(vj) if i not in used]
    dx = np.array([v['x_px'] - j['x_px'] for j, v in found])
    dl = np.array([v['loss_px'] - j['loss_px'] for j, v in found])
    return dict(reference_joints=len(rj), found=len(found), missed=len(missed), false=len(false),
                missed_x_px=[j['x_px'] for j in missed], false_x_px=[v['x_px'] for v in false],
                x_offset=spread(dx), loss_offset=spread(dl),
                loss_px=[round(v['loss_px'], 3) for v in vj])


# ------------------------------------------------------------------ main
def main(args: argparse.Namespace) -> None:
    t0 = time.time()
    check = load(inputs.OUT / 'check.json')
    ref = load(inputs.REFERENCE)
    vdir = inputs.OUT / 'variants'
    names = [n for n in truth.VARIANTS if (vdir / n / 'lines.v1.json').exists()]
    if getattr(args, 'only', None):
        names = [n for n in names if n in args.only]
    res: dict[str, object] = dict(seed=args.seed, draws=args.draws, ks=list(kbands.KS),
                                  rng='numpy default_rng(SeedSequence([seed, crc32(variant name), axis: 0 rows, 1 cols])), '
                                      'one generator a variant and axis',
                                  position=dict(point_tol_px=position.POINT_TOL_PX, local_cells=position.LOCAL_CELLS,
                                                local_min_lines=position.LOCAL_MIN_LINES,
                                                identity_min_points=position.IDENTITY_MIN_POINTS,
                                                cover_du_px=COVER_DU_PX),
                                  check=check,
                                  reference=dict(path=str(inputs.REFERENCE),
                                                 rows=noise(ref, 'rows'), cols=noise(ref, 'cols'),
                                                 printer_lines={a: len(printer_and_joints(ref, a)[0]) for a in AXES},
                                                 joints={a: len(printer_and_joints(ref, a)[1]) for a in AXES},
                                                 cols_640_831=[l['index'] for l in ref['cols']['lines']
                                                               if l['index_range'][1] >= 640 and l['index_range'][0] < 832],
                                                 runtime_s=ref.get('runtime_s')),
                                  variants={})
    ref2 = load(vdir / 'V0' / 'lines.v2.json') if (vdir / 'V0' / 'lines.v2.json').exists() else None
    for n in names:
        d = vdir / n
        L = load(d / 'lines.v1.json')
        side = load(d / 'variant.json')
        z = np.load(d / 'tiles.npz', allow_pickle=False)
        cache = {k: z[k] for k in ('Py', 'Qy', 'oky', 'Px', 'Qx', 'okx', 'A')}
        meta = json.loads(str(z['meta']))
        V: dict[str, object] = dict(variant=side, poor_tiles=len(meta['poor']), failed_tiles=len(meta['failed']))
        band: dict[str, dict] = {}
        for ai, axis in enumerate(AXES):
            Pm, thins, sig, nbd = band_arrays(cache, axis)
            Tm = thin_matrix(thins, Pm.shape)
            band[axis] = dict(Pm=Pm, Tm=Tm, nbd=nbd)
            m_ = match(ref, L, axis)
            D_ = has_data(Pm)
            # each missed line's own bands: with data, a thinned cell at the index, one off; and the
            # finder's pass-1 threshold, half of the axis's bands with data (not of the line's)
            m_['missed_detail'] = [dict(index=q, bands_with_data=int(D_[:, q].sum()), at_index=int((D_[:, q] & Tm[:, q]).sum()),
                                        one_off=int((D_[:, q] & ~Tm[:, q] & (Tm[:, q - 1] | Tm[:, min(q + 1, Pm.shape[1] - 1)])).sum()))
                                   for q in m_['missed_indices']]
            m_['finder_pass1_threshold_bands'] = 0.5 * nbd
            m_['path'] = pass_path(m_['at_lines'], Tm, nbd)
            m_.pop('at_lines')
            rp_, rj_ = printer_and_joints(ref, axis)
            V[axis] = dict(
                score=m_, noise=noise(L, axis),
                band_decoding=dict(gap_noise_sd_px=round(sig, 4),
                                   equals_list_gap_noise=bool(abs(sig - L[axis]['gap_noise_sd_px']) < 1e-12),
                                   bands=int(Pm.shape[0]), bands_with_data_finder=nbd,
                                   cells_with_data_share=round(float(has_data(Pm).mean()), 4)),
                one_band=one_band(ref, Pm, Tm, axis),
                finder_call_check=kbands.validate(rp_, L[axis]['lines'], thins, D_, nbd),
                k_bands=kbands.k_bands(rp_, rj_, D_, Tm, thins, nbd, exclusion(ref, axis, Pm.shape[1]),
                                       kbands.generator(args.seed, n, ai), args.draws))
            print(f'score: {n} {axis} ({time.time() - t0:.0f} s)', flush=True)
        V['yellow_columns_10_12'] = yellow_columns(ref, L, band)
        if n == 'V0':
            same = {}
            for axis in AXES:
                a, b = ref[axis], L[axis]
                same[axis] = dict(block_identical=a == b,
                                  lines_identical=sum(1 for x, y in zip(a['lines'], b['lines']) if x == y),
                                  lines=len(a['lines']), lines_in_v0=len(b['lines']),
                                  keys_differing=sorted(k for k in a if a.get(k) != b.get(k)))
            same['tiles_table_identical'] = ref['tiles'] == L['tiles']
            same['poor_tiles_identical'] = ref['poor_tiles'] == L['poor_tiles']
            same['page_affine_identical'] = ref['page_affine_cells_to_px'] == L['page_affine_cells_to_px']
            same['top_keys_differing'] = sorted(k for k in set(ref) | set(L) if ref.get(k) != L.get(k))
            same['scan_gt_as_written'] = dict(reference=[ref['scan'], ref['gt']], v0=[L['scan'], L['gt']])
            V['reproduction'] = same
        if (d / 'lines.v2.json').exists():
            L2 = load(d / 'lines.v2.json')
            lo, hi = CELL_COLS_640_831
            w = dict(rows=match(ref, L2, 'rows'), cols=match(ref, L2, 'cols'),
                     cols_640_831=match(ref, L2, 'cols', lambda l: l['index_range'][1] >= lo and l['index_range'][0] < hi))
            for k_ in ('rows', 'cols', 'cols_640_831'):
                w[k_].pop('at_lines')
            V['v2'] = dict(w,
                           # the joints whose scan x lies within cell columns 640..831 at the page's middle row
                           joints_in_cols_640_831=[dict(x_px=j['x_px'], loss_px=j['loss_px'], bands=j['bands'])
                                                   for j in v2_joints(L2) if x_of(ref, lo) <= j['x_px'] <= x_of(ref, hi)],
                           noise={a: noise(L2, a) for a in AXES},
                           joints=score_v2_joints(ref2, L2) if ref2 is not None else None,
                           joints_count=len(v2_joints(L2)),
                           expected_check={a: {k: L2[a]['expected_check'][k] for k in ('found', 'matched', 'missing', 'extra')}
                                           for a in AXES})
        res['variants'][n] = V
        print(f'score: {n} done ({time.time() - t0:.0f} s)', flush=True)
    if ref2 is not None:
        # the full-truth v2 joints against the reference's (v1's) wandering lines, by scan x
        _, rj = printer_and_joints(ref, 'cols')
        pairs = []
        for j in v2_joints(ref2):
            xs = [(abs(float(np.median([p[1] for p in l['points']])) - j['x_px']), l['index'], l['index_range']) for l in rj]
            d_, idx, rg = min(xs) if xs else (None, None, None)
            pairs.append(dict(v2_x_px=j['x_px'], v2_loss_px=j['loss_px'], nearest_v1_wandering_index=idx,
                              v1_index_range=rg, v1_median_x_minus_v2_x_px=round(d_, 2) if d_ is not None else None))
        res['v2_reference_joints_against_v1_wandering'] = pairs
    certified = np.load(inputs.OUT / 'certified_mask.npy')
    res['certified_per_tile_column'] = {p: certified[k].sum(0).tolist() for k, p in enumerate(truth.PLANES)}
    res['certified_per_tile_row'] = {p: certified[k].sum(1).tolist() for k, p in enumerate(truth.PLANES)}
    res['cols_640_831_px'] = [round(x_of(ref, CELL_COLS_640_831[0]), 1), round(x_of(ref, CELL_COLS_640_831[1]), 1)]
    res['runtime_s'] = round(time.time() - t0, 1)
    out = pathlib.Path(getattr(args, 'out', None) or inputs.OUT / 'results.json')
    out.write_text(json.dumps(res, indent=1))
    print(f'score: wrote {out} ({time.time() - t0:.0f} s)', flush=True)
