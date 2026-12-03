"""peek.py -- print the head of a group's sample and the file list it is made of (lab helper)."""
import sys
from bootstrap.stage5 import corpus

g = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
off = int(sys.argv[3]) if len(sys.argv) > 3 else 0
s = corpus.sample(g, off + n)
print(s[off:off + n].decode('utf-8', 'replace'))
tot = 0
for p in corpus.groups()[g]:
    sz = len(corpus.content(p))
    print(f'{tot:>10,d} {sz:>10,d} {p}')
    tot += sz
    if tot > (1 << 20):
        break
