"""M4: M3's four certificate variants with run A's standing plane fields
fed to the read (the owner's go of 2026-11-22).  The lane head on all 354
lane-1 windows, as run.py's `lane` job, but `region_job(...,
plane_fields=<run A's final solve, C, M, Y>)`: build_region_inputs then
samples both arms (base at the pose, corrected through the fields) and
select_registration_arm's three-way gate picks.

Reuses run.py (init_worker, certs_before, score_row, decode_block,
cover_full_tiles) and read_lane.py (evidence, head_stats) unchanged.  One
observer is added here, on `color_region_head.fit_detector` (the call
select_registration_arm makes for each arm, base first, then corrected):
it records each call's DetectorFit legs and returns the result unchanged,
so the two arms' held-out losses are kept beside the one the gate chose.

Fields come from export_fields.py's pickle (FIELDS below), rebuilt as
data.PlaneField and passed as the tuple store.page_plane_fields(6) would
return.

usage:
  PYTHONPYCACHEPREFIX=<scratch>/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  PYTHONPATH=<tree 1ad387ee>:<this folder> <env>/bin/python -P run_fields.py m4 [procs]
"""
from __future__ import annotations

import multiprocessing as mp
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

SCRATCH2: Path = Path('<tmp>/window2')
FIELDS: Path = SCRATCH2 / 'fields_A.pkl'
PAGE: int = 6

#: M3's variants (run.py SPECS['m3'] plus the no-certificate lane), with fields.
VARIANTS: list[tuple[str, int | None]] = [('i_none', None), ('ii_lt453', 453),
                                          ('iii_lt798', 798), ('iv_all', 10 ** 9)]
DECODE: list[int] = [0, 5, 0, 36]

ARMS: list[dict] = []


def _legs(fitres: object) -> dict | None:
    if fitres is None:
        return None
    return dict(heldout_loss=float(fitres.heldout_loss),
                word_heldout_loss=float(fitres.word_heldout_loss),
                dust_heldout_loss=float(fitres.dust_heldout_loss))


def init_fields_worker() -> None:
    import run
    run.init_worker()
    from holo.receiver import data
    from holo.receiver.plugins import color_region_head as CRH
    orig = CRH.fit_detector

    def _obs_fit_detector(*a: object, **k: object) -> object:
        r = orig(*a, **k)
        ARMS.append(dict(legs=_legs(r[0]), reason=r[1]))
        return r

    CRH.fit_detector = _obs_fit_detector
    raw = pickle.load(open(FIELDS, 'rb'))
    fields = tuple(data.PlaneField(**raw[(PAGE, p)]) if (PAGE, p) in raw else None
                   for p in range(3))
    run.G['plane_fields'] = fields


def job(spec: dict) -> dict:
    import run
    G = run.G
    RL, CR = G['RL'], G['CR']
    from holo.receiver.plugins.color_region_head import StackConfig
    t0 = time.time(); c0 = time.process_time()
    certs = run.certs_before(spec['cert_before'])
    RL.LAST.clear(); ARMS.clear()
    res = CR.region_job(G['row'], G['geom'], tuple(G['wins'][w] for w in G['wids']), (),
                        G['planes'], certs, StackConfig(), G['cap'], run.LEVEL,
                        plane_fields=G['plane_fields'])
    kept: list = []
    rows, lane, reason = RL.evidence(res, kept)
    hs = RL.head_stats(lane)
    stack = RL.LAST.get('stack')
    inputs = RL.LAST.get('inputs')
    out: dict = dict(spec=spec, reason=reason, head=hs, fit_cpu_s=float(res.cpu_s),
                     n_certs=len(certs), full_tiles_cover=run.cover_full_tiles(certs),
                     arms=list(ARMS), stack_adopted=None if stack is None else bool(stack.adopted),
                     corrected_built=None if inputs is None else inputs.corrected is not None,
                     field_revision=None if lane is None or lane.head is None
                     else int(lane.head.field_revision),
                     scores={w: run.score_row(rows.get(G['wins'][w].patch_ordinal)) for w in G['wids']})
    if lane is not None and lane.head is not None:
        out['decode'] = run.decode_block(kept, DECODE, certs)
    out['wall_s'] = time.time() - t0
    out['cpu_s'] = time.process_time() - c0
    out['pid'] = os.getpid()
    return out


def main() -> None:
    procs = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    specs = [dict(kind='m4', name=n, cert_before=lim) for n, lim in VARIANTS]
    t0 = time.time()
    results = []
    with mp.get_context('spawn').Pool(procs, initializer=init_fields_worker) as pool:
        for i, r in enumerate(pool.imap_unordered(job, specs, chunksize=1)):
            results.append(r)
            print(f'[m4] {i + 1}/{len(specs)} {r["spec"]["name"]} reason {r["reason"]} '
                  f'adopted(corrected) {r["stack_adopted"]} arms {r["arms"]} '
                  f'cpu {r["cpu_s"]:.1f} s wall {r["wall_s"]:.1f} s (stage wall {time.time() - t0:.0f} s)',
                  flush=True)
    wall = time.time() - t0
    cpu = sum(r['cpu_s'] for r in results)
    print(f'[m4] DONE jobs {len(results)} procs {procs} wall {wall:.1f} s job-cpu {cpu:.1f} s', flush=True)
    pickle.dump([dict(stage='m4', procs=procs, wall_s=wall, job_cpu_s=cpu)] + results,
                open(SCRATCH2 / 'm4.pkl', 'wb'))


if __name__ == '__main__':
    assert sys.argv[1] == 'm4', sys.argv
    main()
