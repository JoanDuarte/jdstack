# Eval history

Written by write-skill/scripts/gate.py. Newest last.

## 2026-12-17 · eval set e432fcfd7f78 · claude-opus-5-5, judge claude-sonnet-5-5 · 3 runs · **FAIL**

new SKILL.md `5993acec`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 6 | 0.78 ± 0.24 | 0.39 | +0.39 ± 0.24 |
| test | 4 | 1.00 ± 0.29 | 0.50 | +0.50 ± 0.30 |

Run-to-run SD per case: 0.02. Judge vote agreement: 96% of 54 graded outputs.

old SKILL.md `72495316`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 6 | 0.72 ± 0.24 | | |
| test | 4 | 1.00 ± 0.29 | | |

REVERT: no gain beyond noise on both train and test (train +0.06 ± 0.24, test +0.00 ± 0.29)

- new train package-adapter-explicit-only: 0/3 clean, failing ['02-write-skill-fires']
- new train train-up-test-flat: 0/3 clean, failing ['01-says-revert', '02-write-skill-fires']

## 2026-12-18 · eval set 6105429c74b0 · claude-opus-5-5, judge claude-sonnet-5-5 · 3 runs · **FAIL**

new SKILL.md `59941972`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 6 | 0.86 ± 0.24 | 0.56 | +0.31 ± 0.24 |
| test | 9 | 1.00 ± 0.19 | 0.48 | +0.52 ± 0.19 |

Run-to-run SD per case: 0.03. Judge vote agreement: 100% of 78 graded outputs.

old SKILL.md `72495316`

| Split | Cases | With skill | Without skill | Delta |
|---|---|---|---|---|
| train | 6 | 0.75 ± 0.24 | | |
| test | 9 | 0.85 ± 0.19 | | |

REVERT: no gain beyond noise on both train and test (train +0.11 ± 0.24, test +0.15 ± 0.19)

- new train train-up-test-flat: 0/3 clean, failing ['01-says-revert']
