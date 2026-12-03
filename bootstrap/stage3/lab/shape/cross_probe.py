"""cross_probe.py -- baseline of the cross-cutting reader's harness: the ideal
bytes of the snapshot c.py and its behavioural fingerprint (cross_lib)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
t = time.time()
import cross_lib as X  # noqa: E402

print("load %.1f s" % (time.time() - t))
print("ideal %.1f B" % X.ib(X.C))
fp, dt = X.fingerprint(X.C)
print("fingerprint %.1f s" % dt)
print(json.dumps(fp, indent=1))
(X.OUT / "cross_base_fp.json").write_text(json.dumps(fp, indent=1))
ns = X.run(X.C)
Sc = ns["Ae"](str(X.SYN))
Sc.r(3.1)
lat = (260.0, 260.0, 3.0 * 0.99939, 3.0 * 0.0349, -3.0 * 0.0349, 3.0 * 0.99939)
print("n", Sc.n(lat, 0, 0, 8, 1))
Sc.y = 3.0
print("U", Sc.U(260.0, 260.0, 3.0))
Sc.P, Sc.X, Sc.J = 0, (2, 3), (-32.0, -31.0)
w = ns["u"](777)
print("j", Sc.j(lat, (2, 3), (0.25, -0.5), w), "x", Sc.x(lat, (2, 3), (0.0, 0.0), w))
print("u", Sc.u(lat, (2, 3), (0.0, 0.0), w)[:6])
print("e", Sc.e(lat, -96, -96))
