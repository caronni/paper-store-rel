"""K4 "fit provisional, read exact": the first design test of the
certified-label failure mode (the owner's go of 2026-11-22: "ok, measure
out the fix"; README.md §5).  The receiver's colour read as a library on
run A's record of page 7, lane 1, 354 windows, tree 1ad387ee, through
run_labels.py's machinery (its worker initializer, the label hook, its
fit and decode jobs, unchanged): no receiver decode, no run.

THE SWITCH.  In the receiver (color_region_head.finish_region_stack) the
context bins `ctx.region_context_bins(rows, evidence_of, cmy8, state_ids)`
are computed once and serve both the fit population (`known_bins =
selection.gather(bins)`, the curves and the gate) and the emission
(`StackResult.context_bins`, read by region_job for every emitted row).
K4 splits them: `color_region.fit_region_stack` (the name region_job
calls; read_lane.py's observer under it) is wrapped so that

  * during the fit, `color_region_ctx.region_context_bins` runs with
    run_labels' K2 patch on (every row's known mask all False: every
    neighbour the head's provisional read, pilots and certified cells
    alike), and the call's arguments are captured;
  * after the StackResult comes back, if it carries context bins (the
    context head stood), the bins are recomputed by the same function
    with the K2 patch OFF (today's bins, EXACT BITS WIN) on the SAME rows
    and the SAME `evidence_of` (the selected fit's context-free evidence)
    and the result is `dataclasses.replace(stack, context_bins=exact)`,
    so region_job emits every row with exact bins.

The wrapper's two modes are parameters, K4 = fit provisional, read exact;
its checks are fit exact / read exact (the default, through the replace
path) and fit provisional / read provisional (= K2), plus the wrapper
installed and off.

Jobs (each writes <FIX>/job_<name>.pkl): `chk_*` the wrapper's checks
(pilots-only, with the field, no block decode); `k4_<v>_<read>` K4 for
(a) pilots only, (b') the 121 real tiles (hook, truth bits), (c) draw 1,
(f600) the real certificates before 600 (51 fully certified tiles),
(fall) all the real certificates (570); `f_all_<read>` the default fit
with all the certificates (M3 / M4 (iv) re-run in this instrument: the
record keeps neither the per-tile scores nor the evidence rows); every
fit job with the block decode (tile rows 0-4); `dec_<src>_<ty0>` the
whole-page decode (read_lane.decode_tiles over every tile, every stream,
tiles.STAGE_SCAN) on the evidence rows of k4_a_field, f_all_field and
k4_fall_field (the pilots-only default's is S4's dec_a_field, reused).

usage:
  PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<fix>/pycache OMP_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  PYTHONPATH=<tree 1ad387ee>:<this folder>:<worktree root> \
  <env>/bin/python -P run_fix.py runk4 [procs] [only-names,comma]
"""
from __future__ import annotations

import dataclasses
import multiprocessing as mp
import os
import pickle
import sys
import time
import traceback
from pathlib import Path
from typing import Callable

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_labels as RLB  # noqa: E402  (puts the window folder and the worktree root on sys.path)

#: This measurement's scratch (job pickles, evidence rows); the recorded
#: jobs of run_labels stay in RLB.SC (`labels/`), read only.
FIX: Path = Path(os.environ.get('FIX_SCRATCH', str(RLB.SP / 'fix')))
LAB: Path = RLB.SC
#: The wrapper's state, set per job from its spec: on = the wrapper splits
#: the bins; fit / read = 'provisional' | 'exact'; phase = 'fit' while the
#: wrapped fit_region_stack runs.
K4STATE: dict[str, object] = dict(on=False, fit='exact', read='exact', phase=None)
#: Per wrapped fit: bins calls during the fit, whether the stack carried
#: bins, and how many (row, cell, plane) bins the read changed.
K4LOG: list[dict] = []
ALL_LIMIT: int = 10 ** 9


# ------------------------------------------------------------ the workers
def init_fix_worker() -> None:
    """run_labels' initializer (the hook, the K2 / K3 switches, the
    observers, the fields), then the K4 wrapper over it."""
    RLB.init_labels_worker()
    RLB.SC = FIX
    from holo.receiver.plugins import color_region_ctx as CTX
    k2_bins: Callable = CTX.region_context_bins  # run_labels' K2 patch
    captured: dict[str, object] = {}

    def _capture_bins(rows: tuple, evidence_of: Callable, cmy8: bool,
                      state_ids: tuple | None = None) -> tuple:
        if K4STATE['on'] and K4STATE['phase'] == 'fit':
            captured['args'] = (rows, evidence_of, cmy8, state_ids)
            captured['n'] = int(captured.get('n', 0)) + 1
        return k2_bins(rows, evidence_of, cmy8, state_ids)

    CTX.region_context_bins = _capture_bins
    CR = RLB.G['CR']; RL = RLB.G['RL']
    inner: Callable = CR.fit_region_stack  # read_lane's observer over the receiver's

    def _k4_stack(*a: object, **k: object) -> object:
        if not K4STATE['on']:
            return inner(*a, **k)
        captured.clear()
        RLB.KSTATE['bins_provisional'] = K4STATE['fit'] == 'provisional'
        K4STATE['phase'] = 'fit'
        try:
            stack = inner(*a, **k)
        finally:
            K4STATE['phase'] = None
        rec: dict = dict(bins_calls=int(captured.get('n', 0)), had_bins=stack.context_bins is not None,
                         fit=K4STATE['fit'], read=K4STATE['read'])
        if stack.context_bins is not None:
            assert rec['bins_calls'] == 1, rec
            rows, ev, cmy8, sids = captured['args']
            RLB.KSTATE['bins_provisional'] = K4STATE['read'] == 'provisional'
            read_bins = k2_bins(rows, ev, cmy8, sids)
            fit_bins = stack.context_bins
            rec['bins_total'] = int(sum(np.asarray(b).size for b in fit_bins))
            rec['bins_changed'] = int(sum(np.count_nonzero(np.asarray(f) != np.asarray(r))
                                          for f, r in zip(fit_bins, read_bins)))
            stack = dataclasses.replace(stack, context_bins=read_bins)
            RL.LAST['stack'] = stack
        RLB.KSTATE['bins_provisional'] = False
        K4LOG.append(rec)
        return stack

    CR.fit_region_stack = _k4_stack


def job(spec: dict) -> dict:
    t0 = time.time(); c0 = time.process_time()
    try:
        if spec['kind'] == 'fit':
            k4 = spec.get('k4')
            K4STATE.update(on=k4 is not None, fit=(k4 or ('exact', 'exact'))[0],
                           read=(k4 or ('exact', 'exact'))[1], phase=None)
            K4LOG.clear()
            out = RLB.fit_job(spec)
            out['k4'] = list(K4LOG)
        else:
            out = RLB.decode_job(spec)
    except Exception:  # noqa: BLE001 -- reported, the stage goes on
        out = dict(spec=spec, error=traceback.format_exc())
    finally:
        K4STATE.update(on=False, fit='exact', read='exact', phase=None)
        RLB.KSTATE['bins_provisional'] = False
    out['wall_s'] = time.time() - t0
    out['cpu_s'] = time.process_time() - c0
    out['pid'] = os.getpid()
    return out


# ------------------------------------------------------------ the stage
def specs_k4() -> list[dict]:
    """The label sets from the recorded specs (labels/specs.pkl: the 121
    tiles before 798, draw 1), so they are the recorded jobs' own."""
    rec = pickle.load(open(LAB / 'specs.pkl', 'rb'))
    c121 = list(rec['c121']); c1 = list(rec['draws']['c1'])
    assert len(c121) == 121 and len(c1) == 121
    lab = dict(a=dict(mode='none'), b=dict(mode='hook', codes=c121), c1=dict(mode='hook', codes=c1),
               f600=dict(mode='real', limit=600), fall=dict(mode='real', limit=ALL_LIMIT))
    K4 = ('provisional', 'exact')
    S: list[dict] = []
    # rows for the whole-page decodes first
    S.append(dict(RLB.fit_spec('k4_a_field', lab['a'], True, 0, save_rows=True), k4=K4))
    S.append(dict(RLB.fit_spec('k4_fall_field', lab['fall'], True, 0, save_rows=True), k4=K4))
    S.append(dict(RLB.fit_spec('f_all_field', lab['fall'], True, 0, save_rows=True)))
    # the wrapper's checks
    S.append(dict(RLB.fit_spec('chk_off_a_field', lab['a'], True, 1), decode=False))
    S.append(dict(RLB.fit_spec('chk_ee_a_field', lab['a'], True, 1), decode=False, k4=('exact', 'exact')))
    S.append(dict(RLB.fit_spec('chk_pp_a_field', lab['a'], True, 1), decode=False,
                  k4=('provisional', 'provisional')))
    for fld, tag in ((True, 'field'), (False, 'pose')):
        for v in ('a', 'b', 'c1', 'f600', 'fall'):
            name = f'k4_{v}_{tag}'
            if name in ('k4_a_field', 'k4_fall_field'):
                continue
            S.append(dict(RLB.fit_spec(name, lab[v], fld, 3), k4=K4))
    S.append(dict(RLB.fit_spec('f_all_pose', lab['fall'], False, 3)))
    for src in ('k4_a_field', 'f_all_field', 'k4_fall_field'):
        for ty0, ty1 in RLB.DECODE_BANDS:
            S.append(dict(kind='decode', name=f'dec_{src}_{ty0}', rows_of=src, ty0=ty0, ty1=ty1,
                          prio=2, deps=(src,)))
    return S


def run_k4(procs: int, only: set[str] | None) -> None:
    FIX.mkdir(parents=True, exist_ok=True)
    specs = specs_k4()
    if only:
        specs = [s for s in specs if s['name'] in only]
    pending = list(specs)
    pickle.dump(dict(specs=specs), open(FIX / 'specs_k4.pkl', 'wb'))
    done: dict = {}
    inflight: dict = {}
    t0 = time.time()
    log = open(FIX / 'run_k4.log', 'a')

    def say(msg: str) -> None:
        line = f'[{time.strftime("%H:%M:%S")} +{time.time() - t0:6.0f}s] {msg}'
        print(line, flush=True); log.write(line + '\n'); log.flush()

    say(f'start: {len(pending)} jobs, {procs} processes, scratch {FIX}')
    with mp.get_context('spawn').Pool(procs, initializer=init_fix_worker) as pool:
        while pending or inflight:
            while len(inflight) < procs:
                ready = [s for s in pending if all(d in done for d in s['deps'])]
                if not ready:
                    break
                s = min(ready, key=lambda x: x['prio'])
                pending.remove(s)
                inflight[s['name']] = pool.apply_async(job, (s,))
                say(f'launch {s["name"]}')
            for name, ar in list(inflight.items()):
                if not ar.ready():
                    continue
                r = ar.get()
                del inflight[name]
                done[name] = r
                pickle.dump(r, open(FIX / f'job_{name}.pkl', 'wb'), protocol=pickle.HIGHEST_PROTOCOL)
                if 'error' in r:
                    say(f'ERROR {name}: {r["error"]}')
                else:
                    extra = ''
                    if r['spec']['kind'] == 'fit':
                        h = r['head']
                        extra = (f'reason {r["reason"]} heldout {h.get("heldout_loss", float("nan")):.4f} '
                                 f'context {h.get("context")} ({h.get("curves_applied")}) '
                                 f'certknown {h.get("n_certified_known")} supp {len(r["suppressed"])} k4 {r["k4"]}')
                    say(f'done {name} cpu {r["cpu_s"]:.1f} s wall {r["wall_s"]:.1f} s {extra}')
            time.sleep(0.5)
    cpu = sum(r['cpu_s'] for r in done.values())
    say(f'DONE jobs {len(done)} procs {procs} wall {time.time() - t0:.1f} s job-cpu {cpu:.1f} s')


if __name__ == '__main__':
    assert sys.argv[1] == 'runk4', sys.argv
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    only = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
    run_k4(n, only)
