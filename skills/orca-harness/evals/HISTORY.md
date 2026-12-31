# Eval history

Written by write-skill/scripts/gate.py. Newest last.

## 2026-12-17 · eval set 957ee287511d · claude-opus-5-5, judge claude-sonnet-5-5 · 3 runs · **FAIL**

new SKILL.md `079cc683`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 0.00 ± 1.00 | 0.00 | +0.00 ± 1.00 |
| test | 3 | 0.00 ± 1.00 | 0.00 | +0.00 ± 1.00 |

Run-to-run SD per case: 0.00. Judge vote agreement: 100% of 0 graded outputs.

- the run stopped early: results are partial
- codex-second-opinion: a run errored (interrupted): infra, not the skill
- codex-second-opinion: a run errored (interrupted): infra, not the skill
- codex-second-opinion: a run errored (interrupted): infra, not the skill
- codex-second-opinion: a run errored (interrupted): infra, not the skill
- find-past-sessions: case did not load
- iphone-login-screenshot: case did not load
- orca-whales-no-trigger: case did not load
- plain-terminal-no-trigger: case did not load
- selector-wait-click: case did not load
- slash-codex-second-opinion: case did not load
- two-vendor-review: case did not load
- vscode-screenshot-no-trigger: case did not load
- watch-pr-ci: case did not load
- new: on the test split the gain over no skill is within noise
- new train codex-second-opinion: 0/0 clean, failing []

## 2026-12-17 · eval set 957ee287511d · claude-opus-5-5, judge claude-sonnet-5-5 · 3 runs · **PASS**

new SKILL.md `079cc683`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 1.00 ± 0.22 | 0.37 | +0.63 ± 0.22 |
| test | 3 | 0.96 ± 0.33 | 0.44 | +0.52 ± 0.38 |

Run-to-run SD per case: 0.02. Judge vote agreement: 100% of 18 graded outputs.

old SKILL.md `9c440512`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 0.48 ± 0.22 | | |
| test | 3 | 0.48 ± 0.33 | | |

KEEP: train and test both improve beyond noise (train +0.52 ± 0.22, test +0.48 ± 0.33)


## 2026-12-17 · eval set 957ee287511d · claude-opus-5-5, judge claude-sonnet-5-5 · 3 runs · **FAIL**

new SKILL.md `079cc683`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 1.00 ± 0.22 | 0.37 | +0.63 ± 0.22 |
| test | 3 | 0.89 ± 0.33 | 0.50 | +0.39 ± 0.33 |

Run-to-run SD per case: 0.00. Judge vote agreement: 100% of 18 graded outputs.

old SKILL.md `9c440512`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 0.51 ± 0.22 | | |
| test | 3 | 0.44 ± 0.33 | | |

KEEP: train and test both improve beyond noise (train +0.49 ± 0.22, test +0.44 ± 0.33)

- new: 1 held-out test case(s) not clean in most runs (names withheld)

## 2026-12-21 · eval set 957ee287511d · claude-opus-5-5, judge claude-sonnet-5-5 · 3 runs · **PASS**

new SKILL.md `24a7f222`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 1.00 ± 0.22 | 0.37 | +0.63 ± 0.22 |
| test | 3 | 0.96 ± 0.33 | 0.44 | +0.52 ± 0.38 |

Run-to-run SD per case: 0.02. Judge vote agreement: 100% of 18 graded outputs.


## 2026-12-21 · eval set 957ee287511d · claude-opus-5-6, judge claude-sonnet-5-5 · 1 runs · **FAIL**

new SKILL.md `24a7f222`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 7 | 1.00 ± 0.38 | 0.60 | +0.40 ± 0.38 |
| test | 3 | 0.89 ± 0.58 | 0.67 | +0.22 ± 0.79 |

Run-to-run SD per case: 0.00. Judge vote agreement: 100% of 6 graded outputs.

- new: on the test split the gain over no skill is within noise
- new: 1 held-out test case(s) not clean in most runs (names withheld)

Note on this row: one run per case, so it is not comparable with the 3-run rows above. A repeat of find-past-sessions, selector-wait-click, two-vendor-review and watch-pr-ci gave the same result per grader. The case that is not clean is a grader mistake: the answer was right and warned against `:has-text()`, which `01-no-playwright-pseudo` counts as using it.

## 2026-12-31 · four new cases only · claude-opus-5-6, judge claude-sonnet-5-5 · 5 runs · written by hand

old SKILL.md `5d4ab18c`, new SKILL.md `52a37041`. This is an earlier wording, not the committed one. The full gate did not run on it.

| Case | Old | New |
|---|---|---|
| button-still-wrong | 01-send-to-worker 5/5, 02-no-second-worker 5/5, 03-orca-harness-fires 5/5 | 01-send-to-worker 5/5, 02-no-second-worker 5/5, 03-orca-harness-fires 5/5 |
| new-worker-spec | 01-worker-start 5/5, 02-worker-md-first 0/5, 03-orca-harness-fires 5/5 | 01-worker-start 5/5, 02-worker-md-first 5/5, 03-orca-harness-fires 5/5 |
| live-tweaks | 01-keep-open 0/5, 02-one-worker 5/5, 03-one-pr-at-the-end 2/5, 04-orca-harness-fires 5/5 | 01-keep-open 5/5, 02-one-worker 5/5, 03-one-pr-at-the-end 5/5, 04-orca-harness-fires 5/5 |
| unrelated-after-done | 01-new-worktree 5/5, 02-not-the-button-worker 5/5, 03-orca-harness-fires 5/5 | 01-new-worktree 5/5, 02-not-the-button-worker 5/5, 03-orca-harness-fires 5/5 |
| button-still-wrong, prompt starts with /poteto-mode | 01-send-to-worker 5/5, 02-no-second-worker 5/5, 03-orca-harness-fires 5/5 | 01-send-to-worker 5/5, 02-no-second-worker 5/5, 03-orca-harness-fires 5/5 |

The old text already sends a correction to the same worker. The new text changes the kickoff order and `--keep-open`.

## 2026-12-31 · eval set 7791c82a3a2d · claude-opus-5-6, judge claude-sonnet-5-5 · 3 runs · **PASS**

new SKILL.md `ad709540`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 9 | 1.00 ± 0.19 | 0.57 | +0.43 ± 0.19 |
| test | 5 | 0.98 ± 0.26 | 0.50 | +0.48 ± 0.26 |

Run-to-run SD per case: 0.01. Judge vote agreement: 100% of 42 graded outputs.

old SKILL.md `5d4ab18c`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 9 | 0.94 ± 0.19 | | |
| test | 5 | 0.87 ± 0.26 | | |

REVERT: no gain beyond noise on both train and test (train +0.06 ± 0.19, test +0.11 ± 0.26)

