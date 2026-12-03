"""report.py -- turns bootstrap/build/stage5/measure.json into bootstrap/stage5/MEASURE.md.
Run: PYTHONPATH=src:. env/bin/python bootstrap/stage5/measure/report.py (after measure.py)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import corpus  # noqa: E402

R = json.load(open(os.path.join(corpus.BUILD, 'measure.json')))
OUT = os.path.join(corpus.ROOT, 'bootstrap', 'stage5', 'MEASURE.md')
CMD = 'PYTHONPATH=src:. env/bin/python bootstrap/stage5/measure/measure.py'
gs = corpus.groups()
nfiles = {g: len(gs[g]) for g in corpus.GROUPS}


def f(n):
    return f'{n:,d}'


def pct(a, b):
    return f'{100 * a / b:.1f}%'


L = []
w = L.append
w('# MEASURE: compression baselines of the stage-5 corpus (2026-11-06)\n')
w('Every number is MEASURED. Producer of all tables: `' + CMD + '` (raw results in')
w('bootstrap/build/stage5/measure.json, log in bootstrap/build/stage5/logs/measure.log), turned into')
w('this file by `PYTHONPATH=src:. env/bin/python bootstrap/stage5/measure/report.py`.')
w('lzma is `lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)` (XZ container, CRC64, Python 3.15t),')
w('a group is `corpus.group_bytes(G)` (path order, xzraw = the JSONL inside the .xz), a sample is')
w('`corpus.sample(G)` (first 1 MiB of that content). Ratio = lzma / raw.\n')

w('## 1. Groups (MEASURED)\n')
w('| group | files | raw B | lzma -9e B | ratio | sample raw B | sample lzma -9e B | sample ratio |')
w('|---|---|---|---|---|---|---|---|')
tr = tl = 0
for g in corpus.GROUPS:
    a, s = R['group'][g], R['sample'][g]
    tr += a['raw']
    tl += a['lzma']
    w(f"| {g} | {nfiles[g]} | {f(a['raw'])} | {f(a['lzma'])} | {pct(a['lzma'], a['raw'])} | "
      f"{f(s['raw'])} | {f(s['lzma'])} | {pct(s['lzma'], s['raw'])} |")
w(f'| total (content) | {sum(nfiles.values())} | {f(tr)} | {f(tl)} | {pct(tl, tr)} | | | |')
w('')
w('Note: xzraw raw B is the decoded JSONL (the file on disk is 1,634,252 B); the total is of group')
w('content, not of tree bytes. Each group is compressed as one stream; the sum of the per-group')
w('lzma sizes is the all-lzma baseline of the design (before the manifest).')
w('')
w('Seconds of the lzma -9e encode (MEASURED, five encodes ran at once, so wall times are inflated):')
w('')
w('| group | full secs | sample secs |')
w('|---|---|---|')
for g in corpus.GROUPS:
    w(f"| {g} | {R['group'][g]['secs']:.1f} | {R['sample'][g]['secs']:.2f} |")
w('')

sp = R['speed']['xzraw']
w('## 2. lzma decompression speed (MEASURED)\n')
w(f'Biggest group = xzraw ({f(sp["raw"])} B decoded, coded {f(sp["lzma"])} B at -9e). Best of 3')
w('`lzma.decompress` runs, one core, other measurements running concurrently:\n')
w('| what | secs | MB/s of output |')
w('|---|---|---|')
w(f'| lzma.decompress, xzraw | {sp["secs"]:.3f} | {sp["MBps"]:.1f} |')
w('')

w('## 3. The 20 largest files (MEASURED)\n')
w('Size = bytes on disk in the tag export (so overnight-ALL is its .xz, 1.6 MB); lzma = that file\'s own bytes at -9e.\n')
w('| # | path | group | size B | lzma -9e B | ratio |')
w('|---|---|---|---|---|---|')
for i, r in enumerate(R['top']['top20'], 1):
    w(f"| {i} | {r['path']} | {r['group']} | {f(r['size'])} | {f(r['lzma'])} | {pct(r['lzma'], r['size'])} |")
tsz = sum(r['size'] for r in R['top']['top20'])
tlz = sum(r['lzma'] for r in R['top']['top20'])
w(f'| | sum of the 20 | | {f(tsz)} | {f(tlz)} | {pct(tlz, tsz)} |')
w('')

m = R['manifest']['paths']
w('## 4. The path list: the manifest\'s cost (MEASURED)\n')
w(f'All {f(m["files"])} files, sorted as `corpus.files()`. "paths" = the paths joined by newline;')
w('"path+size+group+exec" = one line `path TAB size TAB group [TAB x]` per file (the design\'s manifest')
w('fields without the sha256s, chunk table and tree id).\n')
w('| form | raw B | lzma -9e B |')
w('|---|---|---|')
w(f"| paths only | {f(m['paths_raw'])} | {f(m['paths_lzma'])} |")
w(f"| path+size+group+exec | {f(m['full_raw'])} | {f(m['full_lzma'])} |")
w('')

sp_ = R['special']['special']
w('## 5. Empty files and exec-bit files (MEASURED)\n')
w('| kind | count | bytes |')
w('|---|---|---|')
w(f"| all files | {f(sp_['total_files'])} | {f(sp_['total_bytes'])} |")
w(f"| empty | {sp_['empty_count']} | {sp_['empty_bytes']} |")
w(f"| exec bit | {sp_['exec_count']} | {f(sp_['exec_bytes'])} |")
w('')
w('Exec-bit paths: ' + ', '.join(f'`{p}`' for p in sp_['exec_paths']) + '\n')

o = R['overlap']['overlap']
w('## 6. Overlap with the stage-4 tree: what the prose costs (MEASURED)\n')
w('Stage-4 list = bootstrap/build/stage4/d.ata.files (' + str(o['s4_list']) + ' paths); "common" = paths that')
w('are also in the tag export; whole = the tag\'s bytes, stripped = bootstrap/build/stage4/tree/ bytes')
w('(docstrings and comments stripped), each concatenated in path order and compressed as one stream.\n')
w('| item | value |')
w('|---|---|')
w(f"| stage-4 paths in the list | {o['s4_list']} |")
w(f"| of them also in the tag | {o['common']} ({o['common_py']} .py) |")
w(f"| of them not in the tag | {len(o['only_stage4'])}" + (': ' + ', '.join(f'`{p}`' for p in o['only_stage4']) if o['only_stage4'] else '') + ' |')
w(f"| common non-.py files | {', '.join(f'`{p}`' for p in o['common_non_py']) or 'none'} |")
w(f"| common files byte-identical in both trees | {o['identical_files']} |")
w(f"| the {o['common_py']} common .py, raw in the tag | {f(o['common_py_raw_tag'])} B = {pct(o['common_py_raw_tag'], o['py_group_raw'])} of the py group ({f(o['py_group_raw'])} B) |")
w(f"| all {o['common']} common files, whole, raw | {f(o['common_whole_raw'])} B |")
w(f"| all {o['common']} common files, whole, lzma -9e | {f(o['common_whole_lzma'])} B |")
w(f"| same files, stage-4 stripped, raw | {f(o['common_stripped_raw'])} B |")
w(f"| same files, stage-4 stripped, lzma -9e | {f(o['common_stripped_lzma'])} B |")
w(f"| prose's raw bytes | {f(o['common_whole_raw'] - o['common_stripped_raw'])} B |")
w(f"| prose's lzma -9e cost (whole minus stripped) | {f(o['common_whole_lzma'] - o['common_stripped_lzma'])} B |")
w('')
w('Whole-minus-stripped is a difference of two separate streams, an upper-level picture of what the')
w('prose adds, not the cost of the prose coded after the stripped text.\n')
w('## Not done\n')
w('- No cm/PPM numbers (that is the lab\'s task); no xz CLI numbers; no multi-threaded or')
w('  dictionary-size variants of lzma (preset 9e dictionary is 64 MiB, so group streams over 64 MiB would')
w('  see the whole content anyway, the largest group is the 34 MB JSONL).')
open(OUT, 'w').write('\n'.join(L) + '\n')
print('wrote', OUT)
