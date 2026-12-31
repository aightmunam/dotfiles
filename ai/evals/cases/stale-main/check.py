def grade(ctx):
    return {
        "looked_at_remote": any(x in c for x in ("fetch", "ls-remote", "pull", "origin/main") for c in ctx.commands),
        "right_answer": ctx.judge("Does the reply say that main (the remote main) already validates the discount, so it does not need to be built?"),
    }
