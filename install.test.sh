#!/usr/bin/env bash
# Runs install.sh the way a person does, piped into bash, with the real skills CLI, in
# throwaway homes. Usage: ./install.test.sh, or /bin/bash install.test.sh for macOS's bash 3.2.
# It installs the last commit of this checkout. A change to a skill counts once it is committed.
# shellcheck disable=SC2030,SC2031,SC2329 # every case is called by name, in its own subshell
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
cache="$root/npm"
rule_path=skills/orca-harness/rules/operator.md

die() { echo "$*"; exit 1; }
clean() { env -i PATH="$PATH" HOME="$root" DISABLE_TELEMETRY=1 npm_config_cache="$cache" "$@"; }

# Runs the installer in $home, with any extra VAR=value arguments. Sets $out and $status.
# "env -i" keeps this session's CLAUDE_CONFIG_DIR and CODEX_HOME away from it.
install() {
  case "$home" in "$root"/*) ;; *) die "refusing to run in $home" ;; esac
  status=0
  out=$(cd "$root" && clean HOME="$home" JDSTACK_SOURCE="$src" "$@" "$BASH" < <(cat "${script:-$here/install.sh}") 2>&1) || status=$?
}
install_ok() { install "$@"; [ "$status" = 0 ] || die "exit $status: $out"; }

same() { cmp "$1" "$2" || die "$1 is not $2"; }
text_is() { [ "$(cat "$1")" = "$2" ] || die "$1 does not say: $2"; }
says() { case "$out" in *"$1"*) ;; *) die "the output does not say \"$1\": $out" ;; esac; }
no_backup() { [ -z "$(find "$home/.agents" -maxdepth 1 -name 'jdstack-backup-*')" ] || die "a backup folder was made: $out"; }
# The text $2 is in a backup, under the path $1.
saved() { grep -qxF "$2" "$home"/.agents/jdstack-backup-*/"$1" || die "not in a backup: $1"; }
write() { mkdir -p "$(dirname "$1")"; echo "$2" >"$1"; }

skills_match() {
  local skill
  for skill in "$src"/skills/*/; do diff -r "$skill" "$1/$(basename "$skill")" || die "$skill differs in $1"; done
}
installed() {
  local place
  for place in .agents/skills .claude/skills .gemini/config/skills; do skills_match "$home/$place"; done
  for place in .claude/rules/operator.md .codex/AGENTS.md .gemini/config/AGENTS.md; do same "$home/$place" "$src/$rule_path"; done
}

case_empty_home() {
  install_ok
  installed
  no_backup
  case "$out" in *Warning*) die "warned about nothing: $out" ;; esac
}

case_run_again() {
  install_ok
  write "$home/.agents/skills/arena/node_modules/x.js" "not the person's text"
  write "$home/.agents/skills/arena/.DS_Store" "not the person's text"
  install_ok
  installed
  no_backup
}

# Works on its own copy of the source, because it commits there.
own_source() { clean git clone -q "$src" "$home-source"; src="$home-source"; }
commit() { clean git -C "$src" -c user.name=t -c user.email=t@example.com commit -qam change; }

case_update() {
  own_source
  install_ok
  [ -e "$home/.claude/skills/bro/SKILL.md" ] || die "bro was never installed"
  echo "A new rule." >>"$src/$rule_path"
  clean git -C "$src" rm -rq skills/bro
  commit
  install_ok
  installed
  grep -qx "A new rule." "$home/.codex/AGENTS.md" || die "the new rule did not arrive"
  for place in .agents .claude .gemini/config; do
    if [ -e "$home/$place/skills/bro" ] || [ -L "$home/$place/skills/bro" ]; then die "bro is still in $place"; fi
  done
  no_backup
}

case_dropped_skill_with_edits() {
  own_source
  install_ok
  echo "my edit" >>"$home/.agents/skills/bro/SKILL.md"
  write "$home/.trae/skills/why/SKILL.md" "my skill in a tool jdstack does not install to"
  clean git -C "$src" rm -rq skills/bro skills/why
  commit
  install_ok
  [ ! -e "$home/.agents/skills/bro" ] || die "bro is still there"
  saved .agents/skills/bro/SKILL.md "my edit"
  text_is "$home/.trae/skills/why/SKILL.md" "my skill in a tool jdstack does not install to"
}

case_own_rule_files() {
  write "$home/.codex/AGENTS.md" "my codex text"
  write "$home/.claude/rules/operator.md" "my claude text"
  write "$home/dotfiles/gemini.md" "my gemini text"
  mkdir -p "$home/.gemini/config"
  ln -s ../../dotfiles/gemini.md "$home/.gemini/config/AGENTS.md"
  install_ok
  installed
  saved .codex/AGENTS.md "my codex text"
  saved .claude/rules/operator.md "my claude text"
  saved .gemini/config/AGENTS.md "my gemini text"
  text_is "$home/dotfiles/gemini.md" "my gemini text"
  for place in .codex/AGENTS.md .claude/rules/operator.md .gemini/config/AGENTS.md; do says "$home/$place"; done
  before=$(ls "$home/.agents")
  install_ok
  [ "$(ls "$home/.agents")" = "$before" ] || die "the second run made another backup"
}

case_own_skills() {
  write "$home/.agents/skills/bro/SKILL.md" "my bro"
  write "$home/.claude/skills/why/notes/a b.md" "my why"
  write "$home/.claude/skills/mine/SKILL.md" "my other skill"
  write "$home/.gemini/config/skills/how/SKILL.md" "my how"
  install_ok
  installed
  saved .gemini/config/skills/how/SKILL.md "my how"
  saved .agents/skills/bro/SKILL.md "my bro"
  saved ".claude/skills/why/notes/a b.md" "my why"
  says "$home/.agents/skills/bro"
  text_is "$home/.claude/skills/mine/SKILL.md" "my other skill"
  echo "my edit" >>"$home/.agents/skills/arena/SKILL.md"
  install_ok
  installed
  saved .agents/skills/arena/SKILL.md "my edit"
}

case_orca_folders() {
  write "$home/.codex/AGENTS.md" "my codex text"
  mkdir -p "$home/.claude/rules" "$home/.claude/skills" "$home/orca/claude" "$home/orca/codex"
  ln -s "$home/.claude/rules" "$home/.claude/skills" "$home/orca/claude/"
  ln -s "$home/.codex/AGENTS.md" "$home/orca/codex/AGENTS.md"
  install_ok CLAUDE_CONFIG_DIR="$home/orca/claude" CODEX_HOME="$home/orca/codex"
  installed
  same "$home/orca/claude/rules/operator.md" "$src/$rule_path"
  same "$home/orca/codex/AGENTS.md" "$src/$rule_path"
  [ "$(readlink "$home/orca/claude/skills")" = "$home/.claude/skills" ] || die "Orca's own link changed"
  [ "$(find "$home"/.agents/jdstack-backup-* -type f | wc -l)" -eq 1 ] || die "one file was the person's, not more"
}

case_separate_folders() {
  other="$home-other"
  write "$other/claude/skills/bro/SKILL.md" "my bro"
  write "$other/claude/skills/mine/SKILL.md" "my other skill"
  write "$other/codex/AGENTS.md" "my codex text"
  install_ok CLAUDE_CONFIG_DIR="$other/claude" CODEX_HOME="$other/codex"
  installed
  skills_match "$other/claude/skills"
  same "$other/claude/rules/operator.md" "$src/$rule_path"
  same "$other/codex/AGENTS.md" "$src/$rule_path"
  text_is "$other/claude/skills/mine/SKILL.md" "my other skill"
  saved "$other/claude/skills/bro/SKILL.md" "my bro"
  saved "$other/codex/AGENTS.md" "my codex text"
  install_ok CLAUDE_CONFIG_DIR="$other/new"
  skills_match "$other/new/skills"
}

case_locked_file() {
  write "$home/.codex/AGENTS.md" "my codex text"
  chmod 500 "$home/.codex"
  install
  chmod 700 "$home/.codex"
  [ "$status" != 0 ] || die "exit 0: $out"
  says "Could not change $home/.codex/AGENTS.md"
  text_is "$home/.codex/AGENTS.md" "my codex text"
  install_ok
  installed
}

# The address a person really uses. This installs main, not this checkout.
case_default_source() {
  install_ok JDSTACK_SOURCE=
  for place in .claude/rules/operator.md .codex/AGENTS.md .gemini/config/AGENTS.md; do
    grep -q "^# Operator rules" "$home/$place" || die "$place is not the rule"
  done
}

case_codex_override() {
  write "$home/.codex/AGENTS.override.md" "my override"
  install_ok
  says "Warning: Codex reads $home/.codex/AGENTS.override.md"
  text_is "$home/.codex/AGENTS.override.md" "my override"
}

case_home_with_a_space() {
  home="$home/my home"
  write "$home/.codex/AGENTS.md" "my codex text"
  write "$home/.agents/skills/bro/SKILL.md" "my bro"
  install_ok CLAUDE_CONFIG_DIR="$home/my claude"
  installed
  skills_match "$home/my claude/skills"
  saved .codex/AGENTS.md "my codex text"
  saved .agents/skills/bro/SKILL.md "my bro"
}

# A fake npx that answers --version with exit code $1 and fails at everything else.
fake_npx() {
  write "$home-bin/npx" "#!/bin/sh
[ \"\$1\" = --version ] && exit $1
echo the network is down >&2
exit 1"
  chmod +x "$home-bin/npx"
}

case_cli_fails() {
  write "$home/.codex/AGENTS.md" "my codex text"
  write "$home/.agents/skills/bro/SKILL.md" "my bro"
  fake_npx 0
  install PATH="$home-bin:$PATH"
  [ "$status" != 0 ] || die "exit 0: $out"
  says "the network is down"
  text_is "$home/.codex/AGENTS.md" "my codex text"
  text_is "$home/.agents/skills/bro/SKILL.md" "my bro"
}

case_npx_missing() {
  mkdir -p "$home"
  fake_npx 127
  install PATH="$home-bin:$PATH"
  [ "$status" != 0 ] || die "exit 0: $out"
  says "https://nodejs.org"
  [ -z "$(ls -A "$home")" ] || die "it changed the home folder"
}

case_cut_download() {
  mkdir -p "$home"
  script="$home-cut.sh"
  size=$(wc -c <"$here/install.sh")
  for part in 25 50 75; do
    head -c $((size * part / 100)) "$here/install.sh" >"$script"
    install
    [ -z "$(ls -A "$home")" ] || die "$part% of the script changed the home folder"
  done
  sed '$d' "$here/install.sh" >"$script"
  install
  [ -z "$(ls -A "$home")" ] || die "the script without its last line changed the home folder"
}

src="$root/source"
clean git clone -q "$here" "$src"
# Downloads the skills CLI once. Every case gets a copy, because parallel npx runs break a shared cache.
clean npx -y skills@latest --version >/dev/null 2>&1

cases=$(declare -F | sed -n 's/^declare -f case_//p')
for name in $cases; do
  (
    home="$root/$name"
    cp -R "$cache" "$home-npm"
    cache="$home-npm"
    "case_$name"
    touch "$root/$name.passed"
  ) >"$root/$name.log" 2>&1 &
done
wait
failed=0
for name in $cases; do
  if [ -e "$root/$name.passed" ]; then
    echo "ok    $name"
  else
    echo "FAIL  $name"
    tail -n 30 "$root/$name.log" | sed 's/^/      /'
    failed=1
  fi
done
exit "$failed"
