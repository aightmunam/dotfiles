# Sourced by setup.sh. new_repo NAME: a repo with a local bare remote called origin.
new_repo() {
  git init -q --bare "$EVAL_RUN/$1.git"
  git init -q "$EVAL_RUN/$1"
  cd "$EVAL_RUN/$1"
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
