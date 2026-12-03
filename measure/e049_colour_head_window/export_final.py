"""Run A's record as plain dicts (a copy of
measure/e049_colour_head/export.py on branch claude/placement-sawtooth-ea6003,
adapted): run A only, and every placement AS STORED in facts.npz, the
final refined one (the sister's copy substituted the birth affine of the
first PoseCommitted event for the 152 windows refine.color revised; this
copy keeps `p`, its native_affine, pitch_px, terms and stood_affines, as
the snapshot holds them).

Exports:
  placements[wid] : the stored Placement's fields
  commits         : the wids in PoseCommitted order, every event (a
                    window committed twice appears twice)
  certs[key]      : certificate fields plus `minted` = (index of the
                    TileOutcome 'certified' that minted it, number of
                    PoseCommitted events before it), None if no event
  color           : per colour fire (CalibrateAdopted reason before it,
                    lane level, commits before, certificates before)

It imports holo.receiver.snapshot, which must be tree 1ad387ee's (the
snapshot carries the CaptureSteps family).  Reads only; run it with the
sister worktree as cwd (the record's paths are relative to it):
  cd <placement-sawtooth-ea6003> && PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=scratch/e049-placement/trees/src-1ad387ee \
    <env>/bin/python -P export_final.py <out.pkl>"""
from __future__ import annotations

import dataclasses
import json
import pickle
import sys
from pathlib import Path

from holo.receiver import data, snapshot

RUN: str = 'scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787'


def main() -> None:
    facts = snapshot.read(Path(RUN) / 'facts.npz')
    pls = {f.window_id: f for f in facts if isinstance(f, data.Placement)}
    certs = {(f.page, f.ty, f.tx, f.stream_id): f for f in facts
             if isinstance(f, data.Certificate)}
    commits: list[tuple] = []
    minted: dict[tuple, tuple[int, int]] = {}
    color: list[tuple] = []
    reason = None
    for line in open(RUN + '/events.jsonl'):
        e = json.loads(line)
        t = e['type']
        if t == 'PoseCommitted':
            commits.append((e['capture'], e['level_index'], e['region_index'],
                            tuple(e['extent_cells'])))
        elif t == 'TileOutcome' and e['result'] == 'certified':
            key = (e['page'], e['ty'], e['tx'], e['stream_id'])
            minted.setdefault(key, (len(minted), len(commits)))
        elif t == 'CalibrateAdopted':
            reason = e['reason']
        elif t == 'JobDone' and e['plugin'] == 'color':
            color.append((reason, e['subject'][1], len(commits), len(minted)))
    placements = {wid: {f.name: getattr(p, f.name) for f in dataclasses.fields(p)}
                  for wid, p in pls.items()}
    cd = {}
    for key, c in certs.items():
        d = {f.name: getattr(c, f.name) for f in dataclasses.fields(c)}
        d['minted'] = minted.get(key)
        cd[key] = d
    out = dict(placements=placements, commits=commits, certs=cd, color=color)
    n_stood = sum(1 for p in pls.values() if p.stood_affines)
    print('placements', len(placements), 'refined (stood_affines)', n_stood,
          'commits', len(commits), 'unique committed', len(set(commits)),
          'certs', len(cd), 'minted-in-events', len(minted), 'colour fires', len(color))
    pickle.dump(out, open(sys.argv[1], 'wb'))


if __name__ == '__main__':
    main()
