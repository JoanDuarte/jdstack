# Eval history

Real coding tasks from merged PRs, run by hand, graded with hidden tests from the merged PR and a blind judge.

## 2026-12-21 · claude-opus-5-6, medium effort · judge claude-sonnet-5-6 · 6 small fixes, 2 runs per arm · **no measurable difference**

| | With skill | Without |
|---|---|---|
| Runs passing every hidden test | 10 of 12 | 10 of 12 |
| Judge, 1 to 5: scope, simplicity, tests | 4.00, 3.75, 4.25 | 4.17, 3.58, 4.00 |
| Mean cost and time per run | $1.17, 175 s | $0.95, 147 s |

Tasks: lc-checker #12 (two), #14; grain-lineups #6, #7, #20. Both arms failed the same task, and cost was higher with the skill in all six. Five tasks were passed by every run, so they are too easy to separate the arms. No run started a subagent or a todo list.
