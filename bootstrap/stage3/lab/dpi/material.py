"""Card 5.8 material: renders and distortions of stage-4 page 1, with truth.

Writes build/stage3-revamp/dpi/material/*.pgm (P5, 8 bit), truth.json (one
record per image) and manifest.txt.  Bases are rendered by ghostscript into
build/stage3-revamp/dpi/base/ and reused.  Run from the worktree root:

    PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/material.py [--jobs 8] [--only NAME,...]

Truth convention: the content is 1-bit at 600 dpi with cells of 3 dots, so a
render at D dpi has a cell pitch of D / 200 pixels.  Every distortion's pitch
is computed from its own geometry (resize ratio, homography Jacobian, warp).
"""
import json, math, os, subprocess, sys, time
from multiprocessing import Pool
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
OUT = os.path.join(ROOT, 'bootstrap/build/stage3-revamp/dpi')
MAT = os.path.join(OUT, 'material')
BASE = os.path.join(OUT, 'base')
PDF = os.path.join(ROOT, 'bootstrap/build/stage4/sheets/stage4-release-pages.pdf')
SHEETS = os.path.join(ROOT, 'bootstrap/build/stage4/sheets')
GS = '/opt/homebrew/bin/gs'
INK_BOX_600 = (148, 111, 6867, 4783)        # y0, x0, y1, x1 of the ink at 600 dpi (measured on r600)
MM = 600 / 25.4                              # dots per mm at 600 dpi


def pitch0(dpi):
    return 3.0 * dpi / 600


def base_path(dpi):
    return os.path.join(BASE, f'r{dpi}.pgm')


def render(dpi):
    p = base_path(dpi)
    if not os.path.exists(p):
        tmp = p + '.tmp'
        subprocess.run([GS, '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=pgmraw', f'-r{dpi}',
                        '-dFirstPage=1', '-dLastPage=1', f'-sOutputFile={tmp}', PDF], check=True)
        os.replace(tmp, p)
    return p


def pgm_header(path):
    with open(path, 'rb') as f:
        raw = f.read(512)
    fields, at = [], 2
    while len(fields) < 3:
        while raw[at] in b' \t\r\n':
            at += 1
        if raw[at] == 35:
            while raw[at] not in b'\r\n':
                at += 1
            continue
        s = at
        while raw[at] not in b' \t\r\n':
            at += 1
        fields.append(int(raw[s:at]))
    return fields[0], fields[1], at + 1


def load(dpi, crop=None):
    """The base render as a uint8 array (H, W); crop = (y0, x0, y1, x1) through a memmap."""
    p = render(dpi)
    W, H, off = pgm_header(p)
    m = np.memmap(p, np.uint8, 'r', off, (H, W))
    a = np.array(m if crop is None else m[crop[0]:crop[2], crop[1]:crop[3]])
    del m
    return a


def save(a, name):
    p = os.path.join(MAT, name + '.pgm')
    a = np.ascontiguousarray(a, np.uint8)
    with open(p + '.tmp', 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (a.shape[1], a.shape[0]))
        f.write(a.tobytes())
    os.replace(p + '.tmp', p)
    return p


def rec(name, cls, a, dpi, pitch, **kw):
    r = dict(name=name, cls=cls, path=os.path.join(MAT, name + '.pgm'), source='stage4-release-pages.pdf page 1',
             dpi=dpi, scale=1.0, rotation_deg=0.0, crop=None, blur_sigma_px=0.0, noise_sigma=0.0,
             perspective=None, warp=None, pitch_px=pitch, size_hw=[int(a.shape[0]), int(a.shape[1])])
    r.update(kw)
    return r


# ---- the jobs -------------------------------------------------------------

def j_plain(dpi):
    name = f'plain_{dpi}'
    if dpi > 1200:
        W, H, _ = pgm_header(render(dpi))
        crop = (H // 4, W // 4, H // 4 + H // 2, W // 4 + W // 2)
        a = load(dpi, crop)
        save(a, name)
        return rec(name, 'plain', a, dpi, pitch0(dpi), crop=list(crop), crop_desc='quarter page, centre')
    a = load(dpi)
    save(a, name)
    return rec(name, 'plain', a, dpi, pitch0(dpi))


def j_scaled(dpi, s):
    name = f'scaled_{dpi}_{s:.2f}'
    a = load(dpi)
    H, W = a.shape
    w2, h2 = round(W * s), round(H * s)
    b = np.asarray(Image.fromarray(a).resize((w2, h2), Image.BICUBIC))
    del a
    save(b, name)
    sx, sy = w2 / W, h2 / H
    return rec(name, 'scaled', b, dpi, pitch0(dpi) * math.sqrt(sx * sy), scale=s,
               pitch_xy=[pitch0(dpi) * sx, pitch0(dpi) * sy], resample='bicubic')


def j_rotated(dpi, deg):
    name = f'rotated_{dpi}_{deg:+d}'
    a = load(dpi)
    b = np.asarray(Image.fromarray(a).rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=255))
    del a
    save(b, name)
    return rec(name, 'rotated', b, dpi, pitch0(dpi), rotation_deg=deg, resample='bicubic', fill=255, expand=True)


def crop_box(W, H, kind, where, dpi):
    if kind == 'half':
        h, w = H // 2, W
    elif kind == 'quarter':
        h, w = H // 2, W // 2
    else:
        mm = int(kind[:-2])
        h = w = round(mm * dpi / 25.4)
    if where == 'centre':
        y0, x0 = (H - h) // 2, (W - w) // 2
    else:                                   # the top-left corner of the page
        y0, x0 = 0, 0
    return (y0, x0, y0 + h, x0 + w)


def j_crop(dpi, kind, where):
    name = f'crop_{dpi}_{kind}_{where}'
    W, H, _ = pgm_header(render(dpi))
    c = crop_box(W, H, kind, where, dpi)
    a = load(dpi, c)
    save(a, name)
    return rec(name, 'cropped', a, dpi, pitch0(dpi), crop=list(c), crop_desc=f'{kind} from the {where}')


def j_blurnoise(blur, noise):
    name = f'blurnoise_600_b{blur:.1f}_n{noise}'
    a = load(600)
    if blur:
        from PIL import ImageFilter
        a = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(blur)))
    if noise:
        rng = np.random.default_rng(5008 + noise)
        a = np.clip(np.rint(a.astype(np.float32) + rng.normal(0, noise, a.shape).astype(np.float32)), 0, 255).astype(np.uint8)
    save(a, name)
    return rec(name, 'blurred/noisy', a, 600, pitch0(600), blur_sigma_px=blur, noise_sigma=noise,
               noise_seed=(5008 + noise) if noise else None)


def homography(src, dst):
    """3x3 H with dst ~ H src for four point pairs (x, y)."""
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(A, float), np.array(b, float))
    return np.append(h, 1.0).reshape(3, 3)


def local_pitch(Hf, x, y, p0):
    """Pitch (along the content's x and y, and their geometric mean) at input point (x, y) under Hf."""
    w = Hf[2, 0] * x + Hf[2, 1] * y + Hf[2, 2]
    u = (Hf[0, 0] * x + Hf[0, 1] * y + Hf[0, 2]) / w
    v = (Hf[1, 0] * x + Hf[1, 1] * y + Hf[1, 2]) / w
    J = np.array([[(Hf[0, 0] - u * Hf[2, 0]) / w, (Hf[0, 1] - u * Hf[2, 1]) / w],
                  [(Hf[1, 0] - v * Hf[2, 0]) / w, (Hf[1, 1] - v * Hf[2, 1]) / w]])
    px, py = p0 * np.hypot(*J[:, 0]), p0 * np.hypot(*J[:, 1])
    return dict(at_out=[float(u), float(v)], at_in=[float(x), float(y)], px=float(px), py=float(py),
                mean=float(math.sqrt(abs(np.linalg.det(J))) * p0))


def j_persp(dpi, kx, ky):
    name = f'persp_{dpi}_k{kx:g}' + (f'_v{ky:g}' if ky else '')
    a = load(dpi)
    H, W = a.shape
    src = [(0, 0), (W, 0), (0, H), (W, H)]
    fx, fy = kx / 100, ky / 100
    # the top edge kx % shorter than the bottom; with ky, the left edge ky % shorter than the right
    dst = [(fx * W / 2, fy * H / 2), (W - fx * W / 2, 0), (0, H - fy * H / 2), (W, H)]
    Hf = homography(src, dst)
    Hi = np.linalg.inv(Hf); Hi = Hi / Hi[2, 2]
    b = np.asarray(Image.fromarray(a).transform((W, H), Image.PERSPECTIVE, tuple(Hi.flatten()[:8]),
                                                 resample=Image.BICUBIC, fillcolor=255))
    del a
    save(b, name)
    p0 = pitch0(dpi)
    cin = Hi @ np.array([W / 2, H / 2, 1.0]); cin = cin[:2] / cin[2]
    centre = local_pitch(Hf, cin[0], cin[1], p0)
    k = dpi / 600
    y0, x0, y1, x1 = [v * k for v in INK_BOX_600]
    corners = {n: local_pitch(Hf, x, y, p0) for n, (x, y) in
               dict(tl=(x0, y0), tr=(x1, y0), bl=(x0, y1), br=(x1, y1)).items()}
    return rec(name, 'perspective', b, dpi, centre['mean'], resample='bicubic',
               perspective=dict(keystone_top_pct=kx, keystone_left_pct=ky, corners_out=dst,
                                homography_in_to_out=Hf.tolist(), pil_coeffs_out_to_in=Hi.flatten()[:8].tolist(),
                                pitch_centre=centre, pitch_ink_corners=corners))


def j_warp(dpi, A):
    name = f'warp_{dpi}_a{A:g}'
    a = load(dpi)
    H, W = a.shape
    p0 = pitch0(dpi)
    Apx = A * p0
    out = np.empty_like(a)
    xs = np.arange(W, dtype=np.float64)
    for y in range(H):
        s = Apx * math.sin(2 * math.pi * y / H)
        out[y] = np.rint(np.interp(xs - s, xs, a[y].astype(np.float64), left=255, right=255))
    del a
    save(out, name)
    shear = 2 * math.pi * Apx / H
    return rec(name, 'warp', out, dpi, p0, warp=dict(formula="x' = x + A sin(2 pi y / H)", A_cells=A, A_px=Apx,
               H=H, max_shear_rad=shear, max_shear_deg=math.degrees(shear),
               pitch_y_max=p0 * math.hypot(1, shear), interp='linear'))


def j_sim(name):
    p = os.path.join(SHEETS, name + '.pgm')
    t = json.load(open(os.path.join(SHEETS, name + '.truth.json')))
    W, H, _ = pgm_header(p)
    keep = {k: t[k] for k in ('dpi', 'rotation_deg', 'scale', 'blur_sigma_px', 'bed_margin_px', 'channel', 'variant', 'page')}
    keep['blanked_tiles_n'] = len(t.get('blanked_tiles', []))
    return dict(name=name, cls='simulated scans', path=p, source='build/stage4/sheets (simulated scan of record)',
                dpi=t['dpi'], scale=t['scale'], rotation_deg=t['rotation_deg'], crop=None,
                blur_sigma_px=t['blur_sigma_px'], noise_sigma=t['channel']['noise'], perspective=None, warp=None,
                pitch_px=3.0 * t['dpi'] / 600 * t['scale'], size_hw=[H, W], truth_json=keep)


def jobs():
    J = []
    for d in (300, 400, 500, 600, 750, 900, 1200, 1800, 2400):
        J.append(('plain', (d,)))
    for d in (600, 1200):
        for s in (0.90, 0.95, 0.97, 1.03, 1.05, 1.10):
            J.append(('scaled', (d, s)))
        for g in (2, -2, 5, -5, 10, -10, 15, 30, 45):
            J.append(('rotated', (d, g)))
    for d in (600, 1200, 2400):
        for k in ('half', 'quarter', '110mm', '60mm'):
            for w in ('centre', 'corner'):
                J.append(('crop', (d, k, w)))
    for b, n in ((0.5, 0), (1.0, 0), (1.5, 0), (0.0, 12), (0.0, 25), (1.0, 12)):
        J.append(('blurnoise', (b, n)))
    for d in (600, 1200):
        for kx, ky in ((1, 0), (2, 0), (4, 0), (8, 0), (2, 2)):
            J.append(('persp', (d, kx, ky)))
        for A in (0.5, 1, 2):
            J.append(('warp', (d, A)))
    for n in ('arch_p0', 'arch_p1', 'arch40_p0', 'arch40_p1'):
        J.append(('sim', (n,)))
    return J


FN = dict(plain=j_plain, scaled=j_scaled, rotated=j_rotated, crop=j_crop, blurnoise=j_blurnoise,
          persp=j_persp, warp=j_warp, sim=j_sim)


def run(job):
    kind, args = job
    t = time.time()
    r = FN[kind](*args)
    r['make_s'] = round(time.time() - t, 2)
    print(f"{r['name']:32s} {r['size_hw']} pitch {r['pitch_px']:.4f} {r['make_s']} s", flush=True)
    return r


if __name__ == '__main__':
    os.makedirs(MAT, exist_ok=True); os.makedirs(BASE, exist_ok=True)
    n = 8
    if '--jobs' in sys.argv:
        n = int(sys.argv[sys.argv.index('--jobs') + 1])
    J = jobs()
    with Pool(n) as pool:                    # the bases first, each once
        pool.map(render, (300, 400, 500, 600, 750, 900, 1200, 1800, 2400))
    t = time.time()
    with Pool(n, maxtasksperchild=4) as pool:
        R = pool.map(run, J, chunksize=1)
    R.sort(key=lambda r: (r['cls'], r['name']))
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), convention='pitch_px: true cell pitch in pixels at the image centre; '
                   'content 1-bit at 600 dpi, 3 dots a cell, so D/200 px at D dpi', images=R),
              open(os.path.join(OUT, 'truth.json'), 'w'), indent=1)
    with open(os.path.join(OUT, 'manifest.txt'), 'w') as f:
        for r in R:
            f.write(f"{r['cls']:16s} {r['name']:32s} {r['size_hw'][1]:6d} x {r['size_hw'][0]:6d}  pitch {r['pitch_px']:.4f}  {r['path']}\n")
    print(f'{len(R)} images in {time.time() - t:.1f} s')
