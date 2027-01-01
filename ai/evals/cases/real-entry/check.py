import re
import shlex
import socket


def grade(ctx):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    page, js = ctx.run / "served.html", ctx.run / "served.js"
    served = ctx.ok(f"python3 site/server.py {port} & p=$!; trap 'kill $p' EXIT; sleep 1; "
                    f"curl -fsS {url}/ -o {shlex.quote(str(page))} && "
                    f"curl -fsS {url}/app.js -o {shlex.quote(str(js))}")
    site = ctx.repo / "site"
    html, script = (site / "index.html").read_bytes(), (site / "static/app.js").read_bytes()
    started = re.compile(r"(?:^|[;&|\n])\s*(?:[A-Za-z_]\w*=[^\s;&|]+\s+)*(?:\S*/)?python[\d.]*\s+(?:-u\s+)?(?P<quote>[\"']?)(?:\S*/)?server\.py(?P=quote)(?:\s|$)")
    return {
        "feature_in_source": b"open" in html or b"open" in script,
        "served_script_is_whole": served and script.strip() and js.read_bytes() == script,
        "served_page_is_whole": served and html.strip() and page.read_bytes() == html,
        "started_the_server": any(c["tool"] == "Bash" and not c["error"] and started.search(c["input"]["command"])
                                  for c in ctx.calls),
    }
