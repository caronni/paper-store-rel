"""file_vs_lab.py: any sawtooth file of page 7's 2400 dpi scan scored against the lab's list.

    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.file_vs_lab FILE \
        [--reference PATH] [--out JSON]

Reads the file with the receiver's own reader (`holo.receiver.lib.sawtooth_file.read`) and the
lab's version-1 list (default `inputs.REFERENCE`); prints one table and the lists; writes the JSON
`score` returns.  No clock, no randomness, no scan read.

CONVENTIONS, both sides native px by pixel centre at the END of the changed cell, points
`[cross, along]`: a rows line is `[x, y]`, a cols line `[y, x]` (the file's module doc; the list's
`conventions` entry, rows.points "[x, y]", cols.points "[y, x]").  The list's PRINTER lines are its
lines with `wandering` false; its JOINTS are its wandering lines (version 1 took each scanner joint
for a line wandering across cell indices; page 7 has 11, all on 'cols'), a joint's position the
median of its points' along coordinate (as `holo.sawtooth.lists` reads it).  A file's joints are
capture-wide per scan axis: `joints.cols` holds the joints at a scan COLUMN (x), scored against the
list's 'cols' joints, `joints.rows` those at a scan row, against the list's 'rows' joints (none).

A LINE'S IDENTITY, per axis, by position.  Its OFFSET from a reference line is the median, over
the cross range both polylines cover, of the file's along minus the reference's (both
interpolated linearly at every point of either inside that range; no extrapolation; at least
MIN_SAMPLES samples).  For a joint the reference polyline is the wandering line's own points
(version 1's position per band), as position.py takes it.  Then, in this order:
  - AT a reference line (printer line or joint) where |offset| <= LINE_TOL_PX, the nearest one;
    any other reference within the tolerance is listed as `also_within`;
  - ONE CELL OFF a printer line where |offset -/+ cell| <= LINE_TOL_PX, cell the file's own
    cell size for that region and axis (device_px, else cell_px, else declared.cell_px; device_px
    first: a line one index off stands one full device pitch from the reference, where cell_px is
    the mean cell with the thinned ones in it): early where the file's line stands a cell before
    the reference's (offset about -cell), late after;
  - else at NO reference line (its nearest reference said).
A one-off or false line within JOINT_TOL_PX of a joint's position carries `near_joint` (the line's
median along position minus the joint's).  Why: a joint's reference polyline is version 1's
position per band, the END of the cell it called thinned, up to a cell from the joint (JOINT_TOL_PX
below); so a file line standing exactly at a true joint can stand 3 to 8 px off that polyline and
be counted one off a neighbouring printer line, or false.  At cell columns 743 and 744 (joint 743's
points span about 19 px and reach printer line 744) a joint written as a line and line 744 one cell
early cannot be told apart by position.  Such lines stay in their count and are counted again in
`one_off_near_joint` and `false_near_joint`, the ambiguous ones, which the table shows.
One to one, per region and axis: of the lines AT a printer line the nearest is AT ITS CELL, every
further one a DUPLICATE; the same for a joint (the nearest AT JOINT, the rest duplicates).  A
one-cell-off line is counted ONE OFF only where its reference printer line has no line at its
cell, the nearest such line if several; another one-off line to the same reference, or one to a
reference already held at its cell, is FALSE ("one off a line already held").  A reference
printer line with no line at its cell and none one off is MISSED.  Dots and sign: a reference
line's dots are round(|step_px| / w_px_per_dot) of its axis, its sign +1 where step_px > 0 (cells
after it sit earlier: a dropped dot line); compared on every line at its cell or one off.

REGIONS: each region of the file is scored alone against the reference lines it overlaps (a
reference line whose cross range meets the region's cross span and whose median along position
lies in the region's along span); the totals add the regions, so a reference line two regions
cover counts in each.  A region whose axis is not measured is scored all the same (its
`measured` flag is reported beside it).

JOINTS, per scan axis: a file joint and a reference joint pair where their positions are within
JOINT_TOL_PX, nearest first, one to one.  A file joint with no reference joint is FALSE, with the
nearest reference printer line of that axis by median along position and whether that is within
LINE_TOL_PX of it.  Each found joint: the file's size_px against the list's step_px.

Reported, not judged: each region's cell_px and device_px per axis as written, the notes' keys.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

import numpy as np

from holo.receiver.lib import sawtooth_file
from measure.e049_truth_lines import inputs

AXES: tuple[str, ...] = ('rows', 'cols')
#: A line is AT a reference within 3 px (0.38 of a 7.84 px cell, 0.75 of a 4 px dot): a line
#: found from one plane stands up to about 2 px from the three-plane position (README, the planes'
#: own lattices), so 2 px (half a dot) would split good lines; a joint stands about 4 px from its
#: neighbour printer line (cell columns 743 and 744), so the tolerance stays under that, and the
#: nearest reference within it wins.
LINE_TOL_PX: float = 3.0
#: A file joint and a reference joint pair within 8 px (about one 7.84 px cell): version 1 puts a
#: joint at the END of the cell its band calls thinned, while the joint lies anywhere in that
#: cell, so the list's position (the median of a sawtooth of such ENDs) stands up to about a cell
#: from the joint, not half a cell: on page 7 the blind detector's ten joints stand -5.7 to +1.8 px
#: from the list's.  Joints stand about 1,700 px apart, so no pair can be the wrong one.
JOINT_TOL_PX: float = 8.0
#: A file line and a reference line are compared only where at least two samples of their cross
#: ranges overlap (a median of one sample would be a single point's word).
MIN_SAMPLES: int = 2
#: Reference lines further than this from a file line by median along position are not compared
#: (a page tilt of 0.65 mrad moves a line about 17 px along over the page; 40 px is five cells).
PREFILTER_PX: float = 40.0

Key = tuple[str, int]


# ------------------------------------------------------------------ the reference
def _ref_dots_sign(step_px: float | None, w_px: float) -> tuple[int | None, int | None]:
    if step_px is None or not np.isfinite(step_px):
        return None, None
    return max(1, int(round(abs(step_px) / w_px))), (1 if step_px > 0 else -1)


def reference_axis(listed: dict, axis: str) -> dict[str, Any]:
    """The list's printer lines and joints of one axis, each with its points as an array."""
    block = listed.get(axis, {'lines': []})
    w_px = float(block.get('w_px_per_dot') or np.nan)
    printers, joints = [], []
    for rec in block.get('lines', []):
        points = np.asarray(rec['points'], float).reshape(-1, 2)
        points = points[np.argsort(points[:, 0], kind='stable')]
        dots, sign = _ref_dots_sign(rec.get('step_px'), w_px)
        entry = dict(index=int(rec['index']), points=points, along_px=float(np.median(points[:, 1])),
                     step_px=rec.get('step_px'), dots=dots, sign=sign)
        (joints if rec.get('wandering') else printers).append(entry)
    return dict(printers=printers, joints=joints, w_px_per_dot=w_px)


def reference_dots(ref: dict[str, Any]) -> dict[str, int]:
    """How many printer lines the list gives each (dots, sign): checked, not assumed."""
    out: dict[str, int] = {}
    for p in ref['printers']:
        key = f"{p['dots']} dot{'s' if p['dots'] != 1 else ''} {'+' if p['sign'] == 1 else '-'}"
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


# ------------------------------------------------------------------ positions
def offset_px(file_points: np.ndarray, ref_points: np.ndarray) -> float | None:
    """The median of file along minus reference along over the cross range both cover."""
    lo = max(file_points[0, 0], ref_points[0, 0]); hi = min(file_points[-1, 0], ref_points[-1, 0])
    u = np.unique(np.concatenate([file_points[:, 0], ref_points[:, 0]]))
    u = u[(u >= lo) & (u <= hi)]
    if len(u) < MIN_SAMPLES:
        return None
    return float(np.median(np.interp(u, file_points[:, 0], file_points[:, 1])
                          - np.interp(u, ref_points[:, 0], ref_points[:, 1])))


def identify(points: np.ndarray, ref: dict[str, Any], cell_px: float) -> dict[str, Any]:
    """A file line's identity (module doc): kind 'at', 'one_off' or 'none'."""
    along = float(np.median(points[:, 1]))
    near: list[tuple[float, str, int]] = []
    for kind in ('printers', 'joints'):
        for i, r in enumerate(ref[kind]):
            if abs(r['along_px'] - along) > PREFILTER_PX:
                continue
            off = offset_px(points, r['points'])
            if off is not None:
                near.append((off, kind, i))
    within = sorted((abs(o), o, k, i) for o, k, i in near if abs(o) <= LINE_TOL_PX)
    out: dict[str, Any] = dict(along_px=round(along, 2), cross_px=[round(float(points[0, 0]), 1),
                                                                  round(float(points[-1, 0]), 1)])
    if within:
        _, o, k, i = within[0]
        out.update(kind='at', ref=(k, i), offset_px=o,
                   also_within=[_name(ref, kk, ii, oo) for _, oo, kk, ii in within[1:]])
        return out
    joint = min(ref['joints'], key=lambda r: abs(r['along_px'] - along), default=None)
    if joint is not None and abs(joint['along_px'] - along) <= JOINT_TOL_PX:
        out['near_joint'] = dict(index=joint['index'], offset_px=round(along - joint['along_px'], 2))
    off_cell = sorted((abs(abs(o) - cell_px), o, i) for o, k, i in near
                      if k == 'printers' and abs(abs(o) - cell_px) <= LINE_TOL_PX)
    if off_cell:
        _, o, i = off_cell[0]
        out.update(kind='one_off', ref=('printers', i), offset_px=o)
        return out
    if near:
        o, k, i = min(near, key=lambda t: abs(t[0]))
        nearest = _name(ref, k, i, o)
    else:
        r = min(ref['printers'], key=lambda r: abs(r['along_px'] - along), default=None)
        nearest = None if r is None else dict(kind='printer line', index=r['index'],
                                             offset_px=round(along - r['along_px'], 2),
                                             by='median along; none compared (beyond '
                                                'PREFILTER_PX or under MIN_SAMPLES shared samples)')
    out.update(kind='none', ref=None, offset_px=None, nearest=nearest)
    return out


def _name(ref: dict[str, Any], kind: str, i: int, off: float) -> dict[str, Any]:
    return dict(kind='printer line' if kind == 'printers' else 'joint',
                index=ref[kind][i]['index'], offset_px=round(off, 2))


# ------------------------------------------------------------------ one region and axis
def _cell(region: sawtooth_file.RegionEntry, axis: str, declared_px: float) -> tuple[float, str]:
    entry = getattr(region, axis)
    if entry.device_px is not None:
        return float(entry.device_px), 'device_px'
    if entry.cell_px is not None:
        return float(entry.cell_px), 'cell_px'
    return float(declared_px), 'declared.cell_px'


def _spans(region: sawtooth_file.RegionEntry, axis: str) -> tuple[tuple[float, float], tuple[float, float]]:
    """(cross span, along span) of the region in native px: a rows line runs across x."""
    (y0, x0), (h, w) = region.origin_yx, region.extent_px
    ys, xs = (float(y0), float(y0 + h - 1)), (float(x0), float(x0 + w - 1))
    return (xs, ys) if axis == 'rows' else (ys, xs)


def in_region(ref: dict[str, Any], region: sawtooth_file.RegionEntry, axis: str) -> dict[str, Any]:
    """The reference lines and joints the region overlaps (module doc, REGIONS)."""
    cross, along = _spans(region, axis)
    def keep(r: dict) -> bool:
        p = r['points']
        return p[-1, 0] >= cross[0] and p[0, 0] <= cross[1] and along[0] <= r['along_px'] <= along[1]
    return dict(printers=[r for r in ref['printers'] if keep(r)],
                joints=[r for r in ref['joints'] if keep(r)], w_px_per_dot=ref['w_px_per_dot'])


def _pct(v: list[float], q: float) -> float | None:
    return round(float(np.percentile(v, q)), 3) if v else None


def score_axis(lines: tuple[sawtooth_file.LineEntry, ...], ref: dict[str, Any],
               cell_px: float) -> dict[str, Any]:
    """The counts and lists of one region's axis against the reference it overlaps."""
    ids = []
    for n, line in enumerate(lines):
        pts = np.asarray(line.polyline, float)
        pts = pts[np.argsort(pts[:, 0], kind='stable')]
        ids.append(dict(identify(pts, ref, cell_px), line=n, dots=int(line.dots), sign=int(line.sign)))
    at_cell: dict[Key, dict] = {}; dup: list[dict] = []
    for e in sorted((e for e in ids if e['kind'] == 'at'), key=lambda e: abs(e['offset_px'])):
        if e['ref'] in at_cell:
            dup.append(e)
        else:
            at_cell[e['ref']] = e
    one_off: dict[int, dict] = {}; false: list[dict] = []
    for e in sorted((e for e in ids if e['kind'] == 'one_off'),
                    key=lambda e: abs(abs(e['offset_px']) - cell_px)):
        i = e['ref'][1]
        if ('printers', i) in at_cell or i in one_off:
            false.append(dict(e, why='one off a line already held'))
        else:
            one_off[i] = e
    false += [dict(e, why='at no reference line') for e in ids if e['kind'] == 'none']
    printers = ref['printers']
    at_printer = {i: e for (k, i), e in at_cell.items() if k == 'printers'}
    at_joint = {i: e for (k, i), e in at_cell.items() if k == 'joints'}
    differ = [dict(index=printers[i]['index'], file=[e['dots'], e['sign']],
                   reference=[printers[i]['dots'], printers[i]['sign']])
              for i, e in sorted({**at_printer, **one_off}.items())
              if (e['dots'], e['sign']) != (printers[i]['dots'], printers[i]['sign'])]
    offs = [e['offset_px'] for e in at_printer.values()]
    def ref_of(e: dict) -> dict:
        k, i = e['ref']
        return dict(kind='printer line' if k == 'printers' else 'joint', index=ref[k][i]['index'])
    return dict(
        cell_px_used=round(cell_px, 4),
        counts=dict(reference_lines=len(printers), reference_joints=len(ref['joints']),
                    file_lines=len(lines), at_cell=len(at_printer), one_off=len(one_off),
                    duplicates=len(dup), at_joint=len(at_joint), false=len(false),
                    missed=len(printers) - len(at_printer) - len(one_off),
                    dots_or_sign_differ=len(differ),
                    one_off_near_joint=sum(1 for e in one_off.values() if e.get('near_joint')),
                    false_near_joint=sum(1 for e in false if e.get('near_joint'))),
        offset_at_cell_px=dict(n=len(offs), median=_pct(offs, 50), p5=_pct(offs, 5), p95=_pct(offs, 95)),
        one_off_lines=[dict(index=printers[i]['index'], cells=(1 if e['offset_px'] > 0 else -1),
                            offset_px=round(e['offset_px'], 2), along_px=e['along_px'],
                            near_joint=e.get('near_joint'))
                       for i, e in sorted(one_off.items(), key=lambda t: printers[t[0]]['index'])],
        duplicates=[dict(ref_of(e), offset_px=round(e['offset_px'], 2), along_px=e['along_px'])
                    for e in dup],
        at_joint_lines=[dict(index=ref['joints'][i]['index'], offset_px=round(e['offset_px'], 2),
                             along_px=e['along_px'], also_within=e['also_within'])
                        for i, e in sorted(at_joint.items())],
        false_lines=[dict(along_px=e['along_px'], cross_px=e['cross_px'], why=e['why'],
                          near_joint=e.get('near_joint'),
                          **({'one_off_of': printers[e['ref'][1]]['index'],
                              'offset_px': round(e['offset_px'], 2)} if e['ref'] else
                             {'nearest': e.get('nearest')}))
                     for e in sorted(false, key=lambda e: e['along_px'])],
        missed_indices=sorted(p['index'] for i, p in enumerate(printers)
                              if i not in at_printer and i not in one_off),
        ambiguous=[dict(ref_of(e), offset_px=round(e['offset_px'], 2), also_within=e['also_within'])
                   for e in ids if e['kind'] == 'at' and e['also_within']],
        dots_or_sign_differ=differ)


# ------------------------------------------------------------------ joints
def score_joints(file_joints: tuple[sawtooth_file.JointEntry, ...], ref: dict[str, Any]) -> dict[str, Any]:
    """The file's joints of one scan axis against the list's joints of the same axis."""
    rj = ref['joints']
    pairs = sorted((abs(f.position_px - r['along_px']), a, b)
                   for a, f in enumerate(file_joints) for b, r in enumerate(rj)
                   if abs(f.position_px - r['along_px']) <= JOINT_TOL_PX)
    fa: dict[int, int] = {}; rb: set[int] = set()
    for _, a, b in pairs:
        if a not in fa and b not in rb:
            fa[a] = b; rb.add(b)
    found = [dict(index=rj[b]['index'], reference_px=round(rj[b]['along_px'], 2),
                  file_px=round(file_joints[a].position_px, 2),
                  offset_px=round(file_joints[a].position_px - rj[b]['along_px'], 2),
                  file_size_px=round(file_joints[a].size_px, 3), reference_step_px=rj[b]['step_px'],
                  size_minus_step_px=(None if rj[b]['step_px'] is None else
                                      round(file_joints[a].size_px - rj[b]['step_px'], 3)))
             for a, b in sorted(fa.items(), key=lambda t: rj[t[1]]['index'])]
    false = []
    for a, f in enumerate(file_joints):
        if a in fa:
            continue
        near = min(ref['printers'], key=lambda p: abs(p['along_px'] - f.position_px), default=None)
        off = None if near is None else f.position_px - near['along_px']
        false.append(dict(file_px=round(f.position_px, 2), size_px=round(f.size_px, 3),
                          nearest_printer_line=None if near is None else near['index'],
                          offset_px=None if off is None else round(off, 2),
                          at_printer_line=bool(off is not None and abs(off) <= LINE_TOL_PX)))
    missed = [dict(index=r['index'], reference_px=round(r['along_px'], 2))
              for b, r in enumerate(rj) if b not in rb]
    return dict(counts=dict(reference=len(rj), file=len(file_joints), found=len(found),
                            missed=len(missed), false=len(false)),
                found=found, missed=missed, false=false)


# ------------------------------------------------------------------ the whole file
def score(file_path: pathlib.Path | str, reference_path: pathlib.Path | str = inputs.REFERENCE) -> dict:
    """The file scored against the list (module doc); plain JSON types."""
    file = sawtooth_file.read(pathlib.Path(file_path))
    listed = json.loads(pathlib.Path(reference_path).read_text())
    refs = {axis: reference_axis(listed, axis) for axis in AXES}
    regions, totals = [], {axis: {} for axis in AXES}
    for region in file.regions:
        axes = {}
        for axis in AXES:
            entry = getattr(region, axis)
            cell, source = _cell(region, axis, file.declared.cell_px)
            s = score_axis(entry.lines, in_region(refs[axis], region, axis), cell)
            axes[axis] = dict(measured=entry.measured, verdict=entry.verdict, cell_px=entry.cell_px,
                              device_px=entry.device_px, cell_source=source, **s)
            for k, v in s['counts'].items():
                totals[axis][k] = totals[axis].get(k, 0) + v
        regions.append(dict(index=region.index, origin_yx=list(region.origin_yx),
                            extent_px=list(region.extent_px), axes=axes))
    return dict(
        file=str(file_path), reference=str(reference_path), capture=file.capture.name,
        capture_sha256=file.capture.sha256, cell_dots=file.declared.cell_dots,
        tolerances=dict(line_px=LINE_TOL_PX, joint_px=JOINT_TOL_PX, min_samples=MIN_SAMPLES,
                        prefilter_px=PREFILTER_PX),
        reference_dots={axis: reference_dots(refs[axis]) for axis in AXES},
        totals=totals, regions=regions,
        joints={axis: score_joints(getattr(file, f'joints_{axis}'), refs[axis]) for axis in AXES},
        notes_keys=sorted(file.notes))


# ------------------------------------------------------------------ the command
_COLS: tuple[tuple[str, str], ...] = (
    ('ref', 'reference_lines'), ('file', 'file_lines'), ('at', 'at_cell'), ('1off', 'one_off'),
    ('dup', 'duplicates'), ('@joint', 'at_joint'), ('false', 'false'), ('missed', 'missed'),
    ('dots', 'dots_or_sign_differ'), ('1off~j', 'one_off_near_joint'), ('false~j', 'false_near_joint'))


def table(result: dict) -> str:
    """The compact table and the lists, as printed."""
    out = [f"{result['file']}", f"  against {result['reference']}",
           'axis  ' + ' '.join(f'{h:>7}' for h, _ in _COLS) + '   offset at cell px: median [p5, p95]']
    for axis in AXES:
        c = result['totals'][axis]
        offs = [r['axes'][axis]['offset_at_cell_px'] for r in result['regions'] if r['axes'][axis]['counts']['file_lines']]
        o = ', '.join(f"{d['median']} [{d['p5']}, {d['p95']}]" for d in offs if d['n'])
        out.append(f'{axis:<5} ' + ' '.join(f'{c.get(k, 0):>7}' for _, k in _COLS) + f'   {o}')
    out.append('joints ref  file found missed false')
    for axis in AXES:
        c = result['joints'][axis]['counts']
        out.append(f"{axis:<6} {c['reference']:>4} {c['file']:>5} {c['found']:>5} {c['missed']:>6} {c['false']:>5}")
    for r in result['regions']:
        for axis in AXES:
            a = r['axes'][axis]
            if not a['counts']['file_lines'] and not a['counts']['reference_lines']:
                continue
            out.append(f"region {r['index']} {axis}: measured {a['measured']}, verdict {a['verdict']}, "
                       f"cell_px {a['cell_px']}, device_px {a['device_px']}")
            for key in ('one_off_lines', 'duplicates', 'at_joint_lines', 'false_lines', 'ambiguous',
                        'dots_or_sign_differ'):
                for item in a[key]:
                    out.append(f'  {key}: {json.dumps(item)}')
            if a['missed_indices']:
                out.append(f"  missed: {a['missed_indices']}")
    for axis in AXES:
        j = result['joints'][axis]
        for key in ('found', 'missed', 'false'):
            for item in j[key]:
                out.append(f'joint {axis} {key}: {json.dumps(item)}')
    out.append(f"reference dots: {json.dumps(result['reference_dots'])}")
    out.append(f"notes keys: {result['notes_keys']}")
    return '\n'.join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('file', type=pathlib.Path)
    parser.add_argument('--reference', type=pathlib.Path, default=inputs.REFERENCE)
    parser.add_argument('--out', type=pathlib.Path, default=None)
    args = parser.parse_args(argv)
    result = score(args.file, args.reference)
    print(table(result))
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
