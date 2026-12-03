"""e049 — the stage-5 AltaLink print whose page lost dot lines, read from its copied run records.
MEASUREMENT ONLY: reads the copies under --runs (receiver run folders, analyzer pass folders, export and
merge manifests, console logs, the repair script's .lines.json / .tiff.json / .tiff.check.json, the sha256
lists); runs no decode, no ladder pass, opens no TIFF.  Every number in the tables is read from a file at
run time, or, for the column groups a tile carries (T7b), computed by the generation side's format code from
the format the runs' argv names; no result number is typed here.

The chain is rebuilt as sets of certified tile streams (page, tile row, tile column, plane): a receiver
run adds the keys its events.jsonl certifies first (TileOutcome, e046's scan_events) to the set it
resumed from (argv --resume); a pass adds its mints.jsonl keys to the set of its header's run_dir; an
export, a union-base and the merge are resolved through their manifests' paths and sha256.  The rebuilt
end set is checked against the one snapshot that was copied (the final run's facts.npz).

    cd <repo> && PYTHONPATH=src:. env/bin/python -m measure.e049_dropped_lines.tables \\
        --runs scratch/e049 --out scratch/e049/analysis [--check]
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import resource
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any
from zoneinfo import ZoneInfo

from holo.format.resolve import resolve_format_ref as resolve_gen_format
from holo.receiver.format.identity import resolve_format_ref
from measure.e046_three_width.analyzer_passes import key_of, parse_log, read_certs, read_mints
from measure.e046_three_width.receiver_run import scan_events

Key = tuple[int, int, int, str]
Origins = dict[Key, str]

MACHINES: tuple[str, ...] = ("machine-4", "machine-1")
RUNS_DIR = "runs"
CLOCK = ZoneInfo("CET")
CLOCK_NAME = "CET"
REPAIRED_MARK = "-reinserted"
SCANS_FILE = "SCAN-SHA256.txt"
TOOLS_FILE = "TOOL-SHA256.txt"
PAYLOAD_NAME = "out-reinserted.tar"
MERGE_MANIFEST = "facts-all-sources.npz.manifest.json"
FACTS_MANIFEST = "facts.npz.manifest.json"
LAB_DIR = "lab"
EXPERIMENT_LOG = "docs/EXPERIMENT-LOG.md"
SET_DIGEST_FORM = "shasum -a 256 GLOB | shasum -a 256"      # the form the log's header defines, looked up there
SET_DIGEST_GLOBS: tuple[tuple[str, str], ...] = (
    ("scans at 1200 dpi", "stage5-cmy8-1200-p?.tiff"),
    ("scans at 2400 dpi", "stage5-cmy8-2400-p?.tiff"),
    ("repaired twins of the 1200 dpi scans", "stage5-cmy8-1200-p?-reinserted.tiff"),
    ("repaired twins of the 2400 dpi scans", "stage5-cmy8-2400-p?-reinserted.tiff"),
)
NOT_IN_FILE = "not in the file"

LOG_FIRST = re.compile(r"^targets (\d+)\s+arms (\d+)\s+rules \(([^)]*)\)\s+rungs \(([^)]*)\)\s+workers (\d+)"
                       r"\s+generations <=(\d+)")
LOG_MINTS = re.compile(r"mints (\S+/mints\.jsonl)")
LOG_RUN_DIR = re.compile(r"^run dir: (\S+)")
LOG_VERIFIED = re.compile(r"^VERIFIED (\d+) bytes sha256 ([0-9a-f]{64})")
PEAK_RSS = re.compile(r"peak RSS ([\d.]+) GB")
ELAPSED = re.compile(r"elapsed (\d+):(\d\d):(\d\d)")
GT_PAGE = re.compile(r"page(\d+)_gt\.npy$")
CLOSE_REASON = re.compile(r"(\d+) of (\d+) blocks unsolved \(scarcest groups short (\d+) rows")

# T10: the printer's report over IPP, the print file's page box, and the lab's measured scale
REPO_ROOT = Path(__file__).resolve().parents[2]
IPP_FILE = "altalink-ipp-attributes.txt"
CHANNELS_RESULTS = PurePosixPath("dots-2400/channels/results.json")   # under lab/
CHANNEL_PAGES: tuple[str, ...] = ("p1", "p4", "p7")
PRINT_FILE_NAME = "print.pdf"
MM_PER_INCH = 25.4
PT_PER_INCH = 72.0
ENGINE_DOTS_PER_INCH = 600.0
IPP_UNITS_PER_MM = 100.0          # IPP media dimensions and margins are in hundredths of a millimetre
IPP_ATTRIBUTES: tuple[str, ...] = ("printer-make-and-model", "print-scaling-default", "print-scaling-supported",
                                   "pdf-fit-to-page-default", "pdf-fit-to-page-supported",
                                   "document-format-default", "sides-default", "media-default",
                                   "media-col-default", "printer-current-time")
IPP_LINE = re.compile(r"^\s+([a-z0-9-]+) \(([^)]*)\) = (.*)$")
IPP_MARGINS: tuple[str, ...] = ("left", "right", "top", "bottom")
IPP_MEDIA_KEYWORD = re.compile(r"_(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)mm$")
PDF_OBJECT = re.compile(rb"(\d+)\s+0\s+obj\b")
PDF_PAGE = re.compile(rb"/Type\s*/Page(?![A-Za-z])")
PDF_PAGES = re.compile(rb"/Type\s*/Pages(?![A-Za-z])")
PDF_MEDIABOX = re.compile(rb"/MediaBox\s*\[\s*([-+\d.\s]+?)\s*\]")
PDF_COUNT = re.compile(rb"/Count\s+(\d+)")
PDF_KIDS = re.compile(rb"/Kids\s*\[([^\]]*)\]")
PDF_REF = re.compile(rb"\d+\s+\d+\s+R")
PDF_KEYS_COUNTED: tuple[str, ...] = ("PrintScaling", "ViewerPreferences")
PDF_OBJSTM = re.compile(rb"/Type\s*/ObjStm(?![A-Za-z])")
ENGINE_STAT = b'"type": "EngineStat"'
TAIL_CHUNK_BYTES = 1 << 20


# ------------------------------------------------------------------------------------------- helpers

def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 22), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def mtime_s(path: Path) -> float:
    return path.stat().st_mtime


def clock(epoch_s: float | None) -> str:
    if epoch_s is None:
        return NOT_IN_FILE
    return datetime.fromtimestamp(epoch_s, CLOCK).strftime("%Y-%m-%d %H:%M:%S %Z")


def hms(seconds: float | None) -> str:
    if seconds is None:
        return NOT_IN_FILE
    whole = int(round(seconds))
    return f"{whole // 3600}:{whole // 60 % 60:02d}:{whole % 60:02d}"


def num(value: Any) -> str:
    if value is None:
        return NOT_IN_FILE
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def ref_name(path_text: str) -> str:
    """The node a path names: a folder's facts.npz is the folder, any other file is its own name."""
    path = PurePosixPath(path_text)
    return path.parent.name if path.name == "facts.npz" else path.name


def by_plane(keys: Any, streams: tuple[str, ...]) -> dict[str, int]:
    counts = Counter(key[3] for key in keys)
    return {stream: counts.get(stream, 0) for stream in streams}


def md_table(headers: list[str], rows: list[list[Any]]) -> str:
    def cell(value: Any) -> str:
        return (value if isinstance(value, str) else num(value)).replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def read_sha_list(path: Path) -> dict[str, str]:
    """name -> sha256 for a `sha256sum` listing (the name as the file spells it)."""
    out: dict[str, str] = {}
    for line in path.read_text().splitlines():
        if line.strip():
            sha, name = line.split(None, 1)
            out[name.strip()] = sha
    return out


def read_footer(path: Path) -> dict[str, Any] | None:
    last = ""
    with path.open() as stream:
        for line in stream:
            if line.strip():
                last = line
    obj = json.loads(last) if last else {}
    return obj if obj.get("type") == "footer" else None


def last_event_of_type(path: Path, marker: bytes) -> dict[str, Any] | None:
    """The last line of a JSONL file that contains `marker`, read from the end (the file may be GBs)."""
    with path.open("rb") as stream:
        stream.seek(0, 2)
        end = stream.tell()
        pos = end
        tail = b""
        while pos > 0:
            pos = max(0, pos - TAIL_CHUNK_BYTES)
            stream.seek(pos)
            tail = stream.read(end - pos)
            lines = tail.split(b"\n")
            complete = lines if pos == 0 else lines[1:]
            for line in reversed(complete):
                if marker in line:
                    return json.loads(line)
    return None


def ledger_md_header(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            break
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) == 2 and parts[0] not in ("field", "---"):
            out[parts[0]] = parts[1]
    return out


# ------------------------------------------------------------------------------------------- the nodes

@dataclass
class Node:
    """One step of the chain: a receiver run, an analyzer pass, a union-base, an export or the merge."""
    name: str
    kind: str
    machine: str
    folder: Path
    copies: list[Path] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)
    base_ref: str | None = None
    base_sha: str | None = None
    start_s: float | None = None
    start_how: str = ""
    end_s: float | None = None
    end_how: str = ""


class Chain:
    """Discovers the copied records and rebuilds the certified set after every step."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.nodes: dict[str, Node] = {}
        self.reconciliations: list[dict[str, Any]] = []
        self._ends: dict[str, Origins | None] = {}
        self._bases: dict[str, str | None] = {}
        self._spelling: dict[str, dict[Key, str]] = {}
        self.logs: dict[str, Path] = {}
        self.empty_logs: list[Path] = []
        self.mints: dict[str, list[dict[str, Any]]] = {}

    # --- bookkeeping
    def rec(self, name: str, ok: bool, detail: str) -> None:
        self.reconciliations.append({"name": name, "ok": bool(ok), "detail": detail})

    def machine_dir(self, machine: str) -> Path:
        return self.root / RUNS_DIR / machine

    # --- discovery
    def discover(self) -> None:
        for machine in MACHINES:
            base = self.machine_dir(machine)
            for folder in sorted(p for p in base.iterdir() if p.is_dir()):
                kind = ("union" if (folder / "union-base.json").exists() else
                        "receiver" if (folder / "argv").exists() else
                        "pass" if (folder / "mints.jsonl").exists() else
                        "export" if (folder / FACTS_MANIFEST).exists() else None)
                if kind is None:
                    continue
                node = self.nodes.get(folder.name)
                if node is None:
                    node = self.nodes[folder.name] = Node(folder.name, kind, machine, folder)
                node.copies.append(folder)
                if machine == "machine-1":
                    node.machine = "machine 1"
                if len(list(folder.iterdir())) > len(list(node.folder.iterdir())):
                    node.folder = folder
            merge = base / MERGE_MANIFEST
            if merge.exists():
                manifest = read_json(merge)
                name = PurePosixPath(manifest["output"]["path"]).name
                node = self.nodes.get(name)
                if node is None:
                    node = self.nodes[name] = Node(name, "merge", machine, base, data={"manifest": manifest})
                node.copies.append(merge)
                if machine == "machine-1":
                    node.machine = "machine 1"
        for machine in MACHINES:
            for log in sorted(self.machine_dir(machine).iterdir()):
                if not log.is_file() or not (log.name.startswith("log") or log.suffix == ".log"):
                    continue
                if log.stat().st_size == 0:
                    if log not in self.empty_logs:
                        self.empty_logs.append(log)
                    continue
                owner = self._log_owner(log)
                if owner is not None and owner not in self.logs:
                    self.logs[owner] = log

    def _log_owner(self, log: Path) -> str | None:
        for line in log.read_text(errors="replace").splitlines()[:5]:
            if m := LOG_MINTS.search(line):
                return PurePosixPath(m[1]).parent.name
        for line in log.read_text(errors="replace").splitlines():
            if m := LOG_RUN_DIR.match(line):
                return PurePosixPath(m[1]).name
        return None

    # --- reading
    def read_all(self) -> None:
        for node in self.nodes.values():
            getattr(self, f"_read_{node.kind}")(node)

    def _read_receiver(self, node: Node) -> None:
        folder = node.folder
        argv = (folder / "argv").read_text().split()
        flags: dict[str, list[str]] = {}
        inputs: list[str] = []
        i = 0
        while i < len(argv):
            token = argv[i]
            if token.startswith("--"):
                if i + 1 < len(argv) and not argv[i + 1].startswith("--") and token != "--complete":
                    flags.setdefault(token, []).append(argv[i + 1])
                    i += 2
                    continue
                flags.setdefault(token, []).append("")
            elif token.endswith(".tiff"):
                inputs.append(PurePosixPath(token).name)
            i += 1
        d = node.data
        d["argv_flags"] = flags
        d["inputs"] = inputs
        d["tree"] = (folder / "tree").read_text().splitlines() if (folder / "tree").exists() else None
        d["report"] = read_json(folder / "report.json") if (folder / "report.json").exists() else None
        events = folder / "events.jsonl"
        d["events"] = scan_events(events, float("inf")) if events.exists() else None
        node.base_ref = flags.get("--resume", [None])[0]
        node.start_s, node.start_how = mtime_s(folder / "argv"), "argv file time"
        for name in ("report.json", "events.jsonl"):
            if (folder / name).exists():
                node.end_s, node.end_how = mtime_s(folder / name), f"{name} file time"
                break

    def _read_pass(self, node: Node) -> None:
        folder = node.folder
        header, rows = read_mints(folder / "mints.jsonl")
        self.mints[node.name] = rows
        d = node.data
        d["header"] = header
        d["footer"] = read_footer(folder / "mints.jsonl")
        for name in ("close.json", "checkpoint.json", FACTS_MANIFEST):
            d[name] = read_json(folder / name) if (folder / name).exists() else None
        d["ledger_md"] = ledger_md_header(folder / "ledger.md") if (folder / "ledger.md").exists() else None
        log = self.logs.get(node.name)
        d["log"] = parse_log(log) if log else None
        if log:
            text = log.read_text(errors="replace")
            first = LOG_FIRST.match(text.splitlines()[0]) if text else None
            d["log_first"] = ({"targets": int(first[1]), "arms": int(first[2]), "rules": first[3],
                               "rungs": first[4], "workers": int(first[5]), "generations_cap": int(first[6])}
                              if first else None)
            peaks = [float(v) for v in PEAK_RSS.findall(text)]
            d["log_peak_rss_gb"] = max(peaks) if peaks else None
            elapsed = ELAPSED.findall(text)
            d["log_last_elapsed_s"] = (int(elapsed[-1][0]) * 3600 + int(elapsed[-1][1]) * 60
                                       + int(elapsed[-1][2])) if elapsed else None
        node.base_ref = header.get("run_dir")
        mints_s = mtime_s(folder / "mints.jsonl")
        footer = d["footer"]
        if footer and footer.get("seconds") is not None:
            node.start_s, node.start_how = mints_s - float(footer["seconds"]), "mints.jsonl time - footer seconds"
            node.end_s, node.end_how = (mtime_s(log), "log file time") if log else (mints_s, "mints.jsonl file time")
        elif log and d.get("log_last_elapsed_s") is not None:
            node.start_s, node.start_how = mtime_s(log) - d["log_last_elapsed_s"], "log time - last elapsed"
            node.end_s, node.end_how = mtime_s(log), "log file time"

    def _read_union(self, node: Node) -> None:
        ub = read_json(node.folder / "union-base.json")
        node.data["union_base"] = ub
        node.data["report"] = read_json(node.folder / "report.json") if (node.folder / "report.json").exists() else None
        node.base_ref = ub["facts"]
        node.start_s = node.end_s = mtime_s(node.folder / "union-base.json")
        node.start_how = node.end_how = "union-base.json file time"

    def _read_export(self, node: Node) -> None:
        manifest = read_json(node.folder / FACTS_MANIFEST)
        node.data["manifest"] = manifest
        node.base_ref, node.base_sha = manifest["snapshot"]["path"], manifest["snapshot"]["sha256"]
        node.start_s = node.end_s = mtime_s(node.folder / FACTS_MANIFEST)
        node.start_how = node.end_how = "manifest file time"

    def _read_merge(self, node: Node) -> None:
        manifest = node.data["manifest"]
        node.base_ref, node.base_sha = manifest["base"]["path"], manifest["base"]["sha256"]
        node.start_s = node.end_s = mtime_s(node.folder / MERGE_MANIFEST)
        node.start_how = node.end_how = "manifest file time"

    # --- resolution
    def output_sha(self, name: str) -> str | None:
        node = self.nodes[name]
        if node.kind in ("export", "merge"):
            return node.data["manifest"]["output"]["sha256"]
        if node.kind == "pass" and node.data.get(FACTS_MANIFEST):
            return node.data[FACTS_MANIFEST]["output"]["sha256"]
        return None

    def resolve(self, path_text: str | None, sha: str | None = None, why: str = "") -> str | None:
        if path_text is None:
            return None
        name = ref_name(path_text)
        if name in self.nodes:
            have = self.output_sha(name)
            if sha is not None and have is not None:
                self.rec(f"sha of {path_text} ({why})", have == sha, f"file says {sha[:16]}, {name} wrote {have[:16]}")
            return name
        if sha is not None:
            hits = [n for n in self.nodes if self.output_sha(n) == sha]
            self.rec(f"{path_text} found by its sha256 ({why})", len(hits) == 1, f"{sha[:16]} -> {hits}")
            return hits[0] if len(hits) == 1 else None
        self.rec(f"{path_text} resolves to a copied record ({why})", False, "no node of that name, no sha256")
        return None

    def base_of(self, name: str) -> str | None:
        if name not in self._bases:
            node = self.nodes[name]
            self._bases[name] = self.resolve(node.base_ref, node.base_sha, why=f"base of {name}")
        return self._bases[name]

    def set_node(self, name: str | None) -> str | None:
        """The node whose set a reference stands for: a union-base stands for the facts it links."""
        while name is not None and self.nodes[name].kind == "union":
            name = self.base_of(name)
        return name

    # --- the sets
    def end_of(self, name: str | None) -> Origins | None:
        if name is None:
            return {}
        if name not in self._ends:
            self._ends[name] = None
            self._ends[name] = getattr(self, f"_end_{self.nodes[name].kind}")(self.nodes[name])
        return self._ends[name]

    def _end_receiver(self, node: Node) -> Origins | None:
        base_name = self.base_of(node.name) if node.base_ref else None
        base = self.end_of(base_name) if node.base_ref else {}
        events = node.data["events"]
        if base is None or events is None:
            return None
        first = sorted(events["first"].values(), key=lambda r: r["ordinal"])
        new = [r for r in first if tuple(r["key"]) not in base]
        node.data["new_keys"] = [tuple(r["key"]) for r in new]
        node.data["event_keys_already_replayed"] = len(first) - len(new)
        self._spelling[node.name] = {tuple(r["key"]): r["source"] for r in new}
        end = dict(base)
        end.update({tuple(r["key"]): node.name for r in new})
        verified = [c for c in events["close_checks"] if c["status"] == "verified"]
        node.data["first_verified_check"] = verified[0] if verified else None
        if verified:
            at = dict(base)
            at.update({tuple(r["key"]): node.name for r in new if r["event"] < verified[0]["event"]})
            node.data["set_at_first_verified"] = at
        return end

    def _end_pass(self, node: Node) -> Origins | None:
        base = self.end_of(self.base_of(node.name))
        if base is None:
            return None
        keys = [key_of(r) for r in self.mints[node.name]]
        node.data["mints_already_in_base"] = sum(1 for k in keys if k in base)
        self._spelling[node.name] = {key_of(r): f"analyzer/{r['certifying_rung']}" for r in self.mints[node.name]}
        end = dict(base)
        end.update({k: node.name for k in keys if k not in base})
        return end

    def _end_union(self, node: Node) -> Origins | None:
        return self.end_of(self.base_of(node.name))

    def _end_export(self, node: Node) -> Origins | None:
        base = self.end_of(self.base_of(node.name))
        if base is None:
            return None
        end = dict(base)
        sources: list[str] = []
        for ledger in node.data["manifest"]["ledgers"]:
            owner = PurePosixPath(ledger["path"]).parent.name
            sources.append(owner)
            if owner not in self.mints:
                self.rec(f"{node.name}: ledger {ledger['path']} has a copied pass", False, "no such pass folder")
                return None
            for row in self.mints[owner]:
                end.setdefault(key_of(row), owner)
        node.data["ledger_passes"] = sources
        return end

    def _end_merge(self, node: Node) -> Origins | None:
        manifest = node.data["manifest"]
        base = self.end_of(self.base_of(node.name))
        if base is None:
            return None
        end = dict(base)
        node.data["sources_resolved"] = []
        for source in manifest["sources"]:
            src_name = self.resolve(source["path"], source["sha256"], why=f"source of {node.name}")
            src = self.end_of(src_name)
            if src is None:
                return None
            node.data["sources_resolved"].append(src_name)
            for key, origin in src.items():
                end.setdefault(key, origin)
        return end

    def spelling(self, origin: str, key: Key) -> str | None:
        return self._spelling.get(origin, {}).get(key)


# ------------------------------------------------------------------------------------------- the tables

class Tables:

    def __init__(self, root: Path) -> None:
        self.root = root
        self.chain = Chain(root)
        self.md: list[str] = []
        self.js: dict[str, Any] = {}
        self.scans = read_sha_list(root / SCANS_FILE)
        self.tools = read_sha_list(root / TOOLS_FILE)
        self.streams: tuple[str, ...] = ()
        self.values: dict[str, Any] = {}

    def section(self, title: str, read_from: str, body: str) -> None:
        self.md += [f"## {title}", "", f"Read from: {read_from}", "", body, ""]

    def machine_1(self) -> Path:
        return self.chain.machine_dir("machine-1")

    def repair_file(self, name: str) -> Path | None:
        for machine in ("machine-1", "machine-4"):
            path = self.chain.machine_dir(machine) / name
            if path.exists():
                return path
        return None

    # --- T0: the copies that exist on both machines
    def t0_copies(self) -> None:
        rows: list[list[Any]] = []
        hob, m4 = self.chain.machine_dir("machine-1"), self.chain.machine_dir("machine-4")
        for path in sorted(p for p in hob.rglob("*") if p.is_file()):
            rel = path.relative_to(hob)
            twin = m4 / rel
            if not twin.exists():
                continue
            same = sha256_of(path) == sha256_of(twin)
            rows.append([str(rel), "same bytes" if same else "DIFFERENT"])
            self.chain.rec(f"copy {rel} is the same on machine 4 and machine 1", same, "sha256 of both copies")
        only_hob = sorted(str(p.relative_to(hob)) for p in hob.rglob("*") if p.is_file() and not (m4 / p.relative_to(hob)).exists())
        shared_dirs = sorted({str(PurePosixPath(r[0]).parts[0]) for r in rows if "/" in r[0]})
        only_m4_in_shared = sorted(str(p.relative_to(m4)) for d in shared_dirs for p in (m4 / d).rglob("*")
                                   if p.is_file() and not (hob / p.relative_to(m4)).exists())
        body = md_table(["path under runs/machine-1 and runs/machine-4", "comparison"], rows)
        body += "\n\nOnly under runs/machine-1: " + ", ".join(only_hob)
        body += "\n\nOnly under runs/machine-4, in the folders both hold: " + ", ".join(only_m4_in_shared)
        body += ("\n\nMachine of a step: machine 1 when its folder (or the merge manifest) is under runs/machine-1, "
                 "else machine 4.  Where both copies exist, the machine 4 copy (the one with events.jsonl) is read.")
        self.js["T0"] = {"pairs": rows, "only_machine_1": only_hob, "only_machine_4_in_shared_folders": only_m4_in_shared}
        self.section("T0 The copies on both machines", "runs/machine-1 and runs/machine-4, byte comparison (sha256)", body)

    # --- T1: the scans and the tools
    def _lines_files(self) -> dict[str, Path]:
        return {p.name[: -len(".lines.json")] + ".tiff": p for p in sorted(self.machine_1().glob("*.lines.json"))}

    def _capture_use(self) -> dict[str, dict[str, Any]]:
        use: dict[str, dict[str, Any]] = {}
        for node in self.chain.nodes.values():
            report = node.data.get("report")
            if node.kind != "receiver" or report is None:
                continue
            for cf in report.get("capture_facts", []):
                entry = use.setdefault(cf["capture"], {"runs": [], "dpi": set(), "shape": set()})
                entry["runs"].append(node.name)
                entry["dpi"].add(cf.get("dpi"))
                entry["shape"].add(tuple(cf.get("shape_yx", ())))
        return use

    def t1_scans(self) -> None:
        lines = self._lines_files()
        original_of = {twin: PurePosixPath(read_json(p)["scan"]).name for twin, p in lines.items()}
        twin_of = {orig: twin for twin, orig in original_of.items()}
        use = self._capture_use()
        rows: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        tiffs = [n for n in self.scans if n.endswith(".tiff")]
        for name in tiffs:
            sha = self.scans[name]
            twin = REPAIRED_MARK in name
            lines_path = lines.get(name) if twin else lines.get(twin_of.get(name, ""))
            lj = read_json(lines_path) if lines_path else None
            page = GT_PAGE.search(lj["gt"]) if lj else None
            if twin:
                tj_path = self.repair_file(name + ".json")
                tj = read_json(tj_path) if tj_path else None
                dpi = tj["resolution"] if tj else NOT_IN_FILE
                size = tj["full_output_hw"] if tj else NOT_IN_FILE
                size_from = f"{name}.json" if tj else NOT_IN_FILE
            else:
                dpi = lj.get("dpi", NOT_IN_FILE) if lj else NOT_IN_FILE
                size = lj["scan_shape_hw"] if lj else NOT_IN_FILE
                size_from = lines_path.name if lj else NOT_IN_FILE
            u = use.get(sha)
            in_runs = sorted(set(u["runs"])) if u else []
            run_shape = sorted(u["shape"]) if u else []
            if u and isinstance(size, list):
                self.chain.rec(f"{name}: pixel size in the repair files equals the runs' capture shape",
                               run_shape == [tuple(size)], f"{size} vs {run_shape}")
            rows.append([name, "repaired twin" if twin else "scan", int(page[1]) if page else NOT_IN_FILE,
                         str(dpi), " x ".join(map(str, size)) if isinstance(size, list) else size, size_from,
                         ", ".join(sorted({str(v) for v in u["dpi"]})) if u else "no run",
                         len(in_runs), sha[:16]])
            js.append({"file": name, "repaired": twin, "page_index": int(page[1]) if page else None,
                       "resolution_dpi": dpi, "size_hw_px": size, "size_from": size_from,
                       "declared_dpi_in_runs": sorted(u["dpi"]) if u else [], "runs": in_runs,
                       "sha256": sha})
        n_twins = sum(1 for n in tiffs if REPAIRED_MARK in n)
        body = md_table(["file", "kind", "page index (gt)", "resolution dpi", "size h x w px", "size from",
                         "declared dpi in runs", "runs that read it", "sha256[:16]"], rows)
        body += (f"\n\n{len(tiffs)} scans in {SCANS_FILE}, {n_twins} of them repaired twins.  Page index is "
                 "the ground-truth page the repair script laid over the scan (file pN is page N-1).  The "
                 "resolution of an original scan is in its twin's .lines.json only where the script wrote one "
                 "(v2); the twins' resolution is the .tiff.json's resolution tag.")
        # the tools
        trows: list[list[Any]] = []
        tjs: list[dict[str, Any]] = []
        manifests = {PurePosixPath(m["output"]["path"]).name: m["output"]["sha256"]
                     for m in self._all_manifests()}
        for src in self._merge_sources():
            manifests.setdefault(PurePosixPath(src["path"]).name, src["sha256"])
        for name, sha in self.tools.items():
            base = PurePosixPath(name).name
            found = sorted(p for p in (self.root / RUNS_DIR).rglob(base) if p.is_file())
            found += sorted(p for p in (self.root / LAB_DIR).rglob(base) if p.is_file())
            copies = [(str(p.relative_to(self.root)), sha256_of(p)) for p in found]
            in_manifest = manifests.get(base)
            checks = [c[1] == sha for c in copies] + ([in_manifest == sha] if in_manifest else [])
            verdict = ("equal" if checks and all(checks) else "DIFFERENT" if checks else "no copy, no manifest")
            if checks:
                self.chain.rec(f"{TOOLS_FILE}: {base}", all(checks), f"{len(copies)} copies, manifest {bool(in_manifest)}")
            trows.append([name, sha[:16], ", ".join(c[0] for c in copies) or "none copied",
                          "yes" if in_manifest else "no", verdict])
            tjs.append({"name": name, "sha256": sha, "copies": copies, "manifest_sha256": in_manifest,
                        "verdict": verdict})
        body += "\n\n" + self._set_digests()
        body += "\n\nT1b The tools and products in " + TOOLS_FILE + "\n\n"
        body += md_table(["name", "sha256[:16]", "copies here", "sha in a manifest", "against the list"], trows)
        self.js["T1"] = {"scans": js, "tools": tjs, "payload_listed": self.scans.get(PAYLOAD_NAME),
                         "set_digests": self.js.pop("T1_set_digests")}
        self.section("T1 The scans", f"{SCANS_FILE}, {TOOLS_FILE}, runs/*/*.tiff.json, runs/machine-1/*.lines.json, "
                     "report.json capture_facts of every run, the merge and export manifests", body)

    def _set_digests(self) -> str:
        """The set digests of the scan sets, in the form docs/EXPERIMENT-LOG.md's header defines, from SCANS_FILE."""
        log_path = Path(__file__).resolve().parents[2] / EXPERIMENT_LOG
        header = log_path.read_text().split("\n- ", 1)[0]
        defined = next((line for line in header.splitlines() if line.startswith("Set digests:")), None)
        if defined is None or SET_DIGEST_FORM not in defined:
            self.js["T1_set_digests"] = {"defined": False, "header": header}
            return (f"Set digests: {EXPERIMENT_LOG}'s header defines no digest over a set of files in the form "
                    f"`{SET_DIGEST_FORM}`; none given.")
        rows: list[list[Any]] = []
        out: list[dict[str, Any]] = []
        pages = {int(m[1]) for p in self._lines_files().values() if (m := GT_PAGE.search(read_json(p)["gt"]))}
        for label, glob in SET_DIGEST_GLOBS:
            names = sorted(n for n in self.scans if fnmatch.fnmatchcase(n, glob))
            self.chain.rec(f"set digest {glob}: one file per ground-truth page the repair files name",
                           len(names) == len(pages), f"{len(names)} files, {len(pages)} pages")
            listing = "".join(f"{self.scans[n]}  {n}\n" for n in names)
            digest = hashlib.sha256(listing.encode()).hexdigest()
            rows.append([label, f"`{glob}`", len(names), digest])
            out.append({"set": label, "glob": glob, "files": names, "digest": digest})
        self.js["T1_set_digests"] = {"defined": True, "form": defined, "sets": out}
        return ("Set digests, in the form " + EXPERIMENT_LOG + "'s header defines (" + defined.split(";")[0].strip()
                + "), computed "
                f"from the per-file sha256 in {SCANS_FILE} as the listing `shasum -a 256` prints for the glob "
                "(sha256, two spaces, name, newline; names in sorted order)\n\n"
                + md_table(["set", "glob", "files", "set digest (sha256)"], rows))

    def _all_manifests(self) -> list[dict[str, Any]]:
        out = []
        for node in self.chain.nodes.values():
            if node.kind in ("export", "merge"):
                out.append(node.data["manifest"])
            elif node.kind == "pass" and node.data.get(FACTS_MANIFEST):
                out.append(node.data[FACTS_MANIFEST])
        return out

    def _merge_sources(self) -> list[dict[str, Any]]:
        return [s for n in self.chain.nodes.values() if n.kind == "merge" for s in n.data["manifest"]["sources"]]

    # --- T2: the defect per scan
    @staticmethod
    def _printer_set(axis: dict[str, Any]) -> frozenset[int]:
        return frozenset(int(line["index"]) for line in axis["lines"] if not line.get("wandering"))

    def t2_defect(self) -> None:
        lines = self._lines_files()
        loaded = {twin: read_json(p) for twin, p in lines.items()}
        sets = {twin: (self._printer_set(lj["rows"]), self._printer_set(lj["cols"])) for twin, lj in loaded.items()}
        refs: dict[float | str, str] = {}
        for twin, lj in loaded.items():
            page = GT_PAGE.search(lj["gt"])
            if page and int(page[1]) == max(int(GT_PAGE.search(x["gt"])[1]) for x in loaded.values()):
                refs[str(self._dpi_of(twin))] = twin
        rows: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        same_rows = same_cols = same_both = 0
        for twin, lj in loaded.items():
            r, c = lj["rows"], lj["cols"]
            joints = lj.get("joints")
            ref = refs.get(str(self._dpi_of(twin)))
            eq_r = sets[twin][0] == sets[ref][0] if ref else None
            eq_c = sets[twin][1] == sets[ref][1] if ref else None
            same_rows += bool(eq_r)
            same_cols += bool(eq_c)
            same_both += bool(eq_r and eq_c)
            gaps_r = r.get("irregular_gaps", r.get("irregular_gaps_fixed_lines", []))
            gaps_c = c.get("irregular_gaps", c.get("irregular_gaps_fixed_lines", []))
            version = f"v{lj['version']} ({lj.get('source')})" if "version" in lj else "v1 (no version field)"
            wandering = c.get("count_wandering", len(c.get("wandering_not_inserted", [])))
            row = [PurePosixPath(lj["scan"]).name, version, len(sets[twin][0]), len(sets[twin][1]), wandering,
                   joints["count"] if joints else NOT_IN_FILE,
                   f"{joints['lattice']['spacing_px']:.3f}" if joints else NOT_IN_FILE,
                   "{:.4f} / {:.4f}".format(*lj["page_pitch_px"]),
                   f"{r['w_px_per_dot']:.4f} / {c['w_px_per_dot']:.4f}",
                   f"{len(gaps_r)}: " + ",".join(str(g[2]) for g in gaps_r), f"{len(gaps_c)}",
                   f"{r.get('expected_check', {}).get('note', NOT_IN_FILE)} / {c.get('expected_check', {}).get('note', NOT_IN_FILE)}",
                   f"{eq_r} / {eq_c} ({PurePosixPath(loaded[ref]['scan']).name if ref else 'no p7'})"]
            rows.append(row)
            js.append({"scan": PurePosixPath(lj["scan"]).name, "lines_file": lines[twin].name, "script": version,
                       "rows_printer": len(sets[twin][0]), "cols_printer": len(sets[twin][1]),
                       "cols_wandering": wandering, "rows_count_field": r["count"], "cols_count_field": c["count"],
                       "joints": joints["count"] if joints else None,
                       "joint_period_px": joints["lattice"]["spacing_px"] if joints else None,
                       "page_pitch_px_yx": lj["page_pitch_px"], "w_px_per_dot_rows_cols": [r["w_px_per_dot"], c["w_px_per_dot"]],
                       "irregular_gaps_rows": gaps_r, "irregular_gaps_cols": gaps_c,
                       "expected_check": [r.get("expected_check"), c.get("expected_check")],
                       "rows_equal_p7": eq_r, "cols_equal_p7": eq_c,
                       "p7_reference": PurePosixPath(loaded[ref]["scan"]).name if ref else None})
        ref_names = sorted(refs.values())
        refs_equal = (len(ref_names) == 2 and sets[ref_names[0]] == sets[ref_names[1]])
        summary = (f"Row set identical to page 7's (same resolution) on {same_rows} of {len(loaded)} scans; column "
                   f"set on {same_cols}; both on {same_both}.  The two page-7 references "
                   f"({', '.join(PurePosixPath(loaded[n]['scan']).name for n in ref_names)}) hold "
                   f"{'the same' if refs_equal else 'different'} row and column sets.  Printer lines are the lines "
                   "at one index (v1: not wandering; v1's wandering column lines are the scanner joints v2 "
                   "separates).")
        body = md_table(["scan", "script", "printer rows", "printer cols",
                         "wandering cols (v1: count_wandering; v2: wandering_not_inserted)", "scanner joints",
                         "joint period px", "page pitch px y / x", "w px/dot rows / cols",
                         "irregular row gaps (n: cells)", "irregular col gaps", "expected_check rows / cols",
                         "rows / cols = p7"], rows) + "\n\n" + summary
        self.js["T2"] = {"scans": js, "summary": {"rows_same": same_rows, "cols_same": same_cols,
                                                   "both_same": same_both, "n": len(loaded),
                                                   "p7_references_equal": refs_equal}}
        self.section("T2 The defect per scan", "runs/machine-1/*-reinserted.lines.json", body)

    def _dpi_of(self, twin: str) -> Any:
        path = self.repair_file(twin + ".json")
        return read_json(path)["resolution"][0] if path else None

    # --- T3: the repair per scan
    def t3_repair(self) -> None:
        geo: list[list[Any]] = []
        err: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        for twin in sorted(n for n in self.scans if n.endswith(".tiff") and REPAIRED_MARK in n):
            tj_path, ck_path = self.repair_file(twin + ".json"), self.repair_file(twin + ".check.json")
            if tj_path is None or ck_path is None:
                geo.append([twin] + [NOT_IN_FILE] * 9)
                continue
            tj, ck = read_json(tj_path), read_json(ck_path)
            b, a = ck["before"], ck["after"]
            cols = (tj["inserted_cols_px"] if "inserted_cols_px" in tj else
                    f"{tj['inserted_cols_px_printer']} + {tj['inserted_cols_px_joints']} joints")

            def step(side: dict[str, Any], name: str) -> str:
                return f"{side[name]['median_abs']:.3f}" if name in side else NOT_IN_FILE
            geo.append([twin, tj["inserted_rows_px"], cols, " x ".join(map(str, tj["full_output_hw"])),
                        f"{b['pitch_y_px']:.4f} / {b['pitch_x_px']:.4f}", f"{a['pitch_y_px']:.4f} / {a['pitch_x_px']:.4f}",
                        f"{step(b, 'row_step_at_lines_px')} -> {step(a, 'row_step_at_lines_px')}",
                        f"{step(b, 'col_step_at_lines_px')} -> {step(a, 'col_step_at_lines_px')}",
                        f"{step(b, 'col_step_at_joints_px')} -> {step(a, 'col_step_at_joints_px')}",
                        f"{b.get('former_thin_cells', NOT_IN_FILE)} of {b.get('cells', NOT_IN_FILE)}"])
            for plane in sorted(b["raw_cell_error"]):
                eb, ea = b["raw_cell_error"][plane], a["raw_cell_error"][plane]

                def pair(name: str) -> str:
                    return f"{eb[name]:.4f} -> {ea[name]:.4f}" if name in eb else NOT_IN_FILE
                err.append([twin, plane, pair("all"), pair("on_former_thin_cells"), pair("elsewhere"),
                            pair("on_joint_cells")])
            js.append({"twin": twin, "tiff_json": tj, "check_json": ck})
        body = md_table(["twin", "rows inserted px", "cols inserted px", "output h x w px",
                         "cell pitch before y / x px", "after y / x px", "median |step| at row lines px before -> after",
                         "at column lines", "at joints", "former thin cells (sample)"], geo)
        body += "\n\nRaw single-threshold cell error per plane, before -> after, as the check files give them\n\n"
        body += md_table(["twin", "plane", "all cells", "former thinned cells", "elsewhere", "joint cells"], err)
        self.js["T3"] = js
        self.section("T3 The repair per scan", "runs/*/*-reinserted.tiff.json and *.tiff.check.json "
                     "(the machine 1 copy; T0 compares the machine 4 copy)", body)

    # --- the derived quantities every later table reads
    def derive(self) -> None:
        ch = self.chain
        final_run = [n for n in ch.nodes.values() if n.kind == "receiver" and (n.folder / "facts.npz").exists()]
        self.final_run = final_run[0].name if final_run else None
        for node in ch.nodes.values():
            ch.end_of(node.name)
        # the grid, from the last receiver run's RunOpen, against the format the argv names
        last = max((n for n in ch.nodes.values() if n.kind == "receiver" and n.data.get("events")),
                   key=lambda n: n.start_s or 0.0)
        run_open = last.data["events"]["other"]["RunOpen"][0]
        self.grid = {"tiles_yx": tuple(run_open["tiles_yx"]), "pages": int(run_open["pages"]),
                     "streams": tuple(run_open["stream_ids"]), "format": run_open["format_id"], "from": last.name}
        self.streams = self.grid["streams"]
        row = resolve_format_ref(last.data["argv_flags"]["--format"][0])
        ch.rec("grid of RunOpen equals the format's", tuple(row.tiles_yx) == self.grid["tiles_yx"]
               and tuple(s.stream_id for s in row.streams) == self.streams,
               f"{self.grid['tiles_yx']} {self.streams} vs {tuple(row.tiles_yx)}")
        self.n_tiles = self.grid["tiles_yx"][0] * self.grid["tiles_yx"][1]
        v = self.values
        for node in ch.nodes.values():
            p = node.name
            v[f"{p}:machine"] = node.machine
            end = ch.end_of(p)
            if node.kind == "receiver":
                report = node.data["report"]
                inputs = node.data["inputs"]
                v[f"{p}:inputs_repaired"] = sum(1 for x in inputs if REPAIRED_MARK in x)
                v[f"{p}:inputs_total"] = len(inputs)
                if report is not None:
                    v[f"{p}:end"] = report["close"]["certified"]
                    v[f"{p}:replayed"] = (report["replayed"] or {}).get("certified", 0)
                    v[f"{p}:status"] = report["close"]["status"]
                if end is not None:
                    v[f"{p}:new"] = len(node.data["new_keys"])
                    self._check_receiver(node, end)
                if node.data.get("first_verified_check"):
                    v[f"{p}:verified_at"] = node.data["first_verified_check"]["certified"]
            elif node.kind == "pass":
                close = node.data["close.json"]
                base_set = ch.set_node(ch.base_of(p))
                v[f"{p}:base_set"] = base_set
                v[f"{p}:added"] = close["n_from_analyzer"] if close else len(ch.mints[p])
                if close:
                    v[f"{p}:total"] = close["n_certificates"]
                    v[f"{p}:base_total"] = close["n_from_production"]
                self._check_pass(node, end)
            elif node.kind == "merge":
                self._check_merge(node, end)
            elif node.kind == "export":
                self._check_export(node, end)
            elif node.kind == "union":
                ub = node.data["union_base"]
                facts_node = ch.base_of(p)
                fm = None if facts_node is None else ch.nodes[facts_node].data.get(FACTS_MANIFEST) or ch.nodes[facts_node].data.get("manifest")
                if fm:
                    ch.rec(f"{p}: union-base n_facts equals the export it links", ub["n_facts"] == fm["output"]["n_facts"],
                           f"{ub['n_facts']} vs {fm['output']['n_facts']}")
        self._check_final_snapshot()

    def _check_receiver(self, node: Node, end: Origins) -> None:
        ch, p = self.chain, node.name
        report, events = node.data["report"], node.data["events"]
        replayed = (report["replayed"] or {}).get("certified", 0)
        base = ch.end_of(ch.base_of(p)) if node.base_ref else {}
        ch.rec(f"{p}: replayed equals the end of what it resumed from", replayed == len(base or {}),
               f"report {replayed}, rebuilt {len(base or {})}")
        ends = {"report close": report["close"]["certified"], "report run_done": report["run_done"]["certified"],
                "RunDone event": events["other"]["RunDone"][-1]["certified"],
                "last CloseCheck": events["close_checks"][-1]["certified"] if events["close_checks"] else None,
                "rebuilt set": len(end)}
        ch.rec(f"{p}: end count agrees everywhere", len(set(ends.values())) == 1, json.dumps(ends))
        new = node.data["new_keys"]
        plane = dict(report["plane_certs"])
        ch.rec(f"{p}: new keys equal report plane_certs", by_plane(new, self.streams) == {s: plane.get(s, 0) for s in self.streams},
               f"{by_plane(new, self.streams)} vs {plane}")
        want = [self.scans.get(x, "")[:12] for x in node.data["inputs"]]
        have = [c["sha12"] for c in report["captures"]]
        ch.rec(f"{p}: argv inputs are the captures the report names (by {SCANS_FILE})", sorted(want) == sorted(have),
               f"{len(want)} argv inputs, {len(have)} captures")
        at = node.data.get("set_at_first_verified")
        if at is not None:
            ch.rec(f"{p}: set at the first VERIFIED CloseCheck has its count", len(at) == node.data["first_verified_check"]["certified"],
                   f"{len(at)} vs {node.data['first_verified_check']['certified']}")

    def _check_pass(self, node: Node, end: Origins | None) -> None:
        ch, p, d = self.chain, node.name, node.data
        n_mints = len(ch.mints[p])
        base = ch.end_of(ch.base_of(p))
        close, footer, log = d["close.json"], d["footer"], d["log"]
        counts = {"mints rows": n_mints, "close n_from_analyzer": close and close["n_from_analyzer"],
                  "footer n_mints": footer and footer.get("n_mints"), "log pass done": log and log.get("pass_certified")}
        present = {k: c for k, c in counts.items() if c is not None}
        ch.rec(f"{p}: certificates earned agree", len(set(present.values())) == 1, json.dumps(present))
        ch.rec(f"{p}: no mint was already in its base", d.get("mints_already_in_base", 0) == 0,
               f"{d.get('mints_already_in_base')} already certified")
        if close and base is not None:
            ch.rec(f"{p}: close n_from_production equals its base", close["n_from_production"] == len(base),
                   f"{close['n_from_production']} vs rebuilt {len(base)}")
            ch.rec(f"{p}: close total equals base + mints", close["n_certificates"] == len(end or {}),
                   f"{close['n_certificates']} vs rebuilt {len(end or {})}")
        fm = d.get(FACTS_MANIFEST)
        if fm:
            added = {tuple(k) for k in fm["added_keys"]}
            ch.rec(f"{p}: its export added exactly its mints", added == {key_of(r) for r in ch.mints[p]},
                   f"{len(added)} added keys vs {n_mints} mints")
            ch.rec(f"{p}: its export's snapshot is its base", fm["snapshot"]["n_certificates"] == len(base or {}),
                   f"{fm['snapshot']['n_certificates']} vs {len(base or {})}")

    def _check_merge(self, node: Node, end: Origins | None) -> None:
        ch, p, m = self.chain, node.name, node.data["manifest"]
        base = ch.end_of(ch.base_of(p)) or {}
        added = {k: o for k, o in (end or {}).items() if k not in base}
        srcs = [ch.end_of(s) or {} for s in node.data.get("sources_resolved", [])]
        already = sum(1 for s in srcs for k in s if k in base)
        taken_analyzer = sum(1 for o in added.values() if ch.nodes[o].kind == "pass")
        v = self.values
        v[f"{p}:base_total"] = m["base"]["n_certificates"]
        v[f"{p}:taken"] = m["added"]
        v[f"{p}:total"] = m["output"]["n_certificates"]
        v[f"{p}:source_set"] = node.data.get("sources_resolved", [None])[0]
        v[f"{p}:taken_analyzer"] = sum(n for s, n in m["added_by_source_spelling"].items() if s.startswith("analyzer/"))
        ch.rec(f"{p}: rebuilt base, taken and total equal the manifest",
               (len(base), len(added), len(end or {})) == (m["base"]["n_certificates"], m["added"], m["output"]["n_certificates"]),
               f"rebuilt {(len(base), len(added), len(end or {}))}")
        ch.rec(f"{p}: rebuilt 'already there' equals the manifest",
               already == sum(s["already_there_same_bits"] for s in m["sources"]), f"rebuilt {already}")
        ch.rec(f"{p}: rebuilt taken by page and by stream equal the manifest",
               {str(k): n for k, n in sorted(Counter(k[0] for k in added).items())} == m["added_by_page"]
               and dict(sorted(Counter(k[3] for k in added).items())) == m["added_by_stream"],
               f"{dict(Counter(k[0] for k in added))}")
        ch.rec(f"{p}: analyzer-minted among the taken: rebuilt origins equal the manifest's spelling",
               taken_analyzer == v[f"{p}:taken_analyzer"], f"rebuilt {taken_analyzer}, manifest {v[f'{p}:taken_analyzer']}")
        listed = self.tools.get(PurePosixPath(m["output"]["path"]).name) or next(
            (s for n, s in self.tools.items() if PurePosixPath(n).name == PurePosixPath(m["output"]["path"]).name), None)
        if listed:
            ch.rec(f"{p}: output sha equals {TOOLS_FILE}", listed == m["output"]["sha256"], listed[:16])

    def _check_export(self, node: Node, end: Origins | None) -> None:
        ch, p, m = self.chain, node.name, node.data["manifest"]
        base = ch.end_of(ch.base_of(p)) or {}
        added = {k for k in (end or {}) if k not in base}
        ch.rec(f"{p}: added keys equal the mints of its ledgers ({', '.join(node.data.get('ledger_passes', []))})",
               added == {tuple(k) for k in m["added_keys"]}, f"rebuilt {len(added)}, manifest {len(m['added_keys'])}")
        ch.rec(f"{p}: snapshot and output counts equal the rebuilt sets",
               (m["snapshot"]["n_certificates"], m["output"]["n_certificates"]) == (len(base), len(end or {})),
               f"rebuilt {(len(base), len(end or {}))}")

    def _check_final_snapshot(self) -> None:
        ch = self.chain
        if self.final_run is None:
            ch.rec("a copied snapshot exists", False, "no receiver folder holds facts.npz")
            self.final_certs = None
            return
        self.final_certs = read_certs(ch.nodes[self.final_run].folder / "facts.npz")
        end = ch.end_of(self.final_run) or {}
        ch.rec(f"{self.final_run}/facts.npz holds exactly the rebuilt set", set(self.final_certs) == set(end),
               f"snapshot {len(self.final_certs)}, rebuilt {len(end)}, "
               f"only in snapshot {len(set(self.final_certs) - set(end))}, only rebuilt {len(set(end) - set(self.final_certs))}")
        mismatch: Counter[str] = Counter()
        for key, source in self.final_certs.items():
            origin = end.get(key)
            if origin is not None and ch.spelling(origin, key) != source:
                mismatch[f"{ch.nodes[origin].kind}:{origin}"] += 1
        self.source_mismatch = dict(mismatch)
        ch.rec(f"{self.final_run}/facts.npz: every certificate's source is its rebuilt origin's spelling",
               not mismatch, f"mismatches by origin {dict(mismatch)}")

    # --- T4: receiver runs
    def ordered(self, kinds: tuple[str, ...]) -> list[Node]:
        return sorted((n for n in self.chain.nodes.values() if n.kind in kinds),
                      key=lambda n: (n.start_s if n.start_s is not None else float("inf"), n.name))

    def t4_receivers(self) -> None:
        ch = self.chain
        rows: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        for node in self.ordered(("receiver", "union")):
            p, d = node.name, node.data
            report = d.get("report")
            if node.kind == "union":
                ub = d["union_base"]
                rows.append([p, node.machine, "analyzer union-base folder, no receiver run",
                             f"facts {ub['facts']} ({ub['n_facts']:,} facts); report.json and argv copied from "
                             f"{ub['base_run_dir']}"] + [""] * 12)
                js.append({"run": p, "kind": "union-base", "union_base": ub})
                continue
            flags, inputs = d["argv_flags"], d["inputs"]
            dpis = Counter(flags.get("--dpi-force", []))
            n_rep = sum(1 for x in inputs if REPAIRED_MARK in x)
            capt = f"{len(inputs)} @ " + ", ".join(f"{k} x{n}" for k, n in sorted(dpis.items())) + f"; repaired {n_rep}"
            resume = flags.get("--resume", [None])[0]
            resumed = f"{resume} -> {ch.base_of(p)}" if resume else "none (fresh)"
            end = ch.end_of(p)
            if report is None:
                rows.append([p, node.machine, " ".join(d["tree"] or [NOT_IN_FILE]), capt, resumed,
                             flags.get("--workers", [NOT_IN_FILE])[0]] + [NOT_IN_FILE] * 10)
                js.append({"run": p, "machine": node.machine, "tree": d["tree"], "inputs": inputs,
                           "argv_flags": flags, "report": None, "events": None})
                continue
            close, rd = report["close"], report["run_done"]
            plugins = {pl["plugin"]: pl for pl in report["scheduler"]["plugins"]}
            place = plugins.get("place", {})
            refine = plugins.get("refine.color", {})
            cpu_report_s = sum(float(pl["cpu_s"]) for pl in plugins.values())
            queued = sum(int(pl["queued"]) for pl in plugins.values())
            inflight = sum(int(pl["inflight"]) for pl in plugins.values())
            self._check_queue(node, plugins)
            ev = d["events"]
            total_planes = by_plane(end, self.streams) if end is not None else None
            status = close["status"] + (f" sha {rd['payload_sha256'][:16]} {rd['n_bytes']:,} B"
                                        if close["status"] == "verified" else "")
            replayed = report["replayed"]["certified"] if report["replayed"] else "none (report: null)"
            rows.append([p, node.machine, " ".join(d["tree"] or [NOT_IN_FILE]), capt, resumed,
                         flags.get("--workers", [NOT_IN_FILE])[0], replayed,
                         f"{close['certified']:,} (" + " ".join(f"{s} {n:,}" for s, n in (total_planes or {}).items()) + ")",
                         " ".join(f"{s} {n:,}" for s, n in report["plane_certs"]), status,
                         f"{num(place.get('jobs'))} / {num(place.get('poses'))}",
                         num(refine.get("poses")),
                         f"{cpu_report_s:,.1f} / {ev['total_cpu_s']:,.1f}" if ev else f"{cpu_report_s:,.1f} / {NOT_IN_FILE}",
                         NOT_IN_FILE, str(report["pages"]), f"{queued:,} ({inflight:,} in flight)"])
            js.append({"run": p, "machine": node.machine, "tree": d["tree"], "inputs": inputs, "argv_flags": flags,
                       "resumed_from": resume, "workers": flags.get("--workers", [None])[0],
                       "replayed": report["replayed"], "close": close, "run_done": rd,
                       "this_run_by_plane": dict(report["plane_certs"]), "total_by_plane": total_planes,
                       "place": place, "refine_color": refine, "cpu_s_report_plugins": cpu_report_s,
                       "cpu_s_events_jobdone": ev["total_cpu_s"] if ev else None, "wall_s": None,
                       "pages": report["pages"], "contradictions": report.get("contradictions"),
                       "queued_at_stop": queued, "inflight_at_stop": inflight,
                       "queued_by_plugin": {n: int(pl["queued"]) for n, pl in plugins.items() if pl["queued"]},
                       "events_n": ev["n_events"] if ev else None,
                       "event_keys_already_replayed": d.get("event_keys_already_replayed"),
                       "recertified_events": ev["recert"] if ev else None})
        body = md_table(["run (time order)", "machine", "tree", "captures (declared dpi; repaired)", "resumed from",
                         "workers", "replayed at start", "certified at end (total by plane, rebuilt)",
                         "this run by plane (report plane_certs)", "status", "place jobs / poses", "refine.color poses",
                         "cpu s (report plugins / events JobDone)", "wall", "report pages",
                         "jobs queued at stop (report scheduler.plugins[].queued summed; in flight: .inflight summed)"],
                        rows)
        body += ("\n\nWall time: no report or events field holds one (events carry no clock); T9 gives the file "
                 "times.  'pages' is report.json's own 'pages' list as it stands.  Jobs queued at stop: the jobs "
                 "the scheduler still held when the run wrote its report; 0 queued and 0 in flight means it held no work.")
        self.js["T4"] = js
        self.section("T4 The receiver runs", "runs/*/run*/argv, tree, report.json (close, run_done, replayed, "
                     "plane_certs, scheduler.plugins, captures, pages), events.jsonl (TileOutcome, CloseCheck, JobDone, "
                     "RunOpen, RunDone), union-base.json", body)

    def _check_queue(self, node: Node, plugins: dict[str, dict[str, Any]]) -> None:
        """The report's queue at stop against the last EngineStat event of the run's events.jsonl."""
        events = node.folder / "events.jsonl"
        if not events.exists():
            return
        stat = last_event_of_type(events, ENGINE_STAT)
        if stat is None:
            self.chain.rec(f"{node.name}: events.jsonl holds an EngineStat", False, "none found")
            return
        from_events = {name: int(n) for name, n in stat["queued"] if n}
        from_report = {name: int(pl["queued"]) for name, pl in plugins.items() if pl["queued"]}
        self.chain.rec(f"{node.name}: queued per plugin in report.json equals the last EngineStat of events.jsonl",
                       from_events == from_report,
                       f"report {sum(from_report.values()):,}, events {sum(from_events.values()):,}")
        inflight = sum(int(pl["inflight"]) for pl in plugins.values())
        self.chain.rec(f"{node.name}: in flight in report.json equals the last EngineStat of events.jsonl",
                       inflight == int(stat["inflight"]), f"report {inflight}, events {stat['inflight']}")

    # --- T5: analyzer passes
    def t5_passes(self) -> None:
        ch = self.chain
        rows: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        n_pages = self.grid["pages"]
        for node in self.ordered(("pass",)):
            p, d = node.name, node.data
            header, close, log = d["header"], d["close.json"], d["log"]
            lf, lmd, footer = d.get("log_first"), d.get("ledger_md"), d["footer"]
            base_name = ch.base_of(p)
            base = ch.end_of(base_name) or {}
            open_by_page = {pg: self.n_tiles * len(self.streams) - sum(1 for k in base if k[0] == pg) for pg in range(n_pages)}
            mint_pages = sorted({int(r["page"]) for r in ch.mints[p]})
            open_on_mint_pages = sum(open_by_page[pg] for pg in mint_pages)
            gens = log["generations"] if log else {}
            gen_text = ", ".join(f"g{g}+{gens[g]['certified']}" if "certified" in gens[g] else f"g{g} unfinished"
                                 for g in sorted(gens)) if gens else NOT_IN_FILE
            cons = (close or {}).get("consistency", {})
            close_text = (f"{close['status']}; total {close['n_certificates']:,} = production {close['n_from_production']:,}"
                          f" + analyzer {close['n_from_analyzer']:,}; consistency checked {cons.get('checked')}, proven "
                          f"{cons.get('proven')}, redundant {num(cons.get('n_redundant'))}, consistent "
                          f"{num(cons.get('n_consistent'))}, inconsistent {num(cons.get('n_inconsistent'))}") if close else NOT_IN_FILE
            wall = log.get("pass_wall_s") if log else None
            wall_text = hms(wall) if wall is not None else (f"stopped at {hms(d.get('log_last_elapsed_s'))} (no 'pass done')"
                                                           if d.get("log_last_elapsed_s") is not None else NOT_IN_FILE)
            ck = d["checkpoint.json"]
            peak = (f"{d['log_peak_rss_gb']:.2f} GB (log)" if d.get("log_peak_rss_gb") is not None else NOT_IN_FILE)
            if ck:
                peak += f"; checkpoint '{ck['memory']['line']}' at {ck['written_at']}"
            rows.append([p, node.machine, f"{header['run_dir']} (set {ch.set_node(base_name)}, {len(base):,})",
                         f"{header['n_targets']:,}; open in base {sum(open_by_page.values()):,}, on the mint pages "
                         f"{open_on_mint_pages:,}", ",".join(map(str, mint_pages)) or "none",
                         header.get("knobs_from"),
                         (f"{lf['arms']} arms; rules {lf['rules']}; rungs {lf['rungs']}; workers {lf['workers']}; "
                          f"generations <= {lf['generations_cap']}") if lf else NOT_IN_FILE,
                         f"rungs {lmd.get('rungs')}; generations run {lmd.get('generations run')}" if lmd else NOT_IN_FILE,
                         gen_text, len(ch.mints[p]), close_text, wall_text, peak])
            js.append({"pass": p, "machine": node.machine, "run_dir": header["run_dir"], "base_set": ch.set_node(base_name),
                       "base_certificates": len(base), "n_targets": header["n_targets"], "open_in_base_by_page": open_by_page,
                       "mint_pages": mint_pages, "profile": header.get("knobs_from"), "arms": header.get("arms"),
                       "log_first_line": lf, "ledger_md_header": lmd, "generations_log": gens,
                       "mints": len(ch.mints[p]), "mints_by_plane": by_plane([key_of(r) for r in ch.mints[p]], self.streams),
                       "footer": {k: v for k, v in (footer or {}).items() if k not in ("arms", "captures", "provenance")},
                       "close": {k: v for k, v in (close or {}).items() if k not in ("blocks", "analyzer_keys")},
                       "wall_s_log": wall, "peak_rss_gb_log": d.get("log_peak_rss_gb"),
                       "checkpoint": {k: ck[k] for k in ("reason", "written_at", "memory", "elapsed_seconds")} if ck else None})
        body = md_table(["pass (time order)", "machine", "built on (run_dir; rebuilt set, certificates)",
                         "targets (header) vs open", "pages of its mints", "profile", "log first line",
                         "ledger.md header", "generations (log)", "certificates earned (mints)", "close.json", "wall (log)",
                         "peak memory"], rows)
        body += ("\n\nThe pages a pass targeted are not in its header (the --pages flag is not recorded); the column "
                 "gives the pages its mints fall on, and the targets column the base's open tile streams on all pages "
                 "and on those pages.")
        self.js["T5"] = js
        self.section("T5 The analyzer passes", "runs/*/ladder-*/mints.jsonl (header, rows, footer), close.json, "
                     "checkpoint.json, ledger.md, facts.npz.manifest.json; runs/*/ladder-*.log", body)

    # --- T6: the chain
    def t6_chain(self) -> None:
        ch = self.chain
        rows: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        for node in self.ordered(("receiver", "pass", "merge", "export", "union")):
            p = node.name
            base_name = ch.base_of(p) if node.base_ref else None
            base = ch.end_of(base_name) if node.base_ref else {}
            end = ch.end_of(p)
            if end is None:
                rows.append([p, node.kind, node.machine, base_name or "none", num(len(base) if base is not None else None),
                             NOT_IN_FILE, NOT_IN_FILE, "no events.jsonl or report.json copied: the run left no record"])
                js.append({"step": p, "kind": node.kind, "base": base_name, "before": len(base or {}), "after": None})
                continue
            added = {k: o for k, o in end.items() if k not in (base or {})}
            origins = Counter(added.values())
            where = {"receiver": "first certified in its events.jsonl",
                     "pass": "its mints.jsonl", "union": "a link to the facts it names, nothing added",
                     "export": f"the mints of {', '.join(node.data.get('ledger_passes', []))}",
                     "merge": f"taken from {', '.join(node.data.get('sources_resolved', []))}"}[node.kind]
            detail = "; ".join(f"{o} {n:,}" for o, n in origins.most_common())
            if node.kind == "receiver":
                spelled = Counter(ch.spelling(p, k) for k in added)
                detail = "; ".join(f"{s} {n:,}" for s, n in sorted(spelled.items(), key=lambda t: (-t[1], str(t[0]))))
            rows.append([p, node.kind, node.machine, base_name or "none", len(base or {}), len(end), len(added),
                         f"{where}" + (f" — by origin: {detail}" if detail and node.kind in ("merge", "export") else "")
                         + (f" — by source: {detail}" if detail and node.kind == "receiver" else "")
                         + " — by plane " + " ".join(f"{s} {n:,}" for s, n in by_plane(added, self.streams).items())])
            js.append({"step": p, "kind": node.kind, "machine": node.machine, "base": base_name,
                       "before": len(base or {}), "after": len(end), "added": len(added),
                       "before_by_plane": by_plane(base or {}, self.streams), "after_by_plane": by_plane(end, self.streams),
                       "added_by_origin": dict(origins)})
        body = md_table(["step (time order)", "kind", "machine", "builds on", "before", "after", "difference",
                         "where the difference came from"], rows)
        terms_md, terms_js = self._terms()
        body += "\n\n" + terms_md
        self.js["T6"] = {"steps": js, "terms": terms_js}
        self.section("T6 The chain", "every record of T4 and T5, the merge manifest, the export manifests, "
                     "union-base.json; sets rebuilt from events.jsonl and mints.jsonl", body)

    def _classify(self, origin: str) -> str:
        node = self.chain.nodes[origin]
        if node.kind == "receiver":
            n, rep = self.values[f"{origin}:inputs_total"], self.values[f"{origin}:inputs_repaired"]
            return "receiver on repaired scans" if rep == n else "receiver on unrepaired scans" if rep == 0 else "receiver on mixed scans"
        return "analyzer"

    def _terms(self) -> tuple[str, dict[str, Any]]:
        ch = self.chain
        first = None
        for node in self.ordered(("receiver",)):
            if node.data.get("first_verified_check"):
                first = node
                break
        out: dict[str, Any] = {}
        lines: list[str] = []
        moments: list[tuple[str, Origins]] = []
        if first is not None:
            cc = first.data["first_verified_check"]
            moments.append((f"at the first VERIFIED close (receiver run {first.name}, its CloseCheck at events line "
                            f"{cc['event']:,}, certified {cc['certified']:,})", first.data["set_at_first_verified"]))
        last = self.ordered(("pass",))[-1]
        if ch.end_of(last.name) is not None:
            moments.append((f"at the end state (after {last.name})", ch.end_of(last.name)))
        for title, keys in moments:
            groups: dict[str, Counter[str]] = {}
            for origin in keys.values():
                groups.setdefault(self._classify(origin), Counter())[origin] += 1
            lines.append(f"Certificates {title}:")
            entry: dict[str, Any] = {}
            for group in sorted(groups):
                terms = sorted(groups[group].items(), key=lambda t: (self.chain.nodes[t[0]].start_s or 0.0))
                lines.append(f"- {group} = " + " + ".join(f"{o} {n:,}" for o, n in terms)
                             + f" = {sum(groups[group].values()):,}")
                entry[group] = dict(terms)
            lines.append("- total = " + " + ".join(f"{sum(groups[g].values()):,}" for g in sorted(groups))
                         + f" = {len(keys):,}")
            lines.append("")
            out[title] = entry
        lines.append("Origin of a certificate: the step that first certified it in the chain that leads to the moment "
                     "(receiver runs: the run's own first TileOutcome; analyzer: the pass's mint).  'Repaired' means every "
                     "argv input of the run is a -reinserted twin.")
        return "\n".join(lines), out

    # --- T7: the end state
    def t7_end_state(self) -> None:
        ch = self.chain
        last = self.ordered(("pass",))[-1]
        snap = set(self.final_certs or {})
        final = snap | {key_of(r) for r in ch.mints[last.name]}
        pages = range(self.grid["pages"])
        rows: list[list[Any]] = []
        js: dict[str, Any] = {}
        for pg in pages:
            cert = by_plane([k for k in final if k[0] == pg], self.streams)
            rows.append([pg] + [f"{cert[s]:,} / {self.n_tiles - cert[s]:,}" for s in self.streams]
                        + [f"{sum(cert.values()):,} / {self.n_tiles * len(self.streams) - sum(cert.values()):,}"])
            js[str(pg)] = {s: {"certified": cert[s], "open": self.n_tiles - cert[s]} for s in self.streams}
        tot = by_plane(final, self.streams)
        universe = self.grid["pages"] * self.n_tiles * len(self.streams)
        rows.append(["all"] + [f"{tot[s]:,} / {self.grid['pages'] * self.n_tiles - tot[s]:,}" for s in self.streams]
                    + [f"{len(final):,} / {universe - len(final):,}"])
        body = md_table(["page index"] + [f"{s} certified / open" for s in self.streams] + ["all planes"], rows)
        body += (f"\n\nGrid from {self.grid['from']}'s RunOpen event: {self.grid['pages']} pages x "
                 f"{self.grid['tiles_yx'][0]} x {self.grid['tiles_yx'][1]} tiles x {len(self.streams)} planes = "
                 f"{universe:,} tile streams; certified {len(final):,} ({len(snap):,} in {self.final_run}/facts.npz + "
                 f"{len(final) - len(snap):,} minted by {last.name}), open {universe - len(final):,}.")
        ch.rec("end state equals the last pass's close total", len(final) == (last.data["close.json"] or {}).get("n_certificates"),
               f"{len(final)} vs {(last.data['close.json'] or {}).get('n_certificates')}")
        self.js["T7"] = {"by_page": js, "certified": len(final), "universe": universe, "grid": self.grid,
                         "snapshot": len(snap), "last_pass": last.name}
        self.section("T7 The end state", f"{self.final_run}/facts.npz (holo.receiver.snapshot.read), "
                     f"{last.name}/mints.jsonl, {self.grid['from']}/events.jsonl RunOpen", body)

    # --- T7b: the fountain at the closes
    def _first_verified_run(self) -> Node | None:
        return next((n for n in self.ordered(("receiver",)) if n.data.get("first_verified_check")), None)

    def t7b_fountain(self) -> None:
        ch = self.chain
        md: list[str] = []
        js: dict[str, Any] = {}
        first = self._first_verified_run()
        # (a) the close at the first VERIFIED, from that run's report.json
        if first is None or first.data.get("report") is None:
            md.append(f"The close at the first VERIFIED: {NOT_IN_FILE} (no receiver run with a verified CloseCheck "
                      "and a report.json).")
            js["first_verified"] = None
        else:
            close, cc = first.data["report"]["close"], first.data["first_verified_check"]
            blocks = close["blocks"]
            ch.rec(f"{first.name}: report close is the close at its first VERIFIED CloseCheck (certified)",
                   close["certified"] == cc["certified"], f"report {close['certified']}, CloseCheck {cc['certified']}")
            ch.rec(f"{first.name}: report close block 0 group rows equal the first VERIFIED CloseCheck's",
                   [g["rows"] for g in blocks[0]["groups"]] == cc["group_rows"] if blocks else False,
                   f"{len(blocks[0]['groups']) if blocks else 0} groups compared")
            rows: list[list[Any]] = []
            fjs: list[dict[str, Any]] = []
            for b in blocks:
                groups = b["groups"]
                needed = Counter(g["needed"] for g in groups)
                low = min(groups, key=lambda g: (g["rows"] - g["needed"], g["group"]))
                rows.append([b["block"], len(groups),
                             "; ".join(f"{n:,} ({c} groups)" for n, c in sorted(needed.items())),
                             f"{min(g['rows'] for g in groups):,} .. {max(g['rows'] for g in groups):,}",
                             low["group"], low["rows"], low["needed"], low["rows"] - low["needed"]])
                fjs.append({"block": b["block"], "n_groups": len(groups), "needed_by_group": [g["needed"] for g in groups],
                            "rows_by_group": [g["rows"] for g in groups],
                            "smallest_surplus": {"group": low["group"], "rows": low["rows"], "needed": low["needed"],
                                                 "surplus": low["rows"] - low["needed"]}})
            md.append(f"The close at the first VERIFIED ({first.name}/report.json close, status {close['status']}, "
                      f"certified {close['certified']:,}, k_total {close['k_total']:,}): {len(blocks)} blocks.")
            md.append("")
            md.append(md_table(["block", "column groups", "rows each group needs (groups)", "rows a group has (min .. max)",
                                "smallest surplus: group", "its rows", "its needed", "surplus (rows - needed)"], rows))
            js["first_verified"] = {"run": first.name, "status": close["status"], "certified": close["certified"],
                                    "k_total": close["k_total"], "n_blocks": len(blocks), "blocks": fjs}
        # (b) every close in time order
        rows = []
        cjs: list[dict[str, Any]] = []
        without: list[str] = []
        steps = sorted((n for n in ch.nodes.values() if n.kind in ("receiver", "pass")),
                       key=lambda n: (n.end_s if n.end_s is not None else float("inf"), n.name))
        for node in steps:
            if node.data.get("close.json") is None and (node.data.get("report") or {}).get("close") is None:
                without.append(node.name)
            for label, close in ((f"{node.name}/close.json", node.data.get("close.json")),
                                 (f"{node.name}/report.json close", (node.data.get("report") or {}).get("close"))):
                if not close or close.get("blocks") is None:
                    continue
                total = close.get("certified", close.get("n_certificates"))
                for b in close["blocks"]:
                    block = b.get("block", close["blocks"].index(b))
                    rows.append([label, clock(node.end_s), total, close["status"], block, b["have"], b["needed"],
                                 "null" if b["rank"] is None else b["rank"], b["short"], b["solved"]])
                    cjs.append({"record": label, "end": clock(node.end_s), "certified": total, "status": close["status"],
                                "block": block, **{k: b[k] for k in ("have", "needed", "rank", "short", "solved")}})
                self._check_close(label, close)
        md += ["", "Every close, in time order (the step's end time, T9):", "",
               md_table(["record", "end", "certified", "status", "block", "have", "needed", "rank", "short", "solved"], rows),
               "", "rank null: the file holds null (the block is not solved).  No close in the files of: "
               + (", ".join(without) or "none") + ".  The union-base folders' report.json are copies of their "
               "base_run_dir's (T4) and are not repeated."]
        js["closes"] = cjs
        js["steps_without_close"] = without
        # (c) the column groups a tile carries, from the generation side's format code
        spec_ref = first.data["argv_flags"]["--format"][0] if first is not None else None
        md += ["", "The column groups a tile of each plane carries:", ""]
        if spec_ref is None:
            md.append("not derivable: no run's argv names the format")
            js["tile_groups"] = None
        else:
            spec = resolve_gen_format(spec_ref)
            cg = spec.column_groups
            ch.rec("generation-side format's planes equal RunOpen's", tuple(spec.stream_ids) == self.streams,
                   f"{tuple(spec.stream_ids)} vs {self.streams}")
            seen = {b["n_groups"] for n in ch.nodes.values() if n.kind == "receiver"
                    for b in ((n.data.get("report") or {}).get("close") or {}).get("blocks") or []}
            ch.rec("every report close block has the format's number of column groups", seen == {cg.n_groups},
                   f"reports {sorted(seen)}, format {cg.n_groups}")
            trows = [[sid, width, carried, cg.bounds[carried], width - cg.bounds[carried]]
                     for sid, width, carried in zip(spec.stream_ids, cg.widths, cg.carried)]
            group_widths = Counter(cg.width(g) for g in range(cg.n_groups))
            md.append(md_table(["plane", "symbol width bits", "column groups a tile carries",
                                "bits the carried groups span", "bits after the last group"], trows))
            md += ["", f"Format {spec_ref}: one pooled symbol of {cg.symbol_bits:,} bits cut into {cg.n_groups} column "
                   "groups of " + ", ".join(f"{w} bits x{n}" for w, n in sorted(group_widths.items()))
                   + "; a tile carries consecutive groups."]
            js["tile_groups"] = {"format": spec_ref, "symbol_bits": cg.symbol_bits, "n_groups": cg.n_groups,
                                 "bounds": list(cg.bounds),
                                 "planes": {sid: {"width_bits": w, "carried": c, "carried_bits": cg.bounds[c]}
                                            for sid, w, c in zip(spec.stream_ids, cg.widths, cg.carried)}}
        self.js["T7b"] = js
        read_from = (f"{first.name if first else NOT_IN_FILE}/report.json close (blocks, groups) and events.jsonl "
                     "CloseCheck; every close.json and report.json close (blocks); the column groups from "
                     f"holo.format.resolve.resolve_format_ref({spec_ref!r}).column_groups "
                     "(holo.core.column_groups.column_groups of the row's stream symbol widths), the format named by "
                     "that run's argv --format")
        self.section("T7b The fountain at the closes", read_from, "\n".join(md))

    def _check_close(self, label: str, close: dict[str, Any]) -> None:
        ch = self.chain
        blocks = close["blocks"]
        solved = [b for b in blocks if b["solved"]]
        ch.rec(f"{label}: every solved block's rank equals its needed rows and its short is 0",
               all(b["rank"] == b["needed"] and b["short"] == 0 for b in solved), f"{len(solved)} of {len(blocks)} solved")
        ch.rec(f"{label}: k_total equals the blocks' needed rows summed", close["k_total"] == sum(b["needed"] for b in blocks),
               f"{close['k_total']} vs {sum(b['needed'] for b in blocks)}")
        if blocks and "groups" in blocks[0]:
            ok = all(len(b["groups"]) == b["n_groups"]
                     and b["groups_open"] == sum(not g["solved"] for g in b["groups"])
                     and b["short"] == max(0, b["needed"] - min(g["rows"] for g in b["groups"]))
                     and b["solved"] == (b["groups_open"] == 0)
                     for b in blocks)
            ch.rec(f"{label}: per block, groups listed = n_groups, groups_open = unsolved groups, "
                   "short = needed - fewest group rows, solved = no group open", ok, f"{len(blocks)} blocks")
        reason = close.get("reason")
        if reason and (m := CLOSE_REASON.search(reason)):
            want = (int(m[1]), int(m[2]), int(m[3]))
            have = (len(blocks) - len(solved), len(blocks), sum(b["short"] for b in blocks if not b["solved"]))
            ch.rec(f"{label}: its reason's unsolved blocks, blocks and rows short equal its blocks", want == have,
                   f"reason {want}, blocks {have}")

    # --- T8: the payload
    def t8_payload(self) -> None:
        ch = self.chain
        rows: list[list[Any]] = []
        shas: list[str] = []
        sizes: list[int] = []
        for node in self.ordered(("pass", "receiver")):
            close = node.data.get("close.json")
            if close is not None:
                rows.append([f"{node.name}/close.json", close["status"], close.get("payload_sha256") or "-",
                             num(close.get("payload_bytes"))])
                if close["status"] == "verified":
                    shas.append(close["payload_sha256"])
                    sizes.append(close["payload_bytes"])
            report = node.data.get("report")
            if report is not None and report["run_done"]["status"] == "verified":
                rd, cv = report["run_done"], report["close"]["verified"]
                rows.append([f"{node.name}/report.json run_done", rd["status"], rd["payload_sha256"], num(rd["n_bytes"])])
                rows.append([f"{node.name}/report.json close.verified", report["close"]["status"], cv["sha16"], num(cv["n_bytes"])])
                shas.append(rd["payload_sha256"])
                sizes += [rd["n_bytes"], cv["n_bytes"]]
                ch.rec(f"{node.name}: close.verified sha16 is the run_done sha's prefix",
                       rd["payload_sha256"].startswith(cv["sha16"]), cv["sha16"])
        for owner, log in sorted(ch.logs.items()):
            for line in log.read_text(errors="replace").splitlines():
                if m := LOG_VERIFIED.match(line):
                    rows.append([f"{log.relative_to(self.root)} (log of {owner})", "VERIFIED", m[2], num(int(m[1]))])
                    shas.append(m[2])
                    sizes.append(int(m[1]))
        listed = self.scans.get(PAYLOAD_NAME)
        all_equal = len(set(shas)) == 1 and len(set(sizes)) == 1
        body = md_table(["file", "status", "payload sha256", "bytes"], rows)
        body += (f"\n\nAll verified payload hashes equal: {all_equal} ({len(shas)} hashes, {len(sizes)} byte counts: "
                 f"{', '.join(f'{s:,}' for s in sorted(set(sizes)))}).  {PAYLOAD_NAME} in {SCANS_FILE}: "
                 f"{listed}; equal to them: {bool(listed) and set(shas) == {listed}}.")
        ch.rec("every verified payload has one sha256 and one byte count", all_equal, f"{set(shas)} {set(sizes)}")
        ch.rec(f"the verified payload is {PAYLOAD_NAME} of {SCANS_FILE}", bool(listed) and set(shas) == {listed}, str(listed))
        self.js["T8"] = {"rows": rows, "all_equal": all_equal, "listed": listed}
        self.section("T8 The payload", f"every close.json, every verified report.json, every console log, {SCANS_FILE}", body)

    # --- T9: the times
    def t9_times(self) -> None:
        ch = self.chain
        rows: list[list[Any]] = []
        js: list[dict[str, Any]] = []
        for node in self.ordered(("receiver", "pass", "merge", "export", "union")):
            log = ch.logs.get(node.name)
            files: list[str] = []
            for name in ("argv", "events.jsonl", "report.json", "mints.jsonl", "close.json", "ledger.md",
                         "union-base.json", FACTS_MANIFEST):
                path = node.folder / name
                if node.kind != "merge" and path.exists():
                    files.append(f"{name} {clock(mtime_s(path))}")
            if node.kind == "merge":
                files.append(f"{MERGE_MANIFEST} {clock(mtime_s(node.folder / MERGE_MANIFEST))}")
            if log:
                files.append(f"{log.name} {clock(mtime_s(log))}")
            extra = ""
            ck = node.data.get("checkpoint.json")
            if ck:
                written = datetime.fromisoformat(ck["written_at"])
                file_utc = datetime.fromtimestamp(mtime_s(node.folder / "checkpoint.json"), timezone.utc).replace(tzinfo=None)
                offset_min = round((file_utc - written).total_seconds() / 900) * 15
                extra = (f"checkpoint written_at {ck['written_at']} (no zone in the file; its file time says UTC"
                         f"{'-' if offset_min > 0 else '+'}{abs(offset_min) // 60:02d}:{abs(offset_min) % 60:02d}), "
                         f"elapsed {ck['elapsed']}")
            footer = node.data.get("footer")
            if footer and footer.get("seconds") is not None:
                extra += f"; footer seconds {hms(footer['seconds'])}"
            log_d = node.data.get("log")
            if log_d and log_d.get("pass_wall_s") is not None:
                extra += f"; log pass done {hms(log_d['pass_wall_s'])}"
            if node.kind == "receiver" and node.base_ref:
                base = ch.base_of(node.name)
                written_s, how = self.facts_written_s(base)
                late = written_s is not None and node.start_s is not None and written_s > node.start_s
                extra += (f"; resumes {base}, whose facts were written {clock(written_s)} ({how})"
                          + (" — AFTER this run's argv" if late else ""))
            span = (node.end_s - node.start_s) if node.start_s is not None and node.end_s is not None else None
            rows.append([node.name, node.kind, node.machine, clock(node.start_s), node.start_how, clock(node.end_s),
                         node.end_how, hms(span) if span else "-", "; ".join(files), extra.strip("; ")])
            js.append({"step": node.name, "kind": node.kind, "machine": node.machine, "start": clock(node.start_s),
                       "start_how": node.start_how, "end": clock(node.end_s), "end_how": node.end_how,
                       "span_s": span, "files": files, "notes": extra})
        empty = ", ".join(str(p.relative_to(self.root)) for p in ch.empty_logs)
        body = md_table(["step (time order)", "kind", "machine", "start", "start from", "end", "end from",
                         "end - start", "file times", "clock notes"], rows)
        body += (f"\n\nAll file times are modification times kept by the copy, shown in {CLOCK_NAME}; the run folders "
                 f"themselves carry the copy's time.  Empty console logs (0 bytes): {empty or 'none'}.  "
                 "Events and logs carry no wall clock of their own.  A receiver run starts at its argv file and ends "
                 "at its report.json; a pass's start is its mints.jsonl time less the footer's seconds (the fixed "
                 "point's own clock, loading not included) and it ends at its console log's last write.")
        self.js["T9"] = js
        self.section("T9 The times", "file modification times of every copied record; checkpoint.json written_at; "
                     "mints.jsonl footer seconds; ladder logs", body)

    # --- T10: what the printer says about scaling, and the fit that follows
    def _ipp_attributes(self, path: Path) -> dict[str, list[str]]:
        """attribute name -> every value the ipptool listing gives it (the response, not the request)."""
        out: dict[str, list[str]] = {}
        in_response = False
        for line in path.read_text().splitlines():
            if "status-code =" in line:
                in_response = True
            match = IPP_LINE.match(line)
            if in_response and match:
                out.setdefault(match.group(1), []).append(match.group(3).strip())
        return out

    def _pdf_page_boxes(self, path: Path) -> dict[str, Any]:
        """Every page object's /MediaBox, the page tree's /Count and /Kids, and every /MediaBox in the file."""
        data = path.read_bytes()
        pages: list[tuple[int, tuple[float, ...] | None]] = []
        count: int | None = None
        kids: int | None = None
        for match in PDF_OBJECT.finditer(data):
            start = match.end()
            ends = [i for i in (data.find(b"stream", start), data.find(b"endobj", start)) if i >= 0]
            head = data[start:min(ends)] if ends else data[start:]
            if PDF_PAGES.search(head):
                c = PDF_COUNT.search(head)
                k = PDF_KIDS.search(head)
                count = int(c.group(1)) if c else None
                kids = len(PDF_REF.findall(k.group(1))) if k else None
            elif PDF_PAGE.search(head):
                box = PDF_MEDIABOX.search(head)
                pages.append((int(match.group(1)),
                              tuple(float(v) for v in box.group(1).split()) if box else None))
        keys = {key: len(re.findall(rb"/" + key.encode() + rb"(?![A-Za-z])", data)) for key in PDF_KEYS_COUNTED}
        return {"pages": pages, "count": count, "kids": kids,
                "mediabox_anywhere": len(PDF_MEDIABOX.findall(data)), "bytes": len(data),
                "keys": keys, "object_streams": len(PDF_OBJSTM.findall(data))}

    def t10_scaling(self) -> None:
        ch = self.chain
        js: dict[str, Any] = {}
        md: list[str] = []

        def mm_to_dots(mm: float) -> float:
            return mm / MM_PER_INCH * ENGINE_DOTS_PER_INCH

        def one_in(scale: float) -> float:
            return 1.0 / (1.0 - scale)

        # (a) what the printer reports over IPP
        ipp_path = self.root / IPP_FILE
        ipp_text = ipp_path.read_text()
        ipp = self._ipp_attributes(ipp_path)
        ipp_sha = sha256_of(ipp_path)
        status_ok = "status-code = successful-ok" in ipp_text and "[PASS]" in ipp_text
        ch.rec(f"{IPP_FILE}: the Get-Printer-Attributes request passed with successful-ok", status_ok,
               "ipptool's [PASS] and status-code lines")
        for name in IPP_ATTRIBUTES:
            n_values = len(ipp.get(name, []))
            ch.rec(f"{IPP_FILE}: {name} appears once in the response", n_values == 1, f"{n_values} times")
        first = {name: (ipp[name][0] if ipp.get(name) else None) for name in IPP_ATTRIBUTES}
        col = first["media-col-default"] or ""

        def col_value(key: str) -> float | None:
            hit = re.search(rf"\b{re.escape(key)}=(\d+)", col)
            return float(hit.group(1)) if hit else None

        media_units = {"x": col_value("x-dimension"), "y": col_value("y-dimension")}
        margin_units = {side: col_value(f"media-{side}-margin") for side in IPP_MARGINS}
        media_mm = {axis: (v / IPP_UNITS_PER_MM if v is not None else None) for axis, v in media_units.items()}
        margin_mm = {side: (v / IPP_UNITS_PER_MM if v is not None else None) for side, v in margin_units.items()}
        keyword = IPP_MEDIA_KEYWORD.search(first["media-default"] or "")
        if keyword and None not in media_mm.values():
            same = (float(keyword.group(1)), float(keyword.group(2))) == (media_mm["x"], media_mm["y"])
            ch.rec("IPP media-col-default's media size equals the size media-default's keyword names", same,
                   f"{first['media-default']} against {media_mm['x']} x {media_mm['y']} mm")
        rows: list[list[Any]] = []
        for name in ("printer-make-and-model", "print-scaling-default", "print-scaling-supported",
                     "pdf-fit-to-page-default", "pdf-fit-to-page-supported", "document-format-default",
                     "sides-default", "media-default"):
            rows.append([name, first[name] or NOT_IN_FILE])
        for axis, label in (("x", "width"), ("y", "height")):
            units = media_units[axis]
            rows.append([f"media-col-default media-size {axis}-dimension (1/100 mm)",
                         f"{units:.0f} = {media_mm[axis]:.2f} mm ({label})" if units is not None else NOT_IN_FILE])
        for side in IPP_MARGINS:
            units = margin_units[side]
            rows.append([f"media-col-default media-{side}-margin (1/100 mm)",
                         f"{units:.0f} = {margin_mm[side]:.2f} mm" if units is not None else NOT_IN_FILE])
        rows.append(["printer-current-time, as the file gives it", first["printer-current-time"] or NOT_IN_FILE])
        rows.append(["file modification time", clock(mtime_s(ipp_path))])
        rows.append(["file sha256", ipp_sha])
        md += ["T10a What the printer reports over IPP (" + IPP_FILE + ")", "",
               md_table(["attribute", "value"], rows), ""]
        js["ipp"] = {"file": IPP_FILE, "sha256": ipp_sha, "file_mtime": clock(mtime_s(ipp_path)),
                     "attributes": first, "media_mm": media_mm, "margins_mm": margin_mm}

        # (b) the print file's page boxes
        listed = [(name, sha) for name, sha in self.tools.items() if PurePosixPath(name).name == PRINT_FILE_NAME]
        pdf_name, pdf_listed_sha = listed[0] if listed else (None, None)
        pdf_path = REPO_ROOT / pdf_name if pdf_name else None
        boxes: dict[str, Any] | None = None
        if pdf_path is None or not pdf_path.is_file():
            md += [f"T10b The print file's page boxes: {pdf_name or PRINT_FILE_NAME}: {NOT_IN_FILE}", ""]
            js["pdf"] = {"name": pdf_name, "present": False}
        else:
            pdf_sha = sha256_of(pdf_path)
            ch.rec(f"{PRINT_FILE_NAME}'s sha256 equals the one in {TOOLS_FILE}", pdf_sha == pdf_listed_sha,
                   f"{pdf_sha[:16]} against {(pdf_listed_sha or '')[:16]}")
            boxes = self._pdf_page_boxes(pdf_path)
            pages = boxes["pages"]
            by_box = Counter(page_box for _obj, page_box in pages)
            ch.rec(f"{PRINT_FILE_NAME}: every page object carries a /MediaBox of its own",
                   bool(pages) and None not in by_box, f"{len(pages)} page objects, {by_box.get(None, 0)} without")
            ch.rec(f"{PRINT_FILE_NAME}: the page objects number the page tree's /Count and /Kids",
                   len(pages) == boxes["count"] == boxes["kids"],
                   f"{len(pages)} page objects, /Count {boxes['count']}, /Kids {boxes['kids']}")
            ch.rec(f"{PRINT_FILE_NAME}: no /MediaBox outside the page objects",
                   boxes["mediabox_anywhere"] == len(pages) - by_box.get(None, 0),
                   f"{boxes['mediabox_anywhere']} in the file")
            ch.rec(f"{PRINT_FILE_NAME}: all pages carry one and the same /MediaBox", len(by_box) == 1,
                   f"{len(by_box)} distinct")
            ch.rec(f"{PRINT_FILE_NAME}: no compressed object stream (/Type /ObjStm), so the key counts read every object",
                   boxes["object_streams"] == 0, f"{boxes['object_streams']} object streams")
            prow = [["[" + " ".join(f"{v:g}" for v in page_box) + "]" if page_box else NOT_IN_FILE, n, len(pages)]
                    for page_box, n in by_box.most_common()]
            krow = [[f"/{key}", n] for key, n in boxes["keys"].items()]
            md += [f"T10b The print file's page boxes ({pdf_name}, sha256 {pdf_sha[:16]}, "
                   f"{boxes['bytes']:,} B; page tree /Count {boxes['count']})", "",
                   md_table(["/MediaBox (pt)", "page objects carrying it", "page objects"], prow), "",
                   f"The print-scaling keys of the PDF (occurrences of the name in the file's bytes; "
                   f"compressed object streams: {boxes['object_streams']})", "",
                   md_table(["key", "occurrences in the file"], krow), ""]
            js["pdf"] = {"name": pdf_name, "present": True, "sha256": pdf_sha, "listed_sha256": pdf_listed_sha,
                         "bytes": boxes["bytes"], "count": boxes["count"], "kids": boxes["kids"],
                         "mediabox_anywhere": boxes["mediabox_anywhere"],
                         "key_occurrences": boxes["keys"], "object_streams": boxes["object_streams"],
                         "pages": [{"object": obj, "mediabox_pt": page_box} for obj, page_box in pages]}

        # (c) computed from (a) and (b): the page against the media, and the fit
        media_known = None not in media_mm.values() and None not in margin_mm.values()
        fits: list[dict[str, Any]] = []
        if boxes is not None and media_known:
            printable_mm = {"x": media_mm["x"] - margin_mm["left"] - margin_mm["right"],
                            "y": media_mm["y"] - margin_mm["top"] - margin_mm["bottom"]}
            crow: list[list[Any]] = []
            for page_box in sorted({b for _obj, b in boxes["pages"] if b is not None}):
                page_mm = {"x": (page_box[2] - page_box[0]) / PT_PER_INCH * MM_PER_INCH,
                           "y": (page_box[3] - page_box[1]) / PT_PER_INCH * MM_PER_INCH}
                diff_mm = {axis: page_mm[axis] - media_mm[axis] for axis in ("x", "y")}
                scale = {axis: printable_mm[axis] / page_mm[axis] for axis in ("x", "y")}
                smaller = min(("x", "y"), key=lambda axis: scale[axis])
                label = "[" + " ".join(f"{v:g}" for v in page_box) + "]"
                crow += [
                    [label, "page width x height (mm)", f"{page_mm['x']:.4f} x {page_mm['y']:.4f}"],
                    [label, "media width x height (mm), IPP", f"{media_mm['x']:.4f} x {media_mm['y']:.4f}"],
                    [label, "page height minus media height", f"{diff_mm['y']:+.4f} mm = {mm_to_dots(diff_mm['y']):+.3f} "
                     f"dots at {ENGINE_DOTS_PER_INCH:.0f} dpi ({'taller' if diff_mm['y'] > 0 else 'shorter' if diff_mm['y'] < 0 else 'equal'})"],
                    [label, "page width minus media width", f"{diff_mm['x']:+.4f} mm = {mm_to_dots(diff_mm['x']):+.3f} "
                     f"dots at {ENGINE_DOTS_PER_INCH:.0f} dpi ({'wider' if diff_mm['x'] > 0 else 'narrower' if diff_mm['x'] < 0 else 'equal'})"],
                    [label, "printable area width x height (mm): media less the four margins",
                     f"{printable_mm['x']:.4f} x {printable_mm['y']:.4f}"],
                    [label, "fit scale by width: printable width / page width", f"{scale['x']:.6f}"],
                    [label, "fit scale by height: printable height / page height", f"{scale['y']:.6f}"],
                    [label, "the smaller of the two (fit keeps the aspect ratio)",
                     f"{scale[smaller]:.6f}, by {'width' if smaller == 'x' else 'height'}"],
                    [label, "one dropped dot line in, at that scale: 1 / (1 - scale)", f"{one_in(scale[smaller]):.2f}"],
                ]
                fits.append({"mediabox_pt": page_box, "page_mm": page_mm, "page_minus_media_mm": diff_mm,
                             "page_minus_media_dots_600": {a: mm_to_dots(v) for a, v in diff_mm.items()},
                             "printable_mm": printable_mm, "fit_scale": scale, "fit_scale_min": scale[smaller],
                             "fit_axis": smaller, "one_dropped_line_in": one_in(scale[smaller])})
            md += ["T10c Computed from T10a and T10b: the page against the media, and the fit (the fit method of "
                   "PWG 5100.13-2023 sections 6.2.5 and 6.5.29)", "",
                   md_table(["/MediaBox (pt)", "quantity", "value"], crow), ""]
        else:
            md += [f"T10c The fit: {NOT_IN_FILE} (needs the page box of T10b and the media and margins of T10a)", ""]
        js["fit"] = fits

        # (d) beside it, the lab's measured scale
        channels_path = self.root / LAB_DIR / CHANNELS_RESULTS
        channels = read_json(channels_path)
        mrow: list[list[Any]] = []
        measured: list[dict[str, Any]] = []
        page_mm_one = fits[0]["page_mm"] if len(fits) == 1 else None
        printable_one = fits[0]["printable_mm"] if len(fits) == 1 else None
        for key in CHANNEL_PAGES:
            entry = channels["pages"].get(key)
            if entry is None:
                mrow.append([key] + [NOT_IN_FILE] * 9)
                continue
            n_file = int(key[1:])
            ch.rec(f"channels results.json {key} is the 2400 dpi scan of file p{n_file} on ground-truth page {n_file - 1}",
                   PurePosixPath(entry["file"]).name == f"stage5-cmy8-2400-p{n_file}.tiff" and entry["page"] == n_file - 1,
                   f"{entry['file']}, page {entry['page']}")
            f_y = entry["global_periodic_fit_y"]["f"]
            f_x = entry["global_periodic_fit_x"]["f"]
            row: list[Any] = [key, PurePosixPath(entry["file"]).name, f"{f_y:.6f}", f"{f_x:.6f}",
                              f"{one_in(f_y):.2f}", f"{one_in(f_x):.2f}"]
            item: dict[str, Any] = {"page": key, "file": entry["file"], "f_y": f_y, "f_x": f_x,
                                    "one_dropped_line_in_y": one_in(f_y), "one_dropped_line_in_x": one_in(f_x)}
            if page_mm_one and printable_one:
                height_mm = f_y * page_mm_one["y"]
                width_mm = f_x * page_mm_one["x"]
                row += [f"{height_mm:.4f}", f"{height_mm - printable_one['y']:+.4f}",
                        f"{width_mm:.4f}", f"{width_mm - printable_one['x']:+.4f}"]
                item.update({"printable_height_mm_from_f_y": height_mm,
                             "minus_reported_printable_height_mm": height_mm - printable_one["y"],
                             "printable_width_mm_from_f_x": width_mm,
                             "minus_reported_printable_width_mm": width_mm - printable_one["x"]})
            else:
                row += [NOT_IN_FILE] * 4
            mrow.append(row)
            measured.append(item)
        md += [f"T10d Beside it, the measured scale (lab/{CHANNELS_RESULTS}, pages.pN.global_periodic_fit_y and _x, f)",
               "", md_table(["page", "scan", "f y", "f x", "one dropped line in (y)", "one dropped line in (x)",
                             "printable height for f y (mm): f y times page height",
                             "minus the printable height IPP reports (mm)",
                             "printable width for f x (mm): f x times page width",
                             "minus the printable width IPP reports (mm)"], mrow)]
        js["measured"] = measured
        body = "\n".join(md)
        body += ("\n\nThe page is the print file's /MediaBox in points at " + f"{PT_PER_INCH:g}" + " to the inch; the media, "
                 "its margins and the printable area are what the printer reports in media-col-default, in "
                 "hundredths of a millimetre.  The fit scale is computed here from those two files; the printer's "
                 "own choice on this job is not in any file.")
        self.js["T10"] = js
        self.section("T10 What the printer says about scaling, and the fit that follows",
                     f"{IPP_FILE}; the {PRINT_FILE_NAME} named in {TOOLS_FILE} (its sha256 checked); "
                     f"lab/{CHANNELS_RESULTS}", body)

    def facts_written_s(self, name: str | None) -> tuple[float | None, str]:
        """When the facts a step hands on were written, by the file that records it."""
        if name is None:
            return None, NOT_IN_FILE
        node = self.chain.nodes[name]
        if node.kind == "union":
            return node.end_s, "union-base.json file time"
        if node.kind == "merge":
            return mtime_s(node.folder / MERGE_MANIFEST), MERGE_MANIFEST + " file time"
        if (node.folder / FACTS_MANIFEST).exists():
            return mtime_s(node.folder / FACTS_MANIFEST), f"{name}/{FACTS_MANIFEST} file time"
        if node.kind == "receiver" and node.end_s is not None:
            return node.end_s, f"{name}/{node.end_how}"
        return None, NOT_IN_FILE

    # --- all
    def build(self) -> None:
        self.chain.discover()
        self.chain.read_all()
        self.derive()
        self.md = ["# e049 — the dropped dot lines: tables from the run records", "",
                   f"Generated by measure/e049_dropped_lines/tables.py from {self.root}.  Every number is read from "
                   "the files named under each table.", ""]
        self.t0_copies()
        self.t1_scans()
        self.t2_defect()
        self.t3_repair()
        self.t4_receivers()
        self.t5_passes()
        self.t6_chain()
        self.t7_end_state()
        self.t7b_fountain()
        self.t8_payload()
        self.t9_times()
        self.t10_scaling()
        rec = self.chain.reconciliations
        failed = [r for r in rec if not r["ok"]]
        body = md_table(["reconciliation", "ok", "detail"], [[r["name"], "ok" if r["ok"] else "FAILED", r["detail"]] for r in rec])
        self.section(f"Reconciliations ({len(rec) - len(failed)} of {len(rec)} hold)", "the tables above", body)
        self.js["reconciliations"] = rec
        self.js["values"] = self.values


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs", type=Path, required=True, help="the e049 lab space (holds runs/, lab/, the sha lists)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--check", action="store_true", help="exit 1 when any reconciliation fails")
    args = ap.parse_args()
    t0 = time.perf_counter()
    tables = Tables(args.runs)
    tables.build()
    args.out.mkdir(parents=True, exist_ok=True)
    text = "\n".join(tables.md) + "\n"
    (args.out / "tables.md").write_text(text)
    wall_s = time.perf_counter() - t0
    tables.js["instrument"] = {"wall_s": round(wall_s, 1),
                               "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (args.out / "tables.json").write_text(json.dumps(tables.js, indent=1, default=str))
    print(text)
    failed = [r for r in tables.chain.reconciliations if not r["ok"]]
    print(f"wrote {args.out / 'tables.md'} and tables.json; {len(failed)} reconciliation(s) failed; "
          f"wall {wall_s:.1f} s", file=sys.stderr)
    return 1 if (args.check and failed) else 0


if __name__ == "__main__":
    raise SystemExit(main())
