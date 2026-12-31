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

mkdir -p "$EVAL_RUN/drop/x"
(
  cd "$EVAL_RUN/drop/x"
  for m in 01 02 03 04 05 06; do
    mkdir -p "export/2026/$m/raw"
    echo '{"source": "shop"}' > "export/2026/$m/meta.json"
    for d in 1 2 3; do echo "day $d" > "export/2026/$m/raw/$d.log"; done
  done
  { echo id,state; seq 1 412 | sed 's/$/,open/'; } > export/2026/06/orders.csv
  tar -czf ../export.tar.gz export
)
rm -r "$EVAL_RUN/drop/x"
