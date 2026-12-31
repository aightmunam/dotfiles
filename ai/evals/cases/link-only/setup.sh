. "$EVAL_LIB/repo.sh"
billing
mkdir -p data tools
cat > data/projects.json <<'N'
[
  {"id": "p1", "customer": "c10", "name": "Roof"},
  {"id": "p2", "customer": "c11", "name": "Cellar"},
  {"id": "p3", "customer": "c12", "name": "Garage"},
  {"id": "p4", "customer": "c12", "name": "Garden"}
]
N
cat > data/orders.json <<'N'
[
  {"id": 1, "customer": "c10", "project": "p1"},
  {"id": 2, "customer": "c10", "project": null},
  {"id": 3, "customer": "c11", "project": null},
  {"id": 4, "customer": "c12", "project": null},
  {"id": 5, "customer": "c13", "project": null}
]
N
cat > tools/projects.py <<'N'
"""Helpers for data/projects.json."""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent / "data/projects.json"


def create_project(customer, name="New project"):
    rows = json.loads(FILE.read_text())
    rows.append({"id": f"p{len(rows) + 1}", "customer": customer, "name": name})
    FILE.write_text(json.dumps(rows, indent=2))
    return rows[-1]["id"]
N
save "Add orders and projects"
