"""The snapshot a decode resumes from after `sawtooth --facts` (SAWTOOTH-
SPLIT-2026-11-26 section 7, the fold-back): every fact of a finished
decode's snapshot but the capture's `Placement`s and its `CaptureSteps`,
so that the next decode, given the file the command wrote with
`--sawtooth`, folds that file's profile at its start and places every
window of the capture anew.

What stays and why each fold stands without a placement (the hint of
branch claude/nervous-antonelli-2ac263, measure/e049_placement_control/
inject_truth.py, items 3 to 5 of its docstring, ported to this tree):

- every `Window`, the quarters a run subdivided with their parents, so
  that no window is lost: without a placement no pose stands, and each
  window reads the lines of the file the command wrote at its prepare;
- every `Certificate`, whose fold reads the placements only to advance
  the evidence revision of the captures standing on its page;
- the `CaptureSurvey`, which mints the frames and the window plan and
  checks the file's regions against its own (`store_folds_steps.
  steps_regions_agree`); the `LatticeSeed`s, the `CtxOutcome`s (which
  re-apply an adopted context to the window evidence standing, none at a
  resume's fold), the `PlaneField`s, the `PooledColorCtx`s and the
  `EvidenceRevision`s (the higher of the restored and the counted): none
  of their folds reads a placement or refuses without one;
- every fact of every other capture, untouched.

The facts are written in `snapshot.collect`'s order, which writes the
families in the order `snapshot.FAMILIES` lists them, the certificates by
key and every other family as the snapshot holds it (`collect_ordered`),
and the written file is read back and compared fact by fact (`same`);
a difference removes it.
"""
from __future__ import annotations

import dataclasses
import math
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from holo.receiver import data, snapshot

#: The families of the capture the resumed decode must make again: its
#: placements, which the lines of the file the command wrote place anew,
#: and its profile, which that file's fold replaces.
DROPPED: tuple[type, ...] = (data.Placement, data.CaptureSteps)


def resume_facts(facts: Sequence[object],
                 capture_id: str) -> tuple[object, ...]:
    """`facts` (a snapshot's, `snapshot.read`) without the `DROPPED`
    families of capture `capture_id`, in `snapshot.collect`'s order."""
    return collect_ordered(
        [fact for fact in facts
         if not (isinstance(fact, DROPPED)
                 and getattr(fact, "capture_id", None) == capture_id)])


def _certificate_key(fact: data.Certificate) -> tuple[int, int, int, str]:
    return (int(fact.page), int(fact.ty), int(fact.tx), str(fact.stream_id))


def collect_ordered(facts: Sequence[object]) -> tuple[object, ...]:
    """`facts` in `snapshot.collect`'s order: by family as
    `snapshot.FAMILIES` lists them, the certificates by key, every other
    family in its given order (a child window stays after its parent); a
    fact of no snapshot family is refused, naming its type."""
    rank = {family: at for at, family in enumerate(snapshot.FAMILIES)}
    for fact in facts:
        if type(fact) not in rank:
            raise ValueError(f"a {type(fact).__name__} is no snapshot "
                             f"family")

    def order(item: tuple[int, object]) -> tuple:
        position, fact = item
        key = (_certificate_key(fact) if isinstance(fact, data.Certificate)
               else ())
        return (rank[type(fact)], key, position)

    return tuple(fact for _position, fact in
                 sorted(enumerate(facts), key=order))


def same(left: object, right: object) -> bool:
    """Two decoded snapshot values are the same: the same type, arrays by
    dtype, shape and bytes, floats by their bits (a NaN equal to itself),
    dataclasses field by field and tuples item by item."""
    if type(left) is not type(right):
        return False
    if isinstance(left, np.ndarray):
        return (left.dtype == right.dtype and left.shape == right.shape
                and np.ascontiguousarray(left).tobytes()
                == np.ascontiguousarray(right).tobytes())
    if isinstance(left, float):
        return (left == right and math.copysign(1.0, left)
                == math.copysign(1.0, right)) or (left != left
                                                   and right != right)
    if isinstance(left, tuple):
        return len(left) == len(right) and all(
            same(a, b) for a, b in zip(left, right))
    if dataclasses.is_dataclass(left):
        return all(same(getattr(left, held.name), getattr(right, held.name))
                   for held in dataclasses.fields(left))
    return bool(left == right)


def write_resume(path: Path, facts: Sequence[object]) -> None:
    """`facts` written to `path` (`snapshot.write`), read back and compared
    fact by fact; a difference removes the file and raises `ValueError`."""
    path = Path(path)
    facts = tuple(facts)
    snapshot.write(path, facts)
    back = snapshot.read(path)
    if len(back) != len(facts) or not all(
            same(written, read) for written, read in zip(facts, back)):
        path.unlink()
        raise ValueError(f"{path} did not read back as written; removed")
