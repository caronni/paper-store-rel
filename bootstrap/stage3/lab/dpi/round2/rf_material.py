"""Card 5.8, second round, refusals and footprint: the material.

Makes, under build/stage3-revamp/dpi/round2/material/ (P5 PGM, 8 bit), and
merges by name into round2/truth.json (under a lock; other builders write
there too, and one has rewritten it without merging, so the same records are
also kept in round2/truth_rf.json, which rf_harness.truth() reads last):

  blank_600, blank_1200            255 everywhere, A4 (7016 x 4960, 14032 x 9920)
  blanknoise_600, blanknoise_1200  the same plus gaussian noise sigma 8, rounded
                                   and clipped to 0..255 (as material.j_blurnoise)
  text_600, text_1200              a PostScript A4 page of 60 lines of Courier at
                                   10 point (rf_text.ps, made here), rendered by
                                   ghostscript to pgmraw as material.render does
  photo_1200                       stage-4 page 1 at 1,200 dpi (base/r1200.pgm)
                                   blurred with a gaussian of sigma 12 pixels
  damage70_1200, damage90_1200     plain_1200 (base/r1200.pgm) with 70 % and 90 %
                                   of the page's 840 tiles (64 x 64 cells, 192 x
                                   192 engine dots, 384 x 384 pixels here) whited
                                   out at random, numpy default_rng(1)
  cropsweep_{600,1200}_{25,35}mm   centred squares, material.crop_box's way

The truth of a refusal image is pitch_px None.  Run from the worktree root:

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/rf_material.py
"""
import fcntl, json, os, random, subprocess, sys, time
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import material as M  # noqa: E402

OUT = os.path.join(M.OUT, 'round2')
MAT = os.path.join(OUT, 'material')
TRUTH = os.path.join(OUT, 'truth.json')
TRUTH_RF = os.path.join(OUT, 'truth_rf.json')   # this script's own copy (truth.json is shared)
GRID0_1200 = (296, 352)          # the tile grid's top-left pixel on base/r1200.pgm (measured: first ink row
TILE_PX_1200 = 384               # 296, first grid column 352; 600 dpi: 148, 176 as the stage-4 arch truth)
TILES_Y, TILES_X = 35, 24


def save(a, name):
    p = os.path.join(MAT, name + '.pgm')
    a = np.ascontiguousarray(a, np.uint8)
    with open(p + '.tmp', 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (a.shape[1], a.shape[0]))
        f.write(a.tobytes())
    os.replace(p + '.tmp', p)
    return p


def rec(name, cls, a, dpi, pitch, **kw):
    r = dict(name=name, cls=cls, path=os.path.join(MAT, name + '.pgm'), dpi=dpi, pitch_px=pitch,
             size_hw=[int(a.shape[0]), int(a.shape[1])], maker='round2/rf_material.py')
    r.update(kw)
    return r


def stats(a):
    d = np.abs(np.diff(a[::16].astype(np.int16), axis=1))
    return dict(mean=round(float(a.mean()), 3), std=round(float(a.std()), 3),
                mean_abs_neighbour_diff=round(float(d.mean()), 4))


def blank(dpi, noise):
    H, W = (7016, 4960) if dpi == 600 else (14032, 9920)
    a = np.full((H, W), 255, np.uint8)
    name = ('blanknoise_%d' if noise else 'blank_%d') % dpi
    seed = None
    if noise:
        seed = 5008 + noise + dpi
        rng = np.random.default_rng(seed)
        a = np.clip(np.rint(255.0 + rng.normal(0, noise, a.shape).astype(np.float32)), 0, 255).astype(np.uint8)
    save(a, name)
    return rec(name, 'refusal-blank', a, dpi, None, noise_sigma=noise, noise_seed=seed,
               source='synthetic: 255 everywhere' + (', + N(0, %d), rounded, clipped' % noise if noise else ''),
               **stats(a))


WORDS = ('the of and to in is was for on that with as by at from it be this which or are an not have '
         'paper archive volume page scanner pitch lattice cell tile reader decoder bootstrap chain record '
         'printed ink white noise text line column row block address word symbol fountain code check').split()


def text_ps():
    rnd = random.Random(1)
    lines = []
    for k in range(60):
        s = ''
        while True:
            w = rnd.choice(WORDS)
            if len(s) + len(w) + 1 > 80:
                break
            s = (s + ' ' + w) if s else w
        lines.append('%02d %s' % (k + 1, s))
    ps = ['%!PS-Adobe-3.0', '%%BoundingBox: 0 0 595 842', '<< /PageSize [595 842] >> setpagedevice',
          '/Courier findfont 10 scalefont setfont']
    for k, s in enumerate(lines):
        ps.append('40 %d moveto (%s) show' % (800 - 12 * k, s))
    ps.append('showpage')
    p = os.path.join(MAT, 'rf_text.ps')
    open(p, 'w').write('\n'.join(ps) + '\n')
    return p


def text(dpi):
    ps = text_ps()
    name = 'text_%d' % dpi
    p = os.path.join(MAT, name + '.pgm')
    tmp = p + '.tmp'
    subprocess.run([M.GS, '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=pgmraw', f'-r{dpi}',
                    '-sOutputFile=' + tmp, ps], check=True)
    os.replace(tmp, p)
    W, H, off = M.pgm_header(p)
    a = np.memmap(p, np.uint8, 'r', off, (H, W))
    r = rec(name, 'refusal-text', a, dpi, None, source='rf_text.ps: 60 lines of Courier 10 pt, 12 pt leading, '
            '80 characters at most, ghostscript pgmraw', ps=ps, **stats(np.array(a)))
    del a
    return r


def photo():
    a = M.load(1200)
    b = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(12)))
    del a
    save(b, 'photo_1200')
    return rec('photo_1200', 'refusal-photo', b, 1200, None, blur_sigma_px=12,
               source='base/r1200.pgm (stage-4 page 1), PIL GaussianBlur(12)', **stats(b))


def damage(frac):
    a = M.load(1200).copy()
    n = TILES_Y * TILES_X
    pick = np.sort(np.random.default_rng(1).choice(n, int(round(frac * n)), replace=False))
    y0, x0 = GRID0_1200
    T = TILE_PX_1200
    for t in pick:
        ty, tx = divmod(int(t), TILES_X)
        a[y0 + ty * T:y0 + (ty + 1) * T, x0 + tx * T:x0 + (tx + 1) * T] = 255
    name = 'damage%d_1200' % round(100 * frac)
    save(a, name)
    return rec(name, 'damage', a, 1200, 6.0, whited_fraction=frac, whited_tiles_n=len(pick),
               kept_tiles_n=n - len(pick), rng='numpy default_rng(1).choice(840, n, replace=False)',
               grid_origin_px=list(GRID0_1200), tile_px=T, whited_tiles=[list(divmod(int(t), TILES_X)) for t in pick],
               source='base/r1200.pgm (stage-4 page 1)')


def window(dpi, mm):
    W, H, _ = M.pgm_header(M.render(dpi))
    c = M.crop_box(W, H, f'{mm}mm', 'centre', dpi)
    a = M.load(dpi, c)
    name = f'cropsweep_{dpi}_{mm}mm'
    save(a, name)
    return rec(name, 'crop-sweep', a, dpi, M.pitch0(dpi), crop=list(c), crop_desc=f'{mm} mm square from the centre',
               source='base/r%d.pgm (stage-4 page 1), material.crop_box' % dpi)


def merge_truth(R):
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), maker='rf_material.py', images=R),
              open(TRUTH_RF, 'w'), indent=1)
    with open(TRUTH + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        T = json.load(open(TRUTH)) if os.path.exists(TRUTH) else dict(images=[])
        names = {r['name'] for r in R}
        T['images'] = [r for r in T['images'] if r['name'] not in names] + R
        T.setdefault('makers', {})['rf_material.py'] = time.strftime('%Y-%m-%d %H:%M')
        tmp = TRUTH + '.tmp.rf'
        json.dump(T, open(tmp, 'w'), indent=1)
        os.replace(tmp, TRUTH)
        fcntl.flock(lk, fcntl.LOCK_UN)


if __name__ == '__main__':
    os.makedirs(MAT, exist_ok=True)
    jobs = [(blank, (600, 0)), (blank, (1200, 0)), (blank, (600, 8)), (blank, (1200, 8)),
            (text, (600,)), (text, (1200,)), (photo, ()), (damage, (0.7,)), (damage, (0.9,)),
            (window, (600, 25)), (window, (600, 35)), (window, (1200, 25)), (window, (1200, 35))]
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
    R = []
    for fn, args in jobs:
        t = time.time()
        r = fn(*args)
        if only and r['name'] not in only:
            continue
        r['make_s'] = round(time.time() - t, 2)
        r.pop('whited_tiles_list', None)
        print(r['name'], r['size_hw'], r.get('pitch_px'), r['make_s'], 's',
              {k: r[k] for k in ('mean', 'std', 'mean_abs_neighbour_diff') if k in r}, flush=True)
        R.append(r)
    merge_truth(R)
    print(len(R), 'merged into', TRUTH)
