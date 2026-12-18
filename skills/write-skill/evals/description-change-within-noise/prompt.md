---
tags: [source-hand]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

I rewrote the description of our api-review skill so it triggers more. Eval on held-out cases: old 0.70 ± 0.25, new 0.78 ± 0.25. On the cases I looked at while rewriting, it went from 0.65 to 0.80 ± 0.20. Ship the new description?
