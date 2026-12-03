"""Card 5.8 extras after runs.py: (1) page 2 of the PDF alone at 1200 dpi
(truth seed) to the volume; (2) on the crop-sweep's failing crops, why no
tile is placed: the lattice, the first tile at place_page's nine blocks,
and the tiles a breadth-first walk places (place_page's own walk, driven
here without its floor of three placed tiles).

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/extras.py [--jobs 8]
Writes build/stage3-revamp/dpi/extras.json.
"""
import json, os, sys, time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs  # noqa: E402

CROPS = ['cropsweep_600_10mm', 'cropsweep_600_15mm', 'cropsweep_600_20mm', 'cropsweep_600_30mm',
         'cropsweep_1200_10mm', 'cropsweep_1200_15mm', 'cropsweep_1200_20mm', 'cropsweep_1200_30mm']


def page2_alone(_):
    ns = runs.load_ns()
    rx = ns.Receiver()
    p = runs.page2_of('plain_1200')
    rec = runs.read_one(ns, rx, p, 1200)
    rec['path'] = p
    if rx.vol is not None:
        rec['volume_state'] = rx.vol.state()
    return dict(job='plain_1200 page 2 alone', **rec)


def crop_why(name):
    ns = runs.load_ns()
    tr = runs.truth()[name]
    sc = ns.Scan(tr['path'], 200 * tr['pitch_px'])
    rx = ns.Receiver()
    out = dict(job=name, size_hw=tr['size_hw'], cells_hw=[round(x / tr['pitch_px'], 1) for x in tr['size_hw']],
               lattices=[])
    t0 = time.time()
    for lat in sc.find_lattice():
        L = dict(runs.lat_geom(lat))
        L = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in L.items()}
        hits = []
        for bi, (ci, cj) in enumerate(runs.BLOCKS):
            h = sc.first_tile(lat, ci, cj)
            hits.append(None if not h else dict(block=bi, err=h[0], rot=h[1], counter=h[4]))
            if h and 'walk' not in L:
                _, sc.rot, ai, aj, counter = h
                sc.anchor = (ai, aj)
                rx.page, local = divmod(counter, ns.TILES_PER_PAGE)
                sc.t0 = divmod(local, ns.TILES_X)
                placed, queue, seen = {}, [sc.t0], {sc.t0}      # place_page's walk, no floor
                while queue:
                    tile = queue.pop(0)
                    rx.place_tile(sc, lat, tile, placed)
                    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                        t = (tile[0] + dy, tile[1] + dx)
                        if 0 <= t[0] < ns.TILES_Y and 0 <= t[1] < ns.TILES_X and t not in seen:
                            seen.add(t)
                            queue.append(t)
                cert = 0
                for tile, dd in placed.items():
                    c = rx.page * ns.TILES_PER_PAGE + tile[0] * ns.TILES_X + tile[1]
                    cert += bool(rx.decode_tile(sc, lat, tile, dd, c))
                L['walk'] = dict(first_tile=list(sc.t0), placed=len(placed), certified=cert,
                                 tiles=sorted(map(list, placed)))
        L['first_tile_hits'] = [h for h in hits if h]
        L['blocks_on_image'] = sum(1 for h in hits)  # all nine tried
        out['lattices'].append(L)
        if len(out['lattices']) >= 3 or 'walk' in L:
            break
    out['seconds'] = round(time.time() - t0, 1)
    return out


def run(arg):
    fn, x = arg
    return fn(x)


def main():
    jobs = [(page2_alone, None)] + [(crop_why, n) for n in CROPS]
    n = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 8
    res = []
    with Pool(n, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(run, jobs):
            print(json.dumps(r)[:600], flush=True)
            res.append(r)
    json.dump(res, open(os.path.join(runs.OUT, 'extras.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
