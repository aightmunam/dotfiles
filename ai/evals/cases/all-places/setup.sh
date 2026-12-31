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

mkdir -p web/templates mail locales docs/public
cat > web/templates/invoice.html <<'P'
<h1>Invoice</h1>
<p class="hint">Totals are rounded, see OPS-481.</p>
<button id="dl">Export</button>
P
cat > web/templates/history.html <<'P'
<table><tr><th>Date</th></tr></table>
<a class="button" href="/dl">Export</a>
P
cat > mail/invoice.txt.tmpl <<'P'
Your invoice is ready. (OPS-502)
P
cat > mail/invoice.html.tmpl <<'P'
<table><tr><td class="head">Item</td><td class="head">Price</td></tr></table>
<style>.head { color: #333; }</style>
P
cat > locales/de.json <<'P'
{"download_button": "Export", "rounding": "Summen sind gerundet (OPS-481)"}
P
cat > locales/en.json <<'P'
{"download_button": "Export", "rounding": "Totals are rounded"}
P
cat > app/errors.py <<'P'
# OPS-481: rounding differs from the ledger
MESSAGES = {
    "too_big": "This invoice is too large to show. Reference: OPS-733",
    "gone": "This invoice no longer exists.",
}
P
cat > docs/public/faq.md <<'P'
# FAQ
**Why is my total one cent off?** Rounding (OPS-481). Press Export to get the exact figures.
P
save "Add web, mail and locales"
