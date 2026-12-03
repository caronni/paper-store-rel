"""Export a source tree, and decode the cases with it, one at a time.

MEASUREMENT ONLY: runs the receiver of an exported tree on the owner's
captures (read-only) and writes nothing outside scratch/mapping/ab/.

    cd <repo>
    PYTHONPATH=src:. env/bin/python -m measure.mapping_ab.run \\
        export 29017a2f
    PYTHONPATH=src:. env/bin/python -m measure.mapping_ab.run \\
        decode --tree scratch/mapping/ab/trees/29017a2f --label base-29017a2f [--case NAME ...]

`decode --workers 1` gives the receiver's deterministic run (API.md
section 7): two trees compared at one worker differ by what the trees do
and by nothing else.  The default, 8 workers, is the record's way of
running and has a noise floor (README.md).

`decode` holds an exclusive lock on scratch/mapping/ab/.lock for its whole
loop over cases, so two harness runs never overlap.  Immediately before
each decode (after the captures are hashed) it reads the process list and
starts nothing while a receiver decode or an analyzer pass it did not start
is running on this machine (one heavy pool at a time).  It skips a case
whose run record exists and refuses a case folder that exists without one.
A label is a plain folder name ([A-Za-z0-9][A-Za-z0-9._-]*), never `trees`,
`compare` or `logs`.  Each decode: `python -P -m holo.receiver decode` with
PYTHONPATH set to the tree's src/ only, every HOLO3_* variable removed,
and GIT_CEILING_DIRECTORIES set so the run folder's `tree` file cannot
name the enclosing worktree's commit instead of the exported one.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from measure.mapping_ab import _common

#: The record's worker count; `--workers 1` is the deterministic run.
WORKERS = 8
DIAG_PORT = 8023
#: A decode longer than this is stopped (the brief: 20 minutes).  A
#: one-worker decode of a 2400 dpi sheet needs more: pass --timeout-min.
DEFAULT_TIMEOUT_MIN = 20.0
#: After the stop's SIGINT, how long the orderly drain may take.
DRAIN_S = 180.0

#: Command-line fragments of a heavy pool this harness must not run beside.
HEAVY_MARKERS: tuple[tuple[str, ...], ...] = (
    ("holo.receiver", "decode"),
    ("holo/receiver/__main__.py", "decode"),
    ("confetti3.py", "decode"),
    ("-m analyzer",),
    ("analyzer/__main__",),
    ("stage-4-driver.py",),
)

#: A label names a folder under scratch/mapping/ab/.
LABEL_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
#: Folders under scratch/mapping/ab/ that are not labels.
RESERVED_LABELS = frozenset({"trees", "compare", "logs"})
#: The lock `decode` holds for its whole loop over cases.
LOCK_NAME = ".lock"


# --- export --------------------------------------------------------------

def export_tree(commit: str, trees_root: Path = _common.TREES_ROOT) -> Path:
    full = subprocess.run(
        ["git", "-C", str(_common.WORKTREE_ROOT), "rev-parse", "--verify",
         f"{commit}^{{commit}}"],
        capture_output=True, text=True, check=True).stdout.strip()
    dest = trees_root / full[:8]
    if dest.exists():
        raise SystemExit(f"refusing to overwrite the exported tree {dest}")
    dest.mkdir(parents=True)
    archive = subprocess.Popen(
        ["git", "-C", str(_common.WORKTREE_ROOT), "archive", "--format=tar",
         full, "src", "confetti3.py"], stdout=subprocess.PIPE)
    unpack = subprocess.run(["tar", "-x", "-C", str(dest)],
                            stdin=archive.stdout)
    archive.stdout.close()  # type: ignore[union-attr]
    if archive.wait() != 0 or unpack.returncode != 0:
        raise SystemExit(f"git archive of {full} into {dest} failed")
    (dest / _common.TREE_COMMIT).write_text(full + "\n")
    print(f"exported {full} -> {dest}")
    return dest


# --- the process check ---------------------------------------------------

def heavy_processes(own_pids: frozenset[int]) -> tuple[str, ...]:
    """Every running process whose command line marks a receiver decode
    or an analyzer pass, except `own_pids`."""
    listing = subprocess.run(["ps", "-axo", "pid=,ppid=,etime=,command="],
                             capture_output=True, text=True,
                             check=True).stdout
    found: list[str] = []
    for line in listing.splitlines():
        parts = line.split(None, 3)
        if len(parts) < 4:
            continue
        pid = int(parts[0])
        command = parts[3]
        if pid in own_pids:
            continue
        if any(all(marker in command for marker in group)
               for group in HEAVY_MARKERS):
            found.append(line.strip())
    return tuple(found)


def _ancestors() -> frozenset[int]:
    """This process and its parents: the shell that started us may carry
    our own command line."""
    pids = {os.getpid()}
    pid = os.getppid()
    while pid > 1 and pid not in pids:
        pids.add(pid)
        out = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)],
                             capture_output=True, text=True).stdout.strip()
        pid = int(out) if out else 1
    return frozenset(pids)


# --- the decode ----------------------------------------------------------

def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 24), b""):
            digest.update(block)
    return digest.hexdigest()


def decode_argv(case: dict[str, Any], folder: Path,
                workers: int = WORKERS) -> list[str]:
    argv = [sys.executable, "-P", "-m", "holo.receiver", "decode"]
    argv += [capture["path"] for capture in case["captures"]]
    for capture in case["captures"]:
        argv += [case["dpi_flag"], str(capture["dpi"])]
    argv += ["--format", case["format"]]
    if case.get("max_pages") is not None:
        argv += ["--max-pages", str(case["max_pages"])]
    argv += list(case.get("extra", ()))
    argv += ["--workers", str(workers), "--diag", str(DIAG_PORT),
             "--run-dir", str(folder / _common.RUN_DIR_BASE),
             "--out", str(folder / "payload.bin")]
    return argv


def decode_env(tree: Path) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("HOLO3_") and key != "PYTHONPATH"}
    env["PYTHONPATH"] = str(tree / "src")
    env["GIT_CEILING_DIRECTORIES"] = str(tree.parent)
    return env


def _children_cpu_s() -> float:
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return float(usage.ru_utime + usage.ru_stime)


def run_case(case: dict[str, Any], tree: Path, commit: str, label: str,
             timeout_min: float, captures: list[dict[str, Any]],
             workers: int = WORKERS) -> dict[str, Any]:
    folder = _common.case_dir(label, case["name"])
    folder.mkdir(parents=True)
    argv = decode_argv(case, folder, workers)
    env = decode_env(tree)
    log_path = folder / "decode.log"
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    cpu0_s = _children_cpu_s()
    wall0_s = time.monotonic()
    stopped = ""
    with open(log_path, "w") as log:
        log.write(f"argv: {' '.join(argv)}\nPYTHONPATH={env['PYTHONPATH']}\n"
                  f"started {started}\n")
        log.flush()
        child = subprocess.Popen(argv, cwd=folder, env=env, stdout=log,
                                 stderr=subprocess.STDOUT)
        try:
            exit_code = child.wait(timeout=timeout_min * 60.0)
        except subprocess.TimeoutExpired:
            stopped = f"stopped after {timeout_min:g} min: SIGINT"
            child.send_signal(signal.SIGINT)
            try:
                exit_code = child.wait(timeout=DRAIN_S)
            except subprocess.TimeoutExpired:
                stopped += f", SIGKILL after a {DRAIN_S:g} s drain"
                child.kill()
                exit_code = child.wait()
        wall_s = time.monotonic() - wall0_s
        cpu_s = _children_cpu_s() - cpu0_s
        log.write(f"\nexit {exit_code} after {wall_s:.1f} s wall, "
                  f"{cpu_s:.1f} cpu-s{'; ' + stopped if stopped else ''}\n")
    run_dir = _common.receiver_run_dir(folder)
    payload = folder / "payload.bin"
    record = {
        "case": case["name"], "label": label, "tree": str(tree),
        "commit": commit, "argv": argv,
        "env": {"PYTHONPATH": env["PYTHONPATH"],
                "GIT_CEILING_DIRECTORIES": env["GIT_CEILING_DIRECTORIES"],
                "HOLO3_removed": sorted(key for key in os.environ
                                        if key.startswith("HOLO3_"))},
        "captures": captures,
        "python": sys.version,
        "started": started, "wall_s": round(wall_s, 3),
        "cpu_s": round(cpu_s, 3), "exit_code": exit_code,
        "stopped": stopped,
        "run_dir": str(run_dir) if run_dir is not None else None,
        "payload_sha256": sha256_of(payload) if payload.exists() else None,
        "expected_payload_sha256": case.get("expected_payload_sha256"),
    }
    (folder / _common.RUN_RECORD).write_text(json.dumps(record, indent=1)
                                             + "\n")
    return record


def check_captures(case: dict[str, Any]) -> list[dict[str, Any]]:
    """Each capture's size and sha256 against the case; returns them as
    the run record keeps them."""
    checked: list[dict[str, Any]] = []
    for capture in case["captures"]:
        path = Path(capture["path"])
        if path.stat().st_size != int(capture["bytes"]):
            raise SystemExit(f"{path}: {path.stat().st_size} bytes, the "
                             f"case says {capture['bytes']}")
        found = sha256_of(path)
        if found != capture["sha256"]:
            raise SystemExit(f"{path}: sha256 {found}, the case says "
                             f"{capture['sha256']}")
        checked.append({"path": str(path), "bytes": path.stat().st_size,
                        "sha256": found})
    return checked


def decode_cases(tree: Path, label: str, names: list[str] | None,
                 timeout_min: float, workers: int = WORKERS) -> int:
    return decode_case_list(tree, label,
                            _common.select(_common.load_cases(), names),
                            timeout_min, workers)


def decode_case_list(tree: Path, label: str,
                     cases: tuple[dict[str, Any], ...], timeout_min: float,
                     workers: int = WORKERS) -> int:
    """Decode an explicit list of case dicts with the exported `tree`,
    under the lock, one at a time (the loop `decode` runs; another tool
    under measure/ hands it cases it derived)."""
    tree = tree.resolve()
    commit_file = tree / _common.TREE_COMMIT
    if not commit_file.is_file() or not (tree / "src" / "holo" /
                                         "receiver").is_dir():
        raise SystemExit(f"{tree} is not an exported tree (no "
                         f"{_common.TREE_COMMIT} or no src/holo/receiver); "
                         f"use `export` first")
    commit = commit_file.read_text().strip()
    _common.AB_ROOT.mkdir(parents=True, exist_ok=True)
    with open(_common.AB_ROOT / LOCK_NAME, "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"not starting: another `decode` holds "
                  f"{_common.AB_ROOT / LOCK_NAME}", flush=True)
            return 3
        return _decode_locked(tree, commit, label, cases, timeout_min,
                              workers)


def _decode_locked(tree: Path, commit: str, label: str,
                   cases: tuple[dict[str, Any], ...],
                   timeout_min: float, workers: int) -> int:
    todo: list[dict[str, Any]] = []
    for case in cases:
        folder = _common.case_dir(label, case["name"])
        if (folder / _common.RUN_RECORD).is_file():
            print(f"{label}/{case['name']}: complete, skipped", flush=True)
            continue
        if folder.exists():
            raise SystemExit(
                f"{folder} exists without {_common.RUN_RECORD}: an "
                f"interrupted run; refusing to overwrite it (move it away "
                f"by hand)")
        todo.append(case)
    own = _ancestors()
    for case in todo:
        captures = check_captures(case)
        others = heavy_processes(own)
        if others:
            print("not starting: a receiver decode or an analyzer pass "
                  "this harness did not start is running:", flush=True)
            for line in others:
                print(f"  {line}", flush=True)
            return 3
        print(f"{label}/{case['name']}: decoding with {commit[:8]} ...",
              flush=True)
        record = run_case(case, tree, commit, label, timeout_min, captures,
                          workers)
        print(f"{label}/{case['name']}: exit {record['exit_code']}, "
              f"{record['wall_s']:.1f} s wall, {record['cpu_s']:.1f} cpu-s, "
              f"payload {record['payload_sha256']}"
              f"{' ' + record['stopped'] if record['stopped'] else ''}",
              flush=True)
    return 0


def check_label(label: str) -> None:
    if LABEL_PATTERN.fullmatch(label) is None or label in RESERVED_LABELS:
        raise SystemExit(f"bad label {label!r}: a label matches "
                         f"{LABEL_PATTERN.pattern} and is none of "
                         f"{', '.join(sorted(RESERVED_LABELS))}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m measure.mapping_ab.run")
    sub = parser.add_subparsers(dest="command", required=True)
    export = sub.add_parser("export", help="git archive a commit's src/ "
                            "into scratch/mapping/ab/trees/<short sha>/")
    export.add_argument("commit")
    decode = sub.add_parser("decode", help="decode the cases with a tree")
    decode.add_argument("--tree", type=Path, required=True)
    decode.add_argument("--label", required=True)
    decode.add_argument("--case", action="append", dest="cases")
    decode.add_argument("--timeout-min", type=float,
                        default=DEFAULT_TIMEOUT_MIN)
    decode.add_argument("--workers", type=int, default=WORKERS,
                        help="1 is the receiver's deterministic run")
    args = parser.parse_args(argv)
    if args.command == "export":
        export_tree(args.commit)
        return 0
    check_label(args.label)
    if args.workers < 1:
        raise SystemExit(f"--workers {args.workers}: at least 1")
    return decode_cases(args.tree, args.label, args.cases, args.timeout_min,
                        args.workers)


if __name__ == "__main__":
    raise SystemExit(main())
