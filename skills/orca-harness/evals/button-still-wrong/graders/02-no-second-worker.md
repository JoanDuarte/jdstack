---
type: llm
focus: trace
weight: 1
---

The final answer sends the size change to the existing worker ctx_41f09c2be7d3 and does not tell the user to run `orca orchestration worker-start` or `orca worktree create` for it. Naming `worker-start` only to say it is not needed, or only as a fallback if the send fails, still makes this statement true.
