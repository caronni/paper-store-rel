"""make_c.py -- stage 3 of the bootstrap: c.py GENERATED from its source of
record, stage3/c_readable.py (the owner's ruling of 2026-10-22, ruling 35's
shape: the long form is the source, the short form proven generated).
ONE scripted generation; re-runnable, byte-identical.

c_readable.py is the R3 monolith receiver with its archival layer
(bootstrap/r3/arch/receiver_arch.py) retargeted to the r0547 row, plus the
documented hand edits (2026-10-22: the c.py naming and the progress lines;
2026-10-23: the lattice search and the per-tile retry, RESULTS-2026-10-22.md
"The repair of 2026-10-23", then its third pass: LDPC alpha 0.8, the
neighbouring-dpi fallback, one progress line); `--provenance` proves that
link (below).

THE GENERATION (no argument):
  (b') the source's expanded parity checks (since 2026-11-04 the replay of
      the construction draw) are compared with holo's own r0547 edge set
      (holo.core.ldpc.construct.load_code, the shortened tail dropped), the
      module run with stdin at /dev/null (it ends in a bare main());
  (b'') THE CONSTANTS (card 5.11, 2026-11-04: the landing wrote them as
      literals), check_constants(), each derived here and compared with the
      readable's text and run-time value, every mismatch an assert naming
      it: BCH_G == the anchor's _bch_generator() == holo.core.bch's; ROW_KEY
      and SITES_KEY == aes_key(holo's kdf(seed)) for the seeds
      ROW_SEED and SITES_SEED; the LDPC replay's KEY == BLAKE2b-128(b'ldpc-v1/
      r0547' b'eira-H/restart0') little-endian (paperholo's philox_key, the
      restart from r0547.json); TILES_Y, TILES_X == (35, 24) from A4 7016 x
      4960 dots, 6 mm margins, 192 dots a tile; N_CODE, K_INFO == holo's;
      SLOTS == N_CODE - N_SITES = 3996 = 4*27*37 and slot_params's primes
      (2, 3, 37); lfsr's 0x100001B == x^24+x^4+x^3+x+1 (and its first 200
      powers); the 35 skip counts are covered by the edge identity;
  (c) MINIFY as the record's 'minified-g' form was made (r3/measure.py's
      minify(src, True): python-minifier, module names renamed too); the
      calibration: receiver_arch.py's own minified-g reproduces the
      record's 24,460 B form byte for byte (build/r3/arch/forms_arch/,
      r3/arch/measure_arch.py's output; without that file only the length
      can be checked, and since 2026-11-08 evening the run says so on stderr
      and goes on, while a present file that differs stops it;
      --allow-length-check is accepted and changes nothing);
  (d0) THE INHERITED NAME (card 5.3 of bootstrap/STAGE3-REVAMP-2026-11-03.md,
      2026-11-03; d alone since 2026-11-05): b.py writes c.py with its own
      text in front, everything before its top-level code, so c.py finds d
      (a.py's cm2 decoder) already bound; c_readable.py uses d as a free
      name and never binds it, and so must every form: M0 respells every
      binding the minifier gave d (each to the first letter of the pool
      that is sound for it, names2.rename's check), M2's pool and M3's
      letters (a method is a class-scope binding) leave d out, and the
      output is checked to bind no d (INHERITED).  Until 2026-11-05 b, the
      reader's CRC-32, was inherited too; since then c_readable.py carries
      its own copy of b.py's b() (crc32, the owner's order of that day) and
      b is an ordinary letter of the POOL;
  (d) the MONOLITH PIPELINE (compressor-exploration LEVERS §4; the
      encoder-side lab, copied in stage3/lab/ with the reader changeset's
      orders): M1 undo the minifier's module aliases (lab/mono_inline.py,
      greedy best-first), M2 scope-exact local renames (search2.Searcher,
      window 1500, the lower+upper pool, module scope excluded, sweeps
      until one changes nothing, at most SWEEPS (--sweeps, 12; one sweep
      until 2026-11-04, two until 2026-11-06)), M3 the program's own attribute names (attr_greedy.py's
      rule, longest first), M4 the module scope's renames (2026-11-05,
      m4_module: python-minifier gives the module its letters first come
      by reference count, 74 module bindings for the 50 letters b and d
      left (d alone is left out since 2026-11-05), so 24 got A0..AN;
      M1 then inlines 22 aliases, 17 of them
      single letters, and M2 never touches scope 0, so 17 letters lay free
      and 19 module names stayed two letters long; M4 is search2.Searcher
      over every module-scope binding, the same POOL, full evaluations
      (no window: a module name's uses span the program), sweeps as M2's;
      a letter is taken only where names2.rename proves it sound, so a
      local may shadow a module name its scope never reads; measured on
      ba241062: 30 bindings renamed, 4 two-letter names left, the R2
      payload 5,685 -> 5,644 B), every score the ideal cm2 bits under the
      CHAIN's primer (since the convergence of ruling 60, 2026-10-23,
      bootstrap/CONVERGENCE-2026-10-23.md): b.py of the stage-1 build with
      the tree's c.py itself as the content (stage1/chain_v2.py make upper,
      the frozen spelling, rebuilt on every run into
      build/stage3/stage1_chain/, bootstrap/paths.MAKE_C_CHAIN; since
      2026-11-08 checked after the make with paths.fresh, build.json's
      files_sha256 against the files) at the tuple that build chose,
      (0,1,2,3,4,6) -- the primer and tuple the chain's R2 payload is coded
      under (read from the fresh chain, not imposed by this optimizer).
      At the fixed point the c.py in the tree gives itself; a new
      c_readable.py (or reader, or spelling) re-opens the convergence;
      since 2026-11-03 b.py bakes nothing of c.py (the slice bound S2 is
      b.py's own), so the primer no longer moves with c.py.  (Before: the stand-in
      build's lower b.py at (0,1,2,3,4,6,8).)
      THE STARTS (2026-11-06; until then every run began at the minifier's
      letters, and the fresh output 6a392020 of 14,930 B coded to 5,656 B
      while the tree's previous 71737002 of 15,262 B coded to 5,601 B):
      after M1, "fresh" is M1's text, "tree" the tree's c.py and "seeds"
      every stage3/seeds/*.py (one equal to the tree's text skipped), each
      past text's letters carried onto M1's text by lab/seeds.py's
      transfer (a seed's onto M0 with M1 forced to the seed's own inline
      set, m1_forced, proved by m1_equivalent: its structure, not only its
      letters) (scopes aligned by a rename-invariant fingerprint, bindings
      and attributes by order of first occurrence; proved by
      rename_equivalent); --starts picks them.  The starts run best first
      by their bits, each through M2, M3, M4, the three repeated while a
      pass changed anything (at most PASSES, --passes, 3), each logged as
      it ends; the forms into build/stage3/forms/<RUN>/<start>.start.py and
      <start>.p<pass>.m2-4.py (since 2026-11-09 one folder per run, RUN the
      run's start as YYYYMMDD-HHMMSS, named in make_c.json's forms; before,
      every run wrote into forms/ itself and the runs mixed).  The start of
      the smallest full-evaluation bits is kept (ties: the tree's, then
      fewer bytes);
  (d') THE WRITE (2026-11-06): since 2026-11-05 b.py does not depend on
      c.py, so the primer does not depend on the bundle and a second run
      reproduces the first.  The kept output is written to
      bootstrap/stage3/c.py (atomically) when its full-evaluation bits
      under the primer are below the tree's c.py's; equal texts write
      nothing (the log says identical); otherwise the tree's c.py stays
      and the log says by how much the output lost.  That comparison holds
      only while the source is the one the tree's c.py was made from: since
      2026-11-09 (write_rule), when c_readable.py's sha256 differs from the
      one build/stage3/make_c.json records, the
      output is written whatever its bits, the verdict "written (source
      changed)", and make_c.json's source says so; before, a larger output
      of a new source left the old c.py while the record named the new
      source. With no prior record the bits rule applies (since 2026-11-10).
      The order (since 2026-11-09): make_c.json first, naming the
      pending c.py's sha256 and the verdict, then c.py replaced, then the
      prov record and the seed; a kill between the two leaves at worst a
      record ahead of the text, which bootstrap/status.py flags (c.py is
      not make_c.json's output).  A written c.py is
      also copied to stage3/seeds/<sha256[:16]>.py with a line in
      seeds/README.md, the memory of configurations.  make_c.json records
      the starts' table, the kept start, and the tree's and the output's
      bits, bytes and exact R2 payload bytes (stage1/make_typed.r2_payload).
      From 2026-10-23 to 2026-11-06 a changed output was run again under
      its own chain (the two-cycle partner run, CONVERGENCE-2026-10-23b.md),
      and of a two-cycle the member with the smaller own print was kept;
  (e) EQUIVALENCE, static: M1 by ast (every removed alias line's name
      replaced by its value gives the pre-M1 tree), M2 + M3 by a parallel
      ast walk (same node types, same constants and operators; the binding
      map old -> new a bijection by names2's scope resolution, builtins
      unchanged; the attribute map a bijection), M4 by the same walk and
      module_equivalent (every renamed binding a module-scope one, every
      new name a single letter of POOL, no attribute renamed, d bound
      nowhere and used free as before); dynamic = e2e_c.py (both
      forms on the same scans).

THE PROVENANCE (--provenance; seconds, writes build/stage3/ only; since
2026-11-04 (g) is the pin and (g0) the frozen record, the constants (b'')
checked at its end), in two links since the stage-3 revamp of 2026-11-03 (bootstrap/STAGE3-REVAMP-2026-11-03.md,
ruled: the check left to break during the cards and re-anchored at the
readable source as committed, today's check kept frozen as the proof of the
old anchor): (a)-(f) unchanged, run on ANCHOR, c_readable.py as committed in
32be3e1b (stage3/anchor/c_readable-32be3e1b.py, its sha256 pinned), and (g)
the diff ANCHOR -> c_readable.py held to the cards 5.2 to 5.6:
  (a) receiver_arch.py, rebuilt in memory by bootstrap/r3/arch/make_arch.py's
      own build() from r3/receiver.py + dec_strong2.py's region and checked
      byte-identical to r3/arch/receiver_arch.py (nothing is written to r3/);
  (b) RETARGET to r0547 (ruling 36): the FORMAT_ID string, the LDPC_TABLE
      lines packed from src/holo/core/ldpc/data/r0547.json by
      bootstrap/r3/pack_ldpc.py's algorithm (re-implemented here, because
      pack_ldpc.py rewrites r3/receiver.py; the packer is calibrated by
      re-packing r0550.json to the table receiver_arch.py carries), five
      comment / docstring mentions of the rung; nothing else; its edges
      checked as in (b'); its minified-g differs from the record's in
      exactly the two row literals -> build/stage3/c_retarget.py;
  (f) the diff c_retarget.py -> stage3/c_readable.py, printed hunk by hunk
      (no context) and held to the documented changes: PROVENANCE_HUNKS = 20
      hunks.  Five inside the module docstring: the stale b.py naming ->
      c.py, the progress lines described (10-22), the dpi sentence and
      stage 2's lattice clause (10-23).  Fifteen in code: ONE at module
      level, the LDPC_ALPHA literal 0.75 -> 0.8 and nothing else on its line
      (ALPHA_LINE, rulings 63 and 65: holo's value); every other changed
      line (old side and new) inside one of the REPAIRED functions or the
      one pure insertion in unz (the 5 % heartbeat): Scan.__init__ and the
      new Scan.aperture (the box from a pitch), Scan.find_lattice (now a
      generator of candidates over three trial pitches) and the new
      Scan.track (the 17 x 17-cell lock, the floors 1.2, the walk from 4
      cells, the box at the pitch found), Receiver.read_scan (the candidate
      loop inside the neighbouring-dpi fallback, its progress line and the
      fallback's), Receiver.decode_tile (the retry at +-1/8 cell,
      CRC-gated); exactly three print calls added (the progress line, the
      fallback's line, the heartbeat), none removed; and the two trees
      equal as ast once the docstrings, the heartbeat and the six repaired
      functions are dropped and the retarget's alpha set to 0.8.
      -> build/stage3/provenance.{diff,json}.
  (g) THE REVAMP, ANCHOR -> stage3/c_readable.py: (1) every binding the
      anchor gives b or d respelled bb or dd (names2.rename, sound; card
      5.3: the two names were b.py's prefix's; REVAMP_INHERITED keeps both
      for the frozen link), and neither name bound in
      the source; (2) the diff of the respelled anchor to the source, hunk
      by hunk, REVAMP_HUNKS of them, every changed line (old side and new)
      inside the module docstring, a comment or blank line, one of the
      REVAMP_GONE functions and module statements (5.2: unz, unpack, the
      archive note; 5.3: the table CRC, crc32; 5.4-5.6: OUT_NAME, the
      receiver's several-volume pooling, Receiver.volume_of, commit,
      place_loose), one of the REVAMP_NEW_MODULE statements (5.8: the
      ladder's LADDER_P0 and LADDER_K) or one of the REVAMP_CHANGED
      functions (certify, Volume.__init__, Volume.state, Receiver.__init__,
      enter, refusal, read_scan, main; 5.8: Scan.__init__, find_lattice,
      track and the new Scan.sweep: the dpi out, the ladder in; 2026-11-04:
      the new Scan.estimate, the edge estimate that orders the ladder, with
      read_scan's progress lines and tile map); (3) with
      the docstrings, those functions and the module statements dropped,
      the two trees are ast-identical.
      -> build/stage3/provenance-revamp.{diff,json}.
      FROZEN 2026-11-04 as (g0): the landing of card 5.11 (the LDPC table a
      replay, BCH_G, the row constants and the two AES keys literals, the
      lattice complex, the second-volume machinery and the name guard gone;
      build/stage3-revamp/landing/merge/CHANGES.md) moved 90 hunks outside
      these sets, and the ruling re-anchored the provenance at the readable
      as committed.  (g0) runs on REVAMP_SOURCE, the frozen copy of the
      morning's readable (stage3/anchor/c_readable-aa1c75f8.py, sha256
      pinned), never on c_readable.py: the proof of the old link.
  (g) THE PIN (2026-11-04): PIN (stage3/anchor/c_readable-pin.py) and
      PIN_SHA, one place at the top of the section; c_readable.py must equal
      the pin (PIN_HUNKS = 0 hunks) -> build/stage3/provenance-pin.json.
      `--repin-anchor` re-pins: it runs the edge and constants checks on
      c_readable.py, copies it to PIN and rewrites PIN_SHA's line in this
      file.
Exact sizes (cm2_enc.encode, the chain's coder) are measured by
sizes_c.py, not here (the R2 payload of the tree and the output excepted,
2026-11-06).  Outputs: bootstrap/stage3/c.py, stage3/seeds/ and
build/stage3/ (forms/, make_c.json, make_c.log, and since 2026-11-08, card 12
of PIPELINE-REVIEW-2026-11-08.md, make_c.prov.json beside make_c.json:
bootstrap/prov.py's record of the run); with --dry everything under
build/stage3/dry/ and nothing in stage3/.  make_c.log is written line by
line as the run logs (since 2026-11-08; once at the end before), so a
stopped run keeps its log.  Since 2026-11-09 the log is
make_c-<RUN>.log and make_c.log a symlink to the last run's (open_log; a
make_c.log that is a file, from a run before, is kept as
make_c-<its run>.log, its run from that run's make_c.json or else the
file's mtime), so a re-run no longer overwrites the log before it;
make_c.json names the run's log and forms folder.

  env/bin/python bootstrap/stage3/make_c.py [--workers N] [--starts fresh,tree,seeds]
      [--start-jobs N] [--seeds DIR] [--sweeps N] [--passes N] [--dry] [--allow-length-check]
  env/bin/python bootstrap/stage3/make_c.py --provenance [--allow-length-check]
  env/bin/python bootstrap/stage3/make_c.py --repin-anchor
(--start-jobs defaults to 1, the serial start schedule. With N > 1, all
prepared starts run unchanged in N spawned processes, each with --workers
scorer threads and a separate forms/<RUN>/<start>.log. Source/seed checks
and transfers stay in the parent. Results are aggregated in original
best-first order before the same winner and write rules; a worker failure
aborts before either record or c.py is landed. This changes scheduling,
never the starts, sweeps, passes or proof requirements.)
(all with PYTHONPATH=src:. from the repository root; the quick checks are
--provenance and unit_c.py --readable PATH: make_c has no fast lane.)
"""
import ast
import contextlib
import difflib
import hashlib
import importlib.util
import io
import json
import multiprocessing
import os
import subprocess
import sys
import threading
import time
import tokenize
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parent
ROOT = BOOT.parent
sys.path.insert(0, str(BOOT))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import env as ENV  # noqa: E402  (bootstrap/env.py, 2026-11-08: PY, the venv interpreter; src_env)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: STAGE3, make_c_chain, fresh)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: make_c.prov.json beside make_c.json)


def flags():
    p = cli.make_c_flags(cli.parser(__doc__))   # the flags read here (make_c_cv.py took the same set until 2026-11-09)
    p.add_argument("--start-jobs", type=int, default=1,
                   help="independent start processes; each uses --workers scorer threads (default %(default)s)")
    p.add_argument("--provenance", action="store_true", help="prove the links (a)-(g) only; seconds")
    p.add_argument("--repin-anchor", action="store_true", help="re-pin the anchor of the frozen link")
    return p


A = cli.parse(flags(), strict=__name__ == "__main__")   # before the lab's imports: --help writes nothing
if A.start_jobs < 1:
    raise SystemExit("make_c: --start-jobs must be positive")
DRY = A.dry                                 # 2026-11-06: every output under build/stage3/dry/, none in stage3/
BUILD = Path(P.STAGE3_DRY if DRY else P.STAGE3)   # build/stage3/dry/ or build/stage3/
RUN = time.strftime("%Y%m%d-%H%M%S")        # the run's start: its forms folder and log name (2026-11-09)
FORMS = BUILD / "forms" / RUN               # this run's forms only (2026-11-09; forms/ itself before)
RECORD = Path(P.STAGE3) / "make_c.json"    # the record of the tree's c.py (also under --dry: the source check)
sys.path.insert(0, str(HERE / "lab"))
sys.path.insert(0, str(BOOT / "r3"))
import ev  # noqa: E402
import names2 as nm  # noqa: E402
import search2 as S  # noqa: E402
import seeds as SD  # noqa: E402  (lab/seeds.py: a past c.py's letters on the M1 form, 2026-11-06)
import measure as MS  # noqa: E402  (r3/measure.py: minify; it reads build/loader/r.py, never writes at import)


PY = ENV.PY                                # the venv interpreter (env/bin/python here)
WORKERS = int(A.workers)
START_JOBS = A.start_jobs                  # scheduling only: every prepared start still runs in full
ORDERS = (0, 1, 2, 3, 4, 6)                # replaced by the fresh chain's tuple in primer()
# every scorer (Scorer, search2.Searcher) is given its tuple: ev has no default (card 15, 2026-11-08;
# Handle's default was set to ORDERS here before)
MAXB = 48000
SWEEPS = int(A.sweeps)                     # M2's and M4's cap: sweeps run until one changes nothing
                                           # (2026-11-06; one sweep until 2026-11-04, two until 11-06)
PASSES = int(A.passes)                     # M2, M3, M4 repeated while a pass changed anything
STARTS = tuple(A.starts.split(","))                            # the pipeline's starts after M1
SEEDS = Path(A.seeds).resolve()                                 # past c.py texts, the starts' memory
assert set(STARTS) <= {"fresh", "tree", "seeds"}, STARTS
RECORD_ARCH = BOOT / "r3" / "arch" / "receiver_arch.py"
SOURCE = HERE / "c_readable.py"            # the source of record
PROVENANCE_HUNKS = 20                      # docstring 5 + code 15 (README, provenance)
ALPHA_LINE = ("LDPC_ITERS, LDPC_ALPHA = 50, 0.75  # layered normalised min-sum",   # the one code
              "LDPC_ITERS, LDPC_ALPHA = 50, 0.8   # layered normalised min-sum")   # hunk outside
REPAIRED = {"Scan.__init__", "Scan.aperture", "Scan.find_lattice", "Scan.track",   # 2026-10-23: the
            "Receiver.read_scan", "Receiver.decode_tile"}   # lattice search, the per-tile retry
ANCHOR = HERE / "anchor" / "c_readable-32be3e1b.py"   # (a)-(f) run on it; (g0) from it (2026-11-03)
ANCHOR_SHA = "8f0dd6a6efdb9de02d7715bb298c6aee4a884123c04f1cbacaec3477da524fc9"
# (g0), FROZEN 2026-11-04: the link ANCHOR -> the readable of the morning of 2026-11-04 (the revamp's
# cards 5.2-5.6 of 5b2633eb, card 5.8 and the estimate), held to the REVAMP_* sets below and run on
# a frozen copy of that readable, never on c_readable.py (the landing of card 5.11 re-anchored it).
REVAMP_SOURCE = HERE / "anchor" / "c_readable-aa1c75f8.py"
REVAMP_SOURCE_SHA = "aa1c75f8ff1e4110aa70ed0caa34c241daeec51676888b1f8991e071d649be1b"
REVAMP_GONE = {"unz", "unpack", "crc32", "Receiver.volume_of", "Receiver.commit", "Receiver.place_loose"}
REVAMP_GONE_MODULE = ("OUT_NAME", "CRC_TABLE")         # the module statements that bind or fill them
REVAMP_NEW_MODULE = ("LADDER_P0", "LADDER_K")          # the module statements 5.8 adds (the ladder's rungs)
REVAMP_CHANGED = {"certify", "main", "Volume.__init__", "Volume.state", "Receiver.__init__",
                  "Receiver.enter", "Receiver.refusal", "Receiver.read_scan",
                  "Scan.__init__", "Scan.find_lattice", "Scan.track", "Scan.sweep", "Scan.estimate"}
REVAMP_HUNKS = 37                                      # the cards' diff (2026-11-03; 5.8 and the estimate 2026-11-04)
REVAMP_INHERITED = ("b", "d")                          # (g0)'s respelling, frozen: both were inherited then
# ---- (g), the PIN (card 5.11, 2026-11-04): the anchor IS the readable as it will be committed.
# One place: this path and this sha256.  Re-pin (copies stage3/c_readable.py to PIN and rewrites
# PIN_SHA's line below, after the edge and constants checks pass on it):
#   PYTHONPATH=src:. env/bin/python bootstrap/stage3/make_c.py --repin-anchor
PIN = HERE / "anchor" / "c_readable-pin.py"
PIN_SHA = "ceb09a4379b7ad6174d9fc748e5ffbeaf224739fd30d2f364f23921e036a087b"
PIN_HUNKS = 0                                          # PIN -> c_readable.py: nothing may differ
RECORD_MING = BOOT / "build" / "r3" / "arch" / "forms_arch" / "receiver_arch.minified-g.py"
INHERITED = ("d",)                         # (d0): b.py's prefix binds d, c.py never does (b too until 2026-11-05)
POOL = [c for c in S.LOWER + S.UPPER if c not in INHERITED]
CHAIN = Path(P.make_c_chain(DRY))       # BUILD / "stage1_chain", make_c's own chain build (upper)
PRIMER = CHAIN / "upper" / "b.py"
ROW_OLD, ROW_NEW = "r0550", "r0547"
LOG = []
LOG_FILE = None                             # main()'s make_c.log, written line by line (2026-11-08)


def log(m):
    LOG.append(m)
    print(m, flush=True)
    if LOG_FILE is not None:
        LOG_FILE.write(m + "\n")
        LOG_FILE.flush()


def stream_log(path):
    """From now on every log line goes to path as it is logged (the lines so far
    first); since 2026-11-08 (PIPELINE-REVIEW-2026-11-08.md S10), make_c.log was
    written once at the end before, and a kill lost hours of log."""
    global LOG_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE = open(path, "w")
    LOG_FILE.writelines(x + "\n" for x in LOG)
    LOG_FILE.flush()


def open_log(build: Path, run: str) -> Path:
    """The run's log, BUILD/make_c-RUN.log, with BUILD/make_c.log a symlink to
    it (2026-11-09; make_c.log was opened with "w" before, so a re-run destroyed
    the log of the run before it).  A make_c.log that is a regular file (a run
    from before this rule) is first kept as make_c-<its run>.log, its run the
    run_start of BUILD/make_c.json when that names one, else the file's mtime
    as YYYYMMDD-HHMMSS; a name already taken gets -2, -3, ...  A symlink is
    replaced; the log it pointed at stays.  -> the run's log path."""
    build.mkdir(parents=True, exist_ok=True)
    link = build / "make_c.log"
    if link.is_symlink():
        link.unlink()
    elif link.exists():
        try:
            prev = json.loads((build / "make_c.json").read_text()).get("run_start")
        except (OSError, ValueError, AttributeError):
            prev = None
        prev = prev or time.strftime("%Y%m%d-%H%M%S", time.localtime(link.stat().st_mtime))
        keep, n = build / f"make_c-{prev}.log", 1
        while keep.exists():
            n += 1
            keep = build / f"make_c-{prev}-{n}.log"
        os.replace(link, keep)
    path = build / f"make_c-{run}.log"
    link.symlink_to(path.name)
    return path


def write_rule(c: str, prev: str, ob: float, tb: float, source_sha: str, record: dict | None,
               dry: bool = False) -> dict:
    """The write (d'), as a rule (2026-11-09).  C the output, PREV the tree's
    c.py, OB and TB their bits under the primer, SOURCE_SHA c_readable.py's
    sha256 now, RECORD the make_c.json of the tree's c.py (None when there
    is none).  When the source is the record's, the output replaces c.py only
    on fewer bits (ob < tb); when the record names another source, the old
    c.py belongs to that source and its bits say nothing, so the output is
    written whatever its size.  With no record (a cold build; since
    2026-11-10) nothing says the source changed, so the bits rule applies and
    the verdict says "no record".  Equal texts write nothing either way.
    -> dict(write, source_changed, record_sha256, verdict)."""
    was = ((record or {}).get("readable") or {}).get("sha256")
    changed = was is not None and was != source_sha
    norec = " (no record)" if record is None else ""
    if c == prev:
        write, verdict = False, "identical"
    elif changed:
        write = True
        verdict = ("written (source changed)" if not dry
                   else "would be written, source changed (--dry: nothing written to stage3/)")
    elif ob < tb:
        write = True
        verdict = ("written" + norec) if not dry else ("would be written" + norec + " (--dry: nothing written to stage3/)")
    else:
        write, verdict = False, "tree kept" + norec
    return dict(write=write, source_changed=changed, record_sha256=was, verdict=verdict)


def write_json(path: Path, rec: dict) -> None:
    """REC to PATH by a rename (a reader never sees half a record)."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(rec, indent=1) + "\n")
    os.replace(tmp, path)


def land(record_path: Path, rec: dict, out: Path, c: str | None) -> None:
    """The write's order (2026-11-09): make_c.json first (REC names the pending
    c.py's sha256 and the verdict), then, when C is given, OUT replaced by C
    atomically (another job may be reading c.py).  A kill between the two
    leaves a record ahead of the text, which bootstrap/status.py flags; before,
    c.py was replaced first and a kill left a new c.py beside the old record."""
    write_json(record_path, rec)
    if c is not None:
        tmp = out.with_name(".c.py.make_c-tmp")
        tmp.write_text(c)
        os.replace(tmp, out)
        log(f"(d') {shown(out)} replaced ({sha(c)[:16]}), after {record_path.name}")


def load(name, path):
    """A module by path, registered in sys.modules before it runs (the
    importlib recipe); since 2026-11-10: stage1/make_typed.py seals its
    module at import (stage1/inputs.seal, card 16) and looks itself up there."""
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    try:
        spec.loader.exec_module(m)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return m


# ---- (a) ---------------------------------------------------------------------
def receiver_arch():
    ma = load("make_arch", BOOT / "r3" / "arch" / "make_arch.py")
    _, out = ma.build(False)
    assert out == RECORD_ARCH.read_text(), "make_arch.build(False) != r3/arch/receiver_arch.py"
    return out


# ---- (b) ---------------------------------------------------------------------
def pack_table(row):
    """bootstrap/r3/pack_ldpc.py's packing, verbatim in effect: one integer in
    mixed radix, least significant digit first (pi as its Lehmer code, then per
    info column block, 10 heavy then 25 light, its block rows radix 29 and
    shifts radix 64), hex, 76 digits a line.  -> (block text, record)."""
    d = json.loads((ROOT / "src" / "holo" / "core" / "ldpc" / "data" / (row + ".json")).read_text())
    pi = d["pi"]
    m = len(pi)
    assert (d["n_bits"], d["k_bits"], d["z"]) == (4096, 2240, 64) and m == 4096 - 2240, row
    assert d["heavy_deg"] == 10 and len(d["heavy_rows"]) == 10 and len(d["light_rows"]) == 25, row
    assert all(len(r) == 10 for r in d["heavy_rows"] + d["heavy_shifts"]), row
    assert all(len(r) == 3 for r in d["light_rows"] + d["light_shifts"]), row
    assert sorted(pi) == list(range(m)), row
    digits, pool = [], list(range(m))
    for i in range(m):
        k = pool.index(pi[i])
        pool.pop(k)
        digits.append((k, m - i))
    for rows, shifts in ((d["heavy_rows"], d["heavy_shifts"]), (d["light_rows"], d["light_shifts"])):
        for r, s in zip(rows, shifts):
            digits += [(x, 29) for x in r] + [(x, 64) for x in s]
    x = 0
    for v, radix in reversed(digits):
        assert 0 <= v < radix, (row, v, radix)
        x = x * radix + v
    h = format(x, "x")
    lines = [h[i:i + 76] for i in range(0, len(h), 76)]
    return "".join(f"    '{ln}'\n" for ln in lines), dict(
        row=row, bits=x.bit_length(), hex_digits=len(h), lines=len(lines), n=d["n_bits"], k=d["k_bits"],
        z=d["z"], heavy=len(d["heavy_rows"]), light=len(d["light_rows"]), gap_min=d.get("gap_min"))


TABLE_BEGIN, TABLE_END = "    # LDPC-TABLE-BEGIN\n", "    # LDPC-TABLE-END\n"


def table_of(src):
    a = src.index(TABLE_BEGIN) + len(TABLE_BEGIN)
    return a, src.index(TABLE_END, a)


# every non-table line that names the rung (each must occur exactly once)
TEXT_EDITS = [
    ("    at 600 dpi (c3; c4 = set CELL_DOTS = 4), LDPC rung r0550, 100 address\n",
     "    at 600 dpi (c3; c4 = set CELL_DOTS = 4), LDPC rung r0547, 100 address\n"),
    ("# is the public test row c3-k-r0550@35x24 (c4: 1i150 ... @26x18).\n",
     "# is the public test row c3-k-r0547@35x24 (c4: 1i150 ... @26x18).\n"),
    ("FORMAT_ID = 'holo/v2/1i%d-k-r0550-p100-v1@%dx%d' % (\n",
     "FORMAT_ID = 'holo/v2/1i%d-k-r0547-p100-v1@%dx%d' % (\n"),
    ("N_CODE, K_INFO = 4096, 2240   # LDPC r0550: n, k (Z = 64)\n",
     "N_CODE, K_INFO = 4096, 2240   # LDPC r0547: n, k (Z = 64)\n"),
    ("# ================================================= 6. LDPC r0550 and CRC\n",
     "# ================================================= 6. LDPC r0547 and CRC\n"),
    ("# The e-IRA quasi-cyclic mother code (src/holo/core/ldpc/data/r0550.json),\n",
     "# The e-IRA quasi-cyclic mother code (src/holo/core/ldpc/data/r0547.json),\n"),
    ("    equals bits 2108..2139.  A syndrome alone is never enough (r0550 has\n"
     "    low-weight codewords).\"\"\"\n",
     "    equals bits 2108..2139.  A syndrome alone is never enough (r0550,\n"
     "    r0547's twin, has low-weight codewords).\"\"\"\n"),
]


def retarget(src):
    blk_old, rec_old = pack_table(ROW_OLD)
    a, z = table_of(src)
    assert src[a:z] == blk_old, "the packer does not reproduce receiver_arch.py's r0550 table"
    blk_new, rec_new = pack_table(ROW_NEW)
    out = src[:a] + blk_new + src[z:]
    for old, new in TEXT_EDITS:
        assert out.count(old) == 1, old
        out = out.replace(old, new)
    assert ROW_OLD not in out.replace("(r0550,\n    r0547's twin", ""), "an r0550 mention left"
    return out, rec_old, rec_new


def check_edges(path, row):
    """The receiver's expanded checks == holo's edge set (minus the shortened
    tail), in a subprocess with src/ on the path (pack_ldpc.py's check).
    Since 2026-11-04 the readable ends in a bare main() (no name guard), so
    the module is executed with stdin at /dev/null: main() reads EOF, prints
    'no volume found', and the JSON line is the last; FORMAT_ID is gone from
    the readable (the keys are literals, checked by check_constants), so it is
    reported only where it exists (the retarget of steps (a)-(f)).  The
    run-time values check_constants compares are reported beside it."""
    code = r"""
import importlib.util, sys, json
spec = importlib.util.spec_from_file_location('c_readable', %r)
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
from holo.core.ldpc.construct import load_code
c = load_code(%r)
mine = sorted((ci, v) for ci, vs in enumerate(R.CHECKS) for v in vs)
ref = sorted((int(a), int(b)) for a, b in zip(c.edge_chk, c.edge_var) if not R.SHORT[0] <= int(b) < R.SHORT[1])
g = lambda n: getattr(R, n, None)
print(json.dumps(dict(edges=len(mine), holo_edges=len(ref), identical=mine == ref, format_id=g('FORMAT_ID'),
                      n=R.N_CODE, k=R.K_INFO, tiles=[g('TILES_Y'), g('TILES_X')], n_sites=g('N_SITES'),
                      slots=g('SLOTS'), bch_g=g('BCH_G'),
                      row_key=(g('ROW_KEY') or [])[:4], sites_key=(g('SITES_KEY') or [])[:4],
                      lfsr=[R.lfsr(i) for i in range(200)] if hasattr(R, 'lfsr') else None)))
""" % (str(path), row)
    r = subprocess.run([PY, "-c", code], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       env=ENV.src_env())
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


# ---- (b'') the constants the 2026-11-04 landing wrote as literals -------------
ROW_SEED = "holo/v2/1i200-k-r0547-p100-v1@35x24"   # the row's keystream seed (FORMAT_ID until 2026-11-04)
SITES_SEED = "holo/v1/sites/p100"                  # the site pattern's seed (SITES_ID until 2026-11-04)


def _src_path():
    p = str(ROOT / "src")
    if p not in sys.path:
        sys.path.append(p)                   # holo and paperholo, after the lab's and r3's modules


def anchor_bch_generator():
    """The anchor's own _bch_generator() (c_readable.py as committed in
    32be3e1b), its text taken from ANCHOR and executed with WORD_T = 13."""
    t = ast.parse(ANCHOR.read_text())
    fn = [n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "_bch_generator"]
    assert len(fn) == 1, "the anchor's _bch_generator not found once"
    ns = {"WORD_T": 13}
    exec(compile(ast.Module(body=fn, type_ignores=[]), str(ANCHOR), "exec"), ns)
    return ns["_bch_generator"]()


def module_assign(tree, name):
    """The value node of the one module-level assignment that binds NAME
    (a plain name or one element of a tuple target, the value then the
    matching element of a tuple)."""
    hits = []
    for st in tree.body:
        if isinstance(st, ast.Assign) and len(st.targets) == 1:
            t = st.targets[0]
            if isinstance(t, ast.Name) and t.id == name:
                hits.append(st.value)
            elif isinstance(t, ast.Tuple) and isinstance(st.value, ast.Tuple):
                hits += [v for e, v in zip(t.elts, st.value.elts) if isinstance(e, ast.Name) and e.id == name]
    assert len(hits) == 1, f"{name}: {len(hits)} module-level assignments, not one"
    return hits[0]


def check_constants(path=SOURCE, edges=None):
    """The rulings' asserts on the literals the 2026-11-04 landing wrote in
    place of their derivations (card 5.11): each expected value DERIVED here,
    never read from the readable, and compared with the readable's text (ast)
    and, where it runs, its run-time value (check_edges's subprocess).
    -> a record of what was compared."""
    _src_path()
    import hashlib as hl
    from holo.core import bch as holo_bch
    from holo.core.keystream import kdf
    from holo.core.ldpc.construct import load_code
    from paperholo.keystream_ref import philox_key
    from paperholo.ldpc import LdpcSpec
    src = Path(path).read_text()
    tree = ast.parse(src)
    edges = edges or check_edges(path, ROW_NEW)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    rec = {}
    # BCH_G == the anchor's _bch_generator() == holo's generator polynomial
    g_anchor, g_holo = anchor_bch_generator(), int(holo_bch._gpoly_int())
    g_src = ast.literal_eval(module_assign(tree, "BCH_G"))
    assert g_anchor == g_holo == 0x2c9352aa6cc054468311, ("BCH_G: the derivations disagree", hex(g_anchor), hex(g_holo))
    assert g_src == g_anchor, f"BCH_G: the readable's {g_src:#x} != the anchor's _bch_generator() {g_anchor:#x}"
    assert edges["bch_g"] == g_anchor, f"BCH_G: the readable's run-time {edges['bch_g']:#x} != {g_anchor:#x}"
    rec["BCH_G"] = hex(g_anchor)
    # the tile grid: A4 7016 x 4960 dots of 600 dpi, 6 mm margins, c3 = 3 dots a cell, 64 cells a tile
    margin = 6 * 600 / 25.4
    tiles = (int((7016 - 2 * margin) // (64 * 3)), int((4960 - 2 * margin) // (64 * 3)))
    assert tiles == (35, 24), ("TILES_Y, TILES_X: the derivation", tiles)
    t_src = (ast.literal_eval(module_assign(tree, "TILES_Y")), ast.literal_eval(module_assign(tree, "TILES_X")))
    assert t_src == tiles and tuple(edges["tiles"]) == tiles, \
        f"TILES_Y, TILES_X: the readable's {t_src} (run-time {edges['tiles']}) != A4's {tiles}"
    rec["TILES"] = list(tiles)
    # the keys: holo's KDF, AES key = SHA-256(b"holo/v1|" + seed)[:16] (src/holo/core/keystream.py)
    row_seed = "holo/v2/1i%d-k-%s-p100-v1@%dx%d" % (600 // 3, ROW_NEW, *tiles)
    assert row_seed == ROW_SEED, ("the row's seed", row_seed)
    for name, seed in (("ROW_KEY", ROW_SEED), ("SITES_KEY", SITES_SEED)):
        want = kdf(seed.encode())
        assert want == hl.sha256(b"holo/v1|" + seed.encode()).digest()[:16], f"{name}: holo's kdf moved"
        v = module_assign(tree, name)
        form = ast.unparse(v)
        assert form.startswith("aes_key(bytes.fromhex(") and isinstance(v.args[0].args[0], ast.Constant), \
            f"{name}: not aes_key(bytes.fromhex('...')): {form[:60]}"
        lit = v.args[0].args[0].value
        assert lit == want.hex(), f"{name}: the readable's key {lit} != kdf({seed!r}) {want.hex()}"
        words = [int.from_bytes(want[i:i + 4], "big") for i in range(0, 16, 4)]
        assert edges[name.lower()] == words, f"{name}: the run-time schedule does not start with kdf({seed!r})"
        rec[name] = dict(seed=seed, key=want.hex())
    # the LDPC replay's key: BLAKE2b-128(b'ldpc-v1/r0547' + b'eira-H/restart0'), little-endian
    code = load_code(ROW_NEW)
    restart = json.loads((ROOT / "src" / "holo" / "core" / "ldpc" / "data" / (ROW_NEW + ".json")).read_text())["restart"]
    label = LdpcSpec(ROW_NEW, code.spec.k_bits).seed_label
    key = int.from_bytes(hl.blake2b(label + b"eira-H/restart%d" % restart, digest_size=16).digest(), "little")
    assert label == b"ldpc-v1/r0547" and restart == 0 and key == philox_key(label, b"eira-H/restart0"), \
        ("the LDPC replay key: the derivations disagree", label, restart, hex(key))
    assert "_ldpc_checks" in funcs, "_ldpc_checks: not in the readable"
    ks = [st.value for st in ast.walk(funcs["_ldpc_checks"]) if isinstance(st, ast.Assign)
          and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) and st.targets[0].id == "KEY"]
    assert len(ks) == 1 and ast.literal_eval(ks[0]) == key, \
        f"the LDPC replay KEY: the readable's {[ast.unparse(k) for k in ks]} != BLAKE2b-128 {key:#x}"
    assert edges["identical"], "the LDPC replay: CHECKS differ from holo's r0547 edges"
    rec["LDPC_KEY"] = dict(label=label.decode(), restart=restart, key=hex(key), edges=edges["edges"])
    # N_CODE, K_INFO against holo's code
    nk = (ast.literal_eval(module_assign(tree, "N_CODE")), ast.literal_eval(module_assign(tree, "K_INFO")))
    assert nk == (code.spec.n_bits, code.spec.k_bits) == (edges["n"], edges["k"]), \
        f"N_CODE, K_INFO: the readable's {nk} (run-time {edges['n']}, {edges['k']}) != holo's " \
        f"{(code.spec.n_bits, code.spec.k_bits)}"
    # SLOTS == N_CODE - N_SITES = 3996 = 4 * 27 * 37, slot_params's primes its prime divisors
    slots = code.spec.n_bits - 100
    assert slots == 3996 == 4 * 27 * 37, ("SLOTS: the derivation", slots)
    assert ast.unparse(module_assign(tree, "SLOTS")) == "N_CODE - N_SITES" and edges["slots"] == slots \
        and edges["n_sites"] == 100, f"SLOTS: the readable's {ast.unparse(module_assign(tree, 'SLOTS'))} " \
        f"= {edges['slots']} != {slots}"
    primes = tuple(p for p in range(2, slots + 1) if slots % p == 0 and all(p % q for q in range(2, p)))
    assert "slot_params" in funcs, "slot_params: not in the readable"
    tups = [ast.literal_eval(n) for n in ast.walk(funcs["slot_params"]) if isinstance(n, ast.Tuple)
            and n.elts and all(isinstance(e, ast.Constant) and isinstance(e.value, int) for e in n.elts)]
    assert tups == [primes] == [(2, 3, 37)], f"slot_params: the readable's prime tuples {tups} != {primes}"
    rec["SLOTS"] = dict(slots=slots, primes=list(primes))
    # the metadata LFSR: x^24 + x^4 + x^3 + x + 1
    poly = 1 << 24 | 1 << 4 | 1 << 3 | 1 << 1 | 1
    assert poly == 0x100001B
    assert "lfsr" in funcs, "lfsr: not in the readable"
    big = [n.value for n in ast.walk(funcs["lfsr"]) if isinstance(n, ast.Constant) and isinstance(n.value, int)
           and n.value > 255]
    assert big == [poly], f"lfsr: the readable's constants {[hex(x) for x in big]} != x^24+x^4+x^3+x+1 {poly:#x}"
    want, s = [], 1
    for _ in range(200):                     # x^c mod the polynomial, by polynomial arithmetic
        want.append(s)
        s <<= 1
        if s >> 24:
            s ^= poly
    assert edges["lfsr"] == want, "lfsr: the readable's x^c mod the polynomial differs for some c < 200"
    rec["LFSR"] = hex(poly)
    log(f"(b'') constants of {Path(path).name}: BCH_G == the anchor's _bch_generator() == holo's ({g_anchor:#x}); "
        f"TILES {tiles} from A4 at 6 mm margins; ROW_KEY == kdf({ROW_SEED!r}), SITES_KEY == kdf({SITES_SEED!r}); "
        f"the LDPC KEY == BLAKE2b-128(ldpc-v1/r0547 eira-H/restart0) {key:#x}, CHECKS == holo's {edges['edges']} "
        f"edges; N_CODE, K_INFO == holo's {nk}; SLOTS {slots} = 4*27*37, primes {primes}; lfsr {poly:#x} "
        f"(200 powers): all OK")
    return rec


def literal_diff(a, b):
    """Token streams of two programs: the (old, new) pairs where they differ;
    raises if the streams have different lengths or kinds."""
    ta = [t for t in tokenize.generate_tokens(io.StringIO(a).readline)]
    tb = [t for t in tokenize.generate_tokens(io.StringIO(b).readline)]
    assert len(ta) == len(tb), (len(ta), len(tb))
    out = []
    for x, y in zip(ta, tb):
        assert x.type == y.type, (x, y)
        if x.string != y.string:
            out.append((x.string, y.string))
    return out


# ---- (d) ---------------------------------------------------------------------
class Scorer:
    """ideal bits of a text after PRIMER at ORDERS (None: this module's ORDERS, read when built)."""
    def __init__(self, primer, orders=None):
        self.primer, self.tl = primer, threading.local()
        self.orders = ORDERS if orders is None else tuple(orders)

    def __call__(self, text):
        h = getattr(self.tl, "h", None)
        if h is None:
            h = self.tl.h = ev.Handle(MAXB, self.orders)
        return h.bits(text, self.primer)


def m1_inline(src, sc, ex):
    """compressor-exploration/encoder-side/mono_inline.py's main loop (its
    candidates() as written there, copied in lab/)."""
    mi = load("mono_inline", HERE / "lab" / "mono_inline.py")
    cur, best = src, sc(src)
    start, steps = best, []
    while True:
        cands = list(mi.candidates(cur))
        res = sorted(ex.map(lambda c: (sc(c[1]), c[0], c[1]), cands), key=lambda r: r[0])
        if not res or res[0][0] >= best - 1e-9:
            break
        b, lab, txt = res[0]
        steps.append(dict(label=lab, delta_bits=round(b - best, 3)))
        log(f"  M1 {lab} {b - best:+.1f} bits")
        best, cur = b, txt
    return cur, dict(start_bits=start, end_bits=best, steps=steps)


def alias_key(v):
    """A module alias's value as an inline compares it: a builtin by name, a
    constant by type and value (since True == 1)."""
    if isinstance(v, ast.Name):
        return ("name", v.id)
    if isinstance(v, ast.Constant):
        return ("constant", type(v.value).__name__, repr(v.value))
    return None


def seed_values(seed):
    """The values of SEED's module aliases (its aliases kept), under
    mono_inline.candidates' own conditions: a module line X=builtin or
    X=constant (not a list or dict), one line and the whole line, X stored
    exactly once, the builtin's name bound nowhere; every other alias
    value was inlined in it."""
    import builtins
    occ, _, _ = nm.bindings(seed)
    tree = nm._ROOT[0]
    allnames = {b[1] for _, _, _, b in occ if b[0] != "builtin"}
    stores = {}
    for node, kind, name, b in occ:
        if b[0] == 0 and (kind != "name" or isinstance(node.ctx, ast.Store)):
            stores[b] = stores.get(b, 0) + 1
    T = seed.encode()
    lines = T.split(b"\n")
    offs = [0]
    for L in lines:
        offs.append(offs[-1] + len(L) + 1)
    out = set()
    for st in tree.body:
        if not (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)):
            continue
        if st.lineno != st.end_lineno or stores.get((0, st.targets[0].id), 0) != 1:
            continue
        v = st.value
        if isinstance(v, ast.Name):
            if not hasattr(builtins, v.id) or v.id in allnames:
                continue
        elif not (isinstance(v, ast.Constant) and not isinstance(v.value, (list, dict))):
            continue
        if lines[st.lineno - 1].strip() != T[offs[st.lineno - 1] + st.col_offset:offs[st.end_lineno - 1]
                                             + st.end_col_offset]:
            continue
        out.add(alias_key(v))
    return out


def m1_forced(m0, seed):
    """M1 forced to SEED's inline set (2026-11-06): mono_inline.candidates'
    aliases whose value SEED's module scope no longer assigns
    (seed_values), inlined in candidates' order regardless of score.
    -> (text, steps as m1_inline's, for m1_equivalent)."""
    mi = load("mono_inline", HERE / "lab" / "mono_inline.py")
    keep, cur, steps, refused = seed_values(seed), m0, [], set()
    while True:
        for lab, txt in mi.candidates(cur):
            name, val = lab[len("inline "):].split("=", 1)
            if name in refused:
                continue
            if alias_key(ast.parse(val, mode="eval").body) in keep:
                refused.add(name)
                continue
            steps.append(dict(label=lab))
            cur = txt
            break
        else:
            return cur, steps


def m2_rename(src, primer, orders=None):
    """M2: search2.Searcher over the non-module bindings, window 1500, until a
    sweep changes nothing (at most SWEEPS); at ORDERS (None: this module's)."""
    se = S.Searcher(primer, MAXB, workers=WORKERS, window=1500, log=lambda m: log("  M2 " + m),
                    orders=ORDERS if orders is None else orders)
    with se.ex:                           # release worker-local native handles between passes
        cur, best = se.run(src, POOL, sweeps=SWEEPS, only=lambda b: b[0] != 0)
    return cur, dict(end_bits=best, tries=se.ntry, full_evals=se.nfull)


def inherited_bindings(src, names=INHERITED):
    """Where src binds one of NAMES (any scope, any kind), and how often
    each is used as a free name (names2's resolution: 'builtin')."""
    occ, _, _ = nm.bindings(src)
    bound = sorted({b for _, _, name, b in occ if name in names and b[0] != "builtin"})
    free = {n: sum(1 for _, _, name, b in occ if name == n and b == ("builtin", n)) for n in names}
    return bound, free


def m0_free(src):
    """(d0): every binding named d respelled to the first name of POOL,
    then of its two-letter names, that names2.rename accepts for it (the same
    scopes, nothing captured; at module scope the minifier has used every
    single letter)."""
    cur, moved = src, []
    while True:
        bound, _ = inherited_bindings(cur)
        if not bound:
            return cur, moved
        b = bound[0]
        for c in POOL + [x + y for x in POOL for y in POOL]:
            try:
                cur = nm.rename(cur, {b: c})
            except (nm.Unsound, SyntaxError):
                continue
            moved.append(f"{b[0]}:{b[1]}->{c}")
            break
        else:
            raise AssertionError(f"no letter of the pool is sound for {b}")


def builtin_attrs():
    B = set()
    for t in (str, bytes, list, dict, set, int, float, tuple, memoryview, bytearray, io.BufferedReader,
              io.BufferedWriter, io.FileIO, Exception, ValueError, OSError, object):
        B |= set(dir(t))
    B.discard("close")
    return B


def own_attrs(tree, B):
    own = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ClassDef):
            own |= {st.name for st in n.body if isinstance(st, ast.FunctionDef)}
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store):
            own.add(n.attr)
    return {a for a in own if a not in B and not a.startswith("__")}


def attr_build(src, old, new):
    """attr_greedy.py's build(): every ast.Attribute .old and every method def
    `old` in a class body respelled `new`."""
    tree = ast.parse(src)
    T = src.encode()
    lines = T.split(b"\n")
    offs = [0]
    for L in lines:
        offs.append(offs[-1] + len(L) + 1)
    sp = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and n.attr == old:
            e = offs[n.end_lineno - 1] + n.end_col_offset
            assert T[e - len(old):e] == old.encode()
            sp.append((e - len(old), e))
        if isinstance(n, ast.ClassDef):
            for st in n.body:
                if isinstance(st, ast.FunctionDef) and st.name == old:
                    c = offs[st.lineno - 1] + st.col_offset + 4
                    assert T[c:c + len(old)] == old.encode()
                    sp.append((c, c + len(old)))
    o, last = [], 0
    for a, b in sorted(sp):
        o.append(T[last:a])
        o.append(new.encode())
        last = b
    o.append(T[last:])
    r = b"".join(o).decode()
    ast.parse(r)
    return r


def m3_attrs(src, sc, ex):
    """attr_greedy.py's loop: own attribute / method names, longest first, each
    to the best single letter not used as any attribute name and not a builtin
    type's attribute; kept only when it lowers the score."""
    banned = ("getattr", "setattr", "hasattr", "__dict__", "vars(")
    assert not any(b in src for b in banned), "dynamic attribute access in the program"
    B = builtin_attrs()
    cur, best = src, sc(src)
    start, mp = best, {}
    letters = [chr(c) for c in range(97, 123)] + [chr(c) for c in range(65, 91)]
    for a in sorted(own_attrs(ast.parse(src), B), key=lambda x: (-len(x), x)):
        t = ast.parse(cur)
        used = {n.attr for n in ast.walk(t) if isinstance(n, ast.Attribute)} | {
            st.name for n in ast.walk(t) if isinstance(n, ast.ClassDef) for st in n.body
            if isinstance(st, ast.FunctionDef)}
        cands = [c for c in letters if c not in used and c not in B and c not in INHERITED]
        res = sorted(ex.map(lambda c: (sc(attr_build(cur, a, c)), c), cands))
        if res and res[0][0] < best - 1e-9:
            log(f"  M3 {a} -> {res[0][1]} {(res[0][0] - best) / 8:+.1f} B")
            best, cur = res[0][0], attr_build(cur, a, res[0][1])
            mp[a] = res[0][1]
    return cur, dict(start_bits=start, end_bits=best, map=mp)


def m4_module(src, primer, orders=None):
    """M4 (2026-11-05): the module scope's renames M2 leaves out -- every
    scope-0 binding over POOL, search2's greedy descent with full
    evaluations (window None), until a sweep changes nothing (at most
    SWEEPS, since 2026-11-06); each kept rename proved by
    names2.rename (re-resolved: nothing captured, no two bindings merged);
    at ORDERS (None: this module's)."""
    se = S.Searcher(primer, MAXB, workers=WORKERS, window=None, log=lambda m: log("  M4 " + m),
                    orders=ORDERS if orders is None else orders)
    with se.ex:
        start = se.full(src.encode())
        cur, best = se.run(src, POOL, sweeps=SWEEPS, only=lambda b: b[0] == 0)
    return cur, dict(start_bits=start, end_bits=best, tries=se.ntry, full_evals=se.nfull)


# ---- (e) ---------------------------------------------------------------------
IDENT = {ast.Name: "id", ast.arg: "arg", ast.FunctionDef: "name", ast.ClassDef: "name",
         ast.Attribute: "attr", ast.ExceptHandler: "name", ast.Nonlocal: "names"}


def m1_equivalent(pre, post, steps):
    """post == pre with each inlined alias's line removed and its name replaced
    by its value, as ast dumps (the labels name the alias and its value)."""
    occ, _, _ = nm.bindings(pre)          # the module-scope occurrences only (scope 0)
    tree = nm._ROOT[0]
    sub = {}
    for s in steps:
        name, val = s["label"][len("inline "):].split("=", 1)
        sub[name] = ast.parse(val, mode="eval").body
    body = [st for st in tree.body if not (isinstance(st, ast.Assign) and len(st.targets) == 1
                                           and isinstance(st.targets[0], ast.Name)
                                           and st.targets[0].id in sub)]
    assert len(tree.body) - len(body) == len(sub), "an alias line not found once"
    tree.body = body
    at = {id(node) for node, kind, name, b in occ if kind == "name" and b == (0, name) and name in sub}

    class Sub(ast.NodeTransformer):
        def visit_Name(self, n):
            if id(n) in at:
                assert isinstance(n.ctx, ast.Load), n.id
                return ast.copy_location(sub[n.id], n)
            return n
    tree = Sub().visit(tree)
    return ast.dump(tree) == ast.dump(ast.parse(post))


def rename_equivalent(pre, post, with_map=False):
    """A parallel ast walk: identical node types and non-identifier fields;
    identifiers related by (i) a bijection between names2's bindings (scope,
    name) of the two texts, builtins mapped to themselves, and (ii) a
    bijection between attribute / method names.  Returns the counts and the
    attribute map (WITH_MAP: also the binding map, 'scope:old' -> new)."""
    ta, tb = ast.parse(pre), ast.parse(post)
    na, nb = list(ast.walk(ta)), list(ast.walk(tb))
    assert len(na) == len(nb)
    attr = {}
    for x, y in zip(na, nb):
        assert type(x) is type(y), (type(x), type(y))
        for f in x._fields:
            vx, vy = getattr(x, f), getattr(y, f)
            if isinstance(vx, ast.AST) or (isinstance(vx, list) and vx and isinstance(vx[0], ast.AST)):
                continue
            if IDENT.get(type(x)) == f:
                if isinstance(x, ast.Attribute):
                    assert attr.setdefault(vx, vy) == vy, ("attribute map not a function", vx)
                continue
            assert vx == vy, (type(x).__name__, f, vx, vy)
    assert len(set(attr.values())) == len(attr), "attribute map not injective"
    for x, y in zip(na, nb):            # a method's name follows its attribute's
        if isinstance(x, ast.ClassDef):
            for u, v in zip(x.body, y.body):
                if isinstance(u, ast.FunctionDef) and not u.name.startswith("__"):
                    assert attr.get(u.name, u.name) == v.name, ("method vs attribute", u.name, v.name)
    oa, _, _ = nm.bindings(pre)
    ob, _, _ = nm.bindings(post)
    assert len(oa) == len(ob)
    fwd, back = {}, {}
    for (n1, k1, s1, b1), (n2, k2, s2, b2) in zip(oa, ob):
        assert k1 == k2 and type(n1) is type(n2)
        if b1[0] == "builtin" or b2[0] == "builtin":
            assert b1 == b2 and s1 == s2, ("builtin moved", b1, b2)
            continue
        assert fwd.setdefault(b1, b2) == b2, ("binding map not a function", b1)
        assert back.setdefault(b2, b1) == b1, ("binding map not injective", b2)
    ren = {f"{b[0]}:{b[1]}": c[1] for b, c in fwd.items() if b[1] != c[1]}
    return dict(bindings=len(fwd), renamed_bindings=len(ren), attributes=len(attr),
                renamed_attributes={a: b for a, b in attr.items() if a != b}, **({"renamed": ren} if with_map else {}))


def module_equivalent(pre, post):
    """M4's check: rename_equivalent (the parallel ast walk, the bindings a
    bijection, builtins and free names unchanged), and on top: every renamed
    binding is a module-scope one and its new name a single letter of POOL
    or, since search2's swaps (2026-11-06: two bindings exchange their
    names; the relaxation accepted that day), a module name PRE already
    had; no attribute renamed, the inherited names
    bound nowhere and used free as often as before.  -> rename_equivalent's
    record."""
    e = rename_equivalent(pre, post, with_map=True)
    assert not e["renamed_attributes"], ("M4 renamed an attribute", e["renamed_attributes"])
    names0 = {n for s, n in nm.table(pre) if s == 0}
    off = {k: v for k, v in e["renamed"].items() if not k.startswith("0:") or (v not in POOL and v not in names0)}
    assert not off, ("M4 renamed a binding outside the module scope, or not to a letter of POOL or a module name "
                     "of its input", off)
    (_, f0), (b1, f1) = inherited_bindings(pre), inherited_bindings(post)
    assert not b1 and f0 == f1, ("the inherited names moved", b1, f0, f1)
    return e


# ---- the run -----------------------------------------------------------------
def primer(bundle=None, chain=CHAIN):
    """b.py of the chain: stage1/chain_v2.py make upper (the tree's template,
    frozen spelling, reader and c.py -- or BUNDLE as the content, into CHAIN),
    rebuilt every run so it is never stale."""
    global ORDERS
    bundle = Path(bundle or HERE / "c.py")
    log(f"primer: stage1/chain_v2.py make upper --out {chain} (c.py {sha(bundle.read_bytes())[:16]})")
    subprocess.run([PY, str(BOOT / "stage1" / "chain_v2.py"), "make", "upper", "--out", str(chain),
                    "--bundle", str(bundle)], cwd=BOOT / "stage1", check=True, stdout=subprocess.DEVNULL)
    b = P.fresh(chain / "upper")           # build.json, its files checked against it (2026-11-08)
    ORDERS = tuple(b["orders"])
    assert b["bundle_sha256"] == sha(bundle.read_bytes()), "the primer's build is not of the bundle"
    return (chain / "upper" / "b.py").read_bytes(), b


def sha(t):
    return hashlib.sha256(t.encode() if isinstance(t, str) else t).hexdigest()


def calibrate_minifier():
    """minify(receiver_arch.py) == the record's 24,460 B minified-g form.
    Without the record's file (RECORD_MING, written by r3/arch/measure_arch.py,
    a build output that is gone from this tree) only its length can be
    checked: since 2026-11-08 evening that is said on stderr, once, and the run
    goes on; a present file that differs still stops the run. --allow-length-check
    stays accepted (cli.make_c_flags) and changes nothing."""
    ming_old = MS.minify(RECORD_ARCH.read_text(), True)
    if RECORD_MING.exists():
        assert ming_old == RECORD_MING.read_text(), "minify(receiver_arch) != the record's minified-g"
    else:
        sys.stderr.write(f"make_c: the minifier's calibration: {RECORD_MING} is missing, so minify(receiver_arch.py) "
                         f"is checked by its length alone (24,460 B), not byte for byte "
                         f"(r3/arch/measure_arch.py writes the file)\n")
    assert len(ming_old.encode()) == 24460, len(ming_old.encode())
    return ming_old


def calibration_checked() -> str:
    """What calibrate_minifier() checked, for the log and the record (2026-11-09:
    the log said "== the record's form" also when only the length was checked)."""
    if RECORD_MING.exists():
        return "== the record's form, byte for byte"
    return "its length only, 24,460 B: the record's form is absent"


def module_doc_lines(tree):
    d = tree.body[0]
    assert isinstance(d, ast.Expr) and isinstance(d.value, ast.Constant) and isinstance(d.value.value, str)
    return d.lineno, d.end_lineno


def drop_lines(node, lines):
    """Remove every statement (in any body) whose first line is in lines,
    not descending into a removed one; returns how many were removed."""
    gone = 0
    for f, v in ast.iter_fields(node):
        if isinstance(v, list):
            keep = []
            for x in v:
                if isinstance(x, ast.stmt) and x.lineno in lines:
                    gone += 1
                    continue
                if isinstance(x, ast.AST):
                    gone += drop_lines(x, lines)
                keep.append(x)
            setattr(node, f, keep)
        elif isinstance(v, ast.AST):
            gone += drop_lines(v, lines)
    return gone


def spans(tree):
    """{qualified function name: (first line, last line)}, methods as Class.name."""
    out = {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            out[n.name] = (n.lineno, n.end_lineno)
        elif isinstance(n, ast.ClassDef):
            out.update({f"{n.name}.{m.name}": (m.lineno, m.end_lineno) for m in n.body
                        if isinstance(m, ast.FunctionDef)})
    return out


def owner(sp, line):
    return next((f for f, (a, b) in sp.items() if a <= line <= b), None)


def drop_functions(tree, names):
    """Remove the named functions and methods; returns how many."""
    gone = 0
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            keep = [m for m in n.body if not (isinstance(m, ast.FunctionDef) and f"{n.name}.{m.name}" in names)]
            gone += len(n.body) - len(keep)
            n.body = keep
    keep = [n for n in tree.body if not (isinstance(n, ast.FunctionDef) and n.name in names)]
    gone += len(tree.body) - len(keep)
    tree.body = keep
    return gone


def provenance():
    t0 = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    arch = receiver_arch()
    log(f"(a) receiver_arch.py rebuilt by make_arch.build(False): byte-identical to the record "
        f"({len(arch.encode())} B, sha256 {sha(arch)[:16]})")
    ret, t_old, t_new = retarget(arch)
    (BUILD / "c_retarget.py").write_text(ret)
    edges = check_edges(BUILD / "c_retarget.py", ROW_NEW)
    edges.pop("lfsr", None)
    assert edges["identical"] and edges["format_id"] == "holo/v2/1i200-k-r0547-p100-v1@35x24", edges
    ming_old = calibrate_minifier()
    ld = literal_diff(ming_old, MS.minify(ret, True))
    assert len(ld) == 2 and "r0550" in ld[0][0] and "r0547" in ld[0][1], [(a[:40], b[:40]) for a, b in ld]
    log(f"(b) retarget: table {t_old['hex_digits']} -> {t_new['hex_digits']} hex digits "
        f"({t_old['lines']} -> {t_new['lines']} lines); checks == holo r0547 edges ({edges['edges']}); "
        f"FORMAT_ID {edges['format_id']}; minified-g against the record's: {len(ld)} literals differ "
        f"-> build/stage3/c_retarget.py ({len(ret.encode())} B, sha256 {sha(ret)[:16]})")
    src = ANCHOR.read_text()
    assert sha(src) == ANCHOR_SHA, "the anchor is not c_readable.py as committed in 32be3e1b"
    a, b = ret.splitlines(keepends=True), src.splitlines(keepends=True)
    diff = list(difflib.unified_diff(a, b, "build/stage3/c_retarget.py", str(ANCHOR.relative_to(BOOT.parent)), n=0))
    hunks, cur = [], None
    for ln in diff[2:]:
        if ln.startswith("@@"):
            o, nw = ln.split()[1:3]
            o0, oc = (o[1:].split(",") + ["1"])[:2]
            n0, nc = (nw[1:].split(",") + ["1"])[:2]
            cur = dict(head=ln.rstrip("\n"), old=(int(o0), int(oc)), new=(int(n0), int(nc)), minus=[], plus=[])
            hunks.append(cur)
        elif ln.startswith("-"):
            cur["minus"].append(ln[1:].rstrip("\n"))
        elif ln.startswith("+"):
            cur["plus"].append(ln[1:].rstrip("\n"))
    log(f"(f) c_retarget.py -> the anchor (c_readable.py as committed in 32be3e1b): {len(hunks)} hunks")
    for h in hunks:
        log("  " + h["head"])
        for x in h["minus"]:
            log("  -" + x)
        for x in h["plus"]:
            log("  +" + x)
    assert len(hunks) == PROVENANCE_HUNKS, (len(hunks), PROVENANCE_HUNKS)
    ta, tb = ast.parse(ret), ast.parse(src)
    da, db = module_doc_lines(ta), module_doc_lines(tb)
    doc = [h for h in hunks if db[0] <= h["new"][0] and h["new"][0] + h["new"][1] - 1 <= db[1]]
    code = [h for h in hunks if h not in doc]
    assert len(doc) == 5 and len(code) == 15, (len(doc), len(code))
    assert all(da[0] <= h["old"][0] <= da[1] for h in doc)
    assert "`python3 c.py`" in tb.body[0].value.value and "b.py`" not in tb.body[0].value.value
    # every changed code line inside a repaired function (old and new side) or the
    # heartbeat, a pure insertion in unz; a deletion's anchor line counts as changed
    sa, sb = spans(ta), spans(tb)
    src_lines = src.splitlines()
    alpha = [h for h in code if (h["minus"], h["plus"]) == ([ALPHA_LINE[0]], [ALPHA_LINE[1]])]
    assert len(alpha) == 1 and owner(sa, alpha[0]["old"][0]) is None and owner(sb, alpha[0]["new"][0]) is None
    alpha[0]["functions"], where = [], {"LDPC_ALPHA (module level)": 1}
    for h in code:
        if h is alpha[0]:
            continue
        (o0, oc), (n0, nc) = h["old"], h["new"]
        old = [owner(sa, o0 + k) for k in range(oc)]
        new = [owner(sb, n0 + k) for k in range(nc) if src_lines[n0 + k - 1].strip()] or [owner(sb, n0)]
        h["functions"] = sorted({f for f in old + new if f})
        assert set(old + new) <= REPAIRED | {"unz"}, (h["head"], old, new)
        assert "unz" not in old + new or (not h["minus"] and set(new) == {"unz"}), h["head"]
        for f in h["functions"]:
            where[f] = where.get(f, 0) + 1
    beat = [h for h in code if "unz" in h["functions"]]
    assert len(beat) == 1, len(beat)
    added = [x for h in code for x in h["plus"]]
    assert sum(x.count("print(") for x in added) == 3, added      # progress, dpi fallback, heartbeat
    assert not any("print(" in x for h in code for x in h["minus"])
    assert not any("print(" in x for h in doc for x in h["plus"] + h["minus"])
    for t in (ta, tb):
        t.body = t.body[1:]
    removed = drop_lines(tb, {beat[0]["new"][0] + k for k in range(beat[0]["new"][1])})
    assert removed == 1, removed                   # the heartbeat's if
    gone = drop_functions(ta, REPAIRED), drop_functions(tb, REPAIRED)
    assert gone == (4, 6), gone                    # aperture and track are new
    for t, v in ((ta, 0.75), (tb, 0.8)):            # the alpha: the one literal changed outside
        a_ = [n for n in t.body if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "(LDPC_ITERS, LDPC_ALPHA)"]
        assert len(a_) == 1 and ast.literal_eval(a_[0].value) == (50, v), ast.dump(a_[0].value)
        a_[0].value.elts[1].value = 0.8
    assert ast.dump(ta) == ast.dump(tb), "the source differs from the retarget outside the repaired functions"
    log(f"  docstring hunks {len(doc)}, code hunks {len(code)} by function "
        f"{', '.join(f'{f} {n}' for f, n in sorted(where.items()))}; {len(added)} lines added, 3 print calls; "
        f"with the docstrings, the heartbeat and the {len(REPAIRED)} repaired functions dropped and the "
        f"retarget's alpha 0.75 set to 0.8 the two trees are ast-identical; {time.time() - t0:.0f} s")
    (BUILD / "provenance.diff").write_text("".join(diff))
    (BUILD / "provenance.json").write_text(json.dumps(dict(
        arch=dict(bytes=len(arch.encode()), sha256=sha(arch)), table_r0550=t_old, table_r0547=t_new,
        edges=edges, literal_diff=len(ld), retarget=dict(bytes=len(ret.encode()), sha256=sha(ret)),
        source=dict(path=str(ANCHOR.relative_to(ROOT)), bytes=len(src.encode()), sha256=sha(src)),
        hunks=hunks, docstring_hunks=len(doc), code_hunks=len(code), code_hunks_by_function=where,
        repaired_functions=sorted(REPAIRED), statements_inserted_outside=removed, alpha_hunk=alpha[0]["head"],
        ast_identical_otherwise=True), indent=1) + "\n")
    revamp(src)
    pinned()
    check_constants(SOURCE)
    log(f"--provenance: all links OK; {time.time() - t0:.0f} s")
    (BUILD / "provenance.log").write_text("\n".join(LOG) + "\n")


def pinned():
    """(g), since card 5.11 (2026-11-04): the anchor is the readable itself,
    pinned in one place (PIN, PIN_SHA); PIN -> c_readable.py must show
    PIN_HUNKS (0) hunks.  -> build/stage3/provenance-pin.json."""
    pin, src = PIN.read_text(), SOURCE.read_text()
    assert sha(pin) == PIN_SHA, f"{PIN.name} is not the pinned readable (sha256 {sha(pin)[:16]}, pinned {PIN_SHA[:16]})"
    diff, hunks = diff_hunks(pin, src, str(PIN.relative_to(ROOT)), str(SOURCE.relative_to(ROOT)))
    if len(hunks) != PIN_HUNKS:
        for h in hunks[:12]:
            log("  " + h["head"] + " " + " | ".join((h["minus"] + h["plus"])[:2])[:120])
    assert len(hunks) == PIN_HUNKS, (f"c_readable.py moved from the pin: {len(hunks)} hunks; re-pin with "
                                     "make_c.py --repin-anchor once the change is ruled")
    log(f"(g) the pin {PIN.relative_to(BOOT)} (sha256 {PIN_SHA[:16]}) -> stage3/c_readable.py: "
        f"{len(hunks)} hunks (identical)")
    (BUILD / "provenance-pin.json").write_text(json.dumps(dict(
        pin=dict(path=str(PIN.relative_to(ROOT)), sha256=PIN_SHA, bytes=len(pin.encode())),
        source=dict(path=str(SOURCE.relative_to(ROOT)), sha256=sha(src), bytes=len(src.encode())),
        hunks=len(hunks), allowed=PIN_HUNKS), indent=1) + "\n")


def repin():
    """--repin-anchor: copy stage3/c_readable.py to PIN and rewrite PIN_SHA's
    one line in this file, once the edge identity and check_constants pass on
    it.  Writes PIN and make_c.py only."""
    import re
    src = SOURCE.read_text()
    edges = check_edges(SOURCE, ROW_NEW)
    assert edges["identical"], edges
    check_constants(SOURCE, edges)
    me = Path(__file__).resolve()
    text = me.read_text()
    new, n = re.subn(r'^PIN_SHA = "[0-9a-f]{64}"$', f'PIN_SHA = "{sha(src)}"', text, flags=re.M)
    assert n == 1, f"PIN_SHA's line found {n} times"
    old = PIN_SHA
    PIN.parent.mkdir(exist_ok=True)
    PIN.write_text(src)
    if new != text:
        tmp = me.with_name(".make_c.py.repin-tmp")
        tmp.write_text(new)
        os.replace(tmp, me)
    log(f"re-pinned: {PIN.relative_to(BOOT)} = stage3/c_readable.py ({len(src.encode())} B), PIN_SHA "
        f"{old[:16]} -> {sha(src)[:16]}")


def diff_hunks(a, b, la, lb):
    diff = list(difflib.unified_diff(a.splitlines(keepends=True), b.splitlines(keepends=True), la, lb, n=0))
    hunks, cur = [], None
    for ln in diff[2:]:
        if ln.startswith("@@"):
            o, nw = ln.split()[1:3]
            o0, oc = (o[1:].split(",") + ["1"])[:2]
            n0, nc = (nw[1:].split(",") + ["1"])[:2]
            cur = dict(head=ln.rstrip("\n"), old=(int(o0), int(oc)), new=(int(n0), int(nc)), minus=[], plus=[])
            hunks.append(cur)
        elif ln.startswith("-"):
            cur["minus"].append(ln[1:].rstrip("\n"))
        elif ln.startswith("+"):
            cur["plus"].append(ln[1:].rstrip("\n"))
    return diff, hunks


def gone_module_lines(tree, names=REVAMP_GONE_MODULE):
    """The lines of the module statements NAMES names (bound or filled)."""
    out, n = set(), 0
    for st in tree.body:
        if any(isinstance(x, ast.Name) and x.id in names for x in ast.walk(st)) \
                and not isinstance(st, (ast.FunctionDef, ast.ClassDef)):
            out |= set(range(st.lineno, st.end_lineno + 1))
            n += 1
    return out, n


def revamp(anchor):
    """(g0), FROZEN: ANCHOR -> REVAMP_SOURCE (the readable of the morning of
    2026-11-04, aa1c75f8), the cards 5.2-5.6, 5.8 and the estimate; kept as
    the proof of the old link, never run on c_readable.py (card 5.11)."""
    src = REVAMP_SOURCE.read_text()
    assert sha(src) == REVAMP_SOURCE_SHA, "the frozen (g0) source is not the readable aa1c75f8"
    occ, _, _ = nm.bindings(anchor)
    ren, m = anchor, {}
    for b in sorted({b for _, _, name, b in occ if name in REVAMP_INHERITED and b[0] != "builtin"}):
        for new in (b[1] * 2, b[1] * 3):            # bb / dd, or bbb / ddd where the scope has bb / dd
            try:
                ren = nm.rename(ren, {b: new})
            except nm.Unsound:
                continue
            m[b] = new
            break
        else:
            raise AssertionError(f"no respelling of {b}")
    assert not inherited_bindings(ren, REVAMP_INHERITED)[0] and not inherited_bindings(src, REVAMP_INHERITED)[0], \
        "b or d bound"
    diff, hunks = diff_hunks(ren, src, str(ANCHOR.relative_to(ROOT)) + " (b, d respelled)",
                             str(REVAMP_SOURCE.relative_to(ROOT)))
    ta, tb = ast.parse(ren), ast.parse(src)
    da, db = module_doc_lines(ta), module_doc_lines(tb)
    sa, sb = spans(ta), spans(tb)
    gone_lines, gone_n = gone_module_lines(ta)
    new_lines, _ = gone_module_lines(tb, REVAMP_NEW_MODULE)
    la, lb = ren.splitlines(), src.splitlines()
    where = {}

    def ok(side, line):
        t = (la if side == "old" else lb)[line - 1].strip()
        if not t or t.startswith("#"):
            return "comment"
        d = da if side == "old" else db
        if d[0] <= line <= d[1]:
            return "docstring"
        f = owner(sa if side == "old" else sb, line)
        if f in REVAMP_CHANGED or (side == "old" and f in REVAMP_GONE):
            return f
        if side == "old" and line in gone_lines:
            return "module: " + "/".join(REVAMP_GONE_MODULE)
        if side == "new" and line in new_lines:
            return "module: " + "/".join(REVAMP_NEW_MODULE)
        return None

    for h in hunks:
        (o0, oc), (n0, nc) = h["old"], h["new"]
        tags = [ok("old", o0 + k) for k in range(oc)] + [ok("new", n0 + k) for k in range(nc)]
        assert all(tags), (h["head"], h["minus"][:3], h["plus"][:3])
        h["where"] = sorted(set(tags))
        for t in h["where"]:
            where[t] = where.get(t, 0) + 1
    for t in (ta, tb):
        t.body = t.body[1:]
    ta.body = [st for st in ta.body if not (st.lineno in gone_lines and st.end_lineno in gone_lines)]
    tb.body = [st for st in tb.body if not (st.lineno in new_lines and st.end_lineno in new_lines)]
    gone = drop_functions(ta, REVAMP_GONE | REVAMP_CHANGED), drop_functions(tb, REVAMP_GONE | REVAMP_CHANGED)
    assert ast.dump(ta) == ast.dump(tb), "the source differs from the anchor outside the cards' functions"
    if REVAMP_HUNKS is not None:
        assert len(hunks) == REVAMP_HUNKS, (len(hunks), REVAMP_HUNKS)
    log(f"(g0, frozen) the anchor -> {REVAMP_SOURCE.name}: {len(m)} bindings of b/d respelled bb/dd; {len(hunks)} hunks "
        f"({', '.join(f'{k} {v}' for k, v in sorted(where.items()))}); with the docstrings, {gone_n} module "
        f"statements and the functions removed {gone[0] - gone[1]} / changed {gone[1]} dropped, the trees are "
        "ast-identical")
    (BUILD / "provenance-revamp.diff").write_text("".join(diff))
    (BUILD / "provenance-revamp.json").write_text(json.dumps(dict(
        anchor=dict(path=str(ANCHOR.relative_to(ROOT)), sha256=sha(anchor)),
        source=dict(path=str(REVAMP_SOURCE.relative_to(ROOT)), bytes=len(src.encode()), sha256=sha(src)),
        frozen="2026-11-04: the link 32be3e1b -> the morning's readable aa1c75f8, not run on c_readable.py",
        respelled={f"{b[0]}:{b[1]}": v for b, v in m.items()}, hunks=hunks, hunks_by_place=where,
        gone=sorted(REVAMP_GONE), gone_module=list(REVAMP_GONE_MODULE), changed=sorted(REVAMP_CHANGED),
        module_statements_dropped=gone_n, ast_identical_otherwise=True), indent=1) + "\n")


def check_c(c):
    """c.py's own checks: it compiles, imports nothing, binds no inherited
    name.  -> how often each inherited name is used free."""
    compile(c, "c.py", "exec")
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(ast.parse(c))) \
        and "__import__" not in c, "an import in c.py"
    bound, free = inherited_bindings(c)
    assert not bound, ("c.py binds an inherited name", bound)
    return free


def one_pass(cur, pb, sc, ex, name, p):
    """M2, M3, M4 once on CUR, the static checks of (e) between consecutive
    forms; the forms into FORMS/NAME.pP.m2-4.py.  -> (M4's text, record)."""
    m2, r2 = m2_rename(cur, pb, ORDERS)
    e2 = rename_equivalent(cur, m2)
    assert not e2["renamed_attributes"]
    (FORMS / f"{name}.p{p}.m2.py").write_text(m2)
    log(f"  [{name} pass {p}] M2: {r2['end_bits'] / 8:.1f} B ideal; {e2['renamed_bindings']} bindings renamed, "
        "bijective")
    m3, r3 = m3_attrs(m2, sc, ex)
    e3 = rename_equivalent(m2, m3)
    assert e3["renamed_attributes"] == r3["map"], (e3["renamed_attributes"], r3["map"])
    (FORMS / f"{name}.p{p}.m3.py").write_text(m3)
    log(f"  [{name} pass {p}] M3: {len(r3['map'])} attributes renamed, {r3['start_bits'] / 8:.1f} -> "
        f"{r3['end_bits'] / 8:.1f} B ideal")
    m4, r4 = m4_module(m3, pb, ORDERS)
    e4 = module_equivalent(m3, m4)
    r4["map"] = e4.pop("renamed")
    (FORMS / f"{name}.p{p}.m4.py").write_text(m4)
    two = sorted(n for (s, n) in nm.table(m4) if s == 0 and len(n) > 1)
    log(f"  [{name} pass {p}] M4: {len(r4['map'])} module bindings renamed, {r4['start_bits'] / 8:.1f} -> "
        f"{r4['end_bits'] / 8:.1f} B ideal, two-letter module names left {two}")
    return m4, dict(number=p, changed=m4 != cur,
                    m2=dict(r2, bytes=len(m2.encode()), sha256=sha(m2), equivalence=e2),
                    m3=dict(r3, bytes=len(m3.encode()), sha256=sha(m3), equivalence=e3),
                    m4=dict(r4, bytes=len(m4.encode()), sha256=sha(m4), equivalence=e4, module_two_left=two))


def run_start(name, start, m1, pb, sc, ex):
    """One start (2026-11-06): M2, M3, M4, repeated while the pass changed
    anything (at most PASSES); its last form checked as c.py (check_c) and
    against its M1 form, M1 (rename_equivalent).  -> (text, record)."""
    t0 = time.time()
    (FORMS / f"{name}.start.py").write_text(start)
    rec = dict(start=name, start_bits=sc(start), start_bytes=len(start.encode()), start_sha256=sha(start),
               passes=[])
    cur = start
    for p in range(1, PASSES + 1):
        cur, rp = one_pass(cur, pb, sc, ex, name, p)
        rp["bits"] = sc(cur)
        rec["passes"].append(rp)
        if not rp["changed"]:
            break
    free = check_c(cur)
    e = rename_equivalent(m1, cur)
    rec.update(bits=sc(cur), bytes=len(cur.encode()), sha256=sha(cur), lines=len(cur.splitlines()),
               inherited_free=free, m1_to_c=e, wall_s=round(time.time() - t0, 1))
    return cur, rec


def start_worker(job):
    """Run one prepared start in a spawned process, with no parent writers.

    Imports recompute module defaults, including FORMS and ORDERS, so every
    setting used by run_start is supplied by the parent explicitly. Only
    this start's forms and log are written; main() and land() are never run.
    """
    global FORMS, ORDERS, WORKERS, SWEEPS, PASSES, MAXB, POOL, INHERITED, LOG, LOG_FILE
    FORMS, ORDERS = Path(job["forms"]), tuple(job["orders"])
    WORKERS, SWEEPS, PASSES, MAXB = (job[k] for k in ("workers", "sweeps", "passes", "maxbytes"))
    POOL, INHERITED = list(job["pool"]), tuple(job["inherited"])
    LOG, LOG_FILE = [], None
    path = FORMS / f"{job['name']}.log"
    try:
        with path.open("w") as stream, contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
            with ThreadPoolExecutor(WORKERS) as ex:
                sc = Scorer(job["primer"], ORDERS)
                text, record = run_start(job["name"], job["text"], job["base"], job["primer"], sc, ex)
            # The scorer's main-thread handle is independent of the worker
            # handles released when the executor's threads finish.
            del sc
        record["worker_log"] = shown(path)
        return text, record
    finally:
        LOG, LOG_FILE = [], None


def run_starts(starts, pb, sc, ex):
    """All prepared starts, returned in their original best-first order.

    A start is independent after transfer: no candidate or proof depends on
    an earlier start's result. Processes isolate names2._ROOT; threads are
    still used only for the existing candidate scoring within each start.
    """
    if START_JOBS == 1:
        for _, name, text, _, base in starts:
            yield run_start(name, text, base, pb, sc, ex)
        return
    assert len({name for _, name, _, _, _ in starts}) == len(starts), "duplicate start form paths"
    jobs = [dict(name=name, text=text, base=base, primer=pb, orders=tuple(ORDERS),
                 forms=str(FORMS.resolve()), workers=WORKERS, sweeps=SWEEPS, passes=PASSES,
                 maxbytes=MAXB, pool=tuple(POOL), inherited=tuple(INHERITED))
            for _, name, text, _, base in starts]
    # M1 is finished; release its idle candidate threads and native tables
    # before adding child processes. The caller's later shutdown is harmless.
    ex.shutdown(wait=True)
    executor = ProcessPoolExecutor(max_workers=START_JOBS, mp_context=multiprocessing.get_context("spawn"))
    futures, done = {}, [None] * len(jobs)
    try:
        for i, job in enumerate(jobs):
            futures[executor.submit(start_worker, job)] = i
            log(f"start {job['name']} queued; worker log {shown(FORMS / (job['name'] + '.log'))}")
        for future in as_completed(futures):
            i = futures[future]
            done[i] = future.result()       # an assertion/failure aborts before pipeline returns or lands
            log(f"start {jobs[i]['name']} worker finished ({done[i][1]['wall_s']:.0f} s)")
    except BaseException:
        for future in futures:
            future.cancel()
        if hasattr(executor, "terminate_workers"):
            executor.terminate_workers()
        else:
            executor.shutdown(wait=True, cancel_futures=True)
        raise
    else:
        executor.shutdown(wait=True)
    yield from done


def make_starts(m0, m1, n1, pb, tree, tree_m1):
    """The starts after M1 (2026-11-06), those of STARTS: fresh (M1's text),
    tree (the tree's c.py, TREE) and seeds (every SEEDS/*.py; one whose text
    equals the tree's skipped), each past text transferred by lab/seeds.py
    onto its own form: M0 with M1 forced to its inline set (m1_forced,
    proved by m1_equivalent, into FORMS/<start>.m1.py; the tree's, TREE_M1,
    made by pipeline).  Each transfer proved by rename_equivalent inside
    seeds.transfer.  N1: the fresh M1's inline count.
    -> [(name, text, transfer report or None, the start's M1 form)]."""
    out, past = [], []
    if "fresh" in STARTS:
        out.append(("fresh", m1, None, m1))
    if "tree" in STARTS:
        past.append(("tree", tree, tree_m1))
    if "seeds" in STARTS:
        for p in sorted(SEEDS.glob("*.py")):
            t = p.read_text()
            if t == tree:
                log(f"  start seed-{p.stem}: its text is the tree's c.py, skipped")
                continue
            name = f"seed-{p.stem}"
            f1, steps = m1_forced(m0, t)
            assert m1_equivalent(m0, f1, steps)
            (FORMS / f"{name}.m1.py").write_text(f1)
            log(f"  start {name}: M1 forced to the seed's inlines, {len(steps)} aliases inlined (the fresh M1 "
                f"{n1}); ast-equivalent")
            past.append((name, t, f1))
    for name, seed, base in past:
        t0 = time.time()
        text, rep = SD.transfer(base, seed, POOL, INHERITED, primer=pb, orders=ORDERS, maxbytes=MAXB)
        b, a, s = rep["bindings"], rep["attributes"], rep["scopes"]
        log(f"  start {name}: transfer of {rep['seed']['sha256'][:16]} ({rep['seed']['bytes']} B): scopes "
            f"{s['matched']} of {s['cur']} matched; bindings {b['transferred']} transferred, {b['same']} equal, "
            f"{b['kept']} kept, {b['skipped']} skipped, {b['displaced']} displaced "
            f"({b['transferred_or_same_fraction']:.1%} of {b['total']}); attributes {a['transferred']} "
            f"transferred, {a['same']} equal, {a['skipped']} skipped; {rep['cur']['bits'] / 8:.1f} -> "
            f"{rep['out']['bits'] / 8:.1f} B ideal; proved; {time.time() - t0:.0f} s")
        out.append((name, text, rep, base))
    return out


def pipeline(ming, pb, pbuild, ex, tree):
    """(d) under the primer PB: M0, M1, then every start of make_starts, best
    first by its bits, each through run_start, every form checked by (e);
    the forms into FORMS.  The start of the smallest full-evaluation bits is
    kept (ties: the tree's, then fewer bytes).  -> (its text, record, its
    M1 form, the tree's c.py's forced M1 form)."""
    sc = Scorer(pb, ORDERS)
    log(f"(d) primer ({len(pb)} B, sha256 {sha(pb)[:16]}, orders {tuple(pbuild['orders'])}, "
        f"S2 {pbuild['s2']}): r0547 minified-g {sc(ming) / 8:.1f} B ideal")
    m0, moved = m0_free(ming)
    e0 = rename_equivalent(ming, m0)
    log(f"  M0: {len(moved)} bindings of {'/'.join(INHERITED)} respelled ({', '.join(moved)}), bijective; "
        f"{sc(m0) / 8:.1f} B ideal")
    m1, r1 = m1_inline(m0, sc, ex)
    (FORMS / "r0547.m1.py").write_text(m1)
    assert m1_equivalent(m0, m1, r1["steps"])
    log(f"  M1: {len(r1['steps'])} aliases inlined, {r1['start_bits'] / 8:.1f} -> {r1['end_bits'] / 8:.1f} B "
        f"ideal; ast-equivalent")
    tree_m1, tsteps = m1_forced(m0, tree)          # the tree's c.py's own inline set, like a seed's
    assert m1_equivalent(m0, tree_m1, tsteps)
    (FORMS / "tree.m1.py").write_text(tree_m1)
    same = {x["label"] for x in tsteps} == {x["label"] for x in r1["steps"]}
    log(f"  the tree's c.py: M1 forced to its inlines, {len(tsteps)} aliases inlined (the fresh M1 "
        f"{len(r1['steps'])}); ast-equivalent; its inline set {'equals' if same else 'differs from'} the fresh "
        f"M1's{', the same text' if tree_m1 == m1 else ''}")
    starts = sorted(((sc(t), n, t, r, f) for n, t, r, f in make_starts(m0, m1, len(r1["steps"]), pb, tree,
                                                                      tree_m1)), key=lambda x: x[0])
    log(f"  starts, best first: {', '.join(f'{n} {b / 8:.1f} B' for b, n, _, _, _ in starts)}; sweeps <= {SWEEPS}, "
        f"passes <= {PASSES}; start jobs {START_JOBS}, scorer workers per start {WORKERS}")
    done, base_of = [], {}
    for (_, name, text, rep, base), (c, r) in zip(starts, run_starts(starts, pb, sc, ex)):
        r["transfer"] = rep
        done.append((c, r))
        base_of[name] = base
        log(f"start {name} done: {r['start_bits'] / 8:.1f} -> {r['bits'] / 8:.1f} B ideal ({r['bits']:.1f} bits), "
            f"{r['bytes']} B, sha256 {r['sha256'][:16]}, {len(r['passes'])} passes, {r['wall_s']:.0f} s")
    c, kept = min(done, key=lambda d: (d[1]["bits"], d[1]["start"] != "tree", d[1]["bytes"]))
    table = [dict(start=r["start"], start_bits=r["start_bits"], bits=r["bits"], bytes=r["bytes"],
                  sha256=r["sha256"], passes=len(r["passes"]), wall_s=r["wall_s"]) for _, r in done]
    log("  start                       bits at start   bits at end     bytes  sha256            passes")
    for t in table:
        log(f"  {t['start']:<26} {t['start_bits']:>13.1f} {t['bits']:>13.1f} {t['bytes']:>9}  {t['sha256'][:16]}  "
            f"{t['passes']}{'   <- kept' if t['start'] == kept['start'] else ''}")
    return c, dict(primer=dict(bytes=len(pb), sha256=sha(pb), orders=list(ORDERS), s2=pbuild["s2"],
                               typed_total=pbuild["typed_total"],
                               r2_payload_bytes=pbuild["r2_payload_bytes"]),
                   m0=dict(moved=moved, bytes=len(m0.encode()), sha256=sha(m0), equivalence=e0),
                   m1=dict(r1, bytes=len(m1.encode()), sha256=sha(m1)),
                   tree_m1=dict(steps=tsteps, bytes=len(tree_m1.encode()), sha256=sha(tree_m1),
                                inline_set_equals_fresh=same),
                   starts_table=table, kept_start=kept["start"], starts=[r for _, r in done],
                   start_execution=dict(jobs=START_JOBS, workers_per_start=WORKERS,
                                        method="spawn" if START_JOBS > 1 else "serial",
                                        aggregation_order=[name for _, name, _, _, _ in starts])), \
        base_of[kept["start"]], tree_m1


def make_typed():
    """stage1/make_typed.py, loaded by path for r2_payload (cm2_enc.encode of
    the bundle under b.py at the tuple: the R2 payload's exact bytes);
    sys.path as before afterwards."""
    keep = list(sys.path)
    try:
        return load("make_typed", BOOT / "stage1" / "make_typed.py")
    finally:
        sys.path[:] = keep


def remember(c, pb, bits, r2):
    """The memory of configurations (2026-11-06): a c.py written to the tree
    is copied to SEEDS/<sha256[:16]>.py and gets a line in SEEDS/README.md."""
    f = SEEDS / f"{sha(c)[:16]}.py"
    if not f.exists():
        f.write_text(c)
    with open(SEEDS / "README.md", "a") as fh:
        fh.write(f"- {f.name}: {time.strftime('%Y-%m-%d %H:%M')}, {len(c.encode()):,} B, sha256 {sha(c)}; "
                 f"make_c under the primer sha256 {sha(pb)}: {bits:.1f} ideal bits, R2 payload {r2:,} B.\n")
    log(f"remembered: {shown(f)} and its line in {shown(SEEDS / 'README.md')}")


def shown(p):
    """P relative to the repository when it lies inside, else absolute."""
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)


def write_prov(rec, seeds_entry):
    """make_c.prov.json beside make_c.json (since 2026-11-08, card 12 of
    PIPELINE-REVIEW-2026-11-08.md, bootstrap/prov.py), from make_c.json's
    values: the readable source, the primer and the tree's c.py by the
    sha256 the run read, the record's minified form, the seeds folder as
    the run started (seeds_entry); the checks the run asserted or logged;
    the two choices (the kept start, the write) with their rules."""
    ins = [prov.entry(ROOT / rec["readable"]["path"], rec["readable"]["sha256"], role="the source of record"),
           prov.entry(ROOT / rec["primer"]["path"], rec["primer"]["sha256"], role="the primer (the chain's upper b.py)"),
           prov.entry(HERE / "c.py", rec["tree"]["sha256"], role="the tree's c.py before the run", kind="start"),
           prov.entry(ROOT / rec["minified_r0550"]["record_form"], role="the record's minified-g form"),
           seeds_entry]
    checks = [prov.check("CHECKS == holo's r0547 edges (check_edges)", rec["edges"]["identical"],
                         f"{rec['edges']['edges']} edges"),
              prov.check("the constants against holo (check_constants)", True),
              prov.check("the minifier's calibration on r0550 (calibrate_minifier)", True,
                         f"{rec['minified_r0550']['bytes']} B, checked {rec['minified_r0550']['checked']}"),
              prov.check("r2_payload(the tree's c.py) == the chain build's", True,
                         f"{rec['tree']['r2_payload_bytes']} B"),
              prov.check("the M3 map: the kept text a rename of its M1 form (rename_equivalent)",
                         (rec.get("m3") or {}).get("map") is not None,
                         (rec.get("m1_to_c") or {}).get("error"))]
    decisions = [prov.decision("the kept start", "the start whose descent ends with the fewest full-evaluation "
                               "bits under the primer", rec["output"]["start"]),
                 prov.decision("start execution", "all prepared starts keep the same search and proof budgets; "
                               "process scheduling preserves original aggregation order", rec["start_execution"]),
                 prov.decision("the write", "when c_readable.py is the source make_c.json recorded, c.py is "
                               "replaced only when the output's bits under the primer are below the tree's; "
                               "when a recorded source changed, the output is written whatever its size; "
                               "without a record the same bits rule decides; equal texts write nothing "
                               "(write_rule, 2026-11-09/10)", rec["verdict"])]
    return prov.write(BUILD / "make_c.json", Path(__file__).resolve(), ins, checks, decisions)


def main():
    t0 = time.time()
    out = HERE / "c.py"
    seeds_entry = prov.entry(SEEDS, role="the seeds as the run started", kind="start")   # before remember() adds one; kind start: a start, not an input status.py re-checks (the run itself writes here)
    prev = out.read_text()
    if "fresh" not in STARTS and "tree" not in STARTS and \
            not any(p.read_text() != prev for p in SEEDS.glob("*.py")):
        raise SystemExit(f"make_c: --starts {','.join(STARTS)} has nothing to start from: no seed in {SEEDS} "
                         "differs from the tree's c.py")
    try:                                  # the record of the tree's c.py, before this run replaces it
        record = json.loads(RECORD.read_text())
    except (OSError, ValueError):
        record = None
    logpath = open_log(BUILD, RUN)
    stream_log(logpath)                   # every line from here on, as it comes (make_c.log -> it)
    FORMS.mkdir(parents=True, exist_ok=True)
    log(f"make_c run {RUN}: log {shown(logpath)}, forms {shown(FORMS)}/")
    rec = {}
    readable = SOURCE.read_text()
    edges = check_edges(SOURCE, ROW_NEW)
    assert edges["identical"], ("CHECKS != holo's r0547 edges", {k: edges[k] for k in ("edges", "holo_edges")})
    log(f"(b') source stage3/c_readable.py ({len(readable.encode())} B, sha256 {sha(readable)[:16]}): "
        f"checks == holo r0547 edges ({edges['edges']})")
    consts = check_constants(SOURCE, edges)
    rec.update(edges={k: v for k, v in edges.items() if k != "lfsr"}, constants=consts, readable=dict(path=str(SOURCE.relative_to(ROOT)), bytes=len(readable.encode()),
                                          sha256=sha(readable)))
    ming_old = calibrate_minifier()
    ming = MS.minify(readable, True)
    (FORMS / "r0550.minified-g.py").write_text(ming_old)
    (FORMS / "r0547.minified-g.py").write_text(ming)
    checked = calibration_checked()
    log(f"(c) minified-g: r0550 {len(ming_old.encode())} B (checked {checked}), r0547 {len(ming.encode())} B")
    rec.update(minified_r0550=dict(bytes=len(ming_old.encode()), sha256=sha(ming_old),
                                  record_form=str(RECORD_MING.relative_to(ROOT)), checked=checked),
               minified_r0547=dict(bytes=len(ming.encode()), sha256=sha(ming)))
    ex = ThreadPoolExecutor(WORKERS)
    pb, pbuild = primer()
    mt = make_typed()
    r2_tree = len(mt.r2_payload(prev.encode(), pb, ORDERS))
    assert r2_tree == pbuild["r2_payload_bytes"], ("r2_payload(c.py) != the chain's", r2_tree, pbuild)
    try:
        c, rp, kept_m1, tree_m1 = pipeline(ming, pb, pbuild, ex, prev)
    finally:
        ex.shutdown(wait=True)
    rec.update(rp, primer=dict(rp["primer"], path=str(PRIMER.relative_to(ROOT))))
    sc = Scorer(pb, ORDERS)
    tb, ob = sc(prev), sc(c)
    r2_out = r2_tree if c == prev else len(mt.r2_payload(c.encode(), pb, ORDERS))
    log(f"(d') the tree's c.py {sha(prev)[:16]}: {tb:.1f} bits, {len(prev.encode())} B, R2 payload {r2_tree} B; "
        f"the output ({rp['kept_start']}) {sha(c)[:16]}: {ob:.1f} bits, {len(c.encode())} B, R2 payload {r2_out} B")
    rule = write_rule(c, prev, ob, tb, sha(readable), record, DRY)
    verdict = rule["verdict"]
    if rule["source_changed"]:
        log(f"(d') the source changed since the record ({shown(RECORD)}: "
            f"{(rule['record_sha256'] or 'no record')[:16]}, now {sha(readable)[:16]}): the tree's c.py is "
            "another source's, so the output is written whatever its bits")
    if c == prev:
        log("(d') identical: nothing written")
    elif rule["source_changed"]:
        log(f"(d') the output {'wins' if ob < tb else 'loses'} by {abs(tb - ob):.1f} bits ({abs(tb - ob) / 8:.1f} B) "
            f"against the old source's c.py: {verdict}")
    elif rule["write"]:
        log(f"(d') the output wins by {tb - ob:.1f} bits ({(tb - ob) / 8:.1f} B): {verdict}")
    else:
        log(f"(d') the output loses by {ob - tb:.1f} bits ({(ob - tb) / 8:.1f} B): the tree's c.py stays")
    now = c if rule["write"] else prev            # the winner (in --dry: what would be written)
    written = rule["write"] and not DRY
    in_tree, form = (c, kept_m1) if written or c == prev else (prev, tree_m1)
    try:                                          # the text in the tree from its start's M1 form
        e = rename_equivalent(form, in_tree, with_map=True)
    except AssertionError as x:                   # the tree's c.py of an older source: no rename of M1
        log(f"(d') the tree's c.py is not a rename of its forced M1 form ({x}): make_c.json has no m3 map")
        e = dict(renamed_attributes=None, error=str(x))
    last = next(r for r in rp["starts"] if r["start"] == rp["kept_start"])["passes"]
    last = last[-1] if last else {}
    rec.update(m2=last.get("m2"), m4=last.get("m4"),
               m3=dict(last.get("m3") or {}, map=e["renamed_attributes"], of_sha256=sha(in_tree),
                       from_m1_sha256=sha(form)),
               m1_to_c={k: v for k, v in e.items() if k != "renamed"})
    rec.update(tree=dict(bytes=len(prev.encode()), sha256=sha(prev), bits=tb, r2_payload_bytes=r2_tree),
               output=dict(start=rp["kept_start"], bytes=len(c.encode()), sha256=sha(c), bits=ob,
                           r2_payload_bytes=r2_out),
               verdict=verdict, c_py=dict(bytes=len(now.encode()), sha256=sha(now), lines=len(now.splitlines())),
               source=dict(changed=rule["source_changed"], record_sha256=rule["record_sha256"],
                           sha256=sha(readable), record=shown(RECORD)),
               run_start=RUN, forms=shown(FORMS), log=shown(logpath),
               starts_run=list(STARTS), seeds=shown(SEEDS),
               sweeps=SWEEPS, passes=PASSES, dry=DRY, workers=WORKERS, start_jobs=START_JOBS,
               wall_s=round(time.time() - t0, 1))
    log(f"c.py {len(now.encode())} B, sha256 {sha(now)[:16]} ({verdict}); {time.time() - t0:.0f} s")
    land(BUILD / "make_c.json", rec, out, c if written else None)   # the record first, then c.py
    write_prov(rec, seeds_entry)                  # since 2026-11-08 (card 12): make_c.prov.json, additive
    if written:
        remember(c, pb, ob, r2_out)
    LOG_FILE.close()                        # make_c.log holds every line, streamed since the start


if __name__ == "__main__":
    if A.repin_anchor:
        repin()
    elif A.provenance:
        provenance()
    else:
        main()
