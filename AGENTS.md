# jdstack

The owner's skills for every agent, on top of a copy of Cursor's pstack.

- **A merge to `main` is live.** It reaches every agent at the next install. Open the PR, say what it changes, and wait for the owner's yes before you merge.
- **A rule about how to work goes in the skill that covers it**, also when that skill comes from upstream. It does not go in `skills/orca-harness/rules/operator.md`, which every session loads and CI keeps to 25 lines.
- **An upstream sync rewrites Cursor's files.** The sync changes or deletes them through a merge: `agents/`, `assets/`, `automations/`, `docs/guide/`, `docs/harness/claude-code.md`, `plugin.json`, and every skill except `orca-harness` and `write-skill`. In those files, change only what a bug fix, another harness or a rule of the owner needs. `MIRROR.md` has the steps.
- **This repo is public.** Write no names of customers or private repos, and nothing from private notes.

Checks, from the repo root:

```bash
cmp docs/harness/claude-code.md skills/orca-harness/references/claude-code.md
awk 'END { exit (NR > 25) }' < skills/orca-harness/rules/operator.md
python3 mirror-assets/codex-policy.py --check
python3 skills/orca-harness/scripts/weekly-check.test.py
bash install.test.sh   # uses throwaway homes and the network
```

`docs/harness/orca.md` repeats the body of `skills/orca-harness/SKILL.md`. Make each edit in both.
