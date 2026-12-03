"""The stepped stimuli, shared by the receiver's test modules and the sawtooth tool's
(`holo/sawtooth/tests`, which import it in package form; split out of `test_h3_steps_row` on
2026-11-24 so that no test module imports another's fixtures).

Plain functions, never fixtures: pytest registers a fixture imported by name as the importing
module's own and builds it again there, so each module that needs one of these wraps it in a
fixture of its own.  What is here:

* `steps_group(base, fallback_root, excerpt)`: a base's stepped group of `_h3_sims_steps`, or its
  excerpt group, through `_h3_fixture_build._materialise`, content-keyed and verified against its
  frozen artefacts, built once per cache across modules, workers and runs under the entry's fcntl
  lock (since 2026-11-24; the cmy groups' way, `conftest`);
* `survey_regions(capture, run_dir)`: a sim capture's survey regions without a decode, as an
  instrument takes them (`measure/steps_sheets/dryrun.py`);
* `truth_file(capture, regions, path)`: a stepped page's planted truth list as a `--sawtooth` file
  (moved here from `test_h3_e2e_sims` on 2026-11-27, where the sawtooth tool's tests imported it
  from a test module);
* `content_named_truth_file(capture, work_root)` and `truth_file_decode(capture, path,
  decode_root)`: that file at a path named by its sha256 under the render cache, and the one decode
  of a page from it at one worker without kept engine, so the receiver's stepped K case and the
  sawtooth tool's decode under the truth file (`holo/sawtooth/tests/_seen_e2e_support.py`,
  `decode_of`; two trees, two decode roots) read one decode cache entry (the
  decode key hashes the argv, the file's path with it; since 2026-11-27, when each paid its own
  uncached decode).

The detector's synthetic profiles and its planted gate raster left with the detector on
2026-11-26 (`holo/sawtooth/tests/_detect_support.py`).

The rendered K builders (`k_sim`, `k_decoded`, `k_stepped`, `decode_store`, `run`) left on
2026-11-24 with the row's rendered-page tests (the suite plan, section 8: no rendered page through
the row in any lane; the detector's slow lane reads excerpts).

Importing this module builds nothing.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from pathlib import Path

import pytest

from holo.receiver import data
from holo.receiver.format import identity
from holo.receiver.lib import sawtooth_file
from holo.receiver.plugins import intake, survey
from holo.receiver.tests import _h3_facts, _h3_fixture_build, _h3_sims, _h3_sims_steps

#: The directory under the render cache root (`_h3_fixture_build._cache_root`) that holds the
#: stepped pages' truth files, each named by its content's sha256.
TRUTH_FILES_DIR: str = "steps-truth-files"


def steps_group(base: str, fallback_root: Path, excerpt: bool = False) -> Path:
    """`base`'s stepped group, as `make_steps` writes it, from the render cache: built and held to
    `expected_steps(base)` the first time, read back after (`fallback_root` when the cache is
    switched off, `HOLO3_FIXTURE_CACHE` set empty).  `excerpt`: the base's excerpt group
    (`_h3_sims_steps`, THE EXCERPTS), cached and held apart."""
    with _h3_fixture_build._WORK_LOCK:
        return _h3_fixture_build._materialise(
            _h3_sims_steps.group_dirname(base, excerpt),
            lambda outdir: _h3_sims_steps.make_steps(base, outdir, excerpt=excerpt),
            _h3_sims_steps.expected_steps(base, excerpt), fallback_root)


def skip_without_producers() -> None:
    reason = _h3_sims.producer_unavailable_reason()
    if reason is not None:
        pytest.skip(reason)


def survey_regions(capture: _h3_sims.SimCapture, run_dir: Path) -> tuple[data.Region, ...]:
    """The survey's regions of `capture` with no decode: the scan opened by the decode's own
    intake (`intake.ingest_capture` at the capture's declared dpi and format, its planes under
    `run_dir`) and surveyed by the survey job's own call (`survey.survey_capture`), so they are
    the regions a decode of the same scan surveys."""
    row = identity.resolve_format_ref(capture.format_ref)
    scan, rasters, _events = intake.ingest_capture(capture.tiff, float(capture.dpi),
                                                   row.pitch_in, row.family, run_dir)
    found, _survey_events = survey.survey_capture(scan, rasters, row.pitch_in)
    return tuple(found.regions)


def truth_file(capture: _h3_sims.SimCapture, regions: tuple[data.Region, ...],
               path: Path) -> None:
    """The stepped page's truth list as a `--sawtooth` file at `path`: its lines (native px by
    centre already) on region 0 and its joints, with the capture's identity, the declared values
    and the survey's regions, and per region and axis the device size the render was made at (the
    list's `pitch`) and, where lines stand, the cell size by the format's formula on it
    (`sawtooth_file.mean_cell_px`, through `_h3_facts.sawtooth_file_of`)."""
    import tifffile

    truth = _h3_sims_steps.load_lines(capture.tiff.parent, capture.name)
    image = tifffile.imread(capture.tiff)
    k = int(truth["k_dots"])
    lines = {axis: [(line["points"], 0, line["dots"], line["sign"])
                    for line in truth[axis]["lines"]] for axis in sawtooth_file.AXES}
    joints = {"rows": [(j["y_px"], j["loss_px"]) for j in truth["row_joints"]["lines"]],
              "cols": [(j["x_px"], j["loss_px"]) for j in truth["joints"]["lines"]]}
    device = {(region.region_index, axis): float(truth["pitch"][axis]["cell_px"])
              for region in regions for axis in sawtooth_file.AXES}
    sawtooth_file.write(_h3_facts.sawtooth_file_of(
        sawtooth_file.CaptureEntry(
            sha256=capture.tiff_sha256,
            shape_px=(int(image.shape[0]), int(image.shape[1])),
            channels=1 if image.ndim == 2 else int(image.shape[2]),
            name=capture.tiff.name),
        sawtooth_file.Declared(
            dpi=float(capture.dpi), dpi_forced=False,
            format_ref=capture.format_ref, cell_dots=k,
            cell_px=float(truth["pitch"]["rows"]["cell_px"])),
        regions, lines, joints, device_px=device, verdict="truth list",
        notes={"source": "the fixture's truth list"}), path)


def content_named_truth_file(capture: _h3_sims.SimCapture, work_root: Path) -> Path:
    """`capture`'s truth file (`truth_file`, on `survey_regions` under `work_root`) at
    `<render cache>/TRUTH_FILES_DIR/<page>-<sha256>.sawtooth.json`, its name its content's sha256,
    so that two trees and two runs that build the same file name one path and a decode from it
    one cache key (the key hashes the argv); a file of other content names another path.  Placed
    by an atomic replace, so a sibling worker never reads half a file.  With the render cache off
    (`HOLO3_FIXTURE_CACHE` set empty) the file is named so under `work_root`, where no decode is
    cached anyway."""
    regions = survey_regions(capture, work_root / "survey")
    staging = work_root / f"{capture.name}.sawtooth.json"
    truth_file(capture, regions, staging)
    sha256 = hashlib.sha256(staging.read_bytes()).hexdigest()
    cache_root = _h3_fixture_build._cache_root()
    directory = work_root if cache_root is None else cache_root / TRUTH_FILES_DIR
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{capture.name}-{sha256}.sawtooth.json"
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        placing = directory / f".{path.name}.{os.getpid()}"
        shutil.copyfile(staging, placing)
        os.replace(placing, path)
    return path


def truth_file_decode(capture: _h3_sims.SimCapture, path: Path,
                      decode_root: Path) -> _h3_fixture_build.DecodeRecord:
    """`capture` decoded at one worker with `--sawtooth path`, through the decode cache: one label
    a page (`<page>-truth-w1`; the label registry is keyed by decode root, and each tree has its
    own), no kept engine, so every caller that passes the same content-named file
    (`content_named_truth_file`) reads one cache entry; the record's `run_dir` is then the entry's
    published run folder, its flat files (`facts.npz` among them) and nothing else."""
    return _h3_fixture_build._decode_once(
        f"{capture.name}-truth-w1", capture, decode_root, workers=1,
        extra_argv=("--sawtooth", str(path)))
