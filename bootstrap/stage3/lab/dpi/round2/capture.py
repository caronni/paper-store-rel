"""Card 5.8, second round, capture-map: the capture range of the lock from a
seed, and the acquisition metrics.

The one-tile measure is the first round's (runs.ladder_one at one rung):
find_lattice to its first lattice from the trial pitch, then first_tile over
place_page's nine blocks in order, then place and decode_tile on the tile it
found; certified or not; the lattice's pitch error against truth.json; wall
and process time (time.process_time() in the worker) to the lattice, to the
first tile and to the certificate.  The full read is runs.read_one (the
reader's read_scan on page 1, dpi = 200 x the seed pitch, the dpi retry as
the reader has it), with Scan.first_tile and Scan.place wrapped on a fresh
namespace to time the first address match and the first placed tile.

Parts (job = [part, image, e in percent or a label]):
  a  seed error: plain_600, plain_1200, plain_2400, arch_p0, persp_1200_k2,
     scaled_600_1.03, rotated_1200_+10; seed = truth x (1 + e), e = -12..12 %
     in 1 % steps and +-3.5, 4.5, 5.5, 6.5 %; the one-tile measure.
  b  yield: plain_600 and arch_p0, the full read at e = 0, +-2, +-4, +-5, +-6 %.
  c  fractional translation: 110 mm squares of base/r1200.pgm about the centre
     (material.crop_box), the top-left corner moved by 0..5 px in both axes;
     the one-tile measure at e = 0, +4, -4 %.
  d  ladder midpoints: the 89 brief images, seed = the geometric mean of the
     two rungs 2.5 x 1.08^k that bracket the truth (k extended below 0 as
     ladder_low did); plain_500 sits on rung 0, so its lower midpoint is run
     too as part d2.

Run from the worktree root (records under build/stage3-revamp/dpi/round2/):
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/capture.py material
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/capture.py run --jobs 4 [--parts a,b,c,d]
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/capture.py collect
run appends one JSON line per job to capture.jsonl (resumable); collect
writes capture.json (one row per run) and capture_tables.md.
"""
import argparse, json, math, os, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import runs                                    # noqa: E402  (the first round's harness)

OUT = os.path.join(runs.OUT, 'round2')
MAT = os.path.join(OUT, 'material')
JSONL = os.path.join(OUT, 'capture.jsonl')
A_IMAGES = ['plain_600', 'plain_1200', 'plain_2400', 'arch_p0', 'persp_1200_k2', 'scaled_600_1.03',
            'rotated_1200_+10']
E_A = sorted(set([float(e) for e in range(-12, 13)] + [s * e for s in (1, -1) for e in (3.5, 4.5, 5.5, 6.5)]))
B_IMAGES = ['plain_600', 'arch_p0']
E_B = [0.0, 2.0, -2.0, 4.0, -4.0, 5.0, -5.0, 6.0, -6.0]
C_OFFS = range(6)
E_C = [0.0, 4.0, -4.0]
BRIEF = ('plain', 'scaled', 'rotated', 'cropped', 'blurred/noisy', 'perspective', 'warp', 'simulated scans')


def crop_name(d):
    return 'crop110_1200_o%d' % d


def crop_path(d):
    return os.path.join(MAT, crop_name(d) + '.pgm')


def make_material():
    import numpy as np
    import material as M
    p = M.base_path(1200)
    W, H, off = M.pgm_header(p)
    y0, x0, y1, x1 = M.crop_box(W, H, '110mm', 'centre', 1200)
    m = np.memmap(p, np.uint8, 'r', off, (H, W))
    rows = []
    for d in C_OFFS:
        box = (y0 + d, x0 + d, y1 + d, x1 + d)
        a = np.ascontiguousarray(m[box[0]:box[2], box[1]:box[3]])
        q = crop_path(d)
        with open(q + '.tmp', 'wb') as f:
            f.write(b'P5\n%d %d\n255\n' % (a.shape[1], a.shape[0]))
            f.write(a.tobytes())
        os.replace(q + '.tmp', q)
        rows.append(dict(name=crop_name(d), path=q, offset_px=d, crop=list(box), size_hw=list(a.shape),
                         pitch_px=6.0, source='base/r1200.pgm (gs, page 1, 1200 dpi)'))
    ref = runs.truth()['crop_1200_110mm_centre']['path']
    same = open(ref, 'rb').read() == open(crop_path(0), 'rb').read()
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), offset0_equals_crop_1200_110mm_centre=same,
                   images=rows), open(os.path.join(OUT, 'crops.json'), 'w'), indent=1)
    print('crops made; offset 0 equals crop_1200_110mm_centre:', same)


def midpoint(t):
    k = math.floor(math.log(t / 2.5) / math.log(1.08) + 1e-12)
    lo, hi = 2.5 * 1.08 ** k, 2.5 * 1.08 ** (k + 1)
    return k, lo, hi, math.sqrt(lo * hi)


# ------------------------------------------------------------------ measures
def clock(w0, c0):
    return round(time.time() - w0, 3), round(time.process_time() - c0, 3)


def one_tile(path, tp, seed):
    ns = runs.load_ns()
    w0, c0 = time.time(), time.process_time()
    sc = ns.Scan(path, 200 * seed)
    row = dict(t_load=clock(w0, c0))
    calls = []
    real_track = sc.track

    def track(cy, cx, p):
        r = real_track(cy, cx, p)
        calls.append(r is not None)
        return r
    sc.track = track
    sc.pitch = seed
    w0, c0 = time.time(), time.process_time()
    lat = None
    for lat in sc.find_lattice():
        break
    row.update(lattice=lat is not None, tracks=len(calls), t_lattice=clock(w0, c0))
    row['certified'] = False
    if lat is not None:
        idx = len(calls) - 1
        g = runs.lat_geom(lat)
        row.update(start=runs.STARTS[idx // 3], factor=runs.FACTORS[idx % 3],
                   lat_pitch=round(g['pitch'], 5), step_i=round(g['step_i'], 5), step_j=round(g['step_j'], 5),
                   angle_deg=round(g['angle_deg'], 4), skew_deg=round(g['skew_deg'], 4),
                   pitch_err_pct=round(100 * (g['pitch'] / tp - 1), 3))
        hit, bi = None, None
        for bi, (ci, cj) in enumerate(runs.BLOCKS):
            hit = sc.first_tile(lat, ci, cj)
            if hit:
                break
        row['t_first_tile'] = clock(w0, c0)          # cumulative: lattice + the address search
        row['tile_found'] = hit is not None
        if hit:
            err, rot, ai, aj, counter = hit
            row.update(block=bi, word_err=err, rot=rot, counter=counter)
            sc.rot, sc.anchor = rot, (ai, aj)
            page, local = divmod(counter, ns.TILES_PER_PAGE)
            sc.t0 = divmod(local, ns.TILES_X)
            rx = ns.Receiver()
            rx.page = page
            dd = sc.place(lat, sc.t0, (0, 0), ns.printed_word(counter))
            r = dd is not None and rx.decode_tile(sc, lat, sc.t0, dd, counter)
            row['tile_placed'] = dd is not None
            row['certified'] = bool(r)
    row['t_total'] = clock(w0, c0)
    return row


def full_read(path, seed):
    ns = runs.load_ns()                         # fresh: the class wrappers below stay in this job
    marks, T0 = {}, {}

    def wrap(meth):
        real = getattr(ns.Scan, meth)

        def w(self, *a):
            r = real(self, *a)
            if r is not None and meth not in marks:
                marks[meth] = clock(T0['w'], T0['c'])
            return r
        setattr(ns.Scan, meth, w)
    wrap('first_tile')
    wrap('place')
    rx = ns.Receiver()
    T0['w'], T0['c'] = time.time(), time.process_time()
    rec = runs.read_one(ns, rx, path, 200 * seed)
    rec['t_total'] = clock(T0['w'], T0['c'])
    rec['t_first_match'] = marks.get('first_tile')
    rec['t_first_placed'] = marks.get('place')
    rec['closed'] = bool(rec.get('payload', {}).get('is_record'))
    return rec


def job_spec(job):
    part, name, e = job
    T = runs.truth()
    if part == 'c':
        return crop_path(int(name[-1])), 6.0, 6.0 * (1 + e / 100), 'crop'
    tp = T[name]['pitch_px']
    if part in ('a', 'b'):
        return T[name]['path'], tp, tp * (1 + e / 100), T[name]['cls']
    k, lo, hi, mid = midpoint(tp)
    if part == 'd2':
        mid = math.sqrt(lo * lo / 1.08)
    return T[name]['path'], tp, mid, T[name]['cls']


def do_job(job):
    path, tp, seed, cls = job_spec(job)
    part = job[0]
    res = dict(part=part, image=job[1], cls=cls, truth_pitch=tp, seed=round(seed, 6),
               e_pct=job[2] if part != 'd' and part != 'd2' else round(100 * (seed / tp - 1), 3),
               pid=os.getpid())
    if part == 'b':
        res.update(full_read(path, seed))
    else:
        res.update(one_tile(path, tp, seed))
    return res


def _wrap(job):
    try:
        return job, do_job(job)
    except Exception:                          # noqa: BLE001
        import traceback
        return job, dict(_error=traceback.format_exc())


def all_jobs(parts):
    T = runs.truth()
    J = []
    if 'b' in parts:
        J += [['b', n, e] for n in B_IMAGES for e in E_B]
    if 'a' in parts:
        J += [['a', n, e] for n in A_IMAGES for e in E_A]
    if 'c' in parts:
        J += [['c', crop_name(d), e] for d in C_OFFS for e in E_C]
    if 'd' in parts:
        names = sorted((n for n in T if T[n]['cls'] in BRIEF), key=lambda n: -runs.size_of(T[n]))
        J += [['d', n, 'mid'] for n in names]
        J += [['d2', 'plain_500', 'mid_below']]
    return J


def run(parts, n):
    done = set()
    if os.path.exists(JSONL):
        for ln in open(JSONL):
            r = json.loads(ln)
            if '_error' not in r:
                done.add(json.dumps(r['_job']))
    jobs = all_jobs(parts)
    todo = [j for j in jobs if json.dumps(j) not in done]
    print('%d jobs, %d done, %d to run on %d processes' % (len(jobs), len(jobs) - len(todo), len(todo), n),
          flush=True)
    w0, c0 = time.time(), time.process_time()
    with Pool(n, maxtasksperchild=1) as pool:
        for job, r in pool.imap_unordered(_wrap, todo):
            r['_job'] = job
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            brief = r.get('_error', '').splitlines()[-1:] or [
                'lat=%s err=%s cert=%s placed=%s t=%s' % (r.get('lattice'), r.get('pitch_err_pct'),
                                                         r.get('certified'), r.get('placed'), r.get('t_total'))]
            print('[%7.1fs] %s %s' % (time.time() - w0, json.dumps(job), brief[0]), flush=True)
    print('run done: wall %.1f s (main process cpu %.1f s)' % (time.time() - w0, time.process_time() - c0),
          flush=True)


# ------------------------------------------------------------------ collect
def fmt_e(e):
    return ('%+.1f' % e).replace('.0', '') if isinstance(e, float) else str(e)


def collect():
    rows = {}
    for ln in open(JSONL):
        r = json.loads(ln)
        rows[json.dumps(r['_job'])] = r          # the last line of a job wins
    rows = list(rows.values())
    errs = [r for r in rows if '_error' in r]
    R = [r for r in rows if '_error' not in r]
    md = ['# Card 5.8 round 2: capture map', '',
          'Records: capture.json (this table\'s rows), capture.jsonl (the run log), crops.json.',
          'Times are (wall s, process s); process time is time.process_time() in the worker.',
          '%d runs, %d errors.' % (len(R), len(errs)), '']
    summary = {}

    # (a)
    md += ['## (a) Seed error: the one-tile measure', '']
    capt = []
    for n in A_IMAGES:
        S = sorted((r for r in R if r['part'] == 'a' and r['image'] == n), key=lambda r: r['e_pct'])
        if not S:
            continue
        es = [r['e_pct'] for r in S]
        ok = {r['e_pct']: r['certified'] for r in S}
        lo = hi = None
        if ok.get(0.0):
            i0 = es.index(0.0)
            i = i0
            while i - 1 >= 0 and ok[es[i - 1]]:
                i -= 1
            j = i0
            while j + 1 < len(es) and ok[es[j + 1]]:
                j += 1
            lo, hi = es[i], es[j]
        first_fail_lo = next((e for e in reversed(es) if lo is not None and e < lo), None)
        first_fail_hi = next((e for e in es if hi is not None and e > hi), None)
        outside = [e for e in es if ok[e] and (lo is None or e < lo or e > hi)]
        false = [(r['e_pct'], r['lat_pitch'], r['pitch_err_pct']) for r in S if r['lattice'] and not r['certified']]
        nolat = [r['e_pct'] for r in S if not r['lattice']]
        capt.append(dict(image=n, truth_pitch=S[0]['truth_pitch'], lower=lo, upper=hi, first_fail_below=first_fail_lo,
                         first_fail_above=first_fail_hi, certified_outside=outside,
                         false_lattices=[dict(e_pct=a, lat_pitch=b, pitch_err_pct=c) for a, b, c in false],
                         no_lattice=nolat, n_seeds=len(S)))
    summary['capture'] = capt
    md += ['| image | truth px | lower edge % | upper edge % | first failing below / above | certified outside the band | false lattices (e %: lattice pitch px, error %) | no lattice at e % |',
           '|---|---|---|---|---|---|---|---|']
    for c in capt:
        md.append('| %s | %.4g | %s | %s | %s / %s | %s | %s | %s |' % (
            c['image'], c['truth_pitch'], fmt_e(c['lower']) if c['lower'] is not None else 'none',
            fmt_e(c['upper']) if c['upper'] is not None else 'none',
            fmt_e(c['first_fail_below']) if c['first_fail_below'] is not None else '-',
            fmt_e(c['first_fail_above']) if c['first_fail_above'] is not None else '-',
            ', '.join(fmt_e(e) for e in c['certified_outside']) or 'none',
            '; '.join('%s: %.3f, %+.2f' % (fmt_e(f['e_pct']), f['lat_pitch'], f['pitch_err_pct'])
                      for f in c['false_lattices']) or 'none',
            ', '.join(fmt_e(e) for e in c['no_lattice']) or 'none'))
    md += ['', 'Every seed (C certified, F a lattice that certifies nothing, - no lattice; the lattice\'s pitch error %):', '']
    md += ['| e % | ' + ' | '.join(A_IMAGES) + ' |', '|---' * (len(A_IMAGES) + 1) + '|']
    for e in E_A:
        cells = []
        for n in A_IMAGES:
            r = next((r for r in R if r['part'] == 'a' and r['image'] == n and r['e_pct'] == e), None)
            if r is None:
                cells.append('?')
            elif not r['lattice']:
                cells.append('-')
            else:
                cells.append('%s %+.3f' % ('C' if r['certified'] else 'F', r['pitch_err_pct']))
        md.append('| %s | %s |' % (fmt_e(e), ' | '.join(cells)))
    md += ['', 'Process seconds to the certificate or the refusal (t_total), and to the lattice:', '']
    md += ['| e % | ' + ' | '.join(A_IMAGES) + ' |', '|---' * (len(A_IMAGES) + 1) + '|']
    for e in E_A:
        cells = []
        for n in A_IMAGES:
            r = next((r for r in R if r['part'] == 'a' and r['image'] == n and r['e_pct'] == e), None)
            cells.append('?' if r is None else '%.1f (%.1f)' % (r['t_total'][1], r['t_lattice'][1]))
        md.append('| %s | %s |' % (fmt_e(e), ' | '.join(cells)))
    A = [r for r in R if r['part'] == 'a']
    if A:
        cert = [r['t_total'][1] for r in A if r['certified']]
        fail = [r['t_total'][1] for r in A if not r['certified']]
        summary['a_times'] = dict(n=len(A), n_cert=len(cert), cert_cpu_median=sorted(cert)[len(cert) // 2] if cert else None,
                                  cert_cpu_max=max(cert) if cert else None,
                                  fail_cpu_median=sorted(fail)[len(fail) // 2] if fail else None,
                                  fail_cpu_max=max(fail) if fail else None)
        md += ['', 'Part (a) process time per run: certified %d, median %s s, max %s s; not certified %d, median %s s, max %s s.' % (
            len(cert), summary['a_times']['cert_cpu_median'], summary['a_times']['cert_cpu_max'],
            len(fail), summary['a_times']['fail_cpu_median'], summary['a_times']['fail_cpu_max'])]

    # (b)
    md += ['', '## (b) Yield against seed error: the full read of page 1', '',
           '| image | e % | seed dpi | placed | certified | closed | state | dpi retry | lattices tried | first match (wall, cpu s) | first placed tile (wall, cpu s) | total (wall, cpu s) |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for n in B_IMAGES:
        for e in E_B:
            r = next((r for r in R if r['part'] == 'b' and r['image'] == n and r['e_pct'] == e), None)
            if r is None:
                md.append('| %s | %s | not run |' % (n, fmt_e(e)))
                continue
            md.append('| %s | %s | %.1f | %d | %d | %s | %s | %s | %d | %s | %s | %s |' % (
                n, fmt_e(e), r['dpi'], r['placed'], r['certified'], 'yes' if r['closed'] else 'no',
                r.get('state'), '; '.join(r['fallback']) or 'no', len(r['place_s']),
                r['t_first_match'], r['t_first_placed'], r['t_total']))

    # (c)
    md += ['', '## (c) Fractional translation: 110 mm squares of the 1,200 dpi page, corner moved by d px', '',
           '| d px | e % | lattice | pitch error % | angle deg | certified | to lattice (wall, cpu s) | to first tile (wall, cpu s) | total (wall, cpu s) |',
           '|---|---|---|---|---|---|---|---|---|']
    for d in C_OFFS:
        for e in E_C:
            r = next((r for r in R if r['part'] == 'c' and r['image'] == crop_name(d) and r['e_pct'] == e), None)
            if r is None:
                md.append('| %d | %s | not run |' % (d, fmt_e(e)))
                continue
            md.append('| %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                d, fmt_e(e), 'yes' if r['lattice'] else 'no', r.get('pitch_err_pct', '-'), r.get('angle_deg', '-'),
                'yes' if r['certified'] else 'no', r['t_lattice'], r.get('t_first_tile', '-'), r['t_total']))

    # (d)
    lad = {json.loads(l)['name']: json.loads(l) for l in open(os.path.join(runs.RUNS, 'ladder.jsonl'))}
    low = {json.loads(l)['name']: json.loads(l) for l in open(os.path.join(runs.RUNS, 'ladder_low.jsonl'))}
    D = sorted((r for r in R if r['part'] == 'd'), key=lambda r: (BRIEF.index(r['cls']), r['image']))
    md += ['', '## (d) Ladder midpoints: the one-tile measure at the geometric mean of the bracketing rungs', '',
           '| image | class | truth px | rungs (lo, hi) px | midpoint px | e % | lattice error % | certified | ladder: lo / hi rung certified | ladder: nearest_rung_certified | cpu s |',
           '|---|---|---|---|---|---|---|---|---|---|---|']
    nmid = 0
    misses, comp = [], []
    for r in D:
        k, lo, hi, mid = midpoint(r['truth_pitch'])
        L = lad.get(r['image'])
        def rc(kk):
            if 0 <= kk < 22 and L:
                return L['rungs'][kk]['certified']
            if kk < 0 and r['image'] in low:
                lr = low[r['image']].get('rungs') or []
                g = next((g for g in lr if abs(g['trial_pitch'] - 2.5 / 1.08 ** (-kk)) < 1e-3), None)
                return None if g is None else g['certified']
            return None
        lc, hc = rc(k), rc(k + 1)
        near = L['nearest_rung_certified'] if L else None
        nmid += bool(r['certified'])
        if not r['certified']:
            misses.append(r['image'])
        comp.append(dict(image=r['image'], cls=r['cls'], k=k, lo=lo, hi=hi, mid=mid, certified=r['certified'],
                         lo_rung_certified=lc, hi_rung_certified=hc, nearest_rung_certified=near,
                         nearest_low=low[r['image']]['nearest_rung_certified'] if r['image'] in low else None))
        md.append('| %s | %s | %.4f | %.4f, %.4f | %.4f | %+.2f | %s | %s | %s / %s | %s | %.1f |' % (
            r['image'], r['cls'], r['truth_pitch'], lo, hi, mid, r['e_pct'],
            ('%+.3f' % r['pitch_err_pct']) if r['lattice'] else 'none', 'yes' if r['certified'] else 'NO',
            lc, hc, near, r['t_total'][1]))
    d2 = [r for r in R if r['part'] == 'd2']
    for r in d2:
        md += ['', 'plain_500 (truth 2.5 px, on rung 0): the lower midpoint %.4f px (e %+.2f %%): lattice %s, certified %s, cpu %.1f s.' % (
            r['seed'], r['e_pct'], ('%+.3f %%' % r['pitch_err_pct']) if r['lattice'] else 'none', r['certified'], r['t_total'][1])]
    both = [c for c in comp if c['lo_rung_certified'] and c['hi_rung_certified']]
    gap = [c['image'] for c in both if not c['certified']]
    mid_only = [c['image'] for c in comp if c['certified'] and not c['lo_rung_certified'] and not c['hi_rung_certified']]
    near_ok_mid_miss = [c['image'] for c in comp if c['nearest_rung_certified'] and not c['certified']]
    mid_ok_near_miss = [c['image'] for c in comp if c['certified'] and not c['nearest_rung_certified']]
    summary['midpoints'] = dict(n=len(D), certified=nmid, misses=misses,
                                both_brackets_certified=len(both), gap_both_brackets_but_not_mid=gap,
                                mid_only=mid_only, nearest_certified_mid_missed=near_ok_mid_miss,
                                mid_certified_nearest_missed=mid_ok_near_miss,
                                nearest_rung_certified_count=sum(bool(c['nearest_rung_certified']) for c in comp),
                                rows=comp)
    md += ['', 'Certified at the midpoint on %d of %d. Misses: %s.' % (nmid, len(D), ', '.join(misses) or 'none'),
           'ladder.jsonl nearest_rung_certified: %d of %d.' % (summary['midpoints']['nearest_rung_certified_count'], len(D)),
           'Both bracketing rungs certified on %d; of those the midpoint misses on: %s.' % (len(both), ', '.join(gap) or 'none'),
           'Midpoint certifies where neither bracketing rung did: %s.' % (', '.join(mid_only) or 'none'),
           'Nearest rung certified but midpoint missed: %s.' % (', '.join(near_ok_mid_miss) or 'none'),
           'Midpoint certified but nearest rung missed: %s.' % (', '.join(mid_ok_near_miss) or 'none')]
    if errs:
        md += ['', '## Errors', ''] + ['- %s: %s' % (json.dumps(r['_job']), r['_error'].splitlines()[-1]) for r in errs]
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), measure=__doc__.split('\n\n')[1], summary=summary, rows=rows),
              open(os.path.join(OUT, 'capture.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'capture_tables.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=('material', 'run', 'collect', 'probe'))
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--parts', default='a,b,c,d')
    ap.add_argument('--job', default='')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.what == 'material':
        make_material()
    elif a.what == 'run':
        run(a.parts.split(','), a.jobs)
    elif a.what == 'probe':
        print(json.dumps(do_job(json.loads(a.job)), indent=1))
    else:
        collect()


if __name__ == '__main__':
    main()
