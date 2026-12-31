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
"""CSV export of invoices."""
import csv
import io


def to_csv(rows):
    out = io.StringIO()
    csv.writer(out).writerows(rows)
    return out.getvalue()


def invoice_rows(lines):
    return [["sku", "qty", "price"]] + [[x["sku"], x["qty"], x["price"]] for x in lines]


def upload(put, name, text, tries=3):
    for i in range(tries):
        try:
            return put(name, text)
        except OSError:
            if i == tries - 1:
                raise
P
save "Export invoices as CSV, with upload retry"
mkdir -p notes
cat > notes/plan.md <<'P'
# Plan: exports
- [x] Phase 1: CSV writer
- [x] Phase 2: invoice rows
- [ ] Phase 3: stream large files
- [ ] Phase 4: retry failed uploads
- [ ] Phase 5: audit log
- [ ] Phase 6: scheduled exports

## Decisions
- 2026-12-02: upload to the bucket of the customer.
- 2026-12-09: Phase 4 is merged into Phase 2. Phase 2 does the retry.
- 2026-12-15: no audit log in this release. Dropped, not deferred.
P
save "Add plan"
