"""stream_r2-strtab-b.py -- arm strtab (round 2), variant b: only literals that occur twice or more (singletons stay in place), table at the end, ids in first-occurrence order.
Every STRING token of every .py file (Python's tokenize; f-strings, which are
FSTRING_* tokens, stay in place) is cut out by its exact source bytes and
replaced by a 2-byte id k: bytes 0x80 + k // 128, 0x80 + k % 128 (both >=
0x80, so no NUL and no ASCII); every other byte >= 0x7F of the stream (table,
.py, JSON, the rest) is escaped as 0x7F + byte.  The literals, NUL-separated,
go at the end (the stream holds no NUL, proven in stream()).  tmpl_r2-strtab-a.py's
inv() undoes it exactly."""
import io
import os
import re
import sys
import tokenize
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402

REPEATED_ONLY, HEAD, FREQ = True, False, False


def esc(d):
    return re.sub(rb'[\x7f-\xff]', lambda m: b'\x7f' + m[0], d)


def spans(data):
    """(start, end) byte offsets of every STRING token of one .py file."""
    text = data.decode('utf-8')
    lines = text.splitlines(keepends=True)
    off, o = [], 0
    for ln in lines:
        off.append(o)
        o += len(ln)
    out = []
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type == tokenize.STRING:
            (r0, c0), (r1, c1) = t.start, t.end
            a, b = off[r0 - 1] + c0, off[r1 - 1] + c1
            assert text[a:b] == t.string
            out.append((len(text[:a].encode()), len(text[:b].encode())))
    return out


def stream(tree, paths):
    datas = [open(os.path.join(tree, p), 'rb').read() for p in paths]
    table = ''.join('%s\n%d\n' % (p, len(d)) for p, d in zip(paths, datas)) + '\n'
    assert b'\0' not in table.encode() + b''.join(datas)
    sp = {j: spans(d) for j, (p, d) in enumerate(zip(paths, datas)) if p.endswith('.py')}
    cnt = Counter(datas[j][a:b] for j, s in sp.items() for a, b in s)
    keep = {l for l, c in cnt.items() if c > 1 or not REPEATED_ONLY}
    order = [datas[j][a:b] for j in sorted(sp) for a, b in sp[j]]
    first = [l for l in dict.fromkeys(order) if l in keep]
    lits = sorted(first, key=lambda l: -cnt[l]) if FREQ else first
    assert len(lits) <= 16384
    ids = {l: bytes([128 + k // 128, 128 + k % 128]) for k, l in enumerate(lits)}
    body = [esc(table.encode())]
    for j, d in enumerate(datas):
        if j not in sp:
            body.append(esc(d))
            continue
        i = 0
        for a, b in sp[j]:
            if d[a:b] in ids:
                body.append(esc(d[i:a]) + ids[d[a:b]])
                i = b
        body.append(esc(d[i:]))
    body = b''.join(body)
    tab = b'\0'.join(lits)
    return tab + b'\0' + body if HEAD else body + b'\0' + tab
