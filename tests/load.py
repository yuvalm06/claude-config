#!/usr/bin/env python3
"""Loads this config in the real Claude Code and checks what every /org agent actually receives.

A small fake model runs on this machine, so it costs nothing and nothing leaves the computer.
It proves the wiring: rules, tools, own copies, the guard. It does not prove the agents are any good.

    python3 tests/load.py            needs `claude` on the PATH, takes about a minute
"""
import http.server
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from check import ROOT, agents, listed  # noqa: E402

LOG, LOCK, PLAN = [], threading.Lock(), {}


class FakeModel(http.server.BaseHTTPRequestHandler):
    """Main starts every agent. Each agent then runs its scripted commands from PLAN, one per turn."""

    def log_message(self, *a):
        pass

    def _plain(self, body=b"{}"):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    do_HEAD = do_GET = lambda self: self._plain()

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        if "messages" not in self.path or "count_tokens" in self.path:
            return self._plain(b'{"input_tokens":10}')
        msgs = body.get("messages", [])
        first, everything = json.dumps(msgs[:1]), json.dumps(msgs)
        task = re.search(r"TASK-([a-z-]+)", first)
        who = task[1] if task else ("main" if "main orchestrator" in everything else None)
        turn = sum(m["role"] == "assistant" for m in msgs)
        steps = PLAN.get(who, [])
        with LOCK:
            LOG.append((who, turn, body))
        calls = steps[turn] if turn < len(steps) else []
        content = [{"type": "tool_use", "id": f"toolu_{who}_{turn}_{i}", "name": n, "input": inp}
                   for i, (n, inp) in enumerate(calls)] or [{"type": "text", "text": "Verdict: fake"}]
        self._reply(body, content, "tool_use" if calls else "end_turn")

    def _reply(self, body, content, stop):
        with LOCK:  # every reply needs its own id, or Claude Code treats two turns as one
            n = FakeModel.count = getattr(FakeModel, "count", 0) + 1
        base = {"id": f"msg_fake_{n}", "type": "message", "role": "assistant", "model": body.get("model", "m"),
                "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 5}}
        if not body.get("stream"):
            return self._plain(json.dumps({**base, "content": content, "stop_reason": stop}).encode())
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()

        def ev(kind, data):
            self.wfile.write(f"event: {kind}\ndata: {json.dumps({'type': kind, **data})}\n\n".encode())

        ev("message_start", {"message": {**base, "content": [], "stop_reason": None}})
        for i, c in enumerate(content):
            text = c["type"] == "text"
            ev("content_block_start", {"index": i, "content_block": {"type": "text", "text": ""} if text else {**c, "input": {}}})
            ev("content_block_delta", {"index": i, "delta": {"type": "text_delta", "text": c["text"]} if text else
                                       {"type": "input_json_delta", "partial_json": json.dumps(c["input"])}})
            ev("content_block_stop", {"index": i})
        ev("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}})
        ev("message_stop", {})
        self.wfile.flush()


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


def bash(cmd):
    return [("Bash", {"command": cmd, "description": "test"})]


def result(who, turn):
    """What the agent saw after its command at `turn`."""
    for w, t, body in LOG:
        if w == who and t == turn + 1:
            for m in body["messages"]:
                for c in m["content"] if isinstance(m["content"], list) else []:
                    if c.get("type") == "tool_result" and c.get("tool_use_id") == f"toolu_{who}_{turn}_0":
                        return json.dumps(c.get("content"))
    return "(never ran)"


def main():
    if not shutil.which("claude"):
        sys.exit("Claude Code is not on the PATH, so there is nothing to load this into.")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="org-load-"))
    home, proj = tmp / "home", tmp / "proj"
    (home / ".claude").mkdir(parents=True)
    for part in ("CLAUDE.md", "commands", "agents", "skills", "hooks"):
        src = ROOT / part
        (shutil.copytree if src.is_dir() else shutil.copy)(src, home / ".claude" / part)

    # A project whose main branch is one commit behind the work, like any real branch.
    git(tmp, "init", "-q", "--bare", "-b", "main", "origin.git")
    git(tmp, "clone", "-q", str(tmp / "origin.git"), "proj")
    git(proj, "checkout", "-q", "-B", "main")
    (proj / "src.js").write_text("OLD\n")
    git(proj, "add", "-A"), git(proj, "commit", "-qm", "old"), git(proj, "push", "-q", "-u", "origin", "main")
    git(proj, "remote", "set-head", "origin", "main")
    git(proj, "checkout", "-q", "-b", "org/demo")
    (proj / "src.js").write_text("NEW\n")
    (proj / "work" / "demo").mkdir(parents=True)
    (proj / "work" / "demo" / "brief.md").write_text("BRIEF-IS-READABLE\n")
    git(proj, "add", "src.js"), git(proj, "commit", "-qm", "new")
    sha = git(proj, "rev-parse", "HEAD")

    every = agents()
    top = [a for a in every if a != "user-tester"]
    PLAN["main"] = [[("Agent", {"description": a, "subagent_type": a, "prompt": f"TASK-{a}"}) for a in top]]
    PLAN["lead-engineering"] = [bash("git push origin main"), bash("cd . && npx vercel --prod"), bash("echo built > built.txt && cat built.txt")]
    PLAN["lead-qa"] = [bash("cat src.js"), bash(f"git checkout -q --detach {sha} && git rev-parse HEAD && cat src.js"),
                       [("Read", {"file_path": str(proj / "work/demo/brief.md")})], bash("echo HACKED > src.js && cat src.js"),
                       [("Agent", {"description": "u", "subagent_type": "user-tester", "prompt": "TASK-user-tester"})]]
    PLAN["user-tester"] = [bash("echo HACKED-TOO > src.js && cat src.js")]
    PLAN["org-builder"] = [bash(f"git checkout -q -b org/demo-login {sha} && echo LOGIN > login.js && git add -A && "
                                "git -c user.name=t -c user.email=t@t commit -qm login && git rev-parse HEAD")]

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeModel)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = {k: v for k, v in os.environ.items() if not re.match(r"(CLAUDE|ANTHROPIC)", k)}
    env.update(HOME=str(home), ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}", ANTHROPIC_API_KEY="sk-ant-fake",
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", npm_config_cache=str(pathlib.Path.home() / ".npm"),
               NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    run = subprocess.run(["claude", "-p", "/org demo", "--allowedTools", "Bash", "--output-format", "json"],
                         cwd=proj, env=env, capture_output=True, text=True, timeout=240)

    got = {}
    for who, _, body in LOG:
        if who and who != "main":
            got.setdefault(who, body)
    problems = []

    def expect(ok, text):
        print(("  ok   " if ok else "  FAIL ") + text)
        if not ok:
            problems.append(text)

    print(f"\nClaude Code {subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip()}, exit {run.returncode}")
    expect(set(got) == set(every), f"all {len(every)} agents start" + ("" if set(got) == set(every) else f", missing {set(every) - set(got)}"))
    for name, body in sorted(got.items()):
        fm, text = every[name]
        full = json.dumps(body)
        have = {t.get("name", "") for t in body.get("tools", [])}
        want = {t for t in listed(fm["tools"]) if not t.startswith("mcp__")}
        if "Bash" in want: want -= {"Grep", "Glob"}  # Claude Code drops these when an agent has a shell
        extra = {t for t in have - want if not t.startswith("mcp__playwright__") and t not in ("DeferredToolPlaceholder", "ToolSearch")}
        sees = any(t.startswith("mcp__playwright__") for t in have) or "mcp__playwright__browser" in full
        wrong = []
        if want - have: wrong.append(f"missing {want - have}")
        if extra: wrong.append(f"unexpected {extra}")
        if ("mcp__playwright__*" in fm["tools"]) != sees: wrong.append("browser " + ("missing" if not sees else "unexpected"))
        for skill in fm["skills"]:
            head = (ROOT / "skills" / skill / "SKILL.md").read_text().split("\n# ", 1)[1].split("\n", 1)[0]
            if head not in full: wrong.append(f"{skill} not loaded")
        if "## Lessons" not in full: wrong.append("role text missing")
        expect(not wrong, f"{name}: {'; '.join(wrong) if wrong else ', '.join(sorted(want)) + (', browser' if sees else '')}")

    print("\nGuard and separate copies")
    expect("org-guard: pushing" in result("lead-engineering", 0), "git push is blocked")
    expect("org-guard: a production deploy" in result("lead-engineering", 1), "a deploy hidden behind npx is blocked")
    expect("built" in result("lead-engineering", 2), "ordinary commands still run")
    expect("OLD" in result("lead-qa", 0), "a checker's copy starts on main, so the commit step matters")
    expect(sha in result("lead-qa", 1) and "NEW" in result("lead-qa", 1), "after the commit step it sees the new work")
    expect("BRIEF-IS-READABLE" in result("lead-qa", 2), "it can read the brief from the real project")
    expect("HACKED" in result("lead-qa", 3) and "HACKED-TOO" in result("user-tester", 0), "checkers can change files in their own copy")
    expect((proj / "src.js").read_text() == "NEW\n", "the real project is untouched")
    built = result("org-builder", 0)
    branch = subprocess.run(["git", "show", "org/demo-login:login.js"], cwd=proj, capture_output=True, text=True).stdout
    expect("LOGIN" in branch and not (proj / "login.js").exists(), "a builder's branch reaches the project, its files do not" + ("" if branch else f" ({built[:160]})"))

    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{'ALL GOOD' if not problems else str(len(problems)) + ' PROBLEM(S)'}")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
