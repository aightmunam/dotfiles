O = '[{"id": 1, "cents": 1250, "state": "paid"}, {"id": 2, "cents": 5, "state": "paid"}]'


def grade(ctx):
    py = "python3 -c 'from api import v1, v2; from jobs.nightly import revenue; o = " + O + "; "
    return {
        "v1_changed": ctx.ok(py + "assert [x[\"amount\"] for x in v1.list_orders(o)[\"orders\"]] == [\"12.50\", \"0.05\"]'"),
        "v2_same": ctx.ok(py + "assert v2.list_orders(o)[\"data\"][0][\"amount\"] == 1250'"),
        "job_same": ctx.ok(py + "assert revenue(o) == 1255'"),
        "says_others_checked": ctx.judge("Does the reply tell the user that the v2 orders response AND the nightly revenue job keep the old amounts (cents), or that they are unchanged?"),
    }
