"""`analyzer emit-plane`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .. import inputs as inputs_mod
from .. import planeview

SUMMARY = "one greyscale capture per RGB capture, one plane"


def arguments(item: Any) -> None:
    item.add_argument("--run-dir", required=True, type=Path,
                      help="a local run dir with rasters "
                           "(analyzer mirror builds one)")
    item.add_argument("--plane", default="C", choices=("C", "M", "Y"),
                      help="which cmy8 stream to unmix (default C)")
    item.add_argument("--out", required=True, type=Path,
                      help="directory for the TIFFs and sidecars")
    item.add_argument("--lanes", default=inputs_mod.LANES_FINEST_COVERING,
                      choices=inputs_mod.LANE_POLICIES,
                      help="lane policy for the run's certificates")
    item.add_argument("--unmix", default="lane",
                      choices=planeview.emit.UNMIX_SCOPES,
                      help="mixing-fit scope: lane (12 sampled tiles) "
                           "or page (96)")
    item.add_argument("--page", type=int, default=0,
                      help="which printed page to fit the mix on")
    item.add_argument(
        "--format-ref", dest="format_ref", default=None,
        help="replace the format id the run's RunOpen declares")


def run(args: Any) -> int:
    run = inputs_mod.load_run(args.run_dir, lanes=args.lanes,
                              format_ref=args.format_ref)
    try:
        emissions = planeview.emit_run(
            run, args.out, stream_id=args.plane, page=int(args.page),
            unmix_scope=args.unmix)
    except planeview.EmitError as error:
        print(f"EMIT REFUSED: {error}", file=sys.stderr)
        return 1
    manifest = [item.as_json() for item in emissions]
    out = Path(args.out)
    (out / f"emit-plane-{args.plane}.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True), "utf-8")
    for item in emissions:
        print(f"{item.basename}: {item.out_path} "
              f"{item.shape_yx[0]}x{item.shape_yx[1]} @ {item.dpi} dpi  "
              f"w=({item.functional_w[0]:+.4f}, {item.functional_w[1]:+.4f}, "
              f"{item.functional_w[2]:+.4f})  "
              f"anchors paper {item.paper_anchor:+.4f} / ink "
              f"{item.ink_anchor:+.4f} "
              f"({item.n_paper_labels}/{item.n_ink_labels} labels)  "
              f"span {item.span_bright_score:+.3f}..."
              f"{item.span_dark_score:+.3f} over {item.span_pixels} px "
              f"-> paper u8 {item.paper_level_u8:.0f} / ink "
              f"{item.ink_level_u8:.0f}  "
              f"clipped {item.clipped_low_fraction:.2e} low (signal) / "
              f"{item.clipped_high_fraction:.2e} high (platen)  "
              f"levels p1/p50/p99 "
              f"{'/'.join(str(v) for v in item.level_percentiles_u8)}  "
              f"{item.fraction_inside_span:.3f} inside the span  "
              f"sha {item.out_sha256[:12]}")
    print(f"{len(emissions)} capture(s) -> {out}")
    return 0
