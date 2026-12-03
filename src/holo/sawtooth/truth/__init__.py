"""The sawtooth command's truth (SAWTOOTH-TRUTH-2026-11-27 sections 3.1 to
3.3): what a decode's certificates fix about a scan's lines and joints.

- `reading`: one certified tile and plane read from its owning placement's
  grid, a local affine locked on its known cells and one offset per cell
  row and per cell column; the start grid and the owner among placements;
  the tiles' readings as band series;
- `series`: a band series as gaps against its own running baseline;
- `locking`: held to the index or to the scan position, the fits that
  tell a line from a joint;
- `lines`: the lines of a page axis, pooled by cell index before they are
  called;
- `joints`: the joints of a scan axis, pooled by scan position over the
  capture;
- `pooled`: the rounds of lines and joints, and the call's result.
"""
