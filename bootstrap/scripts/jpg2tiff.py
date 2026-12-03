#!/usr/bin/env python
"""jpg2tiff.py: phone JPEGs -> 8-bit grey TIFFs for holo3, plus the decode line.

    env/bin/python bootstrap/scripts/jpg2tiff.py scratch/FOLDER/PHOTO.jpg [PHOTO2.jpg ...]
        [--format C3-K-R0547@35x24] [--max-pages 2] [--workers 4] [--diag 8023]
        [--name RUN] [--no-probe]

Per JPEG: EXIF orientation applied, luma (the JPEG's own Y, as djpeg -grey
would give), nothing else; then the cell pitch measured and PROBED with the
receiver's own pose fit and cold correlation on a 128x128-cell spot at every
candidate pitch (tiffcommon.py); the pitch that registers gives the dpi; the
TIFF written uncompressed beside the JPEG. Then ONE decode line for every
TIFF that got a dpi, one --dpi-force each in order.

The point is to see whether a phone JPEG registers at all. Measured
2026-11-04 on the stage-4 sheet, phone camera: five of six JPEGs register,
with 0.3-4.6 % pilot errors, at 9-12 px per cell (close shots) and at
3.3 px per cell (the far shot, whole page in frame, the phone's HDR variant 'zd');
the one that fails is the closest shot, out of focus. The morning's nine
frames at about 4.4 px per cell (the phone's HDR 'nd') registered nowhere: the
camera's processing had smoothed that texture scale away. So the JPEG's
value depends on the framing and the pipeline; the probe decides. NOTE the
JPEGs carry a strong spurious line at about 4.5 px that fools the survey
estimator; the axis-peak estimate is the one that was right every time.
A JPEG that fails the probe gets its TIFF but no dpi and is left out of
the decode line.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tiffcommon import Prober, add_common_args, finish, settle_dpi, write_tiff  # noqa: E402
from tiffcommon import resolve_format_ref  # noqa: E402

Image.MAX_IMAGE_PIXELS = None


def read_luma(path: Path) -> tuple[np.ndarray, dict]:
    with Image.open(path) as im:
        exif = im.getexif()
        info = {"size": im.size, "mode": im.mode, "orientation": exif.get(274),
                "model": exif.get(272), "software": exif.get(305)}
        im = ImageOps.exif_transpose(im)
        return np.asarray(im.convert("L")), info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("jpg", type=Path, nargs="+")
    add_common_args(ap)
    a = ap.parse_args()
    row = resolve_format_ref(a.format)
    prober = None if a.no_probe else Prober(a.format, a.max_pages)
    tiffs: list[Path] = []
    dpis: list[int | None] = []
    for src in a.jpg:
        out = src.with_suffix(".tiff")
        print(f"== {src.name}")
        u8, info = read_luma(src)
        print(f"jpeg {info['size'][0]}x{info['size'][1]} {info['mode']}, orientation {info['orientation']}, "
              f"{info['model']}, {info['software']}; luma {u8.shape[1]}x{u8.shape[0]} mean {u8.mean():.0f} std {u8.std():.0f}")
        dpi, verdict = settle_dpi(u8, prober, float(row.pitch_in), print)
        print(f"verdict: {verdict}")
        write_tiff(out, u8, dpi, f"jpg2tiff from {src.name}; luma; {verdict}")
        print(f"wrote {out} {u8.shape[1]}x{u8.shape[0]} u8")
        tiffs.append(out)
        dpis.append(dpi)
    return finish(a.jpg, tiffs, dpis, a, "jpg2tiff")


if __name__ == "__main__":
    sys.exit(main())
