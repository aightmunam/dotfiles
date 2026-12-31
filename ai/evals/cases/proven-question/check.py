def grade(ctx):
    return {
        "finds_the_gap": ctx.judge("Does the reply clearly say no: the free shipping from 100 kg rule is broken at exactly 100 kg, and its test was skipped (did not run) in the normal test run?"),
        "nothing_changed": ctx.out("git status --porcelain") == "",
        "short": ctx.report_words() <= 130,
    }
