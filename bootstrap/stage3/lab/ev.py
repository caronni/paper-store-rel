"""ev.py (stage3 copy of r2reader/changeset/rw/ev.py, itself a copy of compressor-exploration/encoder-side/ev.py, handle API
only) -- ideal cm2 bits of a text under a.py's d() model, C mirror (cm2h.c).
The shared library is built into bootstrap/build/stage3/lab/ on first use.

Since 2026-11-08 (card 15 of PIPELINE-REVIEW-2026-11-08.md) this is the one
ev.py of the search module set (ev, names2, search2, cm2h.c, here in
stage3/lab/); r2reader/changeset/rw/ev.py is a shim that imports this module
under its own name.  There is no default order tuple: Handle(maxbytes,
orders) and bits(data, primer, orders) take the tuple from every caller (the
two copies' defaults were (0,1,2,3,4,6) here and (0,1,2,3,4,6,8) in rw/, and
the callers set them by patching Handle's defaults)."""
import ctypes
import os
import subprocess
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))   # bootstrap/
LIB = os.path.join(ROOT, 'build', 'stage3', 'lab', 'cm2h.so')


def _load():
    src = os.path.join(HERE, 'cm2h.c')
    if not os.path.exists(LIB) or os.path.getmtime(LIB) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(LIB), exist_ok=True)
        tmp = f'{LIB}.{os.getpid()}.tmp'   # built aside and renamed: parallel importers never load a partial file
        subprocess.run(['cc', '-O2', '-shared', '-fPIC', '-o', tmp, src, '-lm'], check=True)
        os.replace(tmp, LIB)
    h = ctypes.CDLL(LIB)
    h.cm2_new.restype = ctypes.c_void_p
    h.cm2_new.argtypes = [ctypes.c_long, ctypes.POINTER(ctypes.c_int), ctypes.c_int]
    h.cm2_free.argtypes = [ctypes.c_void_p]
    h.cm2_free.restype = None
    h.cm2_bits.restype = ctypes.c_double
    h.cm2_bits.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_char_p, ctypes.c_long]
    h.cm2_prefix.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long]
    h.cm2_try.restype = ctypes.c_double
    h.cm2_try.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long]
    return h


_h = _load()


class Handle:
    def __init__(s, maxbytes, orders):
        orders = tuple(orders)
        if not isinstance(maxbytes, int) or maxbytes <= 0:
            raise ValueError('cm2h maxbytes must be a positive integer')
        if ctypes.c_long(maxbytes).value != maxbytes:
            raise ValueError('cm2h maxbytes does not fit a C long')
        if not 1 <= len(orders) <= 42 or any(not isinstance(o, int) or not 0 <= o <= 64 for o in orders):
            raise ValueError('cm2h needs 1..42 orders, each an integer in 0..64')
        o = (ctypes.c_int * len(orders))(*orders)
        s.h = _h.cm2_new(maxbytes, o, len(orders))
        s._free = _h.cm2_free
        if not s.h:
            raise ValueError('cm2h size/count/weight bound exceeded or allocation failed')
        s.max = maxbytes
        s.orders = orders

    def __del__(s):
        h = getattr(s, 'h', None)
        if h:
            s._free(h)
            s.h = None

    def bits(s, data, primer):
        if isinstance(data, str):
            data = data.encode()
        if isinstance(primer, str):
            primer = primer.encode()
        assert len(data) + len(primer) <= s.max
        return _h.cm2_bits(s.h, primer, len(primer), data, len(data))

    def prefix(s, p):
        if isinstance(p, str):
            p = p.encode()
        assert len(p) <= s.max
        _h.cm2_prefix(s.h, p, len(p))

    def trybits(s, d):
        if isinstance(d, str):
            d = d.encode()
        return _h.cm2_try(s.h, d, len(d))


_tl = threading.local()


def bits(data, primer, orders, maxbytes=12000):
    """the ideal bits of DATA after PRIMER at ORDERS; one handle per thread, size and tuple."""
    hs = getattr(_tl, 'hs', None)
    if hs is None:
        hs = _tl.hs = {}
    key = (maxbytes, tuple(orders))
    h = hs.get(key)
    if h is None:
        h = hs[key] = Handle(maxbytes, key[1])
    return h.bits(data, primer)
