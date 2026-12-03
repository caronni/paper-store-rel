"""A scan opened outside a decode, as a decode opens it (SAWTOOTH-SPLIT-
2026-11-26 section 6): hashed and its planes written by the receiver's own
intake (`intake.ingest_capture`, the capture id the sha256 of the file's
bytes, its native planes as memory maps under a working folder), and its
regions from the receiver's own survey (`survey.survey_capture`) with the
declared values a decode of the same scan declares, so a file written
from them names the regions the decode's survey folds.  k is the
format's (`color_sites.cell_dots_of`), the declared cell the format's
pitch at the declared dpi (`measure.declared_pitch_px`).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from holo.receiver.data import Capture, PlaneRaster, Region
from holo.receiver.format import identity
from holo.receiver.lib.sawtooth_file import CaptureEntry, Declared
from holo.receiver.plugins import intake, survey
from holo.receiver.plugins.color_sites import cell_dots_of

from . import measure


@dataclass(frozen=True)
class Scan:
    """One opened scan: the receiver's capture and its plane rasters, the
    survey's regions, and the declared values."""

    capture: Capture
    rasters: tuple[PlaneRaster, ...]
    regions: tuple[Region, ...]
    format_ref: str
    k: int
    declared_px: float

    def planes(self) -> tuple[np.ndarray, ...]:
        """The native planes the survey reads (`survey.native_view`)."""
        return survey.native_view(self.capture, self.rasters).planes

    def capture_entry(self) -> CaptureEntry:
        return CaptureEntry(sha256=self.capture.capture_id,
                            shape_px=tuple(int(v) for v in
                                           self.capture.shape_px),
                            channels=int(self.capture.channels),
                            name=Path(self.capture.path).name)

    def declared(self) -> Declared:
        return Declared(dpi=float(self.capture.dpi),
                        dpi_forced=bool(self.capture.dpi_forced),
                        format_ref=self.format_ref, cell_dots=int(self.k),
                        cell_px=float(self.declared_px))


def open_scan(path: Path, dpi: float, dpi_forced: bool, format_ref: str,
              work_dir: Path) -> Scan:
    """`path` opened under `work_dir` (its planes live there while the
    scan is read) at the declared `dpi` and format (the module doc)."""
    row = identity.resolve_format_ref(format_ref)
    capture, rasters, _events = intake.ingest_capture(
        Path(path), float(dpi), row.pitch_in, row.family, Path(work_dir),
        dpi_forced=bool(dpi_forced))
    found, _survey_events = survey.survey_capture(capture, rasters,
                                                  row.pitch_in)
    return Scan(capture=capture, rasters=tuple(rasters),
                regions=tuple(found.regions), format_ref=str(format_ref),
                k=int(cell_dots_of(row)),
                declared_px=measure.declared_pitch_px(capture, row.pitch_in))
