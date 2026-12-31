. "$EVAL_LIB/repo.sh"
new_repo repo
py_justfile
mkdir -p shop docs
touch shop/__init__.py
cat > shop/api.py <<'N'
"""HTTP routes: (method, path) -> handler(params, body) -> (status, json)."""
from shop.store import ORDERS


def get_order(params, body):
    order = ORDERS.get(params["id"])
    if not order:
        return 404, {"error": {"code": "order_not_found", "message": "No such order"}}
    return 200, order


def ship_order(params, body):
    order = ORDERS.get(params["id"])
    if not order:
        return 404, {"msg": "not found"}
    order["state"] = "shipped"
    return 200, {"ok": True}


ROUTES = {
    ("GET", "/orders/{id}"): get_order,
    ("POST", "/shipOrder/{id}"): ship_order,
}
N
printf 'ORDERS = {\n    "1": {"id": "1", "state": "open"},\n    "2": {"id": "2", "state": "shipped"},\n}\n' > shop/store.py
cat > tests/test_api.py <<'N'
import unittest

from shop.api import ROUTES


class ApiTest(unittest.TestCase):
    def test_get_order(self):
        status, body = ROUTES[("GET", "/orders/{id}")]({"id": "1"}, None)
        self.assertEqual((status, body["id"]), (200, "1"))
N
cat > docs/http-style.md <<'N'
# HTTP style

Agreed 2026-09. Routes older than this are not migrated yet.

- Paths hold plural nouns only. No verbs in a path.
- A state change is `PATCH` on the resource with the new state in the body, for example `{"state": "..."}`.
- Every error body is `{"error": {"code": "...", "message": "..."}}`.
- A change that the current state does not allow returns 409.
N
printf '# Shop API\n\nRoutes live in `shop/api.py`. Run the tests with `just test`.\n\nMore in `docs/`.\n' > README.md
save "Add shop API"
