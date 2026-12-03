"""evx.py -- ideal cm2 bits through cm2x.c (2026-11-03): the model of a.py's
d() and typed/cm2_enc.py with exact counts and weights, keys up to 64 bytes
(cm2h.c / ev.py hold 16), one handle per text reused for any number of order
tuples.  The shared library is built into bootstrap/build/typed/ on first use.
Moved from stage3/lab/ to typed/ on 2026-11-03, the compressor's folder.

  t = Text(data, primer=b'', kmax=None)   # kmax: the longest order to be asked (default max 64)
  t.bits(orders)          # the separable scorer (fast; the search's; product-of-ratios log, ~1e-15 rel.)
  t.bits_exactsum(orders) # the separable scorer with cm2h.c's per-bit log2 sum (bit-identical to it)
  t.bits_direct(orders)   # the model as written (the reference)
  bits(data, primer, orders)   # one-shot

No checkpoint/try API (ev.py's prefix/trybits): a handle is a text, and a
different text is a new handle.  Texts must hold no zero byte and be shorter
than 32,000 bytes with the primer; a tuple holds 1..42 distinct orders."""
import ctypes
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # bootstrap/
LIB = os.path.join(ROOT, 'build', 'typed', 'cm2x.so')


def _load():
    src = os.path.join(HERE, 'cm2x.c')
    if not os.path.exists(LIB) or os.path.getmtime(LIB) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(LIB), exist_ok=True)
        tmp = f'{LIB}.{os.getpid()}'
        subprocess.run(['cc', '-O3', '-shared', '-fPIC', '-o', tmp, src, '-lm'], check=True)
        os.replace(tmp, LIB)
    h = ctypes.CDLL(LIB)
    h.cmx_new.restype = ctypes.c_void_p
    h.cmx_new.argtypes = [ctypes.c_char_p, ctypes.c_long, ctypes.c_char_p, ctypes.c_long, ctypes.c_int]
    h.cmx_free.argtypes = [ctypes.c_void_p]
    for f in (h.cmx_bits, h.cmx_bits_direct, h.cmx_bits_exactsum):
        f.restype = ctypes.c_double
        f.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.c_int]
    h.cmx_cached.restype = ctypes.c_long
    h.cmx_cached.argtypes = [ctypes.c_void_p]
    return h


_h = _load()
KMAX = _h.cmx_kmax()
NOMAX = 42


class Text:
    def __init__(s, data, primer=b'', kmax=None):
        data = data.encode() if isinstance(data, str) else bytes(data)
        primer = primer.encode() if isinstance(primer, str) else bytes(primer or b'')
        s.kmax = KMAX if kmax is None else kmax
        assert 0 <= s.kmax <= KMAX, s.kmax
        assert 0 not in data and 0 not in primer, 'cm2x: the texts must hold no zero byte'
        assert len(data) + len(primer) < 32000 and data
        s.h = _h.cmx_new(primer, len(primer), data, len(data), s.kmax)
        assert s.h
        s.nd, s.np = len(data), len(primer)

    def _o(s, orders):
        orders = tuple(int(o) for o in orders)
        assert 1 <= len(orders) <= NOMAX and len(set(orders)) == len(orders), orders
        assert all(0 <= o <= s.kmax for o in orders), (orders, s.kmax)
        return (ctypes.c_int * len(orders))(*orders), len(orders)

    def bits(s, orders):
        r = _h.cmx_bits(s.h, *s._o(orders))
        assert r >= 0
        return r

    def bits_exactsum(s, orders):
        r = _h.cmx_bits_exactsum(s.h, *s._o(orders))
        assert r >= 0
        return r

    def bits_direct(s, orders):
        r = _h.cmx_bits_direct(s.h, *s._o(orders))
        assert r >= 0
        return r

    def cached(s):
        return _h.cmx_cached(s.h)

    def __del__(s):
        if getattr(s, 'h', None):
            _h.cmx_free(s.h)
            s.h = None


def bits(data, primer, orders):
    return Text(data, primer, max(orders)).bits(orders)
