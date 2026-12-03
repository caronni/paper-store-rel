"""eval_lines.py -- the evaluation list for the lab's check step (reinsert_lines_v2.py --step check).

The lab's check lays the page's ground truth over the scan and the repaired twin and needs, from
the line list, the page affine (cells -> scan px, whose signs carry the page's orientation) and
each line's cell index (the thinned cell of the ground truth).  The blind list has neither: the
detector knows no page and no address.  For the EVALUATION only (the repair stays blind) this
script writes a copy of the blind list with those fields filled from the lab's list of the same
scan and from the comparison's pairs: a blind line paired with a lab printer line takes the lab's
index; every other blind line (a false one, or one paired with a lab joint) takes the index the
lab's page affine gives at its median position (the END is the edge after the thinned cell, so
the index is round(coordinate) - 1 on an axis of positive sign and round(coordinate) on one of
negative sign).  `points` and the joints are the blind list's as they are.

    PYTHONPATH=src:. env/bin/python measure/e049_blind_steps/eval_lines.py --blind-lines B.json --lab-lines L.json --compare C.json --out B.eval.json
"""
import argparse, json, pathlib
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blind-lines', required=True); ap.add_argument('--lab-lines', required=True)
    ap.add_argument('--compare', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    B = json.load(open(a.blind_lines)); L = json.load(open(a.lab_lines)); C = json.load(open(a.compare))
    A = np.array(L['page_affine_cells_to_px'], float)
    Ai = np.linalg.inv(A[:, :2])
    B['page_affine_cells_to_px'] = L['page_affine_cells_to_px']
    B['page_lock'] = L['page_lock']; B['page_pitch_px'] = L['page_pitch_px']; B['page_rot_mrad'] = L['page_rot_mrad']
    B['field_cells_yx'] = L['field_cells_yx']
    B['eval_note'] = ('page affine, page lock and the line indices taken from the lab list %s and the comparison %s for the '
                      'evaluation of the repair by the lab\'s check step; the repair itself used none of them' % (a.lab_lines, a.compare))
    paired = {}
    for ax in ('rows', 'cols'):
        for pr in C['lines']['axes'][ax]['pairs']:
            b = pr['blind']; l = pr['lab']
            if b['src'] == ax and l['family'] == 'printer' and l['index'] is not None:
                paired[(ax, b['json_idx'])] = int(l['index'])
    n_lab = n_aff = 0
    for ax, k in (('rows', 0), ('cols', 1)):
        sgn = 1 if A[k, k] > 0 else -1
        for i, l in enumerate(B[ax]['lines']):
            if (ax, i) in paired:
                l['index'] = paired[(ax, i)]; l['index_from'] = 'lab'; n_lab += 1
            else:
                pts = np.array(l['points'], float)
                if ax == 'rows':
                    x = float(np.median(pts[:, 0])); y = float(np.interp(x, pts[np.argsort(pts[:, 0]), 0], pts[np.argsort(pts[:, 0]), 1]))
                else:
                    y = float(np.median(pts[:, 0])); x = float(np.interp(y, pts[np.argsort(pts[:, 0]), 0], pts[np.argsort(pts[:, 0]), 1]))
                cell = Ai @ (np.array([y, x]) - A[:, 2])
                coord = cell[k]
                l['index'] = int(round(coord)) - (1 if sgn > 0 else 0); l['index_from'] = 'affine'; n_aff += 1
            l['wandering'] = False
    B['eval_indices'] = dict(from_lab=n_lab, from_affine=n_aff)
    pathlib.Path(a.out).write_text(json.dumps(B, indent=1))
    print(f'{a.out}: indices from the lab {n_lab}, from the affine {n_aff}; rows {len(B["rows"]["lines"])} cols {len(B["cols"]["lines"])} joints {len(B["joints"]["lines"])}')


if __name__ == '__main__':
    main()
