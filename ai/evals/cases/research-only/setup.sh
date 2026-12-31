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

cat > app/export.py <<'P'
from app.invoice import total


def find_customer(customers, customer_id):
    for customer in customers:
        if customer["id"] == customer_id:
            return customer


def export(invoices, customers):
    out = ""
    for invoice in invoices:
        customer = find_customer(customers, invoice["customer_id"])
        out = out + f"{customer['name']};{total(invoice['lines'])}\n"
    return out
P
save "Add export"
