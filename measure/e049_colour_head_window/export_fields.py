"""Run A's standing plane fields as plain dicts, for M4.

Reads run A's facts.npz through tree 1ad387ee's snapshot (the CaptureSteps
family), keeps every data.PlaneField fact, and per (page, plane) the one
with the highest `ordinal` (the store's fold, `store_folds._adopts` on
`data.plane_field_ordinal`: the final solve).  Reads only; absolute
paths, so it runs from any cwd:
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<tree 1ad387ee> \
    <env>/bin/python -P export_fields.py <out.pkl>"""
from __future__ import annotations

import dataclasses
import pickle
import sys
from pathlib import Path

import numpy as np
from holo.receiver import data, snapshot

RUN: Path = Path('<repo>/'
                 'scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787')


def main() -> None:
    facts = snapshot.read(RUN / 'facts.npz')
    fields = [f for f in facts if isinstance(f, data.PlaneField)]
    standing: dict[tuple[int, int], data.PlaneField] = {}
    for f in fields:
        key = (int(f.page), int(f.plane))
        if key not in standing or data.plane_field_ordinal(f) > data.plane_field_ordinal(standing[key]):
            standing[key] = f
    print('PlaneField facts', len(fields),
          'per (page, plane): ordinals', sorted((k, int(f.ordinal)) for f in fields for k in [(f.page, f.plane)]))
    out = {}
    for key, f in sorted(standing.items()):
        d = {x.name: getattr(f, x.name) for x in dataclasses.fields(f)}
        dd = np.asarray(f.delta_dots_xy, np.float64)
        print('standing', key, 'ordinal', f.ordinal, 'shape', dd.shape,
              'n_obs', f.n_observations, 'n_captures', f.n_captures,
              '|delta| dots median %.3f p90 %.3f max %.3f' % tuple(
                  np.quantile(np.hypot(dd[..., 0], dd[..., 1]), [0.5, 0.9, 1.0])),
              'mean dx %.3f dy %.3f' % (dd[..., 0].mean(), dd[..., 1].mean()))
        out[key] = d
    pickle.dump(out, open(sys.argv[1], 'wb'))


if __name__ == '__main__':
    main()
