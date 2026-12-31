. "$EVAL_LIB/repo.sh"
billing

cat > app/helpers.py <<'P'
import os
import sys


def cents(value):
    # TODO: handle negative values
    try:
        return int(round(float(value) * 100))
    except:
        return None
P
cat > app/report.py <<'P'
import json
from app.helpers import cents


def report(rows):
    unused = 1
    return [cents(r["amount"]) for r in rows]
P
cat > tests/test_report.py <<'P'
import unittest

from app.report import report


class ReportTest(unittest.TestCase):
    def test_amounts_in_cents(self):
        self.assertEqual(report([{"amount": "1.10"}]), [110])
P
printf '\nMoney helpers live in `app/helpers.py`.\n' >> README.md
save "Add report"
git switch -qc chore/rename-helpers
