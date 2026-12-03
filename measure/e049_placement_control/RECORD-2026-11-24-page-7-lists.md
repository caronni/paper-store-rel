# Page 7's line lists through the injection and the axis sign rule: proofs of 2026-11-21, a record since 2026-11-24

What these were: two tests of `src/holo/receiver/tests/test_h3_steps_facts.py` that read git-ignored
scratch material, so they skipped on main and in every lane without it:

- `test_inject_adds_the_port_s_page_7_profile_by_centre`, added with STEP-TERMS-PLAN F1 (6952c621,
  2026-11-21), on `inject.py` in this folder;
- `test_page_7_s_unread_columns_take_the_axis_sign_and_nothing_else_moves`, added with F5's axis sign
  rule (b7be28e1, 2026-11-21), on the list the content reader signed (27af745c).

They left the suite on 2026-11-24 with the owner's order on the branch's tests
(docs/reviews/step-terms-tests-2026-11-24/PLAN.md, section 8: no stored material; the dormant tests
become dated records). Nothing of the material is committed.

## What the injection test asserted

`inject.inject(port list, the control's facts.npz, OUT)`:

- OUT holds one `CaptureSteps` first and the snapshot's other facts after it, each equal by value
  to the input's, one fact more than the input;
- the profile's capture is the list's `scan_sha256` and the snapshot's capture; k = 2, measured,
  the list family 'edge', the along shift -0.5;
- 141 row lines and 101 column lines; 0 row joints and 8 column joints;
- three lines by hand (row lines 0 and 140, column line 49), each of more than two points: the
  cross coordinate as listed, the along coordinate the listed one minus 0.5, at float32; the first
  column joint at its listed `x_px` minus 0.5, its size the reading its sign names;
- a second injection into OUT refused ("already holds a CaptureSteps"); with `steps_only` the
  written snapshot is the profile alone, equal by value.

## What the axis sign rule test asserted

On the signed list read by `step_terms.from_v2_lines`:

- the 141 row lines all read loss (sign +1); of the 101 column lines 78 read loss by the content
  reader and 23 unread (sign 0, reader 'none');
- `store_folds_steps.axis_signs` gives those 23 the axis's loss sign (+1, reader 'axis') and nothing
  else moves: every other field of each line equal by value, the row axis and the column joints the
  same objects, the detector's profile untouched;
- the fact of the resolved profile carries +1 on all 141 and 101 lines, and equals by value the fact
  of the profile with those 23 signs set to +1 by hand.

## The material

| what | path (in the worktree, git-ignored) | bytes | sha256 |
|---|---|---|---|
| the port's page-7 list (2400 dpi) | `scratch/e049-steps-port/stage5-cmy8-2400-p7.port.lines.json` | 4,696,957 | `f940520ac43a7377a52210673689dccfb65e17152a5f77b35af87cab8696f000` |
| the same with the content reader's signs | `scratch/e049-steps-port/stage5-cmy8-2400-p7.sign.lines.json` | 4,986,025 | `1c8a17bfcdefa86adc90a45e901bb17900e0da0435282dc16cd697b0b63eb0ef` |
| the control's snapshot (RECORD-2026-11-24-control-plan.md) | `scratch/e049-placement/run-p7-unrepaired-2400.18101/facts.npz` | 3,749,514 | `b813377a115387737f0b41bd76bb7c77ed293a9effc529a4da7508c7963f6edb` |

## Last run

2026-11-24, in the worktree of branch `claude/placement-sawtooth-ea6003` at e031dc40: both passed,
1.21 s and 0.05 s.

## What holds the laws per commit

- The injection: `test_inject_prepends_the_port_s_profile_by_centre_and_keeps_the_rest` (a bench's
  snapshot and a synthetic list in the port's px-edge frame: the prepend, the rest unchanged, the
  along shift, both refusals, `steps_only`) and `test_inject_takes_the_lab_s_lists_by_centre_as_they_are`.
- The axis sign rule: `test_an_axis_the_rule_gives_no_sign_keeps_its_unread_lines_at_zero`,
  `test_a_loss_axis_signs_its_unread_lines_where_they_stand` and
  `test_a_gain_axis_gives_its_unread_lines_the_gain_reading_s_dots_and_end`.
