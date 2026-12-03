"""stream_r2-kiss.py -- arm 'r2-kiss' (2026-11-02, the owner's rulings on the
shape of d.py): the stream is stream_r2-ldpc-omit's, the six LDPC tables left
out.  The template tmpl_r2-kiss.py has no header and no docstrings, opens
d.ata by its bare name, takes the folder from argv or a prompt, regenerates
the tables with the six seed keys as literals (no hashlib), writes them with
the eight keys the receiver's loader reads as str() of int lists (no json),
and checks ONE CRC-32 over the decoded stream followed by the six emitted
files in rung order.
For run.py's measure: ref_tree() is a fresh copy of the tree whose six tables
are the release's values written in that eight-key form, an independent
reference (the release's numbers through a trivial formatter), under
build/stage4/arms/kiss/tree, built once and reused while its six tables still
match (so parallel measures do not race on it); crc_bytes() is those six files' bytes in rung
order, appended to the stream under d.ata's CRC-32.
Since 2026-11-02 the tree itself is in the finder's form (make_d_ata.py writes the tables through pack_d.eight) and
run.py no longer calls ref_tree/crc_bytes; this module stays as the record of rows 76-110."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pack_d  # noqa: E402

LDPC = 'src/holo/receiver/lib/ldpc_data/'
RIDS = ('r0547', 'r0550', 'r0625', 'r0700', 'r0775', 'r0850')
FORM = ('{"n_bits": 4096, "z": 64, "k_bits": %d, "pi": %s, "heavy_rows": %s, "heavy_shifts": %s, '
        '"light_rows": %s, "light_shifts": %s}\n')


def eight(tree, rid):
    j = json.load(open(os.path.join(tree, LDPC, rid + '.json')))
    assert j['n_bits'] == 4096 and j['z'] == 64, rid
    return (FORM % (j['k_bits'], j['pi'], j['heavy_rows'], j['heavy_shifts'], j['light_rows'], j['light_shifts'])).encode()


def stream(tree, paths):
    return pack_d.stream(tree, [p for p in paths if not p.startswith(LDPC)])


def crc_bytes(tree, paths):
    return b''.join(eight(tree, rid) for rid in RIDS)


def ref_tree(tree, paths):
    out = os.path.join(os.path.dirname(tree), 'arms', 'kiss', 'tree')
    if os.path.isdir(out):
        if all(open(os.path.join(out, LDPC, rid + '.json'), 'rb').read() == eight(tree, rid) for rid in RIDS):
            return out
        shutil.rmtree(out)
    shutil.copytree(tree, out)
    for rid in RIDS:
        with open(os.path.join(out, LDPC, rid + '.json'), 'wb') as f:
            f.write(eight(tree, rid))
    return out
