"""Card 5.8, round 2: the coded price of the signed-gradient trough, as the
first round's cm2cost.py prices E1 (imported: typed/cm2_enc.py, b.py of the
chain build as the primer, the chain's orders (0, 1, 2, 3, 4, 6)).

Codes c.py; c.py with the readable trough appended (trough_readable.py from
'def trough_pitch' on, docstring included, as it would sit in c_readable.py);
c.py with the hand-minified trough appended (trough_mini.py); and, for the
readable form's own delta, c_readable.py with and without the readable
trough.  The deltas are in coded bytes.  Hand-minified, not through the
generator: an estimate.  Writes build/stage3-revamp/dpi/round2/trough_price.json.
One process, sequential.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/trough_price.py
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cm2cost                                       # noqa: E402  (the first round's pricing)

BOOT = cm2cost.BOOT
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'round2')


def coded(data):
    t, w = time.process_time(), time.time()
    n = len(cm2cost.cm2_enc.encode(data, cm2cost.PRIMER, cm2cost.ORDERS))
    return n, round(time.process_time() - t, 2), round(time.time() - w, 2)


def main():
    C = cm2cost.C
    CR = open(os.path.join(BOOT, 'stage3', 'c_readable.py'), 'rb').read()
    readable = b'def trough_pitch' + open(os.path.join(HERE, 'trough_readable.py'), 'rb').read().split(b'def trough_pitch', 1)[1]
    mini = open(os.path.join(HERE, 'trough_mini.py'), 'rb').read()
    e1 = open(os.path.join(os.path.dirname(HERE), 'e1mini_nomul.py'), 'rb').read()
    sep = lambda x: b'' if x.endswith(b'\n') else b'\n'
    J = [('c.py', 'c.py', C), ('c.py + trough readable', 'c.py', C + sep(C) + readable),
         ('c.py + trough_mini', 'c.py', C + sep(C) + mini),
         ('c.py + e1mini_nomul (the first round\'s, re-coded)', 'c.py', C + sep(C) + e1),
         ('c_readable.py', 'c_readable.py', CR), ('c_readable.py + trough readable', 'c_readable.py', CR + sep(CR) + readable)]
    rows, base = [], {}
    for label, against, data in J:
        n, cpu, wall = coded(data)
        if label == against:
            base[against] = (n, len(data))
        rows.append(dict(label=label, raw=len(data), coded=n, against=against,
                         delta_coded=n - base[against][0], delta_raw=len(data) - base[against][1],
                         cpu_s=cpu, wall_s=wall))
        print(rows[-1], flush=True)
    spare = 1915
    out = dict(made=time.strftime('%Y-%m-%d %H:%M'), orders=cm2cost.ORDERS,
               primer='build/sheets/stage1/upper/b.py (%d B)' % len(cm2cost.PRIMER),
               readable_bytes=len(readable), mini_bytes=len(mini), spare_bytes=spare,
               share_of_spare={r['label']: round(100 * r['delta_coded'] / spare, 1) for r in rows if r['delta_coded']},
               rows=rows)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, 'trough_price.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
