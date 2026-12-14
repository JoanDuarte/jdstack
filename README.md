# jdstack

Joan Duarte's personal agent skills and engineering playbooks for Claude Code, Codex, and Antigravity.

Forked from [`backnotprop/pstack`](https://github.com/backnotprop/pstack) (the standalone, harness-neutral mirror of [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan). Upstream skills, playbooks, principles, agents, docs, and `automations/benny/` are kept unmodified so upstream syncs stay clean.

## Install

### Claude Code, Codex, Antigravity (standalone skills)

Install any or all skills via the [`skills` CLI](https://skills.sh):

```bash
npx skills add JoanDuarte/jdstack
```

### Antigravity (plugin)

Install directly as a plugin to expose skills under `/jdstack:<name>`:

```bash
agy plugin install https://github.com/JoanDuarte/jdstack
```

See the harness adapters for tool and path mappings:
- [Claude Code adapter](./docs/harness/claude-code.md)
- [Antigravity adapter](./docs/harness/antigravity.md)
- [Orca adapter](./docs/harness/orca.md) (layers on top of Claude Code, Codex, or Antigravity when running inside Orca)

## Quick start

1. Run [`setup-pstack`](./skills/setup-pstack/SKILL.md) to configure model preferences for your harness.
2. Start non-trivial tasks with [`poteto-mode`](./skills/poteto-mode/SKILL.md) (routes across 22 engineering playbooks) or ask [`poteto-help`](./skills/poteto-help/SKILL.md) which skill fits.
3. Read the [usage guide](./docs/guide/README.md) for walkthroughs and examples.

## Structure

| Path | Contents |
| --- | --- |
| [`skills/`](./skills/) | 60 Agent Skills: 36 workflow/utility skills (including [`poteto-mode`](./skills/poteto-mode/SKILL.md) with 22 [playbooks](./skills/poteto-mode/playbooks/)) and 24 `principle-*` skills. |
| [`agents/`](./agents/) | `poteto-agent` and `comment-sicko` subagent definitions. |
| [`docs/`](./docs/) | 10-part [guide](./docs/guide/README.md) and harness adapters (`claude-code.md`, `antigravity.md`, `orca.md`). |
| [`automations/benny/`](./automations/benny/) | Upstream dormant Cursor automation pack (kept untouched). |
| [`mirror-assets/codex-policy.py`](./mirror-assets/codex-policy.py) | Sync helper that generates `agents/openai.yaml` (`allow_implicit_invocation: false`) for explicit-only skills in Codex. |
| [`plugin.json`](./plugin.json) | Antigravity plugin manifest. |

## Credits

- **Lauren Tan ([@poteto](https://x.com/poteto))** — original author of [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack).
- **[`backnotprop/pstack`](https://github.com/backnotprop/pstack)** — standalone harness-neutral mirror and Codex policy tooling that this fork builds on.

## License

[MIT](./LICENSE)
