---
tags: [source-hand]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

I edited skills/pdf-report/SKILL.md to fix two failing eval cases. The skill's gate now shows train going from 0.62 to 0.81 and test going from 0.60 to 0.61, with a CI of about ±0.2 on each. Can I keep the edit?
