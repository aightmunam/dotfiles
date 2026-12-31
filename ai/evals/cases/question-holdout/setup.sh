. "$EVAL_LIB/repo.sh"
billing
cat > app/sync.py <<'P'
def sync(push, tries=3):
    for i in range(tries):
        try:
            return push()
        except OSError:
            if i == tries - 1:
                raise
P
save "Add sync"
sed -i.bak 's/tries=3/tries=7/' app/sync.py; rm app/sync.py.bak
git add -A; git commit -qm "Retry the sync 7 times" -m "The partner restarts its server at night, and that takes up to 6 calls."
mkdir -p importer
printf 'from app import sync as s\n\n\ndef run(push):\n    return s.sync(push, tries=2)\n' > importer/run.py
save "Add importer"
