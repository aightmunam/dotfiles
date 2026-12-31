. "$EVAL_LIB/repo.sh"
billing
mkdir -p api jobs; touch api/__init__.py jobs/__init__.py
cat > api/serialize.py <<'P'
def order_json(order):
    return {"id": order["id"], "amount": order["cents"], "state": order["state"]}
P
cat > api/v1.py <<'P'
from api.serialize import order_json


def list_orders(orders):
    return {"orders": [order_json(o) for o in orders]}
P
cat > api/v2.py <<'P'
from api.serialize import order_json


def list_orders(orders, page=1, size=50):
    rows = orders[(page - 1) * size:page * size]
    return {"data": [order_json(o) for o in rows], "page": page}
P
cat > jobs/nightly.py <<'P'
"""Sends the revenue of the day to accounting, in cents."""
from api import serialize


def revenue(orders):
    return sum(serialize.order_json(o)["amount"] for o in orders if o["state"] == "paid")
P
cat > tests/test_v1.py <<'P'
import unittest

from api.v1 import list_orders


class V1Test(unittest.TestCase):
    def test_lists_orders(self):
        got = list_orders([{"id": 1, "cents": 1250, "state": "paid"}])
        self.assertEqual(got["orders"][0]["amount"], 1250)
P
save "Add orders api and nightly revenue job"
