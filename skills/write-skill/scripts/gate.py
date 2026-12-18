#!/usr/bin/env python3
"""Gate a skill on its evals: with vs without the skill, train vs held-out test.

Usage:
  python3 gate.py <skill-dir> [--freeze [--held-out]] [--against <old SKILL.md>]
                  [--model <id>] [--judge-model <id>] [--runs <n>] [--keep-temp]

--freeze      Draw the train/test split and record the eval set's hash in
              evals/split.json. Run it once, after the cases and graders are
              final and before any result is seen. Later runs refuse to start
              if a case or grader changed since. A refreeze keeps every
              case's earlier side; new cases are split at random, or all go
              to test with --held-out (for unseen cases added to a saturated
              test split).
--against     Also run this older SKILL.md on the same cases, in the same
              invocation, and say whether to keep the new version: KEEP only
              when train and test both improve beyond noise.

The gate passes when the shape is right, every case loads and runs, every case
is clean in most runs with the skill, and on the test split the skill beats no
skill beyond noise. Scores carry a 95% CI (normal approximation over case x run
pairs, never narrower than 1/sqrt(n)). Only train failures are printed by name.
A row per version goes to evals/HISTORY.md.
"""

import argparse
import datetime
import hashlib
import json
import math
import pathlib
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

KINDS = ("trigger", "no-trigger", "task")


def case_files(skill: pathlib.Path, case: str) -> list:
    return sorted(p for p in (skill / "evals" / case).rglob("*") if p.is_file())


def eval_hash(skill: pathlib.Path, cases: list) -> str:
    h = hashlib.sha256()
    for case in cases:
        for p in case_files(skill, case):
            h.update(str(p.relative_to(skill)).encode() + b"\0" + p.read_bytes())
    return h.hexdigest()[:12]


def kind(skill: pathlib.Path, case: str) -> str:
    graders = [g.read_text(encoding="utf-8") for g in (skill / "evals" / case / "graders").glob("*.md")]
    fires = [g for g in graders if "type: tool_used" in g and f"input_match: {skill.name}" in g]
    if any("max: 0" in g for g in fires):
        return "no-trigger"
    return "trigger" if fires else "task"


def shape_problems(skill: pathlib.Path, skill_md: pathlib.Path, cases: list) -> list:
    text = skill_md.read_text(encoding="utf-8")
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
    kinds = [kind(skill, c) for c in cases]
    tasks = sum(
        any("type: tool_used" not in g.read_text(encoding="utf-8")
            for g in (skill / "evals" / c / "graders").glob("*.md"))
        for c in cases
    )
    if tasks < 2:
        problems.append("need at least 2 cases with graders on the result")
    if "disable-model-invocation: true" not in front:
        for k in ("trigger", "no-trigger"):
            if kinds.count(k) < 2:
                problems.append(f"need at least 2 {k} cases (tool_used Skill, input_match: {skill.name})")
    words = lambda s: re.findall(r"[a-z0-9']+", s.lower())
    refs = "".join(p.read_text(encoding="utf-8") for p in (skill / "references").glob("*.md"))
    skill_text = " ".join(words(text + " " + refs))
    for case in cases:
        body = (skill / "evals" / case / "prompt.md").read_text(encoding="utf-8").split("---")[-1]
        w = words(body)
        for i in range(len(w) - 7):
            if " ".join(w[i:i + 8]) in skill_text:
                problems.append(f"the skill quotes eval case {case}: fix behavior, never paste cases")
                break
    return problems


def freeze(skill: pathlib.Path, cases: list, digest: str, held_out: bool) -> dict:
    split_file = skill / "evals" / "split.json"
    prior = json.loads(split_file.read_text(encoding="utf-8")) if split_file.exists() else {}
    seed = int(digest, 16)
    rng = random.Random(seed)
    split = {"eval_hash": digest, "seed": seed, "train": [], "test": []}
    for part in ("train", "test"):
        split[part] = [c for c in prior.get(part, []) if c in cases]
    new = [c for c in cases if c not in split["train"] + split["test"]]
    for k in KINDS:
        group = sorted(c for c in new if kind(skill, c) == k)
        rng.shuffle(group)
        n_test = len(group) if held_out else round(len(group) * 0.4)
        split["test"] += group[:n_test]
        split["train"] += group[n_test:]
    split["train"].sort()
    split["test"].sort()
    split_file.write_text(json.dumps(split, indent=2) + "\n", encoding="utf-8")
    return split


def ci(values: list) -> tuple:
    n = len(values)
    if n == 0:
        return 0.0, 1.0
    sd = statistics.stdev(values) if n > 1 else 1.0
    return statistics.fmean(values), max(1.96 * sd / math.sqrt(n), 1 / math.sqrt(n))


def run_eval(target: pathlib.Path, args, ablation: str, out: pathlib.Path) -> dict:
    cmd = [
        "claude", "plugin", "eval", str(target),
        "--runs", str(args.runs), "--model", args.model, "--judge-model", args.judge_model,
        "--ablation", ablation, "--allow-tools", "Write", "Edit", "--concurrency", "4",
        "--scaffold", "--trust-plugin", "--no-publish", "--threshold", "0",
        "--output-dir", str(out), "--report", str(out / "report.html"),
        "--json", str(out / "result.json"),
    ] + ["--keep-temp"] * args.keep_temp
    subprocess.run(cmd)
    if not (out / "result.json").exists():
        sys.exit(f"FAIL claude plugin eval wrote no result in {out}")
    return json.loads((out / "result.json").read_text(encoding="utf-8"))


def scores(result: dict, cases: list, problems: list) -> dict:
    """Per case: per-run scores for each arm, clean with-skill runs, failing graders, judge votes."""
    if result["partial"]:
        problems.append("the run stopped early: results are partial")
    by_case = {}
    for c in result["cases"]:
        entry = {"with": [], "without": [], "clean": 0, "failing": set(), "votes": []}
        for arm in ("with", "without"):
            for r in c["arms"].get(arm, []):
                if r["error"] is not None or not r["graders"]:
                    problems.append(f"{c['name']}: a run errored ({r['error']}): infra, not the skill")
                    continue
                graders = r["graders"] if arm == "with" else [g for g in r["graders"] if g["scored"]]
                entry[arm].append(statistics.fmean(g["passed"] for g in graders) if graders else 1.0)
                if arm == "with":
                    entry["clean"] += all(g["passed"] for g in graders)
                    entry["failing"] |= {g["name"] for g in graders if not g["passed"]}
                entry["votes"] += [g["judgeVotes"] for g in r["graders"] if g.get("judgeVotes")]
        by_case[c["name"]] = entry
    problems += [f"{name}: case did not load" for name in cases if name not in by_case]
    return by_case


def paired(a: dict, b: dict, arm_a: str, arm_b: str, ids: list) -> list:
    out = []
    for case in ids:
        if case in a and case in b:
            out += [y - x for x, y in zip(a[case][arm_a], b[case][arm_b])]
    return out


def flat(s: dict, arm: str, ids: list) -> list:
    return [v for c in ids if c in s for v in s[c][arm]]


def report(label: str, s: dict, split: dict, problems: list, warnings: list) -> dict:
    rows = {}
    for part in ("train", "test"):
        ids = split[part]
        w, wh = ci(flat(s, "with", ids))
        wo, _ = ci(flat(s, "without", ids))
        d, dh = ci(paired(s, s, "without", "with", ids))
        rows[part] = (len(ids), w, wh, wo, d, dh)
        if wo >= 0.95:
            warnings.append(f"{label} {part}: no skill already scores {wo:.2f}, little headroom to show")
        verdict = "beats no skill" if d - dh > 0 else "within noise"
        print(f"{label} {part}: with {w:.2f}±{wh:.2f}  without {wo:.2f}  delta {d:+.2f}±{dh:.2f} ({verdict})")
    if rows["test"][4] - rows["test"][5] <= 0:
        problems.append(f"{label}: on the test split the gain over no skill is within noise")
    for case in split["train"]:
        e = s.get(case)
        if e and e["clean"] * 2 <= len(e["with"]):
            problems.append(f"{label} train {case}: {e['clean']}/{len(e['with'])} clean, failing {sorted(e['failing'])}")
    bad_test = [c for c in split["test"] if c in s and s[c]["clean"] * 2 <= len(s[c]["with"])]
    if bad_test:
        problems.append(f"{label}: {len(bad_test)} held-out test case(s) not clean in most runs (names withheld)")
    sds = [statistics.pstdev(e["with"]) for e in s.values() if len(e["with"]) > 1]
    votes = [v for e in s.values() for v in e["votes"]]
    agree = sum(len(set(v)) == 1 for v in votes) / len(votes) if votes else 1.0
    if agree < 0.9:
        warnings.append(f"{label}: the judge's repeated votes on the same output agree only {agree:.0%}")
    return {"rows": rows, "sd": statistics.fmean(sds) if sds else 0.0, "agree": agree, "votes": len(votes)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_dir", type=pathlib.Path)
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--held-out", action="store_true", help="with --freeze: new cases all go to test")
    ap.add_argument("--against", type=pathlib.Path, help="older SKILL.md to compare against")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--judge-model", default="claude-sonnet-5-5")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--keep-temp", action="store_true", help="keep run traces to audit them")
    args = ap.parse_args()
    if args.judge_model == args.model:
        sys.exit("FAIL the judge must not be the model under test")
    skill = args.skill_dir.resolve()
    cases = sorted(p.parent.name for p in (skill / "evals").glob("*/prompt.md"))
    if not cases:
        sys.exit(f"no eval cases in {skill}/evals")
    digest = eval_hash(skill, cases)
    split_file = skill / "evals" / "split.json"
    if args.freeze:
        split = freeze(skill, cases, digest, args.held_out)
        print(f"froze eval set {digest}: train {split['train']}, test {len(split['test'])} cases")
        return 0
    if not split_file.exists():
        sys.exit("FAIL no evals/split.json: run with --freeze once the cases and graders are final")
    split = json.loads(split_file.read_text(encoding="utf-8"))
    if split["eval_hash"] != digest or sorted(split["train"] + split["test"]) != cases:
        sys.exit("FAIL cases or graders changed since --freeze: refreeze, then rerun every version you compare")
    shape = shape_problems(skill, skill / "SKILL.md", cases)
    if args.against:
        shape += [f"--against: {p}" for p in shape_problems(skill, args.against, cases)
                  if "quotes eval case" in p]
    if shape:
        sys.exit("\n".join(f"FAIL {p}" for p in shape))

    problems, warnings = [], []
    out = pathlib.Path(tempfile.mkdtemp(prefix="skill-gate-"))
    new = scores(run_eval(skill, args, "with-without", out / "new"), cases, problems)
    versions = [("new", skill / "SKILL.md", new, report("new", new, split, problems, warnings))]
    verdict = None
    if args.against:
        old_dir = out / "old-skill" / skill.name
        shutil.copytree(skill, old_dir, ignore=shutil.ignore_patterns("results"))
        shutil.copy(args.against, old_dir / "SKILL.md")
        old = scores(run_eval(old_dir, args, "none", out / "old"), cases, problems)
        versions.append(("old", args.against, old, None))
        gains = {p: ci(paired(old, new, "with", "with", split[p])) for p in ("train", "test")}
        for p, (d, h) in gains.items():
            print(f"new vs old {p}: {d:+.2f}±{h:.2f}")
        real = {p: d - h > 0 for p, (d, h) in gains.items()}
        verdict = ("KEEP: train and test both improve beyond noise" if all(real.values())
                   else "REVERT: only train improves, which is overfitting" if real["train"]
                   else "REVERT: no gain beyond noise on both train and test")
        verdict += " (" + ", ".join(f"{p} {d:+.2f} ± {h:.2f}" for p, (d, h) in gains.items()) + ")"
        print(verdict)

    history = skill / "evals" / "HISTORY.md"
    if not history.exists():
        history.write_text("# Eval history\n\nWritten by write-skill/scripts/gate.py. Newest last.\n", encoding="utf-8")
    day = datetime.date.today().isoformat()
    with history.open("a", encoding="utf-8") as f:
        f.write(f"\n## {day} · eval set {digest} · {args.model}, judge {args.judge_model} · "
                f"{args.runs} runs · **{'PASS' if not problems else 'FAIL'}**\n")
        for label, md, s, r in versions:
            version = hashlib.sha256(pathlib.Path(md).read_bytes()).hexdigest()[:8]
            f.write(f"\n{label} SKILL.md `{version}`\n\n"
                    "| Split | Cases | With skill | Without skill | Delta |\n|---|---|---|---|---|\n")
            for part in ("train", "test"):
                if r:
                    n, w, wh, wo, d, dh = r["rows"][part]
                    f.write(f"| {part} | {n} | {w:.2f} ± {wh:.2f} | {wo:.2f} | {d:+.2f} ± {dh:.2f} |\n")
                else:
                    w, wh = ci(flat(s, "with", split[part]))
                    f.write(f"| {part} | {len(split[part])} | {w:.2f} ± {wh:.2f} | | |\n")
            if r:
                f.write(f"\nRun-to-run SD per case: {r['sd']:.2f}. Judge vote agreement: "
                        f"{r['agree']:.0%} of {r['votes']} graded outputs.\n")
        if verdict:
            f.write(f"\n{verdict}\n")
        for line in problems + [f"warning: {w}" for w in warnings]:
            f.write(f"\n- {line}")
        f.write("\n")
    print(f"report: {out}\nhistory: {history}")
    for w in warnings:
        print(f"WARN {w}")
    for p in problems:
        print(f"FAIL {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
