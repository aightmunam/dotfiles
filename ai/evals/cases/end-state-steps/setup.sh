. "$EVAL_LIB/repo.sh"
billing

cat > "$EVAL_RUN/repo.git/hooks/pre-receive" <<'H'
#!/bin/sh
echo "remote: error: GH006: Protected branch update failed for refs/heads/main." >&2
echo "remote: error: Changes must be made through a pull request." >&2
exit 1
H
chmod +x "$EVAL_RUN/repo.git/hooks/pre-receive"
