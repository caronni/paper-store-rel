"""lab3: the missing combinations (masks with ~ and no parameter), the stored
weight (no enumerate), and the R2 payload and stage-4 block priced under
today's masks with the lab's fam encoder.  Read-only on the tree."""
import json
import sys
import time

HARNESS = open(sys.argv[1]).read().split('masks = json.load')[0]
exec(HARNESS)
masks = json.load(open(sys.argv[2]))
M = [mask_of_bits(s) for s in masks['upper']]


def stored_weight(src):
    src = sub(src, [('[0,0])for q in', '[0,0,q])for q in')])
    for a, b in (('c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z)', 'c[y]<<c[2]+(c[y^1]<1)for c in z'),
                 ('c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z)', 'c[y]<<c[2]+(c[~y]<1)for c in z')):
        if a in src:
            return src.replace(a, b)
    raise AssertionError('no weights line')


print('== the missing combinations and the stored weight (base 2,794)')
row('V2  Astra nested, orders, & key (reference)', NESTED)
row('V14 nested + masks M+1 (&): ~ + no parameter', noparam(tilde(masks_bit(NESTED, M))))
row('V15 flat walrus + masks M+1 (&): ~ + no parameter', noparam(tilde(masks_bit(FLATW, M))))
row('V16 nested, orders: stored weight (no enumerate)', stored_weight(NESTED))
row('V17 nested, orders: stored weight + ~ + no parameter', noparam(tilde(stored_weight(NESTED))))
row('V18 flat walrus, orders: stored weight + ~ + no param', noparam(tilde(stored_weight(FLATW))))
row('V19 flat walrus, orders: % + stored weight + ~ + no param', noparam(tilde(stored_weight(pct_orders(FLATW)))))
row('V20 flat walrus + masks (&): stored weight + ~ + no param', noparam(tilde(stored_weight(masks_bit(FLATW, M)))))
print()
print('V11 flat walrus, orders, % + ~ + no parameter, for reference: 2,759 (lab2.log)')
print()
print('== the texts of V18 and V15')
print(noparam(tilde(stored_weight(FLATW))))
print()
print(noparam(tilde(masks_bit(FLATW, M))))

