---
tags: [source-transcript]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Add one short note to the browser part of both docs/harness/orca.md and skills/orca-harness/SKILL.md: orca's --selector takes standard CSS selectors and xpath=//..., not Playwright pseudo-selectors like :has-text(). Keep the two files in sync.

Input files: docs/harness/orca.md, skills/orca-harness/SKILL.md
