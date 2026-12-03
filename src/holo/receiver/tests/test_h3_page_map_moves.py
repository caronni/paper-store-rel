"""STEP-TERMS-PLAN F0: placement's batched candidate scan, moved into the
mapping to the bit.

Placement's batched candidate scan (`pose._batched_refine_scan`) spelled
its point arithmetic outside `lib/page_map` until 2026-11-21; it reads
`page_map.candidate_points` now, which carries the pose's terms.  The
phase fit and the chain prediction's solve keep their own arithmetic, as
before phase 1 (8efe4c74), so nothing of theirs is compared here.

The method is MAPPING-PLAN step 3's: the OLD arithmetic is kept here as a
frozen reference, copied verbatim from the tree before the move (commit
7353bf87, whose `plugins/pose.py` is 8efe4c74's), and every array the new
code hands a sampler and every result is compared with it to the bit:
arrays by dtype, shape and raw bytes, floats by their IEEE bytes, so a
-0.0 against a +0.0 fails too.  The fixtures are a few hundred random
poses over angles, scales, phases and turns.  The comparison has a
negative: a planted respelling that moves only last bits must be seen.  A
source pin keeps the call site free of arithmetic of its own.  The frozen
scan and the recording sampler are `_h3_page_map_refs`' (2026-11-27); the
planted window of `test_h3_plugins_pose`, fitted, sampled and refined with
the frozen scan patched in, is `test_h3_place_terms_identity`'s planted
case since 2026-11-27, whose old side freezes the window's pixels and fit
as well (it ran here and there on the same tree until then).
"""

from __future__ import annotations

import ast
import dataclasses
import inspect
import textwrap
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import geometry, page_map
from holo.receiver.plugins import pose
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests import _h3_place_stimuli as stimuli

if TYPE_CHECKING:
    import pytest

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion is a comparison with the frozen old arithmetic.

SEED = 20261121
#: The random cases, one id a family.  Until 2026-11-24 each family ran as four seed chunks
#: "so the lane spreads them", which `--dist loadscope` voids (a module is one chain): the costly
#: families keep their first chunk's cases (seed (SEED, family, 0)), the chain's cheap ones all
#: four seeds.
SCAN_POINT_POSES = 75
SCAN_SAMPLED_POSES = 25
TINY_ROW = resolve_format_ref(stimuli.K_ROW_REF)


# ------------------------------------------------ the frozen references
# Verbatim from 7353bf87, whose `plugins/pose.py` is the receiver's before
# phase 1 (8efe4c74) to the byte; the batched scan itself is
# `_h3_page_map_refs.old_batched_refine_scan`.

def _old_scan_points(pose, points, angles, phases):
    """The old scan's arithmetic alone: the coordinates it sampled."""
    jacobian0 = pose.matrix()
    origin = np.asarray(pose.origin_yx, np.float64)
    local = points.astype(np.float64)
    rotated = np.stack([
        local @ (page_map.rotation(float(delta_angle)) @ jacobian0).T
        for delta_angle in angles])
    phase_pairs = np.stack(
        np.meshgrid(phases, phases, indexing="ij"), axis=-1).reshape(-1, 2)
    bases = np.stack([
        origin + jacobian0 @ np.array([float(delta_y), float(delta_x)])
        for delta_y, delta_x in phase_pairs])
    scan_points = rotated[:, None, :, :] + bases[None, :, None, :]
    hypotheses = angles.size * phase_pairs.shape[0]
    return scan_points, scan_points.reshape(
        hypotheses, local.shape[0], 2).transpose(2, 0, 1)


def _assert_same_run(monkeypatch: pytest.MonkeyPatch,
                     run: Callable[[], object]) -> int:
    """`run()` on the tree before the move (the frozen scan,
    `_h3_page_map_refs.OLD_SCAN`, patched in) and after it, every sampler
    call and the result equal to the bit: the count of calls.  The frozen
    scan samples through the same patched module, so both sides are seen."""
    calls, _result = refs.assert_same_runs(
        refs.sampled(monkeypatch, run, refs.OLD_SCAN),
        refs.sampled(monkeypatch, run))
    return len(calls)


# ---------------------------------------------------------- random poses

def _random_jacobian(rng: np.random.Generator, shape_yx) -> np.ndarray:
    """A window's 2 x 2 at a level, as production meets it: the inverse
    of a reciprocal basis (`pose.jacobian_from_reciprocal`), with a small
    turn, unequal pitches and shear, read at a random scale and quarter
    turn."""
    native_pitch = rng.uniform(4.0, 16.0, 2)
    scale = refs.SCALES[int(rng.integers(len(refs.SCALES)))]
    linear = (page_map.rotation(rng.uniform(-3.0, 3.0))
              @ np.asarray(((1.0, rng.uniform(-0.03, 0.03)), (0.0, 1.0)))
              @ np.diag(native_pitch / float(scale)))
    turn, _offset = geometry.rotation_affine(int(rng.integers(4)), shape_yx)
    reciprocal = np.linalg.inv(linear @ turn)
    return pose.jacobian_from_reciprocal(reciprocal)


def _random_pose(rng: np.random.Generator, shape_yx) -> page_map.Pose:
    jacobian = _random_jacobian(rng, shape_yx)
    span = (0.0, 50.0) if rng.random() < 0.25 else (-200.0, 32768.0)
    origin = rng.uniform(*span, 2)
    return page_map.Pose(
        (float(origin[0]), float(origin[1])),
        tuple(tuple(float(v) for v in row) for row in jacobian),
        (float(rng.uniform(0.5, 1.5)), float(rng.uniform(0.5, 1.5))),
        float(np.degrees(np.arctan2(jacobian[0, 1], jacobian[1, 1]))),
        terms=page_map.NO_TERMS)


def _grids(rng: np.random.Generator):
    """The scan's angle and phase ladders: production's or random ones."""
    if rng.random() < 0.5:
        return pose._refine_grids()
    angle_step = rng.uniform(0.01, 0.2)
    phase_step = rng.uniform(0.02, 0.3)
    angles = np.arange(-3 * angle_step, 3 * angle_step + 1e-9, angle_step)
    phases = np.arange(-4 * phase_step, 4 * phase_step + 1e-9, phase_step)
    return angles, phases


def _random_cells(rng: np.random.Generator, shape_yx, count: int):
    cells = np.stack([rng.integers(0, shape_yx[0], count),
                      rng.integers(0, shape_yx[1], count)], axis=1)
    return cells if rng.random() < 0.8 else cells.astype(np.float64) + 0.25


# ----------------------------------------------------- the batched scan

def test_candidate_points_is_the_old_scan_to_the_bit():
    rng = np.random.default_rng((SEED, 1, 0))
    for _case in range(SCAN_POINT_POSES):
        shape = (int(rng.integers(20, 201)), int(rng.integers(20, 201)))
        candidate = _random_pose(rng, shape)
        cells = _random_cells(rng, shape, int(rng.integers(1, 400)))
        angles, phases = _grids(rng)
        stack, sampled = _old_scan_points(candidate, cells, angles, phases)
        got = page_map.candidate_points(candidate, cells, angles,
                                        refs.pairs(phases))
        assert refs.bits(got) == refs.bits(stack)
        hypotheses = got.shape[0] * got.shape[1]
        assert refs.bits(got.reshape(hypotheses, cells.shape[0], 2)
                     .transpose(2, 0, 1)) == refs.bits(sampled)


def test_candidate_points_is_every_moved_pose_through_to_pixels():
    """The scalar oracle: each candidate of the stack is the moved pose
    read through the one cell-to-pixel function, to the bit."""
    rng = np.random.default_rng((SEED, 2))
    for _case in range(8):
        shape = (int(rng.integers(20, 120)), int(rng.integers(20, 120)))
        candidate = _random_pose(rng, shape)
        cells = _random_cells(rng, shape, 64)
        angles, phases = pose._refine_grids()
        pairs = refs.pairs(phases)
        stack = page_map.candidate_points(candidate, cells, angles, pairs)
        for a, angle in enumerate(angles):
            for p, (delta_y, delta_x) in enumerate(pairs):
                one = page_map.to_pixels(candidate.moved(
                    float(angle), float(delta_y), float(delta_x)), cells)
                assert refs.bits(stack[a, p]) == refs.bits(one), (a, p)


def _scan_inputs(rng: np.random.Generator, pixels: pose.WindowPixels):
    shape = (int(rng.integers(20, 120)), int(rng.integers(20, 120)))
    candidate = _random_pose(rng, shape)
    origin = rng.uniform(-20.0, min(pixels.filtered.shape) - 20.0, 2)
    candidate = dataclasses.replace(
        candidate, origin_yx=(float(origin[0]), float(origin[1])))
    cells = _random_cells(rng, shape, int(rng.integers(60, 200)))
    expected = rng.integers(0, 2, cells.shape[0]).astype(np.uint8)
    heldout = rng.random(cells.shape[0]) < 0.5
    angles, phases = _grids(rng)
    return (pixels, candidate, cells, float(rng.uniform(60.0, 200.0)),
            ~heldout, heldout, expected, 1.0 - 2.0 * expected.astype(
                np.float64), angles, phases)


def _noise_pixels(rng: np.random.Generator) -> pose.WindowPixels:
    """A crop of noise with a hole in its support: the samplers' values
    do not matter here, only that both trees hand them the same points."""
    filled = rng.uniform(20.0, 240.0, (420, 420)).astype(np.float32)
    support = np.ones(filled.shape, np.float32)
    support[300:, :120] = 0.0
    return pose.WindowPixels((0, 0), (40, 40), filled, filled, support,
                             231.0, 6.0, 5, TINY_ROW)


def test_the_scan_hands_the_sampler_the_old_points(monkeypatch):
    rng = np.random.default_rng((SEED, 3, 0))
    pixels = _noise_pixels(rng)
    for _case in range(SCAN_SAMPLED_POSES):
        inputs = _scan_inputs(rng, pixels)
        assert _assert_same_run(
            monkeypatch, lambda: pose._batched_refine_scan(*inputs)) == 1


# ------------------------------------------------------------ negatives

def test_the_comparisons_see_a_last_bit():
    """Each comparison above is not blind: a respelling of the same map
    that moves last bits only is seen."""
    rng = np.random.default_rng((SEED, 6))
    scan_moved = entries = 0
    for _case in range(40):
        shape = (int(rng.integers(20, 120)), int(rng.integers(20, 120)))
        candidate = _random_pose(rng, shape)
        cells = _random_cells(rng, shape, 100).astype(np.float64)
        angles, phases = pose._refine_grids()
        pairs = refs.pairs(phases)
        stack = page_map.candidate_points(candidate, cells, angles, pairs)
        jacobian0 = candidate.matrix()
        origin = np.asarray(candidate.origin_yx)
        # the phase's move added after the origin, not to it
        planted = np.stack([np.stack([
            (cells @ (page_map.rotation(float(angle)) @ jacobian0).T
             + origin) + jacobian0 @ pair for pair in pairs])
            for angle in angles])
        scan_moved += int(np.count_nonzero(planted != stack))
        assert np.allclose(planted, stack, rtol=0.0, atol=1e-9)
        entries += stack.size
    assert scan_moved > 0, (scan_moved, entries)


# ------------------------------------------------------------ by source

RECEIVER_ROOT = Path(__file__).resolve().parents[1]
#: The call site the move emptied, and what it may not name: a matrix
#: product, or the attributes its old arithmetic was spelled in.
EMPTIED = (("plugins/pose.py", "_batched_refine_scan"),)
ARITHMETIC_NAMES = frozenset({"rotation", "solve", "inv", "norm",
                              "rotation_affine", "affine_matrix",
                              "compose_from_native", "cell_points"})


def _arithmetic_in(function: ast.FunctionDef) -> tuple[str, ...]:
    found: list[str] = []
    for node in ast.walk(function):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.MatMult):
            found.append(f"line {node.lineno}: @")
        elif isinstance(node, ast.Attribute) and node.attr in ARITHMETIC_NAMES:
            found.append(f"line {node.lineno}: .{node.attr}")
    return tuple(found)


def _function(path: Path, name: str) -> ast.FunctionDef:
    tree = ast.parse(path.read_text(), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError(f"{name} not found in {path}")


def test_the_emptied_call_sites_keep_no_point_arithmetic():
    for module, name in EMPTIED:
        assert _arithmetic_in(_function(RECEIVER_ROOT / module, name)) == (
        ), (module, name)


def test_the_source_pin_sees_the_old_arithmetic():
    tree = ast.parse(textwrap.dedent(inspect.getsource(
        refs.old_batched_refine_scan)))
    assert _arithmetic_in(tree.body[0])
    mapping = RECEIVER_ROOT / "lib" / "page_map.py"
    assert _arithmetic_in(_function(mapping, "candidate_points"))
