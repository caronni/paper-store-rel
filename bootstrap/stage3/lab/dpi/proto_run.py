"""Card 5.8, the incremental local lattice: today's reader against the prototype.

Runs bootstrap/stage3/c_readable.py (orig) and the harness copy
bootstrap/stage3/lab/dpi/c_incremental.py (proto) as b.py writes c.py: the
chain build's slice build/sheets/stage1/upper/b.py[:S2] in front, then the
text, in one namespace (stage3/unit_c.py's harness).  Each job is one
Receiver fed one or two scans through read_scan(name, dpi), the dpi the truth
seed (200 x the true pitch at the centre).  The readers are not changed; the
harness wraps, in the namespace only:
  Scan.track             every lattice candidate (start pixel, trial pitch,
                         accepted lattice's steps and angle, or None);
  Receiver.place_page    the lattice that placed, the tiles placed, and for
                         proto how many were placed from a local lattice;
  Receiver.decode_tile   every tile decoded and whether it certified.
Writes build/stage3-revamp/dpi/logs/<reader>__<job>.json and .log.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/proto_run.py \
      --readers orig,proto --jobs 8 [--only JOB,...] [--set NAME]
"""
import argparse
import contextlib
import io
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
BOOT = os.path.join(ROOT, 'bootstrap')
OUT = os.path.join(BOOT, 'build/stage3-revamp/dpi')
LOGS = os.path.join(OUT, 'logs')
MAT = os.path.join(OUT, 'material')
SHEETS = os.path.join(BOOT, 'build/stage4/sheets')
CHAIN = os.path.join(BOOT, 'build/sheets/stage1/upper')
READERS = {'orig': os.path.join(BOOT, 'stage3/c_readable.py'),
           'proto': os.path.join(BOOT, 'stage3/lab/dpi/c_incremental.py'),
           'protor2': os.path.join(BOOT, 'stage3/lab/dpi/c_incremental_r2.py')}

TRUTH = {r['name']: r for r in json.load(open(os.path.join(OUT, 'truth.json')))['images']}
if os.path.exists(os.path.join(OUT, 'proto_truth.json')):     # proto_material.py's supplement
    TRUTH.update({r['name']: r for r in json.load(open(os.path.join(OUT, 'proto_truth.json')))['images']})


def img(name):
    return TRUTH[name]['path'], 200.0 * TRUTH[name]['pitch_px']


# job name -> list of (image name) fed in order to one Receiver
JOBS = {}
for k in ('k1', 'k2', 'k4', 'k8', 'k2_v2'):
    for d in (600, 1200):
        JOBS['persp_%d_%s' % (d, k)] = ['persp_%d_%s' % (d, k)]
for a in ('a0.5', 'a1', 'a2'):
    for d in (600, 1200):
        JOBS['warp_%d_%s' % (d, a)] = ['warp_%d_%s' % (d, a)]
for r in ('+10', '-10', '+15'):
    JOBS['rotated_1200_%s' % r] = ['rotated_1200_%s' % r]
for c in ('half_centre', 'half_corner', 'quarter_centre', 'quarter_corner'):
    JOBS['crop_1200_%s' % c] = ['crop_1200_%s' % c]
for v in ('arch', 'arch40'):
    JOBS['%s_p0+p1' % v] = ['%s_p0' % v, '%s_p1' % v]
    JOBS['%s_p1' % v] = ['%s_p1' % v]
# the supplement (proto_material.py): past the brief's distortions, and page 2 distorted alike
for d, k in ((1200, 'k12'), (1200, 'k16'), (1200, 'k24'), (1200, 'k4_v4'), (1200, 'k8_v8'),
             (600, 'k12'), (600, 'k16'), (600, 'k8_v8')):
    JOBS['persp_%d_%s' % (d, k)] = ['persp_%d_%s' % (d, k)]
for d, k in ((1200, 'k4'), (1200, 'k8'), (1200, 'k2_v2'), (600, 'k4'), (600, 'k8'), (600, 'k2_v2'),
             (1200, 'k12'), (1200, 'k8_v8')):
    JOBS['persp_%d_%s+p2' % (d, k)] = ['persp_%d_%s' % (d, k), 'p2_persp_%d_%s' % (d, k)]
for a in ('a4', 'a8', 'a16'):
    JOBS['warp_1200_%s' % a] = ['warp_1200_%s' % a]
for a in ('a1_n4', 'a2_n4', 'a4_n4', 'a2_n8'):
    JOBS['warpn_1200_%s' % a] = ['warpn_1200_%s' % a]
JOBS['plain_1200'] = ['plain_1200']
JOBS['plain_600'] = ['plain_600']

SETS = {
    'regression': ['plain_1200', 'plain_600', 'arch_p0+p1', 'arch40_p0+p1'],
}


def load(reader):
    b = json.load(open(os.path.join(CHAIN, 'build.json')))
    pre = open(os.path.join(CHAIN, 'b.py'), 'rb').read()[:b['s2']]
    src = open(READERS[reader], 'rb').read()
    ns = {'__name__': 'form_' + reader}
    exec(compile(pre + src, READERS[reader], 'exec'), ns)
    return ns


def regions(tiles, ny=35, nx=24):
    """Certified tiles by thirds of the page's tile grid: 3 x 3 counts, and
    centre / edges / corners."""
    ry = [0, 12, 24, 35]
    rx = [0, 8, 16, 24]
    g = [[0] * 3 for _ in range(3)]
    tot = [[0] * 3 for _ in range(3)]
    for a in range(3):
        for c in range(3):
            tot[a][c] = (ry[a + 1] - ry[a]) * (rx[c + 1] - rx[c])
    for (y, x) in tiles:
        a = next(i for i in range(3) if ry[i] <= y < ry[i + 1])
        c = next(i for i in range(3) if rx[i] <= x < rx[i + 1])
        g[a][c] += 1
    cls = {'centre': 0, 'edges': 0, 'corners': 0}
    clsn = {'centre': 0, 'edges': 0, 'corners': 0}
    for a in range(3):
        for c in range(3):
            k = 'centre' if a == c == 1 else ('edges' if 1 in (a, c) else 'corners')
            cls[k] += g[a][c]
            clsn[k] += tot[a][c]
    return {'grid3x3': g, 'grid3x3_of': tot, 'classes': cls, 'classes_of': clsn}


def run_job(args):
    reader, job = args
    base = os.path.join(LOGS, '%s__%s' % (reader, job))
    rec = {'reader': reader, 'job': job, 'scans': []}
    out = io.StringIO()
    t_all = time.time()
    try:
        ns = load(reader)
        Scan, Receiver = ns['Scan'], ns['Receiver']
        cur = {}
        o_track, o_place_page, o_decode = Scan.track, Receiver.place_page, Receiver.decode_tile

        def track(self, cy, cx, p):
            t = time.time()
            lat = o_track(self, cy, cx, p)
            c = {'cy': round(cy, 1), 'cx': round(cx, 1), 'p': round(p, 4), 's': round(time.time() - t, 2)}
            if lat:
                oy, ox, ay, ax, by, bx = lat
                la, lb = (ay * ay + ax * ax) ** .5, (by * by + bx * bx) ** .5
                import math
                c.update(lat=[round(v, 5) for v in lat], la=round(la, 5), lb=round(lb, 5),
                         angle_deg=round(math.degrees(math.atan2(-ax, ay)), 4),
                         ortho_cos=round((ay * by + ax * bx) / (la * lb), 5))
            cur['cands'].append(c)
            return lat

        def place_page(self, sc, lat):
            t = time.time()
            placed = o_place_page(self, sc, lat)
            sc.lat_used = lat
            pp = {'lat': [round(v, 5) for v in lat], 's': round(time.time() - t, 2),
                  'placed': len(placed) if placed else 0}
            if placed:
                cur['last'] = (sc, placed)
                pp['rot'] = sc.rot
                pp['t0'] = list(sc.t0)
                pp['page'] = self.page
                pp['tiles'] = sorted(list(t) for t in placed)
                if reader.startswith('proto'):
                    pp['placed_local'] = sum(1 for v in placed.values() if v[2] is not lat)
            cur['place_pages'].append(pp)
            return placed

        def decode_tile(self, sc, lat, tile, dd, counter):
            r = o_decode(self, sc, lat, tile, dd, counter)
            cur['decoded'].append([tile[0], tile[1], bool(r)])
            return r

        Scan.track, Receiver.place_page, Receiver.decode_tile = track, place_page, decode_tile
        rx = Receiver()
        for name in JOBS[job]:
            path, dpi = img(name)
            cur.clear()
            cur.update(cands=[], place_pages=[], decoded=[])
            t = time.time()
            with contextlib.redirect_stdout(out):
                print('== %s %s dpi %.3f' % (reader, name, dpi))
                try:
                    line = rx.read_scan(path, dpi)
                except Exception as e:  # the reader's own failure is a result
                    line = 'EXCEPTION %r' % e
                print(line)
            wall = time.time() - t
            vol = rx.vol
            cert = sorted((y, x) for y, x, ok in cur['decoded'] if ok)
            # the measurement beyond the reader: every placed tile the reader did not
            # decode (it stops at the volume's close, and skips tiles held) decoded now,
            # by the reader's own decode_tile, so the certified count covers the page
            full, tf = set(cert), time.time()
            if 'last' in cur:
                sc_, placed_ = cur['last']
                done = set((y, x) for y, x, _ in cur['decoded'])
                for tile, dd in placed_.items():
                    if tile not in done:
                        counter = rx.page * 840 + tile[0] * 24 + tile[1]
                        if o_decode(rx, sc_, sc_.lat_used, tile, dd, counter):
                            full.add(tile)
                del cur['last']
            placed_pp = [p for p in cur['place_pages'] if p['placed']]
            s = {'image': name, 'dpi_seed': dpi, 'line': line, 'wall_s': round(wall, 2),
                 'candidates': cur['cands'], 'n_candidates': len(cur['cands']),
                 'n_lattices': sum(1 for c in cur['cands'] if 'lat' in c),
                 'place_pages': [{k: v for k, v in p.items() if k != 'tiles'} for p in cur['place_pages']],
                 'tiles_placed': placed_pp[-1]['placed'] if placed_pp else 0,
                 'placed_local': placed_pp[-1].get('placed_local') if placed_pp else None,
                 'tiles_decoded': len(cur['decoded']),
                 'tiles_certified': len(cert),
                 'certified_tiles': [list(t) for t in cert],
                 'placed_tiles': placed_pp[-1]['tiles'] if placed_pp else [],
                 'regions': regions(cert),
                 'tiles_certified_all_placed': len(full),
                 'regions_all_placed': regions(full),
                 'all_placed_extra_s': round(time.time() - tf, 2),
                 'volume_closed': bool(vol and vol.payload is not None),
                 'symbols_held': len(vol.symbols) if vol else None,
                 'K': vol.K if vol else None}
            if vol and vol.payload is not None:
                s['payload_sha256'] = ns['sha256'](vol.payload).hex()
            rec['scans'].append(s)
    except Exception:
        rec['error'] = traceback.format_exc()
    rec['wall_s'] = round(time.time() - t_all, 2)
    open(base + '.log', 'w').write(out.getvalue() + ('\n' + rec['error'] if 'error' in rec else ''))
    json.dump(rec, open(base + '.json', 'w'), indent=1)
    summ = ' | '.join('%s placed %d cert %d (all placed %d) closed %s %.0fs' % (
        s['image'], s['tiles_placed'], s['tiles_certified'], s['tiles_certified_all_placed'],
        s['volume_closed'], s['wall_s'])
        for s in rec['scans'])
    return '%-5s %-26s %s%s' % (reader, job, summ, ' ERROR' if 'error' in rec else '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--readers', default='orig,proto')
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--only', default='')
    ap.add_argument('--set', default='')
    a = ap.parse_args()
    os.makedirs(LOGS, exist_ok=True)
    jobs = list(JOBS)
    if a.set:
        jobs = SETS[a.set]
    if a.only:
        jobs = a.only.split(',')
    work = [(r, j) for j in jobs for r in a.readers.split(',')]
    print('%d runs on %d processes' % (len(work), a.jobs), flush=True)
    t = time.time()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for line in pool.imap_unordered(run_job, work):
            print('%7.1fs %s' % (time.time() - t, line), flush=True)


if __name__ == '__main__':
    main()
