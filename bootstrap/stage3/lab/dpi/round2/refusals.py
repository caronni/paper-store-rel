"""Card 5.8, second round: the refusal cases (part b of the refusals+footprint brief).

  est      On each refusal image (blank, blank with noise, text, photograph;
           rf_material.py), the edge estimate as estimates.py runs it
           (pitch.edge_pitch, 'E1'), the hand-minified one (e1mini.P, 'E1mini')
           and the survey in numpy (pitch.spectral_pitch, 'E2'), with wall and
           process time.
  read     The reader (c_readable.py behind b.py[:S2], rf_harness) seeded with
           E1's pitch (200 x pitch dpi; where E1 gives none, with the main
           loop's default of 1,200 dpi, flagged), once as it stands (the dpi
           retry at 600, 1,200, 2,400) and once with the retry removed:
           placed, certified, lattices tried, tracks, first-tile blocks and
           address matches, wall and process time to give up, per dpi pass.
           The damaged pages (70 % and 90 % of the tiles white) at the true
           seed as the reader stands, and page 2 (base/r1200_p2.pgm) into the
           same Receiver when page 1 does not close.  The doubled and halved
           seeds (2 x and 0.5 x the truth) on plain_600 and plain_1200, with
           and without the retry, and the true seed once (with the retry) on
           the same harness, for the process time.
  collect  refusals.json: the above, the first round's true-seed reads of
           plain_600 and plain_1200 (runs/seed.jsonl), and the first round's
           ladder (runs/ladder.jsonl) at the rungs nearest 2 x and 0.5 x the
           truth on plain_600 and plain_1200.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/refusals.py est|read|collect [--jobs 2] [--only kind]

Records: build/stage3-revamp/dpi/round2/runs/rf_est.jsonl, rf_read.jsonl,
and round2/refusals.json.
"""
import json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rf_harness as H  # noqa: E402
R1 = H.R1

REFUSAL = ['blank_600', 'blank_1200', 'blanknoise_600', 'blanknoise_1200', 'text_600', 'text_1200', 'photo_1200']
DAMAGE = ['damage70_1200', 'damage90_1200']
SEEDS = ['plain_600', 'plain_1200']
EST_OUT = os.path.join(H.RUNS, 'rf_est.jsonl')
READ_OUT = os.path.join(H.RUNS, 'rf_read.jsonl')


def est_one(job):
    _, name = job
    import pitch as P
    import e1mini
    import numpy as np
    tr = H.truth()[name]
    raw = open(tr['path'], 'rb').read()
    W, Hh, maxv, off = P.header(raw)
    bpp = 2 if maxv > 255 else 1
    out = dict(name=name, cls=tr['cls'], truth_pitch=tr['pitch_px'], size_hw=[Hh, W])
    for key, fn in (('E1', lambda: P.edge_pitch(raw, off, W, Hh, bpp)),
                    ('E1mini', lambda: dict(pitch=e1mini.P(raw, off, W, Hh, bpp)))):
        w, p = time.time(), time.process_time()
        e = fn()
        out[key] = dict(pitch=e['pitch'], wall_s=round(time.time() - w, 4), proc_s=round(time.process_time() - p, 4))
    img = np.frombuffer(raw, np.uint8, W * Hh * bpp, off)
    img = (img[::2] if bpp == 2 else img).reshape(Hh, W)
    w, p = time.time(), time.process_time()
    e = P.spectral_pitch(img)
    out['E2'] = dict(pitch=e['pitch'], rotation=e.get('rotation'), strong=e.get('strong'),
                     fallback=e.get('fallback'), contrast=e.get('contrast'),
                     wall_s=round(time.time() - w, 4), proc_s=round(time.process_time() - p, 4))
    out['summary'] = 'E1 %s E1mini %s E2 %s' % (out['E1']['pitch'], out['E1mini']['pitch'], out['E2']['pitch'])
    return out


def estimates():
    E = {}
    if os.path.exists(EST_OUT):
        for ln in open(EST_OUT):
            r = json.loads(ln)
            if 'traceback' not in r:
                E[r['name']] = r
    return E


def read_one(job):
    kind = job[0]
    tr = H.truth()
    if kind == 'refusal':
        _, name, mode = job
        e1 = estimates()[name]['E1']['pitch']
        dpi, seed_from = (200 * e1, 'E1') if e1 else (1200, 'default 1200 dpi (E1 gave no estimate)')
        ns = H.load(retry=(mode == 'retry'))
        rx = ns.Receiver()
        r = H.read(ns, rx, tr[name]['path'], dpi)
        res = dict(name=name, kind=kind, mode=mode, seed_from=seed_from, page1=r)
        res['summary'] = '%s %s: placed %d cert %d lattices %d tracks %d hits %d proc %.1f wall %.1f' % (
            name, mode, r['placed'], r['certified'], r['lattices'], r['tracks'], r['address_hits'], r['proc_s'],
            r['wall_s'])
        return res
    if kind == 'damage':
        _, name = job
        ns = H.load()
        rx = ns.Receiver()
        r = H.read(ns, rx, tr[name]['path'], 200 * tr[name]['pitch_px'])
        res = dict(name=name, kind=kind, mode='retry', seed_from='truth', page1=r, closed_from=None)
        if r['closed']:
            res['closed_from'] = 'page 1'
        else:
            p2 = os.path.join(R1.OUT, 'base', 'r1200_p2.pgm')
            res['page2_path'] = p2
            res['page2'] = H.read(ns, rx, p2, 1200)
            if res['page2']['closed']:
                res['closed_from'] = 'pages 1 and 2'
        if rx.vol is not None:
            res['volume_state'] = rx.vol.state()
        res['summary'] = '%s: p1 placed %d cert %d; closed %s' % (name, r['placed'], r['certified'],
                                                                   res['closed_from'])
        return res
    if kind == 'seed':
        _, name, factor, mode = job
        tp = tr[name]['pitch_px']
        ns = H.load(retry=(mode == 'retry'))
        rx = ns.Receiver()
        r = H.read(ns, rx, tr[name]['path'], 200 * tp * factor)
        res = dict(name=name, kind=kind, mode=mode, factor=factor, truth_pitch=tp, page1=r)
        res['summary'] = '%s x%g %s: placed %d cert %d closed %s lattices %d proc %.1f wall %.1f' % (
            name, factor, mode, r['placed'], r['certified'], r['closed'], r['lattices'], r['proc_s'], r['wall_s'])
        return res
    raise ValueError(job)


def read_jobs():
    J = [['refusal', n, m] for n in REFUSAL for m in ('noretry', 'retry')]
    J += [['damage', n] for n in DAMAGE]
    J += [['seed', n, f, m] for n in SEEDS for f in (2.0, 0.5) for m in ('noretry', 'retry')]
    J += [['seed', n, 1.0, 'retry'] for n in SEEDS]
    return J


def nearest_rung(p):
    return min(range(len(R1.RUNGS)), key=lambda k: abs(math.log(R1.RUNGS[k] / p)))


def collect():
    E = estimates()
    rd = {}
    for ln in open(READ_OUT):
        r = json.loads(ln)
        if 'traceback' not in r:
            rd[json.dumps(r['_job'])] = r
    seed1 = {}
    for ln in open(os.path.join(R1.RUNS, 'seed.jsonl')):
        r = json.loads(ln)
        if r.get('name') in SEEDS and r.get('which') == 'truth':
            p = r['page1']
            seed1[r['name']] = dict(seconds_wall=p['seconds'], placed=p['placed'], certified=p['certified'],
                                    state=p.get('state'), closed_from=r.get('closed_from'),
                                    record='build/stage3-revamp/dpi/runs/seed.jsonl')
    ladder = {}
    for ln in open(os.path.join(R1.RUNS, 'ladder.jsonl')):
        r = json.loads(ln)
        if r.get('name') in SEEDS:
            tp = r['truth_pitch']
            rows = {}
            for f in (2.0, 0.5):
                want = tp * f
                near = sorted(range(len(R1.RUNGS)), key=lambda k: abs(math.log(R1.RUNGS[k] / want)))[:2]
                rows['x%g' % f] = [dict(rung=k, trial_pitch=round(R1.RUNGS[k], 4), lattice=r['rungs'][k]['lattice'],
                                        lattice_pitch=r['rungs'][k].get('pitch'),
                                        address_match=r['rungs'][k].get('tile_found', False),
                                        certified=r['rungs'][k]['certified'], seconds=r['rungs'][k]['t_total'])
                                   for k in sorted(near)]
            ladder[r['name']] = dict(truth_pitch=tp, cert_rungs=r['cert_rungs'], nearest_truth_rung=r['nearest_rung'],
                                     **rows, any_false_certified=any(
                                         x['certified'] and abs(x['pitch'] / tp - 1) > 0.04 for x in r['rungs']
                                         if x.get('pitch')),
                                     record='build/stage3-revamp/dpi/runs/ladder.jsonl')

    def brief(r):
        if r is None:
            return None
        keep = ('seed_dpi', 'seed_pitch', 'variant', 'outcome', 'placed', 'decoded', 'certified', 'held', 'needed',
                'state', 'closed', 'payload', 'lattices', 'tracks', 'blocks', 'address_hits', 'decode_calls',
                'decode_certified', 'wall_s', 'proc_s', 'line', 'error')
        o = {k: r[k] for k in keep if k in r}
        o['passes'] = [{k: p[k] for k in ('dpi', 'tracks', 'lattices', 'blocks', 'hits', 'placed_max',
                                          'lattices_placing', 'wall_s', 'proc_s') if k in p} for p in r['passes']]
        hl = [h for p in r['passes'] for h in p.get('hit_list', [])]
        if hl:
            o['address_hit_list'] = hl
        return o

    out = dict(made=time.strftime('%Y-%m-%d %H:%M'), workers=2,
               note='wall times under shared load (four other builders); compare proc_s',
               records=dict(est='round2/runs/rf_est.jsonl', read='round2/runs/rf_read.jsonl'),
               estimates={}, refusal={}, damage={}, seeds={}, first_round_true_seed=seed1, ladder=ladder)
    for n in REFUSAL:
        e = E.get(n)
        if e:
            out['estimates'][n] = {k: e[k] for k in ('cls', 'size_hw', 'E1', 'E1mini', 'E2')}
        row = {}
        for m in ('retry', 'noretry'):
            r = rd.get(json.dumps(['refusal', n, m]))
            if r:
                row[m] = dict(seed_from=r['seed_from'], **brief(r['page1']))
        if 'retry' in row and 'noretry' in row:
            a, b = row['retry']['passes'][0], row['noretry']['passes'][0]
            row['first_pass_same'] = all(a[k] == b[k] for k in ('tracks', 'lattices', 'blocks', 'hits', 'placed_max'))
        row['certified_any'] = any(row[m]['certified'] or row[m]['decode_certified'] for m in ('retry', 'noretry')
                                   if m in row)
        out['refusal'][n] = row
    for n in DAMAGE:
        r = rd.get(json.dumps(['damage', n]))
        if r:
            out['damage'][n] = dict(truth=dict(whited_tiles_n=H.truth()[n]['whited_tiles_n'],
                                               kept_tiles_n=H.truth()[n]['kept_tiles_n']),
                                    page1=brief(r['page1']), page2=brief(r.get('page2')),
                                    closed_from=r['closed_from'], volume_state=r.get('volume_state'))
    for n in SEEDS:
        row = {}
        for f in (1.0, 2.0, 0.5):
            for m in ('retry', 'noretry'):
                r = rd.get(json.dumps(['seed', n, f, m]))
                if r:
                    row['x%g_%s' % (f, m)] = brief(r['page1'])
        out['seeds'][n] = row
    json.dump(out, open(os.path.join(H.OUT, 'refusals.json'), 'w'), indent=1)
    print('wrote', os.path.join(H.OUT, 'refusals.json'))


def main():
    a = sys.argv
    n = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
    if a[1] == 'est':
        H.run_pool(est_one, [['est', x] for x in REFUSAL], EST_OUT, n)
    elif a[1] == 'read':
        J = read_jobs()
        if '--only' in a:
            J = [j for j in J if j[0] in a[a.index('--only') + 1].split(',')]
        if '--names' in a:
            J = [j for j in J if j[1] in a[a.index('--names') + 1].split(',')]
        H.run_pool(read_one, J, READ_OUT, n)
    elif a[1] == 'collect':
        collect()


if __name__ == '__main__':
    main()
