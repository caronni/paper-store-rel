# MEASURE: compression baselines of the stage-5 corpus (2026-11-06)

Every number is MEASURED. Producer of all tables: `PYTHONPATH=src:. env/bin/python bootstrap/stage5/measure/measure.py` (raw results in
bootstrap/build/stage5/measure.json, log in bootstrap/build/stage5/logs/measure.log; the producer remakes them), turned into
this file by `PYTHONPATH=src:. env/bin/python bootstrap/stage5/measure/report.py`.
lzma is `lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)` (XZ container, CRC64, Python 3.15t),
a group is `corpus.group_bytes(G)` (path order, xzraw = the JSONL inside the .xz), a sample is
`corpus.sample(G)` (first 1 MiB of that content). Ratio = lzma / raw.

The tree measured is release 1's, paper-store-rel at tag release-1-export (1,861 files). Release 2's tree is not
measured here; the groups by files and bytes of the tree of the run of 2026-12-01 are in README.md, The result.

## 1. Groups (MEASURED)

| group | files | raw B | lzma -9e B | ratio | sample raw B | sample lzma -9e B | sample ratio |
|---|---|---|---|---|---|---|---|
| xzraw | 1 | 33,961,964 | 1,430,352 | 4.2% | 1,048,576 | 45,060 | 4.3% |
| jpg | 6 | 2,817,421 | 2,808,464 | 99.7% | 1,048,576 | 1,043,540 | 99.5% |
| png | 3 | 1,021,067 | 992,764 | 97.2% | 1,021,067 | 992,764 | 97.2% |
| stored | 6 | 444,198 | 376,456 | 84.7% | 444,198 | 376,456 | 84.7% |
| py | 1194 | 18,303,851 | 3,575,764 | 19.5% | 1,048,576 | 245,524 | 23.4% |
| md | 370 | 13,205,174 | 3,309,344 | 25.1% | 1,048,576 | 314,088 | 30.0% |
| json | 176 | 12,772,315 | 610,504 | 4.8% | 1,048,576 | 128,644 | 12.3% |
| text | 105 | 839,184 | 182,792 | 21.8% | 839,184 | 182,792 | 21.8% |
| total (content) | 1861 | 83,365,174 | 13,286,440 | 15.9% | | | |

Note: xzraw raw B is the decoded JSONL (the file on disk is 1,634,252 B); the total is of group
content, not of tree bytes. Each group is compressed as one stream; the sum of the per-group
lzma sizes is the all-lzma baseline of the design (before the manifest).

Seconds of the lzma -9e encode (MEASURED, five encodes ran at once, so wall times are inflated):

| group | full secs | sample secs |
|---|---|---|
| xzraw | 11.9 | 0.26 |
| jpg | 0.5 | 0.17 |
| png | 0.2 | 0.19 |
| stored | 0.1 | 0.07 |
| py | 7.8 | 0.37 |
| md | 5.8 | 0.31 |
| json | 4.3 | 0.26 |
| text | 0.2 | 0.18 |

## 2. lzma decompression speed (MEASURED)

Biggest group = xzraw (33,961,964 B decoded, coded 1,430,352 B at -9e). Best of 3
`lzma.decompress` runs, one core, other measurements running concurrently:

| what | secs | MB/s of output |
|---|---|---|
| lzma.decompress, xzraw | 0.122 | 279.0 |

## 3. The 20 largest files (MEASURED)

Size = bytes on disk in the tag export (so overnight-ALL is its .xz, 1.6 MB); lzma = that file's own bytes at -9e.

| # | path | group | size B | lzma -9e B | ratio |
|---|---|---|---|---|---|
| 1 | experiments/024-feedback-receiver/QUALIFICATION.json | json | 2,836,647 | 108,012 | 3.8% |
| 2 | experiments/024-feedback-receiver/QUALIFICATION-UNION.json | json | 2,520,346 | 71,388 | 2.8% |
| 3 | measure/rung-ladder/results/search/overnight-ALL/results.jsonl.xz | xzraw | 1,634,252 | 1,634,392 | 100.0% |
| 4 | src/holo/receiver/docs/retirement_docs-2026-09/HOLO1-MAP.md | md | 1,196,866 | 276,276 | 23.1% |
| 5 | qr-toy/photo-2026-09-08-a-crop-q50.jpg | jpg | 1,006,495 | 1,004,780 | 99.8% |
| 6 | qr-toy/photo-2026-09-08-b-crop-q50.jpg | jpg | 891,462 | 888,560 | 99.7% |
| 7 | src/holo/receiver/docs/retirement_docs-2026-09/HOLO2-MAP.md | md | 852,961 | 207,412 | 24.3% |
| 8 | docs/images/bootstrap-stages.png | png | 670,564 | 664,788 | 99.1% |
| 9 | measure/crop_parity/cases/sheet-I/cases.json | json | 639,367 | 10,228 | 1.6% |
| 10 | docs/images/sheet-j-confetti.jpg | jpg | 459,794 | 456,024 | 99.2% |
| 11 | src/holo/receiver/docs/retirement_docs-2026-09/RULINGS-full.md | md | 428,769 | 110,972 | 25.9% |
| 12 | measure/rung-ladder/results/search/overnight-ALL/TABLES-search.md | md | 376,941 | 47,448 | 12.6% |
| 13 | measure/crop_parity/cases/xerox-c2-cmy8/cases.json | json | 332,087 | 5,572 | 1.7% |
| 14 | docs/RECEIVE-DESIGN-EVIDENCE.md | md | 320,340 | 106,320 | 33.2% |
| 15 | docs/RECEIVE-DESIGN.md | md | 315,406 | 101,356 | 32.1% |
| 16 | docs/COLOR-UPLIFT-MEASUREMENTS.md | md | 293,764 | 91,832 | 31.3% |
| 17 | src/holo/receiver/docs/conversion_docs/crop-batteries/xerox-c2-cmy8-results.json | json | 283,076 | 9,060 | 3.2% |
| 18 | measure/rung-ladder/results/search/overnight-CONF/results.jsonl | json | 271,005 | 27,664 | 10.2% |
| 19 | experiments/041-m281-screen-routes/results/measurements.json | json | 256,124 | 34,512 | 13.5% |
| 20 | experiments/023c-scale-space-receiver/E023C-CASCADE-HP1200-C2.json | json | 252,812 | 6,908 | 2.7% |
| | sum of the 20 | | 15,839,078 | 5,863,504 | 37.0% |

## 4. The path list: the manifest's cost (MEASURED)

All 1,861 files, sorted as `corpus.files()`. "paths" = the paths joined by newline;
"path+size+group+exec" = one line `path TAB size TAB group [TAB x]` per file (the design's manifest
fields without the sha256s, chunk table and tree id).

| form | raw B | lzma -9e B |
|---|---|---|
| paths only | 77,605 | 12,016 |
| path+size+group+exec | 94,042 | 17,872 |

## 5. Empty files and exec-bit files (MEASURED)

| kind | count | bytes |
|---|---|---|
| all files | 1,861 | 51,037,462 |
| empty | 15 | 0 |
| exec bit | 18 | 95,211 |

Exec-bit paths: `confetti.py`, `confetti3.py`, `experiments/009-office-resolution/office-run-2026-07-07/run_ores.sh`, `experiments/012-pilot-print/office-2026-07-08/print_office.sh`, `experiments/023b-integrated-receiver/018b-take-1.sh`, `experiments/023b-integrated-receiver/score_e023b.py`, `measure/rung-ladder/search/fast/run_bench_workers.sh`, `scripts/demo.sh`, `scripts/pjl_recon.py`, `scripts/print_density.sh`, `scripts/print_ipp_raster.sh`, `scripts/print_plane.sh`, `scripts/run_c2_cmy7_hp_canon_chain.sh`, `scripts/run_c2_r0700_hp_flatbed_chain.sh`, `scripts/run_c2_r0700_stress_chain.sh`, `scripts/run_c3_r0550_hp_flatbed_chain.sh`, `scripts/scan.sh`, `util/scrap_pack.py`

## 6. Overlap with the stage-4 tree: what the prose costs (MEASURED)

Stage-4 list = bootstrap/build/stage4/d.ata.files (134 paths); "common" = paths that
are also in the tag export; whole = the tag's bytes, stripped = bootstrap/build/stage4/tree/ bytes
(docstrings and comments stripped), each concatenated in path order and compressed as one stream.

| item | value |
|---|---|
| stage-4 paths in the list | 134 |
| of them also in the tag | 132 (124 .py) |
| of them not in the tag | 2: `stage-4-driver.py`, `stage-4-readme.md` |
| common non-.py files | `LICENSE`, `requirements.txt`, `src/holo/receiver/lib/ldpc_data/r0547.json`, `src/holo/receiver/lib/ldpc_data/r0550.json`, `src/holo/receiver/lib/ldpc_data/r0625.json`, `src/holo/receiver/lib/ldpc_data/r0700.json`, `src/holo/receiver/lib/ldpc_data/r0775.json`, `src/holo/receiver/lib/ldpc_data/r0850.json` |
| common files byte-identical in both trees | 9 |
| the 124 common .py, raw in the tag | 2,610,649 B = 14.3% of the py group (18,303,851 B) |
| all 132 common files, whole, raw | 2,694,460 B |
| all 132 common files, whole, lzma -9e | 598,128 B |
| same files, stage-4 stripped, raw | 1,785,115 B |
| same files, stage-4 stripped, lzma -9e | 323,304 B |
| prose's raw bytes | 909,345 B |
| prose's lzma -9e cost (whole minus stripped) | 274,824 B |

Whole-minus-stripped is a difference of two separate streams, an upper-level picture of what the
prose adds, not the cost of the prose coded after the stripped text.

## Not done

- No cm/PPM numbers (that is the lab's task); no xz CLI numbers; no multi-threaded or
  dictionary-size variants of lzma (preset 9e dictionary is 64 MiB, so group streams over 64 MiB would
  see the whole content anyway, the largest group is the 34 MB JSONL).
