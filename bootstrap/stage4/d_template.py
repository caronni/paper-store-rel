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


def put(root, name, x):
    parts = name.split('/')
    if name.startswith('/') or '..' in parts or '' in parts:
        raise SystemExit('d.py: refusing the path %r' % name)
    path = os.path.join(root, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(x)


def unpack(d, root):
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
        put(root, name, d[i:i + size])
        i += size
    if i != len(d):
        raise SystemExit('d.py: %d bytes left after the last file' % (len(d) - i))
    return len(files)


def ldpc():
    K, out = 2**64 - 1, []
    for rid, kb, hd, nh, key in (('r0547', 35, 10, 10, 0xa00ddf6c379149cb7fe9d6919bea814f),
                                 ('r0550', 35, 10, 10, 0xae59274c449ac86899b43f58d0c0d0fb),
                                 ('r0625', 40, 10, 12, 0x097f201706325daf29691b9913e53489),
                                 ('r0700', 45, 10, 14, 0x44d10b9d6ead9aac6556cc5413e7d339),
                                 ('r0775', 50, 8, 15, 0x127463c0f715d6f6670c67068c8d8fe6),
                                 ('r0850', 55, 6, 16, 0xb9f743e946653301d2a73e9aa91b9259)):
        m = 4096 - 64 * kb
        mb = m // 64

        def words(c=0):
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
        cap = -(-sum(degs) // mb)
        used, deg, cols = set(), [0] * mb, []
        for d in degs:
            while 1:
                rs, ss = [draw(mb) for _ in range(d)], [draw(64) for _ in range(d)]
                if len(set(rs)) == d:
                    rs, ss = zip(*sorted(zip(rs, ss)))
                    pr = {(rs[a], rs[b], (ss[a] - ss[b]) % 64) for a in range(d) for b in range(a + 1, d)}
                    if max(deg[r] for r in rs) <= cap and not pr & used and all(
                            min(x[i + 1] - x[i] for i in range(d - 1)) > 1 and sum(x[i + 1] - x[i] for i in range(0, d, 2)) > 23
                            for x in (sorted(pi[r * 64 + (t - s) % 64] for r, s in zip(rs, ss)) + [m] for t in range(64))):
                        break
            used |= pr
            for r in rs:
                deg[r] += 1
            cols.append((list(rs), list(ss)))
        out.append(('src/holo/receiver/lib/ldpc_data/%s.json' % rid, (
            '{"n_bits": 4096, "z": 64, "k_bits": %d, "pi": %s, "heavy_rows": %s, "heavy_shifts": %s, "light_rows": %s, "light_shifts": %s}\n'
            % (64 * kb, pi, [c[0] for c in cols[:nh]], [c[1] for c in cols[:nh]], [c[0] for c in cols[nh:]], [c[1] for c in cols[nh:]])).encode()))
    return out


def main():
    z = open('d.ata', 'rb').read()
    root = sys.argv[1] if len(sys.argv) > 1 else input('folder to unpack into [release]: ').strip() or 'release'
    if os.path.isdir(root) and os.listdir(root):
        raise SystemExit('d.py: %s is not empty' % root)
    print('d.py: decoding %d bytes into %d, a few minutes per megabyte' % (len(z), int.from_bytes(z[4:8])), flush=True)
    d = unz(z[4:])
    print('\nd.py: checking', flush=True)
    t = ldpc()
    if crc32(d + b''.join(x for _, x in t)) != int.from_bytes(z[:4]):
        raise SystemExit('d.py: the CRC-32 does not match; nothing written')
    n = unpack(d, root)
    for name, x in t:
        put(root, name, x)
    print('d.py: %d files under %s; read stage-4-readme.md there' % (n + len(t), root))


if __name__ == '__main__':
    main()
