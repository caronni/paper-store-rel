#!/usr/bin/env python3
"""R2 page generator, R2-FORMAT v2 (bootstrap/R2-FORMAT.md, 2026-11-06).

payload bytes -> the two R2 pages.  Each page is written as a 600-dpi A4
bitmap (PBM P4 and PNG, ink = 1), the module grid as text (H lines of W
'0'/'1', the loupe path's input) and a JSON sidecar.  Generator side only:
numpy/PIL allowed here, never in typed code.

The page, per the spec:
  - grid W x H = 358 x 511 modules (BW 21 x BH 30 blocks of 16 x 16), 12 dots
    per module, origin x0 = 426, y0 = 441 dots on the A4 page (the grid
    centred in the 182 x 277 mm usable area at 18 / 10 mm from the left /
    top edge); nothing is inked outside the grid;
  - timing lattice: rows/columns r % 17 == 0, c % 17 == 0, value (r + c) % 2;
  - 15 bullseye blocks at (bi, bj) in {2,14,26} x {2,8,14} and
    {8,20} x {5,11,17}; ring rule by q = dx^2 + dy^2 (dx = c - 8, dy = r - 8
    block-local): q <= 42 ink iff round(sqrt q) even, 43..56 white, q >= 57
    one of the 79 EDGE modules, every one of them white (v2: no header);
  - the 615 other blocks are data slots, every one of them a distinct block
    of 32 bytes, bits row-major MSB first:
        bytes 0-1    offset c, big-endian
        bytes 2-27   P mod (2^208 - c), big-endian (26 bytes)
        bytes 28-31  check: the 32 bytes as one big-endian integer are
                     divisible by the prime 4294965721
    P = the payload bytes as one big-endian integer.  The offsets are the
    first 1,230 c in 1..65535 for which 2^208 - c has no prime factor below
    65,536 (3,334 exist; the 1,230th is 24,575); slot s of page q (s = the
    s-th non-bullseye block in block raster order) carries offset number
    615 q + s.  Two pages always.  No white slot, no copies, no placement.
  - the reader rebuilds P from any blocks whose moduli multiply past P with
    a 128-bit margin: N = ceil((bits(P) + 128) / 208) distinct blocks.

Refused payloads (the gates; nothing is written; message on stderr; exit
status):
  3  STRUCTURED: N - 1 blocks would pass the reader's guard (the 128 bits
     just below bit 208 (N - 1) of P all zero, or the 104 bits just below
     it all one; gate_structured).  The status is v1's orientation refusal's
     (EXIT_ORIENTATION is this status); the statuses are gen.py's own, set
     by gate_payload (build.py, whose retry was keyed on 3, is retired
     2026-11-06; make_typed.frontier calls gate_payload in process and
     takes the next tuple).  A caller changes the payload and retries;
  4  EMPTY: P = 0 (an empty payload, or one of zero bytes only);
  5  TOO LONG: N > 300 (gate_count: a half sheet must close alone).
  In-process callers get gen.PayloadRefused (.code = that status) from
  gate_payload / build_grid / write_page.

Usage:
  gen.py capacity
  gen.py page  PAYLOAD OUTPREFIX [--page P] [--module-dots 12]
               [--offset O] [--length N]
      writes OUTPREFIX.{pbm,png,grid.txt,json} for page P (default 0)
  gen.py pages PAYLOAD OUTPREFIX [--module-dots 12] [--offset O] [--length N]
      writes OUTPREFIX_p{P}.{pbm,png,grid.txt,json} for both pages
--offset/--length slice the payload file before encoding (as in v0).
--module-dots changes only the physical module size; the spec is 12.
Deterministic: a re-run writes byte-identical files.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import zlib
from typing import Any

import numpy as np
from PIL import Image

FORMAT: str = "R2v2"
SPEC: str = "bootstrap/R2-FORMAT.md v2 (2026-11-06)"
DPI: int = 600
MM: float = DPI / 25.4                     # dots per mm
PAGE_W_DOTS: int = 4960                    # A4 210 mm at 600 dpi
PAGE_H_DOTS: int = 7016                    # A4 297 mm at 600 dpi
# Usable area 182 x 277 mm: 10 mm margins, 18 mm gutter on the bound edge
# (the left edge of every page).
USABLE_X0_MM, USABLE_Y0_MM = 18.0, 10.0
USABLE_W_MM, USABLE_H_MM = 182.0, 277.0
MODULE_DOTS: int = 12
BW, BH = 21, 30
W, H = 17 * BW + 1, 17 * BH + 1            # 358 x 511 modules
BLOCK: int = 16                            # block side, modules
BLOCK_BYTES: int = 32
BULLSEYES: list[tuple[int, int]] = sorted(
    [(bi, bj) for bi in (2, 14, 26) for bj in (2, 8, 14)]
    + [(bi, bj) for bi in (8, 20) for bj in (5, 11, 17)])
INK_Q: tuple[int, ...] = (0, 4, 5, 13, 16, 17, 18, 20, 32, 34, 36, 37, 40, 41)

# ---- the block code ----------------------------------------------------------
PRIME: int = 4294965721                    # 2^32 - 1575: the block check
OFFSET_BYTES, RESIDUE_BYTES, CHECK_BYTES = 2, 26, 4
MODULUS_BITS: int = 8 * RESIDUE_BYTES      # 208: modulus 2^208 - c
OFFSET_LIMIT: int = 1 << 16                # c < 2^16, the 2-byte field
SIEVE_PRIME_LIMIT: int = 1 << 16           # no prime factor of 2^208 - c below
PAGES: int = 2
SLOTS_PER_PAGE: int = BW * BH - len(BULLSEYES)              # 615
OFFSETS_USED: int = PAGES * SLOTS_PER_PAGE                  # 1,230
GUARD_BITS: int = 128                      # the reader's margin, g < j >> 128
MAX_BLOCKS: int = 300                      # gate_count
ONES_GUARD_BITS: int = 104                 # gate_structured, the all-ones side
# The largest payload the count gate admits: bits(P) + 128 <= 208 * 300.
MAX_PAYLOAD_BITS: int = MODULUS_BITS * MAX_BLOCKS - GUARD_BITS   # 62,272
MAX_PAYLOAD_BYTES: int = MAX_PAYLOAD_BITS // 8                     # 7,784


# ---- the bullseye block --------------------------------------------------------
def ring_class(r: int, c: int) -> str:
    """Block-local module (r, c), 0..15 -> 'ink' | 'white' | 'edge'."""
    dx, dy = c - 8, r - 8
    q = dx * dx + dy * dy
    if q >= 57:
        return "edge"                        # white on the page (v2)
    if q >= 43:
        return "white"                       # ring 7, the quiet ring
    d = math.isqrt(q)
    if q - d * d > d:                        # q > d^2 + d  <=>  sqrt q > d + 1/2
        d += 1
    return "ink" if d % 2 == 0 else "white"


RING: list[list[str]] = [[ring_class(r, c) for c in range(BLOCK)] for r in range(BLOCK)]
EDGE_MODULES: list[tuple[int, int]] = [(r, c) for r in range(BLOCK) for c in range(BLOCK)
                                       if RING[r][c] == "edge"]
assert len(EDGE_MODULES) == 79
assert sorted({(r - 8) ** 2 + (c - 8) ** 2 for r in range(BLOCK)
               for c in range(BLOCK) if RING[r][c] == "ink"}) == list(INK_Q)


def bullseye_tile() -> np.ndarray:
    """The 16 x 16 bullseye block: the rings, the quiet ring, the 79 edge
    modules white."""
    return np.array([[1 if v == "ink" else 0 for v in row] for row in RING], dtype=np.uint8)


def crc32(b: bytes) -> int:
    """The payload's CRC-32, for the manifest only (no v2 field carries it)."""
    return zlib.crc32(b) & 0xFFFFFFFF


# ---- the offsets ---------------------------------------------------------------
def primes_below(n: int) -> list[int]:
    sv = bytearray([1]) * n
    sv[0:2] = b"\0\0"
    for i in range(2, math.isqrt(n - 1) + 1):
        if sv[i]:
            sv[i * i::i] = bytes(len(sv[i * i::i]))
    return [i for i in range(n) if sv[i]]


_OFFSETS: list[list[int]] = []


def all_offsets() -> list[int]:
    """Every c in [1, 2^16) with 2^208 - c free of primes below 2^16, in
    increasing order (3,334 of them).  The sieve: for every prime p below
    2^16 the c with c = 2^208 mod p are struck (p divides 2^208 - c).
    Why they are coprime: a common prime factor of 2^208 - c and 2^208 - c'
    divides c' - c, which is below 2^16, and no prime below 2^16 divides
    either modulus."""
    if not _OFFSETS:
        ok = bytearray([1]) * OFFSET_LIMIT
        ok[0] = 0
        for p in primes_below(SIEVE_PRIME_LIMIT):
            r = pow(2, MODULUS_BITS, p)
            ok[r::p] = bytes(len(ok[r::p]))
        _OFFSETS.append([c for c in range(OFFSET_LIMIT) if ok[c]])
    return _OFFSETS[0]


def offsets() -> list[int]:
    """The 1,230 offsets of the format: page q's slot s carries offsets()[615 q + s]."""
    return all_offsets()[:OFFSETS_USED]


def page_offsets(q: int) -> list[int]:
    return offsets()[SLOTS_PER_PAGE * q:SLOTS_PER_PAGE * (q + 1)]


def modulus(c: int) -> int:
    return (1 << MODULUS_BITS) - c


# ---- the count rule and the gates ------------------------------------------------
def payload_integer(data: bytes) -> int:
    """P: the payload bytes as one big-endian integer (leading zero bytes
    carry nothing; the chain's cm2 container never starts with one)."""
    return int.from_bytes(data, "big")


def blocks_needed_formula(P: int) -> int:
    """The count rule: N = ceil((bits(P) + 128) / 208) distinct blocks."""
    return max(1, -(-(P.bit_length() + GUARD_BITS) // MODULUS_BITS))


def blocks_needed(P: int) -> int:
    """The least N for which ANY N distinct blocks of the 1,230 pass the
    reader's guard on the true P (P < j >> 128, j the product of their
    moduli): the N smallest moduli, the largest offsets, are the worst set.
    It equals the formula except for a P just below a power of two (its
    top ~185 bits all one), where the worst sets need one block more."""
    j, n = 1, 0
    for c in reversed(offsets()):
        j *= modulus(c)
        n += 1
        if P < j >> GUARD_BITS:
            return n
    return n + 1                           # past the pages: gate_count refuses it


class PayloadRefused(Exception):
    """A payload the spec does not print; .code is gen.py's exit status."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


EXIT_STRUCTURED, EXIT_EMPTY, EXIT_TOO_LONG = 3, 4, 5
# The exit statuses are gen.py's own (gate_payload's refusals); 3 keeps v1's
# orientation status for the structured case.  build.py, which retried on 3
# with a newline appended to the bundle, is retired 2026-11-06.
EXIT_ORIENTATION: int = EXIT_STRUCTURED


def gate_nonempty(P: int) -> None:
    """P = 0 carries nothing (an empty payload or zero bytes only); the spec
    prints no page without data."""
    if P == 0:
        raise PayloadRefused(EXIT_EMPTY, "REFUSED: empty payload (P = 0); the "
                             "spec prints no page without data")


def gate_count(P: int) -> int:
    """N at or under 300.  Why 300: a half sheet must close alone; the top
    half of a page holds 306 whole blocks, the bottom 309.  -> N (the
    exact worst-case count, blocks_needed)."""
    n = blocks_needed(P)
    if n > MAX_BLOCKS:
        raise PayloadRefused(EXIT_TOO_LONG, (
            f"REFUSED: the payload needs {n} blocks (bits {P.bit_length()}); the "
            f"gate is {MAX_BLOCKS}, so that half a sheet closes alone: at most "
            f"{MAX_PAYLOAD_BITS} bits = {MAX_PAYLOAD_BYTES} B"))
    return n


def structured_windows(P: int) -> tuple[int, int, int]:
    """-> (N, the 128 bits of P just below bit 208 (N - 1), the 104 bits
    just below it), N the count rule's (blocks_needed_formula)."""
    n = blocks_needed_formula(P)
    top = MODULUS_BITS * (n - 1)
    if n < 2:
        return n, -1, -1
    return (n, P >> (top - GUARD_BITS) & ((1 << GUARD_BITS) - 1),
            P >> (top - ONES_GUARD_BITS) & ((1 << ONES_GUARD_BITS) - 1))


def gate_structured(P: int) -> None:
    """Refuse a payload on which N - 1 blocks would pass the reader's guard.
    Why it can happen: every modulus is X - c with X = 2^208 and c < 2^15,
    so for j the product of N - 1 of them, X^(N-1) = S X^(N-2) (mod j) up
    to terms 2^160 times smaller, S the sum of their offsets (below 2^23 for
    any 299).  Write P = H X^(N-1) + L, L < X^(N-1); the count rule leaves
    H at most 80 bits.  Then P mod j is about
      (a) L + H S X^(N-2), below the guard j >> 128 ~ 2^80 X^(N-2) only if
          L < 2^80 X^(N-2): the 128 bits just below bit 208 (N - 1) zero;
      (b) or, when that sum reaches j, (H + 1) S X^(N-2) - (X^(N-1) - L),
          below the guard only if X^(N-1) - L < (H + 1) S X^(N-2) < 2^103
          X^(N-2): the 104 bits just below bit 208 (N - 1) all one.
    Either way the false pass is a property of P, whichever blocks are held,
    and the reader would write a wrong result from N - 1 blocks (measured
    under the 64-bit guard: headerless/RESULTS.md section 5; the all-one
    side under the 128-bit guard: stage2-revamp/landA/probe_ones.py).  A
    cm2 stream hits either window about once in 2^104.  N = 1 needs no
    gate: no blocks never pass."""
    n, zeros_window, ones_window = structured_windows(P)
    if n < 2:
        return
    if zeros_window == 0:
        raise PayloadRefused(EXIT_STRUCTURED, (
            f"REFUSED: the {GUARD_BITS} bits of the payload just below bit "
            f"{MODULUS_BITS * (n - 1)} are all zero, so {n - 1} blocks would pass "
            f"the reader's guard and decode wrong; change the payload and retry "
            "(make_typed.frontier takes the next orders tuple)"))
    if ones_window == (1 << ONES_GUARD_BITS) - 1:
        raise PayloadRefused(EXIT_STRUCTURED, (
            f"REFUSED: the {ONES_GUARD_BITS} bits of the payload just below bit "
            f"{MODULUS_BITS * (n - 1)} are all one, so {n - 1} blocks would pass "
            f"the reader's guard and decode wrong; change the payload and retry "
            "(make_typed.frontier takes the next orders tuple)"))


def gate_payload(data: bytes) -> tuple[int, int]:
    """Every gate, in order -> (P, N); PayloadRefused otherwise."""
    P = payload_integer(data)
    gate_nonempty(P)
    n = gate_count(P)
    gate_structured(P)
    return P, n


# ---- the block ---------------------------------------------------------------------
def check_bytes(body28: bytes) -> bytes:
    """The 4 check bytes C = -(body * 2^32) mod p: the 32-byte block, as one
    big-endian integer, is then divisible by p."""
    return ((-int.from_bytes(body28, "big") << 32) % PRIME).to_bytes(CHECK_BYTES, "big")


def block_bytes(P: int, c: int) -> bytes:
    """The 32-byte block of offset c: c | P mod (2^208 - c) | check."""
    body = c.to_bytes(OFFSET_BYTES, "big") + (P % modulus(c)).to_bytes(RESIDUE_BYTES, "big")
    out = body + check_bytes(body)
    assert int.from_bytes(out, "big") % PRIME == 0
    return out


# ---- geometry ---------------------------------------------------------------------
def geometry(module_dots: int = MODULE_DOTS) -> dict[str, Any]:
    uw = int(USABLE_W_MM * MM)
    uh = int(USABLE_H_MM * MM)
    if W * module_dots > uw or H * module_dots > uh:
        raise SystemExit(f"grid {W}x{H} @ {module_dots} dots exceeds the "
                         f"usable area {uw}x{uh} dots")
    x0 = round(USABLE_X0_MM * MM) + (uw - W * module_dots) // 2
    y0 = round(USABLE_Y0_MM * MM) + (uh - H * module_dots) // 2
    return dict(module_dots=module_dots, BW=BW, BH=BH, W=W, H=H, S=SLOTS_PER_PAGE,
                x0_dots=x0, y0_dots=y0, page_w_dots=PAGE_W_DOTS,
                page_h_dots=PAGE_H_DOTS, dpi=DPI,
                # the callers' capacity_bytes x n_pages stays the payload limit:
                capacity_bytes=MAX_PAYLOAD_BYTES // PAGES,
                capacity_payload_bytes=MAX_PAYLOAD_BYTES)


def slot_blocks() -> list[tuple[int, int]]:
    """Data slot s -> (bi, bj): block raster order, bullseyes skipped."""
    be = set(BULLSEYES)
    return [(bi, bj) for bi in range(BH) for bj in range(BW) if (bi, bj) not in be]


def half_counts() -> dict[str, int]:
    """Whole data blocks in each half of a page (block rows 0-14 / 15-29,
    block columns 0-9 / 11-20; column 10 straddles the centre line)."""
    sb = slot_blocks()
    return dict(top=sum(bi < 15 for bi, _ in sb), bottom=sum(bi >= 15 for bi, _ in sb),
                left=sum(bj < 10 for _, bj in sb), right=sum(bj > 10 for _, bj in sb))


def n_pages(length: int) -> int:
    """Two pages always (kept for the callers e2e.py and make_typed.py; build.py, retired 2026-11-06, called it too)."""
    return PAGES


def n_blocks_for_length(length_bytes: int) -> int:
    """The count rule's N for a payload of that many bytes with its top bit
    set: the most such a payload can need (the exact count is
    blocks_needed(P))."""
    return max(1, -(-(8 * length_bytes + GUARD_BITS) // MODULUS_BITS))


# v2 has no chunks; this is the block count of the count rule for that
# length.  Kept only for the retired callers that record 'chunks' (build.py,
# and format-round/measure/e2e_fr.py beside the format round's
# gen_variant.py, retired 2026-11-06); it may go.
n_chunks = n_blocks_for_length


def build_grid(data: bytes, p: int) -> tuple[np.ndarray, dict[str, Any]]:
    """-> (grid uint8 H x W, record dict) for page p of data."""
    if not 0 <= p < PAGES:
        raise SystemExit(f"page {p} out of range: the format is {PAGES} pages")
    P, n = gate_payload(data)
    grid = np.zeros((H, W), dtype=np.uint8)
    rr, cc = np.mgrid[0:H, 0:W]
    timing = (rr % 17 == 0) | (cc % 17 == 0)
    grid[timing] = ((rr + cc) % 2)[timing]
    tile = bullseye_tile()
    for bi, bj in BULLSEYES:
        grid[17 * bi + 1:17 * bi + 17, 17 * bj + 1:17 * bj + 17] = tile
    sb = slot_blocks()
    offs = page_offsets(p)
    for (bi, bj), c in zip(sb, offs):
        bits = np.unpackbits(np.frombuffer(block_bytes(P, c), dtype=np.uint8))
        grid[17 * bi + 1:17 * bi + 17, 17 * bj + 1:17 * bj + 17] = bits.reshape(BLOCK, BLOCK)
    allo = all_offsets()
    nf, zw, ow = structured_windows(P)
    rec = dict(page=p, pages=PAGES,
               slot_order="raster: slot s of page q carries offset number 615 q + s",
               slot_block=[list(b) for b in sb],
               slot_offset=offs,
               slot_offset_index=[SLOTS_PER_PAGE * p + s for s in range(len(sb))],
               white_slots=0, blocks_on_page=len(sb), blocks_all_pages=OFFSETS_USED,
               payload_bits=P.bit_length(),
               blocks_needed=n, blocks_needed_formula=nf,
               half_sheet_blocks=half_counts(),
               block=dict(layout="offset c BE16 | P mod (2^208 - c) BE 26 B | check BE32",
                          prime=PRIME, check="the 32 bytes as one big-endian integer = 0 mod prime",
                          modulus_bits=MODULUS_BITS),
               offsets=dict(rule="c in [1, 65536) with 2^208 - c free of primes below 65536, "
                                 "increasing; the first 1,230 used, page 1 the first 615",
                            exist=len(allo), used=OFFSETS_USED, first=allo[0],
                            last_used=allo[OFFSETS_USED - 1], page_first=offs[0],
                            page_last=offs[-1]),
               guard=dict(bits=GUARD_BITS, rule="N = ceil((bits(P) + 128) / 208)"),
               gates=dict(max_blocks=MAX_BLOCKS, max_payload_bits=MAX_PAYLOAD_BITS,
                          max_payload_bytes=MAX_PAYLOAD_BYTES,
                          structured_zero_bits=GUARD_BITS,
                          structured_one_bits=ONES_GUARD_BITS,
                          zeros_window_hex=f"{zw:032x}" if zw >= 0 else None,
                          ones_window_hex=f"{ow:026x}" if ow >= 0 else None),
               bullseye_edge="all 79 edge modules (q >= 57) white; no header")
    return grid, rec


def bullseye_record(g: dict[str, Any]) -> list[dict[str, Any]]:
    md, x0, y0 = g["module_dots"], g["x0_dots"], g["y0_dots"]
    out = []
    for k, (bi, bj) in enumerate(BULLSEYES):
        c, r = 17 * bj + 9, 17 * bi + 9
        out.append(dict(index=k, block=[bi, bj], centre_col=c, centre_row=r,
                        centre_dots_xy=[x0 + md * c + md / 2, y0 + md * r + md / 2]))
    return out


# ---- output ------------------------------------------------------------------------
def render(grid: np.ndarray, g: dict[str, Any]) -> np.ndarray:
    md = g["module_dots"]
    page = np.zeros((g["page_h_dots"], g["page_w_dots"]), dtype=np.uint8)
    big = np.kron(grid, np.ones((md, md), dtype=np.uint8))
    y0, x0 = g["y0_dots"], g["x0_dots"]
    page[y0:y0 + big.shape[0], x0:x0 + big.shape[1]] = big
    return page


def write_pbm(path: str, page: np.ndarray) -> None:
    h, w = page.shape
    with open(path, "wb") as f:
        f.write(b"P4\n%d %d\n" % (w, h))
        f.write(np.packbits(page, axis=1).tobytes())


def write_png(path: str, page: np.ndarray) -> None:
    Image.fromarray(((1 - page) * 255).astype(np.uint8)).convert("1").save(path, dpi=(DPI, DPI))


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def write_page(data: bytes, p: int, out: str, module_dots: int = MODULE_DOTS) -> dict[str, Any]:
    g = geometry(module_dots)
    grid, rec = build_grid(data, p)
    page = render(grid, g)
    with open(out + ".grid.txt", "w", newline="\n") as f:
        for row in grid:
            f.write("".join("01"[v] for v in row) + "\n")
    write_pbm(out + ".pbm", page)
    write_png(out + ".png", page)
    side = dict(format=FORMAT, spec=SPEC, **g, ink=1,
                data_len=len(data), data_crc32=crc32(data),
                data_sha256=hashlib.sha256(data).hexdigest(),
                bullseyes=bullseye_record(g), **rec)
    side["files"] = {ext: sha256_file(out + ext) for ext in (".grid.txt", ".pbm", ".png")}
    with open(out + ".json", "w") as f:
        json.dump(side, f, indent=1)
    print(f"{out}: page {p + 1} of {PAGES}, offsets {rec['slot_offset'][0]}.."
          f"{rec['slot_offset'][-1]} (numbers {rec['slot_offset_index'][0]}.."
          f"{rec['slot_offset_index'][-1]}), 615 blocks; payload {len(data)} B, "
          f"{rec['payload_bits']} bits, {rec['blocks_needed']} blocks needed "
          f"(formula {rec['blocks_needed_formula']}); crc 0x{crc32(data):08x}")
    for ext, h in side["files"].items():
        print(f"  {ext:10s} {h}")
    return side


def read_payload(a: argparse.Namespace) -> bytes:
    with open(a.payload, "rb") as f:
        data = f.read()[a.offset:]
    if a.length is not None:
        data = data[:a.length]
    return data


def cmd_capacity(_a: argparse.Namespace) -> None:
    g = geometry()
    hc = half_counts()
    print(f"grid {g['W']}x{g['H']} modules ({g['BW']}x{g['BH']} blocks) at "
          f"{g['module_dots']} dots = {g['W'] * g['module_dots'] / MM:.1f} x "
          f"{g['H'] * g['module_dots'] / MM:.1f} mm, origin "
          f"({g['x0_dots']}, {g['y0_dots']}) dots")
    print(f"blocks {BW * BH}: bullseyes {len(BULLSEYES)}, data slots {g['S']} per page, "
          f"{PAGES} pages, {OFFSETS_USED} blocks; offsets {len(all_offsets())} exist, "
          f"the {OFFSETS_USED}th {offsets()[-1]}")
    print(f"half a page holds top {hc['top']}, bottom {hc['bottom']}, left {hc['left']}, "
          f"right {hc['right']} whole blocks")
    print(f"max payload {MAX_PAYLOAD_BITS} bits = {MAX_PAYLOAD_BYTES} B "
          f"({MAX_BLOCKS} blocks, the count gate)")


def cmd_page(a: argparse.Namespace) -> None:
    write_page(read_payload(a), a.page, a.outprefix, a.module_dots)


def cmd_pages(a: argparse.Namespace) -> None:
    data = read_payload(a)
    gate_payload(data)                 # nothing written when refused
    for p in range(PAGES):
        write_page(data, p, f"{a.outprefix}_p{p}", a.module_dots)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("capacity").set_defaults(fn=cmd_capacity)
    for name, fn in (("page", cmd_page), ("pages", cmd_pages)):
        q = sp.add_parser(name)
        q.add_argument("payload")
        q.add_argument("outprefix")
        if name == "page":
            q.add_argument("--page", type=int, default=0)
        q.add_argument("--module-dots", type=int, default=MODULE_DOTS)
        q.add_argument("--offset", type=int, default=0)
        q.add_argument("--length", type=int)
        q.set_defaults(fn=fn)
    a = ap.parse_args(argv)
    try:
        a.fn(a)
    except PayloadRefused as e:
        print(f"gen.py: {e}", file=sys.stderr)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
