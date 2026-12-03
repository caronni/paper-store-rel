"""Card 5.8 on real scans, phase B3: the incremental local lattice against
today's reader on the flatbed scans of build/stage3-revamp/dpi/real/truth.json.

Readers (lab/dpi/proto_run.READERS, round2/proto2_run registers the guards):
  orig          bootstrap/stage3/c_readable.py
  protor2       lab/dpi/c_incremental_r2.py (local lattice, radius 2)
  protoguardr2  lab/dpi/round2/c_incremental_guard_r2.py (the guard, radius 2)
each loaded by proto_run's own load (b.py[:S2] in front, one namespace; the
round-2 load wrapper is not used).  Scans: the twelve d pages and a, b, c at
600 and 1200 (18 x 3 = 54 reads), each read by a fresh Receiver at
dpi = 200 * pitch_px (truth.json), one read per worker process (Pool,
maxtasksperchild=1).  The measure is proto_run.run_job's, copied (that
function is bound to its JOBS/TRUTH): Scan.track, Receiver.place_page and
Receiver.decode_tile wrapped in the namespace; after the read every placed
tile the reader did not decode is decoded by the reader's own decode_tile
(certified over all placed tiles); placed_local for the proto readers; the
regions (centre/edges/corners); wall (perf_counter) and process time
(time.process_time) of the read and of the all-placed pass, in the worker.

Records: build/stage3-revamp/dpi/real/runs/proto.jsonl (one line per read,
resumable); the reader's printed output per read in
build/stage3-revamp/dpi/real/logs/proto/<reader>__<scan>.log.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/proto_real.py \
      [--jobs 2] [--readers orig,protor2,protoguardr2] [--only d01_600,...]
"""
import argparse, contextlib, hashlib, io, json, math, os, re, sys, time, traceback
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = os.path.dirname(HERE)
sys.path.insert(0, DPI)
sys.path.insert(0, os.path.join(DPI, 'round2'))
import proto_run as P                                  # noqa: E402
import proto2_run                                      # noqa: E402  (registers protoguard, protoguardr2)

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
TRUTH = os.path.join(OUT, 'truth.json')
JSONL = os.path.join(OUT, 'runs', 'proto.jsonl')
RLOGS = os.path.join(OUT, 'logs', 'proto')
READERS = ('orig', 'protor2', 'protoguardr2')
SCANS_1200 = ['a_1200', 'b_1200', 'c_1200']
SCANS_600 = ['a_600', 'b_600', 'c_600'] + ['d%02d_600' % i for i in range(1, 13)]
load = proto2_run._load                                # proto_run.load as it is, unwrapped


def truth():
    return {r['name']: r for r in json.load(open(TRUTH))['images']}


def parse_line(line):
    r = {}
    if not line:
        return r
    m = re.search(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)', line)
    if m:
        r.update(placed_line=int(m.group(1)), decoded_line=int(m.group(3)), certified_line=int(m.group(4)))
    m = re.search(r'symbols held (\d+) / needed (\d+); (\w+)', line)
    if m:
        r.update(held=int(m.group(1)), needed=int(m.group(2)), state=m.group(3))
    m = re.search(r': page (\d+), turn (\d+)', line)
    if m:
        r.update(page=int(m.group(1)), turn=int(m.group(2)))
    return r


def run_one(job):
    reader, name = job
    tr = truth()[name]
    path, dpi = tr['path'], 200.0 * tr['pitch_px']
    rec = dict(reader=reader, scan=name, print=tr['print'], dpi_declared=tr['dpi'], pitch_px=tr['pitch_px'],
               dpi_seed=round(dpi, 3), pid=os.getpid())
    out = io.StringIO()
    w_all, c_all = time.perf_counter(), time.process_time()
    try:
        ns = load(reader)
        Scan, Receiver = ns['Scan'], ns['Receiver']
        cur = dict(cands=[], place_pages=[], decoded=[])
        o_track, o_place_page, o_decode = Scan.track, Receiver.place_page, Receiver.decode_tile

        def track(self, cy, cx, p):
            t = time.perf_counter()
            lat = o_track(self, cy, cx, p)
            c = {'cy': round(cy, 1), 'cx': round(cx, 1), 'p': round(p, 4), 's': round(time.perf_counter() - t, 2)}
            if lat:
                oy, ox, ay, ax, by, bx = lat
                la, lb = (ay * ay + ax * ax) ** .5, (by * by + bx * bx) ** .5
                c.update(lat=[round(v, 5) for v in lat], la=round(la, 5), lb=round(lb, 5),
                         angle_deg=round(math.degrees(math.atan2(-ax, ay)), 4),
                         ortho_cos=round((ay * by + ax * bx) / (la * lb), 5))
            cur['cands'].append(c)
            return lat

        def place_page(self, sc, lat):
            t = time.perf_counter()
            placed = o_place_page(self, sc, lat)
            sc.lat_used = lat
            pp = {'lat': [round(v, 5) for v in lat], 's': round(time.perf_counter() - t, 2),
                  'placed': len(placed) if placed else 0}
            if placed:
                cur['last'] = (sc, placed)
                pp.update(rot=sc.rot, t0=list(sc.t0), page=self.page, tiles=sorted(list(t) for t in placed))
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
        w, c = time.perf_counter(), time.process_time()
        with contextlib.redirect_stdout(out):
            print('== %s %s dpi %.3f' % (reader, name, dpi))
            try:
                line = rx.read_scan(path, dpi)
                exc = None
            except Exception as e:     # noqa: BLE001  the reader's own failure is a result
                line, exc = None, '%s: %s' % (type(e).__name__, e)
            print(line if line is not None else 'EXCEPTION ' + exc)
        wall, proc = time.perf_counter() - w, time.process_time() - c
        vol = rx.vol
        cert = sorted((y, x) for y, x, ok in cur['decoded'] if ok)
        # proto_run's measure: every placed tile the reader did not decode, decoded now
        full, tw, tc, n_extra = set(cert), time.perf_counter(), time.process_time(), 0
        if 'last' in cur:
            sc_, placed_ = cur['last']
            done = set((y, x) for y, x, _ in cur['decoded'])
            for tile, dd in placed_.items():
                if tile not in done:
                    n_extra += 1
                    counter = rx.page * 840 + tile[0] * 24 + tile[1]
                    if o_decode(rx, sc_, sc_.lat_used, tile, dd, counter):
                        full.add(tile)
            del cur['last']
        placed_pp = [p for p in cur['place_pages'] if p['placed']]
        rec.update(line=line, error_read=exc, wall_s=round(wall, 2), process_s=round(proc, 2),
                   printed=out.getvalue().splitlines(),
                   n_candidates=len(cur['cands']), n_lattices=sum(1 for c in cur['cands'] if 'lat' in c),
                   candidates=cur['cands'],
                   place_pages=[{k: v for k, v in p.items() if k != 'tiles'} for p in cur['place_pages']],
                   tiles_placed=placed_pp[-1]['placed'] if placed_pp else 0,
                   placed_local=placed_pp[-1].get('placed_local') if placed_pp else None,
                   tiles_decoded=len(cur['decoded']), tiles_certified=len(cert),
                   certified_tiles=[list(t) for t in cert],
                   placed_tiles=placed_pp[-1]['tiles'] if placed_pp else [],
                   regions=P.regions(cert),
                   tiles_certified_all_placed=len(full), regions_all_placed=P.regions(full),
                   all_placed_n_extra=n_extra,
                   all_placed_extra_wall_s=round(time.perf_counter() - tw, 2),
                   all_placed_extra_process_s=round(time.process_time() - tc, 2),
                   volume_closed=bool(vol and vol.payload is not None),
                   symbols_held=len(vol.symbols) if vol else None, K=vol.K if vol else None,
                   **parse_line(line))
        if vol is not None and vol.payload is not None:
            p = bytes(vol.payload)
            rec['payload'] = dict(bytes=len(p), sha256=hashlib.sha256(p).hexdigest())
    except Exception:     # noqa: BLE001
        rec['error'] = traceback.format_exc()
    rec['job_wall_s'] = round(time.perf_counter() - w_all, 2)
    rec['job_process_s'] = round(time.process_time() - c_all, 2)
    rec['load_avg_end'] = os.getloadavg()
    open(os.path.join(RLOGS, '%s__%s.log' % (reader, name)), 'w').write(
        out.getvalue() + ('\n' + rec['error'] if 'error' in rec else ''))
    return job, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--readers', default=','.join(READERS))
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    os.makedirs(RLOGS, exist_ok=True)
    os.makedirs(os.path.dirname(JSONL), exist_ok=True)
    scans = SCANS_1200 + SCANS_600                      # 1200s first
    if a.only:
        scans = [s for s in scans if s in a.only.split(',')]
    jobs = [[r, s] for s in scans for r in a.readers.split(',')]
    done = set()
    if os.path.exists(JSONL):
        for ln in open(JSONL):
            r = json.loads(ln)
            if 'error' not in r:
                done.add((r['reader'], r['scan']))
    todo = [j for j in jobs if tuple(j) not in done]
    print('%d reads, %d done, %d to run on %d processes' % (len(jobs), len(jobs) - len(todo), len(todo), a.jobs),
          flush=True)
    t0 = time.perf_counter()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for job, r in pool.imap_unordered(run_one, todo):
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            print('[%7.1fs] %-12s %-9s placed %s cert %s all-placed %s local %s wall %.0fs cpu %.0fs%s' % (
                time.perf_counter() - t0, r['reader'], r['scan'], r.get('tiles_placed'), r.get('tiles_certified'),
                r.get('tiles_certified_all_placed'), r.get('placed_local'), r.get('wall_s', -1),
                r.get('process_s', -1), ' ERROR' if 'error' in r else ''), flush=True)
    print('done in %.1f s' % (time.perf_counter() - t0), flush=True)


if __name__ == '__main__':
    main()
