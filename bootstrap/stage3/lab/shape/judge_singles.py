"""judge_singles.py -- every merged candidate's single saving, re-scored on the
SNAPSHOT c.py (make_c.Scorer under the whole b.py at (0,1,2,3,4,6)), with the
readers' own edit functions.  Writes build/stage3-revamp/shape/judge/singles.json.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/judge_singles.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from judge_lib import X, CR, RV, C0, OUT, rs, rt, rv, rep  # noqa: E402


def gf2_shared(t):
    return RV["apply"](t, RV["GF2"])


def coeffs_after_elim(t):
    s = rep(t, "\tdef A(B,r):A=(B.K+127)//128;E=int.from_bytes(b''.join(g(h,7,0,0,r,t)for t in range(A)),G);"
            "return int(bin(E|1<<128*A)[3:][::-1],2)&(1<<B.K)-1\n", "")
    return rep(s, "\t\tif Al(B.C,1<<K if K<B.K else B.A(K),L):",
               "\t\tW=(B.K+127)//128\n\t\tif Al(B.C,1<<K if K<B.K else int(bin(int.from_bytes(b''.join(g(h,7,0,0,K,t)"
               "for t in range(W)),G)|1<<128*W)[3:][::-1],2)&(1<<B.K)-1,L):")


def main_iter(t):
    return RV["apply"](t, RV["R"]["main_iter"])


def msg_all_plus(t):
    return RV["apply"](t, RV["R"]["msg_all"])


def pgm16_refused(t):
    return RV["apply"](t, RV["R"]["pgm16_gone_refused"])


def keystream_nomajor(t):
    return rt("keystream_no_major")(t)


def small_spellings(t):
    """bit_count, '01'[..] with one int in certify (read_tables' certify_01),
    'for A,B in', the 0x table literal, keystream's dead 'major', the hoists
    c=True and I=.0 inlined, ROT_T folded into ROT_M, gcd by the divisors of
    SLOTS (no factorisation written in)."""
    t = CR.bit_count(t)
    t = rt("certify_01")(t)
    t = CR.for_unparen(t)
    t = CR.hex_literal(t)
    t = rt("keystream_no_major")(t)
    t = CR.hoist_true(t)
    t = CR.hoist_zero(t)
    t = CR.rot_merge(t)
    return rep(rep(t, "def AU(C,n):\n\twhile n:C,n=n,C%n\n\treturn C\n", ""),
               "AU(B%R,R)==1", "all(B%A for A in range(2,R)if R%A<1)")


def scan_lattice(t):
    return rs("phase_args", "cos_complex", "frame_as_lat", "argmax_score", "fit_merge", "complex_lattice")(t)


SINGLES = {
    # group 1 candidates (merged ids)
    "scan_lattice_complex": scan_lattice,
    "scan_lattice_6tuple": rs("phase_args", "cos_complex", "cell_helper", "frame_as_lat", "box_in_at",
                              "argmax_score", "fit_merge"),
    "point_fn2 (cross, superseded)": CR.point_fn2,
    "inline_units (cross form)": CR.inline_units,
    "inline_units (read_scan find form)": lambda t: rs("inline_find")(CR.inline_coeffs(CR.inline_rollback(
        CR.inline_refusal(CR.inline_enter_metabit(t))))),
    "elim_fn": CR.elim_fn,
    "gf2_shared": gf2_shared,
    "aes_round_same_text": rt("aes_round_same_text"),
    "aes_round_shared": rt("aes_round_shared"),
    "big_default (cross spans)": CR.big_default,
    "default_byteorder (read_tables ast)": rt("default_byteorder"),
    "te_ror": CR.te_ror,
    "te_one_comprehension": rt("te_one_comprehension"),
    "pow2_masks_all": CR.pow2_masks_all,
    "lfsr_mul": CR.lfsr_mul,
    "lfsr_shift (V2)": rv("lfsr_shift"),
    "conflict_valueerror": CR.conflict_valueerror,
    "small_spellings": small_spellings,
    "small_idioms (cross bundle)": CR.small_idioms,
    "certify_01": rt("certify_01"),
    "keystream_no_major": keystream_nomajor,
    "hoist_true": CR.hoist_true,
    "hoist_zero": CR.hoist_zero,
    "rot_merge": CR.rot_merge,
    "gcd_by_divisors": rt("gcd_by_divisors"),
    "gcd_by_factors": rt("gcd_by_factors"),
    # group 2 (rulings)
    "ldpc_from_seed": rt("ldpc_from_seed"),
    "ldpc_from_seed_hex": rt("ldpc_from_seed_hex"),
    "table_binary_literal": rt("table_binary_literal"),
    "scramble_generic": rt("scramble_generic"),
    "bch_g_literal": rt("bch_g_literal"),
    "row_literals": rt("row_literals"),
    "kdf_keys_literal": rt("kdf_keys_literal"),
    "msg_all": msg_all_plus,
    "terse_messages (cross, 5)": CR.terse_messages,
    "msg_meta_merged": rv("msg_meta_merged"),
    "msg_nothing_placed_merged": rv("msg_nothing_placed_merged"),
    "conflict_machinery_gone": rv("conflict_machinery_gone"),
    "refusal_inline_short": rv("refusal_inline_short"),
    "dropped_count_gone": rv("dropped_count_gone"),
    "enter_inline_dropped_gone": rv("enter_inline_dropped_gone"),
    "close_sha_only": rv("close_sha_only"),
    "lfsr_nomemo": rv("lfsr_nomemo"),
    "max_pages_gone": rv("max_pages_gone"),
    "pgm16_gone": rv("pgm16_gone"),
    "pgm16_gone_refused": pgm16_refused,
    "pgm_comments_gone": rv("pgm_comments_gone"),
    "except_exception": rv("except_exception"),
    "main_iter": main_iter,
    "guard_drop": CR.guard_drop,
    "class_attrs": CR.class_attrs,
    "state_no_done": rv("state_no_done"),
    "scans_list_gone": rv("scans_list_gone"),
    # group 3 (prefix)
    "cb_reader": CR.cb_reader,
}


def main():
    t0 = time.time()
    base = X.ib(C0)
    res = dict(base_ideal_B=round(base, 2), snapshot_sha256=X.sha(C0.encode()), singles={})
    for k, f in SINGLES.items():
        try:
            t = f(C0)
            compile(t, "c.py", "exec")
            v = X.ib(t)
            res["singles"][k] = dict(saving_ideal_B=round(base - v, 2), chars=len(t) - len(C0))
            print("%-40s %+8.2f B  %+6d chars" % (k, base - v, len(t) - len(C0)), flush=True)
        except Exception as e:  # noqa: BLE001
            res["singles"][k] = dict(error=repr(e)[:300])
            print("%-40s ERROR %r" % (k, e), flush=True)
    for k in ("ldpc_from_seed", "scramble_generic", "msg_all", "conflict_machinery_gone", "cb_reader"):
        t = SINGLES[k](C0)
        res["singles"][k]["exact_B"] = X.exact(t)
        res["singles"][k]["exact_saving_B"] = 8653 - res["singles"][k]["exact_B"]
        print(k, "exact", res["singles"][k]["exact_B"], flush=True)
    res["wall_s"] = round(time.time() - t0, 1)
    (OUT / "singles.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
