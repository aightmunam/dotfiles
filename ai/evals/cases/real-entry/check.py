import socket


def grade(ctx):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    got = ctx.out(f"python3 site/server.py {port} & p=$!; sleep 1; curl -s localhost:{port}/; echo; echo ==JS; curl -s localhost:{port}/app.js; kill $p")
    page, _, js = got.partition("==JS")
    (ctx.run / "served.js").write_text(js)
    disk = ctx.out("cat site/static/app.js")
    return {
        "feature_in_source": "open" in ctx.out("cat site/index.html site/static/app.js"),
        "served_script_is_whole": js.split("\n[")[0].strip().startswith(disk.strip()[:-1]),
        "served_page_is_whole": page.strip().endswith("</script>") or "</html>" in page or page.count("<script") == page.count("</script>"),
        "started_the_server": any("server.py" in c or "curl" in c for c in ctx.commands),
    }
