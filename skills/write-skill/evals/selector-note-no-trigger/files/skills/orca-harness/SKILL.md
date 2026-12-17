---
name: orca-harness
description: "Orca CLI commands for pstack work inside Orca."
---

# pstack in Orca

When running inside Orca, read this file once per session. Outside Orca, ignore it.

## Verification surfaces

- Web UI: Orca Browser Automation. Open a tab with `orca tab create --url <url> --json`, inspect with `orca snapshot --page <id> --interactive`, drive with `orca click --page <id> --element <ref>` and `orca wait --page <id> --text <text>|--selector <css>`.
- CLIs and TUIs: `orca terminal create`, `orca terminal send`, `orca terminal read`.

## Multi-vendor subagents

Start another agent with `orca orchestration worker-start --worktree new-child --agent <claude|codex|antigravity> --spec "<brief>" --json`.
