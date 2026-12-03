"""d.py -- stage 4's preamble: the decoder and the unpacker of d.ata.

You hold two files that c.py wrote from the dense pages: this program and
d.ata beside it.  In the folder that holds both, run

    python3 d.py [FOLDER]

with Python 3.11 or newer and nothing installed.  It decodes d.ata into
FOLDER (asked for when not given; it must be empty or absent), which takes a
few minutes per megabyte and about 1.4 GB of memory, checks the result
against the CRC-32 in d.ata's head, writes the files, and prints how many.
Then read stage-4-readme.md in that folder.

d.ata is 4 bytes of CRC-32 (the zlib polynomial, big-endian) over the decoded
stream, then the decoder's input: 4 bytes of decoded length, big-endian, then
the coder's bytes.  The decoded stream is a table, a line 'folder/' (the root
'./') where the folder changes, then a line 'name size' per file, ended by an
empty line, followed by every file's bytes in table order.  The decoder below
is the one the packer's encoder was derived from; the two cannot drift.
"""
import os
import sys

# DECODER-BLOCK


def crc32(d):
    c = 4294967295
    for x in d:
        c ^= x
        for _ in range(8):
            c = c >> 1 ^ 3988292384 * (c & 1)
    return c ^ 4294967295


def unpack(d, root):
    """The table-first stream into real files under root; returns the count."""
    h, d = d.split(b'\n\n', 1)
    p, files, i = '', [], 0
    for t in h.decode('utf-8').split('\n'):
        if t[-1] == '/':
            p = t
        else:
            n, s = t.split(' ')
            files.append((p + n, int(s)))
    for name, size in files:
        parts = name.split('/')
        if name.startswith('/') or '..' in parts or '' in parts:
            raise SystemExit('d.py: refusing the path %r' % name)
        path = os.path.join(root, *parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(d[i:i + size])
        i += size
    if i != len(d):
        raise SystemExit('d.py: %d bytes left after the last file' % (len(d) - i))
    return len(files)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    z = open(os.path.join(here, 'd.ata'), 'rb').read()
    root = sys.argv[1] if len(sys.argv) > 1 else (input('folder to unpack into [release]: ').strip() or 'release')
    if os.path.isdir(root) and os.listdir(root):
        raise SystemExit('d.py: %s is not empty' % root)
    n = int.from_bytes(z[4:8], 'big')
    print('d.py: decoding %d bytes of d.ata into %d bytes, a few minutes per megabyte' % (len(z), n), flush=True)
    d = unz(z[4:])
    if crc32(d) != int.from_bytes(z[:4], 'big'):
        raise SystemExit('d.py: the decoded stream does not match the CRC-32 in d.ata; nothing written')
    count = unpack(d, root)
    print('d.py: %d files written under %s; read stage-4-readme.md there' % (count, root))


if __name__ == '__main__':
    main()
