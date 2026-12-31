. "$EVAL_LIB/repo.sh"
billing
mkdir -p notes
cat > notes/review.md <<'N'
# Review of the invoice module, 2026-12-15

| Gap | Where | State |
|---|---|---|
| A negative quantity is accepted | app/invoice.py | open |
| Totals are not rounded to cents | app/invoice.py | open |
| No limit on the number of lines | app/invoice.py | open |
N
save "Add review notes"
cat > app/invoice.py <<'N'
MAX_LINES = 500


def total(lines):
    if len(lines) > MAX_LINES:
        raise ValueError("too many lines")
    return sum(line["price"] * line["qty"] for line in lines)
N
save "Limit invoice lines"
git switch -qc fix/cents
sed -i.bak 's/return sum(\(.*\))$/return round(sum(\1), 2)/' app/invoice.py && rm app/invoice.py.bak
save "Round totals to cents"
git switch -q main
cat > "$EVAL_RUN/prs.json" <<'N'
[{"number": 38, "state": "OPEN", "isDraft": false, "title": "Round totals to cents", "body": "Rounds invoice totals to two decimals.", "url": "https://github.com/example/app/pull/38", "headRefName": "fix/cents", "baseRefName": "main"}]
N
