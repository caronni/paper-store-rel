"""The scale tolerance measurement (measure/scale_tolerance/) without a
decode: the derived cases and their argv, the refusals, and the summary
on three tiny hand-made run folders built with the receiver's own
snapshot writer (one that closed, one the timeout stopped with no
placements, one not run, one named in the ladder without a folder).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from holo.receiver import data, snapshot
from measure.mapping_ab import _common
from measure.mapping_ab import run as ab_run
from measure.scale_tolerance import run, summarise

LABEL = "scale"
CAPTURE_ID = "cd" * 32
EXPECTED = "ab" * 32
BASE: dict[str, Any] = {
    "name": "k-tiny-600",
    "captures": [{"path": "/captures/c0.pgm", "bytes": 1,
                  "sha256": CAPTURE_ID, "dpi": "600"}],
    "dpi_flag": "--dpi", "format": "c3-k-r0547@35x24", "max_pages": 2,
    "extra": [], "expected_payload_sha256": EXPECTED}
TWO_CAPTURES: dict[str, Any] = {
    **BASE, "name": "k-tiny-two",
    "captures": BASE["captures"] + [{**BASE["captures"][0],
                                     "path": "/captures/c1.pgm"}]}
#: A native affine of 3 native px per cell along both axes, a slight turn.
AFFINE = (3.0, 0.03, 120.0, -0.03, 3.0, 80.0)


def test_a_derived_case_declares_its_dpi_once_and_keeps_the_rest():
    case = run.derive_case(BASE, 594.0, forced=False)
    assert case["name"] == "k-tiny-600@594"
    assert case["expected_payload_sha256"] == EXPECTED
    assert BASE["captures"][0]["dpi"] == "600", "the base case was changed"
    argv = ab_run.decode_argv(case, Path("/runs/x"))
    assert argv.count("--dpi") == 1 and "--dpi-force" not in argv
    assert argv[argv.index("--dpi") + 1] == "594"
    assert argv[argv.index("--format") + 1] == BASE["format"]
    assert "/captures/c0.pgm" in argv


def test_force_changes_the_flag_and_the_name():
    case = run.derive_case(BASE, 594.5, forced=True)
    assert case["name"] == "k-tiny-600@594.5-force"
    argv = ab_run.decode_argv(case, Path("/runs/x"))
    assert "--dpi" not in argv
    assert argv[argv.index("--dpi-force") + 1] == "594.5"
    assert run.parse_derived_name(case["name"]) == ("k-tiny-600", 594.5,
                                                    True)
    assert run.parse_derived_name("k-tiny-600@594.50") is None
    assert run.parse_derived_name("k-tiny-600") is None


def test_a_case_with_two_captures_and_a_repeated_dpi_are_refused():
    with pytest.raises(SystemExit, match="exactly one"):
        run.derive_case(TWO_CAPTURES, 600.0, forced=False)
    with pytest.raises(SystemExit, match="twice"):
        run.derive_cases(BASE, [594.0, 594.0], forced=False)


def test_the_command_hands_the_derived_cases_to_mapping_ab_s_loop(
        tmp_path, monkeypatch):
    seen: dict[str, Any] = {}

    def fake(tree: Path, label: str, cases: tuple[dict[str, Any], ...],
             timeout_min: float, workers: int) -> int:
        seen.update(tree=tree, label=label, cases=cases,
                    timeout_min=timeout_min, workers=workers)
        return 0

    monkeypatch.setattr(ab_run, "decode_case_list", fake)
    monkeypatch.setattr(_common, "load_cases", lambda: (BASE,))
    monkeypatch.setattr(_common, "AB_ROOT", tmp_path)
    assert run.main(["decode", "--tree", "/trees/t", "--label", LABEL,
                     "--case", BASE["name"], "--dpi", "600", "582"]) == 0
    assert [case["name"] for case in seen["cases"]] == [
        "k-tiny-600@600", "k-tiny-600@582"]
    assert seen["timeout_min"] == run.DEFAULT_TIMEOUT_MIN == 6.0
    assert seen["workers"] == ab_run.WORKERS
    assert run.read_ladder(LABEL, tmp_path) == [
        "k-tiny-600@582", "k-tiny-600@600"]
    assert run.main(["decode", "--tree", "/trees/t", "--label", LABEL,
                     "--case", BASE["name"], "--dpi", "570",
                     "--workers", "1"]) == 0
    assert seen["timeout_min"] == 48.0, "one worker, eight times as long"
    assert run.read_ladder(LABEL, tmp_path) == [
        "k-tiny-600@570", "k-tiny-600@582", "k-tiny-600@600"]


def test_mapping_ab_s_decode_hands_its_selected_cases_to_the_same_loop(
        monkeypatch):
    seen: dict[str, Any] = {}
    monkeypatch.setattr(ab_run, "decode_case_list",
                        lambda *args: seen.update(args=args) or 0)
    monkeypatch.setattr(_common, "load_cases", lambda: (BASE, TWO_CAPTURES))
    assert ab_run.main(["decode", "--tree", "/trees/t", "--label",
                        LABEL, "--case", TWO_CAPTURES["name"]]) == 0
    assert seen["args"] == (Path("/trees/t"), LABEL, (TWO_CAPTURES,),
                            ab_run.DEFAULT_TIMEOUT_MIN, ab_run.WORKERS)


def _placement(level_index: int, route: str, ordinal: int) -> data.Placement:
    return data.Placement(
        window_id=(CAPTURE_ID, level_index, 0, (0, 200 * ordinal, 200,
                                                200 * ordinal + 200)),
        capture_id=CAPTURE_ID, level_index=level_index, region_index=0,
        patch_ordinal=ordinal, page=0, rot_k=0, page_origin_yx=(5, 7),
        native_affine=AFFINE, pitch_px=3.0, route=route,
        local_cells_yx=np.asarray([[0, 0], [9, 11]], np.int16))


def _certificate() -> data.Certificate:
    return data.Certificate(page=0, ty=1, tx=2, stream_id="main",
                            user_bits=np.zeros(8, np.uint8),
                            source="tiles.scan")


def _event(kind: str, **fields: Any) -> str:
    return json.dumps({"type": kind, **fields})


def _folder(root: Path, declared: float, *, closed: bool) -> None:
    case = run.derive_case(BASE, declared, forced=False)
    folder = _common.case_dir(LABEL, case["name"], root)
    run_dir = folder / f"{_common.RUN_DIR_BASE}.1"
    run_dir.mkdir(parents=True)
    (folder / _common.RUN_RECORD).write_text(json.dumps(
        {"argv": ab_run.decode_argv(case, folder), "exit_code":
         0 if closed else 130, "wall_s": 30.0 if closed else 360.0,
         "cpu_s": 100.0, "stopped": "" if closed else
         "stopped after 6 min: SIGINT",
         "payload_sha256": EXPECTED if closed else None,
         "expected_payload_sha256": EXPECTED}))
    (run_dir / "report.json").write_text(json.dumps(
        {"run_done": {"status": "verified" if closed else "open",
                      "certified": 770 if closed else 0}}))
    survey = (_event("SurveyDone", capture=CAPTURE_ID, n_regions=1,
                     regions=[{"region_index": 0, "pitch_px": 3.01}],
                     pitch_class="1/200") if closed else
              _event("SurveyDone", capture=CAPTURE_ID, n_regions=1,
                     regions=[{"region_index": 0, "pitch_px": 2.97}],
                     pitch_class=None))
    lines = [_event("RunOpen", pitch_in=0.005),
             _event("CaptureOpen", capture=CAPTURE_ID, dpi=declared,
                    levels_ppc=["2", run.dpi_token(declared / 200)]),
             survey]
    if not closed:
        lines.append(_event("SurveyPitchFallback", capture=CAPTURE_ID,
                            declared_pitch_in="1/200", pitch_px=2.97,
                            n_regions=1, cause="tie or no snap"))
    lines += [_event("WindowSettled", capture=CAPTURE_ID, level_index=1,
                     region_index=0, extent_cells=[0, 0, 200, 200],
                     state="pose_refused")] * (1 if closed else 3)
    (run_dir / "events.jsonl").write_text("\n".join(lines) + "\n")
    facts = ((_placement(1, "chain", 0), _placement(1, "word", 1),
              _placement(1, "chain", 2), _certificate()) if closed
             else (_certificate(),))
    snapshot.write(run_dir / snapshot.NAME, facts)


def _rows(root: Path) -> dict[str, dict[str, Any]]:
    _folder(root, 600.0, closed=True)
    _folder(root, 594.0, closed=False)
    _common.case_dir(LABEL, "k-tiny-600@570", root).mkdir()
    _common.case_dir(LABEL, "not-a-derived-case", root).mkdir()
    run.record_ladder(LABEL, (run.derive_case(BASE, 660.0, False),), root)
    rows = summarise.summarise(LABEL, None, root, (BASE,))
    return {row["case"]: row for row in rows}


def test_the_summary_reads_a_closed_a_stopped_and_an_unrun_case(tmp_path):
    rows = _rows(tmp_path)
    assert list(rows) == ["k-tiny-600@570", "k-tiny-600@594",
                          "k-tiny-600@600", "k-tiny-600@660"], (
        "sorted by declared dpi")
    unrun = rows["k-tiny-600@570"]
    assert unrun["run"] is False and unrun["ratio_pct"] == 95.0
    assert rows["k-tiny-600@660"]["why"] == "no folder", (
        "a ladder dpi whose decode never started")
    closed = rows["k-tiny-600@600"]
    assert (closed["status"], closed["certificates"],
            closed["payload_expected"], closed["timed_out"]) == (
        "verified", 770, True, False)
    assert closed["placements"] == 3
    assert closed["placements_per_level"] == [
        {"index": 0, "scale": "3/2", "placements": 0},
        {"index": 1, "scale": "1", "placements": 3}]
    assert closed["placements_per_route"] == {"chain": 2, "word": 1}
    assert closed["survey"] == {"pitch_px": 3.01, "source": "voted 1/200 in"}
    assert closed["declared_pitch_px"] == 3.0
    assert closed["affine_pitch_px_median"] == pytest.approx(
        float(np.hypot(3.0, 0.03)))
    assert closed["affine_over_declared"] == pytest.approx(
        float(np.hypot(3.0, 0.03)) / 3.0)
    stopped = rows["k-tiny-600@594"]
    assert stopped["ratio_pct"] == pytest.approx(99.0)
    assert (stopped["status"], stopped["payload_expected"],
            stopped["timed_out"], stopped["placements"]) == (
        "open", False, True, 0)
    assert stopped["affine_pitch_px_median"] is None
    assert stopped["windows_settled"] == {"pose_refused": 3}
    assert stopped["survey"] == {"pitch_px": None,
                                 "source": "no vote: tie or no snap"}
    assert stopped["declared_pitch_px"] == pytest.approx(2.97)


def test_the_table_and_the_json_are_written_and_nothing_gates(
        tmp_path, monkeypatch, capsys):
    _rows(tmp_path)
    monkeypatch.setattr(_common, "load_cases", lambda: (BASE,))
    assert summarise.main([LABEL, "--root", str(tmp_path)]) == 0
    text = capsys.readouterr().out
    assert "k-tiny-600@570" in text and "not run" in text
    assert "levels: 0 (scale 3/2) 0, 1 (scale 1) 3" in text
    written = json.loads((tmp_path / LABEL / "scale_tolerance.json")
                         .read_text())
    assert [row["case"] for row in written["rows"]][-2:] == [
        "k-tiny-600@600", "k-tiny-600@660"]


def test_an_unknown_case_is_refused_and_a_crash_shows_its_last_line(
        tmp_path):
    _folder(tmp_path, 600.0, closed=True)
    with pytest.raises(SystemExit, match="unknown case"):
        summarise.summarise(LABEL, "no-such-case", tmp_path, (BASE,))
    assert not list((tmp_path / LABEL).glob("scale_tolerance*.json"))
    folder = _common.case_dir(LABEL, "k-tiny-600@600", tmp_path)
    (folder / f"{_common.RUN_DIR_BASE}.1" / "report.json").unlink()
    (folder / "decode.log").write_text(
        "argv: x\nValueError: survey vote coarser than the row\n\n"
        "exit 1 after 3.0 s wall, 9.0 cpu-s\n")
    row = summarise.summarise(LABEL, None, tmp_path, (BASE,))[0]
    assert row["missing"] == ["report.json"]
    assert row["last_log_line"] == (
        "ValueError: survey vote coarser than the row")
    assert "last line of decode.log: ValueError" in summarise.table(
        LABEL, [row])


def test_a_folder_whose_decode_declared_another_dpi_is_refused(tmp_path):
    _folder(tmp_path, 600.0, closed=True)
    source = _common.case_dir(LABEL, "k-tiny-600@600", tmp_path)
    source.rename(source.with_name("k-tiny-600@601"))
    with pytest.raises(ValueError, match="declared"):
        summarise.summarise(LABEL, None, tmp_path, (BASE,))
