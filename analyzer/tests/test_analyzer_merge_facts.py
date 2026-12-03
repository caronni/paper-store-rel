"""`analyzer.merge_facts`: other runs' certificates into one resume file.

Fabricated snapshots on a 10x10 colour row pin the contract (2026-11-13):
the base comes back verbatim and in order, the other snapshots'
certificates are APPENDED sorted by key, a key already held with the
same bits is skipped and counted, every refusal writes nothing, nothing
but certificates (and with `--fields` plane fields) leaves a source, and
a carried field enters the snapshot's fields slot at ordinal 1, where
the receiver's own fold uses it and gives it up to its first own solve
that publishes.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import data, engine, snapshot
from holo.receiver.format import identity

from analyzer import export_facts as export_mod
from analyzer import merge_facts as merge_mod

REF = "c3-cmy8-r0550x0550x0547@10x10"
ROW = identity.resolve_format_ref(REF)
GRID = tuple(ROW.tiles_yx)
NBITS = {s.stream_id: s.user_bits for s in ROW.streams}


def _bits(seed: int, stream: str = "C") -> np.ndarray:
    return np.random.default_rng(seed).integers(
        0, 2, NBITS[stream]).astype(np.uint8)


def _cert(page, ty, tx, stream, seed, source="tiles/scan", bits=None):
    return data.Certificate(
        page=page, ty=ty, tx=tx, stream_id=stream,
        user_bits=_bits(seed, stream) if bits is None else bits,
        source=source)


def _field(page, plane, ordinal=500, share=1.0, grid=GRID):
    support = np.zeros(grid, np.float64)
    flat = support.reshape(-1)
    flat[:int(round(share * flat.size))] = 3.0
    return data.PlaneField(
        page=page, plane=plane,
        delta_dots_xy=np.full(grid + (2,), 0.25 + plane, np.float64),
        support=support, uncertainty_dots=np.full(grid, 1.5),
        n_observations=40 + plane, n_captures=2, ordinal=ordinal)


def _seed(capture: str) -> data.LatticeSeed:
    return data.LatticeSeed(capture_id=capture, level_index=0,
                            region_index=0,
                            rows=np.arange(6, dtype=np.int64).reshape(3, 2),
                            support_cells=17, window_ordinal=2)


def _base(tmp_path: Path) -> tuple[Path, tuple]:
    """`collect`'s order: seed, the page-2 fields, certificates, revision."""
    facts = (
        _seed("aaaa"),
        _field(2, 0, ordinal=900), _field(2, 1, ordinal=900),
        _field(2, 2, ordinal=900),
        _cert(0, 0, 0, "C", 1),
        _cert(0, 1, 1, "Y", 2),
        data.EvidenceRevision(capture_id="aaaa", page=0, revision=77),
    )
    path = tmp_path / "base.npz"
    snapshot.write(path, facts)
    return path, facts


def _source(tmp_path: Path, name: str = "other.npz", facts=None) -> Path:
    """Another run: its own seed and revision, fields on pages 0 to 2,
    one key shared with the base, three new keys written out of order."""
    if facts is None:
        facts = (
            _seed("bbbb"),
            _field(0, 0), _field(0, 1), _field(0, 2),
            _field(1, 0, ordinal=7), _field(1, 1, ordinal=7),
            _field(1, 2, ordinal=7),
            _field(2, 0), _field(2, 1), _field(2, 2),
            _cert(1, 3, 3, "M", 13, source="analyzer/L0"),
            _cert(0, 0, 0, "C", 1, source="tiles/planek150"),
            _cert(0, 5, 2, "C", 12),
            _cert(1, 0, 9, "Y", 11, source="tiles/union"),
            data.EvidenceRevision(capture_id="bbbb", page=0, revision=3000),
        )
    path = tmp_path / name
    snapshot.write(path, facts)
    return path


def _merge(tmp_path, sources, out="merged.npz", **kwargs):
    base = tmp_path / "base.npz"
    if not base.exists():
        _base(tmp_path)
    kwargs.setdefault("format_ref", REF)
    return merge_mod.merge(base, sources, tmp_path / out, **kwargs)


def _names(facts):
    return [type(fact).__name__ for fact in facts]


# ------------------------------------------------------- the certificates

def test_the_base_is_kept_verbatim_and_new_certificates_appended_sorted(
        tmp_path):
    _path, base = _base(tmp_path)
    manifest = _merge(tmp_path, [_source(tmp_path)])
    back = snapshot.read(tmp_path / "merged.npz")
    assert export_mod.fact_digests(back[:len(base)]) == \
        export_mod.fact_digests(base)
    tail = back[len(base):]
    assert [merge_mod._key(cert) for cert in tail] == [
        (0, 5, 2, "C"), (1, 0, 9, "Y"), (1, 3, 3, "M")]
    assert [cert.source for cert in tail] == [
        "tiles/scan", "tiles/union", "analyzer/L0"]
    assert manifest["verified"]["base_is_prefix"] is True
    assert manifest["verified"]["n_certificates"] == 5
    assert (tmp_path / "merged.npz.manifest.json").exists()


def test_identical_bits_are_skipped_and_counted(tmp_path):
    manifest = _merge(tmp_path, [_source(tmp_path)])
    source = manifest["sources"][0]
    assert source["certificates"] == 4
    assert source["taken"] == 3
    assert source["shared_keys"] == source["already_there_same_bits"] == 1
    assert manifest["already_there_same_bits"] == 1
    back = snapshot.read(tmp_path / "merged.npz")
    # the base's own certificate stands, the source's spelling is not used
    held = [fact for fact in back if type(fact).__name__ == "Certificate"
            and merge_mod._key(fact) == (0, 0, 0, "C")]
    assert len(held) == 1 and held[0].source == "tiles/scan"


def test_a_conflict_is_refused_and_names_the_key_and_both_sources(tmp_path):
    other = _source(tmp_path, facts=(
        _cert(0, 0, 0, "C", 99, source="tiles/retry150"),
        _cert(0, 2, 2, "C", 5)))
    with pytest.raises(merge_mod.MergeError) as error:
        _merge(tmp_path, [other])
    text = str(error.value)
    assert "CONFLICT at (0, 0, 0, 'C')" in text
    assert "the base (tiles/scan)" in text and "tiles/retry150" in text
    assert str(other) in text
    assert not (tmp_path / "merged.npz").exists()


def test_a_conflict_between_two_sources_is_refused(tmp_path):
    first = _source(tmp_path, "a.npz", facts=(
        _cert(0, 0, 0, "C", 1), _cert(0, 7, 7, "M", 5, source="tiles/x")))
    second = _source(tmp_path, "b.npz", facts=(
        _cert(0, 7, 7, "M", 6, source="tiles/y"),))
    with pytest.raises(merge_mod.MergeError, match="tiles/x.*tiles/y"):
        _merge(tmp_path, [first, second])
    assert not (tmp_path / "merged.npz").exists()


@pytest.mark.parametrize("cert, kwargs, why", [
    (_cert(3, 0, 0, "C", 5), {"max_pages": 3}, "page 3 is outside"),
    (_cert(ROW.max_pages, 0, 0, "C", 5), {}, "from the format row"),
    (_cert(0, GRID[0], 0, "C", 5), {}, "outside the row's 10x10 grid"),
    (_cert(0, 0, GRID[1], "C", 5), {}, "outside the row's 10x10 grid"),
    (_cert(0, 4, 4, "K", 5, bits=_bits(5)), {}, "stream 'K'"),
    (_cert(0, 4, 4, "C", 5, bits=_bits(5)[:-1]), {}, "uint8"),
    (_cert(0, 4, 4, "C", 5, bits=_bits(5).astype(np.int64)), {}, "int64"),
])
def test_a_certificate_outside_the_volume_or_the_row_is_refused(
        tmp_path, cert, kwargs, why):
    other = _source(tmp_path, facts=(_cert(0, 0, 0, "C", 1), cert))
    with pytest.raises(merge_mod.MergeError, match=why):
        _merge(tmp_path, [other], **kwargs)
    assert not (tmp_path / "merged.npz").exists()


def test_a_base_that_does_not_fit_the_format_ref_is_refused(tmp_path):
    """The bit counts come from the row, so a wrong --format-ref shows on
    the base's own certificates before any source is read."""
    _base(tmp_path)
    other = _source(tmp_path)
    with pytest.raises(merge_mod.MergeError, match="names another format"):
        merge_mod.merge(tmp_path / "base.npz", [other],
                        tmp_path / "merged.npz",
                        format_ref="c3-cmy8-r0700x0700x0700@10x10")
    assert not (tmp_path / "merged.npz").exists()


def test_max_pages_beyond_the_rows_bound_is_refused(tmp_path):
    with pytest.raises(merge_mod.MergeError, match="page bound"):
        _merge(tmp_path, [_source(tmp_path)], max_pages=ROW.max_pages + 1)


@pytest.mark.parametrize("support", [-0.1, 1.5])
def test_a_min_support_outside_0_to_1_is_refused(tmp_path, support):
    with pytest.raises(merge_mod.MergeError, match="not a fraction"):
        _merge(tmp_path, [_source(tmp_path)], fields=True,
               fields_min_support=support)
    assert not (tmp_path / "merged.npz").exists()


def test_a_format_ref_that_does_not_resolve_is_refused(tmp_path):
    with pytest.raises(merge_mod.MergeError, match="does not resolve"):
        _merge(tmp_path, [_source(tmp_path)], format_ref="no-such-format")
    assert not (tmp_path / "merged.npz").exists()


def test_an_absent_base_or_source_is_refused(tmp_path):
    other = _source(tmp_path)
    with pytest.raises(merge_mod.MergeError, match="absent"):
        merge_mod.merge(tmp_path / "nobase.npz", [other],
                        tmp_path / "merged.npz", format_ref=REF)
    with pytest.raises(merge_mod.MergeError, match="absent"):
        _merge(tmp_path, [other, tmp_path / "nosource.npz"])
    assert not (tmp_path / "merged.npz").exists()


def test_an_empty_source_list_is_refused(tmp_path):
    with pytest.raises(merge_mod.MergeError, match="no --from"):
        _merge(tmp_path, [])
    assert not (tmp_path / "merged.npz").exists()


def test_a_failing_consistency_check_refuses(tmp_path, monkeypatch):
    close_mod = export_mod.close_mod
    monkeypatch.setattr(close_mod, "consistency",
                        lambda certs, row: {"ok": False,
                                            "reason": "rank fell"})
    with pytest.raises(merge_mod.MergeError, match="rank fell"):
        _merge(tmp_path, [_source(tmp_path)])
    assert not (tmp_path / "merged.npz").exists()

    def contradicts(certs, row):
        raise data.IntegrityError("metadata integrity failure: opposite")

    monkeypatch.setattr(close_mod, "consistency", contradicts)
    with pytest.raises(merge_mod.MergeError, match="not consistent.*opposite"):
        _merge(tmp_path, [_source(tmp_path)])
    assert not (tmp_path / "merged.npz").exists()


def test_an_out_that_exists_or_is_an_input_is_refused(tmp_path):
    other = _source(tmp_path)
    _base(tmp_path)
    with pytest.raises(merge_mod.MergeError, match="one of the inputs"):
        _merge(tmp_path, [other], out="other.npz")
    (tmp_path / "taken.npz").write_bytes(b"x")
    with pytest.raises(merge_mod.MergeError, match="exists"):
        _merge(tmp_path, [other], out="taken.npz")
    assert (tmp_path / "taken.npz").read_bytes() == b"x"


def test_a_source_sharing_no_key_is_refused_without_the_flag(tmp_path):
    lonely = _source(tmp_path, facts=(_cert(1, 1, 1, "M", 8),))
    with pytest.raises(merge_mod.MergeError) as error:
        _merge(tmp_path, [lonely])
    assert "--allow-no-overlap" in str(error.value)
    assert "names its volume" in str(error.value)
    assert not (tmp_path / "merged.npz").exists()
    manifest = _merge(tmp_path, [lonely], allow_no_overlap=True)
    assert manifest["added"] == 1
    assert manifest["sources"][0]["shared_keys"] == 0


def test_overlap_counts_what_came_before_including_earlier_sources(
        tmp_path):
    """The second source shares a key only with the FIRST source: that is
    overlap with what came before it."""
    first = _source(tmp_path, "a.npz", facts=(
        _cert(0, 0, 0, "C", 1), _cert(1, 2, 2, "Y", 4)))
    second = _source(tmp_path, "b.npz", facts=(
        _cert(1, 2, 2, "Y", 4), _cert(1, 6, 6, "M", 9)))
    manifest = _merge(tmp_path, [first, second])
    assert [s["shared_keys"] for s in manifest["sources"]] == [1, 1]
    assert [s["taken"] for s in manifest["sources"]] == [1, 1]


def test_no_non_certificate_fact_of_a_source_is_carried(tmp_path):
    _path, base = _base(tmp_path)
    manifest = _merge(tmp_path, [_source(tmp_path)])
    back = snapshot.read(tmp_path / "merged.npz")
    assert _names(back).count("LatticeSeed") == 1
    assert _names(back).count("EvidenceRevision") == 1
    assert _names(back).count("PlaneField") == 3
    assert all(getattr(fact, "capture_id", "aaaa") == "aaaa"
               for fact in back)
    assert manifest["sources"][0]["ignored_by_family"] == {
        "EvidenceRevision": 1, "LatticeSeed": 1, "PlaneField": 9}
    assert manifest["ignored_by_family"] == {
        "EvidenceRevision": 1, "LatticeSeed": 1, "PlaneField": 9}
    assert manifest["fields"]["carried"] == []


def test_dry_run_writes_nothing(tmp_path):
    manifest = _merge(tmp_path, [_source(tmp_path)], dry_run=True,
                      fields=True)
    assert manifest["dry_run"] is True and manifest["verified"] is None
    assert manifest["added"] == 3
    assert len(manifest["fields"]["carried"]) == 6
    assert not (tmp_path / "merged.npz").exists()
    assert not (tmp_path / "merged.npz.manifest.json").exists()


def test_the_manifests_counts(tmp_path):
    _merge(tmp_path, [_source(tmp_path)])
    manifest = json.loads(
        (tmp_path / "merged.npz.manifest.json").read_text())
    assert manifest["tool"] == "analyzer merge-facts"
    assert manifest["base"]["n_facts"] == 7
    assert manifest["base"]["n_certificates"] == 2
    assert manifest["base"]["sha256"] == export_mod.file_sha256(
        tmp_path / "base.npz")
    assert manifest["sources"][0]["n_facts"] == 15
    assert manifest["added"] == 3
    assert manifest["added_by_page"] == {"0": 1, "1": 2}
    assert manifest["added_by_stream"] == {"C": 1, "M": 1, "Y": 1}
    assert manifest["added_by_source_spelling"] == {
        "analyzer/L0": 1, "tiles/scan": 1, "tiles/union": 1}
    assert manifest["union_by_page"] == {"0": 3, "1": 2}
    assert manifest["union_by_stream"] == {"C": 2, "M": 1, "Y": 2}
    assert manifest["page_bound"] == {"pages": ROW.max_pages,
                                      "from": "format row"}
    assert manifest["consistency"]["ok"] is True
    assert manifest["output"]["n_facts"] == 10
    assert manifest["output"]["sha256"] == export_mod.file_sha256(
        tmp_path / "merged.npz")
    assert "timestamp" not in json.dumps(manifest)


# ------------------------------------------------------------- --fields

def test_fields_are_carried_at_ordinal_1_into_the_fields_slot(tmp_path):
    _path, base = _base(tmp_path)
    manifest = _merge(tmp_path, [_source(tmp_path)], fields=True)
    back = snapshot.read(tmp_path / "merged.npz")
    # seed, the base's three page-2 fields, then the six carried ones,
    # then the base's certificates and revision, then the new certificates
    assert _names(back) == (["LatticeSeed"] + ["PlaneField"] * 9
                            + ["Certificate"] * 2 + ["EvidenceRevision"]
                            + ["Certificate"] * 3)
    assert manifest["fields"]["slot"] == 4
    carried = back[4:10]
    assert [(f.page, f.plane, f.ordinal) for f in carried] == [
        (0, 0, 1), (0, 1, 1), (0, 2, 1), (1, 0, 1), (1, 1, 1), (1, 2, 1)]
    original = _field(1, 2, ordinal=7)
    assert np.array_equal(carried[5].delta_dots_xy, original.delta_dots_xy)
    assert np.array_equal(carried[5].support, original.support)
    assert carried[5].n_observations == original.n_observations
    # the base's facts, in order, around the slot
    assert export_mod.fact_digests(back[:4] + back[10:13]) == \
        export_mod.fact_digests(base)
    assert manifest["verified"]["fields_inserted"] == 6
    assert manifest["verified"]["base_is_prefix"] is False
    record = manifest["fields"]["carried"][3]
    assert record == {"page": 1, "plane": 0, "source": str(tmp_path /
                                                           "other.npz"),
                      "original_ordinal": 7, "support_share": 1.0,
                      "median_uncertainty_dots": 1.5, "n_observations": 40,
                      "n_captures": 2}


def test_a_base_pages_own_fields_are_kept(tmp_path):
    manifest = _merge(tmp_path, [_source(tmp_path)], fields=True)
    back = snapshot.read(tmp_path / "merged.npz")
    page2 = [f for f in back if type(f).__name__ == "PlaneField"
             and f.page == 2]
    assert [f.ordinal for f in page2] == [900, 900, 900]
    skipped = [r for r in manifest["fields"]["skipped"] if r["page"] == 2]
    assert len(skipped) == 3
    assert all("base holds a field" in r["reason"] for r in skipped)


def test_a_pages_planes_come_from_one_source(tmp_path):
    """The first source holding the page decides it, whole: its two
    planes are carried and the later source's three are not mixed in."""
    first = _source(tmp_path, "a.npz", facts=(
        _cert(0, 0, 0, "C", 1), _field(0, 0, ordinal=5),
        _field(0, 1, ordinal=5)))
    second = _source(tmp_path, "b.npz", facts=(
        _cert(0, 0, 0, "C", 1), _field(0, 0, ordinal=6),
        _field(0, 1, ordinal=6), _field(0, 2, ordinal=6),
        _field(1, 2, ordinal=6)))
    manifest = _merge(tmp_path, [first, second], fields=True)
    carried = manifest["fields"]["carried"]
    assert [(r["page"], r["plane"], r["source"]) for r in carried] == [
        (0, 0, str(first)), (0, 1, str(first)), (1, 2, str(second))]
    skipped = manifest["fields"]["skipped"]
    assert [(r["page"], r["plane"]) for r in skipped
            if r["source"] == str(second)] == [(0, 0), (0, 1), (0, 2)]
    assert all(f"come from {first}" in r["reason"] for r in skipped
               if r["source"] == str(second))


def test_a_thin_page_is_skipped_whole_by_min_support(tmp_path):
    other = _source(tmp_path, facts=(
        _cert(0, 0, 0, "C", 1),
        _field(0, 0, share=0.9), _field(0, 1, share=0.9),
        _field(0, 2, share=0.3),
        _field(1, 0, share=0.6), _field(1, 1, share=0.6),
        _field(1, 2, share=0.5)))
    manifest = _merge(tmp_path, [other], fields=True,
                      fields_min_support=0.5)
    assert [(r["page"], r["plane"]) for r in manifest["fields"]["carried"]
            ] == [(1, 0), (1, 1), (1, 2)]
    skipped = manifest["fields"]["skipped"]
    assert [(r["page"], r["plane"]) for r in skipped] == [
        (0, 0), (0, 1), (0, 2)]
    assert "support share below" in skipped[2]["reason"]
    assert "page skipped whole" in skipped[0]["reason"]
    assert skipped[2]["support_share"] == pytest.approx(0.3)
    # the default carries all
    manifest = _merge(tmp_path, [other], out="all.npz", fields=True)
    assert len(manifest["fields"]["carried"]) == 6


def test_a_page_too_thin_in_one_source_passes_to_the_next(tmp_path):
    """The first source's page 0 fails --fields-min-support, so page 0
    passes whole to the second source; the third source holding it is
    then skipped, its planes never mixed in."""
    thin = _source(tmp_path, "a.npz", facts=(
        _cert(0, 0, 0, "C", 1), _field(0, 0, ordinal=5, share=0.2),
        _field(0, 1, ordinal=5), _field(0, 2, ordinal=5)))
    thick = _source(tmp_path, "b.npz", facts=(
        _cert(0, 0, 0, "C", 1), _field(0, 0, ordinal=6, share=0.9),
        _field(0, 1, ordinal=6), _field(0, 2, ordinal=6)))
    late = _source(tmp_path, "c.npz", facts=(
        _cert(0, 0, 0, "C", 1), _field(0, 0, ordinal=7)))
    manifest = _merge(tmp_path, [thin, thick, late], fields=True,
                      fields_min_support=0.5)
    assert [(r["page"], r["plane"], r["source"], r["original_ordinal"])
            for r in manifest["fields"]["carried"]] == [
        (0, 0, str(thick), 6), (0, 1, str(thick), 6), (0, 2, str(thick), 6)]
    skipped = manifest["fields"]["skipped"]
    assert [(r["source"], r["plane"]) for r in skipped] == [
        (str(thin), 0), (str(thin), 1), (str(thin), 2), (str(late), 0)]
    assert "support share below" in skipped[0]["reason"]
    assert "page skipped whole" in skipped[1]["reason"]
    assert f"come from {thick}" in skipped[3]["reason"]


def test_a_field_outside_the_volume_is_skipped_not_refused(tmp_path):
    other = _source(tmp_path, facts=(
        _cert(0, 0, 0, "C", 1), _field(0, 0), _field(3, 0)))
    manifest = _merge(tmp_path, [other], fields=True, max_pages=3)
    assert [(r["page"], r["plane"]) for r in manifest["fields"]["carried"]
            ] == [(0, 0)]
    (skipped,) = manifest["fields"]["skipped"]
    assert skipped["page"] == 3 and "outside the volume" in skipped["reason"]
    assert (tmp_path / "merged.npz").exists()


@pytest.mark.parametrize("bad, why", [
    (_field(0, 0, grid=(9, 10)), "shape"),
    (data.PlaneField(page=0, plane=0,
                     delta_dots_xy=np.zeros(GRID + (3,)),
                     support=np.ones(GRID), uncertainty_dots=np.ones(GRID),
                     n_observations=1, n_captures=1, ordinal=4), "shape"),
    (_field(0, 3), "plane 3"),
])
def test_a_field_of_another_shape_or_plane_is_refused(tmp_path, bad, why):
    other = _source(tmp_path, facts=(_cert(0, 0, 0, "C", 1), bad))
    with pytest.raises(merge_mod.MergeError, match=why):
        _merge(tmp_path, [other], fields=True)
    assert not (tmp_path / "merged.npz").exists()


def test_a_base_out_of_collect_order_has_no_fields_slot(tmp_path):
    facts = (_cert(0, 0, 0, "C", 1), _seed("aaaa"))
    snapshot.write(tmp_path / "base.npz", facts)
    other = _source(tmp_path, facts=(_cert(0, 0, 0, "C", 1),
                                     _field(0, 0)))
    with pytest.raises(merge_mod.MergeError, match="collect's order"):
        _merge(tmp_path, [other], fields=True)
    # without a field to carry the order is never asked about
    assert _merge(tmp_path, [other])["added"] == 0


def test_the_receiver_uses_a_carried_field_and_gives_it_up_to_its_own(
        tmp_path):
    """The merged facts through the receiver's own fold (`_ingest`, the
    path `engine._replay` takes): the carried field stands at ordinal 1,
    the page reports revision 1, an own solve at 1 is a no-op and one at 2
    replaces it; the certificates fold with no pose on their page."""
    _merge(tmp_path, [_source(tmp_path)], fields=True)
    merged = snapshot.read(tmp_path / "merged.npz")
    request = data.DecodeRequest(
        scans=(Path("scan.tiff"),), dpis=(1200.0,), format_ref=REF,
        max_pages=3, workers=1, complete=False, no_close=False,
        diag_port=None,
        run_dir=Path(tempfile.mkdtemp(prefix="merge-facts-",
                                      dir=tmp_path)))
    store = engine._Engine(request, [])
    for fact in merged:
        if type(fact).__name__ in ("PlaneField", "Certificate"):
            store._ingest(fact)
    assert len(store.certificates()) == 5
    assert store.field_revision(0) == merge_mod.CARRIED_FIELD_ORDINAL == 1
    assert store.field_revision(2) == 900
    carried = store.page_plane_fields(0)
    assert all(field is not None and field.ordinal == 1
               for field in carried)

    same, _keys, _kind = store._fold(_field(0, 1, ordinal=1))
    assert same is False
    assert store.page_plane_fields(0)[1] is carried[1]
    own = _field(0, 1, ordinal=2)
    later, keys, _kind = store._fold(own)
    assert later and keys
    assert store.page_plane_fields(0)[1] is own
    assert store.field_revision(0) == 2


# ------------------------------------------------------------- the door

def test_cli_merge_facts(tmp_path, capsys):
    from analyzer import cli

    _base(tmp_path)
    other = _source(tmp_path)
    code = cli.main(["merge-facts", "--base", str(tmp_path / "base.npz"),
                     "--from", str(other), "--format-ref", REF,
                     "--out", str(tmp_path / "m.npz"), "--fields"])
    assert code == 0
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last == (f"{tmp_path / 'm.npz'}: 2 + 3 = 5 certificates "
                    f"(1 already there with the same bits, 0 conflicts); "
                    f"6 plane fields carried at ordinal 1, 3 skipped")
    code = cli.main(["merge-facts", "--base", str(tmp_path / "base.npz"),
                     "--from", str(other), "--format-ref", REF,
                     "--out", str(tmp_path / "m.npz")])
    assert code == 2
    assert "MERGE REFUSED" in capsys.readouterr().err
    code = cli.main(["merge-facts", "--base", str(tmp_path / "base.npz"),
                     "--from", str(other), "--format-ref", REF,
                     "--out", str(tmp_path / "d.npz"), "--dry-run"])
    assert code == 0
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith(
        "DRY RUN, nothing written: 2 + 3 = 5 certificates")
    assert not (tmp_path / "d.npz").exists()
