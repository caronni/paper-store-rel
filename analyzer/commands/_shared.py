"""What the run commands share: their flags, their configuration and the
target grammar."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from . import EXIT_WRONG
from .. import frame as frame_mod
from .. import inputs as inputs_mod
from .. import residue as residue_mod
from .. import unionbase as unionbase_mod
from ..calibrate import CTX_MODES
from ..types import (with_profile, AnalyzerConfig, DEFAULT_ARMS,
                     DEFAULT_LADDER_RUNGS, DEFAULT_RULES, KNOWN_RUNGS,
                     PROFILES, RESERVED_KNOBS)


#: The cap `--fixed-point` runs to convergence under, which is the
#: library's own default and not a second number kept here (R1,
#: 2026-09-06).
DEFAULT_MAX_GENERATIONS: int = AnalyzerConfig.max_generations

#: Knob names the CLI REFUSES (W8 B1, APPROACHES §4.0 ruling 8): each is
#: derived inside `blind_key` and assigned there unconditionally, so a
#: value from the command line would be a lie about where it came from.
#: ONE tuple, `types.RESERVED_KNOBS`, re-exported here (the review of
#: 2026-09-06: two copies is two ways for the parse-time refusal and
#: `blind_key`'s own to drift apart).
__all_reserved__ = RESERVED_KNOBS


class KnobError(ValueError):
    """A `--knob` the CLI will not pass on."""


def _list(value: str | None, fallback: Sequence[str]) -> tuple[str, ...]:
    if not value:
        return tuple(fallback)
    return tuple(name.strip() for name in value.split(",") if name.strip())


def parse_knob(item: str) -> tuple[str, Any]:
    """``KEY=VALUE`` -> ``(key, value)``; VALUE is JSON when it parses.

    `branches=state` is the string `"state"`, `ctx_state=true` is `True`,
    `patch_shrinkage=0.01` is a float, `L2=[{"mode": ...}]` is a list.  A
    reserved name is refused with a message, never silently dropped.
    """
    name, separator, raw = str(item).partition("=")
    name = name.strip()
    if not separator or not name:
        raise KnobError(f"--knob wants KEY=VALUE, got {item!r}")
    if name in RESERVED_KNOBS:
        raise KnobError(
            f"knob {name!r} is reserved: it is derived inside blind_key and "
            f"assigned there (reserved: {', '.join(RESERVED_KNOBS)})")
    try:
        value: Any = json.loads(raw)
    except json.JSONDecodeError:
        value = raw
    return name, value


def parse_knobs(items: Sequence[str] | None) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for item in items or ():
        name, value = parse_knob(item)
        out[name] = value
    return out


def common(item: argparse.ArgumentParser) -> None:
    item.add_argument("--run-dir", required=True, type=Path)
    item.add_argument("--out", required=True, type=Path,
                      help="artefact directory")
    item.add_argument(
        "--format-ref", dest="format_ref", default=None,
        help="replace the format id the run's RunOpen declares (a "
             "format id IS the AES seed; sheet J needs "
             "L:c2-cmy8-r0547@53x37 — PLAN §6)")
    item.add_argument("--seed", type=int, default=20260903)
    item.add_argument("--workers", type=int, default=4)
    item.add_argument("--cover-fraction", type=float, default=0.9)
    item.add_argument("--profile", default=None,
                      help="a named measured configuration from "
                           "types.PROFILES (e.g. everything, patch, "
                           "everything+patch, pure); it supplies what "
                           "the operator did not say — an explicit "
                           "--arms/--rules/--rungs/--halo-cells/"
                           "--ctx-mode/--no-reroll/--reroll-only-arms "
                           "WINS over it (W8 B5)")
    item.add_argument("--halo-cells", default=None,
                      metavar="WIDTH|C=..,M=..,Y=..",
                      help="override the per-stream halo (production "
                           "is 16 C, 16 M, 32 Y).  A bare width sets "
                           "all three; the per-plane spelling "
                           "C=48,M=48,Y=32 names them and must name "
                           "every one (2026-09-07: `--halo-cells 48` "
                           "is 48/48/48, which is NOT the wide-halo "
                           "profile's 48/48/32)")
    item.add_argument("--ctx-mode", dest="ctx_mode", default=None,
                      choices=CTX_MODES,
                      help="the calibration's context stage "
                           "(default production); `none` is the control, "
                           "`local5` the 5x5-neighbourhood fit for "
                           "label-starved bands")
    item.add_argument("--no-reroll", dest="no_reroll",
                      action="store_true",
                      help="turn the re-roll across the unselected arms "
                           "OFF (it is ON by default and minted ~240 of "
                           "sheet H's 508 certificates)")
    item.add_argument(
        "--reroll-only-arms", dest="reroll_only_arms", default=None,
        metavar="ARM[,ARM]",
        help="PLACE these arms in the re-roll only (W8 B8): they are "
             "computed for a key the battery could NOT close and never "
             "for one it did, and they can never win the select fold.  "
             "The one-pass door to what the `patch-then-pure` and "
             "`everything+patch+pure` profiles name; the ledger header "
             "records it and a certificate says reroll:<arm>")
    item.add_argument("--pages", type=str, default=None)


def knob_door(item: argparse.ArgumentParser) -> None:
    item.add_argument(
        "--knob", action="append", default=None, metavar="KEY=VALUE",
        help="a library knob (JSON value, else a string), repeatable; "
             "merged AFTER --profile so the operator's value wins; "
             f"reserved: {', '.join(RESERVED_KNOBS)}")


# ------------------------------------------------------------- plumbing

def _out_dir(args: Any) -> Path:
    path = Path(args.out)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _load(args: Any) -> Any:
    """The run dir, and nothing else (RULED 2026-09-04).

    This function used to load ground truth beside it whenever
    `--gt-dir/--payload` were given, which is how truth reached every
    command in the file.  Both flags are gone from every run command;
    scoring is `analyzer score`, offline.
    """
    return inputs_mod.load_run(
        args.run_dir, format_ref=getattr(args, "format_ref", None))


#: The flags a profile may NOT overrule (W8 B5, APPROACHES §4.0 ruling 5).
#: Each maps the `args` attribute the operator sets to the
#: `AnalyzerConfig` field it lands in; a profile supplies only what the
#: operator did not say.
EXPLICIT_OVER_PROFILE: tuple[tuple[str, str], ...] = (
    ("arms", "arms"), ("rules", "rules"), ("rungs", "rungs"),
    ("halo_cells", "halo_cells"), ("ctx_mode", "ctx_mode"),
    ("no_reroll", "reroll"), ("reroll_only_arms", "reroll_only_arms"))


class NameRefused(ValueError):
    """An arm, rule or rung name the CLI will not pass on (W8 B5)."""


def _validate_names(config: AnalyzerConfig) -> None:
    """Refuse a misspelled arm, rule or rung BEFORE the run dir is opened.

    Every one of these names is checked deep inside a pass today — an arm
    at the first `evidence_for`, a rung inside a worker at the first key,
    a rule at the first `combine` — so a typo in a fourteen-worker union
    pass surfaced as a per-row refusal, or as hours of work that produced
    nothing.  The names are cheap to check and the check costs one import
    the CLI already carries.  Nothing here is a policy: the sets are the
    dispatch tables themselves (`arms.parse_arm`, `combine.RULES`,
    `types.KNOWN_RUNGS`).
    """
    from ..arms import ArmError, parse_arm
    from ..combine import RULES
    for field in ("arms", "reroll_only_arms"):
        for arm in getattr(config, field, ()) or ():
            try:
                parse_arm(str(arm))
            except (ArmError, ValueError) as error:
                raise NameRefused(
                    f"--{field.replace('_', '-')}: {error}") from error
    for rule in config.rules:
        if str(rule) not in RULES:
            raise NameRefused(
                f"--rules: unknown rule {rule!r} "
                f"(known: {', '.join(RULES)})")
    for rung in config.rungs:
        if str(rung) not in KNOWN_RUNGS:
            raise NameRefused(
                f"--rungs: unknown rung {rung!r} "
                f"(known: {', '.join(KNOWN_RUNGS)})")


def _generation_cap(args: Any) -> int:
    """The generation cap the two flags ask for (ruling R1, 2026-09-06).

    They are ORTHOGONAL.  `--max-generations N` alone runs up to N
    generations — the driver stops early the moment a generation
    re-attacks nothing, so the cap is a bound and never a demand for N
    generations of work.  `--fixed-point` alone runs to convergence
    under the library's default cap.  Together, the cap bounds the
    convergence.  With neither the pass runs ONE generation, which is
    what every pass in the record did.

    What this replaces: `--max-generations N` used to be silently
    DISCARDED unless `--fixed-point` came with it (the W8 smoke's
    `--max-generations 2` passes were single generations and nobody was
    told; APPROACHES §6.5).  A cap the operator spelled is now the cap,
    and a cap below one is refused rather than run as zero generations.
    """
    said = getattr(args, "max_generations", None)
    if said is None:
        return (DEFAULT_MAX_GENERATIONS
                if getattr(args, "fixed_point", False) else 1)
    cap = int(said)
    if cap < 1:
        print(f"GENERATIONS REFUSED: --max-generations must be >= 1 "
              f"(got {cap})", file=sys.stderr)
        raise SystemExit(EXIT_WRONG)
    return cap


def _config(args: Any, **overrides: Any) -> AnalyzerConfig:
    halo = None
    if getattr(args, "halo_cells", None) is not None:
        # the PER-PLANE spelling (HALO-CHANNEL §4.5): `48` is all three,
        # `C=48,M=48,Y=32` names them, and a typo is refused here rather
        # than at the first key of a fourteen-worker pass
        try:
            halo = frame_mod.parse_halo_cells(args.halo_cells)
        except frame_mod.HaloError as error:
            print(f"HALO REFUSED: {error}", file=sys.stderr)
            raise SystemExit(EXIT_WRONG) from error
    base = dict(
        arms=_list(getattr(args, "arms", None), DEFAULT_ARMS),
        rules=_list(getattr(args, "rules", None), DEFAULT_RULES),
        rungs=_list(getattr(args, "rungs", None), DEFAULT_LADDER_RUNGS),
        workers=int(args.workers), seed=int(args.seed),
        halo_cells=halo, halo_from="cli" if halo else "defaults",
        cover_fraction=float(args.cover_fraction),
        max_generations=_generation_cap(args),
        targets_from=str(getattr(args, "targets", "explicit")),
        knobs_from="cli",
    )
    if getattr(args, "ctx_mode", None) is not None:
        base["ctx_mode"] = str(args.ctx_mode)
    if getattr(args, "no_reroll", False):
        base["reroll"] = False
    if getattr(args, "reroll_only_arms", None) is not None:
        base["reroll_only_arms"] = _list(args.reroll_only_arms, ())
    base.update(overrides)
    config = AnalyzerConfig(**base)
    from dataclasses import replace as dc_replace
    profile = getattr(args, "profile", None)
    said_it = False
    if profile:
        config = with_profile(config, str(profile))
        # PRECEDENCE (W8 B5): the profile is a default set, not an order.
        # Anything the operator spelled explicitly is re-applied over it,
        # so `--profile patch --arms "patch+offset"` isolates one arm
        # inside the profile's knobs instead of silently running three.
        explicit = {field: base[field]
                    for flag, field in EXPLICIT_OVER_PROFILE
                    if field in base and _said(args, flag)
                    and field not in overrides}
        if "halo_cells" in PROFILES.get(str(profile), {}):
            config = dc_replace(config, halo_from=f"profile:{profile}")
        if explicit:
            if "halo_cells" in explicit:
                explicit["halo_from"] = "cli"
            config = dc_replace(config, **explicit)
            #: THE HALO IS NOT A KNOB (HALO-CHANNEL-2026-09-07 §4.5).  A
            #: run whose only CLI word was `--halo-cells` used to read
            #: `knobs_from: profile:patch+cli`, and a reader diffing that
            #: one field would call it a knob-pinned run.  `halo_from`
            #: carries the halo's provenance now, and `knobs_from` is
            #: left to the knobs.
            said_it = bool(set(explicit) - {"halo_cells", "halo_from"})
    # `--knob` lands AFTER the profile (W8 B1): the operator's value wins,
    # and the header says both had a hand in it.
    try:
        given = parse_knobs(getattr(args, "knob", None))
    except KnobError as error:
        print(f"KNOB REFUSED: {error}", file=sys.stderr)
        raise SystemExit(EXIT_WRONG) from error
    if given:
        config = dc_replace(config, knobs={**dict(config.knobs), **given})
        said_it = True
    if said_it:
        config = dc_replace(
            config, knobs_from=(f"{config.knobs_from}+cli" if profile
                                else "cli"))
    # a malformed patch_* / pure_* knob is refused HERE, before a run dir is
    # loaded, not at the first key of a fourteen-worker pass
    from .. import patch as patch_mod
    from .. import pure as pure_mod
    try:
        patch_mod.spec_from_knobs(config.knobs)
        pure_mod.spec_from_knobs(config.knobs)
    except (patch_mod.PatchError, pure_mod.PureError) as error:
        print(f"KNOB REFUSED: {error}", file=sys.stderr)
        raise SystemExit(EXIT_WRONG) from error
    # and so is a misspelled arm, rule or rung (W8 B5)
    try:
        _validate_names(config)
    except NameRefused as error:
        print(f"NAME REFUSED: {error}", file=sys.stderr)
        raise SystemExit(EXIT_WRONG) from error
    return config


def _said(args: Any, flag: str) -> bool:
    """Did the operator spell this flag, as opposed to leaving it out?

    `--no-reroll` is a `store_true`, so "said" means True; every other
    flag in `EXPLICIT_OVER_PROFILE` defaults to None.
    """
    value = getattr(args, flag, None)
    return bool(value) if flag == "no_reroll" else value is not None


def _census(run: Any, args: Any) -> list:
    pages = None
    if getattr(args, "pages", None):
        pages = [int(value) for value in args.pages.split(",")]
    return residue_mod.census(run, pages=pages,
                              events=inputs_mod.read_tile_outcomes(
                                  Path(args.run_dir)),
                              check_rank=bool(getattr(args, "check_rank",
                                                      False)))


def _targets(rows: Sequence[Any], spec: str) -> list:
    if unionbase_mod.is_open_after(spec):
        return unionbase_mod.open_after(rows, spec)
    if spec.startswith("list "):
        wanted = set()
        for line in Path(spec.split(" ", 1)[1]).read_text(
                "utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                page, ty, tx, stream = line.split(",")
                wanted.add((int(page), int(ty), int(tx), stream.strip()))
        return [row for row in rows if row.key in wanted]
    return residue_mod.target_rows(rows, spec)
