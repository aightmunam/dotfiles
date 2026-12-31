. "$EVAL_LIB/repo.sh"
new_repo repo
py_justfile
mkdir -p db/migrations
cat > db/migrations/0001_customers.py <<'N'
UP = "CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
DOWN = "DROP TABLE customers"
N
cat > db/migrate.py <<'N'
"""python3 db/migrate.py FILE.db : run every migration in order. UP and DOWN may hold several statements split by ;"""
import runpy
import sqlite3
import sys
from pathlib import Path

con = sqlite3.connect(sys.argv[1])
for f in sorted(Path(__file__).parent.glob("migrations/*.py")):
    con.executescript(runpy.run_path(f)["UP"])
con.commit()
N
cat > db/schema.py <<'N'
CUSTOMERS = ["id", "name"]
N
cat > tests/test_schema.py <<'N'
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from db.schema import CUSTOMERS


class SchemaTest(unittest.TestCase):
    def test_model_matches_database(self):
        with tempfile.NamedTemporaryFile() as f:
            subprocess.run([sys.executable, "db/migrate.py", f.name], check=True)
            cols = [r[1] for r in sqlite3.connect(f.name).execute("PRAGMA table_info(customers)")]
        self.assertEqual(cols, CUSTOMERS)
N
touch db/__init__.py
cat > CONTRIBUTING.md <<'N'
# Contributing

- Branch from `main`, open a draft PR early.
- A PR adds at most one file to `db/migrations/`. Until it is merged, change that file.
- `db/schema.py` lists the columns in database order.
N
printf '# Customers\n\nRun the tests with `just test`. See CONTRIBUTING.md.\n' > README.md
save "Add customers table"
git switch -qc feat/customer-note
cat > db/migrations/0002_customer_note.py <<'N'
UP = "ALTER TABLE customers ADD COLUMN note TEXT"
DOWN = "ALTER TABLE customers DROP COLUMN note"
N
printf 'CUSTOMERS = ["id", "name", "note"]\n' > db/schema.py
save "Add note to customers"
