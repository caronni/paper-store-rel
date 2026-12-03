"""Merge the certificates of other runs' snapshots into one resume file.

`export-facts` carries an analyzer LEDGER's certificates into a snapshot.
This module carries the certificates held in ANOTHER SNAPSHOT: a run of
the same volume on other scans of the same sheets, or on other pages of
it (pages spread over machines).  base snapshot + other snapshot(s) -> a
NEW snapshot holo3 resumes from.  Built 2026-11-13 from the lab script
that made the stage-5 cmy8 resume file that day
(scratch/typed-11-11/merge_certificates.py, 4,071 + 3,010 = 7,081
certificates, 403 shared keys all with identical bits).

WHAT TRAVELS AND WHY.  A `data.Certificate` is (page, ty, tx, stream_id,
user_bits, source): no geometry, no capture id, so it is valid for any
scan of the same volume.  Every other family a snapshot holds is bound to
one scan file: `CaptureSurvey`, `Window`, `LatticeSeed`, `Placement`,
`CtxOutcome` (by region) and `EvidenceRevision` are all keyed by the
capture id, the sha256 of the scan file, and a resume that does not
declare that file stops in the survey fold (snapshot.py's docstring,
ruled 2026-08-30).  Two families carry no capture id: `PlaneField`,
keyed by (page, plane), and `PooledColorCtx`, keyed by (page, rung)
(`store.pooled_ctx_key`); the second is a colour context fitted on the
source run's own lanes, so it describes those scans' colour response and
is left behind as well.  So from a `--from` snapshot ONLY certificates
are taken (and plane fields with `--fields`, below); everything else is
counted by family in the manifest and left behind.  The BASE is the run
to be resumed: its facts are kept verbatim and in order, and only it
decides which scans the resumed run must declare.

A certificate on a page with no pose yet folds safely: the certificate
fold (store_folds.py `_fold_certificate`) needs the row and the stream
index, not a pose, and advances the evidence revision only of captures
standing on that page; the field collector is born by a later Placement
as well as by the Certificate (fields_collect.py, `born_by=(Placement,
Certificate)`), so nothing is lost when the pose comes later.

THE EXPOSURE A PRE-LOADED CERTIFICATE ADDS.  A tile-stream certified in
the snapshot is never decoded again, so a false certificate among the
pre-loaded ones cannot be contradicted during the run; it surfaces only
at the close (the consistency check here, the envelope there).  The
receiver consults the close when a resume starts (engine.py `run`, the
S8 consult of 2026-10-03), so a merged file whose certificates already
close the volume verifies at the resume's first consult, unless
`--complete` or `--no-close`: `_close_decide` solves only when
`CloseProgress` reports count readiness per block (format/close.py
`count_progress`), not when the total reaches K; `--complete` defers the
decision to the final consult and `--no-close` only observes.

VOLUME IDENTITY.  Nothing in a snapshot names its volume.  What this tool
checks: every certificate fits the format row (`--format-ref`, resolved
by `identity.resolve_format_ref`: page bound, tile grid, streams, bit
count per stream), every key two inputs share has identical bits, and
each source shares at least one key with what came before it unless
`--allow-no-overlap` says the pages were split by design.  What protects
beyond that: the metadata equations (each certificate's first user bit
is one equation of the volume's metadata word, `_fold_certificate`) catch
a volume of another K once enough equations exist; NOTHING catches
another payload of the same format and the same size below K, where the
fountain is not yet over-determined.  The operator must know which
volume a snapshot read.

REFUSED, NOTHING WRITTEN: two inputs giving different bits for one key
(both passed a CRC, so one is a false accept and the operator must see
which); a certificate outside the volume, on a stream the row does not
have, or with another bit count or dtype than the row's; a base whose
own certificates do not fit the row (the `--format-ref` names another
format); a source sharing no key without `--allow-no-overlap`; the
consistency check failing on the union (`ExportError` from the fountain
check, `data.IntegrityError` from the metadata solve, which
`analyzer.close._consistency` does not catch); an `--out` that exists or
is one of the inputs.

`--fields` (off by default; the owner's idea, 2026-11-13: carry a page's
fields "so the receiver has something to start from, but can easily
improve at the next page field iteration").  A `PlaneField` is keyed by
(page, plane) only (data.py: "the displacement is the printer's, frozen
at print time"), so it is not bound to a capture id.  A page's fields are
carried only when the base holds NO field for that page, all planes of
the page come from ONE source (the first `--from` holding a field for
it whose planes all pass `--fields-min-support`: a source whose page is
too thin is skipped and the page passes to the next source holding it,
2026-11-13), and each carried field keeps everything but its ordinal,
which becomes `CARRIED_FIELD_ORDINAL`.  `snapshot.collect` writes fields
only for live pages (snapshot.py), and a page turns live when a
Placement folds on it (store_folds.py; page 0 is live from the start,
the store's `{0}` prior), so a carried field on a page the resumed run
has not placed yet drops out of that run's next snapshot (RunDone or
`--snapshot-every`) while its certificates stay.  Two cautions the README repeats:
nothing in the receiver gates on a field's support or uncertainty (a
reader samples where the field says, data.PlaneField's docstring), and a
field is valid only for the same physical sheets in the same scan
geometry: the fields machine 4 solved on 2026-11-13 came from scans with a
geometry defect the repaired scans no longer have.

THE FIELDS SLOT.  The carried fields are inserted after the base's last
fact of the families `snapshot.FAMILIES` lists up to and including
`PlaneField` (surveys, windows, seeds, placements, ctx, fields) and
before its first `PooledColorCtx`, `Certificate` or `EvidenceRevision`:
where `snapshot.collect` writes fields.  The fold itself is
order-independent for a PlaneField: `_fold_plane_field` reads and writes
only `_plane_fields[(page, plane)]` (store_folds.py), and no descriptor
is born by a PlaneField (every `born_by` in plugins/ names other
families), so folding it earlier or later leaves the same store.  The
slot is kept anyway so the file has `collect`'s shape, the shape every
other reader of a snapshot (and this module's read-back) expects.
"""

from __future__ import annotations

import collections
import dataclasses
import json
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np

from holo.receiver import data, snapshot

from .export_facts import (MANIFEST_SUFFIX, ExportError, consistency_of,
                           fact_digests, file_sha256, snapshot_certificates)
from .types import Key

#: The ordinal a carried PlaneField is rewritten to.  0 is what the store
#: reports for "no field" (`store.field_revision`, through
#: `color_region.field_revision_of`), and the fold adopts a field only at
#: a STRICTLY higher ordinal (`store_folds._adopts`,
#: `data.plane_field_ordinal`).  So a carried field at 1 is adopted on a
#: page with none and used from the start, and it gives way to the first
#: own solve past evidence revision 1 that publishes
#: (`fields._fields_eligible` re-solves when the page's evidence revision
#: differs from the field's; a solve publishes only when `fields.moved`
#: says the page moved, a support mask changed or a shift past
#: `plane_field.FIELD_NOISE_DOTS`; otherwise the carried field stands at
#: ordinal 1, being no different a statement from the solve).  Kept at
#: its original ordinal (1,352 to 2,201 on 2026-11-13) it would outrank
#: the resumed run's own solves until that run's evidence caught up.
CARRIED_FIELD_ORDINAL = 1

_FIELDS_AT = snapshot.FAMILIES.index(data.PlaneField)
#: Families `snapshot.collect` writes at or before the fields.
_BEFORE_SLOT = frozenset(cls.__name__
                         for cls in snapshot.FAMILIES[:_FIELDS_AT + 1])
#: Families it writes after them.
_AFTER_SLOT = frozenset(cls.__name__
                        for cls in snapshot.FAMILIES[_FIELDS_AT + 1:])

#: How many offending keys a refusal names before it says "and N more".
_SHOWN = 12


class MergeError(ExportError):
    """The merge refuses; nothing was written."""


def _key(certificate: Any) -> Key:
    return (int(certificate.page), int(certificate.ty),
            int(certificate.tx), str(certificate.stream_id))


def _tally(values: Iterable[Any]) -> dict[str, int]:
    """Counts by value, in the values' own order (pages numerically)."""
    counts = collections.Counter(values)
    return {str(value): counts[value] for value in sorted(counts)}


def _named(lines: Sequence[str]) -> str:
    shown = "; ".join(lines[:_SHOWN])
    more = len(lines) - _SHOWN
    return shown + (f"; and {more} more" if more > 0 else "")


class _Row:
    """What the resolved format row says a certificate and a field are."""

    def __init__(self, format_ref: str, max_pages: int | None) -> None:
        from holo.receiver.format import identity
        try:
            self.row = identity.resolve_format_ref(format_ref)
        except ValueError as error:
            raise MergeError(
                f"format ref {format_ref!r} does not resolve: {error}"
            ) from error
        self.tiles_yx = tuple(int(n) for n in self.row.tiles_yx)
        if max_pages is None:
            self.pages, self.pages_from = int(self.row.max_pages), "format row"
        else:
            if not 1 <= int(max_pages) <= int(self.row.max_pages):
                raise MergeError(
                    f"--max-pages {max_pages} is outside 1..{self.row.max_pages}"
                    f", the format row's own page bound")
            self.pages, self.pages_from = int(max_pages), "--max-pages"
        self.bits = {str(s.stream_id): int(s.user_bits)
                     for s in self.row.streams}
        self.planes = sorted({int(s.plane_index) for s in self.row.streams
                              if s.plane_index is not None})

    def in_volume(self, page: int) -> bool:
        return 0 <= int(page) < self.pages

    def certificate_fault(self, certificate: Any) -> str | None:
        page, ty, tx, stream = _key(certificate)
        if not self.in_volume(page):
            return (f"page {page} is outside the volume "
                    f"(0..{self.pages - 1}, from the {self.pages_from})")
        if not (0 <= ty < self.tiles_yx[0] and 0 <= tx < self.tiles_yx[1]):
            return (f"tile ({ty}, {tx}) is outside the row's "
                    f"{self.tiles_yx[0]}x{self.tiles_yx[1]} grid")
        if stream not in self.bits:
            return (f"stream {stream!r} is not one of the row's "
                    f"{sorted(self.bits)}")
        bits = np.asarray(certificate.user_bits)
        if bits.dtype != np.uint8 or bits.shape != (self.bits[stream],):
            return (f"user bits {bits.dtype} {tuple(bits.shape)}, the row's "
                    f"stream {stream} carries uint8 ({self.bits[stream]},)")
        return None

    def field_fault(self, field: Any) -> str | None:
        if int(field.plane) not in self.planes:
            return (f"plane {field.plane} is not one of the row's "
                    f"{self.planes}")
        grid = self.tiles_yx
        for name, want in (("delta_dots_xy", grid + (2,)),
                           ("support", grid), ("uncertainty_dots", grid)):
            have = tuple(np.shape(getattr(field, name)))
            if have != want:
                return f"{name} has shape {have}, the row's grid wants {want}"
        return None


def _field_record(field: Any, source: str, **extra: Any) -> dict:
    support = np.asarray(field.support)
    uncertainty = np.asarray(field.uncertainty_dots)
    record = {
        "page": int(field.page), "plane": int(field.plane), "source": source,
        "original_ordinal": int(field.ordinal),
        "support_share": (float(np.mean(support > 0))
                          if support.size else 0.0),
        "median_uncertainty_dots": (float(np.median(uncertainty))
                                    if uncertainty.size else None),
        "n_observations": int(field.n_observations),
        "n_captures": int(field.n_captures),
    }
    record.update(extra)
    return record


def _choose_fields(candidates: Sequence[tuple[str, Any]], row: _Row,
                   base_pages: set[int], min_support: float,
                   ) -> tuple[list[Any], list[dict], list[dict]]:
    """The page-level rule: whole pages, one source each, base pages kept.

    A page belongs to the first source (in `--from` order) holding a field
    for it whose planes all pass `min_support`; a thinner source's page is
    skipped whole and the page passes to the next source holding it.
    """
    carried: list[Any] = []
    carried_records: list[dict] = []
    skipped: list[dict] = []
    # page -> source -> fields; the candidates come in `--from` order, so
    # each page's sources keep that order (dicts keep insertion order).
    by_page: dict[int, dict[str, list[Any]]] = {}
    for source, field in candidates:
        page = int(field.page)
        if not row.in_volume(page):
            skipped.append(_field_record(
                field, source, reason=f"page outside the volume "
                f"(0..{row.pages - 1}, from the {row.pages_from})"))
            continue
        if page in base_pages:
            skipped.append(_field_record(
                field, source, reason="the base holds a field for this page"))
            continue
        by_page.setdefault(page, {}).setdefault(source, []).append(field)
    for page in sorted(by_page):
        decided: str | None = None
        for source, fields in by_page[page].items():
            fields = sorted(fields, key=lambda field: int(field.plane))
            if decided is not None:
                for field in fields:
                    skipped.append(_field_record(
                        field, source,
                        reason=f"the page's fields come from {decided}"))
                continue
            thin = [int(field.plane) for field in fields
                    if float(np.mean(np.asarray(field.support) > 0))
                    < min_support]
            if thin:
                for field in fields:
                    reason = (f"support share below --fields-min-support "
                              f"{min_support}" if int(field.plane) in thin
                              else f"page skipped whole: plane(s) {thin} "
                              f"below --fields-min-support {min_support}")
                    skipped.append(_field_record(field, source,
                                                 reason=reason))
                continue
            decided = source
            for field in fields:
                carried.append(dataclasses.replace(
                    field, ordinal=CARRIED_FIELD_ORDINAL))
                carried_records.append(_field_record(field, source))
    return carried, carried_records, skipped


def _slot(facts: Sequence[Any]) -> int:
    """Where `snapshot.collect` would have written the fields."""
    slot = next((index for index, fact in enumerate(facts)
                 if type(fact).__name__ in _AFTER_SLOT), len(facts))
    late = [index for index in range(slot, len(facts))
            if type(facts[index]).__name__ in _BEFORE_SLOT]
    if late:
        raise MergeError(
            f"the base is not in snapshot.collect's order: fact {late[0]} "
            f"({type(facts[late[0]]).__name__}) follows the first "
            f"{type(facts[slot]).__name__} at {slot}, so no slot for the "
            f"carried fields exists")
    return slot


def merge(base_path: Path | str, source_paths: Sequence[Path | str],
          out_path: Path | str, *, format_ref: str,
          max_pages: int | None = None, allow_no_overlap: bool = False,
          fields: bool = False, fields_min_support: float = 0.0,
          dry_run: bool = False) -> dict:
    """Base snapshot + other snapshots' certificates -> a new snapshot.

    Returns the manifest.  Raises `MergeError` (an `ExportError`) on
    every refusal, before anything is written.
    """
    base_path, out_path = Path(base_path), Path(out_path)
    source_paths = [Path(path) for path in source_paths]
    if not source_paths:
        raise MergeError("no --from given")
    for path in [base_path] + source_paths:
        if not path.exists():
            raise MergeError(f"{path} is absent")
    inputs = {path.resolve() for path in [base_path] + source_paths}
    if out_path.resolve() in inputs:
        raise MergeError(
            f"--out {out_path} is one of the inputs; a merge never "
            f"overwrites a snapshot a resume must be able to fall back to")
    if out_path.exists():
        raise MergeError(f"--out {out_path} exists; an output is never "
                         f"overwritten")
    if not 0.0 <= float(fields_min_support) <= 1.0:
        raise MergeError(f"--fields-min-support {fields_min_support} is "
                         f"not a fraction in 0..1")
    row = _Row(format_ref, max_pages)

    facts = snapshot.read(base_path)
    base = snapshot_certificates(facts)
    unfit = [f"{key}: {fault}" for key, fault in
             ((key, row.certificate_fault(cert))
              for key, cert in sorted(base.items())) if fault]
    if unfit:
        raise MergeError(
            f"{len(unfit)} of the base's own certificates do not fit "
            f"--format-ref {format_ref!r} (it names another format): "
            f"{_named(unfit)}")
    base_field_pages = {int(fact.page) for fact in facts
                        if type(fact).__name__ == "PlaneField"}

    union: dict[Key, Any] = dict(base)
    added: dict[Key, Any] = {}
    origin: dict[Key, str] = {key: f"the base ({cert.source})"
                              for key, cert in base.items()}
    per_source: list[dict] = []
    ignored_total: collections.Counter = collections.Counter()
    field_candidates: list[tuple[str, Any]] = []
    faults: list[str] = []
    conflicts: list[str] = []
    lonely: list[str] = []
    for path in source_paths:
        name = str(path)
        held = snapshot.read(path)
        seen = taken = shared = 0
        ignored: collections.Counter = collections.Counter()
        n_fields = 0
        for fact in held:
            family = type(fact).__name__
            if family == "PlaneField":
                n_fields += 1
                if fields:
                    fault = row.field_fault(fact)
                    if fault:
                        faults.append(f"field page {fact.page} plane "
                                      f"{fact.plane} from {name}: {fault}")
                    else:
                        field_candidates.append((name, fact))
                    continue
            if family != "Certificate":
                ignored[family] += 1
                continue
            seen += 1
            key = _key(fact)
            fault = row.certificate_fault(fact)
            if fault:
                faults.append(f"{key} from {name}: {fault}")
                continue
            standing = union.get(key)
            if standing is not None:
                shared += 1
                if not np.array_equal(standing.user_bits, fact.user_bits):
                    conflicts.append(
                        f"CONFLICT at {key}: {origin[key]} against "
                        f"{name} ({fact.source}) certify different user bits")
                continue
            union[key] = added[key] = fact
            origin[key] = f"{name} ({fact.source})"
            taken += 1
        if shared == 0 and not allow_no_overlap:
            lonely.append(name)
        ignored_total.update(ignored)
        per_source.append({
            "path": name, "sha256": file_sha256(path),
            "n_facts": len(held), "certificates": seen, "taken": taken,
            # Every shared key had identical bits, or the merge refused:
            # the two numbers are one count under two names, both kept
            # because the first says what the union held and the second
            # what that cost (nothing).
            "shared_keys": shared, "already_there_same_bits": shared,
            "plane_fields": n_fields,
            "ignored_by_family": dict(sorted(ignored.items())),
        })
        del held

    if faults or conflicts or lonely:
        parts = []
        if conflicts:
            parts.append(f"{len(conflicts)} conflict(s): {_named(conflicts)}")
        if faults:
            parts.append(f"{len(faults)} fact(s) outside the volume or the "
                         f"row: {_named(faults)}")
        if lonely:
            parts.append(
                f"{len(lonely)} source(s) share no certificate key with what "
                f"came before them ({', '.join(lonely)}): nothing in a "
                f"snapshot names its volume, and a shared key with identical "
                f"bits is the one sign this tool has that both read the same "
                f"one; pass --allow-no-overlap when the pages were split "
                f"across runs by design")
        raise MergeError("; ".join(parts) + "; nothing written")

    new = tuple(added[key] for key in sorted(added))
    union_certs = tuple(base.values()) + new
    try:
        consistency = consistency_of(union_certs, row.row)
    except (ExportError, data.IntegrityError) as error:
        raise MergeError(f"the union is not consistent: {error}; nothing "
                         f"written") from error

    carried: list[Any] = []
    carried_records: list[dict] = []
    skipped_records: list[dict] = []
    slot: int | None = None
    if fields:
        carried, carried_records, skipped_records = _choose_fields(
            field_candidates, row, base_field_pages,
            float(fields_min_support))
        if carried:
            slot = _slot(facts)
    carried_t = tuple(carried)

    manifest: dict[str, Any] = {
        "tool": "analyzer merge-facts",
        "base": {"path": str(base_path), "sha256": file_sha256(base_path),
                 "n_facts": len(facts), "n_certificates": len(base),
                 "plane_field_pages": sorted(base_field_pages)},
        "sources": per_source,
        "format_ref": str(format_ref),
        "page_bound": {"pages": row.pages, "from": row.pages_from},
        "allow_no_overlap": bool(allow_no_overlap),
        "added": len(new),
        "already_there_same_bits": sum(item["already_there_same_bits"]
                                       for item in per_source),
        "conflicts": 0,
        "added_by_page": _tally(key[0] for key in sorted(added)),
        "added_by_stream": _tally(key[3] for key in sorted(added)),
        "added_by_source_spelling": _tally(cert.source for cert in new),
        "union_by_page": _tally(_key(cert)[0] for cert in union_certs),
        "union_by_stream": _tally(_key(cert)[3] for cert in union_certs),
        "ignored_by_family": dict(sorted(ignored_total.items())),
        "fields": {
            "enabled": bool(fields),
            "min_support": float(fields_min_support),
            "carried_ordinal": CARRIED_FIELD_ORDINAL,
            "slot": slot,
            "carried": carried_records,
            "skipped": skipped_records,
        },
        "consistency": consistency,
        "output": {"path": str(out_path),
                   "n_facts": len(facts) + len(carried_t) + len(new),
                   "n_certificates": len(union_certs),
                   "n_fields_carried": len(carried_t),
                   "sha256": None},
        "dry_run": bool(dry_run),
        "verified": None,
    }
    if dry_run:
        return manifest

    cut = len(facts) if slot is None else slot
    out_facts = tuple(facts[:cut]) + carried_t + tuple(facts[cut:]) + new
    want = fact_digests(out_facts)
    n_base, n_base_certs = len(facts), len(base)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot.write(out_path, out_facts)
    del facts, base, union, added, out_facts, union_certs
    manifest["verified"] = verify(
        out_path, want, n_base=n_base, n_base_certificates=n_base_certs,
        slot=cut, n_fields=len(carried_t), n_added=len(new))
    manifest["output"]["sha256"] = file_sha256(out_path)
    manifest_path = Path(str(out_path) + MANIFEST_SUFFIX)
    manifest_path.write_text(json.dumps(manifest, indent=2), "utf-8")
    manifest["manifest_path"] = str(manifest_path)
    return manifest


def verify(out_path: Path, want: Sequence[str], *, n_base: int,
           n_base_certificates: int, slot: int, n_fields: int,
           n_added: int) -> dict:
    """Read the output back: the base with the fields at the slot and the
    new certificates at the end, fact by fact and in order (digests)."""
    back = snapshot.read(out_path)
    if len(back) != len(want):
        raise MergeError(f"{out_path}: read back {len(back)} facts, wrote "
                         f"{len(want)}")
    got = fact_digests(back)
    for index, (expected, have) in enumerate(zip(want, got)):
        if expected != have:
            raise MergeError(f"{out_path}: fact {index} "
                             f"({type(back[index]).__name__}) changed in "
                             f"the round trip")
    inserted = back[slot:slot + n_fields]
    if any(type(fact).__name__ != "PlaneField"
           or int(fact.ordinal) != CARRIED_FIELD_ORDINAL
           for fact in inserted):
        raise MergeError(f"{out_path}: the slot holds something other than "
                         f"the carried fields")
    tail = back[len(back) - n_added:] if n_added else ()
    if any(type(fact).__name__ != "Certificate" for fact in tail):
        raise MergeError(f"{out_path}: a non-certificate was appended")
    n_certs = len(snapshot_certificates(back))
    if n_certs != n_base_certificates + n_added:
        raise MergeError(f"{out_path}: {n_certs} certificates read back, "
                         f"{n_base_certificates + n_added} expected")
    return {
        "n_facts": len(back),
        "n_certificates": n_certs,
        "base_facts_unchanged": True,
        "base_is_prefix": n_fields == 0,
        "fields_inserted_at": slot if n_fields else None,
        "fields_inserted": n_fields,
        "appended_certificates": len(tail),
    }
