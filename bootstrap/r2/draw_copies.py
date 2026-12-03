#!/usr/bin/env python3
"""The offset map (R2-FORMAT v2, 2026-11-06; until 2026-11-05 this file drew
where v1's copies sat): one PNG per R2 page, every data block labelled with
its offset c (the block's modulus is 2^208 - c) and, smaller, its offset
number k (page q's slot s carries k = 615 q + s, c = gen.offsets()[k]).
Generator side, PIL allowed; never typed.

The offsets do not depend on the payload: without a sidecar the map is drawn
from gen.page_offsets(q).  With --sidecar PAGE.json (gen.py's, one per page)
its slot_offset is used, checked against gen's, and the title carries the
payload's length and the blocks it needs.  A bullseye block is drawn as a
ring with "BE"; there are no white slots, no copies and no bands.

Also writes offsets.json beside the pictures: per page, per block, row,
column, kind (bullseye / block), slot, offset, offset number.

Usage: draw_copies.py [--sidecar PAGE.json ...] [--out DIR] [--date YYYY-MM-DD]
Defaults: both pages from gen's offsets, DIR = bootstrap/build/r2-offsets,
the date 2026-11-06.  Writes DIR/sheet{q+1}-offsets.png.
"""
import argparse
import json
import os
import sys
from typing import Any

from PIL import Image, ImageDraw, ImageFont

HERE: str = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen  # noqa: E402

CELL: int = 104                      # pixels per block cell
MARGIN_L, MARGIN_T = 70, 190         # room for row numbers / title
MARGIN_R, MARGIN_B = 30, 150         # legend at the bottom
SHADE: tuple[int, int, int] = (214, 230, 250)


def font(size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.load_default(size=size)
    except TypeError:                         # PIL without FreeType sizes
        return ImageFont.load_default()


def page_blocks(q: int, slot_offset: list[int]) -> list[dict[str, Any]]:
    """Every block of page q in raster order, with its slot and offset."""
    at = {b: s for s, b in enumerate(gen.slot_blocks())}
    be = set(gen.BULLSEYES)
    out = []
    for bi in range(gen.BH):
        for bj in range(gen.BW):
            if (bi, bj) in be:
                out.append(dict(row=bi, column=bj, kind="bullseye", slot=None, offset=None,
                                offset_number=None))
                continue
            s = at[(bi, bj)]
            out.append(dict(row=bi, column=bj, kind="block", slot=s, offset=slot_offset[s],
                            offset_number=gen.SLOTS_PER_PAGE * q + s))
    return out


def draw_page(blocks: list[dict[str, Any]], q: int, date: str, path: str,
              side: dict[str, Any] | None) -> tuple[int, int]:
    W = MARGIN_L + gen.BW * CELL + MARGIN_R
    H = MARGIN_T + gen.BH * CELL + MARGIN_B
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f_big, f_mid, f_cell, f_small = font(44), font(28), font(27), font(22)
    data = [b for b in blocks if b["kind"] == "block"]
    lo, hi = data[0], data[-1]
    d.text((MARGIN_L, 20), f"R2 v2 sheet {q + 1} of {gen.PAGES}: offsets {lo['offset']}-"
           f"{hi['offset']} (numbers {lo['offset_number']}-{hi['offset_number']})   ({date})",
           font=f_big, fill="black")
    need = (f"; any {side['blocks_needed']} distinct blocks from either sheet give the payload "
            f"({side['data_len']} B, {side['payload_bits']} bits)") if side else ""
    d.text((MARGIN_L, 80), f"{len(data)} residue blocks{need}; {len(gen.BULLSEYES)} bullseyes; "
           "0 white", font=f_mid, fill="black")
    d.text((MARGIN_L, 122), "label: offset c (modulus 2^208 - c) / offset number k, slots in "
           "block raster order", font=f_mid, fill=(60, 60, 60))
    for bj in range(gen.BW):
        d.text((MARGIN_L + bj * CELL + CELL // 2, MARGIN_T - 10), str(bj), font=f_small,
               fill="gray", anchor="mb")
    for bi in range(gen.BH):
        d.text((MARGIN_L - 10, MARGIN_T + bi * CELL + CELL // 2), str(bi), font=f_small,
               fill="gray", anchor="rm")
    for b in blocks:
        x0, y0 = MARGIN_L + b["column"] * CELL, MARGIN_T + b["row"] * CELL
        cx, cy = x0 + CELL // 2, y0 + CELL // 2
        if b["kind"] == "bullseye":
            for rad, w in ((44, 7), (32, 7)):
                d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline="black", width=w)
            d.text((cx, cy), "BE", font=f_cell, fill=(200, 0, 0), anchor="mm")
        else:
            d.rectangle([x0, y0, x0 + CELL, y0 + CELL], fill=SHADE)
            d.text((cx, cy - 4), str(b["offset"]), font=f_cell, fill="black", anchor="md")
            d.text((cx, cy + 8), f"#{b['offset_number']}", font=f_small, fill=(70, 70, 70),
                   anchor="ma")
        d.rectangle([x0, y0, x0 + CELL, y0 + CELL], outline=(150, 150, 150), width=1)
    gx1, gy1 = MARGIN_L + gen.BW * CELL, MARGIN_T + gen.BH * CELL
    for y in (MARGIN_T, gy1):
        d.line([MARGIN_L, y, gx1, y], fill="black", width=5)
    for x in (MARGIN_L, gx1):
        d.line([x, MARGIN_T, x, gy1], fill="black", width=5)
    d.text((MARGIN_L, gy1 + 40), "BE = bullseye block (rings, white edge, no data); every "
           "block is distinct; row / column numbers are block coordinates", font=f_small,
           fill="black")
    im.save(path)
    return im.size


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--sidecar", action="append", default=[])
    ap.add_argument("--out", default=os.path.join(HERE, "..", "build", "r2-offsets"))
    ap.add_argument("--date", default="2026-11-06")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    sides: dict[int, dict[str, Any]] = {}
    for p in a.sidecar:
        sd = json.load(open(p))
        if sd.get("format") != gen.FORMAT:
            raise SystemExit(f"{p}: format {sd.get('format')!r}, not {gen.FORMAT}")
        if sd["slot_offset"] != gen.page_offsets(sd["page"]):
            raise SystemExit(f"{p}: slot_offset differs from gen.page_offsets({sd['page']})")
        sides[sd["page"]] = sd
    out: dict[str, Any] = dict(format=gen.FORMAT, source="bootstrap/r2/gen.py page_offsets",
                               offsets_exist=len(gen.all_offsets()), offsets_used=gen.OFFSETS_USED,
                               blocks_per_page=gen.BW * gen.BH, page=[])
    for q in sorted(sides) if sides else range(gen.PAGES):
        side = sides.get(q)
        offs = side["slot_offset"] if side else gen.page_offsets(q)
        blocks = page_blocks(q, offs)
        out["page"].append(dict(page=q, blocks=blocks,
                                blocks_needed=side["blocks_needed"] if side else None))
        path = os.path.join(a.out, f"sheet{q + 1}-offsets.png")
        size = draw_page(blocks, q, a.date, path, side)
        print(f"sheet {q + 1}: offsets {offs[0]}..{offs[-1]}; PNG {size[0]} x {size[1]} {path}")
    with open(os.path.join(a.out, "offsets.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
