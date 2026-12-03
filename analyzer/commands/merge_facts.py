"""`analyzer merge-facts`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import export_facts as export_mod
from .. import ledger as ledger_mod
from .. import merge_facts as merge_mod
from . import EXIT_WRONG

SUMMARY = ("snapshot + other runs' snapshots -> a snapshot holo3 can resume "
           "(their certificates; --fields their page fields)")


def arguments(item: Any) -> None:
    item.add_argument("--base", required=True, type=Path,
                      metavar="SNAPSHOT",
                      help="the facts.npz of the run to resume; its facts "
                           "are kept verbatim and decide the scans the "
                           "resume declares (never overwritten)")
    item.add_argument("--from", required=True, type=Path, action="append",
                      dest="sources", metavar="SNAPSHOT",
                      help="another run's facts.npz of the SAME volume; "
                           "only its certificates are taken (and its "
                           "plane fields with --fields); repeatable")
    item.add_argument("--format-ref", dest="format_ref", required=True,
                      metavar="REF",
                      help="the volume's format ref as the decode command "
                           "spells it; its row gives the grid, the streams "
                           "and the bit counts every certificate must fit")
    item.add_argument("--out", required=True, type=Path,
                      help="the new snapshot (must not exist); its "
                           "manifest is written beside it as "
                           "<out>.manifest.json")
    item.add_argument("--max-pages", dest="max_pages", type=int,
                      default=None, metavar="N",
                      help="pages of the volume; a fact on a page at or "
                           "beyond is refused (certificates) or skipped "
                           "(fields); default the format row's own bound")
    item.add_argument("--allow-no-overlap", dest="allow_no_overlap",
                      action="store_true",
                      help="accept a source that shares no certificate key "
                           "with what came before it (pages split across "
                           "runs by design)")
    item.add_argument("--fields", action="store_true",
                      help="also carry the plane fields of pages the base "
                           "has none for, one source per page, at ordinal "
                           f"{merge_mod.CARRIED_FIELD_ORDINAL}")
    item.add_argument("--fields-min-support", dest="fields_min_support",
                      type=float, default=0.0, metavar="FRACTION",
                      help="skip a source's page whose field has a plane "
                           "with a smaller share of tiles with support > 0; "
                           "the page passes to the next --from holding it "
                           "(default 0.0 carries all)")
    item.add_argument("--dry-run", action="store_true",
                      help="print the manifest and write nothing")


def run(args: Any) -> int:
    try:
        manifest = merge_mod.merge(
            args.base, args.sources, args.out, format_ref=args.format_ref,
            max_pages=args.max_pages,
            allow_no_overlap=bool(args.allow_no_overlap),
            fields=bool(args.fields),
            fields_min_support=float(args.fields_min_support),
            dry_run=bool(args.dry_run))
    except export_mod.ExportError as error:
        print(f"MERGE REFUSED: {error}", file=sys.stderr)
        return EXIT_WRONG
    print(json.dumps(ledger_mod.jsonable(manifest), indent=2))
    n_base = manifest["base"]["n_certificates"]
    line = (f"{'DRY RUN, nothing written' if args.dry_run else args.out}: "
            f"{n_base} + {manifest['added']} = "
            f"{manifest['output']['n_certificates']} certificates "
            f"({manifest['already_there_same_bits']} already there with the "
            f"same bits, 0 conflicts)")
    if args.fields:
        fields = manifest["fields"]
        line += (f"; {len(fields['carried'])} plane fields carried at "
                 f"ordinal {fields['carried_ordinal']}, "
                 f"{len(fields['skipped'])} skipped")
    print(line)
    return 0
