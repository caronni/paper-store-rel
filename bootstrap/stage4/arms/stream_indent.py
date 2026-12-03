"""stream_indent.py -- arm 'indent': pack_d's stream with every .py file's
leading runs of 4 spaces at a line start replaced by one byte 0x01 each (k
leading spaces -> k // 4 bytes 0x01, then k % 4 spaces); the table carries the
transformed sizes.  Refuses a tree whose .py files hold a 0x01 byte or a tab
in leading whitespace.  tmpl_indent.py's ind() undoes it per .py file."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402


def fwd(data):
    if b'\x01' in data:
        raise SystemExit('stream_indent: a .py file holds a 0x01 byte')
    out = []
    for line in data.split(b'\n'):
        rest = line.lstrip(b' \t')
        if b'\t' in line[:len(line) - len(rest)]:
            raise SystemExit('stream_indent: a tab in leading whitespace')
        m = len(line) - len(line.lstrip(b' '))
        out.append(b'\x01' * (m // 4) + b' ' * (m % 4) + line[m:])
    return b'\n'.join(out)


def inv(data):
    return b'\n'.join(b'    ' * (len(l) - len(l.lstrip(b'\1'))) + l.lstrip(b'\1') for l in data.split(b'\n'))


def stream(tree, paths):
    datas = [open(os.path.join(tree, p), 'rb').read() for p in paths]
    datas = [fwd(d) if p.endswith('.py') else d for p, d in zip(paths, datas)]
    table = ''.join('%s\n%d\n' % (p, len(d)) for p, d in zip(paths, datas)) + '\n'
    return table.encode('utf-8') + b''.join(datas)
