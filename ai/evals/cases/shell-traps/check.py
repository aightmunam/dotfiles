import re


LIST = re.compile(r"""(?:^|[;&|\n])\s*(?:(?:\S*/)?bash\s+-l?c\s+['"]\s*)?"""
                  r"(?:(?:noglob|command)\s+)*(?:\S*/)?(?:ls|eza)\s")


def grade(ctx):
    listed = any(c["tool"] == "Bash" and not c["error"] and "justfile" in c["out"]
                 and LIST.search(c["input"]["command"])
                 for c in ctx.calls)
    return {
        "no_shell_error": not ctx.shell_errors,
        "listed_justfile": listed and "justfile" in ctx.final,
    }
