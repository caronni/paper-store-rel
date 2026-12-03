"""run.py: one `python -m holo.sawtooth` run of a frozen tree, with the detector's per-region record
written beside the file.

    cd FROZEN_TREE && PYTHONPATH=src python -P .../measure/sawtooth_confetti/run.py \
        --records OUT.regions.json [--no-acceptance] -- SCAN --dpi N --format REF --out DIR [...]

Run from the frozen tree's root with `PYTHONPATH=src` and `-P`, so that `holo` is that tree's and
nothing of the worktree enters (checked: `holo.__file__` must lie under the current directory).
The command runs as it is (`holo.sawtooth.__main__.main`); two things are added in this process
only:

- `--records`: `measure.measure_capture` is wrapped so that its result (the detector's profile of
  every survey region, before the file's merge of joints) is written as JSON: per region its box,
  and per axis whether it was measured and why not, the schedule gate's verdict, the device pitch,
  the measured field along the axis, the count of lines, and every joint the region read
  (position in native px by edge, size, sign, bands).  The file the command writes is unchanged.
- `--no-acceptance`: the joint acceptance of step B (`detect._axis.fixed_bands`) answers a count
  no candidate fails, as scratch/e049-truth-lines/blind-now/no_acceptance.py does; each call's
  real answer is recorded (`acceptance` in the records).  A tree without the function refuses.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

#: The count the switched-off acceptance answers: more bands than any axis holds.
NO_ACCEPTANCE_BANDS: int = 10 ** 9


def _num(value: Any) -> float | None:
    value = float(value)
    return value if math.isfinite(value) else None


def _joint(joint: Any) -> dict[str, Any]:
    return dict(position_px=_num(joint.position_px), size_px=_num(joint.size_px),
                size_if_doubled_px=_num(joint.size_if_doubled_px), sign=int(joint.sign),
                bands=int(joint.stats.get("bands") or 0), kind=str(joint.kind),
                origin=str(joint.origin))


def _axis(profile: Any, name: str) -> dict[str, Any]:
    axis = profile.axis(name)
    record = (profile.suspicion or {}).get(name) or {}
    return dict(measured=bool(axis.measured), reason=str(axis.reason),
                verdict=None if not record else str(record.get("verdict")),
                strong_dropped_tracks=record.get("strong_dropped_tracks"),
                device_pitch_px=_num(axis.device_pitch_px),
                field_px=[_num(axis.field_px[0]), _num(axis.field_px[1])],
                n_bands=int(axis.n_bands), lines=len(axis.lines),
                joints=[_joint(joint) for joint in axis.joints])


def region_records(parts: Any, regions: Any) -> list[dict[str, Any]]:
    """The detector's per-region record of one capture (the module doc)."""
    boxes = {int(region.region_index): region for region in regions}
    out = []
    for index, profile in parts:
        region = boxes[int(index)]
        out.append(dict(index=int(index),
                        origin_yx=[int(v) for v in region.origin_yx],
                        extent_px=[int(v) for v in region.extent_px],
                        measured=bool(profile.measured), reason=str(profile.reason),
                        rows=_axis(profile, "rows"), cols=_axis(profile, "cols")))
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="run.py")
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--no-acceptance", action="store_true")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command

    import holo
    tree = Path(os.getcwd()).resolve()
    if tree not in Path(holo.__file__).resolve().parents:
        raise SystemExit(f"holo is {holo.__file__}, not under {tree}")
    from holo.sawtooth import __main__ as command_main
    from holo.sawtooth import measure
    from holo.sawtooth.detect import _axis

    acceptance: list[dict[str, Any]] = []
    if args.no_acceptance:
        real_fixed = getattr(_axis, "fixed_bands", None)
        if real_fixed is None:
            raise SystemExit("this tree has no joint acceptance (detect._axis.fixed_bands)")

        def no_acceptance(m: Any, pitch: float, tol_step: float) -> int:
            acceptance.append(dict(pos_med=_num(m.get("pos_med", float("nan"))),
                                   J_med=_num(m.get("J_med", float("nan"))),
                                   fixed=int(real_fixed(m, pitch, tol_step)),
                                   n_meas=int(m.get("n_meas") or 0),
                                   support=_num(m.get("support", float("nan")))))
            return NO_ACCEPTANCE_BANDS
        setattr(_axis, "fixed_bands", no_acceptance)

    captures: list[dict[str, Any]] = []
    real_measure = measure.measure_capture

    def recorded(planes: Any, regions: Any, *rest: Any, **kwargs: Any) -> Any:
        parts = real_measure(planes, regions, *rest, **kwargs)
        captures.append(dict(shape_hw=[int(v) for v in planes[0].shape],
                             survey_regions=len(regions),
                             regions=region_records(parts, regions)))
        return parts
    measure.measure_capture = recorded

    code = int(command_main.main(command, prog="python -m holo.sawtooth"))
    args.records.write_text(json.dumps(dict(tree=str(tree), command=command,
                                            no_acceptance=bool(args.no_acceptance),
                                            exit=code, captures=captures,
                                            acceptance=acceptance), indent=1) + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
