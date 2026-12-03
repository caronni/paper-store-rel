"""`analyzer ladder`."""

from __future__ import annotations

import json
import sys
from typing import Any, Sequence

from .. import close as close_mod
from .. import fixedpoint as fp
from .. import ledger as ledger_mod
from .. import stopdoor as doors_mod
from ._shared import (DEFAULT_MAX_GENERATIONS, _census, _config, _load,
                      _out_dir, _targets, common, knob_door)

SUMMARY = "the full pass: evidence, combination, ladder, fixed point"


def arguments(item: Any) -> None:
    common(item)
    item.add_argument("--targets", default="residue",
                      help="residue | band:dead | band:marginal | "
                           "stream:C | list FILE | "
                           "'open-after LEDGER[,LEDGER]'")
    item.add_argument("--arms", default=None)
    item.add_argument("--rules", default=None)
    item.add_argument("--rungs", default=None)
    item.add_argument(
        "--fixed-point", action="store_true",
        help="run the cascade to convergence under the default cap "
             f"({DEFAULT_MAX_GENERATIONS}); with --max-generations "
             "that cap bounds the convergence")
    item.add_argument(
        "--max-generations", type=int, default=None, metavar="N",
        help="run up to N generations, stopping early the moment a "
             "generation re-attacks nothing; usable on its own "
             "(neither flag = ONE generation)")
    item.add_argument("--limit", type=int, default=None,
                      help="stop after this many targets (a smoke run)")
    item.add_argument("--progress-every", type=int,
                      default=fp.PROGRESS_EVERY,
                      help="a progress tick on stderr every N finished "
                           "keys (0 = generation lines only); SIGUSR1 "
                           "or ctrl-T prints a status line any time")
    item.add_argument(
        "--checkpoint-minutes", dest="checkpoint_minutes", type=float,
        default=fp.CHECKPOINT_MINUTES, metavar="M",
        help=f"write {fp.CHECKPOINT_NAME} beside the ledger every M "
             f"minutes (0 disables); it carries the generation, the "
             f"key counts, the exposure, the knobs and the peak RSS, "
             f"and it names the recovery recipe — there is no "
             f"--resume")
    item.add_argument("--no-maps", action="store_true")
    knob_door(item)


def _operator_line(line: str) -> None:
    print(line, file=sys.stderr, flush=True)


def _pass(args: Any, *, rungs: Sequence[str] | None = None) -> int:
    run = _load(args)
    rows = _census(run, args)
    targets = _targets(rows, args.targets)
    if args.limit is not None:
        targets = targets[:int(args.limit)]
    overrides: dict[str, Any] = {}
    if rungs is not None:
        overrides["rungs"] = tuple(rungs)
        overrides["rules"] = ("sum",)
    config = _config(args, **overrides)
    print(f"targets {len(targets)}  arms {len(config.arms)}  "
          f"rules {config.rules}  rungs {config.rungs}  "
          f"workers {config.workers}  "
          # R1: the cap the pass actually runs under, said out loud — a
          # discarded `--max-generations` was invisible until the ledger.
          f"generations <={config.max_generations}")
    every = int(getattr(args, "progress_every", fp.PROGRESS_EVERY))
    # THE OUT DIR AND THE LEDGER BEFORE THE FIRST KEY (2026-09-13).  Both
    # used to be made after `fp.run` returned, so the pass killed on
    # 09-10 at 350 keys and 51 certificates left NOTHING behind — and the
    # rows it was holding to write them were the process's largest
    # object.  Now the header goes down first, each row as its generation
    # folds it, each certificate as it lands (`mints.jsonl`), and a
    # checkpoint at the first key boundary after each half hour.
    out = _out_dir(args)
    name = "ledger" if rungs is None else "ledger-read"
    ledger_path = out / f"{name}.jsonl"
    writer = ledger_mod.LedgerWriter(ledger_path)
    minutes = float(getattr(args, "checkpoint_minutes",
                            fp.CHECKPOINT_MINUTES))
    checkpoint = fp.Checkpointer(out / fp.CHECKPOINT_NAME, minutes=minutes,
                                 emit=_operator_line)
    _operator_line(
        f"ledger {ledger_path} (streamed), mints {writer.mints_path}, "
        f"checkpoint {'off' if minutes <= 0 else f'every {minutes:g} min'}"
        + ("" if not writer.kept_aside else
           "; kept aside " + ", ".join(str(moved)
                                       for moved in writer.kept_aside))
        + f"; {doors_mod.RECOVERY_RECIPE}")

    try:
        result = fp.run(run, targets, config, census_rows=rows,
                        progress=_operator_line,
                        progress_every=every if every > 0 else len(targets) + 1,
                        writer=writer, checkpoint=checkpoint,
                        fixed_point=bool(getattr(args, "fixed_point", False)))
    except BaseException:
        writer.close()          # what it has written stays readable
        raise
    writer.finish(result.header)
    close_row = None
    if rungs is None:
        certs = dict(result.certified)
        if result.header.get("stop_reason") == fp.STOP_INTERRUPTED:
            # The stop door's products (2026-09-07): a pass the operator
            # stopped owes the same close an exhausted one writes, and
            # the exported snapshot their next holo3 `--resume` reads —
            # each guarded, each printing its own outcome.
            close_row = doors_mod.interrupt_products(
                run, certs, out, ledger_path=ledger_path,
                emit=_operator_line)
        else:
            close_row = close_mod.close(run, certs, out_dir=out)
            (out / "close.json").write_text(
                json.dumps(ledger_mod.jsonable(close_row), indent=2), "utf-8")
        result.close_row = close_row
        # The pass's blind cross-check, beside its ledger (PAGE-FIELD-PLAN
        # A2): the pooled `field2` fields the run's own arms fitted, in
        # the schema `measure/page_field/compare.py --analyzer` reads,
        # each carrying the revision of the production field that STOOD
        # for that (page, plane).  So `--fields <production> --analyzer
        # field2.json` is the consistency check of what THIS pass read;
        # the standalone measurement is phase C's.
        #
        # GUARDED, in the stop door's spelling: this is a product, never
        # the pass.  It is written mid-sequence, before `ledger.md`, the
        # maps and the summary, and a raise here would cost a multi-hour
        # ladder all three over a diagnostic.
        try:
            product = fp.write_field2_product(
                run, config, out / fp.FIELD2_PRODUCT_NAME,
                pass_token=result.header.get("pass_token"))
            print(f"field2: {len(product['fields'])} pooled field(s) in "
                  f"{out / fp.FIELD2_PRODUCT_NAME}")
        except Exception as error:          # a product, never the pass
            _operator_line(f"field2: the product FAILED "
                           f"({type(error).__name__}: {error})")
    # The report reads the LEDGER, not the pass: `result.rows` is empty
    # on a streamed pass, and the file is the one artefact that carries
    # every row — the last one per key, the superseded attempts counted
    # and skipped, a half-written line tolerated and counted.
    stats = ledger_mod.ReadStats()
    summary = ledger_mod.summarize(
        ledger_mod.iter_rows_latest(ledger_path, stats=stats),
        header=result.header, close_row=close_row)
    (out / f"{name}.md").write_text(summary, "utf-8")
    print(f"ledger {ledger_path}: {stats.rows} row(s) read, "
          f"{stats.superseded} superseded, {writer.n_mints} mint(s) in "
          f"{writer.mints_path}"
          + (f", {stats.truncated_lines} TRUNCATED line(s)"
             if stats.truncated_lines else ""))
    if rungs is None and not args.no_maps:
        written = ledger_mod.render_maps(
            ledger_mod.iter_rows_latest(ledger_path), out,
            tiles_yx=run.tiles_yx, live_pages=run.live_pages)
        print(f"maps: {len(written)} PNG(s) in {out}")
    print(summary)
    return 0


def run(args: Any) -> int:
    return _pass(args)
