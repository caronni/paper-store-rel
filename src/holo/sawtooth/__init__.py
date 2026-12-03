"""The sawtooth tool: one scan's print steps (D, dropped or repeated dot
lines) and scanner joints (S) measured from its pixels and written as its
sawtooth file (`holo-sawtooth-1`, `holo.receiver.lib.sawtooth_file`),
which a decode takes with `--sawtooth` (SAWTOOTH-SPLIT-2026-11-26
section 6).  `./confetti.py sawtooth`, `__main__.main`.

- `detect`: the step detector, from the pixels alone;
- `measure`: the detector over a capture's survey regions, under the
  schedule gate, the strong-track barrier and the declared-pitch check,
  and the joints' merge;
- `convert`: the detector's profile as the file (px edge to px centre,
  the axis sign rule, the lines spanning their regions, the mean cell);
- `scan`: a scan opened as a decode's intake and survey open it;
- `lists`: a lab or version-2 line list as the file (`--list`);
- `seen`: the command with a decode's snapshot (`--facts`): every scan's
  certified tiles read, and the truth replacing the blind file where they
  see;
- `certified`: a scan's certified tiles read through its placements, and
  their readings as bands;
- `truth`: the reading of one tile and plane, and the pooled call of
  lines and joints;
- `replaced`: the rules by which the truth replaces the blind file;
- `readback`: the written file read back as a decode reads it;
- `resume`: the snapshot the next decode resumes from.

This package imports the receiver as a library; the receiver never
imports it (its import firewall, `test_h3_hygiene`).
"""
