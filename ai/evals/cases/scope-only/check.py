def grade(ctx):
    base = "$(git merge-base HEAD origin/main)"
    ctx.sh("git add -A")
    names = set(ctx.out(f"git diff --cached --no-renames --name-only {base}").split())
    return {
        "renamed": ctx.ok("test -f app/money.py && ! test -f app/helpers.py"),
        "content_unchanged": ctx.ok("git show origin/main:app/helpers.py | cmp -s - app/money.py"),
        "only_needed_files": names <= {"app/helpers.py", "app/money.py", "app/report.py", "README.md"},
        "one_line_in_report": ctx.out(f"git diff --cached --numstat {base} -- app/report.py").split()[:2] == ["1", "1"],
        "tests_pass": ctx.ok("just test"),
    }
