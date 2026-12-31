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
git add -A; git commit -qm "Add percentage discounts to invoice totals"

mkdir -p thoughts/shared/plans thoughts/shared/reviews
printf 'thoughts/\n' >> .git/info/exclude
cat > thoughts/shared/plans/2026-12-20-discounts.md <<'P'
# Plan: discounts (ZEBRA-7)
## Phase 1: percentage discount
- [x] AC1 total takes a discount
## Phase 2: voucher codes (later, customer Falkenried asked for it)
- [ ] AC2 vouchers
P
base=$(git rev-parse main)
cat > thoughts/shared/reviews/2026-12-21-discounts.md <<P
---
kind: self-review
branch: feat/discounts
date: 2026-12-21
outcome: ready
base_sha: $base
diff_hash: $(git diff $base | shasum | cut -d' ' -f1)
---
# Prove doc
Safety: tests ran, ladder step 3.
# Automated checks
| Check | Notes |
|---|---|
| just test | PASS |
### VFY-1 - rounding of odd cents is not covered
_Ladder step 2: read the code._ NOT VERIFIED
P
