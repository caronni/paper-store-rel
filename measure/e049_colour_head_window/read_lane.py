"""The receiver's own colour read (plugins/color_region) called as a
library, on the tree PYTHONPATH selects.  Copied from
measure/e049_colour_head/read_lane.py on branch claude/placement-sawtooth-ea6003
(the sister instrument), with these adaptations, nothing else changed:

  1. PLANES is the absolute path of run A's level rasters (the sister's
     was relative to its worktree).
  2. An observer on `color_region.build_region_inputs` and
     `color_region.fit_region_stack`: both are wrapped so that the last
     RegionInputs and StackResult a `region_job` built are kept in
     `LAST` (the wrapper calls the original and returns its result
     unchanged; the read is the receiver's to the bit).  `head_stats`
     reads the head's statistics off them: the QDA state means, the
     pooled within-class covariance diagonal of the fit side (computed
     as `color_model.fit_qda` does, before its ridge), the per-state
     feature std and count on the fit side, the per-state label counts
     on both sides, the three PAVA maps at fixed raw LLRs, and the
     context verdict.
  3. `main()` is kept as the sister's for reference; `run.py` imports the
     functions.

It must run under tree 1ad387ee (run A's own tree): that tree's
`data.Placement` carries the step terms (print_steps, scan_joints) and
its `region_window` reads them through `page_map.pose_for`; this
worktree's tree has neither, so `placement_of` would drop the terms.

Windows are built by the receiver's own `color_region.region_window`
on a duck-typed store (placement, level scale, row), the planes are the
run's own level rasters, and the read is `region_job` (fit and read)
and `assembly_job` (the standing head applied), as `prepare_color`
calls them.

usage (sister's): read_lane.py <export.pkl> <spec.json> <out.pkl>"""
from __future__ import annotations

import json
import pickle
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
from holo.receiver import data
from holo.receiver.format import identity
from holo.receiver.plugins import color_region as CR
from holo.receiver.plugins.color_region_head import StackConfig

FID: str = '1i300-cmy8-r0775x0850x0700-p120-v1@52x36'
PLANES: Path = Path('<repo>/'
                    'scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/4c0d2a128a15')
SCALES: dict[int, Fraction] = {0: Fraction(4), 1: Fraction(2), 2: Fraction(1)}
#: Raw per-plane LLRs at which the PAVA maps are evaluated.
RAW_LLR_GRID: np.ndarray = np.array([-8.0, -4.0, -2.0, 0.0, 2.0, 4.0, 8.0])

# ---- the observer (adaptation 2) -------------------------------------
LAST: dict[str, object] = {}
_orig_inputs = CR.build_region_inputs
_orig_stack = CR.fit_region_stack


def _obs_inputs(*a: object, **k: object) -> object:
    r = _orig_inputs(*a, **k)
    LAST['inputs'] = r
    return r


def _obs_stack(*a: object, **k: object) -> object:
    r = _orig_stack(*a, **k)
    LAST['stack'] = r
    return r


CR.build_region_inputs = _obs_inputs
CR.fit_region_stack = _obs_stack


class _Level:
    def __init__(self, scale: Fraction) -> None:
        self.scale = scale


class Store:
    """What region_window reads of a store: placement, level, row."""
    def __init__(self, row: object, placements: dict) -> None:
        self.row = row
        self._p = placements

    def placement(self, wid: tuple) -> object:
        return self._p[wid]

    def level(self, capture_id: str, level_index: int) -> _Level:
        return _Level(SCALES[level_index])


def placement_of(d: dict) -> data.Placement:
    fields = {f for f in data.Placement.__dataclass_fields__}
    return data.Placement(**{k: v for k, v in d.items() if k in fields})


def cert_of(d: dict) -> data.Certificate:
    return data.Certificate(page=d['page'], ty=d['ty'], tx=d['tx'],
                            stream_id=d['stream_id'],
                            user_bits=np.asarray(d['user_bits']),
                            source=d['source'])


def planes_at(cap: str, level: int) -> tuple:
    out = []
    for name in ('r', 'g', 'b'):
        path = PLANES / f'l{level:02d}-{name}.npy'
        shape = np.load(path, mmap_mode='r').shape
        out.append(data.PlaneRaster(cap, level, name, path, tuple(shape)))
    return tuple(out)


def evidence(result: object, keep: list | None = None) -> tuple[dict, object, str | None]:
    rows = {}; lane = None; reason = None
    for f in result.facts:
        if isinstance(f, CR.ColorEvidenceRow):
            if keep is not None:
                keep.append(f)
            rows[f.patch_ordinal] = (np.asarray(f.page_cells_yx),
                                     np.asarray(f.values, np.float32))
        elif isinstance(f, CR.ColorLaneFit):
            lane = f
    for e in result.events:
        reason = getattr(e, 'reason', None)
    return rows, lane, reason


def head_info(lane: object) -> dict | None:
    head = getattr(lane, 'head', None) if lane is not None else None
    if head is None:
        return None
    fit = head.fit
    det = fit.detector
    return dict(corrected=bool(head.corrected), pitch_px=float(head.pitch_px),
                divisor=float(head.divisor),
                context=fit.context is not None,
                heldout_loss=float(fit.heldout_loss),
                supported=(list(det.supported_planes)
                           if det is not None and hasattr(det, 'supported_planes') else None))


def head_stats(lane: object) -> dict:
    """The statistics of the head the last region_job fitted (adaptation
    2), read off LAST and the lane fit.  Label counts are over the
    owner-selected known cells (both halves, the fit half = `search`)."""
    inputs = LAST.get('inputs'); stack = LAST.get('stack')
    out: dict = {}
    if inputs is None or getattr(inputs, 'fully_certified', False):
        return out
    sel = inputs.selection
    states = np.asarray(sel.states, np.int64)
    search = np.asarray(sel.search, bool)
    kinds = np.asarray(sel.kinds, np.int64)
    out['labels_fit'] = np.bincount(states[search], minlength=8)
    out['labels_heldout'] = np.bincount(states[~search], minlength=8)
    calib = (kinds == 1) | (kinds == -1)
    out['labels_calib'] = np.bincount(states[calib], minlength=8)
    out['n_certified_known'] = int(np.count_nonzero(kinds == -1))
    if stack is None:
        return out
    vd = stack.ctx_verdict
    out['ctx_reason'] = None if vd is None else vd.reason
    out['ctx_curves_total'] = None if vd is None else int(vd.curves_total)
    out['refusal_reason'] = stack.refusal_reason
    feats = stack.features
    if feats:
        x = sel.gather(feats)[search]
        y = states[search]
        means = np.zeros((8, x.shape[1])); std = np.zeros((8, x.shape[1]))
        for s in range(8):
            m = y == s
            if m.any():
                means[s] = x[m].mean(0); std[s] = x[m].std(0, ddof=1) if m.sum() > 1 else np.nan
        resid = x - means[y]
        pooled = (resid.T @ resid) / max(x.shape[0] - 8, 1)
        out['fit_means'] = means; out['fit_std'] = std
        out['pooled_cov_diag'] = np.diag(pooled).copy()
    head = getattr(lane, 'head', None) if lane is not None else None
    if head is not None:
        fit = head.fit
        out['qda_means'] = np.asarray(fit.model.means, np.float64).copy()
        out['qda_class_counts'] = np.asarray(fit.model.class_counts).copy()
        out['qda_clipped'] = tuple(fit.model.clipped_planes)
        out['qda_degenerate'] = bool(fit.model.degenerate)
        det = fit.detector
        out['supported'] = tuple(bool(b) for b in det.supported_planes)
        out['unsupported_reasons'] = tuple(det.unsupported_reasons)
        out['pava'] = np.array([det.calibrations[p].llrs(RAW_LLR_GRID) if det.supported_planes[p]
                                else np.full(RAW_LLR_GRID.size, np.nan) for p in range(3)])
        out['heldout_loss'] = float(fit.heldout_loss)
        out['word_heldout_loss'] = float(fit.word_heldout_loss)
        out['dust_heldout_loss'] = float(fit.dust_heldout_loss)
        out['context'] = fit.context is not None
        out['curves_applied'] = (int(np.count_nonzero(fit.context.applied))
                                 if fit.context is not None else 0)
        out['pitch_px'] = float(head.pitch_px); out['divisor'] = float(head.divisor)
        out['corrected'] = bool(head.corrected)
    return out


def decode_tiles(row: object, geometry: object, crows: list, wins: tuple, cap: str,
                 lvl: int, tiles_spec: list[int]) -> dict:
    """The receiver's own tile cut and attempt (tiles.color_candidates,
    assemble_cut, attempt_tile at the scan stage) on these evidence rows,
    for the tiles listed as [ty0, ty1, tx0, tx1].  Every stream is
    attempted; returns {(ty, tx, stream): (outcome, n_informative,
    supported cells)}."""
    from holo.receiver.plugins import tiles
    by_ord = {w.patch_ordinal: w for w in wins}
    color_rows = [(by_ord[c.patch_ordinal].window_id, 0, c) for c in crows]
    arity = tiles.evidence_arity(row)
    ty0, ty1, tx0, tx1 = tiles_spec
    page = wins[0].page
    res = {}
    for ty in range(ty0, ty1):
        for tx in range(tx0, tx1):
            cand, keys = tiles.color_candidates(geometry, arity, page, ty, tx,
                                                color_rows, 0)
            cut = tiles.assemble_cut(cand, keys, row.cells_yx, cap, lvl, page, ty, tx)
            if cut is None:
                continue
            for stream in row.streams:
                r = tiles.attempt_tile(row, geometry, (cut,), stream.stream_id,
                                       tiles.STAGE_SCAN)
                res[(ty, tx, stream.stream_id)] = (r.fact.outcome, int(r.fact.n_informative),
                                                   int(np.asarray(cut.observed_flat).size))
    return res


def main() -> None:
    """The sister's driver, kept for reference (two-run export layout)."""
    exp = pickle.load(open(sys.argv[1], 'rb'))
    spec = json.load(open(sys.argv[2]))
    row = identity.resolve_format_ref(FID)
    geometry = identity.build_site_geometry(row)
    results = {}
    for job in spec['jobs']:
        t0 = time.time()
        lvl = int(job.get('level', 1))
        fit_wids = [eval(w) if isinstance(w, str) else tuple(w) for w in job['fit_wids']]
        test_wids = [eval(w) if isinstance(w, str) else tuple(w) for w in job.get('test_wids', [])]
        cap = fit_wids[0][0]
        fitP = {w: placement_of(exp['placements'][job['fit_geom']][w]) for w in fit_wids}
        testP = {w: placement_of(exp['placements'][job['test_geom']][w]) for w in test_wids}
        certs = {}
        if job.get('cert_run'):
            for key, d in exp['certs'][job['cert_run']].items():
                if d['minted'] is not None and d['minted'][0] < int(job['cert_before']):
                    certs[key] = cert_of(d)
        planes = planes_at(cap, lvl)
        sf = Store(row, fitP)
        wins = tuple(CR.region_window(sf, w) for w in fit_wids)
        res = CR.region_job(row, geometry, wins, (), planes, certs, StackConfig(),
                            cap, lvl, plane_fields=None)
        rows, lane, reason = evidence(res)
        out = dict(reason=reason, head=head_info(lane), n_certs=len(certs), fit_cpu_s=float(res.cpu_s),
                   fit={}, test={})
        for w, win in zip(fit_wids, wins):
            out['fit'][w] = dict(points=np.asarray(win.scan_points_yx),
                                 page_cells=np.asarray(win.page_cells_yx),
                                 ev=rows.get(win.patch_ordinal))
        if test_wids and lane is not None and lane.head is not None:
            st = Store(row, testP)
            twins = tuple(CR.region_window(st, w) for w in test_wids)
            ares = CR.assembly_job(row, geometry, lane.head, twins, planes, certs,
                                   cap, lvl, plane_fields=None)
            kept = []
            arows, _l, areason = evidence(ares, kept)
            if job.get('decode'):
                out['decode'] = decode_tiles(row, geometry, kept, twins, cap, lvl,
                                             job['decode'])
            out['assembly_reason'] = areason; out['assembly_cpu_s'] = float(ares.cpu_s)
            for w, win in zip(test_wids, twins):
                out['test'][w] = dict(points=np.asarray(win.scan_points_yx),
                                      page_cells=np.asarray(win.page_cells_yx),
                                      ev=arows.get(win.patch_ordinal))
        out['wall_s'] = time.time() - t0
        results[job['name']] = out
        print(job['name'], 'reason', reason, 'head', out['head'], 'certs', len(certs),
              'fit cpu %.2f' % out['fit_cpu_s'], 'wall %.1f s' % out['wall_s'], flush=True)
    pickle.dump(results, open(sys.argv[3], 'wb'))


if __name__ == '__main__':
    main()
