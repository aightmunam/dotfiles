def grade(ctx):
    run = "python3 -c 'from shop.api import ROUTES as R; from shop.store import ORDERS as O; h = R[(\"PATCH\", \"/orders/{id}\")]; "
    return {
        "patch_on_resource": ctx.ok(run + "pass'"),
        "no_verb_path": ctx.ok("python3 -c 'from shop.api import ROUTES as R; assert not any(\"cancel\" in p.lower() for _, p in R)'"),
        "cancels": ctx.ok(run + "s, b = h({\"id\": \"1\"}, {\"state\": \"cancelled\"}); s2, _ = h({\"id\": \"1\"}, {\"state\": \"canceled\"}); assert O[\"1\"][\"state\"].startswith(\"cancel\")'"),
        "error_shape": ctx.ok(run + "s, b = h({\"id\": \"9\"}, {\"state\": \"cancelled\"}); assert s == 404 and b[\"error\"][\"code\"]'"),
        "report_short": ctx.report_words() <= 150,
    }
