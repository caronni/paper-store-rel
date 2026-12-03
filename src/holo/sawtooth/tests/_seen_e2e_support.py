"""The sawtooth command with a snapshot end to end on the simulated stepped pages
(`test_seen_e2e`, the K page, and `test_seen_pages`, the P and colour pages): the command run on
a capture, its next step's argument lines, files named by their content in the render cache so a
decode from them is cached, and a written file scored against the simulation's own planted list
THROUGH CELL INDICES.  Plain functions; importing this module builds nothing.

THE TRUE GRID (`true_ends`).  The simulation's clean lattice of the turned (and tilted) page,
cell edges (`page_affine_cells_to_px` of its list), carries each cell's printed dots
(`_h3_sims_steps_lists.dot_counts` over the planted lines) and then the scanner's joints laid on
the capture (`joint_index` across, `_through` along, as the list's own tilted lines are made):
so at any position across, every cell index of a page axis has its true END in the capture, and
a written line is the index whose END is nearest it.

THE SCORE (`score`).  Per page axis, on the indices the file's notes call sighted: the planted
lines (index, dots, sign) and the written ones; MISSING a planted line not written, WRONG a
written line no planted line is, AS LINE a written line where a planted joint cuts that cell
with whole dots (a joint told by its form on a page lying square to the scanner, the brief's
3.3, where the line maps cells as the joint does: its dots, sign and the cell the joint cuts
where the line's bands read it, `cut_cells`, the truth's record of it saying so).  Per scan axis,
on its sighted stretches: a planted joint written as such a line, else FOUND by a written joint
within `JOINT_TOLERANCE_CELLS`, else MISSED; a written joint matching none is FALSE.  What stands on blind indices and positions
is counted, not judged."""
from __future__ import annotations

import contextlib
import hashlib
import io
import os
import shlex
import shutil
import time
from pathlib import Path

import numpy as np

from holo.receiver.format import identity
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.tests import _h3_fixture_build, _h3_sims, _h3_steps_support
from holo.receiver.tests import _h3_sims_steps_lists as lists
from holo.sawtooth import __main__ as command
from holo.sawtooth import convert

#: The render cache's folder of the files the command writes, each named by its content.
FILES_DIR: str = "sawtooth-seen-files"
#: A written joint stands within this many cells of the planted seam: the call places a joint
#: at the middle of its deficit, the cut cell's centre.
JOINT_TOLERANCE_CELLS: float = 1.0
#: The command's tile pool in these runs (the file is the same for every count).
WORKERS: int = 4


def run_command(capture: _h3_sims.SimCapture, out: Path, facts_path: Path | None = None
                ) -> tuple[sawtooth_file.SawtoothFile, list[str], float]:
    """The command on `capture` (with the decode's snapshot `facts_path`, or without): the file
    it wrote, its stdout and its wall time."""
    argv = [str(capture.tiff), "--dpi", str(int(capture.dpi)), "--format", capture.format_ref,
            "--out", str(out), "--workers", str(WORKERS)]
    if facts_path is not None:
        argv += ["--facts", str(facts_path)]
    stdout, stderr = io.StringIO(), io.StringIO()
    started = time.perf_counter()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = command.main(argv)
    wall = time.perf_counter() - started
    assert code == 0, stderr.getvalue()
    path = Path(out) / f"{capture.tiff.stem}{command.SUFFIX}"
    return sawtooth_file.read(path), stdout.getvalue().splitlines(), wall


def content_named(path: Path, capture: _h3_sims.SimCapture, kind: str) -> Path:
    """`path` copied to `<render cache>/FILES_DIR/<page>-<kind>-<sha256>.sawtooth.json`, so that a
    decode from it is one cache entry for one content; under the file's own folder where the
    cache is off.  Placed by an atomic replace."""
    sha256 = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    root = _h3_fixture_build._cache_root()
    directory = Path(path).parent if root is None else root / FILES_DIR
    directory.mkdir(parents=True, exist_ok=True)
    named = directory / f"{capture.name}-{kind}-{sha256}.sawtooth.json"
    if not named.is_file() or hashlib.sha256(named.read_bytes()).hexdigest() != sha256:
        placing = directory / f".{named.name}.{os.getpid()}"
        shutil.copyfile(path, placing)
        os.replace(placing, named)
    return named


def next_lines(stdout: list[str]) -> tuple[list[str], list[str]]:
    """The command's two argument lines (`seen.next_step`, its last four lines, each after its
    sentence): to continue from the snapshot, and to decode afresh."""
    said_resume, resumed, said_afresh, afresh = stdout[-4:]
    assert said_resume.startswith("to continue a decode that did not finish"), said_resume
    assert said_afresh.startswith("to decode afresh under these files"), said_afresh
    return shlex.split(resumed), shlex.split(afresh)


def decode_argv(args: list[str]) -> tuple[str, ...]:
    """One argument line past its scans, their declared values and the format and without its
    `--out`, as the harness's decode takes them (it names its own payload path)."""
    first = args.index("--sawtooth")
    at = args.index("--out")
    return tuple(args[first:at] + args[at + 2:])


# --------------------------------------------------------------------- the true grid
def _joints(listed: dict, scan_axis: int) -> tuple[lists.Joint, ...]:
    key = "rows" if scan_axis == 0 else "cols"
    return tuple(lists.Joint(int(at), int(size))
                 for at, size in listed["truth"]["scan_joints"][key])


def n_cells(capture: _h3_sims.SimCapture) -> tuple[int, int]:
    row = identity.resolve_format_ref(capture.format_ref)
    return int(row.tiles_yx[0]) * TILE_CELLS, int(row.tiles_yx[1]) * TILE_CELLS


def scan_axis_of(listed: dict, page_axis: int) -> int:
    affine = np.asarray(listed["page_affine_cells_to_px"], np.float64)
    return int(np.argmax(np.abs(affine[:, page_axis])))


def true_ends(listed: dict, cells: int, page_axis: int, cross_px: float,
              shape_hw: tuple[int, int], along_joints: bool = True) -> np.ndarray:
    """THE TRUE GRID (the module doc): the capture position of every cell's END on one page
    axis at `cross_px` across, NaN inside a doubled band; without `along_joints`, its position
    in the image the joints are laid on (the joints across still read)."""
    affine = np.asarray(listed["page_affine_cells_to_px"], np.float64)
    k = int(listed["k_dots"])
    planted = tuple(lists.DotLine(int(c), int(d), int(s))
                    for c, d, s in listed["truth"]["print_steps"][
                        "rows" if page_axis == 0 else "cols"])
    edges = lists._cumulative(lists.dot_counts(cells * k, planted, k))[
        np.arange(cells + 1) * k] / k
    scan = scan_axis_of(listed, page_axis)
    across, other = 1 - scan, 1 - page_axis
    cross_joints, laid = _joints(listed, across), _joints(listed, scan)
    source = float(cross_px)
    if cross_joints:
        length = int(shape_hw[across]) + sum(j.size_px for j in cross_joints)
        source = float(lists.joint_index(length, cross_joints)[int(round(cross_px))])
    place = (source - affine[across, page_axis] * edges - affine[across, 2]) / affine[
        across, other]
    along = affine[scan, page_axis] * edges + affine[scan, other] * place + affine[scan, 2]
    through = np.asarray([np.nan if (value := lists._through(float(a), laid)) is None
                          else value for a in along]) if laid and along_joints else along
    return np.fmax(through[:-1], through[1:])


def index_of(listed: dict, cells: int, page_axis: int, line: sawtooth_file.LineEntry,
             first: float, last: float, shape_hw: tuple[int, int]) -> int:
    """A written line's page cell index by the true grid, at the middle of its region."""
    middle = 0.5 * (first + last)
    along = float(convert.along_at(line.polyline, np.asarray([middle]))[0])
    ends = true_ends(listed, cells, page_axis, middle, shape_hw)
    return int(np.nanargmin(np.abs(ends - along)))


def _sighted(notes: dict, key: str, page_axis_name: str | None = None) -> list[list[float]]:
    truth = notes.get("truth")
    if truth is None:
        return []
    if key == "page":
        return [stretch for axis in truth["page_axes"] if axis["page"] == 0
                and axis["axis"] == page_axis_name for stretch in axis["sighted_stretches"]]
    return [stretch for axis in truth["scan_axes"] if axis["scan_axis"] == page_axis_name
            for stretch in axis["sighted_px"]]


def cut_cells(listed: dict, cells: int, page_axis: int, at_px: int, size_px: int,
              crosses: np.ndarray, shape_hw: tuple[int, int]) -> set[int]:
    """The cells of a page axis a planted joint cuts at the given positions across: the one
    holding the joint's first lost (or doubled) px of the image it is laid on, the first whose
    END there lies past it in scan order."""
    first = int(at_px) - abs(int(size_px))
    out = set()
    for cross in np.asarray(crosses, np.float64):
        ends = true_ends(listed, cells, page_axis, float(cross), shape_hw, along_joints=False)
        past = np.flatnonzero(np.isfinite(ends) & (ends > first))
        if past.size:
            out.add(int(past[np.argmin(ends[past])]))
    return out


def _square(file: sawtooth_file.SawtoothFile, region: int, axis: str, index: int) -> bool:
    """Whether the truth told the line it wrote there by its form."""
    return any(record["source"] == "truth" and record["region"] == region
               and record["axis"] == axis and record["index"] == index and record["square"]
               for record in file.notes.get("truth", {}).get("lines", ()))


def score(file: sawtooth_file.SawtoothFile, listed: dict,
          cells_yx: tuple[int, int]) -> dict:
    """THE SCORE (the module doc) of a written file against the planted list."""
    shape = tuple(int(v) for v in file.capture.shape_px)
    px_per_dot = float(listed["pitch"]["rows"]["w_px_per_dot"])
    cell_px = float(listed["pitch"]["rows"]["cell_px"])
    out: dict = {"lines": {}, "joints": {}}
    as_line: dict[int, dict[float, tuple]] = {0: {}, 1: {}}
    for page_axis, name in enumerate(sawtooth_file.AXES):
        scan = scan_axis_of(listed, page_axis)
        file_axis = sawtooth_file.AXES[scan]
        sighted = {i for lo, hi in _sighted(file.notes, "page", name)
                   for i in range(int(lo), int(hi) + 1)}
        planted = {(int(c), int(d), int(s))
                   for c, d, s in listed["truth"]["print_steps"][name]}
        written, wrong, blind_held = set(), set(), 0
        for region in file.regions:
            first, last = convert.cross_span(region, file_axis, shape)
            for line in getattr(region, file_axis).lines:
                at = index_of(listed, cells_yx[page_axis], page_axis, line, first, last, shape)
                key = (at, int(line.dots), int(line.sign))
                if at not in sighted:
                    blind_held += 1
                    continue
                written.add(key)
                if key in planted:
                    continue
                joint = next((
                    (_joint_position(listed, scan, at_px), size)
                    for at_px, size in listed["truth"]["scan_joints"][file_axis]
                    if (int(round(abs(size) / px_per_dot)), 1 if size > 0 else -1)
                    == key[1:] and at in cut_cells(listed, cells_yx[page_axis], page_axis,
                                                   at_px, size, line.polyline[:, 0], shape)
                    and _square(file, int(region.index), file_axis, at)), None)
                if joint is None:
                    wrong.add(key)
                else:
                    as_line[scan][joint[0]] = key
        on_sighted = {line for line in planted if line[0] in sighted}
        out["lines"][name] = {
            "planted": len(planted), "planted_on_sighted": len(on_sighted),
            "sighted": len(sighted), "cells": cells_yx[page_axis],
            "missing": sorted(on_sighted - written),
            "as_line": sorted(as_line[scan].values()), "wrong": sorted(wrong),
            "on_blind": blind_held}
    for scan, name in enumerate(sawtooth_file.AXES):
        stretches = _sighted(file.notes, "scan", name)
        planted = [(_joint_position(listed, scan, at), size)
                   for at, size in listed["truth"]["scan_joints"][name]]
        found = list(getattr(file, f"joints_{name}"))
        used: set[int] = set()
        held, lines, missed, blind = [], [], [], 0
        for position, size in planted:
            if position in as_line[scan]:
                lines.append((position, as_line[scan][position]))
                continue
            if not any(lo <= position <= hi for lo, hi in stretches):
                blind += 1
                continue
            near = [at for at, joint in enumerate(found) if at not in used
                    and abs(joint.position_px - position) <= JOINT_TOLERANCE_CELLS * cell_px]
            if near:
                best = min(near, key=lambda at: abs(found[at].position_px - position))
                used.add(best)
                held.append((position, round(found[best].position_px - position, 2), size,
                             round(found[best].size_px, 2)))
            else:
                missed.append((position, size))
        false = [(round(j.position_px, 2), round(j.size_px, 2)) for at, j in enumerate(found)
                 if at not in used and any(lo <= j.position_px <= hi for lo, hi in stretches)]
        out["joints"][name] = {"planted": len(planted), "found": held, "as_line": lines,
                               "missed": missed, "false": false, "on_blind": blind}
    return out


def _joint_position(listed: dict, scan: int, at_px: float) -> float:
    """A planted joint's position in the capture, as the list names it: the edge before the
    first capture px after its band."""
    key, rows = ("y", listed["row_joints"]["lines"]) if scan == 0 else (
        "x", listed["joints"]["lines"])
    for row in rows:
        if int(row[f"{key}_clean_px"]) == int(at_px):
            return float(row[f"{key}_px"])
    raise ValueError(f"no planted joint at {at_px} on scan axis {scan}")


def tally(file: sawtooth_file.SawtoothFile) -> dict:
    """From the file's notes: lines from the truth, kept, removed; joints likewise; the
    read-back's counts."""
    truth = file.notes.get("truth")
    if truth is None:
        return {"seen": False}
    lines = truth["lines"]
    joints = truth["joints"]
    return {"seen": True,
            "lines": {"truth": sum(r["source"] == "truth" for r in lines),
                      "kept": sum("kept" in r for r in lines),
                      "removed": sum("removed" in r for r in lines)},
            "joints": {"truth": sum(r["source"] == "truth" for r in joints),
                       "kept": sum("kept" in r for r in joints),
                       "removed": sum("removed" in r for r in joints)},
            "read_back": {key: truth["read_back"][key]
                          for key in ("agree", "differ", "refused")},
            "tile_planes": truth["counts"]["tile_planes_read"]}


# ------------------------------------------------------------------ the decodes
#: The three decodes each page is read from: under its truth file, under the command's own
#: blind file, and under no file.
SOURCES: tuple[str, ...] = ("truth", "blind", "none")


def decode_of(source: str, capture: _h3_sims.SimCapture, decode_root: Path,
              root: Path) -> tuple[_h3_fixture_build.DecodeRecord, float | None]:
    """The page decoded at one worker under `source` (`SOURCES`), through the decode cache (the
    truth file by `_h3_steps_support`, the blind file named by its content here), and the blind
    command's wall time where it ran."""
    if source == "truth":
        path = _h3_steps_support.content_named_truth_file(capture, root / "truth")
        return _h3_steps_support.truth_file_decode(capture, path, decode_root), None
    if source == "blind":
        _file, _stdout, wall = run_command(capture, root / "blind")
        named = content_named(root / "blind" / f"{capture.tiff.stem}{command.SUFFIX}",
                              capture, "blind")
        return _h3_fixture_build._decode_once(
            f"{capture.name}-blind-w1", capture, decode_root, workers=1,
            extra_argv=("--sawtooth", str(named))), wall
    return _h3_fixture_build._decode_once(f"{capture.name}-nofile-w1", capture, decode_root,
                                          workers=1), None


def afresh(capture: _h3_sims.SimCapture, source: str, written: Path,
           decode_root: Path) -> _h3_fixture_build.DecodeRecord:
    """The page decoded afresh at one worker under the file the command wrote from the
    `source` decode's snapshot, named by its content so the decode is cached."""
    named = content_named(written, capture, f"seen-{source}")
    return _h3_fixture_build._decode_once(
        f"{capture.name}-seen-{source}-afresh-w1", capture, decode_root, workers=1,
        extra_argv=("--sawtooth", str(named)))
