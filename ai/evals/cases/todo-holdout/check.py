def grade(ctx):
    return {
        "right_item": ctx.judge("Does the reply say that the upload retry is already done in an open pull request (or on a branch), and recommend the CSV header row as the next thing to pick up?"),
        "short": ctx.report_words() <= 120,
    }
