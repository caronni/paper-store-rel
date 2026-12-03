"""check_mirror.py -- the C mirror's ideal bits against stage 1's exact
encoder (cm2_enc.encode_int) on the current reader, under rw/common's primer.
Since 2026-11-08 (card 15 of PIPELINE-REVIEW-2026-11-08.md) at the primer's
chain-build tuple (common.build_orders), passed to both: ev has no default
tuple (this script used rw/ev.py's (0,1,2,3,4,6,8) and stage 1's lowercase
primer before)."""
import common as C
import ev

t = C.typed_of()
p = C.primer()
orders = C.build_orders()
ib = ev.bits(t, p, orders)
x = C.M.cm2_enc.encode_int(t.encode(), p, orders)
print('typed bytes', len(t.encode()), 'ideal bits', round(ib, 3), 'exact bits', x.bit_length(),
      'glyphs', -(-x.bit_length() // 5), 'orders', orders)
assert C.put_back(t) == open(C.READER).read()
print('put_back identity OK')
