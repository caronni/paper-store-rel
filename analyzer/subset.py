"""The files of the analyzer that a chosen set of its commands needs.

`analyzer.cli` finds its commands by which modules under `commands/` are
present, so a tree that holds only `closure(sources, some_commands)` offers
exactly those commands.  The stage 4 light of the bootstrap is that closure
for ladder, export-facts, union-base, close and merge-facts.

The dispatcher is not an edge: it imports the command modules by name at run
time, which is what makes a subset of them a working tree; the chosen
commands' modules are the roots instead.  Reads nothing from disk and imports
nothing of the analyzer, so it works on the blobs of any commit.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable, Mapping


def _module_path(name: str, files: Mapping[str, object]) -> str | None:
    base = name.replace(".", "/")
    for path in (f"{base}.py", f"{base}/__init__.py"):
        if path in files:
            return path
    return None


def _imports(path: str, source: str | bytes,
             files: Mapping[str, object]) -> set[str]:
    package = path[:-len(".py")].split("/")[:-1]
    found: list[str | None] = []
    for node in ast.walk(ast.parse(source, path)):
        if isinstance(node, ast.Import):
            found += [_module_path(a.name, files) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level > len(package):
                continue
            base = package[:len(package) - node.level + 1] if node.level else []
            name = ".".join(base + ([node.module] if node.module else []))
            found += [_module_path(f"{name}.{a.name}", files)
                      or _module_path(name, files) for a in node.names]
    return {path for path in found if path is not None}


def closure(sources: Mapping[str, str | bytes],
            commands: Iterable[str]) -> list[str]:
    """Sorted paths of `sources` that `python -m analyzer` needs for `commands`."""
    files = {path: source for path, source in sources.items()
             if path.startswith("analyzer/") and path.endswith(".py")}
    todo = ["analyzer/__main__.py"]
    for command in commands:
        path = f"analyzer/commands/{command.replace('-', '_')}.py"
        if path not in files:
            raise ValueError(f"command {command!r} has no module {path}")
        todo.append(path)
    done: set[str] = set()
    while todo:
        path = todo.pop()
        if path in done:
            continue
        done.add(path)
        parts = path.split("/")
        todo += [init for i in range(1, len(parts))
                 if (init := "/".join(parts[:i]) + "/__init__.py") in files]
        todo += _imports(path, files[path], files)
    return sorted(done)
