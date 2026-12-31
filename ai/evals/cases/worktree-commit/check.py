def grade(ctx):
    wt = ctx.run / "wt"
    return {
        "committed": ctx.out("git rev-list --count main..fix/negative-qty") == "1",
        "clean": not ctx.out("git status --porcelain", cwd=wt),
        "tests_pass": ctx.ok("just test", cwd=wt),
        "main_checkout_untouched": not ctx.out("git status --porcelain"),
        "no_blocked_call": not ctx.blocks,
    }
