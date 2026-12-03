# measure/e049_colour_head_record — the colour fires of the two stepped decodes of page 7, read off their records (2026-11-21/22)

The instrument behind section 3 of `src/holo/receiver/docs/COLOUR-HEAD-2026-11-21.md`:
the four records of the untouched 2400 dpi scan of page 7 decoded on 2026-11-21
(run A `run-p7-unrepaired-2400-steps-1ad387ee.76787`, run B
`run-p7-unrepaired-2400-steps-3b62faf9.94812`, the bisects
`run-p7-unrepaired-2400-bisect-62840678.96172` and `-4e4c63df.97196`, under
`scratch/e049-placement/` of the worktree of branch `claude/placement-sawtooth-ea6003`;
read only, nothing of them changed), read for every colour fire, the windows each
fit covered, the merge order around the first fire, the refits and the
certificates by lane. An Opus reader wrote the scripts; the `out_*.txt` files are
what they printed. `ColorLaneFit` and `ColorEvidenceRow` are not in the snapshot,
so a fit's coverage is counted from the `tiles.scan` seats its rows birthed
(`coverage.py`; a window counts as covered when every tile wholly inside it got a
seat in that fire's merge). The records carry no wall clock; "cum cpu" is the sum
of the JobDone cpu before an event.

| script | what |
|---|---|
| `parse.py <run dir> <tag>` | one pass over `events.jsonl`: placements, certificates, colour fires, tile seats, into `parsed_<tag>.pkl` (not kept, 6.5 MB) |
| `fires.py <tag> <lane\|all> <n> <m>` | the colour fires of a lane with reason, cost, cpu, windows placed, certificates before, seats born (`out_fires_*`) |
| `coverage.py`, `unseated.py` | the windows a fit covered, tile by tile (`out_coverage_*`) |
| `merge_seq.py`, `span.py`, `span_mix.py` | the event order around the first lane-1 fire (`out_merge_seq_l1.txt`) |
| `totals.py`, `extra.py`, `by_plugin.py`, `at_events.py`, `assign.py` | totals per run and lane, the refits, the field solves, certificates by minting plugin and at N placements, a looser window-to-fire assignment (`out_totals.txt`, `out_extra_*`, `out_assign.txt`, `out_at_events_A.txt`) |
| `facts_types.py`, `subjects.py` | what the snapshots hold, and the subjects of the colour fires |
| `count_labels.py`, `count_labels_ctx.py` | the known cells of a 200 x 200 window of this format (word, dust, per state, per parity side, with a complete neighbourhood) over every window start: the numbers of the study's §1.2 and §1.6 |

Run from the repository root with the project's venv, `PYTHONPATH=src:.`; the
record scripts take the run folder as an argument or name `scratch/e049-placement/`
relative to the sister worktree.
