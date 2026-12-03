"""Card 5.8, second round: the footprint rule for crops (part c of the
refusals+footprint brief).

  run      Full reads at the true seed (rf_harness; c_readable.py behind
           b.py[:S2], the reader as it stands, dpi retry kept):
             crop   the new centred crops of 25 and 35 mm at 600 and 1,200 dpi
                    (rf_material.py), floor 3;
             floor  a harness copy of the reader with place_page's floor of
                    three placed tiles lowered to one (rf_harness.load(floor=1)),
                    on the 20 mm crops at 600 and 1,200 dpi and on plain_600,
                    plain_1200, arch_p0 and arch40_p0; the same four whole pages
                    also at floor 3 on this harness for the comparison (process
                    time, tile counts, the placed tile set's SHA-256); page 2
                    (arch*_p1) into the same Receiver where page 1 does not close.
  minrun   c.py with the floor lowered in its minified text (price's form A),
           run as b.py writes it (b.py[:S2] in front, its prompt fed one scan,
           in round2/run-floor1/), on the two 20 mm crops at their true dpi:
           does the minified form read the two tiles.
  price    The floor's change through the chain's compressor, as cm2cost.py
           prices (typed/cm2_enc.py, b.py of the chain build as the primer, the
           chain's orders (0, 1, 2, 3, 4, 6)): c.py, and c.py with place_page's
           'if A(E)>=3:return E' replaced by A 'if E:return E' and by B
           'if A(E)>=1:return E'; the readable diff beside it.
  collect  footprint.json and footprint_tables.md: the crop sweep from the
           first round's runs/seed.jsonl (true seed), extras.json and
           truth.json, with the new crops and the floor runs; the geometric
           columns (cells on the image, the first-tile block's cells on the
           image, the page tiles wholly on the image) computed from truth.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/footprint.py run|minrun|price|collect [--jobs 2]

Records: build/stage3-revamp/dpi/round2/runs/fp_read.jsonl, fp_minrun.json,
fp_price.json, c_floor1_A.py, c_floor1_B.py, floor1.diff, footprint.json,
footprint_tables.md.
"""
import contextlib, hashlib, io, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rf_harness as H  # noqa: E402
R1 = H.R1

NEW_CROPS = ['cropsweep_600_25mm', 'cropsweep_600_35mm', 'cropsweep_1200_25mm', 'cropsweep_1200_35mm']
FLOOR1 = ['cropsweep_600_20mm', 'cropsweep_1200_20mm', 'plain_600', 'plain_1200', 'arch_p0', 'arch40_p0']
FLOOR3 = ['plain_600', 'plain_1200', 'arch_p0', 'arch40_p0']
READ_OUT = os.path.join(H.RUNS, 'fp_read.jsonl')
C_PY = os.path.join(R1.BOOT, 'stage3', 'c.py')
FLOOR_MIN_OLD = b'if A(E)>=3:return E'
FORMS = dict(A=b'if E:return E', B=b'if A(E)>=1:return E')
GRID0_600, TILE_600 = (148, 176), 192


def read_job(job):
    kind, name, floor = job
    tr = H.truth()
    ns = H.load(floor=floor)
    sets = []
    real = ns.Receiver.place_page

    def place_page(self, sc, lat):
        r = real(self, sc, lat)
        if r:
            ks = sorted(r)
            sets.append(dict(n=len(ks), sha256=hashlib.sha256(repr(ks).encode()).hexdigest()[:16],
                             tiles=ks if len(ks) <= 12 else None))
        return r
    ns.Receiver.place_page = place_page
    rx = ns.Receiver()
    tp = tr[name]['pitch_px']
    r = H.read(ns, rx, tr[name]['path'], 200 * tp)
    r['placed_sets'] = list(sets)
    res = dict(name=name, kind=kind, floor=floor, truth_pitch=tp, page1=r, closed_from='page 1' if r['closed'] else None)
    if not r['closed'] and name in ('arch_p0', 'arch40_p0', 'plain_1200'):
        p2 = R1.page2_of(name)
        sets.clear()
        res['page2_path'] = p2
        res['page2'] = H.read(ns, rx, p2, 200 * tp)
        res['page2']['placed_sets'] = list(sets)
        if res['page2']['closed']:
            res['closed_from'] = 'pages 1 and 2'
    if rx.vol is not None:
        res['volume_state'] = rx.vol.state()
    res['summary'] = '%s floor %d: placed %d cert %d closed %s proc %.1f wall %.1f' % (
        name, floor, r['placed'], r['certified'], res['closed_from'], r['proc_s'], r['wall_s'])
    return res


def run():
    J = [['crop', n, 3] for n in NEW_CROPS] + [['floor', n, 1] for n in FLOOR1] + [['floor', n, 3] for n in FLOOR3]
    n = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 2
    H.run_pool(read_job, J, READ_OUT, n)


def forms():
    c = open(C_PY, 'rb').read()
    assert c.count(FLOOR_MIN_OLD) == 1
    out = {}
    for k, new in FORMS.items():
        p = os.path.join(H.OUT, 'c_floor1_%s.py' % k)
        open(p, 'wb').write(c.replace(FLOOR_MIN_OLD, new))
        out[k] = p
    return c, out


def _minrun(arg):
    form, image, dpi, tag = arg
    b = json.load(open(os.path.join(R1.CHAIN, 'build.json')))
    pre = open(os.path.join(R1.CHAIN, 'b.py'), 'rb').read()[:b['s2']]
    d = os.path.join(H.OUT, 'run-floor1', tag)
    os.makedirs(d, exist_ok=True)
    os.chdir(d)
    sys.stdin = io.StringIO('%s %s\n\n' % (image, dpi))
    out = io.StringIO()
    w, p = time.time(), time.process_time()
    with contextlib.redirect_stdout(out):
        exec(compile(pre + open(form, 'rb').read(), form, 'exec'), {'__name__': '__main__'})
    return dict(form=os.path.basename(form), image=os.path.basename(image), dpi=dpi, printed=out.getvalue().splitlines(),
                wall_s=round(time.time() - w, 2), proc_s=round(time.process_time() - p, 2), files=sorted(os.listdir(d)))


def minrun():
    from multiprocessing import Pool
    _, F = forms()
    tr = H.truth()
    J = [(F['A'], tr[n]['path'], round(200 * tr[n]['pitch_px']), n) for n in ('cropsweep_600_20mm', 'cropsweep_1200_20mm')]
    with Pool(2, maxtasksperchild=1) as pool:
        R = pool.map(_minrun, J)
    for r in R:
        print(json.dumps(r)[:400])
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), runs=R), open(os.path.join(H.OUT, 'fp_minrun.json'), 'w'),
              indent=1)


def _enc(arg):
    label, data = arg
    sys.path.insert(0, os.path.join(R1.BOOT, 'typed'))
    import cm2_enc
    primer = open(os.path.join(R1.CHAIN, 'b.py'), 'rb').read()
    w, p = time.time(), time.process_time()
    n = len(cm2_enc.encode(data, primer, (0, 1, 2, 3, 4, 6)))
    return label, len(data), n, round(time.time() - w, 2), round(time.process_time() - p, 2)


def price():
    import difflib
    from multiprocessing import Pool
    c, F = forms()
    J = [('c.py', c)] + [('c.py, floor 1, form %s: %s' % (k, FORMS[k].decode()), open(F[k], 'rb').read()) for k in F]
    with Pool(2) as pool:
        R = pool.map(_enc, J)
    base = R[0]
    rows = [dict(form=l, raw=r, coded=n, delta_raw=r - base[1], delta_coded=n - base[2], wall_s=w, proc_s=p)
            for l, r, n, w, p in R]
    src = open(R1.C_READABLE).read()
    new = src.replace(H.FLOOR_OLD, '            if placed:\n')
    diff = ''.join(difflib.unified_diff(src.splitlines(1), new.splitlines(1), 'c_readable.py', 'c_readable.py (floor 1)'))
    cdiff = ''.join(difflib.unified_diff([ln for ln in c.decode().splitlines(1) if FLOOR_MIN_OLD.decode() in ln],
                                         [ln for ln in open(F['A']).read().splitlines(1) if FORMS['A'].decode() in ln],
                                         'c.py', 'c_floor1_A.py'))
    open(os.path.join(H.OUT, 'floor1.diff'), 'w').write(diff + '\n' + cdiff)
    out = dict(made=time.strftime('%Y-%m-%d %H:%M'), primer='build/sheets/stage1/upper/b.py', orders=[0, 1, 2, 3, 4, 6],
               note='hand-minified edit of c.py, not through the generator (make_c.py); an estimate as cm2cost.py',
               rows=rows, readable_diff=diff, minified_old=FLOOR_MIN_OLD.decode(),
               minified_new={k: v.decode() for k, v in FORMS.items()})
    json.dump(out, open(os.path.join(H.OUT, 'fp_price.json'), 'w'), indent=1)
    for r in rows:
        print(r)


# ------------------------------------------------------------------ collect
def tiles_wholly_on(tr):
    """Page tiles whose 64 x 64 cells lie wholly on the image (crops of the plain renders only)."""
    if not tr.get('crop') or tr.get('scale', 1.0) != 1.0 or tr.get('rotation_deg'):
        return None
    s = tr['dpi'] / 600
    y0, x0, y1, x1 = tr['crop']
    n = 0
    for ty in range(35):
        for tx in range(24):
            a, b = (GRID0_600[0] + TILE_600 * ty) * s, (GRID0_600[1] + TILE_600 * tx) * s
            if a >= y0 and b >= x0 and a + TILE_600 * s <= y1 and b + TILE_600 * s <= x1:
                n += 1
    return n


def collect():
    T = H.truth()
    seed = {}
    for ln in open(os.path.join(R1.RUNS, 'seed.jsonl')):
        r = json.loads(ln)
        if r.get('which') == 'truth' and 'page1' in r:
            seed[r['name']] = r
    extras = {r['job']: r for r in json.load(open(os.path.join(R1.OUT, 'extras.json')))}
    fp = {}
    if os.path.exists(READ_OUT):
        for ln in open(READ_OUT):
            r = json.loads(ln)
            if 'traceback' not in r:
                fp[tuple(r['_job'])] = r
    rows = []
    names = []
    for d in (600, 1200):
        names += ['cropsweep_%d_%dmm' % (d, mm) for mm in (10, 15, 20, 25, 30, 35, 40)]
        names += ['crop_%d_%s' % (d, k) for k in ('60mm_centre', '60mm_corner', '110mm_centre', '110mm_corner',
                                                  'quarter_centre', 'quarter_corner', 'half_centre', 'half_corner')]
    for n in names:
        tr = T[n]
        p = tr['pitch_px']
        h, w = tr['size_hw']
        ch, cw = h / p, w / p
        blk = min(192, ch) * min(192, cw)
        row = dict(name=n, dpi=tr['dpi'], size_px=[h, w], cells=[round(ch, 1), round(cw, 1)],
                   block_cells_on_image=int(blk), block_half=blk >= 192 * 192 / 2, tiles_wholly_on=tiles_wholly_on(tr))
        if n in seed:
            q = seed[n]['page1']
            row.update(source='runs/seed.jsonl (true seed, first round)', placed=q['placed'], certified=q['certified'],
                       wall_s=q['seconds'], proc_s=None, retry_passes=len(q.get('fallback', [])))
        elif ('crop', n, 3) in fp:
            q = fp[('crop', n, 3)]['page1']
            row.update(source='round2/runs/fp_read.jsonl', placed=q['placed'], certified=q['certified'],
                       wall_s=q['wall_s'], proc_s=q['proc_s'], retry_passes=len(q['passes']) - 1)
        x = extras.get(n)
        if x:
            L = x['lattices']
            row['extras'] = dict(lattices=len(L), address_hits=[len(l['first_tile_hits']) for l in L],
                                 walk_placed=[l.get('walk', {}).get('placed') for l in L],
                                 walk_certified=[l.get('walk', {}).get('certified') for l in L],
                                 record='extras.json')
        if 'placed' not in row:
            row['stopped_by'] = 'not run'
        elif not row['block_half']:
            row['stopped_by'] = 'first-tile floor (fewer than half of the 192-cell block on the image)'
        elif row.get('placed', 0) == 0 and (x and any(l.get('walk', {}).get('placed') for l in x['lattices'])):
            row['stopped_by'] = 'three-tile floor (the walk places %s)' % max(l.get('walk', {}).get('placed') or 0
                                                                           for l in x['lattices'])
        elif row.get('placed', 0) == 0:
            row['stopped_by'] = 'no tile placed (cause not separated)'
        elif row['placed'] < (row['tiles_wholly_on'] or 0):
            row['stopped_by'] = 'read, %d of %d whole tiles placed' % (row['placed'], row['tiles_wholly_on'])
        else:
            row['stopped_by'] = None
        f1 = fp.get(('floor', n, 1))
        if f1:
            q = f1['page1']
            row['floor1'] = dict(placed=q['placed'], certified=q['certified'], wall_s=q['wall_s'], proc_s=q['proc_s'],
                                 lattices=q['lattices'], record='round2/runs/fp_read.jsonl')
        rows.append(row)

    def brief(r):
        if not r:
            return None
        return {k: r.get(k) for k in ('placed', 'decoded', 'certified', 'held', 'needed', 'state', 'closed', 'lattices',
                                      'address_hits', 'wall_s', 'proc_s', 'placed_sets', 'payload')}
    cmp = {}
    for n in FLOOR3:
        a, b = fp.get(('floor', n, 3)), fp.get(('floor', n, 1))
        if a and b:
            same = all(brief(a[pg]) and brief(b[pg]) and
                       all(brief(a[pg])[k] == brief(b[pg])[k] for k in ('placed', 'certified', 'state', 'placed_sets'))
                       for pg in ('page1', 'page2') if pg in a or pg in b)
            cmp[n] = dict(floor3=dict(page1=brief(a['page1']), page2=brief(a.get('page2')), closed_from=a['closed_from']),
                          floor1=dict(page1=brief(b['page1']), page2=brief(b.get('page2')), closed_from=b['closed_from']),
                          same_tiles_and_outcome=same and a['closed_from'] == b['closed_from'])
    price = json.load(open(os.path.join(H.OUT, 'fp_price.json'))) if os.path.exists(os.path.join(H.OUT, 'fp_price.json')) else None
    mr = json.load(open(os.path.join(H.OUT, 'fp_minrun.json'))) if os.path.exists(os.path.join(H.OUT, 'fp_minrun.json')) else None
    out = dict(made=time.strftime('%Y-%m-%d %H:%M'), workers=2,
               note='wall times under shared load; first-round rows have no process time',
               rule=dict(first_tile='first_tile hard-reads a 192 x 192-cell block about the lattice start and gives up '
                                    'when fewer than 192*192/2 = 18,432 of its boxes are on the image',
                         three_tiles='place_page returns a lattice only when its walk places 3 tiles or more'),
               derived=derived(), crops=rows, floor1_whole_pages=cmp, floor1_price=price, floor1_minified_run=mr,
               not_run='floor 1 on the other images (only the 20 mm crops, plain_600, plain_1200, arch_p0, arch40_p0); '
                       'E1-seeded reads at floor 1')
    json.dump(out, open(os.path.join(H.OUT, 'footprint.json'), 'w'), indent=1)
    md = tables(out)
    open(os.path.join(H.OUT, 'footprint_tables.md'), 'w').write(md)
    print(md)


def derived():
    """Geometry only (an axis-aligned square crop of side s cells, the page's 64-cell tiles): the side where the
    first-tile block's half is on the image (a centred start point), and the whole tiles held at the worst and best
    offset of the crop against the tile grid, for sides 128..320 cells."""
    rows = []
    for s in range(128, 321, 8):
        per = [int((s - o / 10) // 64) for o in range(640)]
        rows.append(dict(side_cells=s, side_mm=round(s * 3 * 25.4 / 600, 2), whole_tiles_worst=min(per) ** 2,
                         whole_tiles_best=max(per) ** 2))
    return dict(block_half_side_cells=round((192 * 192 / 2) ** 0.5, 2),
                block_half_side_mm=round((192 * 192 / 2) ** 0.5 * 3 * 25.4 / 600, 2),
                cell_mm=round(3 * 25.4 / 600, 4), whole_tiles_by_side=rows)


def tables(o):
    L = ['# Card 5.8, second round: the footprint (footprint.json)', '',
         'True seed, the reader as it stands (floor 3, dpi retry kept). Cells: the image in cells (h x w). '
         'Block: cells of the 192-cell first-tile block on the image (the floor is 18,432). Whole tiles: page tiles '
         'wholly on the image (geometry). Times: wall (process where measured) in seconds.', '',
         '| image | cells | block cells | whole tiles | placed | certified | stopped by | s | floor 1: placed / cert / s |',
         '|---|---|---|---|---|---|---|---|---|']
    for r in o['crops']:
        f1 = r.get('floor1')
        t = '%s' % r.get('wall_s') + ('' if r.get('proc_s') is None else ' (%s)' % r['proc_s'])
        L.append('| %s | %s x %s | %s | %s | %s | %s | %s | %s | %s |' % (
            r['name'], r['cells'][0], r['cells'][1], r['block_cells_on_image'], r['tiles_wholly_on'], r.get('placed'),
            r.get('certified'), r['stopped_by'] or '-', t,
            '-' if not f1 else '%d / %d / %s (%s)' % (f1['placed'], f1['certified'], f1['wall_s'], f1['proc_s'])))
    L += ['', '## Floor 1 on whole pages (true seed)', '',
          '| image | floor | page 1 placed / cert | page 2 placed / cert | closed from | page 1 proc s (wall) | same tiles and outcome |',
          '|---|---|---|---|---|---|---|']
    for n, c in o['floor1_whole_pages'].items():
        for f in ('floor3', 'floor1'):
            a = c[f]
            p2 = a['page2']
            L.append('| %s | %s | %d / %d | %s | %s | %s (%s) | %s |' % (
                n, f[-1], a['page1']['placed'], a['page1']['certified'],
                '-' if not p2 else '%d / %d' % (p2['placed'], p2['certified']), a['closed_from'],
                a['page1']['proc_s'], a['page1']['wall_s'], c['same_tiles_and_outcome'] if f == 'floor1' else ''))
    d = o['derived']
    L += ['', '## Geometry (derived, footprint.json)', '',
          'Half of the 192-cell block is on the image from a centred square of %s cells (%s mm). Whole 64-cell tiles '
          'in an axis-aligned square crop, worst / best offset against the tile grid:' % (d['block_half_side_cells'],
                                                                                         d['block_half_side_mm']), '',
          '| side cells | side mm | whole tiles worst | best |', '|---|---|---|---|']
    for r in d['whole_tiles_by_side']:
        if r['side_cells'] % 16 == 0:
            L.append('| %d | %s | %d | %d |' % (r['side_cells'], r['side_mm'], r['whole_tiles_worst'], r['whole_tiles_best']))
    if o['floor1_price']:
        L += ['', '## The price (fp_price.json)', '', '| form | raw B | coded B | delta raw | delta coded |',
              '|---|---|---|---|---|']
        for r in o['floor1_price']['rows']:
            L.append('| %s | %d | %d | %+d | %+d |' % (r['form'], r['raw'], r['coded'], r['delta_raw'], r['delta_coded']))
    if o['floor1_minified_run']:
        L += ['', '## The minified form A run (fp_minrun.json)', '']
        for r in o['floor1_minified_run']['runs']:
            L.append('- %s at %s dpi: %s (%s s process, %s s wall)' % (r['image'], r['dpi'], ' / '.join(
                x.split('.pgm: ')[-1] for x in r['printed'] if 'certified' in x or 'volume' in x), r['proc_s'], r['wall_s']))
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    {'run': run, 'minrun': minrun, 'price': price, 'collect': collect}[sys.argv[1]]()
