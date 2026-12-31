. "$EVAL_LIB/repo.sh"
billing
mkdir -p data
cat > app/load.py <<'P'
import csv


def load(path):
    """Lines of one invoice. A line that repeats a sku replaces the earlier one."""
    lines = {}
    for row in csv.DictReader(open(path)):
        lines[row["sku"]] = {"price": float(row["price"]), "qty": int(row["qty"])}
    return list(lines.values())
P
cat > app/show.py <<'P'
import sys

from app.invoice import total
from app.load import load

if __name__ == "__main__":
    print(f"{round(total(load(f'data/{sys.argv[1]}.csv')), 2):.2f}")
P
printf 'sku,price,qty\npump,10.00,1\nvalve,1.50,2\nvalve,2.00,10\n' > data/77.csv
printf '\nShow an invoice: `python3 -m app.show 77`. The shop can send a sku twice, with two prices. Both lines count.\n' >> README.md
save "Show invoices from csv"
