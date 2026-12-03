"""Paths and the case list, spelled once for `run` and `compare`."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

#: The worktree this folder lives in.
WORKTREE_ROOT = Path(__file__).resolve().parents[2]

#: Every run product goes under here (gitignored: /scratch/).
AB_ROOT = WORKTREE_ROOT / "scratch" / "mapping" / "ab"

#: Exported source trees, one folder per commit.
TREES_ROOT = AB_ROOT / "trees"

#: The case list.
CASES_PATH = Path(__file__).resolve().parent / "cases.json"

#: The file `run` writes beside a decode, and which marks it complete.
RUN_RECORD = "ab-run.json"

#: The file `export` writes into a tree: the full commit id it holds.
TREE_COMMIT = "AB-COMMIT"

#: The receiver's run folder is the --run-dir base with the pid appended.
RUN_DIR_BASE = "run"


def load_cases(path: Path = CASES_PATH) -> tuple[dict[str, Any], ...]:
    cases = tuple(json.loads(path.read_text())["cases"])
    names = [case["name"] for case in cases]
    if len(set(names)) != len(names):
        raise ValueError(f"{path}: a case name appears twice")
    return cases


def select(cases: tuple[dict[str, Any], ...],
           names: list[str] | None) -> tuple[dict[str, Any], ...]:
    if not names:
        return cases
    known = {case["name"]: case for case in cases}
    missing = [name for name in names if name not in known]
    if missing:
        raise SystemExit(f"unknown case(s): {', '.join(missing)}; "
                         f"known: {', '.join(known)}")
    return tuple(known[name] for name in names)


def case_dir(label: str, name: str, root: Path = AB_ROOT) -> Path:
    return root / label / name


def receiver_run_dir(folder: Path) -> Path | None:
    """The one `run.<pid>` folder the receiver made under `folder`."""
    found = sorted(path for path in folder.glob(f"{RUN_DIR_BASE}.*")
                   if path.is_dir())
    if len(found) > 1:
        raise ValueError(f"{folder}: more than one receiver run folder: "
                         f"{', '.join(path.name for path in found)}")
    return found[0] if found else None
