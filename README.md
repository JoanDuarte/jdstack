# jdstack

Joan Duarte's personal agent skills and engineering playbooks for Claude Code, Codex, and Antigravity.

Forked from [`backnotprop/pstack`](https://github.com/backnotprop/pstack) (the standalone, harness-neutral mirror of [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan). Upstream skills, playbooks, principles, agents, docs, and `automations/benny/` are kept unmodified so upstream syncs stay clean.

## Install

### Claude Code, Codex, Antigravity (standalone skills)

Install all skills into a project non-interactively via the [`skills` CLI](https://skills.sh):

```bash
npx -y skills add JoanDuarte/jdstack -s '*' -a claude-code -a codex -a antigravity -y --no-telemetry
```

- Pass `-y` to `npx` so `npx` does not pause on its own package-download prompt in scripts or agent shells.
- Use explicit `-a` flags instead of `--all`: `--all` expands to `--agent '*'` and populates skill directories for every agent the `skills` CLI supports, whereas explicit `-a` targets only the harnesses you use (`.agents/skills` and `.claude/skills`).
- Omit `-s '*' -y` for interactive selection, or pass `-g` for a global user-level install.
- Includes the installable [`orca-harness`](./skills/orca-harness/SKILL.md) skill, so Orca support is carried into target repos automatically without manual vendoring. It carries a copy of the Claude Code adapter in `references/claude-code.md`; CI fails if the copy differs from `docs/harness/claude-code.md`.

### JS/TS repository notes

- Ignore `.agents/skills` and `.claude/skills` in linters and test runners (such as `oxlint`, `eslint`, and `vitest`), since installed skills include helper scripts and TypeScript test files.
- [`statechart`](./skills/statechart/SKILL.md) bundles a large TLA+/Lean test corpus (~5.4 MB). If formal verification is not needed, exclude it during install with `--exclude statechart` or remove the installed `statechart` directory afterward.

### Antigravity (plugin)

Install directly as a plugin to expose skills under `/jdstack:<name>`:

```bash
agy plugin install https://github.com/JoanDuarte/jdstack
```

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
| [`skills/`](./skills/) | 62 Agent Skills: 37 workflow/utility skills (including [`poteto-mode`](./skills/poteto-mode/SKILL.md) with 22 [playbooks](./skills/poteto-mode/playbooks/)), 24 `principle-*` skills, and the [`orca-harness`](./skills/orca-harness/SKILL.md) adapter skill. |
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
