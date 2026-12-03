"""The mapping A/B comparison (measure/mapping_ab/compare.py) on two tiny
hand-made run folders: no decode, the receiver's own snapshot writer.

Identical folders read SAME DECODE with a shift of zero; one certificate
bit flipped reads DIFFERENT; a native affine moved in its last bits keeps
SAME DECODE and reports the shift; a different argv reads SETUP DIFFERS;
a placement whose route differs shows on the case's line.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from holo.receiver import data, snapshot
from measure.mapping_ab import _common, compare

CASE = "tiny"
WINDOW = ("cap0", 0, 3, (0, 0, 10, 12))
AFFINE = (4.0, 0.25, 30.0, -0.25, 4.0, 40.0)


def _placement(affine: tuple[float, ...], route: str) -> data.Placement:
    return data.Placement(
        window_id=WINDOW, capture_id="cap0", level_index=0, region_index=3,
        patch_ordinal=0, page=0, rot_k=1, page_origin_yx=(5, 7),
        native_affine=affine, pitch_px=4.0, route=route,
        local_cells_yx=np.asarray([[0, 0], [9, 11]], np.int16))


def _certificate(bits: np.ndarray) -> data.Certificate:
    return data.Certificate(page=0, ty=1, tx=2, stream_id="main",
                            user_bits=bits, source="tiles.scan")


def _side(root: Path, label: str, bits: np.ndarray,
          affine: tuple[float, ...] = AFFINE, route: str = "chain",
          dpi: str = "600") -> None:
    folder = _common.case_dir(label, CASE, root)
    run_dir = folder / f"{_common.RUN_DIR_BASE}.1"
    run_dir.mkdir(parents=True)
    argv = [f"/python-of-{label}", "-P", "-m", "holo.receiver", "decode",
            "/captures/c0.tiff", "--dpi", dpi, "--run-dir",
            str(folder / _common.RUN_DIR_BASE), "--out",
            str(folder / "payload.bin")]
    (folder / _common.RUN_RECORD).write_text(json.dumps(
        {"wall_s": 1.0, "cpu_s": 2.0, "exit_code": 0, "stopped": "",
         "commit": "0" * 40, "argv": argv,
         "captures": [{"path": "/captures/c0.tiff", "bytes": 1,
                       "sha256": "cd" * 32}],
         "python": "3.15.2", "env": {"HOLO3_removed": []}}))
    (run_dir / "report.json").write_text(json.dumps(
        {"run_done": {"status": "verified", "certified": 1,
                      "payload_sha256": "ab" * 32, "n_bytes": 10},
         "plane_certs": [["main", 1]], "contradictions": 0,
         "scheduler": {"plugins": [{"plugin": "tiles.scan", "jobs": 3,
                                    "cpu_s": 0.5}]}}))
    snapshot.write(run_dir / snapshot.NAME,
                   (_placement(affine, route), _certificate(bits)))


def _bits() -> np.ndarray:
    return np.asarray([1, 0, 1, 1, 0, 0, 1, 0], np.uint8)


def test_identical_folders_are_the_same_decode_with_no_shift(tmp_path):
    _side(tmp_path, "a", _bits())
    _side(tmp_path, "b", _bits())
    result = compare.compare_labels("a", "b", [CASE], tmp_path)[CASE]
    assert result["outcome"] == "SAME DECODE", result["differs"]
    assert result["placements"]["max_shift_px"] == 0.0
    assert result["placements"]["affine_identical"] == 1


def test_one_flipped_certificate_bit_is_a_different_decode(tmp_path):
    flipped = _bits()
    flipped[3] ^= 1
    _side(tmp_path, "a", _bits())
    _side(tmp_path, "b", flipped)
    result = compare.compare_labels("a", "b", [CASE], tmp_path)[CASE]
    assert result["outcome"] == "DIFFERENT"
    assert result["certificates"]["bits_differ"] == [(0, 1, 2, "main")]


def test_a_last_bit_move_of_the_affine_is_measured_not_judged(tmp_path):
    moved = AFFINE[:2] + (float(np.nextafter(AFFINE[2], 1e9)),) + AFFINE[3:]
    _side(tmp_path, "a", _bits())
    _side(tmp_path, "b", _bits(), moved)
    result = compare.compare_labels("a", "b", [CASE], tmp_path)[CASE]
    assert result["outcome"] == "SAME DECODE"
    shift = result["placements"]["max_shift_px"]
    assert 0.0 < shift < 1e-12
    assert result["placements"]["affine_identical"] == 0


def test_a_different_argv_reads_setup_differs(tmp_path):
    _side(tmp_path, "a", _bits())
    _side(tmp_path, "b", _bits(), dpi="540")
    result = compare.compare_labels("a", "b", [CASE], tmp_path)[CASE]
    assert result["outcome"] == "SETUP DIFFERS"
    assert result["setup"]["differs"] == ["argv"]
    assert compare._line(CASE, result).startswith(
        f"{CASE}: SETUP DIFFERS (argv)")


def test_the_case_folder_and_interpreter_path_are_not_a_setup_difference(
        tmp_path):
    _side(tmp_path, "a", _bits())
    _side(tmp_path, "b", _bits())
    result = compare.compare_labels("a", "b", [CASE], tmp_path)[CASE]
    assert result["setup"]["differs"] == []
    assert compare.CASE_PLACEHOLDER + "/payload.bin" in (
        result["setup"]["a"]["argv"])


def test_a_route_difference_shows_on_the_case_s_line(tmp_path):
    _side(tmp_path, "a", _bits())
    _side(tmp_path, "b", _bits(), route="refine")
    result = compare.compare_labels("a", "b", [CASE], tmp_path)[CASE]
    assert result["outcome"] == "SAME DECODE"
    assert [row["a"] + "->" + row["b"] for row in
            result["placements"]["route_differs"]] == ["chain->refine"]
    assert "route differs 1, cells differ 0" in compare._line(CASE, result)
    assert result["placements"]["by_route"]["chain->refine"]["shared"] == 1
    assert "placement route differs" in compare.table(
        "a", "b", {CASE: result})
