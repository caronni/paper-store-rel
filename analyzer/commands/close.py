"""`analyzer close`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

from .. import close as close_mod
from .. import ledger as ledger_mod
from ..types import VERDICT_CERTIFIED, VERDICT_CERTIFIED_LIST
from . import EXIT_WRONG
from ._shared import _load, _out_dir, common

SUMMARY = "production ∪ analyzer certificates through close_volume"


def arguments(item: Any) -> None:
    common(item)
    item.add_argument("--ledger", type=Path, default=None)
    item.add_argument(
        "--no-consistency", action="store_true",
        help="skip the fountain consistency check (one extra solve plus "
             "one re-encode of every certified symbol)")
    item.add_argument(
        "--localize", action="store_true",
        help="when the fountain is inconsistent, name the poisoned "
             "symbol(s), exclude them and close on the survivors")


def run(args: Any) -> int:
    run = _load(args)
    out = _out_dir(args)
    certs: dict = {}
    if args.ledger is not None:
        # STREAMED and last-write-wins: a ledger is gigabytes, and a key
        # a later generation re-attacked carries more than one row.
        for row in ledger_mod.iter_rows_latest(args.ledger):
            bits = (row.get("rungs") or {}).get("user_bits")
            if bits is not None and row.get("verdict") in (VERDICT_CERTIFIED, VERDICT_CERTIFIED_LIST):
                certs[(int(row["page"]), int(row["ty"]), int(row["tx"]),
                       str(row["stream_id"]))] = np.asarray(bits, np.uint8)
    result = close_mod.close(
        run, certs, out_dir=out,
        check_consistency=not bool(getattr(args, "no_consistency", False)),
        localize_poison=bool(getattr(args, "localize", False)))
    # The corrected bits are numpy vectors for a library caller; the JSON
    # keeps the sha and the flip count that `localize` already summarised.
    printable = {name: value for name, value in result.items()}
    if "localize" in printable:
        printable["localize"] = {
            name: value for name, value in printable["localize"].items()
            if name != "corrected_user_bits"}
    (out / "close.json").write_text(
        json.dumps(ledger_mod.jsonable(printable), indent=2), "utf-8")
    print(json.dumps(ledger_mod.jsonable(printable), indent=2))
    # Exit 0 ONLY on a VERIFIED close.  The verification is the payload
    # envelope's own sha (RULED 2026-09-04) — `close_volume` checks the
    # digest the emitter wrote inside the volume — and the recovered
    # bytes are in `<out>/payload.bin`, which is what `analyzer score`
    # can then be pointed at.
    if not result["verified"]:
        print(f"CLOSE NOT VERIFIED: status={result['status']} "
              f"reason={result.get('unverified_reason')}", file=sys.stderr)
        return EXIT_WRONG
    return 0
