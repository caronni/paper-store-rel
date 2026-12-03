"""`python -m analyzer …` — the operator's door (PLAN §5).

One module per command under `commands/`.  The commands are the modules
present, so a tree that ships fewer files (the stage 4 light of the
bootstrap) has fewer commands.
"""

from __future__ import annotations

import argparse
from importlib import import_module
from importlib.util import find_spec
from types import ModuleType
from typing import Sequence

DESCRIPTION = "`python -m analyzer …` — the operator's door (PLAN §5)."

EPILOG = """Every subcommand writes into `--out` (required) and prints the numbers
it measured; nothing is hidden in a file only.
"""

COMMAND_NAMES: tuple[str, ...] = (
    "census", "read", "ladder", "controls", "close", "export-facts",
    "merge-facts", "union-base", "mirror", "emit-plane", "plane-view-decode",
    "report", "score")


def commands() -> dict[str, ModuleType]:
    found: dict[str, ModuleType] = {}
    for name in COMMAND_NAMES:
        module = f"{__package__}.commands.{name.replace('-', '_')}"
        if find_spec(module) is not None:
            found[name] = import_module(module)
    return found


def build_parser() -> argparse.ArgumentParser:
    found = commands()
    epilog = "\n".join([EPILOG, *(module.EPILOG for module in found.values()
                                   if hasattr(module, "EPILOG"))])
    parser = argparse.ArgumentParser(
        prog="analyzer", description=DESCRIPTION, epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, module in found.items():
        module.arguments(sub.add_parser(name, help=module.SUMMARY))
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return commands()[args.command].run(args)
