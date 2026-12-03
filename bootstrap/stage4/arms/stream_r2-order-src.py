"""stream_r2-order-src.py -- arm file order (round 2), variant src: pack_d's
stream format (table, then the bytes, unpack() unchanged) with the .py files
in another order: every .py under src/ (the receiver) by path first, then the
rest of the .py by path (analyzer/, then stage-4-driver.py), then the .json
and the rest as pack_d orders them."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402


def order(paths):
    py = [p for p in paths if p.endswith('.py')]
    return sorted(py, key=lambda p: (not p.startswith('src/'), p)) + paths[len(py):]


def stream(tree, paths):
    return pack_d.stream(tree, order(paths))
