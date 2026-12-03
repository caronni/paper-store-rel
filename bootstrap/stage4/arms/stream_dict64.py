"""stream_dict64.py -- arm 'dict64': pack_d's stream with its 64 most valuable
identifiers (whole identifiers, regex [A-Za-z_][A-Za-z0-9_]{2,}, value =
count * (len - 1)) replaced by the bytes 0x80 + k, every byte >= 0x7F escaped
as 0x7F + byte, the word list at the head: b'\\n'.join(words) + b'\\0' + body.
tmpl_dict.py's inv() undoes it exactly."""
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402

N = 64
IDENT = re.compile(rb'(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]{2,}')


def transform(data, n=N):
    cnt = Counter(IDENT.findall(data))
    words = [w for w, _ in sorted(cnt.items(), key=lambda t: (-t[1] * (len(t[0]) - 1), t[0]))[:n]]
    code = {w: bytes([128 + k]) for k, w in enumerate(words)}
    esc = re.sub(rb'[\x7f-\xff]', lambda m: b'\x7f' + m[0], data)
    body = IDENT.sub(lambda m: code.get(m[0], m[0]), esc)
    return b'\n'.join(words) + b'\0' + body


def stream(tree, paths):
    return transform(pack_d.stream(tree, paths))
