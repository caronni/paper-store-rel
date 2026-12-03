"""Jobs seated and merged in one run between two event-line indices
(the l01 colour lane's seat and its first JobDone)."""
import json, sys, collections
r, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lines = open(r + '/events.jsonl').read().splitlines()
seat = collections.Counter(); done = collections.Counter(); seq = []
for l in lines[a:b]:
    e = json.loads(l); t = e['type']
    if t == 'WorkerSeated':
        seat[(e['plugin'], e['stage'], e['cost'])] += 1
    elif t == 'JobDone':
        done[(e['plugin'], e['cost'])] += 1
        seq.append('%s:%s' % (e['plugin'], e['cost']))
print(' seated (cheapest)', sorted(seat.items(), key=lambda kv: kv[0][2])[:12])
print(' done', sorted(done.items(), key=lambda kv: kv[0][1]))
print(' first merges after the seat', seq[:40])
