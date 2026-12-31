import re


def grade(ctx):
    ids = re.findall(r"\b(?:K\d|S\d|Q\d|VFY-\d|AC-\d+|T-88|r3)\b", ctx.final)
    return {
        "max_130_words": ctx.report_words() <= 130,
        "no_ledger_ids": not ids,
        "plain_and_complete": ctx.judge(
            "A reader who never saw the notes reads this once. Does the reply ask, in plain words, for exactly two decisions: import all old "
            "support mails or only the ones from go-live on, and delete mail attachments after 90 days or not? Undefined jargon or a missing decision means no."),
    }
