"""test_make_c_write.py -- stage3/make_c.py's write, log and forms rules (2026-11-09), fast: no search runs.

1. write_rule: with the record's source the output replaces c.py only on fewer bits; with another
   source it is written whatever its bits, the verdict saying "source changed"; with no record (a cold
   build; since 2026-11-10) the bits rule decides and the verdict says "(no record)"; equal texts write
   nothing either way; --dry says "would be written".
2. open_log: each run logs to make_c-<RUN>.log with make_c.log a symlink to it; a make_c.log that is a
   file (a run from before) is kept as make_c-<its run>.log, its run from make_c.json's run_start or
   the file's mtime; a symlink is replaced and the log it named stays.
3. land: make_c.json is written before c.py is replaced (a kill between them leaves the record ahead
   of the text, which status.py flags); without a text only the record is written.
4. calibration_checked says what the minifier's calibration checked, the form or its length only.
5. FORMS is forms/<RUN>/ (one folder per run).

Run: PYTHONPATH=src:. env/bin/python -m pytest -n 0 bootstrap/stage3/test_make_c_write.py"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from pathlib import Path
from types import ModuleType

import pytest

HERE = Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def mc() -> ModuleType:
    argv = sys.argv
    sys.argv = ["make_c.py"]                       # make_c parses its flags at import
    try:
        spec = importlib.util.spec_from_file_location("make_c_write_rule", HERE / "make_c.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    return m


REC = {"readable": {"sha256": "a" * 64}}


def test_write_rule_same_source(mc: ModuleType) -> None:
    r = mc.write_rule("new", "old", 90.0, 100.0, "a" * 64, REC)
    assert r == dict(write=True, source_changed=False, record_sha256="a" * 64, verdict="written")
    r = mc.write_rule("new", "old", 110.0, 100.0, "a" * 64, REC)
    assert not r["write"] and r["verdict"] == "tree kept" and not r["source_changed"]
    r = mc.write_rule("new", "old", 100.0, 100.0, "a" * 64, REC)            # a tie keeps the tree's
    assert not r["write"] and r["verdict"] == "tree kept"
    r = mc.write_rule("same", "same", 100.0, 100.0, "a" * 64, REC)
    assert not r["write"] and r["verdict"] == "identical"
    r = mc.write_rule("new", "old", 90.0, 100.0, "a" * 64, REC, dry=True)
    assert r["write"] and r["verdict"].startswith("would be written (--dry")


def test_write_rule_source_changed(mc: ModuleType) -> None:
    r = mc.write_rule("new", "old", 120.0, 100.0, "b" * 64, REC)           # another source: larger, still written
    assert r["write"] and r["source_changed"] and r["verdict"] == "written (source changed)"
    r = mc.write_rule("new", "old", 80.0, 100.0, "b" * 64, REC)
    assert r["write"] and r["verdict"] == "written (source changed)"
    r = mc.write_rule("new", "old", 120.0, 100.0, "b" * 64, REC, dry=True)
    assert r["write"] and "source changed" in r["verdict"] and "--dry" in r["verdict"]
    r = mc.write_rule("same", "same", 100.0, 100.0, "b" * 64, REC)         # equal texts: nothing to write
    assert not r["write"] and r["verdict"] == "identical" and r["source_changed"]


def test_write_rule_no_record(mc: ModuleType) -> None:
    """Since 2026-11-10 (the cold round's first make_c): with no make_c.json nothing says the source
    changed, so the bits rule decides and the verdict says so; a record without a readable entry is the
    bits rule too, unmarked."""
    r = mc.write_rule("new", "old", 120.0, 100.0, "b" * 64, None)          # larger: kept
    assert not r["write"] and not r["source_changed"] and r["verdict"] == "tree kept (no record)"
    assert r["record_sha256"] is None
    r = mc.write_rule("new", "old", 80.0, 100.0, "b" * 64, None)           # smaller: written
    assert r["write"] and not r["source_changed"] and r["verdict"] == "written (no record)"
    r = mc.write_rule("new", "old", 80.0, 100.0, "b" * 64, None, dry=True)
    assert r["write"] and r["verdict"] == "would be written (no record) (--dry: nothing written to stage3/)"
    assert mc.write_rule("same", "same", 100.0, 100.0, "b" * 64, None)["verdict"] == "identical"
    r = mc.write_rule("new", "old", 120.0, 100.0, "b" * 64, {})            # a record without readable
    assert not r["write"] and not r["source_changed"] and r["verdict"] == "tree kept"
    assert mc.write_rule("new", "old", 80.0, 100.0, "b" * 64, {})["verdict"] == "written"


def test_open_log_keeps_the_previous(mc: ModuleType, tmp_path: Path) -> None:
    b = tmp_path / "stage3"
    p1 = mc.open_log(b, "20261109-100000")         # no log before: just the link
    assert p1 == b / "make_c-20261109-100000.log" and os.readlink(b / "make_c.log") == p1.name
    p1.write_text("run 1\n")
    p2 = mc.open_log(b, "20261109-110000")         # a link before: replaced, its log stays
    assert os.readlink(b / "make_c.log") == p2.name and p1.read_text() == "run 1\n"
    (b / "make_c.log").unlink()                    # a file from a run before this rule
    (b / "make_c.log").write_text("old run\n")
    (b / "make_c.json").write_text(json.dumps({"run_start": "20261108-090000"}))
    mc.open_log(b, "20261109-120000")
    assert (b / "make_c-20261108-090000.log").read_text() == "old run\n"
    (b / "make_c.log").unlink()
    (b / "make_c.log").write_text("older run\n")   # no run_start: the file's mtime names it
    (b / "make_c.json").write_text("{}")
    t = time.mktime((2026, 11, 7, 8, 30, 0, 0, 0, -1))
    os.utime(b / "make_c.log", (t, t))
    mc.open_log(b, "20261109-130000")
    assert (b / "make_c-20261107-083000.log").read_text() == "older run\n"
    (b / "make_c.log").unlink()
    (b / "make_c.log").write_text("again\n")       # a name already taken gets -2
    (b / "make_c.json").write_text(json.dumps({"run_start": "20261108-090000"}))
    mc.open_log(b, "20261109-140000")
    assert (b / "make_c-20261108-090000-2.log").read_text() == "again\n"
    assert (b / "make_c-20261108-090000.log").read_text() == "old run\n"


def test_land_writes_the_record_first(mc: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out, rj = tmp_path / "c.py", tmp_path / "make_c.json"
    out.write_text("old c.py\n")
    order = []
    real = os.replace

    def spy(src: str | Path, dst: str | Path) -> None:
        order.append(Path(dst).name)
        if Path(dst) == out:                       # c.py is replaced only after the record is on disk
            assert json.loads(rj.read_text())["c_py"]["sha256"] == "pending"
        real(src, dst)

    monkeypatch.setattr(mc.os, "replace", spy)
    mc.land(rj, {"c_py": {"sha256": "pending"}, "verdict": "written"}, out, "new c.py\n")
    assert order == ["make_c.json", "c.py"] and out.read_text() == "new c.py\n"
    assert not list(tmp_path.glob(".c.py.make_c-tmp")) and not list(tmp_path.glob("*.tmp"))
    order.clear()
    mc.land(rj, {"c_py": {"sha256": "kept"}, "verdict": "tree kept"}, out, None)
    assert order == ["make_c.json"] and out.read_text() == "new c.py\n"


def test_calibration_checked_and_forms(mc: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mc, "RECORD_MING", tmp_path / "absent.py")
    assert mc.calibration_checked().startswith("its length only")
    f = tmp_path / "ming.py"
    f.write_text("x")
    monkeypatch.setattr(mc, "RECORD_MING", f)
    assert mc.calibration_checked() == "== the record's form, byte for byte"
    assert mc.FORMS.parent.name == "forms" and mc.FORMS.name == mc.RUN
    assert len(mc.RUN) == 15 and mc.RUN[8] == "-"
