# bootstrap/stage5: the container (e.py, e.ata, payload.bin)

Experiment of 2026-11-06 (DESIGN.md). Every number is MEASURED with its
command, ESTIMATE with its derivation, or RECORDED with its path.

## Files

- `pack_e.py`: our side. Tag export -> `OUT/e.ata`, `OUT/e.py`,
  `OUT/payload.bin`, `OUT/pack.json` (every number), `OUT/manifest.txt` (the
  manifest in clear), `OUT/pack.log`, `OUT/snap/` (the decoder texts as they
  were at the start of the run). OUT defaults to `bootstrap/build/stage5/`
  (stage5/corpus.py's BUILD). The pack of record is `bootstrap/build/stage5/cm2/`
  (paths.STAGE5_PACK since 2026-11-09): run_sections.py reads cm2/pack.json,
  and the payload of record is finish_e.py's cm2-final/. A run for the chain
  passes `--out bootstrap/build/stage5/cm2` (bootstrap/COOKBOOK.md).
- `e_template.py`: the template of e.py, the finder's program. pack_e.py drops
  its docstring and puts the decoder texts at the seams `# CM-DECODER` and
  `# JPEG-DECODER`, or nothing when no chunk or file needs them.
- `roundtrip_e.py PAYLOAD RUNDIR [--python EXE] [--jobs N]`: splits the
  payload the way the finder does, runs e.py into RUNDIR/out, compares
  with the export file by file (the path set, the bytes, the exec bit) and
  by `corpus.git_tree_id`, and writes RUNDIR/rt.json.
- `test_e_cm.py`: the cm and jpeg seams on a small sample (e.py assembled
  with both decoders, derive5's encoder against the unz e.py carries), and
  e.py's primer check, with a wrong primer too.
- `numbers_e.py PACKDIR:RTDIR ...`: prints the numbers below from
  pack.json and rt.json. `runs_e.sh SUFFIX`, the two lzma baselines with
  their round trips, left for the attic on 2026-11-09: it round-tripped the
  payload layout of 2026-11-06, before the ustar archive
  (bootstrap/ARCHIVE-INDEX-2026-11-09.md; `git show
  9f778903:bootstrap/stage5/runs_e.sh`).
- `finish_e.py PACKDIR [--out DIR] [--keep-text]` (2026-11-06, after the
  pack): the final e.py and payload from a pack. e.py is assembled again
  from `e_template.py` as it stands and the pack's `snap/` decoders
  (pack_e.make_e), the line `GIT = {}` is replaced by the release's commit
  and tag objects (read with git cat-file from the release repository that
  bootstrap/release.py resolves, ids re-derived and checked, the two named
  in finish.json's 'git_objects'; until 2026-12-02, commit e723c6ef, they
  were read from the files `git/<tag>.commit` and `.tag`; DESIGN.md, The
  task), the text is stripped by `strip_e.py` (no docstrings, no
  comments, no blank lines, one space an indent; the syntax tree equal to
  the original's without the docstrings), three comment lines are put at
  e.py's head (the only comment lines it carries: what it is, how to open
  the archive, how to run it), and `payload.bin` is written as an ustar
  archive (2026-11-07; until then a 4-byte length, e.py and e.ata): e.py the
  first member, e.ata the second, mode 0644, uid and gid 0, the mtime the
  release commit's committer time, two zero blocks at the end and no record
  padding, so the archive is reproducible byte for byte; `tar xf` or
  `python3 -m tarfile -e` opens it. DIR defaults to PACKDIR-final. So a
  template fixed after a pack reaches e.py without an encode, and
  roundtrip_e.py, which extracts the archive with tarfile as the finder
  would, tests the final payload.

## The layout

    payload.bin = ustar archive: member e.py (UTF-8 text) || member e.ata || two zero blocks
                  (since 2026-11-07; until then len(e.py) (4 B, big-endian) || e.py || e.ata)
    e.ata       = len(M) (4 B, big-endian) || M || chunk 0 || chunk 1 || ...
    M           = the manifest text, raw LZMA2

How the finder opens the payload: e.py's three head lines, which `head -c 1024
payload.bin` shows at byte 512, say it:

    tar xf payload.bin        # or, with Python alone:  python3 -m tarfile -e payload.bin

"Raw LZMA2" means `lzma.FORMAT_RAW` with one `FILTER_LZMA2` filter. The
decoder needs only the dict size (2^26), because LZMA2 carries lc/lp/pb in
its own chunk headers. So pack_e.py can try several lc/lp/pb sets per chunk
(`LZMA_TRIES`, four sets, preset 9|EXTREME) and keep the smallest at no cost
to e.py. This saves the xz container's ~60 B per chunk. Raw LZMA2 has no
check of its own; the decoded lengths and the group sha256 below are the
check.

The manifest is UTF-8 lines, one record per line; a path is always the
last field, so a path may hold anything but a newline:

    e 1                                  format version
    tree <40 hex>                        git tree id of the tag
    primer <len> <sha256>                only when a chunk primes on the stage-4 .py files
    p <path>                             the primer's files, in order (stage-4 tree paths)
    group <name> <content len> <sha256>  then this group's chunks and files:
    chunk <method> <cfg> <primer:py|-> <decoded len> <coded len>
    f <size> <path>                      a plain file
    x <size> <path>                      a plain file with the exec bit
    t <size> <exec 0|1> <transform> <content len> <sha256 of the file> <path>

A group's content is its files' contents in manifest (path) order, with no
table inside the stream. A file's content is its bytes. For a `t` line it is
the transformed bytes instead: `jpeg` is the recoder's blob, and `xz:9:4`
(preset 9, check 4 = CRC64) is the JSONL inside the .xz. The group is cut
into chunks of at most `corpus.CHUNK` (16 MiB since the cm pack of
2026-11-06; 8 MiB in the lzma baselines below). The cuts are as even as
possible and fall on a file end when one is within CHUNK/8 of the even cut.
The chunks are in e.ata in manifest order.

The primer's paths are listed in the manifest; e.py does not walk the tree.
The stage-4 driver makes `env/` inside the stage-4 tree, so a walk over that
tree on the finder's side would pick up the venv's .py files and the primer
would not match. The list costs little inside the lzma'd manifest.

## The CLI

    python3 e.py OUT [--stage4 DIR] [--jobs N] [--ata FILE]

- Python 3.11 or newer; e.py says so and stops on an older one. It uses
  only the stdlib: e.py's imports are hashlib, lzma, multiprocessing, os and
  sys, plus zlib when the jpeg decoder is inlined. pack_e.py checks the set
  against `sys.stdlib_module_names` and records it in pack.json.
- Without `--ata` it reads `e.ata` from the folder that holds e.py.
- It refuses OUT if OUT exists and is not an empty folder. It refuses
  any path (in the files or in the primer list) that is absolute, holds
  `..`, `\`, NUL, or an empty component. This check runs while the manifest
  is parsed, before anything is written.
- `--stage4 DIR` is the stage-4 tree (d.py's output folder). It is needed
  only when a chunk primes on it. e.py reads the listed .py files, checks
  their length and sha256 against the manifest, and refuses to start
  otherwise.
- `--jobs N` (default min(4, cpu_count)) is the number of worker processes.
  Each task (a chunk's decode, largest first; then a file's transform: jpeg
  decode, or for xz `lzma.compress` with the recorded preset and check) runs
  in its own `multiprocessing.Process` and hands its result back through a
  file under OUT.tmp, never through a pipe; an error inside a worker comes
  back as a string and stops e.py with the chunk named, and the other
  workers are ended (2026-11-06: the earlier `multiprocessing.Pool` version
  hung in 2 of 8 runs on a corrupted lzma chunk with stdout piped;
  the process-per-task runner failed loudly in 8 of 8).
  `--jobs 1` runs everything in one process.
- Checks. Every chunk's decoded length must match, or e.py stops and
  writes nothing. Every group's sha256 is checked; a mismatch is reported
  and the files are written anyway. Every transformed file's sha256 is
  checked; a mismatch is reported and the content-equal file is written. A
  transform that raises an error is reported and its file is not written.
  At the end e.py computes the git tree id of OUT (corpus.git_tree_id's
  rule, inlined) and prints `tree id OK <id>` or `tree id MISMATCH`, then
  the mismatched groups and files, and a last line with files, bytes and
  seconds. The exit code is 0 only if everything matched.
- The clone (since 2026-11-06 evening; `--no-git` leaves it out). When e.py
  carries the release's commit and tag objects (finish_e.py puts them in),
  the tree-id pass also writes `OUT/.git`: every blob and tree as a loose
  zlib object under `objects/xx/`, the commit and the tag object, `HEAD`
  detached at the commit, `refs/tags/<tag>` at the tag object, `shallow`
  naming the commit when it has a parent, a `config` (format 0, filemode,
  not bare), a `description`, and a version-2 `index` built from the
  written files' stat data and blob ids. The commit's and the tag's ids
  are re-derived from their bytes and compared with the ones e.py carries;
  a mismatch is printed and fails the exit code. e.py prints `git: N
  objects written; commit <id> OK; tag <name> <id> OK; HEAD detached at the
  commit, shallow`. roundtrip_e.py then runs `git fsck`, `git status
  --porcelain`, `rev-parse HEAD`, `describe --tags --exact-match`,
  `cat-file -t <tag>`, `--is-shallow-repository` and `rev-parse HEAD^{tree}`
  on OUT and records them in rt.json (`git.ok` when all agree).

## How cm and jpeg plug in

- cm: when `cm/dec_e.py` and `cm/derive5.py` both exist and `--lzma-only`
  is not given, the groups that `METHODS` (top of pack_e.py) puts on 'cm'
  are coded by `derive5.make_encoder(dec_e.py)(data, L, cfg)`. The cfg per
  group comes from `CFG`. L is `corpus.primer_py()` for the groups in
  `PRIMED`, else b''. Every cm chunk is also coded by the lzma tries, and
  the smaller result travels. The e.py of such a payload carries dec_e.py's
  text between `# BEGIN DECODER` and `# END DECODER`, without the
  `# CODER` / `# /CODER` lines. A chunk calls `unz(z, L, cfg)` on its coded
  bytes as the encoder returned them, and e.py checks the length.
  Without the two files, a cm group goes on lzma and pack.json's `notes`
  says so.
- xzraw (overnight-ALL/results.jsonl.xz). With `--xz auto` (the default)
  and the group on cm, pack_e.py applies DESIGN.md's rule: the transform is
  used if cm beats lzma -9e by 20 % on the first MiB of the JSONL. With the
  group on lzma, the JSONL is coded and kept only if it codes smaller than
  the file. `--xz on/off` forces the choice. The transform is used only if
  `lzma.compress(jsonl, preset 9, CRC64)` gives the file back here.
- jpeg: when `codecs/jpeg_recode.py` exists and `--no-jpeg` is not given,
  each jpg goes through `encode`. A file stays plain if `encode` raises
  `NotReproducible` or the module's own `decode` does not give the bytes
  back. The module's text is inlined: the block between `# BEGIN DECODER` /
  `# END DECODER` if it has those markers, else the whole file without its
  docstring.
- What pack_e.py asserts about every inlined text: no top-level statement
  touches `__name__` or `argv`, so the text has no main of its own; and it
  redefines no top-level name of the template or of the other inlined
  text. Top-level table building is allowed: jpeg_recode.py has a top-level
  `for` loop. It runs in every worker at import, so it must stay cheap.
- Snapshots: pack_e.py copies dec_e.py, derive5.py and jpeg_recode.py into
  `OUT/snap/` when it starts, and both encodes and inlines from those
  copies. The sha256 of each is in pack.json.

## The numbers (MEASURED 2026-11-06)

Commands, from the worktree root with PYTHONPATH=src:. and
env/bin/python (3.15t): `sh bootstrap/stage5/runs_e.sh v2`
(the first two rows; the script is in the attic since 2026-11-09, its
four pack_e.py and roundtrip_e.py lines in git at 9f778903), then `bootstrap/stage5/pack_e.py --lzma-only --jobs 3 --out bootstrap/build/stage5/lzma-jpeg2`
and `bootstrap/stage5/roundtrip_e.py bootstrap/build/stage5/lzma-jpeg2/payload.bin bootstrap/build/stage5/rt-lzma-jpeg2 --jobs 4`.
The table is printed by `numbers_e.py base-lzma:rt-base-lzma-v2 base-lzma-xz:rt-base-lzma-xz-v2 lzma-jpeg2:rt-lzma-jpeg2`.
pack used --jobs 3; e.py used --jobs 4 and the venv python.

| run | payload.bin B | e.py B | manifest B (text -> coded) | pack s | e.py s | tree id |
|---|---|---|---|---|---|---|
| base-lzma: `--lzma-only --no-jpeg --xz off` | 13,740,182 | 8,191 | 92,635 -> 17,865 | 24.3 | 0.7 | OK, 1,861/1,861 files equal |
| base-lzma-xz: `--lzma-only --no-jpeg` (xz auto: on) | **13,542,316** | 8,191 | 92,836 -> 17,950 | 42.9 | 5.3 | OK, 1,861/1,861 |
| lzma-jpeg2: `--lzma-only` (jpeg_recode as of 19:2x) | 12,982,490 | 30,115 | 93,311 -> 18,213 | 65.6 | 9.9 | OK, 1,861/1,861 |

Coded bytes per group (base-lzma-xz, the baseline a cm run must beat):

| group | files | file B | content B | coded B | chunks |
|---|---|---|---|---|---|
| xzraw | 1 | 1,634,252 | 33,961,964 | 1,436,301 | 5 lzma |
| jpg | 6 | 2,817,421 | 2,817,421 | 2,806,389 | 1 lzma |
| png | 3 | 1,021,067 | 1,021,067 | 991,773 | 1 lzma |
| stored | 6 | 444,198 | 444,198 | 376,325 | 1 lzma |
| py | 1,194 | 18,303,851 | 18,303,851 | 3,717,544 | 3 lzma |
| md | 370 | 13,205,174 | 13,205,174 | 3,403,108 | 2 lzma |
| json | 176 | 12,772,315 | 12,772,315 | 602,671 | 2 lzma |
| text | 105 | 839,184 | 839,184 | 182,056 | 1 lzma |

- xz transform on lzma: 1,436,301 B, against 1,634,252 B for the file
  stored (-197,951 B, MEASURED, rows 1 and 2). lzma.compress(preset 9,
  CRC64) reproduced the file here, in 4.6 s.
- jpeg (lzma-jpeg2): the six jpgs go from 2,817,421 B to 2,224,376 B of
  blobs, stored. That is -582,013 B against lzma on the files. e.py is
  +21,924 B for the inlined recoder. In an earlier version of jpeg_recode.py
  the blobs were 2,205,127 B (lzma-jpeg/pack.json); that run's e.py was
  assembled from a later version and failed in the decode, which is why the
  snapshots exist.
- The 8 MiB cap against one stream: the whole tree as tar.xz -9e is
  13,417,196 B (RECORDED, DESIGN.md). base-lzma, with the same contents
  (no transforms), is 13,740,182 B (MEASURED). The difference, +322,986 B,
  is the cost of the cap, the per-chunk restarts and the manifest, all
  under lzma. The cap is meant for cm, and lzma decodes all 51 MB in under a
  second, so a looser cap for the lzma chunks is the obvious knob. It was not
  measured.
- Python floor: `/usr/bin/python3` is 3.9.6. e.py stops with
  "e.py needs Python 3.11 or newer; this is 3.9" (MEASURED,
  `/usr/bin/python3 bootstrap/build/stage5/rt-base-lzma/e.py bootstrap/build/stage5/rt-py39/out`).
  The floor comes from the cm decoder (`int.from_bytes(z[:4])` without a
  byteorder argument is 3.11+). The template alone passes 'big' explicitly.
  Every round trip above ran on the venv's 3.15t.
- Pages, ESTIMATE: payload / bytes a page, using the planner rows RECORDED
  in DESIGN.md. base-lzma-xz at 13,542,316 B: 11.0 pages at
  c2-cmy8-r0850 q 0.5 (1,231,023 B a page), 7.8 pages at q 0.7 (1,725,972).
  lzma-jpeg2 at 12,982,490 B: 10.5 and 7.5.
- cm and jpeg seams on a small sample (`test_e_cm.py --group md --bytes 16384 --cfg 1 --jpeg .../sheet-h-detail-1200dpi.jpg`,
  log bootstrap/build/stage5/logs/test-e-cm.log). md 16,384 B at cfg 1,
  cold, coded to 5,681 B; the encode took 6.3 s and e.py's unz 6.4 s; the
  round trip was OK. e.py with both decoders was 35,070 B. The jpeg file,
  117,253 B, became a 93,023 B blob; the round trip through e.py's decode
  was OK.
- Primed cm through e.py (`test_e_cm.py --group py --bytes 8192 --cfg 0 --primer --jpeg ...`,
  log logs/test-e-cm-primer.log). e.py's e_primer read the 125 listed
  stage-4 .py files (1,741,778 B) and its result equals
  corpus.primer_py(). It refused a wrong sha256 and a list one path short.
  py 8,192 B at cfg 0, primed, coded to 2,158 B; the encode took 456.7 s
  and e.py's unz 459.9 s, nearly all of it running the 1.7 MB primer
  through the model; the round trip was OK. So every py chunk pays about
  7.6 min of priming before its own bytes (ESTIMATE: 1,741,778 B / 456.7 s
  is about 3.8 KB/s on this shared machine). The jpeg leg of that run
  FAILED (e.py and the encoder read different versions of jpeg_recode.py,
  as in lzma-jpeg above). With the test on snapshots too
  (`--group md --bytes 4096 --cfg 1 --jpeg ...`, log logs/test-e-cm-2.log)
  the jpeg round trip was OK: 117,253 B to an 88,898 B blob, a 10.2 s
  encode and a 5.2 s decode in e.py. e.py with both decoders was then
  46,643 B. In the same run, md 4,096 B at cfg 1 went to 1,678 B, OK.
