"""Card 5.8, second round, the incremental local lattice: collects the runs of
proto2_run.py (round2/logs/ll2/<reader>__<job>.json), the prices of
proto2_price.py (round2/proto2_price.json) and the area_400 diagnosis of
area400.py (round2/area400.json) into round2/proto2.json and the tables
round2/proto2_tables.md.  Reads only; runs nothing.  The first round's counts
(proto.json) are set beside the second round's for the readers both ran.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/proto2_collect.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proto2_run as Q  # noqa: E402

R2, LOGS2, OUT = Q.R2, Q.LOGS2, Q.P.OUT
NAMES = {'orig': 'original (c_readable.py)', 'proto': 'local, radius 3', 'protor2': 'local, radius 2',
         'protoguard': 'guard, radius 3', 'protoguardr2': 'guard, radius 2'}


def rec(reader, job):
    p = os.path.join(LOGS2, '%s__%s.json' % (reader, job))
    return json.load(open(p)) if os.path.exists(p) else None


def scan_row(s):
    return dict(image=s['image'], placed=s['tiles_placed'], placed_local=s['placed_local'],
                certified_close=s['tiles_certified'], certified_all_placed=s['tiles_certified_all_placed'],
                closed=s['volume_closed'], symbols_held=s['symbols_held'], K=s['K'],
                n_lattices=s['n_lattices'], n_candidates=s['n_candidates'],
                regions_all_placed=s['regions_all_placed']['classes'],
                process_s_read=s.get('process_s_read'), process_s_all_placed_extra=s.get('process_s_all_placed_extra'),
                wall_s_read=s['wall_s'], wall_s_all_placed_extra=s['all_placed_extra_s'],
                payload_sha256=s.get('payload_sha256'), line=s['line'])


def main():
    first = json.load(open(os.path.join(OUT, 'proto.json')))['jobs']
    out = {'what': 'card 5.8, second round: the incremental local lattice, radius 3 and 2, with and without '
                   'the guard, against today\'s reader; page 2 for the warps; the area_400 diagnosis',
           'part_b': {}, 'part_d': {}, 'check_a': None}
    md = []
    # ---- part (b)
    md.append('## (b) The four variants against the original, page 1, true seed\n')
    md.append('Certified "at close" = what the reader decoded before the volume closed; "all placed" = every '
              'placed tile decoded (proto_run.py\'s measure). Local = tiles placed from a local lattice '
              '(for the guard: where the local placement scored strictly higher). Process = '
              'time.process_time() of the whole run in its worker (read_scan + the all-placed pass + loading); '
              'wall = the run\'s wall time on the shared machine. First round = proto.json\'s counts '
              '(placed / all placed) for the same reader and job.\n')
    md.append('| job | reader | placed | local | cert. at close | cert. all placed | closed | process s | wall s | first round |')
    md.append('|---|---|---|---|---|---|---|---|---|---|')
    for job in Q.PART_B:
        out['part_b'][job] = {}
        for r in Q.READERS_B:
            x = rec(r, job)
            if x is None:
                md.append('| %s | %s | not run |  |  |  |  |  |  |  |' % (job, NAMES[r]))
                continue
            rows = [scan_row(s) for s in x['scans']]
            fr = first.get(job if job != 'arch_p0' else 'arch_p0+p1', {}).get(r)
            frs = None
            if fr:
                f = fr['scans'][0]
                frs = '%d / %d' % (f['tiles_placed'], f['tiles_certified_all_placed'])
            out['part_b'][job][r] = dict(scans=rows, process_s=x.get('process_s'), wall_s=x.get('wall_s_task'),
                                         error=x.get('error'), first_round_placed_all_placed=frs)
            s = rows[0]
            md.append('| %s | %s | %d | %s | %d | %d | %s | %.0f | %.0f | %s |' % (
                job, NAMES[r], s['placed'], '' if s['placed_local'] is None else s['placed_local'],
                s['certified_close'], s['certified_all_placed'], 'yes' if s['closed'] else 'no',
                x.get('process_s') or 0, x.get('wall_s_task') or 0, frs or '') + (' ERROR' if x.get('error') else ''))
    # ---- part (a)'s check
    x = rec('proto', 'warpn_1200_a2_n8')
    if x and 'check_a' in x:
        out['check_a'] = x['check_a']
        md.append('\n## (a) Which lattice decode_tile samples with (proto, warpn_1200_a2_n8)\n')
        md.append('| tiles placed by | decoded | every tile_llrs call used dd[2] | every call used the global lattice '
                  '| certified | same result as c_readable.py\'s decode_tile with the global lattice |')
        md.append('|---|---|---|---|---|---|')
        for k, v in x['check_a']['rows'].items():
            md.append('| %s lattice | %d | %d | %d | %d | %s |' % (k, v['decoded'], v['sampled_own'], v['sampled_global'],
                                                                v['certified'], v['agree_with_c_readable'] if k == 'global' else 'n/a'))
    # ---- part (d)
    md.append('\n## (d) Page 2 distorted alike: does a second page close the volume\n')
    md.append('| job | reader | page | placed | local | cert. at close | cert. all placed | symbols held / K | closed | process s (read) | wall s (read) |')
    md.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for job in Q.PART_D:
        out['part_d'][job] = {}
        for r in Q.READERS_D:
            x = rec(r, job)
            if x is None:
                md.append('| %s | %s | not run |  |  |  |  |  |  |  |  |' % (job, NAMES[r]))
                continue
            rows = [scan_row(s) for s in x['scans']]
            out['part_d'][job][r] = dict(scans=rows, process_s=x.get('process_s'), wall_s=x.get('wall_s_task'),
                                         error=x.get('error'))
            for k, s in enumerate(rows):
                md.append('| %s | %s | %d | %d | %s | %d | %d | %s / %s | %s | %.0f | %.0f |' % (
                    job, NAMES[r], k + 1, s['placed'], '' if s['placed_local'] is None else s['placed_local'],
                    s['certified_close'], s['certified_all_placed'], s['symbols_held'], s['K'],
                    'yes' if s['closed'] else 'no', s['process_s_read'] or 0, s['wall_s_read']))
    # ---- part (c)
    pp = os.path.join(R2, 'proto2_price.json')
    if os.path.exists(pp):
        pr = json.load(open(pp))
        out['part_c'] = pr
        md.append('\n## (c) Prices, cm2 with b.py as primer, orders (0, 1, 2, 3, 4, 6), hand-minified diff on c.py\n')
        md.append('| form | chars | chars added | coded bytes | coded added | share of the 1,915-byte spare |')
        md.append('|---|---|---|---|---|---|')
        for r in pr['rows']:
            md.append('| %s | %d | %d | %d | %d | %.1f %% |' % (r['form'], r['chars'], r['chars_delta'], r['cm2_bytes'],
                                                             r['delta'], 100 * r['delta'] / 1915))
        reads = []                       # min_run.py: each minified form read as a program
        rd = os.path.join(R2, 'll2_price')
        for t in sorted(os.listdir(rd)):
            f = os.path.join(rd, t, 'out.txt')
            if t.startswith('run-') and os.path.exists(f):
                txt = open(f).read()
                reads.append(dict(tag=t[4:], closed='volume complete' in txt,
                                  sha256_record='3f96e5811d9d2dcd08777ee845aad363a8d221cb3d827e71e24b287a1a3738bd' in txt,
                                  line=next((l for l in txt.splitlines() if 'tiles placed' in l and 'turn' in l), None),
                                  times=txt.strip().splitlines()[-1]))
        out['part_c_reads'] = reads
        md.append('')
        md.append('Each minified form run as a program (min_run.py) on persp_600_k8 at 588 dpi:')
        for r in reads:
            md.append('- %s: volume closed %s, payload SHA-256 the record\'s %s; %s' % (r['tag'], r['closed'], r['sha256_record'], r['times']))
    # ---- part (e)
    ap = os.path.join(R2, 'area400.json')
    if os.path.exists(ap):
        A = json.load(open(ap))
        out['part_e'] = {r['image']: dict(summary=r['summary'], wall_s=r['wall_s'], process_s=r['process_s'],
                                          probe=r['first_lattice_probe']) for r in A['images']}
        md.append('\n## (e) area_400 against two pages that read, true seed\n')
        md.append('| image | candidates | accepted | first-tile hits | tiles placed | fewest address errors, first lattice, centre block |')
        md.append('|---|---|---|---|---|---|')
        for r in A['images']:
            acc = [c for c in r['cands'] if 'geom' in c]
            fe = None
            if acc and acc[0]['first_tile']:
                fe = min((q['fewest_errors'] for q in acc[0]['first_tile'][0].get('turns', [])
                          if q['fewest_errors'] is not None), default=None)
            sm = r['summary']
            md.append('| %s | %d | %d | %d | %s | %s |' % (r['image'], sm['candidates'], sm['accepted'],
                                                         sm['first_tile_hits'], sm['placed'][:3], fe))
        pb = A.get('probe')
        if pb:
            md.append('')
            md.append('Probe (area400_probe.py), centre of the page, true pitch: track\'s coarse search, best/worst '
                      'phase-variance ratio (gate 1.2), by box aperture:')
            md.append('')
            md.append('| image | aperture 1 px | aperture 2 px (today) | aperture 3 px |')
            md.append('|---|---|---|---|')
            for n, rows in pb['phase'].items():
                md.append('| %s | %s |' % (n, ' | '.join('%.3f at %g deg' % (q['coarse_best_ratio'], q['coarse_best_angle_deg'])
                                                       for q in rows)))
            ft = pb['first_tile_on_area_400']
            for ap in (1, 2):
                e = [q['fewest_errors'] for q in ft if q['ap'] == ap]
                md.append('- first_tile on area_400 at plain_400\'s lattice, aperture %d, 16 quarter-cell offsets: '
                          'fewest address errors %s' % (ap, e))
            ra = pb['read_ap1']
            md.append('- read_scan of area_400 with the aperture floor at 1 pixel: %s; closed %s, %.1f s process' % (
                ra['line'].split(': ', 1)[1], ra['closed'], ra['process_s']))
            out['part_e_probe'] = pb
    json.dump(out, open(os.path.join(R2, 'proto2.json'), 'w'), indent=1)
    open(os.path.join(R2, 'proto2_tables.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
