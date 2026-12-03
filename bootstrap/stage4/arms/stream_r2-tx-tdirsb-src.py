"""stream_r2-tx-tdirsb-src.py -- the round-2 packer-side winners composed:
the file order of stream_r2-order-src.py (every .py under src/ by path first,
then the rest of the .py by path, then the .json and the rest as pack_d orders
them) in the stream format of stream_r2-tdirs-b.py (the table by folder,
names only, a NUL after every file's bytes).  tmpl_r2-tdirs-b.py's unpack()
reads it (the template is that of tdirs-b, unchanged)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), os.path.join(HERE, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stream(tree, paths):
    return load('stream_r2-tdirs-b').stream(tree, load('stream_r2-order-src').order(paths))
