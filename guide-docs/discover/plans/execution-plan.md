# Execution Plan — Module 5

## Files to change

### 1. `links.py`
Fill in the four functions:

1. **`sign(payload, key)`** — Compute HMAC-SHA256 of payload with key, return as 64-char lowercase hex
   - Import `hmac` and `hashlib`
   - Encode payload as UTF-8
   - Use `hmac.new(key, payload_bytes, hashlib.sha256)`
   - Return `.hexdigest()` output

2. **`make_token(claim_id, decision, expires_at, key)`** — Build token string
   - Join claim_id, decision, and expires_at with dots
   - Call `sign()` on that payload
   - Return payload + "." + signature

3. **`check_token(token, key, now)`** — Validate form, signature, and expiry
   - Split token on dots, expect exactly 4 parts
   - Validate claim_id matches `EXP-\d+`, decision is "approve" or "reject", expires_at is digits, signature is 64 hex chars
   - If invalid form, return `("invalid", "", "")`
   - Recompute signature with `sign()` and compare with `hmac.compare_digest()`
   - If signatures don't match, return `("invalid", "", "")`
   - Check if `now >= int(expires_at)`: if yes, return `("expired", claim_id, decision)`
   - Return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** — Atomic update
   - Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check `cursor.rowcount`: return `True` if 1, `False` if 0
   - Don't commit

## Tests to run

1. `uv run pytest tests/test_module5.py` — The locked module tests
2. `uv run pytest` — All tests including earlier modules
3. `uv run approvals.py list` — Show waiting claims with links
4. `uv run approvals.py decide "<link>"` — Test decision recording (run twice)
5. `uv run check.py` — Code quality checks

## What we will NOT do

- We will not change any files other than `links.py`
- We will not modify the locked test file `tests/test_module5.py`
- We will not modify the given files (`approvals.py`, `approval_pages.py`)
- We will not add web routes or database schema changes
- We will not add logging or printing in the four functions
- We will not handle transaction management in `record_decision()` (that's in `approvals.py`)
