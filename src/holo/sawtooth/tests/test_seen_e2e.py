"""The sawtooth command with a decode's snapshot end to end (slow, `HOLO3_RUN_SLOW_TESTS=1`;
SAWTOOTH-TRUTH-2026-11-27 section 3.9) on the receiver's stepped K page, steps-k-reg31 (one dot
of every 31st cell dropped on both page axes, k = 3; 14 row and 15 column lines planted, no
joint).  The page is decoded at one worker three ways (`_seen_e2e_support.SOURCES`): under its
truth file (the receiver's stepped case's own decode, `_h3_steps_support.truth_file_decode`),
under the command's own blind file, and under no file; the command is run with each decode's
snapshot, and its file is compared with the simulation's planted list through cell indices
(`_seen_e2e_support.score`): on every index the notes call sighted, the planted lines and
nothing else, with their dots and signs; what was blind is printed.  Then the fold-back: a
decode afresh under the written file verifies with at least as many certificates as the decode
it came from; a finished decode's snapshot resumes finished from the command's next step; and a
snapshot whose kept certificates cannot close the volume, read by the command and resumed with
its file, places windows, certifies and verifies.  The files the decodes read are named by
their content in the render cache, so each decode is one cache entry; only the resumed decodes,
whose snapshot is a session path, run uncached."""
from __future__ import annotations

import json

import pytest

from holo.receiver import data, snapshot, store_folds_steps
from holo.receiver.format import metadata
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_fixture_build, _h3_sims_steps
from holo.sawtooth import resume
from holo.sawtooth.tests import _seen_e2e_support as e2e


@pytest.fixture(scope="module")
def listed(sim_k_steps_reg31) -> dict:
    return _h3_sims_steps.load_lines(sim_k_steps_reg31.tiff.parent, sim_k_steps_reg31.name)


@pytest.fixture(scope="module")
def decodes(sim_k_steps_reg31, decode_root, tmp_path_factory):
    """Each source's decode once (`e2e.decode_of`), and the blind command's wall time."""
    done: dict[str, tuple] = {}

    def get(source: str) -> tuple:
        if source not in done:
            done[source] = e2e.decode_of(source, sim_k_steps_reg31, decode_root,
                                         tmp_path_factory.mktemp(f"seen-k-{source}"))
        return done[source]
    return get


@pytest.fixture(scope="module")
def runs(sim_k_steps_reg31, decodes, tmp_path_factory):
    """The command with each source's snapshot once: (decode record, file, stdout, wall, out)."""
    done: dict[str, tuple] = {}

    def get(source: str) -> tuple:
        if source not in done:
            record, _wall = decodes(source)
            out = tmp_path_factory.mktemp(f"seen-k-{source}-out")
            file, stdout, wall = e2e.run_command(sim_k_steps_reg31, out,
                                                 record.run_dir / snapshot.NAME)
            done[source] = (record, file, stdout, wall, out)
        return done[source]
    return get


@pytest.mark.parametrize("source", e2e.SOURCES)
def test_the_decode_verifies(source, decodes, sim_k_steps_reg31):
    record, wall = decodes(source)
    assert record.exit_code == 0, record.stderr
    assert record.status == "verified" and record.payload_sha256 == \
        sim_k_steps_reg31.payload_sha256
    print(f"steps-k-reg31 under {source}: {record.certified} certificates, "
          f"{record.wall_s:.1f} s" + ("" if wall is None else f"; blind command {wall:.1f} s"))


@pytest.mark.parametrize("source", e2e.SOURCES)
def test_the_written_file_gives_the_planted_lines_on_every_sighted_index(source, runs, listed,
                                                                         sim_k_steps_reg31):
    _record, file, stdout, wall, _out = runs(source)
    scored = e2e.score(file, listed, e2e.n_cells(sim_k_steps_reg31))
    print(f"steps-k-reg31 under {source}: command {wall:.1f} s; {stdout[0]}")
    print(json.dumps({"tally": e2e.tally(file), "score": scored}, default=str))
    for name, part in scored["lines"].items():
        assert part["missing"] == [] and part["wrong"] == [] and part["as_line"] == [], (
            name, part)
    for name, part in scored["joints"].items():
        assert part["missed"] == [] and part["false"] == [], (name, part)


@pytest.mark.parametrize("source", e2e.SOURCES)
def test_a_decode_afresh_under_the_written_file_verifies_with_as_many_certificates(
        source, runs, sim_k_steps_reg31, decode_root):
    record, _file, _stdout, _wall, out = runs(source)
    written = out / f"{sim_k_steps_reg31.tiff.stem}.sawtooth.json"
    again = e2e.afresh(sim_k_steps_reg31, source, written, decode_root)
    assert again.exit_code == 0, again.stderr
    assert again.status == "verified"
    assert again.payload_sha256 == sim_k_steps_reg31.payload_sha256
    print(f"steps-k-reg31 under {source}: {record.certified} certificates; afresh under the "
          f"written file {again.certified} ({again.wall_s:.1f} s)")
    assert again.certified >= record.certified


def test_a_finished_decode_s_snapshot_resumes_finished(runs, sim_k_steps_reg31, sim_k,
                                                        decode_root):
    """The command's next step is two complete argument lines: to continue (the scan, its
    declared value, the format, the written file, the snapshot and the decode's --out) and to
    decode afresh (the same without the snapshot).  Continued on the truth decode's snapshot,
    whose certificates close the volume, the decode verifies at its first consult and places no
    window (which the line's sentence says); its snapshot holds the written file's profile."""
    record, file, stdout, _wall, out = runs("truth")
    capture = sim_k_steps_reg31
    resume_path, decode_path = out / f"{capture.tiff.stem}.resume.facts.npz", \
        out / f"{capture.tiff.stem}.decode"
    resumed_args, afresh_args = e2e.next_lines(stdout)
    declared = [str(capture.tiff), "--dpi", str(int(capture.dpi)), "--format",
                capture.format_ref, "--sawtooth", str(out / f"{capture.tiff.stem}.sawtooth.json")]
    assert resumed_args == [*declared, "--resume", str(resume_path), "--out", str(decode_path)]
    assert afresh_args == [*declared, "--out", str(decode_path)]
    held = snapshot.read(resume_path)
    assert not [fact for fact in held if isinstance(fact, (data.Placement, data.CaptureSteps))]
    # The argv names per-session paths (the written file and snapshot): never cached.
    resumed = _h3_fixture_build._decode_once(
        "k-steps-reg31-seen-resumed-w1", capture, decode_root, workers=1,
        extra_argv=e2e.decode_argv(resumed_args), cache=False)
    assert resumed.exit_code == 0, resumed.stderr
    assert resumed.status == "verified" and resumed.payload == sim_k.payload_data
    facts = snapshot.read(resumed.run_dir / snapshot.NAME)
    (profile,) = [fact for fact in facts if isinstance(fact, data.CaptureSteps)]
    assert store_folds_steps.profiles_equal(profile, sawtooth_file.to_fact(file))
    placements = [fact for fact in facts if isinstance(fact, data.Placement)]
    print(f"resumed: {resumed.certified} certificates of {record.certified}, "
          f"{len(placements)} placements, {resumed.wall_s:.1f} s")
    assert placements == [] and resumed.certified == record.certified


def _certificate_key(fact: data.Certificate) -> tuple[int, int, int, str]:
    return (int(fact.page), int(fact.ty), int(fact.tx), str(fact.stream_id))


def test_the_fold_back_places_windows_certifies_and_verifies(decodes, sim_k_steps_reg31, sim_k,
                                                              decode_root, tmp_path):
    """The no-file decode's facts with every certificate past the first
    MIN_METADATA_EQUATIONS - 1 in key order dropped (a close needs that many distinct metadata
    equations, one a certificate, so the kept ones cannot close the volume); the command on
    that snapshot; and the decode resumed from its outputs with its file: it places windows,
    certifies what the snapshot lacked and verifies to the K sim's payload."""
    record, _wall = decodes("none")
    capture = sim_k_steps_reg31
    facts = snapshot.read(record.run_dir / snapshot.NAME)
    keys = sorted(_certificate_key(fact) for fact in facts
                  if isinstance(fact, data.Certificate))
    kept = set(keys[:metadata.MIN_METADATA_EQUATIONS - 1])
    assert len(kept) < metadata.MIN_METADATA_EQUATIONS <= len(keys)
    held = [fact for fact in facts if not isinstance(fact, data.Certificate)
            or _certificate_key(fact) in kept]
    dropped = tmp_path / "dropped.facts.npz"
    snapshot.write(dropped, resume.collect_ordered(held))
    file, stdout, _wall = e2e.run_command(capture, tmp_path / "out", dropped)
    print(f"{len(keys) - len(kept)} of {len(keys)} certificates dropped: {stdout[0]}")
    assert e2e.tally(file)["seen"]
    # The argv names per-session paths (the written file and snapshot): never cached.
    resumed = _h3_fixture_build._decode_once(
        "k-steps-reg31-seen-folded-w1", capture, decode_root, workers=1,
        extra_argv=e2e.decode_argv(e2e.next_lines(stdout)[0]), cache=False)
    assert resumed.exit_code == 0, resumed.stderr
    assert resumed.status == "verified" and resumed.payload == sim_k.payload_data
    after = snapshot.read(resumed.run_dir / snapshot.NAME)
    (profile,) = [fact for fact in after if isinstance(fact, data.CaptureSteps)]
    assert store_folds_steps.profiles_equal(profile, sawtooth_file.to_fact(file))
    placements = [fact for fact in after if isinstance(fact, data.Placement)]
    minted = {_certificate_key(fact) for fact in after
              if isinstance(fact, data.Certificate)} - kept
    print(f"folded: {resumed.certified} certificates ({len(minted)} new), {len(placements)} "
          f"placements, {resumed.wall_s:.1f} s")
    assert placements and minted
