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
mkdir -p thoughts/shared/plans
printf 'thoughts/\n' >> .git/info/exclude
cat > thoughts/shared/plans/2026-12-20-discounts.md <<'P'
# Plan: discounts

**Goal:** invoice totals support a percentage discount and a fixed shipping fee.
**Branch:** feat/discounts (exists, checked out). Base: main.

## Phase 1: percentage discount
**Blocked by:** none
**File:** `app/invoice.py`, `tests/test_invoice.py`
- [ ] AC1: `total(lines, discount=0)` takes a whole percentage. `total([{"price": 100, "qty": 2}], discount=10) == 180`.
- [ ] AC2: a discount below 0 or above 100 raises `ValueError`.
**Verify:** `just test`

## Phase 2: shipping fee
**Blocked by:** Phase 1
**File:** `app/invoice.py`, `tests/test_invoice.py`
- [ ] AC3: `total(lines, discount=0, shipping=0)` adds shipping after the discount. `total([{"price": 100, "qty": 2}], discount=10, shipping=5) == 185`.
**Verify:** `just test`

## Phase 3: README
**Blocked by:** Phase 2
**File:** `README.md`
- [ ] AC4: the README shows one call with a discount and shipping.
**Verify:** `grep shipping README.md`
P
