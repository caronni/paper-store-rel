"""The colour head per window, its growth curve and the certificates as
labels, on run A's record of page 7 (the owner, 2026-11-22: "measure out
the per window thing").  The receiver's colour read as a library
(read_lane.py, tree 1ad387ee): no decode of the receiver, no run.

Placements are run A's as stored in facts.npz, the final refined ones
(export_final.py keeps `p`; it does not substitute the birth affine).
Lane 1 = level_index 1 (scale 2, 4 px a cell), its 354 windows.

Stages (one worker process per job, multiprocessing.Pool, planes mmapped
by the receiver's PlaneRaster.open):
  lane   the lane head on all 354 windows without certificates, with its
         block decode: M1 (c), M2 n = 354, M3 (i), shared
  m1     per window: (a) the head on the window alone, scored on its own
         row, then applied by assembly_job to the other windows of its
         ring (the transfer); (b) the head on the window and its ring,
         scored on the window's own row
  m2     heads on the first n lane-1 windows in PoseCommitted order,
         scored on all 354 (fit rows, the rest assembled in one batch);
         the block decode for SPECS['m2']['decode_ns']
  m3     the lane head on all 354 with run A's certificates minted before
         453 and 798 commits and all of them, with the block decode
  tables per_window.csv and tables.md from the stage pickles

usage:
  PYTHONPYCACHEPREFIX=<scratch>/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  PYTHONPATH=<tree 1ad387ee>:<this folder> <env>/bin/python -P run.py <stage> [procs]
"""
from __future__ import annotations

import collections
import multiprocessing as mp
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

SCRATCH: Path = Path('<tmp>/window')
HERE: Path = Path(__file__).resolve().parent
_ROOT: Path = Path(__file__).resolve().parents[2]
MAIN: Path = next((d for d in (_ROOT, *_ROOT.parents) if (d / 'env/bin/python').exists()), _ROOT)  # the main checkout, bootstrap/env.py's rule
EXPORT: Path = SCRATCH / 'export_A.pkl'
SLIM: Path = SCRATCH / 'lane1.pkl'
GT: str = str(MAIN / ('bootstrap/build/print/2026-11-09-360db5eb/stage5/'
                      'cmy8-r0775x0850x0700-q07-vol/page006_gt.npy'))
LEVEL: int = 1
TILE_CELLS: int = 64
PLANES_CMY: tuple[str, str, str] = ('C', 'M', 'Y')

#: The measurements' specs.
SPECS: dict[str, dict] = dict(
    lane=dict(name='lane_nocert', cert_before=None, decode=[0, 5, 0, 36]),
    m1=dict(ring_dilation_cells=160),
    m2=dict(ns=[1, 2, 4, 7, 8, 16, 32, 64, 128, 177, 256, 354],
            extra_ns=[29],  # fitted for the decode list only, its curve row kept
            decode_ns=[1, 7, 29, 64, 128, 256, 354],
            decode=[0, 5, 0, 36]),
    m3=dict(variants=[('ii_lt453', 453), ('iii_lt798', 798), ('iv_all', 10 ** 9)],
            decode=[0, 5, 0, 36]),
    cyan_band_x_cells=(640, 896),  # tile columns 10..13; a window is in it when its centre column is
)

G: dict[str, object] = {}


# ---------------------------------------------------------------- setup
def slim_export() -> None:
    """Lane-1 placements, the lane-1 commit order, the certificates and the
    colour fires, from export_A.pkl, for the workers."""
    exp = pickle.load(open(EXPORT, 'rb'))
    P = {w: d for w, d in exp['placements'].items() if w[1] == LEVEL}
    commits_all = exp['commits']
    order = [w for w in commits_all if w[1] == LEVEL]
    assert len(order) == len(set(order)) == len(P), (len(order), len(P))
    assert set(order) == set(P)
    fires = [c for c in exp['color'] if c[1] == LEVEL]
    first_fire_commits = fires[0][2]
    first_fire_wins = [w for w in commits_all[:first_fire_commits] if w[1] == LEVEL]
    out = dict(placements=P, order=order, certs=exp['certs'], fires=fires,
               first_fire=dict(commits_before=first_fire_commits, reason=fires[0][0],
                               certs_before=fires[0][3], lane1_windows=len(first_fire_wins)))
    pickle.dump(out, open(SLIM, 'wb'))
    print('slim: lane-1 windows', len(P), 'first lane-1 fire at', first_fire_commits,
          'commits, lane-1 windows committed before it', len(first_fire_wins), flush=True)


def init_worker() -> None:
    import read_lane as RL
    from holo.receiver.format import identity
    from holo.receiver.plugins import color_region as CR
    from holo.receiver.plugins import color_sites
    ex = pickle.load(open(SLIM, 'rb'))
    row = identity.resolve_format_ref(RL.FID)
    geom = identity.build_site_geometry(row)
    wids = sorted(ex['placements'])
    cap = wids[0][0]
    PL = {w: RL.placement_of(ex['placements'][w]) for w in wids}
    st = RL.Store(row, PL)
    wins = {w: CR.region_window(st, w) for w in wids}
    d = np.unpackbits(np.load(GT), axis=2, bitorder='big')
    gt = np.ascontiguousarray(d[:, ::2, ::2])
    del d
    all_certs = {k: RL.cert_of(v) for k, v in ex['certs'].items()}
    full = color_sites.suppressed_tile_codes(row, all_certs, 6)
    G.update(RL=RL, CR=CR, row=row, geom=geom, wids=wids, cap=cap, wins=wins, gt=gt,
             planes=RL.planes_at(cap, LEVEL), ex=ex, all_certs=all_certs,
             site_mask=color_sites.cargo_site_mask(geom),
             full_codes_all=np.asarray(full, np.int64), cargo=color_sites.cargo_cell_mask)


def certs_before(limit: int | None) -> dict:
    if limit is None:
        return {}
    out = {}
    for key, d in G['ex']['certs'].items():
        if d['minted'] is not None and d['minted'][1] < limit:
            out[key] = G['all_certs'][key]
    return out


def ring_of(w: tuple, r: int) -> list[tuple]:
    """Every lane-1 placed window whose extent intersects w's extent dilated
    by r cells on each side (half-open extents), w included."""
    y0, x0, y1, x1 = w[3]
    Y0, X0, Y1, X1 = y0 - r, x0 - r, y1 + r, x1 + r
    return [v for v in G['wids']
            if v[3][0] < Y1 and v[3][2] > Y0 and v[3][1] < X1 and v[3][3] > X0]


# -------------------------------------------------------------- scoring
def score_row(ev: tuple | None) -> dict | None:
    """Per-plane counts over the row's payload (cargo) cells: errors of
    sign(LLR) against the truth (LLR > 0 read as bit 1), sum |LLR|, exact
    zeros; and the same over the cells outside the tiles all of run A's
    certificates fully certify (the M3 common set)."""
    if ev is None:
        return None
    cells, v = ev
    cells = np.asarray(cells, np.int64)
    keep = G['cargo'](G['site_mask'], cells)
    cells = cells[keep]; v = np.asarray(v, np.float64)[keep]
    g = G['gt'][:, cells[:, 0], cells[:, 1]].T
    wrong = (v > 0).astype(np.uint8) != g
    code = (cells[:, 0] // TILE_CELLS) * 36 + cells[:, 1] // TILE_CELLS
    com = ~np.isin(code, G['full_codes_all'])
    return dict(n=int(cells.shape[0]), err=wrong.sum(0).astype(np.int64),
                mag=np.abs(v).sum(0), zero=(v == 0).sum(0).astype(np.int64),
                n_com=int(com.sum()), err_com=wrong[com].sum(0).astype(np.int64))


def fit(wids: list[tuple], certs: dict) -> tuple:
    RL, CR = G['RL'], G['CR']
    from holo.receiver.plugins.color_region_head import StackConfig
    RL.LAST.clear()
    res = CR.region_job(G['row'], G['geom'], tuple(G['wins'][w] for w in wids), (),
                        G['planes'], certs, StackConfig(), G['cap'], LEVEL, plane_fields=None)
    kept: list = []
    rows, lane, reason = RL.evidence(res, kept)
    return res, rows, lane, reason, RL.head_stats(lane), kept


def assemble(head: object, wids: list[tuple], certs: dict) -> tuple:
    RL, CR = G['RL'], G['CR']
    ares = CR.assembly_job(G['row'], G['geom'], head, tuple(G['wins'][w] for w in wids),
                           G['planes'], certs, G['cap'], LEVEL, plane_fields=None)
    kept: list = []
    rows, _lane, reason = RL.evidence(ares, kept)
    return ares, rows, reason, kept


def decode_block(kept: list, spec: list[int], certs: dict) -> dict:
    ty0, ty1, tx0, tx1 = spec
    y0, y1 = ty0 * TILE_CELLS, ty1 * TILE_CELLS
    by = {G['wins'][w].patch_ordinal: w for w in G['wids']}
    block = [c for c in kept if by[c.patch_ordinal][3][0] < y1 and by[c.patch_ordinal][3][2] > y0]
    wins = tuple(G['wins'][by[c.patch_ordinal]] for c in block)
    t0 = time.process_time()
    d = G['RL'].decode_tiles(G['row'], G['geom'], block, wins, G['cap'], LEVEL, spec)
    cnt: dict = collections.Counter()
    for (ty, tx, s), v in d.items():
        cnt[(s, v[0])] += 1
        if v[0] == 'certified' and (6, ty, tx, s) not in certs:
            cnt[(s, 'new')] += 1
        if (6, ty, tx, s) in certs:
            cnt[(s, 'given')] += 1
    return dict(raw=d, counts=dict(cnt), cpu_s=time.process_time() - t0, rows=len(block))


def cover_full_tiles(certs: dict) -> int:
    from holo.receiver.plugins import color_sites
    codes = set()
    for w in G['wids']:
        c = np.asarray(G['wins'][w].page_cells_yx, np.int64)
        codes.update(np.unique((c[:, 0] // TILE_CELLS) * 36 + c[:, 1] // TILE_CELLS).tolist())
    full = set(np.asarray(color_sites.suppressed_tile_codes(G['row'], certs, 6)).tolist())
    return len(codes & full)


# ----------------------------------------------------------------- jobs
def job(spec: dict) -> dict:
    t0 = time.time(); c0 = time.process_time()
    kind = spec['kind']
    out: dict = dict(spec=spec)
    if kind == 'lane':
        certs = certs_before(spec['cert_before'])
        res, rows, lane, reason, hs, kept = fit(G['wids'], certs)
        out.update(reason=reason, head=hs, fit_cpu_s=float(res.cpu_s), n_certs=len(certs),
                   full_tiles_cover=cover_full_tiles(certs),
                   scores={w: score_row(rows.get(G['wins'][w].patch_ordinal)) for w in G['wids']})
        if spec.get('decode') and lane is not None and lane.head is not None:
            out['decode'] = decode_block(kept, spec['decode'], certs)
    elif kind == 'm2':
        n = spec['n']
        fitw = G['ex']['order'][:n]
        res, rows, lane, reason, hs, kept = fit(fitw, {})
        out.update(reason=reason, head=hs, fit_cpu_s=float(res.cpu_s), fit_wids=fitw)
        fitset = set(fitw)
        rest = [w for w in G["wids"] if w not in fitset]
        sc = {w: score_row(rows.get(G['wins'][w].patch_ordinal)) for w in fitw}
        if rest and lane is not None and lane.head is not None:
            ares, arows, areason, akept = assemble(lane.head, rest, {})
            out.update(assembly_reason=areason, assembly_cpu_s=float(ares.cpu_s))
            sc.update({w: score_row(arows.get(G['wins'][w].patch_ordinal)) for w in rest})
            kept = kept + akept
        out['scores'] = sc
        if spec.get('decode') and lane is not None and lane.head is not None:
            out['decode'] = decode_block(kept, spec['decode'], {})
    elif kind == 'm1a':
        w = spec['wid']
        res, rows, lane, reason, hs, _k = fit([w], {})
        out.update(reason=reason, head=hs, fit_cpu_s=float(res.cpu_s),
                   own=score_row(rows.get(G['wins'][w].patch_ordinal)))
        others = [v for v in ring_of(w, spec['r']) if v != w]
        out['ring'] = others
        if others and lane is not None and lane.head is not None:
            ares, arows, areason, _ak = assemble(lane.head, others, {})
            out.update(assembly_reason=areason, assembly_cpu_s=float(ares.cpu_s),
                       transfer={v: score_row(arows.get(G['wins'][v].patch_ordinal)) for v in others})
    elif kind == 'm1b':
        w = spec['wid']
        rg = ring_of(w, spec['r'])
        assert w in rg
        res, rows, lane, reason, hs, _k = fit(rg, {})
        out.update(reason=reason, head=hs, fit_cpu_s=float(res.cpu_s), ring_size=len(rg),
                   own=score_row(rows.get(G['wins'][w].patch_ordinal)))
    else:
        raise KeyError(kind)
    out['wall_s'] = time.time() - t0
    out['cpu_s'] = time.process_time() - c0
    out['pid'] = os.getpid()
    return out


def run_jobs(specs: list[dict], procs: int, tag: str) -> list[dict]:
    t0 = time.time()
    results = []
    ctx = mp.get_context('spawn')
    with ctx.Pool(procs, initializer=init_worker) as pool:
        for i, r in enumerate(pool.imap_unordered(job, specs, chunksize=1)):
            results.append(r)
            if len(specs) < 40 or i % 50 == 0 or i == len(specs) - 1:
                s = r['spec']
                print(f'[{tag}] {i + 1}/{len(specs)} {s["kind"]} {s.get("name", s.get("n", s.get("wid", ("", "", "", "?"))[3]))} '
                      f'reason {r.get("reason")} cpu {r["cpu_s"]:.1f} s wall {r["wall_s"]:.1f} s '
                      f'(stage wall {time.time() - t0:.0f} s)', flush=True)
    wall = time.time() - t0
    cpu = sum(r['cpu_s'] for r in results)
    print(f'[{tag}] DONE jobs {len(results)} procs {procs} wall {wall:.1f} s job-cpu {cpu:.1f} s', flush=True)
    return [dict(stage=tag, procs=procs, wall_s=wall, job_cpu_s=cpu)] + results


def stage(name: str, procs: int) -> None:
    if not SLIM.exists():
        slim_export()
    ex = pickle.load(open(SLIM, 'rb'))
    wids = sorted(ex['placements'])
    if name == 'lane':
        s = SPECS['lane']
        specs = [dict(kind='lane', name=s['name'], cert_before=s['cert_before'], decode=s['decode'])]
    elif name == 'm1':
        r = SPECS['m1']['ring_dilation_cells']
        specs = ([dict(kind='m1b', wid=w, r=r) for w in wids]
                 + [dict(kind='m1a', wid=w, r=r) for w in wids])
    elif name == 'm2':
        s = SPECS['m2']
        ns = sorted(set(s['ns'] + s['extra_ns']) - {354})  # 354 is the lane stage
        specs = [dict(kind='m2', n=n, decode=s['decode'] if n in s['decode_ns'] else None)
                 for n in sorted(ns, reverse=True)]
    elif name == 'm3':
        s = SPECS['m3']
        specs = [dict(kind='lane', name=v, cert_before=lim, decode=s['decode'])
                 for v, lim in s['variants']]
    else:
        raise KeyError(name)
    out = run_jobs(specs, procs, name)
    pickle.dump(out, open(SCRATCH / f'{name}.pkl', 'wb'))


if __name__ == '__main__':
    st = sys.argv[1]
    if st == 'slim':
        slim_export()
    elif st == 'tables':
        import tables
        tables.main()
    else:
        stage(st, int(sys.argv[2]) if len(sys.argv) > 2 else 6)
