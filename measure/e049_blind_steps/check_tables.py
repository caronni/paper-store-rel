"""check_tables.py -- the lab's check step on the blind twins, beside its numbers for the lab's own twins.

Reads SCAN.blind.tiff.check.json (written by reinsert_lines_v2.py --step check on a blind twin,
see run_check.sh) and the lab's SCAN-reinserted.tiff.check.json of the record
(scratch/e049/runs/machine-1/), and prints T7: per scan, the grid before the repair (the scan) and
after it (the lab's twin, the blind twin): the cell pitch, the rms of the row and column positions
about one affine per tile, the median absolute step left at the former row lines, column lines and
joints, and the raw single-threshold cell error per plane over all cells, on the former thinned
cells, elsewhere and on the joint cells.  Every number is read from a file.

    PYTHONPATH=src:. env/bin/python measure/e049_blind_steps/check_tables.py --dir scratch/e049-blind --lab scratch/e049/runs/machine-1 --out scratch/e049-blind/check-tables.md [--json ...]
"""
import argparse, json, pathlib


def load(p):
    try:
        return json.load(open(p))
    except FileNotFoundError:
        return None


def g(d, *ks):
    for k in ks:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def f(v, nd=3):
    return 'not in the file' if v is None else (f'{v:.{nd}f}' if isinstance(v, (int, float)) else str(v))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='scratch/e049-blind'); ap.add_argument('--lab', default='scratch/e049/runs/machine-1')
    ap.add_argument('--out', required=True); ap.add_argument('--json', default=None)
    a = ap.parse_args()
    names = [f'stage5-cmy8-{d}-p{n}' for d in (2400, 1200) for n in range(1, 8)]
    rows = []; out_json = {}
    for name in names:
        B = load(pathlib.Path(a.dir) / f'{name}.blind.tiff.check.json')
        Lc = load(pathlib.Path(a.lab) / f'{name}-reinserted.tiff.check.json')
        if B is None and Lc is None:
            continue
        rec = {}
        for tag, C in (('scan (blind check)', g(B, 'before')), ('scan (lab check)', g(Lc, 'before')), ('lab twin', g(Lc, 'after')), ('blind twin', g(B, 'after'))):
            rec[tag] = dict(tiles=g(C, 'tiles'), pitch_y=g(C, 'pitch_y_px'), pitch_x=g(C, 'pitch_x_px'),
                            row_rms=g(C, 'row_resid_rms_px'), col_rms=g(C, 'col_resid_rms_px'),
                            step_rows=g(C, 'row_step_at_lines_px', 'median_abs'), step_cols=g(C, 'col_step_at_lines_px', 'median_abs'),
                            step_joints=g(C, 'col_step_at_joints_px', 'median_abs'),
                            thin_width_rows=g(C, 'thin_cell_width_dev_px', 'rows', 'median'), thin_width_cols=g(C, 'thin_cell_width_dev_px', 'cols', 'median'),
                            err={pl: dict(all=g(C, 'raw_cell_error', pl, 'all'), thin=g(C, 'raw_cell_error', pl, 'on_former_thin_cells'),
                                          elsewhere=g(C, 'raw_cell_error', pl, 'elsewhere'), joints=g(C, 'raw_cell_error', pl, 'on_joint_cells')) for pl in ('C', 'M', 'Y')},
                            cells=g(C, 'cells'), former_thin=g(C, 'former_thin_cells'), joint_cells=g(C, 'joint_cells'))
        rec['eval_indices'] = None
        E = load(pathlib.Path(a.dir) / f'{name}.blind.eval.lines.json')
        if E is not None:
            rec['eval_indices'] = E.get('eval_indices')
        out_json[name] = rec
        rows.append((name, rec))
    md = ['# T7. The lab\'s check step on the blind twins, beside the lab\'s own twins', '',
          'From `SCAN.blind.tiff.check.json` (the lab\'s `reinsert_lines_v2.py --step check` run on the scan and the blind twin with the '
          'evaluation list of `eval_lines.py`, which carries the lab\'s page affine and line indices for the evaluation only) and from '
          'the record\'s `SCAN-reinserted.tiff.check.json` (the same check on the scan and the lab\'s twin). Pitch: the cell pitch '
          'against a uniform lattice, y / x px; rms: the row / column positions about one affine per tile, px; step: the median '
          'absolute step left at the former row lines / column lines / joints, px (the lab\'s v1 twin of page 7 carries no joint '
          'figure); thin width: the median deviation of the former thinned cells\' width from a full cell, rows / cols, px. '
          '"scan" rows are the unrepaired scan as each check measured it (the sets of former thinned cells differ where the '
          'blind list\'s lines differ from the lab\'s).', '',
          '| scan | measured | tiles | pitch y / x px | rms rows / cols px | step rows / cols / joints px | thin width rows / cols px |',
          '|---|---|---|---|---|---|---|']
    for name, rec in rows:
        for tag in ('scan (lab check)', 'scan (blind check)', 'lab twin', 'blind twin'):
            r = rec[tag]
            md.append(f'| {name} | {tag} | {f(r["tiles"], 0)} | {f(r["pitch_y"], 4)} / {f(r["pitch_x"], 4)} | {f(r["row_rms"])} / {f(r["col_rms"])} | '
                      f'{f(r["step_rows"])} / {f(r["step_cols"])} / {f(r["step_joints"])} | {f(r["thin_width_rows"])} / {f(r["thin_width_cols"])} |')
    md += ['', 'T7b. The raw single-threshold cell error per plane (as the check measures it: one threshold per plane and tile on the '
           'channel that sees the plane), over all cells / on the former thinned cells / elsewhere / on the joint cells; the lab\'s '
           'own record (e049 T3) gives the same for its twins.', '',
           '| scan | measured | plane | all | former thinned cells | elsewhere | joint cells | cells / former thinned / joint |', '|---|---|---|---|---|---|---|---|']
    for name, rec in rows:
        for tag in ('scan (lab check)', 'lab twin', 'blind twin'):
            r = rec[tag]
            for pl in ('C', 'M', 'Y'):
                e = r['err'][pl]
                md.append(f'| {name} | {tag} | {pl} | {f(e["all"], 4)} | {f(e["thin"], 4)} | {f(e["elsewhere"], 4)} | {f(e["joints"], 4)} | '
                          f'{f(r["cells"], 0)} / {f(r["former_thin"], 0)} / {f(r["joint_cells"], 0)} |')
    md += ['', 'T7c. The evaluation lists: how many blind lines took their cell index from the lab\'s paired line and how many from the lab\'s page affine.', '',
           '| scan | from the lab | from the affine |', '|---|---|---|']
    for name, rec in rows:
        ei = rec['eval_indices'] or {}
        md.append(f'| {name} | {f(ei.get("from_lab"), 0)} | {f(ei.get("from_affine"), 0)} |')
    text = '\n'.join(md) + '\n'
    pathlib.Path(a.out).write_text(text)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(out_json, indent=1))
    print(text)


if __name__ == '__main__':
    main()
