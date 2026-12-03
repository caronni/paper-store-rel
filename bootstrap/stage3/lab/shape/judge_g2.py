"""judge_g2.py -- the rulings (group 2) and the prefix reuse (group 3) stacked on
group 1 (judge/g1_pre.py, written by judge_stack.py, before its renames and
order), each step's cumulative ideal delta recorded; then the renames search
again and, with --order, the order search.  Exact bytes from cm2_enc.encode.
Writes build/stage3-revamp/shape/judge/g2.json and judge/g2_*.py, g3_*.py.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/judge_g2.py [--order]
"""
import json
import sys
import time
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from judge_lib import X, RV, RT, OUT, rt, rep  # noqa: E402
import judge_stack as JS  # noqa: E402

G1 = (OUT / "g1_pre.py").read_text()


def ldpc_from_seed(t):
    r = RT["regen_text"]("dec").replace("while c:", "while 1:").replace("4294967295", "2**32-1")
    return t[:t.index("Aa=0x")] + r + t[t.index("v=Ab()\n"):]


def bch_g_literal(t):
    ns = {"__name__": "x", "b": zlib.crc32, "d": None}
    exec(compile(t[:t.index("def u(C):")], "x", "exec"), ns)
    s, e = t.index("def AY():"), t.index("AZ=AY()\n") + len("AZ=AY()\n")
    return t[:s] + "AZ=%s\n" % hex(ns["AZ"]) + t[e:]


ENTER_OLD = ("\t\t\ttry:\n\t\t\t\tfor(D,r,X)in Q:\n\t\t\t\t\tif (E.M&AD(D)).bit_count()&1!=r:B.t+=1\n"
             "\t\t\t\t\telse:E.add(D,X)\n")
REFUSAL = ("it has the size of the volume but not its content, so it or one of the scans %s is from another volume "
           "of that size; its tiles are not used")


def conflict_gone(t):
    t = rep(t, "A.G=[];A.I=C", "A.I=C")
    t = rep(t, "\tdef V(A,B):A.N=dict(A.B),dict(A.C),A.I;A.G.append(B)\n", "")
    t = rep(t, "R,E,M=B.T,B.S,''\n\t\tif E is not C:E.V(F)\n", "R,E=B.T,B.S\n")
    t = rep(t, "E=B.S=Ai(g);E.V(F);Q,B.z", "E=B.S=Ai(g);Q,B.z")
    i = t.index(ENTER_OLD)
    j = t.index(";break\n", i) + len(";break\n")
    t = t[:i] + ("\t\t\tfor(D,r,X)in Q:\n\t\t\t\tif (E.M&AD(D)).bit_count()&1!=r:B.t+=1\n"
                 "\t\t\t\telse:E.add(D,X)\n") + t[j:]
    t = rep(t, "if B.t else'')+M", "if B.t else'')")
    return rep(t, "'volume not complete (scans %s): %s'%(', '.join(L.S.G),L.S.D())", "'volume not complete: %s'%L.S.D()")


def dropped_gone(t):
    t = rep(t, "A.z=[];A.t=0", "A.z=[]")
    t = rep(t, "if (E.M&AD(D)).bit_count()&1!=r:B.t+=1\n\t\t\t\telse:E.add(D,X)\n",
            "if (E.M&AD(D)).bit_count()&1==r:E.add(D,X)\n")
    return rep(t, "+(', %d tiles of another volume dropped'%B.t if B.t else'')", "")


def messages(t):
    """read_volume's msg_all, adapted to the stacked text (the refusal is inlined,
    or gone with the conflict machinery)."""
    R = RV["R"]
    reps = (R["msg_nothing_placed_merged"] + R["msg_meta_merged"] + R["msg_progress_short"] + R["msg_too_few"]
            + R["msg_state_short"] + R["msg_sha_short"] + R["msg_conflict_merged"] + R["msg_prompt_short"]
            + R["msg_next_short"] + R["msg_p5_short"])
    t = RV["apply"](t, reps)
    if REFUSAL in t:
        t = rep(t, REFUSAL, "another volume of this size? (scans %s)")
    for old in ("'volume not complete: %s'%L.S.D()", "'volume not complete (scans %s): %s'%(', '.join(L.S.G),L.S.D())"):
        if old in t:
            return rep(t, old, "L.S.D()")
    raise AssertionError("not-complete line")


def close_sha_only(t):
    return rep(t, "K=int.from_bytes(C[32:36]);Y=8*(36+K)\n\t\tif 36+K>A(C)or-(-Y//V)!=B or J&(1<<B*V-Y)-1 or "
                  "s(C[36:36+K])!=C[:32]:", "K=int.from_bytes(C[32:36])\n\t\tif s(C[36:36+K])!=C[:32]:")


def lfsr_nomemo(t):
    return rep(t, "j=[1]\ndef AD(J):\n\twhile A(j)<=J:B=j[-1];j.append(B<<1&2**24-1^27*(B>>23))\n\treturn j[J]\n",
               "def AD(J):\n\tB=1\n\tfor M in range(J):B=B<<1&2**24-1^27*(B>>23)\n\treturn B\n")


def max_pages_gone(t):
    return RV["apply"](t, RV["R"]["max_pages_gone"])


def pgm16_gone(t):
    return RV["apply"](t, RV["R"]["pgm16_gone"])


def except_all(t):
    return RV["apply"](t, RV["R"]["except_exception"])


def guard_drop(t):
    return rep(t, "if __name__=='__main__':Ak()", "Ak()")


G2 = [
    ("ldpc_from_seed", ldpc_from_seed),
    ("bch_g_literal", bch_g_literal),
    ("row_literals", rt("row_literals")),
    ("kdf_keys_literal", rt("kdf_keys_literal")),
    ("conflict_machinery_gone", conflict_gone),
    ("dropped_count_gone", dropped_gone),
    ("messages", messages),
    ("close_sha_only", close_sha_only),
    ("lfsr_nomemo", lfsr_nomemo),
    ("max_pages_gone", max_pages_gone),
    ("pgm16_gone", pgm16_gone),
    ("except_exception", except_all),
    ("guard_drop", guard_drop),
]


def cb_reader(t):
    i = t.index("\tdef __init__(C,c):\n\t\tt=b'")
    j = t.index("\tdef r(A,B):", i)
    t = t[:i] + "\tdef __init__(C,c):C.W,C.H,C.L=cb(c)\n" + t[j:]
    return rep(t, "t=A.O+F*A.W+G;", "t=F*A.W+G;")


def main():
    t0 = time.time()
    res = dict(g1_pre=dict(ideal_B=round(X.ib(G1), 2)))
    t, prev = G1, X.ib(G1)
    steps = []
    for cid, f in G2:
        t = f(t)
        compile(t, "c.py", "exec")
        v = X.ib(t)
        steps.append(dict(id=cid, delta_B=round(prev - v, 2), ideal_B=round(v, 2), chars=len(t)))
        print("%-26s %+8.2f -> %.2f" % (cid, prev - v, v), flush=True)
        prev = v
    res["g2_steps"] = steps
    (OUT / "g2_pre.py").write_text(t)
    res["g2_pre"] = dict(ideal_B=round(prev, 2), exact_B=X.exact(t), chars=len(t))
    print("g2_pre", res["g2_pre"], flush=True)
    t2, sv, rmap = JS.renames(t)
    (OUT / "g2_renamed.py").write_text(t2)
    res["g2_renamed"] = dict(saving_ideal_B=sv, map=rmap, ideal_B=round(X.ib(t2), 2), exact_B=X.exact(t2))
    print("g2_renamed", res["g2_renamed"]["exact_B"], flush=True)
    t3 = cb_reader(t)
    compile(t3, "c.py", "exec")
    res["g3_on_g2_pre"] = dict(delta_B=round(prev - X.ib(t3), 2))
    t3r = cb_reader(t2)
    (OUT / "g3_renamed.py").write_text(t3r)
    res["g3_renamed"] = dict(ideal_B=round(X.ib(t3r), 2), exact_B=X.exact(t3r))
    print("g3", res["g3_on_g2_pre"], res["g3_renamed"], flush=True)
    (OUT / "g2.json").write_text(json.dumps(res, indent=1))
    if "--order" in sys.argv:
        t4, sv, oinfo = JS.order(t3r)
        (OUT / "g3_ordered.py").write_text(t4)
        res["g3_ordered"] = dict(saving_ideal_B=sv, ideal_B=round(X.ib(t4), 2), exact_B=X.exact(t4), **oinfo)
        t5, sv5, oinfo5 = JS.order(t2)
        (OUT / "g2_ordered.py").write_text(t5)
        res["g2_ordered"] = dict(saving_ideal_B=sv5, ideal_B=round(X.ib(t5), 2), exact_B=X.exact(t5), **oinfo5)
        print("ordered", res["g3_ordered"]["exact_B"], res["g2_ordered"]["exact_B"], flush=True)
    res["wall_s"] = round(time.time() - t0, 1)
    (OUT / "g2.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
