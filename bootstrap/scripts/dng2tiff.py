#!/usr/bin/env python
"""dng2tiff.py: phone DNGs -> 8-bit grey TIFFs for holo3, plus the decode line.

    env/bin/python bootstrap/scripts/dng2tiff.py scratch/FOLDER/PHOTO.dng [PHOTO2.dng ...]
        [--format C3-K-R0547@35x24] [--max-pages 2] [--workers 4] [--diag 8023]
        [--name RUN] [--no-probe]

Per DNG (the recipe that read 487/840 tiles off photo-2026-11-04-1 on
2026-11-04):
  1. the raw CFA mosaic out of the DNG (tifffile; the largest 2-D uint16
     series, not the embedded preview), black level off, white level scaled;
  2. ONE grey plane without demosaicing: the sheet is black and white, so
     every colour site sees the same reflectance; green sites stay, red/blue
     sites take the mean of their four green neighbours;
  3. tone: white at the paper (99th percentile of a 16x16-binned map, 15 %
     headroom), gamma 1/2.2, 8 bit (the receiver's intake is u8);
  4. the cell pitch, measured and then PROBED: the receiver's own pose fit and
     cold correlation on a 128x128-cell spot at every candidate pitch; the
     pitch that registers gives the dpi (tiffcommon.py);
  5. the TIFF, uncompressed (intake memmaps it), beside the DNG.
Then ONE decode line for every TIFF that got a dpi, one --dpi-force each in
order. The dpi must be forced: the survey's blind vote cannot read a raw
(the residual checker). The raw is sensor-oriented; the receiver covers
every quarter turn, so nothing is rotated.

Measured 2026-11-04 on the stage-4 sheet: the 50 MP DNG of the far shot
(whole page in frame, 3.28 px per cell) placed with 4 % pilot errors at the
centre and 17-22 % away from it, 487/840 tiles certified; the 12 MP binned
DNG of the close shot (4.70 px per cell) placed at three spots with 7-12 %.
A full-resolution raw is the better input: twice the pixels per cell for
the same framing. The phone's JPEG of the same exposure can register too
(jpg2tiff.py says when); the raw is the input that does not depend on what
the camera's pipeline did to the texture.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import tifffile
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tiffcommon import Prober, add_common_args, finish, settle_dpi, write_tiff  # noqa: E402
from tiffcommon import resolve_format_ref  # noqa: E402

FULL_RES_MPIX = 30.0    # below this the phone wrote a binned raw


def read_mosaic(path: Path) -> tuple[np.ndarray, np.ndarray, dict]:
    """The CFA mosaic as linear reflectance in [0, ~1], the green-site mask,
    and the tags that were read."""
    with tifffile.TiffFile(path) as tif:
        series = max((s for s in tif.series if s.ndim == 2 and s.dtype == np.uint16),
                     key=lambda s: s.size, default=None)
        if series is None:
            raise SystemExit(f"{path}: no 2-D uint16 raw series in this DNG")
        page = series.pages[0]
        tag = lambda name, default=None: (page.tags[name].value if name in page.tags else default)
        raw = series.asarray().astype(np.float32)
        white = float(np.asarray(tag("WhiteLevel", raw.max())).ravel()[0])
        dim = tuple(int(v) for v in np.asarray(tag("CFARepeatPatternDim", (2, 2))).ravel())
        cfa = np.asarray(list(tag("CFAPattern", b"\x00\x01\x01\x02")), np.int64).reshape(dim)
        bdim = tuple(int(v) for v in np.asarray(tag("BlackLevelRepeatDim", (1, 1))).ravel())
        bval = np.asarray(tag("BlackLevel", 0), np.float64).ravel()
        n = bdim[0] * bdim[1]
        if bval.size == 2 * n:                      # rationals as (num, den) pairs
            bval = bval[0::2] / np.where(bval[1::2] == 0, 1, bval[1::2])
        elif bval.size != n:
            bval = np.full(n, bval.mean())
        black = bval.reshape(bdim)
    lin = np.empty_like(raw)
    for dy in range(bdim[0]):
        for dx in range(bdim[1]):
            b = black[dy, dx]
            lin[dy::bdim[0], dx::bdim[1]] = (raw[dy::bdim[0], dx::bdim[1]] - b) / (white - b)
    np.clip(lin, 0, None, out=lin)
    green = np.zeros(lin.shape, bool)
    for dy in range(dim[0]):
        for dx in range(dim[1]):
            if cfa[dy, dx] == 1:
                green[dy::dim[0], dx::dim[1]] = True
    if not green.any():
        raise SystemExit(f"{path}: no green sites in CFA pattern {cfa.tolist()}")
    tags = {"shape": raw.shape, "white": white, "black": black.ravel().tolist(), "cfa": cfa.tolist()}
    return lin, green, tags


def grey_plane(lin: np.ndarray, green: np.ndarray) -> np.ndarray:
    """Green sites as they are; the others the mean of their four green neighbours."""
    cross = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32)
    summed = ndimage.convolve(np.where(green, lin, 0.0), cross, mode="nearest")
    count = ndimage.convolve(green.astype(np.float32), cross, mode="nearest")
    return np.where(green, lin, summed / np.maximum(count, 1.0))


def to_u8(plane: np.ndarray) -> tuple[np.ndarray, float]:
    h, w = (plane.shape[0] // 16) * 16, (plane.shape[1] // 16) * 16
    coarse = plane[:h, :w].reshape(h // 16, 16, w // 16, 16).mean((1, 3))
    white = float(np.percentile(coarse, 99.0)) * 1.15
    out = np.clip(plane / white, 0.0, 1.0) ** (1.0 / 2.2)
    return np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8), white


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dng", type=Path, nargs="+")
    add_common_args(ap)
    a = ap.parse_args()
    row = resolve_format_ref(a.format)
    prober = None if a.no_probe else Prober(a.format, a.max_pages)
    tiffs: list[Path] = []
    dpis: list[int | None] = []
    for src in a.dng:
        out = src.with_suffix(".tiff")
        print(f"== {src.name}")
        lin, green, tags = read_mosaic(src)
        mpix = lin.size / 1e6
        print(f"raw {tags['shape'][1]}x{tags['shape'][0]} ({mpix:.1f} MP), white {tags['white']:.0f}, "
              f"black {tags['black']}, CFA {tags['cfa']}, green sites {green.mean():.2f}"
              + (f"; NOTE: a binned raw, half the pixels per cell of a 50 MP frame" if mpix < FULL_RES_MPIX else ""))
        u8, white = to_u8(grey_plane(lin, green))
        del lin, green
        dpi, verdict = settle_dpi(u8, prober, float(row.pitch_in), print)
        print(f"verdict: {verdict}")
        write_tiff(out, u8, dpi, f"dng2tiff from {src.name}; green sites; white at linear {white:.3f}; {verdict}")
        print(f"wrote {out} {u8.shape[1]}x{u8.shape[0]} u8, paper white at linear {white:.3f}")
        tiffs.append(out)
        dpis.append(dpi)
    return finish(a.dng, tiffs, dpis, a, "dng2tiff")


if __name__ == "__main__":
    sys.exit(main())
