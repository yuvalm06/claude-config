#!/usr/bin/env python3
"""Does /org beat plain Claude? Gives both the same 5 small jobs, then grades them with checks they never saw.

    python3 evals/run.py                     both ways, every job, once. Asks before it starts.
    python3 evals/run.py --mode org --case chain-pull --runs 3
    python3 evals/run.py --grade <folder> --case chain-pull      grade work you did by hand

This runs the real Claude Code and uses your real plan. Results go to evals/results/, which git ignores.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
CASES = sorted(d.name for d in (HERE / "cases").iterdir() if (d / "job.md").exists())
YES = "Approved, go with what you recommend. If something is waiting on me, pick the safer option and note it. Do not stop until the log ends in DONE."


def grade(case, folder):
    """Run the hidden checks against a folder. Returns (passed, total, names of the ones that failed)."""
    env = {**os.environ, "APP": str(pathlib.Path(folder).resolve())}
    env.pop("NODE_TEST_CONTEXT", None)
    run = subprocess.run(["node", "--test", "--test-reporter=tap", str(HERE / "cases" / case / "hidden.test.mjs")],
                         env=env, capture_output=True, text=True, timeout=120)
    count = {k: int(v) for k, v in re.findall(r"^# (tests|pass) (\d+)$", run.stdout, re.M)}
    failed = [n for n in re.findall(r"^\s*not ok \d+ - (.+)$", run.stdout, re.M) if not n.endswith(".mjs")]
    want = expected(case)
    return min(count.get("pass", 0), want), want, failed or ([] if count.get("pass") == want else ["would not load"])


def expected(case):
    """How many checks a case has, counted from the known good solution so a crash cannot shrink the total."""
    if case not in expected.seen:
        env = {**os.environ, "APP": str(overlay(case, "solution"))}
        env.pop("NODE_TEST_CONTEXT", None)
        out = subprocess.run(["node", "--test", "--test-reporter=tap", str(HERE / "cases" / case / "hidden.test.mjs")],
                             env=env, capture_output=True, text=True, timeout=120).stdout
        expected.seen[case] = int(re.search(r"^# tests (\d+)$", out, re.M)[1])
    return expected.seen[case]


expected.seen = {}


def overlay(case, layer=None):
    """A fresh copy of the starting project, with `solution` or `naive` on top if asked."""
    folder = pathlib.Path(tempfile.mkdtemp(prefix=f"eval-{case}-"))
    shutil.copytree(HERE / "cases" / case / "start", folder, dirs_exist_ok=True)
    if layer:
        shutil.copytree(HERE / "cases" / case / layer, folder, dirs_exist_ok=True)
    return folder


def claude(prompt, folder, a, resume=None):
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", prompt, "--output-format", "json",
           "--permission-mode", a.permission_mode, "--max-budget-usd", str(a.max_usd)]
    if a.model: cmd += ["--model", a.model]
    if resume: cmd += ["--resume", resume]
    run = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=a.max_minutes * 60)
    try:
        return json.loads(run.stdout)
    except json.JSONDecodeError:
        raise RuntimeError((run.stderr or run.stdout)[-400:] or f"exit {run.returncode}")


def finished(folder):
    logs = list(folder.glob("work/*/log.md"))
    return bool(logs) and all(log.read_text().rstrip().endswith("DONE") for log in logs)


def attempt(case, mode, a):
    folder = overlay(case)
    for c in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=eval", "-c", "user.email=eval@localhost", "commit", "-qm", "start"]):
        subprocess.run(["git", *c], cwd=folder, check=True)
    job = (HERE / "cases" / case / "job.md").read_text().strip()
    start, usd, note = time.time(), 0.0, ""
    try:
        out = claude(f"/org {job}" if mode == "org" else job, folder, a)
        usd += out.get("total_cost_usd") or 0
        for _ in range(a.max_replies if mode == "org" else 0):  # stands in for you at the three approvals
            if finished(folder): break
            out = claude(YES, folder, a, resume=out["session_id"])
            usd += out.get("total_cost_usd") or 0
        if mode == "org" and not finished(folder): note = "never reached DONE"
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        note = f"stopped: {str(e)[:200]}"
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=folder, capture_output=True, text=True).stdout.strip()
    passed, total, failed = grade(case, folder)
    return {"case": case, "mode": mode, "passed": passed, "total": total, "failed": failed, "usd": round(usd, 2),
            "minutes": round((time.time() - start) / 60, 1), "branch": branch, "note": note, "folder": str(folder)}


def report(rows):
    print(f"\n{'job':16}{'way':7}{'checks':>8}{'cost':>9}{'time':>9}  missed")
    for r in rows:
        print(f"{r['case']:16}{r['mode']:7}{r['passed']:>4}/{r['total']:<3}{'$' + format(r['usd'], '.2f'):>9}{str(r['minutes']) + ' min':>9}  "
              + (r["note"] or "; ".join(r["failed"][:3]) or "nothing"))
    for mode in ("plain", "org"):
        mine = [r for r in rows if r["mode"] == mode]
        if mine:
            clean = sum(r["passed"] == r["total"] for r in mine)
            print(f"\n{mode}: {clean} of {len(mine)} jobs fully right, {sum(r['passed'] for r in mine)} of {sum(r['total'] for r in mine)} checks, "
                  f"${sum(r['usd'] for r in mine):.2f}, {sum(r['minutes'] for r in mine):.0f} min")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=["both", "plain", "org"], default="both")
    p.add_argument("--case", choices=CASES)
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--model")
    p.add_argument("--max-usd", type=float, default=10, help="stop any single call to Claude at this cost")
    p.add_argument("--max-minutes", type=int, default=60)
    p.add_argument("--max-replies", type=int, default=6, help="how many times to say yes to /org")
    p.add_argument("--permission-mode", default="auto")
    p.add_argument("--grade", metavar="FOLDER")
    p.add_argument("--yes", action="store_true", help="do not ask before starting")
    a = p.parse_args()

    if a.grade:
        if not a.case: p.error("--grade needs --case")
        passed, total, failed = grade(a.case, a.grade)
        print(f"{passed} of {total}" + "".join(f"\n  missed: {f}" for f in failed))
        return

    todo = [(c, m) for _ in range(a.runs) for c in ([a.case] if a.case else CASES) for m in (["plain", "org"] if a.mode == "both" else [a.mode])]
    print(f"{len(todo)} runs of the real Claude Code on your plan. /org runs cost many times more than plain ones.")
    if not a.yes and input("Start? [y/N] ").strip().lower() != "y":
        return
    rows, stamp = [], datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
    (HERE / "results").mkdir(exist_ok=True)
    for case, mode in todo:
        print(f"  {case}, {mode} ...", flush=True)
        rows.append(attempt(case, mode, a))
        (HERE / "results" / f"{stamp}.json").write_text(json.dumps(rows, indent=1))
    report(rows)


if __name__ == "__main__":
    main()
