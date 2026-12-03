# Glossary

The words of paper-store, one meaning each, as the live documents use them
today. First written 2026-11-13.

How to use it:

- Live prose uses the headword. A retired synonym in new live prose is a
  defect. Where a word has several senses, live prose writes the qualified
  name the entry gives.
- The historical record (dated records, experiment writeups, reviews,
  retired designs, docs/archive/) keeps its own words and is not edited. A
  quote keeps its words.
- The sorting of documents into live and historical is in
  docs/GLOSSARY-SORTING.md.
- A name that is not settled is not used as a settled word in the main
  entries.

How an entry reads: one or two sentences of definition, then
**Unit / frame** (as the code has it), **Code** (identifier and path:line),
**Owner** (the document and section that define the word normatively, or
"none (this glossary)"), **Retires** (synonyms that should leave live prose,
with the reason), **Senses** (where the word has more than one, each with
the qualified name prose must use) and **Note** (a conflict or an open
question). Lines that do not apply are left out.

Paths are from the repository root. `API.md` and `SCHEDULE.md` are
src/holo/receiver/docs/API.md and src/holo/receiver/docs/SCHEDULE.md.

---

## Paper, print and scan

### AltaLink
The Xerox AltaLink C8245, the office colour laser printer, fixed-600; it
printed the cmy8 sheets H, I and J and the stage-5 cmy8 row.
- Code: `Printer(name="Xerox AltaLink C8245")` (src/holo/devices/registry.py:120).
- Owner: docs/PRINTED-FORMAT.md §2a; the devices registry.

### Canon LiDE 400
A flatbed scanner of the project, up to 4800 dpi, the one most captures come
from; "Canon captures" are its scans.
- Owner: none (this glossary).

### engine
The printer that made a print, e.g. the HP M281 or the Xerox AltaLink C8245;
the experiment log names it on every physical line.
- Code: `Printer` (src/holo/devices/registry.py:26).
- Owner: CLAUDE.md, Rules ("engine, what, file and sha256"); docs/PRINTED-FORMAT.md §2a.
- Senses: **engine** — a printer; **the receiver's engine** — src/holo/receiver/engine.py, the scheduler that births, prices and pops jobs (API.md §1).
- Note: the engine's print resolution is the [engine grid](#engine-grid).

### experiment log
docs/EXPERIMENT-LOG.md: one dated line per physical print or scan, with
date, engine, what, file and sha256.
- Owner: CLAUDE.md, Rules; docs/EXPERIMENT-LOG.md:3.

### face
A printed side; PAGE-FIELD-DESIGN uses it to stress that a page field
belongs to one side, not to a sheet.
- Owner: docs/PAGE-FIELD-DESIGN.md §2.2.
- Senses: **face** (printed) — the same object as [page](#page), which live prose prefers outside the page-field design; **typeface** — the bootstrap's sense ("OCR-B faces", bootstrap/README.md:291); write "typeface" there.

### M281
The HP Color LaserJet Pro MFP M281fdw, the home colour laser printer,
fixed-600; the engine of the stage-5 cmy and K rows.
- Code: `Printer(name="HP Color LaserJet Pro MFP M281fdw")` (src/holo/devices/registry.py:67).
- Owner: docs/PRINTED-FORMAT.md §2a; the devices registry.
- Retires: "HP CLJ M281fdw", "HP Color LaserJet MFP M281fdw" and the other long spellings in prose (one name: the M281; the registry name stays in code).

### page
One printed side carrying one [printed field](#printed-field) of one format
row; numbered inside its [volume](#volume) by the page index, the major term
of the [tile counter](#tile-counter).
- Unit / frame: page index 0 .. max_pages − 1.
- Code: `FormatRow.tile_counter(page, ty, tx)` (src/holo/receiver/format/identity.py:229); `tile_counter` (src/holo/format/layout.py:133).
- Owner: docs/PRINTED-FORMAT.md §1, §5; docs/PAGE-FIELD-DESIGN.md §2.2 ("A page is a printed FACE").
- Retires: "side" for a page (v1 word).
- Senses: **page** — the format page; **PDF page** — a page of a print file, which may be printed 2-on-1 or scaled (bootstrap print sets); **R2 page** — a stage-3 bootstrap page (see [R2 pages](#r2-pages)).
- Note: "face" is the same object; see [face](#face).

### platen placement
Where and how a piece of paper lay on the scanner bed for one capture.
- Owner: docs/PAGE-FIELD-DESIGN.md §0, §2.1.
- Note: always in full; bare "placement" is the receiver's [placement](#placement).

### print
A physical printing on an engine, logged in the experiment log.
- Owner: CLAUDE.md, Rules.
- Senses: **print** — the physical act or its paper; **print file** — the PDF or PostScript that is sent (bootstrap print-DATE.pdf); **print set** — see [print set](#print-set); **print of record** — see [set of record](#set-of-record).

### round trip
The simulated print, scan and decode of a print file; a physical run is
allowed only after it passes.
- Owner: CLAUDE.md, Rules ("only after the simulated round trip passes").
- Note: not the same word as a bootstrap [round](#round).

### scan
The physical act of scanning paper, and the image file it makes.
- Owner: docs/EXPERIMENT-LOG.md; API.md §9 (`holo3 decode SCAN...`).
- Senses: **scan** — the act, the CLI argument; **[capture](#capture)** — one scan file as receiver input (prefer it for the file in receiver and analyzer prose); **the scan stage** — the receiver's first decode attempt of a tile, `tiles.scan` (see [stage](#stage)); **order scan** — the bootstrap's exhaustive search over order tuples (bootstrap/COOKBOOK.md §3).

### scrap
A physical piece of a sheet, as cut or torn.
- Owner: none (this glossary).
- Senses: **scrap** — the paper piece as the receiver surveys it (docs/PAGE-FIELD-DESIGN.md §2.2 lists scraps among the axes evidence pools over); **fragment** — the format's word for what survives of a page, the tiles a reader still has ("fragment-recoverable", CLAUDE.md; "sub-page fragments", docs/HOLO-DESIGN.md §7.2; docs/PRINTED-FORMAT.md:601); **confetti** — a test set of many small scraps.
- Note: both words stay: a scrap is paper, a fragment is the part of a page's code that survives on it.

### sheet
One physical piece of paper, carrying one page per printed face, simplex or
duplex. The generator's own pages are emitted simplex (`/Duplex false`,
src/holo/gen/ps.py:373); sheet J and the stage-5 print-duplex jobs are
duplex.
- Code: `SheetLayout` (src/holo/gen/sheet.py:136), the emission placement of a field on paper.
- Owner: none (this glossary).
- Senses: **sheet** — the paper; **sheet H, I, J, S14, …** — a named test specimen (a printed page of one format row with its captures, analyzer/DESIGN.md:166); **data sheet** — the stage-2 bootstrap carrier (see [stage](#stage)).
- Note: "a printed sheet's row is immutable" (docs/HOLO-DESIGN.md §8) means the page's format row.

### volume
All pages of one format row that carry one payload envelope through one
fountain; at most 2^18 tiles. It has no in-band identity: two volumes of one
row are told apart only by conflicting certificates.
- Unit / frame: pages; tiles (at most 262,144).
- Code: `VolumeCode` (src/holo/core/fountain.py:289).
- Owner: docs/PRINTED-FORMAT.md §1; docs/HOLO-DESIGN.md §3 F12, F13, §6.3.
- Senses: **volume** — the coded object above; **bound volume** — the bootstrap design's book of leaves ("every printed volume", docs/BOOTSTRAP-DESIGN.md:481-482); write "bound volume" there.
- Note: the analyzer's "volume identity is the operator's" (analyzer/README.md:947) is the coded sense.

---

## Format and generation

### alphabet
The set of states a family may print: K {W, K}; cmy {W, C, M, Y}; cmy7 the
seven states W to MY; cmy8 all eight.
- Code: `CodecProfile` (src/holo/format/profiles.py:77).
- Owner: docs/CMY-DESIGN.md §1.1, §2.1.
- Retires: the alphabet names "cmyw", "cmy4", "cmy4-solid(C)" (retired for `cmy`, docs/CMY-DESIGN.md:22).
- Senses: **constellation** — the v1 paperholo word (docs/LAYERS.md, docs/PILOTS-DESIGN.md); the v1 specs keep it, holo-format prose says alphabet.

### cell
The smallest printed unit: a square of side the [pitch](#pitch), printed in
one [state](#state).
- Unit / frame: page cell (Y, X); in-tile cell (cy, cx); flat in-tile index cy·64 + cx in [0, 4096).
- Owner: docs/PRINTED-FORMAT.md §1, §2 item 5.
- Senses: **cell** — the format cell; **symbol cell** — the v1 spec's word (docs/DESIGN.md §4.1), kept there; in holo prose "symbol" is the fountain's; **module** — the bootstrap's printed square of 12 × 12 engine dots (docs/BOOTSTRAP-DESIGN.md:656), not a format cell.

### codec profile
The immutable per-tile format facts of one coding: alphabet, word states,
sites, dust, mapper unit and streams. A family is a constructor of codec
profiles.
- Code: `CodecProfile` (src/holo/format/profiles.py:77).
- Owner: docs/FORMAT-SPACE.md §5.
- Retires: bare "codec" (three senses in the record: this profile, the `codec_id` payload-engine family, holo2's record codec).
- Note: a printed row is a [coding](#coding), never a codec (docs/archive/holo2/DESIGN.md §3, kept as the rule).

### coding
The printer-independent half of a format: pitch, codec profile and
site count. `Format = coding × tile matrix`.
- Code: `Coding` (src/holo/format/descriptor.py:60).
- Owner: docs/FORMAT-SPACE.md §7; docs/HOLO-DESIGN.md §8.
- Senses: **coding** — the half above; **legacy coding id** — a v1 registry name such as `c2-r0700`, used with `--coding/--printer` and as `L:` rows.

### colour
Prose spelling of the word in new text. Identifiers, product names
("HP Color LaserJet"), file names (docs/COLOR-DESIGN.md) and quotes keep
"color".
- Owner: none (this glossary). A nit: PRINTED-FORMAT, FORMAT-SPACE and CMY-DESIGN write colour; HOLO-DESIGN and COLOR-INTEGRATION-DESIGN mostly write color. No ruling exists, so existing text is not swept.
- Senses: **colour row** — a row of a family that prints C, M and Y planes and no K; **CMY** (capitals) — the three-plane colour families together.

### emission
Rasterising cells to the engine's dots and writing PostScript. K pages are one
1-bit imagemask; colour pages go by the engine's route: `cmyk1` (one
DeviceCMYK image, K zero) or `rgb` (three single-toner imagemasks, cmy only).
The route never enters a seed or the ground truth.
- Code: `PSDoc` (src/holo/gen/ps.py:146); `Printer.rgb_solid` (src/holo/devices/registry.py:38).
- Owner: docs/HOLO-DESIGN.md §3 F15; docs/PRINTED-FORMAT.md §11, §12.4-12.5.
- Senses: **emission route** — `cmyk1` or `rgb`; **placement route** — the receiver's tag on a placement (see [placement](#placement)).

### family
The closed set of codec families: `k` (one stream, W/K), `cmy7` (one joint
stream, 11 bits per 4 cells), `cmy8` (three plane streams, pooled fountain)
and `cmy` (two label-bit streams over W, C, M, Y, pooled fountain).
- Code: `Family` (src/holo/format/profiles.py:32 and src/holo/receiver/format/identity.py:14; two enums).
- Owner: docs/FORMAT-SPACE.md §5, §19; docs/CMY-DESIGN.md §2.0.
- Retires: family for a site count (docs/HOLO-DESIGN.md:332, "v0.2: family = density rung only"; say site count p); "CMY7", "CMY8" in capitals as family tokens in new prose (the token is lower case).
- Senses: **format family** — the enum above; **[fact family](#fact-family)** — a snapshot's fact classes; **arm family**, **field family**, **patch family** — the analyzer's groups of arms (analyzer/README.md §2.1b, analyzer/DESIGN.md §4.6); **scheduler family** — API.md's 13 descriptor families; **code family** — the v2 LDPC families F1 to F5 (docs/INNER-CODE-SYNTHESIS-2026-10-27-RECORD.md §14).

### format id
The identity string `coding-id "@" tiles_y "x" tiles_x`, with
`coding-id = pitch "-" family ["-" rungs] "-p" sites "-v" gen`. The
canonical spelling is the row-seed payload; the display spelling is for
people and is never stored or seeded.
- Code: `canonical_coding_id` (src/holo/format/lattice.py:135); `FormatRow.row_id`, `display_id` (src/holo/receiver/format/identity.py:187).
- Owner: docs/FORMAT-SPACE.md §6, §16; docs/PRINTED-FORMAT.md §3.
- Senses: **canonical id** (code: `row_id`) — reduced rational pitch, sites and gen always written; **display id** — class names, defaults left out.

### format ref
Any string that resolves to a format: an `L:` fossil reference, a bare
legacy id, or a v2 format id (display or canonical).
- Code: `resolve_format_ref` (src/holo/format/resolve.py:33; receiver src/holo/receiver/format/identity.py:569); CLI `--format`, analyzer `--format-ref`.
- Owner: docs/FORMAT-SPACE.md §10.

### format row
One printed format, complete: everything needed to generate or read a page.
Rows are append-only; a printed page's row never changes.
- Code: `FormatSpec` (src/holo/format/descriptor.py); `FormatRow` (src/holo/receiver/format/identity.py:187).
- Owner: docs/HOLO-DESIGN.md §8; docs/FORMAT-SPACE.md §6-7.
- Senses: **format row** — the format; **row** (scheduler) — see [row](#row).
- Note: docs/HOLO-DESIGN.md §8 lists a row's contents in older words (cell size, density rung, rate); FORMAT-SPACE's grammar is the current list.

### fossil
A printed v1-namespace identity that is not v2 grammar; matched byte for
byte under the `L:` prefix, never parsed, never emitted for a new volume.
- Code: src/holo/format/fossils.py; `L_PREFIX` (src/holo/receiver/format/identity.py:21).
- Owner: docs/FORMAT-SPACE.md §8; docs/PRINTED-FORMAT.md §3.

### generation
The append-only semantic bundle of a family, spelled `v{G}` in a format id;
v1 is the frozen default of every family today.
- Code: `_DEFAULT_GEN` (src/holo/receiver/format/identity.py:124).
- Owner: docs/FORMAT-SPACE.md §3, §6.
- Senses: **format generation** — `v{G}`; **generation** (the act) — producing sheets, src/holo/gen; **pose generation** — the receiver's per-window counter, +1 on every adopting placement fold whose affine changed (API.md §2); **window generation** — the pose generation a field observation was measured at (`FieldObservations.window_generation`, src/holo/receiver/data.py:296); **tile-lane generation** and **footing generation** — the receiver's attempt counters (API.md §2 AttemptFact); **snapshot generation** — `facts.npz.bak` keeps the previous one (API.md, the opening); **[cascade generation](#cascade-generation)** — a certificate's depth in the analyzer's cascade; **`-v0` / `-v1` row suffix** — per-stream versus pooled fountain on colour fossils.
- Note: "format v1" (the printed format), the `holo/v2/` seed namespace and the `-v1` id suffix are three different version numbers; write the noun with the number. The owner's "rewriting their generation to 1" (2026-11-13) is the code's ordinal (`CARRIED_FIELD_ORDINAL`, analyzer/merge_facts.py:137).

### golden
A committed reference output (tests/holo/ bitmaps, edge arrays, ids) that
the format's code must reproduce; goldens are bumped, never edited.
- Owner: docs/PRINTED-FORMAT.md, the opening ("the code and its goldens win"; "goldens — bump-don't-edit") and §13 ("A second generator is conformant iff it matches the goldens").
- Note: code that no longer matches a golden is a format fork (docs/PRINTED-FORMAT.md:445).

### header
The format has none: no headers, finder patterns, quiet zones, version
bytes, nonce or printed seed. Identity is implicit.
- Owner: docs/PRINTED-FORMAT.md §1; docs/DESIGN.md R3.
- Senses: **bootstrap header** — the overt leaf header and the R2 page header (docs/BOOTSTRAP-DESIGN.md); **ledger header** — the analyzer ledger's first row.

### job
One PostScript file the generator emits, one per page, with an 8-hex
`jobid` in its title; not format.
- Code: `PSDoc(jobid=...)` (src/holo/gen/ps.py:146).
- Owner: docs/PRINTED-FORMAT.md §11.
- Senses: **print job** — a file sent to an engine (in the bootstrap print set, one stage-5 row's print files); **job** (receiver) — a pure function the receiver's engine pops and runs (API.md §1, SCHEDULE.md); **`--jobs`** — a worker count in bootstrap tools.

### keystream
AES-128 of a structured counter `[domain:8][aux:8][major:24][u:32][v:32][zero:24]`
under the key SHA-256(`holo/v1|` ‖ seed)[0:16]; every format-defining bit is
a pure function of its address.
- Code: src/holo/core/keystream.py:87-125; src/holo/core/keystream_spec.py.
- Owner: docs/HOLO-DESIGN.md §5; docs/PRINTED-FORMAT.md §4.
- Senses: **keystream domain** — byte 0 of the counter, one per use (1 payload scramble to 15 colour block assign); **scramble** — the XOR of data cells (domain 1, absolute cell address) or of address-word values (domain 2, site-local, periodic per tile) by the keystream; **dither** — the per-stream XOR of a colour row's transmitted bits (domain 11 for cmy7, 13 for cmy8 and cmy; `DOMAIN_CMY7_DITHER`, `DOMAIN_CMY8_DITHER`, src/holo/core/keystream.py:97, :99). A [page domain](#page-domain) is not a keystream domain.

### manifest
The optional `manifest.json` the generator writes beside the pages: emission
facts such as engine dpi and paper profile. It is not receiver authority.
- Code: src/holo/gen/manifest.py.
- Owner: docs/HOLO-DESIGN.md §6.2; docs/FORMAT-SPACE.md §2 principle 4.
- Senses: **manifest** (generation) — above; **export manifest** — the timestamp-free file analyzer export-facts and merge-facts write beside a snapshot.

### mapper
The frozen map from a stream's bits to cell states: K 1 bit per cell; cmy8
3 presence bits per cell; cmy 2 label bits per cell; cmy7 packs 11 bits into
4 radix-7 cells.
- Code: `cmy7_map`, `cmy8_map`, `cmy_label_states` (src/holo/core/channel.py:262, :147, :207); `CMY7_BITS_PER_PACK` (:55).
- Owner: docs/PRINTED-FORMAT.md §12.2-12.5.
- Note: the module that owns the mapper is named channel.py.

### paper profile
The media and margins an emission places a field on; an emission fact, not
identity.
- Code: `PaperProfile` (src/holo/gen/sheet.py:41); held by `SheetLayout` (src/holo/gen/sheet.py:136).
- Owner: docs/FORMAT-SPACE.md §9.

### payload
The user's data bytes, inside the [envelope](#envelope): what comes out of
the fountain for the end user.
- Owner: docs/HOLO-DESIGN.md §7.
- Retires: "payload cells" for the cells that carry the codewords (say [data cells](#data-cell); the owner, 2026-11-13).
- Senses: **payload** — the data; **seed payload** — the canonical id inside the row seed (docs/PRINTED-FORMAT.md §3); **payload scramble** — keystream domain 1.

### payload profile
The user taxonomy rocksolid / resilient / high-volume / max, per (printer,
scanner class), each resolving to a coding, a source fraction and a promise.
- Code: src/holo/devices/profiles.py.
- Owner: docs/HOLO-DESIGN.md §8.
- Note: other "profiles" are [codec profile](#codec-profile) and [paper profile](#paper-profile); never bare.

### pitch
The edge of a cell as an exact rational of an inch, spelled `{n}i{d}`
canonically (`1i300`); c1 to c4 are named classes for display and input. It
is the format's one physical quantity.
- Unit / frame: inch, an exact `Fraction` (`pitch_in`); micrometres for display only.
- Code: `FormatRow.pitch_in` (src/holo/receiver/format/identity.py:194); `PITCH_CLASSES` (src/holo/format/lattice.py:50).
- Owner: docs/FORMAT-SPACE.md §4; docs/PRINTED-FORMAT.md §2a.
- Retires: "cell size" and "cell size c" (docs/HOLO-DESIGN.md §4.1, before pitch became an exact rational).
- Senses: **pitch** — the format quantity; **declared pitch** — pitch × declared scan dpi, in pixels per cell (`RegionFrame.pitch_native_px`); **`pitch_px`** — a fitted pitch, the mean of the lengths of the two columns of a 2 × 2 (`page_map.pitch_of`, src/holo/receiver/lib/page_map.py:156): a placement's, native px per cell, stored as `page_map.native_pitch_px` of its native affine at birth and at every revision (`Placement.pitch_px`, API.md §2), and a pose's, level px per cell, read off its 2 × 2 and not stored (`Pose.pitch_px`); **region pitch** — the median of a region's placements' `pitch_px` (API.md §6a). In receiver prose say which.

### plane
A physical toner layer, C, M or Y (and K), with its own registration,
photometry and failure physics.
- Unit / frame: keystream plane index `'CMYK'.index(plane)`, C=0 M=1 Y=2 K=3; a cmy8 stream's fountain aux is a different number (1, 2, 3).
- Code: `PLANE_ORDER` (src/holo/core/channel.py:49); `PLANE_K` (src/holo/core/keystream.py:102); `CMY_PLANE_ORDER` (src/holo/receiver/format/identity.py:90).
- Owner: docs/CMY-DESIGN.md §1.4; docs/HOLO-DESIGN.md §5.3.
- Senses: **plane** (ink plane) — above; **`PlaneRaster.plane`** — the code's name for one sensor channel of a capture at one level, values {g, y, r, g, b} (API.md §2); prose says [channel](#channel) for it.
- Note: in cmy8 a stream is a plane; in cmy two streams cover three planes (docs/CMY-DESIGN.md §1.4).

### printed field
The rectangle of `64·tiles_y × 64·tiles_x` cells placed on a page inside the
margins.
- Unit / frame: cells; placed in engine dots.
- Code: `derive_field` (src/holo/format/layout.py; src/holo/receiver/format/identity.py).
- Owner: docs/PRINTED-FORMAT.md §1; docs/FORMAT-SPACE.md §7.
- Senses: **printed field** — above; **[page field](#page-field)** — the per-plane registration displacement (docs/PRINTED-FORMAT.md:850 keeps them apart).

### row seed
The seed of a format row: `holo/v2/` + the canonical format id (v1 fossils:
`holo/v1/<coding_id>/<cells_y>x<cells_x>`). It keys everything that depends
on the row.
- Code: `SEED_NAMESPACE` (src/holo/receiver/format/identity.py:26); `FormatRow.seed`.
- Owner: docs/FORMAT-SPACE.md §6 "Seeds"; docs/HOLO-DESIGN.md §5.1.
- Note: the receiver's placement "seeds" (`consult_seeds`) are another thing; see [consult](#consult).

### site seed
The seed of the site construction, `holo/v1/sites/p{p}`: keyed by the site
count alone and shared across families and namespaces.
- Code: `SITES_SEED_TEMPLATE` (src/holo/receiver/format/identity.py:31); `sites_seed`.
- Owner: docs/FORMAT-SPACE.md §6 "Seeds".
- Retires: "family seed" (renamed 2026-08-30: it has nothing to do with the `Family` enum, docs/FORMAT-SPACE.md:303-308).
- Note: src/holo still spells it `family_seed` (code and the manifest key).

### state
The printed value of one cell, numbered by presence bits `C + 2M + 4Y`
(W=0, C=1, M=2, CM=3, Y=4, CY=5, MY=6, CMY=7); K rows use W=0, K=1.
- Code: `CMYState` (src/holo/core/channel.py:36).
- Owner: docs/CMY-DESIGN.md §1.4, §1.5; docs/PRINTED-FORMAT.md §1.
- Senses: **cell state** — above; **decode state** — the receiver's store and its snapshot; **LFSR state** — the metadata register.
- Note: the e041/e042 instruments number W=0 C=1 M=2 Y=3, a different numbering (docs/CMY-DESIGN.md §1.5).

### stream
A logical certified unit: one LDPC codeword per tile, one rung, one share of
the fountain, its own certificates. K and cmy7 have one stream (`main`);
cmy8 three (C, M, Y); cmy two (hi, lo).
- Code: `StreamProfile` (src/holo/format/profiles.py:46); `StreamFact` (src/holo/receiver/format/identity.py:158).
- Owner: docs/CMY-DESIGN.md §1.4, §2.2; docs/PRINTED-FORMAT.md §12.5.
- Senses: **toner stream** — a stream that is one plane (cmy8); **label stream** — a stream of one label bit (cmy); **fountain source stream** — the envelope's bytes (docs/HOLO-DESIGN.md §7.1), say "the envelope" instead.

### tile
A 64 × 64 block of cells. It carries its pilots (the address word, and dust or filler) and one
LDPC codeword per stream; partial tiles do not exist.
- Unit / frame: tile (ty, tx) on the page; in-tile cell (cy, cx).
- Code: `TILE_CELLS = 64` (src/holo/format/layout.py:29; src/holo/receiver/lib/geometry.py:7).
- Owner: docs/HOLO-DESIGN.md §3 F1; docs/PRINTED-FORMAT.md §1-2.
- Retires: "period tile", "word tile", "tile slot" (the v1 pilot tile, ruled 2026-07-10 in docs/LAYERS.md:107-113; v1 prose only).
- Senses: **tile** — the format tile; **pilot tile** and **LDPC tile** — v1 paperholo's two grids (60 and 64 cells), history only.

### tile grid
The page's grid of tiles. The page field is stored on it, its value at the
tile centre, read bilinearly between centres.
- Unit / frame: tiles; the lookup for a cell index U is `(U + 1/2)/64 − 1/2`, the cell's centre.
- Code: `tile_of_cell` (src/holo/receiver/lib/geometry.py:169); `plane_field.evaluate` (src/holo/receiver/lib/plane_field.py:857).
- Owner: docs/HOLO-DESIGN.md §3 F1; docs/PAGE-FIELD-DESIGN.md §2.4, I11.

### tile matrix
`TY × TX`, the number of tiles of the field: the geometric part of format
identity, spelled `@TYxTX`.
- Owner: docs/FORMAT-SPACE.md §7 ("`Format = coding × tile matrix`").
- Note: v1 seeds name geometry in cells (`<cells_y>x<cells_x>`), v2 ids in tiles.

### toner
The powder a laser engine lays on the paper. A cell is inked when any toner is
present; polarity: nonzero = toner = bit 1.
- Owner: docs/PRINTED-FORMAT.md §1.
- Retires: "colorant" (v1 only).
- Note: "ink" stays in fixed phrases: ink polarity, ink plane, "the pose's ink".

---

## Sites

### address word
The per-tile BCH codeword printed on the 100 word sites: an 18-bit tile
counter and 5 zero pads, BCH(127,50,t=13) shortened to (100,23), XORed with
a site-local scramble.
- Code: `encode_word`, `decode_word` (src/holo/format/pilots.py:166, :293); src/holo/core/bch.py.
- Owner: docs/PRINTED-FORMAT.md §7; docs/HOLO-DESIGN.md §3 F2-F3, §4.3.
- Retires: "pilot word" (rare; the keystream domain label pilot word values stays in docs/HOLO-DESIGN.md §5.3).
- Senses: **address word** (also bare "word" in format prose) — above; **metadata word** — see [metadata](#metadata); **mapper word** — cmy7's 11-bit value; **info word** — LDPC information bits. Qualify every sense but the first.

### balance law
cmy's dust rule: each dust site takes the first of M, Y, W, C whose count
among the tile's word states and earlier dust is lowest.
- Owner: docs/PRINTED-FORMAT.md §12.5; docs/CMY-DESIGN.md (R3).

### base cycle
The canonical list of states a cmy7 or cmy8 tile's dust repeats before its
address-keyed extras: the states the word never prints.
- Code: `CMY7_DUST_CYCLE`, `CMY8_DUST_CYCLE` (src/holo/receiver/format/identity.py:95-96); the profile field `dust_base_cycle`.
- Owner: docs/PRINTED-FORMAT.md §12.1.
- Retires: "dust cycle" in prose (PRINTED-FORMAT §12.1 and the profile field say base cycle; the constants say DUST_CYCLE and are code).

### data cell
A cell of a tile that is not a pilot: one of the 4096 − p cells that carry
the bits of the tile's LDPC codewords. Data cells and pilot cells together
are the tile.
- Unit / frame: in-tile cell (cy, cx); flat index over the non-site cells.
- Code: `payload_cells`, `payload_flat` (src/holo/receiver/format/identity.py); `cargo_site_mask` (src/holo/receiver/plugins/color_sites.py:27).
- Owner: this glossary, by the owner's ruling of 2026-11-13 ("how about 'data cells' in contrast to 'pilot cells' ?"); docs/PRINTED-FORMAT.md §8 for the slot mapping onto them.
- Retires: "cargo" and "cargo cells" (the owner: "i don't like 'cargo' one bit. it's just a synonym to payload and confuses me."); "payload cells" (payload is the user's data; these cells carry coded bits).
- Note: the code keeps both old words in names.

### dust
The p − 100 pilot sites of a colour row that are not word sites, drawn under that p's
site seed, carrying known states (the base cycle for cmy7 and cmy8, the
balance law for cmy).
- Code: `dust_site_cells_yx` (src/holo/format/pilots.py:123); `DOMAIN_COLOR_DUST_ORDER` (src/holo/core/keystream.py:95).
- Owner: docs/PRINTED-FORMAT.md §6, §12.1, §12.5; docs/HOLO-DESIGN.md §4.2.
- Note: K rows have no dust; their extra sites are [filler](#filler).

### filler
The p − 100 pilot sites of a K row that are not word sites: collision-free cells
(keystream domain 5) carrying known bits (domain 3).
- Code: `filler_site_cells_yx` (src/holo/format/pilots.py:77); `DOMAIN_FILLER_SITES`, `DOMAIN_FILLER_VALUES` (src/holo/core/keystream.py:89-91).
- Owner: docs/PRINTED-FORMAT.md §6; docs/HOLO-DESIGN.md §4.2.

### furniture
Retired by the owner on 2026-11-13 ("i do not like furniture as a term. go
for pilots."). The p cells of a tile that carry known content are its
[pilots](#pilot); the axis is the pilot density.
- Senses still in live text, which are not pilots and were left: **page furniture** — the non-data marks of a page: v1's strips, headers and training bands (docs/PILOTS-DESIGN.md), the R2 page's bullseyes, clock track and header row (docs/BOOTSTRAP-DESIGN.md), the marks and labels of a characterisation sheet (docs/CHARACTERIZE-DESIGN.md §5.1).
- Note: the historical record keeps the word, and so do quotes, rulings, changelog lines and measurement records inside live documents. So does the code, in names and values (`furniture_kind`, `anchors="furniture"`).

### label bits
cmy's two bits per cell: hi = [state ∈ {C, M}], lo = [state ∈ {C, Y}];
each is one label stream.
- Code: `cmy_label_states` (src/holo/core/channel.py:207).
- Owner: docs/CMY-DESIGN.md §2.2; docs/PRINTED-FORMAT.md §12.5.
- Senses: **label bit** — above; **label** (receiver, analyzer) — a known cell value used for calibration or training; write "calibration label" there.

### pilot
A cell of a tile whose content the format fixes, so that a reader knows it
before any decode: the 100 word sites of the address word, plus the p − 100
dust sites (colour rows) or filler sites (K rows). A tile's pilots sit at
the same positions in every tile of one site count. They serve acquisition,
addressing and calibration.
- Unit / frame: in-tile cell (cy, cx); p pilots per 4096-cell tile.
- Code: src/holo/format/pilots.py (the word, filler and dust constructions); `SiteGeometry` (src/holo/receiver/format/identity.py:239).
- Owner: this glossary, by the owner's ruling of 2026-11-13 ("the pilot is composed of address words / address bits and dust."); docs/HOLO-DESIGN.md §3 F4; docs/PRINTED-FORMAT.md §6.
- Retires: "furniture" (the owner, 2026-11-13); "reference sites" in prose (the coordinate study's word; the code keeps `pose.fragment_reference_sites`); "known sites" as a name (`Coding.n_filler`'s comment, src/holo/format/descriptor.py:63).
- Senses: **pilot**, **pilot site** — above; **word site** — one of the 100 pilots that carry the address word; **pilot density** — the p axis, see [site count](#site-count); **reference values** — the known values the receiver's `ReferenceField` holds at the pilots; **v1 pilot lattice** — paperholo's sparse period-60 lattice with its window code (docs/PILOTS-DESIGN.md), history only.
- Note: docs/HOLO-DESIGN.md §4.2 "Pilot sites" says "Exactly **100 sites per 64×64 tile**": that is the floor, the word sites. The keystream's `DOMAIN_PILOT_VALUES` and `DOMAIN_PILOT_SITES` serve the word sites only, beside `DOMAIN_FILLER_SITES` (src/holo/core/keystream.py:88-91); they are frozen labels.

### presence bits
cmy8's one bit per plane per cell; the cell state is their sum `C + 2M + 4Y`.
- Code: `cmy8_map` (src/holo/core/channel.py:147).
- Owner: docs/PRINTED-FORMAT.md §12.2.

### site
A cell position inside a tile reserved for a pilot.
- Code: `N_WORD_SITES` (src/holo/format/pilots.py:47).
- Owner: docs/PRINTED-FORMAT.md §6; docs/HOLO-DESIGN.md §4.2.
- Senses: **word site** — one of the 100 per tile, one per cell of a 10 × 10 quota grid, carrying address-word bit i at site index i; **dust site**, **filler site** — the p − 100 others; **site count** — p.

### site count
p, the number of pilot sites per tile: 100 word sites + p − 100 dust or
filler, spelled `-p{p}` in every canonical id; defaults k p100, colour p120;
100 ≤ p ≤ min k_bits − 34. p is a free per-row axis, not just the defaults.
- Unit / frame: cells per 4096-cell tile (density p/4096).
- Code: `FormatRow.n_sites` (src/holo/receiver/format/identity.py:195).
- Owner: docs/FORMAT-SPACE.md §3, §5, §18; docs/PRINTED-FORMAT.md:463 ("`p` = site count"); docs/P-AXIS-DESIGN.md.
- Retires: "density rung" (docs/HOLO-DESIGN.md:192, :332, :542; collides with the LDPC rung; FORMAT-SPACE §3 keeps the rung axis and the p axis apart).
- Senses: **pilot density** — the name of the p axis (the owner, 2026-11-13; also docs/HOLO-DESIGN.md:530, :540); "furniture density" is retired with [furniture](#furniture); **F** — docs/HOLO-DESIGN.md §4.2's filler count, F = p − 100.

### slot mapping
The per-tile affine bijection that places transmitted LDPC bit j at
`nonsite[(a_t·j + b_t) mod T]`, T = 4096 − p, keyed by the tile counter
(keystream domain 6).
- Code: `DOMAIN_SLOT_PERM` (src/holo/core/keystream.py:92).
- Owner: docs/HOLO-DESIGN.md §3 F16, §4.4; docs/PRINTED-FORMAT.md §8.
- Senses: **slot mapping** (HOLO-DESIGN F16 and §4.4) and **slot permutation** (PRINTED-FORMAT §8, HOLO-DESIGN §13, API.md) — two accepted names for the same object.

### tile counter
The 18-bit flat tile address `c = page·tiles_per_page + ty·tiles_x + tx`.
It is the address word's message, the keystream major of per-tile domains,
and the ESI of a single-stream row.
- Code: `COUNTER_BITS` (src/holo/format/layout.py:31); `tile_counter` (src/holo/format/layout.py:133).
- Owner: docs/PRINTED-FORMAT.md §5; docs/HOLO-DESIGN.md §3 F12.
- Senses: **tile address** — (page, ty, tx); **cell address** — (page, Y, X); **keystream address** — the counter fields of [keystream](#keystream). Qualify bare "address".

### word gate
The cold acceptance test of an address word: the 5 pads decode to zero and
the BCH decode succeeds; a wrong row descrambles to coin flips and refuses
here.
- Owner: docs/HOLO-DESIGN.md §4.3, §4.5.

---

## Coding

### bank
One CRC over one or more shortened mother-code children. K, cmy8 and cmy
streams are one-child banks; cmy7's stream is a three-child bank.
- Code: `FecBankProfile`, `FecChildProfile` (src/holo/core/ldpc/frame.py).
- Owner: docs/FORMAT-SPACE.md §5.
- Senses: **bank** — the object; **bank id** — the identity string `{family}[-{plane}]-{rungs}-p{p}-v{G}` that enters certificate identities (docs/FORMAT-SPACE.md §6).

### BP
Belief propagation, the LDPC decoder: min-sum, then sum-product, for a
number of iterations (60 in the scan stage, 150 in the retry stages).
- Code: src/holo/receiver/lib/ldpc.py.
- Owner: API.md §1 (`ldpc.py`), §2 (`AttemptFact` stages); analyzer/DESIGN.md §6 (L0-L2).

### certificate
A tile-stream whose hard vector satisfies every parity check of its LDPC
code and its CRC-32. Only syndrome and CRC may certify; any decoder may
propose. Two certified values at one key are a fatal integrity error.
- Unit / frame: one per tile-stream key (page, ty, tx, stream).
- Code: `Certificate` (src/holo/receiver/data.py:428), `(page, ty, tx, stream_id, user_bits, source)`; `CertKey` (src/holo/receiver/data.py:13).
- Owner: docs/HOLO-DESIGN.md §3 F13, §6.3; API.md §2 "Outcome side"; analyzer/DESIGN.md §0.3.
- Retires: "cert" in prose (code abbreviation only).
- Senses: **certificate** — above; **certified_list** — an analyzer verdict from a list-decoding rung, a certificate with a quarantined count (analyzer/DESIGN.md §0.3); **mint** — the verb for making a new certificate.
- Note: a certificate carries no geometry and no capture id, so it holds on any scan of the same volume.

### close
Solving the fountain from the certificates: metadata trust, GF(2)
elimination per (block, group), envelope unwrap. Status verified, open,
unsupported or integrity_failure.
- Code: `close_volume` (src/holo/receiver/format/close.py:550).
- Owner: API.md §5 `format/close`, §6a; analyzer/DESIGN.md §6a.
- Senses: **volume close** — above; **`analyzer close`** — the subcommand; **closed on paper** — the bootstrap's end-to-end recovery of a stage or of the chain from physical paper.

### code rate
The fraction of information bits of a code. Three numbers exist per rung:
the rung's name (r0550 "0.55"), the mother rate k/4096 and the transmitted
rate (k − p)/(4096 − p).
- Code: `LADDER` (src/holo/core/ldpc/construct.py:69), e.g. r0550 has k = 2240, 0.547.
- Owner: docs/PRINTED-FORMAT.md §8.
- Note: a v1 rung token is a target rate snapped to Z; r0550 and r0547 both have k = 2240 and are different codes. Say which of the three rates.

### column groups
For a pooled row whose streams differ in width, the widest stream's symbol
of S bits is split into Z column groups; a narrower stream's tile carries
fewer consecutive groups. The close solves per (block, group).
- Code: `ColumnGroups` (src/holo/core/column_groups.py:24).
- Owner: docs/CMY8-COLUMN-GROUPS.md; docs/HOLO-DESIGN.md §3 F8; docs/PRINTED-FORMAT.md §12.2.
- Note: the LDPC circulant size, 64, was also written Z; docs/PRINTED-FORMAT.md §8 writes it out since 2026-11-14, so that Z has one meaning there.

### envelope
The fountain's source bytes: `SHA-256(data) ‖ len(data) as u32 BE ‖ data`,
zero-padded to K·S bits. A volume that closes has checked its own bytes.
- Code: src/holo/format/envelope.py (`OVERHEAD_BYTES` :28).
- Owner: docs/HOLO-DESIGN.md §7.1; docs/PRINTED-FORMAT.md §10.
- Retires: "fountain source stream" for these bytes (say envelope).

### ESI
The encoding symbol index of the fountain: the tile counter for a
single-stream row, `c·n + s` for a pooled row (n streams, s the stream
index).
- Owner: docs/PRINTED-FORMAT.md §5; docs/HOLO-DESIGN.md §3 F8.

### fountain
The outer code, fountain-v2: a systematic dense random-linear code over GF(2)
over the whole volume, in blocks of at most 16,384 source symbols, with
per-page exact block quotas.
- Code: src/holo/core/fountain.py (`VolumeCode` :289, `BLOCK_K_MAX` :126).
- Owner: docs/HOLO-DESIGN.md §3 F8, §7.2; docs/PRINTED-FORMAT.md §10; docs/CMY8-POOLED-FOUNTAIN.md; docs/CMY8-COLUMN-GROUPS.md.
- Senses: **fountain-v2** — above; **fountain-v1** — `ESI mod B` (docs/FOUNTAIN-DESIGN.md), replaced; **RaptorQ** — the v1 spec's named choice (docs/DESIGN.md §7.1), never built, not fountain-v2; **pooled fountain** — one fountain over all streams of a colour `-v1` row; **per-stream fountain** — the `-v0` colour fossils, one per plane.

### fountain block
One of the B = ceil(K/16384) blocks of the fountain, each solved alone.
- Code: `BLOCK_K_MAX` (src/holo/core/fountain.py:126); `DOMAIN_BLOCK_ASSIGN` (src/holo/core/keystream.py:94).
- Owner: docs/HOLO-DESIGN.md §7.2.
- Senses: **fountain block** — above; **AES block** — one 128-bit keystream draw; **QC block** — a Z-sized block of the LDPC matrix; **data block** — a bootstrap R2 block with its own CRC. Bare "block" only for the fountain block.

### inner code
Per tile and per stream, one shortened LDPC codeword with a CRC-32 trailer;
a tile-stream is accepted only when syndrome and CRC pass.
- Code: src/holo/core/ldpc/ (construct.py, decode.py, tile.py, frame.py).
- Owner: docs/PRINTED-FORMAT.md §8; docs/HOLO-DESIGN.md §3 F5; docs/FEC-DESIGN.md (v1 layer document).

### layer
One of the five layers of the v1 stack: L0 physical channel, L1 modulation,
L2 sync and addressing, L3 inner code, L4 outer code.
- Owner: docs/DESIGN.md §0; docs/LAYERS.md.
- Senses: **layer L0-L4** — above; **priority layer** — v1 docs/DESIGN.md §7.3, never built; **analyzer rung L0-L7c** — not a layer (see [rung](#rung)).

### LDPC mother code
One of the six frozen e-IRA QC-LDPC codes, n = 4096, Z = 64, committed as
JSON; a generator only expands them.
- Code: `LADDER` (src/holo/core/ldpc/construct.py:69); src/holo/core/ldpc/data/.
- Owner: docs/PRINTED-FORMAT.md §8; docs/HOLO-DESIGN.md §3 F5.
- Note: the v2 ladder (docs/LDPC-LADDER-V2.md) is twelve other codes in their own namespace, not integrated.

### LLR
Log-likelihood ratio of one bit: the soft evidence a decoder takes, positive
meaning bit 1 in the analyzer's sign. Channel LLRs are bounded by their own
label count.
- Owner: analyzer/DESIGN.md §0.3 (the bounded LLR invariant), §6.

### metadata
The format's only in-band volume data: each tile-stream donates its first
user bit to the 24-bit word `M = [version:1][K:18][reserved:5]`, recovered
at rank 24 and trusted after 48 distinct equations.
- Code: `METADATA_BITS = 24`, `MIN_METADATA_EQUATIONS` (src/holo/format/metadata.py:48, :57).
- Owner: docs/HOLO-DESIGN.md §6; docs/PRINTED-FORMAT.md §9.
- Senses: **metadata bit** — the one bit per tile-stream; **metadata word** — M.
- Note: HOLO-DESIGN's heading "metadata channel" is the same object; live prose says metadata bit or word (see [channel](#channel)).

### q
The source fraction: the generation dial for the fraction of tiles that must
suffice. Not identity.
- Owner: docs/HOLO-DESIGN.md §7.2; docs/FORMAT-SPACE.md §3.
- Note: v1 docs/DESIGN.md §7.2 calls it f.

### rung
One LDPC code of the rate ladder, `rNNNN` (r0547, r0550, r0625, r0700,
r0775, r0850), chosen per stream and spelled in the format id. Bare "rung"
means this.
- Code: `LADDER` (src/holo/core/ldpc/construct.py:69; src/holo/receiver/format/identity.py:64); `LANE_COST_PER_RUNG` (src/holo/receiver/plugins/place.py:111); `PooledColorCtx.rung` (src/holo/receiver/data.py:406); `store.lane_rung` (src/holo/receiver/store.py:327); `KNOWN_RUNGS` (analyzer/types.py:55).
- Owner: docs/FORMAT-SPACE.md §3 (axis "Rungs"); docs/PRINTED-FORMAT.md §8.
- Retires: "rung" for a level of the decimation ladder (say [level](#level); the owner, 2026-11-13); "ppc rung", "lane rung", "page rung" for a ppc value (say [ppc](#ppc)); "density rung" (see [site count](#site-count)); "typed rung", R0 to R3 and "Archive" as names of bootstrap steps (renamed to stages on 2026-10-21, docs/BOOTSTRAP-DESIGN.md:62-71).
- Senses: **rung**, **LDPC rung** — above; **decoder rung** — one of the analyzer's decoders L0 to L7c (analyzer/DESIGN.md §6), written "decoder rung" outside the analyzer's own documents; **a rung of the placement, residue or price ladder** — said with its ladder ("THE QUARTERING IS A RUNG", API.md §6a).

### rung ladder
The ordered set of LDPC rungs a stream may use; appendable by data and a
ladder entry, with no grammar change. One step is 320 user bits.
- Code: `LADDER` (src/holo/core/ldpc/construct.py:69).
- Owner: docs/FORMAT-SPACE.md §6, §18; docs/PRINTED-FORMAT.md §8.
- Senses: **rung ladder** or **rate ladder** (HOLO-DESIGN F5) — above, two accepted names; **decimation ladder** — a capture's levels; **placement ladder** — the stages a window's place worker walks; **residue ladder** — scan and union, then retry, then local, planek, swim; **decoder ladder** — the analyzer's rungs; **price ladder** — SCHEDULE.md's costs. Never bare "ladder" where two could be meant.

### shortening
Forcing the last p information positions of each codeword to zero and not
transmitting them, one per pilot site; uniform across tiles.
- Owner: docs/PRINTED-FORMAT.md §8; docs/HOLO-DESIGN.md §3 F5.

### symbol
The S-bit slice of the envelope one tile-stream carries. Source symbols are
the envelope cut in S-bit pieces; repair symbols are GF(2) combinations
beyond K.
- Code: `BLOCK_K_MAX` "max source symbols per fountain block" (src/holo/core/fountain.py:126).
- Owner: docs/HOLO-DESIGN.md §7.1-7.2; docs/PRINTED-FORMAT.md §10.
- Retires: "symbol" for a printed cell (v1).

### tier
One of the fountain's recovery promises: tier 1 whole-page loss
(deterministic), tier 2 sub-page fragments (probabilistic), tier 3 loss of a
plane or stream on pooled colour rows (deterministic at q ≤ (n−1)/n).
- Owner: docs/HOLO-DESIGN.md §3 F8, §7.2.
- Senses: **recovery tier** — above; **price tier** — the receiver's scheduling (API.md §6); **field tier** — PAGE-FIELD's; **tier ladder** — the analyzer's. Qualify outside the fountain.

### tile-stream
One stream of one tile, the unit of decoding and certification, keyed
(page, ty, tx, stream).
- Code: `CertKey` (src/holo/receiver/data.py:13).
- Owner: API.md §2, §6a; analyzer/DESIGN.md §0.3.
- Retires: "work key" (holo2's name for the same key).

### user bits
The CRC-protected bits of one tile-stream: 1 metadata bit + the fountain
symbol of S bits, `S = k_bits − 32 − p − 1`.
- Code: `StreamProfile.user_bits`, `.symbol_bits` (src/holo/format/profiles.py:46).
- Owner: docs/PRINTED-FORMAT.md §8; docs/HOLO-DESIGN.md §4.2.
- Note: HOLO-DESIGN writes `S = k_bits(r) − 32 − 100 − F − 1` with F = p − 100: the same value.

### VERIFIED
The close verdict when the envelope's own sha256 matches the recovered data.
- Code: `CloseResult("verified", ...)` (src/holo/receiver/format/close.py:469).
- Owner: analyzer/DESIGN.md §6a ("THE VERDICT IS THE ENVELOPE"); analyzer/README.md §6.
- Senses: **VERIFIED**, or the status token `verified` — the close; **verify** — a read-back check (export-facts, merge-facts) or a bootstrap check.

---

## Raster and resolution

### capture
One ingested scan file, identified by the sha256 of its bytes (duplicates
fold), with its declared dpi, shape, channel count and levels.
- Code: `Capture` (src/holo/receiver/data.py:28); `capture_id`.
- Owner: API.md §2 "Capture side".
- Retires: "scan file" (and bare scan for the file) in receiver and analyzer prose; scan stays for the act.

### channel
One colour channel of a capture: R, G or B (and the derived grey and luma).
The reader for ink plane p reads channel ch(p): C from R, M from G, Y from B,
K from luma.
- Code: `Capture.channels` (src/holo/receiver/data.py:28).
- Owner: API.md §2; docs/COMPOSITE-POSE-DESIGN.md §2 "Plane vs channel" (design record).
- Senses: **channel** (sensor channel) — above, the receiver's sense; **the print-and-scan channel** — the physical channel from printer to scanner (docs/DESIGN.md §3), always in full; **metadata bit** — not a channel (HOLO-DESIGN §6's "metadata channel" and "fountain sidechannel" are this bit); **plane** — not a channel (a toner is a plane).
- Note: src/holo/core/channel.py is the bits-to-states [mapper](#mapper), not either channel.

### dot
One addressable dot of the printer's grid, at the engine dpi. Write "printer
dot" where "dot" alone is unclear (the owner, 2026-11-13: "printer dot is
good and clear"). On both engines of record a printer dot is 1/600 inch. How
many printer dots make a cell is not format.
- Unit / frame: origin top-left, y down (docs/PRINTED-FORMAT.md §2 item 4); field values along the page axes (API.md §2 `PlaneField`).
- Code: `HW_DPI = 600` (src/holo/gen/ps.py:49; src/holo/receiver/format/identity.py:44); `MM_PER_DOT` (src/holo/format/layout.py:25).
- Owner: docs/PRINTED-FORMAT.md §2a; docs/FORMAT-SPACE.md §4; API.md §2.
- Retires: "device dot" (docs/PRINTED-FORMAT.md's word until 2026-11-13).
- Senses: **printer dot** — above; **printed dot** — the receiver's unit for registration and the page field: 1/600 inch along the page axes (API.md §2 "printed DOTS"; docs/PAGE-FIELD-DESIGN.md:56 "A c2 cell is 2 dots"). It is the printer dot of the 600 grid; on an engine with another grid the two would differ, and `cell_dots` counts the 600 grid.
- Note: "nothing in the machinery anchors on 600" (docs/FORMAT-SPACE.md:129-130) is the format's law; `HW_DPI = 600` is the grid of the engines of record.

### dpi
Dots (print) or pixels (scan) per inch. Format identity carries neither.
- Code: `engine_dpi` (src/holo/gen/sheet.py:136 `SheetLayout`); `Capture.dpi` (src/holo/receiver/data.py:28).
- Owner: docs/FORMAT-SPACE.md §2 principle 5, §4; docs/PRINTED-FORMAT.md §2a.
- Senses: **engine dpi** — the print grid chosen at emission (generator `--dpi`), see [engine grid](#engine-grid); **scan dpi** — the declared capture resolution (holo3 `--dpi`), whose raster is the **scan grid**, a capture fact. The same flag name means both; prose says which.
- Note: **scan resolution** names a class of scans by their dpi ("the 4800-dpi scans"); with the pitch it gives the [ppc](#ppc). It replaces the retired "footing" in that sense.

### engine grid
The engine's print raster at its engine dpi; a pitch emits when
`dots_per_cell = pitch × engine_dpi` is a positive integer, the only
emission gate. A manifest fact.
- Code: `dots_per_cell` (src/holo/gen/sheet.py:116).
- Owner: docs/PRINTED-FORMAT.md §2a; docs/FORMAT-SPACE.md §4.
- Note: the code's `cell_dots` is dots per cell on the 600 grid; `dots_per_cell` is engine-relative.

### footing
Retired by the owner on 2026-11-13 ("i don't like 'footing'"). Live text
used it in five senses, and each has a word of its own.
- Senses, with the word to write: **a declared ppc shared by captures**, the key a summed attempt reads and the key of the failure ledger — write [ppc](#ppc); **a class of scans by their resolution** ("cross-footing pairs", "scanner footing") — write scan resolution, or scan dpi for the number (see [dpi](#dpi)); **one capture** — write [capture](#capture); **a measurement setup** in the characterisation documents (printer, print path, request, media, scanner and mode) — write configuration; **ground or basis**, plain English ("every number carries its footing") — write "basis".
- Note: the owner's reading of the scan-side sense: "scan resolution, leading to a print dot or cell covering a certain amount of pixels". That number is the ppc. The code keeps the word in names (`attempt_footing`, `attempt_ever_failed_at_footing`). holo2 (archived) had footing = (capture, aperture).

### lane
One capture at one level: its rasters, levels and windows.
`LaneKey = (capture, level)`; decimated levels of one capture are the same
capture.
- Unit / frame: level px.
- Code: `LaneKey` (src/holo/receiver/data.py:11); analyzer `Lane` (analyzer/types.py:134).
- Owner: analyzer/DESIGN.md §4.2 ("A lane is (capture, level) with `ppc` carried explicitly"); API.md uses it without a definition.
- Retires: bare lane for the (capture, level, page) subject in prose (say [lane-page](#lane-page), SCHEDULE.md's and API.md's own word; table cells that mirror the code's `subject_kind` stay).
- Senses: **lane** — above; **colour lane**, **colour refinement lane** — the receiver's colour reading path and the `refine.color` row (API.md:71, §2 "Read by the colour lane"); **offline lanes** — analyzer/DESIGN.md §0.1's name for its truth-touching modules; **test lane** — a pytest selection (pyproject.toml, CLAUDE.md); **reader lane** — a bootstrap identity test of b.py (A, B, S, C, D).
- Note: holo2 retired "lane" (archived); holo3 brought it back as `LaneKey`.

### lane-page
One lane restricted to one page, (capture, level, page): the subject of the
colour head fit and of `tiles.uplift`.
- Code: `ColorCtxPopulation` keyed by it; `_color_subjects` returns `(capture_id, level_index, page)`.
- Owner: SCHEDULE.md `tiles.uplift`; API.md §6b table.

### level
One decimated copy of a capture at an exact rational scale: index 0 is the
coarsest (2 ppc), the last is native. Each level pixel is the area mean of
the native pixels under it; where the scale is not a whole number, a native
pixel counts with the share of it that lies under the level pixel. Nothing is
interpolated and no level is upsampled. Long form: resolution level.
- Unit / frame: its own pixel grid, the level px.
- Code: `Level` (src/holo/receiver/data.py:19); `LaneKey = (capture_id, level_index)` (src/holo/receiver/data.py:11); `auto_ppc_levels`, `iter_area_decimation_chunks` (src/holo/receiver/lib/decimate.py:41, :179).
- Owner: API.md §2.
- Retires: "rung" for a level, and "resolution rung" (the owner, 2026-11-13, on "resolution level": "ok"; the LDPC [rung](#rung) keeps the bare word).
- Senses: **level**, **resolution level** — above; **decimation ladder** — the levels of one capture; **state level** — the swim's photometric mean per printed state (API.md §6), write "state level".

### level pixel
A pixel of one level's raster. The centre of level pixel j sits at native
`s·(j + 1/2) − 1/2`, s the scale.
- Unit / frame: level px of one lane.
- Code: `rescale_pixels` (src/holo/receiver/lib/geometry.py:54); in whole numbers, for s = p/q, the native pixel that holds the centre is `(2j + 1)·p // 2q` and the level pixel that holds native pixel n's leading edge, a corner such as a region's origin, is `n·q // p` (`native_pixel_at_level_centre`, `level_pixel_containing`, src/holo/receiver/lib/geometry.py:77, :69).
- Owner: API.md §2 ("native px per level px").
- Retires: "lane pixel" (docs/COMPOSITE-POSE-DESIGN.md), "rung pixel" (code comment).

### native pixel
A pixel of the capture file as stored, with no tag, turn or crop applied;
integer index j names the pixel centre.
- Unit / frame: native px, (y, x) from raster (0, 0).
- Code: `Placement.native_affine` (src/holo/receiver/data.py:114); suffix `_native`.
- Owner: API.md §2.

### ppc
Pixels per cell of one level, an exact `Fraction`; native ppc = declared scan
dpi × `pitch_in`. Declared, never fitted. It is what a scan resolution comes
to on a given print: how many pixels one cell covers.
- Unit / frame: level px per page cell.
- Code: `Level.ppc` (src/holo/receiver/data.py:19); `lane_rung` returns `str(ppc)` (src/holo/receiver/store.py:327).
- Owner: API.md §2; docs/PRINTED-FORMAT.md §2a (`ppc = pitch × scan_dpi`).
- Retires: "px/cell" as a second spelling in new prose; "lane rung", "page rung" for a ppc value; "footing" for a ppc shared by captures (the owner, 2026-11-13).

### scale
Native pixels per level pixel of one level, an exact `Fraction`.
- Unit / frame: native px per level px.
- Code: `Level.scale` (src/holo/receiver/data.py:19); `RegionFrame.scale` holds the same `Fraction` (src/holo/receiver/plugins/place.py:252).
- Owner: API.md §2.
- Retires: bare "factor" (say scale, or decimation factor where the code's word is quoted).

### tile-lane
One tile seen through one lane: (page, ty, tx, capture, level). It is the
key of the receiver's tile-lane generation counter.
- Code: `CoverKey = (page, ty, tx, capture_id, level_index)` (src/holo/receiver/plugins/tiles.py:81); `_tile_lane_generation` (src/holo/receiver/store.py).
- Owner: API.md §2 AttemptFact ("the tile-lane or ppc counter"); this glossary for the choice between two keys (the owner, 2026-11-14, on "(tile, capture, level)": "this").
- Retires: "tile-lane" for the subject `(page, ty, tx, ppc)` of `tiles.local` and `tiles.swim`, which spans captures: say "a tile at one ppc" (SCHEDULE.md and API.md §6b do since 2026-11-14).
- Note: comments in src/holo/receiver/plugins/local_ctx.py still call the ppc-keyed subject the tile lane, and store_folds.py:924 names that key `footing`.

---

## Survey, windows and placement

### addressing
Finding a window's page, turn and origin by decoding the address words its
cells carry. cmy8 and cmy7 address on luma; cmy addresses on R.
- Code: `_word_candidate` (src/holo/receiver/plugins/words.py:306); `ADDRESSING_ON_R` (src/holo/receiver/plugins/words.py:47).
- Owner: API.md §6 (`place`); docs/PAGE-FIELD-DESIGN.md §2.3.
- Senses: **addressing** — above; **cold addressing** — addressing with no prior from a neighbour (the place ladder's cold stages).

### affine
A 2 × 3 map as six floats, row-major `(a, b, c, d, e, f)`:
`y = a·py + b·px + c`, `x = d·py + e·px + f`.
- Unit / frame: for `native_affine`, page cell (edge convention) to native px (by centre), the pixel where the cell is; before 2026-11-14 a placement born at an even pose aperture width held offset terms `s/2` native px late (the level's scale `s`).
- Code: `affine_terms`, `invert_affine` (src/holo/receiver/lib/geometry.py:21, :26); `to_native` (src/holo/receiver/lib/page_map.py:312), through which placement and both refinements write the native affine; `level_affine` (src/holo/receiver/lib/page_map.py:282), the native affine composed down to a level at its scale, as a 2 × 3.
- Owner: API.md §4 `lib/geometry` ("cell-edge convention repo-wide"); API.md §2.
- Senses: **native affine** — a placement's pose; **local affine** — the swim's per-plane affine in printed dots (`lib/local_affine`); **regional affine** — a least-squares seed over anchors; **photometric affine** — a per-plane gain and offset calibration, not geometry. Qualify all but the first.
- Note: "terms" are the six numbers; see [term](#term) for the other word.

### audited cells
The cells of a window that placement's straddle audit accepted, stored as
`Placement.local_cells_yx`. The set is fixed at placement, before any tile
is decoded: the audit compares the window's pilots with their known values
and drops the part of the window that disagrees, as where a window lies
across two scraps. Written with its window: "a window's audited cells".
- Unit / frame: window-local cells (y, x), int16.
- Code: `audited`, `local_cells_of(audited)` (src/holo/receiver/plugins/place_pass.py:375, :390, :214); `pose.audit_segment` (src/holo/receiver/plugins/pose.py:781); `Placement.local_cells_yx` (src/holo/receiver/data.py:114).
- Owner: API.md §2 (`local_cells_yx`); this glossary for the name (the owner, 2026-11-14: "ok"). The word is place_pass.py's own, and that of docs/COLOR-INTEGRATION-DESIGN.md:652 and src/holo/receiver/docs/DIAG-DESIGN.md:412.
- Retires: "kept cells" (the coordinate study's word); "certified cells" for this set (a certificate comes later and belongs to a tile-stream).
- Note: "audited cells" without a window is the truth audit's count ("0 wrong certificates in 69,066,304 audited cells", docs/COLOR-UPLIFT-PLAN.md:27). `kept` in `pose.audit_segment` counts pilot sites, not cells.

### cell-edge convention
The pose's affine maps page-cell edges to native px: cell i spans
`[i, i+1)`; a cell is sampled at its centre, i + 0.5. A `Pose` holds the
centre already (its origin is the pixel of cell (0, 0)'s centre): a pose
built from the native affine gets the half cell in `from_level` and gives
it back in `to_native` (K's sample points, `calibrate.scan_points_yx`,
are such a pose's), and placement's fitted pose has it from its phase,
which runs from 0.5 to 1.5, and gives it back in `to_native` too. Code
that holds no `Pose` adds or subtracts it itself, as the chain
prediction (`place.predict_from_page_affine`) does. Pixel indices use the
centre convention.
- Code: `predict_from_page_affine` (src/holo/receiver/plugins/place.py:407); `from_level`, `to_native` (src/holo/receiver/lib/page_map.py:289, :312).
- Owner: API.md §1, §4, §6a.

### consult
Reading a standing decision before acting on it.
- Owner: API.md §6a.
- Senses: **close consult** — the engine's count gate, then the fountain close after a certificate-growing merge (API.md §6a); **placement consult** — seeds from already-placed windows of the region (`consult_seeds`, `CONSULT_KEEP`, src/holo/receiver/plugins/place.py:57); **CRC consult** — one distinct codeword checked against the CRC, priced 2^-32 of exposure (analyzer/DESIGN.md §0.3). Always qualify.

### Jacobian
The 2 × 2 linear part of a map. Always say whose.
- Code: `Pose.jacobian_yx` (src/holo/receiver/lib/page_map.py:180).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.4 (for the field).
- Senses: **the pose's Jacobian** — the linear part of a `Pose`, level px per cell of the pose: per window-local cell, with the quarter turn outside it (in `CellFrame`, code), or, in K refinement, per page cell counted from a corner; **the field's gradient** — "the only per-plane Jacobian there is" (docs/PAGE-FIELD-DESIGN.md:307).
- Note: docs/COMPOSITE-POSE-DESIGN.md puts `rot_k` inside `J_w`; the code keeps it outside.

### page cell
A cell of the logical page: integer (y, x) from cell (0, 0) of the printed
field, not the paper corner.
- Unit / frame: cells, page axes, (y, x); in the affine's domain cell i spans `[i, i+1)`.
- Code: `page_cells_yx`.
- Owner: docs/PRINTED-FORMAT.md §2 item 5; API.md §1 `page_map`; docs/PAGE-FIELD-DESIGN.md §2.8.
- Note: docs/PAGE-FIELD-DESIGN.md §2.1 writes "page cell u (printed dots)"; the pose's domain is cells and the field's value is in dots, divided by `cell_dots` in `lib/page_map`.

### page origin
`Placement.page_origin_yx`: the page cell of index [0, 0] of the window's
lattice after it is turned into page orientation. Page cell =
`rotated_points(local, shape, rot_k) + page_origin_yx`.
- Unit / frame: page cells.
- Code: `Placement.page_origin_yx` (src/holo/receiver/data.py:114); `rotated_points` (src/holo/receiver/lib/geometry.py:155); `CellFrame.window_cells` (src/holo/receiver/lib/page_map.py:242), whose `page_cells_of` and `on_page` (:231, :240) give a window's local cells as page cells, and those of them that lie on the page.
- Owner: API.md §2 (field only; the turned-frame meaning is stated in code).

### placement
A committed pose of one window: page, `rot_k`, `page_origin_yx`,
`native_affine`, `pitch_px`, `route`, `local_cells_yx`.
- Code: `Placement` (src/holo/receiver/data.py:114); `place_pass.py`.
- Owner: API.md §2 "Placement side".
- Senses: **placement** — the fact; **place** — the row that produces it; **[platen placement](#platen-placement)** — the paper on the scanner, always in full; **placement route** — the producing route tag (`route`).

### pose
The geometry of a placement: the affine that carries a window's page cells
to native pixels, with its quarter turn (`rot_k`, 0 to 3 in `np.rot90`'s sense, recovered at addressing and fixed after birth) and page origin.
- Unit / frame: page cells (edge convention) to native px.
- Code: `Placement.native_affine`, `Placement.rot_k` (src/holo/receiver/data.py:114); `rotation_affine` (src/holo/receiver/lib/geometry.py:140); `Pose` (src/holo/receiver/lib/page_map.py:178), the one type of a pose at a level: the pose's cells times a 2 × 2 plus an origin, the pixel of cell (0, 0)'s centre, in level px, where the cell is at every aperture width (placement's crop-local fit is in its filtered crop's own coordinates, and `place_pass` takes the fitted origin to the level pose less the lookup's translation, 2026-11-14); it is placement's lattice fit (crop-local), the pose K refinement and the colour refinement read through, and the colour window's (`RegionWindow.pose`, src/holo/receiver/plugins/color_region.py:108); `CellFrame` (src/holo/receiver/lib/page_map.py:216), how a pose's cells sit on the page; `from_native`, `to_native` (src/holo/receiver/lib/page_map.py:306, :312), a pose from the native affine at a level's scale, and back.
- Owner: API.md §2 ("a committed pose"); docs/PAGE-FIELD-DESIGN.md §2.1 ("the plane-common pose" `P[k, w]`).
- Retires: "composite pose" for the pose alone (the 2026-08-22 name of the whole chain, docs/COMPOSITE-POSE-DESIGN.md); "AffinePose" (v1).

### refinement
A refit of a window's geometry against cells already known, adopted only
through a held-out gate.
- Owner: API.md §6 `refine` and `color_refine`.
- Senses: **placement refinement** — placement's own, always on (`refine_patch_pose`); **K refinement** — the `refine` row (RF1) on certified labels; **colour refinement** — the `refine.color` row.
- Retires: "refinement lane" (lane is the (capture, level) word).

### region
A connected printed area of one capture found by the survey.
- Unit / frame: native px (`Region.origin_yx`, `step_px`, `extent_px`).
- Code: `Region` (src/holo/receiver/data.py:56); `RegionKey = (capture_id, level_index, region_index)` (src/holo/receiver/data.py:10).
- Owner: API.md §2.
- Senses: **region** — the surveyed area; **region at a level** — `RegionKey`, the key of the region context and region pitch.

### region frame
A region's declared cell grid at one level: cells of the declared pitch from
the region's native corner, on which the window plan is laid.
- Unit / frame: region cells (API.md §2), counted by edge in native pixels: region cell c covers `origin + pitch·c` up to `origin + pitch·(c + 1)`, so its centre is `origin + pitch·(c + 0.5)` by edge, as the survey, the support sample and the window crop count it. As a native pixel by centre, the coordinate a native affine gives, that centre is `origin + pitch·(c + 0.5) - 0.5`: `page_map.region_to_native`, which the regional seed, the done gate and the contradiction alarm use before pixel to page cell.
- Code: `RegionFrame` (src/holo/receiver/plugins/place.py:248); `region_frame` (:283).
- Owner: none for the frame (this glossary); API.md §2 names its cells "region cells".
- Retires: "plan cells" (the coordinate study's word): say region cells.
- Note: region cells differ from page cells by phase, turn and pitch.

### route
One way of attempting a subject in the receiver, recorded as a tag on what
it produced (`refine`, word, cold, …).
- Code: `ROUTE_REFINE` (src/holo/receiver/data.py:155).
- Owner: API.md §2, §6.
- Senses: **placement route** — above; **[emission route](#emission)** — `cmyk1` or `rgb`.

### survey
The once-per-capture pass at native resolution that finds the printed
regions and votes the pitch against the declared row.
- Code: src/holo/receiver/plugins/survey.py; `CaptureSurvey` (src/holo/receiver/data.py:68).
- Owner: API.md §2, §6; docs/PAGE-FIELD-DESIGN.md §2.8 ("the only stage outside" the mapping).
- Senses: **survey** — the receiver's; **analyzer census** — the analyzer's own coverage pass (not a survey).

### window
The unit of placement work: at most 200 × 200 region cells of one region at
one level; its children are quarters.
`window_id = (capture_id, level_index, region_index, extent_cells)`.
- Unit / frame: region cells; `extent_cells = (cy0, cx0, cy1, cx1)` in code.
- Code: `Window` (src/holo/receiver/data.py:76); `WINDOW_CELLS`, `WINDOW_STEP_CELLS` (src/holo/receiver/lib/geometry.py:12-13); `window_plan` (src/holo/receiver/plugins/place.py:315).
- Owner: API.md §2.
- Retires: "patch" for a window in receiver prose (the code keeps `patch_ordinal`; API.md §6a pairs "window/patch ordinals").
- Senses: **window** — above; **patch** (analyzer) — an arm mode and family (`patch+field2*`, analyzer/DESIGN.md §4.6), not a window.
- Note: API.md §2 writes `extent_cells = (y0, y1, x0, x1)`; the code is `(cy0, cx0, cy1, cx1)` (src/holo/receiver/plugins/place.py:323-324).

### window plan
The windows a region frame births at one level: starts every 160 cells, the
last shifted flush, each at most 200 cells.
- Code: `window_plan` (src/holo/receiver/plugins/place.py:315); `plan_total` (src/holo/receiver/store.py:222).
- Owner: API.md §6 `place`, §6a.

### window-local cell
A cell of the lattice a window was fitted on, before the quarter turn;
`Placement.local_cells_yx` holds the cells placement's straddle audit
accepted.
- Unit / frame: cells of the window's own lattice; int16 in the fact.
- Code: `Placement.local_cells_yx` (src/holo/receiver/data.py:114); `local_cells_of` (src/holo/receiver/plugins/place_pass.py:214).
- Owner: API.md §2 ("window-LOCAL cells").
- Note: the stored set is the window's [audited cells](#audited-cells).

---

## The mapping and the page field

### evidence revision
The store's integer per (capture, page), advanced by every placement birth,
change or removal on the page and every certificate on it. A page re-solves
when it changed. Bookkeeping, not a trigger.
- Code: `evidence_revision`, `page_evidence_revision`, `field_revision` (src/holo/receiver/store.py:369, :373, :386); `EvidenceRevision` (src/holo/receiver/data.py:337).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.7, I12.
- Retires: "observation clock" (the W7 word; W8 made the ordinal the evidence revision on 2026-09-08, docs/PAGE-FIELD-DESIGN.md §2.7, src/holo/receiver/data.py:277-282).
- Senses: **evidence revision** — per (capture, page); **page evidence revision** — the sum over the page's standing collections, stamped on a solved field as its ordinal; **field revision** — the maximum ordinal of the page's fields, which a consumer records.

### forward
The direction of [the mapping](#mapping) from the scan to the logical page:
pixel, then the pose's inverse, then the field subtracted at the estimate
(one Newton step), giving the page cell. It is the direction a decode runs.
- Owner: this glossary, by the owner's ruling of 2026-11-13 ("from the scan to the logical cell in the grid"); docs/PAGE-FIELD-DESIGN.md §2.8; API.md §4.
- Senses: **forward** — pixel to page cell; **inverse** — page cell to pixel (the owner: "from the logical cell coordinate to the 'physical' pixels on the scan and paper"): page cell, then field, then pose, then pixel. The inverse is the direction every sample point is made by, and `lib/page_map` builds it in full (`to_pixels`). Of the forward direction it builds the part with no field (`to_page_cells`).
- Note: until 2026-11-13 the normative text said the opposite (forward was page cell to pixel). The historical record keeps that sense (docs/COMPOSITE-POSE-DESIGN.md §3 "The forward composite"). The one comment in the code found in that sense, lib/page_map.py's docstring, now writes the direction in full ("CELL TO PIXEL", "PIXEL TO PAGE CELL", src/holo/receiver/lib/page_map.py:54, :104). Other uses of the two words are not the mapping: the inverted FactKey index, the inverse interleaver, v1's forward refinement, the inverse of a matrix.

### free planes
The colour planes the [gauge](#gauge) leaves unconstrained, the planes the
pose's ink does not print: Y for cmy8 and cmy7, M and Y for cmy. K has no
field.
- Code: `free` (src/holo/receiver/lib/field_gauge.py:56); its complement is `word_planes` (:32).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.3 ("F_Y(u) free", :152; "F_M free      F_Y free", :232); this glossary for the name (the owner, 2026-11-14: "ok").
- Note: field_gauge and plane_field call the solve's unknowns "free fields"; for cmy8 every plane reads a free field while only Y is a free plane. `held_planes` is not the complement.

### gauge
The constraint that fixes the page fields' zero to the pose's ink. cmy8 and
cmy7: `F_C + F_M = 0`, Y free. cmy: `F_C ≡ 0`, M and Y free. K: none.
- Code: src/holo/receiver/lib/field_gauge.py (`word_planes` :32, `gauge_table` :46).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.3 (ruled 2026-09-07, amended 2026-09-08 and 2026-10-12), I3.
- Senses: **gauge** — the field's; **word planes** — the planes the row's word '1' prints (`field_gauge.word_planes`), the pose's ink.
- Note: until W8 (2026-09-08) each window subtracted its own C/M average, the per-window gauge; that mechanism is gone (docs/PAGE-FIELD-DESIGN.md §2.3). API.md §2 `FieldObservations` still names `window_gauge_dots_xy`, `n_certificates`, `pose_work` and `gauged_deltas`, which data.py does not have (it has `measured_xy` and `revision`, src/holo/receiver/data.py:296). The planes the gauge leaves free are the [free planes](#free-planes); what a pose leaves of a common motion is the [window remainder](#window-remainder).

### mapping
The one map between page space and the raster, the one function that makes
every sample point. Its inverse direction runs page cell → field → pose →
pixel; its [forward](#forward) direction runs pixel → page cell. Every
application of a standing field goes through it; `lib/page_map` is the only
module that evaluates a field.
- Code: src/holo/receiver/lib/page_map.py: the pose (`Pose` :181), how its cells sit on the page (`CellFrame` :219), the conversions with the native affine (`level_affine`, `from_level`, `from_native`, `to_native` :285-328), cell to pixel (`to_pixels` :330, `cell_shift` :349), pixel to page cell with no page field (`to_page_cells` :401; the region frame's points come to it through `region_to_native` :459) and the page field's functions (`plane_delta_dots` :483, `raster_points` :505, `raster_point_grid` :521, `page_axes` :546, `local_axes` :557); pixel to page cell with the field subtracted is not built (:121-123). The quarter turn's two coded views: `rotation_affine`, `rotated_points` (src/holo/receiver/lib/geometry.py:140, :155).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.8, I7; API.md §4 `lib/page_map`.
- Retires: "point builder" (the coordinate study's word; the owner, 2026-11-13, on "the mapping": "sounds good"); "composite" and "composite pose" for it (the 2026-08-22 design's word; that design's row (a) is superseded).
- Note: I7 as amended on 2026-09-08 names a category of reads outside the mapping (the pose's own reads with no field: calibrate, refine, the pose's samplers). Its amendment of 2026-11-14 records that most of them now read their points through `to_pixels`: placement's sampler and the baseline of its refinement (`pose.sample_segment`, `pose.refine_patch_pose`), K refinement (`refine.sample_at`), the colour refinement, and the colour window (`color_region.region_window`, `color_region_anchor.window_points`). Since the plan's step 6, later than that amendment, K's sample points read through it too (`calibrate.scan_points_yx`, on the pose `from_native` gives for page cells). A test pins that no other module names the pose's point function (`test_only_the_mapping_applies_a_pose_to_cells`, src/holo/receiver/tests/test_h3_page_map.py:543). Still on a spelling of their own: placement's batched candidate scan (`pose._batched_refine_scan`) and its phase fit (`pose._fit_phase`); the page field added to finished points through `page_linear` (`raster_points`, `raster_point_grid`: the colour lane, plane-as-K, the swim, the field collector), the field's second form, which stays (the plan says why); and the chain prediction's own solve for a new window's turn and origin (`place.predict_from_page_affine`), which stays too. Pixel to page cell with no field is one function since step 4 (`to_page_cells`), and a second pin keeps it so (`test_only_the_mapping_inverts_the_native_affine`). The plan: src/holo/receiver/docs/MAPPING-PLAN.md §4. AMENDED 2026-11-21 (STEP-TERMS-PLAN F0): placement's batched candidate scan, its phase fit and the chain's solve now read through the mapping (`page_map.candidate_points`, `to_pixels` with the phase as the cell shift, `page_map.predict_origin`), moved byte-identical and pinned by `tests/test_h3_page_map_moves.py`.

### page field
One page's per-plane registration displacement: how far each ink plane's
dots sit from where the format put them, frozen at print time; solved once
per page from every capture's evidence and applied by every colour reader.
K has none.
- Unit / frame: printed dots along the page axes; stored (x, y) per tile, `delta_dots_xy` (ty, tx, 2).
- Code: `PlaneField` (src/holo/receiver/data.py:261); `plane_field.solve`, `evaluate` (src/holo/receiver/lib/plane_field.py:669, :857); applied in `lib/page_map` through `plane_delta_dots` (src/holo/receiver/lib/page_map.py:407), then either as a shift of the pose's cells (`cell_shift` :319, into `to_pixels`' `shift_cells` :300; the colour refinement) or on finished points (`raster_points` :402; the colour lane, plane-as-K, the swim), with `raster_point_grid` (:418) for a grid of uniform offsets (plane-as-K's sweep, the field collector's trial offsets).
- Owner: docs/PAGE-FIELD-DESIGN.md §0, §2; invariants I1-I13.
- Retires: "printer field" and "SheetField" (docs/COMPOSITE-POSE-DESIGN.md row (a), superseded 2026-09-08 by PAGE-FIELD-DESIGN, docs/COMPOSITE-POSE-DESIGN.md:1-12).
- Senses: **page field** — the whole object; **registration field** — the descriptive phrase of the design's title and of API.md, same object; **plane field** — one plane's part, the fact `PlaneField` keyed (page, plane); **printed field** — the format's cell rectangle, a different thing (see [printed field](#printed-field)).
- Note: docs/PLANE-FIELDS.md (historical) used "plane field" for an older per-(capture, lane) object.

### plane-as-K
Reading one colour plane, isolated from the others, as a K page with the K
machinery; the residue row `tiles.planek`.
- Code: src/holo/receiver/plugins/plane_k.py.
- Owner: API.md §1, §6; docs/PAGE-FIELD-DESIGN.md §2.8.

### plane-common
The same in all ink planes: the plane-common pose, the plane-common
translation of each window.
- Owner: docs/PAGE-FIELD-DESIGN.md §2.1, I3.
- Retires: bare "common" for this (say plane-common).

### the pose's ink
The ink position the pose sits on, which the gauge makes the fields' zero;
the row's word '1' is its proxy (cmy8 and cmy7: the C+M word on luma, so
between C and M; cmy: C on R).
- Code: `field_gauge.word_planes(row.word_states[1])` (src/holo/receiver/lib/field_gauge.py:32).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.3 as amended 2026-10-12.
- Retires: "word ink" for the gauge's reference (ruled 2026-10-09, restated 2026-10-12, docs/PAGE-FIELD-DESIGN.md:214-217); "reference ink" (the coordinate study's word for the same thing).
- Senses: **the pose's ink** — above; **word frame** — the position of the printed word (docs/PAGE-FIELD-DESIGN.md §0, §2.3), kept.
- Note: "reference plane" is a refused alternative gauge (docs/PAGE-FIELD-DESIGN.md §2.3), not a synonym. "The pose is fit from the word ink" (docs/PAGE-FIELD-DESIGN.md:146) is a statement of fact and stays.

### swim
The residue row `tiles.swim`: over the windows covering one failed tile, per
plane, a bounded search for a local affine in printed dots that maximises
the likelihood of provable cells, starting from the page field.
- Unit / frame: printed dots along window-local axes over normalised coordinates.
- Code: src/holo/receiver/plugins/swim.py; src/holo/receiver/lib/local_affine.py.
- Owner: API.md §1, §4; SCHEDULE.md `tiles.swim`.

### term
In the page-field design, the scanner term: a displacement that would act on
the light after the pose, per sensor channel. None is built.
- Code: none computes one. In the mapping's form it would enter as `to_pixels`' `shift_px`, a displacement of the finished points (src/holo/receiver/lib/page_map.py:327, :62-63).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.1, §2.9.
- Senses: **scanner term** — above (docs/COMPOSITE-POSE-DESIGN.md calls the same thing "the SCANNER factor" and its mechanisms "frames"); **penalty term** — a term of the field solve's objective (docs/PAGE-FIELD-DESIGN.md §2.6); **terms** (plural) — the six numbers of an affine, say "the affine's terms".

### window remainder
What remains of a motion common to all planes over one window once the
window's pose has taken its affine part; written `[f]_w`. A common motion
enters a window's reads only as its window remainder.
- Unit / frame: the motion's own (dots on the page, native px on the scan), over the window's cells.
- Owner: this glossary (the owner, 2026-11-13: "ok"). The concept is in docs/COMPOSITE-POSE-DESIGN.md:186 ("absorbs any (a)-common", design record) and docs/PAGE-FIELD-DESIGN.md:1487-1488 ("a plane-common error that VARIES across a window has nowhere to go").
- Retires: "window gauge" (the coordinate study's word; it collides with the per-window gauge removed on 2026-09-08, see [gauge](#gauge)).
- Note: the plain description is "the non-affine part over the window". The receiver stores no such term today; measure/cmy_calibration/scorelane.py:270 measures one ("C's non-affine part inside the window").

### window nuisance
The per-window plane-common translation `t_w` the field solve estimates with
the fields and publishes to no one.
- Code: src/holo/receiver/lib/plane_field.py (model docstring).
- Owner: docs/PAGE-FIELD-DESIGN.md §2.3, I3.
- Note: translation only; a plane-common error that varies across a window has nowhere to go (docs/PAGE-FIELD-DESIGN.md §7, open item).

---

## Sampling

### aperture
The width of the box filter a reader averages a cell through:
`max(1, round(0.7 × pitch))` level px. The analyzer can also use a gaussian
kind. At an odd width the filtered raster's sample `i` lies on pixel `i`;
at an even width it lies at `i − 1/2`, so a reader looks a sample point up
half a pixel on there. The half pixel is the read's, never the pose's
(since 2026-11-14).
- Unit / frame: level px.
- Code: src/holo/receiver/lib/aperture.py: `APERTURE_CELLS = 0.7`, the only declaration (`pose`, `calibrate` and `color_region_anchor` import the name); `width_px`, the width at a pitch; `lookup_yx`, sample points to the coordinates a box-filtered raster is read at. `sampling_pair` (src/holo/receiver/plugins/calibrate.py:226).
- Owner: API.md §6a ("the `calibrate.sampling_pair` (halo, aperture) it is read through"); docs/PAGE-FIELD-DESIGN.md §2.8 ("the box aperture's basin"); analyzer/DESIGN.md (`aperture_kind`).
- Retires: "box" alone for this filter (in API.md the box is the decimation box, and box is the aperture's uniform kind); "sampling box"; "pose box" and "read box" (the coordinate study's words; the owner, 2026-11-13, on aperture: "yes").
- Senses: **pose aperture** — the aperture of placement's fits (the phase fit, the read that finds the address, placement's own refinement), sized from the declared pitch (src/holo/receiver/plugins/pose.py:309); **read aperture** — the aperture of every other reader (K calibration, colour, the refinements, the field collector, plane-as-K, the analyzer), sized from a measured pitch (`calibrate.sampling_pair`); **box aperture** — the uniform kind; **halo** — the margin a window crop takes beyond its cells, the first of `sampling_pair`'s two integers; **decimation box** — intake's area kernel, not an aperture.

### calibration
Turning a window's raw reads into per-cell probabilities: for K, scores in
the v1 convention, a PAVA curve and held-out log-loss; for colour, the colour
head's fit.
- Code: src/holo/receiver/plugins/calibrate.py; `WindowEvidence` (src/holo/receiver/data.py).
- Owner: API.md §2 "Evidence side", §6; analyzer/DESIGN.md §4.7.
- Senses: **K calibration** — the `calibrate` row; **photometric calibration** — a per-plane gain and offset (see [affine](#affine)).

### colour head
The colour detector a lane-page is fitted and read with (class model, the
family's detector head, registration arm, context); standing as `LaneHead`.
- Code: `LaneHead` (src/holo/receiver/plugins/color_region_head.py).
- Owner: API.md §1 ("head = fitting a region's detector and reading with it"); SCHEDULE.md `color`.
- Retires: bare "head".
- Senses: **colour head** — above; **head slot** — `DetectorFit.head` inside it; **chain head** — the first rows of the tile ladder, scan and union (say "the scan and union rows").

### sample point
A pixel position a reader reads a cell at, the product of the mapping:
where the cell is. A reader of a box-filtered raster reads it at
`aperture.lookup_yx(point, width)`, the point itself at an odd aperture
width and half a pixel on at an even one; a test of a point against the
raster is on that lookup coordinate.
- Code: `to_pixels` (src/holo/receiver/lib/page_map.py:327), cell to pixel for the readers that hold a `Pose`; `raster_points` (src/holo/receiver/lib/page_map.py:429), the page field added to finished points; `scan_points_yx` (src/holo/receiver/plugins/calibrate.py:175), K's, through `to_pixels`.
- Owner: docs/COMPOSITE-POSE-DESIGN.md §3 (design record); API.md §4.
- Senses: **sample point** — above; **scan points** — the code's array name for sample points on a level raster.

---

## Store, facts and scheduling

### adoption
Taking a new decision into the store only when its gate passes: a refit
pose by held-out gain, a context by its gate, a field by a higher ordinal.
- Owner: API.md §6 (the `refine` and `color_refine` adoption gates), §6a.
- Senses: **adopt** — the act; **adoption gate** — the test (held-out gain, no regression on the pilots).

### arm
One way of reading a tile's evidence that competes or is tried beside
others.
- Owner: API.md §8 ("Arms attach at sampling, never at placement"); analyzer/DESIGN.md §4.6.
- Senses: **receiver arm** — a supplemental route on the residue (A3, A4b, u-lanes); **analyzer arm** — a named read configuration (unmixing, registration, patch mode) evaluated per (tile-stream, lane, arm); **base arm** and **corrected arm** — the colour lane's features read without and through the page field, one picked per lane-page by the held-out gate; **A/B arm** — one side of an ablation (docs/PAGE-FIELD-DESIGN.md:1539 "the base arm" = A4b switched off), write "the baseline" there.

### bookmark
The engine's record of one live worker: its subject, its version and its
price; a wake bumps it and pushes it again.
- Code: `WorkerBookmark` (src/holo/receiver/descriptor.py:120).
- Owner: API.md §1, §6a.

### decision cell
A store cell that holds one standing decision ordered by an ordinal; a fold
with a lower ordinal loses.
- Owner: API.md §6a cell-class law ("the ORDINAL IS A PROPERTY OF THE CELL SCHEMA").

### descriptor
A row's frozen declaration, `PluginDescriptor`: name, subject kind, what it
is born by, its reads, eligibility, stage, cost, retirement and products.
`engine.DESCRIPTORS` is the tuple of all of them.
- Code: `PluginDescriptor` (src/holo/receiver/descriptor.py:93); `engine.DESCRIPTORS`.
- Owner: API.md §6a.

### evidence
What a window read gives a decoder: per-cell scores, calibrated
probabilities and LLRs, with their owner order.
- Code: `WindowEvidence`, `ColorEvidenceRow` (src/holo/receiver/data.py).
- Owner: API.md §2 "Evidence side".
- Senses: **evidence** — above; **evidence revision** — see [evidence revision](#evidence-revision); **evidence archive** — the physical scans outside git.

### fact
A frozen dataclass a job returns and the single writer folds into the store.
Durable facts go into the snapshot; derived facts regenerate.
- Code: src/holo/receiver/data.py; `JobResult` (:849).
- Owner: API.md §7, §6a.
- Note: in plain English "fact" stays; "a fact" in receiver and analyzer prose is a record.

### fact family
One of the nine fact classes a snapshot keeps: CaptureSurvey, Window,
LatticeSeed, Placement, CtxOutcome, PlaneField, PooledColorCtx, Certificate,
EvidenceRevision.
- Code: `FAMILIES` (src/holo/receiver/snapshot.py:55).
- Owner: src/holo/receiver/snapshot.py docstring; analyzer/DESIGN.md §2.
- Note: write "fact family", never bare "family", outside the merge-facts section.

### fold
Applying a job's facts to the store, on the main thread only, by the single
writer; a fold reports the keyed cells it really changed, and those wake
their subscribers.
- Code: src/holo/receiver/store_folds.py (the write half).
- Owner: API.md (the opening, "single-writer merge"), §6a, §7.
- Senses: **fold** — above; **merge** — API.md's word for the same act at the engine ("single-writer merge").

### holo3
The production receiver, src/holo/receiver, run as `./confetti3.py decode`:
scans in, payload out. "Production" in the analyzer's documents means holo3.
- Owner: CLAUDE.md; API.md (the opening).
- Senses: **holo3** — above; **holo2** — the archived receiver (docs/archive/holo2/); **src/holo/receive** — the retired v1 receiver, not to be used; **paperholo** — the v1 research stack (src/paperholo); **src/holo** — the generation side and format authority.

### ordinal
A number that orders things of one kind.
- Code: `Window.ordinal`, `placement_ordinal`, `PlaneField.ordinal` (src/holo/receiver/data.py).
- Owner: API.md §6a.
- Senses: **window ordinal** — a window's number in its lane plan; **decision ordinal** — a decision cell's rank; **field ordinal** — `PlaneField.ordinal`, the page evidence revision at solve; **carried field ordinal** — 1, given by merge-facts `--fields` (`CARRIED_FIELD_ORDINAL`, analyzer/merge_facts.py:137).

### page domain
The receiver's set of live pages: it starts as {0} and grows as committed
address words name further pages.
- Owner: src/holo/receiver/docs/PAGE-DOMAIN.md §1.
- Senses: **page domain** — above; **live page** — a page in it; **keystream domain** — a different thing (see [keystream](#keystream)).

### price
The cost the receiver's engine orders work by; the engine owns no numbers,
each descriptor prices its own jobs.
- Owner: API.md §6, §7; SCHEDULE.md.
- Note: "+2 per rung" in API.md means per level index; see [rung](#rung).

### refit
The debt a field consumer owes when the standing field revision differs from
the one it was fitted with, and the refit that pays it.
- Code: `color_region.refit_owed`; `LaneHead.field_revision`.
- Owner: docs/PAGE-FIELD-DESIGN.md §2.8, I12; SCHEDULE.md `color` (stage `color_refit`).
- Retires: "re-fit" and "RE-FIT" as spellings (one spelling, refit).

### residue row
A row of the tile ladder that runs only on tiles the scan and union rows
left uncertified: retry, cond, local, planek, swim, uplift.
- Owner: SCHEDULE.md; API.md §6a.
- Senses: **residue** — the uncertified tiles of a page; **residue ladder** — the order those rows run in.

### resume
`--resume SNAPSHOT`: starting a receiver run whose store is pre-loaded from
a snapshot, fact by fact through the ordinary merge; the run must declare
the scans the snapshot's poses were fitted on. Scheduling state is not
restored.
- Code: `--resume` (src/holo/receiver/cli.py:71, metavar `STATE_FILE`).
- Owner: API.md §9a; analyzer/README.md §2.8.
- Retires: "resume file" and "state file" in prose (say the snapshot to resume from).

### row
A descriptor of the receiver's engine: a kind of job with its subject, its
price and its wakes (`survey`, `place`, `tiles.scan`, `tiles.swim`, …).
- Owner: API.md §6, §6b (the row lifecycle and its table); SCHEDULE.md.
- Senses: **row** (scheduler) — above; **[format row](#format-row)** — the format; **ledger row** — one line of the analyzer ledger.

### snapshot
The durable half of a receiver run, `facts.npz`: the run's facts, no
evidence arrays. Written on a cadence, on SIGUSR1 and at the end; folded
back by `--resume`.
- Code: src/holo/receiver/snapshot.py; `--snapshot-every` (src/holo/receiver/cli.py:72).
- Owner: API.md §9a; analyzer/DESIGN.md §2.
- Retires: "facts file", "state file" (metavar only); snapshot for a job's immutable inputs (API.md §1; say frozen inputs).
- Senses: **snapshot** — above; **base snapshot** — see [base snapshot](#base-snapshot).

### store
The receiver's single mutable state: private dicts behind keyed accessors
(read half store.py, write half store_folds.py), folded only on the main
thread.
- Owner: API.md §1, §6a.

### subject
What one job of a row works on: a window, a tile, a tile-stream, a lane-page,
a tile at a ppc, a page.
- Code: `PluginDescriptor.subject_kind`, `subjects_of` (src/holo/receiver/descriptor.py:93).
- Owner: API.md §6a, §6b (the table's subject column); SCHEDULE.md.

### support
The evidence behind an estimate, counted per object; always say whose.
- Code: `PlaneField.support` (src/holo/receiver/data.py:261); `Window.supported_cells` (src/holo/receiver/data.py:76).
- Owner: API.md §2; analyzer/DESIGN.md §4.3.
- Senses: **field support** — the pooled evidence weight per tile of a plane field; **window support** — the survey's supported cells of a window; **placement support** — `local_cells_yx` mapped to page cells (analyzer); **support floor** — the minimum observed cells before a decode (`below_floor`).

### union
The tile attempt that sums the evidence of several captures at one ppc, the
row `tiles.union`; its subjects are (page, ty, tx, ppc), minted only where
two or more captures hold evidence at that ppc.
- Owner: API.md §6 (`assemble_union`), §6b; SCHEDULE.md.
- Senses: **union** (row) — above; **union base** — see [union base](#union-base); **union of certificate sets** — plain English in analyzer/README.md.

### wake
The engine's re-arm of a worker: a fold that really changes a keyed cell
bumps every bookmark subscribed to that key and pushes it at its current
price.
- Owner: API.md §6a, §7; SCHEDULE.md.

---

## Analyzer

### analyzer run
Any analyzer process that decides anything. A run is blind: no ground truth,
no payload; scoring is offline.
- Owner: analyzer/DESIGN.md §0.1 (ruled 2026-09-04).
- Senses: **run** — the process and its run dir; **pass** — one `read` or `ladder` invocation over a target set, writing one ledger (analyzer/README.md §2.4); **incremental pass** — a pass on a union base.

### base snapshot
The snapshot export-facts or merge-facts writes onto and keeps fact for
fact: it must be the run that will be resumed, because only its poses bind
to the scans the resume declares.
- Code: `--snapshot` (export-facts), `--base` (merge-facts) (analyzer/commands/export_facts.py, analyzer/commands/merge_facts.py).
- Owner: analyzer/README.md §2.7, §2.7a.

### carried field
A plane field merge-facts `--fields` copies from a source snapshot onto a
page where the base has none, at ordinal 1, so the resumed run's first own
publishing solve replaces it.
- Code: `CARRIED_FIELD_ORDINAL` (analyzer/merge_facts.py:137); `--fields`, `--fields-min-support`.
- Owner: analyzer/README.md §2.7a; analyzer/DESIGN.md §2.
- Senses: **field mode** — the owner's working name for `--fields` (2026-11-13); the documents say `--fields` and carried fields. experiments/025-channel-metrology uses "field mode" for another thing.

### cascade
Certificates making further certificates: a new certificate re-encodes its
cells, which become evidence for its neighbours and its other streams. The
analyzer re-targets the 8-neighbourhood and the tile's other streams after
each pass and iterates to a fixed point, until no new certificate.
- Owner: analyzer/DESIGN.md §1, §6b.
- Senses: **cascade** — above; **fixed point** — the state where a pass adds nothing (analyzer/DESIGN.md §6b); the field solve's fixed-point iteration (docs/PAGE-FIELD-DESIGN.md §2.6) is another.

### cascade generation
A certificate's step in a cascade: generation 0 is what the production frame
alone certified; later generations used earlier certificates, its
predecessors.
- Owner: analyzer/DESIGN.md §6b ("Each certificate carries `generation` and `predecessors`"), §1 ("chains 7 generations deep").
- Note: docs/PAGE-FIELD-DESIGN.md §0 and §2.2 list cascade generations among the axes evidence pools over: the page field does not depend on them.

### certificate source
The provenance string on a certificate: the stage or rung that minted it
(`tiles/planek150`, `analyzer/L2:damped@300`). Nothing on the resume path
parses it.
- Code: `Certificate.source` (src/holo/receiver/data.py:428).
- Owner: API.md §2; analyzer/README.md §2.7.
- Senses: **certificate source** — above; **source snapshot** — one `--from` snapshot of merge-facts; **source symbol** — the fountain's (see [symbol](#symbol)). Bare "source" is never enough.

### export-facts
The analyzer subcommand that writes a new snapshot: a base snapshot's facts
verbatim plus the certificates of one or more ledgers, after a bits check and
the fountain consistency check.
- Code: `export` (analyzer/export_facts.py:388).
- Owner: analyzer/README.md §2.7.

### exposure
The count of distinct codewords a run checked against the CRC, priced 2^-32
each; a run refuses an expected false count above 0.01.
- Code: `EXPOSURE_PER_CONSULT` (analyzer/types.py:69).
- Owner: analyzer/DESIGN.md §0.3.

### ledger
The analyzer's per-pass JSON-lines result file `ledger.jsonl`: one row per
(page, ty, tx, stream) attempt with nested per-(lane, arm), per-rule and
per-rung records, a header and a footer; readers take the last row per key.
- Code: `LedgerWriter` (analyzer/ledgerio.py:204).
- Owner: analyzer/DESIGN.md §9; analyzer/README.md §4.
- Senses: **ledger** — above; **mints file** — `mints.jsonl`, a ledger in miniature; **evidence ledger** — the inventory of physical evidence files (docs/evidence-archive), not an analyzer file; **failure ledger** — the receiver's monotone `attempt_ever_failed_at_footing`.

### merge-facts
The analyzer subcommand of 2026-11-13 that writes a new snapshot: a base
snapshot kept fact for fact, plus the Certificate facts of other runs'
snapshots of the same volume; optionally carried fields.
- Code: `merge` (analyzer/merge_facts.py:319).
- Owner: analyzer/README.md §2.7a; analyzer/DESIGN.md §2.

### pooled colour context
The receiver fact `PooledColorCtx`: colour-context offsets fitted over the
captures that see one page at one ppc, keyed (page, ppc). It is fitted on
the run's own lanes, so merge-facts does not carry it.
- Code: `PooledColorCtx` (src/holo/receiver/data.py:406).
- Owner: API.md §6b table (`color.pooled_ctx`).
- Retires: "pooled ctx", "pooled colour ctx" in prose.

### pooled fit
The analyzer's own `field2` registration fit: one per (page, plane) over
every lane of the page, from word and dust anchors, reading no certificate.
- Code: analyzer/field2.py.
- Owner: analyzer/README.md §2.1b.
- Senses: **field2 pooled fit** — above; **pooled calibration fit** — all sibling states fitted together (analyzer/DESIGN.md §4.7). Qualify.

### sweep
The analyzer's offline measurement scripts under analyzer/sweeps/; they may
touch truth and are outside the run's import graph.
- Owner: analyzer/DESIGN.md §0.1.
- Senses: **sweep** (module) — above; **parameter sweep** — a measured series; **offset sweep** — a search inside an arm.

### union base
A run dir built by `analyzer union-base`: rasters and events symlinked to a
base run's, `facts.npz` an exported snapshot; the ground of an incremental
pass.
- Code: `build` (analyzer/unionbase.py:114).
- Owner: analyzer/DESIGN.md §2; analyzer/README.md §2.5.

### verdict
The outcome of a tile-stream in an analyzer run: `open`, `certified`,
`certified_list`, `below_floor`, `refused`, and `uncovered` for a key no
lane covers (never a target). `wrong`, `false_accept` and `unscoreable`
exist only for the offline scorer.
- Code: `VERDICT_CERTIFIED`, `VERDICT_CERTIFIED_LIST`, `VERDICT_UNCOVERED` (analyzer/types.py:29-34).
- Owner: analyzer/DESIGN.md §0.3, §3.

### yield
Certificates gained, the analyzer's objective.
- Unit / frame: certificates (a count).
- Owner: analyzer/DESIGN.md §6.2; CLAUDE.md ("blind yield maximizer").
- Senses: **yield** — certificates gained; **what a stage yields** — the program a bootstrap stage delivers (bootstrap/README.md); **net yield** — payload bytes per page (docs/BOOTSTRAP-DESIGN.md v0.1 table).

---

## Bootstrap chain

### bootstrap chain
The stages 0 to 5: each a program the finder gets from the paper using only
what the stage before delivered.
- Owner: bootstrap/README.md, the opening and the stage table; docs/BOOTSTRAP-DESIGN.md.
- Senses: **the chain** — above; **chain build** — the one build directory build/sheets/stage1/<case>/ that `stage1/chain_v2.py build` writes (`CHAIN`, bootstrap/paths.py:92); **hash chain** — the design's Merkle chain.
- Note: CLAUDE.md:47 describes the chain as "typed reader -> monolith -> archive", the parts as named before the stages were named by program on 2026-10-21 (docs/BOOTSTRAP-DESIGN.md:62-71); changing that line is the owner's.

### cm2
The bootstrap's context-mixing compressor: PAQ1's count mixing with an rANS
coder. a.py carries its decoder; the later stages' payloads are coded with
it (c.py with b.py as its primer).
- Code: bootstrap/typed/cm2_enc.py, bootstrap/typed/cm2_dec.py.
- Owner: bootstrap/TYPED-STREAM.md; bootstrap/README.md.

### convergence
The stage 1 and 2 alternation (reader search, a.py search, joint landing)
run in laps until a lap moves nothing or another stop rule ends the run;
only the best lap is landed, and only on a strict gain by the owner's key.
- Code: bootstrap/stage1/converge.py.
- Owner: bootstrap/COOKBOOK.md §3; bootstrap/stage1/converge.py docstring.

### finder
The person centuries from now who has only the paper and Python-class
computing and rebuilds paper-store from it.
- Owner: bootstrap/README.md, the opening; docs/BOOTSTRAP-DESIGN.md.
- Retires: "recipient" (once, in a quoted ruling).

### fresh
One of status.py's states per chain artifact: fresh (matches its inputs),
stale (an input moved since its record), absent (artifact or record
missing), none (no print set named); a note marks a known benign change.
- Code: bootstrap/status.py (docstring, the invalidation map).
- Owner: bootstrap/README.md (the status paragraph).
- Senses: **fresh** (status) — above; **`--fresh`** — e2e_d.py's deliberate rebuild.

### gate
A check that must pass before a result is kept.
- Code: `gate_steps` (bootstrap/stage1/converge.py:341).
- Owner: bootstrap/stage1/converge.py docstring; analyzer/DESIGN.md §0.3.
- Senses: **converge gate** — the test run a landing makes in the tree, every file restored on failure; **certificate gate** — syndrome and CRC (analyzer); **payload gate** — the R2 payload admissibility test (`gate_payload`); **word gate** — see [word gate](#word-gate); **held-out gate** — the receiver's adoption test for a refit or arm.

### landing
Moving a result into the tracked tree or the build area, only when every
step and check passed.
- Code: `land` (bootstrap/rebuild_v2.py:842); bootstrap/stage1/joint.py; bootstrap/stage3/make_c.py.
- Owner: bootstrap/README.md (the print set and chain build paragraphs).
- Senses: **print set landing** — OUT.partial renamed to OUT and build/print/current moved; **search landing** — a search result copied into the tree (joint.py `--land`, converge's copy-back); **c.py landing** — make_c writing a smaller c.py into stage3/.

### lap
One cycle of `stage1/converge.py` in a staging tree: the reader's search,
a.py's searches, the joint landing, the chain builds, the lanes and e2e. A
lap that moves nothing, repeats an earlier state, worsens the key or fails
stops the run; after the last lap the lap of the lowest key is landed, and
when that is the start nothing is copied back (exit 3).
- Code: `lap_steps` (bootstrap/stage1/converge.py:290).
- Owner: bootstrap/stage1/converge.py docstring; bootstrap/COOKBOOK.md §3.

### leaf
One physical sheet of a bootstrap print, front and back, carrying a leaf
header.
- Code: bootstrap/pages/render_pdf.py; bootstrap/pages/compose_leaves.py.
- Owner: docs/BOOTSTRAP-DESIGN.md (the leaf rules).

### monolith
The pure-Python, import-free receiver of 2026-10-20 for the archive's
black-only c3 row (bootstrap/r3/); c.py descends from it.
- Owner: bootstrap/RECORD.md; docs/BOOTSTRAP-DESIGN.md.
- Note: history only; the live name is c.py (stage 3's program).

### OCR-B
The typeface pages/render_pdf.py renders the leaves in: `ocrb` (the default,
Debian fonts-ocr-b) or `ocrb-redrawn`; neither is in git. Without it
render_pdf falls back to Menlo with a warning.
- Code: `FACES` (bootstrap/pages/render_pdf.py:75); the environment variable `OCRB_FONT` overrides the path.
- Owner: bootstrap/README.md (Fonts and the QR library); bootstrap/COOKBOOK.md.
- Note: the stage 1 listing and the data sheet use Menlo and Andale Mono (bootstrap/stage1/README.md).

### order tuple
The tuple of context orders the cm2 decoder mixes; a.py's default
(0,1,2,3,4,6) is chosen from `FRONTIER` by the typed total, stage 4 takes its
own optimum.
- Code: `FRONTIER` (bootstrap/stage1/template.py:75).
- Owner: bootstrap/stage1/README.md "The order tuple"; bootstrap/RECORD.md.

### the Plate
Stage 0: the printed front matter read by eye (the promise, CRC-32 as a
one-line shift register, the key, the conventions). Deferred.
- Code: bootstrap/plate/.
- Owner: bootstrap/README.md "Stage 0: the Plate"; docs/BOOTSTRAP-DESIGN.md.
- Retires: "R0" (its former rung name).

### primer
Text the cm2 context model is trained on before decoding; c.py is coded
with b.py as its primer.
- Owner: bootstrap/COOKBOOK.md §1, §3.
- Senses: **primer** — above; **primer build** — make_c's own chain build used to price c.py candidates; **from-zero primer** — the Plate's dropped teaching text (docs/BOOTSTRAP-DESIGN.md).

### print set
rebuild_v2.py's output folder build/print/DATE-HEAD8[-dirty]/: the bitmap
and vector prints, each stage-5 row's job, PRINT-SET.txt, MANIFEST.txt,
SHA256SUMS, prov/; build/print/current points at the last landed one.
- Code: `land` (bootstrap/rebuild_v2.py:842); `PRINT` (bootstrap/paths.py:93).
- Owner: bootstrap/README.md (the print set paragraph); bootstrap/COOKBOOK.md §4.

### R2 pages
Stage 3's carrier: coarse bullseye pages of 12-dot modules, read by b.py
from phone photos.
- Code: bootstrap/r2/; bootstrap/r2reader/.
- Owner: bootstrap/R2-FORMAT.md; bootstrap/README.md "Stage 3".
- Senses: **R2** — the page format (R2 pages, R2-FORMAT, R2 blocks); **requirement R2** — v1 docs/DESIGN.md "Holographic recovery"; **R2 Coarse** — the retired rung name. R3 likewise: **requirement R3** (DESIGN.md "No overt structure") against the retired Mid rung.

### round
Regenerating every artefact of stages 1 to 5 and the print set, per the
cookbook.
- Owner: bootstrap/COOKBOOK.md, the opening.
- Senses: **round** — above; **cold round** — a round from a clean checkout with no build state (bootstrap/RECORD.md); **review round** — a pass of a review; never the [round trip](#round-trip).

### run section
A block of value-only lines in a README between `<!-- run-section: NAME -->`
and `<!-- /run-section -->`, written by run_sections.py from the build
records.
- Code: `OPEN`, `CLOSE` (bootstrap/run_sections.py:81-82).
- Owner: bootstrap/README.md (the run sections paragraph).
- Retires: "value block", "value line" (the marker's own word is run section).
- Senses: **State block** — a stage README's State section, which holds run sections (bootstrap/README.md:184); not a synonym.

### set of record
The print set built from a clean HEAD at a round's close
(build/print/2026-11-09-360db5eb).
- Owner: bootstrap/COOKBOOK.md §4.
- Senses: **set of record** — a build folder made by a tool; **print set of record** — bootstrap/README.md:174's name for build/sheets-run4/ in the bootstrap-next worktree, an older build; **print of record** — the physical print whose reading is the chain's reference; promotion is the owner's ruling (bootstrap/README.md).

### stage
One step of the bootstrap chain, named by the program it yields: 0 the
Plate; 1 the a.py listing (yields a.py); 2 the data sheet (yields b.py); 3
the R2 pages (yield c.py); 4 the holo archive pages (yield d.py and d.ata,
the release); 5 the colour holo pages of the release tag.
- Owner: bootstrap/README.md (the stage table); bootstrap/RECORD-2026-10-20.md (ruled 2026-10-21).
- Retires: the rung names R0, R1, R2, R3 and "Archive" for stages (renamed 2026-10-21, docs/BOOTSTRAP-DESIGN.md:62-71).
- Senses: **stage N** — the chain step; **stage-N program** — what it yields (stage3/ holds c.py, the stage-3 program, which reads stage 4's pages); **typed reader** — the record's name for the reader the typed data sheet yields, b.py (bootstrap/stage3/README.md:379; bootstrap/R2-FORMAT.md "the hand-typed reader"); **analyzer Stage 0-3** — census, evidence, combination, decoder ladder (analyzer/DESIGN.md §3-§6), write "analyzer Stage N"; **tile stage** — a receiver decode attempt kind, scan, union, retry150, cond150, local150 (`AttemptFact.stage`, API.md §2).

---

## Process

### go
The owner's explicit permission, in the current session, for a physical
action, a heavy run, a merge or any remote interaction; one go per run.
- Owner: CLAUDE.md.

### historical record
The documents that record what was measured, decided or reviewed on a date:
experiments/, dated records, reviews, retired designs, docs/archive/. They
keep their words and are not edited.
- Owner: none (this glossary); the sorting is docs/GLOSSARY-SORTING.md.
- Senses: **the measured record** — experiments/NNN-*.md (CLAUDE.md); **build record** — a bootstrap R.json and its prov record; **of record** — promoted by the owner (print of record) or made from a clean HEAD (set of record).

### live document
A document that states how things are today: the normative documents named
in CLAUDE.md, the live designs, the READMEs, docs/TODO.md. It uses this
glossary's words.
- Owner: none (this glossary); the sorting is docs/GLOSSARY-SORTING.md.

### normative
Said of a document that the code must follow; a deviation needs an explicit
amendment in it.
- Owner: docs/HOLO-DESIGN.md (the opening: "normative for everything under src/holo"); CLAUDE.md (the list).
- Note: docs/PRINTED-FORMAT.md ranks below HOLO-DESIGN and FORMAT-SPACE and loses to the code and goldens.

### ruling
A decision by the owner, recorded with its date and reason. A ruling is the
learned record, not a fence; in prose say what was decided and when.
- Owner: bootstrap/RECORD.md (index); the designs inline ("RULED date").
- Note: bootstrap rulings are numbered per record file and restart in each; a bare number is ambiguous.

### run
One started-and-finished activity of the project; always say which kind.
- Owner: CLAUDE.md; analyzer/DESIGN.md §0.1.
- Senses: **physical run** — one print or scan (CLAUDE.md, "one go per run"); **decode run** — a receiver run and its run dir; **analyzer run** — see [analyzer run](#analyzer-run); **build run** — a rebuild_v2.py or converge.py invocation.

### wave
A numbered work package: the page-field receiver was built in waves W1 to W9
(src/holo/receiver/docs/PAGE-FIELD-PLAN.md), and "W8" dates the amendment of
2026-09-08; ruling tags such as "W8 R-A" name a decision of that wave.
- Owner: docs/PAGE-FIELD-DESIGN.md (the status line); src/holo/receiver/docs/PAGE-FIELD-PLAN.md.
- Note: the analyzer numbers its own packages (W1c, W8 in analyzer/DESIGN.md); say whose wave.

---

## Index

- [address word](#address-word)
- [addressing](#addressing)
- [adoption](#adoption)
- [affine](#affine)
- "AffinePose": retired, see [pose](#pose)
- [alphabet](#alphabet)
- [AltaLink](#altalink)
- [analyzer run](#analyzer-run)
- [aperture](#aperture)
- "Archive": retired, see [rung](#rung)
- "Archive": retired, see [stage](#stage)
- [arm](#arm)
- [audited cells](#audited-cells)
- [balance law](#balance-law)
- [bank](#bank)
- [base cycle](#base-cycle)
- [base snapshot](#base-snapshot)
- [bookmark](#bookmark)
- [bootstrap chain](#bootstrap-chain)
- "box": retired, see [aperture](#aperture)
- [BP](#bp)
- [calibration](#calibration)
- [Canon LiDE 400](#canon-lide-400)
- [capture](#capture)
- "cargo": retired, see [data cell](#data-cell)
- [carried field](#carried-field)
- [cascade](#cascade)
- [cascade generation](#cascade-generation)
- [cell](#cell)
- "cell size": retired, see [pitch](#pitch)
- "cell size c": retired, see [pitch](#pitch)
- [cell-edge convention](#cell-edge-convention)
- "cert": retired, see [certificate](#certificate)
- [certificate](#certificate)
- [certificate source](#certificate-source)
- [channel](#channel)
- [close](#close)
- [cm2](#cm2)
- "cmy4": retired, see [alphabet](#alphabet)
- "cmy4-solid(C)": retired, see [alphabet](#alphabet)
- "CMY7": retired, see [family](#family)
- "CMY8": retired, see [family](#family)
- "cmyw": retired, see [alphabet](#alphabet)
- [code rate](#code-rate)
- "codec": retired, see [codec profile](#codec-profile)
- [codec profile](#codec-profile)
- [coding](#coding)
- "colorant": retired, see [toner](#toner)
- [colour](#colour)
- [colour head](#colour-head)
- [column groups](#column-groups)
- "common": retired, see [plane-common](#plane-common)
- "composite": retired, see [mapping](#mapping)
- "composite pose": retired, see [mapping](#mapping)
- "composite pose": retired, see [pose](#pose)
- [consult](#consult)
- [convergence](#convergence)
- [data cell](#data-cell)
- [decision cell](#decision-cell)
- "density rung": retired, see [rung](#rung)
- "density rung": retired, see [site count](#site-count)
- [descriptor](#descriptor)
- "device dot": retired, see [dot](#dot)
- [dot](#dot)
- [dpi](#dpi)
- [dust](#dust)
- "dust cycle": retired, see [base cycle](#base-cycle)
- [emission](#emission)
- [engine](#engine)
- [engine grid](#engine-grid)
- [envelope](#envelope)
- [ESI](#esi)
- [evidence](#evidence)
- [evidence revision](#evidence-revision)
- [experiment log](#experiment-log)
- [export-facts](#export-facts)
- [exposure](#exposure)
- [face](#face)
- [fact](#fact)
- [fact family](#fact-family)
- "factor": retired, see [scale](#scale)
- "facts file": retired, see [snapshot](#snapshot)
- [family](#family)
- "family seed": retired, see [site seed](#site-seed)
- [filler](#filler)
- [finder](#finder)
- [fold](#fold)
- "footing": retired, see [footing](#footing) and [ppc](#ppc)
- [format id](#format-id)
- [format ref](#format-ref)
- [format row](#format-row)
- [forward](#forward)
- [fossil](#fossil)
- [fountain](#fountain)
- [fountain block](#fountain-block)
- "fountain source stream": retired, see [envelope](#envelope)
- [free planes](#free-planes)
- [fresh](#fresh)
- "furniture": retired, see [pilot](#pilot)
- "furniture density": retired, see [site count](#site-count)
- [gate](#gate)
- [gauge](#gauge)
- [generation](#generation)
- [go](#go)
- [golden](#golden)
- "head": retired, see [colour head](#colour-head)
- [header](#header)
- [historical record](#historical-record)
- [holo3](#holo3)
- "HP CLJ M281fdw": retired, see [M281](#m281)
- "HP Color LaserJet MFP M281fdw": retired, see [M281](#m281)
- [inner code](#inner-code)
- [Jacobian](#jacobian)
- [job](#job)
- "kept cells": retired, see [audited cells](#audited-cells)
- [keystream](#keystream)
- [label bits](#label-bits)
- [landing](#landing)
- [lane](#lane)
- "lane pixel": retired, see [level pixel](#level-pixel)
- "lane rung": retired, see [ppc](#ppc)
- [lane-page](#lane-page)
- [lap](#lap)
- [layer](#layer)
- [LDPC mother code](#ldpc-mother-code)
- [leaf](#leaf)
- [ledger](#ledger)
- [level](#level)
- [level pixel](#level-pixel)
- [live document](#live-document)
- [LLR](#llr)
- [M281](#m281)
- [manifest](#manifest)
- [mapper](#mapper)
- [mapping](#mapping)
- [merge-facts](#merge-facts)
- [metadata](#metadata)
- [monolith](#monolith)
- [native pixel](#native-pixel)
- non-affine part over the window: see [window remainder](#window-remainder)
- [normative](#normative)
- "observation clock": retired, see [evidence revision](#evidence-revision)
- [OCR-B](#ocr-b)
- [order tuple](#order-tuple)
- [ordinal](#ordinal)
- [page](#page)
- [page cell](#page-cell)
- [page domain](#page-domain)
- [page field](#page-field)
- [page origin](#page-origin)
- "page rung": retired, see [ppc](#ppc)
- [paper profile](#paper-profile)
- "patch": retired, see [window](#window)
- "payload cells": retired, see [data cell](#data-cell)
- [payload](#payload)
- [payload profile](#payload-profile)
- "period tile": retired, see [tile](#tile)
- [pilot](#pilot)
- pilot density: see [site count](#site-count)
- "pilot word": retired, see [address word](#address-word)
- [pitch](#pitch)
- [placement](#placement)
- "plan cells": retired, see [region frame](#region-frame)
- [plane](#plane)
- [plane-as-K](#plane-as-k)
- [plane-common](#plane-common)
- printer dot: see [dot](#dot)
- resolution level: see [level](#level)
- scan resolution: see [dpi](#dpi)
- [the Plate](#the-plate)
- [platen placement](#platen-placement)
- "point builder": retired, see [mapping](#mapping)
- [pooled colour context](#pooled-colour-context)
- "pooled colour ctx": retired, see [pooled colour context](#pooled-colour-context)
- "pooled ctx": retired, see [pooled colour context](#pooled-colour-context)
- [pooled fit](#pooled-fit)
- [pose](#pose)
- pose aperture: see [aperture](#aperture)
- "pose box": retired, see [aperture](#aperture)
- [the pose's ink](#the-poses-ink)
- [ppc](#ppc)
- [presence bits](#presence-bits)
- [price](#price)
- [primer](#primer)
- [print](#print)
- [print set](#print-set)
- [printed field](#printed-field)
- "printer field": retired, see [page field](#page-field)
- "px/cell": retired, see [ppc](#ppc)
- [q](#q)
- "R0": retired, see [the Plate](#the-plate)
- [R2 pages](#r2-pages)
- "RE-FIT": retired, see [refit](#refit)
- "re-fit": retired, see [refit](#refit)
- read aperture: see [aperture](#aperture)
- "read box": retired, see [aperture](#aperture)
- "recipient": retired, see [finder](#finder)
- "reference ink": retired, see [the pose's ink](#the-poses-ink)
- "reference sites": retired, see [pilot](#pilot)
- [refinement](#refinement)
- "refinement lane": retired, see [refinement](#refinement)
- [refit](#refit)
- [region](#region)
- [region frame](#region-frame)
- [residue row](#residue-row)
- [resume](#resume)
- "resume file": retired, see [resume](#resume)
- [round](#round)
- [round trip](#round-trip)
- [route](#route)
- [row](#row)
- [row seed](#row-seed)
- [ruling](#ruling)
- [run](#run)
- [run section](#run-section)
- [rung](#rung)
- [rung ladder](#rung-ladder)
- "rung pixel": retired, see [level pixel](#level-pixel)
- [sample point](#sample-point)
- "sampling box": retired, see [aperture](#aperture)
- [scale](#scale)
- [scan](#scan)
- "scan file": retired, see [capture](#capture)
- [scrap](#scrap)
- [set of record](#set-of-record)
- [sheet](#sheet)
- "SheetField": retired, see [page field](#page-field)
- [shortening](#shortening)
- "side": retired, see [page](#page)
- [site](#site)
- [site count](#site-count)
- [site seed](#site-seed)
- [slot mapping](#slot-mapping)
- [snapshot](#snapshot)
- [stage](#stage)
- [state](#state)
- "state file": retired, see [resume](#resume)
- "state file": retired, see [snapshot](#snapshot)
- [store](#store)
- [stream](#stream)
- [subject](#subject)
- [support](#support)
- [survey](#survey)
- [sweep](#sweep)
- [swim](#swim)
- "symbol": retired, see [symbol](#symbol)
- [symbol](#symbol)
- [term](#term)
- [tier](#tier)
- [tile](#tile)
- [tile counter](#tile-counter)
- [tile grid](#tile-grid)
- [tile matrix](#tile-matrix)
- "tile slot": retired, see [tile](#tile)
- [tile-lane](#tile-lane)
- [tile-stream](#tile-stream)
- [toner](#toner)
- "typed rung": retired, see [rung](#rung)
- [union](#union)
- [union base](#union-base)
- [user bits](#user-bits)
- "v0.2: family = density rung only": retired, see [family](#family)
- "value block": retired, see [run section](#run-section)
- "value line": retired, see [run section](#run-section)
- [verdict](#verdict)
- [VERIFIED](#verified)
- [volume](#volume)
- [wake](#wake)
- [wave](#wave)
- [window](#window)
- "window gauge": retired, see [window remainder](#window-remainder)
- [window remainder](#window-remainder)
- [window nuisance](#window-nuisance)
- [window plan](#window-plan)
- [window-local cell](#window-local-cell)
- "window/patch ordinals": retired, see [window](#window)
- [word gate](#word-gate)
- "word ink": retired, see [the pose's ink](#the-poses-ink)
- "word tile": retired, see [tile](#tile)
- "work key": retired, see [tile-stream](#tile-stream)
- [yield](#yield)
