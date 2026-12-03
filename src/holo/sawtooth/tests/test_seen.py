"""The sawtooth command with a decode's snapshot (`holo.sawtooth.seen`, `readback`, `resume`,
`certified`; SAWTOOTH-TRUTH-2026-11-27 section 3.9) on hand-built facts and stand-in scans, no
render and no decode: the inputs and the refusals that stay, the snapshot to resume from, the
read-back's three counts, the next step's lines, and whole runs of the command on stand-in scans
whose tiles a stand-in reader reads on a planted lattice (`_seen_support.fake_read_job`): several
scans, one with no placement, a snapshot with no certificate, `--list` as the blind source, and
`--workers`.  The rules of the file are `test_replaced`'s; the end-to-end cases on the stepped
pages `test_seen_e2e`'s and `test_seen_pages`'."""
from __future__ import annotations

import contextlib
import io
import shlex
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import data, snapshot
from holo.receiver.format import identity
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_facts as facts
from holo.sawtooth import __main__ as command
from holo.sawtooth import certified, readback, resume, seen
from holo.sawtooth.tests import _seen_support as hand

OTHER_CAPTURE = "beef" * 16
ROW = identity.resolve_format_ref(facts.FORMAT_REF)
#: The stand-in page (c3-k at 1200 dpi: 448 cells of 4 px a side, k = 3): row lines at cells
#: 100 and 250, a column line at 150.
PAGE_Y = hand.Lattice(n=448, cell_px=4.0, k=3, lines=((100, 1, 1), (250, 1, 1)))
PAGE_X = hand.Lattice(n=448, cell_px=4.0, k=3, lines=((150, 1, 1),))


# ------------------------------------------------------------------ the inputs
def test_the_inputs_are_the_scan_s_placements_and_every_certificate_on_their_pages():
    held = [facts.placement(page=1), facts.placement(wid=(OTHER_CAPTURE, 0, 0, facts.EXTENT),
                                                     page=0),
            facts.certificate(page=1, tx=2), facts.certificate(page=0), facts.survey()]
    placements, certificates = seen.inputs_of(facts.CAPTURE_ID, held)
    assert [p.page for p in placements] == [1]
    assert list(certificates) == [(1, 0, 2, "main")]
    assert seen.inputs_of("0" * 64, held) == ((), {})


def _scan(level_index: int = 0) -> hand.StandIn:
    scan = hand.stand_in()
    level = replace(scan.capture.levels[0], index=level_index)
    return replace(scan, capture=replace(scan.capture, levels=(level,)))


def _survey(regions=None) -> data.CaptureSurvey:
    return data.CaptureSurvey(capture_id=facts.CAPTURE_ID,
                              regions=hand.stand_in().regions if regions is None else regions,
                              pitch_class=Fraction(1, 300), pitch_px=4.0)


def test_a_scan_held_to_its_decode_passes():
    steps = facts.steps_fact(facts.CAPTURE_ID, 3, hand.stand_in().regions,
                             facts.step_axis(), facts.step_axis())
    seen.check_scan(_scan(), [_survey(), steps, facts.placement()], 3, "facts.npz")


@pytest.mark.parametrize("held, named", [
    (lambda: [facts.steps_fact(facts.CAPTURE_ID, 4, hand.stand_in().regions, facts.step_axis(),
                               facts.step_axis())],
     r"facts\.npz: the CaptureSteps of scan\.tiff holds k = 4 dots a cell, not the format's 3"),
    (lambda: [_survey((hand.region(0, (0, 32)),))],
     r"facts\.npz: the decode's survey of scan\.tiff names the regions .* declare the scan as "
     r"its decode declared it"),
    (lambda: [facts.steps_fact(facts.CAPTURE_ID, 3, (hand.region(0, (0, 32)),),
                               facts.step_axis(), facts.step_axis())],
     r"region 0 .* is not the survey's .*measure the scan again with the decode's declared "
     r"values"),
    (lambda: [facts.placement(wid=(facts.CAPTURE_ID, 1, 0, facts.EXTENT))],
     r"facts\.npz: placements of scan\.tiff at levels \[1\], which the scan's ladder"),
], ids=["k", "survey", "line-list-regions", "level"])
def test_a_scan_declared_otherwise_than_its_decode_is_refused_by_name(held, named):
    with pytest.raises(ValueError, match=named):
        seen.check_scan(_scan(), held(), 3, "facts.npz")


# ------------------------------------------------------- the snapshot to resume from
def _other(fact: object) -> object:
    return replace(fact, capture_id=OTHER_CAPTURE,
                   **({"window_id": (OTHER_CAPTURE, *fact.window_id[1:])}
                      if hasattr(fact, "window_id") else {}))


def _snapshot_facts() -> list:
    """A decode's facts, out of collect's order: this capture's and another capture's profile,
    survey, window, seed and placement, a context outcome, a page field, two certificates and an
    evidence revision."""
    ours = [facts.placement(), facts.window(), facts.capture_steps(), facts.survey(),
            facts.lattice_seed()]
    return [facts.certificate(tx=1), *ours, facts.ctx_outcome(), facts.plane_field(),
            facts.certificate(tx=0), facts.evidence_revision(), *(_other(f) for f in ours)]


def test_the_resume_drops_the_capture_s_placements_and_profile_and_keeps_every_other_fact():
    held = _snapshot_facts()
    kept = resume.resume_facts(held, facts.CAPTURE_ID)
    gone = [fact for fact in held if isinstance(fact, resume.DROPPED)
            and fact.capture_id == facts.CAPTURE_ID]
    assert len(gone) == 2
    assert {id(fact) for fact in kept} == {id(fact) for fact in held} - {id(f) for f in gone}
    assert sum(isinstance(fact, resume.DROPPED) and fact.capture_id == OTHER_CAPTURE
               for fact in kept) == 2
    families = [snapshot.FAMILIES.index(type(fact)) for fact in kept]
    assert families == sorted(families)
    certificates = [(fact.page, fact.ty, fact.tx) for fact in kept
                    if isinstance(fact, data.Certificate)]
    assert certificates == [(0, 0, 0), (0, 0, 1)]
    windows = [fact.capture_id for fact in kept if isinstance(fact, data.Window)]
    assert windows == [facts.CAPTURE_ID, OTHER_CAPTURE]


def test_the_resume_is_written_read_back_and_compared_fact_by_fact(tmp_path, monkeypatch):
    kept = resume.resume_facts(_snapshot_facts(), facts.CAPTURE_ID)
    path = tmp_path / "resume.facts.npz"
    resume.write_resume(path, kept)
    back = snapshot.read(path)
    assert len(back) == len(kept) and all(map(resume.same, kept, back))
    changed = tmp_path / "changed.facts.npz"
    original = snapshot.read
    monkeypatch.setattr(snapshot, "read", lambda p: tuple(
        replace(f, revision=f.revision + 1) if isinstance(f, data.EvidenceRevision) else f
        for f in original(p)))
    with pytest.raises(ValueError, match="did not read back as written"):
        resume.write_resume(changed, kept)
    assert not changed.exists()


def test_same_tells_floats_by_their_bits_and_arrays_by_their_dtype():
    assert resume.same(float("nan"), float("nan"))
    assert not resume.same(0.0, -0.0)
    assert not resume.same(np.zeros(2, np.int16), np.zeros(2, np.int64))
    assert not resume.same(1, True)


def test_a_fact_of_no_snapshot_family_is_refused():
    with pytest.raises(ValueError, match="AttemptFact is no snapshot family"):
        resume.collect_ordered([facts.attempt()])


# ------------------------------------------------------------------ the read-back
def _k3_file(*along: float) -> sawtooth_file.SawtoothFile:
    return hand.blind_file([(hand.flat(at), 1, 1) for at in along], k=3, cell_px=4.0, dpi=1200.0)


@pytest.mark.parametrize("along, counts", [
    ((84.0,), {"agree": 1, "differ": 0, "refused": 0}),
    ((88.0,), {"agree": 0, "differ": 1, "refused": 0}),
    ((84.0, 84.5), {"agree": 0, "differ": 0, "refused": 1})],
    ids=["agrees", "differs", "refused"])
def test_the_read_back_counts_the_windows_that_agree_differ_and_are_refused(along, counts):
    """The placement's window (64 cells of 4 px from px 0) reads the file's row line at 84 px as
    cell 20, which the call holds: it agrees; at 88 px as cell 21: it differs, naming both; two
    lines on cell 20: the mapping refuses the window."""
    call = hand.pooled([hand.axis_call([(20, 1, 1)], n=448)])
    back = readback.read_back(_k3_file(*along), [facts.placement()], hand.stand_in(), ROW, call)
    assert back.counts() == counts
    if counts["differ"]:
        (differ,) = back.differ
        assert differ["rows"] == {"called_not_assigned": [(20, 1, 1)],
                                  "assigned_not_called": [(21, 1, 1)]}
        assert differ["window"] == [0, 0, 0, 0, 64, 64]
    if counts["refused"]:
        assert "two lines assigned to one cell" in back.refused[0]["why"]


def test_the_read_back_compares_on_sighted_indices_alone():
    """A line the file holds at a blind index of the call is no difference."""
    call = hand.pooled([hand.axis_call(n=448, blind=((0, 2), (15, 25), (446, 448)))])
    back = readback.read_back(_k3_file(84.0), [facts.placement()], hand.stand_in(), ROW, call)
    assert back.counts() == {"agree": 1, "differ": 0, "refused": 0}


# ------------------------------------------------------------- the next step
def test_the_next_step_is_two_complete_decode_lines_naming_every_scan_and_file(tmp_path):
    scans = (seen.Declared(tmp_path / "a b.tiff", 1200.0, True),
             seen.Declared(tmp_path / "c.tiff", 600.5, False))
    resume_path, decode_path = seen.outputs(scans[0].path, tmp_path)
    assert (resume_path.name, decode_path.name) == ("a b.resume.facts.npz", "a b.decode")
    written = tuple(seen.Written(None, tmp_path / f"{name}.sawtooth.json", None, None, "", 0, 0)
                    for name in ("a b", "c"))
    outcome = seen.Outcome(written, resume_path, decode_path, 0)
    resumed, afresh = seen.decode_lines(scans, facts.FORMAT_REF, outcome)
    declared = [str(tmp_path / "a b.tiff"), str(tmp_path / "c.tiff"), "--dpi-force", "1200",
                "--dpi", "600.5", "--format", facts.FORMAT_REF,
                "--sawtooth", str(tmp_path / "a b.sawtooth.json"),
                "--sawtooth", str(tmp_path / "c.sawtooth.json")]
    out = ["--out", str(decode_path)]
    assert shlex.split(resumed) == [*declared, "--resume", str(resume_path), *out]
    assert shlex.split(afresh) == [*declared, *out]
    lines = seen.next_step(scans, facts.FORMAT_REF, outcome)
    assert lines == (lines[0], resumed, lines[2], afresh)
    assert lines[0].startswith("to continue a decode that did not finish")
    assert "a finished decode resumes finished and places no window" in lines[0]
    assert lines[2].startswith("to decode afresh under these files")
    others = seen.next_step(scans, facts.FORMAT_REF, replace(outcome, other_captures=2))
    assert others[0] == ("the snapshot holds facts of 2 other scans: give the decode those "
                         "scans, their declared values and their --sawtooth files as before "
                         "(this tool cannot name them)")


# --------------------------------------------- whole runs on stand-in scans
def _decode_facts(path: Path, with_placement: tuple[str, ...] = (facts.CAPTURE_ID,),
                  certificates: bool = True) -> Path:
    """A decode's snapshot: per capture of `with_placement` its survey, window and one
    placement over the whole page; every tile of page 0 certified (or none)."""
    held: list = []
    for capture_id in with_placement:
        placement = hand.whole_page_placement(capture_id)
        held += [replace(_survey(hand.stand_in(capture_id).regions), capture_id=capture_id),
                 replace(facts.window(placement.window_id), capture_id=capture_id), placement]
    if certificates:
        held += [facts.certificate(0, ty, tx) for ty in range(7) for tx in range(7)]
    snapshot.write(path, resume.collect_ordered(held))
    return path


def _blind(scan) -> sawtooth_file.SawtoothFile:
    return hand.blind_file(k=3, cell_px=4.0, dpi=1200.0, capture_id=scan.capture.capture_id,
                           name=scan.capture.path.name)


@pytest.fixture
def stand_ins(monkeypatch):
    """Stand-in scans a.tiff (this capture) and b.tiff (another), a stand-in tile reader on
    the planted page, and the blind file each scan gets; the blind sources called, recorded."""
    scans = {"a.tiff": hand.stand_in(facts.CAPTURE_ID, "a.tiff"),
             "b.tiff": hand.stand_in(OTHER_CAPTURE, "b.tiff")}
    monkeypatch.setattr(seen, "open_scan", lambda path, *_args: scans[Path(path).name])
    monkeypatch.setattr(certified, "read_job", hand.fake_read_job(PAGE_Y, PAGE_X))
    called: list[str] = []

    def blind(scan, _args):
        called.append(scan.capture.path.name)
        return _blind(scan)
    monkeypatch.setattr(command, "blind_file", blind)
    return called


def _run(argv: list[str]) -> tuple[int, list[str], str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = command.main(argv)
    return code, out.getvalue().splitlines(), err.getvalue()


def _argv(tmp_path: Path, facts_path: Path, *scans: str, workers: int = 1) -> list[str]:
    return [*scans, *(["--dpi", "1200"] * len(scans)), "--format", facts.FORMAT_REF,
            "--facts", str(facts_path), "--out", str(tmp_path / "out"),
            "--workers", str(workers)]


def test_several_scans_one_with_no_placement_give_one_file_each_and_one_snapshot(
        stand_ins, tmp_path):
    facts_path = _decode_facts(tmp_path / "decode.facts.npz")
    code, stdout, stderr = _run(_argv(tmp_path, facts_path, "a.tiff", "b.tiff"))
    assert code == 0, stderr
    out = tmp_path / "out"
    a = sawtooth_file.read(out / "a.sawtooth.json")
    b = sawtooth_file.read(out / "b.sawtooth.json")
    for name, lattice, cells in (("rows", PAGE_Y, (100, 250)), ("cols", PAGE_X, (150,))):
        found = [float(np.median(line.polyline[:, 1]))
                 for line in getattr(a.regions[0], name).lines]
        assert found == pytest.approx([lattice.end_px(cell) for cell in cells], abs=0.05)
    assert a.notes["truth"]["read_back"]["agree"] == 1
    assert sawtooth_file.to_text(b) == sawtooth_file.to_text(_blind(hand.stand_in(
        OTHER_CAPTURE, "b.tiff")))
    assert stand_ins == ["a.tiff", "b.tiff"]
    assert "seen: 49 tile-planes read (0 failed); rows lines 2 from the truth" in stdout[0]
    assert "read back: 1 windows agree, 0 differ, 0 refused" in stdout[0]
    assert seen.NO_PLACEMENT in stdout[1]
    assert stdout[2] == f"wrote {out / 'a.resume.facts.npz'}"
    kept = snapshot.read(out / "a.resume.facts.npz")
    assert not [f for f in kept if isinstance(f, (data.Placement, data.CaptureSteps))]
    assert len([f for f in kept if isinstance(f, data.Certificate)]) == 49
    resumed = shlex.split(stdout[-3])
    assert resumed[:2] == ["a.tiff", "b.tiff"]
    assert resumed[resumed.index("--sawtooth") + 1] == str(out / "a.sawtooth.json")
    assert str(out / "b.sawtooth.json") in resumed and str(out / "a.decode") in resumed


def test_a_snapshot_with_no_certificate_gives_the_blind_files_and_says_nothing_was_seen(
        stand_ins, tmp_path):
    facts_path = _decode_facts(tmp_path / "decode.facts.npz", certificates=False)
    code, stdout, stderr = _run(_argv(tmp_path, facts_path, "a.tiff"))
    assert code == 0, stderr
    assert seen.NO_CERTIFICATE in stdout[0]
    written = sawtooth_file.read(tmp_path / "out" / "a.sawtooth.json")
    assert sawtooth_file.to_text(written) == sawtooth_file.to_text(_blind(hand.stand_in(
        facts.CAPTURE_ID, "a.tiff")))


def test_a_list_with_facts_is_the_blind_source(monkeypatch, tmp_path):
    scan = hand.stand_in(facts.CAPTURE_ID, "a.tiff")
    monkeypatch.setattr(seen, "open_scan", lambda *_args: scan)
    monkeypatch.setattr(certified, "read_job", hand.fake_read_job(PAGE_Y, PAGE_X))
    monkeypatch.setattr(command.lists, "read_list", lambda path: {"read": str(path)})
    listed = []

    def from_list(held, opened, sign, name, workers):
        listed.append((held, opened is scan, sign, name, workers))
        return _blind(opened)
    monkeypatch.setattr(command.lists, "file_of_list", from_list)
    facts_path = _decode_facts(tmp_path / "decode.facts.npz")
    code, stdout, stderr = _run([*_argv(tmp_path, facts_path, "a.tiff", workers=2),
                                 "--list", str(tmp_path / "l.json"), "--list-sign", "loss"])
    assert code == 0, stderr
    assert listed == [({"read": str(tmp_path / "l.json")}, True, "loss", "l.json", 2)]
    assert "rows lines 2 from the truth" in stdout[0]


def test_any_count_of_workers_writes_the_same_bytes_and_reaches_the_tile_pool(
        stand_ins, tmp_path, monkeypatch):
    pools = []
    real = certified.ThreadPoolExecutor

    def pool(max_workers):
        pools.append(max_workers)
        return real(max_workers=max_workers)
    monkeypatch.setattr(certified, "ThreadPoolExecutor", pool)
    facts_path = _decode_facts(tmp_path / "decode.facts.npz")
    texts = []
    for workers in (1, 4):
        code, _stdout, stderr = _run(_argv(tmp_path / str(workers), facts_path, "a.tiff",
                                           workers=workers))
        assert code == 0, stderr
        texts.append((tmp_path / str(workers) / "out" / "a.sawtooth.json").read_bytes())
    assert texts[0] == texts[1]
    assert pools == [4]


def test_a_refusal_comes_before_anything_is_written(stand_ins, tmp_path):
    facts_path = tmp_path / "decode.facts.npz"
    snapshot.write(facts_path, resume.collect_ordered([
        hand.whole_page_placement(), facts.steps_fact(
            facts.CAPTURE_ID, 4, hand.stand_in().regions, facts.step_axis(),
            facts.step_axis())]))
    code, _stdout, stderr = _run(_argv(tmp_path, facts_path, "a.tiff"))
    assert code == 1 and "holds k = 4 dots a cell, not the format's 3" in stderr
    assert not (tmp_path / "out").exists()
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "a.resume.facts.npz").write_bytes(b"")
    code, _stdout, stderr = _run(_argv(tmp_path, facts_path, "a.tiff"))
    assert code == 1 and "refusing to overwrite" in stderr and stand_ins == []


def test_the_first_file_of_a_decode_is_no_input_any_more(capsys):
    with pytest.raises(SystemExit) as stopped:
        command.main(["a.tiff", "--dpi", "1200", "--format", facts.FORMAT_REF, "--facts",
                      "x.npz", "--sawtooth", "first.json"])
    assert stopped.value.code == 1
    assert "unrecognized arguments: --sawtooth first.json" in capsys.readouterr().err
