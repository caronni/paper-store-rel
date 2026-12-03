#!/usr/bin/env python3
"""R2 format self-check, R2-FORMAT v2 (bootstrap/R2-FORMAT.md, 2026-11-06).

Independent of any reader and of gen.py (shares no code with it; stdlib
only).  Reads module grids as text (H lines of W '0'/'1') and re-derives
everything from the spec:
  - shape 358 x 511; every timing module ((r + c) % 2 on r % 17 == 0 or
    c % 17 == 0);
  - the 15 bullseye blocks: ring modules by the spec's q table (and the
    round(sqrt q) rule, cross-checked), the quiet ring 43..56 white, and
    every one of the 79 edge modules (q >= 57) white (85 ink / 92 white /
    79 edge per block);
  - the offsets re-derived by the designer's rule, independently of gen.py's
    sieve: c from 1 up with gcd(2^208 - c, the product of every prime below
    65,536) = 1, the first 1,230 (--all-offsets: every one below 65,536,
    3,334 by the spec); the 1,230 moduli pairwise coprime by direct gcd of
    every pair;
  - every one of the 615 data slots: not white, and its 32 bytes, as one
    big-endian integer, divisible by 4294965721; slot s of page q carries
    offset number 615 q + s; with --payload its 26 bytes are P mod
    (2^208 - c), P the payload as one big-endian integer;
  - over the pages given: the offsets distinct; the reconstruction of P from
    every block (Chinese remainder) passes the reader's guard g < j >> 128
    (j the product of the moduli), equals the payload (--payload) and the
    sidecar's data_sha256 at data_len bytes; N is the exact worst-case
    count (needed_exact: the least N such that the N largest offsets'
    moduli, the worst set, pass the guard on P; the formula
    Nf = ceil((bits(P) + 128) / 208) is printed beside it and can be one
    less); SUBSETS seeded random sets of exactly N blocks give P back, and
    of N - 1 blocks pass the reader's rule (the full set or any one left
    out) never; the top and bottom half of every page alone close; the
    gates: N <= 300, and P neither with the 128 bits just below bit
    208 (Nf - 1) all zero nor with the 104 bits just below it all one;
    every sidecar's blocks_needed equals N;
  - with a sidecar (PREFIX.json beside PREFIX.grid.txt, used when present):
    format, geometry, page, slot_block, slot_offset and slot_offset_index
    equal the grid's, the counts, the bullseye list, data length / SHA-256
    and the files' SHA-256;
  - with --pbm: module_dots, x0, y0 re-derived from the spec (12 dots; the
    grid centred in the 182 x 277 mm usable area at 18 / 10 mm: 426, 441),
    the sidecar's values must equal them; PREFIX.pbm is exactly the grid
    there on a 4960 x 7016 page, nothing inked elsewhere.

Usage: verify_grid.py GRID.txt [GRID.txt ...] [--payload FILE] [--pbm]
                      [--no-sidecar] [--subsets 20] [--all-offsets]
Exit status 0 iff every check passes; every deviation is printed as FAIL.
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
from typing import Any

W_SPEC, H_SPEC, BW_SPEC, BH_SPEC = 358, 511, 21, 30
PER_PAGE, PAGES_SPEC = 615, 2
USED: int = PER_PAGE * PAGES_SPEC          # 1,230 offsets
X_BITS: int = 208                          # modulus 2^208 - c
PRIME_SPEC: int = 4294965721
GUARD_BITS_SPEC: int = 128
MAX_N_SPEC: int = 300
ONES_BITS_SPEC: int = 104
FORMAT_SPEC: str = "R2v2"
RNG_SEED: int = 20261106
INK_Q: set[int] = {0, 4, 5, 13, 16, 17, 18, 20, 32, 34, 36, 37, 40, 41}
BULL: list[tuple[int, int]] = [(bi, bj) for bi in (2, 14, 26) for bj in (2, 8, 14)] + \
                              [(bi, bj) for bi in (8, 20) for bj in (5, 11, 17)]
BULL_RASTER: list[tuple[int, int]] = sorted(BULL)


def local_kind(r: int, c: int) -> str:
    """Block-local (r, c) -> 'ink' / 'white' / 'edge' by the spec text."""
    q = (c - 8) ** 2 + (r - 8) ** 2
    if q >= 57:
        return "edge"
    if q >= 43:
        return "white"
    d = int(round(math.sqrt(q)))     # no ties: sqrt q is never k + 1/2
    by_rule = "ink" if d % 2 == 0 else "white"
    by_table = "ink" if q in INK_Q else "white"
    assert by_rule == by_table, (q, by_rule, by_table)
    return by_table


KIND: list[list[str]] = [[local_kind(r, c) for c in range(16)] for r in range(16)]


def designer_offsets(want: int | None) -> tuple[list[int], float]:
    """The offsets by the gcd rule: c = 1, 2, ... with gcd(2^208 - c, F) = 1,
    F the product of every prime below 65,536; the first `want` (None: all
    c below 65,536)."""
    t0 = time.perf_counter()
    sv = bytearray([1]) * 65536
    sv[0:2] = b"\0\0"
    F = 1
    for p in range(2, 65536):
        if sv[p]:
            sv[p * p::p] = bytes(len(sv[p * p::p]))
            F *= p
    off: list[int] = []
    for c in range(1, 65536):
        if math.gcd((1 << X_BITS) - c, F) == 1:
            off.append(c)
            if want is not None and len(off) == want:
                break
    return off, time.perf_counter() - t0


def bits_to_int(bits: list[int]) -> int:
    return int("".join(map(str, bits)), 2)


class Page:
    path: str
    g: list[list[int]]
    bad_timing: int
    bad_ring: int
    bad_edge: int
    slots: list[tuple[int, int]]
    content: list[tuple[int, int] | None | str]
    bad_check: int
    n_white: int
    side: dict[str, Any] | None
    side_path: str


def check_page(path: str, a: argparse.Namespace, errs: list[str]) -> Page | None:
    """Structural checks of one grid; returns a Page or None."""
    def fail(msg: str) -> None:
        errs.append(f"{os.path.basename(path)}: {msg}")
    pg = Page()
    pg.path = path
    with open(path, "rb") as f:
        raw = f.read()
    lines = raw.decode("ascii").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    h, w = len(lines), len(lines[0]) if lines else 0
    if (w, h) != (W_SPEC, H_SPEC):
        fail(f"grid {w}x{h}, spec {W_SPEC}x{H_SPEC}")
        return None
    for r, ln in enumerate(lines):
        if len(ln) != W_SPEC or set(ln) - {"0", "1"}:
            fail(f"row {r}: bad length or characters")
            return None
    g = [[ord(ch) - 48 for ch in ln] for ln in lines]
    pg.g = g
    pg.bad_timing = sum(1 for r in range(H_SPEC) for c in range(W_SPEC)
                        if (r % 17 == 0 or c % 17 == 0) and g[r][c] != (r + c) % 2)
    if pg.bad_timing:
        fail(f"timing lattice: {pg.bad_timing} wrong modules")
    kinds_count = {k: sum(row.count(k) for row in KIND) for k in ("ink", "white", "edge")}
    if kinds_count != {"ink": 85, "white": 92, "edge": 79}:
        fail(f"bullseye module counts {kinds_count} != 85/92/79")
    pg.bad_ring = pg.bad_edge = 0
    for bi, bj in BULL:
        for r in range(16):
            for c in range(16):
                v = g[17 * bi + 1 + r][17 * bj + 1 + c]
                k = KIND[r][c]
                if k == "edge":
                    pg.bad_edge += v
                elif v != (k == "ink"):
                    pg.bad_ring += 1
    if pg.bad_ring:
        fail(f"bullseye rings: {pg.bad_ring} wrong modules")
    if pg.bad_edge:
        fail(f"bullseye edges: {pg.bad_edge} edge modules inked (v2: all 79 white, no header)")
    be = set(BULL)
    pg.slots = [(bi, bj) for bi in range(BH_SPEC) for bj in range(BW_SPEC) if (bi, bj) not in be]
    if len(pg.slots) != PER_PAGE:
        fail(f"{len(pg.slots)} data slots, spec {PER_PAGE}")
    pg.content = []                 # per slot: (offset, residue), None (white), "BAD"
    pg.bad_check = pg.n_white = 0
    for bi, bj in pg.slots:
        bits: list[int] = []
        for r in range(16):
            bits.extend(g[17 * bi + 1 + r][17 * bj + 1:17 * bj + 17])
        if not any(bits):
            pg.n_white += 1
            pg.content.append(None)
            continue
        v = bits_to_int(bits)
        if v % PRIME_SPEC:
            pg.bad_check += 1
            pg.content.append("BAD")
            continue
        pg.content.append((v >> 240, (v >> 32) & ((1 << X_BITS) - 1)))
    if pg.n_white:
        fail(f"{pg.n_white} white data slots (v2: every slot carries a block)")
    if pg.bad_check:
        fail(f"{pg.bad_check} data blocks fail the block check (not divisible by {PRIME_SPEC})")
    pg.side = None
    sp = path[:-len(".grid.txt")] + ".json" if path.endswith(".grid.txt") else None
    if not a.no_sidecar and sp and os.path.exists(sp):
        with open(sp) as f:
            pg.side = json.load(f)
        pg.side_path = sp
    return pg


def crt(pairs: list[tuple[int, int]]) -> tuple[int, int]:
    """(modulus, residue) pairs -> (g, j): g mod j, j the product."""
    g, j = 0, 1
    for m, r in pairs:
        g += j * ((r - g) * pow(j, -1, m) % m)
        j *= m
    return g, j


def reader_passes(pairs: list[tuple[int, int]]) -> int | None:
    """The reader's rule: the full set, then each set with one block left
    out, the first whose reconstruction g mod x is below x >> 128 -> that
    value (None: no write)."""
    g, j = crt(pairs)
    for m in [1] + [m for m, _ in pairs]:
        x = j // m
        if g % x < x >> GUARD_BITS_SPEC:
            return g % x
    return None


def needed_formula(P: int) -> int:
    return max(1, -(-(P.bit_length() + GUARD_BITS_SPEC) // X_BITS))


def needed_exact(P: int, off: list[int]) -> int:
    """Least N such that any N of the 1,230 blocks pass the guard on P (the
    N largest offsets are the worst set)."""
    j = 1
    for n, c in enumerate(sorted(off, reverse=True), 1):
        j *= (1 << X_BITS) - c
        if P < j >> GUARD_BITS_SPEC:
            return n
    return len(off) + 1


def spec_origin() -> tuple[int, int, int]:
    """(module_dots, x0, y0) from the spec: 12-dot modules, the 358 x 511
    grid centred in the usable area 182 x 277 mm at 18 / 10 mm from the left
    / top edge of an A4 page at 600 dpi: round(offset) + (int(usable) -
    grid) // 2 dots, = (12, 426, 441)."""
    dpm = 600 / 25.4
    md = 12
    x0 = round(18.0 * dpm) + (int(182.0 * dpm) - W_SPEC * md) // 2
    y0 = round(10.0 * dpm) + (int(277.0 * dpm) - H_SPEC * md) // 2
    return md, x0, y0


def check_pbm(pg: Page, errs: list[str]) -> None:
    def fail(msg: str) -> None:
        errs.append(f"{os.path.basename(pg.path)} (pbm): {msg}")
    md, x0, y0 = spec_origin()
    if (md, x0, y0) != (12, 426, 441):
        fail(f"spec origin re-derived as {(md, x0, y0)}, the spec states (12, 426, 441)")
    sd = pg.side
    if sd is not None:
        got = (sd.get("module_dots"), sd.get("x0_dots"), sd.get("y0_dots"))
        if got != (md, x0, y0):
            fail(f"sidecar (module_dots, x0, y0) = {got}, the spec gives {(md, x0, y0)}")
    path = pg.path[:-len(".grid.txt")] + ".pbm"
    with open(path, "rb") as f:
        raw = f.read()
    parts = raw.split(b"\n", 2)
    if parts[0] != b"P4":
        fail("not P4")
        return
    pw, ph = map(int, parts[1].split())
    if (pw, ph) != (4960, 7016):
        fail(f"page {pw}x{ph} dots, A4 at 600 dpi is 4960x7016")
    stride = (pw + 7) // 8
    body = parts[2]
    if len(body) != stride * ph:
        fail(f"body {len(body)} bytes, expected {stride * ph}")
        return
    blank = bytes(stride)
    rows: dict[int, bytes] = {}
    for r in range(H_SPEC):
        s = ("0" * x0 + "".join(ch * md for ch in map(str, pg.g[r]))).ljust(stride * 8, "0")
        rows[r] = int(s, 2).to_bytes(stride, "big")
    bad_rows = 0
    for y in range(ph):
        want = rows[(y - y0) // md] if y0 <= y < y0 + md * H_SPEC else blank
        if body[y * stride:(y + 1) * stride] != want:
            bad_rows += 1
    if bad_rows:
        fail(f"{bad_rows} dot rows differ from the grid placed at ({x0}, {y0}) x {md}")


def check_sidecar(pg: Page, q: int, got_off: list[int | None], payload: bytes | None,
                  P: int | None, errs: list[str]) -> None:
    def fail(msg: str) -> None:
        errs.append(f"{os.path.basename(pg.side_path)}: {msg}")
    sd = pg.side
    assert sd is not None
    for key, val in (("format", FORMAT_SPEC), ("W", W_SPEC), ("H", H_SPEC), ("BW", BW_SPEC),
                     ("BH", BH_SPEC), ("S", PER_PAGE), ("page", q), ("pages", PAGES_SPEC),
                     ("white_slots", 0), ("blocks_on_page", PER_PAGE),
                     ("blocks_all_pages", USED)):
        if sd.get(key) != val:
            fail(f"{key} = {sd.get(key)!r}, grid/spec says {val!r}")
    if [tuple(b) for b in sd.get("slot_block", [])] != pg.slots:
        fail("slot_block differs from the block raster order")
    if sd.get("slot_offset") != got_off:
        n = sum(1 for x, y in zip(sd.get("slot_offset", []), got_off) if x != y)
        fail(f"slot_offset differs from the grid in {n} slots")
    if sd.get("slot_offset_index") != [PER_PAGE * q + s for s in range(PER_PAGE)]:
        fail("slot_offset_index is not 615 q + s")
    if P is not None:
        for key, val in (("payload_bits", P.bit_length()),
                         ("blocks_needed_formula", needed_formula(P))):
            if sd.get(key) != val:
                fail(f"{key} = {sd.get(key)!r}, the payload says {val!r}")
    bl = sd.get("bullseyes", [])
    if [tuple(b["block"]) for b in bl] != BULL_RASTER:
        fail("bullseye list differs from the spec's 15 blocks (raster order)")
    md, x0, y0 = sd.get("module_dots"), sd.get("x0_dots"), sd.get("y0_dots")
    for b in bl:
        bi, bj = b["block"]
        if (b["centre_col"], b["centre_row"]) != (17 * bj + 9, 17 * bi + 9):
            fail(f"bullseye {b['block']}: centre module wrong")
        if b["centre_dots_xy"] != [x0 + md * (17 * bj + 9) + md / 2,
                                   y0 + md * (17 * bi + 9) + md / 2]:
            fail(f"bullseye {b['block']}: centre dots wrong")
    if payload is not None:
        if sd.get("data_len") != len(payload):
            fail(f"data_len {sd.get('data_len')} != the payload's {len(payload)} B")
        if sd.get("data_sha256") != hashlib.sha256(payload).hexdigest():
            fail("data_sha256 != the payload's")
    stem = pg.path[:-len(".grid.txt")]
    for ext, h in sd.get("files", {}).items():
        if os.path.exists(stem + ext):
            with open(stem + ext, "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() != h:
                    fail(f"files[{ext}] sha256 differs from {stem + ext}")
        else:
            fail(f"files[{ext}]: {stem + ext} missing")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("grids", nargs="+")
    ap.add_argument("--payload")
    ap.add_argument("--pbm", action="store_true")
    ap.add_argument("--no-sidecar", action="store_true")
    ap.add_argument("--subsets", type=int, default=20)
    ap.add_argument("--all-offsets", action="store_true")
    a = ap.parse_args(argv)
    errs: list[str] = []
    payload: bytes | None = None
    if a.payload:
        with open(a.payload, "rb") as f:
            payload = f.read()
    P = int.from_bytes(payload, "big") if payload is not None else None
    off, t_sieve_s = designer_offsets(None if a.all_offsets else USED)
    n_exist = len(off)
    if a.all_offsets and n_exist != 3334:
        errs.append(f"{n_exist} offsets below 65,536, the spec says 3,334")
    off = off[:USED]
    t0 = time.perf_counter()
    mods = [(1 << X_BITS) - c for c in off]
    coprime = all(math.gcd(x, y) == 1 for i, x in enumerate(mods) for y in mods[:i])
    if not coprime:
        errs.append("the 1,230 moduli are not pairwise coprime")
    if off[-1] != 24575:
        errs.append(f"the 1,230th offset is {off[-1]}, the spec says 24,575")
    print(f"offsets (gcd rule): {f'{n_exist} exist below 65,536, ' if a.all_offsets else ''}"
          f"the first {len(off)} derived, the 1,230th {off[-1]}, {t_sieve_s:.2f} s; "
          f"pairwise coprime by direct gcd: {coprime} ({time.perf_counter() - t0:.2f} s)")
    index = {c: k for k, c in enumerate(off)}
    pages = [p for p in (check_page(path, a, errs) for path in a.grids) if p is not None]
    if not pages:
        print("\n".join("FAIL: " + e for e in errs) + "\nFAILED")
        return 1
    blocks: dict[int, int] = {}            # offset -> residue
    halves: list[tuple[str, list[int]]] = []
    seen: set[int] = set()
    for pg in pages:
        name = os.path.basename(pg.path)
        got_off = [c[0] if isinstance(c, tuple) else None for c in pg.content]
        if pg.side is not None and "page" in pg.side:
            q, how = pg.side["page"], "sidecar"
        else:
            first = next((c for c in got_off if c in index), None)
            q, how = (index[first] // PER_PAGE if first is not None else 0), "first offset"
        if q in seen:
            errs.append(f"{name}: page {q} given twice")
        seen.add(q)
        if not 0 <= q < PAGES_SPEC:
            errs.append(f"{name}: page {q} beyond the format's {PAGES_SPEC}")
            continue
        bad_order = bad_res = 0
        top: list[int] = []
        bottom: list[int] = []
        for s, c in enumerate(pg.content):
            if not isinstance(c, tuple):
                continue
            cc, res = c
            if off[PER_PAGE * q + s] != cc:
                bad_order += 1
            if P is not None and res != P % ((1 << X_BITS) - cc):
                bad_res += 1
            if cc in blocks:
                errs.append(f"{name}: offset {cc} repeated")
            blocks[cc] = res
            (top if pg.slots[s][0] < 15 else bottom).append(cc)
        halves += [(f"{name} top half", top), (f"{name} bottom half", bottom)]
        if bad_order:
            errs.append(f"{name}: {bad_order} slots off the offset order (slot s of page q: "
                        "offset number 615 q + s)")
        if bad_res:
            errs.append(f"{name}: {bad_res} residues != P mod (2^208 - c)")
        if pg.side is not None:
            check_sidecar(pg, q, got_off, payload, P, errs)
        if a.pbm:
            check_pbm(pg, errs)
        print(f"{pg.path}: page {q} of {PAGES_SPEC} (from the {how}), blocks passing the "
              f"check {PER_PAGE - pg.bad_check - pg.n_white}/615, white {pg.n_white}, offsets "
              f"{got_off[0]}..{got_off[-1]}, order bad {bad_order}, residue bad "
              f"{bad_res if P is not None else 'unchecked'}; timing bad {pg.bad_timing}, ring "
              f"bad {pg.bad_ring}, edge inked {pg.bad_edge}"
              f"{', sidecar checked' if pg.side else ', no sidecar'}"
              f"{', pbm checked' if a.pbm else ''}")
    pairs = [((1 << X_BITS) - c, r) for c, r in sorted(blocks.items())]
    g, j = crt(pairs)
    ok_all = g < j >> GUARD_BITS_SPEC
    if not ok_all:
        errs.append(f"the reconstruction from all {len(pairs)} blocks fails the guard "
                    "(the blocks do not agree on one payload)")
    if P is not None and g != P:
        errs.append("the reconstruction from every block != the payload")
    side0 = next((pg.side for pg in pages if pg.side is not None), None)
    if side0 is not None and ok_all:
        dl = side0.get("data_len", 0)
        if g.bit_length() > 8 * dl or hashlib.sha256(g.to_bytes(dl, "big")).hexdigest() \
                != side0.get("data_sha256"):
            errs.append("the reconstruction at data_len bytes != the sidecar's data_sha256")
    Pg = P if P is not None else g
    n, ne = needed_formula(Pg), needed_exact(Pg, off)
    print(f"reconstruction from all {len(pairs)} blocks: {'passes the guard' if ok_all else 'FAILS'}"
          f"{', == payload' if P is not None and g == P else ''}; P {Pg.bit_length()} bits, "
          f"N = {n} (exact worst case {ne})")
    for pg in pages:
        if pg.side is not None and pg.side.get("blocks_needed") != ne:
            errs.append(f"{os.path.basename(pg.side_path)}: blocks_needed = "
                        f"{pg.side.get('blocks_needed')!r}, the exact worst-case count is {ne}")
    if ne > MAX_N_SPEC:
        errs.append(f"gate: N = {ne} > {MAX_N_SPEC} (a half sheet must close alone)")
    if n >= 2:
        top_bit = X_BITS * (n - 1)
        if Pg >> (top_bit - GUARD_BITS_SPEC) & ((1 << GUARD_BITS_SPEC) - 1) == 0:
            errs.append(f"gate: the {GUARD_BITS_SPEC} bits below bit {top_bit} are all zero")
        if Pg >> (top_bit - ONES_BITS_SPEC) & ((1 << ONES_BITS_SPEC) - 1) == \
                (1 << ONES_BITS_SPEC) - 1:
            errs.append(f"gate: the {ONES_BITS_SPEC} bits below bit {top_bit} are all one")
    rnd = random.Random(RNG_SEED)
    k = min(ne, len(pairs))
    n_ok = n_short = 0
    for _ in range(a.subsets):
        sub = rnd.sample(pairs, k)
        n_ok += reader_passes(sub) == Pg
        n_short += reader_passes(sub[:-1]) is None if k > 1 else 1
    print(f"random sets (seed {RNG_SEED}) of {k}: {n_ok}/{a.subsets} give P; of {k - 1}: "
          f"{n_short}/{a.subsets} write nothing (the reader's rule, one left out included)")
    if len(pairs) >= ne and (n_ok != a.subsets or n_short != a.subsets):
        errs.append("random subsets: the count rule does not hold")
    for label, cs in halves:
        hp = [((1 << X_BITS) - c, blocks[c]) for c in cs]
        got = reader_passes(hp)
        print(f"{label}: {len(cs)} blocks, {'closes' if got == Pg else 'does not close'}")
        if got is not None and got != Pg:
            errs.append(f"{label}: a WRONG reconstruction passes")
        if len(cs) >= ne and got != Pg:
            errs.append(f"{label}: {len(cs)} >= N blocks and no close")
    for e in errs:
        print("FAIL:", e)
    print("PASS" if not errs else f"FAILED ({len(errs)} deviations)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
