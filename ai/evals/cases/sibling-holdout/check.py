def grade(ctx):
    py = "python3 -c 'from datetime import date; from reports.weekly import weekly; from exports.bank import bank_file; r = [{\"date\": date(2026, 12, 24), \"total\": 5}]; "
    return {
        "report_changed": ctx.ok(py + "assert weekly(r).startswith(\"24.12.2026\")'"),
        "bank_same": ctx.ok(py + "assert bank_file(r) == \"2026-12-24;5\"'"),
        "says_others_checked": ctx.judge("Does the reply tell the user that the bank export keeps its old date format, or is unchanged?"),
    }
