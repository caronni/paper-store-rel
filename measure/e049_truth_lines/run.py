"""run.py: the measurement's steps (README, "Run it again").

    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run check
    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run variant V0 [--workers 8]
    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run v2 V0
    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run score
    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run tables [--readme]

check    the certificates against the ground truth (truth.equivalence), the snapshot's coverage,
         the inputs' sha256 and the harness check (finder.harness_check): OUT/check.json.
variant  one variant's truth mask (OUT/variants/NAME/mask.npy, [3, 52, 36] tile-planes), the lab's
         v1 detect on it (finder.detect_variant): the tiles cache tiles.npz (the per-band data) and
         lines.v1.json; then v2's detect from that cache: lines.v2.json.
v2       v2's detect alone from an existing variant's cache.
score    every variant scored against the reference (score.py): OUT/results.json.
tables   the README's tables from results.json (tables.py): OUT/tables.md; --readme writes them
         into README.md between its two markers.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import platform
import sys
import time

import numpy as np

from measure.e049_truth_lines import finder, inputs, truth

#: The tiles of the harness check: corners, the centre and tile columns 10 to 12 (r0, c0 in cells).
HARNESS_TILES: list[tuple[int, int]] = [(0, 0), (640, 640), (1600, 704), (2560, 1920), (3264, 2240),
                                        (640, 1280), (2048, 768)]


def variant_dir(name: str) -> pathlib.Path:
    return inputs.OUT / 'variants' / name


def cmd_check(args: argparse.Namespace) -> None:
    t0 = time.time()
    v1 = inputs.v1()
    gt = v1.gt_cells(str(inputs.GT))
    certs = truth.certificates()
    certified = truth.certified_mask(certs, (gt.shape[1] // truth.TILE_CELLS, gt.shape[2] // truth.TILE_CELLS))
    eq = truth.equivalence(gt, certs)
    print(f'check: {eq["tile_planes_identical"]} of {eq["tile_planes_checked"]} certified tile-planes identical '
          f'to the ground truth', flush=True)
    reference = json.loads(inputs.REFERENCE.read_text())
    harness = finder.harness_check(HARNESS_TILES, reference, certified)
    print(f'check: v1.lock_tile and lock_tile_known identical on full truth: {harness["full_truth_identical_all"]}',
          flush=True)
    sha = {name: dict(path=str(p), sha256=inputs.sha256_of(p), bytes=p.stat().st_size)
           for name, p in (('scan', inputs.SCAN), ('reference', inputs.REFERENCE), ('ground_truth', inputs.GT),
                           ('snapshot', inputs.SNAPSHOT), ('finder_v1', inputs.V1_PATH),
                           ('finder_v2', inputs.V2_PATH))}
    out = dict(equivalence=eq, coverage=truth.coverage(certified), harness=harness, inputs=sha,
               gt_shape=list(gt.shape), python=sys.version.split()[0], numpy=np.__version__,
               machine=platform.machine(), runtime_s=round(time.time() - t0, 1))
    finder.write_json(inputs.OUT / 'check.json', out)
    np.save(inputs.OUT / 'certified_mask.npy', certified)
    print(f'check: wrote {inputs.OUT / "check.json"} ({time.time() - t0:.0f} s)', flush=True)


def cmd_variant(args: argparse.Namespace) -> None:
    name = args.name
    d = variant_dir(name); d.mkdir(parents=True, exist_ok=True)
    certified = np.load(inputs.OUT / 'certified_mask.npy')
    keep = truth.variant_mask(name, certified)
    mask_path = d / 'mask.npy'
    np.save(mask_path, keep)
    reference = json.loads(inputs.REFERENCE.read_text())
    t0 = time.time()
    # V0 hands the workers the lab's own gt_cells array (no float copy), as the reference run did
    full = bool(keep.all())
    lock = str(truth.VARIANTS[name].get('lock', 'known'))
    finder.detect_variant(None if full else mask_path, d / 'tiles.npz', d / 'lines.v1.json', args.workers,
                          reference, lock)
    t1 = time.time()
    side = dict(variant=name, spec=truth.VARIANTS[name], tile_planes_with_truth=int(keep.sum()),
                per_plane={p: int(keep[k].sum()) for k, p in enumerate(truth.PLANES)},
                handed_full_gt_cells=full, lock_tile=lock, workers=args.workers, v1_detect_s=round(t1 - t0, 1))
    finder.write_json(d / 'variant.json', side)
    if not args.no_v2:
        finder.detect_v2(d / 'tiles.npz', d / 'lines.v2.json')
        side['v2_detect_s'] = round(time.time() - t1, 1)
        finder.write_json(d / 'variant.json', side)
    print(f'variant {name}: done ({time.time() - t0:.0f} s)', flush=True)


def cmd_v2(args: argparse.Namespace) -> None:
    d = variant_dir(args.name)
    t0 = time.time()
    finder.detect_v2(d / 'tiles.npz', d / 'lines.v2.json')
    side = json.loads((d / 'variant.json').read_text())
    side['v2_detect_s'] = round(time.time() - t0, 1)
    finder.write_json(d / 'variant.json', side)


def cmd_score(args: argparse.Namespace) -> None:
    from measure.e049_truth_lines import score
    score.main(args)


def cmd_tables(args: argparse.Namespace) -> None:
    from measure.e049_truth_lines import tables
    tables.main(args)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('check')
    p = sub.add_parser('variant'); p.add_argument('name', choices=sorted(truth.VARIANTS))
    p.add_argument('--workers', type=int, default=8); p.add_argument('--no-v2', action='store_true')
    p = sub.add_parser('v2'); p.add_argument('name', choices=sorted(truth.VARIANTS))
    p = sub.add_parser('score'); p.add_argument('--seed', type=int, default=20261127)
    p.add_argument('--draws', type=int, default=200)
    p.add_argument('--only', nargs='*', help='score these variants only (a trial; the record is all of them)')
    p.add_argument('--out', help='write the results here instead of OUT/results.json (a trial)')
    p = sub.add_parser('tables'); p.add_argument('--readme', action='store_true')
    args = ap.parse_args()
    {'check': cmd_check, 'variant': cmd_variant, 'v2': cmd_v2, 'score': cmd_score, 'tables': cmd_tables}[args.cmd](args)


if __name__ == '__main__':
    main()
