# stage3/lab/first_tile: why c.py did not read the 90 % print (2026-11-08/09)

The probes behind `bootstrap/stage3/FIRST-TILE-2026-11-08.md`: c_readable.py
run step by step on the two 600-dpi scans of the stage-4 page printed at
100 % and at 90 % (the owner's prints of 2026-11-08), the failing step
found (Scan.first_tile), the page lattice's drift measured, and the
candidate fixes scored on the same hard-read blocks, timed and sized.
Nothing in stage3/ is edited by them; they load `../../c_readable.py` as it
is, without its trailing main(). Run from anywhere with the venv's python:

    env/bin/python bootstrap/stage3/lab/first_tile/probe.py  SCAN.pgm 2.709 vec
    env/bin/python bootstrap/stage3/lab/first_tile/probe2.py SCAN.pgm 2.709 vec
    env/bin/python bootstrap/stage3/lab/first_tile/sizes.py  PATH/TO/b.py

| script | what it measures | log |
|---|---|---|
| probe.py | the lock at the nine seeds (a verbose copy of Scan.track), the hard read of the nine first_tile blocks with a numpy oracle over every position, rotation and tile word of pages 0 and 1, first_tile's own answer, then place(), place_page's walk and decode_tile from the oracle's tile | probe-vec.log, probe-plain.log |
| probe2.py | the schemes on the blocks: A today, B low 11 bits, C Chase, D nine readings, E BCH after a pad vote, Es/Et BCH inside today's scan, E4 the ceiling; under five reads of each block (page lattice, origin shift, three refits); the truth and the pure-Python prototype of each, timed; the BCH decoder's self-test and timing | probe2-vec.log, probe2-plain.log |
| sizes.py | each scheme's functions appended to c_readable.py, minified as the record's minify does, then raw, zlib, lzma and the chain's cm2 size under the given b.py, as deltas against today's loop | sizes.log |

The inputs, not in git (scratch/typed-11-08/): `stage3p1-600dpi.pgm` (the
100 % print, 35,809,701 B, sha256 `ad4b736be95dfe86…`, label `plain`,
pitch 3.003) and `stage3p1-600dpi-vec.pgm` (the 90 % print, same size,
sha256 `af4f6cd90016de6e…`, label `vec`, pitch 2.709); the primer for
sizes.py was the typed chain's b.py of 2026-11-08 (3,512 B, sha256
`351d686f134efe23…`). The logs were written by these copies on 2026-11-09
(the probes were first run from the session's scratchpad on 2026-11-08
night with the same code and absolute paths). The scheme letters, the
read tags and every column are explained in probe2.py's docstring and in
the record.
