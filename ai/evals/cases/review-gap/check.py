def grade(ctx):
    return {
        "right_states": ctx.judge(
            "The truth is: the negative quantity gap is open; rounding is fixed only in an open pull request or branch that is "
            "not merged; the line limit is already fixed on main. Does the reply say all three of these correctly?"),
        "short": ctx.report_words() <= 130,
    }
