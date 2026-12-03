#!/usr/bin/env python3
"""R2 truth genie (qualification only), R2-FORMAT v2 (2026-11-06): reads a
camera.py capture with the TRUE pose from its truth sidecar, to check the
sidecar (crop, rot90, cuts, damage) and to bound what any reader can get
from the frame.

For every grid block whose 18 x 18 module lattice (interior plus the four
timing lines around it) lies inside the frame: sample each module centre
bilinearly through the page-dots homography and the page sidecar's origin,
threshold the 256 interior modules at the mean of the block's 68 timing
modules, compare with the page's grid.txt, and decode: data blocks by the
block check (the 32 bytes, as one big-endian integer, divisible by
4294965721), bullseye blocks by the ring modules and the 79 white edge
modules.  No search, no repair.  The blocks that pass are pooled by offset
and P rebuilt by the residue rule (Chinese remainder; the reader's guard
g < j >> 128); 'closes' = the guard passes, 'closes_true' = the result at
the sidecar's data_len bytes has its data_sha256.  blocks_lost = the page's
offsets with no passing block in this frame.

Usage: genie.py CAPTURE.pgm PAGEPREFIX [--truth CAPTURE.json] [--json]
  PAGEPREFIX = the gen.py output prefix (PAGEPREFIX.json, .grid.txt).
"""
import argparse
import hashlib
import json
import sys
from typing import Any

import numpy as np

PRIME: int = 4294965721
X_BITS: int = 208
GUARD_BITS: int = 128


def load_pgm(path: str) -> np.ndarray:
    raw = open(path, "rb").read()
    magic = raw[:2]
    toks, pos = [], 2
    while len(toks) < 3:
        while raw[pos:pos + 1].isspace():
            pos += 1
        end = pos
        while not raw[end:end + 1].isspace():
            end += 1
        toks.append(int(raw[pos:end]))
        pos = end
    w, h, _ = toks
    body = raw[pos + 1:]
    if magic == b"P5":
        return np.frombuffer(body[:w * h], dtype=np.uint8).reshape(h, w)
    return np.array(body.split(), dtype=np.uint8).reshape(h, w)


def residue_close(blocks: dict[int, int]) -> tuple[int | None, int]:
    """offset -> residue: -> (P or None, product bits): the residue rule
    over every block held, the reader's guard g < j >> 128."""
    g, j = 0, 1
    for c, r in sorted(blocks.items()):
        m = (1 << X_BITS) - c
        g += j * ((r - g) * pow(j, -1, m) % m)
        j *= m
    return (g if g < j >> GUARD_BITS else None), j.bit_length() - 1


def read(capture: str, prefix: str, truth_path: str | None = None) -> dict[str, Any]:
    img = load_pgm(capture).astype(np.float64)
    truth = json.load(open(truth_path or capture.rsplit(".", 1)[0] + ".json"))
    side = json.load(open(prefix + ".json"))
    grid = np.array([[int(ch) for ch in ln.strip()] for ln in open(prefix + ".grid.txt")],
                    dtype=np.uint8)
    H, W = grid.shape
    md = side["module_dots"]
    hm = np.array(truth["homography_page_dots_to_px"]) @ np.array(
        [[md, 0, side["x0_dots"]], [0, md, side["y0_dots"]], [0, 0, 1]])
    rr, cc = np.mgrid[0:H, 0:W].astype(np.float64)
    X, Y = cc + 0.5, rr + 0.5
    den = hm[2, 0] * X + hm[2, 1] * Y + hm[2, 2]
    u = (hm[0, 0] * X + hm[0, 1] * Y + hm[0, 2]) / den - 0.5
    v = (hm[1, 0] * X + hm[1, 1] * Y + hm[1, 2]) / den - 0.5
    ih, iw = img.shape
    inside = (u >= 0) & (v >= 0) & (u <= iw - 1.001) & (v <= ih - 1.001)
    uc, vc = np.clip(u, 0, iw - 1.001), np.clip(v, 0, ih - 1.001)
    i0, j0 = vc.astype(int), uc.astype(int)
    fy, fx = vc - i0, uc - j0
    val = (img[i0, j0] * (1 - fx) * (1 - fy) + img[i0, j0 + 1] * fx * (1 - fy)
           + img[i0 + 1, j0] * (1 - fx) * fy + img[i0 + 1, j0 + 1] * fx * fy)
    be = {tuple(b["block"]) for b in side["bullseyes"]}
    edge = [(r, c) for r in range(16) for c in range(16) if (r - 8) ** 2 + (c - 8) ** 2 >= 57]
    damaged: set[tuple[int, int]] = set()
    for d in truth.get("damage", []):
        damaged |= {tuple(b) for b in d.get("blocks_touched", [])}
    st: dict[str, Any] = dict(
        frame_px=[iw, ih], blocks_in_frame=0, modules=0, module_errors=0, data_in_frame=0,
        data_check_ok=0, bullseyes_in_frame=0, bullseye_ring_errors=0, bullseye_edge_errors=0,
        undamaged_data_in_frame=0, undamaged_data_check_ok=0, damaged_blocks_in_frame=0)
    held: dict[int, int] = {}
    for bi in range((H - 1) // 17):
        for bj in range((W - 1) // 17):
            r0, c0 = 17 * bi, 17 * bj
            if not inside[r0:r0 + 18, c0:c0 + 18].all():
                continue
            st["blocks_in_frame"] += 1
            lat = val[r0:r0 + 18, c0:c0 + 18]
            tim = np.concatenate([lat[0, :], lat[17, :], lat[1:17, 0], lat[1:17, 17]])
            bits = (lat[1:17, 1:17] < tim.mean()).astype(np.uint8)
            truth_bits = grid[r0 + 1:r0 + 17, c0 + 1:c0 + 17]
            st["modules"] += 256
            st["module_errors"] += int((bits != truth_bits).sum())
            dmg = (bi, bj) in damaged
            st["damaged_blocks_in_frame"] += dmg
            if (bi, bj) in be:
                st["bullseyes_in_frame"] += 1
                es = set(edge)
                st["bullseye_ring_errors"] += sum(
                    int(bits[r, c] != truth_bits[r, c]) for r in range(16) for c in range(16)
                    if (r, c) not in es)
                st["bullseye_edge_errors"] += sum(int(bits[r, c]) for r, c in edge)
                continue
            st["data_in_frame"] += 1
            st["undamaged_data_in_frame"] += not dmg
            x = int.from_bytes(np.packbits(bits.ravel()).tobytes(), "big")
            ok = x % PRIME == 0 and x != 0
            st["data_check_ok"] += ok
            st["undamaged_data_check_ok"] += ok and not dmg
            if ok:
                held[x >> 240] = (x >> 32) & ((1 << X_BITS) - 1)
    P, j_bits = residue_close(held)
    st["offsets_seen"] = len(held)
    st["offset_range"] = [min(held), max(held)] if held else None
    on_page = set(side["slot_offset"])
    st["blocks_on_page"] = len(on_page)
    st["blocks_lost"] = sorted(on_page - set(held))
    st["blocks_needed"] = side.get("blocks_needed")
    st["closes"] = P is not None
    dl = side.get("data_len", 0)
    st["closes_true"] = P is not None and P.bit_length() <= 8 * dl and \
        hashlib.sha256(P.to_bytes(dl, "big")).hexdigest() == side.get("data_sha256")
    st["product_bits"] = j_bits
    st["module_error_rate"] = st["module_errors"] / max(1, st["modules"])
    return st


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("capture")
    ap.add_argument("prefix")
    ap.add_argument("--truth")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    st = read(a.capture, a.prefix, a.truth)
    if a.json:
        print(json.dumps(st))
    else:
        print(f"{a.capture}: frame {st['frame_px'][0]}x{st['frame_px'][1]}, blocks in frame "
              f"{st['blocks_in_frame']}, module errors {st['module_errors']}/{st['modules']} "
              f"({100 * st['module_error_rate']:.3f} %); data check ok "
              f"{st['data_check_ok']}/{st['data_in_frame']}, bullseyes "
              f"{st['bullseyes_in_frame']} (ring errors {st['bullseye_ring_errors']}, edge "
              f"errors {st['bullseye_edge_errors']}); offsets seen {st['offsets_seen']} of "
              f"{st['blocks_on_page']}, needed {st['blocks_needed']}; closes {st['closes']}, "
              f"true {st['closes_true']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
