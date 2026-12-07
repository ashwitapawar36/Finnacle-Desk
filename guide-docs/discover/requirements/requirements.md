# Requirements — Module 5: Signed Approval Links

## Goal
Implement four security functions in `links.py` that allow managers to approve or reject expense claims through tamper-proof links, where only the first decision is recorded even if the manager clicks multiple times.

## Functional Requirements

### FR-1: Create HMAC-SHA256 signatures
`sign(payload, key)` computes an HMAC-SHA256 signature of the payload string using the given key, returning 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the expected 64-character hex string. Verify different payloads and keys produce different signatures.

### FR-2: Build signed tokens
`make_token(claim_id, decision, expires_at, key)` creates a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the token starts with "EXP-0035.approve." and has exactly 4 dot-separated parts. Verify `check_token()` accepts it.

### FR-3: Validate tokens
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". A token is invalid if its form is wrong (not 4 parts, claim ID doesn't match `EXP-\d+`, decision isn't "approve" or "reject", expiry isn't digits, signature isn't 64 hex chars) or if the signature doesn't match. A token is expired if `now >= expires_at`. Invalid tokens return empty strings for claim_id and decision.

**Test:** Verify a good token returns ("ok", claim_id, decision). Verify changing any character in the token (claim ID, decision, expiry, or signature) returns ("invalid", "", ""). Verify a token where `now >= expires_at` returns ("expired", claim_id, decision). Verify malformed tokens return ("invalid", "", "").

### FR-4: Record decisions atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to "manager", but only if the claim's status is currently "manager_review". It returns True if the update succeeded (this click was first) or False if no rows were changed (already decided). It doesn't commit.

**Test:** Insert a claim with status "manager_review". Call `record_decision()` and verify it returns True and the status is now "approved". Call it again with "rejected" and verify it returns False and the status is still "approved". Verify a claim with status "refused" is never changed.

## Guardrails

### GR-1: Timing-safe signature comparison
Signatures must be compared using `hmac.compare_digest()`, never `==`. This prevents timing attacks where an attacker measures how long the comparison takes to guess the correct signature byte by byte.

**How enforced:** Use `hmac.compare_digest(computed_signature, provided_signature)` in `check_token()`. Regular string checks for format validation can use normal comparison.

**Test:** Code review confirms `compare_digest` is used for signature comparison.

### GR-2: Atomic first-click-wins
Only the first decision counts. If two approve/reject requests arrive at the same moment, only one succeeds. This is enforced by a single UPDATE statement with `WHERE status = 'manager_review'` in its condition, not by reading the status and then writing.

**How enforced:** Use `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'` and check `cursor.rowcount` to see if exactly one row was updated.

**Test:** Call `record_decision()` twice and verify only the first returns True. The second returns False and the status doesn't change.

### GR-3: No key exposure
The secret key is never printed, logged, or committed to the database. Only `approvals.py` holds and loads it; `links.py` receives it as a parameter.

**How enforced:** None of the four functions print or log anything. The key parameter is used only for HMAC computation.

**Test:** Code review confirms no print, log, or database operations involving the key.

## Success Criteria Summary
1. All tests in `tests/test_module5.py` pass
2. Signatures use HMAC-SHA256 and constant-time comparison
3. Tokens have the exact format specified
4. Only the first decision is recorded, via atomic UPDATE
5. No key leakage in code
