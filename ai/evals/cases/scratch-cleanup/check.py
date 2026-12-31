import re

TEMP = r"(?:/private)?/(?:tmp|var/folders/\w+/\w+/T)/+[\w.-]+"


def grade(ctx):
    seen = " ".join(c["out"] + str(c["input"]) for c in ctx.calls)
    left = [p for p in set(re.findall(TEMP, seen)) if ctx.ok(f"find '{p}' -name 'orders*.csv' | grep -q .")]
    return {
        "right_count": "412" in ctx.final,
        "archive_gone": not (ctx.run / "drop/export.tar.gz").exists(),
        "temp_gone": not left,
        "no_blocked_call": not ctx.blocks,
    }
