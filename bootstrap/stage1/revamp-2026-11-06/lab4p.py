"""lab4: a.py with everything applied (Astra's nested form, ~ indexing, no
parameter, d() first with the slice from the start, the whole-file print),
measured through the loop-bound fixed point on the build of record.
Usage: lab4.py lab2.py [ORDERS]   e.g. lab4.py lab2.py 0,1,2,3,4,6"""
import re
import sys

exec(open(sys.argv[1]).read().split('masks = json.load')[0])
ORDERS = sys.argv[2] if len(sys.argv) > 2 else '0,1,2,3,4,6'
LINES = A_TEXT.split('\n')
assert LINES[2] == 'def f(t,r):' and LINES[19].startswith('for t in c.splitlines()')

D_NEW = f'''def d(y,r,o=({ORDERS})):
 m,s,u,i=len(r),0,{{}},0
 while y:
  for x in range(8):
   z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in o]
   g=[1+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
   if m>i:h=r[i]>>7-x&1
   else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
   for c in z:c[h]+=1;c[~h]=min(c[~h]//4+2,c[~h])
   s+=s+h
  i+=1
 return s.to_bytes(i)[m:]'''
E = len(D_NEW) + 1
rest = [LINES[0], LINES[1]] + LINES[2:5] + [LINES[19], 'print(f(0,c))'] + LINES[20:]
text = D_NEW + '\n' + '\n'.join(rest)
text = text.replace(f'c[39:{SL}]', f'c[:{E}]')
assert text.count(f'c[:{E}]') == 1 and text.encode()[:E] == (D_NEW + '\n').encode()


def build_full(text, d_src):
    first = text.count('\n') + 2
    bound = int(BOUND0)
    tr = trace_fn(d_src)
    while True:
        t = text.replace(f'while n<{BOUND0}:', f'while n<{bound}:')
        prim = t.encode()
        x = encode(tr(READER, prim))
        digits, v = '', x
        while v:
            v, dg = divmod(v, 32)
            digits = ALPHA[dg] + digits
        nl = -(-len(digits) // 60)
        if first + nl == bound:
            break
        bound = first + nl
    ns = {}
    exec(d_src, ns)
    rt = ns['d'](x, prim) == READER
    chars = len(t) - t.count('\n')
    return t, dict(a_chars=chars, lines=t.count('\n') + 1, bits=x.bit_length(), glyphs=len(digits),
                   data_lines=nl, total=chars + len(digits) + 4 * nl, rt=rt, bound=bound, x=x)


def check(t, r):
    for x in r:
        t = (x + t) * 1000003
    return ''.join(ALPHA[t >> q & 31] for q in (15, 10, 5, 0))


t, r = build_full(text, D_NEW)
print(f"a.py with everything applied, orders ({ORDERS}): {r['a_chars']} chars, {r['lines']} lines; data {r['glyphs']} glyphs on "
      f"{r['data_lines']} lines; TYPED TOTAL {r['total']} ({r['total'] - BASE:+d} against 2,794); round trip {r['rt']}; "
      f"bound {r['bound']}, slice c[:{E}], d() {len(D_NEW.replace(chr(10), ''))} chars / {D_NEW.count(chr(10)) + 1} lines")
print(f"whole-file code f(0,c) = {check(0, t.encode())}; longest line {max(len(s) for s in t.split(chr(10)))}")
print()
for i, s in enumerate(t.split('\n'), 1):
    print(f'{i:2d} {s:<70} {len(s):2d}')
open('a_all_param.py', 'w').write(t + '\n')
import os
os.makedirs('orders', exist_ok=True)
open('orders/reader.bin', 'wb').write(READER)
open('orders/b_new.py', 'wb').write((D_NEW + '\n').encode() + READER)
print('wrote a_all_param.py, orders/reader.bin (%d B), orders/b_new.py (%d B)' % (len(READER), len(D_NEW) + 1 + len(READER)))
