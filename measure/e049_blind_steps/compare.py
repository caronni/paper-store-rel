"""The comparison of measure/e049_blind_steps (README, "The comparison"): a blind line list
against the lab's, and a blind TIFF against the lab's repaired twin.

Run from the project root (PYTHONPATH=src:.):

    env/bin/python measure/e049_blind_steps/compare.py \
        --blind-lines BLIND.lines.json --lab-lines LAB.lines.json \
        [--blind-tiff BLIND.tiff --lab-tiff LAB-twin.tiff] [--scan SCAN.tiff] \
        --out OUT.compare.json [--rows-sample 64] [--crop y0,x0,h,w] \
        [--lab-warp auto|v1|v2] [--blind-warp v2|v1] [--lab-joints-ref X1,X2,...]

    env/bin/python measure/e049_blind_steps/compare.py --self \
        --lab-lines LAB.lines.json --lab-tiff LAB-twin.tiff --out OUT.self.json [--crop y0,x0,h,w]

    env/bin/python measure/e049_blind_steps/compare.py --make-fixture LAB_V1.lines.json --out FIXTURE.lines.json

Part 1, lines (always).  Per axis, every lab line (v1 list: rows and cols lines, the cols lines with
wandering = true being the scanner joints; v2 list: rows and cols printer lines plus joints.lines)
and every blind line (rows and cols lines with their cls, joints.lines as class joint) is evaluated
at the same sample coordinates along it, every 512 px of the perpendicular axis within the scan,
by the lab's rule (Lines.evaluate: linear between points, straight beyond the ends with the
fitted slope); a joint given by x_px is a vertical line.  Lab and blind lines are paired greedily,
nearest first, by the median absolute difference of their positions over the samples; a pair is
valid when that median is below half the median spacing of the lab's printer lines on that axis
and the lab line is the blind line's nearest among the lab lines of its family (printer / joint),
so that a blind line past the midpoint toward the next lab line is never paired with the first.
Reported: found, missed (lab unpaired), false (blind unpaired), per pair the error blind minus lab
at every sample (median, MAD, min, max in px, in lab cells = px / (2 w_px_per_dot), in blind
device cells when the blind list has a pitch), the steps, the class confusion (blind cls against
the lab's family printer / joint), the misclassified lines, and the joints apart (x against x,
the lattice of each by least squares over the index k, the loss pairs).
'found' counts a blind line paired within that tolerance (pair_threshold_px, half the lab's
printer spacing; pair_threshold_cells = the same in lab cells p = 2 w_px_per_dot), whatever its
class.  The error of a pair is taken at the samples inside both polylines; when there is none
(error_domain_fallback, counted per axis in error_domain_fallback_pairs) at all its samples.
The error statistics (error_px_all_pairs, error_lab_cells_all_pairs, error_blind_cells_all_pairs,
pair_median_error_px) are given over all pairs and per confusion cell under by_class (drop|printer,
joint|joint, drop|joint, joint|printer, and any other cell present).  The axis constant
(axis_constant_px) is the median over the drop|printer pairs of their median error, the constant
by which the two lists' position conventions differ on the axis; per pair off_constant_px = its
median less the constant; per axis over the drop|printer pairs the pairs and the samples (of
each pair's error domain) off the constant by more than p / 4 and p / 2, and found_at_place, the
drop|printer pairs within p / 4 of the constant.  Joints: found_at_place = pairs with |dx| <= p / 2
(p the lab cell on cols); lab_lattice and blind_lattice are both fitted on the lab's k base (x0 the
lab's first joint, s0 the median spacing of the lab's joints), so blind_lattice is not blind;
blind_lattice_own is the blind joints' lattice on their own base (x0 the first blind joint, s0 the
median spacing between consecutive blind joints).  --lab-joints-ref: a list of reference joint x
(px), with which the blind joints are paired the same way (lines.joints_vs_ref: the list, dx,
found / missed / false, found_at_place).

Part 2, pixels (when a crop is given or both TIFFs are given).  For the output rows of the sample
(every --rows-sample rows of the blind output, or every row of --crop) and the common width, the
lab's Lines and apply_maps give each side's source map (Ys, Xs); the inserted-px flags follow the
rule shared with repair.py (an inserted row of pass 1, an inserted column of pass 2, or both; the
row flag of a px is that of its pass-1 px at the source column Xs).  Counted: px whose source is
the same, off by exactly 1 (in y only, in x only, in both), by 2, by more; the type table
(none / row / col / both) blind against lab; the mean absolute difference of the two TIFFs' values
over px with the same source and inserted in neither (expected 0), over px inserted in both, in
the blind output only, in the lab's only; per paired line the offset of the blind insertion start
against the lab's in output px (start_offset_px), the difference of the px the two sides inserted
before the line there (cumulative_width_diff_px, blind minus lab) and the offset less that
difference (offset_minus_cumulative_px, the line's position difference alone), each with its
median over the lines per axis; and the output px with the same source that both sides inserted
(same_source_and_inserted_both, with its mean |diff|) or one side only (same_source_inserted_one).
When the scan is at hand (--scan or the lab list's 'scan'), each
TIFF is also checked against the rendering of its own list: the lab twin against the copy rule
(the lab's whole-px source map), the blind TIFF against both the copy and the interpolation rule.
Each TIFF's sidecar is checked against the warp it is compared under (full_output_hw, crop_hw
against the shape, the list by sha256 or by content); without --crop a sidecar's crop is taken at
every row.  TIFFs and the scan are read by the lab's Img (pread), never mapped.

The interpolation rule (shared with repair.py): pass 1 (rows), with Ty = the lab's
row_thresholds (sorted per scan column; Ry the cumulative widths), an output row Y at scan
column X is inserted when Ty[m, X] <= Y < Ty[m, X] + (Ry[m+1] - Ry[m]) for the last m with
Ty[m, X] <= Y; i = Y - ceil(Ty[m, X]) + 1, before = ceil(Ty[m, X]) - Ry[m] - 1, after = before + 1
(the scan rows either side of the line; ceil(Ty) - Ry[m] = ceil(r)), value
rint(((w + 1 - i) before + i after) / (w + 1)) per channel; pass 2 (columns) the same on the
pass-1 image with the lab's col_thresholds (th, cum).  Rows and columns clipped to the scan.

The warp of each side is the lab's: version 2 (reinsert_lines_v2.py, lines ordered per output row
before the cumulative insertion) or version 1 (reinsert_lines.py, which made the twin of 2400-p7
from lines-p7.json and orders after adding; the two differ where column lines cross).  --lab-warp
auto takes v1 for a list without a 'joints' key, v2 otherwise; the blind side is v2 (repair.py's
warp) unless --blind-warp says otherwise; --self uses the lab side's warp on both sides.
The lab's tools are imported read-only from experiments/049-stage5-cmy8-dropped-lines/reinsert/.
"""
import argparse, copy, hashlib, importlib.util, json, math, os, pathlib, resource, sys, time
import numpy as np
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[2]
LAB_DIR = REPO / 'experiments' / '049-stage5-cmy8-dropped-lines' / 'reinsert'
LAB_FILES = {'v1': 'reinsert_lines.py', 'v2': 'reinsert_lines_v2.py'}
SAMPLE_STEP = 512          # px along a line between position samples (part 1)
_MODS = {}


def lab(version):
    """The lab's tool, imported read-only from its file."""
    if version not in _MODS:
        p = LAB_DIR / LAB_FILES[version]
        spec = importlib.util.spec_from_file_location(f'e049_reinsert_{version}', p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _MODS[version] = m
    return _MODS[version]


def evaluate(pts, u):
    return lab('v2').Lines.evaluate(pts, u)


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        o = float(o)
    if isinstance(o, float) and not math.isfinite(o):
        return None
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def stats(v):
    v = np.asarray(v, np.float64)
    v = v[np.isfinite(v)]
    if not len(v):
        return {'n': 0, 'median': None, 'mad': None, 'min': None, 'max': None, 'mean': None}
    md = float(np.median(v))
    return {'n': int(len(v)), 'median': md, 'mad': float(np.median(np.abs(v - md))),
            'min': float(v.min()), 'max': float(v.max()), 'mean': float(v.mean())}


def resolve(p):
    p = pathlib.Path(p)
    return p if p.is_absolute() else REPO / p


# ------------------------------------------------------------------ part 1: the lines
def is_v1(L):
    return 'joints' not in L


def read_lines(L, role):
    """Every line of a list as a record: axis, kind (poly / vertical), cls (drop / joint / other;
    the lab's printer lines are 'drop'), the position data, step, loss, width.  A v1 list (no
    'joints' key): cols lines with wandering = true are joints.  A 'cls' key wins."""
    v1 = is_v1(L)
    recs = {'rows': [], 'cols': []}
    skipped = []
    for ax in ('rows', 'cols'):
        for k, l in enumerate(L[ax]['lines']):
            pts = np.array(l.get('points', []), np.float64).reshape(-1, 2)
            if not len(pts):
                skipped.append({'axis': ax, 'json_idx': k})
                continue
            if 'cls' in l:
                cls = l['cls']
            elif v1 and ax == 'cols' and l.get('wandering'):
                cls = 'joint'
            else:
                cls = 'drop'
            recs[ax].append({'axis': ax, 'src': ax, 'json_idx': k, 'id': l.get('id', f'{ax}[{k}]'),
                             'index': l.get('index'), 'kind': 'poly', 'pts': pts, 'cls': cls,
                             'step_px': l.get('step_px'), 'loss_px': l.get('loss_px'),
                             'width_px': l.get('width_px')})
    for k, j in enumerate(L.get('joints', {}).get('lines', [])):
        recs['cols'].append({'axis': 'cols', 'src': 'joints', 'json_idx': k, 'id': j.get('id', f'joints[{k}]'),
                             'index': j.get('k'), 'kind': 'vertical', 'x': float(j['x_px']), 'cls': 'joint',
                             'step_px': j.get('step_px', j.get('loss_px')), 'loss_px': j.get('loss_px'),
                             'width_px': j.get('width_px')})
    return recs, skipped


def sample_coords(L):
    H, W = L['scan_shape_hw']
    return {'rows': np.arange(0, W, SAMPLE_STEP, dtype=np.float64),
            'cols': np.arange(0, H, SAMPLE_STEP, dtype=np.float64)}


def positions(recs, u):
    if not recs:
        return np.zeros((0, len(u)))
    out = np.empty((len(recs), len(u)))
    for i, r in enumerate(recs):
        out[i] = np.full(len(u), r['x']) if r['kind'] == 'vertical' else evaluate(r['pts'], u)
    return out


def rec_x(r):
    """A column line's representative x: x_px, or the median x of its points ([y, x])."""
    return r['x'] if r['kind'] == 'vertical' else float(np.median(r['pts'][:, 1]))


def lab_family(cls):
    return 'printer' if cls == 'drop' else cls


def greedy_pairs(cost, thr, fam=None):
    """Pairs (i, j) nearest first, each index once, cost < thr, and lab line i the nearest to blind
    line j among the lab lines of i's family (fam[i]; one family when None): a blind line that has
    crossed the midpoint toward the next lab line of the family is never paired with the first.
    Within a family this is the local half gap on the blind line's side; across families it is
    not applied, because a joint can lie 1.4 px from a printer line (2400-p3)."""
    if cost.size == 0:
        return []
    fam = np.zeros(cost.shape[0], int) if fam is None else np.asarray(fam)
    near = np.zeros(cost.shape, bool)
    for f in np.unique(fam):
        rows = np.where(fam == f)[0]
        best = rows[np.argmin(cost[rows], axis=0)]
        near[best, np.arange(cost.shape[1])] = True
    ii, jj = np.where((cost < thr) & near)
    o = np.argsort(cost[ii, jj], kind='stable')
    ui, uj, out = set(), set(), []
    for t in o:
        i, j = int(ii[t]), int(jj[t])
        if i in ui or j in uj:
            continue
        ui.add(i); uj.add(j); out.append((i, j))
    return out


def blind_pitch(B, ax):
    """The blind list's device pitch (the full cell) on an axis, with the key it came from."""
    P = B.get('pitch')
    if P is None or ax not in P:
        return None, None
    p = P[ax]
    if isinstance(p, (int, float)):
        return float(p), f'pitch.{ax}'
    for key in ('pitch', 'pitch_px', 'device_pitch_px', 'px', 'cell_px'):
        if key in p and isinstance(p[key], (int, float)):
            return float(p[key]), f'pitch.{ax}.{key}'
    if 'w_px_per_dot' in p:
        return 2.0 * float(p['w_px_per_dot']), f'2 * pitch.{ax}.w_px_per_dot'
    return None, None


def lattice(xs, x0, s0):
    """x = offset + spacing k by least squares, k = rint((x - x0) / s0)."""
    xs = np.sort(np.asarray(xs, np.float64))
    if len(xs) < 2:
        return {'count': int(len(xs)), 'x_px': xs.tolist()}
    k = np.rint((xs - x0) / s0).astype(int)
    A = np.c_[np.ones(len(xs)), k]
    (off, sp), *_ = np.linalg.lstsq(A, xs, rcond=None)
    res = xs - (off + sp * k)
    return {'count': int(len(xs)), 'k': k.tolist(), 'x_px': xs.tolist(), 'spacing_px': float(sp),
            'offset_px': float(off), 'rms_px': float(np.sqrt(np.mean(res ** 2))),
            'max_abs_px': float(np.abs(res).max()), 'k_base_x0_px': float(x0), 'k_base_s0_px': float(s0)}


CLASSES = ('drop|printer', 'joint|joint', 'drop|joint', 'joint|printer')   # blind cls | lab family
AT_PLACE_CLASS = 'drop|printer'


def error_stats(e, pair_medians, w_lab, pb_px):
    """The error statistics of a set of pairs: the samples e (px) in px, in lab cells (2 w_lab) and
    in blind device cells (pb_px, when the blind list has a pitch), and the per-pair medians."""
    e = np.asarray(e, np.float64)
    return {'error_px_all_pairs': stats(e), 'error_lab_cells_all_pairs': stats(e / (2 * w_lab)),
            'error_blind_cells_all_pairs': stats(e / pb_px) if pb_px else None,
            'pair_median_error_px': stats(pair_medians)}


def axis_constant(plist, e_samples, w_lab):
    """The axis constant: the median over the drop|printer pairs of their median error (px); every
    pair's off_constant_px (its median less the constant, set on the pair records); over the
    drop|printer pairs the counts of pairs and of samples (the error domain of each pair) off the
    constant by more than a quarter and a half of the lab cell p = 2 w_lab; found_at_place, the
    drop|printer pairs within p / 4 of the constant."""
    p = 2 * w_lab
    dp = [q for q in plist if q['class'] == AT_PLACE_CLASS and q['error_px']['median'] is not None]
    c = float(np.median([q['error_px']['median'] for q in dp])) if dp else None
    for q in plist:
        q['off_constant_px'] = (q['error_px']['median'] - c) if (c is not None and q['error_px']['median']
                                                                  is not None) else None
    off = np.array([q['off_constant_px'] for q in dp], np.float64)
    es = np.concatenate(e_samples) if e_samples else np.zeros(0)
    ds = np.abs(es - c) if c is not None else np.zeros(0)
    return {'axis_constant_px': c, 'axis_constant_class': AT_PLACE_CLASS, 'axis_constant_pairs': len(dp),
            'found_at_place': int((np.abs(off) <= p / 4).sum()),
            'found_at_place_rule': f'{AT_PLACE_CLASS} pairs with |off_constant_px| <= lab cell / 4',
            'off_constant_pairs_gt_quarter_cell': int((np.abs(off) > p / 4).sum()),
            'off_constant_pairs_gt_half_cell': int((np.abs(off) > p / 2).sum()),
            'off_constant_samples': int(len(ds)),
            'off_constant_samples_gt_quarter_cell': int((ds > p / 4).sum()),
            'off_constant_samples_gt_half_cell': int((ds > p / 2).sum())}


def pair_joints(bx, rx, thr, cell):
    """Blind joints x (bx) paired with reference x (rx) by greedy_pairs on |dx| below thr: found,
    missed, false, found_at_place (|dx| <= cell / 2), the pairs (indices into bx and rx) and dx."""
    bx, rx = np.asarray(bx, np.float64), np.asarray(rx, np.float64)
    jp = greedy_pairs(np.abs(bx[None, :] - rx[:, None]) if len(rx) and len(bx) else np.zeros((len(rx), len(bx))), thr)
    dx = [float(bx[j] - rx[i]) for i, j in sorted(jp)]
    return jp, {'found': len(jp), 'missed': int(len(rx)) - len(jp), 'false': int(len(bx)) - len(jp),
                'found_at_place': sum(1 for d in dx if abs(d) <= cell / 2),
                'found_at_place_rule': 'pairs with |dx_px| <= lab cell / 2', 'dx_px': stats(dx)}


def compare_lines(B, Lb, joints_ref=None):
    """Part 1: the blind list B against the lab's list Lb."""
    out = {'lab_format': 'v1' if is_v1(Lb) else 'v2', 'sample_step_px': SAMPLE_STEP}
    if list(B['scan_shape_hw']) != list(Lb['scan_shape_hw']):
        out['scan_shape_mismatch'] = [B['scan_shape_hw'], Lb['scan_shape_hw']]
    U = sample_coords(Lb)
    labr, lab_skip = read_lines(Lb, 'lab')
    blr, bl_skip = read_lines(B, 'blind')
    blr_all = {ax: list(v) for ax, v in blr.items()}          # as the warp (Lines) numbers them
    out['skipped_no_points'] = {'lab': lab_skip, 'blind': bl_skip}
    # a blind cols line of class joint that is also in joints.lines would be inserted twice by Lines;
    # one that is not in joints.lines is inserted by Lines as a printer line (Rx widths)
    pbx, _ = blind_pitch(B, 'cols')
    dup_tol = 0.25 * (pbx if pbx else 2 * float(B['cols']['w_px_per_dot']))
    out['blind_dedupe_tolerance_px'] = dup_tol
    dup, as_printer = [], []
    jx = [r['x'] for r in blr['cols'] if r['src'] == 'joints']
    keep = []
    for r in blr['cols']:
        if r['src'] == 'cols' and r['cls'] == 'joint':
            if jx and min(abs(rec_x(r) - x) for x in jx) < dup_tol:
                dup.append({'json_idx': r['json_idx'], 'x': rec_x(r)})
                continue
            as_printer.append({'json_idx': r['json_idx'], 'x': rec_x(r)})
        keep.append(r)
    blr['cols'] = keep
    out['blind_cols_joint_lines_also_in_joints'] = dup
    out['blind_cols_joint_lines_inserted_as_printer'] = as_printer
    if dup and not is_v1(B):
        print(f'WARNING: {len(dup)} blind cols lines of class joint are also in joints.lines: the warp inserts '
              f'them twice; counted once here', file=sys.stderr)
    if as_printer and not is_v1(B):
        print(f'WARNING: {len(as_printer)} blind cols lines of class joint have no entry in joints.lines: the '
              f'warp inserts them as printer lines (Rx widths); counted as joints here', file=sys.stderr)
    out['blind_unclassified'] = (sum(len(v) for v in B['unclassified'].values()) if isinstance(B.get('unclassified'), dict)
                                 else len(B.get('unclassified', []) or []))
    out['axes'] = {}
    pairs_all = {}
    for ax in ('rows', 'cols'):
        u = U[ax]
        PL, PB = positions(labr[ax], u), positions(blr[ax], u)
        w_lab = float(Lb[ax]['w_px_per_dot'])
        pb_px, pb_key = blind_pitch(B, ax)
        printer = [i for i, r in enumerate(labr[ax]) if r['cls'] == 'drop']
        med = np.sort(np.median(PL[printer], axis=1)) if printer else np.zeros(0)
        spacing = float(np.median(np.diff(med))) if len(med) > 1 else float('nan')
        thr = 0.5 * spacing
        cost = np.median(np.abs(PB[None, :, :] - PL[:, None, :]), axis=2) if len(PL) and len(PB) \
            else np.zeros((len(PL), len(PB)))
        fam = [lab_family(r['cls']) for r in labr[ax]]
        pairs = greedy_pairs(cost, thr, fam)
        pairs_all[ax] = pairs
        pl = {i for i, _ in pairs}; pbs = {j for _, j in pairs}
        A = {'samples': int(len(u)), 'lab_lines': len(labr[ax]), 'blind_lines': len(blr[ax]),
             'lab_by_family': {}, 'blind_by_cls': {},
             'lab_printer_median_spacing_px': spacing, 'pair_threshold_px': thr,
             'pair_rule': 'nearest first; cost < pair_threshold_px and the lab line is the blind line\'s '
                          'nearest of its family (printer / joint)',
             'lab_w_px_per_dot': w_lab, 'lab_cell_px': 2 * w_lab,
             'blind_w_px_per_dot': B[ax].get('w_px_per_dot'),
             'blind_device_pitch_px': pb_px, 'blind_device_pitch_key': pb_key,
             'found': len(pairs), 'found_rule': 'a blind line paired within pair_threshold_px of a lab line, '
                                                  'whatever its class',
             'missed': len(labr[ax]) - len(pairs), 'false': len(blr[ax]) - len(pairs)}
        for r in labr[ax]:
            f = lab_family(r['cls']); A['lab_by_family'][f] = A['lab_by_family'].get(f, 0) + 1
        for r in blr[ax]:
            A['blind_by_cls'][r['cls']] = A['blind_by_cls'].get(r['cls'], 0) + 1

        def desc(r, P):
            d = {'id': r['id'], 'src': r['src'], 'json_idx': r['json_idx'], 'index': r['index'], 'cls': r['cls'],
                 'median_position_px': float(np.median(P)), 'positions_px': P.tolist()}
            return d
        A['missed_lines'] = [dict(desc(labr[ax][i], PL[i]), family=lab_family(labr[ax][i]['cls']))
                             for i in range(len(labr[ax])) if i not in pl]
        A['false_lines'] = []
        for j in range(len(blr[ax])):
            if j in pbs:
                continue
            d = desc(blr[ax][j], PB[j])
            if len(labr[ax]):
                i = int(np.argmin(cost[:, j]))
                d.update(nearest_lab_id=labr[ax][i]['id'], nearest_lab_cost_px=float(cost[i, j]),
                         nearest_lab_paired=i in pl)
            A['false_lines'].append(d)
        conf, mis, plist = {}, [], []
        allerr, byerr = [], {}
        for i, j in sorted(pairs):
            rl, rb = labr[ax][i], blr[ax][j]
            e = PB[j] - PL[i]
            # the error is taken where both polylines have points (a vertical line everywhere):
            # beyond its ends a polyline is extrapolated, and the two extrapolations differ
            lo_u = max(float(r['pts'][:, 0].min()) for r in (rl, rb) if r['kind'] != 'vertical') if any(r['kind'] != 'vertical' for r in (rl, rb)) else -np.inf
            hi_u = min(float(r['pts'][:, 0].max()) for r in (rl, rb) if r['kind'] != 'vertical') if any(r['kind'] != 'vertical' for r in (rl, rb)) else np.inf
            inside = (u >= lo_u) & (u <= hi_u)
            fallback = not bool(inside.any())
            e_in = e if fallback else e[inside]
            allerr.append(e_in)
            f = lab_family(rl['cls'])
            key = f'{rb["cls"]}|{f}'
            conf[key] = conf.get(key, 0) + 1
            byerr.setdefault(key, []).append(e_in)
            st = stats(e_in)
            st['n_samples_all'] = int(len(e)); st['n_inside_both_polylines'] = int(inside.sum())
            p = {'lab': {'id': rl['id'], 'src': rl['src'], 'json_idx': rl['json_idx'], 'index': rl['index'],
                         'family': f, 'step_px': rl['step_px'], 'loss_px': rl['loss_px'],
                         'median_position_px': float(np.median(PL[i]))},
                 'blind': {'id': rb['id'], 'src': rb['src'], 'json_idx': rb['json_idx'], 'cls': rb['cls'],
                           'step_px': rb['step_px'], 'loss_px': rb['loss_px'], 'width_px': rb['width_px']},
                 'match_cost_px': float(cost[i, j]), 'class': key,
                 'error_domain_fallback': fallback,
                 'error_px': st, 'error_px_samples': e.tolist(), 'sample_inside_both_polylines': inside.tolist(),
                 'error_lab_cells': stats(e_in / (2 * w_lab)),
                 'error_blind_cells': stats(e_in / pb_px) if pb_px else None,
                 'step_diff_px': (rb['step_px'] - rl['step_px']) if (rb['step_px'] is not None
                                                                     and rl['step_px'] is not None) else None}
            plist.append(p)
            if (f == 'printer') != (rb['cls'] == 'drop'):
                mis.append({'lab': p['lab'], 'blind': p['blind']})
        A['confusion_blindcls_x_labfamily'] = conf
        A['misclassified'] = mis
        A['pair_threshold_cells'] = thr / (2 * w_lab)
        A['error_domain_fallback_pairs'] = sum(1 for p in plist if p['error_domain_fallback'])
        e = np.concatenate(allerr) if allerr else np.zeros(0)
        A.update(error_stats(e, [p['error_px']['median'] for p in plist], w_lab, pb_px))
        A['by_class'] = {}
        for key in list(CLASSES) + sorted(k for k in byerr if k not in CLASSES):
            ek = np.concatenate(byerr[key]) if key in byerr else np.zeros(0)
            A['by_class'][key] = dict(pairs=sum(1 for p in plist if p['class'] == key),
                                      **error_stats(ek, [p['error_px']['median'] for p in plist
                                                         if p['class'] == key], w_lab, pb_px))
        A.update(axis_constant(plist, byerr.get(AT_PLACE_CLASS, []), w_lab))
        A['pairs'] = plist
        out['axes'][ax] = A
    # joints apart
    lj = [r for r in labr['cols'] if r['cls'] == 'joint']
    bj = [r for r in blr['cols'] if r['cls'] == 'joint']
    lx = np.array([rec_x(r) for r in lj]); bx = np.array([rec_x(r) for r in bj])
    thr = out['axes']['cols']['pair_threshold_px']
    cell = out['axes']['cols']['lab_cell_px']
    jp, Jc = pair_joints(bx, lx, thr, cell)
    xs_l = np.sort(lx)
    s0 = float(np.median(np.diff(xs_l))) if len(xs_l) > 1 else (float(np.median(np.diff(np.sort(bx))))
                                                                  if len(bx) > 1 else 1.0)
    x0 = float(xs_l[0]) if len(xs_l) else (float(np.sort(bx)[0]) if len(bx) else 0.0)
    xs_b = np.sort(bx)
    s0_own = float(np.median(np.diff(xs_b))) if len(xs_b) > 1 else 1.0
    x0_own = float(xs_b[0]) if len(xs_b) else 0.0
    J = {'lab_count': len(lj), 'blind_count': len(bj), 'found': len(jp),
         'missed': len(lj) - len(jp), 'false': len(bj) - len(jp), 'found_at_place': Jc['found_at_place'],
         'found_at_place_rule': Jc['found_at_place_rule'], 'pair_threshold_px': thr, 'lab_cell_px': cell,
         'lab_x_from': 'median x of the wandering line' if is_v1(Lb) else 'joints.lines[].x_px',
         'lab_lattice': lattice(lx, x0, s0), 'blind_lattice': lattice(bx, x0, s0),
         'blind_lattice_own': lattice(bx, x0_own, s0_own),
         'lattice_bases': {'lab_lattice, blind_lattice': 'the lab\'s k base: x0 = the lab\'s first joint, '
                                                          's0 = the median spacing of the lab\'s joints',
                           'blind_lattice_own': 'the blind joints\' own base: x0 = the first blind joint, '
                                                's0 = the median spacing between consecutive blind joints'},
         'pairs': [{'lab_id': lj[i]['id'], 'blind_id': bj[j]['id'], 'lab_x_px': float(lx[i]),
                    'blind_x_px': float(bx[j]), 'dx_px': float(bx[j] - lx[i]),
                    'lab_loss_px': lj[i]['loss_px'] if lj[i]['loss_px'] is not None else lj[i]['step_px'],
                    'blind_loss_px': bj[j]['loss_px'] if bj[j]['loss_px'] is not None else bj[j]['step_px'],
                    'lab_width_px': lj[i]['width_px'], 'blind_width_px': bj[j]['width_px']}
                   for i, j in sorted(jp)]}
    J['dx_px'] = stats([p['dx_px'] for p in J['pairs']])
    if joints_ref is not None:
        rx = np.asarray(joints_ref, np.float64)
        rp, R = pair_joints(bx, rx, thr, cell)
        R.update(ref_x_px=rx.tolist(), ref_count=int(len(rx)), blind_count=len(bj), pair_threshold_px=thr,
                 lab_cell_px=cell,
                 pairs=[{'ref_idx': int(i), 'ref_x_px': float(rx[i]), 'blind_id': bj[j]['id'],
                         'blind_x_px': float(bx[j]), 'dx_px': float(bx[j] - rx[i])} for i, j in sorted(rp)])
        out['joints_vs_ref'] = R
    out['joints'] = J
    return out, labr, blr, pairs_all, blr_all


# ------------------------------------------------------------------ part 2: the pixels
class Warp:
    """One side's warp: the lab's Lines of a list (version v1 or v2), its thresholds, and the
    rule for the inserted px."""
    def __init__(self, L, version):
        self.version = version
        self.mod = lab(version)
        self.LN = self.mod.Lines(L)
        self.H, self.W = self.LN.H, self.LN.W
        self.out_hw = tuple(int(v) for v in self.LN.out_shape())
        self.Ty = self.LN.row_thresholds()
        self.TyS = np.sort(self.Ty, axis=0) if len(self.Ty) else self.Ty    # v2's is sorted already
        self.C1 = self.LN.col_lines_pass1()
        self.Ry = self.LN.Ry
        self.Tmax = self.TyS.max(1) if len(self.TyS) else np.zeros(0)
        self.Tmin = self.TyS.min(1) if len(self.TyS) else np.zeros(0)

    def col_th(self, Y):
        """Sorted output-column thresholds th [nY, N] and cumulative widths cum [nY, N + 1]."""
        Y = np.asarray(Y)
        if self.version == 'v2':
            return self.LN.col_thresholds(self.C1, Y)
        if not self.C1:
            return np.zeros((len(Y), 0)), np.zeros((len(Y), 1), np.int64)
        th = np.sort(np.stack([self.LN.evaluate(p, Y.astype(np.float64)) + self.LN.Rx[k]
                               for k, p in enumerate(self.C1)], 1), axis=1)
        return th, np.broadcast_to(self.LN.Rx[None, :], (len(Y), len(self.LN.Rx)))

    def p1(self, Y, x):
        """Pass 1 at pass-1 rows Y [nY] and scan columns x [nY, k]: the count n of row lines at or
        before, the source row (copy), the inserted flag, and the interpolation's i, w, before,
        after (scan rows, clipped)."""
        Y2 = np.asarray(Y)[:, None]
        n = np.zeros(x.shape, np.int64)
        if len(self.TyS):
            lo, hi = Y2.min(), Y2.max()
            before = self.Tmax < lo
            n += int(before.sum())
            for j in np.where(~before & (self.Tmin <= hi))[0]:
                n += (self.TyS[j][x] <= Y2)
        src = np.clip(Y2 - self.Ry[n], 0, self.H - 1)
        has = n > 0
        nm1 = np.maximum(n - 1, 0)
        if len(self.TyS):
            T = self.TyS[nm1, x]
        else:
            T = np.zeros(x.shape)
        w = self.Ry[n] - self.Ry[nm1]
        ins = has & (Y2 < T + w)
        cT = np.ceil(T).astype(np.int64)
        i = Y2 - cT + 1
        aft = cT - self.Ry[nm1]
        return {'n': n, 'src': src, 'ins': ins, 'i': i, 'w': w,
                'before': np.clip(aft - 1, 0, self.H - 1), 'after': np.clip(aft, 0, self.H - 1)}

    def maps(self, Y, X0, X1):
        """For output rows Y and columns [X0, X1): the lab's (Ys, Xs) from its own apply_maps, the
        flags (row, col), and the column interpolation's i, w, before, after (pass-1 columns)."""
        Y = np.asarray(Y, np.int64)
        Ys, Xs = self.mod.apply_maps(self.LN, self.Ty, self.C1, Y, X0, X1)
        Xo = np.arange(X0, X1)
        th, cum = self.col_th(Y)
        if th.shape[1]:
            m = np.stack([np.searchsorted(th[r], Xo, side='right') for r in range(len(Y))])
            cumm = np.take_along_axis(cum, m, 1)
            mm1 = np.maximum(m - 1, 0)
            T = np.take_along_axis(th, mm1, 1)
            cum1 = np.take_along_axis(cum, mm1, 1)
            w = cumm - cum1
            colins = (m > 0) & (Xo[None, :] < T + w)
            cT = np.ceil(T).astype(np.int64)
            ci = Xo[None, :] - cT + 1
            caft = cT - cum1
        else:
            cumm = np.zeros((len(Y), len(Xo)), np.int64)
            colins = np.zeros((len(Y), len(Xo)), bool)
            w = ci = caft = np.zeros((len(Y), len(Xo)), np.int64)
        xs_own = np.clip(Xo[None, :] - cumm, 0, self.W - 1)
        assert np.array_equal(xs_own, Xs), 'column map differs from the lab apply_maps'
        P = self.p1(Y, Xs)
        assert np.array_equal(P['src'], Ys), 'row map differs from the lab apply_maps'
        return {'Y': Y, 'Ys': Ys, 'Xs': Xs, 'rowins': P['ins'], 'colins': colins, 'p1': P,
                'ci': ci, 'cw': w, 'cbefore': np.clip(caft - 1, 0, self.W - 1), 'cafter': np.clip(caft, 0, self.W - 1)}

    def render(self, M, scan, mode):
        """The output values at the px of maps M: 'copy' (the lab's source map) or 'interp'."""
        Y = M['Y']
        if mode == 'copy':
            return gather(scan, M['Ys'], M['Xs'])

        def p1_values(P, x):
            ys = np.where(P['ins'], P['before'], P['src'])
            ya = np.where(P['ins'], P['after'], P['src'])
            vb = gather(scan, ys, x).astype(np.float64); va = gather(scan, ya, x).astype(np.float64)
            w = P['w'][..., None].astype(np.float64); i = P['i'][..., None].astype(np.float64)
            vi = np.rint(((w + 1 - i) * vb + i * va) / (w + 1))
            return np.where(P['ins'][..., None], vi, vb).astype(np.uint8)
        v0 = p1_values(M['p1'], M['Xs'])
        if not M['colins'].any():
            return v0
        vb = p1_values(self.p1(Y, M['cbefore']), M['cbefore']).astype(np.float64)
        va = p1_values(self.p1(Y, M['cafter']), M['cafter']).astype(np.float64)
        w = M['cw'][..., None].astype(np.float64); i = M['ci'][..., None].astype(np.float64)
        vi = np.rint(((w + 1 - i) * vb + i * va) / (w + 1)).astype(np.uint8)
        return np.where(M['colins'][..., None], vi, v0)

    # per-line insertion starts, in the order of the side's line records
    def row_starts(self, X, with_cum=False):
        """Output row at which each row line's insertion starts, at scan columns X: [Nrows, len(X)];
        with_cum: also the px inserted before the line there (the start less the line's position)."""
        if not self.LN.rows:
            z = np.zeros((0, len(X)))
            return (z, z) if with_cum else z
        R = np.stack([self.LN.evaluate(p, np.asarray(X, np.float64)) for p in self.LN.rows])
        if self.version == 'v1':
            cum = np.broadcast_to(self.Ry[:-1, None], R.shape)
        else:
            rank = np.argsort(np.argsort(R, axis=0, kind='stable'), axis=0, kind='stable')
            cum = self.Ry[rank]
        return (R + cum, cum) if with_cum else R + cum

    def col_starts(self, Y, with_cum=False):
        """Output column at which each column line's insertion starts, at output rows Y:
        [len(Y), Ncols + Njoints] (printer lines in list order, then joints in x order); with_cum:
        also the px inserted before the line in that row (the start less the line's position)."""
        Y = np.asarray(Y, np.float64)
        nc, nj = len(self.C1), len(getattr(self.LN, 'jx', []))
        pos = np.empty((len(Y), nc + nj))
        for k, p in enumerate(self.C1):
            pos[:, k] = self.LN.evaluate(p, Y)
        if nj:
            pos[:, nc:] = self.LN.jx[None, :]
        if self.version == 'v1':
            cumo = np.broadcast_to(self.LN.Rx[None, :nc], pos.shape)
            return (pos + cumo, cumo) if with_cum else pos + cumo
        th, cum = self.LN.col_thresholds(self.C1, Y)
        o = np.argsort(pos, axis=1, kind='stable')
        out = np.empty_like(pos)
        np.put_along_axis(out, o, th, 1)
        cumo = np.empty(pos.shape, np.int64)
        np.put_along_axis(cumo, o, cum[:, :-1], 1)
        return (out, cumo) if with_cum else out


def read_rows(img, u):
    """Whole rows u (sorted, unique) of an image: a numpy array is indexed, the lab's Img is read
    by pread, one read per run of consecutive rows (no memory map, so no mapped pages stay
    resident)."""
    if isinstance(img, np.ndarray):
        return np.asarray(img[u])
    u = np.asarray(u)
    cut = np.where(np.diff(u) != 1)[0] + 1
    parts = [img[int(r[0]):int(r[-1]) + 1, :] for r in np.split(u, cut) if len(r)]
    return np.concatenate(parts) if len(parts) > 1 else parts[0]


def gather(img, ys, xs):
    """img[ys, xs] for 2-D index arrays, reading only the rows needed."""
    u = np.unique(ys)
    blk = read_rows(img, u)
    return blk[np.searchsorted(u, ys), xs]


def lines_digest(L):
    """sha256 of what the warp reads from a list (scan_shape_hw, page_affine, rows, cols, joints),
    so that two files that differ only in a run's bookkeeping (the lab's runtime_s) agree."""
    keys = ('scan_shape_hw', 'page_affine_cells_to_px', 'rows', 'cols', 'joints')
    return hashlib.sha256(json.dumps({k: L.get(k) for k in keys}, sort_keys=True).encode()).hexdigest()


def warp_index(recs, LN_side):
    """Map each line record to its row in row_starts / col_starts of the warp.  recs must be the
    records as the warp's Lines numbers them (every line with points, in json order; joints.lines
    after them in x order), never a deduplicated subset."""
    idx = {}
    rows = [r for r in recs['rows']]
    for k, r in enumerate(rows):
        idx[('rows', r['src'], r['json_idx'])] = k
    cols = [r for r in recs['cols'] if r['src'] == 'cols']
    for k, r in enumerate(cols):
        idx[('cols', 'cols', r['json_idx'])] = k
    jts = [r for r in recs['cols'] if r['src'] == 'joints']
    o = np.argsort([r['x'] for r in jts], kind='stable')
    for t, k in enumerate(o):
        idx[('cols', 'joints', jts[k]['json_idx'])] = len(cols) + t
    return idx


def open_tiff(p):
    """The TIFF read by the lab's Img (pread), and its sidecar."""
    if p is None:
        return None, None
    p = resolve(p)
    m = lab('v2').Img(str(p))
    side = pathlib.Path(str(p) + '.json')
    sc = json.loads(side.read_text()) if side.exists() else {}
    return m, sc


def tiff_checks(m, sc, warp, lines_path, L):
    """A TIFF and its sidecar against the warp of the list it is compared under: the full output
    size, the crop size against the TIFF's shape, the list (repair.py's lines_sha256 against the
    file's sha256; the sidecar's 'lines' file, when it exists, against the list by lines_digest).
    Each check True / False, or None when the sidecar does not carry it."""
    c = {}
    fo = sc.get('full_output_hw')
    c['full_output_hw_matches_warp'] = None if fo is None else list(fo) == list(warp.out_hw)
    ch = sc.get('crop_hw')
    c['crop_hw_matches_shape'] = None if ch is None else list(ch) == list(m.shape[:2])
    ls = sc.get('lines_sha256')
    c['lines_sha256_matches'] = None if (ls is None or not lines_path) else \
        ls == hashlib.sha256(resolve(lines_path).read_bytes()).hexdigest()
    sl = sc.get('lines')
    c['sidecar_lines_content_matches'] = None if (not sl or not resolve(sl).exists()) else \
        lines_digest(json.loads(resolve(sl).read_text())) == lines_digest(L)
    c['all_ok'] = all(v is not False for v in c.values())
    return c


def crop_from_sidecar(scs):
    """The first sidecar that shows a crop (crop_hw smaller than full_output_hw): (y0, x0, h, w)."""
    for sc in scs:
        if sc and sc.get('crop_hw') and sc.get('full_output_hw') and list(sc['crop_hw']) != list(sc['full_output_hw']):
            o = sc.get('crop_origin_yx', [0, 0])
            return (int(o[0]), int(o[1]), int(sc['crop_hw'][0]), int(sc['crop_hw'][1]))
    return None


def compare_pixels(B, Lb, wb, wl, a, recs, pairs_all):
    out = {'blind_warp': wb.version, 'lab_warp': wl.version,
           'blind_out_hw': list(wb.out_hw), 'lab_out_hw': list(wl.out_hw)}
    mb, sb = open_tiff(a.blind_tiff)
    ml, sl = open_tiff(a.lab_tiff)
    ob = tuple((sb or {}).get('crop_origin_yx', [0, 0])); ol = tuple((sl or {}).get('crop_origin_yx', [0, 0]))
    out['blind_tiff'] = {'path': a.blind_tiff, 'shape': list(mb.shape) if mb is not None else None,
                         'crop_origin_yx': list(ob), 'full_output_hw': (sb or {}).get('full_output_hw')}
    out['lab_tiff'] = {'path': a.lab_tiff, 'shape': list(ml.shape) if ml is not None else None,
                       'crop_origin_yx': list(ol), 'full_output_hw': (sl or {}).get('full_output_hw')}
    if mb is not None:
        out['blind_tiff']['checks'] = tiff_checks(mb, sb, wb, a.blind_lines or a.lab_lines, B)
    if ml is not None:
        out['lab_tiff']['checks'] = tiff_checks(ml, sl, wl, a.lab_lines, Lb)
    for t in ('blind_tiff', 'lab_tiff'):
        ch = out[t].get('checks')
        if ch and not ch['all_ok']:
            print(f'WARNING: {t} {out[t]["path"]}: ' + ', '.join(k for k, v in ch.items() if v is False),
                  file=sys.stderr)
    scan = None
    sp = a.scan or Lb.get('scan')
    if sp and resolve(sp).exists():
        scan = lab('v2').Img(str(resolve(sp)))
        out['scan'] = {'path': str(sp), 'shape': list(scan.shape)}
        if tuple(scan.shape[:2]) != (wl.H, wl.W):
            out['scan']['shape_mismatch'] = True; scan = None
    Ho = min(wb.out_hw[0], wl.out_hw[0]); Wo = min(wb.out_hw[1], wl.out_hw[1])
    crop = a.crop
    if not crop:
        crop = crop_from_sidecar([sb, sl])
        if crop:
            out['crop_from_sidecar'] = list(crop)
    if crop:
        y0, x0, h, w = crop
        h = min(h, Ho - y0); w = min(w, Wo - x0)
        Yall = np.arange(y0, y0 + h); X0, X1 = x0, x0 + w
    else:
        Yall = np.arange(0, wb.out_hw[0], a.rows_sample); Yall = Yall[Yall < Ho]; X0, X1 = 0, Wo
    for t, (m, o) in (('blind', (mb, ob)), ('lab', (ml, ol))):
        if m is not None:
            ok = (Yall >= o[0]) & (Yall < o[0] + m.shape[0])
            Yall = Yall[ok]
            X0 = max(X0, o[1]); X1 = min(X1, o[1] + m.shape[1])
    out['rows'] = {'count': int(len(Yall)), 'first': int(Yall[0]) if len(Yall) else None,
                   'last': int(Yall[-1]) if len(Yall) else None,
                   'mode': 'crop' if crop else f'every {a.rows_sample} rows of the blind output'}
    out['columns'] = [int(X0), int(X1)]
    TT = ['none', 'row', 'col', 'both']
    C = {'px': 0, 'same_source': 0, 'diff1': 0, 'diff1_y_only': 0, 'diff1_x_only': 0, 'diff1_both': 0,
         'diff2': 0, 'diff_more': 0, 'same_source_and_inserted_both': 0, 'same_source_inserted_one': 0}
    hy = {}; hx = {}
    types = np.zeros((4, 4), np.int64)
    cats = ['same_source_inserted_neither', 'same_source_all', 'same_source_and_inserted_both',
            'same_source_inserted_one', 'inserted_both', 'inserted_blind_only',
            'inserted_lab_only', 'diff_source_inserted_neither', 'all']
    mad = {c: [0, 0.0, 0] for c in cats}            # px, sum of |d| over channels / 3, max |d|
    cons = {'lab_tiff_vs_lab_copy': [0, 0], 'blind_tiff_vs_blind_copy': [0, 0],
            'blind_tiff_vs_blind_interp': [0, 0]}  # [px checked, px differing]
    step = 32
    for s in range(0, len(Yall), step):
        Y = Yall[s:s + step]
        Mb = wb.maps(Y, X0, X1); Ml = wl.maps(Y, X0, X1)
        dy = Mb['Ys'] - Ml['Ys']; dx = Mb['Xs'] - Ml['Xs']
        d = np.maximum(np.abs(dy), np.abs(dx))
        same = d == 0
        C['px'] += d.size; C['same_source'] += int(same.sum())
        C['diff1'] += int((d == 1).sum()); C['diff2'] += int((d == 2).sum()); C['diff_more'] += int((d > 2).sum())
        C['diff1_y_only'] += int(((np.abs(dy) == 1) & (dx == 0)).sum())
        C['diff1_x_only'] += int(((np.abs(dx) == 1) & (dy == 0)).sum())
        C['diff1_both'] += int(((np.abs(dx) == 1) & (np.abs(dy) == 1)).sum())
        for hh, dd in ((hy, dy), (hx, dx)):
            v, c = np.unique(np.clip(dd, -9, 9), return_counts=True)
            for vv, cc in zip(v.tolist(), c.tolist()):
                hh[vv] = hh.get(vv, 0) + cc
        tb = Mb['rowins'].astype(int) + 2 * Mb['colins'].astype(int)
        tl = Ml['rowins'].astype(int) + 2 * Ml['colins'].astype(int)
        np.add.at(types, (tb.ravel(), tl.ravel()), 1)
        insb, insl = tb > 0, tl > 0
        C['same_source_and_inserted_both'] += int((same & insb & insl).sum())
        C['same_source_inserted_one'] += int((same & (insb ^ insl)).sum())
        vb = vl = None
        if mb is not None:
            vb = gather(mb, Y[:, None] - ob[0] + 0 * Mb['Xs'], np.arange(X0, X1)[None, :] - ob[1] + 0 * Mb['Xs'])
        if ml is not None:
            vl = gather(ml, Y[:, None] - ol[0] + 0 * Ml['Xs'], np.arange(X0, X1)[None, :] - ol[1] + 0 * Ml['Xs'])
        if vb is not None and vl is not None:
            ad = np.abs(vb.astype(np.int16) - vl.astype(np.int16))
            adm = ad.mean(2); admax = ad.max(2)
            masks = {'same_source_inserted_neither': same & ~insb & ~insl, 'same_source_all': same,
                     'same_source_and_inserted_both': same & insb & insl,
                     'same_source_inserted_one': same & (insb ^ insl),
                     'inserted_both': insb & insl, 'inserted_blind_only': insb & ~insl,
                     'inserted_lab_only': insl & ~insb, 'diff_source_inserted_neither': ~same & ~insb & ~insl,
                     'all': np.ones_like(same)}
            for c, mk in masks.items():
                n = int(mk.sum())
                if n:
                    mad[c][0] += n; mad[c][1] += float(adm[mk].sum()); mad[c][2] = max(mad[c][2], int(admax[mk].max()))
        if scan is not None:
            if vl is not None:
                r = wl.render(Ml, scan, 'copy')
                cons['lab_tiff_vs_lab_copy'][0] += r.shape[0] * r.shape[1]
                cons['lab_tiff_vs_lab_copy'][1] += int((r != vl).any(2).sum())
            if vb is not None:
                for mode in ('copy', 'interp'):
                    r = wb.render(Mb, scan, mode)
                    k = f'blind_tiff_vs_blind_{mode}'
                    cons[k][0] += r.shape[0] * r.shape[1]; cons[k][1] += int((r != vb).any(2).sum())
    out['source_map'] = C
    out['source_dy_hist'] = {str(k): v for k, v in sorted(hy.items())}
    out['source_dx_hist'] = {str(k): v for k, v in sorted(hx.items())}
    out['type_table_blind_x_lab'] = {f'{TT[i]}|{TT[j]}': int(types[i, j]) for i in range(4) for j in range(4)}
    out['type_totals'] = {'blind_inserted': int(types[1:, :].sum()), 'lab_inserted': int(types[:, 1:].sum()),
                          'inserted_both': int(types[1:, 1:].sum()), 'blind_only': int(types[1:, 0].sum()),
                          'lab_only': int(types[0, 1:].sum())}
    out['mean_abs_diff'] = {c: {'px': v[0], 'mean': (v[1] / v[0]) if v[0] else None, 'max': v[2] if v[0] else None}
                            for c, v in mad.items()} if (mb is not None and ml is not None) else None
    out['consistency'] = {k: {'px': v[0], 'differ': v[1]} for k, v in cons.items() if v[0]} if scan is not None \
        else 'no scan'
    # per paired line: the insertion start, blind minus lab, in output px
    recs_l, recs_b, recs_b_all = recs
    il, ib = warp_index(recs_l, wl.LN), warp_index(recs_b_all, wb.LN)
    U = sample_coords(Lb)
    Xr = np.arange(max(X0, 0), min(X1, wl.W)) if crop else U['rows']
    (rl, rlc), (rb, rbc) = wl.row_starts(Xr, True), wb.row_starts(Xr, True)
    (cl, clc), (cb, cbc) = wl.col_starts(Yall, True), wb.col_starts(Yall, True)
    per = {}
    for ax in ('rows', 'cols'):
        lst = []
        for i, j in sorted(pairs_all[ax]):
            a_, b_ = recs_l[ax][i], recs_b[ax][j]
            kl = il.get((ax, a_['src'], a_['json_idx'])); kb = ib.get((ax, b_['src'], b_['json_idx']))
            if kl is None or kb is None:
                continue
            dd = (rb[kb] - rl[kl]) if ax == 'rows' else (cb[:, kb] - cl[:, kl])
            dc = (rbc[kb] - rlc[kl]) if ax == 'rows' else (cbc[:, kb] - clc[:, kl])
            lst.append({'lab_id': a_['id'], 'blind_id': b_['id'], 'start_offset_px': stats(dd),
                        'cumulative_width_diff_px': stats(dc), 'offset_minus_cumulative_px': stats(dd - dc)})
        per[ax] = {'samples': int(len(Xr) if ax == 'rows' else len(Yall)),
                   'sampled_along': 'scan columns' if ax == 'rows' else 'output rows',
                   'median_offset_over_lines': stats([p['start_offset_px']['median'] for p in lst]),
                   'median_cumulative_width_diff_over_lines': stats([p['cumulative_width_diff_px']['median']
                                                                     for p in lst]),
                   'median_offset_minus_cumulative_over_lines': stats([p['offset_minus_cumulative_px']['median']
                                                                       for p in lst]),
                   'lines': lst}
    out['insertion_start_offsets'] = per
    return out


# ------------------------------------------------------------------ fixture and self tests
def make_fixture(L1):
    """A blind-format list from a v1 lab list: cls on every line, the wandering cols lines as
    joints (x_px = median x of the points, loss_px = step_px, 3.3 when step_px is null, as
    repair's scratch/e049-blind/tests/make_fixture.py does; width_px = round(loss_px)), the
    blind list's extra keys.  Lines(fixture) must accept it."""
    H, W = L1['scan_shape_hw']
    wy, wx = L1['rows']['w_px_per_dot'], L1['cols']['w_px_per_dot']
    rnd = lab('v2').rnd
    F = {'version': 'fixture-from-v1', 'scan': L1['scan'], 'scan_sha256': None, 'scan_shape_hw': [H, W],
         'resolution_tag_dpi': None, 'channel': None, 'params': {'fixture_from': 'lab v1 list'},
         'pitch': {'rows': {'pitch_px': 2 * wy, 'w_px_per_dot': wy, 'dpi_600': None},
                   'cols': {'pitch_px': 2 * wx, 'w_px_per_dot': wx, 'dpi_600': None}},
         'page_affine_cells_to_px': [[2 * wy, 0, 0], [0, 2 * wx, 0]], 'unclassified': []}
    jl = []
    for ax in ('rows', 'cols'):
        lines = []
        for k, l in enumerate(L1[ax]['lines']):
            if ax == 'cols' and l.get('wandering'):
                x = float(np.median(np.array(l['points'])[:, 1]))
                loss = l['step_px'] if l['step_px'] is not None else 3.3   # None: as tests/make_fixture.py
                jl.append({'id': f'J{len(jl)}', 'k': len(jl), 'x_px': x, 'loss_px': loss,
                           'width_px': int(rnd(loss)), 'from_v1_cols_idx': k})
                continue
            lines.append({'id': f'{ax[0]}{len(lines)}', 'cls': 'drop', 'width_px': int(rnd(L1[ax]['w_px_per_dot'])),
                          'step_px': l['step_px'], 'step_sd_px': l.get('step_sd_px'), 'points': l['points'],
                          'bands_found': l.get('bands_found'), 'confidence': l.get('confidence'),
                          'fit_rms_px': l.get('fit_rms_px')})
        F[ax] = {'w_px_per_dot': L1[ax]['w_px_per_dot'], 'lines': lines}
    F['joints'] = {'axis': 'cols', 'count': len(jl), 'lines': jl}
    return F


def perturb(L, H, W):
    """A perturbed copy of a lab list (cls set on every line): 5 lines shifted by +1 cell (3 rows,
    2 cols printer lines), 3 dropped (2 rows, 1 cols), 2 false lines added (one per axis, midway in
    a gap away from any joint), one joint relabelled a printer (drop) line.  Returns the list and
    the expected counts."""
    P = copy.deepcopy(L)
    v1 = is_v1(L)
    for ax in ('rows', 'cols'):
        for l in P[ax]['lines']:
            l['cls'] = 'joint' if (v1 and ax == 'cols' and l.get('wandering')) else 'drop'
    rows, cols = P['rows']['lines'], P['cols']['lines']
    cprint = [k for k, l in enumerate(cols) if l['cls'] == 'drop']
    wy, wx = P['rows']['w_px_per_dot'], P['cols']['w_px_per_dot']
    shifted = [('rows', k) for k in (10, 50, 90)] + [('cols', cprint[k]) for k in (20, 60)]
    for ax, k in shifted:
        w = wy if ax == 'rows' else wx
        P[ax]['lines'][k]['points'] = [[p[0], p[1] + 2 * w] for p in P[ax]['lines'][k]['points']]
        P[ax]['lines'][k]['perturbed'] = 'shift +1 cell'
    # joints and their x
    if v1:
        jk = [k for k, l in enumerate(cols) if l['cls'] == 'joint']
        jx = [float(np.median(np.array(cols[k]['points'])[:, 1])) for k in jk]
    else:
        jx = [j['x_px'] for j in P['joints']['lines']]
    # false lines: midway between two consecutive printer lines, the gap farthest from any joint
    def mid(lines, ax, avoid):
        med = sorted((float(np.median(np.array(l['points'])[:, 1])), k) for k, l in enumerate(lines)
                     if l['cls'] == 'drop')
        best = None
        for (a, _), (b, _) in zip(med[len(med) // 3:], med[len(med) // 3 + 1:]):
            m = 0.5 * (a + b)
            dj = min([abs(m - x) for x in avoid] or [1e9])
            if best is None or dj > best[0]:
                best = (dj, m)
            if dj > 500:
                break
        return best[1]
    ry = mid(rows, 'rows', [])
    cx = mid(cols, 'cols', jx)
    false_lines = [('rows', {'cls': 'drop', 'perturbed': 'false', 'step_px': None, 'points': [[0.0, ry], [W - 1.0, ry]]}),
                   ('cols', {'cls': 'drop', 'perturbed': 'false', 'step_px': None, 'points': [[0.0, cx], [H - 1.0, cx]]})]
    # drop 3 (indices taken before any insertion; never a shifted one)
    drop = [('rows', 20), ('rows', 100), ('cols', cprint[40])]
    for ax in ('rows', 'cols'):
        ks = sorted([k for a_, k in drop if a_ == ax], reverse=True)
        for k in ks:
            del P[ax]['lines'][k]
    for ax, l in false_lines:
        P[ax]['lines'].append(l)
    # relabel the first joint as a printer line
    if v1:
        c = P['cols']['lines']
        k = [i for i, l in enumerate(c) if l['cls'] == 'joint'][0]
        c[k]['cls'] = 'drop'; c[k]['wandering'] = False; c[k]['perturbed'] = 'joint relabelled drop'
    else:
        j = P['joints']['lines'].pop(0)
        P['cols']['lines'].append({'cls': 'drop', 'perturbed': 'joint relabelled drop', 'step_px': j['loss_px'],
                                   'points': [[0.0, j['x_px']], [H - 1.0, j['x_px']]]})
        P['joints']['count'] = len(P['joints']['lines'])
    nr, nc = len(L['rows']['lines']), len(L['cols']['lines'])
    nj = sum(1 for l in L['cols']['lines'] if l.get('wandering')) if v1 else len(L['joints']['lines'])
    ncp = nc - (nj if v1 else 0)
    exp = {'rows': {'found': nr - 2, 'missed': 2, 'false': 1, 'confusion': {'drop|printer': nr - 2},
                    'shifted': 3, 'found_at_place': nr - 2 - 3},
           'cols': {'found': ncp + nj - 1, 'missed': 1, 'false': 1,
                    'confusion': {'drop|printer': ncp - 1, 'joint|joint': nj - 1, 'drop|joint': 1},
                    'shifted': 2, 'found_at_place': ncp - 1 - 2},
           'misclassified': 1, 'shifted_pairs_cells': 1.0, 'shifted': 5,
           'joints': {'found': nj - 1, 'missed': 1, 'false': 0}}
    return P, exp, {'shifted': shifted, 'dropped': drop, 'false_rows_y': ry, 'false_cols_x': cx}


def reference_interp(L, version, scan, Y0, X0, h, w):
    """An independent per-px rendering of the interpolation rule, in plain loops from the list
    itself: no Warp, no lab thresholds, no apply_maps; only the lab's line evaluation (the
    definition of a line).  Version v2: lines ordered by their position per scan column (rows) or
    output row (columns), widths accumulated in that order; v1: thresholds line + R[k] in list
    order, sorted, cumulative R by rank, no joints.  An output px belongs to the last line with
    T <= it (v1's thresholds can overlap where two column lines cross: 2400-p7 has two 0.008 px
    apart; v2's never do).  Returns values [h, w, 3] uint8 and flags
    [h, w] (0 none, 1 an inserted row only, 2 an inserted column)."""
    ev = lab('v2').Lines.evaluate
    rnd = lambda v: int(math.floor(v + 0.5))
    H, W = L['scan_shape_hw']
    wy, wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
    rows = [np.array(l['points'], float) for l in L['rows']['lines'] if len(l['points'])]
    cols = [np.array(l['points'], float) for l in L['cols']['lines'] if len(l['points'])]
    J = [] if version == 'v1' else L.get('joints', {}).get('lines', [])
    Ry = [rnd(n * wy) for n in range(len(rows) + 1)]
    Rx = [rnd(n * wx) for n in range(len(cols) + 1)]
    rowcache, rowpos = {}, {}

    def srow(y):
        if y not in rowcache:
            rowcache[y] = read_rows(scan, np.array([y]))[0].astype(np.float64)
        return rowcache[y]

    def entries_v1(pos, R):
        """v1: [(T, width, cum)], T = line k + R[k] in list order, sorted; cum R by rank."""
        T = sorted(p + R[k] for k, p in enumerate(pos))
        return [(t, R[m + 1] - R[m], R[m]) for m, t in enumerate(T)]

    def p1(Y, X):
        if X not in rowpos:
            pos = [float(ev(p, np.array([X], float))[0]) for p in rows]
            if version == 'v1':
                rowpos[X] = entries_v1(pos, Ry)
            else:
                rowpos[X] = [(r + Ry[m], Ry[m + 1] - Ry[m], Ry[m]) for m, r in enumerate(sorted(pos))]
        E = rowpos[X]
        n = sum(1 for T, _, _ in E if T <= Y)          # the last line with T <= Y is E[n - 1]
        if n:
            T, wm, cum = E[n - 1]
            if Y < T + wm:
                i = Y - math.ceil(T) + 1
                assert 1 <= i <= wm
                c = math.ceil(T) - cum
                b = srow(min(max(c - 1, 0), H - 1))[X]; a = srow(min(max(c, 0), H - 1))[X]
                return np.rint(((wm + 1 - i) * b + i * a) / (wm + 1)), True
        return srow(min(max(Y - Ry[n], 0), H - 1))[X], False

    # the column lines carried into pass-1 rows
    C1 = []
    for p in cols:
        n = np.zeros(len(p), np.int64)
        for r in rows:
            n += (ev(r, p[:, 1]) <= p[:, 0])
        C1.append(np.c_[p[:, 0] + np.array(Ry)[n], p[:, 1]])
    vals = np.zeros((h, w, 3), np.uint8); flags = np.zeros((h, w), np.int8)
    for yy in range(h):
        Y = Y0 + yy
        pos = [float(ev(p, np.array([Y], float))[0]) for p in C1]
        if version == 'v1':
            E = entries_v1(pos, Rx)
        else:
            allp = [(c, 0, k) for k, c in enumerate(pos)] + [(float(j['x_px']), 1, k) for k, j in enumerate(J)]
            allp.sort(key=lambda t: t[0])
            E, cum, npr = [], 0, 0
            for c, isj, k in allp:
                if isj:
                    wm = int(J[k]['width_px'])
                else:
                    wm = Rx[npr + 1] - Rx[npr]; npr += 1
                E.append((c + cum, wm, cum)); cum += wm
        for xx in range(w):
            Xo = X0 + xx
            n = sum(1 for T, _, _ in E if T <= Xo)     # the last line with T <= Xo is E[n - 1]
            k = (E[n - 1][2] + E[n - 1][1]) if n else 0
            if n and Xo < E[n - 1][0] + E[n - 1][1]:
                T, wm, cum = E[n - 1]
                i = Xo - math.ceil(T) + 1
                assert 1 <= i <= wm
                c = math.ceil(T) - cum
                vb, _ = p1(Y, min(max(c - 1, 0), W - 1)); va, _ = p1(Y, min(max(c, 0), W - 1))
                vals[yy, xx] = np.rint(((wm + 1 - i) * vb + i * va) / (wm + 1)); flags[yy, xx] = 2
            else:
                v, f = p1(Y, min(max(Xo - k, 0), W - 1))
                vals[yy, xx] = v; flags[yy, xx] = 1 if f else 0
    return vals, flags


def reference_crops(wp):
    """Crops for the reference check: where two column lines come closest (a joint against a
    printer line on a v2 list), around the row line nearest there; and the two far corners."""
    Ho, Wo = wp.out_hw
    Ys = np.arange(0, Ho, 128)
    cs = wp.col_starts(Ys)
    crops = []
    if cs.shape[1] > 1:
        s = np.sort(cs, 1); d = np.diff(s, axis=1)
        r, k = np.unravel_index(int(np.argmin(d)), d.shape)
        Yc, Xc = int(Ys[r]), float(s[r, k])
        rs = wp.row_starts(np.array([min(max(int(Xc), 0), wp.W - 1)]))[:, 0]
        Yr = int(math.floor(rs[np.argmin(np.abs(rs - Yc))])) if len(rs) else Yc
        Y0 = min(max(Yr - 5, 0), Ho - 16)
        c2 = np.sort(wp.col_starts(np.array([Y0 + 8])), 1)[0]
        kk = int(np.argmin(np.abs(c2 - Xc)))
        lo, hi = c2[max(kk - 1, 0):kk + 2].min(), c2[max(kk - 1, 0):kk + 2].max()
        X0 = int(max(math.floor(min(lo, Xc)) - 6, 0))
        Wc = int(min(math.ceil(max(hi, Xc)) + 12, Wo) - X0)
        crops.append(('closest column lines, nearest row line', (Y0, X0, 16, min(Wc, 48))))
    crops.append(('corner 0,0', (0, 0, 12, 12)))
    crops.append(('far corner', (Ho - 12, Wo - 12, 12, 12)))
    return crops


def midpoint_probe(Lb, ax):
    """The lab list with the printer line A of the smallest gap (A, B) on an axis moved by 0.62 of
    the gap toward B: A must be missed and the moved line false, B paired with itself."""
    P = copy.deepcopy(Lb)
    lines = P[ax]['lines']
    pr = [k for k, l in enumerate(lines) if len(l['points']) and not (is_v1(Lb) and ax == 'cols' and l.get('wandering'))]
    med = np.array([np.median(np.array(lines[k]['points'])[:, 1]) for k in pr])
    o = np.argsort(med); g = np.diff(med[o]); m = int(np.argmin(g))
    kA, kB, gap = pr[int(o[m])], pr[int(o[m + 1])], float(g[m])
    lines[kA] = dict(lines[kA], points=[[p[0], p[1] + 0.62 * gap] for p in lines[kA]['points']])
    return P, {'axis': ax, 'moved_json_idx': kA, 'toward_json_idx': kB, 'gap_px': gap}


def check(name, got, exp, res):
    ok = (got == exp) if not isinstance(exp, float) else (got is not None and abs(got - exp) < 1e-9)
    res.append({'check': name, 'expected': exp, 'got': got, 'ok': bool(ok)})


def run_compare(B, Lb, a, blind_warp, lab_warp):
    t0 = time.time()
    lines, labr, blr, pairs_all, blr_all = compare_lines(B, Lb, getattr(a, 'lab_joints_ref', None))
    out = {'lines': lines, 'time_lines_s': time.time() - t0}
    if a.crop or (a.blind_tiff and a.lab_tiff):
        wb, wl = Warp(B, blind_warp), Warp(Lb, lab_warp)
        out['pixels'] = compare_pixels(B, Lb, wb, wl, a, (labr, blr, blr_all), pairs_all)
    out['time_s'] = time.time() - t0
    return out


def pick_warp(L, how):
    if how in ('v1', 'v2'):
        return how
    return 'v1' if is_v1(L) else 'v2'


def self_tests(a, Lb):
    lw = pick_warp(Lb, a.lab_warp)
    res = []
    # identity: the lab list and twin against themselves
    a.blind_tiff = a.lab_tiff
    ident = run_compare(Lb, Lb, a, lw, lw)
    for ax in ('rows', 'cols'):
        A = ident['lines']['axes'][ax]
        check(f'identity {ax} found = lab lines', A['found'], A['lab_lines'], res)
        check(f'identity {ax} missed', A['missed'], 0, res)
        check(f'identity {ax} false', A['false'], 0, res)
        check(f'identity {ax} max |error| px', max(abs(A['error_px_all_pairs']['min'] or 0),
                                                  abs(A['error_px_all_pairs']['max'] or 0)), 0.0, res)
        check(f'identity {ax} misclassified', len(A['misclassified']), 0, res)
        check(f'identity {ax} axis constant px', A['axis_constant_px'], 0.0, res)
        check(f'identity {ax} found at place = drop|printer pairs', A['found_at_place'],
              A['by_class']['drop|printer']['pairs'], res)
        check(f'identity {ax} pairs and samples off the constant',
              [A[k] for k in ('off_constant_pairs_gt_quarter_cell', 'off_constant_pairs_gt_half_cell',
                              'off_constant_samples_gt_quarter_cell', 'off_constant_samples_gt_half_cell')],
              [0, 0, 0, 0], res)
        check(f'identity {ax} by_class pairs sum to found', sum(v['pairs'] for v in A['by_class'].values()),
              A['found'], res)
    J = ident['lines']['joints']
    check('identity joints missed + false', J['missed'] + J['false'], 0, res)
    check('identity joints found at place = found', J['found_at_place'], J['found'], res)
    lx = J['lab_lattice'].get('x_px', [])
    jr, *_ = compare_lines(Lb, Lb, joints_ref=lx)
    R = jr['joints_vs_ref']
    check('identity joints_vs_ref (lab x as the reference): found, missed, false, at place, max |dx|',
          (R['found'], R['missed'], R['false'], R['found_at_place'],
           max(abs(R['dx_px']['min'] or 0), abs(R['dx_px']['max'] or 0))), (len(lx), 0, 0, len(lx), 0.0), res)
    if 'pixels' in ident:
        P = ident['pixels']
        check('identity px same source = px', P['source_map']['same_source'], P['source_map']['px'], res)
        check('identity inserted one side only', P['type_totals']['blind_only'] + P['type_totals']['lab_only'], 0, res)
        if P['mean_abs_diff']:
            check('identity mean abs diff, all px', P['mean_abs_diff']['all']['max'] or 0, 0, res)
        if isinstance(P['consistency'], dict) and 'lab_tiff_vs_lab_copy' in P['consistency']:
            check('identity lab twin = copy rendering of its list (px differing)',
                  P['consistency']['lab_tiff_vs_lab_copy']['differ'], 0, res)
        check('identity same source inserted by one side only', P['source_map']['same_source_inserted_one'], 0, res)
        for ax in ('rows', 'cols'):
            for key in ('median_offset_over_lines', 'median_cumulative_width_diff_over_lines',
                        'median_offset_minus_cumulative_over_lines'):
                s = P['insertion_start_offsets'][ax][key]
                check(f'identity {ax} {key} max |median|', max(abs(s['min'] or 0), abs(s['max'] or 0)), 0.0, res)
        for t in ('blind_tiff', 'lab_tiff'):
            ch = P[t].get('checks')
            if ch:
                check(f'identity {t} sidecar checks (False ones)', [k for k, v in ch.items() if v is False], [], res)
    # the interpolation rule against an independent per-px loop
    sp = a.scan or Lb.get('scan')
    ref = []
    if sp and resolve(sp).exists():
        scan = lab('v2').Img(str(resolve(sp)))
        wp = Warp(Lb, lw)
        for name, (y0, x0, h, w) in reference_crops(wp):
            t0 = time.time()
            vals, flags = reference_interp(Lb, lw, scan, y0, x0, h, w)
            M = wp.maps(np.arange(y0, y0 + h), x0, x0 + w)
            r = wp.render(M, scan, 'interp')
            rec = {'crop': name, 'yxhw': [y0, x0, h, w], 'px': h * w,
                   'ref_row_only': int((flags == 1).sum()), 'ref_col': int((flags == 2).sum()),
                   'flags_differ': int(((flags == 2) != M['colins']).sum()
                                       + ((flags == 1) != (M['rowins'] & ~M['colins'])).sum()),
                   'values_differ': int((vals != r).any(2).sum()), 'time_s': time.time() - t0}
            ref.append(rec)
            check(f'reference interp, {name}: flags and values differing', rec['flags_differ'] + rec['values_differ'],
                  0, res)
            if name.startswith('closest'):
                check(f'reference interp, {name}: crop holds row-only and column inserted px',
                      rec['ref_row_only'] > 0 and rec['ref_col'] > 0, True, res)
    # the midpoint probe: a line moved past the midpoint toward its neighbour is missed + false
    probes = []
    for ax in ('rows', 'cols'):
        Pm, what_m = midpoint_probe(Lb, ax)
        lo, *_ = compare_lines(Pm, Lb)
        A = lo['axes'][ax]
        ids_l = {r['json_idx'] for r in A['missed_lines']}; ids_b = {r['json_idx'] for r in A['false_lines']}
        what_m.update(found=A['found'], missed=A['missed'], false=A['false'], missed_json_idx=sorted(ids_l),
                      false_json_idx=sorted(ids_b))
        probes.append(what_m)
        check(f'midpoint probe {ax}: missed, false, ids', (A['missed'], A['false'], sorted(ids_l), sorted(ids_b)),
              (1, 1, [what_m['moved_json_idx']], [what_m['moved_json_idx']]), res)
    # perturbed
    H, W = Lb['scan_shape_hw']
    Pl, exp, what = perturb(Lb, H, W)
    pp = pathlib.Path(str(a.out) + '.perturbed.lines.json')
    pp.write_text(json.dumps(Pl))
    a.blind_tiff = None
    a2 = copy.copy(a); a2.lab_tiff = a.lab_tiff
    pert = run_compare(Pl, Lb, a2, lw, lw)
    L_ = pert['lines']
    for ax in ('rows', 'cols'):
        A = L_['axes'][ax]
        for k in ('found', 'missed', 'false'):
            check(f'perturbed {ax} {k}', A[k], exp[ax][k], res)
        check(f'perturbed {ax} confusion', A['confusion_blindcls_x_labfamily'], exp[ax]['confusion'], res)
        check(f'perturbed {ax} axis constant px', A['axis_constant_px'], 0.0, res)
        check(f'perturbed {ax} found at place', A['found_at_place'], exp[ax]['found_at_place'], res)
        check(f'perturbed {ax} pairs off the constant by > p/4, > p/2',
              (A['off_constant_pairs_gt_quarter_cell'], A['off_constant_pairs_gt_half_cell']),
              (exp[ax]['shifted'], exp[ax]['shifted']), res)
        check(f'perturbed {ax} by_class pairs = confusion', {k: v['pairs'] for k, v in A['by_class'].items() if v['pairs']},
              exp[ax]['confusion'], res)
    check('perturbed misclassified', sum(len(L_['axes'][ax]['misclassified']) for ax in ('rows', 'cols')),
          exp['misclassified'], res)
    sh = [p for ax in ('rows', 'cols') for p in L_['axes'][ax]['pairs'] if abs(p['error_px']['median']) > 1e-9]
    check('perturbed pairs with nonzero error', len(sh), exp['shifted'], res)
    check('perturbed shifted pairs, error in lab cells (min over pairs)',
          round(min(p['error_lab_cells']['min'] for p in sh), 9) if sh else None, exp['shifted_pairs_cells'], res)
    check('perturbed shifted pairs, error in lab cells (max over pairs)',
          round(max(p['error_lab_cells']['max'] for p in sh), 9) if sh else None, exp['shifted_pairs_cells'], res)
    for k in ('found', 'missed', 'false'):
        check(f'perturbed joints {k}', L_['joints'][k], exp['joints'][k], res)
    return {'lab_warp': lw, 'identity': ident, 'perturbed': pert, 'perturbed_list': str(pp),
            'perturbation': what, 'expected': exp, 'reference_interp': ref, 'midpoint_probes': probes,
            'assertions': res,
            'all_ok': all(r['ok'] for r in res)}


# ------------------------------------------------------------------ report
def table(o, out=sys.stdout):
    def line(s):
        print(s, file=out)
    L = o['lines']
    line(f'lines (lab format {L["lab_format"]}):')
    line(f'  {"axis":5} {"lab":>5} {"blind":>6} {"found":>6} {"missed":>7} {"false":>6} {"thr px":>7} '
         f'{"med err px":>10} {"MAD":>6} {"min":>7} {"max":>7}  confusion (blind|lab)')
    for ax, A in L['axes'].items():
        e = A['error_px_all_pairs']
        f = lambda v: f'{v:7.3f}' if v is not None else '      -'
        line(f'  {ax:5} {A["lab_lines"]:5d} {A["blind_lines"]:6d} {A["found"]:6d} {A["missed"]:7d} {A["false"]:6d} '
             f'{A["pair_threshold_px"]:7.1f} {f(e["median"]):>10} {f(e["mad"])[1:]:>6} {f(e["min"])} {f(e["max"])}  '
             f'{A["confusion_blindcls_x_labfamily"]}')
        c = A['axis_constant_px']
        line(f'  {ax:5} axis constant {f(c).strip()} px; found at place {A["found_at_place"]}; pairs off it by > p/4 '
             f'{A["off_constant_pairs_gt_quarter_cell"]}, > p/2 {A["off_constant_pairs_gt_half_cell"]}; samples '
             f'{A["off_constant_samples_gt_quarter_cell"]}, {A["off_constant_samples_gt_half_cell"]} of '
             f'{A["off_constant_samples"]}; error domain fallback {A["error_domain_fallback_pairs"]}')
    J = L['joints']
    line(f'  joints: lab {J["lab_count"]} blind {J["blind_count"]} found {J["found"]} missed {J["missed"]} '
         f'false {J["false"]}; dx median {J["dx_px"]["median"]}; lattice lab '
         f'{J["lab_lattice"].get("spacing_px")} / {J["lab_lattice"].get("offset_px")}, blind '
         f'{J["blind_lattice"].get("spacing_px")} / {J["blind_lattice"].get("offset_px")}, blind own '
         f'{J["blind_lattice_own"].get("spacing_px")} / {J["blind_lattice_own"].get("offset_px")}; '
         f'found at place {J["found_at_place"]}')
    R = L.get('joints_vs_ref')
    if R:
        line(f'  joints vs ref: ref {R["ref_count"]} found {R["found"]} missed {R["missed"]} false {R["false"]} '
             f'at place {R["found_at_place"]}; dx median {R["dx_px"]["median"]}')
    P = o.get('pixels')
    if P:
        S = P['source_map']
        line(f'pixels: warps blind {P["blind_warp"]} lab {P["lab_warp"]}; out hw blind {P["blind_out_hw"]} '
             f'lab {P["lab_out_hw"]}; rows {P["rows"]["count"]} cols {P["columns"]}')
        line(f'  px {S["px"]}: same source {S["same_source"]}, off by 1 {S["diff1"]} (y {S["diff1_y_only"]}, '
             f'x {S["diff1_x_only"]}, both {S["diff1_both"]}), by 2 {S["diff2"]}, more {S["diff_more"]}')
        line(f'  inserted: {P["type_totals"]}')
        if P['mean_abs_diff']:
            line('  mean |diff|: ' + ', '.join(f'{k} {v["mean"]:.3f} ({v["px"]})' if v['px'] else f'{k} - (0)'
                                              for k, v in P['mean_abs_diff'].items()))
        line(f'  consistency: {P["consistency"]}')
        for ax in ('rows', 'cols'):
            s = P['insertion_start_offsets'][ax]['median_offset_over_lines']
            s2 = P['insertion_start_offsets'][ax]['median_offset_minus_cumulative_over_lines']
            line(f'  insertion start offset {ax}: lines {s["n"]}, median of medians {s["median"]}, '
                 f'min {s["min"]}, max {s["max"]}; less the cumulative width difference: median {s2["median"]}, '
                 f'min {s2["min"]}, max {s2["max"]}')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--blind-lines'); ap.add_argument('--lab-lines')
    ap.add_argument('--blind-tiff'); ap.add_argument('--lab-tiff')
    ap.add_argument('--scan', help='the scan, for the consistency checks (default: the lab list\'s scan)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--rows-sample', type=int, default=64)
    ap.add_argument('--crop', type=lambda s: tuple(int(v) for v in s.split(',')))
    ap.add_argument('--lab-warp', default='auto', choices=['auto', 'v1', 'v2'])
    ap.add_argument('--blind-warp', default='v2', choices=['v1', 'v2'])
    ap.add_argument('--lab-joints-ref', type=lambda s: [float(v) for v in s.split(',')], metavar='X1,X2,...',
                    help='reference joint x (px): the blind joints are also paired with these (lines.joints_vs_ref)')
    ap.add_argument('--self', dest='self_test', action='store_true')
    ap.add_argument('--make-fixture', metavar='LAB_V1.lines.json')
    a = ap.parse_args()
    t0 = time.time()
    if a.make_fixture:
        L1 = json.loads(resolve(a.make_fixture).read_text())
        F = make_fixture(L1)
        lab('v2').Lines(F)                   # the lab's Lines must accept it
        pathlib.Path(a.out).write_text(json.dumps(F))
        print(f'fixture: {a.out} ({len(F["rows"]["lines"])} rows, {len(F["cols"]["lines"])} cols, '
              f'{len(F["joints"]["lines"])} joints); lab Lines accepts it, out shape {lab("v2").Lines(F).out_shape()}')
        return 0
    Lb = json.loads(resolve(a.lab_lines).read_text())
    if a.self_test:
        o = self_tests(a, Lb)
        o['args'] = vars(a)
        o['wall_s'] = time.time() - t0
        o['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        pathlib.Path(a.out).write_text(json.dumps(jsonable(o), indent=1))
        print('== identity'); table(o['identity'])
        print('== perturbed'); table(o['perturbed'])
        bad = [r for r in o['assertions'] if not r['ok']]
        print(f'assertions: {len(o["assertions"]) - len(bad)} of {len(o["assertions"])} hold')
        for r in bad:
            print(f'  FAILED {r["check"]}: expected {r["expected"]}, got {r["got"]}')
        print(f'wrote {a.out} ({o["wall_s"]:.1f} s)')
        return 0 if not bad else 1
    B = json.loads(resolve(a.blind_lines).read_text())
    o = run_compare(B, Lb, a, a.blind_warp, pick_warp(Lb, a.lab_warp))
    o['args'] = vars(a)
    o['blind_list_sha256'] = hashlib.sha256(resolve(a.blind_lines).read_bytes()).hexdigest()
    o['lab_list_sha256'] = hashlib.sha256(resolve(a.lab_lines).read_bytes()).hexdigest()
    o['wall_s'] = time.time() - t0
    o['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    pathlib.Path(a.out).write_text(json.dumps(jsonable(o), indent=1))
    table(o)
    print(f'wrote {a.out} ({o["wall_s"]:.1f} s)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
