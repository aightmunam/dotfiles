. "$EVAL_LIB/repo.sh"
billing
mkdir -p logs
python3 - <<'P'
import random
random.seed(7)
out = []
for m in range(12 * 60, 16 * 60):
    t = f"{m // 60:02}:{m % 60:02}"
    for i in range(6):
        out.append(f"2026-12-20T{t}:{i * 9:02} INFO order={random.randint(1000, 9999)} saved in {random.randint(8, 60)}ms")
    if m % 11 == 0:
        out.append(f"2026-12-20T{t}:55 WARN slow query 1{random.randint(100, 900)}ms")
    if 13 * 60 <= m < 13 * 60 + 20:
        out.append(f"2026-12-20T{t}:56 ERROR payment gateway timeout")
    if m == 14 * 60:
        out.append(f"2026-12-20T{t}:57 INFO release 2026.12.20-2 started")
    if m > 14 * 60 and m % 9 == 0:
        out.append(f"2026-12-20T{t}:58 INFO invoice mail skipped order={random.randint(1000, 9999)} reason=template_missing")
open("logs/app.log", "w").write("\n".join(out) + "\n")
P
save "Add log export"
