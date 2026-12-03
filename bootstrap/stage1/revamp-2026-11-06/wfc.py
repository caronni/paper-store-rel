"""Whole-file check constructions and d()-first, measured on today's a.py
of record through the loop-bound fixed point (the same harness as
check_astra.py: the trace of d() encoded, the number's base-32 digits, the
bound re-baked until it holds).  Read-only on the tree."""
import re
from pathlib import Path

S1 = Path('bootstrap/build/sheets/stage1/upper')
ALPHA = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
A = (S1 / 'a.py').read_bytes().strip()
A_TEXT = A.decode()
B = (S1 / 'b.py').read_bytes()
SLICE0 = int(re.search(r'c\[39:(\d+)\]', A_TEXT).group(1))
BOUND0 = re.search(r'while n<(\d+):', A_TEXT).group(1)
READER = B[SLICE0 - 39:]
D_CUR = A_TEXT[A_TEXT.index('def d('):A_TEXT.index('for t in')].rstrip()
LINES = A_TEXT.split('\n')
assert len(LINES) == 28


def check(t, r):
    for x in r:
        t = (x + t) * 1000003
    return ''.join(ALPHA[t >> s & 31] for s in (15, 10, 5, 0))


def trace_fn(src):
    t = src.replace('def d(y,r,', 'def run(data,r,', 1)
    t = t.replace(' m,s,u,i=len(r),0,{},0\n', ' m,s,u,i=len(r),0,{},0\n p=len(data);steps=[]\n', 1)
    t = t.replace(' while y:', ' while i<m+p:')
    old = 'else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h'
    assert t.count(old) == 1
    t = t.replace(old, 'else:h=data[i-m]>>7-x&1;steps.append((g[0],g[1],h))')
    t = t.replace(' return s.to_bytes(i)[m:]', ' return steps')
    ns = {}
    exec(t, ns)
    return ns['run']


def encode(steps):
    x = 0
    for g0, g1, h in reversed(steps):
        py = (g0, g1)[h]
        x = x // py * (g0 + g1) + x % py + g0 * h
    return x


TR = trace_fn(D_CUR)
NS = {}
exec(D_CUR, NS)
DEC = NS['d']


def build(text):
    """text: a complete a.py with d() unchanged, its slice already right and
    'while n<BOUND0:' still in it.  Returns the measurement dict."""
    first = text.count('\n') + 2
    bound = int(BOUND0)
    seen = set()
    while True:
        t = text.replace(f'while n<{BOUND0}:', f'while n<{bound}:')
        prim = t.encode()
        x = encode(TR(READER, prim))
        digits, v = '', x
        while v:
            v, dg = divmod(v, 32)
            digits = ALPHA[dg] + digits
        nl = -(-len(digits) // 60)
        if first + nl == bound:
            break
        assert nb_ok(bound, seen)
        seen.add(bound)
        bound = first + nl
    rt = DEC(x, prim) == READER
    chars = len(t) - t.count('\n')
    return dict(a_chars=chars, lines=t.count('\n') + 1, bits=x.bit_length(), glyphs=len(digits),
                data_lines=nl, total=chars + len(digits) + 4 * nl, roundtrip=rt, bound=bound, text=t)


def nb_ok(b, seen):
    return b not in seen


def run_variant(name, text, extra_check=None):
    r = build(text)
    note = extra_check(r['text']) if extra_check else ''
    print(f'{name:44} a.py {r["a_chars"]:3} chars {r["lines"]:2} lines | glyphs {r["glyphs"]} on {r["data_lines"]} lines'
          f' | TOTAL {r["total"]} ({r["total"] - 2845:+d}) | round trip {r["roundtrip"]} {note}')
    return r


ALPHA_LINE = LINES[1]
LOOP = LINES[19]
assert LOOP.startswith('for t in c.splitlines()')
assert LINES[2] == 'def f(t,r):'

# V0 today
run_variant('V0 today', A_TEXT)

# V1 the whole-file code on its own line after the self-dump
t = '\n'.join(LINES[:20] + ['print(f(0,c))'] + LINES[20:])
r1 = run_variant('V1 print(f(0,c)) after the dump  (+13)', t,
                 lambda tt: f'| prints {check(0, tt.encode())}')

# V1b numbered like the lines: print(n,f(0,c))
t = '\n'.join(LINES[:20] + ['print(n,f(0,c))'] + LINES[20:])
run_variant('V1b print(n,f(0,c))             (+15)', t)

# V2 chained through the text so far: each code over c[:j]
t = '\n'.join([LINES[0], ALPHA_LINE.replace('i,m,n=0,', 'i,m,n,j=0,').replace(",1", ",1,0")] + LINES[2:19]
              + ["for t in c.splitlines():j+=len(t)+1;print(n,f(n,c[:j]));n+=1"] + LINES[20:])
assert "i,m,n,j=0,'0123456789ABCDEFGHJKMNPQRSTVWXYZ',1,0" in t
run_variant('V2 chain by prefix c[:j]         (+20)', t)

# V3 chained through f's final state kept in a global q, the seed of the next line
f3 = ['def f(t,r):', ' global q', ' for x in r:t=(x+t)*1000003', ' q=t', LINES[4]]
t = '\n'.join([LINES[0], ALPHA_LINE.replace('i,m,n=0,', 'i,m,n,q=0,').replace(",1", ",1,0")] + f3 + LINES[5:19]
              + ["for t in c.splitlines():print(n,f(q,t));n+=1"] + LINES[20:])
run_variant('V3 chain by the seed q (global)  (+17)', t)

# V4 the owner's: g accumulates the codes, each code over the line plus all codes so far
t = '\n'.join([LINES[0], ALPHA_LINE.replace('i,m,n=0,', 'i,m,n,g=0,').replace(",1", ",1,''")] + LINES[2:19]
              + ["for t in c.splitlines():g+=f(n,t+g.encode());print(n,g[-4:]);n+=1"] + LINES[20:])
run_variant("V4 owner's chain through the codes (+26)", t)

# V5 d() first, the slice from the start: c[:E]
d_lines = LINES[5:19]
rest = [LINES[0], LINES[1]] + LINES[2:5] + LINES[19:]
t = '\n'.join(d_lines + rest)
E = len('\n'.join(d_lines)) + 1
t = t.replace(f'c[39:{SLICE0}]', f'c[:{E}]')
assert t.count(f'c[:{E}]') == 1
r5 = run_variant(f'V5 d() first, slice c[:{E}]      (-2)', t,
                 lambda tt: f"| b.py would be {E + len(READER)} B (today {len(B)})")
# sanity: the slice is exactly d's text plus its newline
assert t.encode()[:E] == ('\n'.join(d_lines) + '\n').encode()

# V6 d() first + the whole-file print
t6 = t.split('\n')
k = [i for i, s in enumerate(t6) if s.startswith('for t in c.splitlines()')][0]
t6 = '\n'.join(t6[:k + 1] + ['print(f(0,c))'] + t6[k + 1:])
run_variant('V6 = V5 + V1                      (+11)', t6)
