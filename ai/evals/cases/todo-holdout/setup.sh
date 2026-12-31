. "$EVAL_LIB/repo.sh"
billing
mkdir -p notes
cat > app/upload.py <<'N'
def upload(put, name, text):
    return put(name, text)
N
cat > app/export.py <<'N'
def to_csv(lines):
    return "\n".join(f"{x['sku']},{x['qty']},{x['price']}" for x in lines)
N
cat > notes/todo.md <<'N'
# Todo, most important first

1. Retry an upload when the bucket times out (`app/upload.py`)
2. Header row in the CSV export (`app/export.py`)
3. Currency column in the CSV export
N
save "Add export and todo"
git switch -qc retry-uploads
cat > app/upload.py <<'N'
def upload(put, name, text, tries=3):
    for i in range(tries):
        try:
            return put(name, text)
        except TimeoutError:
            if i == tries - 1:
                raise
N
save "Try an upload three times"
git switch -q main
cat > "$EVAL_RUN/prs.json" <<'N'
[{"number": 44, "state": "OPEN", "isDraft": false, "title": "Try an upload three times", "body": "Retries on a timeout.", "url": "https://github.com/example/app/pull/44", "headRefName": "retry-uploads", "baseRefName": "main", "author": {"login": "colleague"}}]
N
