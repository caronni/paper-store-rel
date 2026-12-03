"""Card 5.8, second round (a): where the time goes when the reader fails.

One instrumented read_scan per job (harness.instrument: per dpi pass, per
lattice candidate the coarse angle search and the ring walk, per lattice the
nine first-tile blocks with their pad and address matches and the placement,
per tile the decode), seeded with the true pitch, with the reader as it
stands (variant 'orig', dpi retry kept) or a variant (harness.variant:
'N3', 'D24', 'N3D24', 'wide', joined by '+').  One process per job.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/anatomy.py \
      --variant orig --images rotated_1200_+15,persp_1200_k24,plain_300,plain_1200 \
      [--jobs 2] [--out anatomy_orig.jsonl]

Records: build/stage3-revamp/dpi/round2/runs/<out> (one JSON line per image,
appended, resumable).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402


def job(j):
    variant, name = j
    T = H.truth()[name]
    k = H.Clock()
    m = H.variant(variant)
    rec, rx = H.read_instrumented(m, T['path'], T['pitch_px'])
    rec.update(image=name, cls=T['cls'], variant=variant, truth_pitch=T['pitch_px'])
    rec['job_wall'], rec['job_cpu'] = k.lap()
    rec['_brief'] = '%s %s: %.0f s cpu, %d lattices, placed %d, certified %d%s' % (
        variant, name, rec['cpu'], rec['counts']['lattices'], rec['placed'], rec['certified'],
        ', closed' if rec['closed'] else '')
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='orig')
    ap.add_argument('--images', required=True)
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    out = os.path.join(H.RUNS, a.out or 'anatomy_%s.jsonl' % a.variant)
    jobs = [[v, n] for v in a.variant.split(',') for n in a.images.split(',') if n]
    t = time.time()
    H.run_pool(job, jobs, out, a.jobs)
    print('wall %.1f s' % (time.time() - t), flush=True)


if __name__ == '__main__':
    main()
