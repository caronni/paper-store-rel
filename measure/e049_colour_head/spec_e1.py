"""Write spec E1: ten level-1 windows placed in both runs with equal
origins, the lane fitted and read on exactly those ten (certificates
none), once on run A's birth placements and once on run B's."""
import json, sys
CAP = '4c0d2a128a15bc38f3073e72766549aa1c6280ed5e123d68dde105a9b0ac36dc'
EXT = [(0, 0, 200, 200), (0, 160, 200, 360), (0, 320, 200, 520),
       (0, 640, 200, 840), (0, 800, 200, 1000), (0, 960, 200, 1160),
       (960, 800, 1160, 1000), (960, 1920, 1160, 2120),
       (1920, 160, 2120, 360), (1920, 1280, 2120, 1480)]
W = [repr((CAP, 1, 0, e)) for e in EXT]
jobs = [dict(name=f'E1_geom{g}', fit_wids=W, fit_geom=g, test_wids=[],
             test_geom=g, cert_run=None, cert_before=0, level=1) for g in 'AB']
json.dump(dict(jobs=jobs, test10=W), open(sys.argv[1], 'w'), indent=1)
