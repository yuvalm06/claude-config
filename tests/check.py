#!/usr/bin/env python3
"""Quick check of the /org files. No packages, no network, a few seconds. Run it after editing any agent.

    python3 tests/check.py
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = {"name", "description", "tools", "model", "maxTurns", "isolation", "color", "omitClaudeMd", "skills", "hooks", "mcpServers"}
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
READ_ONLY = {"lead-qa", "user-tester", "design-critic", "lead-security", "red-team", "org-scout", "fact-checker"}
OWN_COPY = {"lead-qa", "user-tester", "design-critic", "lead-security", "org-builder"}


def front(path):
    """Read the small part of YAML these files use: `key: value` and lists of `- item`."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text(), re.S)
    if not m:
        raise SystemExit(f"{path}: no frontmatter")
    fm, key = {}, None
    for line in m[1].split("\n"):
        if top := re.match(r"(\w+):\s*(.*)$", line):
            key = top[1]
            fm[key] = top[2] or []
        elif (item := re.match(r"  - (\S+)$", line)) and isinstance(fm.get(key), list):
            fm[key].append(item[1])
    fm["_raw"] = m[1]
    return fm, m[2]


def agents():
    return {f.stem: front(f) for f in sorted((ROOT / "agents").glob("*.md"))}


def listed(tools):
    return [t.strip() for t in tools.split(",")]


def check_agents(bad):
    every = agents()
    org = (ROOT / "commands/org.md").read_text()
    for name, (fm, body) in every.items():
        def say(msg):
            bad.append(f"agents/{name}.md: {msg}")
        if fm.get("name") != name: say("name does not match the file")
        if extra := set(fm) - FIELDS - {"_raw"}: say(f"unknown setting {extra}")
        if fm.get("color") not in COLORS | {None}: say("unknown color")
        if ": " in fm["description"] and not fm["description"].startswith('"'): say("a colon in the description breaks the file")
        if "tools" not in fm:
            say("no tools list, so it would get email, databases and everything else you connect")
            continue
        tools = listed(fm["tools"])
        if not str(fm.get("maxTurns", "")).isdigit(): say("no step limit")
        if "org-rules" not in fm["skills"]: say("shared rules not loaded")
        for s in fm["skills"]:
            if not (ROOT / "skills" / s / "SKILL.md").exists(): say(f"skill {s} does not exist")
        if "Bash" in tools and "org-guard.py" not in fm["_raw"]: say("has a shell but no guard")
        if ("mcp__playwright__*" in tools) != ("playwright:" in fm["_raw"]): say("browser tools and browser setup do not match")
        if other := [t for t in tools if t.startswith("mcp__") and t != "mcp__playwright__*"]: say(f"has a connected app: {other}")
        if name in READ_ONLY and {"Write", "Edit"} & set(tools): say("a checker must not have edit tools")
        if (name in OWN_COPY) != (fm.get("isolation") == "worktree"): say("own copy setting is wrong")
        calls = {a for a in every if a != name and re.search(rf"`{a}`", body)}
        if bool(calls) != ("Agent" in tools): say(f"names {calls or 'nobody'} but {'can' if 'Agent' in tools else 'cannot'} start agents")
        if "## Lessons" not in body: say("no Lessons section")
        if len(re.findall(r"^- ", body.split("## Lessons")[-1], re.M)) > 10: say("more than 10 lessons")
        rest = org + "".join(b for n, (_, b) in every.items() if n != name)
        if name not in rest: say("nobody ever calls it")
    names = r"\b(?:lead-[a-z]+|red-team|design-critic|user-tester|fact-checker|org-(?:builder|scout|test-writer))\b"
    for f in [ROOT / "commands/org.md", *(ROOT / "agents").glob("*.md")]:
        for word in set(re.findall(names, f.read_text())) - set(every):
            bad.append(f"{f.name}: mentions {word}, which does not exist")
    return len(every)


def check_words(bad):
    ours = [ROOT / "CLAUDE.md", ROOT / "commands/org.md", ROOT / "commands/boot.md", ROOT / "commands/state.md",
            *(ROOT / "agents").glob("*.md"), *(ROOT / "skills").glob("org-*/SKILL.md")]
    for f in ours:
        if re.search("[\u2013\u2014]", f.read_text()): bad.append(f"{f.relative_to(ROOT)}: long dash")
    here = {f.stem for f in (ROOT / "commands").glob("*.md")}
    for f in (ROOT / "commands").glob("*.md"):
        for line in f.read_text().split("\n"):
            if "ommand" in line and "from:" in line or "prefer:" in line:
                if gone := set(re.findall(r"/([a-z-]+)", line)) - here:
                    bad.append(f"commands/{f.name}: recommends commands that do not exist: {sorted(gone)}")


GUARD = [  # (command, should it be blocked)
    ("git push origin main", True), ("git -C /x push", True), ("cd app && git push", True), ("npx vercel --prod", True),
    ("vercel deploy --prod --yes", True), ("npx eas-cli@latest submit -p ios", True), ("bash -c 'git push -f'", True),
    ("FOO=1 npm publish", True), ("echo $(git push)", True), ("supabase db push", True), ("rm -rf ~", True), ("rm -rf .git", True),
    ("npm test\ngit push", True), ("pnpm dlx wrangler deploy", True), ("eval \"git push\"", True), ("true;git push", True),
    ("git commit -m 'stop git push from agents'", False), ("echo 'git push'", False), ("grep -rn 'npm publish' docs", False),
    ("git status && npm test", False), ("rm -rf node_modules dist", False), ("vercel dev", False), ("supabase start", False),
    ("git log --oneline | head", False), ("npx playwright screenshot http://localhost:3000 a.png", False), ("git stash", False),
]


def check_guard(bad):
    for cmd, want in GUARD:
        run = subprocess.run([sys.executable, str(ROOT / "hooks/org-guard.py")], input=json.dumps({"tool_input": {"command": cmd}}),
                             capture_output=True, text=True)
        if run.returncode != (2 if want else 0):
            bad.append(f"guard: {cmd!r} should be {'blocked' if want else 'allowed'}, got exit {run.returncode} {run.stderr[-120:]}")
    return len(GUARD)


def check_evals(bad):
    """Each eval job must fail as given, fail with the quick answer, and pass with the good one."""
    if not shutil.which("node"):
        print("no node, so the eval jobs were not checked")
        return 0
    sys.path.insert(0, str(ROOT / "evals"))
    import run
    for case in run.CASES:
        for layer, should_pass in ((None, False), ("naive", False), ("solution", True)):
            folder = run.overlay(case, layer)
            passed, total, _ = run.grade(case, folder)
            if (passed == total) != should_pass:
                bad.append(f"evals/{case}: {layer or 'start'} got {passed} of {total}")
            own = subprocess.run(["node", "--test"], cwd=folder, capture_output=True, text=True)
            if own.returncode:
                bad.append(f"evals/{case}: {layer or 'start'} fails the project's own visible tests")
            shutil.rmtree(folder, ignore_errors=True)
    return len(run.CASES)


if __name__ == "__main__":
    bad = []
    n = check_agents(bad)
    check_words(bad)
    g = check_guard(bad)
    e = check_evals(bad)
    print(f"{n} agents, {g} guard cases, {e} eval jobs")
    print("\n".join(["PROBLEMS:"] + bad) if bad else "ALL GOOD")
    sys.exit(bool(bad))
