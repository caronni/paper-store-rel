"""Count the fact families in each run's facts.npz (and A's .bak) from the JSON spine (read-only)."""
import json, collections, numpy as np
R='scratch/e049-placement/'
for f in ['run-p7-unrepaired-2400-steps-1ad387ee.76787/facts.npz','run-p7-unrepaired-2400-steps-1ad387ee.76787/facts.npz.bak',
          'run-p7-unrepaired-2400-steps-3b62faf9.94812/facts.npz','run-p7-unrepaired-2400-bisect-62840678.96172/facts.npz',
          'run-p7-unrepaired-2400-bisect-4e4c63df.97196/facts.npz']:
    with open(R+f,'rb') as fh:
        h=np.load(fh)
        spine=json.loads(bytes(h['meta']).decode())
    c=collections.Counter(n[1] for n in spine['facts'])
    print(f, dict(c))
