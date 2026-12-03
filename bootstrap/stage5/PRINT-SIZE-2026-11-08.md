# The stage-5 print files: size, 2026-11-08

A reading and measuring record. Nothing in the build, the generator or the
print files changed. The owner's questions of 2026-11-08 evening: why is
cmy8's print.pdf 30 MB and cmy's 63 MB; can stage 5 be compressed better;
can the M281's planes be combined into one RGB image; would c2 bitmaps at
300 dpi take a quarter of the pixels.

Instruments and logs: `lab/print-size-2026-11-08/` (lab.py, lab2.py, the
gate checks, RESULTS.md with the full table, results.json, lab.log,
rgb-composite-reading.log; the checker's recomputation in check/).

## What the files are now (measured, build/sheets-run4/stage5/)

| Row | Pages | print.pdf | Stored per page | Coder | print-duplex.ps |
|---|---:|---:|---|---|---:|
| cmy r0850 (M281) | 9 | 63,612,029 B | three 1-bit toner masks, 4608x6656 dots, plus the 56x6656 header strip | CCITT G4 (pdfwrite's default for masks) | 130,241,856 B, ASCII85, LanguageLevel 2 |
| cmy8 r0775x0850x0700 (AltaLink) | 7 | 30,292,163 B | one DeviceCMYK image, 1 bit per component, K plane empty | Flate with pdfwrite's Predictor 15 | 217,035,192 B, ASCIIHex |
| k r0850 (M281) | 18 | 49,603,355 B | one 1-bit mask | CCITT G4 | 140,797,166 B, ASCIIHex |

Why cmy8 is the smaller PDF. Two causes, both in the container. cmy8
carries three streams per cell (eight states) and needs 7 pages; the cmy
family carries two streams over the three toners (§13.38 of
docs/HOLO-DESIGN.md) and needs 9 for the same 9,703,936 B payload. And
pdfwrite stores a 1-bit mask as CCITT G4, a fax coder that a random cell
field defeats (about 61 percent of raw), while the 4-component image cannot
go through G4 and gets Flate (about 37 percent of raw over the three live
planes). The PostScript files, the ones that go to `lpr -o raw`, are
uncompressed and sized by their dot counts alone.

## What the lab measured (page000 of each row; whole files extrapolated by page count)

- Every data plane of all three rows is constant over aligned 2x2 dot
  blocks: 0 non-uniform blocks. Each plane equals its one-sample-per-cell
  form blown back up, and equals the volume's page000_gt.npy bit for bit.
  Pilot cells and furniture are on the cell grid. The one exception is the
  56x6656 header strip (600-dpi glyphs; 4,460 to 5,237 non-uniform blocks),
  which stays at 600 dpi in every variant at a cost of 3.8 to 6.1 KB a page.
- In the cmy row the three toner masks never overlap (0 shared dots), so a
  four-state composite per cell reproduces the rendered colours exactly.
- In the cmy8 row the current 4 x 1-bit DeviceCMYK image carries the same
  sample bytes as a 4-bit Indexed image (index 8C+4M+2Y+K, verified byte
  for byte); combining planes gains nothing in raw size there.
- pdfwrite adds `/Predictor 15` under Flate to masks and to the DeviceCMYK
  image; PNG predictors work on bytes and spoil 1-bit data (cmy C mask
  1,266,870 B against 991,796 B plain zlib at 600 dpi). Indexed images get
  no predictor.
- CCITT G4 is the wrong coder at both resolutions: on the k plane at 300
  dpi it writes 2,018,392 B for 958,464 B of raw bits.
- At one sample per cell the data is close to incompressible: k 958,765 B
  against 958,464 B raw; the cmy composite 1,917,519 B against the 2-bit
  floor of 1,916,928 B; cmy8 2,908,467 B against the 3-bit floor of
  2,875,392 B. The floors assume random cell data, which the LDPC and
  fountain coding makes plausible and the zlib results support.
- The gate: all 44 variants (27 PostScript pages, 17 PDFs) render through
  ghostscript at 600 dpi (tiff24nc, colours compared) with 0 differing
  pixels against the current page000.ps; one changed cell shows as exactly
  4 pixels at the expected place in every row. The rebuilt page000 PDFs
  are within 700 B of the current files' per-page averages, so the
  extrapolation holds to about 1.5 percent.

The best measured forms, per page and extrapolated to the file:

| Row | Variant | Per page | Whole file | Now |
|---|---|---:|---:|---:|
| cmy | PDF, masks at 600 dpi, Flate (one pdfwrite flag) | 3,819,453 B | 34.4 MB | 63.6 MB |
| cmy | PDF, masks at one sample per cell, Flate | 2,830,516 B | 25.5 MB | 63.6 MB |
| cmy | PDF, one Indexed DeviceRGB image, 2 bits a cell, Flate | 1,923,169 B | 17.3 MB | 63.6 MB |
| cmy8 | PDF, DeviceCMYK at one sample per cell, Flate | 3,262,543 B | 22.8 MB | 30.3 MB |
| cmy8 | PDF, Indexed (CMYK or RGB lookup), 4 bits a cell, Flate | 2,916,541 B | 20.4 MB | 30.3 MB |
| k | PDF, mask at 600 dpi, Flate (one pdfwrite flag) | 1,493,065 B | 26.9 MB | 49.6 MB |
| k | PDF, mask at one sample per cell, Flate | 964,676 B | 17.4 MB | 49.6 MB |
| cmy | PS, three masks at one sample per cell, ASCII85 (LanguageLevel 2) | 3,717,172 B | 33.5 MB | 130.2 MB |
| cmy | PS, one Indexed image at one sample per cell, ASCII85 (LanguageLevel 2) | 2,509,663 B | 22.6 MB | 130.2 MB |
| cmy8 | PS, DeviceCMYK at one sample per cell, ASCII85 (LanguageLevel 2) | 4,924,527 B | 34.5 MB | 217.0 MB |
| k | PS, mask at one sample per cell, ASCII85 (LanguageLevel 2) | 1,302,109 B | 23.4 MB | 140.8 MB |

ASCII85 plus FlateDecode (LanguageLevel 3) saves a further 0.1 to 9 MB a
file over these; it has never been sent to either engine.

The 300-dpi question: a c2 plane at one sample per cell has exactly a
quarter of the samples (2304x3328 against 4608x6656). Compressed it is not
a quarter, because the 600-dpi files compressed mostly by removing the 2x2
duplication: k 2,755,742 B to 964,676 B a page (35 percent), cmy 7,068,003
B to 2,830,516 B as masks (40 percent) or 1,923,169 B as a composite (27
percent). The printed dots are the same when the image lands on an integer
dot offset and the RIP scales by exactly 2, which the pages satisfy
(offsets 176 and 180 dots); ghostscript confirms it, the engines' RIPs are
not measured on a 2x-scaled mask.

## One RGB image for the M281's three planes: on the record, no

The reader's answer, from experiments/041-m281-screen-routes.md,
experiments/043-m281-cmy-probe.md, docs/CMY-PROBE-M281.md,
docs/M281-COLOUR-2026-10-05.md, src/holo/gen/emit.py, src/holo/gen/ps.py
and src/holo/devices/registry.py (file:line in
lab/print-size-2026-11-08/rgb-composite-reading.log):

- The M281 interprets PostScript itself (PostScript 3017, LanguageLevel 3;
  041:116) into an 8-bit RGB contone page; the engine converts and screens
  below that. Every direct CMYK path is closed (M281-COLOUR:41-51; 041:156).
  Single toners lay solid only at particular device-RGB values (cyan and
  yellow at their corners, magenta at (240,0,192)); overlaps are screened
  everywhere (041:934-953). The rgb route therefore paints one opaque
  imagemask per plane in its rgb_solid colour and refuses families with
  overlap states (emit.py:136-177; ps.py:225-253); "image masks it is"
  (043:193).
- A composite carrying the same solid colours was printed twice. e041 S12
  (2026-10-05), an 8-bit Indexed DeviceRGB image: M, Y and K solid, the cyan
  corner screened (041:1047-1060, 1183-1193). e043 sheets 1 and 2
  (2026-10-11), a 2-bit Indexed image (I-2) beside the masks: in the cell
  bands all constructs were indistinguishable (043:53, 78), but the registry
  magenta (240,0,192) was solid as a mask (8.2 and 11.8) and screened in
  every image construct (33.5, 55.4, 44.5; 043:85, 88); on sheet 2 the image
  path was screened by magenta's own 165 lpi screen at all 24 values of the
  R 236-242 x B 188-198 grid, and it doubled the 212 lpi yellow the engine
  adds to cyan (043:163, 167). The engine runs a different colour conversion
  for image samples than for mask fill colours (043:100), and the margin
  moved between 10-05 and 10-11.
- Not yet measured: the image path at magenta B 176 (the mask plateau's
  midpoint; 043:97, 155) and a full page in the composite at today's values.
- Conclusion: the toner per cell would be the same, but the same RGB value
  lands off magenta's solid plateau on the image path and gets screened, so
  one composite image is not expected to print the dots the three masks
  print. A test print would settle it: one M281 sheet by raw 9100 with the
  real stage-5 field as three masks and as one 2-bit Indexed image at the
  registry values, plus image-path ladders (magenta R 240, B 150 to 196;
  cyan G 160 to 190) in the left, middle and right zones, read with the band
  instrument for magenta's own screen and the yellow stipple, and both
  constructs decoded. It passes if magenta's screen sits at the white floor
  in field and bars, the yellow stipple is no higher than the masks', and the
  cell error is no worse. An image-path plateau below B 188 would mean the
  composite needs its own rgb_solid triple.
- Filters: only ASCIIHex and ASCII85 have ever been printed on the M281
  (043:78); FlateDecode and RunLengthDecode were left out of the probes on
  purpose (CMY-PROBE-M281:151-155). The jobs declare LanguageLevel 2
  (ps.py:363). A PJL query on port 9100, as e041 did, would list the filters
  without paper.
- The cmy8 row on the AltaLink already prints as one composite DeviceCMYK
  image (emit.py:172-173).

## The options, none applied

1. The PDFs alone: `-dMonoImageFilter=/FlateEncode` in sheets_e.py's
   pdfwrite call, as print_vector.py already sets it. cmy 63.6 to 34.4 MB,
   k 49.6 to 26.9 MB, cmy8 unchanged. The PostScript sent to the printer
   does not change; the PDF's dots do not change.
2. The planes at one sample per cell, in the generator (src/holo/gen/ps.py
   put_bitmap and the DeviceCMYK image, scaled by 2 onto the same box).
   PDFs cmy 25.5, cmy8 22.8, k 17.4 MB; PostScript cmy 33.5, cmy8 54.8
   (ASCIIHex) or 34.5 (ASCII85), k 23.4 MB. Ghostscript renders the same
   dots; the engines have printed only 600-dpi masks so far, so the first
   such sheet is a test print.
3. One Indexed image for cmy: PDF 17.3 MB, PostScript 22.6 MB. Needs the
   test print above first.
4. FlateDecode in the PostScript (LanguageLevel 3): a few MB more, untested
   on either engine; a PJL query would tell.
