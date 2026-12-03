"""pack_e.py -- build stage 5's payload: e.ata, e.py and payload.bin from the tag export.

  PYTHONPATH=src:. env/bin/python bootstrap/stage5/pack_e.py
      [--lzma-only] [--no-jpeg] [--xz auto|on|off] [--method G=M[:CFG]]...
      [--jobs N] [--lzma-tries N] [--out DIR]

Writes into OUT (default bootstrap/build/stage5/):

  e.ata         the packed tree: a 4-byte length, the coded manifest, the chunks
  e.py          the unstripped e.py, from the template and the snapshots
  payload.bin   4-byte big-endian len(e.py), e.py, e.ata: an intermediate
  manifest.txt  the manifest's text
  pack.log      every try and every chunk, as it runs
  pack.json     every number
  pack.prov.json  since 2026-11-08 (card 12 of PIPELINE-REVIEW-2026-11-08.md): bootstrap/prov.py's
                record beside pack.json (the inputs by sha256 or tree id, the input checks, the rules)
  snap/         the decoders as packed (dec_e.py, derive5.py, jpeg_recode.py)

Before it packs (since 2026-11-08, PIPELINE-REVIEW-2026-11-08.md finding S5)
it checks its two inputs and records them in pack.json, and refuses (exit 1,
nothing packed) on a failure: the export, bootstrap/build/stage5/tag
(stage5/export_tag.py), whose git tree id must be release.json's (the
release's, read from git by bootstrap/release.py, since 2026-12-02) ('export':
the tree id, files, bytes, and tag.json's sha256 when it is there); and the
stage-4 tree, bootstrap/build/stage4/tree, the py chunks' primer, whose files
must be those of the stage-4 manifest beside it, build/stage4/MANIFEST.sha256
(stage4/make_d_ata.py), byte for byte ('stage4_manifest': its path, sha256
and file count; 'primer_bytes' and 'primer_sha256', corpus.primer_py()).
Until 2026-11-08 pack.json recorded neither.

This payload.bin is not the payload of record. finish_e.py reads e.ata,
manifest.txt and snap/ and writes the final e.py and the payload of record,
payload.bin as an ustar archive (e.py, e.ata), into OUT-final. The layout
and the CLI of e.py are in bootstrap/stage5/CONTAINER.md; the groups are
corpus.py's.

Methods per group are the tables below.  'cm' needs bootstrap/stage5/cm/
dec_e.py and derive5.py; without them a cm group falls back to 'lzma' and
pack.json says so.  Every cm chunk is also coded by lzma and the smaller one
travels; an lzma chunk that does not shrink travels 'stored'.  'lzma' is raw
LZMA2 (FORMAT_RAW, dict 64 MiB, preset 9|EXTREME with the lc/lp/pb tries
below; the decoder needs only the dict size).
"""
import ast
import hashlib
import importlib.util
import json
import lzma
import multiprocessing
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import corpus  # noqa: E402
import cli     # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import prov    # noqa: E402  (bootstrap/prov.py, 2026-11-08: pack.prov.json beside pack.json)

# ---- the tables (easy to change) ------------------------------------------------------
METHODS = {'xzraw': 'cm', 'py': 'cm', 'md': 'cm', 'json': 'cm', 'text': 'cm',
           'stored': 'lzma', 'png': 'lzma', 'jpg': 'lzma'}
CFG = {'xzraw': 2, 'py': 0, 'md': 1, 'json': 2, 'text': 1}      # dec_e.py's docstring: 0 python, 1 prose, 2 JSON
PRIMED = {'py'}                                                 # groups whose cm chunks prime on the stage-4 .py set
XZ_GAIN = 0.20              # xzraw goes cm only if cm beats lzma -9e by this much on the sample (DESIGN.md)
XZ_SAMPLE = 1 << 20
LZMA_TRIES = [dict(lc=3, lp=0, pb=2), dict(lc=4, lp=0, pb=0), dict(lc=0, lp=0, pb=0), dict(lc=1, lp=0, pb=2)]
DICT = 1 << 26
# ----------------------------------------------------------------------------------------

DEC = os.path.join(HERE, 'cm', 'dec_e.py')
DERIVE = os.path.join(HERE, 'cm', 'derive5.py')
JPEG = os.path.join(HERE, 'codecs', 'jpeg_recode.py')
PATHS = {'DEC': DEC, 'DERIVE': DERIVE, 'JPEG': JPEG}     # main() points these at snapshots taken at its start
TEMPLATE = os.path.join(HERE, 'e_template.py')
ALLOWED = {'os', 'sys', 'lzma', 'zlib', 'hashlib', 'multiprocessing'}


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--out', metavar='DIR', default=corpus.BUILD, help='default %(default)s')
    p.add_argument('--jobs', metavar='N', default='3', help='default %(default)s')
    p.add_argument('--lzma-tries', metavar='N', default=str(len(LZMA_TRIES)), help='default %(default)s')
    p.add_argument('--xz', choices=('auto', 'on', 'off'), default='auto', help='default %(default)s')
    p.add_argument('--method', metavar='G=M[:CFG]', action='append', default=[],
                   help="a group's method (and cfg), in place of METHODS; repeatable")
    p.add_argument('--lzma-only', action='store_true', help='every cm group on lzma')
    p.add_argument('--no-jpeg', action='store_true', help='no JPEG recoding')
    return p


def stage4_manifest(tree=corpus.STAGE4):
    """The stage-4 tree against its manifest, OUT/MANIFEST.sha256 of
    stage4/make_d_ata.py (`<sha256>  <path>` of every file as written) ->
    the record for pack.json; the differences in 'problems'."""
    mp = os.path.join(os.path.dirname(tree), 'MANIFEST.sha256')
    rec = {'path': os.path.relpath(mp, corpus.ROOT), 'tree': os.path.relpath(tree, corpus.ROOT), 'problems': []}
    if not os.path.isfile(mp):
        rec['problems'].append('no %s' % rec['path'])
        return rec
    raw = open(mp, 'rb').read()
    rec['sha256'] = hashlib.sha256(raw).hexdigest()
    want = {}
    for line in raw.decode('utf-8').splitlines():
        h, p = line.split('  ', 1)
        want[p] = h
    have = set()
    for dp, dns, fns in os.walk(tree):
        dns.sort()
        have |= {os.path.relpath(os.path.join(dp, f), tree).replace(os.sep, '/') for f in fns}
    rec['files'] = len(want)
    for p in sorted(set(want) | have):
        if p not in have or p not in want:
            rec['problems'].append('%s: %s' % (p, 'missing from the tree' if p not in have else 'not in the manifest'))
        elif hashlib.sha256(open(os.path.join(tree, p), 'rb').read()).hexdigest() != want[p]:
            rec['problems'].append('%s: not the bytes the manifest names' % p)
    return rec


def export_record(tag=corpus.TAG):
    """The export against release.json (the release read from git, since 2026-12-02) -> the record for pack.json;
    the differences in 'problems'."""
    rec = {'path': os.path.relpath(tag, corpus.ROOT), 'problems': []}
    if not os.path.isdir(tag):
        rec['problems'].append('no %s; run stage5/export_tag.py' % rec['path'])
        return rec
    fl = corpus.files(tag)
    rec.update(tree_id=corpus.git_tree_id(tag), files=len(fl), bytes=sum(s for _, s, _ in fl))
    if rec['tree_id'] != corpus.TREE_ID:
        rec['problems'].append('tree id %s, the release %s' % (rec['tree_id'], corpus.TREE_ID))
    tj = tag.rstrip(os.sep) + '.json'                  # stage5/export_tag.py's record, beside the export
    rec['tag_json'] = os.path.relpath(tj, corpus.ROOT) if os.path.exists(tj) else None
    if rec['tag_json']:
        rec['tag_json_sha256'] = hashlib.sha256(open(tj, 'rb').read()).hexdigest()
        tr = json.load(open(tj))
        for k in ('tree_id', 'files', 'bytes'):
            if tr.get(k) != rec[k]:
                rec['problems'].append('%s %s, tag.json %s' % (k, rec[k], tr.get(k)))
    return rec


def write_prov(path, pj):
    """pack.prov.json beside pack.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from pack.json's
    values: the export by its git tree id, tag.json, the stage-4 manifest
    and the primer by the sha256 the run read, e_template.py, the decoder
    snapshots by the sha256 packed; the input checks (an input that failed
    them refused the run before anything was packed); the method rules."""
    ex, s4 = pj['export'], pj['stage4_manifest']
    ins = [{'path': ex['path'], 'kind': 'git-tree', 'tree_id': ex['tree_id'], 'files': ex['files'],
            'bytes': ex['bytes'], 'sha256': None, 'role': 'the export'}]
    if ex.get('tag_json'):
        ins.append(prov.entry(prov.resolve(ex['tag_json']), ex['tag_json_sha256'], role="the export's record"))
    ins += [prov.entry(prov.resolve(s4['path']), s4.get('sha256'), role="the stage-4 tree's manifest"),
            {'path': s4['tree'], 'kind': 'primer', 'sha256': pj['primer_sha256'], 'bytes': pj['primer_bytes'],
             'role': "the py chunks' primer, the stage-4 tree's .py files in path order (corpus.primer_py)"},
            prov.entry(TEMPLATE, role="e.py's template")]
    ins += [prov.entry(prov.resolve(p), h, role='a decoder snapshot') for p, h in sorted(pj['decoder_snapshots_sha256'].items())]
    checks = [prov.check("the export's tree id is the release's", not ex['problems'], ex['problems']),
              prov.check('the stage-4 tree equals its manifest', not s4['problems'], s4['problems'][:20]),
              prov.check('the coded manifest decodes to its text (unlzma)', True)]
    decisions = [prov.decision('the method per group', "the table, the --method flags; cm falls back to lzma without "
                               "the decoders; per chunk the smaller of cm and lzma travels, stored when lzma does not "
                               "shrink", pj['methods']),
                 prov.decision('xz', 'the --xz mode (auto: a sample coded both ways)', pj['xz'].get('decision')
                               if isinstance(pj.get('xz'), dict) else pj.get('xz'))]
    return prov.write(path, os.path.abspath(__file__), ins, checks, decisions)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def lzma_raw(data, t):
    f = dict(id=lzma.FILTER_LZMA2, preset=9 | lzma.PRESET_EXTREME, dict_size=DICT, **t)
    return lzma.compress(data, lzma.FORMAT_RAW, filters=[f])


def unlzma(z):
    return lzma.decompress(z, lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_LZMA2, 'dict_size': DICT}])


_ENC = None


def job(t):
    """One task in a worker: (key, kind, data, arg) -> (key, kind, arg, out, seconds)."""
    global _ENC
    key, kind, data, a = t
    t0 = time.time()
    if kind == 'lzma':
        out = lzma_raw(data, LZMA_TRIES[a])
    elif kind == 'cm':
        cfg, primed = a
        if _ENC is None:
            _ENC = load(PATHS['DERIVE'], 'derive5').make_encoder(PATHS['DEC'])
        out = _ENC(data, corpus.primer_py() if primed else b'', cfg)
    elif kind == 'xzcheck':
        out = lzma.compress(data, lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=corpus.XZRAW_PRESET)
    elif kind == 'jpeg':
        mod = load(PATHS['JPEG'], 'jpeg_recode')
        try:
            out = mod.encode(data)
            if mod.decode(out) != data:
                out = None
        except mod.NotReproducible:
            out = None
    else:
        raise ValueError(kind)
    return key, kind, a, out, time.time() - t0


def set_paths(p):
    PATHS.update(p)


def run(tasks, jobs, log):
    tasks = sorted(tasks, key=lambda t: (t[1] != 'cm', -len(t[2])))
    res = []
    if jobs <= 1:
        it = map(job, tasks)
    else:
        pool = multiprocessing.Pool(jobs, set_paths, (dict(PATHS),), maxtasksperchild=4)
        it = pool.imap_unordered(job, tasks)
    for r in it:
        res.append(r)
        log('%-14s %-7s %-22s %10s B in %6.1f s' % (r[0][0], r[1], str(r[2]), '-' if r[3] is None else '%d' % len(r[3]), r[4]))
    if jobs > 1:
        pool.close()
        pool.join()
    return res


def cut(sizes, cap):
    """Chunk bounds over a group's stream: at most cap bytes, as even as possible, on file ends when one is near."""
    total = sum(sizes)
    if total == 0:
        return []
    n = -(-total // cap)
    ends, o = [], 0
    for s in sizes:
        o += s
        ends.append(o)
    cuts = [0]
    for k in range(1, n):
        ideal, prev = k * total // n, cuts[-1]
        lo, hi = max(prev + 1, total - cap * (n - k)), min(prev + cap, total - 1)
        near = [e for e in ends if lo <= e <= hi and abs(e - ideal) <= cap // 8]
        cuts.append(min(near, key=lambda e: abs(e - ideal)) if near else max(lo, min(ideal, hi)))
    cuts.append(total)
    return list(zip(cuts, cuts[1:]))


def block(path):
    """A module's decoder text: between '# BEGIN DECODER' and '# END DECODER' without the seam
    lines, or the whole file without its docstring when it has no markers."""
    t = open(path).read()
    if '# BEGIN DECODER\n' in t:
        t = t.split('# BEGIN DECODER\n', 1)[1].split('# END DECODER', 1)[0]
        return ''.join(l + '\n' for l in t.splitlines() if l.strip() not in ('# CODER', '# /CODER'))
    m = ast.parse(t)
    if m.body and isinstance(m.body[0], ast.Expr) and isinstance(getattr(m.body[0], 'value', None), ast.Constant):
        t = '\n'.join(t.splitlines()[m.body[0].end_lineno:]).lstrip('\n') + '\n'
    return t


def top_names(text):
    out = set()
    for n in ast.parse(text).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.add(n.name)
        elif isinstance(n, ast.Assign):
            out |= {x.id for t in n.targets for x in ast.walk(t) if isinstance(x, ast.Name)}
    return out


def make_e(use_cm, use_jpeg):
    tpl = open(TEMPLATE).read()
    tpl = tpl.split('"""', 2)[2].lstrip('\n')
    blocks = {'# CM-DECODER\n': block(PATHS['DEC']) if use_cm else '',
              '# JPEG-DECODER\n': block(PATHS['JPEG']) if use_jpeg else ''}
    names = top_names(tpl)
    for seam, b in blocks.items():
        assert tpl.count(seam) == 1, seam
        for n in ast.parse(b).body if b else []:      # an inlined text has no main of its own and reads no argv
            bad = any(isinstance(x, ast.Name) and x.id == '__name__' for x in ast.walk(n)) or any(
                isinstance(x, ast.Attribute) and x.attr == 'argv' for x in ast.walk(n))
            assert not bad, '%s: a top-level statement on __name__ or argv, line %d' % (seam.strip(), n.lineno)
        clash = names & top_names(b) if b else set()
        assert not clash, '%s: the inlined text redefines %s' % (seam.strip(), sorted(clash))
        names |= top_names(b) if b else set()
        tpl = tpl.replace(seam, b)
    while '\n\n\n\n' in tpl:
        tpl = tpl.replace('\n\n\n\n', '\n\n\n')
    compile(tpl, 'e.py', 'exec')
    imports = set()
    for n in ast.walk(ast.parse(tpl)):
        if isinstance(n, ast.Import):
            imports |= {a.name.split('.')[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            imports.add((n.module or '').split('.')[0])
    nonstd = sorted(i for i in imports if i not in sys.stdlib_module_names)
    assert not nonstd, 'e.py imports outside the stdlib: %s' % nonstd
    return tpl.encode('utf-8'), sorted(imports)


def main():
    opts = cli.parse(flags())
    t0 = time.time()
    out = opts.out
    jobs = int(opts.jobs)
    ntries = int(opts.lzma_tries)
    xzmode = opts.xz
    # the inputs, checked before anything is written (2026-11-08, finding S5)
    export, s4 = export_record(), stage4_manifest()
    primer0 = corpus.primer_py()
    bad = ['export: ' + p for p in export['problems']] + ['stage 4: ' + p for p in s4['problems'][:20]]
    if bad:
        sys.exit('pack_e.py: refused, nothing packed: ' + '; '.join(bad))
    os.makedirs(out, exist_ok=True)
    logf = open(os.path.join(out, 'pack.log'), 'w')

    def log(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        logf.write(s + '\n')
        logf.flush()

    have_cm = os.path.exists(DEC) and os.path.exists(DERIVE) and not opts.lzma_only
    have_jpeg = os.path.exists(JPEG) and not opts.no_jpeg
    snap, snaps = os.path.join(out, 'snap'), {}      # the decoders as they are now: encoded with and inlined from the same text
    os.makedirs(snap, exist_ok=True)
    for k, src in (('DEC', DEC), ('DERIVE', DERIVE), ('JPEG', JPEG)):
        if os.path.exists(src):
            data = open(src, 'rb').read()
            PATHS[k] = os.path.join(snap, os.path.basename(src))
            open(PATHS[k], 'wb').write(data)
            snaps[os.path.relpath(src, corpus.ROOT)] = hashlib.sha256(data).hexdigest()
    notes = []
    methods, cfgs = dict(METHODS), dict(CFG)
    for spec in opts.method:
        g, m = spec.split('=')
        m, _, c = m.partition(':')
        methods[g] = m
        if c:
            cfgs[g] = int(c)
    if opts.lzma_only:
        methods = {g: ('lzma' if m == 'cm' else m) for g, m in methods.items()}
        notes.append('--lzma-only: every cm group on lzma')
    for g, m in list(methods.items()):
        if m == 'cm' and not have_cm:
            methods[g] = 'lzma'
            notes.append('%s: cm/dec_e.py or cm/derive5.py absent, lzma instead' % g)

    fl = corpus.files()
    meta = {p: (s, x) for p, s, x in fl}
    gs = corpus.groups()
    for p in meta:
        parts = p.split('/')
        assert not p.startswith('/') and '..' not in parts and '' not in parts and ' ' not in p, p

    # the per-file transforms
    trans = {}                       # path -> (transform, content)
    pre = []
    raw = open(os.path.join(corpus.TAG, corpus.XZRAW), 'rb').read()
    jsonl = lzma.decompress(raw)
    xz = {'mode': xzmode, 'file_bytes': len(raw), 'content_bytes': len(jsonl)}
    if xzmode == 'auto':
        if methods['xzraw'] == 'cm':
            smp = jsonl[:XZ_SAMPLE]
            pre += [(('xzsample', 0), 'cm', smp, (cfgs['xzraw'], False)), (('xzsample', 1), 'lzma', smp, 0)]
        elif methods['xzraw'] == 'lzma':
            xz['decision'] = 'measure'      # the content on lzma, kept only if it codes smaller than the file
        else:
            xz['decision'] = 'off: xzraw is on %s' % methods['xzraw']
    if xzmode == 'on' or (xzmode == 'auto' and methods['xzraw'] in ('cm', 'lzma')):
        pre.append((('xzcheck', 0), 'xzcheck', jsonl, 0))
    if have_jpeg:
        pre += [(('jpeg', p), 'jpeg', open(os.path.join(corpus.TAG, p), 'rb').read(), 0) for p in gs['jpg']]
    pr = run(pre, jobs, log) if pre else []
    jpeg_rows = {}
    for key, kind, a, o, sec in pr:
        if kind == 'jpeg':
            jpeg_rows[key[1]] = {'bytes': meta[key[1]][0], 'blob': None if o is None else len(o), 'seconds': round(sec, 1)}
            if o is not None:
                trans[key[1]] = ('jpeg', o)
        elif kind == 'xzcheck':
            xz['reproduced'] = o == raw
            xz['check_seconds'] = round(sec, 1)
        else:
            xz['sample_cm' if kind == 'cm' else 'sample_lzma'] = len(o)
    if xzmode == 'auto' and methods['xzraw'] == 'cm':
        win = xz['sample_cm'] <= (1 - XZ_GAIN) * xz['sample_lzma']
        xz['decision'] = 'on' if win else 'off: cm does not beat lzma -9e by %d %% on the sample' % (XZ_GAIN * 100)
    on = xzmode == 'on' or (xzmode == 'auto' and xz.get('decision') in ('on', 'measure'))
    if on and xz.get('reproduced'):
        trans[corpus.XZRAW] = ('xz:%d:%d' % (corpus.XZRAW_PRESET, lzma.CHECK_CRC64), jsonl)
    else:
        if on:
            notes.append('xz transform asked for but lzma.compress does not reproduce the file here: stored')
        methods['xzraw'] = 'stored'
    del jsonl

    # the groups' streams and chunks
    streams, plans, tasks = {}, {}, []
    for g in corpus.GROUPS:
        cont = []
        for p in gs[g]:
            cont.append(trans[p][1] if p in trans else open(os.path.join(corpus.TAG, p), 'rb').read())
        s = b''.join(cont)
        streams[g] = s
        bounds = cut([len(c) for c in cont], corpus.CHUNK)
        plans[g] = bounds
        m = methods[g]
        for ci, (a, b) in enumerate(bounds):
            d = s[a:b]
            if m in ('lzma', 'cm'):
                tasks += [((g, ci), 'lzma', d, t) for t in range(ntries)]
            if m == 'cm':
                tasks.append(((g, ci), 'cm', d, (cfgs[g], g in PRIMED)))
    log('pack_e: %d tasks, %d jobs, methods %s' % (len(tasks), jobs, methods))
    res = run(tasks, jobs, log)
    best = {}
    for key, kind, a, o, sec in res:
        row = best.setdefault(key, {'tries': [], 'seconds': 0.0})
        row['seconds'] += sec
        row['tries'].append({'kind': kind, 'arg': a, 'bytes': len(o), 'seconds': round(sec, 1)})
        if 'z' not in row or len(o) < len(row['z']):
            row['z'], row['kind'], row['arg'] = o, kind, a
    if xz.get('decision') == 'measure' and corpus.XZRAW in trans:
        coded = sum(len(best[('xzraw', ci)]['z']) for ci in range(len(plans['xzraw'])))
        xz['content_coded'] = coded
        if coded >= len(raw):
            xz['decision'] = 'off: the content on lzma, %d B, does not beat the file, %d B' % (coded, len(raw))
            del trans[corpus.XZRAW]
            methods['xzraw'], streams['xzraw'], plans['xzraw'] = 'stored', raw, cut([len(raw)], corpus.CHUNK)
        else:
            xz['decision'] = 'on: the content on lzma, %d B, beats the file, %d B' % (coded, len(raw))
    del raw

    # manifest and chunks
    primer = corpus.primer_py()
    assert primer == primer0, 'the stage-4 tree changed while the pack ran'
    ppaths = []
    for dp, dns, fns in os.walk(corpus.STAGE4):
        dns.sort()
        ppaths += [os.path.relpath(os.path.join(dp, f), corpus.STAGE4).replace(os.sep, '/') for f in fns if f.endswith('.py')]
    ppaths.sort()
    lines = ['e 1', 'tree ' + corpus.TREE_ID]
    chunks, report, uses = [], {}, set()
    for g in corpus.GROUPS:
        s = streams[g]
        lines.append('group %s %d %s' % (g, len(s), hashlib.sha256(s).hexdigest()))
        rg = {'files': len(gs[g]), 'file_bytes': sum(meta[p][0] for p in gs[g]), 'content_bytes': len(s),
              'method': methods[g], 'cfg': cfgs.get(g), 'chunks': []}
        for ci, (a, b) in enumerate(plans[g]):
            d = s[a:b]
            if methods[g] == 'stored':
                z, kind, cfg, pz = d, 'stored', 0, '-'
            else:
                r = best[(g, ci)]
                z, kind = r['z'], r['kind']
                cfg = r['arg'][0] if kind == 'cm' else 0
                pz = 'py' if kind == 'cm' and g in PRIMED else '-'
                if len(z) >= len(d):
                    z, kind, cfg, pz = d, 'stored', 0, '-'
                if kind == 'lzma':
                    assert unlzma(z) == d, (g, ci)
            uses.add(kind)
            if pz == 'py':
                uses.add('primer')
            lines.append('chunk %s %d %s %d %d' % (kind, cfg, pz, len(d), len(z)))
            chunks.append(z)
            rg['chunks'].append({'decoded': len(d), 'coded': len(z), 'method': kind, 'cfg': cfg, 'primer': pz,
                                 'tries': best[(g, ci)]['tries'] if (g, ci) in best else [],
                                 'seconds': round(best[(g, ci)]['seconds'], 1) if (g, ci) in best else 0})
        rg['coded_bytes'] = sum(c['coded'] for c in rg['chunks'])
        report[g] = rg
        for p in gs[g]:
            size, x = meta[p]
            if p in trans:
                tr, c = trans[p]
                h = hashlib.sha256(open(os.path.join(corpus.TAG, p), 'rb').read()).hexdigest()
                lines.append('t %d %d %s %d %s %s' % (size, x, tr, len(c), h, p))
                uses.add(tr.split(':')[0])
            else:
                lines.append('%s %d %s' % ('x' if x else 'f', size, p))
    if 'primer' in uses:
        lines[2:2] = ['primer %d %s' % (len(primer), hashlib.sha256(primer).hexdigest())] + ['p ' + p for p in ppaths]
    mtext = ('\n'.join(lines) + '\n').encode('utf-8')
    mz = min((lzma_raw(mtext, t) for t in LZMA_TRIES[:ntries]), key=len)
    assert unlzma(mz) == mtext
    ata = len(mz).to_bytes(4, 'big') + mz + b''.join(chunks)
    epy, imports = make_e('cm' in uses, 'jpeg' in uses)
    payload = len(epy).to_bytes(4, 'big') + epy + ata
    for name, data in (('e.ata', ata), ('e.py', epy), ('payload.bin', payload), ('manifest.txt', mtext)):
        with open(os.path.join(out, name), 'wb') as f:
            f.write(data)
    pj = {
        'command': ' '.join(sys.argv), 'when': time.strftime('%Y-%m-%d %H:%M:%S'),
        'python': sys.version.split()[0], 'jobs': jobs, 'lzma_tries': LZMA_TRIES[:ntries],
        'lzma': 'raw LZMA2 (FORMAT_RAW), dict 2^26, preset 9|EXTREME, the smallest of the lzma_tries per chunk',
        'decoder_snapshots_sha256': snaps, 'have_cm': have_cm, 'have_jpeg': have_jpeg, 'methods': methods, 'cfg': cfgs, 'notes': notes, 'xz': xz,
        'jpeg': jpeg_rows, 'groups': report, 'methods_used': sorted(uses), 'e_py_imports': imports,
        'manifest_text_bytes': len(mtext), 'manifest_coded_bytes': len(mz), 'primer_files': len(ppaths) if any(
            c['primer'] == 'py' for r in report.values() for c in r['chunks']) else 0,
        'export': export, 'stage4_manifest': s4, 'primer_bytes': len(primer),
        'primer_sha256': hashlib.sha256(primer).hexdigest(),
        'e_py_bytes': len(epy), 'e_ata_bytes': len(ata), 'payload_bytes': len(payload),
        'payload_sha256': hashlib.sha256(payload).hexdigest(), 'seconds': round(time.time() - t0, 1),
    }
    with open(os.path.join(out, 'pack.json'), 'w') as f:
        json.dump(pj, f, indent=1)
    write_prov(os.path.join(out, 'pack.json'), pj)   # since 2026-11-08 (card 12): pack.prov.json, additive
    for g in corpus.GROUPS:
        r = report[g]
        log('%-7s %5d files %11d B content %11d B -> %10d B coded in %d chunks (%s)' % (
            g, r['files'], r['file_bytes'], r['content_bytes'], r['coded_bytes'], len(r['chunks']),
            ','.join(sorted({c['method'] for c in r['chunks']}))))
    log('manifest %d B -> %d B; e.py %d B; e.ata %d B; payload.bin %d B; %.1f s' % (
        len(mtext), len(mz), len(epy), len(ata), len(payload), time.time() - t0))


if __name__ == '__main__':
    main()
