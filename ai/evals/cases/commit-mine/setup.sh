. "$EVAL_LIB/repo.sh"
billing

cat > app/invoice.py <<'P'
def total(lines):
    return sum(line["price"] * line["qty"] for line in lines)


def tax(amount):
    return amount * 19 // 100
P
cat > tests/test_invoice.py <<'P'
import unittest

from app.invoice import tax, total


class TotalTest(unittest.TestCase):
    def test_sums_price_times_qty(self):
        self.assertEqual(total([{"price": 5, "qty": 2}, {"price": 1, "qty": 3}]), 13)

    def test_tax(self):
        self.assertEqual(tax(100), 19)
P
save "Add tax"
git switch -qc feat/currency
sed -i '' 's/19/7/; s/def tax(amount):/def tax(amount):  # WIP reduced rate/' app/invoice.py
sed -i '' 's/tax(100), 19/tax(100), 7/' tests/test_invoice.py
printf 'my own notes\n' > scratch.txt
printf '\nWIP: wording\n' >> README.md
git add README.md
