# bootstrap/stage5/cm: the stage-5 CM coder and its lab (2026-11-06)

Experiment of branch stage5-experiment; nothing here is promoted. Labels:
MEASURED (the command), ESTIMATE (the derivation), RECORDED (the path).
Row numbers are line numbers of `results.jsonl`; `lab.py table` renders them.

`results.jsonl` and the tables are the record.

## The files

- `dec_e.py`: the decoder, `def unz(z, L, cfg):`, the union-7p block of
  `bootstrap/stage4/d_decoder.py` with L passed in and three cfgs (its
  docstring says what each one does). The seams are as stage 4 has them:
  `# BEGIN DECODER` / `# END DECODER`, HEAD, BUF, RET, `# CODER` .. `# /CODER`.
  The progress print is gone. No comment line inside the block but the four seams.
- `derive5.py`: `make_encoder(dec_path) -> enc(data, L, cfg)`, derive.py's
  mould with the new HEAD/BUF/RET; `decoder(dec_path)` compiles the block alone.
  One addition: empty data gives the 4-byte length alone (derive.py would assert).
- `lab.py`: `quick | screen | measure | table` (its docstring). Screens are written to
  `results.jsonl` too (kind `screen`), so every number below is a row.
- `check0.py`: cfg 0 codes byte for byte as stage 4's decoder. `equiv.py`: the
  frozen text codes byte for byte as the lab copy at the screened cfg.
  `blocksize.py`: the block's size. `batch.py`: runs lab jobs, at most J at once, logs to
  `bootstrap/build/stage5/logs/<jobs>.log`. `jobs/*.txt`: the job lists that ran.
  `peek.py`: prints a sample's head and its files.
- The lab copies, `bootstrap/build/stage5/cm/dec_e_v1.py` .. `v4.py` (gitignored), had the
  arms as cfg bits (cfg & 3 the family, higher bits the arms). Rows name them by `dec_sha`:
  d551a3b6d5b1 v1 (cfg 0/1/2 only), f3ca62324d61 v2, d346aa6049d1 v3, c8a94f90c9b6 v4,
  6db6123370b3 the frozen `dec_e.py`.

## Checks (all MEASURED)

| check | command | result |
|---|---|---|
| cfg 0 = stage 4's union-7p | `check0.py 16384` (stage 4's encoder self-primed on d_decoder.py; dec_e's encoder with L = that file) | 5,356 B both, identical True; run on v1 and again on the frozen text |
| frozen cfg 1 = lab cfg 73 | `equiv.py dec_e.py build/stage5/cm/dec_e_v4.py md 1 73` (64 KiB) | 19,196 B both, identical True |
| frozen cfg 2 = lab cfg 30 | `equiv.py dec_e.py build/stage5/cm/dec_e_v3.py json 2 30` (64 KiB) | 7,236 B both, identical True |
| quick, frozen text | `lab.py quick dec_e.py --group G --cfg C`, 64 KiB, log `logs/b7-quick.log` | OK: py 0 (14,115 B), md 1 (19,196 B), json 2 (7,236 B), xzraw 2 (3,183 B), text 1 (18,495 B) |
| quick, lab text | same, v1 | OK: py 0, md 1, json 2 (`logs/b1-baseline.log`) |
| measure round trips | rows 15, 27, 30, 31, 33, 34, 35 | ok True in every one |

The md screen of cfg 73 ran on v3 and the equivalence was checked against v4; v4 differs from
v3 only by code under cfg bit 256, so cfg 73 runs the same text paths (ESTIMATE, by reading).

## The table (every row, `lab.py table`)

| # | kind | group | sample | bytes | cfg | primer | coded | lzma9e | cm/lzma | enc s | dec s | ok | load | dec_sha |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | screen | json | group | 262,144 | 0 | False | 26,389 | 34,648 | 0.762 | 64.5 | - | - | 4.9 | d551a3b6d5b1 |
| 2 | screen | py | group | 262,144 | 0 | False | 48,042 | 67,100 | 0.716 | 68.8 | - | - | 4.9 | d551a3b6d5b1 |
| 3 | screen | md | group | 262,144 | 0 | False | 65,733 | 85,224 | 0.771 | 70.4 | - | - | 4.9 | d551a3b6d5b1 |
| 4 | screen | xzraw | group | 262,144 | 0 | False | 8,720 | 12,808 | 0.681 | 67.4 | - | - | 5.3 | d551a3b6d5b1 |
| 5 | screen | text | group | 262,144 | 0 | False | 60,157 | 76,704 | 0.784 | 74.7 | - | - | 5.3 | d551a3b6d5b1 |
| 6 | screen | md | group | 262,144 | 1 | False | 65,242 | 85,224 | 0.766 | 75.5 | - | - | 5.3 | d551a3b6d5b1 |
| 7 | screen | json | group | 262,144 | 2 | False | 25,491 | 34,648 | 0.736 | 67.0 | - | - | 11.7 | d551a3b6d5b1 |
| 8 | screen | md | group | 262,144 | 5 | False | 65,266 | 85,224 | 0.766 | 80.3 | - | - | 6.8 | f3ca62324d61 |
| 9 | screen | md | group | 262,144 | 9 | False | 65,229 | 85,224 | 0.765 | 71.2 | - | - | 13.2 | f3ca62324d61 |
| 10 | screen | md | group | 262,144 | 17 | False | 65,301 | 85,224 | 0.766 | 73.7 | - | - | 10.0 | f3ca62324d61 |
| 11 | screen | md | group | 262,144 | 33 | False | 65,274 | 85,224 | 0.766 | 73.9 | - | - | 10.9 | f3ca62324d61 |
| 12 | screen | json | group | 262,144 | 1 | False | 26,408 | 34,648 | 0.762 | 65.3 | - | - | 11.7 | f3ca62324d61 |
| 13 | screen | json | group | 262,144 | 6 | False | 25,472 | 34,648 | 0.735 | 66.3 | - | - | 8.9 | f3ca62324d61 |
| 14 | screen | json | group | 262,144 | 10 | False | 25,409 | 34,648 | 0.733 | 69.1 | - | - | 10.6 | f3ca62324d61 |
| 15 | measure | py | src/holo/receiver/ | 1,048,576 | 0 | False | 165,414 | 243,444 | 0.679 | 286.8 | 282.0 | True | 7.7 | d551a3b6d5b1 |
| 16 | screen | json | group | 262,144 | 18 | False | 25,418 | 34,648 | 0.734 | 67.4 | - | - | 13.2 | f3ca62324d61 |
| 17 | screen | xzraw | group | 262,144 | 2 | False | 8,123 | 12,808 | 0.634 | 62.9 | - | - | 12.3 | f3ca62324d61 |
| 18 | screen | json | group | 262,144 | 30 | False | 25,317 | 34,648 | 0.731 | 66.6 | - | - | 10.1 | d346aa6049d1 |
| 19 | screen | text | group | 262,144 | 1 | False | 59,894 | 76,704 | 0.781 | 70.5 | - | - | 10.0 | f3ca62324d61 |
| 20 | screen | md | group | 262,144 | 65 | False | 65,097 | 85,224 | 0.764 | 70.8 | - | - | 10.3 | d346aa6049d1 |
| 21 | screen | json | group | 262,144 | 62 | False | 25,606 | 34,648 | 0.739 | 74.2 | - | - | 10.3 | d346aa6049d1 |
| 22 | screen | md | group | 262,144 | 321 | False | 65,188 | 85,224 | 0.765 | 75.3 | - | - | 11.4 | c8a94f90c9b6 |
| 23 | screen | md | group | 262,144 | 193 | False | 65,560 | 85,224 | 0.769 | 75.2 | - | - | 13.0 | d346aa6049d1 |
| 24 | screen | text | group | 262,144 | 65 | False | 59,917 | 76,704 | 0.781 | 73.0 | - | - | 12.1 | c8a94f90c9b6 |
| 25 | screen | xzraw | group | 262,144 | 30 | False | 8,033 | 12,808 | 0.627 | 64.8 | - | - | 12.4 | d346aa6049d1 |
| 26 | screen | md | group | 262,144 | 73 | False | 65,066 | 85,224 | 0.763 | 67.9 | - | - | 10.0 | d346aa6049d1 |
| 27 | measure | py | src/holo/receiver/ | 1,048,576 | 0 | True | 77,595 | 243,444 | 0.319 | 732.4 | 725.4 | True | 7.7 | d551a3b6d5b1 |
| 28 | screen | text | group | 262,144 | 1 | False | 59,931 | 76,704 | 0.781 | 71.3 | - | - | 9.1 | 6db6123370b3 |
| 29 | screen | py | experiments/ | 262,144 | 0 | False | 50,430 | 68,404 | 0.737 | 73.8 | - | - | 11.8 | 6db6123370b3 |
| 30 | measure | py | group | 1,048,576 | 0 | False | 168,128 | 245,524 | 0.685 | 279.3 | 291.2 | True | 7.4 | 6db6123370b3 |
| 31 | measure | md | group | 1,048,576 | 1 | False | 238,928 | 314,088 | 0.761 | 286.3 | 296.9 | True | 7.4 | 6db6123370b3 |
| 32 | screen | py | experiments/ | 262,144 | 0 | True | 47,003 | 68,404 | 0.687 | 501.9 | - | - | 12.3 | 6db6123370b3 |
| 33 | measure | xzraw | group | 1,048,576 | 2 | False | 26,228 | 45,060 | 0.582 | 248.8 | 240.4 | True | 11.9 | 6db6123370b3 |
| 34 | measure | json | group | 1,048,576 | 2 | False | 95,092 | 128,644 | 0.739 | 258.8 | 249.2 | True | 12.2 | 6db6123370b3 |
| 35 | measure | text | group | 839,184 | 1 | False | 137,581 | 182,792 | 0.753 | 204.5 | 206.0 | True | 5.0 | 6db6123370b3 |

`lzma9e` is `lzma.compress(sample, preset=9 | PRESET_EXTREME)` in the xz container (about
60 B of headers in each). The text group is 839,184 B in all, so its "1 MiB" is the whole group.
`load` is the one-minute load average at the row's start (10 cores; two or three of these CM
runs on the machine).

## The arms (lab cfg bits; 256 KiB screens, Δ in bytes, ESTIMATE = arithmetic on the rows)

Prose, md (base: cfg 0 row 3, 65,733 B):

| arm | cfg | row | coded | Δ vs cfg 0 | Δ vs cfg 1 | kept |
|---|---|---|---|---|---|---|
| fold off | 1 | 6 | 65,242 | -491 | 0 | yes |
| + word trigram in H[11] | 5 | 8 | 65,266 | -467 | +24 | no |
| + sparse bytes i-2..i-4 in H[21] | 9 | 9 | 65,229 | -504 | -13 | yes (with 64) |
| + syntax row without the string class | 17 | 10 | 65,301 | -432 | +59 | no |
| + words-in-line x word in H[16] | 33 | 11 | 65,274 | -459 | +32 | no |
| + '`' opens a string in place of "'" | 65 | 20 | 65,097 | -636 | -145 | yes |
| 65 + the fold back on | 193 | 23 | 65,560 | -173 | +318 | no |
| 65 + table-field regions in H[11] (`|` aligned with the row above) | 321 | 22 | 65,188 | -545 | -54 | no (+91 vs 65) |
| 65 + sparse = the frozen cfg 1 | 73 | 26 | 65,066 | -667 (-1.01 %) | -176 | yes |

Rows 10 and 20 say the string state pays in md through the mixer's syntax row, not through the
fold: dropping it costs 59 B, a better string state (backticks, ``` fences, no apostrophes)
gains 145 B, and folding it into orders 2-4 again costs 463 B.

JSON (base: cfg 0 row 1, 26,389 B):

| arm | cfg | row | coded | Δ vs cfg 0 | kept |
|---|---|---|---|---|---|
| fold off, no key contexts | 1 | 12 | 26,408 | +19 | no |
| fold off + key contexts H[16] (kh, vp), H[21] (kh, vp, pb) | 2 | 7 | 25,491 | -898 | yes |
| 2 + the fold | 6 | 13 | 25,472 | -917 | yes |
| 2 + H[11] (kh, pb, next pb, c) | 10 | 14 | 25,409 | -980 | yes |
| 2 + H[20] (kh, c, b[i-2]) | 18 | 16 | 25,418 | -971 | yes |
| all four = the frozen cfg 2 | 30 | 18 | 25,317 | -1,072 (-4.06 %) | yes |
| 30 with H[16] (kh, pb, c) in place of (kh, vp) | 62 | 21 | 25,606 | -783 | no (+289 vs 30) |

xzraw (base: cfg 0 row 4, 8,720 B): lab cfg 2 8,123 B (row 17, -597); cfg 30 = frozen cfg 2
8,033 B (row 25, -687, -7.9 %).

Text (base: cfg 0 row 5, 60,157 B): lab cfg 1 (fold off only) 59,894 B (row 19, -263); lab cfg 65
59,917 B (row 24); frozen cfg 1 59,931 B (row 28, -226 vs cfg 0, +37 vs the fold-off-only arm,
which is not a cfg of the frozen text).

Python: no arm was tried; cfg 0 is union-7p as stage 4 swept it.

## The primer (MEASURED, cfg 0, v1 = the same cfg-0 text as the frozen one by check0)

| sample | primer | coded | gain | enc s | dec s | row |
|---|---|---|---|---|---|---|
| src/holo/receiver/ .py, first 1 MiB | no | 165,414 | | 286.8 | 282.0 | 15 |
| same | yes | 77,595 | -87,819 B (-53.1 %) | 732.4 (+445.6) | 725.4 (+443.4) | 27 |
| experiments/ .py, first 256 KiB | no | 50,430 | | 73.8 | - | 29 |
| same | yes | 47,003 | -3,427 B (-6.8 %) | 501.9 (+428.1) | - | 32 |

The receiver sample is the primer's own subject (the stage-4 tree is the receiver and the
analyzer with docstrings and comments stripped), so -53 % is the best case; on files the stage-4
tree does not hold the primer still gains 6.8 % at 256 KiB. Its cost is one pass of 1,741,778 B
through the model per primed chunk, on both sides: about 7.4 minutes at this load (ESTIMATE:
+445.6 s and +443.4 s above, 1,741,778 B / 3,910 B/s).

## Speed (MEASURED, 1 MiB measures of the frozen text, rows 30-35)

| group | cfg | enc B/s | dec B/s | load at start |
|---|---|---|---|---|
| py | 0 | 3,754 | 3,601 | 7.4 |
| md | 1 | 3,662 | 3,532 | 7.4 |
| json | 2 | 4,052 | 4,208 | 12.2 |
| xzraw | 2 | 4,215 | 4,362 | 11.9 |
| text | 1 | 4,104 | 4,074 | 5.0 |
| py primed (receiver, row 27: 2,790,354 B through the model) | 0 | 3,810 | 3,847 | 7.7 |

B/s = sample bytes / seconds (ESTIMATE, arithmetic on the rows). Memory: 1,624,080 KB RSS of one
primed encode, `ps -axo pid,etime,rss,command` during row 27 (MEASURED, once).
So a full 8 MiB chunk takes about 33-40 minutes each way on one core (ESTIMATE: 8,388,608 B at
3,500-4,200 B/s), plus 7.4 minutes for a py chunk's primer.

## The block's size (MEASURED, `blocksize.py`)

`dec_e.py`: the block between the markers 9,200 chars, 192 lines; without the two coder seams
9,151 chars, 190 lines; raw LZMA2 -9e of that 2,990 B. Stage 4's `d_decoder.py` by the same
command: 8,488 chars, 180 lines, 2,830 B. The three cfgs cost +712 chars, +160 B raw lzma.

## Recommendation per group

| group | cfg | primer | coder | 1 MiB measure: cm vs lzma -9e | 256 KiB screen: cfg vs cfg 0 |
|---|---|---|---|---|---|
| py | 0 | yes | cm | 168,128 vs 245,524 B cold, -31.5 % (row 30); primed far better (rows 27, 32) | - |
| md | 1 | no | cm | 238,928 vs 314,088 B, -23.9 % (row 31) | -667 B, -1.01 % (row 26) |
| json | 2 | no | cm | 95,092 vs 128,644 B, -26.1 % (row 34) | -1,072 B, -4.06 % (row 18) |
| xzraw | 2 | no | cm (beats lzma by 41.8 %, the DESIGN's 20 % bar passes) | 26,228 vs 45,060 B, -41.8 % (row 33) | -687 B, -7.9 % (row 25) |
| text | 1 | no | cm | 137,581 vs 182,792 B, -24.7 % (row 35, the whole group) | -226 B, -0.38 % (row 28) |

Percentages are ESTIMATE (arithmetic on the rows). For xzraw the stored .xz is the competitor in
fact: 1,634,252 B for 33,961,964 B, 4.81 % (RECORDED, DESIGN.md); the 1 MiB measure codes at
2.50 % (ESTIMATE, 26,228 / 1,048,576), so cm should win on the whole file too, but that whole-file
number is not measured and 34 MB is about 2.3 hours a direction on one core, or about 33 minutes
cut in 8 MiB chunks over five cores (ESTIMATE at 4,200 B/s).

## Not done

- No 1 MiB measure of cfg 0 on md, json, xzraw or text (the cfg comparison is the 256 KiB screens).
- No primed measure of the py group sample (row 30 is cold; the primer rows are the receiver
  and experiments/ samples).
- No arm for Python; no mixer, APM, rate or table-size arm for any group; no 2-layer mixer.
- Prose arms not tried: case-folded word hashes, a key-aligned (record) model for md tables
  other than the `|` regions of cfg 321, a word-position mixer selector.
- JSON arms not tried: a key-aligned predicted byte as a direct mixer input (a third match
  model keyed by kh), number-aware contexts, a bounded dict of full previous values (Vk keeps
  the start position only, 65,536 slots by kh & 65535, collisions unhandled).
- A text-specific cfg (fold off only, row 19) was 37 B better than cfg 1 on text and is not a cfg
  of the frozen text.
- Whole-group or 8 MiB chunk encodes; RSS of a cold run; any run outside this machine.
