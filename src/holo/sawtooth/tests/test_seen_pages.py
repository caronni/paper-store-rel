"""The sawtooth command with a decode's snapshot end to end on the other stepped pages (slow,
`HOLO3_RUN_SLOW_TESTS=1`; SAWTOOTH-TRUTH-2026-11-27 section 3.9): steps-color-ds-rot1 (the
colour base at k = 3, the page turned a quarter and lying square to the scanner, two-dot lines,
joints on both scan axes), its twin tilted 4.5 mrad (steps-color-ds-rot1-tilt), and
steps-p-reg31 (the P base, CMY at k = 2, where a dot line is half a cell).  As on the K page
(`test_seen_e2e`): each page decoded at one worker under its truth file, under the command's own
blind file and under no file; the command run with each decode's snapshot and its file compared
with the planted list through cell indices (`_seen_e2e_support.score`), the planted lines and
nothing else on every sighted index and every planted joint at a sighted position and no other
(on the square page a joint told by its form may stand as a line of its whole dots at the cell
it cuts, the brief's 3.3); then a decode afresh under the written file verifies with at least as
many certificates.  One class a page, so the pages run on workers of their own; every decode is
a cache entry, its file named by its content.

steps-p-reg31 is out of the lanes (its decodes take about 40 s each); run it by hand with
`HOLO3_RUN_SLOW_TESTS=1 SAWTOOTH_RUN_BY_HAND=1 env/bin/python -m pytest src/holo/sawtooth/tests/test_seen_pages.py -q`.

PIN LEDGER -- the measured (`assert_measured`) pins of this module.
2026-11-27 (SAWTOOTH-TRUTH step C, the first run; each decode at one worker, every one verified):
steps-color-ds-rot1 decoded under its truth file, the command's blind file and no file, 81
certificates each, every decode's snapshot the same 81 tile-planes on 27 tiles; the command's
file the same from all three: on each page axis 380 of 640 cell indices sighted (rows 2-381,
cols 258-637), both axes untold (drift 0.04 cells); 12 and 15 planted lines on sighted indices,
all written at their cells but row line 228; the 4 sighted scan-column joints and the 3 sighted
scan-row joints written as one-dot lines at the cells they cut, told by their form; no line on
a sighted index that is not planted.  SQUARE_SHORT_OF_THE_LAW: row line 228 and the joint at
1472.5 px on it read as one joint of 3.68 px at 1470.9 px (the truth package's own known case,
test_truth_sims' ledger: there with every tile read, 3.5 px); and a joint of 1.08 to 1.12 px (0.56 dots,
3 bands, told by its form) at 2379.5 px, the END of cell 381, the last sighted index, beside the
planted row line 383 one index outside it.  The truth package's other known case (row line 538
and the joint at 3291.5 px) stands on blind indices in these decodes.  steps-color-ds-rot1-tilt:
the law holds under all three decodes (78, 82 and 78 certificates); under the truth file and no
file the scan-row joint at 2205.5 px is written as a one-dot line at cell 287, told by its form
on the three bands that read it.  Every window read back agrees on both pages; every decode
afresh under the written file verified with as many certificates.
2026-11-27 (step C, the fix round; no re-measure, the values of the first run's log):
steps-color-ds-rot1-tilt TILTED_AS_LINE, the planted joints the command writes as lines told by
their form: under the truth file and no file the scan-row joint at 2205.5 px as the page column
line (287, 1 dot, -1); under the blind file none."""
from __future__ import annotations

import json
import os

import pytest

from holo.receiver import snapshot
from holo.receiver.tests import _h3_sims_steps, _h3_steps_support, _h3_support
from holo.receiver.tests._h3_fixture_build import _sim_gate
from holo.sawtooth.tests import _seen_e2e_support as e2e

#: The switch of the pages run by hand only (the module doc).
BY_HAND_ENV = "SAWTOOTH_RUN_BY_HAND"


def _by_hand() -> bool:
    return os.environ.get(BY_HAND_ENV, "") not in ("", "0")


class _Page:
    """One page's cases; a subclass names the page and its base, and where the law does not
    hold on it, why (`LAW_FAILS`, the ledger)."""

    NAME: str = ""
    BASE: str = ""
    LAW_FAILS: str | None = None

    @pytest.fixture(scope="class")
    @classmethod
    def page(cls, sim_root, tmp_path_factory):
        _sim_gate(f"the stepped page {cls.NAME}")
        capture = _h3_sims_steps.capture_steps(
            _h3_steps_support.steps_group(cls.BASE, sim_root), cls.NAME)
        listed = _h3_sims_steps.load_lines(capture.tiff.parent, capture.name)
        return capture, listed, tmp_path_factory.mktemp(f"seen-{cls.NAME}")

    @pytest.fixture(scope="class")
    @classmethod
    def decodes(cls, page, decode_root):
        capture, _listed, root = page
        done: dict[str, tuple] = {}

        def get(source: str) -> tuple:
            if source not in done:
                done[source] = e2e.decode_of(source, capture, decode_root, root / source)
            return done[source]
        return get

    @pytest.fixture(scope="class")
    @classmethod
    def runs(cls, page, decodes):
        capture, _listed, root = page
        done: dict[str, tuple] = {}

        def get(source: str) -> tuple:
            if source not in done:
                record, _wall = decodes(source)
                out = root / f"{source}-out"
                file, stdout, wall = e2e.run_command(capture, out,
                                                     record.run_dir / snapshot.NAME)
                done[source] = (record, file, stdout, wall, out)
            return done[source]
        return get

    @pytest.mark.parametrize("source", e2e.SOURCES)
    def test_the_decode_verifies(self, source, page, decodes):
        capture, _listed, _root = page
        record, wall = decodes(source)
        assert record.exit_code == 0, record.stderr
        assert record.status == "verified"
        assert record.payload_sha256 == capture.payload_sha256
        print(f"{self.NAME} under {source}: {record.certified} certificates, "
              f"{record.wall_s:.1f} s" + ("" if wall is None
                                          else f"; blind command {wall:.1f} s"))

    @pytest.mark.parametrize("source", e2e.SOURCES)
    def test_the_written_file_gives_the_planted_lines_on_every_sighted_index(self, source,
                                                                             page, runs,
                                                                             request):
        if self.LAW_FAILS:
            request.applymarker(pytest.mark.xfail(strict=True, reason=self.LAW_FAILS))
        capture, listed, _root = page
        _record, file, stdout, wall, _out = runs(source)
        scored = e2e.score(file, listed, e2e.n_cells(capture))
        print(f"{self.NAME} under {source}: command {wall:.1f} s; {stdout[0]}")
        print(json.dumps({"tally": e2e.tally(file), "score": scored}, default=str))
        for name, part in scored["lines"].items():
            assert part["missing"] == [] and part["wrong"] == [], (name, part)

    @pytest.mark.parametrize("source", e2e.SOURCES)
    def test_the_written_file_gives_the_planted_joints_at_every_sighted_position(self, source,
                                                                                page, runs,
                                                                                request):
        if self.LAW_FAILS:
            request.applymarker(pytest.mark.xfail(strict=True, reason=self.LAW_FAILS))
        capture, listed, _root = page
        _record, file, _stdout, _wall, _out = runs(source)
        scored = e2e.score(file, listed, e2e.n_cells(capture))
        for name, part in scored["joints"].items():
            assert part["missed"] == [] and part["false"] == [], (name, part)

    @pytest.mark.parametrize("source", e2e.SOURCES)
    def test_a_decode_afresh_under_the_written_file_verifies_with_as_many_certificates(
            self, source, page, runs, decode_root):
        capture, _listed, _root = page
        record, _file, _stdout, _wall, out = runs(source)
        again = e2e.afresh(capture, source, out / f"{capture.tiff.stem}.sawtooth.json",
                           decode_root)
        assert again.exit_code == 0, again.stderr
        assert again.status == "verified"
        assert again.payload_sha256 == capture.payload_sha256
        print(f"{self.NAME} under {source}: {record.certified} certificates; afresh under the "
              f"written file {again.certified} ({again.wall_s:.1f} s)")
        assert again.certified >= record.certified


class TestTheSquareColourPage(_Page):
    NAME, BASE = "steps-color-ds-rot1", "color"
    LAW_FAILS = ("2026-11-27: row line 228 and the joint on it read as one joint, and a joint "
                 "of half a dot at the last sighted index beside the row line one index "
                 "outside it (the ledger)")
    #: What the command gives short of the law (the ledger): the planted lines on sighted
    #: indices not written, and the written joints at sighted positions no planted joint is
    #: (to the px).
    SQUARE_SHORT_OF_THE_LAW = {"missing": {"rows": ((228, 1, 1),), "cols": ()},
                               "false_joints_px": {"rows": (), "cols": (2380,)}}

    @pytest.mark.parametrize("source", e2e.SOURCES)
    def test_what_the_command_gives_short_of_the_law_is_the_measured(self, source, page, runs):
        capture, listed, _root = page
        _record, file, _stdout, _wall, _out = runs(source)
        scored = e2e.score(file, listed, e2e.n_cells(capture))
        found = {"missing": {name: tuple(tuple(line) for line in part["missing"])
                             for name, part in scored["lines"].items()},
                 "false_joints_px": {name: tuple(int(round(at)) for at, _size in part["false"])
                                     for name, part in scored["joints"].items()}}
        for name, part in scored["lines"].items():
            assert part["wrong"] == [], (name, part)
        for name, part in scored["joints"].items():
            assert part["missed"] == [], (name, part)
        print(f"{self.NAME} under {source}: joints written as lines "
              f"{ {name: part['as_line'] for name, part in scored['joints'].items()} }")
        _h3_support.assert_measured(f"{self.NAME} under {source}: short of the law", found,
                                    self.SQUARE_SHORT_OF_THE_LAW)


class TestTheTiltedColourPage(_Page):
    NAME, BASE = "steps-color-ds-rot1-tilt", "color"
    #: Per decode, per scan axis, the planted joints written as lines told by their form (the
    #: joint's capture position, the line's index, dots and sign), which the law accepts (the
    #: ledger).
    TILTED_AS_LINE = {"truth": {"rows": ((2205.5, (287, 1, -1)),), "cols": ()},
                      "blind": {"rows": (), "cols": ()},
                      "none": {"rows": ((2205.5, (287, 1, -1)),), "cols": ()}}

    @pytest.mark.parametrize("source", e2e.SOURCES)
    def test_the_joints_written_as_lines_are_the_measured(self, source, page, runs):
        capture, listed, _root = page
        _record, file, _stdout, _wall, _out = runs(source)
        scored = e2e.score(file, listed, e2e.n_cells(capture))
        found = {name: tuple(tuple(entry) for entry in part["as_line"])
                 for name, part in scored["joints"].items()}
        _h3_support.assert_measured(f"{self.NAME} under {source}: joints written as lines",
                                    found, self.TILTED_AS_LINE[source])


@pytest.mark.skipif(not _by_hand(), reason=f"steps-p-reg31 is run by hand: set {BY_HAND_ENV}=1")
class TestThePPage(_Page):
    NAME, BASE = "steps-p-reg31", "p"
