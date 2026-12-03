# cmy8 add-on: the composite as [/Indexed /DeviceCMYK 15 <lut>] (index = 8C+4M+2Y+K, so the sample nibbles equal the
# current DeviceCMYK image's), PS (LL2 a85, LL3 a85flate) and pdfwrite PDF, 600 and 300, each gated against page000.ps
import importlib.util as u, os, json, numpy as np
sp = u.spec_from_file_location('lab', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab.py')); L = u.module_from_spec(sp); sp.loader.exec_module(L)
row, n = L.ROWS['cmy8']
src = os.path.join(L.S, 'src', row, 'ps', 'page000.ps')
prefix, blocks, suffix = L.parse(src)
img, strip = blocks[0]['bits'], blocks[1]
idx = (img[:, :, 0] * 8 + img[:, :, 1] * 4 + img[:, :, 2] * 2 + img[:, :, 3]).astype(np.uint8)
lut = ''.join('%02x%02x%02x%02x' % tuple(255 * ((i >> s) & 1) for s in (3, 2, 1, 0)) for i in range(16))
cs = f'[/Indexed /DeviceCMYK 15 <{lut}>]'
ref = L.render(src, 'lab2-ref')
out = []
for res in ('600', '300'):
    a = idx if res == '600' else L.down(idx)
    h, w = a.shape
    for enc, ll in (('a85', 2), ('a85flate', 3)):
        sb = strip['text'] if enc == 'a85' else L.ps_mask(strip, strip['bits'], enc, 'lab2-strip')
        p = L.write_page(f'cmy8-idxcmyk{res}-{enc}', prefix, [L.ps_image(blocks[0], cs, L.pack_idx(a, 4), w, h, 4, '[0 15]', enc), sb], suffix, ll)
        g = L.diff_report(ref, L.render(p, f'lab2-{res}-{enc}'))
        out.append(dict(variant=f'ps idxcmyk{res} {enc} (LL{ll})', bytes=os.path.getsize(p), whole=os.path.getsize(p) * n, gate=g))
        L.log('lab2', out[-1])
        if enc == 'a85':
            pdf = L.pdfwrite(p, f'cmy8-pdf-idxcmyk{res}-flate', ['-dColorImageFilter=/FlateEncode'])
            g = L.diff_report(ref, L.render(pdf, f'lab2-pdf-{res}'))
            out.append(dict(variant=f'pdf idxcmyk{res} flate', bytes=os.path.getsize(pdf), whole=os.path.getsize(pdf) * n, gate=g, images=L.pdf_images(pdf)))
            L.log('lab2', out[-1])
json.dump(out, open(os.path.join(L.S, 'results-lab2.json'), 'w'), indent=1)
