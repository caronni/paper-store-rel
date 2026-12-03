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


def ldpc(root):
    """Regenerates the six LDPC tables src/holo/receiver/lib/ldpc_data/r*.json,
    which d.ata leaves out: paperholo's seeded e-IRA construction (numpy's
    Philox4x64-10 keyed by BLAKE2b, Lemire-bounded integers, restart 0)."""
    from hashlib import blake2b
    from json import dumps
    K = 2**64 - 1
    for rid, kb, hd in ('r0547', 35, 10), ('r0550', 35, 10), ('r0625', 40, 10), ('r0700', 45, 10), ('r0775', 50, 8), ('r0850', 55, 6):
        m = 4096 - 64 * kb
        mb, nh = m // 64, round(.3 * kb)
        key = int.from_bytes(blake2b(b'ldpc-v1/' + rid.encode() + b'eira-H/restart0', digest_size=16).digest(), 'little')

        def words():
            c = 0
            while 1:
                c += 1
                x, a, b = [c, 0, 0, 0], key & K, key >> 64
                for _ in range(10):
                    p, q = 0xD2E7470EE14C6C93 * x[0], 0xCA5A826395121157 * x[2]
                    x = [q >> 64 ^ x[1] ^ a, q & K, p >> 64 ^ x[3] ^ b, p & K]
                    a, b = a + 0x9E3779B97F4A7C15 & K, b + 0xBB67AE8584CAA73B & K
                for w in x:
                    yield w & 0xFFFFFFFF
                    yield w >> 32
        g = words()

        def draw(n):
            while 1:
                v = next(g) * n
                if v & 0xFFFFFFFF >= 2**32 % n:
                    return v >> 32
        pi = list(range(m))
        for i in range(m - 1, 0, -1):
            j = draw(i + 1)
            pi[i], pi[j] = pi[j], pi[i]
        degs = [hd] * nh + [3] * (kb - nh)
        cap = -(-sum(degs) // mb) + 1
        used, rdeg, cols = set(), [0] * mb, []
        for d in degs:
            while 1:
                rs, ss = [draw(mb) for _ in range(d)], [draw(64) for _ in range(d)]
                if len(set(rs)) < d:
                    continue
                rs, ss = map(list, zip(*sorted(zip(rs, ss))))
                if max(rdeg[r] for r in rs) >= cap:
                    continue
                pr = {(rs[a], rs[b], (ss[a] - ss[b]) % 64) for a in range(d) for b in range(a + 1, d)}
                if pr & used:
                    continue
                ok = 1
                for t in range(64):
                    x = sorted(pi[r * 64 + (t - s) % 64] for r, s in zip(rs, ss)) + [m]
                    if min(x[i + 1] - x[i] for i in range(d - 1)) < 2 or sum(x[i + 1] - x[i] for i in range(0, d, 2)) < 24:
                        ok = 0
                        break
                if ok:
                    break
            used |= pr
            for r in rs:
                rdeg[r] += 1
            cols.append((rs, ss))
        doc = {'comment': 'frozen e-IRA mother code \u2014 holo format v1 (F5). PROVENANCE: paperholo ldpc.py seeded construction '
               '(normative docstring incl. the measured falsification history), built exp 013 2026-07-08; regenerate/verify with '
               'util/regen_holo_ldpc_data.py; format pin = tests/holo/test_holo_ldpc.py goldens',
               'rate_id': rid, 'n_bits': 4096, 'z': 64, 'k_bits': 64 * kb, 'gap_min': 24, 'heavy_deg': hd, 'restart': 0, 'pi': pi,
               'heavy_rows': [c[0] for c in cols[:nh]], 'heavy_shifts': [c[1] for c in cols[:nh]],
               'light_rows': [c[0] for c in cols[nh:]], 'light_shifts': [c[1] for c in cols[nh:]]}
        with open(os.path.join(root, 'src', 'holo', 'receiver', 'lib', 'ldpc_data', rid + '.json'), 'w') as f:
            f.write(dumps(doc, indent=1, sort_keys=True) + '\n')
    return 6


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
    count = unpack(d, root) + ldpc(root)
    print('d.py: %d files written under %s; read stage-4-readme.md there' % (count, root))


if __name__ == '__main__':
    main()
