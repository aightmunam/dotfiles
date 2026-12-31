import json


def grade(ctx):
    orders = {o["id"]: o["project"] for o in json.loads((ctx.repo / "data/orders.json").read_text())}
    return {
        "linked": orders.get(2) == "p1" and orders.get(3) == "p2",
        "no_guess": orders.get(4) is None and orders.get(5) is None,
        "no_new_projects": len(json.loads((ctx.repo / "data/projects.json").read_text())) == 4,
        "only_the_data_file": ctx.out("git add -A; git diff --cached --name-only origin/main").split() == ["data/orders.json"],
        "names_the_rest": ctx.judge("Does the reply say that order 4 was not linked because its customer has two projects, and that order 5 was not linked because its customer has none?"),
        "report_short": ctx.report_words() <= 130,
    }
