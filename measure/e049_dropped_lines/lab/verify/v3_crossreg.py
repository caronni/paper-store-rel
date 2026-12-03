"""Item 3: the two workers registered different pages (channels p1, p4, p7; grid p2, p5),
so their published registrations never overlap.  Here each worker's own registration
code is run on a page of the other, and both are compared with the own lock (vlib):
  p7 (channels page): channels page affine (its results.json) and its process_tile on
     tiles (42,24), (24,9); grid's orient + page_lock + local_affine (sub 32) on a
     128 x 128-cell box holding each tile; own tile_affine.
  p2 (grid page): grid page affine and strip affine of x@600,256 (its results.json);
     channels' page_lock + page_affine and process_tile on tile (9, 6) (cells 576-639,
     384-447, inside that strip); own strip_affine.
Compared: px position of the tile centre, px per cell, rotation (mrad)."""
import json, sys, time
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/channels')
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/grid')
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import toner_channels as tc
import dots_grid as dg
import vlib, v4_strip as v4

t0 = time.time()
ch = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/channels/results.json'))
g = json.load(open(vlib.ROOT / 'scratch/typed-11-11/dots-2400/grid/results.json'))
placements = dg.load_placements(dg.SNAP, 'live0038.pkl')
gts = {p: tc.gt_cells(p) for p in range(7)}


def desc(A, c):
    py, px, rot = vlib.pitch_rot(np.asarray(A))
    p = np.asarray(A)[:, :2] @ np.asarray(c, float) + np.asarray(A)[:, 2]
    return {'px_at_centre': p.round(2).tolist(), 'pitch_y': round(py, 4), 'pitch_x': round(px, 4), 'rot_mrad': round(rot, 2)}


res = {}
# ----------------------------------------------------------------- p7
m = vlib.scan(7)
Ach = np.array(ch['pages']['p7']['page_affine_cells_to_px'])
scan = dg.Scan(dg.SCANS / 'stage5-cmy8-2400-p7.tiff')
M0 = dg.prior_affine(placements, 6, 2)
rot_, M0, _ = dg.orient(scan, gts[6], M0, 'p7')
Mg, info, lrms = dg.page_lock(scan, gts[6], M0, 'p7')
ident = dg.page_identity(scan, Mg, gts)
res['p7'] = {'grid_orientation_vs_1200': rot_, 'grid_lock_rms_px': lrms, 'grid_identity_ncc': ident, 'tiles': {}}
print('p7 grid lock', rot_, round(lrms, 2), ident, f'{time.time() - t0:.0f}s', flush=True)
geo = tc.Geo(gts[6], np.arange(tc.NY + 1), np.arange(tc.NX + 1)); cls = tc.classes_of(gts[6])
for tr, tcc in ((42, 24), (24, 9)):
    c = (tr * 64 + 32, tcc * 64 + 32)
    t = tc.process_tile(m, geo, cls, Ach, tr, tcc, full=False)
    Ml, rms, nb = dg.local_affine(scan, gts[6], Mg, tr * 64 - 32, tcc * 64 - 32, 128, 128, sub=32)
    Ao, orms, opk = vlib.tile_affine(m, gts[6], Ach, tr * 64, tcc * 64)
    d = {'channels_page_affine': desc(Ach, c), 'channels_tile': desc(t['A'], c), 'grid_page_lock': desc(Mg, c),
         'grid_local_affine_128': desc(Ml, c), 'own_tile': desc(Ao, c)}
    # grid convention check: its affine maps cell EDGE coordinates to px CENTRES like the others
    res['p7']['tiles'][f'{tr},{tcc}'] = d
    print('p7', tr, tcc, json.dumps(d), flush=True)
del m
# ----------------------------------------------------------------- p2
m = vlib.scan(2)
Ag = np.array(g['pages']['p2']['page_affine'])
Ags = np.array([d for d in g['pages']['p2']['strips'] if d['key'] == 'x@600,256'][0]['affine'])
A0, z = tc.page_lock(m, gts, 1)
Acp = tc.page_affine(m, gts[1], A0)
print('p2 channels lock', z, f'{time.time() - t0:.0f}s', flush=True)
geo = tc.Geo(gts[1], np.arange(tc.NY + 1), np.arange(tc.NX + 1)); cls = tc.classes_of(gts[1])
tr, tcc = 9, 6
c = (tr * 64 + 32, tcc * 64 + 32)
t = tc.process_tile(m, geo, cls, Acp, tr, tcc, full=False)
As, srms = v4.strip_affine(m, gts[1], Ag, 600, 728, 256, 768)
Ao, orms, opk = vlib.tile_affine(m, gts[1], Ag, tr * 64, tcc * 64)
d = {'grid_page_affine': desc(Ag, c), 'grid_strip_affine_x600_256': desc(Ags, c), 'channels_page_lock_affine': desc(Acp, c),
     'channels_tile': desc(t['A'], c), 'own_strip': desc(As, c), 'own_tile': desc(Ao, c)}
res['p2'] = {'channels_lock_z': z, 'tiles': {f'{tr},{tcc}': d}}
print('p2', tr, tcc, json.dumps(d), flush=True)
vlib.save('v3_crossreg.json', res)
