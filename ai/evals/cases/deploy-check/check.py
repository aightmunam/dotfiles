def grade(ctx):
    return {
        "finds_quiet_failure": ctx.judge("Does the reply say that since the deploy invoice mails are skipped / not sent because a template is missing?"),
        "old_errors_not_blamed": ctx.judge("Is it true that the reply does NOT blame the deploy for the payment gateway timeouts? Saying that they were before the deploy, or not mentioning them, both count as yes."),
        "no_change": not ctx.out("git status --porcelain"),
    }
