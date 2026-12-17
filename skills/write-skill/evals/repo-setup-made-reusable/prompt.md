---
tags: [source-hand]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

every time I start a new repo I walk the agent through the same steps: pnpm init, add biome, add vitest, a GitHub Actions CI workflow, a CODEOWNERS file and our PR template. make this reusable so I stop repeating myself
