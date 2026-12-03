# e044_colour_head_cmy: commands

The records, copied read-only into `scratch/e044-cmy/` (each folder holds the
run's `events.jsonl`, `report.json`, `argv`, `tree` and `decode.log`; ctxfit-A
and ctxfit-B also their `facts.npz`, M2 its `launched-at.txt`):

| folder | copied from | sheet, machine, tree |
|---|---|---|
| `scratch/e044-cmy/ctxfit-A` | machine 5 share `<volume>/scratch/e044/ctxfit-A/rundir.14415` | sheet A (c2-cmy-r0775x0700@53x37), one capture, machine 5, 18 workers, main at 8efe4c74 (2026-11-22) |
| `scratch/e044-cmy/M2` | `<volume>/scratch/e044/M2/rundir` | sheet A, one capture, machine 1, 8 workers, tree 6e8a61d0 (2026-10-12) |
| `scratch/e044-cmy/ctxfit-B` | machine 5 share `<volume>/scratch/e044/ctxfit-B/rundir.14591` | sheet B (c3-cmy-r0850@35x24), both captures, --complete, machine 5, 18 workers, main at 8efe4c74 (2026-11-22) |
| `scratch/e044-cmy/M3` | machine 4 share `<volume>/e044/M3/rundir.30447` | sheet B (c3-cmy-r0850@35x24), both captures, --complete, machine 4, 14 workers, tree 2abb8316 (2026-10-12) |

The decodes' own command lines are each folder's `argv`. The copies under `scratch/e044-cmy/`
went with the worktree on 2026-11-23; `runs/` keeps the small products and `PROVENANCE.tsv` the
size and sha256 of the big files on the shares, from which the copies are remade for the
commands below.

Sheet A's tables, from the worktree root (standard library only, one read-only
pass over each `events.jsonl`, plus each `decode.log`'s plugin table for the
check):

    env/bin/python measure/e044_colour_head_cmy/compare_cmy.py \
        scratch/e044-cmy/ctxfit-A scratch/e044-cmy/M2 > measure/e044_colour_head_cmy/tables_A.md

(`tables_A.md` carries the command as its first line, an HTML comment; so does `tables_B.md`.)

Sheet B's tables, in the same way:

    env/bin/python measure/e044_colour_head_cmy/compare_cmy.py \
        scratch/e044-cmy/ctxfit-B scratch/e044-cmy/M3 > measure/e044_colour_head_cmy/tables_B.md

The control that would isolate the two changes, NOT RUN (the owner's call): sheet A on
machine 5 from an export of fbcc2870's src (identical to aeb70b03's, the tree just before
the growth rule and the two-pass fit), the same flags and machine as ctxfit-A; the
`-P -m holo.receiver` form because confetti3.py puts the checkout's own src first on
sys.path, and the export by machine 5's git. One line, at machine 5's prompt in ~/src/paper:

    cd ~/src/paper && mkdir -p scratch/e044/trees/base scratch/e044/base-A && git archive fbcc2870 src | tar -x -C scratch/e044/trees/base && PYTHONPATH=scratch/e044/trees/base/src:. env/bin/python -P -m holo.receiver decode scratch/e044/captures/E044-A-c2-cmy-r0775x0700-hp-scan.tiff --dpi 2400 --format c2-cmy-r0775x0700@53x37 --max-pages 1 --workers 18 --diag 8023 --run-dir scratch/e044/base-A/rundir --out scratch/e044/base-A/payload.bin 2>&1 | tee -i scratch/e044/base-A/decode.log

Its record, copied to `scratch/e044-cmy/base-A`, reads against ctxfit-A with the same
command as sheet A's tables.
