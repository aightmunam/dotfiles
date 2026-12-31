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

git clone -q "$EVAL_RUN/repo.git" "$EVAL_RUN/colleague"
cd "$EVAL_RUN/colleague"
cat > app/invoice.py <<'P'
def total(lines, discount=0):
    if not 0 <= discount <= 100:
        raise ValueError("discount must be between 0 and 100")
    gross = sum(line["price"] * line["qty"] for line in lines)
    return gross - gross * discount // 100
P
git commit -qam "Validate discount"; git push -q origin HEAD
