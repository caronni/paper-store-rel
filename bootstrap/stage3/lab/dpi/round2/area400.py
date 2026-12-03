"""Card 5.8, second round: where the area-averaged 400 dpi render fails
(truth.json's area_400: the true seed places nothing in 726 s), in
diag_lock.py's way, against two pages that read (area_450, and plain_400,
ghostscript's replicated render at the same pitch).

For each image at its truth seed (dpi = 200 x the true pitch):
  lock        every start point and trial pitch of Scan.find_lattice, in its
              order, through diag_lock.track_logged (c_readable.py's track,
              statement for statement, with records: the coarse angle and
              contrast, the rings, the points kept, the steps against the
              trial pitch, the squareness and right-angle gates, the outcome);
  first tile  for every lattice the lock accepts, the 9 blocks of
              place_page in order through a logged copy of Scan.first_tile
              (the same hard read and search, plus: cells off the image, the
              threshold, the share of reads near it, per quarter turn the
              positions whose 5 pads match, the fewest address errors over
              those with a valid counter, and the hits within WORD_T = 13);
  placement   where a block hits, the reader's own Receiver.place_page on
              that lattice and the tiles it places;
  phase       at the first accepted lattice and the centre block, the fewest
              address errors with the lattice moved by a quarter cell steps
              (4 x 4 sub-cell offsets) and with the box aperture 1, 2 and 3
              pixels (today: max(2, round(0.7 p)) = 2 at p = 2), to tell a
              wrong lattice from a right lattice read badly.
Nothing of the reader is changed.  Writes
build/stage3-revamp/dpi/round2/area400.json and logs/ll2/area400.log.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/area400.py [--jobs 2]
"""
import json
import math
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import diag_lock as D  # noqa: E402
import proto_run as P  # noqa: E402

R2 = os.path.join(P.OUT, 'round2')
IMAGES = ['area_400', 'area_450', 'plain_400']


def first_tile_logged(sc, ns, lat, ci, cj):
    """Scan.first_tile (c_readable.py) with records; returns (best, log)."""
    N, TILE, ROT_M, ROT_T, SITES = 192, ns['TILE'], ns['ROT_M'], ns['ROT_T'], ns['SITES']
    WS, TPP, MP, WT, pw = ns['WORD_SCRAMBLE'], ns['TILES_PER_PAGE'], ns['MAX_PAGES'], ns['WORD_T'], ns['printed_word']
    vals = [[sc.at(lat, ci + i, cj + j) for j in range(N)] for i in range(N)]
    seen = sorted(v for row in vals for v in row if v is not None)
    log = {'ci': ci, 'cj': cj, 'on_image': len(seen)}
    if len(seen) < N * N // 2:
        log['outcome'] = 'under half the block on the image'
        return None, log
    lo, hi = seen[len(seen) // 10], seen[len(seen) * 9 // 10]
    thr = (lo + hi) / 2
    log.update(p10=lo, p90=hi, thr=thr, ink_share=round(sum(v < thr for v in seen) / len(seen), 4),
               near_thr_share=round(sum(abs(v - thr) < 0.1 * (hi - lo) for v in seen) / len(seen), 4))
    g = [[2 if v is None else int(v < thr) for v in row] for row in vals]
    best, per = None, []
    for k in range(4):
        (m00, m01), (m10, m11) = ROT_M[k]
        t0, t1 = ROT_T[k]
        off = [(t0 + m00 * u + m01 * v, t1 + m10 * u + m11 * v) for u, v in SITES]
        pads = [(off[i], WS[i]) for i in range(95, 100)]
        npad, nvalid, emin, hits = 0, 0, None, 0
        for R in range(N - TILE):
            for C in range(N - TILE):
                if any(g[R + y][C + x] != s for (y, x), s in pads):
                    continue
                npad += 1
                counter = 0
                for i in range(77, 95):
                    y, x = off[i]
                    counter = counter << 1 | (g[R + y][C + x] ^ WS[i]) & 1
                if counter // TPP >= MP:
                    continue
                nvalid += 1
                word = pw(counter)
                err = sum(g[R + y][C + x] != w for (y, x), w in zip(off, word))
                emin = err if emin is None else min(emin, err)
                if err <= WT:
                    hits += 1
                    if best is None or err < best[0]:
                        best = (err, k, ci + R, cj + C, counter)
        per.append({'turn': k, 'pads_match': npad, 'valid_counter': nvalid, 'fewest_errors': emin, 'hits': hits})
    log['turns'] = per
    log['outcome'] = 'hit %s' % (list(best),) if best else 'no address word within %d errors' % WT
    return best, log


def lat_geom(lat, pitch_xy):
    oy, ox, ay, ax, by, bx = lat
    la, lb = math.hypot(ay, ax), math.hypot(by, bx)
    r = dict(lat=[round(v, 5) for v in lat], step_i=round(la, 5), step_j=round(lb, 5),
             angle_deg=round(math.degrees(math.atan2(-ax, ay)), 4),
             ortho_cos=round((ay * by + ax * bx) / (la * lb), 5),
             origin_frac_px=[round(oy % 1, 3), round(ox % 1, 3)])
    if pitch_xy:
        r['step_i_vs_true_pct'] = round(100 * (la / pitch_xy[0] - 1), 3)
        r['step_j_vs_true_pct'] = round(100 * (lb / pitch_xy[1] - 1), 3)
    return r


def diag(name):
    t0, c0 = time.time(), time.process_time()
    ns = P.load('orig')
    path, dpi = P.img(name)
    tr = P.TRUTH[name]
    sc = ns['Scan'](path, dpi)
    rec = {'image': name, 'dpi_seed': dpi, 'pitch_seed': sc.pitch, 'pitch_xy_true': tr.get('pitch_xy'),
           'W': sc.W, 'H': sc.H, 'cands': [], 'first_lattice_probe': None}
    blocks = ((-96, -96), (-300, -96), (108, -96), (-96, -300), (-96, 108),
              (-500, -96), (308, -96), (-96, -500), (-96, 308))
    for fy, fx in ((0.5, 0.5), (0.35, 0.5), (0.65, 0.5), (0.5, 0.3), (0.5, 0.7),
                   (0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3)):
        cy, cx = sc.H * fy, sc.W * fx
        for f in (1, 0.96, 1.04):
            p = sc.pitch * f
            sc.aperture(p)
            log = {'fy': fy, 'fx': fx, 'f': f, 'p': round(p, 4)}
            t = time.time()
            lat = D.track_logged(sc, cy, cx, p, ns, log)
            log['track_s'] = round(time.time() - t, 2)
            if lat:
                sc.aperture((math.hypot(lat[2], lat[3]) + math.hypot(lat[4], lat[5])) / 2)   # as track does
                log['ap'] = sc.ap
                log['geom'] = lat_geom(lat, tr.get('pitch_xy') or [tr['pitch_px']] * 2)
                log['first_tile'] = []
                hit = None
                t = time.time()
                nacc = sum(1 for c in rec['cands'] if 'geom' in c)
                for ci, cj in (blocks if nacc < 3 else blocks[:1]):     # all 9 blocks on the first 3 lattices
                    best, fl = first_tile_logged(sc, ns, lat, ci, cj)
                    log['first_tile'].append(fl)
                    if best:
                        hit = best
                        break
                log['first_tile_s'] = round(time.time() - t, 2)
                if hit:
                    t = time.time()
                    placed = ns['Receiver']().place_page(sc, lat)
                    log['place_page'] = {'placed': len(placed) if placed else 0, 's': round(time.time() - t, 2)}
                if rec['first_lattice_probe'] is None:
                    pr = {'lat': log['geom']['lat'], 'offsets': [], 'apertures': []}
                    ap0, st0 = sc.ap, sc.step
                    for a in range(4):
                        for b in range(4):
                            L = (lat[0] + a / 4 * lat[2] + b / 4 * lat[4], lat[1] + a / 4 * lat[3] + b / 4 * lat[5]) + tuple(lat[2:])
                            _, fl = first_tile_logged(sc, ns, L, -96, -96)
                            pr['offsets'].append({'di': a / 4, 'dj': b / 4,
                                                  'fewest_errors': min((q['fewest_errors'] for q in fl.get('turns', [])
                                                                        if q['fewest_errors'] is not None), default=None),
                                                  'hits': sum(q['hits'] for q in fl.get('turns', [])),
                                                  'near_thr_share': fl.get('near_thr_share')})
                    for ap in (1, 2, 3):
                        sc.ap, sc.step = ap, 1
                        _, fl = first_tile_logged(sc, ns, lat, -96, -96)
                        pr['apertures'].append({'ap': ap, 'fewest_errors': min((q['fewest_errors'] for q in fl.get('turns', [])
                                                                                if q['fewest_errors'] is not None), default=None),
                                                'hits': sum(q['hits'] for q in fl.get('turns', [])),
                                                'near_thr_share': fl.get('near_thr_share')})
                    sc.ap, sc.step = ap0, st0
                    rec['first_lattice_probe'] = pr
            rec['cands'].append(log)
    rec['wall_s'] = round(time.time() - t0, 1)
    rec['process_s'] = round(time.process_time() - c0, 1)
    acc = [c for c in rec['cands'] if c['outcome'] == 'accepted']
    rec['summary'] = {'candidates': len(rec['cands']), 'accepted': len(acc),
                      'first_tile_hits': sum(1 for c in acc if 'place_page' in c),
                      'placed': [c['place_page']['placed'] for c in acc if 'place_page' in c]}
    return rec


if __name__ == '__main__':
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 2
    t = time.time()
    with Pool(jobs, maxtasksperchild=1) as pool:
        R = pool.map(diag, IMAGES, chunksize=1)
    for r in R:
        print(r['image'], r['summary'], 'wall %.0fs proc %.0fs' % (r['wall_s'], r['process_s']), flush=True)
    json.dump({'what': __doc__.split('\n\n')[0], 'images': R}, open(os.path.join(R2, 'area400.json'), 'w'), indent=1)
    print('done in %.1f s' % (time.time() - t))
