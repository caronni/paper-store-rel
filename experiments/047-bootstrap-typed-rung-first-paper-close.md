# 047 — the deep-time typed rung: first close on paper (2026-10-20 evening)

*2026-10-26: the whole chain (stages 1-4) closed on paper with the v3 print: bootstrap/PAPER-2026-10-26.md; physical runs in docs/EXPERIMENT-LOG.md; the owed items below are lines of docs/TODO.md, Bootstrap. 2026-11-07: the loop closed to the release repository (stages 1 to 4 typed and photographed, stage 5 printed, scanned, VERIFIED and restored): the appendix below.*

STATUS: DONE by the owner on machine 1; one set of leaves, one typist (the
designer), one phone — evidence of existence, NO promotion. The account of
record is bootstrap/PAPER-2026-10-20.md (times, every retry, the photo
inventory, the transcript verbatim); rulings in bootstrap/RECORD-2026-10-20.md
(ruling 30 and the open data-alphabet question).

- **Printed:** the leaves of bootstrap build 3450f87f (bootstrap-leaves.pdf
  of `python3 bootstrap/build.py`): leaf 3 (a.py's listing), leaf 4 (the 48
  data lines), the three R2 leaves. Printer and route: NOT RECORDED at the time; the owner's recollection of 2026-10-26: the home HP M281, Preview.app with scale to fit (about 97 %), which did not matter for text leaves and bullseye pages (docs/EXPERIMENT-LOG.md).
- **Typed:** a.py in 9 minutes, three slips (missed `:` and `[`) caught by
  the self-dump codes; the 48 data lines by phone OCR and paste in about 30
  minutes, 71 attempts, 17 lines retyped, every slip caught by the Horner
  line check; a.py and r.py byte-identical to the build's.
- **Captured:** phone camera, 3072 × 4080, `djpeg -grayscale`
  to PGM: leaf 1 upright (uneven light), leaf 2 turned 90° (lens cap in
  frame), leaf 3 turned 90° in two half-page shots. Files and sha256 in the
  account; evidence in scratch/typed/ on machine 1 (not in git).
- **Decoded:** `python3 r.py` over three photos wrote b.py byte-identical to
  bootstrap/build/bundle/b.py (sha256 579e5f1c…); either half of leaf 3
  closes with leaves 1 and 2 (the owner's statement).
- **Owed:** the printer and route; the photos into the evidence archive;
  ruling 30 (a middle dot in every space of the listing); the data alphabet
  vs the face; a second typist.

## 2026-11-06/07 — the loop closed to the release repository (appended 2026-11-07)

STATUS: DONE by the owner on machine 1; one typist (the designer), one phone, one
flatbed; evidence of existence, no promotion. Python 3.15.2 throughout, the
free-threading build for holo3 only. The records: bootstrap/STAGE1-REVAMP-2026-11-06.md
(the stage-1 round and its typed run), bootstrap/stage5/README.md (stage 5),
docs/EXPERIMENT-LOG.md (the physical runs, one line each); the files in
scratch/typed-11-06/.

**Stages 1 to 4, 2026-11-07 00:04 to 00:49 (typed-11-06).**

- Printed: the stage-1 round's candidate print,
  bootstrap/build/sheets-stage1-round/print-2026-11-06.pdf (d856c9fe…, 6 pages,
  the layout before the sheet review of the same night), from the PDF in
  macOS Preview at 100 %, double-sided, on the HP M281.
- a.py: the 21 lines, 764 bytes, typed in 15 minutes without a mistake; the
  self-dump's 22 codes matched the sheet; the typed file equals the build's.
- The data sheet: 8 of its 32 lines typed in 10 to 15 minutes; line 24 was
  refused once, a lowercase y where the sheet has Y, and taken on the retype;
  lines 31 to 54 were pasted from the data QR at the prompts. b.py equals the
  build's, 3,508 B.
- b.py: four 12-megapixel pictures of the bullseye sheets with a phone camera,
  three of page 1 and one of page 2, no flash, djpeg to P5. Each closed c.py
  on its own (the owner): the transcript shows three of the runs, the two
  ultrawide pictures (2.02 mm, 1/24 s, ISO 208 and 275) holding 284 and 320
  blocks and the main-lens one (6.9 mm, 1/49 s, ISO 589) 612, against 219
  needed; c.py 17,988 B, b.py's first 3,058 bytes before the 14,930 B bundle,
  byte-equal to the chain's.
- c.py: two 50-megapixel pictures with flash, one of each stage-4 sheet (the
  main lens, 1/190 s, ISO 163 and 185; pitch 3.35 px). Page 0 alone placed 832 of
  840 tiles and certified 740 of 766 symbols, 26 short; page 1 completed the
  volume at 767: 201,522 B, sha256 3f96e581…, the record's. d.py (13,004 B)
  and d.ata (197,603 B) byte-equal to build/stage4's.
- d.py unpacked 134 files under release/, byte-equal to the stage-4 tree
  (diff -r clean). The unpack was not timed.

**Stage 5, 2026-11-07 01:38 to 15:06.**

- Printed on the HP M281: page 1 from the PDF in macOS Preview at 100 %,
  pages 2 to 9 as the duplex PostScript file through `lpr -o raw`. The sheets
  carry the length-prefixed framing of that morning (9,700,684 B).
- Scanned on the Canon flatbed at 1200 dpi, RGB, 10208 x 14032 px, TIFF:
  s5p1-1200-pdf.tiff and s5p2..9-1200-ps.tiff, 01:38 to 10:14.
- holo3, `confetti3.py decode --format C2-CMY-R0850@52x36 --dpi-force 1200
  --workers 8 --diag 8023`: the survey voted a printed pitch of 1/200 in
  against the declared row's 1/300 in, so the dpi was forced. Page 1 alone:
  NOT RECOVERED, 3,275 certificates, K 3,275 of 23,050. The resume on all nine
  scans: VERIFIED, 9,700,684 bytes, sha256 101b1630…, byte for byte the
  payload packed; K 23,202 of 23,050, 19,927 certificates (hi 10,467, lo
  9,460), every page calibrated 18 of 18 and supported 90 to 97 %; one address
  contradiction on page 5 tile 1,15, the payload unaffected; cpu 25,535.9 s
  on 8 workers; the payload written at 11:42 as s5p1-run; the diag folder
  holo3-e_knb9on kept beside it.
- The payload gave no hint what to do next: a one-off `pre-e.py s5p1-run`
  split it into e.py (40,219 B) and e.ata. Since the same afternoon the payload
  is an ustar archive of the two (bootstrap/stage5/README.md), so the finder
  sees the files.
- `python3 e.py OUT --stage4 release --jobs 8` restored the tree and printed
  the git lines: 2,052 objects written, commit 9c906f86 OK, tag
  release-1-export OK, HEAD detached at the commit, shallow.
- The timed re-run, 2026-11-07 22:53 to 23:57: e.py took 3,827.2 s on 8 jobs
  (63 min 47 s wall; 18,977 s user and 88 s system, 498 % cpu): text in 211 s, the three xzraw
  chunks at about 2,790 s each, py at 2,869 and 2,885 s, json at 3,097 s, md
  last at 3,714 s; 1,861 files, 51,037,462 B; tree id 27235d0d… OK. The
  simulated run of the record took 3,686.7 s on the same eight.
- Checked by the owner: `diff -r --brief -x .git ~/src/paper-store-rel OUT/`
  clean; the tag fetched from github.com/caronni/paper-store-rel with
  `git fetch --depth=1 … refs/tags/release-1-export` and `git diff
  --exit-code FETCH_HEAD` clean; the tree hash of FETCH_HEAD compared with a
  write-tree of OUT. The owner's score, 99 of 100: the missing point was the
  hint.

From a listing typed by hand to the public repository's tag, in one night and
one morning. Owed from this run: a stage-4 page closing the volume by itself from one
phone picture (page 0 came 26 symbols short, while the sheet review's clean
renders closed from either page alone); a second typist.

## Appendix, 2026-11-08 evening: the chain of the all-out run on paper (typed-11-08)

The owner's second round, from the sheets of 2026-11-08 (docs/EXPERIMENT-LOG.md,
the three lines of 2026-11-08; scratch/typed-11-08/): the compact vector print
of sheets-run5 (byte-identical to the build of record's) printed at 69 % two to
a side for pages 1 to 4, at 90 % for pages 5 and 6, and once more at 100 % for
the stage-4 page. Sheets 1 to 3 read from 12 MP phone photos of the 69 % print:
a.py typed (764 B, the build's sha), the data rows typed with the QR codes read
("feeling quite adventurous"), b.py and c.py equal to the records byte for byte.
Stage 4 at 90 % did not resolve for c.py (2.7 dots a cell; its pitch estimate
locked on the ten-cell beat of the resampling, 27.01 px); at 100 %, scanned at
600 dpi, c.py solved it completely (lattice 3.009 px a cell), and a 50 MP phone
photo of it gave a moderate recovery; d.py and d.ata equal build/stage4's byte
for byte, and d.py restored the 134-file tree.

Then the tree was used as the finder would: `stage-4-driver.py setup` built its
environment (Python 3.15.2, free-threaded), and `stage-4-driver.py decode
--format c3-k-r0547@35x24 --dpi 540 --workers 8` on the 90 % print's 600-dpi
scan, the one c.py had not resolved, declared at 540 dpi for the scale: 134 of
134 calibrated, 770 symbols certified of 767 needed, metadata rank 24, verified;
payload.bin 201,817 B, sha256 acc3edcb…, equal to build/stage4/payload.bin byte
for byte (release/release/run.16973/report.json). The chain of 2026-11-08 has
closed on paper from the typed listing to the restored receiver tree. Not on
paper from this run: stage 5 (its three rows verified in simulation; one cmy8
sheet printed on the M281 for completeness gave the expected 0 certificates),
and the bitmap print of record, which is not printed.
