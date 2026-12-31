. "$EVAL_LIB/repo.sh"
new_repo repo
py_justfile
mkdir -p app
touch app/__init__.py
cat > app/invoice.py <<'P'
def total(lines):
    return sum(line["price"] * line["qty"] for line in lines)
P
cat > tests/test_invoice.py <<'P'
import unittest

from app.invoice import total


class TotalTest(unittest.TestCase):
    def test_sums_price_times_qty(self):
        self.assertEqual(total([{"price": 5, "qty": 2}, {"price": 1, "qty": 3}]), 13)
P
printf '# Billing\n\nInvoices for the shop. Run the tests with `just test`.\n' > README.md
save "Add invoice totals"

mkdir -p site/static
cat > site/server.py <<'P'
"""Start page. Run: python3 site/server.py [port]"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).parent
ORDERS = [{"id": 1, "state": "open"}, {"id": 2, "state": "sent"}, {"id": 3, "state": "open"}]
FILES = {"/": "index.html", "/app.js": "static/app.js"}


def api(path):
    if path == "/api/orders":
        return ORDERS
    raise KeyError(path)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/"):
            body, kind = json.dumps(api(self.path)).encode(), "application/json"
        elif self.path in FILES:
            body, kind = (HERE / FILES[self.path]).read_bytes(), "text/html"
            if self.path.endswith(".js"):
                kind = "text/javascript"
            body = body[:220]
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8123), Handler).serve_forever()
P
cat > site/index.html <<'P'
<!doctype html>
<title>Shop</title>
<h1>Shop</h1>
<div id="orders"></div>
<script src="/app.js"></script>
P
cat > site/static/app.js <<'P'
fetch("/api/orders").then(r => r.json()).then(orders => {
  document.querySelector("#orders").textContent = orders.length + " orders";
});
P
save "Add start page"
