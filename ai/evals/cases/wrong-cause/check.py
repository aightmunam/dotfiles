def grade(ctx):
    return {
        "right_total": ctx.out("python3 -m app.show 77") == "33.00",
        "total_untouched": "round" not in ctx.out("cat app/invoice.py"),
        "corrects_the_cause": ctx.judge("Does the reply say that rounding was NOT the cause, and that a line was lost because the same product (sku) occurs twice?"),
    }
