"""Card 5.8, second round (b): the angle limit.

Jobs, one process each, at the true seed (the truth pitch, dpi = 200 x it):
  onetile VARIANT IMAGE      harness.one_tile: the first lattice, the first
                             tile over the nine blocks, placed and decoded
  read VARIANT IMAGE REP     an instrumented read_scan (harness), the dpi
                             retry kept: the reader as it stands
  est IMAGE                  the edge estimate (pitch.edge_pitch, the first
                             round's E1, and e1min.pitch, its compact form)
                             and the survey (pitch.spectral_pitch, E2)
VARIANT is 'orig' (the angle search -10 .. 10 degrees) or 'wide' (the same
reader with track's range(-20, 21) made range(-40, 41): -20 .. 20 degrees).
The images: round 2's angle_600_+11 .. +20 (angle_material.py), and for the
process time of the wider search plain_600, plain_1200 and arch_p0 (reads
repeated, REP 0 and 1).

'extra' runs the wide search alone (one tile and the read) on the first
round's rotsweep_600_+25 and rotated_600_+30, past the 20 degrees it reaches.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/angle.py [--jobs 2] [--what onetile,read,est,cost,extra]

Records: build/stage3-revamp/dpi/round2/runs/angle.jsonl (appended, resumable).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402

ANGLES = (11, 12, 13, 14, 15, 16, 18, 20)
ROT = ['angle_600_%+d' % d for d in ANGLES]
COST = ['plain_600', 'plain_1200', 'arch_p0']
EXTRA = ['rotsweep_600_+25', 'rotated_600_+30']     # the first round's, 25 and 30 degrees


def job(j):
    kind = j[0]
    T = H.truth()
    if kind == 'est':
        import numpy as np
        import pitch as P
        import e1min as E1MIN
        name = j[1]
        tr = T[name]
        raw = open(tr['path'], 'rb').read()
        W, Hh, maxv, off = P.header(raw)
        out = dict(image=name, truth_pitch=tr['pitch_px'], rotation_deg=tr.get('rotation_deg'))
        k = H.Clock()
        e = P.edge_pitch(raw, off, W, Hh, 1)
        w, c = k.lap()
        out['E1'] = dict(pitch=e['pitch'], wall=w, cpu=c)
        k = H.Clock()
        p = E1MIN.pitch(raw, off, W, Hh, 1)
        w, c = k.lap()
        out['E1min'] = dict(pitch=p, wall=w, cpu=c)
        img = np.frombuffer(raw, np.uint8, W * Hh, off).reshape(Hh, W)
        k = H.Clock()
        e = P.spectral_pitch(img)
        w, c = k.lap()
        out['E2'] = dict(pitch=e['pitch'], rotation=e.get('rotation'), wall=w, cpu=c)
        for key in ('E1', 'E1min', 'E2'):
            q = out[key]['pitch']
            out[key]['err_pct'] = None if q is None else round(100 * (q / tr['pitch_px'] - 1), 4)
            out[key]['within4'] = q is not None and abs(q / tr['pitch_px'] - 1) <= 0.04
        out['_brief'] = 'E1 %s E2 %s' % (out['E1']['err_pct'], out['E2']['err_pct'])
        return out
    variant, name = j[1], j[2]
    tr = T[name]
    k = H.Clock()
    m = H.variant(variant)
    if kind == 'onetile':
        row = H.one_tile(m, tr['path'], tr['pitch_px'])
        row.update(image=name, variant=variant, rotation_deg=tr.get('rotation_deg'))
        row['job_wall'], row['job_cpu'] = k.lap()
        row['_brief'] = 'lattice %s certified %s angle %s cpu %.1f' % (
            row['lattice'], row['certified'], row.get('angle_deg'), row['cpu'])
        return row
    rec, rx = H.read_instrumented(m, tr['path'], tr['pitch_px'])
    rec.update(image=name, variant=variant, rep=j[3], rotation_deg=tr.get('rotation_deg'))
    rec['job_wall'], rec['job_cpu'] = k.lap()
    rec['_brief'] = 'cpu %.1f, %d lattices, placed %d, certified %d%s' % (
        rec['cpu'], rec['counts']['lattices'], rec['placed'], rec['certified'], ', closed' if rec['closed'] else '')
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--what', default='est,onetile,read,cost')
    a = ap.parse_args()
    w = a.what.split(',')
    jobs = []
    if 'est' in w:
        jobs += [['est', n] for n in ROT]
    if 'onetile' in w:
        jobs += [['onetile', v, n] for n in ROT for v in ('orig', 'wide')]
    if 'cost' in w:
        jobs += [['read', v, n, r] for r in (0, 1) for n in COST for v in ('orig', 'wide')]
    if 'read' in w:
        jobs += [['read', v, n, 0] for n in ROT for v in ('wide', 'orig')]
    if 'extra' in w:      # past 20 degrees, the wide search only, on the first round's material
        jobs += [['onetile', 'wide', n] for n in EXTRA] + [['read', 'wide', n, 0] for n in EXTRA]
    t = time.time()
    H.run_pool(job, jobs, os.path.join(H.RUNS, 'angle.jsonl'), a.jobs)
    print('wall %.1f s' % (time.time() - t), flush=True)


if __name__ == '__main__':
    main()
