# bootstrap/: the deep-time recovery chain, stages 0 to 5 (index, 2026-12-01)

docs/BOOTSTRAP-DESIGN.md asks what the front leaves of every printed bound volume
must hold so that a finder centuries from now, with Python-class computing
and nothing but the paper, can rebuild paper-store and open the dense,
anonymous archive pages. Its answer is a ladder bound into every volume
under one law: nothing crosses the channel before its own specification has
crossed. This directory is that ladder built: each stage is a program the
finder obtains from the paper using only what the stage before delivered,
and each program reads the next carrier, from text typed by hand, to phone
photos of coarse pages, to flatbed scans of the archive pages. This
index covers each stage's carrier, files, run lines and measured
numbers, the build tools and their hand steps, and the records, as they
stand after the round of 2026-12-01, whose last changes were made on
2026-12-02 (dated 2026-11-09 until then, 2026-11-08 before).

Everything here was built and measured in simulation on machine 1 between
2026-10-18 and 2026-10-23 (the compressor exploration's figures of ruling 32
in a cloud container), and on paper five times: 2026-10-20, stages 1-3
with a stand-in content (PAPER-2026-10-20.md); 2026-10-23, the v2 print,
stages 1-3 closed and archive page 03 not read, which led to c.py's repair
(FINDINGS.md §15); 2026-10-26, the candidate print of record v3
(print-2026-10-23.pdf 4989446c…, ruling 67): THE WHOLE CHAIN CLOSED, a.py,
b.py and c.py sha-equal to the chain, the volume from eight 600 dpi scans,
payload.bin 78d9a4b4…, 321 files unpacked (PAPER-2026-10-26.md); and on 2026-11-06/07 the loop
to the release repository: the stage-1 round's print typed and
photographed to d.py's 134 files, then stage 5's nine 1200 dpi scans to the
release repository at tag release-1-export, verified against GitHub
(experiments/047, the appendix of 2026-11-07). One print,
one typist who designed the chain. On 2026-11-08 the all-out run's
compact vector print was read back: stages 1 to 3 from 12 MP phone photos
(a.py typed, b.py and c.py equal to the records byte for byte), stage 4 by
c.py from a 600 dpi scan of the page printed at 100 % (d.py and d.ata
equal to build/stage4's), and the page printed at 90 %, which c.py did not
read, by holo3 from the restored stage-4 tree (docs/EXPERIMENT-LOG.md,
2026-11-08). Why c.py failed there is stage3/FIRST-TILE-2026-11-08.md:
Scan.first_tile alone, whose 23 bits must read exact on a lattice that
drifts; the candidate fixes are measured and priced, none landed. The
release of 2026-10-26 as unpacked does not run
(no LDPC tables, no requirements file, flat names: FINDINGS.md §16). Every
number below is MEASURED unless marked ESTIMATE and carries its pointer.
Nothing is promoted; v3's promotion to the print of record is the owner's
ruling. The rulings are indexed in RECORD.md (1 to 68 of RECORD-2026-10-20.md
through 2026-10-26), the findings for a ten-minute reader are in
FINDINGS.md, the typed stream is TYPED-STREAM.md v3 and the page format
R2-FORMAT.md v2 (2026-11-06; v1 printed until then), the physical runs one
line each in docs/EXPERIMENT-LOG.md, and every open thread in docs/TODO.md,
section Bootstrap. The chain's history by design space, with the decoder's
lineage and the Crinkler acknowledgement, is GENESIS.md (2026-11-06); the
stage-1 round's working document is STAGE1-REVAMP-2026-11-06.md.

The stages are named by the program each one yields (ruling 34,
RECORD-2026-10-20.md:908): stage 1 is the typed program a.py; stage 2 is the
data sheet typed at its prompt, which yields b.py; stage 3 is the R2
(bullseye) pages, read from phone photos by b.py, which yield c.py; stage 4
is the release, which c.py reads from the holo archive pages (the scanner
comes between stages 3 and 4). Stage 0 is the Plate.

| stage | the carrier | read by | what it yields |
|---|---|---|---|
| 0 | the Plate (deferred), printed text | the finder's eyes | the promise, CRC-32, the key, the conventions |
| 1 | the a.py listing | the finder, typing it into a file | a.py |
| 2 | the data sheet | a.py, at whose prompt it is typed | b.py |
| 3 | the R2 (bullseye) pages, phone photos | b.py | c.py |
| 4 | the holo archive pages, flatbed scans | c.py | d.py and d.ata (since 2026-11-03; d.py restores the release tree from d.ata) |
| 5 | colour holo pages of the release tag, flatbed scans (bootstrap/stage5/; begun as an experiment on 2026-11-06, merged into main at 21d71f79; a stage of the chain's build since 2026-11-08, rebuild_v2.py --stage5; printed 2026-11-07 at c2-cmy-r0850@52x36 on A4-6mm at q 0.7, 9 pages, scanned at 1200 dpi, holo3 VERIFIED and e.py restored the tag's tree; no row ruled; nothing printed until 2026-11-07) | holo3 from the stage-4 tree, then e.py | since 2026-12-01 release 2, paper-store-rel at tag release-2-export, as a shallow clone (2,879 files in the run of 2026-12-01); until then paper-store-rel at tag release-1-export, 1,861 files, the tag printed on 2026-11-07 |

The DIRECTORIES are named by program, not by stage: bootstrap/stage1/
builds a.py AND the data sheet of stage 2 (make_typed.py, e2e.py,
leaves.py); bootstrap/r2reader/ holds b.py, the program of stage 2 and the
reader of stage 3's pages; bootstrap/stage3/ holds c.py, the program of
stage 3 and the receiver of stage 4's pages; bootstrap/stage4/ builds the
payload of stage 4's pages, d.py and d.ata, and the pages themselves
(stage4/README.md).

The command line (since 2026-11-08, card 1 of PIPELINE-REVIEW-2026-11-08.md):
every builder reads its flags through bootstrap/cli.py (argparse), so an
unknown or abbreviated flag stops it with exit 2 and `--help` prints the
builder's docstring and flags, exits 0 and writes nothing. The flags, their
spellings and their defaults (the worker counts among them) are the ones the
run lines below give; until then a misspelt flag was ignored and `--help`
was no flag (make_c.py --help started the search).

The interpreter and ghostscript (since 2026-11-08, card 2 of
PIPELINE-REVIEW-2026-11-08.md): bootstrap/env.py gives PY (the venv's
env/bin/python, found from the tree upward, so a worktree finds the main
checkout's), BOOT, ROOT and the cwd rules; bootstrap/gs.py gives GS,
GS_OPTIONS, render() and pdfwrite(). rebuild_v2.py, stage1/make_sheets_v2.py,
stage1/print_vector.py, stage3/make_c.py, stage3/e2e_c.py, stage4/sheets_d.py
and stage5/sheets_e.py take them from there, with the values they spelled
before. pdfwrite() sets GS_OPTIONS itself, so stage5/sheets_e.py run alone is
reproducible; it keeps each caller's switches in their order, since pdfwrite
writes its command line into the PDF.

The release (since 2026-11-08, card 4 of PIPELINE-REVIEW-2026-11-08.md):
bootstrap/release.py reads the release from git when a tool first needs an
id (since 2026-12-02, commit e723c6ef; release.py's docstring is the rule's
text of record). The release is the newest annotated tag named
release-N-export that HEAD reaches (the tag's commit is HEAD or an ancestor
of it), in the checkout that holds bootstrap/, and when that checkout has
no such tag, in ~/src/<repo>, the clone named by the one field of
bootstrap/release.json, the repository's name paper-store-rel. The commit
is the one the tag names; the tag object, the commit's tree and the
tagger's day come with it, and the raw commit and tag objects that stage 5
puts into e.py come from git cat-file. The checks of 2026-11-08 are made on
what git gave. A lightweight tag does not count; a checkout that has
release-N-export tags of which HEAD reaches none stops the run, and so does
a tag whose objects do not agree with each other. The owner, 2026-12-02:
"will release-2-export be able to regenerate stage-1 - stage-5 in its main
if the commit id are read out at runtime? they don't need to optimize, they
can use what we worked out now." So a clone of the public repository at
its tag cuts stage 4 from its own commit and packs its own tag into stage
5; a clone of its main after a later commit still carries the tagged
release and says on stderr how many commits its HEAD is past it; and the
private repository, whose tags are release-N and never release-N-export,
reads the public clone and says so in one line on stderr. Importing a
module of bootstrap/ runs no git and needs no release; a tool that needs an
id and cannot resolve one stops with one message. From 2026-11-08 to 2026-12-02
release.json spelled the ids instead (the commit, the tag and its object
id, the tree id and the tag's date), and release.py checked them against
the raw objects kept in stage5/git/: release-1-export's (commit 9c906f86)
until 2026-12-01, and on 2026-12-01 those of the export the run of that
day was made on, written by hand (commit 0e167372); stage5/git/ keeps
release 1's pair.
stage4/make_d_ata.py, stage5/corpus.py,
stage5/finish_e.py, stage5/roundtrip_e.py and rebuild_v2.py take the release
from release.py instead of spelling it, and so do stage4/sheets_d.py,
stage5/export_tag.py, stage5/sheets_e.py, stage1/make_sheets_v2.py and
status.py (commit e723c6ef). rebuild_v2.py's --commit defaults to the
release's commit (the flag overrides it), its --vol to the volume
build/stage4/stage4.json names (else build/stage4/sheets/vol), and its
--date is required.

Tried on 2026-12-02 in a release checkout: an export of commit e723c6ef
(2,882 files, without bootstrap/test_release.py), made into a throwaway
git repository with one commit and an annotated tag
release-2-export. There release.resolve() named that repository itself, its
own HEAD and the tag release-2-export; `stage1/chain_v2.py build`, 22:43:51
to 22:44:36, gave upper's typed total 2,684, a.py 6372c4953e030372, b.py
950eaf9998243517 and the R2 payload 5,464 B, 211 blocks on 2 pages, the
values of Stages 1 to 3 below; `stage4/e2e_d.py all --fresh --date 2026-12-01 --workers 8`,
22:44:36 to 22:59:58, exited 0 with the tree of 142 files, d.ata 197,393 B
and the payload 201,321 B, sha256 cd3f4290c796, holo3 byte-exact on both
simulated variants, its pages' PDF another file than the run's of
2026-12-01, since their header names the throwaway commit; and
`stage5/export_tag.py` exported and checked the repository's own tag, 2,882
files (build/extreme/logs/refresh.log and the try-*.log files beside it).
Stage 5's pack, finish and round trip and the print set were not run there,
and the trial used the interpreter and typefaces of the machine the run of
2026-12-01 was made on.

The current figures of stages 4 and 5 and the hashes of the print files in
this index are those of the run of 2026-12-01; the release carries these
documents themselves, so its tree is not the tree of that run, and a
generation on release-2-export prints the release's own commit id in the
stage-4 and stage-5 headers and gives stage-5 sizes of its own. Stages 1 to
3 and stage 4's payload are the same bytes: stage 4's payload carries no
commit id, as the trial above showed, which cut it from its own commit and
gave the payload cd3f4290c796 of the run of 2026-12-01.
Stage 5's pages are generated on the rows of 2026-12-02 (Stage 5 below),
set the day after that run.

The chain build (since 2026-11-08, card 5 of PIPELINE-REVIEW-2026-11-08.md):
bootstrap/paths.py names the one chain build, build/sheets/stage1/<case>/,
and the derived folders, so no tool spells them itself.
`stage1/chain_v2.py build` writes it: make, then pages, for both cases.
make first removes the case folder's r2/ and pages.json, which an earlier
b.py made. make_typed.py's build.json carries the sha256 of every file it
writes beside it. pages.json carries the sha256 of the b.py and of the
bundle the pages were made from. Every tool that reads a chain build checks
it with paths.fresh first: the reader search, the tests, unit_c.py,
e2e_c.py, make_qr.py, orders_pool.py, chain_v2.py's own steps, make_c.py on
its build/stage3/stage1_chain/ and make_sheets_v2.py on rebuild's
OUT/stage1/. A build from before 2026-11-08 has no shas; for it the check
compares the counts its records carry and says so on stderr.

The provenance (since 2026-11-08, card 12 of PIPELINE-REVIEW-2026-11-08.md):
bootstrap/prov.py defines one record format, R.prov.json beside each build
record R.json. It holds the producer (its path, sha256 and argv, and the
python, ghostscript and Pillow versions), the inputs by sha256, HEAD and the
dirty flag, the checks and their results, hand[] (kind, by, before and
after sha256, verified_by) and decisions[] (the rule, or "judgement"). The
records' producers write it after their own record, which stays as it was:
make_typed.py (build.json), chain_v2.py pages (pages.json), make_qr.py
(qr.json), make_c.py (make_c.json), e2e_d.py (stage4.json), pack_d.py
(pack.json), sheets_d.py (sheets.json), export_tag.py (tag.json), pack_e.py
(pack.json), finish_e.py (finish.json), roundtrip_e.py (rt.json) and
sheets_e.py (sheets.json), and since 2026-11-09 stage5/simulate.py
(simulate.json, card 9). rebuild_v2.py copies the prov records of what it
consumed into OUT/prov/, lists each record's state in OUT/prov/index.json
(a record written before 2026-11-08 has none), and writes MANIFEST.txt's
opening paragraph from them.

The print set (since 2026-11-08, card 11 of PIPELINE-REVIEW-2026-11-08.md,
finding I4): rebuild_v2.py builds into OUT.partial and renames it to OUT
only when every step and check passed; an OUT already there is renamed to
OUT.replaced-N first. The default OUT is build/print/DATE-HEAD8/ (-dirty
appended for a dirty worktree), and build/print/current is moved to it on
success; --out DIR overrides (until 2026-11-08 the default was build/sheets/,
whose stage1/ is the chain build: `--out bootstrap/build/sheets` still
writes it there). OUT/PRINT-SET.txt lists what is to be printed, in order,
with sha256 and pages: the bitmap print, the vector print, each stage-5
row's job (page 1 of print.pdf from a viewer at 100 %, then print-duplex.ps
raw, all its pages, its page 1 a duplicate set aside, as printed on
2026-11-07), and the reading copy, never printed. `--against DIR` compares
the build with an earlier one: the three print PDFs, stage4-ps/ and stage5/
must be equal by SHA256SUMS; the other files and MANIFEST.txt are listed
where they differ. Without it, an OUT already there is compared the same
way and nothing is asserted (since 2026-11-08 evening); only --twice
asserts, its second run against its first. On landing, every record the
build wrote names OUT, not OUT.partial, and its prov record is re-hashed
(prov.relocate), so bootstrap/status.py reads a landed build fresh.

The status (since 2026-11-08 evening, card 23 of
PIPELINE-REVIEW-2026-11-08.md, finding S6): bootstrap/status.py prints one
line per artifact of the chain, fresh, stale, absent or none, and why: c.py
against make_c.json, make_c's chain build, the chain build (both cases), the
QR codes, stage 4's tree, d.py, payload and pages, stage 5's export, pack,
finish and round trip, and a print set (its stage1/, SHA256SUMS,
MANIFEST.txt's texts and payloads, prov/index.json, each stage-5 job). Its
docstring holds the cross-stage invalidation map, the one place it is
written (a change to the template's Dec voids stages 4 and 5; to a.py the
QR codes, the pages and the print; to c.py the R2 pages and the print; to
the stage-5 payload its round trip, the jobs and the print), and the code
applies those rules. It reads the records, their prov records and the files,
runs no builder and writes nothing; a record too old to say is named on its
line ("not checked: ... predates card N"). Exit 0 when nothing is stale or
absent, 1 otherwise. --print DIR names the print set (default
build/print/current when it exists), --tree DIR reads the texts from another bootstrap/
folder (a scratch copy with one text edited), --chain and --stage5 name
other builds. No rebuild_v2.py run has landed a build/print/current yet
(2026-11-09). The print set of record, build/sheets-run4/ (stages 1 to 4;
sheets-run9/ for the stage-5 jobs with the stage-4 header), is in the
bootstrap-next worktree's build/, not on main. The round of 2026-11-09
rebuilds it on main, and its print set, build/print/current, is then the
one to name. The command with that print set, in that worktree:

    PYTHONPATH=src:. env/bin/python bootstrap/status.py --print bootstrap/build/sheets-run4

On 2026-12-01 build/print/current became the print set of the run of that
day, build/print/2026-12-01-0e167372, and status.py on it reported 19
fresh, 0 stale, 0 absent (build/extreme/logs/r2-status-print-set.log).

The run sections (since 2026-11-08 evening, card 24 of
PIPELINE-REVIEW-2026-11-08.md, finding R3): bootstrap/run_sections.py
writes the current values of the four stage READMEs' State blocks and of
the four stage sections below, each between the markers
`<!-- run-section: NAME -->` and `<!-- /run-section -->`, from the records:
the print set's SHA256SUMS, MANIFEST.txt, stage1/<case>/build.json,
sizes.txt and pages.json and stage5/<slug>/sheets.json, and build/'s
make_c.json, stage4.json, tag.json, pack.json, finish.json (or the
finished files, for a payload from before card 8) and rt.json. The lines
are values only; every dated paragraph stays hand-written text. Bare (or
--check) it exits 1 when a section differs from the records, --write
rewrites the sections that differ, --show NAME prints one, and
--crosscheck lists each generated value the hand-written paragraph after
its block does not spell. --print defaults to build/print/current when it
exists (none yet on 2026-11-09; sheets-run4 is the bootstrap-next
worktree's, as above; on 2026-12-01 build/print/2026-12-01-0e167372):

    PYTHONPATH=src:. env/bin/python bootstrap/run_sections.py --print bootstrap/build/sheets-run4 --write

The hand steps (PIPELINE-REVIEW-2026-11-08.md section 2, brought on
2026-11-09 to what the cards the rows cite changed: cards 1, 4, 5, 6, 8,
11, 12, 14, 23 and 24 of phases 1 and 2 (2026-11-08 evening), cards 13,
18, 19 and 20 of phase 3 (2026-11-08 night), the on-demand cards 9 and
21 and cards 22 and 17 (2026-11-09); phase 3's cards 15 (one search
module set) and 16 (the Inputs object) and card 25 (the attic, 2026-11-09:
no row named a file it removed) change no hand step, so no row cites
them):

| Hand step | Where in the loop | Check today |
|---|---|---|
| Sequencing a stage 1-2 cycle (about 12 commands) and deciding it has converged | the whole loop | scripted since card 21 (2026-11-09), on demand only, never by a build: `stage1/converge.py [--laps N] [--dry-run] [--workers N]` runs each lap in a staging tree build/converge/lap-N/ (copies of stage1/ and r2reader/, its own chain build): chain_v2 build, run_search_cv under upper's primer, land_reader --replay --write when the reader moved, chain_v2 build, search.py --freeze for upper and lower, chain_v2 build (joint.py --land refuses a build that is not of the frozen files), joint.py --land, chain_v2 build when it landed, a_readable_upper.py's body, the lanes (test_reader_identity, test_identity, chain_v2 e2e both cases); the owner's key (upper's typed total, then a.py's characters) accepts, and a lap that moves nothing, revisits a state, worsens the key or fails a step stops the run; the lowest key is copied back only when it beats the start, then chain_v2 build, the gate T lanes, e2e and make_qr (the tracked stage1/qr/) in the tree, every file restored when one fails; build/converge/converge.json and its prov record; `--dry-run` prints one lap's commands and the state key and runs nothing; the a_readable_upper.py header's prose and ROLE_TABLE's history line stay the lander's; status.py names the stale artifacts after a cycle; on 2026-12-01 (the extreme run on stages 1 to 3, commit 47e8b04d) the copy-back did not land the run's result: it takes the earliest lap with the best key, lap 1's, and the gate's lanes refused that state, on which the joint search still had one move (two letters exchanged, one exact bit, no typed character), since three tests of the gate take "converged" to mean that the joint stage moves nothing; converge.py restored the tree's files and exited 1 (build/extreme/logs/2497-converge.log), and lap 2's state, the run's last, with the same total, was copied into the tree and the gate's steps run by hand; the conflict is not resolved in the tools |
| Choosing the case that drives the reader search | before run_search_cv | the owner's ruling of 2026-11-08 evening: the print's typed total (upper), ties to the smaller a.py; in code since 2026-11-09 for converge.py's laps (card 21: the reader's search under upper's primer, joint.py --land --case upper); since card 17 (2026-11-09) the searches decide by that key whatever case drives them: run_search(_cv) prices each phase's text for both cases as built (stage1/joint.Pricer: make_typed.pack under each case's frozen letters and chain-build orders) and keeps the phase when upper's typed total is lower, or equal with a smaller a.py, or the key equal with strictly lower exact bits (a refused phase taken back, its step-log moves with it), the inner loops keeping the mirror bits as their proxy; since 2026-11-09 two rules in stage1/objective.py: inside a search (run_search's phases, joint.py's moves) search_better, an equal key kept by lower exact bits; for the landing (joint.py --land, converge.py's copy-back) better, an equal key lands nothing; joint.py's search takes a move by the same key over both cases (the other case's letters under the move's permutation once the reader moved); lower is priced beside every decision as a report (the logs, search.json, summary.json, joint.json); on the current tree (2026-12-01) 2,684 upper and 2,686 lower |
| Replaying the token rewrites on TEMPLATE, with a scratchpad replay.py and splitnl by hand | between the reader search and land_reader | scripted since card 18 (2026-11-08 night): run_search(_cv) writes steps.json, the winner's moves keyed by token text and occurrence index (rw/steplog.py), and `land_reader.py --replay DIR/steps.json` applies it to TEMPLATE in role names, refusing a move that does not find its token, and reproduces candidate_reader.py byte for byte (test_land_replay.py); then the lanes as for --winner |
| Re-keying lane D's mutations, gen_reader_long's COMMENTS and ROLE_TABLE's prose | after each landing | gone for a re-lettering since card 19 (2026-11-08 night): lane D writes and cites letters as {Role}, looked up in reader_template.LETTERS at run time, and names the role pair a mutation needs on one letter when a landing moves them apart; gen_reader_long's COMMENTS were keyed by statements in role names already; ROLE_TABLE's group headers and the template's split prose name roles. A rewrite that changes a mutation's anchor text still needs an edit (the count==1 asserts). Checked on two scratch copies (letters j and k exchanged, 15 roles; Walk_Sign and Walk_Nbr exchanged): the reader lanes, test_identity's lower case, test_stage4_header and test_print_vector pass with the readers regenerated and the chain rebuilt, no other edit; test_identity's step 5 (the committed a_readable_upper.py) and test_joint's pinned convergence fail there as on any real landing, since the reader's letters change a.py's reader code and the typed total (2,692 to 2,701 and 2,697) |
| Deciding the joint landing and renaming frozen_<case>.joint.json | after joint.py | scripted since card 20 (2026-11-08 night): `joint.py --land [PROPOSAL]` (the joint search first without one) checks the proposal against the tree and the chain build, both cases (its inputs, card 6's key; the exact typed totals as built), stages both frozen files, make_typed and chain_v2 e2e for both cases in its --out, lands only when the print's typed total (upper) improves, ties to the smaller a.py, runs land_reader.py --write when the proposal moves the reader, and writes both frozen files with their history[] carried and one entry appended; refused with the frozen files untouched otherwise (exit 3 nothing to land, 1 a failed check or step); the chain build is then remade by hand (`chain_v2.py build`; status.py lists it stale) |
| Pausing competing runs with SIGSTOP | any time | none |
| Regenerating a_readable_upper.py and writing its header | end of a round | test_identity step 5 |
| Rerunning make_qr | after any change to a.py or data.txt | scripted since card 13 (2026-11-08 night): segno and zxing-cpp in env/; `chain_v2.py build` runs make_qr after the pages (into the build's own `<out>/qr/`, since 2026-11-09 never stage1/qr/, whose tracked codes are the print's record, regenerated only by an explicit make_qr run with its default --out, a landing step) and rebuild_v2 after its chain build (into OUT/qr/, read by its sheets step through make_sheets_v2 --qr); print_sheets still refuses codes made from another a.py or data.txt; make_qr checks the chain build with paths.fresh (card 5) and writes qr.prov.json (card 12); status.py marks the QR codes stale against a.py and data.txt (card 23) |
| Editing PIN and its history comment | after any landing | gone since card 14: print_sheets.numbers derives the numbers from the build; the sheet words are pinned by sha256 (WORDS_PIN), refused without --approve-words, which builds with them and prints the WORDS_PIN line to put into print_sheets.py by hand, never writing it (since 2026-11-08 evening; test_sheet_words.py) |
| Moving the release ids to a new export tag | before stage 4 | gone for the ids since 2026-12-02 (commit e723c6ef): release.py reads the release from git when a tool first needs an id, the newest annotated tag release-N-export that HEAD reaches, here or in the public repository's clone (The release, above), so a new export tag is read with no edit of the tree; done by hand once, on 2026-12-01, for the run of that day (commit 0e167372): the raw commit and tag objects by git cat-file from the public repository's clone into stage5/git/ and six fields of release.json (the repository and the note kept), both undone by e723c6ef; the tag's name in stage4/stage-4-readme.md, which goes into d.ata as it is, is still spelled by hand and nothing checks it |
| The tag export | before pack_e | scripted since card 8: stage5/export_tag.py and tag.json (tree id and file count); pack_e refuses an export whose tree id is not the release's (release.py) |
| The stage-5 simulated round trips | before printing | scripted since card 9 (2026-11-09), on demand only: `stage5/simulate.py JOBDIR` renders the headed pages at 1200 dpi and runs holo3 with --diag 8023, keyed by the sha256 of the job's PostScript pages (a passing simulate.json of the key makes a second call a no-op), simulate.json and simulate.prov.json in build/stage5/simulate/<key16>/; `rebuild_v2 --stage5 PAYLOAD --simulate` runs it for every row and refuses a row not VERIFIED; without --simulate, MANIFEST.txt, PRINT-SET.txt and status.py say per job whether a passing record exists for exactly its pages; none has run on the sheets-run9 jobs (the hand runs of 2026-11-08 were of the pages before card 10's header); on 2026-12-01 the three jobs of the print set of the run of that day, build/print/2026-12-01-0e167372, ran through it, all VERIFIED (build/stage5/simulate/<key16>/simulate.json; the second run of --twice found them and did nothing); rebuild_v2 --stage5 refuses a payload without a passing rt.json (card 8) |
| Choosing rebuild_v2's five flags and the OUT name | each print | --commit from the release (release.py) and --vol from stage4.json, --date required (card 4); OUT by default build/print/DATE-HEAD8/ with PRINT-SET.txt, --against DIR (card 11); unknown flags exit 2 (card 1) |
| Ad-hoc order scans of record | stage 4 records | scripted since card 22 (2026-11-09): stage 4's scan is orders_d.py, a step of `e2e_d.py all` before pack_d.py, by the objective of the cm2 bytes plus the header's 1 B per order (`--order-cost`, default 1), its winner packed without asking (the owner's ruling of 2026-11-08 evening); `orders_d.py --dry-run` shows the command and what the record gives under it, running nothing; c.py's scan is `typed/orders_search.py c`, whose report states the gain in R2 blocks and whether it is above two, a question for the owner, or not, no change (`--report JSON` from a record, no run); a.py's tuple is make_typed.frontier's over template.FRONTIER (stage1/README, the order tuple) |
| Copying numbers into about 10 places | each commit | the run sections generated since card 24 (run_sections.py, --check exits 1 on a stale section); the dated paragraphs are still written by hand |

## Stage 0: the Plate

What it is: the printed front matter in plain text, read by eye. The 10-18
draft states the promise, the CRC-32 as its one-line shift register (ruling
1 of RECORD-2026-10-18.md), the key and the conventions. The later rulings
list what it is OWED to state, none of it in the draft leaves yet: the
grid-to-PGM one-liner (ruling 49), the Python floor 3.11 (ruling 53), the
release volume's hash (ruling 39), one sentence on b.py's progress line
(ruling 56) and the reuse of letters across scopes in a.py
(stage1/RESULTS.md, "The a.py"). The for-print sheets 1-2 already carry
the floor, the one-liner and the progress-line sentence (rulings 62-66),
and the stage-4 pages print `RELEASE <commit>`, the row and `n/N` in their
margin (0dfb3fed; since 2026-11-02 the row as the display id the receiver
accepts, `C3-K-R0547@35x24`, grid included, stage4/README.md); the hash and
the rest wait for the Plate (docs/TODO.md). Also owed (2026-11-06, R2-FORMAT
v2): the stage-3 pages of one print only in a session, the sheets labelled.
Their blocks are bound to no print: a full set from another print closes to
that print's payload, which this b.py decodes under its own bytes and writes
behind its own head, b.py[:S2]: that print's c.py when the two b.py are
the same, else a decode that may not end or a c.py that may fail to compile
or to run; one foreign block among the right ones is weeded out, two or
more stall the session, writing nothing, until those slots are read again
from the right print or b.py is started again. Its history: under v1 the
blocks were bound to the print's header, and the owed sentence ruled
2026-11-03 was that a c.py which fails to compile means b.py and the
sheets are from different prints.

Files: plate/leaf1.txt, leaf2.txt, leaf2b.txt (the 10-18 panel's draft,
three leaves), plate/make_plate.py, plate/verify_plate.py, plate/NOTES.md,
plate/leaf1-2-notes.md.

Status: DEFERRED. The cut to one leaf was ruled on 2026-10-18 (ruling 2 of
RECORD-2026-10-18.md) and not made; ruling 38 (RECORD-2026-10-20.md:956)
puts the Plate and every printed text around stages 1 to 3 after those
stages are fixed. Leaf 2's typed-stream paragraphs still describe the
10-18 checker route. Test: `python3 verify_plate.py` from plate/ (it
re-derives every printed number from the printed rules; exit 0 = all
PASS).

## Stages 1 and 2: the a.py listing and the data sheet (bootstrap/stage1/)

What it is: at stage 1 the finder types the 21-line listing (28 lines
until the stage-1 round of 2026-11-06) into a file,
runs `python3 a.py` and compares the self-dump codes with the listing's
margin; at stage 2 the finder types the data sheet's base-32 lines at a.py's
`[n]` prompt, and a.py's big-integer rANS decoder (cm2's model) turns them
into b.py. Since 2026-12-01 (commit 47e8b04d) that decoder counts by the
counting rule 2497 (a weight's prior is 2, the count of the bit seen goes
up by 4, the other count is cut to the smaller of itself and a ninth of
itself plus 7; until 2026-12-01 the rule 1142: prior 1, up by 1, a quarter
plus 2), in code `min(c//9+7,c)` against `min(c//4+2,c)`; a print made
under 1142 cannot be read by this a.py. The
listing is printed in Menlo with every space a middle dot, the data sheet
in Andale Mono, uppercase (ruling 51, RECORD-2026-10-20.md:1324). The
finder's view is TYPED-STREAM.md. Where d() comes from: stage1/README.md
(the provenance section) and GENESIS.md.

Files (live, the source first; ruling 58's sources of truth, the
paragraph of RECORD-2026-10-20.md:1765): stage1/template.py (the
role-marked source), stage1/search.py, stage1/make_typed.py (a.py,
data.txt, codes.txt, b.py into build/stage1/<case>/),
stage1/gen_readable.py (the long form, a build output),
stage1/test_identity.py, stage1/e2e.py, stage1/leaves.py,
stage1/frozen_lower.json and frozen_upper.json; the codec typed/cm2_enc.py,
typed/cm2_dec.py, typed/kat_v2.py and kat_v2.json; the leaf renderers
pages/compose_leaves.py and pages/render_pdf.py.

Fonts and the QR library (untracked; provenance recorded 2026-10-27,
docs/PUBLIC-RELEASE-2026-10-22.md §11 D28): pages/render_pdf.py reads two
OCR-B typefaces by path, neither in git. The default typeface `ocrb` is the
standard's own OCR-B from Debian's fonts-ocr-b 0.3.1 (Skala's OCRB.otf from
Schwarz's METAFONT sources; public domain / permissive), read from
$OCRB_FONT or scratch/fonts/fonts-ocr-b-0.3.1/OCRB.otf. The typeface
`ocrb-redrawn` is Matthew Anderson's OCR-B (ocrb-2015-10-27.zip, once at
wehtt.am/ocr-b; the site is gone, the archived page is
https://web.archive.org/web/20190328152246/https://wehtt.am/ocr-b/ and the
zip https://web.archive.org/web/20190328152246if_/https://wehtt.am/ocr-b/ocrb-2015-10-27.zip),
licensed CC BY 4.0 with a non-commercial click-through at the download,
kept out of git for that reason and read from build/ocr/fonts/ or the zip
under scratch/fonts/. Without either typeface the renderer falls back to Menlo
and then to the system monospace typefaces it finds. The QR codes
(stage1/qr/make_qr.py) need segno 1.6.6 and zxing-cpp 3.1.1, in env/ since
2026-11-08 evening (requirements.txt); until then they were read from a
directory named by QRLIBS and make_qr was run by hand. Since 2026-11-08
night (card 13) make_qr is a build step: `stage1/chain_v2.py build` runs it
after the pages (into the build's own `<out>/qr/`, so build/sheets/stage1/qr/
by default), and rebuild_v2.py after its chain build (into OUT/qr/, which
its sheets step reads). Since 2026-11-09 no build step writes stage1/qr/:
its committed codes and shas are the record of the codes of the print,
regenerated only by an explicit make_qr.py run with its default --out, a
landing step.

<!-- run-section: readme-stage1 -->
Current values (generated by bootstrap/run_sections.py from the records of build/print/current/ and build/; not edited by hand):

- the print set: print-2026-12-01.pdf 6 pages, 3,879,509 B, sha256 `ebcabc82840abe0b…`; print-2026-12-01-vector.pdf 6 pages, 971,646 B, sha256 `decd4a48f414c233…`; chain-2026-12-01.pdf 6 pages, 3,150,567 B, sha256 `fb89f3499025f652…`
- a.py 21 lines, 743 / 743 characters, longest 66; the data sheet 31 lines (23..53), 1,817 / 1,819 glyphs; typed total 2,684 / 2,686
- the slice a[0:367], b.py 3,512 B, S2 3,062, code 3WXW; the orders (0,1,2,3,4,6)
- the R2 payload: 5,464 / 5,464 B, 211 / 211 blocks needed of the 1,230 on the 2 R2 pages (615 a page), 2,320 / 2,320 B spare of 7,784
- print_sheets.numbers: apy_lines 21, C 31, last_data_line 53, alphabet_line 14, blocks_needed 211
<!-- /run-section -->

Measured:
- The extreme run on stages 1 to 3, the round of 2026-12-01 (commits
  37ed6645, 47e8b04d and 7be2248d, whose messages are its record; the logs
  and measurements in the gitignored build/extreme/), ordered by the owner
  on 2026-11-30: "do a full extreme run on stage 1/2/3 for minimal typing
  and optimal results. discuss your plan with me, ask questions, then
  execute." The November study's search tools landed first (37ed6645):
  a.py's search may spell the order tuple (*range(5),6), make_c runs its
  starts N at a time, and the listing's proof step pads its known-answer
  text with 6 to 13 lines until it packs. Then the alternation of the
  reader's search, a.py's search and the joint stage ran in three
  throwaway clones, one per counting rule (the owner, 2026-11-30: "all
  three. probably no others, if the search (in the branch?) drove through
  them all."): the rule 1142 took the typed total from 2,692 to 2,691, the
  November study's 5557 (prior 5, up by 5, a fifth plus 7;
  astra-ultra-extreme-cm2-search.md) from 2,689 to 2,686, and 2497 from
  2,686 to 2,684, a.py 743 characters under all three; by the owner's key
  2497 won and landed (47e8b04d), copied by hand (the hand-step table,
  the cycle's row). a.py 21 lines, 743 / 743 characters, longest 66,
  sha256 6372c4953e030372 (upper), the orders (0,1,2,3,4,6) spelled
  (*range(5),6); the data sheet 31 lines (23..53), 1,817 / 1,819 glyphs,
  x of 9,083 / 9,091 bits; typed total 2,684 / 2,686; the slice
  a[0:367], b.py 3,512 B, the same bytes in both cases (sha256
  950eaf9998243517), S2 3,062, code 3WXW / 3wxw; the order
  tuple, its order and its spelling kept by the order checks
  (Stage 4 below). With c.py of the full search (8a35bc6a09cf3744, Stage 4
  below): the R2 payload 5,464 / 5,464 B, 211 / 211 blocks needed of the
  1,230 on the 2 R2 pages (615 a page), 2,320 / 2,320 B spare of 7,784;
  the chain's e2e ALL PASS in both cases; both QR codes read back equal;
  print_sheets.numbers apy_lines 21, C 31, last_data_line 53,
  alphabet_line 14, blocks_needed 211. The run's print set, built on
  2026-12-01 at 0e167372 by `rebuild_v2.py --date 2026-12-01 --stage5
  bootstrap/build/stage5/cm2-final/payload.bin --simulate
  --simulate-workers 8 --twice` into build/print/2026-12-01-0e167372:
  print-2026-12-01.pdf 6 pages, 3,879,509 B, sha256 `ebcabc82840abe0b…`;
  print-2026-12-01-vector.pdf 6 pages, 971,646 B, sha256
  `decd4a48f414c233…`; chain-2026-12-01.pdf 6 pages, 3,150,567 B, sha256
  `fb89f3499025f652…`. Not printed.
- The all-out run, 2026-11-08 (STAGE1-REVAMP-2026-11-06.md, "The
  all-out run, 2026-11-08"; commits d9144b4f to aae8c3ad): four cycles
  of the reader's search, a.py's search and the joint stage, from typed
  2,733 / 2,740 until none moved. The reader landed three times (-111,
  -10, -13 exact bits), a.py's searches moved -1, -2, -1 upper and -14,
  -2, -1 lower, the joint stage moved once (seven swaps upper, landed on
  both sides). a.py 21 lines, 743 characters, longest 66; the data sheet
  31 lines (23..53), 1,825 / 1,826 glyphs; typed total 2,692 / 2,693;
  the slice a[0:367], b.py 3,512 B, S2 3,062, code 8CCP; the orders
  (0,1,2,3,4,6) kept (the exact optimum 1 B under on the reader). With
  c.py of the seeded search: the R2 payload 5,467 / 5,466 B, 211 / 211
  blocks, 2,317 / 2,318 B spare; the chain's e2e ALL PASS in both cases;
  print_sheets.PIN apy_lines 21, C 31, last_data_line 53, alphabet_line
  14, blocks_needed 211 (since 2026-11-08 evening derived from the build by
  print_sheets.numbers, the PIN dict gone; the sheet words pinned by
  sha256, print_sheets.WORDS_PIN, a change refused without
  --approve-words, which prints the new WORDS_PIN line to set by hand).
  The print rebuilt by rebuild_v2.py --twice into
  build/sheets-run2/ (print-2026-11-08.pdf), not printed.
  Since 2026-11-08 rebuild_v2.py builds stage 5 with the chain when given
  `--stage5 PAYLOAD`: holo generate and stage5/sheets_e.py for each row
  into OUT/stage5/<slug>/, each row its own print job. Since the evening
  of 2026-11-08 it refuses a payload without a passing round trip
  (stage5/roundtrip_e.py's rt.json, `--stage5-rt RT.JSON`, by default
  build/stage5/rt-cm2-final/rt.json for build/stage5/cm2-final/payload.bin).
  Since 2026-11-08 chain-DATE.pdf is the print's reading copy (the print's
  own pages at 300 dpi grey, never printed); print-DATE.pdf is the file to
  print, and the three per-stage viewing PDFs are no longer made.
  The run into build/sheets-run3/ (--twice, byte-identical, 7.5 minutes):
  print-2026-11-08.pdf `5eae363fd50c574e…` unchanged by that step, then `bfc0924d88140ca4…` (3,878,775 B) once sheets 1 and 2 became 1-bit the same evening; print-2026-11-08-vector.pdf `524727ac6b6c35f4…` (971,654 B) beside it; chain-2026-11-08.pdf
  4,401,593 B (6,412,355 B in sheets-run2); c2-cmy-r0850 9 pages and
  c2-cmy8-r0775x0850x0700 7 pages, their ps pages and print-duplex.ps
  identical to the hand-made jobs; c2-k-r0850 (18 pages generated) refused
  by sheets_e.py, whose GT reader wants a colour volume's gt_axis_order.
  Since 2026-11-08 (the run into build/sheets-run4/, --twice,
  byte-identical, exit 0) three things changed. First, every page of
  print-DATE.pdf is 1 bit: sheets 1 and 2 are made 1 bit at 128 instead of
  grey JPEG. Second, print-DATE-vector.pdf is built beside it
  (stage1/print_vector.py): vector text in the print's faces and image masks
  of whole cells, checked against the bitmap print at 600 dpi. The bitmap
  print stays the file of record. Third, sheets_e.py takes a K volume, and
  all three stage-5 rows build. print-2026-11-08.pdf is now `bfc0924d…`
  (3,878,775 B); print-2026-11-08-vector.pdf is `524727ac…` (971,654 B).
  The c2-k-r0850 job is 18 pages, print.pdf `c607d497…` (49,603,355 B).
  The colour rows' files are byte-identical to sheets-run3's.
- The print of 2026-11-07 and the generators prepared, 2026-11-07
  (STAGE1-REVAMP-2026-11-06.md, its last two sections; commits dc8de54e,
  c442f916, 036cc48e): the round's a.py and data sheet unchanged, typed
  2,736 / 2,738, with c.py of the seeded search: the R2 payload 5,470 /
  5,472 B, 211 / 212 blocks, 2,314 / 2,312 B spare; the chain's e2e ALL
  PASS in both cases; print_sheets.PIN blocks_needed 211. The print
  rebuilt by rebuild_v2.py --twice into build/sheets-c2/
  (print-2026-11-07.pdf `04c8c1da…`, 6 pages, 8,288,113 B, the sheet
  review's layout), not printed. a.py's search now prices the reader as
  built, decides by the exact typed total, scores with the C mirror (27
  to 34 times faster), starts from stage1/seeds/ and kicks, and has three
  new candidates; stage1/joint.py, the joint letter transposition, takes
  2,736 to 2,725 upper and 2,738 to 2,727 lower as a proposal. The tree
  after the merge of 036cc48e (the reader's tail z): typed 2,733 / 2,740,
  212 blocks. The print of 2026-11-06 (`d856c9fe…`) was typed on paper
  2026-11-07 00:04 to 00:49 (typed-11-06, docs/EXPERIMENT-LOG.md) and
  the chain closed to the volume of record.
- The stage-1 round, 2026-11-06 evening (STAGE1-REVAMP-2026-11-06.md,
  "The round, 2026-11-06 afternoon and evening: measured"; commits
  6031ed5e to 7ff6b74d): a.py rebuilt on the ruled text (d() first, the
  flat decoder with the bit-level history, the whole-file code as the
  last self-dump entry, the folded input loop, the walrus assert), its
  spellings and letters searched three times in turn with b.py's search.
  a.py 21 lines, 743 / 744 characters (upper / lower), longest 66; the
  data sheet 32 lines (23..54), 1,865 / 1,866 glyphs; typed total 2,736 /
  2,738 (from 2,794 / 2,794); the slice a[0:367] / a[0:368], b.py 3,508 /
  3,509 B, S2 3,058 / 3,059; the orders (0,1,2,3,4,6). The R2 payload
  5,656 / 5,659 B on 2 pages, 219 blocks needed of 1,230, 2,128 / 2,125 B
  spare. The chain's e2e ALL PASS in both cases. print_sheets.PIN:
  apy_lines 21, C 32, last_data_line 54, alphabet_line 14, blocks_needed
  219. The print rebuilt by rebuild_v2.py --twice into
  build/sheets-stage1-round/ (print-2026-11-06.pdf, dated 2026-11-06),
  superseding the stage-2 round's build/sheets/print-2026-11-06.pdf.
  The owner's sheet review of the same evening changed the layout only and
  rebuilt it into build/sheets-review/ (print-2026-11-06.pdf `ded870a9…`,
  SHEETS-REVIEW-2026-11-06.md).
  On paper: not yet.
- Round 2's convergence of 2026-11-05 (stage3/LANDING-2026-11-04.md, last
  section; build/stage3-revamp/landing/round2/conv/CONV.md), with c.py
  15,147 B (2730f982) as the content: a.py, data.txt, b.py and the typed
  totals unchanged from the bullet below (3,258 / 3,259, orders
  (0,1,2,3,4,6), kept over the order search's (0,1,2,3,4,6,13,21), which
  codes c.py 3 B smaller and types 7 more); the R2 payload 5,548 B on 2
  pages of 204 + 10 chunks, 5,060 B spare. e2e, identity and pages pass
  in both cases. The for-print PDF rebuilt: print-2026-11-05.pdf, sha256
  2f6cd5ce…, 8,692,284 B, 6 pages, byte-identical on two builds, the QR
  codes unchanged and decoding back byte-equal at 600 and 150 dpi.
- The convergence of 2026-11-05 (card 5.11 of
  bootstrap/STAGE3-REVAMP-2026-11-03.md; stage3/LANDING-2026-11-04.md;
  build/stage3-revamp/landing/conv/CONV.md), with c.py 15,462 B as the
  content: a.py 28 lines, 786 characters (upper 22037d8c, lower c58b6493,
  unchanged); typed 3,258 uppercase / 3,259 lowercase, 39 data lines
  (2,316 / 2,317 glyphs, 2,472 / 2,473 data characters); b.py 4,463 B
  (66a19f9e / 46f3abb3, unchanged), N 3,918, S2 3,944, the orders
  (0,1,2,3,4,6); the R2 payload 5,685 B on 2 pages of 204 + 15 chunks,
  4,923 B spare. The chain's e2e passes in both cases (LF pipe, CRLF pipe
  on homebrew python3, a pty with no final newline; the CRLF-saved b.py
  negative retired from the gate, ruled 2026-11-04), identity all PASS,
  pages verify_grid PASS. The for-print PDF, build/sheets/print-2026-11-05.pdf
  (sha256 2fa32a61…, 6 pages), made the same day after the stage-1 QR
  codes were remade (they were made from v3's a.py and data.txt, both
  moved with the zero-state decoder of 2026-11-03; segno 1.6.6 and
  zxing-cpp 3.1.1 in a scratch directory on the owner's go; a.py 814 B
  v20-L, the data lines 2,589 B v38-L); byte-identical on two builds,
  both codes decoding back byte-equal at 600 and 150 dpi.
- The stage-3 revamp's convergence, 2026-11-03 (bootstrap/STAGE3-REVAMP-2026-11-03.md
  cards 5.3 to 5.6 and 5.9; build/stage3-revamp/cards/REPORT.md; the
  sheets not regenerated): the zero-state decoder, the owner's ruling (d()
  runs while its state is not zero and takes no count, 413 characters
  from 420; a.py's call `y=d(i,c)`, the baked 3,935 gone; typed/cm2_dec.py
  and kat_v2.json follow, the zero-bytes vector now ending in a newline);
  a.py 28 lines, 786 characters (from 798), the slice a[39:584]; typed
  3,258 uppercase / 3,259 lowercase (from 3,289 / 3,289), 39 data lines;
  b.py 4,463 B (from 4,487), its tail writing b.py[:S2] in front of c.py
  (S2 3,944, stage1/README.md); the orders (0,1,2,3,4,6).
- The candidate print of record v3 (CONVERGENCE-2026-10-23b.md, ruling
  60's convergence re-run on the repaired c.py; ruling 67): a.py 28 lines, 798
  characters; typed 3,289 uppercase / 3,289 lowercase, 39 data lines
  (G 2,335); b.py 4,487 B; the upper long form committed as
  stage1/a_readable_upper.py; print-2026-10-23.pdf `4989446c…`
  (rebuild_v2.py --twice byte-identical). The first convergence
  (CONVERGENCE-2026-10-23.md, the c.py before the repair): 3,286 / 3,287.
- On paper, 2026-10-26: the owner typed sheets 1 and 2 of v3; a.py and the
  b.py it wrote are sha-equal to the chain's (720330aa…, 761138cd…)
  (PAPER-2026-10-26.md). Typing time not recorded.
- History, before the convergences: a.py 28 lines, 807 characters (stage1/RESULTS.md, "The typed totals",
  2026-10-21/22); 805 when c.py is the R2 content and the tuple
  (0,1,2,3,4,6) is chosen (stage3/RESULTS-2026-10-22.md §6).
- The typed total, a.py plus data glyphs plus 4 check glyphs a line, with
  the reader before the convergences (the grey padding of ruling 59 applied,
  r2reader/changeset/RESULTS-2026-10-22.md §20): 3,326 lowercase / 3,325
  uppercase on 40 data lines with the stand-in bundle; 3,319 / 3,318 on 40
  data lines with c.py as the content, at the tuple (0,1,2,3,4,6) (§20,
  part 2). Before the padding: 3,335 / 3,335 with the stand-in and the
  reader of §19 (A); 3,465 / 3,463 on 42 lines with c.py as the content
  and the reader of ruling 52, from an export of a9826d37
  (stage3/RESULTS-2026-10-22.md §6).
- On paper, 2026-10-20, the print of record: 3,895 typed (a.py 29 lines /
  826, 48 data lines) in about 40 minutes of keyboard time, every slip
  caught by the line checks (PAPER-2026-10-20.md).
- The leaves: one listing sheet and one data sheet, each with an identity
  line and the print date (ruling 44, RECORD-2026-10-20.md:1172).

Build and test (machine 1: env/bin/python, from
bootstrap/stage1/; stage1/README.md, "How to run"):

    python search.py --case lower --freeze --workers 4    # and --case upper
    python make_typed.py --case lower                     # and --case upper
    python test_identity.py --build ../build/stage1       # both cases; bare: build/sheets/stage1 (chain_v2.py build's)
    python e2e.py --case lower                            # and --case upper
    python leaves.py [--paper-test]

The bootstrap tests are a pytest lane of their own, explicit like the
paperholo lane and outside the project's testpaths (pyproject.toml's
[tool.pytest.ini_options], since 2026-11-08): from the repo root,
`PYTHONPATH=src:. env/bin/python -m pytest bootstrap -q`, on pyproject's
-n 8 (210 passed, 5 skipped in 41.62 s on 2026-12-01 at 0e167372,
build/extreme/logs/commit4-bootstrap-lane.log; 85 passed in 41 s on
2026-11-08 evening, no test skipped); one file alone
with `PYTHONPATH=src:. env/bin/python -m pytest bootstrap/<path>/test_X.py -n 0`.
Two tests were re-pinned that evening, because they skipped once their
inputs moved: stage1/test_joint.py's study test is the joint stage on the
tree's inputs (then the converged state of record, upper 9,125 exact bits
and typed 2,692, where it moved nothing), and stage3/lab/test_seeds.py's
first test transfers c.py's own seed (then 721b184e) onto its descent's
form. Since 2026-11-09 both read that state from the records instead of
pinning it (the chain build's build.json; build/stage3/make_c.json), so on
2026-12-01 they run on the typed total 2,684 of upper and on c.py's seed
8a35bc6a09cf3744 transferred onto the form of the kept start
seed-fe019f32f7951661. Until
2026-11-08 the combined run was no verdict: the files put their own folders
on sys.path, and two modules were named make_typed (stage1/ and loader/),
so the second one imported got the first one's module (14 errors and 4
failures that vanished per file; --import-mode=importlib did not help). The
loader's module is loader/make_typed_v3.py since then (the owner: "how
about renaming one?"); its importers (build.py, loader/e2e_pipe.py,
r2reader/diet/w4_harness.py, r2reader/changeset/run_sets.py,
typed/measure_v2.py) name it.

Record: stage1/README.md, stage1/RESULTS.md; rulings 42 to 44, 51, 53 and
60 of RECORD-2026-10-20.md.

The print of record of 2026-10-20 lives beside it (v3 closed on paper on
2026-10-26; whether it becomes the print of record, and what then becomes
of loader/ and build.py, is the owner's ruling): loader/a.py, data.txt, codes.txt (the chain as printed and closed
on paper), loader/make_typed_v3.py v3 (named make_typed.py until 2026-11-08, when the
name clashed with stage1/make_typed.py under one pytest run), loader/e2e_pipe.py,
loader/loader_readable.py; pages/leaf3.txt and leaf4.txt;
pages/r2/README.md and payload.json (the sidecars, payload.bin and
bundle.bin are build.py output, at tag bootstrap-pre-thinning-2026-10-23).
`python3 bootstrap/build.py` built today's chain (today's reader under its
stage names, b.py the primer and c.py the output; the bundle of the then
R2-FORMAT.md, 4 R2 pages) into the gitignored bootstrap/build/build-py/ and
left the print of record as it is; `--record` would have REPLACED the print
of record with that build (loader/README.md). Retired 2026-11-06 with the
v2 page format (its note names the replacements: chain_v2.py,
rebuild_v2.py, print_sheets.py, verify_grid.py). Neither reproduces the 10-20
print: its bundle (55,550 B, 3 pages, still in bootstrap/build/bundle/)
holds R2-FORMAT.md as it was on 10-20.

## Stage 3: the R2 pages, read by b.py (bootstrap/r2reader/)

What it is: b.py, typed at stage 2 as data, reads phone photos or scans of
the R2 pages (P5 PGM; whole pages or parts, any orientation, pages mixed),
pools the residue blocks by modulus, prints one line per file (`N@ H`, the
bullseyes found on the image and the blocks held, no total; ruling 56 as
amended, RECORD-2026-10-20.md:1546, `N@ H/T` until 2026-11-06), and when
the Chinese remainder of the blocks held passes the 128-bit guard, leaving
out none or one of them, decodes the payload and writes c.py with its own
slice b.py[:S2] in front, which gives c.py the cm2 decoder d (since
2026-11-03; until then it checked c.py's baked CRC-32, B2, and decoded a
baked length, N2; until 2026-11-05 the slice gave c.py the CRC-32 b too,
which c.py carries itself since then; b.py has no CRC since 2026-11-06).
The page is R2-FORMAT.md v2 (2026-11-06): v1's geometry, 12-dot modules
(0.508 mm), a timing lattice every 17th row and column, fifteen
circular-ring bullseyes with white edges (no header), and in each of the
615 slots of each of the two pages a distinct 16×16-module block of a
2-byte offset c, the 26-byte residue of the payload modulo 2^208 − c and
4 check bytes that make the block divisible by 4294965721. Any N of the
1,230 blocks give the payload back, N = ceil((bits + 128) / 208); so either
page alone closes, and each top or bottom half of a page. v1 (printed
2026-10-20 to 2026-10-26): the 68-bit header in the bullseyes, blocks of a
2-byte global chunk index + 26 data bytes + CRC-32 bound to the header,
three copies per chunk on a designed placement and on different pages,
204 chunks = 5,304 B per page.

Files (live): r2reader/reader_template.py (TEMPLATE, the source of b.py
since 2026-11-06), r2reader/gen_reader_lite.py and the file it writes,
r2reader/reader_lite_v1.py (the typed text, committed; until 2026-11-06 the
source, which the search edited), r2reader/gen_reader_long.py,
r2reader/reader_long_v1.py (the generated long form, ruling 48),
r2reader/test_reader_identity.py, r2reader/count_reader.py (the typed-subset
audit), r2reader/grid_to_pgm.py (the Plate's one-liner, ruling 49); the
page side r2/gen.py, r2/verify_grid.py, r2/camera.py, r2/damage.py,
r2/genie.py, r2/draw_copies.py (since 2026-11-06 the offset map),
r2/test_gen_v1.py; v1's instruments r2/design_placement.py (the record of
how v1's placement tables PI1, PI2, SKIP and OVERFLOW were designed; v2's
gen.py has none of them, so it has nothing to check against since
2026-11-06), r2/placement_stats.py and r2/xpage_e2e.py (both retired
2026-11-06). r2reader/reader.py was the readable
lab reference and stand-in content, NOT b.py's long form (ruling 35,
RECORD-2026-10-20.md:924). It is R2-FORMAT v1's reader (the 68-bit
header, the chunks and their copies), unchanged since 2026-10-20 and
obsolete since v2 (2026-11-06); of the code, only the retired build.py
and the diet/ records still read it.

Measured:
- The extreme run, the round of 2026-12-01 (commit 47e8b04d; the stages 1
  and 2 bullet above): under the counting rule 2497, which the reader's
  copy of the decoder follows (reader_template.py and the two generated
  readers), the reader's search ran inside the alternation under upper's
  primer and landed twice, six rewrites and one exchange of names, then
  one rewrite (reader_template.py's history). reader_lite_v1.py 167 lines,
  6,115 B (wc); N 3,145 B; b.py 3,512 B in both cases, S2 3,062, code
  3WXW / 3wxw; the data sheet 1,817 / 1,819 glyphs on 31 lines; the R2
  payload of c.py 8a35bc6a09cf3744 5,464 / 5,464 B, 211 blocks. The
  bullet below is the state before it. Not printed.
- The all-out run, 2026-11-08 (STAGE1-REVAMP-2026-11-06.md, "The
  all-out run, 2026-11-08"): the reader's search with the swap moves and
  the order families ran four times under the chain's upper a.py and
  landed three times, by hand on reader_template.py's TEMPLATE and
  through land_reader.py: 9,306 to 9,195 exact bits (five letter moves,
  23 rewrites, d9144b4f), 9,148 to 9,138 (ten rewrites, one letter
  exchange, 7f686b11), 9,140 to 9,127 (five rewrites, three letter
  moves, c4aed699); the fourth moved nothing (9,125 bits). The joint
  stage re-lettered 49 of its 140 roles (ac66727e). reader_lite_v1.py
  167 lines, 6,115 B; N 3,145 B; b.py 3,512 B, S2 3,062, code 8CCP /
  8ccp; the data sheet 1,825 glyphs on 31 lines; the R2 payload of the
  final c.py 5,467 / 5,466 B, 211 blocks. a.py's 4-glyph reader code sits
  in the primer the reader is coded under, and the search prices against
  the code as it stood: the second landing came in one glyph short of
  the search's count. The bullet below is the state before it. On paper:
  not yet.
- The reader's generator prepared for the next run, 2026-11-07
  (STAGE1-REVAMP-2026-11-06.md, "The generators prepared for the next
  run"; 2067a7ed, 5b928d14, d567cbf0, merged in 036cc48e): the rename
  search reaches the swap moves (r2reader/changeset/rw/reader_searcher.py,
  the reserved d guarded); four order rewrite families (assoc, sub,
  minmax, iter) proved by rw/intkinds.py's int kinds, their soundness
  closed over three review rounds; and reader_template.py's primer at
  the close takes the frame's letter z. The reader of record carries the
  tail's z: reader_lite_v1.py regenerated (two lines), code 8ZTA upper,
  x 9,306 bits, G 1,862 glyphs, typed 2,733, b.py 3,508 / 3,509 B. On
  the record's reader (RTTS): swaps alone 9,323 to 9,299 exact bits,
  the families alone 9,262, both 9,216, tail z alone 9,303, the full
  stack 9,192 (1,839 glyphs, 31 lines); the search winners are
  proposals, not landed. The print of 2026-11-07 carries the reader of
  before (RTTS).
- The stage-1 round, 2026-11-06 evening (STAGE1-REVAMP-2026-11-06.md,
  the round's section): b.py's search under the new a.py landed twice
  through r2reader/changeset/land_reader.py (cbf5d96f: two flips, a
  commutation, eight roles re-lettered; 790e7135: two commutations, def
  Combs after def Walk, one role re-lettered); reader_lite_v1.py 112
  lines, 3,027 chars; N 3,141 B; b.py is d alone plus the reader, 3,508 /
  3,509 B, S2 3,058 / 3,059; the R2 payload of the final c.py 5,656 /
  5,659 B, 219 blocks. The bullet below is the state before it, its PIN
  and its print superseded. On paper: not yet.
- The stage-2 round's close, 2026-11-06 (r2/LANDING-2026-11-06.md;
  STAGE2-REVAMP-2026-11-05.md, "The landing, 2026-11-06";
  build/stage2-revamp/landD3/apply/, landD3/rekey/, landF/), from 3,258 /
  3,259 typed, 39 data lines, b.py 138 lines, 3,778 chars, c.py
  fe019f32 15,253 B, 215 chunks: typed total 2,794 / 2,794 (upper /
  lower); a.py 28 lines, 786 chars; the data sheet 32 lines (29..60),
  2,008 chars, 1,880 glyphs; S2 3,237; b.py 3,688 B (upper 4f4bfe59…,
  lower 9830db10…); reader_lite_v1.py 112 lines, 3,029 chars, longest
  line 118; the orders (0,1,2,3,4,6). c.py 15,262 B (`7173700249b61b66…`,
  CRC-32 534424287), make_c run once (1,342 s), its fixed-point run
  deferred to the stage-1 round; the R2 payload 5,587 / 5,586 B, 216
  blocks needed of 1,230, 2,197 / 2,198 B spare. print_sheets.PIN:
  apy_lines 28, C 32, last_data_line 60, alphabet_line 2, blocks_needed
  216. The print build/sheets/print-2026-11-06.pdf, sha256 `73c39a6d…`,
  8,422,177 B, 6 pages, byte-identical on two builds; qr-a (a.py 814 B,
  20-L mask 5) and qr-d (the 32 data lines, 2,104 B, 34-L mask 1) decode
  byte-equal at 600 and 150 dpi. The five reader lanes (A, B, S, C, D)
  and the four pytest files (23 passed) green. On paper: not yet.
- R2-FORMAT v2, 2026-11-06 (STAGE2-REVAMP-2026-11-05.md, "The landing,
  2026-11-06", step A; build/stage2-revamp/landA/): both pages of that
  day's c.py's payload verify (615 of 615 blocks a page, the 1,230
  offsets pairwise coprime); 20 of 20 random sets of 217 blocks close and
  20 of 20 sets of 216 write nothing; the measured reader closes each page
  and each half of a page alone and the two top-left quarters pooled (246
  and 263 blocks), a quarter alone (123 blocks) writes nothing; c.py equals
  b.py[:S2] + stage3/c.py byte for byte every time. On paper: not yet.
- The stage-3 revamp, 2026-11-03 (bootstrap/STAGE3-REVAMP-2026-11-03.md
  cards 5.3 to 5.6; build/stage3-revamp/cards/REPORT.md): b.py's tail is
  `if n:` / `c=open('b.py','rb').read()` / `o=d(int.from_bytes(g),c)` /
  `open('c.py','wb').write(c[:S2]+o)`; the B2 assert and token gone, the
  N2 token gone; S2 3,944 in both cases, baked by make_typed and checked
  by check_slice; the reader 3,918 B (from 3,935), b.py 4,463 B. A wrong
  primer (b.py re-saved with CRLF) no longer stops at an assert: the c.py
  written did not compile (stage1/e2e.py's negative), and since the
  estimate's c.py of 2026-11-04 the decode under the lower CRLF b.py never
  ended. Ruled 2026-11-04: a b.py re-saved by an editor is "not our problem
  to solve"; the negative left stage1/e2e.py's gate on 2026-11-05. The R2
  payload since then: 5,685 B on 2 pages, 4,923 B spare, and since round 2
  of 2026-11-05 5,548 B, 5,060 B spare (the stage-4
  section below).
- At both convergences (CONVERGENCE-2026-10-23.md, -23b.md): 138 counted
  lines, 3,786 characters, longest 69; N2 24176 / B2 3810813523 baked at
  the re-run's fixed point; the re-run's search winner was not taken
  (ruling (a): the upper case did not fall).
- The typed text: 138 counted lines, 3,781 characters, longest 69, with
  the grey padding of ruling 59 (changeset/RESULTS-2026-10-22.md §20,
  2026-10-23; 140 / 3,812 at §19 (A)); its long form 813 lines, identity
  test A to D PASS (§20).
- Reads identical, call for call, to the ruled text of ruling 52 on 129
  captures, through the composite, the progress line and the literal `@`
  (§17, §18, §19); with the grey padding identical call for call on 127 of
  129 captures and 191 of 199 break frames, the finder's threshold
  byte-identical on all, no chunk lost, the ten differences §19's (§20);
  acceptance sets A to I pass, set I's slot pass 170 of 172, the margin 8
  of 9, damage frames alone 16 of 16; the four phone photos of 2026-10-20
  close in both pools (§20).
- The typed reader's floor for a whole page, as measured on the 10-20 diet
  reader: 2 samples per module at blur σ 0.45, or 1.5 at σ 0.4
  (RECORD-2026-10-20.md, ruling 15's note). For the reader after the change
  set, the envelope edge at 1.5 samples per module and σ 0.40 closes in no
  text (the change-set section of RECORD-2026-10-20.md; changeset/RESULTS
  §11).
- v1's page: narrowest straight strip 46.30 mm at any angle, blot radius
  80 mm (ruling 19); any one page may be lost from a two-page payload on,
  any two from three (ruling 29).
- On paper, 2026-10-20: three R2 leaves photographed with a phone camera,
  two turned 90°, one in two halves; either half closes with the other two
  leaves; the output byte-identical to the bundle (PAPER-2026-10-20.md).
- On paper, 2026-10-23 and 2026-10-26: b.py read the two R2 pages of the v2
  and v3 prints from 300 dpi grey scans and wrote c.py byte-exact (typed3's
  c.py b4f7de22…; PAPER-2026-10-26.md, docs/EXPERIMENT-LOG.md).
- On paper, 2026-11-07 (typed-11-06, the stage-1 round's print d856c9fe…):
  b.py closed c.py (17,988 B, byte-equal to the chain's) from any one of
  four 12-Mpixel phone JPEGs of the bullseye pages, three of page 1 and one
  of page 2, djpeg to P5; the three runs in the transcript held 284, 320 and
  612 blocks against 219 needed (experiments/047's appendix,
  docs/EXPERIMENT-LOG.md).

Build and test (from the worktree root, env/bin/python):

    env/bin/python bootstrap/r2reader/count_reader.py bootstrap/r2reader/reader_lite_v1.py
    env/bin/python bootstrap/r2reader/test_reader_identity.py   # about 1 min
    env/bin/python bootstrap/r2/test_gen_v1.py                  # the generator's checks
    env/bin/python bootstrap/r2reader/gen_reader_lite.py --check  # b.py equals TEMPLATE's render

The acceptance sets are r2reader/diet/w4_sets.py (`make`, `run NAME`,
`table`), run as the chain runs readers by r2reader/diet/w4_harness.py; the
change set's kept entry points wrap them: changeset/run_sets_cv.py,
sets_cmp_at.py, claims_cv.py (call for call; env CV_PRE/CV_CAND/CV_NAMES),
time_pair.py, reroll_template_cv.py, run_search_cv.py and apply_cv.py; the
arms are at the tag (bootstrap-pre-thinning-2026-10-23). size_stage1.py
(the typed totals under the stage-1 primer of 2026-10-22), broken since
the Inputs object of 2026-11-08, left for the attic on 2026-11-09
(ARCHIVE-INDEX-2026-11-09.md). Since 2026-11-06 the reader is changed
in TEMPLATE, then gen_reader_lite.py and gen_reader_long.py, then the
identity test (until then the typed text was edited and the template
re-rolled by changeset/reroll_template_cv.py; r2reader/NOTES.md).
w4_harness.parse and a few record instruments still read the older
progress words (§18, "Collateral edits").

Record: r2reader/NOTES.md, r2reader/changeset/RESULTS-2026-10-22.md §1 to
§20, R2-FORMAT.md; rulings 1 to 23, 29, 45 to 56, 58 and 59 of
RECORD-2026-10-20.md.

## Stage 4: the archive pages, read by c.py (bootstrap/stage3/)

What it is: c.py, written by b.py at stage 3, is a pure-Python receiver with
no imports for one holo row, c3-k-r0547-p100 at source fraction 0.5 (rulings
24 and 36; FORMAT_ID `holo/v2/1i200-k-r0547-p100-v1@35x24`, which since
card 5.11 c.py no longer carries: the row's keys and constants are written
as values and the LDPC checks replayed from the construction draw). Since the
stage-3 revamp of 2026-11-03 (bootstrap/STAGE3-REVAMP-2026-11-03.md cards
5.2 to 5.6, converged once, 5.9; stage3/README.md) it reads flatbed scans
of the two stage-4 pages (bootstrap/stage4/), closes their one volume (the
first metadata word fixes it, tiles of another word are dropped; counted
until card 5.11), checks the SHA-256 and prints the size and SHA-256 line, takes
the payload apart (1 byte n, the n cm2 orders, the 2-byte length L, the L
bytes decoded cold at those orders into d.py, the rest d.ata), writes d.py
and d.ata, prints `d.py and d.ata written; next: python3 d.py FOLDER`, and
stops. It runs with b.py's slice b.py[:S2] in front, which provides d, the
zero-state cm2 decoder (and until 2026-11-05 b, the CRC-32; c.py bound
neither). Since 2026-11-05 c.py depends on d() alone: it carries crc32(),
b.py's b() copied (the owner's order of that day); b.py's own CRC went
with the stage-2 revamp (R2-FORMAT v2, 2026-11-06). The archive
layer (the `R3A1` container, strong2, the ustar unpacker), payload.bin and
the table CRC are gone (ruling 61 amended 2026-11-03: stage 4 relies on
nothing inside c.py); c.py carries nothing of stage 4. Since card 5.8
(2026-11-04) it asks for the scan file alone and finds the cell pitch in
the image: a ladder of trial pitches, 1.4 to 12.08 px a cell, walked
outward from the page's edge estimate (since the day's second build; in
the morning's, ranked by its lock's coarse sweep at the page's centre),
with the quick refusal; the dpi and its retry are gone. While a page is
read it prints the estimate, each rung that placed nothing and the lattice
found, and after it a map of the tiles of every page held. Since card 5.11
(landed 2026-11-04, converged 2026-11-05; stage3/LANDING-2026-11-04.md)
each tile is placed by the local lattice fitted over its placed neighbours
within two tiles, the page's lattice where no such fit exists, and a tile
that fails to decode is placed once more from the other lattice and
decoded again, once; a dot is printed for every 20 tiles decoded.

The payload of the stage-4 pages (2026-11-01/02, bootstrap/stage4/, its
README): d.py, a preamble that carries its own decoder and unpacker, and
d.ata, the packed tree of holo3's receiver and the analyzer at
paper-store-rel 9c906f86 (release 1; since 2026-12-01 release 2, see
"The release (what stage 4 yields)" below), as 2 pages of
the same row; built, packed,
qualified by simulated scans through holo3 and headed by
stage4/sheets_d.py. The payload's header names the cm2 orders d.py was
packed at (the owner's ruling of 2026-11-03: 1 byte n, the n orders, then
the 2-byte length of the cm2 block, d.py through cm2 cold, d.ata); the
orders are the winner of stage4/orders_d.py on d.py's text. c.py's side,
writing the two files from that payload, is built (2026-11-03); stage 4's
pack_d.py chain_dec() and unit_d.py follow the zero-state decoder since
18251640.

Files (live): stage3/c_readable.py (the source of record, ruling 57,
55,489 B since 2026-11-05 evening, the CRC-32 into c.py; 54,517 B at card
5.11's landing), stage3/c.py (generated, never edited),
stage3/make_c.py, stage3/anchor/c_readable-32be3e1b.py (the provenance's
anchor since 2026-11-03), stage3/anchor/c_readable-aa1c75f8.py (the frozen
(g0)) and stage3/anchor/c_readable-pin.py (the pin (g), since 2026-11-05),
stage3/sizes_c.py, stage3/unit_c.py, stage3/e2e_c.py, stage3/lab/,
stage3/seeds/ (make_c's past texts, since 2026-11-06 night),
stage3/LANDING-2026-11-04.md (the record of card 5.11's landing). The
record it descends from: r3/receiver.py and r3/arch/receiver_arch.py
(2026-10-20).

<!-- run-section: readme-stage3 -->
Current values (generated by bootstrap/run_sections.py from the records of build/print/current/ and build/; not edited by hand):

- make_c: 20,051 s on 4 workers, 9 starts, 64 passes each; ideal bytes at the end 5,462.9 to 5,505.8
- c.py 15,262 B, 368 lines, sha256 `8a35bc6a09cf3744…`, CRC-32 3168888508, 81.2 bits under the tree's c.py
- through cm2: 5,464 / 5,464 B, 211 / 211 blocks needed of the 1,230 on the 2 R2 pages (615 a page), 2,320 / 2,320 B spare of 7,784
<!-- /run-section -->

Measured (stage3/RESULTS-2026-10-22.md §6 unless noted):
- make_c's full search under the extreme run's b.py, the round of
  2026-12-01, 00:42 to 06:16 (commit 7be2248d; build/stage3/make_c.json,
  run in a throwaway clone under build/extreme/): every start, nine
  (fresh, the tree's c.py d0a6f4af83a28762 and seven seeds), 12 sweeps,
  passes capped at 64, two starts at a time with four workers each
  (`--start-jobs 2 --workers 4`), 20,051 s; every start ended on a pass
  that changed nothing, the ends 5,462.9 to 5,505.8 B ideal. The kept
  start is the seed fe019f32f7951661, seven passes, 45,376.0 to 43,703.6
  ideal bits. c.py 15,262 B, 368 lines, sha256 `8a35bc6a09cf3744…`,
  CRC-32 3168888508, 81.2 bits
  (10.2 B) under the c.py of before, d0a6f4af83a28762, which prices at
  43,784.8 bits under the
  same b.py and needs 5,474 B and 212 blocks; through cm2 5,464 / 5,464 B,
  211 / 211 blocks needed of the 1,230 on the 2 R2 pages (615 a page),
  2,320 / 2,320 B spare of 7,784. The two stage 1-2 states with the typed
  total 2,684, lap 1's and the committed one (the owner, 2026-12-01:
  "simply find out which of the two is shorter in the end."): the same
  search under lap 1's b.py 9be2c392fd5ed66b, in a second clone, two
  starts at a time with two workers each, 21,722 s, kept the same start
  and ended on the same c.py byte for byte, at 43,703.2 ideal bits
  (build/extreme/measurements/2497-s3A/stage3/make_c.json); the two are
  equal in the end, and the committed state stays. A start from the new
  c.py's names carried onto a fresh pipeline (43,771.8 bits at its
  start), 8 workers, 716 s, ended at 43,759.8 bits, 56.3 bits (7.0 B)
  worse, so c.py 8a35bc6a09cf3744 stays
  (build/extreme/measurements/wt-tree-confirm/make_c.json). The order
  checks (the owner, 2026-11-30: "we'll also check the correct / optimal
  orders for b and c. they are likely to be the same again, withhin
  acceptable boundarys of 1-2 bullseye cells."): the shared tuple
  (0,1,2,3,4,6), its order and its spelling (*range(5),6) win again at
  2,684 typed; orders of c.py's own cost 14 typed characters for 6 B
  ([0,1,2,3,5,7,18] spelled as a list, 2,698 typed, 5,458 B) and 15 for
  7 B ((0,1,2,3,5,7,18), 2,699 typed, 5,457 B), 211 blocks either way, so
  not taken (build/extreme/measurements/2497-s3-final/orders/search.json).
  Against the new stage 4: unit_c ALL OK, e2e_c free upper and lower exit
  0 (build/extreme/logs/r2-stage3-unit_c.log, r2-stage3-gates.log).
- make_c's seeded search under the all-out run's b.py, 2026-11-08 02:16
  to 10:48 (stage3/README.md, STAGE1-REVAMP-2026-11-06.md "The all-out
  run, 2026-11-08"): 30,706 s on 8 workers, seven starts (fresh, the
  tree's c.py and five seeds), three passes each; the ends 5,466.5 to
  5,495.9 B ideal; the kept descent fe019f32's, the fourth-best start
  (5,657.2 B ideal). c.py 15,257 B, 368 lines, sha256
  `721b184e2a8ec223…`, CRC-32 3154591661, 201.8 bits under the tree's
  c.py; through cm2 5,467 / 5,466 B, 211 / 211 of the 1,230 R2 v2
  blocks, 2,317 / 2,318 B to spare. The order scan keeps the chain's
  tuple (the exact optimum 3 B under).
- make_c's seeded search under the stage-1 round's b.py, 2026-11-06 22:42
  to 2026-11-07 05:53 (07615123, c442f916; stage3/README.md,
  STAGE1-REVAMP-2026-11-06.md "c.py from the seeded search"): make_c
  starts fresh, from the tree's c.py and from every past c.py in
  stage3/seeds/, sweeps each to convergence with swap moves over three
  passes, and writes the smallest when it beats the tree's. 25,903 s on 8
  workers, six starts; the kept descent ba241062's, the worst start
  (5,956.0 B ideal) and the best end (5,468.9). c.py 15,279 B, 367 lines,
  sha256 `3a89c7115d438440…`, CRC-32 262886750; through cm2 5,470 / 5,472
  B, 211 / 212 of the 1,230 R2 v2 blocks, 2,314 / 2,312 B to spare. The
  finding of the bullet below is resolved: the inherited text's descent
  ended at 5,471.1 B, the tree's at 5,502.4.
- make_c's fixed point under the stage-1 round's b.py, 2026-11-06 evening
  (7ff6b74d; stage3/README.md): c.py 14,930 B, 369 lines, sha256
  `6a3920200066bc1b…`, CRC-32 1522083417; the first run 1,460 s on 8
  workers, the second 731 s giving it back byte for byte; through cm2
  5,656 / 5,659 B, 219 of the 1,230 R2 v2 blocks, 2,128 / 2,125 B to
  spare. The inherited c.py of the bullet below codes to 5,601 B (217
  blocks) under the same b.py, 55 B less; the choice between them is the
  owner's, nothing changed.
- The CRC-32 into c.py, 2026-11-05, evening (stage3/LANDING-2026-11-04.md,
  "The CRC-32 into c.py"): c_readable.py carries crc32(), b.py's b()
  copied, so c.py takes d alone from b.py's slice. c.py 15,262 B, 367
  lines, sha256 `7173700249b61b66…`, CRC-32 534424287 (make_c run once
  2026-11-06 under the stage-2 round's final b.py, 1,342 s; the fixed
  point deferred to the stage-1 round); through cm2 5,587 / 5,586 B, 216
  of the 1,230 R2 v2 blocks, 2,197 / 2,198 B to spare; the chain build,
  its pages and the print rebuilt on it (print-2026-11-06.pdf). On
  2026-11-05 evening: c.py 15,253 B, 368 lines, sha256
  `fe019f32f7951661…`, CRC-32 1393830236, from c_readable.py 55,489 B
  (`b17c7f1a72ebfa42…`); through cm2 5,583 / 5,582 B = 2 R2 v1 pages (215
  chunks) with 5,025 / 5,026 B to spare (+35 / +34 B coded); make_c.py's
  fixed point in two runs.
- Round 2, 2026-11-05 (stage3/LANDING-2026-11-04.md, last section): the
  'big' arguments gone, the appends as `+= [v]`, `raise Exception`, every
  def positional-only, make_c's M4 on the module names. c.py 15,147 B,
  362 lines, sha256 `2730f9824cc45aef…`, CRC-32 2846775028, from
  c_readable.py 55,012 B (`cf4237288612c8cf…`); through cm2 5,548 / 5,548
  B = 2 R2 pages (214 chunks) with 5,060 / 5,060 B to spare (-137 B
  coded); make_c.py's fixed point in one run of 635 s; arch upper closes
  with d.py restoring the tree byte for byte, arch40 lower closes.
- The shape pass landed and converged, 2026-11-04 and 05
  (STAGE3-REVAMP-2026-11-03.md card 5.11, "Landed and converged
  2026-11-05"; stage3/LANDING-2026-11-04.md; build/stage3-revamp/landing/,
  stage3/README.md). c.py 15,462 B, 364 lines, no import, sha256
  `ba2410628294b73c…`, CRC-32 1816185792, from c_readable.py 54,517 B
  (`015da63f977add48…`); through cm2 5,685 / 5,685 B = 2 R2 pages (219
  chunks) with 4,923 / 4,923 B to spare (from 9,197 / 9,193 and 1,411 /
  1,415: the rulings, the local lattice and its retry generated at 6,027,
  the dots +8, two rename sweeps −53, the hand pass −158, the small
  respellings −139); b.py and the typed totals unchanged; make_c.py's fixed
  point in one run of 495 s. The end to end with d.py: arch upper closes on
  one page in 38 s, arch40 lower on two in 125 s, free upper on one of its
  five files in 63 s, d.py restoring the tree byte for byte each time
  (walls under load). c.py and c_readable.py read the 29 flat images and
  12 renders identically; of 146 pitch and distortion images 90 close from
  page 1, every placed tile of the 38 partial pages certifies, 18 whole
  pages do not close (300 dpi, three heavy blurs, rotations of 15 degrees
  and more, the strongest keystone and noisy warps). Against the committed
  source fed its dpi, the flat set's certified sets are equal on 26 of 29
  images, supersets on d-01-600 and d-05-600, and on 03-c-300 (300 dpi)
  801 against 720 with 11 of the old tiles not among them; no symbol
  differs on a common tile. The print PDF was made the same morning, the
  QR codes remade first (the stages 1-2 bullet above).
- The free-form resolution, 2026-11-04 (STAGE3-REVAMP-2026-11-03.md card
  5.8, "Built 2026-11-04" and "Built 2026-11-04, the estimate in front, the
  tile map and the progress lines"; build/stage3-revamp/ladder/ and
  estimate/, stage3/README.md). Since the second build: c.py 22,265 B, 433
  lines, no import, sha256 `0fed152fa7fe6ce5…`, CRC-32 493960047, from
  c_readable.py 59,114 B; through cm2 9,197 / 9,193 B = 2 R2 pages (354
  chunks) with 1,411 / 1,415 B to spare (+544 / +543: the edge estimate and
  the outward walk, the progress lines and the tile map; hand price 9,255 /
  9,252); b.py and the typed totals unchanged; make_c.py's fixed point in
  350 s. Read without a dpi, 25 test images (nine real flatbed scans, 16
  renders) place and certify as with the morning's ladder, on exactly the 21
  where the reader given the true dpi certified, and print c's real 300 dpi
  scan reads (762 certified, 720 before); the estimate costs 0.14 s where
  the ranking cost about 33 s, a clean page 35 to 57 s (67 to 87 s with the
  ranking); where the estimate is wrong, twice the pitch on the four 300 dpi
  images, far off or absent on the two blurs and the area-averaged 400 dpi
  render, the walk costs up to 18 rungs and 285 s. The end to end: arch upper closes in 41 s
  (72 s with the ranking, 39 s with the dpi), arch40 lower in 75 s (140,
  76), the free variant (600 and 1,200 dpi, halves and a quarter of a page)
  in 42 s (104); the tree byte for byte each time. The chain's lower end to
  end hung on its CRLF check: the zero-state decoder under a CRLF-saved
  lower b.py never reaches zero on the new block (ruled 2026-11-04 not
  ours to solve; the negative left the gate on 2026-11-05). The morning's ladder,
  ranked by the sweep: c.py 20,802 B (`0ca38dfda593c979…`), 8,653 / 8,650 B,
  1,955 / 1,958 B spare (−40 / −42). The print's PDF is not rebuilt.
- The stage-3 revamp, 2026-11-03 (build/stage3-revamp/cards/REPORT.md,
  stage3/README.md "The revamp of 2026-11-03, measured"): c.py 20,992 B,
  402 lines, no import, sha256 `ffbeb888e356c877…`, CRC-32 1026237967,
  from c_readable.py 52,725 B; through cm2 8,693 / 8,692 B under the
  chain's upper / lower b.py = 2 R2 pages with 1,915 / 1,916 B to spare
  (from 475 / 478; the archive layer −1,178, the CRC and decoder from b.py
  −35 / −34, the zero-state decoder, the parser and the one volume −227 /
  −226); make_c.py at the fixed point gives c.py back byte for byte in
  279 s. On the stage-4 arch scans one page (page 1, 772 certified of K
  766) closes the volume; the second page is never read. The end to end
  on the stage-4 sheets of record, c.py with the chain's slice, d.py run
  and the tree compared: arch with the upper slice: c.py closes on one page in 39 s (d.py and d.ata byte-exact), d.py restores the 134-file, 1,799,767 B tree byte for byte in 431 s; arch40 with the lower slice: two pages, 76 s, then d.py 429 s, the tree byte-exact (build/stage3/e2e/result_c_arch_upper.json, result_c_arch40_lower.json). The print of record is not regenerated.
- Before the revamp: c.py 24,176 B, 476 lines, sha256 `b4f7de22…`, CRC-32 3810813523, at the
  re-run convergence's fixed point (CONVERGENCE-2026-10-23b.md; make_c.py's
  two-cycle rule (d')): 10,130 / 10,133 B through cm2 = 2 R2 pages with
  478 / 475 B to spare, 390 chunks; T1 byte-exact at 8 / 13 scans (arch /
  arch40), page 03's six real scans 840 / 840 each.
- History: c.py 23,793 B, 460 lines, no import (stage3/README.md); 9,951 / 9,956 B
  through cm2 = 2 R2 pages with 657 / 652 B to spare under the b.py of
  a9826d37; under today's b.py 9,966 / 9,971 B, 642 / 637 B to spare
  (changeset/RESULTS-2026-10-22.md §20, part 2).
- The volume of the record's tree, made by holo's generator at the r0547
  row: 1,648,660 B, K/N 0.497, 15 pages (§3). From 1,200-dpi simulated
  scans pooled in shuffled order, c.py restores 321 of 321 files
  byte-exact: 8 pages to close, 1,141 s; with 40 % of every page's tiles
  blanked, 13 pages, 1,382 s. holo's own receiver VERIFIED the same volume
  (§3, 6,262 certificates).
- On paper, 2026-10-26: from 600 dpi grey pixma scans of the printed pages
  c.py closed the volume on the first eight (840/832, 840/840, 840/806,
  840/774, 839/802, 840/829, 840/840, 839/541 placed / certified; 6,264
  symbols of 6,260, page 8 decoded only until the count was met), every
  page `turn 180`, the dpi fallback firing once, a page fed twice changing
  nothing; payload.bin sha-equal to the container, 321 files unpacked
  (PAPER-2026-10-26.md). 300 dpi cannot read this row (1.5 px per cell).
- On paper, 2026-11-05: c_new.py (b.py's slice + the landed c_readable.py,
  card 5.11) closed the d.py + d.ata volume, 766 / 766, 201,522 B sha256
  3f96e581…, from eight phone-camera DNG pictures of the stage-4 sheet through the
  owner's scripts/dng2tiff.py; d.py restored 134 files (docs/EXPERIMENT-LOG.md). The
  first close of the chain from phone pictures.
- On paper, 2026-11-07 (typed-11-06): c.py closed the same volume from two
  50-Mpixel pictures with flash, one of each stage-4 sheet; page 0 alone
  placed 832 of 840 tiles and certified 740 of 766 symbols, page 1
  completed it; d.py and d.ata byte-equal to build/stage4's, d.py unpacked
  134 files byte-equal to the stage-4 tree (experiments/047's appendix,
  docs/EXPERIMENT-LOG.md).
- Per scanned page about 3 s to find the lattice, 4 s to place, 31 s to
  decode; the archive decode about 13 minutes and 1.4 GB on T1
  (stage3/README.md).
- With c.py as the R2 content the stage1/ chain (stages 1 and 2) passes end
  to end in both cases (§6).

Build and test (from the worktree root; stage3/README.md has the full
list; the fifteen-page T1 stand-in retired from the end to end, ruled
2026-11-03):

    env/bin/python bootstrap/stage1/chain_v2.py build                   # since 2026-11-08: make + pages, both cases, into build/sheets/stage1; since that night then make_qr into its qr/ (since 2026-11-09 never stage1/qr/)
    env/bin/python bootstrap/stage1/chain_v2.py e2e upper --out bootstrap/build/sheets/stage1   # and lower; and identity
    env/bin/python bootstrap/stage3/make_c.py --workers 8     # a stderr note on the minifier's calibration while build/r3/arch/forms_arch/ is missing (2026-11-08)
    env/bin/python bootstrap/stage3/make_c.py --starts fresh,tree,seeds --sweeps 12 --passes 64 --start-jobs 2 --workers 4   # since 2026-12-01 (37ed6645): --start-jobs N runs the starts N at a time, each in a process of its own; the full search of 2026-12-01, 20,051 s
    env/bin/python bootstrap/stage3/make_c.py --provenance    # seconds; the same flag while that folder is missing
    env/bin/python bootstrap/stage3/make_c.py --repin-anchor  # after an edit of c_readable.py
    env/bin/python bootstrap/stage3/unit_c.py                 # prefix / unbound / synthetic / stage4; --readable PATH for the readable alone
    env/bin/python bootstrap/stage3/e2e_c.py run arch --case upper     # and run arch40 --case lower; about 40-125 s for c.py, 431-705 s for d.py
    env/bin/python bootstrap/stage3/e2e_c.py run free --case upper     # card 5.8: scans at 600 and 1,200 dpi, halves and a quarter, no dpi given

Record: stage3/README.md, stage3/LANDING-2026-11-04.md, stage3/RESULTS-2026-10-22.md, r3/README.md,
r3/arch/README.md, r3/AGING-2026-10-20.md; rulings 24 to 28, 36, 37, 57 and
61 to 68 of RECORD-2026-10-20.md. The deep review of c_readable.py as a
distillation of holo's K receiver closed 2026-10-23 (7b7c17f0,
stage3/review/); its gaps ruled (ruling 63) and repaired (8affb97b,
da0cd032).

## The release (what stage 4 yields)

What it is: the paper-store tree that c.py restored until 2026-11-03 (since
then d.py restores it from d.ata, stage4/README.md), which "then magically
has all imports available" (ruling 40, RECORD-2026-10-20.md:970); holo3
needs numpy, scipy, pillow and cryptography, which the tree does not carry
(same ruling). The tree itself is to be ruled; for now think paper/src
(ruling 41). The release moves independently of the frozen bootstrap: its
volume hash is to go into stage 0 as printed text (ruling 39, a decision;
the Plate is deferred and no leaf carries it yet) and nothing of it is
baked into stages 1 to 3 (same ruling).

The record's tree T1 = `src/holo/**/*.py` + `docs/**/*.md` (not
docs/archive/) + CLAUDE.md at commit 2115a595, 321 files, 9.28 MB, packed
to 1,648,648 B by strong2 = 15 archive pages (ruling 28); bootstrap/
itself is not in it (ruling 41). At HEAD 4a4b2f4d 67 files of that
selection differ (37 modified, 30 added). Printed and read on paper
2026-10-26 (above). Build: `stage3/e2e_c.py volume` made the volume with
holo's generator, until the T1 stand-in retired from stage 3's end to end
(2026-11-03).

THE GAPS, found on paper 2026-10-26 (FINDINGS.md §16): NEW, the selection
takes no non-.py file under src/holo, so the twelve LDPC code tables (JSON)
are missing and the archived holo3 dies at import; NEW, c.py writes flat
names and nothing on the sheets or in the archive restores the tree; KNOWN
(ruling 40: holo3's imports are not in the tree) and met in practice on
10-26, the archive carries no requirements file; the receiver's normative docs (src/holo/receiver/docs/) are not
in it. The fix is a selection law for the release tree plus a requirements
file inside the archive: a new container and new stage-4 pages, stages 1-3
untouched (ruling 39). The selection is the owner's ruling (docs/TODO.md).

Since 2026-11-02 (bootstrap/stage4/README.md): the tree rule d.ata-2026-11-02,
from the owner's rulings of 2026-10-30 and 2026-11-01, carries the LDPC
tables, requirements.txt and the paths, and d.py is the self-unpacker. The
gaps above describe the printed T1 of 2026-10-26. Stage 4 relies on nothing
inside c.py (the owner, 2026-11-02; stage4/README.md). Since 2026-11-30
the rule is d.ata-2026-11-30: of the analyzer only the files its commands
ladder, export-facts, union-base, close and merge-facts need (the owner;
stage4/README.md). Since 2026-12-01 the tree is cut from release 2, and
the pages of stages 4 and 5 name the release's commit by its first 8 hex,
read from git when they are built (The release, above; on 2026-12-01 from
bootstrap/release.json, commit 0e167372).

<!-- run-section: readme-stage4 -->
Current values (generated by bootstrap/run_sections.py from the records of build/print/current/ and build/; not edited by hand):

- the orders (0,1,2,3,5,8,12,16); d.py 13,004 B, 3,917 B through cm2; d.ata 197,393 B
- the payload 201,321 B, sha256 `cd3f4290c7963dc0…`, 2 pages, 15,664 B under the 2-page line
<!-- /run-section -->

Since 2026-12-01 (stage4/README.md, State 2026-12-01): stage 4 of the run
of 2026-12-01, built by `e2e_d.py all --fresh --date 2026-12-01
--workers 8`, 07:18 to 07:33 (build/extreme/logs/r2-stage4.log), on the
owner's order of 2026-12-01:
"once 1-3 is done, run 4-5, with the analyzer light (which should now be
easy) for stage 4." The tree under the rule d.ata-2026-11-30: 142 files,
1,788,147 B written, 952,745 B of prose removed. The orders
(0,1,2,3,5,8,12,16) by the search, 23.7 s; d.py 13,004 B, 295 lines,
sha256 `d54c9fe4de4262f5…`, 3,917 B through cm2 under the counting rule
2497 (the same d.py at the same orders was 3,905 B under 1142, the build
of 2026-11-09);
d.ata 197,393 B (the stream 1,740,930 B in 136 files, CRC-32 4a3ff770);
the payload 201,321 B = 11 + 3,917 + 197,393, sha256
`cd3f4290c7963dc0…`, 2 pages by the planner, 15,664 B under the 2-page
line of 216,985 B; the sheets dated 2026-12-01, 2 pages headed "BOOTSTRAP
RELEASE" and the first 8 hex of the release's commit as that run read it
from bootstrap/release.json (PDF sha256
`d314e9fac00f48eb…`), holo3 byte-exact on arch and arch40; unit_d ALL OK
in 81.2 s (build/extreme/logs/r2-stage4-unit_d.log). On 2026-12-02 stage 4
was made again on the clean tree at commit e723c6ef by the same command,
the release read from git through the public repository's clone, the same
export as on 2026-12-01, 22:59:59 to 23:14:46: exit 0, d.ata
39d66691e57d1578 and the payload `cd3f4290c7963dc0…`, the same bytes as
above, and, since its header names the same commit, the same PDF
(build/extreme/logs/refresh.log, r3-stage4.out;
build/stage4/stage4.json is that run's record). The trial in a release
checkout gave the same payload (The release, above). Not printed.

Since 2026-11-08 (stage4/README.md, State 2026-11-08): the payload
re-packed with the finder's readme in its words of 2026-11-07, at the
orders of the exhaustive search (0, 1, 2, 3, 5, 8, 12, 16, 35), which
the scan on d.py cold confirms: d.py 13,004 B, 3,904 B through cm2;
d.ata 197,901 B; the payload 201,817 B (from 201,522), sha256
acc3edcb5843…, 2 pages, 15,168 B under the 2-page line; holo3
byte-exact on both simulated variants. Not printed.

## The records

Files named by the dated records and absent from the tree are at tag
bootstrap-pre-thinning-2026-10-23 (b149721d): `git show
bootstrap-pre-thinning-2026-10-23:PATH`. The thinning of 2026-10-23 and
its full cut list: ARCHIVE-INDEX-2026-10-23.md. The control rebuild on an
empty build/: CONTROL-REBUILD-2026-10-23.md. The attic of 2026-11-09 (card
25 of PIPELINE-REVIEW-2026-11-08.md: eight retired or superseded files,
leaves.pdf out of the print set, the hand-made stage-5 jobs under the
gitignored build/stage5/print): ARCHIVE-INDEX-2026-11-09.md; the removed
files are in git history at the commits it names.

- RECORD.md: the index of rulings, one line each.
- RECORD-2026-10-18.md: the 10-18 panels' measured record and its six
  rulings (this was RECORD.md until 2026-10-23).
- RECORD-2026-10-19.md: rulings 1 to 15 of 10-19, the stopwatch, the
  rejected explorations, the outside reader's feedback.
- RECORD-2026-10-20.md: rulings 1 to 68 (2026-10-20 to 10-26) with their
  reasons and the dated sections.
- REVIEW-2026-10-18.md, REVIEW-2026-10-19.md, REVIEW-2026-10-20.md: every
  builder, refuter and checker report verbatim.
- PAPER-2026-10-20.md and experiments/047-bootstrap-typed-rung-first-paper-close.md:
  the first close on paper (stages 1-3, a stand-in content); 047's
  appendix of 2026-11-07: the loop closed to the release repository
  (typed-11-06, stages 1 to 4 typed and photographed; stage 5 printed,
  scanned at 1200 dpi, holo3 VERIFIED, e.py restored the tag's tree).
- PAPER-2026-10-26.md: the first complete close on paper (stages 1-4, v3),
  with every file's sha256; docs/EXPERIMENT-LOG.md: every physical run,
  one line each.
- CONVERGENCE-2026-10-23.md (superseded) and CONVERGENCE-2026-10-23b.md:
  the two convergences; CONTROL-REBUILD-2026-10-23.md: the control
  rebuild.
- STAGE3-REVAMP-2026-11-03.md: the stage-3 revamp's working document
  (c.py, cards 5.1 to 5.11, the owner's lines and rulings).
- stage3/LANDING-2026-11-04.md: the record of card 5.11's landing and
  convergence, round 2 and the CRC-32 into c.py (2026-11-04 to 05).
- STAGE2-REVAMP-2026-11-05.md: the stage-2 round's working document (the
  owner's lines and rulings, the linear code, step 1, the landing plan).
- r2/LANDING-2026-11-06.md: the stage-2 round's record (R2-FORMAT v2,
  TEMPLATE as b.py's source, the chain on v2, the minification, the print
  of 2026-11-06; 2026-11-05 to 06).
- STAGE1-REVAMP-2026-11-06.md: the stage-1 round's working document (the
  round, the seeded search, the generators prepared for the next run, the
  typed run typed-11-06, the rebase map, the all-out run of 2026-11-08;
  2026-11-06 to 08).
- SHEETS-REVIEW-2026-11-06.md: the owner's review of the stage-1 round's
  print (eight items, item 8 ruled; 2026-11-06).
- GENESIS.md: the chain's history by design space, the decoder's lineage
  and the Crinkler acknowledgement (2026-11-06).
- COOKBOOK.md: how to regenerate every artefact of the chain, stages 1 to
  5, at its smallest size and print it, from a checkout and nothing else,
  as it was run cold on the main checkout on 2026-11-09/10 (the owner's
  order of 2026-11-09): the prerequisites, the order of the round and why,
  every command as run with its numbers, what a cold operator would not
  know, what a round changes in the tree. The document for the next
  round.
- PIPELINE-REVIEW-2026-11-08.md: the in-depth review of the build pipeline
  (2026-11-08): the map of 22 tools, the 14 hand steps, 76 findings in five
  groups, a target shape, 25 cards with their gates. A working document
  for the owner's rulings when written, nothing streamlined then. Since
  2026-11-09 it is also the record of what landed: the rulings in its
  section 7, the four phases and the attic in sections 8 to 12; section
  12 closes the 25 cards.
- stage5/README.md, stage5/DESIGN.md, stage5/CONTAINER.md: stage 5, the
  release tag on paper (the experiment of 2026-11-06, its design and its
  container; the print and the close of 2026-11-07).
- FINDINGS.md: what the week measured, one section per finding.
- TYPED-STREAM.md (v3) and R2-FORMAT.md (v2, 2026-11-06; v1 in its
  history): the two specs.
- loader/: the print of record's chain (the 29-line a.py, its encoder
  and e2e; the refuters at the tag).
- record-2026-10-18/: the stage-0 panel records and size extracts, the
  three test texts, the cm1 and cmmix codecs, T4's derivation scripts.
- typed/: cm2 v2's decoder, encoder and known answers; the 10-18 checker,
  typist and finder simulation; since 2026-11-03 the cm2 scorer with long
  keys (cm2x.c, evx.py), the order pool reader, the order search and their
  verifier and fast test (typed/NOTES.md).
- r2/: the R2 page generator, camera simulator and placement design.
- r3/: the 2026-10-20 R3 monolith round, its archival layer and the ageing
  survey. It is also live library code, the 2026-10-20 round's:
  stage3/make_c.py imports r3/measure.py (the minifier) and loads
  r3/arch/make_arch.py; stage4's make_d.py, pack_d.py, unit_d.py and
  e2e_d.py put r3/arch/ on their path, and sheets_d.py loads
  r3/arch/e2e_arch.py and r3/make_test_volume.py.
- priorart/: the survey records and the Crinkler (crk_*) and ZPAQ (zp_*)
  ports (ruling 31).
- compressor-exploration/: the owner's parallel cloud session on cm2,
  cmmix and strong2 (rulings 32 and 33): the records (ASSESSMENT, LEVERS,
  four RESULTS); harness/cm2lab.py (used by stage1/search.py) and
  encoder-side/mono_final.py stay; the labs are at the tag. Nothing live
  reads mono_final.py since 2026-11-04: stage3/sizes_c.py's row of it was
  retired then (3d632706), and its docstring says so.
- r2reader/diet/: the 2026-10-20 ablation ladder's records and the
  acceptance harness (w4_sets, w4_harness, w4_ladder, w4_slots, w4_debug,
  w4_one, w4_env for the envelope frames, w4_lastpage as the provenance of
  set I's last page -- it reproduces it only with r2/gen.py at 1d309208 and
  run at HEAD overwrites the frozen build/w4/p2f4 --, build_rungs_v1.py); the rung copies at the tag (build_rungs_v1.py
  starts from the gitignored v1/r00_base.py, so it does not regenerate
  them on a clean checkout).
- r2reader/axes/: the unread up-left blocks traced to two one-sided
  tie-breaks (2026-10-22): the records and the up-left-bug instrument
  (instrument.py runs against git b544669e's reader; instrument_arms.py
  takes any text; run_all.py; measure.py, the paired driver, with the
  three fix arms its default reader set names, fix0, fix2 and fix2b);
  fix2s, the probe and run_arms at the tag.
- r2reader/ideation/: the 2026-10-22 ideation records (IDEAS,
  DIVERGENCE-d06, qr/README); the variants at the tag.
- r2reader/changeset/: the change set's record (RESULTS §1 to §20) and its
  instruments (the *_cv entry points and their layers, rw/, whose ev.py,
  names2.py and search2.py are shims for stage3/lab/'s since 2026-11-08,
  the one search module set, run_search_cv.py on run_search.py's loop;
  reader_nod_edits.py and reader_edits_both.py, the name maps of
  one_bull.py's two arms, and reader_nod.py and reader_both.py, the two
  arms' texts one_bull.py reads; run_search_nod.py and run_search_both.py
  (which searched those edit lists; retired on 2026-11-06) and rw/cm2h.c
  (the copy stage3/lab/cm2h.c replaced) left for the attic on 2026-11-09).
- format-round/: three bullseye variants in two renderings, measured and not
  adopted (ruling 55; 2026-10-22): the records, gen/gen_variant.py +
  gen/verify_variant.py, gen/bullseye_profiles.py (the MEASURED profiles of
  its README), the measure/ harness and the three reader ports it opens (reader/reader_v1_rw.py, reader_v2_rw.py, reader_v3_rw.py); the
  rest of reader/ at the tag.
- pages/: OCR-2026-10-21.md (the data leaf's typeface and alphabet by OCR), the
  leaf composer and renderer, the leaves of record.
- stage3/review/: the deep review of c_readable.py (2026-10-23, closed; ruling 63).
- stage5/PRINT-SIZE-2026-11-08.md: the size study of the three stage-5
  print jobs (2026-11-08 evening; instruments in stage5/lab/print-size-2026-11-08/):
  the measured encodings with a render gate, the record's answer on one RGB
  image for the M281's planes, four options, none applied.
- scripts/: the owner's stage 3-4 image helpers (commit 79a70ece):
  dng2tiff.py, jpg2tiff.py, tiffcommon.py, jpgbatch.sh, pngbatch.sh.

## Compressor shelf

One entry per codec family measured this week, kept in place beside its
record (no file moved, no header added: every primed size was taken with
the decoder file itself in the primer). Sizes are as the records state
them; where a family was not measured on the three test texts, the
figure the record has is given instead.

Test texts (record-2026-10-18/fixtures/): T1_8k.py, T2_16k.py, T3_32k.txt,
primer.txt (the primer of every primed row).
Benchmark driver: r3/arch/bench.py (unedited; every dec_/enc_ unz() pair
in r3/arch: strong, strong2, the cm1k24 and cmmix twins, the seven cm2
pairs gen_cm2fam.py writes; TREE may be a path, e.g. a fixture file).

- cm1: record-2026-10-18/cm1/cm1_dec.py, record-2026-10-18/cm1/cm1_enc.py.
  Run: `python cm1_enc.py [cm1_dec.py] IN OUT [PRIMER] [k]`.
  cm1 (2026-10-18): cmmix model family with bounded, checked tables (orders
  0-4, 7-byte ctx, word, line-above, match; three integer logistic mixers;
  carry-less 32-bit coder); decode(src, n, primer, k), k = table bits; --kav
  self-test. Unprimed k=22: T1_8k 2,792 B, T3_32k 6,896 B, T2_16k not
  measured, T4 112,999 B (cm1/NOTES.md, results.jsonl). Primed (primer.txt +
  the decoder file): T1 2,504, T3 6,556 (NOTES.md:42). Arch twin k=24:
  r3/arch/dec_cm1k24.py, r3/arch/enc_cm1k24.py (`python
  bootstrap/r3/arch/bench.py cm1k24 T1|T2|PATH`): T1.tar 1,738,544 B
  (r3/arch/README.md:267).
- cmmix: record-2026-10-18/stage0-panel/cand/cmmix/dec.py,
  record-2026-10-18/stage0-panel/cand/cmmix/enc.py.
  Run, from that directory: `python enc.py [dec.py] IN OUT [PRIMER]`
  (default decoder: dec.py in the cwd, enc.py:52).
  cmmix (2026-10-18 stage-0 panel, 60-line budget): bitwise CM over orders
  0-4, hashed order 7, identifier, line-above and match contexts, three
  integer logistic mixers, carry-less 32-bit coder; decode(src, n, primer).
  Unprimed T1_8k 2,799 / T2_16k 4,513 / T3_32k 6,950 B (T4 114,762); primed
  2,542 / 4,203 / 6,629 (T4 114,177) (cand/cmmix/results.json;
  STAGE0-DECOMPRESSOR-MEMO.md:30). Arch twin: r3/arch/dec_cmmix.py,
  r3/arch/enc_cmmix.py (`python bootstrap/r3/arch/bench.py cmmix T1`):
  T1.tar 1,785,845 B (r3/arch/README.md:268).
- cm2 v1 (2026-10-18 range coder): typed/cm2_v1_dec.py, typed/cm2_v1_enc.py.
  Run: `python typed/cm2_v1_enc.py typed/cm2_v1_dec.py IN OUT [PRIMER...]`.
  cm2 v1: PAQ1-style count mixing, exact-key orders (0,1,2,3,4,6,8,12),
  lpaq1 carry-less coder; decode(s, n, primer). Unprimed T1_8k 2,884 /
  T2_16k 4,676 / T3_32k 7,257 B (T4 119,866); primed 2,633 / 4,372 / 6,914
  (T4 119,211) (stage0-panel/cand/cm2/NOTES.md:33, results.json; that copy
  is byte-identical to this file).
- cm2 v2 (2026-10-20 big-integer rANS; the chain decoder): typed/cm2_dec.py,
  typed/cm2_enc.py, typed/kat_v2.json.
  Run: `python typed/cm2_enc.py typed/cm2_dec.py IN OUT [PRIMER...]`.
  cm2 v2: cm2 counts with one big-integer rANS state (no clamp, window or
  renormalisation); the order tuple is data (stage1/template.py carries the
  same d). Since 2026-12-01 (commit 47e8b04d) its counts follow the
  counting rule 2497 (Stages 1 and 2 above), in a.py's decoder
  (stage1/template.py), the readers' copy, typed/cm2_enc.py and cm2_dec.py,
  both C scorers (typed/cm2x.c, stage3/lab/cm2h.c) and compressor-exploration/harness/cm2lab.py,
  with typed/kat_v2.json regenerated; the sizes and findings below were
  measured under the rule 1142. Not measured on the three test texts.
  Reader payload P1 1,292 B,
  bundle P2 4,855 B (typed/measure_v2-result.json, coder); decode quadratic
  in n. The order tuple of a text is searched, not guessed (2026-11-03):
  typed/orders_pool.py reads the useful pool off the text (the orders whose
  context repeats at one position in two hundred or more), typed/
  orders_search.py scores every ascending subset of it with orders 0..3
  fixed in ideal bits through typed/cm2x.c (exact counts, keys up to 64
  bytes, about a millisecond a tuple on c.py) and re-prices the best exactly;
  typed/verify_cm2x.py checks the scorer against stage3/lab/cm2h.c and the
  encoder; typed/test_cm2x.py is the fast lane. Found on 2026-11-03: the data
  sheet optimal at the chain's tuple in glyphs; c.py 10,121 B at
  (0,1,2,3,5,7,15,21,23) against 10,133 at the chain's; d.py 3,904 B at
  (0,1,2,3,5,8,12,16,35) against the header's 3,908 (STAGE3-REVAMP-2026-11-03.md
  card 5.7).
- cm2 arch family (the cm2 row of the archive-codec table): the generator
  r3/arch/gen_cm2fam.py and r3/arch/derive_cm2.py (its encoders' import).
  Run: `python bootstrap/r3/arch/gen_cm2fam.py` writes the seven
  dec_cm2*/enc_cm2* pairs ({x,h}{rc,rans,blk} and xrc1) into r3/arch/,
  untracked (the tracked copies are at the tag), then `python
  bootstrap/r3/arch/bench.py cm2xrc T1`. cm2 orders, exact dict, range
  coder: T1.tar 1,761,165 B, 16 archive pages, 8.7 min, 25 GB growing with
  n (r3/arch/README.md:269).
- strong: r3/arch/dec_strong.py, r3/arch/enc_strong.py.
  Run: `python bootstrap/r3/arch/bench.py strong T1|T2|PATH`.
  strong (arch candidate D): cm1 + word bigram + two APM/SSE stages, k=24,
  unz(z). Not measured on the three test texts. T1.tar 1,705,470 B, 16
  archive pages, 12.6 min (r3/arch/README.md:266).
- strong2 (the archive codec of record): r3/arch/dec_strong2.py,
  r3/arch/enc_strong2.py, r3/arch/derive.py.
  Run: `python bootstrap/r3/arch/bench.py strong2 T1|T2|PATH`.
  strong2 (D2): strong + match-length/order-2 weight-set selection, k=28,
  ~0.9 GB tables; its region is embedded in r3/arch/receiver_arch.py
  (provenance). Not measured on the three test texts. T1.tar 1,648,648 B, 15
  archive pages, 13.1 min, 1.36 GB (r3/arch/README.md:265).
- Crinkler port: priorart/crinkler/crk_dec.py, priorart/crinkler/crk_enc.py.
  Run: `python bootstrap/priorart/crinkler/crk_enc.py ... (numpy)`.
  Faithful Python transliteration of Crinkler 4k/1k (ALTERED VERSION, zlib
  licence text in priorart/crinkler/README.md, which stays beside it). Not
  measured on the three test texts. Typed payload 1,745 B at SLOW; 1 MB of
  T1 270,864 B vs strong2 245,555 (priorart/crinkler/README.md:111-112,
  315-324).
- Crinkler, the crkpy member: priorart/crinkler/dec_crkpy.py,
  priorart/crinkler/enc_crkpy.py, priorart/crinkler/fam.py.
  Run: `m, _ = enc_crkpy.search(data[:65536], rule='crksat',
  subsets=enc_crkpy.SUB8); z = enc_crkpy.compress(data, m)` (the crkpy-sat8
  set of the headline; enc() with its defaults searches rule 'crk' over
  SUB24 and gives another size; no CLI; numpy); dec_crkpy defines unz(z) in
  the r3/arch harness's shape. The record's T1 driver, bench_arch.py with
  common.py, is at the tag.
  Crinkler's 4k model optimised for Python (ALTERED VERSION, the same
  licence). Not measured on the three test texts. T1.tar 1,918,411 B with
  the best model set found (+16.4 % over strong2), 18 archive pages;
  67-92 µs/byte in 520-540 MB (priorart/crinkler/README.md:76-86).
- ZPAQ port: priorart/zpaq/zp_dec.py, priorart/zpaq/zp_enc.py,
  priorart/zpaq/zp_configs.py.
  Run: `zp_enc.compress(data, row) (no CLI)`.
  Pure-Python ZPAQ level-2 block decoder and encoder (from libzpaq 7.15,
  public domain). Not measured on the three test texts. T1.tar max.cfg
  1,629,544 B, ours3 1,582,375 B (-4.0 % vs strong2), 15 pages; +1 R2 page
  in the monolith (priorart/zpaq/README.md:20-37, 161-167).
- bwt (2026-10-18 stage-0 panel): record-2026-10-18/stage0-panel/cand/bwt/
  dec.py and enc.py. Run, from that directory: `python enc.py IN OUT
  [PRIMER...]`, `python dec.py COMPRESSED OUT N [PRIMER...]`.
  BWT with direct binary CM on its output (3-input logistic mixer,
  recent-symbol match), carry-less 32-bit coder, 39 lines. Unprimed T1_8k
  3,146 / T2_16k 5,186 / T3_32k 8,204 B (T4 135,179); primed 3,121 / 5,152
  / 8,188 (cand/bwt/results.json, NOTES.md). dec_mtf and dec_tiny at the
  tag.
- ppm (the same panel): cand/ppm/dec.py and enc.py. Run, from that
  directory: `python enc.py IN OUT [PRIMER...]` (--d32 serves dec32.py, at
  the tag). PPM over orders 6..0, exact-context dict, full and update
  exclusion, 64-bit multi-symbol range coder, 25 lines. Unprimed 3,092 /
  4,989 / 7,810 (T4 143,879); primed 2,896 / 4,768 / 7,574 (T4 143,711)
  (cand/ppm/results.json, NOTES.md:27).
- lzdict (the same panel): cand/lzdict/dec.py and enc.py. Run, from that
  directory: `python enc.py IN OUT [PRIMER...]`. LZ77 over a primed
  window, Elias-gamma integer trees, LZMA-style binary range coder, an
  optimal parse, 20 lines. Unprimed 3,263 / 5,400 / 8,545 (T4 152,459);
  primed 3,098 / 5,205 / 8,299 (T4 151,835) (cand/lzdict/results.json).
  dec_raw at the tag.

## Stage 5: the release tag on paper (bootstrap/stage5/, begun as an experiment on 2026-11-06, a stage of the chain's build since 2026-11-08)

<!-- run-section: readme-stage5 -->
Current values (generated by bootstrap/run_sections.py from the records of build/print/current/ and build/; not edited by hand):

- the tag release-2-export: commit a3f3340f, tree 5a7b8afc, 2,879 files, 64,038,146 B
- the payload, build/stage5/cm2-final/: e.py 40,615 B; payload.bin 11,371,008 B (ustar: e.py, e.ata), sha256 `ec6771b294396b9d…`
- the round trip: 2,879 files on 8 jobs, tree id OK
- c2-cmy-r0850@52x36 for hp-m281: 11 pages; print.pdf 77,802,421 B, sha256 `383fb90685b024f3…`; print-duplex.ps 160,220,391 B, sha256 `83d70481bc058d75…`; 11 of 11 pages pixel-exact
- c2-cmy8-r0775x0850x0700@52x36 for xerox-altalink-c8245: 8 pages; print.pdf 34,672,076 B, sha256 `fc7c5d6528480d08…`; print-duplex.ps 248,793,014 B, sha256 `ea86f5d73e87a837…`; 8 of 8 pages pixel-exact
- c2-k-r0850@52x36 for hp-m281: 21 pages; print.pdf 57,981,763 B, sha256 `23f7b7f5ebbe82a6…`; print-duplex.ps 166,239,494 B, sha256 `f2df9e1144a51833…`; 21 of 21 pages pixel-exact
<!-- /run-section -->

On 2026-12-01 (stage5/README.md, State 2026-12-01) stage 5 was built in
the run of that day (build/extreme/logs/r2-stage5-*.log): the tag export,
2,879 files, 64,038,146 B, 38 with the exec bit, 24 empty, tree id OK
(build/stage5/tag.json); the tag line of the block above names the commit
and tree of that run's export, a3f3340f and 5a7b8afc; the pack, 4,431.5 s on 8 jobs, e.ata 11,327,887
B, e.py 52,540 B before the strip, the primer 133 files of the stage-4
tree, 1,727,237 B (build/stage5/cm2/pack.json); the payload,
build/stage5/cm2-final/payload.bin, 11,371,008 B, sha256
`ec6771b294396b9d…`, an ustar of e.py, 40,615 B, and e.ata, 11,327,887 B
(finish.json);
the round trip on 8 jobs, e.py 4,209.8 s, 2,879 of 2,879 files,
64,038,146 B, 0 differences, tree id OK, git fsck clean, HEAD the
export's commit, tag release-2-export, shallow
(build/stage5/rt-cm2-final/rt.json). The three rows of that run,
rebuild_v2.py's default rows of that day, built into its print set
build/print/2026-12-01-0e167372, all on A4-6mm at q 0.7:
c2-cmy-r0850@52x36 for hp-m281, 11 pages, print.pdf 77,802,421 B, sha256
`383fb90685b024f3…`, print-duplex.ps 160,220,391 B, sha256
`83d70481bc058d75…`, 11 of 11 pages pixel-exact;
c2-cmy8-r0775x0850x0700@52x36 for xerox-altalink-c8245, 8 pages,
print.pdf 34,672,076 B, sha256 `fc7c5d6528480d08…`, print-duplex.ps
248,793,014 B, sha256 `ea86f5d73e87a837…`, 8 of 8 pages pixel-exact;
c2-k-r0850@52x36 for hp-m281, 21 pages, print.pdf 57,981,763 B, sha256
`23f7b7f5ebbe82a6…`, print-duplex.ps 166,239,494 B, sha256
`f2df9e1144a51833…`, 21 of 21 pages pixel-exact. The simulated round
trips through holo3 at 1200 dpi
(build/stage5/simulate/<key16>/simulate.json; render and decode wall
seconds, the receiver's peak RSS):
cmy VERIFIED in 8.7 s and 310.2 s at 15,111.0 MB, cmy8 VERIFIED in 9.7 s
and 1,015.5 s at 15,475.0 MB, K VERIFIED in 9.4 s and 808.2 s at
14,595.7 MB. Not printed.

The rows of release 2, rebuild_v2.py's rows of record (STAGE5_ROWS), all
at q 0.7 on A4-6mm: c2-cmy-r0850x0775@52x36 for hp-m281, the two streams
of the cmy family at r0850 and r0775, the lower rate on the stream that
reads worse on that printer; c2-cmy8-r0775x0775x0700@52x36 for
xerox-altalink-c8245, cyan and magenta at r0775 and yellow at r0700; and
c2-k-r0850@52x36 for hp-m281. The owner set them on 2026-12-02 (commit
e723c6ef): "CMY8: r0775 / r0775 / r0700, M down only", "CMY: take the
weaker stream done 1.", "K: leave as is." Against the rows of the run of
2026-12-01, magenta in the cmy8 row moved from r0850 to r0775, the plane
that failed in experiment 049 at a cell error no higher than cyan's, and
the cmy row's weaker stream, lo, from r0850 to r0775; the K row stayed.
For a payload of 11,371,008 B the planner gives the cmy row 11 pages, the
cmy8 row 8 and the K row 21, the same counts as for the rows of 2026-12-01
(commit e723c6ef). The pages, print files and simulated round trips above are of
the rows of 2026-12-01.

What it is: the whole of paper-store-rel at a release's export tag on
colour holo pages (since 2026-12-01 release-2-export, above; until then
tag release-1-export, commit
9c906f86, tree 27235d0d; 1,861 files, 51,037,462 B),
read by the finder's holo3 from the stage-4 tree and restored by e.py, a
stdlib-only Python 3.11+ program at the head of the payload: the tree byte
for byte (checked by its git tree id) and, for 3,487 B of payload
(release 1's figure, not measured for release 2), a `.git`
that makes it a shallow clone at the tag. The objective was the number of
pages. The payload is an ustar archive of e.py and e.ata (above for the
run of 2026-12-01); for release 1 9,703,936 B since 2026-11-07
(e.py, 40,558 B, and e.ata; until then 9,700,684 B, a 4-byte length, e.py
and e.ata, the framing the printed sheets carry; tar.xz -9e of release 1's
tree: 13,417,196 B, not measured for release 2): the text groups through the stage-4 context-mixing
model with a prose and a JSON variant, the Python primed on the stage-4
tree the finder holds, the six JPEGs recoded losslessly (-26.9 %), the big
.xz union coded as its JSONL. Pages of release 1's payload (holo.cli
capacity, A4-4mm, p120):
c2-cmy8-r0850 6 at q 0.7 and 8 at q 0.5; the three-width
c2-cmy8-r0775x0850x0700 7 and 9; c2-cmy8-r0700 7 and 10. Record:
bootstrap/stage5/README.md (the result and the finder's steps),
DESIGN.md, CONTAINER.md, cm/RESULTS.md, codecs/RESULTS.md, MEASURE.md.
Printed 2026-11-07 at c2-cmy-r0850@52x36 on A4-6mm at q 0.7, 9 pages,
scanned at 1200 dpi, closed by holo3 VERIFIED (the 9,700,684 B payload
byte for byte) and restored by e.py to release-1-export's tree
(docs/EXPERIMENT-LOG.md; experiments/047's appendix). Branch
stage5-experiment, merged into main at 21d71f79; nothing promoted, no row
ruled (nothing printed until 2026-11-07).
On 2026-11-08 (stage5/README.md, State 2026-11-08) the all-out run made
the payload anew (build/stage5/cm2-final/, ustar, 9,703,936 B, sha256
a54ffb5e…, e.py 40,701 B; the round trip on 2 jobs restored 1,861
files, tree id OK) and the headed pages of two rows at A4-6mm, q 0.7:
c2-cmy-r0850@52x36 for the HP M281, 9 pages, and
c2-cmy8-r0775x0850x0700@52x36 for the Xerox AltaLink C8245, 7 pages
(the evening's build, 0058b0f4, added the owner's third row,
c2-k-r0850@52x36 for the M281, 18 pages, VERIFIED in simulation the same
evening).
The simulated round trips through holo3 at 1200 dpi were VERIFIED byte
for byte on both. Not printed.

## Open

Every open thread of the chain is one line in docs/TODO.md, section
Bootstrap, with its pointer (since 2026-10-26; the list that stood here is
in git at d60ec72b).

## Next actions (a possible set, 2026-10-26)

Not ruled, not ordered beyond what the pointers say:

- **The release tree** (FINDINGS.md §16; docs/TODO.md, Bootstrap, stage 4).
  CLOSED 2026-11-02 (marked 2026-11-09): stage 4's d.py and d.ata
  (77de3cea) answer the selection law, the requirements file, flat names,
  a release from a current commit and the self-unpacker for the new
  payload (docs/TODO.md, Stage 4; bootstrap/stage4/README.md), and stage 5
  carries the whole release tag. The item as it stood:
  the owner's ruling on the selection law, ruling 41 in full
  (RECORD-2026-10-20.md:978-982): "The tree is "the paper-store / holo
  release", to be ruled eventually; for now think paper/src, "but it will
  be more" (the readable sources of stages 1–3 do not travel in T1 today:
  bootstrap/ is not in it). Speculation recorded as such: a stage 4 in
  cmy8-r0850x0775x0700 to carry a lot more data." Three choices: all
  tracked files under src/holo (ESTIMATE ~26 pages), src/holo plus its data
  directories (ESTIMATE 16 pages), or all of src/ (438 files, 15.1 MB at
  2115a595, not sized); and a requirements file inside the archive; then
  trees.py, the strong2 size and page count, the simulated round trip, the
  new stage-4 pages from a current commit, and a print on his go. Stages
  1-3 do not move. The flat-name question and the self-unpacker (ruling
  61's option) are priced with it.
- **The whole-file check code for a.py**: deferred by ruling 68; folded
  into the next regeneration round. CLOSED 2026-11-06 (marked 2026-11-09):
  built in the stage-1 round's first commit (6031ed5e), the self-dump's
  last entry in stage1/template.py, printed under the last listing line
  (docs/TODO.md).
- **The nine-page note**: at 600 dpi seven whole pages certify 5,723 of
  6,260, so the volume needs 8 pages at the mean and 9 at the worst page's
  rate (PAPER-2026-10-26.md); the Plate's "600 dpi or more" sentence with
  it.
  OBSOLETE (marked 2026-11-09): it was about the T1 volume of the print of
  2026-10-26. Since 2026-11-02 stage 4's volume is d.py and d.ata on 2
  pages (bootstrap/stage4/README.md).
- **The strip-adjacent tile**: locate the unplaced tile of d-05 and d-08
  (839 / 840) from the existing scans in scratch/typed3/, a c.py or holo3
  diag, on the owner's go.
- **The cold_rest receiver thread**: page-edge windows that hold the
  holo3 harvest's tail (docs/TODO.md, Receiver (holo3)).
- **The record habit**: every print or scan one dated line in
  docs/EXPERIMENT-LOG.md (engine, what, file, sha256); the routes of the
  10-20 and 10-26 prints asked once.
- **The evidence run**: scratch/typed3/ is on docs/evidence-archive/NEXT-RUN.md
  (the only paper evidence of the full close), beside typed/ and typed2/.
- **The merge to main**, on the owner's go: the branch already contains main
  0ebccb4c, and at 963deff0 (2026-11-08) it was 11 commits ahead; no
  CLAUDE.md conflict is pending; then the push.
  CLOSED 2026-11-09: bootstrap-next merged into main at c1115744, which
  origin/main carries (the local view, as last fetched).
