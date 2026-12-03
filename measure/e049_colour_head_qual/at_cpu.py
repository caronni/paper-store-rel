"""Certificates by plane at equal cumulative cpu (the JobDone cpu_s summed
in event order) for the run folders given, and the placements done by
then.  Read only.  usage: at_cpu.py <cpu-marks comma list> <run-dir> ..."""
import json, sys, collections, pathlib

marks = [float(x) for x in sys.argv[1].split(',')]
print('| run | cpu s | placements | C / M / Y |')
print('|---|---|---|---|')
for run in sys.argv[2:]:
    placed = 0; certs = collections.Counter(); cum = 0.0; todo = list(marks)
    name = pathlib.Path(run).name
    for line in open(pathlib.Path(run) / 'events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'PoseCommitted':
            placed += 1
        elif t == 'TileOutcome' and e['result'] == 'certified':
            certs[e['stream_id']] += 1
        elif t == 'JobDone':
            cum += float(e['cpu_s'])
            while todo and cum >= todo[0]:
                print(f"| {name} | {todo[0]:.0f} | {placed} | {certs['C']} / {certs['M']} / {certs['Y']} |")
                todo.pop(0)
    print(f"| {name} | end {cum:.0f} | {placed} | {certs['C']} / {certs['M']} / {certs['Y']} |")
