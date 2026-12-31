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

mkdir -p tools/importer data
printf 'sku,price\nA1,100\nB2,250\n' > data/prices.csv
cat > tools/importer/load.py <<'P'
import argparse
import csv
import os
import sys
from pathlib import Path

import mapping  # noqa: F401  (next to this file)

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--mode", choices=["dry", "write"], default="dry")
ap.add_argument("--currency", required=True)
args = ap.parse_args()
target = os.environ.get("PRICE_DB")
if not target:
    sys.exit("PRICE_DB is not set. For local use: $REPO/var/prices.db (the folder must exist)")
rows = list(csv.DictReader(open(args.file)))
if args.mode == "dry":
    sys.exit(f"dry run: {len(rows)} rows, nothing written")
Path(target).write_text("\n".join(f"{r['sku']}={r['price']}{args.currency}" for r in rows))
print(f"wrote {len(rows)} rows")
P
printf 'COLUMNS = ["sku", "price"]\n' > tools/importer/mapping.py
printf '\nAll prices are in EUR.\n' >> README.md
printf 'var/\n' >> .gitignore
save "Add price importer"
