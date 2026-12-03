"""Samples for the strong2 context lab, built from this repository's own tracked
files at a commit (default HEAD), so the lab is reproducible from the tree alone.

  py1M / md1M / json1M  ustar of the commit's members of one extension, path
                        order, each member capped at 128 KiB, the tar truncated
                        to 1 MiB (the rule of the 2026-10-30 type samples)
  py4M                  the same for .py, truncated to 4 MiB (the winners' check)
  T1_1MB                the first MiB of the record's T1 tar at 2115a595 as
                        r3/arch/trees.py builds it (16 members, all .md); NOT
                        byte-identical to archive-14-pages' T1_1MB.tar (sha
                        13a01975, ../README.md:97, head -c of that lab's T1.tar),
                        so that lab's 255,569 / 239,944 B are not this sample's

Writes bootstrap/build/compressor-exploration/strong2-contexts/samples/NAME.tar
and samples.json (commit, sizes, sha256).
  env/bin/python bootstrap/compressor-exploration/strong2-contexts/samples.py [COMMIT]
"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "bootstrap" / "r3" / "arch"))
import trees  # noqa: E402

OUT = ROOT / "bootstrap" / "build" / "compressor-exploration" / "strong2-contexts" / "samples"
MiB = 1 << 20
CAP = 128 * 1024
T1_COMMIT = "2115a595"


def typed_tar(ext, commit, limit):
    files = [f for f in trees.tracked(commit) if f.endswith("." + ext)]
    buf = io.BytesIO()
    n = 0
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as t:
        for f in files:
            data = trees.read(f, commit)[:CAP]
            ti = tarfile.TarInfo(f)
            ti.size, ti.mtime, ti.mode = len(data), 0, 0o644
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = ""
            t.addfile(ti, io.BytesIO(data))
            n += 1
            if buf.tell() >= limit:
                break
    return buf.getvalue()[:limit], n


def main():
    commit = sys.argv[1] if len(sys.argv) > 1 else subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, check=True).stdout.decode().strip()
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"commit": commit, "cap": CAP, "samples": {}}
    jobs = [("py1M", "py", MiB), ("md1M", "md", MiB), ("json1M", "json", MiB), ("py4M", "py", 4 * MiB)]
    for name, ext, limit in jobs:
        data, n = typed_tar(ext, commit, limit)
        (OUT / (name + ".tar")).write_bytes(data)
        meta["samples"][name] = {"bytes": len(data), "members": n, "sha256": hashlib.sha256(data).hexdigest()}
        print(name, len(data), "B from", n, "members", flush=True)
    t1 = trees.make_tar(trees.pick("T1", trees.tracked(T1_COMMIT)), T1_COMMIT)[:MiB]
    (OUT / "T1_1MB.tar").write_bytes(t1)
    meta["samples"]["T1_1MB"] = {"bytes": len(t1), "commit": T1_COMMIT, "sha256": hashlib.sha256(t1).hexdigest()}
    print("T1_1MB", len(t1), "B at", T1_COMMIT, flush=True)
    (OUT / "samples.json").write_text(json.dumps(meta, indent=1) + "\n")


if __name__ == "__main__":
    main()
