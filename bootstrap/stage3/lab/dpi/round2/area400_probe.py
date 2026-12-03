"""Card 5.8, second round: the probe behind area400.py's finding that the
area-averaged 400 dpi render fails in Scan.track's coarse angle search (no
candidate's best/worst phase-variance ratio reaches 1.2).

On area_400, with plain_400 (ghostscript's replicated render of the same page
at the same 400 dpi, which reads) as the control:
  phase      Scan.phase over track's 17 x 17-cell window at the centre of the
             page, at the true pitch and angle 0, with the box aperture 1, 2
             and 3 pixels (today max(2, round(0.7 p)) = 2 at p = 2): the
             best/worst variance ratio (track's gate is 1.2) and the 8 x 8
             variance table's distinct values;
  coarse     track's coarse angle search itself (-10 .. 10 degrees, 0.5
             apart) at the centre, true pitch, for each aperture;
  lattice    first_tile on area_400 with plain_400's accepted lattice (from
             area400.json) moved by 4 x 4 quarter-cell offsets, apertures 1
             and 2: the fewest address errors (area400.first_tile_logged),
             to tell whether a right lattice reads on this image;
  read       one read_scan of area_400 at its true seed by c_readable.py with
             Scan.aperture's floor lowered from 2 to 1 pixel, in the namespace
             only (a probe of the fix, not built).
Adds a 'probe' block to build/stage3-revamp/dpi/round2/area400.json.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/area400_probe.py
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import area400 as A  # noqa: E402
import proto_run as P  # noqa: E402


def phase_probe(sc, ns, cy, cx, p, ap):
    sc.ap, sc.step = ap, max(1, ap // 4)
    lat = (cy, cx, p, 0.0, 0.0, p)
    r = sc.phase(lat, 0, 0, 8, 1)
    best = None
    for t in range(-20, 21):
        c, s = ns['cos_sin'](t * 0.5)
        q = sc.phase((cy, cx, p * c, -p * s, p * s, p * c), 0, 0, 8, 1)
        if q and (best is None or q[0] > best[0][0]):
            best = (q, t * 0.5)
    return {'ap': ap, 'angle0_ratio': round(r[3], 4) if r else None,
            'coarse_best_angle_deg': best[1] if best else None,
            'coarse_best_ratio': round(best[0][3], 4) if best else None,
            'passes_gate_1.2': bool(best and best[0][3] > 1.2)}


def main():
    t0, c0 = time.time(), time.process_time()
    path = os.path.join(P.OUT, 'round2', 'area400.json')
    D = json.load(open(path))
    plain = next(r for r in D['images'] if r['image'] == 'plain_400')
    L4 = tuple(next(c for c in plain['cands'] if 'geom' in c)['geom']['lat'])
    ns = P.load('orig')
    probe = {'plain_400_lattice': list(L4), 'phase': {}, 'first_tile_on_area_400': [], 'read_ap1': None}
    for name in ('area_400', 'plain_400'):
        ip, dpi = P.img(name)
        sc = ns['Scan'](ip, dpi)
        probe['phase'][name] = [phase_probe(sc, ns, sc.H * 0.5, sc.W * 0.5, sc.pitch, ap) for ap in (1, 2, 3)]
    ip, dpi = P.img('area_400')
    sc = ns['Scan'](ip, dpi)
    for ap in (1, 2):
        sc.ap, sc.step = ap, 1
        for a in range(4):
            for b in range(4):
                L = (L4[0] + a / 4 * L4[2] + b / 4 * L4[4], L4[1] + a / 4 * L4[3] + b / 4 * L4[5]) + L4[2:]
                best, fl = A.first_tile_logged(sc, ns, L, -96, -96)
                probe['first_tile_on_area_400'].append({
                    'ap': ap, 'di': a / 4, 'dj': b / 4, 'near_thr_share': fl.get('near_thr_share'),
                    'fewest_errors': min((q['fewest_errors'] for q in fl.get('turns', []) if q['fewest_errors'] is not None),
                                         default=None),
                    'hits': sum(q['hits'] for q in fl.get('turns', []))})
    # the read with the aperture floor at 1 pixel (namespace only)
    S = ns['Scan']

    def aperture(self, p):
        self.ap = max(1, round(0.7 * p))
        self.step = max(1, self.ap // 4)
    S.aperture = aperture
    rx = ns['Receiver']()
    t, c = time.time(), time.process_time()
    line = rx.read_scan(ip, dpi)
    v = rx.vol
    probe['read_ap1'] = {'line': line, 'wall_s': round(time.time() - t, 1), 'process_s': round(time.process_time() - c, 1),
                         'closed': bool(v and v.payload is not None),
                         'payload_sha256': ns['sha256'](v.payload).hex() if v and v.payload is not None else None}
    probe['wall_s'] = round(time.time() - t0, 1)
    probe['process_s'] = round(time.process_time() - c0, 1)
    D = json.load(open(path))
    D['probe'] = probe
    json.dump(D, open(path, 'w'), indent=1)
    print(json.dumps({k: v for k, v in probe.items() if k != 'first_tile_on_area_400'}, indent=1))
    print('first tile on area_400 at plain_400 lattice, fewest errors by (ap, di, dj):',
          [(q['ap'], q['di'], q['dj'], q['fewest_errors']) for q in probe['first_tile_on_area_400']])


if __name__ == '__main__':
    main()
