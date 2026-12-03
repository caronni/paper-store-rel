"""Check that the compact forms of E1 (e1min.pitch, e1mini.P, e1mini_nomul.P) return E1's
pitch on every image of truth.json, and time each.  Also sweeps E1's two size knobs
(lines per direction, span) for the hit rate within 4 %.

    PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/e1check.py
"""
import json, os, sys, time, statistics
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch as Pm, e1min, e1mini, e1mini_nomul

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'build/stage3-revamp/dpi'))
KNOBS = [(lines, span) for lines in (4, 8, 16, 32) for span in (500, 1000, 1500, 3000)]


def one(r):
    raw = open(r['path'], 'rb').read()
    W, H, maxv, off = Pm.header(raw)
    z = 2 if maxv > 255 else 1
    o = dict(name=r['name'], cls=r['cls'], truth=r['pitch_px'])
    for k, f in (('E1', lambda: Pm.edge_pitch(raw, off, W, H, z)['pitch']), ('e1min', lambda: e1min.pitch(raw, off, W, H, z)),
                 ('e1mini', lambda: e1mini.P(raw, off, W, H, z)), ('e1mini_nomul', lambda: e1mini_nomul.P(raw, off, W, H, z))):
        t = time.time(); p = f(); o[k] = (p, time.time() - t)
    o['knobs'] = {}
    for lines, span in KNOBS:
        t = time.time(); p = Pm.edge_pitch(raw, off, W, H, z, lines=lines, span=span)['pitch']
        o['knobs'][f'{lines}x{span}'] = (p, time.time() - t)
    return o


if __name__ == '__main__':
    T = json.load(open(os.path.join(OUT, 'truth.json')))['images']
    with Pool(8, maxtasksperchild=8) as pool:
        R = pool.map(one, T, chunksize=1)
    same = {k: sum(1 for o in R if o[k][0] == o['E1'][0]) for k in ('e1min', 'e1mini', 'e1mini_nomul')}
    close = {k: sum(1 for o in R if (o[k][0] is None and o['E1'][0] is None) or
                    (o[k][0] is not None and o['E1'][0] is not None and abs(o[k][0] / o['E1'][0] - 1) < 1e-9))
             for k in ('e1min', 'e1mini', 'e1mini_nomul')}
    med = {k: round(statistics.median(o[k][1] for o in R), 4) for k in ('E1', 'e1min', 'e1mini', 'e1mini_nomul')}
    hit = lambda p, t: p is not None and abs(p / t - 1) <= 0.04
    core = [o for o in R if o['cls'] not in ('blur-sweep', 'rotation-sweep')]
    knobs = {}
    for kk in R[0]['knobs']:
        knobs[kk] = dict(hit4_all=sum(hit(o['knobs'][kk][0], o['truth']) for o in R),
                         hit4_core=sum(hit(o['knobs'][kk][0], o['truth']) for o in core),
                         median_s=round(statistics.median(o['knobs'][kk][1] for o in R), 4))
    res = dict(n=len(R), n_core=len(core), identical=same, equal_1e9=close, median_s=med, knobs=knobs,
               core_note='core = every class but blur-sweep and rotation-sweep',
               images=[{k: o[k] for k in ('name', 'E1', 'e1min', 'e1mini', 'e1mini_nomul')} for o in R])
    json.dump(res, open(os.path.join(OUT, 'e1check.json'), 'w'), indent=1)
    print('n', len(R), 'identical', same, 'equal to 1e-9', close, 'median s', med)
    for k, v in knobs.items():
        print(k, v)
