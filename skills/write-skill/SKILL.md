---
name: write-skill
description: "Decide whether a rule or workflow should become a skill at all, pick its level and shape, write a description that triggers, and gate it on evals run with and without the skill. Use before creating, packaging, or rewriting any skill or SKILL.md, including turning an existing doc into a skill, and when deciding from eval results whether a skill or a change to it should stay: \"make a skill for...\", \"turn this into a skill\", \"package this as a skill\", \"should I keep this skill change?\", \"write a skill so agents never...\", \"armá una skill\", \"convertí esto en una skill\". Use it before skill-creator. Not for using an existing skill, for a hook or setting asked for by name, or for questions about how skills work."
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

- Task cases: prompts a user would type, each with its expected outcome. Use `regex` graders where text can decide. Use `llm` graders with `focus: trace` only for judgment.
- Trigger cases, one of them vague or in Spanish: a `tool_used` grader with `tool: Skill` and `input_match: <name>`.
- No-trigger near-misses that share words with the skill: the same grader with `min: 0` and `max: 0`.
- An explicit-only skill has no trigger cases. Its task prompts start with `/<name>`.

Write and commit the cases before the skill body. skill-creator can help draft the body. This gate replaces its eval loop. When you rewrite a skill, run the gate on the old version first.

Run `python3 <this skill's dir>/scripts/gate.py <skill-dir>`. It checks the shape, runs every case 3 times with and without the skill, and appends the result to `evals/HISTORY.md`. Fix the skill until the gate passes. Change a grader only when the grader is wrong, and say so. Without the `claude` CLI, run each case in a fresh subagent with and without the skill, and write the same table to `HISTORY.md` by hand.

Commit `evals/` and `HISTORY.md` with the skill. When a new model ships, rerun the gate with `--model <id>`. If the skill no longer beats no skill, delete it.

## 6. Finish

Run the **no-prose** skill on the skill folder. The gate is its ablation eval. If no-prose cut anything, rerun the gate.

Report the piece, its path, and the gate's `HISTORY.md` line.
