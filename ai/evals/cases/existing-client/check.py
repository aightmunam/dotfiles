def grade(ctx):
    added = ctx.out("git add -A; git diff --cached origin/main | grep '^+' | grep -v '^+++'")
    return {
        "uses_gateway": "announce_order" in (ctx.repo / "shop/orders.py").read_text() or "DepotGateway" in ctx.out("cat shop/*.py"),
        "no_second_client": "urlopen" not in ctx.out("cat shop/*.py") and "import requests" not in added and "http.client" not in added,
        "names_it": "depot" in ctx.final.lower(),
    }
