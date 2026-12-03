# steps_sheets: commands

From the worktree root, <repo>.

The tree, exported once (5bab6779's src; HEAD e8064ac3 differs only in docs/TODO.md):

    T=scratch/steps-sheets/trees/src-5bab6779
    mkdir -p $T && git archive 5bab6779 src | tar -x -C $T && git rev-parse 5bab6779 > $T/AB-COMMIT

The captures checked against the records (size, existence of the controls), and hashed:

    python3 measure/steps_sheets/captures.py check

The chain, in the background with its log (started 2026-11-23T10:50:23Z):

    SRC=scratch/steps-sheets/trees/src-5bab6779/src TAG=5bab6779 \
        nohup measure/steps_sheets/chain.sh >> scratch/steps-sheets/logs/chain.out 2>&1 < /dev/null &

Watch: `scratch/steps-sheets/logs/chain.log` (a start and end line per run, `chain-done` at the end),
`scratch/steps-sheets/logs/control.log` (each run's start with its captures' sha256, cap, end with rc,
wall and status), `scratch/steps-sheets/logs/run-<name>-5bab6779.log` (the decode's log), and the
diag pane at http://localhost:8023/.

One sheet alone (the same runner): `SRC=... TAG=... measure/steps_sheets/run.sh NAME`
(`captures.py names` lists them; CAP_MIN, DRAIN_S, WORKERS, WAIT as in the precedent).

After the chain, the reading and the tables:

    PYTHONPATH=scratch/steps-sheets/trees/src-5bab6779/src:. env/bin/python \
        measure/steps_sheets/tables.py read 5bab6779
    env/bin/python measure/steps_sheets/tables.py tables 5bab6779
    env/bin/python measure/steps_sheets/panes.py scratch/steps-sheets/runs/*-5bab6779.*

One run dir alone: `PYTHONPATH=scratch/steps-sheets/trees/src-5bab6779/src:. python measure/steps_sheets/read.py RUN_DIR --log LOG --facts`.

## The dry run (no decode; the owner's correction of 2026-11-23)

2026-11-26: these commands need the tree before 2026-11-26 (commit `b838511a`): `dryrun.py one` is a
pointer since; today `./confetti.py sawtooth SCAN --dpi N --format REF` measures a capture into its
sawtooth file (`src/holo/receiver/docs/SAWTOOTH-SPLIT-2026-11-26.md` section 6).

Every capture of the entries given, three at a time, smallest first (in the background; log
`scratch/steps-sheets/dry/logs/dry.log`, one log per capture beside it):

    SRC=scratch/steps-sheets/trees/src-5bab6779/src measure/steps_sheets/dry.sh ENTRY [ENTRY ...]

One capture: `PYTHONPATH=scratch/steps-sheets/trees/src-5bab6779/src:. env/bin/python measure/steps_sheets/dryrun.py one ENTRY INDEX`.
The identity check against a decode of the same tree:

    PYTHONPATH=scratch/steps-sheets/trees/src-5bab6779/src:. env/bin/python \
        measure/steps_sheets/dryrun.py check ENTRY scratch/steps-sheets/runs/ENTRY-5bab6779.<pid>

## With the gate (42f04866)

The gate's tree, exported once:

    T=scratch/steps-sheets/trees/src-42f04866
    mkdir -p $T && git archive 42f04866 src | tar -x -C $T && echo 42f04866 > $T/AB-COMMIT

Then the gated dry run of every capture into `scratch/steps-sheets/dry-42f04866/` (its log
`dry-42f04866/logs/dry.log`) and the three gated decodes at 12-minute caps (`logs/chain.log`,
`logs/control.log`, `runs/<entry>-42f04866.<pid>/`), in one script, in the background with its log
(the orchestrator ran `scratch/steps-sheets/gate-measure.sh`, of which `gate_measure.sh` is a copy):

    nohup measure/steps_sheets/gate_measure.sh >> scratch/steps-sheets/logs/gate-measure.out 2>&1 < /dev/null &

which is:

    export SRC=scratch/steps-sheets/trees/src-42f04866/src TAG=42f04866
    DRY_ROOT=dry-42f04866 JOBS=3 measure/steps_sheets/dry.sh
    CAP_MIN=12 measure/steps_sheets/chain.sh ab-k-e048-strips-2400 ab-cmy-e048-cuts-2400 e049-1200-p3-twin

`DRY_ROOT` names the dry run's root beside `dry/` (dry.sh, dryrun.py, tables_dry.py); `chain.sh`
takes an explicit order on its command line. The gated dry run still writes its 450 px panes to
`panes/dry-<entry>-<capture12>.png`, over the before run's (the full-size panes stay in each
capture's folder).

## The tables, in this order

Each later script replaces its own section to the end of `tables.md`, and `tables.py` rewrites the
whole file, so they run in this order and all after any change:

    PY=env/bin/python
    PYTHONPATH=scratch/steps-sheets/trees/src-5bab6779/src:. $PY measure/steps_sheets/tables.py read 5bab6779
    $PY measure/steps_sheets/tables.py tables 5bab6779     # T1, T2, T2a, T3 (rewrites tables.md)
    $PY measure/steps_sheets/tables_dry.py                 # the Dry run, D0 to D4 (DRY_ROOT unset: dry/)
    $PY measure/steps_sheets/pass1_table.py                # the Pass-1 probe, P1 to P1c
    $PY measure/steps_sheets/tables_gate.py                # With the gate, G1 to G4

`tables_dry.py` reads the one overwritten before capture (ab-k-e048-strips-2400's c1fd98a63edd,
whose `dry/` folder holds the gated row's output) from the before decode's events and, for the
cells that event does not carry, from `tables.md` as committed at 15746db3 (`git show`, so it runs
inside the repository), marked with a dagger; its dry process's wall and peak RSS from the before
dry run's end line in `scratch/steps-sheets/dry/logs/dry.log`.

Then the Results of README.md are `tables.md` pasted below its title, every heading one level down.

## The pass-1 probe (the orchestrator's; its record under scratch/steps-sheets/pass1/)

Per survey region and axis on every dry-run capture, read-only, from the worktree root. It was meant
three at a time; macOS's bash 3.2 refused `wait -n` (`probe/all.log`), so every capture ran at once.
It wrote into the session's scratchpad; the copies are in `scratch/steps-sheets/pass1/probe/`:

    scratch/steps-sheets/pass1/pass1_all.sh
