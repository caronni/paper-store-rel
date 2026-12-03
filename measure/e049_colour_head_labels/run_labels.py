"""Why certified cells as labels make the colour head read the uncertified
remainder worse (the owner's go of 2026-11-22: "ok, run the
investigation").  The receiver's colour read as a library on run A's
record of page 7, lane 1, 354 windows, placements as stored, tree
1ad387ee: no receiver decode, no run.

Reuses measure/e049_colour_head_window/ by import, unchanged: run.py
(init_worker, certs_before, decode_block, LEVEL; the truth, the windows,
the planes) and read_lane.py (evidence, head_stats, decode_tiles, the
LAST observer on build_region_inputs / fit_region_stack).  Added here:
the label hook (hook.py: a chosen tile set treated as fully certified
with the TRUTH's bits, on color_region's two imported names), the
observer on fit_detector (as run_fields.py), the plane fields (as
run_fields.py), a per-(window, tile) score with |LLR| bins, the per-kind
feature statistics, and a dependency scheduler over one spawn pool.

Jobs (each writes <scratch>/job_<name>.pkl):
  fit     region_job over all 354 windows with a label spec:
          none | real certificates before a placement count |
          hook tiles (truth bits), optionally a payload stride, optionally
          the real certificates passed through for the other tiles;
          at the pose or through run A's final plane fields;
          scored per (window, tile), with the block decode (tile rows 0-4)
  decode  the receiver's tile cut and scan attempt (read_lane.decode_tiles)
          over a band of tile rows, all 36 columns, every stream, on the
          evidence rows a fit job saved (a_pose, a_field)
  g, h    fit jobs whose hook tiles are the fully certified tiles of the
          decodes (S4), added once the decodes are in

usage:
  PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<scratch>/pycache OMP_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=<tree 1ad387ee>:<this folder> \
  <env>/bin/python -P run_labels.py run [procs] [only-names,comma]
  <env>/bin/python -P run_labels.py runk [procs]     # the controls K1, K2, K3
"""
from __future__ import annotations

import multiprocessing as mp
import os
import pickle
import sys
import time
import traceback
from pathlib import Path

import numpy as np

# the window instrument's folder (its own sibling imports) and the worktree
# root (the `measure` namespace package), relative to this file (2026-11-22)
WINDOW_DIR: str = str(Path(__file__).resolve().parents[1] / 'e049_colour_head_window')
sys.path.insert(0, WINDOW_DIR)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import hook  # noqa: E402

# the session scratchpad the record's data live in (RUN.md); LABELS_SCRATCH
# overrides it for another run
SP: Path = Path(os.environ.get(
    'LABELS_SCRATCH',
    '<tmp>'))
SC: Path = SP / 'labels'
FIELDS: Path = SP / 'window2' / 'fields_A.pkl'
PAGE: int = 6
TILES_Y: int = 52
TILES_X: int = 36
N_TILES: int = TILES_Y * TILES_X
BLOCK: list[int] = [0, 5, 0, 36]
LLR_EDGES: np.ndarray = np.array([1.0, 2.0, 4.0, 8.0])
PAVA_GRID: np.ndarray = np.arange(-8.0, 9.0)
#: Pilots-only known cells of the lane head, both halves (M3 (i)): the mass target.
PILOT_KNOWN: int = 221355
#: M3 (iii)'s certified known cells (121 tiles): the mass to thin.
B_CERT_KNOWN: int = 480779
STRIDE_E: float = B_CERT_KNOWN / PILOT_KNOWN
DECODE_BANDS: list[tuple[int, int]] = [(0, 17), (17, 35), (35, 52)]
SEEDS: tuple[int, int, int] = (1, 2, 3)
N_DRAW: int = 121

G: dict[str, object] = {}
ARMS: list[dict] = []
#: The controls K2 / K3 (the coordinator, 2026-11-22), set per job from its spec:
#: bins_provisional: `color_region_ctx.region_context_bins` is handed the rows with
#:   their known mask all False (fit and emitted rows of region_job share the bins);
#: no_payload_labels: `color_region.build_window_rows` keeps known bits and mask but
#:   resets `states` to -1 on payload cells (furniture_kind < 0), so certified cells
#:   label nothing (class model, held-out, calibration) and still give exact bins.
KSTATE: dict[str, bool] = dict(bins_provisional=False, no_payload_labels=False)


# ------------------------------------------------------------- the labels
def code_tiles(codes: np.ndarray | list[int]) -> list[tuple[int, int]]:
    return [divmod(int(c), TILES_X) for c in codes]


def full_codes(limit: int) -> np.ndarray:
    from measure.e049_colour_head_window import run as R
    certs = R.certs_before(limit)
    return np.asarray(hook.ORIG['suppressed_tile_codes'](G['row'], certs, PAGE), np.int64)


def draws() -> dict[str, list[int]]:
    """(c) 121 tiles uniformly from the page's 1,872; (d) from the 1,302
    tiles not among the 570 that ever fully certified.  Seeded."""
    out: dict[str, list[int]] = {}
    all570 = set(np.asarray(G['full_codes_all']).tolist())
    outside = np.asarray(sorted(set(range(N_TILES)) - all570), np.int64)
    for s in SEEDS:
        out[f'c{s}'] = sorted(np.random.default_rng(s).choice(N_TILES, N_DRAW, replace=False).tolist())
        out[f'd{s}'] = sorted(np.random.default_rng(s).choice(outside, N_DRAW, replace=False).tolist())
    return out


# ------------------------------------------------------------ the workers
def init_labels_worker() -> None:
    from measure.e049_colour_head_window import run as R
    R.init_worker()
    G.update(R.G)
    from holo.receiver import data
    from holo.receiver.plugins import color_region_head as CRH
    hook.install(G['CR'], G['geom'], G['gt'])
    orig = CRH.fit_detector

    def _obs_fit_detector(*a: object, **k: object) -> object:
        r = orig(*a, **k)
        f = r[0]
        ARMS.append(dict(reason=r[1], legs=None if f is None else dict(
            heldout_loss=float(f.heldout_loss), word_heldout_loss=float(f.word_heldout_loss),
            dust_heldout_loss=float(f.dust_heldout_loss))))
        return r

    CRH.fit_detector = _obs_fit_detector
    import dataclasses
    from holo.receiver.plugins import color_region_ctx as CTX
    orig_bins = CTX.region_context_bins

    def _bins(rows: tuple, *a: object, **k: object) -> object:
        if KSTATE['bins_provisional']:
            rows = tuple(dataclasses.replace(r, known_component_mask=np.zeros_like(
                np.asarray(r.known_component_mask, bool))) for r in rows)
        return orig_bins(rows, *a, **k)

    CTX.region_context_bins = _bins
    CR = G['CR']
    orig_bwr = CR.build_window_rows

    def _bwr(*a: object, **k: object) -> object:
        r = orig_bwr(*a, **k)
        if KSTATE['no_payload_labels']:
            st = np.asarray(r.states).copy()
            st[np.asarray(r.furniture_kind) < 0] = -1
            r = dataclasses.replace(r, states=st)
        return r

    CR.build_window_rows = _bwr
    raw = pickle.load(open(FIELDS, 'rb'))
    G['plane_fields'] = tuple(data.PlaneField(**raw[(PAGE, p)]) if (PAGE, p) in raw else None
                              for p in range(3))
    from holo.receiver.format import tile_codec
    G['tile_codec'] = tile_codec
    G['rows_cache'] = {}


def agg_row(cells: np.ndarray, v: np.ndarray) -> dict:
    """Per tile of one evidence row's payload (cargo) cells: count, errors
    of sign(LLR) against the truth (LLR > 0 read as bit 1, exact zero as
    0), sum |LLR|, and both by |LLR| bin [0,1) [1,2) [2,4) [4,8) [8,inf)."""
    cells = np.asarray(cells, np.int64)
    keep = G['cargo'](G['site_mask'], cells)
    cells = cells[keep]; v = np.asarray(v, np.float64)[keep]
    g = G['gt'][:, cells[:, 0], cells[:, 1]].T
    wrong = ((v > 0).astype(np.uint8) != g)
    code = (cells[:, 0] // 64) * TILES_X + cells[:, 1] // 64
    uc, inv = np.unique(code, return_inverse=True)
    k = uc.size
    a = np.abs(v)
    b = np.digitize(a, LLR_EDGES)
    err = np.zeros((k, 3), np.int64); mag = np.zeros((k, 3)); nb = np.zeros((k, 3, 5), np.int64)
    eb = np.zeros((k, 3, 5), np.int64)
    for p in range(3):
        err[:, p] = np.bincount(inv, weights=wrong[:, p], minlength=k).astype(np.int64)
        mag[:, p] = np.bincount(inv, weights=a[:, p], minlength=k)
        nb[:, p] = np.bincount(inv * 5 + b[:, p], minlength=k * 5).reshape(k, 5)
        eb[:, p] = np.bincount(inv * 5 + b[:, p], weights=wrong[:, p], minlength=k * 5).reshape(k, 5).astype(np.int64)
    return dict(codes=uc.astype(np.int32), n=np.bincount(inv, minlength=k).astype(np.int64),
                err=err, mag=mag, nb=nb, eb=eb)


def kind_stats(lane: object) -> dict:
    """The fit side per kind (word 0, dust 1, certified payload -1): per
    state count, mean and std of the head's three features; the PAVA
    calibration population (dust and certified, both halves) per state;
    the maps at raw LLR -8..8; and the same feature moments over the
    REMAINDER, the emitted payload cells outside the 570 tiles, by their
    true state."""
    RL = G['RL']
    inputs = RL.LAST.get('inputs'); stack = RL.LAST.get('stack')
    out: dict = {}
    if inputs is None or stack is None or not stack.features:
        return out
    sel = inputs.selection
    states = np.asarray(sel.states, np.int64); search = np.asarray(sel.search, bool)
    kinds = np.asarray(sel.kinds, np.int64)
    x = np.asarray(sel.gather(stack.features), np.float64)
    for kind, name in ((0, 'word'), (1, 'dust'), (-1, 'cert')):
        m = search & (kinds == kind)
        cnt = np.bincount(states[m], minlength=8)
        mean = np.full((8, 3), np.nan); std = np.full((8, 3), np.nan)
        for s in range(8):
            ms = m & (states == s)
            if ms.sum() > 1:
                mean[s] = x[ms].mean(0); std[s] = x[ms].std(0, ddof=1)
        out[f'feat_{name}'] = dict(count=cnt, mean=mean, std=std)
    calib = (kinds == 1) | (kinds == -1)
    out['calib_dust'] = np.bincount(states[calib & (kinds == 1)], minlength=8)
    out['calib_cert'] = np.bincount(states[calib & (kinds == -1)], minlength=8)
    head = getattr(lane, 'head', None) if lane is not None else None
    if head is not None and head.fit.detector is not None:
        det = head.fit.detector
        out['pava_grid'] = PAVA_GRID.copy()
        out['pava'] = np.array([det.calibrations[p].llrs(PAVA_GRID) if det.supported_planes[p]
                                else np.full(PAVA_GRID.size, np.nan) for p in range(3)])
    # the remainder, by true state
    tc = G['tile_codec']
    s1 = np.zeros((8, 3)); s2 = np.zeros((8, 3)); c = np.zeros(8, np.int64)
    for i, (rows, emit) in enumerate(zip(inputs.payload_rows, inputs.emission_by_row)):
        cells = np.asarray(rows.page_cells_yx, np.int64)
        m = emit & G['cargo'](G['site_mask'], cells)
        code = (cells[:, 0] // 64) * TILES_X + cells[:, 1] // 64
        m &= ~np.isin(code, G['full_codes_all'])
        if not m.any():
            continue
        cc = cells[m]
        st = np.asarray(tc.planes_to_states(np.ascontiguousarray(G['gt'][:, cc[:, 0], cc[:, 1]].T)), np.int64)
        f = np.asarray(stack.features[i], np.float64)[m]
        c += np.bincount(st, minlength=8)
        for p in range(3):
            s1[:, p] += np.bincount(st, weights=f[:, p], minlength=8)
            s2[:, p] += np.bincount(st, weights=f[:, p] ** 2, minlength=8)
    mean = s1 / np.maximum(c, 1)[:, None]
    std = np.sqrt(np.maximum(s2 / np.maximum(c, 1)[:, None] - mean ** 2, 0) * (c / np.maximum(c - 1, 1))[:, None])
    out['feat_remainder'] = dict(count=c, mean=mean, std=std)
    # the mapping above against the receiver's own labels: every known
    # cell's state (pilots, and certified cells) equals the truth's
    keys = np.asarray(sel.keys, np.int64)
    st_gt = np.asarray(tc.planes_to_states(np.ascontiguousarray(
        G['gt'][:, keys[:, 1], keys[:, 2]].T)), np.int64)
    out['labels_vs_truth_mismatch'] = {name: int(np.count_nonzero((st_gt != states) & (kinds == kind)))
                                       for kind, name in ((0, 'word'), (1, 'dust'), (-1, 'cert'))}
    return out


def fit_job(spec: dict) -> dict:
    from measure.e049_colour_head_window import run as R
    RL, CR = G['RL'], G['CR']
    from holo.receiver.plugins.color_region_head import StackConfig
    lab = spec['labels']
    certs: dict = {}
    if lab['mode'] == 'none':
        hook.set_labels(None)
    elif lab['mode'] == 'real':
        hook.set_labels(None)
        certs = R.certs_before(lab['limit'])
    elif lab['mode'] == 'hook':
        hook.set_labels(code_tiles(lab['codes']), lab.get('stride'), lab.get('passthrough', False))
        if lab.get('passthrough'):
            certs = R.certs_before(lab['limit'])
    else:
        raise KeyError(lab['mode'])
    fields = G['plane_fields'] if spec['field'] else None
    config = StackConfig()
    if spec.get('ctx_off'):
        from holo.receiver.plugins import color_region_ctx as CTX
        config = StackConfig(context=CTX.ContextConfig(variant=CTX.CONTEXT_VARIANT_OFF))
    KSTATE['bins_provisional'] = bool(spec.get('bins_provisional'))
    KSTATE['no_payload_labels'] = bool(spec.get('no_payload_labels'))
    RL.LAST.clear(); ARMS.clear()
    res = CR.region_job(G['row'], G['geom'], tuple(G['wins'][w] for w in G['wids']), (),
                        G['planes'], certs, config, G['cap'], R.LEVEL, plane_fields=fields)
    kept: list = []
    rows, lane, reason = RL.evidence(res, kept)
    hs = RL.head_stats(lane)
    ks = kind_stats(lane)
    stack = RL.LAST.get('stack'); inputs = RL.LAST.get('inputs')
    supp = np.asarray(CR.suppressed_tile_codes(G['row'], certs, PAGE), np.int64)
    out: dict = dict(spec=spec, reason=reason, head=hs, kinds=ks, fit_cpu_s=float(res.cpu_s),
                     n_certs=len(certs), suppressed=supp, arms=list(ARMS),
                     stack_adopted=None if stack is None else bool(stack.adopted),
                     corrected_built=None if inputs is None else inputs.corrected is not None,
                     head_corrected=None if lane is None or lane.head is None else bool(lane.head.corrected),
                     agg={w: (agg_row(*rows[G['wins'][w].patch_ordinal])
                              if G['wins'][w].patch_ordinal in rows else None) for w in G['wids']})
    if spec.get('decode') and lane is not None and lane.head is not None:
        d = R.decode_block(kept, BLOCK, certs)
        out['decode'] = dict(raw=d['raw'], cpu_s=d['cpu_s'], rows=d['rows'])
    if spec.get('save_rows'):
        pickle.dump(kept, open(SC / f'rows_{spec["name"]}.pkl', 'wb'), protocol=pickle.HIGHEST_PROTOCOL)
    if spec.get('save_llr'):
        cs, vs = [], []
        for w in G['wids']:
            ev = rows.get(G['wins'][w].patch_ordinal)
            if ev is None:
                continue
            cells = np.asarray(ev[0], np.int64); v = np.asarray(ev[1], np.float32)
            m = G['cargo'](G['site_mask'], cells)
            code = (cells[:, 0] // 64) * TILES_X + cells[:, 1] // 64
            m &= ~np.isin(code, G['full_codes_all'])
            cs.append(cells[m].astype(np.int16)); vs.append(v[m].astype(np.float16))
        np.savez(SC / f'llr_{spec["name"]}.npz', cells_yx=np.concatenate(cs), llr=np.concatenate(vs))
    hook.set_labels(None)
    KSTATE['bins_provisional'] = False; KSTATE['no_payload_labels'] = False
    return out


def decode_job(spec: dict) -> dict:
    RL = G['RL']
    src = spec['rows_of']
    cache = G['rows_cache']
    if src not in cache:
        cache.clear()
        cache[src] = pickle.load(open(SC / f'rows_{src}.pkl', 'rb'))
    kept = cache[src]
    by = {G['wins'][w].patch_ordinal: w for w in G['wids']}
    raw: dict = {}
    for ty in range(spec['ty0'], spec['ty1']):
        y0, y1 = ty * 64, (ty + 1) * 64
        block = [c for c in kept if by[c.patch_ordinal][3][0] < y1 and by[c.patch_ordinal][3][2] > y0]
        if not block:
            continue
        wins = tuple(G['wins'][by[c.patch_ordinal]] for c in block)
        raw.update(RL.decode_tiles(G['row'], G['geom'], block, wins, G['cap'], 1, [ty, ty + 1, 0, TILES_X]))
    return dict(spec=spec, raw=raw)


def job(spec: dict) -> dict:
    t0 = time.time(); c0 = time.process_time()
    try:
        out = fit_job(spec) if spec['kind'] == 'fit' else decode_job(spec)
    except Exception:  # noqa: BLE001 -- reported, the stage goes on
        out = dict(spec=spec, error=traceback.format_exc())
    out['wall_s'] = time.time() - t0
    out['cpu_s'] = time.process_time() - c0
    out['pid'] = os.getpid()
    return out


# ------------------------------------------------------------ the stages
def fit_spec(name: str, labels: dict, field: bool, prio: int, **kw: object) -> dict:
    return dict(kind='fit', name=name, labels=labels, field=field, prio=prio, decode=True, deps=(), **kw)


def specs_all() -> list[dict]:
    from measure.e049_colour_head_window import run as R
    R.init_worker(); G.update(R.G)
    hook.install(G['CR'], G['geom'], G['gt'])
    c121 = full_codes(798).tolist()
    assert len(c121) == 121, len(c121)
    dr = draws()
    S: list[dict] = []
    for fld, tag in ((False, 'pose'), (True, 'field')):
        S.append(fit_spec(f'a_{tag}', dict(mode='none'), fld, 0, save_rows=True, save_llr=fld))
    S.append(fit_spec('b_pose', dict(mode='hook', codes=c121), False, 1))
    S.append(fit_spec('bx_pose', dict(mode='hook', codes=c121, passthrough=True, limit=798), False, 1))
    S.append(fit_spec('b_field', dict(mode='hook', codes=c121), True, 1, save_llr=True))
    S.append(fit_spec('c1_field', dict(mode='hook', codes=dr['c1']), True, 1, save_llr=True))
    for fld, tag in ((False, 'pose'), (True, 'field')):
        for s in SEEDS:
            if not (fld and s == 1):
                S.append(fit_spec(f'c{s}_{tag}', dict(mode='hook', codes=dr[f'c{s}']), fld, 3))
        for s in SEEDS:
            S.append(fit_spec(f'd{s}_{tag}', dict(mode='hook', codes=dr[f'd{s}']), fld, 3))
        S.append(fit_spec(f'e_{tag}', dict(mode='hook', codes=c121, stride=STRIDE_E), fld, 3))
        for lim in (600, 1000):
            S.append(fit_spec(f'f{lim}_{tag}', dict(mode='real', limit=lim), fld, 3))
    for src in ('a_pose', 'a_field'):
        for ty0, ty1 in DECODE_BANDS:
            S.append(dict(kind='decode', name=f'dec_{src}_{ty0}', rows_of=src, ty0=ty0, ty1=ty1,
                          prio=2, deps=(src,)))
    return S


def specs_k() -> list[dict]:
    """K1 context off (a, b', c1 with the field; a, b' at the pose); K2 bins
    provisional everywhere, context on (a, b', c1, field); K3 known bits kept,
    payload labels withheld (b', c1, field; a is its own control).  No block
    decode."""
    from measure.e049_colour_head_window import run as R
    R.init_worker(); G.update(R.G)
    hook.install(G['CR'], G['geom'], G['gt'])
    c121 = full_codes(798).tolist()
    c1 = draws()['c1']
    lab = dict(a=dict(mode='none'), b=dict(mode='hook', codes=c121), c1=dict(mode='hook', codes=c1))
    S: list[dict] = []
    for v in ('a', 'b', 'c1'):
        S.append(dict(fit_spec(f'k1_{v}_field', lab[v], True, 0), ctx_off=True, decode=False))
    for v in ('a', 'b'):
        S.append(dict(fit_spec(f'k1_{v}_pose', lab[v], False, 0), ctx_off=True, decode=False))
    for v in ('a', 'b', 'c1'):
        S.append(dict(fit_spec(f'k2_{v}_field', lab[v], True, 0), bins_provisional=True, decode=False))
    for v in ('b', 'c1'):
        S.append(dict(fit_spec(f'k3_{v}_field', lab[v], True, 0), no_payload_labels=True, decode=False))
    return S


def s4_spec(src: str, results: dict) -> dict:
    """(g) / (h): the decodes' fully certified tiles as truth labels."""
    raw: dict = {}
    for ty0, _ty1 in DECODE_BANDS:
        raw.update(results[f'dec_{src}_{ty0}']['raw'])
    cert: dict = {}
    for (ty, tx, s), v in raw.items():
        if v[0] == 'certified':
            cert.setdefault((ty, tx), set()).add(s)
    codes = sorted(ty * TILES_X + tx for (ty, tx), ss in cert.items() if len(ss) == 3)
    field = src == 'a_field'
    name = 'g_field' if field else 'h_pose'
    sp = fit_spec(name, dict(mode='hook', codes=codes), field, -1)
    sp['decode'] = False
    return sp


def run_all(procs: int, only: set[str] | None, which: str = 'all') -> None:
    specs = specs_all() if which == 'all' else specs_k()
    if only:
        specs = [s for s in specs if s['name'] in only]
    pending = list(specs)
    pickle.dump(dict(specs=specs, draws=draws(), c121=full_codes(798).tolist(),
                     stride_e=STRIDE_E), open(SC / ('specs.pkl' if which == 'all' else 'specs_k.pkl'), 'wb'))
    done: dict = {}
    inflight: dict = {}
    t0 = time.time()
    added_s4: set[str] = set()
    log = open(SC / ('run_labels.log' if which == 'all' else 'run_k.log'), 'a')

    def say(msg: str) -> None:
        line = f'[{time.strftime("%H:%M:%S")} +{time.time() - t0:6.0f}s] {msg}'
        print(line, flush=True); log.write(line + '\n'); log.flush()

    say(f'start: {len(pending)} jobs, {procs} processes')
    with mp.get_context('spawn').Pool(procs, initializer=init_labels_worker) as pool:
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
                pickle.dump(r, open(SC / f'job_{name}.pkl', 'wb'), protocol=pickle.HIGHEST_PROTOCOL)
                if 'error' in r:
                    say(f'ERROR {name}: {r["error"]}')
                else:
                    extra = ''
                    if r['spec']['kind'] == 'fit':
                        h = r['head']
                        extra = (f'reason {r["reason"]} adopted {r["stack_adopted"]} '
                                 f'heldout {h.get("heldout_loss", float("nan")):.4f} '
                                 f'certknown {h.get("n_certified_known")} supp {len(r["suppressed"])}')
                    say(f'done {name} cpu {r["cpu_s"]:.1f} s wall {r["wall_s"]:.1f} s {extra}')
                for src in (('a_pose', 'a_field') if which == 'all' else ()):
                    keys = [f'dec_{src}_{ty0}' for ty0, _ in DECODE_BANDS]
                    if src not in added_s4 and all(k in done and 'error' not in done[k] for k in keys):
                        added_s4.add(src)
                        sp = s4_spec(src, done)
                        if only is None or sp['name'] in only or 's4' in only:
                            pending.append(sp)
                            say(f'added {sp["name"]}: {len(sp["labels"]["codes"])} fully certified tiles')
            time.sleep(0.5)
    cpu = sum(r['cpu_s'] for r in done.values())
    say(f'DONE jobs {len(done)} procs {procs} wall {time.time() - t0:.1f} s job-cpu {cpu:.1f} s')


if __name__ == '__main__':
    assert sys.argv[1] in ('run', 'runk'), sys.argv
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    only = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
    run_all(n, only, 'all' if sys.argv[1] == 'run' else 'k')
