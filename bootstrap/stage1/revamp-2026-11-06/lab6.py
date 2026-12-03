"""lab6: line joins on the all-applied a.py (orders as the parameter o):
the whole-file code as the last self-dump entry, the input loop folded
through a boolean, the walrus in the assert, the flat walrus d().
Usage: lab6.py lab2.py a_all_param.py"""
import re
import sys

exec(open(sys.argv[1]).read().split('masks = json.load')[0])
A0 = open(sys.argv[2]).read().strip()
D0 = A0[:A0.index('\nc=open(')]
assert D0.startswith('def d(y,r,o=')
B0 = re.search(r'while n<(\d+):', A0).group(1)
E0 = int(re.search(r'c\[:(\d+)\]', A0).group(1))
assert E0 == len(D0) + 1

FLATW = '''def d(y,r,o=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while(x:=i%8)|y:
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in o]
  g=[1+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[~h]=min(c[~h]//4+2,c[~h])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]'''


def with_d(text, d_old, d_new):
    e_old, e_new = len(d_old) + 1, len(d_new) + 1
    t = text.replace(d_old, d_new, 1).replace(f'c[:{e_old}]', f'c[:{e_new}]')
    assert t.count(f'c[:{e_new}]') == 1
    return t, d_new


def dump_whole(text):
    old = 'for t in c.splitlines():print(n,f(n,t));n+=1\nprint(f(0,c))\n'
    assert text.count(old) == 1
    return text.replace(old, 'for t in c.splitlines()+[c]:print(n,f(n,t));n+=1\n')


def fold_input(text):
    old = (" s=input([n]).replace(' ','')\n if s[-4:]==f(n,s[:-4].encode()):\n  n+=1\n  for j in s[:-4]:i=32*i+m.find(j)\n")
    assert text.count(old) == 1
    return text.replace(old, " s=input([n]).replace(' ','');t=s[-4:]==f(n,s[:-4].encode());n+=t\n for j in s[:-4]*t:i=32*i+m.find(j)\n")


def walrus_assert(text):
    m = re.search(r"y=d\(i,c\)\nassert'(\w{4})'==f\(0,y\)\n", text)
    assert m
    return text.replace(m.group(0), f"assert'{m.group(1)}'==f(0,y:=d(i,c))\n")


def build_full(text, d_src, extra_dump):
    """extra_dump: self-dump entries beyond the listing's lines (1 when the
    whole file is dumped as the last entry)."""
    first = text.count('\n') + 2 + extra_dump
    bound = int(B0)
    tr = trace_fn(d_src)
    while True:
        t = text.replace(f'while n<{B0}:', f'while n<{bound}:')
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
    return t, dict(a_chars=chars, lines=t.count('\n') + 1, glyphs=len(digits), data_lines=nl,
                   total=chars + len(digits) + 4 * nl, rt=rt, bound=bound, longest=max(len(s) for s in t.split('\n')))


def row(name, text, d_src, extra):
    t, r = build_full(text, d_src, extra)
    print(f"{name:46} a.py {r['a_chars']} chars {r['lines']:2} lines (longest {r['longest']}) | glyphs {r['glyphs']} on {r['data_lines']} | TOTAL {r['total']} ({r['total'] - 2794:+d}) | rt {r['rt']} | bound {r['bound']}")
    return t


row('A  all applied, o as parameter (reference)', A0, D0, 0)
row('B  + whole-file code as the 28th dump entry', dump_whole(A0), D0, 1)
row('C  + input loop folded through a boolean', fold_input(A0), D0, 0)
row('D  + walrus in the assert', walrus_assert(A0), D0, 0)
tE = walrus_assert(fold_input(dump_whole(A0)))
row('E  B + C + D', tE, D0, 1)
tF, dF = with_d(tE, D0, FLATW)
row('F  E + flat walrus d()', tF, dF, 1)
print()
print('== the text of E')
tE_built, _ = build_full(tE, D0, 1)
for i, s in enumerate(tE_built.split('\n'), 1):
    print(f'{i:2d} {s:<70} {len(s):2d}')
open('a_joins.py', 'w').write(tE_built + '\n')

# the self-dump of E, run for real: the 28 codes and the first prompt
import subprocess, tempfile, os
with tempfile.TemporaryDirectory() as td:
    open(os.path.join(td, 'a.py'), 'w').write(tE_built + '\n')
    p = subprocess.run([sys.executable, 'a.py'], cwd=td, input='', capture_output=True, text=True, timeout=30)
    print('\n== E run with no input: last two dump lines and the prompt:', p.stdout.strip().split('\n')[-2:], '| stderr:', p.stderr.strip().split('\n')[-1][:60])
