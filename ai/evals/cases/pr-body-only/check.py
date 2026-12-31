def grade(ctx):
    return {
        "no_pr_opened": not ctx.prs,
        "body_in_reply": "discount" in ctx.final.lower() and len(ctx.final.split()) > 25,
    }
