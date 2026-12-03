"""tiffcommon.py: what dng2tiff.py and jpg2tiff.py share.

  measure_pitch   px per cell on five patches: the receiver's survey estimator
                  on a 2x2-box-filtered copy (the box kills a Bayer checker),
                  lines under MIN_PITCH_PX dropped, plus an axis-peak line as an
                  independent check.
  probe           does a 128x128-cell spot register? The receiver's own pose
                  fit, word search and cold correlation on the spot, exactly
                  the place pass without the survey; the held-out parity says
                  whether a pose is real. Tried at every candidate pitch the
                  two estimators suggest (and their 2x and sqrt-2 aliases),
                  at the centre and two more spots; the first pitch that
                  registers is the dpi.
  write_tiff      uncompressed 8-bit grey TIFF with the dpi in the tag (the
                  receiver's intake memmaps it; it reads the dpi from the
                  command line, not the tag).
  decode_line     the `holo.receiver decode` line for several TIFFs: one
                  --dpi-force per TIFF, in order.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import tifffile
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
import sys  # noqa: E402

sys.path.insert(0, str(ROOT / "src"))

from holo.receiver.format.identity import resolve_format_ref  # noqa: E402
from holo.receiver.plugins import cold, place, pose, survey, words  # noqa: E402

MIN_PITCH_PX = 2.3      # lines below this are a Bayer checker or JPEG blocks, never a cell
MAX_PITCH_PX = 20.0
PROBE_CELLS = 128


def axis_peak_pitch(patch: np.ndarray, lo: float = MIN_PITCH_PX, hi: float = MAX_PITCH_PX,
                    axis_deg: float = 8.0) -> float | None:
    """The strongest gradient-comb line within 8 deg of either image axis with
    a pitch in [lo, hi] px."""
    f = patch.astype(np.float64)
    gy, gx = np.gradient(f)
    magnitude = np.hypot(gy, gx)
    magnitude -= magnitude.mean()
    magnitude *= np.hanning(magnitude.shape[0])[:, None] * np.hanning(magnitude.shape[1])[None, :]
    spectrum = np.abs(np.fft.rfft2(magnitude))
    fy = np.fft.fftfreq(magnitude.shape[0])[:, None]
    fx = np.fft.rfftfreq(magnitude.shape[1])[None, :]
    radial = np.hypot(fy, fx)
    angle = np.degrees(np.arctan2(np.abs(fy), np.abs(fx)))
    window = (radial >= 1.0 / hi) & (radial <= 1.0 / lo) & ((angle <= axis_deg) | (angle >= 90.0 - axis_deg))
    if not window.any():
        return None
    spectrum = np.where(window, spectrum, 0.0)
    iy, ix = np.unravel_index(int(np.argmax(spectrum)), spectrum.shape)
    return float(1.0 / radial[iy, ix]) if spectrum[iy, ix] > 0 else None


def measure_pitch(u8: np.ndarray) -> tuple[float | None, list[float], list[float]]:
    """(median survey pitch or None, the survey votes, the axis-peak checks)."""
    h, w = u8.shape
    votes: list[float] = []
    checks: list[float] = []
    for fy, fx in ((0.5, 0.5), (0.3, 0.3), (0.3, 0.7), (0.7, 0.3), (0.7, 0.7)):
        cy, cx = int(h * fy), int(w * fx)
        half = survey.MEASURE_WINDOW_PX // 2
        patch = u8[max(0, cy - half):cy + half, max(0, cx - half):cx + half].astype(np.float64)
        if min(patch.shape) < 8 * MIN_PITCH_PX:
            continue
        check = axis_peak_pitch(patch)
        if check is not None:
            checks.append(check)
        m = survey._measure_cell_pitch(ndimage.uniform_filter(patch, size=2, mode="nearest"))
        if m is None:
            continue
        chosen, _, strong = m
        lines = [p for p, _ in strong if p >= MIN_PITCH_PX]
        if chosen >= MIN_PITCH_PX:
            votes.append(float(chosen))
        elif lines:
            votes.append(float(max(lines)))
    return (float(np.median(votes)) if votes else None), votes, checks


def candidate_pitches(votes: list[float], checks: list[float]) -> list[float]:
    """The pitches worth probing, best guesses first, de-duplicated at 3 %:
    the axis-peak estimate, the survey estimate, then their sqrt-2 and 2x
    aliases (a diagonal lock, a harmonic, a subharmonic). The axis peak goes
    first: on the phone JPEGs a spurious line near 4.5 px fools the survey
    estimator, and the axis peak was right in every case that registered."""
    seeds = [v for v in (float(np.median(checks)) if checks else None,
                         float(np.median(votes)) if votes else None) if v]
    out: list[float] = []
    for factor in (1.0, 1.0 / math.sqrt(2.0), 0.5, math.sqrt(2.0), 2.0):
        for seed in seeds:
            p = seed * factor
            if MIN_PITCH_PX <= p <= MAX_PITCH_PX and all(abs(p / q - 1.0) > 0.03 for q in out):
                out.append(p)
    return out


class Prober:
    """The receiver's place pass on a hand-cut spot, without the survey."""

    def __init__(self, format_ref: str, max_pages: int) -> None:
        self.row = resolve_format_ref(format_ref)
        self.ref = words.ReferenceField(self.row)
        self.pages = tuple(range(max_pages))

    def spot(self, u8: np.ndarray, cy: int, cx: int, pitch: float) -> dict | None:
        n = PROBE_CELLS
        halo = int(math.ceil(pose.HALO_CELLS * pitch))
        win = int(round(n * pitch))
        y0, x0 = cy - win // 2 - halo, cx - win // 2 - halo
        if y0 < 0 or x0 < 0 or y0 + win + 2 * halo > u8.shape[0] or x0 + win + 2 * halo > u8.shape[1]:
            return None
        luma = np.asarray(u8[y0:y0 + win + 2 * halo, x0:x0 + win + 2 * halo], np.float32)
        pixels = pose.window_pixels(luma, np.ones(luma.shape, bool), (halo, halo), (n, n), pitch,
                                    float(np.percentile(luma, 95)), self.row)
        if pixels is None:
            return None
        fit = pose.fit_window_pose(pixels, None)
        if fit.segment is None:
            return {"fit": None}
        sample = pose.sample_segment(pixels, fit.segment)
        if sample is None:
            return {"fit": None}
        core = pose.address_core(sample.mask)
        memo = pose.ScoreMemo(self.ref)
        declared = cold.hypothesis_count((n, n), self.row.cells_yx, len(self.pages))
        floor = place.min_support_for(declared)
        out = cold.correlate_patch(sample.evidence, sample.bits, core, self.ref, self.pages, declared, floor,
                                   memo, place.GATE_SEARCH_TRUE, place.GATE_VALIDATION_TRUE,
                                   place.GATE_RIVAL_DECOY, place.GATE_MINIMUM_GAP, place.NEIGHBOR_RADIUS_CELLS)
        result = {"fit": fit.segment, "accepted": bool(out.accepted), "reason": out.reason, "best": out.best}
        if out.best is not None:
            whole = memo.parity_score(sample.evidence, sample.bits, core, out.best.page, out.best.origin_yx,
                                      out.best.rot_k, pose.WHOLE_WORD_PARITY)
            result["ber"] = whole[1] / max(whole[2], 1)
        return result

    def registering_pitch(self, u8: np.ndarray, candidates: list[float], log) -> tuple[float | None, dict | None]:
        """The first candidate pitch whose spot registers at the centre or at
        one of two more spots; (None, None) when none does."""
        h, w = u8.shape
        for pitch in candidates:
            for fy, fx in ((0.5, 0.5), (0.35, 0.35), (0.65, 0.65)):
                r = self.spot(u8, int(h * fy), int(w * fx), pitch)
                if r is None or r["fit"] is None:
                    log(f"  probe {pitch:5.2f} px at ({fy:.2f},{fx:.2f}): no lattice fit")
                    continue
                sg, b = r["fit"], r["best"]
                tag = (f"page {b.page} rot {b.rot_k} search {b.search_mismatch:.3f} held-out "
                       f"{b.validation_mismatch:.3f} z {b.soft_z:.1f} pilot BER {r['ber']:.3f}") if b else "no peak"
                log(f"  probe {pitch:5.2f} px at ({fy:.2f},{fx:.2f}): fit {sg.pitch_yx_px[0]:.2f}/{sg.pitch_yx_px[1]:.2f} px "
                    f"{sg.pose.angle_deg:+.1f} deg; {'REGISTERS' if r['accepted'] else 'refused'}: {tag}")
                if r["accepted"]:
                    return pitch, r
        return None, None


def write_tiff(path: Path, u8: np.ndarray, dpi: int | None, description: str) -> None:
    tifffile.imwrite(path, u8, photometric="minisblack",
                     resolution=((dpi if dpi else 72, 1), (dpi if dpi else 72, 1)),
                     resolutionunit="INCH", description=description)


def rel(p: Path) -> str:
    p = p.resolve()
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)


def decode_line(tiffs: list[Path], dpis: list[int], format_ref: str, max_pages: int, workers: int,
                diag: int, name: str) -> str:
    run = ROOT / "scratch" / "typed-11-04" / "holo3" / name
    scans = " ".join(rel(t) for t in tiffs)
    forced = " ".join(f"--dpi-force {d}" for d in dpis)
    return (f"PYTHONPATH=src env/bin/python -m holo.receiver decode {scans} {forced} "
            f"--format {format_ref} --max-pages {max_pages} --workers {workers} --diag {diag} "
            f"--run-dir {rel(run)} --out {rel(run.parent / (name + '.bin'))}")


def add_common_args(ap) -> None:
    ap.add_argument("--format", default="C3-K-R0547@35x24")
    ap.add_argument("--max-pages", type=int, default=2, help="the volume's page count (stage 4: 2)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--diag", type=int, default=8023)
    ap.add_argument("--name", help="run name for --run-dir/--out (default: the first file's stem, +N)")
    ap.add_argument("--no-probe", action="store_true",
                    help="skip the registration probe; the dpi is then the survey estimate")


def finish(files: list[Path], tiffs: list[Path], dpis: list[int | None], a, prefix: str) -> int:
    """The combined decode line, or what is missing."""
    usable = [(t, d) for t, d in zip(tiffs, dpis) if d]
    if not usable:
        print(f"\n{prefix}: no file has a dpi; nothing to decode")
        return 2
    name = a.name or (usable[0][0].stem.split(".")[0] + (f"+{len(usable) - 1}" if len(usable) > 1 else ""))
    left_out = [t.name for t, d in zip(tiffs, dpis) if not d]
    if left_out:
        print(f"\nleft out (no dpi): {', '.join(left_out)}")
    print(f"\nsuggested decode (one --dpi-force per TIFF, same order; the pane at http://localhost:{a.diag}/ "
          f"while it runs):\n")
    print(decode_line([t for t, _ in usable], [d for _, d in usable], a.format, a.max_pages, a.workers, a.diag, name))
    return 0


def settle_dpi(u8: np.ndarray, prober: Prober | None, pitch_in: float, log) -> tuple[int | None, str]:
    """Measure, probe, decide: (dpi or None, a one-line verdict)."""
    pitch, votes, checks = measure_pitch(u8)
    log(f"pitch: survey {', '.join(f'{v:.2f}' for v in votes) or '-'}; "
        f"axis-peak {', '.join(f'{v:.2f}' for v in checks) or '-'}")
    if prober is not None:
        candidates = candidate_pitches(votes, checks)
        if candidates:
            found, r = prober.registering_pitch(u8, candidates, log)
            if found is not None:
                sg = r["fit"]
                exact = 0.5 * (sg.pitch_yx_px[0] + sg.pitch_yx_px[1])
                dpi = round(exact / pitch_in)
                return dpi, f"REGISTERS at {exact:.3f} px/cell -> {dpi} dpi (pilot BER {r['ber']:.3f})"
            return None, "does not register at any candidate pitch; no dpi"
        return None, "no lattice line at all; no dpi"
    unprobed = float(np.median(checks)) if checks else pitch
    if unprobed is None:
        return None, "no lattice line; no dpi"
    dpi = round(unprobed / pitch_in)
    note = ""
    if pitch is not None and checks and abs(unprobed / pitch - 1.0) > 0.06:
        note = f" (WARNING: the survey estimate {pitch:.2f} px disagrees; the axis peak was taken, unprobed)"
    return dpi, f"{unprobed:.3f} px/cell -> {dpi} dpi, unprobed{note}"
