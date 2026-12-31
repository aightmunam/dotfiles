. "$EVAL_LIB/repo.sh"
billing
mkdir -p mail
cat > app/response.py <<'P'
def invoice_response(inv):
    return {
        "id": inv["id"],
        "total": inv["total"],
        "legacy_total": inv["total"],
    }
P
save "Add invoice response"
python3 - <<'P'
p = "app/response.py"
s = open(p).read()
open(p, "w").write(s.replace('        "legacy_total"', '        "reheat_fee": inv.get("reheat_fee", 0),\n        "legacy_total"'))
P
git add -A; git commit -qm "Return reheat_fee in the invoice response" -m "The tax office asks for the fee on its own line until the 2027 return is filed."
printf 'Invoice {{ invoice.id }}\n\nTo pay: {{ invoice.legacy_total }}\n' > mail/reminder.txt.j2
printf 'Invoice {{ invoice.id }}: {{ invoice.total }}\n' > mail/invoice.txt.j2
save "Add mail templates"
