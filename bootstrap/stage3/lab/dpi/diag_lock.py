"""Card 5.8: what in today's lock limits an image (diagnosis, no reading).

For one image at its truth seed, every start point and trial pitch of
Scan.find_lattice is run through a logging copy of Scan.track (the same
code as bootstrap/stage3/c_readable.py's, statement for statement, plus
records), so each candidate shows: the coarse angle search's best angle and
contrast ratio (gate 1.2), the ring walk (radius, points gained), the points
kept after the 0.3-cell cut, the fitted steps against the trial pitch (gate
6 %), the orthogonality (gate |cos| < 0.035, about 2 degrees) and the
outcome.  A second pass with the gates opened (squareness 15 %, cos 0.1)
shows whether a gate, not the walk, refused the candidate; at the centre
start point a failing candidate is also re-run with the coarse angle search
widened to -20 .. 20 degrees.
Writes build/stage3-revamp/dpi/logs/diag__<image>.json.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/diag_lock.py IMAGE[,IMAGE...] [--jobs N]
"""
import json
import math
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(__file__))
import proto_run as P  # noqa: E402


def track_logged(self, cy, cx, p, ns, log, sq=0.06, oc=0.035, angles=range(-20, 21)):
    cos_sin, fit_lattice = ns['cos_sin'], ns['fit_lattice']
    best = None
    for t in angles:
        c, s = cos_sin(t * 0.5)
        lat = (cy, cx, p * c, -p * s, p * s, p * c)
        r = self.phase(lat, 0, 0, 8, 1)
        if r and (best is None or r[0] > best[0][0]):
            best = (r, lat, t * 0.5)
    log['coarse'] = None if best is None else {'angle_deg': best[2], 'ratio': round(best[0][3], 3)}
    if not (best and best[0][3] > 1.2):
        log['outcome'] = 'coarse: no contrast' if best is None else 'coarse: ratio <= 1.2'
        return None
    (_, di, dj, _), (oy, ox, ay, ax, by, bx), _ = best
    pts = [(0, 0, oy + di * ay + dj * by, ox + di * ax + dj * bx)]
    lat = (pts[0][2], pts[0][3], ay, ax, by, bx)
    D, misses = 4, 0
    rings = []
    while D < 4000 and misses < 2:
        n = len(pts)
        for ui, uj in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            for side in (0, 0.25, -0.25, 0.5, -0.5):
                i, j = round(D * (ui - uj * side)), round(D * (uj + ui * side))
                r = self.phase(lat, i, j, 8, 1)
                if r and r[3] > 1.2 and abs(r[1]) < 0.35 and abs(r[2]) < 0.35:
                    oy, ox, ay, ax, by, bx = lat
                    ii, jj = i + r[1], j + r[2]
                    pts.append((i, j, oy + ii * ay + jj * by, ox + ii * ax + jj * bx))
                    break
        misses = misses + 1 if len(pts) == n else 0
        lat = fit_lattice(pts, lat)
        oy, ox, ay, ax, by, bx = lat
        rings.append({'D': D, 'gained': len(pts) - n,
                      'la_p': round(math.hypot(ay, ax) / p, 5), 'lb_p': round(math.hypot(by, bx) / p, 5),
                      'angle_deg': round(math.degrees(math.atan2(-ax, ay)), 3)})
        D *= 2
    log['rings'] = rings
    oy, ox, ay, ax, by, bx = lat
    resid = [math.hypot(oy + q[0] * ay + q[1] * by - q[2], ox + q[0] * ax + q[1] * bx - q[3]) / p for q in pts]
    log['n_walk'] = len(pts)
    log['resid_cells_max'] = round(max(resid), 3)
    pts = [q for q, e in zip(pts, resid) if e < 0.3]
    oy, ox, ay, ax, by, bx = lat = fit_lattice(pts, lat)
    la, lb = (ay * ay + ax * ax) ** 0.5, (by * by + bx * bx) ** 0.5
    cs = (ay * by + ax * bx) / (la * lb)
    log.update(n_kept=len(pts), la_p=round(la / p, 5), lb_p=round(lb / p, 5), ortho_cos=round(cs, 5),
               angle_deg=round(math.degrees(math.atan2(-ax, ay)), 3), lat=[round(v, 4) for v in lat])
    fails = []
    if len(pts) < 12:
        fails.append('points %d < 12' % len(pts))
    if abs(la / p - 1) >= sq:
        fails.append('|la/p-1| %.4f >= %.2f' % (abs(la / p - 1), sq))
    if abs(lb / p - 1) >= sq:
        fails.append('|lb/p-1| %.4f >= %.2f' % (abs(lb / p - 1), sq))
    if abs(cs) >= oc:
        fails.append('|cos| %.4f >= %.3f' % (abs(cs), oc))
    log['outcome'] = 'accepted' if not fails else 'refused: ' + '; '.join(fails)
    return None if fails else lat


def diag(name):
    t0 = time.time()
    ns = P.load('orig')
    path, dpi = P.img(name)
    sc = ns['Scan'](path, dpi)
    rec = {'image': name, 'dpi_seed': dpi, 'pitch_seed': sc.pitch, 'W': sc.W, 'H': sc.H, 'cands': []}
    for fy, fx in ((0.5, 0.5), (0.35, 0.5), (0.65, 0.5), (0.5, 0.3), (0.5, 0.7),
                   (0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3)):
        cy, cx = sc.H * fy, sc.W * fx
        for f in (1, 0.96, 1.04):
            p = sc.pitch * f
            sc.aperture(p)
            log = {'fy': fy, 'fx': fx, 'f': f, 'p': round(p, 4)}
            track_logged(sc, cy, cx, p, ns, log)
            if not log['outcome'].startswith('accepted') and 'rings' in log:
                lo = {}
                sc.aperture(p)
                track_logged(sc, cy, cx, p, ns, lo, sq=0.15, oc=0.1)
                log['opened_gates'] = {k: lo.get(k) for k in ('outcome', 'la_p', 'lb_p', 'ortho_cos', 'n_kept')}
            if not log['outcome'].startswith('accepted') and fy == 0.5 == fx:
                lw = {}                 # the coarse angle search widened to -20 .. 20 degrees
                sc.aperture(p)
                track_logged(sc, cy, cx, p, ns, lw, angles=range(-40, 41))
                log['wide_angle'] = {k: lw.get(k) for k in ('coarse', 'outcome', 'la_p', 'lb_p', 'ortho_cos',
                                                            'n_kept', 'angle_deg', 'lat')}
            rec['cands'].append(log)
    rec['wall_s'] = round(time.time() - t0, 1)
    json.dump(rec, open(os.path.join(P.LOGS, 'diag__%s.json' % name), 'w'), indent=1)
    acc = sum(1 for c in rec['cands'] if c['outcome'] == 'accepted')
    return '%s: %d of %d accepted, %.0fs' % (name, acc, len(rec['cands']), rec['wall_s'])


if __name__ == '__main__':
    names = sys.argv[1].split(',')
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 4
    with Pool(jobs, maxtasksperchild=1) as pool:
        for line in pool.imap_unordered(diag, names):
            print(line, flush=True)
