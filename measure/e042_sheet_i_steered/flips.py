"""Where each PluginSwitched fell in the run: jobs, cpu-s and certificates
folded before it (from the JobDone events that precede it), and the
per-row jobs/cpu/certificates between consecutive flips.  One pass over
events.jsonl; prints TSV."""
import json
import sys

path = sys.argv[1]
jobs = 0
cpu = 0.0
certs = 0
per_row: dict[str, list] = {}
flips = []


def snapshot(kind, off, cause):
    rows = {k: list(v) for k, v in per_row.items()}
    flips.append({"kind": kind, "off": off, "cause": cause, "jobs": jobs,
                  "cpu_s": round(cpu, 1), "certs": certs, "rows": rows})


with open(path) as handle:
    for line in handle:
        if '"JobDone"' not in line and '"PluginSwitched"' not in line \
                and '"RunDone"' not in line:
            continue
        event = json.loads(line)
        kind = event["type"]
        if kind == "JobDone":
            jobs += 1
            cpu += float(event["cpu_s"])
            certs += int(event["n_certificates"])
            row = per_row.setdefault(event["plugin"], [0, 0.0, 0])
            row[0] += 1
            row[1] += float(event["cpu_s"])
            row[2] += int(event["n_certificates"])
        elif kind == "PluginSwitched":
            snapshot(kind, event["off"], event["cause"])
        elif kind == "RunDone":
            snapshot(kind, None, event["status"])

print("flip\tcause\tjobs_before\tcpu_s_before\tcerts_before\toff")
for i, f in enumerate(flips):
    print(f"{i}\t{f['cause']}\t{f['jobs']}\t{f['cpu_s']}\t{f['certs']}\t"
          f"{','.join(f['off']) if f['off'] else ('-' if f['kind'] != 'RunDone' else 'RUN DONE')}")
print()
print("segment\trow\tjobs\tcpu_s\tcerts")
prev = {}
for i, f in enumerate(flips):
    for row in sorted(set(f["rows"]) | set(prev)):
        now = f["rows"].get(row, [0, 0.0, 0])
        before = prev.get(row, [0, 0.0, 0])
        d = (now[0] - before[0], now[1] - before[1], now[2] - before[2])
        if d[0]:
            print(f"{i}\t{row}\t{d[0]}\t{d[1]:.1f}\t{d[2]}")
    prev = f["rows"]
