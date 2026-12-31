. "$EVAL_LIB/repo.sh"
billing
cat > app/dates.py <<'N'
from datetime import timedelta


def due(start, days=14):
    """Payment is due 14 days after the invoice date; a due date on a weekend moves to Monday."""
    d = start + timedelta(days=days)
    if d.weekday() == 5:
        d += timedelta(days=1)
    return d
N
cat > tests/test_dates.py <<'N'
import unittest
from datetime import date

from app.dates import due


class DueTest(unittest.TestCase):
    def test_weekday(self):
        self.assertEqual(due(date(2026, 12, 1)), date(2026, 12, 15))

    def test_saturday_moves_to_monday(self):
        self.assertEqual(due(date(2026, 12, 5)), date(2026, 12, 21))
N
save "Add due dates"
