"""The sawtooth tool end to end (slow, `HOLO3_RUN_SLOW_TESTS=1`): the stepped K page measured by
the command and decoded from its file.

PIN LEDGER -- the measured (`assert_measured`) pins of this module.
2026-11-26 (SAWTOOTH-SPLIT step 2b): K_STEPPED_MEASURED_CERTIFICATES 48, steps-k-reg31 measured
by `sawtooth` (its file 6 and 4 lines, 8 and 10 joints on rows and columns, where 14 and 15 lines
and no joint are planted; the cells 6.000 px on both axes, the implied dpi 1200.0) and decoded at
one worker with `--sawtooth` (16.5 s, 9 placements): equal to the 48 of the decode from the page's
truth file (the receiver's test_h3_e2e_sims, K_STEPPED_SERIAL_CERTIFICATES) and of the `steps`
row's own decode it replaced.
"""
from __future__ import annotations

from holo.receiver import data, snapshot, store_folds_steps
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_fixture_build, _h3_support
from holo.sawtooth import __main__ as command

K_STEPPED_MEASURED_CERTIFICATES = 48


def test_a_stepped_k_page_decodes_from_its_measured_file(sim_k_steps_reg31, sim_k, decode_root,
                                                        tmp_path, capsys):
    """steps-k-reg31 (the receiver's `_h3_sims_steps`: one dot of every 31st cell dropped on
    both page axes, k = 3), whose empty schedule renders `sim_k` bit for bit: measured by
    `sawtooth` at the decode's own declaration, its file handed to a one-worker decode with
    `--sawtooth`.  The file's fact stands in the decode's snapshot; the decode verifies to the K
    sim's payload and certifies `K_STEPPED_MEASURED_CERTIFICATES`.  The request names a session
    path, so the decode is run here and never cached (`cache=False`)."""
    capture = sim_k_steps_reg31
    out = tmp_path / "files"
    assert command.main([str(capture.tiff), "--dpi", str(int(capture.dpi)), "--format",
                         capture.format_ref, "--out", str(out)]) == 0
    (line,) = capsys.readouterr().out.splitlines()
    path = out / f"{capture.tiff.stem}{command.SUFFIX}"
    file = sawtooth_file.read(path)
    assert file.capture.sha256 == capture.tiff_sha256
    # The argv names a per-session path (the file under tmp_path): no cache entry is ever hit.
    record = _h3_fixture_build._decode_once(
        "k-steps-reg31-sawtooth-w1", capture, decode_root, workers=1,
        extra_argv=("--sawtooth", str(path)), cache=False)
    assert record.exit_code == 0, record.stderr
    assert record.status == "verified"
    assert record.payload == sim_k.payload_data
    facts = snapshot.read(record.run_dir / snapshot.NAME)
    (profile,) = [fact for fact in facts if isinstance(fact, data.CaptureSteps)]
    assert store_folds_steps.profiles_equal(profile, sawtooth_file.to_fact(file))
    placements = [fact for fact in facts if isinstance(fact, data.Placement)]
    print(f"steps-k-reg31 from its measured file: {line}; {record.certified} certificates, "
          f"{len(placements)} placements, {record.wall_s:.1f} s; notes {file.notes}")
    _h3_support.assert_measured("stepped K serial certificates from a measured file",
                                record.certified, K_STEPPED_MEASURED_CERTIFICATES)
