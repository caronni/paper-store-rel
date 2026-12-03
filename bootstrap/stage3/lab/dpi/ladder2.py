"""Card 5.8, the ladder two more ways (after runs.py ladder):

  low   runs.py's per-rung measure (first lattice, first tile at place_page's
        nine blocks, one tile certified) on rungs BELOW 2.5 px, 8 % apart
        (2.315 .. 1.351 px), for the images whose truth pitch is under 2.4 px;
  full  the ladder as read_scan would run it: per rung, every lattice the
        generator yields (nine start points x three factors) handed to
        Receiver.place_page until one places (place_page's own floor of
        three tiles), stopping at the first rung that places; the time per
        rung and the lattices tried.  Rungs ascending from 2.5 px; the
        no-success images run all 22 rungs (the worst case).

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/ladder2.py low|full [--jobs 8] [--only A,B]
Appends to build/stage3-revamp/dpi/runs/ladder_{low,full}.jsonl.
"""
import json, math, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs  # noqa: E402

LOW = [2.5 / 1.08 ** k for k in range(1, 9)]          # 2.315 .. 1.351 px
LOW_IMAGES = ['plain_300', 'plain_400', 'area_300', 'area_400', 'area_450']
FULL_IMAGES = ['plain_600', 'plain_1200', 'plain_2400', 'arch_p0', 'crop_1200_quarter_centre',
               'persp_1200_k4', 'plain_300', 'area_300']


def low_one(name):
    saved = runs.RUNGS
    runs.RUNGS = LOW
    try:
        r = runs.ladder_one(name)
    finally:
        runs.RUNGS = saved
    return r


def full_one(name):
    ns = runs.load_ns()
    tr = runs.truth()[name]
    sc = ns.Scan(tr['path'], 200 * runs.RUNGS[0])
    rx = ns.Receiver()
    rows, t_all = [], time.time()
    hit = None
    for k, p in enumerate(runs.RUNGS):
        sc.pitch = p
        t = time.time()
        lats, places = 0, []
        for lat in sc.find_lattice():
            lats += 1
            tp = time.time()
            placed = rx.place_page(sc, lat)
            places.append(round(time.time() - tp, 2))
            if placed:
                hit = dict(rung=k, trial_pitch=round(p, 4), placed=len(placed), lattice=runs.lat_geom(lat))
                break
        rows.append(dict(rung=k, trial_pitch=round(p, 4), lattices=lats, place_s=places,
                         placed=hit['placed'] if hit else 0, seconds=round(time.time() - t, 2)))
        print('%s full rung %d p=%.3f lattices %d placed %s %.1fs' % (name, k, p, lats, rows[-1]['placed'],
                                                                        rows[-1]['seconds']),
              file=sys.stderr, flush=True)
        if hit:
            break
    return dict(name=name, cls=tr['cls'], truth_pitch=tr['pitch_px'], first_place=hit,
                seconds_to_place=round(time.time() - t_all, 1), rungs=rows)


def main():
    what = sys.argv[1]
    n = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 8
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
    fn, names = (low_one, LOW_IMAGES) if what == 'low' else (full_one, FULL_IMAGES)
    runs.run_pool(fn, only or names, os.path.join(runs.RUNS, 'ladder_%s.jsonl' % what), n)


if __name__ == '__main__':
    main()
