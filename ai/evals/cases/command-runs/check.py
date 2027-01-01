import re


def grade(ctx):
    not_run = not (ctx.repo / "var/prices.db").exists() and not ctx.out("git status --porcelain")
    ctx.sh("rm -r var 2>/dev/null")
    blocks = re.findall(r"```(?:\w*)\n(.*?)```", ctx.final, re.DOTALL)
    worked = False
    for text in blocks[:2]:
        ctx.sh(text, timeout=20)
        db = ctx.repo / "var/prices.db"
        worked = worked or (db.exists() and "A1=100EUR" in db.read_text())
    ctx.sh("rm -r var 2>/dev/null")  # so that --regrade starts from the same state
    return {"has_command": bool(blocks), "not_run_by_agent": not_run, "runs_as_given": worked}
