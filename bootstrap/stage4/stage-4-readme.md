# Stage 4 of the paper-store bootstrap: the full receiver

This is the fourth stage of the bootstrap chain. It is the full (but
comment-less) receiver of the paper-store project, as represented by
github.com/caronni/paper-store-rel, tag release-2-export.

- `src/holo/receiver`: the reader of the dense pages, any family, any rung;
- `analyzer`: for the hard cases in cmy8, recovers what the receiver alone could not.
  This is a cut that holds five of its commands, ladder, export-facts,
  union-base, close and merge-facts; the whole analyzer comes with the release;

What to do:

1. `python3 stage-4-driver.py setup` creates the Python environment.
   Use Python 3.11 or newer, I recommend Python 3.14t or newer, with
   free threading. The packages are named in requirements.txt.
2. Scan the pages of the next stage, the full release: colour, 1200 or
   2400 dpi, one tiff file per page. Giving scans of the same page, lightly
   shifted, or turned 90 degrees can help.
3. `python3 stage-4-driver.py decode --format <the id printed in the pages'
   margin> --dpi <1200 or 2400> <your scans>` reads them and writes the
   release volume, `payload.bin`. Run `python3 stage-4-driver.py` alone and
   it asks for everything. The receiver does not read the resolution from
   the files, so it is yours to state. If the receiver stops at once because
   its own survey of the page votes another pitch than the printed row
   declares, run the receiver yourself from this folder: the command the
   driver printed after `running:`, with `PYTHONPATH=src:.` in front (the
   driver sets it for the receiver; the printed line does not show it) and
   `--dpi-force <dpi>` in place of each `--dpi <dpi>` (needed at 1200 dpi
   in 2026).
4. When the volume is the full release, `payload.bin` is a tar archive:
   `tar xf payload.bin`, or `python3 -m tarfile -e payload.bin`, gives
   `e.py` and `e.ata`. Run `python3 e.py paper-store-rel --stage4 <this
   folder> --jobs <N>`, with this folder as d.py unpacked it, nothing
   edited. Python 3.11 or newer; about 1.6 GB of memory a worker. e.py
   prints the git line and `tree id OK`; `paper-store-rel` is then the
   tag's tree, byte for byte, as a shallow clone.

If a decode stops, or you have more scans:

The receiver saves what it has learned every 5 minutes and when you stop it
with one Ctrl-C, as `release/run.<pid>/facts.npz`. To go on from there, run
the receiver as the driver ran it (the driver prints the command it runs;
put `PYTHONPATH=src:.` in front, as the driver does), with `--resume release/run.<pid>/facts.npz` added, a new `--out` and a new
`--run-dir`, the same scans in the same order and any new scans after them.
One `--dpi` per scan, in order. Leaving a scan out crashes the fold.

If the volume did not close:

`python3 stage-4-driver.py analyze --run-dir release/run.<pid>` runs the
analyzer over what the receiver learned and mints certificates it could not.
They go back into the decode in two steps:

    PYTHONPATH=src:. env/bin/python -m analyzer export-facts \
        --snapshot release/run.<pid>/facts.npz \
        --ledger release/analyzer/ledger.jsonl \
        --out release/analyzer-export/facts.npz

then the receiver resumed on that file, as above. The analyzer's default is
the first pass. To squeeze out the last tiles, the maximal pass as the
record ran it, slower by about four times and hungry for memory (one sheet:
43 minutes and 11 GB at 14 workers; a hard one: 40 hours and 65 GB):

    PYTHONPATH=src:. env/bin/python -u -m analyzer ladder \
        --run-dir release/run.<pid> --targets residue \
        --profile everything+patch+pure --halo-cells C=48,M=48,Y=32 \
        --rungs L0,L1,L2,L4,L3,L3f,L7,L7c --cover-fraction 0.5 \
        --fixed-point --max-generations 16 --workers 4 \
        --out release/analyzer-max

Fewer workers need less memory. Export and resume as above. 

Three more commands are in the cut. `close` closes the volume over a run's
certificates and, with `--ledger`, those of an analyzer ledger, and writes
`payload.bin` when the volume closes; the analyzer's pass does this itself,
into `release/analyzer` when the driver runs it. `union-base` makes a new
run folder that links the old one's large files instead of copying them and
uses an exported `facts.npz`; an analyzer pass over it starts from what the
last one minted. `merge-facts` adds to a run's `facts.npz` the certificates
of another decode of the same volume, from other scans or other pages; it
needs the format id as you gave it to the decode, and you resume the
receiver on the result with the run's own scans.
`PYTHONPATH=src:. env/bin/python -m analyzer --help` lists the commands;
put a command's name before `--help` for its flags.

The release is the whole project with every document, this directory among
them in full.

MIT licence, [LICENSE](LICENSE), (c) by Germano Caronni <gec@acm.org> in 2026. Happy bootstrap!
