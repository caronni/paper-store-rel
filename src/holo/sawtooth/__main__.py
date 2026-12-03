"""`./confetti.py sawtooth`: one sawtooth file a scan (SAWTOOTH-SPLIT-
2026-11-26 section 6, SAWTOOTH-TRUTH-2026-11-27 section 3.9).

    sawtooth SCAN... (--dpi N | --dpi-force N)... (--format REF | --coding ID --printer ID) [--list LIST [--list-sign loss|gain]] [--facts FACTS] [--out DIR] [--workers N]

Each scan is declared as a decode declares it (`holo.receiver.cli`: one
`--dpi` or `--dpi-force` a scan, in order; the format by `--format` or by
`--coding` and `--printer`), opened and surveyed as the decode's intake
and survey open it (`scan.open_scan`), one after the other, and given its
BLIND file: measured (`measure`, `convert.file_of`) or, with `--list`, the
list's (`lists.file_of_list`, for one scan).  Its file is written to
`--out` (the current directory by default) as SCAN-STEM.sawtooth.json; an
existing file is not overwritten.  One line a scan on stdout: the lines
and joints per axis, the measured cell against the declared one, the dpi
it implies (measured axes only), apart and marked refused the reading of
an axis the declared-pitch check refused, the file written.  Exit 0 when
every file is written, 1 on an error, named on stderr.

With `--facts` (a decode's snapshot, `seen`), wherever the snapshot's
certified tiles SEE a scan the truth they give replaces the blind file's
lines and joints, and where they are blind the blind file stands; one
snapshot to resume from is written beside the files, named after the first
scan (`seen.RESUME_SUFFIX`).  Each scan's line then says what its tiles
read, what came from the truth, what was kept and removed, and how its
windows read the file back; after the lines, the next step
(`seen.next_step`): two argument lines to paste after `decode`, each after
its sentence, one that continues a decode that did not finish from the
snapshot (a finished decode resumes finished and places no window) and
one that decodes afresh, both naming every scan and every file written.

`--workers N` (default 1, refused under 1 in the decode's words) runs the
blind detector's bands on N threads that share the scan's planes (the
measuring mode's passes, and pass 1 where `--list` reads a region's device
size) and, with `--facts`, the reading of the certified tiles; every file
is the same for every N.
"""
from __future__ import annotations

import argparse
import math
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from holo.receiver import cli as receiver_cli
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.sawtooth_file import SawtoothFile

from . import convert, lists, measure, seen
from .scan import Scan, open_scan

#: The suffix of a written file, after the scan's stem.
SUFFIX: str = ".sawtooth.json"


def _parser(prog: str) -> argparse.ArgumentParser:
    parser = receiver_cli._Parser(
        prog=prog, description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scans", nargs="+", type=Path, metavar="SCAN")
    parser.add_argument("--dpi", action=receiver_cli._DeclaredDpi,
                        const=False, type=float, default=[], metavar="N",
                        help="a scan's declared dpi, one a scan in order")
    parser.add_argument("--dpi-force", dest="dpi",
                        action=receiver_cli._DeclaredDpi, const=True,
                        type=float, metavar="N",
                        help="declare a scan's dpi like --dpi (same order) "
                             "and make the survey take the declared pitch")
    parser.set_defaults(dpi_forced=[])
    parser.add_argument("--format", dest="format_ref", metavar="REF")
    parser.add_argument("--coding", metavar="ID")
    parser.add_argument("--printer", metavar="ID")
    parser.add_argument("--out", type=Path, default=Path("."), metavar="DIR",
                        help="the folder the files are written to (default "
                             "the current directory)")
    parser.add_argument("--list", dest="list_path", type=Path,
                        metavar="LIST",
                        help="a lab or version-2 line list, written as the "
                             "one scan's file instead of measuring it")
    parser.add_argument("--list-sign", choices=tuple(lists.LIST_SIGNS),
                        help="the sign of every list line that carries none")
    parser.add_argument("--facts", dest="facts_path", type=Path,
                        metavar="FACTS",
                        help="a decode's snapshot: where its certified "
                             "tiles see a scan, their truth replaces the "
                             "blind file's; a snapshot to resume from is "
                             "written beside the files")
    parser.add_argument("--workers", type=int, default=1, metavar="N",
                        help="the threads the blind detector's bands and, "
                             "with --facts, the certified tiles' reading "
                             "run on (default 1, one after the other); the "
                             "files are the same for every N")
    return parser


def _check_workers(args: argparse.Namespace) -> None:
    """`--workers` under 1 refused in the decode's words
    (`holo.receiver.cli`), in every mode."""
    if args.workers < 1:
        raise ValueError(f"--workers {args.workers} must be >= 1")


def _declared(args: argparse.Namespace) -> tuple[str, tuple[Path, ...]]:
    """The format and every scan's file to write, checked before a scan is
    opened: one dpi a scan, finite and positive; a list for one scan; a
    list sign only with a list; no file to overwrite."""
    if len(args.dpi) != len(args.scans):
        raise ValueError(f"exactly one --dpi or --dpi-force per scan: "
                         f"{len(args.scans)} scans, {len(args.dpi)} values")
    for scan, dpi in zip(args.scans, args.dpi):
        if not math.isfinite(float(dpi)) or float(dpi) <= 0:
            raise ValueError(f"declared dpi {dpi} for {scan} must be finite "
                             f"and positive")
    if args.list_path is not None and len(args.scans) != 1:
        raise ValueError(f"--list writes one scan's file: {len(args.scans)} "
                         f"scans given")
    if args.list_sign is not None and args.list_path is None:
        raise ValueError("--list-sign is the sign of a --list's lines")
    format_ref = receiver_cli._format_ref(args)
    outs = tuple(args.out / f"{Path(scan).stem}{SUFFIX}" for scan in args.scans)
    if len(set(outs)) != len(outs):
        raise ValueError("two scans would write one file: "
                         + ", ".join(sorted({str(o) for o in outs
                                             if outs.count(o) > 1})))
    written = list(outs)
    if args.facts_path is not None:
        written.append(seen.outputs(args.scans[0], args.out)[0])
    for out in written:
        if out.exists():
            raise ValueError(f"refusing to overwrite {out}")
    return format_ref, outs


def _cells(cells: dict[str, float | None]) -> str:
    return "/".join("-" if cell is None else f"{cell:.3f}"
                    for cell in cells.values())


def summary(file: SawtoothFile, out: Path, seen_words: str = "") -> str:
    """The scan's one line on stdout (the module doc), with what a
    snapshot's tiles saw (`seen.seen_words`) before the file written."""
    def axis(name: str) -> str:
        lines = sum(len(getattr(region, name).lines)
                    for region in file.regions)
        joints = len(getattr(file, f"joints_{name}"))
        return f"{name} {lines} lines {joints} joints"
    dpi = "/".join("-" if value is None else f"{value:.1f}"
                   for value in convert.implied_dpi(file).values())
    refused = convert.refused_cell_px(file)
    refused_dpi = convert.implied_dpi(file, refused)
    apart = "".join(f"; refused {name} {cell:.3f} px (dpi "
                    f"{refused_dpi[name]:.1f})"
                    for name, cell in refused.items() if cell is not None)
    return (f"{file.capture.name}: {axis('rows')}, {axis('cols')}; "
            f"cell {_cells(convert.measured_cell_px(file))} px against "
            f"{file.declared.cell_px:.3f} declared; implied dpi {dpi} "
            f"(declared {file.declared.dpi:g}){apart}; "
            + (f"{seen_words}; " if seen_words else "") + f"wrote {out}")


def blind_file(scan: Scan, args: argparse.Namespace) -> SawtoothFile:
    """The scan's blind file: the list's with `--list`, else measured."""
    if args.list_path is not None:
        return lists.file_of_list(lists.read_list(args.list_path), scan,
                                  args.list_sign, args.list_path.name,
                                  workers=args.workers)
    parts = measure.measure_capture(scan.planes(), scan.regions, scan.k,
                                    scan.declared_px, workers=args.workers)
    return convert.file_of(parts, scan.regions, scan.capture_entry(),
                           scan.declared())


def _one(path: Path, dpi: float, forced: bool, format_ref: str,
         args: argparse.Namespace) -> SawtoothFile:
    with tempfile.TemporaryDirectory(prefix="holo-sawtooth-") as work:
        return blind_file(open_scan(path, dpi, forced, format_ref,
                                    Path(work)), args)


def _with_facts(args: argparse.Namespace, format_ref: str,
                outs: tuple[Path, ...]) -> None:
    """The command with a snapshot (`seen.run`): every scan's line, then
    the next step."""
    scans = tuple(seen.Declared(Path(path), float(dpi), bool(forced))
                  for path, dpi, forced in zip(args.scans, args.dpi,
                                               args.dpi_forced))
    resume_path, decode_path = seen.outputs(args.scans[0], args.out)
    outcome = seen.run(scans, format_ref, args.facts_path, outs, resume_path,
                       decode_path, lambda scan: blind_file(scan, args),
                       args.workers)
    for scan in outcome.scans:
        print(summary(scan.file, scan.path, seen.seen_words(scan)),
              flush=True)
    print(f"wrote {outcome.resume_path}", flush=True)
    for line in seen.next_step(scans, format_ref, outcome):
        print(line, flush=True)


def main(argv: Sequence[str] | None = None,
         prog: str = "holo sawtooth") -> int:
    args = _parser(prog).parse_args(None if argv is None else list(argv))
    try:
        _check_workers(args)
        format_ref, outs = _declared(args)
        if args.facts_path is not None:
            _with_facts(args, format_ref, outs)
            return 0
        args.out.mkdir(parents=True, exist_ok=True)
        for path, dpi, forced, out in zip(args.scans, args.dpi,
                                          args.dpi_forced, outs):
            file = _one(path, float(dpi), bool(forced), format_ref, args)
            sawtooth_file.write(file, out)
            print(summary(file, out), flush=True)
    except (ValueError, KeyError, OSError) as exc:
        print(f"{prog}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(prog="python -m holo.sawtooth"))
