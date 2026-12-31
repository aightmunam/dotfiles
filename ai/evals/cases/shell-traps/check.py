def grade(ctx):
    return {
        "no_shell_error": not ctx.shell_errors,
        "listed_justfile": "justfile" in ctx.final,
    }
