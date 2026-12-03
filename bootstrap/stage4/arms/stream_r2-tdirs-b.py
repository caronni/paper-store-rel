"""stream_r2-tdirs-b.py -- arm table-dirs (round 2), variant b: pack_d's file
order and bytes, the table by folder as variant a but with names only (a line
'folder/' whenever the folder changes, then a line per file name, ended by an
empty line), the sizes replaced by a NUL after every file's bytes (the tree
holds no NUL, proven in stream()).  tmpl_r2-tdirs-b.py's unpack() reads it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402


def table(paths):
    out, cur = [], None
    for p in paths:
        f, _, n = p.rpartition('/')
        f = (f or '.') + '/'
        assert n and not n.endswith('/')
        if f != cur:
            out.append(f)
            cur = f
        out.append(n)
    return '\n'.join(out) + '\n\n'


def stream(tree, paths):
    datas = [open(os.path.join(tree, p), 'rb').read() for p in paths]
    assert not any(b'\0' in d for d in datas)
    return table(paths).encode('utf-8') + b''.join(d + b'\0' for d in datas)
