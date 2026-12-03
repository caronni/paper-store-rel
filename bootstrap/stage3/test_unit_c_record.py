"""test_unit_c_record.py -- stage3/unit_c.py without build/stage3/make_c.json (2026-11-09): m3_map gives
None, and main() stops at its start with exit 1 and "no make_c.json: the m3 map check needs a make_c run"
(a FileNotFoundError at the m3_map row before); --readable needs no record.  No close runs.

Run: PYTHONPATH=src:. env/bin/python -m pytest -n 0 bootstrap/stage3/test_unit_c_record.py"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

HERE = Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def uc() -> ModuleType:
    spec = importlib.util.spec_from_file_location("unit_c_record", HERE / "unit_c.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_m3_map_without_and_with_a_record(uc: ModuleType, tmp_path: Path) -> None:
    assert uc.m3_map(tmp_path / "make_c.json") is None
    have = hashlib.sha256((uc.HERE / "c.py").read_bytes()).hexdigest()
    mj = tmp_path / "make_c.json"
    mj.write_text(json.dumps({"m3": {"map": {"a": "b"}, "of_sha256": have}}))
    assert uc.m3_map(mj)["ok"] is True
    mj.write_text(json.dumps({"verdict": "identical"}))          # a record without m3: not ok, no KeyError
    assert uc.m3_map(mj)["ok"] is False


def test_main_without_a_record(uc: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                               capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr(uc, "MAKE_C_JSON", tmp_path / "make_c.json")
    monkeypatch.setattr(uc, "OUT", tmp_path / "unit")
    monkeypatch.setattr(sys, "argv", ["unit_c.py"])
    with pytest.raises(SystemExit) as e:
        uc.main()
    assert e.value.code == 1
    err = capsys.readouterr().err
    assert uc.NO_RECORD in err and "no make_c.json: the m3 map check needs a make_c run" in err
    assert "--readable" in err and not (tmp_path / "unit").exists()     # stopped before any check
