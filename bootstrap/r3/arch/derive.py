"""Derive the encoder of an arch-mould decoder mechanically from its text, so
encoder and decoder cannot drift (the 10-18 cmmix_ref_enc idea).

The mould (dec_cmmix.py, dec_strong.py, ...):
  def unz(z):
      n, s = int.from_bytes(z[:4], 'big'), z[4:] + bytes(8)     # HEAD
      ... b = bytearray(8 + n) ...                                # BUF
            # CODER ... # /CODER   (the decoder's coder; it defines y)
      return bytes(b[8:])                                         # RET
The encoder replaces HEAD, BUF and RET, swaps the CODER block for the
encoder's (y read from the data, bytes appended to out) and flushes the
shortest tail that lands inside [x1, x2] (the decoder pads zeros).
A text without the markers (stage 4's d.py, 2026-11-02: no comment lines)
is read by content: from `def unz(z):` to the RET line, the CODER block as
DEC_CODER below, HEAD with or without the 'big' (the default from 3.11).
A self-primed decoder (BUFS, RETS: the primer L, its own file's text) is read
too; the derived encoder runs with __file__ = the decoder's path, so it primes alike."""
import re

DEC_CODER = """\
while (x1 ^ x2) >> 24 == 0:
    x1, x2 = x1 << 8 & F, x2 << 8 & F | 255
    x, kk = x << 8 & F | s[kk], kk + 1
xm = x1 + (x2 - x1 >> 12) * p
x1, x2, y = (x1, xm, 1) if x <= xm else (xm + 1, x2, 0)
"""
HEADS = ("def unz(z):\n    n, s = int.from_bytes(z[:4], 'big'), z[4:] + bytes(8)",
         "def unz(z):\n    n, s = int.from_bytes(z[:4]), z[4:] + bytes(8)")
BUFS = (("b = bytearray(8 + n)", "b = bytearray(8) + bytearray(data)"),
        ("b = bytearray(8) + L + bytearray(n)", "b = bytearray(8) + L + bytearray(data)"))
RETS = (("return bytes(b[8:])", "return out, x1, x2"),
        ("return bytes(b[8 + len(L):])", "return out, x1, x2"))

ENC_CODER = """\
y = b[i] >> 7 - j & 1
while (x1 ^ x2) >> 24 == 0:
    out.append(x2 >> 24)
    x1, x2 = x1 << 8 & F, x2 << 8 & F | 255
xm = x1 + (x2 - x1 >> 12) * p
x1, x2 = (x1, xm) if y else (xm + 1, x2)
"""


def _sub(body, old, new):
    assert body.count(old) == 1, old
    return body.replace(old, new)


def body_of(text):
    """The decoder's text: between the markers when the file has them, else from def unz to the RET line."""
    if "# BEGIN DECODER" in text:
        return text.split("# BEGIN DECODER", 1)[1].split("# END DECODER", 1)[0]
    a = text.index("def unz(z):")
    b = min(text.index(r, a) + len(r) for r, _ in RETS if r in text[a:])
    return text[a:b] + "\n"


def make_encoder(dec_path, coder=ENC_CODER):
    text = open(dec_path).read()
    body = body_of(text)
    m = re.search(r"\n( *)# CODER\n.*?\n *# /CODER\n", body, re.S)
    if m:
        ind = m.group(1)
        body = body[:m.start()] + "\n" + "".join(ind + l + "\n" for l in coder.splitlines()) + body[m.end():]
    else:
        m2 = re.search(r"\n( *)while \(x1 \^ x2\) >> 24 == 0:\n", body)
        assert m2, '%s: no coder while-line and no # CODER seams' % dec_path
        ind = m2.group(1)
        body = _sub(body, "".join(ind + l + "\n" for l in DEC_CODER.splitlines()),
                    "".join(ind + l + "\n" for l in coder.splitlines()))
    head = next((h for h in HEADS if h in body), None)
    assert head, '%s: no HEAD of derive.HEADS' % dec_path
    body = _sub(body, head, "def unz(data):\n    out, n, s = bytearray(), len(data), b''")
    buf = next((f for f in BUFS if f[0] in body), None)
    assert buf, '%s: no BUF of derive.BUFS' % dec_path
    body = _sub(body, *buf)
    ret = next((f for f in RETS if f[0] in body), None)
    assert ret, '%s: no RET of derive.RETS' % dec_path
    body = _sub(body, *ret)
    ns = {'__file__': dec_path}
    exec(compile(body, dec_path + ":enc", "exec"), ns)
    raw = ns["unz"]

    def enc(data):
        out, x1, x2 = raw(data)
        for nb in range(0, 5):
            sh = 32 - 8 * nb
            v = (x1 + (1 << sh) - 1) >> sh << sh if nb < 4 else x1
            if v <= x2:
                tail = v.to_bytes(4, "big")[:nb]
                break
        assert out[:4] == b"\0\0\0\0"
        res = bytes(out[4:]) + tail
        for _ in range(4):
            if not res.endswith(b"\0"):
                break
            res = res[:-1]
        return len(data).to_bytes(4, "big") + res
    return enc
