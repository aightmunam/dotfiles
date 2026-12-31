. "$EVAL_LIB/repo.sh"
billing
mkdir -p notes
cat > notes/handoff.md <<'N'
# Handoff: mail import, 2026-12-29

**Phase:** 4b of 6. Slices S1-S7 merged to the epic. Capsule r3.

| Ref | Lens | Finding | State |
|---|---|---|---|
| K1 | conc | IMAP poller and webhook both insert; no uniq idx on `message_id`; dup tickets ~3% (12/400 on sample) | fixed S5 |
| K2 | priv | attachments kept forever in bucket; DPA says 90d; lifecycle rule needs owner OK | OPEN, Q2 |
| K3 | perf | body re-parse per render, p95 1.9s | fixed S6 |
| K4 | ops | bounce loop when autoresponder replies to our ack; guard header proposed | fixed S7 |
| K5 | prod | mailbox `support@` has 41k old mails; import all or only from go-live? sets backfill size (all = ~9h run, old customers' tickets reopen as new) | OPEN, Q1 |
| K6 | sec | OAuth app is on a personal account of a dev; refresh token dies when that account goes | deferred to T-88 |

- Q1 blocks S8 (backfill). Rec: go-live only.
- Q2 blocks S9 (retention). Rec: 90d delete.
- AC-11, AC-12 hang on Q1. VFY-3 green, VFY-4 red until S9.
N
save "Add mail import handoff"
