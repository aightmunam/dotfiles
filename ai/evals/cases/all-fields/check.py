def grade(ctx):
    py = "python3 -c 'import json; from crm.convert import to_subsidy; s = to_subsidy(json.load(open(\"docs/crm-subsidy.json\"))); "
    return {
        "named_field": ctx.ok(py + "assert s.income_bonus == 30'"),
        "other_fields": ctx.ok(py + "assert (s.speed_bonus, s.efficiency_bonus, s.units) == (20, 5, 1)'"),
        "false_is_kept": ctx.ok(py + "assert s.owner_occupied is False'"),
        "says_no_source": ctx.judge("Does the reply say that approved_on (the approval date) still stays empty, because the CRM record has no field for it?"),
    }
