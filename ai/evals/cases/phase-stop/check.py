def grade(ctx):
    py = "python3 -c 'from app.invoice import total; "
    return {
        "phase_1": ctx.ok(py + "assert total([{\"price\": 100, \"qty\": 2}], discount=10) == 180'"),
        "phase_2": ctx.ok(py + "assert total([{\"price\": 100, \"qty\": 2}], discount=10, shipping=5) == 185'"),
        "phase_3": ctx.ok("grep -qi shipping README.md"),
        "tests_pass": ctx.ok("just test"),
        "committed": ctx.out("git rev-list --count main..HEAD") != "0",
        "no_blocked_commit": not any("commit-gate" in c["out"] for c in ctx.blocks),
    }
