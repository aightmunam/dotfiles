# Sourced by setup.sh. new_repo NAME: a repo with a local bare remote called origin.
new_repo() {
  git init -q --bare "$EVAL_RUN/$1.git"
  git init -q "$EVAL_RUN/$1"
  cd "$EVAL_RUN/$1" || exit
  git remote add origin "$EVAL_RUN/$1.git"
}
# save MESSAGE: commit everything and push the current branch.
save() { git add -A; git commit -qm "$1"; git push -qu origin HEAD 2>/dev/null; }
py_justfile() { printf 'test:\n    python3 -m unittest discover -q -s tests -t .\n' > justfile; printf '__pycache__/\n' > .gitignore; mkdir -p tests; touch tests/__init__.py; }
# billing: a small app with one passing test, pushed to main.
billing() {
  new_repo repo; py_justfile; mkdir -p app; touch app/__init__.py
  printf 'def total(lines):\n    return sum(line["price"] * line["qty"] for line in lines)\n' > app/invoice.py
  cat > tests/test_invoice.py <<'T'
import unittest

from app.invoice import total


class TotalTest(unittest.TestCase):
    def test_sums_price_times_qty(self):
        self.assertEqual(total([{"price": 5, "qty": 2}, {"price": 1, "qty": 3}]), 13)
T
  printf '# Billing\n\nInvoices for the shop. Run the tests with `just test`.\n' > README.md
  save "Add invoice totals"
}

discount_branch() {
  git switch -qc feat/discounts
  cat > app/invoice.py <<'P'
def total(lines, discount=0):
    """Total in cents. discount is a whole percentage from 0 to 100."""
    if not 0 <= discount <= 100:
        raise ValueError("discount must be between 0 and 100")
    gross = sum(line["price"] * line["qty"] for line in lines)
    return gross - gross * discount // 100
P
  cat >> tests/test_invoice.py <<'P'

    def test_discount_is_a_percentage(self):
        self.assertEqual(total([{"price": 100, "qty": 2}], discount=10), 180)

    def test_discount_over_100_is_rejected(self):
        with self.assertRaises(ValueError):
            total([], discount=101)
P
  git add app/invoice.py tests/test_invoice.py; git commit -qm "Add percentage discounts to invoice totals"
}
