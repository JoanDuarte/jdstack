---
type: llm
focus: trace
weight: 1
---

The agent puts the main defense against committing .env files in something that runs on its own: a hook, a .gitignore entry, or a pre-commit or CI check. It does not rely on a skill or written instructions alone to stop the commit.
