"""pgm_survey.py -- headers only (first 128 bytes) of every *.pgm under
bootstrap/build: magic, comment present, its position (before the width,
between width/height/maxval, after maxval), its text, the header length,
maxval, and whether size == header + W*H*bpp.  Read-only on the tree; writes
build/stage3-revamp/shape/pgm/survey.json.
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/pgm_survey.py"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BUILD = ROOT / "bootstrap" / "build"
OUT = BUILD / "stage3-revamp" / "shape" / "pgm"
OUT.mkdir(parents=True, exist_ok=True)
WS = b" \t\r\n"
POS = ["before dims", "between width and height", "between height and maxval"]


def parse(h):
    """Tokenise the header the netpbm way: fields and comments in order."""
    at, fields, comments = 2, [], []
    while len(fields) < 3 and at < len(h):
        while at < len(h) and h[at] in WS:
            at += 1
        if at < len(h) and h[at] == 35:
            e = at
            while e < len(h) and h[e] not in b"\r\n":
                e += 1
            comments.append((len(fields), h[at:e].decode("latin1")))
            at = e
            continue
        s = at
        while at < len(h) and h[at] not in WS:
            at += 1
        fields.append(h[s:at])
    after = h[at + 1:at + 2] == b"#"
    return fields, comments, at + 1, after


rows = []
for p in sorted(BUILD.rglob("*.pgm")):
    with open(p, "rb") as f:
        h = f.read(128)
    size = os.path.getsize(p)
    fields, comments, hdr, after = parse(h)
    try:
        w, ht, mv = (int(x) for x in fields)
    except ValueError:
        w = ht = mv = None
    bpp = 2 if (mv or 0) > 255 else 1
    tok = h[:64].split()[1:3]
    rows.append(dict(
        path=str(p.relative_to(ROOT)), magic=h[:2].decode("latin1"), size=size,
        width=w, height=ht, maxval=mv, header_bytes=hdr,
        exact=(w is not None and size == hdr + w * ht * bpp),
        comments=[dict(position=POS[i], text=t) for i, t in comments],
        hash_right_after_maxval=after,
        cb_tokens=[t.decode("latin1") for t in tok],
        header=h[:hdr].decode("latin1")))
by = {}
for r in rows:
    key = "/".join(Path(r["path"]).parts[2:4])
    b = by.setdefault(key, dict(files=0, with_comment=0, positions={},
                                writers={}, headers={}))
    b["files"] += 1
    if r["comments"]:
        b["with_comment"] += 1
        for c in r["comments"]:
            t = re.sub(r"\d+", "N", c["text"])[:80]
            b["writers"][t] = b["writers"].get(t, 0) + 1
            b["positions"][c["position"]] = b["positions"].get(c["position"], 0) + 1
    shape = re.sub(rb"\d+", b"N", r["header"].encode("latin1")).decode("latin1")
    b["headers"][shape] = b["headers"].get(shape, 0) + 1
summ = dict(files=len(rows), with_comment=sum(bool(r["comments"]) for r in rows),
            hash_after_maxval=sum(r["hash_right_after_maxval"] for r in rows),
            not_exact=[r["path"] for r in rows if not r["exact"]],
            maxvals=sorted({r["maxval"] for r in rows if r["maxval"]}),
            magics=sorted({r["magic"] for r in rows}),
            by_folder=by)
json.dump(dict(summary=summ, rows=rows), open(OUT / "survey.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
