"""stream_r2-ldpc-omit.py -- arm 'r2-ldpc' (a): pack_d's stream without the six
LDPC tables src/holo/receiver/lib/ldpc_data/r*.json (their table rows and
their bytes dropped).  A screen of it against union-1 prices the tables
inside d.ata; with tmpl_r2-ldpc-regen.py it is the regeneration transform."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402

LDPC = 'src/holo/receiver/lib/ldpc_data/'


def stream(tree, paths):
    return pack_d.stream(tree, [p for p in paths if not p.startswith(LDPC)])
