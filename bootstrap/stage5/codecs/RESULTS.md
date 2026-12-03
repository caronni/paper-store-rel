# bootstrap/stage5/codecs: the lossless JPEG recoder (2026-11-06)

Experiment of branch stage5-experiment; nothing printed, nothing promoted. Labels:
MEASURED (the command or log), ESTIMATE (the derivation), RECORDED (the path, or the
builder's return where no log holds the number).

The recoder turns the tag's six JPEGs, 2,817,421 B, into 2,059,854 B of blobs (0.7311,
757,567 B or 26.89 % saved) and gives every byte back: MEASURED twice, by a test
and by a decode in fresh processes with the decoder-side text alone. Encode and
decode each run at about 14-16 KB/s of JPEG on one core, about 70 s for the largest photo.
The decoder side is 509 lines, 22,916 chars. Of 32 adversarial inputs none came back as
wrong bytes; two raised raw exceptions instead of NotReproducible, and encode() has since
been changed to wrap them.

## What it does

`encode(jpeg_bytes, check=True) -> blob`, `decode(blob) -> jpeg_bytes`, pure Python, stdlib
only (zlib), integer arithmetic only. Read from jpeg_recode.py's docstring and code:

- Accepted: SOF0 or SOF1, 8-bit precision, one scan holding every component in SOF order
  with spectral selection 0..63 and no successive approximation; DQT (8- or 16-bit) and DRI.
  Anything else raises NotReproducible (SOF2..SOF15 but DHT/JPG/DAC: 'not
  baseline/sequential Huffman'; precision, spectral selection, missing tables).
- Kept verbatim: everything up to and including the SOS segment (the head) and everything
  after the scan (EOI and any trailing bytes, the tail). Head, tail and the exceptions form
  the blob's meta, stored zlib-9 when that is smaller. Blob: varint(length << 1 | zlib flag),
  varint(meta length), meta, then the arithmetic code.
- The scan is cut at its restart markers, which must come RST0..RST7 in sequence, and their
  count must match the DRI. Each interval is Huffman-decoded to quantised coefficients. Per
  interval, padding bits that are not all ones and any bytes before the next marker are
  recorded as an exception and put back by decode().
- The coefficients are coded component by component, blocks in raster order of the
  component's grid, by the stage-4 32-bit binary arithmetic coder with 12-bit probabilities.
  Per block, in lepton's order:
  1. the count of nonzeros in the 7x7 interior, a 6-bit binary tree;
  2. the interior in zigzag order until the count is spent: a zero flag (skipped when the
     remaining count equals the remaining positions), the exponent as a unary bit length
     (capped at 11), the mantissa bits below the top bit, the sign;
  3. the top row and the left column: a 3-bit count each, then per coefficient the same
     zero flag / exponent / mantissa / sign, with a prediction from the neighbour across the
     edge as context (its magnitude bucket and sign). The prediction matches pixel row 7 of
     the neighbour with row 0 of this block, weights 4096·C(v)·cos(vπ/16) =
     2896, 4017, 3784, 3406, 2896, 2276, 1567, 799;
  4. DC last, as the residual against five predictions (the edge prediction from the left
     and from above, the median of left, above and left + above - above-left, the left DC,
     the upper DC), blended with weights 2^40 / (1 + e)^2, e each prediction's summed error
     on the left, upper, upper-left and upper-right blocks; clamped to ±1024.
- Every binary decision mixes 2 to 5 contexts. A context is an exact int key in a dict (no
  hashing, no collisions); its state holds a slow probability with a count-based rate
  1/(n + 2), n capped at LIM = 90, and a fast one at rate 1/16. Both states enter the
  mixer, stretched, plus a bias: a small integer logistic mixer per selector (family,
  luma/chroma, coefficient index), learning rate 48. An APM of 33 interpolated buckets per
  selector follows (rate 2^-14, output (p + 3·apm) / 4). Squash interpolates a 33-point
  integer table (the paq/lpaq one, RECORDED from the builder's return); stretch is its
  inverse table.
- One cross-component context exists: the interior count of a Cb block sees the count of the
  co-sited luma block, Cr's sees Cb's (luma sees the upper-right block's).
- encode() runs decode() on its blob and raises NotReproducible('round trip differs') when
  the bytes differ; check=False skips that (the test uses it to time encode alone).

## Measured

The builder's test, MEASURED: `PYTHONPATH=src:. env/bin/python
bootstrap/stage5/codecs/test_jpeg_recode.py --jobs 3`, log `jpeg_final.log`, module sha256
a917d1877f76a077. Encode timed with check=False, decode timed separately.

| file | orig B | scan B | blob B | ratio | saved | enc s | dec s | exceptions | result |
|---|---|---|---|---|---|---|---|---|---|
| sheet-h-altalink-canon1200.jpg | 144,410 | 143,567 | 117,745 | 0.8154 | 18.46 % | 10.0 | 9.5 | 0 | OK |
| sheet-h-detail-1200dpi.jpg | 117,253 | 116,628 | 89,019 | 0.7592 | 24.08 % | 8.0 | 7.3 | 0 | OK |
| sheet-j-confetti.jpg | 459,794 | 459,365 | 360,072 | 0.7831 | 21.69 % | 30.8 | 29.7 | 0 | OK |
| photo-2026-09-08-a-crop-q50.jpg | 1,006,495 | 1,006,126 | 692,076 | 0.6876 | 31.24 % | 69.0 | 70.0 | 0 | OK |
| photo-2026-09-08-b-crop-q50.jpg | 891,462 | 891,086 | 648,511 | 0.7275 | 27.25 % | 61.1 | 63.2 | 0 | OK |
| photo-2026-09-08-c-crop-q50.jpg | 198,007 | 197,637 | 152,431 | 0.7698 | 23.02 % | 13.5 | 12.5 | 0 | OK |
| total | 2,817,421 | | 2,059,854 | 0.7311 | 26.89 % | 192.4 | 192.2 | | |

The saved column and the time sums are ESTIMATE (arithmetic on the log). Encode runs at
14,441-14,928 B/s of JPEG, decode at 14,105-16,062 B/s (ESTIMATE, orig B / s); the
interpreter is the venv's Python 3.15t.

A second round trip, MEASURED: `refute-B2-jpeg/run_all.py` (rt_one.py per file, 3 at a
time, each in a fresh process; the decode in a second fresh process that loads only the
text between the seams with `import zlib` and NotReproducible prepended), log
`refute-B2-jpeg-rt.log`. All six blob sizes equal the test's, all six decoded sha256 MATCH,
total 2,059,854 B, wall 189.9 s. The machine was shared.

| file | encode with check, s | standalone decode, s |
|---|---|---|
| photo a | 126.6 | 63.2 |
| photo b | 113.1 | 56.3 |
| sheet-j-confetti | 54.9 | 27.3 |
| photo c | 23.5 | 11.8 |
| sheet-h-altalink | 16.6 | 8.5 |
| sheet-h-detail | 12.9 | 6.5 |

Encode with check is encode plus a decode, so about twice the decode (ESTIMATE, the rows).

In the pack of 2026-11-06 (`bootstrap/build/stage5/cm1/pack.log`, MEASURED): pack_e.py
applies encode() to each .jpg as the 'jpeg' transform, and checks decode() again itself
(pack_e.py, by reading). The six blobs came out at the same six sizes as above (20.0 to
191.1 s each, at 8 jobs beside the CM chunks). The jpg group is 2,059,854 B stored; lzma on
it gave 2,059,957-2,059,960 B, so the blobs are incompressible. pack.json records the
module as sha256 6f5b0fecb247f594, the file the pack ran with (the file now is
201571b5dfbd430b: the model pass wrapped as well, encoder side only, see "Negative and
adversarial tests"). e.py carries the decoder side and
decodes each blob in its worker processes (e_template.py e_job, by reading).

The decoder side of the current file, MEASURED (the test's own slicing via `python -c`):
509 lines, 22,916 chars, the same as at a917d1877f76a077; its sha256 prefix 91776dc55638b787.

## The model and its development

lab_jpeg.py runs the model without the coder and sums the ideal code lengths of the mixed
probabilities over the six files, per decision family with `--fams`; sweep_jpeg.py runs it
over a list of knob settings. That sum sits about 2.7 KB under the blob total because it
leaves out each blob's meta and the coder's flush: 2,756 B for v1 and for the final model,
2,852 B for v2 (ESTIMATE, the differences below).

| step | model B | /orig | real blobs B |
|---|---|---|---|
| v1: simple per-coefficient contexts, one context per decision | 2,202,371 | 0.7817 | 2,205,127 (`jpeg_v1.log`, `pack-lzma-jpeg.log`) |
| v2: lepton layout, one context per decision | 2,221,524 | 0.7885 | 2,224,376 (`pack-lzma-jpeg2.log`) |
| v3: logistic mixing of several contexts | 2,106,629 | 0.7477 | - |
| v4: blended DC predictor, pixel-row edge weights, LR 16 | 2,082,225 | 0.7391 | - |
| + far-block contexts (two to the left, two above) | 2,069,206 | 0.7344 | - |
| + APM, LR 48, LIM 90, AR 14 | about 2,062,000 | 0.7319 | - |
| + dual-rate states | 2,058,440 | 0.7306 | - |
| + last-nonzero context = the current model | 2,057,098 | 0.7301 | 2,059,854 (`jpeg_final.log`) |

The model column is RECORDED; no log keeps those sums. The ratios
are ESTIMATE (model B / 2,817,421). The real-blob column is MEASURED. v2 against v1 per
file (MEASURED, the two pack logs, files matched by size): photo a +26,579 B, photo b
+9,891 B, altalink +374 B, confetti -9,998 B, detail -4,603 B, photo c -2,994 B; so v2 lost
on photos a and b, the two halftone photos.

`jpeg_sweep1.log` (MEASURED, sweep_jpeg.py, model B): LR=3 2,117,469; LR=16 2,101,996;
LR=32 2,099,044; LIM=127 2,102,489. The log does not name the model it ran on; its values
bracket v3's 2,106,629 at v3's LR 6 (ESTIMATE, `bootstrap/build/stage5/model_v3.txt` has
`W0, LR = 22000, 6` and edge weights [2896] + [4096] * 7, the pre-v4 ones).

The v4 cost by family (lab_jpeg.py `--fams`), B:

| family | luma | chroma |
|---|---|---|
| interior zero flags | 341,024 | 11,279 |
| edge exponents | 305,061 | 17,315 |
| edge mantissas | 209,552 | 8,957 |
| interior signs | 207,282 | 7,559 |
| interior exponents | 192,998 | 5,566 |
| edge signs | 158,326 | 13,198 |
| edge counts | 121,308 | 23,212 |
| edge zero flags | 110,084 | 6,828 |
| interior counts | 97,864 | 9,766 |
| interior mantissas | 85,541 | 2,188 |
| sum of the above | 1,829,040 | 105,868 |

DC, all components: about 147,000 B; 2,082,225 - 1,934,908 = 147,317 (ESTIMATE). Luma's
interior costs 924,709 B (44.4 % of v4), its top rows and left columns 904,331 B (43.4 %);
the interior zero flags alone are 16.4 % (ESTIMATE, the table).

Tried and dropped: mixer weights selected by a
magnitude bucket, 0.7323, worse; predicting interior coefficients from the block boundary
(sign agreement 0.40-0.77 by coefficient, too weak to pay); per-image block offsets
(pooled sign agreement at best 0.63).

## Negative and adversarial tests

The builder's test (MEASURED, `jpeg_final.log`; inputs from photo c):

| input | result |
|---|---|
| cut at 99,003 B (half) | NotReproducible: scan truncated |
| cut at 198,004 B (length - 3) | NotReproducible: scan truncated |
| SOF0 patched to SOF2 | NotReproducible: not baseline/sequential Huffman |
| PNG signature + 100 zero bytes | NotReproducible: no SOI |
| one bit flipped 400 B after SOS | round trip exact: True |

The refuter's 32 inputs (MEASURED, `refute-B2-jpeg-adv.log` 24, `refute-B2-jpeg-adv2.log`
8; scripts `refute-B2-jpeg/adversarial.py`, `adv2.py`; 'det' is sheet-h-detail, 'alt'
sheet-h-altalink, the one with DRI 32). None returned wrong bytes: every ROUNDTRIP row has
sha_in = sha_out.

| outcome | inputs |
|---|---|
| ROUNDTRIP | 7 bytes appended after EOI; markers appended after EOI; FF fill before EOI; EOI removed; APP/COM segments stripped (det, alt); a bit flipped before RST0 and before RST3; a zero byte before RST0; five bit flips in det's scan |
| NotReproducible | cut mid-scan; cut 1 B before EOI; cut mid-scan with DRI (22 intervals, 44 expected); cut inside the header, after the SOS header; SOI+EOI only; empty input; SOF0 to SOF2; RST out of order; DRI changed to 16; FF fill before RST0 (a legal JPEG refused, which is safe); DC symbols 48 (bad DC code); sampling factors changed, component 0 1x1 and component 2 2x2 (run past the block); precision 12; Nf 0 |
| raw exception (failed) | SOF height 0 and SOF width 0: ZeroDivisionError at jpeg_recode.py:611; DC Huffman symbols 30 and above: ValueError (negative shift count) at :638 |

Two findings failed. First, encode() let those raw ZeroDivisionError and ValueError escape
instead of NotReproducible; pack_e.py catches only NotReproducible (by reading), so such a
file would have stopped the pack rather than be stored. Second, the coverage: no real progressive JPEG was tested,
only the SOF2 patch of a baseline file, and no real Python 3.11 ran the decoder side, only
`ast.parse(feature_version=...)` checks (`refute-B2-jpeg/static_check.py`). The one 3.11-dependent call on the decoder side is
`int.from_bytes(s[:4])` with one argument, line 470 (byteorder defaults to 'big' from 3.11).

The fix: encode()
wraps huff_decode() in `except NotReproducible: raise` / `except Exception as e: raise
NotReproducible('parse: %r' % e)`, and the self-check decode() in `except Exception as e:
raise NotReproducible('decode: %r' % e)`. The decoder side between the seams is unchanged in
size (509 lines, 22,916 chars, above). That file's sha256 prefix is 6f5b0fecb247f594
(MEASURED, `shasum -a 256 bootstrap/stage5/codecs/jpeg_recode.py`), and it is the one the
pack of 2026-11-06 ran with. The encoder's own model pass between those two calls was not
wrapped; it was wrapped the same way
the same evening (`except NotReproducible: raise; except Exception as e: raise
NotReproducible('model: %r' % e)`). The current file's sha256 prefix is 201571b5dfbd430b
(MEASURED, the same command); the decoder side is untouched by both edits.

An earlier record: e.py's decode of the v1 blobs failed with KeyError 10 in huff_interval
(`rt-lzma-jpeg.log`) after pack_e's own decode check had passed; the logs do not say which
decoder text that e.py carried. The v2 round trip through e.py restored all six files
(`rt-lzma-jpeg2.log`).

## Not done

- The 32 adversarial inputs and the builder's test were not re-run against the file the pack
  ran with (6f5b0fecb247f594; its only run is the pack's, the same six blob sizes) nor against
  the current one (201571b5dfbd430b, the model pass wrapped).
- No real progressive JPEG, and no JPEG with 12-bit precision, non-interleaved scans or
  arithmetic coding, beyond the patched-marker inputs above.
- No run under a real Python 3.11; every run here is the venv's 3.15t.
- Speed not optimised: about 14-16 KB/s each way, so the six files take about 190 s of one
  core in each direction (ESTIMATE, the sums above).
- Ideas not tried: a two-layer mixer; image-specific block offsets as a model input (only
  their sign agreement was measured); paq8px-style prediction of the zigzag coefficients;
  luma-to-chroma contexts for the coefficients themselves (only the interior count has a
  cross-component context).

## Files

- `jpeg_recode.py`: the recoder; the decoder side between `# BEGIN DECODE SIDE` and
  `# END DECODE SIDE`, which e.py carries.
- `test_jpeg_recode.py`: the six files' round trip and the negative tests.
- `lab_jpeg.py`: the model-cost lab (ideal code lengths, per family with `--fams`, knobs as
  KNOB=VALUE).
- `sweep_jpeg.py`: runs lab_jpeg over a list of knob settings, one line each.
