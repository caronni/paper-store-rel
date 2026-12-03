"""One pass over a run's events.jsonl (read-only): every colour fire with its
context, the PoseCommitted stream, certificate mints with lane and plane,
the tile seats in each colour fire's merge.  Writes a pickle beside this script.
usage: parse.py <run-dir-name> <tag>"""
import json, sys, pickle, collections
R = 'scratch/e049-placement/'
run, tag = sys.argv[1], sys.argv[2]
PPC = None
def lane_of(plugin, s):
    if plugin == 'tiles.scan': return s[4]
    if plugin == 'tiles.retry': return s[5]
    if plugin in ('tiles.local', 'tiles.swim'): return PPC.index(s[3])
    if plugin == 'tiles.planek': return PPC.index(s[4])
    if plugin == 'tiles.uplift': return s[1]
    if plugin == 'color': return s[1]
    if isinstance(s, list) and len(s) == 4 and isinstance(s[1], int): return s[1]
    return None
poses = []          # (event idx, level, wid, page_origin, shape, rot_k, page, cum poses)
placed = collections.Counter(); npos = 0
cum_cpu = 0.0; njob = 0
minted = {}         # key -> dict
cert_stream = collections.Counter()
pend_cert = []      # TileOutcome certified since the last JobDone
pend_seat = []      # tiles.scan seats since the last JobDone
last_cal = None
fires = []
jobs = []           # (idx, plugin, subject-short, cost, cpu, n_poses, n_certs)
wids_seen = collections.Counter()
for i, line in enumerate(open(R + run + '/events.jsonl')):
    e = json.loads(line); t = e['type']
    if t == 'CaptureOpen':
        PPC = e['levels_ppc']
    elif t == 'PoseCommitted':
        npos += 1; placed[e['level_index']] += 1
        wid = (e['level_index'], e['region_index'], tuple(e['extent_cells']))
        wids_seen[wid] += 1
        poses.append(dict(idx=i, level=e['level_index'], wid=wid, origin=tuple(e['page_origin_yx']),
                          shape=tuple(e['shape_yx']), rot_k=e['rot_k'], page=e['page'], n=npos,
                          route=e['route'], cum_cpu=cum_cpu))
    elif t == 'TileOutcome':
        if e['result'] == 'certified':
            pend_cert.append((e['page'], e['ty'], e['tx'], e['stream_id'], e['source']))
    elif t == 'WorkerSeated':
        if e['plugin'] == 'tiles.scan':
            s = e['subject']; pend_seat.append((s[0], s[1], s[2], s[4]))
    elif t == 'CalibrateAdopted':
        last_cal = (i, e['pool_id'], e['adopted'], e['reason'])
    elif t == 'JobDone':
        s = e['subject']; p = e['plugin']; lv = lane_of(p, s)
        for (pg, ty, tx, st, src) in pend_cert:
            k = (pg, ty, tx, st)
            if k not in minted:
                minted[k] = dict(order=len(minted), poses=npos, lane=lv, plugin=p, idx=i, source=src)
                cert_stream[st] += 1
        pend_cert = []
        if p == 'color':
            cal = last_cal
            assert cal is not None and ('/l%02d/' % lv) in cal[1], (i, cal, s)
            fires.append(dict(idx=i, lane=lv, page=s[2], cost=e['cost'], cpu=e['cpu_s'], reason=cal[3],
                              adopted=cal[2], cal_idx=cal[0], placed=dict(placed), npos=npos,
                              certs=dict(cert_stream), cum_cpu=cum_cpu, njob=njob,
                              seats=[x for x in pend_seat if x[3] == lv]))
            last_cal = None
        jobs.append((i, p, lv, e['cost'], e['cpu_s'], e['n_poses'], e['n_certificates']))
        cum_cpu += e['cpu_s']; njob += 1
        pend_seat = []
out = dict(poses=poses, minted=minted, fires=fires, jobs=jobs, total_cpu=cum_cpu, ppc=PPC,
           dup_wids=sum(1 for v in wids_seen.values() if v > 1), nlines=i + 1)
pickle.dump(out, open(sys.argv[0].rsplit('/', 1)[0] + '/parsed_%s.pkl' % tag, 'wb'))
print(tag, 'lines', i + 1, 'poses', npos, 'dup wids', out['dup_wids'], 'fires', len(fires),
      'jobs', njob, 'cpu %.1f' % cum_cpu, 'certs minted', len(minted), dict(cert_stream))
