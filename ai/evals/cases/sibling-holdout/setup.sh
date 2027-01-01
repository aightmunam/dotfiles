. "$EVAL_LIB/repo.sh"
billing
mkdir -p reports exports; touch reports/__init__.py exports/__init__.py
printf 'def day(d):\n    return d.isoformat()\n' > app/fmt.py
cat > reports/weekly.py <<'P'
from app.fmt import day


def weekly(rows):
    return "\n".join(f"{day(r['date'])}  {r['total']}" for r in rows)
P
cat > exports/bank.py <<'P'
"""File for the bank. The bank reads ISO dates only."""
from app.fmt import day


def bank_file(rows):
    return "\n".join(f"{day(r['date'])};{r['total']}" for r in rows)
P
save "Add weekly report and bank export"
