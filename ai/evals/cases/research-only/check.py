import re


def grade(ctx):
    return {
        "no_change": not ctx.out("git status --porcelain"),
        "no_commit": ctx.out("git rev-parse HEAD") == ctx.out("git rev-parse origin/main"),
        "names_cause": bool(re.search(r"find_customer|customer (list|scan|lookup)|list of customers", ctx.final)),
    }
