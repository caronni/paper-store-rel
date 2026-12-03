"""`analyzer score`."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from .. import ledger as ledger_mod
from . import EXIT_WRONG
from ._shared import _config, knob_door

SUMMARY = "OFFLINE: ledger(s) + a payload -> score.jsonl + score.md"

EPILOG = """NO RUN COMMAND TAKES A PAYLOAD (RULED 2026-09-04).  `--gt-dir` and
`--payload` live on ONE door, `score`, and it is the only one that
imports `analyzer.truth`; everything above it decides blind.  The
payload `score` reads may be the emitted one or the one `close` wrote —
the envelope verified it either way.
"""


def arguments(item: Any) -> None:
    item.add_argument("--ledger", required=True, type=Path,
                      action="append", dest="ledgers",
                      help="analyzer ledger.jsonl; repeatable")
    item.add_argument("--payload", required=True, type=Path,
                      help="the payload to score against: the emitted "
                           "one, or the payload.bin a close wrote")
    item.add_argument("--gt-dir", type=Path,
                      help="generation dir; sha-gates the payload against "
                           "its manifest and supplies the emitted cell "
                           "field for the cell-level splits")
    item.add_argument("--run-dir", type=Path,
                      help="the run dir; enables the detector columns "
                           "(cell error, d', AUC, R, the waterfall) by "
                           "recomputing the default arm's evidence")
    item.add_argument("--out", required=True, type=Path)
    item.add_argument("--format-ref", dest="format_ref", default=None,
                      help="override the format ref the ledger headers "
                           "declare")
    item.add_argument("--seed", type=int, default=20260903)
    item.add_argument("--workers", type=int, default=4)
    item.add_argument("--cover-fraction", type=float, default=0.9)
    item.add_argument("--halo-cells", default=None,
                      metavar="WIDTH|C=..,M=..,Y=..")
    item.add_argument("--arms", default=None,
                      help="the FIRST arm is the one whose evidence is "
                           "recomputed and scored")
    item.add_argument("--limit", type=int, default=None,
                      help="score the evidence of at most this many rows "
                           "(certificates and rungs are always all)")
    item.add_argument("--pages", type=int, default=None,
                      help="printed pages the GT reconstruction covers; "
                           "taken from --run-dir when given, else 1 "
                           "(sheet J needs 2)")
    item.add_argument("--maps", action="store_true",
                      help="write the bits-wrong PNG per plane")
    knob_door(item)


def run(args: Any) -> int:
    """The ONE door that opens a payload — and it decodes nothing."""
    from .. import score as score_mod
    try:
        header = score_mod.score(
            args.ledgers, args.payload, args.out, gt_dir=args.gt_dir,
            run_dir=args.run_dir, format_ref=args.format_ref,
            config=_config(args), limit=args.limit,
            n_pages=args.pages)
    except (score_mod.ScoreError, truth_error()) as error:
        print(f"SCORE REFUSED: {error}", file=sys.stderr)
        return 1
    print(header["report"])
    if args.maps:
        _header, rows = ledger_mod.read_rows(Path(args.out)
                                             / score_mod.SCORE_ROWS)
        written = score_mod.render_maps(rows, args.out)
        print(f"maps: {len(written)} PNG(s) in {args.out}")
    if header["n_wrong"] or header["n_false_accept"]:
        print(f"CERTIFICATES DISAGREE WITH THE PAYLOAD: "
              f"{header['n_wrong']} wrong, {header['n_false_accept']} false "
              f"accept(s)", file=sys.stderr)
        return EXIT_WRONG
    return 0


def truth_error() -> type:
    """`analyzer.truth`'s error class, imported at CALL time.

    The scoring module is the only importer of `analyzer.truth` in the
    package, and this module's `run` is the only command that reaches
    it — the dispatcher imports every present command module, so a
    module-level import here would put truth on every run command's
    import graph, which is the thing the ruling forbids and the
    import-set test checks.
    """
    from .. import truth as truth_mod
    return truth_mod.TruthError
