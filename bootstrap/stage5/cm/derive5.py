"""derive5.py -- derive the encoder of stage 5's decoder mechanically from its text.

bootstrap/r3/arch/derive.py's make_encoder for the stage-5 mould (dec_e.py):
  def unz(z, L, cfg):
      n, s = int.from_bytes(z[:4]), z[4:] + bytes(8)              # HEAD
      ... b = bytearray(8) + L + bytearray(n) ...                  # BUF
            # CODER ... # /CODER   (the decoder's coder; it defines y)
      return bytes(b[8 + len(L):])                                 # RET
The encoder replaces HEAD, BUF and RET, swaps the CODER block for the
encoder's (y read from the data, bytes appended to out) and flushes the
shortest tail that lands inside [x1, x2] (the decoder pads zeros), as
derive.py does. The primer L and cfg are arguments on both sides.
"""

import re

HEAD = "def unz(z, L, cfg):\n    n, s = int.from_bytes(z[:4]), z[4:] + bytes(8)"
HEAD_ENC = "def unz(data, L, cfg):\n    out, n, s = bytearray(), len(data), b''"
BUF = ("b = bytearray(8) + L + bytearray(n)", "b = bytearray(8) + L + bytearray(data)")
RET = ("return bytes(b[8 + len(L):])", "return out, x1, x2")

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


def block(text):
    """The decoder's block: the text between the markers."""
    return text.split("# BEGIN DECODER", 1)[1].split("# END DECODER", 1)[0]


def decoder(dec_path):
    """The decoder's own unz(z, L, cfg), compiled from its block alone."""
    ns = {}
    exec(compile(block(open(dec_path).read()), dec_path + ":dec", "exec"), ns)
    return ns["unz"]


def make_encoder(dec_path, coder=ENC_CODER):
    body = block(open(dec_path).read())
    m = re.search(r"\n( *)# CODER\n.*?\n *# /CODER\n", body, re.S)
    assert m, '%s: no # CODER seams' % dec_path
    ind = m.group(1)
    body = body[:m.start()] + "\n" + "".join(ind + l + "\n" for l in coder.splitlines()) + body[m.end():]
    body = _sub(body, HEAD, HEAD_ENC)
    body = _sub(body, *BUF)
    body = _sub(body, *RET)
    ns = {}
    exec(compile(body, dec_path + ":enc", "exec"), ns)
    raw = ns["unz"]

    def enc(data, L=b'', cfg=0):
        out, x1, x2 = raw(data, L, cfg)
        for nb in range(0, 5):
            sh = 32 - 8 * nb
            v = (x1 + (1 << sh) - 1) >> sh << sh if nb < 4 else x1
            if v <= x2:
                tail = v.to_bytes(4, "big")[:nb]
                break
        if not out:                       # nothing coded (empty data): x1 = x2 = 0, no shifts
            return len(data).to_bytes(4, "big")
        assert out[:4] == b"\0\0\0\0"
        res = bytes(out[4:]) + tail
        for _ in range(4):
            if not res.endswith(b"\0"):
                break
            res = res[:-1]
        return len(data).to_bytes(4, "big") + res
    return enc
