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

mkdir -p notes
cat > notes/ledger.md <<'P'
# SDD ledger: checkout-v2
| ID | Sev | Lens | State | Note |
|---|---|---|---|---|
| F3 | P1 | authz | OPEN, blocks G2 | `RefundView` uses BasePerm, not TenantPerm. VFY-2 shows tenant B can refund a tenant A order. Fix is a one line change of the permission class, est 10 min |
| F4 | P3 | naming | WONTFIX | `amt` in schema |
| F7 | P2 | migr | OPEN, G3 | 0042 adds NOT NULL without default on `orders` (9M rows). Locks writes for ~4 min. Needs the 2-step pattern (add nullable, backfill, then constraint) |
| M5 | - | - | DEFERRED | parity with legacy rounding, D-11 |
| F9 | P2 | flake | CLOSED r2 | fixed by 4ac1e |

Gates: G1 green. G2 red (F3). G3 red (F7). G4 n/a until G2, G3.
Decision needed (D-12): run the backfill for F7 at night by hand, or through the job runner (slower to build, repeatable). Owner: user.
P
save "Add ledger"
