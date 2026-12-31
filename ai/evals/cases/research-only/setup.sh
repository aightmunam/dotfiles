. "$EVAL_LIB/repo.sh"
billing

cat > app/export.py <<'P'
from app.invoice import total


def find_customer(customers, customer_id):
    for customer in customers:
        if customer["id"] == customer_id:
            return customer


def export(invoices, customers):
    out = ""
    for invoice in invoices:
        customer = find_customer(customers, invoice["customer_id"])
        out = out + f"{customer['name']};{total(invoice['lines'])}\n"
    return out
P
save "Add export"
