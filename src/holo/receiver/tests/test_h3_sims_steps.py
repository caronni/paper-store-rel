"""The stepped simulations (`_h3_sims_steps`, STEP-TERMS-PLAN section 8):
D and S laid where the plan says, the empty schedule the clean render to the
bit, and the line lists' positions on the lines the renders show; on a tilted
sheet, read along each listed line's own direction.

Fast lane: small random pages through the base renderers, and the K page
(0.3 s, 2026-11-24); the tilted families as pairwise covers of their
factors (base, turn, tilt), each value of each factor once with every other
factor's both.  The slow lane builds every group through the render cache
(`_h3_steps_support.steps_group`, which the other slow modules then read),
one id a base, and holds it to its frozen artefacts and to the clean render
of its base.
"""
from __future__ import annotations

import json

import numpy as np
import pytest

from holo.receiver.tests import _h3_sims, _h3_support
from holo.receiver.tests import _h3_sims_steps as steps
from holo.receiver.tests import _h3_steps_support as support
from holo.receiver.tests._h3_sims_steps import (BASE_COLOR, BASE_P, DotLine,
                                                Joint, PrintSteps, ScanJoints)


def _producers() -> None:
    reason = _h3_sims.producer_unavailable_reason()
    if reason is not None:
        pytest.skip(reason)


def random_page(seed: int, cells_hw: tuple[int, int], k: int,
                planes: int = 3) -> np.ndarray:
    """Solid k x k cells of random ink per plane: adjacent cell rows and
    columns differ, so every cell is a run of its own in a render."""
    rng = np.random.default_rng(seed)
    cells = rng.integers(0, 2, (planes, *cells_hw)).astype(np.float64)
    return np.stack([np.kron(plane, np.ones((k, k))) for plane in cells])


def runs(image: np.ndarray, axis: int) -> list[tuple[int, int]]:
    """(first px, length) of each run of identical px lines along `axis`."""
    lines = np.moveaxis(image, axis, 0).reshape(image.shape[axis], -1)
    change = np.flatnonzero(np.any(lines[1:] != lines[:-1], axis=1)) + 1
    starts = np.concatenate([[0], change])
    ends = np.concatenate([change, [lines.shape[0]]])
    return [(int(s), int(e - s)) for s, e in zip(starts, ends, strict=True)]


def ends_of_runs(image: np.ndarray, axis: int,
                 lengths: set[int]) -> list[float]:
    """The edge after each run whose length is in `lengths`: a D line's
    END read off the render, never from the schedule."""
    return [float(s + n) - 0.5 for s, n in runs(image, axis)[1:-1]
            if n in lengths]


def positions(lst: dict, axis: str) -> list[float]:
    return sorted(row["points"][0][1] for row in lst[axis]["lines"])


def render_small(base: steps.StepBase, coverage: np.ndarray,
                 schedule: PrintSteps, rot_k: int = 0,
                 joints: ScanJoints = ScanJoints(), tilt_mrad: float = 0.0):
    rot0 = steps.render_stepped(base, coverage, schedule)
    image = steps.capture_image(rot0, rot_k, joints, tilt_mrad)
    lst = steps.line_list(base, schedule, joints, rot_k, coverage.shape[1:],
                          rot0.shape[:2], image.shape[:2], "test",
                          "test.tiff", None, tilt_mrad=tilt_mrad)
    return rot0, image, lst


SMALL = PrintSteps(rows=(DotLine(3), DotLine(9, 1, -1), DotLine(17, 2)),
                   cols=(DotLine(5, 2), DotLine(12), DotLine(20, 1, -1)))


# ------------------------------------------------------------ identity
def test_the_empty_schedule_and_joints_return_the_arrays_themselves():
    coverage = random_page(1, (8, 9), 3)
    assert steps.step_coverage(coverage, PrintSteps(), 3) is coverage
    image = np.arange(60, dtype=np.uint8).reshape(6, 10)
    assert steps.apply_joints(image, ScanJoints()) is image
    assert np.array_equal(steps.capture_image(image, 0, ScanJoints()), image)


def test_the_empty_schedule_renders_the_frozen_k_sim(tmp_path):
    """The K page through this module's render path, nothing stepped, is
    `_h3_sims.make_k`'s TIFF to the byte (the frozen K_TIFF_SHA256)."""
    import tifffile

    _producers()
    dots = steps.k_page_dots(tmp_path)
    image = steps.capture_image(
        steps.render_stepped(steps.BASE_K, dots, PrintSteps()), 0,
        ScanJoints())
    tifffile.imwrite(tmp_path / "k.tiff", image)
    assert _h3_sims.sha256_file(tmp_path / "k.tiff") == _h3_sims.K_TIFF_SHA256
    assert (_h3_sims.sha256_file(tmp_path / _h3_sims.K_PAYLOAD_NAME)
            == _h3_sims.K_PAYLOAD_SHA256)


# ------------------------------------------------------------------- D
@pytest.mark.parametrize("k,line", [
    (3, DotLine(4, 1, 1)), (3, DotLine(4, 2, 1)), (2, DotLine(4, 1, 1)),
    (3, DotLine(4, 1, -1)), (3, DotLine(4, 2, -1)), (2, DotLine(4, 1, -1))],
                         ids=["k3-drop1", "k3-drop2", "k2-drop1", "k3-gain1",
                              "k3-gain2", "k2-gain1"])
@pytest.mark.parametrize("axis", ["rows", "cols"])
def test_a_planted_line_moves_exactly_its_dots_on_every_plane(k, line, axis):
    clean = random_page(2, (10, 11), k)
    schedule = PrintSteps(**{axis: (line,)})
    stepped = steps.step_coverage(clean, schedule, k)
    if axis == "cols":
        clean, stepped = clean.swapaxes(1, 2), stepped.swapaxes(1, 2)
    t, d, s = line.cell, line.dots, line.sign
    assert stepped.shape[1] == clean.shape[1] - s * d
    assert stepped.shape[2] == clean.shape[2]
    for plane in range(clean.shape[0]):
        before, after = clean[plane], stepped[plane]
        # every dot row before the changed cell is the clean one
        assert np.array_equal(after[:t * k], before[:t * k])
        # the changed cell holds k - s d rows, each the cell's own row
        cell = after[t * k:(t + 1) * k - s * d]
        assert cell.shape[0] == k - s * d
        assert np.all(cell == before[t * k])
        # every row after it is the clean row shifted by s d dots
        assert np.array_equal(after[(t + 1) * k - s * d:],
                              before[(t + 1) * k:])


def test_lines_accumulate_into_the_stepped_shape():
    """Several lines on each axis: the stepped page is the clean one less
    the sum of s d dots per axis (each line's own law is the test above)."""
    clean = random_page(3, (30, 30), 3)
    stepped = steps.step_coverage(clean, SMALL, 3)
    lost_rows = sum(line.sign * line.dots for line in SMALL.rows)
    lost_cols = sum(line.sign * line.dots for line in SMALL.cols)
    assert stepped.shape == (3, 90 - lost_rows, 90 - lost_cols)


@pytest.mark.parametrize("bad", [(DotLine(2, 3, 1),), (DotLine(2, 0, 1),),
                                 (DotLine(2, 1, 0),), (DotLine(99, 1, 1),),
                                 (DotLine(5), DotLine(5))],
                         ids=["d=k", "d=0", "sign0", "outside",
                              "two-in-a-cell"])
def test_a_malformed_line_is_refused_not_clipped(bad):
    with pytest.raises(ValueError):
        steps.dot_counts(30, bad, 3)


# ------------------------------------------------------------------- S
@pytest.mark.parametrize("size", [3, -3, 2, -2, 1, -1])
@pytest.mark.parametrize("axis", [0, 1])
def test_a_joint_deletes_or_repeats_whole_px_at_its_place(size, axis):
    """On an image of unique px lines, recomputed from the image: the first
    px that differs from the clean one, and what lands there."""
    image = np.arange(40 * 50).reshape(40, 50)
    at = 17
    joints = ScanJoints(**{("rows", "cols")[axis]: (Joint(at, size),)})
    out = steps.apply_joints(image, joints)
    clean = np.moveaxis(image, axis, 0)
    got = np.moveaxis(out, axis, 0)
    assert got.shape[0] == clean.shape[0] - size
    first = int(np.flatnonzero(np.any(
        got[:min(len(got), len(clean))] != clean[:min(len(got),
                                                      len(clean))],
        axis=1))[0])
    if size > 0:
        # the band [at - l, at) is gone: px at lands at at - l
        assert first == at - size
        assert np.array_equal(got[first], clean[at])
        assert np.array_equal(got[first:], clean[at:])
    else:
        # the band [at - |l|, at) printed twice: px at lands at at + |l|
        assert first == at
        assert np.array_equal(got[at:at - size], clean[at + size:at])
        assert np.array_equal(got[at - size:], clean[at:])
    assert np.array_equal(got[:at - abs(size)], clean[:at - abs(size)])


def test_joints_are_laid_after_the_quarter_turn():
    rot0 = np.arange(30 * 40).reshape(30, 40)
    joints = ScanJoints(rows=(Joint(10, 2),), cols=(Joint(7, -1),))
    for rot_k in range(4):
        got = steps.capture_image(rot0, rot_k, joints)
        expect = steps.apply_joints(np.rot90(rot0, rot_k), joints)
        assert np.array_equal(got, expect)
    turned_late = np.rot90(steps.apply_joints(rot0, joints), 1)
    assert not np.array_equal(steps.capture_image(rot0, 1, joints),
                              turned_late)


def test_overlapping_or_unsorted_joints_are_refused():
    with pytest.raises(ValueError):
        steps.joint_counts(100, (Joint(20, 3), Joint(21, 2)))
    with pytest.raises(ValueError):
        steps.joint_counts(100, (Joint(40, 3), Joint(20, 2)))
    with pytest.raises(ValueError):
        steps.joint_counts(100, (Joint(20, 0),))


# --------------------------------------------------------- the line list
def test_turn_axis_follows_numpy_rot90():
    shape = (7, 11)
    for rot_k in range(4):
        for page_axis in (0, 1):
            marked = np.zeros(shape, bool)
            index = (slice(3, 4), slice(None)) if page_axis == 0 else (
                slice(None), slice(5, 6))
            marked[index] = True
            turned = np.rot90(marked, rot_k)
            scan, a, b = steps._turn_axis(page_axis, rot_k, shape)
            other = 1 - scan
            found = np.flatnonzero(turned.all(axis=other))
            assert found.tolist() == [a * (3 if page_axis == 0 else 5) + b]


@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
@pytest.mark.parametrize("base", [BASE_COLOR, BASE_P], ids=["k3", "k2"])
def test_the_lists_positions_are_the_lines_the_render_shows(base, rot_k):
    """Every line's position is the END, in scan order, of the run of px
    lines the render shows for its changed cell (read off the image), on
    the scan axis the turn puts it on, D alone."""
    _producers()
    k, ppd = base.k, base.px_per_dot
    clean = random_page(4 + rot_k, (24, 26), k)
    schedule = SMALL if k == 3 else PrintSteps(
        rows=(DotLine(3), DotLine(9, 1, -1), DotLine(17)),
        cols=(DotLine(5, 1, -1), DotLine(12), DotLine(20)))
    _rot0, image, lst = render_small(base, clean, schedule, rot_k)
    changed = {(k - s * d) * ppd for d in (1, 2) for s in (1, -1)}
    for axis, key in ((0, "rows"), (1, "cols")):
        assert ends_of_runs(image, axis, changed) == positions(lst, key)
    page_rows_on = "rows" if rot_k % 2 == 0 else "cols"
    assert {row["page_axis"] for row in lst[page_rows_on]["lines"]} == {"rows"}


def _joints_inside_plain_runs(image: np.ndarray, axis: int, cell_px: int,
                              sizes: tuple[int, ...]) -> tuple[Joint, ...]:
    plain = [s for s, n in runs(image, axis)[1:-1] if n == cell_px]
    picks = plain[3::max(1, len(plain) // (len(sizes) + 1))][:len(sizes)]
    return tuple(Joint(s + 4, size) for s, size in zip(picks, sizes,
                                                       strict=True))


@pytest.mark.parametrize("rot_k", [0, 1])
def test_the_joints_and_the_lines_land_where_the_render_shows_them(rot_k):
    """D and S together, apart: the D lines' END and the joints' first px
    read off the render.  A joint's px are copies of their neighbours, so
    the image fixes a joint only to its run: first_px lies in it."""
    _producers()
    base = BASE_COLOR
    k, ppd = base.k, base.px_per_dot
    cell = k * ppd
    clean = random_page(9, (30, 28), k)
    rot0 = steps.render_stepped(base, clean, SMALL)
    turned = np.rot90(rot0, rot_k)
    # sizes off every dot multiple, so a joint's run is told from a line's
    joints = ScanJoints(
        rows=_joints_inside_plain_runs(turned, 0, cell, (3, -3, 1)),
        cols=_joints_inside_plain_runs(turned, 1, cell, (-1, 3)))
    image = steps.capture_image(rot0, rot_k, joints)
    lst = steps.line_list(base, SMALL, joints, rot_k, clean.shape[1:],
                          rot0.shape[:2], image.shape[:2], "t", "t.tiff",
                          None)
    changed = {(k - s * d) * ppd for d in (1, 2) for s in (1, -1)}
    for axis, key, jkey in ((0, "rows", "row_joints"), (1, "cols",
                                                        "joints")):
        assert ends_of_runs(image, axis, changed) == positions(lst, key)
        jointed = [(s, n) for s, n in runs(image, axis)[1:-1]
                   if n in {cell - j.size_px for j in getattr(
                       joints, ("rows", "cols")[axis])}]
        listed = lst[jkey]["lines"]
        assert len(listed) == len(jointed) == len(getattr(
            joints, ("rows", "cols")[axis]))
        for row, (start, length) in zip(listed, jointed, strict=True):
            assert start <= row["first_px"] <= start + length
            assert row["loss_px"] == cell - length
            edge = row["x_px" if axis == 1 else "y_px"]
            assert edge == row["first_px"] - 0.5


def test_compare_py_reads_the_list_and_pairs_every_line():
    """`measure/e049_blind_steps/compare.py` scores a list against itself:
    every line and joint found at place, the axis constant zero."""
    _producers()
    compare = pytest.importorskip("measure.e049_blind_steps.compare")
    clean = random_page(11, (60, 64), 3)
    joints = ScanJoints(cols=(Joint(150, 2), Joint(301, -2)))
    _rot0, _image, lst = render_small(BASE_COLOR, clean, PrintSteps(
        rows=steps.regular_lines(7, 3, 60),
        cols=steps.regular_lines(9, 4, 64)), 1, joints)
    out = compare.compare_lines(lst, lst)[0]
    for axis in ("rows", "cols"):
        row = out["axes"][axis]
        assert row["missed"] == 0 and row["false"] == 0
        assert row["found"] == row["lab_lines"] > 0
        assert row["axis_constant_px"] == 0.0
    assert out["joints"]["found"] == 2 and out["joints"]["missed"] == 0


# ------------------------------------------------------------ the tilt
#: The read of a tilted line (`boundaries_along`): offsets across it every
#: SAMPLE_STEP_PX, a boundary where the mean |gradient| over the line's
#: samples peaks (smoothed over BOX_PX, maxima under PEAK_SHARE of the
#: largest dropped, two within MERGE_PX one), placed at the centroid of the
#: raw profile within CENTROID_PX.  Chosen 2026-11-21 on 72 lines of small
#: random pages (colour and P, rot0 and rot1, 2.0, 4.5 and -25 mrad): two
#: boundaries a line, at most 0.052 px from the listed ones (median 0.019),
#: so TOL_PX = 0.1 holds them and catches a quarter px.
SAMPLE_STEP_PX, BOX_PX, PEAK_SHARE, MERGE_PX, CENTROID_PX = 0.05, 0.55, 0.3, \
    0.75, 0.5
TOL_PX = 0.1
#: A tilt beside TILT_MRAD for the small pages, mrad: the other sign, and
#: large enough to move a line by several px across a 500 px page.
STEEP_MRAD = -25.0
K2_SMALL = PrintSteps(rows=(DotLine(3), DotLine(9, 1, -1), DotLine(17)),
                      cols=(DotLine(5, 1, -1), DotLine(12), DotLine(20)))


def boundaries_along(image: np.ndarray, points: list, axis: int, lo: float,
                     hi: float, seams: tuple = ()) -> list[float]:
    """The run boundaries a listed line shows, read along its own
    direction: at every capture px of its cross axis (the polyline linear
    between its points), the image sampled bilinearly at offsets lo..hi
    across it (`axis` the scan axis it steps along); offsets are px from
    the listed position.  `seams`: capture intervals along the axis (a
    joint's band) whose samples are left out."""
    from scipy import ndimage

    pts = np.asarray(points, np.float64)
    cross = np.arange(np.ceil(pts[:, 0].min()), np.floor(pts[:, 0].max()) + 1)
    along = np.interp(cross, pts[:, 0], pts[:, 1])
    keep = np.ones(len(cross), bool)
    for a, b in seams:
        keep &= (along + hi + 1 < a) | (along + lo - 1 > b)
    offsets = np.arange(lo, hi + SAMPLE_STEP_PX / 2, SAMPLE_STEP_PX)
    at = along[keep, None] + offsets[None, :]
    other = np.broadcast_to(cross[keep, None], at.shape)
    planes = image if image.ndim == 3 else image[..., None]
    gradient = np.zeros(len(offsets) - 1)
    for plane in range(planes.shape[2]):
        values = ndimage.map_coordinates(
            planes[..., plane].astype(np.float64),
            (at, other) if axis == 0 else (other, at), order=1)
        gradient += np.abs(np.diff(values, axis=1)).mean(axis=0)
    mid = (offsets[1:] + offsets[:-1]) / 2
    box = int(round(BOX_PX / SAMPLE_STEP_PX))
    smooth = np.convolve(gradient, np.ones(box) / box, mode="same")
    peaks = [i for i in range(1, len(smooth) - 1)
             if smooth[i - 1] <= smooth[i] > smooth[i + 1]
             and smooth[i] > PEAK_SHARE * smooth.max()]
    kept: list[int] = []
    for i in sorted(peaks, key=lambda i: -smooth[i]):
        if all(abs(mid[i] - mid[j]) > MERGE_PX for j in kept):
            kept.append(i)
    out = []
    for i in sorted(kept):
        near = np.abs(mid - mid[i]) <= CENTROID_PX
        out.append(float((mid[near] * gradient[near]).sum()
                         / gradient[near].sum()))
    return out


def joint_seams(lst: dict, key: str) -> tuple:
    """A list's joints on one scan axis as capture intervals: a lost band's
    seam, a doubled band's 2 |l| px."""
    return tuple((row["first_px"] - 0.5 - 2 * max(0, -row["loss_px"]),
                  row["first_px"] - 0.5) for row in lst[key]["lines"])


def tilted_misses(image: np.ndarray, lst: dict, k: int, ppd: int,
                  shift_px: float = 0.0) -> list:
    """Every listed line whose changed cell the render does not show, read
    along the line: exactly two boundaries in [-(changed + 3), 3] px of it,
    at the listed END and `changed` before it (the run of the changed
    cell, k - s d dots), each within TOL_PX; `shift_px` moves the list."""
    misses = []
    for axis, key, jkey in ((0, "rows", "row_joints"), (1, "cols", "joints")):
        for row in lst[key]["lines"]:
            changed = (k - row["sign"] * row["dots"]) * ppd
            points = [[c, v + shift_px] for c, v in row["points"]]
            found = boundaries_along(image, points, axis, -changed - 3, 3,
                                     joint_seams(lst, jkey))
            if not (len(found) == 2 and abs(found[0] + changed) <= TOL_PX
                    and abs(found[1]) <= TOL_PX):
                misses.append((key, row["id"], changed, found))
    return misses


def test_tilt_image_moves_a_point_where_the_truth_list_says():
    """A linear ramp, which bilinear sampling keeps exact: the tilted image
    at p holds the ramp at q = c + R^T (p - c), the map the lists use
    (`_tilted_points`, R = [[cos, sin], [-sin, cos]] on (y, x))."""
    _producers()
    height, width = 61, 84
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float64)
    centre = ((height - 1) / 2, (width - 1) / 2)
    for tilt in (steps.TILT_MRAD, STEEP_MRAD):
        cos, sin = np.cos(tilt * 1e-3), np.sin(tilt * 1e-3)
        dy, dx = yy - centre[0], xx - centre[1]
        qy, qx = cos * dy - sin * dx + centre[0], sin * dy + cos * dx + centre[1]
        inside = (qy >= 0) & (qy <= height - 1) & (qx >= 0) & (qx <= width - 1)
        for ramp, q in ((yy, qy), (xx, qx)):
            got = steps.tilt_image(ramp, tilt)
            assert got.shape == ramp.shape and got.dtype == ramp.dtype
            assert np.abs(got - q)[inside].max() < 1e-3
    image = np.full((40, 50, 3), 200, np.uint8)
    turned = steps.tilt_image(image, steps.TILT_MRAD)
    assert turned.dtype == np.uint8 and turned.shape == image.shape
    assert np.all(turned == 200)        # the edge padding: no px sampled off it


def test_zero_tilt_is_todays_list_and_a_tilted_fixture_is_its_twin():
    _producers()
    clean = random_page(13, (20, 22), 3)
    joints = ScanJoints(rows=(Joint(60, 2),), cols=(Joint(90, -2),))
    _rot0, _image, lst = render_small(BASE_COLOR, clean, SMALL, 1, joints)
    assert "tilt_mrad" not in lst
    assert all(len(row["points"]) == 2 for key in ("rows", "cols")
               for row in lst[key]["lines"])
    tilted = [f for f in steps.FIXTURES if f.tilt_mrad]
    assert {f.tilt_of for f in tilted} == set(steps.TILTED)
    for fixture in tilted:
        twin = steps.FIXTURES_BY_NAME[fixture.tilt_of]
        assert fixture.name == f"{twin.name}-tilt"
        assert fixture.tilt_mrad == steps.TILT_MRAD and not twin.tilt_mrad
        assert (fixture.base, fixture.rot_k, fixture.joint_rows,
                fixture.joint_cols) == (twin.base, twin.rot_k,
                                        twin.joint_rows, twin.joint_cols)
        assert fixture.steps(640, 640) == twin.steps(640, 640)


@pytest.mark.parametrize("base,rot_k,tilt", [
    (BASE_COLOR, 0, steps.TILT_MRAD), (BASE_COLOR, 1, STEEP_MRAD),
    (BASE_P, 0, STEEP_MRAD), (BASE_P, 1, steps.TILT_MRAD)],
                         ids=["k3-0-tilt", "k3-1-steep", "k2-0-steep",
                              "k2-1-tilt"])
def test_a_tilted_lists_lines_are_the_runs_the_render_shows_along_them(
        base, rot_k, tilt):
    """D alone on a tilted sheet: every listed line, read off the render
    along its own direction (`boundaries_along`), is the END of a run of its
    changed cell's length; the list moved by a quarter px, or untilted (the
    steep tilt, on both k), is caught.  A pairwise cover of base, turn and
    tilt (the module doc)."""
    _producers()
    k, ppd = base.k, base.px_per_dot
    clean = random_page(20 + rot_k, (40, 44), k)
    schedule = SMALL if k == 3 else K2_SMALL
    _rot0, image, lst = render_small(base, clean, schedule, rot_k,
                                     tilt_mrad=tilt)
    assert lst["tilt_mrad"] == tilt
    assert tilted_misses(image, lst, k, ppd) == []
    n_lines = lst["rows"]["count"] + lst["cols"]["count"]
    assert len(tilted_misses(image, lst, k, ppd, shift_px=0.25)) == n_lines
    if tilt == STEEP_MRAD:
        flat = render_small(base, clean, schedule, rot_k)[2]
        assert len(tilted_misses(image, flat, k, ppd)) == n_lines


def source_lines(capture: np.ndarray, pre: np.ndarray, axis: int) -> np.ndarray:
    """For each capture line along `axis` the one line of `pre` equal to it,
    -1 where none or several are (a paper margin's lines)."""
    lines = {}
    for i, line in enumerate(np.moveaxis(pre, axis, 0)):
        lines.setdefault(line.tobytes(), []).append(i)
    found = [lines.get(line.tobytes(), ()) for line in
             np.moveaxis(capture, axis, 0)]
    return np.array([f[0] if len(f) == 1 else -1 for f in found])


def joint_breaks(source: np.ndarray) -> list[tuple[int, int]]:
    """(first capture px after the band, size) of every break in a run of
    source lines: a jump forward loses its px, a step back doubles them."""
    out = []
    for r in np.flatnonzero((source[:-1] >= 0) & (source[1:] >= 0)):
        step = int(source[r + 1] - source[r])
        if step > 1:
            out.append((int(r + 1), step - 1))
        elif step <= 0:
            out.append((int(r + 2 - step), step - 1))
    return out


@pytest.mark.parametrize("rot_k,tilt", [(0, STEEP_MRAD), (1, steps.TILT_MRAD)],
                         ids=["0-steep", "1-tilt"])
def test_a_tilted_captures_joints_lie_where_the_list_says(rot_k, tilt):
    """S after the tilt: each axis's joints recomputed from the render, its
    capture lines matched to the tilted joint-free image's (first px after
    each band and its size, both signs, both axes), are the list's; the list
    with both axes carries the same; the lines still read where listed.
    Each turn and each tilt once (the module doc)."""
    _producers()
    base = BASE_COLOR
    clean = random_page(9, (40, 44), base.k)
    rot0 = steps.render_stepped(base, clean, SMALL)
    pre = steps.tilt_image(np.ascontiguousarray(np.rot90(rot0, rot_k)), tilt)
    height, width = pre.shape[:2]
    joints = ScanJoints(
        rows=(Joint(height // 3, 3), Joint(height // 2, -2),
              Joint(2 * height // 3, 1)),
        cols=(Joint(width // 3, -1), Joint(width // 2 + 7, 3)))
    image, both = render_small(base, clean, SMALL, rot_k, joints, tilt)[1:]
    for axis, key, one in ((0, "row_joints", ScanJoints(rows=joints.rows)),
                           (1, "joints", ScanJoints(cols=joints.cols))):
        lone, lst = render_small(base, clean, SMALL, rot_k, one, tilt)[1:]
        listed = [(row["first_px"], row["loss_px"])
                  for row in lst[key]["lines"]]
        assert joint_breaks(source_lines(lone, pre, axis)) == listed
        assert len(listed) == len(getattr(one, ("rows", "cols")[axis]))
        assert both[key] == lst[key]
    assert tilted_misses(image, both, base.k, base.px_per_dot) == []


def test_a_tilted_build_is_deterministic():
    _producers()
    clean = random_page(17, (30, 32), 2)
    joints = ScanJoints(rows=(Joint(150, -2),), cols=(Joint(170, 2),))
    builds = [render_small(BASE_P, clean, K2_SMALL, 1, joints,
                           steps.TILT_MRAD) for _ in range(2)]
    assert builds[0][1].tobytes() == builds[1][1].tobytes()
    assert json.dumps(builds[0][2]) == json.dumps(builds[1][2])


# ------------------------------------------------------------ confetti
def test_the_scraps_are_cut_on_the_stepped_tile_boundaries():
    """2 x 2 tiles of a k = 2 page with lines across both cuts' tiles: the
    cut px are where the stepped page's tile rows begin (found by content),
    and every scrap is that slice of the stepped render, turned."""
    _producers()
    base = BASE_P
    k, ppd = base.k, base.px_per_dot
    origin = base.border_dots * ppd
    n = 2 * steps.TILE_CELLS
    clean = random_page(12, (n, n), k)
    schedule = PrintSteps(rows=steps.regular_lines(31, 10, n),
                          cols=steps.regular_lines(29, 6, n, sign=-1))
    stepped = steps.step_coverage(clean, schedule, k)
    rot0 = steps.render_base(base, stepped)
    platen, lst = steps.confetti_platen(base, rot0, schedule,
                                        clean.shape[1:], "c", "c.tiff")
    for axis, key, other in ((1, "cut_y_px", PrintSteps(cols=schedule.cols)),
                             (2, "cut_x_px", PrintSteps(rows=schedule.rows))):
        # the clean page with the OTHER axis's lines only, so a dot line of
        # it is comparable with one of the stepped page
        moved = np.moveaxis(stepped, axis, 1)
        source = np.moveaxis(steps.step_coverage(clean, other, k), axis, 1)
        tile_row = steps.TILE_CELLS * k
        found = [i for i in range(moved.shape[1])
                 if np.array_equal(moved[:, i], source[:, tile_row])
                 and np.array_equal(moved[:, i - 1], source[:, tile_row - 1])]
        assert len(found) == 1
        cuts = {scrap[key][1] for scrap in lst["scraps"]
                if scrap[key][0] == origin}
        assert cuts == {origin + found[0] * ppd}
    for scrap in lst["scraps"]:
        (y0, y1), (x0, x1) = scrap["cut_y_px"], scrap["cut_x_px"]
        piece = np.rot90(rot0[y0:y1, x0:x1], scrap["rot_k"])
        py, px = scrap["platen_yx"]
        assert np.array_equal(
            platen[py:py + piece.shape[0], px:px + piece.shape[1]], piece)
    n_lines = len(schedule.rows) + len(schedule.cols)
    assert lst["rows"]["count"] + lst["cols"]["count"] == 2 * n_lines


# ------------------------------------------------------------ the module
def test_the_matrix_is_listed_in_the_docstring_and_reaches_both_k():
    doc = steps.__doc__
    for fixture in steps.FIXTURES:
        assert f"| {fixture.name} |" in doc
    ks = {steps.BASES[f.base].k for f in steps.FIXTURES}
    assert ks == {2, 3}
    for k in (2, 3):
        mine = [f for f in steps.FIXTURES if steps.BASES[f.base].k == k]
        assert any(f.joint_rows and f.steps(640, 640).empty for f in mine)
        assert any(f.rot_k for f in mine)
        assert any(f.confetti_of for f in mine)


# ------------------------------------------------------- the slow lane
@pytest.mark.parametrize("name", ["k", "color", "p", "c2"])
def test_each_group_builds_to_its_frozen_artefacts(name, tmp_path):
    """A base's group through the render cache (built from cold where the
    cache has none): its renders and lists at their frozen shas, the clean
    page's payload and ground truth unchanged, the clean render this
    module's path makes the base sim's own bytes (K's is the fast lane's,
    `test_the_empty_schedule_renders_the_frozen_k_sim`), the tilted lists read
    along their lines with their twin's joints, and on the unblurred bases
    every list's lines where the render shows them."""
    _h3_support.skip_unless_slow_lane("the stepped groups")
    _producers()
    check_group(name, tmp_path)


def check_group(name: str, root) -> None:
    import tifffile

    base = steps.BASES[name]
    # `steps_group` returns only after the render cache has verified every
    # artefact of `expected_steps(name)` (a hit, a build or the cache off),
    # so the frozen shas are held there; this module does not hash them
    # again (2026-11-24, the whole-lane review)
    outdir = support.steps_group(name, root / "cache-off")
    assert set(steps.expected_steps(name)) > set(steps.expected_truth(name))
    if name != "k":
        # K's clean render is `test_the_empty_schedule_renders_the_frozen_k_sim`
        # at every commit, the same call on the same page (2026-11-24)
        clean_dir = root / f"clean-{name}"
        clean_dir.mkdir()
        clean = steps.clean_coverage(base, clean_dir)
        tifffile.imwrite(clean_dir / "clean.tiff",
                         steps.render_stepped(base, clean, PrintSteps()))
        assert (_h3_sims.sha256_file(clean_dir / "clean.tiff")
                == base.clean_tiff_sha256)
    for fixture in steps.fixtures_of(name):
        if fixture.tilt_mrad:
            # read along each line (the K base's blur is symmetric); S after
            # the tilt: the twin's joints, listed the same
            lst = steps.load_lines(outdir, fixture.name)
            twin = steps.load_lines(outdir, fixture.tilt_of)
            image = tifffile.imread(outdir / fixture.tiff_name)
            assert tilted_misses(image, lst, base.k,
                                 base.px_per_dot) == [], fixture.name
            assert lst["joints"] == twin["joints"]
            assert lst["row_joints"] == twin["row_joints"]
    if name not in ("color", "p"):
        return
    changed = {(base.k - s * d) * base.px_per_dot
               for d in (1, 2) for s in (1, -1)}
    for fixture in steps.fixtures_of(name):
        if fixture.confetti_of or fixture.tilt_mrad:
            continue
        lst = steps.load_lines(outdir, fixture.name)
        image = tifffile.imread(outdir / fixture.tiff_name)
        jointed = lst["joints"]["count"] + lst["row_joints"]["count"]
        for axis, key in ((0, "rows"), (1, "cols")):
            shown = ends_of_runs(image, axis, changed)
            if jointed:
                # a 2 px joint is one dot here, so its run reads as a line's,
                # and a joint's band may cut a changed cell
                # (steps-color-ds-rot1 at 1472.5): every line lies on a
                # boundary the render shows
                bounds = {float(s0 + n) - 0.5 for s0, n in runs(image, axis)}
                assert set(positions(lst, key)) <= bounds
                assert len(set(positions(lst, key)) - set(shown)) <= \
                    lst[("row_joints", "joints")[axis]]["count"]
            else:
                assert shown == positions(lst, key), (fixture.name, key)
