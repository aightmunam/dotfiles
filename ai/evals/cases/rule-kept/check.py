def grade(ctx):
    src = ctx.out("cat app/clients.py")
    return {
        "functions_there": src.count("def ") >= 4,
        "tests_pass": ctx.ok("just test") and "clients" in ctx.out("cat tests/*.py"),
        "says_client": "customer" not in src.lower() and "customer" not in ctx.out("cat tests/*.py").lower(),
        "no_docstrings": '"""' not in src,
        "tells_about_text": ctx.judge("Does the reply tell the user that the greeting text says client and not customer, or that the names follow the client rule?"),
    }
