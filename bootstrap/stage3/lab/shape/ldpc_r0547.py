"""ldpc_r0547.py -- d.py's ldpc() (bootstrap/stage4/d_template.py) stripped
to r0547 alone: the loop over the six rids gone, no JSON, no file names.
Returns pi, rows, shifts in the form c.py's table unpack yields them (pi the
1,856-entry interleaver; rows[j], shifts[j] the block rows and circulant
shifts of info column block j, 10 heavy then 25 light), so c.py's
_ldpc_checks loop takes them as they are.  The construction is d.py's
verbatim; the numbers written in are kb, hd, nh and the Philox key."""


def ldpc():
    K, kb, hd, nh, key = 2**64 - 1, 35, 10, 10, 0xa00ddf6c379149cb7fe9d6919bea814f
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
    return pi, [c[0] for c in cols], [c[1] for c in cols]
