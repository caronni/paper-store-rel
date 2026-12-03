"""Item 1: wrong-page and shifted-page controls, run with each worker's OWN functions
(imported unchanged from its script).

channels (toner_channels.py), p7 = page 6, tile (24, 9) (its 'median' pick):
  page_lock (its identity z table, re-run); process_tile on the uniform cell lattice
  with the right page, a wrong page (0, 3), the right page rolled by 3 cells and by
  8 cells in both axes; its registration score, raw d' and best-threshold bit error.
grid (dots_grid.py), p2 = page 1, strip x@600,256 (128 x 512 cells):
  page_identity (re-run); local_affine + measure_strip + boundary_strip + cost on one
  strip with the right page, wrong pages (0, 3), the right page rolled by 3 and 8
  cells; its lock NCC, narrow detections and spacing, cell widths, bit errors in
  narrow and other columns.  Also: wrong page with the affine FROZEN at the right
  lock (no re-registration), to see what the boundary method returns from scan
  structure alone."""
import json, sys, time
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/channels')
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/grid')
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import toner_channels as tc
import dots_grid as dg
import vlib

t0 = time.time()
res = {}
GRID_ONLY = '--grid-only' in sys.argv
if GRID_ONLY:
    res = json.load(open(vlib.OUT / 'v1_wrongpage.json'))
# ------------------------------------------------------------------ channels
if not GRID_ONLY:
  exec(compile(r'''
ch = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/channels/results.json'))
m = vlib.scan(7)
gts = {p: tc.gt_cells(p) for p in range(7)}
A0, z = tc.page_lock(m, gts, 6)
res['channels_page_lock_p7'] = z
print('channels page_lock p7', z, f'{time.time() - t0:.0f}s', flush=True)
A = np.array(ch['pages']['p7']['page_affine_cells_to_px'])
TR, TCc = 24, 9
variants = {'right_page': gts[6], 'wrong_page0': gts[0], 'wrong_page3': gts[3],
            'right_rolled3': np.roll(gts[6], (3, 3), axis=(1, 2)), 'right_rolled8': np.roll(gts[6], (8, 8), axis=(1, 2))}
rc = {}
for nm, g in variants.items():
    geo = tc.Geo(g, np.arange(tc.NY + 1), np.arange(tc.NX + 1))
    cls = tc.classes_of(g)
    t = tc.process_tile(m, geo, cls, A, TR, TCc)
    G = g[:, TR * 64:(TR + 1) * 64, TCc * 64:(TCc + 1) * 64].reshape(3, -1).T
    Dc = t['Dc'].reshape(-1, 3, 3)
    r = {'score': t['score'], 'shift_vs_right_px': (np.array(t['A'])[:, 2] - A[:, 2]).round(2).tolist(),
         'block_res_rms_px': t['res_rms']}
    for k, pl in enumerate('CMY'):
        v = Dc[:, k, k].astype(np.float64); b = G[:, k]
        r[pl] = {'dprime': tc.dprime(v, b), 'ber': tc.best_thr(v, b)[1]}
    rc[nm] = r
    print('channels', nm, {k: (np.round(v, 3).tolist() if isinstance(v, list) else v) for k, v in r.items() if k in ('score', 'shift_vs_right_px')},
          {pl: (round(r[pl]['dprime'], 2), round(r[pl]['ber'], 4)) for pl in 'CMY'}, f'{time.time() - t0:.0f}s', flush=True)
res['channels_tile_p7_24_9'] = rc
del m
''', 'channels', 'exec'))

# ------------------------------------------------------------------ grid
def cost_x(meas, Bs):
    """dg.cost restricted to the x axis (a literal copy of its loop body for ax='x';
    dg.cost itself fails when no y strip is passed)."""
    out = {'x': {}}
    for pl in dg.PLANES:
        A_, B_, N_, ISO = [], [], [], []
        for m_, b_ in zip(meas, Bs):
            q = m_["planes"][pl]; bq = b_["planes"][pl]
            a, bits = q["amt_c"], q["bits"]
            defined = ~np.isnan(bq["colw"])
            nar = np.broadcast_to(bq["narrow"][None, :], a.shape); dfd = np.broadcast_to(defined[None, :], a.shape)
            A_.append(a[dfd]); B_.append(bits[dfd]); N_.append(nar[dfd])
            iso = q["iso"]; okc = defined[iso["col"]]
            ISO.append((iso["width"][okc], iso["resolved"][okc], iso["absent"][okc], iso["peak"][okc], bq["narrow"][iso["col"][okc]]))
        a, bits, nar = np.concatenate(A_), np.concatenate(B_), np.concatenate(N_)
        t, e = dg.best_threshold(a, bits)
        iw, ires, iabs, ipk, inar = [np.concatenate([x[i] for x in ISO]) for i in range(5)]
        gg = {nm: dg._group_stats(a, bits, e, t, msk, (iw, ires, iabs, ipk, imsk))
              for nm, msk, imsk in (("narrow", nar, inar), ("normal", ~nar, ~inar))}
        out['x'][pl] = dict(best_thr=t, ber_all=float(e.mean()), cells=int(a.size), groups=gg)
    return out


g = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/grid/results.json'))
scan = dg.Scan(dg.SCANS / 'stage5-cmy8-2400-p2.tiff')
pgt = {k: dg.gt_cells(dg.GTDIR / f'page{k:03d}_gt.npy') for k in range(7)}
Mp = np.array(g['pages']['p2']['page_affine'])
res['grid_page_identity_p2'] = dg.page_identity(scan, Mp, pgt)
print('grid page_identity p2', res['grid_page_identity_p2'], flush=True)
y0, x0, H, W = 600, 256, 128, 512
Mright = np.array([d for d in g['pages']['p2']['strips'] if d['key'] == 'x@600,256'][0]['affine'])
gv = {'right_page': (pgt[1], False), 'wrong_page0': (pgt[0], False), 'wrong_page3': (pgt[3], False),
      'right_rolled3': (np.roll(pgt[1], (3, 3), axis=(1, 2)), False), 'right_rolled8': (np.roll(pgt[1], (8, 8), axis=(1, 2)), False),
      'wrong_page3_frozen_affine': (pgt[3], True)}
rg = {}
for nm, (bits, frozen) in gv.items():
    if frozen:
        Ml = Mright; rms = None
    else:
        Ml, rms, _ = dg.local_affine(scan, bits, Mp, y0, x0, H, W)
    (dy, dx, pk, r2), _ = dg.lock_block(scan, bits, Ml, y0, x0 + 192, 128, 6)
    meas = dg.measure_strip(scan, bits, Ml, y0, x0, H, W, 'x'); meas['key'] = 'x@600,256'
    b = dg.boundary_strip(meas); b['key'] = meas['key']
    _orig_cost_axes = ('x',)
    cst = cost_x([meas], [b])
    r = {'ncc_at_lock': pk, 'affine_rms_px': rms, 'shift_vs_right_px': (Ml[:, 2] - Mright[:, 2]).round(2).tolist()}
    for pl in 'CMY':
        q = b['planes'][pl]
        sp = np.array(q['spacings'])
        gr = cst['x'][pl]['groups']
        r[pl] = dict(n_detected=q['n_detected'], share_spacing_23_24=float(np.isin(sp, (23, 24)).mean()) if sp.size else None,
                     dft_best_period=q['dft_best_period_cells'], dft_power_over_median=q['dft_power_best'] / q['dft_power_median'],
                     colw_narrow_median_px=q['colw_narrow_median_px'], colw_normal_median_px=q['colw_normal_median_px'],
                     ber_all=cst['x'][pl]['ber_all'], ber_narrow=gr['narrow'].get('ber'), ber_normal=gr['normal'].get('ber'),
                     iso_absent_narrow=gr['narrow'].get('iso_absent_share'), iso_absent_normal=gr['normal'].get('iso_absent_share'))
    rg[nm] = r
    print('grid', nm, 'ncc', round(pk, 4), 'shift', r['shift_vs_right_px'],
          {pl: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r[pl].items()} for pl in 'CMY'}, f'{time.time() - t0:.0f}s', flush=True)
res['grid_strip_p2_x600_256'] = rg
vlib.save('v1_wrongpage.json', res)
