"""Combinations of Astra's bit-level history with the Crinkler masks, and the
further spellings, measured on the build of record through the loop-bound
fixed point (the trace of d() encoded, the number's base-32 digits, the
bound re-baked).  Usage: lab2.py MASKS.json  (the subset bits found by the
stage-2 lab's greedy on today's b.py, one list per case).  Read-only on the
tree."""
import json
import re
import sys
import time
from pathlib import Path

WT = Path('bootstrap')
S1 = WT / 'build/sheets/stage1/upper'
ALPHA = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
A = (S1 / 'a.py').read_bytes().strip()
A_TEXT = A.decode()
B = (S1 / 'b.py').read_bytes()
SL = int(re.search(r'c\[39:(\d+)\]', A_TEXT).group(1))
BOUND0 = re.search(r'while n<(\d+):', A_TEXT).group(1)
READER = B[SL - 39:]
D_CUR = A_TEXT[A_TEXT.index('def d('):A_TEXT.index('for t in')].rstrip()
BASE = 2794
NUM = 0
for ln in (S1 / 'data.txt').read_text().split():
    for ch in ln[:-4]:
        NUM = NUM * 32 + ALPHA.index(ch)


def mask_of_bits(s):
    return sum(255 << 8 * i for i in range(40) if s >> i & 1)


def lit(v):
    """The shortest spelling of an integer literal in the typed subset."""
    c = [str(v), hex(v)]
    for k in range(1, 80):
        if 2 ** k == v:
            c.append(f'2**{k}')
        if 2 ** k - 1 == v:
            c.append(f'2**{k}-1')
        if 2 ** k + 1 == v:
            c.append(f'2**{k}+1')
    return min(c, key=len)


NESTED = '''def d(y,r,t=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while y:
  for x in range(8):
   z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in t]
   g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
   if m>i:h=r[i]>>7-x&1
   else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
   for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
   s+=s+h
  i+=1
 return s.to_bytes(i)[m:]'''
FLATW = '''def d(y,r,t=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while(x:=i%8)|y:
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in t]
  g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]'''


def sub(src, pairs):
    for old, new in pairs:
        assert src.count(old) >= 1, old
        src = src.replace(old, new)
    return src


def tilde(src):
    return sub(src, [('c[y^1]', 'c[~y]'), ('c[1-h]', 'c[~h]')])


def pct_orders(src):
    return sub(src, [('(s&(1<<8*q+x)-1,x)', '(s%(1<<8*q+x),x)')])


def masks_byte(src, M):
    """today's form: the literal masks in the signature, the masks line gone."""
    sig = 'def d(y,r,o=(' + ','.join(lit(v) for v in M) + ')):'
    return sig + '\n' + src.split('\n', 2)[2]


def masks_bit(src, M, pct=False):
    """Astra's form: the masks stored as mask+1, the key (s&(q<<x)-1,x) or (s%(q<<x),x)."""
    N = [v + 1 for v in M]
    sig = 'def d(y,r,o=(' + ','.join(lit(v) for v in N) + ')):'
    key = '(s%(q<<x),x)' if pct else '(s&(q<<x)-1,x)'
    body = src.split('\n', 1)[1]
    body = sub(body, [('(s&(1<<8*q+x)-1,x)', key), ('for q in t]', 'for q in o]')])
    return sig + '\n' + body


def noparam(src):
    m = re.match(r'def d\(y,r,[to]=\((.*)\)\):', src)
    tup = m.group(1)
    src = src.replace(m.group(0), 'def d(y,r):', 1)
    return sub(src, [(')for q in t]', f')for q in({tup})]')]) if 'for q in t]' in src else sub(src, [(')for q in o]', f')for q in({tup})]')])


def trace_fn(src):
    t = src.replace('def d(y,r', 'def run(data,r', 1)
    t = t.replace(' m,s,u,i=len(r),0,{},0\n', ' m,s,u,i=len(r),0,{},0\n p=len(data);steps=[]\n', 1)
    flat = 'i//8' in t
    t = t.replace(' while(x:=i%8)|y:\n', ' while i<(m+p)*8:\n  x=i%8\n').replace(' while y|i%8:', ' while i<(m+p)*8:')
    t = t.replace(' while y:', ' while i<m+p:')
    old = 'else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h'
    assert t.count(old) == 1
    t = t.replace(old, f'else:h=data[{"i//8-m" if flat else "i-m"}]>>7-x&1;steps.append((g[0],g[1],h))')
    t = t.replace(' return s.to_bytes(i)[m:]', ' return steps').replace(' return s.to_bytes(i//8)[m:]', ' return steps')
    assert 'return steps' in t and 'while y' not in t, t
    ns = {}
    exec(t, ns)
    return ns['run']


def encode(steps):
    x = 0
    for g0, g1, h in reversed(steps):
        py = (g0, g1)[h]
        x = x // py * (g0 + g1) + x % py + g0 * h
    return x


def build(src):
    base = A_TEXT.replace(D_CUR, src)
    end = SL + len(src) - len(D_CUR)
    base = base.replace(f'c[39:{SL}]', f'c[39:{end}]')
    tr = trace_fn(src)
    first = base.count('\n') + 2
    bound = int(BOUND0)
    while True:
        text = base.replace(f'while n<{BOUND0}:', f'while n<{bound}:')
        prim = text.encode()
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
    exec(src, ns)
    rt = ns['d'](x, prim) == READER
    chars = len(text) - text.count('\n')
    return dict(d_chars=len(src.replace('\n', '')), d_lines=src.count('\n') + 1, a_chars=chars, bits=x.bit_length(),
                glyphs=len(digits), lines=nl, total=chars + len(digits) + 4 * nl, rt=rt)


def row(name, src):
    r = build(src)
    print(f'{name:52} d() {r["d_chars"]:3} chars {r["d_lines"]:2} lines | a.py {r["a_chars"]:3} | glyphs {r["glyphs"]} on {r["lines"]}'
          f' | TOTAL {r["total"]} ({r["total"] - BASE:+d}) | rt {r["rt"]}')
    return r


masks = json.load(open(sys.argv[1]))
M = [mask_of_bits(s) for s in masks['upper']]
print('masks on today\'s b.py (upper), bytes back per position:',
      [[i + 1 for i in range(40) if s >> i & 1] for s in masks['upper']])
print('as literals M  :', ','.join(lit(v) for v in M))
print('as literals M+1:', ','.join(lit(v + 1) for v in M))
print()
row('V0 today', D_CUR)
row('V1 today + masks (literal signature)', masks_byte(D_CUR, M))
row('V2 Astra nested, orders, & key', NESTED)
row('V3 Astra nested + masks as M+1, (s&(q<<x)-1,x)', masks_bit(NESTED, M))
row('V4 Astra nested + masks as M+1, (s%(q<<x),x)', masks_bit(NESTED, M, pct=True))
row('V5 Astra nested, orders, % key', pct_orders(NESTED))
row('V6 Astra flat walrus, orders, & key', FLATW)
row('V7 Astra flat walrus, orders, % key', pct_orders(FLATW))
row('V8 Astra nested, orders, ~ indexing', tilde(NESTED))
row('V9 Astra nested, orders, no parameter', noparam(NESTED))
row('V10 nested, orders: % + ~ + no parameter', noparam(tilde(pct_orders(NESTED))))
row('V11 flat walrus, orders: % + ~ + no parameter', noparam(tilde(pct_orders(FLATW))))
row('V12 nested + masks M+1 (%): ~ + no parameter', noparam(tilde(masks_bit(NESTED, M, pct=True))))
row('V13 flat walrus + masks M+1 (%): ~ + no parameter', noparam(tilde(masks_bit(FLATW, M, pct=True))))

# the time of the % spelling on the R2 payload of record (the biggest block)
ns = {}
exec(pct_orders(NESTED), ns)
R2 = (S1 / 'r2/payload.bin').read_bytes()
t0 = time.time()
o = ns['d'](int.from_bytes(R2), B)
t1 = time.time()
nsc = {}
exec(D_CUR, nsc)
same = o == nsc['d'](int.from_bytes(R2), B)
t2 = time.time()
print(f'\nR2 payload decode: % key {t1 - t0:.1f} s, today\'s d() {t2 - t1:.1f} s, same output {same}')
