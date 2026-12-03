"""Card 5.8: gather the runs of proto_run.py (and diag_lock.py) into
build/stage3-revamp/dpi/proto.json and print the tables.

  cd WORKTREE && env/bin/python bootstrap/stage3/lab/dpi/proto_report.py
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import proto_run as P  # noqa: E402

DIFF = os.path.join(P.BOOT, 'stage3/lab/dpi/c_incremental.py')


def main():
    runs = {}
    for f in sorted(glob.glob(os.path.join(P.LOGS, '*__*.json'))):
        b = os.path.basename(f)[:-5]
        if b.startswith('diag__'):
            continue
        r = json.load(open(f))
        runs.setdefault(r['job'], {})[r['reader']] = r
    out = {'what': 'card 5.8: the incremental local lattice (proto, c_incremental.py) against '
                   "today's reader (orig, c_readable.py), each seeded with dpi = 200 x the true "
                   'pitch at the centre', 'jobs': {}}
    rows = []
    for job in P.JOBS:
        if job not in runs:
            continue
        jr = {}
        for reader in ('orig', 'proto', 'protor2'):
            r = runs[job].get(reader)
            if not r:
                continue
            scans = []
            for s in r['scans']:
                scans.append({k: s[k] for k in (
                    'image', 'dpi_seed', 'line', 'wall_s', 'n_candidates', 'n_lattices', 'tiles_placed',
                    'placed_local', 'tiles_decoded', 'tiles_certified', 'volume_closed', 'symbols_held',
                    'K', 'regions', 'tiles_certified_all_placed', 'regions_all_placed', 'all_placed_extra_s',
                    'certified_tiles', 'placed_tiles') if k in s}
                    | {'place_pages': s['place_pages'],
                       'lattices': [c for c in s['candidates'] if 'lat' in c]})
                rows.append((job, reader, s['image'], s['tiles_placed'], s['tiles_certified'],
                             s.get('tiles_certified_all_placed', -1), s['volume_closed'], s['wall_s'],
                             s.get('regions_all_placed', s['regions'])['classes']))
            jr[reader] = {'scans': scans, 'wall_s': r['wall_s'], 'error': r.get('error')}
        out['jobs'][job] = jr
    diags = {}
    for f in sorted(glob.glob(os.path.join(P.LOGS, 'diag__*.json'))):
        d = json.load(open(f))
        diags[d['image']] = d
    out['lock_diagnosis'] = diags
    json.dump(out, open(os.path.join(P.OUT, 'proto.json'), 'w'), indent=1)
    for row in rows:
        print('%-22s %-7s %-22s placed %4d cert %4d all %4d closed %-5s %7.1fs %s' % row)


if __name__ == '__main__':
    main()
