"""Progress of runs.py: one line per finished seed / ladder record."""
import json, os, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'build', 'stage3-revamp', 'dpi', 'runs')
what = sys.argv[1] if len(sys.argv) > 1 else 'seed'
for ln in open(os.path.join(OUT, what + '.jsonl')):
    r = json.loads(ln)
    if 'error' in r and 'name' not in r:
        print('ERROR', r['job'], r['error'][-400:]); continue
    if what == 'seed':
        p = r.get('page1', {}); q = r.get('page2', {})
        print('%-28s %-5s seed %-8s placed %4s cert %4s %6ss fb=%d %s %s | p2 %s %s %s' % (
            r['name'], r['which'], r.get('seed_pitch') and round(r['seed_pitch'], 4), p.get('placed'), p.get('certified'),
            p.get('seconds'), len(p.get('fallback', [])), r.get('closed_from'),
            (p.get('payload') or q.get('payload') or {}).get('is_record'), q.get('placed'), q.get('certified'), q.get('seconds')))
    else:
        print('%-28s truth %.3f first %s (%s) n %d lat %d ladder %ss stop %ss' % (
            r['name'], r['truth_pitch'], r['first_cert_rung'], r['first_cert_pitch'], r['n_cert_rungs'],
            r['n_lattice_rungs'], r['ladder_s'], r['stop_at_first_s']))
