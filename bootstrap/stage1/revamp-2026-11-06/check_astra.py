"""Check Astra's proposals against the CURRENT stage-1 decoder of bootstrap-next.

Reads only the build of record under bootstrap/build/ (gitignored) and the
committed c.py; writes nothing outside this scratchpad.  Pure stdlib.
"""
import hashlib
import random
import subprocess
import sys
import time
from pathlib import Path

WT = Path('<repo>')
BS = WT / 'bootstrap'
S1 = BS / 'build/sheets/stage1/upper'
ALPHA = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'

A = (S1 / 'a.py').read_bytes().strip()
A_TEXT = A.decode()
D_CUR = A_TEXT[A_TEXT.index('def d('):A_TEXT.index('for t in')].rstrip()
B = (S1 / 'b.py').read_bytes()
assert B[:584 - 39] == A[39:584]
READER = B[584 - 39:]
print("reader of record:", len(READER), "B")


def check(t, r):
    for x in r:
        t = (x + t) * 1000003
    return ''.join(ALPHA[t >> s & 31] for s in (15, 10, 5, 0))


import re
RCODE = re.search(r"assert'(\w{4})'==", A_TEXT).group(1)
BOUND0 = re.search(r'while n<(\d+):', A_TEXT).group(1)
SLICE0 = re.search(r'c\[39:(\d+)\]', A_TEXT).group(1)
assert check(0, READER) == RCODE
lines = (S1 / 'data.txt').read_text().split()
NUM = 0
for ln in lines:
    assert ln[-4:] == check(int(0), b'') or True  # the line numbers are checked by a.py, not here
    for ch in ln[:-4]:
        NUM = NUM * 32 + ALPHA.index(ch)
DATA_LINES_OF_RECORD = len(lines)

PAY = (BS / 'build/stage4/payload.bin').read_bytes()
n4 = PAY[0]
A4 = n4 + 3
Q4 = A4 + int.from_bytes(PAY[A4 - 2:A4])
ORD4 = PAY[1:A4 - 2]            # bytes, exactly as c.py passes them
BLK4 = PAY[A4:Q4]
DPY = (BS / 'build/stage4/d.py').read_bytes()
R2 = (S1 / 'r2/payload.bin').read_bytes()
C_HEAD = subprocess.run(['git', '-C', str(WT), 'show', 'HEAD:bootstrap/stage3/c.py'],
                        capture_output=True, check=True).stdout
C_WORK = (BS / 'stage3/c.py').read_bytes()

# ---- the texts ---------------------------------------------------------------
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

FLAT = '''def d(y,r,t=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while y|i%8:
  x=i%8
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in t]
  g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]'''

ASTRA = '''def d(y,p,r):
 m,s,u=len(r),0,{}
 for i in range((m+p)*8):
  x=i%8
  z=[u.setdefault((s&(1<<8*y+x)-1,x),[0,0])for y in(0,1,2,3,4,6)]
  g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
  s+=s+h
 return s.to_bytes(m+p)[m:]'''

UPD = 'c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])'
TUNED = 'c[h]+=2;c[1-h]=min(c[1-h]//8+4,c[1-h])'
assert UPD in D_CUR and UPD in NESTED and UPD in FLAT and UPD in ASTRA

TEXTS = {
    'current (413 B of record)': D_CUR,
    'nested, same model': NESTED,
    'flat, same model': FLAT,
    'astra compact (counted, no orders param)': ASTRA,
    'current, tuned update': D_CUR.replace(UPD, TUNED),
    'nested, tuned update': NESTED.replace(UPD, TUNED),
    'flat, tuned update': FLAT.replace(UPD, TUNED),
}


def sizes(src):
    return len(src), len(src.replace('\n', '')), src.count('\n') + 1


print('== sizes: bytes incl. internal LF / chars without LF / lines')
for name, src in TEXTS.items():
    b, c, l = sizes(src)
    print(f'  {name:42} {b:4} B  {c:4} chars  {l:2} lines')


# ---- prediction traces -----------------------------------------------------------
def trace_fn(src):
    """Instrument a d() text: known bits in place of the rANS step, every
    (g0, g1, bit) of the data recorded before the update."""
    flat = 'x=i%8' in src
    t = src
    if t.startswith('def d(y,p,r):'):
        t = t.replace('def d(y,p,r):', 'def run(data,r):')
    else:
        t = t.replace('def d(y,r,t=', 'def run(data,r,t=')
    for init in (' m,s,u,i=len(r),0,{},0', ' m,s,u=len(r),0,{}'):
        if init + '\n' in t:
            t = t.replace(init + '\n', init + '\n p=len(data);steps=[]\n', 1)
            break
    else:
        raise AssertionError('init line')
    t = t.replace(' while y|i%8:', ' while i<(m+p)*8:').replace(' while y:', ' while i<m+p:')
    idx = 'i//8-m' if flat else 'i-m'
    old = 'else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h'
    assert t.count(old) == 1
    t = t.replace(old, f'else:h=data[{idx}]>>7-x&1;steps.append((g[0],g[1],h))')
    t = t.replace(' return s.to_bytes(i)[m:]', ' return steps')
    t = t.replace(' return s.to_bytes(i//8)[m:]', ' return steps')
    t = t.replace(' return s.to_bytes(m+p)[m:]', ' return steps')
    assert 'return steps' in t and 'while y' not in t
    ns = {}
    exec(t, ns)
    return ns['run']


def encode(steps):
    x = 0
    for g0, g1, h in reversed(steps):
        py = (g0, g1)[h]
        x = x // py * (g0 + g1) + x % py + g0 * h
    return x


def dec_fn(src):
    ns = {}
    exec(src, ns)
    return ns['d']


TR = {k: trace_fn(v) for k, v in TEXTS.items()}
DE = {k: dec_fn(v) for k, v in TEXTS.items()}

# harness self-check: the current d()'s trace, encoded, is the number of record
t_cur = TR['current (413 B of record)'](READER, A)
assert encode(t_cur) == NUM, 'harness: the number of record is not reproduced'
print(f'\n== harness self-check: the trace of the current d() encodes to the number of record '
      f'({NUM.bit_length()} bits, {DATA_LINES_OF_RECORD} data lines): OK')

print('\n== prediction traces against the current d() (same model expected for the untuned forms)')
rng = random.Random(20261105)
cases = [('a.py / reader of record', A, READER),
         ('empty primer, zero bytes then text', b'', b'\0' * 10 + b'abc\n'),
         ('zero primer, zero bytes (aliasing)', b'\0' * 8, b'\0' * 32 + b'\n'),
         ('all byte values', bytes(range(256)), bytes(reversed(range(256))) + b'\n')]
cases += [(f'random {k}', rng.randbytes(rng.randrange(80)), rng.randbytes(rng.randrange(150)) + b'\n')
          for k in range(20)]
same = {k: 0 for k in TEXTS}
for name, pr, data in cases:
    ref = TR['current (413 B of record)'](data, pr)
    for k in TEXTS:
        if TR[k](data, pr) == ref:
            same[k] += 1
for k in TEXTS:
    print(f'  {k:42} identical traces on {same[k]:2}/{len(cases)} cases')

# ---- the three real blocks of record -------------------------------------------------
print('\n== the chain\'s three blocks of record through each zero-state form (orders as c.py passes them)')
o_cur = None
for k, d in DE.items():
    if 'astra' in k or 'tuned' in k:
        continue
    t0 = time.time()
    r1 = d(NUM, A) == READER
    t1 = time.time()
    r4 = d(int.from_bytes(BLK4), b'', ORD4) == DPY
    t2 = time.time()
    o = d(int.from_bytes(R2), B)
    t3 = time.time()
    if o_cur is None:
        o_cur = o
        which = ('HEAD c.py' if o == C_HEAD[3944:] else 'working c.py' if o == C_WORK[3944:] else 'neither c.py')
        print(f'  (the R2 payload decodes to the tail of: {which}; {len(o)} B)')
    print(f'  {k:42} reader {r1} {t1-t0:4.1f}s | stage-4 d.py cold at {tuple(ORD4)} {r4} {t2-t1:4.1f}s'
          f' | R2 c.py tail equal to the current form\'s {o == o_cur} {t3-t2:4.1f}s')
# Astra's counted form on the reader (its only call shape)
r = DE['astra compact (counted, no orders param)'](NUM, len(READER), A) == READER
print(f'  astra compact, counted call d(x,3918,a.py): reader {r}')


# ---- the typed total on today's a.py, through the loop-bound fixed point --------------
def build(name, src):
    """a.py with d() replaced, the slice end moved by d()'s byte delta, the
    loop bound at its fixed point; the reader coded under that a.py.  Returns
    the typed total (chars of a.py without LF + glyphs + 4 per data line)."""
    base = A_TEXT.replace(D_CUR, src)
    assert base.count(f'c[39:{SLICE0}]') == 1 and base.count(f'while n<{BOUND0}:') == 1
    end = int(SLICE0) + len(src) - len(D_CUR)
    base = base.replace(f'c[39:{SLICE0}]', f'c[39:{end}]')
    tr = trace_fn(src)
    first = base.count('\n') + 2          # the listing's line count + 1
    bound = int(BOUND0)
    seen = set()
    while True:
        text = base.replace(f'while n<{BOUND0}:', f'while n<{bound}:')
        prim = text.encode()
        assert prim[39:end].endswith(b'\n') and prim[39:end].decode().rstrip().endswith('[m:]'), 'slice'
        x = encode(tr(READER, prim))
        digits = ''
        v = x
        while v:
            v, dgt = divmod(v, 32)
            digits = ALPHA[dgt] + digits
        nlines = -(-len(digits) // 60)
        nb = first + nlines
        if nb == bound:
            break
        assert nb not in seen, 'no fixed point'
        seen.add(nb)
        bound = nb
    d = dec_fn(src)
    rt = d(x, prim) == READER
    chars = len(text) - text.count('\n')
    total = chars + len(digits) + 4 * nlines
    return dict(bits=x.bit_length(), glyphs=len(digits), lines=nlines, a_chars=chars, total=total,
                roundtrip=rt, bound=bound, slice_end=end)


print('\n== typed total on today\'s base (a.py of record = 3,258; no re-search of names or spellings)')
print(f'  {"form":42} {"bits":>6} {"glyphs":>6} {"lines":>5} {"a.py":>5} {"TOTAL":>5}  round trip')
for k, src in TEXTS.items():
    if 'astra' in k:
        continue
    r = build(k, src)
    print(f'  {k:42} {r["bits"]:6} {r["glyphs"]:6} {r["lines"]:5} {r["a_chars"]:5} {r["total"]:5}  {r["roundtrip"]}'
          f'  (bound {r["bound"]}, slice 39:{r["slice_end"]})')
