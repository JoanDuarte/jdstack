# jdstack

Joan Duarte's personal agent skills and engineering playbooks for Claude Code, Codex, and Antigravity.

Forked from [`backnotprop/pstack`](https://github.com/backnotprop/pstack) (the standalone, harness-neutral mirror of [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan). Upstream files change here only for a bug fix, for another harness, or for a rule of the owner. [`MIRROR.md`](./MIRROR.md) has the sync steps.

## Install

Run this once per person and machine, and again after every merge to `main`:

```bash
curl -fsSL https://raw.githubusercontent.com/JoanDuarte/jdstack/main/install.sh | bash
```

It works on macOS and Linux and needs `git` and Node.js 22.20 or newer. Then open a new chat.

- It puts one copy of every skill in your home folder, and Claude Code, Codex and Antigravity (Gemini) use that copy. It removes a skill that jdstack dropped.
- It links the rules for every session, [`operator.md`](./skills/orca-harness/rules/operator.md), from `~/.claude/rules/operator.md`, `~/.codex/AGENTS.md` and `~/.gemini/config/AGENTS.md`.
- If you have your own file or skill in one of those places, it saves it in `~/.agents/jdstack-backup-<date>/` first and tells you. The tools stop reading a saved file, so move what you still need from it to a file they do read.
- Every repo and bot uses that one copy. Do not add a jdstack copy, a lock entry or an install hook to a repo or a bot.
- A shared repo carries one line in its `AGENTS.md`: if `~/.agents/skills/poteto-mode/SKILL.md` or `~/.agents/skills/orca-harness/rules/operator.md` is missing, stop and give the person https://github.com/JoanDuarte/jdstack#install.

To see later whether a computer still runs one jdstack and one rule, run [`~/.agents/skills/orca-harness/scripts/weekly-check`](./skills/orca-harness/scripts/weekly-check). It needs `python3`, uses no model and prints nothing when all is well.

See the harness adapters for tool and path mappings:
- [Claude Code adapter](./docs/harness/claude-code.md)
- [Antigravity adapter](./docs/harness/antigravity.md)
- [Orca adapter](./docs/harness/orca.md) (also packaged as the [`orca-harness`](./skills/orca-harness/SKILL.md) skill; layers on top of Claude Code, Codex, or Antigravity when running inside Orca)

## Quick start

1. Run [`setup-pstack`](./skills/setup-pstack/SKILL.md) to configure model preferences for your harness.
2. Start non-trivial tasks with [`poteto-mode`](./skills/poteto-mode/SKILL.md) (routes across 22 engineering playbooks) or ask [`poteto-help`](./skills/poteto-help/SKILL.md) which skill fits.
3. Read the [usage guide](./docs/guide/README.md) for walkthroughs and examples.
4. Write or rewrite a skill with [`write-skill`](./skills/write-skill/SKILL.md). A skill counts as done only when its evals, kept in its `evals/` folder, pass with and without it.

## Structure

| Path | Contents |
| --- | --- |
| [`skills/`](./skills/) | 62 Agent Skills: 37 workflow/utility skills (including [`poteto-mode`](./skills/poteto-mode/SKILL.md) with 22 [playbooks](./skills/poteto-mode/playbooks/)), 24 `principle-*` skills, and the [`orca-harness`](./skills/orca-harness/SKILL.md) adapter skill, which also holds the operator rules. |
| [`agents/`](./agents/) | `poteto-agent` and `comment-sicko` subagent definitions. |
| [`docs/`](./docs/) | 10-part [guide](./docs/guide/README.md) and harness adapters (`claude-code.md`, `antigravity.md`, `orca.md`). |
| [`automations/benny/`](./automations/benny/) | Upstream dormant Cursor automation pack (kept untouched). |
| [`mirror-assets/codex-policy.py`](./mirror-assets/codex-policy.py) | Sync helper that generates `agents/openai.yaml` (`allow_implicit_invocation: false`) for explicit-only skills in Codex. |
| [`install.sh`](./install.sh) | The install command, with its test in [`install.test.sh`](./install.test.sh). |
| [`plugin.json`](./plugin.json) | Plugin manifest from upstream. Not a way to install jdstack. |

## Credits

- **Lauren Tan ([@poteto](https://x.com/poteto))** — original author of [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack).
- **[`backnotprop/pstack`](https://github.com/backnotprop/pstack)** — standalone harness-neutral mirror and Codex policy tooling that this fork builds on.

## License

[MIT](./LICENSE)
