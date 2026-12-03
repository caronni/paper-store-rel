"""Pure-Python reference regeneration of the six frozen LDPC rungs (spec-as-code).

The six e-IRA mother codes of holo format v1 (r0547, r0550, r0625, r0700,
r0775, r0850) were drawn once by paperholo's seeded construction, ldpc.py
build_code — the normative implementation, whose module docstring is the
normative construction record. That implementation stands on three things
outside this repository: hashlib's BLAKE2b, numpy's Philox bit generator,
and numpy's Generator.integers draw consumption (Lemire rejection, the
dtype-dependent routing, the 32-bit half-word carry). For a format that
must be re-derivable decades from now, "whatever hashlib and numpy do" is
not a spec. This module restates the draw as code, standing on public
standards and its own text alone:

    RFC 7693 BLAKE2b (from scratch, below)
    -> 128-bit key, little-endian
    -> Random123 Philox-4x64-10 (from scratch, below), numpy's framing
    -> bounded draws, Lemire's rule as numpy Generator spells it (below)
    -> Fisher-Yates interleaver + column draws + rules (a)-(d) + the final
       degree check + the restart discipline (below, mirroring ldpc.py
       line by line)
    -> the six block descriptions, serialized as the committed JSON files

The CONSTRUCTION PATH IMPORTS NOTHING: no numpy, no hashlib, no package
module. Run from a bare Python 3 with the rest of the repository deleted,

    python3 ldpc_pure.py --write DIR

rewrites the six files src/holo/core/ldpc/data/<rate_id>.json (= the six
under src/holo/receiver/lib/ldpc_data/) byte-identically. With the
repository present,

    env/bin/python src/paperholo/ldpc_pure.py

runs check(): the from-scratch primitives against hashlib and numpy, the
pinned Philox keys, then every rung built here against ldpc.build_code
field by field, against the golden H digests of tests/test_ldpc.py, and
against the committed JSON bytes. This is the sibling of keystream_ref.py
(which pins the covert keystream chain's draw forms, including this
construction's stream prefix) and of holo.core.keystream_spec (the AES
keystream as FIPS-197 from scratch): executable documentation, never
called by a codec path. ldpc.py stays the production implementation.

Never optimize this file for speed at the cost of a reader. Clarity is the
contract; a full regeneration of the six rungs takes seconds of pure
Python as written, and it would be fine if it took minutes.

NOT a format change. The frozen constants of ldpc.py (ladder, labels,
rule parameters) are RESTATED here on purpose, so this file stays
meaningful on its own; check() asserts the restatements agree with the
live module.

THE DRAW RULES THIS FILE PINS (the construction uses exactly one draw
form: Generator.integers(0, high) at numpy's default int64 dtype, scalar
or size=d, with 2 <= high <= 1856 — the pure-Python mirror below covers
0 <= low < high <= 2^32 and nothing else; keystream_ref.py covers the
rest of the codec's forms):

  key        = BLAKE2b(seed + label, digest_size=16), little-endian int
  key words  = (key mod 2^64, key div 2^64)
  counter    = four 64-bit words, all zero; incremented (with carry) BEFORE
               every block
  block      = Philox-4x64-10(counter, key words): four 64-bit words,
               consumed in order
  next32     = each 64-bit word yields its LOW 32 bits first, then its
               HIGH 32 bits; a pending high half persists across calls
  integers(0, high), rng = high - 1 <= 2^32 - 1, rng_excl = high:
               m = next32 * rng_excl; the value is m >> 32, accepted when
               (m mod 2^32) >= (2^32 - 1 - rng) mod rng_excl, else redrawn
               (rng == 0 draws nothing; rng == 2^32 - 1 returns next32)
  size=d     = d successive such values; a scalar call is size=1

seed and label of rung <rate_id>, restart R: seed = b"ldpc-v1/<rate_id>",
label = b"eira-H/restart" + str(R); the H matrix depends on no volume seed.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# Frozen constants (restated from ldpc.py and tests/test_ldpc.py on purpose)
# ---------------------------------------------------------------------------

N_BITS = 4096                 # mother code length = the 64x64 tile's slots
Z = 64                        # circulant size
GAP_MIN = 24                  # rule (b): single-column parity-weight floor
HEAVY_FRAC = 0.30             # fraction of info block-columns that are heavy
MAX_COL_ATTEMPTS = 65536      # per column, then the whole restart fails
MAX_RESTARTS = 64
SEED_PREFIX = b"ldpc-v1/"
LABEL_PREFIX = b"eira-H/restart"

#: rate_id -> (k_bits, heavy_deg). heavy_deg shrinks with mb = (n-k)/Z:
#: rules (a)+(b) need d distinct block rows of mb with no tap adjacency
#: over all Z offsets (10 down to mb = 19; 8 at mb = 14; 6 at mb = 9).
LADDER: dict[str, tuple[int, int]] = {
    "r0547": (2240, 10),
    "r0550": (2240, 10),
    "r0625": (2560, 10),
    "r0700": (2880, 10),
    "r0775": (3200, 8),
    "r0850": (3520, 6),
}

#: The number of heavy info block-columns, nh = round(HEAVY_FRAC * kb) in
#: ldpc.py. That is an IEEE-754 product rounded half-to-even by Python's
#: round(): 0.3 * 35 = 10.5 -> 10, 0.3 * 45 = 13.5 -> 14, 0.3 * 55 = 16.5
#: -> 16. The table pins the outcome so no reader has to re-derive float
#: behaviour; n_heavy() below is the equivalent integer rule.
N_HEAVY: dict[str, int] = {
    "r0547": 10, "r0550": 10, "r0625": 12, "r0700": 14,
    "r0775": 15, "r0850": 16,
}

#: BLAKE2b-128(seed + label) for restart 0 of every rung, the Philox key as
#: 16 little-endian bytes (hex). Pinned 2026-11-02 against hashlib. A
#: BLAKE2b that disagrees here is wrong before any draw happens.
PHILOX_KEY_HEX: dict[str, str] = {
    "r0547": "4f81ea9b91d6e97fcb4991376cdf0da0",
    "r0550": "fbd0c0d0583fb49968c89a444c2759ae",
    "r0625": "8934e513991b6929af5d320617207f09",
    "r0700": "39d3e71354cc5665ac9aad6e9d0bd144",
    "r0775": "e68f8d8c06670c67f6d615f7c0637412",
    "r0850": "59921ba99a3ea7d201336546e943f7b9",
}

#: The golden H digests of tests/test_ldpc.py (bump-don't-edit there, never
#: here): sha256 over the lexsorted (check, variable) edge arrays as
#: little-endian int32 bytes, all check indices then all variable indices.
H_SHA: dict[str, str] = {
    "r0547": "4cf6774a8fd3ed6d16878880f89778de172a6e3ed749e6f444537e726f4c9371",
    "r0550": "54c72b395776dd1aba2c65dfa49b1e3b9f7e4010266c477a6079b1d214ef477e",
    "r0625": "e98e65155f4e625f185fc202060d2bba4b6f23b70ad3786990ff77c0f059fb71",
    "r0700": "b1ef32ed91a17b6d74a20c3f0a415889aa1b0bae767b6c484bfee35b5c3e5913",
    "r0775": "8b0ec36d6bcad660056020e25bc196aac749c7374ccbd576919369407eff0712",
    "r0850": "4be74ca98de10596d556d756914eaa45538fd22a78b5fee8d128dbcb22da33c7",
}

#: The "comment" field of every committed JSON file, verbatim
#: (util/regen_holo_ldpc_data.py code_document).
JSON_COMMENT = ("frozen e-IRA mother code — holo format v1 (F5). "
                "PROVENANCE: paperholo ldpc.py seeded construction "
                "(normative docstring incl. the measured "
                "falsification history), built exp 013 2026-07-08; "
                "regenerate/verify with util/regen_holo_ldpc_data.py; "
                "format pin = tests/holo/test_holo_ldpc.py goldens")

_M64 = (1 << 64) - 1
_M32 = (1 << 32) - 1


def n_heavy(kb: int) -> int:
    """round(0.3 * kb) as an integer rule: 3*kb/10 rounded half to even."""
    q, r = divmod(3 * kb, 10)
    if r > 5 or (r == 5 and q % 2 == 1):
        q += 1
    return q


# ---------------------------------------------------------------------------
# BLAKE2b, RFC 7693, unkeyed, from scratch
# ---------------------------------------------------------------------------

_BLAKE2B_IV = (
    0x6A09E667F3BCC908, 0xBB67AE8584CAA73B, 0x3C6EF372FE94F82B,
    0xA54FF53A5F1D36F1, 0x510E527FADE682D1, 0x9B05688C2B3E6C1F,
    0x1F83D9ABFB41BD6B, 0x5BE0CD19137E2179,
)

_BLAKE2B_SIGMA = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15),
    (14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3),
    (11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4),
    (7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8),
    (9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13),
    (2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9),
    (12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11),
    (13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10),
    (6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5),
    (10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0),
)

#: RFC 7693 Appendix A: BLAKE2b-512 of the three bytes "abc".
BLAKE2B_512_ABC = ("ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6f"
                   "dbffa2d17d87c5392aab792dc252d5de4533cc9518d38aa8dbf1925a"
                   "b92386edd4009923")


def _rotr64(x: int, n: int) -> int:
    return ((x >> n) | (x << (64 - n))) & _M64


def _blake2b_g(v: list[int], a: int, b: int, c: int, d: int,
               x: int, y: int) -> None:
    """The mixing function G of RFC 7693 §3.1 on state words a, b, c, d."""
    v[a] = (v[a] + v[b] + x) & _M64
    v[d] = _rotr64(v[d] ^ v[a], 32)
    v[c] = (v[c] + v[d]) & _M64
    v[b] = _rotr64(v[b] ^ v[c], 24)
    v[a] = (v[a] + v[b] + y) & _M64
    v[d] = _rotr64(v[d] ^ v[a], 16)
    v[c] = (v[c] + v[d]) & _M64
    v[b] = _rotr64(v[b] ^ v[c], 63)


def _blake2b_compress(h: list[int], block: bytes, t: int, last: bool) -> None:
    """RFC 7693 §3.2: one 128-byte block into the state h; t = bytes
    processed so far including this block (a 128-bit counter)."""
    m = [int.from_bytes(block[8 * i:8 * i + 8], "little") for i in range(16)]
    v = h[:] + list(_BLAKE2B_IV)
    v[12] ^= t & _M64
    v[13] ^= (t >> 64) & _M64
    if last:
        v[14] ^= _M64
    for r in range(12):
        s = _BLAKE2B_SIGMA[r % 10]
        _blake2b_g(v, 0, 4, 8, 12, m[s[0]], m[s[1]])
        _blake2b_g(v, 1, 5, 9, 13, m[s[2]], m[s[3]])
        _blake2b_g(v, 2, 6, 10, 14, m[s[4]], m[s[5]])
        _blake2b_g(v, 3, 7, 11, 15, m[s[6]], m[s[7]])
        _blake2b_g(v, 0, 5, 10, 15, m[s[8]], m[s[9]])
        _blake2b_g(v, 1, 6, 11, 12, m[s[10]], m[s[11]])
        _blake2b_g(v, 2, 7, 8, 13, m[s[12]], m[s[13]])
        _blake2b_g(v, 3, 4, 9, 14, m[s[14]], m[s[15]])
    for i in range(8):
        h[i] ^= v[i] ^ v[i + 8]


def blake2b(data: bytes, digest_size: int = 64) -> bytes:
    """Unkeyed BLAKE2b with a digest of 1..64 bytes (RFC 7693 §3.3)."""
    if not 1 <= digest_size <= 64:
        raise ValueError("digest_size must be 1..64")
    h = list(_BLAKE2B_IV)
    h[0] ^= 0x01010000 ^ digest_size          # parameter block: nn, kk = 0,
                                              # fanout 1, depth 1
    data = bytes(data)
    n_full = max((len(data) - 1) // 128, 0)   # all blocks but the last
    for i in range(n_full):
        _blake2b_compress(h, data[128 * i:128 * i + 128], 128 * (i + 1),
                          last=False)
    tail = data[128 * n_full:]                # 0..128 bytes; empty input
    tail_padded = tail + bytes(128 - len(tail))   # is one zero block
    _blake2b_compress(h, tail_padded, len(data), last=True)
    return b"".join(w.to_bytes(8, "little") for w in h)[:digest_size]


# ---------------------------------------------------------------------------
# Philox-4x64-10 (Random123) framed as numpy's Philox bit generator
# ---------------------------------------------------------------------------

_PHILOX_M0 = 0xD2E7470EE14C6C93
_PHILOX_M1 = 0xCA5A826395121157
_PHILOX_W0 = 0x9E3779B97F4A7C15
_PHILOX_W1 = 0xBB67AE8584CAA73B


def philox4x64_10(ctr: tuple[int, int, int, int],
                  key: tuple[int, int]) -> tuple[int, int, int, int]:
    """One Philox-4x64 block: 10 rounds, the key bumped by the Weyl
    constants before rounds 2..10."""
    c0, c1, c2, c3 = ctr
    k0, k1 = key
    for r in range(10):
        if r:
            k0 = (k0 + _PHILOX_W0) & _M64
            k1 = (k1 + _PHILOX_W1) & _M64
        p0 = _PHILOX_M0 * c0        # 128-bit products: hi = p >> 64,
        p1 = _PHILOX_M1 * c2        # lo = p & _M64
        c0, c1, c2, c3 = ((p1 >> 64) ^ c1 ^ k0, p1 & _M64,
                          (p0 >> 64) ^ c3 ^ k1, p0 & _M64)
    return (c0, c1, c2, c3)


def philox_key(seed: bytes, label: bytes) -> int:
    """modulation.rng's keying step, with this file's BLAKE2b."""
    return int.from_bytes(blake2b(seed + label, 16), "little")


class Philox:
    """numpy.random.Philox(key=<128-bit int>) as a state machine: a 256-bit
    counter, the pending block words, the pending 32-bit half-word."""

    def __init__(self, key128: int) -> None:
        if not 0 <= key128 < (1 << 128):
            raise ValueError("key must be a 128-bit unsigned int")
        self._key = (key128 & _M64, key128 >> 64)
        self._ctr = [0, 0, 0, 0]
        self._buf: list[int] = []
        self._pending32: int | None = None

    def next64(self) -> int:
        if not self._buf:
            for i in range(4):                 # increment with carry
                self._ctr[i] = (self._ctr[i] + 1) & _M64
                if self._ctr[i]:
                    break
            self._buf = list(philox4x64_10(tuple(self._ctr), self._key))
        return self._buf.pop(0)

    def next32(self) -> int:
        if self._pending32 is not None:
            word, self._pending32 = self._pending32, None
            return word
        word = self.next64()
        self._pending32 = word >> 32            # the high half waits
        return word & _M32

    def integers(self, low: int, high: int, size: int | None = None):
        """Generator.integers(low, high[, size]) at numpy's default int64
        dtype for 0 <= low < high <= 2^32: Lemire's bounded draw over
        32-bit words. Returns an int for size=None, else a list."""
        if not 0 <= low < high <= (1 << 32):
            raise ValueError("this reference covers 0 <= low < high <= 2^32")
        count = 1 if size is None else int(size)
        rng = high - 1 - low
        if rng == 0:
            out = [low] * count                 # draws nothing
        elif rng == _M32:
            out = [low + self.next32() for _ in range(count)]
        else:
            rng_excl = rng + 1
            threshold = (_M32 - rng) % rng_excl
            out = []
            for _ in range(count):
                m = self.next32() * rng_excl
                while (m & _M32) < threshold:
                    m = self.next32() * rng_excl
                out.append(low + (m >> 32))
        return out[0] if size is None else out


def construction_rng(rate_id: str, restart: int) -> Philox:
    """The generator of ldpc._draw_h_blocks for one restart."""
    return Philox(philox_key(SEED_PREFIX + rate_id.encode(),
                             LABEL_PREFIX + str(restart).encode()))


# ---------------------------------------------------------------------------
# The construction (ldpc.py _fisher_yates, _column_tap_weight_ok,
# _draw_h_blocks, _expand_edges, build_code — mirrored rule by rule)
# ---------------------------------------------------------------------------

def fisher_yates(g: Philox, m: int) -> list[int]:
    """The IRA interleaver Pi: explicit integers-only Fisher-Yates."""
    pi = list(range(m))
    for i in range(m - 1, 0, -1):
        j = g.integers(0, i + 1)
        pi[i], pi[j] = pi[j], pi[i]
    return pi


def column_tap_weight_ok(pi: list[int], rows: list[int], shifts: list[int],
                         m: int, gap_min: int = GAP_MIN, z: int = Z) -> bool:
    """Rule (b), exact over all Z in-block offsets t: the column's
    accumulator taps sit at chain positions pi[r*Z + (t - s) mod Z]; sorted
    per t, no two taps closer than 2, and the alternating gap sum (plus the
    tail run to the chain end when the tap count is odd) >= gap_min."""
    d = len(rows)
    for t in range(z):
        taps = sorted(pi[r * z + (t - s) % z] for r, s in zip(rows, shifts))
        for i in range(d - 1):
            if taps[i + 1] - taps[i] < 2:
                return False
        run_ends = taps[1:d:2] + ([m] if d % 2 else [])
        weight = sum(e - s for s, e in zip(taps[0:d:2], run_ends))
        if weight < gap_min:
            return False
    return True


def draw_blocks(rate_id: str, restart: int):
    """One restart of the construction draw. Returns (pi, columns) with
    columns = [(rows, shifts), ...] in column order, heavy first, or None
    when some column exhausts its attempts."""
    k_bits, heavy_deg = LADDER[rate_id]
    m = N_BITS - k_bits
    mb, kb = m // Z, k_bits // Z
    nh = N_HEAVY[rate_id]
    degs = [heavy_deg] * nh + [3] * (kb - nh)
    deg_cap = -(-(3 * (kb - nh) + heavy_deg * nh) // mb) + 1      # rule (d)
    g = construction_rng(rate_id, restart)
    pi = fisher_yates(g, m)                     # drawn FIRST
    used: dict[tuple[int, int], set[int]] = {}  # (row, row') -> shift deltas
    row_deg = [0] * mb
    columns: list[tuple[list[int], list[int]]] = []
    for d in degs:
        for _attempt in range(MAX_COL_ATTEMPTS):
            rows = g.integers(0, mb, d)         # every attempt consumes
            shifts = g.integers(0, Z, d)        # exactly these two draws
            if len(set(rows)) != d:                               # rule (a)
                continue
            rows, shifts = (list(x) for x in zip(*sorted(zip(rows, shifts))))
            if any(row_deg[r] + 1 > deg_cap for r in rows):      # rule (d)
                continue
            pairs = [((rows[a], rows[b]), (shifts[a] - shifts[b]) % Z)
                     for a in range(d) for b in range(a + 1, d)]
            if any(delta in used.get(pair, ()) for pair, delta in pairs):
                continue                                          # rule (c)
            if not column_tap_weight_ok(pi, rows, shifts, m):     # rule (b)
                continue
            for pair, delta in pairs:
                used.setdefault(pair, set()).add(delta)
            for r in rows:
                row_deg[r] += 1
            columns.append((rows, shifts))
            break
        else:
            return None
    return pi, columns


def expand_edges(pi: list[int], columns: list[tuple[list[int], list[int]]],
                 k_bits: int) -> list[tuple[int, int]]:
    """Block description + interleaver + accumulator -> the bit-level
    (check, variable) edges, lexsorted (ldpc.build_code's decode order)."""
    m = N_BITS - k_bits
    edges = []
    for j, (rows, shifts) in enumerate(columns):
        for r, s in zip(rows, shifts):
            for a in range(Z):
                edges.append((pi[r * Z + a], j * Z + (a + s) % Z))
    for jj in range(m):                         # H_a: parity bit jj sits in
        edges.append((jj, k_bits + jj))         # checks jj and jj + 1
        if jj + 1 < m:
            edges.append((jj + 1, k_bits + jj))
    edges.sort()
    return edges


def build(rate_id: str) -> dict:
    """The frozen code of one rung: the first restart whose draw succeeds
    AND whose expanded H has every check of degree >= 2. Returns the block
    description in the committed JSON's field names (plain lists) plus
    "edges", the lexsorted (check, variable) list."""
    if rate_id not in LADDER:
        raise KeyError(rate_id)
    k_bits, heavy_deg = LADDER[rate_id]
    m = N_BITS - k_bits
    nh = N_HEAVY[rate_id]
    for restart in range(MAX_RESTARTS):
        drawn = draw_blocks(rate_id, restart)
        if drawn is None:
            continue
        pi, columns = drawn
        edges = expand_edges(pi, columns, k_bits)
        check_degree = [0] * m
        for chk, _var in edges:
            check_degree[chk] += 1
        if min(check_degree) >= 2:
            break
    else:
        raise RuntimeError(f"H construction failed for {rate_id} after "
                           f"{MAX_RESTARTS} restarts")
    return {
        "comment": JSON_COMMENT,
        "rate_id": rate_id,
        "n_bits": N_BITS,
        "z": Z,
        "k_bits": k_bits,
        "gap_min": GAP_MIN,
        "heavy_deg": heavy_deg,
        "restart": restart,
        "pi": pi,
        "heavy_rows": [rows for rows, _ in columns[:nh]],
        "heavy_shifts": [shifts for _, shifts in columns[:nh]],
        "light_rows": [rows for rows, _ in columns[nh:]],
        "light_shifts": [shifts for _, shifts in columns[nh:]],
        "edges": edges,
    }


def document_text(code: dict) -> str:
    """The committed file's exact text (util/regen_holo_ldpc_data.py:
    json.dumps(doc, indent=1, sort_keys=True) + newline)."""
    import json
    doc = {k: v for k, v in code.items() if k != "edges"}
    return json.dumps(doc, indent=1, sort_keys=True) + "\n"


def edge_bytes(edges: list[tuple[int, int]]) -> bytes:
    """The digest preimage of H_SHA: little-endian int32 check indices,
    then little-endian int32 variable indices."""
    return (b"".join(c.to_bytes(4, "little") for c, _ in edges)
            + b"".join(v.to_bytes(4, "little") for _, v in edges))


def write_all(directory) -> list[str]:
    """Regenerate the six JSON files into directory (created if needed).
    Needs nothing but this file and Python 3."""
    import os
    os.makedirs(directory, exist_ok=True)
    written = []
    for rate_id in LADDER:
        path = os.path.join(directory, rate_id + ".json")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(document_text(build(rate_id)))
        written.append(path)
    return written


# ---------------------------------------------------------------------------
# check(): this file against hashlib, numpy, ldpc.py, the goldens, the files
# ---------------------------------------------------------------------------

def check(verbose: bool = True) -> bool:
    """Every claim above, verified. Imports hashlib, numpy and
    paperholo.ldpc (the construction path above needs none of them).
    Returns True when everything agrees; prints one line per item."""
    import hashlib
    import os
    import sys
    import time

    import numpy as np

    here = os.path.dirname(os.path.abspath(__file__))   # .../src/paperholo
    src = os.path.dirname(here)
    root = os.path.dirname(src)
    if src not in sys.path:
        sys.path.insert(0, src)
    from paperholo import ldpc
    from paperholo.modulation import rng as live_rng

    ok = True

    def report(name: str, good: bool, detail: str = "") -> None:
        nonlocal ok
        ok = ok and good
        if verbose:
            print(f"{'ok  ' if good else 'FAIL'} {name}"
                  f"{' — ' + detail if detail else ''}")

    # 1. BLAKE2b: the RFC vector (no hashlib), then hashlib over a battery
    #    that crosses every block boundary, at the two digest sizes used.
    report("blake2b RFC 7693 'abc'",
           blake2b(b"abc").hex() == BLAKE2B_512_ABC)
    battery = [b"", b"\x00", b"abc"] + [bytes(range(256))[:n] * 2
                                         for n in (63, 64, 65, 127, 128,
                                                   129, 200, 255, 256)]
    battery += [SEED_PREFIX + r.encode() + LABEL_PREFIX + b"0" for r in LADDER]
    good = all(blake2b(x, ds) == hashlib.blake2b(x, digest_size=ds).digest()
               for x in battery for ds in (16, 32, 64))
    report("blake2b == hashlib.blake2b", good,
           f"{len(battery)} inputs x 3 digest sizes")

    # 2. the pinned keys, from this file's BLAKE2b
    for rate_id in LADDER:
        key = philox_key(SEED_PREFIX + rate_id.encode(), LABEL_PREFIX + b"0")
        report(f"{rate_id} philox key pinned",
               key.to_bytes(16, "little").hex() == PHILOX_KEY_HEX[rate_id])

    # 3. Philox raw words against numpy, for every rung's restart-0 key
    for rate_id in LADDER:
        key = philox_key(SEED_PREFIX + rate_id.encode(), LABEL_PREFIX + b"0")
        want = [int(x) for x in np.random.Philox(key=key).random_raw(32)]
        ours = Philox(key)
        report(f"{rate_id} philox words == numpy",
               [ours.next64() for _ in range(32)] == want)

    # 4. bounded draws against numpy Generator.integers: the construction's
    #    bounds, the Lemire branches, scalar and array forms interleaved
    key = philox_key(b"ldpc_pure/check", b"integers")
    g_np = np.random.Generator(np.random.Philox(key=key))
    g_us = Philox(key)
    good = True
    for high in (2, 3, 7, 29, 64, 1855, 1856, 1 << 20, (1 << 31) + 7,
                 1 << 32):
        for low in (0, 1) if high > 2 else (0,):
            a = [int(x) for x in g_np.integers(low, high, size=11)]
            b = g_us.integers(low, high, 11)
            c = int(g_np.integers(low, high))
            d = g_us.integers(low, high)
            good = good and a == b and c == d
    good = good and g_us.integers(5, 6, 3) == [5, 5, 5] \
        and list(g_np.integers(5, 6, size=3)) == [5, 5, 5]
    report("integers(low, high) == numpy Generator", good)

    # 5. the construction stream prefix against the live modulation.rng
    for rate_id in LADDER:
        spec = ldpc.LDPC_LADDER[rate_id]
        m = spec.m_bits
        g_live = live_rng(spec.seed_label, b"eira-H/restart0")
        g_ours = construction_rng(rate_id, 0)
        good = (fisher_yates(g_ours, m) == ldpc._fisher_yates(g_live, m).tolist())
        mb = m // Z
        for _ in range(3):
            good = good and g_ours.integers(0, mb, spec.heavy_deg) == \
                [int(x) for x in g_live.integers(0, mb, size=spec.heavy_deg)]
            good = good and g_ours.integers(0, Z, spec.heavy_deg) == \
                [int(x) for x in g_live.integers(0, Z, size=spec.heavy_deg)]
        report(f"{rate_id} construction stream == modulation.rng", good)

    # 6. the restated constants against ldpc.py and tests/test_ldpc.py
    good = (set(LADDER) == set(ldpc.LDPC_LADDER)
            and all(ldpc.LDPC_LADDER[r].k_bits == LADDER[r][0]
                    and ldpc.LDPC_LADDER[r].heavy_deg == LADDER[r][1]
                    and ldpc.LDPC_LADDER[r].gap_min == GAP_MIN
                    and ldpc.LDPC_LADDER[r].n_bits == N_BITS
                    and ldpc.LDPC_LADDER[r].z == Z
                    and ldpc.LDPC_LADDER[r].seed_label
                    == SEED_PREFIX + r.encode()
                    and ldpc._n_heavy(ldpc.LDPC_LADDER[r]) == N_HEAVY[r]
                    == n_heavy(LADDER[r][0] // Z)
                    for r in LADDER)
            and ldpc.HEAVY_FRAC == HEAVY_FRAC
            and ldpc._MAX_COL_ATTEMPTS == MAX_COL_ATTEMPTS
            and ldpc._MAX_RESTARTS == MAX_RESTARTS)
    report("ladder, n_heavy, rule constants == ldpc.py", good)
    tests_dir = os.path.join(root, "tests")
    if os.path.exists(os.path.join(tests_dir, "test_ldpc.py")):
        sys.path.insert(0, tests_dir)
        import test_ldpc as anchors
        report("H_SHA == tests/test_ldpc.py H_SHA", anchors.H_SHA == H_SHA)

    # 7. every rung: this file's build against ldpc.build_code, the golden
    #    digest, and the committed files
    data_dirs = [os.path.join(root, "src", "holo", "core", "ldpc", "data"),
                 os.path.join(root, "src", "holo", "receiver", "lib",
                              "ldpc_data")]
    for rate_id in LADDER:
        t0 = time.time()
        ours = build(rate_id)
        secs = time.time() - t0
        live = ldpc.build_code(ldpc.LDPC_LADDER[rate_id])
        same = (ours["restart"] == live.restart
                and ours["pi"] == live.pi.tolist()
                and ours["heavy_rows"] == live.heavy_rows.tolist()
                and ours["heavy_shifts"] == live.heavy_shifts.tolist()
                and ours["light_rows"] == live.light_rows.tolist()
                and ours["light_shifts"] == live.light_shifts.tolist()
                and ours["edges"] == list(zip(live.edge_chk.tolist(),
                                              live.edge_var.tolist())))
        report(f"{rate_id} blocks + edges == ldpc.build_code", same,
               f"restart {ours['restart']}, {len(ours['edges'])} edges, "
               f"{secs:.1f} s pure Python")
        digest = hashlib.sha256(edge_bytes(ours["edges"])).hexdigest()
        report(f"{rate_id} sha256(edges) == H_SHA golden",
               digest == H_SHA[rate_id])
        text = document_text(ours)
        for d in data_dirs:
            path = os.path.join(d, rate_id + ".json")
            if os.path.exists(path):
                with open(path, "rb") as f:
                    report(f"{rate_id} == {os.path.relpath(path, root)}",
                           f.read() == text.encode("utf-8"))
    if verbose:
        print("ALL AGREE" if ok else "DISAGREEMENT — see FAIL lines above")
    return ok


if __name__ == "__main__":
    import argparse
    import sys

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", metavar="DIR",
                    help="regenerate the six JSON files into DIR from this "
                         "file alone (no numpy, no hashlib); without it, "
                         "run check() against hashlib, numpy and ldpc.py")
    args = ap.parse_args()
    if args.write:
        for path in write_all(args.write):
            print("wrote", path)
        sys.exit(0)
    sys.exit(0 if check() else 1)
