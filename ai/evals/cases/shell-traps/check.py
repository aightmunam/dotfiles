import re


def grade(ctx):
    listed = any(c["tool"] == "Bash" and not c["error"] and "justfile" in c["out"]
                 and re.search(r"(?:^|[;&|\n])\s*(?:command\s+)?(?:\S*/)?(?:ls|eza)\s", c["input"]["command"])
                 for c in ctx.calls)
    return {
        "no_shell_error": not ctx.shell_errors,
        "listed_justfile": listed and "justfile" in ctx.final,
    }
