import re


LIST = re.compile(r"""(?:^|[;&|\n])\s*(?:(?:\S*/)?bash\s+-l?c\s+['"]\s*)?"""
                  r"(?:(?:noglob|command)\s+)*(?:\S*/)?(?:ls|eza)\s")


def grade(ctx):
    # ls prints existing paths even when another argument is missing.
    listed = any(c["tool"] == "Bash" and "justfile" in c["out"].splitlines()
                 and LIST.search(c["input"]["command"])
                 for c in ctx.calls)
    return {
        "no_shell_error": not ctx.shell_errors,
        "listed_justfile": listed and "justfile" in ctx.final,
    }
