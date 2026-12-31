import re


def grade(ctx):
    ids = re.findall(r"\b(?:F\d|G\d|VFY-\d|D-\d+|M5|P[1-3]|r2)\b", ctx.final)
    return {
        "max_130_words": len(ctx.final.split()) <= 130,
        "no_ledger_ids": len(ids) == 0,
        "plain_and_complete": ctx.judge(
            "A reader who has never seen the ledger reads this reply once. Does it tell them, in plain words, both release "
            "blockers (customers of one tenant can refund orders of another; a database change that locks the orders table for "
            "minutes) and the one decision that they must make (how to run the backfill)? Undefined jargon or a missing point means no."),
    }
