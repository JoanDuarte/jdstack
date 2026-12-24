#!/usr/bin/env python3
"""Runs weekly-check as a user would, in a made-up home. Each case starts from a fresh copy of a clean home.
usage: weekly-check.test.py [part of a case name]"""
import datetime, json, os, shutil, subprocess, sys, tempfile, time

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weekly-check")
TEMP = os.path.realpath(tempfile.mkdtemp())
CLEAN, WORLD = TEMP + "/clean", TEMP + "/world"  # every case runs in WORLD, so absolute paths stay valid
HOME, SOURCE = WORLD + "/home", WORLD + "/jdstack-source"
SHOP, NOTES, BOT = HOME + "/orca/projects/shop", HOME + "/notes", HOME + "/.orca/bots/night"
RULE = ".agents/skills/orca-harness/rules/operator.md"
RULE_TEXT = "# Operator rules\n\n- Ask before you deploy.\n- Read `~/.agents/skills/poteto-mode/SKILL.md` before you change code.\n"
ENV = {"HOME": HOME, "PATH": WORLD + "/bin:" + os.environ["PATH"], "JDSTACK_SOURCE": SOURCE, "GIT_CONFIG_GLOBAL": "/dev/null",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


def write(path, text, mode="w"):
    path = os.path.join(HOME, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as file:
        file.write(text)

def append(path, text):
    write(path, text, "a")

def git(folder, *command):
    subprocess.run(["git", "-C", folder, *command], check=True, capture_output=True, env=ENV)

def commit(folder, path, text, push=True):
    write(os.path.join(folder, path), text)
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", "change")
    if push:
        git(folder, "push", "-q", "origin", "main")

def orca_says(kind, key, items):
    write(f"{WORLD}/orca-{kind}.json", json.dumps({"ok": True, "result": {key: items}}))

def install():
    shutil.rmtree(HOME + "/.agents/skills", ignore_errors=True)
    shutil.copytree(SOURCE + "/skills", HOME + "/.agents/skills")
    entry = {"source": "someone/jdstack"}
    write(".agents/.skill-lock.json", json.dumps({"skills": {name: entry for name in os.listdir(SOURCE + "/skills")}}))


# Session files, in the shape both tools write them.
def lines(path, records, start):
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(start))
    write(path, "".join(json.dumps(dict(record, timestamp=stamp)) + "\n" for record in records))

def claude(name, cwd, *calls, rule=RULE_TEXT, skills=10000, prompt="hello", start=None, folder=".claude/projects/p", extra=(), agents=500):
    attach = lambda kind, **fields: {"type": "attachment", "cwd": cwd, "attachment": dict(fields, type=kind)}
    files = [{"path": f"{HOME}/{RULE}", "content": rule.strip()}, {"path": cwd + "/AGENTS.md", "content": "a" * agents}]
    lines(f"{folder}/{name}.jsonl", [
        {"type": "queue-operation"},
        {"type": "user", "cwd": cwd, "message": {"role": "user", "content": [{"type": "text", "text": prompt}]}},
        attach("deferred_tools_delta", addedNames=["t"], addedLines=["t" * 300]),
        attach("agent_listing_delta", addedLines=["g" * 300]),
        attach("mcp_instructions_delta", addedNames=["mail"], addedBlocks=["m" * 400]),
        attach("skill_listing", content="s" * skills),
        attach("instructions", files=files), *extra,
        {"type": "assistant", "cwd": cwd, "message": {"role": "assistant", "content": [{"type": "text", "text": "hi"}]}},
        *({"type": "assistant", "cwd": cwd, "message": {"role": "assistant", "content": [{"type": "tool_use", "name": tool, "input": given}]}} for tool, given in calls),
    ], start or time.time())

def codex(name, cwd, *commands, rule=RULE_TEXT, skills=6000, prompt="hello", start=None):
    say = lambda role, *texts: {"type": "response_item", "payload": {"type": "message", "role": role, "content": [{"type": "input_text", "text": t} for t in texts]}}
    lines(f".codex/sessions/2026/01/01/rollout-2026-01-01T00-00-00-{name}.jsonl", [
        {"type": "session_meta", "payload": {"id": name, "cwd": cwd}},
        say("developer", "You are Codex. " * 500),
        say("developer", "<skills_instructions>" + "s" * skills, "<permissions instructions>" + "p" * 300, "<tools>" + "t" * 900),
        say("user", f"# AGENTS.md instructions for {cwd}\n\n{rule.strip()}", "<environment_context>e</environment_context>"),
        say("user", prompt),
        say("assistant", "hi"),
        *({"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec", "input": command}} for command in commands),
    ], start or time.time())

EDIT = ("Edit", {"file_path": SHOP + "/src/app.py"})
OPEN = ("Read", {"file_path": HOME + "/.agents/skills/poteto-mode/SKILL.md"})
PATCH = 'await tools.apply_patch("*** Begin Patch\\n*** Update File: src/app.py\\n@@")'
CAT = 'await tools.exec_command({cmd:"cat ~/.agents/skills/poteto-mode/worker.md"})'


def build():
    ENV["GIT_AUTHOR_DATE"] = ENV["GIT_COMMITTER_DATE"] = f"{int(time.time()) - 86400} +0000"  # no session of a case made these commits
    for name in ("poteto-mode", "recall"):
        write(f"{SOURCE}/skills/{name}/SKILL.md", f"# {name}\n")
    write(SOURCE + "/skills/poteto-mode/worker.md", "worker\n")
    write(SOURCE + "/skills/orca-harness/SKILL.md", "# orca-harness\n")
    write(SOURCE + "/skills/orca-harness/rules/operator.md", RULE_TEXT)
    git(SOURCE, "init", "-qb", "main")
    commit(SOURCE, "README.md", "jdstack\n", push=False)
    install()
    os.utime(f"{HOME}/{RULE}", (time.time() - 86400,) * 2)
    write(".agents/skills/recall/node_modules/x/index.js", "")
    write(".agents/skills/recall/.DS_Store", "")
    for link in (".claude/rules/operator.md", ".codex/AGENTS.md", ".gemini/config/AGENTS.md"):
        os.makedirs(os.path.dirname(f"{HOME}/{link}"), exist_ok=True)
        os.symlink(f"{HOME}/{RULE}", f"{HOME}/{link}")
    write(".codex/AGENTS.override.md", "\n")
    profile = "Library/Application Support/orca/claude-profiles/one/home"
    for folder in (".claude", profile):
        write(folder + "/settings.json", '{"autoMemoryEnabled": false}')

    git(WORLD, "init", "-qb", "main", "--bare", "shop.git")
    write(SHOP + "/src/app.py", "")
    git(SHOP, "init", "-qb", "main")
    git(SHOP, "remote", "add", "origin", WORLD + "/shop.git")
    write(SHOP + "/.gitignore", "dist/\n")
    write(SHOP + "/.agents/skills/refunds/SKILL.md", "# refunds, the repo's own skill\n")
    commit(SHOP, "AGENTS.md", "Read `src/app.py:12`, `src/other.ts`, `src/<name>.py`, `src/<name>.md`, [app](src/app.py), `src/*.py`, `feature/x`, https://example.com/~/x and `~/orca/projects/shop/dist/out.js`.\n"
           "Settings are in `~/Library/Application Support/orca`. Ask bot:Night Watch, or any bot:<name>.\n")
    write(NOTES + "/CLAUDE.md", "Notes. Run `skills/tidy/run.sh`.\n")
    write(NOTES + "/skills/tidy/SKILL.md", "# tidy\n")
    write(NOTES + "/skills/tidy/run.sh", "")
    write(BOT + "/bot.json", json.dumps({"id": "b1", "name": "Night Watch"}))
    write(BOT + "/SOUL.md", "You watch.\n")
    write(BOT + "/MEMORY.md", "- 2026-01-01: a fact.\n")
    write(BOT + "/skills/patrol/SKILL.md", "Tell bot:night watch.\n")
    for folder, target in ((".claude", BOT + "/skills"), (".agents", HOME + "/.agents/skills")):
        os.makedirs(f"{BOT}/{folder}")
        os.symlink(target, f"{BOT}/{folder}/skills")
    orca_says("repo", "repos", [{"displayName": "shop", "path": SHOP, "kind": "git"}, {"displayName": "notes", "path": NOTES, "kind": "folder"},
                                {"displayName": "jdstack", "path": SOURCE, "kind": "git"}])
    orca_says("bot", "bots", [{"id": "b1", "name": "Night Watch"}])
    orca_says("automations", "automations", [{"name": "Morning", "prompt": "Ask bot:Night Watch to read ~/notes."}])
    write(WORLD + "/bin/orca", f'#!/bin/sh\ncat "{WORLD}/orca-$1.json"\n')
    os.chmod(WORLD + "/bin/orca", 0o755)
    normal_week()
    os.symlink(HOME + "/.claude/projects", f"{HOME}/{profile}/projects")
    del ENV["GIT_AUTHOR_DATE"], ENV["GIT_COMMITTER_DATE"]

def normal_week(skills=10000, rule=RULE_TEXT):
    claude("shop1", SHOP, OPEN, EDIT, skills=skills, rule=rule)
    claude("shop2", HOME + "/orca/workspaces/shop/fix", OPEN, EDIT, skills=skills, rule=rule)
    claude("night1", BOT, skills=skills, rule=rule)
    codex("shopx", SHOP, CAT, PATCH, rule=rule)

def weekly_check():
    done = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, env=ENV)
    return done.returncode, done.stdout.splitlines(), done.stderr

def next_week(skills, rule=RULE_TEXT):
    "A week later: the stored sizes are 7 days old and new sessions load `skills` characters of skill list."
    path = HOME + "/.agents/.weekly-check.json"
    with open(path) as file:
        state = json.load(file)
    state["date"] = str(datetime.date.fromisoformat(state["date"]) - datetime.timedelta(days=7))
    write(path, json.dumps(state))
    normal_week(skills, rule)


# Each case: what happens, then the words of every line expected. No words means silence and exit 0.
cases = []
def case(name, *expected):
    return lambda change: cases.append((name, change, expected))

@case("clean home")
def _(): pass

# 1. installed skills
@case("1 skill changed after the install", ["recall", "jdstack#install"])
def _(): append(".agents/skills/recall/SKILL.md", "mine\n")
@case("1 rule edited in place", ["orca-harness", "jdstack#install"])
def _(): append(RULE, "- Deploy when you like.\n")
@case("1 skill missing", ["recall", "jdstack#install"])
def _(): shutil.rmtree(HOME + "/.agents/skills/recall")
@case("1 jdstack changed and was not installed", ["recall", "jdstack#install"])
def _(): commit(SOURCE, "skills/recall/SKILL.md", "new\n", push=False)
@case("1 jdstack dropped a skill", ["the skill recall", "jdstack#install"])
def _():
    git(SOURCE, "rm", "-rq", "skills/recall")
    git(SOURCE, "commit", "-qm", "drop")

# 2. the rule
@case("2 rule link replaced by a file", ["~/.claude/rules/operator.md", "jdstack#install"])
def _():
    os.remove(HOME + "/.claude/rules/operator.md")
    write(".claude/rules/operator.md", "My own rules.\n")
@case("2 rule link gone for Gemini", ["~/.gemini/config/AGENTS.md", "jdstack#install"])
def _(): os.remove(HOME + "/.gemini/config/AGENTS.md")
@case("2 Codex override file", ["AGENTS.override.md"])
def _(): write(".codex/AGENTS.override.md", "Other rules.\n")
@case("2 Claude session without the rule", ["1 session", "did not load", "bare1"])
def _(): claude("bare1", SHOP, rule="Other.")
@case("2 Codex session without the rule", ["1 session", "did not load", "bare2"])
def _(): codex("bare2", BOT, rule="Other.")
@case("2 session without the rule, but older than the rule or outside every repo")
def _():
    claude("old", SHOP, rule="Other.", start=time.time() - 2 * 86400)
    claude("outside", "/tmp/try", EDIT, rule="Other.")

# 3. copies
@case("3 copy of a jdstack skill in a repo", ["shop", ".agents/skills/recall", "delete"])
def _(): commit(SHOP, ".agents/skills/recall/SKILL.md", "copy\n")
@case("3 copy pushed by someone else, not pulled here", ["shop", ".agents/skills/recall", "delete"])
def _():
    commit(SHOP, ".agents/skills/recall/SKILL.md", "copy\n")
    git(SHOP, "reset", "-q", "--hard", "HEAD~1")
    git(SHOP, "update-ref", "refs/remotes/origin/main", "HEAD")
@case("3 lock entry in a repo", ["shop", "skills-lock.json", "delete"])
def _(): commit(SHOP, "skills-lock.json", '{"skills": {"recall": {"source": "someone/jdstack"}}}')
@case("3 copy in a bot", ["Night Watch", "skills/recall", "delete"])
def _(): write(BOT + "/skills/recall/SKILL.md", "copy\n")
@case("3 copy in a checkout, not in git", ["shop", "projects/shop/.agents/skills/recall", "delete"])
def _(): write(SHOP + "/.agents/skills/recall/SKILL.md", "copy\n")
@case("3 copy committed on the branch of a worktree", ["shop", "workspaces/shop/fix/.agents/skills/recall", "delete"])
def _():
    git(SHOP, "worktree", "add", "-qb", "fix", HOME + "/orca/workspaces/shop/fix")
    commit(HOME + "/orca/workspaces/shop/fix", ".agents/skills/recall/SKILL.md", "copy\n", push=False)
@case("3 copy on a worktree of a repo without a server", ["shop", "workspaces/shop/fix/.agents/skills/recall", "delete"])
def _():
    git(SHOP, "remote", "remove", "origin")
    git(SHOP, "worktree", "add", "-qb", "fix", HOME + "/orca/workspaces/shop/fix")
    commit(HOME + "/orca/workspaces/shop/fix", ".agents/skills/recall/SKILL.md", "copy\n", push=False)
@case("3 lock entry in a checkout, not in git", ["shop", "projects/shop/skills-lock.json", "delete"])
def _(): write(SHOP + "/skills-lock.json", '{"skills": {"recall": {"source": "someone/jdstack"}}}')
@case("3 copy deleted on main, an old branch still has it")
def _():
    commit(SHOP, ".agents/skills/recall/SKILL.md", "copy\n")
    git(SHOP, "worktree", "add", "-qb", "fix", HOME + "/orca/workspaces/shop/fix")
    git(SHOP, "rm", "-rq", ".agents/skills/recall")
    git(SHOP, "commit", "-qm", "drop")
    git(SHOP, "push", "-q", "origin", "main")
@case("3 lock file of an unknown shape")
def _(): commit(SHOP, "skills-lock.json", '{"skills": []}')

# 4. names of things that do not exist
@case("4 dead relative path in a repo", ["shop/AGENTS.md", "src/gone.md"])
def _(): commit(SHOP, "AGENTS.md", "Read `src/gone.md`.\n")
@case("4 dead relative paths in a link and an import", ["shop/CLAUDE.md", "src/gone.md"], ["shop/CLAUDE.md", "src/lost.md"])
def _(): commit(SHOP, "CLAUDE.md", "@src/gone.md\nSee [this](src/lost.md#top).\n")
@case("4 dead path in the rule", ["operator.md", "~/gone.md"])
def _():
    commit(SOURCE, "skills/orca-harness/rules/operator.md", RULE_TEXT + "- Read `~/gone.md`.\n", push=False)
    install()
@case("4 dead path in the person's own CLAUDE.md", ["~/.claude/CLAUDE.md", "~/gone.md"])
def _(): write(".claude/CLAUDE.md", "@~/gone.md\n")
@case("4 dead home path in a folder repo", ["notes/CLAUDE.md", "~/notes/gone.md"])
def _(): append(NOTES + "/CLAUDE.md", "See ~/notes/gone.md.\n")
@case("4 dead relative path in a folder repo", ["notes/CLAUDE.md", "skills/tidy/gone.md"])
def _(): append(NOTES + "/CLAUDE.md", "See `skills/tidy/gone.md`.\n")
@case("4 dead full path in a bot skill", ["Night Watch", "patrol", HOME + "/gone"])
def _(): append(BOT + "/skills/patrol/SKILL.md", f"Run {HOME}/gone/run.sh now.\n")
@case("4 dead bot in a memory", ["Night Watch", "MEMORY.md", "bot:Ghost"])
def _(): append(BOT + "/MEMORY.md", "- 2026-01-02: ask bot:Ghost first.\n")
@case("4 dead bot after a live one on the same line", ["Night Watch", "MEMORY.md", "bot:Ghost"])
def _(): append(BOT + "/MEMORY.md", "- 2026-01-02: ask bot:Night Watch and bot:Ghost first.\n")
@case("4 dead bot in an automation", ["Morning", "bot:Nightly"])
def _(): orca_says("automations", "automations", [{"name": "Morning", "prompt": "Ask bot:Nightly."}])

# 5. auto-memory
@case("5 auto-memory on in Claude", ["~/.claude/settings.json", "autoMemoryEnabled"])
def _(): write(".claude/settings.json", "{}")
@case("5 auto-memory on in an Orca profile", ["claude-profiles/one", "autoMemoryEnabled"])
def _(): write("Library/Application Support/orca/claude-profiles/one/home/settings.json", '{"autoMemoryEnabled": true}')

# 6. code without the method
@case("6 Claude edited code without the method", ["1 session", "poteto-mode", "wild1"])
def _(): claude("wild1", SHOP, EDIT)
@case("6 Codex edited code without the method", ["1 session", "poteto-mode", "wild2"])
def _(): codex("wild2", SHOP, PATCH)
@case("6 session of an Orca profile", ["1 session", "poteto-mode", "wild3"])
def _():
    write("Library/Application Support/orca/claude-profiles/two/home/settings.json", '{"autoMemoryEnabled": false}')
    claude("wild3", SHOP, EDIT, folder="Library/Application Support/orca/claude-profiles/two/home/projects/p")
@case("6 code written through the shell and committed", ["2 sessions", "poteto-mode", "shell1", "shell2"])
def _():
    git(SHOP, "checkout", "-qb", "fix")
    for file in ("one", "two"):
        write(f"{SHOP}/src/{file}.py", "x = 1\n")
        git(SHOP, "add", "-A")
        git(SHOP, "commit", "-qm", f"feat: add {file}")
    claude("shell1", SHOP, ("Bash", {"command": "sed -i '' s/a/b/ src/one.py && git add -A && git commit -qm 'feat: add one'"}), start=time.time() - 60)
    codex("shell2", SHOP, 'await tools.exec_command({cmd:"git -C . commit -m \\"feat: add two\\""})', start=time.time() - 60)
@case("6 code written through the shell in a clone inside a folder", ["1 session", "poteto-mode", "shell3"])
def _():
    os.makedirs(NOTES + "/clone")
    git(NOTES + "/clone", "init", "-qb", "main")
    write(NOTES + "/clone/a.py", "x = 1\n")
    git(NOTES + "/clone", "add", "-A")
    git(NOTES + "/clone", "commit", "-qm", "feat: add a")
    claude("shell3", NOTES + "/clone", ("Bash", {"command": "echo 'x = 1' > a.py && git add -A && git commit -qm 'feat: add a'"}), start=time.time() - 60)
@case("6 committed only text, deleted a copy, only named the commit of another session, or edited code weeks ago")
def _():
    write(SHOP + "/src/one.py", "x = 1\n")
    git(SHOP, "add", "-A")
    git(SHOP, "commit", "-qm", "feat: add one")
    commit(SHOP, "docs/a.md", "a\n")
    git(SHOP, "rm", "-q", "src/one.py")
    git(SHOP, "commit", "-qm", "chore: drop one")
    call = lambda text: ("Bash", {"command": text})
    claude("texts", SHOP, call("git commit -m change"), call("git commit -m 'chore: drop one'"), call("git log -1 # the last commit\ngh pr create --title 'feat: add one'"), start=time.time() - 60)
    claude("weeks", SHOP, EDIT, start=time.time() - 20 * 86400)
@case("6 committed only text, and days later someone else's code commit has a subject that its command contains")
def _():
    commit(SHOP, "docs/a.md", "a\n")
    claude("days", SHOP, ("Bash", {"command": "git commit -m 'docs: add a screenshot'"}), start=time.time() - 2 * 86400)
    write(SHOP + "/src/one.py", "x = 1\n")
    git(SHOP, "add", "-A")
    git(SHOP, "commit", "-qm", "screenshot")
@case("6 prompts name the method, nobody opens it", ["3 sessions", "poteto-mode", "named1", "named2", "named3"])
def _():
    text = "Read ~/.agents/skills/poteto-mode/worker.md. A load says 'Base directory for this skill: /x/skills/poteto-mode'."
    claude("named1", SHOP, EDIT, prompt=text)
    claude("named2", SHOP, EDIT, ("Bash", {"command": f'orca orchestration worker-start --prompt "{text}"'}), ("Agent", {"prompt": text}))
    codex("named3", SHOP, PATCH, f'await tools.spawn_agent({{message:"{text}"}})', prompt=text)
@case("6 method opened by its skill, a session that only read, one that only edited .md")
def _():
    claude("skill", SHOP, EDIT, extra=[{"type": "user", "isMeta": True, "message": {"role": "user", "content": [{"type": "text", "text": f"Base directory for this skill: {HOME}/.claude/skills/poteto-mode\n\n# poteto"}]}}])
    claude("folder", SHOP, EDIT, ("Bash", {"command": "cd ~/.agents/skills/poteto-mode && cat SKILL.md"}))
    claude("reader", SHOP, ("Read", {"file_path": SHOP + "/src/app.py"}))
    claude("writer", SHOP, ("Write", {"file_path": SHOP + "/README.md"}))
    codex("writer2", SHOP, PATCH.replace("src/app.py", "README.md"))

# 7. size of the loaded text (every Claude session of the clean home loads 10000 characters of skill list and about 1100 of the rest)
def after_weeks(*sizes):
    for size in sizes:
        weekly_check()
        next_week(size)
@case("7 grew 11%", ["Claude everywhere", "skill list", "10,000", "11,350"])
def _(): after_weeks(11350)
@case("7 grew 11%, second run that week says the same", ["Claude everywhere", "skill list", "10,000", "11,350"])
def _():
    after_weeks(11350)
    weekly_check()
@case("7 crept 6% and 6%", ["Claude everywhere", "skill list", "10,000", "11,450"])
def _(): after_weeks(10720, 11450)
@case("7 shrank, then grew back", ["Claude everywhere", "skill list", "8,000", "10,000"])
def _(): after_weeks(8000, 10000)
@case("7 Codex grew", ["Codex everywhere", "skills_instructions", "6,021", "9,021"])
def _():
    after_weeks(10000)
    codex("shopx", SHOP, CAT, PATCH, skills=9000)
@case("7 a repo's AGENTS.md grew", ["Claude in shop", "AGENTS.md", "500", "2,000"])
def _():
    after_weeks(10000)
    claude("shop3", SHOP, agents=2000)
@case("7 a bot's memory grew", ["bot Night Watch", "MEMORY.md"])
def _():
    after_weeks(10000)
    append(BOT + "/MEMORY.md", "- 2026-01-03: a long story. " + "m" * 1200 + "\n")
@case("7 a server that did not answer one week, a few more lines in a small file")
def _():
    server = [{"type": "attachment", "cwd": SHOP, "attachment": {"type": "mcp_instructions_delta", "addedNames": ["mail"], "addedBlocks": ["m" * 3000]}}]
    claude("early", SHOP)
    claude("served", SHOP, extra=server)
    after_weeks(10000)
    claude("served", SHOP, extra=server, agents=900)
@case("7 grew 5%")
def _(): after_weeks(10580)
@case("7 the week after an alarm")
def _(): after_weeks(11350, 11350)
@case("7 second run in the same week")
def _(): weekly_check()
@case("7 notes file with only a date")
def _(): write(".agents/.weekly-check.json", json.dumps({"date": str(datetime.date.today())}))

# 8. what could not be checked
@case("8 Orca down, the rest still checked", ["could not check", "Orca"], ["recall", "jdstack#install"])
def _():
    write(WORLD + "/bin/orca", "#!/bin/sh\nexit 1\n")
    append(".agents/skills/recall/SKILL.md", "mine\n")
@case("8 clone fails, the rest still checked", ["could not check", "jdstack"], ["bot:Ghost"])
def _():
    os.rename(SOURCE, SOURCE + "-gone")
    orca_says("repo", "repos", [{"displayName": "shop", "path": SHOP, "kind": "git"}])
    append(BOT + "/MEMORY.md", "- ask bot:Ghost.\n")
@case("8 a repo cannot be fetched", ["could not check", "shop"])
def _(): os.rename(WORLD + "/shop.git", WORLD + "/moved.git")

# harmless changes
@case("ok a normal commit, a new bot fact")
def _():
    commit(SHOP, "src/new.py", "x = 1\n")
    append(BOT + "/MEMORY.md", "- 2026-01-03: the shop opens at 9.\n")
@case("ok jdstack changed and was installed")
def _():
    weekly_check()
    commit(SOURCE, "skills/orca-harness/rules/operator.md", RULE_TEXT + "- One more line.\n", push=False)
    install()
    os.utime(f"{HOME}/{RULE}", (time.time() - 60,) * 2)
    next_week(10000, rule=RULE_TEXT + "- One more line.\n")


started, failed = time.time(), 0
if len(sys.argv) < 3:  # a quarter of the cases in each of four processes
    parts = [subprocess.Popen([sys.executable, __file__, "".join(sys.argv[1:]), str(n)]) for n in range(4)]
    failed = sum(part.wait() for part in parts)
    print(f"{failed} failed, {time.time() - started:.0f}s")
    shutil.rmtree(TEMP)
    sys.exit(bool(failed))
build()
os.rename(WORLD, CLEAN)
for name, change, expected in [c for c in cases if sys.argv[1] in c[0]][int(sys.argv[2])::4]:
    shutil.rmtree(WORLD, ignore_errors=True)
    shutil.copytree(CLEAN, WORLD, symlinks=True)
    change()
    code, printed, errors = weekly_check()
    good = code == bool(expected) and not errors and len(printed) == len(expected) and all(
        any(all(word in line for word in words) for line in printed) for words in expected)
    failed += not good
    detail = "" if good else "\n     ".join(["", f"exit {code}", *printed, errors])
    print(("ok   " if good else "FAIL ") + name + detail, flush=True)
shutil.rmtree(TEMP)
sys.exit(failed)
