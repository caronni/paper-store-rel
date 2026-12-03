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
the coder's bytes.  The decoded stream is a table, two lines per file, the
path then its size in bytes, ended by an empty line, followed by every
file's bytes in table order.  The decoder below is the one the packer's
encoder was derived from; the two cannot drift.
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
    files, i = [], 0
    while d[i:i + 1] != b'\n':
        j = d.index(b'\n', i)
        name = d[i:j].decode('utf-8')
        i = j + 1
        j = d.index(b'\n', i)
        files.append((name, int(d[i:j])))
        i = j + 1
    i += 1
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


def inv(z):
    d, z = z.split(b'\0', 1)
    d, o, e = d.split(b'\n'), bytearray(), 0
    for c in z:
        o += bytes([c]) if e or c < 127 else d[c - 128] if c > 127 else b''
        e = c == 127 and not e
    return bytes(o)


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
    count = unpack(inv(d), root)
    print('d.py: %d files written under %s; read stage-4-readme.md there' % (count, root))


if __name__ == '__main__':
    main()
