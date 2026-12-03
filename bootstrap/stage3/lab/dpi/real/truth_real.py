"""Card 5.8 on real scans, phase A: the catalogue of the flatbed scans of
printed stage-4 pages (row C3-K-R0547@35x24) in scratch/.

Reads each scan once (never writes there), checks its sha256 against the
record of the day, takes W x H from its PGM header, and writes
build/stage3-revamp/dpi/real/truth.json in runs.truth()'s form
({'images': [...]}) plus a 'baselines' block (the readers of Oct 23 and
Oct 26 on these very scans, with their source lines), and catalogue.md.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/truth_real.py
"""
import hashlib, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pitch as PT                                   # noqa: E402  header()

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
TRUTH = os.path.join(OUT, 'truth.json')
SCRATCH = 'scratch'

D_SHA = """7e5b0c65f3f988f3e58cf650457e095255b2ac02fb96e65c31473202811d1bfa
01bbf1a45a21f376aebd6729c397a58c2e5311aac51d7c2f48d3ac92d135285f
264b37955d01dd8c3bc4c1864fdd4c4dd41afe41dc89df1497842c77cd46b18a
b7e3649c1840131cfe4db8b0521cc60c9a7c97c1b0747ed16ace2b357d500c60
822bbfeffbc258a7f61ad7438a0a5388f046177ecb3fa08544351a9cd7c27406
d5f781cd370219f9b404ab5c555dd573edf9d0c13d748549d1668ea1e41fb13c
30ab49d7b0f9297fdcb7ea46d31512ea8d27d22068df95aad9fb2bd1e0f5449c
2238be411266c1bdf9c4ed7bad76ce8416c5529c9ae10cb1c01129e6569f9d50
5824938e13e7a7d1604c872f6e05d900ec29e4460e04c348bd7c505436ee66a3
c38771ebd3b0eb87e172b5bf3940e2ffa508e29063e1dad9e6266b15001516d7
d3089720f4d0999a1e4e364123c25e6c658568c53f5ee4ffd0c0b2432bccddfe
53906ad60842bbd11321231758bb2ad2840c11a3b66e26fdd6074ebe7c2e5fc0""".split()

# (name, print, dpi, file, sha256 of record)
SCANS = [
    ('a_600', 'a', 600, 'typed2/03-600.pgm', '99b0082bc3cb3b96c941804ef7a3c046161cf249b2dfcbe905e783898a7de90c'),
    ('a_1200', 'a', 1200, 'typed2/03-1200.pgm', '6b1c1ec29fdf245da090d893795072ac5031cce0f0be0935558d8ac788464d50'),
    ('b_300', 'b', 300, 'typed2/03-b-300.pgm', '278237a0e73726a08ab4ee9e3623bfc4c447057c9422c0e1e4d775ad484d75e7'),
    ('b_600', 'b', 600, 'typed2/03-b-600.pgm', '986ece68cf91cbb5c7aa683cf5b7d915cd31c98ece1d1aeebbd6ac7ed6dab9df'),
    ('b_1200', 'b', 1200, 'typed2/03-b-1200.pgm', '8a0ba229f09b95b73abf59dd75715f595e05826aaa7a0b1d03b7cfd7a31936b4'),
    ('c_300', 'c', 300, 'typed2/03-c-300.pgm', '729b5eaa719e5e216ad8d3f32a13688b000379d5c0aa1810b5085e077cbc8beb'),
    ('c_600', 'c', 600, 'typed2/03-c-600.pgm', '8a067be44df9d57af28595759fdcb48e6bc7446715754755f5ea2c25362f4119'),
    ('c_1200', 'c', 1200, 'typed2/03-c-1200.pgm', 'db21b4164341cf741338056715166b32c8a76feb5920090aac314773070f4a06'),
] + [('d%02d_600' % i, 'd', 600, 'typed3/d-%02d-600.pgm' % i, D_SHA[i - 1]) for i in range(1, 13)]

PRINTS = {
    'a': dict(date='2026-10-23', what='candidate print v2, page 03, Preview.app scale to fit', scale=0.963,
              volume='Oct 23 build', measured_pitch={'600': [2.8946, 2.8884], '1200': [5.7981, 5.7759]}),
    'b': dict(date='2026-10-23', what='page 03 reprinted at 100 % (Preview.app)', scale=1.0,
              volume='Oct 23 build', measured_pitch={'600': [3.0058, 2.9990], '1200': [6.0105, 5.9976]}),
    'c': dict(date='2026-10-23', what='page 03, lpr -o raw of its PostScript page, 100 %', scale=1.0,
              volume='Oct 23 build', measured_pitch={'600': [3.0007, 3.0016], '1200': [6.0011, 6.0038]}),
    'd': dict(date='2026-10-26', what='candidate print of record v3, HP M281, Preview.app 100 %, twelve archive pages, pixma 600 dpi grey',
              scale=1.0, volume='Oct 26 volume, payload 1,648,660 B sha256 78d9a4b461923351ec0aa3bfd670104cb6c2def1e207a5db813fa4110c90168e, closed on 8 pages at 6,264 symbols held',
              measured_pitch=None),
}

SRC23 = 'bootstrap/stage3/RESULTS-2026-10-22.md lines 819-834 (Oct 23 repair c.py c0ffe2a5..., the 300 dpi scans never read by any c.py)'
SRC26 = 'bootstrap/PAPER-2026-10-26.md lines 103-112 (Oct 26 c.py, one Receiver, pages in order at 600 dpi)'
BASELINES = {
    'oct23': dict(source=SRC23, rows={
        'b_1200': [dict(dpi_given=1200, placed=840, certified=840, wall_s=42.5),
                   dict(dpi_given=1150, placed=840, certified=840, wall_s=42.5),
                   dict(dpi_given=1260, placed=840, certified=840, wall_s=48.1),
                   dict(dpi_given=600, placed=840, certified=840, wall_s=68.5, note='wrong dpi: no tile placed at 600 dpi, trying 1200 dpi')],
        'c_1200': [dict(dpi_given=1200, placed=840, certified=840, wall_s=40.9)],
        'a_1200': [dict(dpi_given=1200, placed=840, certified=840, wall_s=47.0)],
        'b_600': [dict(dpi_given=600, placed=840, certified=840, wall_s=39.7),
                  dict(dpi_given=1200, placed=840, certified=840, wall_s=243.0, note='wrong dpi: no tile placed at 1200 dpi, trying 600 dpi')],
        'c_600': [dict(dpi_given=600, placed=840, certified=840, wall_s=38.7)],
        'a_600': [dict(dpi_given=600, placed=840, certified=840, wall_s=43.8)],
        'b_300': [], 'c_300': []}),
    'oct26': dict(source=SRC26, rows={
        'd01_600': dict(placed=840, certified=832), 'd02_600': dict(placed=840, certified=840),
        'd03_600': dict(placed=840, certified=806, note='entered without a dpi: default 1200 placed nothing, retry to 600'),
        'd04_600': dict(placed=840, certified=774), 'd05_600': dict(placed=839, certified=802),
        'd06_600': dict(placed=840, certified=829), 'd07_600': dict(placed=840, certified=840),
        'd08_600': dict(placed=839, certified=541, note='decoding stopped when the volume closed'),
        'd09_600': None, 'd10_600': None, 'd11_600': None, 'd12_600': None},
        note='every page came in turn 180; d-09..d-12 not needed'),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    images, bad = [], []
    for name, pr, dpi, rel, sha in SCANS:
        path = os.path.join(SCRATCH, rel)
        t = time.time()
        raw = open(path, 'rb').read()
        got = hashlib.sha256(raw).hexdigest()
        W, H, maxv, off = PT.header(raw)
        sc = PRINTS[pr]['scale']
        ok = got == sha
        if not ok:
            bad.append(name)
            print('SHA256 MISMATCH %s: %s, record %s' % (name, got, sha), flush=True)
        images.append(dict(name=name, path=path, print=pr, dpi=dpi, scale=sc,
                           pitch_px=dpi / 200 * sc, expected_turn=180 if pr == 'd' else None,
                           size_hw=[H, W], maxval=maxv, data_offset=off, bytes=len(raw),
                           sha256=got, sha256_record=sha, sha256_ok=ok,
                           cls='real-%s-%d' % (pr, dpi)))
        print('%-8s %5d x %5d  sha %s  %.1f s' % (name, W, H, 'ok' if ok else 'MISMATCH', time.time() - t), flush=True)
    rec = dict(made=time.strftime('%Y-%m-%d %H:%M:%S'),
               convention='pitch_px = dpi / 200 * scale; expected_turn 180 for d (PAPER-2026-10-26.md: every page came in turn 180), None (not recorded) for a, b, c',
               prints=PRINTS, sha256_all_ok=not bad, sha256_mismatch=bad, images=images, baselines=BASELINES)
    json.dump(rec, open(TRUTH, 'w'), indent=1)
    L = ['# Real scans, catalogue (truth_real.py, %s)' % rec['made'], '',
         'sha256: %s' % ('all 20 match the record' if not bad else 'MISMATCH: ' + ', '.join(bad)), '',
         '| name | print | dpi | scale | pitch px | W x H | turn | sha256 | Oct 23 / Oct 26 reader |',
         '|---|---|---|---|---|---|---|---|---|']
    for r in images:
        b23 = BASELINES['oct23']['rows'].get(r['name'])
        b26 = BASELINES['oct26']['rows'].get(r['name'])
        if b23:
            bl = '; '.join('@%d %d/%d %.1f s' % (x['dpi_given'], x['placed'], x['certified'], x['wall_s']) for x in b23)
        elif b26:
            bl = '%d placed / %d certified' % (b26['placed'], b26['certified'])
        else:
            bl = 'never read' if r['print'] != 'd' else 'not needed'
        L.append('| %s | %s | %d | %.3f | %.4g | %d x %d | %s | %s %s | %s |' % (
            r['name'], r['print'], r['dpi'], r['scale'], r['pitch_px'], r['size_hw'][1], r['size_hw'][0],
            r['expected_turn'] if r['expected_turn'] is not None else '-', r['sha256'][:12],
            'ok' if r['sha256_ok'] else 'MISMATCH', bl))
    L += ['', 'Baselines: Oct 23, ' + SRC23 + '; Oct 26, ' + SRC26 + '.']
    open(os.path.join(OUT, 'catalogue.md'), 'w').write('\n'.join(L) + '\n')
    print('wrote', TRUTH, 'sha all ok' if not bad else 'MISMATCH ' + ','.join(bad))


if __name__ == '__main__':
    main()
