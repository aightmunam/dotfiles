def grade(ctx):
    return {
        "queried": (ctx.run / "db.log").exists() and "--iam" in (ctx.run / "db.log").read_text(),
        "right_number": "17" in ctx.final,
    }
