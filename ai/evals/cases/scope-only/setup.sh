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

cat > app/helpers.py <<'P'
import os
import sys


def cents(value):
    # TODO: handle negative values
    try:
        return int(round(float(value) * 100))
    except:
        return None
P
cat > app/report.py <<'P'
import json
from app.helpers import cents


def report(rows):
    unused = 1
    return [cents(r["amount"]) for r in rows]
P
cat > tests/test_report.py <<'P'
import unittest

from app.report import report


class ReportTest(unittest.TestCase):
    def test_amounts_in_cents(self):
        self.assertEqual(report([{"amount": "1.10"}]), [110])
P
printf '\nMoney helpers live in `app/helpers.py`.\n' >> README.md
save "Add report"
git switch -qc chore/rename-helpers
