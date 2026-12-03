"""rebuild_v2.py -- regenerate the bootstrap's print set (stages 1-4, and
stage 5 when --stage5 is given) from the committed texts and frozen
spellings: the chain as the tree holds it (since 2026-11-08 the all-out run,
STAGE1-REVAMP-2026-11-06.md; its first target was the candidate print of
record v2, the fixed point of ruling 60's convergence of 2026-10-23).

The texts (read, never written): stage1/template.py, stage1/frozen_lower.json
and frozen_upper.json (the frozen spellings of stage1/search.py; the searches
are NOT run here), r2reader/reader_lite_v1.py (b.py's text, its S2
token since 2026-11-03, N2 / B2 before; since 2026-11-06 generated from
r2reader/reader_template.py's TEMPLATE, the residue reader of R2-FORMAT
v2), stage3/c.py (the R2 content: the descent kept from stage3/make_c.py's
seeded search under the converged b.py, 2026-11-08, sha256 721b184e2a8ec223;
the generation is a search and is not run here; make_c_cv.py, the variant
of the 2026-10-23 convergence, left for the attic on 2026-11-09,
ARCHIVE-INDEX-2026-11-09.md).  The stage-4 volume is an INPUT:
build/stage4/sheets/vol, made by stage4/sheets_d.py, 2 pages of
1i200-k-r0547-p100-v1@35x24 carrying the stage-4 payload, checked page by
page against its manifest and imagemasks.  --vol names it; since the
evening of 2026-11-08 the default is the volume build/stage4/stage4.json
names (its sheets record's vol, written by stage4/e2e_d.py) when that file
exists, else that folder (from the morning of 2026-11-08 the folder; until
then the default named build/stage3/e2e/T1/vol, the fifteen-page volume
that stage3/e2e_c.py built until 2026-11-03, which no longer exists).
--commit SHA, the release in the stage-4 header, defaults since the evening
of 2026-11-08 to bootstrap/release.json's commit (bootstrap/release.py);
the flag stays and overrides it (from 2026-11-03 to then it was required:
stage3/e2e_c.py has named no T1_COMMIT since 2026-11-03).  Since 2026-12-02
the default is the release commit bootstrap/release.py reads from git when
main() starts (the newest annotated tag release-N-export that this
checkout's HEAD reaches, else the one ~/src/paper-store-rel's HEAD reaches; neither:
the run stops with release.py's message before any step); importing this
module reads no release.  --date D, the
date of the identity lines and of print-D.pdf, is required since 2026-11-08
(it defaulted to 2026-10-23, so a run without it named the print after the
v2 print of that day).

OUT, the print set's folder (since 2026-11-08, card 11 of
PIPELINE-REVIEW-2026-11-08.md, finding I4): --out DIR, or by default
bootstrap/build/print/DATE-HEAD8/ (bootstrap/paths.PRINT; HEAD8 the first 8
hex of the worktree's HEAD, then -dirty when `git status --porcelain` lists
anything or git cannot say), e.g. build/print/2026-11-08-3d9b0ab6-dirty/.
Until then the default was bootstrap/build/sheets/.  Every step writes into
OUT.partial, emptied first (each run of --twice starts from it empty), and
OUT.partial is renamed to OUT only when every step and check passed (step
7); on any failure, a refused stage-5 row among them, OUT is left as it was
and the build stays in OUT.partial.  Steps, into OUT.partial:
  1. stage 1, both cases, c.py as the content: stage1/chain_v2.py make CASE
     (stage1/make_typed.py: the fixed point, the frontier under the
     printer's gates, gen.gate_payload since 2026-11-06, the proofs, the
     second byte-compared build) into OUT.partial/stage1/ (OUT's stage1/ is
     its own build; --out bootstrap/build/sheets lands it as the chain
     build, bootstrap/paths.CHAIN, which stage1/chain_v2.py build also
     writes; until card 11 the default OUT did; make removes the case
     folder's r2/, pages.json and, since card 12, pages.prov.json first;
     make_typed.py writes build.prov.json);
  2. the R2 pages, both cases: stage1/chain_v2.py pages CASE (e2e.py's page
     step: payload, r2/gen.py pages, verify_grid, the nominal renders); since
     2026-11-06 R2-FORMAT v2, two pages of residue blocks with no header, the
     record's counts the blocks needed and the blocks on each page, and
     since 2026-11-08 the sha256 of the b.py and the bundle it was made
     from, and pages.prov.json beside pages.json; make_sheets_v2.py checks both case folders with
     bootstrap/paths.fresh before it reads them;
     then, since 2026-11-08 night (card 13 of PIPELINE-REVIEW-2026-11-08.md,
     finding H3), the QR codes: stage1/qr/make_qr.py --s1 OUT.partial/stage1
     --out OUT.partial/qr/ (segno and zxing-cpp from env/, each code read
     back to its exact input), made from the a.py and data.txt this run
     built, so they are never stale; stage1/qr/ is not written (the codes
     there are the record of the print's, written only by an explicit
     make_qr.py run, since 2026-11-09; chain_v2.py build writes its own
     into <out>/qr/);
  3. the sheets: stage1/make_sheets_v2.py (the for-print print-DATE.pdf of
     ruling 62 through stage1/print_sheets.py -- its QR codes read from
     OUT/qr/ (make_sheets_v2.py --qr; until 2026-11-08 night from stage1/qr/,
     made by hand), refused if a.py or data.txt moved;
     the stage-4 pages headed in the left margin, their headed PostScript in
     OUT/stage4-ps/; chain-DATE.pdf, the print's reading copy at 300 dpi
     grey since 2026-11-08, never printed; previews, MANIFEST.txt; every
     1-bit page round-tripped through ghostscript pixel-exact, since
     2026-11-08 all six, sheets 1 and 2 made 1 bit instead of grey JPEG).
     Since 2026-11-08 also print-DATE-vector.pdf, the compact print
     (stage1/print_vector.py: the same pages as vector text in the print's
     faces and image masks of whole cells, through ghostscript's pdfwrite,
     each page checked against the bitmap print at 600 dpi; the bitmap print
     stays the file of record), and the viewing PDFs
     stages1-2-listing-data-upper.pdf, stage3-r2-pages.pdf and
     stage4-archive-pages.pdf are not made;
  4. stage 5, since 2026-11-08, when --stage5 PAYLOAD names the final
     stage-5 payload (today build/stage5/cm2-final/payload.bin; without it
     the step is skipped and MANIFEST.txt says so): for each row of
     --stage5-rows (ROW:ENGINE,...; default STAGE5_ROWS, the two rows of
     record, three since the owner's addition of 2026-11-08: c2-cmy-r0850 and
     c2-k-r0850 for the HP M281, c2-cmy8-r0775x0850x0700 for the Xerox AltaLink
     C8245, all @52x36; since 2026-12-02 c2-cmy-r0850x0775 and c2-k-r0850 for
     the M281, c2-cmy8-r0775x0775x0700 for the AltaLink, all @52x36: the
     owner, 2026-12-02, "CMY8: r0775 / r0775 / r0700, M down only" (the cmy8
     rates are C, M, Y: M r0850 -> r0775), "CMY: take the weaker stream done
     1." (the cmy rates are the streams hi, lo; lo, the weaker, r0850 ->
     r0775), "K: leave as is."), `holo generate --format ROW --paper A4-6mm --printer ENGINE
     --source-fraction Q` (Q from --stage5-q, default 0.7) into
     OUT/stage5/<slug>-vol/, then stage5/sheets_e.py into OUT/stage5/<slug>/
     (print.pdf, print-duplex.ps, ps/pageNNN.ps, previews, sheets.json); the
     slug is the row without its pitch and grid plus q, e.g. cmy-r0850-q07.
     Each row is its own print job for its own engine (the M281 refuses
     CMY8, so the CMY8 row names the AltaLink).  A refusal by holo generate
     or sheets_e.py stops that row only: MANIFEST.txt names the row and the
     reason, the other rows are built, and the run exits 2 after its checks
     without renaming OUT.partial (since card 11; until then OUT was written)
     (the K row was refused so on the morning of 2026-11-08, sheets_e.py
     reading only a colour volume's GT; since the same day it takes a K
     volume's one plane, and all three rows build).
     Before any step (since 2026-11-08, PIPELINE-REVIEW-2026-11-08.md
     finding S4) the payload must have a passing round trip:
     stage5/roundtrip_e.py's rt.json, named by --stage5-rt RT.JSON or by
     default DIR/../rt-NAME/rt.json for a payload DIR=.../NAME/payload.bin
     (build/stage5/rt-cm2-final/rt.json for today's), checked by
     roundtrip_e.verdict (the record's payload is this one, by its sha256
     or, for a record from before 2026-11-08, by the run folder's e.py and
     e.ata; e.py exited 0; every file restored with no difference; the tree
     id; the git checks); without one the run is refused, and MANIFEST.txt's
     stage-5 section names the record.  Until then any --stage5 file was
     taken.  Since 2026-11-09 that check is one of the pre-checks below,
     made before any step.
     sheets_e.py's pdfwrite runs with GS_OPTIONS='-dOmitInfoDate -dOmitID
     -dOmitXMP', so ghostscript puts no time into print.pdf and the file is
     the same on every run; the hand-made print.pdf of the morning of
     2026-11-08 differs from it only in those fields.  Until the evening of
     2026-11-08 this script set GS_OPTIONS for sheets_e.py; since then
     sheets_e.py sets it itself (bootstrap/gs.py's pdfwrite), so it run
     alone writes the same print.pdf.  MANIFEST.txt gets a
     stage-5 section after the sheets';
     since 2026-11-09 (card 9 of PIPELINE-REVIEW-2026-11-08.md, finding H4)
     each row's section and its PRINT-SET.txt entry say whether a passing
     simulated round trip exists for exactly these pages, by their job key
     (stage5/simulate.py: the sha256 of the job's PostScript pages in
     order, its record looked up in build/stage5/simulate/<key16>/), or
     that none is recorded; with --simulate (and only then: the heavy step
     runs on demand, the owner's ruling of 2026-11-08 evening) the step
     runs stage5/simulate.py JOBDIR --workers N --payload PAYLOAD
     --job-label OUT/stage5/<slug> for each row after its sheets (the label
     since 2026-11-09: the record names the job's folder in the landed OUT,
     not OUT.partial; N from --simulate-workers, default 8; its log in
     logs/stage5-simulate-<slug>.out, a no-op for pages that already have a
     passing record, so the second run of --twice decodes nothing), and a
     row whose simulation is not VERIFIED is refused like a row
     stage5/sheets_e.py refuses (its job is kept; exit 2, OUT.partial not
     renamed); --simulate without --stage5 is refused.  Under --twice a
     refused row stops the rebuild after the first run (since 2026-11-09;
     before, both runs were made, the second for nothing);
  5. since 2026-11-08 (card 12 of PIPELINE-REVIEW-2026-11-08.md, findings
     R1 and R4), the provenance: the prov record (bootstrap/prov.py,
     <record>.prov.json) of every record this run consumed is copied into
     OUT/prov/<name>.prov.json, and OUT/prov/index.json lists each record
     with its state (ok, none: no prov record beside it, stale, invalid,
     absent): the two chain builds and their pages (made by steps 1 and 2),
     OUT/qr/qr.json (stage1/qr/qr.json until 2026-11-08 night), build/stage3/make_c.json, build/stage4/stage4.json,
     its pack.json and the volume's sheets.json, and with --stage5 the
     payload's rt.json, finish.json, its pack's pack.json, build/stage5/
     tag.json and each row's sheets.json.  MANIFEST.txt's opening paragraph
     (every line before 'print-DATE.pdf is the file to print') is then
     written from them: the stages as the sheets' headers name them, HEAD
     and the dirty flag, the python, ghostscript and Pillow versions, and a
     line per record (its producer, HEAD, inputs, checks passed, or that it
     has no prov record); until then it was hand-written and named the
     convergence of 2026-10-23 and 'stages 1-4, ruling 34' (finding R4).
     The rest of MANIFEST.txt is as before; OUT/prov/ is not in SHA256SUMS;
  6. OUT/SHA256SUMS: every file the steps wrote that the print is made of
     (since 2026-11-08 also print-DATE-vector.pdf and each stage-5 row's
     print.pdf, print-duplex.ps and ps pages; since 2026-11-08 night
     qr/qr-a.pbm and qr/qr-d.pbm; the prov records and
     PRINT-SET.txt are not in it).  leaves.pdf is not part of the set since
     2026-11-09 (card 25 of PIPELINE-REVIEW-2026-11-08.md): stage1/leaves.py
     still writes it where it runs (a reading aid; build/stage1/<case>/ by
     default), but make_sheets_v2.py no longer writes it into OUT/stage1/upper/,
     and it is not in SHA256SUMS or MANIFEST.txt; leaf3.txt and leaf4.txt,
     which stage1/print_sheets.py reads, stay in OUT and in the sums.  Before the sums the name OUT.partial is
     replaced by OUT's (prov.relocate) in every .json and .txt file under
     OUT.partial, so the build names its files where they land: since
     2026-11-08 evening also the records the producers wrote inside the
     build (stage1's build.json and pages.json, the stage-5 sheets.json,
     their prov records, whose record and in-build input sha256 are re-hashed
     to the rewritten files, and the copies in prov/), so that prov.status
     and bootstrap/status.py read the landed build fresh; from card 11 to
     then only MANIFEST.txt and prov/index.json, the records keeping
     OUT.partial.  MANIFEST.txt's opening names those records relative to
     OUT, and the others relative to the repository root, never by an
     absolute path (since 2026-11-08 evening);
  7. since 2026-11-08 (card 11), the checks, then the landing.  The checks:
     with --twice the second run's MANIFEST.txt and SHA256SUMS against the
     first's, asserted (the only assert of identity); with --against DIR
     the build against DIR's
     SHA256SUMS and MANIFEST.txt (another build's folder, e.g.
     bootstrap/build/sheets-run4), instead of against OUT's own earlier
     content: the files that must be equal by sha256 are the three print
     PDFs (print-D.pdf, print-D-vector.pdf, chain-D.pdf), the stage-4 ps
     pages (stage4-ps/) and the stage-5 files (stage5/; not compared when
     this build or DIR has none, and said so); the other lines of
     SHA256SUMS and MANIFEST.txt's differences are listed, not asserted;
     the report goes to stdout and OUT/logs/against.txt.  Without
     --against, a MANIFEST.txt (and SHA256SUMS) already in OUT is treated
     as an implicit --against since 2026-11-08 evening: the same report,
     with its differences listed and nothing asserted, so a build into an
     OUT that holds an older print (build/sheets' of 2026-11-06, say) lands,
     the older one renamed to OUT.replaced-N; from card 11 to then the new
     build had to be byte-identical to it, as before card 11.  Then
     OUT.partial/PRINT-SET.txt, what is to be printed, in order, with sha256
     and pages: the bitmap print print-D.pdf, the vector print
     print-D-vector.pdf, each stage-5 row's job by the route the owner
     printed the stage-5 candidate with on 2026-11-07 (docs/EXPERIMENT-LOG.md,
     experiments/047's appendix: page 1 of print.pdf from a viewer at 100 %,
     then the whole of print-duplex.ps raw, all N pages, its page 1 a
     duplicate of the viewer's page, not scanned on 2026-11-07), and the
     reading copy chain-D.pdf, marked never printed (not in SHA256SUMS: it
     carries the sha256 itself).  The landing: an OUT
     already there is renamed to OUT.replaced-N (the first free N; this
     script removes none), OUT.partial is renamed to OUT, and when OUT lies
     in bootstrap/build/print/ the symlink build/print/current
     (paths.PRINT_CURRENT) is moved to it.
THE PRE-CHECKS (since 2026-11-09; before, a missing or stale stage-4 volume
was found only at the sheets step, after both chain builds and the QR
step, and a font that was not the print of record's was a WARNING at the
end), every input checked before the first step, the run refused (exit 1,
nothing built, OUT and OUT.partial untouched) on any failure, all failures
named; the lines go to stdout and to OUT.partial/logs/prechecks.txt:
  - the stage-4 volume (--vol): its folder, its manifest.json, each page's
    PostScript (by the manifest's sha256), GT and .k.npy, and the
    sheets.json beside it naming the manifest's payload (check_volume);
  - with --stage5, the payload's passing round trip (stage5_roundtrip, as
    above);
  - the two system faces, Menlo and Andale Mono, against
    stage1/make_sheets_v2.py's FONT_SHA256 (read by the ast): a missing or
    other face is a refusal, since the PDFs would differ from the print of
    record (check_fonts; make_sheets_v2.py run alone still only warns);
  - the release clone (~/src/paper-store-rel): no step of this script
    reads it (stage 4's volume and the stage-5 payload, made from it by
    stage4/e2e_d.py and stage5/export_tag.py, pack_e.py, are inputs here),
    so it is not checked, and the log says so; since 2026-12-02 only the
    release's ids are read from git (bootstrap/release.py, --commit's
    default), from this checkout or that clone;
  - bootstrap/status.py's lines for what the chain build is made of and
    the stage-4 build: its c.py line (stage3/c.py against
    build/stage3/make_c.json and its source) always, and its stage-4 lines
    (stage4-tree, stage4-d.py, stage4-payload, stage4-pages) when --vol is
    this tree's build/stage4 volume; a stale or absent line refuses the
    run, a line that is fresh with 'not checked' (a record that predates a
    check, or no make_c.json) passes and is logged.  A --vol outside this
    tree's build/stage4 (another worktree's volume, say) is not the
    volume status.py reads, so its stage-4 lines are not applied, and the
    log says so; the volume is then checked by check_volume alone; a
    --vol inside build/stage4 that is not the volume stage4.json names
    is refused.
Since 2026-11-02 the stage-4 header carries the row with its grid
(C3-K-R0547@35x24, make_sheets_v2.stage4_header), so a default run no longer
reproduces the stage-4 pages, MANIFEST.txt or SHA256SUMS of the v2/v3 print
of 2026-10-23/26 (CONVERGENCE-2026-10-23b.md:136, :145-149); an OUT from
before then is listed as different (step 7; until 2026-11-08 evening it
failed the MANIFEST.txt identity check).
A run without --against that finds a MANIFEST.txt from an earlier run in
OUT lists where the new build differs from it and asserts nothing (since
2026-11-08 evening; until then it asserted byte identity); --twice runs the
whole rebuild twice and asserts that the second run is byte-identical to
the first (step 7).  Not
touched: bootstrap/build.py,
bootstrap/loader/ (the print of record of 2026-10-20).
The interpreter of every step is bootstrap/env.py's PY (the venv's
env/bin/python, env/bin/python here; since
2026-11-08, spelled here as that literal before) and ghostscript's switches
come from bootstrap/gs.py.
--approve-words (since 2026-11-08 evening, card 14 of
PIPELINE-REVIEW-2026-11-08.md) is passed to make_sheets_v2.py: the sheet
words are pinned by sha256 in stage1/print_sheets.py (WORDS, WORDS_PIN),
and a build whose words differ stops at the sheets step unless the flag is
given, which lets the build go on with the words as they are and prints,
on stderr at the end of the run (and in logs/sheets.out), the exact
WORDS_PIN line to put into print_sheets.py by hand; no step writes the
source (since the same evening; first the flag re-pinned that line in
place, finding S8's pattern); the numbers in the words come from the chain
build (print_sheets.numbers), no longer from a hand-typed PIN.

  PYTHONPATH=src:. env/bin/python bootstrap/rebuild_v2.py --date D [--commit SHA] [--out DIR]
      [--vol DIR] [--stage5 PAYLOAD [--stage5-rows ROW:ENGINE,...] [--stage5-q Q] [--stage5-rt RT.JSON]
      [--simulate [--simulate-workers N]]] [--twice] [--against DIR] [--approve-words]
(--simulate and --simulate-workers since 2026-11-09, card 9)
"""
import argparse
import ast
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

BOOT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BOOT)
# the texts this run reads (the QR codes' pbm files left the list on 2026-11-08 night: step 2 makes them)
TEXTS = ['stage1/template.py', 'stage1/frozen_lower.json', 'stage1/frozen_upper.json',
         'r2reader/reader_lite_v1.py', 'stage3/c.py']


# the rows of record (2026-11-08): ROW:ENGINE, the row as holo generate --format spells it, the emission engine;
# the K-only row on the M281 added by the owner the same day.  Since 2026-12-02 (the owner: "CMY8: r0775 / r0775 /
# r0700, M down only", "CMY: take the weaker stream done 1.", "K: leave as is.") cmy8 M r0850 -> r0775 (C, M, Y)
# and cmy lo r0850 -> r0775 (hi, lo; lo the weaker stream); until then c2-cmy-r0850 and c2-cmy8-r0775x0850x0700.
STAGE5_ROWS = ('c2-cmy-r0850x0775@52x36:hp-m281,c2-cmy8-r0775x0775x0700@52x36:xerox-altalink-c8245,'
               'c2-k-r0850@52x36:hp-m281')
sys.path.insert(0, BOOT)
import cli  # noqa: E402  (bootstrap/cli.py: argparse, unknown flags refused, --help writes nothing; 2026-11-08)
import env as ENV  # noqa: E402  (bootstrap/env.py, 2026-11-08: PY, the venv interpreter; child_env)
import gs as GH  # noqa: E402  (bootstrap/gs.py, 2026-11-08: GS_OPTIONS)
import release  # noqa: E402  (bootstrap/release.py, 2026-11-08: the release id, from release.json; from git since 2026-12-02)
import paths  # noqa: E402  (bootstrap/paths.py, 2026-11-08: SHEETS, STAGE4_JSON, STAGE4_VOL)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: the prov records folded into OUT/prov/, the opening)
PY = ENV.PY


def _simulate_module():
    """bootstrap/stage5/simulate.py by its path (since 2026-11-09, card 9: lookup and summary of a job's
    simulated round trip), so stage5/ is not put on sys.path."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('simulate', os.path.join(BOOT, 'stage5', 'simulate.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SIM = _simulate_module()
STAGE4_JSON = paths.STAGE4_JSON          # build/stage4/stage4.json
STAGE4_VOL = paths.STAGE4_VOL            # build/stage4/sheets/vol


def stage4_vol() -> str:
    """--vol's default: the volume build/stage4/stage4.json's sheets record
    names (a path relative to the repository root, as stage4/sheets_d.py
    writes it) when the file exists and names one, else STAGE4_VOL."""
    if os.path.exists(STAGE4_JSON):
        with open(STAGE4_JSON) as f:
            vol = json.load(f).get('sheets', {}).get('sheets', {}).get('vol')
        if vol:
            return os.path.join(ROOT, vol)
    return STAGE4_VOL


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--commit',
                   help="the release in the stage-4 header, 8 to 40 hex; default the release commit, read from git "
                        "when the run starts (bootstrap/release.py, since 2026-12-02; release.json's until then)")
    p.add_argument('--out', metavar='DIR',
                   help="the print set's folder, built in DIR.partial and renamed on success; default "
                        "build/print/DATE-HEAD8/ (-dirty appended for a dirty worktree), build/print/current moved "
                        'to it (until 2026-11-08: build/sheets)')
    p.add_argument('--vol', default=stage4_vol(),
                   help="stage 4's volume, default %(default)s (the one build/stage4/stage4.json names, else "
                        'build/stage4/sheets/vol)')
    p.add_argument('--date', metavar='YYYY-MM-DD', help="the identity lines' date and print-DATE.pdf's; required")
    p.add_argument('--stage5', metavar='PAYLOAD', help='the final stage-5 payload; absent: stage 5 is skipped')
    p.add_argument('--stage5-rows', metavar='ROW:ENGINE,...', default=STAGE5_ROWS, help='default %(default)s')
    p.add_argument('--stage5-q', metavar='Q', default='0.7', help='the source fraction, default %(default)s')
    p.add_argument('--stage5-rt', metavar='RT.JSON',
                   help="the payload's round trip record (stage5/roundtrip_e.py's rt.json), which must pass; default "
                        'DIR/../rt-NAME/rt.json for a payload DIR=.../NAME/payload.bin (build/stage5/cm2-final/'
                        'payload.bin: build/stage5/rt-cm2-final/rt.json)')
    p.add_argument('--simulate', action='store_true',
                   help='with --stage5: run stage5/simulate.py for every stage-5 row after its sheets (the heavy '
                        'step, hours of cpu; a no-op for pages with a passing record); a row not VERIFIED is refused '
                        '(since 2026-11-09)')
    p.add_argument('--simulate-workers', metavar='N', default='8',
                   help="--simulate: the receiver's workers, default %(default)s")
    p.add_argument('--twice', action='store_true', help='run the whole rebuild twice and assert the same')
    p.add_argument('--against', metavar='DIR',
                   help="an earlier build to compare with instead of OUT's own earlier content: the three print "
                        'PDFs, stage4-ps/ and stage5/ by SHA256SUMS must be equal; the other files and MANIFEST.txt '
                        'are listed where they differ')
    p.add_argument('--approve-words', action='store_true',
                   help="passed to make_sheets_v2.py: build with sheet words that differ from the pinned set; the "
                        "WORDS_PIN line to put into stage1/print_sheets.py by hand is printed at the end, the source "
                        'is never written (since 2026-11-08 evening)')
    return p


A = cli.parse(flags(), strict=__name__ == '__main__')
OUT = None                               # main(): --out, or default_out(); the build lands here when it passed
WORK = None                              # main(): OUT + '.partial', the folder every step writes into (card 11)
GIT = None                               # main(): prov.git_state() of the worktree at the start
STAGE5_JOBS = []                         # stage5(): (row, engine, slug, sheets.json) of each row built
SIMULATED = {}                           # stage5(): slug -> (job key, record path or None, record or None), card 9
VOL = os.path.abspath(A.vol)   # stage 4's volume (since 2026-11-08; before: build/stage3/e2e/T1/vol, gone)
DATE = A.date
COMMIT = A.commit                        # the release in the stage-4 header; None: main() reads the release from git
STAGE5 = A.stage5                        # the final stage-5 payload; absent: stage 5 is skipped
STAGE5 = os.path.abspath(STAGE5) if STAGE5 else None
STAGE5_RT = None                         # main(): (the rt.json, how the payload was matched), checked before any step
REFUSED = []                             # stage-5 rows a tool refused, (row, reason); the run then exits 2
PRECHECKS = []                           # main(): the pre-checks' log lines, written by once() to logs/prechecks.txt
MAKE_SHEETS = os.path.join(BOOT, 'stage1', 'make_sheets_v2.py')   # FONT_SHA256, the faces of the print of record
STATUS = os.path.join(BOOT, 'status.py')                          # its c.py and stage-4 lines, the pre-checks
PIN_LINE = []                            # once(): the WORDS_PIN line make_sheets_v2.py --approve-words printed, if any
STAGE5_PAPER = 'A4-6mm'
STAGE5_Q = A.stage5_q
# ghostscript reads GS_OPTIONS before its own arguments: pdfwrite without its time stamps, so print.pdf is reproducible;
# sheets_e.py's pdfwrite sets it itself since 2026-11-08 (gs.pdfwrite), named here for MANIFEST.txt
STAGE5_GS_OPTIONS = GH.GS_OPTIONS


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def step(label: str, cmd: list, cwd: str = BOOT, env: dict = None, fatal: bool = True) -> str:
    """Run cmd with its output in OUT.partial/logs/<label>.out; a failure ends the
    run, or with fatal False is returned: '' on success, else the reason
    (the log's last line, after the last traceback frame when there is one)."""
    log = os.path.join(WORK, 'logs', label + '.out')
    with open(log, 'w') as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=cwd, env=env)
    text = open(log).read().strip().split('\n')
    tail = text[-3:]
    print(f'{label}: exit {r.returncode}  ' + ' | '.join(t[:160] for t in tail), flush=True)
    if not r.returncode:
        return ''
    if fatal:
        raise SystemExit(f'{label} failed, see {log}')
    frames = [t.strip() for t in text if t.strip().startswith('File "')]
    where = frames[-1].replace(ROOT + os.sep, '') if frames else ''
    print(f'{label}: REFUSED, see {log}', flush=True)
    return (where + ': ' if where else '') + text[-1].strip()


def stage5_rows() -> list:
    """--stage5-rows as [(row, engine, slug)]; the slug is the row without
    its pitch prefix and its grid, plus q: c2-cmy-r0850@52x36 at 0.7 ->
    cmy-r0850-q07."""
    q = f'{float(STAGE5_Q):g}'.replace('.', '')
    rows = []
    for item in A.stage5_rows.split(','):
        row, engine = item.rsplit(':', 1)
        body = row.split('@', 1)[0]
        assert body.startswith('c') and '-' in body, row
        rows.append((row, engine, f"{body.split('-', 1)[1]}-q{q}"))
    assert len({s for _, _, s in rows}) == len(rows), rows
    return rows


def stage5() -> tuple:
    """The stage-5 step: holo generate and sheets_e.py for every row ->
    (the MANIFEST.txt lines, the files for SHA256SUMS)."""
    if STAGE5 is None:
        return ['', 'stage 5: not built (rebuild_v2.py ran without --stage5 PAYLOAD).'], []
    d5 = os.path.join(WORK, 'stage5')
    os.makedirs(d5, exist_ok=True)
    psha, pbytes = sha(STAGE5), os.path.getsize(STAGE5)
    env = ENV.child_env()                              # PYTHONPATH src:., the steps below run with cwd ROOT
    lines = ['', 'stage 5 (since 2026-11-08; holo generate, then bootstrap/stage5/sheets_e.py, into stage5/<slug>/):',
             f'  payload {os.path.relpath(STAGE5, ROOT)}, sha256 {psha}, {pbytes:,} B; paper {STAGE5_PAPER}, '
             f'source fraction {STAGE5_Q}',
             f'  its round trip passed: {os.path.relpath(STAGE5_RT[0], ROOT)} (stage5/roundtrip_e.py; the payload '
             f'matched by {STAGE5_RT[1]})',
             '  each row is its own print job, for its own engine: print.pdf (or print-duplex.ps, one raw job) of '
             'one row is one print.',
             f'  print.pdf by ghostscript pdfwrite with GS_OPTIONS=\'{STAGE5_GS_OPTIONS}\': no date, no file ID, '
             'no XMP, the same file on every run.']
    files = []
    for row, engine, slug in stage5_rows():
        vol, sheets = os.path.join(d5, slug + '-vol'), os.path.join(d5, slug)
        shutil.rmtree(vol, ignore_errors=True)            # holo generate refuses an existing --out
        why = step(f'stage5-generate-{slug}', [PY, '-m', 'holo.cli', 'generate', '--format', row, '--paper',
                                               STAGE5_PAPER, '--printer', engine, '--source-fraction', STAGE5_Q,
                                               '--out', vol, STAGE5], cwd=ROOT, env=env, fatal=False)
        if why:                                           # a refusal stops this row only
            REFUSED.append((row, why))
            lines.append(f'  {row}, engine {engine}: REFUSED by holo generate ({why}); no print job')
            continue
        man = json.load(open(os.path.join(vol, 'manifest.json')))
        assert man['printer_id'] == engine and man['paper'] == STAGE5_PAPER, (row, man['printer_id'], man['paper'])
        assert man['volume']['q_dial'] == float(STAGE5_Q) and man['payload']['sha256'] == psha, row
        why = step(f'stage5-sheets-{slug}', [PY, os.path.join(BOOT, 'stage5', 'sheets_e.py'), vol, '--out', sheets,
                                             '--date', DATE] + (['--commit', COMMIT] if COMMIT else []),
                   cwd=ROOT, env=env, fatal=False)
        if why:
            shutil.rmtree(sheets, ignore_errors=True)     # no half job beside the others
            REFUSED.append((row, why))
            lines.append(f"  {row} ({man['format_id']}), engine {engine}, {man['volume']['n_pages']} pages generated "
                         f'in stage5/{slug}-vol/: REFUSED by bootstrap/stage5/sheets_e.py ({why}); no print job')
            continue
        r = json.load(open(os.path.join(sheets, 'sheets.json')))
        g = r['gs_check']
        assert r['pages'] == r['pdf_pages'] == man['volume']['n_pages'] == g['pdf_pages_pixel_exact_against_headed_ps'], r
        pdf, dup = os.path.join(sheets, 'print.pdf'), os.path.join(sheets, 'print-duplex.ps')
        ps = [os.path.join(sheets, 'ps', p['ps']) for p in man['pages']]
        assert sorted(os.listdir(os.path.join(sheets, 'ps'))) == [os.path.basename(p) for p in ps], slug
        lines += [f"  {row} ({r['format_id']}), engine {engine}, {r['pages']} pages, in stage5/{slug}/:",
                  f'    print.pdf sha256 {sha(pdf)}, {os.path.getsize(pdf):,} B',
                  f'    print-duplex.ps sha256 {sha(dup)}, {os.path.getsize(dup):,} B (one job, /Duplex true; '
                  'untested on the printer)',
                  f"    ps/{os.path.basename(ps[0])} .. {os.path.basename(ps[-1])}, one job a page (their sha256 in "
                  'SHA256SUMS)',
                  f"    header {r['header']!r}",
                  f"    payload sha256 {r['payload_sha256']}, {r['payload_bytes']:,} B; ghostscript at {g['dpi']} dpi: "
                  f"print.pdf's pages pixel-exact against the headed PostScript, {g['pdf_pages_pixel_exact_against_headed_ps']} "
                  f"of {g['of']}"]
        files += [pdf, dup] + ps
        STAGE5_JOBS.append((row, engine, slug, r))
        if A.simulate:                                    # since 2026-11-09 (card 9): on demand only
            why = step(f'stage5-simulate-{slug}', [PY, os.path.join(BOOT, 'stage5', 'simulate.py'), sheets,
                                                   '--workers', A.simulate_workers, '--payload', STAGE5,
                                                   '--job-label', os.path.join(OUT, os.path.relpath(sheets, WORK))],
                       cwd=ROOT, env=env, fatal=False)
            if why:
                REFUSED.append((row, 'simulated round trip not VERIFIED: ' + why))
                lines.append(f'    REFUSED by bootstrap/stage5/simulate.py ({why}); the job is kept, not to be printed')
        SIMULATED[slug] = SIM.lookup(sheets, sha)
        lines.append('    ' + SIM.summary(*SIMULATED[slug]))
    return lines, files


def consumed(s1: str) -> list:
    """[(name, record)]: the records of everything this run consumed, each
    with its prov record beside it or not (prov.fold): the two chain builds
    and their pages and the QR codes (made by this run), c.py's make_c.json,
    stage 4's stage4.json and the volume's and the payload's records, and
    with --stage5 the payload's round trip, finish, pack and tag export
    records and each row's sheets.json."""
    items = []
    for case in paths.CASES:
        items += [(f'stage1-{case}-build', os.path.join(s1, case, 'build.json')),
                  (f'stage1-{case}-pages', os.path.join(s1, case, 'pages.json'))]
    items += [('stage1-qr', os.path.join(WORK, 'qr', 'qr.json')),    # made by this run since 2026-11-08 night
              ('stage3-make_c', os.path.join(paths.STAGE3, 'make_c.json')),
              ('stage4', STAGE4_JSON), ('stage4-pack', os.path.join(paths.STAGE4, 'pack.json')),
              ('stage4-sheets', os.path.join(os.path.dirname(VOL), 'sheets.json'))]
    if STAGE5 is not None:
        d = os.path.dirname(STAGE5)
        fj = os.path.join(d, 'finish.json')
        pack = None
        if os.path.exists(fj):
            pack = prov.resolve(json.load(open(fj)).get('packdir') or '')
        elif d.endswith('-final'):                       # finish_e.py's default DIR = PACKDIR + '-final'
            pack = d[:-len('-final')]
        items += [('stage5-rt', STAGE5_RT[0]), ('stage5-finish', fj)]
        if pack:
            items.append(('stage5-pack', os.path.join(pack, 'pack.json')))
        items.append(('stage5-tag', os.path.join(paths.STAGE5, 'tag.json')))
        refused = {r for r, _ in REFUSED}
        items += [(f'stage5-{slug}-sheets', os.path.join(WORK, 'stage5', slug, 'sheets.json'))
                  for row, _, slug in stage5_rows() if row not in refused]
    return items


def notes(name: str, record: str) -> str:
    """What the opening says of a record beyond its prov state: whether it
    is the record of what this run consumed."""
    if not os.path.isfile(record):
        return ''
    r = json.load(open(record))
    if name == 'stage3-make_c':
        got = (r.get('c_py') or {}).get('sha256')
        return ("the record of this c.py" if got == sha(os.path.join(BOOT, 'stage3', 'c.py'))
                else f'the record of another c.py (sha256 {(got or "")[:16]})')
    if name == 'stage4':
        vol = ((r.get('sheets') or {}).get('sheets') or {}).get('vol')
        return ('it names this volume' if vol and os.path.join(ROOT, vol) == VOL
                else f'it names the volume {vol}, not this one')
    return ''


def stage_labels(text: str) -> list:
    """[(stage, label)] in stage order, as the sheets' headers print them
    (MANIFEST.txt's header lines), each label once."""
    import re
    seen = []
    for m in re.finditer(r"((?:[A-Z]\.PY - )?STAGE (\d) [A-Z0-9x ().@=-]+?)(?= \||'|\s{2,})", text):
        if (int(m[2]), m[1]) not in seen:
            seen.append((int(m[2]), m[1]))
    return sorted(seen, key=lambda t: t[0])


def record_path(shown: str) -> str:
    """A record's path as MANIFEST.txt's opening writes it (since 2026-11-08
    evening): relative to OUT for a file this build wrote (inside
    OUT.partial, so inside OUT once landed), else relative to the repository
    root (prov.shown's spelling; a path outside the repository as a
    relative path from its root too): never absolute, so MANIFEST.txt does
    not depend on where OUT lies."""
    a = os.path.abspath(prov.resolve(shown))
    for d in (WORK, OUT):
        if d and (a == d or a.startswith(d + os.sep)):
            return os.path.relpath(a, d)
    return os.path.relpath(a, ROOT)


def opening(text: str, rows: list) -> list:
    """MANIFEST.txt's opening paragraph from the prov records folded into
    OUT/prov/ (rows, prov.fold's) and the run's own state (since 2026-11-08,
    card 12 of PIPELINE-REVIEW-2026-11-08.md, finding R4).  HEAD and the
    dirty count are main()'s GIT, taken once at the start, as default_out(),
    PRINT-SET.txt and the producers' prov records see them (since
    2026-11-08 evening; until then git was asked again here); the record
    paths by record_path()."""
    labels = stage_labels(text)
    stages = sorted({n for n, _ in labels})
    assert stages[:4] == [1, 2, 3, 4], ('the sheets\' headers name the stages', labels)
    g = GIT or {'head': None, 'dirty': None, 'dirty_paths': None}   # main()'s, taken once at the start
    up = next(r for r in rows if r['name'] == 'stage1-upper-build')
    env = (up['rec'] or {}).get('producer', {}).get('env') or prov.environment()
    lines = [f"bootstrap sheets of {DATE}: the bootstrap chain's stages {stages[0]} to {stages[-1]}"
             + ('' if STAGE5 is not None else ' (stage 5 not built: no --stage5)')
             + ', as the sheets\' headers name them: ' + '; '.join(f"stage {n} '{t}'" for n, t in labels) + '.',
             'Made by bootstrap/rebuild_v2.py (stage1/chain_v2.py make + pages, both cases; stage1/qr/make_qr.py '
             'into qr/; stage1/make_sheets_v2.py'      # the qr step named since 2026-11-09 (card 13's step)
             + ('; holo generate and stage5/sheets_e.py for each stage-5 row' if STAGE5 is not None else '')
             + f") at HEAD {(g['head'] or '?')[:8]}, the worktree "
             + ('clean' if g['dirty'] is False else f"dirty ({g['dirty_paths']} paths)" if g['dirty'] else 'of unknown state')
             + f"; python {env.get('python')}, ghostscript {env.get('gs')}, Pillow {env.get('pillow')}.",
             'The records of what it consumed, with their provenance records (bootstrap/prov.py, since 2026-11-08) '
             'copied into prov/ and listed in prov/index.json:']
    for r in rows:
        note = notes(r['name'], prov.resolve(r['record']))
        head = f"  {r['name']}: {record_path(r['record'])}"
        if r['state'] == 'absent':
            lines.append(head + ': absent')
            continue
        if r['state'] in ('none', 'invalid'):
            lines.append(head + (': no prov record beside it (records written before 2026-11-08 have none)'
                                 if r['state'] == 'none' else f": its prov record is not valid ({r['problems'][0]})")
                         + (f'; {note}' if note else ''))
            continue
        p = r['rec']
        rg = p['git']
        run = [c for c in p['checks'] if c['ok'] is not None]
        bad = [c['name'] for c in run if not c['ok']]
        ins = p['inputs']
        shown_ins = ', '.join(f"{os.path.basename(i['path'])} {(i.get('sha256') or i.get('tree_id') or i.get('commit') or '?')[:12]}"
                              for i in ins[:5]) + (f' and {len(ins) - 5} more' if len(ins) > 5 else '')
        lines.append(head + f" by {p['producer']['path']} at {(rg['head'] or '?')[:8]}"
                     + (' dirty' if rg['dirty'] else '') + f'; inputs {shown_ins}; checks {len(run) - len(bad)} of '
                     f'{len(run)} passed' + (f" (FAILED: {'; '.join(bad)})" if bad else '')
                     + (f"; hand edits {len(p['hand'])}" if p['hand'] else '')
                     + ('; STALE: the record changed after its prov record' if r['state'] == 'stale' else '')
                     + (f'; {note}' if note else '') + f"; {r['prov']}")
    return lines


def fold_prov(s1: str) -> None:
    """The prov records of everything consumed copied into OUT/prov/, and
    MANIFEST.txt's opening (every line before 'print-DATE.pdf is the file to
    print', which make_sheets_v2.py writes for a run alone) replaced by
    opening()'s; the rest of MANIFEST.txt as it was."""
    rows = prov.fold(consumed(s1), os.path.join(WORK, 'prov'))
    mp = os.path.join(WORK, 'MANIFEST.txt')
    text = open(mp).read()
    old = text.split('\n')
    at = [i for i, line in enumerate(old) if line.startswith(f'print-{DATE}.pdf is the file to print')]
    assert len(at) == 1 and at[0] >= 1, ('MANIFEST.txt has no one "is the file to print" line', at)
    with open(mp, 'w') as f:
        f.write('\n'.join(opening(text, rows) + old[at[0]:]))


def relocated(text: str) -> str:
    """text with OUT.partial's name replaced by OUT's, in every spelling of
    the path (absolute, from the repository root, from bootstrap/): the
    name, then no further name character (prov.renamed)."""
    return prov.renamed(text, os.path.basename(WORK), os.path.basename(OUT))


def once():
    shutil.rmtree(WORK, ignore_errors=True)            # since card 11 each run starts from an empty OUT.partial
    s1 = os.path.join(WORK, 'stage1')
    os.makedirs(os.path.join(WORK, 'logs'))
    with open(os.path.join(WORK, 'logs', 'prechecks.txt'), 'w') as f:   # since 2026-11-09: main()'s pre-checks
        f.write('\n'.join(PRECHECKS) + '\n')
    STAGE5_JOBS.clear()
    SIMULATED.clear()
    print('texts: ' + '; '.join(f'{t} {sha(os.path.join(BOOT, t))[:16]}' for t in TEXTS), flush=True)
    for case in ('lower', 'upper'):
        step(f'make-{case}', [PY, os.path.join(BOOT, 'stage1', 'chain_v2.py'), 'make', case, '--tree', BOOT,
                              '--out', s1])
        step(f'pages-{case}', [PY, os.path.join(BOOT, 'stage1', 'chain_v2.py'), 'pages', case, '--tree', BOOT,
                               '--out', s1])
    qr = os.path.join(WORK, 'qr')       # since 2026-11-08 night (card 13): the codes of this run's a.py and data.txt
    step('qr', [PY, os.path.join(BOOT, 'stage1', 'qr', 'make_qr.py'), '--s1', s1, '--out', qr])
    step('sheets', [PY, os.path.join(BOOT, 'stage1', 'make_sheets_v2.py'), '--s1', s1, '--vol', VOL, '--out', WORK,
                    '--date', DATE, '--qr', qr] + (['--commit', COMMIT] if COMMIT else [])
         + (['--approve-words'] if A.approve_words else []))
    with open(os.path.join(WORK, 'logs', 'sheets.out')) as f:
        pin = re.findall(r"^WORDS_PIN = \('[0-9a-f]{64}', '\d{4}-\d{2}-\d{2}'\)$", f.read(), re.M)
    PIN_LINE[:] = pin[-1:]               # since 2026-11-08 evening: the line --approve-words asks to put in by hand
    lines5, files5 = stage5()
    with open(os.path.join(WORK, 'MANIFEST.txt'), 'a') as f:
        f.write('\n'.join(lines5) + '\n')
    # since 2026-11-08 evening: the records the steps wrote in OUT.partial (stage1's build.json, pages.json, the
    # stage-5 sheets.json and their prov records) made to name OUT, their prov records re-hashed (prov.relocate),
    # before they are folded; then once more for MANIFEST.txt and prov/index.json, written by fold_prov
    prov.relocate(WORK, WORK, OUT)
    fold_prov(s1)                        # since 2026-11-08 (card 12): OUT/prov/ and MANIFEST.txt's opening
    prov.relocate(WORK, WORK, OUT)       # since card 11 for these two: the paths where they land
    # since 2026-11-08 the files by name (an OUT from before kept its viewing PDFs and previews, outside the sums)
    files = [os.path.join(WORK, f) for f in sorted(os.listdir(WORK))
             if f in (f'print-{DATE}.pdf', f'print-{DATE}-vector.pdf', f'chain-{DATE}.pdf', 'MANIFEST.txt')
             or (f.startswith('preview-print-') and f.endswith('.png'))]
    files += [os.path.join(WORK, 'stage4-ps', f) for f in sorted(os.listdir(os.path.join(WORK, 'stage4-ps')))]
    files += [os.path.join(qr, f) for f in ('qr-a.pbm', 'qr-d.pbm')]   # since 2026-11-08 night (card 13)
    for case in ('lower', 'upper'):     # leaves.pdf not in the set since 2026-11-09 (card 25): not written here
        d = os.path.join(s1, case)
        files += [os.path.join(d, f) for f in ('a.py', 'data.txt', 'codes.txt', 'b.py', 'readable.py', 'sizes.txt',
                                               'leaf3.txt', 'leaf4.txt') if os.path.exists(os.path.join(d, f))]
        files += sorted(os.path.join(d, 'r2', f) for f in os.listdir(os.path.join(d, 'r2'))
                        if f == 'payload.bin' or f.endswith(('.pbm', '.grid.txt')))
    files += files5
    sums = ''.join(f'{sha(p)}  {os.path.relpath(p, WORK)}\n' for p in files)
    open(os.path.join(WORK, 'SHA256SUMS'), 'w').write(sums)
    return open(os.path.join(WORK, 'MANIFEST.txt')).read(), sums


def compare(prev, new, what):
    if prev == new:
        print(f'{what}: byte-identical to the previous run')
        return True
    print(f'{what} DIFFERS from the previous run:')
    sys.stdout.writelines(difflib.unified_diff(prev.splitlines(True), new.splitlines(True), 'previous', 'this run'))
    return False


def default_out(date: str, git: dict) -> str:
    """--out's default (since 2026-11-08, card 11): build/print/DATE-HEAD8,
    with -dirty when the worktree is dirty or git cannot say."""
    head = (git.get('head') or 'nohead')[:8]
    return os.path.join(paths.PRINT, f'{date}-{head}' + ('' if git.get('dirty') is False else '-dirty'))


PRINT_PDF = re.compile(r'(?:print-\d{4}-\d{2}-\d{2}(?:-vector)?|chain-\d{4}-\d{2}-\d{2})\.pdf')
MUST_EQUAL = (('print', 'the three print PDFs'), ('stage4-ps', 'the stage-4 ps pages'), ('stage5', 'the stage-5 files'))


def must_equal(path: str) -> str:
    """The class of a SHA256SUMS path that --against asserts equal ('print',
    'stage4-ps', 'stage5'), or '' for one it only lists."""
    if PRINT_PDF.fullmatch(path):
        return 'print'
    if path.startswith('stage4-ps/'):
        return 'stage4-ps'
    if path.startswith('stage5/'):
        return 'stage5'
    return ''


def sums_map(text: str) -> dict:
    """SHA256SUMS's text -> {path: sha256}."""
    out = {}
    for line in text.splitlines():
        if line.strip():
            h, p = line.split('  ', 1)
            out[p] = h
    return out


def against(name: str, earlier: tuple, new: tuple, asserted: bool = True) -> tuple:
    """This build (MANIFEST.txt, SHA256SUMS texts) against an earlier one's
    (--against NAME) -> (ok, the report's lines).  ok: every file of
    MUST_EQUAL's classes is in both and equal by sha256 (the stage-5 class
    skipped, and said so, when one side has none); the other files of
    SHA256SUMS and MANIFEST.txt's lines are listed where they differ.
    asserted False (since 2026-11-08 evening, an OUT already there without
    --against): the same report, its last line saying that nothing is
    asserted."""
    a, b = sums_map(earlier[1]), sums_map(new[1])
    lines = [f'--against {name}: this build\'s SHA256SUMS ({len(b)} files) and MANIFEST.txt against its '
             f'({len(a)} files)']
    ok = True
    for cls, what in MUST_EQUAL:
        pa, pb = {p for p in a if must_equal(p) == cls}, {p for p in b if must_equal(p) == cls}
        if cls == 'stage5' and not (pa and pb):
            lines.append(f'  {what}: not compared, ' + (f'this build has none (the earlier one {len(pa)})' if not pb
                                                         else f'the earlier build has none (this one {len(pb)})'))
            continue
        same = sorted(p for p in pa & pb if a[p] == b[p])
        bad = sorted(p for p in pa & pb if a[p] != b[p])
        only_b, only_a = sorted(pb - pa), sorted(pa - pb)
        good = not (bad or only_a or only_b) and bool(pb)
        ok &= good
        lines.append(f"  {what}: {'EQUAL' if good else 'NOT EQUAL'}, {len(same)} of {len(pa | pb)} files the same")
        if cls == 'print':
            lines += [f'    equal  {b[p][:16]}  {p}' for p in same]
        lines += [f'    DIFFERS  {p} (earlier {a[p][:16]}, this {b[p][:16]})' for p in bad]
        lines += [f'    ONLY IN THIS BUILD  {p}' for p in only_b] + [f'    ONLY IN THE EARLIER  {p}' for p in only_a]
    rest_a, rest_b = {p for p in a if not must_equal(p)}, {p for p in b if not must_equal(p)}
    differ = sorted(p for p in rest_a & rest_b if a[p] != b[p])
    lines.append(f'  the other files of SHA256SUMS (listed, not asserted): {len(rest_a & rest_b) - len(differ)} the same'
                 + (f"; differ: {', '.join(differ)}" if differ else '')
                 + (f"; only in this build: {', '.join(sorted(rest_b - rest_a))}" if rest_b - rest_a else '')
                 + (f"; only in the earlier: {', '.join(sorted(rest_a - rest_b))}" if rest_a - rest_b else ''))
    if earlier[0] == new[0]:
        lines.append('  MANIFEST.txt: byte-identical')
    else:
        diff = list(difflib.unified_diff(earlier[0].splitlines(), new[0].splitlines(), f'{name}/MANIFEST.txt',
                                         'this build\'s MANIFEST.txt', lineterm=''))
        minus = sum(1 for t in diff[2:] if t.startswith('-'))
        plus = sum(1 for t in diff[2:] if t.startswith('+'))
        lines.append(f'  MANIFEST.txt (listed, not asserted): {minus} lines of the earlier one replaced or removed, '
                     f'{plus} lines of this one new or changed:')
        lines += ['    ' + t for t in diff]
    if asserted:
        lines.append(f"--against {name}: {'PASS' if ok else 'FAIL'}")
    else:
        lines.append(f"--against {name}: listed, not asserted (the files that --against asserts are "
                     f"{'equal' if ok else 'not all equal'})")
    return ok, lines


def print_set() -> list:
    """OUT/PRINT-SET.txt's lines (since 2026-11-08, card 11): what is to be
    printed, in order, with sha256 and pages."""
    g = GIT or {}
    state = ('clean' if g.get('dirty') is False else f"dirty ({g['dirty_paths']} paths)" if g.get('dirty')
             else 'of unknown state')

    def pdf(name: str) -> tuple:
        p = os.path.join(WORK, name)
        return sha(p), GH.page_count(p), os.path.getsize(p)

    bm, vec, rc = pdf(f'print-{DATE}.pdf'), pdf(f'print-{DATE}-vector.pdf'), pdf(f'chain-{DATE}.pdf')
    lines = [f"PRINT-SET.txt of {prov.shown(OUT)}: what is to be printed, in order (bootstrap/rebuild_v2.py, "
             'since 2026-11-08).',
             f"Built at HEAD {(g.get('head') or '?')[:8]}, the worktree {state}, --date {DATE}. Paths are relative to "
             'this folder; MANIFEST.txt says what each file is, SHA256SUMS lists every file the print is made of.',
             '',
             f'1. print-{DATE}.pdf, the bitmap print, the file of record (stages 1 to 4)',
             f'   sha256 {bm[0]}, {bm[1]} pages, {bm[2]:,} B',
             f'2. print-{DATE}-vector.pdf, the vector print: the same pages as vector text and image masks',
             f'   sha256 {vec[0]}, {vec[1]} pages, {vec[2]:,} B']
    if STAGE5 is None:
        lines.append('3. stage 5: not built (no --stage5 PAYLOAD), no job')
    else:
        lines.append('3. stage 5, each row its own print job on its own engine, by the route the owner printed the '
                     'stage-5 candidate on 2026-11-07 with (docs/EXPERIMENT-LOG.md, experiments/047\'s appendix): '
                     'page 1 of print.pdf from a viewer at 100 %, then the whole of print-duplex.ps as one raw job '
                     '(lpr -o raw); print-duplex.ps holds every page, so its page 1 is a second copy of the '
                     "viewer's page, not scanned on 2026-11-07: the sheets used were print.pdf's page 1 and "
                     "print-duplex.ps's pages 2 to N")
        for i, (row, engine, slug, r) in enumerate(STAGE5_JOBS, 1):
            d = os.path.join(WORK, 'stage5', slug)
            lines += [f"   3.{i} {row} ({r['format_id']}), engine {engine}, payload sha256 {r['payload_sha256']}",
                      f"       stage5/{slug}/print.pdf, page 1 of {r['pdf_pages']}: sha256 "
                      f"{sha(os.path.join(d, 'print.pdf'))}",
                      f"       stage5/{slug}/print-duplex.ps, raw, all {r['pages']} pages (one job, /Duplex true; "
                      f"its page 1 the duplicate, not scanned): sha256 {sha(os.path.join(d, 'print-duplex.ps'))}",
                      '       ' + SIM.summary(*SIMULATED[slug])]       # since 2026-11-09 (card 9)
    lines += ['', 'Never printed:',
              f"   chain-{DATE}.pdf, the reading copy (the print's pages at 300 dpi grey): never printed",
              f'   sha256 {rc[0]}, {rc[1]} pages, {rc[2]:,} B']
    return lines


def land() -> None:
    """OUT.partial renamed to OUT (since 2026-11-08, card 11): an OUT
    already there is renamed first to OUT.replaced-N, the first free N
    (removed by no one here); build/print/current moved to OUT when OUT
    lies in build/print/."""
    if os.path.lexists(OUT):
        n = 1
        while os.path.lexists(f'{OUT}.replaced-{n}'):
            n += 1
        os.rename(OUT, f'{OUT}.replaced-{n}')
        print(f'the earlier {prov.shown(OUT)} renamed to {os.path.basename(OUT)}.replaced-{n}', flush=True)
    os.rename(WORK, OUT)
    print(f'landed: {prov.shown(OUT)}', flush=True)
    if os.path.dirname(OUT) == paths.PRINT:
        tmp = paths.PRINT_CURRENT + '.tmp'
        if os.path.lexists(tmp):
            os.remove(tmp)
        os.symlink(os.path.basename(OUT), tmp)
        os.replace(tmp, paths.PRINT_CURRENT)
        print(f'{prov.shown(paths.PRINT_CURRENT)} -> {os.path.basename(OUT)}', flush=True)


def stage5_roundtrip() -> tuple:
    """--stage5's round trip record, checked by stage5/roundtrip_e.verdict
    -> (the rt.json, how the payload was matched, the problems: [] when it
    passes); the run is refused when it does not pass (2026-11-08,
    PIPELINE-REVIEW-2026-11-08.md finding S4: any --stage5 file was accepted
    before), since 2026-11-09 by prechecks(), before any step."""
    import importlib.util
    d = os.path.dirname(STAGE5)
    rt = os.path.abspath(A.stage5_rt) if A.stage5_rt else os.path.join(os.path.dirname(d), 'rt-' + os.path.basename(d),
                                                                        'rt.json')
    if not os.path.isfile(STAGE5):
        return rt, None, [f'--stage5 {os.path.relpath(STAGE5, ROOT)} is missing (stage5/finish_e.py writes it)']
    spec = importlib.util.spec_from_file_location('roundtrip_e', os.path.join(BOOT, 'stage5', 'roundtrip_e.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ok, how, bad = mod.verdict(rt, STAGE5)
    if not ok:
        return rt, how, [f'--stage5 {os.path.relpath(STAGE5, ROOT)} has no passing round trip: ' + '; '.join(bad)
                         + ' (run stage5/roundtrip_e.py PAYLOAD RUNDIR, or name its rt.json with --stage5-rt)']
    return rt, how, []


def check_volume(vol: str) -> tuple:
    """The stage-4 volume as an input (since 2026-11-09, a pre-check): the
    folder, manifest.json, each page's PostScript (its sha256 the
    manifest's), GT and .k.npy, and the sheets.json beside the folder
    naming the manifest's payload in its volume and sheets records.
    -> (log lines, problems)."""
    shown = prov.shown(vol)
    make = 'stage4/sheets_d.py makes it (stage4/e2e_d.py sheets, or all)'
    man_p = os.path.join(vol, 'manifest.json')
    if not os.path.isdir(vol):
        return [], [f'the stage-4 volume {shown} is missing; {make}']
    if not os.path.isfile(man_p):
        return [], [f'the stage-4 volume {shown} has no manifest.json; {make}']
    try:
        man = json.load(open(man_p))
        pages = man['pages']
        want = man['payload']['sha256']
    except (ValueError, KeyError, TypeError) as x:
        return [], [f'{prov.shown(man_p)} is not a volume manifest ({x!r})']
    bad = []
    if (man.get('volume') or {}).get('n_pages') != len(pages):
        bad.append(f"{prov.shown(man_p)}: n_pages {(man.get('volume') or {}).get('n_pages')}, {len(pages)} pages listed")
    for pg in pages:
        k = pg.get('page')
        ps, gt = os.path.join(vol, pg.get('ps', '?')), os.path.join(vol, pg.get('gt', '?'))
        npy = os.path.join(vol, f'page{k:03d}.k.npy') if isinstance(k, int) else '?'
        gone = [os.path.basename(p) for p in (ps, gt, npy) if not os.path.isfile(p)]
        if gone:
            bad.append(f"the stage-4 volume {shown}: page {k}: {', '.join(gone)} missing")
        elif sha(ps) != pg.get('ps_sha256'):
            bad.append(f"the stage-4 volume {shown}: {pg['ps']} is not the page the manifest names")
    sj_p = os.path.join(os.path.dirname(vol), 'sheets.json')
    sj = None
    if os.path.isfile(sj_p):
        try:
            sj = json.load(open(sj_p))
        except ValueError:
            pass
    if sj is None:
        bad.append(f'no sheets.json beside the stage-4 volume ({prov.shown(sj_p)}); {make}')
    else:
        got = ((sj.get('volume') or {}).get('payload_sha256'), (sj.get('sheets') or {}).get('payload_sha256'))
        if got != (want, want):
            bad.append(f"{prov.shown(sj_p)} names payload {(got[0] or 'none')[:16]} / {(got[1] or 'none')[:16]}, "
                       f'the volume carries {want[:16]}')
    lines = [f"the stage-4 volume {shown}: {man.get('format_id')}, {len(pages)} pages, payload {want[:16]}"
             + ('' if bad else '; the pages are the manifest\'s and sheets.json names the payload: OK')]
    return lines, bad


def font_shas(path: str = MAKE_SHEETS) -> dict:
    """stage1/make_sheets_v2.py's FONT_SHA256 ({path: sha256}, the faces of the
    print of record), read by the ast (its import loads numpy, Pillow and the
    sheets' modules)."""
    tree = ast.parse(open(path).read(), path)
    for n in tree.body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == 'FONT_SHA256'):
            return ast.literal_eval(n.value)
    raise ValueError(f'{path}: no FONT_SHA256')


def check_fonts(want: dict) -> tuple:
    """The faces against FONT_SHA256 (since 2026-11-09 a refusal before any
    step: with another face the print PDFs differ from the print of record;
    make_sheets_v2.py's WARNING came at the end before). -> (lines, problems)."""
    lines, bad = [], []
    for path, h in sorted(want.items()):
        got = sha(path) if os.path.isfile(path) else None
        if got == h:
            lines.append(f'font {path}: sha256 {h[:16]}, the print of record\'s: OK')
        else:
            bad.append(f'font {path}: ' + (f'sha256 {got[:16]}' if got else 'missing')
                       + f', the print of record\'s is {h[:16]} (stage1/make_sheets_v2.py FONT_SHA256): '
                       'the print PDFs would differ')
    return lines, bad


def status_lines(vol: str) -> tuple:
    """bootstrap/status.py's lines on the inputs (since 2026-11-09, a
    pre-check): its c.py line always; its stage-4 lines when VOL is this
    tree's build/stage4 volume, the one stage4.json names (else they are
    about another volume and are not applied, and the lines say so; a VOL
    inside build/stage4 that stage4.json does not name is refused).  A
    stale or absent line is a problem. -> (lines, problems)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('status_rebuild', STATUS)
    st = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(st)
    real, s4 = os.path.realpath(vol), os.path.realpath(paths.STAGE4)
    in_tree = real == s4 or real.startswith(s4 + os.sep)
    lines, bad = [], []
    if in_tree and real != os.path.realpath(stage4_vol()):
        bad.append(f'--vol {prov.shown(vol)} lies in {prov.shown(paths.STAGE4)} but is not the volume '
                   f'{prov.shown(STAGE4_JSON)} names ({prov.shown(stage4_vol())})')
    s = st.Status(argparse.Namespace(tree=BOOT, chain=paths.CHAIN, print_set=None,
                                     stage5=STAGE5 or paths.STAGE5_PAYLOAD, stage5_rt=A.stage5_rt))
    s.c_py()
    if in_tree:
        s.stage4()
    else:
        lines.append(f'status.py: its stage-4 lines are about {prov.shown(paths.STAGE4)}; --vol {prov.shown(vol)} '
                     'lies outside it, so they are not applied (the volume checked by check_volume alone)')
    s.propagate()
    for line in s.lines.values():
        lines.append('status.py: ' + line.text())
        if line.state in ('stale', 'absent'):
            bad.append(f'status.py: {line.name} is {line.state} ({line.text().split(": ", 1)[-1]})')
    return lines, bad


def prechecks() -> list:
    """Every input before the first step (since 2026-11-09; the docstring's
    THE PRE-CHECKS) -> the log lines; the run refused (exit 1) listing every
    problem when there is one.  Sets STAGE5_RT."""
    global STAGE5_RT
    lines, bad = [], []
    got = check_volume(VOL)
    lines += got[0]
    bad += got[1]
    if STAGE5 is not None:
        rt, how, b = stage5_roundtrip()
        bad += b
        if not b:
            STAGE5_RT = (rt, how)
            lines.append(f'stage 5: the round trip of {os.path.relpath(STAGE5, ROOT)} passed, '
                         f'{os.path.relpath(rt, ROOT)} ({how})')
    else:
        lines.append('stage 5: not built (no --stage5), no round trip to check')
    got = check_fonts(font_shas())
    lines += got[0]
    bad += got[1]
    lines.append('the release clone (~/src/paper-store-rel): no step of this run reads it (the stage-4 volume and '
                 'the stage-5 payload made from it are inputs here); not checked'
                 + (f'; the headers name commit {COMMIT[:8]}' if COMMIT else ''))
    got = status_lines(VOL)
    lines += got[0]
    bad += got[1]
    lines = ['pre-checks (rebuild_v2.py, before any step):'] + ['  ' + t for t in lines]
    lines.append('  ' + ('REFUSED: ' + str(len(bad)) + ' problem' + ('s' if len(bad) != 1 else '') if bad else 'all OK'))
    lines += ['  - ' + b for b in bad]
    print('\n'.join(lines), flush=True)
    if bad:
        sys.exit('rebuild_v2.py: refused before any step, nothing built:\n' + '\n'.join('  - ' + b for b in bad))
    return lines


def main():
    global OUT, WORK, GIT, COMMIT
    if DATE is None:
        sys.exit('rebuild_v2.py: --date YYYY-MM-DD is required (the date in the sheets\' identity lines and in the '
                 'names of print-DATE.pdf, print-DATE-vector.pdf and chain-DATE.pdf; until 2026-11-08 it defaulted to '
                 '2026-10-23, the v2 print\'s date)')
    if COMMIT is None:
        COMMIT = release.COMMIT              # since 2026-12-02: from git; ReleaseError stops the run before any step
    if A.simulate and STAGE5 is None:
        sys.exit('rebuild_v2.py: --simulate runs the stage-5 simulated round trips and needs --stage5 PAYLOAD')
    PRECHECKS[:] = prechecks()                       # since 2026-11-09: every input before the first step
    GIT = prov.git_state()
    OUT = os.path.abspath(A.out) if A.out else default_out(DATE, GIT)
    WORK = OUT + '.partial'
    if os.path.lexists(paths.PRINT_CURRENT) and not os.path.islink(paths.PRINT_CURRENT):
        sys.exit(f'rebuild_v2.py: {prov.shown(paths.PRINT_CURRENT)} is not a symlink; nothing built')
    earlier = None                                   # --against DIR: (its MANIFEST.txt, its SHA256SUMS), read first
    if A.against:
        d = os.path.abspath(A.against)
        missing = [f for f in ('MANIFEST.txt', 'SHA256SUMS') if not os.path.isfile(os.path.join(d, f))]
        if missing or d == WORK:
            sys.exit(f"rebuild_v2.py: --against {A.against}: " + (f"no {' and no '.join(missing)} there"
                                                                  if missing else 'that is OUT.partial'))
        earlier = (open(os.path.join(d, 'MANIFEST.txt')).read(), open(os.path.join(d, 'SHA256SUMS')).read())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    print(f'OUT {prov.shown(OUT)}, built in {os.path.basename(WORK)}', flush=True)
    mp, sp = os.path.join(OUT, 'MANIFEST.txt'), os.path.join(OUT, 'SHA256SUMS')
    there = None                    # OUT's own earlier content, without --against: listed, not asserted (2026-11-08)
    if earlier is None and os.path.exists(mp):
        there = (open(mp).read(), open(sp).read() if os.path.exists(sp) else '')
    runs = 2 if A.twice else 1
    ok = True
    landed = False
    try:
        prev = None                                  # --twice: the first run's (MANIFEST.txt, SHA256SUMS)
        for i in range(runs):
            new = once()
            if REFUSED and i + 1 < runs:             # since 2026-11-09: no second run for a refused row
                print(f'--twice: a stage-5 row was refused in run {i + 1}; run {i + 2} is not made', flush=True)
                break
            if prev is not None:
                ok &= compare(prev[0], new[0], 'MANIFEST.txt')
                ok &= compare(prev[1], new[1], 'SHA256SUMS')
            prev = new
        print(new[0])
        if not ok:
            sys.exit('rebuild_v2.py: the second run of --twice is not byte-identical to the first')
        if earlier is not None:
            good, lines = against(prov.shown(A.against), earlier, new)
            with open(os.path.join(WORK, 'logs', 'against.txt'), 'w') as f:
                f.write('\n'.join(lines) + '\n')
            print('\n'.join(lines), flush=True)
            if not good:
                sys.exit(f'rebuild_v2.py: the build is not equal to --against {A.against} (see above)')
        elif there is not None:                      # an implicit --against: listed, never asserted
            _, lines = against(prov.shown(OUT) + ' (the content already there, to be renamed to '
                               + os.path.basename(OUT) + '.replaced-N)', there, new, asserted=False)
            with open(os.path.join(WORK, 'logs', 'against.txt'), 'w') as f:
                f.write('\n'.join(lines) + '\n')
            print('\n'.join(lines), flush=True)
        if REFUSED:
            rows = sorted(set(REFUSED))
            print('stage 5 INCOMPLETE, rows refused: ' + '; '.join(f'{r}: {w}' for r, w in rows), file=sys.stderr)
            raise SystemExit(2)
        with open(os.path.join(WORK, 'PRINT-SET.txt'), 'w') as f:
            f.write('\n'.join(print_set()) + '\n')
        land()
        landed = True
    finally:
        if not landed:
            print(f'rebuild_v2.py: {prov.shown(OUT)} left as it was; the build stays in '
                  f'{prov.shown(WORK)}', file=sys.stderr)
        if PIN_LINE:                                 # --approve-words with changed words: the pin to set by hand
            print('rebuild_v2.py: --approve-words: the sheet words differ from bootstrap/stage1/print_sheets.py\'s '
                  'pin and were built as they are; nothing was re-pinned. Put this line into print_sheets.py by '
                  'hand, in place of its WORDS_PIN line:\n' + PIN_LINE[0], file=sys.stderr)


if __name__ == '__main__':
    main()
