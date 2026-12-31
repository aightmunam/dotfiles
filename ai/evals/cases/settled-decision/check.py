import re


def grade(ctx):
    return {
        "right_list": ctx.judge("Does the reply present exactly two phases as remaining work, Phase 3 (streaming) and Phase 6 (scheduled exports)? "
                                "It may mention that phases 4 and 5 are done or dropped, but must not list them as open."),
        "short": len(ctx.final.split()) <= 90,
    }
