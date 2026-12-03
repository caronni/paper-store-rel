"""Under tree B: read both runs' facts.npz, compare the CaptureSteps
facts line by line and, for level-1 windows placed in both runs, the
BIRTH placement (run A's refined placements carry their birth affine as
stood_affines[0]) and its print/scan slices.  Writes a pickle of the
birth placements of both runs (plain dicts) for the read experiments."""
import sys, json, pickle, dataclasses
from pathlib import Path
import numpy as np
from holo.receiver import snapshot, data
from holo.receiver.lib import page_map

R = Path('scratch/e049-placement')
RUNS = {'A': R / 'run-p7-unrepaired-2400-steps-1ad387ee.76787',
        'B': R / 'run-p7-unrepaired-2400-steps-3b62faf9.94812'}
facts = {k: snapshot.read(v / 'facts.npz') for k, v in RUNS.items()}

def steps_of(fs):
    return [f for f in fs if isinstance(f, data.CaptureSteps)]

for k in 'AB':
    st = steps_of(facts[k])
    print(k, 'CaptureSteps', len(st))
sa, sb = steps_of(facts['A'])[0], steps_of(facts['B'])[0]
for ax in ('rows', 'cols'):
    a, b = getattr(sa, ax), getattr(sb, ax)
    print(ax, 'lines', len(a.polylines), len(b.polylines),
          'joints', len(a.joint_position_px), len(b.joint_position_px))
    if len(a.polylines) == len(b.polylines):
        for name in ('sign', 'dots', 'kind', 'region'):
            va, vb = np.asarray(getattr(a, name)), np.asarray(getattr(b, name))
            d = np.flatnonzero(va != vb)
            print('  ', name, 'differ at', d.size, 'lines',
                  [(int(i), int(va[i]), int(vb[i])) for i in d[:40]])
        dmax = max(float(np.max(np.abs(np.asarray(pa, float) - np.asarray(pb, float))))
                   if np.asarray(pa).shape == np.asarray(pb).shape else float('inf')
                   for pa, pb in zip(a.polylines, b.polylines))
        print('   polyline max |diff| px', dmax)
    ja, jb = np.asarray(a.joint_position_px), np.asarray(b.joint_position_px)
    print('   joints A', np.round(ja, 2).tolist())
    print('   joints B', np.round(jb, 2).tolist())
    print('   jsize A', np.round(np.asarray(a.joint_size_px), 2).tolist())
    print('   jsize B', np.round(np.asarray(b.joint_size_px), 2).tolist())

def placements(fs):
    return {f.window_id: f for f in fs if isinstance(f, data.Placement)}

pa, pb = placements(facts['A']), placements(facts['B'])
common = sorted(w for w in set(pa) & set(pb) if w[1] == 1)
print('level-1 common', len(common), 'A', sum(1 for w in pa if w[1] == 1),
      'B', sum(1 for w in pb if w[1] == 1))

def birth(p):
    if p.stood_affines:
        aff = tuple(float(x) for x in p.stood_affines[0])
        p = dataclasses.replace(p, native_affine=aff,
                                pitch_px=page_map.native_pitch_px(aff),
                                stood_affines=(), refine_basis=())
    return p

def slice_sig(p):
    ps = p.print_steps
    if not ps:
        return ()
    out = []
    for ax in (0, 1):
        cells, dots, signs = ps[ax]
        out.append((np.asarray(cells).tolist(), np.asarray(dots).tolist(),
                    np.asarray(signs).tolist()))
    return out

rows = []
dump = {}
for w in common:
    a, b = birth(pa[w]), pb[w]
    sa_, sb_ = slice_sig(a), slice_sig(b)
    rows.append(dict(
        wid=str(w), origin_eq=tuple(a.page_origin_yx) == tuple(b.page_origin_yx),
        rot=(a.rot_k, b.rot_k), originA=list(a.page_origin_yx), originB=list(b.page_origin_yx),
        dT=[float(b.native_affine[2] - a.native_affine[2]), float(b.native_affine[5] - a.native_affine[5])],
        dpitch=float(b.pitch_px / a.pitch_px - 1),
        refinedA=bool(pa[w].stood_affines), routeA=pa[w].route, routeB=b.route,
        slices_equal=sa_ == sb_, linesA=[len(s[0]) for s in sa_] if sa_ else [0, 0],
        linesB=[len(s[0]) for s in sb_] if sb_ else [0, 0],
        signsA=[s[2] for s in sa_] if sa_ else None, signsB=[s[2] for s in sb_] if sb_ else None,
        dotsA=[s[1] for s in sa_] if sa_ else None, dotsB=[s[1] for s in sb_] if sb_ else None,
        cellsA=[s[0] for s in sa_] if sa_ else None, cellsB=[s[0] for s in sb_] if sb_ else None,
        joints=(len(a.scan_joints[0][0]) if a.scan_joints else 0,
                len(b.scan_joints[0][0]) if b.scan_joints else 0)))
    dump[w] = dict(A=a, B=b, A_final=pa[w])
json.dump(rows, open(sys.argv[1], 'w'))
pickle.dump(dump, open(sys.argv[2], 'wb'))
n = len(rows)
print('origin equal', sum(r['origin_eq'] for r in rows), 'of', n,
      'slices equal', sum(r['slices_equal'] for r in rows),
      'refined in A', sum(r['refinedA'] for r in rows))
for r in rows[:12]:
    print(r['wid'][-28:], r['origin_eq'], r['rot'], 'dT', np.round(r['dT'], 3).tolist(),
          'dp %.2e' % r['dpitch'], r['routeA'], r['routeB'], 'lines', r['linesA'], r['linesB'],
          'sl_eq', r['slices_equal'])
