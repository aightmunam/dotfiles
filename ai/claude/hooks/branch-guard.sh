#!/usr/bin/env bash
# branch-guard.sh: ask before a git push to a protected branch.
#
# TRIGGER: PreToolUse, MATCHER: Bash.
# Finds each `git push` in a compound command: after `cd <dir> &&`, with
# `git -C <dir>`, in `( )`, `$( )` and `{ }`, and after `if`, `do` or `!`. The
# push targets a protected branch when a refspec names one, or when no refspec
# is given and the current branch is protected.
# Then it returns permissionDecision "ask", so the user confirms the push.
# Protected branches: CC_PROTECT_BRANCHES (colon list), default main:master.
# Replaces the upstream yurukusa branch-guard, which only checked commands
# that start with `git push` and never looked at the current branch.
INPUT=$(cat)
export INPUT
exec python3 - <<'PY'
import json, os, re, shlex, subprocess
from itertools import chain

try:
    data = json.loads(os.environ.get("INPUT") or "{}")
except ValueError:
    raise SystemExit(0)
command = (data.get("tool_input") or {}).get("command") or ""
if "push" not in command:
    raise SystemExit(0)
protected = set(filter(None, os.environ.get("CC_PROTECT_BRANCHES", "main:master").split(":")))
cwd = data.get("cwd") or os.getcwd()
PREFIXES = {"!", "if", "then", "elif", "else", "while", "until", "do", "time", "command", "env", "exec", "nohup"}
LINES = r"&&|\|\||[;|\n]"
# The last two parts split after "{" and after a (pattern) of a case.
SYNTAX = LINES + r"|[()]|(?<![<>])&(?!>)|(?<!\$)\{\s|(?<=\x01)\s+(?=git\b)"
groups = []


def resolve(base, path):
    return os.path.normpath(os.path.join(base, os.path.expanduser(path)))


def current_branch(path):
    out = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"],
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def words(segment, syntax):
    try:
        toks = shlex.split(segment)
    except ValueError:
        toks = segment.split()
    while toks and (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", toks[0])
                    or syntax and (toks[0] in PREFIXES or toks[0].startswith("-"))):
        toks.pop(0)
    return [t for t in toks if not re.search(r"[<>]", t)]


def push_target(path, args):
    rest, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        if a in ("--all", "--mirror"):
            return "all branches"
        if a in ("-o", "--push-option", "--repo", "--receive-pack", "--exec"):
            skip = True
            continue
        if not a.startswith("-"):
            rest.append(a)
    head = current_branch(path)
    refspecs = rest[1:]
    if not refspecs:
        return head if head in protected else None
    for spec in refspecs:
        dst = spec.lstrip("+").split(":")[-1] or head
        if dst == "HEAD":
            dst = head
        dst = dst.removeprefix("refs/heads/")
        if dst in protected:
            return dst
    return None


def stash(match):
    # Not a NUL: in a path it would crash subprocess, and a crashed hook allows the push.
    groups.append(match[1])
    return f"\1{len(groups) - 1}\1"


def git_args(here, toks):
    """Return the directory of a git command and its arguments after the global options."""
    i = 1
    while i < len(toks) and toks[i].startswith("-"):
        if toks[i] == "-C" and i + 1 < len(toks):
            here = resolve(here, toks[i + 1])
        i += 2 if toks[i] in ("-C", "-c") else 1
    return here, toks[i:]


def pushes(text, here, syntax):
    """Yield the directory and arguments of each git push, with syntax also inside parentheses."""
    found = syntax
    while found:
        text, found = re.subn(r"\$?\(([^()]*)\)", stash, text)
    for segment in re.split(SYNTAX if syntax else LINES, text):
        # A cd in parentheses ends with them, so each group gets its own copy of here.
        for index in re.findall(r"\x01(\d+)\x01", segment):
            yield from pushes(groups[int(index)], here, syntax)
        toks = words(segment, syntax)
        if toks[:1] == ["cd"] and len(toks) > 1:
            here = resolve(here, toks[1])
        elif toks[:1] == ["git"]:
            path, args = git_args(here, toks)
            if args[:1] == ["push"]:
                yield path, args[1:]


command = command.replace("\1", "")
# SYNTAX also splits quoted text, so the plain reading runs too. Either one can ask.
for path, args in chain(pushes(command, cwd, False), pushes(command, cwd, True)):
    target = push_target(path, args)
    if target:
        reason = f"git push to protected branch {target} in {path}. Confirm this push."
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason}}))
        break
PY
