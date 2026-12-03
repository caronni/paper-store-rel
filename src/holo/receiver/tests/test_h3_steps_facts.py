"""The store side of STEP-TERMS-PLAN F1: the profile fact, its fold, its snapshot family, the
profiles compared by value, the file's regions held to the survey's in both fold orders, the
windows the survey's fold mints with a profile and without one, a snapshot written before the
profile existed resuming and one written by a tree with the profile's earlier columns refused by
name, a placement written before the slices reading back with both empty (their default), and
place's prepare handing the payload on.

The receiver runs no `steps` row (SAWTOOTH-SPLIT-2026-11-26): a capture's profile comes from a
`--sawtooth` file folded at the start of a run, it mints nothing, and the survey's fold mints the
windows as it did before F1.  The mint is held against a frozen copy of the loop of that time
(7353bf87..ce0ae405, `_h3_facts.frozen_survey_fold`).  The detector's conventions, the declared
pitch, the conversion of its profile and the axis sign rule left with the detector on 2026-11-26
(`holo/sawtooth/tests/test_convert.py`); the injection instrument with them, its lists now
`sawtooth --list` (`holo/sawtooth/tests/test_lists.py`).  Three proofs on the git-ignored page-7
material that ran only in the branch's worktree are dated records since 2026-11-24
(measure/e049_placement_control/RECORD-2026-11-24-control-plan.md and
RECORD-2026-11-24-page-7-lists.md).
"""
from __future__ import annotations

import copy
import dataclasses
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import data, engine, snapshot, store_folds_steps
from holo.receiver.plugins import intake, place, place_pass, place_sched
from holo.receiver.tests import _h3_facts

#: The control's format (measure/e049_placement_control/README.md): k = 2, 1/300 in a cell.
CONTROL_FORMAT = "1i300-cmy8-r0775x0850x0700-p120-v1@52x36"
CAPTURE = "5eed" * 16


# ------------------------------------------------------------------------- builders

def _engine(run_dir: Path, format_ref: str = CONTROL_FORMAT) -> engine._Engine:
    """An engine on the control's format whose run directory is `run_dir` (a test's tmp_path;
    nothing is written there until a run starts)."""
    request = data.DecodeRequest(
        scans=(Path("scan.tiff"),), dpis=(2400.0,), format_ref=format_ref,
        max_pages=7, workers=1, complete=False, no_close=False,
        diag_port=None, run_dir=run_dir)
    return engine._Engine(request, [])


def _capture(instance: engine._Engine, capture_id: str = CAPTURE,
             shape: tuple[int, int] = (6400, 4800)) -> data.Capture:
    return data.Capture(
        capture_id=capture_id, path=Path("scan.tiff"), dpi=2400.0,
        shape_px=shape, channels=3, platen_backing=0.9,
        levels=intake.build_levels(2400.0, instance.row.pitch_in, shape),
        plane_dir=Path("planes"))


def _survey(capture_id: str = CAPTURE) -> data.CaptureSurvey:
    """Three regions: one with holes, one whose support is empty (its frame is None and it
    mints nothing), one small and irregular."""
    rng = np.random.default_rng(20261121)
    holes = np.ones((75, 50), bool)
    holes[20:45, 10:30] = False
    holes[:, -3:] = False
    regions = (
        data.Region(capture_id, 0, (96, 128), 64, holes, (4800, 3200), 1500.0, 1.0),
        data.Region(capture_id, 1, (5000, 64), 32, np.zeros((10, 10), bool), (320, 320),
                    1.0, 1.0),
        data.Region(capture_id, 2, (5000, 3300), 32, rng.random((40, 40)) > 0.3,
                    (1280, 1280), 150.0, 1.0))
    return data.CaptureSurvey(capture_id=capture_id, regions=regions,
                              pitch_class=Fraction(1, 300), pitch_px=8.0)


def _axis(lines=(), joints=()) -> data.StepAxis:
    """An axis by centre: lines as (polyline, region), one-dot losses; joints as (position,
    size)."""
    return _h3_facts.step_axis(
        polylines=[points for points, _region in lines],
        region=[region for _points, region in lines], dots=[1] * len(lines),
        sign=[1] * len(lines), joint_position_px=[j[0] for j in joints],
        joint_size_px=[j[1] for j in joints])


def _steps(rows=(), cols=(), capture_id: str = CAPTURE, regions=None) -> data.CaptureSteps:
    """A k = 2 profile over `regions` (the three of `_survey`'s by default), its cell sizes by
    the format's formula on the survey's 8 px where lines stand."""
    return _h3_facts.steps_fact(
        capture_id, 2, _survey(capture_id).regions if regions is None else regions,
        _axis(*rows), _axis(*cols), device_px=(8.0, 8.0))


def _same(left: object, right: object) -> bool:
    if type(left) is not type(right):
        return False
    if isinstance(left, np.ndarray):
        return (left.dtype == right.dtype and left.shape == right.shape
                and np.array_equal(left, right, equal_nan=left.dtype.kind == "f"))
    if dataclasses.is_dataclass(left):
        return all(_same(getattr(left, f.name), getattr(right, f.name))
                   for f in dataclasses.fields(left))
    if isinstance(left, tuple):
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    return left == right


# ---------------------------------------------------------------- the fact and its family
# 2026-11-26 (SAWTOOTH-SPLIT step 4): the family's columns are the trimmed fact's, what a file
# carries: per axis the polylines, region, dots, sign and the joints' position and size; per
# capture k, the regions (index int16, corner and extent int64) and their cell sizes (float64,
# NaN for none).  The capture's and the axes' `measured` and `reason`, the lines' kind,
# confidence and step, and the joints' sign and kind left; a snapshot that carries them is
# refused by name (`test_a_snapshot_with_the_profile_s_earlier_columns_is_refused_by_name`).

@pytest.mark.parametrize("fact", [
    _h3_facts.capture_steps(),
    _steps(),
    _steps(regions=())],
    ids=["lines-and-joints", "explicit-empty", "no-region"])
def test_the_profile_round_trips_through_the_snapshot_at_its_widths(tmp_path, fact):
    path = tmp_path / snapshot.NAME
    snapshot.write(path, (fact,))
    (back,) = snapshot.read(path)
    assert _same(back, fact)
    assert (back.region_index.dtype, back.region_origin_yx.dtype, back.region_extent_px.dtype,
            back.cell_px.dtype) == (np.int16, np.int64, np.int64, np.float64)
    assert back.region_origin_yx.shape == back.region_extent_px.shape == back.cell_px.shape == (
        back.region_index.size, 2)
    for axis in (back.rows, back.cols):
        assert all(points.dtype == np.float32 for points in axis.polylines)
        assert (axis.region.dtype, axis.dots.dtype, axis.sign.dtype) == (
            np.int16, np.int8, np.int8)
        assert axis.joint_position_px.dtype == axis.joint_size_px.dtype == np.float32


#: The profile's columns as a tree of 2026-11-24 to 26 wrote them (STEP-TERMS-PLAN F1's fact):
#: `CaptureSteps` with a capture-level `measured` and `reason` and no regions, its `StepAxis`
#: with the detector's columns.  A test-local copy under the snapshot's class names, so that
#: `snapshot.write` spells it as such a tree did.
@dataclasses.dataclass(frozen=True)
class StepAxis:
    measured: bool
    reason: str
    polylines: tuple
    region: np.ndarray
    dots: np.ndarray
    sign: np.ndarray
    kind: np.ndarray
    confidence: np.ndarray
    step_px: np.ndarray
    joint_position_px: np.ndarray
    joint_size_px: np.ndarray
    joint_sign: np.ndarray
    joint_kind: np.ndarray


@dataclasses.dataclass(frozen=True)
class CaptureSteps:
    capture_id: str
    measured: bool
    reason: str
    k: int
    rows: StepAxis
    cols: StepAxis


def test_a_snapshot_with_the_profile_s_earlier_columns_is_refused_by_name(tmp_path):
    """A snapshot whose `CaptureSteps` carries the columns of the tree that wrote it before the
    fact was trimmed (SAWTOOTH-SPLIT-2026-11-26 section 5) does not load: the read refuses it
    naming the snapshot and the family, saying an earlier tree wrote it and what to do, before
    any of its values is read, never a bare KeyError, TypeError or shape error, and never a fact
    read wrong."""
    empty = np.zeros(0)
    axis = StepAxis(True, "", (np.zeros((2, 2), np.float32),), np.zeros(1, np.int16),
                    np.ones(1, np.int8), np.ones(1, np.int8), np.zeros(1, np.int8),
                    np.full(1, np.nan, np.float32), np.full(1, np.nan, np.float32),
                    empty.astype(np.float32), empty.astype(np.float32),
                    empty.astype(np.int8), empty.astype(np.int8))
    path = tmp_path / snapshot.NAME
    snapshot.write(path, (CaptureSteps(CAPTURE, True, "", 2, axis, axis),
                          _h3_facts.survey()))
    with pytest.raises(ValueError, match=rf"snapshot {re.escape(str(path))}: its CaptureSteps "
                                         r"carries \['measured', 'reason'\].*lacks \['cell_px', "
                                         r"'region_extent_px', 'region_index', "
                                         r"'region_origin_yx'\]: it was written by an earlier "
                                         r"tree and does not load; decode afresh, or resume it "
                                         r"with the tree that wrote it"):
        snapshot.read(path)


def test_collect_writes_the_profile_first_and_a_replay_holds_it(tmp_path):
    live = _h3_facts.new_engine()
    live._ingest(_h3_facts.capture())
    live._ingest(_h3_facts.capture_steps())
    live._ingest(_h3_facts.survey())
    facts = snapshot.collect(live)
    kinds = [type(fact).__name__ for fact in facts]
    assert kinds[:2] == ["CaptureSteps", "CaptureSurvey"]
    assert kinds.index("CaptureSurvey") < kinds.index("Window")
    path = tmp_path / snapshot.NAME
    snapshot.write(path, facts)
    replayed = _h3_facts.new_engine()
    replayed._ingest(_h3_facts.capture())
    for fact in snapshot.read(path):
        replayed._ingest(fact)
    assert _same(replayed.capture_steps(_h3_facts.CAPTURE_ID),
                 live.capture_steps(_h3_facts.CAPTURE_ID))
    assert replayed.windows() == live.windows()


def test_an_explicit_empty_profile_is_a_value_not_an_absence():
    instance = _h3_facts.new_engine()
    instance._ingest(_h3_facts.capture())
    assert instance.capture_steps(_h3_facts.CAPTURE_ID) is None
    instance._ingest(_steps(capture_id=_h3_facts.CAPTURE_ID,
                            regions=_h3_facts.survey().regions))
    held = instance.capture_steps(_h3_facts.CAPTURE_ID)
    assert held is not None and not held.rows.polylines and held.region_index.tolist() == [0]


@pytest.mark.parametrize("second", ["identical", "different"])
def test_a_second_profile_of_one_capture_is_an_integrity_error(second):
    """A different second profile is refused; an identical one (a copy, equal by value) is
    accepted and changes nothing, the windows included
    (`test_profiles_equal_reads_every_field_of_the_fact_by_value` below pins the value
    comparison)."""
    instance = _h3_facts.new_engine()
    instance._ingest(_h3_facts.capture())
    instance._ingest(_h3_facts.survey())
    first = _h3_facts.capture_steps()
    instance._ingest(first)
    windows = instance.windows()
    assert windows, "the survey's fold minted the windows"
    if second == "identical":
        assert instance._fold(copy.deepcopy(first)) == (False, (), "other")
    else:
        with pytest.raises(data.IntegrityError, match=f"second CaptureSteps for capture "
                                                      f"{_h3_facts.CAPTURE_ID} differs"):
            instance._fold(dataclasses.replace(first, cell_px=first.cell_px + 0.25))
    assert instance.capture_steps(_h3_facts.CAPTURE_ID) is first
    assert instance.windows() == windows


# ------------------------------------------------------------------------------ the mint

def test_the_mint_mints_today_s_windows_in_today_s_order(tmp_path):
    today = _engine(tmp_path / "today")
    today._ingest(_capture(today))
    _h3_facts.frozen_survey_fold(today, _survey())
    now = _engine(tmp_path / "now")
    now._ingest(_capture(now))
    now._ingest(_survey())
    assert _h3_facts.minted(now) == _h3_facts.minted(today)
    windows = _h3_facts.minted(now)[0]
    assert {window.level_index for window in windows} == {0, 1, 2}
    assert {window.region_index for window in windows} == {0, 2}
    assert len(windows) > 30                      # 39: twelve and one at each level
    assert set(now._bookmarks) == set(today._bookmarks)
    assert all(now._bookmarks[key].reads == today._bookmarks[key].reads
               for key in today._bookmarks)


def _fresh(run_dir: Path) -> engine._Engine:
    """A bench with its capture (no plane declared: no fold reads one)."""
    instance = _engine(run_dir)
    instance._ingest(_capture(instance))
    return instance


def _reference(run_dir: Path) -> tuple:
    """What the survey's fold mints with no profile: today's plan."""
    instance = _fresh(run_dir)
    instance._ingest(_survey())
    return _h3_facts.minted(instance)


@pytest.mark.parametrize("order", ["profile-first", "survey-first"])
def test_the_survey_s_fold_mints_the_same_windows_with_a_profile_or_without(tmp_path, order):
    """The windows are the survey's fold's whatever stands of the profile: folded first (a run
    folds a `--sawtooth` file's before any survey, a snapshot writes it first), the profile
    mints nothing and the survey's fold mints the reference plan; folded after the survey, the
    profile's fold changes no window, ordinal, total, frame or seat."""
    reference = _reference(tmp_path / "reference")
    instance = _fresh(tmp_path / order)
    if order == "profile-first":
        instance._ingest(_steps())
        assert instance.windows() == ()
        instance._ingest(_survey())
    else:
        instance._ingest(_survey())
        assert _h3_facts.minted(instance) == reference
        instance._ingest(_steps())
    assert _h3_facts.minted(instance) == reference
    assert instance.capture_steps(CAPTURE) is not None


def test_a_snapshot_written_before_the_profile_resumes_as_a_decode_runs(tmp_path, monkeypatch):
    """A snapshot with windows and no `CaptureSteps`, as every run wrote it before 2026-11-21,
    resumes through `_start` as a decode does, the capture's native planes declared by the
    intake: every window folds, the capture holds no profile, and every window's `place` row is
    born and seated as in the run that wrote it."""
    live = _fresh(tmp_path / "live")
    live._ingest(_survey())
    path = tmp_path / snapshot.NAME
    snapshot.write(path, snapshot.collect(live))
    assert not any(isinstance(fact, data.CaptureSteps) for fact in snapshot.read(path))
    instance = engine._Engine(dataclasses.replace(
        _engine(tmp_path / "resumed")._request, resume=path), [])
    _h3_facts.start_as_decode(instance, _capture(instance), intake.PLANES_RGB, monkeypatch)
    assert instance.rasters(CAPTURE) and instance.capture_steps(CAPTURE) is None
    assert instance.windows() == live.windows()
    assert all(instance._bookmarks[("place", wid)].seat_seq >= 0 for wid in instance.windows())
    assert _h3_facts.seated_windows(instance) == _h3_facts.seated_windows(live)


# --------------------------------------------------------------------- the placement slices
# The slices' default, the one spelling of empty, is held by the old placement read back below
# and by `test_h3_place_terms_identity`'s `word` route (2026-11-27: its own test went as
# redundant).

#: `data.Placement` as 8efe4c74 (before phase 1) holds it, its fields in its order and no slice:
#: a test-local copy under the snapshot's class name, so that `snapshot.write` spells it as that
#: tree did.
@dataclasses.dataclass(frozen=True)
class Placement:
    window_id: tuple
    capture_id: str
    level_index: int
    region_index: int
    patch_ordinal: int
    page: int
    rot_k: int
    page_origin_yx: tuple
    native_affine: tuple
    pitch_px: float
    route: str
    local_cells_yx: np.ndarray
    quality: float = 0.0
    refine_basis: tuple = ()
    stood_affines: tuple = ()


def test_a_placement_written_before_the_slices_reads_back_with_both_empty(tmp_path):
    """A snapshot's `Placement` from before phase 1 (no `print_steps`, no `scan_joints`) loads:
    both slices come back as the one spelling of empty and every other field as written, so
    the slices' defaults are what lets every older snapshot resume."""
    held = {field.name for field in dataclasses.fields(Placement)}
    assert {field.name for field in dataclasses.fields(data.Placement)} - held == {
        "print_steps", "scan_joints"}
    now = dataclasses.replace(_h3_facts.placement(), quality=0.25,
                              refine_basis=((0, 0, 0, "s0"),),
                              stood_affines=((4.0, 0.0, 1.0, 0.0, 4.0, 2.0),))
    old = Placement(**{name: getattr(now, name) for name in held})
    path = tmp_path / snapshot.NAME
    snapshot.write(path, (old,))
    (back,) = snapshot.read(path)
    assert isinstance(back, data.Placement)
    assert back.print_steps == () and back.scan_joints == ()
    assert all(_same(getattr(back, name), getattr(now, name)) for name in held)


# ------------------------------------------------------------------------ place's prepare

def test_place_s_prepare_hands_the_window_pass_its_capture_s_payload(monkeypatch):
    """A window whose capture's profile stands gets, at place's prepare, the payload
    `place_sched.steps_payload` reads from the store (not None: the profile's row line at
    y = 1024 crosses the window), and its job hands that payload to the window pass."""
    bench = _h3_facts.declare_planes(_h3_facts.new_engine())
    bench._ingest(_h3_facts.capture())
    bench._ingest(_h3_facts.survey())
    bench._ingest(_h3_facts.capture_steps())
    (wid,) = bench.windows()
    expected = place_sched.steps_payload(bench, bench.frame(wid[:3]), bench.window(wid))
    handed = []

    class Handed(Exception):
        pass

    def run_window_pass(window_pass):
        handed.append(window_pass)
        raise Handed
    monkeypatch.setattr(data.PlaneRaster, "open", lambda raster: np.zeros((8, 8), np.float32))
    monkeypatch.setattr(place_pass, "run_window_pass", run_window_pass)
    job = place_sched.prepare_place(bench, wid, place.STAGE_WORD_CENTRE)
    with pytest.raises(Handed):
        job()
    (window_pass,) = handed
    assert expected is not None and window_pass.steps is not None
    assert _same(window_pass.steps, expected)
    line = bench.capture_steps(_h3_facts.CAPTURE_ID).rows.polylines[1]
    assert line[:, 1].min() <= 1024.0 <= line[:, 1].max()
    assert any(np.array_equal(points, line) for points in window_pass.steps.lines.rows.polylines)


# --------------------------------------------------------------------- profiles by value
# From test_h3_steps_row on 2026-11-26 (SAWTOOTH-SPLIT step 2b), with the fold it holds.

def test_profiles_equal_reads_every_field_of_the_fact_by_value():
    fields = {field.name for field in dataclasses.fields(data.StepAxis)}
    assert fields == set(store_folds_steps._AXIS_ARRAYS) | {"polylines"}
    assert {field.name for field in dataclasses.fields(data.CaptureSteps)} == set(
        store_folds_steps._REGION_ARRAYS) | {"capture_id", "k", "rows", "cols"}
    first = _h3_facts.capture_steps()
    assert store_folds_steps.profiles_equal(first, dataclasses.replace(first))
    nan = dataclasses.replace(first, cell_px=np.full(first.cell_px.shape, np.nan))
    assert store_folds_steps.profiles_equal(nan, dataclasses.replace(nan)), "NaN equals NaN"
    moved = tuple(points + np.float32(0.5) for points in first.cols.polylines)
    for other in (dataclasses.replace(first, k=2),
                  dataclasses.replace(first, cols=dataclasses.replace(
                      first.cols, polylines=moved)),
                  dataclasses.replace(first, rows=dataclasses.replace(
                      first.rows, dots=first.rows.dots.astype(np.int16))),
                  dataclasses.replace(first, cols=dataclasses.replace(
                      first.cols, joint_size_px=-first.cols.joint_size_px)),
                  dataclasses.replace(first, region_origin_yx=first.region_origin_yx + 1),
                  nan):
        assert not store_folds_steps.profiles_equal(first, other)


# ------------------------------------------------------- the file's regions are the survey's

def _region_changes() -> dict:
    """The survey's regions as a file would misname them: one moved by a px, one extent a px
    short, one region missing, one region the survey does not hold."""
    regions = _survey().regions
    stray = dataclasses.replace(regions[2], region_index=3)
    return {
        "moved": (dataclasses.replace(regions[0], origin_yx=(97, 128)),) + regions[1:],
        "shorter": regions[:2] + (dataclasses.replace(regions[2], extent_px=(1280, 1279)),),
        "missing": regions[:2],
        "extra": regions + (stray,)}


@pytest.mark.parametrize("change", sorted(_region_changes()))
@pytest.mark.parametrize("order", ["profile-first", "survey-first"])
def test_a_file_whose_regions_are_not_the_survey_s_is_refused_in_either_order(tmp_path, order,
                                                                            change):
    """SAWTOOTH-SPLIT-2026-11-26 section 5, the contract's last paragraph: the fact's regions
    are its capture's survey's, index, corner and extent compared exactly; whichever of the two
    folds second refuses a moved, a shortened, a missing or an extra region with the integrity
    error naming the capture, the file's region and the survey's, and changes nothing.  That
    the survey's own regions fold in either order is
    `test_the_survey_s_fold_mints_the_same_windows_with_a_profile_or_without`'s."""
    wrong = _steps(regions=_region_changes()[change])
    named = rf"capture {CAPTURE}: the sawtooth file's region \d \(.*\) is not the survey's"
    instance = _fresh(tmp_path)
    first, second = (wrong, _survey()) if order == "profile-first" else (_survey(), wrong)
    instance._ingest(first)
    with pytest.raises(data.IntegrityError, match=named):
        instance._fold(second)
    assert (instance.survey(CAPTURE) is None) == (order == "profile-first")
    assert (instance.capture_steps(CAPTURE) is None) == (order == "survey-first")


def test_the_regions_message_names_the_file_s_region_the_survey_s_and_the_remedy():
    survey = _survey()
    moved = (dataclasses.replace(survey.regions[0], origin_yx=(97, 128)),) + survey.regions[1:]
    with pytest.raises(data.IntegrityError, match=re.escape(
            f"capture {CAPTURE}: the sawtooth file's region 0 (origin [97, 128], extent "
            f"[4800, 3200]) is not the survey's (origin [96, 128], extent [4800, 3200])")):
        store_folds_steps.steps_regions_agree(_steps(regions=moved), survey)
    with pytest.raises(data.IntegrityError, match=re.escape(
            "region 2 (none) is not the survey's (origin [5000, 3300], extent [1280, 1280])")):
        store_folds_steps.steps_regions_agree(_steps(regions=survey.regions[:2]), survey)
    with pytest.raises(data.IntegrityError, match=re.escape(
            "; measure the scan again with the decode's declared values (sawtooth SCAN --dpi N "
            "--format REF)")):
        store_folds_steps.steps_regions_agree(_steps(regions=moved), survey)
    store_folds_steps.steps_regions_agree(_steps(), survey)
    store_folds_steps.steps_regions_agree(None, survey)
    store_folds_steps.steps_regions_agree(_steps(), None)
