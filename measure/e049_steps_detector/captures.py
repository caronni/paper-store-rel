"""The material of measure/e049_steps_detector (README, "Material"): every capture by name, with
its path, k (the format's dots per cell, `color_sites.cell_dots_of`), its format and the dpi a
decode declares for it.  All read only.

Sets:
  untouched  the 14 e049 scans (stage5-cmy8-{2400,1200}-p{1..7}.tiff)
  twins      their 14 lab-repaired twins (...-p{n}-reinserted.tiff): healthy, a correct detector
             finds nothing
  ab         the healthy real captures of measure/mapping_ab's five cases (its README, "Cases"):
             the stage-4 K page at 540 and 600 dpi, e048's K strips at 2400 dpi (two captures),
             e048's colour sheet at 600 and 2400 dpi
  p7         the one capture of the port's check against scratch/e049-steps-port/
"""
from __future__ import annotations

from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parents[2]
ROOT: str = str(next((d for d in (_ROOT, *_ROOT.parents) if (d / 'env/bin/python').exists()), _ROOT))  # the main checkout, bootstrap/env.py's rule
TYPED = f'{ROOT}/scratch/typed-11-11'
LAB = f'{ROOT}/scratch/e049/runs/machine-1'
LAB_V1_P7 = f'{TYPED}/dots-2400/reinsert/lines-p7.json'
RED = f'{ROOT}/scratch/e049-blind'                 # the red-reference batch (blind.py at 32eccf7f)
MEAN3_OLD = f'{ROOT}/scratch/e049-blind/mean3'     # the two mean-of-three lists (blind.py d405514a)
STAGE5_FORMAT = '1i300-cmy8-r0775x0850x0700-p120-v1@52x36'   # the e049 decodes' --format
OUT = 'scratch/e049-steps-detector'


def scan_name(dpi: int, n: int) -> str:
    return f'stage5-cmy8-{dpi}-p{n}'


JOBS = [(2400, n) for n in range(1, 8)] + [(1200, n) for n in range(1, 8)]


def _stage5(twin: bool) -> list[dict]:
    out = []
    for dpi, n in JOBS:
        name = scan_name(dpi, n) + ('-reinserted' if twin else '')
        out.append(dict(name=name, path=f'{TYPED}/{name}.tiff', k=2, format=STAGE5_FORMAT, dpi=dpi,
                        group='twin' if twin else 'untouched', scan=scan_name(dpi, n)))
    return out


AB = [
    dict(name='k-stage4-90pct-540', path=f'{ROOT}/scratch/typed-11-08/stage3p1-600dpi-vec.pgm', k=3,
         format='c3-k-r0547@35x24', dpi=540, group='ab'),
    dict(name='k-stage4-100pct-600', path=f'{ROOT}/scratch/typed-11-08/stage3p1-600dpi.pgm', k=3,
         format='c3-k-r0547@35x24', dpi=600, group='ab'),
    dict(name='k-e048-a-strips-2400-1', path=f'{ROOT}/scratch/e048/captures/fine-k-cuts-2400-1.tiff', k=2,
         format='c2-k-r0547-p300@20x20', dpi=2400, group='ab'),
    dict(name='k-e048-a-strips-2400-2', path=f'{ROOT}/scratch/e048/captures/fine-k-cuts-2400-2.tiff', k=2,
         format='c2-k-r0547-p300@20x20', dpi=2400, group='ab'),
    dict(name='cmy-e048-d-600-whole', path=f'{ROOT}/scratch/e048/captures/fine-cmy-cuts-600-whole.tiff', k=2,
         format='c2-cmy-r0547-p200@20x20', dpi=600, group='ab'),
    dict(name='cmy-e048-d-2400-1', path=f'{ROOT}/scratch/e048/captures/fine-cmy-cuts-2400-1.tiff', k=2,
         format='c2-cmy-r0547-p200@20x20', dpi=2400, group='ab'),
]

SETS = {'untouched': _stage5(False), 'twins': _stage5(True), 'ab': AB,
        'p7': [c for c in _stage5(False) if c['name'] == 'stage5-cmy8-2400-p7']}
ALL = {c['name']: c for s in ('untouched', 'twins', 'ab') for c in SETS[s]}


def lab_list(dpi: int, n: int) -> tuple[str, str]:
    """The lab's list for an untouched scan and why, as measure/e049_blind_steps/run_all.sh chooses:
    the v2 list of the run's machine 1 folder, but for 2400-p7 the v1 list, since the machine 1 list of
    that page carries no `joints` block and the v1 list carries the 11 joints as its `wandering`
    column lines."""
    if (dpi, n) == (2400, 7):
        return LAB_V1_P7, 'v1 (the machine 1 list of 2400-p7 has no joints block)'
    return f'{LAB}/{scan_name(dpi, n)}-reinserted.lines.json', 'v2'


def joints_ref(dpi: int, n: int) -> list[float]:
    """run_all.sh's joints reference: for each joint k the median x over the lab's v2 lists of the
    other pages at the same resolution (the same scanner); the v1 list of 2400-p7 places a joint at
    a wandering cell index instead."""
    import json
    import numpy as np
    xs = []
    for k in range(1, 8):
        if k == n:
            continue
        try:
            J = json.load(open(f'{LAB}/{scan_name(dpi, k)}-reinserted.lines.json'))['joints']['lines']
            xs.append([j['x_px'] for j in J])
        except Exception:
            pass
    m = min(len(x) for x in xs) if xs else 0
    return [float(f'{np.median([x[i] for x in xs]):.3f}') for i in range(m)]
