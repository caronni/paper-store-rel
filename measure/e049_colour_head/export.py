"""Under tree B (reads both snapshots): export, as plain dicts and numpy
arrays (no receiver class, so either tree can rebuild them):
  placements[run][wid] : the BIRTH placement's fields (run A's refined
                          ones get their first commit's exact affine from
                          the PoseCommitted event, and their pitch from it)
  commits[run]         : the wids in PoseCommitted order (index, wid)
  certs[run]           : certificate fields with the index of the
                          TileOutcome 'certified' that minted it and the
                          number of commits before it
  color[run]           : per colour fire (reason, lane level, commits
                          before, certificate count before)"""
import sys, json, pickle, dataclasses
import numpy as np
from holo.receiver import snapshot, data
from holo.receiver.lib import page_map

R = 'scratch/e049-placement/'
RUNS = {'A': R + 'run-p7-unrepaired-2400-steps-1ad387ee.76787',
        'B': R + 'run-p7-unrepaired-2400-steps-3b62faf9.94812'}
out = dict(placements={}, commits={}, certs={}, color={})
for k, run in RUNS.items():
    facts = snapshot.read(__import__('pathlib').Path(run) / 'facts.npz')
    pls = {f.window_id: f for f in facts if isinstance(f, data.Placement)}
    certs = {(f.page, f.ty, f.tx, f.stream_id): f for f in facts
             if isinstance(f, data.Certificate)}
    commits = []; minted = {}; color = []; reason = None
    first_aff = {}
    for line in open(run + '/events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'PoseCommitted':
            wid = (e['capture'], e['level_index'], e['region_index'],
                   tuple(e['extent_cells']))
            commits.append(wid)
            first_aff.setdefault(wid, e)
        elif t == 'TileOutcome' and e['result'] == 'certified':
            key = (e['page'], e['ty'], e['tx'], e['stream_id'])
            minted.setdefault(key, (len(minted), len(commits)))
        elif t == 'CalibrateAdopted':
            reason = e['reason']
        elif t == 'JobDone' and e['plugin'] == 'color':
            color.append((reason, e['subject'][1], len(commits), len(minted)))
    P = {}
    for wid, p in pls.items():
        ev = first_aff.get(wid)
        if p.stood_affines:
            assert ev is not None
            aff = tuple(float(x) for x in ev['native_affine'])
            assert tuple(ev['page_origin_yx']) == tuple(p.page_origin_yx)
            assert int(ev['rot_k']) == int(p.rot_k)
            p = dataclasses.replace(p, native_affine=aff,
                                    pitch_px=page_map.native_pitch_px(aff),
                                    stood_affines=(), refine_basis=(),
                                    route=ev['route'])
        elif ev is not None:
            assert np.allclose(ev['native_affine'], p.native_affine, atol=0, rtol=0), wid
        P[wid] = {f.name: getattr(p, f.name) for f in dataclasses.fields(p)}
    C = {}
    for key, c in certs.items():
        d = {f.name: getattr(c, f.name) for f in dataclasses.fields(c)}
        d['minted'] = minted.get(key)
        C[key] = d
    out['placements'][k] = P; out['commits'][k] = commits
    out['certs'][k] = C; out['color'][k] = color
    print(k, 'placements', len(P), 'commits', len(commits), 'certs', len(C),
          'minted-in-events', len(minted), 'colour fires', len(color))
pickle.dump(out, open(sys.argv[1], 'wb'))
