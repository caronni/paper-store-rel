"""The sawtooth command with a decode's snapshot (SAWTOOTH-TRUTH-2026-11-27
section 3.9): `sawtooth SCAN... --facts FACTS`, `run`.

Every scan is opened as without a snapshot, one after the other, and gets
its BLIND file as without one (the detector's, or the operator's list).
For every scan the snapshot holds placements of, the certified tiles of the
pages those placements stand on are read on the scan (`certified`: the
owner among THIS scan's placements, its grid, the tile's known cells, the
reading on `workers` threads; a tile that fails is counted with its
reason), and the scan's rasters are let go.  Then the lines and joints are
called (`calls`), and the scan's file is its blind file with the truth
standing wherever it sees (`replaced.seen_file`), read back as a decode
reads it (`readback.read_back`).  A scan the snapshot holds no placement
of, or none of whose placements' pages holds a certificate, keeps its
blind file as it is, and its summary says so; that is no refusal.

THE REFUSALS (`check_scan`), each before anything is written: a scan
declared otherwise than its decode declared it (the decode's survey names
other regions than the scan's survey at the declared values, or the
snapshot's line list of the scan does, `store_folds_steps.
steps_regions_agree`; a placement at a level the scan's ladder does not
hold), and a format whose dots a cell are not the snapshot's line list's
where it holds one.

THE FILES: one SCAN-STEM.sawtooth.json a scan, and one snapshot to resume
from beside them, named after the first scan given (`RESUME_SUFFIX`): the
snapshot's facts without the placements and the line list of every given
scan (`resume.resume_facts`, for each), every other fact kept, so that the
next decode folds the new files at its start and places those scans'
windows anew.  Nothing is written over an existing file, and nothing at
all before every scan is read.

THE NEXT STEP (`next_step`), after the summaries: two argument lines for
`decode`, each after its sentence, naming every given scan with its
declared value in order and every file written: one continues a decode
that did not finish from the snapshot (a finished decode resumes finished
and places no window, so it reads none of the new lines), one decodes
afresh; both with `--out` FIRST-STEM`DECODE_SUFFIX` in the folder written
to.  Where the snapshot holds facts of other scans, the decode is given
those scans as before (this tool cannot name them).
"""
from __future__ import annotations

import shlex
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from holo.receiver import data, snapshot, store_folds_steps
from holo.receiver.format import identity
from holo.receiver.format.identity import FormatRow
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.lib.sawtooth_file import SawtoothFile
from holo.receiver.plugins import color_region, intake

from . import certified, replaced, resume
from .readback import ReadBack, read_back
from .scan import Scan, open_scan
from .truth import reading
from .truth.pooled import PooledCall, pooled_call

#: The snapshot to resume from and the next decode's payload, after the
#: first scan's stem.
RESUME_SUFFIX: str = ".resume.facts.npz"
DECODE_SUFFIX: str = ".decode"
#: What a scan's summary says where its tiles saw nothing.
NO_PLACEMENT: str = ("the snapshot holds no placement of this scan: its "
                     "blind file as it is")
NO_CERTIFICATE: str = ("nothing seen: no certificate on the pages its "
                       "placements stand on; its blind file as it is")


@dataclass(frozen=True)
class Declared:
    """One scan as given: its path, declared dpi and whether forced."""

    path: Path
    dpi: float
    forced: bool


@dataclass(frozen=True)
class Sight:
    """One scan read: the opened scan (its rasters let go), its blind file,
    its placements in the snapshot, the certificates on their pages, the
    tiles read and those no placement covers."""

    scan: Scan
    blind: SawtoothFile
    placements: tuple[data.Placement, ...]
    certificates: Mapping[certified.CertificateKey, data.Certificate]
    reads: tuple[certified.Read, ...]
    without_owner: tuple[tuple[int, int, int], ...]


@dataclass(frozen=True)
class Written:
    """One scan's outcome: its file and path, what replaced what, the read
    back, and the summary's words where nothing was seen."""

    file: SawtoothFile
    path: Path
    tally: replaced.Tally | None
    back: ReadBack | None
    said: str
    read: int
    failed: int


@dataclass(frozen=True)
class Outcome:
    """What `run` wrote: every scan's outcome, the snapshot, the next
    decode's payload path (nothing written there) and how many other scans
    the snapshot holds facts of."""

    scans: tuple[Written, ...]
    resume_path: Path
    decode_path: Path
    other_captures: int


def outputs(first_scan: Path, out_dir: Path) -> tuple[Path, Path]:
    """The snapshot's path and the next decode's payload path."""
    stem = Path(first_scan).stem
    return (Path(out_dir) / f"{stem}{RESUME_SUFFIX}",
            Path(out_dir) / f"{stem}{DECODE_SUFFIX}")


# ---------------------------------------------------------------- the inputs
def inputs_of(capture_id: str, facts: Sequence[object]) -> tuple[
        tuple[data.Placement, ...],
        dict[certified.CertificateKey, data.Certificate]]:
    """The snapshot's placements of capture `capture_id` and every
    certificate on the pages they stand on, whichever capture certified
    it."""
    placements = tuple(fact for fact in facts
                       if isinstance(fact, data.Placement)
                       and fact.capture_id == capture_id)
    pages = {int(placement.page) for placement in placements}
    certificates = {
        (int(fact.page), int(fact.ty), int(fact.tx), str(fact.stream_id)):
        fact for fact in facts
        if isinstance(fact, data.Certificate) and int(fact.page) in pages}
    return placements, certificates


def _boxes(regions: Sequence[data.Region]) -> list[tuple]:
    return sorted((int(region.region_index),
                   tuple(int(v) for v in region.origin_yx),
                   tuple(int(v) for v in region.extent_px))
                  for region in regions)


def check_scan(scan: Scan, facts: Sequence[object], k: int,
               facts_name: str) -> None:
    """THE REFUSALS (the module doc) of one opened scan, by name."""
    capture_id = scan.capture.capture_id
    ours = [fact for fact in facts
            if getattr(fact, "capture_id", None) == capture_id]
    steps = [fact for fact in ours if isinstance(fact, data.CaptureSteps)]
    surveys = [fact for fact in ours if isinstance(fact, data.CaptureSurvey)]
    if steps and int(steps[0].k) != int(k):
        raise ValueError(f"{facts_name}: the CaptureSteps of "
                         f"{scan.capture.path.name} holds k = "
                         f"{int(steps[0].k)} dots a cell, not the format's "
                         f"{int(k)}")
    if surveys and _boxes(surveys[0].regions) != _boxes(scan.regions):
        raise ValueError(f"{facts_name}: the decode's survey of "
                         f"{scan.capture.path.name} names the regions "
                         f"{_boxes(surveys[0].regions)}, the scan surveyed "
                         f"at the declared values {_boxes(scan.regions)}: "
                         f"declare the scan as its decode declared it")
    if steps:
        try:
            store_folds_steps.steps_regions_agree(steps[0], data.CaptureSurvey(
                capture_id, scan.regions, None, None))
        except data.IntegrityError as exc:
            raise ValueError(str(exc)) from None
    missing = sorted({int(fact.level_index) for fact in ours
                      if isinstance(fact, data.Placement)}
                     - {int(level.index) for level in scan.capture.levels})
    if missing:
        raise ValueError(f"{facts_name}: placements of "
                         f"{scan.capture.path.name} at levels {missing}, "
                         f"which the scan's ladder at the declared values "
                         f"does not hold: declare the scan as its decode "
                         f"declared it")


# ---------------------------------------------------------- the reading
def page_cells_of(row: FormatRow) -> tuple[int, int]:
    return (int(row.tiles_yx[0]) * TILE_CELLS,
            int(row.tiles_yx[1]) * TILE_CELLS)


def sight(declared: Declared, format_ref: str, facts: Sequence[object],
          facts_name: str, blind: Callable[[Scan], SawtoothFile],
          workers: int) -> Sight:
    """One scan opened, held to its decode (`check_scan`), given its blind
    file, and its certified tiles read; its rasters let go after."""
    row = identity.resolve_format_ref(format_ref)
    geometry = identity.build_site_geometry(row)
    k = int(color_region.cell_dots_of(row))
    with tempfile.TemporaryDirectory(prefix="holo-sawtooth-") as work:
        scan = open_scan(declared.path, declared.dpi, declared.forced,
                         format_ref, Path(work))
        check_scan(scan, facts, k, facts_name)
        file = blind(scan)
        placements, certificates = inputs_of(scan.capture.capture_id, facts)
        jobs, without = certified.jobs_of(
            placements, certificates,
            {int(level.index): float(level.ppc)
             for level in scan.capture.levels}, page_cells_of(row))
        reads = (certified.read_tiles(jobs, scan.planes(), row, geometry,
                                      certificates, workers)
                 if jobs else ())
    return Sight(replace(scan, rasters=()), file, placements, certificates,
                 reads, without)


def calls(sights: Sequence[Sight], k: int,
          page_cells_yx: tuple[int, int]) -> tuple[PooledCall | None, ...]:
    """Every scan's lines and joints called from that scan's own readings
    (`truth.reading.band_series`, `truth.pooled.pooled_call` on its declared
    cell); None for a scan that read no tile."""
    out = []
    for found in sights:
        read = [(int(r.job.page), r.job.tile_yx, int(r.plane), r.reading)
                for r in found.reads if r.reading is not None]
        if not read:
            out.append(None)
            continue
        out.append(pooled_call(reading.band_series(read, page_cells_yx), k,
                               float(found.scan.declared_px)))
    return tuple(out)


def _counts(found: Sight) -> dict[str, object]:
    by_plane: dict[str, dict[str, int]] = {}
    for read in found.reads:
        mine = by_plane.setdefault(str(read.plane), {"read": 0, "failed": 0})
        mine["read" if read.reading is not None else "failed"] += 1
    return {
        "placements": len(found.placements),
        "certified_tiles": len({key[:3] for key in found.certificates}),
        "certified_tiles_without_owner": len(found.without_owner),
        "tile_planes_read": sum(1 for r in found.reads
                                if r.reading is not None),
        "tile_planes_failed": sum(1 for r in found.reads
                                  if r.reading is None),
        "by_plane": by_plane,
        "failures": [{"page": int(r.job.page),
                      "tile": [int(v) for v in r.job.tile_yx],
                      "plane": int(r.plane), "reason": str(r.failure)}
                     for r in found.reads if r.reading is None]}


def written(found: Sight, call: PooledCall | None, path: Path,
            snapshot_named: Mapping[str, str], row: FormatRow,
            k: int) -> Written:
    """One scan's file (the module doc) and its outcome."""
    counts = _counts(found)
    read, failed = (int(counts["tile_planes_read"]),
                    int(counts["tile_planes_failed"]))
    if not found.placements:
        return Written(found.blind, path, None, None, NO_PLACEMENT, 0, 0)
    if call is None:
        said = (NO_CERTIFICATE if not found.certificates else
                f"nothing seen: none of its {len(found.reads)} tile-planes "
                f"read")
        return Written(found.blind, path, None, None, said, read, failed)
    page_cells = page_cells_of(row)
    bands = certified.bands_of(
        found.reads, {(int(a.page), int(a.axis)): int(a.scan_axis)
                      for a in call.axes}, page_cells)
    file, tally = replaced.seen_file(
        found.blind, replaced.Seen(call, bands, page_cells, snapshot_named,
                                   counts), k)
    back = read_back(file, found.placements, found.scan, row, call)
    notes = dict(file.notes)
    notes["truth"] = {**notes["truth"], "read_back": {
        **back.counts(), "differ_list": list(back.differ),
        "refused_list": list(back.refused)}}
    return Written(replace(file, notes=notes), path, tally, back, "", read,
                   failed)


# ------------------------------------------------------------------- the run
def run(scans: Sequence[Declared], format_ref: str, facts_path: Path,
        outs: Sequence[Path], resume_path: Path, decode_path: Path,
        blind: Callable[[Scan], SawtoothFile], workers: int) -> Outcome:
    """The command with a snapshot (the module doc): every scan read, then
    called and its file built, then every file and the snapshot written;
    a refusal raises `ValueError` before anything is written."""
    row = identity.resolve_format_ref(format_ref)
    k = int(color_region.cell_dots_of(row))
    facts = snapshot.read(Path(facts_path))
    named = {"name": Path(facts_path).name,
             "sha256": intake.sha256_file(Path(facts_path))}
    sights = [sight(declared, format_ref, facts, named["name"], blind,
                    workers) for declared in scans]
    done = tuple(written(found, call, out, named, row, k)
                 for found, call, out in zip(
                     sights, calls(sights, k, page_cells_of(row)), outs))
    ids = [found.scan.capture.capture_id for found in sights]
    kept: Sequence[object] = facts
    for capture_id in ids:
        kept = resume.resume_facts(kept, capture_id)
    others = {getattr(fact, "capture_id", None) for fact in facts} - {
        None, *ids}
    Path(resume_path).parent.mkdir(parents=True, exist_ok=True)
    made: list[Path] = []
    try:
        for scan in done:
            sawtooth_file.write(scan.file, scan.path)
            made.append(scan.path)
        resume.write_resume(Path(resume_path), kept)
    except (ValueError, OSError):
        for path in made:
            path.unlink()
        raise
    return Outcome(done, Path(resume_path), Path(decode_path), len(others))


# ------------------------------------------------------------ what is said
def seen_words(scan: Written) -> str:
    """What a scan's summary adds with a snapshot (the module doc)."""
    if scan.tally is None:
        return scan.said
    lines = ", ".join(f"{name} lines {held['truth']} from the truth "
                      f"{held['blind']} kept {held['removed']} removed"
                      for name, held in scan.tally.lines.items())
    joints = ", ".join(f"{name} joints {held['truth']} from the truth "
                       f"{held['blind']} kept {held['removed']} removed"
                       for name, held in scan.tally.joints.items())
    back = scan.back.counts()
    return (f"seen: {scan.read} tile-planes read ({scan.failed} failed); "
            f"{lines}; {joints}; read back: {back['agree']} windows agree, "
            f"{back['differ']} differ, {back['refused']} refused")


def _value(dpi: float) -> str:
    value = float(dpi)
    return str(int(value)) if value.is_integer() else repr(value)


def decode_lines(scans: Sequence[Declared], format_ref: str,
                 outcome: Outcome) -> tuple[str, str]:
    """The next decode's two argument lists, each one shell line: to
    continue from the snapshot (every scan and its declared value in
    order, the format, every file written, the snapshot and `--out`), and
    to decode afresh (the same without the snapshot)."""
    declared = [str(scan.path) for scan in scans]
    for scan in scans:
        declared += ["--dpi-force" if scan.forced else "--dpi",
                     _value(scan.dpi)]
    declared += ["--format", str(format_ref)]
    for scan in outcome.scans:
        declared += ["--sawtooth", str(scan.path)]
    out = ["--out", str(outcome.decode_path)]
    return (shlex.join([*declared, "--resume", str(outcome.resume_path),
                        *out]),
            shlex.join([*declared, *out]))


def next_step(scans: Sequence[Declared], format_ref: str,
              outcome: Outcome) -> tuple[str, ...]:
    """The lines on stdout after the summaries (the module doc)."""
    resumed, afresh = decode_lines(scans, format_ref, outcome)
    said = []
    if outcome.other_captures:
        said.append(
            f"the snapshot holds facts of {outcome.other_captures} other "
            f"scans: give the decode those scans, their declared values and "
            f"their --sawtooth files as before (this tool cannot name them)")
    return (*said,
            "to continue a decode that did not finish, from the snapshot "
            "with these files (a finished decode resumes finished and "
            "places no window), run decode with:", resumed,
            "to decode afresh under these files, every window placed anew, "
            "run decode with:", afresh)
