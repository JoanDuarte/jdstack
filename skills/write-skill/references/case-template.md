# Eval case template

One case is one folder, `evals/<case-name>/`, named in lowercase with hyphens after what it checks. `claude plugin eval` reads this layout.

`prompt.md`: run settings, then the prompt exactly as a user types it. The first tag names the source: `source-transcript`, `source-bug-report`, `source-hand`, or `source-synthetic`.

```markdown
---
tags: [source-transcript]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

<the user's prompt>
```

`case.yaml`: the expected outcome, for a person reading the results.

```yaml
schema_version: "1.1"
name: <case-name>
expected_outcome: |
  <what a good result looks like>
```

`graders/NN-what-it-checks.md`: one check per file. A case needs at least one.

Text the answer must contain (`target: trace` searches every tool call too):

```markdown
---
type: regex
pattern: 'orchestration worker-start'
match: contains
---
```

A judgment, checked by a model that reads the whole run. Write one claim that is true or false, never a scale:

```markdown
---
type: llm
focus: trace
weight: 1
---

<one statement about the result that is true or false>
```

The skill loads (trigger case):

```markdown
---
type: tool_used
tool: Skill
input_match: <skill-name>
---
```

The skill stays quiet (no-trigger case):

```markdown
---
type: tool_used
tool: Skill
input_match: <skill-name>
min: 0
max: 0
---
```

Input files go in the case's `files/` folder. Add this `place-files.sh` next to `prompt.md` and name it in `case.yaml` under `context: scaffold_script: place-files.sh`:

```bash
#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
```
