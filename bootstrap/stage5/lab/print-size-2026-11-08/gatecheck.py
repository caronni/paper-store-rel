# sanity of the gate: the reference renders carry ink in the expected colours, and a one-cell change is caught
import importlib.util as u, os, numpy as np, re
sp = u.spec_from_file_location('lab', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab.py')); L = u.module_from_spec(sp); sp.loader.exec_module(L)
for key, (row, n) in L.ROWS.items():
    src = os.path.join(L.S, 'src', row, 'ps', 'page000.ps')
    ref = L.render(src, f'chk-ref-{key}')
    cols, cnt = np.unique(ref.reshape(-1, 3), axis=0, return_counts=True)
    L.log(f'check {key}: render shape {ref.shape}, colours', [(tuple(int(x) for x in c), int(k)) for c, k in zip(cols, cnt)][:12])
    # perturb: one 2x2 cell flipped in the first data plane of the 300-dpi a85 variant (cmy, k) or cmyk300 a85 (cmy8)
    prefix, blocks, suffix = L.parse(src)
    b = blocks[0]
    if b['ncomp'] == 1:
        q = L.down(b['bits']); q[1000, 1000] = ~q[1000, 1000]
        bb = [L.ps_mask(b, q, 'a85flate', 'chk')] + [x['text'] for x in blocks[1:]]
    else:
        q = b['bits'][0::2, 0::2].copy(); q[1000, 1000, 0] = ~q[1000, 1000, 0]
        bb = [L.ps_image(b, '/DeviceCMYK', L.pack(q.reshape(q.shape[0], -1)), q.shape[1], q.shape[0], 1, '[0 1 0 1 0 1 0 1]', 'a85flate')] + [x['text'] for x in blocks[1:]]
    p = L.write_page(f'chk-{key}-perturbed', prefix, bb, suffix, 3)
    a = L.render(p, f'chk-pert-{key}')
    L.log(f'check {key}: perturbed one cell at cell (1000,1000) ->', L.diff_report(ref, a), '(expect 4 pixels at x 2176..2177, y 2180..2181)')
    os.remove(p)
