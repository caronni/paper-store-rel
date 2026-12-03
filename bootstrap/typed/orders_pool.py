"""orders_pool.py -- the cm2 order pool read from the texts (2026-11-03).
For each text with its primer, for k = 1..KMAX: the fraction of the text's
positions whose k-byte context (the k bytes before the position, across the
primer boundary) occurred at least once earlier in primer + text; the longest
such repeated context; the pool = every order 0..K, K the largest k whose
fraction is at least RULE (0.5 %).  Writes build/typed/orders/pool.json.
The texts (texts()) are the search's three: (b) b.py[N:] under a.py stripped
(the primer a.py's d() is called with), N the length of the slice of its own
text a.py writes in front of the decoded reader (a.py's last line,
open('b.py','wb').write(z[:N]+k); b_slice(), since 2026-11-09: the 552 of
2026-11-03 was a.py's slice program[39:591] then, the decoder alone, and
had gone stale, the slice being z[:367] on the 743-character a.py of
2026-11-09, so [552:] cut 185 B of the coded text), (c) stage3/c.py under
b.py, (d) build/stage4/d.py cold.  texts(names) reads only the texts
named; a missing input raises Missing, which names the build and the tool
that makes it (2026-11-09; a bare FileNotFoundError before).  Since 2026-11-08 (card 5 of
PIPELINE-REVIEW-2026-11-08.md) the chain build is bootstrap/paths.CHAIN's
upper folder, checked with paths.fresh before it is read (build.json's
files_sha256 against the files); the records' paths are spelled as before.
Usage: PYTHONPATH=src:. python bootstrap/typed/orders_pool.py"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # bootstrap/
if ROOT not in sys.path:
    sys.path.append(ROOT)        # after the importer's own folders (stage4/orders_d.py imports this module)
import cli    # noqa: E402  (bootstrap/cli.py, 2026-11-09: --help and unknown flags before any work)
import paths  # noqa: E402  (bootstrap/paths.py, 2026-11-08: chain, fresh, rel)
OUT = os.path.join(paths.TYPED_ORDERS, 'pool.json')   # build/typed/orders/pool.json
KMAX, RULE = 40, 0.005


# the build each text's inputs come from, and the tool that makes it (texts(), 2026-11-09)
MAKERS = {'b': "the upper chain build (build/sheets/stage1/upper/; stage1/chain_v2.py build makes it)",
          'c': "the upper chain build (build/sheets/stage1/upper/; stage1/chain_v2.py build makes it)",
          'd': "stage 4's build (build/stage4/d.py; stage4/make_d.py writes it, stage4/e2e_d.py dpy or all runs it)"}
SLICE = re.compile(rb"\.write\(z\[:(\d+)\]\+")   # a.py's last line: open('b.py','wb').write(z[:N]+k)


class Missing(FileNotFoundError):
    """An input of texts() is not there; the message names the build and the tool that makes it."""


def rd(p):
    return open(os.path.join(ROOT, p), 'rb').read()


def b_slice(a: bytes, b: bytes) -> int:
    """N, the bytes of a.py's own stripped text that a.py writes in front of the
    decoded reader (z[:N], read off a.py's write), checked to be b.py's start:
    b.py[N:] is the text a.py's d() decodes.  ValueError when a.py has no such
    write or b.py does not start with that slice."""
    z = a.strip()
    m = SLICE.findall(z)
    if len(m) != 1:
        raise ValueError(f"a.py: {len(m)} writes of the form .write(z[:N]+...), one expected")
    n = int(m[0])
    if not b.startswith(z[:n]):
        raise ValueError(f"b.py does not start with a.py's slice z[:{n}]: the two are not one build's")
    return n


def texts(names=('b', 'c', 'd')) -> dict:
    """{name: dict(text, primer, text_path, primer_path)} for the texts named."""
    out = {}
    if {'b', 'c'} & set(names):
        up = paths.chain('upper')
        if not os.path.isdir(up):
            raise Missing(f"{paths.rel(up)} is missing: the texts b and c need {MAKERS['b']}")
        paths.fresh(up)                        # a.py and b.py are the build's (2026-11-08); Stale names the tool
        ua, ub = paths.rel(os.path.join(up, 'a.py')), paths.rel(os.path.join(up, 'b.py'))
        a, b = rd(ua), rd(ub)
        if 'b' in names:
            n = b_slice(a, b)
            out['b'] = dict(text=b[n:], primer=a.strip(), text_path=f'{ub}[{n}:]',
                            primer_path=f'{ua} stripped (the primer a.py decodes with)')
        if 'c' in names:
            out['c'] = dict(text=rd('stage3/c.py'), primer=b, text_path='stage3/c.py', primer_path=ub)
    if 'd' in names:
        if not os.path.isfile(os.path.join(ROOT, 'build', 'stage4', 'd.py')):
            raise Missing(f"build/stage4/d.py is missing: the text d needs {MAKERS['d']}")
        out['d'] = dict(text=rd('build/stage4/d.py'), primer=b'', text_path='build/stage4/d.py', primer_path=None)
    return {k: out[k] for k in names}


def table(text, primer, kmax=KMAX):
    """rows (k, repeated text positions, fraction of the text's positions)."""
    buf = primer + text
    np_, n = len(primer), len(buf)
    rows, prev = [], [0] * (n + 1)
    for k in range(1, kmax + 1):
        m, cur, rep = {}, [-1] * (n + 1), 0
        for i in range(k, n):
            key = (buf[i - k], prev[i])        # exact class of buf[i-k:i]
            if key in m:
                cur[i] = m[key]
                rep += i >= np_
            else:
                cur[i] = m[key] = len(m)
        rows.append((k, rep, rep / len(text)))
        prev = cur
    return rows


def longest_text(text, primer):
    """the longest context ending at a text position that occurred earlier
    (binary search: a repeated k-context implies a repeated (k-1)-context)."""
    buf = primer + text
    np_, n = len(primer), len(buf)

    def ok(k):
        seen = set()
        for i in range(k, n):
            s = buf[i - k:i]
            if i >= np_ and s in seen:
                return True
            seen.add(s)
        return False
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ok(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def main():
    cli.parse(cli.parser(__doc__), strict=__name__ == '__main__')
    res = {'rule': (f"pool = every order 0..K, K the largest k in 1..{KMAX} whose fraction of text positions "
                    f"with a k-byte context seen earlier in primer + text is >= {100 * RULE} %")}
    for name, t in texts().items():
        rows = table(t['text'], t['primer'])
        lt = longest_text(t['text'], t['primer'])
        top = max([k for k, _, f in rows if f >= RULE], default=0)
        res[name] = dict(text=t['text_path'], primer=t['primer_path'], text_bytes=len(t['text']),
                         primer_bytes=len(t['primer']),
                         table=[dict(k=k, repeated=r, fraction=round(f, 6)) for k, r, f in rows],
                         longest_repeated_context=lt, pool=list(range(0, top + 1)), pool_max=top)
        print(f"({name}) {t['text_path']} {len(t['text'])} B under {t['primer_path']} ({len(t['primer'])} B)")
        print("   k  repeated  fraction")
        for k, r, f in rows:
            print(f"  {k:2d}  {r:7d}  {100 * f:7.3f} %")
        print(f"  longest repeated context at a text position: {lt} B; pool 0..{top}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, 'w'), indent=1)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
