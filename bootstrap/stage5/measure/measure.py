"""measure.py -- stage 5 compression baselines (task B4). Writes bootstrap/build/stage5/measure.json.

Run from the worktree root:
  PYTHONPATH=src:. env/bin/python bootstrap/stage5/measure/measure.py
Every number is a plain measurement: lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)
(format XZ, CRC64, the module's defaults), single-threaded.
"""
import json
import os
import sys
import time
import lzma
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import corpus  # noqa: E402

PRESET = 9 | lzma.PRESET_EXTREME
OUT = os.path.join(corpus.BUILD, 'measure.json')
S4FILES = os.path.join(corpus.ROOT, 'bootstrap', 'build', 'stage4', 'd.ata.files')


def lz(b):
    t = time.time()
    c = lzma.compress(b, preset=PRESET)
    return len(c), time.time() - t


def t_group(g):
    data = corpus.group_bytes(g)
    n, s = lz(data)
    return ('group', g, {'raw': len(data), 'lzma': n, 'secs': s})


def t_sample(g):
    data = corpus.sample(g)
    n, s = lz(data)
    return ('sample', g, {'raw': len(data), 'lzma': n, 'secs': s})


def t_speed(_):
    # decompression speed on the biggest group (xzraw's JSONL); best of 3
    data = corpus.group_bytes('xzraw')
    c = lzma.compress(data, preset=PRESET)
    best = None
    for _ in range(3):
        t = time.time()
        d = lzma.decompress(c)
        dt = time.time() - t
        assert d == data
        best = dt if best is None else min(best, dt)
    return ('speed', 'xzraw', {'raw': len(data), 'lzma': len(c), 'secs': best, 'MBps': len(data) / best / 1e6})


def t_top(_):
    fs = corpus.files()
    fs.sort(key=lambda x: (-x[1], x[0]))
    rows = []
    for p, sz, ex in fs[:20]:
        data = open(os.path.join(corpus.TAG, p), 'rb').read()
        n, s = lz(data)
        rows.append({'path': p, 'size': sz, 'lzma': n, 'group': corpus.group_of(p)})
    return ('top', 'top20', rows)


def t_manifest(_):
    fs = corpus.files()
    paths = '\n'.join(p for p, _, _ in fs).encode()
    full = '\n'.join(f'{p}\t{sz}\t{corpus.group_of(p)}{chr(9) + "x" if ex else ""}' for p, sz, ex in fs).encode()
    a, b = lz(paths)[0], lz(full)[0]
    return ('manifest', 'paths', {'files': len(fs), 'paths_raw': len(paths), 'paths_lzma': a,
                                   'full_raw': len(full), 'full_lzma': b})


def t_special(_):
    fs = corpus.files()
    empty = [p for p, sz, ex in fs if sz == 0]
    ex = [(p, sz) for p, sz, e in fs if e]
    return ('special', 'special', {'empty_count': len(empty), 'empty_bytes': 0,
                                    'exec_count': len(ex), 'exec_bytes': sum(s for _, s in ex),
                                    'exec_paths': [p for p, _ in ex],
                                    'total_files': len(fs), 'total_bytes': sum(sz for _, sz, _ in fs)})


def t_overlap(_):
    s4 = [l.strip() for l in open(S4FILES) if l.strip()]
    tagfiles = {p: sz for p, sz, _ in corpus.files()}
    common = sorted(p for p in s4 if p in tagfiles)
    only4 = sorted(p for p in s4 if p not in tagfiles)
    whole = b''.join(open(os.path.join(corpus.TAG, p), 'rb').read() for p in common)
    strip = b''.join(open(os.path.join(corpus.STAGE4, p), 'rb').read() for p in common)
    w, ws = lz(whole)
    s, ss = lz(strip)
    py = [p for p in common if p.endswith('.py')]
    pyraw = sum(tagfiles[p] for p in py)
    gpy = sum(tagfiles[p] for p in corpus.groups()['py'])
    identical = sum(1 for p in common if open(os.path.join(corpus.TAG, p), 'rb').read() ==
                    open(os.path.join(corpus.STAGE4, p), 'rb').read())
    return ('overlap', 'overlap', {
        's4_list': len(s4), 'common': len(common), 'common_py': len(py), 'only_stage4': only4,
        'common_whole_raw': len(whole), 'common_whole_lzma': w,
        'common_stripped_raw': len(strip), 'common_stripped_lzma': s,
        'common_py_raw_tag': pyraw, 'py_group_raw': gpy, 'identical_files': identical,
        'common_non_py': [p for p in common if not p.endswith('.py')]})


def main():
    jobs = [(t_speed, None), (t_group, 'xzraw'), (t_group, 'json'), (t_group, 'py'), (t_group, 'md'),
            (t_group, 'text'), (t_group, 'jpg'), (t_group, 'png'), (t_group, 'stored'),
            (t_top, None), (t_manifest, None), (t_special, None), (t_overlap, None)]
    jobs += [(t_sample, g) for g in corpus.GROUPS]
    res = {}
    with ProcessPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(f, a) for f, a in jobs]
        for fu in futs:
            kind, name, val = fu.result()
            res.setdefault(kind, {})[name] = val
            print('done', kind, name, flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
