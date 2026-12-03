"""Card 5.8 on real scans, phase B3: the collection.  Reads
build/stage3-revamp/dpi/real/runs/proto.jsonl (proto_real.py) and
build/stage3-revamp/dpi/real/volume.json (volume_real.py) and writes
build/stage3-revamp/dpi/real/proto.json: per scan the three readers' placed,
certified (at the reader's stop and over all placed tiles), placed_local,
regions, wall and process seconds; the deltas protor2 - orig and
protoguardr2 - orig; the baselines of truth.json; and the volume summary.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/collect_proto.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
READERS = ('orig', 'protor2', 'protoguardr2')
KEYS = ('tiles_placed', 'tiles_certified', 'tiles_certified_all_placed', 'placed_local', 'process_s', 'wall_s',
        'all_placed_extra_process_s', 'turn', 'page', 'n_candidates', 'n_lattices')


def main():
    rows = {}
    for ln in open(os.path.join(OUT, 'runs', 'proto.jsonl')):
        r = json.loads(ln)
        if 'error' in r:
            continue
        rows[(r['scan'], r['reader'])] = r                 # the last line of a pair wins
    scans = []
    for s in ['a_1200', 'b_1200', 'c_1200', 'a_600', 'b_600', 'c_600'] + ['d%02d_600' % i for i in range(1, 13)]:
        e = dict(scan=s)
        for rd in READERS:
            r = rows.get((s, rd))
            if r is None:
                e[rd] = None
                continue
            e[rd] = {k: r.get(k) for k in KEYS}
            e[rd]['regions_classes'] = r['regions']['classes']
            e[rd]['regions_all_placed_classes'] = r['regions_all_placed']['classes']
            e[rd]['line'] = r.get('line')
        for rd in READERS[1:]:
            if e.get('orig') and e.get(rd):
                e['delta_%s' % rd] = {k: (None if e[rd][k] is None or e['orig'][k] is None
                                          else round(e[rd][k] - e['orig'][k], 2))
                                      for k in ('tiles_placed', 'tiles_certified', 'tiles_certified_all_placed',
                                                'process_s', 'wall_s')}
        scans.append(e)
    tot = {}
    for rd in READERS:
        have = [e[rd] for e in scans if e.get(rd)]
        tot[rd] = dict(reads=len(have),
                       placed=sum(x['tiles_placed'] for x in have),
                       certified=sum(x['tiles_certified'] for x in have),
                       certified_all_placed=sum(x['tiles_certified_all_placed'] for x in have),
                       placed_local=sum(x['placed_local'] or 0 for x in have),
                       process_s=round(sum(x['process_s'] for x in have), 1),
                       wall_s=round(sum(x['wall_s'] for x in have), 1))
    vol = {}
    vp = os.path.join(OUT, 'volume.json')
    if os.path.exists(vp):
        for rd, r in json.load(open(vp)).items():
            vol[rd] = dict(done=r.get('done'), main=r.get('main'), main_exception=r.get('main_exception'),
                           main_wall_s=r.get('main_wall_s'), main_process_s=r.get('main_process_s'),
                           pages=[{k: p.get(k) for k in ('path', 'placed', 'decoded', 'certified', 'turn', 'page',
                                                         'held', 'needed', 'state', 'vol_held', 'vol_K',
                                                         'vol_closed', 'wall_s', 'process_s', 'place')}
                                  for p in r.get('pages', [])],
                           volume=r.get('volume'), d_call=r.get('d_call'), files_after=r.get('files_after'),
                           main_printed_tail=(r.get('main_printed') or [])[-6:])
    truth = json.load(open(os.path.join(OUT, 'truth.json')))
    res = dict(source=dict(proto='runs/proto.jsonl', volume='volume.json'), readers=READERS, scans=scans,
               totals=tot, volume=vol, baselines=truth.get('baselines'))
    json.dump(res, open(os.path.join(OUT, 'proto.json'), 'w'), indent=1)
    print('%-9s' % 'scan' + ''.join('| %-34s' % rd for rd in READERS))
    for e in scans:
        cells = []
        for rd in READERS:
            x = e.get(rd)
            cells.append('| -' + ' ' * 33 if not x else '| %3d %3d %3d L%-4s %6.1fs' % (
                x['tiles_placed'], x['tiles_certified'], x['tiles_certified_all_placed'],
                x['placed_local'] if x['placed_local'] is not None else '-', x['process_s']) + ' ' * 7)
        print('%-9s' % e['scan'] + ''.join(cells))
    print(json.dumps(tot, indent=1))
    for rd, v in vol.items():
        print(rd, v['main'], v['main_exception'], json.dumps(v['volume'])[:600], v['d_call'])


if __name__ == '__main__':
    main()
