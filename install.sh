#!/usr/bin/env bash
# Installs jdstack for Claude Code, Codex and Gemini (Antigravity), or updates it:
#   curl -fsSL https://raw.githubusercontent.com/JoanDuarte/jdstack/main/install.sh | bash
# JDSTACK_SOURCE picks another copy: owner/repo, owner/repo#branch or a local git folder.
# The call to main is the last line, so a download that is cut short runs nothing.
set -euo pipefail

fail() {
  echo "$*" >&2
  exit 1
}

# Copies one of the person's files or folders into this run's backup folder.
# A link is saved as the text it points to, because a moved relative link breaks.
save() {
  local copy="$backup/${1#"$HOME"/}"
  mkdir -p "${copy%/*}"
  if [ -e "$1" ]; then cp -RHp "$1" "$copy"; else cp -RPp "$1" "$copy"; fi
  echo "Found something of yours at $1"
  echo "  A copy is now at $copy"
}

# True unless jdstack once had every file in it. Any doubt counts as the person's own.
is_own() {
  local hashes known
  hashes=$(find -H "$1" \( -name node_modules -o -name __pycache__ -o -name .DS_Store \) -prune -o \
    ! -type d -exec git -C "$repo" hash-object {} + 2>/dev/null) || return 0
  [ -n "$hashes" ] || return 1
  known=$(git -C "$repo" cat-file --batch-check <<<"$hashes") || return 0
  case "$known" in *missing*) return 0 ;; *) return 1 ;; esac
}

save_own_skill() {
  local shared="$skills/${1##*/}"
  if [ ! -e "$1" ]; then return; fi
  if [ "$1" != "$shared" ] && [ "$1" -ef "$shared" ]; then return; fi
  if is_own "$1"; then
    save "$1"
    echo "  The original will be replaced or removed, because jdstack uses that skill name."
  fi
}

relink() {
  { rm -rf "$1" && mkdir -p "${1%/*}" && ln -s "$2" "$1"; } 2>/dev/null ||
    fail "Could not change $1, because it or its folder is locked. Unlock it and run this command again to finish."
}

# Makes $1 a link to $2. Whatever else was there is saved first.
link() {
  if [ "$1" -ef "$2" ]; then return; fi
  if [ -e "$1" ] || [ -L "$1" ]; then
    save "$1"
    echo "  jdstack takes its place. Your AI tool no longer reads your text, so copy back what you need."
  fi
  relink "$1" "$2"
}

# --json makes the CLI exit with an error when even one skill fails. The -a flags keep
# "remove" away from the folders of other tools.
skills_cli() {
  (cd "$tmp" && unset CLAUDE_CONFIG_DIR CODEX_HOME &&
    npx -y skills@latest "$@" -a claude-code -a codex -a antigravity -g -y --json) >"$tmp/log" 2>&1
}

main() {
  local source origin url ref="" lock names dropped name dir place missing=""
  skills="$HOME/.agents/skills"
  backup="$HOME/.agents/jdstack-backup-$(date +%Y-%m-%d-%H%M%S)"
  local rule="$skills/orca-harness/rules/operator.md"
  local skill_dirs=("$skills" "$HOME/.claude/skills" "$HOME/.gemini/config/skills")

  # Run them, because a new Mac has a git that only offers to install git.
  git --version >/dev/null 2>&1 ||
    missing="git is missing. On a Mac run: xcode-select --install. Elsewhere: https://git-scm.com/downloads"$'\n'
  npx --version >/dev/null 2>&1 || missing+="npx is missing. It comes with Node.js: https://nodejs.org"$'\n'
  [ -z "$missing" ] || fail "${missing}Install that, then run this command again. Nothing was changed."

  source=${JDSTACK_SOURCE:-JoanDuarte/jdstack}
  case "$source" in
    /* | ./* | ../* | . | ..)
      source=$(cd "$source" 2>/dev/null && pwd) || fail "There is no folder $JDSTACK_SOURCE. Nothing was changed."
      origin=$source
      url=$source ;;
    *)
      case "$source" in *'#'*) ref=${source#*#} ;; esac
      origin=${source%%#*}
      url="https://github.com/$origin.git" ;;
  esac
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  repo="$tmp/repo"
  echo "Downloading jdstack. This can take a minute."
  GIT_TERMINAL_PROMPT=0 git clone -q --bare ${ref:+"--branch=$ref"} "$url" "$repo" ||
    fail "Could not download jdstack from $url. Check your internet connection. Nothing was changed."
  git -C "$repo" cat-file -e "HEAD:${rule#"$HOME/.agents/"}" 2>/dev/null ||
    fail "This copy of jdstack has no rule file. Nothing was changed."
  names=$(git -C "$repo" ls-tree -d --name-only HEAD:skills)

  # Skills that an earlier run installed and jdstack no longer has.
  lock="${XDG_STATE_HOME:+$XDG_STATE_HOME/skills}"
  lock="${lock:-$HOME/.agents}/.skill-lock.json"
  dropped=$(node -e '
    const fs = require("fs"), [lock, origin, names] = process.argv.slice(1);
    const installed = fs.existsSync(lock) ? JSON.parse(fs.readFileSync(lock, "utf8")).skills ?? {} : {};
    for (const name in installed)
      if (installed[name].source === origin && !names.split("\n").includes(name)) console.log(name);
  ' "$lock" "$origin" "$names") ||
    fail "Could not read $lock. Nothing was changed."

  for name in $names $dropped; do
    for dir in "${skill_dirs[@]}"; do
      save_own_skill "$dir/$name"
    done
  done

  if ! skills_cli add "$source" -s '*'; then
    grep -E -B2 '"(error|reason)"' "$tmp/log" >&2 || tail -n 20 "$tmp/log" >&2
    fail "Not all skills were installed. The reason is above. Your rule files were not touched.
Run this command again. If it still fails, update Node.js: it must be 22.20 or newer, and you have $(node --version)."
  fi
  for name in $names; do
    for dir in "${skill_dirs[@]}"; do
      [ -r "$dir/$name/SKILL.md" ] || fail "The skill $name is missing from $dir. Run this command again."
    done
  done

  for name in $dropped; do
    if skills_cli remove "$name" && [ ! -e "$skills/$name" ]; then
      echo "Removed the skill $name, because jdstack no longer has it."
    else
      echo "jdstack no longer has the skill $name, but it could not be removed. Another tool may use it."
    fi
  done

  # The default places go first: a tool's other folder may be made of links to them.
  local places=("$HOME/.claude/rules/operator.md" "$HOME/.codex/AGENTS.md" "$HOME/.gemini/config/AGENTS.md")
  if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
    places+=("$CLAUDE_CONFIG_DIR/rules/operator.md")
    dir="$CLAUDE_CONFIG_DIR/skills"
    if [ ! -e "$dir" ]; then link "$dir" "$HOME/.claude/skills"; fi
    for name in $names; do
      save_own_skill "$dir/$name"
      if [ ! "$dir/$name" -ef "$skills/$name" ]; then relink "$dir/$name" "$skills/$name"; fi
    done
    for name in $dropped; do
      if [ -L "$dir/$name" ] && [ ! -e "$dir/$name" ]; then rm "$dir/$name"; fi
    done
  fi
  if [ -n "${CODEX_HOME:-}" ]; then places+=("$CODEX_HOME/AGENTS.md"); fi
  for place in "${places[@]}"; do link "$place" "$rule"; done
  for place in "${places[@]}"; do
    [ "$place" -ef "$rule" ] || fail "$place does not lead to the jdstack rules. Run this command again."
  done

  for dir in "$HOME/.codex" "${CODEX_HOME:-}"; do
    if [ -s "$dir/AGENTS.override.md" ]; then
      echo "Warning: Codex reads $dir/AGENTS.override.md and ignores the jdstack rules. Delete or rename that file to use them."
    fi
  done

  echo
  echo "Done. jdstack is up to date: $(wc -w <<<"$names" | tr -d ' ') skills and the rules, for Claude Code, Codex and Gemini (Antigravity)."
  if [ -d "$backup" ]; then echo "What was yours is saved in $backup"; fi
  echo "Open a new chat for it to load. To update later, run the same command again."
}

main "$@" </dev/null
