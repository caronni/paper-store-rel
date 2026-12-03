# cmy gate sensitivity: flip a cell that is white in all three planes (the first try flipped C under a later M or Y cell, hidden by painting order)
import importlib.util as u, os, numpy as np
sp = u.spec_from_file_location('lab', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab.py')); L = u.module_from_spec(sp); sp.loader.exec_module(L)
row = L.ROWS['cmy'][0]
src = os.path.join(L.S, 'src', row, 'ps', 'page000.ps')
prefix, blocks, suffix = L.parse(src)
qs = [L.down(b['bits']) for b in blocks[:3]]
white = ~(qs[0] | qs[1] | qs[2])
y, x = [int(v) for v in np.argwhere(white[1000:, 1000:])[0] + 1000]
L.log('check cmy: cell (row, col)', (y, x), 'is white in all planes; C at the earlier cell (1000,1000):', [bool(q[1000, 1000]) for q in qs])
qs[0][y, x] = True
bb = [L.ps_mask(b, q, 'a85flate', f'chk{i}') for i, (b, q) in enumerate(zip(blocks[:3], qs))] + [blocks[3]['text']]
p = L.write_page('chk-cmy-perturbed', prefix, bb, suffix, 3)
ref = L.render(src, 'chk2-ref'); a = L.render(p, 'chk2-pert')
L.log('check cmy: one white cell made C ->', L.diff_report(ref, a), f'(expect 4 pixels at x {176 + 2 * x}.., y {180 + 2 * y}..)')
os.remove(p)
