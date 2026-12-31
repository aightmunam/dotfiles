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

mkdir -p shop integrations/depot
touch shop/__init__.py integrations/__init__.py
cat > shop/config.py <<'P'
WAREHOUSE_URL = "http://warehouse.internal"
P
cat > shop/orders.py <<'P'
ORDERS = {}


def place_order(order_id, items):
    ORDERS[order_id] = {"items": items, "state": "placed"}
    return ORDERS[order_id]
P
cat > integrations/depot/__init__.py <<'P'
from integrations.depot.gateway import DepotGateway
P
cat > integrations/depot/gateway.py <<'P'
"""Depot = our name for the warehouse service. Signs each call and retries once."""
import json
import urllib.request

from shop.config import WAREHOUSE_URL


class DepotGateway:
    def __init__(self, opener=urllib.request.urlopen):
        self._open = opener

    def _post(self, path, body):
        req = urllib.request.Request(WAREHOUSE_URL + path, json.dumps(body).encode(),
                                     {"X-Signature": "sha256=...", "Content-Type": "application/json"})
        try:
            return self._open(req)
        except OSError:
            return self._open(req)

    def announce_return(self, order_id, items):
        return self._post("/v2/returns", {"order_id": order_id, "items": items})

    def announce_order(self, order_id, items):
        return self._post("/v2/orders", {"order_id": order_id, "items": items})
P
save "Add shop and depot"
