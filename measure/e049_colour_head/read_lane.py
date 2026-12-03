"""The receiver's own colour read (plugins/color_region) called as a
library, on the tree PYTHONPATH selects.  Tree-agnostic: placements and
certificates come in as plain dicts (export.py) and are rebuilt here as
this tree's data classes.

Windows are built by the receiver's own `color_region.region_window`
on a duck-typed store (placement, level scale, row), the planes are the
run's own level rasters (bit-identical in both runs), and the read is
`region_job` (fit and read) and `assembly_job` (the standing head
applied), as `prepare_color` calls them.

usage: read_lane.py <export.pkl> <spec.json> <out.pkl>
spec: {"jobs": [{"name":..., "fit_run": "A"|"B", "fit_wids": [...],
        "fit_geom": "A"|"B", "cert_run": "A"|"B"|null, "cert_before": int,
        "test_wids": [...], "test_geom": "A"|"B", "level": 1}]}"""
import sys, json, pickle, time
from fractions import Fraction
from pathlib import Path
import numpy as np
from holo.receiver import data
from holo.receiver.format import identity
from holo.receiver.plugins import color_region as CR
from holo.receiver.plugins.color_region_head import StackConfig

FID = '1i300-cmy8-r0775x0850x0700-p120-v1@52x36'
PLANES = Path('scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787/4c0d2a128a15')
SCALES = {0: Fraction(4), 1: Fraction(2), 2: Fraction(1)}


class _Level:
    def __init__(self, scale):
        self.scale = scale


class Store:
    """What region_window reads of a store: placement, level, row."""
    def __init__(self, row, placements):
        self.row = row
        self._p = placements

    def placement(self, wid):
        return self._p[wid]

    def level(self, capture_id, level_index):
        return _Level(SCALES[level_index])


def placement_of(d):
    fields = {f for f in data.Placement.__dataclass_fields__}
    return data.Placement(**{k: v for k, v in d.items() if k in fields})


def cert_of(d):
    return data.Certificate(page=d['page'], ty=d['ty'], tx=d['tx'],
                            stream_id=d['stream_id'],
                            user_bits=np.asarray(d['user_bits']),
                            source=d['source'])


def planes_at(cap, level):
    out = []
    for name in ('r', 'g', 'b'):
        path = PLANES / f'l{level:02d}-{name}.npy'
        shape = np.load(path, mmap_mode='r').shape
        out.append(data.PlaneRaster(cap, level, name, path, tuple(shape)))
    return tuple(out)


def evidence(result, keep=None):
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


def head_info(lane):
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


def decode_tiles(row, geometry, crows, wins, cap, lvl, tiles_spec):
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


def main():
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
        print(job['name'], 'reason', reason, 'head', out['head'], 'certs', len(certs), 'fit cpu %.2f' % out['fit_cpu_s'],
              'wall %.1f s' % out['wall_s'], flush=True)
    pickle.dump(results, open(sys.argv[3], 'wb'))


if __name__ == '__main__':
    main()
