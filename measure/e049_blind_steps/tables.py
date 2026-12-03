"""tables.py -- the README's tables of measure/e049_blind_steps, printed from the json files.

Run from the project root:

    PYTHONPATH=src:. env/bin/python -m measure.e049_blind_steps.tables \
        --dir scratch/e049-blind --out scratch/e049-blind/tables.md \
        [--json scratch/e049-blind/tables.json] [--check]

Every number printed is read from a file at run time (or is a sum, difference or ratio of such
numbers, said where it is one); none is typed here.  A value absent from its file prints as
'not in the file'; a value present as null prints as '-'.

The scans are whatever is present in --dir: every name SCAN of the form stage5-cmy8-{2400,1200}-pN
that has at least one of SCAN.blind.lines.json (blind.py), SCAN.compare.json (compare.py),
SCAN.blind.tiff.json and SCAN.blind.tiff.sha256 (repair.py).  One row per scan, 2400 p1..p7 then
1200 p1..p7.  No TIFF is opened: sizes come from the json files.

Read-only, for the lab-side numbers only: the lab's line list of each scan
(scratch/e049/runs/machine-1/SCAN-reinserted.lines.json, version 2; for 2400-p7 the version-1 list
scratch/typed-11-11/dots-2400/reinsert/lines-p7.json, the list compare.py compares that scan
against) and the lab twin's sidecar (scratch/typed-11-11/SCAN-reinserted.tiff.json).

For the joints of 2400-p7, whose lab list (v1) carries no joint x of its own kind, a reference:
for each k the median over scratch/e049/runs/machine-1/stage5-cmy8-2400-p{1..6}-reinserted.lines.json
of joints.lines[k].x_px, computed here (reference_joints_x), written into tables.json and printed
in T3's caption; the dx against it is compare.py's lines.joints_vs_ref (compare.py
--lab-joints-ref), never computed here.

The keys read from SCAN.compare.json (compare.py, run_compare):
  lines.axes.{rows,cols}: lab_lines, blind_lines, found, found_at_place, missed, false,
    lab_cell_px, pair_threshold_px, pair_threshold_cells, axis_constant_px,
    off_constant_pairs_gt_{quarter,half}_cell, off_constant_samples,
    off_constant_samples_gt_{quarter,half}_cell, error_domain_fallback_pairs,
    error_px_all_pairs, error_lab_cells_all_pairs, pair_median_error_px (each a stats dict:
    n, median, mad, min, max; pooled over all pairs, in tables.json only),
    by_class['drop|printer'].{pairs, error_px_all_pairs, error_lab_cells_all_pairs,
    pair_median_error_px} (the ones T2 prints), confusion_blindcls_x_labfamily, misclassified,
    missed_lines, false_lines;
  lines.joints: lab_count, blind_count, found, found_at_place, missed, false, dx_px, pairs,
    lab_lattice, blind_lattice (both on the lab's k base), blind_lattice_own (the blind joints on
    their own base);
  lines.joints_vs_ref (when compare.py was given --lab-joints-ref): ref_x_px, found, missed,
    false, found_at_place, dx_px, pairs;
  lines.blind_cols_joint_lines_also_in_joints (the blind lines compare.py counts once);
  lab_list_sha256, blind_list_sha256;
  pixels (compare_pixels, present only when compare.py was given TIFFs or a crop):
    blind_warp, lab_warp, blind_out_hw, lab_out_hw, rows.count, rows.mode, columns,
    source_map.{px, same_source, diff1, diff1_y_only, diff1_x_only, diff1_both, diff2, diff_more},
    type_totals.{blind_inserted, lab_inserted, inserted_both, blind_only, lab_only},
    source_map.{same_source_and_inserted_both, same_source_inserted_one},
    mean_abs_diff.{inserted_both, inserted_blind_only, inserted_lab_only,
      same_source_inserted_neither, same_source_and_inserted_both, diff_source_inserted_neither}
      .{px, mean, max},
    insertion_start_offsets.{rows,cols}.{median_offset_over_lines,
      median_offset_minus_cumulative_over_lines} (stats dicts),
    consistency.

--check: the reconciliations are always listed at the end of the markdown; with --check a failed
one makes the exit status 1.  A reconciliation whose inputs are absent is listed as 'not run'.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
import time
from typing import Any, Callable

REPO = pathlib.Path(__file__).resolve().parents[2]
LAB_V2_DIR = 'scratch/e049/runs/machine-1'
LAB_V1_LIST_2400_P7 = 'scratch/typed-11-11/dots-2400/reinsert/lines-p7.json'
LAB_TWIN_DIR = 'scratch/typed-11-11'
REF_JOINTS_SCAN = 'stage5-cmy8-2400-p7'
REF_JOINTS_PAGES = (1, 2, 3, 4, 5, 6)
SCAN_RE = re.compile(r'^stage5-cmy8-(2400|1200)-p(\d+)$')
SUFFIXES = {'lines': '.blind.lines.json', 'compare': '.compare.json',
            'sidecar': '.blind.tiff.json', 'sha': '.blind.tiff.sha256'}
DPI_ORDER = {'2400': 0, '1200': 1}
AXES = ('rows', 'cols')
REL_TOL = 1e-9


class Absent:
    """A value its file does not carry."""

    def __repr__(self) -> str:
        return 'not in the file'


ABSENT = Absent()
NOT_IN_FILE = 'not in the file'


def get(o: Any, *path: Any) -> Any:
    """o[path[0]][path[1]]..., ABSENT where a key or the file is missing."""
    for p in path:
        if isinstance(o, dict) and p in o:
            o = o[p]
        elif isinstance(o, list) and isinstance(p, int) and -len(o) <= p < len(o):
            o = o[p]
        else:
            return ABSENT
    return o


def num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def fmt(v: Any, nd: int = 3, sep: str = ', ') -> str:
    """A value as markdown cell text; sep joins a list of numbers (' x ' for a size)."""
    if isinstance(v, Absent):
        return NOT_IN_FILE
    if v is None:
        return '-'
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f'{v:.{nd}f}'
    if isinstance(v, (list, tuple)):
        if not v:
            return 'none'
        if all(num(x) for x in v):
            return sep.join(fmt(x, nd) for x in v)
        return ', '.join(fmt(x, nd) for x in v)
    if isinstance(v, dict):
        return ', '.join(f'{str(k).replace("|", chr(92) + "|")} {fmt(x, nd)}' for k, x in v.items())
    return str(v).replace('|', '\\|')


def jsonable(v: Any) -> Any:
    if isinstance(v, Absent):
        return NOT_IN_FILE
    if isinstance(v, dict):
        return {str(k): jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [jsonable(x) for x in v]
    return v


def mul(a: Any, b: Any) -> Any:
    return a * b if num(a) and num(b) else ABSENT


def div(a: Any, b: Any) -> Any:
    return a / b if num(a) and num(b) and b != 0 else ABSENT


def add(*vs: Any) -> Any:
    return sum(vs) if all(num(v) for v in vs) else ABSENT


def pct(a: Any, b: Any) -> Any:
    return 100.0 * a / b if num(a) and num(b) and b else ABSENT


def close(a: Any, b: Any) -> bool:
    return abs(a - b) <= REL_TOL * max(1.0, abs(a), abs(b))


# ------------------------------------------------------------------ the files
def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''):
            h.update(b)
    return h.hexdigest()


def read_json(p: pathlib.Path) -> Any:
    return json.loads(p.read_text()) if p.is_file() else ABSENT


def lab_list_path(dpi: str, page: int) -> pathlib.Path:
    if dpi == '2400' and page == 7:
        return REPO / LAB_V1_LIST_2400_P7
    return REPO / LAB_V2_DIR / f'stage5-cmy8-{dpi}-p{page}-reinserted.lines.json'


def lab_twin_sidecar_path(dpi: str, page: int) -> pathlib.Path:
    return REPO / LAB_TWIN_DIR / f'stage5-cmy8-{dpi}-p{page}-reinserted.tiff.json'


def median(v: list[float]) -> float:
    xs = sorted(v)
    n = len(xs)
    return xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2])


def reference_joints_x() -> dict[str, Any]:
    """The reference joints for 2400-p7: for each k, the median over the v2 lab lists of 2400-p1..p6
    of joints.lines[k].x_px.  ABSENT x_px when a list is missing or the lists' joint counts differ."""
    paths = [REPO / LAB_V2_DIR / f'stage5-cmy8-2400-p{n}-reinserted.lines.json' for n in REF_JOINTS_PAGES]
    files = [str(p.relative_to(REPO)) for p in paths]
    per: list[list[float]] = []
    for p in paths:
        js = get(read_json(p), 'joints', 'lines')
        if isinstance(js, Absent):
            return {'x_px': ABSENT, 'from': files, 'why': f'{p.relative_to(REPO)}: no joints.lines'}
        per.append([float(j['x_px']) for j in js])
    counts = sorted({len(v) for v in per})
    if len(counts) != 1:
        return {'x_px': ABSENT, 'from': files, 'why': f'joint counts differ: {counts}'}
    return {'x_px': [median([v[k] for v in per]) for k in range(counts[0])], 'from': files,
            'rule': 'for each k the median of joints.lines[k].x_px over the files'}


def find_scans(d: pathlib.Path) -> list[tuple[str, str, int]]:
    names: set[str] = set()
    for f in d.iterdir():
        for suf in SUFFIXES.values():
            if f.is_file() and f.name.endswith(suf):
                stem = f.name[:-len(suf)]
                if SCAN_RE.match(stem):
                    names.add(stem)
    out = []
    for n in names:
        m = SCAN_RE.match(n)
        assert m is not None
        out.append((n, m.group(1), int(m.group(2))))
    return sorted(out, key=lambda t: (DPI_ORDER[t[1]], t[2]))


class Scan:
    """The files of one scan, read once."""

    def __init__(self, d: pathlib.Path, name: str, dpi: str, page: int) -> None:
        self.name, self.dpi, self.page = name, dpi, page
        self.paths = {k: d / (name + suf) for k, suf in SUFFIXES.items()}
        self.B = read_json(self.paths['lines'])
        self.C = read_json(self.paths['compare'])
        self.S = read_json(self.paths['sidecar'])
        sp = self.paths['sha']
        self.sha_line: Any = sp.read_text().split() if sp.is_file() else ABSENT
        self.lab_path = lab_list_path(dpi, page)
        self.L = read_json(self.lab_path)
        self.twin_path = lab_twin_sidecar_path(dpi, page)
        self.T = read_json(self.twin_path)
        self.lab_v1 = (not isinstance(self.L, Absent)) and 'joints' not in self.L
        self.sha = {'lines': sha256_file(self.paths['lines']) if self.paths['lines'].is_file() else ABSENT,
                    'lab': sha256_file(self.lab_path) if self.lab_path.is_file() else ABSENT}
        self.CL = get(self.C, 'lines')
        self.P = get(self.C, 'pixels')

    def rel(self, p: pathlib.Path) -> str:
        try:
            return str(p.relative_to(REPO))
        except ValueError:
            return str(p)

    # the lab's numbers, by list version
    def lab_printer_count(self, ax: str) -> Any:
        if isinstance(self.L, Absent):
            return ABSENT
        if self.lab_v1 and ax == 'cols':
            ls = get(self.L, 'cols', 'lines')
            return ABSENT if isinstance(ls, Absent) else sum(1 for l in ls if not l.get('wandering'))
        return get(self.L, ax, 'count')

    def lab_joint_x(self) -> Any:
        """The lab's joints' x: v2 joints.lines[].x_px; v1 the median x of each wandering column line
        (as compare.py takes it)."""
        if isinstance(self.L, Absent):
            return ABSENT
        if self.lab_v1:
            ls = get(self.L, 'cols', 'lines')
            if isinstance(ls, Absent):
                return ABSENT
            out = []
            for l in ls:
                if l.get('wandering'):
                    xs = sorted(p[1] for p in l['points'])
                    n = len(xs)
                    out.append(xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2]))
            return out
        js = get(self.L, 'joints', 'lines')
        return ABSENT if isinstance(js, Absent) else [j['x_px'] for j in js]

    def lab_joint_count(self) -> Any:
        if self.lab_v1:
            x = self.lab_joint_x()
            return len(x) if isinstance(x, list) else ABSENT
        return get(self.L, 'joints', 'count')

    def lab_lines_total(self, ax: str) -> Any:
        """Every lab line on an axis as compare.py reads it: rows / cols lines, plus joints.lines on
        cols for a v2 list."""
        ls = get(self.L, ax, 'lines')
        if isinstance(ls, Absent):
            return ABSENT
        n = len(ls)
        if ax == 'cols' and not self.lab_v1:
            js = get(self.L, 'joints', 'lines')
            n = add(n, len(js) if isinstance(js, list) else ABSENT)
        return n


# ------------------------------------------------------------------ tables
Row = dict[str, Any]


def t1(s: Scan) -> Row:
    B, L = s.B, s.L
    r: Row = {'scan_file': get(B, 'scan'), 'scan_hw': get(B, 'scan_shape_hw'),
              'resolution_tag_dpi': get(B, 'resolution_tag_dpi'), 'lab_list': s.rel(s.lab_path),
              'lab_list_version': ABSENT if isinstance(L, Absent) else ('v1' if s.lab_v1 else 'v2')}
    for ax in AXES:
        r[f'blind_pitch_{ax}_px'] = get(B, 'pitch', ax, 'device_pitch_segments_px')
        r[f'blind_pitch_z2_{ax}_px'] = get(B, 'pitch', ax, 'device_pitch_z2_px')
        r[f'blind_pitch_lines_{ax}_px'] = get(B, 'pitch', ax, 'device_pitch_lines_px')
        r[f'blind_dpi_{ax}'] = get(B, 'pitch', ax, 'implied_dpi_for_600dpi_dots')
        r[f'lab_pitch_{ax}_px'] = mul(2, get(L, ax, 'w_px_per_dot'))
        r[f'blind_lines_{ax}'] = get(B, ax, 'count')
        r[f'lab_lines_{ax}'] = s.lab_printer_count(ax)
    r['blind_joints'] = get(B, 'joints', 'count')
    r['lab_joints'] = s.lab_joint_count()
    r['blind_joint_lattice_own'] = {k: get(B, 'joints', 'lattice', k) for k in ('spacing_px', 'offset_px', 'rms_px')}
    r['lab_joint_lattice_own'] = ({k: ABSENT for k in ('spacing_px', 'offset_px', 'rms_px')} if s.lab_v1 else
                                  {k: get(L, 'joints', 'lattice', k) for k in ('spacing_px', 'offset_px', 'rms_px')})
    for side in ('blind', 'lab'):
        r[f'{side}_joint_lattice_compare'] = {k: get(s.CL, 'joints', f'{side}_lattice', k)
                                              for k in ('spacing_px', 'offset_px', 'rms_px')}
    r['blind_joint_lattice_own_by_compare'] = {k: get(s.CL, 'joints', 'blind_lattice_own', k)
                                               for k in ('spacing_px', 'offset_px', 'rms_px')}
    r['detector_runtime_s'] = get(B, 'runtime_s')
    return r


def t2(s: Scan) -> dict[str, Row]:
    out: dict[str, Row] = {}
    for ax in AXES:
        A = get(s.CL, 'axes', ax)
        cell = get(A, 'lab_cell_px')
        e = {k: get(A, 'error_px_all_pairs', k) for k in ('n', 'median', 'mad', 'min', 'max')}
        r: Row = {k: get(A, k) for k in ('lab_lines', 'blind_lines', 'found', 'found_at_place', 'missed', 'false',
                                         'pair_threshold_px', 'pair_threshold_cells', 'axis_constant_px',
                                         'off_constant_pairs_gt_quarter_cell', 'off_constant_pairs_gt_half_cell',
                                         'off_constant_samples', 'off_constant_samples_gt_quarter_cell',
                                         'off_constant_samples_gt_half_cell', 'error_domain_fallback_pairs')}
        r['lab_cell_px'] = cell
        # pooled over all pairs: tables.json only
        r['error_px'] = e
        r['error_cells'] = {k: div(e[k], cell) for k in ('median', 'mad', 'min', 'max')}
        r['pair_median_error_px'] = {k: get(A, 'pair_median_error_px', k) for k in ('n', 'median', 'mad', 'min', 'max')}
        # the drop|printer class: what T2 prints
        D = get(A, 'by_class', 'drop|printer')
        de = {k: get(D, 'error_px_all_pairs', k) for k in ('n', 'median', 'mad', 'min', 'max')}
        r['drop_printer'] = {'pairs': get(D, 'pairs'), 'error_px': de,
                             'error_cells': {k: div(de[k], cell) for k in ('median', 'mad', 'min', 'max')},
                             'pair_median_error_px': {k: get(D, 'pair_median_error_px', k)
                                                      for k in ('n', 'median', 'mad', 'min', 'max')}}
        bc = get(A, 'by_class')
        r['by_class_pairs'] = bc if isinstance(bc, Absent) else {k: get(v, 'pairs') for k, v in bc.items()}
        r['confusion'] = get(A, 'confusion_blindcls_x_labfamily')
        mis = get(A, 'misclassified')
        r['misclassified'] = mis if isinstance(mis, Absent) else [
            {'lab_id': get(m, 'lab', 'id'), 'lab_index': get(m, 'lab', 'index'), 'lab_family': get(m, 'lab', 'family'),
             'blind_id': get(m, 'blind', 'id'), 'blind_cls': get(m, 'blind', 'cls')} for m in mis]
        ms = get(A, 'missed_lines')
        r['missed_lines'] = ms if isinstance(ms, Absent) else [
            {'lab_id': get(m, 'id'), 'lab_index': get(m, 'index'), 'family': get(m, 'family'),
             'median_position_px': get(m, 'median_position_px')} for m in ms]
        fs = get(A, 'false_lines')
        r['false_lines'] = fs if isinstance(fs, Absent) else [
            {'blind_id': get(m, 'id'), 'cls': get(m, 'cls'), 'median_position_px': get(m, 'median_position_px')}
            for m in fs]
        out[ax] = r
    return out


def t3(s: Scan, ref: dict[str, Any] | None = None) -> Row:
    J = get(s.CL, 'joints')
    r: Row = {k: get(J, k) for k in ('lab_count', 'blind_count', 'found', 'found_at_place', 'missed', 'false')}
    r['dx_px'] = {k: get(J, 'dx_px', k) for k in ('n', 'median', 'mad', 'min', 'max')}
    V = get(s.CL, 'joints_vs_ref')
    r['vs_ref'] = {k: get(V, k) for k in ('ref_count', 'found', 'found_at_place', 'missed', 'false', 'ref_x_px')}
    r['vs_ref']['dx_px'] = {k: get(V, 'dx_px', k) for k in ('n', 'median', 'mad', 'min', 'max')}
    vp = get(V, 'pairs')
    dx_ref = {} if isinstance(vp, Absent) else {p['blind_id']: p['dx_px'] for p in vp}
    r['reference_computed'] = ref if ref is not None else ABSENT
    pairs = get(J, 'pairs')
    r['pairs'] = pairs if isinstance(pairs, Absent) else [
        dict({k: get(p, k) for k in ('lab_id', 'blind_id', 'lab_x_px', 'blind_x_px', 'dx_px', 'lab_loss_px',
                                     'blind_loss_px', 'blind_width_px')},
             dx_ref_px=ABSENT if isinstance(vp, Absent) else dx_ref.get(p['blind_id'], None)) for p in pairs]
    # the joints left unpaired: the x of each lattice's list less the paired x (exact, same file)
    for side in ('lab', 'blind'):
        xs = get(J, f'{side}_lattice', 'x_px')
        if isinstance(xs, Absent) or isinstance(pairs, Absent):
            r[f'unpaired_{side}_x_px'] = ABSENT
        else:
            used = [p[f'{side}_x_px'] for p in pairs]
            left = list(xs)
            for u in used:
                if u in left:
                    left.remove(u)
            r[f'unpaired_{side}_x_px'] = left
    return r


def t4(s: Scan) -> Row:
    S = s.S
    r: Row = {'output_hw': get(S, 'full_output_hw'), 'scan_hw': get(S, 'scan_shape_hw'),
              'rows_px': get(S, 'inserted_rows_px'), 'printer_cols_px': get(S, 'inserted_cols_px_printer'),
              'joint_px': get(S, 'inserted_cols_px_joints'), 'mode': get(S, 'mode'), 'warp': get(S, 'warp'),
              'lab_twin_hw': get(s.T, 'full_output_hw'), 'lab_rows_px': get(s.T, 'inserted_rows_px'),
              'lab_cols_px': (get(s.T, 'inserted_cols_px') if not isinstance(get(s.T, 'inserted_cols_px'), Absent)
                              else add(get(s.T, 'inserted_cols_px_printer'), get(s.T, 'inserted_cols_px_joints'))),
              'sha256': get(s.sha_line, 0), 'sidecar_sha256': get(S, 'sha256'),
              'repair_runtime_s': get(S, 'runtime_s')}
    a, b = r['sha256'], r['sidecar_sha256']
    r['sha256_equals_sidecar'] = (a == b) if isinstance(a, str) and isinstance(b, str) else ABSENT
    return r


MAD_KEYS = ('inserted_both', 'inserted_blind_only', 'inserted_lab_only', 'same_source_inserted_neither',
            'same_source_and_inserted_both', 'diff_source_inserted_neither')


def t5(s: Scan) -> Row:
    P = s.P
    if isinstance(P, Absent):
        return {'pixels': ABSENT}
    r: Row = {'warps': [get(P, 'blind_warp'), get(P, 'lab_warp')], 'blind_out_hw': get(P, 'blind_out_hw'),
              'lab_out_hw': get(P, 'lab_out_hw'), 'rows': get(P, 'rows', 'count'), 'rows_mode': get(P, 'rows', 'mode'),
              'columns': get(P, 'columns')}
    r['source_map'] = {k: get(P, 'source_map', k) for k in ('px', 'same_source', 'diff1', 'diff1_y_only',
                                                             'diff1_x_only', 'diff1_both', 'diff2', 'diff_more',
                                                             'same_source_and_inserted_both',
                                                             'same_source_inserted_one')}
    r['type_totals'] = {k: get(P, 'type_totals', k) for k in ('blind_inserted', 'lab_inserted', 'inserted_both',
                                                               'blind_only', 'lab_only')}
    M = get(P, 'mean_abs_diff')
    r['mean_abs_diff'] = {k: {f: get(M, k, f) for f in ('px', 'mean', 'max')} for k in MAD_KEYS}
    r['insertion_start_offset'] = {ax: {k: get(P, 'insertion_start_offsets', ax, 'median_offset_over_lines', k)
                                        for k in ('n', 'median', 'mad', 'min', 'max')} for ax in AXES}
    r['offset_minus_cumulative'] = {ax: {k: get(P, 'insertion_start_offsets', ax,
                                                'median_offset_minus_cumulative_over_lines', k)
                                         for k in ('n', 'median', 'mad', 'min', 'max')} for ax in AXES}
    r['consistency'] = get(P, 'consistency')
    return r


def t6(s: Scan) -> Row:
    B = s.B
    r: Row = {}
    for ax in AXES:
        u = get(B, 'unclassified', ax)
        r[f'unclassified_{ax}'] = u if isinstance(u, Absent) else [
            {'pos_px': get(e, 'pos_px'), 'loss_px': get(e, 'loss_px'), 'bands': get(e, 'bands'),
             'support_pooled': get(e, 'support_pooled'), 'why': get(e, 'why')} for e in u]
        o = get(B, ax, 'other_lattice_frame_lines')
        r[f'other_lattice_frame_{ax}'] = o if isinstance(o, Absent) else [
            {'u_px': get(e, 'u_px'), 'step_px': get(e, 'step_px'), 'bands_measured': get(e, 'bands_measured'),
             'support_pooled': get(e, 'support_pooled'), 'why': get(e, 'why')} for e in o]
    return r


# ------------------------------------------------------------------ reconciliations
Check = dict[str, Any]


def checks(s: Scan, T: dict[str, Any]) -> list[Check]:
    res: list[Check] = []

    def ck(name: str, f: Callable[[], tuple[Any, str]]) -> None:
        try:
            ok, detail = f()
        except (KeyError, TypeError, IndexError) as e:
            ok, detail = None, f'not run: {type(e).__name__} {e}'
        res.append({'scan': s.name, 'check': name, 'ok': ok, 'detail': detail})

    def need(*vs: Any) -> bool:
        return all(not isinstance(v, Absent) for v in vs)

    for ax in AXES:
        r = T['T2'][ax]

        def c1(r: Row = r) -> tuple[Any, str]:
            if not need(r['found'], r['missed'], r['lab_lines']):
                return None, 'not run: compare.json absent or incomplete'
            return r['found'] + r['missed'] == r['lab_lines'], f'{r["found"]} + {r["missed"]} vs {r["lab_lines"]}'
        ck(f'{ax}: found + missed = lab lines', c1)

        def c2(r: Row = r) -> tuple[Any, str]:
            if not need(r['found'], r['false'], r['blind_lines']):
                return None, 'not run: compare.json absent or incomplete'
            return r['found'] + r['false'] == r['blind_lines'], f'{r["found"]} + {r["false"]} vs {r["blind_lines"]}'
        ck(f'{ax}: found + false = blind lines', c2)

        def c3(ax: str = ax) -> tuple[Any, str]:
            a, b = s.lab_lines_total(ax), get(s.CL, 'axes', ax, 'lab_lines')
            if not need(a, b):
                return None, 'not run: lab list or compare.json absent'
            how = 'rows.lines' if ax == 'rows' else ('cols.lines' if s.lab_v1 else 'cols.lines + joints.lines')
            return a == b, f'lab list {how} {a} vs compare.json {b}'
        ck(f'{ax}: lab lines in the lab list = compare.json lab_lines', c3)

        def c4(ax: str = ax) -> tuple[Any, str]:
            ls, b = get(s.B, ax, 'lines'), get(s.CL, 'axes', ax, 'blind_lines')
            if not need(ls, b):
                return None, 'not run: lines json or compare.json absent'
            n = len(ls)
            how = f'{ax}.lines'
            if ax == 'cols':
                js = get(s.B, 'joints', 'lines')
                dup = get(s.CL, 'blind_cols_joint_lines_also_in_joints')
                if not need(js, dup):
                    return None, 'not run: joints.lines or the dedupe list absent'
                n = n + len(js) - len(dup)
                how = 'cols.lines + joints.lines - counted once'
            return n == b, f'lines json {how} {n} vs compare.json {b}'
        ck(f'{ax}: blind lines in the lines json = compare.json blind_lines', c4)

        def c5(r: Row = r, ax: str = ax) -> tuple[Any, str]:
            c = get(s.CL, 'axes', ax, 'error_lab_cells_all_pairs')
            if not need(c, r['lab_cell_px']):
                return None, 'not run: compare.json absent'
            bad = [k for k in ('median', 'mad', 'min', 'max')
                   if not (r['error_cells'][k] is ABSENT or get(c, k) is None or close(r['error_cells'][k], get(c, k)))]
            return not bad, 'error_px_all_pairs / lab_cell_px = error_lab_cells_all_pairs' + (f'; differ: {bad}' if bad else '')
        ck(f'{ax}: error in cells = error px / lab cell', c5)

        def c5b(r: Row = r, ax: str = ax) -> tuple[Any, str]:
            c = get(s.CL, 'axes', ax, 'by_class', 'drop|printer', 'error_lab_cells_all_pairs')
            if not need(c, r['lab_cell_px']):
                return None, 'not run: compare.json absent or without by_class'
            ec = r['drop_printer']['error_cells']
            bad = [k for k in ('median', 'mad', 'min', 'max')
                   if not (ec[k] is ABSENT or get(c, k) is None or close(ec[k], get(c, k)))]
            return not bad, ('by_class drop|printer error_px_all_pairs / lab_cell_px = its error_lab_cells_all_pairs'
                             + (f'; differ: {bad}' if bad else ''))
        ck(f'{ax}: drop|printer error in cells = error px / lab cell', c5b)

        def c7(r: Row = r) -> tuple[Any, str]:
            a, b, n = r['found_at_place'], r['off_constant_pairs_gt_quarter_cell'], r['drop_printer']['pairs']
            if not need(a, b, n):
                return None, 'not run: compare.json absent or without the axis constant'
            return a + b == n, f'{a} + {b} vs drop|printer pairs {n}'
        ck(f'{ax}: found at place + pairs off by > p/4 = drop|printer pairs', c7)

        def c8(r: Row = r) -> tuple[Any, str]:
            bc, f = r['by_class_pairs'], r['found']
            if not need(bc, f):
                return None, 'not run: compare.json absent or without by_class'
            n = sum(v for v in bc.values() if num(v))
            return n == f, f'sum of by_class pairs {n} vs found {f}'
        ck(f'{ax}: by_class pairs sum to found', c8)

        def c6(ax: str = ax) -> tuple[Any, str]:
            p, d = get(s.B, 'pitch', ax, 'device_pitch_segments_px'), get(s.B, 'pitch', ax, 'implied_dpi_for_600dpi_dots')
            if not need(p, d):
                return None, 'not run: pitch absent'
            return close(600 * p / 2, d), f'600 * {p:.6f} / 2 vs {d:.6f}'
        ck(f'{ax}: implied dpi = 600 * device pitch / 2', c6)

    def j1() -> tuple[Any, str]:
        r = T['T3']
        if not need(r['found'], r['missed'], r['false'], r['lab_count'], r['blind_count']):
            return None, 'not run: compare.json absent'
        ok = r['found'] + r['missed'] == r['lab_count'] and r['found'] + r['false'] == r['blind_count']
        return ok, (f'{r["found"]} + {r["missed"]} vs {r["lab_count"]}; '
                    f'{r["found"]} + {r["false"]} vs {r["blind_count"]}')
    ck('joints: found + missed = lab, found + false = blind', j1)

    def j2() -> tuple[Any, str]:
        a, b = s.lab_joint_count(), T['T3']['lab_count']
        if not need(a, b):
            return None, 'not run: lab list or compare.json absent'
        return a == b, f'lab list {a} vs compare.json {b}'
    ck('joints: lab count in the lab list = compare.json lab_count', j2)

    def j3() -> tuple[Any, str]:
        ref = T['T3']['reference_computed']
        b = T['T3']['vs_ref']['ref_x_px']
        if isinstance(ref, Absent) or isinstance(get(ref, 'x_px'), Absent):
            return None, 'not run: no reference computed for this scan'
        if isinstance(b, Absent):
            return None, 'not run: compare.json has no joints_vs_ref'
        a = ref['x_px']
        # run_all.sh passes the reference rounded to three decimals
        ok = len(a) == len(b) and all(abs(float(x) - float(y)) <= 0.0015 for x, y in zip(a, b))
        return ok, f'computed {fmt(a, 2)} vs compare.json {fmt(b, 2)} (equal within 0.0015 px)'
    ck('joints: the reference computed here = compare.json joints_vs_ref.ref_x_px', j3)

    def s1() -> tuple[Any, str]:
        r = T['T4']
        if not need(r['sha256'], r['sidecar_sha256']):
            return None, 'not run: .sha256 or sidecar absent'
        name = get(s.sha_line, 1)
        ok = r['sha256'] == r['sidecar_sha256'] and name == s.name + '.blind.tiff'
        return ok, f'.sha256 names {fmt(name)}; equal to the sidecar: {r["sha256"] == r["sidecar_sha256"]}'
    ck('blind tiff sha256 in .sha256 = the sidecar\'s', s1)

    def s2() -> tuple[Any, str]:
        r = T['T4']
        if not need(r['output_hw'], r['scan_hw'], r['rows_px'], r['printer_cols_px'], r['joint_px']):
            return None, 'not run: sidecar absent or incomplete'
        h = r['scan_hw'][0] + r['rows_px']
        w = r['scan_hw'][1] + r['printer_cols_px'] + r['joint_px']
        return [h, w] == list(r['output_hw']), (f'{r["scan_hw"][0]} + {r["rows_px"]} = {h}, '
                                                f'{r["scan_hw"][1]} + {r["printer_cols_px"]} + {r["joint_px"]} = {w} '
                                                f'vs {fmt(r["output_hw"], sep=" x ")}')
    ck('output h = scan h + rows px; output w = scan w + printer cols px + joint px', s2)

    def s3() -> tuple[Any, str]:
        a, b = get(s.S, 'scan_shape_hw'), get(s.B, 'scan_shape_hw')
        if not need(a, b):
            return None, 'not run: sidecar or lines json absent'
        return list(a) == list(b), f'sidecar {fmt(a, sep=" x ")} vs lines json {fmt(b, sep=" x ")}'
    ck('scan size in the sidecar = in the lines json', s3)

    def h1() -> tuple[Any, str]:
        a, b = get(s.B, 'scan_sha256'), get(s.L, 'scan_sha256')
        if isinstance(s.L, Absent):
            return None, 'not run: lab list absent'
        if isinstance(b, Absent):
            return None, f'not run: the lab list carries no scan_sha256 (lines json: {fmt(a)})'
        return a == b, f'{a} vs {b}'
    ck('lines json scan_sha256 = the lab list\'s', h1)

    def h2() -> tuple[Any, str]:
        a, b = get(s.B, 'scan'), get(s.L, 'scan')
        if not need(a, b):
            return None, 'not run: lines json or lab list absent'
        return a == b, f'{a} vs {b}'
    ck('lines json scan path = the lab list\'s scan path', h2)

    def h3() -> tuple[Any, str]:
        a, b = s.sha['lab'], get(s.C, 'lab_list_sha256')
        if not need(a, b):
            return None, 'not run: lab list or compare.json absent'
        return a == b, f'{s.rel(s.lab_path)} {a[:12]} vs compare.json {b[:12]}'
    ck('the lab list read here is the one compare.json compared against (sha256)', h3)

    def h4() -> tuple[Any, str]:
        a, b, c = s.sha['lines'], get(s.C, 'blind_list_sha256'), get(s.S, 'lines_sha256')
        if not need(a):
            return None, 'not run: lines json absent'
        parts, ok = [], True
        for nm, v in (('compare.json', b), ('sidecar', c)):
            if isinstance(v, Absent):
                parts.append(f'{nm} absent')
            else:
                parts.append(f'{nm} {"equal" if v == a else "DIFFERS"}')
                ok = ok and v == a
        if isinstance(b, Absent) and isinstance(c, Absent):
            return None, 'not run: compare.json and sidecar absent'
        return ok, f'lines json {a[:12]}: ' + ', '.join(parts)
    ck('the lines json read here is the one compare.json and the repair used (sha256)', h4)
    return res


# ------------------------------------------------------------------ markdown
def table(head: list[str], rows: list[list[str]]) -> list[str]:
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(r) + ' |' for r in rows]
    return out


def st(d: Any, keys: tuple[str, ...] = ('median', 'mad', 'min', 'max'), nd: int = 3) -> str:
    if isinstance(d, Absent) or all(isinstance(d[k], Absent) for k in keys):
        return NOT_IN_FILE
    return ' / '.join(fmt(d[k], nd) for k in keys)


def render(scans: list[Scan], R: dict[str, dict[str, Any]], C: list[Check], d: pathlib.Path) -> list[str]:
    md: list[str] = [f'# measure/e049_blind_steps: tables', '',
                     f'Printed by `measure/e049_blind_steps/tables.py` from the json files in `{d}`; '
                     f'scans present: {len(scans)}. `{NOT_IN_FILE}`: the value is absent from its file; '
                     f'`-`: present as null.', '']
    n = [s.name for s in scans]

    md += ['## T1a. The scan and its pitch', '',
           'Pitch: the device pitch in scan px (the full cell between steps). Blind, three estimates per axis: '
           'segments (`pitch.AX.device_pitch_segments_px`, marked *: the one the repair uses, as 2 w), z2 '
           '(`device_pitch_z2_px`) and lines (`device_pitch_lines_px`); the dpi the segments one implies for a '
           '600-dpi dot (`implied_dpi_for_600dpi_dots`); lab: 2 x `AX.w_px_per_dot` of the lab list. '
           '`device_pitch_lines_px` runs low on an axis with joints: a joint inside a gap between two dropped '
           'lines shortens that gap by the loss. The resolution tag is reported, never used.', '']
    md += table(['scan', 'scan file', 'h x w', 'resolution tag dpi', 'lab list',
                 'blind pitch rows px: segments* / z2 / lines', 'dpi rows', 'lab pitch rows px',
                 'blind pitch cols px: segments* / z2 / lines', 'dpi cols', 'lab pitch cols px', 'detector runtime s'],
                [[k, fmt(r['scan_file']), fmt(r['scan_hw'], sep=' x '), fmt(r['resolution_tag_dpi'], 1, sep=' x '),
                  f'{r["lab_list"]} ({fmt(r["lab_list_version"])})',
                  f'{fmt(r["blind_pitch_rows_px"], 4)}* / {fmt(r["blind_pitch_z2_rows_px"], 4)} / '
                  f'{fmt(r["blind_pitch_lines_rows_px"], 4)}',
                  fmt(r['blind_dpi_rows'], 2), fmt(r['lab_pitch_rows_px'], 4),
                  f'{fmt(r["blind_pitch_cols_px"], 4)}* / {fmt(r["blind_pitch_z2_cols_px"], 4)} / '
                  f'{fmt(r["blind_pitch_lines_cols_px"], 4)}',
                  fmt(r['blind_dpi_cols'], 2), fmt(r['lab_pitch_cols_px'], 4),
                  fmt(r['detector_runtime_s'], 1)]
                 for k, r in ((k, R[k]['T1']) for k in n)])
    md += ['', '## T1b. What was found, against the lab', '',
           'Lines: blind `rows.count`, `cols.count`; lab: printer lines (v2 `rows.count`, `cols.count`; '
           'v1 `rows.count` and the cols lines with `wandering` false). Joints: blind `joints.count`; lab v2 '
           '`joints.count`, v1 the wandering cols lines. Lattice (spacing / offset / rms px): '
           '"compare" fits both on the lab\'s k base (the lab\'s first joint and median spacing), so its blind '
           'column is not blind; "own" is each file\'s own lattice (a v1 list carries none); "blind own by '
           'compare" is compare.py\'s fit of the blind joints on their own base.', '']
    md += table(['scan', 'rows blind', 'rows lab', 'cols blind', 'cols lab', 'joints blind', 'joints lab',
                 'lattice blind own', 'lattice lab own', 'lattice blind compare', 'lattice lab compare',
                 'lattice blind own by compare'],
                [[k, fmt(r['blind_lines_rows']), fmt(r['lab_lines_rows']), fmt(r['blind_lines_cols']),
                  fmt(r['lab_lines_cols']), fmt(r['blind_joints']), fmt(r['lab_joints'])] +
                 [st(r[f'{sd}_joint_lattice_{w}'], ('spacing_px', 'offset_px', 'rms_px'), 2)
                  for w in ('own', 'compare') for sd in ('blind', 'lab')] +
                 [st(r['blind_joint_lattice_own_by_compare'], ('spacing_px', 'offset_px', 'rms_px'), 2)]
                 for k, r in ((k, R[k]['T1']) for k in n)])

    md += ['', '## T2. Lines against the lab, per axis', '',
           'Counts as compare.py pairs them (on cols both families: the lab\'s printer lines and joints, the '
           'blind drops and joints). found counts a blind line within half the lab\'s printer spacing of a lab '
           'line, whatever its class; found at place are the drop|printer pairs within a quarter cell of the '
           'axis constant. Axis constant (`axis_constant_px`): the median over the drop|printer pairs of their '
           'median error, px; pairs off it: drop|printer pairs whose median error is off the constant by more '
           'than p/4 and p/2 (p = `lab_cell_px`); samples off it: the same over their samples, of the samples '
           'counted. Error of the drop|printer class (`by_class`), blind minus lab at the samples inside both '
           'polylines: samples, median / MAD / min / max in px and in lab cells (px / `lab_cell_px`), per-line '
           'median error median / MAD / min / max px; the errors pooled over all pairs are in tables.json only. '
           'Confusion: blind cls | lab family.', '']
    rows = []
    for k in n:
        for ax in AXES:
            r = R[k]['T2'][ax]
            D = r['drop_printer']
            rows.append([k, ax] + [fmt(r[x]) for x in ('lab_lines', 'blind_lines', 'found', 'found_at_place',
                                                       'missed', 'false')] +
                        [fmt(r['axis_constant_px']),
                         f'{fmt(r["off_constant_pairs_gt_quarter_cell"])} / {fmt(r["off_constant_pairs_gt_half_cell"])}',
                         f'{fmt(r["off_constant_samples_gt_quarter_cell"])} / '
                         f'{fmt(r["off_constant_samples_gt_half_cell"])} of {fmt(r["off_constant_samples"])}',
                         fmt(D['error_px']['n']), st(D['error_px']), st(D['error_cells'], nd=4),
                         st(D['pair_median_error_px']), fmt(r['confusion'])])
    md += table(['scan', 'axis', 'lab', 'blind', 'found', 'found at place', 'missed', 'false', 'axis constant px',
                 'pairs off > p/4 / > p/2', 'samples off > p/4 / > p/2', 'drop|printer samples',
                 'drop|printer error px', 'drop|printer error cells', 'drop|printer per-line median px',
                 'confusion'], rows)
    md += ['', 'T2 lists: misclassified (lab id, index, family -> blind id, cls), missed (lab id, index, family, '
           'median position px), false (blind id, cls, median position px).', '']
    rows = []
    for k in n:
        for ax in AXES:
            r = R[k]['T2'][ax]

            def lst(v: Any, f: Callable[[dict[str, Any]], str]) -> str:
                return NOT_IN_FILE if isinstance(v, Absent) else ('none' if not v else '; '.join(f(e) for e in v))
            rows.append([k, ax,
                         lst(r['misclassified'], lambda e: f'{fmt(e["lab_id"])} ({fmt(e["lab_index"])}, '
                                                           f'{fmt(e["lab_family"])}) -> {fmt(e["blind_id"])} {fmt(e["blind_cls"])}'),
                         lst(r['missed_lines'], lambda e: f'{fmt(e["lab_id"])} ({fmt(e["lab_index"])}, {fmt(e["family"])}) '
                                                          f'at {fmt(e["median_position_px"], 1)}'),
                         lst(r['false_lines'], lambda e: f'{fmt(e["blind_id"])} {fmt(e["cls"])} at '
                                                         f'{fmt(e["median_position_px"], 1)}')])
    md += table(['scan', 'axis', 'misclassified', 'missed', 'false'], rows)

    refs = [(k, R[k]['T3']['reference_computed']) for k in n
            if not isinstance(R[k]['T3']['reference_computed'], Absent)]
    ref_txt = ' '.join(f'Reference for {k}: {fmt(v["x_px"], 2)} px, for each k the median of '
                       f'joints.lines[k].x_px over {", ".join(v["from"])}' + (f' ({v["why"]})' if 'why' in v else '')
                       + '.' for k, v in refs)
    md += ['', '## T3. The joints', '',
           'dx = blind x minus lab x (px), median / MAD / min / max; found at place: pairs with |dx| at most half '
           'a lab cell. "vs ref": the blind joints paired with reference x (compare.py `lines.joints_vs_ref`, '
           f'`--lab-joints-ref`), found / at place / missed / false and dx. {ref_txt}', '']

    def vr(r: Row) -> list[str]:
        V = r['vs_ref']
        if isinstance(V['found'], Absent):
            return [NOT_IN_FILE, NOT_IN_FILE]
        return [f'{fmt(V["found"])} / {fmt(V["found_at_place"])} / {fmt(V["missed"])} / {fmt(V["false"])}',
                st(V['dx_px'])]
    md += table(['scan', 'lab', 'blind', 'found', 'found at place', 'missed', 'false', 'dx px',
                 'vs ref: found / at place / missed / false', 'dx vs ref px', 'lab x unpaired', 'blind x unpaired'],
                [[k] + [fmt(r[x]) for x in ('lab_count', 'blind_count', 'found', 'found_at_place', 'missed', 'false')] +
                 [st(r['dx_px'])] + vr(r) + [fmt(r['unpaired_lab_x_px'], 1), fmt(r['unpaired_blind_x_px'], 1)]
                 for k, r in ((k, R[k]['T3']) for k in n)])
    md += ['', 'T3 pairs:', '']
    rows = []
    for k in n:
        P = R[k]['T3']['pairs']
        if isinstance(P, Absent):
            rows.append([k] + [NOT_IN_FILE] * 9)
            continue
        for p in P:
            rows.append([k, f'{fmt(p["lab_id"])} / {fmt(p["blind_id"])}', fmt(p['lab_x_px'], 2), fmt(p['blind_x_px'], 2),
                         fmt(p['dx_px'], 2), fmt(p['dx_ref_px'], 2), fmt(p['lab_loss_px'], 3), fmt(p['blind_loss_px'], 3),
                         fmt(p['blind_width_px'])])
    md += table(['scan', 'lab / blind id', 'x lab px', 'x blind px', 'dx px', 'dx vs ref px (- unpaired there)',
                 'loss lab px', 'loss blind px', 'width blind px'], rows)

    md += ['', '## T4. The emitted scan', '',
           'From the repair\'s sidecar (`full_output_hw`, `inserted_rows_px`, `inserted_cols_px_printer`, '
           '`inserted_cols_px_joints`, `runtime_s`), the `.sha256` file, and the lab twin\'s sidecar '
           '(`full_output_hw`, `inserted_rows_px`, `inserted_cols_px` or printer + joints).', '']
    md += table(['scan', 'output h x w', 'mode / warp', 'rows px', 'printer cols px', 'joint px', 'lab twin h x w',
                 'lab rows / cols px', 'sha256 (.sha256)', '= sidecar', 'repair runtime s'],
                [[k, fmt(r['output_hw'], sep=' x '), f'{fmt(r["mode"])} / {fmt(r["warp"])}', fmt(r['rows_px']),
                  fmt(r['printer_cols_px']), fmt(r['joint_px']), fmt(r['lab_twin_hw'], sep=' x '),
                  f'{fmt(r["lab_rows_px"])} / {fmt(r["lab_cols_px"])}', fmt(r['sha256']),
                  fmt(r['sha256_equals_sidecar']), fmt(r['repair_runtime_s'], 1)]
                 for k, r in ((k, R[k]['T4']) for k in n)])

    md += ['', '## T5. The pixel comparison', '',
           'compare.json `pixels` (absent until compare.py is run with the TIFFs). Source map: output px whose '
           'source scan px is the same, off by 1 (y only, x only, both), by 2, by more, with % of px. Inserted: '
           'in both outputs, in the blind only, in the lab\'s only. Mean |diff| (px count): over px inserted in '
           'both, blind only, lab only, same source inserted in neither, same source inserted in both. Same '
           'source and inserted: output px with the same scan source that both repairs inserted, and that one '
           'repair only inserted. Insertion start offset: per paired line the median offset of the blind '
           'insertion start against the lab\'s (output px), median / MAD / min / max over the lines; the raw '
           'offset is the line\'s position error plus the difference of the px both sides inserted before it; '
           'the second column has that difference taken out.', '']
    rows = []
    for k in n:
        r = R[k]['T5']
        if 'pixels' in r:
            rows.append([k] + [NOT_IN_FILE] * 11)
            continue
        S, TT = r['source_map'], r['type_totals']

        def cp(x: Any) -> str:
            return f'{fmt(x)} ({fmt(pct(x, S["px"]), 3)} %)'
        md_mad = '; '.join(f'{c} {fmt(r["mean_abs_diff"][c]["mean"], 3)} ({fmt(r["mean_abs_diff"][c]["px"])})'
                           for c in MAD_KEYS[:5])
        rows.append([k, f'out h x w blind {fmt(r["blind_out_hw"], sep=" x ")}, lab {fmt(r["lab_out_hw"], sep=" x ")}; '
                     f'warps {fmt(r["warps"])}; rows {fmt(r["rows"])} ({fmt(r["rows_mode"])}), cols {fmt(r["columns"], sep="..")}', fmt(S['px']),
                     cp(S['same_source']),
                     f'{cp(S["diff1"])}: y {fmt(S["diff1_y_only"])}, x {fmt(S["diff1_x_only"])}, both {fmt(S["diff1_both"])}',
                     f'{cp(S["diff2"])}; more {cp(S["diff_more"])}',
                     f'both {fmt(TT["inserted_both"])}, blind only {fmt(TT["blind_only"])}, lab only {fmt(TT["lab_only"])}',
                     f'both {cp(S["same_source_and_inserted_both"])}; one only {cp(S["same_source_inserted_one"])}',
                     md_mad,
                     '; '.join(f'{ax} n {fmt(r["insertion_start_offset"][ax]["n"])}: {st(r["insertion_start_offset"][ax])}'
                               for ax in AXES),
                     '; '.join(f'{ax} n {fmt(r["offset_minus_cumulative"][ax]["n"])}: {st(r["offset_minus_cumulative"][ax])}'
                               for ax in AXES),
                     fmt(r['consistency'])])
    md += table(['scan', 'sizes and sample', 'px', 'same source', 'off by 1', 'off by 2; more', 'inserted',
                 'same source and inserted', 'mean abs diff', 'insertion start offset px (raw)',
                 'insertion start offset less the cumulative width difference px', 'consistency'], rows)

    md += ['', '## T6. What the blind method could not classify', '',
           'From the lines json: `unclassified.AX` (position, loss px, bands, support, why) and '
           '`AX.other_lattice_frame_lines` (u px, step px, bands measured, support, why). Not repaired.', '']
    md += table(['scan', 'unclassified rows', 'unclassified cols', 'other lattice frame rows',
                 'other lattice frame cols'],
                [[k] + [fmt(len(v)) if isinstance(v, list) else NOT_IN_FILE
                        for v in (r['unclassified_rows'], r['unclassified_cols'], r['other_lattice_frame_rows'],
                                  r['other_lattice_frame_cols'])]
                 for k, r in ((k, R[k]['T6']) for k in n)])
    md += ['']
    rows = []
    for k in n:
        r = R[k]['T6']
        for ax in AXES:
            for kind, key, pk, sk_, bk in (('unclassified', f'unclassified_{ax}', 'pos_px', 'loss_px', 'bands'),
                                           ('other lattice frame', f'other_lattice_frame_{ax}', 'u_px', 'step_px',
                                            'bands_measured')):
                v = r[key]
                if isinstance(v, Absent):
                    rows.append([k, ax, kind] + [NOT_IN_FILE] * 5)
                    continue
                for e in v:
                    rows.append([k, ax, kind, fmt(e[pk], 1), fmt(e[sk_], 3), fmt(e[bk]), fmt(e['support_pooled'], 3),
                                 fmt(e['why'])])
    md += table(['scan', 'axis', 'kind', 'position px', 'loss / step px', 'bands', 'support', 'why'], rows)

    md += ['', '## Reconciliations', '']
    md += table(['scan', 'check', 'result', 'detail'],
                [[c['scan'], c['check'], {True: 'pass', False: 'FAIL', None: 'not run'}[c['ok']], fmt(c['detail'])]
                 for c in C])
    npass = sum(1 for c in C if c['ok'] is True)
    nfail = sum(1 for c in C if c['ok'] is False)
    nrun = sum(1 for c in C if c['ok'] is None)
    md += ['', f'{npass} passed, {nfail} failed, {nrun} not run.', '']
    return md


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--dir', required=True, help='the measurement\'s output folder (scratch/e049-blind)')
    ap.add_argument('--out', required=True, help='the markdown file')
    ap.add_argument('--json', help='every number, keyed by scan and table')
    ap.add_argument('--check', action='store_true', help='exit 1 when a reconciliation fails')
    a = ap.parse_args(argv)
    t0 = time.time()
    d = pathlib.Path(a.dir)
    d = d if d.is_absolute() else REPO / d
    scans = [Scan(d, *t) for t in find_scans(d)]
    R: dict[str, dict[str, Any]] = {}
    C: list[Check] = []
    for s in scans:
        ref = reference_joints_x() if s.name == REF_JOINTS_SCAN else None
        R[s.name] = {'T1': t1(s), 'T2': t2(s), 'T3': t3(s, ref), 'T4': t4(s), 'T5': t5(s), 'T6': t6(s)}
        R[s.name]['files'] = {k: (s.rel(p) if p.is_file() else NOT_IN_FILE) for k, p in s.paths.items()}
        R[s.name]['files'].update(lab_list=s.rel(s.lab_path) if s.lab_path.is_file() else NOT_IN_FILE,
                                  lab_twin_sidecar=s.rel(s.twin_path) if s.twin_path.is_file() else NOT_IN_FILE)
        C += checks(s, R[s.name])
    md = '\n'.join(render(scans, R, C, d))
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md)
    print(md)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(jsonable({'dir': str(a.dir), 'scans': R, 'checks': C}), indent=1))
    failed = [c for c in C if c['ok'] is False]
    print(f'wrote {a.out}' + (f' and {a.json}' if a.json else '') + f' ({time.time() - t0:.2f} s); '
          f'{len(failed)} reconciliation(s) failed', file=sys.stderr)
    return 1 if (a.check and failed) else 0


if __name__ == '__main__':
    sys.exit(main())
