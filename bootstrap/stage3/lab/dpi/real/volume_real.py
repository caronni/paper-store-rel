"""Card 5.8 on real scans, phase B3: the Oct 26 volume read by the reader of
today, the twelve d pages in order d01..d12 at 600 dpi (pitch 3.0), ONE
Receiver.

The reader's own main() is run as it stands (section 10 of c_readable.py):
its input() is fed '<path> 600' for d01..d12 in order (then EOF), so main
calls Receiver.read_scan page by page and, once the volume closes, takes the
payload apart by today's header (first byte n, n order bytes, 2-byte length
L, L bytes the cm2 block, the rest d.ata) and writes d.py and d.ata into the
current directory, which is build/stage3-revamp/dpi/real/volume_run/<reader>/.
The harness only observes, in the namespace:
  Receiver.__init__   keeps the Receiver main() makes;
  Receiver.read_scan  per page: the progress line, placed / decoded /
                      certified, symbols held / needed, wall and process
                      time, what read_scan printed;
  Receiver.place_page placed and, for protor2, placed from a local lattice;
  d                   (the inherited cm2 decoder main() calls) its arguments'
                      sizes, its wall and process time, its result's length
                      and sha256; run under an interval timer (--cap s): a
                      decoder that has not stopped by then is interrupted and
                      that is recorded (an exception out of main()).
main()'s printed output is kept whole; the header fields are read off the
payload by the harness too (n, the orders, L, d.ata's length), and the files
main wrote are hashed.

Readers: orig (runs.load_ns, c_readable.py) and protor2 (proto_run.load,
c_incremental_r2.py).  Record: build/stage3-revamp/dpi/real/volume.json
{reader: record} (resumable per reader; written under a file lock, the two
readers run as two processes).

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/volume_real.py orig [--cap 900]
"""
import argparse, contextlib, fcntl, hashlib, io, json, os, re, signal, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = os.path.dirname(HERE)
sys.path.insert(0, DPI)
sys.path.insert(0, os.path.join(DPI, 'round2'))
import runs                                            # noqa: E402
import proto_run as P                                  # noqa: E402

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
TRUTH = os.path.join(OUT, 'truth.json')
VOLUME = os.path.join(OUT, 'volume.json')
RUNDIR = os.path.join(OUT, 'volume_run')
PAGES = ['d%02d_600' % i for i in range(1, 13)]
EXPECT = dict(bytes=1648660, sha256='78d9a4b461923351ec0aa3bfd670104cb6c2def1e207a5db813fa4110c90168e')


class Cap(Exception):
    pass


class Tee(io.TextIOBase):
    def __init__(self, *s):
        self.s = s

    def write(self, x):
        for s in self.s:
            s.write(x)
            s.flush()
        return len(x)


def parse_line(line):
    r = {}
    if not line:
        return r
    for pat, keys in ((r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)',
                       ('placed', 'of', 'decoded', 'certified')),
                      (r'symbols held (\d+) / needed (\d+); (\w+)', ('held', 'needed', 'state')),
                      (r': page (\d+), turn (\d+)', ('page', 'turn'))):
        m = re.search(pat, line)
        if m:
            r.update({k: (int(v) if v.isdigit() else v) for k, v in zip(keys, m.groups())})
    return r


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(reader, rec):
    with open(VOLUME + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        allr = json.load(open(VOLUME)) if os.path.exists(VOLUME) else {}
        allr[reader] = rec
        tmp = VOLUME + '.tmp.%d' % os.getpid()
        json.dump(allr, open(tmp, 'w'), indent=1)
        os.replace(tmp, VOLUME)


def run(reader, cap):
    T = {r['name']: r for r in json.load(open(TRUTH))['images']}
    g = runs.load_ns().__dict__ if reader == 'orig' else P.load(reader)
    Receiver = g['Receiver']
    rec = dict(reader=reader, pages_fed=[], pages=[], cap_s=cap, expect=EXPECT,
               record_sha_runs=runs.RECORD_SHA, started=time.strftime('%Y-%m-%d %H:%M:%S'))
    st = dict(rx=None, pp=None)
    o_init, o_read, o_place, o_d = Receiver.__init__, Receiver.read_scan, Receiver.place_page, g['d']

    def init(self, *a, **k):
        o_init(self, *a, **k)
        st['rx'] = self

    def place_page(self, sc, lat):
        placed = o_place(self, sc, lat)
        if placed:
            st['pp'] = dict(placed=len(placed), rot=sc.rot, page=self.page)
            if reader.startswith('proto'):
                st['pp']['placed_local'] = sum(1 for v in placed.values() if v[2] is not lat)
        return placed

    def read_scan(self, name, dpi):
        st['pp'] = None
        w, c = time.perf_counter(), time.process_time()
        pg = dict(path=name, dpi=dpi)
        try:
            line = o_read(self, name, dpi)
            return line
        except Exception as e:      # noqa: BLE001  main() catches some; record and pass on
            line = None
            pg['exception'] = '%s: %s' % (type(e).__name__, e)
            raise
        finally:
            pg.update(wall_s=round(time.perf_counter() - w, 2), process_s=round(time.process_time() - c, 2),
                      line=line, place=st['pp'], **parse_line(line))
            v = self.vol
            if v is not None:
                pg.update(vol_held=len(v.symbols), vol_K=v.K, vol_closed=v.payload is not None,
                          vol_scans=list(v.scans))
            rec['pages'].append(pg)
            save(reader, rec)
            print('[harness] %s: placed %s cert %s held %s/%s wall %.1fs cpu %.1fs' % (
                os.path.basename(name), pg.get('placed'), pg.get('certified'), pg.get('vol_held'),
                pg.get('vol_K'), pg['wall_s'], pg['process_s']), file=sys.stderr, flush=True)

    def d(y, r, t=(0, 1, 2, 3, 4, 6)):
        info = dict(y_bits=y.bit_length(), y_bytes=(y.bit_length() + 7) // 8, primer_len=len(r),
                    orders=list(t), n_orders=len(t))
        rec['d_call'] = info
        save(reader, rec)
        print('[harness] d() called: state %d bits, %d orders %s' % (info['y_bits'], len(t), list(t)[:16]),
              file=sys.stderr, flush=True)

        def alarm(*_):
            raise Cap('d() did not stop within %d s' % cap)
        old = signal.signal(signal.SIGALRM, alarm)
        signal.setitimer(signal.ITIMER_REAL, cap)
        w, c = time.perf_counter(), time.process_time()
        try:
            out = o_d(y, r, t)
            info.update(returned=True, out_bytes=len(out), out_sha256=sha(out), out_head=out[:120].hex())
            return out
        except BaseException as e:
            info.update(returned=False, exception='%s: %s' % (type(e).__name__, e))
            raise
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)
            info.update(wall_s=round(time.perf_counter() - w, 2), process_s=round(time.process_time() - c, 2))
            save(reader, rec)

    feed = iter(PAGES)

    def inp(prompt=''):
        try:
            n = next(feed)
        except StopIteration:
            raise EOFError
        rec['pages_fed'].append(n)
        return '%s 600' % T[n]['path']

    Receiver.__init__, Receiver.read_scan, Receiver.place_page = init, read_scan, place_page
    g['d'], g['input'] = d, inp
    cwd = os.path.join(RUNDIR, reader)
    os.makedirs(cwd, exist_ok=True)
    before = {f: sha(open(os.path.join(cwd, f), 'rb').read()) for f in os.listdir(cwd)}
    rec['cwd'] = cwd
    rec['files_before'] = before
    out = io.StringIO()
    old_cwd = os.getcwd()
    os.chdir(cwd)
    w, c = time.perf_counter(), time.process_time()
    try:
        with contextlib.redirect_stdout(Tee(out, sys.__stdout__)):
            g['main']()
        rec['main'] = 'returned'
    except BaseException as e:      # noqa: BLE001
        rec['main'] = 'raised'
        rec['main_exception'] = '%s: %s' % (type(e).__name__, e)
        rec['main_traceback'] = traceback.format_exc()
    finally:
        os.chdir(old_cwd)
    rec['main_wall_s'] = round(time.perf_counter() - w, 2)
    rec['main_process_s'] = round(time.process_time() - c, 2)
    rec['main_printed'] = out.getvalue().splitlines()
    rx = st['rx']
    v = rx.vol if rx is not None else None
    if v is not None:
        rec['volume'] = dict(held=len(v.symbols), K=v.K, closed=v.payload is not None, scans=list(v.scans))
        if v.payload is not None:
            p = bytes(v.payload)
            closed_on = next((pg['path'] for pg in rec['pages'] if pg.get('vol_closed')), None)
            n = p[0]
            L = int.from_bytes(p[1 + n:3 + n], 'big')
            k = 3 + n + L
            rec['volume'].update(
                closed_on=closed_on,
                closed_on_page_index=[pg['path'] for pg in rec['pages']].index(closed_on) + 1 if closed_on else None,
                payload_bytes=len(p), payload_sha256=sha(p), payload_head=p[:64].hex(),
                matches_oct26=(len(p) == EXPECT['bytes'] and sha(p) == EXPECT['sha256']),
                matches_runs_record=sha(p) == runs.RECORD_SHA,
                header_today=dict(n=n, orders=list(p[1:1 + n]), L=L, block_from=3 + n, block_to=k,
                                  block_bytes=len(p[3 + n:k]), d_ata_bytes=len(p[k:]),
                                  L_within_payload=k <= len(p)))
    rec['files_after'] = {f: dict(bytes=os.path.getsize(os.path.join(cwd, f)),
                                  sha256=sha(open(os.path.join(cwd, f), 'rb').read()))
                          for f in sorted(os.listdir(cwd))}
    rec['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
    rec['done'] = True
    save(reader, rec)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('reader', choices=('orig', 'protor2'))
    ap.add_argument('--cap', type=int, default=900)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    if os.path.exists(VOLUME) and not a.force:
        r = json.load(open(VOLUME)).get(a.reader)
        if r and r.get('done'):
            print('%s: done already (volume.json); --force to run again' % a.reader)
            return
    r = run(a.reader, a.cap)
    print('[harness] main %s; volume %s; d() %s' % (r['main'], r.get('volume', {}).get('closed'),
                                                    r.get('d_call')), file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
