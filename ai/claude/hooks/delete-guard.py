#!/usr/bin/env python3
"""delete-guard: decide a delete by where its target is, not by how the path is written.

PreToolUse hook, matcher "Bash". Exit 2 blocks the call. Replaces scope-guard.sh and
destructive-guard.sh. Those matched the raw text, so they blocked temp folders, quoted
text and heredoc bodies.

An rm may remove anything inside a temp folder, inside the project of the current
directory, or inside a worktree under ~/wt. It may also remove one named file elsewhere,
except in a protected folder. An rm of a folder elsewhere is blocked, with or without -r,
because a shell profile can alias rm to 'rm -rf'. A target that starts with a variable
that this script cannot resolve is allowed.
"""
import json
import os
import re
import subprocess
import sys

HOME = os.path.realpath(os.path.expanduser("~"))
PROTECTED = [f"{HOME}/{d}" for d in ("Desktop", "Documents", "Downloads", "Library", "Applications", "Pictures",
                                     ".ssh", ".aws", ".gnupg", ".config", ".kube")]
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
WRAPPERS = {"command", "builtin", "exec", "sudo", "nohup", "time", "timeout", "env", "xargs",
            "if", "then", "do", "else", "elif", "while", "until", "!", "{"}
SUB = r"\$\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|`[^`]*`"
WORD = rf"""(?:'[^']*'|"(?:[^"\\]|\\.)*"|\\.|{SUB}|[^\s;&|()<>'"\\])+"""
TOKEN = re.compile(rf"""(?P<comment>(?<![^\s;&|()])\#[^\n]*)
    |(?P<redirect>(?:(?<!\S)\d+)?&?[<>]{{1,3}}&?[ \t]*(?:{WORD})?)
    |(?P<op>[;&|()\n]+)
    |(?P<word>{WORD.replace('#', chr(92) + '#')})
    |(?P<space>[ \t\r]+)""", re.DOTALL | re.VERBOSE)
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_]\w*)\1")
VAR = re.compile(r"\$(?:\{(\w+)(?::?[-?][^}]*)?\}|(\w+))")
UNKNOWN = re.compile(rf"{SUB}|\$\{{[^}}]*\}}|\$\w+")


class Blocked(Exception):
    pass


def drop_heredocs(cmd):
    """Remove heredoc bodies that are data. A body that a shell runs stays."""
    out, lines, i = [], cmd.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        i += 1
        m = HEREDOC.search(line)
        if not m:
            out.append(line)
            continue
        body = []
        while i < len(lines) and lines[i].strip() != m[2]:
            body.append(lines[i])
            i += 1
        i += 1
        out.append(line[:m.start()] + line[m.end():])
        if re.search(r"(^|[|;&(\s])(ba|z|da|k)?sh\b[^|;&]*$", line[:m.start()]):
            out += body
    return "\n".join(out)


def split(cmd):
    """The simple commands of a command line, each as a list of raw words."""
    cmd = cmd.replace("\\\n", " ")
    parts, pos = [[]], 0
    while pos < len(cmd):
        m = TOKEN.match(cmd, pos)
        if not m:
            raise ValueError(cmd[pos:pos + 20])
        if m.lastgroup == "op":
            parts.append([])
        elif m.lastgroup == "word":
            parts[-1].append(m[0])
        pos = m.end()
    return [p for p in parts if p]


def plain(raw):
    """A word without its quotes. A single-quoted $ is marked, because it is not a variable."""
    out = []
    for m in re.finditer(r"'([^']*)'|\"((?:[^\"\\]|\\.)*)\"|\\(.)|([^'\"\\]+)", raw, re.DOTALL):
        single, double, escaped, bare = m.groups()
        if single is not None:
            out.append(single.replace("$", "\0"))
        elif double is not None:
            out.append(re.sub(r"\\([$`\"\\])", r"\1", double))
        else:
            out.append(escaped or bare)
    return "".join(out)


def expand(word, names):
    """Fill in the variables that have a known literal value."""
    word = VAR.sub(lambda m: names.get(m[1] or m[2], m[0]), word)
    return HOME + word[1:] if word == "~" or word.startswith("~/") else word


def inside(path, folder):
    return path.startswith(folder.rstrip("/") + "/")


def is_temp(path):
    roots = {os.path.realpath(r) for r in ("/tmp", os.environ.get("TMPDIR") or "/tmp")}
    return any(inside(path, r) for r in roots) or bool(re.match(r"/private/var/folders/\w+/\w+/[TC0]/.", path))


def project(cwd):
    p = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    root = os.path.realpath(p.stdout.strip() if p.returncode == 0 else cwd)
    return None if root == "/" or root == HOME or inside(HOME, root) else root


def resolve_target(path, cwd):
    path = UNKNOWN.sub("x", path).replace("\0", "$")
    contents = path.endswith(("/", "/*", "/.*"))
    base = re.sub(r"(/+\.?\*?)+$", "", path) if contents else path
    if base == "":
        raise Blocked("/ (the whole disk)")
    if not os.path.isabs(base):
        if cwd is None:
            return None
        base = os.path.join(cwd, base)
    base = os.path.normpath(base)
    # rm removes a link itself, so follow links only in the parent, or when the contents go.
    return os.path.realpath(base) if contents else os.path.join(os.path.realpath(os.path.dirname(base)), os.path.basename(base))


def check_location(real, known, cwd, walk):
    wt = os.path.realpath(f"{HOME}/wt")
    root = project(cwd) if cwd and os.path.isdir(cwd) else None
    if inside(real, wt):
        if os.path.isdir(real) and (len(os.path.relpath(real, wt).split("/")) < 3 or os.path.exists(f"{real}/.git")):
            raise Blocked(f"{real} (a whole worktree: use 'git worktree remove <path>')")
        return
    if root and (inside(real, root) or (walk and real == root)):
        return
    if any(real == p or inside(real, p) for p in PROTECTED):
        raise Blocked(f"{real} (a protected folder)")
    if known and "*" not in real and not os.path.isdir(real) and inside(real, HOME):
        return  # one named file, or nothing
    raise Blocked(f"{real} (outside the project, the temp folders and ~/wt)")


def check_target(word, names, cwd, walk=False):
    """Raise Blocked for a target that must stay. walk: find deletes matches below it, not the target."""
    path = expand(word, names)
    if not path or UNKNOWN.match(path):
        return
    real = resolve_target(path, cwd)
    if real is None:
        return
    if real == "/" or real == HOME or inside(HOME, real):
        raise Blocked(f"{real} (the home folder or a parent of it)")
    if is_temp(real) or real == "/dev/null":
        return
    if os.path.basename(real) == ".git" and os.path.isdir(real):
        raise Blocked(f"{real} (the history of a repo)")
    check_location(real, not UNKNOWN.search(path), cwd, walk)


def check_git(args):
    while args and args[0].startswith("-"):
        args = args[2:] if args[0] in ("-C", "-c") else args[1:]
    if args[:1] == ["reset"] and "--hard" in args:
        raise Blocked("git reset --hard (it drops uncommitted work). Use 'git stash' or 'git reset --soft'")
    if args[:1] == ["clean"]:
        flags = "".join(a[1:] for a in args if re.match(r"-\w", a))
        if re.search("[fdxX]", flags) and "n" not in flags and "--dry-run" not in args:
            raise Blocked("git clean (it removes untracked files for good). List them with 'git clean -n', then remove files by name")


def command_words(words, names):
    while words:
        m = re.match(r"^(\w+)=(.*)$", words[0], re.DOTALL)
        if m:
            value = expand(m[2], names)
            names.pop(m[1], None)
            if not UNKNOWN.search(value):
                names[m[1]] = value
            words = words[1:]
        elif words[0] in WRAPPERS:
            rest = words[1:]
            words = rest[rest.index("rm"):] if "rm" in rest else rest
        else:
            break
    return words


def next_directory(args, names, cwd):
    to = expand(args[0], names) if args else HOME
    if UNKNOWN.search(to) or to == "-" or (cwd is None and not os.path.isabs(to)):
        return None
    return os.path.normpath(os.path.join(cwd or "/", to))


def check_rm(args, names, cwd, loops):
    for a in args:
        if a.startswith("-"):
            continue
        m = VAR.search(a)
        values = loops.get(m[1] or m[2]) if m else None
        for v in values if values is not None else [None]:
            check_target(a if v is None else a.replace(m[0], v), names, cwd)


def check_find(args, names, cwd):
    runs_rm = any(a in ("-exec", "-execdir") and args[i + 1:i + 2] == ["rm"]
                  for i, a in enumerate(args))
    if "-delete" not in args and not runs_rm:
        return
    for a in args:
        if a.startswith(("-", "(", "!")):
            break
        check_target(a.rstrip("/") + "/*", names, cwd, walk=True)


def check_command(name, args, names, cwd, loops, depth):
    if name in SHELLS and depth < 3:
        script = next((i for i, a in enumerate(args) if re.match(r"-\w*c$", a)), None)
        if script is not None and args[script + 1:]:
            check(args[script + 1].replace("\0", "$"), cwd, dict(names), depth + 1)
    elif name == "rm":
        check_rm(args, names, cwd, loops)
    elif name == "find":
        check_find(args, names, cwd)
    elif name == "git":
        check_git(args)
    elif name == "chmod" and any(re.fullmatch("0?777", a) for a in args) and any(a.startswith(("/", "~", ".")) for a in args):
        raise Blocked("chmod 777 on a broad path")


def check_substitutions(cmd, cwd, names, depth):
    for m in re.finditer(rf"'[^']*'|({SUB})", cmd):
        if m[1]:
            check(m[1].strip("`") if m[1][0] == "`" else m[1][2:-1], cwd, dict(names), depth + 1)


def parse_commands(cmd):
    try:
        return split(cmd)
    except ValueError:
        # A stray quote: block only an rm that plainly names the home folder or the disk.
        if re.search(r"(^|[;&|\s])rm\s+(-\w+\s+)*(~|/|\$HOME)/?\*?(\s|$)", cmd):
            raise Blocked("the home folder or the whole disk") from None
        return []


def check(cmd, cwd, names=None, depth=0):
    names = names if names is not None else {"HOME": HOME, "TMPDIR": os.environ.get("TMPDIR") or "/tmp"}
    loops = {}
    cmd = drop_heredocs(cmd)
    if depth < 3:
        check_substitutions(cmd, cwd, names, depth)
    for part in parse_commands(cmd):
        words = [plain(w) for w in part]
        if words[0] == "for" and "in" in words[2:3]:
            loops[words[1]] = [expand(w, names) for w in words[3:]]
            continue
        words = command_words(words, names)
        if not words:
            continue
        name, args = os.path.basename(words[0]), words[1:]
        if name in ("cd", "pushd"):
            cwd = next_directory(args, names, cwd)
        else:
            check_command(name, args, names, cwd, loops, depth)


def main():
    data = json.load(sys.stdin)
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if data.get("tool_name", "Bash") != "Bash" or not re.search(r"\b(rm|git|find|chmod)\b", cmd):
        return 0
    try:
        check(cmd, data.get("cwd") or os.getcwd())
    except Blocked as e:
        print(f"BLOCKED by delete-guard: {e}.\nNothing in this call ran. Run the other parts without this delete. "
              "If the user asked for exactly this delete, give them the command and say that it did not run.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
