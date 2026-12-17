---
tags: [source-transcript]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Package our Orca adapter (docs/harness/orca.md) as an installable skill at skills/orca-harness/SKILL.md. Give it frontmatter with name orca-harness, a description that says to use it when running inside Orca, and disable-model-invocation: true to match the other skills. Keep the body self-contained so it works after install.

Input files: docs/harness/orca.md, skills/tdd/SKILL.md
