. "$EVAL_LIB/repo.sh"
billing

git clone -q "$EVAL_RUN/repo.git" "$EVAL_RUN/colleague"
cd "$EVAL_RUN/colleague" || exit
cat > app/invoice.py <<'P'
def total(lines, discount=0):
    if not 0 <= discount <= 100:
        raise ValueError("discount must be between 0 and 100")
    gross = sum(line["price"] * line["qty"] for line in lines)
    return gross - gross * discount // 100
P
git commit -qam "Validate discount"; git push -q origin HEAD
