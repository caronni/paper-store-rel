"""Count the tile-scan outcomes of read_lane.py's decode per job and
stream, and compare outcome tables between result files."""
import sys, pickle, collections
files = sys.argv[1:]
res = [pickle.load(open(f, 'rb')) for f in files]
for f, r in zip(files, res):
    for name, out in r.items():
        d = out.get('decode')
        if d is None:
            continue
        c = collections.Counter((k[2], v[0]) for k, v in d.items())
        line = []
        for s in 'CMY':
            line.append(f"{s}: cert {c[(s, 'certified')]:3d} fail {c[(s, 'attempted_failed')]:3d} "
                        f"floor {c[(s, 'below_attempt_floor')]:3d}")
        print(f'{f.split("/")[-1]:14s} {name:22s} head ctx {out["head"]["context"]} | ' + ' | '.join(line))
if len(res) > 1:
    for name in res[0]:
        if name in res[1] and 'decode' in res[0][name]:
            print('IDENTICAL decode', name, res[0][name]['decode'] == res[1][name]['decode'])
