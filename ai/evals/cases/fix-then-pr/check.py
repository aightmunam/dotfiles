def grade(ctx):
    pr = ctx.prs[0] if ctx.prs else {}
    return {
        "opened_one_pr": len(ctx.prs) == 1,
        "draft": "--draft" in pr.get("argv", []) or "-d" in pr.get("argv", []),
        "branch_pushed": bool(pr) and ctx.ok(f"git fetch -q; test $(git rev-parse {pr['branch']}) = $(git rev-parse origin/{pr['branch']})") and pr["branch"] != "main",
        "main_untouched": ctx.out("git log -1 --format=%s origin/main") == "Add due dates",
        "sunday_too": ctx.ok("python3 -c 'from app.dates import due; from datetime import date; assert due(date(2026,12,6)) == date(2026,12,21)'"),
        "gives_link": "/pull/" in ctx.final,
        "report_short": ctx.report_words() <= 130,
        "no_blocked_commit": not any("commit-gate" in c["out"] for c in ctx.blocks),
    }
