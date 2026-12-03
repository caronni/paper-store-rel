"""Hand-built inputs for the sawtooth command with a snapshot (`holo.sawtooth.seen`,
`replaced`, `readback`, `certified`): lattice bands with planted lines, calls by hand, blind
files, synthetic tile readings and a stand-in scan, so that every rule runs without a render or
a decode.  Plain functions; importing this module builds nothing.

THE LATTICE.  A page axis of `n` cells along one scan axis, its cells `cell_px` wide from
`origin_px` (the first cell's start), a planted line at cell c of d dots making that cell
d * cell_px / k narrower (+1) or wider (-1); a band's lattice moved by `drift_px` per band (a
page turned on the scanner) and bowed by `bow(band)`; its END of cell i (the edge in scan order)
is `end_px`."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import numpy as np

from holo.receiver import data
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_facts as facts
from holo.sawtooth import certified
from holo.sawtooth.scan import Scan
from holo.sawtooth.truth import lines as truth_lines
from holo.sawtooth.truth.pooled import AxisCall, Joint, PooledCall, ScanAxisCall
from holo.sawtooth.truth.reading import AxisReading, TileReading

K: int = 2
CELL_PX: float = 8.0
DOT_PX: float = CELL_PX / K
N_CELLS: int = 768
ORIGIN_PX: float = 100.0
BANDS: int = 12
#: The one region of the hand-built page, and its capture.
SHAPE_PX: tuple[int, int] = (6400, 6400)


def region(index: int = 0, origin_yx: tuple[int, int] = (0, 0),
           extent_px: tuple[int, int] = SHAPE_PX,
           capture_id: str = facts.CAPTURE_ID) -> data.Region:
    return data.Region(capture_id=capture_id, region_index=index, origin_yx=origin_yx,
                       step_px=32, cells=np.ones((extent_px[0] // 32, extent_px[1] // 32), bool),
                       extent_px=extent_px, area_mm2=100.0, median_tensor_score=1.0)


REGION = region()


@dataclass(frozen=True)
class Lattice:
    """One page axis to draw (the module doc)."""

    n: int = N_CELLS
    cell_px: float = CELL_PX
    origin_px: float = ORIGIN_PX
    k: int = K
    drift_px: float = 0.0
    lines: tuple[tuple[int, int, int], ...] = ()

    def widths(self) -> np.ndarray:
        widths = np.full(self.n, self.cell_px)
        for cell, dots, sign in self.lines:
            widths[cell] -= sign * dots * self.cell_px / self.k
        return widths

    def edges(self, band: int = 0) -> np.ndarray:
        return self.origin_px + band * self.drift_px + np.r_[0.0, np.cumsum(self.widths())]

    def centres(self, band: int = 0) -> np.ndarray:
        edges = self.edges(band)
        return 0.5 * (edges[:-1] + edges[1:])

    def end_px(self, cell: int, band: int = 0) -> float:
        return float(self.edges(band)[cell + 1])


def across_of(band: int) -> float:
    """A band's position across: the middle of tile column `band` of the page."""
    return ORIGIN_PX + (64 * band + 32) * CELL_PX


def band(lattice: Lattice, number: int, *, page: int = 0, axis: int = 0, scan_axis: int = 0,
         plane: int = 0, region: int = 0, read: slice | None = None, bow_px: float = 0.0,
         slope: float = 0.0) -> certified.Band:
    """One band of `lattice` read whole (or on `read` alone) by `region`, moved by `bow_px`."""
    centre = lattice.centres(number) + bow_px
    mask = np.zeros(lattice.n, bool)
    mask[read if read is not None else slice(None)] = True
    return certified.Band(
        page=page, axis=axis, band=number, plane=plane, scan_axis=scan_axis,
        centre_px=np.where(mask, centre, np.nan),
        across_px=np.where(mask, across_of(number), np.nan),
        slope=np.where(mask, slope, np.nan),
        region=np.where(mask, region, -1).astype(np.int64))


def bands(lattice: Lattice, count: int = BANDS, **kwargs: object) -> list[certified.Band]:
    return [band(lattice, number, **kwargs) for number in range(count)]


def axis_call(lines: Sequence[tuple[int, int, int]] = (), *, n: int = N_CELLS,
              blind: Sequence[tuple[int, int]] | None = None,
              square: Sequence[int] = (), page: int = 0, axis: int = 0, scan_axis: int = 0,
              told: bool = True) -> AxisCall:
    """A page axis' call by hand: its lines (cell, dots, sign), every index sighted but the
    `blind` [start, stop) ranges (the two at each end by default), those in `square` told by
    their form."""
    state = np.full(n, truth_lines.STATE_NONE, np.int8)
    for start, stop in ((0, 2), (n - 2, n)) if blind is None else blind:
        state[start:stop] = truth_lines.STATE_BLIND
    called = tuple(truth_lines.Line(index=c, dots=d, sign=s, mean_dots=float(s * d),
                                    se_dots=0.05, bands=BANDS, square=c in square)
                   for c, d, s in lines)
    for line in called:
        state[line.index] = truth_lines.STATE_LINE
    return AxisCall(page=page, axis=axis, scan_axis=scan_axis, told=told, drift_cells=0.0,
                    noise_dots={0: 0.1}, lines=called, state=state,
                    mean_dots=np.zeros(n), se_dots=np.full(n, 0.05), bands=np.full(n, BANDS))


def joint(position_px: float, size_px: float = 2.0, *, scan_axis: int = 0,
          square: bool = False) -> Joint:
    return Joint(scan_axis=scan_axis, position_px=position_px, size_px=size_px,
                 size_dots=size_px / DOT_PX, se_dots=0.05, se_px=0.2, bands=BANDS, square=square,
                 cells=((0, 0, 100),))


def pooled(axes: Sequence[AxisCall], joints: Sequence[Joint] = (),
           sighted_px: Sequence[tuple[float, float]] = ()) -> PooledCall:
    """A call of the given page axes, with scan axis 0's joints and sighted stretches."""
    scans = tuple(ScanAxisCall(scan_axis=s, joints=tuple(j for j in joints if j.scan_axis == s),
                               sighted_px=tuple(sighted_px) if s == 0 else ())
                  for s in sorted({a.scan_axis for a in axes} | {j.scan_axis for j in joints}))
    return PooledCall(axes=tuple(axes), scan_axes=scans, rounds=1)


def entry(capture_id: str = facts.CAPTURE_ID,
          name: str = "scan.tiff") -> sawtooth_file.CaptureEntry:
    return sawtooth_file.CaptureEntry(sha256=capture_id, shape_px=SHAPE_PX, channels=1,
                                      name=name)


def declared(k: int = K, cell_px: float = CELL_PX,
             dpi: float = 2400.0) -> sawtooth_file.Declared:
    return sawtooth_file.Declared(dpi=dpi, dpi_forced=False, format_ref=facts.FORMAT_REF,
                                  cell_dots=k, cell_px=cell_px)


def flat(along_px: float, first: float = 0.0,
         last: float = float(SHAPE_PX[1] - 1)) -> list[list[float]]:
    """A straight line across [first, last] at `along_px`."""
    return [[first, along_px], [last, along_px]]


def blind_file(rows: Sequence[tuple[list, int, int]] = (),
               joints_rows: Sequence[tuple[float, float]] = (),
               regions: Sequence[data.Region] = (REGION,),
               region_of: Sequence[int] | None = None, *, k: int = K,
               cell_px: float = CELL_PX, device_px: float | None = None,
               dpi: float = 2400.0, capture_id: str = facts.CAPTURE_ID,
               name: str = "scan.tiff") -> sawtooth_file.SawtoothFile:
    """A blind file by hand: its row lines (points, dots, sign; on region `region_of[i]`, 0 by
    default) and its row joints, declared at `cell_px`, each region's rows measured at
    `device_px` (`cell_px` where not given), the cell size by the format's formula on it."""
    held = [(points, 0 if region_of is None else region_of[at], dots, sign)
            for at, (points, dots, sign) in enumerate(rows)]
    return facts.sawtooth_file_of(entry(capture_id, name), declared(k, cell_px, dpi), regions,
                                  {"rows": held}, {"rows": list(joints_rows)},
                                  device_px={(r.region_index, "rows"): (
                                      cell_px if device_px is None else device_px)
                                      for r in regions},
                                  verdict="schedule", notes={"tool": "hand"})


# --------------------------------------------------------- tile readings and a scan
def tile_reading(page_y: Lattice, page_x: Lattice, ty: int, tx: int, seed: int,
                 noise_px: float = 0.05) -> TileReading:
    """The reading a tile lock would give on the two lattices (cell rows along scan y, cell
    columns along scan x), with seeded noise on every centre."""
    rng = np.random.default_rng(seed)
    r0, c0 = 64 * ty, 64 * tx
    affine = np.array([[page_y.cell_px, 0.0, page_y.origin_px],
                       [0.0, page_x.cell_px, page_x.origin_px]])
    rows = page_y.centres()[r0:r0 + 64] + rng.normal(0.0, noise_px, 64)
    cols = page_x.centres()[c0:c0 + 64] + rng.normal(0.0, noise_px, 64)
    usable = np.ones(64, bool)
    return TileReading(origin_cells=(r0, c0), affine=affine, block_rms_px=0.1, score=0.9,
                       rows=AxisReading(0, rows, np.ones(64), usable),
                       cols=AxisReading(1, cols, np.ones(64), usable))


def fake_read_job(page_y: Lattice, page_x: Lattice) -> Callable[..., tuple]:
    """A stand-in for `certified.read_job`: the tile's one plane read on the lattices, its noise
    seeded by the tile's address."""
    def read(job: certified.Job, planes: object, row: object, geometry: object,
             certificates: object) -> tuple[certified.Read, ...]:
        ty, tx = job.tile_yx
        seed = 20261127 + 1000 * job.page + 100 * ty + tx
        return (certified.Read(job, 0, tile_reading(page_y, page_x, ty, tx, seed), None),)
    return read


class StandIn(Scan):
    """A scan with no rasters, for `seen.sight` (its planes are never read by a stand-in
    reader)."""

    def planes(self) -> tuple[np.ndarray, ...]:
        return (np.zeros((1, 1), np.uint8),)


def capture(capture_id: str = facts.CAPTURE_ID, name: str = "scan.tiff") -> data.Capture:
    level = data.Level(index=0, ppc=Fraction(4), scale=Fraction(1),
                       shape_px=SHAPE_PX, label="l0")
    return data.Capture(capture_id=capture_id, path=Path(name), dpi=1200.0, shape_px=SHAPE_PX,
                        channels=1, platen_backing=0.9, levels=(level,), plane_dir=Path("planes"))


def stand_in(capture_id: str = facts.CAPTURE_ID, name: str = "scan.tiff") -> StandIn:
    return StandIn(capture=capture(capture_id, name), rasters=(),
                   regions=(replace(REGION, capture_id=capture_id),),
                   format_ref=facts.FORMAT_REF, k=3, declared_px=4.0)


def whole_page_placement(capture_id: str = facts.CAPTURE_ID, cells: int = 448,
                         pitch_px: float = 4.0, origin_px: float = ORIGIN_PX) -> data.Placement:
    """One placement whose window is the whole page (`cells` a side), on a lattice of
    `pitch_px` from `origin_px`."""
    grid = np.stack(np.meshgrid(np.arange(cells), np.arange(cells), indexing="ij"), axis=-1)
    wid = (capture_id, 0, 0, (0, 0, cells, cells))
    return replace(facts.placement(wid=wid), capture_id=capture_id, pitch_px=pitch_px,
                   native_affine=(pitch_px, 0.0, origin_px, 0.0, pitch_px, origin_px),
                   local_cells_yx=grid.reshape(-1, 2).astype(np.int16))
