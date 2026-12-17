---
tags: [source-hand]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Add a PreToolUse hook in .claude/settings.json that blocks any git push --force to main.
