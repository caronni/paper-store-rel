"""stream_r2-binrung-dv.py -- the owner's question of 2026-11-02: the six LDPC
rungs as pure binary files instead of JSON (a loader in the receiver's
ldpc.py would read them; this module only sizes the idea).  Per rung, in
place of r0547.json etc.: six header words (n_bits, z, k_bits, gap_min,
heavy_deg, restart) and three counts (heavy rows, light rows, len(pi)) as
uint16 LE, then heavy_rows and light_rows DELTA-coded (each sorted row as its first value then the gaps) as uint8, the shifts as uint8,
light_rows and light_shifts as uint8 (3 per row), then pi as uint16 LE.  The
comment string is dropped (provenance text; the loader does not read it).
No inverse: measured by `run.py screen --bytes 1831071 --stream` only."""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402

DELTA = True


def rung_bytes(j):
    out = bytearray(struct.pack('<9H', j['n_bits'], j['z'], j['k_bits'], j['gap_min'], j['heavy_deg'], j['restart'],
                                len(j['heavy_rows']), len(j['light_rows']), len(j['pi'])))
    for key in ('heavy_rows', 'light_rows'):
        for row in j[key]:
            prev = 0
            for x in row:
                out.append(x - prev if DELTA else x)
                prev = x
    for key in ('heavy_shifts', 'light_shifts'):
        for row in j[key]:
            out += bytes(row)
    out += struct.pack('<%dH' % len(j['pi']), *j['pi'])
    return bytes(out)


def stream(tree, paths):
    datas = []
    names = []
    for p in paths:
        d = open(os.path.join(tree, p), 'rb').read()
        if p.endswith('.json') and '/ldpc_data/' in p:
            d = rung_bytes(json.loads(d))
            p = p[:-5] + '.bin'
        names.append(p)
        datas.append(d)
    table = ''.join('%s\n%d\n' % (p, len(d)) for p, d in zip(names, datas)) + '\n'
    return table.encode('utf-8') + b''.join(datas)
