"""Item 3: every JobDone from the lane's first colour seat (or first lane PoseCommitted, whichever
is earlier) to the lane's first colour JobDone, with the lane PoseCommitted ranks each carried.
usage: merge_seq.py <run-dir-name> <lane> [n_poses]"""
import json, sys
R = 'scratch/e049-placement/'
run, L = sys.argv[1], int(sys.argv[2]); NP = int(sys.argv[3]) if len(sys.argv) > 3 else 10
seat = None; rank = 0; buf = []; out = []; started = False; cum = 0.0
for i, l in enumerate(open(R + run + '/events.jsonl')):
    e = json.loads(l); t = e['type']
    if t == 'WorkerSeated' and e['plugin'] == 'color' and e['subject'][1] == L and seat is None:
        seat = i; started = True; buf.append('SEAT(color l%d, cost %d)' % (L, e['cost']))
    elif t == 'PoseCommitted' and e['level_index'] == L:
        rank += 1; started = True
        buf.append('P%d%s' % (rank, tuple(e['extent_cells'])))
    elif t == 'JobDone':
        cum += e['cpu_s']
        if started:
            s = e['subject']; lv = s[1] if isinstance(s, list) and len(s) > 1 and isinstance(s[1], int) else ''
            tag = '%s[l%s,c%d,%.2fs]' % (e['plugin'], lv, e['cost'], e['cpu_s'])
            out.append((i, tag, buf)); buf = []
            if e['plugin'] == 'color' and s[1] == L:
                break
print('== %s lane %d: first colour seat at event %s; %d JobDone in the span; cum cpu at the colour JobDone %.1f s' % (run, L, seat, len(out), cum))
for i, tag, b in out:
    if b or tag.startswith('color') or len(out) < 60:
        print('  %7d %-34s %s' % (i, tag, ' '.join(b)))
# compact count of JobDones with no lane event, by plugin, between consecutive marked rows
