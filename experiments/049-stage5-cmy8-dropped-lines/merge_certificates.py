"""merge_certificates.py -- carry tile certificates from other runs' snapshots into one resume file.

A certificate is (page, tile row, tile column, stream, user bits, source): the decoded bits of one
tile stream, whatever scan they were read from.  Everything else in a receiver snapshot is bound to
one scan file by its content hash (surveys, windows, lattice seeds, poses, evidence revisions), and
the plane fields are solved through those poses.  So from the --from snapshots ONLY the Certificate
facts are taken.  The --base snapshot is copied verbatim: its facts decide which scans the resumed
run must declare.  The new certificates are appended after the base's own, sorted by key, which is
the shape `analyzer export-facts` writes; its read-back check and its fountain consistency check
are reused from analyzer/export_facts.py.

Refused, with nothing written: two inputs giving different bits for one key (both passed a CRC, so
one is a false accept and the operator must see which); a certificate on a page at or beyond
--max-pages, on a tile outside the format's grid, for a stream the base does not have, or with
another bit count than the base's certificates of that stream; the consistency check failing on
the union (fountain or metadata bits); an --out that exists.

  PYTHONPATH=src:. env/bin/python scratch/typed-11-11/merge_certificates.py --base BASE.npz \
      --from OTHER.npz [--from MORE.npz] --format FORMAT --max-pages 7 --out OUT.npz [--dry-run]

Written 2026-11-13 for the stage-5 cmy8 sheets (the certificates of machine 4 runs on the unrepaired
scans, carried into the resume file of the run on the repaired ones).
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

from holo.receiver import data, snapshot
from holo.receiver.format import identity
from analyzer import export_facts as ef


def key_of(c):
    return (int(c.page), int(c.ty), int(c.tx), str(c.stream_id))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--base', required=True, type=Path, help='the snapshot of the run to resume; copied verbatim')
    ap.add_argument('--from', dest='sources', action='append', required=True, type=Path,
                    help='another snapshot of the SAME volume; only its certificates are taken (repeatable)')
    ap.add_argument('--format', required=True, help="the volume's format ref, as the decode command spells it")
    ap.add_argument('--max-pages', type=int, required=True, help='pages of the volume: a certificate beyond is refused')
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--dry-run', action='store_true', help='print the counts and write nothing')
    a = ap.parse_args()

    for p in [a.base] + a.sources:
        if not p.exists():
            sys.exit(f'merge_certificates: {p} is absent')
    if a.out.exists():
        sys.exit(f'merge_certificates: {a.out} exists; an output is never overwritten')
    m = re.search(r'@(\d+)x(\d+)$', a.format)
    if not m:
        sys.exit(f'merge_certificates: no @<rows>x<cols> tile grid at the end of --format {a.format!r}')
    n_ty, n_tx = int(m.group(1)), int(m.group(2))
    row = identity.resolve_format_ref(a.format)

    facts = snapshot.read(a.base)
    base = ef.snapshot_certificates(facts)
    if not base:
        sys.exit(f'merge_certificates: {a.base} holds no certificate to take the bit counts from')
    bits_of = {}
    for c in base.values():
        bits_of.setdefault(str(c.stream_id), set()).add((len(c.user_bits), str(np.asarray(c.user_bits).dtype)))
    odd = {s: v for s, v in bits_of.items() if len(v) != 1}
    if odd:
        sys.exit(f'merge_certificates: the base has more than one bit count or dtype in a stream: {odd}')

    added, per_source, conflicts, bad = {}, [], [], []
    for src in a.sources:
        taken = same = 0
        seen = 0
        for c in snapshot.read(src):
            if type(c).__name__ != 'Certificate':
                continue
            seen += 1
            k = key_of(c)
            shape = (len(c.user_bits), str(np.asarray(c.user_bits).dtype))
            if not (0 <= k[0] < a.max_pages and 0 <= k[1] < n_ty and 0 <= k[2] < n_tx):
                bad.append((str(src), k, 'outside the volume (page or tile index)'))
                continue
            if k[3] not in bits_of or shape not in bits_of[k[3]]:
                bad.append((str(src), k, f'stream or bit count not the base\'s: {shape}'))
                continue
            have = base.get(k) or added.get(k)
            if have is not None:
                if np.array_equal(have.user_bits, c.user_bits):
                    same += 1
                else:
                    conflicts.append((str(src), k, str(have.source), str(c.source)))
                continue
            added[k] = c
            taken += 1
        per_source.append({'path': str(src), 'certificates': seen, 'taken': taken, 'already_there_same_bits': same})

    if bad or conflicts:
        for s, k, why in bad[:40]:
            print(f'REFUSED {k} from {s}: {why}', file=sys.stderr)
        for s, k, a_src, b_src in conflicts[:40]:
            print(f'CONFLICT at {k}: {a_src} (already held) against {b_src} from {s}', file=sys.stderr)
        sys.exit(f'merge_certificates: {len(bad)} certificate(s) refused, {len(conflicts)} conflict(s); nothing written')

    new = tuple(added[k] for k in sorted(added))
    try:
        consistency = ef.consistency_of(tuple(base.values()) + new, row)
    except (ef.ExportError, data.IntegrityError) as error:    # a poisoned fountain symbol, or metadata bits that contradict
        sys.exit(f'merge_certificates: the union is not consistent: {error}; nothing written')

    def tally(certs, f):
        return dict(sorted(collections.Counter(f(c) for c in certs).items()))

    union = list(base.values()) + list(new)
    manifest = {
        'tool': 'scratch/typed-11-11/merge_certificates.py',
        'base': {'path': str(a.base), 'sha256': ef.file_sha256(a.base), 'n_facts': len(facts), 'n_certificates': len(base)},
        'sources': [dict(s, sha256=ef.file_sha256(s['path'])) for s in per_source],
        'format': a.format, 'max_pages': a.max_pages,
        'added': len(new),
        'added_by_page': tally(new, lambda c: int(c.page)), 'added_by_stream': tally(new, lambda c: str(c.stream_id)),
        'added_by_source_spelling': tally(new, lambda c: str(c.source)),
        'union_by_page': tally(union, lambda c: int(c.page)), 'union_by_stream': tally(union, lambda c: str(c.stream_id)),
        'consistency': consistency,
        'output': {'path': str(a.out), 'n_facts': len(facts) + len(new), 'n_certificates': len(base) + len(new), 'sha256': None},
        'dry_run': bool(a.dry_run), 'verified': None,
    }
    line = (f'{len(base)} + {len(new)} = {len(base) + len(new)} certificates '
            f'({sum(s["already_there_same_bits"] for s in per_source)} already there with the same bits, 0 conflicts)')
    if a.dry_run:
        print(json.dumps({k: v for k, v in manifest.items() if k != 'consistency'}, indent=1))
        print(f'DRY RUN, nothing written: {line}')
        return
    digests = ef.fact_digests(facts)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    snapshot.write(a.out, tuple(facts) + new)
    manifest['verified'] = ef.verify(a.out, digests, ef.fact_digests(new), n_facts=len(facts), n_certificates=len(base))
    manifest['output']['sha256'] = ef.file_sha256(a.out)
    Path(str(a.out) + '.manifest.json').write_text(json.dumps(manifest, indent=1))
    print(f'wrote {a.out}: {line}; read back and compared fact by fact; manifest {a.out}.manifest.json')


if __name__ == '__main__':
    main()
