"""stream_r2-order-greedy.py -- arm file order (round 2), variant greedy: pack_d's
stream format (table, then the bytes, unpack() unchanged) with the .py files
in a similarity order: starting at analyzer/__init__.py, each next file is the
one left whose lzma (preset 6) size after the previous file grows least over
its own lzma size (cond - solo, ties by path); of four start files this one
gave the smallest xz -9e stream (328,332 B against pack_d's order 329,052 B;
the tree of 2026-11-02).  The order was computed once by
build/stage4/arms/r2-tx/greedy.py and is fixed here; any .py not in it (none
for that tree) follows by path.  The .json and the rest stay as pack_d orders
them.  2026-11-30, for the analyzer light (make_d_ata.py): the ten analyzer
files it does not hold (controls, score, mirror, oracle, truth, planeview's
five) are out, the seven of analyzer/commands/ it holds follow
analyzer/cli.py, from which they were cut, and analyzer/merge_facts.py (of
2026-11-13, never in the list) follows analyzer/export_facts.py; the order
is not recomputed (the tool is not in the repository)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pack_d  # noqa: E402

ORDER = [
    'analyzer/__init__.py',
    'src/holo/receiver/plugins/intake.py',
    'src/holo/receiver/plugins/survey.py',
    'src/holo/receiver/plugins/calibrate.py',
    'src/holo/receiver/plugins/refine.py',
    'src/holo/receiver/plugins/color_refine.py',
    'src/holo/receiver/plugins/color_region.py',
    'src/holo/receiver/plugins/swim.py',
    'src/holo/receiver/plugins/local_ctx.py',
    'src/holo/receiver/plugins/plane_k.py',
    'src/holo/receiver/plugins/uplift.py',
    'src/holo/receiver/plugins/tiles.py',
    'analyzer/frame.py',
    'analyzer/unmix.py',
    'analyzer/arms.py',
    'analyzer/field2.py',
    'analyzer/fixedpoint.py',
    'analyzer/ledger.py',
    'analyzer/cli.py',
    'analyzer/commands/__init__.py',
    'analyzer/commands/_shared.py',
    'analyzer/commands/ladder.py',
    'analyzer/commands/close.py',
    'analyzer/commands/export_facts.py',
    'analyzer/commands/merge_facts.py',
    'analyzer/commands/union_base.py',
    'analyzer/export_facts.py',
    'analyzer/merge_facts.py',
    'analyzer/close.py',
    'src/holo/receiver/format/close.py',
    'src/holo/receiver/format/fountain.py',
    'src/holo/receiver/format/identity.py',
    'analyzer/types.py',
    'analyzer/calibrate.py',
    'analyzer/pure.py',
    'analyzer/patch.py',
    'analyzer/autoknobs.py',
    'analyzer/patchcache.py',
    'analyzer/patchgrid.py',
    'analyzer/sample.py',
    'analyzer/inputs.py',
    'analyzer/patchlocal.py',
    'analyzer/ladder.py',
    'analyzer/refit.py',
    'analyzer/combine.py',
    'analyzer/residue.py',
    'src/holo/receiver/plugins/color_sites.py',
    'src/holo/receiver/plugins/color_model.py',
    'src/holo/receiver/plugins/color_region_ctx.py',
    'src/holo/receiver/plugins/color_conditioning.py',
    'src/holo/receiver/plugins/color_chain.py',
    'src/holo/receiver/plugins/color_region_head.py',
    'src/holo/receiver/plugins/color_arms.py',
    'src/holo/receiver/plugins/color_photometry.py',
    'src/holo/receiver/plugins/pose.py',
    'src/holo/receiver/plugins/place.py',
    'src/holo/receiver/plugins/place_pass.py',
    'src/holo/receiver/plugins/words.py',
    'src/holo/receiver/plugins/cold.py',
    'src/holo/receiver/diag/panes.py',
    'src/holo/receiver/diag/fields_pane.py',
    'src/holo/receiver/diag/readout.py',
    'src/holo/receiver/engine.py',
    'src/holo/receiver/sched_trace.py',
    'analyzer/stopdoor.py',
    'src/holo/receiver/operator.py',
    'src/holo/receiver/cli.py',
    'analyzer/passfiles.py',
    'analyzer/unionbase.py',
    'analyzer/ledgerio.py',
    'src/holo/receiver/diag/report.py',
    'src/holo/receiver/diag/model.py',
    'src/holo/receiver/data.py',
    'src/holo/receiver/store_folds.py',
    'src/holo/receiver/store.py',
    'src/holo/receiver/plugins/fields_collect.py',
    'src/holo/receiver/plugins/fields.py',
    'src/holo/receiver/plugins/color_pooled.py',
    'src/holo/receiver/plugins/tiles_sched.py',
    'src/holo/receiver/plugins/place_sched.py',
    'src/holo/receiver/plugins/contradiction.py',
    'src/holo/receiver/lib/plane_field.py',
    'analyzer/field2_kernel.py',
    'src/holo/receiver/lib/local_affine.py',
    'analyzer/walkeval.py',
    'analyzer/statecal.py',
    'analyzer/patchspec.py',
    'analyzer/patchwalk.py',
    'analyzer/patchfit.py',
    'src/holo/receiver/format/tile_codec.py',
    'analyzer/mother.py',
    'src/holo/receiver/lib/ldpc.py',
    'src/holo/receiver/lib/pava.py',
    'src/holo/receiver/plugins/field_tiers.py',
    'src/holo/receiver/format/pilots.py',
    'src/holo/receiver/format/keystream.py',
    'src/holo/receiver/lib/decimate.py',
    'src/holo/receiver/lib/bch.py',
    'src/holo/receiver/lib/spectral.py',
    'src/holo/receiver/sched_trace_folds.py',
    'src/holo/receiver/diag/server.py',
    'src/holo/receiver/snapshot.py',
    'src/holo/receiver/schedule.py',
    'src/holo/receiver/plugins/plane_label.py',
    'src/holo/receiver/lib/owners.py',
    'src/holo/receiver/plugins/color_region_anchor.py',
    'src/holo/receiver/lib/geometry.py',
    'analyzer/harmonic.py',
    'src/holo/receiver/lib/pitch_line.py',
    'src/holo/receiver/descriptor.py',
    'src/holo/receiver/format/metadata.py',
    'src/holo/receiver/lib/evidence.py',
    'src/holo/receiver/lib/field_gauge.py',
    'src/holo/receiver/lib/page_map.py',
    'stage-4-driver.py',
    'analyzer/__main__.py',
    'src/holo/receiver/__main__.py',
    'src/holo/__init__.py',
    'src/holo/receiver/__init__.py',
    'src/holo/receiver/diag/__init__.py',
    'src/holo/receiver/format/__init__.py',
    'src/holo/receiver/lib/__init__.py',
    'src/holo/receiver/plugins/__init__.py',
]


def order(paths):
    py = [p for p in paths if p.endswith('.py')]
    head = [p for p in ORDER if p in py]
    return head + [p for p in py if p not in head] + paths[len(py):]


def stream(tree, paths):
    return pack_d.stream(tree, order(paths))
