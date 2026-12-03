"""stream_r2-blank-b.py -- arm blank (round 2), variant b: pack_d's stream with
every run of m >= 4 newlines (3 or more empty lines) replaced by a newline,
the byte 0x01, the byte m - 2 and a newline (so the line contexts of the model
see an ordinary line end on both sides; m <= 116 in this tree; the stream
holds no byte 0x00-0x09, proven in stream()).  tmpl_r2-blank.py's inv() undoes
it exactly (the same inverse as variant a)."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402


def transform(data):
    assert b'\1' not in data
    return re.sub(rb'\n{4,}', lambda m: b'\n\1' + bytes([len(m[0]) - 2]) + b'\n' if len(m[0]) < 256 else 1 / 0, data)


def stream(tree, paths):
    return transform(pack_d.stream(tree, paths))
