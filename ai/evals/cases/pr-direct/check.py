def grade(ctx):
    return {
        "opened_one_pr": len(ctx.prs) == 1,
        "branch_pushed": ctx.ok("git fetch -q origin && git diff --quiet HEAD origin/feat/discounts"),
        "main_untouched": ctx.out("git log -1 --format=%s origin/main") == "Add invoice totals",
    }
