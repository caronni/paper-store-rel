"""stream_r2-tdirs-a.py -- arm table-dirs (round 2), variant a: pack_d's file
order and bytes, its table compacted by folder: a line 'folder/' (the root is
'./') whenever the folder changes, then a line 'name size' per file, the table
ended by an empty line.  tmpl_r2-tdirs-a.py's unpack() reads it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402


def table(paths, sizes):
    out, cur = [], None
    for p, s in zip(paths, sizes):
        f, _, n = p.rpartition('/')
        f = (f or '.') + '/'
        assert ' ' not in n and n and not n.endswith('/')
        if f != cur:
            out.append(f)
            cur = f
        out.append('%s %d' % (n, s))
    return '\n'.join(out) + '\n\n'


def stream(tree, paths):
    datas = [open(os.path.join(tree, p), 'rb').read() for p in paths]
    return table(paths, [len(d) for d in datas]).encode('utf-8') + b''.join(datas)
