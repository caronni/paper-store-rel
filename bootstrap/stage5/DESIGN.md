# bootstrap/stage5: the release tag on paper, minimal pages (experiment, 2026-11-06)

This is the owner's experiment of 2026-11-06
("go full hog, the outcome is minimal number of pages"). Every number in
this directory is MEASURED with its command, ESTIMATE with its derivation,
or RECORDED with its path.

## The task

Stage 5 is the print of paper-store-rel at the release's tag, which the
tools read from git when they run (bootstrap/release.py): the newest
annotated tag release-N-export that HEAD reaches, in the checkout that
holds bootstrap/, and when that checkout has none, in the public
repository's clone at ~/src/<REPO> (REPO is release.json's one field,
paper-store-rel). So a checkout of the public repository at its tag packs
its own tag (the owner, 2026-12-02: "will release-2-export be able to
regenerate stage-1 - stage-5 in its main if the commit id are read out at
runtime? they don't need to optimize, they can use what we worked out
now."; commit e723c6ef). For release 2 the tag is release-2-export. From
2026-11-08 to 2026-12-02 bootstrap/release.json spelled the ids and the
tag's two raw objects were kept under stage5/git/; on 2026-12-01 they were
written by hand for the run of that day (commit 0e167372). The figures
here are those of the run of 2026-12-01 (README.md, State):
that day's export had 2,879 files, 64,038,146 B, 38 with the exec bit, no
symlinks, 24 empty files (MEASURED, build/stage5/tag.json; no symlinks
from export_tag.py's "0 links", build/extreme/logs/r2-stage5-export_tag.log).
Release 2 carries these documents themselves, so its tree is not the tree
of that run, and a generation on release 2 prints release 2's own commit
id in the stage 4 and stage 5 headers and gives stage 5 sizes of its own;
stages 1 to 3 and stage 4's payload are the same bytes (stage 4's payload
does not depend on the commit, as the remake of stage 4 and a trial in a
release checkout showed on 2026-12-02, both with the payload
cd3f4290c796; stage4/README.md and README.md, The task), and stage 5's pages are generated on
the rows the owner set on 2026-12-02 (README.md, Pages). Release 1's tag
was `release-1-export` (commit 9c906f86, tree id
27235d0d48229102e520c64f394635be9c2da9c5; 1,861 files, 51,037,462 B, 18
with the exec bit, no symlinks, 15 empty files). The finder holds
everything stages 1-4 delivered: a.py, b.py, c.py, d.py and the stage-4
tree (142 files, 1,788,147 B for release 2, build/stage4/stage4.json,
and 134 files, 1,799,767 B for release 1; in both, holo3's receiver and the
analyzer at the same commit with docstrings and comments stripped, since
2026-12-01 the analyzer light, that is the files the commands ladder,
export-facts, union-base, close and merge-facts need, stage4/README.md; the
six LDPC tables in the eight-key form, requirements.txt, LICENSE,
stage-4-readme.md, stage-4-driver.py), a Python 3.11+ with the venv the driver built (numpy
etc.), and holo3, which reads the stage-5 pages into one payload file.
Stage 5 restores the tag's tree byte for byte from that payload; the check
is the git tree id, computed by the finder's program over the restored
tree. The objective is the number of pages at a holo row; the payload's
bytes are what we control.

The tag's export is at bootstrap/build/stage5/tag/ (gitignored); the
stage-4 tree at bootstrap/build/stage4/tree/ (make_d_ata.py, run here).
Python: env/bin/python (3.15t), PYTHONPATH=src:.
from the worktree root.

## What the corpus is (MEASURED 2026-11-06, xz -9e on each group concatenated)

Release 1's tree, tag `release-1-export`; not measured for release 2.
The groups by files and bytes of the tree of the run of 2026-12-01, as its
pack cut them, are in README.md, The result.

| group | files | raw B | xz -9e B | note |
|---|---|---|---|---|
| py | 1,194 | 18,303,851 | 3,575,764 | 124 of them are the stage-4 tree's .py files with their prose (2,610,649 B); the stage-4 tree's other 8 files (LICENSE, requirements.txt, the six LDPC tables) sit in the text and json groups |
| md | 370 | 13,205,174 | 3,309,344 | prose, tables; HOLO1-MAP.md 1.2 MB, HOLO2-MAP.md 0.85 MB |
| json + jsonl | 176 | 12,772,315 | 610,504 | QUALIFICATION.json 2.84 MB and QUALIFICATION-UNION.json 2.52 MB are near-duplicates |
| text | 105 | 839,184 | 182,792 | txt log patch sh c svg ps toml tsv html done err load pbm, no-extension files |
| jpg | 6 | 2,817,421 | 2,808,464 | all baseline (SOF0), 8-bit, 3 components 4:2:0, 4 DHT 2 DQT; one has DRI 32 and APP1/APP13 |
| png | 3 | 1,021,067 | 992,764 | bootstrap-stages 4168x1513 palette filters all 0 (zlib hdr 78da); sheet-g 700x1025 RGB (789c); qr-toy-comparison 1400x920 grey (7801, reproduced by zlib level 1) |
| xz | 5 | 1,789,000 | 1,789,148 | overnight-ALL (1,634,252 B, 33,961,964 B of JSONL inside, 28,763 lines) is reproduced byte-exactly by lzma.compress(preset=9, check=CRC64); the four small ones (154,748 B) are not |
| torrent | 2 | 289,450 | 221,700 | bencoded; SHA-1 piece strings |

Duplicates: 13 groups, 28 redundant files, 115,866 B (the six LDPC tables
appear under src/holo/core/ldpc/data and src/holo/receiver/lib/ldpc_data).
Long-range near-duplicates (xz -9e, MEASURED): QUALIFICATION.json 108,012 B
and QUALIFICATION-UNION.json 71,388 B alone, 121,632 B together; HOLO1-MAP.md
276,276 B and HOLO2-MAP.md 207,412 B alone, 462,572 B together. The whole
tree as tar.xz -9e: 13,417,196 B. The tree id computed by corpus.git_tree_id
over the export equals git's (MEASURED 2026-11-06).

Planner (holo.cli capacity, A4-4mm, p120, MEASURED 2026-11-06), bytes a page:

| row | q 0.5 | q 0.7 |
|---|---|---|
| c2-cmy8-r0700@53x37 | 997,023 | 1,397,892 |
| c2-cmy8-r0775x0850x0700@53x37 | 1,111,074 | 1,558,043 |
| c2-cmy8-r0850@53x37 | 1,231,023 | 1,725,972 |
| c2-cmy8-r0547@53x37 | 763,023 | 1,069,812 |
| c2-cmy-r0850@53x37 (the M281 family) | 818,145 | 1,148,111 |

## The design

One payload, an ustar archive (the owner's ruling of 2026-11-07 after the
first round trip through paper; until then a 4-byte length, e.py's text
and e.ata, split by a one-liner the finder had to be told): `e.py` is its
first member, with three comment lines at its head that say what it is,
how to open the archive (`tar xf payload.bin`, or with Python alone
`python3 -m tarfile -e payload.bin`) and how to run it; `e.ata` is the
second and last member. `head payload.bin` shows the three lines at byte
512; Python's standard library reads the format, so no tar binary and no
printed split line are needed. The headers are fixed (mode 0644, uid and
gid 0, the release commit's time), the archive costs about 3 KB. The finder
opens it beside the stage-4 tree and runs `python3 e.py OUT --stage4 DIR
[--jobs N]`. e.py is pure Python 3.11+, stdlib only (os, sys, lzma, zlib,
hashlib, multiprocessing); no numpy, so it runs before the venv exists.

e.ata:

| field | what |
|---|---|
| manifest | lzma-compressed text: the tree id; every file's path, size, group and (for jpg/png/xz) its transform and its sha256; the exec-bit paths; the groups' chunks with their method, cfg, primer sha256 and coded lengths; the sha256 of the whole decoded content |
| chunks | the coded bytes, one after another in manifest order |

Methods per chunk: `cm` (the context-mixing decoder `unz(z, L, cfg)`
below), `lzma` (stdlib), `stored`. Per file transforms: `jpeg` (coefficient
recoding, byte-exact), `xz` (the content coded raw, re-made with lzma
preset 9 / CRC64 and checked against the recorded sha256; a mismatch is
reported and the content-equal file written).

Groups and the rule (corpus.py is the one implementation):

1. `xzraw`: overnight-ALL/results.jsonl.xz as its 33,961,964 B of JSONL,
   coded by `cm` with the json cfg if that beats lzma -9e by 20 % or more on
   the sample, else the file is `stored` as is. The four small .xz are stored.
2. `jpg`: each *.jpg through jpeg_recode (fallback: stored).
3. `png`: stored. Decided 2026-11-06 after the probe: of the three, only
   qr-toy-comparison.png (123,076 B) has a deflate stream that classic zlib
   1.2.12 reproduces (level 1); bootstrap-stages.png and sheet-g (897,991 B)
   reproduce under no zlib level, strategy, memLevel or window tried, under
   Apple's python 3.9 and the venv's 3.15 alike (both zlib 1.2.12), so a
   pixel recoding could not give their bytes back, and the one file it
   could gain on would not pay for its decoder's text. (The group is coded
   by lzma with the stored group: the headers and palette compress a little.)
4. `stored`: *.torrent, the four small *.xz (the xz CLI 5.8.4 at -9
   reproduces them, Python's lzma 3.15 does not: a version-bound container,
   154,748 B, not worth the dependency), anything not matched below. The
   group travels as one lzma chunk.
5. `py`: *.py, in path order, `cm` with the py cfg, primed on the stage-4
   tree's .py files (in path order: 133 files, 1,727,237 B in the run of
   2026-12-01; 1,741,778 B in release 1's of 2026-11-07; sha256 in the
   manifest; e.py refuses to run without that primer).
6. `md`: *.md, `cm` with the md cfg.
7. `json`: *.json and *.jsonl, `cm` with the json cfg (or lzma if lzma wins
   on the group's sample; measured, not assumed).
8. `text`: everything else (text-like), `cm` with the base cfg.

A text group's content is its files' bytes concatenated in path order (the
manifest holds the sizes; no table inside the stream). A group is cut into
chunks of at most 16 MiB (corpus.CHUNK; 8 MiB in the lzma baselines of
2026-11-06) so the finder decodes them in parallel; every chunk starts cold
except py's, which prime on the stage-4 set. Empty files are in the
manifest with size 0.

The CM: one decoder text, the stage-4 union-7p model (bootstrap/stage4/
d_decoder.py, DECODER.md) generalised to `def unz(z, L, cfg):` with L the
primer bytes and cfg an int selecting the model's variant; the encoder is
derived mechanically from that text (bootstrap/r3/arch/derive.py's mould,
the stage-5 copy derive5.py knows the new HEAD/BUF/RET). cfg bits, to be
measured arm by arm on the group samples: the Python token/bracket/string
contexts on or off (the string-flag fold hurts prose: strong2-contexts lab,
+0.63 % on md1M), a key-aware context for JSON (the hash of the current
key with the position inside its value, and the previous value of that key
at that position), word-position contexts for prose. The lab measures each
arm on the group's sample: coded size against the union-7p baseline and
against lzma -9e, round trip on 64 KiB, encode seconds.

Verification by e.py: every chunk's decoded length; the sha256 of every
group's decoded content; the jpg/xz files' sha256 after their inverse
transform (a mismatch is reported and the content-equal file is written
anyway); the git tree id of the restored tree (blob and tree objects hashed
with hashlib, modes 100644/100755) against the manifest's.

What the finder ends with (the owner, 2026-11-06 evening: "when the
recipient is done, they expect to have this, like a shallow git clone"): a
shallow clone of paper-store-rel at the tag. e.py writes `.git` beside the
files: every blob and tree as a loose object (zlib, `objects/xx/...`), the
commit object and the annotated tag object exactly as the public
repository holds them (read from the release repository with git
cat-file, until 2026-12-02 the files bootstrap/stage5/git/<tag>.commit
and .tag; put into e.py by finish_e.py;
their ids are re-derived and checked: in the run of 2026-12-01 the commit
object was 320 B and the tag object 224 B; for release 1 commit
9c906f86..., 333 B, and tag ea9b1477..., 297 B), `HEAD` detached at the
commit, `refs/tags/<tag>` at the tag object, `shallow` naming the commit
(its parent is not carried, 93696278... for release 1, as in
`git clone --depth 1`), a config, and a version-2
index with the written files' stat data so that `git status` is clean at
once. No packfile; `git gc` makes one. MEASURED 2026-11-06 on the lzma
baseline through roundtrip_e.py: `git fsck` clean, `git status --porcelain`
empty, HEAD 9c906f86, `git describe --tags --exact-match` release-1-export,
the tag an annotated tag object ea9b1477, `--is-shallow-repository` true,
HEAD's tree 27235d0d. MEASURED 2026-12-01 on the cm payload of the run
of that day through roundtrip_e.py (build/stage5/rt-cm2-final/rt.json):
`git fsck` clean, `git status --porcelain` empty, HEAD the export's
commit, `git describe --tags --exact-match` release-2-export, the tag an
annotated tag object, `--is-shallow-repository` true, HEAD's tree the
export's.

Our side: pack_e.py builds e.ata and the payload from the tag export; the
encoders run in a multiprocessing pool, one chunk each (about 1.4-1.8 GB
per CM instance); the round trip is e.py itself on the payload into a fresh
folder, compared file by file with the export and by tree id; then
holo.cli capacity gives the pages per row. Heavy runs go to the background
with a log under bootstrap/build/stage5/.

## Interfaces (so the parts meet)

- `bootstrap/stage5/corpus.py`: `TAG`, `STAGE4`, `files()` (path, size,
  exec) from the export, `group_of(path)`, `groups()` -> dict name ->
  [paths], `sample(name, nbytes)` -> the first nbytes of the group's
  content, `primer_py()` -> the stage-4 .py bytes in path order.
- `bootstrap/stage5/cm/dec_e.py`: the decoder text with the seams
  `# BEGIN DECODER` / `# END DECODER`, `def unz(z, L, cfg):`, the BUF line
  `b = bytearray(8) + L + bytearray(n)`, the RET line
  `return bytes(b[8 + len(L):])`, the `# CODER` block as in d_decoder.py.
  `bootstrap/stage5/cm/derive5.py`: `make_encoder(dec_path) -> enc(data, L, cfg)`.
  `bootstrap/stage5/cm/lab.py`: `screen|quick|measure DEC --group G [--bytes N] [--cfg C] [--primer]`,
  rows to `bootstrap/stage5/cm/results.jsonl`.
- `bootstrap/stage5/codecs/jpeg_recode.py`: `encode(jpeg_bytes) -> blob`,
  `decode(blob) -> jpeg_bytes`; `encode` raises `NotReproducible` when its
  own decode would not give the bytes back. Pure Python, stdlib only.
- `bootstrap/stage5/pack_e.py` and `e_template.py` -> `bootstrap/build/stage5/<run>/e.py`,
  `e.ata`, `payload.bin`, `pack.json` (every number); `finish_e.py` ->
  `<run>-final/`: e.py re-assembled from the template as it stands and the
  run's decoder snapshots, the commit and tag objects put in, the text
  stripped (strip_e.py), the payload re-assembled; `roundtrip_e.py` runs
  e.py on a payload and checks the tree and the clone; `pages.py` asks the
  planner for the pages per row.
