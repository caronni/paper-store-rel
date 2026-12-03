"""measure/steps_sheets/panes.py: each run's pane A into the record at a small size (2026-11-23).

For every run dir given, every pane-capture-N.png (pane A: the step profile's lines in blue and its
joints in magenta over the capture, DIAG-DESIGN section 3A) is copied to
measure/steps_sheets/panes/<name>-<capture>.png, downscaled to 450 px wide (PIL, Lanczos), where
<name> is the captures.py entry the run dir is named after and <capture> the capture's first 12 hex
(its CaptureOpen ordinal N is the pane's selector).  Read only on the run dirs.

usage: python measure/steps_sheets/panes.py RUN_DIR [RUN_DIR ...]
"""
from __future__ import annotations

import json
import pathlib
import sys

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import captures  # noqa: E402

WIDTH = 450


def entry_name(run: pathlib.Path) -> str:
    names = sorted((s["name"] for s in captures.SHEETS), key=len, reverse=True)
    for n in names:
        if run.name.startswith(n + "-"):
            return n
    return run.name


def ordinals(run: pathlib.Path) -> dict[int, str]:
    out = {}
    ev = run / "events.jsonl"
    if ev.is_file():
        for line in open(ev):
            if '"CaptureOpen"' in line:
                e = json.loads(line)
                out[int(e.get("ordinal", 0))] = str(e["capture"])[:12]
    return out


def main(argv) -> int:
    dest = HERE / "panes"
    dest.mkdir(exist_ok=True)
    for arg in argv:
        run = pathlib.Path(arg)
        name = entry_name(run)
        caps = ordinals(run)
        for png in sorted(run.glob("pane-capture-*.png")):
            n = int(png.stem.rsplit("-", 1)[1])
            im = Image.open(png)
            h = round(im.height * WIDTH / im.width)
            out = dest / f"{name}-{caps.get(n, str(n))}.png"
            im.convert("RGB").resize((WIDTH, h), Image.LANCZOS).save(out, optimize=True)
            print(f"{png} -> {out} ({im.width}x{im.height} -> {WIDTH}x{h})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
