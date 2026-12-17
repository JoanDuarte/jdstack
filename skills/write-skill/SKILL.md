---
name: write-skill
description: "Decide whether a rule or workflow should become a skill at all, pick its level and shape, write a description that triggers, and gate it on evals run with and without the skill. Use before creating or rewriting any skill or SKILL.md: \"make a skill for...\", \"turn this into a skill\", \"write a skill so agents never...\", \"armá una skill\", \"convertí esto en una skill\". Use it before skill-creator. Not for using an existing skill, for a hook or setting asked for by name, or for questions about how skills work."
---

# Write a skill

A skill only advises, and every later agent follows what it says. A skill is done only when its evals pass.

## 1. Pick the piece

Stop at the first yes:

1. Can the code prevent it (a type, one shared function, the folder layout)? Change the code.
2. Can a machine check it by reading the repo? Test, lint rule, or CI step.
3. Must an agent action be blocked, or must something always run after edits or before finishing? Hook, or deny the tool.
4. Must the output always come out the same? Script or template.
5. Is it how to do a task that repeats and was explained at least twice? Skill. If a skill for that task exists, add one line to it instead.
6. Otherwise, one line in `AGENTS.md`, and only if an agent would act differently without it.

When someone asks for a skill and an earlier question says yes, build that piece and say why. A skill can sit beside the check to explain it, never replace it.

## 2. Pick the level

- **General:** it helps in any repo. Put it in jdstack at `skills/<name>/`.
- **Repo-only:** it is about one repo's code or process. Put it at `<repo>/.agents/skills/<repo>-<name>/`. The repo prefix keeps it apart from installed jdstack skills. If `.claude/skills/` holds one symlink per skill, add one for it.

## 3. Shape

- Move long material to `references/`. Put steps that must come out the same in `scripts/`, called by path.
- Name other skills instead of restating them.
- Leave the skill model-invoked. Add `disable-model-invocation: true` only when it must run only when asked by name. In jdstack, then run `python3 mirror-assets/codex-policy.py`.
- Write in English. Trigger phrases include the Spanish ones people type.

## 4. Description

- Say what the skill does in one clause.
- List the phrases people actually type to ask for it.
- Name at least one "Not for" request: each nearby skill's request, or the closest request this skill must not take.

## 5. Evals

Each case is a folder `evals/<case>/` with `prompt.md`, `case.yaml`, and `graders/`, the format `claude plugin eval` reads. Copy the shapes from [`references/case-template.md`](references/case-template.md).

Source cases in this order, and tag each with its source: real requests from transcripts of the same workspace, with names and private details removed; bug reports; 5 to 10 hand-written cases; then synthetic ones.

- Task cases: prompts a user would type, each with its expected outcome. Grade with `regex` where text can decide. Otherwise use an `llm` grader holding one checkable claim.
- Trigger cases, one of them vague or in Spanish: a `tool_used` grader with `tool: Skill` and `input_match: <name>`.
- No-trigger near-misses that share words with the skill: the same grader with `min: 0` and `max: 0`.
- An explicit-only skill has no trigger cases. Its task prompts start with `/<name>`.

When the cases and graders are final, and before any run, run `python3 <this skill's dir>/scripts/gate.py <skill-dir> --freeze`. It draws a random train/test split. After that, a changed case or grader blocks the gate until you refreeze and rerun every version you compare. Commit the cases and `split.json` before the skill body. skill-creator can help draft the body. This gate replaces its eval loop.

Run `gate.py <skill-dir>`. It runs every case 3 times with and without the skill, judges with a model other than the one under test, and appends train and test scores with confidence intervals to `evals/HISTORY.md`. It passes only when the skill beats no skill beyond noise on the test split.

To fix a failure, read only the train failures the gate prints. Fix the behavior. Never paste a case into the skill. To change an existing skill, run `gate.py <skill-dir> --against <old SKILL.md>`, and keep the change only when it prints KEEP.

Without the `claude` CLI, run each case in a fresh subagent with and without the skill, and write the same table to `HISTORY.md` by hand. When a new model ships, rerun the gate with `--model <id>`. If the skill no longer beats no skill, delete it.

## 6. Finish

Run the **no-prose** skill on the skill folder. The gate is its ablation eval. If no-prose cut anything, rerun the gate.

Report the piece, its path, and the gate's `HISTORY.md` line.
