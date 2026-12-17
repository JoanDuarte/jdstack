#!/usr/bin/env python3
"""Run a skill's evals with and without the skill, gate them, and log the result.

Usage: python3 gate.py <skill-dir> [--model <id>] [--runs <n>]

Runs `claude plugin eval` on <skill-dir>/evals, then passes only if:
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
import subprocess
import sys
import tempfile


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_dir", type=pathlib.Path)
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--runs", type=int, default=3)
    args = ap.parse_args()
    skill = args.skill_dir.resolve()
    cases = sorted(p.parent.name for p in (skill / "evals").glob("*/prompt.md"))
    if not cases:
        sys.exit(f"no eval cases in {skill}/evals")

    out = pathlib.Path(tempfile.mkdtemp(prefix="skill-gate-"))
    cmd = [
        "claude", "plugin", "eval", str(skill),
        "--runs", str(args.runs), "--model", args.model,
        "--allow-tools", "Write", "Edit", "--concurrency", "4",
        "--trust-plugin", "--no-publish", "--threshold", "0",
        "--output-dir", str(out), "--report", str(out / "report.html"),
        "--json", str(out / "result.json"),
    ]
    subprocess.run(cmd, check=True)
    result = json.loads((out / "result.json").read_text(encoding="utf-8"))

    problems = []
    loaded = {c["name"] for c in result["cases"]}
    problems += [f"{name}: case did not load" for name in cases if name not in loaded]
    rows = []
    for c in result["cases"]:
        with_runs = c["arms"].get("with", [])
        clean = sum(all(g["passed"] for g in r["graders"]) for r in with_runs)
        agg = c["aggregates"]
        verdict = "pass" if clean * 2 > len(with_runs) else "FAIL"
        if verdict == "FAIL":
            failed = sorted({g["name"] for r in with_runs for g in r["graders"] if not g["passed"]})
            problems.append(f"{c['name']}: {clean}/{len(with_runs)} clean runs, failing {failed}")
        rows.append(
            f"| {c['name']} | {clean}/{len(with_runs)} | "
            f"{agg['score']:.2f} | {agg.get('scoreWithout', 0):.2f} | {verdict} |"
        )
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
