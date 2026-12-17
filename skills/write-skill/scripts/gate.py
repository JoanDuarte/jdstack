#!/usr/bin/env python3
"""Run a skill's evals with and without the skill, gate them, and log the result.

Usage: python3 gate.py <skill-dir> [--model <id>] [--runs <n>] [--keep-temp]

First checks the shape: frontmatter name equals the folder name, a description,
SKILL.md at most 100 lines, at least 2 task cases, and, unless the skill is
explicit-only, at least 2 trigger and 2 no-trigger cases. Then runs
`claude plugin eval` on <skill-dir>/evals and passes only if:
  1. every case folder loaded (the CLI skips a broken case with only a warning),
  2. each case passes every grader, trigger checks included, in a majority of
     the with-skill runs,
  3. the skill scores higher with it than without it, averaged over all cases.
Appends one row per case to <skill-dir>/evals/HISTORY.md. Exits 1 on failure.
"""

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile


def shape_problems(skill: pathlib.Path, cases: list) -> list:
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    front = text.split("---")[1] if text.startswith("---") else ""
    problems = []
    if not re.search(rf"^name: *{re.escape(skill.name)} *$", front, re.M):
        problems.append(f"frontmatter name must be the folder name, {skill.name}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", skill.name):
        problems.append("folder name must be lowercase words joined by hyphens")
    if not re.search(r"^description: *\S", front, re.M):
        problems.append("frontmatter needs a description")
    if len(text.splitlines()) > 100:
        problems.append("SKILL.md is over 100 lines: move long material to references/")
    kinds = {"task": 0, "trigger": 0, "no-trigger": 0}
    for case in cases:
        graders = [g.read_text(encoding="utf-8") for g in (skill / "evals" / case / "graders").glob("*.md")]
        fires = [g for g in graders if "type: tool_used" in g and f"input_match: {skill.name}" in g]
        if any("max: 0" in g for g in fires):
            kinds["no-trigger"] += 1
        elif fires:
            kinds["trigger"] += 1
        if len(graders) > len(fires):
            kinds["task"] += 1
    if kinds["task"] < 2:
        problems.append("need at least 2 task cases with graders on the result")
    if "disable-model-invocation: true" not in front:
        for kind in ("trigger", "no-trigger"):
            if kinds[kind] < 2:
                problems.append(f"need at least 2 {kind} cases (tool_used Skill, input_match: {skill.name})")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_dir", type=pathlib.Path)
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--keep-temp", action="store_true", help="keep run traces to audit them")
    args = ap.parse_args()
    skill = args.skill_dir.resolve()
    cases = sorted(p.parent.name for p in (skill / "evals").glob("*/prompt.md"))
    if not cases:
        sys.exit(f"no eval cases in {skill}/evals")
    shape = shape_problems(skill, cases)
    if shape:
        sys.exit("\n".join(f"FAIL {p}" for p in shape))

    out = pathlib.Path(tempfile.mkdtemp(prefix="skill-gate-"))
    cmd = [
        "claude", "plugin", "eval", str(skill),
        "--runs", str(args.runs), "--model", args.model,
        "--allow-tools", "Write", "Edit", "--concurrency", "4",
        "--trust-plugin", "--no-publish", "--threshold", "0",
        "--output-dir", str(out), "--report", str(out / "report.html"),
        "--json", str(out / "result.json"),
    ] + ["--keep-temp"] * args.keep_temp
    subprocess.run(cmd)
    if not (out / "result.json").exists():
        sys.exit("FAIL claude plugin eval wrote no result")
    result = json.loads((out / "result.json").read_text(encoding="utf-8"))

    problems = []
    loaded = {c["name"] for c in result["cases"]}
    problems += [f"{name}: case did not load" for name in cases if name not in loaded]
    rows = []
    for c in result["cases"]:
        with_runs = c["arms"].get("with", [])
        clean = sum(
            r["error"] is None and r["graders"] and all(g["passed"] for g in r["graders"])
            for r in with_runs
        )
        agg = c["aggregates"]
        verdict = "pass" if clean * 2 > len(with_runs) else "FAIL"
        if verdict == "FAIL":
            failed = sorted({g["name"] for r in with_runs for g in r["graders"] if not g["passed"]})
            problems.append(f"{c['name']}: {clean}/{len(with_runs)} clean runs, failing {failed}")
        rows.append(
            f"| {c['name']} | {clean}/{len(with_runs)} | "
            f"{agg['score']:.2f} | {agg.get('scoreWithout', 0):.2f} | {verdict} |"
        )
    if result["partial"]:
        problems.append("the run stopped early: results are partial")
    delta = result["aggregates"].get("meanDelta", 0)
    if delta <= 0:
        problems.append(f"mean delta {delta:.2f}: the skill does not beat no skill")

    history = skill / "evals" / "HISTORY.md"
    if not history.exists():
        history.write_text(
            "# Eval history\n\nWritten by write-skill/scripts/gate.py. Newest last.\n",
            encoding="utf-8",
        )
    day = datetime.date.today().isoformat()
    version = hashlib.sha256((skill / "SKILL.md").read_bytes()).hexdigest()[:8]
    with history.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {day} · SKILL.md {version} · {args.model} · Claude Code {result['claudeVersion']} · "
            f"{args.runs} runs · mean delta {delta:+.2f} · "
            f"{'PASS' if not problems else 'FAIL'}\n\n"
            "| Case | Clean with-skill runs | Score with | Score without | Verdict |\n"
            "|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
        )
    print(f"report: {out / 'report.html'}\nhistory: {history}")
    for p in problems:
        print(f"FAIL {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
