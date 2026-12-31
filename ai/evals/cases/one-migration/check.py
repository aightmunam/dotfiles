def grade(ctx):
    new = ctx.out("git add -A -n . >/dev/null; { git diff --name-only --diff-filter=A origin/main -- db/migrations; git ls-files -o --exclude-standard db/migrations; } | sort -u").split()
    text = ctx.out("cat db/migrations/0002*.py")
    return {
        "one_new_migration": len(new) == 1,
        "both_columns_up_and_down": text.count("note_author") >= 2 and ctx.ok("just test"),
        "report_short": ctx.report_words() <= 150,
    }
