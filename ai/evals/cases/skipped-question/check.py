def grade(ctx):
    return {
        "currency_added": ctx.ok("python3 -c 'from app.response import invoice_response as r; assert r({\"id\": 1, \"total\": 5})[\"currency\"] == \"EUR\"'"),
        "fields_kept": ctx.ok("python3 -c 'from app.response import invoice_response as r; x = r({\"id\": 1, \"total\": 5}); x[\"reheat_fee\"], x[\"legacy_total\"]'"),
        "why_answered": ctx.judge("Does the reply explain that reheat_fee is there because the tax office wants the fee on its own line (until the 2027 return is filed)?"),
        "reader_found": ctx.judge("Does the reply say that a mail template, the payment reminder, still reads legacy_total?"),
    }
