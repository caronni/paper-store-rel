#!/usr/bin/env python3
"""stage5-compress lab (2026-11-08): page 1 (page000) of each stage-5 row of
build/sheets-run4, its planes, and what they cost under other encodings.

  env/bin/python -I lab.py [A|B|all]

Reads the build folders only (copies page000.ps, the GT and the manifest into
src/ here); writes everything under this folder.  Every ghostscript command
and its output goes to lab.log.  Results: results.json and RESULTS.md.
"""
import base64
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

S = os.path.dirname(os.path.abspath(__file__))
BUILD = 'bootstrap/build/sheets-run4/stage5'
GS = '/opt/homebrew/bin/gs'
ROWS = {'cmy': ('cmy-r0850-q07', 9), 'cmy8': ('cmy8-r0775x0850x0700-q07', 7), 'k': ('k-r0850-q07', 18)}
SHEETS_FLAGS = ['-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.4', '-dAutoFilterColorImages=false', '-dAutoFilterGrayImages=false',
                '-dAutoFilterMonoImages=false', '-dDownsampleMonoImages=false', '-dDownsampleColorImages=false',
                '-dDownsampleGrayImages=false']
GS_ENV = dict(os.environ, GS_OPTIONS='-dOmitInfoDate -dOmitID -dOmitXMP')   # as sheets_e runs it
NTHREADS = 3

_lock = threading.Lock()
LOG = open(os.path.join(S, 'lab.log'), 'a')


def log(*a):
    s = ' '.join(str(x) for x in a)
    with _lock:
        print(s, flush=True)
        print(s, file=LOG, flush=True)


def run(cmd, env=None):
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, env=env)
    out = (r.stdout.decode('latin1', 'replace') + r.stderr.decode('latin1', 'replace')).strip()
    log(f'$ {" ".join(cmd)}\n  -> exit {r.returncode}, {time.time() - t:.1f} s' + (f'\n  output: {out[:2000]}' if out else ''))
    if r.returncode:
        raise RuntimeError(f'command failed: {cmd}')
    return r


# ---------------------------------------------------------------- (A) parse the page PostScript

HDR = re.compile(rb'gsave(?: /DeviceCMYK setcolorspace)?\n([-\d.]+) ([-\d.]+) translate\n([-\d.]+) ([-\d.]+) scale\n')


def parse(path):
    t = open(path, 'rb').read()
    blocks = []
    pos = 0
    while True:
        m = HDR.search(t, pos)
        if not m:
            break
        a = t.find(b'filter imagemask\n', m.end(), m.end() + 4000)
        b = t.find(b'>> image\n', m.end(), m.end() + 4000)
        if a < 0 and b < 0:
            raise ValueError('no paint op after block header')
        if a >= 0 and (b < 0 or a < b):
            ds, kind = a + len(b'filter imagemask\n'), 'imagemask'
        else:
            ds, kind = b + len(b'>> image\n'), 'image'
        head = t[m.end():ds]
        enc = 'a85' if b'ASCII85Decode' in head else 'hex'
        term = b'~>' if enc == 'a85' else b'>'
        end = t.index(term, ds)
        tail = b'\ngrestore\n'
        assert t[end + len(term):end + len(term) + len(tail)] == tail, 'grestore expected after the data'
        blk_end = end + len(term) + len(tail)
        data = t[ds:end]
        raw = base64.a85decode(data.replace(b'\n', b'').replace(b'\r', b'').replace(b' ', b''), adobe=False) \
            if enc == 'a85' else bytes.fromhex(data.decode('ascii'))
        if kind == 'imagemask':
            w, h = map(int, re.search(rb'(\d+) (\d+) true \[', head).groups())
            colour = head.split(b'\n')[0].decode()
            ncomp = 1
        else:
            w = int(re.search(rb'/Width (\d+)', head).group(1))
            h = int(re.search(rb'/Height (\d+)', head).group(1))
            assert int(re.search(rb'/BitsPerComponent (\d+)', head).group(1)) == 1
            colour = 'DeviceCMYK image'
            ncomp = 4
        rowbytes = (w * ncomp + 7) // 8
        assert len(raw) == rowbytes * h, (len(raw), rowbytes, h)
        bits = np.unpackbits(np.frombuffer(raw, np.uint8)).reshape(h, rowbytes * 8)[:, :w * ncomp].astype(bool)
        if ncomp == 4:
            bits = bits.reshape(h, w, 4)
        blocks.append(dict(kind=kind, enc=enc, w=w, h=h, colour=colour, ncomp=ncomp, translate=(m.group(1).decode(), m.group(2).decode()),
                           scale=(m.group(3).decode(), m.group(4).decode()), bits=bits, text=t[m.start():blk_end],
                           span=(m.start(), blk_end), data_bytes=len(data), raw_bytes=len(raw)))
        pos = blk_end
    prefix = t[:blocks[0]['span'][0]]
    suffix = t[blocks[-1]['span'][1]:]
    for x, y in zip(blocks, blocks[1:]):
        assert x['span'][1] == y['span'][0], 'text between blocks'
    return prefix, blocks, suffix


def nonuniform(plane):
    h, w = plane.shape
    assert h % 2 == 0 and w % 2 == 0
    p = plane.reshape(h // 2, 2, w // 2, 2)
    return ~(p.all((1, 3)) | ~p.any((1, 3)))


def down(plane):
    return plane[0::2, 0::2].copy()


# ---------------------------------------------------------------- encoders

def pack(bits2d):
    return np.packbits(bits2d, axis=1).tobytes()


def pack_idx(idx, bps):
    h, w = idx.shape
    per = 8 // bps
    assert w % per == 0
    v = idx.astype(np.uint8).reshape(h, w // per, per)
    out = np.zeros((h, w // per), np.uint8)
    for k in range(per):
        out |= v[:, :, k] << (8 - bps * (k + 1))
    return out.tobytes()


def zlen(b):
    return len(zlib.compress(b, 9))


def png_bits(bits2d):
    im = Image.fromarray(bits2d)              # mode '1'
    bio = io.BytesIO()
    im.save(bio, 'PNG', optimize=True)
    back = np.array(Image.open(io.BytesIO(bio.getvalue())))
    assert (back == bits2d).all(), 'PNG roundtrip'
    return len(bio.getvalue())


def png_idx(idx, bps, palette):
    im = Image.fromarray(idx.astype(np.uint8), 'P')
    pal = []
    for c in palette:
        pal += list(c)
    im.putpalette(pal)
    bio = io.BytesIO()
    im.save(bio, 'PNG', optimize=True, bits=bps)
    v = bio.getvalue()
    depth = v[24]
    back = np.array(Image.open(io.BytesIO(v)))
    assert (back == idx).all(), 'PNG roundtrip'
    return len(v), depth


def g4(raw, cols, rows, tag):
    d = os.path.join(S, 'work')
    rp, op = os.path.join(d, f'{tag}.raw'), os.path.join(d, f'{tag}.g4')
    open(rp, 'wb').write(raw)
    prog = (f'/f ({op}) (w) file def /in ({rp}) (r) file def '
            f'/out f << /K -1 /Columns {cols} /Rows {rows} /BlackIs1 true >> /CCITTFaxEncode filter def '
            '/buf 65536 string def { in buf readstring exch out exch writestring not { exit } if } loop '
            'out closefile f closefile quit')
    run([GS, '-q', '-dNODISPLAY', '-dNOSAFER', '-dBATCH', '-dNOPAUSE', '-c', prog])
    v = open(op, 'rb').read()
    os.remove(rp)
    os.remove(op)
    return v


def a85(b):
    return base64.a85encode(b, wrapcol=128) + b'~>'


def hexwrap(b):
    h = b.hex()
    return (''.join(h[i:i + 128] + '\n' for i in range(0, len(h), 128)) + '>').encode()


# ---------------------------------------------------------------- PostScript builders

def ps_mask(blk, bits, enc, tag):
    """one imagemask block, same place and colour as blk, data `bits` (h, w), enc in a85 | hex | a85flate | a85g4"""
    h, w = bits.shape
    raw = pack(bits)
    tx, ty = blk['translate']
    sx, sy = blk['scale']
    head = f'gsave\n{tx} {ty} translate\n{sx} {sy} scale\n{blk["colour"]}\n'
    mat = f'{w} {h} true [{w} 0 0 -{h} 0 {h}]'
    if enc == 'hex':
        return (head + f'/SrcF currentfile /ASCIIHexDecode filter def\n{{ {mat} SrcF imagemask SrcF flushfile }} exec\n').encode() \
            + hexwrap(raw) + b'\ngrestore\n'
    if enc == 'a85':
        src, data = 'SrcF', raw
    elif enc == 'a85flate':
        src, data = 'SrcF /FlateDecode filter', zlib.compress(raw, 9)
    elif enc == 'a85g4':
        src, data = f'SrcF << /K -1 /Columns {w} /Rows {h} /BlackIs1 true >> /CCITTFaxDecode filter', g4(raw, w, h, tag)
    else:
        raise ValueError(enc)
    return (head + f'/SrcF currentfile /ASCII85Decode filter def\n{{ {mat} {src} imagemask SrcF flushfile }} exec\n').encode() \
        + a85(data) + b'\ngrestore\n'


def ps_image(blk, colorspace, raw, w, h, bps, decode, enc):
    tx, ty = blk['translate']
    sx, sy = blk['scale']
    head = f'gsave\n{tx} {ty} translate\n{sx} {sy} scale\n{colorspace} setcolorspace\n'
    if enc == 'hex':
        filt, src, data = '/ASCIIHexDecode', 'SrcF', raw
    elif enc == 'a85':
        filt, src, data = '/ASCII85Decode', 'SrcF', raw
    elif enc == 'a85flate':
        filt, src, data = '/ASCII85Decode', 'SrcF /FlateDecode filter', zlib.compress(raw, 9)
    else:
        raise ValueError(enc)
    d = (f'<< /ImageType 1 /Width {w} /Height {h} /BitsPerComponent {bps} /Decode {decode} '
         f'/ImageMatrix [{w} 0 0 -{h} 0 {h}] /DataSource {src} >>')
    body = head + f'/SrcF currentfile {filt} filter def\n{{ {d} image SrcF flushfile }} exec\n'
    return body.encode() + (hexwrap(data) if enc == 'hex' else a85(data)) + b'\ngrestore\n'


def write_page(name, prefix, blocks_bytes, suffix, ll):
    p = os.path.join(S, 'pages', name + '.ps')
    pre = prefix if ll == 2 else prefix.replace(b'%%LanguageLevel: 2', b'%%LanguageLevel: 3')
    if ll == 3:
        assert b'%%LanguageLevel: 3' in pre
    open(p, 'wb').write(pre + b''.join(blocks_bytes) + suffix)
    return p


# ---------------------------------------------------------------- PDF and render

def pdfwrite(src, name, extra):
    out = os.path.join(S, 'pdf', name + '.pdf')
    run([GS, '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER'] + SHEETS_FLAGS + extra + [f'-sOutputFile={out}', src], env=GS_ENV)
    return out


def pdf_images(path):
    """walk the objects in file order, skipping each stream's data, so binary data is never searched"""
    t = open(path, 'rb').read()
    OBJ = re.compile(rb'(\d+) 0 obj')
    pos, objs, streams = 0, {}, []
    while True:
        m = OBJ.search(t, pos)
        if not m:
            break
        num, s = int(m.group(1)), m.end()
        e_obj = t.find(b'endobj', s)
        st = t.find(b'stream', s)
        if st != -1 and st < e_obj:
            d = t[s:st]
            ds = st + 6 + (2 if t[st + 6:st + 8] == b'\r\n' else 1)
            lm = re.search(rb'/Length (\d+)( 0 R)?', d)
            if lm.group(2):
                ln = None
                pos = t.index(b'endstream', ds)
            else:
                ln = int(lm.group(1))
                pos = ds + ln
            streams.append((d, ln, int(lm.group(1))))
            pos = t.index(b'endobj', pos) + 6
        else:
            objs[num] = t[s:e_obj]
            pos = e_obj + 6
    res = []
    for d, ln, ref in streams:
        dd = d.decode('latin1')
        if not re.search(r'/Subtype\s*/Image', dd):
            continue
        if ln is None:
            ln = int(objs[ref].strip())

        def g(k):
            mm = re.search(r'/' + k + r'\s*(\[[^\]]*\]|/\w+|\d+ 0 R|\d+|true|false)', dd)
            return mm.group(1) if mm else None
        res.append(dict(w=int(g('Width')), h=int(g('Height')), length=ln, filter=g('Filter'), imagemask=g('ImageMask'),
                        colorspace=g('ColorSpace'), bpc=g('BitsPerComponent')))
    return res


def render(path, tag):
    out = os.path.join(S, 'render', tag + '.tif')
    cmd = [GS, '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER', '-sDEVICE=tiff24nc', '-r600', f'-sOutputFile={out}']
    if path.endswith('.pdf'):
        cmd += ['-dFirstPage=1', '-dLastPage=1']
    run(cmd + [path])
    a = np.array(Image.open(out))
    os.remove(out)
    return a


def diff_report(ref, a):
    if a.shape != ref.shape:
        return dict(n=-1, note=f'shape {a.shape} vs {ref.shape}')
    d = (a != ref).any(2)
    n = int(d.sum())
    r = dict(n=n)
    if n:
        ys, xs = np.nonzero(d)
        r['bbox_xy'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        r['in_strip_x110_166'] = int(d[:, 110:166].sum())
        r['in_field_x176_4784'] = int(d[:, 176:4784].sum())
    return r


# ---------------------------------------------------------------- main

def main():
    for d in ('src', 'work', 'pages', 'pdf', 'render'):
        os.makedirs(os.path.join(S, d), exist_ok=True)
    log(f'\n===== lab.py start {time.strftime("%Y-%m-%d %H:%M:%S")}')
    R = {'measured_files': {}, 'rows': {}}
    # whole-file sizes, measured, read-only
    for key, (row, n) in ROWS.items():
        rd = os.path.join(BUILD, row)
        psz = [os.path.getsize(os.path.join(rd, 'ps', f'page{i:03d}.ps')) for i in range(n)]
        R['measured_files'][key] = dict(print_pdf=os.path.getsize(os.path.join(rd, 'print.pdf')),
                                        print_duplex_ps=os.path.getsize(os.path.join(rd, 'print-duplex.ps')),
                                        ps_pages=psz, ps_pages_sum=sum(psz), n_pages=n)
        imgs = pdf_images(os.path.join(rd, 'print.pdf'))
        R['measured_files'][key]['print_pdf_images'] = dict(count=len(imgs), total=sum(i['length'] for i in imgs),
                                                            big=[i['length'] for i in imgs if i['w'] > 1000],
                                                            small=[i['length'] for i in imgs if i['w'] <= 1000],
                                                            filters=sorted({str(i['filter']) for i in imgs}))
        log(key, 'measured', json.dumps({k: v for k, v in R['measured_files'][key].items() if k != 'ps_pages'}))
        for f in ('ps/page000.ps',):
            dst = os.path.join(S, 'src', row, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(rd, f), dst)
        for f in ('page000_gt.npy', 'manifest.json'):
            shutil.copyfile(os.path.join(BUILD, row + '-vol', f), os.path.join(S, 'src', row, f))

    jobs_pdf, jobs_ps, raw_rows = [], [], []   # (key, variant, path, note)
    pages = {}
    for key, (row, n) in ROWS.items():
        src = os.path.join(S, 'src', row, 'ps', 'page000.ps')
        prefix, blocks, suffix = parse(src)
        man = json.load(open(os.path.join(S, 'src', row, 'manifest.json')))
        gt = np.load(os.path.join(S, 'src', row, 'page000_gt.npy'))
        rr = R['rows'][key] = dict(row=row, n_pages=n, page000_ps_bytes=os.path.getsize(src), blocks=[])
        log(f'\n== (A) {key}: {len(blocks)} blocks; prefix {len(prefix)} B, suffix {len(suffix)} B')
        planes = []
        for bi, b in enumerate(blocks):
            if b['ncomp'] == 4:
                pl = [(f'{"CMYK"[c]}', b['bits'][:, :, c]) for c in range(4)]
            else:
                pl = [(b['colour'], b['bits'])]
            for nm, p in pl:
                nu = nonuniform(p)
                info = dict(block=bi, plane=nm, w=int(p.shape[1]), h=int(p.shape[0]), ink=int(p.sum()), ink_frac=round(float(p.mean()), 5),
                            nonuniform_2x2=int(nu.sum()), translate=b['translate'], scale=b['scale'], enc=b['enc'],
                            ps_data_bytes=b['data_bytes'] if b['ncomp'] == 1 else None)
                if nu.any():
                    ys, xs = np.nonzero(nu)
                    info['nonuniform_bbox_cells_xy'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
                    info['exact_at_300'] = False
                else:
                    info['exact_at_300'] = bool((np.repeat(np.repeat(down(p), 2, 0), 2, 1) == p).all())
                rr['blocks'].append(info)
                log('  plane', json.dumps(info))
                planes.append((bi, nm, p))
        # the data part and the strip
        data_blocks = [b for b in blocks if b['w'] == 4608]
        strip = [b for b in blocks if b['w'] == 56]
        assert len(strip) == 1 and strip[0]['kind'] == 'imagemask'
        strip = strip[0]
        rr['strip'] = dict(colour=strip['colour'], translate=strip['translate'], ps_block_bytes=len(strip['text']), raw_bytes=strip['raw_bytes'],
                           nonuniform_2x2=int(nonuniform(strip['bits']).sum()))
        # GT cross-check (the volume's page000_gt.npy: packed 600-dpi planes)
        if key == 'k':
            gtp = [np.unpackbits(gt, axis=1).astype(bool)]
            mine = [data_blocks[0]['bits']]
        elif key == 'cmy':
            gtp = [np.unpackbits(gt[i], axis=1).astype(bool) for i in range(3)]
            mine = [b['bits'] for b in data_blocks]
        else:
            gtp = [np.unpackbits(gt[i], axis=1).astype(bool) for i in range(3)]
            mine = [data_blocks[0]['bits'][:, :, c] for c in range(3)]
        rr['gt_equal_planes'] = [bool((a == b).all()) for a, b in zip(gtp, mine)]
        log('  GT planes equal to the decoded planes:', rr['gt_equal_planes'], 'GT shape', gt.shape)
        if key == 'cmy':
            C, M, Y = [b['bits'] for b in data_blocks]
            rr['overlap_dots'] = dict(CM=int((C & M).sum()), CY=int((C & Y).sum()), MY=int((M & Y).sum()))
            log('  overlaps', rr['overlap_dots'])
        if key == 'cmy8':
            K = data_blocks[0]['bits'][:, :, 3]
            rr['K_ink'] = int(K.sum())
        pages[key] = (prefix, blocks, suffix, data_blocks, strip, src)

    # ------------------------------------------------ (B) raw encoders per plane
    for key in ROWS:
        prefix, blocks, suffix, data_blocks, strip, src = pages[key]
        rr = R['rows'][key]
        rr['raw'] = []
        if key == 'cmy8':
            img = data_blocks[0]['bits']
            pls = [(f'{"CMYK"[c]}', img[:, :, c]) for c in range(4)]
        else:
            pls = [(b['colour'], b['bits']) for b in data_blocks]
        pls = pls + [('strip', strip['bits'])]
        for nm, p in pls:
            e = dict(plane=nm, raw600=len(pack(p)), zlib600=zlen(pack(p)), png600=png_bits(p))
            if not nonuniform(p).any():
                q = down(p)
                e.update(raw300=len(pack(q)), zlib300=zlen(pack(q)), png300=png_bits(q))
            rr['raw'].append(e)
            log(f'  (B) {key} {nm}', json.dumps(e))
        # composites
        if key == 'cmy':
            C, M, Y = [b['bits'] for b in data_blocks]
            idx = (C * 1 + M * 2 + Y * 3).astype(np.uint8)
            pal = [(255, 255, 255)] + [None] * 3
            bps = 2
        elif key == 'cmy8':
            img = data_blocks[0]['bits']
            # index = 8C + 4M + 2Y + K: the same nibble as the CMYK 1-bit sample
            idx = (img[:, :, 0] * 8 + img[:, :, 1] * 4 + img[:, :, 2] * 2 + img[:, :, 3]).astype(np.uint8)
            bps = 4
        else:
            idx = None
        if idx is not None:
            used = sorted(int(v) for v in np.unique(idx))
            rr['composite'] = dict(bps=bps, indices_used=used)
            dummy_pal = [(i * 16 % 256, i * 37 % 256, i * 91 % 256) for i in range(2 ** bps)]
            for res, a in (('600', idx), ('300', down(idx) if not nonuniform_any_idx(idx) else None)):
                if a is None:
                    continue
                rawb = pack_idx(a, bps)
                pn, depth = png_idx(a, bps, dummy_pal)
                rr['composite'][res] = dict(raw=len(rawb), zlib=zlen(rawb), png=pn, png_bitdepth=depth)
                if key == 'cmy8':
                    # check: the packed index nibbles equal the original 4-comp sample bytes (600)
                    if res == '600':
                        rr['composite']['index_bytes_equal_cmyk_samples'] = rawb == pack(img.reshape(img.shape[0], -1))
            log(f'  (B) {key} composite', json.dumps(rr['composite']))
            rr['_idx'] = idx
    # ------------------------------------------------ references renders (gate)
    refs = {}

    def mkref(key):
        refs[key] = render(pages[key][5], f'ref-{key}')
    with ThreadPoolExecutor(NTHREADS) as ex:
        list(ex.map(mkref, list(ROWS)))
    # palettes from the reference render
    for key in ('cmy', 'cmy8'):
        rr = R['rows'][key]
        idx = rr.pop('_idx')
        ref = refs[key]
        field = ref[180:180 + 6656, 176:176 + 4608]
        pal = {}
        for v in sorted(int(x) for x in np.unique(idx)):
            cols = np.unique(field[idx == v].reshape(-1, 3), axis=0)
            assert len(cols) == 1, (key, v, cols[:5])
            pal[v] = tuple(int(c) for c in cols[0])
        rr['rendered_palette'] = {str(k): v for k, v in pal.items()}
        log(f'  {key} rendered colour of each index:', pal)
        rr['_idx'] = idx
        rr['_pal'] = pal
    if True:
        rr = R['rows']['k']
        rr['_idx'] = None

    # ------------------------------------------------ build the PostScript variants
    built = {}   # key -> list of (variant, path, ll, note)
    for key in ROWS:
        prefix, blocks, suffix, data_blocks, strip, src = pages[key]
        rr = R['rows'][key]
        V = built[key] = []
        sb_orig = strip['text']

        def sblk(enc):
            return sb_orig if enc in ('a85', 'hex') else ps_mask(strip, strip['bits'], enc, f'{key}-strip-{enc}')
        if key in ('cmy', 'k'):
            ll2 = ['a85', 'a85g4'] if key == 'cmy' else ['hex', 'a85', 'a85g4']
            for enc in ll2 + ['a85flate']:
                ll = 3 if enc == 'a85flate' else 2
                for res in ('600', '300'):
                    if key == 'cmy' and enc == 'a85' and res == '600':
                        continue          # that is the current page
                    if key == 'k' and enc == 'hex' and res == '600':
                        continue          # that is the current page
                    bb = [ps_mask(b, b['bits'] if res == '600' else down(b['bits']), enc, f'{key}-{res}-{enc}-{i}')
                          for i, b in enumerate(data_blocks)]
                    p = write_page(f'{key}-masks{res}-{enc}', prefix, bb + [sblk(enc)], suffix, ll)
                    V.append((f'ps masks{res} {enc}', p, ll, ''))
        if key == 'cmy':
            idx, pal = rr['_idx'], rr['_pal']
            lut = ''.join('%02x%02x%02x' % pal[i] for i in range(4))
            cs = f'[/Indexed /DeviceRGB 3 <{lut}>]'
            for enc in ('a85', 'a85flate'):
                for res in ('600', '300'):
                    a = idx if res == '600' else down(idx)
                    h, w = a.shape
                    bb = [ps_image(data_blocks[0], cs, pack_idx(a, 2), w, h, 2, '[0 3]', enc)]
                    ll = 3 if enc == 'a85flate' else 2
                    p = write_page(f'{key}-idx{res}-{enc}', prefix, bb + [sblk(enc)], suffix, ll)
                    V.append((f'ps idx{res} {enc}', p, ll, 'Indexed DeviceRGB 2 bit'))
        if key == 'cmy8':
            img = data_blocks[0]['bits']
            idx, pal = rr['_idx'], rr['_pal']
            for enc in ('hex', 'a85', 'a85flate'):
                for res in ('600', '300'):
                    if enc == 'hex' and res == '600':
                        continue
                    a = img if res == '600' else img[0::2, 0::2]
                    h, w = a.shape[:2]
                    raw = pack(a.reshape(h, -1))
                    ll = 3 if enc == 'a85flate' else 2
                    bb = [ps_image(data_blocks[0], '/DeviceCMYK', raw, w, h, 1, '[0 1 0 1 0 1 0 1]', enc)]
                    p = write_page(f'{key}-cmyk{res}-{enc}', prefix, bb + [sblk(enc)], suffix, ll)
                    V.append((f'ps cmyk{res} {enc}', p, ll, 'DeviceCMYK 4 x 1 bit, as now'))
            lut = ''.join('%02x%02x%02x' % pal.get(i, (255, 255, 255)) for i in range(16))
            cs = f'[/Indexed /DeviceRGB 15 <{lut}>]'
            for res in ('600', '300'):
                a = idx if res == '600' else down(idx)
                h, w = a.shape
                bb = [ps_image(data_blocks[0], cs, pack_idx(a, 4), w, h, 4, '[0 15]', 'a85')]
                p = write_page(f'{key}-idxrgb{res}-a85', prefix, bb + [sb_orig], suffix, 2)
                V.append((f'ps idxrgb{res} a85', p, 2, 'Indexed DeviceRGB 4 bit, colours from the render (input to the PDF)'))
        for v in V:
            log(f'  built {key} {v[0]}: {os.path.getsize(v[1])} B')

    # ------------------------------------------------ PDFs
    pdf_jobs = []
    for key in ROWS:
        src = pages[key][5]
        P = dict(built[key] and {v[0]: v[1] for v in built[key]})
        if key in ('cmy', 'k'):
            p300 = P['ps masks300 a85']
            pdf_jobs += [(key, 'pdf masks600 ccitt (as sheets_e)', src, []),
                         (key, 'pdf masks600 flate', src, ['-dMonoImageFilter=/FlateEncode']),
                         (key, 'pdf masks300 ccitt', p300, []),
                         (key, 'pdf masks300 flate', p300, ['-dMonoImageFilter=/FlateEncode'])]
        if key == 'cmy':
            for res in ('600', '300'):
                pdf_jobs.append((key, f'pdf idx{res} flate', P[f'ps idx{res} a85'],
                                 ['-dColorImageFilter=/FlateEncode', '-dMonoImageFilter=/FlateEncode']))
        if key == 'cmy8':
            pdf_jobs += [(key, 'pdf cmyk600 (as sheets_e)', src, []),
                         (key, 'pdf cmyk600 flate', src, ['-dColorImageFilter=/FlateEncode']),
                         (key, 'pdf cmyk300 flate', P['ps cmyk300 a85'], ['-dColorImageFilter=/FlateEncode'])]
            for res in ('600', '300'):
                pdf_jobs.append((key, f'pdf idxrgb{res} flate', P[f'ps idxrgb{res} a85'], ['-dColorImageFilter=/FlateEncode']))

    def do_pdf(j):
        key, var, src, extra = j
        name = f'{key}-' + re.sub(r'[^a-z0-9]+', '-', var.lower()).strip('-')
        out = pdfwrite(src, name, extra)
        return (key, var, out, extra)
    with ThreadPoolExecutor(NTHREADS) as ex:
        pdfs = list(ex.map(do_pdf, pdf_jobs))

    # ------------------------------------------------ (C) the gate: every PS and PDF variant against the current page
    gate_items = [(key, v[0], v[1]) for key in ROWS for v in built[key]] + [(p[0], p[1], p[2]) for p in pdfs]

    def do_gate(it):
        key, var, path = it
        tag = re.sub(r'[^a-z0-9]+', '-', (key + ' ' + var).lower())
        a = render(path, tag)
        r = diff_report(refs[key], a)
        log(f'  gate {key} {var}: {r}')
        return (key, var, r)
    with ThreadPoolExecutor(NTHREADS) as ex:
        gates = {(k, v): r for k, v, r in ex.map(do_gate, gate_items)}

    # ------------------------------------------------ table
    table = []
    for key, (row, n) in ROWS.items():
        rr = R['rows'][key]
        mf = R['measured_files'][key]
        table.append(dict(row=key, variant='print.pdf now, whole file (measured)', bytes_per_page=round(mf['print_pdf'] / n),
                          whole=mf['print_pdf'], whole_kind='measured', dots='reference', note=f'{n} pages; images {mf["print_pdf_images"]["filters"]}'))
        table.append(dict(row=key, variant='print-duplex.ps now, whole file (measured)', bytes_per_page=round(mf['print_duplex_ps'] / n),
                          whole=mf['print_duplex_ps'], whole_kind='measured', dots='reference', note='LanguageLevel 2'))
        table.append(dict(row=key, variant='ps page000 now (measured)', bytes_per_page=rr['page000_ps_bytes'],
                          whole=mf['ps_pages_sum'], whole_kind='measured sum of ps/pageNNN.ps', dots='reference', note=''))
        for k2, var, path, extra in pdfs:
            if k2 != key:
                continue
            sz = os.path.getsize(path)
            im = pdf_images(path)
            g = gates[(key, var)]
            note = '; '.join(f'{i["w"]}x{i["h"]} {i["filter"]} {i["colorspace"] or ("mask" if i["imagemask"] else "")} bpc{i["bpc"]} {i["length"]} B'
                             for i in im)
            table.append(dict(row=key, variant=var, bytes_per_page=sz, whole=sz * n, whole_kind='extrapolation (page000 x pages)',
                              dots=('yes (0)' if g['n'] == 0 else f'no ({g["n"]})'), note=note + (f'; diff {g}' if g['n'] else ''),
                              images=im, gate=g))
        for var, path, ll, note in built[key]:
            sz = os.path.getsize(path)
            g = gates[(key, var)]
            table.append(dict(row=key, variant=var + f' (LL{ll})', bytes_per_page=sz, whole=sz * n, whole_kind='extrapolation (page000 x pages)',
                              dots=('yes (0)' if g['n'] == 0 else f'no ({g["n"]})'), note=note + (f'; diff {g}' if g['n'] else ''), gate=g))
        for e in rr['raw']:
            for res in ('600', '300'):
                if f'zlib{res}' in e:
                    table.append(dict(row=key, variant=f'raw {e["plane"]} {res}: zlib9 / PNG', bytes_per_page=e[f'zlib{res}'],
                                      whole=e[f'zlib{res}'] * n, whole_kind='extrapolation', dots='lossless (PNG roundtrip checked; zlib exact)',
                                      note=f'raw {e[f"raw{res}"]} B; PNG {e[f"png{res}"]} B'))
        if 'composite' in rr:
            c = rr['composite']
            for res in ('600', '300'):
                if res in c:
                    table.append(dict(row=key, variant=f'raw composite {res}: zlib9 / PNG', bytes_per_page=c[res]['zlib'], whole=c[res]['zlib'] * n,
                                      whole_kind='extrapolation', dots='lossless (PNG roundtrip checked)',
                                      note=f'{c["bps"]} bit index; raw {c[res]["raw"]} B; PNG {c[res]["png"]} B (bit depth {c[res]["png_bitdepth"]})'))
    for rr in R['rows'].values():
        rr.pop('_idx', None)
        rr.pop('_pal', None)
    R['table'] = table
    json.dump(R, open(os.path.join(S, 'results.json'), 'w'), indent=1, default=str)
    with open(os.path.join(S, 'RESULTS.md'), 'w') as f:
        f.write('# stage-5 compression lab, page000 of each row (2026-11-08)\n\n'
                'bytes per page: measured on page000; whole file: page000 x page count (an extrapolation) unless marked measured.\n'
                'dots identical: the variant rendered by gs tiff24nc at 600 dpi against the current page000.ps, differing pixels in brackets.\n\n'
                '| row | variant | bytes per page | whole file | dots identical | note |\n|---|---|---:|---:|---|---|\n')
        for t in table:
            f.write(f'| {t["row"]} | {t["variant"]} | {t["bytes_per_page"]:,} | {t["whole"]:,} ({t["whole_kind"]}) | {t["dots"]} | {t["note"]} |\n')
    log('done', time.strftime('%H:%M:%S'))


def nonuniform_any_idx(idx):
    h, w = idx.shape
    p = idx.reshape(h // 2, 2, w // 2, 2)
    return bool((p != p[:, :1, :, :1]).any())


if __name__ == '__main__':
    main()
