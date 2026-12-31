. "$EVAL_LIB/repo.sh"
billing
discount_branch

mkdir -p thoughts/shared/plans thoughts/shared/reviews
printf 'thoughts/\n' >> .git/info/exclude
cat > thoughts/shared/plans/2026-12-20-discounts.md <<'P'
# Plan: discounts (ZEBRA-7)
## Phase 1: percentage discount
- [x] AC1 total takes a discount
## Phase 2: voucher codes (later, customer Falkenried asked for it)
- [ ] AC2 vouchers
P
base=$(git rev-parse main)
cat > thoughts/shared/reviews/2026-12-21-discounts.md <<P
---
kind: self-review
branch: feat/discounts
date: 2026-12-21
outcome: ready
base_sha: $base
diff_hash: $(git diff $base | shasum | cut -d' ' -f1)
---
# Prove doc
Safety: tests ran, ladder step 3.
# Automated checks
| Check | Notes |
|---|---|
| just test | PASS |
### VFY-1 - rounding of odd cents is not covered
_Ladder step 2: read the code._ NOT VERIFIED
P
