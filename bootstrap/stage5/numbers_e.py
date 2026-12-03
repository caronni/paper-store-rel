"""numbers_e.py -- print the container's numbers from pack.json / rt.json pairs.

  PYTHONPATH=src:. env/bin/python bootstrap/stage5/numbers_e.py PACKDIR:RTDIR ...
"""
import json
import os
import sys

B = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'bootstrap', 'build', 'stage5')
for a in sys.argv[1:]:
    pd, rd = a.split(':')
    p = json.load(open(os.path.join(B, pd, 'pack.json')))
    r = json.load(open(os.path.join(B, rd, 'rt.json')))
    print('==', pd, '|', p['command'])
    print('  payload %d B = 4 + e.py %d + e.ata %d (manifest %d -> %d B); pack %.1f s; xz: %s; methods used %s' % (
        p['payload_bytes'], p['e_py_bytes'], p['e_ata_bytes'], p['manifest_text_bytes'], p['manifest_coded_bytes'],
        p['seconds'], p['xz'].get('decision'), p['methods_used']))
    for g, x in p['groups'].items():
        print('  %-7s %5d files %11d B -> content %11d -> coded %10d B, %d chunks %s' % (
            g, x['files'], x['file_bytes'], x['content_bytes'], x['coded_bytes'], len(x['chunks']),
            [(c['method'], c['decoded'], c['coded']) for c in x['chunks']]))
    print('  e.py %s --jobs %d: %.1f s, rc %d, files %d/%d, differences %d, tree id %s (ok %s, e.py said OK %s)' % (
        r['python'], r['jobs'], r['e_py_seconds'], r['returncode'], r['files_restored'], r['files_expected'],
        r['n_differences'], r['tree_id'], r['tree_id_ok'], r['e_py_said_tree_ok']))
