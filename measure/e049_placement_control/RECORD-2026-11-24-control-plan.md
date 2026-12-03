# The mint against the control's recorded plan: a proof of 2026-11-21, a record since 2026-11-24

What this was: `src/holo/receiver/tests/test_h3_steps_facts.py::test_the_mint_reproduces_the_control_s_recorded_plan`,
added with STEP-TERMS-PLAN F1 (6952c621, 2026-11-21) as the one-time proof that F1's mint hook
(`store_folds_steps._mint_windows`) changed nothing on real material. It read git-ignored scratch
material, so it skipped on main and in every lane without it. It left the suite on 2026-11-24 with
the owner's order on the branch's tests (docs/reviews/step-terms-tests-2026-11-24/PLAN.md, section 8:
no stored material; the dormant tests become dated records). Nothing of the material is committed.

## What it asserted

On a bench store of the control's format with no profile expected (no raster declared), the
control's capture folded and then the run's own `CaptureSurvey`:

- the windows the survey's fold minted, read back by `instance.window(wid)`, equal by value the
  run's recorded `Window` facts of depth 0, sorted by window id: every id, ordinal and support;
- 966 windows on both sides, 322 at each of the three levels.

## The material

| what | path (in the worktree, git-ignored) | bytes | sha256 |
|---|---|---|---|
| the control's snapshot, the untouched page 7 at 2400 dpi decoded 2026-11-20 (README.md, the first result) | `scratch/e049-placement/run-p7-unrepaired-2400.18101/facts.npz` | 3,749,514 | `b813377a115387737f0b41bd76bb7c77ed293a9effc529a4da7508c7963f6edb` |

The capture as the test built it: format `1i300-cmy8-r0775x0850x0700-p120-v1@52x36`, 2400 dpi, shape
28,064 x 20,416 px, three channels, platen backing 0.9, the levels of `intake.build_levels`.

## Last run

2026-11-24, in the worktree of branch `claude/placement-sawtooth-ea6003` at e031dc40: passed, 0.25 s.

## What holds the law per commit

- `test_h3_steps_facts.py::test_the_mint_mints_today_s_windows_in_today_s_order`: today's mint against a
  frozen copy of the pre-F1 loop (`_h3_facts.frozen_survey_fold`, ce0ae405) on a synthetic
  three-region survey, one with holes and one with an empty support.
- `test_expected_and_the_profile_first_the_survey_s_fold_mints` and
  `test_expected_and_the_survey_first_the_profile_s_fold_mints`: the same plan when a profile is
  expected, in either order of the two folds.
