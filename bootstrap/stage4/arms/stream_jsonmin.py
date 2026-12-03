"""stream_jsonmin.py -- arm 'jsonmin': pack_d's stream with each .json file's
bytes replaced by json.dumps(obj, separators=(',', ':')).encode().  The six
ldpc_data tables equal json.dumps(json.loads(t), indent=1) + '\\n' byte for
byte; tmpl_jsonmin.py's unpack() re-serialises them so."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402


def mini(b):
    return json.dumps(json.loads(b.decode('utf-8')), separators=(',', ':')).encode()


def full(b):
    return (json.dumps(json.loads(b.decode('utf-8')), indent=1) + '\n').encode()


def stream(tree, paths):
    datas = []
    for p in paths:
        b = open(os.path.join(tree, p), 'rb').read()
        if p.endswith('.json'):
            m = mini(b)
            assert full(m) == b, p
            b = m
        datas.append(b)
    table = ''.join('%s\n%d\n' % (p, len(d)) for p, d in zip(paths, datas)) + '\n'
    return table.encode('utf-8') + b''.join(datas)
