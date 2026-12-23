# Syncing this mirror

This repo mirrors [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) and adds its own edits: its own `README.md`, harness-neutral rewrites in some skills, and the rules of its owner.

Two branches keep those edits safe:

- `upstream` holds Cursor's files exactly, with no local edits.
- `main` is `upstream` plus this mirror's edits.

Never copy Cursor's files onto `main` directly. That erases the edits, and it deletes the files Cursor does not have: `AGENTS.md`, `CLAUDE.md`, `skills/orca-harness` with the operator rules, `skills/write-skill` and the rest that this command lists:

```bash
git diff --no-renames --name-only --diff-filter=A origin/upstream origin/main
```

## Steps

1. Copy Cursor's latest `pstack/` folder onto the `upstream` branch, in a worktree of its own. `rsync --delete` then never runs in a checkout of `main`:

   ```bash
   git fetch origin
   git clone --depth 1 --filter=blob:none --sparse https://github.com/cursor/plugins.git /tmp/cursor-plugins
   git -C /tmp/cursor-plugins sparse-checkout set pstack
   git worktree add -B upstream /tmp/jdstack-upstream origin/upstream
   rsync -a --delete --exclude .git /tmp/cursor-plugins/pstack/ /tmp/jdstack-upstream/
   git -C /tmp/jdstack-upstream add -A
   git -C /tmp/jdstack-upstream commit -m "upstream: cursor/plugins/pstack @ $(git -C /tmp/cursor-plugins rev-parse --short HEAD)"
   ```

2. Merge it into a branch from `main`. Git applies only what changed upstream and keeps the mirror's edits. Write `refs/heads/upstream` in full, because a remote can also be called `upstream`:

   ```bash
   git switch -c sync-upstream origin/main
   git merge refs/heads/upstream
   ```

   A conflict means Cursor changed a line this mirror also changed. Keep Cursor's new meaning and reapply the harness-neutral wording. If the line is a rule of the owner, such as the last two paragraphs of `skills/reflect/SKILL.md` or the install command in `skills/poteto-help/SKILL.md`, keep the owner's rule. `README.md` is this mirror's own, so keep it whole.

   Also keep the community fixes that `SYNC-LOG.md` records, unless Cursor has shipped the same fix.

   Carry a PR from someone else only when it fixes a bug. If it changes what a skill tells the agent, it belongs upstream at cursor/plugins. Decline it here. The owner's rules about how to work do belong here, in the skill that covers them.

   Then check that the merge deleted only files that Cursor deleted. This command must print nothing:

   ```bash
   comm -13 <(git diff --no-renames --name-only --diff-filter=D origin/upstream refs/heads/upstream | sort) \
     <(git diff --no-renames --name-only --diff-filter=D origin/main HEAD | sort)
   ```

3. Refresh the bundled Comment Sicko prompt, then check that no new Cursor-only instructions arrived:

   ```bash
   cp agents/comment-sicko.md skills/no-comments/references/comment-sicko.md
   git diff origin/upstream refs/heads/upstream -- skills | grep -nE '\.cursor/|agent-transcripts|cursor-team-kit|create-skill|Task'
   ```

   Rewrite any new hits the same way as the existing edits. The Harness section in `skills/poteto-mode/SKILL.md` lists the mappings.

   Then give Codex the explicit-only mark. Codex ignores `disable-model-invocation: true` and reads `agents/openai.yaml` instead, so this script writes that file for each marked skill and removes the ones it wrote for skills that lost the mark:

   ```bash
   python3 mirror-assets/codex-policy.py
   ```

4. Add a row to the top of `SYNC-LOG.md` with the date, the upstream version, and the result. Add a row only when the sync changed something.

5. Push `upstream`, and open a PR for `main`:

   ```bash
   git push origin refs/heads/upstream
   git push -u origin sync-upstream
   gh pr create --repo JoanDuarte/jdstack --base main --fill
   ```

   The merge is live, so it waits for the owner's yes. Merge with `gh pr merge <number> --repo JoanDuarte/jdstack --merge`. A squash drops the link to `upstream`, and the next sync conflicts again on the same lines.

   `--repo` matters: with a remote called `upstream`, `gh` can pick that repo instead.

   Then remove the worktree with `git worktree remove /tmp/jdstack-upstream`.
