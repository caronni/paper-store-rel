"""The certified tiles of one scan read on the scan, and their readings as
the bands the file's lines are written from (SAWTOOTH-TRUTH-2026-11-27
sections 3.1 and 3.8).

THE JOBS (`jobs_of`).  Every tile of the pages this scan's placements stand
on that holds a certificate, whichever capture's reading certified it, is
read through the placement that owns it among THIS scan's placements (the
receiver's owner rule, `truth.reading.tile_owners`, each placement with its
level's px per cell), from that placement's grid (`truth.reading.
start_grid`); a placement that carries no line is read like any other.  A
certified tile no placement of the scan covers is counted, not read.

THE KNOWN CELLS of a tile and plane (`tile_planes`), the receiver's own:
K's one plane from its certificate (`refine.certified_fields`), a colour
plane where its own certificate fixes it (`field_tiers.certified_template`);
1 ink, 0 none.  Each plane is read in its own channel (`truth.reading.
channels_of`).

THE READING (`read_tiles`): `truth.reading.read_tile` per tile and plane,
one tile with its planes a task, on a pool of `workers` threads (with one,
one after the other and no pool); the reads come back in the jobs' order
whatever the count.  A tile whose reading raises is kept with its reason
and read no further: one tile's failure stops nothing.

THE BANDS (`bands_of`): each read tile and plane put into the band of its
tile column (for the page's cell rows) and of its tile row (for its cell
columns), as `truth.reading.band_series` puts it for the call, keeping per
cell index what the call's series do not: the cell's position across its
band, the slope of its cell row in the scan there (from the tile's locked
grid), and the survey region of the placement that read it.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import numpy as np

from holo.receiver import data
from holo.receiver.format.identity import Family, FormatRow, SiteGeometry
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.plugins import field_tiers, fields_collect, refine

from .truth import reading

#: A certificate's key in a snapshot: (page, ty, tx, stream).
CertificateKey = tuple[int, int, int, str]


@dataclass(frozen=True)
class Job:
    """One certified tile to read: its page and tile, the survey region of
    the placement that owns it and the start grid (page cells by edge to
    native px by centre)."""

    page: int
    tile_yx: tuple[int, int]
    region: int
    start: np.ndarray


@dataclass(frozen=True)
class Read:
    """One tile and plane as read: its job, its plane, and the reading or
    the reason it failed."""

    job: Job
    plane: int
    reading: reading.TileReading | None
    failure: str | None


@dataclass(frozen=True)
class Band:
    """One plane's reading of one band of one page axis (`axis` 0 the cell
    rows, a band a tile column; 1 the cell columns, a band a tile row),
    along `scan_axis`: per cell index its centre in native px along the scan
    axis (NaN where not usable), its position across (the other scan axis,
    native px), the change of its cell row's along position per px across,
    and the survey region of the placement that read it (-1 unread)."""

    page: int
    axis: int
    band: int
    plane: int
    scan_axis: int
    centre_px: np.ndarray
    across_px: np.ndarray
    slope: np.ndarray
    region: np.ndarray


def tile_planes(row: FormatRow, geometry: SiteGeometry,
                certificates: Mapping[CertificateKey, data.Certificate],
                address: tuple[int, int, int], memo: dict,
                ) -> tuple[tuple[int, np.ndarray], ...]:
    """The certified planes of tile `address` (page, ty, tx), each with its
    known cells (64 x 64, 1 ink, 0 none): K's one plane from its
    certificate, a colour plane where its certificate fixes the plane; none
    where no certificate stands."""
    page, ty, tx = address
    if row.family is Family.K:
        held = [fact for key, fact in certificates.items()
                if key[:3] == address]
        if not held:
            return ()
        printed = refine.certified_fields(row, geometry, held[:1])[address]
        return ((0, np.asarray(printed, np.float64).reshape(
            TILE_CELLS, TILE_CELLS)),)
    found = []
    for plane in range(fields_collect.N_PLANES):
        template = field_tiers.certified_template(
            row, geometry, page, (ty, tx), plane, dict(certificates), memo)
        if template is None:
            continue
        cells = np.asarray(template.page_cells_yx, np.int64)
        known = np.full((TILE_CELLS, TILE_CELLS), np.nan)
        known[cells[:, 0] - TILE_CELLS * ty, cells[:, 1] - TILE_CELLS * tx] = \
            np.asarray(template.bits, np.float64)
        found.append((plane, known))
    return tuple(found)


def jobs_of(placements: Sequence[data.Placement],
            certificates: Mapping[CertificateKey, data.Certificate],
            ppc_of_level: Mapping[int, float],
            page_cells_yx: tuple[int, int],
            ) -> tuple[tuple[Job, ...], tuple[tuple[int, int, int], ...]]:
    """The tiles to read (the module doc), in page and tile order, and the
    certified tiles no placement of the scan covers."""
    owners: dict[tuple[int, int, int], int] = {}
    for page in sorted({int(placement.page) for placement in placements}):
        members = [at for at, placement in enumerate(placements)
                   if int(placement.page) == page]
        found = reading.tile_owners(
            [(placements[at], float(ppc_of_level[int(
                placements[at].level_index)])) for at in members],
            page_cells_yx)
        owners.update({(page, int(ty), int(tx)): members[index]
                       for (ty, tx), index in found.items()})
    jobs, without = [], []
    for address in sorted({key[:3] for key in certificates}):
        owner = owners.get(address)
        if owner is None:
            without.append(address)
            continue
        placement = placements[owner]
        jobs.append(Job(page=address[0], tile_yx=(address[1], address[2]),
                        region=int(placement.region_index),
                        start=reading.start_grid(placement)))
    return tuple(jobs), tuple(without)


def read_job(job: Job, planes: Sequence[np.ndarray], row: FormatRow,
             geometry: SiteGeometry,
             certificates: Mapping[CertificateKey, data.Certificate],
             ) -> tuple[Read, ...]:
    """One tile's certified planes read one after the other (the module
    doc); a failure is kept with its reason, never raised."""
    origin = (TILE_CELLS * job.tile_yx[0], TILE_CELLS * job.tile_yx[1])
    k_family = row.family is Family.K
    try:
        known = tile_planes(row, geometry, certificates,
                            (job.page, *job.tile_yx), {})
    except Exception as exc:  # noqa: BLE001 - a tile's failure is counted
        return (Read(job, -1, None, f"{type(exc).__name__}: {exc}"),)
    out = []
    for plane, cells in known:
        channels = reading.channels_of(len(planes), plane, k_family)
        try:
            found = reading.read_tile(planes, [channels], cells, origin,
                                      job.start)
        except Exception as exc:  # noqa: BLE001 - counted with its reason
            out.append(Read(job, plane, None, f"{type(exc).__name__}: {exc}"))
            continue
        out.append(Read(job, plane, found, None))
    return tuple(out)


def read_tiles(jobs: Sequence[Job], planes: Sequence[np.ndarray],
               row: FormatRow, geometry: SiteGeometry,
               certificates: Mapping[CertificateKey, data.Certificate],
               workers: int) -> tuple[Read, ...]:
    """Every job read (`read_job`) on `workers` threads, in the jobs'
    order; one worker makes no pool."""
    def one(job: Job) -> tuple[Read, ...]:
        return read_job(job, planes, row, geometry, certificates)

    if int(workers) <= 1:
        parts = [one(job) for job in jobs]
    else:
        with ThreadPoolExecutor(max_workers=int(workers)) as pool:
            parts = list(pool.map(one, jobs))
    return tuple(read for part in parts for read in part)


def _axis_cells(found: reading.TileReading, axis: int, scan_axis: int,
                ) -> tuple[np.ndarray, np.ndarray]:
    """Per cell row (axis 0) or column of a tile its position across the
    band and its row's along change per px across, from the locked grid."""
    affine = np.asarray(found.affine, np.float64)
    r0, c0 = found.origin_cells
    q = np.arange(TILE_CELLS) + 0.5
    cells = (np.c_[r0 + q, np.full(TILE_CELLS, c0 + TILE_CELLS / 2)]
             if axis == 0 else
             np.c_[np.full(TILE_CELLS, r0 + TILE_CELLS / 2), c0 + q])
    points = cells @ affine[:, :2].T + affine[:, 2]
    step = affine[:, 1 - axis]
    across = 1 - scan_axis
    slope = (float(step[scan_axis] / step[across])
             if step[across] != 0 else 0.0)
    return points[:, across], np.full(TILE_CELLS, slope)


def bands_of(reads: Sequence[Read], scan_axis_of: Mapping[tuple[int, int],
                                                          int],
             page_cells_yx: tuple[int, int]) -> tuple[Band, ...]:
    """The reads as bands (the module doc), each page axis along the scan
    axis `scan_axis_of` names for it (the call's); a page axis it names
    none of is left out."""
    height, width = (int(v) for v in page_cells_yx)
    found: dict[tuple[int, int, int, int], dict[str, np.ndarray]] = {}
    for read in reads:
        if read.reading is None:
            continue
        page = int(read.job.page)
        ty, tx = read.job.tile_yx
        r0, c0 = read.reading.origin_cells
        for axis, part, band, first, n_cells in (
                (0, read.reading.rows, int(tx), r0, height),
                (1, read.reading.cols, int(ty), c0, width)):
            scan_axis = scan_axis_of.get((page, axis))
            if scan_axis is None:
                continue
            key = (page, axis, band, int(read.plane))
            held = found.setdefault(key, {
                "centre": np.full(n_cells, np.nan),
                "across": np.full(n_cells, np.nan),
                "slope": np.full(n_cells, np.nan),
                "region": np.full(n_cells, -1, np.int64)})
            span = slice(int(first), int(first) + part.centre_px.size)
            usable = np.asarray(part.usable, bool)
            across, slope = _axis_cells(read.reading, axis, scan_axis)
            held["centre"][span] = np.where(usable, part.centre_px, np.nan)
            held["across"][span] = np.where(usable, across, np.nan)
            held["slope"][span] = np.where(usable, slope, np.nan)
            held["region"][span] = np.where(usable, int(read.job.region), -1)
    return tuple(Band(page=page, axis=axis, band=band, plane=plane,
                      scan_axis=int(scan_axis_of[(page, axis)]),
                      centre_px=held["centre"], across_px=held["across"],
                      slope=held["slope"], region=held["region"])
                 for (page, axis, band, plane), held in sorted(found.items()))
