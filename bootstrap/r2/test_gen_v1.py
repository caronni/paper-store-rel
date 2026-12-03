#!/usr/bin/env python3
"""Tests for the R2 generator, verifier, genie and camera, R2-FORMAT v2
(2026-11-06; the file keeps its v1 name for its callers and the record).

  env/bin/python bootstrap/r2/test_gen_v1.py
  env/bin/python -m pytest bootstrap/r2/test_gen_v1.py

Work goes to private directories, never a path another process shares:
under pytest each test writes to its own tmp_path and the shared payloads
and pages are built once per worker process under tmp_path_factory (move
both with --basetemp); as a script, to a fresh bootstrap/build/w1/test/run-*
directory per run (gitignored; R2_TEST_OUT=DIR names the directory
instead).  2026-11-06: a single OUT shared by every xdist worker let one
worker truncate main_p0.grid.txt while another read it (IndexError in
test_bullseye / test_round_trip, a bad sidecar).  Every random payload is
seeded.  Checks:
  geometry     358 x 511 modules, 21 x 30 blocks, 615 data slots, 15
               bullseyes (none at a page corner), origin (426, 441), two
               pages always, the half-page block counts 306 / 309 / 292 /
               293, the capacity CLI
  sieve        3,334 offsets, the first 33, the 1,230th 24,575; equal to
               the gcd rule (2^208 - c coprime to every prime below 65,536)
               for every c up to 24,575; the 1,230 moduli pairwise coprime;
               page 1 the first 615 in raster order, page 2 the next 615
  block        the check bytes make every block divisible by 4294965721;
               the residues are P mod (2^208 - c); no 1- or 2-module flip
               of a block passes the check (seeded sample)
  gates        empty / zero payload refused (exit 4); the count gate at
               300 blocks (7,784 B accepted, 7,785 B refused, exit 5); the
               structured case, the 128 zero bits and the 104 one bits just
               below bit 208 (N - 1), refused (exit 3, nothing written, page
               and pages), a window with one bit off accepted; with the
               gate bypassed, N - 1 blocks pass the reader's rule with a
               WRONG value on both refused shapes (the reason for the gate)
  sidecar      R2v2, the offset fields equal the grid's, the manifest hash
               fields, no chunk / copy / header / placement field left
  round trip   the residue reconstruction from the decoded grids: any N
               blocks (seeded sets) give P, N - 1 never (the reader's rule,
               one left out included), each page alone, each top / bottom
               half alone, the two top-left quarters pooled, one wrong
               block among N + 1 healed by the leave-one-out; the 1-byte
               and the 7,784-byte payloads
  bullseye     85 ink / 92 white / 79 edge modules per block, on the rule
               and on every generated bullseye block; all 79 edge modules
               white
  verify       verify_grid.py PASS (--payload --pbm) on both pages, on each
               page alone, on the 1-byte and the 7,784-byte payloads
  determinism  gen twice -> byte-identical files; camera twice -> byte-
               identical PGM and truth
  negatives    verify_grid FAILS on a flipped data bit, timing module, ring
               module, an inked edge module, two swapped blocks, a blanked
               slot, a block of another payload's page (with --payload and,
               without it, by the reconstruction), a tampered sidecar, a
               flipped PBM dot, a wrong payload, a sidecar x0 off by one
  camera       v0 regression and build/r2 replay (where present), rot90 =
               exact quarter turns with the homography composed, the truth
               genie at 0 module errors through crop + rot90 and a crop-T
               cut, damage block records, the genie's residue close on a
               whole page and not on a quarter
Exit status 0 iff every check passes.
"""
import concurrent.futures as cf
import hashlib
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Callable, Iterator

import numpy as np

HERE: str = os.path.dirname(os.path.abspath(__file__))
ROOT: str = os.path.dirname(HERE)
# OUT: the running test's private directory; FIX_DIR: the process's private
# directory for the shared fixtures.  Set by _private_dirs (pytest) or main().
OUT: str = ""
FIX_DIR: str = ""
PY: str = sys.executable
GEN: str = os.path.join(HERE, "gen.py")
VER: str = os.path.join(HERE, "verify_grid.py")
CAM: str = os.path.join(HERE, "camera.py")
sys.path.insert(0, HERE)
import gen  # noqa: E402
import genie  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
X: int = 1 << 208
BULL: list[tuple[int, int]] = sorted([(bi, bj) for bi in (2, 14, 26) for bj in (2, 8, 14)]
                                     + [(bi, bj) for bi in (8, 20) for bj in (5, 11, 17)])
SLOTS: list[tuple[int, int]] = [(bi, bj) for bi in range(30) for bj in range(21)
                                if (bi, bj) not in BULL]


def check(name: str, ok: Any, detail: Any = "") -> None:
    detail = str(detail).replace("\n", " | ")
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'  -- ' + detail if detail else ''}")


def failures_since(n0: int) -> list[str]:
    return [f"{r[0]} -- {r[2]}" for r in RESULTS[n0:] if not r[1]]


def first_fail(out: str) -> str:
    ls = [ln for ln in out.split("\n") if ln.startswith("FAIL")]
    return ls[0][:150] if ls else out.strip().split("\n")[-1][:150]


def run(argv: list[str]) -> tuple[int, str]:
    p = subprocess.run(argv, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_grid(prefix: str) -> list[list[int]]:
    with open(prefix + ".grid.txt") as f:
        return [[int(ch) for ch in ln.strip()] for ln in f]


def block_int(g: list[list[int]], b: tuple[int, int]) -> int:
    bi, bj = b
    bits = [g[17 * bi + 1 + r][17 * bj + 1 + c] for r in range(16) for c in range(16)]
    return int("".join(map(str, bits)), 2)


def decode_blocks(g: list[list[int]]) -> list[tuple[int, int] | None]:
    """Per data slot: (offset, residue) if the block passes its check, else None."""
    out: list[tuple[int, int] | None] = []
    for b in SLOTS:
        v = block_int(g, b)
        out.append((v >> 240, (v >> 32) % (1 << 208)) if v and v % gen.PRIME == 0 else None)
    return out


def crt(pairs: list[tuple[int, int]]) -> tuple[int, int]:
    g, j = 0, 1
    for m, r in pairs:
        g += j * ((r - g) * pow(j, -1, m) % m)
        j *= m
    return g, j


def reader_rule(blocks: list[tuple[int, int]]) -> int | None:
    """The reader's close: (offset, residue) -> the full set, then each set
    with one left out; the first g % x below x >> 128, else None."""
    pairs = [(X - c, r) for c, r in blocks]
    g, j = crt(pairs)
    for m in [1] + [m for m, _ in pairs]:
        x = j // m
        if g % x < x >> 128:
            return g % x
    return None


def payload(name: str, data: bytes, out_dir: str | None = None) -> str:
    p = os.path.join(out_dir or OUT, f"{name}.bin")
    open(p, "wb").write(data)
    return p


def rand_payload(n_bytes: int, seed: int) -> bytes:
    b = bytearray(random.Random(seed).randbytes(n_bytes))
    b[0] |= 0x80                              # the top bit set: bits = 8 n
    return bytes(b)


def gen_pages(payload_path: str, prefix: str) -> list[str]:
    rc, out = run([PY, GEN, "pages", payload_path, prefix])
    assert rc == 0, out
    return [f"{prefix}_p{q}" for q in range(gen.PAGES)]


def verify(prefixes: list[str], payload_path: str | None = None,
           extra: tuple[str, ...] | list[str] = ()) -> tuple[int, str]:
    argv = [PY, VER] + [p + ".grid.txt" for p in prefixes] + list(extra)
    if payload_path:
        argv += ["--payload", payload_path]
    return run(argv + ["--subsets", "5"])


_FIX: dict[str, Any] = {}


def fixtures() -> dict[str, Any]:
    """The shared payloads and pages, built once per process in FIX_DIR (private
    to the process; the tests only read them)."""
    if not _FIX:
        assert FIX_DIR, "FIX_DIR unset: run under pytest or through main()"
        d = FIX_DIR
        os.makedirs(d, exist_ok=True)
        main_pl = payload("p5613", rand_payload(5613, 5613), d)
        other_pl = payload("q5613", rand_payload(5613, 5614), d)
        tiny_pl = payload("p1", b"\x5a", d)
        max_pl = payload("p7784", rand_payload(gen.MAX_PAYLOAD_BYTES, 7784), d)
        _FIX.update(main_pl=main_pl, other_pl=other_pl, tiny_pl=tiny_pl, max_pl=max_pl,
                    main=gen_pages(main_pl, os.path.join(d, "main")),
                    other=gen_pages(other_pl, os.path.join(d, "other")),
                    tiny=gen_pages(tiny_pl, os.path.join(d, "tiny")),
                    max=gen_pages(max_pl, os.path.join(d, "max")))
    return _FIX


try:
    import pytest
except ImportError:                               # the script runs without pytest
    pytest = None  # type: ignore[assignment]

if pytest is not None:
    @pytest.fixture(autouse=True)
    def _private_dirs(tmp_path: Any, tmp_path_factory: Any) -> Iterator[None]:
        """Each test writes to its own tmp_path; the fixtures to one directory
        per worker process (tmp_path_factory is per xdist worker)."""
        global OUT, FIX_DIR
        if not FIX_DIR:
            FIX_DIR = str(tmp_path_factory.mktemp("r2fix"))
        OUT = str(tmp_path)
        yield


# ---- geometry, sieve, block -------------------------------------------------------
def test_geometry() -> None:
    n0 = len(RESULTS)
    g = gen.geometry()
    check("geometry: 358 x 511 modules, 21 x 30 blocks, 615 data slots",
          (g["W"], g["H"], g["BW"], g["BH"], g["S"], len(gen.slot_blocks()))
          == (358, 511, 21, 30, 615, 615))
    check("geometry: origin (426, 441) dots at 12 dots a module",
          (g["module_dots"], g["x0_dots"], g["y0_dots"]) == (12, 426, 441))
    check("geometry: 15 bullseyes, none at a page corner",
          len(gen.BULLSEYES) == 15 and not {(0, 0), (0, 20), (29, 0), (29, 20)}
          & set(gen.BULLSEYES) and gen.BULLSEYES == BULL)
    check("geometry: two pages always", gen.n_pages(1) == gen.n_pages(7784) == 2)
    check("geometry: half a page holds top 306, bottom 309, left 292, right 293 whole blocks",
          gen.half_counts() == dict(top=306, bottom=309, left=292, right=293),
          str(gen.half_counts()))
    rc, out = run([PY, GEN, "capacity"])
    check("capacity CLI", rc == 0 and "data slots 615 per page" in out and "3334 exist" in out
          and "the 1230th 24575" in out and "7784 B" in out, out.strip())
    assert not failures_since(n0), failures_since(n0)


def test_sieve() -> None:
    n0 = len(RESULTS)
    off = gen.all_offsets()
    check("sieve: 3,334 offsets, the first 33, the 1,230th 24,575",
          (len(off), off[0], off[1229], len(gen.offsets())) == (3334, 33, 24575, 1230),
          f"{len(off)} {off[0]} {off[1229]}")
    F = math.prod(gen.primes_below(1 << 16))
    by_gcd = [c for c in range(1, 24576) if math.gcd(X - c, F) == 1]
    check("sieve == the gcd rule for every c up to 24,575", by_gcd == off[:1230])
    mods = [X - c for c in gen.offsets()]
    check("the 1,230 moduli pairwise coprime (direct gcd)",
          all(math.gcd(a, b) == 1 for i, a in enumerate(mods) for b in mods[:i]))
    check("page 1 the first 615 offsets in raster order, page 2 the next 615",
          gen.page_offsets(0) == off[:615] and gen.page_offsets(1) == off[615:1230])
    assert not failures_since(n0), failures_since(n0)


def test_block() -> None:
    n0 = len(RESULTS)
    fx = fixtures()
    P = int.from_bytes(open(fx["main_pl"], "rb").read(), "big")
    bad_check = bad_res = 0
    for q, pre in enumerate(fx["main"]):
        g = read_grid(pre)
        for s, b in enumerate(SLOTS):
            v = block_int(g, b)
            c = gen.page_offsets(q)[s]
            bad_check += v % gen.PRIME != 0
            bad_res += (v >> 240, (v >> 32) % (1 << 208)) != (c, P % (X - c))
    check("every block divisible by 4294965721 (1,230 blocks)", bad_check == 0, bad_check)
    check("every block: offset c and residue P mod (2^208 - c)", bad_res == 0, bad_res)
    body = bytes(range(28))
    check("check_bytes: -(body * 2^32) mod p",
          int.from_bytes(body + gen.check_bytes(body), "big") % gen.PRIME == 0)
    rnd = random.Random(2002)
    g = read_grid(fx["main"][0])
    passed = 0
    for _ in range(2000):
        v = block_int(g, SLOTS[rnd.randrange(615)])
        for i in rnd.sample(range(256), rnd.choice((1, 2))):
            v ^= 1 << i
        passed += v % gen.PRIME == 0
    check("no 1- or 2-module flip of a block passes the check (2,000 seeded)", passed == 0, passed)
    assert not failures_since(n0), failures_since(n0)


# ---- gates ---------------------------------------------------------------------------
def structured(kind: str, N: int, seed: int, bits_off: int = 0, width: int = 0) -> int:
    """A P of N blocks (h = 20 bits above bit 208 (N - 1)) with the zeros /
    ones window (128 / 104 bits, or width) set; bits_off = 1: the window's
    lowest bit kept off the rule."""
    rnd = random.Random(seed)
    top = 208 * (N - 1)
    P = rnd.getrandbits(top + 20) | 1 << (top + 19)
    w = width or (128 if kind == "zeros" else 104)
    mask = ((1 << (w - bits_off)) - 1) << (top - w + bits_off)
    P = P & ~mask if kind == "zeros" else P | mask
    if bits_off:                               # one bit of the window kept off the rule
        P = P | 1 << (top - w) if kind == "zeros" else P & ~(1 << (top - w))
    assert gen.blocks_needed_formula(P) == N
    return P


def test_gates() -> None:
    n0 = len(RESULTS)
    os.makedirs(OUT, exist_ok=True)
    for name, data in (("empty", b""), ("zeros", bytes(3))):
        pre = os.path.join(OUT, f"refused_{name}")
        rc, out = run([PY, GEN, "pages", payload(f"g_{name}", data), pre])
        check(f"gate: {name} payload -> exit 4, nothing written",
              rc == gen.EXIT_EMPTY and "empty payload" in out
              and not os.path.exists(pre + "_p0.pbm"), out.strip()[-90:])
    ok_pl = payload("g_7784", rand_payload(7784, 1))
    rc, out = run([PY, GEN, "pages", ok_pl, os.path.join(OUT, "g_7784")])
    check("gate: 7,784 B (62,272 bits, N = 300) accepted", rc == 0, out.split("\n")[0][-60:])
    pre = os.path.join(OUT, "refused_7785")
    rc, out = run([PY, GEN, "pages", payload("g_7785", rand_payload(7785, 2)), pre])
    check("gate: 7,785 B (N = 301) refused, exit 5, nothing written",
          rc == gen.EXIT_TOO_LONG and "half a sheet" in out
          and not os.path.exists(pre + "_p0.pbm"), out.strip()[-90:])
    check("gate: gen.py's gate statuses, structured 3 (EXIT_ORIENTATION is EXIT_STRUCTURED)",
          gen.EXIT_ORIENTATION == gen.EXIT_STRUCTURED == 3)
    rnd = random.Random(9)
    for kind in ("zeros", "ones"):
        for N in (2, 183, 217, 300):
            P = structured(kind, N, 100 * N + len(kind))
            data = P.to_bytes((P.bit_length() + 7) // 8, "big")
            for cmd in ("page", "pages"):
                pre = os.path.join(OUT, f"refused_{kind}_{N}_{cmd}")
                rc, out = run([PY, GEN, cmd, payload(f"g_{kind}_{N}", data), pre])
                check(f"gate: structured {kind} at N = {N}: gen.py {cmd} exit 3, nothing written",
                      rc == gen.EXIT_STRUCTURED and f"all {'zero' if kind == 'zeros' else 'one'}"
                      in out and not any(os.path.exists(pre + x) for x in (".pbm", "_p0.pbm")),
                      out.strip()[-100:])
            Q = structured(kind, N, 100 * N + len(kind) + 1, bits_off=1)
            try:
                gen.gate_payload(Q.to_bytes((Q.bit_length() + 7) // 8, "big"))
                ok = True
            except gen.PayloadRefused:
                ok = False
            check(f"gate: {kind} window with one bit off the rule at N = {N}: accepted", ok)
            # the reason: with the gate bypassed, N - 1 blocks pass with a wrong
            # value (the one side needs more ones the smaller H is: 200 here)
            R = structured(kind, N, 100 * N + len(kind) + 2, width=200 if kind == "ones" else 0)
            wrong = 0
            for _ in range(4):
                blk = [(c, R % (X - c)) for c in rnd.sample(gen.offsets(), N - 1)]
                got = reader_rule(blk)
                wrong += got is not None and got != R
            check(f"gate's reason: structured {kind} at N = {N}, gate bypassed: N - 1 "
                  "blocks pass the reader's rule with a WRONG value (4/4)", wrong == 4, wrong)
    assert not failures_since(n0), failures_since(n0)


# ---- sidecar, round trip, bullseye ------------------------------------------------------------
def test_sidecar() -> None:
    n0 = len(RESULTS)
    fx = fixtures()
    data = open(fx["main_pl"], "rb").read()
    for q, pre in enumerate(fx["main"]):
        sd = json.load(open(pre + ".json"))
        dec = decode_blocks(read_grid(pre))
        check(f"sidecar p{q}: R2v2, page {q} of 2, slot_offset == the grid's, k = 615 q + s",
              sd["format"] == "R2v2" and (sd["page"], sd["pages"]) == (q, 2)
              and sd["slot_offset"] == [d[0] for d in dec if d]
              and sd["slot_offset_index"] == list(range(615 * q, 615 * q + 615))
              and sd["slot_block"] == [list(b) for b in SLOTS])
        check(f"sidecar p{q}: manifest hashes (data sha256 / crc32, files sha256)",
              sd["data_sha256"] == hashlib.sha256(data).hexdigest()
              and sd["data_crc32"] == gen.crc32(data) and sd["data_len"] == len(data)
              and all(sha(pre + e) == h for e, h in sd["files"].items()))
        check(f"sidecar p{q}: blocks_needed {sd['blocks_needed']} = formula, payload_bits",
              sd["blocks_needed"] == sd["blocks_needed_formula"] == 217
              and sd["payload_bits"] == 44904)
        gone = {"slot_chunk", "slot_copy", "chunk_count", "chunk_first", "band_groups",
                "fourth_group", "fourth_copies", "placement", "header", "copies",
                "capacity_chunks", "band_slots"} & set(sd)
        check(f"sidecar p{q}: no chunk / copy / header / placement field", not gone, gone)
    assert not failures_since(n0), failures_since(n0)


def test_round_trip() -> None:
    n0 = len(RESULTS)
    fx = fixtures()
    rnd = random.Random(611)
    for name, pages, pl in (("5,613 B", fx["main"], fx["main_pl"]),
                            ("1 B", fx["tiny"], fx["tiny_pl"]),
                            ("7,784 B", fx["max"], fx["max_pl"])):
        P = int.from_bytes(open(pl, "rb").read(), "big")
        N = gen.blocks_needed(P)
        dec = [decode_blocks(read_grid(p)) for p in pages]
        allb = [d for page in dec for d in page]
        ok = short = 0
        for _ in range(6):
            sub = rnd.sample(allb, N)
            ok += reader_rule(sub) == P
            short += N < 2 or reader_rule(sub[:-1]) is None
        check(f"round trip {name}: any {N} blocks give P (6/6), {N - 1} write nothing (6/6)",
              ok == 6 and short == 6, f"{ok} {short}")
        for q in (0, 1):
            top = [d for d, b in zip(dec[q], SLOTS) if b[0] < 15]
            bot = [d for d, b in zip(dec[q], SLOTS) if b[0] >= 15]
            check(f"round trip {name}: page {q} alone, its top half (306) and bottom half "
                  "(309) alone give P",
                  reader_rule(dec[q]) == reader_rule(top) == reader_rule(bot) == P)
        quarters = [d for q in (0, 1) for d, b in zip(dec[q], SLOTS) if b[0] < 15 and b[1] < 10]
        check(f"round trip {name}: the two top-left quarters pooled ({len(quarters)} blocks)",
              reader_rule(quarters) == P if len(quarters) >= N else
              reader_rule(quarters) in (None, P))
        if N > 1:
            sub = rnd.sample(allb, N + 1)
            c, r = sub[5]
            sub[5] = (c, (r + 12345) % (X - c))
            check(f"round trip {name}: one wrong block among {N + 1}: the leave-one-out heals it",
                  reader_rule(sub) == P)
    assert not failures_since(n0), failures_since(n0)


def test_bullseye() -> None:
    n0 = len(RESULTS)
    kinds = [v for row in gen.RING for v in row]
    check("bullseye rule: 85 ink / 92 white / 79 edge",
          (kinds.count("ink"), kinds.count("white"), kinds.count("edge")) == (85, 92, 79))
    edge = set(gen.EDGE_MODULES)
    check("edge modules: q >= 57, row 0 first, the last 11 in row 15",
          all((r - 8) ** 2 + (c - 8) ** 2 >= 57 for r, c in edge) and len(edge) == 79
          and gen.EDGE_MODULES[:16] == [(0, c) for c in range(16)]
          and all(r == 15 for r, _ in gen.EDGE_MODULES[-11:]))
    bad = inked = 0
    for pre in fixtures()["main"]:
        g = read_grid(pre)
        for bi, bj in BULL:
            blk = [g[17 * bi + 1 + r][17 * bj + 1:17 * bj + 17] for r in range(16)]
            ink = sum(blk[r][c] for r in range(16) for c in range(16) if (r, c) not in edge)
            bad += ink != 85 or any(blk[r][c] != (gen.RING[r][c] == "ink")
                                    for r in range(16) for c in range(16))
            inked += sum(blk[r][c] for r, c in edge)
    check("bullseye blocks on both pages: rings as the rule, 85 ink each", bad == 0, bad)
    check("bullseye blocks on both pages: all 79 edge modules white", inked == 0, inked)
    assert not failures_since(n0), failures_since(n0)


# ---- verify, determinism, negatives ---------------------------------------------------------------
def test_verify_pass() -> None:
    n0 = len(RESULTS)
    fx = fixtures()
    sets = [("5,613 B, both pages", fx["main"], fx["main_pl"]),
            ("5,613 B, page 0 alone", fx["main"][:1], fx["main_pl"]),
            ("5,613 B, page 1 alone", fx["main"][1:], fx["main_pl"]),
            ("1 B, both pages", fx["tiny"], fx["tiny_pl"]),
            ("7,784 B, both pages", fx["max"], fx["max_pl"])]
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda s: verify(s[1], s[2], ["--pbm"]), sets))
    for (name, _, _), (rc, out) in zip(sets, res):
        check(f"verify_grid PASS: {name}", rc == 0 and out.strip().endswith("PASS"),
              first_fail(out))
    assert not failures_since(n0), failures_since(n0)


def test_determinism() -> None:
    n0 = len(RESULTS)
    pl = fixtures()["main_pl"]
    a, b = os.path.join(OUT, "det1"), os.path.join(OUT, "det2")
    for d in (a, b):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        gen_pages(pl, os.path.join(d, "two"))
    files = sorted(os.listdir(a))
    check(f"determinism: gen twice, {len(files)} files byte-identical",
          files == sorted(os.listdir(b)) and all(
              open(os.path.join(a, f), "rb").read() == open(os.path.join(b, f), "rb").read()
              for f in files))
    outs = []
    for d in (a, b):
        pgm = os.path.join(d, "cap.pgm")
        run([PY, CAM, os.path.join(d, "two_p0.pbm"), pgm, "--sidecar",
             os.path.join(d, "two_p0.json"), "--frame", "br", "--spm", "3", "--blur", "0.4",
             "--rot90", "3", "--damage", "torn:3", "--damage", "be:14", "--seed", "7"])
        tr = json.load(open(os.path.join(d, "cap.json")))
        for k in ("out", "page", "page_sidecar"):
            tr.pop(k)
        outs.append((open(pgm, "rb").read(), json.dumps(tr, sort_keys=True)))
    check("determinism: camera twice (frame + rot90 + damage) identical", outs[0] == outs[1])
    assert not failures_since(n0), failures_since(n0)


def mutate(src_prefix: str, dst_prefix: str,
           fn: Callable[[list[list[int]], dict[str, Any]], None], fix_sidecar: bool = True) -> None:
    for ext in (".grid.txt", ".json", ".pbm", ".png"):
        shutil.copyfile(src_prefix + ext, dst_prefix + ext)
    g = read_grid(dst_prefix)
    side = json.load(open(dst_prefix + ".json"))
    fn(g, side)
    with open(dst_prefix + ".grid.txt", "w", newline="\n") as f:
        for row in g:
            f.write("".join(map(str, row)) + "\n")
    if fix_sidecar:
        side["files"][".grid.txt"] = sha(dst_prefix + ".grid.txt")
    with open(dst_prefix + ".json", "w") as f:
        json.dump(side, f, indent=1)


def block_get(g: list[list[int]], b: tuple[int, int]) -> list[list[int]]:
    bi, bj = b
    return [g[17 * bi + 1 + r][17 * bj + 1:17 * bj + 17] for r in range(16)]


def block_put(g: list[list[int]], b: tuple[int, int], rows: list[list[int]]) -> None:
    bi, bj = b
    for r in range(16):
        g[17 * bi + 1 + r][17 * bj + 1:17 * bj + 17] = rows[r]


def test_negatives() -> None:
    n0 = len(RESULTS)
    fx = fixtures()
    src, pl, other = fx["main"][0], fx["main_pl"], fx["other"][0]
    neg = os.path.join(OUT, "neg")
    shutil.rmtree(neg, ignore_errors=True)
    os.makedirs(neg)
    og = read_grid(other)

    def flip(r: int, c: int) -> Callable[[list[list[int]], dict[str, Any]], None]:
        def f(g: list[list[int]], _s: dict[str, Any]) -> None:
            g[r][c] ^= 1
        return f

    def swap(g: list[list[int]], _s: dict[str, Any]) -> None:
        a, b = block_get(g, SLOTS[10]), block_get(g, SLOTS[400])
        block_put(g, SLOTS[10], b)
        block_put(g, SLOTS[400], a)

    def blank(g: list[list[int]], _s: dict[str, Any]) -> None:
        block_put(g, SLOTS[77], [[0] * 16 for _ in range(16)])

    def foreign(g: list[list[int]], _s: dict[str, Any]) -> None:
        block_put(g, SLOTS[123], block_get(og, SLOTS[123]))

    def side_off(g: list[list[int]], s: dict[str, Any]) -> None:
        s["slot_offset"][5] += 2

    def x0_off(g: list[list[int]], s: dict[str, Any]) -> None:
        s["x0_dots"] += 1

    bi, bj = SLOTS[200]
    be_r, be_c = 17 * 14 + 1, 17 * 8 + 1               # bullseye (14, 8), block-local (0, 0)
    cases = [("a flipped data bit", flip(17 * bi + 5, 17 * bj + 7), [], pl, "fail the block check"),
             ("a flipped timing module", flip(17 * 3, 40), [], pl, "timing lattice"),
             ("a flipped ring module", flip(be_r + 8, be_c + 8), [], pl, "bullseye rings"),
             ("an inked edge module", flip(be_r, be_c), [], pl, "edge modules inked"),
             ("two swapped blocks", swap, [], pl, "offset order"),
             ("a blanked slot", blank, [], pl, "white data slots"),
             ("a block of another payload (--payload)", foreign, [], pl, "residues !="),
             ("a block of another payload (no payload, no sidecar)", foreign, ["--no-sidecar"],
              None, "fails the guard"),
             ("a tampered sidecar slot_offset", side_off, [], pl, "slot_offset differs"),
             ("a sidecar x0 off by one (--pbm)", x0_off, ["--pbm"], pl, "(module_dots, x0, y0)"),
             ("a wrong payload", lambda g, s: None, [], fx["other_pl"], "residues !=")]
    jobs = []
    for k, (name, fn, extra, payl, _want) in enumerate(cases):
        dst = os.path.join(neg, f"n{k}")
        mutate(src, dst, fn)
        jobs.append((dst, payl, extra))
    dst = os.path.join(neg, "pbmdot")
    mutate(src, dst, lambda g, s: None)
    raw = bytearray(open(dst + ".pbm", "rb").read())
    raw[-50000] ^= 0x10
    open(dst + ".pbm", "wb").write(bytes(raw))
    cases.append(("a flipped PBM dot (--pbm)", None, ["--pbm"], pl, "dot rows differ"))
    jobs.append((dst, pl, ["--pbm"]))
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda j: verify([j[0]], j[1], j[2]), jobs))
    for (name, _fn, _e, _p, want), (rc, out) in zip(cases, res):
        hit = [ln for ln in out.split("\n") if ln.startswith("FAIL") and want in ln]
        check(f"verify_grid FAILS on {name}", rc == 1 and hit, (hit or [first_fail(out)])[0][:150])
    assert not failures_since(n0), failures_since(n0)


# ---- camera ---------------------------------------------------------------------------------------
def test_camera() -> None:
    n0 = len(RESULTS)
    fx = fixtures()
    one = fx["main"][0]
    cam_dir = os.path.join(OUT, "cam")
    os.makedirs(cam_dir, exist_ok=True)
    v0 = os.path.join(ROOT, "build", "r2", "page_12x3")
    if os.path.exists(v0 + ".nominal-b030.json") and os.path.exists(v0 + ".pbm"):
        want = json.load(open(v0 + ".nominal-b030.json"))["out_sha256"]
        pgm = os.path.join(cam_dir, "v0reg.pgm")
        run([PY, CAM, v0 + ".pbm", pgm, "--sidecar", v0 + ".json", "--seed", "1", "--preset",
             "nominal", "--blur", "0.30"])
        check("camera v0 regression: the build's nominal-b030 render byte-identical",
              sha(pgm) == want, want[:16])
    else:
        check("camera v0 regression (skipped: no 10-19 build)", True)
    imgs, hms = [], []
    for k in (0, 1, 2, 3):
        pgm = os.path.join(cam_dir, f"tl_r{k}.pgm")
        rc, out = run([PY, CAM, one + ".pbm", pgm, "--sidecar", one + ".json", "--frame", "tl",
                       "--spm", "3", "--blur", "0.2", "--rot90", str(k), "--seed", "3"])
        assert rc == 0, out
        imgs.append(genie.load_pgm(pgm))
        hms.append(np.array(json.load(open(pgm[:-4] + ".json"))["homography_page_dots_to_px"]))
        st = genie.read(pgm, one)
        check(f"camera: tl frame rot90 {k}: truth genie 0 module errors, every in-frame block "
              "passes its check, no close from a quarter",
              st["module_errors"] == 0 and st["data_check_ok"] == st["data_in_frame"] > 100
              and st["bullseye_edge_errors"] == 0 and not st["closes"],
              f"{st['module_errors']}/{st['modules']}, {st['data_check_ok']}/"
              f"{st['data_in_frame']}")
    check("camera: rot90 k = k clockwise quarter turns of the frame",
          all(np.array_equal(imgs[k], np.rot90(imgs[0], -k)) for k in (1, 2, 3)))
    x, y = 1234.5, 2345.5
    pts = []
    for k in range(4):
        v = hms[k] @ [x, y, 1]
        pts.append((v[0] / v[2], v[1] / v[2]))
    h0, w0 = imgs[0].shape
    u, v = pts[0]
    want_pts = [(u, v), (h0 - v, u), (w0 - u, h0 - v), (v, w0 - u)]
    check("camera: rot90 homographies compose (page point -> rotated px)",
          all(abs(a - c) < 1e-6 and abs(b - d) < 1e-6 for (a, b), (c, d) in zip(pts, want_pts)))
    pgm = os.path.join(cam_dir, "cropT.pgm")
    run([PY, CAM, one + ".pbm", pgm, "--sidecar", one + ".json", "--blur", "0.2", "--damage",
         "crop-T", "--seed", "5"])
    st = genie.read(pgm, one)
    tr = json.load(open(pgm[:-4] + ".json"))
    check("camera: crop-T cut moves the homography (genie 0 errors)",
          st["module_errors"] == 0 and tr["cuts"][0]["offset_px"][1] > 0
          and st["blocks_in_frame"] < 630,
          f"blocks {st['blocks_in_frame']}, offset {tr['cuts'][0]['offset_px']}")
    pgm = os.path.join(cam_dir, "torn.pgm")
    run([PY, CAM, one + ".pbm", pgm, "--sidecar", one + ".json", "--blur", "0.2", "--damage",
         "torn:3", "--damage", "be:0", "--seed", "5"])
    tr = json.load(open(pgm[:-4] + ".json"))
    st = genie.read(pgm, one)
    torn = {tuple(b) for b in tr["damage"][0]["blocks_touched"]}
    check("camera: torn:3 touches the BR corner blocks, be:0 bullseye 0",
          (29, 20) in torn and (0, 0) not in torn
          and tr["damage"][1]["blocks_touched"] == [[2, 2]], f"{len(torn)} blocks torn")
    check("camera: damage confined to the touched blocks (undamaged all pass)",
          st["undamaged_data_check_ok"] == st["undamaged_data_in_frame"],
          f"{st['undamaged_data_check_ok']}/{st['undamaged_data_in_frame']}")
    pgm = os.path.join(cam_dir, "whole.pgm")
    run([PY, CAM, one + ".pbm", pgm, "--sidecar", one + ".json", "--preset", "nominal",
         "--blur", "0.30", "--seed", "1"])
    st = genie.read(pgm, one)
    check("genie: a whole-page nominal-b030 capture closes by the residue rule, true payload",
          st["closes"] and st["closes_true"] and st["offsets_seen"] >= st["blocks_needed"],
          f"{st['offsets_seen']} of {st['blocks_on_page']}, need {st['blocks_needed']}")
    assert not failures_since(n0), failures_since(n0)


TESTS: list[Callable[[], None]] = [test_geometry, test_sieve, test_block, test_gates,
                                   test_sidecar, test_round_trip, test_bullseye,
                                   test_verify_pass, test_determinism, test_negatives,
                                   test_camera]


def main() -> int:
    global OUT, FIX_DIR
    OUT = os.environ.get("R2_TEST_OUT") or ""
    if OUT:
        os.makedirs(OUT, exist_ok=True)
    else:
        base = os.path.join(ROOT, "build", "w1", "test")
        os.makedirs(base, exist_ok=True)
        OUT = tempfile.mkdtemp(prefix="run-", dir=base)
    FIX_DIR = OUT
    print(f"work directory: {OUT}")
    for t in TESTS:
        try:
            t()
        except AssertionError:
            pass                                  # the checks are in RESULTS
    bad = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS)} checks, {len(RESULTS) - len(bad)} passed, {len(bad)} failed")
    for r in bad:
        print("FAILED:", r[0], r[2])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
