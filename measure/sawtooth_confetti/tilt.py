"""tilt.py: each survey region's lattice angle to the scan axes, from one crop's spectrum.

    env/bin/python -I .../measure/sawtooth_confetti/tilt.py SCAN REGIONS_JSON CELL_PX OUT_JSON

Per region of the records (run.py), a square of CROP_CELLS cells at the region's centre (clipped
to the region), the channel mean, a Hann window, and the strongest peak of the 2-D amplitude spectrum
within a ring about the cell's frequency (periods from 0.8 to 1.25 cells): its period in px and its
angle modulo 90 degrees, folded to 0..45 (0: the lattice square to the scanner). A reading, not a
fit: a crop that holds paper edge or text can peak elsewhere, and its period then says so.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import tifffile

#: The crop side in cells (512 px at sheet J's 8 px cell; the angle's resolution is about one
#: bin at the cell's frequency, atan(1 / CROP_CELLS), 0.9 degrees, at every cell size).
CROP_CELLS: int = 64


def region_tilt(image: np.ndarray, origin_yx: list[int], extent_px: list[int],
                cell_px: float) -> dict[str, float] | None:
    """One region's (period px, angle deg folded to 0..45), None where the crop is too small."""
    n = min(int(round(CROP_CELLS * cell_px)), int(extent_px[0]), int(extent_px[1]))
    n -= n % 2
    if n < 64:
        return None
    cy, cx = origin_yx[0] + extent_px[0] // 2, origin_yx[1] + extent_px[1] // 2
    crop = np.asarray(image[cy - n // 2:cy + n // 2, cx - n // 2:cx + n // 2], np.float64)
    crop = crop.mean(axis=2) if crop.ndim == 3 else crop
    crop = (crop - crop.mean()) * (np.hanning(n)[:, None] * np.hanning(n)[None, :])
    amp = np.abs(np.fft.fftshift(np.fft.fft2(crop)))
    fy, fx = np.meshgrid(np.arange(n) - n // 2, np.arange(n) - n // 2, indexing="ij")
    radius = np.hypot(fy, fx)
    ring = (radius >= n / (1.25 * cell_px)) & (radius <= n / (0.8 * cell_px))
    peak = np.unravel_index(int(np.argmax(np.where(ring, amp, 0.0))), amp.shape)
    angle = float(np.degrees(np.arctan2(fy[peak], fx[peak])) % 90.0)
    return dict(period_px=float(n / radius[peak]), angle_deg=min(angle, 90.0 - angle))


def main(argv: list[str]) -> int:
    scan, records, cell_px, out = Path(argv[0]), Path(argv[1]), float(argv[2]), Path(argv[3])
    image = tifffile.memmap(scan)
    regions = json.loads(records.read_text())["captures"][0]["regions"]
    result = {str(r["index"]): region_tilt(image, r["origin_yx"], r["extent_px"], cell_px)
              for r in regions}
    out.write_text(json.dumps(result, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
