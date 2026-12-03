"""The profile as the lab's version-2 line list, and back.

`to_v2_lines` writes what `measure/e049_blind_steps/blind.py` `lines_json` writes (the format
`measure/e049_blind_steps/compare.py` and the lab's `Lines` read; README "The line list"), key for
key, from a `StepProfile`, with what the profile adds beside it: on each line `residue`, `dots`,
`sign`, `sign_reader` and `kind`; on each joint `axis`, `sign`, `sign_reader`, `kind` and
`size_if_doubled_px`; the row axis's joints under `joints_rows` (the lab's `joints` is the scan
columns' and compare.py reads it so); a `steps_profile` block with the rest.  What differs from a
blind.py list by construction: `version`; `params` has no `workers` (the threads the bands ran
on change nothing the list holds); the row axis's joints, which blind.py lists under
`unclassified.rows` with "a fixed-position line on the row axis is reported, not inserted", are
joints here.

`from_v2_lines` reads such a list back into a `StepProfile`; a list without `steps_profile` (a
blind.py or lab list) reads with every sign unknown (a version-2 list carries none).
"""
from __future__ import annotations

from typing import Any, Mapping

import numpy as np

from . import _params as P
from ._band import AXES
from ._profile import (KIND_JOINT, KIND_LINE, KIND_LINE_JOINT, SIGN_UNKNOWN, AxisProfile, Joint,
                       StepLine, StepProfile, _empty_axis)

VERSION = 'holo3-step-terms-1'
CONVENTIONS = {
    'px': 'scan px (y, x), integer = pixel centre',
    'rows.points': '[x, y]: the row line at scan column x lies at scan row y',
    'cols.points': '[y, x]: the column line at scan row y lies at scan column x',
    'position': 'the END of the thinned cell along the axis in scan order (the lattice boundary after the step, from the pixels); a px whose centre is at or past it belongs after the step',
    'step_px': 'the measured step J = p - (END - START): the lattice after the line sits J px earlier than the lattice before it continued',
    'joints.lines.x_px': 'scan column of the joint (the median of its split positions over the bands); vertical',
    'joints.lines.width_px': 'px inserted at the joint by apply: round(loss_px)'}
LINE_STATS = ('Q_median', 'Q2_median', 'bands_found', 'bands_total', 'support_pooled', 'fit_rms_px',
              'u_px', 'pos_median_px', 'pos_mad_px', 'frame', 'mad_lattice_px', 'mad_scan_px',
              'step_class', 'joint_on_it')
#: What a `sign_reader` names (the profile's doc, "The sign"), written into `steps_profile`.
SIGN_READERS = {
    'content': 'the repetition test in the raw pixels at the line or joint (_sign): a thinned or a '
               'fattened cell at a line, a copied band at a joint; it decides wherever it reads',
    'widths': 'the residue\'s nearer reading, a loss below half a cell, a gain above (k >= 3), '
              'where the content read none',
    'none': 'no reader decided; sign_content carries the content\'s reason where it was read'}
AXIS_EXTRA = ('measured', 'reason', 'line_pitch_px', 'mirror_ratio', 'net_offset', 'net_expected',
              'net_sign', 'net_reason', 'n_bands', 'pass1_mirror_ratios')


def _pts(a):
    return [[float(c), float(e)] for c, e in np.asarray(a, np.float64).reshape(-1, 2)]


def _line_v2(ln: StepLine) -> dict:
    s = ln.stats
    rec = dict(id=s['id'], cls='drop', index=None, wandering=False, points=_pts(ln.polyline),
               points_raw=_pts(ln.polyline_raw), step_px=ln.step_px, step_sd_px=ln.step_sd_px,
               pitch_px=ln.pitch_px, Q_median=s['Q_median'], Q2_median=s['Q2_median'],
               bands_found=s['bands_found'], bands_total=s['bands_total'], confidence=ln.confidence)
    rec.update({key: s[key] for key in LINE_STATS[4:]})
    rec.update(residue=ln.residue, dots=ln.dots, sign=ln.sign, sign_reader=ln.sign_reader, kind=ln.kind,
               end_reading=s['end_reading'], sign_confidence=s.get('sign_confidence'),
               sign_content=s.get('sign_content'))
    return rec


def _joint_v2(j: Joint) -> dict:
    s = j.stats
    return dict(k=s['k'], x_px=j.position_px, x_mad_px=j.position_mad_px, loss_px=j.size_px,
                loss_sd_px=j.size_sd_px, width_px=j.width_px, bands=s['bands'], bands_total=s['bands_total'],
                support=j.confidence, support_pooled=s['support_pooled'], bands_pooled_z=s['bands_pooled_z'],
                Q_median=s['Q_median'], Q2_median=s['Q2_median'], origin=j.origin, mad_scan_px=s['mad_scan_px'],
                step_like_dropped_dot=s['step_like_dropped_dot'], points=_pts(j.polyline),
                axis=j.axis, sign=j.sign, sign_reader=j.sign_reader, kind=j.kind,
                size_if_doubled_px=j.size_if_doubled_px, sign_confidence=s.get('sign_confidence'),
                sign_content=s.get('sign_content'))


def _joints_v2(A: AxisProfile) -> dict:
    jl = [_joint_v2(j) for j in A.joints]
    return dict(family='scanner', axis=A.axis, count=len(jl), lattice=dict(A.joints_lattice), lines=jl,
                loss_px_median=float(np.median([r['loss_px'] for r in jl])) if jl else None,
                width_px_median=float(np.median([r['width_px'] for r in jl])) if jl else None)


def to_v2_lines(profile: StepProfile, *, scan: str, scan_sha256: str | None = None,
                resolution_tag_dpi: Any = None, runtime_s: float | None = None) -> dict:
    """the version-2 line list of a profile (module doc)."""
    k = profile.k
    params = dict(profile.params)
    out = dict(version=VERSION, scan=str(scan), scan_sha256=scan_sha256, scan_shape_hw=list(profile.shape_hw),
               resolution_tag_dpi=resolution_tag_dpi, channel=params.get('channel'), params=params,
               page_lock=dict(orientation_deg=None, note='blind: no page lock'), conventions=dict(CONVENTIONS))
    pitch = {}
    for ax in AXES:
        A = profile.axis(ax)
        p_seg = A.device_pitch_segments_px
        pitch[ax] = dict(device_pitch_segments_px=p_seg, device_pitch_z2_px=A.device_pitch_px,
                         device_pitch_lines_px=A.device_pitch_lines_px, w_px_per_dot=p_seg / k,
                         implied_dpi_for_600dpi_dots=P.V2_REPORT_DOT_DPI * p_seg / k,
                         pass1_pitches=list(A.pass1_pitches), pass1_blind_f0=list(A.pass1_line_pitches),
                         J_drop_px=A.dot_step_px, J_spread_px=A.dot_step_spread_px, J_tolerance_px=A.dot_tolerance_px,
                         field_px=list(A.field_px), displacement_field=A.displacement_field,
                         tilt_field_residual_px=A.tilt_field_residual_px)
    out['pitch'] = pitch
    pr = pitch['rows']['device_pitch_segments_px']; pc = pitch['cols']['device_pitch_segments_px']
    out['page_affine_cells_to_px'] = [[pr, 0.0, 0.0], [0.0, pc, 0.0]]
    out['page_pitch_px'] = [pr, pc]
    for ax in AXES:
        A = profile.axis(ax)
        lines = [_line_v2(ln) for ln in A.lines]
        out[ax] = dict(family='printer', count=len(lines), bands=A.n_field, band_cells=params.get('band_cells'),
                       w_px_per_dot=pitch[ax]['w_px_per_dot'], w_from_z2=A.device_pitch_px / k,
                       w_from_line_gaps=pitch[ax]['device_pitch_lines_px'] / k,
                       strong_tracks=A.strong_tracks, lines=lines,
                       other_lattice_frame_lines=[dict(o) for o in A.other])
    out['joints'] = _joints_v2(profile.cols)
    out['joints_rows'] = _joints_v2(profile.rows)
    out['unclassified'] = dict(cols=[dict(u) for u in profile.cols.unclassified],
                               rows=[dict(u) for u in profile.rows.unclassified])
    out['steps_profile'] = dict(
        k=k, shape_hw=list(profile.shape_hw), origin_yx=list(profile.origin_yx), n_planes=profile.n_planes,
        measured=profile.measured, reason=profile.reason, sign_readers=dict(SIGN_READERS),
        axes={ax: dict({key: (list(v) if isinstance(v := getattr(profile.axis(ax), key), tuple) else v)
                        for key in AXIS_EXTRA}, notes=list(profile.axis(ax).notes))
              for ax in AXES})
    out['runtime_s'] = runtime_s
    return out


# ----------------------------------------------------------------------------- back
def _line_from_v2(ax: str, rec: Mapping, k: int) -> StepLine:
    residue = int(rec.get('residue', 1))
    stats = {'id': rec['id'], 'end_reading': rec.get('end_reading', 'loss'),
             **{key: rec.get(key) for key in LINE_STATS},
             'sign_confidence': rec.get('sign_confidence'), 'sign_content': rec.get('sign_content')}
    kind = rec.get('kind', KIND_LINE_JOINT if rec.get('joint_on_it') else KIND_LINE)
    return StepLine(axis=ax, polyline=np.array(rec['points'], np.float64).reshape(-1, 2),
                    polyline_raw=np.array(rec.get('points_raw', []), np.float64).reshape(-1, 2),
                    residue=residue, dots=int(rec.get('dots', residue)), sign=int(rec.get('sign', SIGN_UNKNOWN)),
                    sign_reader=rec.get('sign_reader', 'none: a version-2 list carries no sign'), kind=kind,
                    confidence=rec.get('confidence'), step_px=rec.get('step_px'), step_sd_px=rec.get('step_sd_px'),
                    pitch_px=rec.get('pitch_px'), stats=stats)


def _joint_from_v2(ax: str, rec: Mapping, p_dev: float) -> Joint:
    stats = {key: rec.get(key) for key in ('k', 'bands', 'bands_total', 'support_pooled', 'bands_pooled_z',
                                           'Q_median', 'Q2_median', 'mad_scan_px', 'step_like_dropped_dot',
                                           'sign_confidence', 'sign_content')}
    return Joint(axis=rec.get('axis', ax), position_px=rec['x_px'], position_mad_px=rec.get('x_mad_px'),
                 size_px=rec['loss_px'], size_sd_px=rec.get('loss_sd_px'), width_px=rec.get('width_px'),
                 size_if_doubled_px=rec.get('size_if_doubled_px', rec['loss_px'] - p_dev),
                 sign=int(rec.get('sign', SIGN_UNKNOWN)),
                 sign_reader=rec.get('sign_reader', 'none: a version-2 list carries no sign'),
                 origin=rec.get('origin'), kind=rec.get('kind', KIND_JOINT), confidence=rec.get('support'),
                 polyline=np.array(rec.get('points', []), np.float64).reshape(-1, 2), stats=stats)


def from_v2_lines(L: Mapping) -> StepProfile:
    """a `StepProfile` from a version-2 line list (module doc)."""
    sp = L.get('steps_profile')
    k = int(sp['k']) if sp else int(L.get('params', {}).get('k', 2))
    axes = {}
    for ax in AXES:
        pt = L['pitch'].get(ax)
        ex = sp['axes'][ax] if sp else {}
        if pt is None:
            axes[ax] = _empty_axis(ax, 'not in the list', ())
            continue
        jkey = 'joints' if ax == 'cols' else 'joints_rows'
        jsec = L.get(jkey, {}) if (ax == 'cols' or sp) else {}
        p_dev = pt['device_pitch_z2_px']
        axes[ax] = AxisProfile(
            axis=ax, measured=ex.get('measured', True), reason=ex.get('reason', ''), device_pitch_px=p_dev,
            device_pitch_segments_px=pt['device_pitch_segments_px'], device_pitch_lines_px=pt['device_pitch_lines_px'],
            line_pitch_px=ex.get('line_pitch_px', float(np.median(pt['pass1_blind_f0'])) if pt.get('pass1_blind_f0') else float('nan')),
            mirror_ratio=ex.get('mirror_ratio', float('nan')), net_offset=ex.get('net_offset', float('nan')),
            net_expected=ex.get('net_expected', float('nan')), net_sign=int(ex.get('net_sign', SIGN_UNKNOWN)),
            net_reason=ex.get('net_reason', 'none: a version-2 list carries no sign'),
            dot_step_px=pt['J_drop_px'], dot_step_spread_px=pt['J_spread_px'], dot_tolerance_px=pt['J_tolerance_px'],
            field_px=tuple(pt['field_px']), n_bands=int(ex.get('n_bands', 0)), n_field=int(L[ax]['bands']),
            strong_tracks=int(L[ax]['strong_tracks']), displacement_field=pt['displacement_field'],
            tilt_field_residual_px=pt['tilt_field_residual_px'], pass1_pitches=tuple(pt['pass1_pitches']),
            pass1_line_pitches=tuple(pt['pass1_blind_f0']), pass1_mirror_ratios=tuple(ex.get('pass1_mirror_ratios', ())),
            lines=tuple(_line_from_v2(ax, r, k) for r in L[ax]['lines']),
            joints=tuple(_joint_from_v2(ax, r, p_dev) for r in jsec.get('lines', [])),
            joints_lattice=dict(jsec.get('lattice', {})),
            unclassified=tuple(dict(u) for u in L.get('unclassified', {}).get(ax, [])),
            other=tuple(dict(o) for o in L[ax].get('other_lattice_frame_lines', [])),
            notes=tuple(ex.get('notes', ())))
    return StepProfile(k=k, shape_hw=tuple(sp['shape_hw'] if sp else L['scan_shape_hw']),
                       origin_yx=tuple(sp['origin_yx']) if sp else (0, 0),
                       n_planes=int(sp['n_planes']) if sp else (3 if L.get('channel') == 'rgb' else 1),
                       measured=bool(sp['measured']) if sp else True, reason=sp['reason'] if sp else '',
                       rows=axes['rows'], cols=axes['cols'], params=dict(L.get('params', {})))
