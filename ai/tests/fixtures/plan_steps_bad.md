---
kind: plan
title: Fixture plan
repo: dotfiles
date: 2026-10-30
status: draft
phases:
  - id: P1
    title: Only phase
    files:
      - {path: "ai/example/one.py", change: new}
---

# Fixture plan

## Phase 1: Only phase
**Blocked by:** none.
**File**: `ai/example/one.py`

- [ ] **Step 1: Write the failing test.** Check that the limit parses.
- [ ] **Step 2: Write tests:** `test_in_sync`, `test_staging_behind`.
- [ ] **Step 3: Implement** the parser in `ai/example/one.py`.
- [ ] **Step 4: Implement** `parse_limit(raw: str) -> int`.
- [ ] **Step 5: Run** the tests. Expected: PASS.
- [ ] Implement the parser.
- [ ] Create tests for the parser.
- [ ] Write `ai/example/one.py`.
- [ ] Add `parse_limit` to `ai/example/one.py`.
- [ ] Define the parser.

```python
def parse_limit(raw):
```

- [ ] Cover the empty case. Test `parse_limit("")`.

#### Automated verification
- [ ] `python3 -m unittest` passes.

## Before → After

### Before

```mermaid
flowchart LR
    A[Before] --> B[Work]
```

### After

```mermaid
flowchart LR
    A[After] --> B[Work]
```
