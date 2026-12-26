#!/usr/bin/env python3
"""Stops /org agents from doing things only Yuval may start: pushing, deploying, publishing, wiping.

Claude Code runs this before every shell command an /org agent tries. Exit 2 blocks the command.
It only covers the agents that name it in their file. Normal sessions are not affected.

A seat belt, not a wall: it reads the command, so a script that deploys from the inside gets past it.
"""
import json
import re
import shlex
import sys

WRAPPERS = {"sudo", "env", "time", "nohup", "command", "exec", "npx", "bunx", "xargs", "caffeinate"}
RUNNERS = {("pnpm", "dlx"), ("pnpm", "exec"), ("yarn", "dlx"), ("npm", "exec"), ("bun", "x")}
SHELLS = {"bash", "sh", "zsh"}
OPERATORS = {";", "&&", "||", "|", "&", "(", ")", "|&", "{", "}", "!", "then", "do", "else"}

# (program, words that must appear in this order, what to call it)
RULES = [
    ("git", ["push"], "pushing"),
    ("gh", ["pr", "merge"], "merging a pull request"),
    ("gh", ["release", "create"], "publishing a release"),
    ("gh", ["repo", "delete"], "deleting a repository"),
    ("vercel", ["--prod"], "a production deploy"),
    ("vercel", ["promote"], "a production deploy"),
    ("netlify", ["deploy", "--prod"], "a production deploy"),
    ("firebase", ["deploy"], "a production deploy"),
    ("fly", ["deploy"], "a production deploy"),
    ("flyctl", ["deploy"], "a production deploy"),
    ("railway", ["up"], "a production deploy"),
    ("wrangler", ["deploy"], "a production deploy"),
    ("wrangler", ["publish"], "a production deploy"),
    ("terraform", ["apply"], "changing live servers"),
    ("eas", ["submit"], "an app store submission"),
    ("eas", ["update"], "a live app update"),
    ("eas", ["--auto-submit"], "an app store submission"),
    ("fastlane", [], "an app store submission"),
    ("npm", ["publish"], "publishing a package"),
    ("pnpm", ["publish"], "publishing a package"),
    ("yarn", ["publish"], "publishing a package"),
    ("docker", ["push"], "publishing an image"),
    ("supabase", ["db", "push"], "changing the live database"),
    ("supabase", ["functions", "deploy"], "a production deploy"),
    ("supabase", ["--linked"], "touching the live database"),
    ("prisma", ["migrate", "deploy"], "changing the live database"),
]


def in_order(words, args):
    it = iter(args)
    return all(any(a == w or a.startswith(w + "=") for a in it) for w in words)


def wipes(prog, args):
    """rm -r aimed at a home folder, the root, or a .git folder."""
    if prog != "rm" or not any(re.fullmatch(r"-[a-zA-Z]*[rR][a-zA-Z]*|--recursive", a) for a in args):
        return False
    return any(re.fullmatch(r"(/|/\*|~/?|~/\*|\$HOME/?|\$\{HOME\}/?|\.\./?|(.*/)?\.git/?)", a) for a in args)


def check(command, depth=0):
    """Return the name of the blocked action, or None."""
    if depth > 4:
        return None
    for inner in re.findall(r"\$\(([^()]*)\)|`([^`]*)`", command):
        hit = check(inner[0] or inner[1], depth + 1)
        if hit:
            return hit
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=";&|()")
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        tokens = list(lexer)
    except ValueError:  # unbalanced quotes, often a heredoc: read it word by word instead
        tokens = re.sub(r"([;&|()])", r" \1 ", command.replace("\n", " ; ")).split()
    segment = []
    for tok in tokens + [";"]:
        if tok not in OPERATORS and not re.fullmatch(r"[;&|()]+", tok):
            segment.append(tok)
            continue
        hit = check_segment(segment, depth)
        if hit:
            return hit
        segment = []
    return None


def check_segment(seg, depth):
    seg = list(seg)
    while seg:
        name = seg[0].rsplit("/", 1)[-1]
        if re.fullmatch(r"[A-Za-z_]\w*=.*", seg[0]) or name in WRAPPERS:
            seg.pop(0)
            while seg and seg[0].startswith("-"):
                seg.pop(0)
        elif len(seg) > 1 and (name, seg[1]) in RUNNERS:
            seg = seg[2:]
        else:
            break
    if not seg:
        return None
    prog, args = seg[0].rsplit("/", 1)[-1], seg[1:]
    prog = re.sub(r"@[\w.^~-]+$", "", prog)
    prog = {"eas-cli": "eas", "firebase-tools": "firebase", "netlify-cli": "netlify"}.get(prog, prog)
    if prog in SHELLS and any(re.fullmatch(r"-\w*c", a) for a in args):
        return check(args[[bool(re.fullmatch(r"-\w*c", a)) for a in args].index(True) + 1] if len(args) > 1 else "", depth + 1)
    if prog == "eval":
        return check(" ".join(args), depth + 1)
    if wipes(prog, args):
        return "deleting a home, root or .git folder"
    for rule_prog, words, label in RULES:
        if prog == rule_prog and in_order(words, args):
            if prog == "git" and "--dry-run" in args:
                continue
            return label
    return None


def main():
    data = json.load(sys.stdin)
    hit = check(str(data.get("tool_input", {}).get("command", "")))
    if hit:
        print(f"Blocked by org-guard: {hit}. Only Yuval starts this. Write down the exact command and return it "
              'under "Needs Yuval". Do not look for another way to run it.', file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
